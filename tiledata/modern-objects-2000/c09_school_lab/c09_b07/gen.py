#!/usr/bin/env python3
"""
Blank-slate 1-Pass object-gen-v2 generator for Modern Objects 2000:
Category c09_school_lab — Batch c09_b07 (보건실·급식실·학생식당·매점 10종)

Strictly locked 100% to harness/object-gen-v2/palettes/fable-city.json:
- Binary alpha only (0 or 255)
- Zero pure black (#000000)
- Form-Class A/C physical-depth 3/4 top-down orthographic projection
  (strictly vertical outer silhouettes, 5-13px clear top planes, zero side-wall extrusion,
   zero 1-point trapezoids)
"""

from __future__ import annotations

import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"


def load_palette() -> dict[str, list[tuple[int, int, int, int]]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int, int]]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[tuple[int, int, int, int]] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


P = load_palette()


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()

    def set(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: tuple[int, int, int, int]) -> None:
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def frame(self, x0: int, y0: int, x1: int, y1: int, c: tuple[int, int, int, int]) -> None:
        self.hline(x0, x1, y0, c)
        self.hline(x0, x1, y1, c)
        self.vline(x0, y0, y1, c)
        self.vline(x1, y0, y1, c)


def make_infirmary_bed() -> Image.Image:
    """1. mo2k-c09-infirmary-bed (32x48, Class A)
    Clean white school-nurse infirmary cot with pale-blue blanket, crisp pillow,
    and light-mint privacy curtain rail.
    """
    c = Canvas(32, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    bl = P["blue"]
    tl = P["teal"]
    pv = P["pavement"]
    wd = P["wood"]
    rd = P["red"]

    # Ground contact shadow
    c.rect(6, 44, 29, 46, pv[0])
    c.hline(7, 28, 46, pv[1])
    c.rect(2, 35, 9, 36, pv[0])

    # Overhead chrome privacy curtain track (strictly rectilinear 3/4 rail)
    c.hline(2, 28, 2, st[5])
    c.hline(2, 28, 3, st[2])
    c.vline(8, 0, 2, st[4])
    c.vline(24, 0, 2, st[4])
    c.vline(2, 2, 7, st[4])
    c.vline(28, 2, 8, st[3])
    for rx in range(3, 27, 3):
        c.set(rx, 2, wh[6])

    # Gathered light-mint privacy curtain hanging along left side (x=2..9, y=4..35)
    for y in range(4, 35):
        c.set(2, y, tl[2])
        c.set(3, y, tl[4])
        c.set(4, y, tl[5])
        c.set(5, y, tl[3])
        c.set(6, y, tl[5])
        c.set(7, y, cw[5] if y < 20 else tl[5])
        c.set(8, y, tl[4])
        c.set(9, y, tl[2])
    # Crisp white tie-back sash at y=19..20
    c.rect(3, 19, 8, 20, wh[6])
    c.hline(3, 8, 21, tl[2])
    # Scalloped bottom curtain hem (y=34..35)
    for x in range(2, 10):
        c.set(x, 34, tl[3] if x % 2 == 0 else tl[1])
        if x % 2 == 0:
            c.set(x, 35, tl[2])

    # White tubular steel headboard (x=7..27, y=6..12)
    c.hline(8, 26, 6, cw[1])
    c.hline(8, 26, 7, wh[6])
    c.hline(8, 26, 8, cw[3])
    c.vline(7, 7, 13, cw[0])
    c.vline(8, 7, 13, wh[6])
    c.vline(26, 7, 13, cw[4])
    c.vline(27, 7, 13, cw[0])
    c.rect(9, 9, 25, 11, cw[2])
    for sx in (11, 14, 17, 20, 23):
        c.vline(sx, 9, 11, cw[5])
        c.vline(sx + 1, 9, 11, st[2])

    # Main Class A Cot Mattress & Frame (x=7..27, y=12..42, strictly vertical outer silhouette)
    c.vline(7, 12, 43, cw[0])
    c.vline(27, 12, 43, cw[0])

    # Top horizontal sleeping surface (y=12..34 = 23px deep 3/4 top plane!)
    # Upper white sheet with subtle shadow pocket so pillow pops crisply
    c.rect(8, 12, 26, 20, cw[4])
    c.hline(8, 26, 12, cw[2])
    c.vline(8, 13, 20, wh[5])
    c.vline(26, 13, 20, cw[3])

    # Plump white hospital pillow with drop shadow (x=11..23, y=13..18)
    c.rect(11, 14, 24, 19, cw[2])  # pillow shadow on sheet
    c.frame(11, 13, 23, 18, cw[2])
    c.rect(12, 14, 22, 17, wh[6])
    c.hline(12, 22, 17, cw[4])
    c.hline(15, 19, 15, cw[4])     # soft center crease

    # Folded white sheet turn-down collar (y=20..22)
    c.rect(8, 20, 26, 21, wh[6])
    c.hline(8, 26, 22, cw[2])

    # Pale sky-blue blanket top plane (y=23..33)
    c.rect(8, 23, 26, 33, bl[5])
    c.vline(8, 23, 33, cw[5])
    c.vline(25, 23, 33, bl[4])
    c.vline(26, 23, 33, bl[3])
    c.hline(9, 24, 23, cw[5])
    c.hline(10, 23, 27, bl[4])
    c.hline(11, 22, 28, cw[5])
    c.hline(10, 24, 31, bl[4])
    # Small white medical cross woven on blanket corner
    c.hline(21, 23, 25, wh[6])
    c.vline(22, 24, 26, wh[6])

    # 1px front mattress lip + vertical blue blanket drape (y=34..38)
    c.hline(8, 26, 34, cw[5])
    c.rect(8, 35, 26, 38, bl[4])
    c.hline(8, 26, 38, bl[2])

    # Open-spindle white tubular footboard in front of blanket drape (y=33..41)
    c.hline(8, 26, 33, cw[1])
    c.hline(8, 26, 34, wh[6])
    for post_x in (11, 23):
        c.vline(post_x, 35, 39, cw[5])
        c.vline(post_x + 1, 35, 39, cw[2])
    # Lower white steel bed frame rail (y=39..41)
    c.rect(8, 39, 26, 40, cw[4])
    c.hline(8, 26, 39, wh[6])
    c.hline(8, 26, 41, st[2])

    # Corner legs & locking hospital caster wheels
    for lx in (7, 25):
        c.rect(lx, 34, lx + 2, 42, cw[4])
        c.vline(lx, 34, 42, cw[0])
        c.vline(lx + 2, 34, 42, st[2])
        c.rect(lx, 43, lx + 2, 44, st[1])
        c.set(lx + 1, 43, st[5])

    # Hanging wooden patient fever-chart clipboard on footboard center (x=14..20, y=35..41)
    c.rect(14, 35, 20, 41, wd[5])
    c.frame(14, 35, 20, 41, wd[2])
    c.hline(16, 18, 35, st[6])
    c.rect(15, 36, 19, 40, wh[6])
    c.set(16, 37, rd[3])
    c.hline(16, 18, 39, bl[4])

    return c.img


def make_height_weight_scale() -> Image.Image:
    """2. mo2k-c09-height-weight-sc (16x48, Class C)
    Classic white school infirmary stadiometer height-and-weight scale
    with sliding head bar and digital platform.
    """
    c = Canvas(16, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    kr = P["kuro"]
    bl = P["blue"]
    tl = P["teal"]
    rd = P["red"]
    pv = P["pavement"]

    # Ground contact shadow
    c.rect(2, 44, 14, 46, pv[0])
    c.hline(3, 13, 46, pv[1])

    # Scale base platform (x=2..13, y=34..44) — deep 6px 3/4 top rubber mat + front skirt
    c.frame(2, 34, 13, 44, st[1])
    c.rect(3, 35, 12, 40, cw[4])
    c.hline(3, 12, 34, wh[6])
    # Dark non-slip rubber standing mat (x=4..11, y=35..40)
    c.rect(4, 35, 11, 40, kr[2])
    # Distinct left & right foot-pad guides
    c.rect(5, 36, 6, 39, kr[4])
    c.rect(9, 36, 10, 39, kr[4])
    c.set(5, 36, st[4])
    c.set(9, 36, st[4])
    # 1px bright front platform lip + 3px vertical front base housing
    c.hline(3, 12, 41, wh[6])
    c.rect(3, 42, 12, 43, cw[3])
    c.hline(4, 11, 43, st[2])

    # Asymmetric vertical stadiometer measuring rod rising at back-left (x=4..6, y=3..35)
    c.vline(3, 3, 35, st[1])
    c.vline(4, 3, 35, wh[6])
    c.vline(5, 3, 35, cw[4])
    c.vline(6, 3, 35, st[2])
    c.hline(3, 6, 2, st[1])
    c.hline(4, 5, 3, wh[6])

    # Centimeter ruler graduation ticks along column
    for ty in range(5, 34, 2):
        c.set(5, ty, rd[3] if ty % 6 == 5 else st[2])

    # Sliding horizontal head-measuring paddle projecting over standing platform (x=3..13, y=7..10)
    # Blue sliding collar around rod (x=3..7, y=6..11)
    c.frame(2, 6, 7, 11, bl[1])
    c.rect(3, 7, 6, 10, bl[4])
    c.set(4, 7, bl[5])
    c.set(5, 9, rd[4])  # red height-reading indicator arrow
    # Projecting horizontal head bar extending right (x=7..13, y=7..9)
    c.hline(7, 13, 7, st[1])
    c.hline(7, 13, 8, wh[6])   # top lit plane of head paddle
    c.hline(7, 12, 9, cw[3])   # front bevel
    c.hline(7, 12, 10, st[2])  # underside shadow
    c.set(13, 8, cw[4])
    c.set(13, 9, st[1])

    # Digital weight readout console on side bracket (x=5..13, y=19..24)
    c.frame(5, 19, 13, 24, st[1])
    c.hline(6, 12, 19, wh[6])  # top bevel of display head
    c.rect(6, 20, 12, 23, kr[1])
    # Glowing teal digital weight digits + red zero button
    c.set(7, 21, tl[5])
    c.set(7, 22, tl[4])
    c.set(9, 21, tl[5])
    c.set(9, 22, tl[5])
    c.set(11, 21, tl[5])
    c.set(11, 22, rd[4])

    return c.img


def make_eye_chart_medcab() -> Image.Image:
    """3. mo2k-c09-eye-chart-medcab (32x48, Class A)
    White medical-supply wall cabinet with red-cross emblem beside
    a wall-mounted glowing vision-test eye chart.
    """
    c = Canvas(32, 48)
    cw = P["coolwhite"]
    wh = P["white"]
    st = P["steel"]
    gl = P["glass"]
    rd = P["red"]
    or_ = P["orange"]
    bl = P["blue"]
    gr = P["green"]
    cr = P["cream"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadows under both units (1px clean separation at x=18)
    c.rect(2, 44, 18, 46, pv[0])
    c.rect(20, 44, 30, 46, pv[0])

    # === LEFT: Tall White Medical Supply Cabinet (x=1..17, y=5..44, Class A) ===
    c.frame(1, 5, 17, 44, st[1])
    # 6px deep Class A 3/4 top plane (y=6..11)
    c.rect(2, 6, 16, 10, cw[5])
    c.hline(2, 16, 6, wh[6])
    c.vline(2, 6, 10, wh[6])
    c.vline(16, 6, 10, cw[3])
    # First-aid kit box & amber antiseptic bottle on top plane
    c.rect(3, 5, 8, 9, wh[6])
    c.frame(3, 5, 8, 9, cw[2])
    c.hline(5, 6, 7, rd[3])
    c.rect(12, 4, 14, 9, or_[3])
    c.set(13, 4, wh[6])
    c.set(12, 6, or_[5])
    # 1px front top lip + 2px eave shadow
    c.hline(2, 16, 11, wh[6])
    c.hline(2, 16, 12, cw[2])
    c.hline(2, 16, 13, cw[3])

    # Upper glass-door medicine compartment (y=14..29)
    c.rect(2, 14, 16, 29, cw[4])
    for gx0, gx1 in ((3, 8), (10, 15)):
        c.rect(gx0, 15, gx1, 28, gl[1])
        c.hline(gx0, gx1, 21, cw[3])  # interior shelf
        c.set(gx0 + 1, 16, gl[5])
        c.set(gx0 + 2, 17, gl[6])
    # Medicine bottles & gauze boxes inside glass cabinet
    c.rect(4, 17, 5, 20, or_[4])   # amber iodine
    c.set(4, 18, wh[6])
    c.rect(6, 18, 7, 20, wh[6])    # cotton roll
    c.rect(11, 17, 12, 20, bl[4])  # blue alcohol
    c.rect(13, 18, 14, 20, gr[4])  # green antiseptic
    c.rect(4, 24, 7, 27, wh[6])
    c.hline(4, 7, 25, rd[3])       # red-striped bandage box
    c.rect(11, 23, 12, 27, or_[3])
    c.rect(13, 24, 14, 27, wh[5])
    # Center glass-door mullion
    c.vline(9, 15, 28, cw[5])

    # Lower cabinet doors with prominent 5x5 Red Cross emblem (y=30..43)
    c.hline(2, 16, 30, cw[1])
    c.rect(2, 31, 16, 42, cw[4])
    c.vline(2, 31, 42, wh[6])
    c.vline(10, 31, 42, cw[2])
    c.vline(11, 31, 42, cw[5])
    # Bold 5x5 Red Cross emblem on crisp white left door panel (x=3..9, y=33..39)
    c.rect(3, 33, 9, 39, wh[6])
    c.rect(5, 34, 7, 38, rd[3])
    c.rect(4, 35, 8, 37, rd[3])
    c.set(5, 35, rd[4])
    # Right compartment drawer lines & chrome pull
    c.vline(12, 35, 37, st[6])
    c.hline(13, 15, 34, cw[2])
    c.hline(13, 15, 39, cw[2])
    c.hline(2, 16, 43, st[2])

    # === RIGHT: Illuminated Vision-Test Eye Chart Lightbox & Stand (x=19..30, y=6..44) ===
    c.frame(19, 6, 30, 32, st[1])
    # 5px Class A 3/4 brushed-steel top cap on lightbox housing (y=7..11)
    c.rect(20, 7, 29, 10, st[5])
    c.hline(20, 29, 7, st[6])
    c.hline(20, 29, 11, wh[6])
    c.hline(20, 29, 12, st[2])

    # Glowing backlit warm-white vision chart face (x=20..29, y=13..31)
    c.rect(20, 13, 29, 31, wh[6])
    c.vline(20, 13, 31, cr[6])
    c.vline(29, 13, 31, cw[4])
    # Row 1: Large Landolt C ring (x=23..26, y=14..17)
    c.frame(23, 14, 26, 17, kr[1])
    c.set(26, 15, wh[6])
    c.set(26, 16, wh[6])
    # Row 2: Two medium optotype rings (y=19..20)
    c.rect(21, 19, 23, 20, kr[1])
    c.set(22, 19, wh[6])
    c.rect(26, 19, 28, 20, kr[1])
    c.set(27, 20, wh[6])
    # Row 3: Three crisp optotypes (y=22..23)
    for ox in (21, 24, 27):
        c.set(ox, 22, kr[1])
        c.set(ox + 1, 22, kr[2])
        c.set(ox, 23, kr[2])
    # Row 4: Four smaller optotypes (y=25)
    for ox in (21, 23, 26, 28):
        c.set(ox, 25, kr[1])
    # Row 5: Fine acuity line (y=27)
    for ox in range(21, 29, 2):
        c.set(ox, 27, st[3])
    # Bottom Red / Green duochrome test bar (y=29..30)
    c.rect(21, 29, 24, 30, rd[3])
    c.rect(25, 29, 28, 30, gr[3])
    c.set(22, 29, kr[1])
    c.set(26, 29, kr[1])

    # Compact white eye-occluder drawer pedestal below chart (x=19..30, y=34..44)
    c.frame(19, 34, 30, 44, st[1])
    c.rect(20, 35, 29, 38, cw[5])  # 5px top shelf
    # Black eye-occluder spoon resting on shelf
    c.rect(21, 36, 23, 37, kr[1])
    c.hline(24, 28, 36, kr[2])
    c.hline(20, 29, 39, wh[6])
    c.rect(20, 40, 29, 43, cw[3])
    c.hline(23, 26, 41, st[5])

    return c.img


def make_cafeteria_serve() -> Image.Image:
    """4. mo2k-c09-cafeteria-serve (64x32, Class A)
    Brushed stainless school-cafeteria serving line with sneeze guard,
    steam pans of curry/kimchi/soup, and metal trays.
    """
    c = Canvas(64, 32)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    gl = P["glass"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    cr = P["cream"]
    fl = P["foliage"]
    pv = P["pavement"]

    # Ground contact shadow
    c.rect(2, 29, 62, 30, pv[0])
    c.hline(3, 61, 30, pv[1])

    # Main stainless bain-marie counter box (x=1..62, y=6..28, strictly vertical sides)
    c.frame(1, 6, 62, 28, st[0])

    # Deep 12px Class A 3/4 Stainless Top Deck (y=7..18)
    c.rect(2, 7, 61, 17, st[5])
    c.hline(2, 61, 7, st[6])
    c.vline(2, 7, 17, st[6])
    c.vline(61, 7, 17, st[3])

    # 4 Recessed Gastronorm Steam Pans on top deck:
    # Pan 1 (x=5..16, y=9..15): Fluffy Steamed White Rice
    c.frame(5, 9, 16, 15, st[2])
    c.hline(5, 16, 15, st[6])
    c.rect(6, 10, 15, 14, wh[6])
    for rx, ry in ((7, 11), (10, 12), (13, 11), (8, 13), (12, 13), (14, 12)):
        c.set(rx, ry, cw[4])
    c.hline(14, 16, 10, cr[4])  # wooden rice paddle

    # Pan 2 (x=19..31, y=9..15): Golden Korean School Curry
    c.frame(19, 9, 31, 15, st[2])
    c.hline(19, 31, 15, st[6])
    c.rect(20, 10, 30, 14, yl[3])
    c.rect(21, 11, 29, 13, or_[4])
    c.set(22, 11, rd[4])
    c.set(27, 12, rd[4])
    c.set(24, 12, cr[6])
    c.set(28, 11, cr[5])
    c.set(25, 11, gr[4])
    c.set(23, 13, gr[4])
    c.vline(29, 7, 10, st[6])   # curry ladle handle

    # Pan 3 (x=34..45, y=9..15): Vibrant Red Kimchi / Spicy Stir-Fry
    c.frame(34, 9, 45, 15, st[2])
    c.hline(34, 45, 15, st[6])
    c.rect(35, 10, 44, 14, rd[2])
    for kx, ky, kc in (
        (36, 11, rd[4]), (37, 11, or_[4]), (39, 12, rd[3]), (41, 11, rd[4]),
        (42, 13, or_[4]), (38, 13, rd[4]), (40, 11, cr[5]), (43, 12, rd[3]),
    ):
        c.set(kx, ky, kc)
    c.hline(43, 45, 10, st[6])  # serving tongs

    # Pan 4 (x=48..59, y=9..15): Hot Doenjang/Seaweed Soup Well with Ladle
    c.frame(48, 9, 59, 15, st[2])
    c.hline(48, 59, 15, st[6])
    c.rect(49, 10, 58, 14, or_[2])
    c.rect(50, 11, 57, 13, yl[2])
    c.set(51, 11, cr[6])
    c.set(55, 12, cr[6])
    c.set(53, 12, fl[2])
    c.set(56, 11, fl[3])
    c.vline(57, 7, 11, st[6])

    # Subtle warm steam wisps above hot pans
    for sx in (10, 24, 53):
        c.set(sx, 7, wh[6])
        c.set(sx + 1, 8, cw[5])

    # Overhead Glass Sneeze-Guard Canopy Shelf (x=3..60, y=2..5)
    c.frame(3, 2, 60, 5, st[3])
    c.hline(4, 59, 2, wh[6])
    c.rect(4, 3, 59, 4, gl[5])
    for gx in (15, 27, 41, 53):
        c.set(gx, 3, wh[6])
        c.set(gx + 1, 4, gl[6])
    for px_x in (4, 32, 59):
        c.vline(px_x, 3, 8, st[2])
        c.vline(px_x + 1 if px_x < 59 else px_x - 1, 3, 8, st[6])
    # Stack of clean silver lunch trays on left canopy shelf (x=5..13, y=1..5)
    c.frame(5, 1, 13, 5, st[1])
    c.rect(6, 2, 12, 3, st[6])
    c.hline(6, 12, 4, st[4])

    # Projecting Front 3-Rail Tubular Tray Slide (x=1..62, y=17..20)
    c.hline(1, 62, 17, wh[6])
    c.hline(1, 62, 18, st[2])
    c.hline(1, 62, 19, st[5])
    c.hline(1, 62, 20, st[1])
    # Student's stainless 5-compartment tray sliding on front rail (x=22..35, y=16..20)
    c.frame(22, 16, 35, 20, st[1])
    c.rect(23, 17, 34, 19, st[5])
    c.rect(24, 17, 26, 18, wh[6])   # rice
    c.rect(28, 17, 30, 18, yl[4])   # curry
    c.set(31, 17, rd[3])            # kimchi
    c.rect(32, 17, 33, 18, or_[3])  # soup

    # Front Vertical Brushed-Stainless Cabinet Fascia (x=2..61, y=21..27)
    for y in range(21, 28):
        c.hline(2, 61, y, st[4] if y < 24 else st[3])
    for sx in (8, 9, 10, 28, 29, 30, 48, 49, 50):
        c.vline(sx, 21, 26, st[5])
    c.vline(21, 21, 27, st[1])
    c.vline(22, 21, 26, st[5])
    c.vline(42, 21, 27, st[1])
    c.vline(43, 21, 26, st[5])
    # Warm bain-marie heater indicators & thermostat dial
    c.set(5, 23, gr[4])
    c.set(7, 23, rd[4])
    c.rect(11, 23, 12, 24, st[1])
    c.hline(2, 61, 27, st[1])

    return c.img


def make_cafeteria_bench() -> Image.Image:
    """5. mo2k-c09-cafeteria-bench (64x32, Class A)
    Long bright school-cafeteria dining table with attached blue stools
    and stainless 5-compartment lunch trays.
    """
    c = Canvas(64, 32)
    wh = P["white"]
    cw = P["coolwhite"]
    cr = P["cream"]
    st = P["steel"]
    bl = P["blue"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    pv = P["pavement"]

    # Ground contact shadow
    c.rect(5, 28, 59, 30, pv[0])
    for sx in (8, 27, 46):
        c.rect(sx, 29, sx + 9, 30, pv[1])

    # Back row of 3 attached round-rect blue stools peeking behind tabletop (y=2..6)
    for sx in (8, 27, 46):
        c.rect(sx + 1, 2, sx + 8, 6, bl[4])
        c.hline(sx + 1, sx + 8, 2, bl[1])
        c.vline(sx, 3, 6, bl[1])
        c.vline(sx + 9, 3, 6, bl[1])
        c.hline(sx + 2, sx + 7, 3, bl[5])

    # Broad Class A 3/4 Cafeteria Tabletop (x=3..60, y=6..19 = 12px top plane + 2px steel rim)
    c.frame(3, 6, 60, 19, st[1])
    c.rect(4, 7, 59, 16, cr[5])
    c.hline(4, 59, 7, wh[6])
    c.vline(4, 7, 16, wh[6])
    c.vline(59, 7, 16, cr[3])
    c.hline(5, 58, 12, cr[4])
    # Crisp 1px white front bevel + 2px brushed-steel bumper apron
    c.hline(4, 59, 17, wh[6])
    c.hline(4, 59, 18, st[4])
    c.hline(3, 60, 19, st[1])

    # 4 Stainless 5-Compartment Korean School Lunch Trays (식판) + cutlery + cups!
    tray_positions = [
        (6, 8, False),    # back-left diner
        (45, 8, False),   # back-right diner
        (16, 11, True),   # front-left diner
        (34, 11, True),   # front-right diner
    ]
    for tx, ty, front_row in tray_positions:
        c.rect(tx, ty, tx + 9, ty + 4, st[5])
        c.frame(tx, ty, tx + 9, ty + 4, st[2])
        if front_row:
            c.set(tx + 1, ty + 1, rd[3])   # kimchi
            c.set(tx + 2, ty + 1, rd[4])
            c.set(tx + 4, ty + 1, gr[4])   # spinach
            c.set(tx + 5, ty + 1, gr[3])
            c.set(tx + 7, ty + 1, yl[4])   # egg roll
            c.set(tx + 8, ty + 1, or_[4])
            c.rect(tx + 1, ty + 3, tx + 4, ty + 3, wh[6])   # white rice
            c.rect(tx + 6, ty + 3, tx + 8, ty + 3, or_[3])  # soup
        else:
            c.rect(tx + 1, ty + 1, tx + 4, ty + 1, wh[6])
            c.rect(tx + 6, ty + 1, tx + 8, ty + 1, or_[4])
            c.set(tx + 1, ty + 3, rd[3])
            c.set(tx + 4, ty + 3, gr[4])
            c.set(tx + 7, ty + 3, yl[4])
        # Silver spoon/chopsticks + stainless cup beside each tray
        cx = tx + 11 if tx < 45 else tx - 3
        c.vline(tx + 10 if tx < 45 else tx - 1, ty + 1, ty + 3, st[4])
        c.rect(cx, ty + 1, cx + 1, ty + 3, st[6])
        c.set(cx + 1, ty + 3, st[2])

    # Center blue napkin & condiment caddy (x=29..33, y=8..11)
    c.frame(29, 8, 33, 11, bl[1])
    c.rect(30, 9, 32, 10, bl[4])
    c.rect(30, 7, 32, 9, wh[6])

    # Under-table horizontal steel frame beam & support legs (y=20..28)
    c.rect(6, 20, 57, 21, st[1])
    for lx in (6, 31, 56):
        c.rect(lx, 20, lx + 1, 28, st[2])
        c.vline(lx, 20, 28, st[0])

    # Front row of 3 attached molded blue stools (x=8..17, 27..36, 46..55, y=20..29)
    for sx in (8, 27, 46):
        c.rect(sx + 4, 25, sx + 5, 29, st[3])
        c.vline(sx + 4, 25, 29, st[0])
        c.hline(sx + 3, sx + 6, 29, st[1])
        # Rounded 5px 3/4 blue molded seat top + 1px front rim
        c.rect(sx + 1, 20, sx + 8, 24, bl[4])
        c.hline(sx + 1, sx + 8, 19, bl[1])
        c.hline(sx + 1, sx + 8, 20, bl[5])
        c.vline(sx, 20, 24, bl[1])
        c.vline(sx + 9, 20, 24, bl[1])
        c.rect(sx + 3, 22, sx + 6, 23, bl[3])  # contoured seat center
        c.hline(sx + 1, sx + 8, 25, bl[2])

    return c.img


def make_tray_return_sch() -> Image.Image:
    """6. mo2k-c09-tray-return-sch (48x32, Class A)
    Stainless school-cafeteria tray-return station with stacked silver lunch trays,
    utensil soak tub, and food-waste chute.
    """
    c = Canvas(48, 32)
    st = P["steel"]
    wh = P["white"]
    bl = P["blue"]
    gl = P["glass"]
    or_ = P["orange"]
    gr = P["green"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.rect(2, 29, 46, 30, pv[0])
    c.hline(3, 45, 30, pv[1])

    # Main stainless station body (x=2..45, y=3..28, strictly vertical sides)
    c.frame(2, 3, 45, 28, st[0])

    # Low stainless backsplash ledge at back (x=3..44, y=4..6)
    c.rect(3, 4, 44, 5, st[5])
    c.hline(3, 44, 4, st[6])
    c.hline(3, 44, 6, st[2])
    # Color-coded sorting guide badges (orange waste, blue utensils, green trays)
    c.rect(8, 4, 12, 5, or_[4])
    c.rect(21, 4, 25, 5, bl[4])
    c.rect(35, 4, 39, 5, gr[4])

    # Deep 11px Class A 3/4 Stainless Worktop Deck (x=3..44, y=7..17)
    c.rect(3, 7, 44, 17, st[4])
    c.hline(3, 44, 7, st[5])
    c.vline(3, 7, 17, st[6])
    c.vline(44, 7, 17, st[3])

    # Zone 1 (Left x=5..15, y=8..16): Round/Oval Food-Waste Chute Funnel (잔반 투입구)
    c.rect(6, 8, 14, 16, st[2])
    c.rect(5, 9, 15, 15, st[2])
    c.rect(6, 9, 14, 15, or_[3])     # round orange rubber scraper collar
    c.hline(7, 13, 9, or_[4])
    c.rect(8, 11, 12, 13, kr[0])     # deep chute hole
    c.hline(7, 13, 12, kr[0])
    c.set(8, 11, kr[2])

    # Zone 2 (Center x=18..28, y=8..16): Blue Plastic Utensil Soak Tub (수저 담금통)
    c.frame(18, 8, 28, 16, bl[1])
    c.hline(19, 27, 8, bl[5])
    c.vline(19, 8, 15, bl[4])
    c.rect(20, 9, 27, 14, gl[4])     # soapy blue-teal water
    c.hline(20, 27, 9, gl[6])
    c.hline(19, 27, 15, bl[4])
    # Silver spoons & chopsticks soaking inside
    for ux, uy in ((21, 10), (22, 11), (24, 10), (25, 12), (26, 10)):
        c.set(ux, uy, wh[6])
        c.set(ux, uy + 1, st[6])

    # Zone 3 (Right x=30..43, y=5..16): Tall Stack of Silver 5-Compartment Trays (식판 스택)
    # Corner stainless tray-stacking guide posts
    c.vline(30, 6, 16, st[2])
    c.vline(43, 6, 16, st[2])
    c.frame(31, 5, 42, 16, st[1])
    # Top tray 5px 3/4 face (y=6..10) showing 5 stamped compartments
    c.rect(32, 6, 41, 10, st[6])
    c.rect(33, 7, 34, 8, st[4])
    c.rect(36, 7, 37, 8, st[4])
    c.rect(39, 7, 40, 8, st[4])
    c.rect(33, 9, 36, 9, st[3])
    c.rect(38, 9, 40, 9, st[3])
    # Layered stacked-tray rims along front face (y=11..15)
    for sy in range(11, 16):
        c.hline(32, 41, sy, wh[6] if sy % 2 == 1 else st[2])

    # 1px bright front counter edge + 1px overhang shadow
    c.hline(3, 44, 18, wh[6])
    c.hline(3, 44, 19, st[1])

    # Front Vertical Stainless Cabinet Doors (y=20..27)
    c.rect(3, 20, 44, 27, st[3])
    for sx in (6, 7, 23, 24, 37, 38):
        c.vline(sx, 20, 26, st[4])
    c.vline(17, 20, 27, st[1])
    c.vline(18, 20, 27, st[5])
    c.rect(8, 22, 11, 24, gr[3])     # eco food-waste label
    c.set(9, 23, gr[5])
    c.vline(15, 22, 24, st[6])
    c.vline(31, 20, 27, st[1])
    c.vline(29, 22, 24, st[6])
    c.vline(33, 22, 24, st[6])
    for vy in (23, 25):
        c.hline(36, 41, vy, st[1])
    c.hline(3, 44, 27, st[1])

    return c.img


def make_canteen_snack_cnt() -> Image.Image:
    """7. mo2k-c09-canteen-snack-cnt (48x32, Class A)
    Nostalgic school tuck-shop counter piled with packaged melon/cream breads,
    triangle milk packs, and snacks.
    """
    c = Canvas(48, 32)
    cd = P["cedar"]
    wd = P["wood"]
    dw = P["darkwood"]
    cr = P["cream"]
    wh = P["white"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    pk = P["pink"]
    bl = P["blue"]
    gr = P["green"]
    gl = P["glass"]
    st = P["steel"]
    pv = P["pavement"]

    # Ground contact shadow
    c.rect(2, 29, 46, 30, pv[0])
    c.hline(3, 45, 30, pv[1])

    # Main Tuck-Shop Counter Box (x=2..45, y=6..28, strictly vertical sides)
    c.frame(2, 6, 45, 28, dw[1])

    # Deep 11px Class A 3/4 Countertop (x=3..44, y=7..17)
    c.rect(3, 7, 44, 16, cr[5])
    c.hline(3, 44, 7, cr[6])
    c.vline(3, 7, 16, cr[6])
    c.vline(44, 7, 16, cr[3])

    # Left Bakery Tray piled with Rounded Packaged Melon/Cream/Strawberry Breads (x=4..18, y=5..15)
    c.frame(4, 5, 18, 15, or_[1])
    c.rect(5, 6, 17, 14, or_[2])
    # Plump golden lattice Melon Bread (top-left)
    c.rect(6, 6, 10, 9, yl[4])
    c.set(6, 6, or_[2])
    c.set(10, 6, or_[2])
    c.set(7, 7, yl[5])
    c.set(9, 8, wh[6])  # cellophane glint
    # Glossy brown Red-Bean Cream Bun (top-right)
    c.rect(12, 6, 16, 9, cd[4])
    c.set(12, 6, or_[2])
    c.set(16, 6, or_[2])
    c.set(13, 7, cd[5])
    c.set(15, 8, wh[6])
    # Pink Strawberry Roll Bread (bottom-left)
    c.rect(6, 10, 10, 13, pk[4])
    c.set(7, 11, pk[5])
    c.set(9, 11, wh[6])
    # Choco Soboro Bun (bottom-right)
    c.rect(12, 10, 16, 13, wd[4])
    c.set(13, 11, or_[4])
    c.set(15, 12, wh[6])
    c.hline(5, 17, 14, or_[4])

    # Center Chilled Tray with Triangle Coffee Milks & Banana/Strawberry Milks (x=20..32, y=6..15)
    c.frame(20, 6, 32, 15, bl[1])
    c.rect(21, 7, 31, 14, bl[5])
    # 2 Iconic Triangle Coffee Milk pouches (삼각커피우유)
    for tx in (22, 26):
        c.set(tx + 1, 7, wh[6])
        c.hline(tx, tx + 2, 8, cr[5])
        c.hline(tx, tx + 2, 9, cd[4])
    # 2 Chubby Banana Milk jars (뚱바: yellow body + green cap)
    for bx in (22, 25):
        c.set(bx + 1, 11, gr[4])
        c.rect(bx, 12, bx + 2, 13, yl[4])
        c.set(bx + 1, 12, yl[5])
    # Pink Strawberry Milk carton
    c.rect(29, 9, 30, 13, pk[4])
    c.set(29, 9, wh[6])
    c.hline(21, 31, 14, bl[3])

    # Right Upright Chip/Snack Wire Rack & Blue Coin Tray (x=34..43, y=4..15)
    c.frame(34, 4, 43, 12, st[2])
    c.rect(35, 5, 37, 11, rd[3])   # red spicy chip bag
    c.set(36, 6, yl[5])
    c.set(35, 8, or_[4])
    c.rect(38, 5, 40, 11, gr[3])   # green onion-ring bag
    c.set(39, 6, wh[6])
    c.set(39, 8, yl[4])
    c.rect(41, 5, 42, 11, yl[4])   # honey butter snack bag
    c.set(41, 6, rd[3])
    # Blue plastic coin change tray in front (x=35..42, y=13..15)
    c.frame(35, 13, 42, 15, bl[2])
    c.hline(36, 41, 14, bl[4])
    c.set(37, 14, yl[5])
    c.set(39, 14, wh[6])

    # 1px warm oak front counter lip + 1px overhang shadow
    c.hline(3, 44, 17, cd[6])
    c.hline(3, 44, 18, dw[1])

    # Front Vertical Wood-and-Glass Tuck-Shop Display Facade (y=19..27)
    c.rect(3, 19, 44, 27, cd[3])
    c.vline(3, 19, 27, cd[4])
    c.frame(5, 20, 31, 26, dw[2])
    c.rect(6, 21, 30, 25, gl[1])
    c.hline(6, 30, 23, cd[3])
    # Boxed Choco-Pies, biscuits, and Yakult row behind glass
    c.rect(7, 21, 11, 22, rd[3])
    c.set(9, 21, wh[6])
    c.rect(13, 21, 17, 22, yl[4])
    c.rect(19, 21, 23, 22, bl[4])
    c.rect(25, 21, 29, 22, pk[4])
    for bx in range(7, 29, 4):
        c.rect(bx, 24, bx + 2, 25, cr[5] if bx % 8 == 7 else or_[4])
    c.set(8, 21, gl[6])
    c.set(9, 22, gl[5])

    # Cheerful yellow-and-red tuck-shop price sign on right wood panel (x=34..42, y=20..26)
    c.rect(34, 20, 42, 26, yl[5])
    c.frame(34, 20, 42, 26, cd[2])
    c.hline(35, 41, 21, rd[3])
    c.hline(36, 40, 23, dw[2])
    c.hline(36, 39, 24, rd[4])

    return c.img


def make_milk_crate_stack() -> Image.Image:
    """8. mo2k-c09-milk-crate-stack (32x32, Class A)
    Stacked blue plastic school-milk crates packed with tiny white-and-sky-blue
    200ml milk cartons.
    """
    c = Canvas(32, 32)
    bl = P["blue"]
    wh = P["white"]
    cw = P["coolwhite"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.rect(2, 29, 30, 30, pv[0])
    c.hline(3, 29, 30, pv[1])

    def draw_milk_200ml(x0: int, y0: int) -> None:
        """Crisp 3x3 tiny white-and-sky-blue 200ml gable-top school milk carton."""
        c.rect(x0, y0, x0 + 2, y0 + 2, wh[6])
        c.set(x0 + 1, y0, cw[4])         # gable spout ridge
        c.set(x0 + 2, y0, bl[5])         # sky-blue gable slant
        c.hline(x0, x0 + 1, y0 + 2, bl[4])  # sky-blue milk stripe
        c.set(x0 + 2, y0 + 2, bl[3])

    # === LEFT: 2-Tier Stacked Blue Plastic Milk Crates (x=2..17, y=4..28, Class A) ===
    c.frame(2, 4, 17, 28, bl[0])

    # 10px deep 3/4 Top Open Plane of Upper Crate (x=2..17, y=4..13)
    # Sturdy 2px blue plastic outer rim framing dark crate interior
    c.rect(3, 5, 16, 13, bl[4])
    c.hline(3, 16, 4, bl[5])
    c.vline(3, 5, 13, bl[5])
    c.rect(4, 6, 15, 12, bl[1])  # dark interior cavity

    # Neat 3x2 separated grid of 200ml white-and-sky-blue milk cartons inside!
    for cx in (4, 8, 12):
        draw_milk_200ml(cx, 5)
        draw_milk_200ml(cx, 9)

    # 1px bright front rim of upper crate (y=13..14)
    c.hline(3, 16, 13, bl[5])
    c.hline(2, 17, 14, bl[1])

    # Upper crate front ribbed lattice wall (y=15..21)
    c.rect(3, 15, 16, 20, bl[3])
    c.vline(3, 15, 20, bl[4])
    c.rect(8, 16, 11, 17, kr[1])  # hand-grip cutout
    c.hline(8, 11, 15, bl[4])
    for rx in (5, 7, 12, 14):
        c.vline(rx, 18, 20, bl[1])
        c.vline(rx + 1, 18, 20, bl[4])
    # White classroom number tag ("2-3")
    c.rect(4, 16, 6, 17, wh[6])
    c.set(5, 16, bl[3])

    # Stacking seam between upper & lower crate (y=21..22)
    c.hline(2, 17, 21, bl[0])
    c.hline(3, 16, 22, bl[5])

    # Lower crate front ribbed lattice wall (y=23..28)
    c.rect(3, 23, 16, 27, bl[3])
    c.vline(3, 23, 27, bl[4])
    c.rect(8, 24, 11, 24, kr[1])
    for rx in (5, 7, 12, 14):
        c.vline(rx, 25, 27, bl[1])
        c.vline(rx + 1, 25, 27, bl[4])
    c.hline(2, 17, 28, bl[0])

    # === RIGHT: Single Half-Full Blue Milk Crate (x=18..30, y=13..28, Class A) ===
    c.frame(18, 13, 30, 28, bl[0])
    # 8px deep 3/4 Top Open Plane (y=13..20)
    c.rect(19, 14, 29, 19, bl[4])
    c.hline(19, 29, 13, bl[5])
    c.rect(20, 15, 28, 19, bl[1])
    # 3 remaining white-and-sky-blue 200ml milk cartons + visible crate bottom lattice
    draw_milk_200ml(20, 14)
    draw_milk_200ml(24, 14)
    draw_milk_200ml(20, 17)
    c.set(25, 18, bl[2])
    c.set(27, 18, bl[2])
    c.hline(19, 29, 20, bl[5])
    c.hline(18, 30, 21, bl[1])

    # Front lattice wall of right crate (y=22..27)
    c.rect(19, 22, 29, 27, bl[3])
    c.rect(22, 23, 26, 23, kr[1])
    for rx in (20, 22, 25, 27):
        c.vline(rx, 25, 27, bl[1])
        c.vline(rx + 1, 25, 27, bl[4])
    c.hline(18, 30, 28, bl[0])

    return c.img


def make_cafeteria_menu_b() -> Image.Image:
    """9. mo2k-c09-cafeteria-menu-b (48x32, Class A)
    University cafeteria glass display case exhibiting 3 realistic plastic meal
    samples (tonkatsu, ramen, bibimbap) with prices.
    """
    c = Canvas(48, 32)
    dw = P["darkwood"]
    wd = P["wood"]
    cd = P["cedar"]
    st = P["steel"]
    gl = P["glass"]
    wh = P["white"]
    cr = P["cream"]
    yl = P["yellow"]
    or_ = P["orange"]
    rd = P["red"]
    gr = P["green"]
    pk = P["pink"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.rect(2, 29, 46, 30, pv[0])
    c.hline(3, 45, 30, pv[1])

    # Main Showcase Cabinet Box (x=2..45, y=3..28, strictly vertical sides)
    c.frame(2, 3, 45, 28, dw[0])

    # 6px deep Class A 3/4 Dark-Walnut Canopy Roof (y=4..8 + shadow y=9)
    c.rect(3, 4, 44, 7, wd[4])
    c.hline(3, 44, 4, wd[5])
    c.vline(3, 4, 7, wd[5])
    c.vline(44, 4, 7, wd[2])
    # "TODAY'S MENU" header sign centered on canopy roof (x=16..31, y=2..6)
    c.frame(16, 2, 31, 6, dw[1])
    c.rect(17, 3, 30, 5, cr[6])
    c.hline(18, 22, 4, rd[3])
    c.hline(24, 29, 4, dw[3])
    c.hline(3, 44, 8, cd[5])
    c.hline(3, 44, 9, dw[1])

    # Illuminated Glass Display Chamber (x=3..44, y=10..22)
    c.frame(3, 10, 44, 22, st[4])
    c.rect(4, 11, 43, 14, gl[1])
    c.hline(5, 42, 11, yl[5])  # warm showcase ceiling LED strip
    c.rect(4, 15, 43, 21, cr[4])
    c.hline(4, 43, 15, cr[5])

    # --- Sample 1 (Left x=6..15): Oval-Plate Crispy Tonkatsu Set (왕돈까스) ---
    c.rect(7, 14, 13, 18, wh[6])
    c.vline(6, 15, 17, wh[6])
    c.vline(14, 15, 17, wh[5])
    c.rect(7, 15, 11, 17, or_[4])   # golden breaded pork cutlet
    c.hline(8, 10, 16, wd[2])       # brown katsu sauce
    c.rect(12, 15, 13, 16, gr[4])   # shredded green cabbage
    c.set(12, 17, wh[6])            # white rice scoop
    c.rect(8, 20, 13, 21, wh[6])    # price ticket
    c.hline(9, 12, 20, rd[3])

    # --- Sample 2 (Center x=19..28): Round-Bowl Spicy Ramen (얼큰라면) ---
    c.rect(19, 17, 28, 18, wd[3])   # wooden tray trivet
    c.rect(21, 13, 26, 17, kr[1])   # rounded ceramic bowl
    c.vline(20, 14, 16, kr[1])
    c.vline(27, 14, 16, kr[1])
    c.hline(21, 26, 13, rd[3])      # red bowl rim
    c.rect(21, 14, 26, 16, or_[3])  # spicy broth
    c.hline(22, 25, 15, yl[4])      # golden curly noodles
    c.set(22, 14, wh[6])            # egg half
    c.set(23, 14, yl[5])
    c.set(25, 14, pk[4])            # narutomaki swirl
    c.set(24, 14, gr[4])            # scallion
    c.rect(21, 20, 26, 21, wh[6])   # price ticket
    c.hline(22, 25, 20, rd[3])

    # --- Sample 3 (Right x=32..41): Round Stone-Bowl Bibimbap (돌솥비빔밥) ---
    c.rect(33, 13, 39, 18, kr[2])
    c.vline(32, 14, 17, kr[1])
    c.vline(40, 14, 17, kr[1])
    c.hline(33, 39, 18, kr[0])
    # Colorful radial bibimbap toppings + sunny-side egg yolk center
    c.rect(33, 14, 34, 15, gr[4])   # spinach
    c.rect(38, 14, 39, 15, or_[4])  # julienned carrot
    c.rect(33, 16, 34, 17, cr[6])   # bean sprouts
    c.rect(38, 16, 39, 17, wd[3])   # seasoned beef
    c.rect(35, 14, 37, 16, wh[6])   # fried egg white
    c.set(36, 15, yl[5])            # golden egg yolk
    c.set(36, 17, rd[3])            # red gochujang
    c.rect(34, 20, 39, 21, wh[6])   # price ticket
    c.hline(35, 38, 20, rd[3])

    # Glass pane dividers & diagonal specular highlights
    c.vline(17, 11, 21, gl[4])
    c.vline(30, 11, 21, gl[4])
    for gx in (5, 19, 32):
        c.set(gx, 12, gl[6])
        c.set(gx + 1, 13, gl[5])

    # Lower Walnut/Steel Cabinet Plinth Base (y=23..27)
    c.hline(3, 44, 23, st[5])
    c.rect(3, 24, 44, 27, wd[3])
    c.frame(4, 25, 22, 26, dw[2])
    c.frame(25, 25, 43, 26, dw[2])

    return c.img


def make_uv_cup_steril() -> Image.Image:
    """10. mo2k-c09-uv-cup-steril (32x48, Class A)
    Stainless cafeteria UV sanitizing cabinet glowing violet-blue through
    glass doors filled with neat metal drinking cups.
    """
    c = Canvas(32, 48)
    st = P["steel"]
    cw = P["coolwhite"]
    wh = P["white"]
    nv = P["navy"]
    bl = P["blue"]
    tl = P["teal"]
    gr = P["green"]
    rd = P["red"]
    kr = P["kuro"]
    pv = P["pavement"]

    # Ground contact shadow
    c.rect(3, 45, 29, 46, pv[0])
    c.hline(4, 28, 46, pv[1])

    # Tall Stainless Steel Cabinet Body (x=3..28, y=3..44, Class A, strictly vertical sides)
    c.frame(3, 3, 28, 44, st[0])

    # 7px deep Class A 3/4 Brushed-Stainless Top Roof (y=4..10)
    c.rect(4, 4, 27, 9, st[5])
    c.hline(4, 27, 4, st[6])
    c.vline(4, 4, 9, cw[5])
    c.vline(27, 4, 9, st[3])
    # Spare blue cup basket & exhaust louvers on top plane
    c.rect(6, 5, 14, 8, bl[4])
    c.frame(6, 5, 14, 8, bl[2])
    c.rect(7, 6, 8, 7, cw[5])
    c.rect(11, 6, 12, 7, cw[5])
    c.hline(18, 24, 6, st[3])
    c.hline(18, 24, 8, st[3])
    # 1px bright front roof lip + 1px dark eave shadow
    c.hline(4, 27, 10, wh[6])
    c.hline(4, 27, 11, st[1])

    # Upper Stainless Control Header Panel (x=4..27, y=12..15)
    c.rect(4, 12, 27, 15, st[4])
    c.vline(4, 12, 15, st[5])
    c.rect(6, 13, 10, 14, nv[3])    # blue UV-sterilizer badge
    c.set(7, 13, bl[5])
    c.rect(13, 13, 18, 14, kr[0])   # digital timer LED screen
    c.set(14, 13, tl[5])
    c.set(16, 13, tl[5])
    c.set(17, 14, tl[4])
    c.set(21, 13, gr[4])            # power LED
    c.set(23, 13, rd[4])            # sterilize active LED
    c.set(25, 13, bl[5])            # UV lamp indicator
    c.hline(4, 27, 15, st[2])

    # Twin Stainless-Framed Glass Doors (y=16..39)
    c.rect(4, 16, 27, 39, st[4])
    c.vline(4, 16, 39, st[5])
    c.vline(27, 16, 39, st[3])
    c.vline(15, 16, 39, st[2])
    c.vline(16, 16, 39, st[5])

    # Glowing Violet-Blue UV Sanitizing Chambers (Left x=6..13, Right x=18..25, y=17..37)
    for wx0, wx1 in ((6, 13), (18, 25)):
        c.frame(wx0 - 1, 17, wx1 + 1, 38, st[2])
        # Deep violet-navy UV chamber backdrop with richer glow gradient near lamps
        c.rect(wx0, 17, wx1, 37, nv[1])
        c.rect(wx0, 18, wx1, 21, nv[2])
        c.rect(wx0, 28, wx1, 30, nv[2])
        # Glowing violet-white UV germicidal lamp tubes at top & middle!
        c.hline(wx0 + 1, wx1 - 1, 17, wh[6])
        c.hline(wx0, wx1, 18, nv[5])
        c.hline(wx0 + 1, wx1 - 1, 27, bl[5])
        c.hline(wx0, wx1, 28, nv[4])

        # 4 Wire Rack Shelves filled with Distinct Separated Metal Drinking Cups!
        # Two crisp 2x3 cups + one 2x3 cup with 1px dark gap (wx0, wx0+3, wx0+6)
        for shelf_y in (22, 26, 32, 36):
            c.hline(wx0, wx1, shelf_y, nv[4])
            for cup_x in (wx0, wx0 + 3, wx0 + 6):
                c.set(cup_x, shelf_y - 3, wh[6])        # cup top base UV highlight
                c.set(cup_x + 1, shelf_y - 3, bl[5])
                c.set(cup_x, shelf_y - 2, cw[5])        # cup left wall
                c.set(cup_x + 1, shelf_y - 2, nv[4])    # cup right violet shade
                c.set(cup_x, shelf_y - 1, bl[5])        # cup bottom rim lip
                c.set(cup_x + 1, shelf_y - 1, nv[3])

        # Diagonal glass reflection glint
        c.set(wx0 + 1, 19, wh[6])
        c.set(wx0 + 2, 20, bl[5])

    # Twin vertical chrome door handles (y=25..29)
    c.vline(14, 25, 29, wh[6])
    c.vline(17, 25, 29, wh[6])

    # Lower Brushed-Stainless Base Skirt & Adjustable Feet (y=40..45)
    c.hline(4, 27, 40, st[1])
    c.rect(4, 41, 27, 43, st[3])
    c.hline(6, 12, 42, st[1])
    c.hline(19, 25, 42, st[1])
    c.rect(5, 44, 7, 45, st[2])
    c.rect(24, 44, 26, 45, st[2])

    return c.img


SPECS = [
    ("mo2k-c09-infirmary-bed", 2, 3, "A", make_infirmary_bed),
    ("mo2k-c09-height-weight-sc", 1, 3, "C", make_height_weight_scale),
    ("mo2k-c09-eye-chart-medcab", 2, 3, "A", make_eye_chart_medcab),
    ("mo2k-c09-cafeteria-serve", 4, 2, "A", make_cafeteria_serve),
    ("mo2k-c09-cafeteria-bench", 4, 2, "A", make_cafeteria_bench),
    ("mo2k-c09-tray-return-sch", 3, 2, "A", make_tray_return_sch),
    ("mo2k-c09-canteen-snack-cnt", 3, 2, "A", make_canteen_snack_cnt),
    ("mo2k-c09-milk-crate-stack", 2, 2, "A", make_milk_crate_stack),
    ("mo2k-c09-cafeteria-menu-b", 3, 2, "A", make_cafeteria_menu_b),
    ("mo2k-c09-uv-cup-steril", 2, 3, "A", make_uv_cup_steril),
]


def build_preview_4x(rendered: list[tuple[str, int, int, str, Image.Image]]) -> None:
    scale = 4
    cols = 4
    cell_w = 300
    cell_h = 260
    rows = (len(rendered) + cols - 1) // cols
    pad = 20
    header_h = 46

    sheet_w = pad * 2 + cols * cell_w
    sheet_h = header_h + pad + rows * cell_h
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (28, 28, 38, 255))
    draw = ImageDraw.Draw(sheet)
    font = ImageFont.load_default()

    draw.text(
        (pad, 14),
        "Modern Objects 2000 - c09_b07 (Infirmary / Cafeteria / Tuck Shop 10) [4x QA Preview | fable-city.json]",
        fill=(242, 238, 234, 255),
        font=font,
    )

    for idx, (sid, tw, th, fcls, img) in enumerate(rendered):
        col = idx % cols
        row = idx // cols
        cx0 = pad + col * cell_w
        cy0 = header_h + row * cell_h

        draw.rectangle(
            [cx0 + 4, cy0 + 4, cx0 + cell_w - 6, cy0 + cell_h - 6],
            fill=(42, 40, 56, 255),
            outline=(84, 76, 104, 255),
        )

        up_w, up_h = img.width * scale, img.height * scale
        ix = cx0 + (cell_w - up_w) // 2
        iy = cy0 + 26 + (192 - up_h) // 2

        tile_px = 16 * scale
        for ty in range(th):
            for tx in range(tw):
                bg = (58, 56, 72, 255) if (tx + ty) % 2 == 0 else (50, 48, 64, 255)
                draw.rectangle(
                    [ix + tx * tile_px, iy + ty * tile_px, ix + (tx + 1) * tile_px - 1, iy + (ty + 1) * tile_px - 1],
                    fill=bg,
                )
        draw.rectangle([ix - 1, iy - 1, ix + up_w, iy + up_h], outline=(112, 106, 128, 255))

        up_img = img.resize((up_w, up_h), Image.Resampling.NEAREST)
        sheet.alpha_composite(up_img, (ix, iy))

        label1 = f"{idx + 1}. {sid}"
        label2 = f"{tw}x{th} ({img.width}x{img.height}px)  Class {fcls}"
        draw.text((cx0 + 14, cy0 + cell_h - 38), label1, fill=(252, 250, 244, 255), font=font)
        draw.text((cx0 + 14, cy0 + cell_h - 22), label2, fill=(160, 192, 224, 255), font=font)

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    rendered: list[tuple[str, int, int, str, Image.Image]] = []
    for sid, tw, th, fcls, fn in SPECS:
        img = fn()
        assert img.size == (tw * 16, th * 16), f"{sid}: bad size {img.size}"
        out_path = PIECES_DIR / f"{sid}.png"
        img.save(out_path)
        rendered.append((sid, tw, th, fcls, img))
        print(f"Wrote {out_path.name} ({img.width}x{img.height}, Class {fcls})")

    build_preview_4x(rendered)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
