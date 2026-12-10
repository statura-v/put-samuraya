"""Compile and run the standalone C11 exercise on the host computer."""

import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    lab = Path(__file__).resolve().parent / "07-ethernet-phy-mdio"
    compiler = os.environ.get("CC") or shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    if not compiler or not shutil.which(compiler):
        raise SystemExit("Install GCC or Clang and add it to PATH, or set CC to the compiler path.")
    with tempfile.TemporaryDirectory() as tmp:
        target = Path(tmp) / ("phy.exe" if os.name == "nt" else "phy")
        result = subprocess.run(
            [compiler, "-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror", "-Isrc",
             "src/phy_decode.c", "tests/test_phy_decode.c", "-o", target],
            cwd=lab,
        )
        if result.returncode:
            raise SystemExit(result.returncode)
        raise SystemExit(subprocess.run([target], cwd=tmp).returncode)


if __name__ == "__main__":
    main()
