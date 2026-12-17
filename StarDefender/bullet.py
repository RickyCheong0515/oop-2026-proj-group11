"""Projectile object with its own lifetime."""
import pygame as pg
from settings import CYAN, WIDTH


class Bullet(pg.sprite.Sprite):
    def __init__(self, position, angle=0):
        super().__init__()
        self.position = pg.Vector2(position)
        self.speed = 650
        self.direction = pg.Vector2(0, -1).rotate(angle)
        self.damage = 1
        self.image = pg.Surface((8, 22), pg.SRCALPHA)
        pg.draw.rect(self.image, CYAN, (1, 0, 6, 22), border_radius=3)
        pg.draw.rect(self.image, (255, 255, 255), (3, 2, 2, 14))
        if angle:
            self.image = pg.transform.rotate(self.image, -angle)
        self.rect = self.image.get_rect(center=position)

    def targets(self, enemies):
        target = pg.sprite.spritecollideany(self, enemies)
        if target is None:
            return ()
        self.kill()
        return (target,)

    def update(self, dt):
        self.position += self.direction * self.speed * dt
        self.rect.center = (round(self.position.x), round(self.position.y))
        if self.rect.bottom < 0 or self.rect.right < 0 or self.rect.left > WIDTH:
            self.kill()
