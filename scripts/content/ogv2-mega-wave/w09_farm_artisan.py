#!/usr/bin/env python3
"""Agent 9 of 10 — Farm-Life Artisan, Shipping & Livestock (6 pure 1-pass sprites).

Locked palette: harness/object-gen-v2/palettes/fable-city.json
Output dir:     tiledata/farm-ogv2/pieces/
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/art-beodeul-objects-tie-4a066dd020f46d0a")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/farm-ogv2/pieces"

Color = tuple[int, int, int]


def load_ramps(path: Path) -> dict[str, list[Color]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[Color]] = {}
    for name, hexes in raw.items():
        ramps[name] = [
            (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16)) for h in hexes
        ]
    return ramps


R = load_ramps(PALETTE_PATH)


def new_canvas(w: int, h: int) -> Image.Image:
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def px(im: Image.Image, x: int, y: int, c: Color) -> None:
    if 0 <= x < im.width and 0 <= y < im.height:
        im.putpixel((x, y), (c[0], c[1], c[2], 255))


def hline(im: Image.Image, x1: int, x2: int, y: int, c: Color) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(im, x, y, c)


def vline(im: Image.Image, x: int, y1: int, y2: int, c: Color) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(im, x, y, c)


def fill_rect(im: Image.Image, x1: int, y1: int, x2: int, y2: int, c: Color) -> None:
    for y in range(y1, y2 + 1):
        hline(im, x1, x2, y, c)


def fill_ellipse(im: Image.Image, cx: float, cy: float, rx: float, ry: float, c: Color) -> None:
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            if dx * dx + dy * dy <= 1.0:
                px(im, x, y, c)


def shaded_ball(
    im: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    ramp: list[Color],
    glint: Color | None = None,
) -> None:
    """Draw a rounded 3D pixel bulb/fruit with material-colored contour and top-left lighting."""
    n = len(ramp)
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / max(rx, 0.001)
            dy = (y - cy) / max(ry, 0.001)
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.72:
                    c = ramp[0] if (dx + dy > -0.2) else ramp[min(1, n - 1)]
                else:
                    # Light from top-left (-0.45, -0.45)
                    ld = math.hypot(dx + 0.42, dy + 0.42)
                    t = max(0.0, min(1.0, 1.0 - ld / 1.45))
                    idx = 1 + int(round(t * (n - 2)))
                    c = ramp[max(1, min(n - 1, idx))]
                px(im, x, y, c)
    if glint is not None:
        px(im, int(round(cx - rx * 0.35)), int(round(cy - ry * 0.35)), glint)


# ==============================================================================
# 1. fm-ogv2-shipping-bin.png (48x32, 3x2 tiles, floor)
# ==============================================================================
def build_shipping_bin() -> Image.Image:
    im = new_canvas(48, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    kuro = R["kuro"]
    steel = R["steel"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    cwhite = R["coolwhite"]
    pink = R["pink"]
    fol = R["foliage"]
    straw = R["straw"]
    asph = R["asphalt"]
    pave = R["pavement"]

    # Ground contact shadow (broken under arched base skirt)
    hline(im, 4, 44, 30, pave[1])
    hline(im, 5, 43, 29, pave[0])
    fill_rect(im, 4, 29, 9, 30, asph[0])
    fill_rect(im, 39, 29, 44, 30, asph[0])
    hline(im, 10, 38, 28, pave[1])

    # Side wrought-iron carry rings (non-boxy silhouette flares)
    for sx, d in ((2, -1), (43, 1)):
        vline(im, sx + (0 if d < 0 else 2), 19, 23, kuro[0])
        vline(im, sx + 1, 18, 24, kuro[2])
        px(im, sx + 1, 19, steel[4])
        px(im, sx + (2 if d < 0 else 0), 19, kuro[1])
        px(im, sx + (2 if d < 0 else 0), 23, kuro[1])

    # Main front timber chest body (x=4..43, y=15..27) + corner legs down to y=29
    fill_rect(im, 5, 16, 42, 27, wood[3])
    # Horizontal tongue-and-groove planks on front (x=8..39)
    for py0, py1 in ((17, 19), (20, 22), (23, 26)):
        hline(im, 8, 39, py0, cedar[4])
        for y in range(py0 + 1, py1):
            hline(im, 8, 39, y, wood[5] if y == py0 + 1 else wood[4])
        hline(im, 8, 39, py1, wood[2])
    # Subtle woodgrain knots & warm variation
    for gx, gy in ((15, 18), (16, 18), (28, 21), (29, 21), (18, 24), (31, 25), (9, 21)):
        px(im, gx, gy, cedar[5])
    for gx, gy in ((14, 21), (27, 18), (30, 24), (19, 25)):
        px(im, gx, gy, wood[3])

    # Chest bottom arched skirt trim (y=27)
    hline(im, 8, 39, 27, wood[0])
    hline(im, 8, 10, 28, wood[1])
    hline(im, 37, 39, 28, wood[1])

    # Sturdy corner timber posts & feet (x=4..7 and x=40..43, y=15..29)
    for px0, is_left in ((4, True), (40, False)):
        vline(im, px0, 15, 29, wood[0] if is_left else wood[1])
        vline(im, px0 + 1, 15, 29, cedar[5] if is_left else cedar[4])
        vline(im, px0 + 2, 15, 29, wood[5] if is_left else wood[3])
        vline(im, px0 + 3, 15, 29, wood[2] if is_left else wood[0])
        hline(im, px0, px0 + 3, 29, wood[0])
        hline(im, px0 + 1, px0 + 2, 28, wood[2])

    # Chest front rim lip (y=15..16)
    hline(im, 4, 43, 15, cedar[5])
    hline(im, 4, 43, 16, wood[2])
    px(im, 4, 15, wood[1])
    px(im, 43, 15, wood[1])

    # Wrought-iron vertical chest straps (x=11..13, x=34..36)
    for sx in (11, 34):
        vline(im, sx, 15, 27, kuro[0])
        vline(im, sx + 1, 15, 27, kuro[3])
        vline(im, sx + 2, 15, 27, kuro[1])
        px(im, sx + 1, 15, steel[4])
        for ry in (18, 22, 25):
            px(im, sx + 1, ry, steel[5])

    # Open chest interior cavity (x=5..42, y=8..15)
    fill_rect(im, 5, 8, 42, 15, dwood[1])
    vline(im, 5, 8, 15, wood[0])
    vline(im, 42, 7, 15, wood[0])
    hline(im, 6, 41, 9, dwood[0])

    # Harvest Crops overflowing inside the open chest!
    # 1) Plump ribbed orange pumpkin on left (x=7..16, y=9..15)
    shaded_ball(im, 9.5, 12.8, 2.6, 3.0, orange)
    shaded_ball(im, 13.5, 12.8, 2.6, 3.0, orange)
    shaded_ball(im, 11.5, 12.6, 2.4, 3.2, orange, glint=yellow[5])
    # Pumpkin stem & leaf
    px(im, 11, 8, fol[2])
    px(im, 12, 8, fol[4])
    px(im, 12, 7, fol[5])
    px(im, 13, 8, fol[3])

    # 2) Glossy red apples in center-left (x=16..23, y=10..15)
    shaded_ball(im, 18.2, 12.8, 2.5, 2.5, red, glint=R["white"][6])
    shaded_ball(im, 21.6, 13.2, 2.4, 2.3, red, glint=R["white"][5])
    px(im, 18, 10, fol[4])
    px(im, 19, 9, fol[5])
    px(im, 22, 10, fol[3])

    # 3) Plump white & pink turnips in center-right (x=24..31, y=9..15)
    for tcx, tcy in ((26.0, 13.0), (29.5, 13.2)):
        shaded_ball(im, tcx, tcy, 2.3, 2.3, cwhite)
        # Pink-purple upper crown
        for tx in range(int(tcx - 2), int(tcx + 3)):
            px(im, tx, int(tcy - 1), pink[3] if tx <= tcx else pink[2])
            px(im, tx, int(tcy - 2), pink[4] if tx <= tcx else pink[3])
        px(im, int(tcx - 1), int(tcy - 2), pink[5])
        # Leafy green turnip tops
        px(im, int(tcx), int(tcy - 3), fol[4])
        px(im, int(tcx - 1), int(tcy - 4), fol[5])
        px(im, int(tcx + 1), int(tcy - 4), fol[3])
        px(im, int(tcx), int(tcy - 4), fol[6])

    # 4) Golden wheat sheaf on right (x=31..39, y=8..16, tips spilling over front rim!)
    wheat_pts = [
        (32, 14, straw[3]), (33, 13, straw[4]), (34, 12, yellow[4]), (35, 11, yellow[5]),
        (33, 14, straw[4]), (34, 13, yellow[3]), (35, 12, yellow[4]), (36, 10, yellow[5]),
        (34, 15, straw[3]), (35, 14, straw[5]), (36, 13, yellow[4]), (37, 11, yellow[5]),
        (35, 15, yellow[3]), (36, 14, yellow[4]), (37, 12, straw[5]), (38, 10, yellow[4]),
        (32, 15, yellow[4]), (31, 16, yellow[5]), (33, 16, straw[4]), (36, 15, straw[3]),
        (37, 14, straw[4]), (38, 12, yellow[3]), (38, 13, straw[2]),
    ]
    for wx, wy, wc in wheat_pts:
        px(im, wx, wy, wc)
    # Red ribbon tying wheat bundle
    px(im, 34, 14, red[3])
    px(im, 35, 13, red[4])

    # Wooden prop stick holding lid ajar on right (x=39..40, y=7..15)
    vline(im, 39, 7, 15, cedar[5])
    vline(im, 40, 7, 15, wood[2])

    # Re-kiss front lip shadow under overhanging wheat/pumpkin where appropriate
    for x in (10, 11, 12, 18, 19, 26, 29):
        px(im, x, 15, cedar[4])
    px(im, 31, 16, yellow[4])
    px(im, 32, 16, straw[5])
    px(im, 32, 17, wood[1])

    # Central wrought-iron lock plate & gleaming brass padlock (x=21..26, y=15..24)
    fill_rect(im, 21, 15, 26, 22, kuro[1])
    fill_rect(im, 22, 16, 25, 21, kuro[2])
    vline(im, 21, 15, 22, kuro[0])
    vline(im, 26, 15, 22, kuro[0])
    hline(im, 21, 26, 22, kuro[0])
    # Padlock shackle
    hline(im, 23, 24, 17, steel[5])
    px(im, 22, 18, steel[4])
    px(im, 25, 18, steel[3])
    # Brass padlock body (x=22..25, y=19..24)
    fill_rect(im, 22, 19, 25, 23, yellow[3])
    hline(im, 22, 24, 19, yellow[5])
    vline(im, 22, 19, 22, yellow[4])
    vline(im, 25, 19, 23, yellow[1])
    hline(im, 22, 25, 24, yellow[0])
    px(im, 23, 21, kuro[0])
    px(im, 23, 22, kuro[0])

    # Propped-open slanted 3/4 lid (x=3..44, tilted up slightly toward propped right side!)
    for x in range(3, 45):
        # Slight upward tilt from left to right (1..2px higher on right where propped!)
        lift = (x - 3) // 16  # 0 on left, 1 in mid, 2 on right
        y_top = 3 - lift
        y_bot = 10 - lift
        px(im, x, y_top, wood[0])
        if x in (3, 44):
            vline(im, x, y_top, y_bot, wood[0])
            continue
        # Top wood bevel & planks
        px(im, x, y_top + 1, cedar[6] if x < 28 else cedar[5])
        px(im, x, y_top + 2, cedar[5] if (x + 2) % 9 != 0 else cedar[4])
        px(im, x, y_top + 3, wood[4])
        px(im, x, y_top + 4, cedar[4])
        px(im, x, y_top + 5, wood[5] if x % 7 != 0 else cedar[3])
        # Front lip of raised lid
        px(im, x, y_bot - 1, cedar[5])
        px(im, x, y_bot, wood[1])

    # 3 Wrought-iron straps wrapping over the slanted lid (x=11..13, 22..24, 34..36)
    for sx in (11, 22, 34):
        for dx, sc in ((0, kuro[0]), (1, kuro[3]), (2, kuro[1])):
            x = sx + dx
            lift = (x - 3) // 16
            y_top = 3 - lift
            y_bot = 10 - lift
            vline(im, x, y_top, y_bot, sc)
            if dx == 1:
                px(im, x, y_top + 1, steel[5])
                px(im, x, y_top + 4, steel[4])
                px(im, x, y_bot - 1, steel[4])
    # Center iron hasp tip hanging from lid center
    px(im, 23, 10, kuro[2])
    px(im, 24, 10, kuro[0])

    return im


# ==============================================================================
# 2. fm-ogv2-artisan-kegs.png (48x32, 3x2 tiles, floor)
# ==============================================================================
def build_artisan_kegs() -> Image.Image:
    im = new_canvas(48, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    steel = R["steel"]
    kuro = R["kuro"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    pink = R["pink"]
    fol = R["foliage"]
    moss = R["moss"]
    glass = R["glass"]
    cream = R["cream"]
    white = R["white"]
    brick = R["brick"]
    asph = R["asphalt"]
    pave = R["pavement"]

    # Ground contact shadows
    hline(im, 2, 46, 30, pave[1])
    fill_rect(im, 3, 29, 29, 30, pave[0])
    fill_rect(im, 31, 29, 46, 30, pave[0])
    for lx in (4, 5, 15, 16, 26, 27, 32, 33, 44, 45):
        px(im, lx, 29, asph[0])

    # --- LEFT 2 TILES (x=2..29): Timber Cradle + 2 Rounded Horizontal Oak Kegs ---
    # Heavy notched timber cradle (y=22..29)
    fill_rect(im, 2, 23, 29, 26, wood[3])
    hline(im, 2, 29, 23, cedar[4])
    hline(im, 2, 29, 26, wood[1])
    vline(im, 2, 23, 26, wood[0])
    vline(im, 29, 23, 26, wood[0])
    # Cradle legs (x=3..6, 14..17, 25..28)
    for lx in (3, 14, 25):
        fill_rect(im, lx, 24, lx + 3, 29, wood[2])
        vline(im, lx, 24, 29, wood[0])
        vline(im, lx + 1, 24, 28, cedar[4])
        vline(im, lx + 3, 24, 29, wood[0])
        hline(im, lx, lx + 3, 29, wood[0])

    # Draw 2 rounded horizontal oak barrels: Keg 1 (cx=8.5) & Keg 2 (cx=22.5)
    for ki, bx0 in enumerate((2, 16)):
        # Upper 3/4 barrel stave body (y=7..15, curved dome top & swelled belly)
        for y in range(7, 16):
            # Narrower at back top (y=7..8), widest at belly (y=10..13)
            inset = 2 if y == 7 else (1 if y in (8, 15) else 0)
            x_l = bx0 + inset
            x_r = bx0 + 13 - inset
            for x in range(x_l, x_r + 1):
                dx = x - (bx0 + 6.5)
                if x == x_l or x == x_r or y == 7:
                    c = wood[0]
                elif y in (8, 9):
                    # Back steel hoop curved across staves!
                    c = steel[5] if dx < -1.5 else (steel[4] if dx < 1.5 else (steel[2] if dx < 4 else steel[1]))
                    if y == 8 and abs(dx) > 3.5:
                        c = cedar[4] if dx < 0 else wood[3]
                elif y in (13, 14):
                    # Front steel hoop behind chime
                    c = steel[5] if dx < -1.5 else (steel[4] if dx < 1.5 else (steel[2] if dx < 4 else steel[1]))
                else:
                    # Curved oak staves with top-left warm sheen
                    if int(abs(dx * 2)) % 5 == 0 and y == 11:
                        c = wood[3]
                    elif dx < -2.5:
                        c = cedar[5]
                    elif dx < 0.5:
                        c = cedar[6] if y == 10 else cedar[5]
                    elif dx < 3.0:
                        c = cedar[4]
                    else:
                        c = wood[3] if dx < 4.8 else wood[2]
                px(im, x, y, c)

        # Front circular oak barrel head (cx=bx0+6.5, cy=18.5, rx=5.8, ry=5.5)
        cx = bx0 + 6.5
        cy = 18.8
        for y in range(13, 25):
            for x in range(bx0 + 1, bx0 + 13):
                dx = (x - cx) / 5.7
                dy = (y - cy) / 5.6
                d2 = dx * dx + dy * dy
                if d2 <= 1.04:
                    if d2 >= 0.78:
                        # Outer chime contour & steel hoop edge
                        c = wood[0] if (dx + dy > 0.0) else steel[2]
                    elif d2 >= 0.54:
                        # Wooden chime bevel ring
                        c = cedar[5] if (dx + dy < -0.15) else (cedar[4] if dx < 0.2 else wood[2])
                    else:
                        # Recessed oak head with horizontal board seams
                        if y in (16, 19, 21):
                            c = wood[2] if y == 16 else wood[3]
                        else:
                            c = cedar[4] if (dx + dy < 0.1) else wood[4]
                        # Inner shadow just under top chime
                        if dy < -0.42:
                            c = dwood[2]
                    px(im, x, y, c)

        # Brass spigot & tap in lower center of barrel head
        sx = bx0 + 6
        px(im, sx, 19, dwood[0])
        px(im, sx + 1, 19, dwood[0])
        hline(im, sx - 1, sx + 2, 18, yellow[4])
        px(im, sx, 18, yellow[5])  # T-handle glint
        px(im, sx, 20, yellow[4])
        px(im, sx + 1, 20, yellow[2])
        px(im, sx, 21, yellow[3])
        px(im, sx, 22, red[4] if ki == 0 else yellow[5])  # Ruby berry wine / golden mead drop!

        # Tasting cup on floor/cradle under Keg 1
        if ki == 0:
            fill_rect(im, sx - 1, 26, sx + 2, 29, cream[3])
            hline(im, sx - 1, sx + 2, 26, red[3])
            px(im, sx, 26, red[4])
            vline(im, sx - 1, 26, 29, cream[1])
            vline(im, sx + 2, 26, 29, cream[0])
            hline(im, sx - 1, sx + 2, 29, cream[0])
            px(im, sx, 27, cream[5])

        # Glass S-bend bubbling fermentation airlock on top of barrel!
        ax = bx0 + 6
        # Rubber/terracotta bung at y=6..7
        hline(im, ax, ax + 1, 7, brick[3])
        hline(im, ax, ax + 1, 6, brick[4])
        # Twin glass chambers (y=2..5) + foam bubbles
        px(im, ax, 5, glass[4])
        px(im, ax - 1, 4, glass[5])
        px(im, ax - 1, 3, glass[6])
        px(im, ax, 3, glass[3])
        px(im, ax + 1, 4, glass[5])
        px(im, ax + 2, 3, glass[6])
        px(im, ax + 1, 2, glass[4])
        px(im, ax, 1, white[6])      # CO2 bubble!
        px(im, ax + 2, 1, cream[6])  # Second bubble!

    # --- RIGHT 1 TILE (x=31..46): Wooden Preserves Press & Glass Jam/Pickle Jars ---
    # Sturdy artisan wooden worktable & lower jar rack (x=31..46, y=15..29)
    fill_rect(im, 31, 15, 46, 18, cedar[4])
    hline(im, 31, 46, 15, cedar[5])
    hline(im, 31, 46, 16, cedar[5])
    hline(im, 31, 46, 18, wood[1])
    px(im, 31, 15, wood[1])
    px(im, 46, 15, wood[1])
    # Front legs & lower shelf
    for lx in (31, 45):
        vline(im, lx, 16, 29, wood[1])
        vline(im, lx + (1 if lx == 31 else -1), 18, 29, cedar[4] if lx == 31 else wood[3])
    hline(im, 32, 45, 26, cedar[3])
    hline(im, 32, 45, 27, wood[1])

    # Compact Wooden Screw Fruit Press on left half of table (x=31..39, y=2..16)
    # Iron screw arch & T-bar handle
    hline(im, 32, 38, 2, steel[4])
    px(im, 32, 2, cedar[5])
    px(im, 38, 2, cedar[4])
    vline(im, 35, 2, 8, steel[3])
    px(im, 35, 4, steel[5])
    px(im, 35, 6, steel[5])
    # Wooden press crossbeam (x=31..39, y=5..6) & side uprights
    hline(im, 31, 39, 5, cedar[5])
    hline(im, 31, 39, 6, wood[2])
    vline(im, 32, 6, 15, wood[2])
    vline(im, 38, 6, 15, wood[1])
    # Slatted berry basket (x=33..37, y=8..14) showing crushed ruby berries between slats!
    hline(im, 33, 37, 8, cedar[4])
    for y in range(9, 15):
        for x in range(33, 38):
            if x in (33, 35, 37):
                px(im, x, y, cedar[5] if x == 33 else (cedar[4] if x == 35 else wood[3]))
            else:
                px(im, x, y, red[4] if y % 2 == 1 else red[3])
    hline(im, 32, 38, 14, steel[2])
    hline(im, 32, 39, 15, wood[2])
    px(im, 39, 15, red[4])  # Pressed berry juice spout drop!

    def draw_jar(jx: int, jy: int, fill_ramp: list[Color], lid_c1: Color, lid_c2: Color) -> None:
        """Draw a 6x8 gleaming glass preserves jar at (jx, jy)."""
        # Lid (y=jy..jy+1)
        hline(im, jx + 1, jx + 4, jy, lid_c1)
        hline(im, jx + 1, jx + 4, jy + 1, lid_c2)
        # Glass shoulder & body (y=jy+2..jy+7)
        for dy in range(2, 8):
            y = jy + dy
            for dx in range(0, 6):
                if dy in (2, 7) and dx in (0, 5):
                    continue
                x = jx + dx
                if dx in (0, 5) or dy == 7:
                    c = glass[1] if dx == 5 or dy == 7 else glass[3]
                elif dx == 1 and dy in (3, 4, 5):
                    c = white[6] if dy == 3 else glass[6]  # Crisp glass specular!
                elif dy == 2:
                    c = glass[5]
                else:
                    c = fill_ramp[4] if dx <= 2 else (fill_ramp[3] if dx == 3 else fill_ramp[2])
                px(im, x, y, c)
        # Tiny cream label square in center
        px(im, jx + 2, jy + 4, cream[6])
        px(im, jx + 3, jy + 4, cream[5])
        px(im, jx + 2, jy + 5, cream[5])
        px(im, jx + 3, jy + 5, fill_ramp[4])

    # Tabletop Ruby Berry Jam Jar (x=40..45, y=8..15)
    draw_jar(40, 8, red, cream[6], red[3])
    # Lower shelf Crisp Green Herb Pickle Jar (x=33..38, y=19..26)
    draw_jar(33, 19, fol, steel[5], steel[3])
    # Lower shelf Golden Apricot Marmalade Jar (x=39..44, y=19..26)
    draw_jar(39, 19, orange, cream[5], orange[3])

    return im


# ==============================================================================
# 3. fm-ogv2-cheese-butter-churn.png (32x32, 2x2 tiles, floor)
# ==============================================================================
def build_cheese_butter_churn() -> Image.Image:
    im = new_canvas(32, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    steel = R["steel"]
    kuro = R["kuro"]
    yellow = R["yellow"]
    orange = R["orange"]
    cream = R["cream"]
    white = R["white"]
    stone = R["stone"]
    asph = R["asphalt"]
    pave = R["pavement"]

    # Ground contact shadows
    hline(im, 1, 16, 30, pave[1])
    fill_rect(im, 2, 29, 15, 30, pave[0])
    fill_rect(im, 18, 29, 30, 30, pave[0])
    hline(im, 19, 29, 30, asph[0])

    # --- LEFT HALF (x=1..16): Screw-Post Wooden Cheese Press + Golden Cheese Wheel ---
    # Top T-bar screw handle (x=3..13, y=2..3)
    hline(im, 3, 13, 2, cedar[5])
    hline(im, 3, 13, 3, wood[2])
    for kx in (3, 13):
        px(im, kx, 1, cedar[6])
        px(im, kx, 2, cedar[4])
        px(im, kx, 3, wood[0])
    # Central threaded iron screw post (x=7..9, y=2..13)
    for y in range(2, 14):
        px(im, 7, y, steel[2] if y % 2 == 0 else steel[1])
        px(im, 8, y, steel[5] if y % 2 == 0 else steel[3])
        px(im, 9, y, kuro[0])

    # Heavy timber top crossbeam (x=1..15, y=6..8)
    hline(im, 1, 15, 6, cedar[6])
    hline(im, 1, 15, 7, cedar[4])
    hline(im, 1, 15, 8, wood[1])
    px(im, 1, 6, wood[1])
    px(im, 15, 6, wood[1])
    # Iron screw collar on crossbeam
    fill_rect(im, 6, 5, 10, 6, steel[3])
    px(im, 7, 5, steel[5])
    px(im, 6, 6, kuro[1])
    px(im, 10, 6, kuro[0])

    # Twin vertical timber uprights (x=2..4 and x=12..14, y=6..29)
    for ux, is_l in ((2, True), (12, False)):
        vline(im, ux, 6, 29, wood[0] if is_l else wood[1])
        vline(im, ux + 1, 6, 29, cedar[5] if is_l else cedar[4])
        vline(im, ux + 2, 6, 29, wood[3] if is_l else wood[0])
        hline(im, ux, ux + 2, 29, wood[0])

    # Wooden follower disc pressing down (x=5..11, y=12..13)
    hline(im, 5, 11, 12, cedar[5])
    hline(im, 5, 11, 13, wood[1])

    # Plump Golden Cheese Wheel being squeezed! (x=4..12, y=14..20)
    # 3/4 top rim of cheese wheel (y=14..15)
    hline(im, 5, 11, 14, yellow[5])
    px(im, 5, 14, cream[6])
    px(im, 6, 14, cream[5])
    hline(im, 4, 12, 15, yellow[4])
    px(im, 4, 15, orange[2])
    px(im, 12, 15, orange[1])
    # Rounded golden rind front face (y=16..20)
    for y in range(16, 21):
        for x in range(4, 13):
            if y == 20 and x in (4, 12):
                continue
            if x == 4:
                c = orange[2]
            elif x == 12 or y == 20:
                c = orange[1] if x > 8 else orange[2]
            elif x <= 6:
                c = yellow[5] if y <= 17 else yellow[4]
            elif x <= 9:
                c = yellow[4] if y <= 18 else yellow[3]
            else:
                c = orange[4] if y <= 18 else orange[3]
            px(im, x, y, c)
    # Authentic cheese wheel dimples / eyes
    px(im, 7, 17, orange[4])
    px(im, 9, 18, orange[3])
    px(im, 6, 18, yellow[3])

    # Press drain bed & apron (x=1..15, y=20..23)
    hline(im, 1, 4, 20, cedar[5])
    hline(im, 12, 15, 20, cedar[4])
    hline(im, 1, 15, 21, cedar[5])
    hline(im, 1, 15, 22, wood[3])
    hline(im, 1, 15, 23, wood[0])
    px(im, 1, 20, wood[1])
    px(im, 15, 20, wood[0])
    # Whey drain spout & creamy drip into stoneware catch bowl (x=6..10, y=23..29)
    px(im, 8, 23, cedar[4])
    px(im, 8, 24, cream[6])  # Falling whey droplet!
    hline(im, 6, 10, 26, cream[6])
    px(im, 5, 26, stone[4])
    px(im, 11, 26, stone[2])
    for x in range(5, 12):
        px(im, x, 27, stone[5] if x <= 7 else (stone[3] if x <= 9 else stone[1]))
    for x in range(6, 11):
        px(im, x, 28, stone[2] if x <= 8 else stone[0])
    hline(im, 6, 10, 29, stone[0])

    # --- RIGHT HALF (x=18..30): Tall Coopered Wooden Plunger Butter Churn ---
    # Vertical wooden plunger dasher pole (x=23..24, y=1..11)
    hline(im, 22, 25, 1, cedar[6])
    hline(im, 22, 25, 2, wood[2])
    for y in range(3, 12):
        px(im, 23, y, cedar[5])
        px(im, 24, y, wood[2])

    # Tapered coopered cedar churn body (y=10..29)
    # 3/4 elliptical recessed wooden top lid (x=20..27, y=10..12)
    hline(im, 21, 26, 10, wood[1])
    hline(im, 20, 27, 11, cedar[5])
    hline(im, 20, 27, 12, cedar[4])
    px(im, 20, 11, wood[1])
    px(im, 27, 11, wood[0])
    # Rich whipped cream/butter collar frothing around plunger hole!
    hline(im, 22, 25, 10, cream[6])
    hline(im, 21, 26, 11, cream[5])
    px(im, 22, 11, white[6])
    px(im, 23, 11, white[6])
    px(im, 24, 12, cream[6])

    # Tapered stave body from y=12..29 (widening smoothly from x=20..27 to x=18..29)
    for y in range(12, 30):
        if y <= 16:
            xl, xr = 20, 27
        elif y <= 22:
            xl, xr = 19, 28
        elif y <= 28:
            xl, xr = 18, 29
        else:
            xl, xr = 19, 28  # Curved bottom arc!

        cx = (xl + xr) / 2.0
        half = (xr - xl) / 2.0
        # Steel hoops at y=14..15, y=20..21, y=26..27 (slightly curved down in center)
        for x in range(xl, xr + 1):
            dx = (x - cx) / max(half, 1.0)
            curve = 1 if abs(dx) < 0.55 else 0
            is_hoop = (y - curve) in (14, 20, 26)
            if x == xl or x == xr or y == 29:
                c = kuro[0] if is_hoop else wood[0]
            elif is_hoop:
                if dx < -0.45:
                    c = steel[4]
                elif dx < -0.05:
                    c = steel[6]
                elif dx < 0.35:
                    c = steel[4]
                else:
                    c = steel[2]
            else:
                # Coopered vertical cedar staves with subtle seam lines
                if x in (21, 24, 26) and y % 4 == 0:
                    c = cedar[2] if x < 25 else wood[2]
                elif dx < -0.5:
                    c = cedar[4]
                elif dx < -0.1:
                    c = cedar[6] if y < 23 else cedar[5]
                elif dx < 0.3:
                    c = cedar[4]
                elif dx < 0.65:
                    c = cedar[3]
                else:
                    c = cedar[2]
            px(im, x, y, c)

    return im


# ==============================================================================
# 4. fm-ogv2-seed-potting-bench.png (48x32, 3x2 tiles, wall)
# ==============================================================================
def build_seed_potting_bench() -> Image.Image:
    im = new_canvas(48, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    steel = R["steel"]
    kuro = R["kuro"]
    brick = R["brick"]
    fol = R["foliage"]
    teal = R["teal"]
    straw = R["straw"]
    soil = R["soil"]
    yellow = R["yellow"]
    orange = R["orange"]
    red = R["red"]
    pink = R["pink"]
    cream = R["cream"]
    cwhite = R["coolwhite"]
    glass = R["glass"]
    asph = R["asphalt"]
    pave = R["pavement"]

    # Ground contact shadow
    hline(im, 2, 45, 30, pave[1])
    fill_rect(im, 3, 29, 44, 30, pave[0])
    for lx in (3, 4, 5, 42, 43, 44):
        px(im, lx, 30, asph[0])

    # --- BACK PEGBOARD & TOP CAP LEDGE (x=3..44, y=1..12) ---
    fill_rect(im, 4, 3, 43, 12, wood[3])
    # Pegboard grid dots & warm wood back texture
    for y in range(4, 12):
        for x in range(5, 43):
            if (x + y) % 7 == 0:
                px(im, x, y, cedar[3])
            if x % 4 == 1 and y % 3 == 2:
                px(im, x, y, dwood[1])
    # Pegboard side posts & top ledge (y=1..3)
    vline(im, 3, 2, 12, wood[0])
    vline(im, 4, 3, 12, cedar[4])
    vline(im, 43, 3, 12, wood[2])
    vline(im, 44, 2, 12, wood[0])
    hline(im, 2, 45, 1, cedar[5])
    hline(im, 2, 45, 2, cedar[4])
    hline(im, 2, 45, 3, wood[1])
    px(im, 2, 1, wood[1])
    px(im, 45, 1, wood[0])

    # Tiny clay pot + sprout & glass mister bottle on top ledge (non-boxy top break!)
    fill_rect(im, 7, 0, 9, 1, brick[4])
    px(im, 7, 0, brick[5])
    px(im, 8, 0, fol[5])
    px(im, 40, 0, glass[5])
    px(im, 41, 0, glass[3])

    # Hanging tools on pegboard:
    # 1) Hand trowel (x=8..10, y=4..10)
    vline(im, 9, 4, 6, red[4])
    px(im, 8, 4, red[2])
    fill_rect(im, 8, 7, 10, 9, steel[4])
    px(im, 8, 7, steel[6])
    px(im, 9, 10, steel[5])
    # 2) Pruning shears (x=14..18, y=4..10)
    px(im, 14, 4, orange[4])
    px(im, 15, 5, orange[4])
    px(im, 18, 4, orange[3])
    px(im, 17, 5, orange[3])
    px(im, 16, 6, kuro[1])
    px(im, 15, 7, steel[5])
    px(im, 17, 7, steel[4])
    px(im, 15, 8, steel[6])
    px(im, 16, 9, steel[3])
    # 3) Twine spool (x=22..25, y=5..9)
    hline(im, 22, 25, 5, wood[2])
    fill_rect(im, 22, 6, 25, 8, straw[4])
    vline(im, 22, 6, 8, straw[5])
    vline(im, 25, 6, 8, straw[2])
    hline(im, 22, 25, 9, wood[1])
    px(im, 24, 10, straw[4])
    # 4) Seed packets clipped on twine (x=29..33 & x=35..39, y=4..9)
    hline(im, 28, 41, 4, straw[3])
    for sx, icon_c in ((29, pink[4]), (35, yellow[4])):
        fill_rect(im, sx, 5, sx + 3, 8, cream[5])
        vline(im, sx, 5, 8, cream[6])
        vline(im, sx + 3, 5, 8, cream[2])
        px(im, sx + 1, 6, icon_c)
        px(im, sx + 2, 7, fol[4])

    # --- LOWER BENCH LEGS, SHELF & BURLAP POTTING-SOIL SACK (y=19..30) ---
    # Back shadow & lower slatted shelf (y=26..28)
    fill_rect(im, 5, 20, 42, 27, dwood[1])
    hline(im, 5, 42, 26, cedar[3])
    hline(im, 5, 42, 27, wood[2])
    hline(im, 5, 42, 28, wood[0])

    # Front workbench apron & utility drawer (y=18..21)
    hline(im, 2, 45, 18, cedar[4])
    fill_rect(im, 3, 19, 44, 21, wood[3])
    hline(im, 3, 44, 21, wood[0])
    # Center seed drawer (x=18..29, y=19..21)
    fill_rect(im, 18, 19, 29, 20, cedar[3])
    vline(im, 18, 19, 20, wood[1])
    vline(im, 29, 19, 20, wood[1])
    px(im, 23, 20, yellow[4])
    px(im, 24, 20, yellow[3])

    # Sturdy front legs (x=3..5 and x=42..44, y=19..30)
    for lx, is_l in ((3, True), (42, False)):
        vline(im, lx, 19, 30, wood[0] if is_l else wood[1])
        vline(im, lx + 1, 19, 30, cedar[5] if is_l else cedar[4])
        vline(im, lx + 2, 19, 30, wood[2] if is_l else wood[0])
        hline(im, lx, lx + 2, 30, wood[0])

    # Plump slumped Burlap Potting-Soil Sack underneath (x=8..21, y=20..29)
    for y in range(21, 30):
        inset = 2 if y == 21 else (1 if y in (22, 29) else 0)
        xl, xr = 8 + inset, 21 - inset
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 29:
                c = straw[0]
            elif x <= xl + 2:
                c = straw[5] if (x + y) % 2 == 0 else straw[4]
            elif x <= xl + 7:
                c = straw[4] if (x + y) % 3 != 0 else straw[3]
            else:
                c = straw[2] if x < xr - 1 else straw[1]
            px(im, x, y, c)
    # Open rolled burlap cuff & rich dark potting soil peeking inside!
    hline(im, 10, 19, 20, straw[4])
    hline(im, 11, 18, 21, soil[1])
    hline(im, 12, 17, 22, soil[0])
    hline(im, 10, 19, 22, straw[5])
    px(im, 11, 21, soil[2])
    px(im, 16, 21, soil[1])
    # Green sprout emblem printed on burlap belly
    px(im, 14, 25, fol[3])
    px(im, 15, 25, fol[4])
    px(im, 14, 26, fol[4])
    px(im, 15, 24, fol[5])

    # Spare stacked terracotta pots & bulb crate on lower right shelf (x=26..40, y=22..28)
    for py, pc in ((22, brick[5]), (23, brick[3]), (24, brick[5]), (25, brick[4]), (26, brick[2]), (27, brick[1])):
        hline(im, 27, 31, py, pc)
        px(im, 27, py, brick[6] if py in (22, 24) else brick[5])
        px(im, 31, py, brick[1])
    fill_rect(im, 33, 23, 40, 27, cedar[3])
    hline(im, 33, 40, 23, cedar[5])
    hline(im, 33, 40, 25, wood[2])
    vline(im, 33, 23, 27, wood[1])
    vline(im, 40, 23, 27, wood[0])
    hline(im, 34, 39, 22, straw[4])

    # --- 3/4 PLANK TABLETOP (x=2..45, y=12..17) ---
    for y in range(12, 18):
        for x in range(2, 46):
            if x in (2, 45):
                c = wood[1] if x == 2 else wood[0]
            elif y == 12:
                c = cedar[5]
            elif y == 15:
                c = wood[3]  # Plank seam across 3/4 tabletop
            else:
                c = cedar[5] if (x + y) % 11 == 0 else (cedar[4] if y < 15 else cedar[3])
            px(im, x, y, c)
    # Loose dark potting soil crumbs spilled near pots (x=11..16, y=14..16)
    for sx, sy, sc in ((12, 15, soil[1]), (13, 15, soil[0]), (14, 16, soil[2]), (11, 16, soil[1]), (15, 15, soil[2])):
        px(im, sx, sy, sc)

    # --- TABLETOP PROPS ---
    # 1) Terracotta Flowerpots on left (x=4..14, y=8..16)
    # Taller potted plant (x=4..10, y=10..16)
    hline(im, 4, 10, 10, brick[5])
    hline(im, 4, 10, 11, brick[3])
    px(im, 4, 10, brick[6])
    px(im, 10, 10, brick[1])
    hline(im, 5, 9, 10, soil[1])
    for y in range(12, 17):
        xl = 5
        xr = 9
        for x in range(xl, xr + 1):
            c = brick[5] if x == 5 else (brick[4] if x <= 7 else (brick[3] if x == 8 else brick[1]))
            if y == 16:
                c = brick[1]
            px(im, x, y, c)
    # Lush seedling leaves in pot 1
    for lx, ly, lc in (
        (7, 9, fol[4]), (6, 8, fol[5]), (5, 8, fol[6]), (8, 8, fol[4]), (9, 8, fol[5]),
        (7, 7, fol[6]), (6, 7, fol[5]), (8, 7, pink[4]),
    ):
        px(im, lx, ly, lc)

    # Smaller terracotta pot beside it (x=10..14, y=12..16)
    hline(im, 10, 14, 12, brick[6])
    hline(im, 11, 13, 12, soil[1])
    hline(im, 10, 14, 13, brick[3])
    for y in range(14, 17):
        px(im, 11, y, brick[5])
        px(im, 12, y, brick[4])
        px(im, 13, y, brick[2] if y < 16 else brick[0])
    hline(im, 11, 13, 16, brick[1])

    # 2) Green Seedling Cell Tray in center (x=16..31, y=10..16)
    fill_rect(im, 16, 12, 31, 16, kuro[1])
    hline(im, 16, 31, 16, kuro[0])
    vline(im, 16, 12, 16, kuro[2])
    vline(im, 31, 12, 16, kuro[0])
    # 2x4 soil cells + 8 perky green baby seedlings!
    for ci, cx in enumerate((18, 21, 25, 28)):
        for ry in (13, 15):
            px(im, cx, ry, soil[1])
            px(im, cx + 1, ry, soil[0])
            # Sprout leaves above each cell!
            px(im, cx, ry - 1, fol[5])
            px(im, cx + 1, ry - 1, fol[3])
            px(im, cx - (ci % 2), ry - 2, fol[6])
            if ry == 13:
                px(im, cx + 1, ry - 2, fol[4])

    # 3) Vintage Teal Tin Watering Can on right (x=32..45, y=7..16)
    # Arched handle over top & back (x=38..45, y=7..14)
    hline(im, 39, 43, 7, teal[4])
    px(im, 38, 8, teal[4])
    px(im, 44, 8, teal[2])
    vline(im, 45, 9, 13, teal[2])
    px(im, 44, 14, teal[1])
    # Cylindrical teal can body (x=37..43, y=9..16)
    hline(im, 38, 42, 9, teal[1])
    px(im, 37, 9, teal[4])
    px(im, 43, 9, teal[2])
    for y in range(10, 17):
        for x in range(37, 44):
            if x == 37:
                c = teal[3]
            elif x == 38:
                c = cwhite[5] if y <= 14 else teal[5]
            elif x in (39, 40):
                c = teal[4] if x == 39 else teal[3]
            elif x in (41, 42):
                c = teal[2] if x == 41 else teal[1]
            else:
                c = teal[0]
            if y == 16:
                c = teal[0] if x >= 40 else teal[1]
            px(im, x, y, c)
    # Diagonal spout & brass sprinkler rose head pointing left (x=32..36, y=9..14)
    px(im, 36, 14, teal[3])
    px(im, 35, 13, teal[4])
    px(im, 36, 13, teal[2])
    px(im, 34, 12, teal[4])
    px(im, 35, 12, teal[2])
    px(im, 33, 11, teal[5])
    px(im, 34, 11, teal[3])
    # Brass rose head (x=32..33, y=9..11)
    px(im, 32, 9, yellow[5])
    px(im, 33, 9, yellow[4])
    px(im, 32, 10, yellow[4])
    px(im, 31, 10, yellow[5])
    px(im, 32, 11, yellow[2])

    return im


# ==============================================================================
# 5. fm-ogv2-chicken-coop.png (48x48, 3x3 tiles, floor)
# ==============================================================================
def build_chicken_coop() -> Image.Image:
    im = new_canvas(48, 48)
    wood = R["wood"]
    cedar = R["cedar"]
    dwood = R["darkwood"]
    rtile = R["rooftile"]
    brick = R["brick"]
    red = R["red"]
    cream = R["cream"]
    kinari = R["kinari"]
    white = R["white"]
    straw = R["straw"]
    yellow = R["yellow"]
    steel = R["steel"]
    kuro = R["kuro"]
    asph = R["asphalt"]
    pave = R["pavement"]

    # Ground contact shadow under stilts, ramp foot & under-coop space
    fill_ellipse(im, 20.5, 42.5, 16.5, 3.2, pave[1])
    fill_ellipse(im, 20.0, 42.5, 13.0, 2.2, pave[0])
    fill_rect(im, 17, 45, 27, 46, pave[0])
    for sx in (6, 7, 8, 31, 32, 33):
        px(im, sx, 44, asph[0])

    # Scattered golden straw & grain specks on ground around ramp
    for gx, gy, gc in (
        (14, 43, straw[4]), (15, 43, straw[5]), (13, 44, yellow[4]),
        (29, 44, straw[4]), (30, 45, straw[3]), (16, 45, yellow[5]),
        (28, 42, yellow[4]), (10, 42, straw[3]),
    ):
        px(im, gx, gy, gc)

    # --- BACK STILTS & COZY CHICK FEEDER UNDER HUTCH (y=35..43) ---
    for bx in (10, 28):
        vline(im, bx, 35, 41, wood[0])
        vline(im, bx + 1, 35, 41, wood[2])
        hline(im, bx, bx + 1, 41, wood[0])
    # Red chick feeder dish under left side of coop (x=12..16, y=39..42)
    hline(im, 12, 16, 39, yellow[5])
    px(im, 13, 39, yellow[4])
    px(im, 15, 39, straw[5])
    hline(im, 11, 17, 40, red[4])
    hline(im, 11, 17, 41, red[2])
    px(im, 11, 40, red[5])
    hline(im, 12, 16, 42, red[0])

    # --- RAISED TIMBER HUTCH WALLS (x=5..34, y=18..35) ---
    fill_rect(im, 5, 19, 34, 34, cedar[4])
    # Horizontal cedar lap siding
    for y in range(19, 35):
        if y % 3 == 1:
            hline(im, 8, 31, y, cedar[5])
        elif y % 3 == 2:
            hline(im, 8, 31, y, cedar[4])
        else:
            hline(im, 8, 31, y, wood[3])
    # Shadow right under roof eaves (y=19..20)
    hline(im, 5, 34, 19, wood[1])
    hline(im, 8, 31, 20, wood[2])

    # Corner painted/cedar posts (x=5..7 and x=32..34)
    vline(im, 5, 19, 44, wood[0])
    vline(im, 6, 19, 44, cedar[6])
    vline(im, 7, 19, 44, cedar[4])
    vline(im, 32, 19, 44, cedar[4])
    vline(im, 33, 19, 44, wood[3])
    vline(im, 34, 19, 44, wood[0])
    hline(im, 5, 7, 44, wood[0])
    hline(im, 32, 34, 44, wood[0])
    # Heavy floor sill beam (y=34..35)
    hline(im, 5, 34, 34, cedar[5])
    hline(im, 5, 34, 35, wood[0])
    # Re-open front stilt legs cleanly below y=35
    for sx in (6, 32):
        px(im, sx, 35, cedar[5] if sx == 6 else cedar[4])

    # Cute Coop Wire-Mesh Window on left (x=9..16, y=22..29)
    fill_rect(im, 9, 22, 16, 28, cream[5])
    hline(im, 9, 16, 22, cream[6])
    vline(im, 9, 22, 28, cream[6])
    vline(im, 16, 22, 28, cream[2])
    fill_rect(im, 10, 23, 15, 27, kuro[0])
    # Wire mesh crosshatch glint
    for wy in range(23, 28):
        for wx in range(10, 16):
            if (wx + wy) % 2 == 0:
                px(im, wx, wy, steel[3] if wx < 14 else kuro[2])
    # Window wooden sill (y=29)
    hline(im, 8, 17, 29, cedar[5])
    hline(im, 9, 16, 30, wood[2])

    # Tiny Arched Pop-Hole Chicken Door on right-center (x=20..29, y=22..34)
    # Outer cream/cedar arch trim
    for y in range(22, 34):
        for x in range(20, 30):
            if y == 22 and x in (20, 21, 28, 29):
                continue
            if y == 23 and x in (20, 29):
                continue
            px(im, x, y, cream[5] if x < 26 else cream[3])
    # Dark arched interior doorway (x=21..28, y=23..33)
    for y in range(23, 34):
        for x in range(21, 29):
            if y == 23 and x in (21, 22, 27, 28):
                continue
            if y == 24 and x in (21, 28):
                continue
            px(im, x, y, dwood[0] if y < 31 else dwood[1])
    # Warm golden straw peeking inside threshold (y=32..33)
    hline(im, 22, 27, 32, straw[3])
    hline(im, 21, 28, 33, straw[4])
    px(im, 23, 32, straw[5])
    px(im, 26, 33, yellow[4])

    # --- SIDE NESTING BOX WITH OPEN LID & 3 WARM EGGS (x=34..46, y=14..37) ---
    # Diagonal wooden brace under nesting box (x=34..39, y=34..38)
    for i in range(5):
        px(im, 34 + i, 38 - i, wood[2])
        px(im, 34 + i, 37 - i, cedar[4])
    # Lower box planks (x=34..45, y=25..34)
    fill_rect(im, 34, 25, 45, 33, cedar[4])
    hline(im, 35, 44, 28, wood[2])
    hline(im, 35, 44, 31, wood[2])
    hline(im, 35, 44, 26, cedar[5])
    vline(im, 45, 20, 34, wood[0])
    vline(im, 44, 25, 33, wood[2])
    hline(im, 34, 45, 34, wood[0])

    # Open Nest Interior filled with fluffy golden straw (x=34..44, y=19..25)
    fill_rect(im, 34, 19, 44, 25, dwood[1])
    for y in range(20, 26):
        for x in range(35, 45):
            c = straw[4] if (x + y) % 2 == 0 else straw[3]
            if y == 25:
                c = straw[5] if x % 3 != 0 else yellow[4]
            elif y == 20:
                c = straw[2]
            px(im, x, y, c)
    # Loose straw wisps overhanging front lip of nest box!
    px(im, 37, 26, straw[5])
    px(im, 41, 26, yellow[4])
    px(im, 42, 26, straw[4])

    # 3 Warm Farm Eggs nestled in the golden straw!
    # Egg 1 (left, cream-white: x=36..38, y=21..24)
    for ex, ey, eramp in (
        (36, 21, cream),
        (39, 20, kinari),
        (42, 21, cream),
    ):
        px(im, ex + 1, ey, eramp[-1])
        px(im, ex, ey + 1, eramp[-1])
        px(im, ex + 1, ey + 1, white[6] if eramp is cream else cream[6])
        px(im, ex + 2, ey + 1, eramp[-2])
        px(im, ex, ey + 2, eramp[-2])
        px(im, ex + 1, ey + 2, eramp[-2])
        px(im, ex + 2, ey + 2, eramp[-3])
        px(im, ex + 1, ey + 3, eramp[-4])

    # Propped-open slanted nesting-box lid (x=34..46, y=14..19)
    for y in range(14, 20):
        xl = 34
        xr = 45 + (1 if y in (16, 17) else 0)
        for x in range(xl, xr + 1):
            if y == 14 or x == xr:
                c = rtile[0]
            elif y == 19:
                c = cedar[5] if x < 43 else wood[2]
            elif y == 15:
                c = brick[6] if x < 41 else rtile[4]
            else:
                c = rtile[3] if (x + y) % 3 != 0 else brick[4]
            px(im, x, y, c)

    # --- PITCHED RED-SHINGLE 3/4 ROOF (x=2..37, y=1..18) ---
    # Cute rooftop vent cupola + wooden finial at center ridge (x=17..22, y=1..4)
    hline(im, 18, 21, 1, rtile[0])
    hline(im, 17, 22, 2, brick[5])
    px(im, 18, 2, rtile[5])
    hline(im, 17, 22, 3, cedar[5])
    px(im, 19, 3, dwood[1])
    px(im, 20, 3, dwood[1])

    # Ridge beam (x=4..35, y=3..5)
    hline(im, 5, 34, 3, rtile[0])
    hline(im, 4, 35, 4, cedar[6])
    hline(im, 4, 35, 5, wood[2])
    px(im, 4, 4, wood[1])
    px(im, 35, 4, wood[0])

    # Staggered scalloped red roof shingles (y=6..17, flaring gently from x=3..36 to x=2..37)
    for y in range(6, 18):
        xl = 3 if y < 11 else 2
        xr = 36 if y < 11 else 37
        course = (y - 6) // 3
        row_in = (y - 6) % 3
        offset = (course % 2) * 2
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c = rtile[0]
                px(im, x, y, c)
                continue
            sx = (x + offset) % 4
            light_bias = 1 if x < 18 else (0 if x < 28 else -1)
            if row_in == 0:
                c = brick[6] if (sx in (1, 2) and light_bias >= 0) else rtile[4]
            elif row_in == 1:
                if sx == 0:
                    c = rtile[1]  # Vertical shingle joint
                else:
                    c = brick[4] if light_bias >= 0 else rtile[3]
            else:
                # Scalloped bottom overlap shadow
                if sx in (0, 3):
                    c = rtile[0] if light_bias < 0 else rtile[1]
                else:
                    c = rtile[2] if light_bias >= 0 else rtile[1]
            px(im, x, y, c)

    # Warm cedar eaves trim along y=18
    hline(im, 2, 37, 18, cedar[5])
    hline(im, 28, 37, 18, cedar[4])
    px(im, 2, 18, wood[0])
    px(im, 37, 18, wood[0])

    # --- DESCENDING WOODEN CHICKEN RAMP LADDER (x=18..29, y=34..46) ---
    for dy in range(0, 13):
        y = 34 + dy
        shift = dy // 4  # Gentle forward-left perspective angle (0..3px)
        xl = 21 - shift
        xr = 28 - shift
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c = wood[0] if x == xr else wood[1]
            elif dy in (2, 5, 8, 11):
                # Raised horizontal wooden cleat rungs!
                c = cedar[6] if x < xr - 2 else cedar[5]
            elif dy in (3, 6, 9, 12):
                c = wood[2]  # Drop shadow right below each cleat
            else:
                c = cedar[4] if (x - xl) != 3 else wood[3]
            px(im, x, y, c)
    hline(im, 18, 25, 46, wood[0])

    return im


# ==============================================================================
# 6. fm-ogv2-hay-trough.png (48x32, 3x2 tiles, floor)
# ==============================================================================
def build_hay_trough() -> Image.Image:
    im = new_canvas(48, 32)
    wood = R["wood"]
    cedar = R["cedar"]
    kuro = R["kuro"]
    steel = R["steel"]
    straw = R["straw"]
    yellow = R["yellow"]
    orange = R["orange"]
    brick = R["brick"]
    glass = R["glass"]
    teal = R["teal"]
    white = R["white"]
    cwhite = R["coolwhite"]
    asph = R["asphalt"]
    pave = R["pavement"]

    # Ground contact shadows
    hline(im, 2, 46, 30, pave[1])
    fill_rect(im, 2, 29, 30, 30, pave[0])
    fill_rect(im, 35, 29, 46, 30, pave[0])
    for ax in (3, 4, 7, 8, 24, 25, 28, 29, 38, 39, 43, 44):
        px(im, ax, 29, asph[0])

    # --- RIGHT BACK: TIED SQUARE HAY BALE (x=30..43, y=9..24) ---
    # 3/4 Top face of hay bale (y=9..14, x=31..42)
    for y in range(9, 15):
        xl = 31 if y > 9 else 32
        xr = 42 if y > 9 else 41
        for x in range(xl, xr + 1):
            if y == 9:
                c = straw[1]
            elif (x + y * 2) % 5 == 0:
                c = yellow[5] if x < 38 else straw[5]
            else:
                c = straw[5] if y <= 11 else straw[4]
            px(im, x, y, c)
    # Front & side compressed hay faces (y=14..23, x=30..43)
    for y in range(14, 24):
        for x in range(30, 44):
            if y == 23 and x in (30, 43):
                continue
            if x == 30 or x == 43 or y == 23:
                c = straw[0]
            elif x >= 40:
                # Shaded right side plane of bale
                c = straw[2] if y % 2 == 0 else straw[1]
            else:
                # Front layered straw cuts
                if y == 14:
                    c = yellow[4]
                elif (x + y) % 4 == 0:
                    c = yellow[3]
                elif y % 2 == 0:
                    c = straw[3]
                else:
                    c = straw[2]
            px(im, x, y, c)
    # Wispy straw stalks poking organically from bale sides
    px(im, 44, 15, straw[4])
    px(im, 44, 12, straw[5])
    px(im, 31, 8, straw[4])
    px(im, 37, 8, yellow[4])
    # Two taut sisal binding twines cinching the bale (x=33 and x=38)
    for tx in (33, 38):
        for y in range(9, 24):
            c = orange[4] if y <= 14 else (orange[3] if y <= 19 else brick[2])
            px(im, tx, y, c)
        px(im, tx, 9, straw[1])  # Cinched notch at top!

    # --- LEFT & CENTER: ROUGH-HEWN TIMBER MANGER + OVERFLOWING GOLDEN HAY (x=2..30) ---
    # Flared X-frame / trestle end legs at x=2..8 and x=24..30 (y=13..29)
    for lx0 in (2, 24):
        # Two crossed diagonal rough-hewn timbers forming X-manger legs!
        for i in range(16):
            y = 14 + i
            x_a = lx0 + (i * 5) // 15
            x_b = lx0 + 5 - (i * 5) // 15
            px(im, x_a, y, wood[0])
            px(im, x_a + 1, y, cedar[4] if lx0 == 2 else wood[4])
            px(im, x_b, y, cedar[5] if i < 8 else wood[3])
            px(im, x_b + 1, y, wood[0])
        # Iron pivot bolt at center of X (y=21..22)
        px(im, lx0 + 2, 21, kuro[0])
        px(im, lx0 + 3, 21, steel[5])
        px(im, lx0 + 3, 22, kuro[1])

    # Trapezoidal rough-hewn trough body (x=4..28 at top y=15, tapering to x=6..26 at y=24)
    for y in range(15, 25):
        taper = (y - 15) // 4
        xl = 4 + taper
        xr = 28 - taper
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 24:
                c = wood[0]
            elif y == 15:
                c = cedar[5]
            elif y == 19:
                c = wood[1]  # Split-log plank seam
            elif y in (16, 20):
                c = cedar[4] if x < 20 else wood[4]
            else:
                c = wood[4] if (x + y) % 6 != 0 else wood[3]
            px(im, x, y, c)

    # Wrought-iron binding straps on trough front (x=10, x=22)
    for sx in (10, 22):
        vline(im, sx, 15, 24, kuro[1])
        px(im, sx, 17, steel[4])
        px(im, sx, 22, steel[4])

    # Billowing fluffy golden hay overflowing the manger! (x=2..30, y=6..18)
    hay_mounds = [
        (7.5, 12.2, 5.2, 4.6),
        (15.5, 11.2, 6.2, 5.2),
        (23.5, 12.0, 5.5, 4.6),
    ]
    for mcx, mcy, mrx, mry in hay_mounds:
        for y in range(6, 17):
            for x in range(2, 31):
                dx = (x - mcx) / mrx
                dy = (y - mcy) / mry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if d2 >= 0.76 and dy < 0.2:
                        c = straw[1] if dx > 0.2 else straw[2]
                    elif dy < -0.35 and dx < 0.3:
                        c = straw[5] if (x + y) % 2 == 0 else yellow[5]
                    elif dy < 0.15:
                        c = yellow[4] if (x * 3 + y) % 4 == 0 else straw[4]
                    else:
                        c = straw[3] if (x + y) % 3 != 0 else straw[2]
                    px(im, x, y, c)

    # Spiky organic hay wisps breaking top silhouette & spilling over front timber rim!
    wisps = [
        # Top spiky straw tips
        (5, 7, straw[5]), (6, 8, yellow[5]), (12, 6, straw[5]), (13, 7, yellow[5]),
        (16, 5, straw[4]), (17, 6, straw[5]), (21, 6, yellow[4]), (25, 7, straw[5]),
        (28, 9, straw[4]), (2, 11, straw[4]), (30, 11, straw[3]),
        # Front hay locks spilling down over the wooden manger rim (y=15..19)!
        (7, 15, straw[5]), (8, 15, yellow[4]), (8, 16, straw[4]), (7, 17, straw[5]), (8, 17, straw[2]),
        (15, 15, yellow[5]), (16, 15, straw[5]), (16, 16, yellow[4]), (17, 16, straw[4]),
        (16, 17, straw[5]), (17, 18, straw[3]), (15, 17, straw[2]),
        (24, 15, straw[4]), (25, 16, yellow[4]), (24, 16, straw[5]), (25, 17, straw[3]),
    ]
    for wx, wy, wc in wisps:
        px(im, wx, wy, wc)

    # --- RIGHT FRONT: GALVANIZED STEEL WATER BUCKET (x=35..46, y=17..30) ---
    # Tapered round metal pail (x=36..46 at y=18..20, tapering to x=37..45 at y=28..29)
    for y in range(19, 30):
        xl = 36 if y <= 23 else 37
        xr = 46 if y <= 23 else 45
        if y == 29:
            xl, xr = 38, 44
        cx = (xl + xr) / 2.0
        half = max((xr - xl) / 2.0, 1.0)
        for x in range(xl, xr + 1):
            dx = (x - cx) / half
            if x == xl or x == xr or y == 29:
                c = kuro[0] if x == xr or y == 29 else steel[1]
            elif y == 23 and abs(dx) < 0.75:
                # Galvanized horizontal rib ring
                c = steel[6] if dx < -0.1 else (steel[4] if dx < 0.4 else steel[2])
            elif dx < -0.55:
                c = steel[4]
            elif dx < -0.15:
                c = cwhite[5] if y <= 25 else steel[6]  # Bright vertical metal sheen!
            elif dx < 0.25:
                c = steel[5] if y <= 22 else steel[4]
            elif dx < 0.65:
                c = steel[3]
            else:
                c = steel[2]
            px(im, x, y, c)

    # 3/4 Elliptical open rim & cool shimmering water surface (x=36..46, y=17..20)
    hline(im, 38, 44, 17, steel[2])
    px(im, 37, 18, steel[4])
    px(im, 45, 18, steel[2])
    px(im, 36, 19, steel[5])
    px(im, 46, 19, steel[1])
    hline(im, 37, 45, 20, steel[6])
    px(im, 44, 20, steel[4])
    px(im, 45, 20, steel[2])
    # Shimmering cool water inside bucket mouth (y=18..19, x=38..44)
    hline(im, 38, 44, 18, glass[4])
    hline(im, 37, 45, 19, glass[5])
    px(im, 36, 19, steel[5])
    px(im, 46, 19, steel[1])
    px(im, 39, 18, glass[6])
    px(im, 40, 18, white[6])  # Crisp water ripple sparkle!
    px(im, 42, 19, teal[4])

    # Curved wire bail handle resting over front-left of bucket (x=35..40, y=19..24)
    px(im, 36, 20, kuro[1])
    px(im, 35, 21, steel[4])
    px(im, 35, 22, steel[5])
    px(im, 36, 23, cedar[5])  # Small turned wooden bail grip!
    px(im, 37, 23, cedar[4])
    px(im, 38, 23, steel[3])

    # Loose straw wisps on floor in front of trough & bale
    for fx, fy, fc in ((11, 29, straw[4]), (12, 29, yellow[4]), (31, 28, straw[4]), (32, 29, straw[3])):
        px(im, fx, fy, fc)

    return im


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = [
        ("fm-ogv2-shipping-bin.png", build_shipping_bin),
        ("fm-ogv2-artisan-kegs.png", build_artisan_kegs),
        ("fm-ogv2-cheese-butter-churn.png", build_cheese_butter_churn),
        ("fm-ogv2-seed-potting-bench.png", build_seed_potting_bench),
        ("fm-ogv2-chicken-coop.png", build_chicken_coop),
        ("fm-ogv2-hay-trough.png", build_hay_trough),
    ]
    for filename, fn in targets:
        im = fn()
        out_path = OUT_DIR / filename
        im.save(out_path, format="PNG")
        print(f"Wrote {out_path} ({im.width}x{im.height})")


if __name__ == "__main__":
    main()
