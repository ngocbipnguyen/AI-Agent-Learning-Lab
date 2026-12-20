import pytest

from security.input_validation import validate_tool_arguments


def test_valid_send_email_arguments():

    arguments = {
        "to": "customer@example.com",
        "subject": "Support update",
        "body": "Your request has been received."
    }

    validate_tool_arguments("send_email", arguments)


def test_invalid_recipient_email():

    arguments = {
        "to": "invalid-email",
        "subject": "Support update",
        "body": "Your request has been received."
    }

    with pytest.raises(ValueError):
        validate_tool_arguments("send_email", arguments)


def test_empty_email_body():

    arguments = {
        "to": "customer@example.com",
        "subject": "Support update",
        "body": ""
    }

    with pytest.raises(ValueError):
        validate_tool_arguments("send_email", arguments)