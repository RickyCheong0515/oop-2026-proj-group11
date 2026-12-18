"""Armed enemies share a firing clock, but own their flight and attack patterns."""
import math
import pygame as pg
from barrage import aimed, fan, ring
from entities import Enemy
from settings import PLAY_TOP, WIDTH, HEIGHT, WHITE, ARMED_PACE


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
        travel = dt * ARMED_PACE * self.motion_rate
        self.age += travel
        self.move(0, self.speed * travel)
        if self.rect.top >= PLAY_TOP:
            self.reload -= dt * ARMED_PACE

    def pattern(self, target):
        return [aimed(self.rect.midbottom, target, 195)]

    def attack(self, field, target):
        if self.reload <= 0 and self.rect.bottom < HEIGHT - 130:
            field.emit(self.rect.midbottom, self.pattern(target))
            self.reload += self.interval
            self.volley += 1

    def draw(self, screen):
        super().draw(screen)
        if self.reload <= .32 and self.rect.bottom < HEIGHT - 130:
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
        self.move(125 * math.cos(self.age * 2.4) * dt * ARMED_PACE * self.motion_rate, 0)

    def pattern(self, target):
        return fan(pg.Vector2(0, 178), 3, 23)


class Flagship(Enemy):
    persistent = True
    name = "IRON GUARDIAN"
    accent = (255, 163, 66)
    cruise = 192

    def __init__(self, wave):
        rank = wave // 5
        super().__init__((WIDTH/2, -50), (158, 88), min(20 + 8*rank, 100),
                         105, 1500 + 500*rank)
        self.reload = .95
        self.volley = 0
        self.flight = 0
        self.paint()

    def paint(self):
        for side in (1, -1):
            def reflect(points):
                return [(79 + side*x, y) for x, y in points]
            wing = reflect([(12, 26), (49, 8), (76, 3), (71, 49), (56, 75),
                            (47, 52), (21, 62)])
            pg.draw.polygon(self.image, (53, 43, 87), wing)
            pg.draw.polygon(self.image, self.accent, wing, 2)
            for i in range(3):
                pg.draw.line(self.image, self.accent, *reflect([(42+i*7, 24), (36+i*7, 40)]), 3)
            pg.draw.circle(self.image, WHITE, (79+side*55, 49), 4)
        hull = [(79, 2), (110, 32), (102, 62), (79, 86), (56, 62), (48, 32)]
        pg.draw.polygon(self.image, (91, 43, 72), hull)
        pg.draw.polygon(self.image, self.accent, hull, 3)
        pg.draw.circle(self.image, (12, 18, 40), (79, 43), 20)
        pg.draw.circle(self.image, self.accent, (79, 43), 16, 2)

    @property
    def phase(self):
        return 2 if self.hp * 2 <= self.max_hp else 1

    def update(self, dt):
        self.age += dt
        self.flash = max(0, self.flash-dt)
        if self.position.y < self.cruise:
            self.move(0, min(self.speed*dt*self.motion_rate, self.cruise-self.position.y))
            return
        self.flight += dt * self.motion_rate * (.85 if self.phase == 1 else 1.1)
        self.position.x = WIDTH/2 + 290 * math.sin(self.flight * .68)
        self.sync_rect()
        self.reload -= dt

    def pattern(self, target):
        axis = pg.Vector2(0, 165 + 15*self.phase)
        return fan(axis, 7 if self.phase == 1 else 11, 12)

    def attack(self, field, target):
        if self.reload <= 0:
            field.emit(self.rect.midbottom, self.pattern(target))
            self.volley += 1
            self.reload += 1.55 if self.phase == 1 else 1.15

    def draw(self, screen):
        screen.blit(self.highlight if self.flash else self.image, self.rect)
        radius = 6 + int(3*math.sin(self.age*8))
        pg.draw.circle(screen, WHITE if self.reload < .32 else self.accent, self.rect.center, radius)
        if self.reload < .32:
            pg.draw.circle(screen, self.accent, self.rect.midbottom, 10, 2)


class PhantomHunter(Flagship):
    name = "PHANTOM HUNTER"
    accent = (187, 127, 255)

    def paint(self):
        super().paint()
        for x in (23, 135):
            pg.draw.polygon(self.image, self.accent, [(x-6, 9), (x, 86), (x+6, 9)], 3)
            pg.draw.line(self.image, WHITE, (x, 32), (x, 62), 2)

    def pattern(self, target):
        axis = aimed(self.rect.midbottom, target, 210)
        return fan(axis, 3 if self.phase == 1 else 5, 16)


class VoidDestroyer(Flagship):
    name = "VOID DESTROYER"
    accent = (86, 233, 207)

    def paint(self):
        super().paint()
        for x in (23, 135):
            pg.draw.circle(self.image, (10, 33, 50), (x, 36), 22)
            for radius in (21, 13, 6):
                pg.draw.circle(self.image, self.accent, (x, 36), radius, 2)

    def pattern(self, target):
        return ring(155, 16 if self.phase == 1 else 24, self.volley*11)


class StellarOverlord(Flagship):
    name = "STELLAR OVERLORD"
    accent = (255, 88, 134)

    def paint(self):
        super().paint()
        for x in (16, 142):
            pg.draw.polygon(self.image, self.accent, [(x, 0), (x+15, 35), (x, 85), (x-15, 35)])
            pg.draw.polygon(self.image, (75, 19, 64), [(x, 8), (x+11, 35), (x, 72), (x-11, 35)])
            pg.draw.circle(self.image, WHITE, (x, 35), 5)
        pg.draw.circle(self.image, self.accent, (79, 43), 25, 2)

    def pattern(self, target):
        shots = ring(150, 14, self.volley*17)
        axis = aimed(self.rect.midbottom, target, 220)
        return shots + fan(axis, 3 if self.phase == 1 else 5, 12)


BOSSES = (Flagship, PhantomHunter, VoidDestroyer, StellarOverlord)
