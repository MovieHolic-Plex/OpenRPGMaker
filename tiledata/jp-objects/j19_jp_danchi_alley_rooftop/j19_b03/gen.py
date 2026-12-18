#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J19 batch j19_b03.

Theme: 일본 좁은 골목(Roji) 화분·계량기·실외기·길고양이 (10 sprites)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, #000000=0px)
"""
from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            rgb = (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((rgb[0], rgb[1], rgb[2], 255))
        ramps[name] = cols
    return ramps


P = load_ramps()


class Canvas:
    """Exact-grid RGBA pixel canvas with strictly locked palette colors and binary alpha."""

    def __init__(self, w_tiles: int, h_tiles: int) -> None:
        self.w = w_tiles * 16
        self.h = h_tiles * 16
        self.buf = np.zeros((self.h, self.w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b, a = self.buf[y, x]
            return (int(r), int(g), int(b), int(a))
        return TRANSPARENT

    def px_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, c)

    def box(self, x0: int, y0: int, x1: int, y1: int, fill: RGBA, border: RGBA | None = None) -> None:
        self.rect(x0, y0, x1, y1, fill)
        if border is not None:
            self.hline(x0, x1, y0, border)
            self.hline(x0, x1, y1, border)
            self.vline(x0, y0, y1, border)
            self.vline(x1, y0, y1, border)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, c)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA, only_empty: bool = False) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(rx, 0.01)
                ny = (y - cy) / max(ry, 0.01)
                if nx * nx + ny * ny <= 1.0:
                    if only_empty:
                        self.px_if_empty(x, y, c)
                    else:
                        self.px(x, y, c)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA | None = None) -> None:
        col = c if c is not None else P["pavement"][0]
        self.ellipse(cx, cy, rx, ry, col, only_empty=True)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(out_path)


def draw_floret_cluster(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    petal_ramp: Sequence[RGBA],
    leaf_ramp: Sequence[RGBA],
    seed: int = 0,
) -> None:
    """Draw a multi-clustered hydrangea/geranium bush with serrated leaf base & sunlit florets."""
    # Outer leafy cushion (serrated irregular edge, never a smooth circle)
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 2, rx + 3):
            dist = (dx * dx) / max(1, (rx + 1.4) ** 2) + (dy * dy) / max(1, (ry + 1.0) ** 2)
            jagged = ((dx * 7 + dy * 13 + seed) % 5) * 0.09
            if dist <= 1.02 - jagged:
                if dx + dy < -2:
                    lc = leaf_ramp[4]
                elif dx + dy < 1:
                    lc = leaf_ramp[3]
                elif dy > ry - 1 or dx > rx - 1:
                    lc = leaf_ramp[1]
                else:
                    lc = leaf_ramp[2]
                cv.px(cx + dx, cy + dy, lc)
    # Individual 2-3px floret puffs arranged asymmetrically
    offsets = [
        (-rx + 2, -1, 1),
        (-1, -ry + 1, 2),
        (rx - 2, 0, 1),
        (0, 0, 2),
        (-2, 2, 1),
        (2, 2, 0),
        (1, -2, 2),
    ]
    for idx, (ox, oy, bright_bias) in enumerate(offsets):
        fx, fy = cx + ox, cy + oy
        # 2x2 / cross floret with top-left sunlit petal & shaded lower-right petal
        c_hi = petal_ramp[min(len(petal_ramp) - 1, 3 + bright_bias)]
        c_mid = petal_ramp[min(len(petal_ramp) - 1, 2 + bright_bias)]
        c_sh = petal_ramp[max(0, 1 + bright_bias - 1)]
        cv.px(fx, fy, c_hi)
        cv.px(fx - 1, fy, c_hi if (idx % 2 == 0) else c_mid)
        cv.px(fx, fy - 1, c_hi)
        cv.px(fx + 1, fy, c_mid)
        cv.px(fx, fy + 1, c_sh)
        if idx % 2 == 0:
            cv.px(fx + 1, fy + 1, leaf_ramp[1])


# ==============================================================================
# 1. jp-j19-roji-pot-cluster (4x2 = 64x32, Class B)
# "Dense charming Japanese back-alley cluster of mismatched terracotta pots,
#  blooming hydrangeas, and trailing ivy."
# ==============================================================================
def gen_roji_pot_cluster() -> Canvas:
    cv = Canvas(4, 2)  # 64x32
    wood = P["wood"]
    cedar = P["cedar"]
    brick = P["brick"]
    soil = P["soil"]
    fol = P["foliage"]
    grn = P["green"]
    moss = P["moss"]
    blu = P["blue"]
    nav = P["navy"]
    pnk = P["pink"]
    red = P["red"]
    yel = P["yellow"]
    org = P["orange"]
    kaw = P["kawara"]
    teal = P["teal"]
    stn = P["stone"]
    pav = P["pavement"]
    cw = P["coolwhite"]
    crm = P["cream"]

    # Ground contact shadows hugging the irregular pot cluster
    cv.shadow_ellipse(13, 28, 11, 2.5, pav[0])
    cv.shadow_ellipse(32, 29, 12, 2.5, pav[0])
    cv.shadow_ellipse(51, 29, 11, 2.5, pav[0])
    cv.rect(6, 28, 59, 30, pav[0])

    # --- A. Left-rear weathered cedar plant bench (x=3..22, y=16..28) ---
    # Back & side legs
    cv.rect(5, 20, 7, 27, wood[2])
    cv.vline(5, 20, 27, wood[1])
    cv.rect(18, 20, 20, 27, wood[2])
    cv.vline(20, 20, 27, wood[0])
    cv.hline(7, 18, 24, wood[1])  # horizontal stretcher bar
    cv.hline(7, 18, 23, wood[3])
    # 3/4 Top wooden plank (4px top + 1px front edge + 1px eave shadow)
    cv.box(3, 15, 22, 19, cedar[3], wood[1])
    cv.hline(4, 21, 16, cedar[5])
    cv.hline(4, 21, 17, cedar[4])
    cv.hline(4, 21, 18, cedar[2])  # plank groove
    cv.hline(4, 21, 19, cedar[5])  # crisp front lip
    cv.hline(4, 21, 20, wood[0])   # under-eave shadow

    # Pot 1 (on left of bench, x=4..12, y=10..16): Glazed blue-and-white hibachi pot
    cv.rect(5, 11, 11, 16, blu[2])
    cv.vline(5, 11, 16, nav[0])
    cv.vline(11, 11, 16, nav[0])
    cv.vline(6, 11, 16, blu[4])
    cv.vline(7, 11, 16, blu[3])
    cv.hline(6, 10, 13, cw[4])     # white ceramic band
    cv.px(7, 13, blu[3])
    cv.px(9, 13, blu[3])
    cv.hline(4, 12, 10, blu[4])    # rolled top rim
    cv.px(4, 10, nav[0])
    cv.px(12, 10, nav[0])
    # Blue hydrangea bush overflowing Pot 1
    draw_floret_cluster(cv, 8, 6, 5, 4, blu, fol, seed=3)
    cv.px(6, 4, cw[5])
    cv.px(10, 5, nav[4])

    # Pot 2 (on right of bench, x=14..21, y=11..16): Small terracotta pot + cascading ivy
    cv.rect(14, 12, 20, 16, brick[3])
    cv.vline(14, 12, 16, brick[1])
    cv.vline(15, 12, 16, brick[5])
    cv.vline(20, 12, 16, brick[1])
    cv.hline(13, 21, 11, brick[5])
    cv.px(13, 11, brick[1])
    cv.px(21, 11, brick[1])
    draw_floret_cluster(cv, 17, 7, 4, 3, pnk, fol, seed=11)
    cv.px(16, 6, crm[6])

    # Trailing ivy vines cascading over the bench front from Pot 2
    ivy_pts = [
        (15, 16, fol[3]), (16, 17, fol[4]), (15, 18, fol[2]), (16, 19, grn[4]),
        (15, 20, fol[3]), (14, 21, fol[4]), (15, 22, fol[2]), (14, 23, grn[3]),
        (19, 16, fol[2]), (18, 17, fol[4]), (19, 18, grn[3]), (18, 19, fol[2]),
        (19, 20, fol[4]), (19, 21, fol[1]),
    ]
    for ix, iy, ic in ivy_pts:
        cv.px(ix, iy, ic)

    # --- B. Right-rear tall dark glazed urn pot (x=42..55, y=12..27) ---
    cv.ellipse(48.5, 25.5, 5.5, 2.0, kaw[1])
    for y in range(14, 26):
        inset = 1 if y > 22 else 0
        x0, x1 = 43 + inset, 54 - inset
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c = kaw[0]
            elif x == x0 + 1:
                c = teal[3]
            elif x <= x0 + 3:
                c = teal[4] if y < 19 else teal[3]
            elif x <= x0 + 6:
                c = teal[2]
            else:
                c = kaw[1]
            cv.px(x, y, c)
    # 3/4 elliptical ceramic mouth (4px tall)
    cv.ellipse(48.5, 13.5, 6.2, 2.2, kaw[0])
    cv.ellipse(48.5, 13.5, 5.2, 1.5, teal[4])
    cv.ellipse(48.5, 13.7, 4.0, 1.0, soil[1])
    # Lush broad-leaf aralia / hosta + trailing ivy in tall urn
    draw_floret_cluster(cv, 48, 8, 6, 4, grn, fol, seed=7)
    # Distinct broad sunlit leaves
    for lx, ly in [(44, 5), (45, 4), (48, 3), (49, 4), (52, 5), (53, 6), (43, 8), (54, 9)]:
        cv.px(lx, ly, fol[5])
        cv.px(lx, ly + 1, fol[4])
    # Ivy trailing down left & right of glazed pot
    for vx, vy, vc in [
        (43, 15, fol[4]), (42, 16, fol[3]), (43, 17, grn[4]), (42, 18, fol[2]), (42, 19, fol[4]),
        (54, 15, fol[3]), (55, 16, fol[4]), (54, 17, fol[2]), (55, 18, grn[3]), (55, 19, fol[1]),
    ]:
        cv.px(vx, vy, vc)

    # --- C. Center Hero: Wide Terracotta Tub with Big Blooming Hydrangeas (x=21..42, y=3..30) ---
    # Pot body (y=17..29)
    for y in range(17, 30):
        taper = (y - 17) // 5
        x0, x1 = 23 + taper, 40 - taper
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                c = brick[0]
            elif x == x0 + 1:
                c = brick[4]
            elif x <= x0 + 4:
                c = brick[6] if y < 23 else brick[5]
            elif x <= x0 + 9:
                c = brick[4]
            elif x <= x1 - 3:
                c = brick[3]
            else:
                c = brick[1]
            cv.px(x, y, c)
    # Bottom curved rim & damp alley moss flecks
    cv.hline(26, 37, 29, brick[0])
    cv.px(26, 27, moss[2])
    cv.px(27, 28, moss[3])
    cv.px(36, 28, moss[1])
    cv.px(35, 27, moss[2])
    # Rolled 3/4 terracotta collar rim (5px elliptical top, y=14..18)
    cv.ellipse(31.5, 16.0, 9.5, 2.8, brick[0])
    cv.ellipse(31.5, 15.8, 8.6, 2.1, brick[5])
    cv.hline(24, 34, 14, brick[6])
    cv.ellipse(31.5, 16.0, 7.0, 1.3, soil[1])
    cv.hline(25, 38, 18, brick[2])

    # Lush multi-head Japanese Ajisai (hydrangea) canopy above center tub (y=2..16)
    # Dark foliage backing
    for dy in range(-5, 6):
        for dx in range(-11, 12):
            if (dx * dx) / 125.0 + (dy * dy) / 30.0 <= 1.0:
                fx, fy = 31 + dx, 10 + dy
                cv.px(fx, fy, fol[1] if dy > 1 or dx > 3 else fol[2])
    # Serrated individual hydrangea leaves sticking out around & slightly overlapping pot rim
    leaf_tips = [(20, 12), (21, 14), (24, 15), (27, 16), (35, 16), (39, 15), (41, 13), (42, 10), (22, 6), (31, 15)]
    for lx, ly in leaf_tips:
        cv.px(lx, ly, fol[4])
        cv.px(lx + 1, ly, fol[3])
        cv.px(lx, ly + 1, fol[2])
    # Three plump hydrangea flower heads: Sky-Blue (top-left), Violet-Blue (right), Rosy-Pink (front-center)
    draw_floret_cluster(cv, 27, 7, 5, 4, blu, fol, seed=1)
    draw_floret_cluster(cv, 36, 8, 5, 4, nav, fol, seed=5)
    draw_floret_cluster(cv, 31, 11, 5, 3, pnk, fol, seed=9)
    # Extra crisp petal highlights so each hydrangea head sparkles at 1x
    for hx, hy, hc in [
        (25, 5, cw[5]), (27, 4, blu[5]), (28, 6, cw[4]),
        (35, 6, blu[5]), (37, 7, nav[5]), (34, 8, blu[4]),
        (29, 10, pnk[5]), (31, 9, pnk[5]), (32, 11, pnk[4]),
    ]:
        cv.px(hx, hy, hc)

    # --- D. Front-Left Small Round Clay Pot with Spiky Fern/Hosta (x=6..16, y=17..30) ---
    for y in range(22, 30):
        taper = (y - 22) // 4
        x0, x1 = 7 + taper, 15 - taper
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                cv.px(x, y, brick[0])
            elif x <= x0 + 2:
                cv.px(x, y, brick[5])
            elif x <= x0 + 4:
                cv.px(x, y, brick[4])
            else:
                cv.px(x, y, brick[2])
    cv.hline(8, 14, 29, brick[0])
    # 3/4 elliptical rim
    cv.ellipse(11.0, 21.5, 4.6, 1.6, brick[1])
    cv.ellipse(11.0, 21.4, 3.8, 1.1, brick[6])
    cv.ellipse(11.0, 21.6, 2.8, 0.8, soil[1])
    # Arching green fern / hosta blades
    fronds = [
        [(11, 21), (10, 19), (8, 18), (6, 18)],
        [(11, 21), (11, 18), (10, 16), (9, 15)],
        [(11, 21), (12, 18), (13, 16), (14, 16)],
        [(12, 21), (14, 19), (15, 19), (16, 20)],
    ]
    for fi, pts in enumerate(fronds):
        for pi, (px, py) in enumerate(pts):
            col = grn[5] if pi >= 2 and fi < 2 else (grn[4] if pi >= 1 else fol[2])
            cv.px(px, py, col)
            if pi in (1, 2):
                cv.px(px, py + 1, fol[3])

    # --- E. Front-Right Rectangular Stone/Clay Trough with Red Geraniums (x=44..61, y=15..30) ---
    # Trough box (4px 3/4 top rim/soil + 6px front wall)
    cv.box(44, 21, 61, 29, stn[3], stn[0])
    # Top 3/4 rim & dark soil bed (y=21..24)
    cv.rect(45, 21, 60, 24, stn[5])
    cv.rect(46, 22, 59, 23, soil[1])
    cv.hline(45, 60, 24, stn[6])  # bright front stone lip
    cv.hline(45, 60, 25, stn[2])  # eave shadow below lip
    # Front stone texture & moss
    cv.rect(45, 26, 54, 28, stn[4])
    cv.rect(55, 26, 60, 28, stn[2])
    cv.vline(52, 25, 28, stn[1])
    cv.px(46, 28, moss[3])
    cv.px(47, 28, moss[2])
    cv.px(58, 28, moss[2])
    # Geranium leaves & bright vermilion/orange flower umbels (y=15..25, with leaves drooping over rim)
    for gx in range(45, 61):
        cv.px(gx, 21, fol[2] if gx % 2 else fol[3])
        cv.px(gx, 20, fol[3] if gx % 3 else fol[4])
    for dx, dy, dc in [(47, 23, fol[3]), (48, 24, fol[4]), (53, 23, fol[2]), (54, 24, fol[3]), (58, 23, fol[4])]:
        cv.px(dx, dy, dc)
    draw_floret_cluster(cv, 49, 18, 3, 2, red, fol, seed=2)
    draw_floret_cluster(cv, 56, 18, 3, 2, org, fol, seed=4)
    cv.px(48, 16, red[5])
    cv.px(55, 16, org[5])
    cv.px(52, 19, red[4])

    return cv


# ==============================================================================
# 2. jp-j19-roji-rain-barrel (2x3 = 32x48, Class A)
# "Blue plastic Japanese back-alley rainwater collection barrel catching a grey
#  PVC downspout pipe with wooden ladle."
# ==============================================================================
def gen_roji_rain_barrel() -> Canvas:
    cv = Canvas(2, 3)  # 32x48
    blu = P["blue"]
    nav = P["navy"]
    ibu = P["ibushi"]
    stl = P["steel"]
    gls = P["glass"]
    teal = P["teal"]
    cw = P["coolwhite"]
    cedar = P["cedar"]
    wood = P["wood"]
    straw = P["straw"]
    con = P["concrete"]
    pav = P["pavement"]
    yel = P["yellow"]
    red = P["red"]
    moss = P["moss"]

    # Ground contact shadow
    cv.shadow_ellipse(16, 45, 12.5, 2.5, pav[0])
    cv.rect(5, 44, 27, 46, pav[0])

    # --- A. Grey PVC Downspout Pipe along right-rear wall (x=22..27, y=0..18) ---
    for y in range(0, 16):
        cv.px(22, y, ibu[1])
        cv.px(23, y, ibu[6])  # left sunlit PVC highlight
        cv.px(24, y, ibu[5])
        cv.px(25, y, ibu[3])
        cv.px(26, y, ibu[1])
    # Steel wall mounting brackets at y=4..5 and y=11..12
    for by in (4, 11):
        cv.hline(21, 27, by, stl[4])
        cv.hline(21, 27, by + 1, stl[1])
        cv.px(21, by, stl[5])
        cv.px(28, by, stl[2])
        cv.px(28, by + 1, stl[0])
    # Angled 45-degree PVC elbow nozzle pouring left into barrel (y=14..18, x=17..26)
    elbow_rows = [
        (14, 21, 26),
        (15, 19, 25),
        (16, 18, 24),
        (17, 17, 22),
        (18, 17, 20),
    ]
    for ey, ex0, ex1 in elbow_rows:
        for ex in range(ex0, ex1 + 1):
            if ex in (ex0, ex1):
                cv.px(ex, ey, ibu[1])
            elif ex == ex0 + 1:
                cv.px(ex, ey, ibu[6])
            elif ex == ex0 + 2:
                cv.px(ex, ey, ibu[5])
            else:
                cv.px(ex, ey, ibu[3])

    # --- B. Two Concrete Cinder Blocks under the barrel (x=4..25, y=40..46) ---
    # Left block (x=4..14) & Right block (x=15..25)
    cv.box(4, 41, 14, 46, con[3], pav[0])
    cv.box(15, 41, 25, 46, con[2], pav[0])
    cv.hline(5, 13, 42, con[4])
    cv.hline(16, 24, 42, con[3])
    # Hollow cinder-block core slots on front elevation
    for hx in (6, 10, 17, 21):
        cv.rect(hx, 43, hx + 1, 44, pav[0])
    cv.px(5, 45, moss[2])
    cv.px(24, 45, moss[1])

    # --- C. Blue 200L Polyethylene Rainwater Barrel (x=5..24, y=15..43) ---
    # Cylindrical body (y=19..42) with curved bottom ellipse at y=41..43
    for y in range(19, 43):
        for x in range(5, 25):
            # Bottom curvature clip
            if y == 42 and (x < 8 or x > 21):
                continue
            if y == 41 and (x < 6 or x > 23):
                continue
            if x == 5 or x == 24:
                c = nav[0]
            elif x == 6:
                c = blu[2]
            elif x == 7:
                c = blu[3]
            elif x in (8, 9):
                c = blu[4]
            elif x == 10:
                c = blu[5]  # crisp vertical specular highlight
            elif x in (11, 12, 13, 14):
                c = blu[3]
            elif x in (15, 16, 17, 18):
                c = blu[2]
            elif x in (19, 20, 21):
                c = blu[1]
            else:
                c = nav[1]
            cv.px(x, y, c)
    # Bottom rim outline following cylinder curve
    for x in range(8, 22):
        cv.px(x, 43, nav[0])
    cv.px(6, 42, nav[0])
    cv.px(7, 42, nav[0])
    cv.px(22, 42, nav[0])
    cv.px(23, 42, nav[0])

    # Two 3/4 elliptically curved molded barrel hoops/ribs (dipping +1px in center)
    for base_y in (28, 35):
        for x in range(6, 24):
            dip = 1 if 9 <= x <= 20 else 0
            ry = base_y + dip
            hi = blu[5] if x <= 14 else blu[3]
            sh = nav[1] if x <= 18 else nav[0]
            cv.px(x, ry, hi)
            cv.px(x, ry + 1, sh)

    # --- D. 3/4 Elliptical Open Top & Rainwater Surface (y=15..23, 9px tall ellipse!) ---
    # Outer rim contour
    cv.ellipse(14.5, 19.0, 9.6, 4.2, nav[0])
    # Molded thick blue plastic lip
    cv.ellipse(14.5, 19.0, 8.7, 3.4, blu[4])
    # Sunlit top-left rim arc
    for x in range(8, 17):
        cv.px(x, 16, blu[5])
    # Inner shaded drum wall + deep clear rainwater surface
    cv.ellipse(14.5, 19.2, 7.4, 2.5, nav[1])
    cv.ellipse(14.5, 19.5, 7.0, 2.2, gls[2])
    cv.ellipse(14.0, 19.6, 5.5, 1.6, gls[3])
    # Front lip thickness highlight so 3/4 rim reads unmistakably solid
    for x in range(8, 22):
        fy = 22 if (9 <= x <= 20) else 21
        cv.px(x, fy, blu[4] if x < 16 else blu[3])
        cv.px(x, fy + 1, nav[1])

    # Rainwater trickle emerging from dark PVC nozzle opening + concentric splash ripples!
    cv.px(18, 17, nav[0])
    cv.px(19, 18, nav[0])
    cv.px(18, 18, gls[6])
    cv.px(17, 19, cw[5])
    cv.px(16, 19, gls[5])
    cv.px(18, 20, gls[5])
    cv.px(14, 20, gls[5])
    cv.px(13, 19, gls[4])

    # --- E. Lower-left brass drain spigot tap (x=3..8, y=37..40) ---
    cv.px(6, 38, stl[2])
    cv.px(5, 38, yel[4])
    cv.px(4, 38, yel[3])
    cv.px(4, 39, yel[2])
    cv.px(5, 37, red[4])  # tiny red quarter-turn valve handle
    cv.px(6, 37, red[3])
    cv.px(4, 40, gls[5])  # single water droplet at nozzle tip

    # --- F. Traditional Wooden Hishaku (Water Ladle) resting across left rim (x=2..13, y=13..20) ---
    # Cedar cylindrical cup (x=7..11, y=16..20)
    cv.box(7, 16, 11, 20, cedar[4], wood[1])
    cv.px(8, 16, cedar[6])
    cv.px(9, 16, cedar[5])
    cv.px(8, 17, wood[2])  # hollow cup interior
    cv.px(9, 17, gls[4])   # water inside ladle cup
    cv.px(10, 17, wood[1])
    cv.px(8, 18, cedar[5])
    cv.px(9, 18, cedar[4])
    cv.px(10, 18, cedar[2])
    # Diagonal bamboo ladle handle jutting top-left (x=2..7, y=13..16)
    handle_pts = [(7, 16), (6, 15), (5, 15), (4, 14), (3, 14), (2, 13)]
    for hx, hy in handle_pts:
        cv.px(hx, hy, straw[4])
        cv.px_if_empty(hx, hy + 1, wood[1])
        cv.px_if_empty(hx, hy - 1, wood[1])
    cv.px(2, 13, straw[5])

    return cv


# ==============================================================================
# 3. jp-j19-roji-meter-rack (3x3 = 48x48, Class A)
# "Cluster of grey Japanese residential LP-gas meters, steel piping, and white
#  gas cylinders chained neatly against an alley wall."
# ==============================================================================
def gen_roji_meter_rack() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    con = P["concrete"]
    pav = P["pavement"]
    stl = P["steel"]
    ibu = P["ibushi"]
    cw = P["coolwhite"]
    wht = P["white"]
    mid = P["midori"]
    red = P["red"]
    yel = P["yellow"]
    blu = P["blue"]
    nav = P["navy"]
    kuro = P["kuro"]
    moss = P["moss"]

    # Ground shadow
    cv.rect(3, 45, 45, 47, pav[0])
    cv.px(3, 47, TRANSPARENT)
    cv.px(45, 47, TRANSPARENT)

    # --- A. Concrete Utility Pad Base (x=3..44, y=38..45) ---
    # 3/4 Top slab (y=38..42, 5px deep) + front curb (y=43..45, 3px tall)
    cv.box(3, 38, 44, 45, con[3], pav[0])
    cv.rect(4, 39, 43, 41, con[4])
    cv.hline(4, 43, 42, con[5])   # 1px crisp front edge
    cv.rect(4, 43, 43, 44, con[2])
    cv.vline(24, 39, 44, con[1])  # concrete expansion joint
    cv.px(5, 44, moss[2])
    cv.px(6, 44, moss[3])
    cv.px(41, 44, moss[2])

    # --- B. Rear Utility Mounting Wall Frame & Sloped Galvanized Rain Canopy (x=4..43, y=3..39) ---
    # Recessed weathered fiber-cement utility backboard
    cv.box(5, 9, 42, 39, pav[2], stl[0])
    for y in range(11, 39, 6):
        cv.hline(6, 41, y, pav[1])
    # Left, center, right vertical steel angle-iron stanchions
    for sx in (5, 24, 42):
        cv.vline(sx, 9, 39, stl[2])
        cv.vline(sx + (1 if sx < 42 else -1), 9, 39, stl[4])

    # 3/4 Sloped Galvanized Rain Hood at top (x=3..44, y=3..9: 5px sloped top + 1px lip + eave shadow)
    cv.box(3, 3, 44, 8, stl[4], stl[0])
    cv.hline(4, 43, 4, stl[5])
    cv.hline(4, 43, 5, stl[5])
    cv.hline(4, 43, 6, stl[4])
    cv.hline(4, 43, 7, stl[3])
    for rx in range(9, 41, 8):
        cv.vline(rx, 4, 7, stl[6])
        cv.vline(rx + 1, 4, 7, stl[2])
    cv.hline(4, 43, 8, cw[4])     # crisp front drip edge
    cv.hline(5, 42, 9, kuro[0])   # 2px dark eave shadow beneath hood
    cv.hline(5, 42, 10, pav[0])

    # --- C. Left Section (x=6..23): Dual Residential Gas Meters, Piping & Water Meter Box ---
    # Upper horizontal steel gas manifold pipe (y=11..12)
    cv.hline(8, 30, 11, stl[5])
    cv.hline(8, 30, 12, stl[2])
    # Vertical risers into meters & down into concrete pad
    for px in (8, 12, 17, 21):
        cv.vline(px, 12, 16, stl[4])
        cv.vline(px + 1, 12, 16, stl[1])
        cv.vline(px, 26, 38, stl[4])
        cv.vline(px + 1, 26, 38, stl[1])
        # Brass union nuts above & below each meter
        cv.rect(px, 15, px + 1, 15, yel[4])
        cv.rect(px, 27, px + 1, 27, yel[3])

    # Two red circular shutoff valve wheels on upper risers
    for vx in (8, 17):
        cv.rect(vx - 1, 12, vx + 1, 14, red[3])
        cv.px(vx - 1, 12, red[5])
        cv.px(vx, 13, yel[4])

    # Two Die-Cast Japanese LP Gas Meters (x=6..14 and x=15..23, y=16..26)
    for mx in (6, 15):
        # 4px 3/4 Top Housing Cap (y=16..19) in classic pale-jade/grey painted aluminum
        cv.box(mx, 16, mx + 8, 26, ibu[4], stl[0])
        cv.rect(mx + 1, 17, mx + 7, 18, mid[5])
        cv.hline(mx + 1, mx + 7, 19, mid[6])   # 1px front bevel of top cap
        cv.hline(mx + 1, mx + 7, 20, ibu[2])   # under-cap seam
        # Front meter body (y=21..25)
        cv.rect(mx + 1, 21, mx + 7, 25, ibu[4])
        cv.vline(mx + 1, 21, 25, ibu[6])
        cv.vline(mx + 7, 21, 25, ibu[2])
        # Recessed black glass cubic-meter register window
        cv.rect(mx + 2, 21, mx + 6, 23, kuro[0])
        cv.px(mx + 2, 22, wht[5])
        cv.px(mx + 4, 22, wht[5])
        cv.px(mx + 6, 22, red[4])  # red 0.1L dial
        # Embossed lower badge
        cv.hline(mx + 3, mx + 5, 24, ibu[6])

    # Horizontal lower cross-pipe & pressure gauge
    cv.hline(9, 22, 33, stl[4])
    cv.hline(9, 22, 34, stl[1])
    cv.rect(13, 30, 15, 32, wht[5])  # tiny round pressure dial
    cv.px(14, 31, red[3])

    # Embedded Blue Cast-Iron Water Meter Box on concrete pad front-left (x=6..14, y=39..42)
    cv.box(6, 39, 14, 42, blu[3], nav[0])
    cv.hline(7, 13, 40, blu[4])
    cv.px(8, 40, cw[4])
    cv.px(10, 40, cw[4])
    cv.px(12, 40, cw[4])

    # --- D. Right Section (x=26..42): Twin Chained 20kg White LP-Gas Cylinders ---
    # Automatic changeover regulator mounted between tanks at top (x=32..36, y=11..15)
    cv.box(32, 11, 36, 14, red[3], kuro[0])
    cv.hline(33, 35, 12, red[5])
    cv.px(34, 13, wht[5])
    # Black high-pressure rubber pigtail hoses to both tank valves
    cv.line(32, 13, 29, 15, kuro[1])
    cv.line(36, 13, 38, 15, kuro[1])

    for tx in (26, 34):
        # Protective top valve collar & brass valve (x=tx+2..tx+5, y=14..17)
        cv.rect(tx + 2, 14, tx + 5, 17, ibu[3])
        cv.vline(tx + 2, 14, 17, stl[0])
        cv.vline(tx + 5, 14, 17, stl[0])
        cv.px(tx + 3, 14, ibu[6])
        cv.px(tx + 3, 15, yel[4])
        cv.px(tx + 4, 15, yel[3])

        # 3/4 Domed Capsule Tank Shoulder + Cylindrical Steel Tank Body (x=tx..tx+7, y=17..40)
        for y in range(17, 41):
            for dx in range(8):
                x = tx + dx
                if y == 17:
                    if dx in (2, 5):
                        cv.px(x, y, stl[1])
                    elif dx in (3, 4):
                        cv.px(x, y, cw[5] if dx == 3 else cw[4])
                    continue
                if y == 18:
                    if dx in (1, 6):
                        cv.px(x, y, stl[1])
                    elif dx == 2:
                        cv.px(x, y, wht[6])
                    elif dx in (3, 4):
                        cv.px(x, y, cw[5])
                    elif dx == 5:
                        cv.px(x, y, cw[3])
                    continue
                if dx in (0, 7):
                    c = stl[1]
                elif dx == 1:
                    c = cw[3] if y > 20 else cw[4]
                elif dx == 2:
                    c = wht[6] if y in (19, 20) else cw[5]
                elif dx in (3, 4):
                    c = cw[4]
                elif dx == 5:
                    c = cw[2]
                else:
                    c = cw[1]
                cv.px(x, y, c)

        # Red vertical "燃" hazard stencil mark on cylinder belly (y=23..28)
        cv.rect(tx + 3, 23, tx + 4, 27, red[3])
        cv.px(tx + 3, 23, red[4])
        cv.px(tx + 3, 25, cw[5])
        cv.px(tx + 4, 26, red[2])

        # Bottom steel foot-ring (y=39..41)
        cv.rect(tx + 1, 39, tx + 6, 41, ibu[3])
        cv.hline(tx + 1, tx + 6, 41, stl[0])
        cv.px(tx + 2, 40, ibu[5])

    # Double Galvanized Safety Chains wrapping tightly across both cylinders (y=29..30, y=35..36)
    for cy in (29, 35):
        cv.px(25, cy, stl[2])
        cv.px(42, cy, stl[1])
        for cx in range(26, 42):
            dip = 1 if 28 <= cx <= 39 else 0
            link_c = stl[6] if (cx % 2 == 0) else stl[2]
            cv.px(cx, cy + dip, link_c)
            cv.px(cx, cy + dip + 1, stl[0])

    return cv


# ==============================================================================
# 4. jp-j19-roji-ac-double (3x3 = 48x48, Class A)
# "Two weathered cream air-conditioner outdoor condenser units stacked on a
#  steel rack with taped insulated tubing."
# ==============================================================================
def gen_roji_ac_double() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    crm = P["cream"]
    kin = P["kinari"]
    stl = P["steel"]
    ibu = P["ibushi"]
    kuro = P["kuro"]
    teal = P["teal"]
    yel = P["yellow"]
    cha = P["cha"]
    pav = P["pavement"]
    tile = P["tile"]

    # Ground shadow & small wet condensate spot on bottom-right
    cv.rect(3, 45, 45, 47, pav[0])
    cv.ellipse(42.5, 45.5, 3.0, 1.5, tile[1])
    cv.px(42, 45, tile[3])

    def draw_ac_unit(y_top: int, top_depth: int, is_upper: bool) -> None:
        """Draw one weathered cream outdoor AC condenser unit at x=5..35."""
        y_front0 = y_top + top_depth
        y_bot = y_front0 + 13

        # 3/4 Top Sheet-Metal Lid
        if is_upper:
            cv.box(5, y_top, 35, y_front0, crm[4], kin[0])
            cv.rect(6, y_top + 1, 34, y_front0 - 1, crm[5])
            # Stamped recessed stiffening channels on top lid
            cv.rect(8, y_top + 2, 21, y_front0 - 2, crm[4])
            cv.hline(8, 21, y_top + 2, crm[3])
            cv.rect(24, y_top + 2, 32, y_front0 - 2, crm[4])
            cv.hline(24, 32, y_top + 2, crm[3])
            # Subtle weathered rust fleck near bolt
            cv.px(31, y_top + 3, cha[4])
            cv.px(32, y_top + 3, cha[3])
            # 1px crisp front edge highlight + 1px dark under-eave shadow
            cv.hline(6, 34, y_front0, crm[6])
        else:
            # Lower unit nested inside rack: 3px shaded 3/4 top visible beneath upper shelf
            cv.box(5, y_top, 35, y_front0, kin[2], kin[0])
            cv.hline(6, 34, y_top + 1, kin[1])
            cv.hline(6, 34, y_front0, crm[4])

        # Front Elevation Casing (x=5..35, y=y_front0+1..y_bot)
        cv.box(5, y_front0 + 1, 35, y_bot, crm[3], kin[0])
        cv.hline(6, 34, y_front0 + 1, kin[1])  # eave shadow line beneath lid
        cv.vline(6, y_front0 + 2, y_bot - 1, crm[5])  # left lit bevel
        cv.vline(34, y_front0 + 2, y_bot - 1, kin[1])  # right shadow edge
        cv.vline(24, y_front0 + 2, y_bot - 1, kin[1])  # panel seam separating fan & compressor

        # Circular Dark Fan Shroud & Curved Grey Blades (center=(14.5, y_front0+7), r=5.2)
        f_cx, f_cy = 14.5, y_front0 + 7.0
        cv.ellipse(f_cx, f_cy, 5.6, 5.2, kin[1])
        cv.ellipse(f_cx, f_cy, 4.8, 4.5, kuro[0])
        # 3 subtle curved fan blades inside dark cavity
        blade_pts = [
            (13, int(f_cy) - 2, stl[3]), (14, int(f_cy) - 3, stl[4]),
            (17, int(f_cy) + 1, stl[3]), (18, int(f_cy) + 2, stl[2]),
            (11, int(f_cy) + 1, stl[3]), (12, int(f_cy) + 2, stl[4]),
        ]
        for bx, by, bc in blade_pts:
            cv.px(bx, by, bc)
        # Center fan hub
        cv.rect(14, int(f_cy), 15, int(f_cy), stl[5])

        # Fine protective front grille bars across the fan opening
        for gy in range(y_front0 + 3, y_bot - 1, 2):
            for gx in range(9, 21):
                if (gx - f_cx) ** 2 / 30.0 + (gy - f_cy) ** 2 / 26.0 <= 1.0:
                    cv.px(gx, gy, crm[4] if gx < 16 else kin[2])
        cv.vline(14, y_front0 + 2, y_bot - 1, kin[2])

        # Right Compressor Panel: Brand badge, louver vents, recessed grip
        cv.rect(26, y_front0 + 3, 30, y_front0 + 4, teal[3])
        cv.px(26, y_front0 + 3, teal[5])
        cv.px(28, y_front0 + 3, crm[6])
        for ly in range(y_front0 + 7, y_bot - 2, 2):
            cv.hline(26, 32, ly, kin[1])
            cv.hline(26, 32, ly + 1, crm[4])

        # Right-side brass service valve block & flare nuts (x=35..37)
        cv.rect(35, y_bot - 5, 37, y_bot - 2, kin[2])
        cv.px(36, y_bot - 4, yel[4])
        cv.px(36, y_bot - 3, yel[3])
        cv.px(37, y_bot - 4, stl[0])

    # --- A. Draw Upper Unit (y=3..23, 7px 3/4 top!) & Lower Unit (y=25..42, 3px nested top) ---
    draw_ac_unit(y_top=3, top_depth=7, is_upper=True)
    draw_ac_unit(y_top=25, top_depth=3, is_upper=False)

    # --- B. 2-Tier Painted Steel Mounting Rack Frame (x=3..37, y=7..46) ---
    # Left & right front steel angle-iron legs (x=3..4 and x=36..37)
    for lx in (3, 35):
        cv.vline(lx, 9, 45, stl[4] if lx == 3 else stl[2])
        cv.vline(lx + 1, 9, 45, stl[1])
    # Middle horizontal steel support shelf beam (y=23..24) & bottom rail (y=43..44)
    for ry in (23, 43):
        cv.hline(3, 36, ry, stl[5])
        cv.hline(3, 36, ry + 1, stl[1])
    # Black rubber anti-vibration feet under rack corners (y=45..46)
    cv.rect(3, 45, 6, 46, kuro[1])
    cv.rect(33, 45, 36, 46, kuro[1])
    cv.px(4, 45, kuro[3])
    cv.px(34, 45, kuro[3])

    # --- C. Taped Insulated Refrigerant Tubing & Drain Hose on Right (x=38..44, y=1..45) ---
    # Main vertical cream-vinyl-taped twin pipe bundle rising up alley wall (x=39..42, y=1..39)
    for y in range(1, 40):
        spiral = (y % 3 == 0)
        cv.px(39, y, kin[1])
        cv.px(40, y, crm[3] if spiral else crm[5])
        cv.px(41, y, kin[2] if spiral else crm[4])
        cv.px(42, y, kin[0])
    # Curved feeder branches from upper valve (y=19..21) and lower valve (y=38..40)
    for by in (19, 38):
        cv.hline(37, 40, by, crm[5])
        cv.hline(37, 41, by + 1, kin[2])
        cv.hline(37, 41, by + 2, kin[0])
    # Black electrical cable snaking alongside tubing
    for y in range(2, 39):
        cv.px(38, y, kuro[1])
    # Metal wall saddle clamps holding pipe bundle at y=7 and y=28
    for cy in (7, 28):
        cv.hline(38, 43, cy, stl[5])
        cv.hline(38, 43, cy + 1, stl[1])
    # Corrugated grey condensate drain hose trailing down to puddle (x=42..44, y=21..45)
    for y in range(21, 46):
        dx = 43 if y < 38 else 44
        rib = ibu[5] if (y % 2 == 0) else ibu[3]
        cv.px(dx - 1, y, ibu[1])
        cv.px(dx, y, rib)
        cv.px(dx + 1 if dx < 44 else dx, y, ibu[2])

    return cv


# ==============================================================================
# 5. jp-j19-roji-crate-stack (2x3 = 32x48, Class A)
# "Tidy stack of blue and yellow Japanese commercial milk and sake delivery
#  crates tucked beside a back-alley wall."
# ==============================================================================
def gen_roji_crate_stack() -> Canvas:
    cv = Canvas(2, 3)  # 32x48
    blu = P["blue"]
    nav = P["navy"]
    yel = P["yellow"]
    org = P["orange"]
    cha = P["cha"]
    dw = P["darkwood"]
    cw = P["coolwhite"]
    wht = P["white"]
    gls = P["glass"]
    red = P["red"]
    pnk = P["pink"]
    kuro = P["kuro"]
    pav = P["pavement"]

    # Ground shadow
    cv.rect(2, 43, 30, 46, pav[0])
    cv.rect(12, 45, 30, 47, pav[0])

    # --- A. Rear-Left Tall Stack of 3 Sake/Beer Delivery Crates (x=2..21, y=3..43) ---
    # Crate 3 (Bottom, y=31..43) - Royal Blue Sake Crate
    cv.box(2, 31, 21, 43, blu[3], nav[0])
    cv.hline(3, 20, 31, nav[1])    # nesting shadow under middle crate
    cv.vline(3, 32, 42, blu[4])    # left lit corner post
    cv.vline(20, 32, 42, blu[1])   # right shaded corner post
    # Dark recessed handle slot
    cv.rect(9, 33, 14, 34, kuro[0])
    cv.hline(9, 14, 35, blu[4])
    # Vertical bottle-cell ribs on front wall
    for rx in (6, 11, 16):
        cv.vline(rx, 36, 42, blu[4])
        cv.vline(rx + 1, 36, 42, blu[1])

    # Crate 2 (Middle, y=19..30) - Royal Blue Sake Crate
    cv.box(2, 19, 21, 30, blu[3], nav[0])
    cv.hline(3, 20, 19, nav[1])
    cv.vline(3, 20, 29, blu[5])
    cv.vline(20, 20, 29, blu[1])
    cv.rect(9, 21, 14, 22, kuro[0])
    cv.hline(9, 14, 23, blu[4])
    # White printed brewery label strip
    cv.rect(5, 25, 13, 26, cw[5])
    cv.px(6, 25, red[3])
    cv.px(8, 25, blu[2])
    cv.px(10, 25, blu[2])
    for rx in (6, 16):
        cv.vline(rx, 24, 29, blu[4])
        cv.vline(rx + 1, 24, 29, blu[1])

    # Crate 1 (Top, y=3..18) - Bright Yellow Beer/Sake Crate with 7px 3/4 Open Top!
    # 3/4 Open Top Plane (y=3..9, 7px deep rectangular frame!)
    cv.box(2, 3, 21, 9, yel[4], yel[0])
    cv.hline(3, 20, 4, yel[5])     # sunlit back-top rim
    cv.vline(3, 4, 8, yel[5])      # sunlit left rim
    # Open dark interior cell grid (x=4..19, y=5..8)
    cv.rect(4, 5, 19, 8, dw[1])
    for gx in (8, 12, 16):
        cv.vline(gx, 5, 8, yel[2])
    cv.hline(4, 19, 6, yel[2])
    # 4 amber glass sake/beer bottle necks + caps peeking inside the crate cells!
    for bx, cap_c in [(5, wht[6]), (9, red[4]), (14, yel[5]), (17, wht[6])]:
        cv.rect(bx, 5, bx + 1, 7, cha[3])
        cv.px(bx, 5, cap_c)
        cv.px(bx + 1, 6, cha[5])
    # Crisp 1px front lip of top rim (y=9) + 1px shadow (y=10)
    cv.hline(3, 20, 9, yel[5])
    # Front Lattice Wall of Top Yellow Crate (y=10..18)
    cv.box(2, 10, 21, 18, yel[3], yel[0])
    cv.hline(3, 20, 10, org[1])    # eave shadow beneath top rim
    cv.vline(3, 11, 17, yel[5])
    cv.vline(20, 11, 17, yel[1])
    cv.rect(9, 11, 14, 12, kuro[0])  # hand-grip cutout
    cv.hline(9, 14, 13, yel[5])
    cv.rect(5, 14, 18, 15, wht[5])   # white commercial crate band
    cv.px(7, 14, red[3])
    cv.px(9, 14, red[3])
    cv.px(12, 14, kuro[2])
    cv.px(15, 14, kuro[2])
    for rx in (6, 11, 16):
        cv.vline(rx, 16, 17, yel[4])
        cv.vline(rx + 1, 16, 17, yel[1])

    # --- B. Front-Right Offset Short Stack of 2 Milk Crates (x=13..30, y=24..45) ---
    # Cast depth shadow from front-right stack onto rear-left blue crates
    cv.vline(12, 25, 42, nav[0])
    cv.hline(4, 11, 39, blu[2])
    cv.hline(4, 11, 28, blu[2])

    # Lower Milk Crate (y=37..45) - Yellow Ventilated Milk Crate
    cv.box(13, 37, 30, 45, yel[3], yel[0])
    cv.hline(14, 29, 37, org[1])
    cv.vline(14, 38, 44, yel[5])
    cv.vline(29, 38, 44, yel[1])
    # Square ventilated mesh holes on front face
    for hx in (16, 20, 24, 27):
        cv.rect(hx, 39, hx + 1, 40, dw[1])
        cv.rect(hx, 42, hx + 1, 43, dw[1])

    # Upper Milk Crate (y=24..36) - Sky/Royal Blue Milk Crate with 7px 3/4 Open Top!
    # 3/4 Open Top Plane (y=24..30, 7px deep!)
    cv.box(13, 24, 30, 30, blu[4], nav[0])
    cv.hline(14, 29, 25, blu[5])
    cv.vline(14, 25, 29, blu[5])
    cv.rect(15, 26, 28, 29, nav[0])
    for gx in (19, 24):
        cv.vline(gx, 26, 29, blu[2])
    cv.hline(15, 28, 27, blu[2])
    # 3 empty clear/white glass Japanese milk bottles inside crate!
    for mx, foil_c in [(16, blu[5]), (21, pnk[4]), (25, cw[5])]:
        cv.rect(mx, 25, mx + 1, 28, gls[5])
        cv.px(mx, 25, foil_c)
        cv.px(mx, 26, wht[6])
    cv.hline(14, 29, 30, blu[5])  # crisp front top bar

    # Front Wall of Upper Blue Milk Crate (y=31..36)
    cv.box(13, 31, 30, 36, blu[3], nav[0])
    cv.hline(14, 29, 31, nav[1])
    cv.vline(14, 32, 35, blu[5])
    cv.vline(29, 32, 35, blu[1])
    cv.rect(19, 32, 24, 33, kuro[0])  # handle cutout
    for hx in (16, 20, 23, 26):
        cv.px(hx, 34, nav[0])
        cv.px(hx + 1, 34, nav[0])

    return cv


# ==============================================================================
# 6. jp-j19-roji-neko-bottle (3x1 = 48x16, Class A)
# "Quirky Japanese residential alley row of clear water-filled PET bottles
#  lined along a wall base (neko-yoke)."
# ==============================================================================
def gen_roji_neko_bottle() -> Canvas:
    cv = Canvas(3, 1)  # 48x16
    gls = P["glass"]
    cw = P["coolwhite"]
    wht = P["white"]
    blu = P["blue"]
    teal = P["teal"]
    pav = P["pavement"]

    # 5 upright 2L clear water-filled PET bottles lined along the alley edge
    specs = [
        # (x0, y_top, y_bot, cap_ramp, has_label)
        (3, 1, 13, cw, False),
        (12, 2, 14, blu, True),
        (21, 1, 13, cw, False),
        (30, 2, 14, teal, False),
        (39, 1, 13, blu, False),
    ]

    for x0, y_top, y_bot, cap_r, has_label in specs:
        # Bottom-right cast ground shadow with tiny refractive water caustic glint!
        cv.rect(x0 + 1, y_bot, x0 + 7, y_bot + 1, pav[0])
        cv.px(x0 + 8, y_bot + 1, pav[0])
        cv.px(x0 + 6, y_bot + 1, gls[5])  # sunlit water lens caustic dot in shadow!

        # Screw cap (x0+2..x0+4, y_top..y_top+1)
        cv.rect(x0 + 2, y_top, x0 + 4, y_top + 1, cap_r[4])
        cv.px(x0 + 2, y_top, cap_r[5])
        cv.px(x0 + 4, y_top + 1, gls[1])

        # 3/4 Rounded Bottle Shoulder & Water Meniscus Ring (4px tall: y_top+2..y_top+5)
        # Neck row
        cv.px(x0 + 1, y_top + 2, gls[2])
        cv.px(x0 + 2, y_top + 2, wht[6])
        cv.px(x0 + 3, y_top + 2, gls[5])
        cv.px(x0 + 4, y_top + 2, gls[3])
        cv.px(x0 + 5, y_top + 2, gls[1])

        # Upper shoulder row
        cv.px(x0, y_top + 3, gls[2])
        cv.px(x0 + 1, y_top + 3, wht[6])
        cv.px(x0 + 2, y_top + 3, gls[6])
        cv.px(x0 + 3, y_top + 3, gls[4])
        cv.px(x0 + 4, y_top + 3, gls[4])
        cv.px(x0 + 5, y_top + 3, gls[2])
        cv.px(x0 + 6, y_top + 3, gls[1])

        # Elliptical water meniscus fill ring (3/4 top surface of water inside clear PET!)
        cv.px(x0, y_top + 4, gls[1])
        cv.px(x0 + 1, y_top + 4, wht[6])
        cv.px(x0 + 2, y_top + 4, cw[5])
        cv.px(x0 + 3, y_top + 4, cw[5])
        cv.px(x0 + 4, y_top + 4, gls[6])
        cv.px(x0 + 5, y_top + 4, gls[5])
        cv.px(x0 + 6, y_top + 4, gls[1])

        # Clear Water-Filled Cylindrical Body (y_top+5..y_bot)
        for y in range(y_top + 5, y_bot + 1):
            is_rib = (y == y_top + 7 or y == y_top + 9)
            if y == y_bot:
                # Curved elliptical bottle bottom
                cv.px(x0 + 1, y, gls[1])
                cv.px(x0 + 2, y, gls[3])
                cv.px(x0 + 3, y, gls[5])
                cv.px(x0 + 4, y, gls[6])  # refractive bottom glow
                cv.px(x0 + 5, y, gls[1])
                continue

            cv.px(x0, y, gls[2] if not is_rib else gls[1])
            cv.px(x0 + 1, y, wht[6] if not is_rib else gls[5])   # crisp left specular strip
            cv.px(x0 + 2, y, gls[5] if not is_rib else gls[4])
            cv.px(x0 + 3, y, gls[4] if not is_rib else gls[3])
            # Internal refractive caustic glow toward lower-right
            if y >= y_bot - 2:
                cv.px(x0 + 4, y, wht[6] if y == y_bot - 1 else gls[6])
                cv.px(x0 + 5, y, gls[5])
            else:
                cv.px(x0 + 4, y, gls[4] if not is_rib else gls[3])
                cv.px(x0 + 5, y, gls[3] if not is_rib else gls[2])
            cv.px(x0 + 6, y, gls[1])

        # Optional remnant mineral-water label band on 2nd bottle for lived-in authenticity
        if has_label:
            ly = y_top + 7
            cv.rect(x0 + 1, ly, x0 + 5, ly + 1, blu[4])
            cv.px(x0 + 1, ly, cw[5])
            cv.px(x0 + 2, ly, wht[6])
            cv.px(x0 + 4, ly + 1, blu[2])

    return cv


# ==============================================================================
# 7. jp-j19-roji-cat-house (3x2 = 48x32, Class A)
# "Taped cardboard box shelter lined with a folded towel and two small ceramic
#  kibble-and-water bowls in a quiet alley." (100% UNMANNED / NO ANIMALS)
# ==============================================================================
def gen_roji_cat_house() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    cedar = P["cedar"]
    wood = P["wood"]
    dw = P["darkwood"]
    crm = P["cream"]
    straw = P["straw"]
    pnk = P["pink"]
    kin = P["kinari"]
    blu = P["blue"]
    nav = P["navy"]
    red = P["red"]
    grn = P["green"]
    con = P["concrete"]
    pav = P["pavement"]
    cw = P["coolwhite"]
    wht = P["white"]
    mid = P["midori"]
    gls = P["glass"]
    cha = P["cha"]
    org = P["orange"]

    # Ground shadows under shelter & feeding tray
    cv.rect(2, 27, 32, 30, pav[0])
    cv.rect(32, 28, 46, 30, pav[0])

    # --- A. Folded Blue Waterproof Plastic Tarp beneath Cardboard Box (x=2..31, y=24..28) ---
    cv.box(2, 24, 31, 28, blu[3], nav[0])
    cv.hline(3, 30, 27, blu[4])
    cv.px(2, 26, blu[5])
    cv.px(30, 26, blu[2])

    # --- B. Corrugated Kraft Cardboard Box Shelter (x=3..30, y=4..26) ---
    # 3/4 Top Plane (x=3..30, y=4..12, 9px deep rectangular kraft top!)
    cv.box(3, 4, 30, 12, cedar[4], wood[1])
    cv.rect(4, 5, 29, 11, cedar[5])
    # Subtle cardboard grain & flap seam across middle of top (y=8)
    cv.hline(4, 29, 8, wood[3])
    for gx in range(6, 28, 4):
        cv.px(gx, 6, cedar[4])
        cv.px(gx + 1, 10, cedar[4])
    # Glossy tan packing tape sealing center seam (y=7..9) & cross-straps (x=16..17)
    cv.rect(4, 7, 29, 9, crm[4])
    cv.hline(5, 27, 7, crm[5])   # glossy tape highlight
    cv.hline(4, 29, 8, straw[3]) # flap seam visible faintly under tape
    cv.rect(15, 5, 17, 12, crm[4])
    cv.vline(15, 5, 12, crm[5])

    # Overhanging cardboard front rain-eave lip (y=12..13) + 1px dark eave shadow (y=14)
    cv.hline(3, 30, 12, cedar[6])
    cv.hline(4, 29, 13, cedar[4])
    cv.px(3, 13, wood[1])
    cv.px(30, 13, wood[1])

    # Front Elevation of Cardboard Box (x=3..30, y=14..26)
    cv.box(3, 14, 30, 26, cedar[3], wood[1])
    cv.hline(4, 29, 14, wood[1])  # crisp eave shadow under overhang
    cv.vline(4, 15, 25, cedar[4])
    cv.vline(29, 15, 25, wood[2])
    # Tape tail folding down onto front face
    cv.rect(15, 13, 17, 15, crm[3])
    # Cute reused Japanese mikan (tangerine) shipping carton print on left front panel (x=5..10, y=17..22)
    cv.rect(6, 18, 8, 20, org[4])
    cv.px(6, 18, org[5])
    cv.px(7, 17, grn[3])  # tiny mikan leaf icon printed on carton!
    cv.hline(5, 9, 22, red[3])
    cv.hline(26, 28, 17, nav[2])
    cv.hline(26, 28, 19, nav[2])

    # Hand-cut Arched Cat Entrance Opening (x=12..23, y=16..26) - Empty cozy interior!
    for y in range(16, 27):
        for x in range(12, 24):
            if y == 16 and x in (12, 23):
                continue
            if y == 17 and x in (12,):
                pass
            cv.px(x, y, dw[0] if y < 21 else dw[1])
    # Exposed corrugated kraft cut edge & 3/4 cardboard wall thickness around doorway arch
    cv.hline(13, 22, 16, cedar[5])
    cv.vline(12, 17, 25, cedar[5])
    cv.vline(22, 17, 21, wood[2])
    cv.vline(23, 17, 25, wood[2])

    # Soft Folded Pastel-Pink & Cream Fleece Towel lining the box floor (x=11..24, y=22..27)
    cv.rect(12, 22, 23, 26, pnk[3])
    cv.hline(13, 22, 22, pnk[5])  # sunlit upper towel fold
    cv.hline(12, 23, 23, kin[4])  # cream stripe fold
    cv.hline(11, 24, 24, pnk[4])  # front rolled towel edge spilling over threshold
    cv.hline(11, 24, 25, pnk[2])
    cv.hline(12, 23, 26, pnk[1])

    # --- C. Right Side Feeding Tray with Ceramic Kibble & Water Bowls (x=32..46, y=18..29) ---
    # Flat folded grey newspaper / slate placemat (x=32..46, y=21..28)
    cv.box(32, 21, 46, 28, con[4], pav[1])
    cv.hline(33, 45, 22, con[5])
    cv.hline(33, 45, 28, con[2])

    # Bowl 1: Cream-and-Blue Ceramic Kibble Bowl (x=33..39, y=18..24)
    cv.rect(34, 21, 38, 23, cw[3])
    cv.hline(34, 38, 22, blu[3])   # blue glaze stripe
    cv.hline(34, 38, 24, pav[1])
    cv.ellipse(36.0, 19.8, 3.2, 1.8, pav[1])
    cv.ellipse(36.0, 19.7, 2.5, 1.2, cw[5])
    # Crunchy brown cat kibble mound inside bowl
    for kx, ky, kc in [
        (35, 19, cha[4]), (36, 19, org[3]), (37, 19, cha[3]),
        (35, 20, org[4]), (36, 20, cha[5]), (37, 20, cha[2]),
    ]:
        cv.px(kx, ky, kc)

    # Bowl 2: Mint-Celadon Ceramic Water Bowl (x=39..45, y=21..27)
    cv.rect(40, 24, 44, 26, mid[4])
    cv.px(40, 25, mid[6])
    cv.px(44, 25, mid[2])
    cv.hline(40, 44, 27, mid[1])
    cv.ellipse(42.0, 22.8, 3.2, 1.8, mid[1])
    cv.ellipse(42.0, 22.7, 2.5, 1.2, mid[6])
    # Clear glinting water inside bowl
    for wx, wy, wc in [
        (41, 22, gls[5]), (42, 22, gls[4]), (43, 22, gls[3]),
        (41, 23, wht[6]), (42, 23, gls[5]), (43, 23, gls[4]),
    ]:
        cv.px(wx, wy, wc)

    return cv


# ==============================================================================
# 8. jp-j19-roji-lean-shed (3x3 = 48x48, Class A)
# "Narrow corrugated-tin Japanese back-alley lean-to storage nook holding
#  brooms, folded ladder, and buckets."
# ==============================================================================
def gen_roji_lean_shed() -> Canvas:
    cv = Canvas(3, 3)  # 48x48
    stl = P["steel"]
    tile = P["tile"]
    cw = P["coolwhite"]
    wood = P["wood"]
    cedar = P["cedar"]
    dw = P["darkwood"]
    cha = P["cha"]
    brick = P["brick"]
    straw = P["straw"]
    blu = P["blue"]
    nav = P["navy"]
    grn = P["green"]
    red = P["red"]
    yel = P["yellow"]
    org = P["orange"]
    con = P["concrete"]
    pav = P["pavement"]
    moss = P["moss"]

    # Ground shadow
    cv.rect(3, 44, 45, 47, pav[0])

    # --- A. Low Stone/Concrete Sill Threshold (x=4..43, y=40..45) ---
    cv.box(4, 40, 43, 45, con[3], pav[0])
    cv.rect(5, 41, 42, 42, con[4])
    cv.hline(5, 42, 43, con[2])
    cv.hline(5, 42, 44, pav[2])
    cv.px(6, 44, moss[2])
    cv.px(7, 44, moss[3])
    cv.px(40, 44, moss[2])

    # --- B. Dark Cedar Timber Frame & Shaded Slatted Back Alcove (x=4..43, y=14..43) ---
    # Deep recessed slatted cedar back wall (dark so stored props read with crystal clarity)
    cv.rect(7, 15, 40, 40, dw[1])
    for sy in range(17, 40, 4):
        cv.hline(7, 40, sy, dw[0])
        cv.hline(7, 40, sy + 1, dw[2])
    # Left & right heavy timber posts (x=4..6 and x=41..43)
    for px0 in (4, 41):
        cv.box(px0, 14, px0 + 2, 43, wood[2], dw[0])
        cv.vline(px0 + 1, 15, 42, wood[4] if px0 == 4 else wood[3])

    # --- C. 3/4 Sloped Corrugated Galvanized-Tin Roof (x=2..45, y=3..15, 13px deep!) ---
    # Rear timber wall ledger bar (y=3..4)
    cv.box(3, 3, 44, 4, wood[3], dw[0])
    cv.hline(4, 43, 3, wood[4])

    # Corrugated metal roof panels (y=5..14) with wavy front drip edge at y=14..15
    for x in range(2, 46):
        if x in (2, 45):
            cv.vline(x, 5, 14, stl[0])
            continue
        phase = (x - 3) % 4
        # phase 0: lit ridge left, 1: bright ridge crest, 2: mid slope, 3: dark valley
        for y in range(5, 15):
            if phase == 0:
                c = stl[5] if y < 11 else stl[4]
            elif phase == 1:
                c = cw[4] if y < 9 else stl[5]
            elif phase == 2:
                c = tile[4] if y < 11 else tile[3]
            else:
                c = stl[2] if y < 12 else stl[1]
            cv.px(x, y, c)
        # Wavy corrugated front drip edge & 2px dark under-eave shadow
        if phase in (0, 1):
            cv.px(x, 14, cw[5])
            cv.px(x, 15, dw[0])
            cv.px(x, 16, dw[0])
        else:
            cv.px(x, 15, stl[3])
            cv.px(x, 16, dw[0])

    # Horizontal purlin nail lines & authentic Showa rust patches on tin roof
    for nx in range(5, 44, 4):
        cv.px(nx, 7, stl[1])
        cv.px(nx, 11, stl[1])
    rust_spots = [
        (10, 7, cha[4]), (11, 7, cha[3]), (10, 8, brick[3]),
        (27, 10, cha[4]), (28, 11, cha[3]), (29, 11, cha[5]), (28, 12, brick[3]),
        (37, 6, cha[3]), (38, 7, cha[4]),
    ]
    for rx, ry, rc in rust_spots:
        cv.px(rx, ry, rc)

    # --- D. Stored Back-Alley Props Inside the Nook ---
    # 1. Left: Bamboo Twig Broom (takeboki, x=8..13, y=18..43) + Blue Deck Scrub Brush (x=13..16)
    cv.vline(10, 18, 32, straw[4])
    cv.vline(11, 18, 32, straw[2])
    # Splayed dark bamboo-twig broom head (y=32..43)
    cv.rect(9, 32, 11, 33, red[3])  # red twine binding tie
    for by in range(34, 44):
        spread = (by - 33) // 3
        for bx in range(9 - spread, 12 + spread):
            c = cha[4] if (bx + by) % 2 == 0 else (straw[2] if bx < 10 else cha[2])
            cv.px(bx, by, c)
    # Long-handled deck brush leaning right of broom
    cv.line(15, 20, 14, 40, cedar[5])
    cv.rect(12, 41, 16, 42, blu[4])
    cv.hline(12, 16, 43, cw[4])  # white scrub bristles

    # 2. Center: Folded Brushed-Aluminum Stepladder (kyatatsu, x=18..27, y=17..44)
    # Blue plastic top platform cap (x=19..25, y=17..19)
    cv.box(19, 17, 25, 19, blu[3], nav[0])
    cv.hline(20, 24, 17, blu[5])
    # Rear support legs slightly visible in shadow
    cv.vline(21, 20, 42, stl[2])
    cv.vline(26, 20, 42, stl[2])
    # Front twin aluminum side rails (leaning subtly from top x=19,24 to bottom x=18,24)
    cv.line(19, 19, 18, 43, cw[4])
    cv.line(20, 19, 19, 43, stl[3])
    cv.line(24, 19, 24, 43, cw[4])
    cv.line(25, 19, 25, 43, stl[2])
    # 5 crisp ribbed aluminum rungs
    for ry in (23, 27, 31, 35, 39):
        rx0 = 19 if ry < 31 else 18
        cv.hline(rx0 + 1, 23, ry, cw[5])
        cv.hline(rx0 + 1, 23, ry + 1, stl[1])
    # Orange safety caution label on rail + black rubber feet
    cv.rect(19, 28, 19, 29, org[4])
    cv.rect(18, 43, 19, 44, stl[0])
    cv.rect(24, 43, 25, 44, stl[0])

    # 3. Right Upper Shelf (x=28..40, y=23..25) with Stacked Clay Pots & Red Kerosene/Tool Can
    cv.hline(28, 40, 24, cedar[5])
    cv.hline(28, 40, 25, wood[1])
    # Small stacked terracotta pots (x=29..33, y=19..23)
    cv.rect(29, 20, 33, 23, brick[4])
    cv.hline(29, 33, 19, brick[6])
    cv.vline(33, 20, 23, brick[2])
    # Red steel kerosene / toolbox can (x=35..39, y=18..23)
    cv.box(35, 19, 39, 23, red[3], brick[0])
    cv.hline(36, 38, 20, red[5])
    cv.px(36, 18, stl[4])  # cap/handle
    cv.px(38, 18, yel[4])

    # Coiled green garden hose hanging on a wall hook on right timber post (x=38..44, y=26..36)
    cv.px(41, 26, stl[5])  # metal peg hook
    cv.ellipse(41.0, 29.5, 2.8, 2.8, grn[1])
    cv.ellipse(41.0, 29.5, 2.0, 2.0, grn[4])
    cv.ellipse(41.0, 29.5, 0.9, 0.9, wood[2])
    cv.px(39, 28, grn[5])
    cv.vline(39, 31, 34, grn[3])  # dangling hose tail
    cv.px(39, 35, yel[4])         # brass hose nozzle tip

    # 4. Right Floor: Bright Blue Plastic Bucket + Galvanized Tin Pail (x=27..40, y=33..45)
    # Blue bucket (x=27..34, y=33..44)
    for y in range(35, 44):
        cv.px(27, y, nav[0])
        cv.px(28, y, blu[4])
        cv.px(29, y, blu[5])
        cv.px(30, y, blu[3])
        cv.px(31, y, blu[3])
        cv.px(32, y, blu[2])
        cv.px(33, y, nav[0])
    cv.hline(28, 32, 44, nav[0])
    cv.ellipse(30.0, 34.5, 3.5, 1.6, nav[0])
    cv.ellipse(30.0, 34.4, 2.8, 1.1, blu[5])
    cv.ellipse(30.0, 34.6, 2.0, 0.7, nav[1])
    cv.hline(28, 32, 38, cw[4])  # wire bail handle resting across front

    # Galvanized steel pail overlapping front-right (x=33..40, y=36..45)
    for y in range(38, 45):
        cv.px(33, y, stl[0])
        cv.px(34, y, stl[5])
        cv.px(35, y, cw[4])
        cv.px(36, y, stl[4])
        cv.px(37, y, stl[3])
        cv.px(38, y, stl[2])
        cv.px(39, y, stl[0])
    cv.hline(34, 38, 45, stl[0])
    cv.ellipse(36.0, 37.5, 3.4, 1.5, stl[0])
    cv.ellipse(36.0, 37.4, 2.6, 1.0, cw[4])
    cv.ellipse(36.0, 37.6, 1.8, 0.6, stl[1])

    return cv


# ==============================================================================
# 9. jp-j19-roji-wood-lamp (2x4 = 32x64, Class A)
# "Slender Showa-era dark timber utility pole in a narrow alley topped with an
#  enameled curved reflector streetlamp."
# ==============================================================================
def gen_roji_wood_lamp() -> Canvas:
    cv = Canvas(2, 4)  # 32x64
    wood = P["wood"]
    cedar = P["cedar"]
    dw = P["darkwood"]
    stl = P["steel"]
    cw = P["coolwhite"]
    wht = P["white"]
    blu = P["blue"]
    nav = P["navy"]
    teal = P["teal"]
    yel = P["yellow"]
    org = P["orange"]
    crm = P["cream"]
    kuro = P["kuro"]
    con = P["concrete"]
    pav = P["pavement"]
    fol = P["foliage"]
    moss = P["moss"]

    # Ground cast shadow (pole base + subtle projected lamp shadow to the right)
    cv.shadow_ellipse(13.5, 60.0, 8.5, 2.2, pav[0])
    cv.rect(16, 59, 27, 61, pav[0])
    cv.ellipse(25.0, 60.0, 3.5, 1.4, pav[0])

    # --- A. Dark Creosote Timber Utility Pole (x=7..14, y=3..59, 8px cylindrical column) ---
    for y in range(6, 58):
        cv.px(7, y, dw[0])
        cv.px(8, y, wood[3])
        # Natural vertical wood grain variation
        grain_hi = cedar[4] if (y % 7 in (0, 1, 2)) else wood[4]
        grain_mid = wood[4] if (y % 5 != 0) else wood[3]
        cv.px(9, y, grain_hi)
        cv.px(10, y, grain_mid)
        cv.px(11, y, wood[2])
        cv.px(12, y, dw[3])
        cv.px(13, y, dw[2])
        cv.px(14, y, dw[0])

    # 3/4 Conical/Elliptical Galvanized Pole Cap (x=7..14, y=3..7, 5px tall cap!)
    cv.ellipse(10.5, 5.2, 4.0, 2.2, stl[0])
    cv.ellipse(10.5, 5.0, 3.2, 1.5, stl[4])
    cv.hline(9, 11, 3, cw[5])
    cv.hline(8, 12, 4, stl[5])
    cv.px(10, 3, wht[6])

    # Upper Cross-Arm & Glossy White Porcelain Insulators (y=9..14)
    cv.hline(5, 16, 11, stl[4])
    cv.hline(5, 16, 12, stl[1])
    for ix in (4, 15):
        cv.rect(ix, 9, ix + 1, 11, cw[4])
        cv.px(ix, 9, wht[6])
        cv.px(ix + 1, 11, stl[2])
    # Dark insulated power drop cable running neatly down right side of pole
    for y in range(12, 56):
        if not (45 <= y <= 50):
            cv.px(13, y, kuro[1])

    # Alternating Steel Climbing Step-Bolts along pole sides
    for ly in (22, 30, 38):
        cv.px(5, ly, stl[5])
        cv.px(6, ly, stl[3])
        cv.px(5, ly + 1, stl[1])
        cv.px(6, ly + 1, stl[1])
    for ry in (26, 34, 42):
        cv.px(15, ry, stl[4])
        cv.px(16, ry, stl[3])
        cv.px(15, ry + 1, stl[1])
        cv.px(16, ry + 1, stl[1])

    # Classic Showa Blue-Enamel Vertical Neighborhood Address Plate (x=9..12, y=28..40)
    cv.box(9, 28, 12, 40, blu[3], nav[0])
    cv.vline(9, 29, 39, blu[4])
    # Crisp 1px white vertical chonaikai characters/digits
    for ty in (30, 32, 33, 35, 37, 38):
        cv.px(10, ty, wht[6])
    cv.px(11, 30, cw[4])
    cv.px(11, 35, cw[4])
    cv.px(11, 38, cw[4])

    # Yellow-and-Black Diagonal Hazard Reflector Band (x=7..14, y=45..50)
    for y in range(45, 51):
        for x in range(8, 14):
            stripe = ((x + y) % 4) < 2
            if stripe:
                c = yel[5] if x <= 10 else yel[3]
            else:
                c = kuro[2] if x <= 10 else kuro[0]
            cv.px(x, y, c)
        cv.px(7, y, dw[0])
        cv.px(14, y, dw[0])

    # Concrete Protective Base Collar & Alley Weeds (x=6..15, y=55..61)
    cv.ellipse(10.5, 56.0, 4.6, 1.6, pav[1])
    cv.rect(6, 56, 15, 60, con[3])
    cv.vline(6, 56, 60, pav[0])
    cv.vline(15, 56, 60, pav[0])
    cv.vline(7, 56, 60, con[4])
    cv.vline(8, 56, 60, con[5])
    cv.vline(14, 56, 60, con[1])
    cv.hline(7, 14, 61, pav[0])
    # Small green alley weeds & moss hugging base left
    for wx, wy, wc in [
        (5, 59, fol[2]), (5, 58, fol[4]), (4, 59, fol[3]), (6, 60, moss[2]),
        (7, 60, moss[3]), (14, 60, moss[1]), (15, 59, fol[2]), (16, 60, moss[2]),
    ]:
        cv.px(wx, wy, wc)

    # --- B. Curved Steel Gooseneck Arm & Enameled Reflector Streetlamp (x=14..30, y=13..27) ---
    # Twin steel pole mounting collars at y=16 and y=21
    for cy in (16, 21):
        cv.hline(7, 14, cy, stl[4])
        cv.px(7, cy, stl[1])
        cv.px(14, cy, stl[1])

    # Arched gooseneck pipe curving up-right from (15,16) to (20,13) and down to lamp neck (23,17)
    neck_pts = [
        (15, 16), (16, 15), (17, 14), (18, 13), (19, 13), (20, 13), (21, 13), (22, 14), (23, 15), (23, 16),
    ]
    for nx, ny in neck_pts:
        cv.px(nx, ny, cw[4])
        cv.px(nx, ny + 1, stl[2])
    # Slender diagonal lower support strut from (15,21) to (19,17)
    cv.line(15, 20, 19, 16, stl[3])

    # Cast-iron lamp socket finial (x=22..24, y=16..18)
    cv.rect(22, 16, 24, 18, stl[3])
    cv.px(22, 16, stl[5])
    cv.px(24, 17, stl[1])

    # 3/4 Domed Radial Enameled Reflector Shade (Kasatou, x=17..29, y=18..24)
    # 5px visible 3/4 upper enamel dome in nostalgic Showa dark-jade teal + bright specular arc
    cv.ellipse(23.0, 21.0, 6.4, 3.0, teal[0])
    cv.ellipse(23.0, 20.8, 5.5, 2.3, teal[3])
    cv.ellipse(22.0, 20.2, 3.5, 1.3, teal[4])
    cv.hline(20, 23, 19, teal[5])
    cv.px(21, 19, cw[5])  # glossy porcelain-enamel highlight

    # Scalloped white porcelain-enamel underside rim (y=22..23)
    scallop_y = [22, 23, 22, 23, 22, 23, 23, 22, 23, 22, 23]
    for idx, sx in enumerate(range(18, 29)):
        sy = scallop_y[idx]
        cv.px(sx, sy, wht[6] if idx < 7 else cw[4])
        cv.px(sx, sy - 1, teal[2] if idx > 6 else teal[3])

    # Warm glowing frosted incandescent bulb peeking underneath the shade (x=22..25, y=23..26)
    cv.rect(22, 23, 24, 25, yel[5])
    cv.px(23, 23, wht[6])
    cv.px(23, 24, wht[6])
    cv.px(22, 25, crm[6])
    cv.px(24, 25, org[4])
    cv.px(23, 26, org[4])

    return cv


# ==============================================================================
# 10. jp-j19-roji-drain-dc (3x2 = 48x32, Class C - Flat Walkable Ground Decal)
# "Walkable ground decal of narrow mossy Japanese back-alley flagstones with a
#  narrow central stone rainwater channel."
# ==============================================================================
def gen_roji_drain_dc() -> Canvas:
    cv = Canvas(3, 2)  # 48x32
    # Calm low-contrast walkable floor palette ramps (per SKILL.md figure-ground calmness rules)
    lane = P["lane"]
    tar = P["tarmac"]
    pav = P["pavement"]
    flg = P["flagstone"]
    tile = P["tile"]
    stl = P["steel"]
    moss = P["moss"]
    lawn = P["lawn"]

    # Organic irregular stepped alley stone silhouette mask (transparent corners/notches so it blends naturally)
    for y in range(2, 30):
        x_left = 1
        x_right = 46
        if y in (2, 29):
            x_left, x_right = 5, 42
        elif y in (3, 28):
            x_left, x_right = 3, 44
        elif y in (4, 27):
            x_left, x_right = 2, 45
        elif y in (10, 11, 21):
            x_left, x_right = 2, 46
        elif y in (15, 16):
            x_left, x_right = 1, 45
        for x in range(x_left, x_right + 1):
            cv.px(x, y, tar[3])  # calm mortar / damp joint bed

    # --- A. Staggered Hand-Dressed Japanese Flagstones (North apron y=2..10, South apron y=21..29) ---
    north_stones = [
        # Row 1 (y=2..6)
        (5, 2, 13, 6, lane[2], lane[3]),
        (15, 2, 25, 6, flg[3], flg[4]),
        (27, 2, 35, 6, lane[1], lane[2]),
        (37, 3, 43, 6, lane[2], lane[3]),
        # Row 2 (y=7..10, slightly damper near gutter)
        (2, 7, 10, 10, pav[3], lane[2]),
        (12, 7, 21, 10, lane[1], lane[2]),
        (23, 7, 32, 10, flg[2], flg[3]),
        (34, 7, 45, 10, pav[3], lane[1]),
    ]
    south_stones = [
        # Row 3 (y=21..24, damper near gutter)
        (2, 21, 11, 24, pav[3], lane[1]),
        (13, 21, 23, 24, flg[2], flg[3]),
        (25, 21, 34, 24, lane[1], lane[2]),
        (36, 21, 45, 24, pav[3], lane[2]),
        # Row 4 (y=25..29)
        (4, 25, 14, 29, lane[2], lane[3]),
        (16, 25, 26, 29, lane[1], lane[2]),
        (28, 25, 37, 29, flg[3], flg[4]),
        (39, 25, 43, 28, lane[2], lane[3]),
    ]

    for idx, (x0, y0, x1, y1, c_base, c_hi) in enumerate(north_stones + south_stones):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if cv.get(x, y)[3] == 0:
                    continue
                # Subtle natural stone bevel (top-left slightly lighter, bottom-right slightly calmer)
                if y == y0 or x == x0:
                    c = c_hi
                elif y == y1 and (x + idx) % 2 == 0:
                    c = pav[2]
                else:
                    c = c_base
                cv.px(x, y, c)
        # Subtle stone surface grain cluster (2px calm patch, never 1px salt-and-pepper noise)
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        if cv.get(mx, my)[3] != 0:
            cv.px(mx, my, c_hi)
            cv.px(mx + 1, my, c_hi)

    # --- B. Central Recessed Stone Rainwater Gutter Channel (y=11..20) ---
    # Segmented granite curb headers at y=11..12 (north) and y=19..20 (south)
    for x in range(2, 46):
        if cv.get(x, 11)[3] != 0:
            is_joint = (x in (11, 22, 33))
            cv.px(x, 11, tar[2] if is_joint else flg[3])
            cv.px(x, 12, tar[2] if is_joint else lane[2])
        if cv.get(x, 19)[3] != 0:
            is_joint = (x in (9, 20, 31, 41))
            cv.px(x, 19, tar[2] if is_joint else flg[3])
            cv.px(x, 20, tar[2] if is_joint else pav[3])

    # Shallow 3/4 sunken channel bed (y=13..18) - calm walkable contrast
    for x in range(1, 46):
        if cv.get(x, 15)[3] == 0:
            continue
        cv.px(x, 13, tar[2])   # 1px 3/4 north inner curb drop shadow
        cv.px(x, 14, tile[2])  # wet slate gutter floor
        cv.px(x, 15, tile[3] if (x // 4) % 2 == 0 else tile[2])
        cv.px(x, 16, tile[3] if ((x + 2) // 5) % 2 == 0 else tile[2])
        cv.px(x, 17, tile[2])
        cv.px(x, 18, tar[2])

    # Calm horizontal rainwater trickle sheen streaks inside gutter
    for sx, sy in [(5, 15), (6, 15), (7, 15), (13, 16), (14, 16), (33, 15), (34, 15), (35, 15), (40, 16), (41, 16)]:
        cv.px(sx, sy, tile[4])

    # Flush-set Cast-Iron / Slotted Stone Drain Grate in center of channel (x=19..29, y=13..18)
    cv.rect(19, 13, 29, 18, stl[3])
    cv.hline(19, 29, 13, lane[2])
    cv.hline(19, 29, 18, tar[2])
    for gx in (21, 23, 25, 27):
        cv.vline(gx, 14, 17, tar[2])  # drainage slots

    # --- C. Damp Alley Moss Clusters nestled into mortar joints & curb edges ---
    moss_clusters = [
        [(13, 6, moss[2]), (14, 6, moss[3]), (14, 7, moss[2]), (15, 6, lawn[2])],
        [(35, 5, moss[2]), (36, 6, moss[3]), (36, 7, moss[2])],
        [(9, 10, moss[2]), (10, 10, moss[3]), (11, 10, lawn[2]), (11, 11, moss[2])],
        [(32, 10, moss[3]), (33, 10, moss[2]), (33, 11, moss[2])],
        [(12, 20, moss[2]), (12, 21, moss[3]), (13, 21, moss[2])],
        [(26, 25, moss[2]), (27, 25, moss[3]), (27, 26, lawn[2]), (27, 24, moss[2])],
        [(3, 10, moss[2]), (4, 11, moss[3])],
        [(43, 20, moss[2]), (44, 21, moss[3])],
    ]
    for cl in moss_clusters:
        for mx, my, mc in cl:
            if cv.get(mx, my)[3] != 0:
                cv.px(mx, my, mc)

    return cv


ITEMS = [
    ("jp-j19-roji-pot-cluster", 4, 2, "B", gen_roji_pot_cluster),
    ("jp-j19-roji-rain-barrel", 2, 3, "A", gen_roji_rain_barrel),
    ("jp-j19-roji-meter-rack", 3, 3, "A", gen_roji_meter_rack),
    ("jp-j19-roji-ac-double", 3, 3, "A", gen_roji_ac_double),
    ("jp-j19-roji-crate-stack", 2, 3, "A", gen_roji_crate_stack),
    ("jp-j19-roji-neko-bottle", 3, 1, "A", gen_roji_neko_bottle),
    ("jp-j19-roji-cat-house", 3, 2, "A", gen_roji_cat_house),
    ("jp-j19-roji-lean-shed", 3, 3, "A", gen_roji_lean_shed),
    ("jp-j19-roji-wood-lamp", 2, 4, "A", gen_roji_wood_lamp),
    ("jp-j19-roji-drain-dc", 3, 2, "C", gen_roji_drain_dc),
]


def build_preview_4x(written: list[tuple[str, int, int, str, Path]], out_path: Path) -> None:
    """Render 4x nearest-neighbor + 1x inset QA sheet with 16px tile grid overlay."""
    cols = 5
    rows = 2
    cell_w, cell_h = 300, 344
    header_h = 36
    pad = 8
    sheet = Image.new("RGBA", (cols * cell_w + pad * 2, rows * cell_h + header_h + pad), (21, 24, 33, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (pad + 6, 10),
        "J19 Danchi, Alley & Rooftop - Batch j19_b03 Japanese Roji Back-Alley Props (4x QA + 1x | fable-city.json)",
        fill=(226, 232, 240, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(written):
        c = idx % cols
        r = idx // cols
        x0 = pad + c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(31, 36, 48, 255),
            outline=(58, 66, 84, 255),
        )

        im = Image.open(png_path).convert("RGBA")
        w, h = im.size
        assert (w, h) == (wt * 16, ht * 16), f"Size mismatch for {item_id}: {w}x{h}"

        # 4x stage with 8px checkerboard + 16px tile grid lines
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        st_x = x0 + (cell_w - im4.width) // 2
        st_y = y0 + 16 + (cell_h - 74 - im4.height) // 2
        chk_sz = 16
        for cy in range(0, im4.height, chk_sz):
            for cx in range(0, im4.width, chk_sz):
                even = ((cx // chk_sz) + (cy // chk_sz)) % 2 == 0
                bg = (45, 52, 68, 255) if even else (38, 44, 58, 255)
                draw.rectangle(
                    [st_x + cx, st_y + cy, min(st_x + cx + chk_sz - 1, st_x + im4.width - 1), min(st_y + cy + chk_sz - 1, st_y + im4.height - 1)],
                    fill=bg,
                )
        # 16px (64px at 4x) tile grid lines
        for gx in range(64, im4.width, 64):
            draw.line([st_x + gx, st_y, st_x + gx, st_y + im4.height - 1], fill=(64, 73, 94, 255))
        for gy in range(64, im4.height, 64):
            draw.line([st_x, st_y + gy, st_x + im4.width - 1, st_y + gy], fill=(64, 73, 94, 255))
        draw.rectangle([st_x - 1, st_y - 1, st_x + im4.width, st_y + im4.height], outline=(98, 110, 136, 255))
        sheet.alpha_composite(im4, (st_x, st_y))

        # 1x inset box at bottom-right of cell
        in_x = x0 + cell_w - w - 18
        in_y = y0 + cell_h - max(h, 28) - 14
        draw.rectangle([in_x - 3, in_y - 3, in_x + w + 2, in_y + h + 2], fill=(42, 48, 63, 255), outline=(88, 99, 124, 255))
        sheet.alpha_composite(im, (in_x, in_y))

        # Labels at bottom-left
        short_id = item_id.replace("jp-j19-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 24), f"{wt}x{ht} ({w}x{h}px) | Class {fcls}", fill=(154, 166, 188, 255))

    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, int, int, str, Path]] = []
    for item_id, wt, ht, fcls, fn in ITEMS:
        cv = fn()
        assert (cv.w, cv.h) == (wt * 16, ht * 16), f"{item_id}: expected {wt*16}x{ht*16}, got {cv.w}x{cv.h}"
        out_png = PIECES_DIR / f"{item_id}.png"
        cv.save(out_png)
        written.append((item_id, wt, ht, fcls, out_png))
        print(f"Generated {out_png.name} ({cv.w}x{cv.h}, Class {fcls})")

    build_preview_4x(written, PREVIEW_PATH)
    print(f"Wrote QA sheet -> {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
