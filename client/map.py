from __future__ import annotations

from itertools import chain
from random import choice
from typing import cast

from vpython import (
	box,
	color,
	compound,
	cross,
	extrusion,
	norm,
	paths,
	pi,
	shapes,
	standardAttributes,
	vector,
)

from client.state import Pair


def mid_point(p1: list[float], p2: list[float]):
	return 0.5 * vector(p1[1]+p2[1], 0, p1[0]+p2[0])

def path_to_points(path: list[vector]) -> list[list[float]]:
	return [[0.5 * v.x, -0.5 * v.z] for v in path]

FLOOR_COLOR = vector(0.42, 0.09, 0.09)
WALL_COLOR = color.white

HEX_SHAPE = cast(list[list[float]], shapes.hexagon(length=6))
WALL_SHAPE = shapes.rectangle(width=6, height=3)
ARCH_SHAPE = path_to_points(paths.arc(radius=1, angle1=0, angle2=pi)) + [[-0.5, -1.49], [0.5, -1.49], [0.5, 0]]

DOOR_RADIUS = 0.5

CONTINUOUS_TOP = True
BOTTOM = -1.5
HEIGHT = 3
PADDING = 0.2
MARGIN = 0.1
DIVISIONS = 4
HRULES = [[-2.52, -0.7], [0.7, 2.52]]
DY = (HEIGHT - 2 * PADDING - (DIVISIONS - 1) * MARGIN) / DIVISIONS

BOOK_SHELVES_SHAPES = list(chain.from_iterable([[
	[x0, BOTTOM + PADDING + i * (DY + MARGIN)],
	[x1, BOTTOM + PADDING + i * (DY + MARGIN)],
	[x1, BOTTOM + PADDING + i * (DY + MARGIN) + DY],
	[x0, BOTTOM + PADDING + i * (DY + MARGIN) + DY],
	[x0, BOTTOM + PADDING + i * (DY + MARGIN)]
] for x0, x1 in HRULES] for i in range(DIVISIONS)))

BOOKS_PER_SHELF = 20

if CONTINUOUS_TOP:
	BOOK_SHELVES_SHAPES = BOOK_SHELVES_SHAPES[:-len(HRULES)] + [[
		[HRULES[0][0] , BOTTOM + PADDING + (DIVISIONS - 1) * (DY + MARGIN)],
		[HRULES[-1][1], BOTTOM + PADDING + (DIVISIONS - 1) * (DY + MARGIN)],
		[HRULES[-1][1], BOTTOM + PADDING + (DIVISIONS - 1) * (DY + MARGIN) + DY],
		[HRULES[0][0] , BOTTOM + PADDING + (DIVISIONS - 1) * (DY + MARGIN) + DY],
		[HRULES[0][0] , BOTTOM + PADDING + (DIVISIONS - 1) * (DY + MARGIN)]
	]]

CLIPPING_DISTANCE = 0.05
SHELF_THICKNESS = 0.5

ROOM_IDS = [Pair(0, 0), Pair(1, 0), Pair(1, -1), Pair(0, -1), Pair(-1, 0), Pair(-1, 1), Pair(0, 1)]

colors = [color.red, color.blue, color.green, color.yellow, color.magenta, color.orange, color.cyan]
inward_wall = [-1, 3, 4, 5, 0, 1, 2]

hex_walls = [[HEX_SHAPE[i], HEX_SHAPE[i+1]] for i in range(6)]
mid_points = [mid_point(p1, p2) for p1, p2 in hex_walls]
origins = [vector(0, 0, 0)] + [vector(p.x * 2, 0, p.z * 2) for p in mid_points]

class BookModel:
	model: standardAttributes
	id: int

	def __init__(self: BookModel, id: int, norm: vector):
		self.model = box(color=choice(colors), width=2 * abs(HRULES[0][0] - HRULES[0][1]) / BOOKS_PER_SHELF, height=DY * 3/4, id = id, is_box = True)
		self.model.axis = norm.norm() * SHELF_THICKNESS * 0.6
		self.id = id

	def set_pos(self: BookModel, pos: vector):
		self.model.pos = pos
		self.update_pos()

	def update_pos(self: BookModel):
		pass


class BookShelf:
	shelves: list[list[BookModel]]
	model: extrusion

	def __init__(self: BookShelf, front: vector, back: vector, norm: vector, n: int, m: int):
		self.model = extrusion(path=[front, back], shape=[WALL_SHAPE, ARCH_SHAPE, *BOOK_SHELVES_SHAPES], color=vector(0.33, 0.2, 0.2))

		if n == 0:
			self.shelves = [[BookModel(BOOKS_PER_SHELF * ((DIVISIONS * m) + i) + j, norm) for j in range(BOOKS_PER_SHELF)] for i in range(DIVISIONS)]
			l_to_r = -1 * cross(norm, self.model.up).norm()

			for i in range(DIVISIONS):
				shelf_y = DY * 3/8 + PADDING + i * (DY + MARGIN)

				for j, book in enumerate(self.shelves[i]):
					book.model.pos = self.model.pos
					book.model.pos.y = shelf_y
					book.model.pos += l_to_r * (HRULES[0][0] + book.model.width/2 + j * book.model.width)

					if j >= BOOKS_PER_SHELF / 2: book.model.pos += l_to_r * (2 * HRULES[1][0])

					book.update_pos()

class WallModel:
	level: LevelModel
	points_to: Pair[int]
	norm: vector
	tan: vector
	pos: vector
	book_shelf: BookShelf
	wall: extrusion

	def __init__(self, level: LevelModel, n: int, m: int):
		self.level = level
		self.pos = mid_points[m]
		self.norm = -norm(mid_points[m])
		self.tan = vector(self.norm.z, 0, -self.norm.x)
		self.points_to = ROOM_IDS[m + 1]

		from_point = origins[n] + mid_points[m] + vector(0, 1.5, 0)
		wall_point = from_point + self.norm * 0.1
		shelves_point = from_point + self.norm * SHELF_THICKNESS
		self.wall = extrusion(path=[from_point, wall_point], shape=[WALL_SHAPE, ARCH_SHAPE], color=WALL_COLOR)
		self.book_shelf = BookShelf(wall_point, shelves_point, self.norm, n, m)

class CellModel:
	walls: list[WallModel]
	floor: extrusion
	id: Pair[int]
	pos: vector

	def __init__(self, level: LevelModel, n: int):
		self.id = ROOM_IDS[n]
		self.pos = origins[n]
		self.floor = extrusion(path=[origins[n], origins[n]+vector(0, -0.1, 0)], shape=[HEX_SHAPE], color=FLOOR_COLOR)
		self.walls = [WallModel(level, n, m) for m in range(6)]

class LevelModel:
	model: compound
	cells: list[CellModel]

	def __init__(self):
		self.cells = [CellModel(self, i) for i in range(7)]
		self.model = compound(list(chain.from_iterable([cell.floor] + list(chain.from_iterable([wall.book_shelf.model, wall.wall] for wall in cell.walls)) for cell in self.cells)))

	def get_cell(self, id: Pair[int]):
		try: return next(filter(lambda c: c.id == id, self.cells))
		except BaseException: return None

	def update_books(self: LevelModel, empty_locations: list[tuple[int, int, int]]):
		print("should've updated books", empty_locations)
		empty_center_slots = [i for r1, r2, i in empty_locations if Pair(r1, r2) == self.cells[0].id]

		for wall in self.cells[0].walls:
			for shelf in wall.book_shelf.shelves:
				for book in shelf:
					book.model.opacity = 1 if book.id not in empty_center_slots else 0
