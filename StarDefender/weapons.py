"""Weapon strategies produce one volley; Player owns the cooldown."""
from abc import ABC, abstractmethod
from bullet import Bullet, LaserPulse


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


class TripleShot(Weapon):
    name = "TRIPLE"
    cooldown = .22

    def fire(self, origin):
        return tuple(Bullet(origin, angle) for angle in (-15, 0, 15))


class Laser(Weapon):
    name = "LASER"
    cooldown = .32
    cue = "laser"

    def fire(self, origin):
        return (LaserPulse(origin),)
