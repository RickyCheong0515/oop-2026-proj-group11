"""Projectile object with its own lifetime."""
import pygame as pg
from settings import CYAN


class Bullet(pg.sprite.Sprite):
    def __init__(self, position):
        super().__init__()
        self.position = pg.Vector2(position)
        self.speed = 650
        self.damage = 1
        self.image = pg.Surface((8, 22), pg.SRCALPHA)
        pg.draw.rect(self.image, CYAN, (1, 0, 6, 22), border_radius=3)
        pg.draw.rect(self.image, (255, 255, 255), (3, 2, 2, 14))
        self.rect = self.image.get_rect(center=position)

    def update(self, dt):
        self.position.y -= self.speed * dt
        self.rect.center = (round(self.position.x), round(self.position.y))
        if self.rect.bottom < 0:
            self.kill()
