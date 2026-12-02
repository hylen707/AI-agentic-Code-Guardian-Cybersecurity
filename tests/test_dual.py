import ast
import copy
import gzip
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from experiments.generate_dual import generate,load_grammar
from experiments.run_dual_comparison import DATASET,ROOT,SOURCES,MODES,run_case,measure,summarize
from experiments.run_retention_comparison import Peer
from experiments.verify_dual_results import Model,Invocation,load_manifest,declarations,evaluate,recount,verify,paired_outcomes,evaluate_pair_data
from src.recovery_retention.store import RecoveryRetentionStore

BASE='84c0d9497bc44d45538892c3db0403ef67c74113'
FREEZE='09b13b87a2734f42811079d6c5e395e931b4ef5d'


def request():return dict(recovery_epoch=1,request_id='request-α',expected_token=1,owner=2)


class DualWriterTests(unittest.TestCase):
 def test_nonwriter_peer_exit_preserves_reference_writer(self):
  g=load_grammar();m=Model(dict(seeds=g['seeds']),'atomic_floor')
  a=Invocation(m,'replace',request(),1,['before_decision_commit']);a.boundary();self.assertEqual(m.writer,1)
  b=Invocation(m,'advance',dict(expected_epoch=1),2,['before_reply']);events=b.boundary();self.assertTrue(any(e['kind']=='writer_busy' for e in events))
  b.boundary('exit');self.assertEqual(m.writer,1);self.assertEqual(m.decisions,[])
  a.boundary('continue');self.assertIsNone(m.writer);self.assertEqual(m.lease['token'],2)

 def test_live_nonwriter_exit_does_not_unlock_other_process(self):
  with tempfile.TemporaryDirectory() as d:
   s=RecoveryRetentionStore(Path(d)/'store','atomic_floor');s.initialize(b'A');peers=[]
   try:
    a=Peer(s.root,'atomic_floor',dict(generation=1,role='replace',request=request(),pauses=['before_decision_commit']));peers.append(a);a.boundary()
    b=Peer(s.root,'atomic_floor',dict(generation=2,role='advance',request=dict(expected_epoch=1),pauses=['before_reply']));peers.append(b);b.boundary()
    b.resume(dict(action='exit'));self.assertEqual(b.boundary()['returncode'],73)
    self.assertEqual(s.advance_epoch(dict(expected_epoch=1))['status'],'busy');self.assertEqual(s.inspect()['decisions'],[])
    a.resume(dict(action='continue'));self.assertEqual(a.boundary()['returncode'],0);self.assertEqual(s.inspect()['lease']['token'],2)
   finally:
    for peer in peers:peer.close()

 def test_owner_exit_rolls_back_but_does_not_rewrite_busy_reply(self):
  with tempfile.TemporaryDirectory() as d:
   s=RecoveryRetentionStore(Path(d)/'store','atomic_floor');s.initialize(b'A');peers=[]
   try:
    a=Peer(s.root,'atomic_floor',dict(generation=1,role='advance',request=dict(expected_epoch=1),pauses=['before_rotation_commit']));peers.append(a);a.boundary()
    b=Peer(s.root,'atomic_floor',dict(generation=2,role='replace',request=request(),pauses=['before_reply']));peers.append(b);b.boundary()
    a.resume(dict(action='exit'));self.assertEqual(a.boundary()['returncode'],73)
    b.resume(dict(action='continue'));end=b.boundary();answer=next(e['response'] for e in end['events'] if e['kind']=='caller_result')
    self.assertEqual(answer['status'],'busy');self.assertEqual(s.inspect()['active_recovery_epoch'],1)
    self.assertEqual(s.advance_epoch(dict(expected_epoch=1))['status'],'advanced')
   finally:
    for peer in peers:peer.close()


class DualEvidenceTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.g=load_grammar();cls.cases=generate(cls.g);cls.rows={}
  matches=('d-0-2-0-0-0-0','d-0-2-0-2-0-0','d-0-2-1-2-0-1','d-1-1-0-0-0-0','d-0-3-0-0-0-1','d-0-4-0-2-0-1','d-1-0-1-0-1-0','d-2-0-1-1-1-1')
  for c in cls.cases:
   if c['match_id'] not in matches:continue
   for mode in MODES:
    row=run_case(c,mode,cls.g)
    if row['status']!='complete':raise AssertionError(row.get('error_detail'))
    cls.rows[(c['case_id'],mode)]=row
 def sample(self,name='d-0-2-0-0-0-0-ba',mode='atomic_floor'):return copy.deepcopy(self.rows[(name,mode)])
 def declaration(self,row):return next(c for c in self.cases if c['case_id']==row['case_id'])
 def reject(self,row):
  with self.assertRaises((ValueError,KeyError,TypeError)):evaluate(row,self.declaration(row),self.g)
 def data(self,row):
  counts,stats=evaluate(row,self.declaration(row),self.g);return evaluate_pair_data(row,stats)

 def test_independent_complete_grid_and_order_pairs(self):
  self.assertEqual(load_manifest(),self.g);self.assertEqual(declarations(self.g),self.cases)
  self.assertEqual(len(self.cases),1080);self.assertEqual(len({c['match_id'] for c in self.cases}),540)
  self.assertEqual(sum(c['order']=='ab' for c in self.cases),540)

 def test_independent_replay_matches_controller_for_both_orders(self):
  for row in self.rows.values():self.assertEqual(evaluate(row,self.declaration(row),self.g)[0],measure(row))

 def test_resume_order_changes_cached_safety_under_equal_initial_state(self):
  a=self.sample('d-0-2-0-0-0-0-ab','cached_floor');b=self.sample(mode='cached_floor');da,db=self.data(a),self.data(b)
  result=paired_outcomes(da,db)
  self.assertEqual(result['pre_resume_mismatches'],0);self.assertEqual(result['different_consistency'],1);self.assertEqual(result['different_final_states'],1)
  self.assertEqual(result['differences_without_two_pivots'],0)

 def test_valid_capacity_winner_can_depend_on_order(self):
  a=self.sample('d-1-1-0-0-0-0-ab','cached_floor');b=self.sample('d-1-1-0-0-0-0-ba','cached_floor')
  result=paired_outcomes(self.data(a),self.data(b));self.assertEqual(result['different_final_states'],1);self.assertEqual(result['different_consistency'],0)
  self.assertLessEqual(a['measures']['max_live_result_rows'],2);self.assertLessEqual(b['measures']['max_live_result_rows'],2)

 def test_atomic_two_live_pauses_remain_consistent(self):
  for order in ('ab','ba'):
   row=self.sample('d-0-2-0-2-0-0-'+order);counts,stats=evaluate(row,self.declaration(row),self.g)
   self.assertEqual(counts['both_paused'],1);self.assertEqual(counts['busy'],1);self.assertIsNone(stats['first_failure'])

 def test_unreached_slots_do_not_fabricate_commands_or_exits(self):
  row=self.sample('d-2-0-1-1-1-1-ab');self.assertEqual(row['measures']['no_pauses'],1)
  self.assertEqual(row['measures']['requested_exit_slots'],2);self.assertEqual(row['measures']['planned_exits'],0);self.assertEqual(len(row['steps']),2)
  row['steps'].append(copy.deepcopy(row['steps'][0]));self.reject(row)

 def test_actual_resume_generations_follow_plan(self):
  row=self.sample('d-0-2-0-2-0-0-ba');self.assertEqual([s['action']['generation'] for s in row['steps'][2:]],[2,1])
  row['steps'][2],row['steps'][3]=row['steps'][3],row['steps'][2];self.reject(row)

 def test_finish_choice_and_order_are_bound(self):
  row=self.sample();row['resume_order']=[1,2];self.reject(row)
  row=self.sample();row['finishes']['1']='exit';self.reject(row)

 def test_boolean_generation_in_second_caller_action_is_rejected(self):
  row=self.sample('d-0-2-0-2-0-0-ba');row['steps'][2]['action']['generation']=True;self.reject(row)

 def test_exact_resume_role_epoch_owner_and_generation(self):
  for key,value in (('generation',True),('role','advance'),('recovery_epoch',True),('owner',True)):
   row=self.sample('d-0-2-0-2-0-0-ba');step=next(s for s in row['steps'] if s['action']['op']=='resume' and s['action']['generation']==1);step['command'][key]=value;self.reject(row)

 def test_advancer_resume_epoch_is_exact(self):
  row=self.sample('d-0-4-0-2-0-1-ba');row['steps'][2]['command']['expected_epoch']=True;self.reject(row)

 def test_pair_inputs_are_frozen_before_first_child(self):
  row=self.sample();row['steps'][1]['action']['request']['expected_epoch']=99;self.reject(row)
  row=self.sample();row['steps'][0]['action']['request']['expected_token']=True;self.reject(row)

 def test_raw_exit_marker_and_code_mutations_rejected(self):
  for mutation in ('raw','code','marker'):
   row=self.sample('d-0-4-0-2-0-1-ba');step=next(s for s in row['steps'] if s.get('returncode')==73)
   if mutation=='raw':step['stdout']=''
   elif mutation=='code':step['returncode']=1
   else:
    step['events']=[e for e in step['events'] if e['kind']!='planned_exit'];step['stdout']=''.join(json.dumps(e)+'\n' for e in step['events'])
   self.reject(row)

 def test_writer_snapshot_result_and_grant_cannot_be_forged(self):
  for mutation in ('snapshot','result','grant'):
   row=self.sample()
   if mutation=='snapshot':row['steps'][1]['snapshot']['active_recovery_epoch']=999
   elif mutation=='result':row['final']['retained_results'].append(dict(**request(),outcome={}))
   else:row['final']['grants'][0]['owner']=999
   self.reject(row)

 def test_coherent_wrong_reply_still_fails_abstract_and_transport_checks(self):
  row=self.sample('d-1-1-0-0-0-0-ab');q=row['prefix'][0];q['response']['outcome']['lease']['token']=999
  next(e for e in q['events'] if e['kind']=='caller_result')['response']=copy.deepcopy(q['response']);row['measures']=measure(row)
  counts,stats=evaluate(row,self.declaration(row),self.g);self.assertEqual(counts['transport_response_errors'],1);self.assertIsNotNone(stats['first_failure'])

 def test_coherent_wrong_publication_reply_remains_failure(self):
  row=self.sample();row['publication_queries'][0]['original']['revision']=999;row['measures']=measure(row)
  self.assertEqual(evaluate(row,self.declaration(row),self.g)[0]['publication_failures'],1)

 def test_paired_control_rejects_changed_pre_resume_state(self):
  a=self.data(self.sample('d-0-2-0-2-0-0-ab'));b=copy.deepcopy(a);b['pre_resume']['active_recovery_epoch']=99
  self.assertEqual(paired_outcomes(a,b)['pre_resume_mismatches'],1)

 def test_changed_outcome_without_two_live_pivots_is_counted(self):
  a=self.data(self.sample());b=copy.deepcopy(a);a['both_paused']=b['both_paused']=False;b['consistent']=not a['consistent']
  self.assertEqual(paired_outcomes(a,b)['differences_without_two_pivots'],1)

 def test_missing_member_is_not_a_successful_pair(self):
  a=self.data(self.sample());self.assertEqual(paired_outcomes(a,None),dict(incomplete_pairs=1));self.assertEqual(paired_outcomes(None,None),dict(incomplete_pairs=1))

 def failed_grid(self):return [{**c,'mode':m,'status':'infrastructure_error','measures':None,'error_type':'OSError'} for c in self.cases for m in MODES]

 def test_failed_runs_preserve_denominators_and_incomplete_pairs(self):
  rows=self.failed_grid();arms,checks,pairs=recount(rows,self.g);self.assertEqual(arms,summarize(rows,self.cases))
  self.assertEqual(arms['atomic_floor']['ab']['infrastructure_errors'],540);self.assertEqual(pairs['atomic_floor']['incomplete_pairs'],540)
  self.assertEqual(checks['atomic_floor']['ab']['checked_prefixes'],0)
  for bad in (rows[:-1],rows+[rows[0]]):
   with self.assertRaises(ValueError):recount(bad,self.g)
   with self.assertRaises(ValueError):summarize(bad,self.cases)

 def test_start_failure_retains_the_declared_history(self):
  case=self.declaration(self.sample())
  with patch('experiments.run_retention_comparison.subprocess.Popen',side_effect=OSError('injected')):row=run_case(case,'atomic_floor',self.g)
  self.assertEqual(row['status'],'infrastructure_error');self.assertEqual(row['error_phase'],'start')

 def test_manifest_domain_counts_boolean_order_and_pivots_are_checked(self):
  for key,value in (('capacity',True),('resume_orders',[[True,2],[2,1]]),('pairs',self.g['pairs'][:-1]),('request_pivots',self.g['request_pivots'][::-1])):
   g=copy.deepcopy(self.g);g[key]=value
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'grammar.json';p.write_text(json.dumps(g))
    with self.assertRaises(ValueError):load_manifest(p)

 def test_source_abstract_reference_archive_freeze_and_summary_mutations(self):
  rows=self.failed_grid()
  with tempfile.TemporaryDirectory() as d:
   raw=Path(d)/'raw.jsonl.gz';raw.write_bytes(gzip.compress(''.join(json.dumps(r)+'\n' for r in rows).encode(),mtime=0));arms,_,_=recount(rows,self.g)
   meta=dict(base_commit=BASE,freeze_commit=FREEZE,results_file=raw.name,results_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),dataset_sha256=hashlib.sha256(DATASET.read_bytes()).hexdigest(),source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in SOURCES},summary=arms)
   p=Path(d)/'metadata.json';p.write_text(json.dumps(meta));self.assertFalse(verify(p)['all_criteria_passed'])
   for mutation in ('source','reference','raw','dataset','summary','freeze','path'):
    changed=copy.deepcopy(meta)
    if mutation=='source':changed['source_sha256'][SOURCES[0]]='0'*64
    elif mutation=='reference':changed['source_sha256'].pop('experiments/verify_exploration.py')
    elif mutation=='raw':changed['results_sha256']='0'*64
    elif mutation=='dataset':changed['dataset_sha256']='0'*64
    elif mutation=='summary':changed['summary']['atomic_floor']['ab']['cases']=539
    elif mutation=='freeze':changed['freeze_commit']=BASE
    else:changed['results_file']='../raw.jsonl.gz'
    p.write_text(json.dumps(changed))
    with self.assertRaises(ValueError):verify(p)

 def test_transitive_verifier_imports_no_mechanism_or_harness(self):
  paths=(('experiments/verify_dual_results.py',{'experiments.verify_exploration'}),('experiments/verify_exploration.py',{'experiments.verify_retention_results'}),('experiments/verify_retention_results.py',set()))
  for path,allowed in paths:
   for node in ast.walk(ast.parse((ROOT/path).read_text())):
    names=[a.name for a in node.names] if isinstance(node,ast.Import) else [node.module] if isinstance(node,ast.ImportFrom) else []
    for name in names:self.assertTrue(name in allowed or name.split('.')[0] in sys.stdlib_module_names or name=='__future__',name)


if __name__=='__main__':unittest.main()
