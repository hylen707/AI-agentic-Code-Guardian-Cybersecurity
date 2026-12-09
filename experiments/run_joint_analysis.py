"""Read-only reanalysis of pinned Phase 23/24 histories; no process replay."""
from __future__ import annotations
import argparse
from datetime import datetime,timezone
import gzip
import hashlib
import json
from pathlib import Path
import sys

ROOT=Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:sys.path.insert(0,str(ROOT))
from experiments.verify_joint_results import DATASET,SOURCES,load_manifest,verify_inputs,verify_originals,source_rows,analyze_source,control_analysis,empty_summary,add_record,criteria_for


def main():
 p=argparse.ArgumentParser();p.add_argument('--output',type=Path,required=True);p.add_argument('--base-commit',required=True);p.add_argument('--freeze-commit',required=True);a=p.parse_args()
 g=load_manifest();verify_inputs(a.base_commit,a.freeze_commit,g);original=verify_originals(g);controls=control_analysis();summary=empty_summary(g);a.output.parent.mkdir(parents=True,exist_ok=True);count=0
 with a.output.open('wb') as file:
  with gzip.GzipFile(fileobj=file,mode='wb',mtime=0) as stream:
   for binding,row,case,grammar in source_rows(g):
    result=analyze_source(binding,row,case,grammar);add_record(summary,result);stream.write((json.dumps(result,sort_keys=True,ensure_ascii=False)+'\n').encode());count+=1
    if count%500==0:print('reanalyzed',count,'of',g['expected_records'],'retained histories',flush=True)
 if count!=g['expected_records']:raise ValueError('complete retained-history denominator required')
 meta=dict(base_commit=a.base_commit,freeze_commit=a.freeze_commit,executed_at_utc=datetime.now(timezone.utc).isoformat(),python=sys.version,results_file=a.output.name,
  results_sha256=hashlib.sha256(a.output.read_bytes()).hexdigest(),dataset_sha256=hashlib.sha256(DATASET.read_bytes()).hexdigest(),source_sha256={n:hashlib.sha256((ROOT/n).read_bytes()).hexdigest() for n in SOURCES},
  original_verifications=original,controls=controls,summary=summary)
 a.output.with_suffix('').with_suffix('.metadata.json').write_text(json.dumps(meta,indent=2,ensure_ascii=False)+'\n');criteria=criteria_for(g,summary,controls);print(json.dumps(criteria,indent=2))
 if not all(criteria.values()):raise SystemExit(1)

if __name__=='__main__':main()
