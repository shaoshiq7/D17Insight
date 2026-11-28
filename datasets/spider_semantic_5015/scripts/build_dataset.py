"""Build an auditable gold-derived semantic SQL training prototype from Spider."""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import hashlib
import json
from pathlib import Path
import re
import shutil
import statistics

import sqlglot
from sqlglot import exp

ROOT = Path(__file__).resolve().parent
OP_NAMES = {
    'Select': 'query', 'Column': 'field', 'Table': 'entity',
    'Identifier': 'name', 'Literal': 'value', 'Alias': 'named_output',
    'TableAlias': 'source_alias', 'Subquery': 'subquery',
    'EQ': 'eq', 'NEQ': 'neq', 'GT': 'gt', 'GTE': 'gte',
    'LT': 'lt', 'LTE': 'lte', 'And': 'and', 'Or': 'or',
}
ARG_NAMES = {
    'Select': {'expressions': 'outputs', 'from_': 'source', 'where': 'filter',
               'group': 'group_by', 'having': 'having', 'order': 'sort',
               'limit': 'row_limit', 'joins': 'joins', 'distinct': 'distinct'},
    'Column': {'this': 'name', 'table': 'relation'},
    'Table': {'this': 'name'},
    'Identifier': {'this': 'text'},
    'Literal': {'this': 'value', 'is_string': 'is_text'},
    'Alias': {'this': 'expression', 'alias': 'output_name'},
}
SYSTEM = ('Translate the supplied QuerySpec, authoritative semantic configuration, '
          'and SQLite schema into one read-only SQLite SQL query. Use the semantic '
          'configuration and schema exactly. Return only SQL, without Markdown or explanation.')


