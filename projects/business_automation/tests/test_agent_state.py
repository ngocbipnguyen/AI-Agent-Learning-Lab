from projects.business_automation.agent.state import AgentState


def test_agent_state_isolation():
    state_a = AgentState()
    state_b = AgentState()

    state_a.messages.append("Email A")

    assert state_a.messages == ["Email A"]
    assert state_b.messages == []


def test_agent_state_default_iteration():
    state = AgentState()

    assert state.current_iteration == 0