import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import unittest
import pygame as pg
from barrage import Barrage
from entities import Player


class OrbTests(unittest.TestCase):
    def test_cap_and_cleanup(self):
        field = Barrage()
        field.emit((300, 200), [(0, 220)] * 300)
        self.assertEqual(len(field), field.LIMIT)
        field.update(3)
        self.assertFalse(field)

    def test_invulnerability_and_shield_absorb_overlaps(self):
        player = Player()
        field = Barrage()
        field.emit(player.position, [(0, 100)] * 4)
        self.assertTrue(field.strike(player))
        self.assertEqual(player.hp, 90)
        player.invulnerable = 0
        player.protect()
        field.emit(player.position, [(0, 100)])
        self.assertFalse(field.strike(player))
        self.assertFalse(field)
        self.assertEqual(player.hp, 90)

    def test_patterns_preserve_speed_and_symmetry(self):
        from barrage import aimed, fan, ring
        axis = aimed((0, 0), (0, 0), 150)
        spread = fan(axis, 5, 15)
        self.assertEqual(spread[2], axis)
        self.assertAlmostEqual(spread[0].x, -spread[-1].x)
        circle = ring(150, 12, 7)
        self.assertEqual(len(circle), 12)
        self.assertAlmostEqual(sum(circle, pg.Vector2()).length(), 0)
        for v in circle + spread:
            self.assertAlmostEqual(v.length(), 150)
