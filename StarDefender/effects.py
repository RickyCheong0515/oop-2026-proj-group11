import random
import pygame as pg
from settings import WIDTH, HEIGHT


class Effects:
    def __init__(self):
        self.rng = random.Random(41)
        self.stars = [[self.rng.randrange(WIDTH), self.rng.randrange(HEIGHT), self.rng.uniform(25, 120)] for _ in range(110)]
        self.particles = []

    def scroll(self, dt):
        for star in self.stars:
            star[1] = (star[1] + star[2] * dt) % HEIGHT

    def update(self, hits, dt):
        for hit in hits:
            if hit.kind not in ("kill", "crash"):
                continue
            x, y = hit.position
            for _ in range(12):
                velocity = pg.Vector2(self.rng.uniform(-140, 140), self.rng.uniform(-140, 140))
                self.particles.append([pg.Vector2(x, y), velocity, 0.45])
        for particle in self.particles:
            particle[0] += particle[1] * dt
            particle[2] -= dt
        self.particles = [p for p in self.particles if p[2] > 0]
