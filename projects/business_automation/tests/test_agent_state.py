from projects.business_automation.agent.state import AgentState


def test_agent_state_isolation():
    state_a = AgentState(request_id="request-A")
    state_b = AgentState(request_id="request-B")

    state_a.messages.append("Email A")

    assert state_a.messages == ["Email A"]
    assert state_b.messages == []


def test_agent_state_default_values():
    state = AgentState(request_id="request-001")

    assert state.current_iteration == 0
    assert state.status == "running"
    assert state.error is None


def test_agent_state_can_update_status():
    state = AgentState(request_id="request-001")

    state.status = "failed"
    state.error = "Tool execution failed"

    assert state.status == "failed"
    assert state.error == "Tool execution failed"


from projects.business_automation.agent.result import AgentResult


def test_agent_result_success():
    result = AgentResult(
        request_id="request-001",
        status="completed",
        response="Ticket created successfully."
    )

    assert result.request_id == "request-001"
    assert result.status == "completed"
    assert result.response == "Ticket created successfully."
    assert result.error is None


def test_agent_result_failure():
    result = AgentResult(
        request_id="request-002",
        status="failed",
        error="OpenAI API request failed."
    )

    assert result.status == "failed"
    assert result.response is None
    assert result.error == "OpenAI API request failed."