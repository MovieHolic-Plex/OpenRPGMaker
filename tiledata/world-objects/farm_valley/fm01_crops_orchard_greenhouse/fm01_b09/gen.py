#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for FM01 batch fm01_b09.

Slug: fm01_crops_orchard_greenhouse / Batch: fm01_b09
Title: 시골 농가 실내 주방·거실·침실 가구 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left warm key light;
             formClass=C decal lies flat and walkable on ground).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[4]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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

    def px(self, x: int, y: int, col: RGBA | None) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            if col is None:
                self.buf[y, x] = (0, 0, 0, 0)
            else:
                self.buf[y, x] = col

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = col

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y) if False else self.px(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def outline_rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        self.hline(x0, x1, y0, col)
        self.hline(x0, x1, y1, col)
        self.vline(x0, y0, y1, col)
        self.vline(x1, y0, y1, col)

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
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

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Cozy Farmhouse Wood & Ceramic Material Helpers
# ---------------------------------------------------------------------------
def fill_pine_top(c: Canvas, x0: int, y0: int, x1: int, y1: int, plank_h: int = 4, warm: bool = True) -> None:
    """3/4 horizontal honey-pine or butcher-block oak top plane with top-left warm key light and wood grain."""
    cha = R["cha"]
    ced = R["cedar"]
    flr = R["floorwood"]
    for y in range(y0, y1 + 1):
        rel_y = y - y0
        is_seam = (plank_h > 0 and rel_y > 0 and rel_y % plank_h == 0)
        for x in range(x0, x1 + 1):
            # Directional falloff from top-left to bottom-right
            diag = (x - x0) * 0.35 + (y - y0) * 0.9
            grain = ((x * 5 + rel_y * 13) % 11 == 0)
            knot = ((x * 7 + rel_y * 17) % 29 == 0)
            if y == y0 or (x == x0 and y <= y0 + (y1 - y0) // 2):
                col = cha[7] if warm else ced[6]
            elif is_seam:
                col = cha[4] if (x % 6 != 0) else cha[3]
            elif knot:
                col = cha[4] if warm else flr[2]
            elif diag < 5.5:
                col = (cha[6] if not grain else cha[7]) if warm else (ced[5] if not grain else ced[6])
            elif diag < 14.5:
                col = (cha[6] if (x + y) % 4 == 0 else cha[5]) if warm else (ced[4] if not grain else ced[5])
            else:
                col = (cha[5] if not grain else cha[4]) if warm else (flr[3] if not grain else ced[3])
            c.px(x, y, col)


def fill_cream_panel(c: Canvas, x0: int, y0: int, x1: int, y1: int, recessed: bool = True) -> None:
    """Painted country-cream wood panel with top-left bevel highlight and subtle right/bottom shade."""
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if y == y0 or x == x0:
                col = wht[6] if (y == y0 and x < (x0 + x1) // 2 + 3) else crm[6]
            elif y == y1 or x == x1:
                col = crm[3] if y == y1 else kin[2]
            else:
                diag = (x - x0) + (y - y0) * 1.3
                if diag < 6:
                    col = crm[6] if (x + y) % 5 != 0 else kin[5]
                elif diag < 15:
                    col = kin[4] if (x * 3 + y) % 7 != 0 else crm[5]
                else:
                    col = crm[4] if (x + y) % 4 != 0 else kin[3]
            c.px(x, y, col)
    if recessed and (x1 - x0 >= 5) and (y1 - y0 >= 4):
        ix0, iy0, ix1, iy1 = x0 + 2, y0 + 2, x1 - 2, y1 - 2
        c.hline(ix0, ix1, iy0, kin[2])
        c.vline(ix0, iy0, iy1, kin[2])
        c.hline(ix0 + 1, ix1, iy1, wht[6])
        c.vline(ix1, iy0 + 1, iy1, crm[6])


def draw_ceramic_plate_upright(c: Canvas, cx: int, cy: int, r: int = 3) -> None:
    """Blue-and-white Delft porcelain plate standing upright in a hutch."""
    wht = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            d2 = dx * dx + dy * dy
            if d2 <= r * r + 1:
                px_x, px_y = cx + dx, cy + dy
                if d2 >= r * r - 1:
                    # Cobalt floral rim alternating blue and white
                    if (dx + dy) % 2 == 0:
                        col = blu[3] if (dx + dy < 0) else blu[2]
                    else:
                        col = wht[6] if (dx + dy <= 0) else crm[4]
                elif d2 <= 1:
                    col = blu[4] if (dx <= 0 and dy <= 0) else crm[5]
                else:
                    col = wht[6] if (dx + dy <= 0) else crm[5]
                c.px(px_x, px_y, col)


def draw_mason_jar(c: Canvas, x0: int, y0: int, w: int, h: int, fill_ramp: list[RGBA], cloth_top: bool = False) -> None:
    """Jewel-toned glass preserve jar with lid, glossy highlight, and optional gingham cloth topper."""
    gls = R["glass"]
    stl = R["steel"]
    wht = R["white"]
    crm = R["cream"]
    drk = R["darkwood"]
    # Jar body
    for y in range(y0 + 2, y0 + h):
        for x in range(x0, x0 + w):
            if x == x0 or x == x0 + w - 1 or y == y0 + h - 1:
                col = fill_ramp[1] if y < y0 + h - 1 else drk[1]
            elif x == x0 + 1:
                col = wht[6] if y == y0 + 3 else fill_ramp[min(len(fill_ramp) - 1, 4)]
            elif x == x0 + w - 2:
                col = fill_ramp[2]
            else:
                col = fill_ramp[3]
            c.px(x, y, col)
    # Tiny paper label on front
    if w >= 4 and h >= 6:
        lx = x0 + 1
        ly = y0 + (h // 2)
        c.px(lx, ly, wht[6])
        c.px(lx + 1, ly, crm[5])
        if w >= 5:
            c.px(lx + 2, ly, crm[4])
    # Lid / cloth topper
    if cloth_top:
        for x in range(x0, x0 + w):
            c.px(x, y0, wht[6] if x % 2 == 0 else fill_ramp[min(len(fill_ramp) - 1, 4)])
            c.px(x, y0 + 1, fill_ramp[3] if x % 2 == 0 else crm[5])
    else:
        for x in range(x0, x0 + w):
            c.px(x, y0, stl[5] if x <= x0 + w // 2 else stl[3])
            c.px(x, y0 + 1, gls[4] if x == x0 + 1 else stl[2])


# ---------------------------------------------------------------------------
# 1. fm-w01-hom-stove.png — 48x32 (3x2, Class A)
# 농가 주방 주철 장작 레인지·주전자
# ---------------------------------------------------------------------------
def make_hom_stove() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stl = R["steel"]
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    cha = R["cha"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    blu = R["blue"]
    drk = R["darkwood"]

    # Ground contact shadow (shifted bottom-right, soft corners)
    c.hline(6, 44, 29, drk[0])
    c.hline(5, 45, 30, drk[0])
    c.hline(8, 43, 31, kur[0])

    # Low cast-iron backguard & stovepipe collar at rear (y=2..6)
    c.rect(5, 3, 42, 6, kur[1])
    c.hline(6, 41, 3, stl[4])  # top bevel highlight on splash rail
    c.hline(6, 41, 4, kur[3])
    # Cream enamel back-splash inset strip
    c.hline(8, 33, 5, crm[5])
    for x in range(9, 33, 4):
        c.px(x, 5, wht[6])
    # Cast-iron flue pipe stub on rear right (x=35..40, y=1..6)
    c.rect(35, 1, 40, 5, kur[1])
    c.hline(36, 39, 1, kur[4])
    c.hline(36, 39, 2, kur[0])
    c.vline(36, 2, 5, kur[3])
    c.vline(39, 2, 5, kur[0])

    # 3/4 Cast-iron cooktop horizontal plane (x=3..44, y=6..15)
    for y in range(6, 16):
        taper = 1 if y == 6 else 0
        lx, rx = 3 + taper, 44 - taper
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                col = kur[0]
            elif y == 6:
                col = stl[4] if x < 30 else kur[4]
            elif y == 15:
                col = stl[5] if x < 34 else stl[3]  # gleaming chrome/steel front bullnose rim!
            else:
                diag = (x - 3) * 0.25 + (y - 6) * 0.8
                if diag < 5:
                    col = kur[3] if (x + y) % 5 != 0 else kur[4]
                elif diag < 11:
                    col = kur[2] if (x * 3 + y) % 6 != 0 else kur[3]
                else:
                    col = kur[1] if (x + y) % 4 != 0 else kur[2]
            c.px(x, y, col)

    # Chrome trim lip under cooktop (y=16)
    c.hline(3, 44, 16, kur[0])
    c.hline(4, 43, 16, stl[3])
    c.px(3, 16, kur[0])
    c.px(44, 16, kur[0])

    # 4 cast-iron burner rings on 3/4 cooktop
    burners = [(13, 8), (24, 8), (14, 12), (33, 11)]
    for bx, by in burners:
        c.ellipse(bx, by, 3.6, 2.0, kur[0])
        c.ellipse(bx, by, 2.5, 1.2, kur[2])
        c.px(bx - 2, by - 1, stl[3])
        if (bx, by) == (24, 8):
            # Subtle warm burner grate ember glint on back-center burner
            c.px(bx, by, org[4])
            c.px(bx - 1, by, aka[4])

    # Simmering enameled blue soup stockpot on front-left burner (cx=14, cy=10)
    # Pot shadow on cooktop
    c.hline(10, 19, 13, kur[0])
    # Pot body (x=9..18, y=7..13)
    for y in range(7, 13):
        for x in range(10, 18):
            if x == 10 or x == 17 or y == 12:
                col = blu[0]
            elif x == 11:
                col = blu[4]
            elif x in (12, 13):
                col = blu[5] if y <= 9 else blu[4]
            elif x in (14, 15):
                col = blu[3]
            else:
                col = blu[2]
            c.px(x, y, col)
    # Little side loop handles on stockpot
    c.px(9, 9, kur[1])
    c.px(9, 10, stl[4])
    c.px(18, 9, kur[1])
    c.px(18, 10, kur[0])
    # Domed cream/blue pot lid (y=5..8) slightly ajar with simmering broth
    c.hline(11, 16, 6, blu[4])
    c.hline(10, 17, 7, wht[6])
    c.hline(11, 16, 8, crm[4])
    c.px(13, 5, cha[6])  # wooden lid knob
    c.px(14, 5, cha[4])
    # Delicate warm steam wisps rising above soup pot (binary opaque crisp pixel puffs!)
    c.px(12, 3, wht[6])
    c.px(11, 2, crm[5])
    c.px(15, 2, wht[5])
    c.px(16, 1, crm[4])

    # Copper whistling tea kettle on right burner (cx=33, cy=10)
    c.hline(30, 38, 13, kur[0])
    for y in range(8, 13):
        span = 3 if y == 8 else 4
        for dx in range(-span, span + 1):
            x = 33 + dx
            if abs(dx) == span or y == 12:
                col = aka[1]
            elif dx <= -1:
                col = aka[7] if (dx == -2 and y in (9, 10)) else aka[6]
            elif dx <= 1:
                col = aka[5] if y <= 10 else aka[4]
            else:
                col = aka[3]
            c.px(x, y, col)
    # Kettle lid + arched wrought-iron handle + angled spout
    c.hline(32, 34, 7, stl[5])
    c.px(33, 6, kur[2])
    # Arched handle over top
    c.hline(31, 35, 5, kur[1])
    c.px(30, 6, kur[1])
    c.px(30, 7, kur[2])
    c.px(36, 6, kur[1])
    c.px(36, 7, kur[0])
    # Spout pointing upper-left with tiny steam puff
    c.px(29, 9, aka[5])
    c.px(28, 8, stl[5])
    c.px(27, 6, wht[6])

    # Front body of vintage cast-iron stove (x=3..44, y=17..28)
    for y in range(17, 29):
        for x in range(3, 45):
            if x in (3, 44) or y == 28:
                col = kur[0]
            elif x == 4:
                col = kur[3]
            elif x == 43:
                col = kur[1]
            else:
                col = kur[2] if (x + y) % 5 != 0 else kur[1]
            c.px(x, y, col)

    # Control manifold strip & brass rotary knobs + front towel bar (y=17..18)
    c.hline(5, 42, 17, crm[5])
    c.hline(5, 42, 18, kin[3])
    for kx in (8, 12, 18, 22, 30, 35):
        c.px(kx, 17, yel[5])
        c.px(kx, 18, cha[4])
    # Front chrome towel rail with a small red-checkered kitchen cloth hanging at left!
    c.hline(6, 25, 19, stl[5])
    c.px(6, 19, yel[4])
    c.px(25, 19, yel[4])

    # Left main cream-enamel oven door (x=6..25, y=20..27)
    fill_cream_panel(c, 6, 20, 25, 26, recessed=False)
    c.outline_rect(6, 20, 25, 26, kur[0])
    # Oven window with cozy amber baking glow inside
    c.rect(10, 22, 21, 24, aka[2])
    c.hline(11, 20, 23, org[4])
    c.px(12, 22, yel[4])
    c.px(13, 23, yel[5])
    c.px(18, 23, aka[5])
    c.hline(10, 21, 25, wht[6])  # bottom bevel of window cutout

    # Hanging red-and-cream gingham dish towel draped over left towel bar (x=7..10, y=19..25)
    for ty in range(19, 26):
        for tx in range(7, 11):
            chk = ((tx + ty) % 2 == 0)
            if tx == 10:
                col = R["red"][2] if chk else crm[3]
            else:
                col = R["red"][4] if chk else wht[6]
            c.px(tx, ty, col)

    # Right firebox door (x=28..41, y=19..23) + lower ash drawer (x=28..41, y=24..27)
    fill_cream_panel(c, 28, 19, 41, 23, recessed=False)
    c.outline_rect(28, 19, 41, 23, kur[0])
    # Slotted cast-iron air damper glowing with live wood fire embers!
    for sx in range(31, 39, 2):
        c.px(sx, 21, yel[5] if sx < 36 else org[4])
        c.px(sx, 22, aka[5])
    c.px(29, 21, yel[4])  # brass latch

    # Lower ash pan drawer (x=28..41, y=24..27)
    fill_cream_panel(c, 28, 24, 41, 26, recessed=False)
    c.outline_rect(28, 24, 41, 26, kur[0])
    c.hline(33, 36, 25, yel[4])  # brass cup pull

    # Ornate cast-iron cabriole bracket feet (y=28..30) with kickspace shadow gap
    c.hline(9, 21, 28, kur[0])
    c.hline(26, 38, 28, kur[0])
    for fx0, fx1 in ((4, 8), (22, 25), (39, 43)):
        c.rect(fx0, 28, fx1, 29, kur[2])
        c.hline(fx0, fx1 - 1, 28, stl[3])
        c.px(fx0, 30, kur[1])
        c.px(fx0 + 1, 30, stl[3])
        c.px(fx1, 30, kur[0])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w01-hom-table.png — 48x32 (3x2, Class A)
# 체크 식탁보 농가 원목 4인 식탁
# ---------------------------------------------------------------------------
def make_hom_table() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    drk = R["darkwood"]
    red = R["red"]
    aka = R["aka"]
    wht = R["white"]
    crm = R["cream"]
    blu = R["blue"]
    yel = R["yellow"]

    # Floor contact shadow under 4 table legs and central shadow pool
    c.hline(7, 43, 28, drk[0])
    c.hline(6, 44, 29, drk[0])
    c.hline(5, 10, 30, drk[0])
    c.hline(38, 44, 30, drk[0])

    # Rear set-back turned legs peeking under apron (x=10..12, x=35..37, y=22..27)
    for lx in (10, 35):
        for y in range(22, 28):
            c.px(lx, y, drk[1])
            c.px(lx + 1, y, wod[3] if y % 3 != 0 else wod[2])
            c.px(lx + 2, y, drk[1])

    # Front turned honey-pine legs (x=5..8 and x=39..42, y=21..30)
    for lx in (5, 39):
        for y in range(21, 30):
            notch = (y in (24, 27))
            c.px(lx, y, drk[1] if not notch else drk[0])
            c.px(lx + 1, y, cha[6] if not notch else cha[4])
            c.px(lx + 2, y, cha[4] if not notch else cha[3])
            c.px(lx + 3, y, drk[1])
        c.hline(lx + 1, lx + 2, 30, drk[1])

    # Recessed pine apron rail under tabletop (x=7..40, y=21..22)
    c.hline(8, 39, 21, cha[2])
    c.hline(8, 39, 22, wod[2])
    c.hline(8, 39, 23, drk[1])

    # Spacious 3/4 farmhouse honey-pine tabletop (x=3..44, y=4..18) with rounded corners
    fill_pine_top(c, 4, 5, 43, 18, plank_h=4, warm=True)
    # Crisp warm wood contour around tabletop with chamfered corners
    c.hline(5, 42, 4, cha[3])
    c.hline(5, 42, 5, cha[7])  # sunlit top edge bevel
    for y in range(5, 19):
        c.px(3, y, cha[2] if y < 12 else drk[1])
        c.px(4, y, cha[7] if y < 14 else cha[5])
        c.px(44, y, drk[1])
    c.px(4, 4, cha[2])
    c.px(43, 4, cha[2])

    # Thick beveled front tabletop edge (y=19..20)
    c.hline(4, 43, 19, cha[4])
    c.hline(5, 25, 19, cha[5])  # top-left light catching front rim
    c.hline(4, 43, 20, drk[1])
    c.px(3, 19, drk[1])
    c.px(44, 19, drk[1])

    # Red-and-cream gingham runner spanning lengthwise (x=5..42, y=8..15)
    # + pleated drooping cloth overhangs on left (x=2..4, y=9..23) & right (x=43..45, y=9..23)
    # PLUS central front drape tab (x=18..29, y=15..23) so the gingham cloth reads unmistakably from front too!
    for y in range(8, 16):
        for x in range(5, 43):
            bx = (x // 2) % 2
            by = (y // 2) % 2
            if y == 8 or y == 15:
                # Subtle stitched hem border
                col = red[3] if (x % 2 == 0) else wht[6]
            elif bx == 0 and by == 0:
                col = wht[6] if (x + y < 42) else crm[5]
            elif bx == 1 and by == 1:
                col = red[3] if (x < 34) else red[2]
            else:
                col = red[4] if (x + y) % 2 == 0 else red[5]
            c.px(x, y, col)

    # Central front drooping gingham runner flap (x=18..29, y=16..24) hanging over front apron!
    for y in range(16, 25):
        for x in range(18, 30):
            if y == 24 and (x % 3 == 0):
                continue  # cute scalloped fringe hem
            if x == 18 or x == 29 or y == 24:
                col = red[1]
            else:
                bx = (x // 2) % 2
                by = (y // 2) % 2
                if y <= 18:
                    # Bright fold crease over tabletop edge
                    col = wht[6] if (bx + by == 0) else (red[4] if bx == by else red[5])
                else:
                    # Shaded vertical front drape
                    col = crm[4] if (bx == 0 and by == 0) else (red[1] if (bx == 1 and by == 1) else red[2])
            c.px(x, y, col)
    # Left & right short drooping runner ends
    for side_x0, side_x1 in ((2, 4), (43, 45)):
        for y in range(9, 22):
            for x in range(side_x0, side_x1 + 1):
                if (x == 2 and side_x0 == 2) or (x == 45 and side_x0 == 43) or y == 21:
                    c.px(x, y, red[1])
                else:
                    chk = ((x + y) % 2 == 0)
                    shade = (y >= 15 or side_x0 == 43)
                    c.px(x, y, (crm[4] if shade else wht[6]) if chk else (red[2] if shade else red[4]))

    # Centerpiece: Golden lattice-crust baked Apple Pie in ceramic dish (cx=24, cy=11, rx=5.2, ry=3.4)
    c.ellipse(24.5, 12.0, 5.6, 3.5, red[1])  # contact shadow on runner
    c.ellipse(24.0, 11.2, 5.3, 3.3, crm[4])  # fluted white ceramic pie dish rim
    c.ellipse(24.0, 11.0, 4.9, 2.9, wht[6])
    # Golden pie crust & cinnamon-apple lattice interior
    for py in range(9, 14):
        for px_x in range(20, 29):
            dx = (px_x - 24.0) / 4.3
            dy = (py - 11.0) / 2.4
            if dx * dx + dy * dy <= 1.0:
                if dx * dx + dy * dy >= 0.68:
                    # Fluted golden pastry crust edge
                    col = cha[7] if (px_x + py <= 35) else cha[5]
                else:
                    # Criss-cross lattice pastry strips over warm spiced apple filling
                    lattice = ((px_x + py) % 2 == 0)
                    col = (yel[4] if px_x <= 24 else cha[6]) if lattice else aka[4]
                c.px(px_x, py, col)

    # Four cozy ceramic place settings / mugs around the table!
    # Left ceramic plate (cx=12, cy=12) + slice of pie
    c.ellipse(12.0, 12.0, 3.2, 2.1, blu[2])
    c.ellipse(12.0, 11.8, 2.4, 1.5, wht[6])
    c.px(12, 12, cha[6])
    c.px(13, 12, aka[4])

    # Right ceramic plate (cx=36, cy=12)
    c.ellipse(36.0, 12.0, 3.2, 2.1, blu[2])
    c.ellipse(36.0, 11.8, 2.4, 1.5, wht[6])
    c.px(36, 12, cha[6])

    # Upper-left steaming ceramic coffee mug (x=15..17, y=6..9)
    c.rect(15, 6, 17, 9, crm[4])
    c.hline(15, 17, 6, wht[6])
    c.px(16, 6, drk[2])  # dark coffee inside rim
    c.px(15, 7, wht[6])
    c.px(14, 7, crm[5])  # mug handle

    # Lower-right ceramic mug (x=31..33, y=13..16)
    c.rect(31, 13, 33, 16, blu[4])
    c.hline(31, 33, 13, wht[6])
    c.px(32, 13, cha[2])  # warm tea
    c.px(34, 14, blu[5])  # mug handle
    c.px(34, 15, blu[2])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w01-hom-cupbd.png — 48x48 (3x3, Class A)
# 시골 주방 파스텔 도자기 찬장
# ---------------------------------------------------------------------------
def make_hom_cupbd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    drk = R["darkwood"]
    blu = R["blue"]
    tl = R["tile"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    pnk = R["pink"]
    mid = R["midori"]

    # Ground contact shadow
    c.hline(5, 45, 45, drk[0])
    c.hline(4, 46, 46, drk[0])

    # --- Upper Hutch Top Plane (3/4 visible honey-pine crown roof: x=4..43, y=2..6) ---
    fill_pine_top(c, 5, 2, 42, 6, plank_h=0, warm=True)
    c.hline(5, 42, 1, cha[2])
    c.vline(4, 2, 6, cha[3])
    c.vline(43, 2, 6, drk[1])
    # Honey-pine crown molding overhang (x=3..44, y=7..8)
    c.hline(3, 44, 7, cha[6])
    c.hline(3, 44, 8, cha[3])
    c.px(3, 7, cha[2])
    c.px(44, 7, drk[1])
    c.px(44, 8, drk[1])

    # Upper Hutch Cream Side Frames & Scalloped Valance (x=4..43, y=9..24)
    fill_cream_panel(c, 4, 9, 6, 24, recessed=False)
    fill_cream_panel(c, 41, 9, 43, 24, recessed=False)
    c.vline(4, 9, 24, wod[2])
    c.vline(43, 9, 24, drk[1])

    # Recessed pastel sage/blue-cream tongue-and-groove hutch back wall (x=7..40, y=9..24)
    for y in range(9, 25):
        for x in range(7, 41):
            groove = (x % 4 == 0)
            under_shadow = (y in (9, 10, 18))
            if groove:
                col = tl[2] if under_shadow else tl[3]
            else:
                col = tl[4] if under_shadow else (tl[6] if x < 28 else tl[5])
            c.px(x, y, col)

    # Scalloped cream wood valance under crown (x=7..40, y=9..10)
    for x in range(7, 41):
        c.px(x, 9, crm[5] if x < 30 else crm[4])
        if (x % 5) in (1, 2, 3):
            c.px(x, 10, kin[3])

    # Shelf 1 board (x=6..41, y=16..17)
    c.hline(6, 41, 16, wht[6])
    c.hline(6, 41, 17, kin[2])

    # Shelf 1 contents (y=10..15): 3 standing blue-and-white Delft porcelain plates + stacked pastel bowls!
    draw_ceramic_plate_upright(c, 11, 13, r=3)
    draw_ceramic_plate_upright(c, 19, 13, r=3)
    draw_ceramic_plate_upright(c, 27, 13, r=3)
    # Stacked porcelain bowls & gravy boat on right (x=32..39, y=11..15)
    c.rect(33, 14, 38, 15, blu[3])
    c.hline(32, 39, 13, wht[6])
    c.hline(33, 38, 12, blu[4])
    c.hline(34, 37, 11, wht[6])

    # Shelf 2 contents (y=18..24): Row of colorful homemade jam & berry preserve jars!
    draw_mason_jar(c, 8, 19, 4, 5, red, cloth_top=True)      # strawberry jam
    draw_mason_jar(c, 13, 20, 4, 4, yel, cloth_top=False)    # clover honey
    draw_mason_jar(c, 18, 19, 4, 5, pnk, cloth_top=True)     # raspberry preserve
    draw_mason_jar(c, 23, 19, 4, 5, org, cloth_top=True)     # apricot marmalade
    draw_mason_jar(c, 28, 20, 4, 4, mid, cloth_top=False)    # sweet gherkin / herb jelly
    # Little blue-and-white ceramic teapot on right of shelf 2 (x=34..39, y=19..23)
    c.ellipse(36.5, 21.5, 2.5, 2.0, wht[6])
    c.px(36, 19, blu[4])
    c.px(33, 21, blu[3])  # spout
    c.px(39, 21, blu[3])  # handle
    c.hline(35, 38, 23, blu[3])

    # --- Stepping-forward 3/4 Butcher-block Pine Waist Counter (x=2..45, y=24..29) ---
    fill_pine_top(c, 3, 24, 44, 28, plank_h=0, warm=True)
    # Shadow cast by upper hutch onto rear of counter
    c.hline(5, 42, 24, cha[3])
    c.hline(5, 41, 25, cha[4])
    # Cute cream ceramic milk pitcher sitting on left front counter ledge (x=5..8, y=24..27)
    c.rect(6, 25, 8, 27, wht[6])
    c.px(8, 26, crm[4])
    c.px(5, 25, crm[5])  # handle
    c.px(6, 24, blu[4])  # blue rim stripe
    c.px(7, 24, wht[6])
    # Counter contour & front bullnose lip (y=28..29)
    c.vline(2, 25, 29, cha[2])
    c.vline(45, 25, 29, drk[1])
    c.hline(3, 44, 28, cha[6])
    c.hline(3, 44, 29, cha[2])
    c.px(2, 24, cha[2])
    c.px(45, 24, drk[1])

    # --- Lower Cream-Painted Base Cabinet (x=3..44, y=30..45) ---
    fill_cream_panel(c, 3, 30, 44, 43, recessed=False)
    c.vline(3, 30, 45, wod[2])
    c.vline(44, 30, 45, drk[1])
    c.hline(4, 43, 30, kin[2])  # under-counter shadow line

    # Two top silverware drawers (x=6..22 and x=25..41, y=31..34)
    for dx0, dx1 in ((6, 22), (25, 41)):
        fill_cream_panel(c, dx0, 31, dx1, 34, recessed=False)
        c.outline_rect(dx0, 31, dx1, 34, kin[1])
        c.hline(dx0 + 1, dx1 - 1, 31, wht[6])
        mid_x = (dx0 + dx1) // 2
        c.hline(mid_x - 1, mid_x + 1, 32, yel[4])  # brass cup pull
        c.px(mid_x, 33, cha[3])

    # Three lower framed cupboard doors (y=36..43)
    doors = [(6, 16, 14), (18, 29, 20), (31, 41, 33)]
    for dx0, dx1, knob_x in doors:
        fill_cream_panel(c, dx0, 36, dx1, 43, recessed=True)
        c.outline_rect(dx0, 36, dx1, 43, kin[1])
        c.px(knob_x, 39, yel[5])
        c.px(knob_x, 40, cha[4])

    # Scalloped country base apron & bracket feet (y=44..46)
    c.hline(4, 43, 44, kin[2])
    # Cut out center arch under toe-kick so bracket feet stand out crisply
    for fx0, fx1 in ((3, 8), (21, 26), (39, 44)):
        c.rect(fx0, 44, fx1, 45, crm[4])
        c.hline(fx0 + 1, fx1 - 1, 44, crm[5])
        c.vline(fx0, 44, 45, wod[2])
        c.vline(fx1, 44, 45, drk[1])
        c.hline(fx0, fx1, 46, drk[1])
    for x in range(9, 21):
        c.px(x, 45, drk[0])
    for x in range(27, 39):
        c.px(x, 45, drk[0])

    return c


# ---------------------------------------------------------------------------
# 4. fm-w01-hom-sink.png — 48x32 (3x2, Class A)
# 농가 도자기 싱크대·목재 조리대
# ---------------------------------------------------------------------------
def make_hom_sink() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    drk = R["darkwood"]
    wht = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    gls = R["glass"]
    tl = R["tile"]
    stl = R["steel"]
    yel = R["yellow"]
    mid = R["midori"]
    grn = R["green"]
    red = R["red"]
    blu = R["blue"]

    # Ground contact shadow
    c.hline(5, 45, 29, drk[0])
    c.hline(4, 46, 30, drk[0])

    # Pastel blue-and-white country tile backsplash (x=3..44, y=2..5)
    c.hline(3, 44, 2, cha[3])
    for y in range(3, 6):
        for x in range(4, 44):
            grout = (x % 4 == 0)
            if grout:
                col = tl[4]
            else:
                checker = ((x // 4 + y) % 2 == 0)
                col = wht[6] if checker else tl[6]
            c.px(x, y, col)
    c.vline(3, 2, 5, cha[2])
    c.vline(44, 2, 5, drk[1])

    # Deep 3/4 Butcher-block Oak Countertop (x=2..45, y=6..15)
    fill_pine_top(c, 3, 6, 44, 15, plank_h=3, warm=True)
    c.hline(3, 44, 6, cha[5])
    c.vline(2, 6, 16, cha[2])
    c.vline(45, 6, 16, drk[1])
    # Front oak counter bullnose lip on left & right wings (y=15..16)
    c.hline(3, 13, 15, cha[6])
    c.hline(34, 44, 15, cha[5])
    c.hline(3, 13, 16, cha[2])
    c.hline(34, 44, 16, cha[2])

    # Recessed 3/4 White Ceramic Farmhouse Sink Basin (x=14..33, y=6..15)
    c.outline_rect(14, 6, 33, 15, crm[2])
    c.hline(15, 32, 7, wht[6])  # thick ceramic rear rim
    c.vline(15, 7, 14, wht[6])  # ceramic left rim
    c.vline(32, 7, 14, crm[4])  # ceramic right rim
    # Inner 3/4 ceramic basin walls (y=8..10) + soapy water & suds at bottom (y=11..14)
    for y in range(8, 11):
        for x in range(16, 32):
            if x <= 17:
                col = crm[3]  # left inner wall shaded from top-left? Wait: top-left key light puts left inner wall in shadow, right inner wall lit!
            elif y == 8:
                col = crm[4]  # rear inner wall
            else:
                col = wht[5] if x >= 26 else crm[5]
            c.px(x, y, col)
    # Shimmering clear dishwater + fluffy white soap bubbles (y=11..14)
    for y in range(11, 15):
        for x in range(16, 32):
            if (x + y * 2) % 5 == 0:
                col = wht[6]  # soap bubble specular
            elif x <= 18:
                col = gls[4]
            else:
                col = gls[5] if (x + y) % 2 == 0 else gls[6]
            c.px(x, y, col)

    # Vintage Brass / Brushed-Steel Bridge Gooseneck Faucet (x=21..26, y=2..8)
    c.px(20, 6, yel[5])  # hot cross-handle
    c.px(20, 7, cha[4])
    c.px(27, 6, yel[5])  # cold cross-handle
    c.px(27, 7, cha[4])
    c.hline(20, 27, 7, stl[4])
    # Gooseneck arch rising to y=2 and curving forward to y=6
    c.vline(23, 3, 7, stl[5])
    c.vline(24, 2, 5, wht[6])
    c.px(25, 3, stl[5])
    c.px(25, 4, stl[4])
    c.px(25, 5, gls[6])  # tiny water droplet at spout tip!

    # Left counter prop: Wooden dish-drying rack with upright washed blue/white plates (x=4..12, y=7..13)
    c.rect(5, 8, 12, 13, cha[3])
    c.outline_rect(5, 8, 12, 13, wod[2])
    for px_x in (6, 8, 10):
        c.vline(px_x, 6, 12, wht[6])
        c.px(px_x, 6, blu[4])
        c.px(px_x + 1, 8, crm[4])
        c.px(px_x + 1, 12, blu[3])

    # Right counter prop: Cutting board with fresh herb & yellow sponge + soap bottle (x=35..43, y=7..13)
    c.rect(36, 9, 42, 13, ced[5])
    c.hline(36, 42, 13, cha[3])
    # Sponge & green scrub side
    c.rect(35, 11, 37, 13, yel[5])
    c.hline(35, 37, 11, grn[3])
    # Little glass dish-soap bottle (x=40..42, y=6..10)
    c.rect(40, 7, 42, 10, grn[4])
    c.px(40, 8, wht[6])
    c.px(41, 6, stl[5])

    # --- Protruding Iconic White Ceramic Apron-Front ("Belfast Sink") (x=14..33, y=15..21) ---
    for y in range(15, 22):
        for x in range(14, 34):
            if x == 14 or x == 33 or y == 21:
                col = crm[2] if y < 21 else kin[1]
            elif y == 15:
                col = wht[6]  # bright ceramic front lip
            elif x in (15, 16) and y < 20:
                col = wht[6]  # glossy ceramic vertical specular
            elif x >= 31:
                col = crm[4]
            else:
                # Subtle fluted farmhouse apron groove every 4px
                flute = (x in (19, 23, 27) and 17 <= y <= 19)
                col = crm[5] if flute else (wht[6] if y <= 17 else crm[6])
            c.px(x, y, col)
    # Shadow directly beneath protruding apron front (y=22)
    c.hline(15, 33, 22, kin[1])

    # --- Lower Cream & Oak Farmhouse Sink Base Cabinetry (x=3..44, y=17..28) ---
    c.vline(3, 17, 29, wod[2])
    c.vline(44, 17, 29, drk[1])

    # Left cupboard door (x=4..13, y=17..28) + hanging sage-and-cream striped kitchen towel!
    fill_cream_panel(c, 4, 17, 13, 28, recessed=True)
    c.outline_rect(4, 17, 13, 28, kin[1])
    # Striped sage towel hanging from bar on left door (x=6..10, y=18..25)
    c.hline(5, 11, 18, stl[4])
    for ty in range(19, 26):
        stripe = (ty % 3 == 0)
        for tx in range(6, 11):
            c.px(tx, ty, (mid[4] if tx < 10 else mid[3]) if stripe else (wht[6] if tx < 9 else crm[4]))

    # Center under-sink double doors (x=14..23 and x=24..33, y=23..28)
    for dx0, dx1, kx in ((14, 23, 21), (24, 33, 26)):
        fill_cream_panel(c, dx0, 23, dx1, 28, recessed=False)
        c.outline_rect(dx0, 23, dx1, 28, kin[1])
        c.px(kx, 25, yel[5])
        c.px(kx, 26, cha[4])

    # Right bank of 2 drawers (x=34..43, y=17..22 and y=23..28)
    for dy0, dy1 in ((17, 22), (23, 28)):
        fill_cream_panel(c, 34, dy0, 43, dy1, recessed=False)
        c.outline_rect(34, dy0, 43, dy1, kin[1])
        c.hline(38, 40, (dy0 + dy1) // 2, yel[4])

    # Base plinth & honey-pine bracket feet (y=29..30)
    for fx0, fx1 in ((3, 8), (21, 26), (39, 44)):
        c.rect(fx0, 29, fx1, 30, cha[4])
        c.px(fx0, 29, cha[2])
        c.px(fx1, 29, drk[1])
        c.hline(fx0, fx1, 30, drk[1])
    c.hline(9, 20, 29, drk[0])
    c.hline(27, 38, 29, drk[0])

    return c


# ---------------------------------------------------------------------------
# 5. fm-w01-hom-sofa.png — 48x32 (3x2, Class A)
# 거실 퀼트 담요 덮인 포근한 소파
# ---------------------------------------------------------------------------
def make_hom_sofa() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    crm = R["cream"]
    kin = R["kinari"]
    wht = R["white"]
    ced = R["cedar"]
    cha = R["cha"]
    wod = R["wood"]
    drk = R["darkwood"]
    red = R["red"]
    aka = R["aka"]
    yel = R["yellow"]
    mid = R["midori"]
    blu = R["blue"]
    pnk = R["pink"]

    # Ground contact shadow
    c.hline(5, 44, 29, drk[0])
    c.hline(4, 45, 30, drk[0])

    # Turned honey-pine bun feet at corners (y=28..29)
    for fx in (5, 40):
        c.rect(fx, 28, fx + 2, 29, cha[4])
        c.px(fx, 28, cha[6])
        c.px(fx + 2, 29, drk[1])

    # Plump 3-cushion Rolled Backrest (x=5..42, y=4..14)
    # 3 distinct arched cushion humps along top silhouette (y=3..5) so silhouette is soft & organic!
    for x in range(5, 43):
        cush_idx = (x - 5) // 13  # 0, 1, 2
        local_x = (x - 5) % 13
        arch = 0 if (2 <= local_x <= 10) else 1
        seam = (local_x == 0 and x > 5)
        y_top = 4 + arch
        for y in range(y_top, 15):
            if x in (5, 42) or y == y_top:
                col = wod[2] if y > y_top else kin[1]
            elif seam:
                col = kin[2] if y > 7 else kin[3]
            elif y <= y_top + 2:
                # 3/4 sunlit top roll of sofa backrest
                col = wht[6] if (x < 32 and local_x <= 8) else crm[6]
            elif y <= y_top + 5:
                col = crm[6] if local_x <= 7 else kin[4]
            else:
                # Lower backrest crease meeting seat cushions
                col = kin[3] if y >= 13 else crm[5]
            c.px(x, y, col)
        # Subtle button tuft in each back cushion
        if local_x == 6:
            c.px(x, 9, kin[2])
            c.px(x, 10, wht[6])

    # Deep 3/4 Seat Cushions (x=7..40, y=14..23)
    # Top horizontal seat plane (y=14..19) + plump bullnose front edge (y=20..23)
    for y in range(14, 24):
        for x in range(7, 41):
            cush_seam = (x in (18, 29))
            if y == 14:
                col = kin[2]  # tuck crease under backrest
            elif cush_seam:
                col = kin[1] if y >= 20 else kin[2]
            elif y <= 18:
                # Horizontal seat cushion top plane
                diag = (x - 7) * 0.2 + (y - 14) * 0.6
                col = wht[6] if diag < 3.8 else (crm[6] if diag < 7.0 else kin[4])
            elif y == 19:
                # Piping welt along front cushion brow catching light!
                col = wht[6] if x < 34 else crm[5]
            elif y <= 22:
                # Rounded front face of seat cushions
                col = crm[4] if y <= 21 else kin[2]
            else:
                col = kin[1]
            c.px(x, y, col)

    # Colorful Patchwork Quilt Throw draped diagonally over right backrest, seat & front cushion! (x=22..39, y=3..24)
    quilt_pal = [
        red,   # warm berry red
        yel,   # buttercup mustard
        mid,   # sage green
        blu,   # country cornflower blue
        pnk,   # dusty rose
        aka,   # terracotta rust
    ]
    for y in range(3, 25):
        # Organic curved drape width shifting gently with y
        if y <= 7:
            qx0, qx1 = 24, 38
        elif y <= 13:
            qx0, qx1 = 23, 39
        elif y <= 19:
            qx0, qx1 = 22, 39
        else:
            qx0, qx1 = 23, 38
        for x in range(qx0, qx1 + 1):
            if y == 24 and (x % 2 == 1):
                continue  # stitched fringe edge at bottom of throw
            if x == qx0 or x == qx1 or y == 3 or y == 24:
                c.px(x, y, wod[2])
                continue
            # 3x3px patchwork squares
            bx = (x - 22) // 4
            by = (y - 3) // 4
            ramp = quilt_pal[(bx * 3 + by * 5) % len(quilt_pal)]
            on_stitch = (((x - 22) % 4 == 0) or ((y - 3) % 4 == 0))
            # Respect 3/4 sofa plane lighting (top roll bright, vertical back mid, seat top bright, front overhang shaded)!
            if y in (4, 5, 15, 16, 19):
                tone = min(len(ramp) - 1, 5)
            elif y in (12, 13, 21, 22, 23):
                tone = 2
            else:
                tone = 4 if x < 32 else 3
            if on_stitch and ((x + y) % 2 == 0):
                col = crm[5] if tone >= 4 else kin[3]  # hand-quilted running stitch!
            else:
                col = ramp[min(len(ramp) - 1, tone)]
            c.px(x, y, col)

    # Cozy Gingham Throw Pillow propped in left corner of sofa (x=8..15, y=9..16)
    for y in range(9, 17):
        span = 2 if y in (9, 16) else 3
        for x in range(11 - span, 12 + span + 1):
            if x == 11 - span or x == 12 + span or y in (9, 16):
                c.px(x, y, aka[2])
            else:
                chk = ((x + y) % 2 == 0)
                bright = (x + y <= 24)
                c.px(x, y, (wht[6] if bright else crm[4]) if chk else (aka[5] if bright else aka[4]))

    # Plump Rolled Scroll Armrests on Left (x=2..7, y=10..23) & Right (x=40..45, y=10..23)
    for is_left, ax0, ax1 in ((True, 2, 7), (False, 40, 45)):
        for y in range(10, 24):
            # Rounded outward scroll bulge at top (y=10..16), tucked slightly below (y=17..23)
            lx = ax0 if y <= 17 else (ax0 + 1 if is_left else ax0)
            rx = ax1 if y <= 17 else (ax1 if is_left else ax1 - 1)
            for x in range(lx, rx + 1):
                if x == lx or x == rx or y == 10 or y == 23:
                    col = wod[2] if (is_left and x == lx) else kin[1]
                elif y <= 13:
                    # 3/4 cylindrical top of rolled arm
                    col = wht[6] if (is_left or x <= lx + 2) else crm[5]
                elif y <= 16:
                    # Front spiral scroll face of arm
                    if (x in (lx + 2, lx + 3)) and y == 15:
                        col = kin[2]  # spiral pleat dimple
                    else:
                        col = crm[6] if x <= lx + 2 else kin[4]
                else:
                    col = crm[4] if x <= lx + 2 else kin[3]
                c.px(x, y, col)

    # Tailored Pleated Country Sofa Skirt / Valance (x=3..44, y=24..27)
    for y in range(24, 28):
        for x in range(3, 45):
            pleat = (x in (3, 11, 18, 29, 36, 44))
            if x in (3, 44) or y == 27:
                col = wod[2] if y == 27 else kin[1]
            elif y == 24:
                col = kin[2]
            elif pleat:
                col = kin[2]
            else:
                col = crm[4] if x < 28 else kin[3]
            c.px(x, y, col)

    return c


# ---------------------------------------------------------------------------
# 6. fm-w01-hom-hearth.png — 64x48 (4x3, Class A)
# 농가 거실 강돌 벽난로·장작 바구니
# ---------------------------------------------------------------------------
def draw_river_cobble_field(c: Canvas, x0: int, y0: int, x1: int, y1: int, warm_center: tuple[int, int] | None = None) -> None:
    """Render organic rounded river-stone masonry (NOT flat blocks), shaded individually from top-left."""
    stn = R["stone"]
    ibu = R["ibushi"]
    ced = R["cedar"]
    flr = R["floorwood"]
    org = R["orange"]

    # Base mortar bed
    c.rect(x0, y0, x1, y1, stn[1])

    # Staggered courses of rounded river cobbles (height 4px, varied widths 5..8px)
    row_idx = 0
    y = y0 + 1
    while y <= y1 - 2:
        ch = 3 if (row_idx % 3 == 1) else 4
        if y + ch - 1 >= y1:
            ch = max(2, y1 - y)
        x = x0 + 1 - ((row_idx % 2) * 3)
        col_idx = 0
        while x <= x1 - 1:
            cw = 5 + ((row_idx * 7 + col_idx * 5) % 4)  # 5..8 px wide
            cx0 = max(x0 + 1, x)
            cx1 = min(x1 - 1, x + cw - 1)
            cy0 = y
            cy1 = min(y1 - 1, y + ch - 1)
            if cx1 - cx0 >= 2 and cy1 - cy0 >= 1:
                # Choose cool slate, river grey, or warm sandstone cobble variety
                variety = (row_idx * 3 + col_idx * 11) % 5
                ramp = ced if variety == 0 else (ibu if variety in (1, 2) else stn)
                max_i = len(ramp) - 1
                for py in range(cy0, cy1 + 1):
                    for px_x in range(cx0, cx1 + 1):
                        # Round off cobble corners into mortar
                        is_corner = (
                            (px_x == cx0 or px_x == cx1)
                            and (py == cy0 or py == cy1)
                            and (cx1 - cx0 >= 3)
                            and (cy1 - cy0 >= 2)
                        )
                        if is_corner:
                            c.px(px_x, py, stn[1])
                            continue
                        # Warm firelight bounce near firebox opening
                        fire_warm = False
                        if warm_center is not None:
                             dist = math.hypot(px_x - warm_center[0], (py - warm_center[1]) * 1.2)
                             fire_warm = (dist < 13.5 and ((px_x + py) % 2 == 0))
                        if py == cy0 and px_x < cx1:
                            col = org[4] if fire_warm else ramp[min(max_i, 5)]
                        elif px_x == cx0 and py < cy1:
                            col = flr[4] if fire_warm else ramp[min(max_i, 4)]
                        elif py == cy1 or px_x == cx1:
                            col = ramp[2]
                        else:
                            col = flr[3] if fire_warm else ramp[3]
                        c.px(px_x, py, col)
            x += cw + 1
            col_idx += 1
        y += ch + 1
        row_idx += 1


def make_hom_hearth() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    stn = R["stone"]
    flg = R["flagstone"]
    kur = R["kuro"]
    stl = R["steel"]
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    drk = R["darkwood"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    red = R["red"]
    wht = R["white"]
    crm = R["cream"]
    mid = R["midori"]
    fol = R["foliage"]
    strw = R["straw"]
    brk = R["brick"]

    # Ground contact shadow under raised hearth slab & wicker log basket
    c.hline(4, 61, 45, drk[0])
    c.hline(5, 62, 46, drk[0])

    # --- Upper River-Stone Chimney Breast (x=12..41, y=1..14) ---
    # 3/4 top stone ledge at y=1..2
    c.hline(13, 40, 1, stn[5])
    c.hline(12, 41, 2, stn[4])
    draw_river_cobble_field(c, 12, 2, 41, 14)
    c.vline(12, 2, 14, stn[0])
    c.vline(41, 2, 14, stn[0])

    # --- Main River-Stone Fireplace Body below Mantel (x=7..46, y=20..38) ---
    draw_river_cobble_field(c, 7, 20, 46, 38, warm_center=(26, 34))
    c.vline(7, 20, 38, stn[0])
    c.vline(46, 20, 38, stn[0])

    # --- Thick Hewn Timber Mantel Shelf (x=5..48, y=14..20) in True 3/4 ---
    # Horizontal wood top plane (y=14..17) + chunky carved beam front (y=18..20)
    fill_pine_top(c, 6, 14, 47, 17, plank_h=0, warm=True)
    c.hline(6, 47, 14, cha[3])
    c.vline(5, 15, 20, drk[1])
    c.vline(48, 15, 20, drk[1])
    # Front beam face with wood grain & carved corbel brackets
    for x in range(6, 48):
        c.px(x, 18, cha[5] if x < 34 else cha[4])
        c.px(x, 19, cha[3] if (x % 5 != 0) else cha[2])
        c.px(x, 20, drk[1])
    # Timber corbels under mantel at x=9..12 and x=41..44
    for cx0 in (9, 41):
        c.rect(cx0, 21, cx0 + 3, 23, cha[3])
        c.vline(cx0, 21, 23, cha[5])
        c.vline(cx0 + 3, 21, 23, drk[1])
        c.hline(cx0, cx0 + 3, 23, drk[1])

    # Mantel Props (sitting cleanly on the 3/4 mantel top plane y=7..16!):
    # 1) Center: Antique wooden arch Mantel Clock (x=23..30, y=8..16)
    c.rect(23, 10, 30, 16, wod[2])
    c.hline(24, 29, 8, cha[5])
    c.hline(23, 30, 9, cha[4])
    c.vline(23, 10, 16, cha[4])
    c.vline(30, 10, 16, drk[0])
    c.hline(22, 31, 16, drk[1])  # clock base plinth
    # Round white clock dial + hands
    c.rect(25, 10, 28, 13, wht[6])
    c.px(26, 11, drk[0])  # clock hand
    c.px(26, 10, drk[0])
    c.px(27, 12, drk[0])
    c.hline(25, 28, 15, yel[4])  # brass pendulum window

    # 2) Left mantel prop: Terracotta pot with trailing green parlor ivy (x=8..14, y=10..19)
    c.rect(9, 13, 13, 16, aka[4])
    c.hline(9, 13, 13, aka[6])
    c.vline(13, 13, 16, aka[2])
    # Leafy crown + trailing vine hanging over mantel edge!
    for lx, ly, lcol in (
        (8, 12, mid[5]), (9, 11, fol[5]), (10, 10, fol[6]), (11, 11, mid[4]),
        (12, 10, fol[5]), (13, 12, mid[3]), (10, 12, fol[4]),
        (8, 14, fol[5]), (7, 16, mid[5]), (8, 17, fol[4]), (7, 18, mid[4]), (8, 19, fol[3]),
    ):
        c.px(lx, ly, lcol)

    # 3) Right mantel prop: Pair of brass candlesticks with cream candles (x=37..43, y=8..16)
    for sx, h_top in ((38, 9), (42, 10)):
        c.px(sx, h_top - 1, yel[5])       # tiny warm candlewick/flame glint
        c.vline(sx, h_top, 13, wht[6])    # cream taper candle
        c.vline(sx, 14, 15, yel[4])       # brass stem
        c.hline(sx - 1, sx + 1, 16, yel[5])

    # --- Arched Stone Voussoir Lintel & Deep Glowing Firebox (x=16..37, y=22..38) ---
    # Arched stone voussoirs (y=22..25)
    for x in range(16, 38):
        arch_y = 22 if (20 <= x <= 33) else (23 if (18 <= x <= 35) else 24)
        for y in range(arch_y, arch_y + 3):
            is_joint = (x in (19, 23, 27, 31, 34))
            if is_joint:
                c.px(x, y, stn[1])
            elif y == arch_y:
                c.px(x, y, stn[5] if x < 28 else stn[4])
            else:
                c.px(x, y, org[3] if (y == arch_y + 2 and 20 <= x <= 33) else stn[3])

    # Recessed dark brick firebox interior (x=17..36, y=25..38)
    for y in range(25, 39):
        for x in range(17, 37):
            if y == 25 and (x in (17, 36)):
                continue
            mortar = ((y % 2 == 0) or ((x + (y // 2) * 2) % 4 == 0))
            dist_fire = math.hypot(x - 26.5, (y - 33.5) * 1.1)
            if dist_fire < 6.5:
                col = brk[3] if not mortar else brk[1]
            elif dist_fire < 9.5:
                col = brk[1] if not mortar else kur[1]
            else:
                col = kur[0] if not mortar else kur[1]
            c.px(x, y, col)

    # Glowing Ember Bed, Crossed Split Oak Logs & Dancing Flames (x=19..34, y=27..38)
    # Bed of hot coals (y=36..38)
    for x in range(19, 35):
        c.px(x, 37, aka[5] if x % 2 == 0 else org[4])
        c.px(x, 38, red[3] if x % 3 == 0 else aka[4])
    # Crossed burning oak logs + wrought-iron andirons
    c.line(20, 36, 31, 33, drk[2])
    c.line(20, 35, 31, 32, cha[3])
    c.line(33, 36, 22, 33, drk[1])
    c.line(33, 35, 22, 32, cha[2])
    # Bright wood cut ends
    c.px(20, 35, cha[6])
    c.px(33, 35, cha[5])
    # Wrought-iron fire grate bars in front of logs
    for gx in (20, 24, 28, 32):
        c.vline(gx, 34, 38, kur[0])
        c.px(gx, 34, kur[2])
    c.hline(20, 32, 36, kur[0])

    # Crisp pixel-art flickering flames (outer red/aka -> mid orange -> bright yellow/white core)
    flame_cols = [
        (22, [34, 33, 32, 31]),
        (23, [34, 33, 32, 31, 30]),
        (24, [34, 33, 32, 30, 29]),
        (25, [34, 33, 32, 31, 30, 29, 28]),
        (26, [34, 33, 32, 31, 30, 29, 27]),
        (27, [34, 33, 32, 31, 30, 28]),
        (28, [34, 33, 32, 31, 30]),
        (29, [34, 33, 32, 31, 29]),
        (30, [34, 33, 32, 31]),
        (31, [34, 33, 32]),
    ]
    for fx, fys in flame_cols:
        top_y = min(fys)
        for fy in fys:
            if fy == top_y:
                col = aka[5] if (fx % 2 == 0) else org[4]
            elif fy >= 33 and (24 <= fx <= 29):
                col = wht[6] if (fx in (25, 26) and fy == 34) else yel[5]
            elif fy >= 31 and (23 <= fx <= 30):
                col = yel[4] if (fx + fy) % 2 == 0 else org[5]
            else:
                col = org[4] if (fx < 28) else aka[5]
            c.px(fx, fy, col)
    # Two tiny rising sparks inside firebox
    c.px(24, 27, org[5])
    c.px(29, 27, aka[6])

    # --- Raised 3/4 Flagstone Hearth Slab projecting forward (x=3..50, y=38..45) ---
    # Top stone slab plane (y=38..42) + front chiseled curb (y=43..44)
    for y in range(38, 43):
        taper = 1 if y == 38 else 0
        for x in range(3 + taper, 50 - taper + 1):
            joint = (x in (11, 20, 29, 38, 45)) or (y == 40 and (11 <= x <= 20 or 29 <= x <= 38))
            near_fire = (18 <= x <= 35 and y <= 41)
            if x in (3 + taper, 50 - taper):
                col = stn[0]
            elif joint:
                col = stn[1]
            elif y == 42:
                col = org[5] if (20 <= x <= 33) else stn[5]  # sunlit/firelit front stone lip
            elif near_fire:
                col = org[4] if ((x + y) % 3 == 0) else ced[5]
            else:
                col = stn[4] if x < 24 else flg[3]
            c.px(x, y, col)
    # Front stone curb face (y=43..44)
    for x in range(3, 51):
        joint = (x in (11, 20, 29, 38, 45))
        if x in (3, 50):
            c.px(x, 43, stn[0])
            c.px(x, 44, stn[0])
        else:
            c.px(x, 43, stn[1] if joint else flg[2])
            c.px(x, 44, stn[0])

    # Gleaming Copper Kettle resting on iron trivet on the right hearthstone (x=35..43, y=33..41)
    c.hline(36, 42, 41, kur[0])  # iron trivet feet
    for y in range(36, 41):
        span = 2 if y == 36 else 3
        for dx in range(-span, span + 1):
            kx = 39 + dx
            if abs(dx) == span or y == 40:
                col = aka[1]
            elif dx <= -1:
                col = aka[7] if (dx == -2 and y in (37, 38)) else aka[6]
            elif dx == 0:
                col = aka[5]
            else:
                col = aka[3]
            c.px(kx, y, col)
    c.hline(38, 40, 35, yel[5])  # brass lid
    c.hline(37, 41, 33, kur[1])  # arched iron handle
    c.px(36, 34, kur[1])
    c.px(42, 34, kur[1])
    c.px(35, 37, aka[6])  # copper spout pointing toward fire
    c.px(34, 36, aka[7])

    # --- Wicker Firewood Basket & Iron Poker Stand beside Hearth on Right (x=49..61, y=26..44) ---
    # Wrought-iron fireplace tool stand behind basket (x=48..51, y=24..37)
    c.vline(49, 25, 37, kur[1])
    c.px(49, 24, yel[4])  # brass finial
    c.hline(48, 50, 27, kur[2])
    c.vline(48, 28, 36, kur[2])  # hanging poker
    c.vline(50, 28, 36, stl[3])  # hanging shovel

    # Stacked split oak & birch logs overflowing top of basket (x=50..60, y=30..36)
    logs = [(52, 33), (56, 32), (59, 34), (54, 35), (58, 35)]
    for lx, ly in logs:
        # Bark cylinder running up-left + bright pale cut log end
        c.rect(lx - 2, ly - 2, lx + 1, ly, wod[3])
        c.hline(lx - 2, lx + 1, ly - 2, cha[4])
        # Cut circular log face
        c.rect(lx, ly - 1, lx + 1, ly, cha[7])
        c.px(lx + 1, ly, ced[5])
        c.px(lx - 2, ly - 2, drk[1])

    # Woven wicker log basket body (x=50..61, y=35..44)
    for y in range(35, 45):
        taper = 1 if y >= 43 else 0
        lx, rx = 50 + taper, 61 - taper
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 44:
                col = drk[1]
            elif y == 35:
                # Thick braided wicker rim
                col = cha[6] if (x % 2 == 0) else cha[4]
            else:
                # Basketweave crosshatch shading from top-left
                weave = ((x + y) % 2 == 0)
                if x <= 54:
                    col = cha[6] if weave else strw[4]
                elif x <= 58:
                    col = cha[5] if weave else cha[3]
                else:
                    col = cha[3] if weave else wod[2]
            c.px(x, y, col)
    # Wicker loop handles on basket sides
    c.px(49, 36, cha[5])
    c.px(49, 37, cha[3])
    c.px(62, 36, cha[3])
    c.px(62, 37, drk[1])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w01-hom-bed.png — 32x48 (2x3, Class A)
# 농가 침실 패치워크 이불 원목 침대
# ---------------------------------------------------------------------------
def make_hom_bed() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    drk = R["darkwood"]
    wht = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    red = R["red"]
    pnk = R["pink"]
    yel = R["yellow"]
    mid = R["midori"]
    blu = R["blue"]
    aka = R["aka"]
    kur = R["kuro"]

    # Ground contact shadow under bedframe & posts
    c.hline(4, 29, 44, drk[0])
    c.hline(3, 30, 45, drk[0])
    c.hline(5, 28, 46, drk[0])

    # --- Honey-Pine Arched Headboard & Tall Turned Rear Posts (x=3..28, y=1..15) ---
    for px0 in (3, 25):
        # Ball finial on post top (y=1..3)
        c.rect(px0, 2, px0 + 3, 15, cha[4])
        c.hline(px0 + 1, px0 + 2, 1, cha[7])
        c.px(px0 + 1, 2, cha[7])
        c.px(px0 + 2, 2, cha[6])
        c.hline(px0, px0 + 3, 4, cha[2])  # turned neck groove
        c.vline(px0, 2, 15, drk[1] if px0 == 3 else cha[5])
        if px0 == 3:
            c.vline(px0 + 1, 5, 15, cha[6])
        c.vline(px0 + 3, 2, 15, drk[1])

    # Arched carved pine headboard panel between posts (x=7..24, y=3..14)
    for x in range(7, 25):
        dist_c = abs(x - 15.5)
        arch_y = 3 if dist_c < 4.5 else (4 if dist_c < 7.5 else 5)
        for y in range(arch_y, 15):
            if y == arch_y:
                col = drk[1]
            elif y == arch_y + 1:
                col = cha[7] if x < 19 else cha[6]  # sunlit arched crest rail
            elif y == arch_y + 2:
                col = cha[3]
            else:
                groove = (x % 3 == 0)
                col = cha[3] if groove else (cha[5] if x < 18 else cha[4])
            c.px(x, y, col)

    # --- Two Fluffy Plump White Feather Pillows (x=5..15 and x=16..26, y=10..17) ---
    for px0, px1 in ((5, 15), (16, 26)):
        for y in range(10, 18):
            for x in range(px0, px1 + 1):
                is_corner = (x in (px0, px1) and y in (10, 17))
                if is_corner:
                    continue
                if x in (px0, px1) or y in (10, 17):
                    col = kin[2] if y == 17 else crm[4]
                elif y <= 12 and x <= px1 - 2:
                    col = wht[6]
                elif x == (px0 + px1) // 2 and y in (13, 14):
                    col = crm[5]  # cozy soft dimple in pillow center
                elif y >= 15 or x >= px1 - 1:
                    col = crm[4]
                else:
                    col = crm[6] if (x + y) % 3 != 0 else wht[6]
                c.px(x, y, col)

    # --- Crisp Folded Cream Sheet Turn-Down Collar with Embroidered Trim (x=3..28, y=17..20) ---
    for y in range(17, 21):
        for x in range(3, 29):
            if x in (3, 28):
                col = kin[2]
            elif y == 17:
                col = kin[3]
            elif y == 18:
                col = wht[6] if x < 23 else crm[6]
            elif y == 19:
                # Dainty rose/blue cross-stitch embroidery dots along folded sheet edge!
                col = red[4] if (x % 4 == 1) else (blu[4] if (x % 4 == 3) else crm[5])
            else:
                col = kin[2]
            c.px(x, y, col)

    # --- Cheerful Hand-Pieced Patchwork Quilt over Plump 3/4 Mattress (x=3..28, y=21..38) ---
    quilt_ramps = [red, yel, mid, blu, pnk, aka]
    for y in range(21, 39):
        for x in range(3, 29):
            if x in (3, 28):
                c.px(x, y, wod[2])
                continue
            # 4 quilt blocks across (x=4..9, 10..15, 16..21, 22..27) x 3 rows down (y=21..25, 26..30, 31..36)
            bx = (x - 4) // 6
            by = (y - 21) // 5
            lx_b = (x - 4) % 6
            ly_b = (y - 21) % 5
            is_cream_block = ((bx + by) % 3 == 1)
            ramp = kin if is_cream_block else quilt_ramps[(bx * 3 + by * 2) % len(quilt_ramps)]
            max_i = len(ramp) - 1

            # Plump rounded mattress lighting: crown bright upper-left/center, draping sides & lower tuck shaded
            if x <= 5:
                tone = min(max_i, 4)  # left curved mattress side catching soft light
            elif x >= 26 or y >= 36:
                tone = 2  # right side overhang & tuck behind footboard
            elif x < 19 and y < 31:
                tone = max_i
            else:
                tone = min(max_i, 4 if not is_cream_block else 3)

            # Tiny flower/star motif inside center of each patchwork square + dashed seam stitch
            if lx_b == 0 or ly_b == 0:
                col = (wht[6] if tone >= 4 else crm[4]) if ((x + y) % 2 == 0) else ramp[max(1, tone - 1)]
            elif lx_b == 3 and ly_b == 2:
                col = yel[5] if ramp is not yel else red[4]
            else:
                col = ramp[tone]
            c.px(x, y, col)

    # Side pine bedrail skirt peeking at y=39..41 on outer flanks
    c.hline(6, 25, 42, cha[3])
    c.hline(6, 25, 43, drk[1])

    # --- True 3/4 Honey-Pine Footboard & Turned Front Posts in Foreground (x=3..28, y=33..45) ---
    # Horizontal top rail of footboard (x=7..24, y=35..37) + vertical carved panel/spindles (y=38..42)
    c.hline(7, 24, 35, drk[1])
    c.hline(7, 24, 36, cha[7])  # 3/4 top face of footboard rail
    c.hline(7, 24, 37, cha[5])
    for y in range(38, 43):
        for x in range(7, 25):
            if y == 42:
                col = cha[5] if x < 18 else cha[4]  # bottom footboard rail
            else:
                # Spindle/panel rhythm
                spindle = (x % 3 != 0)
                col = (cha[5] if x < 17 else cha[4]) if spindle else drk[1]
            c.px(x, y, col)
    c.hline(7, 24, 43, drk[1])

    # Two turned front bedposts with ball finials standing proud at corners (x=3..6 and x=25..28, y=32..45)
    for px0 in (3, 25):
        c.hline(px0 + 1, px0 + 2, 32, cha[7])
        for y in range(33, 46):
            notch = (y in (35, 43))
            c.px(px0, y, drk[1])
            c.px(px0 + 1, y, cha[7] if (y <= 34 and not notch) else (cha[4] if notch else cha[6]))
            c.px(px0 + 2, y, cha[5] if not notch else cha[3])
            c.px(px0 + 3, y, drk[1])
        c.hline(px0, px0 + 3, 45, drk[1])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w01-hom-rocker.png — 32x32 (2x2, Class A)
# 베란다 원목 흔들의자·뜨개 바구니
# ---------------------------------------------------------------------------
def make_hom_rocker() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    drk = R["darkwood"]
    strw = R["straw"]
    red = R["red"]
    pnk = R["pink"]
    blu = R["blue"]
    yel = R["yellow"]
    wht = R["white"]
    crm = R["cream"]
    stl = R["steel"]

    # Ground contact shadow under curved rockers & yarn basket
    c.hline(3, 21, 29, drk[0])
    c.hline(4, 30, 30, drk[0])

    # --- Curved Wooden Rocker Runners on Floor (y=25..29) ---
    # Left rocker sled (x=2..9) curving gracefully from front tip (x=2, y=27) to rear tail (x=9, y=26)
    left_runner = [(2, 26), (3, 27), (4, 28), (5, 28), (6, 28), (7, 27), (8, 27), (9, 26)]
    for rx, ry in left_runner:
        c.px(rx, ry, cha[6])
        c.px(rx, ry + 1, drk[1])
    # Right rocker sled (x=14..21)
    right_runner = [(14, 26), (15, 27), (16, 28), (17, 28), (18, 28), (19, 27), (20, 27), (21, 26)]
    for rx, ry in right_runner:
        c.px(rx, ry, cha[5])
        c.px(rx, ry + 1, drk[1])

    # Turned chair legs & cross-stretchers (y=20..27)
    # Rear legs (x=7, x=15)
    c.vline(7, 20, 26, wod[3])
    c.vline(15, 20, 26, drk[2])
    c.hline(7, 15, 23, wod[2])  # rear stretcher
    # Front turned legs (x=4..5, x=17..18)
    for lx in (4, 17):
        for y in range(20, 28):
            c.px(lx, y, cha[6] if y % 3 != 0 else cha[4])
            c.px(lx + 1, y, drk[1])
    c.hline(6, 16, 24, cha[4])  # front turned rung
    c.hline(6, 16, 25, drk[1])

    # --- Arched Spindle Backrest (x=4..18, y=2..15) with Open Air Between Spindles ---
    # Arched carved crest rail (x=4..18, y=2..5)
    for x in range(4, 19):
        ay = 2 if (7 <= x <= 15) else 3
        c.px(x, ay, drk[1])
        c.px(x, ay + 1, cha[7] if x < 14 else cha[6])
        c.px(x, ay + 2, cha[4])
        c.px(x, ay + 3, drk[1])
    # Left & right turned back stiles (x=4..5 and x=17..18, y=4..15)
    for y in range(4, 16):
        c.px(4, y, drk[1])
        c.px(5, y, cha[6])
        c.px(17, y, cha[5])
        c.px(18, y, drk[1])
    # 4 delicate vertical wooden spindles (x=8, 10, 12, 14) with transparent air gaps between!
    for sx in (8, 10, 12, 14):
        for y in range(6, 15):
            c.px(sx, y, cha[6] if sx <= 10 else cha[4])

    # --- 3/4 Seat Base & Plump Tied Berry-Red Seat Cushion (x=4..18, y=14..20) ---
    # Wooden sculpted saddle seat & front apron (y=18..20)
    c.rect(4, 18, 18, 19, cha[5])
    c.hline(4, 18, 20, drk[1])
    c.px(4, 19, drk[1])
    c.px(18, 19, drk[1])
    # Plump tufted red/gingham seat cushion on top plane (x=5..17, y=14..18)
    for y in range(14, 19):
        for x in range(5, 18):
            if x in (5, 17) and y == 14:
                continue
            if x in (5, 17) or y == 14:
                col = red[1]
            elif y == 18:
                col = crm[5] if (x % 2 == 0) else red[2]  # piped seam edge
            elif (x in (9, 13)) and y == 16:
                col = wht[6]  # cute cream button tuft!
            else:
                col = red[4] if (x + y < 27) else red[3]
            c.px(x, y, col)

    # Curved Wooden Armrests & Front Scroll Supports (left x=2..5, right x=17..20, y=12..19)
    # Left armrest
    c.hline(2, 5, 12, cha[7])
    c.hline(2, 5, 13, cha[4])
    c.px(2, 13, drk[1])
    c.vline(3, 14, 18, cha[5])
    c.vline(4, 14, 18, drk[1])
    # Right armrest
    c.hline(17, 20, 12, cha[6])
    c.hline(17, 20, 13, cha[3])
    c.px(20, 13, drk[1])
    c.vline(18, 14, 18, cha[5])
    c.vline(19, 14, 18, drk[1])

    # --- Woven Wicker Knitting Basket brimming with Colorful Yarn Balls & Needles (x=20..30, y=13..29) ---
    # Two knitting needles poking diagonally up-right out of the yarn balls (y=13..18)
    c.line(25, 18, 29, 13, stl[5])
    c.px(29, 13, red[4])  # red needle cap knob
    c.line(24, 18, 30, 15, stl[4])
    c.px(30, 15, red[4])

    # 3 plump round balls of wool yarn nestled in basket top (y=16..22)
    # 1) Rose pink yarn ball (cx=23, cy=19)
    c.ellipse(23.0, 19.0, 2.3, 2.1, pnk[3])
    c.px(22, 18, pnk[5])
    c.px(23, 18, pnk[4])
    c.px(23, 20, pnk[2])
    # 2) Cornflower blue yarn ball (cx=27, cy=19)
    c.ellipse(27.0, 19.2, 2.3, 2.1, blu[3])
    c.px(26, 18, blu[5])
    c.px(27, 18, blu[4])
    c.px(28, 20, blu[2])
    # 3) Buttercup yellow yarn ball peeking behind (cx=25, cy=17)
    c.ellipse(25.0, 17.3, 2.1, 1.8, yel[4])
    c.px(24, 16, yel[5])
    c.px(25, 17, yel[5])

    # Round woven wicker basket body (x=20..30, y=20..29)
    for y in range(20, 30):
        taper = 1 if y >= 28 else 0
        lx, rx = 20 + taper, 30 - taper
        for x in range(lx, rx + 1):
            if x == lx or x == rx or y == 29:
                col = drk[1]
            elif y == 20:
                # Braided straw rim
                col = strw[5] if (x % 2 == 0) else cha[5]
            elif y == 21:
                col = cha[3]
            else:
                weave = ((x + y) % 2 == 0)
                if x <= 24:
                    col = strw[4] if weave else cha[6]
                elif x <= 27:
                    col = cha[5] if weave else strw[3]
                else:
                    col = cha[3] if weave else wod[2]
            c.px(x, y, col)
    # Trailing pink yarn strand draping playfully over front of basket!
    c.px(23, 21, pnk[4])
    c.px(22, 22, pnk[5])
    c.px(22, 23, pnk[4])
    c.px(23, 24, pnk[3])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w01-hom-pantry.png — 48x48 (3x3, Class A)
# 저장실 피클·잼·감자 원목 선반
# ---------------------------------------------------------------------------
def make_hom_pantry() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    drk = R["darkwood"]
    strw = R["straw"]
    wht = R["white"]
    crm = R["cream"]
    kin = R["kinari"]
    stl = R["steel"]
    gls = R["glass"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    grn = R["green"]
    mid = R["midori"]
    blu = R["blue"]
    aka = R["aka"]
    kur = R["kuro"]

    # Ground contact shadow
    c.hline(5, 44, 45, drk[0])
    c.hline(4, 45, 46, drk[0])

    # Rear corner uprights (set slightly inward in 3/4: x=7..8 and x=36..37, y=2..43)
    for rx in (7, 36):
        for y in range(2, 44):
            c.px(rx, y, wod[2])
            c.px(rx + 1, y, drk[1])
    # Diagonal wooden X-brace behind shelves for open-frame farmhouse pantry realism!
    c.line(8, 8, 36, 38, wod[2])
    c.line(36, 8, 8, 38, wod[2])

    # Helper to draw one 3/4 horizontal pine shelf board (depth 4px top plane + 2px front lip)
    def draw_shelf(y_top: int) -> None:
        fill_pine_top(c, 5, y_top, 39, y_top + 3, plank_h=0, warm=True)
        c.hline(5, 39, y_top, cha[3])
        c.hline(5, 39, y_top + 4, cha[5])
        c.hline(5, 39, y_top + 5, drk[1])

    # --- 4 Open Pine Shelves (bottom-to-top painter's order for clean overlap) ---
    # Shelf 4 (Bottom shelf: y=38..43, items y=31..41)
    draw_shelf(38)
    # Plump tied burlap potato sack on bottom-left (x=8..19, y=30..41)
    for y in range(32, 42):
        span = 4 if y in (32, 41) else 5
        for dx in range(-span, span + 1):
            sx = 13 + dx
            if abs(dx) == span or y == 41:
                col = wod[2]
            elif y <= 34:
                # Open folded burlap cuff revealing golden Russet potatoes inside!
                col = cha[6] if (dx + y) % 2 == 0 else yel[3]
            else:
                weave = ((sx + y) % 2 == 0)
                col = (strw[4] if weave else cha[5]) if dx <= 0 else (strw[3] if weave else cha[3])
            c.px(sx, y, col)
    c.hline(10, 16, 35, red[3])  # red twine sack tie
    # Individual round potatoes mounded in mouth of sack (y=30..33)
    for px_x, py in ((11, 31), (13, 30), (15, 31), (12, 32), (14, 32)):
        c.ellipse(px_x, py, 1.5, 1.2, cha[6])
        c.px(px_x - 1, py - 1, yel[4])

    # Slatted wooden root-vegetable crate on bottom-right (x=22..36, y=32..41)
    # Carrots & golden onions peeking above crate slats!
    for cx, col_r in ((24, org), (27, org), (30, yel), (33, aka)):
        c.ellipse(cx, 33, 1.6, 1.4, col_r[4])
        c.px(cx, 31, grn[4])  # leafy carrot top
    c.rect(22, 34, 36, 41, cha[4])
    c.outline_rect(22, 34, 36, 41, drk[1])
    c.hline(23, 35, 36, drk[2])  # gap between crate slats
    c.hline(23, 35, 39, drk[2])
    c.hline(23, 35, 35, cha[6])
    c.hline(23, 35, 38, cha[5])

    # Shelf 3 (Dry goods & flour canisters: y=26..31, items y=19..29)
    draw_shelf(26)
    # Large white ceramic "FLOUR" & "SUGAR" canisters with cork lids (x=8..14, x=16..21)
    for cx0, cw, ch_h, lbl_col in ((8, 6, 8, blu[3]), (16, 5, 7, red[3])):
        y0 = 29 - ch_h
        for y in range(y0 + 1, 29):
            for x in range(cx0, cx0 + cw):
                if x == cx0 or x == cx0 + cw - 1 or y == 28:
                    col = kin[2]
                elif x == cx0 + 1:
                    col = wht[6]
                elif x == cx0 + cw - 2:
                    col = crm[4]
                else:
                    col = crm[6]
                c.px(x, y, col)
        # Colored stripe & label band
        c.hline(cx0 + 1, cx0 + cw - 2, y0 + 4, lbl_col)
        # Warm cork/wood lid
        c.hline(cx0 + 1, cx0 + cw - 2, y0, cha[6])
        c.hline(cx0, cx0 + cw - 1, y0 + 1, cha[4])
    # Large glass jar of golden rolled oats / pasta (x=23..28, y=21..28)
    draw_mason_jar(c, 23, 21, 5, 8, yel, cloth_top=False)
    # Stacked tin pantry cans on right (x=30..36, y=22..28)
    for tx in (30, 34):
        c.rect(tx, 23, tx + 2, 28, stl[4])
        c.hline(tx, tx + 2, 23, stl[6])
        c.hline(tx, tx + 2, 25, red[4] if tx == 30 else blu[4])
        c.vline(tx + 2, 24, 28, stl[2])

    # Shelf 2 (Canned pickles & jewel-toned preserves: y=14..19, items y=8..17)
    draw_shelf(14)
    draw_mason_jar(c, 8, 10, 5, 7, grn, cloth_top=False)     # crunchy dill pickles
    draw_mason_jar(c, 14, 11, 4, 6, mid, cloth_top=False)    # pickled green tomatoes
    draw_mason_jar(c, 19, 10, 5, 7, red, cloth_top=True)     # spiced strawberry preserves
    draw_mason_jar(c, 25, 11, 4, 6, org, cloth_top=True)     # peach halves in syrup
    draw_mason_jar(c, 30, 10, 5, 7, aka, cloth_top=False)    # apple butter crock jar

    # Shelf 1 (Top crown shelf: y=3..8, items sitting on top y=1..6)
    draw_shelf(3)
    # Woven storage basket + stoneware vinegar jug + dried sage bundle on top shelf!
    # Wicker basket (x=8..17, y=1..6)
    for y in range(2, 7):
        for x in range(8, 18):
            if x in (8, 17) or y in (2, 6):
                col = wod[2] if y > 2 else cha[5]
            else:
                col = strw[4] if (x + y) % 2 == 0 else cha[5]
            c.px(x, y, col)
    # Stoneware cider/oil jug with loop handle (x=21..26, y=1..6)
    c.ellipse(23.5, 4.0, 2.5, 2.3, ced[5])
    c.hline(22, 25, 2, cha[4])
    c.px(23, 1, cha[6])  # cork stopper
    c.px(26, 3, ced[4])
    # Wicker bread/herb tray on top-right (x=29..36, y=2..6)
    c.rect(29, 3, 36, 6, cha[5])
    c.outline_rect(29, 3, 36, 6, wod[2])
    c.hline(30, 35, 2, mid[5])  # dried green herbs peeking out
    c.px(32, 1, mid[6])

    # --- Front Sturdy Honey-Pine Corner Uprights (x=4..6 and x=38..40, y=2..45) ---
    for fx in (4, 38):
        c.hline(fx, fx + 2, 2, cha[7])
        for y in range(3, 46):
            c.px(fx, y, drk[1] if fx == 4 else cha[5])
            c.px(fx + 1, y, cha[6] if fx == 4 else cha[4])
            c.px(fx + 2, y, drk[1])
        c.hline(fx, fx + 2, 45, drk[1])

    # --- Hanging Braided Strings of Golden Onions & White Garlic on Right Post (x=40..46, y=8..28) ---
    c.px(40, 8, kur[2])  # iron hook on right upright
    c.vline(42, 8, 25, strw[3])  # braided hemp rope
    # Clustering round golden-skin onions along the braid (x=40..46, y=10..23)
    onions = [
        (41, 11, cha), (44, 12, yel),
        (41, 15, yel), (44, 16, cha),
        (42, 19, cha), (44, 20, aka),
        (42, 23, crm), (44, 24, wht),  # white garlic bulbs at bottom!
    ]
    for ox, oy, oramp in onions:
        c.ellipse(ox, oy, 1.8, 1.6, oramp[min(len(oramp) - 1, 5)])
        c.px(ox - 1, oy - 1, oramp[min(len(oramp) - 1, 6)])
        c.px(ox + 1, oy + 1, oramp[2])
    # Wispy dry root tuft at bottom of garlic string
    c.px(42, 26, strw[4])
    c.px(43, 27, strw[3])

    # Hanging bundle of dried sage/rosemary on left upright (x=1..4, y=10..20) for asymmetric cozy silhouette!
    c.px(4, 10, kur[2])
    c.px(3, 11, red[4])  # tied with red kitchen twine
    for hy in range(12, 20):
        hw = 1 if hy >= 18 else 2
        for hx in range(3 - hw, 4):
            if hy == 19 and hx == 1:
                continue
            c.px(hx, hy, mid[5] if (hx + hy) % 2 == 0 else mid[3])

    return c


# ---------------------------------------------------------------------------
# 10. fm-w01-hom-rug-dc.png — 48x32 (3x2, Class C, decal=true)
# 농가 실내 타원형 꼬임 러그(바닥) — Walkable flat braided country wool rug
# ---------------------------------------------------------------------------
def make_hom_rug_dc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    mid = R["midori"]
    mos = R["moss"]
    aka = R["aka"]
    brk = R["brick"]
    kin = R["kinari"]
    crm = R["cream"]
    strw = R["straw"]
    cha = R["cha"]
    wod = R["wood"]

    cx, cy = 23.5, 15.5
    rx, ry = 21.5, 13.5

    # Concentric braided wool rings (from center 0.0 to outer edge 1.0)
    # Calm walkable lightness profile — NO vertical extrusion wall, NO heavy cast shadow!
    bands: list[tuple[float, list[RGBA], tuple[int, int, int]]] = [
        (0.20, aka, (4, 5, 6)),     # Center rust wool core
        (0.36, kin, (3, 4, 5)),     # Inner cream oatmeal braid
        (0.52, mid, (3, 4, 5)),     # Inner sage green braid
        (0.67, strw, (3, 4, 5)),    # Warm flax/wheat wool braid
        (0.81, brk, (3, 4, 5)),     # Country rust-rose braid
        (0.94, mid, (2, 4, 5)),     # Outer sage/pine green wool braid
        (1.00, wod, (2, 3, 3)),     # Low-profile warm wool binding edge
    ]

    for y in range(c.h):
        for x in range(c.w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.sqrt(dx * dx + dy * dy)
            if r > 1.0:
                continue

            # Select concentric wool band
            chosen_ramp = wod
            tones = (2, 3, 3)
            band_idx = 0
            for b_i, (r_max, ramp, t_tup) in enumerate(bands):
                if r <= r_max:
                    chosen_ramp = ramp
                    tones = t_tup
                    band_idx = b_i
                    break

            if band_idx == len(bands) - 1:
                # Calm warm wool whip-stitched outer edge (with tiny cream whip-stitches every 4 steps)
                ang_step = int((math.atan2(dy, dx) + math.pi) * 14.0)
                if ang_step % 5 == 0:
                    col = kin[3]
                else:
                    col = wod[3] if (dx + dy < 0) else wod[2]
                c.px(x, y, col)
                continue

            # Tangential twisted 3-strand braid pattern along the oval ring!
            theta = math.atan2(dy, dx)
            circum_phase = int(round((theta + math.pi) * (8.0 + band_idx * 4.0)))
            radial_phase = int(round(r * 26.0))
            twist = (circum_phase + (radial_phase % 2) * 2) % 4

            # Gentle top-left ambient daylight bias (calm walkable contrast)
            sun_bias = (-dx * 0.4 - dy * 0.6)
            if twist == 0:
                idx = tones[0]  # tuck stitch between braids
            elif twist in (1, 2):
                idx = tones[2] if (twist == 1 and sun_bias > -0.25) else tones[1]
            else:
                idx = tones[1] if sun_bias > 0.1 else tones[0]

            # Occasional heather wool fleck for cozy hand-spun rag-rug texture
            if (x * 7 + y * 13 + band_idx * 5) % 19 == 0 and band_idx not in (0, 6):
                col = crm[4] if chosen_ramp is not kin else cha[5]
            else:
                col = chosen_ramp[idx]
            c.px(x, y, col)

    # Subtle 1px braided wool fringe tufts at far left (x=1) and far right (x=46) oval tips
    for fy in (14, 16, 17):
        if fy != 15:
            c.px(1, fy, strw[4])
            c.px(46, fy, strw[3])
    c.px(1, 15, kin[4])
    c.px(46, 15, kin[3])

    return c


# ---------------------------------------------------------------------------
# Batch Registry, Strict Buffer Verification & 5x2 4x QA Preview Builder
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w01-hom-stove", 3, 2, "Class A", make_hom_stove),
    ("fm-w01-hom-table", 3, 2, "Class A", make_hom_table),
    ("fm-w01-hom-cupbd", 3, 3, "Class A", make_hom_cupbd),
    ("fm-w01-hom-sink", 3, 2, "Class A", make_hom_sink),
    ("fm-w01-hom-sofa", 3, 2, "Class A", make_hom_sofa),
    ("fm-w01-hom-hearth", 4, 3, "Class A", make_hom_hearth),
    ("fm-w01-hom-bed", 2, 3, "Class A", make_hom_bed),
    ("fm-w01-hom-rocker", 2, 2, "Class A", make_hom_rocker),
    ("fm-w01-hom-pantry", 3, 3, "Class A", make_hom_pantry),
    ("fm-w01-hom-rug-dc", 3, 2, "Class C (decal)", make_hom_rug_dc),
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
    cell_w, cell_h = 300, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 26, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "FM01 Farm Valley - Batch fm01_b09 Farmhouse Kitchen, Living & Bedroom Furniture (4x QA + 1x | farm-valley.json)",
        fill=(228, 236, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 38, 46, 255),
            outline=(58, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 54, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 63, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(86, 98, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 52, 62, 255),
            outline=(88, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 242, 246, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 22),
            f"{wt}x{ht} ({sw}x{sh}px) | {fcls}",
            fill=(154, 168, 184, 255),
        )

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
