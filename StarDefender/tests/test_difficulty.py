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
