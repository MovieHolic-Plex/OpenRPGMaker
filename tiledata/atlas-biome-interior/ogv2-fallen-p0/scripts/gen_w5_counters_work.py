#!/usr/bin/env python3
"""
1-Pass pixel art generator for Fallen Star (atlas_biome_interior P0 remake) — Wave 5:
Counters, Lectern, and Craftsman Workbenches.

Generates 6 locked-palette 1x RGBA PNGs into ../pieces/:
  - fs-p0-lectern.png      (16x32)
  - fs-p0-counter-3x1.png  (48x32)
  - fs-p0-counter-4x1.png  (64x32)
  - fs-p0-work-2x1.png     (32x16)
  - fs-p0-work-3x1.png     (48x16)
  - fs-p0-work-3x2.png     (48x32)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parents[1] / "pieces"


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps_rgba: dict[str, list[tuple[int, int, int, int]]] = {}
    valid_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols = [hex_to_rgba(c) for c in hex_list]
        ramps_rgba[name] = cols
        for r, g, b, _ in cols:
            valid_rgb.add((r, g, b))
    return ramps_rgba, valid_rgb


def put(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def gen_lectern(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """16x32 carved wooden observatory/chapel lectern."""
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    wood = R["wood"]
    dw = R["darkwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    yellow = R["yellow"]
    red = R["red"]

    # --- Angled 3/4 wooden bookstand top (y=8..20) ---
    # y=8: upper carved rim outline
    hline(img, 2, 13, 8, wood[0])

    # y=9: carved oak top rail with tiny brass chapel medallion inlay
    put(img, 1, 9, wood[0])
    hline(img, 2, 4, 9, cedar[6])
    hline(img, 5, 6, 9, cedar[5])
    put(img, 7, 9, yellow[4])
    put(img, 8, 9, yellow[3])
    hline(img, 9, 11, 9, cedar[5])
    hline(img, 12, 13, 9, cedar[4])
    put(img, 14, 9, wood[0])

    # y=10..15: sloped wooden board framing an open cream parchment tome
    for y in range(10, 16):
        put(img, 1, y, wood[0])
        put(img, 14, y, wood[0] if y < 12 else dw[0])
        put(img, 2, y, cedar[5] if y < 14 else cedar[4])
        put(img, 13, y, wood[5] if y < 13 else wood[4])

        # Open pages: left page (x=3..6), spine gutter (x=7..8), right page (x=9..12)
        left_bg = cream[6] if y < 14 else cream[5]
        right_bg = cream[5] if y < 14 else cream[4]
        hline(img, 3, 6, y, left_bg)
        put(img, 7, y, cream[2] if y > 10 else cream[3])
        put(img, 8, y, cream[3] if y > 10 else cream[4])
        hline(img, 9, 12, y, right_bg)

    # Illuminated rubric & subtle ink text lines on pages
    put(img, 4, 11, red[3])  # illuminated rubric initial
    put(img, 5, 11, cream[2])
    put(img, 6, 11, cream[2])

    put(img, 4, 13, cream[2])
    put(img, 5, 13, cream[1])
    put(img, 6, 13, cream[2])

    put(img, 4, 15, cream[2])
    put(img, 5, 15, cream[2])

    hline(img, 9, 11, 11, cream[2])
    put(img, 9, 13, cream[2])
    put(img, 10, 13, cream[1])
    put(img, 11, 13, cream[2])
    hline(img, 9, 10, 15, cream[2])

    # Crimson bookmark ribbon emerging from spine/right page bottom
    put(img, 8, 14, red[2])
    put(img, 8, 15, red[3])

    # y=16: page-block fore-edge thickness + ribbon draping down
    put(img, 1, 16, wood[0])
    put(img, 2, 16, cedar[4])
    hline(img, 3, 6, 16, cream[3])
    put(img, 7, 16, wood[2])
    put(img, 8, 16, red[3])
    put(img, 9, 16, dw[2])
    hline(img, 10, 12, 16, cream[2])
    put(img, 13, 16, wood[3])
    put(img, 14, 16, dw[0])

    # y=17: raised wooden book-stop ledge with brass corner caps
    put(img, 1, 17, wood[0])
    put(img, 2, 17, yellow[4])
    hline(img, 3, 4, 17, cedar[6])
    hline(img, 5, 7, 17, cedar[5])
    put(img, 8, 17, red[4])  # ribbon crest catching light over lip
    put(img, 9, 17, wood[3])
    put(img, 10, 17, cedar[4])
    put(img, 11, 17, wood[5])
    put(img, 12, 17, wood[4])
    put(img, 13, 17, yellow[2])
    put(img, 14, 17, dw[0])

    # y=18: carved fluted frieze + crimson bookmark tail tip
    put(img, 1, 18, wood[0])
    for x, c in [
        (2, wood[4]), (3, wood[3]), (4, wood[5]), (5, wood[3]), (6, wood[5]), (7, wood[3]),
        (8, red[2]), (9, dw[2]), (10, wood[4]), (11, wood[3]), (12, wood[2]), (13, wood[2]),
    ]:
        put(img, x, 18, c)
    put(img, 14, 18, dw[0])

    # y=19: lower moulded cornice of bookstand
    put(img, 1, 19, dw[0])
    for x, c in [
        (2, wood[3]), (3, wood[4]), (4, wood[4]), (5, wood[3]), (6, wood[3]), (7, wood[3]),
        (8, wood[2]), (9, wood[2]), (10, wood[2]), (11, wood[1]), (12, wood[1]), (13, dw[2]),
    ]:
        put(img, x, 19, c)
    put(img, 14, 19, dw[0])

    # y=20: underside bevel & cast overhang shadow
    hline(img, 2, 4, 20, dw[0])
    hline(img, 5, 10, 20, wood[0])
    hline(img, 11, 13, 20, dw[0])

    # --- Turned wooden pedestal column (y=21..25) ---
    # y=21: shadowed neck under desk
    for x, c in [(5, dw[0]), (6, wood[2]), (7, wood[3]), (8, wood[2]), (9, wood[1]), (10, dw[0])]:
        put(img, x, 21, c)

    # y=22: lathe-turned decorative torus ring (x=4..11)
    for x, c in [
        (4, wood[0]), (5, cedar[5]), (6, cedar[6]), (7, cedar[5]),
        (8, wood[5]), (9, wood[3]), (10, wood[2]), (11, dw[0]),
    ]:
        put(img, x, 22, c)

    # y=23..24: cylindrical turned shaft (x=5..10)
    for x, c in [(5, wood[0]), (6, cedar[4]), (7, wood[5]), (8, wood[4]), (9, wood[2]), (10, dw[0])]:
        put(img, x, 23, c)
    for x, c in [(5, wood[0]), (6, cedar[4]), (7, wood[5]), (8, wood[3]), (9, wood[1]), (10, dw[0])]:
        put(img, x, 24, c)

    # y=25: lower turned collar ring (x=4..11)
    for x, c in [
        (4, wood[0]), (5, wood[5]), (6, cedar[5]), (7, wood[5]),
        (8, wood[4]), (9, wood[2]), (10, dw[2]), (11, dw[0]),
    ]:
        put(img, x, 25, c)

    # --- Stepped octagonal base (y=26..31) ---
    # y=26: upper octagonal step (x=3..12)
    for x, c in [
        (3, wood[0]), (4, cedar[5]), (5, cedar[5]), (6, cedar[4]), (7, cedar[4]),
        (8, cedar[4]), (9, wood[4]), (10, wood[4]), (11, wood[2]), (12, dw[0]),
    ]:
        put(img, x, 26, c)

    # y=27: main octagonal plinth top chamfer (x=2..13)
    put(img, 2, 27, wood[0])
    hline(img, 3, 4, 27, cedar[6])
    hline(img, 5, 9, 27, cedar[5])
    put(img, 10, 27, wood[4])
    hline(img, 11, 12, 27, wood[3])
    put(img, 13, 27, dw[0])

    # y=28..29: 3-faceted octagonal vertical faces
    for y, left_c, front_c, right_c in [
        (28, cedar[4], wood[4], wood[1]),
        (29, wood[5], wood[3], dw[3]),
    ]:
        put(img, 2, y, dw[0])
        hline(img, 3, 4, y, left_c)
        put(img, 5, y, wood[3])
        hline(img, 6, 9, y, front_c)
        put(img, 10, y, wood[2])
        hline(img, 11, 12, y, right_c)
        put(img, 13, y, dw[0])
    # Subtle warm front highlight on central facet
    hline(img, 7, 8, 28, cedar[4])

    # y=30: base foot moulding (x=2..13)
    put(img, 2, 30, dw[0])
    hline(img, 3, 5, 30, wood[3])
    hline(img, 6, 9, 30, wood[2])
    hline(img, 10, 12, 30, dw[2])
    put(img, 13, 30, dw[0])

    # y=31: grounded octagonal bottom outline (x=3..12)
    hline(img, 3, 12, 31, dw[0])

    return img


def gen_counter(R: dict[str, list[tuple[int, int, int, int]]], tiles_w: int) -> Image.Image:
    """Cohesive medieval shop/tavern/inn oak counter family (3x1 = 48x32, 4x1 = 64x32)."""
    w = tiles_w * 16
    h = 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = R["wood"]
    dw = R["darkwood"]
    cedar = R["cedar"]
    cha = R["cha"]
    cream = R["cream"]
    yellow = R["yellow"]

    # --- Polished warm oak top surface (y=8..18, 11px total depth) ---
    # y=8: back outline
    hline(img, 1, w - 2, 8, wood[0])
    put(img, 0, 8, dw[0])
    put(img, w - 1, 8, dw[0])

    # y=9: back bevel rim highlight
    put(img, 0, 9, wood[0])
    put(img, w - 1, 9, dw[0])
    for x in range(1, w - 1):
        put(img, x, 9, cream[5] if (x % 16) in (3, 4, 5, 6) else cedar[6])

    # y=10..15: 3 horizontal polished oak planks (clean, flat, prop-friendly)
    joints_by_plank = {
        0: [19, 41, 55],
        1: [9, 31, 49],
        2: [23, 43],
    }
    for y in range(10, 16):
        plank_idx = (y - 10) // 2
        is_seam_row = ((y - 10) % 2 == 1) and (y < 15)
        put(img, 0, y, wood[0])
        put(img, w - 1, y, dw[0])
        put(img, 1, y, cedar[6])
        put(img, w - 2, y, wood[5])

        for x in range(2, w - 2):
            sheen = ((x + y * 2) % 22) in (4, 5, 6, 7)
            if is_seam_row:
                # Subtle plank joint seam with soft polished breaks
                col = cedar[4] if (x % 11 in (0, 1)) else cha[5]
            else:
                col = cedar[6] if sheen else cedar[5]
                if not sheen and ((x * 3 + y * 5) % 13 == 0):
                    col = cedar[4]
            put(img, x, y, col)

        # Staggered vertical plank butt-joints
        for jx in joints_by_plank[plank_idx]:
            if 3 <= jx <= w - 5:
                put(img, jx, y, wood[4])
                put(img, jx + 1, y, cedar[6])

    # y=16: bright front bullnose bevel lip
    put(img, 0, 16, wood[0])
    put(img, w - 1, 16, dw[0])
    for x in range(1, w - 1):
        put(img, x, 16, cream[5] if (x % 16) in range(3, 12) else cedar[6])
    for jx in joints_by_plank[2]:
        if 3 <= jx <= w - 4:
            put(img, jx, 16, cedar[5])

    # y=17: front thickness of overhanging oak slab
    put(img, 0, 17, dw[0])
    put(img, w - 1, 17, dw[0])
    put(img, 1, 17, cedar[5])
    for x in range(2, w - 2):
        put(img, x, 17, cha[5] if ((x // 8) % 2 == 0) else wood[5])
    put(img, w - 2, 17, wood[3])

    # y=18: slab underside edge
    put(img, 0, 18, dw[0])
    put(img, w - 1, 18, dw[0])
    hline(img, 1, w - 2, 18, wood[1])

    # --- Cast shadow under overhang (y=19) ---
    put(img, 0, 19, dw[0])
    put(img, w - 1, 19, dw[0])
    hline(img, 1, w - 2, 19, dw[1])
    for i in range(tiles_w):
        bx = i * 16
        hline(img, bx + 2, bx + 13, 19, dw[0])

    # --- Front face with N framed recessed wainscoting panels (y=20..28) ---
    # y=20: upper horizontal cabinet rail
    put(img, 0, 20, dw[0])
    put(img, w - 1, 20, dw[0])
    hline(img, 1, w - 2, 20, wood[4])
    for i in range(tiles_w):
        bx = i * 16
        put(img, bx + 1, 20, wood[5])

    # y=21..27: modular 16px wainscoting bays
    for y in range(21, 28):
        for i in range(tiles_w):
            bx = i * 16
            # Left stile of bay
            put(img, bx + 0, y, dw[0] if i == 0 else dw[2])
            put(img, bx + 1, y, wood[5])
            # Right stile of bay
            put(img, bx + 14, y, wood[3])
            put(img, bx + 15, y, dw[0] if i == tiles_w - 1 else dw[1])

            # Recessed wainscoting frame (bx+2..bx+13, y=21..27)
            if y == 21:
                hline(img, bx + 2, bx + 12, y, dw[1])
                put(img, bx + 13, y, dw[2])
            elif y == 27:
                put(img, bx + 2, y, wood[2])
                hline(img, bx + 3, bx + 12, y, cedar[4])
                put(img, bx + 13, y, wood[5])
            else:
                put(img, bx + 2, y, dw[2])
                put(img, bx + 13, y, wood[5])
                # Inner fielded oak panel (bx+3..bx+12, y=22..26)
                if y == 22:
                    hline(img, bx + 3, bx + 12, y, wood[5])
                elif y == 23:
                    hline(img, bx + 3, bx + 12, y, wood[4])
                    hline(img, bx + 5, bx + 7, y, wood[5])
                elif y == 24:
                    hline(img, bx + 3, bx + 12, y, wood[4])
                    hline(img, bx + 8, bx + 10, y, wood[3])
                elif y == 25:
                    hline(img, bx + 3, bx + 12, y, wood[3])
                    hline(img, bx + 4, bx + 6, y, wood[4])
                elif y == 26:
                    hline(img, bx + 3, bx + 12, y, wood[2])

    # Brass corner rivets on each panel
    for i in range(tiles_w):
        bx = i * 16
        put(img, bx + 3, 22, yellow[4])
        put(img, bx + 12, 22, yellow[3])
        put(img, bx + 3, 26, yellow[3])
        put(img, bx + 12, 26, yellow[2])

    # y=28: lower horizontal cabinet rail
    put(img, 0, 28, dw[0])
    put(img, w - 1, 28, dw[0])
    hline(img, 1, w - 2, 28, wood[3])
    for i in range(tiles_w):
        bx = i * 16
        put(img, bx + 1, 28, wood[4])

    # --- Sturdy darkwood kick-plinth at bottom (y=29..31) ---
    put(img, 0, 29, dw[0])
    put(img, w - 1, 29, dw[0])
    hline(img, 1, w - 2, 29, dw[1])

    put(img, 0, 30, dw[0])
    put(img, w - 1, 30, dw[0])
    hline(img, 1, w - 2, 30, dw[3])
    # Subtle plinth blocks aligned under vertical stiles
    hline(img, 1, 2, 30, dw[4])
    hline(img, w - 3, w - 2, 30, dw[4])
    for i in range(tiles_w - 1):
        sx = (i + 1) * 16
        hline(img, sx - 1, sx + 1, 30, dw[4])

    hline(img, 0, w - 1, 31, dw[0])
    return img


def draw_front_vise(
    img: Image.Image,
    R: dict[str, list[tuple[int, int, int, int]]],
    vx: int,
    vy: int,
) -> None:
    """Compact carpenter's front-corner vise jaw & steel screw (7x4 footprint)."""
    wood = R["wood"]
    dw = R["darkwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    fw = R["floorwood"]
    steel = R["steel"]

    # Top of wooden vise jaw
    put(img, vx, vy, wood[1])
    hline(img, vx + 1, vx + 3, vy, cream[5])
    hline(img, vx + 4, vx + 5, vy, cedar[6])
    put(img, vx + 6, vy, wood[1])

    # Upper jaw face + twin steel guide pins
    put(img, vx, vy + 1, wood[0])
    put(img, vx + 1, vy + 1, steel[4])
    hline(img, vx + 2, vx + 4, vy + 1, fw[5])
    put(img, vx + 5, vy + 1, steel[4])
    put(img, vx + 6, vy + 1, dw[0])

    # Lower jaw face + central steel screw hub
    put(img, vx, vy + 2, dw[0])
    hline(img, vx + 1, vx + 5, vy + 2, fw[4])
    put(img, vx + 3, vy + 2, steel[5])
    put(img, vx + 6, vy + 2, dw[0])

    # Jaw bottom + tiny wooden screw knob
    hline(img, vx + 1, vx + 5, vy + 3, dw[0])
    put(img, vx + 3, vy + 3, cedar[5])


def gen_workbench_1h(R: dict[str, list[tuple[int, int, int, int]]], tiles_w: int) -> Image.Image:
    """Cohesive 1-tile-tall craftsman timber workbench family (2x1 = 32x16, 3x1 = 48x16)."""
    w = tiles_w * 16
    h = 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = R["wood"]
    dw = R["darkwood"]
    cedar = R["cedar"]
    cream = R["cream"]
    fw = R["floorwood"]
    steel = R["steel"]

    # --- Thick laminated butcher-block pale-oak/cedar top (y=1..9) ---
    # y=1: back outline
    hline(img, 1, w - 2, 1, wood[0])
    put(img, 0, 1, dw[0])
    put(img, w - 1, 1, dw[0])

    # y=2: bright back bevel
    put(img, 0, 2, wood[0])
    put(img, w - 1, 2, dw[0])
    for x in range(1, w - 1):
        put(img, x, 2, cream[5] if (x % 14 < 8) else cedar[6])

    # y=3..6: laminated horizontal butcher-block strips + breadboard end-cleats
    right_cleat_x = (w - 6) if (tiles_w == 2) else (w - 4)
    strip_joints = {
        3: [14, 31],
        4: [21, 38],
        5: [10, 24, 35],
        6: [18, 30],
    }
    for y in range(3, 7):
        put(img, 0, y, wood[0])
        put(img, w - 1, y, dw[0])

        # Left breadboard cleat
        put(img, 1, y, cream[5])
        put(img, 2, y, cedar[6])
        put(img, 3, y, wood[4] if y in (3, 6) else cedar[4])

        # Laminated strips
        for x in range(4, right_cleat_x):
            if y == 3:
                col = cream[4] if ((x // 5) % 2 == 0) else cedar[6]
            elif y == 4:
                col = cedar[4] if (x % 6 == 0) else cedar[5]
            elif y == 5:
                col = cream[5] if ((x + 2) % 9 < 3) else cedar[6]
            else:
                col = cedar[5] if ((x // 4) % 2 == 0) else fw[5]
            put(img, x, y, col)

        for jx in strip_joints[y]:
            if 5 <= jx <= right_cleat_x - 2:
                put(img, jx, y, cedar[3])
                put(img, jx + 1, y, cream[5])

        if tiles_w == 2:
            # Right breadboard cleat + tiny wooden end-vise detail (x=26..31)
            put(img, 26, y, wood[4] if y in (3, 6) else cedar[4])
            put(img, 27, y, cedar[5])
            put(img, 28, y, fw[5])
            # 1px vise clamping gap with steel screw rod at y=5
            put(img, 29, y, steel[4] if y == 5 else wood[2])
            # Wooden end-vise jaw block
            put(img, 30, y, cream[5] if y == 3 else cedar[6])
            put(img, 31, y, dw[0])
        else:
            # Standard right breadboard cleat for 3x1
            put(img, w - 4, y, wood[4] if y in (3, 6) else cedar[4])
            put(img, w - 3, y, cedar[5])
            put(img, w - 2, y, fw[5])

    # Subtle flat square bench-dog peg holes along y=6
    dog_xs = [7, 15, 22] if tiles_w == 2 else [7, 16, 25, 34]
    for dx in dog_xs:
        put(img, dx, 6, wood[2])
        put(img, dx + 1, 6, cream[5])

    # y=7: bright front bevel lip
    put(img, 0, 7, wood[0])
    put(img, w - 1, 7, dw[0])
    for x in range(1, w - 1):
        put(img, x, 7, cream[5] if (x % 12 < 7) else cedar[6])
    if tiles_w == 2:
        put(img, 29, 7, wood[3])  # end-vise jaw separation notch

    # y=8..9: thick butcher-block front edge
    put(img, 0, 8, dw[0])
    put(img, w - 1, 8, dw[0])
    for x in range(1, w - 1):
        put(img, x, 8, fw[4] if (x % 6 == 0) else (fw[5] if (x % 2 == 0) else cedar[5]))
    if tiles_w == 2:
        put(img, 29, 8, wood[1])
        put(img, 30, 8, fw[4])

    put(img, 0, 9, dw[0])
    put(img, w - 1, 9, dw[0])
    hline(img, 1, w - 2, 9, wood[1])

    # --- Heavy timber apron, stout legs & lower stretcher rail (y=10..15) ---
    # y=10..11: heavy mortised timber apron across x=1..w-2
    put(img, 1, 10, dw[0])
    put(img, w - 2, 10, dw[0])
    for x in range(2, w - 2):
        put(img, x, 10, fw[3] if (x % 4 != 0) else wood[4])
    hline(img, 1, w - 2, 11, dw[0])

    # Tenon pegs on apron above legs
    peg_xs = [3, w - 4] + ([23] if tiles_w == 3 else [])
    for px in peg_xs:
        put(img, px, 10, cedar[6])

    # Lower stretcher rail (y=13..14) spanning between legs (y=12 & y=15 left open!)
    for x in range(5, w - 5):
        put(img, x, 13, wood[4])
        put(img, x, 14, dw[0])
    # Cast shadow at stretcher ends adjacent to legs
    put(img, 6, 13, wood[2])
    put(img, w - 7, 13, wood[2])
    if tiles_w == 3:
        put(img, 21, 13, wood[2])
        put(img, 26, 13, wood[2])

    # Stout corner legs (5px wide: x=1..5 and x=w-6..w-2) from y=11..15
    for lx in (1, w - 6):
        for y in range(11, 15):
            put(img, lx + 0, y, dw[0])
            put(img, lx + 1, y, cedar[5])
            put(img, lx + 2, y, fw[4])
            put(img, lx + 3, y, wood[3])
            put(img, lx + 4, y, dw[0])
        hline(img, lx, lx + 4, 15, dw[0])

    # Central brace leg on 3x1 (4px wide: x=22..25)
    if tiles_w == 3:
        for y in range(11, 15):
            put(img, 22, y, dw[0])
            put(img, 23, y, cedar[5])
            put(img, 24, y, wood[3])
            put(img, 25, y, dw[0])
        hline(img, 22, 25, 15, dw[0])

        # Subtle carpenter's vise on front-right corner
        draw_front_vise(img, R, 34, 8)

    return img


def gen_workbench_3x2(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """48x32 large 3x2 workshop table/workbench matching the craftsman workbench family."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = R["wood"]
    dw = R["darkwood"]
    cedar = R["cedar"]
    cha = R["cha"]
    cream = R["cream"]
    fw = R["floorwood"]
    steel = R["steel"]
    yellow = R["yellow"]

    # --- Wide 3/4 laminated plank top (y=1..21, 21px vertical depth) ---
    # y=1: back outline
    hline(img, 1, w - 2, 1, wood[0])
    put(img, 0, 1, dw[0])
    put(img, w - 1, 1, dw[0])

    # y=2: back rim top highlight
    put(img, 0, 2, wood[0])
    put(img, w - 1, 2, dw[0])
    for x in range(1, w - 1):
        put(img, x, 2, cream[5] if (x % 16 < 10) else cedar[6])

    # Left & right full-depth breadboard end-cleats (y=3..18)
    for y in range(3, 19):
        put(img, 0, y, wood[0])
        put(img, w - 1, y, dw[0])
        dowel = y in (4, 9, 13, 17)
        # Left cleat (x=1..3)
        put(img, 1, y, cream[5])
        put(img, 2, y, cedar[6])
        put(img, 3, y, wood[4] if dowel else cedar[4])
        # Right cleat (x=44..46)
        put(img, 44, y, wood[4] if dowel else cedar[4])
        put(img, 45, y, cedar[5])
        put(img, 46, y, fw[5])

    # y=3..5: Recessed back tool-tray trough (x=4..43, completely flush/recessed)
    hline(img, 4, 43, 3, wood[2])
    put(img, 4, 3, wood[1])
    put(img, 24, 3, cedar[4])  # center tray divider
    put(img, 25, 3, wood[1])

    for x in range(4, 44):
        put(img, x, 4, wood[3] if (x % 3 != 0) else cha[3])
    put(img, 24, 4, cedar[4])
    # Tiny recessed chisel & brass rule glints resting inside trough
    put(img, 9, 4, steel[4])
    put(img, 10, 4, steel[5])
    hline(img, 11, 13, 4, fw[4])
    hline(img, 30, 33, 4, yellow[3])
    put(img, 31, 4, yellow[4])

    # Trough south step-up catch-light back onto main plank plane
    hline(img, 4, 43, 5, cream[5])

    # y=6..18: Wide usable laminated pale-oak/cedar butcher-block surface
    seam_rows = {8, 11, 14}
    band_joints = {
        0: [18, 35],  # y=6..8
        1: [11, 28],  # y=9..11
        2: [21, 38],  # y=12..14
        3: [14, 31],  # y=15..18
    }
    for y in range(6, 19):
        if y <= 8:
            band = 0
        elif y <= 11:
            band = 1
        elif y <= 14:
            band = 2
        else:
            band = 3

        for x in range(4, 44):
            if y in seam_rows:
                col = cedar[5] if ((x + y) % 9 in (0, 1)) else cedar[4]
            else:
                if band == 0:
                    col = cream[4] if ((x + y) % 11 < 5) else cedar[6]
                elif band == 1:
                    col = cedar[6] if ((x * 2 + y) % 10 < 4) else cedar[5]
                elif band == 2:
                    col = cream[5] if ((x + y * 3) % 14 in (2, 3, 4)) else cedar[6]
                else:
                    col = cedar[5] if ((x + y) % 8 < 4) else fw[5]
                # Subtle fine horizontal woodgrain whisper
                if ((x + y * 7) % 19 == 0) and (x not in (4, 43)):
                    col = cha[6]
            put(img, x, y, col)

        for jx in band_joints[band]:
            put(img, jx, y, cedar[3])
            put(img, jx + 1, y, cream[5])

    # Subtle 1px square bench-dog peg holes along y=17
    for dx in (7, 16, 25, 34):
        put(img, dx, 17, wood[2])
        put(img, dx + 1, 17, cream[5])

    # y=19: bright front bevel lip
    put(img, 0, 19, wood[0])
    put(img, w - 1, 19, dw[0])
    for x in range(1, w - 1):
        put(img, x, 19, cream[5] if (x % 14 < 9) else cedar[6])

    # y=20..21: thick laminated butcher-block front slab edge
    put(img, 0, 20, dw[0])
    put(img, w - 1, 20, dw[0])
    for x in range(1, w - 1):
        put(img, x, 20, fw[4] if (x % 6 == 0) else (fw[5] if (x % 2 == 0) else cedar[5]))

    put(img, 0, 21, dw[0])
    put(img, w - 1, 21, dw[0])
    for x in range(1, w - 1):
        put(img, x, 21, fw[3] if (x % 3 != 0) else wood[4])

    # --- Heavy apron, corner vise, thick square legs & lower storage shelf (y=22..31) ---
    # y=22: overhang cast shadow
    put(img, 1, 22, dw[0])
    put(img, w - 2, 22, dw[0])
    hline(img, 2, w - 3, 22, dw[1])

    # y=23..24: heavy mortised timber apron
    for y, base_c in [(23, fw[3]), (24, wood[3])]:
        put(img, 1, y, dw[0])
        put(img, w - 2, y, dw[0])
        hline(img, 2, w - 3, y, base_c)
    # Wooden mortise tenon pegs
    for px in (3, 4, 23, 24, 43, 44):
        put(img, px, 23, cedar[6])

    # y=25: apron bottom outline
    hline(img, 1, w - 2, 25, dw[0])

    # Lower storage shelf & deep shadow underneath (x=7..40, y=26..29)
    hline(img, 7, 40, 26, dw[1])
    for x in range(7, 41):
        # y=27: recessed slatted storage shelf shadow plane
        put(img, x, 27, dw[1] if (x % 5 == 0) else (dw[2] if x in (7, 8, 39, 40) else wood[2]))
        # y=28: lit front rail of lower storage shelf
        put(img, x, 28, wood[2] if (x in (7, 8, 39, 40) or x % 5 == 0) else wood[4])
    hline(img, 7, 40, 29, dw[0])

    # Recessed center support post under shelf cavity (x=22..25, y=26..29)
    for y in range(26, 29):
        put(img, 22, y, dw[0])
        put(img, 23, y, wood[3])
        put(img, 24, y, wood[2])
        put(img, 25, y, dw[0])

    # Thick 6px square corner legs (x=1..6 and x=41..46, y=25..31; y=30..31 open floor between legs)
    for lx in (1, 41):
        for y in range(25, 31):
            put(img, lx + 0, y, dw[0])
            put(img, lx + 1, y, cedar[5])
            put(img, lx + 2, y, fw[4])
            put(img, lx + 3, y, wood[5])
            put(img, lx + 4, y, wood[3])
            put(img, lx + 5, y, dw[0])
        hline(img, lx, lx + 5, 31, dw[0])

    # Matching front-right corner carpenter's vise
    draw_front_vise(img, R, 33, 20)

    return img


def verify_png(path: Path, expected_size: tuple[int, int], valid_rgb: set[tuple[int, int, int]]) -> dict[str, int]:
    img = Image.open(path).convert("RGBA")
    if img.size != expected_size:
        raise AssertionError(f"{path.name}: expected size {expected_size}, got {img.size}")

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for r, g, b, a in img.getdata():
        if a not in (0, 255):
            alpha_violations += 1
        if a > 0:
            opaque_pixels += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in valid_rgb:
                palette_violations += 1

    if palette_violations != 0 or alpha_violations != 0 or pure_black != 0:
        raise AssertionError(
            f"{path.name} failed QA: pv={palette_violations}, av={alpha_violations}, pb={pure_black}"
        )

    return {
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, valid_rgb = load_palette()

    targets: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fs-p0-lectern.png", (16, 32), gen_lectern(ramps)),
        ("fs-p0-counter-3x1.png", (48, 32), gen_counter(ramps, 3)),
        ("fs-p0-counter-4x1.png", (64, 32), gen_counter(ramps, 4)),
        ("fs-p0-work-2x1.png", (32, 16), gen_workbench_1h(ramps, 2)),
        ("fs-p0-work-3x1.png", (48, 16), gen_workbench_1h(ramps, 3)),
        ("fs-p0-work-3x2.png", (48, 32), gen_workbench_3x2(ramps)),
    ]

    for filename, expected_size, image in targets:
        out_path = OUT_DIR / filename
        image.save(out_path, format="PNG")
        stats = verify_png(out_path, expected_size, valid_rgb)
        print(
            f"OK {filename:22s} size={expected_size[0]:2d}x{expected_size[1]:2d} "
            f"opaque={stats['opaque_pixels']:4d} "
            f"pv={stats['palette_violations']} av={stats['alpha_violations']} pb={stats['pure_black']}"
        )


if __name__ == "__main__":
    main()
