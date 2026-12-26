def planner(task):
    return {'task': task, 'steps': ['split', 'normalize', 'validate']}

def worker(plan):
    return {'task': plan['task'], 'result': ' '.join(plan['task'].lower().split()), 'steps': plan['steps']}

def reviewer(output):
    return bool(output['result']) and len(output['result']) <= 120

def run(task):
    plan = planner(task)
    output = worker(plan)
    valid = reviewer(output)
    return {'trace': ['planner', 'worker', 'reviewer'], 'status': 'complete' if valid else 'rejected', 'output': output['result']}
if __name__ == '__main__':
    print(run('  Build   Project '))
