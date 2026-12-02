"""Independent two-pivot trace replay, prefix checks and matched-order analysis."""
from __future__ import annotations
import argparse
import copy
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from experiments.verify_exploration import Model,Invocation,check_events,linearize,projection,signature,same
MODES=('erase_only','cached_floor','atomic_floor')
DATASET=ROOT/'experiments/tasks/dual-eval-v1/grammar.json'
PROTOCOL='docs/DUAL_PROTOCOL.md'
INHERITED=tuple(sorted(str(p.relative_to(ROOT)) for p in (ROOT/'src').glob('*.py')))+('src/reclamation/store.py','src/recovery_requests/store.py','src/recovery_retention/store.py',
 'experiments/run_resume_comparison.py','experiments/resume_worker.py','experiments/retention_worker.py','experiments/run_retention_comparison.py','experiments/verify_retention_results.py')
INHERITED=INHERITED+('experiments/generate_histories.py','experiments/run_exploration.py','experiments/verify_exploration.py')
SOURCES=INHERITED+('experiments/generate_dual.py','experiments/run_dual_comparison.py','experiments/verify_dual_results.py','tests/test_dual.py',PROTOCOL)

def inputs(template,m,g):
 if template=='advance':return 'advance',dict(expected_epoch=m.floor)
 if template=='close':return 'close',{k:m.lease[k] for k in ('owner','token')}
 epoch=m.floor
 if template in ('old_a','changed_a'):epoch=1
 elif template=='future_a':epoch+=1
 key=g['keys'][{'current_b':'b','current_c':'c'}.get(template,'a')]
 return 'replace',dict(recovery_epoch=epoch,request_id=key,expected_token=1 if template=='old_a' else m.lease['token'],owner=3 if template in ('changed_a','current_c') else 2)

