import json
from types import SimpleNamespace

from projects.business_automation.agent import runner
from projects.business_automation.tools.registry import ToolConfig
import uuid

class FakeAssistantMessage:
    def __init__(self, content, tool_calls):
        self.content = content
        self.tool_calls = tool_calls

    def model_dump(self, exclude_none=True):
        return {
            "role": "assistant",
            "content": self.content,
            "tool_calls": [
                {
                    "id": call.id,
                    "type": "function",
                    "function": {
                        "name": call.function.name,
                        "arguments": call.function.arguments
                    }
                }
                for call in self.tool_calls or []
            ]
        }

def test_retryable_tool_retries_after_timeout(monkeypatch):
    calls = {"count": 0}

    def fake_tool(**kwargs):
        calls["count"] += 1

        if calls["count"] < 3:
            raise TimeoutError("Temporary timeout")

        return json.dumps({"status": "success"})

    tool_config = ToolConfig(
        function=fake_tool,
        retryable=True,
        max_retries=2,
        timeout=3
    )

    assert tool_config.retryable is True
    assert tool_config.max_retries == 2

    fake_tool_call = SimpleNamespace(
        id="call_123",
        function=SimpleNamespace(
            name="draft_support_reply",
            arguments='{"ticket_id": "SUP-001"}'
        )
    )

    llm_responses = [
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content=None,
                        tool_calls=[fake_tool_call]
                    )
                )
            ]
        ),
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content="Task completed.",
                        tool_calls=None
                    )
                )
            ]
        )
    ]


    def fake_llm_create(**kwargs):
        return llm_responses.pop(0)

    monkeypatch.setattr(
        runner.client.chat.completions,
        "create",
        fake_llm_create
    )

    monkeypatch.setitem(
        runner.tool_registry,
        "draft_support_reply",
        tool_config
    )

    monkeypatch.setattr(
        runner,
        "validate_tool_arguments",
        lambda tool_name, arguments: None
    )

    result = runner.run_agent(
        email="Please draft a support reply.",
        authenticated_user_email="customer@example.com",
        user_id="user_123",
        job_id=f"test_job_{uuid.uuid4()}"
    )

    assert result.status == "completed"
    assert result.response == "Task completed."
    assert calls["count"] == 3



def test_non_retryable_tool_does_not_retry(monkeypatch):
    calls = {"count": 0}

    def fake_tool(**kwargs):
        calls["count"] += 1
        raise TimeoutError("Email server timeout")

    tool_config = ToolConfig(
        function=fake_tool,
        retryable=False,
        max_retries=0,
        timeout=3
    )

    fake_tool_call = SimpleNamespace(
        id="call_email_123",
        function=SimpleNamespace(
            name="send_email",
            arguments='{"to": "customer@example.com", "subject": "Test", "body": "Hello"}'
        )
    )

    llm_responses = [
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content=None,
                        tool_calls=[fake_tool_call]
                    )
                )
            ]
        ),
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content="Email operation requires verification.",
                        tool_calls=None
                    )
                )
            ]
        )
    ]

    def fake_llm_create(**kwargs):
        return llm_responses.pop(0)

    monkeypatch.setattr(
        runner.client.chat.completions,
        "create",
        fake_llm_create
    )

    monkeypatch.setitem(
        runner.tool_registry,
        "send_email",
        tool_config
    )

    monkeypatch.setattr(
        runner,
        "validate_tool_arguments",
        lambda tool_name, arguments: None
    )

    monkeypatch.setattr(
        runner,
        "request_human_approval",
        lambda tool_name, arguments: True
    )
    result = runner.run_agent(
        email="Please send a test email.",
        authenticated_user_email="customer@example.com",
        user_id="user_123",
        job_id=f"test_job_{uuid.uuid4()}"
    )

    assert result.status == "completed"
    assert calls["count"] == 1



