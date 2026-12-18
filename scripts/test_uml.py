import unittest
from generate_uml import APP, generate


class DiagramTests(unittest.TestCase):
    def test_diagrams_follow_source(self):
        self.assertEqual((APP / "docs/UML.md").read_text(encoding="utf8"), generate(),
                         "Regenerate with python scripts/generate_uml.py")
