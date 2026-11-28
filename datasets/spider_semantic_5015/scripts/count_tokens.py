"""Count Qwen2.5 chat tokens, without loading model weights or a GPU."""
import argparse
import hashlib
import json
from pathlib import Path
import statistics

from tokenizers import Tokenizer


def render(messages, generation=False):
    # Exact no-tools, no-system-message branch of the bundled Qwen2.5 template.
    out = '<|im_start|>system\nYou are Qwen, created by Alibaba Cloud. You are a helpful assistant.<|im_end|>\n'
    for message in messages:
        if message['role'] not in ('user', 'assistant'):
            raise ValueError('This counter supports the delivered two-turn data only')
        out += '<|im_start|>' + message['role'] + '\n' + message['content'] + '<|im_end|>\n'
    if generation:
        out += '<|im_start|>assistant\n'
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dataset', type=Path, required=True)
    parser.add_argument('--tokenizer-dir', type=Path, required=True)
    args = parser.parse_args()
    tokenizer = Tokenizer.from_file(str(args.tokenizer_dir / 'tokenizer.json'))
    by_split, all_lengths = {}, []
    for name in ['train', 'valid']:
        rows = json.loads((args.dataset / (name + '.json')).read_text(encoding='utf-8'))
        lengths, prefix_mismatches = [], 0
        for row in rows:
            messages = row['conversations']
            prefix = tokenizer.encode(render(messages[:1], True), add_special_tokens=False).ids
            full = tokenizer.encode(render(messages), add_special_tokens=False).ids
            prefix_mismatches += int(full[:len(prefix)] != prefix)
            lengths.append(len(full))
        all_lengths.extend(lengths)
        ordered = sorted(lengths)
        by_split[name] = {
            'samples': len(rows), 'min': min(lengths), 'median': statistics.median(lengths),
            'p95': ordered[(95 * len(ordered) + 99) // 100 - 1], 'max': max(lengths),
            'fit_4096': sum(n <= 4096 for n in lengths),
            'fit_8192': sum(n <= 8192 for n in lengths),
            'fit_16384': sum(n <= 16384 for n in lengths),
            'assistant_prefix_mismatches': prefix_mismatches,
        }
    report = {'tokenizer': 'Qwen/Qwen2.5-1.5B-Instruct',
              'method': 'Bundled tokenizer.json; exact two-turn/no-tools Qwen chat rendering; includes assistant SQL and end tokens',
              'tokenizer_sha256': hashlib.sha256((args.tokenizer_dir / 'tokenizer.json').read_bytes()).hexdigest(),
              'by_split': by_split, 'all_samples': len(all_lengths),
              'max_tokens': max(all_lengths),
              'recommended_max_length': next(n for n in [4096, 8192, 16384, 32768, 65536] if max(all_lengths) <= n),
              'training_performed': False}
    (args.dataset / 'token_lengths.json').write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(json.dumps(report, indent=2))


if __name__ == '__main__':
    main()
