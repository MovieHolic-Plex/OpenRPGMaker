#!/usr/bin/env python3
"""1-Pass pixel-art generator for PI02 batch pi02_b04.

Slug: pi02_tropical_lagoon_wreck_jungle / Batch: pi02_b04
Title: 해적 은신처 야영지 천막·모닥불·꼬치구이·해먹·보물삽 (10)
Palette: harness/object-gen-v2/palettes/pirate-isles.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top-left sunlight, post-outline flame/gold highlights)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "pirate-isles.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "pi02_b04"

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
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to pirate-isles.json RGBA tuples."""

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
            self.buf[y, x] = col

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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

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

    def poly(self, pts: list[tuple[float, float]], col: RGBA) -> None:
        if len(pts) < 3:
            return
        ys = [p[1] for p in pts]
        y_min = max(0, int(math.floor(min(ys))))
        y_max = min(self.h - 1, int(math.ceil(max(ys))))
        n = len(pts)
        for y in range(y_min, y_max + 1):
            py = y + 0.5
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= py < y2) or (y2 <= py < y1):
                    t = (py - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for k in range(0, len(xs) - 1, 2):
                xa = max(0, int(math.ceil(xs[k] - 0.5)))
                xb = min(self.w - 1, int(math.floor(xs[k + 1] - 0.5)))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_under(self, x0: int, x1: int, y0: int, y1: int, col: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

    def outline_silhouette(self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None) -> None:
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
# 1. pi-w02-cmp-tnt (4x3 = 64x48, Class C)
# Makeshift pirate castaway camp tent rigged from patched cream ship sails, lashed oars, and rope stakes.
# ---------------------------------------------------------------------------
def make_cmp_tnt() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    cr = R["cream"]
    kn = R["kinari"]
    rd = R["red"]
    tl = R["teal"]
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    st = R["straw"]
    yl = R["yellow"]
    ink = R["ink"][0]

    # Woven straw ground mat & dark tent opening interior (x=12..49, y=22..41)
    c.poly([(13, 38), (22, 34), (44, 34), (50, 40), (16, 41)], st[3])
    c.poly([(15, 39), (24, 15), (36, 39)], dw[0])
    # Cozy castaway gear inside tent opening: rolled red blanket & small supply box
    c.ellipse(24, 36, 4.2, 2.2, rd[2])
    c.hline(22, 26, 35, rd[4])
    c.rect(28, 33, 33, 37, wd[3])
    c.hline(28, 33, 33, cd[4])

    # 3/4 Sloped Sailcloth Tent Right Roof Plane (ridge y=9..12 -> right eave y=33..38, x=24..53)
    c.poly([(24, 11), (47, 9), (54, 33), (35, 39)], cr[4])
    # Sunlit upper roof fabric & stitched fold ribs
    c.poly([(25, 11), (46, 9), (50, 21), (30, 24)], cr[5])
    for rx0, rx1 in ((31, 41), (38, 47)):
        c.line(rx0, 10, rx1, 35, kn[2])
    # Stitched crimson pirate cloth patch & teal canvas patch on sail roof!
    c.poly([(33, 15), (40, 14), (42, 21), (35, 22)], rd[3])
    c.line(33, 15, 40, 14, rd[4])
    for px_s in (33, 36, 39):
        c.px(px_s, 14, st[5])  # Coarse rope stitches
        c.px(px_s + 2, 22, st[5])
    c.poly([(43, 23), (49, 22), (51, 29), (45, 30)], tl[3])

    # Left Sailcloth Flap Slope & Tied-Back Entrance Flap (x=9..25, y=11..39)
    c.poly([(24, 11), (10, 34), (16, 39), (21, 26)], cr[3])
    c.poly([(24, 12), (17, 26), (21, 38), (23, 27)], cr[5])  # Folded-back cream lapel

    # Ridge horizontal ship spar + crossed wooden boat oars lashed at front peak!
    c.line(24, 10, 48, 8, cd[5])
    c.line(24, 11, 48, 9, fw[3])
    # Front crossed oars supporting the A-frame (oars show wide paddle blades at top!)
    c.line(17, 41, 27, 5, fw[4])
    c.line(33, 41, 21, 5, cd[4])
    c.rect(26, 4, 28, 7, cd[5])  # Right oar blade tip
    c.rect(20, 4, 22, 7, fw[4])  # Left oar blade tip
    # Hemp rope lashing at oar crossing (24, 11)
    c.rect(23, 10, 25, 12, st[4])

    # Stretched guy-ropes & wooden sand stakes at left (x=4..10) & right (x=54..59)
    c.line(11, 33, 5, 39, st[4])
    c.vline(5, 37, 41, wd[3])
    c.px(5, 37, cd[5])

    c.line(53, 32, 59, 38, st[3])
    c.vline(59, 36, 40, wd[3])
    c.px(59, 36, cd[5])

    c.shadow_under(10, 54, 40, 42, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 2. pi-w02-cmp-fir (2x2 = 32x32, Class B)
# Ring of beach stones crackling with warm driftwood campfire flames roasting skewered fish on sticks.
# ---------------------------------------------------------------------------
def make_cmp_fir() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    pv = R["pavement"]
    wd = R["wood"]
    dw = R["darkwood"]
    cd = R["cedar"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    tl = R["teal"]
    ink = R["ink"][0]

    # Ash bed & 3/4 oval ring of rounded coastal stones (cx=16, cy=21, rx=10, ry=5.5)
    c.ellipse(16, 21, 9.5, 5.0, dw[1])
    stones = [
        (8, 18), (12, 16), (16, 16), (20, 16), (24, 18),
        (7, 21), (25, 21), (9, 24), (13, 25), (18, 25), (22, 24),
    ]
    for sx, sy in stones:
        c.rect(sx - 1, sy - 1, sx + 2, sy + 1, st[2])
        c.hline(sx - 1, sx + 1, sy - 1, st[4])
        c.px(sx, sy - 1, st[5])
        c.hline(sx - 1, sx + 2, sy + 1, pv[1])

    # Crossed charred driftwood fuel logs inside stone ring
    c.line(10, 22, 22, 18, wd[3])
    c.line(10, 18, 22, 22, dw[2])
    c.line(11, 21, 19, 18, cd[4])

    # Two angled wooden roasting skewers planted outside stone ring leaning toward fire!
    # Left skewer roasting a plump silver-blue & golden-seared reef fish (x=4..12, y=9..23)
    c.line(4, 22, 12, 10, cd[4])
    c.poly([(7, 15), (11, 11), (13, 13), (9, 17)], tl[3])
    c.line(8, 14, 11, 11, R["coolwhite"][4])
    c.px(9, 15, og[4])  # Golden grill sear mark
    c.px(7, 16, tl[4])  # Fish tail fin

    # Right skewer roasting a golden-brown fish (x=20..28, y=10..23)
    c.line(28, 22, 20, 10, cd[4])
    c.poly([(20, 13), (22, 11), (25, 15), (23, 17)], og[3])
    c.line(21, 12, 24, 15, yl[4])
    c.px(25, 16, og[4])

    # Campfire flame silhouette base (red/orange body before outline)
    c.poly([(11, 20), (13, 11), (16, 6), (19, 10), (21, 20)], rd[3])
    c.poly([(12, 20), (14, 12), (16, 8), (18, 12), (20, 20)], og[4])

    c.shadow_under(6, 26, 26, 27, pv[0])
    c.outline_silhouette(ink)

    # Post-outline glowing campfire flame core, dancing sparks & glowing red coals!
    c.poly([(13, 19), (15, 11), (16, 8), (17, 12), (19, 19)], og[5])
    c.poly([(14, 19), (15, 14), (16, 11), (17, 15), (18, 19)], yl[5])
    c.vline(16, 14, 18, R["white"][6])
    c.px(14, 21, rd[4])
    c.px(18, 21, og[5])
    c.px(15, 5, og[5])
    c.px(18, 7, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. pi-w02-cmp-hmk (3x2 = 48x32, Class B)
# Relaxed turquoise-and-cream striped woven cloth hammock slung between twin driftwood camp posts.
# ---------------------------------------------------------------------------
def make_cmp_hmk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    cr = R["cream"]
    tl = R["teal"]
    st = R["straw"]
    yl = R["yellow"]
    ink = R["ink"][0]

    # Sandy anchor mounds around both driftwood posts
    c.ellipse(7, 25, 4.5, 2.2, yl[3])
    c.ellipse(40, 25, 4.5, 2.2, yl[3])

    # Left & Right sturdy gnarled driftwood posts (x=6..8 and x=39..41, y=6..26)
    for px0 in (6, 39):
        c.rect(px0, 6, px0 + 2, 25, wd[3])
        c.vline(px0, 6, 25, cd[5])
        c.vline(px0 + 1, 6, 25, fw[3])
        c.px(px0 + 1, 5, cd[5])
        # Rope lashing collar near top of post (y=10..12)
        c.rect(px0 - 1, 10, px0 + 3, 12, st[4])
        c.hline(px0 - 1, px0 + 3, 12, st[2])

    # Fanning braided suspension rope clews connecting posts to wooden spreader bars
    c.line(9, 11, 14, 14, st[4])
    c.line(9, 12, 13, 18, st[3])
    c.line(38, 11, 33, 14, st[4])
    c.line(38, 12, 34, 18, st[3])

    # Left & right cedar spreader bars ( tilted in 3/4 view )
    c.line(14, 13, 12, 19, cd[5])
    c.line(33, 13, 35, 19, cd[5])

    # 3/4 Sagging Turquoise-and-Cream Striped Woven Cloth Hammock Bed (x=13..34, y=13..23)
    for x in range(13, 35):
        u = (x - 23.5) / 11.0  # -1..1
        sag = int(round(4.5 * (1.0 - u * u)))
        y_top = 13 + sag
        y_bot = 18 + sag
        stripe_teal = ((x - 13) // 3) % 2 == 0
        ramp = tl if stripe_teal else cr
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = ramp[5]
            elif y < y_bot - 1:
                col = ramp[4] if x < 26 else ramp[3]
            else:
                col = ramp[2]
            c.px(x, y, col)
        # Hanging woven macrame fringe along front lower edge!
        if x % 2 == 0:
            c.px(x, y_bot + 1, cr[4])

    # Ground drop shadow directly beneath suspended hammock + posts
    c.shadow_under(13, 34, 26, 27, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. pi-w02-cmp-log (3x1 = 48x16, Class A)
# Smooth sun-bleached driftwood log camp bench notched to seat pirates around a beach fire.
# ---------------------------------------------------------------------------
def make_cmp_log() -> Canvas:
    c = Canvas(3, 1)  # 48x16
    cd = R["cedar"]
    cr = R["cream"]
    fw = R["floorwood"]
    wd = R["wood"]
    dw = R["darkwood"]
    ink = R["ink"][0]

    # Two notched dark-wood support chocks under bench ends (x=9..13, x=34..38, y=10..13)
    for lx in (9, 34):
        c.rect(lx, 10, lx + 4, 13, wd[2])
        c.vline(lx, 10, 13, fw[3])

    # Split half-cylinder sun-bleached driftwood bench (x=4..43, y=3..11)
    # 3/4 Flat adze-hewn seating top plane (y=3..6)
    c.poly([(6, 3), (42, 3), (43, 6), (4, 6)], cd[5])
    c.hline(7, 41, 4, cr[5])
    # Subtle wood grain & seating notches on top plane
    c.hline(12, 22, 5, cd[4])
    c.hline(28, 38, 5, cd[4])

    # Rounded weathered driftwood front bark face (y=7..11)
    for y, col in ((7, cd[4]), (8, cd[3]), (9, wd[3]), (10, wd[2])):
        c.hline(4, 43, y, col)
    # Knot and grain lines on front face
    c.hline(15, 25, 8, wd[3])
    c.px(29, 8, dw[2])
    c.px(30, 8, cd[5])

    # Left & Right sawed/weathered log end-grain ovals
    c.ellipse(5, 7, 1.8, 3.2, cd[4])
    c.px(5, 7, wd[2])
    c.ellipse(42, 7, 1.8, 3.2, wd[3])
    c.px(42, 7, dw[1])

    c.shadow_under(6, 41, 13, 14, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 5. pi-w02-cmp-dig (3x2 = 48x32, Class B)
# Freshly dug sandy treasure pit revealing the brass corner of a buried chest beside an iron shovel.
# ---------------------------------------------------------------------------
def make_cmp_dig() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yl = R["yellow"]
    ch = R["cha"]
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    og = R["orange"]
    st = R["steel"]
    ink = R["ink"][0]

    # Broad excavated sandy pit rim on left + tall heaped sand spoil mound on right (x=4..43, y=12..28)
    c.ellipse(17, 20, 12.5, 6.8, yl[3])
    c.ellipse(17, 19, 10.5, 5.2, ch[2])  # Deep shaded pit interior
    c.ellipse(17, 20, 9.5, 4.2, dw[1])   # Pit bottom shadow

    # Half-exposed Buried Pirate Treasure Chest emerging inside pit at angle! (x=11..23, y=14..23)
    c.poly([(11, 18), (19, 15), (23, 18), (15, 21)], fw[3])  # Domed oak chest lid
    c.poly([(11, 19), (15, 21), (15, 24), (11, 22)], wd[2])
    c.poly([(15, 21), (23, 18), (23, 22), (15, 24)], wd[3])
    # Gleaming gold/brass corner bands & lockplate on buried chest!
    c.line(11, 18, 19, 15, yl[4])
    c.line(15, 21, 23, 18, yl[4])
    c.line(15, 17, 19, 19, yl[4])
    c.rect(18, 19, 19, 21, og[4])  # Brass keyhole lockplate

    # Foreground sand lip partially overlapping bottom of chest so it looks genuinely buried in pit!
    c.poly([(7, 23), (15, 23), (24, 21), (27, 24), (19, 27), (9, 26)], yl[3])
    c.hline(10, 22, 24, yl[4])

    # Heaped conical excavated sand mound on right (x=25..43, y=14..27)
    c.poly([(25, 24), (31, 15), (36, 15), (43, 24), (39, 27), (27, 27)], yl[3])
    c.poly([(27, 23), (31, 15), (34, 15), (34, 24)], yl[4])
    c.line(31, 15, 28, 21, yl[5])

    # Iron-bladed wooden D-handle Shovel planted diagonally into the sand mound! (x=31..40, y=3..22)
    # Pointed steel shovel blade embedded in sand at (32..36, 15..20)
    c.poly([(31, 16), (36, 17), (35, 21), (31, 20)], st[3])
    c.vline(32, 16, 20, st[5])
    # Wooden shaft rising up-right to D-grip handle (34,16 -> 38,5)
    c.line(34, 16, 38, 6, fw[4])
    c.line(35, 16, 39, 6, wd[2])
    # Wooden D-grip at top (x=36..41, y=3..6)
    c.hline(37, 41, 4, cd[5])
    c.vline(37, 4, 6, cd[4])
    c.vline(41, 4, 6, wd[3])
    c.hline(37, 41, 6, wd[3])

    c.outline_silhouette(ink)
    # Post-outline golden chest corner gleam
    c.px_if_opaque(15, 20, yl[5])
    c.px_if_opaque(18, 19, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. pi-w02-cmp-wat (2x2 = 32x32, Class B)
# Castaway rainwater catchment barrel topped with angled palm-frond funnel and wooden ladle.
# ---------------------------------------------------------------------------
def make_cmp_wat() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    st = R["steel"]
    gl = R["glass"]
    gn = R["green"]
    fl = R["foliage"]
    ink = R["ink"][0]

    # Stout 3/4 oak rainwater barrel (cx=15, y=13..28)
    for y in range(14, 28):
        bulge = 1 if 18 <= y <= 24 else 0
        x0, x1 = 8 - bulge, 22 + bulge
        for x in range(x0, x1 + 1):
            stave = (x - 8) % 3 == 0
            if stave:
                col = wd[1]
            elif x < 13:
                col = fw[4]
            elif x < 18:
                col = fw[3]
            else:
                col = wd[2]
            c.px(x, y, col)
    # Rusted iron barrel hoops
    for hy in (16, 24):
        b = 1 if 18 <= hy <= 24 else 0
        c.hline(8 - b, 22 + b, hy, st[2])
        c.hline(9 - b, 15, hy, st[4])

    # Open 3/4 barrel rim filled with fresh clear rainwater! (cx=15, cy=13)
    c.ellipse(15, 13, 7.2, 2.8, cd[4])
    c.ellipse(15, 13, 5.8, 2.0, gl[4])
    c.hline(12, 17, 12, gl[6])

    # Angled funnel woven from jagged green tropical palm leaves + bamboo chute feeding into barrel! (x=10..27, y=3..13)
    # Bamboo support tripod sticks holding the funnel above barrel
    c.line(10, 13, 14, 5, gn[3])
    c.line(20, 13, 23, 6, fl[2])
    # Jagged multi-frond palm-leaf catchment trough sloping down-left into barrel center (15, 12)
    c.poly([(14, 7), (24, 3), (27, 7), (17, 11)], gn[3])
    c.line(15, 7, 24, 3, gn[5])
    # Serrated palm leaflet teeth sticking out along upper & lower funnel edges (NEVER smooth!)
    for tx, ty, col in ((17, 4, gn[4]), (20, 3, gn[5]), (23, 2, gn[5]), (26, 4, gn[4]), (27, 8, fl[3]), (23, 9, fl[2]), (19, 10, fl[2])):
        c.px(tx, ty, col)
    # Dripping rainwater droplet falling from bamboo funnel spout into barrel water!
    c.line(18, 9, 15, 11, gn[4])
    c.px(15, 12, R["white"][6])

    # Wooden drinking ladle hooked over front-left barrel rim (x=6..9, y=13..21)
    c.vline(7, 13, 19, cd[5])
    c.rect(6, 19, 8, 21, fw[4])

    c.shadow_under(8, 23, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 7. pi-w02-cmp-tbl (2x2 = 32x32, Class B)
# Improvised pirate camp barrel table weighted with a cutlass, spyglass, and candle over a treasure map.
# ---------------------------------------------------------------------------
def make_cmp_tbl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    st = R["steel"]
    cr = R["cream"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    tl = R["teal"]
    ink = R["ink"][0]

    # Heavy oak rum barrel base under tabletop (x=8..23, y=15..28)
    for y in range(15, 28):
        b = 1 if 19 <= y <= 24 else 0
        for x in range(9 - b, 23 + b):
            if (x - 9) % 3 == 0:
                col = wd[1]
            elif x < 15:
                col = fw[3]
            else:
                col = wd[2]
            c.px(x, y, col)
    for hy in (18, 24):
        b = 1 if 19 <= hy <= 24 else 0
        c.hline(9 - b, 22 + b, hy, st[2])
        c.hline(9 - b, 15, hy, st[4])

    # Wide circular 3/4 ship-plank tabletop resting on barrel (cx=16, cy=12, rx=11.5, ry=5.5)
    c.ellipse(16, 13, 11.5, 5.5, wd[2])
    c.ellipse(16, 12, 11.5, 5.2, fw[4])
    c.hline(7, 25, 11, cd[3])
    c.hline(6, 26, 14, cd[3])

    # Unrolled cream parchment Treasure Map spread across tabletop (x=9..23, y=9..15)
    c.poly([(10, 9), (22, 9), (23, 15), (9, 15)], cr[5])
    c.hline(10, 21, 9, cr[6])
    # Tiny teal lagoon coastline & red 'X' drawn on map!
    c.line(12, 11, 16, 13, tl[3])
    c.px(19, 12, rd[3])
    c.px(20, 13, rd[3])
    c.px(20, 12, rd[4])
    c.px(19, 13, rd[4])

    # Curved steel Pirate Cutlass + gold D-guard weighting left edge of map (x=7..14, y=10..15)
    c.line(8, 14, 14, 10, st[5])
    c.line(8, 15, 14, 11, st[3])
    c.rect(7, 14, 8, 15, yl[4])  # Brass handguard

    # Brass spyglass at front-right of tabletop (x=18..24, y=14..15)
    c.line(18, 15, 23, 14, yl[4])
    c.px(24, 14, tl[5])  # Glass lens

    # Melted wax candle stub standing on upper-right edge of table (x=21..23, y=5..10)
    c.rect(21, 7, 23, 10, cr[5])
    c.vline(21, 7, 10, cr[6])
    c.px(22, 5, og[4])
    c.px(22, 6, yl[5])

    c.shadow_under(8, 24, 28, 29, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline bright candle flame & cutlass steel glint!
    c.px(22, 5, og[5])
    c.px(22, 6, R["white"][6])
    c.px_if_opaque(11, 12, R["white"][6])
    return c


# ---------------------------------------------------------------------------
# 8. pi-w02-cmp-trc (1x3 = 16x48, Class A)
# Tall lashed bamboo island camp tiki torch blazing bright amber flame below a small bone charm.
# ---------------------------------------------------------------------------
def make_cmp_trc() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    gn = R["green"]
    md = R["midori"]
    st = R["straw"]
    ch = R["cha"]
    cr = R["cream"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ink = R["ink"][0]

    # Sandy stake mound at base (cx=8, cy=43)
    c.ellipse(8, 43, 4.2, 2.0, yl[3])

    # Tall segmented bamboo torch pole (x=7..9, y=18..43)
    for y in range(18, 44):
        if y in (24, 31, 38):
            c.hline(6, 9, y, st[4])
        else:
            c.px(7, y, gn[4])
            c.px(8, y, md[4])
            c.px(9, y, md[2])

    # Woven wicker oil fuel basket & diagonal bamboo struts near top (x=5..11, y=12..19)
    c.poly([(5, 13), (11, 13), (9, 19), (7, 19)], ch[4])
    for wy in (14, 16, 18):
        c.hline(6, 10, wy, st[4] if wy == 14 else ch[5])
    c.hline(5, 11, 13, st[4])  # Braided upper collar

    # Crimson cord & tiny bleached skull/bone charm dangling below basket! (x=6..10, y=20..24)
    c.hline(6, 9, 20, rd[3])
    c.rect(7, 21, 9, 23, cr[5])
    c.px(7, 21, cr[6])
    c.px(7, 22, ink)  # Tiny skull eye sockets
    c.px(9, 22, ink)

    # Blazing tall tiki flame body (x=5..11, y=3..12)
    c.poly([(6, 12), (5, 8), (8, 3), (11, 8), (10, 12)], rd[3])
    c.poly([(6, 12), (6, 8), (8, 5), (10, 9), (9, 12)], og[4])

    c.shadow_under(5, 11, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # Post-outline brilliant amber-gold tiki flame core & flying sparks!
    c.poly([(7, 12), (7, 8), (8, 5), (9, 9), (9, 12)], og[5])
    c.vline(8, 7, 12, yl[5])
    c.vline(8, 9, 11, R["white"][6])
    c.px(6, 3, og[5])
    c.px(10, 4, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. pi-w02-cmp-sig (3x2 = 48x32, Class B)
# Stacked timber-and-palm-frond coastal signal pyre smoldering with glowing red embers and pale smoke.
# ---------------------------------------------------------------------------
def make_cmp_sig() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wd = R["wood"]
    dw = R["darkwood"]
    fw = R["floorwood"]
    cd = R["cedar"]
    gn = R["green"]
    fl = R["foliage"]
    st = R["stone"]
    cw = R["coolwhite"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    ink = R["ink"][0]

    # Charred coal & ash bed on beach sand (cx=24, cy=24)
    c.ellipse(24, 24, 15.5, 4.5, dw[1])

    # Crisscrossed 3-tier Signal Pyre Log Crib (x=10..38, y=14..26)
    # Tier 1 bottom logs (angled left/right)
    c.poly([(10, 24), (36, 22), (37, 25), (11, 27)], wd[3])
    c.line(10, 24, 36, 22, fw[4])
    # Tier 2 cross-logs
    for lx in (14, 20, 26, 32):
        c.rect(lx, 19, lx + 2, 24, fw[3])
        c.vline(lx, 19, 24, cd[5])
    # Tier 3 upper logs converging toward peak
    c.poly([(13, 19), (34, 18), (35, 20), (14, 21)], wd[4])
    c.line(13, 19, 34, 18, cd[5])
    c.line(17, 19, 23, 12, fw[4])
    c.line(31, 19, 25, 12, wd[3])
    c.line(24, 20, 24, 11, cd[5])

    # Serrated green & dried palm fronds layered over pyre to make thick white signal smoke!
    for fx0, fy0, dx, dy, col_a, col_b in (
        (22, 16, -9, 3, gn[3], fl[2]),
        (26, 16, 9, 3, gn[2], fl[1]),
        (23, 14, -6, -2, gn[4], gn[2]),
        (25, 14, 6, -2, R["straw"][4], R["straw"][2]),
    ):
        c.line(fx0, fy0, fx0 + dx, fy0 + dy, col_a)
        for s in (2, 4, 6):
            px = fx0 + int(dx * s / 8)
            py = fy0 + int(dy * s / 8)
            c.px(px, py - 1, col_a)
            c.px(px, py + 1, col_b)

    # Billowing pale signal-smoke puffs rising from top of pyre (x=19..31, y=2..12)
    smoke_puffs = [(24, 10, 4.0, 2.5, cw[3]), (22, 7, 3.8, 2.5, cw[4]), (26, 5, 3.5, 2.2, cw[5]), (24, 3, 2.5, 1.5, R["white"][6])]
    for sx, sy, rx, ry, scol in smoke_puffs:
        c.ellipse(sx, sy, rx, ry, scol)

    c.shadow_under(10, 38, 27, 28, st[1])
    c.outline_silhouette(ink)

    # Post-outline glowing red-orange smoldering embers deep inside the log crib!
    for ex, ey, ecol in (
        (18, 22, rd[4]), (19, 22, og[5]), (23, 22, yl[5]), (24, 22, og[5]),
        (28, 22, rd[4]), (22, 18, og[4]), (25, 17, yl[5]), (24, 16, og[5]),
    ):
        c.px(ex, ey, ecol)
    return c


# ---------------------------------------------------------------------------
# 10. pi-w02-cmp-rug (3x2 = 48x32, Class B, decal=True)
# Flat woven reed-and-crimson-stripe island camp floor mat spread over beach sand.
# ---------------------------------------------------------------------------
def make_cmp_rug() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["straw"]
    yl = R["yellow"]
    ch = R["cha"]
    rd = R["red"]
    tl = R["teal"]
    ink = R["ink"][0]

    # 3/4 Perspective trapezoid reed floor mat lying completely flat on sand (x=6..41, y=6..26)
    x_top_l, x_top_r = 9, 38
    x_bot_l, x_bot_r = 5, 42
    y_top, y_bot = 6, 26

    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / (y_bot - y_top)
        xl = int(round(x_top_l + (x_bot_l - x_top_l) * t))
        xr = int(round(x_top_r + (x_bot_r - x_top_r) * t))

        for x in range(xl, xr + 1):
            if y == y_top or y == y_bot or x == xl or x == xr:
                c.px(x, y, ch[2] if y < y_bot else ink)
                continue
            # Woven crimson & turquoise decorative horizontal bands near top & bottom
            if y in (y_top + 2, y_top + 3, y_bot - 3, y_bot - 2):
                diamond = ((x + y) % 4 == 0)
                c.px(x, y, yl[4] if diamond else rd[3])
            elif y in (y_top + 4, y_bot - 4):
                c.px(x, y, tl[3] if x % 2 == 0 else tl[4])
            # Center geometric tribal diamond motif (y=13..18, x=20..27)
            elif abs(x - 23.5) + abs(y - 16.0) * 1.4 <= 4.6:
                inner = abs(x - 23.5) + abs(y - 16.0) * 1.4 <= 2.2
                c.px(x, y, yl[5] if inner else rd[3])
            else:
                # Natural herringbone woven golden-reed mat texture
                herr = ((x + (y % 3)) % 3 == 0)
                lit_half = (x + y) < 42
                if herr:
                    c.px(x, y, yl[4] if lit_half else st[3])
                else:
                    c.px(x, y, st[4] if lit_half else st[2])

        # Short knotted reed fringes sticking out from left & right ends!
        if y % 2 == 1:
            c.hline(xl - 2, xl - 1, y, st[4])
            c.hline(xr + 1, xr + 2, y, st[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("pi-w02-cmp-tnt", 4, 3, "Class C", make_cmp_tnt),
    ("pi-w02-cmp-fir", 2, 2, "Class B", make_cmp_fir),
    ("pi-w02-cmp-hmk", 3, 2, "Class B", make_cmp_hmk),
    ("pi-w02-cmp-log", 3, 1, "Class A", make_cmp_log),
    ("pi-w02-cmp-dig", 3, 2, "Class B", make_cmp_dig),
    ("pi-w02-cmp-wat", 2, 2, "Class B", make_cmp_wat),
    ("pi-w02-cmp-tbl", 2, 2, "Class B", make_cmp_tbl),
    ("pi-w02-cmp-trc", 1, 3, "Class A", make_cmp_trc),
    ("pi-w02-cmp-sig", 3, 2, "Class B", make_cmp_sig),
    ("pi-w02-cmp-rug", 3, 2, "Class B (decal)", make_cmp_rug),
]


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
    cols, rows = 5, 2
    cell_w, cell_h = 360, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (15, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PI02 Tropical Lagoon, Wreck & Jungle - Batch pi02_b04 Castaway Camp, Fire & Treasure Dig (4x QA | pirate-isles.json)",
        fill=(235, 244, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 36, 48, 255),
            outline=(64, 92, 108, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 288
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 54, 68, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 66, 82, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(70, 96, 114, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(70, 96, 114, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 134, 154, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(32, 46, 58, 255), outline=(104, 144, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("pi-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 245, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 192, 206, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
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

    verify_against_catalog(BATCH_KEY, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
