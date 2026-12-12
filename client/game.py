from vpython import (
	color,
	cross,
	keysdown,
	norm,
	pi,
	rate,
	scene,
	sphere,
	vector,
)

from client import stop_event
from client.collisions import collisions
from client.game_state import level, room, room_lock, state
from client.tcp_socket import send
from protocol.client import ClientEvents
from settings import client_settings

FPS = client_settings.fps
HZ = 1.0 / FPS
MOVE_SPEED = 5
TURN_SPEED = client_settings.turn_speed

scene.userzoom = False
scene.userspin = False
scene.userpan = False
scene.autoscale = False
scene.camera.pos = state.cam_pos
scene.camera.axis = state.cam_rot

def on_click(event):
	target = scene.mouse.pick

	if target is None: return
	if getattr(target, "book_attachment", None):
		print("should do book attachment stuff", state.book.id, state.book.content)
		scene.append_to_caption(f"""
			<div style="position: fixed; top: 0; left: 0; height: 100vh; width: 100vw; z-index: 2; background: rgba(0,0,0,0.2);" id="popup">
				<div style="position: absolute; top: 50%; left: 50%; transform: translate(-50%,-50%); width: 400px; height: 300px; background: white; white-space: normal; text-align: left; padding: 15px;">
					<p>Book {state.book.id}</p>
					<span>{state.book.content}</span>
					<br><br>
					<button onclick="document.querySelector('div#popup').remove()">Exit</button>
				</span>
			</div>
		""")
	if getattr(target, "id", None) is None: return

	if state.book.id[2] != -1:
		with room_lock:
			player = room.players[state.id]

			temp_color = vector(target.color)
			temp_id = (*state.room_id.tuple, target.id)
			temp_opacity = target.opacity

			target.color = state.book.color
			target.opacity = 1

			if temp_opacity == 1:
				state.book.id = temp_id
				state.book.color = temp_color

				player.model.attachments[1][0].color = state.book.color
				player.model.attachments[1][0].visible = True

				send(ClientEvents.GET_BOOK, temp_id)
			else:
				state.book.id = (-1, -1, -1)
				player.model.attachments[1][0].visible = False

		return

	if target.opacity == 0: return
	target.opacity = 0

	book_id = (*state.room_id.tuple, target.id)
	with room_lock:
		player = room.players[state.id]

		state.book.id = book_id
		state.book.color = target.color

		player.model.attachments[1][0].color = state.book.color
		player.model.attachments[1][0].visible = True

	send(ClientEvents.GET_BOOK, book_id)

scene.bind("click", on_click)

object = sphere(pos=vector(0, 1, 5), color = color.red, radius = 1)

def game():
	last_update = 0
	while not stop_event.is_set():
		rate(FPS)

		k = keysdown()
		if len(k): handle_keys(k)

		with room_lock:
			collisions()
			if player := room.players.get(state.id):
				player.set_pos(level, *state.tcp_pos, pitch=state.rot.b)

		scene.camera.axis = state.cam_rot
		scene.camera.pos = state.cam_pos

		last_update += 1
		if len(k) or last_update > 3000:
			send_position()
			last_update = 0

def handle_keys(k: list[str]):
	if "up" in k: state.rot.b = clamped(state.rot.b + TURN_SPEED * HZ)
	if "down" in k: state.rot.b = clamped(state.rot.b - TURN_SPEED * HZ)
	if "right" in k: state.rot.a += TURN_SPEED * HZ
	if "left" in k: state.rot.a -= TURN_SPEED * HZ

	forward = norm(vector(scene.camera.axis.x, 0, scene.camera.axis.z))
	right = cross(forward, vector(0, 1, 0))
	if "w" in k: state.move(forward * MOVE_SPEED * HZ)
	if "s" in k: state.move(forward * -MOVE_SPEED * HZ)
	if "d" in k: state.move(right * MOVE_SPEED * HZ)
	if "a" in k: state.move(right * -MOVE_SPEED * HZ)

def clamped(x):
	return max(-0.49*pi, min(0.49*pi, x))

def send_position():
	send(ClientEvents.POSITION, state.tcp_pos)
