"""Strict external trace lifecycle, independent API search and certificate replay."""
from __future__ import annotations

from dataclasses import dataclass, replace
import copy
import itertools
import json

from experiments.trace_spec import Machine, canonical, transition

METHODS = {'replace_once': {'recovery_epoch', 'request_id', 'expected_token', 'owner'},
           'advance_epoch': {'expected_epoch'}, 'migrate_once': {'owner', 'token'}}
MAX_CALLS, MAX_SNAPSHOTS, MAX_EVENTS = 5, 16, 26


def integer(value, minimum=0):
    if type(value) is not int or not minimum <= value <= 2**63 - 1:
        raise ValueError('exact bounded integer required')


def fields(value, expected):
    if type(value) is not dict or set(value) != set(expected):
        raise ValueError('exact object fields required')


def request_shape(method, request):
    if type(method) is not str or method not in METHODS:
        raise ValueError('supported method required')
    fields(request, METHODS[method])
    for key, value in request.items():
        if key == 'request_id':
            if type(value) is not str or not 1 <= len(value) <= 128 or any(ord(c) < 32 or ord(c) == 127 for c in value):
                raise ValueError('valid request ID required')
            value.encode('utf-8')
        else:
            integer(value, 1)


def state_shape(state):
    fields(state, {'active_recovery_epoch', 'authority', 'publication_epoch', 'grants', 'receipts'})
    integer(state['active_recovery_epoch'], 1)
    integer(state['publication_epoch'], 1)
    if state['publication_epoch'] not in (1, 2):
        raise ValueError('publication epoch must be one or two')
    request_shape('migrate_once', state['authority'])
    if type(state['grants']) is not list or type(state['receipts']) is not list:
        raise ValueError('grant and receipt lists required')
    for grant in state['grants']:
        fields(grant, {'token', 'owner', 'previous'})
        integer(grant['token'], 1)
        integer(grant['owner'], 1)
        integer(grant['previous'])
    for receipt in state['receipts']:
        fields(receipt, METHODS['replace_once'] | {'outcome'})
        request_shape('replace_once', {k: v for k, v in receipt.items() if k != 'outcome'})
        if type(receipt['outcome']) is not dict:
            raise ValueError('receipt outcome object required')


@dataclass(frozen=True)
class Call:
    key: str
    method: str
    request: dict
    begin: int
    begin_seq: int
    finish: int | None = None
    finish_seq: int | None = None
    output: dict | None = None


@dataclass(frozen=True)
class Frame:
    time: int
    available: tuple
    closed: tuple
    state: str


@dataclass(frozen=True)
class Trace:
    document: dict
    calls: tuple
    frames: tuple


def read_trace(text):
    if type(text) is not str:
        raise ValueError('UTF-8 JSON text required')
    text.encode('utf-8')

    def pairs(items):
        result = {}
        for key, value in items:
            if key in result:
                raise ValueError('duplicate JSON object key')
            result[key] = value
        return result

    def nonfinite(_):
        raise ValueError('nonfinite JSON number')

    document = json.loads(text, object_pairs_hook=pairs, parse_constant=nonfinite)
    canonical(document).encode('utf-8')
    fields(document, {'schema_version', 'events'})
    events = document['events']
    if document['schema_version'] != 'codeguardian-trace-v1' or type(events) is not list or not 1 <= len(events) <= MAX_EVENTS:
        raise ValueError('bounded trace-v1 event list required')
    calls, frames, previous = {}, [], 0
    for seq, event in enumerate(events):
        if type(event) is not dict:
            raise ValueError('event object required')
        integer(event.get('seq'))
        integer(event.get('time'))
        if event['seq'] != seq or event['time'] < previous:
            raise ValueError('contiguous sequence and monotonic time required')
        previous = event['time']
        kind = event.get('kind')
        extra = {'invoke': {'call', 'method', 'input'}, 'return': {'call', 'output'}, 'crash': {'call'}, 'snapshot': {'state'}}
        if type(kind) is not str or kind not in extra:
            raise ValueError('known event kind required')
        fields(event, {'seq', 'time', 'kind'} | extra[kind])
        if seq == 0 and (kind != 'snapshot' or event['time'] != 0):
            raise ValueError('initial time-zero snapshot required')
        if kind == 'snapshot':
            state_shape(event['state'])
            frames.append(Frame(event['time'], tuple(calls), tuple(k for k, c in calls.items() if c.finish is not None), canonical(event['state'])))
            if len(frames) > MAX_SNAPSHOTS:
                raise ValueError('snapshot bound exceeded')
            continue
        key = event['call']
        if type(key) is not str or not 1 <= len(key) <= 128:
            raise ValueError('bounded nonempty call ID required')
        key.encode('utf-8')
        if kind == 'invoke':
            if key in calls or len(calls) == MAX_CALLS:
                raise ValueError('call identity reused or bound exceeded')
            request_shape(event['method'], event['input'])
            calls[key] = Call(key, event['method'], copy.deepcopy(event['input']), event['time'], seq)
        else:
            if key not in calls or calls[key].finish is not None:
                raise ValueError('completion requires an existing live call')
            if kind == 'return' and type(event['output']) is not dict:
                raise ValueError('reply JSON object required')
            calls[key] = replace(calls[key], finish=event['time'], finish_seq=seq,
                                 output=copy.deepcopy(event['output']) if kind == 'return' else None)
    if events[-1]['kind'] != 'snapshot':
        raise ValueError('terminal snapshot required')
    return Trace(document, tuple(calls.values()), tuple(frames))


