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
