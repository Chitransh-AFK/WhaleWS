import asyncio

from websockets.asyncio.client import connect
from websockets.asyncio.server import serve

from server.server import WhaleServer
from shared.protocol import Message, MsgType


def run_with_live_server(client_coro):
    """Start the real handle_connection on a free port, run the client code, shut down."""

    async def runner():
        whale = WhaleServer()
        async with serve(whale.handle_connection, "127.0.0.1", 0) as server:
            port = server.sockets[0].getsockname()[1]
            async with connect(f"ws://127.0.0.1:{port}") as ws:
                return await client_coro(ws)

    return asyncio.run(runner())


async def ask(ws, message: Message) -> Message:
    await ws.send(message.encode())
    return Message.decode(await ws.recv())


def test_ping_over_a_real_websocket():
    async def scenario(ws):
        request = Message(MsgType.PING)
        return request, await ask(ws, request)

    request, response = run_with_live_server(scenario)
    assert response.id == request.id
    assert response.payload == {"pong": True}


def test_garbage_gets_an_error_and_the_connection_survives():
    async def scenario(ws):
        await ws.send("this is not json")
        error = Message.decode(await ws.recv())
        after = await ask(ws, Message(MsgType.PING))
        return error, after

    error, after = run_with_live_server(scenario)
    assert error.type is MsgType.ERROR
    assert after.payload == {"pong": True}


def test_a_crashing_handler_becomes_an_error_reply():
    def boom(_request):
        raise RuntimeError("kaboom")

    whale = WhaleServer()
    whale.handlers.handle = boom
    reply = whale.dispatch(Message(MsgType.STATUS))
    assert reply.ok is False
    assert reply.payload == {"message": "Internal server error"}