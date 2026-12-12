from __future__ import annotations

import hashlib
from math import isqrt


class Library:
	char_set: str = ""
	book_len: int = 0
	height: int = 0
	width: int = 0
	key: bytes = b""
	m: int = 0
	n: int = 0

	swaps: dict[tuple[int, int, int], tuple[int,int,int]]

	empty_locations: list[tuple[int, int, int]]

	rounds: int = 8

	def __init__(self: Library, char_set: str, book_len: int, room_num_books: int, key: str):
		self.char_set = char_set
		self.book_len = book_len

		self.m = len(self.char_set) ** (self.book_len // 2)
		self.n = len(self.char_set) ** self.book_len

		self.height = room_num_books
		self.width = isqrt(self.n // self.height)

		self.swaps = {}
		self.empty_locations = []

		if key: self.key = key.encode()

	def vector_to_index(self: Library, vector: tuple[int, int, int]) -> int:
		return (vector[1] * self.width + vector[0]) * self.height + vector[2]

	def index_to_vector(self: Library, index: int) -> tuple[int, int, int]:
		quotient, z = divmod(index, self.height)
		y, x = divmod(quotient, self.width)

		return x, y, z

	def feistel_round(self: Library, index: int, round_num: int) -> int:
		data = (round_num.to_bytes(4, "big") + index.to_bytes(16, "big"))

		digest = hashlib.blake2b(
			data,
			key=self.key,
			digest_size=32
		).digest()

		return int.from_bytes(digest, "big") % self.m

	def permute(self: Library, index: int) -> int:
		L, R = divmod(index, self.m)

		for i in range(self.rounds):
			L, R = R, (L + self.feistel_round(R, i)) % self.m

		return L * self.m + R


	def unpermute(self: Library, index: int) -> int:
		L, R = divmod(index, self.m)

		for i in reversed(range(self.rounds)):
			L, R = (R - self.feistel_round(L, i)) % self.m, L

		return L * self.m + R

	def get_book(self: Library, location: tuple[int, int, int]):
		chars = []

		id = self.swaps.get(location, location)
		self.empty_locations.append(location)

		index = self.permute(self.vector_to_index(id))

		for _ in range(self.book_len):
			index, digit = divmod(index, len(self.char_set))
			chars.append(self.char_set[digit])

		return [id, "".join(reversed(chars))]

	def put_book(self: Library, id: tuple[int, int, int], location: tuple[int, int, int]):
		self.empty_locations.remove(location)

		self.swaps[location] = id

	def locate(self: Library, book_content: str) -> tuple[int, int, int]:
		n = 0

		for char in book_content: n = n * len(self.char_set) + self.char_set.index(char)

		book = self.index_to_vector(self.unpermute(n))
		try:
			return next(filter(lambda v: v[1] == book, self.swaps.items()))[0]
		except BaseException:
			return book
