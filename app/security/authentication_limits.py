import math
import time
from collections import deque
from collections.abc import Callable
from threading import Lock
from typing import TypeVar

from app.config import get_settings
from app.security.resource_limits import ResourceLimitError

T = TypeVar("T")


class AuthenticationLimiter:

    def __init__(self):

        self._lock = Lock()

        self._failures: dict[str, deque[float]] = {}

        self._ip_attempts: dict[str, deque[float]] = {}

        self._active: dict[str, int] = {}

    @staticmethod
    def _cleanup(
        records: dict[str, deque[float]],
        now: float,
        window: int,
    ) -> None:

        for key in list(records):

            timestamps = records[key]

            while (
                timestamps
                and timestamps[0] <= now - window
            ):
                timestamps.popleft()

            if not timestamps:
                del records[key]

    def authenticate(
        self,
        username: str,
        source_ip: str,
        verifier: Callable[[], T | None],
    ) -> T | None:

        settings = get_settings()

        username_key = username.strip().lower()

        ip_key = source_ip or "unknown"

        with self._lock:

            now = time.monotonic()

            self._cleanup(
                self._failures,
                now,
                settings.login_failure_window_seconds,
            )

            self._cleanup(
                self._ip_attempts,
                now,
                settings.login_ip_window_seconds,
            )

            ip_attempts = self._ip_attempts.get(ip_key)

            if (
                ip_attempts is not None
                and len(ip_attempts)
                >= settings.login_ip_rate_limit
            ):

                retry_after = math.ceil(
                    ip_attempts[0]
                    + settings.login_ip_window_seconds
                    - now
                )

                raise ResourceLimitError(
                    "Too many authentication attempts. Try again later.",
                    retry_after=retry_after,
                )

            self._ip_attempts.setdefault(
                ip_key,
                deque(),
            ).append(now)

            failures = self._failures.get(username_key)

            failure_count = len(failures) if failures else 0

            active_count = self._active.get(
                username_key,
                0,
            )

            if failure_count >= settings.login_failure_limit:

                retry_after = math.ceil(
                    failures[0]
                    + settings.login_failure_window_seconds
                    - now
                )

                raise ResourceLimitError(
                    "Too many authentication attempts. Try again later.",
                    retry_after=retry_after,
                )

            if (
                failure_count + active_count
                >= settings.login_failure_limit
            ):

                raise ResourceLimitError(
                    "Too many authentication attempts. Try again later.",
                    retry_after=1,
                )

            self._active[username_key] = active_count + 1

        completed = False

        result = None

        try:

            result = verifier()

            completed = True

            return result

        finally:

            with self._lock:

                remaining = self._active[username_key] - 1

                if remaining == 0:
                    del self._active[username_key]
                else:
                    self._active[username_key] = remaining

                if completed:

                    if result is None:

                        self._failures.setdefault(
                            username_key,
                            deque(),
                        ).append(time.monotonic())

                    else:

                        self._failures.pop(
                            username_key,
                            None,
                        )
