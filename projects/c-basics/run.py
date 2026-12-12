"""Build the C11 practice in a temporary directory, then run one group of tests."""

import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


def main():
    cc = os.environ.get("CC") or shutil.which("cc") or shutil.which("gcc") or shutil.which("clang")
    if not cc or not shutil.which(cc):
        raise SystemExit("Добавьте GCC или Clang в PATH или задайте в CC путь к компилятору.")
    with tempfile.TemporaryDirectory() as tmp:
        exe = Path(tmp) / ("practice.exe" if os.name == "nt" else "practice")
        result = subprocess.run(
            [cc, "-std=c11", "-Wall", "-Wextra", "-Wpedantic", "-Werror",
             "practice.c", "test.c", "-o", exe],
            cwd=Path(__file__).resolve().parent,
        )
        if result.returncode:
            raise SystemExit(result.returncode)
        raise SystemExit(subprocess.run([exe, *sys.argv[1:]], cwd=tmp).returncode)


if __name__ == "__main__":
    main()
