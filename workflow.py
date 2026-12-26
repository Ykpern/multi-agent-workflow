"""Execute a batch of local agent tasks, track role-level transitions, detect duplicates and summarize workflow validation outcomes."""
from app import run as execute
from collections import Counter

def run(data):
    records = []
    seen = set()
    for task in data['tasks']:
        key = ' '.join(task['text'].lower().split())
        if key in seen:
            records.append({'id': task['id'], 'status': 'duplicate', 'trace': []})
            continue
        seen.add(key)
        result = execute(task['text'])
        records.append({'id': task['id'], **result})
    return {'records': records, 'status_counts': dict(Counter((r['status'] for r in records))), 'agent_invocations': sum((len(r['trace']) for r in records))}
