import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import pygame as pg
from game import Game
from managers import Impact
from entities import BasicEnemy
from soundfx import CUES, SoundBank


class FeedbackTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(pg.quit)
        self.game = Game(Path(folder.name) / "score.json")
        self.game.start()

    def tap(self, key):
        for kind in (pg.KEYDOWN, pg.KEYUP):
            self.game.handle_event(pg.event.Event(kind, key=key))

    def test_all_cues_decode_and_mute(self):
        bank = self.game.audio
        self.assertEqual(bank.sounds.keys(), CUES.keys())
        for sound in bank.sounds.values():
            self.assertGreater(sound.get_length(), .05)
        self.tap(pg.K_m)
        self.game.start()
        bank.play("shot")
        self.assertTrue(bank.muted)
        self.assertFalse(any(s.get_num_channels() for s in bank.sounds.values()))
        self.tap(pg.K_m)
        self.assertFalse(bank.muted)

    def test_missing_device(self):
        bank = SoundBank()
        with patch("pygame.mixer.get_init", return_value=None), patch(
                "pygame.mixer.init", side_effect=pg.error("no device")):
            bank.load()
            bank.play("shot")
            bank.stop()
        self.assertFalse(bank.sounds)

    def test_bounded_bursts_and_cleanup(self):
        fx = self.game.effects
        fx.update([Impact("kill", (300, 240), 100)] * 50, 0)
        self.assertEqual(len(fx.particles), 320)
        self.assertEqual(len(fx.bursts), 24)
        self.game.draw()
        for _ in range(80):
            fx.update([], 1/120)
        self.assertFalse(fx.bursts or fx.particles)

    def test_armor_hit_and_kill(self):
        from bullet import Bullet
        game = self.game
        enemy = BasicEnemy((300, 300))
        game.enemy_manager.enemies.add(enemy)
        for hp in (1, 0):
            game.bullets.add(Bullet(enemy.rect.center))
            game.advance(10)
            game.draw()
            self.assertEqual(enemy.hp, hp)
            if hp:
                self.assertGreater(enemy.flash, 0)
                self.assertFalse(game.effects.bursts)
        self.assertEqual(game.effects.bursts[0][2], game.score.score)
        self.assertEqual(game.score.score, 100)

    def test_damage_and_pause_leave_physics_alone(self):
        game = self.game
        pos = game.player.rect.center
        game.enemy_manager.enemies.add(BasicEnemy(pos))
        game.advance(10)
        game.draw()
        self.assertEqual(game.player.hp, 80)
        self.assertEqual(game.player.rect.center, pos)
        self.tap(pg.K_v)
        self.assertFalse(game.shake)
        game.draw()
        self.tap(pg.K_p)
        before = game.effects.damage
        game.advance(100)
        self.assertEqual(game.effects.damage, before)
        self.tap(pg.K_p)
        game.enemy_manager.enemies.add(BasicEnemy(pos))
        game.advance(10)
        self.assertLess(game.effects.damage, before)
        self.assertEqual(game.player.hp, 80)
        game.start()
        self.assertFalse(game.effects.damage or game.effects.particles)
        self.assertFalse(game.shake)
