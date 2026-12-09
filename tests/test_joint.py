import ast
import copy
import gzip
import hashlib
import itertools
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from experiments.joint_history import joint_witness,validate_observations,initial_spec,apply_spec,encode
from experiments.joint_oracle import exhaustive_joint,check_certificate
from experiments.joint_observations import observations_from_row
from experiments.verify_joint_results import ROOT,DATASET,CONTROLS,SOURCES,load_manifest,verify_inputs,source_rows,analyze_source,control_analysis,empty_summary,add_record,criteria_for,verify
from experiments.verify_exploration import linearize

BASE='508ab38dc8d3b88c039f43d92bc5a39047ba1283'
FREEZE='3c868f988ab2007ec5c610e58e22d9cd5ce1b088'


def controls():return json.loads((ROOT/CONTROLS).read_text())['controls']
def control(name):return copy.deepcopy(next(c for c in controls() if c['id']==name))
def history(name='pending_then_recorded'):return control(name)['observations']


class JointFrontierTests(unittest.TestCase):
 def test_all_frozen_controls_match_both_algorithms_and_certificates(self):
  for c in controls():
   observations=c['observations'];validate_observations(observations)
   self.assertEqual(all(linearize(o['history'],o['state']) is not None for o in observations),c['expected_local'])
   result=joint_witness(observations);self.assertEqual(result['consistent'],c['expected_joint']);self.assertEqual(exhaustive_joint(observations),c['expected_joint'])
   if result['consistent']:self.assertTrue(check_certificate(observations,result['witness']))

 def test_visible_producer_cannot_be_reassigned_to_later_caller(self):
  observations=history('producer_swap');self.assertTrue(all(linearize(o['history'],o['state']) is not None for o in observations))
  result=joint_witness(observations);self.assertFalse(result['consistent']);self.assertEqual(result['first_failure'],2)

 def test_crash_cannot_erase_an_already_visible_effect(self):
  observations=history('forgotten_effect');self.assertTrue(all(linearize(o['history'],o['state']) is not None for o in observations))
  self.assertFalse(joint_witness(observations)['consistent']);self.assertFalse(exhaustive_joint(observations))

 def test_equal_states_keep_both_possible_producer_identities(self):
  for name in ('producer_a_resolved','producer_b_resolved'):
   result=joint_witness(history(name));self.assertTrue(result['consistent']);self.assertGreater(result['frontier_sizes'][1],1)
   self.assertTrue(check_certificate(history(name),result['witness']))

 def test_no_effect_read_branch_can_return_after_retirement(self):
  observations=history('late_replay');result=joint_witness(observations);self.assertTrue(result['consistent'])
  order=result['witness']['order'];self.assertLess(order.index('R'),order.index('E'));self.assertTrue(check_certificate(observations,result['witness']))

 def test_delayed_busy_does_not_require_an_earlier_effect(self):
  result=joint_witness(history('delayed_busy'));self.assertTrue(result['consistent']);self.assertEqual(result['witness']['answers'][-1]['status'],'busy')

 def test_crashes_with_and_without_effects_remain_distinct(self):
  absent=joint_witness(history('crash_without_effect'))['witness'];present=joint_witness(history('crash_with_effect'))['witness']
  self.assertEqual(absent['omitted'],['A']);self.assertIn('A',present['order']);self.assertEqual(present['omitted'],[])

 def test_engine_and_witness_do_not_mutate_observations(self):
  observations=history();before=encode(observations);result=joint_witness(observations);self.assertEqual(encode(observations),before)
  result['witness']['answers'][0]['outcome']['lease']['token']=999;self.assertEqual(encode(observations),before)
  self.assertTrue(check_certificate(observations,joint_witness(observations)['witness']))

 def test_boolean_time_and_input_types_are_not_integers(self):
  for mutation in ('time','start','end','owner','epoch','target'):
   observations=history()
   if mutation=='time':observations[1]['time']=True
   elif mutation in ('start','end'):observations[-1]['history'][0][mutation]=True
   elif mutation=='owner':observations[1]['history'][0]['request']['owner']=True
   elif mutation=='epoch':observations[1]['state']['floor']=True
   else:observations[1]['state']['target']=True
   with self.assertRaises(ValueError):joint_witness(observations)

 def test_history_cannot_disappear_refresh_inputs_or_rewrite_completion(self):
  for mutation in ('missing','input','completed'):
   observations=history('changed_intent')
   if mutation=='missing':observations[-1]['history']=[]
   elif mutation=='input':observations[-1]['history'][0]['request']['owner']=99
   else:observations[-1]['history'][0]['answer']['status']='replayed'
   with self.assertRaises(ValueError):joint_witness(observations)

 def test_future_invocations_and_retroactive_endpoints_are_rejected(self):
  observations=history();observations[1]['history'][0]['start']=3
  with self.assertRaises(ValueError):joint_witness(observations)
  observations=history();observations[-1]['history'][0]['end']=2
  with self.assertRaises(ValueError):joint_witness(observations)

 def test_duplicate_ids_and_bounds_are_rejected_without_pruning(self):
  observations=history('producer_a_resolved');observations[1]['history'][1]['id']='A'
  with self.assertRaises(ValueError):joint_witness(observations)
  observations=history();observations.extend(copy.deepcopy(observations[-1]) for _ in range(14))
  with self.assertRaises(ValueError):joint_witness(observations)
  observations=history();observations[1]['history']=[dict(id=str(i),role='advance',request=dict(expected_epoch=1),start=1,end=None,answer=None) for i in range(6)]
  with self.assertRaises(ValueError):joint_witness(observations)

 def test_unknown_roles_and_non_utf8_ids_are_rejected(self):
  for role in ([],None,'unknown'):
   observations=history();observations[1]['history'][0]['role']=role
   with self.assertRaises(ValueError):joint_witness(observations)
  observations=history();observations[1]['history'][0]['request']['request_id']='\ud800'
  with self.assertRaises(ValueError):joint_witness(observations)

 def test_deterministic_small_state_crosscheck_covers_contradictory_snapshots(self):
  zero=initial_spec();observations0=dict(time=0,history=[],state=zero)
  for distinct in (False,True):
   a=dict(id='A',role='replace',request=dict(recovery_epoch=1,request_id='α',expected_token=1,owner=2),start=1,end=None,answer=None)
   b={**copy.deepcopy(a),'id':'B','start':2}
   if distinct:b['request'].update(request_id='b',owner=3)
   after_a,_=apply_spec(zero,a);after_b,_=apply_spec(zero,b)
   finals=[]
   for order in ((a,b),(b,a)):
    s=zero;answers={}
    for c in order:s,answers[c['id']]=apply_spec(s,c)
    finals.append((s,answers))
   for early,(final,answers) in itertools.product((zero,after_a,after_b,finals[0][0]),finals):
    finished=[{**copy.deepcopy(a),'end':6,'answer':answers['A']},{**copy.deepcopy(b),'end':5,'answer':answers['B']}]
    observations=[copy.deepcopy(observations0),dict(time=3,history=copy.deepcopy([a,b]),state=copy.deepcopy(early)),dict(time=7,history=finished,state=copy.deepcopy(final))]
    result=joint_witness(observations);self.assertEqual(result['consistent'],exhaustive_joint(observations))
    if result['consistent']:self.assertTrue(check_certificate(observations,result['witness']))


