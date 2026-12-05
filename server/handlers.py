
"""One method per server command, plus the routing table that maps a MsgType to
the method that handles it. To add a command, write a method and add one line
to _routes.
"""
from __future__ import annotations

from typing import Callable

from server.health_check import HealthChecker
from shared.protocol import Message, MsgType

Handler = Callable[[Message], Message]


class CommandHandlers:
    def __init__(self, health: HealthChecker) -> None:
        self.health = health
        self._routes: dict[MsgType, Handler] = {
            MsgType.PING: self.ping,
            MsgType.STATUS: self.status,
        }

    def handle(self, request: Message) -> Message:
        """Look up the handler for this request's type and run it."""
        handler = self._routes.get(request.type)
        if handler is None:
            return Message.error(f"Command not available: {request.type.value}", request.id)
        return handler(request)

    def ping(self, request: Message) -> Message:
        return request.reply({"pong": True})

    def status(self, request: Message) -> Message:
        return request.reply(self.health.snapshot())