"""Build the Pygbag website and apply responsive viewport fitting.

Usage:
    python scripts/build_web.py          # output to StarDefender/build/web
    python scripts/build_web.py --publish-docs  # also update /docs for branch Pages
"""
import argparse
import tempfile
from pathlib import Path
import shutil
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
APP = ROOT / "StarDefender"
BUILD = APP / "build" / "web"
DOCS = ROOT / "docs"
sys.path.insert(0, str(APP))
from settings import WIDTH, HEIGHT

MARKER = "star-defender-responsive"
REQUIRED = ("index.html", "favicon.png", "stardefender.apk", "stardefender.tar.gz")


def responsive_html(html):
    """Keep the intrinsic framebuffer unchanged; CSS only changes its display."""
    if f'id="{MARKER}"' in html:
        return html
    if "</head>" not in html:
        raise ValueError("Pygbag template missing </head>")
    # Pygbag 0.9.3 default template hardcodes a 16:9 runtime ratio.
    html = re.sub(r"(fb_ar\s*:\s*)[0-9.]+", lambda m: m.group(1) + str(WIDTH / HEIGHT), html, count=1)
    w_ratio = 100 * WIDTH / HEIGHT
    h_ratio = 100 * HEIGHT / WIDTH
    # Include vh fallback for older browsers and dvh for mobile browser chrome.
    css = f"""
    <style id="{MARKER}">
        html, body {{
            width: 100%; height: 100%; margin: 0 !important;
            padding: 0 !important; overflow: hidden !important;
            background: #070c1c !important;
            overscroll-behavior: none;
        }}
        #canvas {{
            position: fixed !important;
            inset: auto !important;
            top: 50% !important; left: 50% !important;
            transform: translate(-50%, -50%) !important;
            width: min(100vw, {w_ratio:.10f}vh) !important;
            height: min(100vh, {h_ratio:.10f}vw) !important;
            width: min(100vw, {w_ratio:.10f}dvh) !important;
            height: min(100dvh, {h_ratio:.10f}vw) !important;
            max-width: none !important; max-height: none !important;
            aspect-ratio: {WIDTH} / {HEIGHT} !important;
            object-fit: contain !important;
            margin: 0 !important; padding: 0 !important;
            border: 0 !important;
            background: #070c1c;
        }}
    </style>
    """
    html = re.sub(r'(?m)^[ \t]*<meta name="viewport"[^>]*>', '', html)
    css = css.rstrip() + '<meta name="viewport" content="width=device-width, initial-scale=1">'
    # The template references an absent BrowserFS bundle. This build unpacks via tarfile.
    html = re.sub(r'(?m)^[ \t]*<script src="https://pygame-web.github.io/cdn/0.9.3/+browserfs.min.js"></script>', '', html)
    controls = Path(__file__).with_name("controls.html").read_text(encoding="utf-8")
    html = html.replace("</body>", controls + "</body>", 1)
    return html.replace("</head>", css + "\n</head>", 1)


def fit_size(view_width, view_height):
    """Reference calculation for the same proportional scale that CSS uses."""
    if view_width <= 0 or view_height <= 0:
        raise ValueError("Viewport dimensions must be positive")
    scale = min(view_width / WIDTH, view_height / HEIGHT)
    return WIDTH * scale, HEIGHT * scale, scale


def validate_files(folder):
    for name in REQUIRED:
        path = folder / name
        if not path.is_file() or path.stat().st_size == 0:
            raise RuntimeError(f"Missing or empty web build file: {path}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--publish-docs", action="store_true")
    args = parser.parse_args()
    # Build from source only. Local scores and old outputs must never ship.
    with tempfile.TemporaryDirectory() as temp:
        stage = Path(temp) / APP.name
        stage.mkdir()
        for name in ("ui.ttf", "OFL.txt"):
            shutil.copy2(APP / name, stage)
        for module in APP.glob("*.py"):
            shutil.copy2(module, stage)
        subprocess.run([
            sys.executable, "-m", "pygbag", "--build",
            "--width", str(WIDTH), "--height", str(HEIGHT),
            "--title", "Star Defender", APP.name
        ], cwd=temp, check=True)
        result = stage / "build" / "web"
        validate_files(result)
        BUILD.mkdir(parents=True, exist_ok=True)
        for name in REQUIRED:
            shutil.copy2(result / name, BUILD / name)
    validate_files(BUILD)
    html = BUILD / "index.html"
    html.write_text(responsive_html(html.read_text(encoding="utf-8")), encoding="utf-8", newline="\n")
    if args.publish_docs:
        DOCS.mkdir(exist_ok=True)
        for name in REQUIRED:
            shutil.copy2(BUILD / name, DOCS / name)
        (DOCS / ".nojekyll").touch()
        validate_files(DOCS)
    print("Responsive browser build ready:", BUILD)


if __name__ == "__main__":
    main()