def evaluate(row,case,g):
 if row['mode'] not in MODES or any(not same(row[k],v) for k,v in case.items()):raise ValueError('declared history binding changed')
 if row['status']!='complete':
  if row['measures'] is not None or not row.get('error_type'):raise ValueError('unexplained infrastructure error')
  return None,None
 m=Model(dict(seeds=g['seeds']),row['mode']);clock=0;history=[];peers={};operations={};root=None;previous=None
 c=dict(retired_decisions=0,retired_grants=0,rebound_ids=0,max_live_result_rows=0,snapshot_observations=0,stale_result_snapshots=0,result_bound_violations=0,
  a_pivots=0,b_pivots=0,both_paused=0,one_paused=0,no_pauses=0,unreached_pivots=0,resume_actions=0,requested_exit_slots=sum(v=='exit' for v in case['finishes'].values()),children=0,normal_children=0,planned_exits=0,barriers=0,busy=0,caller_errors=0,transport_response_errors=0,
  parent_operations=len(case['path'])+1,actual_completed=False,publication_replays=0,publication_conflicts=0,publication_failures=0,publication_queries_inert=True)
 stats=dict(checked_prefixes=0,consistent_prefixes=0,states=set(),transitions=set(),first_failure=None)
 def observe(actual,label):
  nonlocal previous
  if not same(actual,m.snapshot()):raise ValueError('snapshot contradicts independent transaction reconstruction')
  n=len(m.records);c['snapshot_observations']+=1;c['max_live_result_rows']=max(c['max_live_result_rows'],n)
  c['stale_result_snapshots']+=any(k[0]<m.floor for k in m.records);c['result_bound_violations']+=n>2
  state=projection(actual);stats['checked_prefixes']+=1;valid=linearize(history,state) is not None;stats['consistent_prefixes']+=valid
  stats['states'].add(signature(state))
  if previous is not None:stats['transitions'].add(signature([previous,label,state]))
  previous=state
  if not valid and stats['first_failure'] is None:
   stats['first_failure']=dict(case_id=case['case_id'],family=case['family'],operation_count=len(history),boundary_count=stats['checked_prefixes'],history=copy.deepcopy(history),observed_state=state)
 def parent(q,template):
  nonlocal clock
  role,r=inputs(template,m,g)
  if q['template']!=template or q['role']!=role or not same(q['request'],r) or not same(q['before'],m.snapshot()):raise ValueError('parent input or causal prefix changed')
  clock+=1;operation=dict(id='p'+str(len(history)),role=role,request=r,start=clock,end=clock+1,answer=q['response']);clock+=2;history.append(operation)
  if role=='close':
   answer=m.migrate(r)
   if q['events']!=[]:raise ValueError('unexpected migration wire events')
   c['transport_response_errors']+=not same(q['response'],answer)
  else:
   expected=Invocation(m,role,r,0,[],False).boundary();check_events(q['events'],expected,c)
   result=next(e['response'] for e in q['events'] if e['kind']=='caller_result')
   if not same(result,q['response']):raise ValueError('parent stream/reply mismatch')
   c['busy']+=result.get('status')=='busy'
  observe(q['after'],dict(role=role,request=r))
 observe(row['initial'],'initial')
 if len(row['prefix'])!=len(case['path']):raise ValueError('generated path length changed')
 for template,q in zip(case['path'],row['prefix']):parent(q,template)
 expected_starts=[];resume_generations=None
 for generation,label in ((1,'a'),(2,'b')):
  role,r=inputs(case['pair'][label],m,g);expected_starts.append(dict(op='start',generation=generation,role=role,request=r,pauses=[case['pivots'][str(generation)]]))
 if len(row['steps']) not in (2,3,4):raise ValueError('two-pivot action count changed')
 for i,step in enumerate(row['steps']):
  action=step['action'];generation=action['generation'];clock+=1
  if i<2:
   if not same(action,expected_starts[i]):raise ValueError('paired inputs must be fixed before invocation')
   command=step['command']
   if len(command)!=14 or not command[0] or Path(command[1]).name!='retention_worker.py':raise ValueError('worker command changed')
   flags=dict(zip(command[2::2],command[3::2]));root=flags.get('--root') if root is None else root
   if set(flags)!={'--root','--mode','--role','--generation','--request','--pauses'} or flags['--root']!=root or flags['--mode']!=row['mode'] or flags['--role']!=action['role'] or flags['--generation']!=str(generation) or flags['--pauses']!=','.join(action['pauses']) or not same(json.loads(flags['--request']),action['request']):raise ValueError('typed child command changed')
   peer=Invocation(m,action['role'],action['request'],generation,action['pauses']);peers[generation]=peer;expected=peer.boundary();c['children']+=1
   operation=dict(id='c'+str(generation),role=action['role'],request=action['request'],start=clock,end=None,answer=None);operations[generation]=operation;history.append(operation)
  else:
   generation=resume_generations[i-2];peer=peers[generation];finish=case['finishes'][str(generation)]
   if not same(action,dict(op='resume',generation=generation,action=finish)) or peer.pause is None or not same(step['command'],dict(command=finish,**peer.pause)):raise ValueError('exact typed continuation changed')
   expected=peer.boundary(finish);operation=operations[generation];c['resume_actions']+=1
  actual=step['events']
  if not same([json.loads(line) for line in step['stdout'].splitlines()],actual):raise ValueError('raw stream changed')
  check_events(actual,expected,c);clock+=1
  for e in actual:
   c['barriers']+=e['kind']=='paused';c['caller_errors']+=e['kind']=='caller_error'
   if e['kind']=='caller_result':operation['answer']=e['response'];c['busy']+=e['response'].get('status')=='busy'
  last=expected[-1]['kind'];code=73 if last=='planned_exit' else 0 if last=='worker_completed' else None
  if not same(step['returncode'],code) or not same(step['stderr'],None if code is None else ''):raise ValueError('unmarked process failure')
  if code is not None:operation['end']=clock
  c['normal_children']+=code==0;c['planned_exits']+=code==73
  if i<2:c['a_pivots' if i==0 else 'b_pivots']=int(last=='paused')
  if i==1:
   a,b=c['a_pivots'],c['b_pivots'];c.update(both_paused=a*b,one_paused=int(a+b==1),no_pauses=int(a+b==0),unreached_pivots=2-a-b)
   resume_generations=[g for g in case['resume_order'] if peers[g].pause is not None]
   if len(row['steps'])!=2+len(resume_generations):raise ValueError('unreached pivot fabricated a continuation')
  observe(step['snapshot'],dict(action=action))
 if any(not p.done for p in peers.values()) or m.writer is not None:raise ValueError('unsettled generated history')
 observe(row['settled'],'settled');parent(row['closure'],'close');observe(row['final'],'final')
 if len(row['publication_queries'])!=len(g['seeds']):raise ValueError('publication denominator changed')
 for seed,q in zip(g['seeds'],row['publication_queries']):
  if not same(q['request'],seed):raise ValueError('publication query identity changed')
  effect=next(e for e in m.effects if e['request_id']==seed['request_id'])
  ok=same(q['original'],dict(status='replayed',epoch=1,request_id=seed['request_id'],revision=effect['revision'],approved_sha256=effect['approved_sha256']))
  conflict=same(q['changed'],dict(status='conflict',epoch=1,request_id=seed['request_id'],revision=None,approved_sha256=None))
  c['publication_replays']+=ok;c['publication_conflicts']+=conflict;c['publication_failures']+=not(ok and conflict)
 observe(row['after_publication_queries'],'publication_queries')
 c['actual_completed']=m.epoch==2;c['publication_queries_inert']=same(row['final'],row['after_publication_queries'])
 for d in m.decisions:
  bad=d['recovery_epoch']<d['active_recovery_epoch'];c['retired_decisions']+=bad;c['retired_grants']+=bad and d['effect_token'] is not None;c['rebound_ids']+=d['ordinal']!=m.first[(d['recovery_epoch'],d['request_id'])]['ordinal']
 if not same(c,row['measures']):raise ValueError('independent outcome counts disagree')
 return c,stats