def write_json(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')


def compact(value):
    return json.dumps(value, ensure_ascii=False, separators=(',', ':'))


def digest(value):
    return hashlib.sha256(value).hexdigest()


def normalize(query):
    return sqlglot.parse_one(query, read='sqlite').sql(dialect='sqlite', normalize=True)


def op_name(cls):
    return OP_NAMES.get(cls.__name__, re.sub(r'(?<!^)(?=[A-Z][a-z])', '_', cls.__name__).lower())


def encode(node, operators, metrics):
    if isinstance(node, exp.Expression):
        name = node.__class__.__name__
        args = {ARG_NAMES.get(name, {}).get(k, k): encode(v, operators, metrics)
                for k, v in node.args.items() if v is not None}
        if isinstance(node, exp.AggFunc):
            metric_id = 'agg_' + op_name(node.__class__)
            metrics[metric_id] = {
                'id': metric_id, 'kind': 'parameterized_aggregate',
                'operator': name, 'label': name + ' over the specified expression',
                'null_semantics': 'SQLite native aggregate semantics',
                'business_filters': 'No implicit filters; use QuerySpec predicates explicitly.',
            }
            return {'metric': metric_id, 'arguments': args}
        op = op_name(node.__class__)
        old = operators.setdefault(op, {'class': name, 'arguments': ARG_NAMES.get(name, {})})
        assert old['class'] == name, ('operator collision', op, name)
        return {'op': op, **args}
    if isinstance(node, list):
        return [encode(v, operators, metrics) for v in node]
    if isinstance(node, tuple):
        return [encode(v, operators, metrics) for v in node]
    if node is None or isinstance(node, (str, int, float, bool)):
        return node
    raise TypeError(type(node).__name__)


def decode(value, operators, metrics):
    if isinstance(value, list):
        return [decode(x, operators, metrics) for x in value]
    if not isinstance(value, dict):
        return value
    if 'metric' in value:
        cls = metrics[value['metric']]['operator']
        args = value['arguments']
    else:
        entry = operators[value['op']]
        cls = entry['class']
        args = {k: v for k, v in value.items() if k != 'op'}
    inverse = {v: k for k, v in ARG_NAMES.get(cls, {}).items()}
    return getattr(exp, cls)(**{inverse.get(k, k): decode(v, operators, metrics)
                              for k, v in args.items()})


def quote(name):
    return '"' + name.replace('"', '""') + '"'


def schema_assets(schema):
    fields, entities, statements = [], [], []
    for ti, table in enumerate(schema['table_names_original']):
        columns = []
        for ci, (owner, name) in enumerate(schema['column_names_original']):
            if owner != ti:
                continue
            dtype = schema['column_types'][ci]
            sqltype = 'REAL' if dtype == 'number' else 'TEXT'
            item = {'id': f'c{ci}', 'table': table, 'column': name,
                    'label': schema['column_names'][ci][1], 'type': dtype,
                    'is_primary_key': ci in schema['primary_keys']}
            fields.append(item)
            columns.append(quote(name) + ' ' + sqltype)
        entities.append({'id': table, 'label': schema['table_names'][ti],
                         'field_ids': [f['id'] for f in fields if f['table'] == table]})
        statements.append(f'CREATE TABLE {quote(table)} (\n  ' + ',\n  '.join(columns) + '\n);')
    relationships = []
    lookup = {f['id']: f for f in fields}
    for a, b in schema['foreign_keys']:
        left, right = lookup[f'c{a}'], lookup[f'c{b}']
        relationships.append({'from': left['table'] + '.' + left['column'],
                              'to': right['table'] + '.' + right['column']})
    # Key metadata is retained separately: inferred cardinality is never invented.
    doc = {'db_id': schema['db_id'], 'dialect': 'sqlite', 'entities': entities,
           'fields': fields, 'relationships': relationships,
           'original_spider_schema': schema}
    return doc, '\n\n'.join(statements)


def split_by_database(rows):
    ids = sorted({r['db_id'] for r in rows}, key=lambda db: digest(('split42:' + db).encode()))
    # Hold out whole databases, not paraphrases of the same SQL.
    valid_dbs = set(ids[:12])
    return ([r for r in rows if r['db_id'] not in valid_dbs],
            [r for r in rows if r['db_id'] in valid_dbs])


def prompt(row, semantics, ddl):
    # The original question, source provenance, and target SQL are outside the input.
    referenced = {t.name.lower() for t in sqlglot.parse_one(row['target_sql'], read='sqlite').find_all(exp.Table)}
    entities = [e for e in semantics['entities'] if e['id'].lower() in referenced]
    names = {e['id'] for e in entities}
    fields = [f for f in semantics['fields'] if f['table'] in names]
    used_metrics = set()
    def visit(value):
        if isinstance(value, dict):
            if 'metric' in value:
                used_metrics.add(value['metric'])
            for child in value.values():
                visit(child)
        elif isinstance(value, list):
            for child in value:
                visit(child)
    visit(row['query_spec'])
    # A compact projection of the fixed database catalog, not invented per-row semantics.
    context = {
        'dataset_id': semantics['dataset_id'], 'version': semantics['version'],
        'dialect': 'sqlite',
        'entities': {e['id']: {
            'label': e['label'],
            'fields': {f['column']: f['type'] for f in fields if f['table'] == e['id']},
            'primary_keys': [f['column'] for f in fields if f['table'] == e['id'] and f['is_primary_key']],
        } for e in entities},
        'relationships': [r for r in semantics['relationships']
                          if r['from'].rsplit('.', 1)[0] in names and r['to'].rsplit('.', 1)[0] in names],
        'metrics': {k: {'operator': semantics['metrics'][k]['operator'],
                         'kind': 'parameterized_aggregate'} for k in sorted(used_metrics)},
        'policy': {'read_only': True, 'implicit_filters': [], 'default_aggregation': None},
    }
    selected_ddl = []
    for e in entities:
        columns = [quote(f['column']) + (' REAL' if f['type'] == 'number' else ' TEXT')
                   for f in fields if f['table'] == e['id']]
        selected_ddl.append('CREATE TABLE ' + quote(e['id']) + ' (' + ', '.join(columns) + ');')
    return (SYSTEM + '\n\nQuerySpec:\n' + compact(row['query_spec']) +
            '\n\nSemanticConfig:\n' + compact(context) + '\n\nSchema:\n' + '\n'.join(selected_ddl))


def build(raw, selection_path, output):
    output.mkdir(parents=True, exist_ok=True)
    originals = json.loads((raw / 'train_spider.json').read_text(encoding='utf-8'))
    schemas = {s['db_id']: s for s in json.loads((raw / 'tables.json').read_text(encoding='utf-8'))}
    dev = json.loads((raw / 'dev.json').read_text(encoding='utf-8'))
    selection = json.loads(selection_path.read_text(encoding='utf-8'))
    selected_indices = selection['source_indices']
    topics = json.loads((ROOT / 'topic_labels.json').read_text(encoding='utf-8'))
    taxonomy = json.loads((ROOT / 'domain_taxonomy.json').read_text(encoding='utf-8'))
    operators, metric_catalogs, rows, ddls, configs = {}, defaultdict(dict), [], {}, {}
    selected_dbs = sorted({originals[i]['db_id'] for i in selected_indices})
    domain_mapping = taxonomy['domains']
    db_domains = {}
    for domain in domain_mapping:
        for db in domain['db_ids']:
            assert db not in db_domains, ('multiple domain assignments', db)
            db_domains[db] = domain
    assert set(db_domains) == set(selected_dbs)
    for number, db in enumerate(selected_dbs, 1):
        schema, ddl = schema_assets(schemas[db])
        ddls[db] = ddl
        domain_id = db_domains[db]['domain_id']
        label = topics[db]
        if isinstance(label, dict):
            label = label.get('label_zh', label.get('label', label.get('topic_zh')))
        assert isinstance(label, str) and label
        cfg = {'version': '1.0', 'dataset_id': db, 'dialect': 'sqlite',
               'domain_id': domain_id, 'domain_label_zh': db_domains[db]['label_zh'],
               'topic_label_zh': label,
               'authority': 'automatically derived from Spider tables.json; not business-owner reviewed',
               'entities': schema['entities'], 'fields': schema['fields'],
               'relationships': schema['relationships'],
               'policy': {'read_only': True, 'implicit_filters': [],
                          'default_aggregation': None,
                          'warning': 'No business status, time convention, or join cardinality is inferred.'}}
        configs[db] = cfg
        write_json(output / 'schemas' / f'{db}.json', schema)
        (output / 'schemas' / f'{db}.sql').write_text(ddl + '\n', encoding='utf-8')
    for i in selected_indices:
        source = originals[i]
        db = source['db_id']
        tree = sqlglot.parse_one(source['query'], read='sqlite')
        plan = encode(tree, operators, metric_catalogs[db])
        row = {'id': f'spider_train_{i:05d}', 'db_id': db,
               'domain_id': configs[db]['domain_id'],
               'original_question': source['question'],
               'query_spec': {'version': 'spider_semantic_v1', 'dataset_id': db,
                              'semantic_version': '1.0', 'request': plan},
               'semantic_config_ref': f'semantic_configs/{db}.json',
               'schema_ref': f'schemas/{db}.json', 'schema_ddl_ref': f'schemas/{db}.sql',
               'target_sql': source['query'],
               'sql_id': digest(normalize(source['query']).encode())[:20],
               'provenance': {'dataset': 'Spider 1.0', 'split': 'train_spider',
                              'source_index': i, 'queryspec_origin': 'gold_sql_derived',
                              'question_is_original': True, 'sql_is_original': True}}
        reconstructed = decode(plan, operators, metric_catalogs[db]).sql(dialect='sqlite', normalize=True)
        assert reconstructed == normalize(source['query']), (row['id'], reconstructed)
        rows.append(row)
    rows.sort(key=lambda r: r['id'])
    for db, cfg in configs.items():
        cfg['metrics'] = metric_catalogs[db]
        write_json(output / 'semantic_configs' / f'{db}.json', cfg)
    write_json(output / 'domain_mapping.json', domain_mapping)
    write_json(output / 'domain_taxonomy.json', taxonomy)
    write_json(output / 'queryspec_contract.json', {
        'version': 'spider_semantic_v1', 'sqlglot_version': sqlglot.__version__,
        'description': 'An extended, lossless logical QuerySpec prototype, derived from gold SQL. Not the narrow sales QuerySpec of the existing DATAGEN service.',
        'operators': operators,
        'top_level_required': ['version', 'dataset_id', 'semantic_version', 'request'],
        'metric_resolution': 'metric IDs resolve against semantic_configs/<db>.json metrics',
        'node_grammar': 'expression = {op: operator, ...arguments} | {metric: id, arguments: object}; arguments may contain nested expressions, arrays, and scalar values'})
    with (output / 'samples.jsonl').open('w', encoding='utf-8') as f:
        for row in rows:
            f.write(compact(row) + '\n')
    sql_groups = defaultdict(list)
    for row in rows:
        sql_groups[row['sql_id']].append(row)
    with (output / 'unique_sql.jsonl').open('w', encoding='utf-8') as f:
        for key, group in sorted(sql_groups.items()):
            f.write(compact({'sql_id': key, 'db_id': group[0]['db_id'], 'sql': group[0]['target_sql'],
                             'normalized_sql': normalize(group[0]['target_sql']),
                             'sample_ids': [r['id'] for r in group]}) + '\n')
    train, valid = split_by_database(rows)
    split_ids = {}
    lengths = []
    unique_training_pairs = set()
    for name, items in [('train', train), ('valid', valid)]:
        conversations = []
        for row in items:
            content = prompt(row, configs[row['db_id']], ddls[row['db_id']])
            unique_training_pairs.add(digest((content + '\0' + row['target_sql']).encode('utf-8')))
            conversations.append({'id': row['id'], 'db_id': row['db_id'],
                                  'conversations': [{'role': 'user', 'content': content},
                                                    {'role': 'assistant', 'content': row['target_sql']}]})
            lengths.append(len(content))
        write_json(output / f'{name}.json', conversations)
        split_ids[name] = [r['id'] for r in items]
    write_json(output / 'split_ids.json', split_ids)
    write_json(output / 'selection.json', selection)
    shutil.copy2(raw / 'source_manifest.json', output / 'source_manifest.json')
    shutil.copy2(raw / 'tables.json', output / 'source_tables.json')
    summary = {'samples': len(rows), 'unique_original_questions': len({r['original_question'] for r in rows}),
               'unique_db_question_pairs': len({(r['db_id'], r['original_question']) for r in rows}),
               'unique_structured_input_output_pairs': len(unique_training_pairs),
               'unique_sql_exact_global': len({r['target_sql'] for r in rows}),
               'unique_sql_normalized_global': len(sql_groups),
               'unique_db_sql_pairs': len({(r['db_id'], r['target_sql']) for r in rows}),
               'database_count': len(selected_dbs), 'business_domain_count': len(domain_mapping),
               'official_domain_count': None,
               'train_samples': len(train), 'valid_samples': len(valid),
               'train_databases': len({r['db_id'] for r in train}),
               'valid_databases': len({r['db_id'] for r in valid}),
               'train_valid_database_overlap': len({r['db_id'] for r in train} & {r['db_id'] for r in valid}),
               'spider_dev_database_overlap': len(set(selected_dbs) & {r['db_id'] for r in dev}),
               'prompt_characters': {'min': min(lengths), 'median': statistics.median(lengths), 'max': max(lengths)},
               'sql_roundtrip_passed': len(rows),
               'gold_execution_accuracy': None, 'model_execution_accuracy': None,
               'schema_validation': 'empty SQLite compilation only, no original database rows',
               'queryspec_origin': 'gold SQL reverse-derived; richer than natural-language input',
               'semantic_review': 'automatic technical semantics, not manually verified business ontology',
               'sql_dedup_definition': 'SQLGlot SQLite normalized text, identifier case normalized, literal values preserved; global and db-scoped counts both checked',
               'selection_policy': 'count-constrained deterministic subset, not a random or representative Spider benchmark',
               'prompt_schema_selection': 'gold-referenced tables; compact projection of the fixed per-database catalog; not measured schema retrieval',
               'per_database': dict(sorted(Counter(r['db_id'] for r in rows).items()))}
    assert len(rows) == 5015
    assert summary['unique_sql_exact_global'] == summary['unique_sql_normalized_global'] == summary['unique_db_sql_pairs'] == 2831
    assert summary['database_count'] == 112
    assert 0 < summary['business_domain_count'] < 112
    assert summary['unique_db_question_pairs'] == 5015
    assert summary['train_valid_database_overlap'] == summary['spider_dev_database_overlap'] == 0
    write_json(output / 'statistics.json', summary)
    # Ten readable examples, spanning different query constructs and databases.
    example_rows, seen = [], set()
    for predicate in [lambda q: 'JOIN' in q.upper(), lambda q: 'GROUP BY' in q.upper(),
                      lambda q: 'HAVING' in q.upper(), lambda q: 'SELECT' in q.upper()[7:],
                      lambda q: 'UNION' in q.upper(), lambda q: 'ORDER BY' in q.upper(),
                      lambda q: 'LIKE' in q.upper(), lambda q: 'COUNT' in q.upper(),
                      lambda q: 'AVG' in q.upper(), lambda q: True]:
        row = next(r for r in rows if r['db_id'] not in seen and predicate(r['target_sql']))
        seen.add(row['db_id'])
        example_rows.append({**row, 'semantic_config': configs[row['db_id']], 'schema_ddl': ddls[row['db_id']]})
    write_json(output / 'examples_10.json', example_rows)
    return summary


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw', type=Path, default=ROOT / 'raw')
    parser.add_argument('--selection', type=Path, default=ROOT / 'selection.json')
    parser.add_argument('--output', type=Path, default=ROOT.parents[1] / 'outputs/spider_semantic_5015')
    args = parser.parse_args()
    summary = build(args.raw, args.selection, args.output)
    print(json.dumps({k: v for k, v in summary.items() if k != 'per_database'}, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
