#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b09.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b09
Title: 학교 옥상 철망 펜스·물탱크·실외기·옥상 벤치 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
sys.path.insert(0, str(REPO_ROOT / "harness" / "object-gen-v2"))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"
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

    def ellipse_ring(self, cx: float, cy: float, rx: float, ry: float, col: RGBA, steps: int = 96) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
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
# 1. mc-w02-rof-fnc (3x3 = 48x48, Class B)
# Galvanized steel chain-link school rooftop safety fence section with top handrail bar.
# ---------------------------------------------------------------------------
def make_rof_fnc() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cn = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Low 3/4 Concrete Rooftop Parapet Curb Base (x=2..45, y=35..44)
    # 4px horizontal top coping ledge (y=35..38) + vertical front face (y=39..44)
    c.rect(2, 35, 45, 38, cn[4])
    c.hline(2, 45, 35, cn[6])
    c.hline(2, 45, 38, cn[3])
    c.rect(2, 39, 45, 44, cn[2])
    c.hline(2, 45, 39, pv[2])
    # Concrete expansion joint seams & subtle rain stain
    c.vline(16, 35, 44, cn[1])
    c.vline(31, 35, 44, cn[1])
    c.vline(24, 39, 42, pv[3])

    # Three Galvanized Steel Fence Posts + Top/Mid/Bottom Rails (x=4..43, y=4..36)
    posts_x = [4, 23, 42]
    for px0 in posts_x:
        # Angled anti-climb top arm tilting slightly back-up (y=3..7)
        c.line(px0, 7, px0 + 1, 3, st[4])
        c.px(px0 + 1, 3, wh[5])
        # Main vertical galvanized pipe post (y=7..36)
        c.rect(px0, 7, px0 + 1, 36, st[3])
        c.vline(px0, 7, 36, st[5])
        # Bolted steel base flange on concrete coping
        c.rect(px0 - 1, 36, px0 + 2, 37, st[2])
        c.hline(px0 - 1, px0 + 2, 36, st[5])

    # Top safety tension wires along angled arms (y=3 and y=5)
    c.hline(5, 43, 3, st[4])
    c.hline(5, 43, 5, st[4])

    # Heavy Top Handrail Pipe (y=7..8), Mid Brace Rail (y=21), Bottom Tension Bar (y=34)
    c.hline(4, 43, 7, wh[5])
    c.hline(4, 43, 8, st[3])
    c.hline(4, 43, 21, st[4])
    c.hline(4, 43, 34, st[3])

    # Outline solid concrete curb & structural pipe frame BEFORE weaving open-air diamond wire mesh
    # so the diamond mesh preserves crisp see-through sky openings!
    c.outline_silhouette(st[0], 1, 1, 46, 45)

    # Crisp Woven Galvanized Diamond Chain-Link Mesh inside bays (x=6..22 and x=25..41, y=9..33)
    for bx0, bx1 in ((6, 22), (25, 41)):
        for y in range(9, 34):
            if y == 21:
                continue
            for x in range(bx0, bx1 + 1):
                if (x + y) % 4 == 0:
                    c.px(x, y, st[5] if (y < 20) else st[4])
                elif (x - y) % 4 == 0:
                    c.px(x, y, st[3])

    c.shadow_under(3, 46, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-rof-tnk (3x3 = 48x48, Class B)
# Elevated pale-blue cylindrical rooftop water storage tank on bolted steel legs with side ladder.
# ---------------------------------------------------------------------------
def make_rof_tnk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    tl = R["tile"]
    gl = R["glass"]
    bl = R["blue"]
    st = R["steel"]
    cn = R["concrete"]
    rd = R["red"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Concrete footing pads & Cross-Braced Galvanized Steel Support Frame (x=8..36, y=29..44)
    for lx in (9, 20, 32):
        c.rect(lx - 1, 42, lx + 3, 44, cn[3])
        c.hline(lx - 1, lx + 3, 42, cn[5])
        c.rect(lx, 29, lx + 2, 42, st[3])
        c.vline(lx, 29, 41, st[5])
    # Rear recessed leg + steel X-bracing girders
    c.rect(15, 29, 16, 39, st[1])
    c.rect(27, 29, 28, 39, st[1])
    c.line(11, 31, 20, 40, st[2])
    c.line(20, 31, 11, 40, st[4])
    c.line(22, 31, 32, 40, st[2])
    c.line(32, 31, 22, 40, st[4])
    # Steel ring girder cradle under tank (y=29..31)
    c.rect(7, 29, 36, 31, st[2])
    c.hline(7, 36, 29, st[5])

    # Main Downcomer Water Pipe & Red Gate-Valve Handwheel under center (x=24..26, y=31..43)
    c.rect(24, 31, 25, 43, st[4])
    c.hline(23, 27, 36, rd[3])
    c.vline(26, 35, 37, rd[4])

    # Cylindrical Pale-Blue FRP Rooftop Water Tank Body (x=7..35, y=8..29)
    # 3/4 radial cylinder shading: bright sunlit sky-blue left -> cool steel-blue right shadow
    c.rect(7, 8, 35, 29, tl[4])
    c.rect(8, 8, 22, 29, tl[5])
    c.rect(10, 8, 17, 29, gl[5])
    c.vline(11, 9, 28, gl[6])
    c.rect(30, 8, 35, 29, tl[2])
    c.vline(34, 9, 28, tl[1])

    # Horizontal bolted FRP reinforcing ribs across cylinder (y=15, y=22)
    for ry in (15, 22):
        c.hline(7, 35, ry, tl[3])
        c.hline(8, 21, ry - 1, gl[6])
        for bx in range(9, 34, 5):
            c.px(bx, ry, st[5])

    # Domed 3/4 Elliptical Tank Roof & Top Bolted Manhole Hatch (cx=21.0, cy=8.0, rx=14.2, ry=3.8)
    c.ellipse(21.0, 8.2, 14.2, 3.6, tl[5])
    c.ellipse(19.5, 7.8, 11.0, 2.8, gl[6])
    # Raised circular inspection hatch cover on tank crown
    c.ellipse(21.0, 6.5, 4.5, 1.8, st[3])
    c.ellipse(21.0, 5.8, 4.2, 1.5, st[5])
    c.hline(19, 22, 5, wh[5])

    # Vertical water-level sight gauge on front-left (x=14, y=11..27)
    c.vline(14, 11, 27, wh[5])
    c.vline(14, 16, 26, bl[4])
    c.px(14, 16, rd[4])  # float level indicator

    # Side Galvanized Steel Maintenance Ladder climbing right side (x=37..41, y=7..44)
    c.hline(35, 38, 10, st[4])  # upper standoff bracket
    c.hline(35, 38, 25, st[3])  # lower standoff bracket
    c.vline(38, 6, 44, st[5])
    c.vline(41, 6, 44, st[3])
    c.hline(38, 41, 6, wh[5])   # top handrail loop
    for rung_y in range(10, 43, 4):
        c.hline(39, 40, rung_y, st[5])

    c.outline_silhouette(tl[0], 5, 3, 43, 46)
    c.shadow_under(8, 42, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-rof-ac (2x2 = 32x32, Class B)
# Boxy cream-gray commercial HVAC rooftop condenser unit with twin dark spinning fan grilles.
# ---------------------------------------------------------------------------
def make_rof_ac() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cn = R["concrete"]
    st = R["steel"]
    ku = R["kuro"]
    yl = R["yellow"]
    ch = R["cha"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Heavy rubber anti-vibration mounting skids at base (x=3..26, y=27..28)
    c.rect(4, 27, 9, 28, ku[1])
    c.rect(20, 27, 25, 28, ku[1])

    # Boxy Cream-Gray Sheet-Metal Condenser Cabinet (x=3..25, y=5..26)
    # 6px deep 3/4 top service lid (y=5..10)
    c.rect(3, 5, 25, 10, cn[5])
    c.hline(3, 25, 5, cn[6])
    c.vline(3, 5, 10, cn[6])
    c.frame(5, 6, 23, 9, cn[4])
    # Front elevation cabinet face (y=11..26)
    c.rect(3, 11, 25, 26, cn[4])
    c.hline(3, 25, 11, cn[6])
    c.vline(3, 11, 26, cn[5])
    c.vline(25, 5, 26, cn[2])
    c.hline(3, 25, 26, cn[2])

    # Twin Dark Circular Spinning Fan Grilles side-by-side (cx=8.5 & cx=18.5, cy=18.5, r=4.4)
    for cx_f in (8.5, 18.5):
        c.ellipse(cx_f, 18.5, 4.4, 4.4, ku[0])
        # Swept dark fan blades + silver center motor hub
        c.line(int(cx_f) - 2, 16, int(cx_f) + 2, 21, ku[3])
        c.line(int(cx_f) + 2, 16, int(cx_f) - 2, 21, ku[2])
        c.rect(int(cx_f), 18, int(cx_f) + 1, 19, st[5])
        # Protective concentric/cross wire guard grille
        c.ellipse_ring(cx_f, 18.5, 4.3, 4.3, cn[2], steps=24)
        c.hline(int(cx_f) - 4, int(cx_f) + 4, 18, st[4])
        c.vline(int(cx_f), 14, 23, st[4])

    # Yellow high-voltage caution decal & brand badge on upper-right corner
    c.rect(22, 12, 23, 13, yl[4])
    c.hline(4, 7, 12, R["blue"][3])

    # Side electrical disconnect box & insulated copper refrigerant lines exiting right (x=26..29, y=14..27)
    c.rect(26, 14, 28, 19, st[3])
    c.vline(26, 14, 18, wh[4])
    c.vline(27, 20, 27, ku[2])  # black foam suction line
    c.vline(28, 20, 27, ch[5])  # copper liquid line

    c.outline_silhouette(cn[0], 1, 3, 30, 29)
    c.shadow_under(4, 29, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-rof-vnt (2x2 = 32x32, Class B)
# Bent galvanized sheet-metal rooftop ventilation exhaust duct with louvered cowl.
# ---------------------------------------------------------------------------
def make_rof_vnt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    cn = R["concrete"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Concrete & flashed galvanized roof penetration curb on left-center (x=5..17, y=22..28)
    c.rect(5, 22, 17, 24, cn[5])
    c.hline(5, 17, 22, cn[6])
    c.rect(5, 25, 17, 28, cn[3])
    # Auxiliary steel support strut under overhanging cowl on right (x=22..24, y=20..28)
    c.rect(22, 20, 23, 28, st[3])
    c.hline(21, 24, 28, cn[3])

    # Vertical Galvanized Riser Duct (x=7..15, y=9..23)
    c.rect(7, 9, 15, 23, st[4])
    c.rect(7, 9, 10, 23, st[5])
    c.vline(8, 10, 22, cw[5])  # bright metallic highlight
    c.vline(15, 10, 22, st[2])
    # Bolted duct flange collar at y=17
    c.hline(6, 16, 17, st[6])
    c.hline(6, 16, 18, st[2])

    # Mitered 3/4 90-Degree Gooseneck Elbow & Horizontal Hood (x=7..27, y=4..14)
    # 5px 3/4 top sloped sheet-metal plane (y=4..8)
    c.poly([(9, 4), (24, 4), (27, 8), (7, 8)], st[5])
    c.hline(9, 24, 4, wh[5])
    c.line(15, 4, 15, 8, st[3])  # Pittsburgh sheet-metal lock seam
    c.line(21, 4, 23, 8, st[3])

    # Front elevation of elbow & flared exhaust hood (x=7..27, y=9..20)
    c.rect(7, 9, 27, 14, st[4])
    c.hline(7, 27, 9, cw[5])
    c.rect(17, 14, 27, 20, st[3])
    # Diagonal sheet-metal cross-break crease lines on duct side
    c.line(8, 9, 14, 14, st[3])
    c.line(14, 9, 8, 14, st[5])

    # Recessed Louvered Exhaust Cowl Grille facing front-right (x=18..26, y=11..19)
    c.rect(18, 11, 26, 19, ku[1])
    c.frame(18, 11, 26, 19, st[5])
    for ly in (13, 15, 17):
        c.hline(19, 25, ly, st[4])
        c.hline(19, 25, ly + 1, ku[0])

    c.outline_silhouette(st[0], 3, 2, 29, 29)
    c.shadow_under(6, 26, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-rof-sol (3x2 = 48x32, Class B)
# Angled dark-blue gridded photovoltaic solar panel module mounted on aluminum rooftop struts.
# ---------------------------------------------------------------------------
def make_rof_sol() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    nv = R["navy"]
    bl = R["blue"]
    gl = R["glass"]
    st = R["steel"]
    cn = R["concrete"]
    wh = R["white"]
    yl = R["yellow"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Concrete rooftop ballast blocks & aluminum rear/front A-frame struts (y=19..28)
    for sx in (7, 23, 38):
        # Concrete ballast sleeper block
        c.rect(sx - 2, 25, sx + 3, 27, cn[3])
        c.hline(sx - 2, sx + 3, 25, cn[5])
        # Rear tall aluminum leg & diagonal brace visible at edges/underneath
        c.vline(sx, 19, 25, st[4])
        c.line(sx, 25, sx + 2, 20, st[3])
    # Under-panel DC inverter junction box & black conduit
    c.rect(14, 23, 17, 25, ku[2])
    c.px(15, 24, yl[4])
    c.hline(17, 23, 24, ku[1])

    # Tilted 3/4 Photovoltaic Solar Array Frame (x=4..43, y=5..22)
    # Slight 3/4 trapezoidal tilt: top back edge x=6..41 at y=5, front bottom edge x=3..44 at y=22
    c.poly([(6, 5), (41, 5), (44, 22), (3, 22)], st[5])
    c.hline(6, 41, 5, wh[5])
    c.hline(3, 44, 22, st[3])
    c.hline(3, 44, 23, st[2])  # 1px bottom aluminum extrusion thickness

    # Twin Monocrystalline Deep-Cobalt PV Cell Modules (left & right bays separated by center aluminum bar x=23..24)
    c.poly([(7, 6), (22, 6), (22, 21), (5, 21)], nv[2])
    c.poly([(25, 6), (40, 6), (42, 21), (25, 21)], nv[2])

    # Horizontal & vertical silver busbar cell grid lines across both PV panels
    for gy in (9, 13, 17):
        c.hline(6, 22, gy, bl[4])
        c.hline(25, 41, gy, bl[4])
    for gx in (11, 15, 19, 29, 33, 37):
        c.vline(gx, 6, 21, bl[3])

    # Rich cobalt sky gradient & crisp diagonal tempered-glass solar sheen
    for y in range(7, 21):
        if y in (9, 13, 17):
            continue
        for x in range(6, 42):
            if 22 < x < 25 or x in (11, 15, 19, 29, 33, 37):
                continue
            d = x + y
            if 20 <= d <= 23 or 42 <= d <= 44:
                c.px(x, y, gl[5] if d in (21, 43) else bl[4])
            elif y < 12:
                c.px(x, y, bl[2])

    c.outline_silhouette(nv[0], 1, 3, 46, 29)
    c.shadow_under(5, 44, 27, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-rof-bnc (3x2 = 48x32, Class B)
# Weathered slatted wood rooftop hangout bench with a lunchbox and drink carton left on top.
# ---------------------------------------------------------------------------
def make_rof_bnc() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sn = R["stone"]
    st = R["steel"]
    rd = R["red"]
    pk = R["pink"]
    tl = R["teal"]
    wh = R["white"]
    yl = R["yellow"]
    sh = R["asphalt"][0]

    # Recessed rear wooden legs (3/4 depth)
    for lx in (8, 24, 39):
        c.rect(lx, 20, lx + 2, 24, wd[1])

    # Front timber frame apron & three sturdy block legs (y=19..27)
    c.rect(4, 19, 43, 21, wd[2])
    c.hline(4, 43, 19, dw[1])
    for lx in (5, 22, 40):
        c.rect(lx, 20, lx + 2, 27, wd[3])
        c.vline(lx, 20, 26, cd[4])

    # Wide 3/4 Weathered Slatted Wood Platform Deck (평상, x=3..44, y=8..18 -> 4 distinct planks!)
    plank_ys = [(8, 9), (11, 12), (14, 15), (17, 18)]
    for idx_p, (py0, py1) in enumerate(plank_ys):
        base_c = cd[4] if idx_p % 2 == 0 else cd[3]
        hi_c = cd[5] if idx_p == 0 else sn[4]
        c.rect(3, py0, 44, py1, base_c)
        c.hline(3, 44, py0, hi_c)
        # Weathered driftwood grain streaks & galvanized nail heads
        for gx in (9 + idx_p * 3, 28 - idx_p * 2, 36):
            c.hline(gx, gx + 3, py1, sn[3])
        for nx in (6, 23, 41):
            c.px(nx, py1, st[4])
        if py1 < 18:
            c.hline(3, 44, py1 + 1, dw[1])  # 1px dark slat gap

    # Student Wrapped Bento Lunchbox + Chopsticks left on left-center of bench (x=10..17, y=9..14)
    c.rect(10, 10, 17, 14, rd[3])
    c.rect(11, 10, 16, 12, pk[4])       # furoshiki cloth knot top
    c.px(13, 9, pk[5])                  # tied cloth bow ear
    c.px(14, 9, pk[4])
    c.vline(13, 10, 14, wh[6])          # white elastic bento band
    c.hline(11, 17, 15, cd[6])          # wooden chopsticks beside bento

    # Chilled Mint/Melon Milk Gable-Top Drink Carton with White Straw (x=26..29, y=8..13)
    c.rect(26, 10, 29, 13, tl[4])
    c.vline(26, 10, 13, wh[6])
    c.hline(26, 29, 9, wh[5])           # pitched paper gable top
    c.px(27, 11, yl[4])                 # fruit icon on carton
    c.line(28, 8, 30, 7, wh[6])         # bent drinking straw

    c.outline_silhouette(dw[0], 1, 5, 46, 28)
    c.shadow_under(5, 45, 27, 28, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-rof-grd (3x2 = 48x32, Class B)
# Raised cedar rooftop garden planter box growing lush tomato vines and herbs.
# STRICT RULE: Clustered multi-lobed organic foliage (NEVER smooth ovals!).
# ---------------------------------------------------------------------------
def make_rof_grd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    dw = R["darkwood"]
    sl = R["soil"]
    sw = R["straw"]
    fl = R["foliage"]
    gr = R["green"]
    ms = R["moss"]
    rd = R["red"]
    og = R["orange"]
    wh = R["white"]
    cr = R["cream"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # Raised Cedar Planter Bed Box (x=4..43, y=14..28)
    # 3/4 Rim & dark rich potting soil bed visible inside top plane (y=14..18)
    c.rect(4, 14, 43, 18, cd[4])
    c.hline(4, 43, 14, cd[6])
    c.rect(6, 15, 41, 17, sl[1])
    # Clumped organic soil texture (2-3px soil crumbs, zero smooth gradient)
    for sx in (8, 14, 21, 28, 35, 39):
        c.hline(sx, sx + 1, 16, sl[2])
        c.px(sx + 1, 15, sl[0])

    # Front cedar plank courses (y=19..27) + corner 4x4 posts & galvanized L-brackets
    c.rect(4, 19, 43, 27, cd[3])
    c.hline(4, 43, 19, cd[5])
    c.hline(6, 41, 22, wd[2])
    c.hline(6, 41, 25, wd[2])
    c.hline(4, 43, 27, wd[2])
    for px0 in (4, 23, 41):
        c.rect(px0, 14, px0 + 2, 28, cd[4])
        c.hline(px0, px0 + 2, 14, cd[6])
        c.vline(px0, 15, 27, cd[5])
        c.rect(px0, 20, px0 + 1, 21, st[4])  # galvanized bracket bolt

    # Bamboo Trellis Stakes rising out of soil on left & center (x=11, 19, 27, y=3..16)
    for tx in (11, 19, 27):
        c.vline(tx, 3, 16, sw[4])
        c.px(tx, 3, sw[5])
    c.hline(10, 28, 6, sw[3])   # upper bamboo cross-tie
    c.hline(10, 28, 11, sw[3])  # lower bamboo cross-tie

    # Hand-sculpted Multi-Lobed Clustered Organic Foliage (ZERO ellipses/ovals!)
    # Deep cool leaf-shadow pockets first (irregular jagged leaf clusters on tomato vines x=7..30)
    shadow_tufts = [
        (8, 11, 4, 4), (12, 8, 5, 5), (9, 5, 4, 3),
        (17, 10, 5, 5), (16, 5, 5, 4), (21, 7, 4, 5),
        (24, 11, 5, 4), (25, 6, 5, 4), (13, 13, 4, 3), (21, 13, 4, 3),
    ]
    for tx, ty, tw, th in shadow_tufts:
        c.rect(tx, ty, tx + tw - 1, ty + th - 1, fl[1])
        # Carve jagged notch corners so every cluster is serrated/lobed, never boxy or oval
        c.px(tx, ty, None)
        c.px(tx + tw - 1, ty + th - 1, None)

    # Mid-tone tomato vine leaf lobes (overlapping 2-3px serrated leaflets with deep crevices left visible)
    mid_lobes = [
        (8, 11, 3, 2, fl[3]), (10, 13, 3, 2, fl[2]), (9, 5, 3, 2, fl[4]),
        (12, 8, 3, 2, fl[3]), (14, 10, 3, 2, fl[2]), (16, 5, 3, 2, fl[4]),
        (17, 10, 3, 3, fl[3]), (19, 7, 3, 2, fl[3]), (21, 12, 3, 2, fl[2]),
        (25, 6, 3, 2, fl[4]), (24, 11, 3, 2, fl[3]), (27, 9, 3, 2, fl[2]),
    ]
    for lx, ly, lw, lh, lcol in mid_lobes:
        c.rect(lx, ly, lx + lw - 1, ly + lh - 1, lcol)

    # Sunlit top-left leaf crown tufts (crisp 1-3px bright foliage tips)
    sun_tips = [
        (9, 5, fl[5]), (10, 5, fl[6]), (8, 10, fl[5]), (12, 7, fl[5]), (13, 8, fl[4]),
        (16, 4, fl[6]), (17, 5, fl[5]), (17, 9, fl[5]), (20, 7, fl[5]),
        (25, 5, fl[6]), (26, 6, fl[5]), (24, 10, fl[5]),
    ]
    for sx, sy, scol in sun_tips:
        c.px(sx, sy, scol)

    # Ripe crimson & orange-blush cherry tomatoes hanging in clusters among vine pockets!
    tomatoes = [
        (11, 10, rd[4]), (12, 11, rd[3]),
        (18, 8, rd[4]), (19, 9, og[4]),
        (15, 13, rd[3]),
        (26, 10, rd[4]), (27, 11, rd[3]),
        (22, 13, og[4]),
    ]
    for rx, ry, rcol in tomatoes:
        c.rect(rx, ry, rx + 1, ry + 1, rcol)
        c.px(rx, ry, rd[5] if rcol == rd[4] else og[5])

    # Right section of planter (x=31..40, y=9..16): Low bushy multi-sprigged rosemary & basil herb clusters
    herb_sprigs = [
        (32, 12, 3, 4, gr[2], gr[4]),
        (35, 10, 3, 5, fl[2], gr[5]),
        (38, 12, 3, 4, ms[2], ms[4]),
    ]
    for hx, hy, hw, hh, sh_c, hi_c in herb_sprigs:
        c.rect(hx, hy + 1, hx + hw - 1, hy + hh - 1, sh_c)
        c.px(hx, hy, hi_c)
        c.px(hx + 2, hy, hi_c)
        c.px(hx + 1, hy + 1, hi_c)
        c.px(hx, hy + 2, hi_c)
    # Small wooden botany club plant label stick at x=31, y=13..16
    c.vline(31, 14, 16, cd[5])
    c.rect(30, 12, 32, 13, cr[5])

    c.outline_silhouette(dw[0], 2, 1, 45, 29)
    c.shadow_under(5, 45, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-rof-ant (2x4 = 32x64, Class C)
# Tall lattice steel rooftop radio and weather telemetry antenna mast with red warning beacon.
# ---------------------------------------------------------------------------
def make_rof_ant() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    st = R["steel"]
    cn = R["concrete"]
    cw = R["coolwhite"]
    wh = R["white"]
    rd = R["red"]
    og = R["orange"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Bolted Concrete Rooftop Pier Foundation (x=8..23, y=53..60)
    c.rect(8, 53, 23, 55, cn[5])
    c.hline(8, 23, 53, cn[6])
    c.rect(8, 56, 23, 60, cn[3])
    c.hline(8, 23, 60, cn[2])
    # Steel anchor baseplates
    c.rect(9, 52, 12, 54, st[3])
    c.rect(19, 52, 22, 54, st[3])

    # Tapered Galvanized Lattice Radio Tower Legs (y=9..52)
    # Left leg: x=10 at y=52 -> x=14 at y=10; Right leg: x=21 at y=52 -> x=17 at y=10
    # Dark rear center leg for 3/4 depth
    c.vline(15, 10, 52, st[2])
    c.line(10, 52, 14, 10, st[5])
    c.line(11, 52, 15, 10, st[4])
    c.line(21, 52, 17, 10, st[3])
    c.line(20, 52, 16, 10, st[4])

    # Horizontal steel girts & X-lattice cross-bracing bays
    bays_y = [12, 19, 27, 35, 43, 51]
    for i in range(len(bays_y) - 1):
        y0_b, y1_b = bays_y[i], bays_y[i + 1]
        lx0 = int(round(14 - 4 * (y0_b - 10) / 42.0))
        rx0 = int(round(17 + 4 * (y0_b - 10) / 42.0))
        lx1 = int(round(14 - 4 * (y1_b - 10) / 42.0))
        rx1 = int(round(17 + 4 * (y1_b - 10) / 42.0))
        c.hline(lx0, rx0, y0_b, st[5])
        c.line(lx0, y0_b, rx1, y1_b, st[3])
        c.line(rx0, y0_b, lx1, y1_b, st[4])

    # Weatherproof Telemetry Control Box mounted on lower mast (x=12..19, y=43..50)
    c.rect(12, 43, 19, 50, cw[3])
    c.hline(12, 19, 43, wh[5])
    c.frame(12, 43, 19, 50, st[3])
    c.px(17, 46, rd[3])  # warning decal

    # Parabolic White Microwave Drum Dish mounted on left mid-mast (x=5..11, y=26..33)
    c.hline(10, 12, 29, st[3])
    c.ellipse(8.0, 29.5, 3.0, 3.8, cw[4])
    c.ellipse(7.5, 29.2, 2.0, 2.8, wh[6])
    c.px(6, 29, st[4])  # feed horn tip

    # Weather Anemometer Wind-Cups & Vane Arm extending right (x=18..26, y=20..23)
    c.hline(18, 25, 22, st[5])
    c.vline(23, 20, 22, st[6])
    c.px(21, 20, wh[6])  # wind cups
    c.px(25, 20, cw[4])

    # Yagi Directional Broadcast Dipole Cross-Elements near top (x=7..24, y=13..17)
    c.hline(7, 24, 15, st[5])
    for dx_y in (8, 11, 20, 23):
        c.vline(dx_y, 13, 17, wh[5])

    # Top lightning rod finial & red beacon housing (x=15..16, y=2..9)
    c.vline(15, 2, 6, st[6])
    c.rect(14, 7, 17, 9, ku[2])

    c.outline_silhouette(st[0], 3, 1, 28, 62)
    c.shadow_under(9, 25, 60, 62, sh)

    # Glowing Red Aviation Obstruction Warning Beacon drawn AFTER outline!
    c.rect(15, 6, 16, 8, rd[4])
    c.px(15, 6, wh[6])
    c.px(16, 7, og[5])
    c.px(14, 7, rd[3])
    c.px(17, 7, rd[3])
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-rof-dor (2x3 = 32x48, Class B)
# Industrial gray steel rooftop stairwell access door with push-bar and green EXIT sign.
# ---------------------------------------------------------------------------
def make_rof_dor() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cn = R["concrete"]
    pv = R["pavement"]
    st = R["steel"]
    tl = R["tile"]
    gl = R["glass"]
    ku = R["kuro"]
    gr = R["green"]
    wh = R["white"]
    sh = R["asphalt"][0]

    # Concrete Stairwell Penthouse Bulkhead Frame (x=3..28, y=3..43)
    c.rect(3, 3, 28, 6, cn[5])     # 3/4 bulkhead wall coping top
    c.hline(3, 28, 3, cn[6])
    c.rect(3, 7, 28, 43, cn[3])    # concrete wall surround
    c.vline(3, 4, 43, cn[4])
    c.vline(28, 4, 43, pv[2])

    # Protruding Galvanized Sloped Rain Canopy Hood over doorway (x=4..27, y=9..12)
    c.rect(4, 9, 27, 11, st[5])
    c.hline(4, 27, 9, wh[5])
    c.hline(4, 27, 12, ku[1])      # deep eave shadow under canopy

    # Illuminated Emergency EXIT Sign Housing above canopy (x=11..20, y=5..8)
    c.rect(11, 5, 20, 8, ku[2])

    # Recessed Heavy Industrial Gray Steel Fire Door (x=7..24, y=13..41)
    c.rect(7, 13, 24, 41, ku[1])   # dark steel doorframe reveal
    c.rect(8, 14, 23, 41, tl[3])
    c.rect(8, 14, 16, 41, tl[4])   # subtle top-left lit door plane
    c.vline(8, 15, 40, st[4])      # left hinge edge
    # Three heavy barrel hinges on left
    for hy in (17, 26, 36):
        c.vline(8, hy, hy + 1, st[5])

    # Wire-Reinforced Safety Glass Vision Lite Window (x=13..18, y=17..23)
    c.rect(13, 17, 18, 23, st[2])
    c.rect(14, 18, 17, 22, gl[2])
    c.line(14, 21, 17, 18, gl[5])  # diagonal sky reflection

    # Chrome Panic Push-Bar Handle across door waist (x=10..21, y=28..29)
    c.rect(10, 28, 21, 29, st[5])
    c.hline(10, 21, 28, wh[5])
    c.px(10, 29, ku[2])
    c.px(21, 29, ku[2])

    # Raised Concrete Weather-Threshold Step at bottom (x=3..28, y=42..45)
    c.rect(3, 42, 28, 43, cn[5])
    c.rect(3, 44, 28, 45, cn[2])

    c.outline_silhouette(pv[0], 1, 1, 30, 46)
    c.shadow_under(4, 29, 45, 46, sh)

    # Glowing Green Emergency EXIT Sign Pictogram drawn AFTER outline!
    c.rect(12, 6, 19, 7, gr[4])
    c.px(14, 6, wh[6])
    c.px(15, 7, wh[6])
    c.px(17, 6, gr[5])
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-rof-drn (1x1 = 16x16, Class A, decal=True)
# Flat square cast-iron rooftop stormwater drain grate inset on concrete.
# ---------------------------------------------------------------------------
def make_rof_drn() -> Canvas:
    c = Canvas(1, 1)  # 16x16, flat walkable floor decal (NO cast shadow)
    cn = R["concrete"]
    pv = R["pavement"]
    as_ = R["asphalt"]
    st = R["steel"]

    # Recessed concrete gutter collar flush with roof slab (x=1..14, y=1..14)
    c.rect(1, 1, 14, 14, cn[2])
    c.hline(1, 14, 14, cn[4])
    c.vline(14, 1, 14, cn[3])
    c.hline(1, 13, 1, pv[1])
    c.vline(1, 1, 13, pv[1])

    # Cast-iron square grate frame & dark stormwater sump pit (x=3..12, y=3..12)
    c.rect(3, 3, 12, 12, as_[0])
    c.frame(3, 3, 12, 12, st[2])

    # Parallel cast-iron drainage bars + central reinforcement rib
    for bx in (5, 7, 9, 11):
        c.vline(bx, 4, 11, st[3])
        c.px(bx, 4, st[4])
    c.hline(4, 11, 7, st[2])
    c.hline(4, 11, 8, as_[2])

    # Four corner anchor bolt heads
    for cx_b, cy_b in ((3, 3), (12, 3), (3, 12), (12, 12)):
        c.px(cx_b, cy_b, st[4])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-rof-fnc", 3, 3, "Class B", make_rof_fnc),
    ("mc-w02-rof-tnk", 3, 3, "Class B", make_rof_tnk),
    ("mc-w02-rof-ac", 2, 2, "Class B", make_rof_ac),
    ("mc-w02-rof-vnt", 2, 2, "Class B", make_rof_vnt),
    ("mc-w02-rof-sol", 3, 2, "Class B", make_rof_sol),
    ("mc-w02-rof-bnc", 3, 2, "Class B", make_rof_bnc),
    ("mc-w02-rof-grd", 3, 2, "Class B", make_rof_grd),
    ("mc-w02-rof-ant", 2, 4, "Class C", make_rof_ant),
    ("mc-w02-rof-dor", 2, 3, "Class B", make_rof_dor),
    ("mc-w02-rof-drn", 1, 1, "Class A (decal)", make_rof_drn),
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
    cell_w, cell_h = 360, 400
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC02 Modern Campus - Batch mc02_b09 School Rooftop Props (4x QA | fable-city.json)",
        fill=(235, 238, 245, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 31, 42, 255),
            outline=(70, 76, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 10
        stage_zone_h = 266
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 59, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 80, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 80, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 112, 136, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 42, 56, 255), outline=(112, 120, 146, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 176, 198, 255))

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
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("mc02_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
