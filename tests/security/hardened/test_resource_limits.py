from concurrent.futures import ThreadPoolExecutor
from threading import Event
from unittest.mock import patch

import pytest

from app.security.resource_limits import (
    ChatResourceLimiter,
    ResourceLimitError,
)


def test_requests_within_limit_are_allowed():
    limiter = ChatResourceLimiter()

    for _ in range(10):
        with limiter.acquire("student_001"):
            pass


def test_request_above_limit_is_rejected():
    limiter = ChatResourceLimiter()

    with patch(
        "app.security.resource_limits.time.monotonic",
        return_value=100.0,
    ):
        for _ in range(10):
            with limiter.acquire("student_001"):
                pass

        with (
            pytest.raises(ResourceLimitError) as exc,
            limiter.acquire("student_001"),
        ):
            pass

        assert exc.value.retry_after == 60


def test_rate_limit_recovers_after_window():
    limiter = ChatResourceLimiter()

    with patch(
        "app.security.resource_limits.time.monotonic",
        return_value=100.0,
    ):
        for _ in range(10):
            with limiter.acquire("student_001"):
                pass

    with (
        patch(
            "app.security.resource_limits.time.monotonic",
            return_value=161.0,
        ),
        limiter.acquire("student_001"),
    ):
        pass


def test_rate_limits_are_independent_per_user():
    limiter = ChatResourceLimiter()

    for _ in range(10):
        with limiter.acquire("student_001"):
            pass

    with limiter.acquire("student_002"):
        pass


def test_same_user_concurrency_is_rejected():
    limiter = ChatResourceLimiter()

    with (
        limiter.acquire("student_001"),
        pytest.raises(ResourceLimitError),
        limiter.acquire("student_001"),
    ):
        pass


def test_global_concurrency_limit():
    limiter = ChatResourceLimiter()

    with (
        limiter.acquire("student_001"),
        limiter.acquire("student_002"),
        pytest.raises(ResourceLimitError),
        limiter.acquire("admin_001"),
    ):
        pass


def test_capacity_released_after_exception():
    limiter = ChatResourceLimiter()

    with (
        pytest.raises(RuntimeError),
        limiter.acquire("student_001"),
    ):
        raise RuntimeError("Synthetic failure.")

    with limiter.acquire("student_001"):
        pass


def test_rejected_concurrency_does_not_consume_quota():
    limiter = ChatResourceLimiter()

    with limiter.acquire("student_001"):
        for _ in range(3):
            with (
                pytest.raises(ResourceLimitError),
                limiter.acquire("student_001"),
            ):
                pass

    for _ in range(9):
        with limiter.acquire("student_001"):
            pass

    with (
        pytest.raises(ResourceLimitError),
        limiter.acquire("student_001"),
    ):
        pass


def test_concurrent_threads_cannot_bypass_user_limit():
    limiter = ChatResourceLimiter()

    entered = Event()
    release = Event()

    def hold_request():
        with limiter.acquire("student_001"):
            entered.set()
            assert release.wait(timeout=5)

    with ThreadPoolExecutor(max_workers=2) as executor:
        future = executor.submit(hold_request)

        try:
            assert entered.wait(timeout=5)

            with (
                pytest.raises(ResourceLimitError),
                limiter.acquire("student_001"),
            ):
                pass

        finally:
            release.set()
            future.result(timeout=5)

    with limiter.acquire("student_001"):
        pass


def test_retry_after_decreases_with_time():
    limiter = ChatResourceLimiter()

    with patch(
        "app.security.resource_limits.time.monotonic",
        return_value=100.0,
    ):
        for _ in range(10):
            with limiter.acquire("student_001"):
                pass

    with patch(
        "app.security.resource_limits.time.monotonic",
        return_value=130.0,
    ):
        with (
            pytest.raises(ResourceLimitError) as exc,
            limiter.acquire("student_001"),
        ):
            pass

        assert exc.value.retry_after == 30
