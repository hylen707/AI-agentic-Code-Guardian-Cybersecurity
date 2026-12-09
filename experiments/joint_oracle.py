"""Full-order/cut enumeration and separate whole-history certificate replay."""
from __future__ import annotations
import itertools
from experiments.verify_exploration import initial_spec,apply_spec,same


def exhaustive_joint(observations):
 """Requires the validated bounded observation schema; imports no frontier."""
 catalog=observations[-1]['history'];mandatory=[c for c in catalog if c['answer'] is not None];optional=[c for c in catalog if c['answer'] is None]
 for flags in itertools.product((False,True),repeat=len(optional)):
  included=mandatory+[c for c,flag in zip(optional,flags) if flag]
  for order in itertools.permutations(included):
   positions={c['id']:i for i,c in enumerate(order)}
   if any(j['end'] is not None and j['end']<c['start'] and positions[j['id']]>positions[c['id']] for c in order for j in order):continue
   state=initial_spec();states=[state];valid=True
   for c in order:
    state,answer=apply_spec(state,c)
    if c['answer'] is not None and not same(answer,c['answer']):valid=False;break
    states.append(state)
   if not valid:continue
   memo=set()
   def cuts(index,previous,cursor):
    if index==len(observations):return previous==len(order)
    key=(index,previous,cursor)
    if key in memo:return False
    memo.add(key);o=observations[index];available={c['id'] for c in o['history']}
    for cut in range(previous,len(order)+1):
     if not same(states[cut],o['state']) or any(c['id'] not in available for c in order[:cut]):continue
     if any(c['end'] is not None and c['end']<=o['time'] and positions[c['id']]>=cut for c in order):continue
     at=cursor;possible=True
     for c in order[previous:cut]:
      at=max(at,c['start'])
      if at>o['time'] or(c['end'] is not None and at>c['end']):possible=False;break
     if possible and cuts(index+1,cut,o['time']):return True
    return False
   if cuts(0,0,0):return True
 return False


def check_certificate(observations,witness):
 """Replay a supplied order/cuts certificate without using the frontier search."""
 try:
  fields={'order','times','answers','cuts','omitted','deferred'}
  if type(witness) is not dict or set(witness)!=fields or any(type(witness[k]) is not list for k in fields):return False
  order,times,answers,cuts,omitted,deferred=(witness[k] for k in ('order','times','answers','cuts','omitted','deferred'))
  catalog={c['id']:c for c in observations[-1]['history']};n=len(order)
  if len(times)!=n or len(answers)!=n or len(cuts)!=len(observations):return False
  if any(type(v) is not int or v<0 for v in times+cuts):return False
  categories=order+omitted+deferred
  if any(type(v) is not str for v in categories) or len(categories)!=len(set(categories)) or set(categories)!=set(catalog):return False
  if any(catalog[c]['answer'] is not None or catalog[c]['end'] is None for c in omitted):return False
  if any(catalog[c]['answer'] is not None or catalog[c]['end'] is not None for c in deferred):return False
  positions={cid:i for i,cid in enumerate(order)}
  if any(c['answer'] is not None and c['id'] not in positions for c in catalog.values()):return False
  if any(catalog[j]['end'] is not None and catalog[j]['end']<catalog[i]['start'] and positions[j]>positions[i] for i in order for j in order):return False
  state=initial_spec();previous=0;cursor=0
  for index,o in enumerate(observations):
   cut=cuts[index]
   if not previous<=cut<=n:return False
   available={c['id'] for c in o['history']}
   for k in range(previous,cut):
    cid=order[k];c=catalog[cid];at=times[k]
    if cid not in available or at<cursor or at<c['start'] or at>o['time'] or(c['end'] is not None and at>c['end']):return False
    state,predicted=apply_spec(state,c)
    if not same(predicted,answers[k]) or(c['answer'] is not None and not same(predicted,c['answer'])):return False
    cursor=at
   if any(c['end'] is not None and c['end']<=o['time'] and positions[c['id']]>=cut for c in catalog.values() if c['id'] in positions):return False
   if not same(state,o['state']):return False
   previous=cut;cursor=o['time']
  return previous==n
 except(KeyError,TypeError,ValueError,IndexError):return False
