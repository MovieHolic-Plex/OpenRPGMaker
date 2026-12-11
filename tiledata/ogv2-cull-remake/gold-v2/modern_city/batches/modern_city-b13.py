#!/usr/bin/env python3
"""Bespoke 1-pass pixel-art generator for modern_city-b13 (10 items).

Palette: harness/object-gen-v2/palettes/hunter-gate.json (locked, 0 pure black, binary alpha).
Zero shared box34()/framed_rect() templates — every item has custom hand-crafted pixel geometry.
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from PIL import Image


ROOT = Path(__file__).resolve().parents[5]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "modern_city-b13_out"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hspan(img: Image.Image, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vspan(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


# ---------------------------------------------------------------------------
# 1. mc-in-r10-station-ic-charger (16x32) — 교통카드 충전기
# ---------------------------------------------------------------------------
def make_station_ic_charger(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    gr = R["green"]
    fo = R["foliage"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]
    or_ = R["orange"]
    tl = R["teal"]
    ku = R["kuro"]
    ink = R["ink"]

    # Grounded contact shadow (bottom & right offset)
    hspan(img, 3, 14, 30, ku[0])
    hspan(img, 4, 13, 31, ku[1])
    vspan(img, 14, 21, 29, ku[0])

    # Curved overhanging 3/4 top hood (y=2..6: 5px visible 3/4 top plane)
    hspan(img, 3, 12, 2, gr[1])
    hspan(img, 2, 13, 3, gr[4])
    px(img, 2, 3, gr[2])
    px(img, 13, 3, gr[2])
    hspan(img, 3, 9, 3, gr[5])  # upper-left light catch
    for y in (4, 5):
        hspan(img, 1, 13, y, gr[3])
        px(img, 1, y, gr[1])
        px(img, 13, y, gr[1])
        hspan(img, 2, 10, y, gr[4])
    # Front bevel edge of top hood (y=6)
    hspan(img, 1, 13, 6, gr[5])
    px(img, 1, 6, gr[2])
    px(img, 13, 6, gr[2])
    px(img, 12, 6, gr[4])

    # Front header fascia (y=7..9) with sleek dark sign bar, IC card glyph & amber LED
    hspan(img, 1, 13, 7, fo[3])
    px(img, 1, 7, gr[0])
    px(img, 13, 7, gr[0])
    for y in (8, 9):
        hspan(img, 1, 13, y, gr[1])
        px(img, 1, y, gr[0])
        px(img, 13, y, gr[0])
    # Dark sign window (x=3..11, y=7..8) with crisp white IC card badge + amber indicator
    hspan(img, 3, 11, 7, gr[0])
    hspan(img, 3, 11, 8, gr[0])
    hspan(img, 4, 6, 7, wh[6])   # mini white transit card icon
    hspan(img, 4, 6, 8, tl[5])
    px(img, 8, 7, gr[5])
    px(img, 8, 8, gr[4])
    hspan(img, 10, 11, 7, or_[5])  # glowing amber service LED

    # Recessed upper screen bay (y=10..17, inset slightly under hood)
    hspan(img, 2, 12, 10, ink[0])  # deep under-canopy eave shadow
    for y in range(11, 18):
        px(img, 2, y, gr[1])
        px(img, 3, y, gr[3])
        px(img, 11, y, gr[2])
        px(img, 12, y, gr[0])
        hspan(img, 4, 10, y, st[1])  # dark screen bezel

    # Glowing touchscreen (x=4..10, y=11..16)
    for y in range(11, 17):
        for x in range(4, 11):
            c = gl[4] if (x + y) % 4 != 0 else gl[5]
            if y == 11:
                c = gl[2]
            px(img, x, y, c)
    # Diagonal glass sheen + clear charge amount buttons on touchscreen
    px(img, 5, 12, wh[6])
    px(img, 4, 13, gl[6])
    px(img, 6, 12, gl[6])
    hspan(img, 5, 6, 14, wh[6])
    hspan(img, 8, 9, 14, or_[5])
    hspan(img, 5, 9, 15, tl[5])

    # Protruding 3/4 transaction shelf / card & cash deck (y=18..20, juts out x=1..13)
    hspan(img, 1, 13, 18, st[5])
    px(img, 1, 18, st[2])
    px(img, 13, 18, st[2])
    hspan(img, 1, 13, 19, st[4])
    px(img, 1, 19, st[1])
    px(img, 13, 19, st[1])
    # Left: glowing cyan/teal IC contactless tap pad on the angled deck
    hspan(img, 3, 6, 18, tl[5])
    hspan(img, 3, 6, 19, tl[3])
    px(img, 4, 18, wh[6])
    px(img, 5, 18, wh[5])
    # Right: bill acceptor slot & amber guide LEDs
    hspan(img, 8, 11, 18, ink[0])
    px(img, 8, 19, or_[5])
    px(img, 11, 19, or_[4])
    hspan(img, 9, 10, 19, st[1])
    # Front lip of protruding shelf (y=20)
    hspan(img, 1, 13, 20, st[2])
    px(img, 1, 20, gr[0])
    px(img, 13, 20, gr[0])
    hspan(img, 3, 6, 20, gr[4])  # transit green accent under card pad

    # Lower pedestal cabinet (y=21..29) — green side cheeks + brushed steel service front
    hspan(img, 2, 13, 21, ink[0])  # crisp shadow under jutting deck
    px(img, 2, 21, gr[0])
    px(img, 13, 21, gr[0])
    for y in range(22, 28):
        px(img, 2, y, gr[0])
        px(img, 3, y, gr[3] if y < 27 else gr[2])
        px(img, 12, y, gr[1])
        px(img, 13, y, gr[0])
        for x in range(4, 12):
            base = st[4] if x < 8 else st[3]
            if x == 4:
                base = st[5]
            elif x == 11:
                base = st[2]
            px(img, x, y, base)

    # Receipt / coin return recess + lock keyhole + green transit band
    hspan(img, 5, 7, 23, ink[0])
    hspan(img, 5, 7, 24, st[2])
    px(img, 10, 24, st[1])
    px(img, 10, 25, st[5])
    hspan(img, 5, 10, 26, gr[3])
    hspan(img, 5, 8, 26, gr[4])

    # Recessed dark kickplate (y=28..29)
    hspan(img, 2, 13, 28, ku[2])
    px(img, 2, 28, ku[0])
    px(img, 13, 28, ku[0])
    hspan(img, 2, 13, 29, ku[0])
    hspan(img, 4, 11, 29, ku[1])

    return img


# ---------------------------------------------------------------------------
# 2. mc-in-r10-station-platform-edge (32x16, flat ground) — 승강장 끝 점자 띠
# ---------------------------------------------------------------------------
def make_station_platform_edge(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    la = R["lane"]
    pv = R["pavement"]
    co = R["concrete"]
    wh = R["white"]
    cw = R["coolwhite"]
    or_ = R["orange"]
    ch = R["cha"]
    rd = R["red"]

    # Seamless horizontal 32x16 platform edge strip:
    # y=0..2: inner cool granite platform slab transition
    for y in range(0, 3):
        for x in range(32):
            c = la[3] if (x + y) % 5 != 0 else la[4]
            if y == 2:
                c = la[1]
            if x in (0, 16):
                c = la[1]
            elif x in (1, 17) and y < 2:
                c = la[5]
            px(img, x, y, c)

    # y=3..9: two 16x7 yellow tactile tenji warning blocks (x=0..15, x=16..31)
    for tile_x in (0, 16):
        for ry in range(7):
            y = 3 + ry
            for rx in range(16):
                x = tile_x + rx
                if ry == 0:
                    c = or_[5] if rx > 0 else ch[6]
                elif ry == 6:
                    c = or_[3]
                elif rx == 0:
                    c = ch[7]
                elif rx == 15:
                    c = or_[3]
                else:
                    c = or_[4]
                px(img, x, y, c)

        # Even 5x2 tactile blister dome grid per 16px block (clear square tenji bumps!)
        for bx in (1, 4, 7, 10, 13):
            for by in (4, 7):
                px(img, tile_x + bx, by, wh[5] if bx == 1 and by == 4 else or_[5])
                px(img, tile_x + bx + 1, by, ch[7])
                px(img, tile_x + bx, by + 1, or_[4])
                px(img, tile_x + bx + 1, by + 1, or_[2])

    # y=10..12: crisp white platform boundary line on textured granite coping
    for x in range(32):
        joint = x in (0, 16)
        px(img, x, 10, cw[2] if joint else wh[5])
        px(img, x, 11, cw[3] if joint else wh[6])
        px(img, x, 12, cw[2] if joint else cw[4])
        if x % 4 == 2:
            px(img, x, 11, cw[4])

    # y=13..15: 3/4 granite platform drop-off coping lip + embedded safety reflectors
    for x in range(32):
        joint = x in (0, 16)
        px(img, x, 13, pv[3] if joint else wh[6])
        px(img, x, 14, pv[1] if joint else co[2])
        px(img, x, 15, pv[0] if joint else pv[1])

    for mx in (7, 23):
        px(img, mx, 14, rd[4])
        px(img, mx + 1, 14, or_[5])

    return img


# ---------------------------------------------------------------------------
# 3. mc-in-r10-train-door-sill (32x16, flat ground) — 출입문 문턱 안전 띠
# ---------------------------------------------------------------------------
def make_train_door_sill(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    st = R["steel"]
    wh = R["white"]
    as_ = R["asphalt"]
    ku = R["kuro"]
    or_ = R["orange"]
    ch = R["cha"]

    # Top inner aluminum trim strip (x=2..29, y=1)
    hspan(img, 2, 29, 1, st[3])
    hspan(img, 3, 28, 1, st[4])

    # Inner dark rubber safety mat with neat yellow dot matrix (x=3..28, y=2..7)
    for y in range(2, 8):
        for x in range(3, 29):
            c = as_[2] if y < 6 else as_[1]
            if y == 2:
                c = or_[4] if x not in (15, 16) else ku[2]  # slim yellow caution border
            elif y == 7:
                c = ku[1]
            px(img, x, y, c)

    # Clean, evenly spaced 2-row yellow safety dot array (x=4..27, y=4 and y=6)
    for x in range(4, 28, 3):
        if x in (15, 16):
            continue
        px(img, x, 4, or_[5])
        px(img, x + 1, 4, ch[6])
        px(img, x, 6, ch[7])
        px(img, x + 1, 6, or_[4])

    # Center sliding-door meet seam on inner threshold mat (x=15..16)
    vspan(img, 15, 2, 7, ku[2])
    vspan(img, 16, 2, 7, ku[1])
    px(img, 15, 2, or_[5])
    px(img, 16, 2, or_[5])

    # Brushed stainless-steel sliding door sill plate with twin guide grooves (x=3..28, y=8..14)
    for x in range(3, 29):
        sheen = st[6] if 6 <= x <= 13 or 19 <= x <= 24 else st[5]
        px(img, x, 8, wh[5] if 7 <= x <= 12 else st[6])
        px(img, x, 9, sheen)
        px(img, x, 10, st[1])                              # upper sliding door track groove
        px(img, x, 11, st[6] if x % 6 != 0 else st[4])     # raised center guide rib
        px(img, x, 12, st[1])                              # lower sliding door track groove
        px(img, x, 13, sheen)                              # outer sill lip top
        px(img, x, 14, st[2])                              # 3/4 front vertical lip
        px(img, x, 15, ku[1])                              # floor contact line

    # Center door-stopper latch block in the stainless track (x=15..16, y=9..13)
    for y in range(9, 14):
        px(img, 15, y, st[3] if y != 11 else st[5])
        px(img, 16, y, st[2] if y != 11 else st[4])

    # Left & right heavy cast-steel door-post base shoes (x=0..2 and x=29..31, y=0..15)
    for side_x in (0, 29):
        for y in range(0, 15):
            for dx in range(3):
                x = side_x + dx
                if y == 0:
                    c = st[2]
                elif y <= 3:
                    c = st[5] if dx == 1 else st[4]
                elif y == 4:
                    c = wh[5] if dx < 2 else st[5]
                elif y == 14:
                    c = st[1]
                else:
                    c = st[4] if dx == 0 else (st[3] if dx == 1 else st[2])
                px(img, x, y, c)
        px(img, side_x + 1, 2, wh[6])
        px(img, side_x + 1, 8, st[1])
        px(img, side_x + 1, 11, st[1])
        hspan(img, side_x, side_x + 2, 15, ku[0])

    return img


# ---------------------------------------------------------------------------
# 4. mc-in-r10-dept-accessory-wall (32x32, wall) — 잡화 훅 벽
# ---------------------------------------------------------------------------
def make_dept_accessory_wall(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cr = R["cream"]
    ch = R["cha"]
    so = R["soil"]
    ea = R["earth"]
    mp = R["maple"]
    br = R["brick"]
    ak = R["aka"]
    nv = R["navy"]
    or_ = R["orange"]
    st = R["steel"]
    wh = R["white"]
    ku = R["kuro"]

    # Grounded contact shadow
    hspan(img, 2, 30, 30, ku[0])
    hspan(img, 3, 29, 31, ku[1])
    vspan(img, 30, 24, 29, ku[0])

    # Top walnut canopy — 5px deep 3/4 top plane (y=1..5) + front lip (y=6) + recessed eave shadow (y=7)
    hspan(img, 2, 29, 1, dw[1])
    for y in range(2, 6):
        hspan(img, 1, 29, y, fw[3] if y < 4 else fw[4])
        px(img, 1, y, dw[1])
        px(img, 29, y, dw[1])
        for gx in (5, 6, 13, 14, 21, 22, 26):
            if (gx + y) % 3 == 0:
                px(img, gx, y, wd[4])
    # Brass brand plaque mounted on top-center lip (x=12..19, y=1..2)
    hspan(img, 12, 19, 1, ch[6])
    hspan(img, 13, 18, 2, ch[7])
    px(img, 12, 2, ch[4])
    px(img, 19, 2, ch[4])

    # Front edge of walnut cornice (y=6) + deep eave shadow with 3 recessed warm spotlights (y=7)
    hspan(img, 1, 29, 6, fw[5])
    px(img, 1, 6, dw[1])
    px(img, 29, 6, dw[1])
    hspan(img, 12, 19, 6, ch[6])
    hspan(img, 1, 29, 7, dw[1])  # crisp 3/4 under-eave shadow!
    for sx in (7, 15, 23):
        px(img, sx, 7, or_[5])
        px(img, sx + 1, 7, ch[7])

    # Side walnut vertical frame pilasters (x=1..3 and x=27..29, y=7..23)
    for y in range(7, 24):
        px(img, 1, y, dw[1])
        px(img, 2, y, fw[3])
        px(img, 3, y, wd[2])
        px(img, 27, y, wd[3])
        px(img, 28, y, fw[2])
        px(img, 29, y, dw[0])

    # Cream perforated pegboard backplane (x=4..26, y=8..22)
    for y in range(8, 23):
        for x in range(4, 27):
            c = cr[5] if y < 12 else (cr[4] if y < 19 else cr[3])
            if y == 8 and (abs(x - 7) <= 2 or abs(x - 15) <= 2 or abs(x - 23) <= 2):
                c = cr[6]  # gentle spotlight pool on upper pegboard
            if x % 2 == 1 and y % 2 == 0 and 9 <= y <= 21:
                c = cr[2]
            px(img, x, y, c)

    # --- Zone 1 (x=5..12): Three hanging full-grain leather belts (2px wide rich straps!) ---
    belts = [
        (5, so[5], so[3], so[1], or_[5]),   # cognac leather belt
        (8, dw[4], dw[2], dw[0], st[6]),    # espresso dark leather belt
        (11, mp[4], mp[3], mp[1], ch[7]),   # oxblood cordovan belt
    ]
    for bx, hi, mid, lo, buckle in belts:
        px(img, bx, 8, st[5])               # chrome peg hook
        # Metallic belt buckle at y=9..10
        px(img, bx, 9, wh[6] if buckle == st[6] else buckle)
        px(img, bx + 1, 9, buckle)
        px(img, bx, 10, buckle)
        px(img, bx + 1, 10, ch[4])
        # 2px leather strap hanging y=11..20 + tapered tip y=21
        for sy in range(11, 21):
            px(img, bx, sy, hi if sy % 4 != 0 else mid)
            px(img, bx + 1, sy, mid if sy not in (16, 18) else lo)
        px(img, bx, 21, lo)

    # --- Zone 2 (x=14..20): Two rows of hanging leather wallets & cardholders ---
    # Top Left wallet (x=14..16, y=10..14): cognac bifold
    px(img, 15, 9, st[5])
    for wy in range(10, 15):
        hspan(img, 14, 16, wy, ch[6] if wy == 10 else ch[5])
        px(img, 16, wy, ch[3])
    px(img, 15, 12, or_[5])

    # Top Right cardholder (x=18..20, y=10..14): burgundy leather
    px(img, 19, 9, st[5])
    for wy in range(10, 15):
        hspan(img, 18, 20, wy, br[5] if wy == 10 else br[3])
        px(img, 20, wy, br[1])
    hspan(img, 18, 19, 12, br[4])

    # Bottom Left key-pouch (x=14..16, y=16..20): navy grained leather
    px(img, 15, 15, st[5])
    for wy in range(16, 21):
        hspan(img, 14, 16, wy, nv[4] if wy == 16 else nv[2])
        px(img, 16, wy, nv[1])
    px(img, 15, 18, or_[5])

    # Bottom Right zip coin-case (x=18..20, y=16..20): tan saddle leather
    px(img, 19, 15, st[5])
    for wy in range(16, 21):
        hspan(img, 18, 20, wy, ea[4] if wy == 16 else ea[2])
        px(img, 20, wy, ea[0])
    px(img, 18, 16, or_[5])

    # --- Zone 3 (x=22..26): Hanging mini crossbody saddle bag + luggage tag ---
    px(img, 24, 8, st[5])
    px(img, 23, 9, ak[3])
    px(img, 25, 9, ak[2])
    vspan(img, 22, 10, 12, ak[3])
    vspan(img, 26, 10, 12, ak[2])
    hspan(img, 22, 26, 12, ak[5])
    hspan(img, 22, 26, 13, ak[4])
    hspan(img, 22, 26, 14, ak[3])
    px(img, 24, 14, or_[5])  # brass flap clasp
    hspan(img, 22, 26, 15, ak[4])
    hspan(img, 22, 26, 16, ak[3])
    hspan(img, 23, 25, 17, ak[2])
    # Small leather luggage tag below (x=23..25, y=19..21)
    px(img, 24, 18, st[4])
    hspan(img, 23, 25, 19, ch[5])
    hspan(img, 23, 25, 20, ch[4])
    px(img, 24, 20, wh[5])

    # Protruding lower walnut display ledge & drawer plinth (x=1..29, y=22..29)
    hspan(img, 2, 28, 22, dw[2])
    for y in range(23, 26):
        hspan(img, 1, 29, y, fw[4] if y < 25 else fw[5])
        px(img, 1, y, dw[1])
        px(img, 29, y, dw[1])
    # Items displayed on the 3/4 protruding shelf top:
    hspan(img, 4, 8, 22, nv[3])
    hspan(img, 4, 8, 23, nv[2])
    px(img, 6, 22, or_[5])
    hspan(img, 12, 17, 22, ak[4])
    hspan(img, 12, 17, 23, ak[3])
    px(img, 14, 23, or_[5])
    hspan(img, 21, 23, 23, wh[6])
    px(img, 22, 24, ch[5])

    # Front cabinet drawers below shelf (y=26..29)
    hspan(img, 1, 29, 26, dw[1])
    for y in range(27, 29):
        hspan(img, 1, 29, y, wd[2] if y == 27 else wd[1])
        px(img, 1, y, dw[0])
        px(img, 29, y, dw[0])
        px(img, 15, y, dw[0])
    hspan(img, 7, 9, 27, ch[6])
    hspan(img, 21, 23, 27, ch[6])
    hspan(img, 1, 29, 29, dw[0])

    return img


# ---------------------------------------------------------------------------
# 5. mc-in-r10-dept-cosmetic-island (32x32, floor) — 화장품 테스트 아일랜드
# ---------------------------------------------------------------------------
def make_dept_cosmetic_island(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    gl = R["glass"]
    ch = R["cha"]
    or_ = R["orange"]
    pk = R["pink"]
    rd = R["red"]
    ak = R["aka"]
    br = R["brick"]
    tl = R["teal"]
    ku = R["kuro"]

    # Rounded contact shadow beneath curved waterfall counter island
    hspan(img, 4, 28, 29, ku[0])
    hspan(img, 5, 27, 30, ku[1])
    px(img, 29, 27, ku[0])
    px(img, 29, 28, ku[0])

    # Continuous vertical outer silhouette (x=2..29 from y=11..26 — ZERO pinched waist!)
    # First paint the lower curved front counter body (y=15..28) so the top front curve overlaps cleanly
    body_spans = {
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (2, 29),
        23: (2, 29),
        24: (2, 29),
        25: (2, 29),
        26: (2, 29),
        27: (3, 28),
        28: (4, 27),
    }
    for y, (x0, x1) in body_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0:
                c = cw[1]
            elif x == x1:
                c = cw[0]
            elif y == 28:
                c = ch[3] if x < 20 else ch[2]  # recessed brass toe-kick
            else:
                if x < 6:
                    c = wh[5]
                elif x < 21:
                    c = wh[4]
                elif x < 26:
                    c = cw[3]
                else:
                    c = cw[2]
            px(img, x, y, c)

    # Now paint the 3/4 rounded-corner white lacquer countertop (y=9..18) + front lip bevel & gold belt
    top_spans = {
        9: (5, 26),
        10: (3, 28),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
        15: (2, 29),
        16: (2, 29),
        17: (3, 28),
        18: (5, 26),
    }
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 9 or x == x0 or x == x1:
                # Front curve at y=17..18 gets bright beveled marble rim; back/sides get coolwhite outline
                if y >= 17 and x0 < x < x1:
                    c = wh[6]
                elif y >= 17:
                    c = cw[3]
                else:
                    c = cw[2] if x < 16 else cw[1]
            elif y == 18:
                c = wh[6]
            else:
                c = wh[6] if (x + y) < 31 else wh[5]
            px(img, x, y, c)

    # Curved champagne-gold trim ribbon following the front contour just below countertop lip!
    for x in range(2, 30):
        gy = 19 if 5 <= x <= 26 else (18 if x in (3, 4, 27, 28) else 17)
        if x in (2, 29):
            c = ch[4]
        elif x < 15:
            c = ch[7]
        elif x < 23:
            c = ch[6]
        else:
            c = ch[5]
        px(img, x, gy, cw[2])      # 1px under-lip shadow
        px(img, x, gy + 1, c)      # continuous curved gold ribbon!

    # Illuminated frosted cosmetics niche in the front panel (x=7..24, y=22..26)
    hspan(img, 7, 24, 22, ch[5])
    for y in range(23, 27):
        px(img, 7, y, cw[2])
        px(img, 24, y, cw[2])
        for x in range(8, 24):
            px(img, x, y, cr[6] if y == 23 else cr[5])
    for bx, col in ((9, pk[4]), (12, rd[3]), (15, or_[4]), (18, tl[4]), (21, ak[4])):
        px(img, bx, 24, col)
        px(img, bx, 25, wh[6])
        px(img, bx + 1, 25, col)

    # --- Countertop Props ---
    # 1. Back-left acrylic riser + perfume & serum bottles (x=5..13, y=4..11)
    hspan(img, 5, 13, 10, gl[5])
    hspan(img, 5, 13, 11, cw[3])
    px(img, 7, 4, or_[5])
    px(img, 7, 5, ch[6])
    for py in range(6, 10):
        px(img, 6, py, pk[5] if py < 8 else pk[4])
        px(img, 7, py, wh[6] if py == 7 else pk[4])
        px(img, 8, py, pk[2])
    px(img, 11, 5, wh[6])
    px(img, 11, 6, ch[6])
    for py in range(7, 10):
        px(img, 10, py, tl[5])
        px(img, 11, py, tl[4])
        px(img, 12, py, tl[2])

    # 2. Foreground-left dark velvet tester tray with eyeshadow quad & upright lipstick row (x=5..17, y=12..16)
    for ty in range(12, 17):
        hspan(img, 5, 17, ty, ku[1] if ty > 12 else ku[2])
    px(img, 6, 13, pk[4])
    px(img, 7, 13, ch[7])
    px(img, 6, 14, ak[4])
    px(img, 7, 14, br[3])
    vspan(img, 8, 13, 14, ku[3])
    lipsticks = [(10, rd[4], rd[2]), (12, pk[4], pk[2]), (14, or_[4], ak[3]), (16, rd[3], br[2])]
    for lx, tip_hi, tip_lo in lipsticks:
        px(img, lx, 11, tip_hi)
        px(img, lx, 12, tip_lo)
        px(img, lx, 13, ch[6])
        px(img, lx, 14, ku[0])
        px(img, lx, 15, ku[2])

    # 3. Back-right rising Oval Vanity Mirror in slim brass frame (x=19..27, y=1..13)
    hspan(img, 21, 25, 13, ch[4])
    hspan(img, 22, 24, 12, ch[6])
    px(img, 23, 10, ch[5])
    px(img, 23, 11, ch[6])
    for y in range(1, 11):
        for x in range(19, 28):
            dx = (x - 23.0) / 4.0
            dy = (y - 5.5) / 4.6
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.62:
                    c = or_[5] if (x + y) < 28 else ch[4]
                else:
                    diag = (x - 19) + (y - 1)
                    if diag in (5, 6):
                        c = wh[6]
                    elif diag in (4, 7):
                        c = gl[6]
                    else:
                        c = gl[5] if y < 6 else gl[4]
                px(img, x, y, c)

    # 4. Front-right open blush compact & tissue dispenser (x=19..25, y=14..16)
    hspan(img, 19, 21, 15, ku[2])
    px(img, 20, 15, pk[4])
    px(img, 20, 14, gl[6])
    hspan(img, 23, 25, 14, wh[6])
    hspan(img, 23, 25, 15, cw[3])

    return img


# ---------------------------------------------------------------------------
# 6. mc-in-r10-dept-handbag-vitrine (32x32, wall) — 명품 가방 유리 진열장
# ---------------------------------------------------------------------------
def make_dept_handbag_vitrine(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = R["darkwood"]
    ch = R["cha"]
    or_ = R["orange"]
    cr = R["cream"]
    gl = R["glass"]
    wh = R["white"]
    rd = R["red"]
    nv = R["navy"]
    so = R["soil"]
    fo = R["foliage"]
    ku = R["kuro"]

    # Grounded shadow
    hspan(img, 2, 30, 30, ku[0])
    hspan(img, 3, 29, 31, ku[1])
    vspan(img, 30, 25, 29, ku[0])

    # Stepped luxury boutique finial crest (x=10..21, y=1) + 5px 3/4 top canopy (y=2..6)
    hspan(img, 10, 21, 1, ch[5])
    hspan(img, 11, 20, 1, ch[7])
    for y in range(2, 6):
        hspan(img, 2, 29, y, dw[3] if y < 4 else dw[4])
        px(img, 2, y, ch[4])
        px(img, 3, y, ch[6])
        px(img, 28, y, ch[5])
        px(img, 29, y, ch[3])
        if y == 2:
            hspan(img, 3, 28, 2, ch[6])
    # Front continuous brushed-brass cornice bar (y=6)
    hspan(img, 2, 29, 6, or_[5])
    px(img, 2, 6, ch[4])
    px(img, 29, 6, ch[3])
    hspan(img, 11, 20, 6, ch[7])

    # Outer brass vitrine pillars (x=2..3 and x=28..29, y=7..23) & center mullion (x=15..16)
    for y in range(7, 24):
        px(img, 2, y, ch[3])
        px(img, 3, y, ch[6] if y % 5 != 0 else or_[5])
        px(img, 15, y, ch[6])
        px(img, 16, y, ch[4])
        px(img, 28, y, ch[5])
        px(img, 29, y, ch[2])

    # 2x2 Lit Glass Cubbies with crisp top eave recess + warm museum downlights + 3/4 shelf floor
    cubbies = [
        (4, 14, 7, 14),
        (17, 27, 7, 14),
        (4, 14, 16, 23),
        (17, 27, 16, 23),
    ]
    for x0, x1, y0, y1 in cubbies:
        cx = (x0 + x1) // 2
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y0:
                    # Dark bronze light valance with centered pinpoint LED downlight
                    c = wh[6] if abs(x - cx) <= 1 else (or_[5] if abs(x - cx) == 2 else dw[2])
                elif y >= y1 - 1:
                    c = cr[5] if y == y1 - 1 else ch[5]
                else:
                    dist = abs(x - cx) + (y - y0) // 2
                    c = cr[6] if dist <= 3 else (cr[5] if dist <= 5 else cr[4])
                px(img, x, y, c)
        px(img, x0 + 1, y0 + 2, gl[6])
        px(img, x0, y0 + 3, gl[6])

    # Middle brass shelf divider across full vitrine (y=15)
    hspan(img, 3, 28, 15, or_[5])
    px(img, 3, 15, ch[6])
    px(img, 28, 15, ch[4])

    # --- 4 Distinct Designer Handbags (clear open handles + structured luxury bodies) ---
    # 1. Top-Left: Crimson Kelly structured top-handle bag
    hspan(img, 8, 10, 8, rd[2])
    px(img, 7, 9, rd[2])
    px(img, 11, 9, rd[2])
    hspan(img, 7, 11, 10, rd[4])
    hspan(img, 6, 12, 11, rd[3])
    px(img, 9, 11, or_[5])         # gold Kelly turn-lock
    hspan(img, 6, 12, 12, rd[3])
    px(img, 6, 12, rd[4])
    px(img, 12, 12, rd[1])
    hspan(img, 6, 12, 13, rd[2])
    hspan(img, 7, 12, 14, ch[4])

    # 2. Top-Right: Sapphire-navy quilted flap bag with dainty gold chain arch
    hspan(img, 21, 23, 8, ch[6])
    px(img, 20, 9, ch[7])
    px(img, 24, 9, ch[5])
    hspan(img, 19, 25, 10, nv[4])
    for qx in range(19, 26):
        px(img, qx, 11, nv[3] if qx % 2 == 0 else nv[2])
        px(img, qx, 12, nv[2] if qx % 2 == 0 else nv[1])
    hspan(img, 19, 25, 13, nv[1])
    px(img, 22, 11, or_[5])        # gold double-clasp
    hspan(img, 20, 25, 14, ch[4])

    # 3. Bottom-Left: Camel/cognac Birkin tote with twin open handles & charm
    px(img, 7, 17, so[3])
    px(img, 8, 17, so[3])
    px(img, 10, 17, so[3])
    px(img, 11, 17, so[3])
    px(img, 7, 18, so[4])
    px(img, 11, 18, so[2])
    for ty in range(19, 23):
        hspan(img, 6, 12, ty, so[5] if ty == 19 else so[4])
        px(img, 12, ty, so[2])
    px(img, 9, 20, or_[5])
    px(img, 10, 21, rd[3])         # hanging leather clochette charm
    hspan(img, 7, 12, 23, ch[4])

    # 4. Bottom-Right: Emerald leather dome handbag with brass hardware
    hspan(img, 21, 23, 17, fo[2])
    px(img, 20, 18, fo[2])
    px(img, 24, 18, fo[1])
    hspan(img, 20, 24, 19, fo[5])
    hspan(img, 19, 25, 20, fo[4])
    px(img, 20, 20, fo[6])
    hspan(img, 19, 25, 21, fo[3])
    px(img, 22, 21, or_[5])
    hspan(img, 19, 25, 22, fo[2])
    hspan(img, 20, 25, 23, ch[4])

    # Stepped wider walnut & brass plinth base (x=1..29, y=24..29)
    hspan(img, 1, 29, 24, ch[6])
    hspan(img, 3, 27, 24, or_[5])
    for y in range(25, 29):
        hspan(img, 1, 29, y, dw[2] if y < 27 else dw[1])
        px(img, 1, y, dw[0])
        px(img, 29, y, dw[0])
        px(img, 15, y, dw[0])
        px(img, 16, y, dw[3])
    hspan(img, 8, 9, 26, or_[5])
    hspan(img, 21, 22, 26, or_[5])
    hspan(img, 1, 29, 29, ku[0])
    hspan(img, 2, 4, 29, ch[5])
    hspan(img, 26, 28, 29, ch[4])

    return img


# ---------------------------------------------------------------------------
# 7. mc-in-r10-dept-jewelry-island (32x32) — 주얼리 원형 아일랜드
# ---------------------------------------------------------------------------
def make_dept_jewelry_island(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    gl = R["glass"]
    ch = R["cha"]
    or_ = R["orange"]
    nv = R["navy"]
    rd = R["red"]
    fo = R["foliage"]
    ku = R["kuro"]

    cx, cy_top = 15.5, 11.5
    rx_out, ry_out = 13.6, 8.2
    rx_in, ry_in = 5.0, 3.1

    # 1. Elliptical ground shadow under cylindrical white pedestal (y=25..30)
    for y in range(25, 31):
        for x in range(4, 29):
            dx = (x - 16.2) / 11.8
            dy = (y - 27.5) / 3.0
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, ku[0] if dy > 0.2 else ku[1])

    # 2. Curved white cylindrical pedestal base (y=15..28)
    for y in range(15, 29):
        for x in range(5, 27):
            nx = (x - cx) / 10.6
            if abs(nx) > 1.0:
                continue
            y_bot = 24.5 + 4.0 * math.sqrt(max(0.0, 1.0 - nx * nx))
            if y <= y_bot:
                if y >= y_bot - 1.0:
                    c = ch[4] if nx > 0.2 else ch[5]  # recessed gold plinth ring
                elif abs(nx) > 0.88:
                    c = cw[1] if nx < 0 else cw[0]
                elif nx < -0.35:
                    c = wh[5]
                elif nx < 0.15:
                    c = wh[6]
                elif nx < 0.55:
                    c = wh[4]
                else:
                    c = cw[2]
                px(img, x, y, c)

    # 3. 3/4 Glass Vitrine Vertical Wall around front outer perimeter (4px deep crystal case)
    glass_h = 4.0
    for x in range(2, 30):
        nx = (x - cx) / rx_out
        if abs(nx) > 1.0:
            continue
        y_front_edge = cy_top + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))
        y0 = int(math.ceil(y_front_edge))
        y1 = int(math.floor(y_front_edge + glass_h))
        for y in range(y0, y1 + 1):
            if y == y1:
                c = or_[5] if -0.5 < nx < 0.2 else (ch[6] if nx <= 0.2 else ch[4])
            elif abs(nx) > 0.92:
                c = gl[2]
            else:
                if -0.52 <= nx <= -0.36 or (0.16 <= nx <= 0.26):
                    c = gl[6]
                elif nx < 0.3:
                    c = gl[4]
                else:
                    c = gl[2]
            px(img, x, y, c)

    # 4. Top 3/4 Elliptical Glass Ring Surface (smooth crystal rim + deep midnight-navy velvet bed)
    for y in range(3, 21):
        for x in range(2, 30):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy_top) / ry_out
            d_out = dx_o * dx_o + dy_o * dy_o
            dx_i = (x - cx) / rx_in
            dy_i = (y - cy_top) / ry_in
            d_in = dx_i * dx_i + dy_i * dy_i

            if d_out <= 1.0:
                if d_in < 1.0:
                    # Open hollow center clerk well: 3/4 inner glass/white wall + dark well floor!
                    if y <= 11:
                        c = gl[3] if x < 16 else gl[2]  # inner glass ring rear wall visible!
                    elif y <= 13:
                        c = cw[2] if x < 16 else cw[1]  # inner white pedestal wall
                    else:
                        c = ku[1]                       # deep floor inside center hole
                elif d_out >= 0.85:
                    # Smooth continuous crystal-glass outer bezel (no jagged checker noise!)
                    c = gl[6] if dy_o >= -0.1 else gl[5]
                    if -0.75 <= dx_o <= -0.15 and dy_o > 0.35:
                        c = wh[6]  # smooth front-left glass rim catchlight
                elif d_in <= 1.30:
                    # Smooth inner glass bezel around center hole
                    c = gl[5] if dy_i < 0 else ch[6]
                else:
                    # Lush continuous midnight-navy velvet showcase bed
                    c = nv[1] if (x + y) % 4 == 0 else nv[0]
                px(img, x, y, c)

    # 5. Four Distinct Velvet Jewelry Pads & Clear Necklaces / Ring Cushions inside the Glass Ring!
    # (A) Left Burgundy Velvet Bust Pad (x=4..9, y=9..13) with U-shaped Gold & Emerald Necklace
    for py in range(9, 14):
        hspan(img, 5, 8, py, rd[1])
    px(img, 5, 10, or_[5])
    px(img, 8, 10, or_[5])
    px(img, 5, 11, or_[5])
    px(img, 8, 11, or_[4])
    px(img, 6, 12, or_[5])
    px(img, 7, 12, fo[6])   # emerald pendant drop!

    # (B) Right Cream Velvet Bust Pad (x=22..26, y=9..13) with Pearl & Ruby Collier Necklace
    for py in range(9, 14):
        hspan(img, 23, 26, py, rd[1])
    px(img, 23, 10, wh[6])
    px(img, 26, 10, wh[5])
    px(img, 23, 11, wh[6])
    px(img, 26, 11, wh[5])
    px(img, 24, 12, wh[6])
    px(img, 25, 12, rd[4])  # ruby drop!

    # (C) Back Center Velvet Pad (x=12..19, y=5..7) with Gold Chain & Diamond Pendant
    hspan(img, 12, 19, 5, rd[1])
    hspan(img, 12, 19, 6, rd[0])
    px(img, 13, 5, or_[5])
    px(img, 18, 5, or_[5])
    hspan(img, 14, 17, 6, or_[5])
    px(img, 15, 6, wh[6])   # center diamond

    # (D) Front Center Slotted Cream/Velvet Ring Tray (x=11..20, y=15..18) holding 3 Solitaire Rings!
    for ry in range(16, 19):
        hspan(img, 11, 20, ry, cr[3] if ry == 16 else cr[2])
    # 3 distinct solitaire rings sitting in slots: gold+diamond, sapphire+silver, rose+gold
    px(img, 12, 17, or_[5])
    px(img, 12, 16, wh[6])  # diamond solitaire
    px(img, 15, 17, or_[5])
    px(img, 15, 16, gl[6])  # sapphire solitaire
    px(img, 18, 17, or_[5])
    px(img, 18, 16, wh[6])  # diamond band

    # Subtle diagonal glass sheen ticks on top glass
    px(img, 8, 6, gl[6])
    px(img, 9, 5, wh[6])
    px(img, 22, 16, gl[6])

    return img


# ---------------------------------------------------------------------------
# 8. mc-in-r10-dept-knit-table (32x32) — 니트·스카프 평대
# ---------------------------------------------------------------------------
def make_dept_knit_table(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ch = R["cha"]
    so = R["soil"]
    ea = R["earth"]
    dw = R["darkwood"]
    ak = R["aka"]
    cr = R["cream"]
    bl = R["blue"]
    nv = R["navy"]
    mi = R["midori"]
    pk = R["pink"]
    rd = R["red"]
    tl = R["teal"]
    or_ = R["orange"]
    wh = R["white"]
    ku = R["kuro"]

    # Grounded shadow under 4 legs & lower slat shelf
    hspan(img, 3, 29, 29, ku[1])
    hspan(img, 4, 28, 30, ku[0])

    # Back table legs (3/4 depth offset: x=5..6, x=25..26, y=20..26)
    for lx in (5, 25):
        vspan(img, lx, 20, 26, so[1])
        vspan(img, lx + 1, 20, 26, dw[2])

    # Lower slatted oak storage shelf between legs (x=5..26, y=23..26)
    hspan(img, 5, 26, 23, ea[2])
    hspan(img, 5, 26, 24, so[3])
    hspan(img, 5, 26, 25, so[2])
    for wy in (22, 23):
        hspan(img, 7, 12, wy, cr[5] if wy == 22 else cr[3])
        hspan(img, 14, 19, wy, nv[3] if wy == 22 else nv[2])
        hspan(img, 21, 24, wy, ak[4] if wy == 22 else ak[2])

    # Front tapered oak legs (x=3..4 and x=27..28, descending to y=29)
    for y in range(20, 30):
        px(img, 3, y, ch[5] if y < 28 else so[2])
        px(img, 4, y, so[3] if y < 28 else dw[1])
        px(img, 27, y, ch[4] if y < 28 else so[2])
        px(img, 28, y, so[2] if y < 28 else dw[1])

    # Low wooden table 3/4 top slab (x=2..29, y=8..18) + 2px oak apron (y=19..20)
    hspan(img, 3, 28, 8, so[2])
    for y in range(9, 19):
        hspan(img, 2, 29, y, ch[6] if y < 14 else ch[5])
        px(img, 2, y, so[2])
        px(img, 29, y, so[2])
        for gx in (4, 12, 19, 27):
            if (gx + y) % 3 == 0:
                px(img, gx, y, ea[3])
    hspan(img, 2, 29, 18, ch[7])
    px(img, 2, 18, so[3])
    px(img, 29, 18, so[3])
    hspan(img, 2, 29, 19, so[3])
    px(img, 2, 19, dw[2])
    px(img, 29, 19, dw[2])
    hspan(img, 2, 29, 20, dw[2])

    def draw_knit_stack(x0: int, x1: int, y_top: int, layers: list[list[tuple[int, int, int, int]]]) -> None:
        top_ramp = layers[0]
        hspan(img, x0 + 1, x1 - 1, y_top, top_ramp[2])
        for ry in range(1, 4):
            y = y_top + ry
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    c = top_ramp[1]
                else:
                    c = top_ramp[3] if (x + ry) % 2 == 0 else top_ramp[2]
                px(img, x, y, c)
        mid = (x0 + x1) // 2
        hspan(img, mid - 1, mid, y_top + 1, wh[5])
        px(img, x1 - 2, y_top + 2, wh[6])

        cy = y_top + 4
        for ramp in layers:
            hspan(img, x0, x1, cy, ramp[3])
            px(img, x0, cy, ramp[2])
            px(img, x1, cy, ramp[1])
            hspan(img, x0, x1, cy + 1, ramp[1])
            px(img, x0 + 1, cy + 1, ramp[2])
            cy += 2
        hspan(img, x0 + 1, x1, cy, so[2])

    # Back row stacks (with clear oak tabletop breathing room between front & back rows!)
    # 1. Back-Left stack (x=4..11, y=3..10): Coral & Cream cable-knit sweaters
    draw_knit_stack(
        4, 11, 3,
        [
            [ak[2], ak[3], ak[5], ak[6]],
            [cr[2], cr[4], cr[5], cr[6]],
        ],
    )
    # 2. Back-Center stack (x=13..20, y=2..11): Sky-blue, Cobalt, Navy pullovers (tallest centerpiece stack!)
    draw_knit_stack(
        13, 20, 2,
        [
            [bl[2], bl[3], bl[4], bl[5]],
            [nv[1], nv[2], nv[3], nv[4]],
            [tl[1], tl[2], tl[4], tl[5]],
        ],
    )
    # 3. Back-Right stack (x=22..28, y=4..11): Sage-green & Camel cardigans
    draw_knit_stack(
        22, 28, 4,
        [
            [mi[2], mi[4], mi[5], mi[6]],
            [ch[3], ch[5], ch[6], ch[7]],
        ],
    )

    # Front row displays (separated by visible warm oak wood strip at y=11!)
    # 4. Front-Left stack (x=4..11, y=12..17): Rose-pink cashmere sweater
    draw_knit_stack(
        4, 11, 12,
        [
            [pk[2], pk[3], pk[4], pk[5]],
        ],
    )

    # 5. Front-Center Draped Tartan Scarf (x=14..19, y=13..21 — hangs gracefully over front oak apron!)
    for sy in range(13, 18):
        for sx in range(14, 20):
            if sx in (14, 19):
                c = or_[3]
            elif (sx + sy) % 3 == 0:
                c = rd[3]
            else:
                c = or_[5] if sy < 15 else or_[4]
            px(img, sx, sy, c)
    for sy in range(18, 21):
        hspan(img, 15, 18, sy, or_[4] if sy < 20 else or_[3])
        px(img, 16, sy, rd[3])
    px(img, 15, 21, ch[7])
    px(img, 17, 21, ch[7])
    px(img, 18, 21, ch[6])

    # 6. Front-Right Folded Teal & Ivory Scarf Bundle (x=21..27, y=13..17)
    for sy in range(13, 18):
        for sx in range(21, 28):
            if sx in (21, 27):
                c = tl[2]
            elif sy == 15:
                c = wh[5]
            else:
                c = tl[4] if sy < 15 else tl[3]
            px(img, sx, sy, c)
    px(img, 12, 16, wh[6])
    px(img, 12, 17, so[3])

    return img


# ---------------------------------------------------------------------------
# 9. mc-in-r10-dept-rack-cool (32x32) — 원형 행거(파랑)
# ---------------------------------------------------------------------------
def make_dept_rack_cool(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    ti = R["tile"]
    gl = R["glass"]
    ku = R["kuro"]

    # 1. Elliptical floor shadow + Class C 4-star chrome caster base (y=24..30)
    for y in range(27, 31):
        for x in range(6, 26):
            dx = (x - 16.0) / 9.5
            dy = (y - 28.8) / 2.0
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, ku[0] if dy > 0 else ku[1])

    hspan(img, 10, 14, 26, st[3])
    hspan(img, 17, 21, 26, st[2])
    px(img, 9, 27, ku[1])
    px(img, 22, 27, ku[1])

    for y in range(22, 29):
        px(img, 15, y, st[6] if y % 2 == 0 else st[5])
        px(img, 16, y, st[3])

    for step, x in enumerate(range(14, 8, -1)):
        ly = 27 + (step // 3)
        px(img, x, ly, st[6] if step < 3 else st[5])
        px(img, x, ly + 1, st[2])
    for step, x in enumerate(range(17, 23)):
        ly = 27 + (step // 3)
        px(img, x, ly, st[5] if step < 3 else st[4])
        px(img, x, ly + 1, st[2])
    px(img, 8, 29, ku[2])
    px(img, 8, 30, ku[0])
    px(img, 23, 29, ku[2])
    px(img, 23, 30, ku[0])

    # 2. Back-arc garments hanging on the rear half of the circular rail (y=5..12)
    back_garments = [
        (7, 10, 6, [ti[2], ti[3], ti[4]]),
        (10, 14, 5, [nv[1], nv[2], nv[3]]),
        (17, 21, 5, [bl[2], bl[3], bl[4]]),
        (21, 24, 6, [ti[1], ti[2], ti[3]]),
    ]
    for x0, x1, y0, cols in back_garments:
        for y in range(y0, 13):
            for x in range(x0, x1 + 1):
                c = cols[2] if y == y0 else (cols[1] if x < (x0 + x1) // 2 else cols[0])
                px(img, x, y, c)

    # 3. Clean 3/4 Elliptical Chrome Carousel Ring Rail (cx=15.5, cy=8.2, rx=8.6, ry=2.4)
    hspan(img, 11, 20, 8, st[4])
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        rx = int(round(15.5 + 8.6 * math.cos(rad)))
        ry = int(round(8.2 + 2.4 * math.sin(rad)))
        c = wh[6] if 150 <= deg <= 250 else (st[6] if math.sin(rad) >= 0 else st[4])
        px(img, rx, ry, c)

    # 4. Radially arranged Front & Side Hanging Blue/Navy Shirts & Jackets
    garments = [
        (4, 8, 8, 21, [bl[1], bl[3], bl[4], bl[5]], "sleeve_l"),
        (23, 27, 8, 22, [nv[0], nv[1], nv[2], nv[3]], "sleeve_r"),
        (6, 11, 9, 22, [cw[1], cw[3], cw[4], wh[6]], "shirt"),
        (20, 25, 9, 23, [gl[1], gl[2], gl[4], gl[5]], "jacket"),
        (10, 16, 10, 24, [bl[1], bl[2], bl[3], bl[4]], "blazer"),
        (16, 21, 10, 23, [nv[0], nv[1], nv[2], nv[4]], "navy_coat"),
    ]
    for x0, x1, ys, yh, rp, style in garments:
        mid = (x0 + x1) // 2
        px(img, mid, ys - 1, st[6])
        for y in range(ys, yh + 1):
            for x in range(x0, x1 + 1):
                if y == ys and (x == x0 or x == x1):
                    continue
                if x == x0:
                    c = rp[1] if style != "sleeve_r" else rp[0]
                elif x == x1:
                    c = rp[0]
                elif y == ys:
                    c = rp[3]
                elif y == yh:
                    c = rp[0] if x > mid else rp[1]
                else:
                    c = rp[3] if x == x0 + 1 else (rp[2] if x <= mid else rp[1])
                px(img, x, y, c)

        if style == "shirt":
            px(img, mid, ys + 1, bl[4])
            vspan(img, mid, ys + 2, yh - 2, cw[2])
        elif style == "blazer":
            px(img, mid, ys + 1, wh[6])
            px(img, mid, ys + 2, bl[5])
            vspan(img, mid - 1, ys + 1, ys + 4, rp[3])
            px(img, mid + 1, ys + 3, wh[5])
            px(img, mid, ys + 6, nv[0])
            px(img, mid, ys + 8, nv[0])
        elif style == "navy_coat":
            px(img, mid, ys + 1, wh[5])
            px(img, mid, ys + 2, cw[3])
            vspan(img, mid - 1, ys + 2, yh - 1, nv[3])
            px(img, mid, ys + 5, st[5])
            px(img, mid, ys + 8, st[5])
        elif style == "jacket":
            px(img, mid, ys + 1, wh[5])
            hspan(img, x0 + 1, x1 - 1, yh - 2, gl[3])

    # Visible front chrome ring arc & hanger hooks
    hspan(img, 9, 22, 9, st[5])
    for hx in (8, 13, 18, 22):
        px(img, hx, 9, wh[6])

    # 5. Top Rectangular Sale/Category Sign Card on Center Stem (x=13..18, y=1..6)
    vspan(img, 15, 5, 8, st[5])
    vspan(img, 16, 5, 8, st[3])
    for y in range(1, 5):
        hspan(img, 13, 18, y, st[3] if y in (1, 4) else wh[6])
        px(img, 13, y, st[3])
        px(img, 18, y, st[2])
    hspan(img, 14, 17, 2, bl[4])
    hspan(img, 14, 16, 3, nv[2])

    return img


# ---------------------------------------------------------------------------
# 10. mc-in-r10-dept-rack-mono (32x32) — 원형 행거(흑백)
# ---------------------------------------------------------------------------
def make_dept_rack_mono(R: dict[str, list[tuple[int, int, int, int]]]) -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    ki = R["kinari"]
    co = R["concrete"]
    as_ = R["asphalt"]
    ku = R["kuro"]
    ink = R["ink"]

    # 1. Bespoke Gunmetal & Brushed-Chrome X-Cross Boutique Base with Caster Wheels (y=24..30)
    for y in range(27, 31):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.4
            dy = (y - 28.8) / 2.0
            if dx * dx + dy * dy <= 1.0:
                px(img, x, y, ku[0] if dy > 0 else ku[1])

    # Rear shorter gunmetal cross-arms (3/4 depth offset: y=26..27)
    hspan(img, 9, 14, 26, ku[3])
    hspan(img, 17, 22, 26, ku[2])
    px(img, 9, 27, ink[0])
    px(img, 22, 27, ink[0])

    # Central dark-chrome telescoping column (x=15..16, y=22..28)
    for y in range(22, 29):
        px(img, 15, y, st[5] if y < 25 else ku[4])
        px(img, 16, y, ku[2])

    # Front angled brushed-steel & gunmetal cross legs + twin casters (x=7..24, y=27..30)
    for step, x in enumerate(range(14, 7, -1)):
        ly = 27 + (step // 4)
        px(img, x, ly, st[5] if step < 4 else st[4])
        px(img, x, ly + 1, ku[2])
    for step, x in enumerate(range(17, 24)):
        ly = 27 + (step // 4)
        px(img, x, ly, st[4] if step < 4 else ku[4])
        px(img, x, ly + 1, ku[1])
    px(img, 7, 29, ku[3])
    px(img, 7, 30, ink[0])
    px(img, 24, 29, ku[3])
    px(img, 24, 30, ink[0])

    # 2. Clean Back-Arc Monochrome Shoulders behind the circular rail (y=5..11)
    back_mono = [
        (7, 10, 6, [ku[1], ku[2], ku[3]]),       # charcoal shoulder
        (10, 14, 5, [co[2], co[3], co[4]]),      # medium slate-grey knit
        (17, 21, 5, [ink[0], ku[1], ku[2]]),     # jet-charcoal blazer
        (21, 24, 6, [ki[2], ki[3], ki[4]]),      # light grey shirt
    ]
    for x0, x1, y0, cols in back_mono:
        for y in range(y0, 13):
            for x in range(x0, x1 + 1):
                c = cols[2] if y == y0 else (cols[1] if x <= (x0 + x1) // 2 else cols[0])
                px(img, x, y, c)

    # 3. Clean 3/4 Elliptical Chrome Carousel Ring Rail (cx=15.5, cy=8.2, rx=8.6, ry=2.4)
    hspan(img, 11, 20, 8, st[4])
    for deg in range(0, 360, 5):
        rad = math.radians(deg)
        rx = int(round(15.5 + 8.6 * math.cos(rad)))
        ry = int(round(8.2 + 2.4 * math.sin(rad)))
        c = wh[6] if 150 <= deg <= 250 else (st[5] if math.sin(rad) >= 0 else st[3])
        px(img, rx, ry, c)

    # 4. Bespoke Monochrome Capsule Garments (distinct cuts & asymmetric overcoat hem!)
    mono_garments = [
        # Far-left: long charcoal wool overcoat sleeve (hem y=24)
        (4, 8, 8, 24, [ku[0], ku[1], ku[2], ku[3]], "longcoat_l"),
        # Far-right: crisp ivory/cream belted cardigan (hem y=21)
        (23, 27, 8, 21, [cr[1], cr[3], cr[5], cr[6]], "cream_r"),
        # Front-left: pure white silk blouse with dark ribbon tie (hem y=21)
        (6, 11, 9, 21, [cw[2], wh[4], wh[5], wh[6]], "white_blouse"),
        # Front-right: medium heather-grey pinstripe shirt (hem y=23)
        (20, 25, 9, 23, [co[1], co[2], co[4], co[5]], "pinstripe"),
        # Center-left: sleek jet-charcoal tuxedo blazer over white V-shirt (hem y=24)
        (10, 16, 10, 24, [ink[0], ku[1], ku[2], ku[3]], "black_tux"),
        # Center-right: silver-grey minimalist coat with dark buttons (hem y=22)
        (16, 21, 10, 22, [ki[1], ki[3], ki[4], ki[5]], "silver_coat"),
    ]
    for x0, x1, ys, yh, rp, style in mono_garments:
        mid = (x0 + x1) // 2
        px(img, mid, ys - 1, st[6])
        for y in range(ys, yh + 1):
            for x in range(x0, x1 + 1):
                if y == ys and (x == x0 or x == x1):
                    continue
                if x == x0:
                    c = rp[1]
                elif x == x1:
                    c = rp[0]
                elif y == ys:
                    c = rp[3]
                elif y == yh:
                    c = rp[0] if x >= mid else rp[1]
                else:
                    if style == "pinstripe" and x % 2 == 0:
                        c = rp[3]
                    else:
                        c = rp[3] if x == x0 + 1 else (rp[2] if x <= mid else rp[1])
                px(img, x, y, c)

        if style == "white_blouse":
            px(img, mid, ys + 1, ku[1])
            px(img, mid, ys + 2, ku[0])
            px(img, mid - 1, ys + 2, ku[2])
        elif style == "black_tux":
            px(img, mid, ys + 1, wh[6])
            px(img, mid, ys + 2, wh[5])
            px(img, mid, ys + 3, cw[3])
            vspan(img, mid - 1, ys + 1, ys + 5, as_[4])
            vspan(img, mid + 1, ys + 1, ys + 5, ku[2])
            px(img, mid, ys + 6, wh[4])
        elif style == "silver_coat":
            px(img, mid, ys + 1, ku[1])
            px(img, mid, ys + 4, ku[1])
            px(img, mid, ys + 7, ku[1])
            px(img, mid, ys + 10, ku[1])
        elif style == "longcoat_l":
            vspan(img, x0 + 2, ys + 2, yh - 2, ku[3])

    # Crisp front chrome ring arc & hanger hook catchlights
    hspan(img, 9, 22, 9, st[5])
    for hx in (8, 13, 18, 22):
        px(img, hx, 9, wh[6])

    # 5. Bespoke Top Feature: Round Dark-Monochrome Boutique Disc Sign (x=13..18, y=1..5)
    vspan(img, 15, 5, 8, st[5])
    vspan(img, 16, 5, 8, st[3])
    for y in range(1, 5):
        for x in range(13, 19):
            if y in (1, 4) and x in (13, 18):
                continue
            if y in (1, 4) or x in (13, 18):
                c = st[5] if x < 16 else st[3]
            else:
                c = ku[1]
            px(img, x, y, c)
    px(img, 15, 2, wh[6])
    px(img, 16, 3, wh[5])

    return img


def main() -> None:
    R = load_ramps()
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    builders = [
        ("mc-in-r10-station-ic-charger", make_station_ic_charger),
        ("mc-in-r10-station-platform-edge", make_station_platform_edge),
        ("mc-in-r10-train-door-sill", make_train_door_sill),
        ("mc-in-r10-dept-accessory-wall", make_dept_accessory_wall),
        ("mc-in-r10-dept-cosmetic-island", make_dept_cosmetic_island),
        ("mc-in-r10-dept-handbag-vitrine", make_dept_handbag_vitrine),
        ("mc-in-r10-dept-jewelry-island", make_dept_jewelry_island),
        ("mc-in-r10-dept-knit-table", make_dept_knit_table),
        ("mc-in-r10-dept-rack-cool", make_dept_rack_cool),
        ("mc-in-r10-dept-rack-mono", make_dept_rack_mono),
    ]

    for item_id, fn in builders:
        sprite = fn(R)
        out_path = OUT_DIR / f"{item_id}.png"
        sprite.save(out_path)
        print(f"Wrote {out_path.name} ({sprite.width}x{sprite.height})")


if __name__ == "__main__":
    main()
