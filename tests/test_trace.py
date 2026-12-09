import ast
import copy
from dataclasses import FrozenInstanceError
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from experiments.external_trace import (read_trace, observations, has_witness, check_certificate,
    classification, matches_source)
from experiments.trace_export import export_row
from experiments.trace_spec import Machine, transition, canonical
from experiments import verify_trace_results as analysis
from experiments.verify_joint_results import control_analysis as previous_controls
from experiments.verify_exploration import initial_spec, apply_spec

FREEZE = '952ec039c9881a9ab27fffeb094f8d4eaf74159b'


def controls():
    return json.loads((analysis.ROOT / analysis.CONTROLS).read_text())['controls']


def control(name):
    return copy.deepcopy(next(c for c in controls() if c['id'] == name))


def base_document():
    return json.loads(control('joint_pending_then_recorded')['wire'])


def renumber(document):
    for i, event in enumerate(document['events']):
        event['seq'] = i
    return canonical(document)


def request(key='a', token=1, owner=2, epoch=1):
    return dict(recovery_epoch=epoch, request_id=key, expected_token=token, owner=owner)


class ExternalControlTests(unittest.TestCase):
    def test_all_thirty_frozen_controls_match_classification_and_binding(self):
        results = analysis.control_results()
        self.assertEqual(len(results), 30)
        for result in results:
            self.assertEqual(result['classification'], result['expected_classification'], result['id'])
            self.assertEqual(result['binding'], result['expected_binding'], result['id'])

    def test_inconsistent_api_outcome_is_distinct_from_invalid_wire(self):
        self.assertEqual(classification(control('joint_invalid_first_reply')['wire'])['classification'], 'inconsistent')
        self.assertEqual(classification(control('duplicate_invocation')['wire'])['classification'], 'invalid')

    def test_standalone_witness_cannot_establish_snapshot_completeness(self):
        c = control('unbound_snapshot_omission')
        self.assertFalse(has_witness(read_trace(c['source_wire'])))
        self.assertTrue(has_witness(read_trace(c['wire'])))
        self.assertFalse(matches_source(c['wire'], c['source_wire']))

    def test_coherent_rewrite_is_consistent_but_has_another_source_identity(self):
        c = control('unbound_coherent_rewrite')
        self.assertTrue(has_witness(read_trace(c['source_wire'])))
        self.assertTrue(has_witness(read_trace(c['wire'])))
        self.assertFalse(matches_source(c['wire'], c['source_wire']))

    def test_formatting_and_unicode_escapes_preserve_binding(self):
        for name in ('pretty_json', 'reordered_object_keys', 'escaped_unicode'):
            c = control(name)
            self.assertTrue(matches_source(c['wire'], c['source_wire']))


