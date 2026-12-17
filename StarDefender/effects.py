from collections import deque
from dataclasses import dataclass
import random
import pygame as pg
from settings import WIDTH, HEIGHT


@dataclass
class Spark:
    pos: pg.Vector2
    velocity: pg.Vector2
    life: float
    duration: float
    color: tuple


class Effects:
    def __init__(self):
        self.rng = random.Random(41)
        self.stars = [[self.rng.randrange(WIDTH), self.rng.randrange(HEIGHT), self.rng.uniform(25, 120)] for _ in range(110)]
        self.reset()

    def scroll(self, dt):
        for star in self.stars:
            star[1] = (star[1] + star[2] * dt) % HEIGHT

    def reset(self):
        self.particles = deque(maxlen=320)
        self.bursts = deque(maxlen=24)
        self.damage = 0
        self.age = 0
        self.muzzle = 0

    def update(self, hits, dt):
        self.age += dt
        self.muzzle = max(0, self.muzzle - dt)
        self.damage = max(0, self.damage - dt)
        for p in self.particles:
            p.pos += p.velocity * dt
            p.velocity *= max(0, 1 - 4 * dt)
            p.life -= dt
        self.particles = deque((p for p in self.particles if p.life > 0), maxlen=320)
        self.bursts = deque(((pos, age + dt, score) for pos, age, score in self.bursts
                             if age + dt < .6), maxlen=24)
        for hit in hits:
            if hit.kind in ("kill", "crash"):
                self.bursts.append((hit.position, 0, hit.points))
            if hit.kind == "damage":
                self.damage = .24
            small = hit.kind == "hit"
            palette = ((112, 227, 255), (238, 251, 255)) if small else (
                (255, 98, 61), (255, 182, 66), (255, 241, 178))
            for _ in range(6 if small else 22):
                speed = self.rng.uniform(85, 190 if small else 355)
                velocity = pg.Vector2(speed, 0).rotate(self.rng.uniform(0, 360))
                duration = self.rng.uniform(.09, .19) if small else self.rng.uniform(.2, .52)
                self.particles.append(Spark(pg.Vector2(hit.position), velocity,
                                            duration, duration, self.rng.choice(palette)))
