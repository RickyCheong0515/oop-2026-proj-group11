import unittest
import pygame as pg
from bullet import Bullet, LaserPulse
from entities import Player, BasicEnemy, FastEnemy
from managers import CollisionManager
from scores import ScoreManager


class ResolutionTests(unittest.TestCase):
    def test_dead_target_does_not_consume_next_projectile(self):
        enemies = pg.sprite.Group(FastEnemy((120, 220)), BasicEnemy((120, 220)))
        shots = pg.sprite.Group(Bullet((120, 220)), Bullet((120, 220)))
        events = CollisionManager().resolve(Player(), shots, enemies, ScoreManager())
        self.assertEqual([hit.kind for hit in events], ["kill", "hit"])
        self.assertEqual(next(iter(enemies)).hp, 1)
        self.assertFalse(shots)

    def test_laser_repeat_and_order(self):
        laser = LaserPulse((240, 340))
        enemies = pg.sprite.Group(BasicEnemy((240, 280)), FastEnemy((240, 310)))
        shots = pg.sprite.Group(laser)
        manager = CollisionManager()
        score = ScoreManager()
        manager.resolve(Player(), shots, enemies, score)
        self.assertEqual(score.score, 250)
        self.assertTrue(laser.alive())
        self.assertFalse(enemies)


class GridTests(unittest.TestCase):
    def test_half_open_cells_and_duplicates(self):
        from collision import grid
        shots = [pg.Rect(-64, -64, 64, 64), pg.Rect(0, 0, 160, 88)]
        targets = [pg.Rect(0, 0, 155, 84), pg.Rect(-1, -1, 2, 2)]
        self.assertEqual(grid(shots, targets), [[1], [0, 1]])

    def test_seeded_rectangles_match_pygame(self):
        from random import Random
        from collision import grid, native
        for seed in range(50):
            rng = Random(seed)
            def rect():
                return pg.Rect(rng.randint(-150, 980), rng.randint(-100, 650),
                               rng.randint(1, 158), rng.randint(1, 88))
            shots = [rect() for _ in range(seed)]
            targets = [rect() for _ in range(70)]
            expected = [[i for i, target in enumerate(targets) if s.colliderect(target)]
                        for s in shots]
            self.assertEqual(grid(shots, targets), expected)
            if native:
                self.assertEqual(native(shots, targets), expected)

    def test_backends_agree_after_two_ticks(self):
        from collision import native
        from random import Random
        def run(mode, seed):
            rng = Random(seed)
            def point():
                return rng.randrange(100, 340), rng.randrange(100, 300)
            targets = [rng.choice([FastEnemy, BasicEnemy])(point()) for _ in range(35)]
            projectiles = [rng.choice([LaserPulse, Bullet])(point()) for _ in range(48)]
            enemies = pg.sprite.Group(targets)
            shots = pg.sprite.Group(projectiles)
            manager, player, score = CollisionManager(mode), Player(), ScoreManager()
            log = []
            for _ in range(2):
                log.extend(manager.resolve(player, shots, enemies, score))
                shots.update(1/120)
            return (log, score.score, [e.hp for e in targets], [s.alive() for s in projectiles])
        for seed in range(12):
            expected = run("original", seed)
            for mode in ["scan", "rect", "grid", "auto"] + (["native"] if native else []):
                self.assertEqual(run(mode, seed), expected)

    def test_auto_thresholds_and_fallback(self):
        from collision import select_backend
        from unittest.mock import patch
        with patch("collision.native", None):
            self.assertEqual(select_backend(16, 1), "original")
            self.assertEqual(select_backend(6, 4), "original")
            self.assertEqual(select_backend(16, 8), "rect")
            self.assertEqual(select_backend(250, 250), "grid")
        with patch("collision.native", object()):
            self.assertEqual(select_backend(50, 50), "rect")
            self.assertEqual(select_backend(100, 100), "native")
