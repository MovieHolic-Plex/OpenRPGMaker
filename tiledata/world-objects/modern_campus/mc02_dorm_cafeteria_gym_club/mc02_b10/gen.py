#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC02 batch mc02_b10.

Slug: mc02_dorm_cafeteria_gym_club / Batch: mc02_b10
Title: 수영장·라커룸·샤워부스 소품 (10)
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
# 1. mc-w02-pol-blk (2x2 = 32x32, Class B)
# Angled white-and-blue fiberglass competitive swimming starting block with non-slip top and number 4.
# ---------------------------------------------------------------------------
def make_pol_blk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    bl = R["blue"]
    nv = R["navy"]
    st = R["steel"]
    sh = R["asphalt"][0]

    # Bolted stainless deck anchor flange (x=9..22, y=25..28)
    c.rect(9, 26, 22, 28, st[4])
    c.hline(9, 22, 26, st[6])
    for bx in (10, 21):
        c.px(bx, 27, st[2])

    # Slanted Fiberglass Pedestal Column with Lane Number "4" (x=10..21, y=14..25)
    c.rect(10, 14, 21, 25, cw[4])
    c.vline(10, 14, 25, wh[6])
    c.vline(21, 14, 25, cw[2])
    # Royal-blue racing side stripes
    c.vline(11, 15, 25, bl[4])
    c.vline(20, 15, 25, bl[3])
    # Crisp pixel glyph "4" on front placard (x=14..17, y=17..22)
    c.vline(14, 17, 20, nv[1])
    c.hline(14, 17, 20, nv[1])
    c.vline(17, 17, 22, nv[1])

    # Chrome Tubular Backstroke Start Handgrips jutting from front-sides (y=15..19)
    c.rect(7, 16, 9, 18, st[5])
    c.px(7, 17, cw[2])
    c.rect(22, 16, 24, 18, st[4])
    c.px(24, 17, st[2])

    # Angled 3/4 Non-Slip Diving Platform Top (x=5..26, y=5..14)
    c.poly([(7, 5), (24, 5), (26, 13), (5, 13)], wh[6])
    c.hline(5, 26, 14, cw[3])  # front fiberglass apron lip
    # Textured Royal-Blue Anti-Slip Sanded Tread Surface (x=7..24, y=6..12)
    c.poly([(8, 6), (23, 6), (24, 12), (7, 12)], bl[3])
    for ty in (8, 10, 12):
        for tx in range(8, 24, 2):
            c.px(tx, ty, bl[4] if ty < 12 else bl[2])
    # Adjustable Rear Track-Start Wedge Block on back of platform (x=10..21, y=4..6)
    c.rect(10, 4, 21, 6, bl[2])
    c.hline(10, 21, 4, bl[5])

    c.outline_silhouette(nv[0], 3, 2, 28, 29)
    c.shadow_under(8, 24, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 2. mc-w02-pol-chr (2x3 = 32x48, Class B)
# Elevated white steel lifeguard tower chair holding a red rescue buoy tube (with parasol).
# ---------------------------------------------------------------------------
def make_pol_chr() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    wh = R["white"]
    cw = R["coolwhite"]
    st = R["steel"]
    rd = R["red"]
    mp = R["maple"]
    bl = R["blue"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Splayed White Powder-Coated Tubular Steel Tower Legs (y=23..45)
    # Rear legs (darker coolwhite for 3/4 depth)
    c.line(11, 24, 9, 42, cw[2])
    c.line(20, 24, 22, 42, cw[2])
    c.hline(9, 22, 36, cw[2])
    # Front ladder legs (x=7..10 and x=21..24)
    c.line(10, 23, 7, 44, wh[6])
    c.line(11, 23, 8, 44, cw[4])
    c.line(21, 23, 24, 44, cw[4])
    c.line(20, 23, 23, 44, cw[3])
    # Non-slip blue step rungs & footboard platform along front ladder
    for ry, x0_r, x1_r in ((27, 9, 22), (32, 9, 22), (37, 8, 23), (41, 8, 23)):
        c.hline(x0_r, x1_r, ry, cw[4])
        if ry == 27:
            c.rect(10, 26, 21, 28, bl[3])  # wide lifeguard footrest board
            c.hline(10, 21, 26, bl[4])
        else:
            c.hline(x0_r + 2, x1_r - 2, ry, bl[3])
    # Rubber deck boots
    c.rect(6, 44, 8, 45, ku[2])
    c.rect(23, 44, 25, 45, ku[2])

    # Elevated Molded White Lifeguard Seat & Armrests (x=9..22, y=13..23)
    c.rect(10, 13, 21, 20, wh[5])
    c.hline(11, 20, 13, wh[6])
    c.rect(11, 15, 20, 19, cw[4])
    # 3/4 Seat pan & side armrests
    c.rect(9, 20, 22, 23, wh[6])
    c.hline(9, 22, 23, cw[3])
    c.hline(8, 10, 18, wh[6])
    c.hline(21, 23, 18, cw[4])

    # Chrome Umbrella Mast & Red-and-White Striped Pool Parasol Canopy at top (y=2..14)
    c.vline(10, 9, 19, st[5])
    # 3/4 Domed striped parasol (cx=14.5, cy=7.0, x=4..25, y=2..9)
    c.poly([(14, 2), (15, 2), (25, 8), (4, 8)], wh[6])
    # Alternating crimson gore panels across canopy
    c.poly([(14, 2), (10, 8), (6, 8)], rd[3])
    c.poly([(14, 2), (16, 8), (13, 8)], rd[4])
    c.poly([(15, 2), (23, 8), (19, 8)], rd[2])
    # Scalloped valance fringe along y=9
    for sx in range(4, 26):
        col_v = rd[3] if ((sx // 3) % 2 == 0) else wh[5]
        c.px(sx, 9, col_v)

    # Bright Crimson Torpedo Rescue Buoy Tube hung on right side of chair (x=23..26, y=18..31)
    c.line(22, 18, 24, 20, ku[2])  # black shoulder lanyard strap
    c.rect(23, 20, 26, 30, rd[3])
    c.vline(24, 20, 30, rd[4])
    c.vline(26, 21, 29, mp[2])
    c.hline(24, 25, 19, rd[4])
    c.hline(24, 25, 24, wh[6])     # white cross rescue band
    c.hline(24, 25, 31, rd[2])

    c.outline_silhouette(st[0], 2, 1, 28, 46)
    c.shadow_under(7, 26, 45, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 3. mc-w02-pol-rel (3x2 = 48x32, Class B)
# Rolling stainless pool reel wound tightly with red, white, and blue floating lane dividers.
# ---------------------------------------------------------------------------
def make_pol_rel() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    mp = R["maple"]
    bl = R["blue"]
    nv = R["navy"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Left & Right Brushed-Stainless T-Base End Frames on Blue Locking Casters (y=13..28)
    for ex in (5, 40):
        # 3/4 Horizontal T-foot bar (back caster + front caster)
        c.line(ex - 2, 26, ex + 3, 23, st[4])
        c.line(ex - 2, 27, ex + 3, 24, st[3])
        c.rect(ex - 3, 27, ex - 1, 28, bl[3])  # front wheel
        c.rect(ex + 2, 24, ex + 3, 25, bl[2])  # back wheel
        # Vertical stainless A-post rising to axle
        c.rect(ex, 13, ex + 1, 26, st[5])
        c.vline(ex, 13, 25, wh[5])

    # Circular stainless spool flange plates at x=9 and x=38 (y=7..23)
    c.ellipse(9.5, 15.0, 2.5, 7.8, st[4])
    c.ellipse(38.5, 15.0, 2.5, 7.8, st[3])

    # Thick Plump Spool Drum tightly wound with Red, White & Blue Floating Lane Discs (x=9..38, y=7..23)
    for x in range(10, 38):
        # Alternating Olympic lane-line color blocks every 3 columns (Red -> White -> Blue)
        seg = ((x - 10) // 3) % 3
        if seg == 0:
            hi, mid, lo, deep = rd[4], rd[3], rd[2], mp[1]
        elif seg == 1:
            hi, mid, lo, deep = wh[6], wh[5], cw[3], cw[1]
        else:
            hi, mid, lo, deep = bl[5], bl[4], bl[3], nv[2]

        for y in range(7, 24):
            if y <= 9:
                col = hi
            elif y <= 14:
                col = mid
            elif y <= 19:
                col = lo
            else:
                col = deep
            # Vertical wave-quelling turbine float ribbing
            if (x - 10) % 3 == 2 and 8 < y < 22:
                col = lo if y <= 14 else deep
            c.px(x, y, col)

    # Right-side Stainless Hand-Crank Wheel & Black Grip Knob (x=41..45, y=11..19)
    c.hline(39, 43, 15, st[5])
    c.ellipse_ring(43.0, 15.0, 2.0, 3.8, st[5], steps=20)
    c.hline(44, 45, 12, ku[2])

    c.outline_silhouette(nv[0], 1, 5, 46, 29)
    c.shadow_under(4, 44, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 4. mc-w02-pol-kck (2x2 = 32x32, Class B)
# PVC tubular pool-deck equipment rack stocked with bright yellow and cyan foam kickboards.
# ---------------------------------------------------------------------------
def make_pol_kck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    tl = R["teal"]
    bl = R["blue"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Caster wheels under 4 corners of PVC cart
    for wx, wy in ((5, 27), (25, 27), (8, 25), (23, 25)):
        c.rect(wx, wy, wx + 1, wy + 1, ku[2])

    # White Schedule-40 Tubular PVC Pipe Frame (x=4..27, y=9..27)
    # Rear PVC bar & uprights
    c.hline(6, 25, 9, cw[3])
    c.vline(7, 9, 25, cw[3])
    c.vline(24, 9, 25, cw[3])

    # Upright EVA Foam Kickboards slotted side-by-side in upper rack (x=7..24, y=4..17)
    boards = [
        (7, yl[4], yl[5], yl[2]),
        (10, tl[4], tl[5], tl[2]),
        (13, yl[4], yl[5], yl[2]),
        (16, bl[4], bl[5], bl[2]),
        (19, tl[4], tl[5], tl[2]),
        (22, yl[4], yl[5], yl[2]),
    ]
    for bx, b_mid, b_hi, b_sh in boards:
        # Rounded hydrodynamic kickboard nose at top (y=4..6) + slab body (y=6..17)
        c.hline(bx, bx + 1, 4, b_hi)
        c.rect(bx, 5, bx + 2, 17, b_mid)
        c.vline(bx, 5, 16, b_hi)
        c.vline(bx + 2, 6, 17, b_sh)

    # Lower Basket Bin stocked with Figure-8 Blue & White Foam Pull-Buoys (x=6..25, y=19..25)
    c.rect(6, 19, 25, 25, cw[2])
    pull_buoys = [(8, 21, bl[4], wh[6]), (14, 21, tl[4], wh[6]), (20, 21, bl[4], yl[4])]
    for px0, py0, c1, c2 in pull_buoys:
        c.rect(px0, py0, px0 + 3, py0 + 2, c1)
        c.vline(px0 + 1, py0, py0 + 2, c2)
        c.vline(px0 + 2, py0, py0 + 2, c2)

    # Front White PVC Uprights & Horizontal Retaining Rails (x=4..27)
    c.rect(4, 11, 5, 26, wh[6])
    c.vline(5, 11, 26, cw[4])
    c.rect(26, 11, 27, 26, cw[4])
    c.hline(4, 27, 13, wh[6])
    c.hline(4, 27, 18, wh[5])
    c.hline(4, 27, 25, cw[4])
    # Mesh vertical bars on lower bin
    for mx in range(8, 25, 4):
        c.vline(mx, 19, 25, cw[4])

    c.outline_silhouette(cw[0], 2, 2, 29, 29)
    c.shadow_under(5, 28, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 5. mc-w02-pol-clk (2x2 = 32x32, Class B, hang=True)
# Large square wall-mounted swimming pace clock with four colored sweep hands.
# ---------------------------------------------------------------------------
def make_pol_clk() -> Canvas:
    c = Canvas(2, 2)  # 32x32, wall-hung (NO floor shadow)
    nv = R["navy"]
    st = R["steel"]
    wh = R["white"]
    cw = R["coolwhite"]
    rd = R["red"]
    yl = R["yellow"]
    gr = R["green"]
    bl = R["blue"]
    ku = R["kuro"]

    # Square Waterproof Aluminum & Navy Pace-Clock Casing (x=4..27, y=3..27)
    # 2px 3/4 top casing bevel (y=3..4)
    c.rect(4, 3, 27, 4, st[5])
    c.hline(4, 27, 3, wh[5])
    # Front square bezel (y=5..27)
    c.rect(4, 5, 27, 27, nv[2])
    c.frame(4, 5, 27, 27, nv[3])

    # Crisp Bright White Square Clock Face (x=6..25, y=7..25)
    c.rect(6, 7, 25, 25, wh[6])
    c.hline(6, 25, 7, cw[3])  # inner recessed top bezel shadow
    c.vline(6, 7, 25, cw[4])

    # Outer 60-second swim interval tick ring (12/15/30/45 cardinal ticks bold navy, 5s ticks coolwhite)
    cx_c, cy_c = 15, 16
    # Cardinal bold marks: 60 (top), 15 (right), 30 (bottom), 45 (left)
    c.vline(15, 8, 9, ku[2])
    c.vline(16, 8, 9, ku[2])
    c.hline(23, 24, 16, ku[2])
    c.vline(15, 23, 24, ku[2])
    c.hline(7, 8, 16, ku[2])
    # Diagonal 5-second interval dots
    for tx, ty in ((11, 9), (20, 9), (23, 12), (23, 20), (20, 23), (11, 23), (8, 20), (8, 12)):
        c.px(tx, ty, cw[2])

    # Iconic Four Colored Orthogonal Sweep Hands radiating from center hub (15.5, 16)
    c.line(15, 15, 18, 10, rd[4])  # Red hand (NE)
    c.line(16, 16, 22, 19, yl[4])  # Yellow hand (SE)
    c.line(15, 17, 12, 22, gr[4])  # Green hand (SW)
    c.line(14, 16, 9, 13, bl[4])   # Blue hand (NW)
    # Center black/chrome spindle cap
    c.rect(15, 15, 16, 16, ku[2])
    c.px(15, 15, st[6])

    c.outline_silhouette(nv[0], 2, 2, 29, 28)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w02-pol-lkr (3x3 = 48x48, Class B)
# Locker-room bank of ventilated navy steel lockers fronted by a varnished oak changing bench.
# ---------------------------------------------------------------------------
def make_pol_lkr() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    nv = R["navy"]
    bl = R["blue"]
    st = R["steel"]
    wh = R["white"]
    tl = R["teal"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Bank of 4 Two-Tier Navy Powder-Coated Steel Lockers in Back (x=4..43, y=3..38)
    # 5px 3/4 Top Plane of Locker Bank (y=3..7)
    c.rect(4, 3, 43, 7, nv[3])
    c.hline(4, 43, 3, bl[4])
    c.vline(4, 3, 7, bl[3])
    # Rolled white towel & teal swim goggles resting atop locker #2 (x=14..21, y=2..5)
    c.rect(14, 3, 20, 5, wh[5])
    c.hline(14, 20, 3, wh[6])
    c.hline(22, 24, 4, tl[4])

    # Main Locker Bank Front Elevation (x=4..43, y=8..38)
    c.rect(4, 8, 43, 38, nv[1])
    c.hline(4, 43, 8, nv[4])

    cols_x = [(5, 13), (15, 23), (24, 32), (34, 42)]
    tiers_y = [(9, 22), (24, 36)]
    for cx0, cx1 in cols_x:
        for ty0, ty1 in tiers_y:
            c.rect(cx0, ty0, cx1, ty1, nv[2])
            c.hline(cx0, cx1, ty0, nv[3])
            c.vline(cx0, ty0, ty1, nv[3])
            # Silver number tag plate
            c.hline(cx0 + 3, cx0 + 5, ty0 + 2, wh[5])
            # Triple horizontal louver vents at top & bottom of each door
            for vy in (ty0 + 4, ty0 + 6, ty1 - 2):
                c.hline(cx0 + 2, cx1 - 2, vy, nv[0])
            # Recessed chrome handle & padlock hasp on right edge
            c.vline(cx1 - 1, ty0 + 6, ty0 + 8, st[5])

    # Varnished Golden-Oak Changing Bench standing in front in 3/4 (x=7..40, y=32..44)
    # Black steel pedestal legs bolted to floor
    for lx in (11, 23, 35):
        c.rect(lx, 37, lx + 2, 44, ku[2])
        c.vline(lx, 37, 43, st[3])
        c.hline(lx - 1, lx + 3, 44, ku[3])

    # 5px 3/4 Slatted Oak Seat Top Plane (x=7..40, y=32..36) + front edge (y=37)
    c.rect(7, 32, 40, 36, cd[5])
    c.hline(7, 40, 32, cd[6])
    c.hline(7, 40, 34, fw[3])  # center slat seam
    c.hline(7, 40, 37, wd[3])
    # Folded sky-blue swim towel left on right end of bench (x=31..37, y=31..35)
    c.rect(31, 31, 37, 35, bl[4])
    c.hline(31, 37, 31, bl[5])

    c.outline_silhouette(nv[0], 2, 1, 45, 46)
    c.shadow_under(5, 44, 38, 39, sh)
    c.shadow_under(9, 41, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w02-pol-shw (2x3 = 32x48, Class B)
# Tiled locker-room shower stall divider with chrome rainfall showerhead and mixing valve.
# ---------------------------------------------------------------------------
def make_pol_shw() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    cw = R["coolwhite"]
    wh = R["white"]
    tl = R["tile"]
    gl = R["glass"]
    st = R["steel"]
    rd = R["red"]
    bl = R["blue"]
    tl_g = R["teal"]
    sh = R["asphalt"][0]

    # Ceramic-Tiled Plumbing Back Wall (x=6..26, y=3..41)
    c.rect(6, 3, 26, 5, cw[5])     # 3/4 wall top coping thickness
    c.hline(6, 26, 3, wh[6])
    c.rect(6, 6, 26, 41, cw[4])
    # Crisp subtle ceramic tile grout lines + seafoam mosaic accent band at y=16..17
    for gy in range(10, 40, 4):
        c.hline(9, 26, gy, cw[3])
    for gx in range(11, 26, 5):
        c.vline(gx, 6, 40, cw[3])
    c.rect(9, 16, 26, 17, gl[5])
    for mx in range(10, 26, 2):
        c.px(mx, 16, tl_g[4])

    # Raised White Ceramic Shower Threshold Curb & Stainless Drain Grate Base (x=5..27, y=39..44)
    c.rect(8, 39, 26, 42, cw[3])   # wet shower pan floor
    c.rect(15, 40, 19, 41, st[3])  # square stainless floor drain
    c.rect(5, 42, 27, 44, wh[5])   # front waterproof tile curb
    c.hline(5, 27, 42, wh[6])
    c.hline(5, 27, 44, cw[3])

    # 3/4 Jutting Frosted-Glass & Aluminum Privacy Divider Wing on Left (x=4..9, y=4..43)
    c.poly([(6, 4), (9, 7), (9, 42), (4, 43), (4, 6)], gl[5])
    c.line(4, 6, 6, 4, st[6])      # 3/4 top aluminum channel
    c.line(6, 4, 9, 7, st[5])
    c.vline(4, 6, 43, st[5])       # front vertical brushed-aluminum stile
    c.vline(9, 7, 42, st[4])
    # Frosted glass diagonal specular shimmer
    c.line(5, 16, 8, 13, wh[6])
    c.line(5, 28, 8, 25, gl[6])

    # Overhead Chrome Gooseneck Arm & Wide Flat Rainfall Showerhead (x=14..21, y=7..13)
    c.vline(17, 7, 10, st[5])
    c.hline(15, 19, 7, st[6])
    c.ellipse(17.5, 11.0, 3.8, 1.5, st[5])
    c.hline(15, 20, 10, wh[6])
    # Tiny sparkling water droplets under nozzles
    for wx in (15, 17, 19):
        c.px(wx, 13, gl[6])

    # Chrome Vertical Slide Bar, Handheld Wand, Soap Caddy & Thermostatic Mixing Valve (y=19..31)
    c.vline(17, 19, 30, st[5])
    # Thermostatic mixing valve bar + hot/cold dots at y=27..28
    c.hline(15, 19, 28, st[6])
    c.px(15, 28, rd[4])
    c.px(19, 28, bl[4])
    # Wire soap shelf with teal shampoo bottle on right (x=21..24, y=22..25)
    c.hline(20, 24, 25, st[5])
    c.rect(21, 22, 23, 24, tl_g[4])
    c.px(22, 21, wh[6])

    c.outline_silhouette(tl[1], 2, 1, 29, 46)
    c.shadow_under(5, 28, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 8. mc-w02-pol-dry (2x2 = 32x32, Class B)
# Compact stainless swimsuit spin-dryer drum next to a small wall mirror vanity shelf.
# ---------------------------------------------------------------------------
def make_pol_dry() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["steel"]
    cw = R["coolwhite"]
    wh = R["white"]
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    ku = R["kuro"]
    sh = R["asphalt"][0]

    # Left Half (x=4..14, y=8..28): Cylindrical Brushed-Stainless Swimsuit Spin-Dryer
    # Drip catch tray on floor
    c.rect(5, 26, 13, 28, ku[2])
    c.rect(6, 26, 12, 27, gl[4])
    # Stainless steel cylindrical drum mounted slightly above tray (x=4..14, y=10..24)
    c.rect(4, 10, 14, 24, st[4])
    c.rect(5, 10, 8, 24, st[5])
    c.vline(6, 11, 23, wh[5])      # bright cylinder reflection
    c.vline(13, 11, 23, st[2])
    c.vline(14, 11, 23, st[1])
    c.hline(4, 14, 15, st[2])      # upper collar seam
    c.rect(8, 17, 11, 19, bl[4])   # blue instruction sticker
    c.vline(9, 24, 26, st[5])      # bottom water drain spout

    # 3/4 Domed Blue Push-Down Spin Lid on top (cx=9.0, cy=10.0, rx=5.0, ry=2.0)
    c.ellipse(9.0, 10.0, 5.0, 2.0, st[5])
    c.ellipse(9.0, 9.6, 3.8, 1.5, bl[3])
    c.hline(7, 10, 9, bl[5])

    # Right Half (x=17..28, y=4..28): Vanity Mirror, Shelf & Wall-Holstered Hairdryer
    # Vanity wall mirror (x=18..27, y=4..15)
    c.rect(18, 4, 27, 15, st[4])
    c.rect(19, 5, 26, 14, gl[4])
    c.line(20, 12, 25, 7, gl[6])
    c.line(20, 11, 24, 7, wh[6])

    # 3/4 White Laminate Vanity Shelf & Steel Pedestal Legs (x=17..28, y=17..28)
    c.rect(17, 17, 28, 20, wh[5])
    c.hline(17, 28, 17, wh[6])
    c.hline(17, 28, 20, cw[3])
    c.vline(18, 21, 28, st[4])
    c.vline(27, 21, 28, st[3])
    # Tissue box on vanity shelf
    c.rect(18, 15, 21, 17, tl[4])
    c.px(19, 14, wh[6])

    # White & Teal Hairdryer in holster with coiled black spiral cord (x=24..27, y=14..25)
    c.rect(24, 15, 27, 17, wh[6])
    c.px(24, 16, tl[4])            # concentrator nozzle
    c.vline(26, 17, 19, wh[5])     # pistol grip
    for cy_cord in (20, 22, 24):
        c.px(25, cy_cord, ku[2])
        c.px(26, cy_cord + 1, ku[1])

    c.outline_silhouette(st[0], 2, 2, 29, 29)
    c.shadow_under(5, 28, 28, 29, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w02-pol-rng (1x2 = 16x32, Class A, hang=True)
# Bright orange-and-white foam life-preserver ring buoy coiled with rescue rope on wall hook.
# ---------------------------------------------------------------------------
def make_pol_rng() -> Canvas:
    c = Canvas(1, 2)  # 16x32, wall-hung (NO floor shadow)
    og = R["orange"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]
    yl = R["yellow"]
    cr = R["cream"]
    st = R["steel"]

    # Stainless Wall J-Hook Bracket at top center (x=7..8, y=2..6)
    c.rect(7, 2, 8, 6, st[4])
    c.vline(7, 2, 5, wh[5])

    # Coiled Yellow Floating Rescue Throw-Rope hanging below ring (x=5..10, y=20..28)
    c.ellipse_ring(7.5, 24.5, 2.8, 3.8, yl[3], steps=24)
    c.ellipse_ring(7.5, 24.5, 2.0, 3.0, yl[4], steps=20)
    c.vline(5, 23, 26, yl[5])

    # Plump Foam Torus Life-Preserver Ring Buoy (cx=7.5, cy=13.5, r_out=6.0, r_in=2.7)
    cx_r, cy_r = 7.5, 13.5
    for y in range(7, 21):
        for x in range(1, 15):
            dx = x - cx_r
            dy = y - cy_r
            dist = math.hypot(dx, dy)
            if 2.7 <= dist <= 6.0:
                # Four cardinal white reflective bands vs safety-orange quadrants
                is_white_band = (abs(dx) <= 1.2) or (abs(dy) <= 1.2)
                is_lit = (dx + dy) < 0.5
                if is_white_band:
                    col = wh[6] if is_lit else cw[4]
                else:
                    col = og[4] if is_lit else (og[3] if dy < 2 else rd[3])
                    if dx < -2 and dy < -2:
                        col = og[5]
                c.px(x, y, col)

    # Outer white grab-line loops at 4 diagonal corners
    for gx, gy in ((2, 8), (13, 8), (2, 19), (13, 19)):
        c.px(gx, gy, cr[5])

    c.outline_silhouette(rd[0], 0, 1, 15, 30)
    return c


# ---------------------------------------------------------------------------
# 10. mc-w02-pol-mat (3x2 = 48x32, Class B, decal=True)
# Flat perforated sky-blue non-slip drainage mat strip for wet pool deck.
# ---------------------------------------------------------------------------
def make_pol_mat() -> Canvas:
    c = Canvas(3, 2)  # 48x32, flat walkable floor decal (NO cast shadow, low-contrast interior)
    bl = R["blue"]
    tl = R["tile"]
    gl = R["glass"]

    # Beveled non-trip PVC perimeter border (x=2..45, y=4..27)
    c.rect(2, 4, 45, 27, tl[2])
    c.rect(3, 5, 44, 26, bl[3])
    c.hline(3, 44, 5, bl[5])
    c.vline(3, 5, 26, bl[4])

    # Three modular interlocking sky-blue drainage mat panels (x=4..16, 18..29, 31..43)
    panels = [(4, 16), (18, 29), (31, 43)]
    for px0, px1 in panels:
        c.rect(px0, 6, px1, 25, bl[4])
        # Low-contrast perforated drainage slots & subtle ribbed anti-slip bars
        for y in range(7, 25):
            for x in range(px0 + 1, px1):
                if y % 3 == 1 and x % 3 != 0:
                    c.px(x, y, tl[3])  # drainage perforation slot
                elif y % 3 == 0:
                    c.px(x, y, gl[5] if (x + y) % 4 == 0 else bl[4])

    # Interlocking module seam lines at x=17 and x=30
    for sx in (17, 30):
        c.vline(sx, 5, 26, tl[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w02-pol-blk", 2, 2, "Class B", make_pol_blk),
    ("mc-w02-pol-chr", 2, 3, "Class B", make_pol_chr),
    ("mc-w02-pol-rel", 3, 2, "Class B", make_pol_rel),
    ("mc-w02-pol-kck", 2, 2, "Class B", make_pol_kck),
    ("mc-w02-pol-clk", 2, 2, "Class B (hang)", make_pol_clk),
    ("mc-w02-pol-lkr", 3, 3, "Class B", make_pol_lkr),
    ("mc-w02-pol-shw", 2, 3, "Class B", make_pol_shw),
    ("mc-w02-pol-dry", 2, 2, "Class B", make_pol_dry),
    ("mc-w02-pol-rng", 1, 2, "Class A (hang)", make_pol_rng),
    ("mc-w02-pol-mat", 3, 2, "Class B (decal)", make_pol_mat),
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
    cell_w, cell_h = 360, 390
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC02 Modern Campus - Batch mc02_b10 Pool & Locker Room (4x QA | fable-city.json)",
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

        stage_top = y0 + 12
        stage_zone_h = 272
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

    verify_against_catalog("mc02_b10", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
