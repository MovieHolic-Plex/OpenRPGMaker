#!/usr/bin/env python3
"""1-Pass pixel-art generator for Wasteland Ruins batch wl03_b08.

World: wasteland_ruins / Wave: wl03_desert_mutant_nomad / Batch: wl03_b08
Title: 협곡 광산·채석장·발파 장비 (10)
Palette: harness/object-gen-v2/palettes/wasteland-ruins.json (100% locked, binary alpha, zero #000000)
Perspective: Crisp 16-bit post-apocalyptic RPG 3/4 top-down (distinct top plane + front vertical face, top-left directional lighting)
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
for p_cand in (HARNESS_ROOT, HARNESS_ROOT / "src"):
    if p_cand.exists() and str(p_cand) not in sys.path:
        sys.path.insert(0, str(p_cand))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "wasteland-ruins.json"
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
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

    def poly(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        ys = [p[1] for p in pts]
        y_min = max(0, min(ys))
        y_max = min(self.h - 1, max(ys))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if y1 == y2:
                    continue
                if (y1 <= y < y2) or (y2 <= y < y1):
                    t = (y - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j]))
                xb = int(math.floor(xs[j + 1]))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_rock_chunk(c: Canvas, cx: int, cy: int, rw: int, rh: int, seed: int = 0) -> None:
    """Faceted jagged rock/ore chunk with crisp sunlit top-left facet and dark shadow base."""
    kur = R["kuro"]
    stn = R["stone"]
    cha = R["cha"]
    tel = R["teal"]
    pts = [
        (cx - rw, cy + 1),
        (cx - rw + 1, cy - rh + 1),
        (cx - 1, cy - rh),
        (cx + rw - 1, cy - rh + 1),
        (cx + rw, cy),
        (cx + rw - 1, cy + rh),
        (cx - rw + 1, cy + rh),
    ]
    c.poly(pts, kur[0])
    inner = [
        (cx - rw + 1, cy),
        (cx - rw + 2, cy - rh + 2),
        (cx, cy - rh + 1),
        (cx + rw - 2, cy - rh + 2),
        (cx + rw - 1, cy),
        (cx + rw - 2, cy + rh - 1),
        (cx - rw + 2, cy + rh - 1),
    ]
    c.poly(inner, kur[3])
    # Top-left sunlit plane
    top_f = [
        (cx - rw + 1, cy),
        (cx - rw + 2, cy - rh + 2),
        (cx, cy - rh + 1),
        (cx + 1, cy - 1),
    ]
    c.poly(top_f, stn[4])
    c.px(cx - 1, cy - rh + 1, stn[5])
    # Lower-right shaded facet
    c.hline(cx, cx + rw - 2, cy + rh - 1, kur[1])
    if seed % 3 == 0:
        c.px(cx + 1, cy - 1, cha[5])
        c.px(cx, cy, cha[4])
    elif seed % 3 == 1:
        c.px(cx - 1, cy, tel[4])


# ---------------------------------------------------------------------------
# 1. wl-w03-min-crt — 48x32px (3x2, Class B)
# 녹슨 철제 광차 — Battered iron ore mine cart overflowing with jagged dark rocks.
# ---------------------------------------------------------------------------
def make_min_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]

    # Ground contact shadow
    c.rect(6, 27, 41, 29, ink[1])
    c.rect(9, 28, 38, 30, ink[0])

    # Rear wheel hubs peeking behind chassis
    for wx in (14, 33):
        c.ellipse(wx, 25, 3.2, 3.0, ink[0])
        c.ellipse(wx, 25, 2.2, 2.0, stl[2])

    # Heavy steel undercarriage chassis frame & bumper couplings (y=21..25)
    c.rect(4, 22, 43, 25, ink[0])
    c.hline(5, 42, 23, kur[4])
    c.hline(5, 42, 24, cha[2])
    # Left & right coupler hitches
    c.rect(2, 22, 5, 24, ink[0])
    c.px(3, 23, stl[4])
    c.rect(42, 22, 45, 24, ink[0])
    c.px(44, 23, stl[3])

    # Flared trapezoidal ore tub (wider at top y=7..13, narrower at bottom y=22)
    # 3/4 Open top rim (y=6..12)
    c.poly([(5, 8), (42, 8), (40, 13), (7, 13)], ink[0])
    c.poly([(6, 9), (41, 9), (39, 12), (8, 12)], kur[1])

    # Overflowing mound of jagged dark ore rocks above & inside open rim (y=3..12)
    rock_specs = [
        (13, 9, 4, 3, 0),
        (20, 7, 5, 4, 1),
        (28, 7, 5, 4, 2),
        (35, 9, 4, 3, 0),
        (17, 10, 4, 2, 2),
        (24, 9, 5, 3, 0),
        (32, 10, 4, 2, 1),
    ]
    for rcx, rcy, rw, rh, sd in rock_specs:
        draw_rock_chunk(c, rcx, rcy, rw, rh, sd)

    # Front vertical/sloped battered iron tub wall (y=12..22)
    for y in range(12, 23):
        inset = (y - 12) // 4
        x0 = 6 + inset
        x1 = 41 - inset
        c.hline(x0, x1, y, ink[0])
        if y == 12:
            c.hline(x0 + 1, x1 - 1, y, stl[5])  # bright rolled front steel lip
        elif y == 13:
            c.hline(x0 + 1, x1 - 1, y, ibu[4])
        elif y == 22:
            c.hline(x0 + 1, x1 - 1, y, ink[0])
        else:
            for x in range(x0 + 1, x1):
                if x < x0 + 5:
                    col = ibu[4]
                elif x > x1 - 5:
                    col = ibu[1]
                else:
                    col = ibu[3] if y < 18 else ibu[2]
                c.px(x, y, col)

    # Vertical riveted stiffening ribs & heavy rust patches on front tub face
    for rx in (15, 24, 32):
        c.vline(rx, 13, 21, stl[4])
        c.vline(rx + 1, 13, 21, ink[1])
        for ry in (14, 17, 20):
            c.px(rx, ry, stl[6])
    # Rust corrosion streaks
    c.rect(10, 15, 13, 19, cha[3])
    c.px(11, 16, cha[5])
    c.rect(26, 16, 30, 20, cha[2])
    c.hline(27, 29, 17, aka[4])
    c.px(36, 15, cha[4])
    c.px(36, 16, cha[3])

    # Left 3/4 angled side end-panel of tub (x=5..9) catching top-left light
    c.poly([(5, 9), (8, 12), (9, 21), (7, 19)], stl[4])
    c.line(5, 8, 7, 19, ink[0])
    c.line(6, 9, 8, 19, stl[5])

    # Front flanged cast-iron rail wheels with journal axle boxes
    for wx in (13, 34):
        c.ellipse(wx, 26, 4.2, 4.0, ink[0])
        c.ellipse(wx, 26, 3.2, 3.0, stl[3])
        c.ellipse(wx - 0.3, 25.7, 2.1, 2.0, kur[2])
        # Bright steel wheel flange top-left highlight & grease axle cap
        c.px(wx - 2, 24, stl[5])
        c.px(wx - 1, 23, stl[6])
        c.rect(wx - 1, 25, wx + 1, 27, cha[4])
        c.px(wx, 25, cha[6])

    return c


# ---------------------------------------------------------------------------
# 2. wl-w03-min-cht — 48x48px (3x3, Class A)
# 목재 광석 슈트 투입대 — Timber-and-sheet-metal gravity ore chute supported on crossbeams.
# ---------------------------------------------------------------------------
def make_min_cht() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cha = R["cha"]
    kur = R["kuro"]

    # Ground contact shadow
    c.rect(5, 42, 43, 45, ink[1])

    # Rear timber trestle posts (x=8..11, x=28..31, y=10..43)
    for px0 in (7, 27):
        c.rect(px0, 12, px0 + 3, 43, dwd[0])
        c.vline(px0 + 1, 13, 42, wod[3])
        c.vline(px0 + 2, 13, 42, wod[2])

    # Diagonal timber X-bracing between trestle legs
    c.line(10, 22, 27, 39, dwd[1])
    c.line(10, 23, 27, 40, wod[3])
    c.line(27, 22, 10, 39, dwd[1])
    c.line(27, 23, 10, 40, wod[4])

    # Upper timber hopper box (3/4 top rim y=3..11 + front wall y=11..19, x=5..31)
    c.rect(5, 3, 31, 19, dwd[0])
    # Hopper 3/4 open top rim
    c.rect(6, 4, 30, 10, ced[4])
    c.hline(6, 30, 4, ced[5])
    c.rect(8, 5, 28, 9, kur[1])
    # Dark crushed ore piled inside top hopper
    for rcx, rcy, rw, rh, sd in ((12, 7, 3, 2, 0), (18, 6, 4, 3, 1), (24, 7, 3, 2, 2)):
        draw_rock_chunk(c, rcx, rcy, rw, rh, sd)

    # Hopper front planked face
    c.rect(6, 11, 30, 18, wod[3])
    c.hline(6, 30, 11, ced[4])
    c.hline(6, 30, 14, dwd[1])
    c.hline(6, 30, 18, dwd[1])
    # Iron corner straps on hopper
    for bx in (6, 28):
        c.rect(bx, 11, bx + 2, 18, stl[2])
        c.px(bx + 1, 12, stl[5])
        c.px(bx + 1, 16, stl[5])

    # Sloping galvanized sheet-metal gravity ore chute (sloping from x=16,y=17 down to x=41,y=33)
    # Chute back raised cheek wall
    c.poly([(16, 14), (42, 25), (42, 30), (16, 19)], ink[0])
    c.poly([(17, 15), (41, 26), (41, 29), (17, 18)], stl[4])
    # Chute floor bed (with sliding ore nuggets!)
    c.poly([(15, 18), (41, 29), (38, 33), (12, 22)], ibu[2])
    for ox, oy in ((21, 22), (27, 25), (33, 28), (36, 30)):
        c.rect(ox, oy, ox + 2, oy + 1, kur[1])
        c.px(ox, oy, R["stone"][4])
    # Chute front cheek wall (3/4 vertical face with rust & rivets)
    c.poly([(11, 18), (39, 30), (39, 36), (11, 24)], ink[0])
    c.poly([(12, 19), (38, 30), (38, 35), (12, 23)], ibu[3])
    c.line(12, 19, 38, 30, stl[6])  # bright top lip of front chute wall
    # Rust patches along chute
    c.line(19, 23, 24, 25, cha[4])
    c.line(29, 28, 34, 30, cha[3])

    # Iron guillotine flow-gate & lever arm near chute mouth (x=33..38, y=22..33)
    c.rect(33, 23, 36, 33, ink[0])
    c.vline(34, 24, 32, cha[5])
    c.vline(35, 24, 32, cha[3])
    c.line(35, 23, 39, 17, ink[0])
    c.line(34, 23, 38, 17, R["red"][4])  # red lever handle

    # Front timber support posts & crossbeam holding chute
    for px0, y_top in ((5, 18), (22, 26), (34, 33)):
        c.rect(px0, y_top, px0 + 3, 44, dwd[0])
        c.vline(px0 + 1, y_top + 1, 43, ced[4])
        c.vline(px0 + 2, y_top + 1, 43, wod[3])
    # Horizontal timber tie-beam across front legs
    c.rect(5, 35, 37, 38, dwd[0])
    c.hline(6, 36, 36, flw[3])
    c.hline(6, 36, 37, wod[2])

    # Spilled crushed ore pile on ground beneath chute mouth (x=36..45, y=38..44)
    for rcx, rcy, rw, rh, sd in ((39, 42, 3, 2, 1), (42, 41, 3, 2, 0), (41, 43, 4, 2, 2)):
        draw_rock_chunk(c, rcx, rcy, rw, rh, sd)

    return c


# ---------------------------------------------------------------------------
# 3. wl-w03-min-crs — 64x48px (4x3, Class A)
# 암석 파쇄기 기계 — Heavy rusted jaw-crusher quarry machine with flywheel.
# ---------------------------------------------------------------------------
def make_min_crs() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    ink = R["ink"]
    con = R["concrete"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    aka = R["aka"]
    yel = R["yellow"]

    # Heavy concrete & I-beam quarry foundation pad (y=38..45)
    c.rect(4, 39, 59, 45, ink[0])
    c.rect(5, 40, 58, 42, con[3])
    c.hline(5, 58, 40, con[4])
    c.rect(5, 43, 58, 44, con[1])
    for bx in (9, 21, 35, 48, 55):
        c.px(bx, 41, stl[5])

    # Right auxiliary drive motor & belt guard (x=45..58, y=22..39)
    c.rect(45, 23, 58, 39, ink[0])
    c.rect(46, 24, 57, 28, stl[4])
    c.hline(46, 57, 24, stl[5])
    c.rect(46, 29, 57, 38, ibu[2])
    for fy in range(30, 38, 2):
        c.hline(47, 55, fy, stl[3])  # motor cooling fins
    # Drive pulley & V-belt connecting motor to main crusher shaft
    c.ellipse(53, 22, 3.5, 3.5, ink[0])
    c.ellipse(53, 22, 2.3, 2.3, cha[4])
    c.line(38, 17, 53, 19, ink[0])
    c.line(38, 18, 53, 20, kur[3])
    c.line(38, 24, 53, 25, ink[0])

    # Main heavy cast-iron Jaw Crusher housing (x=15..46, y=13..39)
    c.rect(15, 14, 46, 39, ink[0])
    # Upper 3/4 top deck around hopper (y=14..19)
    c.rect(16, 15, 45, 19, ibu[4])
    c.hline(16, 45, 15, stl[5])

    # Flared top feed hopper (x=18..43, y=5..16) with corrugated crushing jaws inside
    c.poly([(17, 5), (44, 5), (42, 15), (19, 15)], ink[0])
    c.poly([(18, 6), (43, 6), (41, 14), (20, 14)], cha[3])
    c.hline(18, 43, 6, cha[6])
    # Dark jaw throat & toothed manganese-steel jaw plates inside hopper
    c.rect(21, 8, 40, 13, ink[0])
    for jx in range(22, 40, 2):
        c.vline(jx, 8, 10, stl[4])
        c.vline(jx, 12, 13, stl[3])
    # Boulders being crushed inside throat
    draw_rock_chunk(c, 27, 10, 4, 3, 1)
    draw_rock_chunk(c, 35, 10, 3, 2, 0)

    # Ribbed front vertical wall of crusher body (y=20..38)
    c.rect(16, 20, 45, 38, ibu[3])
    c.hline(16, 45, 20, stl[5])
    # Heavy cast stiffening ribs & toggle bolts
    for rx in (19, 26, 34, 41):
        c.vline(rx, 21, 37, stl[4])
        c.vline(rx + 1, 21, 37, kur[1])
        c.px(rx, 22, stl[6])
        c.px(rx, 35, stl[5])
    # Rusted patches & faded hazard chevron stripe
    c.rect(20, 25, 33, 27, ink[0])
    for hx in range(21, 33, 3):
        c.px(hx, 26, yel[4])
        c.px(hx + 1, 25, yel[4])
    c.rect(36, 28, 40, 34, cha[3])
    c.vline(37, 29, 35, aka[4])

    # Front lower crushed-gravel discharge chute & rock pile (x=22..37, y=33..44)
    c.rect(22, 33, 35, 41, ink[0])
    c.rect(23, 34, 34, 37, kur[1])
    c.poly([(22, 37), (35, 37), (37, 42), (20, 42)], stl[3])
    c.hline(22, 35, 37, stl[5])
    for gx, gy in ((23, 42), (26, 43), (29, 42), (32, 43), (35, 42)):
        c.rect(gx, gy, gx + 2, gy + 1, kur[2])
        c.px(gx, gy, R["stone"][4])

    # Massive spoked cast-iron Flywheel mounted on left side in 3/4 view (cx=12, cy=23, rx=7, ry=11)
    c.ellipse(13, 23, 6.5, 11.0, ink[0])
    c.ellipse(11, 23, 6.5, 11.0, ink[0])
    # Thick outer 3/4 rim thickness (x=11..14)
    c.ellipse(13, 23, 5.5, 9.8, cha[3])
    c.ellipse(11, 23, 5.5, 9.8, stl[4])
    c.ellipse(11, 23, 3.8, 7.2, ink[0])
    # Hollow interior showing spokes
    c.ellipse(11, 23, 3.0, 6.2, kur[1])
    # Heavy cast-iron spokes + central axle hub
    c.hline(7, 15, 23, stl[4])
    c.vline(11, 15, 31, stl[4])
    c.line(8, 17, 14, 29, stl[3])
    c.line(8, 29, 14, 17, stl[3])
    c.ellipse(11, 23, 2.2, 3.0, ink[0])
    c.ellipse(10.7, 22.8, 1.4, 2.0, cha[5])
    # Top-left rim highlight
    c.vline(6, 19, 25, stl[6])
    c.px(8, 14, stl[6])

    return c


# ---------------------------------------------------------------------------
# 4. wl-w03-min-dyn — 32x32px (2x2, Class C)
# 다이너마이트 발파 상자 — Stenciled wooden explosives crate with red blasting sticks and plunger.
# ---------------------------------------------------------------------------
def make_min_dyn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    red = R["red"]
    mpl = R["maple"]
    yel = R["yellow"]
    cha = R["cha"]
    stl = R["steel"]

    # Ground contact shadow
    c.rect(2, 27, 29, 29, ink[1])

    # Wooden explosives crate on left-center (x=2..20, y=9..27)
    c.rect(2, 9, 20, 27, dwd[0])
    # Open 3/4 crate top rim & wood shavings packing (y=10..15)
    c.rect(3, 10, 19, 15, ced[4])
    c.hline(3, 19, 10, ced[5])
    c.rect(4, 11, 18, 14, yel[2])  # straw/sawdust packing

    # Red dynamite blasting sticks protruding vertically from open crate (y=4..14)
    stick_xs = [5, 8, 11, 14, 17]
    for i, sx in enumerate(stick_xs):
        top_y = 5 + (i % 2)
        c.rect(sx - 1, top_y, sx + 1, 14, mpl[1])
        c.vline(sx, top_y + 1, 13, red[3])
        c.vline(sx - 1, top_y + 1, 13, red[4])
        c.px(sx - 1, top_y + 1, red[5])
        # Black crimping band & twisted fuse cord
        c.hline(sx - 1, sx + 1, top_y + 3, ink[0])
        c.px(sx, top_y - 1, yel[4])
        c.px(sx + (1 if i % 2 == 0 else -1), top_y - 2, yel[5])

    # Crate front wooden planks + corner battens + red DANGER stencil band (y=16..26)
    c.rect(3, 16, 19, 26, flw[3])
    c.hline(3, 19, 16, ced[5])
    c.hline(3, 19, 21, dwd[1])
    # Vertical wood corner battens
    c.rect(3, 16, 4, 26, wod[4])
    c.rect(18, 16, 19, 26, wod[2])
    # Red danger stencil stripe ("TNT" pixel ticks)
    c.rect(6, 18, 16, 20, red[2])
    for tx in (7, 10, 14):
        c.px(tx, 19, yel[5])
        c.px(tx + 1, 19, yel[4])

    # Brass-trimmed T-handle plunger detonator box in right foreground (x=19..29, y=14..28)
    # T-handle plunger rod at top (y=7..14)
    c.rect(21, 7, 27, 9, dwd[0])
    c.hline(22, 26, 8, ced[5])
    c.rect(23, 9, 25, 14, ink[0])
    c.vline(24, 9, 14, stl[5])

    # Detonator mahogany/brass box body (3/4 top y=14..17 + front y=18..28)
    c.rect(19, 14, 29, 28, dwd[0])
    c.rect(20, 15, 28, 17, cha[5])
    c.hline(20, 28, 15, cha[6])
    # Brass terminal binding posts on top
    c.px(21, 16, cha[7])
    c.px(27, 16, cha[7])
    # Front polished dark-wood box face with brass corner plates
    c.rect(20, 18, 28, 27, wod[2])
    c.hline(20, 28, 18, cha[4])
    for cx_b, cy_b in ((20, 19), (28, 19), (20, 27), (28, 27)):
        c.px(cx_b, cy_b, cha[6])

    # Red firing wire looping from terminal to dynamite bundle
    c.line(21, 16, 17, 12, red[4])
    c.px(18, 14, red[3])
    c.px(15, 28, red[3])
    c.px(16, 28, red[4])
    c.px(17, 28, red[3])

    return c


# ---------------------------------------------------------------------------
# 5. wl-w03-min-drl — 32x48px (2x3, Class A)
# 삼각대 착암기 드릴 — Pneumatic rock-drill rig mounted on a dusty steel tripod.
# ---------------------------------------------------------------------------
def make_min_drl() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    red = R["red"]
    yel = R["yellow"]
    ear = R["earth"]

    # Cracked dark boulder target at bottom center (x=8..23, y=38..45)
    c.rect(5, 42, 26, 45, ink[1])
    draw_rock_chunk(c, 16, 41, 7, 4, 2)
    # Rock dust puff / gravel chips around drill impact point
    for dx, dy in ((9, 43), (12, 44), (20, 44), (22, 43), (14, 39)):
        c.px(dx, dy, ear[4])

    # Rear center tripod leg behind drill (x=15..16, y=20..39)
    c.vline(15, 21, 38, ink[0])
    c.vline(16, 21, 38, stl[2])

    # Splayed left & right dusty steel tripod legs with weighted iron shoes (y=19..44)
    # Left leg
    c.line(13, 19, 3, 43, ink[0])
    c.line(14, 19, 4, 43, stl[4])
    c.line(15, 20, 5, 43, ink[0])
    c.rect(2, 42, 6, 44, ink[0])
    c.hline(3, 5, 43, ear[3])  # dusty iron foot pad
    # Right leg
    c.line(18, 19, 28, 43, ink[0])
    c.line(17, 19, 27, 43, stl[3])
    c.line(16, 20, 26, 43, ink[0])
    c.rect(25, 42, 29, 44, ink[0])
    c.hline(26, 28, 43, ear[2])

    # Tripod leg clamping weights
    c.rect(6, 33, 9, 36, cha[3])
    c.px(7, 34, cha[5])
    c.rect(22, 33, 25, 36, cha[2])
    c.px(23, 34, cha[4])

    # Spiraled hardened-steel drill bit plunging into rock (x=15..16, y=28..41)
    c.rect(14, 28, 17, 41, ink[0])
    for y in range(28, 41):
        if y % 2 == 0:
            c.px(15, y, stl[6])
            c.px(16, y, stl[3])
        else:
            c.px(15, y, stl[2])
            c.px(16, y, stl[5])

    # Central tripod saddle clamp & feed screw cradle (x=11..20, y=17..24)
    c.rect(11, 17, 20, 24, ink[0])
    c.rect(12, 18, 19, 23, cha[3])
    c.hline(12, 19, 18, cha[5])

    # Heavy vertical pneumatic rock-drill cylinder & T-bar handles (y=4..28)
    # T-bar top handles (x=8..23, y=5..8)
    c.rect(8, 5, 23, 8, ink[0])
    c.hline(9, 22, 6, kur[3])
    c.rect(8, 5, 11, 8, red[3])  # red rubberized handgrips
    c.px(9, 6, red[5])
    c.rect(20, 5, 23, 8, red[3])
    c.px(21, 6, red[4])
    # Top feed crank knob
    c.rect(14, 2, 17, 5, ink[0])
    c.rect(15, 3, 16, 4, stl[5])

    # Ribbed pneumatic cylinder body (x=12..19, y=8..28)
    c.rect(12, 8, 19, 28, ink[0])
    for y in range(9, 28):
        rib = y % 3 == 0
        c.px(13, y, stl[5] if rib else ibu[4])
        c.px(14, y, stl[6] if rib else stl[5])
        c.px(15, y, ibu[4] if rib else ibu[3])
        c.px(16, y, ibu[3] if rib else ibu[2])
        c.px(17, y, ibu[2] if rib else ibu[1])
        c.px(18, y, cha[3] if y in (14, 15, 22) else ibu[1])

    # Brass compressed-air valve & trailing yellow/black air hose on right
    c.rect(19, 12, 23, 15, ink[0])
    c.rect(20, 13, 22, 14, cha[6])
    for hx, hy in ((23, 14), (24, 16), (25, 19), (25, 22), (24, 25), (25, 28), (27, 31)):
        c.rect(hx, hy, hx + 1, hy + 2, ink[0])
        c.px(hx, hy + 1, yel[3])

    return c


# ---------------------------------------------------------------------------
# 6. wl-w03-min-tbl — 48x32px (3x2, Class B)
# 광석 선별 작업대 — Slatted sorting bench holding rock samples, sledgehammer, and sieve.
# ---------------------------------------------------------------------------
def make_min_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stl = R["steel"]
    cha = R["cha"]
    kur = R["kuro"]
    tel = R["teal"]

    # Ground contact shadow
    c.rect(3, 27, 44, 29, ink[1])

    # Rear legs & lower cross-rail shelf (y=18..27)
    for lx in (6, 39):
        c.rect(lx, 17, lx + 2, 27, dwd[0])
        c.vline(lx + 1, 18, 26, wod[2])
    c.rect(6, 22, 41, 25, dwd[0])
    c.hline(7, 40, 23, wod[3])
    # Iron ore pan/bucket sitting under table
    c.rect(19, 19, 27, 25, ink[0])
    c.rect(20, 20, 26, 24, stl[3])
    c.hline(20, 26, 20, stl[5])

    # Front sturdy timber legs
    for lx in (4, 41):
        c.rect(lx, 16, lx + 3, 28, dwd[0])
        c.vline(lx + 1, 17, 27, ced[4])
        c.vline(lx + 2, 17, 27, wod[3])

    # Slatted 3/4 bench tabletop (y=6..16) + front apron board (y=16..19)
    c.rect(2, 6, 45, 19, dwd[0])
    # Three horizontal timber slats with dark dust-drop gaps between them
    for sy in (7, 10, 13):
        c.rect(3, sy, 44, sy + 1, flw[4])
        c.hline(3, 44, sy, ced[5])
        c.hline(3, 44, sy + 2, dwd[1])  # slat gap
    # Front vertical apron skirt with iron corner bolts
    c.rect(3, 16, 44, 18, wod[3])
    c.hline(3, 44, 16, flw[3])
    c.rect(3, 16, 6, 18, stl[3])
    c.px(4, 17, stl[5])
    c.rect(41, 16, 44, 18, stl[2])
    c.px(42, 17, stl[4])

    # 1) Circular wooden/wire-mesh sorting sieve on left of tabletop (cx=12, cy=10)
    c.ellipse(12, 10.5, 6.2, 4.2, dwd[0])
    c.ellipse(12, 10, 5.4, 3.4, cha[5])
    c.ellipse(12, 10, 4.2, 2.4, kur[1])
    # Wire screen grid + metallic gold/copper nuggets inside sieve
    for gx in range(9, 16, 2):
        c.vline(gx, 9, 11, stl[3])
    c.hline(9, 15, 10, stl[3])
    c.px(11, 10, cha[7])
    c.px(13, 9, cha[6])
    c.px(12, 11, tel[4])

    # 2) Cluster of sorted ore rock samples in center (x=21..31, y=5..13)
    draw_rock_chunk(c, 23, 9, 3, 3, 0)
    draw_rock_chunk(c, 28, 8, 3, 3, 1)
    draw_rock_chunk(c, 26, 11, 2, 2, 2)
    # Bright turquoise/copper vein sample
    c.px(28, 7, tel[5])
    c.px(23, 8, cha[6])

    # 3) Heavy iron sledgehammer resting diagonally on right end (x=33..43, y=5..14)
    # Wooden handle
    c.line(33, 13, 41, 6, dwd[0])
    c.line(34, 13, 42, 6, cha[6])
    # Heavy forged iron hammerhead at (39..43, 5..9)
    c.rect(38, 5, 43, 9, ink[0])
    c.rect(39, 6, 42, 8, stl[3])
    c.hline(39, 42, 6, stl[5])

    return c


# ---------------------------------------------------------------------------
# 7. wl-w03-min-lnt — 32x48px (2x3, Class A)
# 갱도 등불 걸이 기둥 — Rough timber mine prop post with hanging brass carbide lamp.
# ---------------------------------------------------------------------------
def make_min_lnt() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stn = R["stone"]
    kur = R["kuro"]
    cha = R["cha"]
    yel = R["yellow"]
    org = R["orange"]
    red = R["red"]
    stl = R["steel"]

    # Ground contact shadow & wedged rock base collar (y=39..45)
    c.rect(7, 42, 26, 45, ink[1])
    draw_rock_chunk(c, 13, 42, 4, 2, 2)
    draw_rock_chunk(c, 22, 42, 4, 2, 0)

    # Timber sole plate & wedge block
    c.rect(11, 40, 24, 44, dwd[0])
    c.rect(12, 41, 23, 43, wod[3])
    c.hline(12, 23, 41, ced[4])

    # Main vertical rough-hewn mine prop post (x=16..22, y=5..42)
    c.rect(16, 5, 22, 42, dwd[0])
    for y in range(6, 42):
        c.px(17, y, ced[4])
        c.px(18, y, flw[3])
        c.px(19, y, wod[4])
        c.px(20, y, wod[2])
        c.px(21, y, dwd[2])
        # Wood grain bark knots & cracks
        if y in (14, 26, 35):
            c.px(18, y, dwd[2])
            c.px(19, y + 1, dwd[1])
    # Warm lantern light reflection cast onto left face of timber post (y=17..27)
    for wy in range(18, 27):
        c.px(17, wy, cha[6] if 20 <= wy <= 24 else ced[5])

    # Top mine-roof cap block & diagonal brace strut (y=4..14)
    c.rect(12, 4, 25, 8, dwd[0])
    c.rect(13, 5, 24, 6, ced[5])
    c.hline(13, 24, 7, wod[3])
    # Iron bracket & horizontal timber/iron hanger arm extending left (x=7..17, y=9..12)
    c.rect(7, 9, 17, 12, dwd[0])
    c.hline(8, 16, 10, ced[4])
    c.hline(8, 16, 11, wod[2])
    c.line(13, 12, 16, 15, dwd[1])
    c.line(14, 12, 16, 14, wod[3])
    # Iron clamping band & S-hook at x=9
    c.rect(15, 9, 17, 12, stl[3])
    c.px(16, 10, stl[5])
    c.vline(9, 12, 15, ink[0])
    c.px(9, 13, stl[4])

    # Hanging Brass Carbide Miner's Lantern (x=5..13, y=15..28)
    # Wire bail handle
    c.frame(7, 15, 11, 18, ink[0])
    c.px(8, 15, cha[6])
    # Brass top cap & reflector hood
    c.rect(6, 17, 12, 19, ink[0])
    c.hline(7, 11, 18, cha[6])
    # Glowing glass flame chamber + concave brass reflector dish behind flame!
    c.rect(5, 19, 13, 24, ink[0])
    # Parabolic brass reflector on left/front catching carbide flame
    c.vline(6, 20, 23, cha[7])
    c.vline(12, 20, 23, cha[4])
    # Bright warm carbide flame core
    c.rect(7, 20, 11, 23, org[4])
    c.rect(8, 20, 10, 22, yel[5])
    c.px(9, 21, R["white"][6])
    c.hline(7, 11, 23, red[4])
    # Lower brass water/carbide reservoir cylinder (y=24..28)
    c.rect(6, 24, 12, 28, ink[0])
    c.rect(7, 25, 11, 27, cha[5])
    c.vline(7, 25, 27, cha[6])
    c.vline(11, 25, 27, cha[3])

    return c


# ---------------------------------------------------------------------------
# 8. wl-w03-min-ore — 48x32px (3x2, Class C)
# 채굴 광석 바위 더미 — Heap of rough metallic ore boulders and gravel.
# ---------------------------------------------------------------------------
def make_min_ore() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"]
    kur = R["kuro"]
    stn = R["stone"]
    cha = R["cha"]
    aka = R["aka"]
    tel = R["teal"]
    stl = R["steel"]

    # Ground shadow & crushed gravel apron base
    c.poly([(4, 25), (12, 20), (36, 20), (44, 25), (41, 29), (7, 29)], ink[0])
    c.poly([(5, 25), (13, 21), (35, 21), (43, 25), (40, 28), (8, 28)], kur[2])

    # Back-row large jagged boulders (faceted polygons, zero lollipop balls!)
    def boulder(pts: list[tuple[int, int]], top_pts: list[tuple[int, int]], vein_col: RGBA, hi_col: RGBA) -> None:
        c.poly(pts, ink[0])
        inner = [(x + (1 if x < 24 else -1 if x > 24 else 0), y + (1 if y < 16 else -1)) for x, y in pts]
        # Fill base body carefully inside outline
        xs = [p[0] for p in pts]
        ys = [p[1] for p in pts]
        c.poly(
            [
                (pts[0][0] + 1, pts[0][1]),
                (pts[1][0] + 1, pts[1][1] + 1),
                (pts[2][0], pts[2][1] + 1),
                (pts[3][0] - 1, pts[3][1] + 1),
                (pts[4][0] - 1, pts[4][1]),
                (pts[5][0] - 1, pts[5][1] - 1),
                (pts[6][0] + 1, pts[6][1] - 1),
            ],
            kur[3],
        )
        c.poly(top_pts, stn[4])
        # Metallic ore vein streak
        vx, vy = top_pts[1]
        c.px(vx + 1, vy + 2, vein_col)
        c.px(vx + 2, vy + 3, vein_col)
        c.px(vx + 1, vy + 3, hi_col)
        # Shaded lower-right crease
        bx = (min(xs) + max(xs)) // 2
        by = max(ys) - 2
        c.hline(bx, max(xs) - 2, by, kur[1])

    # Central dominant peak ore boulder
    boulder(
        [(15, 19), (17, 8), (24, 5), (31, 8), (33, 18), (30, 23), (18, 23)],
        [(17, 14), (18, 9), (24, 6), (26, 13)],
        cha[5],
        cha[7],
    )
    # Left secondary metallic iron-copper boulder
    boulder(
        [(6, 23), (8, 14), (14, 11), (20, 14), (21, 22), (18, 26), (8, 26)],
        [(8, 19), (9, 15), (14, 12), (16, 18)],
        tel[4],
        tel[5],
    )
    # Right rust-veined hematite boulder
    boulder(
        [(27, 22), (29, 13), (35, 11), (41, 14), (42, 22), (39, 26), (29, 26)],
        [(29, 18), (30, 14), (35, 12), (36, 17)],
        aka[5],
        cha[6],
    )

    # Foreground medium & small angular ore rocks
    draw_rock_chunk(c, 22, 23, 6, 4, 0)
    draw_rock_chunk(c, 14, 25, 4, 3, 1)
    draw_rock_chunk(c, 32, 25, 5, 3, 2)
    draw_rock_chunk(c, 39, 25, 3, 2, 0)
    draw_rock_chunk(c, 8, 25, 3, 2, 2)

    # Extra crisp metallic specular glints on ore veins
    for gx, gy, col in ((22, 10, stl[6]), (23, 11, cha[6]), (13, 16, tel[5]), (34, 16, aka[6]), (21, 22, cha[7])):
        c.px(gx, gy, col)

    return c


# ---------------------------------------------------------------------------
# 9. wl-w03-min-hst — 48x48px (3x3, Class A)
# 도르래 인양 프레임 — Timber A-frame shaft hoist with iron pulley wheel and bucket.
# ---------------------------------------------------------------------------
def make_min_hst() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"]
    dwd = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    flw = R["floorwood"]
    stl = R["steel"]
    ibu = R["ibushi"]
    kur = R["kuro"]
    cha = R["cha"]
    yel = R["yellow"]

    # Timber mine-shaft collar crib on ground (x=6..41, y=32..45)
    c.rect(5, 42, 42, 45, ink[1])
    c.rect(6, 32, 41, 44, dwd[0])
    # Top 3/4 timber collar rim (y=33..39) enclosing dark shaft pit
    c.rect(7, 33, 40, 39, ced[4])
    c.hline(7, 40, 33, ced[5])
    # Deep dark vertical mine shaft abyss in center (x=11..36, y=34..38)
    c.rect(11, 34, 36, 38, ink[0])
    c.hline(12, 35, 34, dwd[1])  # inner timber shaft lining rim
    # Front timber crib beams (y=40..43) with iron corner brackets
    c.rect(7, 40, 40, 43, wod[3])
    c.hline(7, 40, 40, flw[3])
    c.hline(7, 40, 42, dwd[1])
    for bx in (7, 38):
        c.rect(bx, 40, bx + 2, 43, stl[3])
        c.px(bx + 1, 41, stl[5])

    # Rear A-frame legs rising from back corners of shaft collar to top header beam
    c.line(10, 33, 18, 6, dwd[0])
    c.line(11, 33, 19, 6, wod[2])
    c.line(37, 33, 29, 6, dwd[0])
    c.line(36, 33, 28, 6, wod[2])

    # Hand-winch cable drum & crank mounted on right side frame (x=31..42, y=22..29)
    c.rect(31, 23, 39, 28, ink[0])
    c.rect(32, 24, 38, 27, cha[4])
    c.hline(32, 38, 24, cha[6])
    # Crank arm on right
    c.rect(39, 21, 42, 27, ink[0])
    c.vline(40, 22, 26, stl[4])
    c.px(41, 22, ced[5])

    # Diagonal hoist rope from winch drum up to top pulley wheel
    c.line(34, 23, 26, 9, yel[2])

    # Top heavy horizontal head-beam (x=13..34, y=3..8)
    c.rect(13, 3, 34, 8, dwd[0])
    c.rect(14, 4, 33, 5, ced[5])
    c.rect(14, 6, 33, 7, wod[3])
    # Iron center hanger straps
    c.rect(22, 3, 25, 9, ink[0])
    c.rect(23, 4, 24, 8, stl[4])

    # Iron sheave pulley wheel suspended under center of head-beam (cx=23.5, cy=11)
    c.ellipse(23.5, 11, 4.2, 4.2, ink[0])
    c.ellipse(23.5, 11, 3.2, 3.2, stl[4])
    c.ellipse(23.5, 11, 1.8, 1.8, kur[1])
    c.px(23, 11, cha[6])
    c.px(24, 11, cha[5])
    c.px(22, 9, stl[6])

    # Vertical hoist rope & suspended iron-banded ore bucket over open shaft (y=15..33)
    c.vline(23, 15, 22, ink[0])
    c.vline(24, 15, 22, yel[4])
    # Wire bail handle on bucket
    c.frame(20, 21, 27, 25, ink[0])
    c.hline(21, 26, 21, stl[4])
    # Wooden/iron ore bucket (x=19..28, y=24..34) filled with dark ore
    c.rect(19, 24, 28, 34, dwd[0])
    c.rect(20, 25, 27, 26, kur[2])
    c.px(22, 24, stn_col := R["stone"][4])
    c.px(25, 25, cha[6])
    c.rect(20, 27, 27, 33, wod[4])
    c.vline(20, 27, 33, ced[4])
    # Two iron hoop bands around bucket
    c.hline(19, 28, 28, stl[4])
    c.hline(19, 28, 32, stl[3])
    c.px(20, 28, stl[6])

    # Front A-frame legs rising from front corners of collar to head-beam (foreground!)
    for x_bot, x_top in ((8, 16), (39, 31)):
        dx_s = 1 if x_bot < 24 else -1
        c.line(x_bot, 41, x_top, 6, dwd[0])
        c.line(x_bot + 1, 41, x_top + 1, 6, ced[4] if x_bot < 24 else wod[3])
        c.line(x_bot + 2, 41, x_top + 2, 6, wod[3] if x_bot < 24 else wod[2])
        c.line(x_bot + 3, 41, x_top + 3, 6, dwd[0])
    # Iron gusset plates near top joints
    c.rect(15, 7, 18, 10, stl[3])
    c.px(16, 8, stl[5])
    c.rect(30, 7, 33, 10, stl[2])
    c.px(31, 8, stl[4])

    return c


# ---------------------------------------------------------------------------
# 10. wl-w03-min-trk — 48x32px (3x2, Class D decal)
# 광산 침목 흙길 조각 — Flat narrow-gauge mine rail sleepers in gravel decal.
# ---------------------------------------------------------------------------
def make_min_trk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ear = R["earth"]
    soil = R["soil"]
    wod = R["wood"]
    dwd = R["darkwood"]
    stl = R["steel"]
    cha = R["cha"]
    lane = R["lane"]

    # Flat irregular crushed-gravel track ballast decal (low-contrast ground palette, organic edges)
    for y in range(5, 27):
        edge_jit = ((y * 7) % 3) + (2 if y in (5, 26) else 1 if y in (6, 25) else 0)
        x0 = 2 + edge_jit
        x1 = 45 - ((y * 5) % 3) - (2 if y in (5, 26) else 0)
        for x in range(x0, x1 + 1):
            # Clustered 2-3px gravel texture runs
            h = ((x // 2) * 13 + (y // 2) * 19) % 7
            if h in (0, 1):
                col = ear[1]
            elif h in (2, 3):
                col = ear[2]
            elif h in (4, 5):
                col = ear[3]
            else:
                col = lane[1]
            c.px(x, y, col)

    # Scattered small loose ballast pebbles along outer fringe
    for px_i, py_i in ((5, 4), (14, 4), (29, 4), (40, 5), (8, 27), (21, 27), (35, 27), (43, 26)):
        c.rect(px_i, py_i, px_i + 1, py_i, ear[2])

    # Five weathered wooden cross-tie sleepers embedded flat in gravel (x=5, 13, 22, 31, 39)
    sleeper_xs = [5, 14, 23, 32, 40]
    for i, sx in enumerate(sleeper_xs):
        y_off = (i % 2) - 0  # subtle crooked wasteland tie alignment
        ty0 = 6 + y_off
        ty1 = 25 + y_off
        c.rect(sx, ty0, sx + 3, ty1, soil[1])
        c.rect(sx + 1, ty0, sx + 2, ty1 - 1, wod[3])
        c.vline(sx + 1, ty0, ty1 - 1, wod[4])
        # Wood split / weathering notch
        c.px(sx + 2, ty0 + 5 + (i % 4), soil[1])

    # Two parallel narrow-gauge rusted steel rails running horizontally (y=10..11 and y=20..21)
    for ry in (10, 20):
        c.hline(1, 46, ry, stl[4])
        c.hline(1, 46, ry + 1, soil[1])
        # Rusted oxidation patches along rail head
        for rx in (7, 8, 18, 19, 20, 34, 35, 44):
            c.px(rx, ry, cha[4])
        # Iron tie-plates & rail spikes at each sleeper intersection
        for sx in sleeper_xs:
            c.px(sx, ry - 1, cha[3])
            c.px(sx + 3, ry + 1, cha[2])
            c.px(sx + 1, ry, stl[5])

    return c


# ---------------------------------------------------------------------------
# Batch Registry & Strict Verification + 4x QA Preview Sheet
# ---------------------------------------------------------------------------
ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wl-w03-min-crt", 3, 2, "Class B", make_min_crt),
    ("wl-w03-min-cht", 3, 3, "Class A", make_min_cht),
    ("wl-w03-min-crs", 4, 3, "Class A", make_min_crs),
    ("wl-w03-min-dyn", 2, 2, "Class C", make_min_dyn),
    ("wl-w03-min-drl", 2, 3, "Class A", make_min_drl),
    ("wl-w03-min-tbl", 3, 2, "Class B", make_min_tbl),
    ("wl-w03-min-lnt", 2, 3, "Class A", make_min_lnt),
    ("wl-w03-min-ore", 3, 2, "Class C", make_min_ore),
    ("wl-w03-min-hst", 3, 3, "Class A", make_min_hst),
    ("wl-w03-min-trk", 3, 2, "Class D (decal)", make_min_trk),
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
    cell_w, cell_h = 312, 326
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 23, 35, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "Wasteland Ruins wl03_desert_mutant_nomad - Batch wl03_b08 Canyon Mine & Quarry Gear (4x QA + 1x | wasteland-ruins.json)",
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
            outline=(62, 72, 87, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (256 - sp4.height) // 2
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
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 12
        iy = y0 + cell_h - sh - 10
        draw.rectangle(
            [ix - 2, iy - 2, ix + sw + 1, iy + sh + 1],
            fill=(36, 43, 54, 255),
            outline=(96, 106, 116, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wl-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(233, 242, 251, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(161, 174, 186, 255))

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
        assert rep.ok, f"{item_id}: {rep.errors}"
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
