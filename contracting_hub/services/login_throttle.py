"""Limits on failed sign-ins, kept in the memory of the backend process."""

from __future__ import annotations

import math
from collections import OrderedDict
from datetime import datetime, timedelta
from threading import Lock

ATTEMPT_WINDOW = timedelta(minutes=15)
MAX_ACCOUNT_FAILURES = 10
MAX_CONNECTION_FAILURES = 20
MAX_TRACKED_KEYS = 10_000

type ThrottleKey = tuple[str, int | str]


class LoginThrottle:
    """Count recent attempts per key; the caller forgives the successful ones."""

    def __init__(self) -> None:
        self._attempts: OrderedDict[ThrottleKey, list[datetime]] = OrderedDict()
        self._lock = Lock()

    def reserve(self, key: ThrottleKey, *, limit: int, now: datetime) -> int | None:
        """Record an attempt, or return the minutes to wait when the limit is reached.

        Recording before the password check keeps parallel guesses within the limit.
        """
        with self._lock:
            recent = [at for at in self._attempts.pop(key, []) if now - at < ATTEMPT_WINDOW]
            refused = len(recent) >= limit
            if not refused:
                recent.append(now)
            self._attempts[key] = recent
            if len(self._attempts) > MAX_TRACKED_KEYS:
                self._attempts.popitem(last=False)
            if not refused:
                return None
            return math.ceil((ATTEMPT_WINDOW - (now - recent[0])) / timedelta(minutes=1))

    def forgive(self, key: ThrottleKey, *, now: datetime) -> None:
        """Take back the attempt recorded at ``now``."""
        with self._lock:
            attempts = self._attempts.get(key, [])
            if now in attempts:
                attempts.remove(now)

    def clear(self, key: ThrottleKey) -> None:
        """Forget every attempt of a key."""
        with self._lock:
            self._attempts.pop(key, None)


LOGIN_THROTTLE = LoginThrottle()
