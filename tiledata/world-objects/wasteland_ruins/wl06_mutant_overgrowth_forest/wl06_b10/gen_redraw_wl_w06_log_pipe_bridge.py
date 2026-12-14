#!/usr/bin/env python3
"""Blank-slate fresh 3/4 redraw of wl-w06-log-pipe-bridge (80x32 px = 5x2 tiles).

Sculpture:
- East-west walkable 3/4 bridge spanning 80x32:
  1. Rear thick cylindrical 3/4 rusted steel pipe (y=2..12) with sunlit top highlight,
     wrapped multi-step rust patches, 3 curved bolted flange rings, and 3/4 oval
     hollow end openings on both left and right ends.
  2. Wide 12px-deep (y=12..23) sunlit horizontal 3/4 flattened split-log walkway
     top plane laid east-to-west in front of the pipe, with staggered D-cut log ends
     resting on left/right concrete approach slabs, flat steel binding straps that
     bend 90 deg down over a crisp 1px front bevel (y=23) onto a 3px shaded vertical
     bark front face (y=24..26).
  3. Left and right beveled 3/4 mossy concrete abutment blocks (x=2..18, x=61..77)
     with stepped 2-5px wasteland moss clusters, diagonal steel under-arch braces,
     and 2px opaque grounded contact shadows (y=29..30).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image


ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/wasteland-ruins.json"
OUT_PATH = (
    ROOT
    / "tiledata/world-objects/wasteland_ruins/wl06_mutant_overgrowth_forest/wl06_b10/pieces/wl-w06-log-pipe-bridge.png"
)

W, H = 80, 32


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def load_palette() -> set[tuple[int, int, int, int]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    allowed: set[tuple[int, int, int, int]] = set()
    for colors in data["ramps"].values():
        for c in colors:
            if c.lower() != "#000000":
                allowed.add(hex_to_rgba(c))
    return allowed


# Palette constants (100% locked to wasteland-ruins.json, zero #000000)
INK_DARK = hex_to_rgba("#101722")
INK_SHDW = hex_to_rgba("#161d26")
INK_MID = hex_to_rgba("#1f2734")
INK_SOFT = hex_to_rgba("#2f3845")

# Steel ramp (pipe, flanges, straps, under-braces)
ST_0 = hex_to_rgba("#151f2a")
ST_1 = hex_to_rgba("#29333e")
ST_2 = hex_to_rgba("#424c57")
ST_3 = hex_to_rgba("#606a74")
ST_4 = hex_to_rgba("#818b95")
ST_5 = hex_to_rgba("#a4aeb8")
ST_6 = hex_to_rgba("#c9d2dc")
ST_HI = hex_to_rgba("#dbe3eb")

# Rust / oxidized metal ramp (aka + cha)
RS_0 = hex_to_rgba("#4a1c34")
RS_1 = hex_to_rgba("#6e2a36")
RS_2 = hex_to_rgba("#8e3c38")
RS_3 = hex_to_rgba("#ac5640")
RS_4 = hex_to_rgba("#c87850")
RS_5 = hex_to_rgba("#e0a070")

# Concrete ramp (abutment piers & approach slabs)
CN_0 = hex_to_rgba("#313a45")
CN_1 = hex_to_rgba("#49525d")
CN_2 = hex_to_rgba("#666f7a")
CN_3 = hex_to_rgba("#858e98")
CN_4 = hex_to_rgba("#a4acb6")
CN_5 = hex_to_rgba("#c1c9d3")

# Timber / flattened log walkway ramp (warm sunlit bleached deck vs dark bark front)
WD_0 = hex_to_rgba("#1e161d")
WD_1 = hex_to_rgba("#31242b")
WD_2 = hex_to_rgba("#44242f")
WD_3 = hex_to_rgba("#6c3c3d")
WD_4 = hex_to_rgba("#965d55")
WD_5 = hex_to_rgba("#bb8370")
WD_6 = hex_to_rgba("#d3aa8e")
WD_7 = hex_to_rgba("#e4cfb3")
WD_GOLD = hex_to_rgba("#d0a068")
WD_BARK = hex_to_rgba("#5a2e33")

# Mutant forest moss ramp (midori)
MS_0 = hex_to_rgba("#1c3638")
MS_1 = hex_to_rgba("#2a4e48")
MS_2 = hex_to_rgba("#3d6a5a")
MS_3 = hex_to_rgba("#588868")
MS_4 = hex_to_rgba("#7ea67e")
MS_5 = hex_to_rgba("#a8c49a")


def fill_rect(
    px: list[list[tuple[int, int, int, int]]],
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    for y in range(max(0, y0), min(H, y1 + 1)):
        for x in range(max(0, x0), min(W, x1 + 1)):
            px[y][x] = color


def set_span(
    px: list[list[tuple[int, int, int, int]]],
    y: int,
    x0: int,
    x1: int,
    color: tuple[int, int, int, int],
) -> None:
    if 0 <= y < H:
        for x in range(max(0, x0), min(W, x1 + 1)):
            px[y][x] = color


def build_sprite() -> Image.Image:
    px: list[list[tuple[int, int, int, int]]] = [
        [(0, 0, 0, 0) for _ in range(W)] for _ in range(H)
    ]

    # =========================================================================
    # 1. GROUNDED SHADOW & LOWER CONCRETE ABUTMENT PIERS (LEFT & RIGHT BANKS)
    # =========================================================================
    # Left concrete pier grounded 2px shadow (x=2..19, y=29..30)
    set_span(px, 29, 2, 19, INK_DARK)
    set_span(px, 30, 3, 18, INK_SHDW)

    # Right concrete pier grounded 2px shadow (x=60..77, y=29..30)
    set_span(px, 29, 60, 77, INK_DARK)
    set_span(px, 30, 61, 76, INK_SHDW)

    # Left concrete abutment block lower masonry & wingwall (x=2..18, y=10..28)
    # Rear pipe saddle block (x=7..15, y=9..12)
    fill_rect(px, 7, 10, 15, 12, CN_2)
    set_span(px, 10, 7, 14, CN_4)

    # Left approach top plane (x=2..12, y=12..23) - 3/4 horizontal concrete slab
    fill_rect(px, 3, 12, 12, 23, CN_3)
    # Stepped chamfer on far-left edge (x=2, y=13..23) so silhouette isn't boxy
    fill_rect(px, 2, 13, 2, 22, CN_4)
    # Open top-left lit bevel of left concrete approach pad
    set_span(px, 12, 3, 11, CN_5)
    set_span(px, 13, 3, 9, CN_5)
    fill_rect(px, 3, 14, 10, 19, CN_4)  # sunlit walkable concrete slab top
    # Concrete slab joints / weathered patches (2-4px clusters)
    set_span(px, 16, 4, 6, CN_3)
    set_span(px, 17, 4, 6, CN_3)
    set_span(px, 20, 5, 9, CN_2)
    # Front parapet curb bevel on left abutment (y=23, x=2..10)
    set_span(px, 23, 2, 9, CN_5)
    set_span(px, 23, 10, 17, CN_4)

    # Left concrete abutment vertical front wall (x=2..18, y=24..28)
    fill_rect(px, 2, 24, 17, 25, CN_2)
    fill_rect(px, 2, 26, 17, 27, CN_1)
    set_span(px, 28, 2, 18, CN_0)
    # Left bevel highlight & right inner arch shadow of left pier
    fill_rect(px, 2, 24, 3, 26, CN_3)
    fill_rect(px, 16, 24, 18, 28, CN_0)
    fill_rect(px, 18, 25, 18, 28, INK_MID)
    # Formwork / masonry seam on left pier front (2px wide stepped crack)
    fill_rect(px, 9, 25, 10, 27, CN_0)

    # Right concrete abutment block (x=61..77, y=10..28)
    # Rear pipe saddle block (x=64..72, y=10..12)
    fill_rect(px, 64, 10, 72, 12, CN_2)
    set_span(px, 10, 65, 72, CN_4)

    # Right approach top plane (x=67..77, y=12..23) - 3/4 horizontal concrete slab
    fill_rect(px, 67, 12, 76, 23, CN_3)
    fill_rect(px, 77, 13, 77, 22, CN_2)
    set_span(px, 12, 68, 75, CN_5)
    set_span(px, 13, 69, 75, CN_4)
    fill_rect(px, 69, 14, 75, 19, CN_4)  # sunlit walkable concrete slab top
    set_span(px, 17, 72, 75, CN_3)
    set_span(px, 18, 72, 75, CN_3)
    set_span(px, 21, 70, 74, CN_2)
    # Front parapet curb bevel on right abutment (y=23)
    set_span(px, 23, 62, 69, CN_4)
    set_span(px, 23, 70, 76, CN_5)

    # Right concrete abutment vertical front wall (x=61..77, y=24..28)
    fill_rect(px, 62, 24, 77, 25, CN_2)
    fill_rect(px, 62, 26, 77, 27, CN_1)
    set_span(px, 28, 61, 77, CN_0)
    # Inner arch shadow on left side of right pier & dark right contour
    fill_rect(px, 61, 25, 62, 28, INK_MID)
    fill_rect(px, 63, 24, 64, 27, CN_1)
    fill_rect(px, 76, 25, 77, 28, CN_0)
    fill_rect(px, 69, 25, 70, 27, CN_0)

    # =========================================================================
    # 2. UNDER-BRIDGE SUPPORT GIRDER & DIAGONAL KNEE BRACES (y=26..28)
    # =========================================================================
    # Continuous recessed steel support stringer beam under the log span (x=18..61, y=27)
    set_span(px, 27, 18, 61, ST_1)
    # Diagonal steel knee-brace on left arch (x=19..24, y=27..28)
    set_span(px, 27, 19, 23, ST_2)
    set_span(px, 28, 19, 21, ST_0)

    # Diagonal steel knee-brace on right arch (x=55..60, y=27..28)
    set_span(px, 27, 56, 60, ST_2)
    set_span(px, 28, 58, 60, ST_0)

    # Two transverse cross-beam sleeper ends poking out under the logs
    for sx in (26, 50):
        fill_rect(px, sx, 26, sx + 3, 27, ST_2)
        set_span(px, 27, sx, sx + 2, ST_3)
        set_span(px, 28, sx, sx + 3, ST_0)

    # =========================================================================
    # 3. THICK CYLINDRICAL 3/4 RUSTED STEEL PIPE (x=1..78, y=2..11)
    # =========================================================================
    # Main horizontal cylinder barrel (x=5..74, y=2..11)
    set_span(px, 2, 5, 74, ST_2)   # open top sel-out (tinted gunmetal, not ink)
    set_span(px, 3, 5, 74, ST_4)   # upper foreshortened cylinder slope
    set_span(px, 4, 5, 74, ST_6)   # sunlit top highlight band (row 1)
    set_span(px, 5, 5, 74, ST_5)   # sunlit top highlight band (row 2)
    set_span(px, 6, 5, 74, ST_4)   # mid steel cylinder body
    set_span(px, 7, 5, 74, ST_3)   # lower-mid steel
    set_span(px, 8, 5, 74, ST_2)   # cylinder shadow turn
    set_span(px, 9, 5, 74, ST_1)   # deep cylinder core shadow
    set_span(px, 10, 5, 74, ST_0)  # underside occlusion crease
    set_span(px, 11, 6, 73, INK_DARK)

    # Extra bright specular streaks on sunlit pipe top (3-6px clusters)
    for hx0, hx1 in ((10, 15), (26, 31), (45, 52), (65, 70)):
        set_span(px, 4, hx0, hx1, ST_HI)

    # Wrapped 3D rust patches (value-matched to cylinder normal: light top -> dark bottom)
    # Rust patch 1 (left-mid, x=15..20)
    set_span(px, 3, 16, 19, RS_4)
    set_span(px, 4, 15, 20, RS_5)
    set_span(px, 5, 15, 20, RS_4)
    set_span(px, 6, 16, 21, RS_3)
    set_span(px, 7, 16, 20, RS_2)
    set_span(px, 8, 17, 19, RS_1)

    # Rust patch 2 (center, x=32..38)
    set_span(px, 2, 33, 36, RS_2)
    set_span(px, 3, 32, 37, RS_4)
    set_span(px, 4, 31, 37, RS_5)
    set_span(px, 5, 31, 38, RS_4)
    set_span(px, 6, 32, 39, RS_3)
    set_span(px, 7, 33, 39, RS_2)
    set_span(px, 8, 34, 38, RS_1)
    set_span(px, 9, 34, 37, RS_0)

    # Rust patch 3 (right-mid, x=59..64)
    set_span(px, 4, 59, 63, RS_5)
    set_span(px, 5, 59, 64, RS_4)
    set_span(px, 6, 58, 64, RS_3)
    set_span(px, 7, 58, 63, RS_2)
    set_span(px, 8, 59, 62, RS_1)
    set_span(px, 9, 60, 62, RS_0)

    # 3 Curved Bolted Flange Rings (protruding 1px at y=1..11, curved 1px in 3/4)
    for fx in (22, 40, 55):
        # Top & bottom cap of collar (fx..fx+2)
        set_span(px, 1, fx, fx + 1, ST_4)
        px[1][fx + 2] = ST_2
        set_span(px, 2, fx, fx + 1, ST_6)
        px[2][fx + 2] = ST_1
        # Curved mid-section shifted 1px left (fx-1..fx+1) to show 3/4 cylinder wrap
        for fy, c_lit, c_body in (
            (3, ST_HI, ST_5),
            (4, ST_HI, ST_6),
            (5, ST_6, ST_5),
            (6, ST_5, ST_4),
            (7, ST_5, ST_3),
            (8, ST_4, ST_2),
            (9, ST_3, ST_1),
        ):
            px[fy][fx - 1] = c_lit
            px[fy][fx] = c_body
            px[fy][fx + 1] = ST_2 if fy < 7 else ST_1
            px[fy][fx + 2] = ST_0  # crisp flange seam shadow
        # Bottom collar curve back to fx..fx+2
        set_span(px, 10, fx, fx + 1, ST_1)
        px[10][fx + 2] = ST_0
        set_span(px, 11, fx, fx + 2, INK_DARK)
        # Distinct 2px bolt-head + recess clusters on flange collar
        set_span(px, 3, fx - 1, fx, ST_HI)
        set_span(px, 4, fx, fx + 1, ST_3)
        set_span(px, 7, fx - 1, fx, ST_6)
        set_span(px, 8, fx, fx + 1, ST_1)

    # Left 3/4 Oval Hollow End Opening (x=1..6, y=2..11)
    # True rounded 3/4 elliptical pipe collar + rounded hollow dark oval cavity
    px[2][1] = (0, 0, 0, 0)
    px[3][1] = (0, 0, 0, 0)
    px[10][1] = (0, 0, 0, 0)
    px[11][1] = (0, 0, 0, 0)
    set_span(px, 2, 2, 5, ST_4)
    set_span(px, 3, 2, 6, ST_5)
    for ry in range(4, 10):
        px[ry][1] = ST_5 if ry < 7 else ST_3
        px[ry][6] = ST_3 if ry < 7 else ST_1
    set_span(px, 10, 2, 6, ST_2)
    set_span(px, 11, 2, 5, ST_0)
    # Rounded 3/4 oval hollow interior (x=3..4 at y=4,9; x=2..5 at y=5..8)
    fill_rect(px, 2, 4, 5, 9, ST_3)
    set_span(px, 4, 3, 4, INK_DARK)
    fill_rect(px, 2, 5, 5, 6, INK_DARK)
    fill_rect(px, 2, 7, 5, 8, ST_0)
    set_span(px, 8, 3, 4, ST_1)
    set_span(px, 9, 3, 4, ST_2)  # inner lower concave pipe floor catching sky light
    px[9][2] = ST_2
    px[9][5] = ST_1

    # Right 3/4 Oval Hollow End Opening (x=73..78, y=2..11) - rounded 3/4 elliptical mouth
    px[2][77] = (0, 0, 0, 0)
    px[2][78] = (0, 0, 0, 0)
    px[3][78] = (0, 0, 0, 0)
    px[10][78] = (0, 0, 0, 0)
    px[11][78] = (0, 0, 0, 0)
    set_span(px, 2, 73, 76, ST_3)
    set_span(px, 3, 73, 77, ST_5)
    for ry in range(4, 10):
        px[ry][73] = ST_5 if ry < 7 else ST_3
        px[ry][78] = ST_2 if ry < 7 else ST_0
    set_span(px, 10, 73, 77, ST_1)
    set_span(px, 11, 74, 77, ST_0)
    # Rounded 3/4 oval hollow interior (x=75..76 at y=4,9; x=74..77 at y=5..8)
    fill_rect(px, 74, 4, 77, 9, ST_2)
    set_span(px, 4, 75, 76, INK_DARK)
    fill_rect(px, 74, 5, 77, 6, INK_DARK)
    fill_rect(px, 74, 7, 77, 8, ST_0)
    set_span(px, 8, 75, 76, ST_1)
    set_span(px, 9, 75, 76, ST_2)  # inner lower steel wall bounce light
    px[9][74] = ST_2
    px[9][77] = ST_1

    # =========================================================================
    # 4. WIDE 12px-DEEP SUNLIT HORIZONTAL 3/4 FLATTENED LOG WALKWAY (y=12..23)
    #    + 3px VERTICAL SHADED BARK FRONT FACE (y=24..26)
    # =========================================================================
    # Three wide flattened logs laid horizontally EAST-TO-WEST (x=10..69):
    #   Log A (rear):   y=12..15 (4px deep)
    #   Log B (center): y=16..19 (4px deep)
    #   Log C (front):  y=20..23 (4px deep, with y=23 crisp sunlit 45-deg front bevel)
    # Together y=12..23 = 12px-deep horizontal sunlit walkable deck!

    # Log A (rear horizontal flattened log, y=12..15, x=11..68)
    set_span(px, 12, 11, 68, WD_4)  # subtle contact shadow directly in front of pipe
    set_span(px, 13, 10, 69, WD_6)  # sunlit flat-hewn top surface
    set_span(px, 14, 10, 69, WD_6)
    set_span(px, 15, 10, 69, WD_5)  # gentle bevel toward longitudinal seam
    # Horizontal wood grain highlights & shallow seam clusters (3-7px wide, zero 1px noise)
    for gx0, gx1 in ((15, 22), (31, 39), (46, 50), (56, 63)):
        set_span(px, 13, gx0, gx1, WD_7)
    for sx0, sx1 in ((13, 19), (23, 26), (34, 42), (46, 49), (56, 65)):
        set_span(px, 15, sx0, sx1, WD_4)

    # Log B (center horizontal flattened log - main worn footpath, y=16..19, x=9..70)
    set_span(px, 16, 9, 70, WD_7)   # bright sunlit upper-edge bevel of center log
    set_span(px, 17, 9, 70, WD_6)   # broad sunlit walkable center plane
    set_span(px, 18, 9, 70, WD_7)   # worn bright footpath highlight running east-west!
    set_span(px, 19, 9, 70, WD_5)   # gentle bevel toward front-log seam
    # Warm golden-timber grain clusters along center log
    for gx0, gx1 in ((14, 18), (33, 38), (57, 62)):
        set_span(px, 17, gx0, gx1, WD_GOLD)
    for sx0, sx1 in ((12, 17), (21, 25), (32, 39), (43, 49), (55, 64)):
        set_span(px, 19, sx0, sx1, WD_4)
    # Staggered log butt-joint on center log at x=44..45 with small flat splice plate
    fill_rect(px, 44, 16, 45, 19, WD_3)
    fill_rect(px, 42, 17, 47, 18, ST_4)
    set_span(px, 17, 42, 44, ST_5)

    # Log C (front horizontal flattened log, y=20..23, x=10..69)
    set_span(px, 20, 10, 69, WD_7)  # sunlit top bevel of front log
    set_span(px, 21, 10, 69, WD_6)  # broad horizontal top surface
    set_span(px, 22, 10, 69, WD_5)  # warm mid-light timber plane
    set_span(px, 23, 10, 69, WD_7)  # CRISP 1px 45-DEG FRONT BEVEL LIP before drop-off!
    for gx0, gx1 in ((16, 23), (38, 46), (56, 63)):
        set_span(px, 21, gx0, gx1, WD_7)
    # Staggered log butt-joint on front log at x=35..36
    fill_rect(px, 35, 20, 36, 22, WD_3)

    # Staggered D-shaped cut log end-grain steps resting on left & right concrete slabs
    # Left log ends (x=9..11) casting 1px step shadow onto concrete pad
    fill_rect(px, 10, 13, 10, 15, WD_3)
    fill_rect(px, 9, 16, 9, 19, WD_3)
    fill_rect(px, 10, 20, 10, 23, WD_3)
    fill_rect(px, 8, 17, 8, 19, CN_2)  # contact shadow on left concrete slab
    # Right log ends (x=69..70)
    fill_rect(px, 69, 13, 69, 15, WD_3)
    fill_rect(px, 70, 16, 70, 19, WD_3)
    fill_rect(px, 69, 20, 69, 23, WD_3)
    fill_rect(px, 71, 17, 71, 19, CN_2)  # contact shadow on right concrete slab

    # Shaded Vertical 3/4 Front Bark / Timber Face of the Log Deck (x=10..69, y=24..26)
    set_span(px, 24, 10, 69, WD_3)  # upper vertical front lip under y=23 bright bevel
    set_span(px, 25, 10, 69, WD_2)  # shaded rounded bark front face
    set_span(px, 26, 11, 68, WD_0)  # deep underside timber contour
    # Bark texture clusters on vertical front face (3-6px horizontal clusters)
    for bx0, bx1 in ((14, 18), (22, 25), (33, 38), (44, 48), (56, 61)):
        set_span(px, 24, bx0, bx1, WD_BARK)
        set_span(px, 25, bx0, bx1, WD_1)

    # =========================================================================
    # 5. FLAT STEEL BINDING STRAPS (HORIZONTAL ON DECK y=12..23 -> 90° VERTICAL y=24..26)
    # =========================================================================
    # These two straps clamp the log deck to the steel pipe and visually prove the
    # 90-degree plane break between horizontal top deck (y=12..23) and vertical face (y=24..26)!
    for bx in (27, 51):
        # Bracket tie back to lower pipe wall (y=10..11)
        fill_rect(px, bx, 10, bx + 2, 11, ST_2)
        # Flat horizontal strap across the 12px sunlit log deck (y=12..22)
        fill_rect(px, bx, 12, bx + 1, 22, ST_5)
        fill_rect(px, bx + 2, 12, bx + 2, 22, ST_3)
        # Rivet highlights on horizontal strap (2x1 clusters)
        set_span(px, 14, bx, bx + 1, ST_6)
        set_span(px, 18, bx, bx + 1, ST_6)
        set_span(px, 21, bx, bx + 1, ST_6)
        # Bright 90-degree bend corner at front bevel (y=23)
        set_span(px, 23, bx, bx + 1, ST_HI)
        px[23][bx + 2] = ST_4
        # Vertical downward strap face in shadow (y=24..26)
        fill_rect(px, bx, 24, bx + 1, 25, ST_2)
        fill_rect(px, bx + 2, 24, bx + 2, 25, ST_1)
        set_span(px, 26, bx, bx + 2, ST_0)

    # =========================================================================
    # 6. STEPPED 2-5px WASTELAND MOSS CLUSTERS ON CONCRETE ABUTMENTS & CREVICES
    # =========================================================================
    # Left concrete abutment moss patch (creeping over rear corner & front pier wall)
    set_span(px, 11, 5, 9, MS_4)
    set_span(px, 12, 4, 10, MS_5)
    set_span(px, 13, 4, 8, MS_4)
    set_span(px, 14, 5, 7, MS_3)
    # Left front curb & hanging pier moss
    set_span(px, 22, 4, 7, MS_4)
    set_span(px, 23, 4, 8, MS_3)
    set_span(px, 24, 5, 8, MS_2)
    set_span(px, 25, 5, 7, MS_1)

    # Right concrete abutment moss patch
    set_span(px, 11, 70, 74, MS_4)
    set_span(px, 12, 69, 75, MS_5)
    set_span(px, 13, 70, 75, MS_4)
    set_span(px, 14, 71, 74, MS_3)
    # Right front curb & hanging pier moss
    set_span(px, 22, 71, 75, MS_4)
    set_span(px, 23, 70, 75, MS_3)
    set_span(px, 24, 71, 74, MS_2)
    set_span(px, 25, 72, 74, MS_1)

    # Small moss tuft tucked in damp pipe-to-log crevice mid-right (x=61..64, y=12..13)
    set_span(px, 12, 61, 64, MS_3)
    set_span(px, 13, 62, 64, MS_4)

    # Validate 100% palette compliance & zero pure black before saving
    allowed = load_palette()
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    out_pixels = []
    for y in range(H):
        for x in range(W):
            c = px[y][x]
            if c[3] == 0:
                out_pixels.append((0, 0, 0, 0))
            else:
                assert c[3] == 255, f"Non-binary alpha at ({x},{y}): {c}"
                assert c[:3] != (0, 0, 0), f"Pure black at ({x},{y})"
                assert c in allowed, f"Off-palette color at ({x},{y}): {c}"
                out_pixels.append(c)
    img.putdata(out_pixels)
    return img


def main() -> None:
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    img = build_sprite()
    img.save(OUT_PATH, format="PNG")
    print(f"Wrote {OUT_PATH} ({img.size[0]}x{img.size[1]})")


if __name__ == "__main__":
    main()
