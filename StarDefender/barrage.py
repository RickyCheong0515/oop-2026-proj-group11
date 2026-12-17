"""Hostile fire lives outside the player projectile group."""
import pygame as pg
from settings import WIDTH, HEIGHT, PLAY_TOP


class Orb(pg.sprite.Sprite):
    def __init__(self, origin, velocity):
        super().__init__()
        self.pos = pg.Vector2(origin)
        self.velocity = pg.Vector2(velocity)
        self.image = pg.Surface((16, 16), pg.SRCALPHA)
        for radius, color in ((8, (255, 48, 72, 90)), (6, (255, 62, 64)), (3, (255, 239, 140))):
            pg.draw.circle(self.image, color, (8, 8), radius)
        self.rect = self.image.get_rect(center=origin)

    def update(self, dt):
        self.pos += self.velocity * dt
        self.rect.center = round(self.pos.x), round(self.pos.y)
        if not self.rect.colliderect((0, PLAY_TOP, WIDTH, HEIGHT-PLAY_TOP)):
            self.kill()


class Barrage(pg.sprite.Group):
    LIMIT = 160

    def emit(self, origin, velocities):
        for velocity in velocities:
            if len(self) >= self.LIMIT:
                break
            self.add(Orb(origin, velocity))

    def strike(self, player):
        # Use a forgiving central hitbox; the ship's wing tips can graze orbs.
        core = player.rect.inflate(-22, -24)
        damaged = False
        for orb in self.sprites():
            if core.collidepoint(orb.rect.center):
                orb.kill()
                if player.take_damage(10):
                    damaged = True
        return damaged


def aimed(origin, target, speed):
    offset = pg.Vector2(target) - origin
    return offset.normalize() * speed if offset.length_squared() else pg.Vector2(0, speed)


def fan(axis, count, spacing):
    return [axis.rotate((i - (count-1)/2) * spacing) for i in range(count)]


def ring(speed, count, angle=0):
    return [pg.Vector2(0, speed).rotate(angle + i*360/count) for i in range(count)]