def test_unknown_operation_is_blocked(monkeypatch):
    calls = {"count": 0}

    def fake_tool(**kwargs):
        calls["count"] += 1
        raise TimeoutError("Email server timeout")

    tool_config = ToolConfig(
        function=fake_tool,
        retryable=False,
        max_retries=0,
        timeout=3
    )

    fake_tool_call_1 = SimpleNamespace(
        id="call_email_1",
        function=SimpleNamespace(
            name="send_email",
            arguments='{"to": "customer@example.com", "subject": "Test", "body": "Hello"}'
        )
    )

    fake_tool_call_2 = SimpleNamespace(
        id="call_email_2",
        function=SimpleNamespace(
            name="send_email",
            arguments='{"to": "customer@example.com", "subject": "Test", "body": "Hello"}'
        )
    )

    llm_responses = [
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content=None,
                        tool_calls=[fake_tool_call_1]
                    )
                )
            ]
        ),
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content=None,
                        tool_calls=[fake_tool_call_2]
                    )
                )
            ]
        ),
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content="Operation was blocked.",
                        tool_calls=None
                    )
                )
            ]
        )
    ]

    def fake_llm_create(**kwargs):
        return llm_responses.pop(0)

    monkeypatch.setattr(
        runner.client.chat.completions,
        "create",
        fake_llm_create
    )

    monkeypatch.setitem(
        runner.tool_registry,
        "send_email",
        tool_config
    )

    monkeypatch.setattr(
        runner,
        "validate_tool_arguments",
        lambda tool_name, arguments: None
    )

    monkeypatch.setattr(
        runner,
        "request_human_approval",
        lambda tool_name, arguments: True
    )

    result = runner.run_agent(
        email="Please send a test email.",
        authenticated_user_email="customer@example.com",
        user_id="user_123",
        job_id=f"test_job_{uuid.uuid4()}"
    )

    assert result.status == "completed"
    assert result.response == "Operation was blocked."
    assert calls["count"] == 1


def test_different_operation_is_not_blocked(monkeypatch):
    calls = {"count": 0}

    def fake_tool(**kwargs):
        calls["count"] += 1

        if kwargs["to"] == "customer_a@example.com":
            raise TimeoutError("Email server timeout")

        return json.dumps({"status": "success"})

    tool_config = ToolConfig(
        function=fake_tool,
        retryable=False,
        max_retries=0,
        timeout=3
    )

    fake_tool_call_1 = SimpleNamespace(
        id="call_email_a",
        function=SimpleNamespace(
            name="send_email",
            arguments='{"to": "customer_a@example.com", "subject": "Test A", "body": "Hello A"}'
        )
    )

    fake_tool_call_2 = SimpleNamespace(
        id="call_email_b",
        function=SimpleNamespace(
            name="send_email",
            arguments='{"to": "customer_b@example.com", "subject": "Test B", "body": "Hello B"}'
        )
    )

    llm_responses = [
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content=None,
                        tool_calls=[fake_tool_call_1]
                    )
                )
            ]
        ),
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content=None,
                        tool_calls=[fake_tool_call_2]
                    )
                )
            ]
        ),
        SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=FakeAssistantMessage(
                        content="Email B was sent successfully.",
                        tool_calls=None
                    )
                )
            ]
        )
    ]


    def fake_llm_create(**kwargs):
        return llm_responses.pop(0)

    monkeypatch.setattr(
        runner.client.chat.completions,
        "create",
        fake_llm_create
    )

    monkeypatch.setitem(
        runner.tool_registry,
        "send_email",
        tool_config
    )

    monkeypatch.setattr(
        runner,
        "validate_tool_arguments",
        lambda tool_name, arguments: None
    )

    monkeypatch.setattr(
        runner,
        "request_human_approval",
        lambda tool_name, arguments: True
    )

    result = runner.run_agent(
        email="Please send emails to customer A and B.",
        authenticated_user_email="customer@example.com",
        user_id="user_123",
        job_id=f"test_job_{uuid.uuid4()}"
    )

    assert result.status == "completed"
    assert result.response == "Email B was sent successfully."
    assert calls["count"] == 2