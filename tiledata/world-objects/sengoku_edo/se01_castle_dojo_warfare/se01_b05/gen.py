#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Sengoku/Edo batch se01_b05.

World: sengoku_edo / Category: se01_castle_dojo_warfare / Batch: se01_b05
Title: 다도실(차시츠)·이로리 화로·무사 저택 실내 (10)
Palette: harness/object-gen-v2/palettes/sengoku-edo.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (distinct top plane + front elevation, top-left light)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "sengoku-edo.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_ramps() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art helper strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int] | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: tuple[int, int, int, int] | None) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. se-w01-tea-iror (3x3 = 48x48, Class A)
# 천장 쇠고리·무쇠 솥 걸린 이로리(바닥 화로)
# Square sunken wooden irori hearth with glowing charcoal ash and hanging cast-iron kettle.
# ---------------------------------------------------------------------------
def make_tea_iror() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    aka = R["aka"]
    red = R["red"]
    brk = R["brick"]
    org = R["orange"]
    yel = R["yellow"]
    kin = R["kinari"]
    stn = R["stone"]
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    cwh = R["coolwhite"]
    kaw = R["kawara"]
    asp = R["asphalt"]

    # Ground contact shadow around sunken hearth curb
    c.rect(4, 44, 43, 46, asp[0])
    c.hline(6, 41, 47, asp[1])

    # --- 1) Square Zelkova Hearth Curb (Robuchi) in 3/4 Perspective (x=3..44, y=20..44) ---
    c.rect(3, 20, 44, 44, dwd[0])
    c.px(3, 20, None)
    c.px(44, 20, None)

    # Rear, Left, Right, and Front 3/4 Top Timber Frame Rails (y=21..41)
    c.rect(4, 21, 43, 41, flw[3])
    # Top-left sunlit outer timber bevels
    c.hline(4, 40, 21, flw[5])
    c.vline(4, 21, 41, flw[5])
    c.vline(5, 22, 40, cha[6])
    c.vline(43, 21, 41, flw[2])
    # Woodgrain streaks on broad curb rails
    c.hline(7, 39, 22, cha[5])
    c.hline(7, 39, 23, flw[2])
    c.vline(7, 24, 38, flw[2])
    c.vline(40, 24, 38, wod[3])
    c.hline(6, 41, 40, cha[5])
    c.hline(4, 43, 41, flw[5])  # crisp sunlit front curb arris

    # Mitered 45-degree corner join seams on the 4 timber rails
    for i in range(4):
        c.px(4 + i, 21 + i, dwd[2])
        c.px(43 - i, 21 + i, dwd[2])
        c.px(4 + i, 41 - i, dwd[2])
        c.px(43 - i, 41 - i, dwd[2])

    # Forged black-iron corner brackets (kanagu) on hearth corners
    for bx0 in (4, 41):
        c.rect(bx0, 21, bx0 + 2, 22, kur[1])
        c.px(bx0 + 1, 21, stl[4])
        c.rect(bx0, 40, bx0 + 2, 43, kur[1])
        c.px(bx0 + 1, 41, stl[4])

    # Front Vertical Curb Elevation Face (y=42..44)
    c.hline(4, 43, 42, dwd[0])
    c.rect(7, 43, 40, 44, dwd[3])
    c.hline(8, 36, 43, wod[3])
    c.hline(4, 43, 44, dwd[0])

    # --- 2) Sunken Pit Wall & Combed Grey-White Hearth Ash Bed (x=8..39, y=24..38) ---
    c.frame(8, 24, 39, 39, dwd[0])
    # Inner vertical sunken stone/copper fire-liner visible at rear & left (3D sunken depth!)
    c.rect(9, 25, 38, 27, stn[1])
    c.hline(9, 38, 25, dwd[1])
    c.hline(10, 37, 26, stn[2])
    c.vline(9, 25, 38, stn[1])
    c.vline(38, 25, 38, stn[0])

    # Combed fine sifted ash floor (x=10..37, y=28..38)
    c.rect(10, 28, 37, 38, kin[3])
    for ay in range(28, 39, 2):
        c.hline(10, 37, ay, kin[2] if ay < 34 else kin[4])
    # Subtle combed concentric rake lines in the ash
    c.frame(11, 29, 36, 37, stn[3])
    c.hline(12, 35, 37, kin[4])

    # --- 3) Glowing Pine Charcoal Fire & Embers in Center of Ash Pit (x=15..32, y=30..37) ---
    # Warm firelight halo on surrounding ash
    c.ellipse(23.5, 34.0, 9.0, 3.8, cha[6])
    c.ellipse(23.5, 34.0, 7.2, 3.0, org[3])
    c.ellipse(23.5, 34.2, 5.5, 2.3, org[4])

    # Crisscrossed dark pine charcoal chunks with bright crimson-gold ember cores
    charcoal_pts = [
        (17, 34, kur[0]), (18, 34, kur[1]), (19, 33, kur[1]), (20, 33, red[3]),
        (21, 32, org[5]), (22, 32, yel[5]), (23, 33, org[5]), (24, 32, yel[5]),
        (25, 33, org[4]), (26, 33, kur[1]), (27, 34, kur[0]), (28, 34, red[3]),
        (19, 35, red[2]), (20, 35, org[4]), (21, 34, yel[5]), (22, 35, kur[0]),
        (23, 35, kur[1]), (24, 34, org[5]), (25, 35, red[3]), (26, 35, kur[1]),
        (21, 36, brk[4]), (22, 36, org[4]), (23, 36, org[5]), (24, 36, red[2]),
    ]
    for cx_p, cy_p, cc in charcoal_pts:
        c.px(cx_p, cy_p, cc)

    # Pair of slender iron fire chopsticks (hibashi) resting across right ash & front rim
    c.line(31, 33, 37, 39, stl[3])
    c.line(33, 33, 39, 39, stl[4])
    c.px(37, 39, stl[5])
    c.px(39, 39, stl[5])

    # --- 4) Hanging Jizaikagi (Ceiling Bamboo Pole, Carved Wooden Tai Fish & Iron Hook, y=0..20) ---
    # Vertical bamboo suspension tube descending from top beam (x=23..24, y=0..9)
    c.vline(22, 0, 9, dwd[0])
    c.vline(23, 0, 9, yel[4])
    c.vline(24, 0, 9, cha[5])
    c.vline(25, 0, 9, dwd[0])
    for ny in (3, 7):
        c.hline(23, 24, ny, cha[3])  # bamboo node rings

    # Diagonal braided hemp adjustment cord from bamboo top to fish snout
    c.line(22, 3, 18, 9, yel[3])

    # Carved Red-Wood Sea-Bream / Carp Counterweight Clasp (Yokogi / Tai, x=16..31, y=8..13)
    c.rect(17, 9, 28, 12, dwd[0])
    c.rect(18, 9, 27, 11, aka[4])
    c.hline(18, 26, 9, aka[6])      # sunlit top back of carved wooden fish
    c.px(16, 10, dwd[0])            # fish snout tip
    c.px(17, 10, aka[5])
    c.px(18, 10, whi[6])            # carved fish eye highlight
    c.px(19, 10, kur[0])            # pupil
    c.px(21, 10, cha[6])            # scale glint
    c.px(23, 10, cha[6])
    c.px(25, 10, aka[5])
    # Bifurcated wooden fish tail fin on right (x=28..31, y=8..12)
    c.px(29, 8, dwd[0])
    c.px(29, 9, aka[5])
    c.px(30, 9, aka[4])
    c.px(28, 10, aka[3])
    c.px(29, 11, aka[4])
    c.px(30, 11, dwd[0])
    c.px(29, 12, dwd[0])

    # Forged iron suspension rod & hook below fish (x=23..24, y=13..18)
    c.vline(23, 13, 17, kur[1])
    c.vline(24, 13, 17, stl[3])
    c.px(23, 18, stl[5])            # J-hook clasp

    # --- 5) Hanging Cast-Iron Chagama / Tetsubin Kettle & Steam (x=15..32, y=16..31) ---
    # Arched forged-iron bail handle (tsuru, x=18..29, y=16..23)
    c.hline(20, 27, 16, kur[0])
    c.hline(20, 27, 17, stl[4])
    c.px(19, 17, kur[0])
    c.px(28, 17, kur[0])
    c.vline(18, 18, 22, kur[0])
    c.vline(19, 18, 22, stl[3])
    c.vline(28, 18, 22, kur[2])
    c.vline(29, 18, 22, kur[0])

    # Cast-iron kettle rounded body with wide hailstone (arare) flange (x=16..31, y=21..31)
    c.ellipse(23.5, 26.2, 7.6, 5.0, kur[0])
    c.ellipse(23.5, 26.0, 6.6, 4.1, kur[2])
    # Wide horizontal cast-iron heat-flange skirt (habaki) around kettle equator (x=15..32, y=27..28)
    c.hline(15, 32, 27, kur[0])
    c.hline(16, 31, 27, kur[4])
    c.hline(16, 26, 27, stl[4])
    c.hline(16, 31, 28, kur[1])
    # Top-left cast-iron arare hobnail bumps & metallic sheen
    for hx, hy, hc in [
        (19, 24, stl[5]), (21, 24, kur[5]), (23, 24, kur[4]), (25, 24, kur[3]),
        (18, 25, kur[5]), (20, 25, stl[4]), (22, 25, kur[4]), (24, 25, kur[3]), (26, 25, kur[2]),
        (19, 26, kur[4]), (21, 26, kur[3]), (23, 26, kur[3]),
    ]:
        c.px(hx, hy, hc)
    # Warm orange firelight reflected on bottom underside of iron kettle!
    c.hline(19, 28, 30, brk[4])
    c.hline(21, 26, 30, org[4])

    # Short curved kettle spout on left (x=14..16, y=23..25)
    c.px(15, 23, kur[0])
    c.px(14, 23, stl[4])
    c.px(15, 24, stl[3])
    c.px(16, 25, kur[1])

    # Warm patinated bronze kettle lid & finial knob (x=19..28, y=20..23)
    c.hline(19, 28, 21, dwd[0])
    c.hline(19, 28, 22, cha[5])
    c.hline(20, 25, 22, cha[6])
    c.hline(20, 27, 23, cha[3])
    c.rect(23, 20, 24, 21, org[5])
    c.px(23, 20, cha[7])

    # Delicate curling wisps of white steam rising from kettle spout (x=11..15, y=14..21)
    for sx, sy, sc in [
        (13, 21, whi[6]), (14, 20, cwh[5]),
        (12, 19, whi[6]), (13, 19, cwh[4]),
        (12, 18, cwh[5]), (13, 17, whi[6]),
        (14, 16, cwh[4]), (13, 15, kaw[6]), (12, 14, kaw[5]),
    ]:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 2. se-w01-tea-set (2x2 = 32x32, Class A)
