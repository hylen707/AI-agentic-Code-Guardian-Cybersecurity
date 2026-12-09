"""Immutable observation adapter for validated Phase 23/24 raw records."""
from __future__ import annotations
import copy
from experiments.verify_exploration import projection


def observations_from_row(row):
 clock=0;history=[];operations={};observations=[]
 def observe(snapshot):observations.append(dict(time=clock,history=copy.deepcopy(history),state=projection(snapshot)))
 def parent(q):
  nonlocal clock
  clock+=1;history.append(dict(id='p'+str(len(history)),role=q['role'],request=copy.deepcopy(q['request']),start=clock,end=clock+1,answer=copy.deepcopy(q['response'])));clock+=2
  observe(q['after'])
 observe(row['initial'])
 for q in row['prefix']:parent(q)
 for step in row['steps']:
  action=step['action'];generation=action['generation'];clock+=1
  if action['op']=='start':
   operation=dict(id='c'+str(generation),role=action['role'],request=copy.deepcopy(action['request']),start=clock,end=None,answer=None)
   operations[generation]=operation;history.append(operation)
  else:operation=operations[generation]
  clock+=1
  for event in step['events']:
   if event['kind']=='caller_result':operation['answer']=copy.deepcopy(event['response'])
  if step['returncode'] is not None:operation['end']=clock
  observe(step['snapshot'])
 observe(row['settled']);parent(row['closure']);observe(row['final']);observe(row['after_publication_queries'])
 return observations
