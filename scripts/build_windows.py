"""Build a self-contained Windows x64 game and test before packaging."""
import argparse
import shutil
import subprocess
import sys
import sysconfig
import tempfile
from importlib.metadata import distribution
from pathlib import Path

HERE = Path(__file__).resolve().parent
APP = HERE.parent / "StarDefender"
sys.path.insert(0, str(APP))
from settings import VERSION


def build(output, compiler):
    if sysconfig.get_platform() != "win-amd64":
        raise SystemExit("Use x64 Python on Windows")
    output.mkdir(exist_ok=True, parents=True)
    name = f"StarDefender-v{VERSION}-win64"
    with tempfile.TemporaryDirectory() as stage:
        root = Path(stage)
        subprocess.run([
            sys.executable, "-m", "PyInstaller", "--windowed", "--onedir",
            "--name", "StarDefender", "--paths", str(APP), "--log-level", "WARN",
            "--specpath", stage, "--distpath", stage, "--workpath", str(root / "build"),
            "--add-data", f"{APP / 'ui.ttf'}:.", "--hidden-import", "_sd_collision",
            str(HERE / "windows_entry.py")
        ], check=True)
        folder = root / "StarDefender"
        for path in [APP / "OFL.txt", HERE / "LGPL.txt", HERE / "NOTICE.txt"]:
            shutil.copy2(path, folder)
        shutil.copy2(Path(sys.base_prefix) / "LICENSE.txt", folder / "PYTHON-LICENSE.txt")
        dist = distribution("pybind11")
        license_file = next(f for f in dist.files if f.name == "LICENSE")
        shutil.copy2(dist.locate_file(license_file), folder / "PYBIND11-LICENSE.txt")
        subprocess.run([str(folder / "StarDefender.exe"), "--smoke-test", "--native"],
                       cwd=root, check=True, timeout=30)
        shutil.make_archive(str(output / name), "zip", root, folder.name)
        if compiler:
            subprocess.run([compiler, "/Q", f"/DGameDir={folder}", f"/DVersion={VERSION}",
                            f"/O{output}", f"/F{name}-setup", str(HERE / "windows.iss")],
                           check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--iscc", help="Inno Setup compiler path to also create the installer")
    args = parser.parse_args()
    build(args.output.resolve(), args.iscc)
