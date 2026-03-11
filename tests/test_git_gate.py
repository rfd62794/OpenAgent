from openagent.git_gate import GitGate

def test_git_gate_requires_confirmation():
    gate = GitGate("/dummy")
    assert gate.commit_and_push(lambda: False) is False
