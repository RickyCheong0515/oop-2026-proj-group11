from enum import Enum, auto


class State(Enum):
    MENU = auto()
    HELP = auto()
    SETTINGS = auto()
    PLAYING = auto()
    PAUSED = auto()
    GAME_OVER = auto()

    def toggle_pause(self):
        if self == State.PLAYING:
            return State.PAUSED
        if self == State.PAUSED:
            return State.PLAYING
        return self
