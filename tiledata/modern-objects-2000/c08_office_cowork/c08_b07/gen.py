#!/usr/bin/env python3
"""
Blank-slate 1-Pass generator for Modern Objects 2000 — Batch c08_b07
(공유오피스·폰부스·스타트업 라운지 10종)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black).
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[4]
PALETTE_PATH = ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
OUT_DIR = Path(__file__).resolve().parent
PIECES_DIR = OUT_DIR / "pieces"
PREVIEW_PATH = OUT_DIR / "preview_4x.png"


def load_palette() -> tuple[dict[str, list[tuple[int, int, int, int]]], set[tuple[int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    allowed: set[tuple[int, int, int]] = set()
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for h in hex_list:
            hs = h.lstrip("#")
            rgb = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black found in palette {name}"
            allowed.add(rgb)
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps, allowed


R, ALLOWED_RGB = load_palette()
CLEAR = (0, 0, 0, 0)


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), CLEAR)
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def box(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        border: tuple[int, int, int, int],
    ) -> None:
        self.rect(x0, y0, x1, y1, fill)
        self.hline(x0, x1, y0, border)
        self.hline(x0, x1, y1, border)
        self.vline(x0, y0, y1, border)
        self.vline(x1, y0, y1, border)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, c: tuple[int, int, int, int]
    ) -> None:
        x0 = int(cx - rx - 1)
        x1 = int(cx + rx + 1)
        y0 = int(cy - ry - 1)
        y1 = int(cy + ry + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.5)
                dy = (y - cy) / max(ry, 0.5)
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, c)

    def shadow_under(self, x0: int, x1: int, y: int, c_dark=None, c_soft=None) -> None:
        cd = c_dark or R["pavement"][1]
        cs = c_soft or R["pavement"][2]
        for x in range(x0, x1 + 1):
            if self.get(x, y)[3] == 0:
                self.set(x, y, cd if x0 < x < x1 else cs)


def wood_grain_top(cv: Canvas, x0: int, y0: int, x1: int, y1: int, ramp_name: str = "cedar") -> None:
    rp = R[ramp_name]
    for y in range(y0, y1 + 1):
        base = rp[5] if y < (y0 + y1) // 2 else rp[4]
        for x in range(x0, x1 + 1):
            c = base
            if (y - y0) % 2 == 0 and (x + y * 3) % 7 == 0:
                c = rp[6]
            elif (x + y * 5) % 9 == 0:
                c = rp[3]
            cv.set(x, y, c)
    cv.hline(x0, x1, y1, rp[6])


# ---------------------------------------------------------------------------
# 1. mo2k-c08-phone-booth-1p (2x3 = 32x48, Class A)
# Modern acoustic oak-and-glass solo office phone booth with glass front door,
# small wall ledge, stool, and warm ceiling LED
# ---------------------------------------------------------------------------
def gen_phone_booth_1p() -> Image.Image:
    cv = Canvas(32, 48)
    kuro = R["kuro"]
    ced = R["cedar"]
    cha = R["cha"]
    gls = R["glass"]
    ibu = R["ibushi"]
    yel = R["yellow"]
    crm = R["cream"]
    stl = R["steel"]
    tea = R["teal"]

    # Ground contact shadow (bottom & right-bottom)
    cv.hline(4, 29, 46, R["pavement"][1])
    cv.hline(5, 28, 47, R["pavement"][2])
    cv.vline(29, 42, 46, R["pavement"][2])

    # Strictly vertical Class A outer booth shell: x=3..28, y=3..45
    # Top plane: y=3..9 (7px deep 3/4 flat roof)
    cv.rect(3, 3, 28, 9, kuro[2])
    cv.hline(4, 27, 3, kuro[1])
    cv.vline(3, 4, 9, kuro[1])
    cv.vline(28, 4, 9, kuro[1])
    # Warm oak top inlay panel inside dark steel roof frame
    wood_grain_top(cv, 5, 4, 26, 8, "cedar")
    # Recessed acoustic fan vent unit on roof center
    cv.rect(11, 5, 20, 7, kuro[2])
    cv.hline(12, 19, 5, stl[3])
    for vx in range(12, 20, 2):
        cv.set(vx, 6, kuro[0])
        cv.set(vx + 1, 6, stl[2])
    # Crisp roof front nose & eave shadow
    cv.hline(4, 27, 9, kuro[4])
    cv.hline(5, 26, 9, ced[6])
    cv.hline(3, 28, 10, kuro[0])

    # Front body (y=11..45), strictly vertical left/right pillars
    cv.rect(3, 11, 28, 45, kuro[1])
    # Left & right warm oak architectural casing columns inside dark steel corner trims
    cv.vline(3, 11, 45, kuro[0])
    cv.vline(28, 11, 45, kuro[0])
    for y in range(11, 44):
        cv.set(4, y, ced[5] if y < 32 else ced[4])
        cv.set(5, y, ced[4] if y % 6 != 0 else ced[3])
        cv.set(26, y, ced[4] if y % 6 != 0 else ced[3])
        cv.set(27, y, ced[3] if y < 32 else ced[2])
    # Top header fascia & vacant green occupancy LED
    cv.rect(4, 11, 27, 13, kuro[2])
    cv.hline(5, 26, 12, ced[4])
    cv.set(15, 12, R["green"][4])
    cv.set(16, 12, R["green"][5])

    # Bottom heavy acoustic threshold & floor plinth
    cv.rect(4, 43, 27, 45, kuro[2])
    cv.hline(4, 27, 43, stl[3])
    cv.hline(3, 28, 45, kuro[0])

    # Glass door frame (x=6..25, y=14..42)
    cv.box(6, 14, 25, 42, ibu[2], kuro[1])

    # Interior visible through glass (x=7..24, y=15..41)
    # Ribbed acoustic felt back wall warmed by ceiling LED
    for y in range(15, 39):
        for x in range(7, 25):
            rib = (x - 7) % 3 == 0
            if y < 21:
                c = crm[3] if not rib else ibu[3]
            elif y < 30:
                c = ibu[3] if not rib else ibu[2]
            else:
                c = ibu[2] if not rib else ibu[1]
            cv.set(x, y, c)
    # Interior oak floor visible at bottom of glass
    cv.rect(7, 39, 24, 41, cha[4])
    cv.hline(7, 24, 39, cha[3])

    # Warm ceiling LED light strip (y=15..16) + glow halo
    cv.hline(10, 21, 15, yel[5])
    cv.hline(9, 22, 16, crm[6])
    cv.hline(11, 20, 17, yel[4])

    # Small cantilevered oak wall desk ledge on left (x=7..15, y=26..28)
    cv.rect(7, 26, 15, 27, ced[6])
    cv.hline(7, 15, 28, ced[3])
    cv.hline(7, 14, 29, ibu[1])  # under-ledge shadow
    # Open sleek laptop on ledge (dark bezel framing glowing screen + slim silver base)
    cv.box(8, 21, 13, 25, gls[5], kuro[1])
    cv.hline(9, 12, 22, crm[6])
    cv.hline(8, 13, 26, stl[6])
    # Tiny terracotta mug on ledge
    cv.rect(14, 24, 15, 25, R["aka"][5])
    cv.set(14, 24, crm[6])

    # High acoustic stool on right-center (x=16..22, y=30..41)
    # 3/4 round teal cushion top (4px tall)
    cv.rect(16, 30, 22, 32, tea[4])
    cv.hline(17, 21, 30, tea[5])
    cv.hline(16, 22, 33, tea[2])
    # Pedestal & footrest ring
    cv.vline(19, 34, 41, kuro[1])
    cv.vline(18, 34, 40, stl[2])
    cv.hline(17, 21, 37, stl[3])
    cv.hline(16, 22, 41, kuro[1])

    # Crisp subtle glass sheen & door hardware (cleanly separated from LED & laptop)
    glass_glints = [
        (18, 21), (19, 20), (20, 19), (21, 18),
        (19, 23), (20, 22), (21, 21),
        (9, 36), (10, 35), (11, 34),
    ]
    for gx, gy in glass_glints:
        cv.set(gx, gy, gls[6])
    # Vertical glass edge tint strips
    cv.vline(7, 16, 41, gls[3])
    cv.vline(24, 16, 41, gls[2])
    # Matte black vertical pull handle & hinges
    cv.vline(23, 25, 32, kuro[0])
    cv.set(24, 26, stl[3])
    cv.set(24, 31, stl[3])
    cv.rect(6, 18, 6, 20, stl[3])
    cv.rect(6, 36, 6, 38, stl[3])

    return cv.img


# ---------------------------------------------------------------------------
# 2. mo2k-c08-focus-pod-2p (3x3 = 48x48, Class A)
# Soundproof charcoal-and-oak coworking meeting pod housing facing sage-green
# bench seats and a central laptop table
# ---------------------------------------------------------------------------
def gen_focus_pod_2p() -> Image.Image:
    cv = Canvas(48, 48)
    kuro = R["kuro"]
    ced = R["cedar"]
    cha = R["cha"]
    mid = R["midori"]
    ibu = R["ibushi"]
    gls = R["glass"]
    stl = R["steel"]
    yel = R["yellow"]
    crm = R["cream"]

    # Ground contact shadow
    cv.hline(3, 46, 46, R["pavement"][1])
    cv.hline(4, 45, 47, R["pavement"][2])
    cv.vline(46, 41, 46, R["pavement"][2])

    # Strictly vertical Class A outer pod shell: x=2..45, y=3..45
    # Top plane: y=3..10 (8px deep 3/4 roof)
    cv.rect(2, 3, 45, 10, kuro[2])
    cv.hline(3, 44, 3, kuro[1])
    cv.vline(2, 4, 10, kuro[0])
    cv.vline(45, 4, 10, kuro[0])
    # Oak acoustic roof deck inset
    wood_grain_top(cv, 5, 4, 42, 9, "cedar")
    # Twin low-profile dark HVAC silencer modules on roof
    for rx0 in (11, 29):
        cv.rect(rx0, 5, rx0 + 7, 8, kuro[2])
        cv.hline(rx0 + 1, rx0 + 6, 5, stl[3])
        for sx in range(rx0 + 1, rx0 + 7, 2):
            cv.set(sx, 7, kuro[0])
    # Roof front nose bevel + eave shadow
    cv.hline(3, 44, 10, kuro[4])
    cv.hline(6, 41, 10, ced[6])
    cv.hline(2, 45, 11, kuro[0])

    # Front architectural charcoal shell + warm oak inner liner (y=12..45)
    cv.rect(2, 12, 45, 45, kuro[1])
    cv.vline(2, 12, 45, kuro[0])
    cv.vline(45, 12, 45, kuro[0])
    # Outer charcoal chamfer highlight on left pillar
    cv.vline(3, 12, 44, kuro[3])
    cv.vline(4, 12, 44, kuro[2])
    cv.vline(43, 12, 44, kuro[2])
    cv.vline(44, 12, 44, kuro[1])
    # Oak inner surround liner (x=5, x=42, header y=13)
    cv.vline(5, 13, 42, ced[5])
    cv.vline(42, 13, 42, ced[3])
    cv.hline(5, 42, 13, ced[4])
    # Header status pill (green "IN USE / AVAILABLE" bar)
    cv.hline(21, 26, 12, R["teal"][4])
    # Heavy threshold plinth (y=43..45)
    cv.rect(3, 43, 44, 45, kuro[2])
    cv.hline(4, 43, 43, stl[3])
    cv.hline(2, 45, 45, kuro[0])

    # Wide glazed interior opening: x=6..41, y=14..42
    # Back wall: oak acoustic vertical slats center + dark charcoal felt sides
    for y in range(14, 39):
        for x in range(6, 42):
            if 15 <= x <= 32:
                slat = (x - 15) % 2 == 0
                c = (ced[4] if y < 23 else ced[3]) if slat else cha[2]
            else:
                c = ibu[3] if y < 22 else ibu[2]
            cv.set(x, y, c)
    # Pod carpet/oak floor (y=39..42)
    cv.rect(6, 39, 41, 42, ibu[1])
    cv.hline(6, 41, 40, ibu[2])

    # Twin warm ceiling LED bars (y=15..16)
    for lx0 in (10, 27):
        cv.hline(lx0, lx0 + 10, 15, yel[5])
        cv.hline(lx0 - 1, lx0 + 11, 16, crm[5])

    # Small wall-mounted collaboration screen on center oak slat back wall
    cv.box(19, 19, 28, 25, gls[1], kuro[0])
    cv.rect(20, 20, 27, 24, gls[3])
    cv.hline(21, 24, 21, crm[6])
    cv.hline(21, 26, 23, R["teal"][5])

    # Facing Sage-Green Bench Seats (Left: x=6..16, Right: x=31..41)
    # Left bench backrest & 3/4 seat cushion
    cv.rect(6, 24, 10, 34, mid[4])
    cv.vline(10, 24, 33, mid[5])
    cv.hline(6, 10, 24, mid[6])
    # Left seat 3/4 top plane (y=32..35, 4px) + front bolster (y=36..38) + oak base (y=39..41)
    cv.rect(6, 32, 16, 35, mid[5])
    cv.hline(7, 16, 35, mid[6])
    cv.rect(6, 36, 16, 38, mid[3])
    cv.vline(16, 33, 38, mid[2])
    cv.rect(6, 39, 15, 41, ced[3])
    cv.hline(6, 15, 39, ced[2])

    # Right bench backrest & 3/4 seat cushion
    cv.rect(37, 24, 41, 34, mid[3])
    cv.vline(37, 24, 33, mid[5])
    cv.hline(37, 41, 24, mid[5])
    cv.rect(31, 32, 41, 35, mid[4])
    cv.hline(31, 40, 35, mid[5])
    cv.rect(31, 36, 41, 38, mid[2])
    cv.vline(31, 33, 38, mid[3])
    cv.rect(32, 39, 41, 41, ced[2])

    # Central meeting laptop table (x=17..30, y=29..41)
    # 5px 3/4 warm oak tabletop (y=29..33) + 1px front rim (y=34)
    wood_grain_top(cv, 17, 29, 30, 33, "cedar")
    cv.hline(17, 30, 34, ced[2])
    # Central steel column & floor plate
    cv.rect(22, 35, 25, 41, kuro[1])
    cv.vline(23, 35, 41, stl[2])
    cv.hline(20, 27, 41, kuro[2])
    # Open silver laptop & mug on central table
    cv.box(19, 25, 24, 29, gls[5], kuro[1])
    cv.hline(20, 23, 26, crm[6])
    cv.hline(19, 24, 30, stl[6])
    cv.rect(27, 29, 28, 31, R["white"][6])
    cv.set(27, 29, R["orange"][4])

    # Asymmetric acoustic glass door seam (x=30) & handle so center TV + table stay 100% clear
    cv.vline(6, 14, 42, gls[3])
    cv.vline(41, 14, 42, gls[2])
    cv.vline(30, 14, 42, gls[3])
    # Matte-black door pull handle
    cv.vline(28, 23, 28, kuro[0])
    cv.set(29, 24, stl[3])
    cv.set(29, 27, stl[3])
    # Crisp glass reflection accents on upper corners
    for d in range(4):
        cv.set(8 + d, 21 - d, gls[6])
        cv.set(9 + d, 23 - d, gls[5])
        cv.set(35 + d, 21 - d, gls[6])

    return cv.img


# ---------------------------------------------------------------------------
# 3. mo2k-c08-cowork-high-bar (4x2 = 64x32, Class A)
# Long warm-oak coworking bar desk with overhead brass strip lamp, power outlets,
# laptops, and 3 high stools
# ---------------------------------------------------------------------------
def gen_cowork_high_bar() -> Image.Image:
    cv = Canvas(64, 32)
    ced = R["cedar"]
    cha = R["cha"]
    kuro = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    crm = R["cream"]
    ibu = R["ibushi"]
    gls = R["glass"]
    tea = R["teal"]

    # Ground contact shadow under desk waterfall sides & 3 stools
    cv.hline(3, 61, 29, R["pavement"][2])
    for sx0 in (11, 27, 43):
        cv.hline(sx0, sx0 + 9, 30, R["pavement"][1])

    # Class A Waterfall Warm-Oak High Bar Desk: x=3..60, y=10..28
    # Strictly vertical left/right outer edges x=3 and x=60
    # 7px deep 3/4 tabletop: y=10..16
    wood_grain_top(cv, 3, 10, 60, 16, "cedar")
    cv.hline(3, 60, 10, ced[3])
    cv.vline(3, 10, 28, cha[2])
    cv.vline(60, 10, 28, cha[1])

    # Center recessed power/USB cable trough along bar top (x=10..53, y=12..13)
    cv.rect(10, 12, 53, 13, kuro[1])
    for px in (14, 17, 29, 32, 45, 48):
        cv.set(px, 12, R["white"][5])
    cv.set(20, 12, R["orange"][4])
    cv.set(35, 12, tea[4])

    # Thick front apron edge (y=17..18) + deep under-top shadow (y=19)
    cv.hline(4, 59, 17, ced[4])
    cv.hline(4, 59, 18, ced[2])
    cv.hline(4, 59, 19, cha[0])

    # Waterfall oak side slab legs (x=4..6 and x=57..59, y=17..28)
    for y in range(17, 29):
        cv.set(4, y, ced[5])
        cv.set(5, y, ced[4])
        cv.set(6, y, ced[3])
        cv.set(57, y, ced[3])
        cv.set(58, y, ced[3])
        cv.set(59, y, ced[2])
    cv.hline(3, 6, 28, cha[1])
    cv.hline(57, 60, 28, cha[1])

    # Recessed dark acoustic modesty panel & black steel footrest rail under bar
    cv.rect(7, 20, 56, 26, ibu[1])
    cv.hline(7, 56, 21, ibu[2])
    cv.hline(7, 56, 25, stl[2])
    cv.hline(7, 56, 26, kuro[0])

    # Overhead Brass Strip Gantry Lamp (mounted at x=8 and x=55, bar at y=2..4)
    cv.vline(8, 3, 12, kuro[1])
    cv.vline(9, 3, 12, stl[2])
    cv.vline(54, 3, 12, kuro[1])
    cv.vline(55, 3, 12, stl[2])
    # Desk mounting collars
    cv.hline(7, 10, 12, kuro[2])
    cv.hline(53, 56, 12, kuro[2])
    # Brushed brass horizontal lamp housing (x=7..56, y=2..4) + glowing warm LED strip (y=5)
    cv.hline(7, 56, 2, yel[2])
    cv.hline(7, 56, 3, yel[4])
    cv.hline(7, 56, 4, yel[3])
    cv.hline(9, 54, 5, yel[5])
    cv.set(7, 3, yel[1])
    cv.set(56, 3, yel[1])

    # Tabletop Props (Slim modern laptops, coffee mug, succulent, notebook)
    # Left laptop (x=12..18, y=8..14) + terracotta coffee mug
    cv.box(12, 8, 18, 12, gls[2], kuro[1])
    cv.hline(13, 16, 9, tea[5])
    cv.hline(13, 17, 10, crm[6])
    cv.hline(12, 18, 13, stl[6])
    cv.hline(12, 18, 14, stl[4])
    cv.rect(20, 13, 21, 15, R["aka"][5])
    cv.set(20, 13, crm[6])

    # Center small potted succulent + notebook & pen (x=26..37)
    cv.rect(26, 12, 28, 14, R["white"][5])
    cv.set(27, 10, R["foliage"][5])
    cv.set(26, 11, R["foliage"][4])
    cv.set(27, 11, R["foliage"][6])
    cv.set(28, 11, R["foliage"][3])
    cv.rect(30, 13, 35, 15, R["navy"][3])
    cv.hline(31, 34, 14, crm[6])
    cv.hline(36, 37, 14, yel[4])

    # Right laptop (x=44..50, y=8..14) + insulated bottle
    cv.box(44, 8, 50, 12, gls[3], kuro[1])
    cv.hline(45, 48, 9, crm[6])
    cv.hline(45, 49, 10, yel[4])
    cv.hline(44, 50, 13, stl[6])
    cv.hline(44, 50, 14, stl[4])
    cv.rect(52, 11, 53, 15, tea[4])
    cv.set(52, 10, stl[5])

    # 3 High Stools tucked in front (x=11..19, x=27..35, x=43..51; y=19..29)
    for sx in (11, 27, 43):
        # Molded 3/4 sage-charcoal saddle seat cushion (3px top y=19..21 + 1px front rim y=22)
        cv.hline(sx + 1, sx + 7, 19, R["midori"][6])
        cv.rect(sx, 20, sx + 8, 21, R["midori"][4])
        cv.hline(sx, sx + 8, 22, R["midori"][2])
        # 4 slender matte-black steel legs (back legs inner/darker, front legs outer to y=29)
        cv.vline(sx + 2, 23, 27, kuro[0])
        cv.vline(sx + 6, 23, 27, kuro[0])
        cv.vline(sx + 1, 23, 29, kuro[2])
        cv.vline(sx + 7, 23, 29, kuro[1])
        # Brushed steel footrest crossbar
        cv.hline(sx + 1, sx + 7, 26, stl[4])

    return cv.img


# ---------------------------------------------------------------------------
# 4. mo2k-c08-acoustic-sofa-hi (3x2 = 48x32, Class A)
# High-walled mustard-and-grey acoustic privacy lounge sofa alcove with compact
# round laptop pedestal table
# ---------------------------------------------------------------------------
def gen_acoustic_sofa_hi() -> Image.Image:
    cv = Canvas(48, 32)
    ibu = R["ibushi"]
    yel = R["yellow"]
    strw = R["straw"]
    kuro = R["kuro"]
    stl = R["steel"]
    wht = R["white"]
    ced = R["cedar"]
    tea = R["teal"]

    # Ground shadow
    cv.hline(4, 44, 29, R["pavement"][1])
    cv.hline(19, 31, 30, R["pavement"][1])
    cv.hline(5, 43, 30, R["pavement"][2])

    # Class A U-shaped high-wall acoustic sofa alcove: x=3..44, y=2..28
    # Strictly vertical outer left/right edges x=3 and x=44!
    # Continuous U-shaped 3/4 top rim: back wall top (y=2..5) + left/right wings (y=2..10, 9px U-wing top!)
    cv.rect(3, 2, 44, 5, ibu[4])
    cv.hline(3, 44, 2, ibu[1])
    cv.hline(4, 43, 3, ibu[5])
    # Inner mustard felt top lip along back wall
    cv.hline(8, 39, 5, yel[4])

    # Left wing (x=3..8) & Right wing (x=39..44) 3/4 top plane (y=3..10, 8px deep!)
    for wx0, wx1 in ((3, 8), (39, 44)):
        cv.rect(wx0, 3, wx1, 10, ibu[4])
        cv.vline(wx0 if wx0 == 3 else wx1, 2, 27, ibu[1])
        inner_x = wx1 if wx0 == 3 else wx0
        cv.vline(inner_x, 5, 10, yel[4])
        cv.vline(inner_x, 11, 25, ibu[1])
        cv.hline(wx0 + 1, wx1 - 1, 10, ibu[6])
        cv.hline(wx0, wx1, 11, ibu[2])
        # Front vertical face of acoustic side wing (y=12..26) with vertical quilted seam
        fill_c = ibu[3] if wx0 == 3 else ibu[2]
        seam_c = ibu[2] if wx0 == 3 else ibu[1]
        cv.rect(wx0 + 1, 12, wx1 - 1, 26, fill_c)
        cv.vline((wx0 + wx1) // 2, 12, 26, seam_c)
        cv.hline(wx0, wx1, 26, ibu[1])

    # High Quilted Mustard Inner Back Wall (x=9..38, y=6..17)
    cv.hline(9, 38, 6, yel[2])
    for y in range(7, 18):
        for x in range(9, 39):
            seam = (x - 9) % 5 == 0
            if seam:
                c = yel[1] if y > 13 else yel[2]
            else:
                c = yel[4] if (y < 11 and x < 30) else (yel[3] if y < 15 else strw[2])
            cv.set(x, y, c)

    # Cozy corner accent throw pillows (Teal on left, Cream-geometric on right)
    cv.box(10, 13, 15, 18, tea[4], tea[2])
    cv.hline(11, 14, 14, tea[5])
    cv.box(32, 13, 37, 18, R["kinari"][4], R["kinari"][1])
    cv.hline(33, 36, 15, R["aka"][4])

    # Plush Mustard Seat Cushions: 5px 3/4 top plane (y=18..22) + 3px front face (y=23..25)
    cv.rect(9, 18, 38, 22, yel[4])
    cv.hline(9, 38, 18, yel[3])
    cv.hline(10, 37, 22, yel[5])
    # Center cushion division seam
    cv.vline(23, 18, 25, yel[1])
    cv.rect(9, 23, 38, 25, yel[2])
    cv.hline(9, 38, 23, yel[3])
    cv.vline(23, 23, 25, yel[0])

    # Acoustic dark-grey base plinth & short matte-black feet (y=26..28)
    cv.rect(4, 26, 43, 27, ibu[1])
    for fx in (5, 6, 14, 33, 41, 42):
        cv.set(fx, 28, kuro[0])

    # Compact Round Laptop Pedestal Table in front-center (x=19..31, y=16..29)
    # 5px 3/4 elliptical white/oak tabletop (y=16..20) + 1px oak rim (y=21)
    cv.ellipse_fill(25, 18.5, 6.2, 2.5, ced[3])
    cv.ellipse_fill(25, 18.0, 5.8, 2.1, wht[5])
    cv.hline(21, 29, 17, wht[6])
    # Tiny open silver tablet/laptop + espresso cup on round table
    cv.rect(22, 16, 25, 18, stl[4])
    cv.hline(23, 24, 17, R["glass"][5])
    cv.hline(22, 26, 18, stl[6])
    cv.set(28, 18, R["aka"][4])
    # Slender black steel pedestal stem & flat disc base
    cv.rect(24, 21, 26, 28, kuro[1])
    cv.vline(25, 21, 28, stl[2])
    cv.hline(21, 29, 28, kuro[2])
    cv.hline(20, 30, 29, kuro[1])
    cv.hline(22, 28, 28, stl[3])

    return cv.img


# ---------------------------------------------------------------------------
# 5. mo2k-c08-beanbag-lounge (3x2 = 48x32, Class C)
# Relaxed startup lounge corner pairing two plump teal & terracotta beanbag chairs
# around a low plywood coffee table
# ---------------------------------------------------------------------------
def gen_beanbag_lounge() -> Image.Image:
    cv = Canvas(48, 32)
    tea = R["teal"]
    aka = R["aka"]
    brk = R["brick"]
    crm = R["cream"]
    ced = R["cedar"]
    kuro = R["kuro"]
    yel = R["yellow"]

    # Soft opaque ground contact shadows under left beanbag, right beanbag, center table
    cv.ellipse_fill(10.5, 26.5, 8.0, 2.6, R["pavement"][1])
    cv.ellipse_fill(37.0, 27.0, 7.8, 2.6, R["pavement"][1])
    cv.hline(17, 30, 28, R["pavement"][2])

    # --- Left Plump Teal Beanbag Lounger (x=2..18, y=5..26) ---
    # Base pouf body
    cv.ellipse_fill(10.5, 19.5, 7.8, 6.8, tea[1])
    cv.ellipse_fill(10.2, 19.0, 7.0, 6.0, tea[2])
    cv.ellipse_fill(10.0, 18.2, 6.0, 5.0, tea[3])
    # Raised ergonomic pear backrest peak on top-left (x=4..14, y=5..16)
    cv.ellipse_fill(8.5, 11.5, 5.2, 6.2, tea[1])
    cv.ellipse_fill(8.5, 11.2, 4.4, 5.4, tea[3])
    cv.ellipse_fill(8.0, 9.5, 3.2, 3.6, tea[4])
    cv.hline(6, 9, 7, tea[5])
    cv.set(7, 6, tea[5])
    # Cozy sunken seat bowl & plump front bolster crease (facing center-right)
    cv.ellipse_fill(11.5, 16.5, 4.2, 2.8, tea[2])
    cv.hline(9, 14, 15, tea[1])   # deep organic seat crease fold
    cv.hline(8, 12, 14, tea[2])
    cv.hline(9, 15, 19, tea[4])   # plump front seat lip highlight
    cv.hline(10, 14, 20, tea[5])
    # Sewn gore panel seam lines
    for sy in range(8, 16):
        cv.set(5 + (sy - 8) // 3, sy, tea[2])
    # Soft organic cream/mustard lumbar pillow nestled in seat curve
    cv.ellipse_fill(10.5, 14.5, 2.3, 1.5, yel[4])
    cv.hline(10, 11, 14, yel[5])

    # --- Right Plump Terracotta Beanbag Chair (x=29..45, y=6..27) ---
    cv.ellipse_fill(37.0, 20.0, 7.8, 6.8, aka[1])
    cv.ellipse_fill(37.0, 19.3, 7.0, 6.0, aka[3])
    cv.ellipse_fill(36.6, 18.5, 6.0, 5.0, aka[4])
    # Raised pear backrest peak on top-right (x=33..43, y=6..16)
    cv.ellipse_fill(38.8, 12.0, 5.0, 6.0, aka[2])
    cv.ellipse_fill(38.5, 11.6, 4.2, 5.2, aka[4])
    cv.ellipse_fill(38.0, 9.8, 3.0, 3.3, aka[5])
    cv.hline(36, 39, 8, aka[6])
    # Cozy sunken seat bowl facing center-left + plump front bolster
    cv.ellipse_fill(35.2, 17.2, 4.0, 2.6, brk[3])
    cv.hline(33, 38, 16, aka[2])  # fold crease
    cv.hline(32, 38, 20, aka[5])  # sunlit front cushion lip
    cv.hline(33, 37, 21, aka[6])
    # Sewn seam detail
    for sy in range(9, 17):
        cv.set(41 - (sy - 9) // 3, sy, aka[3])

    # --- Center Low Birch-Plywood Coffee Table (x=16..31, y=18..28, Class C) ---
    # Depth-offset short low-profile wooden peg legs (back legs y=23..25, front legs y=23..28)
    cv.vline(19, 23, 25, ced[2])
    cv.vline(28, 23, 25, ced[2])
    cv.vline(17, 23, 28, ced[4])
    cv.vline(18, 23, 28, ced[3])
    cv.vline(29, 23, 28, ced[4])
    cv.vline(30, 23, 28, ced[2])

    # Rounded low birch-plywood 3/4 tabletop (y=18..22, 5px top + 1px striped plywood edge y=23)
    cv.rect(17, 18, 30, 22, crm[5])
    cv.vline(16, 19, 22, crm[4])
    cv.vline(31, 19, 22, crm[3])
    cv.hline(18, 29, 18, ced[3])
    cv.hline(18, 29, 19, crm[6])
    cv.hline(17, 30, 22, crm[6])
    # Layered birch plywood edge-grain rim (y=23)
    for x in range(17, 31):
        cv.set(x, 23, ced[4] if x % 2 == 0 else ced[3])
    cv.set(16, 22, ced[2])
    cv.set(31, 22, ced[2])

    # Props on low coffee table: open design magazine, two startup mugs
    cv.rect(18, 19, 22, 21, R["white"][6])
    cv.set(19, 20, R["blue"][4])
    cv.set(21, 20, aka[4])
    # Yellow & navy ceramic coffee mugs
    cv.rect(24, 18, 25, 20, yel[4])
    cv.set(24, 18, crm[6])
    cv.rect(27, 19, 28, 21, R["navy"][4])
    cv.set(27, 19, crm[6])

    return cv.img


# ---------------------------------------------------------------------------
# 6. mo2k-c08-nap-capsule-off (3x2 = 48x32, Class A)
# Sleek white-and-navy ergonomic office power-nap recliner pod with curved
# privacy visor and reading light
# ---------------------------------------------------------------------------
def gen_nap_capsule_off() -> Image.Image:
    cv = Canvas(48, 32)
    wht = R["white"]
    cw = R["coolwhite"]
    nav = R["navy"]
    stl = R["steel"]
    kuro = R["kuro"]
    tea = R["teal"]
    yel = R["yellow"]

    # Ground contact shadow
    cv.hline(8, 43, 29, R["pavement"][1])
    cv.hline(10, 42, 30, R["pavement"][2])

    # Sculpted White-and-Steel Pedestal Base (x=13..35, y=23..28)
    cv.rect(14, 24, 34, 28, cw[2])
    cv.hline(15, 33, 24, wht[5])
    cv.hline(13, 35, 27, stl[2])
    cv.hline(13, 35, 28, kuro[1])
    # Subtle calming cyan/teal ambient status LED strip on pedestal base
    cv.hline(21, 27, 27, tea[4])
    cv.hline(22, 26, 27, tea[5])

    # Ergonomic Zero-Gravity Recliner Bed extending right (x=19..45, y=11..24)
    # 3/4 back edge & sculpted white outer cradle rail
    for x in range(19, 45):
        # Ergonomic wave curve: lower hip at x=22..28, raised knee support at x=33..38, foot end x=39..44
        if x < 28:
            y_top = 13
        elif x < 32:
            y_top = 12
        elif x < 39:
            y_top = 11
        else:
            y_top = 12 + (x - 39) // 2
        y_bot = y_top + 10
        # Navy 3/4 quilted mattress surface (6px deep: y_top .. y_top+5)
        for y in range(y_top, y_top + 6):
            pad_seam = (x - 19) % 5 == 0
            if y == y_top:
                c = nav[1]
            elif pad_seam:
                c = nav[2]
            elif y <= y_top + 2:
                c = nav[4] if x in range(32, 39) else nav[3]
            else:
                c = nav[3] if y < y_top + 5 else nav[5]
            cv.set(x, y, c)
        # Sleek white contoured side bolster rail (y_top+6 .. y_bot)
        cv.set(x, y_top + 6, wht[6])
        cv.set(x, y_top + 7, wht[5])
        cv.set(x, y_top + 8, cw[3])
        cv.set(x, y_top + 9, cw[1])
    # Rounded footrest end cap (x=45)
    cv.vline(45, 15, 21, cw[2])
    cv.vline(44, 15, 20, wht[5])

    # Curved White Spherical/Domed Privacy Visor Hood on Left (x=3..24, y=3..24)
    # Shows wide 8px 3/4 top dome plane (y=3..10) + curved front shell + open interior mouth on right!
    cv.ellipse_fill(13.5, 13.5, 10.5, 10.2, cw[1])
    cv.ellipse_fill(13.5, 13.2, 9.6, 9.3, cw[3])
    cv.ellipse_fill(13.0, 11.8, 8.8, 7.8, wht[5])
    # Sunlit 3/4 top dome highlight plane (y=4..9)
    cv.ellipse_fill(12.2, 7.5, 6.5, 3.0, wht[6])
    # Architectural visor rotation seam groove across top dome
    for x in range(6, 20):
        sy = 7 + abs(x - 13) // 4
        cv.set(x, sy, cw[2])

    # Open right mouth of privacy hood revealing cozy dark-navy acoustic interior (x=17..24, y=7..20)
    cv.ellipse_fill(20.5, 13.8, 3.6, 6.2, nav[0])
    cv.ellipse_fill(20.0, 14.0, 2.8, 5.2, nav[1])
    # Warm glowing LED reading light tucked inside upper visor arch (x=19..21, y=8..9)
    cv.hline(19, 21, 8, yel[5])
    cv.hline(18, 21, 9, yel[4])
    # Soft navy & light-blue ergonomic head pillow inside hood (x=17..22, y=14..17)
    cv.rect(17, 14, 21, 17, nav[4])
    cv.hline(18, 21, 14, nav[5])

    # Seamless lower white chassis cradle sweep joining hood & recliner rail
    cv.hline(14, 24, 19, wht[6])
    cv.hline(13, 24, 20, wht[5])
    cv.hline(12, 24, 21, cw[3])
    cv.hline(13, 24, 22, cw[1])
    # Front visor lip bevel & brushed aluminum pivot hinge disc (x=12..16, y=14..18)
    for y in range(7, 20):
        cv.set(17, y, wht[6] if y < 16 else cw[3])
    cv.ellipse_fill(13.0, 16.0, 2.3, 2.3, stl[2])
    cv.ellipse_fill(13.0, 16.0, 1.5, 1.5, stl[5])
    cv.set(13, 16, tea[5])

    return cv.img


# ---------------------------------------------------------------------------
# 7. mo2k-c08-hotdesk-lockers (3x3 = 48x48, Class A)
# Grid of pastel-wood and white hot-desk office personal lockers with digital
# RFID handles and potted plants on top
# ---------------------------------------------------------------------------
def gen_hotdesk_lockers() -> Image.Image:
    cv = Canvas(48, 48)
    ced = R["cedar"]
    crm = R["cream"]
    wht = R["white"]
    mid = R["midori"]
    kin = R["kinari"]
    kuro = R["kuro"]
    fol = R["foliage"]
    grn = R["green"]
    tea = R["teal"]

    # Ground contact shadow
    cv.hline(4, 45, 46, R["pavement"][1])
    cv.hline(5, 44, 47, R["pavement"][2])
    cv.vline(45, 42, 46, R["pavement"][2])

    # Strictly vertical Class A Locker Cabinet: x=3..44, y=9..45
    # 7px deep 3/4 Top Plane: y=9..15
    wood_grain_top(cv, 3, 9, 44, 15, "cedar")
    cv.hline(3, 44, 9, ced[2])
    cv.vline(3, 9, 45, ced[1])
    cv.vline(44, 9, 45, ced[1])
    cv.hline(4, 43, 15, ced[6])
    cv.hline(3, 44, 16, ced[2])

    # Outer oak cabinet frame & dark recessed plinth base (y=17..45)
    cv.rect(3, 17, 44, 43, ced[3])
    cv.vline(4, 17, 43, ced[5])
    cv.vline(43, 17, 43, ced[3])
    cv.rect(4, 44, 43, 45, kuro[1])
    cv.hline(4, 43, 43, ced[2])

    # 4 cols x 3 rows of personal hot-desk lockers (col widths 9px, row heights 8px)
    # Cols: (5..13), (15..23), (25..33), (35..42->make symmetric: x=4..43 -> 5..13, 15..23, 25..33, 35..43? 43 is frame, so 4..43:
    # Let's use cabinet x=2..45 (width 44px): frame x=2..3 and x=44..45, inner x=4..43 (40px = 4*9 + 3*1 + 1):
    # Wait: with x=3..44 (42px): frame at x=3..4 and x=43..44 leaves x=5..42 (38px): 4 doors of 8px + 3 gaps of 2px = 38px!
    # Or 1px gaps: x=5..13 (9), 15..23 (9), 25..33 (9), 35..42 (8). Better: make cabinet x=2..45 so all 4 columns are an exact crisp 9px!
    cv.rect(2, 9, 45, 45, CLEAR)
    cv.hline(3, 46, 46, R["pavement"][1])
    cv.hline(4, 45, 47, R["pavement"][2])
    cv.vline(46, 42, 46, R["pavement"][2])

    wood_grain_top(cv, 2, 9, 45, 15, "cedar")
    cv.hline(2, 45, 9, ced[2])
    cv.vline(2, 9, 45, ced[1])
    cv.vline(45, 9, 45, ced[1])
    cv.hline(3, 44, 15, ced[6])
    cv.hline(2, 45, 16, ced[2])

    cv.rect(2, 17, 45, 43, ced[2])
    cv.vline(3, 17, 43, ced[5])
    cv.vline(44, 17, 43, ced[3])
    cv.rect(3, 44, 44, 45, kuro[1])
    cv.hline(2, 45, 45, kuro[0])

    # Pastel-wood & white Scandinavian colorway grid (4 cols x 3 rows)
    # styles: "white", "birch", "sage", "sand"
    door_styles = [
        ["white", "birch", "white", "sage"],
        ["birch", "white", "sand", "white"],
        ["sage", "white", "birch", "white"],
    ]
    occupied = [
        [False, True, False, False],
        [True, False, False, True],
        [False, False, True, False],
    ]
    col_xs = [5, 15, 25, 35]  # each 9px wide: 5..13, 15..23, 25..33, 35..43 (44 is oak frame!)
    row_ys = [17, 26, 35]     # each 8px tall: 17..24, 26..33, 35..42

    for r_idx, ry in enumerate(row_ys):
        for c_idx, cx in enumerate(col_xs):
            st = door_styles[r_idx][c_idx]
            if st == "white":
                c_fill, c_hi, c_sh = wht[5], wht[6], wht[3]
            elif st == "birch":
                c_fill, c_hi, c_sh = crm[4], crm[6], crm[2]
            elif st == "sage":
                c_fill, c_hi, c_sh = mid[6], mid[7], mid[4]
            else:
                c_fill, c_hi, c_sh = kin[4], kin[5], kin[2]

            cv.rect(cx, ry, cx + 8, ry + 7, c_fill)
            cv.hline(cx, cx + 8, ry, c_hi)
            cv.vline(cx, ry, ry + 7, c_hi)
            cv.hline(cx, cx + 8, ry + 7, c_sh)
            cv.vline(cx + 8, ry, ry + 7, c_sh)

            # Locker number slot & mail micro-slit on top-left
            cv.hline(cx + 1, cx + 3, ry + 1, c_sh)
            cv.hline(cx + 1, cx + 4, ry + 2, ced[3] if st == "birch" else wht[2])

            # Digital RFID handle puck on right-center (2x3 charcoal pad + LED dot)
            cv.rect(cx + 6, ry + 3, cx + 7, ry + 5, kuro[1])
            led = R["orange"][4] if occupied[r_idx][c_idx] else grn[4]
            cv.set(cx + 6, ry + 3, led)

    # Potted Plants & Organizer Box on Top Plane (y=1..13)
    # 1. Left planter (x=6..13, y=8..13): matte-white cylinder pot + upright snake plant blades
    cv.rect(7, 8, 13, 13, wht[5])
    cv.vline(13, 8, 13, wht[3])
    cv.hline(7, 13, 8, wht[6])
    cv.hline(8, 12, 13, wht[2])
    blades = [(8, 3, 7, fol[4]), (9, 2, 8, fol[6]), (10, 1, 8, grn[4]), (11, 3, 8, fol[5]), (12, 4, 8, fol[3])]
    for bx, by0, by1, bc in blades:
        cv.vline(bx, by0, by1, bc)
        cv.set(bx, by0, R["yellow"][4])

    # 2. Center wooden mail/magazine caddy + small teal succulent (x=18..29, y=7..13)
    cv.rect(18, 9, 24, 13, R["floorwood"][4])
    cv.hline(18, 24, 9, R["floorwood"][5])
    cv.hline(18, 24, 13, R["floorwood"][2])
    # Colorful binder/magazine tops peeking out
    cv.hline(19, 20, 7, tea[4])
    cv.hline(19, 20, 8, tea[3])
    cv.hline(21, 23, 8, R["aka"][4])
    # Small round terracotta succulent pot
    cv.rect(26, 10, 29, 13, R["aka"][4])
    cv.hline(26, 29, 10, R["aka"][5])
    cv.hline(26, 29, 9, tea[5])
    cv.hline(27, 28, 8, grn[5])

    # 3. Right planter (x=33..41, y=7..13): charcoal pot + lush clustered pothos cascading slightly
    cv.rect(34, 8, 41, 13, kuro[2])
    cv.hline(34, 41, 8, kuro[4])
    cv.vline(41, 8, 13, kuro[1])
    # Clustered leaf tufts (never a lollipop circle!)
    leaf_clusters = [
        (35, 6, fol[5]), (36, 5, fol[6]), (34, 7, fol[4]),
        (37, 4, grn[4]), (38, 5, fol[5]), (39, 6, fol[4]),
        (40, 6, fol[3]), (41, 7, fol[5]), (37, 7, fol[3]),
        # Trailing vine cascading over front-right corner of locker top
        (40, 13, fol[4]), (41, 14, fol[5]), (40, 15, grn[4]),
        (42, 15, fol[3]), (41, 16, fol[5]), (41, 18, fol[4]),
    ]
    for lx, ly, lc in leaf_clusters:
        cv.rect(lx, ly, lx + 1, ly + 1, lc)
    cv.set(36, 4, grn[5])
    cv.set(39, 5, grn[5])

    return cv.img


# ---------------------------------------------------------------------------
# 8. mo2k-c08-step-bleacher-st (4x3 = 64x48, Class A)
# Three-tier birch-plywood startup amphitheater seating steps scattered with
# colorful cushions for all-hands talks
# ---------------------------------------------------------------------------
def gen_step_bleacher_st() -> Image.Image:
    cv = Canvas(64, 48)
    ced = R["cedar"]
    crm = R["cream"]
    cha = R["cha"]
    kuro = R["kuro"]
    stl = R["steel"]
    yel = R["yellow"]
    tea = R["teal"]
    aka = R["aka"]
    nav = R["navy"]
    mid = R["midori"]

    # Ground contact shadow
    cv.hline(3, 62, 46, R["pavement"][1])
    cv.hline(4, 61, 47, R["pavement"][2])
    cv.vline(62, 41, 46, R["pavement"][2])

    # Strictly vertical Class A outer silhouette: x=2..61, y=3..45 (zero trapezoid!)
    # Low matte-black back guardrail along top rear (y=3..5)
    cv.hline(3, 60, 3, kuro[2])
    cv.hline(3, 60, 4, stl[3])
    for post_x in (4, 18, 31, 45, 59):
        cv.vline(post_x, 3, 6, kuro[1])

    # Helper to draw vertical slatted birch front riser
    def draw_riser(x0: int, x1: int, y0: int, y1: int) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if y == y0:
                    c = cha[2]
                elif (x - x0) % 3 == 0:
                    c = ced[3]
                else:
                    c = ced[4] if y < (y0 + y1) // 2 else ced[3]
                cv.set(x, y, c)

    # Helper to draw birch plywood 3/4 tread top plane
    def draw_tread(x0: int, x1: int, y0: int, y1: int) -> None:
        for y in range(y0, y1):
            for x in range(x0, x1 + 1):
                c = crm[5] if (y - y0) % 2 == 0 else crm[4]
                if (x + y * 5) % 11 == 0:
                    c = ced[5]
                cv.set(x, y, c)
        cv.hline(x0, x1, y1, crm[6])  # bright 1px plywood nose highlight

    # Outer solid birch cheek-wall side trims (strictly vertical x=2..3 and x=60..61!)
    cv.rect(2, 6, 3, 45, ced[4])
    cv.vline(2, 6, 45, cha[1])
    cv.rect(60, 6, 61, 45, ced[3])
    cv.vline(61, 6, 45, cha[1])

    # --- TIER 3 (Upper Deck): Top Tread y=6..12 (7px), Front Riser y=13..19 (7px) ---
    draw_tread(4, 59, 6, 12)
    cv.hline(2, 61, 6, cha[2])
    draw_riser(4, 59, 13, 19)
    # Crisp overhang shadow at y=13 + warm LED cove accent at y=14
    cv.hline(4, 59, 13, cha[1])
    cv.hline(5, 25, 14, yel[4])
    cv.hline(38, 58, 14, yel[4])

    # --- TIER 2 (Middle Deck): Top Tread y=20..26 (7px), Front Riser y=27..33 (7px) ---
    draw_tread(4, 59, 20, 26)
    draw_riser(4, 59, 27, 33)
    cv.hline(4, 59, 27, cha[1])
    cv.hline(5, 25, 28, yel[4])
    cv.hline(38, 58, 28, yel[4])
    # Built-in book/storage cubby niches in Tier 2 riser (left x=8..18, right x=45..55)
    for nx0 in (8, 45):
        cv.rect(nx0, 28, nx0 + 10, 32, cha[1])
        cv.hline(nx0, nx0 + 10, 32, ced[5])
        # Tiny colorful stacked design books inside cubby
        cv.rect(nx0 + 1, 29, nx0 + 2, 31, tea[4])
        cv.rect(nx0 + 3, 30, nx0 + 4, 31, yel[4])
        cv.rect(nx0 + 5, 29, nx0 + 6, 31, aka[4])
        cv.hline(nx0 + 8, nx0 + 9, 31, R["white"][5])

    # --- TIER 1 (Lower Deck): Top Tread y=34..39 (6px), Front Riser y=40..44 + Plinth y=45 ---
    draw_tread(4, 59, 34, 39)
    draw_riser(4, 59, 40, 44)
    cv.hline(2, 61, 45, kuro[1])

    # --- Central Walking Stair Aisle (x=27..36) with intermediate half-steps ---
    for sy_tread, sy_riser in ((15, 18), (29, 32), (41, 44)):
        cv.vline(26, sy_tread - 2, sy_riser + 1, cha[2])
        cv.vline(37, sy_tread - 2, sy_riser + 1, cha[2])
        draw_tread(27, 36, sy_tread, sy_tread + 2)
        cv.hline(27, 36, sy_tread + 2, kuro[2])  # anti-slip stair nosing strip
        cv.rect(27, sy_riser, 36, sy_riser + 1, ced[2])

    # --- Scattered Colorful Cushions & All-Hands Props across the 3 Tiers ---
    def cushion(x0: int, y0: int, ramp: list[tuple[int, int, int, int]]) -> None:
        cv.rect(x0, y0, x0 + 6, y0 + 2, ramp[4])
        cv.hline(x0 + 1, x0 + 5, y0, ramp[5])
        cv.hline(x0, x0 + 6, y0 + 3, ramp[2])

    # Tier 3 cushions + open silver laptop
    cushion(7, 8, yel)
    cushion(17, 8, tea)
    cushion(40, 8, aka)
    # Open laptop on Tier 3 right
    cv.rect(50, 7, 55, 9, stl[5])
    cv.hline(51, 54, 8, R["glass"][5])
    cv.rect(50, 10, 55, 11, stl[6])

    # Tier 2 cushions
    cushion(6, 22, nav)
    cushion(16, 21, mid)
    cushion(39, 22, yel)
    cushion(49, 21, R["pink"])

    # Tier 1 cushions + takeaway coffee cup
    cushion(9, 35, tea)
    cushion(19, 35, aka)
    cushion(43, 35, mid)
    cv.rect(53, 35, 54, 37, R["white"][6])
    cv.set(53, 36, ced[4])

    return cv.img


# ---------------------------------------------------------------------------
# 9. mo2k-c08-foosball-startup (3x2 = 48x32, Class C)
# Classic wood-cabinet office foosball table with green pitch, red/blue
# miniature player rods, and score counters
# ---------------------------------------------------------------------------
def gen_foosball_startup() -> Image.Image:
    cv = Canvas(48, 32)
    ced = R["cedar"]
    wd = R["wood"]
    grn = R["green"]
    lwn = R["lawn"]
    wht = R["white"]
    red = R["red"]
    blu = R["blue"]
    stl = R["steel"]
    kuro = R["kuro"]

    # Ground contact shadow connecting the 4 legs
    cv.hline(6, 42, 29, R["pavement"][2])
    cv.hline(6, 10, 30, R["pavement"][1])
    cv.hline(38, 42, 30, R["pavement"][1])

    # Class C Depth-Offset Sturdy Table Legs (y=21..29)
    # Rear legs (offset inward & higher y=21..26, darker)
    cv.rect(10, 21, 12, 26, kuro[1])
    cv.rect(35, 21, 37, 26, kuro[1])
    cv.hline(12, 35, 24, kuro[2])  # cross stretcher bar
    # Front legs (outer & lower y=21..29, brighter bevel + chrome leveling feet)
    for lx in (6, 39):
        cv.rect(lx, 21, lx + 2, 28, kuro[2])
        cv.vline(lx, 21, 28, kuro[3])
        cv.vline(lx + 2, 21, 28, kuro[0])
        cv.hline(lx, lx + 2, 29, stl[5])

    # Back handle grips protruding north of cabinet (y=2..4)
    back_rods = [11, 21, 31]
    front_rods = [16, 26, 36]
    for rx in back_rods:
        cv.vline(rx, 2, 4, kuro[1])
        cv.set(rx, 2, kuro[3])

    # Main Wood Cabinet Box (x=4..43, y=5..21)
    # 3/4 Open Top Cabinet Rim & Pitch (y=5..16)
    cv.box(4, 5, 43, 16, ced[4], wd[1])
    # Thick left & right goal end rails (x=4..7 and x=40..43)
    cv.rect(4, 5, 7, 16, ced[5])
    cv.vline(4, 5, 16, wd[1])
    cv.rect(40, 5, 43, 16, ced[4])
    cv.vline(43, 5, 16, wd[1])
    # Top rail highlight
    cv.hline(5, 42, 5, ced[6])

    # Bead Score Counters mounted on Left (Red) and Right (Blue) goal rails
    cv.vline(6, 7, 13, stl[4])
    for sy in (8, 9, 12):
        cv.set(6, sy, red[4])
    cv.vline(41, 7, 13, stl[4])
    for sy in (8, 11, 12):
        cv.set(41, sy, blu[4])

    # Recessed Emerald Green Foosball Pitch (x=8..39, y=7..15)
    for y in range(7, 16):
        for x in range(8, 40):
            stripe = ((x - 8) // 4) % 2 == 0
            c = grn[3] if stripe else lwn[2]
            if y == 7:
                c = grn[1]  # cabinet inner north overhang shadow
            cv.set(x, y, c)
    # Goal mouths on left & right inner walls
    cv.vline(8, 9, 13, kuro[0])
    cv.vline(39, 9, 13, kuro[0])
    # Crisp white pitch markings (center line, penalty boxes, soccer ball)
    cv.vline(23, 8, 15, wht[5])
    cv.set(22, 11, wht[4])
    cv.set(24, 11, wht[4])
    # Left & right penalty box outlines
    cv.vline(10, 9, 13, wht[4])
    cv.vline(37, 9, 13, wht[4])
    # Tiny white soccer ball on pitch
    cv.set(24, 13, wht[6])

    # 6 Chrome Player Rods spanning y=6..16 with Red & Blue Miniature Players!
    all_rods = [
        (11, red, [9, 13]),
        (16, red, [8, 11, 14]),
        (21, blu, [9, 13]),
        (26, red, [8, 11, 14]),
        (31, blu, [9, 13]),
        (36, blu, [8, 11, 14]),
    ]
    for rx, team_ramp, py_list in all_rods:
        cv.vline(rx, 6, 16, stl[5])
        for py in py_list:
            # Tiny 3/4 player figure: head + team jersey + pitch drop shadow
            cv.set(rx, py - 1, R["cream"][5])
            cv.set(rx, py, team_ramp[4])
            cv.set(rx + 1, py, team_ramp[2])
            if py + 1 <= 15:
                cv.set(rx, py + 1, grn[1])

    # Front Wood Cabinet Apron (y=16..21)
    cv.hline(4, 43, 16, ced[6])
    cv.rect(5, 17, 42, 20, ced[3])
    cv.hline(5, 42, 17, ced[4])
    cv.hline(4, 43, 21, wd[1])
    cv.vline(4, 16, 21, wd[1])
    cv.vline(43, 16, 21, wd[1])
    # Center recessed ball-return pocket (x=21..26, y=18..20)
    cv.rect(21, 18, 26, 20, kuro[1])
    cv.hline(21, 26, 20, ced[5])
    # Chrome rod bearings along front apron + overhanging front black handles
    for rx in [11, 16, 21, 26, 31, 36]:
        cv.set(rx, 18, stl[5])
    for rx in front_rods:
        cv.set(rx, 19, stl[6])
        cv.vline(rx, 20, 22, kuro[1])
        cv.set(rx, 20, kuro[3])

    return cv.img


# ---------------------------------------------------------------------------
# 10. mo2k-c08-cowork-shelf-div (3x3 = 48x48, Class C)
# Airy matte-black steel grid bookshelf divider decorated with trailing pothos
# vines, design books, and trophies
# ---------------------------------------------------------------------------
def gen_cowork_shelf_div() -> Image.Image:
    cv = Canvas(48, 48)
    kuro = R["kuro"]
    stl = R["steel"]
    ced = R["cedar"]
    crm = R["cream"]
    fol = R["foliage"]
    grn = R["green"]
    yel = R["yellow"]
    tea = R["teal"]
    aka = R["aka"]
    nav = R["navy"]
    wht = R["white"]

    # Segmented ground contact shadow (airy open-frame shelf!)
    cv.hline(4, 44, 46, R["pavement"][2])
    for lx in (4, 17, 30, 42):
        cv.hline(lx, lx + 2, 46, R["pavement"][1])

    # Class C Open-Frame Steel Grid Structure (x=4..43, y=6..45)
    # 3/4 Rear depth-offset vertical posts (1px shifted up-right, darker kuro[0..1], leaving bays transparent!)
    rear_posts = [7, 19, 32, 44]
    front_posts = [4, 17, 30, 42]
    shelf_ys = [8, 19, 30, 41]  # each shelf has 2px 3/4 oak top (sy-2..sy-1) + 1px front steel bar (sy)

    for rx in rear_posts:
        cv.vline(rx, 5, 43, kuro[1])
    # Rear top horizontal steel bar
    cv.hline(7, 44, 5, kuro[1])

    # 4 Slim 3/4 Oak Shelf Planks inside Steel Grid Frames (keeping open transparent air between shelves!)
    for sy in shelf_ys:
        # 3/4 oak shelf top plane (2px deep: sy-2 .. sy-1)
        cv.hline(5, 43, sy - 2, ced[4])
        cv.hline(5, 43, sy - 1, ced[5])
        # Front matte-black steel shelf rail (sy)
        cv.hline(4, 43, sy, kuro[2])

    # Side ladder cross-bars on left (x=5..6) and right (x=42..43) to give 3/4 grid cage feel
    for r_y in (13, 24, 35):
        cv.hline(5, 7, r_y, kuro[1])
        cv.hline(42, 44, r_y, kuro[1])

    # Front vertical matte-black steel posts (crisp 2px / 1px slender industrial square tubing)
    for fx in front_posts:
        cv.vline(fx, 6, 45, kuro[1])
        cv.vline(fx + 1, 6, 45, kuro[2] if fx in (4, 42) else kuro[1])
        # Leveling feet
        cv.hline(fx, fx + 1, 45, stl[3])
    # Front top cap corners
    cv.hline(4, 7, 6, kuro[3])
    cv.hline(42, 44, 6, kuro[3])

    # --- Decor & Styling Across the 3x4 Open Bays (preserving plenty of transparent openings!) ---

    # TOP CROWN (above y=8 shelf):
    # Left: Terracotta pot + lush trailing golden pothos cascading down left side!
    cv.rect(8, 3, 13, 7, aka[4])
    cv.hline(8, 13, 3, aka[5])
    cv.vline(13, 3, 7, aka[2])
    pothos_top = [
        (7, 1, fol[5]), (9, 0, fol[6]), (11, 1, grn[4]), (13, 2, fol[4]),
        (6, 3, fol[4]), (8, 2, grn[5]), (10, 2, fol[5]), (12, 2, fol[3]),
        # Trailing vine 1 down front-left post & bay (y=5..16)
        (6, 5, fol[5]), (5, 7, grn[4]), (6, 9, fol[4]), (7, 11, fol[6]),
        (6, 13, fol[5]), (7, 15, grn[4]),
        # Trailing vine 2 inside left bay (y=7..14)
        (13, 6, fol[5]), (14, 8, grn[5]), (13, 10, fol[4]), (14, 12, fol[5]),
    ]
    for lx, ly, lc in pothos_top:
        cv.rect(lx, ly, lx + 1, ly + 1, lc)

    # Center Crown: Golden Startup Trophy Cup (x=22..26, y=1..7)
    cv.hline(22, 26, 7, kuro[1])
    cv.rect(23, 6, 25, 6, yel[3])
    cv.vline(24, 4, 5, yel[4])
    cv.rect(22, 1, 26, 3, yel[4])
    cv.hline(23, 25, 1, yel[5])
    cv.set(21, 2, yel[3])
    cv.set(27, 2, yel[3])

    # Right Crown: Minimalist white ceramic orb + small green plant (x=34..40)
    cv.rect(34, 4, 36, 7, wht[5])
    cv.set(34, 4, wht[6])
    cv.rect(38, 5, 40, 7, tea[3])
    cv.hline(38, 40, 4, fol[5])
    cv.set(39, 3, grn[5])

    # ROW 1 BAYS (y=9..18, transparent backdrop!):
    # Left bay: Small framed geometric art print leaning on right side (x=11..15, y=12..17)
    cv.box(11, 12, 15, 17, wht[6], kuro[2])
    cv.rect(12, 13, 14, 15, nav[4])
    cv.set(13, 14, yel[4])

    # Center bay: Upright colorful design monographs & startup books (x=19..27, y=11..17)
    books_r1 = [
        (19, 2, 11, nav[3], nav[4]),
        (21, 2, 10, aka[4], aka[5]),
        (23, 1, 12, yel[4], yel[5]),
        (24, 2, 11, tea[3], tea[4]),
        (26, 2, 12, wht[5], wht[6]),
    ]
    for bx, bw, by0, bc, bhi in books_r1:
        cv.rect(bx, by0, bx + bw - 1, 17, bc)
        cv.hline(bx, bx + bw - 1, by0, bhi)
    # Brass L-bookend
    cv.vline(28, 14, 17, yel[3])

    # Right bay: Crystal & gold polygon innovation award trophy (x=34..38, y=11..17)
    cv.hline(34, 38, 17, kuro[1])
    cv.rect(35, 12, 37, 16, R["glass"][5])
    cv.vline(35, 12, 15, R["glass"][6])
    cv.set(36, 11, R["glass"][6])
    cv.set(36, 14, yel[4])

    # ROW 2 BAYS (y=20..29, transparent backdrop!):
    # Left bay: Stacked horizontal coffee-table art books + brass mini-clock (x=7..15, y=24..28)
    cv.rect(7, 27, 15, 28, nav[3])
    cv.hline(7, 14, 27, wht[5])
    cv.rect(8, 25, 14, 26, aka[4])
    cv.hline(8, 13, 25, crm[6])
    cv.rect(10, 22, 12, 24, yel[4])
    cv.set(11, 23, wht[6])

    # Center bay: White ceramic planter + trailing pothos draping over middle shelf!
    cv.rect(21, 24, 26, 28, wht[5])
    cv.hline(21, 26, 24, wht[6])
    cv.vline(26, 24, 28, wht[3])
    pothos_mid = [
        (20, 22, fol[5]), (22, 21, grn[5]), (24, 22, fol[6]), (26, 23, fol[4]),
        (21, 23, fol[4]), (25, 25, fol[5]), (26, 27, grn[4]), (25, 29, fol[5]),
        (26, 31, fol[4]), (25, 33, grn[4]),
    ]
    for lx, ly, lc in pothos_mid:
        cv.rect(lx, ly, lx + 1, ly + 1, lc)

    # Right bay: Upright color-coded studio binders (x=35..41, y=22..28)
    for idx, (bx, ramp_b) in enumerate(((35, tea), (37, crm), (39, R["orange"]))):
        cv.rect(bx, 22, bx + 1, 28, ramp_b[4])
        cv.hline(bx, bx + 1, 22, ramp_b[5])
        cv.set(bx, 26, wht[6])

    # ROW 3 BAYS (y=31..40, transparent backdrop!):
    # Left bay: Woven natural straw/birch storage basket (x=7..15, y=34..39)
    strw = R["straw"]
    for y in range(34, 40):
        for x in range(7, 16):
            c = strw[4] if (x + y) % 2 == 0 else strw[3]
            if y == 34:
                c = strw[5]
            cv.set(x, y, c)
    cv.hline(10, 12, 35, kuro[1])  # basket cutout handle

    # Center bay: Framed launch poster / album sleeve leaning in bay (x=19..25, y=33..39)
    cv.box(19, 33, 25, 39, crm[6], ced[3])
    cv.rect(20, 34, 24, 37, tea[3])
    cv.rect(21, 35, 23, 36, yel[5])

    # Right bay: Matching grey felt & oak storage box (x=33..40, y=34..39)
    ibu = R["ibushi"]
    cv.rect(33, 34, 40, 39, ibu[4])
    cv.hline(33, 40, 34, ced[5])
    cv.vline(40, 34, 39, ibu[2])
    cv.hline(36, 37, 36, kuro[1])

    return cv.img


SPRITES = [
    ("mo2k-c08-phone-booth-1p", "Class A (2x3)", gen_phone_booth_1p),
    ("mo2k-c08-focus-pod-2p", "Class A (3x3)", gen_focus_pod_2p),
    ("mo2k-c08-cowork-high-bar", "Class A (4x2)", gen_cowork_high_bar),
    ("mo2k-c08-acoustic-sofa-hi", "Class A (3x2)", gen_acoustic_sofa_hi),
    ("mo2k-c08-beanbag-lounge", "Class C (3x2)", gen_beanbag_lounge),
    ("mo2k-c08-nap-capsule-off", "Class A (3x2)", gen_nap_capsule_off),
    ("mo2k-c08-hotdesk-lockers", "Class A (3x3)", gen_hotdesk_lockers),
    ("mo2k-c08-step-bleacher-st", "Class A (4x3)", gen_step_bleacher_st),
    ("mo2k-c08-foosball-startup", "Class C (3x2)", gen_foosball_startup),
    ("mo2k-c08-cowork-shelf-div", "Class C (3x3)", gen_cowork_shelf_div),
]


def verify_image(name: str, img: Image.Image) -> None:
    px = img.load()
    w, h = img.size
    assert w % 16 == 0 and h % 16 == 0, f"{name}: invalid size {w}x{h}"
    pv = 0
    av = 0
    blk = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                av += 1
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    blk += 1
                if (r, g, b) not in ALLOWED_RGB:
                    pv += 1
    assert pv == 0 and av == 0 and blk == 0, f"{name}: pv={pv}, av={av}, blk={blk}"


def build_preview(rendered: list[tuple[str, str, Image.Image]]) -> None:
    scale = 4
    cols = 5
    rows = 2
    cell_w = 280
    cell_h = 260
    pad = 16
    sheet_w = pad * 2 + cols * cell_w
    sheet_h = 56 + rows * cell_h + pad

    bg = (42, 38, 64, 255)
    card_bg = (58, 52, 82, 255)
    checker_a = (72, 66, 96, 255)
    checker_b = (64, 58, 88, 255)

    sheet = Image.new("RGBA", (sheet_w, sheet_h), bg)
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 18),
        "Modern Objects 2000 — c08_b07 (Coworking · Phone Booths · Startup Lounge) — 4x Nearest QA",
        fill=(252, 250, 244, 255),
        font=font,
    )

    for idx, (sid, cls_label, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = 52 + row * cell_h
        draw.rectangle([cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6], fill=card_bg, outline=(112, 106, 128, 255))

        up = img.resize((img.width * scale, img.height * scale), Image.Resampling.NEAREST)
        stage_x = cx0 + (cell_w - up.width) // 2
        stage_y = cy0 + 24 + (192 - up.height) // 2

        # 16px tile grid checkerboard at 4x (64x64 blocks, 32x32 sub-checks)
        for ty in range(0, up.height, 32):
            for tx in range(0, up.width, 32):
                cc = checker_a if ((tx // 32) + (ty // 32)) % 2 == 0 else checker_b
                draw.rectangle(
                    [stage_x + tx, stage_y + ty, stage_x + min(tx + 32, up.width) - 1, stage_y + min(ty + 32, up.height) - 1],
                    fill=cc,
                )

        sheet.alpha_composite(up, (stage_x, stage_y))
        short_id = sid.replace("mo2k-c08-", "")
        draw.text((cx0 + 12, cy0 + cell_h - 38), short_id, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 12, cy0 + cell_h - 22), f"{cls_label}  [{img.width}x{img.height}px]", fill=(196, 224, 228, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, str, Image.Image]] = []
    for sid, cls_label, fn in SPRITES:
        img = fn()
        verify_image(sid, img)
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, cls_label, img))
        print(f"OK  {sid}.png  ({img.width}x{img.height})")
    build_preview(rendered)
    print(f"Saved 4x QA preview -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
