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
