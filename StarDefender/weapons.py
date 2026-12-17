"""Weapon strategies produce one volley; Player owns the cooldown."""
from abc import ABC, abstractmethod
from bullet import Bullet


class Weapon(ABC):
    name: str
    cooldown: float
    cue = "shot"

    @abstractmethod
    def fire(self, origin) -> tuple[Bullet, ...]:
        """Return all projectiles created by one trigger."""


class Standard(Weapon):
    name = "STANDARD"
    cooldown = .17

    def fire(self, origin):
        return (Bullet(origin),)
