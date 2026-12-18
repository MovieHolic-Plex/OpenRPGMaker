#!/usr/bin/env python3
"""Blank-slate 1-Pass Carbon Medium pixel-art generator for Modern Objects 2000 — c19_b09.

Category 19 (`c19_vehicles_garage`), Batch `c19_b09`:
주차타워·자동차전시장·렌터카·도로시설 10종 (16px grid, locked to `fable-city.json`, binary alpha, 0px #000000).
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PALETTE_PATH = ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    raw = json.loads(path.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in raw.items():
        cols: list[RGBA] = []
        for h in hex_list:
            s = h.strip()
            rgb = (int(s[1:3], 16), int(s[3:5], 16), int(s[5:7], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden in ramp {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


P = load_ramps(PALETTE_PATH)


class Canvas:
    """Strict binary-alpha, palette-locked integer pixel canvas."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[CLEAR for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, outline: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_ellipse(self, cx: float, cy: float, rx: float, ry: float, color_fn: Callable[[int, int, float, float], RGBA | None]) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx if rx > 0 else 0.0
                ny = (y - cy) / ry if ry > 0 else 0.0
                if nx * nx + ny * ny <= 1.0:
                    col = color_fn(x, y, nx, ny)
                    if col is not None:
                        self.set(x, y, col)

    def to_image(self) -> Image.Image:
        im = Image.new("RGBA", (self.w, self.h), CLEAR)
        flat: list[RGBA] = [c for row in self.px for c in row]
        im.putdata(flat)
        return im


# ---------------------------------------------------------------------------
# 1. mo2k-c19-showroom-turntbl (4x2 = 64x32, Form-Class A)
# Sleek dealership glossy white circular LED-rimmed vehicle display turntable
# platform beside an angled glass spec stand.
# ---------------------------------------------------------------------------
def gen_showroom_turntbl() -> Canvas:
    cv = Canvas(64, 32)
    wht = P["white"]
    cw = P["coolwhite"]
    stl = P["steel"]
    gls = P["glass"]
    tel = P["teal"]
    kur = P["kuro"]
    blu = P["blue"]

    # Ground contact shadow under turntable (cx=24.5, cy=19.5, rx=22.5, ry=10)
    def sh_fn(x: int, y: int, nx: float, ny: float) -> RGBA:
        return kur[1] if (x + y) % 2 == 0 else kur[0]

    cv.fill_ellipse(25.0, 20.0, 22.8, 10.2, sh_fn)

    # Cylindrical front skirt of the turntable podium (5px tall vertical thickness!)
    cx, cy = 24.0, 14.0
    rx, ry = 22.0, 9.5
    skirt_h = 5
    for x in range(2, 47):
        nx = (x - cx) / rx
        if abs(nx) <= 1.0:
            dy = ry * math.sqrt(max(0.0, 1.0 - nx * nx))
            y_front = int(round(cy + dy))
            for sy in range(y_front, y_front + skirt_h + 1):
                depth_t = sy - y_front
                if depth_t == skirt_h:
                    # Continuous sleek dark-steel circular skirt base rim
                    cv.set(x, sy, stl[1] if abs(nx) < 0.7 else kur[1])
                elif depth_t == skirt_h - 1 and abs(x - 24) % 7 in (0, 1, 2) and abs(nx) < 0.78:
                    # Recessed floor-wash LED slots set cleanly inside lower skirt!
                    cv.set(x, sy, tel[4] if nx < 0.2 else gls[4])
                elif depth_t == 0:
                    # Glowing cyan/teal LED perimeter ring right under upper lip!
                    if nx < -0.35:
                        cv.set(x, sy, gls[6])
                    elif nx < 0.35:
                        cv.set(x, sy, tel[5])
                    else:
                        cv.set(x, sy, gls[4])
                else:
                    # Cylindrical white/pearl podium wall shaded left-to-right
                    if nx < -0.55:
                        c = cw[3]
                    elif nx < -0.1:
                        c = wht[5] if depth_t == 1 else wht[4]
                    elif nx < 0.35:
                        c = cw[3] if depth_t < 3 else cw[2]
                    elif nx < 0.72:
                        c = cw[2] if depth_t < 3 else cw[1]
                    else:
                        c = stl[2]
                    cv.set(x, sy, c)
        # Left & right vertical tangent edges of cylinder
        if x in (2, 46):
            cv.vline(x, 14, 19, stl[1] if x == 46 else cw[1])

    # Glossy white circular top deck of the turntable (3/4 foreshortened ellipse)
    def top_deck_fn(x: int, y: int, nx: float, ny: float) -> RGBA:
        r2 = nx * nx + ny * ny
        # Outer brushed aluminum bezel ring + LED halo
        if r2 >= 0.87:
            if ny < 0:
                return stl[2] if r2 >= 0.94 else cw[4]
            return gls[6] if nx < 0.2 else tel[4]
        # Inner rotation seam ring
        if 0.44 <= r2 <= 0.50:
            return cw[2] if (nx + ny) > 0 else cw[3]
        # Center brushed chrome rotor cap
        if r2 <= 0.055:
            return wht[6] if (nx + ny) < 0 else stl[4]
        if r2 <= 0.09:
            return stl[2]
        # Subtle twin tire-positioning anti-slip strips across the turntable
        if y in (11, 12, 16, 17) and 9 <= x <= 38 and r2 < 0.75:
            if (x % 3 == 0):
                return cw[3]
            return cw[4] if y in (11, 16) else wht[4]
        # Glossy white showroom lacquer finish with diagonal specular reflection bands
        diag = (x - 24) + (y - 14) * 2
        if -10 <= diag <= -4 or 6 <= diag <= 9:
            return wht[6]
        if -14 <= diag <= 12:
            return wht[5]
        if nx + ny < -0.2:
            return wht[5]
        if nx + ny > 0.55:
            return cw[4]
        return wht[4]

    cv.fill_ellipse(cx, cy, rx, ry, top_deck_fn)

    # Right side: Angled glass dealership spec stand / lectern (x=49..62, y=5..29)
    # Ground shadow for spec stand
    cv.rect(50, 28, 62, 30, kur[0])
    cv.hline(51, 61, 27, kur[1])

    # Weighted brushed-steel rectangular plinth base (Form-Class A/B 3/4 plinth)
    cv.rect(50, 23, 60, 25, stl[5])  # 3px 3/4 top face
    cv.hline(50, 60, 23, stl[3])
    cv.hline(51, 59, 24, cw[4])
    cv.hline(50, 60, 25, stl[6])     # 1px front bevel highlight
    cv.rect(50, 26, 60, 28, stl[2])  # 3px vertical front face
    cv.hline(51, 56, 26, stl[3])
    cv.vline(50, 23, 28, stl[1])
    cv.vline(60, 23, 28, kur[1])

    # Angled central chrome pillar post
    for y in range(15, 24):
        cv.set(53, y, stl[1])
        cv.set(54, y, stl[5])
        cv.set(55, y, stl[6] if y < 20 else stl[4])
        cv.set(56, y, stl[3])
        cv.set(57, y, kur[2])

    # Slanted 3/4 illuminated glass spec sheet tablet (x=48..61, y=5..15)
    # Outer anodized aluminum bezel + 2px front thickness lip
    cv.box(48, 5, 61, 14, stl[1], fill=gls[1])
    cv.hline(49, 60, 5, stl[5])      # top frame highlight
    cv.hline(48, 61, 14, stl[5])     # front lower bezel highlight
    cv.hline(48, 61, 15, stl[2])     # front thickness underside
    cv.set(48, 5, CLEAR)
    cv.set(61, 5, CLEAR)
    cv.set(49, 5, stl[4])
    cv.set(60, 5, stl[3])

    # Illuminated glass spec card surface inside frame (x=49..60, y=6..13)
    cv.rect(49, 6, 60, 13, gls[2])
    # Top brand header bar
    cv.hline(50, 59, 7, blu[4])
    cv.set(50, 7, wht[6])
    cv.set(51, 7, wht[6])
    # Spec data bars + performance bar chart + emerald EV efficiency badge
    cv.hline(50, 55, 9, wht[6])
    cv.hline(57, 59, 9, tel[5])
    cv.hline(50, 54, 11, gls[5])
    cv.hline(56, 59, 11, tel[4])
    cv.hline(50, 57, 12, gls[4])
    # Crisp diagonal glass reflection streak
    cv.line(51, 12, 57, 6, gls[6])
    cv.set(55, 8, wht[6])
    cv.set(56, 7, wht[6])

    return cv


