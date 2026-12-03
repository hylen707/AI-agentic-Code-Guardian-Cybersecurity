"""A fixed third input at three controlled insertion opportunities."""
from __future__ import annotations
import itertools
import json
from pathlib import Path
from experiments.generate_histories import resolve as previous_resolve

ROOT=Path(__file__).resolve().parents[1]
DATASET=ROOT/'experiments/tasks/third-eval-v1/grammar.json'

def load_grammar(path=DATASET):
 g=json.loads(Path(path).read_text())
 if g['schema_version']!='third-eval-v1' or type(g['capacity']) is not int or g['capacity']!=2 or g['prefixes']!=[[],['current_a']]:raise ValueError('fixed third-caller grammar required')
 return g

def resolve(template,state,g):
 if template!='current_d':return previous_resolve(template,state,g)
 return 'replace',dict(recovery_epoch=state['active_recovery_epoch'],request_id=g['keys']['d'],expected_token=state['lease']['token'],owner=4)

def generate(g):
 cases=[]
 for seed,p,a,b,f,o,c,placement in itertools.product(range(2),range(3),range(2),range(2),range(3),range(2),range(2),range(3)):
  pair=g['pairs'][p];stages=lambda role:g['advance_pivots'] if role=='advance' else g['request_pivots']
  match=f't-{seed}-{p}-{a}-{b}-{f}-{o}-{c}';position=g['placements'][placement]
  cases.append(dict(case_id=match+'-'+position,triple_id=match,family='third',path=list(g['prefixes'][seed]),pair=dict(pair),pivots={'1':stages(pair['a'])[a],'2':stages(pair['b'])[b]},
   finishes=dict(g['finish_plans'][f]),resume_order=list(g['resume_orders'][o]),order=('ab','ba')[o],interloper=g['interlopers'][c],placement=position))
 if len(cases)!=864 or len({c['case_id'] for c in cases})!=864:raise ValueError('complete 864-history grammar required')
 return cases
