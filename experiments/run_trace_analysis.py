"""Export pinned histories into trace-v1 and compare a separate API model."""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
import gzip
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from experiments.verify_trace_results import (BASE, DATASET, SOURCES, load_manifest, verify_inputs, verify_baseline,
    source_rows, analyze, control_results, empty_summary, add_record, criteria, sha)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--freeze-commit', required=True)
    args = parser.parse_args()
    manifest = load_manifest()
    verify_inputs(args.freeze_commit, manifest)
    baseline = verify_baseline()
    controls, summary, count = control_results(), empty_summary(), 0
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('wb') as file:
        with gzip.GzipFile(fileobj=file, mode='wb', mtime=0) as stream:
            for binding, row, previous in source_rows():
                result = analyze(binding, row, previous)
                add_record(summary, result)
                stream.write((json.dumps(result, sort_keys=True, ensure_ascii=False) + '\n').encode('utf-8'))
                count += 1
                if count % 500 == 0:
                    print('analyzed', count, 'of 5832 retained external traces', flush=True)
    if count != manifest['expected_records']:
        raise ValueError('complete retained denominator required')
    metadata = dict(base_commit=BASE, freeze_commit=args.freeze_commit, analyzed_at_utc=datetime.now(timezone.utc).isoformat(),
                    python=sys.version, results_file=args.output.name, results_sha256=sha(args.output.read_bytes()),
                    manifest_sha256=sha((ROOT / DATASET).read_bytes()),
                    source_sha256={n: sha((ROOT / n).read_bytes()) for n in SOURCES}, baseline_verification=baseline,
                    controls=controls, summary=summary)
    args.output.with_suffix('').with_suffix('.metadata.json').write_text(json.dumps(metadata, indent=2, ensure_ascii=False) + '\n')
    checks = criteria(summary, controls)
    print(json.dumps(checks, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
