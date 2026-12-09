"""Reconstruct every external export and independently repeat its API analysis."""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from experiments import verify_joint_results as prior
from experiments.external_trace import read_trace, observations, has_witness, check_certificate, classification, matches_source
from experiments.trace_export import export_row
from experiments.trace_spec import canonical

BASE = '1b8077d611ef9f20adafd3c1805a6162c35a6ef4'
DATASET = 'experiments/tasks/trace-eval-v1/manifest.json'
CONTROLS = 'experiments/tasks/trace-eval-v1/controls.json'
CONTRACT, PROTOCOL = 'docs/TRACE_CONTRACT.md', 'docs/TRACE_PROTOCOL.md'
OLD_METADATA = 'experiments/results/2026-12-07-joint-v1.metadata.json'
OLD_RAW = 'experiments/results/2026-12-07-joint-v1.jsonl.gz'
FROZEN = (DATASET, CONTROLS, CONTRACT, PROTOCOL)
INHERITED = tuple(sorted(set(prior.SOURCES + ('experiments/tasks/joint-eval-v1/manifest.json',))))
SOURCES = INHERITED + ('experiments/trace_spec.py', 'experiments/external_trace.py', 'experiments/trace_export.py',
                      'experiments/verify_trace_results.py', 'experiments/run_trace_analysis.py', 'tests/test_trace.py',
                      CONTRACT, PROTOCOL, CONTROLS)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def load_manifest(path=None):
    value = json.loads(Path(path or ROOT / DATASET).read_text())
    expected = dict(schema_version='trace-eval-v1', base_commit=BASE, expected_records=5832, max_calls=5,
                    max_observations=16, max_events=26, control_count=30, controls=CONTROLS, contract=CONTRACT,
                    expected_binding_gaps=['unbound_snapshot_omission', 'unbound_coherent_rewrite'])
    if set(value) != set(expected) | {'pinned'} or any(canonical(value[k]) != canonical(v) for k, v in expected.items()):
        raise ValueError('fixed trace analysis domain required')
    expected_paths = ['experiments/results/2026-12-02-dual-v1.metadata.json', 'experiments/results/2026-12-02-dual-v1.jsonl.gz',
                      'experiments/results/2026-12-03-third-v1.metadata.json', 'experiments/results/2026-12-03-third-v1.jsonl.gz',
                      OLD_METADATA, OLD_RAW]
    if type(value['pinned']) is not list or len(value['pinned']) != 6:
        raise ValueError('six exact retained artifacts required')
    for item, name in zip(value['pinned'], expected_paths):
        if set(item) != {'path', 'sha256'} or item['path'] != name or type(item['sha256']) is not str or not re.fullmatch('[0-9a-f]{64}', item['sha256']):
            raise ValueError('exact retained path and SHA-256 required')
    return value


def verify_inputs(freeze, manifest):
    if type(freeze) is not str or not re.fullmatch('[0-9a-f]{40}', freeze):
        raise ValueError('exact freeze commit required')
    if subprocess.check_output(['git', 'rev-parse', freeze + '^'], cwd=ROOT, text=True).strip() != BASE:
        raise ValueError('freeze parent changed')
    for name in FROZEN:
        if subprocess.check_output(['git', 'show', freeze + ':' + name], cwd=ROOT) != (ROOT / name).read_bytes():
            raise ValueError('frozen contract/analytical input changed')
    for name in INHERITED:
        if subprocess.check_output(['git', 'show', BASE + ':' + name], cwd=ROOT) != (ROOT / name).read_bytes():
            raise ValueError('inherited source changed')
    for item in manifest['pinned']:
        data = (ROOT / item['path']).read_bytes()
        if sha(data) != item['sha256'] or subprocess.check_output(['git', 'show', BASE + ':' + item['path']], cwd=ROOT) != data:
            raise ValueError('pinned retained evidence changed')


def verify_baseline():
    verified = prior.verify(ROOT / OLD_METADATA)
    if not verified['all_criteria_passed']:
        raise ValueError('retained Phase 25 verification failed')
    return dict(all_criteria_passed=True, criteria=verified['criteria'])


def source_rows():
    count = 0
    with gzip.open(ROOT / OLD_RAW, 'rt', encoding='utf-8') as stream:
        for binding, row, _, _ in prior.source_rows(prior.load_manifest()):
            line = stream.readline()
            if not line:
                raise ValueError('missing retained baseline row')
            baseline = json.loads(line)
            if any(canonical(baseline[k]) != canonical(v) for k, v in binding.items()):
                raise ValueError('baseline source-row binding changed')
            count += 1
            yield binding, row, baseline
        if stream.read():
            raise ValueError('extra baseline rows')
    if count != 5832:
        raise ValueError('complete retained domain required')


def analyze(binding, row, baseline):
    phase = 'export'
    result = dict(**binding, status='analysis_error')
    try:
        if row['status'] != 'complete':
            return dict(**binding, status='original_infrastructure_error')
        wire = export_row(row)
        phase = 'parse'
        decoded = read_trace(wire)
        phase = 'independent_model'
        verdict = has_witness(decoded)
        phase = 'certificate'
        certificate = check_certificate(decoded, baseline['joint']['witness']) if baseline['joint']['consistent'] else None
        result.update(status='complete', wire=wire, wire_sha256=sha(canonical(decoded.document).encode('utf-8')),
                      events=len(decoded.document['events']), snapshots=len(decoded.frames),
                      observations_sha256=sha(canonical(observations(decoded)).encode('utf-8')),
                      baseline_observations_sha256=baseline['observations_sha256'],
                      consistent=verdict, baseline_consistent=baseline['joint']['consistent'], certificate_valid=certificate)
    except Exception as error:
        result.update(status='invalid_trace' if phase == 'parse' else 'analysis_error', error_phase=phase,
                      error_type=type(error).__name__, error_detail=str(error))
    return result