def load_manifest(path=DATASET):
 g=json.loads(Path(path).read_text());fields={'schema_version','capacity','prefixes','keys','pairs','request_pivots','advance_pivots','finishes','resume_orders','modes','seeds','expected_per_arm'}
 pairs=[('same_changed','old_a','changed_a'),('capacity_pair','current_b','current_c'),('request_advance','current_a','advance'),('advance_request','advance','current_a'),('advance_same','advance','advance')]
 if set(g)!=fields or g['schema_version']!='dual-eval-v1' or not same(g['capacity'],2) or g['prefixes']!=[[],['current_a'],['advance']] or not same(g['pairs'],[dict(name=n,a=a,b=b) for n,a,b in pairs]):raise ValueError('fixed dual-pivot grammar required')
 if g['keys']!={'a':'request-α','b':'slot-b','c':'slot-c'} or g['request_pivots']!=['after_admission','before_decision_commit','before_reply'] or g['advance_pivots']!=['before_rotation_commit','after_rotation_commit','before_reply'] or g['finishes']!=['continue','exit'] or not same(g['resume_orders'],[[1,2],[2,1]]) or g['modes']!=list(MODES):raise ValueError('paired domain changed')
 if not same(g['expected_per_arm'],dict(histories=1080,per_order=540,matched_pairs=540)) or not same(g['seeds'],[dict(epoch=1,request_id='seed-a',content_utf8='approved=안전 ✓\n'),dict(epoch=1,request_id='seed-b',content_utf8=None)]):raise ValueError('fixture or counts changed')
 return g

def declarations(g):
 result=[]
 for seed,path in enumerate(g['prefixes']):
  for p,pair in enumerate(g['pairs']):
   a_stages=g['advance_pivots'] if pair['a']=='advance' else g['request_pivots'];b_stages=g['advance_pivots'] if pair['b']=='advance' else g['request_pivots']
   for a,stage_a in enumerate(a_stages):
    for b,stage_b in enumerate(b_stages):
     for fa,finish_a in enumerate(('continue','exit')):
      for fb,finish_b in enumerate(('continue','exit')):
       match=f'd-{seed}-{p}-{a}-{b}-{fa}-{fb}'
       for order,resumes in (('ab',[1,2]),('ba',[2,1])):
        result.append(dict(case_id=match+'-'+order,match_id=match,family='dual',path=list(path),pair=dict(pair),pivots={'1':stage_a,'2':stage_b},finishes={'1':finish_a,'2':finish_b},resume_order=resumes,order=order))
 return result

