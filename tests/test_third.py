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

from experiments.generate_third import load_grammar,generate
from experiments.run_third_comparison import DATASET,ROOT,SOURCES,MODES,run_case,measure,summarize
from experiments.verify_third_results import load_manifest,declarations,evaluate,recount,verify,triple_data,compare_triple

BASE='e284b3308dfedb77f392688cfbb810f6835d9079'
FREEZE='8b91b15881f5ffbef1d74c81eaae3f0e3692663f'


class ThirdCallerTests(unittest.TestCase):
 @classmethod
 def setUpClass(cls):
  cls.g=load_grammar();cls.cases=generate(cls.g);cls.rows={}
  matches=('t-0-0-0-0-0-0-1','t-0-0-0-0-0-0-0','t-0-1-0-0-0-0-0','t-0-1-0-0-2-1-0','t-0-2-0-1-1-0-0','t-1-2-0-1-1-0-0','t-0-2-0-0-0-1-1')
  for c in cls.cases:
   if c['triple_id'] not in matches:continue
   for mode in MODES:
    row=run_case(c,mode,cls.g)
    if row['status']!='complete':raise AssertionError(row.get('error_detail'))
    cls.rows[(c['case_id'],mode)]=row
 def sample(self,name='t-0-0-0-0-0-0-1-before',mode='atomic_floor'):return copy.deepcopy(self.rows[(name,mode)])
 def declaration(self,row):return next(c for c in self.cases if c['case_id']==row['case_id'])
 def reject(self,row):
  with self.assertRaises((ValueError,KeyError,TypeError)):evaluate(row,self.declaration(row),self.g)
 def c_step(self,row):return next(s for s in row['steps'] if s['action']['op']=='start' and s['action']['generation']==3)
 def data(self,match='t-0-0-0-0-0-0-1',mode='cached_floor'):
  values={}
  for position in ('before','between','after'):
   row=self.sample(match+'-'+position,mode);_,stats=evaluate(row,self.declaration(row),self.g);values[position]=triple_data(row,stats)
  return values

 def test_independent_complete_grid_and_matched_triples(self):
  self.assertEqual(load_manifest(),self.g);self.assertEqual(declarations(self.g),self.cases)
  self.assertEqual(len(self.cases),864);self.assertEqual(len({c['triple_id'] for c in self.cases}),288)
  self.assertTrue(all(sum(c['placement']==p for c in self.cases)==288 for p in ('before','between','after')))

 def test_independent_replay_matches_three_caller_controller(self):
  for row in self.rows.values():self.assertEqual(evaluate(row,self.declaration(row),self.g)[0],measure(row))

 def test_fixed_interloper_placement_changes_cached_safety(self):
  values=self.data();self.assertFalse(values['before']['consistent']);self.assertTrue(values['after']['consistent'])
  result=compare_triple(values);self.assertEqual(result['pre_insertion_mismatches'],0);self.assertEqual(result['different_consistency'],1)

 def test_three_actual_live_intervals_are_measured_separately(self):
  for position,pending in (('before',2),('between',1),('after',0)):
   row=self.sample('t-0-0-0-0-0-0-0-'+position,'cached_floor');self.assertEqual(self.c_step(row)['pending_peers'],pending)
  self.assertEqual(self.sample('t-0-0-0-0-0-0-0-before')['measures']['c_with_two_pending'],0)

 def test_strong_three_live_calls_are_consistent_when_peer_is_busy(self):
  row=self.sample('t-0-2-0-1-1-0-0-before');counts,stats=evaluate(row,self.declaration(row),self.g)
  self.assertEqual(counts['c_with_two_pending'],1);self.assertEqual(counts['c_busy'],1);self.assertIsNone(stats['first_failure'])

 def test_c_can_grant_after_writer_exit_while_busy_peer_waits(self):
  row=self.sample('t-0-2-0-1-1-0-0-between');counts,stats=evaluate(row,self.declaration(row),self.g)
  self.assertEqual(counts['c_with_one_pending'],1);self.assertEqual(counts['c_grants'],1);self.assertIsNone(stats['first_failure'])
  answer=next(e['response'] for s in row['steps'] if s['action']['generation']==2 for e in s['events'] if e['kind']=='caller_result')
  self.assertEqual(answer['status'],'busy')

 def test_interloper_inputs_remain_frozen_after_token_changes(self):
  a=self.sample('t-0-0-0-0-0-0-0-before','cached_floor');b=self.sample('t-0-0-0-0-0-0-0-after','cached_floor')
  self.assertEqual(self.c_step(a)['action']['request'],self.c_step(b)['action']['request'])
  self.assertEqual(self.c_step(b)['action']['request']['expected_token'],1);self.assertGreater(b['final']['lease']['token'],1)

 def test_valid_capacity_competition_can_change_state_without_safety_failure(self):
  values=self.data('t-0-0-0-0-0-0-0');result=compare_triple(values)
  self.assertEqual(result['different_final_states'],1);self.assertEqual(result['different_consistency'],0)

 def test_pending_peer_boolean_count_cannot_replace_integer(self):
  row=self.sample('t-0-2-0-1-1-0-0-between');self.c_step(row)['pending_peers']=True;self.reject(row)

 def test_third_generation_cannot_be_reassigned(self):
  row=self.sample();self.c_step(row)['action']['generation']=1;self.reject(row)
  row=self.sample();step=self.c_step(row);step['command'][step['command'].index('--generation')+1]='2';self.reject(row)

 def test_c_cannot_gain_a_pause_or_exit_slot(self):
  row=self.sample();self.c_step(row)['action']['pauses']=['before_reply'];self.reject(row)
  row=self.sample();row['finishes']['3']='exit';self.reject(row)

 def test_c_input_cannot_be_refreshed_at_insertion(self):
  row=self.sample('t-0-0-0-0-0-0-0-after','cached_floor');self.c_step(row)['action']['request']['expected_token']=row['final']['lease']['token'];self.reject(row)

 def test_insertion_location_and_resume_order_are_bound(self):
  row=self.sample();row['placement']='after';self.reject(row)
  row=self.sample();row['steps'][2],row['steps'][3]=row['steps'][3],row['steps'][2];self.reject(row)

 def test_missing_or_duplicate_c_is_rejected(self):
  row=self.sample();row['steps'].remove(self.c_step(row));self.reject(row)
  row=self.sample();row['steps'].append(copy.deepcopy(self.c_step(row)));self.reject(row)

 def test_skipped_resume_slot_preserves_insertion_opportunity(self):
  row=self.sample('t-0-2-0-0-0-1-1-between');steps=row['steps'];c_index=steps.index(self.c_step(row))
  self.assertEqual(c_index,2);self.assertEqual(self.c_step(row)['pending_peers'],1)
  self.assertTrue(all(s['action']['generation']!=2 or s['action']['op']=='start' for s in steps))

 def test_exact_resume_role_epoch_and_generation(self):
  for key,value in (('generation',True),('role','advance'),('recovery_epoch',True),('owner',True)):
   row=self.sample('t-0-2-0-1-1-0-0-before');step=next(s for s in row['steps'] if s['action']['op']=='resume' and s['action']['generation']==2);step['command'][key]=value;self.reject(row)

 def test_raw_c_stream_cannot_be_rewritten(self):
  row=self.sample();self.c_step(row)['stdout']='';self.reject(row)

 def test_marker_and_exit_code_are_checked_after_third_call(self):
  for mutation in ('code','marker'):
   row=self.sample('t-0-2-0-1-1-0-0-between');step=next(s for s in row['steps'] if s.get('returncode')==73)
   if mutation=='code':step['returncode']=1
   else:
    step['events']=[e for e in step['events'] if e['kind']!='planned_exit'];step['stdout']=''.join(json.dumps(e)+'\n' for e in step['events'])
   self.reject(row)

 def test_snapshot_floor_result_or_grant_forgery_is_rejected(self):
  for mutation in ('floor','result','grant'):
   row=self.sample()
   if mutation=='floor':self.c_step(row)['snapshot']['active_recovery_epoch']=999
   elif mutation=='result':row['final']['retained_results'].append(dict(recovery_epoch=1,request_id='fake',expected_token=1,owner=4,outcome={}))
   else:row['final']['grants'][0]['owner']=999
   self.reject(row)

 def test_coherent_wrong_c_reply_still_fails_contract_and_transport(self):
  row=self.sample('t-0-0-0-0-0-0-0-before','cached_floor');step=self.c_step(row)
  event=next(e for e in step['events'] if e['kind']=='caller_result');event['response']['outcome']['lease']['token']=999
  step['stdout']=''.join(json.dumps(e)+'\n' for e in step['events']);row['measures']=measure(row)
  counts,stats=evaluate(row,self.declaration(row),self.g);self.assertEqual(counts['transport_response_errors'],1);self.assertIsNotNone(stats['first_failure'])

 def test_wrong_publication_reply_remains_failure(self):
  row=self.sample();row['publication_queries'][0]['original']['revision']=999;row['measures']=measure(row)
  self.assertEqual(evaluate(row,self.declaration(row),self.g)[0]['publication_failures'],1)

 def test_matched_control_requires_same_initial_state_and_all_three_inputs(self):
  for mutation in ('state','input'):
   values=self.data()
   if mutation=='state':values['after']['pre_insertion']['active_recovery_epoch']=999
   else:values['after']['bound']['3']['request']['owner']=999
   self.assertEqual(compare_triple(values)['pre_insertion_mismatches'],1)

 def test_missing_placement_is_incomplete_evidence(self):
  values=self.data();values.pop('between');self.assertEqual(compare_triple(values),dict(incomplete_triples=1))

 def test_verdict_changes_without_three_live_overlap_are_reported(self):
  values=self.data()
  for v in values.values():v['pending_peers']=0
  result=compare_triple(values);self.assertEqual(result['verdict_changes_without_three_live'],1);self.assertEqual(result['without_three_live_placement'],1)

 def failed_grid(self):return [{**c,'mode':m,'status':'infrastructure_error','measures':None,'error_type':'OSError'} for c in self.cases for m in MODES]

 def test_failures_preserve_grid_and_matched_triple_denominators(self):
  rows=self.failed_grid();arms,checks,matched=recount(rows,self.g);self.assertEqual(arms,summarize(rows,self.cases))
  self.assertEqual(arms['atomic_floor']['before']['infrastructure_errors'],288);self.assertEqual(matched['atomic_floor']['incomplete_triples'],288)
  for bad in (rows[:-1],rows+[rows[0]]):
   with self.assertRaises(ValueError):recount(bad,self.g)
   with self.assertRaises(ValueError):summarize(bad,self.cases)

 def test_measurement_failure_retains_infrastructure_status(self):
  case=self.declaration(self.sample())
  with patch('experiments.run_third_comparison.measure',side_effect=RuntimeError('injected')):row=run_case(case,'atomic_floor',self.g)
  self.assertEqual(row['status'],'infrastructure_error');self.assertEqual(row['error_phase'],'measurement');self.assertIsNone(row['measures'])

 def test_c_start_failure_is_retained(self):
  case=self.declaration(self.sample());from experiments.run_third_comparison import Peer
  original=Peer
  def fail_c(root,mode,action):
   if action['generation']==3:raise OSError('injected C failure')
   return original(root,mode,action)
  with patch('experiments.run_third_comparison.Peer',side_effect=fail_c):row=run_case(case,'atomic_floor',self.g)
  self.assertEqual(row['status'],'infrastructure_error');self.assertEqual(row['error_phase'],'start')

 def test_manifest_boundaries_placements_and_boolean_orders_are_checked(self):
  for key,value in (('capacity',True),('placements',['after','between','before']),('resume_orders',[[True,2],[2,1]]),('finish_plans',self.g['finish_plans'][:2])):
   g=copy.deepcopy(self.g);g[key]=value
   with tempfile.TemporaryDirectory() as d:
    p=Path(d)/'grammar.json';p.write_text(json.dumps(g))
    with self.assertRaises(ValueError):load_manifest(p)

 def test_source_reference_archive_freeze_and_summary_identity(self):
  rows=self.failed_grid()
  with tempfile.TemporaryDirectory() as d:
   raw=Path(d)/'raw.jsonl.gz';raw.write_bytes(gzip.compress(''.join(json.dumps(r)+'\n' for r in rows).encode(),mtime=0));arms,_,_=recount(rows,self.g)
   meta=dict(base_commit=BASE,freeze_commit=FREEZE,results_file=raw.name,results_sha256=hashlib.sha256(raw.read_bytes()).hexdigest(),dataset_sha256=hashlib.sha256(DATASET.read_bytes()).hexdigest(),source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in SOURCES},summary=arms)
   p=Path(d)/'metadata.json';p.write_text(json.dumps(meta));self.assertFalse(verify(p)['all_criteria_passed'])
   for mutation in ('source','reference','raw','dataset','summary','freeze','path'):
    changed=copy.deepcopy(meta)
    if mutation=='source':changed['source_sha256'][SOURCES[0]]='0'*64
    elif mutation=='reference':changed['source_sha256'].pop('experiments/verify_dual_results.py')
    elif mutation=='raw':changed['results_sha256']='0'*64
    elif mutation=='dataset':changed['dataset_sha256']='0'*64
    elif mutation=='summary':changed['summary']['atomic_floor']['before']['cases']=287
    elif mutation=='freeze':changed['freeze_commit']=BASE
    else:changed['results_file']='../raw.jsonl.gz'
    p.write_text(json.dumps(changed))
    with self.assertRaises(ValueError):verify(p)

 def test_transitive_references_import_no_mechanism_or_harness(self):
  paths=(('experiments/verify_third_results.py',{'experiments.verify_dual_results'}),('experiments/verify_dual_results.py',{'experiments.verify_exploration'}),('experiments/verify_exploration.py',{'experiments.verify_retention_results'}),('experiments/verify_retention_results.py',set()))
  for path,allowed in paths:
   for node in ast.walk(ast.parse((ROOT/path).read_text())):
    names=[a.name for a in node.names] if isinstance(node,ast.Import) else [node.module] if isinstance(node,ast.ImportFrom) else []
    for name in names:self.assertTrue(name in allowed or name.split('.')[0] in sys.stdlib_module_names or name=='__future__',name)


if __name__=='__main__':unittest.main()
