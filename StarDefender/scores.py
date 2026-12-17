import json
import sys
from pathlib import Path


class ScoreManager:
    def __init__(self, path=None):
        # Browser virtual files are not durable; keep the best score for this session.
        self.web = sys.platform == 'emscripten' and path is None
        self.path = Path(path) if path is not None else Path(__file__).resolve().parent / 'data' / 'highscore.json'
        self.score = 0
        self.highscore = self.load()
        self.save_error = False

    def load(self):
        if self.web:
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

    def save(self):
        if self.web:
            return
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            temp = self.path.with_suffix('.tmp')
            temp.write_text(json.dumps({'highscore': self.highscore}, indent=2), encoding='utf-8')
            temp.replace(self.path)
            self.save_error = False
        except OSError:
            self.save_error = True
