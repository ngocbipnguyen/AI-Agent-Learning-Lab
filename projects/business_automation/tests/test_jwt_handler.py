from projects.business_automation.security.jwt_handler import (
    create_access_token,
    decode_access_token
)


def test_create_and_decode_token():
    user_id = "user-123"

    token = create_access_token(user_id)

    payload = decode_access_token(token)

    assert payload is not None
    assert payload["sub"] == user_id
    assert "exp" in payload


def test_invalid_token():
    payload = decode_access_token("invalid.token.value")

    assert payload is None