class ExternalSchemaTests(unittest.TestCase):
    def test_duplicate_keys_at_nested_depth_and_nonfinite_numbers_fail(self):
        wire = control('joint_pending_then_recorded')['wire']
        for bad in (wire.replace('"owner":2', '"owner":2,"owner":2', 1),
                    wire.replace('"owner":2', '"owner":Infinity', 1)):
            with self.assertRaises(ValueError):
                read_trace(bad)

    def test_boolean_and_float_sequence_time_and_numeric_inputs_fail(self):
        for key in ('seq', 'time'):
            for value in (True, 1.0):
                d = base_document()
                d['events'][1][key] = value
                with self.assertRaises(ValueError):
                    read_trace(canonical(d))
        for value in (True, 2.0, 0, -1, 2**63):
            d = base_document()
            d['events'][1]['input']['owner'] = value
            with self.assertRaises(ValueError):
                read_trace(canonical(d))

    def test_unknown_fields_methods_and_reply_shapes_are_invalid(self):
        for target in ('envelope', 'event', 'input', 'state', 'output'):
            d = base_document()
            if target == 'envelope': d['extra'] = True
            elif target == 'event': d['events'][1]['extra'] = True
            elif target == 'input': d['events'][1]['input']['extra'] = True
            elif target == 'state': d['events'][0]['state']['extra'] = True
            else: d['events'][3]['output'] = []
            with self.assertRaises(ValueError):
                read_trace(canonical(d))

    def test_initial_and_terminal_snapshot_are_required(self):
        for index in (0, -1):
            d = base_document()
            del d['events'][index]
            with self.assertRaises(ValueError):
                read_trace(renumber(d))

    def test_call_snapshot_and_event_bounds_fail_without_pruning(self):
        d = base_document()
        initial = copy.deepcopy(d['events'][0])
        snapshots = dict(schema_version=d['schema_version'], events=[copy.deepcopy(initial) for _ in range(17)])
        with self.assertRaises(ValueError): read_trace(renumber(snapshots))
        events = dict(schema_version=d['schema_version'], events=[copy.deepcopy(initial) for _ in range(27)])
        with self.assertRaises(ValueError): read_trace(renumber(events))
        calls = [dict(kind='invoke', time=1, call=str(i), method='advance_epoch', input=dict(expected_epoch=1)) for i in range(6)]
        too_many = dict(schema_version=d['schema_version'], events=[initial] + calls + [dict(kind='snapshot', time=2, state=initial['state'])])
        with self.assertRaises(ValueError): read_trace(renumber(too_many))

    def test_non_utf8_and_control_character_request_ids_are_invalid(self):
        for value in ('', 'a\n', '\ud800', 'x' * 129):
            d = base_document()
            d['events'][1]['input']['request_id'] = value
            with self.assertRaises((ValueError, UnicodeError)):
                read_trace(json.dumps(d))

    def test_weak_projection_membership_is_semantic_not_schema_validation(self):
        d = base_document()
        d['events'][-1]['state']['active_recovery_epoch'] = 2
        trace = read_trace(canonical(d))
        self.assertFalse(has_witness(trace))

    def test_equal_clock_event_order_preserves_completed_before_invoked(self):
        d = json.loads(control('unbound_snapshot_omission')['wire'])
        a, b = [e for e in d['events'] if e['kind'] == 'invoke']
        replies = {e['call']: e for e in d['events'] if e['kind'] == 'return'}
        middle = [a, replies['A'], b, replies['B']]
        for event in middle: event['time'] = 1
        d['events'] = [d['events'][0]] + middle + [d['events'][-1]]
        self.assertFalse(has_witness(read_trace(renumber(d))))

    def test_decoded_pending_frames_cannot_alias_later_reply_or_input_changes(self):
        trace = read_trace(control('joint_pending_then_recorded')['wire'])
        obs = observations(trace)
        self.assertIsNone(obs[1]['history'][0]['answer'])
        self.assertIsNotNone(obs[-1]['history'][0]['answer'])
        obs[-1]['history'][0]['request']['owner'] = 90
        trace.document['events'][1]['input']['owner'] = 91
        self.assertEqual(obs[1]['history'][0]['request']['owner'], 2)
        self.assertEqual(trace.calls[0].request['owner'], 2)


