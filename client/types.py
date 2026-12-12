from __future__ import annotations

from dataclasses import dataclass

from vpython import vector


@dataclass
class Pair[T]:
	a: T
	b: T

	@staticmethod
	def from_vec(vec: vector) -> Pair:
		return Pair(vec.x, vec.z)

	def __add__(self, other: Pair) -> Pair:
		return Pair(self.a + other.a, self.b + other.b)

	def __sub__(self, other: Pair) -> Pair:
		return Pair(self.a - other.a, self.b - other.b)

	def __mul__(self, other) -> Pair:
		return Pair(self.a * other, self.b * other)

	@property
	def tuple(self) -> tuple[T, T]:
		return (self.a, self.b)

class Book:
	id: tuple[int, int, int] = (-1, -1, -1)
	content: str = ""
	color: vector = vector(0,0,0)

	def __init__(self: Book, id: tuple[int, int, int] = (-1, -1, -1), content: str = "", color: vector = vector(0, 0, 0)):
		self.id = id
		self.content = content
		self.color = color