class JointCertificateTests(unittest.TestCase):
 def test_order_cuts_times_answers_and_identity_mutations_fail(self):
  observations=history('late_replay');original=joint_witness(observations)['witness']
  for mutation in ('order','cut','time','answer','identity'):
   witness=copy.deepcopy(original)
   if mutation=='order':witness['order'][0],witness['order'][1]=witness['order'][1],witness['order'][0]
   elif mutation=='cut':witness['cuts'][1]=0
   elif mutation=='time':witness['times'][0]=999
   elif mutation=='answer':witness['answers'][0]['outcome']['lease']['token']=999
   else:witness['order'][0]='missing'
   self.assertFalse(check_certificate(observations,witness))

 def test_boolean_cut_and_effect_time_are_rejected(self):
  observations=history();original=joint_witness(observations)['witness']
  for field in ('cuts','times'):
   witness=copy.deepcopy(original);witness[field][0]=True;self.assertFalse(check_certificate(observations,witness))

 def test_replied_calls_cannot_be_omitted_or_applied_twice(self):
  observations=history();witness=joint_witness(observations)['witness'];witness['omitted']=['A'];self.assertFalse(check_certificate(observations,witness))
  witness=joint_witness(observations)['witness'];witness['order'].append('A');witness['times'].append(4);witness['answers'].append(witness['answers'][0]);self.assertFalse(check_certificate(observations,witness))

 def test_crashed_calls_cannot_be_deferred_past_termination(self):
  observations=history('crash_without_effect');witness=joint_witness(observations)['witness'];witness['deferred']=witness['omitted'];witness['omitted']=[]
  self.assertFalse(check_certificate(observations,witness))


class JointRetainedEvidenceTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.g=load_manifest();cls.samples={}
  names={'d-0-2-0-0-0-0-ab','d-0-2-0-0-0-0-ba','t-0-0-0-0-0-0-1-before','t-0-0-0-0-0-0-1-after','t-1-2-0-1-1-0-0-between'}
  for binding,row,case,grammar in source_rows(cls.g):
   if binding['case_id'] in names:cls.samples[(binding['case_id'],binding['mode'])]=(binding,row,case,grammar)
 def sample(self,name='d-0-2-0-0-0-0-ab',mode='atomic_floor'):return copy.deepcopy(self.samples[(name,mode)])

 def test_pinned_original_inputs_and_freeze_are_verified(self):
  verify_inputs(BASE,FREEZE,self.g)
  with self.assertRaises(ValueError):verify_inputs(BASE,BASE,self.g)
  with self.assertRaises(ValueError):verify_inputs(True,FREEZE,self.g)

 def test_corpus_hash_pin_mutation_is_rejected(self):
  g=copy.deepcopy(self.g);g['corpora'][0]['results_sha256']='0'*64
  with self.assertRaisesRegex(ValueError,'retained evidence'):verify_inputs(BASE,FREEZE,g)

 def test_adapter_preserves_pending_history_without_future_reply_aliasing(self):
  _,row,_,_=self.sample();observations=observations_from_row(row)
  self.assertIsNone(observations[1]['history'][0]['answer']);self.assertIsNotNone(observations[-1]['history'][0]['answer'])
  observations[-1]['history'][0]['request']['owner']=999
  self.assertEqual(observations[1]['history'][0]['request']['owner'],2);self.assertEqual(row['steps'][0]['action']['request']['owner'],2)

 def test_each_sampled_source_row_agrees_across_local_joint_oracle_and_certificate(self):
  for sample in self.samples.values():
   r=analyze_source(*sample);self.assertEqual(r['status'],'complete');self.assertEqual(r['joint']['consistent'],r['oracle_consistent']);self.assertIsNot(r['certificate_valid'],False)
   self.assertFalse(r['joint']['consistent'] and not r['local_consistent'])

 def test_readonly_reanalysis_leaves_source_row_unchanged(self):
  sample=self.sample();before=encode(sample[1]);analyze_source(*sample);self.assertEqual(encode(sample[1]),before)

 def test_analysis_failure_keeps_its_history_in_denominator(self):
  sample=self.sample()
  with patch('experiments.verify_joint_results.joint_witness',side_effect=RuntimeError('injected')):r=analyze_source(*sample)
  self.assertEqual(r['status'],'analysis_error');summary=empty_summary(self.g);add_record(summary,r)
  group=summary['dual-v1']['atomic_floor']['ab'];self.assertEqual(group['histories'],1);self.assertEqual(group['analysis_errors'],1)

 def test_original_infrastructure_failure_is_retained(self):
  binding,row,case,g=self.sample();row.update(status='infrastructure_error',measures=None,error_type='OSError')
  r=analyze_source(binding,row,case,g);self.assertEqual(r['status'],'original_infrastructure_error')
  summary=empty_summary(self.g);add_record(summary,r);self.assertEqual(summary['dual-v1']['atomic_floor']['ab']['original_infrastructure_errors'],1)

 def test_oracle_disagreement_is_not_a_successful_analysis(self):
  with patch('experiments.verify_joint_results.exhaustive_joint',return_value=False):r=analyze_source(*self.sample())
  summary=empty_summary(self.g);add_record(summary,r);self.assertEqual(summary['dual-v1']['atomic_floor']['ab']['oracle_disagreements'],1)
  self.assertFalse(criteria_for(self.g,summary,control_analysis())['frontier_oracle_agreement'])

 def test_invalid_certificate_is_counted_as_failure(self):
  with patch('experiments.verify_joint_results.check_certificate',return_value=False):r=analyze_source(*self.sample())
  summary=empty_summary(self.g);add_record(summary,r);self.assertEqual(summary['dual-v1']['atomic_floor']['ab']['certificate_failures'],1)
  self.assertFalse(criteria_for(self.g,summary,control_analysis())['positive_certificates'])

 def test_lost_adapter_observation_is_rejected(self):
  sample=self.sample();observations=observations_from_row(sample[1])[1:]
  with patch('experiments.verify_joint_results.observations_from_row',return_value=observations):r=analyze_source(*sample)
  self.assertEqual(r['status'],'analysis_error');self.assertEqual(r['error_phase'],'adapter')

 def test_controls_are_separate_and_contain_exactly_the_two_planned_gaps(self):
  rows=control_analysis();gaps={r['id'] for r in rows if r['local_consistent'] and not r['joint']['consistent']}
  self.assertEqual(gaps,{'producer_swap','forgotten_effect'});self.assertEqual(len(rows),12)

 def test_manifest_bounds_and_corpus_identity_are_exact(self):
  for key,value in (('max_calls',True),('expected_records',5831),('controls','elsewhere.json')):
   g=copy.deepcopy(self.g);g[key]=value
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'manifest.json';p.write_text(json.dumps(g))
    with self.assertRaises(ValueError):load_manifest(p)

 def metadata(self,raw):
  return dict(base_commit=BASE,freeze_commit=FREEZE,results_file=raw.name,results_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),dataset_sha256=hashlib.sha256(DATASET.read_bytes()).hexdigest(),source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in SOURCES},controls=[],summary=empty_summary(self.g),original_verifications={})

 def test_hash_source_reference_freeze_and_path_errors_fail_before_replay(self):
  with tempfile.TemporaryDirectory() as d:
   raw=Path(d)/'analysis.jsonl.gz';raw.write_bytes(gzip.compress(b'',mtime=0));original=self.metadata(raw);p=Path(d)/'metadata.json'
   for mutation in ('source','missing_core','raw','dataset','freeze','path'):
    changed=copy.deepcopy(original)
    if mutation=='source':changed['source_sha256'][SOURCES[0]]='0'*64
    elif mutation=='missing_core':changed['source_sha256'].pop('experiments/joint_oracle.py')
    elif mutation=='raw':changed['results_sha256']='0'*64
    elif mutation=='dataset':changed['dataset_sha256']='0'*64
    elif mutation=='freeze':changed['freeze_commit']=BASE
    else:changed['results_file']='../analysis.jsonl.gz'
    p.write_text(json.dumps(changed))
    with patch('experiments.verify_joint_results.verify_originals',side_effect=AssertionError('unexpected replay')):
     with self.assertRaises(ValueError):verify(p)

 def test_matching_archive_hash_cannot_legitimize_a_forged_certificate(self):
  sample=self.sample();r=analyze_source(*sample);r['joint']['witness']['times'][0]=999
  with tempfile.TemporaryDirectory() as d:
   raw=Path(d)/'analysis.jsonl.gz';raw.write_bytes(gzip.compress((json.dumps(r)+'\n').encode(),mtime=0));p=Path(d)/'metadata.json';p.write_text(json.dumps(self.metadata(raw)))
   with patch('experiments.verify_joint_results.verify_originals',return_value={}),patch('experiments.verify_joint_results.source_rows',return_value=iter([sample])):
    with self.assertRaisesRegex(ValueError,'contradicts source'):verify(p)

 def test_analysis_modules_import_no_mechanism_or_harness(self):
  paths={
   'experiments/joint_history.py':{'experiments.verify_exploration'},
   'experiments/joint_oracle.py':{'experiments.verify_exploration'},
   'experiments/joint_observations.py':{'experiments.verify_exploration'},
   'experiments/verify_joint_results.py':{'experiments.verify_dual_results','experiments.verify_third_results','experiments.verify_exploration','experiments.joint_history','experiments.joint_oracle','experiments.joint_observations'}}
  for path,allowed in paths.items():
   for n in ast.walk(ast.parse((ROOT/path).read_text())):
    if isinstance(n,ast.Import):names=[a.name for a in n.names]
    elif isinstance(n,ast.ImportFrom):names=[n.module+'.'+a.name for a in n.names] if n.module=='experiments' else [n.module]
    else:names=[]
    for name in names:self.assertTrue(name in allowed or name.split('.')[0] in sys.stdlib_module_names or name=='__future__',name)


if __name__=='__main__':unittest.main()
