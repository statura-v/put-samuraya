"""Compile the packet source and run its self-checking bench with Vivado XSim."""

import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
BUILD = HERE.parents[1] / "build" / "axis"
SUFFIX = ".bat" if os.name == "nt" else ""


def vivado_bin() -> Path:
    configured_root = os.getenv("XILINX_VIVADO")
    if configured_root:
        return Path(configured_root) / "bin"
    on_path = shutil.which("xvlog" + SUFFIX)
    if on_path:
        return Path(on_path).parent
    for root in (Path("C:/Xilinx_23/Vivado/2023.2"), Path("C:/Xilinx/Vivado/2023.2")):
        if (root / "bin" / ("xvlog" + SUFFIX)).is_file():
            return root / "bin"
    raise SystemExit("Set XILINX_VIVADO to the Vivado installation directory.")


def main() -> None:
    tools = vivado_bin()
    BUILD.mkdir(parents=True, exist_ok=True)
    # XSim sources this path as Tcl; backslashes would be interpreted as escapes.
    wave_script = Path(os.path.relpath(HERE / "wave.tcl", BUILD)).as_posix()
    commands = [
        ("xvlog", "-sv", HERE / "axis_packet.sv", HERE / "tb_axis_packet.sv"),
        ("xelab", "work.tb_axis_packet", "-s", "packet_sim", "-debug", "typical"),
        ("xsim", "packet_sim", "-tclbatch", wave_script),
    ]
    for name, *args in commands:
        executable = tools / (name + SUFFIX)
        if not executable.is_file():
            raise SystemExit(f"Missing simulator tool: {executable}")
        result = subprocess.run(
            [executable, *args], cwd=BUILD, stdout=subprocess.PIPE, stderr=subprocess.STDOUT
        )
        sys.stdout.buffer.write(result.stdout)
        sys.stdout.buffer.flush()
        if result.returncode:
            raise SystemExit(result.returncode)
        if name == "xsim" and b"PASS axis_packet" not in result.stdout.splitlines():
            raise SystemExit("Simulation ended before all checks passed.")
    print(f"Packet and waveform: {BUILD}")


if __name__ == "__main__":
    main()
