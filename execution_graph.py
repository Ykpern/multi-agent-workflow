"""Canonical task deduplication and dependency state transitions."""

from collections import defaultdict

def analyze(data):
    canonical={}
    nodes=[]
    groups=defaultdict(list)
    for task in data["tasks"]:
        text=" ".join(task["text"].lower().split())
        if not text:
            nodes.append({"id":task["id"],"status":"rejected","stages":[]})
            continue
        if text in canonical:
            duplicate=canonical[text]
            nodes.append({"id":task["id"],"status":"deduplicated","source":duplicate})
            groups[duplicate].append(task["id"])
            continue
        canonical[text]=task["id"]
        # A deterministic local pipeline, not external model agents.
        stages=[{"stage":"plan","dependency":None},{"stage":"execute","dependency":"plan"},{"stage":"review","dependency":"execute"}]
        nodes.append({"id":task["id"],"status":"ready","stages":stages})
    return {"task_graph":nodes,"canonical_tasks":len(canonical),"duplicate_groups":dict(groups)}
