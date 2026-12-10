from dataclasses import dataclass

from vpython import vector


@dataclass
class Pair[T]:
	a: T
	b: T

	@staticmethod
	def from_vec(vec: vector):
		return Pair(vec.x, vec.z)

	def __add__(self, other: "Pair"):
		return Pair(self.a + other.a, self.b + other.b)
	
	def __sub__(self, other: "Pair"):
		return Pair(self.a - other.a, self.b - other.b)
	
	def __mul__(self, other):
		return Pair(self.a * other, self.b * other)

	@property
	def tuple(self):
		return (self.a, self.b)