"""Deterministic DAG replay and surviving-unit attribution. See REPORT.md."""
from collections import Counter, deque
from copy import deepcopy
from dataclasses import dataclass
import json
import math


@dataclass(frozen=True)
class _Record:
    # Canonical JSON distinguishes JSON values (including true versus 1).
    payload: str
    actor: str
    origin: str
    deleted: bool = False


def _name(value):
    return isinstance(value, str) and bool(value.strip())


def _json(value):
    def check(x):
        if x is None or type(x) in (str, bool, int):
            return
        if type(x) is float and math.isfinite(x):
            return
        if type(x) is list:
            for item in x:
                check(item)
            return
        if type(x) is dict and all(type(k) is str for k in x):
            for item in x.values():
                check(item)
            return
        raise ValueError('Values must be finite JSON data')
    check(value)
    return json.dumps(value, sort_keys=True, ensure_ascii=False, allow_nan=False)


def _replay(events):
    if not isinstance(events, list):
        raise ValueError('events must be a list')
    nodes = {}
    for event in deepcopy(events):
        if not isinstance(event, dict) or not _name(event.get('id')):
            raise ValueError('Each event needs a nonempty string id')
        eid = event['id']
        if eid in nodes:
            raise ValueError(f'Duplicate event id: {eid}')
        if not _name(event.get('actor')):
            raise ValueError(f'Invalid actor: {eid}')
        parents, ops = event.get('parents'), event.get('ops')
        if not isinstance(parents, list) or not all(_name(p) for p in parents):
            raise ValueError(f'Invalid parents: {eid}')
        if len(set(parents)) != len(parents):
            raise ValueError(f'Duplicate parent: {eid}')
        if not isinstance(ops, list):
            raise ValueError(f'Invalid operations: {eid}')
        for op in ops:
            if not isinstance(op, dict) or not _name(op.get('unit')):
                raise ValueError(f'Invalid operation: {eid}')
            kind = op.get('op')
            if kind == 'set' and set(op) == {'op', 'unit', 'value'}:
                _json(op['value'])
            elif kind == 'delete' and set(op) == {'op', 'unit'}:
                pass
            else:
                raise ValueError(f'Invalid operation fields/type: {eid}')
        nodes[eid] = event
    children = {eid: [] for eid in nodes}
    indegree = {}
    for eid, event in nodes.items():
        indegree[eid] = len(event['parents'])
        for parent in event['parents']:
            if parent not in nodes:
                raise ValueError(f'Missing parent: {parent}')
            children[parent].append(eid)
    ready = deque(eid for eid in nodes if indegree[eid] == 0)
    states = {}
    while ready:
        eid = ready.popleft()
        event = nodes[eid]
        alternatives = {}
        for parent in event['parents']:
            for unit, record in states[parent].items():
                alternatives.setdefault(unit, set()).add(record)
        conflicts = {u for u, records in alternatives.items() if len(records) > 1}
        state = {u: next(iter(records)) for u, records in alternatives.items()
                 if len(records) == 1}
        for op in event['ops']:
            unit = op['unit']
            if op['op'] == 'set':
                state[unit] = _Record(_json(op['value']), event['actor'], eid)
            else:
                if unit not in conflicts and (unit not in state or state[unit].deleted):
                    raise ValueError(f'Delete of missing unit {unit}: {eid}')
                state[unit] = _Record('null', event['actor'], eid, True)
            conflicts.discard(unit)
        if conflicts:
            raise ValueError(f'Unresolved merge conflicts in {eid}: {sorted(conflicts)}')
        states[eid] = state
        for child in children[eid]:
            indegree[child] -= 1
            if indegree[child] == 0:
                ready.append(child)
    if len(states) != len(nodes):
        raise ValueError('Version graph contains a cycle')
    return states


def reconstruct(events: list[dict], version_id: str) -> dict:
    """Replay and validate the whole DAG; return a fresh selected snapshot.

    Merge uses conservative union with persistent tombstones. Distinct write
    origins conflict, even with identical values. An explicit set/delete is
    required. No-op sets are recorded writes and receive last-setter credit.
    """
    states = _replay(events)
    if not _name(version_id) or version_id not in states:
        raise ValueError(f'Unknown version: {version_id!r}')
    return {unit: {'value': json.loads(record.payload), 'actor': record.actor}
            for unit, record in sorted(states[version_id].items()) if not record.deleted}


def attribute(events: list[dict], version_id: str) -> dict[str, float]:
    """Unit-weight surviving share, sum 1 for nonempty work; empty work -> {}.

    Only actors with surviving units appear. This is not causal or legal credit.
    """
    counts = Counter(unit['actor'] for unit in reconstruct(events, version_id).values())
    total = sum(counts.values())
    return {actor: counts[actor] / total for actor in sorted(counts)}
