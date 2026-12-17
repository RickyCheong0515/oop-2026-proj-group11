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


class FleetTests(unittest.TestCase):
    def test_progressive_unlocks_and_attack_gate(self):
        from managers import EnemyFactory
        from fleet import Gunner, Corsair
        from random import Random
        factory = EnemyFactory(Random(1))
        self.assertNotIsInstance(factory.create(1, 1), Gunner)
        field = Barrage()
        for wave, index, kind, count in [(2, 1, Gunner, 1), (3, 3, Corsair, 3)]:
            enemy = factory.create(wave, index)
            self.assertIsInstance(enemy, kind)
            enemy.attack(field, (480, 560))
            self.assertFalse(field)
            for _ in range(300):
                enemy.update(1/120)
                enemy.attack(field, (480, 560))
            self.assertEqual(len(field), count)
            field.empty()

    def test_boss_cycle_and_phase(self):
        from managers import EnemyManager
        from fleet import BOSSES
        for wave in (5, 10, 15, 20, 25):
            manager = EnemyManager()
            manager.wave = wave - 1
            manager.remaining = 0
            manager.update(2.1)
            self.assertEqual(manager.remaining, 1)
            manager.update(.3)
            boss = manager.boss
            self.assertIs(type(boss), BOSSES[(wave//5-1) % 4])
            self.assertEqual(manager.remaining, 0)
            target = (480, 500)
            count = len(boss.pattern(target))
            boss.take_damage(boss.max_hp // 2)
            self.assertEqual(boss.phase, 2)
            self.assertGreater(len(boss.pattern(target)), count)
            for _ in range(450):
                manager.update(1/120, target)
            self.assertGreater(boss.volley, 0)
            self.assertEqual(len(manager.enemies), 1)