def paired_outcomes(a,b):
 if a is None or b is None:return dict(incomplete_pairs=1)
 before_equal=same(a['pre_resume'],b['pre_resume']) and a['both_paused']==b['both_paused']
 state_changed=not same(a['final_state'],b['final_state']);answers_changed=not same(a['answers'],b['answers']);verdict_changed=a['consistent']!=b['consistent']
 return dict(complete_pairs=1,pre_resume_mismatches=int(not before_equal),different_final_states=int(state_changed),different_returned_answers=int(answers_changed),different_consistency=int(verdict_changed),
             differences_without_two_pivots=int((state_changed or answers_changed or verdict_changed) and not(a['both_paused'] and b['both_paused'])))

def evaluate_pair_data(row,stats):
 answers={str(g):None for g in (1,2)}
 for step in row['steps']:
  for event in step['events']:
   if event['kind']=='caller_result':answers[str(step['action']['generation'])]=event['response']
 return dict(pre_resume=row['steps'][1]['snapshot'],both_paused=bool(row['measures']['both_paused']),final_state=projection(row['final']),answers=answers,consistent=stats['first_failure'] is None,case_id=row['case_id'])

def recount(rows,g):
 cases=declarations(g);by_id={c['case_id']:c for c in cases};keys=set();pairs={m:{} for m in MODES}
 arms={m:{o:dict(cases=0,infrastructure_errors=0) for o in ('ab','ba')} for m in MODES}
 checks={m:{o:dict(checked_prefixes=0,consistent_prefixes=0,consistent_histories=0,inconsistent_histories=0,states=set(),transitions=set(),shortest_observed_failure=None) for o in ('ab','ba')} for m in MODES}
 for row in rows:
  key=(row['case_id'],row['mode'])
  if key in keys or row['case_id'] not in by_id or row['mode'] not in MODES:raise ValueError('duplicate or unknown paired history')
  keys.add(key);case=by_id[row['case_id']];counts,stats=evaluate(row,case,g);a=arms[row['mode']][case['order']];a['cases']+=1
  match=pairs[row['mode']].setdefault(case['match_id'],{});match[case['order']]=None if stats is None else evaluate_pair_data(row,stats)
  if counts is None:a['infrastructure_errors']+=1;continue
  for k,v in counts.items():a[k]=max(a.get(k,0),v) if k=='max_live_result_rows' else a.get(k,0)+int(v)
  check=checks[row['mode']][case['order']]
  for k in ('checked_prefixes','consistent_prefixes'):check[k]+=stats[k]
  valid=stats['first_failure'] is None;check['consistent_histories']+=valid;check['inconsistent_histories']+=not valid
  check['states'].update(stats['states']);check['transitions'].update(stats['transitions'])
  failure=stats['first_failure'];current=check['shortest_observed_failure'];rank=lambda v:(v['operation_count'],v['boundary_count'],v['case_id'])
  if failure is not None and(current is None or rank(failure)<rank(current)):check['shortest_observed_failure']=failure
 if len(keys)!=3240 or keys!={(c['case_id'],m) for c in cases for m in MODES}:raise ValueError('complete 3240-history grid required')
 for arm in checks.values():
  for c in arm.values():c['unique_observable_states']=len(c.pop('states'));c['unique_labeled_transitions']=len(c.pop('transitions'))
 paired={}
 for mode,records in pairs.items():
  summary=dict(matched_pairs=len(records),complete_pairs=0,incomplete_pairs=0,pre_resume_mismatches=0,different_final_states=0,different_returned_answers=0,different_consistency=0,differences_without_two_pivots=0,example_changed_consistency=None)
  for match_id,values in sorted(records.items()):
   outcome=paired_outcomes(values.get('ab'),values.get('ba'))
   for k,v in outcome.items():summary[k]+=v
   if outcome.get('different_consistency') and summary['example_changed_consistency'] is None:
    summary['example_changed_consistency']=dict(match_id=match_id,ab=values['ab'],ba=values['ba'])
  paired[mode]=summary
 return arms,checks,paired


