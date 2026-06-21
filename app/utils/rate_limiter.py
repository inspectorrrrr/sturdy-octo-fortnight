import time
import json
import os
from pathlib import Path
from typing import Dict
from ..config import settings


class RateLimiter:
    def __init__(self):
        self.storage_path = Path("data/storage/rate_limit.json")
        self.storage_path.parent.mkdir(parents=True, exist_ok=True)
        self._load()

    def _load(self):
        if self.storage_path.exists():
            with open(self.storage_path, "r") as f:
                self.data = json.load(f)
        else:
            self.data = {}

    def _save(self):
        with open(self.storage_path, "w") as f:
            json.dump(self.data, f, indent=2)

    def is_allowed(self, client_ip: str) -> bool:
        now = time.time()
        window = settings.RATE_LIMIT_WINDOW_SECONDS

        if client_ip not in self.data:
            self.data[client_ip] = []

        self.data[client_ip] = [
            t for t in self.data[client_ip] if now - t < window
        ]

        if len(self.data[client_ip]) >= settings.RATE_LIMIT_REQUESTS:
            self._save()
            return False

        self.data[client_ip].append(now)
        self._save()
        return True

    def get_remaining(self, client_ip: str) -> int:
        now = time.time()
        window = settings.RATE_LIMIT_WINDOW_SECONDS

        if client_ip not in self.data:
            return settings.RATE_LIMIT_REQUESTS

        recent = [t for t in self.data[client_ip] if now - t < window]
        return max(0, settings.RATE_LIMIT_REQUESTS - len(recent))


rate_limiter = RateLimiter()
