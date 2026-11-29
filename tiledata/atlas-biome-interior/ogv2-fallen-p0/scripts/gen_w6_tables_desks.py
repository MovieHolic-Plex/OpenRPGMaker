#!/usr/bin/env python3
"""
1-Pass Carbon Medium pixel-art generator for OpenRPGMaker Fallen Star (atlas_biome_interior P0):
Wave 6 — 6 medieval-fantasy RPG interior dining tables & scholar desks.

Generates:
  1. fs-p0-dining-1x1.png (16x16)
  2. fs-p0-dining-2x1.png (32x16)
  3. fs-p0-dining-3x1.png (48x16)
  4. fs-p0-desk-2x1.png   (32x16)
  5. fs-p0-desk-3x1.png   (48x16)
  6. fs-p0-desk-3x2.png   (48x32)

All colors are strictly locked to harness/object-gen-v2/palettes/fable-city.json,
with binary alpha (0 or 255) and zero #000000 pixels.
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/atlas-biome-interior/ogv2-fallen-p0/pieces"

CLEAR = (0, 0, 0, 0)


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    raw = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed_rgb: set[tuple[int, int, int]] = set()
    for name, hex_list in raw["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            hx = hx.lstrip("#")
            rgb = (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16))
            cols.append((rgb[0], rgb[1], rgb[2], 255))
            allowed_rgb.add(rgb)
        ramps[name] = cols
    return ramps, allowed_rgb


def make_dining_table(w: int, R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """Warm honey-oak 3/4 dining table family (16x16, 32x16, 48x16)."""
    h = 16
    img = Image.new("RGBA", (w, h), CLEAR)
    px = img.load()

    wood = R["wood"]
    cedar = R["cedar"]
    flw = R["floorwood"]
    dw = R["darkwood"]

    # y=1: North back outline (1px corner bevel at x=0, w-1)
    for x in range(1, w - 1):
        px[x, 1] = cedar[0] if (2 <= x < w // 2) else wood[0]

    # y=2..8: 3 horizontal oak planks with warm top-left sheen & bevels
    for y in range(2, 9):
        px[0, y] = cedar[0] if y <= 4 else wood[0]
        px[w - 1, y] = wood[0]
        # Left & right inner bevels
        px[1, y] = cedar[6] if y in (2, 3, 8) else cedar[5]
        px[w - 2, y] = cedar[2] if y in (4, 7) else (cedar[4] if y == 2 else cedar[3])

    for x in range(2, w - 2):
        frac = (x - 2) / max(1, w - 5)

        # y=2: North bevel highlight
        if frac < 0.35:
            px[x, 2] = cedar[6]
        elif frac < 0.78:
            px[x, 2] = cedar[5]
        else:
            px[x, 2] = cedar[4]

        # y=3: Plank 1 body
        if frac < 0.30:
            px[x, 3] = cedar[5]
        elif frac < 0.72:
            px[x, 3] = flw[4] if (x % 7 in (2, 3)) else cedar[4]
        else:
            px[x, 3] = cedar[4] if (x % 5 == 0) else cedar[3]

        # y=4: Plank seam 1
        px[x, 4] = cedar[3] if x == 2 else (cedar[2] if frac < 0.68 else wood[4])

        # y=5: Plank 2 upper
        if frac < 0.42:
            px[x, 5] = flw[5] if (x % 9 == 4) else cedar[5]
        elif frac < 0.80:
            px[x, 5] = cedar[4]
        else:
            px[x, 5] = cedar[3]

        # y=6: Plank 2 lower
        if frac < 0.28:
            px[x, 6] = cedar[4]
        elif frac < 0.70:
            px[x, 6] = flw[4] if (x % 6 in (1, 2)) else cedar[4]
        else:
            px[x, 6] = cedar[3]

        # y=7: Plank seam 2
        px[x, 7] = cedar[3] if x == 2 else (cedar[2] if frac < 0.65 else wood[4])

        # y=8: Plank 3 + front bevel sheen catching top light
        if frac < 0.30:
            px[x, 8] = cedar[6]
        elif frac < 0.75:
            px[x, 8] = flw[5] if (x % 8 == 3) else cedar[5]
        else:
            px[x, 8] = cedar[4]

    # Subtle plank joinery ticks & warm honey woodgrain knots (flat, uncluttered)
    if w == 16:
        px[9, 6] = flw[3]
        px[10, 6] = cedar[3]
        px[11, 3] = cedar[2]
    elif w == 32:
        # Staggered vertical plank butt-joints & grain knots
        px[21, 3] = cedar[2]
        px[20, 3] = cedar[5]
        px[10, 6] = cedar[2]
        px[9, 6] = cedar[5]
        px[14, 5] = flw[3]
        px[15, 5] = cedar[3]
        px[25, 6] = flw[3]
    elif w == 48:
        for jx in (16, 34):
            px[jx, 3] = cedar[2]
            px[jx - 1, 3] = cedar[5]
        for jx in (12, 29):
            px[jx, 6] = cedar[2]
            px[jx - 1, 6] = cedar[5]
        for kx in (8, 22, 39):
            px[kx, 5] = flw[3]
            px[kx + 1, 5] = cedar[3]

    # y=9: Bevelled front tabletop overhang face
    px[0, 9] = wood[0]
    px[w - 1, 9] = wood[0]
    px[1, 9] = cedar[4]
    px[w - 2, 9] = wood[3]
    for x in range(2, w - 2):
        frac = (x - 2) / max(1, w - 5)
        if frac < 0.40:
            px[x, 9] = flw[3]
        elif frac < 0.78:
            px[x, 9] = cedar[3]
        else:
            px[x, 9] = wood[4]

    # y=10: Overhang underside + crisp cast shadow onto apron
    px[0, 10] = wood[0]
    px[w - 1, 10] = wood[0]
    for x in range(1, w - 1):
        px[x, 10] = wood[1] if x < (w * 2 // 3) else dw[2]

    # y=11..12: Recessed front apron beam (x=1..w-2, 1px inset under overhang)
    px[1, 11] = wood[0]
    px[w - 2, 11] = wood[0]
    px[1, 12] = wood[0]
    px[w - 2, 12] = wood[0]

    # Corner leg stiles integrated with apron
    px[2, 11], px[3, 11], px[4, 11] = wood[4], wood[3], wood[2]
    px[2, 12], px[3, 12], px[4, 12] = cedar[4], wood[4], wood[0]

    px[w - 5, 11], px[w - 4, 11], px[w - 3, 11] = wood[1], wood[3], wood[2]
    px[w - 5, 12], px[w - 4, 12], px[w - 3, 12] = wood[0], wood[4], wood[2]

    for x in range(5, w - 5):
        frac = (x - 5) / max(1, w - 11)
        px[x, 11] = wood[3] if frac < 0.45 else (cedar[2] if frac < 0.75 else wood[2])
        px[x, 12] = wood[0]

    # Mortise-and-tenon pegs & 3x1 banquet reinforcement
    if w == 16:
        px[6, 11] = cedar[3]
        px[9, 11] = wood[3]
    elif w == 32:
        px[6, 11] = cedar[4]
        px[25, 11] = cedar[3]
    elif w == 48:
        for px_x in (6, 15, 32, 41):
            px[px_x, 11] = cedar[4] if px_x < 24 else cedar[3]
        # Reinforced banquet center bracket/corbel on apron
        for bx in range(22, 26):
            px[bx, 11] = cedar[3] if bx in (22, 23) else wood[4]
            px[bx, 12] = wood[2] if bx in (23, 24) else wood[1]
            px[bx, 13] = wood[0]

    # y=13..15: 4 sturdy corner legs (front legs y=13..15, rear legs peeking y=13..14)
    # Front-left leg (x=1..4)
    px[1, 13], px[2, 13], px[3, 13], px[4, 13] = wood[0], cedar[4], wood[4], wood[0]
    px[1, 14], px[2, 14], px[3, 14], px[4, 14] = wood[0], wood[5], wood[3], wood[0]
    px[1, 15], px[2, 15], px[3, 15], px[4, 15] = wood[0], wood[4], wood[2], wood[0]

    # Front-right leg (x=w-5..w-2)
    px[w - 5, 13], px[w - 4, 13], px[w - 3, 13], px[w - 2, 13] = wood[0], wood[4], wood[2], wood[0]
    px[w - 5, 14], px[w - 4, 14], px[w - 3, 14], px[w - 2, 14] = wood[0], wood[4], wood[2], wood[0]
    px[w - 5, 15], px[w - 4, 15], px[w - 3, 15], px[w - 2, 15] = wood[0], wood[3], wood[1], wood[0]

    # Rear legs peeking in darker shade (y=13..14)
    if w == 16:
        px[5, 13], px[6, 13] = dw[2], wood[0]
        px[5, 14], px[6, 14] = wood[0], wood[0]
        px[9, 13], px[10, 13] = wood[0], dw[2]
        px[9, 14], px[10, 14] = wood[0], wood[0]
    else:
        px[5, 13], px[6, 13], px[7, 13] = dw[2], wood[1], wood[0]
        px[5, 14], px[6, 14] = wood[0], wood[0]
        px[w - 8, 13], px[w - 7, 13], px[w - 6, 13] = wood[0], dw[2], dw[1]
        px[w - 7, 14], px[w - 6, 14] = wood[0], wood[0]

    return img


def draw_walnut_top_1h(
    px,
    w: int,
    pad_x0: int,
    pad_x1: int,
    R: dict[str, list[tuple[int, int, int, int]]],
    fine_trim: bool = False,
) -> None:
    """Shared 1-tile-high walnut scholar desktop (y=1..9) with inlaid green-slate leather pad."""
    dw = R["darkwood"]
    cha = R["cha"]
    midori = R["midori"]
    moss = R["moss"]
    yel = R["yellow"]

    # y=1: North outline
    for x in range(1, w - 1):
        px[x, 1] = cha[0] if (2 <= x < w // 3) else dw[0]

    # y=2: North bevel highlight
    px[0, 2] = cha[0]
    px[w - 1, 2] = dw[0]
    px[1, 2] = cha[6]
    px[w - 2, 2] = dw[4]
    for x in range(2, w - 2):
        frac = (x - 2) / max(1, w - 5)
        px[x, 2] = cha[5] if frac < 0.35 else (cha[4] if frac < 0.75 else dw[5])

    # y=3..6: Walnut side wings + inlaid leather writing pad
    for y in range(3, 7):
        px[0, y] = cha[0] if y <= 4 else dw[0]
        px[w - 1, y] = dw[0]
        px[1, y] = cha[5] if y <= 4 else cha[4]
        px[w - 2, y] = dw[3]

        # Left walnut wing
        for x in range(2, pad_x0):
            if y == 5:
                px[x, y] = dw[3]
            else:
                px[x, y] = cha[3] if (x + y) % 3 == 0 else dw[5]

        # Right walnut wing
        for x in range(pad_x1 + 1, w - 2):
            if y == 5:
                px[x, y] = dw[2]
            else:
                px[x, y] = dw[4] if (x + y) % 3 == 0 else dw[3]

        # Inlaid trim vertical borders at pad_x0, pad_x1
        px[pad_x0, y] = cha[5] if fine_trim else cha[4]
        px[pad_x1, y] = cha[4] if fine_trim else dw[5]

    # Corner brass/marquetry trim accents on leather border
    px[pad_x0, 3] = yel[2] if fine_trim else cha[5]
    px[pad_x1, 3] = yel[2] if fine_trim else cha[4]
    px[pad_x0, 6] = yel[2] if fine_trim else cha[5]
    px[pad_x1, 6] = yel[1] if fine_trim else dw[5]

    # Leather pad interior (x = pad_x0+1 .. pad_x1-1, y = 3..6)
    for x in range(pad_x0 + 1, pad_x1):
        lfrac = (x - (pad_x0 + 1)) / max(1, (pad_x1 - pad_x0 - 2))
        # y=3: recessed top shadow edge of leather
        px[x, 3] = midori[0] if x == pad_x0 + 1 else midori[1]
        # y=4: upper leather with subtle top-left moss/slate sheen
        if x == pad_x0 + 1:
            px[x, 4] = midori[1]
        elif lfrac < 0.32:
            px[x, 4] = moss[2] if (x % 5 == 0) else midori[3]
        elif lfrac < 0.78:
            px[x, 4] = midori[2]
        else:
            px[x, 4] = midori[1]
        # y=5: lower-mid leather
        if x == pad_x0 + 1:
            px[x, 5] = midori[1]
        elif lfrac < 0.65:
            px[x, 5] = moss[1] if (x % 7 == 2) else midori[2]
        else:
            px[x, 5] = midori[1]
        # y=6: bottom edge of leather (with fine inlaid trim line if fine_trim)
        if fine_trim and (x in (pad_x0 + 1, pad_x1 - 1)):
            px[x, 6] = yel[1]
        else:
            px[x, 6] = midori[2] if lfrac < 0.45 else midori[1]

    # y=7: Front walnut rail + bevel sheen
    px[0, 7] = dw[0]
    px[w - 1, 7] = dw[0]
    for x in range(1, w - 1):
        frac = (x - 1) / max(1, w - 3)
        if fine_trim and (pad_x0 <= x <= pad_x1) and (x in (pad_x0, pad_x1)):
            px[x, 7] = cha[6]
        elif frac < 0.30:
            px[x, 7] = cha[5]
        elif frac < 0.75:
            px[x, 7] = cha[4]
        else:
            px[x, 7] = dw[5]

    # y=8: Bevelled walnut front overhang face
    px[0, 8] = dw[0]
    px[w - 1, 8] = dw[0]
    px[1, 8] = cha[4]
    px[w - 2, 8] = dw[2]
    for x in range(2, w - 2):
        frac = (x - 2) / max(1, w - 5)
        px[x, 8] = cha[3] if frac < 0.35 else (dw[4] if frac < 0.75 else dw[3])

    # y=9: Overhang underside + crisp cast shadow
    px[0, 9] = dw[0]
    px[w - 1, 9] = dw[0]
    for x in range(1, w - 1):
        px[x, 9] = dw[1]


def draw_pedestal_1h(px, x0: int, x1: int, R: dict[str, list[tuple[int, int, int, int]]]) -> None:
    """Draw a 2-drawer walnut pedestal from x0..x1 across y=10..15 with tiny brass pulls."""
    dw = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]
    xc = (x0 + x1) // 2

    for y in range(10, 16):
        px[x0, y] = dw[0]
        px[x1, y] = dw[0]

    for y in range(10, 15):
        px[x0 + 1, y] = cha[3] if y in (11, 14) else dw[4]
        px[x1 - 1, y] = dw[2]

    # Drawer 1 (y=10..11) & Drawer 2 (y=13..14)
    for dy_top, dy_bot in ((10, 11), (13, 14)):
        for x in range(x0 + 2, x1 - 1):
            px[x, dy_top] = dw[2]
            px[x, dy_bot] = cha[3] if x < xc else (dw[4] if x < x1 - 2 else dw[3])
        # Tiny brass drawer pull
        px[xc - 1, dy_bot] = yel[2]
        px[xc, dy_bot] = yel[3]

    # Divider rail (y=12)
    for x in range(x0 + 1, x1):
        px[x, 12] = dw[2] if x in (x0 + 1, x1 - 1) else dw[1]

    # Plinth base with subtle bracket cutout feel (y=15)
    for x in range(x0 + 1, x1):
        if x in (x0 + 1, x0 + 2):
            px[x, 15] = dw[3] if x == x0 + 1 else dw[2]
        elif x in (x1 - 2, x1 - 1):
            px[x, 15] = dw[2] if x == x1 - 2 else dw[1]
        else:
            px[x, 15] = dw[0]


def make_desk_2x1(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """32x16 scholar's walnut writing desk: right 2-drawer pedestal, left knee-well & tapered leg."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), CLEAR)
    px = img.load()

    dw = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]

    draw_walnut_top_1h(px, w, pad_x0=5, pad_x1=25, R=R, fine_trim=False)
    draw_pedestal_1h(px, x0=18, x1=30, R=R)

    # Left open knee-well shallow apron rail (x=5..17, y=10..11)
    for x in range(5, 18):
        px[x, 10] = dw[3] if x < 12 else dw[2]
        px[x, 11] = dw[0]
    px[17, 12] = dw[1]
    px[17, 13] = dw[0]

    # Left tapered walnut leg (x=1..4, y=10..15) + rear-left leg peeking (x=5..6, y=12..13)
    px[1, 10], px[2, 10], px[3, 10], px[4, 10] = dw[0], dw[4], dw[2], dw[0]
    px[1, 11], px[2, 11], px[3, 11], px[4, 11] = dw[0], cha[3], dw[4], dw[0]
    px[1, 12], px[2, 12], px[3, 12], px[4, 12] = dw[0], cha[3], dw[3], dw[0]
    px[1, 13], px[2, 13], px[3, 13], px[4, 13] = dw[0], dw[5], dw[3], dw[0]
    px[1, 14], px[2, 14], px[3, 14], px[4, 14] = dw[0], dw[4], dw[2], dw[0]
    # Tapered foot with subtle brass ferrule at y=15
    px[1, 15], px[2, 15], px[3, 15] = dw[0], yel[2], dw[0]

    # Rear-left leg peeking in dark shadow
    px[5, 12], px[6, 12] = dw[1], dw[0]
    px[5, 13], px[6, 13] = dw[0], dw[0]

    return img


