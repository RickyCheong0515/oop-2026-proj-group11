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

    def test_escape_damage_respects_shield_and_immunity(self):
        for level, loss in zip(Difficulty, (0, 5, 10)):
            player, score = Player(), ScoreManager()
            manager = CollisionManager(difficulty=level)
            def escape():
                group = pg.sprite.Group(BasicEnemy((100, 800)))
                return manager.resolve(player, pg.sprite.Group(), group, score)
            self.assertEqual(len(escape()), int(loss > 0))
            self.assertFalse(escape())
            self.assertEqual(player.hp, 100-loss)
            self.assertEqual(score.score, 0)
            player.invulnerable = 0
            player.protect()
            self.assertFalse(escape())

    def test_direct_contact_takes_priority(self):
        player = Player()
        enemies = pg.sprite.Group(BasicEnemy((200, 800)), BasicEnemy(player.position))
        CollisionManager(difficulty=Difficulty.NORMAL).resolve(
            player, pg.sprite.Group(), enemies, ScoreManager())
        self.assertEqual(player.hp, 80)


class MenuTests(unittest.TestCase):
    def setUp(self):
        import os
        import tempfile
        from pathlib import Path
        from game import Game
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(pg.quit)
        self.game = Game(Path(folder.name) / "score.json")

    def test_select_lock_and_retry(self):
        game = self.game
        self.assertIs(game.difficulty, Difficulty.EASY)
        game.action(pg.K_LEFT)
        self.assertIs(game.difficulty, Difficulty.HARD)
        game.action(pg.K_2)
        game.action(pg.K_RETURN)
        game.action(pg.K_3)
        game.action(pg.K_p)
        game.action(pg.K_1)
        game.action(pg.K_r)
        self.assertIs(game.enemy_manager.difficulty, Difficulty.NORMAL)
        self.assertIs(game.collisions.difficulty, Difficulty.NORMAL)

    def test_card_click_and_start(self):
        from renderer import level_rect
        game = self.game
        game.draw()
        for position in (level_rect(2).center, (480, 394)):
            game.handle_event(pg.event.Event(pg.MOUSEBUTTONDOWN, button=1, pos=position))
        self.assertIs(game.collisions.difficulty, Difficulty.HARD)
        self.assertIs(game.enemy_manager.difficulty, Difficulty.HARD)

    def test_touch_selection_precedes_start_on_same_frame(self):
        from unittest.mock import Mock
        from webinput import WebInput
        from states import State
        window = Mock()
        window.sdRead.return_value = (3 << 11) | 32
        game = self.game
        game.touch = WebInput(window)
        game.frame(8, [])
        self.assertEqual(game.state, State.PLAYING)
        self.assertEqual(game.difficulty, Difficulty.HARD)
        self.assertEqual(game.collisions.difficulty, Difficulty.HARD)

    def test_game_over_changes_next_round_only(self):
        from states import State
        game = self.game
        game.start()
        game.player.take_damage(100)
        game.update(1/120)
        self.assertEqual(game.state, State.GAME_OVER)
        game.action(pg.K_3)
        game.draw()
        self.assertIs(game.enemy_manager.difficulty, Difficulty.EASY)
        game.action(pg.K_RETURN)
        self.assertIs(game.enemy_manager.difficulty, Difficulty.HARD)
        self.assertIs(game.collisions.difficulty, Difficulty.HARD)
        self.assertEqual(game.player.hp, 100)

    def test_run_from_selection_to_first_escape(self):
        from settings import HEIGHT
        from states import State
        for key, hp in ((pg.K_1, 100), (pg.K_2, 95), (pg.K_3, 90)):
            game = self.game
            game.state = State.MENU
            game.action(key)
            game.action(pg.K_RETURN)
            game.enemy_manager.enemies.add(BasicEnemy((100, HEIGHT+30)))
            game.advance(10)
            self.assertEqual(game.player.hp, hp)
            self.assertEqual(game.score.score, 0)
