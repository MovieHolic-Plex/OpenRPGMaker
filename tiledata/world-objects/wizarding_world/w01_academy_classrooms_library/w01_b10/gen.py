#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wizarding World W01 batch w01_b10.

Slug: w01_academy_classrooms_library / Batch: w01_b10
Title: 마법 의식·결투장·봉인유물·마법진 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked RGBA, pv=0, av=0, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane 25-45% height, detailed front elevation,
             top-left daylight, soft bottom-right contact shadow; Class C decals flat on ground)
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
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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


def _seg_dist(px: float, py: float, x0: float, y0: float, x1: float, y1: float) -> float:
    vx, vy = x1 - x0, y1 - y0
    wx, wy = px - x0, py - y0
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px - x0, py - y0)
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = x0 + t * vx
    proj_y = y0 + t * vy
    return math.hypot(px - proj_x, py - proj_y)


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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        """Crisp 1px integer Bresenham line."""
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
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

    def seg_stroke(self, x0: float, y0: float, x1: float, y1: float, radius: float, col: RGBA) -> None:
        """Subpixel-accurate binary-alpha stroke around segment (x0,y0)-(x1,y1)."""
        pad = int(math.ceil(radius + 1.5))
        xmin = max(0, int(min(x0, x1)) - pad)
        xmax = min(self.w - 1, int(max(x0, x1)) + pad)
        ymin = max(0, int(min(y0, y1)) - pad)
        ymax = min(self.h - 1, int(max(y0, y1)) + pad)
        for y in range(ymin, ymax + 1):
            for x in range(xmin, xmax + 1):
                if _seg_dist(float(x), float(y), x0, y0, x1, y1) <= radius:
                    self.px(x, y, col)

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        """Filled integer polygon including crisp boundary edges."""
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        xmin, xmax = max(0, min(xs)), min(self.w - 1, max(xs))
        ymin, ymax = max(0, min(ys)), min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(ymin, ymax + 1):
            py = y + 0.01
            for x in range(xmin, xmax + 1):
                px_f = x + 0.01
                inside = False
                j = n - 1
                for i in range(n):
                    xi, yi = pts[i]
                    xj, yj = pts[j]
                    if ((yi > py) != (yj > py)) and (
                        px_f < (xj - xi) * (py - yi) / ((yj - yi) if (yj - yi) != 0 else 1e-9) + xi
                    ):
                        inside = not inside
                    j = i
                if inside:
                    self.px(x, y, col)
        for i in range(n):
            x0, y0 = pts[i]
            x1, y1 = pts[(i + 1) % n]
            self.line(x0, y0, x1, y1, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        """Draw ground contact shadow only where pixels are currently transparent."""
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. wz-w01-rit-duel-stage (4x2 = 64x32, Class A)
# Raised dark oak dueling platform bordered with brass studs and crimson velvet surface.
# ---------------------------------------------------------------------------
def make_rit_duel_stage() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mpl = R["maple"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 29, 62, 30, asp[0])
    c.hline(6, 61, 31, asp[1])
    c.vline(62, 22, 29, asp[0])

    # --- Left & Right Two-Step Mounting Stairs (x=1..5 and x=58..62) ---
    # Left stair block (upper step y=12..19, lower step y=19..28)
    c.rect(3, 12, 5, 28, dkw[0])
    c.rect(4, 13, 5, 15, ced[3])   # upper step 3/4 oak tread
    c.hline(4, 5, 14, mpl[3])      # crimson step runner strip
    c.rect(4, 16, 5, 19, wod[2])   # upper riser
    c.rect(1, 19, 5, 28, dkw[0])
    c.rect(2, 20, 5, 22, ced[4])   # lower step 3/4 oak tread
    c.hline(2, 4, 21, red[3])      # sunlit crimson carpet strip
    c.hline(2, 5, 22, ced[5])      # step nose highlight
    c.rect(2, 23, 5, 27, wod[2])   # lower riser
    c.vline(2, 23, 27, wod[3])

    # Right stair block (x=58..61)
    c.rect(58, 12, 60, 28, dkw[0])
    c.rect(58, 13, 59, 15, wod[4])
    c.hline(58, 59, 14, mpl[2])
    c.rect(58, 16, 59, 19, dkw[3])
    c.rect(58, 19, 61, 28, dkw[0])
    c.rect(58, 20, 60, 22, wod[4])
    c.hline(58, 60, 21, mpl[3])
    c.hline(58, 60, 22, ced[4])
    c.rect(58, 23, 60, 27, dkw[3])

    # --- Main Raised Dueling Dais Body (x=5..58, y=4..29) ---
    c.rect(5, 4, 58, 29, dkw[0])
    # Chamfer rear outer corners so stage has sculpted gothic silhouette
    c.px(5, 4, None)
    c.px(58, 4, None)

    # 1) 3/4 Top Plane (y=4..15 -> 12px deep walkable platform top, ~44% height!)
    c.hline(6, 57, 4, dkw[2])      # rear oak outline
    c.rect(6, 5, 57, 15, wod[4])   # warm polished oak border top
    c.hline(6, 57, 5, ced[4])      # sunlit rear oak rail top
    c.hline(6, 57, 14, wod[5])     # front oak rail top
    c.hline(6, 57, 15, ced[5])     # crisp front oak bullnose edge highlight!

    # Rear & Front Brass Dome Studs along the oak perimeter rails
    for sx in range(10, 55, 5):
        # Rear rail brass studs
        c.px(sx, 5, yel[5])
        c.px(sx + 1, 5, yel[3])
        # Front rail brass studs
        c.px(sx, 14, yel[5])
        c.px(sx + 1, 14, yel[3])
        c.px(sx, 15, org[3])

    # Plush Crimson Velvet Dueling Runway (x=8..55, y=6..13)
    c.rect(8, 6, 55, 13, mpl[3])
    c.hline(8, 55, 6, mpl[1])      # recessed oak-to-velvet seam shadow
    c.vline(8, 6, 13, mpl[1])
    c.rect(9, 7, 54, 10, red[2])   # top-left sunlit velvet sheen zone
    c.rect(10, 7, 38, 9, red[3])   # richer upper-left crimson velvet glow
    c.hline(9, 54, 13, mpl[2])     # deep plush velvet front edge
    # Subtle plush velvet nap clusters (2-3px strokes)
    for vx, vy, vc in [
        (14, 8, red[4]), (15, 8, red[4]), (22, 8, red[4]), (23, 8, red[3]),
        (36, 11, mpl[2]), (37, 11, mpl[2]), (44, 10, red[3]), (45, 10, red[3]),
    ]:
        c.px(vx, vy, vc)

    # Gold Gothic Embroidery & Duelist Marks on Crimson Velvet
    for gx in range(10, 54, 2):
        c.px(gx, 7, yel[3])
        c.px(gx, 12, org[3])
    # Center arcane dueling division line & diamond crest (x=30..33, y=7..12)
    c.vline(31, 7, 12, yel[4])
    c.vline(32, 7, 12, org[3])
    c.rect(30, 9, 33, 10, yel[4])
    c.px(31, 9, yel[5])
    # Left & Right Duelist Stance Runes (x=14..18 and x=45..49)
    c.frame(14, 8, 18, 11, yel[4])
    c.px(16, 9, yel[5])
    c.frame(45, 8, 49, 11, yel[4])
    c.px(47, 9, yel[5])

    # Four Corner Carved Oak Newel Finials with Brass Caps
    for nx in (5, 56):
        # Rear corner bollard cap (y=2..5)
        c.rect(nx, 2, nx + 2, 5, dkw[1])
        c.hline(nx, nx + 2, 2, yel[4])
        c.px(nx + 1, 2, yel[5])
        c.hline(nx, nx + 2, 3, yel[3])
        # Front corner bollard cap (y=13..16)
        c.rect(nx, 13, nx + 2, 16, dkw[1])
        c.hline(nx, nx + 2, 13, yel[5])
        c.hline(nx, nx + 2, 14, yel[3])

    # 2) Front Gothic Carved Oak Elevation (y=16..29 -> 14px tall)
    c.hline(6, 57, 16, wod[3])     # upper overhanging bullnose fascia
    c.hline(6, 57, 17, dkw[2])     # lower bullnose bevel
    for sx in range(10, 55, 6):
        c.px(sx, 16, yel[4])       # fascia brass studs
    c.hline(6, 57, 18, dkw[0])     # 1px deep overhang shadow under stage lip!

    # Recessed dark oak apron background (y=19..27)
    c.rect(6, 19, 57, 27, dkw[2])
    c.hline(6, 57, 27, wod[2])     # continuous bottom oak plinth rail
    c.hline(6, 57, 28, dkw[1])

    # 5 Carved Vertical Oak Pilasters dividing front into 4 gothic bays
    pilasters = [(5, 7), (18, 20), (31, 32), (43, 45), (56, 58)]
    for px0, px1 in pilasters:
        c.rect(px0, 17, px1, 29, dkw[0])
        c.vline(px0, 17, 28, wod[4])       # sunlit left pilaster edge
        if px1 - px0 >= 2:
            c.vline(px0 + 1, 17, 28, wod[3])
        c.vline(px1, 17, 28, dkw[1])       # shaded right pilaster edge
        c.hline(px0, px1, 27, ced[4])      # flared plinth foot highlight
        c.hline(px0, px1, 28, wod[2])

    # 4 Gothic Carved Arch Panels with Brass Rosettes inside bays
    bays = [(8, 17), (21, 30), (33, 42), (46, 55)]
    for bx0, bx1 in bays:
        c.frame(bx0 + 1, 19, bx1 - 1, 26, dkw[1])
        c.rect(bx0 + 2, 20, bx1 - 2, 25, dkw[3])
        c.hline(bx0 + 2, bx1 - 2, 20, wod[3])  # carved gothic arch lintel
        c.px(bx0 + 2, 21, dkw[1])
        c.px(bx1 - 2, 21, dkw[1])
        # Center brass rosette medallion
        mx = (bx0 + bx1) // 2
        c.rect(mx, 22, mx + 1, 23, yel[3])
        c.px(mx, 22, yel[5])

    return c


# ---------------------------------------------------------------------------
# 2. wz-w01-rit-rune-altar (3x2 = 48x32, Class A)
# Weathered rune-carved stone altar topped with glowing cyan crystals and wax candles.
# ---------------------------------------------------------------------------
def make_rit_rune_altar() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    con = R["concrete"]
    pav = R["pavement"]
    kaw = R["kawara"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    cre = R["cream"]
    yel = R["yellow"]
    org = R["orange"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(4, 29, 46, 30, asp[0])
    c.hline(6, 45, 31, asp[1])

    # --- Stepped Ancient Stone Plinth Base (x=2..45, y=25..29) ---
    c.rect(2, 25, 45, 29, pav[0])
    c.px(2, 25, None)
    c.px(45, 25, None)
    c.hline(3, 44, 25, con[4])     # 3/4 plinth step top
    c.hline(3, 44, 26, con[5])     # front step bevel highlight
    c.rect(3, 27, 44, 28, pav[2])  # plinth riser
    for jx in (14, 25, 35):
        c.vline(jx, 25, 28, pav[0])
        c.vline(jx + 1, 26, 28, con[3])
    # Creeping damp temple moss at stone footing
    for mx, my, mi in [
        (5, 28, 3), (6, 27, 4), (7, 28, 2), (15, 28, 3), (16, 27, 2),
        (33, 28, 2), (34, 27, 3), (41, 28, 3), (42, 27, 2),
    ]:
        c.px(mx, my, mos[mi])

    # --- Recessed Rune-Carved Stone Altar Body (x=5..42, y=15..25) ---
    c.rect(5, 15, 42, 25, pav[0])
    c.hline(6, 41, 15, kaw[0])     # deep slab overhang shadow
    c.rect(6, 16, 41, 24, pav[2])

    # 4 Carved granite colonnettes / pilasters
    for px0 in (5, 16, 29, 40):
        c.rect(px0, 16, px0 + 2, 24, pav[0])
        c.vline(px0, 16, 24, con[4])
        c.vline(px0 + 1, 16, 24, pav[3])
        c.vline(px0 + 2, 16, 24, pav[1])

    # 3 Sunken Slate Bays with Glowing Cyan Engraved Runes (y=17..24)
    # Left rune bay (x=9..15)
    c.rect(9, 17, 14, 23, kaw[1])
    for rx, ry, rc in [
        (11, 18, tel[5]), (12, 18, gls[5]), (10, 19, gls[5]), (11, 20, whi[6]),
        (12, 20, tel[4]), (13, 21, gls[5]), (11, 22, tel[4]), (10, 22, gls[4]),
    ]:
        c.px(rx, ry, rc)

    # Center grand altar rune bay (x=19..28)
    c.rect(19, 17, 28, 23, kaw[1])
    c.frame(21, 18, 26, 22, gls[4])
    c.hline(22, 25, 18, gls[6])
    c.hline(22, 25, 22, tel[4])
    c.vline(23, 17, 23, tel[5])
    c.vline(24, 17, 23, gls[6])
    c.rect(23, 19, 24, 21, whi[6])  # bright pulsing rune core

    # Right rune bay (x=32..39)
    c.rect(33, 17, 38, 23, kaw[1])
    for rx, ry, rc in [
        (35, 18, gls[6]), (36, 19, tel[5]), (34, 19, gls[4]), (35, 20, whi[6]),
        (36, 20, tel[5]), (37, 21, gls[5]), (35, 22, tel[4]), (36, 22, gls[4]),
    ]:
        c.px(rx, ry, rc)

    # --- Overhanging Weathered Monolithic Stone Mensa Slab (x=3..44, y=6..14) ---
    c.rect(3, 6, 44, 14, pav[0])
    # Ancient weathered corner chips & edge notches (non-rectangular!)
    c.px(3, 6, None)
    c.px(4, 6, None)
    c.px(44, 6, None)
    c.px(43, 6, None)
    c.px(3, 14, None)
    c.px(44, 14, None)

    # 3/4 Top Plane of Altar Slab (y=7..12 -> 6px deep stone mensa top)
    c.rect(4, 7, 43, 12, con[4])
    c.hline(5, 42, 7, con[3])      # rear stone bevel
    c.rect(6, 8, 41, 11, pav[4])   # sunken ritual mensa table surface
    c.hline(4, 43, 12, con[6])     # crisp sunlit front lip of stone slab!
    # Weathered cracks & cyan bounce glow on top stone plane
    c.px(15, 12, pav[2])           # chipped front lip notch
    c.px(15, 13, pav[1])
    c.px(33, 8, pav[2])
    c.px(34, 9, pav[2])

    # Inlaid glowing cyan ritual channel & sigil on top plane (x=15..32, y=8..11)
    c.hline(15, 32, 9, gls[3])
    c.hline(16, 31, 10, tel[4])
    c.rect(19, 8, 28, 11, gls[4])
    c.rect(20, 9, 27, 10, tel[5])

    # Front vertical edge of overhanging mensa slab (y=13..14)
    c.rect(4, 13, 43, 14, con[3])
    c.hline(4, 43, 14, pav[2])
    for rx in range(8, 41, 5):
        c.px(rx, 13, gls[5])       # tiny cyan edge runes along slab rim

    # --- Top Ritual Props: Glowing Cyan Crystal Cluster & Dripping Wax Candles ---
    # Center Faceted Cyan Mana Crystals atop dark bronze offering dish (x=19..28, y=2..10)
    c.hline(19, 28, 10, kaw[1])    # ritual dish base
    # Left-leaning cyan shard (x=20..22, y=5..9)
    c.poly([(20, 5), (22, 7), (22, 9), (20, 9)], gls[5])
    c.vline(20, 5, 8, gls[6])
    c.px(21, 8, tel[4])
    # Tall central cyan crystal prism (x=22..25, y=2..10)
    c.poly([(23, 2), (25, 5), (25, 10), (22, 10), (22, 5)], tel[4])
    c.vline(22, 5, 9, gls[6])
    c.vline(23, 3, 9, whi[6])      # brilliant crystal ridge highlight
    c.vline(25, 5, 9, gls[3])
    # Right-leaning cyan shard (x=26..28, y=4..9)
    c.poly([(27, 4), (28, 6), (27, 9), (25, 9)], gls[4])
    c.vline(26, 5, 8, tel[5])
    c.px(27, 4, whi[6])

    # Left Dripping Beeswax Candle Cluster (x=7..13, y=1..14)
    # Tall candle (x=7..9, y=4..10) + short candle (x=10..12, y=6..10)
    c.rect(7, 4, 9, 10, cre[5])
    c.vline(7, 4, 10, whi[6])
    c.vline(9, 5, 10, cre[3])
    # Flame 1
    c.px(8, 1, org[4])
    c.px(8, 2, yel[5])
    c.px(8, 3, whi[6])
    c.px(9, 2, org[3])
    # Short candle
    c.rect(10, 6, 12, 10, cre[4])
    c.vline(10, 6, 10, cre[6])
    # Flame 2
    c.px(11, 4, org[4])
    c.px(11, 5, yel[5])
    # Melted wax drips spilling over front slab edge (x=8..10, y=11..14)
    c.hline(7, 12, 10, cre[5])
    c.vline(9, 11, 14, cre[5])
    c.px(9, 12, whi[6])
    c.vline(10, 11, 13, cre[4])

    # Right Dripping Beeswax Candle Cluster (x=35..40, y=1..13)
    c.rect(37, 3, 39, 10, cre[5])
    c.vline(37, 3, 10, whi[6])
    c.vline(39, 4, 10, cre[3])
    c.px(38, 1, org[4])
    c.px(38, 2, yel[5])
    c.rect(35, 7, 36, 10, cre[4])
    c.px(35, 7, cre[6])
    c.px(35, 5, org[4])
    c.px(35, 6, yel[5])
    # Wax drip over front-right slab lip
    c.vline(38, 11, 13, cre[5])
    c.px(37, 11, cre[6])

    return c


# ---------------------------------------------------------------------------
# 3. wz-w01-rit-orb-pillar (2x3 = 32x48, Class A)
# Rune-etched granite pillar cradling a levitating luminous sapphire mana orb.
# ---------------------------------------------------------------------------
def make_rit_orb_pillar() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    con = R["concrete"]
    pav = R["pavement"]
    kaw = R["kawara"]
    blu = R["blue"]
    nav = R["navy"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    yel = R["yellow"]
    straw = R["straw"]
    asp = R["asphalt"]

    # Soft bottom-right contact shadow
    c.rect(6, 44, 28, 46, asp[0])
    c.hline(8, 27, 47, asp[1])

    # --- Stepped Octagonal Granite Plinth Base (x=4..27, y=38..45) ---
    c.rect(4, 41, 27, 45, pav[0])
    c.px(4, 41, None)
    c.px(27, 41, None)
    c.hline(5, 26, 41, con[4])     # 3/4 plinth step top
    c.hline(5, 26, 42, con[6])     # crisp front bevel
    c.rect(5, 43, 18, 44, con[3])  # sunlit left/front riser
    c.rect(19, 43, 26, 44, pav[2]) # shaded right riser

    # Upper octagonal plinth torus & bronze binding ring (x=6..25, y=37..41)
    c.rect(6, 38, 25, 41, pav[0])
    c.hline(7, 24, 38, con[5])
    c.rect(7, 39, 17, 40, con[4])
    c.rect(18, 39, 24, 40, pav[2])
    c.hline(8, 23, 37, straw[1])
    c.hline(9, 18, 37, yel[4])
    c.hline(19, 22, 37, straw[3])

    # --- Fluted Rune-Etched Granite Shaft (x=8..23, y=23..36) ---
    c.rect(8, 23, 23, 36, pav[0])
    # Left sunlit octagonal facet (x=9..11)
    c.rect(9, 23, 11, 36, con[5])
    c.vline(11, 23, 36, con[4])
    # Center front facet (x=12..19)
    c.rect(12, 23, 19, 36, con[3])
    # Right shaded octagonal facet (x=20..22)
    c.rect(20, 23, 22, 36, pav[2])
    c.vline(22, 23, 36, pav[1])
    # Under-capital shadow & bronze neck collar (y=23..24)
    c.hline(9, 22, 23, pav[0])
    c.hline(9, 18, 24, yel[4])
    c.hline(19, 22, 24, straw[2])

    # Sunken Central Rune Channel pulsing with sapphire-cyan mana (x=14..17, y=26..35)
    c.rect(14, 26, 17, 35, nav[1])
    for ry in (27, 30, 33):
        c.hline(14, 17, ry, blu[4])
        c.px(15, ry, gls[6])
        c.px(16, ry + 1, tel[5])
    c.px(15, 30, whi[6])

    # --- 3/4 Concave Cradle Capital & Curved Arcane Claw Prongs (x=5..26, y=14..23) ---
    # Flared stone capital bowl (x=6..25, y=18..22)
    c.poly([(6, 19), (25, 19), (23, 22), (8, 22)], pav[0])
    c.hline(7, 24, 20, con[4])
    c.hline(8, 17, 21, con[5])
    c.hline(18, 23, 21, pav[2])
    c.hline(8, 23, 22, pav[1])

    # 3/4 Concave Top Basin bathed in downward sapphire glow from levitating orb (y=17..19)
    c.ellipse(15.5, 18.5, 8.5, 2.2, pav[1])
    c.ellipse(15.5, 18.5, 7.2, 1.6, blu[2])
    c.ellipse(15.5, 18.5, 5.2, 1.1, gls[5])
    c.hline(13, 18, 18, gls[6])    # bright mana pool reflection right below orb!

    # Rear shorter stone-and-brass prongs (x=10..11 and x=20..21, y=14..17)
    c.vline(10, 15, 17, con[4])
    c.px(10, 14, yel[4])
    c.vline(21, 15, 17, pav[2])
    c.px(21, 14, straw[3])

    # Prominent Left & Right Curved Claw Prongs framing the air gap (x=5..8 and x=23..26, y=13..20)
    # Left prong
    c.poly([(5, 16), (6, 13), (8, 14), (8, 19), (6, 20)], pav[0])
    c.vline(6, 14, 19, con[5])
    c.px(7, 13, yel[5])            # brass claw tip catching orb light
    c.vline(7, 14, 17, gls[5])     # cyan inner rim light on prong!
    # Right prong
    c.poly([(26, 16), (25, 13), (23, 14), (23, 19), (25, 20)], pav[0])
    c.vline(24, 14, 17, gls[4])    # cyan inner rim light on right prong!
    c.vline(25, 14, 19, pav[2])
    c.px(24, 13, yel[4])

    # --- Levitating Luminous Sapphire Mana Orb (cx=15.5, cy=8.8, r=6.2 -> y=2..15) ---
    # Notice clean 2px mid-air levitation gap at y=15..16 above y=17 basin!
    cx, cy = 15.5, 8.5
    for y in range(2, 16):
        for x in range(8, 24):
            d = math.hypot(x - cx, y - cy)
            if d <= 6.2:
                if d > 5.2:
                    # Spherical outer contour: sapphire-indigo upper-right, glowing cyan lower rim
                    col = gls[4] if y >= 12 else (blu[2] if x < 15 else nav[1])
                elif d > 3.9:
                    col = blu[3]
                elif d > 2.4:
                    col = blu[4]
                else:
                    col = gls[5]
                c.px(x, y, col)

    # Swirling inner arcane vortex & top-left white-cyan specular crescent
    for sx, sy, sc in [
        (13, 5, gls[6]), (14, 5, gls[6]), (12, 6, gls[6]), (13, 6, whi[6]),
        (14, 6, whi[6]), (12, 7, gls[6]), (13, 7, whi[6]), (15, 7, gls[6]),
        (16, 8, tel[5]), (17, 9, tel[5]), (18, 10, tel[4]), (17, 11, gls[5]),
        (15, 12, gls[6]), (14, 12, tel[5]), (13, 11, blu[5]),
    ]:
        c.px(sx, sy, sc)

    # Orbiting mid-air mana motes
    for mx, my, mc in [
        (6, 7, gls[6]), (7, 11, tel[5]), (25, 6, blu[5]), (24, 11, gls[6]),
        (15, 1, gls[5]), (19, 2, blu[4]),
    ]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 4. wz-w01-rit-relic-case (2x2 = 32x32, Class A)
# Velvet-lined glass dome case on oak pedestal preserving an ancient golden amulet.
# ---------------------------------------------------------------------------
def make_rit_relic_case() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dkw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    mpl = R["maple"]
    red = R["red"]
    yel = R["yellow"]
    org = R["orange"]
    straw = R["straw"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(6, 29, 28, 30, asp[0])
    c.hline(8, 27, 31, asp[1])

    # --- Carved Dark-Oak Museum Pedestal (x=4..27, y=14..29) ---
    # Flared stepped base molding (x=4..27, y=26..29)
    c.rect(4, 26, 27, 29, dkw[0])
    c.px(4, 26, None)
    c.px(27, 26, None)
    c.hline(5, 18, 26, ced[4])
    c.hline(19, 26, 26, wod[3])
    c.rect(5, 27, 18, 28, wod[3])
    c.rect(19, 27, 26, 28, dkw[2])
    # Brass corner foot caps
    c.px(5, 28, yel[3])
    c.px(26, 28, straw[2])

    # Pedestal Front Cabinet Body (x=6..25, y=19..25)
    c.rect(6, 19, 25, 25, dkw[0])
    c.rect(7, 19, 9, 25, wod[4])       # sunlit left oak stile
    c.vline(7, 19, 25, ced[4])
    c.rect(10, 19, 21, 25, dkw[2])     # recessed mahogany panel
    c.frame(10, 20, 21, 24, dkw[1])
    c.rect(22, 19, 24, 25, dkw[2])     # shaded right oak stile
    # Polished brass curator plaque on front panel (x=12..19, y=21..23)
    c.rect(12, 21, 19, 23, straw[1])
    c.hline(13, 18, 22, yel[4])
    c.px(13, 22, yel[5])

    # 3/4 Octagonal Oak Top Table & Plush Crimson Velvet Cushion (x=5..26, y=14..18 -> 5px top plane)
    c.rect(5, 14, 26, 18, dkw[0])
    c.px(5, 14, None)
    c.px(26, 14, None)
    c.rect(6, 15, 25, 17, wod[4])
    c.hline(6, 20, 18, ced[5])         # crisp sunlit front oak bullnose
    c.hline(21, 25, 18, wod[3])

    # --- Arched Glass Bell-Jar Dome (x=7..24, y=2..17) ---
    # Brass finial knob at dome apex
    c.rect(15, 2, 16, 3, straw[2])
    c.px(15, 2, yel[5])

    # Fill bell-jar silhouette with deep cool glass interior so gold relic gleams inside
    for y in range(3, 17):
        if y < 9:
            # Smooth hemispherical dome curve from y=3..8
            ry_d = (9.0 - y) / 6.2
            half_w = int(round(8.5 * math.sqrt(max(0.0, 1.0 - ry_d * ry_d))))
            x0, x1 = 15 - half_w, 16 + half_w
        else:
            x0, x1 = 7, 24
        if x0 <= x1:
            c.hline(x0, x1, y, gls[1])
            # Glass rim outline (material-colored cool glass, left lit, right shaded)
            c.px(x0, y, gls[4] if y < 14 else gls[3])
            c.px(x1, y, gls[3] if y < 11 else gls[2])
            if x1 - x0 >= 3:
                c.px(x0 + 1, y, gls[2])
                c.px(x1 - 1, y, gls[2])

    # Plush Crimson Velvet Cushion & Brass Dome Seating Ring at Dome Base (y=14..17)
    c.ellipse(15.5, 15.6, 7.6, 2.0, mpl[2])
    c.ellipse(15.2, 15.4, 6.2, 1.4, red[3])
    c.hline(11, 17, 15, red[4])
    # Gleaming brass dome collar ring around glass base
    c.hline(8, 23, 17, yel[4])
    c.px(7, 16, yel[4])
    c.px(8, 16, yel[5])
    c.px(23, 16, straw[3])
    c.px(24, 16, straw[2])
    c.hline(19, 23, 17, straw[3])

    # Ancient Golden Sun-Serpent Amulet Suspended Inside Dome (x=11..20, y=8..15)
    # Fine gold chain draped across cushion & display bust
    for cx_p, cy_p in [(12, 14), (11, 13), (12, 11), (19, 11), (20, 13), (19, 14), (14, 15), (17, 15)]:
        c.px(cx_p, cy_p, yel[3])
    # Golden winged sun medallion (x=13..18, y=9..14)
    c.rect(13, 9, 18, 13, org[3])
    c.rect(14, 8, 17, 14, yel[4])
    c.px(12, 10, yel[5])           # left golden wing tip
    c.px(19, 10, yel[4])           # right golden wing tip
    c.px(14, 9, yel[5])
    c.px(15, 9, whi[6])            # bright gold glint
    # Glowing emerald-cyan sacred gem set in center of amulet!
    c.rect(15, 10, 16, 12, tel[4])
    c.px(15, 10, tel[5])
    c.px(15, 11, whi[6])

    # Sweeping Top-Left Curved Specular Glass Dome Reflections (drawn OVER interior!)
    for gx, gy, gc in [
        (12, 4, gls[6]), (11, 5, whi[6]), (10, 6, whi[6]), (9, 7, whi[6]),
        (9, 8, gls[6]), (9, 9, gls[6]), (9, 10, gls[5]), (9, 11, gls[5]),
        (9, 12, gls[4]), (11, 7, gls[5]), (10, 8, gls[5]),
        # Subtle right-side secondary glass rim caustic
        (22, 11, gls[4]), (22, 12, gls[5]), (22, 13, gls[5]), (21, 14, gls[4]),
    ]:
        c.px(gx, gy, gc)

    return c


# ---------------------------------------------------------------------------
# 5. wz-w01-rit-grimoire-p (2x2 = 32x32, Class A)
# Octagonal arcane pedestal with an open levitating spellbook surrounded by glowing motes.
# ---------------------------------------------------------------------------
def make_rit_grimoire_p() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    con = R["concrete"]
    pav = R["pavement"]
    ink = R["ink"]
    mpl = R["maple"]
    red = R["red"]
    cre = R["cream"]
    whi = R["white"]
    yel = R["yellow"]
    org = R["orange"]
    straw = R["straw"]
    gls = R["glass"]
    tel = R["teal"]
    pnk = R["pink"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(6, 29, 28, 30, asp[0])
    c.hline(8, 27, 31, asp[1])

    # --- Octagonal Arcane Stone & Brass Pedestal (x=4..27, y=14..29) ---
    # Stepped octagonal plinth base (x=4..27, y=26..29)
    c.rect(4, 26, 27, 29, pav[0])
    c.px(4, 26, None)
    c.px(27, 26, None)
    c.hline(5, 18, 26, con[5])
    c.hline(19, 26, 26, con[3])
    c.rect(5, 27, 17, 28, con[3])
    c.rect(18, 27, 26, 28, pav[2])

    # Octagonal column shaft (x=8..23, y=20..25) — 3 distinct octagonal faces
    c.rect(8, 20, 23, 25, pav[0])
    c.rect(9, 20, 12, 25, con[5])      # sunlit left face
    c.rect(13, 20, 18, 25, con[3])     # center front face
    c.rect(19, 20, 22, 25, pav[2])     # shaded right face
    c.hline(9, 22, 20, pav[1])         # under-table overhang shadow
    # Glowing vertical rune inlaid on front octagonal facet
    c.rect(15, 21, 16, 24, ink[1])
    c.vline(15, 21, 24, gls[5])
    c.px(16, 22, yel[4])

    # 3/4 Octagonal Pedestal Top Table (x=5..26, y=14..19 -> 6px deep octagonal top!)
    c.poly([(7, 14), (24, 14), (26, 16), (26, 18), (24, 19), (7, 19), (5, 18), (5, 16)], pav[0])
    c.poly([(8, 15), (23, 15), (25, 16), (25, 17), (23, 18), (8, 18), (6, 17), (6, 16)], con[4])
    # Golden inlaid arcane ring & levitation glow pool beneath book
    c.ellipse(15.5, 16.5, 6.5, 1.5, yel[3])
    c.ellipse(15.5, 16.5, 4.8, 1.0, ink[2])   # soft levitation shadow directly under floating tome
    c.hline(13, 18, 16, gls[4])
    c.hline(7, 18, 18, con[6])                # bright sunlit front octagonal lip
    c.hline(19, 24, 18, straw[3])

    # Two small ritual wax candles on pedestal corners (left x=6..7, right x=24..25)
    # Left front-corner candle
    c.rect(6, 13, 7, 16, cre[5])
    c.px(6, 13, whi[6])
    c.px(6, 11, org[4])
    c.px(6, 12, yel[5])
    # Right rear-corner candle
    c.rect(24, 12, 25, 15, cre[4])
    c.px(24, 12, cre[6])
    c.px(24, 10, org[4])
    c.px(24, 11, yel[5])

    # --- Open Levitating Grimoire (x=5..26, y=2..13 -> clean air gap above pedestal!) ---
    # Dangling crimson silk bookmark ribbon hanging in mid-air (x=14..15, y=11..13)
    c.px(15, 11, mpl[3])
    c.px(15, 12, red[3])
    c.px(14, 13, red[4])

    # Heavy dark-crimson & brass-clasped leather book boards underneath open pages (y=8..11)
    c.rect(5, 8, 14, 10, mpl[0])
    c.rect(17, 8, 26, 10, mpl[0])
    c.rect(14, 9, 17, 11, mpl[1])      # central spine drop
    c.hline(6, 13, 10, mpl[2])
    c.hline(18, 25, 10, mpl[1])
    # Gleaming brass corner clasps on book cover
    c.rect(5, 9, 6, 10, yel[4])
    c.px(5, 9, yel[5])
    c.rect(25, 9, 26, 10, yel[3])

    # Open Curved Double-Page Parchment Spread in 3/4 View (x=6..25, y=3..9)
    # Left page arch (x=6..15, y=3..9) + Right page arch (x=16..25, y=3..9)
    c.rect(6, 4, 25, 9, ink[1])
    c.rect(7, 3, 14, 8, cre[5])        # left arched page
    c.rect(17, 3, 24, 8, cre[5])       # right arched page
    c.vline(15, 4, 9, cre[3])          # center spine gutter left
    c.vline(16, 4, 9, cre[2])          # center spine gutter right
    # Multi-page fore-edge thickness at bottom & sides
    c.hline(7, 14, 9, cre[3])
    c.hline(17, 24, 9, cre[3])
    c.vline(6, 5, 8, cre[4])
    c.vline(25, 5, 8, cre[2])
    # Top-left bright parchment highlights
    c.hline(8, 13, 3, whi[6])
    c.hline(18, 22, 3, cre[6])

    # Miniature Arcane Text & Glowing Cyan/Gold Sigil on Open Pages
    # Left page: dark spell lines + illuminated gold initial
    c.rect(8, 4, 9, 5, red[3])
    c.px(8, 4, yel[5])
    c.hline(11, 13, 5, ink[2])
    c.hline(8, 13, 7, ink[2])
    # Right page: glowing cyan & gold summoning circle lifting off parchment!
    c.rect(19, 4, 22, 7, gls[4])
    c.px(20, 5, whi[6])
    c.px(21, 5, gls[6])
    c.px(20, 6, tel[5])
    c.px(21, 6, yel[4])
    # Rising cyan magic wisp above open right page
    c.px(20, 2, gls[6])
    c.px(21, 1, tel[5])

    # Orbiting Glowing Arcane Motes surrounding the levitating grimoire
    for mx, my, mc in [
        (3, 6, gls[6]), (4, 3, yel[5]), (11, 1, whi[6]), (16, 2, pnk[4]),
        (27, 4, yel[5]), (28, 7, gls[6]), (10, 12, tel[5]), (22, 12, gls[5]),
    ]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 6. wz-w01-rit-ward-stone (2x3 = 32x48, Class A)
# Tall chiseled obelisk pulsing with cool cyan protective ward engravings.
# ---------------------------------------------------------------------------
def make_rit_ward_stone() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    con = R["concrete"]
    pav = R["pavement"]
    kaw = R["kawara"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    mos = R["moss"]
    asp = R["asphalt"]

    # Soft bottom-right ground contact shadow
    c.rect(5, 44, 29, 46, asp[0])
    c.hline(7, 28, 47, asp[1])

    # --- Heavy Two-Tier Chiseled Flagstone Plinth (x=3..28, y=37..45) ---
    # Lower wide plinth step (x=3..28, y=41..45)
    c.poly([(5, 41), (26, 41), (28, 42), (28, 45), (3, 45), (3, 42)], pav[0])
    c.hline(5, 20, 41, con[4])
    c.hline(21, 26, 41, pav[3])
    c.hline(4, 20, 42, con[5])         # 3/4 plinth front lip
    c.hline(21, 27, 42, pav[3])
    c.rect(4, 43, 20, 44, pav[3])      # front plinth face
    c.rect(21, 43, 27, 44, pav[1])     # shaded right 3D plinth face
    # Stone joints & moss tufts
    c.vline(13, 42, 44, pav[1])
    for mx, my, mi in [(5, 44, 3), (6, 43, 4), (7, 44, 2), (25, 44, 2), (26, 44, 3)]:
        c.px(mx, my, mos[mi])

    # Upper socket plinth block (x=5..26, y=37..41)
    c.poly([(7, 37), (24, 37), (26, 38), (26, 41), (5, 41), (5, 38)], pav[0])
    c.hline(7, 19, 37, con[4])
    c.hline(6, 19, 38, con[5])
    c.hline(20, 25, 38, pav[2])
    c.rect(6, 39, 19, 40, pav[3])
    c.rect(20, 39, 25, 40, pav[1])
    # Small glowing cyan ward ticks on socket base
    for wx in (9, 13, 17):
        c.px(wx, 39, gls[5])

    # --- Tall Chiseled Monolithic Obelisk (x=7..24, y=2..37) ---
    # 1) 3/4 Pyramidal Apex (y=2..12 -> 11px tall visible 3D pyramidion!)
    # Outer dark stone pyramid silhouette
    c.poly([(15, 2), (16, 2), (23, 12), (8, 12)], pav[0])
    # Sunlit front-left pyramid slope (x=9..19 at base y=12, converging to (15, 3))
    c.poly([(15, 3), (19, 12), (9, 12)], con[5])
    c.line(15, 3, 9, 12, con[6])       # bright sunlit left pyramid ridge!
    # Shaded right 3D pyramid slope (converging from (16, 3) to x=20..22 at y=12)
    c.poly([(16, 3), (22, 12), (19, 12)], pav[2])
    c.line(15, 3, 19, 12, con[4])      # front-right ridge dividing front & side slopes!
    # Crisp pyramid shoulder bevel at y=12..13
    c.hline(9, 19, 12, con[6])
    c.hline(20, 22, 12, pav[3])

    # Etched glowing cyan ward eye diamond on front pyramid slope (x=13..16, y=7..10)
    c.px(14, 7, gls[5])
    c.hline(13, 15, 8, tel[5])
    c.px(14, 8, whi[6])
    c.hline(13, 15, 9, gls[6])
    c.px(14, 10, tel[4])

    # 2) Tapered 3-Plane Chiseled Obelisk Shaft (y=13..36)
    for y in range(13, 37):
        # Subtle monumental taper: wider towards base
        lx = 8 if y < 25 else 7
        rx = 23 if y < 25 else 24
        c.px(lx, y, pav[0])
        c.px(rx, y, pav[0])
        # Left sunlit 2px chiseled bevel
        c.px(lx + 1, y, con[5])
        c.px(lx + 2, y, con[4])
        # Wide chiseled front face (up to x=19)
        c.hline(lx + 3, 19, y, pav[4] if y < 22 else pav[3])
        # Front-right vertical arris ridge at x=19
        c.px(19, y, con[4] if y < 24 else pav[4])
        # Shaded right 3D side wall (x=20..rx-1)
        c.hline(20, rx - 1, y, pav[2] if y < 24 else pav[1])

    # Asymmetric ancient battle/weathering chips notched out of stone edges!
    c.px(8, 18, None)
    c.px(9, 18, pav[0])
    c.px(9, 19, con[3])
    c.px(24, 27, None)
    c.px(23, 27, pav[0])
    c.px(23, 28, pav[0])
    # Subtle horizontal chiseled stone cracks
    c.hline(10, 12, 24, pav[2])
    c.hline(20, 22, 21, pav[0])

    # 3) Pulsing Cool Cyan Protective Ward Glyph Circuit along Front Face (x=11..18, y=14..35)
    # Recessed dark arcane rune channel halo
    c.rect(13, 14, 16, 35, kaw[1])
    c.rect(11, 16, 18, 18, kaw[1])     # upper ward crossbar groove
    c.rect(11, 22, 18, 27, kaw[1])     # center hexagonal ward shield groove
    c.rect(12, 31, 17, 33, kaw[1])     # lower anchor crossbar groove

    # Soft cyan stone-bevel bounce glow around channels
    for gy in (15, 21, 28, 34):
        c.px(12, gy, gls[4])
        c.px(17, gy, gls[3])

    # Luminous cyan-white protective ward lines
    c.vline(14, 14, 34, tel[5])
    c.vline(15, 14, 34, gls[5])
    # Upper winged ward crest (y=16..18)
    c.hline(12, 17, 17, gls[6])
    c.px(11, 16, tel[5])
    c.px(18, 16, tel[4])
    c.px(14, 17, whi[6])
    # Central hexagonal ward shield sigil (y=22..27)
    c.frame(12, 23, 17, 26, gls[6])
    c.rect(14, 24, 15, 25, whi[6])     # intense pulsing white-cyan ward heart!
    c.px(12, 23, tel[4])
    c.px(17, 26, tel[4])
    # Lower anchor rune (y=31..34)
    c.hline(12, 17, 32, tel[5])
    c.px(14, 32, whi[6])
    c.px(15, 34, gls[6])

    # Glowing side ward ticks on shaded right obelisk face
    for sy in (17, 24, 31):
        c.px(21, sy, gls[4])
        c.px(21, sy + 1, tel[3])

    return c


# ---------------------------------------------------------------------------
# 7. wz-w01-rit-brazier-bl (2x2 = 32x32, Class A)
# Ornate bronze tripod brazier burning with bright mystical cyan-blue flames.
# ---------------------------------------------------------------------------
def make_rit_brazier_bl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    straw = R["straw"]
    cha = R["cha"]
    yel = R["yellow"]
    blu = R["blue"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]
    asp = R["asphalt"]

    # Soft contact shadow beneath tripod legs & bowl
    c.ellipse(16.0, 28.5, 10.5, 2.0, asp[0])
    c.hline(8, 24, 30, asp[1])

    # --- Ornate Bronze Tripod Legs & Stretcher Ring (y=19..29) ---
    # Rear-center third leg (visible behind stretcher for genuine 3D tripod stance)
    c.rect(14, 20, 17, 27, straw[0])
    c.vline(15, 21, 26, straw[2])
    c.vline(16, 21, 26, cha[2])

    # Decorative bronze stretcher ring uniting the 3 legs (x=8..23, y=24..25)
    c.hline(8, 23, 24, straw[3])
    c.hline(8, 23, 25, straw[1])
    c.hline(11, 18, 24, yel[3])

    # Front-Left Scrolled Bronze Claw Leg (x=4..9, y=19..29)
    c.poly([(7, 19), (9, 20), (7, 28), (4, 29), (4, 27), (6, 22)], straw[0])
    c.line(7, 20, 5, 28, yel[4])       # sunlit bronze leg spine
    c.line(8, 20, 6, 28, straw[3])
    c.px(5, 21, yel[5])                # scrolled knee volute glint
    c.hline(4, 6, 28, yel[3])          # bronze lion-paw foot

    # Front-Right Scrolled Bronze Claw Leg (x=22..27, y=19..29)
    c.poly([(24, 19), (22, 20), (24, 28), (27, 29), (27, 27), (25, 22)], straw[0])
    c.line(24, 20, 26, 28, straw[3])
    c.line(23, 20, 25, 28, cha[2])
    c.px(26, 21, straw[4])
    c.hline(25, 27, 28, straw[3])

    # --- Ornate Gadrooned Bronze Fire-Bowl (x=3..28, y=12..20) ---
    # Left & Right Bronze Lion-Ring Side Handles (x=2..4 and x=27..29, y=15..18)
    c.frame(2, 15, 4, 18, straw[1])
    c.px(2, 16, yel[4])
    c.px(3, 15, yel[4])
    c.frame(27, 15, 29, 18, straw[0])
    c.px(29, 16, straw[3])
    c.px(28, 15, straw[3])

    # Sculpted Bronze Bowl Belly (x=5..26, y=13..20)
    c.ellipse(15.5, 16.5, 10.6, 4.2, straw[0])
    c.ellipse(15.5, 16.2, 9.6, 3.4, cha[3])
    # Ribbed bronze gadrooning & cyan firelight glowing through pierced bowl vents!
    for gx in (9, 12, 15, 18, 21):
        c.vline(gx, 16, 19, straw[4] if gx < 17 else straw[2])
    for vx in (10, 14, 17, 20):
        c.px(vx, 17, tel[5])           # pierced vent glowing bright cyan!
        c.px(vx, 18, gls[4])

    # 3/4 Elliptical Bronze Rim & Glowing Cyan Ember Bed (x=5..26, y=12..16 -> 5px top opening)
    c.ellipse(15.5, 14.0, 10.5, 2.5, straw[1])
    c.ellipse(15.5, 14.0, 9.5, 1.9, yel[3])
    # Cyan fire-bed inside bowl
    c.ellipse(15.5, 14.0, 8.2, 1.4, blu[2])
    c.ellipse(15.5, 14.0, 6.8, 1.0, tel[5])
    # Crisp front bronze rim lip (y=16) catching top-left sun & cyan firelight
    c.hline(7, 17, 16, yel[5])
    c.hline(18, 24, 16, straw[4])

    # --- Roaring Multi-Tongued Mystical Cyan-Blue Flames (x=7..24, y=1..14) ---
    # 1) Outer deep sapphire-blue flame tongues (3 distinct asymmetric licks!)
    # Left tongue peaking at (10, 5)
    c.poly([(8, 13), (8, 9), (10, 5), (12, 9), (12, 14)], blu[2])
    # Dominant central swirling spire peaking at (15, 2)
    c.poly([(11, 14), (11, 8), (14, 4), (15, 2), (17, 5), (19, 9), (19, 14)], blu[3])
    # Right curling tongue peaking at (21, 4)
    c.poly([(18, 14), (19, 8), (21, 4), (23, 8), (22, 13)], blu[2])

    # 2) Vibrant cyan-teal mid-flame tongues
    c.poly([(9, 13), (10, 7), (12, 10), (12, 14)], gls[5])
    c.poly([(12, 14), (13, 7), (15, 4), (17, 7), (18, 14)], tel[4])
    c.poly([(18, 13), (20, 7), (21, 10), (21, 13)], tel[4])

    # 3) Inner luminous ice-cyan & white-hot arcane fire core
    c.poly([(11, 14), (14, 7), (16, 6), (17, 10), (19, 14)], gls[6])
    c.poly([(13, 14), (14, 10), (15, 8), (16, 10), (17, 14)], whi[6])
    c.px(10, 11, gls[6])
    c.px(20, 11, gls[6])

    # Detached rising arcane flame sparks
    for sx, sy, sc in [
        (13, 1, gls[5]), (16, 1, blu[4]), (9, 3, blu[4]),
        (22, 2, gls[5]), (24, 6, blu[3]), (7, 7, blu[3]),
    ]:
        c.px(sx, sy, sc)

    return c


# ---------------------------------------------------------------------------
# 8. wz-w01-rit-crystal-cl (2x2 = 32x32, Class A)
# Cluster of faceted violet and cyan mana crystals sprouting from dark basalt stone.
# ---------------------------------------------------------------------------
def make_rit_crystal_cl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    kur = R["kuro"]
    ink = R["ink"]
    nav = R["navy"]
    pnk = R["pink"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]

    # Soft bottom-right ground contact shadow
    c.ellipse(16.5, 28.5, 12.0, 2.2, asp[0])
    c.hline(7, 27, 30, asp[1])

    # --- Craggy Stepped 3/4 Dark Basalt Rock Matrix (x=3..28, y=20..29) ---
    c.poly([(3, 24), (6, 20), (25, 20), (28, 24), (27, 28), (19, 29), (9, 29), (4, 27)], kur[0])
    # 3/4 fractured flat basalt column tops catching crystal bounce light (y=20..24)
    c.rect(5, 21, 10, 23, asp[3])
    c.hline(6, 9, 22, nav[3])          # violet bounce light on left basalt shelf
    c.rect(21, 21, 26, 24, kur[3])
    c.hline(22, 25, 22, gls[3])        # cyan bounce light on right basalt shelf
    # Craggy vertical front basalt faces (y=24..28)
    c.rect(5, 24, 12, 27, kur[2])
    c.rect(13, 25, 20, 28, asp[1])
    c.rect(21, 25, 26, 27, kur[1])
    c.hline(6, 11, 24, asp[4])         # crisp rock ledge highlight

    # --- 1) Rear-Left Outward-Tilted Violet Amethyst Prism (x=3..11, y=9..23) ---
    c.poly([(4, 10), (7, 9), (11, 19), (11, 23), (7, 23), (3, 13)], ink[0])
    # Sunlit upper-left prism facet
    c.poly([(5, 10), (7, 10), (10, 21), (8, 22), (4, 13)], pnk[4])
    # Shaded lower-right prism facet
    c.poly([(7, 10), (10, 19), (10, 22), (8, 22)], pnk[2])
    c.line(5, 10, 8, 21, pnk[5])
    c.px(5, 10, whi[6])

    # --- 2) Rear-Right Tall Faceted Violet Amethyst Spire (x=16..23, y=4..24) ---
    c.poly([(19, 4), (20, 4), (23, 8), (23, 23), (17, 23), (17, 8)], ink[0])
    # 3/4 Pyramidal crystal termination (y=5..8)
    c.poly([(19, 5), (20, 8), (18, 8)], pnk[5])
    c.poly([(20, 5), (22, 8), (20, 8)], pnk[3])
    # Left sunlit vertical facet & right deep-amethyst vertical facet
    c.rect(18, 9, 20, 22, pnk[4])
    c.rect(21, 9, 22, 22, pnk[1])
    c.vline(21, 9, 17, pnk[2])
    c.vline(20, 6, 21, pnk[5])         # razor-sharp central crystal ridge
    c.px(19, 5, whi[6])
    c.px(20, 8, whi[6])

    # --- 3) Right Outward-Leaning Cyan Mana Prism (x=21..29, y=11..25) ---
    c.poly([(27, 11), (29, 13), (25, 24), (21, 24), (21, 20), (25, 12)], tel[0])
    # Upper-left lit cyan facet
    c.poly([(27, 12), (25, 13), (22, 21), (23, 23), (27, 14)], gls[6])
    # Lower-right shaded teal facet
    c.poly([(28, 13), (25, 23), (23, 23), (27, 14)], tel[3])
    c.px(27, 12, whi[6])

    # --- 4) Dominant Central Towering Cyan Mana Spire (x=10..17, y=2..25) ---
    c.poly([(13, 2), (14, 2), (17, 7), (17, 24), (10, 24), (10, 7)], tel[0])
    # 3/4 Hexagonal pointed tip facets (y=3..7)
    c.poly([(13, 3), (14, 7), (11, 7)], whi[6])
    c.poly([(14, 3), (16, 7), (14, 7)], gls[5])
    # Sunlit left vertical prism plane (x=11..13) & mid-cyan right prism plane (x=14..16)
    c.rect(11, 8, 13, 23, gls[6])
    c.vline(11, 14, 23, tel[5])
    c.rect(14, 8, 16, 23, tel[4])
    c.vline(16, 10, 23, gls[3])
    # Brilliant white-cyan specular ridge along x=13
    c.vline(13, 4, 18, whi[6])

    # --- 5) Foreground Overlapping Short Stout Violet & Cyan Buds (y=15..28) ---
    # Front-center stout violet shard overlapping base of main cyan spire (x=14..20, y=15..27)
    c.poly([(17, 15), (20, 18), (20, 27), (14, 27), (14, 18)], ink[0])
    c.poly([(17, 16), (17, 26), (15, 26), (15, 18)], pnk[4])
    c.poly([(17, 16), (19, 18), (19, 26), (17, 26)], nav[3])
    c.vline(17, 16, 25, pnk[5])
    c.px(17, 16, whi[6])

    # Front-left small cyan crystal sprout (x=7..11, y=18..27)
    c.poly([(9, 18), (11, 20), (11, 27), (7, 27), (7, 21)], tel[0])
    c.vline(8, 20, 26, gls[6])
    c.px(9, 19, whi[6])
    c.vline(9, 20, 26, tel[5])
    c.vline(10, 21, 26, tel[3])

    # Floating luminous mana sparkles
    c.px(9, 5, gls[6])
    c.px(14, 1, whi[6])
    c.px(25, 7, pnk[5])

    return c


# ---------------------------------------------------------------------------
# 9. wz-w01-rit-circle-lg (3x3 = 48x48, Class C, decal=true)
# Walkable glowing pale-cyan arcane summoning circle inscribed on stone.
# ---------------------------------------------------------------------------
def make_rit_circle_lg() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    til = R["tile"]
    gls = R["glass"]
    tel = R["teal"]
    whi = R["white"]

    cx, cy = 23.5, 23.5
    r_hex = 16.8

    # Compute exact equilateral hexagram vertices (2 interlocking triangles)
    up_pts: list[tuple[float, float]] = []
    dn_pts: list[tuple[float, float]] = []
    for k in range(3):
        a_up = math.radians(-90.0 + k * 120.0)
        a_dn = math.radians(90.0 + k * 120.0)
        up_pts.append((cx + r_hex * math.cos(a_up), cy + r_hex * math.sin(a_up)))
        dn_pts.append((cx + r_hex * math.cos(a_dn), cy + r_hex * math.sin(a_dn)))

    hex_edges = [
        (up_pts[0], up_pts[1]), (up_pts[1], up_pts[2]), (up_pts[2], up_pts[0]),
        (dn_pts[0], dn_pts[1]), (dn_pts[1], dn_pts[2]), (dn_pts[2], dn_pts[0]),
    ]

    # --- Pass 1: Etched Stone Groove Halo (flat walkable chiseled stone inlay, zero drop shadow) ---
    for y in range(48):
        for x in range(48):
            d = math.hypot(x - cx, y - cy)
            if 16.2 <= d <= 22.4:
                c.px(x, y, til[0])
            if 16.8 <= d <= 21.8:
                c.px(x, y, gls[1])
            if 6.2 <= d <= 8.8 or d <= 4.3:
                c.px(x, y, gls[1])

    for (x0, y0), (x1, y1) in hex_edges:
        c.seg_stroke(x0, y0, x1, y1, 1.65, gls[1])

    # Subtle radial arcane ley-grooves connecting inner sanctum to outer ring
    for k in range(6):
        ang = math.radians(k * 60.0)
        c.seg_stroke(
            cx + 4.0 * math.cos(ang),
            cy + 4.0 * math.sin(ang),
            cx + 16.8 * math.cos(ang),
            cy + 16.8 * math.sin(ang),
            0.75,
            gls[2],
        )

    # --- Pass 2: Soft Pale-Cyan Rune Glow Bed ---
    for y in range(48):
        for x in range(48):
            d = math.hypot(x - cx, y - cy)
            if 20.4 <= d <= 21.8 or 16.9 <= d <= 18.2 or 6.8 <= d <= 8.2:
                c.px(x, y, gls[3])

    for (x0, y0), (x1, y1) in hex_edges:
        c.seg_stroke(x0, y0, x1, y1, 1.08, gls[3])

    # --- Pass 3: Crisp Glowing Pale-Cyan Circles & Interlocking Hexagram ---
    for y in range(48):
        for x in range(48):
            d = math.hypot(x - cx, y - cy)
            # Outer boundary ring (r ~ 21.1)
            if 20.7 <= d <= 21.5:
                c.px(x, y, gls[6] if 20.9 <= d <= 21.3 else gls[5])
            # Inner rune-band ring (r ~ 17.5)
            elif 17.1 <= d <= 17.9:
                c.px(x, y, tel[5] if 17.3 <= d <= 17.7 else gls[5])
            # Inner sanctum ring (r ~ 7.5)
            elif 7.1 <= d <= 7.9:
                c.px(x, y, gls[6])

    for (x0, y0), (x1, y1) in hex_edges:
        c.seg_stroke(x0, y0, x1, y1, 0.58, gls[6])

    # --- Pass 4: 12 Outer-Band Arcane Runes, 6 Vertex Medallions & Central Core ---
    # 12 arcane rune glyphs evenly spaced around r = 19.3
    for k in range(12):
        ang = math.radians(k * 30.0)
        rx = int(round(cx + 19.3 * math.cos(ang)))
        ry = int(round(cy + 19.3 * math.sin(ang)))
        c.px(rx, ry, gls[6])
        # Tiny tangential/radial glyph strokes
        tx = int(round(cx + 19.3 * math.cos(ang + 0.08)))
        ty = int(round(cy + 19.3 * math.sin(ang + 0.08)))
        c.px(tx, ty, tel[5])
        if k % 3 == 0:
            c.px(rx, ry, whi[6])

    # 6 Hexagram Vertex Satellite Rune Medallions
    for vx, vy in up_pts + dn_pts:
        for y in range(max(0, int(vy) - 3), min(48, int(vy) + 4)):
            for x in range(max(0, int(vx) - 3), min(48, int(vx) + 4)):
                dn = math.hypot(x - vx, y - vy)
                if dn <= 2.1:
                    c.px(x, y, gls[3])
                if dn <= 1.45:
                    c.px(x, y, gls[6])
                if dn <= 0.72:
                    c.px(x, y, whi[6])

    # 6 Inner Hexagram Intersection Sparks (r = r_hex / sqrt(3) ~ 9.7)
    r_cross = r_hex / math.sqrt(3.0)
    for k in range(6):
        ang = math.radians(k * 60.0)
        ix = int(round(cx + r_cross * math.cos(ang)))
        iy = int(round(cy + r_cross * math.sin(ang)))
        c.px(ix, iy, whi[6])

    # Central 4-Pointed Arcane Crest inside Sanctum Ring
    for y in range(19, 29):
        for x in range(19, 29):
            md = abs(x - cx) + abs(y - cy)
            if md <= 3.6:
                c.px(x, y, tel[4])
            if md <= 2.4:
                c.px(x, y, gls[6])
            if md <= 1.2:
                c.px(x, y, whi[6])

    return c


# ---------------------------------------------------------------------------
# 10. wz-w01-rit-scorch-dc (2x2 = 32x32, Class C, decal=true)
# Walkable blast scorch mark decal with faint amber ember sparks.
# ---------------------------------------------------------------------------
def make_rit_scorch_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    asp = R["asphalt"]
    pav = R["pavement"]
    kur = R["kuro"]
    dkw = R["darkwood"]
    mpl = R["maple"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]

    cx, cy = 15.5, 16.0

    # Asymmetric directional spell-clash radial soot rays (angle_deg, length, width)
    rays = [
        (12, 13.8, 1.5),
        (42, 11.2, 1.3),
        (74, 13.0, 1.4),
        (108, 10.5, 1.2),
        (142, 14.2, 1.6),
        (176, 11.8, 1.3),
        (208, 13.4, 1.5),
        (242, 10.2, 1.2),
        (275, 12.8, 1.4),
        (312, 14.0, 1.6),
        (344, 10.8, 1.2),
    ]

    # 1) Outer Feathered Ash & Soot Blast Streaks (flat walkable decal)
    for deg, r_len, rad_w in rays:
        ang = math.radians(deg)
        ex = cx + r_len * math.cos(ang)
        ey = cy + r_len * math.sin(ang)
        mx = cx + (r_len * 0.68) * math.cos(ang)
        my = cy + (r_len * 0.68) * math.sin(ang)
        c.seg_stroke(cx, cy, ex, ey, rad_w * 0.75, pav[2])
        c.seg_stroke(cx, cy, mx, my, rad_w, asp[2])

    # Irregular organic scorched mid-body (modulated angular radius — zero smooth circle!)
    for y in range(1, 31):
        for x in range(1, 31):
            dx, dy = x - cx, y - cy
            d = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # Multi-harmonic angular modulation for ragged spell-blast contour
            mod = 1.0 + 0.18 * math.cos(5.0 * ang + 0.4) + 0.14 * math.sin(3.0 * ang - 0.7)
            eff = d / mod
            if eff <= 9.2:
                c.px(x, y, asp[2])
            if eff <= 7.5:
                c.px(x, y, asp[1])
            if eff <= 5.6:
                c.px(x, y, kur[1])
            if eff <= 3.8:
                c.px(x, y, dkw[0])

    # 2) Spiderweb Cracked-Stone Fissures & Chipped Rim Highlights
    fissures = [
        (15, 16, 7, 10),
        (16, 16, 24, 9),
        (16, 17, 23, 23),
        (15, 17, 8, 22),
        (15, 15, 16, 7),
    ]
    for x0, y0, x1, y1 in fissures:
        c.line(x0, y0, x1, y1, kur[0])
    # Subtle chipped stone edge glints next to blast cracks (flat floor contrast)
    for sx, sy in [(10, 11), (21, 11), (20, 21), (10, 20), (17, 9), (13, 23)]:
        c.px(sx, sy, pav[3])

    # Detached soot spatters around blast perimeter
    for px_s, py_s, col_s in [
        (3, 12, asp[2]), (28, 10, pav[1]), (26, 25, asp[2]),
        (5, 24, pav[2]), (18, 3, asp[2]), (13, 29, pav[1]),
    ]:
        c.px(px_s, py_s, col_s)

    # 3) Vitrified Ember Core & Faint Residual Amber Sparks
    c.rect(14, 15, 17, 17, mpl[0])
    for ex, ey, ec in [
        # Glowing molten fissures at impact center
        (15, 16, yel[5]), (16, 16, org[4]), (14, 15, org[3]), (17, 17, org[3]),
        (15, 17, red[3]), (16, 15, red[3]), (13, 14, org[2]), (18, 15, org[2]),
        # Scattered faint cooling amber ember sparks along blast streaks
        (11, 13, org[4]), (20, 12, yel[4]), (22, 19, org[3]),
        (10, 20, org[4]), (16, 11, org[3]), (13, 21, red[4]),
        (7, 15, org[2]), (24, 15, org[3]),
    ]:
        c.px(ex, ey, ec)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wz-w01-rit-duel-stage", 4, 2, "Class A", make_rit_duel_stage),
    ("wz-w01-rit-rune-altar", 3, 2, "Class A", make_rit_rune_altar),
    ("wz-w01-rit-orb-pillar", 2, 3, "Class A", make_rit_orb_pillar),
    ("wz-w01-rit-relic-case", 2, 2, "Class A", make_rit_relic_case),
    ("wz-w01-rit-grimoire-p", 2, 2, "Class A", make_rit_grimoire_p),
    ("wz-w01-rit-ward-stone", 2, 3, "Class A", make_rit_ward_stone),
    ("wz-w01-rit-brazier-bl", 2, 2, "Class A", make_rit_brazier_bl),
    ("wz-w01-rit-crystal-cl", 2, 2, "Class A", make_rit_crystal_cl),
    ("wz-w01-rit-circle-lg", 3, 3, "Class C", make_rit_circle_lg),
    ("wz-w01-rit-scorch-dc", 2, 2, "Class C", make_rit_scorch_dc),
]


def verify_catalog_match() -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    b_items = cat["batches"]["w01_b10"]["items"]
    assert len(b_items) == len(ITEMS) == 10, f"Expected 10 catalog items, got {len(b_items)}"
    for spec, (item_id, wt, ht, fcls, _) in zip(b_items, ITEMS):
        assert spec["id"] == item_id, f"ID mismatch: {spec['id']} != {item_id}"
        assert (spec["w"], spec["h"]) == (wt, ht), f"{item_id}: tile size mismatch"
        assert f"Class {spec['formClass']}" == fcls, f"{item_id}: formClass mismatch"


def verify_png_strict(
    name: str,
    png_path: Path,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> dict[str, int]:
    img = Image.open(png_path).convert("RGBA")
    assert img.size == (expected_w, expected_h), f"{name}: size {img.size} != {(expected_w, expected_h)}"
    buf = np.array(img, dtype=np.uint8)
    alphas = buf[:, :, 3]
    av = int(np.sum((alphas != 0) & (alphas != 255)))
    assert av == 0, f"{name}: alpha_violations={av}"

    opaque = buf[alphas == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"

    pv = 0
    pure_black = 0
    for r, g, b in opaque:
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            pure_black += 1
        if rgb not in allowed_rgbs:
            pv += 1
    assert pure_black == 0, f"{name}: pure_black={pure_black}"
    assert pv == 0, f"{name}: palette_violations={pv}"
    return {
        "w": expected_w,
        "h": expected_h,
        "opaque_px": int(len(opaque)),
        "pv": pv,
        "av": av,
        "pure_black": pure_black,
    }


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 304, 290
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "W01 Wizarding Academy - Batch w01_b10 Rituals, Dueling Stage, Relics & Magic Circles (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 37, 49, 255),
            outline=(58, 66, 84, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 14 + (204 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 61, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(84, 94, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(44, 50, 64, 255),
            outline=(88, 98, 122, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wz-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    verify_catalog_match()
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    total_pv = 0
    total_av = 0
    total_black = 0
    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        stats = verify_png_strict(item_id, out_path, wt * 16, ht * 16, allowed_rgbs)
        total_pv += stats["pv"]
        total_av += stats["av"]
        total_black += stats["pure_black"]
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"OK {out_path.name:28s} | {stats['w']:2d}x{stats['h']:2d}px | "
            f"opaque={stats['opaque_px']:4d} | pv={stats['pv']} av={stats['av']} black={stats['pure_black']}"
        )

    build_preview_4x(generated)
    assert PREVIEW_PATH.is_file(), "preview_4x.png missing!"
    print(
        f"SUMMARY: count={len(generated)}/10 | pv={total_pv} | av={total_av} | "
        f"pure_black={total_black} | preview={PREVIEW_PATH.name}"
    )


if __name__ == "__main__":
    main()
