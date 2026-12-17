import unittest
from unittest.mock import Mock
from scores import BrowserScores, ScoreManager


class SaveTests(unittest.TestCase):
    def test_record_saved_before_exit(self):
        window = Mock()
        window.sdBest.side_effect = ["200", "350", "350"]
        store = BrowserScores(window)
        game = ScoreManager(browser=store)
        game.add(100)
        window.sdBest.assert_called_once_with(-1)
        game.add(250)
        window.sdBest.assert_called_with(350)
        self.assertEqual(ScoreManager(browser=store).highscore, 350)

    def test_blocked_storage_retains_session_record(self):
        window = Mock()
        window.sdBest.return_value = "unavailable"
        score = ScoreManager(browser=BrowserScores(window))
        score.add(250)
        score.reset_round()
        self.assertTrue(score.save_error)
        self.assertEqual(score.highscore, 250)


class InputTests(unittest.TestCase):
    def test_combined_keys_and_taps(self):
        import pygame as pg
        from controls import Keyboard
        from states import State
        from webinput import WebInput
        window = Mock()
        window.sdRead.return_value = 1 | 4 | 16 | 32 | 512
        touch = WebInput(window)
        actions, fire, blur = touch.poll(State.MENU)
        keys = Keyboard()
        keys.held.add(pg.K_d)
        keys.pointer = touch.held
        self.assertTrue(all(keys[k] for k in (pg.K_LEFT, pg.K_UP, pg.K_SPACE, pg.K_d)))
        self.assertEqual(actions, [pg.K_RETURN])
        self.assertTrue(fire)
        self.assertFalse(blur)
        keys.clear()
        self.assertFalse(keys[pg.K_LEFT])


class DisplayTests(unittest.TestCase):
    def test_unsupported_fullscreen_restores_window(self):
        from unittest.mock import patch
        import pygame as pg
        from game import Game
        from settings import WIDTH, HEIGHT
        game = Game.__new__(Game)
        game.fullscreen = False
        game.renderer = Mock()
        game.keyboard = Mock()
        game.stepper = Mock()
        surface = pg.Surface((WIDTH, HEIGHT))
        with patch("pygame.display.set_mode", side_effect=[pg.error("unsupported"), surface]):
            game.toggle_display()
        self.assertIs(game.renderer.screen, surface)
        self.assertFalse(game.fullscreen)

    def test_browser_injection_is_idempotent(self):
        import sys
        from pathlib import Path
        sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))
        self.addCleanup(sys.path.pop, 0)
        from build_web import responsive_html
        html = responsive_html('<html><head></head><body></body></html>')
        self.assertIn("window.sdRead", html)
        self.assertIn("window.sdBest", html)
        self.assertIn("window.sdCue", html)
        self.assertEqual(html, responsive_html(html))