# 말차 다완·차선·대나무 국자 다도 쟁반
# Dark lacquered tea tray neatly arranged with black raku bowl, bamboo whisk, and caddy.
# ---------------------------------------------------------------------------
def make_tea_set() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    red = R["red"]
    aka = R["aka"]
    mapl = R["maple"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    mid = R["midori"]
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath lacquer tea tray
    c.rect(3, 27, 28, 29, asp[0])
    c.hline(5, 26, 30, asp[1])

    # --- 1) Dark Kuro/Tame-Nuri Lacquered Rectangular Tea Tray (x=2..29, y=8..27) ---
    c.rect(2, 8, 29, 27, dwd[0])
    c.px(2, 8, None)
    c.px(29, 8, None)
    c.px(2, 27, None)
    c.px(29, 27, None)

    # Raised 3/4 outer lacquer rim & inner vermilion sidewall
    c.hline(3, 27, 8, wod[4])       # sunlit top rim bevel
    c.vline(3, 8, 25, wod[4])       # sunlit left rim bevel
    c.vline(28, 9, 25, dwd[2])      # shaded right rim
    c.hline(4, 27, 9, red[1])       # inner recessed lacquer wall
    c.vline(4, 9, 24, mapl[2])

    # Glossy dark-lacquer tray floor (x=5..27, y=10..24)
    c.rect(5, 10, 27, 24, kur[1])
    for gx in range(6, 16):
        c.px(gx, 10 + (gx - 6) // 2, dwd[2])  # subtle lacquer surface sheen
    c.hline(5, 12, 10, kur[2])

    # Raised front tray rim (y=25) & front elevation thickness (y=26..27)
    c.hline(3, 28, 25, wod[4])
    c.hline(4, 22, 25, red[2])
    c.hline(3, 28, 26, dwd[2])
    c.hline(4, 27, 27, dwd[0])

    # --- 2) Crimson & Gold Maki-e Natsume Tea Caddy (Back-Left, x=5..11, y=5..14) ---
    c.rect(6, 5, 10, 14, dwd[0])
    c.rect(5, 6, 11, 13, dwd[0])
    # Rounded jujube-shaped crimson lacquer caddy body
    c.rect(6, 6, 10, 13, red[2])
    c.hline(6, 9, 6, aka[5])        # domed lid top highlight
    c.vline(6, 7, 12, red[3])
    c.px(7, 7, aka[6])              # glossy lacquer specular glint
    # Lid seam & delicate gold maki-e autumn grass dots (y=9..11)
    c.hline(6, 10, 9, mapl[1])
    c.px(8, 8, cha[7])
    c.px(9, 10, cha[6])
    c.px(7, 11, org[5])
    c.px(8, 11, cha[7])

    # --- 3) Golden Bamboo Chasen Tea Whisk (Back-Center, x=14..20, y=4..14) ---
    # Turned bamboo handle base standing upright (x=16..18, y=11..14)
    c.rect(15, 11, 19, 14, dwd[0])
    c.rect(16, 11, 18, 13, yel[3])
    c.vline(16, 11, 13, yel[4])
    c.hline(16, 18, 11, kur[0])     # black silk binding thread (garami)
    # Flared fine bamboo whisk tines dome (x=14..20, y=4..10)
    c.rect(14, 6, 20, 10, cha[3])
    c.hline(15, 19, 4, yel[4])
    c.hline(15, 19, 5, yel[5])
    for tx in (14, 16, 18, 20):
        c.vline(tx, 6, 10, yel[4] if tx < 19 else cha[5])
    c.vline(15, 5, 10, yel[5])
    c.vline(17, 5, 9, cha[2])       # airy hollow interior between fine tines

    # --- 4) Folded Snow-White Chakin Linen Cloth (Back-Right, x=22..26, y=9..13) ---
    c.rect(22, 9, 26, 13, crm[2])
    c.rect(22, 9, 25, 11, whi[6])
    c.hline(22, 25, 12, crm[4])

    # --- 5) Black Raku Chawan Bowl Brimming with Frothy Jade Matcha (Front-Left, x=6..17, y=14..24) ---
    c.ellipse(11.5, 19.2, 5.8, 4.6, kur[0])
    c.ellipse(11.5, 19.0, 4.9, 3.8, kur[2])
    # Sculptural hand-pinched Raku rim & pitted glaze sheen
    c.hline(8, 15, 14, kur[0])
    c.hline(8, 14, 15, stl[4])
    c.px(7, 18, kur[4])
    c.px(8, 20, kur[3])
    c.px(10, 21, kur[3])
    c.hline(9, 14, 23, cha[2])      # warm unglazed Raku clay footring

    # Vibrant frothy whisked green matcha inside 3/4 bowl mouth (x=8..15, y=16..19)
    c.rect(8, 16, 15, 18, grn[3])
    c.hline(9, 14, 19, grn[2])
    c.hline(9, 13, 16, grn[4])
    c.px(10, 17, grn[5])            # creamy micro-foam swirl!
    c.px(11, 17, grn[5])
    c.px(12, 16, mid[6])
    c.px(9, 18, grn[4])

    # --- 6) Bamboo Hishaku Water Ladle & Curved Chashaku Tea Scoop (Front-Right, x=18..27, y=14..23) ---
    # Cylindrical bamboo ladle cup (x=21..25, y=14..18)
    c.rect(21, 14, 25, 18, dwd[0])
    c.rect(22, 15, 24, 17, yel[4])
    c.hline(22, 24, 15, cha[2])     # hollow cup interior
    c.vline(22, 16, 17, yel[5])
    # Diagonal slender bamboo ladle handle extending down-left
    c.line(21, 18, 18, 21, yel[4])
    c.px(18, 22, cha[4])

    # Curved slender golden-bamboo chashaku tea scoop resting along front-right (x=19..26, y=22..23)
    c.hline(20, 26, 22, cha[6])
    c.px(19, 22, yel[5])            # bent scoop tip (tsuyu)
    c.px(20, 23, dwd[0])
    c.px(23, 22, cha[4])            # middle bamboo node (fushi)

    return c


# ---------------------------------------------------------------------------
# 3. se-w01-tea-shelf (3x3 = 48x48, Class A)
# 다기·청자 항아리 놓인 치가이다나 장식장
# Asymmetric staggered cedar display shelves holding glazed ceramic tea jars and scrolls.
# ---------------------------------------------------------------------------
def make_tea_shelf() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    pnk = R["pink"]
    tea = R["teal"]
    mid = R["midori"]
    nav = R["navy"]
    kur = R["kuro"]
    crm = R["cream"]
    whi = R["white"]
    asp = R["asphalt"]

    # Ground contact shadow beneath cedar display cabinet
    c.rect(5, 44, 42, 46, asp[0])
    c.hline(7, 40, 47, asp[1])

    # --- 1) Outer Zelkova/Cedar Cabinet Frame & 3/4 Top Crown Board (x=4..43, y=3..44) ---
    # 3/4 Top Crown Board (x=4..43, y=3..9 -> 5px deep top plane + front lip)
    c.rect(4, 3, 43, 9, dwd[0])
    c.px(4, 3, None)
    c.px(43, 3, None)
    c.rect(5, 4, 42, 7, ced[3])
    c.hline(5, 39, 4, ced[5])       # sunlit rear-left top arris
    c.vline(5, 4, 7, ced[5])
    c.hline(6, 41, 6, ced[2])       # cedar plank grain line
    c.hline(5, 42, 7, flw[5])       # crisp sunlit front crown edge
    c.hline(5, 42, 8, wod[3])       # front molding thickness

    # Main Cabinet Body & Deep Warm Cedar Shadow Alcove (x=5..42, y=9..44)
    c.rect(5, 9, 42, 44, dwd[0])
    # Left & right vertical structural cedar posts
    c.vline(6, 9, 43, flw[4])
    c.vline(7, 9, 43, wod[3])
    c.vline(40, 9, 43, wod[2])
    c.vline(41, 9, 43, dwd[3])

    # Recessed dark-cedar slatted backing inside open chigaidana alcove (x=8..39, y=10..33)
    c.rect(8, 10, 39, 33, dwd[1])
    for sx in range(11, 39, 4):
        c.vline(sx, 10, 33, dwd[2])

    # --- 2) Upper-Left Tenbukuro Mini Sliding Ko-Fusuma Cupboard (x=8..22, y=10..17) ---
    c.rect(8, 10, 22, 17, dwd[0])
    # Left & right miniature washi sliding doors with gold mist & sumi pine motif
    c.rect(9, 10, 14, 15, crm[5])
    c.rect(16, 10, 21, 15, crm[4])
    c.vline(15, 10, 15, dwd[1])     # sliding door overlap stile
    c.hline(10, 13, 13, cha[6])     # gold leaf cloud band
    c.hline(17, 20, 12, cha[6])
    c.px(11, 12, mid[3])            # tiny pine bough
    c.px(12, 12, mid[4])
    c.px(10, 13, kur[0])            # miniature hikite finger pull
    c.px(20, 13, kur[0])
    # Supporting shelf under Tenbukuro (x=8..24, y=16..17)
    c.hline(8, 24, 16, flw[5])
    c.hline(8, 24, 17, wod[3])

    # --- 3) Asymmetric Staggered Chigaidana Shelves & Ebizuka Strut ---
    # Upper-Right Staggered Shelf (Kamidana, x=21..39, y=19..21) with upturned left fudesaki tip
    c.px(20, 18, dwd[0])
    c.px(20, 19, flw[5])            # upturned brush-tip scroll end (fudesaki)
    c.px(21, 18, flw[5])
    c.rect(21, 19, 39, 21, dwd[0])
    c.hline(21, 39, 19, flw[5])     # 3/4 top strip of upper staggered shelf
    c.hline(21, 39, 20, wod[4])     # front shelf edge

    # Vertical Stepped Ebizuka Strut connecting upper-right & lower-left shelves (x=25..26, y=21..26)
    c.vline(25, 21, 26, flw[4])
    c.vline(26, 21, 26, dwd[0])

    # Lower-Left Staggered Shelf (Shimodana, x=8..28, y=26..28) with upturned right fudesaki tip
    c.px(29, 25, dwd[0])
    c.px(29, 26, flw[5])            # upturned right fudesaki tip
    c.px(28, 25, flw[5])
    c.rect(8, 26, 28, 28, dwd[0])
    c.hline(8, 28, 26, flw[5])      # 3/4 top strip of lower staggered shelf
    c.hline(8, 28, 27, wod[4])      # front shelf edge

    # --- 4) Display Treasures on the Staggered Shelves ---
    # A) Glazed Celadon Ceramic Leaf-Tea Jar (Chatsubo) on Upper-Right Shelf (x=29..37, y=10..18)
    c.ellipse(33.0, 15.0, 4.0, 3.6, dwd[0])
    c.ellipse(33.0, 15.0, 3.1, 2.8, tea[3])
    c.px(31, 14, tea[5])            # lustrous celadon glaze highlight
    c.px(32, 14, tea[4])
    c.px(31, 15, tea[4])
    # Gold-and-crimson brocade silk mouth cover & knotted hanging cords
    c.rect(31, 11, 35, 12, red[3])
    c.hline(32, 34, 11, cha[7])
    c.px(30, 13, red[4])            # left silk cord tassel
    c.px(36, 13, red[3])            # right silk cord tassel

    # Tiny white porcelain incense box (kogo) beside tea jar (x=23..26, y=16..18)
    c.rect(23, 16, 26, 18, dwd[0])
    c.hline(24, 25, 16, whi[6])
    c.hline(24, 25, 17, tea[4])

    # B) Stacked Tied Calligraphy Scrolls & Mini Flower Vase on Lower-Left Shelf (x=9..23, y=20..25)
    # Two rolled scrolls on left (x=9..17, y=22..25)
    c.rect(9, 22, 17, 25, dwd[0])
    c.hline(10, 16, 24, crm[4])
    c.hline(10, 16, 23, whi[6])
    c.px(10, 23, nav[3])            # indigo brocade scroll end
    c.px(10, 24, nav[2])
    c.px(13, 23, red[3])            # red silk tying ribbon
    c.hline(11, 15, 22, crm[5])     # upper stacked scroll
    c.px(11, 22, cha[6])

    # Small bronze vase with blooming red camellia sprig (x=19..23, y=19..25)
    c.rect(20, 22, 22, 25, cha[3])
    c.px(20, 23, cha[5])
    c.px(20, 20, red[4])            # camellia blossom
    c.px(21, 20, pnk[5])
    c.px(22, 21, mid[4])            # green leaf
    c.px(19, 21, mid[5])

    # C) Oribe Glazed Tea Bowl on Stand in Bottom-Right Open Alcove (x=30..37, y=28..33)
    c.rect(31, 29, 36, 32, dwd[0])
    c.rect(32, 29, 35, 31, crm[5])
    c.px(34, 29, mid[3])            # green Oribe drip glaze!
    c.px(35, 30, mid[2])
    c.hline(31, 36, 32, cha[4])     # wooden bowl stand

    # --- 5) Lower Full-Width Chibukuro Sliding Base Cabinet & Feet (x=6..41, y=34..44) ---
    # 3/4 middle cabinet deck board (y=34..35)
    c.hline(7, 40, 34, flw[5])
    c.hline(7, 40, 35, dwd[0])

    # Four warm cedar sliding cabinet doors (y=36..41)
    for idx_d, dx0 in enumerate((8, 16, 24, 32)):
        dx1 = dx0 + 6 if idx_d < 3 else 39
        bg = ced[3] if idx_d % 2 == 0 else flw[3]
        hi = ced[4] if idx_d % 2 == 0 else flw[4]
        c.rect(dx0, 36, dx1, 41, bg)
        c.hline(dx0, dx1, 36, hi)
        c.vline(dx1 + 1, 36, 41, dwd[0])
        pull_x = dx0 + 1 if idx_d % 2 == 1 else dx1 - 1
        c.vline(pull_x, 38, 39, kur[0])

    # Bottom frame rail & carved corner feet with under-cabinet shadow arch (y=42..44)
    c.hline(6, 41, 42, dwd[0])
    c.hline(6, 41, 43, wod[2])
    c.rect(11, 43, 36, 44, asp[0])  # cutout clearance beneath cabinet feet
    c.hline(11, 36, 43, dwd[0])

    return c


# ---------------------------------------------------------------------------
# 4. se-w01-tea-desk (3x2 = 48x32, Class A)
# 붓·벼루·화선지 놓인 낮은 분즈쿠에 서안
# Low polished zelkova writing desk with black inkstone, bamboo brush, and poem paper.
# ---------------------------------------------------------------------------
def make_tea_desk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    tea = R["teal"]
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    whi = R["white"]
    cwh = R["coolwhite"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath trestle desk legs
    c.rect(4, 27, 43, 29, asp[0])
    c.hline(7, 40, 30, asp[1])

    # --- 1) Low Polished Zelkova (Keyaki) Bunzukue Writing Desk (x=2..45, y=6..28) ---
    # Upturned scroll wing moldings (fudesaki) at left & right ends of tabletop
    c.rect(2, 6, 4, 9, dwd[0])
    c.px(2, 6, cha[6])
    c.px(3, 7, flw[5])
    c.rect(43, 6, 45, 9, dwd[0])
    c.px(45, 6, cha[5])
    c.px(44, 7, flw[4])

    # Generous 3/4 Polished Zelkova Tabletop Plane (x=4..43, y=7..19 -> 13px deep!)
    c.rect(4, 7, 43, 19, dwd[0])
    c.rect(5, 8, 42, 18, cha[4])
    # Mitered outer frame & sunlit top-left zelkova edge bevels
    c.hline(5, 40, 8, flw[5])
    c.vline(5, 8, 18, flw[5])
    c.vline(42, 8, 18, cha[3])
    # Warm polished keyaki woodgrain streaks
    c.hline(7, 26, 10, cha[5])
    c.hline(16, 40, 13, flw[3])
    c.hline(7, 34, 16, cha[5])
    # Crisp sunlit front tabletop lip (y=18)
    c.hline(5, 42, 18, cha[6])
    c.hline(6, 35, 18, cha[7])

    # --- 2) Front Elevation: Twin Stationery Drawers & Open Trestle Panel Legs (y=20..28) ---
    # Clear open floor space under center knee-well first
    c.rect(10, 24, 37, 27, asp[0])

    # Twin shallow under-desk drawers (x=9..23 and x=24..38, y=20..23)
    c.rect(5, 20, 42, 23, dwd[0])
    c.rect(10, 20, 22, 22, cha[3])
    c.hline(10, 22, 20, wod[3])
    c.rect(25, 20, 37, 22, cha[3])
    c.hline(25, 37, 20, wod[2])
    # Iron ring pulls on both drawers
    for px_p in (16, 31):
        c.px(px_p, 21, kur[0])
        c.px(px_p + 1, 21, stl[4])

    # Left & Right 3/4 Trestle Panel Legs with brass fittings (x=5..9 and x=38..42, y=20..28)
    for side, lx0 in (("L", 5), ("R", 38)):
        c.rect(lx0, 20, lx0 + 4, 28, dwd[0])
        leg_hi = flw[4] if side == "L" else wod[3]
        leg_mid = wod[3] if side == "L" else dwd[3]
        c.rect(lx0 + 1, 20, lx0 + 3, 27, leg_mid)
        c.vline(lx0 + 1, 20, 27, leg_hi)
        c.hline(lx0 + 1, lx0 + 3, 27, cha[5])  # sled foot shoe

    # --- 3) Calligraphy Utensils on 3/4 Zelkova Desktop (y=9..17) ---
    # A) Crisp White Washi Poem Sheet with Brass Paperweight & Fresh Kanji (x=9..25, y=9..16)
    c.rect(10, 10, 25, 17, cha[2])  # subtle paper drop shadow on polished wood
    c.rect(9, 9, 24, 16, crm[6])
    c.hline(9, 23, 9, whi[6])
    c.vline(9, 9, 16, whi[6])
    # Gleaming brass bar paperweight (bunchin) holding top of paper (x=11..22, y=9)
    c.hline(11, 22, 9, cha[6])
    c.hline(12, 19, 9, cha[7])
    c.px(11, 10, dwd[1])
    # Vertical columns of fresh sumi-ink kanji brushstrokes
    for col_x, rows in [(22, (11, 12, 14, 15)), (19, (11, 13, 14)), (16, (11, 12, 13, 15)), (13, (11, 12))]:
        for ry in rows:
            c.px(col_x, ry, ink[0] if (col_x + ry) % 2 == 0 else kur[2])
    # Tiny vermilion artist hankō seal stamp at bottom-left of poem!
    c.px(11, 14, red[3])
    c.px(11, 15, red[2])

    # B) Carved Black-Slate Suzuri Inkstone & Tilted Inkstick (x=27..33, y=9..16)
    c.rect(27, 9, 33, 16, kur[0])
    c.frame(28, 10, 32, 15, kur[3])
    c.vline(28, 10, 15, stl[4])     # lit left slate rim
    # Deep wet sumi-ink well (umi) at top + grinding slope (oka) below
    c.rect(29, 10, 31, 11, ink[0])
    c.px(29, 10, cwh[5])            # wet ink specular glint!
    c.rect(29, 12, 31, 14, kur[1])
    # Tilted black sumi inkstick with gold leaf wrapper resting across lower-right corner
    c.px(32, 13, kur[1])
    c.px(33, 14, cha[7])
    c.px(34, 15, kur[0])

    # C) Celadon Water Dropper, Brush Rest & Bamboo Calligraphy Brush (x=36..40, y=9..16)
    # Tiny celadon ceramic water dropper (suiteki, x=36..38, y=9..11)
    c.rect(36, 9, 38, 11, tea[2])
    c.px(36, 9, tea[5])
    c.px(37, 9, tea[4])
    # Tiny celadon brush rest bar (fudeoki, x=36..40, y=13)
    c.hline(36, 40, 13, tea[4])
    c.px(37, 13, tea[5])
    # Slender bamboo-shaft calligraphy brush (fude, x=38, y=10..16)
    c.vline(38, 10, 14, yel[4])
    c.px(38, 12, cha[4])
    c.px(38, 15, whi[6])            # white goat-hair brush belly
    c.px(38, 16, ink[0])            # sumi-dipped fine brush point!

    return c


# ---------------------------------------------------------------------------
# 5. se-w01-tea-tans (4x3 = 64x48, Class A)
# 철제 경첩 달린 에도 계단식 찬장(가이단단스)
# Iconic stepped wooden Japanese kaidan-dansu staircase chest with dark iron handles.
# ---------------------------------------------------------------------------
def make_tea_tans() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    dwd = R["darkwood"]
    wod = R["wood"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    aka = R["aka"]
    tea = R["teal"]
    kur = R["kuro"]
    stl = R["steel"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadow beneath wide 4-step staircase chest
    c.rect(4, 44, 59, 46, asp[0])
    c.hline(7, 56, 47, asp[1])

    # 4 ascending staircase columns (left -> right), each 14px wide:
    # Step 1: x=4..17,  y_top=30
    # Step 2: x=18..31, y_top=21
    # Step 3: x=32..45, y_top=12
    # Step 4: x=46..59, y_top=3
    steps = [
        (4, 17, 30),
        (18, 31, 21),
        (32, 45, 12),
        (46, 59, 3),
    ]

    # --- 1) Draw 3/4 Horizontal Wooden Stair Treads & Structural Step Shells ---
    for idx_s, (sx0, sx1, yt) in enumerate(steps):
        # Full vertical chest block from yt down to y=44
        c.rect(sx0, yt, sx1, 44, dwd[0])
        if idx_s == 0:
            c.px(sx0, yt, None)
        if idx_s == 3:
            c.px(sx1, yt, None)

        # 6px-deep 3/4 Polished Zelkova Stair Tread (yt+1 .. yt+5)
        c.rect(sx0 + 1, yt + 1, sx1 - 1, yt + 5, flw[3])
        c.hline(sx0 + 1, sx1 - 2, yt + 1, flw[5])   # sunlit rear tread bevel
        c.vline(sx0 + 1, yt + 1, yt + 5, flw[5])    # sunlit left tread arris
        c.hline(sx0 + 2, sx1 - 1, yt + 3, cha[4])   # warm keyaki woodgrain plank seam
        # Cast shadow on right side of tread from the next higher step riser!
        if idx_s < 3:
            c.rect(sx1 - 2, yt + 1, sx1 - 1, yt + 4, wod[2])
        # Crisp sunlit overhanging stair nosing lip at yt+5
        c.hline(sx0 + 1, sx1 - 1, yt + 5, cha[6])
        c.hline(sx0 + 1, sx1 - 4, yt + 5, cha[7])

        # Forged black-iron L-corner brackets on tread corners
        c.rect(sx0 + 1, yt + 5, sx0 + 2, yt + 6, kur[1])
        c.px(sx0 + 1, yt + 5, stl[4])
        c.rect(sx1 - 2, yt + 5, sx1 - 1, yt + 6, kur[1])

        # Front dark-zelkova structural frame interior background (yt+7 .. 42)
        c.rect(sx0 + 1, yt + 7, sx1 - 1, 42, dwd[2])
        if idx_s > 0:
            # Lit left riser vertical post rising above previous step
            c.vline(sx0, yt + 1, yt + 14, dwd[0])
            c.vline(sx0 + 1, yt + 6, yt + 14, wod[4])

    # Continuous heavy base plinth & forged iron corner shoes (x=4..59, y=42..44)
    c.hline(4, 59, 42, dwd[0])
    c.rect(5, 43, 58, 43, dwd[1])
    for bx0 in (4, 17, 31, 45, 56):
        c.rect(bx0, 42, min(59, bx0 + 3), 44, kur[0])
        c.px(bx0 + 1, 43, stl[4])

    # Helper to draw a keyaki wood drawer with forged black-iron bail handle & corner plates
    def draw_drawer(x0: int, y0: int, x1: int, y1: int, double_pull: bool = False, crest_lock: bool = False) -> None:
        c.frame(x0, y0, x1, y1, dwd[0])
        c.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, cha[4])
        c.hline(x0 + 1, x1 - 2, y0 + 1, cha[5])     # top-left lit keyaki bevel
        c.vline(x0 + 1, y0 + 1, y1 - 1, cha[5])
        c.hline(x0 + 1, x1 - 1, y1 - 1, cha[3])
        # Tiny black iron corner tabs
        c.px(x0 + 1, y0 + 1, kur[1])
        c.px(x1 - 1, y0 + 1, kur[1])
        cy_d = (y0 + y1) // 2
        if double_pull:
            for px_h in (x0 + 3, x1 - 4):
                c.hline(px_h, px_h + 1, cy_d, kur[0])
                c.px(px_h, cy_d - 1, stl[4])
        else:
            cx_d = (x0 + x1) // 2
            if crest_lock:
                c.rect(cx_d - 1, cy_d - 1, cx_d + 1, cy_d + 1, kur[0])
                c.px(cx_d, cy_d, cha[7])            # brass keyhole on safe lockplate!
                c.px(cx_d - 1, cy_d - 1, stl[4])
            else:
                c.hline(cx_d - 1, cx_d + 1, cy_d, kur[0])
                c.px(cx_d, cy_d - 1, stl[4])

    # --- 2) Populate Authentic Interlocking Kaidan-Dansu Drawers & Sliding Cupboard ---
    # Step 1 (x=5..16, y=36..41): Wide bottom storage drawer
    draw_drawer(5, 36, 16, 41, double_pull=True)

    # Step 2 (x=19..30, y=27..41): Twin small upper tea drawers + lower deep drawer
    draw_drawer(19, 27, 24, 33)
    draw_drawer(25, 27, 30, 33)
    draw_drawer(19, 34, 30, 41, double_pull=True)

    # Step 3 upper (x=33..44, y=18..24): Medium drawer
    draw_drawer(33, 18, 44, 24, double_pull=True)

    # Step 4 upper & mid (x=47..58, y=9..24): Safe drawer with clan lockplate + twin drawers
    draw_drawer(47, 9, 58, 16, crest_lock=True)
    draw_drawer(47, 17, 52, 24)
    draw_drawer(53, 17, 58, 24)

    # Central 2-Column Sliding Lattice Cupboard (Hikido, spanning Step 3 & Step 4: x=33..58, y=25..33)
    c.rect(33, 25, 58, 33, dwd[0])
    # Left sliding lattice door (x=34..45) & Right sliding lattice door (x=46..57)
    for dx0, dx1, inner_acc in [(34, 45, crm[5]), (46, 57, tea[4])]:
        c.rect(dx0, 26, dx1, 32, dwd[1])
        c.frame(dx0, 26, dx1, 32, wod[3])
        # Vertical wooden koshi lattice bars with subtle porcelain dish glints inside
        for lx in range(dx0 + 2, dx1 - 1, 2):
            c.vline(lx, 27, 31, cha[4])
        c.px(dx0 + 5, 30, inner_acc)
        c.px(dx0 + 7, 30, inner_acc)
    # Recessed black-iron hikite finger pulls on sliding doors
    c.vline(43, 28, 30, kur[0])
    c.vline(48, 28, 30, kur[0])

    # Wide Bottom Drawers under Step 3 & Step 4 (y=34..41)
    draw_drawer(33, 34, 44, 41, double_pull=True)
    draw_drawer(47, 34, 58, 41, double_pull=True)

    # --- 3) Small Crimson-and-Gold Lacquer Ledger Box Perched on Top Step Landing (x=49..56, y=1..6) ---
    c.rect(49, 2, 56, 6, dwd[0])
    c.rect(50, 2, 55, 4, red[3])
    c.hline(50, 54, 2, aka[5])      # sunlit crimson lid bevel
    c.hline(50, 55, 5, red[2])
    c.px(52, 3, cha[7])             # gold crest & silk tying cord
    c.px(53, 3, org[5])

    return c


# ---------------------------------------------------------------------------
# 6. se-w01-tea-koto (4x2 = 64x32, Class A)
# 13현 전통 일본 고토(거문고) 연주대
# Graceful long paulownia-wood koto zither with white ivory bridges resting on low stands.
# ---------------------------------------------------------------------------
def make_tea_koto() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    aka = R["aka"]
    nav = R["navy"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadows beneath elevated right cat-foot stand, arched body & left tail cushion
    c.rect(5, 25, 13, 27, asp[0])
    c.rect(14, 24, 48, 26, asp[1])
    c.rect(48, 24, 59, 27, asp[0])
    c.hline(19, 26, 29, asp[0])     # shadow under tsume pick box

    # --- 1) Right Head Lacquered Cat-Foot Stand (Kotodai / Nekoashi, x=49..59, y=14..26) ---
    c.rect(50, 15, 58, 26, dwd[0])
    # Left & right curved lacquered legs with open arch beneath
    c.rect(51, 16, 52, 25, dwd[2])
    c.vline(51, 16, 25, wod[4])
    c.rect(56, 16, 57, 25, dwd[2])
    c.rect(53, 22, 55, 26, asp[0])  # open arch between cat-feet!
    c.hline(51, 57, 21, cha[6])     # gold maki-e cross stretcher
    c.px(51, 25, cha[6])
    c.px(57, 25, cha[5])

    # --- 2) Left Tail Brocade Support Cushion (O-makura, x=5..12, y=21..26) ---
    c.rect(5, 21, 12, 26, nav[0])
    c.rect(6, 22, 11, 25, nav[2])
    c.hline(6, 10, 22, nav[4])
    c.px(8, 23, cha[6])
    c.px(10, 24, cha[6])

    # --- 3) Graceful Long Arched Paulownia-Wood (Kiri) Koto Soundboard & Side (x=3..60) ---
    # Longitudinal arch profile: right head elevated on kotodai (y0=8..9), center arch (y0=9), left tail lower (y0=11..12)
    def y_top_at(x: int) -> int:
        if x >= 46:
            return 8
        if x >= 24:
            return 9
        if x >= 13:
            return 10
        return 11

    # Soundboard 3/4 depth = 10px (yt..yt+9), Front vertical curved paulownia side (iso) = 4px (yt+10..yt+13)
    for x in range(3, 61):
        yt = y_top_at(x)
        yb_top = yt + 9
        yb_side = yt + 13

        # Outer darkwood outline top & bottom
        c.px(x, yt, dwd[0])
        c.px(x, yb_top, dwd[0])
        c.px(x, yb_side, dwd[0])

        if x in (3, 60):
            c.vline(x, yt + 1, yb_side - 1, dwd[0])
            continue

        # A) Left Tail Crimson-and-Gold Silk Brocade Wrap (Kashiwaba & Ojime cords, x=4..10)
        if x <= 10:
            c.vline(x, yt + 1, yb_top - 1, red[2] if x % 2 == 0 else red[3])
            c.px(x, yt + 1, aka[5])
            if x in (6, 8):
                c.vline(x, yt + 2, yb_top - 2, cha[6])  # braided gold & crimson tail cords!
            c.vline(x, yb_top + 1, yb_side - 1, red[1])
            c.px(x, yb_top + 1, cha[5])

        # B) Ivory Tail Nut (Unokubi) at x=11 and Ivory Head Saddle (Ryuko) at x=53
        elif x in (11, 53):
            c.vline(x, yt + 1, yb_top - 1, whi[6])
            c.px(x, yb_top - 1, crm[4])
            c.vline(x, yb_top + 1, yb_side - 1, wod[3])

        # C) Ornate Right Head Tortoiseshell & Gold Maki-e Panel (Ryuto, x=54..59)
        elif x >= 54:
            c.vline(x, yt + 1, yb_top - 1, dwd[2])
            c.px(x, yt + 1, cha[6])
            if x in (55, 57):
                c.px(x, yt + 4, org[5])
                c.px(x, yt + 6, red[3])
            elif x == 56:
                c.px(x, yt + 3, cha[7])
                c.px(x, yt + 5, cha[6])
            c.vline(x, yb_top + 1, yb_side - 1, dwd[1])
            c.px(x, yb_top + 1, cha[6])

        # D) Main Scorched-Paulownia (Yakimoku Kiri) Soundboard & 13 Taut Silk Strings (x=12..52)
        else:
            # Base scorched paulownia woodgrain (alternating warm cedar/floorwood rings)
            grain_wave = ((x // 4) + (x % 3)) % 3
            wood_base = flw[3] if grain_wave == 0 else (ced[3] if grain_wave == 1 else wod[4])
            c.vline(x, yt + 1, yb_top - 1, wood_base)
            c.px(x, yt + 1, ced[5])     # sunlit rear paulownia edge

            # Taut golden-silk strings across the 3/4 soundboard (rows +2, +4, +6, +8 represent the 13-string choir!)
            for s_off in (2, 4, 6, 8):
                s_col = yel[5] if (x + s_off) % 3 != 0 else yel[4]
                c.px(x, yt + s_off, s_col)

            # Front curved vertical paulownia side wall (Iso) with inlaid molding
            c.px(x, yb_top + 1, cha[5])
            c.px(x, yb_top + 2, wod[3])
            c.px(x, yb_top + 3, dwd[2])

    # --- 4) Iconic Diagonal "Flying Geese" (Ganji) Flock of White Ivory Ji Bridges (x=16..48) ---
    # 10 crisp inverted-Y white ivory bridges stepping diagonally across the strings!
    ji_bridges = [
        (17, 7), (20, 6), (23, 5), (26, 4), (29, 3), (32, 2),
        (36, 6), (39, 5), (42, 4), (45, 2),
    ]
    for jx, j_off in ji_bridges:
        jy = y_top_at(jx) + j_off
        c.px(jx, jy - 1, whi[6])        # gleaming white ivory bridge apex
        c.px(jx, jy, crm[5])            # ivory bridge body
        c.px(jx + 1, jy, dwd[1])        # crisp 1px top-left cast shadow onto soundboard

    # --- 5) Small Open Crimson-Lined Tsume (Ivory Finger-Picks) Box in Front (x=18..25, y=25..29) ---
    c.rect(18, 25, 25, 29, dwd[0])
    c.rect(19, 26, 24, 27, red[2])      # crimson velvet interior
    c.hline(19, 24, 28, wod[3])         # front box lip
    for tx in (20, 22, 23):
        c.px(tx, 26, whi[6])            # 3 miniature white ivory koto picks!

    return c


# ---------------------------------------------------------------------------
# 7. se-w01-tea-go (2x2 = 32x32, Class A)
# 바둑돌 통 놓인 두꺼운 비자나무 바둑판(고반)
# Thick golden kaya-wood Go board on carved feet flanked by two wooden stone bowls.
# ---------------------------------------------------------------------------
def make_tea_go() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dwd = R["darkwood"]
    wod = R["wood"]
    brk = R["brick"]
    cha = R["cha"]
    org = R["orange"]
    yel = R["yellow"]
    kur = R["kuro"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadows beneath carved Go board feet & flanking bowls
    c.rect(7, 26, 24, 29, asp[0])
    c.rect(1, 20, 6, 22, asp[0])
    c.rect(25, 23, 30, 26, asp[0])

    # --- 1) Four Carved Kuchinashi (Gardenia-Fruit Bulbous) Feet (y=24..28) ---
    for fx0 in (7, 21):
        c.rect(fx0, 24, fx0 + 3, 28, dwd[0])
        c.rect(fx0 + 1, 25, fx0 + 2, 27, cha[5])
        c.px(fx0 + 1, 25, cha[6])
        c.px(fx0 + 2, 27, wod[3])

    # --- 2) Thick Solid-Block Golden Kaya-Wood Goban (x=6..25, y=5..24) ---
    c.rect(6, 5, 25, 24, dwd[0])

    # 3/4 Golden Kaya-Wood Playing Surface (x=7..24, y=6..17 -> 12px deep!)
    c.rect(7, 6, 24, 17, yel[4])
    c.hline(7, 22, 6, yel[5])       # sunlit top-left kaya edge
    c.vline(7, 6, 17, yel[5])
    c.vline(24, 6, 17, cha[5])

    # Fine ruled lacquer Go grid on 3/4 top face (x=9..22, y=7..16)
    for gx in (9, 12, 15, 18, 21):
        c.vline(gx, 7, 16, cha[4])
    for gy in (8, 10, 12, 14, 16):
        c.hline(8, 23, gy, cha[4])

    # Active Mid-Game Formation of Clamshell White & Slate Black Go Stones!
    black_stones = [
        (9, 8), (12, 8), (12, 10), (15, 10),
        (18, 12), (21, 12), (21, 14), (15, 14), (10, 14),
    ]
    white_stones = [
        (10, 10), (13, 12), (16, 12), (19, 10),
        (20, 10), (18, 14), (19, 15), (12, 15),
    ]
    for bx, by in black_stones:
        c.px(bx, by, kur[0])
    for wx, wy in white_stones:
        c.px(wx, wy, whi[6])

    # Crisp sunlit front top arris of the thick kaya timber block (y=18)
    c.hline(7, 24, 18, cha[7])
    c.hline(7, 19, 18, yel[5])

    # Thick 5px Vertical Solid-Timber Kaya End-Grain Front Face (y=19..23)
    c.rect(7, 19, 24, 23, cha[5])
    c.rect(18, 19, 24, 23, cha[4])
    # End-grain heartwood growth arcs on front block face
    c.hline(11, 20, 21, cha[6])
    c.hline(13, 18, 22, org[3])
    c.vline(7, 19, 23, cha[6])

    # --- 3) Two Turned Chestnut-Wood Go Stone Bowls (Goke) Flanking the Board ---
    # Back-Left Open Bowl Brimming with White Clamshell Stones (x=1..5, y=14..21)
    c.rect(1, 15, 5, 20, dwd[0])
    c.hline(2, 4, 14, dwd[0])
    c.hline(2, 4, 21, dwd[0])
    c.rect(2, 17, 4, 20, brk[3])
    c.vline(2, 17, 20, cha[5])      # turned wood gloss
    # Open mouth showing white Go stones
    c.px(2, 15, whi[6])
    c.px(3, 15, crm[5])
    c.px(4, 15, whi[6])
    c.hline(2, 4, 16, brk[4])

    # Front-Right Turned Bowl Brimming with Black Slate Stones (x=26..30, y=17..24)
    c.rect(26, 18, 30, 23, dwd[0])
    c.hline(27, 29, 17, dwd[0])
    c.hline(27, 29, 24, dwd[0])
    c.rect(27, 20, 29, 23, brk[2])
    c.vline(27, 20, 23, brk[4])
    # Open mouth showing slate-black Go stones
    c.px(27, 18, kur[2])
    c.px(28, 18, kur[0])
    c.px(29, 18, kur[3])
    c.hline(27, 29, 19, cha[5])

    return c


# ---------------------------------------------------------------------------
# 8. se-w01-tea-futn (3x2 = 48x32, Class A)
# 다다미 위 곱게 개어둔 비단 이불(후톤)
# Plump folded indigo-and-cream patterned cotton futon bedding with cylindrical pillow.
# ---------------------------------------------------------------------------
def make_tea_futn() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dwd = R["darkwood"]
    nav = R["navy"]
    blu = R["blue"]
    red = R["red"]
    cha = R["cha"]
    whi = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    asp = R["asphalt"]

    # Ground contact shadow beneath folded futon mattress
    c.rect(4, 27, 43, 29, asp[0])
    c.hline(7, 40, 30, asp[1])

    # --- 1) Plump Tri-Folded Cream Cotton Bottom Mattress (Shikibuton, x=4..43, y=15..27) ---
    c.rect(4, 16, 43, 27, crm[0])
    c.px(4, 16, None)
    c.px(43, 16, None)
    c.px(4, 27, None)
    c.px(43, 27, None)

    # Upper visible rim & front two plump folded cotton layers (y=17..26)
    c.rect(5, 17, 42, 22, crm[5])
    c.hline(5, 41, 21, whi[6])      # plump upper cotton roll highlight
    # Deep folded mattress crease at y=23 (leaving left U-bend fold continuous at x=5..7!)
    c.hline(8, 42, 23, crm[1])
    c.vline(6, 21, 25, whi[6])      # continuous U-fold loop on left end!
    c.px(7, 23, crm[3])
    # Lower cotton mattress roll (y=24..26)
    c.rect(6, 24, 42, 26, crm[4])
    c.hline(6, 38, 24, crm[6])
    c.hline(5, 42, 26, kin[2])

    # --- 2) Plump Folded Indigo-and-Cream Silk Quilt (Kakebuton, x=6..41, y=7..21) ---
    c.rect(6, 7, 41, 21, nav[0])
    c.px(6, 7, None)
    c.px(41, 7, None)
    c.px(6, 21, None)
    c.px(41, 21, None)

    # 3/4 Top Indigo Brocade Quilt Surface (x=7..40, y=8..16)
    c.rect(7, 8, 40, 16, nav[2])
    c.hline(8, 37, 8, nav[4])       # sunlit top-left indigo silk shoulder
    c.vline(7, 9, 16, nav[4])
    c.vline(40, 9, 16, nav[1])
    # Traditional Japanese kasuri/shippo gold-and-sky weave dots along indigo border
    for bx in range(9, 39, 4):
        c.px(bx, 9, blu[4])
        c.px(bx + 1, 16, cha[6])

    # Inner Cream-White Patterned Silk Center Panel (Kagami, x=13..35, y=10..15)
    c.rect(13, 10, 35, 15, crm[6])
    c.hline(13, 33, 10, whi[6])
    c.hline(13, 35, 15, crm[4])
    # Delicate floral/asanoha quilting pattern & crimson silk corner tufts
    for qx in range(16, 34, 4):
        c.px(qx, 12, blu[4])
        c.px(qx + 2, 13, blu[4])
    for tx, ty in [(15, 11), (24, 12), (33, 11), (19, 14), (29, 14)]:
        c.px(tx, ty, red[3])

    # Plump Rounded Front Folded Indigo Quilt Roll (y=17..20)
    c.hline(7, 40, 17, nav[4])      # sunlit upper lip of quilt fold
    c.hline(7, 40, 18, nav[3])
    c.hline(9, 40, 19, nav[1])      # tucked fold seam
    c.hline(7, 40, 20, nav[2])

    # --- 3) Cylindrical Tied Indigo-and-White Buckwheat Pillow (Kukuri-Makura, x=9..18, y=4..11) ---
    # Soft cast shadow of pillow onto the folded quilt
    c.rect(10, 10, 19, 12, nav[0])
    # Plump cylindrical bolster body
    c.rect(9, 4, 18, 10, nav[0])
    c.px(9, 4, None)
    c.px(18, 4, None)
    c.rect(10, 5, 17, 9, nav[3])
    c.hline(10, 16, 5, blu[4])      # top cylindrical highlight
    c.hline(10, 17, 9, nav[1])
    # Crisp white cotton center belly band & crimson drawstring tie at left end
    c.rect(13, 5, 14, 9, crm[5])
    c.hline(13, 14, 5, whi[6])
    c.px(10, 7, whi[6])             # gathered drawstring rosette end
    c.px(11, 7, red[3])
    c.px(17, 6, blu[5])

    return c


# ---------------------------------------------------------------------------
# 9. se-w01-tea-kim (3x3 = 48x48, Class A)
# 화려한 기모노·하오리 걸린 이코(옷걸이)
# Lacquered wooden kimono display rack draped with an embroidered crimson silk robe.
# ---------------------------------------------------------------------------
def make_tea_kim() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dwd = R["darkwood"]
    kur = R["kuro"]
    red = R["red"]
    aka = R["aka"]
    mapl = R["maple"]
    pnk = R["pink"]
    cha = R["cha"]
    org = R["orange"]
    nav = R["navy"]
    mid = R["midori"]
    whi = R["white"]
    crm = R["cream"]
    asp = R["asphalt"]

    # Ground contact shadows beneath 3/4 perpendicular sled feet & kimono hem
    c.rect(4, 43, 14, 46, asp[0])
    c.rect(33, 43, 43, 46, asp[0])
    c.rect(15, 43, 32, 45, asp[1])

    # --- 1) Black-and-Gold Lacquered Iko (衣桁) Display Rack Frame (x=2..45, y=3..45) ---
    # Wide Horizontal Lacquer Top Rail with Upturned Golden Kanagu Scroll Ends (x=2..45, y=4..6)
    c.rect(3, 4, 44, 6, kur[0])
    c.hline(5, 42, 4, kur[4])       # glossy black-lacquer top highlight
    c.hline(5, 42, 5, kur[2])
    # Left & Right upturned golden scroll end-caps (x=2..5, x=42..45)
    c.rect(2, 3, 4, 6, dwd[0])
    c.px(2, 3, cha[7])
    c.px(3, 4, org[5])
    c.px(4, 5, cha[6])
    c.rect(43, 3, 45, 6, dwd[0])
    c.px(45, 3, cha[6])
    c.px(44, 4, org[4])
    c.px(43, 5, cha[5])

    # Upright black-lacquer stand posts & lower cross-bar (visible below hanging sleeves, y=26..43)
    for px0 in (8, 38):
        c.rect(px0, 26, px0 + 2, 43, kur[0])
        c.vline(px0 + 1, 26, 42, kur[3])
    c.rect(10, 39, 38, 40, kur[0])
    c.hline(10, 38, 39, kur[2])

    # 3/4 Perpendicular Trestle Sled Feet at Base (x=5..13 and x=34..42, y=41..45)
    for fx0 in (5, 34):
        c.rect(fx0, 41, fx0 + 8, 44, kur[0])
        c.hline(fx0 + 1, fx0 + 7, 42, kur[3])
        c.px(fx0 + 1, 42, cha[7])   # gold brass shoe finial front
        c.px(fx0 + 7, 42, cha[6])   # gold brass shoe finial rear

    # --- 2) Draped Aristocratic Embroidered Crimson Silk Kimono (x=5..42, y=5..42) ---
    # Left & Right Long Hanging Kosode/Furisode Sleeves (x=5..15 and x=32..42, y=5..26)
    for side, sx0, sx1 in [("L", 5, 15), ("R", 32, 42)]:
        c.rect(sx0, 5, sx1, 26, dwd[0])
        # Rounded bottom outer & inner sleeve corners (tamoto)
        c.px(sx0, 26, None)
        c.px(sx1, 26, None)
        base_r = red[3] if side == "L" else red[2]
        hi_r = red[4] if side == "L" else red[3]
        c.rect(sx0 + 1, 5, sx1 - 1, 25, base_r)
        c.hline(sx0 + 1, sx1 - 1, 5, red[5] if side == "L" else red[4])  # 3/4 top shoulder drape!
        c.vline(sx0 + 1, 6, 24, hi_r)
        # Vertical silk drape fold shadows
        c.vline(sx0 + 5, 7, 24, red[2] if side == "L" else red[1])
        c.vline(sx1 - 2, 7, 24, mapl[2])
        # Wrist opening revealing snow-white & blush silk inner lining (furi/kuchi)
        wrist_x = sx0 + 1 if side == "L" else sx1 - 1
        c.vline(wrist_x, 7, 13, whi[6])
        c.vline(wrist_x, 14, 15, pnk[4])

        # Golden sakura & pine embroidery on lower sleeve corners (y=19..24)
        c.px(sx0 + 3, 21, cha[7])
        c.px(sx0 + 4, 22, org[5])
        c.px(sx0 + 6, 20, pnk[5])
        c.px(sx0 + 7, 21, whi[6])
        c.px(sx0 + 5, 23, mid[5])

    # Central Flowing Crimson Silk Kimono Body (x=15..32, y=5..42)
    c.rect(15, 5, 32, 42, dwd[0])
    c.rect(16, 6, 31, 40, red[2])
    # Sunlit left breast & vertical silk folds
    c.rect(16, 6, 22, 40, red[3])
    c.hline(16, 19, 5, red[5])      # left shoulder top plane
    c.hline(28, 31, 5, red[4])      # right shoulder top plane
    c.vline(19, 13, 40, red[2])
    c.vline(24, 15, 40, mapl[2])    # central overlap seam (okumi)
    c.vline(28, 13, 40, red[1])

    # Crossed V-Neck Collar (Snow-White Juban Under-Collar + Gold-Trimmed Crimson Eri, x=19..28, y=5..14)
    # Recessed black-lacquer top rail glimpsed inside V-neck notch
    c.rect(21, 5, 26, 7, kur[1])
    c.hline(21, 26, 5, kur[4])
    # Left-over-right traditional kimono V-collar (right side tucked under left!)
    c.line(20, 6, 24, 12, whi[6])
    c.line(27, 6, 24, 10, crm[5])
    c.line(19, 6, 25, 14, cha[7])   # gold brocade outer collar edge
    c.line(28, 6, 25, 11, cha[6])

    # --- 3) Sumptuous Indigo-and-Gold Brocade Obi Sash Band at Waist (x=16..31, y=18..23) ---
    c.rect(16, 18, 31, 23, nav[0])
    c.rect(16, 19, 31, 22, nav[2])
    c.hline(16, 28, 19, nav[4])
    # Gold kikko tortoise-shell brocade weave & central braided gold obijime cord
    for ox in range(17, 31, 3):
        c.px(ox, 20, cha[7])
        c.px(ox + 1, 21, org[5])
    c.hline(16, 31, 21, red[4])     # crimson-and-gold obijime cord!
    c.px(23, 21, whi[6])            # jade/pearl obidome clasp in center
    c.px(24, 21, cha[7])

    # --- 4) Exquisite Susomoyo Hem Embroidery: Soaring White Crane, Golden Stream & Sakura (y=26..40) ---
    hem_embroidery = [
        # Sweeping golden water stream lines across lower skirt
        (17, 36, cha[6]), (18, 35, cha[7]), (19, 35, org[5]), (20, 36, cha[6]),
        (21, 37, cha[7]), (22, 37, org[4]), (25, 36, cha[6]), (26, 35, cha[7]),
        (27, 35, org[5]), (28, 36, cha[6]), (29, 37, cha[5]), (30, 37, org[4]),
        (18, 39, cha[7]), (19, 38, cha[6]), (23, 39, cha[7]), (24, 39, org[5]),
        (27, 38, cha[6]), (28, 39, cha[5]),
        # Soaring Snow-White Crane on left-center skirt (x=19..24, y=29..33)
        (20, 29, whi[6]), (21, 30, whi[6]), (22, 30, whi[6]), (23, 29, crm[5]),
        (19, 31, whi[6]), (21, 31, crm[5]), (22, 31, red[4]),  # red-crowned crane head!
        (20, 32, crm[5]), (21, 32, whi[6]),
        # Emerald pine boughs & blush sakura blossoms
        (17, 28, pnk[5]), (18, 28, whi[6]), (17, 29, pnk[4]),
        (27, 28, mid[5]), (28, 27, mid[6]), (29, 28, mid[4]),
        (28, 31, pnk[5]), (29, 31, whi[6]), (27, 32, cha[7]),
    ]
    for ex, ey, ec in hem_embroidery:
        c.px(ex, ey, ec)

    # Padded vermilion-and-gold bottom kimono hem roll (Fuki, y=41)
    c.hline(16, 31, 41, aka[5])
    c.hline(17, 26, 41, cha[6])

    return c


# ---------------------------------------------------------------------------
# 10. se-w01-tea-mat (3x2 = 48x32, Class C, decal=True)
# 대나무 발·방석 2개 깔린 툇마루 자리(바닥)
# Walkable woven rush floor mat laid with two neat indigo square zabuton cushions.
# ---------------------------------------------------------------------------
def make_tea_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    cha = R["cha"]
    yel = R["yellow"]
    strw = R["straw"]
    mid = R["midori"]
    nav = R["navy"]
    blu = R["blue"]
    whi = R["white"]
    crm = R["cream"]

    # --- 1) Walkable Woven Igusa Rush / Split-Bamboo Floor Mat (Goza, x=2..45, y=3..28) ---
    # Thin 1px flat mat border (no tall vertical wall -> true walkable Class C floor decal!)
    c.rect(2, 3, 45, 28, wod[2])
    c.px(2, 3, None)
    c.px(45, 3, None)
    c.px(2, 28, None)
    c.px(45, 28, None)
    c.hline(3, 44, 29, wod[1])      # subtle 1px flat mat contact edge on veranda floorboards

    # Left & Right Patterned Indigo Brocade Trim Borders (Heri, x=3..5 and x=42..44, y=4..27)
    for bx0 in (3, 42):
        c.rect(bx0, 4, bx0 + 2, 27, nav[1])
        c.vline(bx0 + 1, 4, 27, nav[2])
        for by in range(5, 27, 3):
            c.px(bx0 + 1, by, cha[5] if by % 2 == 0 else nav[4])

    # Woven Pale Sage-Straw Igusa Rush Field (x=6..41, y=4..27)
    for y in range(4, 28):
        row_col = mid[6] if y % 2 == 0 else yel[4]
        alt_col = mid[5] if y % 2 == 0 else strw[4]
        for x in range(6, 42):
            col = row_col if ((x // 3) + y) % 2 == 0 else alt_col
            c.px(x, y, col)

    # Top-left soft sunlit mat edge & rhythmic vertical warp binding threads every 6px
    c.hline(6, 41, 4, yel[5])
    for wx in (11, 17, 23, 29, 35):
        for wy in range(4, 28, 2):
            c.px(wx, wy, mid[4])
            c.px(wx, wy + 1, yel[3])

    # --- 2) Two Neat Square Indigo Cotton Zabuton Floor Cushions (Side-by-Side, y=8..22) ---
    for zx0 in (9, 26):
        zx1 = zx0 + 12  # 13px wide x 14px tall (x=9..21 and x=26..38, y=8..21)
        zy0, zy1 = 8, 21

        # Soft 1px ambient occlusion shadow onto rush mat on right & bottom
        c.hline(zx0 + 1, zx1 + 1, zy1 + 1, mid[3])
        c.vline(zx1 + 1, zy0 + 1, zy1 + 1, mid[3])

        # Cushion body with soft rounded corners
        c.rect(zx0, zy0, zx1, zy1, nav[1])
        c.px(zx0, zy0, mid[4])
        c.px(zx1, zy0, mid[4])

        # Plump 3/4 indigo cotton top surface (zy0+1 .. zy1-2)
        c.rect(zx0 + 1, zy0 + 1, zx1 - 1, zy1 - 2, nav[3])
        c.hline(zx0 + 1, zx1 - 2, zy0 + 1, nav[4])  # sunlit top-left cotton puff
        c.vline(zx0 + 1, zy0 + 1, zy1 - 2, nav[4])
        # Subtle woven indigo kasuri texture dots
        for tx in range(zx0 + 3, zx1 - 1, 3):
            c.px(tx, zy0 + 3, blu[3])
            c.px(tx - 1, zy1 - 3, nav[2])

        # Subtle 2px front quilted cushion thickness seam (zy1-1 .. zy1)
        c.hline(zx0 + 1, zx1 - 1, zy1 - 1, nav[2])
        c.hline(zx0 + 2, zx1 - 3, zy1 - 1, blu[3])

        # Traditional white silk center tuft stitch (toji-ito) & tiny corner silk tassels!
        cx_z = (zx0 + zx1) // 2
        cy_z = (zy0 + zy1 - 1) // 2
        c.px(cx_z, cy_z, whi[6])
        c.px(cx_z + 1, cy_z, crm[4])
        c.px(zx0 + 1, zy0 + 1, crm[5])
        c.px(zx1 - 1, zy0 + 1, crm[4])
        c.px(zx0 + 1, zy1 - 1, crm[5])
        c.px(zx1 - 1, zy1 - 1, crm[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("se-w01-tea-iror", 3, 3, "Class A", make_tea_iror),
    ("se-w01-tea-set", 2, 2, "Class A", make_tea_set),
    ("se-w01-tea-shelf", 3, 3, "Class A", make_tea_shelf),
    ("se-w01-tea-desk", 3, 2, "Class A", make_tea_desk),
    ("se-w01-tea-tans", 4, 3, "Class A", make_tea_tans),
    ("se-w01-tea-koto", 4, 2, "Class A", make_tea_koto),
    ("se-w01-tea-go", 2, 2, "Class A", make_tea_go),
    ("se-w01-tea-futn", 3, 2, "Class A", make_tea_futn),
    ("se-w01-tea-kim", 3, 3, "Class A", make_tea_kim),
    ("se-w01-tea-mat", 3, 2, "Class C (decal)", make_tea_mat),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 282
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 26, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Sengoku/Edo se01_castle_dojo_warfare - Batch se01_b05 Chashitsu Tea Room & Samurai Mansion (4x QA + 1x | sengoku-edo.json)",
        fill=(238, 234, 228, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 28, 38, 255), outline=(76, 66, 86, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (200 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (48, 44, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(58, 54, 70, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(78, 72, 92, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(78, 72, 92, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(108, 96, 118, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 40, 54, 255), outline=(104, 94, 118, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("se-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(242, 238, 232, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(176, 166, 184, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        assert rep.ok, f"{item_id} failed verify_sprite: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
