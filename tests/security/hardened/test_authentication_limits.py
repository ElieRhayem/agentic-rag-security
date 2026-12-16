from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import Mock

import pytest

from app.security.authentication_limits import AuthenticationLimiter
from app.security.resource_limits import ResourceLimitError

USERNAME = "synthetic_student"
SOURCE_IP = "127.0.0.1"


@pytest.fixture
def limiter():

    return AuthenticationLimiter()


def fail(limiter, username=USERNAME, source_ip=SOURCE_IP):

    return limiter.authenticate(
        username,
        source_ip,
        lambda: None,
    )


def succeed(limiter, username=USERNAME, source_ip=SOURCE_IP):

    return limiter.authenticate(
        username,
        source_ip,
        lambda: "authenticated",
    )


def exhaust_username(limiter):

    for _ in range(5):
        assert fail(limiter) is None


def test_five_failed_attempts_are_processed(limiter):

    exhaust_username(limiter)


def test_sixth_failed_attempt_is_blocked(limiter):

    exhaust_username(limiter)

    with pytest.raises(ResourceLimitError) as exc:
        fail(limiter)

    assert 1 <= exc.value.retry_after <= 300


def test_blocked_attempt_does_not_verify_password(limiter):

    exhaust_username(limiter)

    verifier = Mock(return_value=None)

    with pytest.raises(ResourceLimitError):

        limiter.authenticate(
            USERNAME,
            SOURCE_IP,
            verifier,
        )

    verifier.assert_not_called()


def test_username_normalization(limiter):

    exhaust_username(limiter)

    with pytest.raises(ResourceLimitError):

        fail(
            limiter,
            username=" SYNTHETIC_STUDENT ",
        )


def test_username_limit_applies_across_source_ips(limiter):

    exhaust_username(limiter)

    with pytest.raises(ResourceLimitError):

        fail(
            limiter,
            source_ip="192.0.2.10",
        )


def test_independent_username_remains_available(limiter):

    exhaust_username(limiter)

    assert succeed(
        limiter,
        username="another_student",
    ) == "authenticated"


def test_successful_authentication_clears_failures(limiter):

    for _ in range(4):
        fail(limiter)

    assert succeed(limiter) == "authenticated"

    exhaust_username(limiter)

    with pytest.raises(ResourceLimitError):
        fail(limiter)


def test_username_restriction_expires(limiter, monkeypatch):

    clock = Mock(return_value=100.0)

    monkeypatch.setattr(
        "app.security.authentication_limits.time.monotonic",
        clock,
    )

    exhaust_username(limiter)

    clock.return_value = 399.0

    with pytest.raises(ResourceLimitError):
        fail(limiter)

    clock.return_value = 400.0

    assert succeed(limiter) == "authenticated"


def test_ip_quota_blocks_multiple_usernames(limiter):

    for number in range(30):

        assert fail(
            limiter,
            username=f"synthetic_user_{number}",
        ) is None

    with pytest.raises(ResourceLimitError):

        fail(
            limiter,
            username="additional_user",
        )


def test_ip_quota_expires(limiter, monkeypatch):

    clock = Mock(return_value=100.0)

    monkeypatch.setattr(
        "app.security.authentication_limits.time.monotonic",
        clock,
    )

    for number in range(30):

        fail(
            limiter,
            username=f"synthetic_user_{number}",
        )

    with pytest.raises(ResourceLimitError):

        fail(
            limiter,
            username="additional_user",
        )

    clock.return_value = 400.0

    assert succeed(
        limiter,
        username="additional_user",
    ) == "authenticated"


def test_independent_source_ip_remains_available(limiter):

    for number in range(30):

        fail(
            limiter,
            username=f"synthetic_user_{number}",
        )

    assert succeed(
        limiter,
        username="another_student",
        source_ip="192.0.2.20",
    ) == "authenticated"


def test_success_does_not_reset_ip_quota(limiter):

    for _ in range(30):

        assert succeed(limiter) == "authenticated"

    with pytest.raises(ResourceLimitError):
        succeed(limiter)


def test_verifier_exception_releases_reservation(limiter):

    for _ in range(4):
        fail(limiter)

    def broken_verifier():
        raise RuntimeError("Synthetic verification error")

    with pytest.raises(RuntimeError):

        limiter.authenticate(
            USERNAME,
            SOURCE_IP,
            broken_verifier,
        )

    assert succeed(limiter) == "authenticated"


def test_concurrent_attempt_cannot_bypass_limit(limiter):

    for _ in range(4):
        fail(limiter)

    started = Event()
    release = Event()

    def delayed_verifier():

        started.set()

        assert release.wait(timeout=5)


    with ThreadPoolExecutor(max_workers=1) as executor:

        future = executor.submit(
            limiter.authenticate,
            USERNAME,
            SOURCE_IP,
            delayed_verifier,
        )

        try:

            assert started.wait(timeout=5)

            verifier = Mock(return_value=None)

            with pytest.raises(ResourceLimitError):

                limiter.authenticate(
                    USERNAME,
                    SOURCE_IP,
                    verifier,
                )

            verifier.assert_not_called()

        finally:

            release.set()

        assert future.result(timeout=5) is None

    with pytest.raises(ResourceLimitError):
        fail(limiter)