# ---------------------------------------------------------------------------
# 2. mo2k-c19-dealer-color-wl (3x3 = 48x48, Form-Class B)
# Upscale auto showroom wall displaying gleaming curved car-paint color frog
# chips, leather upholstery swatches, and alloy wheel samples.
# ---------------------------------------------------------------------------
def gen_dealer_color_wl() -> Canvas:
    cv = Canvas(48, 48)
    kur = P["kuro"]
    stl = P["steel"]
    wht = P["white"]
    cw = P["coolwhite"]
    crm = P["cream"]
    ced = P["cedar"]
    dwd = P["darkwood"]
    fwd = P["floorwood"]
    red = P["red"]
    blu = P["blue"]
    grn = P["green"]
    org = P["orange"]
    yel = P["yellow"]
    nav = P["navy"]
    aka = P["aka"]
    gls = P["glass"]

    # Ground contact shadow
    cv.rect(3, 45, 46, 46, kur[0])
    cv.vline(46, 8, 46, kur[0])

    # 1) Top architectural canopy cap (Form-Class B: 6px deep 3/4 top plane y=2..7)
    cv.rect(2, 2, 45, 7, kur[3])
    cv.hline(2, 45, 2, kur[1])
    cv.hline(3, 44, 3, kur[4])  # sunlit rear-top edge
    # Recessed brushed-steel LED driver channel on top roof
    cv.rect(7, 4, 40, 6, kur[2])
    cv.hline(8, 39, 5, stl[3])
    for lx in (11, 20, 28, 37):
        cv.rect(lx, 4, lx + 2, 5, stl[4])
    cv.vline(2, 2, 44, kur[1])
    cv.vline(45, 2, 44, kur[0])
    # Front cornice edge (1px bright metal) + warm LED valance bar
    cv.hline(3, 44, 8, stl[5])
    cv.hline(3, 44, 9, crm[6])   # glowing gallery track-light strip
    cv.hline(3, 44, 10, crm[4])  # warm upper wall wash

    # 2) Showroom Display Wall Backboard (y=11..30, x=3..44)
    cv.rect(3, 11, 44, 30, wht[4])
    # Subtle warm gallery lighting gradient (brighter top, soft mid below)
    cv.rect(3, 11, 44, 14, wht[5])
    cv.rect(3, 27, 44, 30, wht[3])
    # Architectural charcoal divider mullion separating paint/leather bay & alloy wheel bay
    cv.vline(30, 10, 30, kur[2])
    cv.vline(31, 10, 30, stl[3])
    # Framing side trim
    cv.vline(3, 10, 30, kur[2])
    cv.vline(44, 10, 30, kur[2])

    # Helper: draw a sculpted 5x4 curved car-paint "speedform frog" chip
    def draw_paint_frog(px: int, py: int, ramp: list[RGBA], hi: RGBA) -> None:
        # Subtle drop shadow on gallery backboard
        cv.hline(px + 1, px + 4, py + 4, wht[2])
        cv.set(px + 5, py + 2, wht[2])
        cv.set(px + 5, py + 3, wht[2])
        # Sculpted aerodynamic blister dome (5x4)
        cv.hline(px + 1, px + 3, py, ramp[1])
        cv.set(px, py + 1, ramp[1])
        cv.set(px + 1, py + 1, hi)        # clearcoat specular glint
        cv.set(px + 2, py + 1, hi)
        cv.set(px + 3, py + 1, ramp[4])
        cv.set(px + 4, py + 1, ramp[2])
        cv.set(px, py + 2, ramp[1])
        cv.set(px + 1, py + 2, ramp[4])
        cv.set(px + 2, py + 2, ramp[3])
        cv.set(px + 3, py + 2, ramp[3])
        cv.set(px + 4, py + 2, ramp[1])
        cv.hline(px + 1, px + 3, py + 3, ramp[0])
        cv.set(px + 2, py + 3, ramp[2])

    # 8 gleaming car-paint frog chips (2 rows x 4 cols, x=5..28, y=12..21)
    row1 = [
        (5, red, red[5]),
        (11, blu, blu[5]),
        (17, grn, grn[5]),
        (23, org, yel[5]),
    ]
    row2 = [
        (5, cw, wht[6]),
        (11, stl, wht[6]),
        (17, nav, nav[5]),
        (23, ced, crm[6]),
    ]
    for fx, rmp, hi in row1:
        draw_paint_frog(fx, 12, rmp, hi)
    for fx, rmp, hi in row2:
        draw_paint_frog(fx, 17, rmp, hi)

    # Brushed chrome hanger rail for leather upholstery swatches (y=22)
    cv.hline(5, 28, 22, stl[4])
    for hx in (7, 13, 19, 25):
        cv.set(hx, 22, stl[6])

    # 4 quilted leather upholstery swatches hanging at y=23..29
    swatches = [
        (5, fwd),   # Cognac Saddle Tan
        (11, dwd),  # Espresso Nappa
        (17, crm),  # Ivory Cream Leather
        (23, aka),  # Bordeaux Burgundy Leather
    ]
    for sx, rmp in swatches:
        hi_idx = min(len(rmp) - 1, 5)
        mid_idx = min(len(rmp) - 1, 3)
        sh_idx = min(len(rmp) - 1, 1)
        cv.rect(sx, 23, sx + 4, 28, rmp[mid_idx])
        # Top clip & stitched quilted diamond texture
        cv.hline(sx, sx + 4, 23, rmp[hi_idx])
        cv.set(sx + 2, 23, stl[5])
        for yy in range(24, 29):
            cv.set(sx, yy, rmp[hi_idx] if yy < 27 else rmp[mid_idx])
            cv.set(sx + 4, yy, rmp[sh_idx])
        # Quilted stitch pixels
        cv.set(sx + 1, 25, rmp[hi_idx])
        cv.set(sx + 3, 25, rmp[sh_idx])
        cv.set(sx + 2, 26, rmp[sh_idx])
        cv.set(sx + 1, 27, rmp[hi_idx])
        # Folded bottom corner & drop shadow
        cv.hline(sx + 1, sx + 4, 29, wht[1])

    # Right bay (x=32..43, y=11..30): Dark carbon presentation backing + 2 Alloy Wheel Rim samples
    cv.rect(32, 11, 43, 29, kur[1])
    cv.box(32, 11, 43, 29, kur[2])

    def draw_alloy_wheel(cx_w: int, cy_w: int, gold_lip: bool = False) -> None:
        # 8x8 circular multi-spoke forged wheel sample (x: cx_w-3..cx_w+4, y: cy_w-3..cy_w+4)
        for dy in range(-3, 5):
            for dx in range(-3, 5):
                d2 = (dx - 0.5) ** 2 + (dy - 0.5) ** 2
                if d2 <= 13.0:
                    x, y = cx_w + dx, cy_w + dy
                    if d2 >= 8.2:
                        # Machined alloy outer rim flange
                        if gold_lip:
                            cv.set(x, y, yel[5] if (dx + dy) < 0 else yel[3])
                        else:
                            cv.set(x, y, wht[6] if (dx + dy) < 0 else stl[4])
                    elif d2 <= 1.5:
                        # Center hub cap emblem
                        cv.set(x, y, blu[4] if not gold_lip else red[4])
                    else:
                        # 5-spoke star pattern vs dark barrel + red brake caliper peek
                        if dx in (0, 1) or dy in (0, 1) or (dx == dy):
                            cv.set(x, y, cw[5] if not gold_lip else stl[5])
                        elif dx == 2 and dy in (-1, -2):
                            cv.set(x, y, red[4])  # red sport brake caliper!
                        else:
                            cv.set(x, y, kur[0])

    draw_alloy_wheel(37, 15, gold_lip=False)
    draw_alloy_wheel(37, 24, gold_lip=True)

    # 3) Lower Showroom Credenza / Sample Drawer Base (Form-Class B thick lower box!)
    # 5px deep 3/4 horizontal quartz & walnut counter top (y=31..35)
    cv.rect(2, 31, 45, 35, wht[5])
    cv.hline(3, 44, 31, cw[3])   # rear wall joint shadow
    cv.hline(3, 44, 35, wht[6])  # crisp 1px front counter edge highlight!
    # Open bespoke trim catalog book + swatch fan lying in 3/4 perspective on counter top
    cv.rect(8, 32, 19, 34, nav[2])
    cv.rect(9, 32, 13, 33, wht[6])
    cv.rect(14, 32, 18, 33, crm[5])
    cv.set(10, 32, blu[4])
    cv.set(16, 32, red[4])
    cv.set(17, 32, org[4])
    # Mini color fan deck on right of counter
    cv.hline(26, 30, 33, grn[4])
    cv.hline(27, 31, 32, yel[4])
    cv.set(26, 33, stl[5])

    # 1px under-counter eave shadow (y=36)
    cv.hline(3, 44, 36, ced[2])

    # Vertical walnut & white credenza drawer front face (y=37..44)
    cv.rect(3, 37, 44, 43, ced[4])
    # 3 wide architectural drawer fronts
    for dx0, dx1 in ((4, 16), (18, 29), (31, 43)):
        cv.rect(dx0, 37, dx1, 42, ced[5])
        cv.hline(dx0, dx1, 37, ced[6])      # top bevel of drawer
        cv.hline(dx0 + 2, dx1 - 2, 38, stl[5])  # sleek recessed aluminum finger pull
        cv.hline(dx0, dx1, 40, ced[3])      # mid horizontal grain
        cv.hline(dx0, dx1, 42, ced[2])      # bottom drawer shadow
    # Recessed dark plinth toe-kick (y=44)
    cv.rect(3, 44, 44, 45, kur[1])

    return cv


