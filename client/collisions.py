from vpython import dot

import client.ui
from client.game_state import level, room, state
from client.map import CLIPPING_DISTANCE, DOOR_RADIUS, SHELF_THICKNESS


def collisions():
	for wall in level.cells[0].walls:
		rel_pos = state.vec_pos - wall.pos
		norm_dist = dot(rel_pos, wall.norm) - (SHELF_THICKNESS + CLIPPING_DISTANCE)
		behind_norm = norm_dist < 0
		if abs(tan_dist := dot(rel_pos, wall.tan)) > DOOR_RADIUS:
			if behind_norm: state.move(wall.norm * -norm_dist)
		else:
			if abs(tan_dist) > DOOR_RADIUS - CLIPPING_DISTANCE and behind_norm: state.move(wall.tan * -decrease(tan_dist, DOOR_RADIUS - CLIPPING_DISTANCE))
			if dot(state.vec_pos - wall.pos, wall.norm) < 0:
				state.room_id += wall.points_to
				for cell in wall.level.cells: cell.id += wall.points_to
				for player in room.players.values(): player.update_model(level)
				state.move(wall.pos * -2)
				level.update_books(state.empty_locations)
				if client.ui.ui: client.ui.ui.set_room(state.room_id)

def decrease(x, y):
	return x - y if x > 0 else x + y