def observations(trace):
    """Independent decoder projection for comparison with the retained adapter."""
    calls = {c.key: c for c in trace.calls}
    role = {'replace_once': 'replace', 'advance_epoch': 'advance', 'migrate_once': 'close'}
    result = []
    for frame in trace.frames:
        history = []
        for key in frame.available:
            call = calls[key]
            history.append(dict(id=key, role=role[call.method], request=copy.deepcopy(call.request), start=call.begin,
                                end=call.finish if key in frame.closed else None,
                                answer=copy.deepcopy(call.output) if key in frame.closed else None))
        state = json.loads(frame.state)
        result.append(dict(time=frame.time, history=history, state=dict(floor=state['active_recovery_epoch'],
                           lease=state['authority'], target=state['publication_epoch'], grants=state['grants'], results=state['receipts'])))
    return result


def respects_order(order):
    positions = {c.key: i for i, c in enumerate(order)}
    return all(a.finish_seq is None or a.finish_seq >= b.begin_seq or positions[a.key] < positions[b.key]
               for a in order for b in order if a.key != b.key)


def has_witness(trace):
    required = tuple(c for c in trace.calls if c.output is not None)
    optional = tuple(c for c in trace.calls if c.output is None)
    for bits in itertools.product((False, True), repeat=len(optional)):
        selected = required + tuple(c for c, keep in zip(optional, bits) if keep)
        for order in itertools.permutations(selected):
            if not respects_order(order):
                continue
            state, states = Machine(), [canonical(Machine().visible())]
            for call in order:
                state, output = transition(state, call.method, call.request, call.output)
                if call.output is not None and canonical(output) != canonical(call.output):
                    break
                states.append(canonical(state.visible()))
            else:
                positions = {c.key: i for i, c in enumerate(order)}
                possible = {0}
                lower_time = 0
                for frame in trace.frames:
                    next_cuts = set()
                    for previous in possible:
                        time = lower_time
                        for cut in range(previous, len(order) + 1):
                            if cut > previous:
                                call = order[cut - 1]
                                time = max(time, call.begin)
                                if call.key not in frame.available or time > frame.time or (call.finish is not None and time > call.finish):
                                    break
                            due = all(key not in positions or positions[key] < cut for key in frame.closed)
                            if due and states[cut] == frame.state:
                                next_cuts.add(cut)
                    possible, lower_time = next_cuts, frame.time
                    if not possible:
                        break
                if len(order) in possible:
                    return True
    return False


def check_certificate(trace, certificate):
    try:
        fields(certificate, {'order', 'times', 'answers', 'cuts', 'omitted', 'deferred'})
        order, times, answers, cuts, omitted, deferred = (certificate[k] for k in ('order', 'times', 'answers', 'cuts', 'omitted', 'deferred'))
        if any(type(v) is not list for v in (order, times, answers, cuts, omitted, deferred)):
            return False
        for value in times + cuts:
            integer(value)
        catalog = {c.key: c for c in trace.calls}
        ids = order + omitted + deferred
        if any(type(k) is not str for k in ids) or len(ids) != len(set(ids)) or set(ids) != set(catalog):
            return False
        if len(times) != len(order) or len(answers) != len(order) or len(cuts) != len(trace.frames):
            return False
        if any(catalog[k].finish is None or catalog[k].output is not None for k in omitted):
            return False
        if any(catalog[k].finish is not None for k in deferred):
            return False
        if any(c.output is not None and c.key not in order for c in trace.calls) or not respects_order([catalog[k] for k in order]):
            return False
        state, previous, lower_time = Machine(), 0, 0
        positions = {key: i for i, key in enumerate(order)}
        for frame, cut in zip(trace.frames, cuts):
            if not previous <= cut <= len(order):
                return False
            time = lower_time
            for i in range(previous, cut):
                call, at = catalog[order[i]], times[i]
                if call.key not in frame.available or at < max(time, call.begin) or at > frame.time or (call.finish is not None and at > call.finish):
                    return False
                state, predicted = transition(state, call.method, call.request, call.output)
                if canonical(predicted) != canonical(answers[i]) or (call.output is not None and canonical(predicted) != canonical(call.output)):
                    return False
                time = at
            if any(key in positions and positions[key] >= cut for key in frame.closed) or canonical(state.visible()) != frame.state:
                return False
            previous, lower_time = cut, frame.time
        return previous == len(order)
    except (KeyError, TypeError, ValueError, IndexError):
        return False


def classification(wire):
    try:
        trace = read_trace(wire)
    except (ValueError, TypeError, UnicodeError) as error:
        return dict(classification='invalid', reason=str(error))
    return dict(classification='consistent' if has_witness(trace) else 'inconsistent')


def matches_source(wire, source_wire):
    source = read_trace(source_wire)
    try:
        candidate = read_trace(wire)
    except (ValueError, TypeError, UnicodeError):
        return False
    return canonical(candidate.document) == canonical(source.document)
