#!/usr/bin/env python3
"""1-Pass blank-slate pixel art generator for Modern Objects 2000 — Batch c13_b07.

Batch: 보행자 광장·조형물·야외 안내·쉼터 10종 (c13_b07)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, 0 pure black)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Callable

from PIL import Image, ImageDraw

HERE = Path(__file__).resolve().parent
REPO_ROOT = HERE.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
PIECES_DIR = HERE / "pieces"
PREVIEW_PATH = HERE / "preview_4x.png"

RGBA = tuple[int, int, int, int]
CLEAR: RGBA = (0, 0, 0, 0)


def _load_ramps() -> dict[str, list[RGBA]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))["ramps"]
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in raw.items():
        cols: list[RGBA] = []
        for hx in hex_list:
            s = hx.strip()
            r = int(s[1:3], 16)
            g = int(s[3:5], 16)
            b = int(s[5:7], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black in palette: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


RAMPS = _load_ramps()


def C(ramp: str, idx: int) -> RGBA:
    arr = RAMPS[ramp]
    if idx < 0:
        idx = 0
    elif idx >= len(arr):
        idx = len(arr) - 1
    return arr[idx]


class Canvas:
    """Exact pixel-grid helper with locked palette RGBA operations."""

    def __init__(self, tw: int, th: int) -> None:
        self.w = tw * 16
        self.h = th * 16
        self.im = Image.new("RGBA", (self.w, self.h), CLEAR)
        self.px = self.im.load()

    def p(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return CLEAR

    def hline(self, x0: int, x1: int, y: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.p(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.p(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, col)

    def box(self, x0: int, y0: int, x1: int, y1: int, outline: RGBA, fill: RGBA | None = None) -> None:
        if fill is not None:
            self.rect(x0 + 1, y0 + 1, x1 - 1, y1 - 1, fill)
        self.hline(x0, x1, y0, outline)
        self.hline(x0, x1, y1, outline)
        self.vline(x0, y0, y1, outline)
        self.vline(x1, y0, y1, outline)

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.p(x, y, col)

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.p(x, y, col)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def poly_fill(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        ys = [pt[1] for pt in pts]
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
            for k in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def outline_opaque(self, dark_col: RGBA, top_col: RGBA | None = None) -> None:
        """Add 4-neighbor exterior outline around current opaque pixels where empty."""
        snap = {(x, y) for y in range(self.h) for x in range(self.w) if self.px[x, y][3] == 255}
        for x, y in snap:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if 0 <= nx < self.w and 0 <= ny < self.h and (nx, ny) not in snap:
                    use = top_col if (top_col is not None and ny < y) else dark_col
                    self.p(nx, ny, use)


# ---------------------------------------------------------------------------
# 1. mo2k-c13-plaza-sculpture (2x3 = 32x48, Class C)
# Bold crimson-red twisted geometric steel contemporary urban public-art sculpture on white granite plinth
# ---------------------------------------------------------------------------
def gen_plaza_sculpture() -> Image.Image:
    cv = Canvas(2, 3)  # 32x48

    # Ground contact shadow (offset bottom-right from top-left sun)
    cv.rect(6, 44, 28, 45, C("pavement", 0))
    cv.hline(8, 27, 46, C("pavement", 0))
    cv.vline(29, 41, 44, C("pavement", 0))
    cv.vline(28, 40, 45, C("pavement", 0))

    # --- Architectural White/Light-Grey Granite Plinth (x=4..27, y=31..44) ---
    # 5px deep 3/4 rectangular granite top plane (y=32..36)
    cv.box(4, 31, 27, 44, C("concrete", 0), C("concrete", 4))
    cv.hline(5, 26, 31, C("concrete", 2))
    cv.rect(5, 32, 26, 36, C("coolwhite", 4))
    cv.hline(5, 24, 32, C("coolwhite", 5))
    cv.hline(5, 22, 33, C("coolwhite", 5))
    # Subtle granite grain speckles on top slab
    for gx, gy, gc in [
        (7, 34, C("concrete", 4)),
        (15, 33, C("concrete", 5)),
        (23, 35, C("concrete", 4)),
        (8, 35, C("white", 6)),
        (21, 33, C("white", 6)),
    ]:
        cv.p(gx, gy, gc)

    # 1px sunlit front bevel lip (y=37) + 1px subtle under-bevel (y=38)
    cv.hline(5, 26, 37, C("white", 6))
    cv.p(26, 37, C("coolwhite", 4))
    cv.hline(5, 26, 38, C("concrete", 5))

    # Front vertical carved granite face (y=39..43)
    cv.rect(5, 39, 17, 42, C("concrete", 5))
    cv.rect(18, 39, 26, 42, C("concrete", 4))
    cv.vline(5, 38, 42, C("coolwhite", 5))  # sunlit left edge
    cv.vline(26, 38, 43, C("concrete", 2))  # shaded right edge
    # Ashlar joint seams
    cv.vline(10, 39, 42, C("concrete", 3))
    cv.vline(21, 39, 42, C("concrete", 3))
    # Recessed dark-bronze title plaque on front face
    cv.rect(12, 39, 19, 41, C("cha", 1))
    cv.hline(13, 18, 40, C("straw", 4))
    cv.p(14, 40, C("yellow", 5))
    cv.p(17, 40, C("cha", 4))
    # Stepped granite plinth base molding (y=43)
    cv.hline(4, 27, 43, C("concrete", 2))
    cv.hline(5, 18, 43, C("concrete", 3))

    # Anchor base plates & contact shadow on top of granite slab
    cv.rect(8, 34, 23, 36, C("concrete", 3))
    cv.rect(9, 34, 14, 35, C("kuro", 2))
    cv.rect(17, 34, 22, 35, C("kuro", 2))
    cv.p(9, 35, C("steel", 5))
    cv.p(22, 35, C("steel", 4))

    # --- Bold Twisted Geometric Crimson-Red Steel Sculpture (Class C open Mobius diamond-ribbon, y=3..34) ---
    sc = Canvas(2, 3)

    # Back-layer descending inner ribbon plane (deep shaded crimson behind front fold)
    sc.poly_fill([(18, 5), (23, 7), (15, 21), (11, 19)], C("red", 1))
    sc.poly_fill([(11, 19), (15, 21), (22, 34), (17, 34)], C("red", 1))

    # Right cantilevered angular wing fold (sweeps down-right to x=26, y=15..20 then tucks left)
    sc.poly_fill([(18, 5), (23, 8), (26, 17), (22, 18)], C("red", 3))
    sc.poly_fill([(22, 16), (26, 17), (19, 27), (15, 25)], C("red", 2))
    sc.poly_fill([(20, 16), (24, 16), (18, 25), (15, 24)], C("red", 4))

    # Left-lower sculptural support leg + cantilevered left elbow (x=5..13, y=14..34)
    sc.poly_fill([(9, 34), (14, 34), (9, 21), (5, 22)], C("red", 3))
    # Sunlit upper-left diamond ribbon sweeping from left elbow (5,22) up-right to apex (19,4)
    sc.poly_fill([(5, 22), (9, 22), (16, 8), (12, 7)], C("red", 4))
    sc.poly_fill([(12, 7), (19, 4), (22, 7), (15, 10)], C("red", 5))
    # Bright top-left beveled steel thickness along main ascending crease
    sc.poly_fill([(5, 21), (7, 21), (13, 7), (11, 7)], C("red", 5))

    # Front central diagonal twist beam crossing left-to-right (creates upper & lower open apertures!)
    sc.poly_fill([(6, 20), (10, 18), (22, 26), (18, 28)], C("red", 4))
    sc.poly_fill([(17, 26), (22, 26), (22, 34), (18, 34)], C("red", 3))

    # Carve two crisp geometric diamond apertures (open negative space through the sculpture!)
    for px, py in [
        (14, 12), (15, 12), (13, 13), (14, 13), (15, 13), (16, 13),
        (12, 14), (13, 14), (14, 14), (15, 14), (16, 14), (17, 14),
        (12, 15), (13, 15), (14, 15), (15, 15), (16, 15), (18, 15), (19, 15),
        (11, 16), (12, 16), (13, 16), (14, 16), (18, 16), (19, 16), (20, 16),
        (11, 17), (12, 17), (13, 17), (19, 17), (20, 17),
        (13, 27), (14, 27), (15, 27),
        (13, 28), (14, 28), (15, 28), (16, 28),
        (13, 29), (14, 29), (15, 29), (16, 29), (17, 29),
        (14, 30), (15, 30), (16, 30), (17, 30),
        (14, 31), (15, 31), (16, 31), (17, 31),
        (14, 32), (15, 32), (16, 32), (17, 32),
        (14, 33), (15, 33), (16, 33), (17, 33),
    ]:
        sc.p(px, py, CLEAR)

    # Outline sculpture cleanly with deep crimson/aka ramp (zero #000000!)
    sc.outline_opaque(C("aka", 0), top_col=C("red", 1))

    # Add crisp 1px specular fold ridge highlights along geometric origami creases
    sc.line(6, 20, 12, 8, C("aka", 6))
    sc.line(13, 7, 18, 5, C("aka", 7))
    sc.line(8, 20, 19, 26, C("red", 5))
    sc.line(20, 8, 24, 16, C("red", 4))
    sc.line(8, 23, 11, 33, C("red", 4))

    # Composite sculpture onto plinth
    for y in range(35):
        for x in range(32):
            col = sc.get(x, y)
            if col[3] == 255:
                cv.p(x, y, col)

    # Re-affirm anchor shadow ring right at y=35
    cv.hline(9, 13, 35, C("aka", 0))
    cv.hline(18, 22, 35, C("aka", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 2. mo2k-c13-street-bench-mod (3x2 = 48x32, Class A)
# Contemporary urban plaza slatted cedar-and-charcoal steel sidewalk bench with sleek side armrest
# ---------------------------------------------------------------------------
def gen_street_bench_mod() -> Image.Image:
    cv = Canvas(3, 2)  # 48x32

    # Ground contact shadow (connecting rear & front steel legs, offset bottom-right)
    cv.rect(4, 26, 45, 28, C("pavement", 0))
    cv.hline(6, 46, 29, C("pavement", 0))
    cv.rect(10, 26, 21, 26, CLEAR)  # light gap under center-left span
    cv.rect(26, 26, 37, 26, CLEAR)

    # Rear tucked steel legs (darker depth offset)
    for lx in (7, 23, 39):
        cv.rect(lx, 23, lx + 1, 26, C("kuro", 1))
        cv.vline(lx, 23, 25, C("kuro", 2))

    # Rear steel backrest stanchions (x=4..5, 23..24, 42..43, y=4..15) connecting seamlessly to side frames
    for sx in (4, 23, 42):
        cv.rect(sx, 4, sx + 1, 15, C("kuro", 1))
        cv.vline(sx, 4, 14, C("kuro", 3))
        cv.p(sx, 4, C("steel", 4))

    # 3 Slatted warm cedar backrest rails (y=5..7, y=9..10, y=12..13) with air gaps between slats
    # Top backrest slat (3px tall: 1px top thickness + 1px sunlit face + 1px shaded lower edge)
    cv.box(4, 4, 43, 7, C("cedar", 0))
    cv.hline(5, 42, 5, C("cedar", 6))
    cv.hline(5, 42, 6, C("cedar", 4))
    cv.hline(5, 42, 7, C("cedar", 2))
    # Subtle wood grain & black bolt heads
    for gx in (12, 18, 30, 36):
        cv.p(gx, 6, C("cedar", 5))
    for bx in (6, 23, 41):
        cv.p(bx, 6, C("kuro", 2))

    # Middle backrest slat (y=9..10)
    cv.hline(4, 43, 9, C("cedar", 4))
    cv.hline(4, 43, 10, C("cedar", 2))
    cv.p(4, 9, C("cedar", 0))
    cv.p(43, 9, C("cedar", 0))
    cv.p(4, 10, C("cedar", 0))
    cv.p(43, 10, C("cedar", 0))
    for bx in (6, 23, 41):
        cv.p(bx, 9, C("kuro", 2))

    # Lower backrest slat (y=12..13)
    cv.hline(4, 43, 12, C("cedar", 3))
    cv.hline(4, 43, 13, C("cedar", 1))
    cv.p(4, 12, C("cedar", 0))
    cv.p(43, 12, C("cedar", 0))
    cv.p(4, 13, C("cedar", 0))
    cv.p(43, 13, C("cedar", 0))

    # --- Class A Deep 3/4 Slatted Cedar Seat Plane (y=15..20 = 6px top + y=21 front lip + y=22..23 eave/apron) ---
    cv.rect(5, 15, 42, 23, C("cedar", 0))
    # Plank 1 (rear, y=15..16)
    cv.hline(6, 41, 15, C("cedar", 3))
    cv.hline(6, 41, 16, C("cedar", 4))
    # Slat groove (y=17)
    cv.hline(6, 41, 17, C("cedar", 1))
    # Plank 2 (mid, y=18..19)
    cv.hline(6, 41, 18, C("cedar", 4))
    cv.hline(6, 41, 19, C("cedar", 5))
    # Plank 3 + 1px crisp sunlit front bullnose edge (y=20..21)
    cv.hline(6, 41, 20, C("cedar", 5))
    cv.hline(6, 41, 21, C("cedar", 6))
    # Natural wood grain variation across seat planks
    for gx, gy, gc in [
        (10, 16, C("cedar", 5)),
        (15, 18, C("cedar", 5)),
        (28, 16, C("cedar", 3)),
        (33, 19, C("cedar", 4)),
        (19, 20, C("cedar", 6)),
        (37, 20, C("cedar", 4)),
    ]:
        cv.p(gx, gy, gc)

    # 2px Front apron & eave shadow under bullnose seat (y=22..23)
    cv.hline(6, 41, 22, C("cedar", 2))
    cv.hline(5, 42, 23, C("kuro", 1))  # charcoal steel support stringer beam

    # Center sleek curved charcoal-steel anti-skate armrest loop (x=23..24, y=13..23)
    cv.rect(23, 13, 24, 15, C("steel", 5))
    cv.p(23, 13, C("coolwhite", 4))
    cv.rect(23, 16, 24, 21, C("kuro", 3))
    cv.vline(23, 15, 22, C("steel", 4))
    cv.vline(24, 15, 23, C("kuro", 1))
    # Center front leg
    cv.rect(23, 24, 24, 27, C("kuro", 2))
    cv.vline(23, 24, 27, C("steel", 3))

    # Left & Right Sleek Charcoal-Steel Side Armrests + Vertical Front Stanchions (strict vertical outer walls!)
    for side, x0 in (("L", 3), ("R", 41)):
        x1 = x0 + 3  # 4px wide architectural flat-bar steel frame (3..6 and 41..44)
        # 3/4 Top armrest rail (y=11..14, 3px flat top + 1px front bend)
        cv.box(x0, 11, x1, 28, C("kuro", 0), C("kuro", 2))
        cv.hline(x0 + 1, x1 - 1, 11, C("kuro", 4))
        cv.hline(x0 + 1, x1 - 1, 12, C("steel", 5))
        cv.hline(x0 + 1, x1 - 1, 13, C("steel", 4))
        cv.hline(x0 + 1, x1 - 1, 14, C("coolwhite", 4))  # crisp front bend highlight
        # Open side window slot inside the steel loop (y=15..19) showing cedar end-grain
        cv.vline(x0 + 1, 15, 27, C("steel", 4))
        cv.vline(x0 + 2, 15, 27, C("kuro", 3))
        if side == "L":
            cv.vline(x1, 15, 21, C("kuro", 1))
        else:
            cv.vline(x0, 15, 21, C("kuro", 1))
        # Bolted steel foot flange at bottom (y=27..28)
        cv.hline(x0, x1, 27, C("steel", 3))
        cv.p(x0 + 1, 27, C("coolwhite", 4))
        cv.hline(x0, x1, 28, C("kuro", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 3. mo2k-c13-street-planter-b (4x2 = 64x32, Class A)
# Architectural light-grey granite plaza planter box integrated with wooden bench ledge and lush ornamental grasses
# ---------------------------------------------------------------------------
def gen_street_planter_b() -> Image.Image:
    cv = Canvas(4, 2)  # 64x32

    # Ground contact shadow (bottom & right 1px drop)
    cv.hline(4, 62, 29, C("pavement", 0))
    cv.hline(6, 61, 30, C("pavement", 0))
    cv.vline(62, 13, 29, C("pavement", 0))

    # --- Architectural Light-Grey Granite Planter Box (x=2..61, y=9..28) ---
    # Strict vertical outer edges (x=2, x=61) — Class A 3/4 rectangular block
    cv.box(2, 9, 61, 28, C("concrete", 0), C("concrete", 4))

    # 7px deep 3/4 Rectangular Granite Planter Coping Top Plane (y=9..15)
    cv.rect(3, 10, 60, 15, C("concrete", 6))
    cv.hline(3, 59, 10, C("coolwhite", 5))
    # Coping block joint lines on top rim
    for jx in (13, 26, 38, 50):
        cv.vline(jx, 10, 15, C("concrete", 4))

    # Recessed dark soil trough inside planter coping (x=6..57, y=11..14)
    cv.box(5, 11, 58, 14, C("concrete", 2), C("soil", 1))
    for sx in range(7, 57, 3):
        cv.p(sx, 12 + (sx % 2), C("soil", 0))
        cv.p(sx + 1, 13, C("soil", 2))

    # 1px crisp sunlit front granite cornice lip (y=16) across end piers
    cv.hline(3, 60, 16, C("white", 6))
    cv.hline(3, 60, 17, C("concrete", 3))  # 1px eave shadow under coping

    # Left & Right Granite End-Piers (x=2..12 and x=51..61, y=16..28)
    for px0, px1 in ((3, 11), (52, 60)):
        cv.rect(px0, 18, px1, 26, C("concrete", 5))
        cv.vline(px0, 17, 26, C("coolwhite", 5))
        cv.vline(px1, 17, 26, C("concrete", 3))
        cv.hline(px0, px1, 22, C("concrete", 3))  # horizontal ashlar stone course
        cv.hline(px0, px1, 27, C("concrete", 2))  # dark stone toe-kick

    # Recessed granite lower wall behind/under integrated bench (x=12..51, y=23..28)
    cv.rect(12, 23, 51, 27, C("concrete", 2))
    cv.hline(12, 51, 23, C("concrete", 0))  # deep under-bench eave shadow!
    cv.hline(12, 51, 24, C("concrete", 1))
    # Ashlar seams & charcoal steel cantilever brackets under bench
    for bx in (18, 31, 44):
        cv.rect(bx, 24, bx + 1, 27, C("kuro", 1))
        cv.vline(bx, 24, 26, C("steel", 3))
    for jx in (24, 38):
        cv.vline(jx, 25, 27, C("concrete", 1))

    # --- Integrated Cantilevered Slatted Cedar Bench Ledge (x=12..51, y=16..22) ---
    # 5px deep 3/4 rectangular wooden seat top plane (y=16..20) + 1px bright lip (y=21) + 1px front fascia (y=22)
    cv.box(12, 16, 51, 22, C("cedar", 0), C("cedar", 4))
    cv.hline(13, 50, 16, C("cedar", 3))
    cv.hline(13, 50, 17, C("cedar", 4))
    cv.hline(13, 50, 18, C("cedar", 1))  # slat gap line
    cv.hline(13, 50, 19, C("cedar", 5))
    cv.hline(13, 50, 20, C("cedar", 5))
    cv.hline(13, 50, 21, C("cedar", 6))  # 1px crisp sunlit front edge!
    cv.hline(13, 50, 22, C("cedar", 2))  # front skirt edge
    # Warm wood grain & divider joints on bench
    cv.vline(31, 16, 21, C("cedar", 2))
    for gx, gy in ((17, 17), (23, 19), (36, 17), (43, 20), (47, 19)):
        cv.p(gx, gy, C("cedar", 6))

    # --- Lush Varied Ornamental Grasses, Low Shrub Cushions & Reed Plumes (y=2..14, x=6..57) ---
    # Asymmetric botanical grouping (tall grass clumps + low boxwood cushions + golden plumes; zero picket repetition!)
    tall_clumps = [
        (10, 3, True),   # left tall fountain grass + plume
        (22, 4, False),  # mid-left medium grass tuft
        (36, 2, True),   # center-right focal tall reed clump
        (51, 4, True),   # right balanced ornamental grass clump
    ]
    low_shrubs = [16, 29, 44, 56]  # compact multi-cluster dwarf boxwood/moss cushions between tall grasses

    for sx in low_shrubs:
        cv.rect(sx - 2, 10, sx + 2, 13, C("foliage", 2))
        cv.rect(sx - 2, 9, sx + 1, 11, C("foliage", 4))
        cv.hline(sx - 1, sx, 8, C("moss", 4))
        cv.p(sx - 1, 9, C("foliage", 6))
        cv.p(sx + 2, 11, C("foliage", 1))

    for idx, (cx, top_y, has_plume) in enumerate(tall_clumps):
        for dx in range(-3, 4):
            cv.p(cx + dx, 13, C("foliage", 1))
            cv.p(cx + dx, 12, C("foliage", 2))
        blades = [
            (-3, 12, -5, top_y + 4, C("foliage", 3)),
            (-2, 12, -3, top_y + 1, C("foliage", 4)),
            (-1, 12, -1, top_y, C("foliage", 5)),
            (0, 12, 1, top_y + 1, C("foliage", 4)),
            (2, 12, 4, top_y + 2, C("foliage", 5)),
            (3, 12, 5, top_y + 5, C("foliage", 2)),
        ]
        for x0, y0, x1, y1, col in blades:
            cv.line(cx + x0, y0, cx + x1, y1, col)
        cv.p(cx - 2, top_y + 1, C("foliage", 6))
        cv.p(cx - 1, top_y, C("foliage", 6))
        cv.p(cx + 2, top_y + 2, C("moss", 5))

        if has_plume:
            for p_off, py in ((-1, top_y - 1), (2, top_y)):
                px = cx + p_off
                if py >= 2:
                    cv.vline(px, py + 2, 9, C("straw", 3))
                    cv.p(px, py, C("cream", 6))
                    cv.p(px, py + 1, C("cream", 5))
                    cv.p(px - 1, py + 1, C("straw", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 4. mo2k-c13-tourist-map-st (3x3 = 48x48, Class B)
# Refined bronze-and-glass historic district street map stand with glowing red 'YOU ARE HERE' pin & icons
# ---------------------------------------------------------------------------
def gen_tourist_map_st() -> Image.Image:
    cv = Canvas(3, 3)  # 48x48

    # Ground contact shadow
    cv.rect(6, 44, 44, 45, C("pavement", 0))
    cv.hline(8, 43, 46, C("pavement", 0))

    # --- Thick 3/4 Carved Stone & Bronze Plinth Base (x=5..42, y=38..44) ---
    cv.box(5, 38, 42, 44, C("stone", 0), C("stone", 4))
    # 3px visible 3/4 top surface (y=39..41) + 1px front bevel (y=42) + front riser (y=43)
    cv.rect(6, 39, 41, 41, C("stone", 5))
    cv.hline(6, 39, 39, C("stone", 6))
    cv.hline(6, 41, 42, C("coolwhite", 5))
    cv.hline(6, 41, 43, C("stone", 3))
    cv.vline(24, 42, 43, C("stone", 2))

    # Twin Dark-Bronze Support Pillars (x=8..13 and x=34..39, y=33..40) with open air between legs
    for lx0 in (8, 34):
        lx1 = lx0 + 5
        # Anchor collar on stone plinth top
        cv.rect(lx0 - 1, 39, lx1 + 1, 40, C("cha", 1))
        cv.hline(lx0, lx1, 39, C("cha", 4))
        # Pillar shaft
        cv.box(lx0, 32, lx1, 39, C("darkwood", 0), C("cha", 2))
        cv.vline(lx0 + 1, 33, 38, C("cha", 5))  # bronze metallic flute highlight
        cv.vline(lx0 + 2, 33, 38, C("cha", 3))
        cv.vline(lx1 - 1, 33, 38, C("cha", 1))

    # --- Class B Top Architectural Bronze Canopy Cap (x=4..43, y=3..9) ---
    # 5px deep 3/4 rectangular bronze roof cap (y=3..7) + 1px bright cornice (y=8) + 1px eave shadow (y=9)
    cv.box(4, 3, 43, 8, C("darkwood", 0), C("cha", 4))
    cv.hline(5, 42, 4, C("cha", 5))
    cv.hline(5, 38, 5, C("cha", 5))
    cv.hline(5, 42, 6, C("cha", 4))
    cv.hline(5, 42, 7, C("cha", 3))
    # Standing bronze roof seams
    for sx in (12, 24, 35):
        cv.vline(sx, 4, 7, C("cha", 2))
        cv.vline(sx + 1, 4, 7, C("cha", 6))
    # 1px crisp sunlit front bronze cornice (y=8) + 1px eave shadow (y=9)
    cv.hline(4, 43, 8, C("cha", 6))
    cv.p(4, 8, C("darkwood", 0))
    cv.p(43, 8, C("darkwood", 0))
    cv.hline(5, 42, 9, C("darkwood", 0))

    # --- Slim Glass-Fronted Multilingual Map Cabinet (x=5..42, y=10..33) ---
    cv.box(5, 10, 42, 33, C("darkwood", 0), C("cha", 2))
    cv.vline(6, 10, 32, C("cha", 5))   # left bronze frame bevel
    cv.vline(41, 10, 32, C("cha", 1))  # right bronze frame shadow
    cv.hline(6, 41, 32, C("cha", 4))   # bottom bronze sill highlight

    # Heritage Navy Header Frieze (x=7..40, y=10..13)
    cv.rect(7, 10, 40, 13, C("navy", 0))
    # Blue [i] tourist info icon badge on left (x=8..11, y=10..12)
    cv.rect(8, 10, 11, 12, C("blue", 3))
    cv.p(9, 10, C("white", 6))
    cv.p(10, 12, C("white", 6))
    cv.p(9, 12, C("white", 6))
    # Gold/cream header title pixels ("TOURIST MAP / 관광안내도")
    for tx in (14, 15, 17, 18, 20, 22, 23, 26, 27, 29, 31, 32):
        cv.p(tx, 11, C("straw", 5))
        cv.p(tx, 12, C("cha", 5))
    # Multilingual flag/lang micro-badges on header right
    cv.p(35, 11, C("red", 4))
    cv.p(37, 11, C("blue", 4))
    cv.p(39, 11, C("yellow", 4))

    # --- Illuminated Map Canvas (x=8..29, y=14..30) ---
    cv.rect(8, 14, 29, 30, C("cream", 5))
    cv.rect(9, 15, 28, 29, C("cream", 6))

    # Green historic park / palace zone (top-left x=9..16, y=15..20)
    cv.rect(9, 15, 16, 20, C("green", 4))
    cv.rect(10, 16, 15, 19, C("green", 5))
    # Tiny traditional landmark roof icon inside park
    cv.hline(11, 14, 17, C("brick", 3))
    cv.hline(12, 13, 16, C("rooftile", 4))
    cv.hline(12, 13, 18, C("cream", 5))

    # Winding blue urban river across lower map (x=8..29, y=25..29)
    for rx in range(8, 30):
        ry = 27 - int(round(1.6 * math.sin((rx - 8) * 0.25)))
        cv.p(rx, ry - 1, C("blue", 5))
        cv.p(rx, ry, C("blue", 4))
        cv.p(rx, min(30, ry + 1), C("blue", 3))

    # Urban road grid & city blocks on map
    cv.vline(18, 14, 30, C("white", 6))  # main north-south boulevard (bridges river!)
    cv.vline(24, 14, 25, C("concrete", 5))
    cv.hline(8, 29, 22, C("white", 6))   # main east-west avenue
    cv.hline(17, 29, 17, C("concrete", 5))
    # Subtle building blocks
    cv.rect(19, 15, 23, 16, C("kinari", 2))
    cv.rect(25, 18, 28, 21, C("kinari", 2))
    cv.rect(10, 23, 16, 25, C("kinari", 3))

    # Secondary landmark icons (museum blue dot, station amber dot)
    cv.p(26, 16, C("navy", 3))
    cv.p(26, 15, C("yellow", 4))
    cv.p(13, 24, C("teal", 3))

    # Glowing crimson "YOU ARE HERE" pin at (19..21, 20..23)!
    cv.rect(19, 20, 21, 22, C("white", 6))  # crisp white halo
    cv.rect(19, 20, 21, 22, C("red", 4))
    cv.p(19, 20, C("white", 6))
    cv.p(21, 20, C("white", 6))
    cv.p(20, 21, C("red", 5))               # glowing bright red core
    cv.p(20, 20, C("red", 3))
    cv.p(20, 22, C("red", 3))
    cv.p(20, 23, C("red", 2))               # pin point

    # --- Right Legend & Multilingual Directory Column (x=30..39, y=14..30) ---
    cv.vline(30, 14, 30, C("cha", 3))
    cv.rect(31, 14, 39, 30, C("navy", 1))
    legend_rows = [
        (16, C("red", 4)),
        (19, C("green", 4)),
        (22, C("blue", 4)),
        (25, C("yellow", 4)),
    ]
    for ly, lcol in legend_rows:
        cv.p(32, ly, lcol)
        cv.hline(34, 38, ly, C("coolwhite", 4))
        cv.hline(34, 37, ly + 1, C("navy", 3))
    # Crisp 3x3 white QR code patch at bottom-right (35..38, 27..29)
    cv.rect(35, 27, 38, 29, C("white", 6))
    cv.p(36, 28, C("navy", 0))
    cv.p(37, 27, C("navy", 0))
    cv.p(35, 29, C("navy", 0))

    # Delicate diagonal glass specular reflection lines across cabinet face
    for d in range(6):
        cv.p(9 + d, 20 - d, C("white", 6))
    for d in range(4):
        cv.p(12 + d, 21 - d, C("glass", 6))
    cv.hline(8, 39, 31, C("cha", 1))  # inner bottom shadow

    return cv.im


# ---------------------------------------------------------------------------
# 5. mo2k-c13-drinking-fnt-st (1x2 = 16x32, Class C)
# Modern blue-and-stainless municipal street drinking fountain pedestal with upper bubbler & lower pet bowl
# ---------------------------------------------------------------------------
def gen_drinking_fnt_st() -> Image.Image:
    cv = Canvas(1, 2)  # 16x32

    # Ground contact shadow
    cv.rect(3, 28, 14, 29, C("pavement", 0))
    cv.hline(5, 13, 30, C("pavement", 0))

    # Base stainless floor flange (x=2..10, y=26..28)
    cv.rect(2, 26, 10, 28, C("steel", 1))
    cv.hline(3, 9, 26, C("steel", 4))
    cv.p(3, 27, C("coolwhite", 5))
    cv.p(9, 27, C("steel", 3))

    # Main Seoul Arisu royal-blue cylindrical pedestal (x=2..10, y=10..26)
    for y in range(10, 27):
        cv.p(2, y, C("navy", 0))
        cv.p(3, y, C("blue", 4))
        cv.p(4, y, C("blue", 5))  # cylindrical left highlight
        cv.p(5, y, C("blue", 3))
        cv.p(6, y, C("blue", 3))
        cv.p(7, y, C("blue", 2))
        cv.p(8, y, C("blue", 1))
        cv.p(9, y, C("navy", 0))

    # White Arisu water-droplet emblem on front blue column (y=14..18)
    cv.p(6, 14, C("white", 6))
    cv.hline(5, 7, 15, C("white", 6))
    cv.hline(5, 7, 16, C("glass", 6))
    cv.p(6, 16, C("white", 6))
    cv.p(6, 17, C("glass", 5))
    cv.hline(4, 7, 19, C("blue", 5))  # crisp horizontal accent stripe

    # Upper Brushed-Stainless Basin (x=2..10, y=4..10) — 5px 3/4 elliptical top bowl!
    cv.rect(2, 5, 9, 9, C("steel", 0))
    cv.hline(3, 8, 4, C("steel", 2))
    # Elliptical stainless rim & recessed inner bowl (y=5..8)
    cv.hline(3, 8, 5, C("coolwhite", 5))
    cv.hline(2, 9, 6, C("steel", 6))
    cv.rect(4, 6, 7, 7, C("steel", 2))  # sunken basin interior
    cv.p(5, 7, C("steel", 1))           # center drain
    cv.p(4, 6, C("steel", 3))
    cv.hline(3, 8, 8, C("steel", 5))    # front rim of ellipse
    # Stainless collar apron (y=9..10) + front push-button
    cv.hline(3, 8, 9, C("steel", 4))
    cv.p(3, 9, C("coolwhite", 5))
    cv.p(8, 9, C("steel", 2))
    cv.hline(3, 8, 10, C("steel", 2))
    cv.p(5, 10, C("coolwhite", 5))      # chrome push button

    # Chrome bubbler spout on right rim + delicate sparkling water arc inside basin!
    cv.p(8, 6, C("coolwhite", 5))
    cv.p(7, 5, C("white", 6))
    cv.p(6, 5, C("glass", 6))
    cv.p(5, 6, C("glass", 5))

    # --- Lower Side Pet Water Bowl (x=8..14, y=21..27) ---
    # 4px 3/4 elliptical bowl top filled with fresh blue water + curved stainless bowl body
    cv.hline(9, 13, 21, C("steel", 2))
    cv.rect(8, 22, 14, 26, C("steel", 0))
    cv.hline(9, 13, 22, C("coolwhite", 5))
    # Sparkling blue water surface inside pet bowl
    cv.hline(9, 13, 23, C("blue", 4))
    cv.p(10, 23, C("glass", 6))
    cv.p(11, 23, C("glass", 5))
    cv.hline(9, 13, 24, C("steel", 6))  # front elliptical bowl rim
    cv.hline(9, 13, 25, C("steel", 4))
    cv.p(13, 25, C("steel", 2))
    cv.hline(9, 13, 26, C("steel", 2))
    cv.hline(9, 13, 27, C("steel", 0))

    return cv.im


# ---------------------------------------------------------------------------
# 6. mo2k-c13-smart-shelter-sm (4x3 = 64x48, Class A)
# Sleek transparent-glass and dark-steel urban sidewalk climate shelter booth with AC vent, bench & glowing sign
# ---------------------------------------------------------------------------
def gen_smart_shelter_sm() -> Image.Image:
    cv = Canvas(4, 3)  # 64x48

    # Ground contact shadow
    cv.hline(4, 62, 45, C("pavement", 0))
    cv.hline(6, 61, 46, C("pavement", 0))
    cv.vline(62, 12, 45, C("pavement", 0))

    # --- Class A Deep 3/4 Flat Roof & Rooftop Climate Equipment (x=2..61, y=2..10) ---
    # Strict vertical outer edges (x=2, x=61) — 8px deep 3/4 roof deck (y=2..9) + 1px drip lip (y=10)
    cv.box(2, 2, 61, 10, C("kuro", 0), C("kuro", 4))
    # Outer dark-steel roof parapet rim
    cv.hline(3, 60, 3, C("kuro", 6))
    cv.vline(3, 3, 9, C("kuro", 6))
    cv.vline(60, 3, 9, C("kuro", 2))
    # Recessed roof slab (x=5..58, y=4..8)
    cv.rect(5, 4, 58, 8, C("steel", 3))
    cv.hline(5, 58, 4, C("kuro", 2))
    for rx in (21, 41):
        cv.vline(rx, 4, 8, C("steel", 2))
        cv.vline(rx + 1, 4, 8, C("steel", 4))

    # Rooftop left photovoltaic solar array (x=7..25, y=4..8)
    cv.box(7, 4, 25, 8, C("navy", 0), C("blue", 2))
    for sx in (11, 16, 21):
        cv.vline(sx, 5, 7, C("blue", 4))
    cv.hline(8, 24, 5, C("blue", 3))

    # Rooftop right HEPA/AC condenser module (x=43..56, y=3..8)
    cv.box(43, 3, 56, 8, C("steel", 1), C("coolwhite", 4))
    cv.hline(44, 55, 4, C("coolwhite", 5))
    cv.hline(44, 55, 5, C("coolwhite", 4))
    cv.hline(44, 55, 6, C("white", 6))      # front bevel of AC box
    cv.hline(44, 55, 7, C("coolwhite", 2))  # front face of AC box
    # Circular top fan grille on AC unit
    cv.rect(46, 4, 49, 5, C("kuro", 1))
    cv.p(47, 4, C("steel", 3))
    cv.hline(51, 54, 7, C("steel", 2))

    # 1px crisp front roof drip edge (y=10)
    cv.hline(3, 60, 10, C("steel", 5))

    # --- Glowing Smart Fascia Header (x=2..61, y=11..15) ---
    cv.box(2, 11, 61, 15, C("kuro", 0), C("kuro", 1))
    # Continuous glowing clean-air cyan/emerald LED strip along y=11
    cv.hline(4, 59, 11, C("teal", 4))
    cv.hline(12, 51, 11, C("teal", 5))
    # Left glowing eco-shelter sign ("SMART SHELTER" badge + green air dot)
    cv.rect(6, 12, 8, 14, C("green", 3))
    cv.p(7, 13, C("green", 5))
    for tx in (10, 11, 13, 14, 16, 18, 19, 21, 22):
        cv.p(tx, 13, C("white", 6))
    # Center sliding-door motion sensor pod
    cv.rect(30, 12, 33, 14, C("kuro", 0))
    cv.p(31, 13, C("teal", 5))
    cv.p(32, 13, C("red", 4))
    # Right digital PM2.5 / Temp status bar
    cv.rect(45, 12, 57, 14, C("navy", 0))
    cv.hline(46, 50, 13, C("green", 5))  # PM2.5 GOOD bar
    cv.hline(52, 56, 13, C("glass", 6))  # 22°C digits

    # --- Transparent Glass Booth Enclosure & Interior Details (x=3..60, y=16..42) ---
    cv.box(3, 16, 60, 42, C("kuro", 0), C("glass", 1))
    # Eave overhang shadow at top of glass (y=16..17)
    cv.hline(4, 59, 16, C("kuro", 0))
    cv.hline(6, 57, 17, C("glass", 0))

    # Interior backdrop gradient (tinted glass depth: upper wall glass[2], lower wainscot/floor tile[1..2])
    cv.rect(6, 18, 57, 32, C("glass", 2))
    cv.rect(6, 33, 57, 37, C("tile", 1))
    cv.rect(6, 38, 57, 41, C("pavement", 2))  # interior booth floor visible through glass

    # 1) Interior upper-left wall-mounted white AC / air purifier unit (x=7..18, y=18..22)
    cv.box(7, 18, 18, 22, C("tile", 1), C("coolwhite", 4))
    cv.hline(8, 17, 19, C("coolwhite", 5))
    cv.hline(8, 16, 21, C("steel", 1))  # AC air louver slot
    cv.p(17, 20, C("green", 5))         # green active LED
    # Subtle cool air flow pixels below AC
    cv.p(10, 24, C("glass", 5))
    cv.p(14, 25, C("glass", 5))

    # 2) Interior warm slatted cedar bench (x=8..36, y=30..39, visible through left bay & center door!)
    # Backrest slat
    cv.rect(8, 30, 35, 32, C("cedar", 3))
    cv.hline(8, 35, 30, C("cedar", 5))
    # 3/4 Cedar seat plane (y=34..37)
    cv.rect(8, 34, 36, 36, C("cedar", 4))
    cv.hline(8, 36, 36, C("cedar", 6))  # front seat edge
    cv.hline(8, 36, 37, C("cedar", 2))
    # Bench legs inside booth
    for blx in (10, 23, 34):
        cv.vline(blx, 38, 40, C("kuro", 1))

    # 3) Interior right-bay glowing smart city/transit touchscreen kiosk (x=46..55, y=19..32)
    cv.box(46, 19, 55, 39, C("kuro", 0), C("kuro", 2))
    cv.rect(47, 20, 54, 30, C("glass", 5))  # illuminated cyan/white screen
    cv.hline(47, 54, 20, C("blue", 4))      # top app bar
    cv.rect(48, 22, 50, 24, C("green", 4))  # air quality widget
    cv.rect(52, 22, 53, 24, C("yellow", 4))
    cv.hline(48, 53, 26, C("white", 6))
    cv.hline(48, 52, 28, C("blue", 3))

    # Glass safety & clean-air waist decal band across glass panes (y=28)
    for gx in range(6, 58):
        if gx % 3 != 0 and not (46 <= gx <= 55):
            cv.p(gx, 28, C("teal", 4))

    # Crisp diagonal glass specular reflections across each bay (unmistakable transparent glass!)
    spec_lines = [
        (8, 27, 16, 19, C("glass", 6)),
        (10, 28, 17, 21, C("glass", 5)),
        (24, 30, 34, 20, C("glass", 6)),
        (26, 31, 35, 22, C("white", 6)),
        (45, 36, 54, 27, C("glass", 6)),
    ]
    for x0, y0, x1, y1, scol in spec_lines:
        cv.line(x0, y0, x1, y1, scol)

    # Structural Dark-Steel Corner Columns & Mullions (drawn OVER interior & glass reflections!)
    # Outer corner pillars (x=3..5 and x=58..60)
    for cx0 in (3, 58):
        cv.rect(cx0, 16, cx0 + 2, 42, C("kuro", 1))
        cv.vline(cx0, 16, 42, C("kuro", 0))
        cv.vline(cx0 + 1, 16, 42, C("kuro", 4))
        cv.vline(cx0 + 2, 16, 42, C("kuro", 0) if cx0 == 58 else C("kuro", 2))

    # Intermediate mullions framing center sliding door bay (x=20..21 and x=42..43)
    for mx in (20, 42):
        cv.vline(mx, 16, 42, C("kuro", 3))
        cv.vline(mx + 1, 16, 42, C("kuro", 1))

    # Center automatic double sliding glass door stiles & vertical stainless handles (x=31..32)
    cv.vline(31, 17, 42, C("steel", 3))
    cv.vline(32, 17, 42, C("kuro", 1))
    # Stainless touch-open vertical handles
    cv.vline(29, 26, 32, C("coolwhite", 5))
    cv.vline(34, 26, 32, C("coolwhite", 5))

    # --- Threshold Curb & Stainless Entry Ramp (x=2..61, y=42..44) ---
    cv.box(2, 42, 61, 44, C("kuro", 0), C("concrete", 3))
    cv.hline(3, 60, 42, C("concrete", 5))
    # Flush brushed-steel automatic door threshold plate at center (x=21..42)
    cv.hline(21, 42, 42, C("coolwhite", 4))
    cv.hline(21, 42, 43, C("steel", 3))

    return cv.im


# ---------------------------------------------------------------------------
# 7. mo2k-c13-street-clock-mod (2x4 = 32x64, Class A)
# Sleek brushed-steel downtown meeting-point square clock tower with glowing analog dial & digital temp bar
# ---------------------------------------------------------------------------
def gen_street_clock_mod() -> Image.Image:
    cv = Canvas(2, 4)  # 32x64

    # Ground contact shadow
    cv.rect(6, 60, 29, 61, C("pavement", 0))
    cv.hline(8, 28, 62, C("pavement", 0))
    cv.vline(28, 56, 61, C("pavement", 0))

    # --- Stepped 3/4 Granite Plinth Base (x=4..27, y=54..60) ---
    cv.box(4, 54, 27, 60, C("concrete", 0), C("concrete", 4))
    # 3px visible 3/4 granite collar top plane (y=54..56) + 1px front bevel (y=57) + riser (y=58..59)
    cv.rect(5, 54, 26, 56, C("concrete", 5))
    cv.hline(5, 24, 54, C("coolwhite", 5))
    cv.hline(5, 26, 57, C("white", 6))
    cv.rect(5, 58, 17, 59, C("concrete", 4))
    cv.rect(18, 58, 26, 59, C("concrete", 3))
    cv.vline(15, 58, 59, C("concrete", 2))

    # --- Class A Tall Square Brushed-Steel Tower Monolith (x=6..25, y=2..55) ---
    # Strict vertical sides (x=6 and x=25)
    cv.box(6, 2, 25, 55, C("kuro", 0), C("steel", 4))

    # 6px deep 3/4 Rectangular Brushed-Steel Top Cap (y=2..7) + 1px bright front edge (y=8) + 1px dark seam (y=9)
    cv.rect(7, 3, 24, 7, C("steel", 5))
    cv.hline(7, 23, 3, C("coolwhite", 5))
    cv.hline(7, 21, 4, C("steel", 6))
    # Raised architectural GPS/time-sync crown module on roof top (x=11..20, y=3..6)
    cv.box(11, 3, 20, 6, C("steel", 2), C("steel", 4))
    cv.hline(12, 19, 4, C("coolwhite", 5))
    cv.hline(14, 17, 5, C("teal", 5))  # glowing cyan beacon bar
    # 1px sunlit front roof edge (y=8) + 1px shadow reveal (y=9)
    cv.hline(7, 24, 8, C("white", 6))
    cv.p(24, 8, C("steel", 4))
    cv.hline(7, 24, 9, C("kuro", 1))

    # Brushed stainless vertical tower shading (y=10..54)
    for y in range(10, 55):
        cv.p(7, y, C("coolwhite", 4))   # sunlit left chamfer
        cv.p(8, y, C("steel", 5))
        for x in range(9, 18):
            cv.p(x, y, C("steel", 4))
        for x in range(18, 23):
            cv.p(x, y, C("steel", 3))
        cv.p(23, y, C("steel", 2))
        cv.p(24, y, C("kuro", 2))       # shaded right chamfer
    cv.hline(7, 24, 55, C("kuro", 1))   # anchor shadow seam on granite plinth

    # --- Glowing Circular Analog Clock Dial (cx=15.5, cy=19.5, y=11..28) ---
    cx, cy = 15.5, 19.5
    cv.ellipse_fill(cx, cy, 7.6, 7.6, C("kuro", 1))     # dark anodized outer bezel
    cv.ellipse_fill(cx, cy, 6.6, 6.6, C("steel", 3))    # inner metallic ring
    cv.ellipse_fill(cx, cy, 5.8, 5.8, C("cream", 6))    # glowing warm ivory/white dial
    cv.ellipse_fill(cx - 0.5, cy - 0.5, 4.8, 4.8, C("white", 6))

    # Crisp 12 / 3 / 6 / 9 hour ticks
    cv.p(15, 14, C("navy", 1))
    cv.p(16, 14, C("navy", 1))
    cv.p(15, 25, C("navy", 1))
    cv.p(16, 25, C("navy", 1))
    cv.p(10, 19, C("navy", 1))
    cv.p(10, 20, C("navy", 1))
    cv.p(21, 19, C("navy", 1))
    cv.p(21, 20, C("navy", 1))
    # Diagonal minor hour dots
    for tx, ty in ((12, 16), (19, 16), (12, 23), (19, 23)):
        cv.p(tx, ty, C("coolwhite", 2))

    # Clock hands at 10:10 + crimson center cap
    cv.line(15, 19, 12, 17, C("ink", 0))   # hour hand (10)
    cv.line(16, 19, 19, 16, C("ink", 0))   # minute hand (2)
    cv.p(15, 19, C("red", 3))
    cv.p(16, 19, C("red", 4))

    # --- Digital Temperature / Time LED Matrix Window (x=8..23, y=30..38) ---
    cv.hline(7, 24, 29, C("steel", 2))
    cv.box(8, 30, 23, 38, C("kuro", 2), C("navy", 0))
    cv.hline(8, 23, 38, C("steel", 5))
    # Crisp 5px-tall pixel LED readout: "24°C"
    # '2' at x=10..12, y=32..36
    for px, py in [(10, 32), (11, 32), (12, 32), (12, 33), (10, 34), (11, 34), (12, 34), (10, 35), (10, 36), (11, 36), (12, 36)]:
        cv.p(px, py, C("teal", 5))
    # '4' at x=14..16, y=32..36
    for px, py in [(14, 32), (14, 33), (14, 34), (15, 34), (16, 32), (16, 33), (16, 34), (16, 35), (16, 36)]:
        cv.p(px, py, C("teal", 5))
    # '°' at (18, 32) + 'C' at x=20..21, y=32..36 in warm amber LED
    cv.p(18, 32, C("yellow", 5))
    for px, py in [(20, 32), (21, 32), (20, 33), (20, 34), (20, 35), (20, 36), (21, 36)]:
        cv.p(px, py, C("yellow", 4))

    # --- Lower Brushed-Steel Architectural Panel Seams & Plaza Emblem (y=40..54) ---
    cv.hline(7, 24, 46, C("steel", 2))
    cv.hline(7, 23, 47, C("steel", 5))
    # Engraved heritage navy meeting-point plaque (x=11..20, y=40..44)
    cv.box(11, 40, 20, 44, C("steel", 2), C("navy", 1))
    cv.p(13, 42, C("yellow", 4))
    cv.hline(15, 18, 42, C("coolwhite", 5))
    # Lower subtle vertical architectural reveal groove
    cv.vline(15, 48, 54, C("steel", 2))
    cv.vline(16, 48, 54, C("steel", 5))

    return cv.im


# ---------------------------------------------------------------------------
# 8. mo2k-c13-bike-repair-post (1x2 = 16x32, Class C)
# Bright blue riverside bike-path public repair totem with hanging hand pump, coiled hose & tethered wrenches
# ---------------------------------------------------------------------------
def gen_bike_repair_post() -> Image.Image:
    cv = Canvas(1, 2)  # 16x32

    # Ground contact shadow
    cv.rect(2, 28, 15, 29, C("pavement", 0))
    cv.hline(4, 14, 30, C("pavement", 0))

    # Heavy bolted steel floor base plate (x=1..14, y=25..28) — 3px 3/4 top plate + 1px front edge
    cv.box(1, 25, 14, 28, C("kuro", 0), C("steel", 3))
    cv.hline(2, 13, 26, C("steel", 4))
    cv.hline(2, 13, 27, C("steel", 5))
    # Corner anchor bolts
    cv.p(2, 26, C("coolwhite", 5))
    cv.p(13, 26, C("coolwhite", 5))

    # --- Top Horizontal Bike-Saddle Hanger Arms (projecting right x=8..14, y=5..7) ---
    cv.hline(8, 13, 5, C("steel", 5))
    cv.hline(8, 12, 7, C("steel", 4))
    # Bright orange rubber frame bumper tips
    cv.p(13, 5, C("orange", 4))
    cv.p(14, 5, C("orange", 3))
    cv.p(12, 7, C("orange", 4))
    cv.p(13, 7, C("orange", 3))

    # --- Main Vibrant Blue Repair Totem Column (x=2..9, y=4..27) ---
    # 3px 3/4 flat top cap (y=4..6) + 1px front lip (y=7)
    cv.box(2, 3, 9, 27, C("navy", 0), C("blue", 3))
    cv.rect(3, 4, 8, 6, C("blue", 4))
    cv.hline(3, 7, 4, C("blue", 5))
    cv.hline(3, 8, 7, C("coolwhite", 5))  # crisp front top edge

    # Column shading
    cv.vline(3, 8, 26, C("blue", 4))
    cv.vline(8, 8, 26, C("blue", 1))

    # Crisp white bike/wrench icon decal on upper front face (x=4..7, y=9..12)
    cv.p(4, 11, C("white", 6))
    cv.p(7, 11, C("white", 6))
    cv.p(5, 10, C("white", 6))
    cv.p(6, 10, C("white", 6))
    cv.p(6, 9, C("yellow", 4))

    # Recessed dark tool bay (x=4..7, y=14..24) with hanging tethered silver tools
    cv.rect(4, 14, 7, 24, C("navy", 0))
    cv.hline(4, 7, 14, C("kuro", 0))
    # Tether cables & hanging wrenches/screwdrivers
    cv.vline(4, 15, 22, C("steel", 4))
    cv.p(4, 22, C("steel", 6))         # wrench head
    cv.p(5, 19, C("red", 4))           # red screwdriver handle
    cv.vline(5, 20, 22, C("steel", 5))
    cv.p(7, 18, C("yellow", 4))        # yellow multi-tool grip
    cv.vline(7, 19, 21, C("steel", 5))
    cv.hline(4, 7, 24, C("steel", 3))

    # --- Vertical Stainless Hand Air Pump & Coiled Hose on Right (x=10..14, y=10..27) ---
    # Ergonomic dark T-handle (x=10..14, y=10) + silver piston rod (y=11..12)
    cv.hline(10, 14, 10, C("kuro", 1))
    cv.p(11, 10, C("kuro", 3))
    cv.p(13, 10, C("kuro", 3))
    cv.vline(12, 11, 12, C("coolwhite", 5))
    # Stainless steel pump cylinder (x=11..13, y=13..26)
    for y in range(13, 27):
        cv.p(11, y, C("steel", 5))
        cv.p(12, y, C("steel", 3))
        cv.p(13, y, C("steel", 1))
    cv.hline(11, 13, 13, C("coolwhite", 5))
    cv.p(11, 15, C("yellow", 4))       # pressure gauge dial

    # Coiled orange/charcoal air hose loop (x=9..14, y=18..23)
    cv.p(10, 18, C("orange", 4))
    cv.p(9, 19, C("orange", 3))
    cv.p(9, 20, C("kuro", 1))
    cv.p(10, 21, C("orange", 4))
    cv.p(14, 19, C("orange", 3))
    cv.p(14, 20, C("orange", 4))
    cv.p(14, 21, C("kuro", 1))

    return cv.im


# ---------------------------------------------------------------------------
# 9. mo2k-c13-plaza-mist-pole (2x3 = 32x48, Class C)
# Sleek silver summer urban cooling-fog misting arch/pole spraying delicate cool white water vapor wisps
# ---------------------------------------------------------------------------
def gen_plaza_mist_pole() -> Image.Image:
    cv = Canvas(2, 3)  # 32x48

    # Ground contact shadow under mast + subtle cool damp mist shadow patch
    cv.rect(5, 43, 18, 45, C("pavement", 0))
    cv.hline(17, 25, 44, C("pavement", 1))

    # --- 3/4 Elliptical Granite & Stainless Base Collar (x=5..15, y=38..44) ---
    cv.ellipse_fill(10.0, 41.5, 5.2, 2.4, C("concrete", 1))
    cv.ellipse_fill(10.0, 40.2, 5.0, 2.2, C("concrete", 5))
    cv.ellipse_fill(9.8, 39.8, 4.2, 1.6, C("coolwhite", 4))
    cv.p(6, 40, C("coolwhite", 5))
    cv.p(14, 40, C("steel", 3))

    # --- Sleek Architectural Brushed-Silver Cooling-Fog Column & Curved Upper Fin (x=7..13, y=5..40) ---
    for y in range(9, 41):
        cv.p(7, y, C("steel", 1))
        cv.p(8, y, C("coolwhite", 5))   # crisp metallic specular highlight
        cv.p(9, y, C("steel", 6))
        cv.p(10, y, C("steel", 4))
        cv.p(11, y, C("steel", 2))
        cv.p(12, y, C("steel", 0))

    # Sleek tapered upper arch crown curving up-right (x=7..18, y=4..12) + Twin Stainless Mist Rings!
    crown_pts = [
        (9.5, 9.5), (10.2, 7.8), (11.4, 6.4), (13.0, 5.4), (14.8, 5.0), (16.6, 5.3), (18.0, 6.2),
    ]
    for ax, ay in crown_pts:
        cv.ellipse_fill(ax, ay, 2.1, 1.9, C("steel", 1))
    for ax, ay in crown_pts:
        cv.ellipse_fill(ax, ay, 1.4, 1.2, C("steel", 5))
        cv.p(int(round(ax)), int(round(ay - 0.8)), C("coolwhite", 5))

    # Two sleek 3/4 stainless misting nozzle manifolds mounted at y=12..14 and y=19..21
    for ry in (12, 19):
        cv.box(6, ry, 13, ry + 2, C("steel", 0), C("steel", 4))
        cv.hline(7, 12, ry, C("coolwhite", 5))
        cv.p(13, ry + 1, C("straw", 4))  # right brass micro-fogger nozzle
        cv.p(6, ry + 1, C("straw", 4))   # left brass micro-fogger nozzle
    # Crown tip nozzle at (18, 7)
    cv.p(18, 7, C("straw", 4))

    # Sky-blue "COOLING FOG" municipal wrap band around lower-mid column (y=26..33)
    for y in range(26, 34):
        cv.p(7, y, C("navy", 0))
        cv.p(8, y, C("blue", 5))
        cv.p(9, y, C("blue", 4))
        cv.p(10, y, C("blue", 3))
        cv.p(11, y, C("blue", 2))
        cv.p(12, y, C("navy", 0))
    cv.hline(8, 11, 26, C("glass", 6))
    cv.hline(8, 11, 33, C("blue", 5))
    # Crisp white snowflake / cool-droplet emblem on blue wrap
    cv.p(9, 28, C("white", 6))
    cv.hline(8, 10, 29, C("white", 6))
    cv.p(9, 30, C("glass", 6))
    cv.p(10, 31, C("white", 6))

    # --- Billowing Horizontal & Diagonal Cool Fog Vapor Wisps (airy cloud puffs, NOT shower raindrops!) ---
    def vapor_wisp(points: list[tuple[int, int, RGBA]]) -> None:
        for vx, vy, vc in points:
            if cv.get(vx, vy)[3] == 0:
                cv.p(vx, vy, vc)

    # Upper crown mist plume billowing right & slightly upward/outward (x=19..29, y=6..12)
    vapor_wisp([
        (19, 7, C("white", 6)), (20, 7, C("white", 6)), (20, 8, C("coolwhite", 5)),
        (21, 7, C("coolwhite", 5)), (22, 8, C("white", 6)), (21, 9, C("glass", 6)),
        (23, 8, C("coolwhite", 4)), (24, 7, C("glass", 6)), (24, 9, C("coolwhite", 5)),
        (26, 8, C("glass", 6)), (25, 10, C("glass", 5)), (28, 9, C("glass", 5)),
        (27, 11, C("glass", 6)), (29, 11, C("glass", 5)),
    ])

    # Mid-upper ring right mist plume (x=14..29, y=12..19) — soft horizontal curling fog ribbon
    vapor_wisp([
        (14, 13, C("white", 6)), (15, 13, C("white", 6)), (15, 14, C("coolwhite", 5)),
        (16, 13, C("coolwhite", 5)), (17, 14, C("white", 6)), (16, 15, C("glass", 6)),
        (18, 14, C("coolwhite", 5)), (19, 15, C("coolwhite", 4)), (20, 14, C("glass", 6)),
        (21, 16, C("white", 6)), (22, 15, C("coolwhite", 5)), (20, 17, C("glass", 5)),
        (24, 16, C("glass", 6)), (23, 18, C("coolwhite", 4)), (26, 17, C("glass", 5)),
        (28, 16, C("glass", 5)), (27, 19, C("glass", 5)),
    ])

    # Lower ring right mist plume (x=14..28, y=19..28) — drifting cool vapor cloud
    vapor_wisp([
        (14, 20, C("white", 6)), (15, 20, C("coolwhite", 5)), (16, 21, C("white", 6)),
        (15, 21, C("glass", 6)), (17, 21, C("coolwhite", 5)), (18, 22, C("coolwhite", 4)),
        (19, 21, C("glass", 6)), (20, 23, C("coolwhite", 5)), (17, 23, C("glass", 5)),
        (22, 22, C("glass", 6)), (21, 24, C("glass", 5)), (24, 24, C("coolwhite", 4)),
        (23, 26, C("glass", 6)), (26, 25, C("glass", 5)), (20, 27, C("glass", 5)),
        (25, 28, C("glass", 5)), (18, 30, C("glass", 5)),
    ])

    # Delicate counter-breeze mist puff on left side of rings (x=2..5, y=12..24) for 360° plaza fogger feel!
    vapor_wisp([
        (5, 13, C("white", 6)), (4, 13, C("coolwhite", 5)), (4, 14, C("glass", 6)),
        (3, 15, C("glass", 5)), (2, 14, C("glass", 5)),
        (5, 20, C("white", 6)), (4, 21, C("coolwhite", 5)), (3, 21, C("glass", 6)),
        (2, 23, C("glass", 5)), (4, 24, C("glass", 5)),
    ])

    return cv.im


# ---------------------------------------------------------------------------
# 10. mo2k-c13-wayfind-fingerp (2x3 = 32x48, Class C)
# Classic dark-iron urban pedestrian wayfinding signpost sprouting 4 stacked directional arrow blades
# ---------------------------------------------------------------------------
def gen_wayfind_fingerp() -> Image.Image:
    cv = Canvas(2, 3)  # 32x48

    # Ground contact shadow (cast bottom-right)
    cv.rect(11, 44, 26, 45, C("pavement", 0))
    cv.hline(13, 25, 46, C("pavement", 0))

    # --- Moulded Octagonal Cast-Iron Pedestal Base (x=10..21, y=37..45) ---
    # Bottom plinth flange (x=10..21, y=43..45) with 3/4 top rim
    cv.box(10, 43, 21, 45, C("kuro", 0), C("kuro", 2))
    cv.hline(11, 20, 43, C("kuro", 5))
    cv.p(11, 44, C("steel", 4))
    # Fluted pedestal body (x=11..20, y=39..42)
    cv.box(11, 39, 20, 43, C("kuro", 0), C("kuro", 2))
    cv.hline(12, 19, 39, C("kuro", 5))  # 3/4 stepped collar top
    cv.vline(13, 40, 42, C("kuro", 4))  # flute highlight 1
    cv.vline(15, 40, 42, C("kuro", 4))  # flute highlight 2
    cv.vline(18, 40, 42, C("kuro", 1))
    # Upper base neck ring (x=12..19, y=37..38)
    cv.rect(12, 37, 19, 38, C("kuro", 1))
    cv.hline(13, 18, 37, C("kuro", 5))

    # --- Central Dark-Iron Post Shaft (x=14..17, y=6..36) ---
    for y in range(6, 37):
        cv.p(14, y, C("kuro", 1))
        cv.p(15, y, C("kuro", 5))  # cylindrical metallic highlight
        cv.p(16, y, C("kuro", 3))
        cv.p(17, y, C("kuro", 0))

    # Classic Decorative Ball-and-Acorn Finial at Top (x=13..18, y=2..6)
    cv.hline(15, 16, 2, C("kuro", 4))
    cv.rect(14, 3, 17, 5, C("kuro", 2))
    cv.p(15, 3, C("coolwhite", 4))  # spherical gleam
    cv.p(15, 4, C("kuro", 5))
    cv.p(17, 4, C("kuro", 0))
    cv.hline(13, 18, 6, C("straw", 4))  # warm brass collar ring
    cv.p(13, 6, C("cha", 2))
    cv.p(18, 6, C("cha", 1))

    # Helper for crisp directional arrow blades with 1px 3/4 top bevel & sharp chevron tip
    def draw_blade_right(y0: int, x_end: int, top_c: RGBA, face_c: RGBA, dark_c: RGBA, badge_c: RGBA) -> None:
        # Post mounting collar
        cv.rect(13, y0, 18, y0 + 4, C("kuro", 1))
        cv.hline(14, 17, y0, C("kuro", 5))
        cv.hline(14, 17, y0 + 5, C("kuro", 0))  # 1px cast shadow on post
        # Blade body (5px tall: y0..y0+4, chevron tip at x_end-2..x_end)
        for dy in range(5):
            y = y0 + dy
            inset = abs(dy - 2)  # 2, 1, 0, 1, 2 -> sharp 45-deg arrow tip!
            xr = x_end - inset
            col = top_c if dy == 0 else (dark_c if dy == 4 else face_c)
            cv.hline(17, xr, y, col)
            cv.p(xr, y, dark_c if dy >= 3 else top_c if dy == 0 else face_c)
            if xr + 1 <= x_end + 1 and dy in (1, 2, 3):
                cv.p(xr + 1, y, dark_c)
        # Badge dot + crisp white destination lettering pixels
        cv.rect(19, y0 + 1, 20, y0 + 2, badge_c)
        for tx in range(22, x_end - 2):
            if tx % 2 == 0:
                cv.p(tx, y0 + 2, C("white", 6))
            else:
                cv.p(tx, y0 + 2, C("coolwhite", 4))

    def draw_blade_left(y0: int, x_start: int, top_c: RGBA, face_c: RGBA, dark_c: RGBA, badge_c: RGBA) -> None:
        # Post mounting collar
        cv.rect(13, y0, 18, y0 + 4, C("kuro", 1))
        cv.hline(14, 17, y0, C("kuro", 5))
        cv.hline(14, 17, y0 + 5, C("kuro", 0))
        # Blade body pointing left
        for dy in range(5):
            y = y0 + dy
            inset = abs(dy - 2)
            xl = x_start + inset
            col = top_c if dy == 0 else (dark_c if dy == 4 else face_c)
            cv.hline(xl, 14, y, col)
            if xl - 1 >= 0 and dy in (1, 2, 3):
                cv.p(xl - 1, y, dark_c)
        # Crisp white destination lettering + landmark icon badge near post
        cv.rect(11, y0 + 1, 12, y0 + 2, badge_c)
        for tx in range(x_start + 3, 10):
            if tx % 2 == 1:
                cv.p(tx, y0 + 2, C("white", 6))
            else:
                cv.p(tx, y0 + 2, C("coolwhite", 4))

    # 1) Blade 1 (y=8..12, RIGHT to x=29): Heritage Royal Navy
    draw_blade_right(8, 29, C("navy", 5), C("navy", 2), C("navy", 0), C("yellow", 4))

    # 2) Blade 2 (y=14..18, LEFT to x=2): Park Forest Green
    draw_blade_left(14, 2, C("midori", 5), C("green", 2), C("green", 0), C("green", 5))

    # 3) Blade 3 (y=20..24, RIGHT to x=28): Historic District Burgundy
    draw_blade_right(20, 28, C("brick", 5), C("brick", 2), C("maple", 0), C("cream", 5))

    # 4) Blade 4 (y=26..30, LEFT to x=4): Riverfront Transit Teal
    draw_blade_left(26, 4, C("teal", 5), C("teal", 2), C("teal", 0), C("yellow", 5))

    # Small brass/ivory heritage district medallion on post below 4th blade (y=33..35)
    cv.rect(14, 33, 17, 35, C("cha", 2))
    cv.rect(15, 33, 16, 34, C("straw", 5))

    return cv.im


# ---------------------------------------------------------------------------
# Batch Manifest & 4x Labeled QA Sheet Renderer
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, str, int, int, str, Callable[[], Image.Image]]] = [
    ("mo2k-c13-plaza-sculpture", "현대 추상 조형물", 2, 3, "C", gen_plaza_sculpture),
    ("mo2k-c13-street-bench-mod", "목재·스틸 스트리트벤치", 3, 2, "A", gen_street_bench_mod),
    ("mo2k-c13-street-planter-b", "벤치 일체형 석재 화단", 4, 2, "A", gen_street_planter_b),
    ("mo2k-c13-tourist-map-st", "다국어 거리 관광안내도", 3, 3, "B", gen_tourist_map_st),
    ("mo2k-c13-drinking-fnt-st", "아리수 야외 음수대", 1, 2, "C", gen_drinking_fnt_st),
    ("mo2k-c13-smart-shelter-sm", "미세먼지 쉼터 유리부스", 4, 3, "A", gen_smart_shelter_sm),
    ("mo2k-c13-street-clock-mod", "만남의광장 디지털 시계탑", 2, 4, "A", gen_street_clock_mod),
    ("mo2k-c13-bike-repair-post", "자전거 정비·공기주입기둥", 1, 2, "C", gen_bike_repair_post),
    ("mo2k-c13-plaza-mist-pole", "쿨링포그 안개분사 기둥", 2, 3, "C", gen_plaza_mist_pole),
    ("mo2k-c13-wayfind-fingerp", "다방향 이정표 핑거포스트", 2, 3, "C", gen_wayfind_fingerp),
]


def build_preview_4x(saved: list[tuple[str, int, int, str, Path]]) -> None:
    cols = 5
    rows = 2
    cell_w = 292
    cell_h = 312
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)

    for idx, (item_id, tw, th, fcls, path) in enumerate(saved):
        c = idx % cols
        r = idx // cols
        x0 = c * cell_w
        y0 = r * cell_h

        # Card stage with subtle checkerboard so binary alpha & mist wisps read clearly
        sx0, sy0, sx1, sy1 = x0 + 8, y0 + 34, x0 + cell_w - 8, y0 + cell_h - 8
        draw.rectangle([sx0, sy0, sx1, sy1], fill=(42, 47, 60, 255), outline=(76, 86, 108, 255))
        for cy in range(sy0 + 1, sy1, 16):
            for cx in range(sx0 + 1, sx1, 16):
                if ((cx - sx0) // 16 + (cy - sy0) // 16) % 2 == 0:
                    draw.rectangle(
                        [cx, cy, min(cx + 15, sx1 - 1), min(cy + 15, sy1 - 1)],
                        fill=(48, 54, 68, 255),
                    )

        im = Image.open(path).convert("RGBA")
        w, h = im.size
        short_id = item_id.replace("mo2k-c13-", "")
        draw.text((x0 + 10, y0 + 6), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text(
            (x0 + 10, y0 + 19),
            f"{tw}x{th} ({w}x{h}px) | Class {fcls}",
            fill=(152, 174, 208, 255),
        )

        up = im.resize((w * 4, h * 4), Image.NEAREST)
        px = sx0 + ((sx1 - sx0) - up.width) // 2
        py = sy0 + ((sy1 - sy0) - up.height) // 2
        # Subtle 4x tile footprint outline
        draw.rectangle(
            [px - 1, py - 1, px + up.width, py + up.height],
            outline=(92, 108, 138, 255),
        )
        sheet.alpha_composite(up, (px, py))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    saved: list[tuple[str, int, int, str, Path]] = []
    for item_id, _ko, tw, th, fcls, fn in ITEMS:
        im = fn()
        assert im.size == (tw * 16, th * 16), f"{item_id}: expected {tw*16}x{th*16}, got {im.size}"
        out_path = PIECES_DIR / f"{item_id}.png"
        im.save(out_path)
        saved.append((item_id, tw, th, fcls, out_path))
    build_preview_4x(saved)
    print(f"Generated {len(saved)} sprites into {PIECES_DIR} and {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
