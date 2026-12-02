"""Two live application pauses, exact actions and paired resume orders."""
from __future__ import annotations
import argparse
import copy
from datetime import datetime,timezone
import gzip
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from experiments.generate_dual import DATASET,generate,load_grammar
from experiments.generate_histories import resolve
from experiments.run_exploration import INHERITED as PREVIOUS,parent,measure as previous_measure
from experiments.run_retention_comparison import Peer,snapshot
from src.recovery_retention.store import MODES,RecoveryRetentionStore

PROTOCOL='docs/DUAL_PROTOCOL.md'
INHERITED=PREVIOUS+('experiments/generate_histories.py','experiments/run_exploration.py','experiments/verify_exploration.py')
SOURCES=INHERITED+('experiments/generate_dual.py','experiments/run_dual_comparison.py','experiments/verify_dual_results.py','tests/test_dual.py',PROTOCOL)

def same(a,b):return json.dumps(a,sort_keys=True,ensure_ascii=False,separators=(',',':'))==json.dumps(b,sort_keys=True,ensure_ascii=False,separators=(',',':'))

def run_case(case,mode,g):
 row={**copy.deepcopy(case),'mode':mode,'status':'infrastructure_error','prefix':[],'steps':[],'publication_queries':[],'measures':None};peers={};phase='fixture'
 try:
  with tempfile.TemporaryDirectory(prefix='codeguardian-dual-') as d:
   store=RecoveryRetentionStore(Path(d)/'store',mode);store.initialize(b'approved=version-a\n')
   for r in g['seeds']:store.publish_once(1,r['request_id'],None if r['content_utf8'] is None else r['content_utf8'].encode())
   row['initial']=snapshot(store)
   for template in case['path']:phase='prefix';row['prefix'].append(parent(store,template,g))
   view=snapshot(store);bound={generation:resolve(case['pair'][role],view,g) for generation,role in ((1,'a'),(2,'b'))}
   for generation in (1,2):
    phase='start';role,request=bound[generation];action=dict(op='start',generation=generation,role=role,request=request,pauses=[case['pivots'][str(generation)]])
    peer=Peer(store.root,mode,action);peers[generation]=peer
    row['steps'].append(dict(action=action,command=peer.command,**peer.boundary(),snapshot=snapshot(store)))
   for generation in case['resume_order']:
    peer=peers[generation]
    if peer.pause is None:continue
    phase='resume';action=dict(op='resume',generation=generation,action=case['finishes'][str(generation)])
    row['steps'].append(dict(action=action,command=peer.resume(action),**peer.boundary(),snapshot=snapshot(store)))
   row['settled']=snapshot(store);phase='closure';row['closure']=parent(store,'close',g);row['final']=snapshot(store)
   for r in g['seeds']:
    phase='publication_queries';value=None if r['content_utf8'] is None else r['content_utf8'].encode();changed=None if value is not None else b'changed=publication\n'
    row['publication_queries'].append(dict(request=r,original=store.publish_once(1,r['request_id'],value),changed=store.publish_once(1,r['request_id'],changed)))
   row['after_publication_queries']=snapshot(store);row['status']='complete';row['measures']=measure(row)
 except Exception as e:row.update(error_phase=phase,error_type=type(e).__name__,error_detail=str(e))
 finally:
  for peer in peers.values():peer.close()
 return row

def measure(row):
 counts=previous_measure(row);counts.pop('pivots_realized');counts.pop('unreached_pivots')
 a,b=[int(any(e['kind']=='paused' for e in step['events'])) for step in row['steps'][:2]]
 counts.update(a_pivots=a,b_pivots=b,both_paused=a*b,one_paused=int(a+b==1),no_pauses=int(a+b==0),unreached_pivots=2-a-b,
  resume_actions=len(row['steps'])-2,requested_exit_slots=sum(v=='exit' for v in row['finishes'].values()))
 return counts

def empty():return {m:{o:dict(cases=0,infrastructure_errors=0) for o in ('ab','ba')} for m in MODES}
def add(arms,row,counts):
 a=arms[row['mode']][row['order']];a['cases']+=1
 if counts is None:a['infrastructure_errors']+=1;return
 for k,v in counts.items():a[k]=max(a.get(k,0),v) if k=='max_live_result_rows' else a.get(k,0)+int(v)

def summarize(rows,cases):
 arms=empty();keys=[]
 for row in rows:
  keys.append((row['case_id'],row['mode']));counts=None if row['status']!='complete' else measure(row)
  if counts is not None and not same(counts,row['measures']):raise ValueError('recorded counts changed')
  add(arms,row,counts)
 if len(keys)!=3240 or len(set(keys))!=3240 or set(keys)!={(c['case_id'],m) for c in cases for m in MODES}:raise ValueError('complete 3240-history grid required')
 return arms

def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--base-commit',required=True);p.add_argument('--freeze-commit',required=True);a=p.parse_args()
 for n in (PROTOCOL,str(DATASET.relative_to(ROOT))):
  if subprocess.check_output(['git','show',a.freeze_commit+':'+n],cwd=ROOT)!=(ROOT/n).read_bytes():raise ValueError('frozen grammar changed')
 for n in INHERITED:
  if subprocess.check_output(['git','show',a.base_commit+':'+n],cwd=ROOT)!=(ROOT/n).read_bytes():raise ValueError('inherited mechanism/reference changed')
 g=load_grammar();cases=generate(g);arms=empty();a.output.parent.mkdir(parents=True,exist_ok=True)
 with a.output.open('wb') as file:
  with gzip.GzipFile(fileobj=file,mode='wb',mtime=0) as stream:
   for i,c in enumerate(cases):
    for mode in MODES:
     row=run_case(c,mode,g);add(arms,row,row['measures']);stream.write((json.dumps(row,ensure_ascii=False,sort_keys=True)+'\n').encode())
    if (i+1)%100==0:print('completed',i+1,'of',len(cases),'histories per arm',flush=True)
 meta=dict(base_commit=a.base_commit,freeze_commit=a.freeze_commit,executed_at_utc=datetime.now(timezone.utc).isoformat(),python=sys.version,results_file=a.output.name,
  results_sha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),dataset_sha256=hashlib.sha256(DATASET.read_bytes()).hexdigest(),source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in SOURCES},summary=arms)
 a.output.with_suffix('').with_suffix('.metadata.json').write_text(json.dumps(meta,indent=2)+'\n');print(json.dumps(arms,indent=2))
 if any(a['infrastructure_errors'] for arm in arms.values() for a in arm.values()):raise SystemExit(1)

if __name__=='__main__':main()
