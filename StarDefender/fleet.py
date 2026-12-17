"""Armed enemies share a firing clock, but own their flight and attack patterns."""
import math
import pygame as pg
from barrage import aimed, fan, ring
from entities import Enemy
from settings import PLAY_TOP, WIDTH, WHITE, ORANGE


class Gunner(Enemy):
    accent = (255, 145, 68)

    def __init__(self, position, wave=2):
        super().__init__(position, (42, 44), 2, min(135, 82+3*wave), 200)
        self.reload = .55
        self.interval = 1.65
        self.volley = 0
        hull = [(1, 3), (21, 10), (40, 3), (36, 29), (21, 41), (5, 29)]
        pg.draw.polygon(self.image, (112, 56, 40), hull)
        pg.draw.polygon(self.image, self.accent, hull, 2)
        pg.draw.rect(self.image, WHITE, (18, 23, 6, 19))
        pg.draw.circle(self.image, self.accent, (21, 18), 7, 2)

    def update(self, dt):
        self.flash = max(0, self.flash-dt)
        self.age += dt
        self.move(0, self.speed*dt)
        if self.rect.top >= PLAY_TOP:
            self.reload -= dt

    def pattern(self, target):
        return [aimed(self.rect.midbottom, target, 195)]

    def attack(self, field, target):
        if self.reload <= 0 and self.rect.bottom < 510:
            field.emit(self.rect.midbottom, self.pattern(target))
            self.reload += self.interval
            self.volley += 1

    def draw(self, screen):
        super().draw(screen)
        if self.reload <= .32 and self.rect.bottom < 510:
            pg.draw.circle(screen, WHITE, self.rect.midbottom, 6, 2)


class Corsair(Gunner):
    accent = (192, 126, 255)

    def __init__(self, position, wave=3):
        super().__init__(position, wave)
        self.points = 250
        self.interval = 2.05
        self.image.fill((0, 0, 0, 0))
        hull = [(1, 22), (12, 1), (30, 1), (41, 22), (35, 40), (21, 29), (7, 40)]
        pg.draw.polygon(self.image, (70, 46, 127), hull)
        pg.draw.polygon(self.image, self.accent, hull, 2)
        for x in (12, 21, 30):
            pg.draw.line(self.image, WHITE, (x, 15), (x, 23), 3)

    def update(self, dt):
        super().update(dt)
        self.move(125 * math.cos(self.age * 2.4) * dt, 0)

    def pattern(self, target):
        return fan(pg.Vector2(0, 178), 3, 23)
