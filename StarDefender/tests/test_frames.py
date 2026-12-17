import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import tempfile
import unittest
from pathlib import Path
import pygame as pg
from game import Game, State
from test_timing import intervals


class FrameTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.addCleanup(pg.quit)
        self.game = Game(Path(tmp.name) / "score.json")
        self.game.start()

    def test_motion_and_fire_at_different_render_rates(self):
        game = self.game
        for fps in (10, 15, 30, 60, 120, 144, 240):
            with self.subTest(fps=fps):
                game.start()
                game.keyboard.held.update((pg.K_RIGHT, pg.K_SPACE))
                game.enemy_manager.spawn_timer = 5
                x = game.player.position.x
                for ms in intervals(fps):
                    game.advance(ms)
                self.assertAlmostEqual(game.player.position.x - x, 330)
                self.assertAlmostEqual(game.enemy_manager.spawn_timer, 4)
                self.assertEqual(len(game.bullets), 5)

    def test_focus_and_resume(self):
        game = self.game
        game.advance(8)
        game.frame(5000, [pg.event.Event(pg.WINDOWFOCUSLOST)])
        self.assertEqual(game.state, State.PAUSED)
        game.frame(5000, [pg.event.Event(pg.KEYDOWN, key=pg.K_p)])
        self.assertEqual(game.state, State.PLAYING)
        self.assertEqual(game.stepper.remainder, 0)
        self.assertEqual(game.enemy_manager.spawn_timer, 0.75)

    def test_restart_discards_previous_frame(self):
        game = self.game
        game.advance(80)
        game.frame(1000, [pg.event.Event(pg.KEYDOWN, key=pg.K_r)])
        self.assertEqual(game.enemy_manager.spawn_timer, 0.75)

    def test_quit_stops_processing_events(self):
        game = self.game
        game.frame(100, [pg.event.Event(pg.QUIT), pg.event.Event(pg.KEYDOWN, key=pg.K_p)])
        self.assertFalse(game.running)
        self.assertEqual(game.state, State.PLAYING)

    def test_tap_between_ticks_fires_once(self):
        game = self.game
        game.frame(3, [pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE)])
        game.frame(3, [pg.event.Event(pg.KEYUP, key=pg.K_SPACE)])
        self.assertFalse(game.bullets)
        game.frame(3, [])
        game.advance(200)
        self.assertEqual(len(game.bullets), 1)

    def test_focus_loss_cancels_buffered_shot(self):
        game = self.game
        game.frame(3, [pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE)])
        game.frame(3, [pg.event.Event(pg.WINDOWFOCUSLOST)])
        game.frame(3, [pg.event.Event(pg.KEYDOWN, key=pg.K_p)])
        game.advance(20)
        self.assertFalse(game.bullets)

    def test_stalled_frame_cannot_skip_enemy_or_score_twice(self):
        from bullet import Bullet
        from entities import FastEnemy
        game = self.game
        enemy = FastEnemy((480, 200), wave=20)
        game.enemy_manager.enemies.add(enemy)
        game.bullets.add(Bullet((480, 290)), Bullet((480, 290)))
        game.advance(200)
        self.assertFalse(enemy.alive())
        self.assertEqual(game.score.score, enemy.points)
        self.assertEqual(len(game.bullets), 1)
