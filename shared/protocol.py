
"""The "language" that the WhaleWS client and server speak.
Both sides import this file, so the message format lives in exactly one place.

Tests live in tests/test_protocol.py  (run: python -m pytest -v)
"""
from __future__ import annotations

import json
import uuid
from dataclasses import dataclass,field

from enum import Enum


#Constant
DEFAULT_HOST = "0.0.0.0"
DEFAULT_PORT= 8765
PROTOCOL_VERSION = 1


class MsgType(str,Enum):
    """Each kind of message that can travel between client and server"""

    #commands
    PING ="ping"
    STATUS ="status"
    LIST="list"
    RUN="run"
    STOP= "stop"

    #replies
    RESPONSE= "response"
    ERROR="error"

class ProtocolError(Exception):
    """Class inheriting the exception classs and also 
        ths class raises error is incomming data is not valid"""

def _new_id()->str:
    return uuid.uuid4().hex[:8]

@dataclass
class Message:
    type:MsgType
    payload: dict = field(default_factory=dict)
    id: str = field(default_factory=_new_id)
    ok:bool = True
    version:int=PROTOCOL_VERSION

    def encode(self)->str:
        """Creating a json mssg object"""

        return json.dumps(
            {
                "v":self.version,
                "id":self.id,
                "type":self.type.value,
                "ok":self.ok,
                "payload":self.payload
            }
        )
    @classmethod
    def decode(cls,raw:str|bytes)->"Message":
        """JSON string from the wire"""

        try:
            data = json.loads(raw)
        except (json.JSONDecodeError,UnicodeDecodeError,TypeError) as exc:
            raise ProtocolError(f"Not valid JSON: {exc}") from exc

        if not isinstance(data,dict):
            raise ProtocolError("Message must be a JSON object")

        for key in ("id", "type"):
            if key not in data:
                raise ProtocolError(f"Missing field: {key}")
        try:
            msg_type = MsgType(data["type"])
        except (ValueError, TypeError):
            raise ProtocolError(f"Unknown message type: {data['type']!r}") from None

        payload = data.get("payload", {})
        if not isinstance(payload, dict):
            raise ProtocolError("payload must be a JSON object")

        version = data.get("v", PROTOCOL_VERSION)
        if not isinstance(version, int):
            raise ProtocolError("v must be an integer")
        return cls(
            type=msg_type,
            payload=payload,
            id=str(data["id"]),
            ok=bool(data.get("ok", True)),
            version=version,
        )

    def reply(self, payload: dict | None = None) -> "Message":
        """Build a successful RESPONSE to this request (same id, so the client can match them)."""
        return Message(MsgType.RESPONSE, payload or {}, id=self.id)

    @classmethod
    def error(cls, text: str, request_id: str | None = None) -> "Message":
        """Build an ERROR message. Pass the request's id if you have one."""
        return cls(
            MsgType.ERROR,
            {"message": text},
            id=request_id or _new_id(),
            ok=False,
        )

    def reply(self, payload: dict | None = None) -> "Message":
        """Build a successful RESPONSE to this request (same id, so the client can match them)."""
        return Message(MsgType.RESPONSE, payload or {}, id=self.id)

    @classmethod
    def error(cls, text: str, request_id: str | None = None) -> "Message":
        """Build an ERROR message. Pass the request's id if you have one."""
        return cls(
            MsgType.ERROR,
            {"message": text},
            id=request_id or _new_id(),
            ok=False,
        )