def control_results():
    doc = json.loads((ROOT / CONTROLS).read_text())
    controls = doc['controls']
    if doc['schema_version'] != 'trace-controls-v1' or len(controls) != 30 or len({c['id'] for c in controls}) != 30:
        raise ValueError('thirty exact controls required')
    results = []
    for control in controls:
        actual = classification(control['wire'])
        binding = matches_source(control['wire'], control['source_wire']) if control['source_wire'] is not None else None
        results.append(dict(id=control['id'], expected_classification=control['expected_classification'],
                            expected_binding=control['expected_binding'], binding=binding, **actual))
    return results


def empty_summary():
    groups = {'dual-v1': ('ab', 'ba'), 'third-v1': ('before', 'between', 'after')}
    fields = ('histories', 'complete', 'analysis_errors', 'original_infrastructure_errors', 'valid_traces', 'invalid_traces',
              'events', 'snapshots', 'consistent', 'baseline_disagreements', 'adapter_disagreements',
              'positive_certificates', 'certificate_failures')
    return {corpus: {mode: {group: dict.fromkeys(fields, 0) for group in names}
                     for mode in ('erase_only', 'cached_floor', 'atomic_floor')} for corpus, names in groups.items()}


def add_record(summary, result):
    group = summary[result['corpus']][result['mode']][result['group']]
    group['histories'] += 1
    if result['status'] != 'complete':
        group['invalid_traces'] += result['status'] == 'invalid_trace'
        group['original_infrastructure_errors' if result['status'] == 'original_infrastructure_error' else 'analysis_errors'] += 1
        return
    group['complete'] += 1
    group['valid_traces'] += 1
    group['events'] += result['events']
    group['snapshots'] += result['snapshots']
    group['consistent'] += result['consistent']
    group['baseline_disagreements'] += result['consistent'] != result['baseline_consistent']
    group['adapter_disagreements'] += result['observations_sha256'] != result['baseline_observations_sha256']
    group['positive_certificates'] += result['certificate_valid'] is True
    group['certificate_failures'] += result['baseline_consistent'] and result['certificate_valid'] is not True


def criteria(summary, controls):
    groups = [v for corpus in summary.values() for mode in corpus.values() for v in mode.values()]
    safe = [v for corpus in summary.values() for v in corpus['atomic_floor'].values()]
    gaps = {c['id'] for c in controls if c['classification'] == 'consistent' and c['binding'] is False}
    return dict(complete_valid_exports=sum(v['histories'] for v in groups) == 5832 and all(v['valid_traces'] == v['histories'] for v in groups),
                independent_model_agreement=all(v['baseline_disagreements'] == 0 for v in groups),
                adapter_agreement=all(v['adapter_disagreements'] == 0 for v in groups),
                positive_certificate_replay=all(v['certificate_failures'] == 0 and v['positive_certificates'] == v['consistent'] for v in groups),
                expected_controls_and_binding_limits=len(controls) == 30 and all(c['classification'] == c['expected_classification'] and canonical(c['binding']) == canonical(c['expected_binding']) for c in controls)
                    and gaps == {'unbound_snapshot_omission', 'unbound_coherent_rewrite'},
                atomic_whole_history=all(v['consistent'] == v['histories'] for v in safe))


def verify(path):
    path = Path(path)
    metadata = json.loads(path.read_text())
    manifest = load_manifest()
    verify_inputs(metadata['freeze_commit'], manifest)
    if metadata['base_commit'] != BASE or metadata['manifest_sha256'] != sha((ROOT / DATASET).read_bytes()) or set(metadata['source_sha256']) != set(SOURCES):
        raise ValueError('analysis identities or source coverage changed')
    for name, digest in metadata['source_sha256'].items():
        if sha((ROOT / name).read_bytes()) != digest:
            raise ValueError('analysis source changed: ' + name)
    name = metadata['results_file']
    if type(name) is not str or Path(name).name != name:
        raise ValueError('local raw filename required')
    raw = path.parent / name
    if sha(raw.read_bytes()) != metadata['results_sha256']:
        raise ValueError('analysis archive identity changed')
    baseline = verify_baseline()
    controls, summary = control_results(), empty_summary()
    with gzip.open(raw, 'rt', encoding='utf-8') as stream:
        for binding, row, previous in source_rows():
            line = stream.readline()
            if not line:
                raise ValueError('missing external analysis row')
            actual, expected = json.loads(line), analyze(binding, row, previous)
            if expected['status'] == 'complete':
                if not matches_source(actual['wire'], expected['wire']):
                    raise ValueError('external trace differs from pinned source export')
                actual['wire'] = canonical(read_trace(actual['wire']).document)
            if canonical(actual) != canonical(expected):
                raise ValueError('external analysis contradicts pinned source: ' + binding['case_id'])
            add_record(summary, expected)
        if stream.read():
            raise ValueError('extra external analysis rows')
    if canonical(summary) != canonical(metadata['summary']) or canonical(controls) != canonical(metadata['controls']) or canonical(baseline) != canonical(metadata['baseline_verification']):
        raise ValueError('analysis summary, controls or baseline changed')
    checks = criteria(summary, controls)
    return dict(summary=summary, controls=controls, baseline_verification=baseline, criteria=checks,
                all_criteria_passed=all(checks.values()))


if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('metadata', type=Path)
    result = verify(parser.parse_args().metadata)
    print(json.dumps(result, indent=2, ensure_ascii=False))
    raise SystemExit(0 if result['all_criteria_passed'] else 1)
