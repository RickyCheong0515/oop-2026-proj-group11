import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from preferences import Preferences
from scores import Records


class InstalledGame(unittest.TestCase):
    def test_profile_survives_relaunch(self):
        with tempfile.TemporaryDirectory() as home, patch.dict(os.environ, LOCALAPPDATA=home), \
                patch.object(sys, "frozen", True, create=True):
            records = Records()
            self.assertEqual(records.path, Path(home, "StarDefender/data/highscore.json"))
            Preferences(records.path).save(auto=True)
            for i, manager in enumerate(records.levels.values(), 1):
                manager.add(i)
                manager.save()
            self.assertEqual([m.highscore for m in Records().levels.values()], [1, 2, 3])
            self.assertTrue(Preferences(Records().path).values["auto"])
            self.assertEqual(Records(Path(home, "custom.json")).path.name, "custom.json")
