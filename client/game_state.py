import threading

from client.map import LevelModel
from client.players import Room
from client.state import State

level = LevelModel()
state = State()
room = Room()
room_lock = threading.Lock()