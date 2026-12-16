import math
import time
from collections import deque
from contextlib import contextmanager
from threading import Lock

from app.config import get_settings


class ResourceLimitError(RuntimeError):

    def __init__(
        self,
        message: str,
        retry_after: int = 1,
    ):
        super().__init__(message)

        self.retry_after = max(1, retry_after)


class ChatResourceLimiter:

    def __init__(self):

        self._lock = Lock()

        self._requests: dict[str, deque[float]] = {}

        self._active: dict[str, int] = {}

        self._global_active = 0

    def _cleanup(
        self,
        now: float,
        window: int,
    ) -> None:

        for user_id in list(self._requests):

            timestamps = self._requests[user_id]

            while (
                timestamps
                and timestamps[0] <= now - window
            ):
                timestamps.popleft()

            if not timestamps:
                del self._requests[user_id]

    @contextmanager
    def acquire(self, user_id: str):

        settings = get_settings()

        with self._lock:

            now = time.monotonic()

            window = settings.chat_rate_window_seconds

            self._cleanup(now, window)

            timestamps = self._requests.get(user_id)

            if (
                timestamps is not None
                and len(timestamps)
                >= settings.chat_rate_limit
            ):

                retry_after = math.ceil(
                    timestamps[0] + window - now
                )

                raise ResourceLimitError(
                    "AI request rate limit exceeded.",
                    retry_after=retry_after,
                )

            if (
                self._active.get(user_id, 0)
                >= settings.chat_user_concurrency
            ):

                raise ResourceLimitError(
                    "An AI request is already in progress."
                )

            if (
                self._global_active
                >= settings.chat_global_concurrency
            ):

                raise ResourceLimitError(
                    "The AI assistant is currently busy."
                )

            self._requests.setdefault(
                user_id,
                deque(),
            ).append(now)

            self._active[user_id] = (
                self._active.get(user_id, 0) + 1
            )

            self._global_active += 1

        try:

            yield

        finally:

            with self._lock:

                remaining = self._active[user_id] - 1

                if remaining == 0:
                    del self._active[user_id]
                else:
                    self._active[user_id] = remaining

                self._global_active -= 1
