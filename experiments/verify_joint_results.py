"""Recompute retained-history joint analysis and independently check certificates."""
from __future__ import annotations
import argparse
import gzip
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from experiments import verify_dual_results as dual
from experiments import verify_third_results as third
from experiments.verify_exploration import linearize,same
from experiments.joint_history import joint_witness,encode
from experiments.joint_oracle import exhaustive_joint,check_certificate
from experiments.joint_observations import observations_from_row

MODES=('erase_only','cached_floor','atomic_floor')
DATASET=ROOT/'experiments/tasks/joint-eval-v1/manifest.json'
CONTROLS='experiments/tasks/joint-eval-v1/controls.json'
PROTOCOL='docs/JOINT_PROTOCOL.md'
REFERENCES={'dual-v1':(dual,'order'),'third-v1':(third,'placement')}
INHERITED=tuple(sorted(set(dual.SOURCES+third.SOURCES+('experiments/tasks/dual-eval-v1/grammar.json','experiments/tasks/third-eval-v1/grammar.json'))))
SOURCES=INHERITED+('experiments/joint_history.py','experiments/joint_oracle.py','experiments/joint_observations.py','experiments/run_joint_analysis.py','experiments/verify_joint_results.py','tests/test_joint.py',CONTROLS,PROTOCOL)


def digest(value):return hashlib.sha256(value).hexdigest()

def load_manifest(path=DATASET):
 g=json.loads(Path(path).read_text());fields={'schema_version','max_calls','max_observations','corpora','controls','control_count','expected_control_gaps','expected_records','modes'}
 if set(g)!=fields or g['schema_version']!='joint-eval-v1' or not same([g['max_calls'],g['max_observations'],g['control_count'],g['expected_records']],[5,16,12,5832]) or g['controls']!=CONTROLS or g['expected_control_gaps']!=['producer_swap','forgotten_effect'] or g['modes']!=list(MODES):raise ValueError('fixed joint-analysis domain required')
 expected=[('dual-v1','experiments/results/2026-12-02-dual-v1.metadata.json',3240,1080),('third-v1','experiments/results/2026-12-03-third-v1.metadata.json',2592,864)]
 if type(g['corpora']) is not list or len(g['corpora'])!=2:raise ValueError('two retained corpora required')
 for c,(name,metadata,records,per_arm) in zip(g['corpora'],expected):
  if set(c)!={'id','metadata','metadata_sha256','results','results_sha256','records','per_arm'} or c['id']!=name or c['metadata']!=metadata or not same([c['records'],c['per_arm']],[records,per_arm]):raise ValueError('retained corpus binding changed')
  for k in ('metadata_sha256','results_sha256'):
   if type(c[k]) is not str or not re.fullmatch('[0-9a-f]{64}',c[k]):raise ValueError('pinned SHA-256 required')
  expected_raw=metadata.removesuffix('.metadata.json')+'.jsonl.gz'
  if c['results']!=expected_raw:raise ValueError('exact retained raw path required')
 return g

def verify_inputs(base,freeze,g):
 for commit in (base,freeze):
  if type(commit) is not str or not re.fullmatch('[0-9a-f]{40}',commit):raise ValueError('exact Git identity required')
 if subprocess.check_output(['git','rev-parse',freeze+'^'],cwd=ROOT,text=True).strip()!=base:raise ValueError('freeze parent changed')
 for n in (PROTOCOL,str(DATASET.relative_to(ROOT)),CONTROLS):
  if subprocess.check_output(['git','show',freeze+':'+n],cwd=ROOT)!=(ROOT/n).read_bytes():raise ValueError('frozen analytical input changed')
 for n in INHERITED:
  if subprocess.check_output(['git','show',base+':'+n],cwd=ROOT)!=(ROOT/n).read_bytes():raise ValueError('inherited implementation/reference changed')
 for c in g['corpora']:
  for filename,sha in ((c['metadata'],c['metadata_sha256']),(c['results'],c['results_sha256'])):
   data=(ROOT/filename).read_bytes()
   if digest(data)!=sha or subprocess.check_output(['git','show',base+':'+filename],cwd=ROOT)!=data:raise ValueError('retained evidence identity changed')

