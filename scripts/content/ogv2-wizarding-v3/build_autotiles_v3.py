#!/usr/bin/env python3
"""Deterministically synthesize the 5 Wizarding World v3 47-blob + 16-body autotiles
and their 288x240 assembled sample sheets from the 64x64 procedural terrain pieces
produced by scripts/content/ogv2-wizarding-v3/f01..f02_*.py.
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
    (
        "black-lake",
        "wz-v3-ter-black-lake",
        "wz-v3-ter-highland-grass",
        {
            "inset": {"N": 4, "E": 3, "S": 2, "W": 3},
            "amp": 2,
            "R": 4,
            "seed": 11,
            "in_mode": "calm",
            "north_face_cols": [("soil", 1), ("soil", 2), ("flagstone", 2)],
            "rim_light_col": ("moss", 2),
            "rim_dark_col": ("lawn", 1),
            "inner_shadow_col": ("navy", 0),
        },
    ),
    (
        "flagstone-road",
        "wz-v3-ter-flagstone-road",
        "wz-v3-ter-highland-grass",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3,
            "seed": 23,
            "in_mode": "flagstone",
            "north_face_cols": [("pavement", 2), ("lane", 0)],
            "rim_light_col": ("lawn", 3),
            "rim_dark_col": ("lawn", 1),
            "inner_shadow_col": ("lane", 0),
        },
    ),
    (
        "snow-cobble",
        "wz-v3-ter-snow-cobble",
        "wz-v3-ter-snowfield",
        {
            "inset": {"N": 4, "E": 3, "S": 2, "W": 3},
            "amp": 2,
            "R": 4,
            "seed": 37,
            "in_mode": "cobble",
            "north_face_cols": [("coolwhite", 1), ("coolwhite", 2), ("coolwhite", 3)],
            "rim_light_col": ("coolwhite", 5),
            "rim_dark_col": ("coolwhite", 2),
            "inner_shadow_col": ("pavement", 2),
        },
    ),
    (
        "forest-dirt",
        "wz-v3-ter-forest-dirt",
        "wz-v3-ter-highland-grass",
        {
            "inset": {"N": 3, "E": 3, "S": 2, "W": 3},
            "amp": 2,
            "R": 4,
            "seed": 53,
            "in_mode": "calm",
            "north_face_cols": [("soil", 1), ("earth", 0)],
            "rim_light_col": ("moss", 2),
            "rim_dark_col": ("lawn", 1),
            "inner_shadow_col": ("soil", 1),
        },
    ),
    (
        "quidditch-turf",
        "wz-v3-ter-quidditch-turf",
        "wz-v3-ter-highland-grass",
        {
            "inset": {"N": 3, "E": 3, "S": 2, "W": 3},
            "amp": 0,
            "R": 4,
            "seed": 71,
            "in_mode": "calm",
            "north_face_cols": [("earth", 2), ("straw", 3)],
            "rim_light_col": ("cream", 3),
            "rim_dark_col": ("earth", 2),
            "inner_shadow_col": ("lawn", 1),
        },
    ),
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
