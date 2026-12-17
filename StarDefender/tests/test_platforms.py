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
