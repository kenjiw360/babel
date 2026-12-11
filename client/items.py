from vpython import (
	color,
	cylinder,
	standardAttributes,
	vector,
)


class Compass:
	base: standardAttributes
	needle: standardAttributes

	def __init__(self):
		self.base = cylinder(axis=vector(0, 1, 0), pos=vector(1,0.5,0), radius=2, color=color.blue)
