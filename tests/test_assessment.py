import json
from pathlib import Path
from copy import deepcopy
import unittest
from src.assessment import reconstruct, attribute

EVENTS = json.loads((Path(__file__).parents[1] / 'data/events.json').read_text())

def event(i, parents=(), actor='A', ops=()):
    return dict(id=i, parents=list(parents), actor=actor, ops=list(ops))

def put(unit='x', value=1):
    return dict(op='set', unit=unit, value=value)

def delete(unit='x'):
    return dict(op='delete', unit=unit)

class AssessmentTests(unittest.TestCase):
    def test_root(self):
        assert reconstruct(EVENTS, 'v1') == {'lyrics': {'value': 'first draft', 'actor': 'A'}}

    def test_merge(self):
        state = reconstruct(EVENTS, 'v3')
        assert set(state) == {'lyrics', 'melody', 'arrangement'}
        assert state['lyrics']['value'] == 'merged draft'
        assert state['melody']['actor'] == 'AI'

    def test_history_and_exact_scores(self):
        assert 'melody' not in reconstruct(EVENTS, 'v4')
        assert 'melody' in reconstruct(EVENTS, 'v3')
        assert attribute(EVENTS, 'v2a') == {'A': .5, 'AI': .5}
        assert attribute(EVENTS, 'v3') == {'AI': 1/3, 'C': 2/3}
        assert attribute(EVENTS, 'v4') == {'C': 1.0}

    def test_order_and_parent_permutation(self):
        changed = deepcopy(EVENTS[::-1])
        next(e for e in changed if e['id'] == 'v3')['parents'].reverse()
        assert reconstruct(changed, 'v4') == reconstruct(EVENTS, 'v4')

    def test_isolation_nested_values(self):
        events = [event('r', ops=[put(value={'a': [1]})])]
        before = deepcopy(events)
        result = reconstruct(events, 'r')
        result['x']['value']['a'].append(2)
        assert events == before
        assert reconstruct(events, 'r')['x']['value'] == {'a': [1]}

    def test_diamond_does_not_double_count(self):
        events = [event('r', ops=[put()]), event('a', ['r']), event('b', ['r']),
                  event('m', ['a', 'b'])]
        assert attribute(events, 'm') == {'A': 1.0}

    def test_conflict_requires_explicit_resolution(self):
        events = [event('r', ops=[put()]), event('a', ['r'], 'B', [put(value=2)]),
                  event('b', ['r']), event('m', ['a', 'b'])]
        with self.assertRaisesRegex(ValueError, 'Unresolved'):
            reconstruct(events, 'm')
        events[-1]['ops'] = [put(value=3)]
        assert reconstruct(events, 'm')['x']['value'] == 3

    def test_same_value_distinct_writes_are_provenance_conflict(self):
        events = [event('a', actor='A', ops=[put()]), event('b', actor='B', ops=[put()]),
                  event('m', ['a', 'b'])]
        with self.assertRaisesRegex(ValueError, 'Unresolved'):
            reconstruct(events, 'm')

    def test_tombstone_prevents_silent_resurrection(self):
        events = [event('r', ops=[put()]), event('d', ['r'], ops=[delete()]),
                  event('b', ['r']), event('m', ['d', 'b'])]
        with self.assertRaisesRegex(ValueError, 'Unresolved'):
            reconstruct(events, 'm')
        events[-1]['ops'] = [delete()]
        assert reconstruct(events, 'm') == {}
        assert attribute(events, 'm') == {}

    def test_replacement_and_reintroduction(self):
        events = [event('r', ops=[put()]), event('d', ['r'], ops=[delete()]),
                  event('n', ['d'], 'B', [put(value=2)])]
        assert attribute(events, 'n') == {'B': 1.0}
        assert reconstruct(events, 'r')['x']['value'] == 1

    def test_invalid(self):
        cases = [
            [event('a'), event('a')],
            [event('a', ['missing'])],
            [event('a', ['a'])],
            [event('a', ['b']), event('b', ['a'])],
            [event('r'), event('a', ['r', 'r'])],
            [event('r', ops=[delete()])],
            [event('r', ops=[dict(op='unknown', unit='x')])],
            [event('r', ops=[dict(op='set', unit='x')])],
            [event('r', ops=[dict(op='delete', unit='x', value=1)])],
            [event('r', ops=[put(value=float('nan'))])],
            [event('r', actor='')],
            [dict(id='r', actor='A', parents='bad', ops=[])],
            [event('r', ops=[put(unit='')])],
            [event('r', ops=[put(value={1: 'bad'})])],
        ]
        for events in cases:
            with self.subTest(events=events):
                with self.assertRaises(ValueError):
                    reconstruct(events, "r")

    def test_unknown_empty_and_whole_graph_validation(self):
        with self.assertRaises(ValueError):
            reconstruct([], 'missing')
        with self.assertRaises(ValueError):
            reconstruct([event('r'), event('bad', ['missing'])], 'r')
        assert attribute([event('r')], 'r') == {}

    def test_long_chain_without_recursion_limit(self):
        events = [event('0', ops=[put()])]
        events += [event(str(i), [str(i-1)]) for i in range(1, 1200)]
        assert attribute(events, '1199') == {'A': 1.0}

    def test_normalization_and_noop_policy(self):
        events = [event('a', ops=[put()]), event('b', ['a'], 'B', [put()])]
        assert attribute(events, 'b') == {'B': 1.0}
        for e in EVENTS:
            scores = attribute(EVENTS, e['id'])
            self.assertAlmostEqual(sum(scores.values()), 1)
            assert all(0 <= s <= 1 for s in scores.values())

if __name__ == "__main__":
    unittest.main()