def make_desk_3x1(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """48x16 wide walnut writing desk: symmetrical left & right pedestals, center knee-well."""
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), CLEAR)
    px = img.load()

    dw = R["darkwood"]
    cha = R["cha"]
    yel = R["yellow"]

    draw_walnut_top_1h(px, w, pad_x0=7, pad_x1=40, R=R, fine_trim=True)
    draw_pedestal_1h(px, x0=1, x1=13, R=R)
    draw_pedestal_1h(px, x0=34, x1=46, R=R)

    # Shadowed center knee-well with shallow lap drawer (x=14..33)
    for x in range(14, 34):
        px[x, 9] = dw[0]
        px[x, 10] = cha[2] if x < 22 else (dw[3] if x < 28 else dw[2])
        px[x, 11] = dw[0]
        px[x, 12] = dw[1]
    # Center lap-drawer brass keyhole/pull
    px[23, 10] = yel[3]
    px[24, 10] = yel[2]

    # Modesty panel bottom edge & inner pedestal side shadows
    for x in range(14, 34):
        if x in (14, 15, 32, 33):
            px[x, 13] = dw[1] if x in (14, 33) else dw[0]
            px[x, 14] = dw[0]
        else:
            px[x, 13] = dw[0]

    return img


def make_desk_3x2(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    """48x32 grand master's study/observatory desk (~19px walnut top, inlaid blotter, carved drawers)."""
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), CLEAR)
    px = img.load()

    dw = R["darkwood"]
    cha = R["cha"]
    midori = R["midori"]
    moss = R["moss"]
    navy = R["navy"]
    yel = R["yellow"]

    # y=1: North outline
    for x in range(1, w - 1):
        px[x, 1] = cha[0] if (2 <= x < w // 3) else dw[0]

    # y=2: North polished bevel highlight
    px[0, 2] = cha[0]
    px[w - 1, 2] = dw[0]
    px[1, 2] = cha[6]
    px[w - 2, 2] = dw[4]
    for x in range(2, w - 2):
        frac = (x - 2) / (w - 5)
        px[x, 2] = cha[5] if frac < 0.36 else (cha[4] if frac < 0.76 else dw[5])

    # y=3: North walnut frame plank
    px[0, 3] = cha[0]
    px[w - 1, 3] = dw[0]
    px[1, 3] = cha[5]
    px[w - 2, 3] = dw[3]
    for x in range(2, w - 2):
        frac = (x - 2) / (w - 5)
        px[x, 3] = cha[3] if frac < 0.30 else (dw[5] if frac < 0.70 else dw[4])

    # y=4..17: Broad walnut wing planks + brass/wood trim + inlaid dark-moss/navy leather blotter
    pad_x0, pad_x1 = 8, 39
    pad_y0, pad_y1 = 4, 17

    for y in range(4, 18):
        px[0, y] = cha[0] if y <= 10 else dw[0]
        px[w - 1, y] = dw[0]
        px[1, y] = cha[5] if y <= 11 else cha[4]
        px[w - 2, y] = dw[3] if y <= 12 else dw[2]

        # Left walnut wing planks (x=2..7)
        for x in range(2, pad_x0):
            if y in (7, 11, 15):
                px[x, y] = dw[3]
            elif (x + y) % 5 == 0:
                px[x, y] = cha[4] if y < 10 else cha[3]
            else:
                px[x, y] = cha[3] if x <= 4 else dw[5]

        # Right walnut wing planks (x=40..45)
        for x in range(pad_x1 + 1, w - 2):
            if y in (7, 11, 15):
                px[x, y] = dw[2]
            elif (x + y) % 5 == 0:
                px[x, y] = dw[5]
            else:
                px[x, y] = dw[4] if x <= 42 else dw[3]

    # Mitered corner joinery lines on walnut border
    for d in range(1, 4):
        px[1 + d, 1 + d] = dw[3]
        px[w - 2 - d, 1 + d] = dw[2]
        px[1 + d, 19 - d] = dw[3]
        px[w - 2 - d, 19 - d] = dw[2]

    # Thin brass/wood inlaid trim frame around blotter (x=8..39, y=4..17)
    for x in range(pad_x0, pad_x1 + 1):
        px[x, pad_y0] = yel[2] if (x % 6 == 0) else cha[5]
        px[x, pad_y1] = yel[2] if (x % 6 == 0) else cha[6]
    for y in range(pad_y0, pad_y1 + 1):
        px[pad_x0, y] = yel[2] if (y % 5 == 0) else cha[5]
        px[pad_x1, y] = yel[1] if (y % 5 == 0) else cha[4]

    # Bright antique-brass corner medallions on blotter frame
    for cx, cy in ((pad_x0, pad_y0), (pad_x1, pad_y0), (pad_x0, pad_y1), (pad_x1, pad_y1)):
        px[cx, cy] = yel[3]

    # Inlaid dark-moss / slate-navy leather blotter (x=9..38, y=5..16)
    for y in range(pad_y0 + 1, pad_y1):
        for x in range(pad_x0 + 1, pad_x1):
            if y == pad_y0 + 1 or x == pad_x0 + 1:
                # 1px recessed top/left shadow inside wood/brass frame
                px[x, y] = navy[1] if (x + y) % 2 == 0 else midori[0]
                continue
            if y == pad_y1 - 1 or x == pad_x1 - 1:
                px[x, y] = midori[1] if (x < 30 and y < 15) else navy[1]
                continue

            # Subtle flat blind-tooled inner border at (x=11..36, y=7..14)
            if (y in (7, 14) and 11 <= x <= 36) or (x in (11, 36) and 7 <= y <= 14):
                px[x, y] = moss[1] if (x + y < 32) else midori[1]
                continue

            # Smooth flat leather gradient from top-left moss-slate sheen to bottom-right deep slate
            score = (x - 10) / 28.0 + (y - 6) / 10.0
            if score < 0.55:
                px[x, y] = moss[2] if (x + y * 3) % 7 == 0 else midori[3]
            elif score < 1.35:
                px[x, y] = moss[1] if (x * 3 + y) % 11 == 0 else midori[2]
            else:
                px[x, y] = midori[1]

    # y=18: South walnut frame plank
    px[0, 18] = dw[0]
    px[w - 1, 18] = dw[0]
    px[1, 18] = cha[5]
    px[w - 2, 18] = dw[3]
    for x in range(2, w - 2):
        frac = (x - 2) / (w - 5)
        px[x, 18] = cha[3] if frac < 0.32 else (dw[5] if frac < 0.72 else dw[4])

    # y=19: Crisp front tabletop bevel highlight
    px[0, 19] = dw[0]
    px[w - 1, 19] = dw[0]
    for x in range(1, w - 1):
        frac = (x - 1) / (w - 3)
        px[x, 19] = cha[6] if frac < 0.22 else (cha[5] if frac < 0.65 else cha[4])

    # y=20: Thick carved walnut overhang face
    px[0, 20] = dw[0]
    px[w - 1, 20] = dw[0]
    px[1, 20] = cha[4]
    px[w - 2, 20] = dw[2]
    for x in range(2, w - 2):
        frac = (x - 2) / (w - 5)
        px[x, 20] = cha[3] if frac < 0.35 else (dw[4] if frac < 0.75 else dw[3])

    # y=21: Overhang bottom corners + crisp cast shadow onto front casework
    px[0, 21] = dw[0]
    px[w - 1, 21] = dw[0]
    for x in range(1, w - 1):
        px[x, 21] = dw[0] if (15 <= x <= 32) else dw[1]

    # y=22..31: Left (x=1..14) & Right (x=33..46) carved drawer pedestals + plinth legs
    for x0, x1 in ((1, 14), (33, 46)):
        xc = (x0 + x1) // 2  # 7 for left, 39 for right
        for y in range(22, 31):
            px[x0, y] = dw[0]
            px[x1, y] = dw[0]
            if y < 30:
                px[x0 + 1, y] = cha[3] if y in (23, 24, 27) else dw[5]
                px[x1 - 1, y] = dw[3] if y < 26 else dw[2]

        # Upper carved drawer (y=22..24, x=x0+2..x1-2)
        for x in range(x0 + 2, x1 - 1):
            px[x, 22] = dw[2]
            px[x, 23] = cha[3] if x in (x0 + 2, x0 + 3) else (dw[4] if x < x1 - 2 else dw[3])
            px[x, 24] = dw[3] if x < xc + 2 else dw[2]
        # Brass knob on upper drawer
        px[xc, 23] = yel[4]
        px[xc + 1, 23] = yel[2]

        # Divider rail (y=25)
        for x in range(x0 + 1, x1):
            px[x, 25] = dw[2] if x in (x0 + 1, x1 - 1) else dw[1]

        # Lower deep carved drawer (y=26..29, x=x0+2..x1-2)
        for x in range(x0 + 2, x1 - 1):
            px[x, 26] = dw[2]
            px[x, 29] = dw[1] if x > xc else dw[2]
        for y in (27, 28):
            for x in range(x0 + 2, x1 - 1):
                if x == x0 + 2 or x == x1 - 2:
                    px[x, y] = dw[2]
                elif y == 27 and x < xc:
                    px[x, y] = cha[3]
                else:
                    px[x, y] = dw[4] if x < x1 - 3 else dw[3]
        # Brass knob + drop highlight on lower drawer
        px[xc, 27] = yel[4]
        px[xc + 1, 27] = yel[3]
        px[xc, 28] = yel[1]
        px[xc + 1, 28] = dw[2]

        # y=30: Molded plinth rail
        for x in range(x0 + 1, x1):
            px[x, 30] = cha[4] if x == x0 + 1 else (cha[3] if x < xc else (dw[4] if x < x1 - 2 else dw[3]))

        # y=31: Sturdy plinth bracket legs (left & right feet per pedestal with 4px arch cutout)
        px[x0, 31], px[x0 + 1, 31], px[x0 + 2, 31], px[x0 + 3, 31], px[x0 + 4, 31] = (
            dw[0],
            dw[4],
            dw[3],
            dw[2],
            dw[0],
        )
        px[x1 - 4, 31], px[x1 - 3, 31], px[x1 - 2, 31], px[x1 - 1, 31], px[x1, 31] = (
            dw[0],
            dw[3],
            dw[2],
            dw[1],
            dw[0],
        )

    # Center knee-well (x=15..32): carved lap drawer (y=22..24) + shadowed modesty panel (y=25..28)
    for x in range(15, 33):
        px[x, 22] = dw[2]
        px[x, 23] = cha[2] if x < 21 else (dw[4] if x < 27 else dw[3])
        px[x, 24] = dw[0]
    px[23, 23] = yel[3]
    px[24, 23] = yel[2]

    for y in range(25, 30):
        for x in range(15, 33):
            if x in (15, 16, 31, 32):
                # Inner side walls of pedestals receding into knee-well
                if y < 29:
                    px[x, y] = dw[1] if x in (15, 32) else dw[0]
                else:
                    px[x, y] = dw[0] if x in (15, 32) else CLEAR
            else:
                if y == 25:
                    px[x, y] = dw[0]
                elif y in (26, 27):
                    px[x, y] = dw[2] if x in (23, 24) else dw[1]
                elif y == 28:
                    px[x, y] = dw[0]

    return img


def verify_sprite(
    path: Path,
    expected_size: tuple[int, int],
    allowed_rgb: set[tuple[int, int, int]],
) -> dict[str, int]:
    im = Image.open(path).convert("RGBA")
    if im.size != expected_size:
        raise AssertionError(f"{path.name}: expected size {expected_size}, got {im.size}")

    palette_violations = 0
    alpha_violations = 0
    pure_black = 0
    opaque_pixels = 0

    for r, g, b, a in im.get_flattened_data() if hasattr(im, "get_flattened_data") else im.getdata():
        if a not in (0, 255):
            alpha_violations += 1
        if a > 0:
            opaque_pixels += 1
            if (r, g, b) == (0, 0, 0):
                pure_black += 1
            if (r, g, b) not in allowed_rgb:
                palette_violations += 1

    assert palette_violations == 0, f"{path.name}: palette_violations={palette_violations}"
    assert alpha_violations == 0, f"{path.name}: alpha_violations={alpha_violations}"
    assert pure_black == 0, f"{path.name}: pure_black={pure_black}"

    return {
        "width": im.size[0],
        "height": im.size[1],
        "opaque_pixels": opaque_pixels,
        "palette_violations": palette_violations,
        "alpha_violations": alpha_violations,
        "pure_black": pure_black,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps, allowed_rgb = load_palette(PALETTE_PATH)

    specs: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fs-p0-dining-1x1.png", (16, 16), make_dining_table(16, ramps)),
        ("fs-p0-dining-2x1.png", (32, 16), make_dining_table(32, ramps)),
        ("fs-p0-dining-3x1.png", (48, 16), make_dining_table(48, ramps)),
        ("fs-p0-desk-2x1.png", (32, 16), make_desk_2x1(ramps)),
        ("fs-p0-desk-3x1.png", (48, 16), make_desk_3x1(ramps)),
        ("fs-p0-desk-3x2.png", (48, 32), make_desk_3x2(ramps)),
    ]

    for filename, expected_size, img in specs:
        out_path = OUT_DIR / filename
        img.save(out_path, format="PNG")
        stats = verify_sprite(out_path, expected_size, allowed_rgb)
        print(
            f"OK {filename:22s} size={stats['width']}x{stats['height']} "
            f"opaque={stats['opaque_pixels']:4d} "
            f"pv={stats['palette_violations']} av={stats['alpha_violations']} pb={stats['pure_black']}"
        )


if __name__ == "__main__":
    main()