def verify_originals(g):
 original={}
 for c in g['corpora']:
  module,_=REFERENCES[c['id']];result=module.verify(ROOT/c['metadata'])
  if not result['all_criteria_passed']:raise ValueError('original evidence verification failed')
  original[c['id']]=dict(criteria=result['criteria'],all_criteria_passed=True)
 return original

def source_rows(g):
 for corpus in g['corpora']:
  module,field=REFERENCES[corpus['id']];grammar=module.load_manifest();declarations={c['case_id']:c for c in module.declarations(grammar)};seen=set();count=0
  with gzip.open(ROOT/corpus['results'],'rb') as stream:
   for index,line in enumerate(stream,1):
    row=json.loads(line);key=(row['case_id'],row['mode']);count+=1
    if key in seen or row['case_id'] not in declarations or row['mode'] not in MODES:raise ValueError('duplicate or unknown source history')
    seen.add(key);binding=dict(corpus=corpus['id'],case_id=row['case_id'],mode=row['mode'],group=row[field],source_row=index,source_line_sha256=digest(line))
    yield binding,row,declarations[row['case_id']],grammar
  expected={(name,mode) for name in declarations for mode in MODES}
  if count!=corpus['records'] or seen!=expected:raise ValueError('complete retained corpus grid required')

def analyze_source(binding,row,case,grammar):
 result={**binding,'status':'analysis_error'};phase='original_trace'
 try:
  module,_=REFERENCES[binding['corpus']];counts,stats=module.evaluate(row,case,grammar)
  if counts is None:return {**binding,'status':'original_infrastructure_error'}
  phase='adapter';observations=observations_from_row(row)
  local_results=[linearize(o['history'],o['state']) is not None for o in observations]
  if len(observations)!=stats['checked_prefixes'] or sum(local_results)!=stats['consistent_prefixes'] or all(local_results)!=(stats['first_failure'] is None):raise ValueError('adapter/local reconstruction disagreement')
  phase='joint_frontier';joint=joint_witness(observations)
  phase='exhaustive_oracle';oracle=exhaustive_joint(observations)
  phase='certificate';certificate=check_certificate(observations,joint['witness']) if joint['consistent'] else None
  result.update(status='complete',observations_sha256=digest(encode(observations).encode()),observations=len(observations),local_consistent=all(local_results),local_consistent_observations=sum(local_results),
   joint=joint,oracle_consistent=oracle,certificate_valid=certificate)
 except Exception as error:result.update(error_phase=phase,error_type=type(error).__name__,error_detail=str(error))
 return result

def control_analysis():
 doc=json.loads((ROOT/CONTROLS).read_text());controls=doc.get('controls',[])
 if doc.get('schema_version')!='joint-controls-v1' or len(controls)!=12 or len({c['id'] for c in controls})!=12:raise ValueError('twelve exact abstract controls required')
 results=[]
 for c in controls:
  observations=c['observations'];local=all(linearize(o['history'],o['state']) is not None for o in observations);joint=joint_witness(observations);oracle=exhaustive_joint(observations)
  results.append(dict(id=c['id'],expected_local=c['expected_local'],expected_joint=c['expected_joint'],local_consistent=local,joint=joint,oracle_consistent=oracle,
   certificate_valid=check_certificate(observations,joint['witness']) if joint['consistent'] else None))
 return results

def empty_summary(g):
 summary={}
 for c in g['corpora']:
  groups=('ab','ba') if c['id']=='dual-v1' else ('before','between','after')
  summary[c['id']]={m:{group:dict(histories=0,complete=0,analysis_errors=0,original_infrastructure_errors=0,observations=0,local_consistent=0,joint_consistent=0,local_pass_joint_fail=0,joint_pass_local_fail=0,
   joint_processed_observations=0,oracle_disagreements=0,certificates_valid=0,certificate_failures=0,peak_frontier=0) for group in groups} for m in MODES}
 return summary

