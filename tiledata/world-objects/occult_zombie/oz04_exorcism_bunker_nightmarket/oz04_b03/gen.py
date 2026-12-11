#!/usr/bin/env python3
"""1-Pass pixel-art generator for OZ04 batch oz04_b03.

World: occult_zombie / Pack: oz04_exorcism_bunker_nightmarket / Batch: oz04_b03
Title: 심야 한국 골목 포장마차·공중전화·자판기·간판·골목소품 (10)
Palette: harness/object-gen-v2/palettes/occult-zombie.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic nocturnal Seoul alley RPG top-down (moody night top-left moonlight + warm pojangmacha/neon/fluorescent glow)
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
HARNESS_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "occult-zombie.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in ramp {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA | None) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def frame(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA | None) -> None:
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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            yc = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[j] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[j + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
        if x1 is None:
            x1 = self.w - 1
        if y1 is None:
            y1 = self.h - 1
        snap = self.buf[:, :, 3].copy()
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                if snap[y, x] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and snap[ny, nx] == 255:
                            self.buf[y, x] = col
                            break

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. oz-w04-aly-poj (4x3 = 64x48px, formClass C)
# 주황 천막 아래 김 나는 한국 심야 어묵 포장마차
# Iconic glowing warm-orange tarp Korean late-night pojangmacha street-food cart
# with steaming skewers and stools.
# ---------------------------------------------------------------------------
def make_aly_poj() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    aka = R["aka"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    gls = R["glass"]
    blu = R["blue"]
    grn = R["green"]
    wht = R["white"]
    cwh = R["coolwhite"]
    wod = R["wood"]
    ced = R["cedar"]

    # Left & Right Translucent Vinyl & Orange-Tarp Side Walls of Tent (x=7..56, y=13..38)
    c.rect(8, 13, 14, 37, aka[3])
    c.rect(9, 16, 13, 25, gls[3])   # clear vinyl side window pane (left)
    c.vline(11, 16, 25, aka[4])
    c.rect(49, 13, 55, 37, aka[2])
    c.rect(50, 16, 54, 25, gls[2])  # clear vinyl side window pane (right)
    c.vline(52, 16, 25, aka[3])

    # Warmly-Lit Open Pojangmacha Interior Backdrop (x=14..49, y=14..26)
    c.rect(14, 14, 49, 25, cha[3])
    c.rect(15, 15, 48, 22, aka[4])
    # Hanging Korean wooden menu plaques along back tarp (어묵 · 떡볶이 · 소주)
    for mx in (18, 23, 39, 44):
        c.rect(mx, 16, mx + 3, 20, ced[5])
        c.vline(mx + 1, 17, 19, wod[1])
    # Galvanized tent ridge poles inside
    c.vline(14, 14, 26, stl[4])
    c.vline(49, 14, 26, stl[3])

    # 3/4 Pitched Warm-Orange Tarpaulin Canopy Roof (x=6..57, y=2..16)
    # Upper flat ridge crown (x=14..49, y=2..4)
    c.rect(14, 2, 49, 4, aka[5])
    c.hline(14, 49, 2, aka[6])
    # Front-sloping 3/4 tarpaulin roof plane (trapezoid widening from y=4 to y=13)
    c.poly([(13, 4), (50, 4), (57, 13), (6, 13)], aka[4])
    c.poly([(14, 5), (49, 5), (54, 12), (9, 12)], aka[5])
    # Tarp panel heat-welded vertical seams & top-left highlight ribs
    for sx_top, sx_bot in ((17, 12), (24, 21), (32, 32), (40, 43), (47, 52)):
        c.line(sx_top, 4, sx_bot, 13, aka[3])
        c.line(sx_top + 1, 5, sx_bot + 1, 12, aka[6])
    # Rolled-up clear vinyl front curtain bundle + scalloped orange awning valance (y=13..16)
    c.hline(6, 57, 13, gls[5])
    c.rect(6, 14, 57, 15, aka[3])
    for vx in range(7, 57, 4):
        c.hline(vx, vx + 2, 16, aka[4] if vx < 36 else aka[3])

    # Stainless-Steel Street-Food Cooking Counter & Wooden Drink Bar (x=12..51, y=24..30)
    c.rect(11, 25, 52, 29, ced[4])   # wooden front customer bar shelf
    c.hline(11, 52, 25, ced[6])
    c.rect(14, 23, 49, 26, stl[4])   # recessed stainless cooking deck
    c.hline(14, 49, 23, stl[6])

    # 1) Left Vat: Steaming Partitioned Stainless Eomuk (Fishcake Skewer) Broth Pot (x=16..27, y=22..26)
    c.rect(16, 22, 27, 25, stl[5])
    c.rect(17, 23, 26, 24, cha[5])   # golden dashi broth
    c.vline(21, 22, 25, stl[3])      # vat divider
    for kx in (18, 20, 23, 25):
        c.vline(kx, 20, 23, yel[5])  # wooden fishcake skewers jutting out!

    # 2) Center Pan: Bubbling Red Tteokbokki Griddle (떡볶이 철판: x=29..38, y=23..25)
    c.rect(29, 23, 38, 25, kur[2])
    c.rect(30, 23, 37, 24, red[3])
    c.px(32, 23, aka[6])
    c.px(35, 24, aka[7])

    # 3) Right Counter: Green Soju Bottles & Stacked White Melamine Bowls (x=40..48, y=20..26)
    for bx in (41, 44):
        c.rect(bx, 21, bx + 1, 25, grn[3])
        c.px(bx, 20, grn[5])
        c.px(bx, 23, wht[5])
    c.rect(46, 23, 48, 25, cwh[5])
    c.hline(46, 48, 23, wht[6])

    # Lower Pushcart Body, Spoked Cart Wheels & Chained LPG Gas Cylinder (y=29..41)
    c.rect(13, 30, 50, 39, aka[2])   # lower orange tarp skirt covering cart storage
    for fx in range(16, 50, 5):
        c.vline(fx, 30, 38, mpl[1])
    c.hline(13, 50, 30, stl[3])
    # Left & Right Large Spoked Pushcart Wheels (x=9..14, x=49..54, y=33..41)
    for wx in (11.5, 51.5):
        c.ellipse(wx, 37.5, 3.0, 3.8, kur[1])
        c.ellipse(wx, 37.5, 1.8, 2.4, stl[4])
        c.px(int(wx), 37, stl[6])
    # Grey-Blue 20kg LPG Propane Tank Chained on Far Left (x=3..7, y=28..40)
    c.rect(3, 31, 7, 40, stl[3])
    c.vline(4, 31, 40, stl[5])
    c.rect(4, 28, 6, 30, stl[4])
    c.px(5, 28, cha[6])              # brass gas valve
    c.line(6, 29, 13, 27, org[3])    # orange gas hose into cart

    # Three Iconic Korean Plastic Stools Lined Up in Front of Bar (x=17..22, 29..34, 41..46, y=34..43)
    for sx, s_ramp in ((17, red), (29, blu), (41, red)):
        # 3/4 plastic stool seat top
        c.rect(sx, 34, sx + 5, 36, s_ramp[3])
        c.hline(sx + 1, sx + 4, 34, s_ramp[4])
        c.px(sx + 2, 35, kur[1])     # center finger-hole cutout
        # 4 flared plastic stool legs
        c.vline(sx, 37, 43, s_ramp[2])
        c.vline(sx + 1, 37, 41, s_ramp[1])
        c.vline(sx + 4, 37, 41, s_ramp[1])
        c.vline(sx + 5, 37, 43, s_ramp[2])

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 58, 43, 45, ink[0])

    # POST-OUTLINE WARM POJANGMACHA LIGHTBULB GLOW & RISING EOMUK BROTH STEAM!
    # Bare warm incandescent bulb glowing under center awning (x=30..33, y=16..18)
    c.rect(30, 16, 33, 18, aka[6])
    c.rect(31, 16, 32, 17, yel[5])
    c.px(31, 17, wht[6])
    # Warm golden light wash across underside of awning & tarp ridge
    c.hline(24, 39, 15, aka[7])
    c.hline(27, 36, 11, aka[6])
    # Ethereal white steam wisps rising from the hot eomuk broth vat
    for stx, sty, scol in (
        (19, 18, cwh[5]), (20, 17, wht[6]), (19, 15, cwh[4]),
        (24, 18, cwh[4]), (23, 16, cwh[5]),
    ):
        c.px(stx, sty, scol)

    return c


# ---------------------------------------------------------------------------
# 2. oz-w04-aly-tel (2x3 = 32x48px, formClass B)
# 형광등 깜빡이는 낡은 유리 공중전화 부스
# Weathered teal-and-glass Korean street payphone booth illuminated by a flickering
# cool-white interior light.
# ---------------------------------------------------------------------------
def make_aly_tel() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    tel = R["teal"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    wht = R["white"]
    brk = R["brick"]
    cha = R["cha"]

    # Concrete Floor Pad Foundation (x=5..26, y=42..44)
    c.rect(5, 42, 26, 44, stl[2])
    c.hline(5, 26, 42, stl[4])

    # 3/4 Sloped Weathered Teal-Metal Booth Roof Cap & Header Sign Band (x=5..26, y=3..11)
    c.poly([(7, 3), (24, 3), (26, 7), (5, 7)], tel[3])
    c.hline(7, 24, 3, tel[4])
    c.rect(5, 7, 26, 11, tel[2])
    # Illuminated Front Header Sign Strip ("공중전화" blue-white backlit bar: x=9..24, y=8..10)
    c.rect(9, 8, 24, 10, cwh[4])
    for gx in (11, 14, 18, 21):
        c.px(gx, 9, tel[2])

    # Booth Structural Frame: Left 3/4 Side Wall (x=5..9, y=11..41) + Front Door Frame (x=9..26, y=11..41)
    c.rect(5, 11, 26, 41, tel[1])
    # Left 3/4 glass side pane (x=6..8, y=12..36)
    c.rect(6, 12, 8, 36, gls[3])
    c.vline(6, 12, 36, gls[4])
    # Front Illuminated Glass Door & Interior Chamber (x=10..24, y=12..36)
    c.rect(10, 12, 24, 36, gls[4])
    c.rect(11, 12, 23, 24, gls[5])  # brighter upper chamber under ceiling lamp

    # Interior Stainless Payphone Unit Visible Behind the Glass! (x=13..20, y=17..30)
    c.rect(14, 17, 20, 26, stl[3])
    c.vline(14, 17, 26, stl[5])
    c.rect(16, 19, 19, 21, gls[6])   # tiny LCD screen & keypad
    c.rect(16, 22, 18, 24, stl[2])
    # Black handset hanging on left hook + dangling armored cord loop
    c.vline(13, 19, 24, kur[1])
    c.hline(13, 14, 19, kur[2])
    c.line(13, 24, 15, 28, kur[1])
    # Interior stainless directory shelf at y=27
    c.hline(11, 23, 27, stl[4])

    # Exterior Teal Aluminum Mullions, Door Handle & Scuffed Lower Kickplate (y=25..41)
    c.vline(9, 11, 41, stl[4])       # front-left corner post highlight
    c.vline(25, 11, 41, tel[2])      # front-right corner post
    c.hline(6, 25, 25, tel[2])       # horizontal mid-rail across glass
    c.hline(10, 24, 26, stl[3])
    c.vline(23, 22, 27, stl[5])      # vertical chrome door pull handle
    # Scuffed & rusted lower stainless/teal kickplate (y=37..41) + faded yellow flyer scrap
    c.rect(6, 37, 25, 41, stl[2])
    c.hline(10, 24, 37, stl[4])
    c.px(12, 40, brk[2])
    c.px(21, 39, brk[1])
    c.rect(19, 28, 21, 31, cha[6])   # pasted flyer on glass

    c.outline_silhouette(ink[0])
    c.shadow_under(5, 26, 45, 46, ink[0])

    # POST-OUTLINE FLICKERING COOL-WHITE FLUORESCENT TUBE & GLASS GLINTS
    c.hline(12, 22, 12, wht[6])
    c.hline(13, 21, 13, cwh[5])
    c.hline(11, 23, 9, wht[6])       # backlit header tube hotspot
    c.line(11, 16, 14, 13, wht[6])   # crisp diagonal glass reflection streak
    c.line(11, 32, 15, 28, gls[6])

    return c


# ---------------------------------------------------------------------------
# 3. oz-w04-aly-vnd (2x3 = 32x48px, formClass B)
# 밤골목 밝히는 찌그러진 캔커피·음료 자판기
# Weathered Korean street beverage vending machine glowing eerie pale-blue
# fluorescent display light.
# ---------------------------------------------------------------------------
def make_aly_vnd() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    til = R["tile"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]
    grn = R["green"]
    cha = R["cha"]
    yel = R["yellow"]
    brk = R["brick"]

    # 3/4 Vending Machine Steel Cabinet (x=4..27, y=3..44)
    # 1) 3/4 Top Roof Slab (x=4..27, y=3..7)
    c.poly([(4, 6), (8, 3), (27, 3), (27, 7), (4, 7)], til[3])
    c.hline(8, 26, 3, til[5])
    c.hline(5, 26, 7, til[6])
    c.px(19, 5, brk[2])              # weathered rooftop rust spot

    # 2) Left 3/4 Recessed Side Panel (x=4..7, y=7..43)
    c.rect(4, 7, 7, 43, til[1])
    c.vline(4, 7, 43, til[3])
    c.rect(5, 31, 6, 37, stl[1])     # side louver vent

    # 3) Main Front Cabinet Face (x=8..27, y=8..44)
    c.rect(8, 8, 27, 44, cwh[2])
    c.vline(8, 8, 44, cwh[4])
    c.vline(27, 8, 44, til[2])
    # Blue Korean beverage stripe graphic along lower-left front face + dent/rust scratch
    c.rect(9, 26, 18, 32, blu[2])
    c.hline(9, 18, 26, blu[4])
    c.line(11, 29, 16, 27, cwh[5])
    c.px(25, 34, brk[2])
    c.px(25, 35, brk[1])

    # Upper Recessed Pale-Blue Fluorescent Sample Showcase Window (x=10..25, y=10..24)
    c.frame(9, 9, 26, 25, stl[1])
    c.rect(10, 10, 25, 24, gls[4])
    # Two Shelves of Miniature Canned Coffee & Soda Samples (y=12..16 & y=18..22)
    can_rows = [
        (12, [red[3], cha[4], blu[3], grn[3], cha[6]]),
        (18, [blu[4], red[2], yel[4], cha[3], grn[4]]),
    ]
    for ry, cols_row in can_rows:
        for idx_c, ccol in enumerate(cols_row):
            cx_can = 11 + idx_c * 3
            c.rect(cx_can, ry, cx_can + 1, ry + 2, ccol)
            c.px(cx_can, ry, wht[5])
        c.hline(10, 25, ry + 3, stl[3])  # sample shelf rail

    # Right Coin/Bill Acceptor Control Column (x=20..25, y=26..33)
    c.rect(20, 26, 25, 33, kur[2])
    c.hline(21, 23, 29, stl[4])      # bill slot
    c.px(24, 29, stl[5])             # coin slot
    c.rect(21, 31, 23, 32, kur[0])   # coin return cup

    # Lower Dark Recessed Can Delivery Chute Flap ("꺼내는 곳": x=10..24, y=35..41)
    c.rect(10, 35, 24, 41, kur[1])
    c.hline(10, 24, 35, stl[2])
    c.rect(11, 36, 23, 39, kur[0])
    c.hline(12, 22, 37, stl[3])      # push flap bar
    # Rubber leveling feet at y=44
    c.rect(8, 43, 27, 44, stl[1])

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 27, 45, 46, ink[0])

    # POST-OUTLINE EERIE PALE-BLUE FLUORESCENT DISPLAY GLOW & HOT/COLD BUTTON LEDS!
    c.hline(11, 24, 10, wht[6])      # top fluorescent tube inside showcase
    c.hline(11, 24, 11, gls[6])
    c.hline(11, 24, 17, gls[5])
    # Hot (crimson red) & Cold (pale cyan) selection button LEDs under each drink row!
    for idx_b in range(5):
        bx = 11 + idx_b * 3
        c.px(bx, 16, red[4] if idx_b < 2 else gls[6])
        c.px(bx, 22, gls[6] if idx_b != 3 else red[4])
    # Red 7-segment price LED on coin panel
    c.hline(21, 23, 27, red[4])

    return c


# ---------------------------------------------------------------------------
# 4. oz-w04-aly-tbl (2x2 = 32x32px, formClass B)
# 파란 플라스틱 의자·소주병 놓인 골목 야외 간이탁자
# Round folding stainless alley table surrounded by red-and-blue plastic stools
# and green glass bottles.
# ---------------------------------------------------------------------------
def make_aly_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    blu = R["blue"]
    red = R["red"]
    grn = R["green"]
    cha = R["cha"]
    aka = R["aka"]

    def plastic_stool(sx: int, sy: int, ramp: list[RGBA]) -> None:
        """Draw a molded Korean stacking plastic alley stool at (sx..sx+5, sy..sy+8)."""
        c.rect(sx, sy, sx + 5, sy + 2, ramp[3])
        c.hline(sx + 1, sx + 4, sy, ramp[4])
        c.px(sx + 2, sy + 1, kur[1])  # center grip hole
        c.vline(sx, sy + 3, sy + 8, ramp[2])
        c.vline(sx + 1, sy + 3, sy + 6, ramp[1])
        c.vline(sx + 4, sy + 3, sy + 6, ramp[1])
        c.vline(sx + 5, sy + 3, sy + 8, ramp[2])

    # Rear-Left Blue Stool & Rear-Right Red Stool tucked behind table (y=6..15)
    plastic_stool(3, 7, blu)
    plastic_stool(23, 7, red)

    # Folding Tubular Steel X-Legs Under Round Table (x=10..21, y=17..26)
    c.line(11, 17, 14, 26, stl[3])
    c.line(20, 17, 17, 26, stl[2])
    c.line(11, 25, 19, 18, stl[4])
    c.vline(10, 17, 25, stl[4])
    c.vline(21, 17, 25, stl[2])

    # 3/4 Circular Brushed-Stainless Folding Alley Tabletop (cx=15.5, cy=13.5, rx=8.5, ry=5.2)
    c.ellipse(15.5, 14.3, 8.6, 5.2, stl[2])   # 1px rolled steel rim thickness
    c.ellipse(15.5, 13.4, 8.5, 5.0, stl[4])
    c.ellipse(14.8, 12.8, 6.5, 3.6, stl[5])
    # Brushed stainless diagonal reflection band across tabletop
    c.line(10, 15, 19, 10, stl[6])
    c.line(11, 15, 20, 10, cwh[5])

    # Green Glass Soju Bottles, Shot Glasses & Anju Plate on Tabletop!
    # Two upright green soju bottles (x=12..13, y=7..12 and x=15..16, y=8..13)
    for bx, by in ((12, 7), (15, 8)):
        c.rect(bx, by + 2, bx + 1, by + 5, grn[3])
        c.px(bx, by + 2, grn[4])
        c.px(bx, by + 3, wht[5])     # white soju label
        c.vline(bx, by, by + 1, grn[4])
        c.px(bx, by, red[3])         # red bottle cap
    # Tipped empty green soju bottle lying horizontally on right side (x=18..21, y=13..14)
    c.hline(18, 21, 13, grn[4])
    c.px(19, 13, wht[5])
    # Tiny clear soju shot glasses & snack plate
    c.px(10, 13, wht[6])
    c.px(17, 15, wht[6])
    c.rect(12, 14, 15, 16, stl[6])
    c.hline(13, 14, 15, aka[5])      # spicy snack on dish

    # Foreground Front-Left Blue Plastic Stool overlapping lower-left (x=4..9, y=19..27)
    plastic_stool(4, 19, blu)

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 28, 28, 29, ink[0])

    # Post-outline glass & stainless specular glints
    c.px(12, 9, grn[5])
    c.px(15, 10, grn[5])
    c.px(14, 11, wht[6])

    return c


# ---------------------------------------------------------------------------
# 5. oz-w04-aly-lmp (2x5 = 32x80px, formClass C)
# 전선 얽히고 전단지 덕지덕지 붙은 콘크리트 전봇대
# Weathered gray concrete Korean utility pole plastered with faded flyers and
# glowing amber streetlamp.
# ---------------------------------------------------------------------------
def make_aly_lmp() -> Canvas:
    c = Canvas(2, 5)  # 32x80
    ink = R["ink"]
    kur = R["kuro"]
    con = R["concrete"]
    stl = R["steel"]
    gls = R["glass"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]
    wht = R["white"]
    cwh = R["coolwhite"]
    pnk = R["pink"]
    blu = R["blue"]

    # Cracked Asphalt Collar Base at Foot of Pole (x=8..19, y=73..76)
    c.ellipse(13.5, 75.0, 6.2, 2.2, con[1])
    c.hline(10, 17, 74, con[2])

    # Tall Tapered Cylindrical Gray Concrete Utility Pole Trunk (x=11..16, y=3..75)
    for y in range(3, 75):
        # Slight taper: 4px wide at apex (x=12..15), 6px wide below y=26 (x=11..16)
        xl = 12 if y < 26 else 11
        xr = 15 if y < 26 else 16
        for x in range(xl, xr + 1):
            if x == xl:
                col = con[4]
            elif x == xl + 1:
                col = con[3]
            elif x < xr:
                col = con[2]
            else:
                col = con[1]
            c.px(x, y, col)
    # Concrete cylindrical cap top & horizontal mold ring seams
    c.hline(12, 15, 3, con[5])
    for sy in (14, 26, 38, 50, 62):
        c.hline(11 if sy >= 26 else 12, 16 if sy >= 26 else 15, sy, con[1])
    # Alternating steel lineman climbing pegs jutting left & right
    for py in range(18, 52, 6):
        if (py // 6) % 2 == 0:
            c.hline(9, 10, py, stl[3])
        else:
            c.hline(17, 18, py, stl[2])

    # Upper Steel Crossarm & Ceramic Power Insulators (x=4..23, y=7..10)
    c.rect(4, 8, 23, 9, stl[3])
    c.hline(4, 23, 8, stl[5])
    for ix in (5, 9, 18, 22):
        c.rect(ix, 6, ix + 1, 7, gls[5])
    # Diagonal steel crossarm brace
    c.line(8, 9, 12, 13, stl[2])
    c.line(19, 9, 15, 13, stl[2])

    # Pole-Mounted Cylindrical Gray Transformer Canister on Left (변압기: x=5..10, y=14..23)
    c.rect(5, 15, 10, 23, stl[3])
    c.vline(5, 15, 23, stl[5])
    c.vline(6, 15, 23, stl[4])
    c.hline(5, 10, 14, stl[5])
    c.px(6, 13, cha[4])              # high-voltage bushing
    c.px(9, 13, cha[4])

    # Tangled Loops of Black Overhead Telecom & Power Cables (x=7..19, y=24..31)
    c.frame(8, 25, 18, 29, kur[1])
    c.hline(9, 17, 26, kur[2])
    c.line(7, 23, 11, 28, kur[1])
    c.line(16, 27, 20, 31, kur[2])

    # Curved Galvanized-Steel Gooseneck Streetlamp Arm Extending Right (x=16..28, y=27..33)
    c.line(16, 30, 22, 27, stl[4])
    c.line(16, 31, 22, 28, stl[2])
    c.hline(22, 25, 27, stl[5])
    # Oval Cobra-Head Streetlamp Fixture Housing (x=22..29, y=28..31)
    c.rect(22, 28, 29, 30, stl[3])
    c.hline(23, 28, 28, stl[5])

    # Korean Blue Road-Name / Pole-ID Metal Plaque & Plastered Torn Flyers (y=36..55)
    c.rect(12, 35, 15, 38, blu[3])   # blue Korean address plate
    c.px(13, 36, wht[6])
    # Overlapping faded white, yellow & pink flyers plastered around mid-lower trunk
    c.rect(11, 41, 14, 45, cwh[5])
    c.hline(11, 13, 42, pnk[3])
    c.rect(13, 46, 16, 50, cha[7])
    c.hline(14, 15, 48, kur[2])
    c.rect(11, 51, 14, 54, pnk[4])

    # Diagonal Yellow-and-Black Korean Traffic Hazard Stripes Near Pole Base (y=57..68)
    for hy in range(57, 69):
        for hx in range(11, 17):
            stripe = ((hx + hy) // 2) % 2 == 0
            c.px(hx, hy, cha[6] if stripe else kur[1])
    # Abandoned tied black trash bag leaning against pole foot on right (x=16..21, y=70..75)
    c.rect(16, 71, 20, 75, kur[2])
    c.px(17, 70, kur[3])
    c.px(17, 72, kur[4])

    c.outline_silhouette(ink[0])
    c.shadow_under(7, 22, 76, 77, ink[0])

    # POST-OUTLINE GLOWING WARM-AMBER SODIUM STREETLAMP LENS & HALO
    c.hline(23, 28, 30, aka[6])
    c.hline(23, 28, 31, aka[7])
    c.hline(24, 27, 31, yel[5])
    c.px(25, 31, wht[6])
    c.hline(24, 27, 32, cha[7])

    return c


# ---------------------------------------------------------------------------
# 6. oz-w04-aly-bin (3x2 = 48x32px, formClass B)
# 종량제 봉투·폐박스 수북이 쌓인 심야 골목 쓰레기장
# Alleyway pile of tied translucent garbage bags, flattened cardboard boxes,
# and rusted plastic crates.
# ---------------------------------------------------------------------------
def make_aly_bin() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    ced = R["cedar"]
    cha = R["cha"]
    cwh = R["coolwhite"]
    wht = R["white"]
    gls = R["glass"]
    blu = R["blue"]
    grn = R["green"]
    red = R["red"]
    stl = R["steel"]
    brk = R["brick"]

    # 1) Back-Left: Stacked & Flattened Corrugated Cardboard Boxes Tied with Twine (x=4..19, y=8..24)
    # Bottom flat bundle
    c.poly([(4, 17), (18, 16), (19, 23), (4, 24)], ced[3])
    c.hline(4, 18, 17, cha[5])
    c.hline(4, 19, 20, ced[2])
    # Upper tilted cardboard box (3/4 top + front flaps)
    c.rect(6, 9, 17, 17, cha[4])
    c.hline(6, 17, 9, cha[6])
    c.hline(6, 17, 11, ced[3])
    c.vline(11, 9, 23, wht[5])       # white plastic bundling strap
    c.rect(8, 13, 10, 15, red[2])    # shipping sticker

    # 2) Back-Right: Weathered Blue Slotted Plastic Bottle Crate with Green Soju Bottles (x=29..42, y=10..24)
    c.rect(29, 12, 42, 24, blu[2])
    c.hline(29, 42, 12, blu[4])
    c.vline(29, 12, 24, blu[3])
    # Crate handhold slots & vertical ribs
    c.rect(33, 14, 37, 15, kur[1])
    for rx in (31, 35, 39):
        c.vline(rx, 17, 23, blu[1])
    # Empty green glass bottles poking out of top of crate
    for bx in (31, 34, 37, 40):
        c.vline(bx, 9, 12, grn[4])
        c.px(bx, 9, grn[5])

    # 3) Center & Foreground: Heap of Tied Korean Municipal Trash Bags (종량제 봉투: x=11..35, y=9..27)
    def trash_bag(cx: int, cy: int, rx: int, ry: int, is_dark: bool, tag_col: RGBA) -> None:
        if is_dark:
            c.ellipse(cx, cy, rx, ry, kur[1])
            c.ellipse(cx - 1, cy - 1, rx - 1, ry - 1, kur[2])
            c.px(cx - 2, cy - 2, kur[4])
            # Bunny-ear tied knot top
            c.px(cx - 1, cy - ry - 1, kur[3])
            c.px(cx + 1, cy - ry - 1, kur[2])
        else:
            c.ellipse(cx, cy, rx, ry, cwh[3])
            c.ellipse(cx - 1, cy - 1, rx - 1, ry - 1, cwh[4])
            c.hline(cx - 2, cx, cy - 2, wht[6])
            # Printed municipal district stripe across bag belly
            c.hline(cx - rx + 2, cx + rx - 2, cy + 1, tag_col)
            # Tied rabbit-ear plastic knot flaps at top!
            c.line(cx, cy - ry, cx - 2, cy - ry - 2, wht[6])
            c.line(cx, cy - ry, cx + 2, cy - ry - 2, cwh[5])

    # Rear tall white/cyan 50L municipal bag (cx=23, cy=16)
    trash_bag(23, 16, 6, 6, False, gls[4])
    # Mid-left dark black vinyl trash bag (cx=15, cy=21)
    trash_bag(15, 21, 5, 5, True, kur[2])
    # Foreground center-right white 20L municipal bag with red print (cx=25, cy=22)
    trash_bag(25, 22, 6, 5, False, red[3])
    # Foreground right smaller cyan municipal bag (cx=34, cy=23)
    trash_bag(34, 23, 4, 4, False, blu[4])

    # Rusted Tin Can & Crushed Soda Can on Far Left/Front (x=6..9, y=23..26)
    c.rect(7, 23, 9, 26, stl[4])
    c.px(7, 24, brk[3])
    c.hline(19, 20, 26, stl[5])

    c.outline_silhouette(ink[0])
    c.shadow_under(4, 43, 27, 29, ink[0])

    return c


# ---------------------------------------------------------------------------
# 7. oz-w04-aly-mtr (2x2 = 32x32px, formClass B — bike-side 2x2 scale)
# 배달통 달린 골목 주차 붉은 배달 오토바이
# Compact red Korean delivery scooter parked on kickstand with dented silver
# rear metal food box.
# ---------------------------------------------------------------------------
def make_aly_mtr() -> Canvas:
    c = Canvas(2, 2)  # 32x32 (bike-side facing left in 3/4 view)
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    red = R["red"]
    mpl = R["maple"]
    cha = R["cha"]
    yel = R["yellow"]
    wht = R["white"]
    gls = R["glass"]

    # Front & Rear Scooter Wheels (cx=7, cy=22 and cx=23, cy=22, r=4)
    for wx in (7.0, 23.0):
        c.ellipse(wx, 22.5, 3.8, 3.8, kur[1])
        c.ellipse(wx, 22.5, 2.0, 2.0, stl[4])
        c.px(int(wx), 22, stl[6])

    # Front Fork, Red Front Fender & Handlebar Cowl (x=4..12, y=6..21)
    c.hline(4, 9, 18, red[3])        # curved red front mudguard over wheel
    c.px(5, 19, red[2])
    c.line(7, 22, 10, 10, stl[4])    # telescopic front fork
    # Crimson leg-shield & front nose cowl (x=7..12, y=10..21)
    c.poly([(8, 10), (11, 10), (12, 20), (8, 18)], red[3])
    c.vline(9, 11, 18, red[4])
    # Handlebar cowl, headlamp & chrome mirror stalk (y=5..10)
    c.rect(7, 8, 11, 10, red[3])
    c.rect(6, 9, 7, 10, yel[5])      # headlamp lens
    c.px(8, 11, cha[6])              # amber turn blinker
    c.line(10, 8, 11, 5, stl[4])     # mirror stem
    c.rect(10, 4, 11, 5, gls[5])     # rearview mirror
    c.hline(10, 12, 8, kur[2])       # black rubber handgrip

    # Step-Through Underbone Frame, Black Saddle Seat & Red Rear Side Fairing (x=11..23, y=13..23)
    c.rect(11, 19, 17, 21, kur[2])   # step-through floorboard
    c.poly([(13, 16), (24, 15), (25, 19), (14, 21)], red[2])
    c.hline(14, 23, 16, red[3])
    # Black vinyl stepped scooter saddle (x=13..19, y=13..15)
    c.rect(13, 13, 19, 15, kur[2])
    c.hline(14, 18, 13, kur[4])
    # Silver engine crank cover, horizontal chrome muffler pipe & parked kickstand!
    c.rect(14, 20, 18, 23, stl[3])
    c.px(15, 21, stl[5])
    c.hline(17, 27, 22, stl[5])      # gleaming chrome exhaust pipe
    c.hline(18, 27, 23, stl[3])
    c.line(15, 23, 13, 27, stl[3])   # deployed kickstand holding bike upright!

    # Iconic Dented Silver Korean Metal Delivery Box on Rear Rack (철가방 배달통: x=19..28, y=6..15)
    # 3/4 Top hinged aluminum lid (y=6..8) + front/side ribbed metal box (y=9..15)
    c.rect(19, 6, 28, 15, stl[4])
    c.rect(19, 6, 28, 8, stl[5])
    c.hline(19, 28, 6, stl[6])
    c.vline(19, 6, 15, stl[5])
    c.vline(28, 7, 15, stl[2])
    # Ribbed horizontal reinforcement beads, dented shadow & red restaurant sticker ("신속배달")
    c.hline(20, 27, 9, stl[2])
    c.hline(20, 27, 12, stl[3])
    c.px(25, 11, stl[1])             # small alley dent
    c.rect(21, 10, 25, 11, red[3])   # red phone/logo decal on delivery box
    c.px(28, 17, red[4])             # rear red taillight

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 28, 27, 28, ink[0])

    # Post-outline headlamp & chrome delivery box specular glints
    c.px(6, 9, wht[6])
    c.px(20, 6, wht[6])

    return c


# ---------------------------------------------------------------------------
# 8. oz-w04-aly-ac (2x2 = 32x32px, formClass B)
# 녹슨 철제 거치대 위 2단 벽걸이 에어컨 실외기
# Stacked weathered cream-gray apartment AC condenser boxes mounted on rusted
# alley steel brackets.
# ---------------------------------------------------------------------------
def make_aly_ac() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    crm = R["cream"]
    kin = R["kinari"]
    brk = R["brick"]
    cha = R["cha"]
    blu = R["blue"]
    red = R["red"]

    def ac_unit(y_top: int, show_top_plane: bool) -> None:
        """Draw one weathered cream-gray Korean AC outdoor condenser box (x=4..23)."""
        if show_top_plane:
            # 3/4 sheet-metal top lid (3px deep)
            c.poly([(4, y_top + 2), (7, y_top), (24, y_top), (23, y_top + 2)], crm[4])
            c.hline(7, 24, y_top, crm[5])
            c.px(16, y_top + 1, brk[2])  # rust drip stain on top lid
            y_face = y_top + 3
        else:
            y_face = y_top + 1
            c.hline(4, 23, y_top, kin[2])

        y_bot = y_face + 8
        c.rect(4, y_face, 23, y_bot, crm[3])
        c.vline(4, y_face, y_bot, crm[4])
        c.vline(23, y_face, y_bot, kin[1])
        c.hline(4, 23, y_bot, kin[1])

        # Left Circular Dark Fan Shroud & 3-Blade Condenser Fan + Wire Mesh Guard (cx=10.5)
        cy_f = y_face + 4
        c.ellipse(10.5, cy_f, 3.8, 3.6, kur[1])
        # Grey fan blades visible behind guard
        c.px(10, cy_f, stl[4])
        c.line(8, cy_f - 2, 13, cy_f + 2, stl[2])
        c.line(12, cy_f - 2, 8, cy_f + 2, stl[2])
        # Horizontal protective wire grille bars
        for gy in (cy_f - 2, cy_f, cy_f + 2):
            c.hline(7, 14, gy, kin[3])

        # Right Louvered Compressor Access Panel + Faded Korean Brand Sticker (x=17..22)
        c.rect(17, y_face + 1, 21, y_face + 2, blu[3])
        c.px(18, y_face + 1, red[3])
        for ly in range(y_face + 4, y_bot, 2):
            c.hline(17, 21, ly, kin[1])
        # Weathering rust streak under bolt
        c.vline(22, y_face + 5, y_bot, brk[2])

    # Rusted Angle-Iron 2-Tier Support Rack & Legs (x=3..25, y=13..28)
    for lx in (4, 23):
        c.vline(lx, 13, 28, stl[2])
    c.vline(5, 25, 28, brk[1])
    c.vline(22, 25, 28, brk[1])
    c.hline(3, 24, 15, brk[2])       # rusted middle shelf angle iron
    c.hline(3, 24, 26, stl[2])       # lower frame bar

    # Lower Condenser Unit (y=16..25) & Upper Condenser Unit with 3/4 Top Lid (y=3..14)
    ac_unit(16, show_top_plane=False)
    ac_unit(3, show_top_plane=True)
    # Re-stamp front rack corner posts & rusted cross-brackets
    c.rect(3, 14, 24, 15, stl[2])
    c.px(6, 15, brk[2])
    c.px(19, 15, cha[3])

    # Bundled Copper/Foam Refrigerant Pipes & Drain Hose Snaking Down Right Side (x=24..28, y=7..28)
    c.vline(25, 8, 26, crm[4])       # foam-insulated refrigerant line
    c.vline(26, 9, 27, cha[4])       # copper pipe / weathered tape
    c.vline(27, 19, 28, kur[2])      # black condensate drain hose

    c.outline_silhouette(ink[0])
    c.shadow_under(3, 28, 29, 30, ink[0])

    return c


# ---------------------------------------------------------------------------
# 9. oz-w04-aly-sgn (1x3 = 16x48px, formClass A, hang: true)
# 붉은 네온 깜빡이는 골목 24시·여관 세로 간판
# Vertical weathered wall-mounted Korean alley neon signboard glowing vivid
# crimson and amber.
# ---------------------------------------------------------------------------
def make_aly_sgn() -> Canvas:
    c = Canvas(1, 3)  # 16x48 — hang: true (NO floor contact shadow!)
    ink = R["ink"]
    kur = R["kuro"]
    stl = R["steel"]
    mpl = R["maple"]
    red = R["red"]
    aka = R["aka"]
    cha = R["cha"]
    yel = R["yellow"]
    pnk = R["pink"]

    # Rusted Steel Wall-Mount Brackets Bolting Signbox to Left Alley Wall (x=1..3, y=7..10 & y=35..38)
    for by in (7, 35):
        c.rect(1, by, 3, by + 3, stl[2])
        c.vline(1, by, by + 3, stl[4])
        c.px(2, by + 1, stl[5])

    # Vertical 3/4 Metal Sign Cabinet (x=3..13, y=3..42)
    # 3/4 top weathered steel cap (y=3..4)
    c.rect(3, 3, 13, 4, stl[3])
    c.hline(3, 13, 3, stl[5])
    # Left 3/4 side depth strip (x=3..4) + dark front signboard face (x=5..13, y=5..42)
    c.rect(3, 5, 4, 42, stl[1])
    c.rect(5, 5, 13, 42, mpl[0])
    c.rect(6, 6, 12, 41, kur[1])
    # Dangling black power transformer cord loop beneath signbox (x=4..7, y=43..45)
    c.line(4, 43, 6, 45, kur[2])
    c.line(6, 45, 8, 43, kur[1])

    c.outline_silhouette(ink[0])

    # POST-OUTLINE VIVID CRIMSON & WARM-AMBER GLOWING NEON TUBES!
    # Outer neon tube border frame (x=5..13, y=5..42)
    c.frame(5, 5, 13, 42, red[3])
    c.vline(5, 6, 41, red[4])
    c.hline(6, 12, 5, pnk[4])

    # Top Warm-Amber "24" Neon Digits (y=8..12, x=7..11)
    # '2' on left (x=7..8), '4' on right (x=10..11)
    c.hline(7, 8, 8, yel[5])
    c.px(8, 9, aka[7])
    c.hline(7, 8, 10, yel[5])
    c.px(7, 11, aka[7])
    c.hline(7, 8, 12, cha[7])

    c.vline(10, 8, 10, yel[5])
    c.hline(10, 11, 10, aka[7])
    c.vline(11, 8, 12, yel[5])

    # Glowing Korean Motel Hot-Spring Steam Emblem (♨: y=15..20, x=7..11)
    for sx in (7, 9, 11):
        c.vline(sx, 15, 17, aka[6] if sx != 9 else yel[5])
    c.hline(7, 11, 19, red[4])
    c.hline(8, 10, 20, red[3])

    # Vertical Korean Neon Hangul Glyphs "여" (y=23..29) & "관" (y=32..39)
    # "여": circle/box + double horizontal bars + vertical stem
    c.rect(7, 24, 9, 27, red[4])
    c.px(8, 25, kur[1])
    c.px(10, 25, pnk[4])
    c.px(10, 27, red[4])
    c.vline(11, 23, 29, pnk[4])
    # "관" (slightly flickering mid-tone crimson on lower stroke for gritty K-occult mood!)
    c.hline(7, 10, 32, red[4])
    c.vline(10, 32, 35, red[4])
    c.vline(8, 34, 36, red[3])
    c.hline(7, 10, 36, red[3])
    c.vline(11, 32, 37, pnk[4])
    c.vline(7, 38, 39, mpl[3])       # flickering dimmer L-bracket stroke!
    c.hline(7, 11, 39, red[3])

    return c


# ---------------------------------------------------------------------------
# 10. oz-w04-aly-pdl (3x2 = 48x32px, formClass B, decal: true)
# 네온빛 반사하는 빗물 고인 심야 아스팔트 웅덩이
# Flat dark rainwater alley asphalt puddle reflecting subtle crimson and cyan neon streaks.
# ---------------------------------------------------------------------------
def make_aly_pdl() -> Canvas:
    c = Canvas(3, 2)  # 48x32 — decal: true (flat organic rainwater puddle, zero vertical rim!)
    ink = R["ink"]
    asp = R["asphalt"]
    tar = R["tarmac"]
    gls = R["glass"]
    tel = R["teal"]
    red = R["red"]
    mpl = R["maple"]
    pnk = R["pink"]
    aka = R["aka"]

    # Organic two-lobed alley rainwater puddle field (left main pool + right connected pool)
    def puddle_field(x: int, y: int) -> float:
        d1 = ((x - 19.0) / 15.5) ** 2 + ((y - 16.0) / 10.2) ** 2
        d2 = ((x - 32.5) / 11.5) ** 2 + ((y - 15.0) / 8.5) ** 2
        # Smooth union of two lobes + deterministic asphalt grit Perturbation
        val = min(d1, d2) - 0.14 * math.exp(-((x - 26.0) ** 2) / 36.0 - ((y - 15.5) ** 2) / 25.0)
        wobble = ((x * 61 + y * 43) % 17 - 8) * 0.022
        return val + wobble

    # 1) Damp Wet Asphalt Outer Fringe & Mirror-Dark Rainwater Interior
    for y in range(2, 30):
        for x in range(2, 46):
            f = puddle_field(x, y)
            if f <= 1.05:
                if f > 0.84:
                    # Damp dark asphalt border ring
                    c.px(x, y, tar[0] if (x + y) % 2 == 0 else asp[1])
                elif f > 0.68:
                    # Shallow puddle water edge
                    c.px(x, y, asp[0] if x % 3 != 0 else gls[0])
                else:
                    # Deep mirror-still night water surface
                    c.px(x, y, gls[0] if (x + y * 2) % 4 != 0 else ink[0])

    # 2) Rippled Nocturnal Seoul Neon Reflections (drawn strictly inside deep water pixels!)
    def water_streak(x0: int, x1: int, y: int, col_core: RGBA, col_edge: RGBA) -> None:
        for x in range(x0, x1 + 1):
            if puddle_field(x, y) <= 0.68:
                is_mid = (x0 + 1 <= x <= x1 - 1)
                c.px(x, y, col_core if is_mid else col_edge)

    # Left-center: Crimson & Warm-Amber Motel/Pojangmacha Neon Reflection Ripples (x=10..23, y=9..23)
    crimson_ripples = [
        (13, 19, 10, red[3], mpl[2]),
        (11, 20, 12, red[4], red[2]),
        (12, 21, 14, pnk[4], red[3]),
        (10, 19, 16, red[3], mpl[3]),
        (13, 21, 18, aka[6], red[3]),
        (12, 18, 20, red[3], mpl[2]),
        (14, 18, 22, mpl[3], mpl[1]),
    ]
    for rx0, rx1, ry, c_core, c_edge in crimson_ripples:
        water_streak(rx0, rx1, ry, c_core, c_edge)

    # Right-center: Eerie Cyan & Pale-Blue Vending/Payphone Fluorescent Reflection Streaks (x=26..39, y=10..21)
    cyan_ripples = [
        (28, 35, 10, tel[3], gls[2]),
        (27, 37, 12, gls[5], gls[3]),
        (29, 38, 14, gls[6], tel[3]),
        (27, 36, 16, tel[4], gls[2]),
        (29, 35, 18, gls[5], gls[3]),
        (30, 34, 20, tel[3], gls[1]),
    ]
    for rx0, rx1, ry, c_core, c_edge in cyan_ripples:
        water_streak(rx0, rx1, ry, c_core, c_edge)

    # Subtle raindrop concentric ring glint on the water surface at (23, 15)
    for dx, dy in ((-2, 0), (2, 0), (0, -1), (0, 1)):
        if puddle_field(23 + dx, 15 + dy) <= 0.68:
            c.px(23 + dx, 15 + dy, gls[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("oz-w04-aly-poj", 4, 3, "Class C", make_aly_poj),
    ("oz-w04-aly-tel", 2, 3, "Class B", make_aly_tel),
    ("oz-w04-aly-vnd", 2, 3, "Class B", make_aly_vnd),
    ("oz-w04-aly-tbl", 2, 2, "Class B", make_aly_tbl),
    ("oz-w04-aly-lmp", 2, 5, "Class C", make_aly_lmp),
    ("oz-w04-aly-bin", 3, 2, "Class B", make_aly_bin),
    ("oz-w04-aly-mtr", 2, 2, "Class B", make_aly_mtr),
    ("oz-w04-aly-ac", 2, 2, "Class B", make_aly_ac),
    ("oz-w04-aly-sgn", 1, 3, "Class A (hang)", make_aly_sgn),
    ("oz-w04-aly-pdl", 3, 2, "Class B (decal)", make_aly_pdl),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite!")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel forbidden!")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(batch_name: str, generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    cat_items = cat["batches"][batch_name]["items"]
    if len(generated) != len(cat_items):
        raise ValueError(f"{batch_name}: count mismatch {len(generated)} != {len(cat_items)}")
    for (item_id, wt, ht, _fcls, png_path), citem in zip(generated, cat_items):
        if item_id != citem["id"]:
            raise ValueError(f"ID order mismatch: {item_id} != {citem['id']}")
        if wt != citem["w"] or ht != citem["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {citem['w']}x{citem['h']}")
        if not png_path.exists():
            raise ValueError(f"{item_id}: missing file {png_path}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 336, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "OZ04 Exorcism, Bunker & Nightmarket - Batch oz04_b03 Late-Night Pojangmacha & Seoul Alley Props (4x QA | occult-zombie.json)",
        fill=(233, 240, 247, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 33, 43, 255),
            outline=(65, 76, 89, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 328
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (36, 43, 54, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(49, 58, 69, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 76, 87, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 76, 87, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 43, 54, 255), outline=(108, 120, 136, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("oz-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(161, 174, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("oz04_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
