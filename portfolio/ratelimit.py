"""Tiny sliding-window limiter. State is per process, so on Vercel each warm
instance keeps its own count; a Vercel Firewall rate-limit rule is the
stronger option if the demo ever gets abused."""
import time
from collections import defaultdict, deque


class RateLimiter:
    def __init__(self, limit, window):
        self.limit = limit
        self.window = window
        self.hits = defaultdict(deque)

    def allow(self, key, now=None):
        now = time.monotonic() if now is None else now
        q = self.hits[key]
        while q and now - q[0] > self.window:
            q.popleft()
        if len(q) >= self.limit:
            return False
        q.append(now)
        if len(self.hits) > 5000:  # don't grow forever
            self.hits = defaultdict(deque, {k: v for k, v in self.hits.items() if v})
        return True
