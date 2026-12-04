from collections import deque
from math import ceil
from threading import Lock
from time import monotonic

from fastapi import HTTPException

from app.core.config import settings


class QueryGuard:
    def __init__(
        self,
        max_requests: int = 30,
        window_seconds: int = 3600,
        max_concurrent: int = 2,
    ):

        if (
            min(
                max_requests,
                window_seconds,
                max_concurrent,
            )
            < 1
        ):
            raise ValueError("Invalid query guard configuration.")

        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.max_concurrent = max_concurrent

        self._requests = deque()
        self._active = 0
        self._lock = Lock()

    def acquire(self) -> None:

        with self._lock:
            now = monotonic()

            while self._requests and now - self._requests[0] >= self.window_seconds:
                self._requests.popleft()

            if len(self._requests) >= self.max_requests:
                retry_after = max(
                    1,
                    ceil(self.window_seconds - (now - self._requests[0])),
                )

                raise HTTPException(
                    status_code=429,
                    detail=("Demo query limit reached. Please try again later."),
                    headers={
                        "Retry-After": str(retry_after),
                    },
                )

            if self._active >= self.max_concurrent:
                raise HTTPException(
                    status_code=503,
                    detail=(
                        "The AI service is currently busy. Please try again shortly."
                    ),
                    headers={
                        "Retry-After": "5",
                    },
                )

            self._requests.append(now)
            self._active += 1

    def release(self) -> None:

        with self._lock:
            if self._active <= 0:
                raise RuntimeError("No active query slot to release.")

            self._active -= 1

    def status(self) -> dict:

        with self._lock:
            now = monotonic()

            recent_requests = sum(
                now - timestamp < self.window_seconds for timestamp in self._requests
            )

            return {
                "active_queries": self._active,
                "max_concurrent": self.max_concurrent,
                "recent_requests": recent_requests,
                "max_requests": self.max_requests,
                "window_seconds": self.window_seconds,
            }


query_guard = QueryGuard(
    max_requests=30,
    window_seconds=3600,
    max_concurrent=2,
)


async def protect_query():

    if not settings.query_guard_enabled:
        yield
        return

    query_guard.acquire()

    try:
        yield
    finally:
        query_guard.release()
