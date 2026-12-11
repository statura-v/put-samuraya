"""Check the example kit without starting Vivado, building or programming a device."""

import argparse
import json
from pathlib import Path
import xml.etree.ElementTree as ET


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path, help="directory containing 1_led_flash")
    args = parser.parse_args()
    manifest = json.loads(Path(__file__).with_name("kit.json").read_text(encoding="utf-8"))
    errors = []
    projects = 0
    for folder, files in manifest.items():
        for name in files:
            path = args.folder / folder / name
            if not path.is_file():
                errors.append(f"Missing: {folder}/{name}")
            elif path.stat().st_size == 0:
                errors.append(f"Empty: {folder}/{name}")
            elif path.suffix == ".xpr":
                try:
                    part = ET.parse(path).find(".//Option[@Name='Part']")
                    actual = part.get("Val") if part is not None else None
                    if actual != "xc7z100ffg900-2":
                        errors.append(f"{folder}/{name}: unexpected part {actual}")
                    projects += 1
                except (ET.ParseError, OSError) as exc:
                    errors.append(f"{folder}/{name}: {exc}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"PASS: {len(manifest)} example folders, {projects} Vivado projects. Checked file presence, size and part only.")


if __name__ == "__main__":
    main()
