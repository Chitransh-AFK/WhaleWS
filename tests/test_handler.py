from server.handlers import CommandHandlers
from server.health_check import HealthChecker
from shared.protocol import Message, MsgType


def make_handlers() -> CommandHandlers:
    return CommandHandlers(HealthChecker())


def test_ping_replies_pong_with_the_same_id():
    request = Message(MsgType.PING)
    response = make_handlers().handle(request)
    assert response.id == request.id
    assert response.ok is True
    assert response.payload == {"pong": True}


def test_status_contains_the_machine_stats():
    response = make_handlers().handle(Message(MsgType.STATUS))
    assert {"host", "os", "cpu", "ram", "disk", "docker", "uptime"} <= set(response.payload)
    assert 0 <= response.payload["ram"]["percent"] <= 100


def test_a_command_without_a_handler_returns_an_error():
    request = Message(MsgType.RUN)
    response = make_handlers().handle(request)
    assert response.type is MsgType.ERROR
    assert response.ok is False
    assert response.id == request.id


def test_reply_types_sent_as_requests_are_refused():
    response = make_handlers().handle(Message(MsgType.RESPONSE))
    assert response.ok is False