import os
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
import tempfile
import unittest
from pathlib import Path
import pygame as pg
from scores import Records
from difficulty import Difficulty


class RecordTests(unittest.TestCase):
    def test_legacy_and_independent_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "highscore.json"
            path.write_text('{"highscore": 950}')
            records = Records(path)
            for i, manager in enumerate(records.levels.values(), 1):
                manager.add(i * 100)
                manager.save()
            loaded = Records(path)
            self.assertEqual(loaded.legacy, 950)
            self.assertEqual([s.highscore for s in loaded.levels.values()], [100, 200, 300])

    def test_web_keys(self):
        class Browser:
            scores = {"": 450}
            def sdBest(self, value, level=""):
                self.scores[level] = max(value, self.scores.get(level, 0))
                return self.scores[level]
        web = Browser()
        records = Records(window=web)
        records.levels[Difficulty.HARD].add(75)
        again = Records(window=web)
        self.assertEqual(again.legacy, 450)
        self.assertEqual([s.highscore for s in again.levels.values()], [0, 0, 75])


class PreferenceTests(unittest.TestCase):
    def test_reload_and_invalid_types(self):
        from preferences import Preferences
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "save.json"
            prefs = Preferences(path)
            prefs.save(zh=False, auto=True)
            self.assertTrue(Preferences(path).values["auto"])
            prefs.path.write_text('{"auto":"no","sound":false}')
            self.assertFalse(Preferences(path).values["auto"])
            self.assertFalse(Preferences(path).values["sound"])


class MenuFlowTests(unittest.TestCase):
    def setUp(self):
        from game import Game
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.addCleanup(pg.quit)
        self.game = Game(Path(folder.name) / "highscore.json")

    def test_pause_help_back_keeps_round(self):
        from states import State
        game = self.game
        game.start()
        game.action(pg.K_p)
        timer = game.enemy_manager.spawn_timer
        game.action(pg.K_h)
        game.action(pg.K_LEFT)
        self.assertEqual(game.page, 2)
        game.advance(200)
        self.assertEqual(game.enemy_manager.spawn_timer, timer)
        game.action(pg.K_ESCAPE)
        self.assertEqual(game.state, State.PAUSED)
        game.action(pg.K_q)
        self.assertEqual(game.state, State.MENU)

    def test_settings_and_records_survive_relaunch(self):
        from game import Game
        game = self.game
        game.action(pg.K_o)
        for key in (pg.K_l, pg.K_m, pg.K_v, pg.K_b, pg.K_ESCAPE):
            game.action(key)
        for key, points in ((pg.K_1, 220), (pg.K_2, 400), (pg.K_3, 170)):
            game.action(key)
            game.start()
            game.score.add(points)
            game.action(pg.K_p)
            game.action(pg.K_q)
        loaded = Game(game.records.path)
        self.assertEqual([m.highscore for m in loaded.records.levels.values()], [220, 400, 170])
        self.assertEqual((loaded.zh, loaded.audio.muted, loaded.shake, loaded.auto),
                         (False, True, False, True))

    def test_render_every_panel_in_both_languages(self):
        from states import State
        for zh in (True, False):
            self.game.zh = zh
            for state in State:
                self.game.state = state
                for page in range(3 if state == State.HELP else 1):
                    self.game.page = page
                    self.game.draw()

    def test_settings_keys_cannot_restart_a_paused_round(self):
        from states import State
        game = self.game
        game.start()
        game.action(pg.K_p)
        game.action(pg.K_o)
        game.action(pg.K_r)
        self.assertIs(game.state, State.SETTINGS)
        game.action(pg.K_DOWN)
        game.action(pg.K_RETURN)
        self.assertTrue(game.audio.muted)
        game.action(pg.K_ESCAPE)
        self.assertIs(game.state, State.PAUSED)
