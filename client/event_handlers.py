from collections.abc import Callable
from itertools import batched
from typing import Any

import client
import client.ui
from client.game_state import level, room, room_lock, state
from protocol.server import ServerEvents


def room_info(cid: int, *args):
	state.set_id(cid)
	if client.ui.ui: client.ui.ui.username_input.text = f"Client {cid}"
	with room_lock:
		for pid, r1, r2, x, z, yaw, username, r, g, b in batched(args, 10):
			room.add_player(level, pid, username.rstrip(b"\x00").decode("ASCII"), r, g, b, r1, r2, x, z, yaw)
			if pid == cid: room.players[pid].model._set_body_visibility(False)

def player_join(pid: int, r1: int, r2: int, x: float, z: float, yaw: float, username: bytes, r: float, g: float, b: float):
	with room_lock:
		room.add_player(level, pid, username.rstrip(b"\x00").decode("ASCII"), r, g, b, r1, r2, x, z, yaw)

def player_leave(pid: int):
	with room_lock:
		room.remove_player(pid)

def player_info(pid: int, username: bytes, r: float, g: float, b: float):
	with room_lock:
		room.players[pid].set_info(username.rstrip(b"\x00").decode("ASCII"), r, g, b)

def player_position(pid: int, r1: int, r2: int, x: float, z: float, yaw: float):
	with room_lock:
		room.players[pid].set_pos(level, r1, r2, x, z, yaw)

def book_content(x: int, y: int, z: int, content: bytes):
	state.book.id = (x, y, z)
	state.book.content = content.decode("utf-8")

event_handlers: dict[ServerEvents, Callable[..., Any]] = {
	ServerEvents.ROOM_INFO: room_info,
	ServerEvents.PLAYER_JOIN: player_join,
	ServerEvents.PLAYER_LEAVE: player_leave,
	ServerEvents.PLAYER_INFO: player_info,
	ServerEvents.PLAYER_POSITION: player_position,
	ServerEvents.BOOK_CONTENT: book_content
}
