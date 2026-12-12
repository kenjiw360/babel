from vpython import (
	box,
	color,
	compound,
	cos,
	label,
	sin,
	sphere,
	standardAttributes,
	vector,
)

from client.items import BookItem, Compass
from client.map import LevelModel
from client.state import EYE_HEIGHT
from client.types import Pair


class PlayerModel:
	owner: int = -1
	tag: label
	compass: Compass
	book: BookItem
	body: compound
	attachments: list[tuple[standardAttributes, vector, bool]]

	def __init__(self, level: LevelModel, username: str, rgb: vector, room: Pair[int], x: float, z: float, yaw: float):
		base = box(pos=vector(0, 0.65, 0), size=vector(0.5, 1.3, 0.5), color=color.white)
		eye1 = sphere(pos=vector(0.25, 1.1, 0.1), color=color.black, radius=0.075)
		eye2 = sphere(pos=vector(0.25, 1.1, -0.1), color=color.black, radius=0.075)
		self.tag = label(text="JorgeLuisBorges")
		self.compass = Compass()
		self.book = BookItem()
		self.body = compound([base, eye1, eye2], origin=vector(0, 0, 0))
		self.attachments = [
			(self.tag, vector(0, 1.5, 0), False),
			(self.book.model, vector(0.6, EYE_HEIGHT - 0.4, 0.4), True),
			(self.compass.base, vector(0.6, EYE_HEIGHT - 0.4, -0.4), True),
		]
		self._attachment_yaw = 0.0
		self.set_info(username, rgb)
		self.set_pos(level, room, x, z, yaw)

	def set_info(self, username: str, color: vector):
		self.tag.text = self.username = username
		self.body.color = color

	def set_pos(self, level: LevelModel, room: Pair[int], x: float, z: float, yaw: float, *, pitch: float = 0):
		if cell := level.get_cell(room): self.body.pos = vector(x, 0, z) + cell.pos
		else: self.body.pos = vector(0, -10, 0)
		self.body.axis = vector(cos(yaw), 0, sin(yaw))
		self.update_attachments(yaw, pitch)

	def update_attachments(self, yaw: float, pitch: float):
		up = vector(0, 1, 0)
		eye_offset = up * EYE_HEIGHT
		local_right = vector(0, 0, 1)
		for attachment, offset, _ in self.attachments:
			if attachment is self.tag:
				attachment.pos = self.body.pos + offset
				continue
			offset_from_eye = (offset - eye_offset).rotate(angle=pitch, axis=local_right)
			attachment.pos = self.body.pos + eye_offset + offset_from_eye.rotate(angle=-yaw, axis=up)
			attachment.rotate(angle=self._attachment_yaw - yaw, axis=up)
		self.compass.update_needle()
		self._attachment_yaw = yaw

	def available(self):
		return self.owner == -1

	def set_owner(self, owner: int):
		self.owner = owner

	def free(self):
		self.owner = -1
		self._set_visibility(False)

	def _set_body_visibility(self, visibility):
		self.body.visible = visibility
		for attachment, _, personal_show in self.attachments:
			if not personal_show: attachment.visible = False

	def _set_visibility(self, visibility):
		self.body.visible = visibility
		for attachment, _, _ in self.attachments:
			attachment.visible = visibility
		self.compass.needle.visible = visibility

models: list[PlayerModel] = []

class Player:
	id: int
	username: str
	color: vector
	room: Pair[int]
	pos: Pair[float]
	rot: float
	pitch: float
	model: PlayerModel

	def __init__(self, level: LevelModel, model: PlayerModel, pid: int, username: str, r: float, g: float, b: float, r1: int, r2: int, x: float, z: float, yaw: float):
		self.id = pid
		self.model = model
		self.set_info(username, r, g, b)
		self.set_pos(level, r1, r2, x, z, yaw)

	def set_pos(self, level: LevelModel, r1: int, r2: int, x: float, z: float, yaw: float, *, pitch: float = 0):
		self.room = Pair(r1, r2)
		self.pos = Pair(x, z)
		self.rot = yaw
		self.pitch = pitch
		self.update_model(level)

	def update_model(self, level: LevelModel):
		self.model.set_pos(level, self.room, self.pos.a, self.pos.b, self.rot, pitch=self.pitch)

	def set_info(self, username: str, r: float, g: float, b: float):
		self.username = username
		self.color = vector(r, g, b)
		self.model.set_info(username, self.color)

class Room:
	players: dict[int, Player]
	models: list[PlayerModel]

	def __init__(self):
		self.players = {}
		self.models = []

	def add_player(self, level: LevelModel, pid: int, username: str, r: float, g: float, b: float, r1: int, r2: int, x: float, z: float, yaw: float, has_book: bool = False):
		try: model = next(filter(lambda m: m.available(), models))
		except BaseException:
			model = PlayerModel(level, username, vector(r, g, b), Pair(r1, r2), x, z, yaw)
			self.models.append(model)
		model.set_owner(pid)
		model.attachments[1][0].visible = has_book

		self.players[pid] = Player(level, model, pid, username, r, g, b, r1, r2, x, z, yaw)

	def remove_player(self, pid: int):
		self.players[pid].model.free()
		self.players.pop(pid)
