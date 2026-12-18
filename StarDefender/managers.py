"""Wave spawning, collisions and persistent scoring."""
from scores import ScoreManager  # compatibility for existing callers
import random
from barrage import Barrage
from collision import resolve_targets
from fleet import Gunner, Corsair, BOSSES
from typing import NamedTuple
import pygame as pg
from entities import BasicEnemy, FastEnemy
from settings import WIDTH, HEIGHT
from difficulty import Difficulty


class EnemyFactory:
    def __init__(self, rng):
        self.rng = rng

    def create(self, wave, index=0):
        if wave % 5 == 0:
            return BOSSES[(wave // 5 - 1) % len(BOSSES)](wave)
        fast_chance = min(0.18 + 0.035 * wave, 0.45)
        kind = FastEnemy if self.rng.random() < fast_chance else BasicEnemy
        if wave >= 2 and index % 5 == 1:
            kind = Gunner
        elif wave >= 3 and index % 5 == 3:
            kind = Corsair
        return kind((self.rng.randint(35, WIDTH - 35), -30), wave)


class EnemyManager:
    def __init__(self, rng=None, difficulty=Difficulty.EASY):
        self.difficulty = difficulty
        self.factory = EnemyFactory(rng or random.Random())
        self.enemies = pg.sprite.Group()
        self.field = Barrage()
        self.wave = 1
        self.remaining = 7
        self.spawned = 0
        self.spawn_timer = 0.75
        self.intermission = 0.0

    @property
    def boss(self):
        if self.wave % 5:
            return None
        return next(iter(self.enemies), None)

    def update(self, dt, target=None):
        self.field.update(dt)
        self.enemies.update(dt)
        if target is not None:
            for enemy in self.enemies:
                enemy.attack(self.field, target)
        if self.remaining > 0:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                ship = self.factory.create(self.wave, self.spawned)
                ship.motion_rate = self.difficulty.speed
                self.enemies.add(ship)
                self.spawned += 1
                self.remaining -= 1
                self.spawn_timer = self.difficulty.interval(self.wave)
        elif not self.enemies:
            self.intermission += dt
            if self.intermission >= 2:
                self.wave += 1
                self.spawned = 0
                self.remaining = 1 if self.wave % 5 == 0 else min(5 + self.wave * 2, 35)
                self.spawn_timer = 0.25
                self.intermission = 0


class Impact(NamedTuple):
    kind: str
    position: tuple
    points: int = 0


class CollisionManager:
    """Projectiles select targets; only this manager awards kills."""
    def __init__(self, mode="auto", difficulty=Difficulty.EASY):
        self.difficulty = difficulty
        self.mode = mode

    def resolve(self, player, bullets, enemies, score):
        events = []
        for bullet, targets in resolve_targets(bullets, enemies, self.mode):
            for enemy in targets:
                enemy.take_damage(bullet.damage)
                if not enemy.alive_health:
                    events.append(Impact("kill", tuple(enemy.position), enemy.points))
                    score.add(enemy.points)
                    enemy.kill()
                else:
                    events.append(Impact("hit", enemy.rect.center))

        escaped = False
        for enemy in list(enemies):
            if enemy.rect.top >= HEIGHT:
                escaped = True
                enemy.kill()
            elif enemy.rect.colliderect(player.rect):
                if not enemy.persistent:
                    events.append(Impact("crash", tuple(enemy.position)))
                    enemy.kill()
                if player.take_damage(20):
                    events.append(Impact("damage", player.rect.center))
        # Resolve contact first so a smaller escape penalty cannot mask a crash.
        loss = self.difficulty.escape_damage
        if escaped and loss and player.take_damage(loss):
            events.append(Impact("damage", player.rect.center))
        return events
