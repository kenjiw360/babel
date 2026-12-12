from vpython import cos, sin, vector

from client.types import Book, Pair

EYE_HEIGHT = 1

class State:
	id: int = -1
	room_id: Pair[int]
	relative_pos: Pair[float]
	rot: Pair[float]
	book: Book
	empty_locations: list[tuple[int,int,int]]

	def __init__(self):
		self.room_id = Pair(0, 0)
		self.relative_pos = Pair(0, 0)
		self.rot = Pair(0, 0)
		self.book = Book()
		self.empty_locations = []

	def set_id(self, id: int):
		self.id = id

	def global_pos(self) -> tuple[float, float]:
		return (0, 0)

	def move(self, offset: vector):
		self.relative_pos += Pair[float](offset.x, offset.z)

	@property
	def vec_pos(self):
		return vector(self.relative_pos.a, 0, self.relative_pos.b)

	@property
	def cam_pos(self):
		return vector(self.relative_pos.a, EYE_HEIGHT, self.relative_pos.b)

	@property
	def cam_rot(self):
		return vector(cos(self.rot.a) * cos(self.rot.b), sin(self.rot.b), sin(self.rot.a) * cos(self.rot.b))

	@property
	def tcp_pos(self):
		return self.room_id.tuple + self.relative_pos.tuple + (self.rot.a,)
