# ──────────────────────────────────────────────────────────────────────────────
# file: services/rate_limiter.py
# ──────────────────────────────────────────────────────────────────────────────
"""
Device & session rate limiting for anzum.ai to prevent spam, API exhaustion,
and denial of service attacks, paired with witty/funky fallback responses.
"""
from __future__ import annotations

import random
import time
import threading
from typing import Dict, List, Optional, Tuple

from config.settings import (
    MIN_REQUEST_INTERVAL_SECONDS,
    MAX_REQUESTS_PER_MINUTE,
    MAX_SESSION_REQUESTS,
)

# Light, witty, unbreakable fallback responses (zero raw technical error leaks)
FUNKY_SPEED_RESPONSES: List[str] = [
    "Whoa, speed-typer! Give me 2 seconds to finish my sip of coffee before the next question.",
    "Fast hands! Let my neurons catch up for 2 seconds and hit send again.",
    "Almost too fast for fiber optics — give it a tiny 2-second breather and ask away.",
]

FUNKY_RPM_RESPONSES: List[str] = [
    "Six sharp questions in a minute — I like the energy! Give me ~30 seconds to cool down, then round two is on.",
    "My Hamburg espresso machine needs a 30-second refill after that rapid-fire round. Back in a moment!",
]

FUNKY_SESSION_CAP_RESPONSES: List[str] = [
    "What a deep dive! My chat battery is taking a breather for this session — feel free to browse the **FAQ** tab, try **FitCheck**, or message Tanvir directly on [LinkedIn](https://www.linkedin.com/in/aanzum/).",
]

FUNKY_GLITCH_RESPONSES: List[str] = [
    "My brain briefly wandered off for a Hamburg coffee break. Try asking that once more — I'm back!",
    "Tiny signal hiccup on my end — nothing broken, just a quick blink. Ask me that again!",
    "Looks like a stray cloud passed over the server. Give that question one more tap and I've got you.",
]

def get_funky_glitch_response() -> str:
    """Return a random funky response for unexpected glitches or quota pauses."""
    return random.choice(FUNKY_GLITCH_RESPONSES)


class RateLimiter:
    """
    Thread-safe rate limiter tracking per-device and per-session activity.
    Enforces:
      1. Minimum debounce interval between consecutive queries (e.g. 2.0s)
      2. Sliding window requests per minute (e.g. 6 RPM)
      3. Maximum total queries per session (e.g. 35 queries)
    """

    def __init__(
        self,
        min_interval_seconds: float = MIN_REQUEST_INTERVAL_SECONDS,
        max_requests_per_minute: int = MAX_REQUESTS_PER_MINUTE,
        max_session_requests: int = MAX_SESSION_REQUESTS,
    ):
        self.min_interval = min_interval_seconds
        self.max_rpm = max_requests_per_minute
        self.max_session = max_session_requests

        self._lock = threading.Lock()
        # client_id -> list of float timestamps
        self._request_history: Dict[str, List[float]] = {}
        # client_id -> total query count
        self._session_totals: Dict[str, int] = {}

    def check_rate_limit(self, client_id: str) -> Tuple[bool, Optional[str]]:
        """
        Check if request is allowed.
        Returns:
            (True, None) if allowed.
            (False, funky_message) if rate limited.
        """
        now = time.time()

        with self._lock:
            # 1. Check total session cap
            total = self._session_totals.get(client_id, 0)
            if total >= self.max_session:
                return False, random.choice(FUNKY_SESSION_CAP_RESPONSES)

            timestamps = self._request_history.get(client_id, [])

            # Prune timestamps older than 60 seconds
            recent = [t for t in timestamps if now - t < 60.0]

            # 2. Check debounce / minimum interval
            if recent:
                last_time = recent[-1]
                time_diff = now - last_time
                if time_diff < self.min_interval:
                    return False, random.choice(FUNKY_SPEED_RESPONSES)

            # 3. Check sliding-window RPM
            if len(recent) >= self.max_rpm:
                return False, random.choice(FUNKY_RPM_RESPONSES)

            # Request is allowed -> record it
            recent.append(now)
            self._request_history[client_id] = recent
            self._session_totals[client_id] = total + 1

            # Housekeeping: clean stale clients older than 15 minutes
            if len(self._request_history) > 500:
                self._cleanup(now)

            return True, None

    def _cleanup(self, now: float) -> None:
        """Purge records with no activity in 15 minutes."""
        stale_cutoff = now - 900.0
        stale_keys = [
            k for k, ts in self._request_history.items()
            if not ts or ts[-1] < stale_cutoff
        ]
        for k in stale_keys:
            self._request_history.pop(k, None)
            self._session_totals.pop(k, None)

    def reset_client(self, client_id: str) -> None:
        """Reset limits for a client (e.g. on clear conversation)."""
        with self._lock:
            self._request_history.pop(client_id, None)
            self._session_totals.pop(client_id, None)


# Singleton instance
_GLOBAL_RATE_LIMITER: Optional[RateLimiter] = None

def get_rate_limiter() -> RateLimiter:
    global _GLOBAL_RATE_LIMITER
    if _GLOBAL_RATE_LIMITER is None:
        _GLOBAL_RATE_LIMITER = RateLimiter()
    return _GLOBAL_RATE_LIMITER
