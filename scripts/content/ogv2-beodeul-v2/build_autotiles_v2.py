#!/usr/bin/env python3
"""Deterministically synthesize the 10 Beodeul City v2 47-blob + 16-body autotiles
and their 288x240 assembled sample sheets from the 64x64 procedural terrain pieces
produced by scripts/content/ogv2-beodeul-v2/generate_floors_v2.py.

Uses palette-faithful inner-16 synthesis (`ashlar`, `cobble`, `furrow`, `calm`)
derived directly from each `inside_64` piece's own sorted ramp so border cells
and 4x4 interior cells share identical hue and lightness.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))

import autotile_engine as AT  # noqa: E402

BUNDLE_DIR = ROOT / "tiledata" / "beodeul-ogv2-v2"
PIECES_DIR = BUNDLE_DIR / "pieces"
AUTOTILE_DIR = BUNDLE_DIR / "autotile"
ASSEMBLED_DIR = BUNDLE_DIR / "assembled"


def _beodeul_inner_16(
    src_64: Image.Image,
    palette: list[AT.Color],
    ramps: dict[str, list[AT.Color]],
    mode: str = "calm",
    seed: int = 0,
) -> Image.Image:
    """Palette-faithful 16x16 inner border texture using ONLY `palette` (from `inside_64`)."""
    flat = list(src_64.get_flattened_data() if hasattr(src_64, "get_flattened_data") else src_64.getdata())
    counts: dict[AT.Color, int] = {}
    for px in flat:
        counts[px] = counts.get(px, 0) + 1
    major = [col for col in palette if counts.get(col, 0) >= 64] or palette
    n = len(major)
    c0 = major[0]
    c1 = major[min(n - 1, 1)]
    c2 = major[min(n - 1, max(1, n // 2))]
    c3 = major[min(n - 1, max(1, n - 2))]
    c4 = major[-1]

    if mode == "ashlar":
        buf: list[AT.Color] = []
        for y in range(16):
            row = y // 8
            ry = y % 8
            jx = 5 if row == 0 else 13
            for x in range(16):
                if ry == 7 or x == jx:
                    buf.append(c0 if (x + y) % 3 != 0 else c1)
                elif ry == 0:
                    buf.append(c4 if (x + row) % 3 != 0 else c3)
                else:
                    h = AT.h32(x, y, seed + 41) % 7
                    buf.append(c3 if h in (0, 1, 2) else (c2 if h in (3, 4, 5) else c1))
        out = Image.new("RGBA", (16, 16))
        out.putdata(buf)
        return out

    if mode == "cobble":
        buf = []
        for y in range(16):
            row = y // 8
            ry = y % 8
            ox = (row * 4) % 16
            for x in range(16):
                rx = (x + ox) % 8
                if ry == 0 or rx == 0 or (ry in (1, 7) and rx in (1, 7)):
                    buf.append(c0 if (x + y + seed) % 4 != 0 else c1)
                elif ry in (1, 2) and 2 <= rx <= 5:
                    buf.append(c4 if (row + (x + ox) // 8) % 3 == 0 else c3)
                elif ry == 6:
                    buf.append(c1)
                else:
                    buf.append(c2 if (row + (x + ox) // 8) % 2 == 0 else c3)
        out = Image.new("RGBA", (16, 16))
        out.putdata(buf)
        return out

    if mode == "furrow":
        buf = []
        for y in range(16):
            ry = (y + 2) % 8
            for x in range(16):
                h = AT.h32(x, y, seed + 73) % 5
                if ry == 5:
                    buf.append(c0 if h != 0 else c1)
                elif ry in (4, 6):
                    buf.append(c1 if h < 3 else c2)
                elif ry == 2:
                    buf.append(c4 if h != 0 else c3)
                elif ry in (1, 3):
                    buf.append(c3 if h < 3 else c2)
                else:
                    buf.append(c2)
        out = Image.new("RGBA", (16, 16))
        out.putdata(buf)
        return out

    return AT._make_calm_16(src_64, palette, seed=seed)


AT._make_inner_16 = _beodeul_inner_16

AUTOTILE_SPECS: list[tuple[str, str, str, dict[str, object]]] = [
    (
        "paving-road",
        "bd-v2-ter-paving-road",
        "bd-v2-ter-meadow-grass",
        {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 0,
            "R": 3.0,
            "seed": 101,
            "in_mode": "ashlar",
            "north_face_cols": [("pavement", 3), ("flagstone", 3)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("pavement", 3),
        },
    ),
    (
        "plaza-flagstone",
        "bd-v2-ter-plaza-flagstone",
        "bd-v2-ter-meadow-grass",
        {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 0,
            "R": 2.5,
            "seed": 113,
            "in_mode": "ashlar",
            "north_face_cols": [("flagstone", 3), ("stone", 3)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("flagstone", 3),
        },
    ),
    (
        "sand-path",
        "bd-v2-ter-sand-path",
        "bd-v2-ter-meadow-grass",
        {
            "inset": {"N": 3, "E": 3, "S": 2, "W": 3},
            "amp": 2,
            "R": 4.0,
            "seed": 127,
            "in_mode": "calm",
            "north_face_cols": [("earth", 2), ("earth", 3)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("earth", 3),
        },
    ),
    (
        "farm-lane",
        "bd-v2-ter-farm-lane",
        "bd-v2-ter-meadow-grass",
        {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.5,
            "seed": 139,
            "in_mode": "calm",
            "north_face_cols": [("soil", 2), ("earth", 1)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("earth", 1),
        },
    ),
    (
        "farmland-dry",
        "bd-v2-ter-farmland-dry",
        "bd-v2-ter-meadow-grass",
        {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.0,
            "seed": 151,
            "in_mode": "furrow",
            "north_face_cols": [("soil", 2), ("cha", 3)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("soil", 2),
        },
    ),
    (
        "farmland-wet",
        "bd-v2-ter-farmland-wet",
        "bd-v2-ter-meadow-grass",
        {
            "inset": {"N": 2, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.0,
            "seed": 163,
            "in_mode": "furrow",
            "north_face_cols": [("soil", 1), ("cha", 2)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("soil", 1),
        },
    ),
    (
        "yard-cobble",
        "bd-v2-ter-yard-cobble",
        "bd-v2-ter-meadow-grass",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.5,
            "seed": 179,
            "in_mode": "cobble",
            "north_face_cols": [("stone", 2), ("pavement", 3)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("pavement", 2),
        },
    ),
    (
        "yard-dirt",
        "bd-v2-ter-yard-dirt",
        "bd-v2-ter-meadow-grass",
        {
            "inset": {"N": 3, "E": 3, "S": 2, "W": 3},
            "amp": 2,
            "R": 4.0,
            "seed": 191,
            "in_mode": "calm",
            "north_face_cols": [("cedar", 2), ("earth", 2)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("cedar", 2),
        },
    ),
    (
        "yard-flag",
        "bd-v2-ter-yard-flag",
        "bd-v2-ter-meadow-grass",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 1,
            "R": 3.0,
            "seed": 211,
            "in_mode": "ashlar",
            "north_face_cols": [("flagstone", 4), ("stone", 4)],
            "rim_light_col": ("moss", 3),
            "rim_dark_col": ("lawn", 2),
            "inner_shadow_col": ("flagstone", 4),
        },
    ),
    (
        "yard-flag-dirt",
        "bd-v2-ter-yard-flag",
        "bd-v2-ter-yard-dirt",
        {
            "inset": {"N": 3, "E": 2, "S": 2, "W": 2},
            "amp": 2,
            "R": 3.5,
            "seed": 223,
            "in_mode": "ashlar",
            "north_face_cols": [("stone", 3), ("flagstone", 4)],
            "rim_light_col": ("earth", 2),
            "rim_dark_col": ("cedar", 2),
            "inner_shadow_col": ("flagstone", 4),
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
            g_dir = st_at / gid
            g_dir.mkdir(parents=True, exist_ok=True)
            for m, cim in res.cells.items():
                cim.save(g_dir / f"m{m:03d}.png", optimize=True)
            for idx, bim in enumerate(res.bodies_16):
                bim.save(g_dir / f"b{idx:02d}.png", optimize=True)
            res.sample_sheet.save(st_as / f"bd-v2-at-{gid}.png", optimize=True)
            print(f"SYNTHESIZED bd-v2-at-{gid:18s} -> 47 canon + 16 4x4 bodies + 288x240 sample")

        if AUTOTILE_DIR.exists():
            shutil.rmtree(AUTOTILE_DIR)
        if ASSEMBLED_DIR.exists():
            shutil.rmtree(ASSEMBLED_DIR)
        shutil.move(str(st_at), str(AUTOTILE_DIR))
        shutil.move(str(st_as), str(ASSEMBLED_DIR))


if __name__ == "__main__":
    main()
