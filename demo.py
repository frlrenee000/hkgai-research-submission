"""Print deterministic snapshots and score changes without external services."""
import json
from pathlib import Path
from src.assessment import reconstruct, attribute

if __name__ == '__main__':
    events = json.loads((Path(__file__).parent / 'data/events.json').read_text())
    for version in ['v1', 'v2a', 'v2b', 'v3', 'v4']:
        print(json.dumps({'version': version, 'units': reconstruct(events, version),
                          'scores': attribute(events, version)}, sort_keys=True))
