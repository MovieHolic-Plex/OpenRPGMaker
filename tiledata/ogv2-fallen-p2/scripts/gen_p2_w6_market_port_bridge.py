#!/usr/bin/env python3
"""
object-gen-v2 Carbon Medium 1-Pass generator — Wave 6 (Fallen Star / beodeul_city P2):
Produces 6 medieval-fantasy market, fishing port, and mountain stone bridge sprites (1x RGBA PNGs):
  1. fs-p2-bd-walled-market-hitching-rail.png  (48x32 = 3x2 tiles)
  2. fs-p2-bd-walled-market-trough.png         (32x32 = 2x2 tiles)
  3. fs-p2-bd-walled-market-toll-booth.png     (32x64 = 2x4 tiles)
  4. fs-p2-bd-fishing-port-drying-rack-b.png   (48x32 = 3x2 tiles)
  5. fs-p2-bd-fishing-port-upturned-boat.png   (32x32 = 2x2 tiles)
  6. fs-p2-bd-mountain-pass-stone-bridge.png   (80x64 = 5x4 tiles)

All pixels strictly locked to harness/object-gen-v2/palettes/fable-city.json,
binary alpha {0, 255}, zero #000000 pixels.
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image

ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-21e49eb0-3f143b003b1db009")
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = ROOT / "tiledata/ogv2-fallen-p2/pieces"


def load_palette(path: Path) -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


P, ALLOWED_RGB = load_palette(PALETTE_PATH)
CLEAR = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, col)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            px(img, x, y, col)


def ellipse_shadow(img: Image.Image, cx: float, cy: float, rx: float, ry: float, inner: tuple[int, int, int, int], outer: tuple[int, int, int, int]) -> None:
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.62:
                px(img, x, y, inner)
            elif d <= 1.0:
                px(img, x, y, outer)


# ---------------------------------------------------------------------------
# 1. fs-p2-bd-walled-market-hitching-rail.png (48x32 = 3x2 tiles)
# ---------------------------------------------------------------------------
def gen_hitching_rail() -> Image.Image:
    img = Image.new("RGBA", (48, 32), CLEAR)
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    stone = P["stone"]
    steel = P["steel"]
    straw = P["straw"]
    ink = P["ink"]
    asphalt = P["asphalt"]
    moss = P["moss"]
    kuro = P["kuro"]

    # Grounded contact shadows under twin stone collars
    ellipse_shadow(img, 8.0, 29.0, 5.2, 1.8, ink[0], asphalt[0])
    ellipse_shadow(img, 40.0, 29.0, 5.2, 1.8, ink[0], asphalt[0])
    # Subtle drop shadow cast by central dangling rope tip
    px(img, 24, 29, asphalt[0])
    px(img, 25, 29, asphalt[0])

    # Stone collars at base of both posts: left x=4..11, right x=36..43, y=23..29
    for bx in (4, 36):
        # Back bevel edge y=23
        hline(img, bx + 1, bx + 6, 23, stone[1])
        # 3/4 octagonal top plane y=24..25
        hline(img, bx, bx + 7, 24, stone[5])
        px(img, bx, 24, stone[0])
        px(img, bx + 7, 24, stone[0])
        px(img, bx + 1, 24, stone[6])
        px(img, bx + 2, 24, stone[6])
        px(img, bx + 6, 24, stone[4])

        hline(img, bx, bx + 7, 25, stone[4])
        px(img, bx, 25, stone[0])
        px(img, bx + 7, 25, stone[0])
        px(img, bx + 1, 25, stone[5])
        px(img, bx + 6, 25, stone[2])

        # Vertical dressed stone plinth y=26..28
        for y in range(26, 29):
            px(img, bx, y, stone[0])
            px(img, bx + 1, y, stone[4] if y < 28 else stone[3])
            px(img, bx + 2, y, stone[3])
            px(img, bx + 3, y, stone[3] if y != 27 else stone[2])
            px(img, bx + 4, y, stone[1])  # vertical block joint
            px(img, bx + 5, y, stone[2])
            px(img, bx + 6, y, stone[1])
            px(img, bx + 7, y, stone[0])
        # Moss accent on right collar base
        if bx == 36:
            px(img, bx + 5, 28, moss[2])
            px(img, bx + 6, 28, moss[1])
        else:
            px(img, bx + 2, 28, moss[2])
        hline(img, bx + 1, bx + 6, 29, stone[0])

    # Twin chamfered timber posts: left x=5..10, right x=37..42, y=6..24
    for px0 in (5, 37):
        # Chamfered cap y=6..9
        hline(img, px0 + 1, px0 + 4, 6, wood[1])
        hline(img, px0, px0 + 5, 7, cedar[5])
        px(img, px0, 7, wood[0])
        px(img, px0 + 5, 7, wood[0])
        px(img, px0 + 1, 7, cedar[6])
        px(img, px0 + 4, 7, cedar[4])

        hline(img, px0, px0 + 5, 8, cedar[4])
        px(img, px0, 8, wood[0])
        px(img, px0 + 5, 8, wood[0])
        px(img, px0 + 1, 8, cedar[5])
        px(img, px0 + 4, 8, wood[5])

        hline(img, px0 + 1, px0 + 4, 9, wood[2])
        px(img, px0, 9, wood[0])
        px(img, px0 + 5, 9, wood[0])

        # Vertical timber shaft y=10..24
        for y in range(10, 25):
            px(img, px0, y, wood[1] if y < 18 else wood[0])
            px(img, px0 + 1, y, cedar[4] if y % 5 != 0 else wood[5])
            px(img, px0 + 2, y, wood[5] if (y + px0) % 4 != 0 else wood[4])
            px(img, px0 + 3, y, wood[4] if y % 3 != 0 else wood[3])
            px(img, px0 + 4, y, wood[2])
            px(img, px0 + 5, y, wood[0])
        # Post base seated into stone collar
        hline(img, px0 + 1, px0 + 4, 24, wood[1])

    # Solid horizontal oak rail bar spanning x=1..46, y=11..16 (with protruding tenon ends)
    hline(img, 2, 45, 11, wood[1])
    for x in range(2, 46):
        # 3/4 sunlit top plane y=12..13
        px(img, x, 12, cedar[6] if x % 9 in (2, 3) else cedar[5])
        px(img, x, 13, cedar[4] if x % 7 != 0 else wood[5])
        # Front vertical face y=14..15
        px(img, x, 14, wood[4] if x % 6 != 0 else wood[5])
        px(img, x, 15, wood[3] if x % 5 != 0 else wood[2])
        # Bottom edge y=16
        px(img, x, 16, wood[0])

    # Chamfered tenon ends x=1..2 and x=45..46
    vline(img, 1, 12, 15, wood[0])
    px(img, 2, 12, cedar[6])
    px(img, 2, 15, wood[2])
    # Wooden treenail pegs on tenons
    px(img, 3, 13, cedar[6])
    px(img, 44, 13, cedar[6])
    vline(img, 46, 12, 15, wood[0])
    vline(img, 45, 13, 15, wood[2])

    # Forged iron post-rail collar brackets at x=5..10 and x=37..42, y=11..16
    for px0 in (5, 37):
        for y in range(11, 17):
            col_l = steel[5] if y in (12, 13) else (steel[3] if y == 14 else steel[1])
            col_r = steel[3] if y in (12, 13) else (steel[2] if y == 14 else steel[0])
            px(img, px0, y, steel[0])
            px(img, px0 + 1, y, col_l)
            px(img, px0 + 4, y, col_r)
            px(img, px0 + 5, y, steel[0])
        # Iron cross plate & bright bolt head
        rect(img, px0 + 2, 13, px0 + 3, 15, steel[2])
        px(img, px0 + 2, 13, steel[6])
        px(img, px0 + 3, 14, steel[1])
        # Under-rail cast shadow on post shaft
        hline(img, px0 + 1, px0 + 4, 17, dwood[0])

    # Twin forged iron tie-rings hanging from rail: left x=13..17, right x=31..35
    for rx in (13, 31):
        # Eye-bolt mount on rail
        px(img, rx + 2, 15, steel[5])
        px(img, rx + 2, 16, steel[2])
        px(img, rx + 3, 16, dwood[0])
        # 5x5 forged iron ring y=17..21 (hollow interior)
        px(img, rx + 1, 17, steel[6])
        px(img, rx + 2, 17, steel[4])
        px(img, rx + 3, 17, steel[2])

        px(img, rx, 18, steel[5])
        px(img, rx + 4, 18, steel[2])

        px(img, rx, 19, steel[4])
        px(img, rx + 4, 19, steel[1])

        px(img, rx, 20, steel[2])
        px(img, rx + 4, 20, kuro[0])

        px(img, rx + 1, 21, steel[2])
        px(img, rx + 2, 21, steel[1])
        px(img, rx + 3, 21, kuro[0])

    # Looped hemp bridle rope draped over center of rail (x=20..28, y=10..25)
    # Three coiled turns over rail bar x=21..26, y=10..16
    for c_idx, cx in enumerate((21, 23, 25)):
        px(img, cx, 10, straw[1])
        px(img, cx + 1, 10, straw[0])
        px(img, cx, 11, straw[5] if c_idx < 2 else straw[4])
        px(img, cx + 1, 11, straw[3])
        px(img, cx, 12, straw[5])
        px(img, cx + 1, 12, straw[2])
        px(img, cx, 13, straw[4])
        px(img, cx + 1, 13, straw[1])
        px(img, cx, 14, straw[3])
        px(img, cx + 1, 14, straw[0])
        px(img, cx, 15, straw[2])
        px(img, cx + 1, 15, straw[0])
        px(img, cx + 1, 16, dwood[0])
    # Rope shadow on rail right of coils
    vline(img, 27, 12, 15, wood[2])

    # Hanging open bridle loop (x=19..25, y=16..23)
    rope_loop = [
        (20, 16, straw[3]), (21, 16, straw[1]),
        (19, 17, straw[4]), (20, 17, straw[2]),
        (19, 18, straw[5]), (20, 18, straw[1]),
        (19, 19, straw[4]), (20, 19, straw[0]),
        (19, 20, straw[3]), (20, 20, straw[1]),
        (20, 21, straw[4]), (21, 21, straw[1]),
        (21, 22, straw[3]), (22, 22, straw[2]), (23, 22, straw[0]),
        (23, 21, straw[3]), (24, 21, straw[0]),
        (24, 20, straw[2]), (24, 19, straw[3]), (24, 18, straw[2]), (24, 17, straw[1]),
    ]
    for x, y, c in rope_loop:
        px(img, x, y, c)

    # Dangling knotted rope tail (x=25..27, y=16..25)
    px(img, 25, 16, straw[4])
    px(img, 26, 16, straw[1])
    px(img, 25, 17, straw[5])
    px(img, 26, 17, straw[3])
    px(img, 27, 17, straw[0])  # knot bulge
    px(img, 25, 18, straw[3])
    px(img, 26, 18, straw[1])
    px(img, 25, 19, straw[4])
    px(img, 26, 19, straw[0])
    px(img, 25, 20, straw[4])
    px(img, 26, 20, straw[1])
    px(img, 25, 21, straw[3])
    px(img, 24, 22, straw[4])
    px(img, 25, 22, straw[1])
    px(img, 24, 23, straw[5])  # frayed tassel
    px(img, 25, 23, straw[3])
    px(img, 26, 23, straw[1])
    px(img, 24, 24, straw[4])
    px(img, 25, 24, straw[2])
    px(img, 25, 25, straw[0])

    return img


# ---------------------------------------------------------------------------
# 2. fs-p2-bd-walled-market-trough.png (32x32 = 2x2 tiles)
# ---------------------------------------------------------------------------
def gen_market_trough() -> Image.Image:
    img = Image.new("RGBA", (32, 32), CLEAR)
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    steel = P["steel"]
    glass = P["glass"]
    teal = P["teal"]
    white = P["white"]
    ink = P["ink"]
    asphalt = P["asphalt"]

    # Grounded contact shadow y=28..30
    rect(img, 4, 28, 28, 29, ink[0])
    hline(img, 5, 27, 30, asphalt[0])
    px(img, 3, 29, asphalt[0])
    px(img, 29, 29, asphalt[0])
    # Small spilled water puddle at front right base (x=19..23, y=29..30)
    hline(img, 19, 22, 29, glass[1])
    hline(img, 20, 23, 30, glass[2])
    px(img, 21, 29, glass[4])
    px(img, 20, 30, glass[5])

    # Recessed under-stretcher tie bar between trestle legs (y=26..27)
    rect(img, 8, 26, 23, 27, dwood[1])
    hline(img, 8, 23, 27, dwood[0])

    # Sturdy timber trestle legs: left x=4..8, right x=23..27, y=25..29
    for lx in (4, 23):
        for y in range(25, 29):
            px(img, lx, y, wood[0])
            px(img, lx + 1, y, wood[4] if y < 28 else wood[3])
            px(img, lx + 2, y, wood[3])
            px(img, lx + 3, y, wood[2])
            px(img, lx + 4, y, dwood[0])
        hline(img, lx, lx + 4, 29, dwood[0])

    # --- 3/4 Top Oak Basin Frame & Shimmering Water (x=2..29, y=7..17) ---
    # Back outer outline y=7
    hline(img, 3, 28, 7, wood[0])
    # Back oak rim 3/4 top surface y=8
    hline(img, 2, 29, 8, cedar[5])
    px(img, 2, 8, wood[0])
    px(img, 29, 8, wood[0])
    for x in range(3, 12):
        px(img, x, 8, cedar[6] if x % 4 == 0 else cedar[5])
    for x in range(20, 29):
        px(img, x, 8, cedar[4])

    # Inner north wall lip dropping down to water y=9
    hline(img, 4, 27, 9, wood[2])
    hline(img, 5, 26, 9, dwood[2])

    # Left & right thick end-board rims: x=2..4 and x=27..29, y=9..17
    for y in range(9, 17):
        # Left end-board
        px(img, 2, y, wood[0])
        px(img, 3, y, cedar[5] if y < 14 else cedar[4])
        px(img, 4, y, wood[4] if y < 13 else wood[3])
        # Right end-board
        px(img, 27, y, dwood[2])
        px(img, 28, y, cedar[4] if y < 13 else wood[5])
        px(img, 29, y, wood[0])

    # Deep Shimmering Blue-Teal Water Surface inside Basin (x=5..26, y=10..15)
    for x in range(5, 27):
        # y=10: deep submerged north shadow
        px(img, x, 10, teal[0] if x < 8 or x > 23 else glass[1])
        # y=11: upper deep teal-blue
        px(img, x, 11, glass[2] if (x % 5 != 0) else teal[1])
        # y=12: rich mid water
        px(img, x, 12, glass[3] if x < 16 else teal[2])
        # y=13: luminous blue-teal
        px(img, x, 13, teal[2] if x % 6 == 0 else teal[3])
        # y=14: sunlit crystal water
        px(img, x, 14, glass[4] if x % 4 != 0 else teal[3])
        # y=15: bright meniscus against front oak wall
        px(img, x, 15, glass[5] if x % 5 != 0 else teal[4])

    # Left-edge inner wall water shadow (x=5)
    vline(img, 5, 10, 14, glass[1])
    px(img, 5, 15, glass[3])
    vline(img, 26, 10, 14, teal[1])

    # Crisp water ripple ring #1 (left-center x=8..14, y=11..13) & specular glints
    hline(img, 9, 13, 11, glass[5])
    px(img, 8, 12, glass[5])
    px(img, 14, 12, glass[5])
    px(img, 10, 12, white[6])  # bright sun glint!
    px(img, 11, 12, glass[6])
    hline(img, 9, 13, 13, glass[5])
    px(img, 11, 13, teal[5])

    # Water shimmer streak #2 (right-center x=18..24, y=12..14)
    hline(img, 19, 23, 12, glass[5])
    px(img, 20, 12, glass[6])
    px(img, 21, 12, white[6])
    hline(img, 17, 21, 14, glass[6])
    px(img, 24, 13, teal[5])

    # Front oak rim 3/4 top lip y=16..17
    hline(img, 2, 29, 16, cedar[5])
    px(img, 2, 16, wood[0])
    px(img, 29, 16, wood[0])
    for x in range(4, 18):
        px(img, x, 16, cedar[6] if x % 3 != 0 else cedar[5])
    hline(img, 3, 28, 17, wood[5])
    px(img, 2, 17, wood[0])
    px(img, 29, 17, wood[0])

    # Forged iron corner L-brackets on top corners of rim
    for cx in (2, 26):
        px(img, cx + 1, 8, steel[5])
        px(img, cx + 2, 8, steel[3])
        px(img, cx + 1, 9, steel[3])
        px(img, cx + 1, 16, steel[5])
        px(img, cx + 2, 16, steel[3])
        px(img, cx + 1, 15, steel[2])

    # --- Front Vertical Oak Plank Basin Wall (x=2..29, y=18..25) ---
    # Two horizontal plank courses (y=18..21 and y=22..24) — replaces vertical blue-striped box!
    for y in range(18, 25):
        px(img, 2, y, wood[0])
        px(img, 29, y, dwood[0])
        for x in range(3, 29):
            if y == 18:
                col = wood[2]  # subtle lip shadow under front rim
            elif y in (19, 20):
                col = wood[5] if (x < 14 and x % 5 != 0) else (wood[4] if x < 23 else wood[3])
            elif y == 21:
                col = dwood[1]  # crisp horizontal oak stave seam!
            elif y in (22, 23):
                col = wood[4] if (x < 11 and x % 4 != 0) else (wood[3] if x < 21 else wood[2])
            else:  # y == 24
                col = wood[2] if x < 16 else dwood[2]
            px(img, x, y, col)
    hline(img, 3, 28, 25, dwood[0])

    # Three heavy forged iron vertical straps wrapping over front rim (x=6..7, 15..16, 24..25)
    for sx in (6, 15, 24):
        # Top wrap over rim lip y=16..17
        px(img, sx, 16, steel[6])
        px(img, sx + 1, 16, steel[4])
        px(img, sx, 17, steel[5])
        px(img, sx + 1, 17, steel[2])
        for y in range(18, 26):
            px(img, sx, y, steel[4] if y < 23 else steel[3])
            px(img, sx + 1, y, steel[1] if y < 24 else steel[0])
            if sx + 2 <= 28 and y < 25:
                px(img, sx + 2, y, dwood[1])  # 1px cast shadow from iron strap
        # Bright iron rivets on both plank courses
        px(img, sx, 19, steel[6])
        px(img, sx, 23, steel[5])

    # Wooden drain bung/spigot on right end (x=29..30, y=22..23)
    px(img, 29, 22, cedar[4])
    px(img, 30, 22, wood[3])
    px(img, 29, 23, wood[1])
    px(img, 30, 23, dwood[0])

    return img


# ---------------------------------------------------------------------------
# 3. fs-p2-bd-walled-market-toll-booth.png (32x64 = 2x4 tiles)
# ---------------------------------------------------------------------------
def gen_toll_booth() -> Image.Image:
    img = Image.new("RGBA", (32, 64), CLEAR)
    rt = P["rooftile"]
    brick = P["brick"]
    orange = P["orange"]
    yellow = P["yellow"]
    red = P["red"]
    cream = P["cream"]
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    stone = P["stone"]
    steel = P["steel"]
    moss = P["moss"]
    ink = P["ink"]
    kuro = P["kuro"]

    # Grounded contact shadow y=60..61 (x=2..30)
    rect(img, 3, 60, 29, 61, ink[0])
    px(img, 2, 60, kuro[0])
    px(img, 30, 60, kuro[0])
    hline(img, 5, 27, 62, kuro[0])

    # --- 1. Pitched Terracotta-Red Tiled 3/4 Roof (y=3..24, x=1..30) ---
    # Ornamental wrought-iron ridge finials at (9, 3..4) and (22, 3..4)
    px(img, 9, 3, steel[5])
    px(img, 9, 4, steel[2])
    px(img, 22, 3, steel[5])
    px(img, 22, 4, steel[2])

    # Ridge cap beam y=4..6 (x=9..22)
    hline(img, 10, 21, 4, rt[0])
    for x in range(9, 23):
        px(img, x, 5, rt[6] if x % 2 == 0 else rt[4])
        px(img, x, 6, rt[4] if x % 2 == 0 else rt[2])
    px(img, 8, 5, rt[0])
    px(img, 23, 5, rt[0])
    px(img, 8, 6, rt[0])
    px(img, 23, 6, rt[0])

    # Hipped 3/4 terracotta roof slope y=7..20 widening from x=8..23 to x=1..30
    for y in range(7, 21):
        dy = y - 7
        xl = max(1, 8 - (dy + 1) // 2)
        xr = min(30, 23 + (dy + 1) // 2)
        # Hip ridge diagonals separating left sunlit hip, front slope, and right shaded hip
        hip_l = 9 - dy // 3
        hip_r = 22 + dy // 3
        course_row = dy % 3  # 3px barrel tile courses
        stagger = (dy // 3) % 2

        px(img, xl, y, rt[0])
        px(img, xr, y, rt[0])
        for x in range(xl + 1, xr):
            if x == hip_l:
                # Sunlit left hip cap tile ridge
                col = rt[6] if course_row == 0 else rt[5]
            elif x == hip_r:
                # Right hip cap tile ridge
                col = rt[4] if course_row == 0 else rt[2]
            elif x < hip_l:
                # Left hip slope (bright upper-left sunlight)
                if course_row == 2:
                    col = rt[3]
                elif (x + stagger) % 3 == 0:
                    col = rt[4]
                else:
                    col = rt[5] if y < 14 else orange[4]
            elif x > hip_r:
                # Right hip slope (deep warm terracotta shadow)
                if course_row == 2:
                    col = rt[0]
                elif (x + stagger) % 3 == 0:
                    col = rt[1]
                else:
                    col = rt[2] if y < 15 else brick[2]
            else:
                # Main front 3/4 slope: scalloped terracotta barrel tiles
                rib = (x + stagger * 2) % 3
                if course_row == 2:
                    # Scalloped bottom overlap shadow of barrel tile row
                    col = rt[1] if rib == 1 else rt[2]
                elif course_row == 0:
                    col = rt[5] if (rib == 0 and x < 17) else (brick[5] if rib == 0 else rt[3])
                else:
                    col = rt[4] if (rib == 0 and x < 16) else (rt[3] if rib != 2 else brick[3])
            px(img, x, y, col)

    # Roof eave drip row y=21 (scalloped tile tips)
    for x in range(1, 31):
        if x in (1, 30):
            px(img, x, 21, rt[0])
        else:
            px(img, x, 21, rt[1] if x % 3 == 1 else rt[3])

    # Sturdy timber eave fascia & carved corbel brackets y=22..24
    hline(img, 1, 30, 22, cedar[4])
    px(img, 1, 22, wood[0])
    px(img, 30, 22, wood[0])
    for x in range(2, 16):
        px(img, x, 22, cedar[5] if x % 4 != 0 else wood[5])
    hline(img, 1, 30, 23, wood[3])
    px(img, 1, 23, wood[0])
    px(img, 30, 23, wood[0])
    hline(img, 2, 29, 24, dwood[0])
    # Carved oak corbel brackets at x=3..4, 11..12, 19..20, 27..28
    for cx in (3, 11, 19, 27):
        px(img, cx, 24, wood[4])
        px(img, cx + 1, 24, wood[2])
        px(img, cx, 25, wood[3])
        px(img, cx + 1, 25, dwood[1])

    # --- 2. Cream Plaster & Half-Timbered Upper Cabin (y=25..45, x=3..28) ---
    for y in range(25, 46):
        for x in range(3, 29):
            if y == 25:
                col = dwood[1]  # deep eave shadow on upper wall-plate
            elif y == 26:
                col = wood[3] if x < 18 else wood[2]  # horizontal oak wall-plate
            elif y in (44, 45):
                col = wood[4] if (y == 44 and x < 18) else wood[2]  # mid-floor bressummer beam
            else:
                # Cream lime plaster shading (upper-left lit)
                if y == 27:
                    col = cream[2]
                elif x < 12 and y < 36:
                    col = cream[6] if (x + y) % 5 != 0 else cream[5]
                elif x < 20:
                    col = cream[5] if y < 40 else cream[4]
                else:
                    col = cream[4] if y < 35 else cream[3]
            px(img, x, y, col)

    # Vertical heavy oak framing posts: left (3..4), bay divider (19..20), right (27..28)
    for y in range(25, 46):
        px(img, 3, y, wood[0])
        px(img, 4, y, wood[4] if y % 4 != 0 else wood[3])
        px(img, 19, y, wood[4] if y % 5 != 0 else wood[3])
        px(img, 20, y, wood[2])
        px(img, 27, y, wood[2])
        px(img, 28, y, wood[0])

    # Diagonal half-timber braces in upper corners & right bay
    for i in range(4):
        px(img, 5 + i, 30 - i, wood[3])
        px(img, 5 + i, 31 - i, wood[2])
        px(img, 18 - i, 30 - i, wood[3])
        px(img, 18 - i, 31 - i, wood[2])
        px(img, 21 + i, 27 + i, wood[3])
        px(img, 26 - i, 27 + i, wood[2])

    # Hanging wrought-iron & warm brass gatehouse lantern on left post (x=0..2, y=28..34)
    hline(img, 1, 2, 28, steel[2])
    px(img, 2, 29, steel[1])
    px(img, 1, 29, steel[4])
    px(img, 0, 30, steel[1])
    px(img, 1, 30, steel[5])
    px(img, 2, 30, steel[1])
    # Glowing lantern glass y=31..32
    for ly in (31, 32):
        px(img, 0, ly, orange[2])
        px(img, 1, ly, yellow[5] if ly == 31 else orange[4])
        px(img, 2, ly, orange[3])
    px(img, 1, 33, steel[2])
    px(img, 1, 34, kuro[0])

    # Open Arched Toll Window (x=6..17, y=28..39)
    # Timber arch surround
    hline(img, 8, 15, 28, wood[2])
    hline(img, 7, 16, 29, wood[3])
    vline(img, 6, 30, 39, wood[3])
    vline(img, 17, 30, 39, wood[1])
    # Cozy dark interior inside arched window (x=7..16, y=30..38)
    for y in range(30, 39):
        for x in range(7, 17):
            if y == 30 and x in (7, 16):
                px(img, x, y, wood[2])
            else:
                px(img, x, y, ink[0] if y < 34 else dwood[1])
    # Wrought-iron top arch grille bars inside window (y=30..32)
    vline(img, 10, 29, 32, steel[3])
    vline(img, 13, 29, 32, steel[2])
    hline(img, 7, 16, 32, steel[1])
    # Warm interior lantern glow & collector's shelf silhouette inside booth!
    hline(img, 8, 15, 36, wood[3])
    px(img, 14, 34, yellow[4])
    px(img, 14, 35, orange[3])
    px(img, 13, 35, orange[1])
    # Toll collector's ledger books on back shelf
    px(img, 9, 34, red[3])
    px(img, 9, 35, red[2])
    px(img, 10, 34, cream[4])
    px(img, 10, 35, cream[3])

    # Protruding 3/4 Wooden Counter Ledge (x=5..18, y=39..43)
    hline(img, 5, 18, 39, cedar[6])
    px(img, 5, 39, wood[1])
    px(img, 18, 39, wood[1])
    hline(img, 5, 18, 40, cedar[5])
    px(img, 5, 40, wood[0])
    px(img, 18, 40, wood[0])
    # Open parchment toll scroll + wax seal + stacked gold coins on counter!
    rect(img, 7, 39, 10, 40, cream[6])
    px(img, 10, 40, cream[4])
    px(img, 9, 40, red[3])  # red wax seal!
    px(img, 14, 39, yellow[5])  # gold coin stack
    px(img, 14, 40, yellow[3])
    px(img, 15, 40, yellow[4])

    # Counter front lip & carved support corbels y=41..43
    hline(img, 5, 18, 41, wood[3])
    px(img, 5, 41, wood[0])
    px(img, 18, 41, wood[0])
    hline(img, 6, 17, 42, cream[1])  # under-counter shadow on plaster
    for bx in (6, 16):
        px(img, bx, 42, wood[4])
        px(img, bx + 1, 42, wood[2])
        px(img, bx, 43, wood[2])
        px(img, bx + 1, 43, dwood[0])

    # --- 3. Lower Stone Masonry Foundation (y=46..59, x=2..29) & Side Plank Door ---
    # 3/4 projecting stone water-table ledge y=46..47
    hline(img, 2, 29, 46, stone[6])
    px(img, 2, 46, stone[0])
    px(img, 29, 46, stone[0])
    for x in range(18, 29):
        px(img, x, 46, stone[5])
    hline(img, 2, 29, 47, stone[3])
    px(img, 2, 47, stone[0])
    px(img, 29, 47, stone[0])

    # Coursed ashlar masonry blocks y=48..59 across x=2..29
    for y in range(48, 60):
        px(img, 2, y, stone[0])
        px(img, 29, y, stone[0])
        course = (y - 48) // 4
        row_in_c = (y - 48) % 4
        stagger = 3 if (course % 2 == 1) else 0
        for x in range(3, 29):
            if y == 59:
                col = stone[0]
            elif row_in_c == 3:
                col = stone[1]  # horizontal mortar joint
            elif (x + stagger) % 6 == 0:
                col = stone[1]  # vertical mortar joint
            else:
                if row_in_c == 0 and x < 18:
                    col = stone[5]
                elif x < 14:
                    col = stone[4] if (x + course) % 3 != 0 else stone[3]
                else:
                    col = stone[3] if row_in_c == 0 else stone[2]
            px(img, x, y, col)

    # Subtle moss tufts at stone foundation left corner (y=57..58)
    px(img, 3, 58, moss[2])
    px(img, 4, 58, moss[3])
    px(img, 4, 57, moss[2])
    px(img, 18, 58, moss[1])

    # Side Plank Door on right bay (x=20..27, y=32..57) + stone threshold step (y=57..60)
    # Arched timber & stone door frame
    hline(img, 22, 25, 31, wood[1])
    hline(img, 21, 26, 32, wood[2])
    vline(img, 20, 33, 56, wood[1])
    vline(img, 27, 33, 56, stone[0])
    for y in range(33, 57):
        for x in range(21, 27):
            if x == 23 or x == 25:
                col = dwood[2] if y % 4 != 0 else wood[2]  # vertical plank grooves
            elif x == 21:
                col = wood[4] if y < 48 else wood[3]
            elif x == 22:
                col = wood[5] if y < 44 else wood[4]
            else:
                col = wood[3] if y < 46 else wood[2]
            px(img, x, y, col)
    # Forged iron strap hinges (y=36..37 and y=51..52) + brass ring latch
    for hy in (36, 51):
        hline(img, 23, 26, hy, steel[4])
        px(img, 26, hy + 1, steel[1])
        px(img, 24, hy, steel[6])
    px(img, 22, 44, yellow[5])  # brass latch ring
    px(img, 22, 45, yellow[3])

    # Carved 3/4 stone doorstep threshold below side door (x=19..29, y=57..60)
    hline(img, 19, 29, 57, stone[6])
    px(img, 19, 57, stone[0])
    px(img, 29, 57, stone[0])
    hline(img, 19, 29, 58, stone[5])
    px(img, 19, 58, stone[0])
    px(img, 29, 58, stone[0])
    hline(img, 19, 29, 59, stone[2])
    px(img, 19, 59, stone[0])
    px(img, 29, 59, stone[0])
    hline(img, 19, 29, 60, stone[0])

    return img


# ---------------------------------------------------------------------------
# 4. fs-p2-bd-fishing-port-drying-rack-b.png (48x32 = 3x2 tiles)
# ---------------------------------------------------------------------------
def gen_drying_rack() -> Image.Image:
    img = Image.new("RGBA", (48, 32), CLEAR)
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    straw = P["straw"]
    cream = P["cream"]
    tile = P["tile"]
    cwhite = P["coolwhite"]
    white = P["white"]
    glass = P["glass"]
    steel = P["steel"]
    orange = P["orange"]
    brick = P["brick"]
    ink = P["ink"]
    asphalt = P["asphalt"]
    kuro = P["kuro"]

    # Grounded contact shadows under left A-frame, central tub, and right A-frame
    ellipse_shadow(img, 7.0, 29.0, 5.2, 1.5, ink[0], asphalt[0])
    ellipse_shadow(img, 21.0, 29.0, 7.5, 1.8, ink[0], asphalt[0])
    ellipse_shadow(img, 41.0, 29.0, 5.2, 1.5, ink[0], asphalt[0])

    # 1. Rear A-frame diagonal poles (drawn behind everything for 3/4 depth)
    for y in range(5, 29):
        t = (y - 5) / 23.0
        xl_rear = int(round(7 + t * 4.5))
        xr_rear = int(round(40 + t * 4.5))
        for rx in (xl_rear, xr_rear):
            px(img, rx, y, wood[2])
            px(img, rx + 1, y, wood[0])
    # A-frame horizontal tie braces at y=19..20
    hline(img, 5, 10, 19, wood[3])
    hline(img, 5, 10, 20, wood[0])
    hline(img, 38, 43, 19, wood[3])
    hline(img, 38, 43, 20, wood[0])

    # 2. Wooden coopered fish tub beneath (x=15..27, y=21..29)
    # 3/4 elliptical rim & salted ice/fish interior y=21..24
    hline(img, 17, 25, 21, wood[1])
    hline(img, 16, 26, 22, cedar[5])
    px(img, 15, 22, wood[0])
    px(img, 27, 22, wood[0])
    # Crushed salt/ice + gleaming fish inside tub (x=16..26, y=23..24)
    for y in (23, 24):
        px(img, 15, y, wood[0])
        px(img, 16, y, cedar[4])
        px(img, 26, y, wood[3])
        px(img, 27, y, wood[0])
        for x in range(17, 26):
            px(img, x, y, cwhite[5] if (x + y) % 2 == 0 else glass[5])
    # Silvery fish head & tail peeking out of salted ice in tub!
    px(img, 19, 22, tile[4])
    px(img, 20, 22, cwhite[5])
    px(img, 20, 23, tile[3])
    px(img, 23, 22, tile[5])
    px(img, 24, 21, tile[3])  # forked tail sticking up out of tub!
    px(img, 25, 22, tile[2])

    # Front rim of tub y=25 & oak staves y=26..28 + iron hoop
    hline(img, 16, 26, 25, cedar[5])
    px(img, 15, 25, wood[0])
    px(img, 27, 25, wood[0])
    for y in range(26, 29):
        px(img, 15 if y < 28 else 16, y, wood[0])
        px(img, 27 if y < 28 else 26, y, wood[0])
        for x in range(16, 27):
            if y == 27:
                # Forged iron barrel hoop!
                col = steel[5] if x < 20 else (steel[3] if x < 24 else steel[1])
            else:
                if x in (18, 21, 24):
                    col = wood[2]  # vertical stave groove
                elif x < 21:
                    col = cedar[4] if y == 26 else wood[4]
                else:
                    col = wood[3] if y == 26 else wood[2]
            px(img, x, y, col)
    hline(img, 16, 26, 29, dwood[0])

    # 3. Helper to draw a crisp silvery-blue salted fish hanging tail-up at (cx, y_top)
    def draw_salted_fish(cx: int, yt: int) -> None:
        # Hemp twine tie on rod
        px(img, cx, yt, straw[5])
        # V-forked tail fin at yt+1
        px(img, cx - 1, yt + 1, tile[4])
        px(img, cx + 1, yt + 1, tile[2])
        # Narrow tail base yt+2
        px(img, cx, yt + 2, tile[5])
        px(img, cx + 1, yt + 2, tile[1])
        # Plump 3px silvery-blue body yt+3..yt+5
        for dy in (3, 4, 5):
            y = yt + dy
            px(img, cx - 1, y, white[6] if dy == 4 else cwhite[5])  # gleaming silver belly
            px(img, cx, y, tile[5] if dy == 3 else tile[4])        # blue-silver flank
            px(img, cx + 1, y, tile[2] if dy < 5 else tile[1])     # dark slate back
        # Tapered head yt+6..yt+7
        px(img, cx - 1, yt + 6, cwhite[4])
        px(img, cx, yt + 6, kuro[0])  # crisp fish eye dot
        px(img, cx + 1, yt + 6, tile[1])
        px(img, cx, yt + 7, tile[2])

    # 4. Lower horizontal drying rod (x=5..31, y=15..16) + lower fish row
    hline(img, 5, 31, 15, cedar[4])
    hline(img, 5, 31, 16, wood[2])
    for fx in (9, 13, 29):
        draw_salted_fish(fx, 16)

    # 5. Main top horizontal cross-beam (x=2..45, y=5..7) + upper row of 5 salted fish
    hline(img, 2, 45, 5, wood[1])
    for x in range(2, 46):
        px(img, x, 6, cedar[5] if x % 6 != 0 else cedar[6])
        px(img, x, 7, wood[3] if x % 5 != 0 else wood[2])
    vline(img, 1, 5, 7, wood[0])
    vline(img, 46, 5, 7, wood[0])

    for fx in (10, 14, 18, 22, 26):
        draw_salted_fish(fx, 7)

    # 6. Draped pale fishing net on right section (x=31..40, y=5..25)
    # Woven diamond mesh with genuine 1px transparent openings inside lower drape!
    for y in range(5, 25):
        # Taper slightly and form two natural hanging swags at bottom
        xl = 31 + (1 if y > 18 else 0)
        xr = 39 if y < 16 else (38 if y < 22 else 37)
        for x in range(xl, xr + 1):
            # Bottom scalloped swag edge
            swag_bottom = 24 if (x <= 34) else (22 if x <= 36 else 23)
            if y > swag_bottom:
                continue
            if x == xl or x == xr or y == swag_bottom:
                # Net rope hem border
                px(img, x, y, cream[1] if x == xr else straw[3])
            elif y <= 8:
                # Bunched net folded thickly over top beam
                px(img, x, y, cream[5] if (x + y) % 2 == 0 else straw[4])
            else:
                # Diamond mesh lattice! Leave 1px transparent holes on odd parity
                if (x + y) % 2 == 0:
                    col = cream[5] if x < 35 else (cream[4] if x < 37 else straw[3])
                    px(img, x, y, col)
                elif y < 12:
                    # Upper thicker overlap layer
                    px(img, x, y, cream[2])
    # Cork floats along top headline of net (y=5..6)
    for cx in (32, 35, 38):
        px(img, cx, 5, orange[4])
        px(img, cx, 6, brick[4])
    # Lead sinker weights on bottom net corners
    px(img, 32, 25, steel[3])
    px(img, 34, 25, steel[2])
    px(img, 37, 24, steel[2])

    # 7. Sturdy Front A-Frame Timber Poles (drawn in front) & Hemp Apex Lashings
    for y in range(3, 29):
        t = (y - 3) / 25.0
        xl_front = int(round(7 - t * 4.0))
        xr_front = int(round(40 - t * 3.0))
        for p_idx, fx in enumerate((xl_front, xr_front)):
            px(img, fx - 1, y, wood[0])
            px(img, fx, y, cedar[5] if (y < 16 and p_idx == 0) else cedar[4])
            px(img, fx + 1, y, wood[3] if y % 4 != 0 else wood[2])
            px(img, fx + 2, y, wood[0] if y > 8 else wood[1])
        if y == 3:
            px(img, xl_front, 3, cedar[6])
            px(img, xr_front, 3, cedar[5])

    # Hemp rope criss-cross lashings at both apexes (y=5..8)
    for ax in (6, 39):
        rect(img, ax, 5, ax + 2, 7, straw[4])
        px(img, ax, 5, straw[5])
        px(img, ax + 1, 6, straw[5])
        px(img, ax + 2, 7, straw[2])
        px(img, ax, 7, straw[2])
        px(img, ax + 1, 8, straw[1])

    return img


# ---------------------------------------------------------------------------
# 5. fs-p2-bd-fishing-port-upturned-boat.png (32x32 = 2x2 tiles)
# ---------------------------------------------------------------------------
def gen_upturned_boat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), CLEAR)
    wood = P["wood"]
    cedar = P["cedar"]
    dwood = P["darkwood"]
    tile = P["tile"]
    teal = P["teal"]
    cream = P["cream"]
    red = P["red"]
    brick = P["brick"]
    steel = P["steel"]
    ink = P["ink"]
    asphalt = P["asphalt"]

    # Grounded contact shadow & dark hollow cavity beneath upturned skiff (y=22..29)
    rect(img, 5, 23, 26, 25, ink[0])
    hline(img, 3, 28, 26, asphalt[0])

    # Two squared timber chock blocks propping up the overturned skiff: x=6..9 & x=21..24
    for bx, by in ((6, 22), (21, 21)):
        rect(img, bx, by, bx + 3, by + 3, wood[3])
        px(img, bx, by, wood[0])
        px(img, bx + 3, by, wood[0])
        hline(img, bx + 1, bx + 2, by, cedar[4])
        vline(img, bx, by + 1, by + 3, wood[0])
        vline(img, bx + 3, by + 1, by + 3, dwood[0])
        hline(img, bx, bx + 3, by + 3, dwood[0])

    # Compute elongated skiff hull curves across x=1..29:
    # Sharp pointed bow at x=1..4, arched crown keel peaking at x=15 (y=8), angled flat transom at x=27..29
    def keel_y(x: int) -> int:
        # Smooth arch from bow (2, 15) up to (15, 8) and stern (28, 11)
        if x <= 15:
            t = (15 - x) / 13.0
            return int(round(8.0 + 7.0 * (t ** 1.75)))
        else:
            t = (x - 15) / 13.0
            return int(round(8.0 + 3.0 * (t ** 1.5)))

    def north_top_y(x: int) -> int:
        # Visible far-side hull behind keel in 3/4 view!
        ky = keel_y(x)
        if 5 <= x <= 25:
            return ky - (2 if 9 <= x <= 21 else 1)
        return ky

    def gunwale_y(x: int) -> int:
        # Curved upturned sheer line (lowest edge of hull)
        if x <= 4:
            return 16 + (x - 1)
        elif x <= 16:
            t = (x - 4) / 12.0
            return int(round(19.0 + 3.5 * math.sin(t * math.pi * 0.65)))
        elif x <= 27:
            t = (x - 16) / 11.0
            return int(round(22.0 - 2.5 * t))
        else:
            return 19

    # 1. Far (north) hull slope visible behind raised keel spine (x=5..26)
    for x in range(5, 27):
        ny = north_top_y(x)
        ky = keel_y(x)
        if ny < ky:
            px(img, x, ny - 1, wood[0])
            for y in range(ny, ky):
                px(img, x, y, cedar[4] if x < 18 else wood[5])

    # 2. Front (south) clinker-built overlapping hull planks (x=2..27)
    for x in range(2, 28):
        ky = keel_y(x)
        gy = gunwale_y(x)
        span = max(1, gy - ky)
        for y in range(ky + 1, gy + 1):
            rel = (y - (ky + 1)) / float(span)
            if y == gy:
                # Gunwale rub-rail outline
                col = wood[0]
            elif y == gy - 1:
                # Crisp cream-white coastal pinstripe just above rub-rail!
                col = cream[5] if x < 18 else cream[3]
            elif rel >= 0.66:
                # Weathered coastal blue-teal painted strake (chipped oak in 2 spots)
                if x in (11, 20) and y == gy - 2:
                    col = wood[4]  # weathered paint chip!
                elif x < 12:
                    col = tile[5] if rel < 0.76 else tile[4]
                elif x < 21:
                    col = teal[3] if rel < 0.76 else tile[3]
                else:
                    col = tile[2]
            else:
                # Overlapping clinker oak planks (3 strakes with crisp lap seams & rivets)
                strake = int(rel * 4.5)
                in_strake = (rel * 4.5) - strake
                if in_strake > 0.78:
                    col = wood[1]  # dark clinker lap-joint shadow line!
                elif strake == 0:
                    col = cedar[5] if x < 16 else cedar[4]
                elif strake == 1:
                    if x % 4 == 0 and in_strake < 0.35:
                        col = cedar[6]  # clinker rivet glint!
                    else:
                        col = wood[5] if x < 17 else wood[4]
                else:
                    col = wood[4] if x < 15 else wood[3]
            px(img, x, y, col)

    # 3. Prominent Raised Center Keel Spine & Sharp Bow Stempost!
    # Sharp curved oak bow stempost at x=1..3, y=14..18
    px(img, 1, 15, wood[0])
    px(img, 1, 16, cedar[6])
    px(img, 1, 17, wood[0])
    px(img, 2, 14, wood[0])
    px(img, 2, 15, cedar[6])
    px(img, 2, 16, cedar[5])
    px(img, 2, 17, wood[3])
    px(img, 2, 18, wood[0])
    px(img, 3, 18, wood[0])

    # Raised 2px keel spine running bow -> crown -> stern
    for x in range(3, 29):
        ky = keel_y(x)
        if x >= 26 or x <= 5:
            px(img, x, ky - 1, wood[0])
        px(img, x, ky, cedar[6] if x < 19 else cedar[5])
        px(img, x, ky + 1, wood[1] if x < 22 else dwood[1])

    # 4. Angled 3/4 Flat Stern Transom Board & Iron Rudder Gudgeons (x=27..30, y=11..19)
    for y in range(11, 20):
        tx_l = 27 if y < 16 else 26
        tx_r = 29 if y < 14 else 30
        for x in range(tx_l, tx_r + 1):
            if x == tx_r or y == 11 or y == 19:
                px(img, x, y, dwood[0])
            elif x == tx_l:
                px(img, x, y, wood[1])
            else:
                px(img, x, y, wood[2] if y % 3 != 0 else dwood[2])
    # Iron rudder pintle/gudgeon brackets on sternpost (unmistakable boat hardware!)
    hline(img, 28, 30, 13, steel[4])
    px(img, 30, 14, steel[1])
    hline(img, 28, 30, 17, steel[3])
    px(img, 30, 18, steel[0])

    # 5. Wooden Oar resting in the foreground (x=3..29, y=25..30)
    # Contact shadow under oar y=29..30
    hline(img, 4, 28, 29, ink[0])
    hline(img, 20, 28, 30, asphalt[0])
    # T-grip handle at left (x=3..5, y=27..28)
    px(img, 3, 26, wood[1])
    px(img, 3, 27, cedar[6])
    px(img, 3, 28, wood[0])
    px(img, 4, 27, cedar[5])
    px(img, 4, 28, wood[1])
    # Slender turned shaft (x=5..19, y=27..28) with red-brown leather oarlock collar at x=9..10
    for x in range(5, 20):
        px(img, x, 26, wood[1] if x > 14 else CLEAR if x < 9 else wood[1])
        if x in (9, 10):
            px(img, x, 27, brick[4])
            px(img, x, 28, brick[1])
        else:
            px(img, x, 27, cedar[6] if x < 13 else cedar[5])
            px(img, x, 28, wood[1])
    # Clean top edge above shaft x=5..8
    hline(img, 5, 8, 26, wood[1])

    # Widened flat paddle blade (x=20..29, y=25..29) with painted red & cream port tip stripe!
    hline(img, 21, 28, 25, wood[0])
    px(img, 20, 26, wood[0])
    for x in range(21, 29):
        if x in (26, 27):
            c_top, c_mid, c_bot = red[4], red[3], red[1]
        elif x == 25:
            c_top, c_mid, c_bot = cream[6], cream[5], cream[2]
        else:
            c_top, c_mid, c_bot = cedar[6], cedar[5], wood[3]
        px(img, x, 26, c_top)
        px(img, x, 27, c_mid)
        px(img, x, 28, c_bot)
    vline(img, 29, 26, 28, wood[0])
    hline(img, 20, 28, 29, dwood[0])

    return img


# ---------------------------------------------------------------------------
# 6. fs-p2-bd-mountain-pass-stone-bridge.png (80x64 = 5x4 tiles)
# ---------------------------------------------------------------------------
def gen_stone_bridge() -> Image.Image:
    img = Image.new("RGBA", (80, 64), CLEAR)
    stone = P["stone"]
    flag = P["flagstone"]
    pave = P["pavement"]
    conc = P["concrete"]
    cream = P["cream"]
    moss = P["moss"]
    ink = P["ink"]

    # =========================================================================
    # ROW 0 (y=0..15): North Stone Parapet Wall & Carved Corner Stone Bollards
    # =========================================================================
    # North parapet wall (x=8..71, y=4..15)
    hline(img, 8, 71, 4, stone[0])
    for x in range(8, 72):
        joint = (x % 9 == 4)
        # y=5..7: crisp 3/4 stone coping top
        px(img, x, 5, stone[3] if joint else (conc[6] if x % 5 != 0 else stone[6]))
        px(img, x, 6, stone[2] if joint else (stone[5] if (x // 9) % 2 == 0 else conc[5]))
        px(img, x, 7, stone[2] if joint else (conc[4] if x % 7 == 0 else stone[5]))
        # y=8: front coping overhang lip
        px(img, x, 8, stone[2])
        # y=9: sharp drip shadow under coping
        px(img, x, 9, stone[1])

    # y=10..14: inner south-facing parapet masonry courses + drainage scuppers
    for y in range(10, 15):
        stagger = 4 if y >= 12 else 0
        for x in range(8, 72):
            if y == 12:
                col = stone[1]  # horizontal mortar joint
            elif (x + stagger) % 8 == 0:
                col = stone[1]  # vertical mortar joint
            else:
                blk = ((x + stagger) // 8 + y) % 3
                col = stone[3] if blk == 0 else (pave[3] if blk == 1 else stone[2])
            px(img, x, y, col)

    # Drainage scupper slots & mountain moss tufts on north parapet base
    for sx in (21, 57):
        rect(img, sx, 13, sx + 1, 14, ink[0])
        hline(img, sx, sx + 1, 12, stone[0])
    for mx in (12, 13, 29, 49, 65, 66):
        px(img, mx, 14, moss[2])
        if mx in (13, 65):
            px(img, mx, 13, moss[3])
    hline(img, 8, 71, 15, stone[0])

    # Helper for carved stone bollards / piers
    def draw_north_bollard(bx: int, bw: int, y_top: int) -> None:
        x1 = bx + bw - 1
        # Pyramidal 3/4 cap (y_top .. y_top+3)
        hline(img, bx + 2, x1 - 2, y_top, stone[0])
        hline(img, bx + 1, x1 - 1, y_top + 1, stone[5])
        px(img, bx + 1, y_top + 1, stone[0])
        px(img, x1 - 1, y_top + 1, stone[0])
        px(img, bx + 2, y_top + 1, stone[6])

        for dy in (2, 3):
            y = y_top + dy
            px(img, bx, y, stone[0])
            px(img, x1, y, stone[0])
            for x in range(bx + 1, x1):
                if x < bx + bw // 2:
                    px(img, x, y, stone[6] if dy == 2 else stone[5])
                elif x == bx + bw // 2:
                    px(img, x, y, stone[5])
                else:
                    px(img, x, y, stone[3] if dy == 2 else stone[2])
        # Overhanging cap lip & neck groove
        hline(img, bx, x1, y_top + 4, stone[2])
        px(img, bx, y_top + 4, stone[0])
        px(img, x1, y_top + 4, stone[0])
        hline(img, bx + 1, x1 - 1, y_top + 5, stone[1])
        px(img, bx, y_top + 5, stone[0])
        px(img, x1, y_top + 5, stone[0])
        # Ashlar shaft down to y=15
        for y in range(y_top + 6, 15):
            px(img, bx, y, stone[0])
            px(img, x1, y, stone[0])
            for x in range(bx + 1, x1):
                if y == y_top + 9:
                    px(img, x, y, stone[1])
                elif x == bx + 1:
                    px(img, x, y, stone[5] if y < 12 else stone[4])
                elif x == x1 - 1:
                    px(img, x, y, stone[1])
                elif x in (bx + 3, x1 - 3) and y_top + 7 <= y <= 13:
                    px(img, x, y, stone[2])  # carved recessed panel
                else:
                    px(img, x, y, stone[3])
        hline(img, bx, x1, 15, stone[0])

    draw_north_bollard(0, 9, 1)    # West north corner bollard (x=0..8, y=1..15)
    draw_north_bollard(71, 9, 1)   # East north corner bollard (x=71..79, y=1..15)
    draw_north_bollard(36, 8, 2)   # Central keystone pilaster (x=36..43, y=2..15)

    # =========================================================================
    # ROWS 1 & 2 (y=16..47): Walkable 3/4 Flagstone Bridge Deck Roadway (x=0..79)
    # Full width, 100% opaque, ZERO obstacles blocking east-west walk!
    # =========================================================================
    courses = [
        (16, 20, [11, 13, 10, 12, 11, 12, 11]),
        (21, 25, [7, 12, 11, 13, 10, 13, 14]),
        (26, 31, [13, 10, 12, 11, 13, 10, 11]),
        (32, 37, [8, 13, 11, 12, 12, 11, 13]),
        (38, 42, [12, 11, 13, 10, 12, 12, 10]),
        (43, 47, [9, 12, 11, 13, 11, 12, 12]),
    ]

    # Palette tones for individual flagstones (warm grey & weathered ochre stone)
    deck_tones = [
        (flag[4], flag[5], flag[3]),   # warm grey-ochre flagstone
        (stone[4], stone[5], stone[3]),  # warm ashlar granite
        (conc[4], conc[5], conc[3]),   # pale mountain limestone
        (pave[4], conc[4], pave[3]),   # cool slate-grey flagstone
        (cream[2], cream[3], flag[3]),  # weathered golden-ochre sandstone
        (flag[3], flag[4], flag[2]),   # darker worn carriageway stone
    ]

    for c_idx, (y0, y1, widths) in enumerate(courses):
        x_cur = 0
        for b_idx, w in enumerate(widths):
            bx0 = x_cur
            bx1 = min(79, x_cur + w - 1)
            x_cur += w
            base_c, hi_c, sh_c = deck_tones[(c_idx * 5 + b_idx * 3) % len(deck_tones)]

            for y in range(y0, y1 + 1):
                for x in range(bx0, bx1 + 1):
                    # North parapet cast curb shadow at y=16..17
                    if y == 16:
                        col = flag[1] if (x == bx1 and bx1 < 79) else pave[1]
                    elif y == 17:
                        col = flag[1] if (x == bx1 and bx1 < 79) else flag[2]
                    # South gutter curb edge at y=46..47
                    elif y == 47:
                        col = flag[1] if (x == bx1 and bx1 < 79) else stone[1]
                    elif y == 46:
                        col = flag[1] if (x == bx1 and bx1 < 79) else flag[2]
                    # Recessed mortar joints between flagstones
                    elif y == y1:
                        col = flag[1] if (x + c_idx) % 4 != 0 else pave[1]
                    elif x == bx1 and bx1 < 79:
                        col = flag[1]
                    # Top-left stone bevel highlight
                    elif y == y0 or (x == bx0 and bx0 > 0 and y < y1 - 1):
                        col = hi_c
                    # Subtle surface texture pit
                    elif (x * 7 + y * 13) % 29 == 0:
                        col = sh_c
                    else:
                        col = base_c
                    px(img, x, y, col)

    # Tiny flat moss specks tucked right along north/south curb mortar (does not obstruct!)
    for mx in (10, 26, 52, 68):
        px(img, mx, 17, moss[2])
    for mx in (15, 34, 61, 74):
        px(img, mx, 46, moss[2])

    # =========================================================================
    # ROW 3 (y=48..63): South Stone Parapet Wall + Masonry Arch Fascia &
    # Shadowed Stone Bridge Arch Opening (ZERO semi-transparent pixels!)
    # =========================================================================
    # South parapet coping top (x=8..71, y=48..52)
    hline(img, 8, 71, 48, stone[0])  # crisp separation from walkable deck
    for x in range(8, 72):
        joint = (x % 9 == 4)
        px(img, x, 49, stone[3] if joint else (conc[6] if x % 4 != 0 else stone[6]))
        px(img, x, 50, stone[2] if joint else (stone[5] if (x // 9) % 2 == 0 else conc[5]))
        px(img, x, 51, stone[2])  # coping overhang lip
        px(img, x, 52, pave[0])   # sharp under-coping drip shadow

    # South Masonry Spandrel & Grand Segmental Stone Arch (x=9..70, y=53..63)
    cx_arch = 39.5
    for y in range(53, 64):
        stagger = 4 if ((y - 53) // 3) % 2 == 1 else 0
        for x in range(9, 71):
            dx = (x - cx_arch)
            # Elliptical segmental arch equations
            # Intrados (inner opening): half-width 15.0 at y=63, crown at y=56.2
            d_in = (dx / 15.2) ** 2 + ((y - 63.5) / 7.5) ** 2
            # Extrados (outer ring of wedge voussoirs): half-width 19.5 at y=63, crown at y=52.8
            d_out = (dx / 19.5) ** 2 + ((y - 63.5) / 10.7) ** 2

            if d_in < 1.0:
                # Inside the stone bridge arch opening!
                # Clean bottom arch cutout at y=62..63 (x=27..52) + deep 3D recessed stone barrel vault above!
                if y >= 62 and abs(dx) < 12.8:
                    px(img, x, y, CLEAR)
                elif d_in > 0.80:
                    # Crisp shadowed inner arch outline
                    px(img, x, y, stone[0])
                else:
                    # Deep shadowed stone barrel-vault ceiling receding under bridge
                    if dx < -5 and y < 60:
                        col = pave[1] if (x + y) % 4 != 0 else pave[0]
                    elif y < 59:
                        col = pave[0]
                    else:
                        col = ink[0]  # deep under-bridge vault shadow
                    px(img, x, y, col)
            elif d_out <= 1.0:
                # Radiating wedge-shaped stone arch voussoirs + central keystone!
                if 38 <= x <= 41 and y <= 56:
                    # Prominent central keystone
                    if x in (38, 41) or y == 56:
                        col = stone[1] if x == 41 else stone[5]
                    else:
                        col = stone[6] if y <= 54 else stone[4]
                else:
                    angle = math.atan2(63.5 - y, dx)
                    sector = int(angle / (math.pi / 9.0))
                    frac = (angle / (math.pi / 9.0)) - sector
                    if frac < 0.14 or d_out > 0.92:
                        col = stone[1]  # radial mortar joint between voussoirs
                    else:
                        col = stone[5] if dx < 0 else (stone[4] if sector % 2 == 0 else stone[3])
                px(img, x, y, col)
            else:
                # Spandrel coursed mountain granite wall (left & right of arch)
                if y == 63:
                    col = ink[0] if x in (24, 55) else stone[0]
                elif (y - 53) % 3 == 2:
                    col = stone[1]
                elif (x + stagger) % 7 == 0:
                    col = stone[1]
                else:
                    col = stone[3] if dx < 0 else (pave[2] if (x + y) % 5 == 0 else stone[2])
                px(img, x, y, col)

    # Projecting central keystone top overlap onto coping lip (x=38..41, y=51..52)
    hline(img, 38, 41, 51, stone[6])
    hline(img, 38, 41, 52, stone[4])
    px(img, 37, 52, stone[0])
    px(img, 42, 52, stone[0])

    # Moss accents on lower spandrel masonry near stream moisture
    for mx, my in ((11, 61), (12, 62), (21, 62), (58, 62), (67, 62), (68, 61)):
        px(img, mx, my, moss[2])

    # West & East South Corner Bollards / Abutment Piers (x=0..8 and x=71..79, y=48..63)
    def draw_south_bollard(bx: int, bw: int) -> None:
        x1 = bx + bw - 1
        hline(img, bx, x1, 48, stone[0])
        for y in (49, 50):
            px(img, bx, y, stone[0])
            px(img, x1, y, stone[0])
            for x in range(bx + 1, x1):
                px(img, x, y, stone[6] if (x < bx + 4 and y == 49) else (stone[5] if x < bx + 6 else stone[4]))
        hline(img, bx, x1, 51, stone[2])
        px(img, bx, 51, stone[0])
        px(img, x1, 51, stone[0])
        hline(img, bx + 1, x1 - 1, 52, stone[1])
        px(img, bx, 52, stone[0])
        px(img, x1, 52, stone[0])

        for y in range(53, 63):
            px(img, bx, y, stone[0])
            px(img, x1, y, stone[0])
            for x in range(bx + 1, x1):
                if y in (56, 60):
                    px(img, x, y, stone[1])
                elif x == bx + 1:
                    px(img, x, y, stone[4])
                elif x == x1 - 1:
                    px(img, x, y, stone[1])
                else:
                    px(img, x, y, stone[3] if y < 59 else stone[2])
        hline(img, bx, x1, 63, ink[0])

    draw_south_bollard(0, 9)
    draw_south_bollard(71, 9)

    return img


# ---------------------------------------------------------------------------
# Main batch execution + programmatic verification
# ---------------------------------------------------------------------------
def verify_image(path: Path, expected_size: tuple[int, int]) -> dict[str, int | str]:
    im = Image.open(path).convert("RGBA")
    assert im.size == expected_size, f"{path.name}: size {im.size} != {expected_size}"
    pal_v = 0
    alpha_v = 0
    black_v = 0
    opaque_px = 0
    for r, g, b, a in im.getdata():
        if a not in (0, 255):
            alpha_v += 1
        if a > 0:
            opaque_px += 1
            if (r, g, b) == (0, 0, 0):
                black_v += 1
            if (r, g, b) not in ALLOWED_RGB:
                pal_v += 1
    assert pal_v == 0, f"{path.name}: palette_violations={pal_v}"
    assert alpha_v == 0, f"{path.name}: alpha_violations={alpha_v}"
    assert black_v == 0, f"{path.name}: pure_black={black_v}"
    return {
        "name": path.name,
        "size": f"{im.width}x{im.height}",
        "opaque_px": opaque_px,
        "palette_violations": pal_v,
        "alpha_violations": alpha_v,
        "pure_black": black_v,
    }


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    specs = [
        ("fs-p2-bd-walled-market-hitching-rail.png", (48, 32), gen_hitching_rail),
        ("fs-p2-bd-walled-market-trough.png", (32, 32), gen_market_trough),
        ("fs-p2-bd-walled-market-toll-booth.png", (32, 64), gen_toll_booth),
        ("fs-p2-bd-fishing-port-drying-rack-b.png", (48, 32), gen_drying_rack),
        ("fs-p2-bd-fishing-port-upturned-boat.png", (32, 32), gen_upturned_boat),
        ("fs-p2-bd-mountain-pass-stone-bridge.png", (80, 64), gen_stone_bridge),
    ]

    for filename, expected_size, builder in specs:
        out_path = OUT_DIR / filename
        img = builder()
        img.save(out_path, format="PNG")
        res = verify_image(out_path, expected_size)
        print(json.dumps(res))


if __name__ == "__main__":
    main()
