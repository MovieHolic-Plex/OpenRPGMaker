#!/usr/bin/env python3
"""Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c17_b01 (헤어살롱·미용실·바버숍 10종).

Enforces:
- 100% locked palette (`harness/object-gen-v2/palettes/fable-city.json`, pv=0)
- Strict binary alpha (0 or 255, av=0) and zero #000000 pixels (0px)
- Form-Class A/C 3/4 orthographic physical depth (parallel horizontals, >=5-8px Class A top planes,
  cylindrical ellipse caps, depth-offset legs/casters, material-ramp dark outlines, grounded shadows)
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
CATALOG_PATH = HERE.parent / "catalog.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in raw.items():
        cols: list[RGBA] = []
        for h in hexes:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def p(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.p(x, y, c)

    def box_outline(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(0.1, rx)
                dy = (y - cy) / max(0.1, ry)
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, c)

    def shadow_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        sh = R["pavement"][0]
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x in (x0, x1)) and (y in (y0, y1)):
                    continue
                self.p(x, y, sh)


# ---------------------------------------------------------------------------
# 1. mo2k-c17-salon-mirror-stn (2x3 = 32x48, Class A)
# Chic modern hair-salon styling station with warm backlit arched mirror,
# marble shelf with hairdryer, and cream hydraulic swivel chair
# ---------------------------------------------------------------------------
def gen_salon_mirror_stn() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    kuro = R["kuro"]
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    kinari = R["kinari"]
    yel = R["yellow"]
    org = R["orange"]
    cedar = R["cedar"]
    wood = R["wood"]
    glass = R["glass"]
    steel = R["steel"]
    pink = R["pink"]

    # Ground shadows under vanity side cabinets & foreground swivel chair
    c.shadow_rect(3, 38, 30, 41)
    c.shadow_rect(9, 43, 24, 46)

    # Warm backlit LED halo around arched mirror
    c.ellipse_fill(15.5, 11.0, 11.2, 9.6, cream[6])
    c.rect(5, 11, 26, 20, cream[6])
    c.ellipse_fill(15.5, 11.0, 10.4, 8.8, yel[5])
    c.rect(6, 11, 25, 20, yel[5])

    # Thick 3/4 arched brass & oak mirror housing (top thickness visible!)
    for y in range(3, 21):
        for x in range(6, 26):
            dx = (x - 15.5) / 9.6
            dy = (y - 11.5) / 8.5
            if y < 12 and (dx * dx + dy * dy > 1.0):
                continue
            dx_in = (x - 15.5) / 8.5
            dy_in = (y - 12.2) / 7.3
            is_outer = (y < 12 and dx_in * dx_in + dy_in * dy_in > 1.0) or x in (6, 25)
            if is_outer:
                if y <= 5:
                    c.p(x, y, yel[4] if x < 18 else yel[3])  # 3/4 top crown plane
                elif x == 6:
                    c.p(x, y, wood[1])
                elif x == 25:
                    c.p(x, y, wood[0])
                else:
                    c.p(x, y, yel[3] if x < 16 else yel[2])
            else:
                dx_g = (x - 15.5) / 7.4
                dy_g = (y - 12.8) / 6.3
                if (y < 13 and dx_g * dx_g + dy_g * dy_g > 1.0) or x in (7, 24):
                    c.p(x, y, yel[5] if (x < 16 and y < 10) else yel[2])
                else:
                    base_g = glass[5] if (x + y < 27) else (glass[4] if x + y < 33 else glass[3])
                    c.p(x, y, base_g)

    # Crisp diagonal mirror reflections + warm pendant bulb reflection
    for d in range(8):
        c.p(10 + d, 16 - d, glass[6])
        c.p(11 + d, 16 - d, white[6])
    for d in range(5):
        c.p(15 + d, 17 - d, glass[6])
    c.vline(19, 8, 10, yel[3])
    c.rect(18, 11, 20, 12, yel[5])
    c.p(19, 11, white[6])

    # Side oak vanity support pedestals under marble counter (x=3..7, x=24..28, y=29..39)
    for sx0, sx1 in ((3, 7), (24, 28)):
        c.rect(sx0, 29, sx1, 39, cedar[3])
        c.vline(sx0, 29, 39, wood[0])
        c.vline(sx1, 29, 39, wood[0])
        c.vline(sx0 + 1, 29, 38, cedar[4])
        c.vline(sx1 - 1, 29, 38, cedar[2])
        c.hline(sx0, sx1, 39, wood[0])
    c.rect(8, 29, 23, 35, wood[1])

    # Class A Carrara marble vanity counter: 6px horizontal 3/4 top (y=20..25) + 1px front bevel + 2px oak apron
    c.box_outline(2, 19, 29, 29, cw[0])
    c.rect(3, 20, 28, 25, white[5])
    c.hline(3, 27, 20, white[6])
    c.hline(3, 28, 25, cw[4])
    for vx, vy in ((5, 21), (6, 22), (7, 22), (12, 21), (13, 22), (14, 23), (20, 22), (21, 23), (22, 24)):
        c.p(vx, vy, cw[3])
    c.hline(3, 28, 26, white[6])  # crisp 1px front marble edge highlight
    c.rect(3, 27, 28, 28, cedar[4])
    c.hline(3, 28, 28, cedar[2])
    c.hline(2, 29, 29, wood[0])
    c.p(6, 27, yel[5])
    c.p(25, 27, yel[5])

    # Props on marble counter: Left = rose-pink salon hairdryer; Right = serum bottle & brush cup
    c.rect(5, 19, 8, 21, pink[4])
    c.hline(5, 8, 19, pink[5])
    c.p(4, 20, kuro[1])
    c.p(9, 20, steel[5])
    c.vline(7, 22, 23, kuro[2])
    c.p(6, 23, kuro[1])

    c.rect(22, 19, 24, 23, org[3])
    c.vline(22, 19, 22, org[4])
    c.p(23, 18, kuro[1])
    c.p(22, 18, kuro[2])
    c.rect(25, 19, 27, 23, kuro[2])
    c.vline(25, 19, 23, kuro[3])
    c.vline(25, 16, 18, pink[4])
    c.p(27, 17, steel[6])
    c.p(26, 18, steel[5])

    # Foreground Cream Hydraulic Swivel Styling Chair (x=8..23, y=24..45)
    c.ellipse_fill(15.5, 43.2, 6.2, 2.2, steel[0])
    c.ellipse_fill(15.5, 43.0, 5.4, 1.6, steel[4])
    c.hline(12, 17, 42, steel[6])
    c.hline(14, 19, 44, steel[2])
    c.hline(11, 20, 41, steel[5])
    c.p(11, 40, steel[3])
    c.p(20, 40, steel[3])
    c.vline(15, 38, 42, steel[6])
    c.vline(16, 38, 42, steel[3])

    # Rounded boutique tub-chair backrest & armrests
    c.hline(10, 21, 24, kinari[0])
    c.p(9, 25, kinari[0])
    c.p(22, 25, kinari[0])
    c.vline(8, 26, 36, kinari[0])
    c.vline(23, 26, 36, kinari[0])
    c.p(9, 37, kinari[0])
    c.p(22, 37, kinari[0])
    c.hline(10, 21, 38, kinari[0])

    # 3/4 top backrest roll (y=25..27)
    c.rect(10, 25, 21, 27, cream[5])
    c.hline(10, 20, 25, cream[6])
    c.hline(11, 20, 28, kinari[2])  # crease under top roll
    # Inner curved backrest cushion (y=29..31)
    c.rect(11, 29, 20, 31, cream[3])
    c.vline(11, 29, 31, cream[4])
    c.p(13, 30, kinari[1])
    c.p(18, 30, kinari[1])
    # Clear shadow seam separating backrest from horizontal seat cushion!
    c.hline(11, 20, 32, kinari[1])

    # Side curved armrests (x=9..10, x=21..22)
    c.rect(9, 26, 10, 35, cream[4])
    c.hline(9, 10, 26, cream[6])
    c.vline(10, 28, 34, kinari[2])
    c.rect(21, 26, 22, 35, cream[3])
    c.hline(21, 22, 26, cream[5])
    c.vline(21, 28, 34, kinari[2])

    # Plush 4px horizontal 3/4 seat cushion (y=33..35) + 1px front piping (y=36) + apron (y=37)
    c.rect(10, 33, 21, 35, cream[5])
    c.hline(10, 21, 36, cream[6])  # bright front edge welt
    c.hline(10, 21, 37, cream[2])

    return c.im


# ---------------------------------------------------------------------------
# 2. mo2k-c17-shampoo-bed (3x2 = 48x32, Class A)
# Sleek black-leather reclining salon hair-wash bed integrated with a glossy
# white ceramic backwash shampoo bowl and chrome sprayer
# ---------------------------------------------------------------------------
def gen_shampoo_bed() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    kuro = R["kuro"]
    white = R["white"]
    cw = R["coolwhite"]
    steel = R["steel"]
    glass = R["glass"]
    teal = R["teal"]

    # Ground drop shadow
    c.shadow_rect(4, 26, 45, 29)

    # Left dark plumbing pedestal under ceramic bowl (x=3..14, y=15..27)
    c.rect(3, 15, 14, 27, kuro[2])
    c.box_outline(3, 15, 14, 27, kuro[0])
    c.vline(4, 16, 26, kuro[3])
    c.vline(13, 16, 26, kuro[1])
    c.box_outline(6, 18, 11, 24, kuro[1])
    c.hline(4, 13, 26, steel[4])

    # Glossy white ceramic backwash shampoo bowl (x=2..15, y=4..15) — clean sculpted 3/4 porcelain basin
    c.ellipse_fill(8.5, 9.5, 6.8, 5.4, cw[0])
    c.ellipse_fill(8.5, 9.2, 6.0, 4.6, white[5])
    c.ellipse_fill(8.2, 8.7, 5.4, 3.9, white[6])  # gleaming outer porcelain rim
    # Smooth concave inner bowl
    c.ellipse_fill(8.8, 9.4, 4.3, 2.8, cw[3])
    c.ellipse_fill(9.2, 9.8, 3.0, 1.9, cw[2])
    c.p(6, 8, glass[6])
    # Center chrome drain
    c.p(9, 10, steel[1])
    c.p(8, 10, steel[4])
    # Single-lever chrome faucet on top-left rim (x=4..6, y=5..7)
    c.rect(4, 6, 5, 7, steel[5])
    c.p(4, 5, white[6])
    c.p(6, 6, steel[4])
    # Chrome sprayer resting cleanly on lower-left holstered rim (x=10..11, y=11..12)
    c.p(11, 11, steel[6])
    c.p(11, 12, kuro[1])
    # Porcelain bowl lower front curve (y=13..15)
    for x in range(4, 14):
        c.p(x, 14, white[4] if x < 9 else cw[3])
        if 5 <= x <= 12:
            c.p(x, 15, cw[2])
    # Ergonomic black-gel neck-rest notch on right rim (x=13..15, y=7..11)
    c.rect(13, 8, 15, 11, kuro[1])
    c.vline(14, 8, 10, kuro[3])

    # Reclining matte-black salon bed base plinth (x=15..42, y=21..27)
    c.rect(15, 21, 42, 27, kuro[1])
    c.box_outline(15, 21, 42, 27, kuro[0])
    c.hline(16, 41, 22, kuro[2])
    c.hline(16, 41, 26, steel[4])
    c.hline(16, 28, 26, steel[5])

    # Rear black-leather armrest behind cushion (x=18..35, y=7..10)
    c.rect(18, 8, 35, 10, kuro[3])
    c.hline(18, 35, 7, kuro[0])
    c.hline(19, 34, 8, kuro[4])
    c.vline(35, 8, 10, kuro[0])

    # Main 3/4 quilted black-leather reclining backrest -> lounge seat -> elevated legrest (x=15..45)
    for x in range(15, 46):
        y_top = 8 if x < 19 else (9 if x < 24 else (10 if x < 29 else 11))
        y_bot = 16 if x < 19 else (18 if x < 25 else (19 if x < 43 else 18))
        c.p(x, y_top - 1, kuro[0])
        c.p(x, y_bot + 1, kuro[0])
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = kuro[5] if (x % 5 != 0) else kuro[2]
            elif y <= y_bot - 2:
                if x in (20, 25, 30, 35, 40):
                    col = kuro[1]
                elif x in (21, 26, 31, 36, 41):
                    col = kuro[4]
                else:
                    col = kuro[3]
            elif y == y_bot - 1:
                col = kuro[4]
            else:
                col = kuro[1]
            c.p(x, y, col)
    c.vline(45, 11, 18, kuro[0])

    # Crisp folded white salon towel draped across the legrest (x=35..40, y=11..20)
    c.rect(35, 11, 40, 17, white[5])
    c.hline(35, 40, 11, white[6])
    c.vline(35, 11, 19, cw[2])
    c.vline(40, 11, 19, cw[1])
    c.hline(35, 40, 18, white[6])
    c.rect(35, 19, 40, 20, white[3])
    c.hline(35, 40, 16, teal[4])

    # Prominent foreground sculpted black-leather armrest (x=17..35, y=16..22)
    c.box_outline(17, 16, 35, 22, kuro[0])
    c.rect(18, 17, 34, 18, kuro[4])
    c.hline(18, 33, 17, kuro[5])
    c.hline(18, 34, 19, kuro[5])
    c.rect(18, 20, 34, 21, kuro[2])
    c.p(21, 20, teal[5])
    c.p(23, 20, white[5])

    return c.im


# ---------------------------------------------------------------------------
# 3. mo2k-c17-barber-chair-cl (2x2 = 32x32, Class C)
# Vintage-modern barbershop heavy chrome hydraulic reclining barber chair
# upholstered in rich oxblood tufted leather with footrest
# ---------------------------------------------------------------------------
def gen_barber_chair_cl() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    maple = R["maple"]
    red = R["red"]
    steel = R["steel"]
    white = R["white"]

    # Ground shadows under round base and extended chrome footrest
    c.shadow_rect(7, 23, 25, 27)
    c.shadow_rect(9, 27, 24, 30)

    # Heavy 3/4 elliptical cast-chrome base ring (x=7..24, y=22..26)
    c.ellipse_fill(15.5, 24.0, 8.2, 2.4, steel[0])
    c.ellipse_fill(15.5, 23.8, 7.3, 1.8, steel[4])
    c.hline(10, 18, 23, steel[6])
    c.hline(13, 21, 25, steel[2])
    c.rect(14, 19, 17, 23, steel[4])
    c.vline(14, 19, 23, steel[2])
    c.vline(15, 19, 23, steel[6])
    c.vline(17, 19, 23, steel[1])

    # Adjustable headrest at top (x=11..20, y=1..6)
    c.vline(14, 5, 7, steel[5])
    c.vline(17, 5, 7, steel[3])
    c.box_outline(11, 1, 20, 5, maple[0])
    c.rect(12, 2, 19, 3, maple[4])
    c.hline(12, 18, 2, maple[5])
    c.hline(12, 19, 4, maple[2])

    # Rounded heavy chrome outer backrest arch & oxblood diamond-tufted backrest (x=7..24, y=6..14)
    c.hline(8, 23, 6, steel[0])
    c.vline(7, 7, 14, steel[0])
    c.vline(24, 7, 14, steel[0])
    c.hline(9, 22, 7, steel[6])
    c.vline(8, 7, 14, steel[5])
    c.vline(23, 7, 14, steel[3])
    # Oxblood backrest cushion with 2px 3/4 top bolster (y=8..9) + tufted body (y=10..13)
    c.rect(9, 8, 22, 9, maple[4])
    c.hline(9, 21, 8, maple[5])
    c.rect(9, 10, 22, 13, maple[3])
    for tx, ty in ((12, 10), (16, 10), (19, 10), (14, 12), (17, 12)):
        c.p(tx, ty, maple[0])
        c.p(tx - 1, ty, red[3])
        c.p(tx, ty - 1, maple[4])

    # Deep 3/4 oxblood leather seat cushion (x=8..23, y=14..19) — crisp separation from backrest!
    c.hline(9, 22, 14, maple[0])
    c.vline(8, 14, 19, maple[0])
    c.vline(23, 14, 19, maple[0])
    c.rect(9, 15, 22, 17, maple[4])  # 3px horizontal seat top
    c.hline(9, 21, 15, red[3])
    c.hline(9, 22, 17, red[4])       # crisp front leather piping welt
    c.hline(9, 22, 18, maple[2])
    c.hline(8, 23, 19, steel[4])     # cast-chrome seat apron
    c.hline(9, 18, 19, steel[6])

    # Classic scrolled chrome armrests with oxblood top pads (x=4..8, x=23..27, y=11..19)
    for ax0, ax1, is_left in ((4, 8, True), (23, 27, False)):
        c.box_outline(ax0, 11, ax1, 15, maple[0])
        c.rect(ax0 + 1, 12, ax1 - 1, 13, maple[5] if is_left else maple[4])
        c.hline(ax0 + 1, ax1 - 1, 14, maple[2])
        kx = ax0 + 1 if is_left else ax1 - 1
        c.rect(ax0 + 1, 15, ax1 - 1, 18, steel[4])
        c.p(kx, 15, white[6])
        c.p(kx, 16, steel[6])
        c.vline(ax0, 15, 18, steel[0])
        c.vline(ax1, 15, 18, steel[0])
    # Side hydraulic pump lever on right
    c.hline(27, 29, 15, steel[5])
    c.p(29, 14, red[4])
    c.p(29, 15, steel[0])

    # Iconic projecting chrome barbershop footrest + calf pad (x=9..22, y=20..29)
    c.vline(10, 20, 26, steel[5])
    c.vline(21, 20, 26, steel[3])
    c.rect(11, 20, 20, 22, maple[3])
    c.hline(11, 20, 20, maple[4])
    c.hline(11, 20, 22, maple[0])
    c.box_outline(9, 25, 22, 29, steel[0])
    c.rect(10, 26, 21, 28, steel[5])
    c.hline(10, 20, 26, steel[6])
    for gx in range(11, 21, 2):
        c.p(gx, 27, steel[1])
    c.hline(10, 21, 28, white[6])

    return c.im


# ---------------------------------------------------------------------------
# 4. mo2k-c17-barber-pole-sp (1x3 = 16x48, Class C)
# Classic illuminated chrome-capped wall/stand barbershop spinning glass
# cylinder pole with crisp red-white-blue diagonal stripes
# ---------------------------------------------------------------------------
def gen_barber_pole_sp() -> Image.Image:
    c = Canvas(1, 3)  # 16x48
    steel = R["steel"]
    white = R["white"]
    cream = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    blue = R["blue"]
    glass = R["glass"]

    c.shadow_rect(3, 43, 14, 46)

    # Heavy 3/4 elliptical cast-chrome pedestal floor base (x=2..13, y=40..45)
    c.ellipse_fill(7.5, 43.0, 5.8, 2.3, steel[0])
    c.ellipse_fill(7.5, 42.6, 4.9, 1.7, steel[4])
    c.hline(4, 9, 42, steel[6])
    c.hline(6, 11, 44, steel[2])
    c.rect(5, 38, 10, 41, steel[3])
    c.vline(5, 38, 41, steel[0])
    c.vline(6, 38, 41, steel[6])
    c.vline(9, 38, 41, steel[2])
    c.vline(10, 38, 41, steel[0])

    # Lower 3/4 elliptical chrome cup collar (x=2..13, y=34..38)
    c.ellipse_fill(7.5, 36.2, 5.5, 2.2, steel[0])
    c.ellipse_fill(7.5, 36.0, 4.6, 1.5, steel[4])
    c.hline(4, 8, 35, steel[6])
    c.hline(5, 10, 37, steel[2])

    # Illuminated glass cylinder with helical Red-White-Blue barber stripes (x=3..12, y=11..35)
    for y in range(11, 36):
        x_min, x_max = 3, 12
        if y == 35:
            x_min, x_max = 4, 11
        c.p(x_min, y, steel[0])
        c.p(x_max, y, steel[0])
        for x in range(x_min + 1, x_max):
            phase = (x + y) % 12
            if phase < 4:
                ramp = red
            elif phase < 7 or phase >= 10:
                ramp = white
            else:
                ramp = blue
            if x == 4:
                idx = 3 if ramp is not white else 4
            elif x == 5:
                idx = len(ramp) - 1
            elif x == 6:
                idx = len(ramp) - 2
            elif x in (7, 8):
                idx = len(ramp) - 2 if ramp is white else 3
            elif x == 9:
                idx = 2 if ramp is not white else 3
            else:
                idx = 1 if ramp is not white else 2
            col = ramp[idx]
            if x == 5 and (y % 4 != 0):
                col = white[6] if ramp is white else (red[5] if ramp is red else glass[6])
            c.p(x, y, col)

    # Upper 3/4 elliptical stepped chrome dome cap (x=2..13, y=6..12)
    c.ellipse_fill(7.5, 9.6, 5.6, 2.6, steel[0])
    c.ellipse_fill(7.5, 9.3, 4.8, 1.9, steel[4])
    c.ellipse_fill(7.5, 7.8, 3.8, 1.7, steel[5])
    c.hline(4, 8, 8, steel[6])
    c.hline(5, 8, 7, white[6])
    c.hline(4, 11, 11, steel[2])

    # Top glowing warm glass globe finial (x=5..10, y=1..6)
    c.ellipse_fill(7.5, 3.6, 3.1, 2.7, steel[1])
    c.ellipse_fill(7.5, 3.5, 2.3, 2.0, cream[5])
    c.p(6, 2, white[6])
    c.p(7, 2, white[6])
    c.p(6, 3, cream[6])
    c.p(8, 4, yel[4])
    c.p(9, 4, yel[3])

    return c.im


# ---------------------------------------------------------------------------
# 5. mo2k-c17-perm-steamer (2x3 = 32x48, Class C)
# Rolling salon digital heat-perm machine on caster stand with radiating
# curly heater cords and glowing LED control panel
# ---------------------------------------------------------------------------
def gen_perm_steamer() -> Image.Image:
    c = Canvas(2, 3)  # 32x48
    kuro = R["kuro"]
    cw = R["coolwhite"]
    white = R["white"]
    steel = R["steel"]
    teal = R["teal"]
    pink = R["pink"]
    org = R["orange"]
    yel = R["yellow"]

    # Ground shadow under 5-star caster base
    c.shadow_rect(6, 41, 27, 46)

    # 5-star rolling caster base with 3/4 depth offset (y=38..45)
    for lx, ly in ((13, 39), (11, 38), (9, 38), (18, 39), (20, 38), (22, 38)):
        c.p(lx, ly, kuro[2])
        c.p(lx, ly + 1, kuro[0])
    c.rect(8, 39, 9, 40, kuro[0])
    c.rect(22, 39, 23, 40, kuro[0])

    for step in range(8):
        c.p(14 - step, 39 + step // 2, kuro[4])
        c.p(14 - step, 40 + step // 2, kuro[1])
        c.p(17 + step, 39 + step // 2, kuro[3])
        c.p(17 + step, 40 + step // 2, kuro[1])
    c.vline(15, 40, 44, kuro[4])
    c.vline(16, 40, 44, kuro[2])
    for wx, wy in ((6, 43), (15, 44), (24, 43)):
        c.rect(wx, wy, wx + 1, wy + 1, kuro[0])
        c.p(wx, wy, steel[5])

    # Central telescoping stand column (x=14..17, y=25..40)
    c.rect(14, 25, 17, 39, cw[3])
    c.vline(14, 25, 39, cw[0])
    c.vline(15, 25, 39, white[6])
    c.vline(17, 25, 39, cw[1])
    c.rect(14, 33, 17, 34, steel[5])
    c.rect(15, 35, 16, 39, steel[4])
    c.vline(15, 35, 39, steel[6])

    # Mid-pole round wire accessory basket holding spare perm rods (x=10..21, y=29..33)
    c.box_outline(10, 29, 21, 32, steel[1])
    c.hline(11, 20, 29, steel[5])
    c.rect(11, 30, 20, 31, steel[3])
    c.p(12, 28, pink[4])
    c.p(13, 28, pink[5])
    c.p(18, 28, teal[4])
    c.p(19, 28, yel[4])

    # Rear curved support mast connecting console to top halo ring (x=14..17, y=5..14)
    c.rect(14, 6, 17, 14, cw[3])
    c.vline(14, 6, 14, cw[0])
    c.vline(15, 6, 14, white[5])
    c.vline(17, 6, 14, cw[1])

    def draw_cord(x_anchor: int, y_start: int, length: int, clip_ramp: list[RGBA]) -> None:
        for i in range(length):
            cx = x_anchor + (1 if (i % 2 == 0) else 0)
            cy = y_start + i
            c.p(cx, cy, kuro[3] if i % 2 == 0 else kuro[1])
        ry = y_start + length
        c.rect(x_anchor - 1, ry, x_anchor + 1, ry + 2, clip_ramp[4])
        c.p(x_anchor - 1, ry, clip_ramp[5])
        c.p(x_anchor + 1, ry + 2, clip_ramp[2])
        c.p(x_anchor, ry + 1, white[5])

    # Back cords hanging from rear of halo
    draw_cord(11, 5, 8, yel)
    draw_cord(20, 5, 8, yel)

    # Top 3/4 elliptical suspension halo crown (x=4..27, y=2..10)
    for y in range(2, 11):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.5
            dy = (y - 6.0) / 3.8
            d = dx * dx + dy * dy
            if 0.42 <= d <= 1.0:
                if d > 0.84 or d < 0.52:
                    c.p(x, y, cw[0] if y >= 6 else cw[1])
                else:
                    c.p(x, y, white[6] if y <= 5 else cw[4])

    # Outer radiating curly cords
    draw_cord(5, 7, 10, pink)
    draw_cord(8, 8, 9, teal)
    draw_cord(23, 8, 9, teal)
    draw_cord(26, 7, 10, pink)

    # Sleek rounded digital control head pod (x=9..22, y=14..25) — 4px 3/4 pearl-white top hood + glowing LED face
    c.hline(10, 21, 14, cw[0])
    c.vline(9, 15, 24, cw[0])
    c.vline(22, 15, 24, cw[0])
    c.hline(10, 21, 25, cw[0])
    c.rect(10, 15, 21, 17, cw[5])
    c.hline(10, 20, 15, white[6])
    c.hline(10, 21, 18, white[6])  # front bevel
    c.rect(10, 19, 21, 24, cw[3])
    # Side maneuvering handles on console pod
    c.vline(8, 18, 22, steel[4])
    c.vline(23, 18, 22, steel[3])
    # Dark OLED digital display panel (x=11..20, y=19..23)
    c.rect(11, 19, 20, 23, kuro[0])
    c.hline(12, 15, 20, teal[5])
    c.p(12, 21, teal[4])
    c.p(15, 21, teal[4])
    c.hline(17, 19, 20, org[4])
    c.hline(17, 18, 21, yel[5])
    c.p(12, 22, pink[4])
    c.p(14, 22, teal[4])
    c.p(16, 22, yel[4])
    c.p(19, 22, R["red"][4])

    # Front outer cords flanking the console
    draw_cord(6, 9, 11, org)
    draw_cord(25, 9, 11, org)

    return c.im


# ---------------------------------------------------------------------------
# 6. mo2k-c17-salon-trolley (2x2 = 32x32, Class C)
# Compact matte-black rolling hairstylist tool trolley holding dye bowls,
# tint brushes, comb tray, and spray bottles
# ---------------------------------------------------------------------------
def gen_salon_trolley() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    kuro = R["kuro"]
    steel = R["steel"]
    white = R["white"]
    cw = R["coolwhite"]
    pink = R["pink"]
    teal = R["teal"]
    cream = R["cream"]
    org = R["orange"]
    yel = R["yellow"]
    blue = R["blue"]

    c.shadow_rect(6, 27, 27, 30)

    # Rear caster wheels (higher, darker — 3/4 depth offset)
    c.rect(8, 26, 9, 27, kuro[0])
    c.rect(21, 26, 22, 27, kuro[0])

    # Vertical tubular matte-black steel side frames (x=6..7 and x=23..24, y=5..27)
    c.vline(6, 5, 27, kuro[0])
    c.vline(7, 5, 27, kuro[4])
    c.vline(23, 5, 27, kuro[3])
    c.vline(24, 5, 27, kuro[0])
    c.vline(9, 9, 25, kuro[1])
    c.vline(21, 9, 25, kuro[1])

    # Tier 4 bottom shelf (y=22..25) + liter developer bottles
    c.rect(7, 23, 23, 25, kuro[2])
    c.hline(7, 23, 22, kuro[3])
    c.hline(6, 24, 25, kuro[0])
    c.rect(10, 20, 12, 23, cw[5])
    c.p(11, 21, blue[4])
    c.rect(14, 20, 16, 23, org[3])
    c.p(14, 20, org[4])
    c.rect(18, 20, 20, 23, teal[3])

    # Tier 3 towel shelf (y=17..20) + rolled white salon towels
    c.rect(7, 17, 23, 19, kuro[2])
    c.hline(7, 23, 17, kuro[4])
    c.hline(7, 23, 19, kuro[0])
    for tx in (10, 14, 18):
        c.rect(tx, 15, tx + 2, 17, white[5])
        c.p(tx, 15, white[6])
        c.p(tx + 1, 16, cw[2])

    # Tier 2 pull-out stylist drawer/tray (y=11..14) + foil box & hair clips
    c.rect(7, 11, 23, 14, kuro[2])
    c.hline(7, 23, 11, kuro[4])
    c.hline(7, 23, 14, kuro[0])
    c.hline(13, 17, 13, steel[5])
    c.rect(9, 10, 13, 11, steel[5])
    c.p(10, 10, white[6])
    c.p(15, 10, pink[4])
    c.p(17, 10, yel[4])
    c.p(19, 10, teal[4])

    # Top compartmentalized 3/4 organizer tray (x=5..25, y=3..9 — 6px deep 3/4 top!)
    c.box_outline(5, 3, 25, 9, kuro[0])
    c.rect(6, 4, 24, 7, kuro[2])
    c.hline(6, 24, 4, kuro[4])
    c.hline(6, 24, 8, kuro[5])  # crisp 1px front bevel of top tray
    c.rect(7, 5, 12, 7, kuro[1])
    c.rect(14, 5, 19, 7, kuro[1])
    c.rect(21, 5, 23, 7, kuro[1])

    # Dye Bowl 1 (rose-pink hair tint + tint brush handle)
    c.rect(8, 3, 11, 6, kuro[0])
    c.rect(9, 4, 10, 5, pink[4])
    c.p(9, 4, pink[5])
    c.p(7, 2, pink[4])
    c.p(8, 3, kuro[4])

    # Dye Bowl 2 (blonde bleach cream) + gleaming hair shears
    c.rect(15, 3, 18, 6, kuro[0])
    c.rect(16, 4, 17, 5, cream[5])
    c.p(16, 4, white[6])
    c.p(21, 3, steel[6])
    c.p(22, 4, steel[5])
    c.p(22, 2, steel[5])
    c.p(23, 5, org[4])

    # Side holster ring + hanging teal mist spray bottle (x=25..29, y=4..13)
    c.hline(25, 28, 6, steel[4])
    c.p(28, 7, steel[3])
    c.rect(26, 4, 28, 5, white[6])
    c.p(29, 5, white[4])
    c.rect(26, 7, 28, 12, teal[4])
    c.vline(26, 7, 12, teal[5])
    c.vline(28, 7, 12, teal[2])
    c.hline(26, 28, 12, teal[1])

    # Front caster wheels (lower & brighter)
    for wx in (6, 23):
        c.rect(wx, 28, wx + 1, 29, kuro[0])
        c.p(wx, 28, steel[5])
        c.p(wx + 1, 27, steel[4])

    return c.im


# ---------------------------------------------------------------------------
# 7. mo2k-c17-color-bar-shelf (3x3 = 48x48, Class A)
# Illuminated salon wooden wall shelving packed with neat color-coded hair-dye
# tubes, salon shampoo bottles, and mixing bowls
# ---------------------------------------------------------------------------
def gen_color_bar_shelf() -> Image.Image:
    c = Canvas(3, 3)  # 48x48
    cedar = R["cedar"]
    wood = R["wood"]
    white = R["white"]
    cw = R["coolwhite"]
    cream = R["cream"]
    yel = R["yellow"]
    red = R["red"]
    org = R["orange"]
    midori = R["midori"]
    blue = R["blue"]
    pink = R["pink"]
    teal = R["teal"]
    navy = R["navy"]
    kuro = R["kuro"]
    steel = R["steel"]

    c.shadow_rect(3, 44, 46, 46)

    # Upper cabinet wooden outer box (x=3..44, y=2..29)
    # 6px deep 3/4 top roof plane (y=2..7) + 1px front bevel (y=8) + soffit (y=9)
    c.box_outline(3, 2, 44, 29, wood[0])
    c.rect(4, 3, 43, 7, cedar[4])
    c.hline(4, 42, 3, cedar[5])
    for gx, gy in ((9, 5), (10, 5), (11, 5), (22, 4), (23, 4), (34, 6), (35, 6)):
        c.p(gx, gy, cedar[3])
    c.hline(4, 43, 8, cedar[6])
    c.hline(4, 43, 9, wood[1])

    c.vline(4, 9, 29, cedar[4])
    c.vline(43, 9, 29, cedar[2])

    # --- Tier 1: Illuminated Hair-Dye Color-Bar Cubbies (x=5..42, y=10..19) ---
    c.rect(5, 10, 42, 18, wood[2])
    c.hline(5, 42, 10, cream[6])
    c.hline(5, 42, 11, yel[4])

    cubby_ramps = [red, org, yel, midori, blue, pink]
    for i, cramp in enumerate(cubby_ramps):
        cx0 = 6 + i * 6
        if i > 0:
            c.vline(cx0 - 1, 11, 18, cedar[3])
        for dx in range(5):
            tx = cx0 + dx
            top_y = 12 if (dx % 2 == 0) else 13
            tone = cramp[4] if dx < 2 else (cramp[3] if dx < 4 else cramp[2])
            c.vline(tx, top_y, 17, tone)
            c.p(tx, top_y, cramp[5])
            c.p(tx, 18, white[5] if dx % 2 == 0 else kuro[2])

    c.hline(4, 43, 19, cedar[5])
    c.hline(5, 42, 20, wood[1])

    # --- Tier 2: Backbar Salon Shampoo Jugs (left) & Colorist Mixing Niche (right) (y=21..29) ---
    c.rect(5, 21, 42, 29, wood[2])
    c.hline(5, 42, 21, cream[5])
    c.vline(28, 21, 29, cedar[3])

    bottles = [
        (6, 3, white, 5),
        (10, 3, white, 4),
        (14, 3, teal, 4),
        (18, 3, org, 4),
        (22, 3, navy, 4),
        (25, 2, pink, 4),
    ]
    for bx, bw, br, hi in bottles:
        c.rect(bx, 24, bx + bw - 1, 29, br[hi - 1])
        c.vline(bx, 24, 29, br[hi])
        c.hline(bx, bx + bw - 1, 26, white[6] if br is not white else teal[4])
        c.p(bx + 1, 23, kuro[1])
        c.hline(bx, bx + 1, 22, kuro[2])

    c.rect(29, 22, 42, 29, cream[3])
    c.hline(29, 42, 22, cream[5])
    c.rect(30, 28, 34, 29, steel[5])
    c.p(31, 28, teal[5])
    c.rect(31, 26, 33, 27, kuro[1])
    c.p(32, 26, pink[4])
    c.p(33, 25, kuro[3])
    c.rect(36, 27, 38, 29, kuro[2])
    c.p(37, 27, yel[5])
    c.rect(39, 24, 41, 29, cw[5])
    c.p(40, 23, blue[4])

    # --- Lower Projecting Counter Ledge & Slatted Oak Base Cabinet (x=2..45, y=30..45) ---
    c.box_outline(2, 30, 45, 45, wood[0])
    # Shaded 3px 3/4 Carrara stone worktop ledge (y=30..32) + crisp 1px white[6] front bevel (y=33)
    c.hline(3, 44, 30, cw[3])     # recessed shadow line against upper cabinet
    c.rect(3, 31, 44, 32, cw[5])
    # Subtle marble veins + small color-swatch binder on left of ledge
    for vx in (8, 19, 27, 38):
        c.p(vx, 31, cw[3])
        c.p(vx + 1, 32, cw[3])
    c.rect(6, 30, 10, 32, kuro[2])  # open hair-swatch card on counter
    c.p(7, 31, red[4])
    c.p(8, 31, yel[4])
    c.p(9, 31, pink[4])
    c.hline(3, 44, 33, white[6])  # 1px gleaming front counter lip!
    c.hline(3, 44, 34, wood[1])   # 1px under-counter eave shadow

    # Three fluted warm-oak storage doors (y=35..43)
    c.rect(3, 35, 44, 43, cedar[3])
    for dx0, dx1 in ((4, 16), (18, 29), (31, 43)):
        c.box_outline(dx0, 35, dx1, 43, wood[1])
        for fx in range(dx0 + 1, dx1):
            c.vline(fx, 36, 42, cedar[4] if (fx % 2 == 0) else cedar[2])
    for hx in (15, 20, 32):
        c.vline(hx, 37, 40, yel[5])
    c.hline(3, 44, 44, wood[1])

    return c.im


# ---------------------------------------------------------------------------
# 8. mo2k-c17-towel-steamer-sb (2x2 = 32x32, Class A)
# Brushed-steel barbershop hot-towel cabinet stacked with steaming white face
# towels beside shaving brush and tonic bottles
# ---------------------------------------------------------------------------
def gen_towel_steamer_sb() -> Image.Image:
    c = Canvas(2, 2)  # 32x32
    steel = R["steel"]
    white = R["white"]
    cw = R["coolwhite"]
    glass = R["glass"]
    wood = R["wood"]
    cedar = R["cedar"]
    yel = R["yellow"]
    org = R["orange"]
    green = R["green"]
    cream = R["cream"]

    c.shadow_rect(3, 27, 30, 30)

    # Full-width dark-walnut barbershop console cabinet (x=2..29, y=13..28)
    c.box_outline(2, 13, 29, 28, wood[0])
    c.rect(3, 14, 28, 18, wood[4])
    c.hline(3, 27, 14, cedar[4])
    c.hline(3, 28, 19, cedar[5])
    c.rect(3, 20, 28, 27, wood[2])
    c.box_outline(4, 21, 15, 26, wood[1])
    c.box_outline(16, 21, 27, 26, wood[1])
    c.rect(5, 22, 14, 25, wood[3])
    c.rect(17, 22, 26, 25, wood[3])
    c.hline(9, 10, 23, yel[5])
    c.hline(21, 22, 23, yel[5])

    # Brushed-steel Hot-Towel Warmer Cabinet sitting on left of console (x=3..19, y=3..18)
    c.box_outline(3, 3, 19, 18, steel[0])
    c.rect(4, 4, 18, 7, steel[5])  # 5px 3/4 top lid (y=3..7)
    c.hline(4, 17, 4, steel[6])
    for d in range(4):
        c.p(7 + d, 4 + d, white[6])
        c.p(12 + d, 4 + d, steel[6])
    c.hline(4, 18, 8, white[6])  # 1px crisp front bevel
    c.hline(4, 18, 9, steel[2])
    c.p(5, 9, green[5])
    c.p(7, 9, org[4])
    c.rect(4, 10, 18, 17, steel[4])
    c.vline(18, 10, 17, steel[3])
    c.vline(17, 12, 15, white[6])
    c.rect(5, 11, 16, 16, glass[2])
    c.hline(5, 16, 14, steel[3])

    for ry in (11, 14):
        for rx in (6, 10, 13):
            c.rect(rx, ry, rx + 2, ry + 1, white[6])
            c.p(rx + 1, ry + 1, cw[3])
            c.p(rx + 2, ry, white[4])
    c.p(8, 11, glass[6])
    c.p(12, 12, glass[6])

    # Right side of walnut shelf (x=20..28, y=5..18): Distinct outlined tonic bottles + shaving brush!
    # Back-right: Tall emerald glass barber hair-tonic bottle (x=25..28, y=5..15)
    c.box_outline(25, 8, 28, 15, green[0])
    c.rect(26, 9, 27, 14, green[3])
    c.vline(26, 9, 14, green[5])
    c.rect(26, 6, 27, 7, green[4])
    c.hline(26, 27, 5, yel[5])
    c.rect(26, 11, 27, 12, cream[6])

    # Back-left on shelf: Amber bay-rum aftershave bottle (x=20..23, y=7..15)
    c.box_outline(20, 9, 23, 15, wood[0])
    c.rect(21, 10, 22, 14, org[4])
    c.p(21, 10, org[5])
    c.p(21, 8, org[4])
    c.p(21, 7, yel[5])
    c.hline(21, 22, 12, cream[6])

    # Front-right: Badger shaving brush + chrome lather mug (x=22..28, y=12..18)
    # Badger brush with crisp dark contour
    c.rect(22, 12, 24, 14, cream[5])
    c.p(23, 12, white[6])
    c.p(21, 13, wood[1])
    c.p(25, 13, wood[1])
    c.hline(22, 24, 15, wood[0])
    c.rect(22, 16, 24, 17, cedar[5])
    c.p(24, 17, wood[1])
    # Chrome lather bowl
    c.box_outline(25, 15, 28, 18, steel[0])
    c.rect(26, 16, 27, 17, steel[5])
    c.p(26, 16, white[6])
    c.hline(26, 27, 14, white[6])

    return c.im


# ---------------------------------------------------------------------------
# 9. mo2k-c17-salon-reception (3x2 = 48x32, Class A)
# Minimalist cream-and-terrazzo hair-salon front reception desk with booking
# tablet, pampas vase, and business card holder
# ---------------------------------------------------------------------------
def gen_salon_reception() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    cream = R["cream"]
    kinari = R["kinari"]
    white = R["white"]
    cw = R["coolwhite"]
    yel = R["yellow"]
    pink = R["pink"]
    teal = R["teal"]
    blue = R["blue"]
    cedar = R["cedar"]
    stone = R["stone"]
    straw = R["straw"]
    cha = R["cha"]
    kuro = R["kuro"]
    green = R["green"]

    c.shadow_rect(4, 27, 45, 30)

    # Architectural Boutique Reception Desk Body (x=3..44, y=8..28)
    # 7px deep 3/4 terrazzo countertop slab (y=8..14) + 1px crisp front bevel (y=15) + 1px warm LED cove (y=16)
    c.box_outline(3, 8, 44, 28, kinari[0])
    c.rect(4, 9, 43, 14, kinari[4])
    c.hline(4, 42, 9, cream[6])
    c.hline(4, 43, 10, cream[5])
    terrazzo_dots = [
        (7, 11, pink[3]), (12, 12, teal[3]), (15, 10, stone[3]), (17, 13, cedar[4]),
        (23, 13, pink[3]), (28, 10, teal[3]), (31, 12, cedar[4]), (35, 11, pink[3]),
        (39, 13, stone[3]), (41, 11, teal[3]),
    ]
    for tx, ty, tc in terrazzo_dots:
        c.p(tx, ty, tc)
    c.hline(4, 43, 15, white[6])  # 1px crisp terrazzo front edge
    c.hline(4, 43, 16, yel[5])    # warm LED cove underglow strip

    # Vertical fluted minimalist cream plaster front facade (y=17..26)
    for x in range(4, 44):
        if x in (4, 43):
            col = kinari[2]
        elif x % 2 == 0:
            col = cream[5] if x < 34 else cream[4]
        else:
            col = kinari[2] if x > 10 else kinari[3]
        c.vline(x, 17, 26, col)
    for x in range(5, 43, 2):
        c.p(x, 17, kinari[1])

    # Centered brushed-brass boutique salon logo plaque (x=21..26, y=20..22)
    c.rect(21, 20, 26, 22, yel[4])
    c.hline(21, 25, 20, yel[5])
    c.hline(21, 26, 22, yel[2])
    c.hline(22, 25, 21, white[6])

    # Recessed brushed-brass toe-kick plinth (y=27)
    c.hline(4, 43, 27, yel[3])
    c.hline(5, 28, 27, yel[4])

    # --- Props on the 7px Terrazzo Countertop ---
    # 1) Left: Sculptural ceramic vase + soft fluffy pampas grass plumes (x=5..13, y=1..13)
    # Plump feathery pampas plumes
    c.rect(6, 3, 7, 5, straw[5])
    c.p(5, 3, cream[6])
    c.p(6, 2, cream[6])
    c.rect(8, 1, 10, 5, cream[6])
    c.p(9, 1, white[6])
    c.vline(10, 2, 5, straw[4])
    c.rect(11, 3, 12, 5, straw[5])
    c.p(12, 2, cream[5])
    c.p(8, 6, straw[3])
    c.p(10, 6, straw[3])
    # Ribbed ceramic vase (x=7..11, y=7..13)
    c.box_outline(7, 7, 11, 13, kinari[1])
    c.rect(8, 8, 10, 12, kinari[4])
    c.vline(8, 8, 12, white[6])
    c.hline(8, 10, 7, kinari[5])

    # 2) Center: Angled dark-slate booking tablet on brass stand + card reader (x=18..31, y=4..12)
    c.rect(21, 11, 24, 12, yel[4])
    c.box_outline(18, 4, 27, 10, kuro[0])
    c.rect(19, 5, 26, 9, white[6])
    c.hline(19, 26, 5, kuro[2])
    c.hline(19, 21, 7, pink[4])
    c.hline(23, 25, 7, teal[4])
    c.hline(19, 21, 8, blue[4])
    c.hline(23, 26, 8, yel[4])
    c.rect(29, 9, 31, 12, kuro[1])
    c.p(30, 10, cw[4])
    c.p(30, 11, green[4])

    # 3) Right: Open leather hair-style lookbook & brass business-card holder (x=33..42, y=6..13)
    c.rect(33, 9, 39, 13, cha[3])
    c.rect(34, 9, 35, 12, white[6])
    c.rect(37, 9, 38, 12, white[5])
    c.p(34, 10, cha[4])
    c.p(37, 11, pink[4])
    c.rect(40, 8, 42, 10, yel[4])
    c.hline(40, 42, 10, yel[2])
    c.rect(40, 6, 42, 8, white[6])
    c.p(41, 7, kinari[2])

    return c.im


# ---------------------------------------------------------------------------
# 10. mo2k-c17-salon-waiting-bn (3x2 = 48x32, Class A)
# Soft blush-cream hair-salon waiting sofa paired with a slim brass magazine
# rack holding glossy fashion lookbooks
# ---------------------------------------------------------------------------
def gen_salon_waiting_bn() -> Image.Image:
    c = Canvas(3, 2)  # 48x32
    kinari = R["kinari"]
    cream = R["cream"]
    white = R["white"]
    pink = R["pink"]
    yel = R["yellow"]
    wood = R["wood"]
    red = R["red"]
    blue = R["blue"]
    teal = R["teal"]

    c.shadow_rect(3, 26, 35, 29)
    c.shadow_rect(36, 26, 46, 29)

    # --- Left-Center: Soft Blush-Cream Bouclé Waiting Sofa (x=2..34, y=5..28) ---
    for lx in (4, 18, 31):
        c.vline(lx, 25, 28, yel[4])
        c.vline(lx + 1, 25, 28, yel[2])

    # Rounded upholstered backrest (x=3..33, y=5..14): 5px deep 3/4 top roll (y=5..9) + front cushion (y=10..14)
    c.hline(5, 31, 5, kinari[0])
    c.p(4, 6, kinari[0])
    c.p(32, 6, kinari[0])
    c.vline(3, 7, 14, kinari[0])
    c.vline(33, 7, 14, kinari[0])
    c.rect(4, 7, 32, 9, kinari[4])
    c.hline(5, 31, 6, kinari[5])
    c.hline(6, 24, 6, white[5])
    c.rect(4, 10, 32, 14, kinari[3])
    c.hline(4, 32, 10, kinari[4])
    c.vline(18, 7, 14, kinari[2])

    # Deep 2-cushion bench seat (x=6..30, y=14..24): 6px 3/4 horizontal seat top (y=14..19) + 1px welt + 4px front
    c.box_outline(6, 14, 30, 24, kinari[0])
    c.rect(7, 15, 29, 19, kinari[4])
    c.hline(7, 29, 14, kinari[2])    # deep tuck crease under backrest
    c.vline(18, 14, 23, kinari[2])   # twin-cushion divide
    c.vline(19, 15, 19, kinari[5])
    c.hline(7, 29, 20, kinari[5])    # 1px bright front piping welt
    c.hline(8, 17, 20, white[5])
    c.rect(7, 21, 29, 23, kinari[2])
    c.hline(7, 29, 21, kinari[3])
    c.p(17, 23, kinari[1])
    c.p(19, 23, kinari[1])

    # Two boutique accent throw pillows nestled in corners
    c.box_outline(7, 9, 12, 15, pink[1])
    c.p(7, 9, kinari[3])
    c.p(12, 9, kinari[3])
    c.hline(8, 11, 9, pink[1])
    c.rect(8, 10, 11, 14, pink[4])
    c.hline(8, 10, 10, pink[5])
    c.p(11, 14, pink[3])

    c.box_outline(24, 9, 29, 15, kinari[1])
    c.p(24, 9, kinari[3])
    c.p(29, 9, kinari[3])
    c.hline(25, 28, 9, kinari[1])
    c.rect(25, 10, 28, 14, cream[5])
    c.hline(25, 27, 10, cream[6])

    # Plump rounded wrap-around armrests (x=2..6 and x=30..34, y=10..24) — 5px 3/4 top pad + front bolster
    for ax0, ax1, is_left in ((2, 6, True), (30, 34, False)):
        c.hline(ax0 + 1, ax1 - 1, 10, kinari[0])
        c.vline(ax0, 11, 23, kinari[0])
        c.vline(ax1, 11, 23, kinari[0])
        c.hline(ax0 + 1, ax1 - 1, 24, kinari[0])
        c.rect(ax0 + 1, 11, ax1 - 1, 14, kinari[5] if is_left else kinari[4])
        c.hline(ax0 + 1, ax1 - 1, 11, white[5] if is_left else kinari[5])
        c.hline(ax0 + 1, ax1 - 1, 15, white[5] if is_left else kinari[5])
        c.rect(ax0 + 1, 16, ax1 - 1, 23, kinari[3] if is_left else kinari[2])
        c.vline(ax0 + 1, 16, 23, kinari[4] if is_left else kinari[3])

    # --- Right: Slim Brushed-Brass Magazine & Fashion Lookbook Rack (x=36..45, y=8..28) ---
    c.vline(37, 25, 26, yel[2])
    c.vline(44, 25, 26, yel[2])
    c.box_outline(36, 8, 45, 25, wood[1])
    c.rect(37, 9, 44, 11, yel[4])
    c.hline(37, 43, 9, yel[5])
    c.vline(36, 9, 28, yel[4])
    c.vline(45, 9, 28, yel[2])

    # Tier 1 glossy fashion lookbooks (y=11..17): Coral-red & Sky-blue covers
    c.rect(37, 11, 40, 16, red[4])
    c.hline(37, 40, 11, white[6])
    c.p(38, 13, cream[5])
    c.rect(41, 11, 44, 16, blue[4])
    c.hline(41, 44, 11, cream[6])
    c.p(42, 13, white[5])
    c.hline(36, 45, 16, yel[5])
    c.hline(37, 44, 17, wood[1])

    # Tier 2 glossy beauty magazines (y=18..24): Mint-teal & Blush-pink covers
    c.rect(37, 18, 40, 23, teal[4])
    c.hline(37, 40, 18, white[6])
    c.p(38, 20, yel[5])
    c.rect(41, 18, 44, 23, pink[4])
    c.hline(41, 44, 18, white[6])
    c.p(42, 20, cream[6])
    c.hline(36, 45, 23, yel[5])
    c.hline(37, 44, 24, yel[3])

    c.p(36, 28, wood[1])
    c.p(45, 28, wood[1])

    return c.im


GENERATORS: dict[str, Callable[[], Image.Image]] = {
    "mo2k-c17-salon-mirror-stn": gen_salon_mirror_stn,
    "mo2k-c17-shampoo-bed": gen_shampoo_bed,
    "mo2k-c17-barber-chair-cl": gen_barber_chair_cl,
    "mo2k-c17-barber-pole-sp": gen_barber_pole_sp,
    "mo2k-c17-perm-steamer": gen_perm_steamer,
    "mo2k-c17-salon-trolley": gen_salon_trolley,
    "mo2k-c17-color-bar-shelf": gen_color_bar_shelf,
    "mo2k-c17-towel-steamer-sb": gen_towel_steamer_sb,
    "mo2k-c17-salon-reception": gen_salon_reception,
    "mo2k-c17-salon-waiting-bn": gen_salon_waiting_bn,
}


def build_preview_4x(items: list[dict], written: dict[str, Image.Image]) -> None:
    cols = 5
    rows = (len(items) + cols - 1) // cols
    cell_w, cell_h = 236, 244
    header_h = 40
    canvas = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(canvas)
    draw.text(
        (14, 12),
        "Modern Objects 2000 - c17_b01 (Hair Salon & Barbershop 10) | 4x Nearest QA Sheet | Locked: fable-city.json",
        fill=(235, 240, 250, 255),
    )

    for idx, it in enumerate(items):
        c_idx, r_idx = idx % cols, idx // cols
        x0 = c_idx * cell_w
        y0 = header_h + r_idx * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(38, 43, 56, 255),
            outline=(72, 82, 104, 255),
        )
        sid = it["id"]
        fc = it["formClass"]
        tw, th = it["w"], it["h"]
        im = written[sid]
        draw.text((x0 + 12, y0 + 11), f"{idx + 1}. {sid}", fill=(238, 242, 252, 255))
        badge_col = (110, 220, 165, 255) if fc == "A" else (130, 195, 255, 255)
        draw.text(
            (x0 + 12, y0 + 26),
            f"{tw}x{th} ({im.width}x{im.height}px)  [Class {fc}]",
            fill=badge_col,
        )

        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 44, x0 + cell_w - 12, y0 + cell_h - 12
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(52, 57, 72, 255), outline=(64, 72, 90, 255))

        up = im.resize((im.width * 4, im.height * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - up.width) // 2
        py = sy0 + ((sy1 - sy0) - up.height) // 2
        for gx in range(0, up.width + 1, 64):
            draw.line([(px + gx, py), (px + gx, py + up.height)], fill=(66, 73, 92, 255))
        for gy in range(0, up.height + 1, 64):
            draw.line([(px, py + gy), (px + up.width, py + gy)], fill=(66, 73, 92, 255))
        canvas.alpha_composite(up, (px, py))

    canvas.save(PREVIEW_PATH)


def main() -> None:
    catalog = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch = catalog["batches"]["c17_b01"]
    items = batch["items"]
    PIECES_DIR.mkdir(parents=True, exist_ok=True)

    written: dict[str, Image.Image] = {}
    for it in items:
        sid = it["id"]
        tw, th = int(it["w"]), int(it["h"])
        gen_fn = GENERATORS[sid]
        im = gen_fn()
        assert im.size == (tw * 16, th * 16), f"{sid}: expected {tw*16}x{th*16}, got {im.size}"
        out_p = PIECES_DIR / f"{sid}.png"
        im.save(out_p)
        written[sid] = im
        print(f"Wrote {out_p.relative_to(ROOT)} ({im.width}x{im.height})")

    build_preview_4x(items, written)
    print(f"Wrote {PREVIEW_PATH.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