class SeparateTransitionTests(unittest.TestCase):
    def test_machine_and_receipt_state_are_immutable(self):
        original = Machine()
        changed, reply = transition(original, 'replace_once', request())
        self.assertEqual(original, Machine())
        with self.assertRaises(FrozenInstanceError): changed.epoch = 7
        reply['outcome']['lease']['owner'] = 99
        self.assertEqual(json.loads(changed.receipts[0].outcome)['lease']['owner'], 2)

    def test_retirement_closes_old_request_space_but_keeps_grants(self):
        state, first = transition(Machine(), 'replace_once', request())
        same, replay = transition(state, 'replace_once', request())
        self.assertEqual(same, state)
        self.assertEqual(replay['outcome'], first['outcome'])
        advanced, reply = transition(state, 'advance_epoch', dict(expected_epoch=1))
        self.assertEqual(reply, dict(status='advanced', previous_epoch=1, active_recovery_epoch=2, removed_receipts=1))
        self.assertEqual(advanced.grants, state.grants)
        retired, reply = transition(advanced, 'replace_once', request())
        self.assertEqual(retired, advanced)
        self.assertEqual(reply, dict(status='retired', recovery_epoch=1, request_id='a', active_recovery_epoch=2))

    def test_first_conflict_result_is_bound_and_never_refreshes_authority(self):
        state, original = transition(Machine(), 'replace_once', request(token=8))
        state, _ = transition(state, 'replace_once', request(key='b'))
        same, replay = transition(state, 'replace_once', request(token=8))
        self.assertEqual(replay['outcome'], original['outcome'])
        self.assertEqual(replay['outcome']['lease'], dict(owner=1, token=1))
        self.assertEqual(same.owner, 2)
        _, collision = transition(state, 'replace_once', request(token=8, owner=3))
        self.assertEqual(collision['status'], 'request_conflict')

    def test_lookup_precedes_capacity_and_capacity_precedes_closed_target(self):
        state, _ = transition(Machine(), 'replace_once', request())
        state, _ = transition(state, 'replace_once', request(key='b'))
        _, replay = transition(state, 'replace_once', request())
        self.assertEqual(replay['status'], 'replayed')
        closed, _ = transition(state, 'migrate_once', state.authority())
        same, full = transition(closed, 'replace_once', request(key='c'))
        self.assertEqual(full['status'], 'capacity_exhausted')
        self.assertEqual(same, closed)
        advanced, _ = transition(closed, 'advance_epoch', dict(expected_epoch=1))
        retained, finished = transition(advanced, 'replace_once', request(key='c', epoch=2))
        self.assertEqual(finished['outcome'], dict(status='completed', active_epoch=2))
        self.assertEqual(len(retained.receipts), 1)

    def test_exact_busy_is_no_effect_but_extra_fields_do_not_match(self):
        for method, data in (('replace_once', request()), ('advance_epoch', dict(expected_epoch=1)), ('migrate_once', dict(owner=1, token=1))):
            state, output = transition(Machine(), method, data, dict(status='busy'))
            self.assertEqual(state, Machine())
            self.assertEqual(output['sqlite_errorcode'], 5)
        d = json.loads(control('joint_delayed_busy')['wire'])
        next(e for e in d['events'] if e['kind'] == 'return')['output']['extra'] = True
        self.assertFalse(has_witness(read_trace(canonical(d))))

    def test_migration_returns_historical_completion_without_reinstalling_authority(self):
        initial = Machine()
        same, stale = transition(initial, 'migrate_once', dict(owner=2, token=1))
        self.assertEqual(stale, dict(status='stale_lease', active_epoch=1))
        self.assertEqual(same, initial)
        closed, reply = transition(initial, 'migrate_once', dict(owner=1, token=1))
        self.assertEqual(reply, dict(status='migrated', active_epoch=2, owner=1, token=1))
        same, done = transition(closed, 'migrate_once', dict(owner=7, token=9))
        self.assertEqual(same, closed)
        self.assertEqual(done, dict(status='completed', active_epoch=2))

    def test_deterministic_short_api_paths_crosscheck_the_separate_implementation(self):
        templates = [('replace_once', request()), ('replace_once', request(owner=3)), ('replace_once', request(key='b')),
                     ('replace_once', request(epoch=2)), ('advance_epoch', dict(expected_epoch=1)),
                     ('advance_epoch', dict(expected_epoch=2)), ('migrate_once', dict(owner=1, token=1))]
        roles = {'replace_once': 'replace', 'advance_epoch': 'advance', 'migrate_once': 'close'}
        for path in itertools.product(templates, repeat=3):
            new, old = Machine(), initial_spec()
            for method, data in path:
                new, reply = transition(new, method, data)
                old, expected = apply_spec(old, dict(role=roles[method], request=data, answer=None))
                self.assertEqual(canonical(reply), canonical(expected))
                visible = new.visible()
                self.assertEqual(canonical(old), canonical(dict(floor=visible['active_recovery_epoch'], lease=visible['authority'],
                    target=visible['publication_epoch'], grants=visible['grants'], results=visible['receipts'])))


class ExternalCertificateTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.certificates = {c['id']: c['joint']['witness'] for c in previous_controls() if c['joint']['consistent']}

    def test_all_positive_previous_controls_replay_in_the_new_model(self):
        for name, certificate in self.certificates.items():
            self.assertTrue(check_certificate(read_trace(control('joint_' + name)['wire']), certificate), name)

    def test_certificate_mutations_cannot_change_order_time_cuts_or_answers(self):
        original = self.certificates['pending_then_recorded']
        trace = read_trace(control('joint_pending_then_recorded')['wire'])
        for field, value in (('order', ['unknown']), ('times', [True]), ('times', [0]), ('cuts', [0, 0, 1]), ('cuts', [False, 1, 1]), ('answers', [dict(status='busy')])):
            certificate = copy.deepcopy(original)
            certificate[field] = value
            self.assertFalse(check_certificate(trace, certificate), field)

    def test_replied_calls_cannot_be_omitted_or_duplicated_and_crashes_cannot_be_deferred(self):
        trace = read_trace(control('joint_pending_then_recorded')['wire'])
        c = copy.deepcopy(self.certificates['pending_then_recorded'])
        c['omitted'] = ['A']
        self.assertFalse(check_certificate(trace, c))
        trace = read_trace(control('joint_crash_without_effect')['wire'])
        c = copy.deepcopy(self.certificates['crash_without_effect'])
        c['deferred'], c['omitted'] = c['omitted'], []
        self.assertFalse(check_certificate(trace, c))

    def test_certificate_replay_does_not_call_search(self):
        trace = read_trace(control('joint_pending_then_recorded')['wire'])
        with patch('experiments.external_trace.has_witness', side_effect=AssertionError('search must not run')):
            self.assertTrue(check_certificate(trace, self.certificates['pending_then_recorded']))


class ExternalRetainedEvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.samples = []
        cases = {'d-0-2-0-0-0-0-ab', 'd-0-2-0-0-0-0-ba', 't-0-0-0-0-0-0-1-before',
                 't-0-0-0-0-0-0-1-after', 't-1-2-0-1-1-0-0-between'}
        for binding, row, baseline in analysis.source_rows():
            if binding['case_id'] in cases:
                cls.samples.append((binding, row, baseline))
            if len(cls.samples) == 15:
                break
        if len(cls.samples) != 15:
            raise AssertionError('fifteen retained samples required')

    def sample(self):
        return copy.deepcopy(next(s for s in self.samples if s[0]['mode'] == 'atomic_floor'))

    def test_source_freeze_and_all_six_retained_pins_match(self):
        analysis.verify_inputs(FREEZE, analysis.load_manifest())

    def test_sampled_export_digest_model_and_certificates_match_the_baseline(self):
        for sample in self.samples:
            result = analysis.analyze(*sample)
            self.assertEqual(result['status'], 'complete')
            self.assertEqual(result['observations_sha256'], result['baseline_observations_sha256'])
            self.assertEqual(result['consistent'], result['baseline_consistent'])
            self.assertIsNot(result['certificate_valid'], False)

    def test_export_and_analysis_cannot_mutate_retained_rows(self):
        sample = self.sample()
        before = canonical(sample)
        analysis.analyze(*sample)
        self.assertEqual(canonical(sample), before)

    def test_independent_core_imports_no_original_model_adapter_or_mechanism(self):
        allowed = {'__future__', 'dataclasses', 'copy', 'itertools', 'json', 'experiments.trace_spec'}
        for name in ('trace_spec.py', 'external_trace.py', 'trace_export.py'):
            tree = ast.parse((analysis.ROOT / 'experiments' / name).read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.ImportFrom): self.assertIn(node.module, allowed)
                elif isinstance(node, ast.Import):
                    for imported in node.names: self.assertIn(imported.name, allowed)

    def test_export_failure_and_invalid_wire_remain_in_denominator(self):
        for exported, status in ((RuntimeError('injected'), 'analysis_error'), ('{}', 'invalid_trace')):
            with patch('experiments.verify_trace_results.export_row', side_effect=exported if isinstance(exported, Exception) else None,
                       return_value=exported if isinstance(exported, str) else None):
                result = analysis.analyze(*self.sample())
            self.assertEqual(result['status'], status)
            summary = analysis.empty_summary()
            analysis.add_record(summary, result)
            group = summary['dual-v1']['atomic_floor']['ab']
            self.assertEqual(group['histories'], 1)
            self.assertEqual(group['analysis_errors'], 1)

    def test_model_adapter_and_certificate_disagreements_fail_acceptance(self):
        targets = [('has_witness', False, 'independent_model_agreement'),
                   ('check_certificate', False, 'positive_certificate_replay'),
                   ('observations', [], 'adapter_agreement')]
        for function, value, criterion in targets:
            with patch('experiments.verify_trace_results.' + function, return_value=value):
                result = analysis.analyze(*self.sample())
            summary = analysis.empty_summary()
            analysis.add_record(summary, result)
            self.assertFalse(analysis.criteria(summary, analysis.control_results())[criterion])

    def test_manifest_domains_and_retained_pin_mutations_fail(self):
        manifest = analysis.load_manifest()
        for key, value in (('max_calls', True), ('max_events', 27), ('expected_records', 5831)):
            changed = copy.deepcopy(manifest)
            changed[key] = value
            with tempfile.TemporaryDirectory() as directory:
                path = Path(directory) / 'manifest.json'
                path.write_text(json.dumps(changed))
                with self.assertRaises(ValueError): analysis.load_manifest(path)
        manifest['pinned'][0]['sha256'] = '0' * 64
        with self.assertRaises(ValueError): analysis.verify_inputs(FREEZE, manifest)

    def metadata(self, raw):
        return dict(base_commit=analysis.BASE, freeze_commit=FREEZE, manifest_sha256=analysis.sha((analysis.ROOT / analysis.DATASET).read_bytes()),
                    source_sha256={n: analysis.sha((analysis.ROOT / n).read_bytes()) for n in analysis.SOURCES},
                    results_file=raw.name, results_sha256=analysis.sha(raw.read_bytes()), controls=[], summary=analysis.empty_summary(), baseline_verification={})

    def test_bad_archive_source_manifest_path_and_ancestry_fail_before_baseline_replay(self):
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / 'records.gz'
            raw.write_bytes(gzip.compress(b''))
            valid = self.metadata(raw)
            path = Path(directory) / 'metadata.json'
            for key, value in (('results_sha256', '0' * 64), ('manifest_sha256', '0' * 64), ('source_sha256', {}),
                               ('results_file', '../elsewhere.gz'), ('freeze_commit', analysis.BASE)):
                meta = copy.deepcopy(valid)
                meta[key] = value
                path.write_text(json.dumps(meta))
                with patch('experiments.verify_trace_results.verify_baseline', side_effect=AssertionError('too late')):
                    with self.assertRaises(ValueError): analysis.verify(path)

    def test_recomputed_archive_hash_cannot_hide_a_source_snapshot_omission(self):
        sample = self.sample()
        result = analysis.analyze(*sample)
        doc = json.loads(result['wire'])
        index = next(i for i, e in enumerate(doc['events'][1:], 1) if e['kind'] == 'snapshot')
        del doc['events'][index]
        result['wire'] = renumber(doc)
        self.assertTrue(has_witness(read_trace(result['wire'])))
        result['wire_sha256'] = analysis.sha(result['wire'].encode())
        with tempfile.TemporaryDirectory() as directory:
            raw = Path(directory) / 'records.gz'
            raw.write_bytes(gzip.compress((json.dumps(result) + '\n').encode()))
            path = Path(directory) / 'metadata.json'
            path.write_text(json.dumps(self.metadata(raw)))
            with patch('experiments.verify_trace_results.verify_baseline', return_value={}), \
                 patch('experiments.verify_trace_results.source_rows', return_value=iter([sample])), \
                 patch('experiments.verify_trace_results.control_results', return_value=[]):
                with self.assertRaisesRegex(ValueError, 'differs from pinned source'):
                    analysis.verify(path)


if __name__ == '__main__':
    unittest.main()
