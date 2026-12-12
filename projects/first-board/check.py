"""Compile and test one local exercise. Requires Python 3.10+."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

ROOT = Path(__file__).resolve().parent


def run(cmd, tmp, required=None):
    try:
        proc = subprocess.run(cmd, cwd=tmp, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, timeout=90)
    except subprocess.TimeoutExpired:
        raise SystemExit(f"Timeout: {cmd[0]}") from None
    print(proc.stdout.decode(errors="replace").rstrip())
    if proc.returncode or (required and required not in proc.stdout.splitlines()):
        raise SystemExit("FAIL: inspect the first error above.")


def timer(tmp):
    cc = os.getenv("CC") or shutil.which("gcc") or shutil.which("clang")
    if not cc or not shutil.which(cc):
        raise SystemExit("Set CC to a GCC or Clang executable, or add it to PATH.")
    binary = tmp / ("timer.exe" if os.name == "nt" else "timer")
    run([cc, "-std=c11", "-Wall", "-Wextra", "-Werror", ROOT / "device.c",
         ROOT / "test.c", "-o", binary], tmp)
    run([binary], tmp, b"PASS timer")


def meter(tmp):
    design = [ROOT / "meter.sv", ROOT / "tb.sv"]
    if shutil.which("iverilog") and shutil.which("vvp"):
        run(["iverilog", "-g2012", "-s", "tb", "-o", "sim", *design], tmp)
        run(["vvp", "sim"], tmp, b"PASS meter")
        return
    root = os.getenv("XILINX_VIVADO")
    for args in (["xvlog", "-sv", *design], ["xelab", "work.tb", "-s", "sim"],
                 ["xsim", "sim", "-runall"]):
        name = args[0] + (".bat" if os.name == "nt" else "")
        exe = Path(root) / "bin" / name if root else shutil.which(name)
        if not exe or not Path(exe).is_file():
            raise SystemExit("Use Icarus Verilog with vvp, or set XILINX_VIVADO.")
        run([exe, *args[1:]], tmp, b"PASS meter" if args[0] == "xsim" else None)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task", choices=("c", "rtl"))
    task = parser.parse_args().task
    with tempfile.TemporaryDirectory() as work:
        (timer if task == "c" else meter)(Path(work))
