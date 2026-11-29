#!/usr/bin/env python3
"""Deterministically rebuild all 52 Wave 2-4 Wizarding World Beodeul-standard sprites
from the 4 track generators and stage them into tiledata/wizarding-ogv2-v2/pieces/
and tiledata/wizarding-ogv2-v4/pieces/.
"""
from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
V2_PIECES = ROOT / "tiledata" / "wizarding-ogv2-v2" / "pieces"
V4_ROOT = ROOT / "tiledata" / "wizarding-ogv2-v4"
V4_PIECES = V4_ROOT / "pieces"


def main() -> None:
    cmds = [
        [sys.executable, str(HERE / "indoor_arch" / "build_all.py")],
        [sys.executable, str(HERE / "outdoor_nature" / "generate_outdoor_nature.py")],
        [sys.executable, str(HERE / "outdoor_structs" / "build_all.py")],
        [sys.executable, str(HERE / "buildings_and_props" / "build_outdoor_buildings.py")],
        [sys.executable, str(HERE / "buildings_and_props" / "build_indoor_props.py")],
    ]
    for cmd in cmds:
        subprocess.run(cmd, cwd=ROOT, check=True)

    V4_PIECES.mkdir(parents=True, exist_ok=True)
    tracks = ["indoor_arch", "outdoor_nature", "outdoor_structs", "buildings_and_props"]
    for tr in tracks:
        tdir = V4_ROOT / tr
        if not tdir.exists():
            continue
        for p in sorted(tdir.glob("*.png")):
            if p.name.startswith("_"):
                continue
            if p.name.startswith("wz-v2-"):
                shutil.copy2(p, V2_PIECES / p.name)
            else:
                shutil.copy2(p, V4_PIECES / p.name)
        shutil.rmtree(tdir)

    dg_full = Image.open(V4_PIECES / "door-gothic-arch.png").convert("RGBA")
    dg_full.crop((0, 16, 16, 48)).save(V2_PIECES / "wz-v2-in-door-gothic.png")
    print("Rebuilt and staged all v2-updated and v4 sprites cleanly.")


if __name__ == "__main__":
    main()
