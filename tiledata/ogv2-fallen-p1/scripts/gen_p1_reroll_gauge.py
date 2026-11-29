#!/usr/bin/env python3
"""Selective 1-pass reroll for fs-p1-gauge-panel.png (16x32).

Fixes v1 face pareidolia by replacing the symmetrical twin-dial layout with an
asymmetrical wall-mounted cast-iron & brass industrial gauge panel (y=3..24):
- Left / upper-center: single prominent 7x7 circular cream pressure dial gauge
  with 3/4 shaded brass bezel, scale ticks, and crisp angled red needle.
- Right: vertical cyan-glowing pressurized glass sight-tube column with raised
  brass cap and sight-ring collar.
- Below: horizontal brass manifold bar with a single small red/copper shutoff
  valve wheel and twin parallel copper pipe stubs exiting downward.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_PATH = Path(__file__).resolve().parents[1] / "pieces/fs-p1-gauge-panel.png"

TOKENS: dict[str, str] = {
    # kuro (cast-iron housing & dark outlines — ZERO #000000)
    "K0": "#14121f",
    "K1": "#201e30",
    "K2": "#2f2e42",
    "K3": "#414257",
    "K4": "#575a6c",
    # steel (3/4 top bevel & corner rivets)
    "S3": "#646874",
    "S4": "#848a92",
    "S5": "#a8aeb0",
    # yellow (brass bezel, sight collars, manifold bar)
    "B1": "#7a5420",
    "B2": "#aa8024",
    "B3": "#d4ac38",
    "B4": "#ecd060",
    "B5": "#f8eca0",
    # orange (copper valve hub & downward twin pipe stubs)
    "C1": "#783420",
    "C2": "#a85420",
    "C3": "#d07a2c",
    "C4": "#e8a448",
    "C5": "#f6cc7c",
    # cream (7x7 circular pressure dial face & ticks)
    "D2": "#ab9a78",
    "D3": "#cdbd92",
    "D4": "#e4d6a8",
    "D5": "#f2e8c4",
    "D6": "#faf3dc",
    # red (angled gauge needle & small shutoff valve wheel)
    "R1": "#641a30",
    "R2": "#8e2a30",
    "R3": "#b84434",
    "R4": "#d86a44",
    "R5": "#ee9a6a",
    # glass / teal / coolwhite (cyan-glowing pressure sight-tube)
    "G1": "#162a4a",
    "G2": "#224868",
    "G6": "#c4e0e4",
    "T1": "#144a50",
    "T2": "#20706c",
    "T3": "#3c9888",
    "T4": "#6cbca0",
    "T5": "#a4dcc0",
    "W5": "#eef2f2",
}

# 16x32 pixel grid; active wall-panel rows y=3..24, transparent y=0..2 and y=25..31.
GRID: list[str] = [
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=00
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=01
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=02
    ".. .. .. .. .. .. .. .. .. K0 K0 K0 K0 K0 .. ..",  # y=03 raised sight-cap outline
    ".. .. K0 K0 K0 K0 K0 K0 K0 K0 B5 B4 B2 K0 .. ..",  # y=04 plate top outline + brass cap
    ".. K0 S5 S4 S3 S3 S3 S3 S5 K0 B4 B3 B1 S5 K0 ..",  # y=05 3/4 steel bevel + rivets + collar
    ".. K0 K4 K2 B5 B5 B4 K1 K1 K0 G2 G6 G1 K2 K0 ..",  # y=06 dial top bezel + glass headspace
    ".. K0 K4 B5 D6 D2 D6 B3 K0 K0 T4 W5 T3 K2 K0 ..",  # y=07 dial upper face + meniscus glow
    ".. K0 B5 D6 D6 D6 R3 R4 B2 K0 T4 T5 T2 K1 K0 ..",  # y=08 dial needle tip + cyan column
    ".. K0 B4 D2 D6 R2 D5 D4 B2 K0 B4 T5 B2 K1 K0 ..",  # y=09 dial needle hub + sight guard ring
    ".. K0 B4 D5 D3 D5 D4 D2 B1 K0 T4 W5 T3 K1 K0 ..",  # y=10 dial lower face + cyan column
    ".. K0 K4 B3 D4 D4 D3 B1 K0 K0 T3 T5 T2 K1 K0 ..",  # y=11 dial lower inner + cyan column
    ".. K0 K4 K2 B2 B3 B1 K0 K1 K0 T3 T4 T1 K1 K0 ..",  # y=12 dial bottom bezel + deep teal
    ".. K0 K3 K2 K0 B4 B2 K0 K1 K0 B5 B4 B2 K1 K0 ..",  # y=13 dial brass stem + lower sight collar
    ".. K0 K3 K2 K0 B3 B1 K1 K0 K1 K0 B3 B1 K1 K0 ..",  # y=14 stems feeding manifold + valve notch
    ".. K0 K3 B5 B5 B5 B4 R4 R5 R3 B4 B5 B3 K1 K0 ..",  # y=15 horizontal brass manifold + valve top
    ".. K0 K3 B3 B3 B2 K0 R3 C5 R2 K0 B3 B2 K1 K0 ..",  # y=16 manifold bevel + red/copper valve wheel
    ".. K0 K3 K1 K1 K1 C3 R2 R1 R2 C2 K1 K1 K1 K0 ..",  # y=17 valve lower rim + copper manifold feed
    ".. K0 S5 K2 K1 K0 B5 B3 K0 B5 B3 K0 K1 S5 K0 ..",  # y=18 bottom plate rivets + brass pipe nuts
    ".. .. K0 K0 K0 K0 C5 C3 K0 C5 C3 K0 K0 K0 .. ..",  # y=19 plate bottom outline + twin copper stubs
    ".. .. .. .. .. K0 C4 C2 K0 C4 C2 K0 .. .. .. ..",  # y=20 twin copper pipe stubs
    ".. .. .. .. .. K0 B5 B2 K0 B5 B2 K0 .. .. .. ..",  # y=21 brass coupling rings
    ".. .. .. .. .. K0 C4 C2 K0 C4 C2 K0 .. .. .. ..",  # y=22 twin copper pipe stubs
    ".. .. .. .. .. K0 C3 C1 K0 C3 C1 K0 .. .. .. ..",  # y=23 twin copper pipe lower shading
    ".. .. .. .. .. .. K0 K0 .. K0 K0 .. .. .. .. ..",  # y=24 pipe stub bottom outlines
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=25
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=26
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=27
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=28
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=29
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=30
    ".. .. .. .. .. .. .. .. .. .. .. .. .. .. .. ..",  # y=31
]


def hex_to_rgba(hx: str) -> tuple[int, int, int, int]:
    h = hx.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_locked_palette() -> set[tuple[int, int, int]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int]] = set()
    for colors in data["ramps"].values():
        for hx in colors:
            r, g, b, _ = hex_to_rgba(hx)
            allowed.add((r, g, b))
    return allowed


def build_and_verify() -> None:
    assert len(GRID) == 32, f"Expected 32 rows, got {len(GRID)}"
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    for y, line in enumerate(GRID):
        cells = line.split()
        assert len(cells) == 16, f"Row {y} has {len(cells)} cols, expected 16"
        for x, tok in enumerate(cells):
            if tok == "..":
                continue
            img.putpixel((x, y), hex_to_rgba(TOKENS[tok]))

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img.save(OUT_PATH)

    # Programmatic verification on saved file
    saved = Image.open(OUT_PATH).convert("RGBA")
    allowed = load_locked_palette()
    palette_violations = 0
    alpha_violations = 0
    pure_black = 0

    for y in range(saved.height):
        for x in range(saved.width):
            r, g, b, a = saved.getpixel((x, y))
            if a not in (0, 255):
                alpha_violations += 1
            if a > 0:
                if (r, g, b) == (0, 0, 0):
                    pure_black += 1
                if (r, g, b) not in allowed:
                    palette_violations += 1

    print(
        f"path={OUT_PATH} size={saved.size} bbox={saved.getbbox()} "
        f"palette_violations={palette_violations} "
        f"alpha_violations={alpha_violations} "
        f"pure_black={pure_black}"
    )
    assert saved.size == (16, 32)
    assert palette_violations == 0
    assert alpha_violations == 0
    assert pure_black == 0


if __name__ == "__main__":
    build_and_verify()