# ---------------------------------------------------------------------------
# 3. mo2k-c19-mech-park-door (4x3 = 64x48, Form-Class A)
# Urban Korean mechanical elevator parking-tower steel sliding gate flanked by
# glowing green 'IN/OUT' arrow LEDs and steel turntable edge.
# ---------------------------------------------------------------------------
def gen_mech_park_door() -> Canvas:
    cv = Canvas(64, 48)
    kur = P["kuro"]
    stl = P["steel"]
    con = P["concrete"]
    kaw = P["kawara"]
    grn = P["green"]
    tel = P["teal"]
    blu = P["blue"]
    wht = P["white"]
    cw = P["coolwhite"]
    yel = P["yellow"]
    org = P["orange"]
    red = P["red"]
    gls = P["glass"]
    asp = P["asphalt"]

    # Ground asphalt shadow
    cv.rect(2, 44, 62, 46, kur[0])

    # 1) Massive 3/4 Portal Roof Slab (Form-Class A: 7px horizontal top plane y=1..7)
    cv.rect(2, 1, 61, 7, stl[4])
    cv.hline(2, 61, 1, stl[2])
    cv.hline(3, 60, 2, stl[5])
    # Roof cladding panel seams + mechanical exhaust louver hatch on top
    for sx in (14, 26, 37, 49):
        cv.vline(sx, 2, 7, stl[3])
        cv.vline(sx + 1, 2, 7, stl[5])
    cv.rect(20, 3, 43, 5, stl[2])
    for lx in range(22, 42, 3):
        cv.hline(lx, lx + 1, 4, stl[5])
    # Crisp 1px front roof cornice edge (y=8) + 1px overhang shadow (y=9)
    cv.hline(2, 61, 8, stl[6])
    cv.hline(2, 61, 9, kur[1])

    # 2) Portal Header Fascia Beam (y=10..15, x=2..61)
    cv.rect(2, 10, 61, 15, kaw[2])
    cv.hline(3, 60, 10, kaw[3])
    # Blue Korean Parking 'P' square emblem on left of header (x=13..18, y=10..14)
    cv.rect(13, 10, 18, 14, blu[3])
    cv.hline(13, 18, 10, blu[4])
    # Pixel 'P' inside emblem
    cv.vline(15, 11, 13, wht[6])
    cv.set(16, 11, wht[6])
    cv.set(17, 11, wht[6])
    cv.set(17, 12, wht[6])
    cv.set(16, 12, wht[6])

    # Center Electronic LED Overhead Matrix Banner (x=20..50, y=10..14)
    cv.box(20, 10, 50, 14, kur[0], fill=kur[0])
    # Glowing emerald green '주차타워 / IN·OUT' pixel dots & arrows on header LED
    for gx in (22, 23, 25, 27, 28, 31, 32, 34, 36, 37, 41, 42, 44, 46, 48):
        cv.set(gx, 11, grn[5] if gx < 39 else org[4])
        cv.set(gx, 12, grn[4] if gx < 39 else yel[5])
    cv.hline(22, 37, 13, grn[3])
    cv.hline(41, 48, 13, org[3])

    # Yellow-and-charcoal height-clearance hazard chevron bar at lintel (y=15, x=12..51)
    for x in range(12, 52):
        cv.set(x, 15, yel[4] if ((x // 2) % 2 == 0) else kur[1])

    # 3) Left & Right Flanking Brushed-Steel Portal Pillars (x=2..12 and x=51..61, y=10..42)
    for px0, px1, is_left in ((2, 12, True), (51, 61, False)):
        cv.rect(px0, 15, px1, 41, stl[3])
        cv.vline(px0, 8, 42, kur[1])
        cv.vline(px1, 15, 42, kur[1])
        # Vertical bevel lighting on steel pilaster
        cv.vline(px0 + 1, 10, 41, stl[5] if is_left else stl[4])
        cv.vline(px1 - 1, 15, 41, stl[2] if is_left else stl[1])

        # Recessed tall LED arrow signal totem panel (y=17..32)
        tx0, tx1 = px0 + 2, px1 - 2
        cv.box(tx0, 17, tx1, 32, stl[1], fill=kur[0])
        cx_t = (tx0 + tx1) // 2  # 7 on left, 56 on right

        if is_left:
            # Top mini 'IN' green pixels (y=18..20)
            cv.vline(cx_t - 2, 18, 20, grn[5])
            cv.vline(cx_t, 18, 20, grn[5])
            cv.set(cx_t + 1, 19, grn[4])
            cv.vline(cx_t + 2, 18, 20, grn[5])
            # Bright glowing green ENTRY DOWN/INWARD ARROW (y=22..29)
            cv.vline(cx_t, 22, 28, grn[5])
            cv.vline(cx_t - 1, 22, 27, grn[4])
            cv.vline(cx_t + 1, 22, 27, grn[4])
            cv.hline(cx_t - 2, cx_t + 2, 26, grn[5])
            cv.hline(cx_t - 1, cx_t + 1, 27, grn[5])
            cv.set(cx_t, 28, tel[5])
            # Active photo-sensor amber lens at bottom
            cv.hline(cx_t - 1, cx_t + 1, 30, org[4])
        else:
            # Top mini 'OUT' emerald/amber indicator + glowing UP/OUT arrow (y=18..28)
            cv.hline(cx_t - 2, cx_t + 2, 19, grn[4])
            # Glowing green UPWARD/OUT arrow
            cv.set(cx_t, 21, tel[5])
            cv.hline(cx_t - 1, cx_t + 1, 22, grn[5])
            cv.hline(cx_t - 2, cx_t + 2, 23, grn[5])
            cv.vline(cx_t, 22, 27, grn[5])
            cv.vline(cx_t - 1, 24, 27, grn[4])
            cv.vline(cx_t + 1, 24, 27, grn[4])
            # Red safety standby dot at y=30
            cv.hline(cx_t - 1, cx_t + 1, 30, red[4])

            # Ticket / keypad control box on right pillar (y=34..37)
            cv.box(tx0, 33, tx1, 37, stl[1], fill=stl[4])
            cv.rect(tx0 + 1, 34, tx1 - 1, 35, gls[5])
            cv.set(tx0 + 1, 36, grn[5])
            cv.set(tx1 - 1, 36, org[4])

        # Yellow/charcoal corner bumper guards at pillar base (y=38..42)
        for yy in range(38, 43):
            c_b = yel[4] if (yy % 2 == 0) else kur[1]
            cv.hline(px0 + 1, px0 + 2, yy, c_b)
            cv.hline(px1 - 2, px1 - 1, yy, c_b)

    # 4) Recessed Bi-Parting Ribbed Steel Elevator Sliding Gate (x=13..50, y=16..40)
    # Deep 2px portal soffit shadow at top & left reveal shadow for genuine 3/4 depth!
    cv.rect(13, 16, 50, 17, kur[0])
    cv.rect(13, 18, 50, 40, stl[3])
    cv.vline(13, 16, 40, kur[1])  # left pilaster cast shadow onto recessed door

    # Twin sliding door leaves (left: 14..31, right: 32..50) + center rubber seal (x=31..32)
    for y in range(18, 41):
        rel = (y - 18) % 4
        if rel == 0:
            row_c = stl[5]
        elif rel in (1, 2):
            row_c = stl[4] if rel == 1 else stl[3]
        else:
            row_c = stl[2]
        cv.hline(14, 30, y, row_c)
        cv.hline(33, 50, y, row_c)
        # Subtle brushed metallic diagonal sheen across steel panels
        sh_x1 = 18 + (40 - y) // 2
        sh_x2 = 37 + (40 - y) // 2
        if 14 <= sh_x1 <= 29 and rel in (0, 1):
            cv.set(sh_x1, y, stl[6])
            cv.set(sh_x1 + 1, y, stl[5])
        if 34 <= sh_x2 <= 49 and rel in (0, 1):
            cv.set(sh_x2, y, stl[6])

    # Center vertical rubber safety meeting edge
    cv.vline(31, 17, 40, kur[1])
    cv.vline(32, 17, 40, kur[2])

    # Twin horizontal wire-glass safety inspection windows (y=21..25)
    for wx0, wx1 in ((17, 27), (36, 46)):
        cv.box(wx0, 21, wx1, 25, stl[1], fill=gls[1])
        cv.hline(wx0 + 1, wx1 - 1, 22, gls[2])
        cv.hline(wx0 + 1, wx1 - 1, 24, gls[3])
        # Diagonal glass glint
        cv.line(wx0 + 2, 24, wx0 + 5, 22, gls[6])
        cv.line(wx0 + 6, 24, wx0 + 8, 22, gls[4])

    # Orange safety caution stripe across lower door leaves (y=32..33)
    cv.hline(15, 29, 32, org[4])
    cv.hline(15, 29, 33, org[3])
    cv.hline(34, 49, 32, org[4])
    cv.hline(34, 49, 33, org[3])
    # Center white reflective notches on orange stripe
    for nx in (19, 25, 38, 44):
        cv.set(nx, 32, wht[6])
        cv.set(nx + 1, 32, wht[6])

    # 5) Bottom Foreshortened Steel Turntable Apron Edge (y=41..46, x=8..55)
    cv.rect(3, 41, 60, 44, asp[2])
    cv.hline(3, 60, 41, kur[1])  # door bottom track groove

    def apron_fn(x: int, y: int, nx: float, ny: float) -> RGBA | None:
        if y < 41:
            return None
        r2 = nx * nx + ny * ny
        if r2 >= 0.86:
            return yel[4] if (x % 3 != 0) else kur[1]  # yellow safety rim
        if 0.70 <= r2 < 0.86:
            return stl[2]
        # Heavy brushed-steel radial turntable plates + dual tire guide tracks
        if x in (20, 21, 42, 43):
            return stl[2] if x in (20, 42) else stl[3]
        if x == 31 or abs(x - 31) == (y - 40) * 3:
            return stl[3]  # radial steel plate sector seam
        if y == 42 and 16 <= x <= 47:
            return stl[5]
        return stl[5] if (x < 30 and (x + y) % 5 == 0) else stl[4]

    cv.fill_ellipse(31.5, 41.0, 22.5, 5.6, apron_fn)
    # 1px front vertical step lip of steel turntable apron
    for x in range(11, 53):
        for y in range(46, 41, -1):
            if cv.get(x, y) != CLEAR and cv.get(x, y) != kur[0]:
                if y + 1 < 48:
                    cv.set(x, y + 1, stl[1])
                break

    return cv


# ---------------------------------------------------------------------------
# 4. mo2k-c19-garage-charge-wl (2x2 = 32x32, Form-Class B)
# Clean white-and-emerald apartment underground-garage wallbox AC EV charger
# with coiled black J1772 cable and glowing green ring.
# ---------------------------------------------------------------------------
def gen_garage_charge_wl() -> Canvas:
    cv = Canvas(32, 32)
    kur = P["kuro"]
    stl = P["steel"]
    wht = P["white"]
    cw = P["coolwhite"]
    grn = P["green"]
    tel = P["teal"]
    gls = P["glass"]
    org = P["orange"]

    # Ground/lower contact shadow
    cv.rect(6, 29, 27, 30, kur[0])

    # Top galvanized steel power conduit pipe entering top of wallbox (x=13..16, y=1..5)
    cv.rect(13, 1, 16, 4, stl[3])
    cv.vline(13, 1, 4, stl[1])
    cv.vline(14, 1, 4, stl[5])
    cv.vline(16, 1, 4, kur[2])
    cv.hline(12, 17, 1, stl[4])  # conduit clamp

    # Apartment EV-zone emerald & steel mounting backplate (x=4..25, y=3..27)
    cv.rect(4, 3, 25, 5, grn[3])     # 3px 3/4 top bevel of mounting board
    cv.hline(4, 25, 3, grn[1])
    cv.hline(5, 24, 4, grn[4])
    cv.hline(4, 25, 5, grn[5])
    cv.rect(4, 6, 25, 27, grn[2])    # emerald mounting plate face
    cv.vline(4, 3, 27, grn[0])
    cv.vline(25, 3, 27, kur[1])
    cv.hline(4, 25, 27, grn[0])

    # Coiled Black J1772 Charging Cable (3 thick concentric loops draped around box & lower hook!)
    # Left & bottom thick cable loops (drawn partly behind and partly in front of lower box)
    def draw_cable_ring(cx_c: float, cy_c: float, rx_c: float, ry_c: float, y_min: int) -> None:
        for y in range(y_min, 30):
            for x in range(2, 29):
                nx = (x - cx_c) / rx_c
                ny = (y - cy_c) / ry_c
                r = math.sqrt(nx * nx + ny * ny)
                if 0.68 <= r <= 1.04:
                    # 3-ring coiled rubber shading
                    band = int((r - 0.68) / 0.12)
                    if band == 1:
                        c = kur[4] if ny < 0.3 else kur[3]  # specular rubber ridge
                    elif r < 0.75 or r > 0.96:
                        c = kur[0]
                    else:
                        c = kur[2] if (x + y) % 2 == 0 else kur[1]
                    cv.set(x, y, c)

    draw_cable_ring(14.5, 20.5, 10.5, 8.5, 15)

    # Main Sleek White-and-Emerald Wallbox Enclosure (x=7..22, y=5..22, Form-Class B: 4px 3/4 top!)
    # Drop shadow of wallbox onto mounting plate
    cv.vline(23, 7, 23, grn[0])
    cv.hline(8, 23, 23, kur[0])

    # 4px deep 3/4 top face of glossy white wallbox (y=5..8)
    cv.rect(7, 5, 22, 8, wht[5])
    cv.hline(8, 21, 5, cw[2])        # back edge
    cv.hline(8, 21, 6, wht[6])       # sunlit top dome
    cv.hline(8, 21, 7, grn[4])       # emerald top accent inlay stripe
    cv.hline(7, 22, 8, wht[6])       # crisp 1px front upper edge highlight!
    cv.set(7, 5, CLEAR)
    cv.set(22, 5, CLEAR)

    # Front vertical glossy white body (y=9..22, x=7..22)
    cv.rect(7, 9, 22, 22, wht[4])
    cv.vline(7, 6, 22, cw[1])
    cv.vline(8, 9, 21, wht[6])       # glossy left chamfer
    cv.vline(21, 9, 21, cw[3])
    cv.vline(22, 6, 22, cw[0])
    cv.hline(8, 21, 22, cw[1])

    # Inset piano-black tempered glass face panel (x=9..20, y=10..20)
    cv.rect(9, 10, 20, 20, kur[1])
    cv.hline(9, 20, 10, kur[0])
    cv.vline(9, 10, 20, kur[0])
    # Top mini OLED kW status bar ("7.4kW")
    cv.hline(11, 15, 11, gls[6])
    cv.set(17, 11, grn[5])
    cv.set(18, 11, grn[4])

    # Glowing Emerald-Green Circular LED Charging Ring (center 14.5, 16.0)
    for y in range(12, 20):
        for x in range(10, 19):
            d = math.sqrt((x - 14.5) ** 2 + (y - 16.0) ** 2)
            if 2.2 <= d <= 3.55:
                cv.set(x, y, tel[5] if (x + y) < 30 else grn[5])
            elif 1.65 <= d < 2.2:
                cv.set(x, y, grn[2])
            elif d < 1.65:
                cv.set(x, y, kur[0])  # crisp dark hollow ring interior!
    # Single crisp green ready pixel at center of dark ring
    cv.set(14, 16, tel[5])
    cv.set(15, 15, grn[4])

    # Bottom stainless cable cradle hook (x=13..16, y=23..26)
    cv.rect(13, 23, 16, 25, stl[4])
    cv.hline(13, 16, 23, stl[6])
    cv.hline(13, 16, 26, stl[1])

    # Right-side angled J1772 Charging Gun Nozzle docked in side holster (x=23..29, y=12..21)
    # Holster cup
    cv.rect(23, 14, 27, 19, stl[2])
    cv.hline(23, 27, 14, stl[5])
    # Ergonomic white & emerald J1772 plug handle angled upward-right
    cv.rect(24, 12, 28, 16, wht[5])
    cv.hline(24, 27, 12, wht[6])
    cv.hline(25, 28, 13, grn[4])     # emerald release latch button
    cv.set(28, 14, cw[2])
    cv.set(27, 17, wht[4])
    cv.set(28, 17, cw[2])
    # Flexible strain-relief boot connecting bottom of J1772 handle to coiled black cable
    cv.line(27, 18, 25, 22, kur[1])
    cv.line(26, 18, 24, 22, kur[3])
    cv.set(27, 19, kur[0])

    return cv


# ---------------------------------------------------------------------------
# 5. mo2k-c19-bike-locker-box (3x2 = 48x32, Form-Class A)
# Weatherproof brushed-steel and green municipal bicycle security locker box
# with numbered doors and bike pictogram.
# ---------------------------------------------------------------------------
def gen_bike_locker_box() -> Canvas:
    cv = Canvas(48, 32)
    kur = P["kuro"]
    stl = P["steel"]
    grn = P["green"]
    wht = P["white"]
    cw = P["coolwhite"]
    gls = P["glass"]
    nav = P["navy"]
    org = P["orange"]

    # Ground contact shadow
    cv.rect(3, 29, 46, 30, kur[0])
    cv.vline(46, 14, 30, kur[0])

    # 1) Deep 3/4 Weatherproof Municipal Green Roof (Form-Class A: 9px top plane y=3..11!)
    cv.rect(2, 3, 45, 11, grn[3])
    cv.hline(2, 45, 3, grn[1])
    cv.hline(3, 44, 4, grn[4])   # sunlit rear roof ridge
    cv.rect(3, 5, 44, 7, grn[3])
    cv.rect(3, 8, 44, 10, grn[2])  # slight weather-drainage pitch toward front
    # Left-top sunlight highlight zone
    cv.rect(4, 4, 18, 6, grn[4])
    # Standing waterproof roof seam ribs at x=15, x=23, x=32
    for rx in (14, 23, 33):
        cv.vline(rx, 4, 11, grn[4])
        cv.vline(rx + 1, 4, 11, grn[1])
    # Flush solar IoT smart-lock power panel in middle of roof (x=20..27, y=5..9)
    cv.box(20, 5, 27, 9, stl[4], fill=nav[1])
    cv.hline(21, 26, 6, nav[3])
    cv.vline(23, 6, 8, stl[3])
    cv.set(22, 6, gls[5])

    # Crisp 1px front roof overhang edge (y=12) + 1px deep eave shadow (y=13)
    cv.hline(2, 45, 12, grn[5])
    cv.vline(2, 3, 12, grn[1])
    cv.vline(45, 3, 12, grn[0])
    cv.hline(3, 44, 13, kur[1])

    # 2) Front Vertical Municipal Green Frame & Brushed-Steel Locker Doors (y=14..28)
    cv.rect(3, 14, 44, 28, grn[2])
    cv.vline(3, 13, 28, grn[0])
    cv.vline(44, 13, 28, kur[1])
    cv.vline(4, 14, 27, grn[3])

    # Central smart rental kiosk narrow column (x=22..25, y=14..27)
    cv.rect(22, 14, 25, 27, grn[1])
    cv.rect(23, 15, 24, 19, gls[5])  # touch screen
    cv.set(23, 15, wht[6])
    cv.set(23, 21, grn[5])           # green ready LED
    cv.set(24, 21, org[4])           # card tap LED
    cv.rect(23, 23, 24, 25, stl[4])  # QR plate

    # Two Brushed-Steel Locker Bay Doors: Bay 01 (x=5..20), Bay 02 (x=27..42)
    def draw_locker_door(x0: int, x1: int, num: int) -> None:
        cv.box(x0, 14, x1, 27, stl[1], fill=stl[4])
        # Brushed stainless horizontal & diagonal metallic sheen
        for yy in range(15, 27):
            base = stl[5] if yy < 19 else (stl[4] if yy < 24 else stl[3])
            cv.hline(x0 + 1, x1 - 1, yy, base)
            diag_x = x0 + 3 + (26 - yy)
            if x0 + 1 <= diag_x <= x1 - 2:
                cv.set(diag_x, yy, stl[6])
                if diag_x + 1 <= x1 - 2:
                    cv.set(diag_x + 1, yy, stl[5])

        # Green municipal header band inside door with crisp number '1' or '2'
        cv.rect(x0 + 1, 15, x0 + 5, 18, grn[2])
        # Digit '0' (2x3) + '1'/'2'
        cv.set(x0 + 2, 16, wht[6])
        cv.set(x0 + 2, 17, wht[6])
        if num == 1:
            cv.vline(x0 + 4, 15, 17, wht[6])
        else:
            cv.set(x0 + 3, 15, wht[6])
            cv.set(x0 + 4, 15, wht[6])
            cv.set(x0 + 4, 16, wht[6])
            cv.set(x0 + 3, 17, wht[6])
            cv.set(x0 + 4, 17, wht[6])

        # Crisp High-Contrast Municipal Bicycle Pictogram on door (wheels + frame + handlebar)
        bx = x0 + 6 if num == 1 else x0 + 7
        by = 19
        # Subtle green vinyl decal backing strip behind bike icon for crisp readability
        cv.rect(bx - 1, by, bx + 7, by + 4, grn[2])
        cv.hline(bx - 1, bx + 7, by, grn[3])
        # Rear wheel (2x2) & front wheel (2x2) in crisp white
        cv.rect(bx, by + 2, bx + 1, by + 3, wht[6])
        cv.rect(bx + 5, by + 2, bx + 6, by + 3, wht[6])
        cv.set(bx, by + 3, cw[4])
        cv.set(bx + 6, by + 3, cw[4])
        # Diamond bike frame + saddle + handlebars in bright white
        cv.set(bx + 2, by + 1, wht[6])
        cv.set(bx + 3, by + 1, wht[6])
        cv.set(bx + 4, by + 1, wht[6])
        cv.set(bx + 3, by + 2, wht[6])
        cv.set(bx + 1, by, grn[5])      # saddle accent
        cv.set(bx + 5, by, wht[6])      # handlebar

        # Electronic T-handle lock on inner edge
        hx = x1 - 3 if num == 1 else x0 + 2
        cv.rect(hx, 20, hx + 1, 23, stl[1])
        cv.set(hx, 21, stl[6])
        cv.set(hx + 1, 21, grn[5])

        # Bottom weatherproof ventilation louvers (y=25..26)
        for lx in range(x0 + 3, x1 - 3, 3):
            cv.hline(lx, lx + 1, 25, stl[2])
            cv.hline(lx, lx + 1, 26, stl[1])

    draw_locker_door(5, 20, 1)
    draw_locker_door(27, 42, 2)

    # Heavy galvanized anchor base rail & bolted leveling feet (y=28..29)
    cv.hline(3, 44, 28, stl[2])
    for fx in (5, 21, 26, 42):
        cv.rect(fx, 28, fx + 2, 29, stl[1])
        cv.set(fx + 1, 28, stl[4])

    return cv


# ---------------------------------------------------------------------------
# 6. mo2k-c19-scooter-dock-ch (3x2 = 48x32, Form-Class C)
# Modern charcoal-and-lime shared micro-mobility docking rail charging two
# docked electric kick-scooters with glowing green status LEDs.
# ---------------------------------------------------------------------------
def gen_scooter_dock_ch() -> Canvas:
    cv = Canvas(48, 32)
    kur = P["kuro"]
    stl = P["steel"]
    fol = P["foliage"]
    grn = P["green"]
    wht = P["white"]
    gls = P["glass"]
    red = P["red"]

    # 1) Low-profile tactile rubber wheel-guide dock pads on ground (3 slots, open space between!)
    # Form-Class C: thin 2px floor pads + cast pipe shadows, NOT a solid concrete block!
    cv.hline(4, 44, 18, kur[0])  # cast shadow directly under horizontal charging bar

    slot_xs = [9, 23, 36]
    for idx, sx in enumerate(slot_xs):
        # 3/4 rubber floor wheel tray (x=sx..sx+7, y=18..24)
        cv.rect(sx, 18, sx + 7, 23, kur[2])
        cv.hline(sx, sx + 7, 18, kur[3])
        cv.hline(sx, sx + 7, 24, kur[0])  # 1px thin front lip
        cv.vline(sx + 8, 19, 24, kur[0])
        # Recessed wheel groove + lime chevron marker inside empty slot 3 (and visible margins)
        cv.rect(sx + 2, 19, sx + 5, 22, kur[1])
        cv.set(sx + 1, 20, fol[5])
        cv.set(sx + 6, 20, fol[5])
        if idx == 2:
            # Open 3rd dock clearly shows inductive wheel clamp jaws & lime guide arrow!
            cv.hline(sx + 2, sx + 5, 17, stl[4])
            cv.vline(sx + 2, 16, 19, stl[5])
            cv.vline(sx + 5, 16, 19, stl[3])
            cv.set(sx + 3, 21, fol[6])
            cv.set(sx + 4, 21, fol[5])
            cv.set(sx + 3, 22, fol[5])

    # 2) Tubular Charcoal-and-Lime Charging Dock Rail (Form-Class C: 3px cylinder pipe y=14..16)
    cv.hline(4, 43, 14, kur[4])   # top cylindrical highlight of rail
    cv.hline(4, 43, 15, kur[2])   # mid cylinder tone
    cv.hline(4, 43, 16, kur[1])   # bottom cylinder shadow

    # Four dock support posts: tall end bollards (x=4, x=42) + low-profile mid stanchions (x=19, x=33)
    for px, y_top in ((4, 9), (19, 13), (33, 13), (42, 9)):
        cv.rect(px, y_top, px + 2, 18, kur[2])
        cv.vline(px, y_top, 18, kur[4])
        cv.vline(px + 2, y_top, 18, kur[0])
        if y_top == 9:
            # 2px top cap on end bollard post with lime ring
            cv.hline(px, px + 2, 8, fol[6])
            cv.hline(px, px + 2, 9, fol[4])
        else:
            cv.hline(px, px + 2, 13, kur[4])
        # Flanged foot plate bolted to pavement
        cv.hline(px - 1, px + 3, 18, stl[3])
        cv.hline(px - 1, px + 3, 19, kur[0])

    # Three Dock Charging Port Pods along the rail (with glowing green status LEDs!)
    for idx, sx in enumerate(slot_xs):
        cx_p = sx + 3
        cv.rect(cx_p - 2, 12, cx_p + 2, 16, kur[1])
        cv.hline(cx_p - 2, cx_p + 2, 12, fol[5])  # lime top trim
        # Glowing green status LED bar!
        cv.set(cx_p - 1, 13, grn[5])
        cv.set(cx_p, 13, fol[6] if idx < 2 else grn[5])
        cv.set(cx_p + 1, 13, grn[4])
        # Inductive charge coupler collar
        cv.hline(cx_p - 1, cx_p + 1, 16, stl[4])

    # 3) Two Docked Shared Electric Kick-Scooters in 3/4 View (Slots 1 & 2!)
    # Angled in 3/4 so front wheel sits locked in dock at (sx+3, y=17..21),
    # tall angled stem rises to y=3..5 with 3/4 T-handlebars,
    # and lime-and-charcoal deck extends forward-right to rear wheel at (sx+7, y=24..29)!
    def draw_docked_scooter(sx: int, variant: int) -> None:
        fw_x = sx + 3
        # Ground projection shadow under deck & rear wheel (Form-Class C depth shadow!)
        cv.line(fw_x, 22, fw_x + 5, 29, kur[0])
        cv.line(fw_x + 1, 22, fw_x + 6, 29, kur[0])
        cv.rect(fw_x + 3, 28, fw_x + 8, 30, kur[0])

        # Front wheel tucked into inductive dock clamp (y=16..21)
        cv.rect(fw_x - 1, 17, fw_x + 1, 21, kur[0])
        cv.set(fw_x, 19, stl[5])        # alloy hub
        cv.hline(fw_x - 1, fw_x + 1, 16, fol[5])  # lime front mudguard

        # 3/4 Standing Footboard Deck stretching from front fork (fw_x, 20) to rear wheel (fw_x+5, 27)
        for step in range(7):
            dx = fw_x + (step * 4) // 6
            dy = 20 + step
            # 3px wide 3/4 grip-tape top plane + 1px lime chassis side rail + 1px dark underside
            cv.set(dx - 1, dy, fol[5])        # left lime rail
            cv.set(dx, dy, kur[3])            # charcoal grip-tape top
            cv.set(dx + 1, dy, kur[2])        # grip-tape top right
            cv.set(dx + 2, dy, fol[6] if step in (2, 3, 4) else fol[4])  # bright lime right bevel!
            cv.set(dx - 1, dy + 1, kur[1])    # chassis thickness
            cv.set(dx, dy + 1, fol[4])

        # Kickstand tucked on left
        cv.set(fw_x + 1, 25, stl[4])
        cv.set(fw_x, 26, stl[2])

        # Rear wheel & lime rear fender + red LED brake tail-light (y=24..29)
        rw_x = fw_x + 5
        cv.rect(rw_x - 1, 25, rw_x + 2, 29, kur[0])
        cv.set(rw_x, 27, stl[5])
        cv.set(rw_x + 1, 26, kur[2])
        cv.hline(rw_x - 1, rw_x + 1, 24, fol[5])  # lime rear fender
        cv.set(rw_x + 2, 25, red[4])              # red brake tail reflector!

        # Slanted Steering Column Stem rising from front fork (fw_x, 16) up to (fw_x - 1, 4)
        for sy in range(5, 17):
            st_x = fw_x - 1 if sy < 11 else fw_x
            # Lime battery tube on lower stem, charcoal upper stem
            if sy >= 10:
                cv.set(st_x, sy, fol[6] if variant == 0 else fol[5])
                cv.set(st_x + 1, sy, fol[3])
            else:
                cv.set(st_x, sy, kur[4])
                cv.set(st_x + 1, sy, kur[1])
        # Charging coil cable connecting dock port to scooter stem
        cv.set(fw_x + 1, 15, kur[0])
        cv.set(fw_x + 2, 14, kur[2])

        # 3/4 T-Bar Handlebars at top (y=3..5, spanning 7px with angled perspective!)
        hx = fw_x - 1
        # Left grip (slightly higher/further in 3/4: y=3..4)
        cv.hline(hx - 3, hx - 2, 3, kur[2])
        cv.hline(hx - 3, hx - 2, 4, kur[0])
        # Center IoT smart dashboard pod + white LED headlight
        cv.rect(hx - 1, 3, hx + 1, 5, kur[1])
        cv.set(hx, 3, gls[6])           # glowing IoT display
        cv.set(hx - 1, 4, wht[6])       # front LED headlight
        cv.set(hx + 1, 4, fol[6])       # lime brand badge
        # Right grip + handbrake lever (slightly lower/closer in 3/4: y=4..5)
        cv.hline(hx + 2, hx + 4, 4, kur[3])
        cv.hline(hx + 2, hx + 4, 5, kur[1])
        cv.set(hx + 3, 6, stl[5])       # silver brake lever

    draw_docked_scooter(slot_xs[0], 0)
    draw_docked_scooter(slot_xs[1], 1)

    # Rightmost standalone QR/Tap Smart Kiosk Sign on post 4 (x=40..46, y=4..12)
    cv.box(40, 4, 46, 11, kur[1], fill=wht[5])
    cv.hline(40, 46, 4, fol[5])
    cv.hline(41, 45, 5, fol[6])
    # Mini QR grid + green tap icon
    cv.set(42, 7, kur[1])
    cv.set(44, 7, kur[1])
    cv.set(43, 8, kur[1])
    cv.hline(42, 44, 9, grn[4])

    return cv


# ---------------------------------------------------------------------------
# 7. mo2k-c19-car-cover-parked (4x2 = 64x32, Form-Class A, urbanClass: car-side)
# Urban standard 4x2 parked sedan draped neatly in a soft pleated metallic-silver
# waterproof fabric car cover revealing wheels below (body width 56~60px, clear
# 3/4 roof + hood folds, grounded tire contact shadow).
# ---------------------------------------------------------------------------
def gen_car_cover_parked() -> Canvas:
    cv = Canvas(64, 32)
    kur = P["kuro"]
    stl = P["steel"]
    cw = P["coolwhite"]
    wht = P["white"]
    org = P["orange"]
    asp = P["asphalt"]

    # Total body width: x=3..60 -> 58px wide (strictly within 56..60px car-side gold standard!)
    # Facing RIGHT (trunk on left x=3..15, cabin x=15..45, hood/nose on right x=45..60),
    # matching the 3/4 camera angle of `mc-prop-kr-porter-blue-r.png`!

    # 1) Grounded Opaque Underbody & Tire Contact Shadow (y=26..30)
    cv.hline(6, 58, 27, asp[0])
    cv.rect(5, 28, 60, 29, kur[0])
    cv.hline(8, 57, 30, kur[0])

    # 2) Rear & Front Wheels Peeking Below the Elasticized Cover Hem (cy=24.5, r=4.6 -> y=20..29)
    def draw_wheel(cx_w: int) -> None:
        for y in range(20, 30):
            for x in range(cx_w - 5, cx_w + 6):
                d = math.sqrt((x - cx_w) ** 2 + (y - 24.5) ** 2)
                if d <= 4.7:
                    if d >= 3.1:
                        # Dark rubber tire tread
                        cv.set(x, y, kur[2] if (y < 24 and x < cx_w) else (kur[1] if d < 4.1 else kur[0]))
                    elif d <= 1.1:
                        # Center lug hub
                        cv.set(x, y, kur[1])
                    else:
                        # 5-spoke machined alloy wheel rim
                        if x == cx_w or y in (24, 25) or (x - cx_w) == (y - 24):
                            cv.set(x, y, stl[6] if y <= 24 else stl[4])
                        else:
                            cv.set(x, y, stl[2])

    draw_wheel(16)  # Rear sedan wheel
    draw_wheel(48)  # Front sedan wheel

    # 3) Sedan Silhouette Upper & Lower Envelope (x=3..60)
    def top_y(x: int) -> int:
        # Rear bumper & trunk deck (x=3..15)
        if x == 3:
            return 14
        if x == 4:
            return 12
        if 5 <= x <= 13:
            return 11
        # C-pillar rear window slope up to roof (x=14..19)
        if x == 14:
            return 10
        if x == 15:
            return 8
        if x == 16:
            return 7
        if x == 17:
            return 6
        if x in (18, 19):
            return 5
        # Roof top plane (x=20..37) + tiny shark-fin antenna pocket at x=21..22
        if x in (21, 22):
            return 3
        if 20 <= x <= 37:
            return 4
        # A-pillar / windshield slope down to hood (x=38..46)
        if x in (38, 39):
            return 5
        if x == 40:
            return 6
        if x == 41:
            return 7
        if x == 42:
            return 8
        if x == 43:
            return 9
        if x == 44:
            return 10
        if x in (45, 46):
            return 11
        # 3/4 Hood top plane sloping gently to front nose (x=47..60)
        if 47 <= x <= 53:
            return 12
        if 54 <= x <= 57:
            return 13
        if x == 58:
            return 14
        if x == 59:
            return 15
        return 17  # x == 60 front bumper nose

    def bot_y(x: int) -> int:
        # Elasticized cover skirt drapes low at bumpers/rocker & arches slightly over tires
        if x in (3, 60):
            return 22
        if x in (4, 59):
            return 23
        # Slight upward arch over rear wheel (x=12..20) & front wheel (x=44..52) so rims show!
        if 12 <= x <= 20:
            dist = abs(x - 16)
            return 22 if dist <= 2 else 23
        if 44 <= x <= 52:
            dist = abs(x - 48)
            return 22 if dist <= 2 else 23
        # Mid-door & bumper low pleated skirt
        return 24

    # Fill base metallic-silver fabric body with 3/4 top-plane vs side-drape separation!
    # Notice where the front roof-rail/shoulder fold line sits in 3/4 view:
    def shoulder_y(x: int) -> int:
        # Separation between 3/4 horizontal top surfaces (trunk, roof, windshield, hood)
        # and the vertical/pleated side body drape facing the viewer!
        if x <= 14:
            return 15  # 4px deep 3/4 trunk top plane (y=11..14)
        if 15 <= x <= 19:
            return 15 - (x - 14)  # C-pillar fold connecting trunk shoulder to roof rail
        if 20 <= x <= 38:
            return 10  # 6px deep 3/4 roof top plane (y=4..9), front roof rail at y=10!
        if 39 <= x <= 46:
            return 10 + ((x - 38) * 6) // 8  # A-pillar edge down to hood fender crease
        return 16 if x <= 55 else 17  # 4~5px deep 3/4 hood top plane (y=12..16)!

    for x in range(3, 61):
        ty = top_y(x)
        by = bot_y(x)
        sy = shoulder_y(x)
        for y in range(ty, by + 1):
            if y == ty:
                # Soft fabric upper silhouette contour (material-colored, NO black box!)
                c = cw[1] if x > 40 else cw[2]
            elif y < sy:
                # 3/4 TOP PLANES (Trunk top, Roof top, Sloped Windshield, Hood top)
                if 20 <= x <= 38:
                    # Sunlit 3/4 Roof Top Surface
                    if y in (4, 5) and 22 <= x <= 35:
                        c = wht[6]
                    elif (x + y * 2) % 9 in (0, 1):
                        c = cw[3]  # subtle taut roof fabric tension ripple
                    else:
                        c = cw[5] if y < 8 else cw[4]
                elif 39 <= x <= 46:
                    # Stretched Windshield Fabric Plane (diagonal tension folds!)
                    fold = (x - 39) - (y - 6)
                    if fold in (0, 1):
                        c = wht[6]
                    elif fold in (2, -2):
                        c = cw[3]
                    else:
                        c = cw[4]
                elif x > 46:
                    # 3/4 Foreshortened Hood Top Plane (y=12..16)
                    if y == ty + 1 and x < 57:
                        c = wht[6]
                    elif (x - y) % 6 == 0:
                        c = cw[3]  # hood fabric crease
                    else:
                        c = cw[5] if y <= 14 else cw[4]
                else:
                    # 3/4 Trunk Deck Top Plane (x=4..19)
                    c = cw[5] if y <= 12 else cw[4]
            elif y == sy:
                # Crisp 1px 3/4 Shoulder / Roof-Rail / Fender Fold Highlight!
                c = wht[6] if 6 <= x <= 57 else cw[4]
            elif y == by:
                # Elasticized dark-silver bottom cinch hem + shadow over tires
                c = stl[1] if (11 <= x <= 21 or 43 <= x <= 53) else stl[2]
            elif y == by - 1:
                # Elasticized gather stitch line right above bottom hem
                c = cw[1] if (x in (8, 11, 22, 26, 35, 40, 54)) else cw[2]
            else:
                # SIDE DRAPE (Greenhouse windows + Door panels, y = sy+1 .. by-2)
                # Broad smooth metallic-silver taut surfaces + sculpted organic fabric drape folds!
                if 19 <= x <= 40 and y <= 15:
                    # Taut silver fabric stretched over side greenhouse windows
                    if x in (23, 30, 36):
                        c = cw[2]  # soft window tension crease
                    elif x in (24, 31, 37):
                        c = cw[4]
                    else:
                        c = cw[3] if y >= 13 else cw[4]
                else:
                    # Smooth convex metallic-silver body side (top-lit gradient)
                    if y <= sy + 2:
                        c = cw[4]
                    elif y <= 20:
                        c = cw[3]
                    else:
                        c = cw[2]
                    # Organic non-uniform vertical/swept fabric pleats where cover gathers
                    fold_x = x + (y - 16) // 3
                    if fold_x in (9, 14, 24, 29, 36, 45, 53):
                        c = cw[1] if y >= 18 else cw[2]  # soft pleat valley
                    elif fold_x in (10, 15, 25, 30, 37, 46, 54):
                        c = cw[4] if y <= 20 else cw[3]  # soft pleat ridge
            cv.set(x, y, c)

    # Left & right bumper contour shading
    cv.vline(3, 14, 22, cw[1])
    cv.vline(60, 17, 22, stl[2])
    cv.vline(59, 16, 22, cw[2])

    # Signature Car-Cover Details that make the "draped cover" storytelling unmistakable:
    # 1) 3/4 Side-Mirror "Ear" Fabric Pocket at A-pillar base (x=41..44, y=12..15)
    cv.rect(41, 12, 44, 14, cw[4])
    cv.hline(42, 44, 12, wht[6])     # top highlight of mirror pocket
    cv.set(41, 13, cw[5])
    cv.hline(41, 44, 15, stl[2])     # deep fabric tuck shadow under mirror pocket!
    cv.set(40, 14, stl[3])

    # 2) Diagonal tension crease lines radiating from mirror pocket & wheel arches
    cv.line(41, 15, 36, 21, cw[1])
    cv.line(42, 15, 37, 21, cw[4])
    cv.line(44, 15, 46, 19, cw[1])
    cv.line(19, 15, 14, 19, cw[1])
    cv.line(20, 15, 15, 19, cw[4])

    # 3) Center under-chassis wind-buckle strap & grommet at rocker panel (x=30..32, y=22..25)
    cv.rect(30, 22, 32, 24, stl[1])
    cv.set(31, 22, stl[5])           # silver grommet ring
    cv.vline(31, 23, 25, kur[2])     # nylon wind strap looping under car

    # 4) Front & rear high-visibility orange reflective safety patches sewn onto cover corners
    cv.rect(5, 16, 6, 18, org[4])
    cv.set(5, 16, org[5])
    cv.rect(57, 17, 58, 19, org[4])
    cv.set(57, 17, org[5])

    return cv


# ---------------------------------------------------------------------------
# 8. mo2k-c19-rentacar-desk (3x2 = 48x32, Form-Class A)
# Bright orange-and-white rental-car counter displaying miniature model cars,
# 'RENT A CAR' header, key drop box, and terminal.
# ---------------------------------------------------------------------------
def gen_rentacar_desk() -> Canvas:
    cv = Canvas(48, 32)
    kur = P["kuro"]
    stl = P["steel"]
    wht = P["white"]
    cw = P["coolwhite"]
    org = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    blu = P["blue"]
    gls = P["glass"]
    grn = P["green"]

    # Ground contact shadow
    cv.rect(3, 30, 46, 31, kur[0])
    cv.vline(46, 14, 30, kur[0])

    # 1) Overhead Illuminated 'RENT A CAR' Portal Header Arch (y=1..9, x=3..44)
    # 3px 3/4 top cap of overhead sign box (y=1..3)
    cv.rect(3, 1, 44, 3, org[4])
    cv.hline(3, 44, 1, org[2])
    cv.hline(4, 43, 2, org[5])
    cv.hline(3, 44, 3, wht[6])  # crisp front upper bezel highlight
    # Front illuminated orange banner fascia (y=4..8)
    cv.rect(3, 4, 44, 8, org[3])
    cv.vline(3, 1, 8, org[1])
    cv.vline(44, 1, 8, org[0])
    cv.hline(3, 44, 9, org[1])  # underside soffit of header

    # Crisp readable pixel signage on header: "RENT A CAR" (3px tall micro-font at y=5..7)
    glyphs: list[tuple[int, list[str]]] = [
        (5, ["110", "111", "101"]),   # R
        (9, ["111", "110", "111"]),   # E
        (13, ["111", "101", "101"]),  # N
        (17, ["111", "010", "010"]),  # T
        (22, ["010", "111", "101"]),  # A
        (27, ["111", "100", "111"]),  # C
        (31, ["010", "111", "101"]),  # A
        (35, ["110", "111", "101"]),  # R
    ]
    for gx, rows in glyphs:
        for ry, row in enumerate(rows):
            for rx_i, ch in enumerate(row):
                if ch == "1":
                    cv.set(gx + rx_i, 5 + ry, wht[6])
                    if cv.get(gx + rx_i, 6 + ry) == org[3] and ry == 2:
                        cv.set(gx + rx_i, 8, org[1])
    # Golden key emblem on right of banner (x=39..42, y=5..7)
    cv.rect(39, 5, 40, 7, yel[5])
    cv.hline(41, 42, 6, yel[5])
    cv.set(42, 7, yel[4])

    # Twin brushed-chrome support struts connecting header arch down to counter rear (y=9..12)
    for sx in (5, 41):
        cv.vline(sx, 9, 12, stl[5])
        cv.vline(sx + 1, 9, 12, stl[2])

    # 2) Form-Class A Deep 3/4 Counter Top Plane (7px deep: y=12..18, x=2..45!)
    cv.rect(2, 12, 45, 18, wht[5])
    cv.hline(2, 45, 12, cw[2])   # rear edge
    cv.hline(3, 44, 13, wht[6])  # bright top sheen
    cv.hline(3, 44, 17, cw[4])
    cv.hline(2, 45, 18, wht[6])  # crisp 1px front counter lip!
    cv.vline(2, 12, 29, cw[1])
    cv.vline(45, 12, 29, kur[1])
    # Orange accent inlay runner along front of counter top
    cv.hline(3, 44, 19, org[1])  # 1px under-counter eave shadow!

    # Countertop Props (rich storytelling sitting in 3/4 space on the 7px deep counter!):
    # (A) Display mat with TWO gleaming miniature model cars (x=5..21, y=11..17)
    cv.rect(5, 14, 21, 17, cw[3])  # acrylic display riser pad
    cv.hline(5, 21, 14, cw[5])

    def draw_mini_car(mx: int, my: int, rmp: list[RGBA]) -> None:
        # 6x4 adorable 3/4 miniature die-cast car facing right
        cv.hline(mx + 1, mx + 4, my + 3, kur[1])   # mini tires/shadow
        cv.rect(mx, my + 1, mx + 5, my + 2, rmp[3])
        cv.hline(mx + 1, mx + 3, my, rmp[5])       # roof highlight
        cv.set(mx + 4, my + 1, gls[6])             # windshield glint
        cv.set(mx + 1, my + 3, kur[0])             # rear wheel
        cv.set(mx + 4, my + 3, kur[0])             # front wheel
        cv.set(mx + 5, my + 2, yel[5])             # tiny headlight

    draw_mini_car(6, 12, red)    # Sporty red coupe model
    draw_mini_car(14, 12, blu)   # Blue SUV model

    # (B) POS Booking Terminal & Card Reader (x=24..33, y=10..17)
    # Monitor stand + angled 3/4 terminal screen
    cv.rect(26, 15, 30, 16, stl[3])
    cv.box(24, 10, 31, 15, kur[1], fill=kur[2])
    cv.hline(24, 31, 10, stl[5])  # top bezel highlight
    cv.rect(25, 11, 30, 14, gls[4])
    cv.hline(25, 28, 12, gls[6])
    cv.set(29, 13, grn[5])
    # Small PIN pad / card reader beside terminal (x=32..34, y=14..16)
    cv.rect(32, 14, 34, 16, kur[2])
    cv.set(33, 14, gls[5])
    cv.set(33, 15, grn[5])

    # (C) Brushed-Steel & Orange Key Drop Box (x=36..43, y=9..17)
    # 3px 3/4 top lid (y=9..11) with dark key-return drop slot!
    cv.rect(36, 9, 43, 11, org[4])
    cv.hline(36, 43, 9, org[2])
    cv.hline(37, 42, 10, kur[0])  # dark key drop slot slit on top!
    cv.hline(36, 43, 11, org[5])  # front lid edge
    # Front steel box body (y=12..17)
    cv.rect(36, 12, 43, 17, stl[4])
    cv.vline(36, 9, 17, stl[2])
    cv.vline(43, 9, 17, kur[1])
    cv.hline(37, 42, 16, stl[2])
    # Tiny golden key icon on front of drop box
    cv.set(38, 14, yel[5])
    cv.set(39, 14, yel[5])
    cv.set(40, 14, yel[4])
    cv.set(41, 14, yel[5])
    cv.set(41, 15, yel[4])

    # 3) Front Vertical Bright Orange-and-White Counter Fascia (y=20..29, x=3..44)
    cv.rect(3, 20, 44, 28, org[3])
    # Glossy white upper architectural stripe (y=20..21)
    cv.hline(3, 44, 20, wht[5])
    cv.hline(3, 44, 21, cw[3])
    # Vibrant sculpted orange front panels (y=22..28)
    cv.hline(3, 44, 22, org[5])
    for px in (15, 32):
        cv.vline(px, 22, 28, org[2])
        cv.vline(px + 1, 22, 28, org[4])
    # Center illuminated white-and-orange brand badge panel (x=18..29, y=23..26)
    cv.rect(18, 23, 29, 26, wht[5])
    cv.hline(18, 29, 23, wht[6])
    cv.hline(20, 27, 24, org[4])
    cv.hline(21, 26, 25, org[3])
    # Recessed brushed-steel kickplate at base (y=29)
    cv.hline(3, 44, 29, stl[2])
    cv.hline(6, 41, 29, stl[3])

    return cv


# ---------------------------------------------------------------------------
# 9. mo2k-c19-drive-thru-menu (3x3 = 48x48, Form-Class B)
# Illuminated outdoor drive-thru lane digital menu display board paired with a
# sleek order intercom speaker post and rain canopy.
# ---------------------------------------------------------------------------
def gen_drive_thru_menu() -> Canvas:
    cv = Canvas(48, 48)
    kur = P["kuro"]
    stl = P["steel"]
    con = P["concrete"]
    wht = P["white"]
    cw = P["coolwhite"]
    crm = P["cream"]
    org = P["orange"]
    yel = P["yellow"]
    red = P["red"]
    grn = P["green"]
    gls = P["glass"]
    nav = P["navy"]

    # Ground contact shadows for intercom post (left) and menu island (right)
    cv.rect(3, 45, 13, 46, kur[0])
    cv.rect(14, 45, 46, 46, kur[0])

    # --- A) Shared / Paired Concrete Drive-Thru Lane Curb Pads (Form-Class B thick base!) ---
    # Left concrete bollard pad for order intercom (x=2..12, y=39..45)
    cv.rect(2, 39, 12, 41, con[5])   # 3px 3/4 top concrete face
    cv.hline(2, 12, 39, con[3])
    cv.hline(2, 12, 41, con[6])      # front bevel
    cv.rect(2, 42, 12, 44, con[2])   # 3px vertical curb front
    cv.hline(3, 11, 42, yel[4])      # yellow safety curb stripe
    cv.vline(2, 39, 44, con[1])
    cv.vline(12, 39, 44, kur[1])

    # Right concrete curb island for digital menu board (x=14..45, y=39..45)
    cv.rect(14, 39, 45, 41, con[5])  # 3px 3/4 top concrete face
    cv.hline(14, 45, 39, con[3])
    cv.hline(15, 44, 40, con[6])
    # Yellow/charcoal hazard nose stripe along front curb lip (y=42)
    for x in range(14, 46):
        cv.set(x, 42, yel[4] if ((x // 2) % 2 == 0) else kur[1])
    cv.rect(14, 43, 45, 44, con[2])  # vertical curb front
    cv.vline(14, 39, 44, con[1])
    cv.vline(45, 39, 44, kur[1])

    # --- B) Left Side: Sleek Order Intercom Speaker & Mic Post (x=2..13, y=16..40) ---
    # Brushed dark-grey pedestal column rising from concrete pad (x=5..9, y=27..40)
    for y in range(27, 41):
        cv.set(5, y, kur[1])
        cv.set(6, y, kur[4])
        cv.set(7, y, stl[4])
        cv.set(8, y, kur[2])
        cv.set(9, y, kur[0])
    cv.hline(4, 10, 40, stl[3])  # bolted base flange

    # Intercom Speaker Head Box with 3/4 Rain Visor Hood (x=2..13, y=16..27)
    # 4px 3/4 top rain visor (y=16..19)
    cv.rect(2, 16, 13, 19, kur[4])
    cv.hline(2, 13, 16, kur[2])
    cv.hline(3, 12, 17, stl[5])
    cv.hline(2, 13, 19, org[4])  # bright orange drive-thru accent visor lip!
    # Intercom front face (y=20..27)
    cv.rect(2, 20, 13, 27, kur[2])
    cv.vline(2, 16, 27, kur[1])
    cv.vline(13, 16, 27, kur[0])
    cv.hline(2, 13, 27, kur[0])
    # Glowing customer order confirmation OLED mini-screen ("WELCOME / $") at y=21..22
    cv.rect(4, 21, 11, 22, nav[0])
    cv.hline(5, 8, 21, gls[6])
    cv.set(10, 21, grn[5])
    cv.hline(5, 10, 22, grn[4])
    # Perforated stainless speaker/mic grille below (y=24..26)
    cv.rect(4, 24, 11, 26, stl[2])
    for gx in range(4, 12, 2):
        cv.set(gx, 24, kur[0])
        cv.set(gx + 1, 25, kur[0])
        cv.set(gx, 26, kur[0])
    # Glowing green active mic button
    cv.set(11, 25, grn[5])

    # --- C) Right Side: Illuminated Digital Menu Display + Overhanging Rain Canopy ---
    # Heavy twin steel pedestal legs anchoring menu board to curb island (y=35..40)
    for lx in (20, 37):
        cv.rect(lx, 35, lx + 3, 40, kur[2])
        cv.vline(lx, 35, 40, kur[4])
        cv.vline(lx + 3, 35, 40, kur[0])
        cv.hline(lx - 1, lx + 4, 40, stl[3])

    # Overhanging 3/4 Architectural Rain Canopy (Form-Class B: 6px deep top plane y=2..7, x=14..46!)
    cv.rect(14, 2, 46, 7, kur[3])
    cv.hline(14, 46, 2, kur[1])
    cv.hline(15, 45, 3, stl[4])  # sunlit rear roof edge
    # Standing roof ribs across rain canopy
    for rx in (20, 26, 33, 39):
        cv.vline(rx, 3, 7, kur[4])
        cv.vline(rx + 1, 3, 7, kur[2])
    # Crisp 1px illuminated orange brand fascia strip along canopy front (y=8)
    cv.hline(14, 46, 8, org[4])
    cv.hline(15, 32, 8, org[5])
    cv.vline(14, 2, 9, kur[1])
    cv.vline(46, 2, 9, kur[0])
    # Recessed canopy soffit & warm LED downlights washing top of menu frame (y=9..10)
    cv.rect(15, 9, 45, 10, kur[1])
    for dlx in (20, 29, 39):
        cv.hline(dlx, dlx + 2, 9, crm[6])
        cv.hline(dlx, dlx + 2, 10, yel[4])

    # Slim Anodized Digital Menu Housing Frame (x=16..44, y=11..35 — Form-Class B slim bezel)
    cv.box(16, 11, 44, 35, kur[0], fill=kur[2])
    cv.hline(17, 43, 11, stl[4])
    cv.hline(16, 44, 35, kur[0])
    cv.vline(45, 11, 35, kur[0])  # side thickness shadow

    # Panel 1 (x=18..25, y=13..33): Featured Burger/Meal Combo Illuminated LCD
    cv.rect(18, 13, 25, 33, nav[0])
    cv.rect(18, 13, 25, 15, org[4])  # warm orange combo header
    cv.hline(19, 23, 14, wht[6])
    # Burger & drink food hero graphic (y=17..22)
    cv.hline(19, 22, 17, org[5])     # top bun
    cv.hline(19, 22, 18, grn[4])     # lettuce
    cv.hline(19, 22, 19, red[4])     # tomato/patty
    cv.hline(19, 22, 20, org[4])     # bottom bun
    cv.rect(23, 17, 24, 20, red[3])  # red soda cup beside burger
    cv.set(24, 16, wht[6])           # straw
    # Menu item lines + glowing yellow price tags (y=23..32)
    for my in (23, 26, 29, 32):
        cv.hline(19, 22, my, wht[5])
        cv.hline(23, 24, my, yel[5])

    # Panel 2 (x=27..34, y=13..33): Drinks, Coffee & Sides Illuminated LCD
    cv.rect(27, 13, 34, 33, nav[1])
    cv.rect(27, 13, 34, 15, red[3])  # red specials header
    cv.hline(28, 32, 14, wht[6])
    # Golden fries & iced drink thumbnails (y=17..21)
    cv.rect(28, 18, 30, 20, red[4])
    cv.hline(28, 30, 17, yel[5])     # golden fries!
    cv.rect(32, 17, 33, 20, gls[5])  # iced beverage
    cv.set(32, 17, wht[6])
    # Item grid rows (y=23..32)
    for my in (23, 25, 28, 30, 32):
        cv.hline(28, 31, my, cw[5])
        cv.hline(32, 33, my, yel[4])

    # Panel 3 (x=36..42, y=13..33): Live Order Confirmation & Total Screen
    cv.rect(36, 13, 42, 33, gls[1])
    cv.rect(36, 13, 42, 15, grn[3])  # green 'YOUR ORDER' header
    cv.hline(37, 41, 14, wht[6])
    # Active order lines on crisp bright digital card
    cv.rect(37, 17, 41, 27, wht[5])
    for oy in (18, 20, 22, 24):
        cv.hline(38, 39, oy, nav[3])
        cv.set(40, oy, org[3])
    # Glowing emerald total box at bottom (y=29..32)
    cv.rect(37, 29, 41, 32, grn[3])
    cv.hline(38, 40, 30, wht[6])
    cv.hline(38, 40, 31, grn[5])

    # Subtle diagonal tempered-glass sheen across middle screen
    cv.line(28, 27, 33, 22, gls[5])

    return cv


# ---------------------------------------------------------------------------
# 10. mo2k-c19-traffic-mirror-p (2x3 = 32x48, Form-Class C)
# Modern parking-gate dark-grey LPR license-plate-recognition camera totem
# with glowing LED plate readout and barrier pivot box.
# ---------------------------------------------------------------------------
def gen_traffic_mirror_p() -> Canvas:
    cv = Canvas(32, 48)
    kur = P["kuro"]
    stl = P["steel"]
    con = P["concrete"]
    org = P["orange"]
    yel = P["yellow"]
    grn = P["green"]
    blu = P["blue"]
    red = P["red"]
    wht = P["white"]
    cw = P["coolwhite"]
    gls = P["glass"]

    # Ground contact shadow
    cv.rect(3, 45, 30, 46, kur[0])

    # 1) Shared 3/4 Raised Concrete Parking-Gate Island Pad (x=2..29, y=38..45)
    cv.rect(2, 38, 29, 41, con[5])   # 4px 3/4 top concrete surface
    cv.hline(2, 29, 38, con[3])
    cv.hline(3, 28, 39, con[6])
    # Yellow/charcoal hazard striped island curb nose (y=42)
    for x in range(2, 30):
        cv.set(x, 42, yel[4] if ((x // 2) % 2 == 0) else kur[1])
    cv.rect(2, 43, 29, 44, con[2])   # vertical front face of concrete island
    cv.vline(2, 38, 44, con[1])
    cv.vline(29, 38, 44, kur[1])

    # 2) Left/Rear-Offset Tall Dark-Grey LPR Camera Totem (x=4..15, y=3..39)
    # Form-Class C depth offset: LPR totem sits slightly further back on the pad (base y=39),
    # while barrier pivot box sits forward/right (base y=41)!
    # 4px 3/4 sloped weather-visor top cap on LPR totem (y=3..6)
    cv.rect(4, 3, 15, 6, kur[4])
    cv.hline(4, 15, 3, kur[2])
    cv.hline(5, 14, 4, stl[5])
    cv.hline(4, 15, 6, stl[6])       # crisp front hood edge

    # Totem vertical anodized dark-grey body (x=4..15, y=7..39)
    cv.rect(4, 7, 15, 39, kur[2])
    cv.vline(4, 3, 39, kur[1])
    cv.vline(5, 7, 38, kur[3])       # left light bevel
    cv.vline(14, 7, 38, kur[1])
    cv.vline(15, 3, 39, kur[0])
    # Blue 'P' parking header band (y=7..8)
    cv.rect(5, 7, 14, 8, blu[4])
    cv.set(6, 7, wht[6])
    cv.set(7, 7, wht[6])
    cv.set(6, 8, wht[6])

    # Upper LPR Camera Optics Visor Window (x=5..14, y=10..16)
    cv.box(5, 10, 14, 16, kur[0], fill=kur[0])
    cv.hline(5, 14, 10, stl[3])      # sun-hood lip over lens
    # High-speed LPR lens + IR LED illuminator ring
    cv.rect(8, 12, 11, 14, gls[3])
    cv.set(9, 12, gls[6])            # crisp lens glint
    cv.set(10, 13, gls[4])
    cv.set(6, 12, wht[6])            # white strobe LED
    cv.set(13, 12, wht[6])
    cv.set(6, 15, red[4])            # IR active corner LEDs
    cv.set(13, 15, red[4])

    # Middle Glowing LED License-Plate Readout Matrix (x=5..14, y=18..29)
    cv.box(5, 18, 14, 29, kur[0], fill=kur[0])
    # Row 1 (y=19..21): Glowing green license plate readout ("12가 3456")
    for px in (6, 8, 9, 11, 12, 13):
        cv.set(px, 19, grn[5])
        cv.set(px, 20, grn[4])
    cv.set(7, 20, grn[5])
    # Row 2 (y=23..25): Glowing amber/yellow fee / "입차 OK" readout
    for px in (6, 7, 9, 10, 12, 13):
        cv.set(px, 23, yel[5])
        cv.set(px, 24, org[4])
    # Row 3 (y=27): Cyan directional bar
    cv.hline(7, 12, 27, gls[5])

    # Lower brushed aluminum access plate & base flange on totem (y=31..39)
    cv.rect(6, 31, 13, 37, stl[3])
    cv.hline(6, 13, 31, stl[5])
    cv.set(12, 34, kur[1])           # key lock
    cv.hline(4, 15, 39, stl[2])      # base mounting flange

    # 3) Right/Front-Offset Barrier Pivot Motor Box (x=17..28, y=19..41)
    # Amber LED Beacon Dome on top of barrier box (x=21..24, y=16..19)
    cv.rect(21, 17, 24, 19, org[4])
    cv.hline(22, 23, 16, yel[5])
    cv.set(22, 17, wht[6])           # beacon glint
    cv.hline(21, 24, 19, kur[1])

    # 4px 3/4 Top Cap of Barrier Pivot Housing (y=20..23, x=17..28)
    cv.rect(17, 20, 28, 23, org[4])
    cv.hline(17, 28, 20, org[2])
    cv.hline(18, 27, 21, org[5])
    cv.hline(17, 28, 23, yel[5])     # 1px crisp front edge highlight

    # Front Vertical Dark-Grey & Orange Barrier Motor Cabinet (y=24..41, x=17..28)
    cv.rect(17, 24, 28, 40, kur[2])
    cv.vline(17, 20, 40, kur[1])
    cv.vline(18, 24, 39, kur[3])
    cv.vline(28, 20, 40, kur[0])
    # Cast shadow from barrier box onto concrete pad (forward of LPR totem!)
    cv.hline(17, 29, 41, kur[1])
    # Bright orange maintenance front door panel (x=19..26, y=26..38)
    cv.rect(19, 26, 26, 38, org[3])
    cv.hline(19, 26, 26, org[5])
    cv.hline(19, 26, 38, org[1])

    # Heavy Circular Mechanical Barrier Boom Pivot Hub & Red/White Arm Clamp Stub!
    # Rotor disc centered at (23, 30) + angled boom collar stub extending to x=30, y=24..28
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            d2 = dx * dx + dy * dy
            if d2 <= 10:
                col = stl[1] if d2 >= 7 else (stl[5] if (dx + dy) < 0 else stl[3])
                cv.set(23 + dx, 30 + dy, col)
    cv.set(23, 30, kur[1])           # center hex axle bolt

    # Short red-and-white reflective barrier arm collar clamped onto pivot hub (x=24..31, y=24..29)
    # Angled upward-right (partially raised / ready stub within the 32px tile width!)
    for step in range(7):
        bx = 24 + step
        by = 29 - (step * 4) // 6
        stripe_red = (step // 2) % 2 == 0
        c_top = red[5] if stripe_red else wht[6]
        c_mid = red[4] if stripe_red else cw[4]
        c_bot = red[2] if stripe_red else stl[2]
        cv.set(bx, by - 1, c_top)
        cv.set(bx, by, c_mid)
        cv.set(bx, by + 1, c_bot)

    return cv


SPRITES: list[tuple[str, str, Callable[[], Canvas]]] = [
    ("mo2k-c19-showroom-turntbl", "4x2 Class A", gen_showroom_turntbl),
    ("mo2k-c19-dealer-color-wl", "3x3 Class B", gen_dealer_color_wl),
    ("mo2k-c19-mech-park-door", "4x3 Class A", gen_mech_park_door),
    ("mo2k-c19-garage-charge-wl", "2x2 Class B", gen_garage_charge_wl),
    ("mo2k-c19-bike-locker-box", "3x2 Class A", gen_bike_locker_box),
    ("mo2k-c19-scooter-dock-ch", "3x2 Class C", gen_scooter_dock_ch),
    ("mo2k-c19-car-cover-parked", "4x2 Class A car-side", gen_car_cover_parked),
    ("mo2k-c19-rentacar-desk", "3x2 Class A", gen_rentacar_desk),
    ("mo2k-c19-drive-thru-menu", "3x3 Class B", gen_drive_thru_menu),
    ("mo2k-c19-traffic-mirror-p", "2x3 Class C", gen_traffic_mirror_p),
]


def build_preview_4x(saved: list[tuple[str, str, Path]]) -> None:
    cols = 5
    rows = 2
    cell_w, cell_h = 300, 250
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (stem, tag, path) in enumerate(saved):
        c, r = idx % cols, idx // cols
        x0, y0 = c * cell_w, r * cell_h
        draw.rectangle(
            [x0 + 8, y0 + 36, x0 + cell_w - 8, y0 + cell_h - 8],
            fill=(40, 45, 58, 255),
            outline=(74, 84, 106, 255),
        )
        im = Image.open(path).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {stem}", fill=(236, 240, 248, 255))
        draw.text((x0 + 10, y0 + 20), f"{w}x{h}px ({tag})", fill=(156, 176, 208, 255))

        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im4.width) // 2
        py = y0 + 36 + ((cell_h - 44) - im4.height) // 2

        # Checkerboard stage + 16px*4 (=64px) tile grid border
        for gy in range(0, im4.height, 16):
            for gx in range(0, im4.width, 16):
                chk = (50, 56, 72, 255) if ((gx // 16 + gy // 16) % 2 == 0) else (44, 50, 64, 255)
                draw.rectangle(
                    [px + gx, py + gy, min(px + im4.width - 1, px + gx + 15), min(py + im4.height - 1, py + gy + 15)],
                    fill=chk,
                )
        sheet.alpha_composite(im4, (px, py))
        draw.rectangle([px - 1, py - 1, px + im4.width, py + im4.height], outline=(96, 114, 148, 255))

    sheet.save(PREVIEW_PATH)
    print(f"Wrote 4x preview sheet -> {PREVIEW_PATH}")


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, str, Path]] = []
    for stem, tag, fn in SPRITES:
        cv = fn()
        im = cv.to_image()
        out_path = PIECES_DIR / f"{stem}.png"
        im.save(out_path)
        saved.append((stem, tag, out_path))
        print(f"Generated {out_path.name:34s} ({im.width}x{im.height})")
    build_preview_4x(saved)


if __name__ == "__main__":
    main()
