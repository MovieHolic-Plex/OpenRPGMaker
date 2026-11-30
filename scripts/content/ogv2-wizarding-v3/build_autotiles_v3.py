#!/usr/bin/env python3
"""Deterministically synthesize the 5 Wizarding World Beodeul-standard low-contrast
47-blob + 16-body autotiles and their 288x240 assembled sample sheets from the 64x64
procedural terrain pieces produced by scripts/content/ogv2-wizarding-v3/f01..f02_*.py.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import autotile_v3 as AT  # noqa: E402

BUNDLE_DIR = ROOT / "tiledata" / "wizarding-ogv2-v3"
PIECES_DIR = BUNDLE_DIR / "pieces"
AUTOTILE_DIR = BUNDLE_DIR / "autotile"
ASSEMBLED_DIR = BUNDLE_DIR / "assembled"

AUTOTILE_SPECS: list[tuple[str, str, str, dict[str, object]]] = [
    ("black-lake", "wz-v3-ter-black-lake", "wz-v3-ter-highland-grass", {"mode": "black-lake"}),
    ("flagstone-road", "wz-v3-ter-flagstone-road", "wz-v3-ter-highland-grass", {"mode": "flagstone-road"}),
    ("snow-cobble", "wz-v3-ter-snow-cobble", "wz-v3-ter-snowfield", {"mode": "snow-cobble"}),
    ("forest-dirt", "wz-v3-ter-forest-dirt", "wz-v3-ter-highland-grass", {"mode": "forest-dirt"}),
    ("quidditch-turf", "wz-v3-ter-quidditch-turf", "wz-v3-ter-highland-grass", {"mode": "quidditch-turf"}),
]


def main() -> None:
    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="at-stage-", dir=str(BUNDLE_DIR)) as tmp_str:
        tmp = Path(tmp_str)
        st_at = tmp / "autotile"
        st_as = tmp / "assembled"
        st_at.mkdir(parents=True, exist_ok=True)
        st_as.mkdir(parents=True, exist_ok=True)

        for gid, inf, outf, cfg in AUTOTILE_SPECS:
            res = AT.synthesize_autotile_set(
                gid,
                PIECES_DIR / f"{inf}.png",
                PIECES_DIR / f"{outf}.png",
                cfg,
            )
            gdir = st_at / gid
            gdir.mkdir(parents=True, exist_ok=True)
            for m, im in res.cells.items():
                im.save(gdir / f"m{m:03d}.png")
            for idx, bim in enumerate(res.bodies_16):
                bim.save(gdir / f"b{idx:02d}.png")
            res.sample_sheet.save(st_as / f"wz-v3-at-{gid}.png")
            print(f"Synthesized wz-v3-at-{gid}: 47 shapes + 16 4x4 bodies -> 288x240 sheet")

        if AUTOTILE_DIR.exists():
            shutil.rmtree(AUTOTILE_DIR)
        if ASSEMBLED_DIR.exists():
            shutil.rmtree(ASSEMBLED_DIR)
        shutil.move(str(st_at), str(AUTOTILE_DIR))
        shutil.move(str(st_as), str(ASSEMBLED_DIR))


if __name__ == "__main__":
    main()
