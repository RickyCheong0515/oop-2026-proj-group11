"""Run with fonttools and the upstream NotoSansTC[wght].ttf path as argument."""
from pathlib import Path
import sys
from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

# https://github.com/google/fonts/tree/main/ofl/notosanstc (SIL OFL, see StarDefender/OFL.txt)
app = Path(__file__).resolve().parents[1] / "StarDefender"
font = TTFont(sys.argv[1])
chars = set("".join(f.read_text(encoding="utf8") for f in app.glob("*.py")))
codes = set(range(32, 127)) | {ord(c) for c in chars if ord(c) > 127}
missing = codes - set(font.getBestCmap())
if missing:
    raise ValueError(f"Missing glyphs: {missing}")
subsetter = subset.Subsetter()
subsetter.populate(unicodes=codes)
subsetter.subset(font)
instantiateVariableFont(font, {"wght": 600}).save(app / "ui.ttf")
