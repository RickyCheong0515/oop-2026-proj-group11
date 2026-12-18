"""Round rules. Easy preserves the v1.9.1 balance."""
from enum import Enum


class Difficulty(Enum):
    EASY = (1.0, 1.0, 0)
    NORMAL = (1.15, 1.20, 5)
    HARD = (1.30, 1.40, 10)

    def __init__(self, speed, spawn_rate, escape_damage):
        self.speed = speed
        self.spawn_rate = spawn_rate
        self.escape_damage = escape_damage

    def interval(self, wave):
        return max(.42, 1.04 - wave * .045) / self.spawn_rate
