from __future__ import annotations

from vpython import (
	arrow,
	box,
	color,
	compound,
	cylinder,
	standardAttributes,
	text,
	vector,
)

from client.map import BOOKS_PER_SHELF, DY, HRULES


class Compass:
	base: compound
	needle: arrow
	_face_offset = vector(0, 0.075, 0)

	def __init__(self):
		dial = cylinder(axis=self._face_offset, radius=0.15, color=color.blue)
		knob = cylinder(axis=self._face_offset + vector(0,0.03,0), radius=0.015, color=color.yellow)
		forward = vector(1, 0, 0)
		right = vector(0, 0, 1)
		letter_height = 0.03
		letters = [
			text(
				text=letter,
				pos=self._face_offset + 0.115 * direction - (letter_height / 2) * forward,
				axis=right,
				up=forward,
				align="center",
				height=letter_height,
				depth=0.004,
				color=color.white,
			)
			for letter, direction in (("N", forward), ("E", right), ("S", -forward), ("W", -right))
		]
		self.base = compound([dial, knob, *letters], origin=vector(0, 0, 0), pickable=False)
		self.needle = arrow(
			axis=0.24 * vector(1, 0, 0),
			color=color.red,
			shaftwidth=0.01,
			headwidth=0.02,
			headlength=0.03,
			pickable=False,
		)
		self.update_needle()

	def update_needle(self):
		face_center = self.base.pos + self._face_offset
		self.needle.pos = face_center + vector(0, 0.02, 0) - self.needle.axis / 2

class BookItem:
	model: standardAttributes

	def __init__(self: BookItem):
		self.model = box(width=2 * abs(HRULES[0][0] - HRULES[0][1]) / BOOKS_PER_SHELF, height=DY * 3/4, length = 0.3, book_attachment = True, color=color.red)
		self.model.visible = False
