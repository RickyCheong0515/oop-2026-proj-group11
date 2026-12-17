"""Projectile object with its own lifetime."""
import pygame as pg
from settings import CYAN, WIDTH


class Bullet(pg.sprite.Sprite):
    trail_length = 23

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
        return self.accept(() if target is None else (target,))

    def accept(self, overlaps):
        for target in overlaps:
            self.kill()
            return (target,)
        return ()

    def update(self, dt):
        self.position += self.direction * self.speed * dt
        self.rect.center = (round(self.position.x), round(self.position.y))
        if self.rect.bottom < 0 or self.rect.right < 0 or self.rect.left > WIDTH:
            self.kill()


class LaserPulse(Bullet):
    """Pierce each enemy once, including across overlapping simulation ticks."""
    trail_length = 0

    def __init__(self, position):
        super().__init__(position)
        self.speed = 1100
        self.damage = 2
        self.struck = set()
        self.image = pg.Surface((12, 82), pg.SRCALPHA)
        for width, color in ((12, (255, 42, 120, 80)), (7, (255, 50, 132)), (3, (255, 238, 249))):
            pg.draw.line(self.image, color, (5, 0), (5, 81), width)
        self.position.y -= 41
        self.rect = self.image.get_rect(center=self.position)

    def targets(self, enemies):
        return self.accept(pg.sprite.spritecollide(self, enemies, False))

    def accept(self, overlaps):
        targets = [enemy for enemy in overlaps if enemy not in self.struck]
        self.struck.update(targets)
        return targets
