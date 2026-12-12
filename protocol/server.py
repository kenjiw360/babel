from collections.abc import Callable
from enum import IntEnum


class ServerEvents(IntEnum):
	ROOM_INFO = 0
	PLAYER_JOIN = 1
	PLAYER_LEAVE = 2
	PLAYER_INFO = 3
	PLAYER_POSITION = 4
	BOOK_CONTENT = 5

server_event_headers: dict[ServerEvents, Callable[..., str]] = {
	ServerEvents.ROOM_INFO: lambda *args: f"!I{"I2i3d15s3d" * (len(args) // 10)}",
	ServerEvents.PLAYER_JOIN: lambda *_: "!I2i3d15s3d",
	ServerEvents.PLAYER_LEAVE: lambda *_: "!I",
	ServerEvents.PLAYER_INFO: lambda *_: "!I15s3d",
	ServerEvents.PLAYER_POSITION: lambda *_: "!I2i3d",
	ServerEvents.BOOK_CONTENT: lambda x, y, z, content: f"!3I{len(content)}s"
}
