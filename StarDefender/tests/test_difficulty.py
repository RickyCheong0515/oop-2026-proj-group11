import unittest
import pygame as pg
from difficulty import Difficulty
from managers import EnemyManager, CollisionManager
from entities import Player, BasicEnemy
from scores import ScoreManager


class RulesTests(unittest.TestCase):
    def test_spawn_rates_including_late_wave_cap(self):
        for wave in (1, 9, 19):
            delays = []
            for level in Difficulty:
                manager = EnemyManager(difficulty=level)
                manager.wave = wave
                manager.update(.75)
                delays.append(manager.spawn_timer)
            self.assertGreater(delays[0], delays[1])
            self.assertGreater(delays[1], delays[2])
        self.assertAlmostEqual(delays[0], .42)
        self.assertAlmostEqual(delays[2], .30)

    def test_all_ship_classes_scale_motion(self):
        from random import Random
        for wave, index in ((1, 0), (1, 1), (2, 1), (3, 3), (5, 0)):
            for level in Difficulty:
                manager = EnemyManager(Random(index), level)
                manager.wave, manager.spawned = wave, index
                manager.update(.75)
                ship = next(iter(manager.enemies))
                y = ship.position.y
                ship.update(.1)
                pace = .85 if wave in (2, 3) else 1
                self.assertAlmostEqual(ship.position.y - y, ship.speed * .1 * pace * level.speed)
