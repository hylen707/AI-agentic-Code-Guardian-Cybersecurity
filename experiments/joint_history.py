"""A bounded evolving frontier over all observable snapshots of one history."""
from __future__ import annotations
import copy
import json
from experiments.verify_exploration import initial_spec,apply_spec,same

MAX_CALLS=5
MAX_OBSERVATIONS=16


def encode(value):return json.dumps(value,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False)

def integer(value,minimum=0):
 if type(value) is not int or not minimum<=value<=2**63-1:raise ValueError('exact bounded integer required')

def request_schema(role,r):
 if type(r) is not dict:raise ValueError('request object required')
 fields={'replace':{'recovery_epoch','request_id','expected_token','owner'},'advance':{'expected_epoch'},'close':{'owner','token'}}
 if type(role) is not str or role not in fields or set(r)!=fields[role]:raise ValueError('exact API input fields required')
 for k,v in r.items():
  if k=='request_id':
   if type(v) is not str or not 1<=len(v)<=128 or any(ord(c)<32 or ord(c)==127 for c in v):raise ValueError('valid request ID required')
   v.encode('utf-8')
  else:integer(v,1)

def state_schema(s):
 if type(s) is not dict or set(s)!={'floor','lease','target','grants','results'}:raise ValueError('exact application projection required')
 integer(s['floor'],1);integer(s['target'],1)
 if s['target'] not in (1,2) or type(s['lease']) is not dict or set(s['lease'])!={'owner','token'}:raise ValueError('valid target and authority required')
 for v in s['lease'].values():integer(v,1)
 if type(s['grants']) is not list or type(s['results']) is not list:raise ValueError('grant/result arrays required')
 for grant in s['grants']:
  if type(grant) is not dict or set(grant)!={'owner','token','previous'}:raise ValueError('exact grant fields required')
  integer(grant['owner'],1);integer(grant['token'],1);integer(grant['previous'])
 for r in s['results']:
  if type(r) is not dict or set(r)!={'recovery_epoch','request_id','expected_token','owner','outcome'} or type(r['outcome']) is not dict:raise ValueError('exact result fields required')
  request_schema('replace',{k:v for k,v in r.items() if k!='outcome'})
 encode(s).encode('utf-8')

def validate_observations(observations):
 if type(observations) is not list or not 1<=len(observations)<=MAX_OBSERVATIONS:raise ValueError('one to sixteen observations required')
 previous=[];previous_time=-1
 for index,o in enumerate(observations):
  if type(o) is not dict or set(o)!={'time','history','state'}:raise ValueError('exact observation fields required')
  integer(o['time']);state_schema(o['state']);history=o['history']
  if o['time']<previous_time or type(history) is not list or not len(previous)<=len(history)<=MAX_CALLS:raise ValueError('monotonic bounded history required')
  if index==0 and(o['time']!=0 or history):raise ValueError('initial time-zero empty history required')
  ids=[]
  for i,c in enumerate(history):
   if type(c) is not dict or set(c)!={'id','role','request','start','end','answer'} or type(c['id']) is not str or not c['id']:raise ValueError('exact call schema required')
   c['id'].encode('utf-8');ids.append(c['id']);request_schema(c['role'],c['request']);integer(c['start'])
   if c['start']>o['time']:raise ValueError('future invocation in observation')
   if c['end'] is not None:
    integer(c['end'])
    if not c['start']<=c['end']<=o['time']:raise ValueError('invalid observed termination')
   if c['answer'] is not None and(type(c['answer']) is not dict or c['end'] is None):raise ValueError('reply requires observed termination')
   encode(c).encode('utf-8')
   if i<len(previous):
    old=previous[i]
    if any(not same(old[k],c[k]) for k in ('id','role','request','start')):raise ValueError('call identity/input changed')
    if old['end'] is not None:
     if not same(old,c):raise ValueError('completed call was rewritten')
    elif c['end'] is not None and c['end']<=previous_time:raise ValueError('termination retroactively inserted')
   elif c['start']<previous_time:raise ValueError('invocation retroactively inserted')
  if len(ids)!=len(set(ids)):raise ValueError('duplicate call identity')
  previous=history;previous_time=o['time']
 return observations

def joint_witness(observations):
 validate_observations(observations)
 frontier=[dict(state=initial_spec(),applied={},omitted=(),order=(),times=(),answers=(),cuts=())]
 sizes=[];expanded=0;previous_time=0
 for index,o in enumerate(observations):
  calls={c['id']:c for c in o['history']};accepted={};seen=set()
  def explore(state,applied,omitted,order,times,answers,cursor,cuts):
   nonlocal expanded
   key=(encode(state),encode(applied),omitted,cursor)
   if key in seen:return
   seen.add(key);expanded+=1
   resolved=set(applied)|set(omitted)
   due=all(c['id'] in resolved for c in o['history'] if c['end'] is not None)
   if due and same(state,o['state']):
    identity=(encode(state),encode(applied),omitted)
    accepted.setdefault(identity,dict(state=state,applied=applied,omitted=omitted,order=order,times=times,answers=answers,cuts=cuts+(len(order),)))
   for c in o['history']:
    cid=c['id']
    if cid in resolved:continue
    if c['end'] is not None and c['answer'] is None:
     explore(state,applied,tuple(sorted(omitted+(cid,))),order,times,answers,cursor,cuts)
    if any(j['id'] not in resolved and j['id']!=cid and j['end'] is not None and j['end']<c['start'] for j in o['history']):continue
    at=max(cursor,c['start'])
    if at>o['time'] or(c['end'] is not None and at>c['end']):continue
    new_state,predicted=apply_spec(state,c)
    if c['answer'] is not None and not same(predicted,c['answer']):continue
    new_applied={**applied,cid:dict(at=at,answer=copy.deepcopy(predicted))}
    explore(new_state,new_applied,omitted,order+(cid,),times+(at,),answers+(copy.deepcopy(predicted),),at,cuts)
  for node in frontier:
   compatible=True
   for cid,effect in node['applied'].items():
    call=calls[cid]
    if(call['end'] is not None and effect['at']>call['end']) or(call['answer'] is not None and not same(effect['answer'],call['answer'])):compatible=False;break
   if compatible:explore(node['state'],node['applied'],node['omitted'],node['order'],node['times'],node['answers'],previous_time,node['cuts'])
  frontier=list(accepted.values());sizes.append(len(frontier));previous_time=o['time']
  if not frontier:return dict(consistent=False,checked_observations=index+1,first_failure=index,frontier_sizes=sizes,peak_frontier=max(sizes),expanded_candidates=expanded,witness=None)
 node=frontier[0];resolved=set(node['applied'])|set(node['omitted']);deferred=sorted(c['id'] for c in observations[-1]['history'] if c['id'] not in resolved)
 certificate=dict(order=list(node['order']),times=list(node['times']),answers=list(node['answers']),cuts=list(node['cuts']),omitted=list(node['omitted']),deferred=deferred)
 return dict(consistent=True,checked_observations=len(observations),first_failure=None,frontier_sizes=sizes,peak_frontier=max(sizes),expanded_candidates=expanded,witness=certificate)
