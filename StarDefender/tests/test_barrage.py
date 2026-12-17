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


class EncounterTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        from pathlib import Path
        from game import Game
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.addCleanup(pg.quit)
        self.game = Game(Path(temp.name) / "score.json")
        self.game.start()
        self.manager = self.game.enemy_manager
        self.manager.wave = 5
        self.manager.remaining = 1
        self.manager.spawn_timer = 0
        self.game.advance(10)
        self.boss = self.manager.boss
        self.boss.position.xy = (480, self.boss.cruise)
        self.boss.sync_rect()

    def test_ram_cannot_skip_boss(self):
        player = self.game.player
        player.position.xy = self.boss.position
        self.game.advance(10)
        self.assertEqual(player.hp, 80)
        self.assertIs(self.manager.boss, self.boss)
        self.assertEqual(self.game.score.score, 0)

    def test_laser_kill_cancels_pending_hit_and_advances(self):
        from bullet import LaserPulse
        self.boss.take_damage(self.boss.max_hp - 2)
        self.game.bullets.add(LaserPulse((480, 260)), LaserPulse((480, 260)))
        self.manager.field.emit(self.game.player.position, [(0, 100)])
        self.game.advance(10)
        self.assertFalse(self.manager.field)
        self.assertEqual(self.game.player.hp, 100)
        self.assertEqual(self.game.score.score, self.boss.points)
        self.assertIsNone(self.manager.boss)
        for _ in range(11):
            self.game.advance(200)
        self.assertEqual(self.manager.wave, 6)
        self.assertGreater(self.manager.remaining, 1)

    def test_pause_and_restart(self):
        self.manager.field.emit((300, 300), [(0, 180)])
        orb = next(iter(self.manager.field))
        self.game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_p))
        self.game.advance(200)
        self.game.draw()
        self.assertEqual(orb.pos.y, 300)
        self.assertEqual(self.boss.flight, 0)
        self.game.start()
        self.assertFalse(self.game.enemy_manager.field)
        self.assertEqual(self.game.enemy_manager.wave, 1)
