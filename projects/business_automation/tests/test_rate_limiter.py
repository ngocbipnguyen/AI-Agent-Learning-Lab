from projects.business_automation.security.rate_limiter import RateLimiter


def test_allow_request_within_limit():
    limiter = RateLimiter(
        max_calls=3,
        time_window=10
    )

    assert limiter.allow_request("user_1") is True
    assert limiter.allow_request("user_1") is True
    assert limiter.allow_request("user_1") is True
    assert limiter.allow_request("user_1") is False


def test_users_have_separate_limits():
    limiter = RateLimiter(
        max_calls=2,
        time_window=10
    )

    assert limiter.allow_request("user_1") is True
    assert limiter.allow_request("user_1") is True
    assert limiter.allow_request("user_1") is False

    # User khác vẫn có quota riêng
    assert limiter.allow_request("user_2") is True