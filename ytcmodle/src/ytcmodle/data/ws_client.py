"""Async WebSocket skeleton for ticker / trades (exchange-specific parsing)."""

from __future__ import annotations

import asyncio
import json
from collections.abc import Callable, Coroutine
from typing import Any

import websockets


async def subscribe_raw(
    url: str,
    subscribe_message: dict[str, Any] | str,
    on_message: Callable[[Any], Coroutine[Any, Any, None] | None],
    max_messages: int | None = 100,
) -> None:
    """
    Connect, send subscription payload, dispatch parsed JSON messages.

    Parameters
    ----------
    url : str
        wss://... from exchange docs
    subscribe_message : dict or str
        Often JSON dict; some APIs want plain text
    on_message : async or sync callback
        Receives parsed object (dict/list) when JSON; else str
    max_messages : int | None
        Stop after N messages (None = run until disconnect)
    """
    async with websockets.connect(url) as ws:
        if isinstance(subscribe_message, dict):
            await ws.send(json.dumps(subscribe_message))
        else:
            await ws.send(subscribe_message)
        n = 0
        async for raw in ws:
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                data = raw
            res = on_message(data)
            if asyncio.iscoroutine(res):
                await res
            n += 1
            if max_messages is not None and n >= max_messages:
                break


def run_subscribe(
    url: str,
    subscribe_message: dict[str, Any] | str,
    on_message: Callable[[Any], Coroutine[Any, Any, None] | None],
    max_messages: int | None = 100,
) -> None:
    """Sync wrapper for asyncio.run."""
    asyncio.run(subscribe_raw(url, subscribe_message, on_message, max_messages))
