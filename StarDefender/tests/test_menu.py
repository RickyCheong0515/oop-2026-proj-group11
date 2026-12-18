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
