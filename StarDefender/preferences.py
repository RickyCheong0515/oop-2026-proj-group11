"""Persist only supported switches. Invalid data never blocks startup."""
import json


class Preferences:
    defaults = dict(zh=True, sound=True, shake=True, auto=False)

    def __init__(self, score_path, window=None):
        self.path = score_path.with_name(score_path.stem + "-preferences.json")
        self.window = window
        self.failed = False
        self.values = self.defaults.copy()
        try:
            raw = (str(window.sdPrefs("")) if window is not None
                   else self.path.read_text(encoding="utf8") if self.path.exists() else "{}")
            data = json.loads(raw)
            if isinstance(data, dict):
                for key in self.values:
                    if type(data.get(key)) is bool:
                        self.values[key] = data[key]
        except (ValueError, OSError, AttributeError):
            self.failed = True

    def save(self, **values):
        self.values.update(values)
        raw = json.dumps(self.values)
        try:
            if self.window is not None:
                self.failed = str(self.window.sdPrefs(raw)) != raw
            else:
                self.path.parent.mkdir(exist_ok=True, parents=True)
                temp = self.path.with_suffix(".tmp")
                temp.write_text(raw, encoding="utf8")
                temp.replace(self.path)
                self.failed = False
        except (OSError, AttributeError):
            self.failed = True
