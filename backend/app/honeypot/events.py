"""
Server-Sent Events broadcaster for real-time dashboard updates.
All connected SSE clients receive a JSON payload when a new event fires.
"""
import asyncio
import json
from typing import List


class EventBroadcaster:
    def __init__(self):
        self._queues: List[asyncio.Queue] = []

    def subscribe(self) -> asyncio.Queue:
        q: asyncio.Queue = asyncio.Queue(maxsize=100)
        self._queues.append(q)
        return q

    def unsubscribe(self, q: asyncio.Queue):
        if q in self._queues:
            self._queues.remove(q)

    async def broadcast(self, payload: dict):
        message = json.dumps(payload)
        dead = []
        for q in self._queues:
            try:
                q.put_nowait(message)
            except asyncio.QueueFull:
                dead.append(q)
        for q in dead:
            self.unsubscribe(q)


event_broadcaster = EventBroadcaster()
