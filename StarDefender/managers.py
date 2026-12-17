"""Wave spawning, collisions and persistent scoring."""
import json
import sys
from pathlib import Path
import random
import pygame as pg
from entities import BasicEnemy, FastEnemy
from settings import WIDTH, HEIGHT


class EnemyManager:
    def __init__(self, rng=None):
        self.rng = rng or random.Random()
        self.enemies = pg.sprite.Group()
        self.wave = 1
        self.remaining = 7
        self.spawn_timer = 0.75
        self.intermission = 0.0

    def update(self, dt):
        self.enemies.update(dt)
        if self.remaining > 0:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                enemy_type = FastEnemy if self.rng.random() < min(0.24 + 0.055 * self.wave, 0.65) else BasicEnemy
                self.enemies.add(enemy_type((self.rng.randint(35, WIDTH - 35), -30), self.wave))
                self.remaining -= 1
                self.spawn_timer = max(0.23, 0.83 - self.wave * 0.045)
        elif not self.enemies:
            self.intermission += dt
            if self.intermission >= 2:
                self.wave += 1
                self.remaining = min(5 + self.wave * 2, 35)
                self.spawn_timer = 0.25
                self.intermission = 0


class ScoreManager:
    def __init__(self, path=None):
        # Browser virtual files are not durable; keep the best score for this session.
        self.web = sys.platform == 'emscripten' and path is None
        self.path = Path(path) if path is not None else Path(__file__).resolve().parent / 'data' / 'highscore.json'
        self.score = 0
        self.highscore = self.load()
        self.save_error = False

    def load(self):
        if self.web:
            return 0
        try:
            value = json.loads(self.path.read_text(encoding='utf-8')).get('highscore', 0)
            return max(0, int(value))
        except (OSError, ValueError, TypeError, AttributeError, OverflowError):
            return 0

    def add(self, points):
        self.score += max(0, points)
        if self.score > self.highscore:
            self.highscore = self.score

    def save(self):
        if self.web:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix('.tmp')
            temp.write_text(json.dumps({'highscore': self.highscore}, indent=2), encoding='utf-8')
            temp.replace(self.path)
            self.save_error = False
        except OSError:
            self.save_error = True


class CollisionManager:
    """One bullet hits at most one enemy. Dead enemies score only once."""
    def resolve(self, player, bullets, enemies, score):
        explosions = []
        for bullet in list(bullets):
            enemy = pg.sprite.spritecollideany(bullet, enemies)
            if enemy:
                bullet.kill()
                enemy.take_damage(bullet.damage)
                if not enemy.alive_health:
                    explosions.append(tuple(enemy.position))
                    score.add(enemy.points)
                    enemy.kill()

        for enemy in list(enemies):
            if enemy.rect.top > HEIGHT:
                enemy.kill()
                player.take_damage(10)
            elif enemy.rect.colliderect(player.rect):
                explosions.append(tuple(enemy.position))
                enemy.kill()
                player.take_damage(20)
        return explosions
