"""Immutable implementation of TRACE_CONTRACT, independent of earlier models."""
from __future__ import annotations

from dataclasses import dataclass, replace
import json


def canonical(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(',', ':'), allow_nan=False)


@dataclass(frozen=True)
class Receipt:
    epoch: int
    key: str
    token: int
    owner: int
    outcome: str

    def visible(self):
        return dict(recovery_epoch=self.epoch, request_id=self.key, expected_token=self.token,
                    owner=self.owner, outcome=json.loads(self.outcome))


@dataclass(frozen=True)
class Machine:
    epoch: int = 1
    owner: int = 1
    token: int = 1
    publication: int = 1
    grants: tuple = ((1, 1, 0),)
    receipts: tuple = ()

    def authority(self):
        return dict(owner=self.owner, token=self.token)

    def visible(self):
        return dict(active_recovery_epoch=self.epoch, authority=self.authority(),
                    publication_epoch=self.publication,
                    grants=[dict(token=t, owner=o, previous=p) for t, o, p in self.grants],
                    receipts=[r.visible() for r in self.receipts])


def transition(machine, method, request, observed_output=None):
    """Inputs have already passed the wire schema; never mutate caller data."""
    def response(status, **extra):
        identity = {k: request[k] for k in ('recovery_epoch', 'request_id')} if method == 'replace_once' else {}
        return dict(status=status, **identity, **extra)

    if observed_output is not None and observed_output.get('status') == 'busy':
        return machine, response('busy', sqlite_errorcode=5)

    if method == 'advance_epoch':
        if request['expected_epoch'] != machine.epoch:
            return machine, response('epoch_conflict', active_recovery_epoch=machine.epoch)
        kept = tuple(r for r in machine.receipts if r.epoch >= machine.epoch + 1)
        changed = replace(machine, epoch=machine.epoch + 1, receipts=kept)
        return changed, response('advanced', previous_epoch=machine.epoch,
                                 active_recovery_epoch=changed.epoch,
                                 removed_receipts=len(machine.receipts) - len(kept))

    if method == 'migrate_once':
        if machine.publication == 2:
            return machine, response('completed', active_epoch=2)
        if canonical(request) != canonical(machine.authority()):
            return machine, response('stale_lease', active_epoch=1)
        return replace(machine, publication=2), response('migrated', active_epoch=2, **request)

    if method != 'replace_once':
        raise ValueError('unsupported API method')
    epoch, key = request['recovery_epoch'], request['request_id']
    if epoch != machine.epoch:
        return machine, response('retired' if epoch < machine.epoch else 'future_epoch',
                                 active_recovery_epoch=machine.epoch)
    for receipt in machine.receipts:
        if (receipt.epoch, receipt.key) == (epoch, key):
            if (receipt.token, receipt.owner) != (request['expected_token'], request['owner']):
                return machine, response('request_conflict')
            return machine, response('replayed', outcome=json.loads(receipt.outcome))
    if len(machine.receipts) == 2:
        return machine, response('capacity_exhausted', capacity=2)

    changed = machine
    if machine.publication == 2:
        outcome = dict(status='completed', active_epoch=2)
    elif request['expected_token'] != machine.token:
        outcome = dict(status='conflict', lease=machine.authority())
    else:
        changed = replace(machine, owner=request['owner'], token=machine.token + 1,
                          grants=machine.grants + ((machine.token + 1, request['owner'], machine.token),))
        outcome = dict(status='reclaimed', lease=changed.authority(), previous=machine.token)
    receipt = Receipt(epoch, key, request['expected_token'], request['owner'], canonical(outcome))
    changed = replace(changed, receipts=tuple(sorted(changed.receipts + (receipt,), key=lambda r: (r.epoch, r.key))))
    return changed, response('recorded', outcome=outcome)
