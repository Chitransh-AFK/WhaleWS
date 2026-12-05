from __future__ import annotations

import asyncio
import logging

from websockets.asyncio.server import serve
from websockets.exceptions import ConnectionClosed

from server.handlers import CommandHandlers
from server.health_check import HealthChecker
from shared.protocol import DEFAULT_HOST, DEFAULT_PORT, Message, ProtocolError

log = logging.getLogger("whalews.server")


class WhaleServer:
    def __init__(self, host: str = DEFAULT_HOST, port: int = DEFAULT_PORT) -> None:
        
        self.host = host
        self.port = port
        self.health = HealthChecker()
        self.handlers = CommandHandlers(self.health)

    async def start(self) -> None:
        """Print the banner, open the port, and serve until Ctrl+C."""

        print(self.health.startup_report(self.port))
        async with serve(self.handle_connection, self.host, self.port) as server:
            log.info("WhaleWS live, waiting for clients")
            await server.serve_forever()

    async def handle_connection(self, websocket) -> None:
        """Runs once per connected client, for as long as it stays connected."""

        peer = websocket.remote_address
        log.info("client connected: %s", peer)
        try:
            async for raw in websocket:
                reply = self._process(raw)
                await websocket.send(reply.encode())
        except ConnectionClosed:
            pass
        finally:
            log.info("client disconnected: %s", peer)

    def _process(self, raw: str | bytes) -> Message:
        """Raw text in, reply Message out. Never raises."""

        try:
            request = Message.decode(raw)
        except ProtocolError as exc:
            log.warning("rejected bad message: %s", exc)
            return Message.error(str(exc))
        log.info("<- %s [%s]", request.type.value, request.id)
        return self.dispatch(request)

    def dispatch(self, request: Message) -> Message:
        """Hand a valid request to its handler; turn crashes into error replies."""
        
        try:
            return self.handlers.handle(request)
        except Exception:
            log.exception("handler crashed on %s [%s]", request.type.value, request.id)
            return Message.error("Internal server error", request.id)


def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s  %(levelname)-7s %(message)s",
        datefmt="%H:%M:%S",
    )
    try:
        asyncio.run(WhaleServer().start())
    except KeyboardInterrupt:
        print("\nServer stopped")


if __name__ == "__main__":
    main()