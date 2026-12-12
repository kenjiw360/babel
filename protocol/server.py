from collections.abc import Callable
from enum import IntEnum


class ServerEvents(IntEnum):
	ROOM_INFO = 0
	PLAYER_JOIN = 1
	PLAYER_LEAVE = 2
	PLAYER_INFO = 3
	PLAYER_INVENTORY = 4
	PLAYER_POSITION = 5
	BOOK_CONTENT = 6
	EMPTY_LOCATIONS_UPDATED = 7

server_event_headers: dict[ServerEvents, Callable[..., str]] = {
	ServerEvents.ROOM_INFO: lambda *args: f"!I{"I2i3d15s3d?" * (len(args) // 11)}",
	ServerEvents.PLAYER_JOIN: lambda *_: "!I2i3d15s3d?",
	ServerEvents.PLAYER_LEAVE: lambda *_: "!I",
	ServerEvents.PLAYER_INFO: lambda *_: "!I15s3d",
	ServerEvents.PLAYER_INVENTORY: lambda *_: "!I?",
	ServerEvents.PLAYER_POSITION: lambda *_: "!I2i3d",
	ServerEvents.BOOK_CONTENT: lambda x, y, z, content: f"!2iI{len(content)}s",
	ServerEvents.EMPTY_LOCATIONS_UPDATED: lambda *args: f"!I{ "2iI" * (len(args) // 3) }"
}
