import json
import sys
import os
from pathlib import Path


def default_path():
    if getattr(sys, "frozen", False):
        base = Path(os.environ.get("LOCALAPPDATA") or Path.home()) / "StarDefender"
    else:
        base = Path(__file__).resolve().parent
    return base / "data" / "highscore.json"


class BrowserScores:
    """Use a per-project key and leave a working in-memory score on failure."""
    def __init__(self, window, level=None):
        self.scope = (level.name,) if level else ()
        self.window = window

    def read(self):
        result = str(self.window.sdBest(-1, *self.scope))
        if result == "unavailable":
            raise OSError("Storage unavailable")
        return max(0, int(result))

    def write(self, score):
        result = str(self.window.sdBest(score, *self.scope))
        if result == "unavailable":
            raise OSError("Storage unavailable")
        return int(result)


class ScoreManager:
    def __init__(self, path=None, browser=None):
        self.web = browser is not None or (sys.platform == 'emscripten' and path is None)
        if self.web and browser is None:
            import platform
            browser = BrowserScores(platform.window)
        self.browser = browser
        self.path = Path(path) if path is not None else default_path()
        self.score = 0
        self.save_error = False
        self.highscore = self.load()

    def load(self):
        if self.web:
            try:
                return self.browser.read()
            except (OSError, ValueError, AttributeError, TypeError):
                self.save_error = True
                return 0
        try:
            value = json.loads(self.path.read_text(encoding='utf-8')).get('highscore', 0)
            return max(0, int(value))
        except (OSError, ValueError, TypeError, AttributeError, OverflowError):
            return 0

    def reset_round(self):
        self.score = 0

    def add(self, points):
        self.score += max(0, points)
        if self.score > self.highscore:
            self.highscore = self.score
            if self.web:
                self.save()

    def save(self):
        if self.web:
            try:
                self.highscore = max(self.highscore, self.browser.write(self.highscore))
                self.save_error = False
            except (OSError, ValueError, AttributeError, TypeError):
                self.save_error = True
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix('.tmp')
            temp.write_text(json.dumps({'highscore': self.highscore}, indent=2), encoding='utf-8')
            temp.replace(self.path)
            self.save_error = False
        except OSError:
            self.save_error = True


class Records:
    """Keep pre-1.9.3 data read-only; its difficulty cannot be inferred."""
    def __init__(self, path=None, window=None):
        from difficulty import Difficulty
        if window is None and path is None and sys.platform == "emscripten":
            import platform
            window = platform.window
        legacy = ScoreManager(path, BrowserScores(window) if window is not None else None)
        self.legacy = legacy.highscore
        self.path = legacy.path
        self.levels = {}
        for level in Difficulty:
            if window is not None:
                manager = ScoreManager(browser=BrowserScores(window, level))
            else:
                file = self.path.with_name(f"{self.path.stem}-{level.name.lower()}.json")
                manager = ScoreManager(file)
            self.levels[level] = manager
