"""Frozen two-pivot grammar with matched continuation orders."""
from __future__ import annotations
import itertools
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DATASET=ROOT/'experiments/tasks/dual-eval-v1/grammar.json'

def load_grammar(path=DATASET):
 g=json.loads(Path(path).read_text())
 if g['schema_version']!='dual-eval-v1' or type(g['capacity']) is not int or g['capacity']!=2 or g['prefixes']!=[[],['current_a'],['advance']]:raise ValueError('fixed dual-pivot grammar required')
 return g

def generate(g):
 cases=[]
 for seed,p,a,b,fa,fb,o in itertools.product(range(3),range(5),range(3),range(3),range(2),range(2),range(2)):
  pair=g['pairs'][p];stages=lambda role:g['advance_pivots'] if role=='advance' else g['request_pivots']
  match=f'd-{seed}-{p}-{a}-{b}-{fa}-{fb}';order=('ab','ba')[o]
  cases.append(dict(case_id=match+'-'+order,match_id=match,family='dual',path=list(g['prefixes'][seed]),pair=dict(pair),pivots={'1':stages(pair['a'])[a],'2':stages(pair['b'])[b]},finishes={'1':g['finishes'][fa],'2':g['finishes'][fb]},resume_order=list(g['resume_orders'][o]),order=order))
 if len(cases)!=1080 or len({c['case_id'] for c in cases})!=1080:raise ValueError('complete 1080-history grammar required')
 return cases