def verify(path):
 path=Path(path);meta=json.loads(path.read_text());g=load_manifest()
 for k in ('base_commit','freeze_commit'):
  if not re.fullmatch('[0-9a-f]{40}',meta[k]):raise ValueError('invalid provenance identity')
 if subprocess.check_output(['git','rev-parse',meta['freeze_commit']+'^'],cwd=ROOT,text=True).strip()!=meta['base_commit']:raise ValueError('freeze parent changed')
 for n in (PROTOCOL,str(DATASET.relative_to(ROOT))):
  if subprocess.check_output(['git','show',meta['freeze_commit']+':'+n],cwd=ROOT)!=(ROOT/n).read_bytes():raise ValueError('frozen grammar/protocol changed')
 if hashlib.sha256(DATASET.read_bytes()).hexdigest()!=meta['dataset_sha256'] or set(meta['source_sha256'])!=set(SOURCES):raise ValueError('source/grammar coverage changed')
 for n,h in meta['source_sha256'].items():
  if hashlib.sha256((ROOT/n).read_bytes()).hexdigest()!=h:raise ValueError('source identity changed: '+n)
  if n in INHERITED and subprocess.check_output(['git','show',meta['base_commit']+':'+n],cwd=ROOT)!=(ROOT/n).read_bytes():raise ValueError('inherited implementation/reference changed')
 if type(meta['results_file']) is not str or Path(meta['results_file']).name!=meta['results_file']:raise ValueError('raw filename required')
 raw=path.parent/meta['results_file']
 if hashlib.sha256(raw.read_bytes()).hexdigest()!=meta['results_sha256']:raise ValueError('compressed raw identity changed')
 with gzip.open(raw,'rt',encoding='utf-8') as stream:arms,checks,paired=recount((json.loads(line) for line in stream),g)
 if not same(arms,meta['summary']):raise ValueError('summary disagrees with independent reconstruction')
 groups=[a for arm in arms.values() for a in arm.values()];safe=arms['atomic_floor']
 criteria=dict(complete_evidence=all(a['infrastructure_errors']==0 for a in groups),
  supported_execution=all(all(a.get(k,1)==0 for k in ('caller_errors','transport_response_errors','publication_failures')) and a.get('actual_completed')==a['cases'] and a.get('publication_queries_inert')==a['cases'] for a in groups),
  atomic_membership_and_bounds=all(all(a.get(k,1)==0 for k in ('retired_decisions','retired_grants','rebound_ids','stale_result_snapshots','result_bound_violations')) and a.get('max_live_result_rows',3)<=2 for a in safe.values()),
  atomic_prefix_consistency=all(c['inconsistent_histories']==0 and c['consistent_histories']==safe[o]['cases'] and c['checked_prefixes']==c['consistent_prefixes'] for o,c in checks['atomic_floor'].items()),
  paired_controls=all(p['complete_pairs']==p['matched_pairs']==540 and p['pre_resume_mismatches']==p['differences_without_two_pivots']==0 for p in paired.values()),
  weak_counterexamples_retained=all(sum(c['inconsistent_histories'] for c in checks[m].values())>0 for m in ('erase_only','cached_floor')))
 return dict(summary=arms,prefix_checks=checks,paired_orders=paired,criteria=criteria,all_criteria_passed=all(criteria.values()))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('metadata',type=Path);a=p.parse_args();r=verify(a.metadata);print(json.dumps(r,indent=2,ensure_ascii=False));raise SystemExit(0 if r['all_criteria_passed'] else 1)
