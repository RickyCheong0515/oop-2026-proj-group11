"""Optional Windows x64 build with the Zig compiler installed in this Python."""
from pathlib import Path
import subprocess
import sys
import sysconfig
import pybind11


def main():
    if sys.platform != "win32" or sysconfig.get_platform() != "win-amd64":
        raise SystemExit("For other platforms use python -m pip install ./native")
    root = Path(__file__).resolve().parents[1]
    library = Path(sys.base_prefix) / "libs" / f"python{sys.version_info.major}{sys.version_info.minor}.lib"
    extension = "_sd_collision" + sysconfig.get_config_var("EXT_SUFFIX")
    subprocess.run([
        sys.executable, "-m", "ziglang", "c++", "-std=c++17", "-O3", "-DNDEBUG",
        "-shared", "-I" + sysconfig.get_path("include"), "-I" + pybind11.get_include(),
        "native/collision.cpp", str(library), "-o", extension
    ], check=True, cwd=root)
    subprocess.run([sys.executable, "-c",
                    "import _sd_collision as m; print(m.__file__); "
                    "assert m.grid([(1,1,2,2)], [(0,0,4,4)]) == [[0]]"],
                   cwd=root, check=True)


if __name__ == "__main__":
    main()
