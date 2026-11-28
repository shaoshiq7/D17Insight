#!/usr/bin/env bash
# Usage: bash eval_exec.sh results/base.sql raw/spider_data/database
# The second argument controls single-database EX vs multi-database test suite.
set -euo pipefail
pred=${1:?Provide predicted SQL file}
db=${2:?Provide database directory}
table=${3:-raw/spider_data/tables.json}
repo=${4:-tools/test-suite-sql-eval}
test -f "$pred"
test -f "$pred.gold"
test -d "$db"
test -f "$repo/evaluation.py"
mkdir -p logs
python - "$pred" <<'PY'
from pathlib import Path
import hashlib
import json
import sys
p = Path(sys.argv[1])
meta_path = Path(str(p)+'.meta.json')
assert meta_path.is_file(), 'Prediction did not finish: completion metadata is missing'
meta = json.loads(meta_path.read_text(encoding='utf-8'))
pred = p.read_text(encoding='utf-8').splitlines()
gold_path = Path(str(p)+'.gold')
gold = gold_path.read_text(encoding='utf-8').splitlines()
assert len(pred) == len(gold) and len(pred) > 0, 'Prediction/gold count mismatch'
assert meta['rows'] == len(pred), 'Prediction is incomplete or metadata is stale'
assert hashlib.sha256(p.read_bytes()).hexdigest() == meta['pred_sha256'], 'Prediction changed since completion'
assert hashlib.sha256(gold_path.read_bytes()).hexdigest() == meta['gold_sha256'], 'Gold changed since completion'
assert all(x.strip() for x in pred + gold), 'Blank lines are not allowed for Spider'
assert all(len(x.split('\t')) == 2 for x in gold), 'Bad gold format'
print('Aligned prediction/gold rows:', len(pred))
if meta['cli'].get('limit', 0):
    print('SUBSET evaluation: requested --limit =', meta['cli']['limit'])
PY
# Keep predicted values and DISTINCT. Use the same evaluator revision and flags
# for both baseline and tuned model. Original Spider DBs give single-DB EX only.
python "$repo/evaluation.py" \
  --gold "$pred.gold" --pred "$pred" \
  --db "$db" --table "$table" --etype exec --keep_distinct \
  2>&1 | tee "logs/$(basename "$pred").exec.log"