def add_record(summary,r):
 group=summary[r['corpus']][r['mode']][r['group']];group['histories']+=1
 if r['status']!='complete':group['original_infrastructure_errors' if r['status']=='original_infrastructure_error' else 'analysis_errors']+=1;return
 group['complete']+=1;group['observations']+=r['observations'];group['local_consistent']+=r['local_consistent'];group['joint_consistent']+=r['joint']['consistent']
 group['local_pass_joint_fail']+=r['local_consistent'] and not r['joint']['consistent'];group['joint_pass_local_fail']+=r['joint']['consistent'] and not r['local_consistent']
 group['joint_processed_observations']+=r['joint']['checked_observations'];group['oracle_disagreements']+=r['joint']['consistent']!=r['oracle_consistent']
 group['certificates_valid']+=r['certificate_valid'] is True;group['certificate_failures']+=r['joint']['consistent'] and r['certificate_valid'] is not True
 group['peak_frontier']=max(group['peak_frontier'],r['joint']['peak_frontier'])

def criteria_for(g,summary,controls):
 groups=[v for corpus in summary.values() for mode in corpus.values() for v in mode.values()];safe=[v for corpus in summary.values() for v in corpus['atomic_floor'].values()]
 gaps={c['id'] for c in controls if c['local_consistent'] and not c['joint']['consistent']}
 return dict(complete_reanalysis=sum(v['histories'] for v in groups)==g['expected_records'] and all(v['complete']==v['histories'] for v in groups),
  frontier_oracle_agreement=all(v['oracle_disagreements']==0 for v in groups) and all(c['joint']['consistent']==c['oracle_consistent'] for c in controls),
  positive_certificates=all(v['certificate_failures']==0 and v['certificates_valid']==v['joint_consistent'] for v in groups) and all(not c['joint']['consistent'] or c['certificate_valid'] is True for c in controls),
  expected_abstract_controls=len(controls)==12 and all(same(c['expected_local'],c['local_consistent']) and same(c['expected_joint'],c['joint']['consistent']) for c in controls) and gaps==set(g['expected_control_gaps']),
  joint_implies_local=all(v['joint_pass_local_fail']==0 for v in groups),
  atomic_whole_history=all(v['joint_consistent']==v['histories'] for v in safe))

def verify(path):
 path=Path(path);meta=json.loads(path.read_text());g=load_manifest();verify_inputs(meta['base_commit'],meta['freeze_commit'],g)
 if digest(DATASET.read_bytes())!=meta['dataset_sha256'] or set(meta['source_sha256'])!=set(SOURCES):raise ValueError('source/manifest coverage changed')
 for name,sha in meta['source_sha256'].items():
  if digest((ROOT/name).read_bytes())!=sha:raise ValueError('analysis source identity changed: '+name)
 if type(meta['results_file']) is not str or Path(meta['results_file']).name!=meta['results_file']:raise ValueError('analysis raw filename required')
 raw=path.parent/meta['results_file']
 if digest(raw.read_bytes())!=meta['results_sha256']:raise ValueError('analysis archive identity changed')
 original=verify_originals(g);controls=control_analysis();summary=empty_summary(g);seen=0
 with gzip.open(raw,'rt',encoding='utf-8') as stream:
  for binding,row,case,grammar in source_rows(g):
   line=stream.readline()
   if not line:raise ValueError('missing retained-history analysis row')
   actual=json.loads(line);expected=analyze_source(binding,row,case,grammar)
   if not same(actual,expected):raise ValueError('analysis/certificate contradicts source history: '+binding['case_id'])
   add_record(summary,expected);seen+=1
  if stream.read():raise ValueError('extra retained-history analysis rows')
 if seen!=g['expected_records'] or not same(summary,meta['summary']) or not same(controls,meta['controls']) or not same(original,meta['original_verifications']):raise ValueError('reanalysis summary or controls changed')
 criteria=criteria_for(g,summary,controls)
 return dict(summary=summary,controls=controls,original_verifications=original,criteria=criteria,all_criteria_passed=all(criteria.values()))

if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('metadata',type=Path);a=p.parse_args();r=verify(a.metadata);print(json.dumps(r,indent=2,ensure_ascii=False));raise SystemExit(0 if r['all_criteria_passed'] else 1)
