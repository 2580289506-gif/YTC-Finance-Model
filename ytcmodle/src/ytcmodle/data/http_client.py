"""HTTP POST helper for exchange REST (public endpoints)."""

from __future__ import annotations

from typing import Any

import requests


def post_json(url: str, payload: dict[str, Any], timeout: float = 30.0) -> Any:
    """POST JSON and parse JSON response."""
    r = requests.post(url, json=payload, timeout=timeout)
    r.raise_for_status()
    return r.json()


def get_json(url: str, params: dict[str, Any] | None = None, timeout: float = 30.0) -> Any:
    """GET and parse JSON (many public APIs use GET)."""
    r = requests.get(url, params=params, timeout=timeout)
    r.raise_for_status()
    return r.json()
