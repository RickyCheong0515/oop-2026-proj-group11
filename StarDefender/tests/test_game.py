"""Run from the project root: python -m unittest discover -s tests -v."""
import os
os.environ.setdefault('SDL_VIDEODRIVER', 'dummy')
os.environ.setdefault('SDL_AUDIODRIVER', 'dummy')
import tempfile
import unittest
from pathlib import Path

import pygame as pg
from bullet import Bullet
from controls import Keyboard
from entities import BasicEnemy, FastEnemy, Player
from game import Game, State
from managers import EnemyManager, CollisionManager, ScoreManager


class GameTests(unittest.TestCase):
    def setUp(self):
        pg.init()
        self.temp = tempfile.TemporaryDirectory()
        self.path = Path(self.temp.name) / 'highscore.json'

    def tearDown(self):
        pg.quit()
        self.temp.cleanup()

    def test_player_damage_and_invincibility(self):
        player = Player()
        self.assertTrue(player.take_damage(20))
        self.assertFalse(player.take_damage(20))
        self.assertEqual(player.hp, 80)
        player.update(1.0, pg.key.get_pressed())
        player.take_damage(100)
        self.assertEqual(player.hp, 0)

    def test_fire_cooldown(self):
        player = Player()
        shot, = player.shoot()
        self.assertIsInstance(shot, Bullet)
        self.assertEqual(player.shoot(), ())
        player.update(0.2, pg.key.get_pressed())
        shot, = player.shoot()
        self.assertIsInstance(shot, Bullet)

    def test_collision_and_score(self):
        player = Player()
        enemy = BasicEnemy((300, 250))
        enemies = pg.sprite.Group(enemy)
        score = ScoreManager(self.path)
        manager = CollisionManager()
        for _ in range(2):
            bullets = pg.sprite.Group(Bullet((300, 250)))
            manager.resolve(player, bullets, enemies, score)
            self.assertFalse(bullets)
        self.assertFalse(enemies)
        self.assertEqual(score.score, 100)
        manager.resolve(player, pg.sprite.Group(), enemies, score)
        self.assertEqual(score.score, 100)

    def test_enemy_behaviour(self):
        slow, fast = BasicEnemy((400, 200)), FastEnemy((400, 200))
        slow.update(0.2)
        fast.update(0.2)
        self.assertEqual(slow.position.x, 400)
        self.assertNotEqual(fast.position.x, 400)
        self.assertGreater(fast.position.y, slow.position.y)

    def test_wave_progression(self):
        manager = EnemyManager()
        manager.remaining = 0
        manager.update(2.1)
        self.assertEqual(manager.wave, 2)
        self.assertGreater(manager.remaining, 0)
        manager.update(0.3)
        self.assertEqual(len(manager.enemies), 1)

    def test_highscore_persistence_and_invalid_file(self):
        score = ScoreManager(self.path)
        self.assertEqual(score.highscore, 0)
        score.add(150)
        score.save()
        self.assertEqual(ScoreManager(self.path).highscore, 150)
        self.path.write_text('not json')
        self.assertEqual(ScoreManager(self.path).highscore, 0)

    def test_pause_gameover_restart_and_render(self):
        game = Game(self.path)
        game.draw()
        game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN))
        self.assertEqual(game.state, State.PLAYING)
        game.update(0.05)
        game.draw()
        game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_p))
        self.assertEqual(game.state, State.PAUSED)
        game.handle_event(pg.event.Event(pg.KEYUP, key=pg.K_p))
        timer = game.enemy_manager.spawn_timer
        game.update(2.0)
        self.assertEqual(game.enemy_manager.spawn_timer, timer)
        game.draw()
        game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_p))
        game.handle_event(pg.event.Event(pg.KEYUP, key=pg.K_RETURN))
        game.player.take_damage(100)
        game.update(0.05)
        self.assertEqual(game.state, State.GAME_OVER)
        game.draw()
        game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_RETURN))
        self.assertEqual(game.state, State.PLAYING)
        self.assertEqual(game.player.hp, 100)

    def test_physical_wasd_keydown_keyup(self):
        game = Game(self.path)
        game.start()
        for scan, axis, sign in [(26, 'y', -1), (4, 'x', -1), (22, 'y', 1), (7, 'x', 1)]:
            before = getattr(game.player.position, axis)
            # Simulate non-English input: logical key unknown, physical key intact.
            game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_UNKNOWN, scancode=scan))
            game.update(0.05)
            after = getattr(game.player.position, axis)
            self.assertGreater((after - before) * sign, 0)
            game.handle_event(pg.event.Event(pg.KEYUP, key=pg.K_UNKNOWN, scancode=scan))
            game.update(0.05)
            self.assertAlmostEqual(getattr(game.player.position, axis), after)

    def test_physical_pause_and_restart(self):
        game = Game(self.path)
        game.start()
        pause = pg.event.Event(pg.KEYDOWN, key=pg.K_UNKNOWN, scancode=19)
        game.handle_event(pause)
        self.assertEqual(game.state, State.PAUSED)
        game.handle_event(pause)  # key repeat should not toggle again
        self.assertEqual(game.state, State.PAUSED)
        game.handle_event(pg.event.Event(pg.KEYUP, key=pg.K_UNKNOWN, scancode=19))
        game.handle_event(pause)
        self.assertEqual(game.state, State.PLAYING)
        game.player.take_damage(20)
        game.score.add(200)
        game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_UNKNOWN, scancode=21))
        self.assertEqual(game.player.hp, 100)
        self.assertEqual(game.score.score, 0)
        self.assertEqual(game.score.highscore, 200)

    def test_arrows_fire_and_focus_loss(self):
        game = Game(self.path)
        game.start()
        x = game.player.position.x
        game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_RIGHT))
        game.handle_event(pg.event.Event(pg.KEYDOWN, key=pg.K_SPACE))
        game.update(0.05)
        self.assertGreater(game.player.position.x, x)
        self.assertEqual(len(game.bullets), 1)
        game.handle_event(pg.event.Event(pg.WINDOWFOCUSLOST))
        self.assertEqual(game.state, State.PAUSED)
        self.assertFalse(game.keyboard.held)

    def test_offscreen_bullet_and_enemy(self):
        bullet = Bullet((100, 2))
        bullets = pg.sprite.Group(bullet)
        bullet.update(0.2)
        self.assertFalse(bullets)
        player = Player()
        enemy = FastEnemy((200, 800))
        enemies = pg.sprite.Group(enemy)
        CollisionManager().resolve(player, bullets, enemies, ScoreManager(self.path))
        self.assertFalse(enemies)
        self.assertEqual(player.hp, 100)
        self.assertEqual(player.invulnerable, 0)


if __name__ == '__main__':
    unittest.main()
