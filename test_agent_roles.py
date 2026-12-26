from agent_roles import run
assert run('  Make   Tool ')['output'] == 'make tool'
assert run('')['status'] == 'rejected'
assert run('hello')['trace'] == ['planner', 'worker', 'reviewer']
print('Workflow tests passed')
