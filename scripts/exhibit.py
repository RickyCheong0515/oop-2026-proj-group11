"""Render a single offline defense page from the demonstration assets."""
import base64
from pathlib import Path
import re
import sys

import markdown
from playwright.sync_api import sync_playwright

APP = Path(__file__).resolve().parents[1] / "StarDefender"
sys.path.insert(0, str(APP))
from settings import VERSION


def encode(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")


def diagrams(source, library):
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel="chrome")
        page = browser.new_page()
        page.add_script_tag(path=str(library))
        page.evaluate("mermaid.initialize({startOnLoad:false,theme:'neutral',htmlLabels:false})")
        result = []
        for i, (title, body) in enumerate(re.findall(
                r"## ([^\n]+)\n.*?```mermaid\n(.*?)```", source, re.S)):
            svg = page.evaluate("async a => (await mermaid.render(...a)).svg", [f"fig{i}", body])
            result.append(f"<details><summary>{title}</summary><div>{svg}</div></details>")
        browser.close()
        if len(result) != 6:
            raise ValueError("Expected overview and five detail diagrams")
        return "".join(result)


def build(folder, library):
    docs = APP / "docs"
    name = f"StarDefender-v{VERSION}"
    html = Path(__file__).with_name("exhibit.html").read_text(encoding="utf8")
    text = (docs / "DEMO.md").read_text(encoding="utf8")
    # Make local source references readable even without the repository.
    notes = markdown.markdown(re.sub(r"\[([^]]+)\]\([^)]+\)", r"\1", text), extensions=["tables"])
    bench = (APP / "benchmarks/PERFORMANCE.md").read_text(encoding="utf8")
    table = markdown.markdown(bench.split("## 實測結果")[1].split("##")[0], extensions=["tables"])
    values = dict(version=VERSION, video=encode(folder / f"{name}-demo.mp4"),
                  poster=encode(docs / "laser.png"), notes=notes, table=table,
                  uml=diagrams((docs / "UML.md").read_text(encoding="utf8"), library))
    for key, value in values.items():
        html = html.replace("{{" + key + "}}", value)
    (folder / f"{name}-showcase.html").write_text(html, encoding="utf8")


if __name__ == "__main__":
    build(Path(sys.argv[1]), Path(sys.argv[2]))
