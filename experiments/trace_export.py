"""Direct retained-row exporter; imports no earlier adapter or API model."""
from __future__ import annotations

import copy
import json


def export_row(row):
    events, calls, children, clock = [], 0, {}, 0
    methods = {'replace': 'replace_once', 'advance': 'advance_epoch', 'close': 'migrate_once'}

    def emit(kind, time, **data):
        events.append(dict(seq=len(events), time=time, kind=kind, **copy.deepcopy(data)))

    def snapshot(value):
        emit('snapshot', clock, state=dict(active_recovery_epoch=value['active_recovery_epoch'],
             authority={k: value['lease'][k] for k in ('owner', 'token')}, publication_epoch=value['active_epoch'],
             grants=value['grants'], receipts=value['retained_results']))

    def parent(value):
        nonlocal clock, calls
        key = 'p' + str(calls)
        calls += 1
        emit('invoke', clock + 1, call=key, method=methods[value['role']], input=value['request'])
        emit('return', clock + 2, call=key, output=value['response'])
        clock += 3
        snapshot(value['after'])

    snapshot(row['initial'])
    for value in row['prefix']:
        parent(value)
    for boundary in row['steps']:
        action = boundary['action']
        clock += 1
        if action['op'] == 'start':
            key = 'c' + str(action['generation'])
            children[action['generation']] = key
            calls += 1
            emit('invoke', clock, call=key, method=methods[action['role']], input=action['request'])
        else:
            key = children[action['generation']]
        clock += 1
        replies = [e['response'] for e in boundary['events'] if e['kind'] == 'caller_result']
        if len(replies) > 1 or (replies and boundary['returncode'] != 0):
            raise ValueError('observed reply/termination disagreement')
        if replies:
            emit('return', clock, call=key, output=replies[0])
        elif boundary['returncode'] == 73:
            emit('crash', clock, call=key)
        elif boundary['returncode'] is not None:
            raise ValueError('terminal child lacks reply or marked exit')
        snapshot(boundary['snapshot'])
    snapshot(row['settled'])
    parent(row['closure'])
    snapshot(row['final'])
    snapshot(row['after_publication_queries'])
    return json.dumps(dict(schema_version='codeguardian-trace-v1', events=events), sort_keys=True,
                      ensure_ascii=False, separators=(',', ':'), allow_nan=False)
