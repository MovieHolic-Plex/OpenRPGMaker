#!/usr/bin/env python3
"""1-Pass pixel-art generator for SF04 batch sf04_b02.

Slug: sf04_cryo_reactor_xenolab_fleet / Batch: sf04_b02
Title: 반물질 원자로·플라즈마 코어·배전반·냉각탑 (10)
Palette: harness/object-gen-v2/palettes/hunter-gate.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left daylight)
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
if str(HARNESS_ROOT) not in sys.path:
    sys.path.insert(0, str(HARNESS_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = HARNESS_ROOT / "palettes" / "hunter-gate.json"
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

    def line(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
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

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA | None) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA | None) -> None:
        for y in range(y0, y1 + 1):
            dy_top = y - y0
            dy_bot = y1 - y
            inset = max(0, cut - min(dy_top, dy_bot))
            self.hline(x0 + inset, x1 - inset, y, col)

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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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
# 1. sf-w04-rct-cor (3x5 = 48x80, formClass C)
# Towering dark-steel sci-fi fusion reactor column housing a radiant glowing cyan plasma energy core.
# ---------------------------------------------------------------------------
def make_rct_cor() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # Heavy octagonal reactor containment deck base (x=4..43, y=61..75)
    c.chamfer_rect(4, 61, 43, 75, 4, kur[2])
    c.chamfer_rect(5, 61, 42, 66, 3, stl[3])   # 3/4 beveled base deck ring
    c.hline(9, 38, 61, stl[5])
    c.hline(7, 40, 67, ibu[6])                 # crisp front base bevel
    # Front base exhaust grilles & yellow-amber hazard corner bumpers
    for gx in range(14, 34, 4):
        c.rect(gx, 69, gx + 2, 73, kur[1])
    for hx in (6, 10, 36, 40):
        c.rect(hx, 69, hx + 1, 73, org[4])
    c.hline(7, 40, 75, kur[1])

    # Outer armored containment ribs flanking plasma vessel (x=6..12 & x=35..41, y=16..63)
    c.rect(6, 16, 12, 63, stl[3])
    c.vline(6, 16, 63, stl[5])
    c.vline(7, 16, 63, stl[4])
    c.rect(35, 16, 41, 63, kur[3])
    c.vline(41, 16, 63, kur[1])
    # Ribbed heat-sink notches on outer struts
    for ry in range(22, 58, 6):
        c.hline(7, 10, ry, kur[1])
        c.hline(37, 40, ry, kur[1])

    # Central containment cylinder backing (x=13..34, y=17..61)
    c.rect(13, 17, 34, 61, gls[2])

    # Twin heavy magnetic pinch torus rings around column (y=29..32 & y=46..49)
    for ty in (29, 46):
        c.chamfer_rect(9, ty, 38, ty + 3, 1, kur[2])
        c.hline(10, 37, ty, ibu[5])
        c.hline(10, 37, ty + 3, kur[1])

    # Towering 3/4 Reactor Crown Dome & Upper Injector Cap (x=5..42, y=3..18)
    c.chamfer_rect(5, 6, 42, 18, 4, kur[3])
    c.ellipse(23.5, 9.0, 15.5, 4.5, stl[4])
    c.ellipse(23.0, 8.5, 10.5, 3.0, ibu[6])
    c.ellipse(23.5, 8.5, 5.5, 1.8, kur[2])
    c.rect(20, 3, 27, 8, stl[4])               # top antimatter injector cap
    c.hline(21, 26, 3, cwh[5])
    c.hline(8, 39, 16, ibu[6])                 # front crown lip
    c.hline(8, 39, 17, kur[1])

    c.outline_silhouette(ink)
    c.shadow_under(5, 44, 76, 78, asp[0])

    # Post-outline radiant pulsing cyan plasma core, magnetic pinch nodes & warning LEDs!
    for seg_y0, seg_y1 in ((18, 28), (33, 45), (50, 60)):
        c.rect(13, seg_y0, 34, seg_y1, gls[2])
        c.rect(15, seg_y0, 32, seg_y1, gls[4])
        c.rect(18, seg_y0, 29, seg_y1, gls[5])
        c.rect(20, seg_y0, 27, seg_y1, gls[6])
        c.rect(22, seg_y0, 25, seg_y1, whi[6])
        # Vertical glass mullion bars & plasma lightning arcs
        c.vline(14, seg_y0, seg_y1, gls[6])
        c.px(19, (seg_y0 + seg_y1) // 2, whi[6])
        c.px(28, (seg_y0 + seg_y1) // 2 + 1, whi[6])
        c.px(17, seg_y0 + 2, tel[5])
        c.px(30, seg_y1 - 2, tel[5])

    # Glowing cyan magnetic torus slit lights & amber crown beacons
    for ty in (30, 47):
        c.hline(14, 33, ty, gls[6])
        c.px(11, ty, org[5])
        c.px(36, ty, org[5])
    c.hline(22, 25, 8, gls[6])
    c.px(10, 14, org[5])
    c.px(37, 14, org[5])
    c.hline(18, 29, 65, gls[6])
    return c


# ---------------------------------------------------------------------------
# 2. sf-w04-rct-cll (3x2 = 48x32, formClass B)
# Heavy armored sci-fi fuel-rod rack cradling four glowing cyan-and-gold energy containment cylinders.
# ---------------------------------------------------------------------------
def make_rct_cll() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Heavy 3/4 steel rack base & A-frame side stanchions (x=3..44, y=4..28)
    c.chamfer_rect(3, 21, 44, 28, 2, kur[2])
    c.hline(5, 42, 21, stl[5])
    c.hline(4, 43, 24, ibu[5])
    # Amber caution ticks on lower rack rail
    for hx in (7, 13, 33, 39):
        c.rect(hx, 25, hx + 2, 27, org[4])

    # Left & Right armored vertical rack uprights (x=4..8 & x=39..43, y=5..24)
    c.rect(4, 5, 8, 24, stl[3])
    c.vline(4, 5, 24, stl[5])
    c.rect(39, 5, 43, 24, kur[3])
    # Upper 3/4 locking retaining bar (x=4..43, y=4..8)
    c.chamfer_rect(4, 4, 43, 8, 1, stl[4])
    c.hline(5, 42, 4, ibu[6])
    c.hline(5, 42, 8, kur[2])

    # Four fuel-rod containment cylinder shells (x=10..15, 17..22, 25..30, 32..37)
    rod_xs = [10, 17, 25, 32]
    for rx in rod_xs:
        c.rect(rx, 6, rx + 5, 23, gls[2])
        # Gold/brass top & bottom containment end-caps
        c.rect(rx, 6, rx + 5, 9, org[3])
        c.hline(rx + 1, rx + 4, 6, org[5])
        c.hline(rx, rx + 5, 8, cha[6])
        c.rect(rx, 20, rx + 5, 23, org[3])
        c.hline(rx, rx + 5, 20, org[5])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 29, 30, asp[0])

    # Post-outline blazing cyan-white plasma fuel cores inside the 4 cylinders!
    for rx in rod_xs:
        c.rect(rx + 1, 10, rx + 4, 19, gls[5])
        c.vline(rx + 2, 10, 19, gls[6])
        c.vline(rx + 3, 11, 18, whi[6])
        c.px(rx + 1, 14, tel[5])
        # Gold cap specular dot
        c.px(rx + 1, 7, whi[6])
    c.px(6, 7, org[5])
    c.px(41, 7, tel[5])
    return c


# ---------------------------------------------------------------------------
# 3. sf-w04-rct-con (4x2 = 64x32, formClass B)
# Wide reinforced engineering control console packed with warning amber indicators and reactor schematics.
# ---------------------------------------------------------------------------
def make_rct_con() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    red = R["red"]
    grn = R["green"]
    asp = R["asphalt"]

    # Main 3/4 Wide Reinforced Engineering Desk Chassis (x=2..61, y=12..28)
    c.chamfer_rect(2, 12, 61, 28, 2, kur[2])
    # 7px deep 3/4 Top Control Surface (y=12..18)
    c.chamfer_rect(3, 12, 60, 18, 1, stl[4])
    c.rect(3, 13, 12, 17, ibu[5])
    c.rect(51, 13, 60, 17, ibu[4])
    c.hline(3, 60, 18, ibu[7])   # crisp front lip
    c.hline(3, 60, 19, kur[1])

    # Front vertical armored apron (y=20..28) with yellow-amber side hazard cheeks
    c.rect(3, 20, 14, 27, stl[3])
    c.rect(49, 20, 60, 27, stl[2])
    for hx in range(5, 13, 3):
        c.vline(hx, 22, 25, org[4])
    for hx in range(51, 59, 3):
        c.vline(hx, 22, 25, org[4])
    # Recessed center knee-well & auxiliary breaker bay (x=15..48, y=20..27)
    c.rect(15, 20, 48, 27, kur[1])
    c.hline(3, 60, 27, stl[3])
    c.hline(4, 59, 28, kur[1])

    # Dual Raised Holographic Projector Mounts + Center Warning Turret (y=2..13)
    c.rect(8, 2, 27, 12, gls[2])
    c.rect(36, 2, 55, 12, gls[2])
    c.rect(29, 5, 34, 13, kur[3])
    c.hline(30, 33, 5, ibu[6])

    c.outline_silhouette(ink)
    c.shadow_under(4, 60, 29, 30, asp[0])

    # Post-outline Dual Holographic Engineering Screens!
    # Left Holo Screen (x=8..27, y=2..11): Glowing Cyan Reactor Core Schematic
    c.rect(8, 2, 27, 11, gls[1])
    c.frame(8, 2, 27, 11, gls[5])
    c.hline(9, 26, 2, whi[6])
    c.rect(16, 4, 19, 9, gls[6])
    c.vline(17, 4, 9, whi[6])
    c.ellipse_ring(17.5, 6.5, 6.0, 2.5, tel[5], 36)
    c.px(11, 4, org[5])

    # Right Holo Screen (x=36..55, y=2..11): Amber & Cyan Output Bar Graphs + Thermal Alert
    c.rect(36, 2, 55, 11, gls[1])
    c.frame(36, 2, 55, 11, org[4])
    c.hline(37, 54, 2, org[5])
    for bx, bh, bcol in ((39, 5, gls[5]), (42, 6, tel[5]), (45, 7, org[4]), (48, 7, org[5]), (51, 5, red[4])):
        c.vline(bx, 10 - bh, 9, bcol)
        c.px(bx, 10 - bh, whi[6])

    # Center warning beacon turret & desk control clusters (y=7..17)
    c.rect(30, 7, 33, 9, org[5])
    c.px(31, 7, whi[6])
    # Desk controls: Left throttle sliders, Center amber annunciator grid, Right red SCRAM switch
    c.rect(5, 14, 11, 16, kur[1])
    c.px(6, 15, gls[6])
    c.px(9, 14, whi[6])
    c.rect(15, 14, 47, 16, kur[1])
    for ax in range(17, 35, 3):
        c.px(ax, 15, org[5] if ax % 2 == 1 else grn[5])
    for ax in range(36, 46, 3):
        c.px(ax, 15, gls[6])
    # Red emergency SCRAM button on right deck
    c.rect(52, 14, 56, 16, red[4])
    c.px(54, 15, whi[6])
    # Under-desk amber/cyan indicator bar
    c.hline(17, 30, 21, gls[5])
    c.hline(33, 46, 21, org[4])
    return c


# ---------------------------------------------------------------------------
# 4. sf-w04-rct-gen (3x3 = 48x48, formClass B)
# Heavy slate-gray quantum auxiliary power generator topped with glowing copper-and-cyan induction coils.
# ---------------------------------------------------------------------------
def make_rct_gen() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    cha = R["cha"]
    red = R["red"]
    asp = R["asphalt"]

    # Heavy 3/4 Slate-Steel Generator Housing Block (x=3..44, y=18..44)
    # 7px deep 3/4 Top Deck Plane (y=18..24)
    c.poly([(6, 18), (41, 18), (44, 24), (3, 24)], stl[4])
    c.hline(6, 41, 18, ibu[6])
    c.hline(3, 44, 24, ibu[7])

    # Front vertical armored generator body (y=25..44)
    c.rect(3, 25, 44, 42, kur[3])
    c.vline(3, 25, 42, stl[5])
    c.vline(4, 25, 42, stl[4])
    c.vline(44, 25, 42, kur[1])
    # Heavy bolted vibration-damping skid feet (y=42..44)
    c.rect(5, 42, 13, 44, kur[1])
    c.rect(34, 42, 42, 44, kur[1])
    c.hline(3, 44, 41, org[4])  # amber safety stripe skirt

    # Left front louver cooling grille & right analog kW gauge bay
    c.rect(7, 27, 22, 38, kur[1])
    for ly in range(29, 38, 2):
        c.hline(8, 21, ly, stl[3])
    c.rect(26, 27, 40, 38, kur[2])
    c.rect(28, 29, 33, 33, whi[5])  # kW meter face

    # Twin Copper-Wound Quantum Induction Coils rising from top deck (x=8..20 & x=27..39, y=4..21)
    for cx0, cx1 in ((8, 20), (27, 39)):
        # Central dark dielectric core
        c.rect(cx0 + 2, 5, cx1 - 2, 21, kur[2])
        # Domed steel top electrode cap
        c.ellipse((cx0 + cx1) / 2.0, 5.5, 4.5, 2.0, ibu[6])
        # Thick wound copper-bronze induction windings
        for wy in range(8, 21, 3):
            c.rect(cx0, wy, cx1, wy + 1, org[3])
            c.hline(cx0 + 1, cx1 - 1, wy, org[5])
            c.hline(cx0 + 2, cx0 + 6, wy, cha[7])

    # High-voltage busbar bridging the two coil crowns (x=18..29, y=5..7)
    c.rect(18, 5, 29, 7, stl[5])
    c.hline(18, 29, 5, whi[6])

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 45, 46, asp[0])

    # Post-outline glowing cyan quantum plasma arcs between & inside copper coils!
    for cx0, cx1 in ((8, 20), (27, 39)):
        for ay in (10, 13, 16, 19):
            c.hline(cx0 + 3, cx1 - 3, ay, gls[6])
            c.px((cx0 + cx1) // 2, ay, whi[6])
    # Arcing cyan plasma bolt across center gap (x=20..27, y=11..14)
    c.line(20, 12, 23, 10, gls[6])
    c.line(23, 10, 27, 13, whi[6])
    c.px(23, 11, tel[5])
    # Meter needle & indicator LEDs on generator front
    c.px(30, 31, red[4])
    c.px(36, 30, tel[5])
    c.px(36, 33, org[5])
    c.hline(28, 38, 36, gls[6])
    return c


# ---------------------------------------------------------------------------
# 5. sf-w04-rct-cnd (4x2 = 64x32, formClass B)
# Armored twin-tube sci-fi plasma conduit manifold with glowing cyan sight-glasses and flange bolts.
# ---------------------------------------------------------------------------
def make_rct_cnd() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    cwh = R["coolwhite"]
    whi = R["white"]
    gls = R["glass"]
    tel = R["teal"]
    org = R["orange"]
    asp = R["asphalt"]

    # Left & Right Armored End-Manifold Pedestals (x=3..13 & x=50..60, y=5..28)
    for px0, px1 in ((3, 13), (50, 60)):
        c.chamfer_rect(px0, 5, px1, 28, 1, kur[3])
        c.rect(px0 + 1, 5, px1 - 1, 9, stl[4])
        c.hline(px0 + 1, px1 - 1, 5, ibu[6])
        c.hline(px0 + 1, px1 - 1, 9, ibu[7])
        c.rect(px0, 25, px1, 28, kur[2])
        c.hline(px0 + 1, px1 - 1, 25, org[4])

    # Twin horizontal armored plasma tubes spanning between pedestals (x=13..50)
    for ty in (7, 17):
        c.rect(13, ty, 50, ty + 6, stl[3])
        c.hline(13, 50, ty, ibu[6])
        c.hline(13, 50, ty + 1, stl[4])
        c.hline(13, 50, ty + 5, kur[2])
        c.hline(13, 50, ty + 6, kur[1])

    # Three heavy bolted vertical clamp flanges bridging both tubes (x=20..22, 30..33, 41..43)
    for fx0, fx1 in ((20, 22), (30, 33), (41, 43)):
        c.rect(fx0, 6, fx1, 25, stl[4])
        c.vline(fx0, 6, 25, cwh[5])
        c.px(fx0 + 1, 7, kur[1])
        c.px(fx0 + 1, 23, kur[1])

    c.outline_silhouette(ink)
    c.shadow_under(3, 60, 29, 30, asp[0])

    # Post-outline blazing cyan plasma sight-glasses in both upper & lower conduit tubes!
    for ty in (9, 19):
        for sx0, sx1 in ((15, 18), (24, 28), (35, 39), (45, 48)):
            c.rect(sx0, ty, sx1, ty + 2, gls[5])
            c.hline(sx0, sx1, ty + 1, whi[6])
            c.px(sx0, ty, tel[5])

    # Pedestal pressure gauges & status LEDs
    c.rect(7, 13, 9, 15, whi[6])
    c.px(8, 14, org[5])
    c.px(55, 14, gls[6])
    c.px(55, 17, tel[5])
    return c


# ---------------------------------------------------------------------------
# 6. sf-w04-rct-bat (3x2 = 48x32, formClass B)
# Modular rack of four heavy sci-fi station power capacitor cells with bright green charge LEDs.
# ---------------------------------------------------------------------------
def make_rct_bat() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    org = R["orange"]
    asp = R["asphalt"]

    # Modular 3/4 Heavy Steel Capacitor Bank Cabinet (x=3..44, y=4..28)
    # 6px deep 3/4 Top Busbar Roof Plane (y=4..9)
    c.poly([(5, 4), (42, 4), (44, 9), (3, 9)], stl[4])
    c.hline(5, 42, 4, ibu[6])
    c.hline(3, 44, 9, whi[5])
    # Copper busbar rail across top deck (y=6..7)
    c.hline(8, 39, 6, org[5])
    c.hline(8, 39, 7, org[3])

    # Front rack frame & plinth (y=10..28)
    c.rect(3, 10, 44, 28, kur[2])
    c.vline(3, 10, 28, stl[4])
    c.hline(3, 44, 26, stl[4])
    c.hline(4, 43, 28, kur[1])

    # Four removable vertical quantum capacitor cells (x=6..13, 15..22, 25..32, 34..41)
    cell_xs = [6, 15, 25, 34]
    for cx in cell_xs:
        c.rect(cx, 11, cx + 7, 25, stl[3])
        c.hline(cx, cx + 7, 11, ibu[6])
        c.vline(cx, 11, 25, stl[4])
        c.rect(cx + 2, 22, cx + 5, 24, kur[1])  # lower pull-handle recess

    c.outline_silhouette(ink)
    c.shadow_under(4, 44, 29, 30, asp[0])

    # Post-outline segmented bright green & amber LED charge gauges on all 4 cells!
    for idx, cx in enumerate(cell_xs):
        c.rect(cx + 2, 13, cx + 5, 20, ink)
        if idx < 3:
            # 100% full emerald-green charge bars
            for ly in (14, 16, 18, 19):
                c.hline(cx + 3, cx + 4, ly, grn[5])
            c.px(cx + 3, 14, whi[6])
        else:
            # Cell 4 actively fast-charging (amber top pip + green lower bars)
            c.hline(cx + 3, cx + 4, 15, org[5])
            c.hline(cx + 3, cx + 4, 17, grn[5])
            c.hline(cx + 3, cx + 4, 19, grn[4])
        # Top terminal polarity stud
        c.px(cx + 2, 6, org[5])
        c.px(cx + 5, 6, gls[6])
    return c


# ---------------------------------------------------------------------------
# 7. sf-w04-rct-arm (2x3 = 32x48, formClass B)
# Heavy yellow-and-slate robotic maintenance manipulator arm anchored to an armored deck mount.
# ---------------------------------------------------------------------------
def make_rct_arm() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Heavy 3/4 Octagonal Armored Deck Turret Mount (x=4..26, y=35..44)
    c.chamfer_rect(4, 38, 26, 44, 2, kur[2])
    c.chamfer_rect(5, 38, 25, 40, 2, stl[4])
    # Yellow-and-charcoal hazard stripes along turret skirt (y=41..43)
    for hx in range(6, 24, 4):
        c.rect(hx, 41, hx + 1, 43, org[4])
    # Rotary turret swivel drum (x=8..22, y=33..38)
    c.chamfer_rect(8, 33, 22, 38, 2, stl[3])
    c.hline(10, 20, 33, ibu[6])

    # Lower Yellow-Amber Robotic Boom rising up-left (x=8..16, y=18..33)
    c.poly([(9, 18), (14, 18), (17, 33), (11, 33)], org[4])
    c.line(9, 18, 11, 33, org[5])
    # Brushed-silver hydraulic cylinder rod alongside boom
    c.line(16, 20, 19, 32, whi[5])
    c.line(17, 20, 20, 32, stl[3])

    # Heavy Dark-Slate Elbow Servo Joint (cx=11.5, cy=16.5)
    c.ellipse(11.5, 16.5, 3.8, 3.5, kur[3])
    c.ellipse(11.5, 16.5, 2.0, 1.8, stl[5])

    # Upper Yellow-Amber Forearm Boom reaching up-right (x=11..24, y=6..16)
    c.poly([(10, 14), (21, 6), (24, 10), (13, 17)], org[4])
    c.line(10, 14, 21, 6, org[5])
    c.line(11, 15, 22, 7, cha[7])

    # Wrist Servo Collar & Precision Twin-Claw Fuel-Rod Gripper (x=21..28, y=7..20)
    c.rect(21, 7, 25, 12, kur[2])
    c.hline(21, 25, 7, ibu[6])
    # Left & Right articulated pincer claws pointing downward
    c.rect(20, 12, 22, 19, stl[4])
    c.vline(20, 12, 19, whi[5])
    c.px(21, 20, stl[5])
    c.rect(25, 12, 27, 19, stl[3])
    c.px(26, 20, stl[4])

    c.outline_silhouette(ink)
    c.shadow_under(5, 27, 45, 46, asp[0])

    # Post-outline glowing cyan laser alignment eye in wrist & servo status LEDs!
    c.rect(23, 11, 24, 12, gls[6])
    c.px(23, 11, whi[6])
    c.vline(23, 14, 18, gls[5])  # laser alignment beam between claws
    c.px(11, 16, org[5])
    c.px(15, 35, gls[6])
    return c


# ---------------------------------------------------------------------------
# 8. sf-w04-rct-rad (2x3 = 32x48, formClass B)
# Yellow-trimmed hazmat engineering locker storing bright radiation suit and handheld Geiger scanner.
# ---------------------------------------------------------------------------
def make_rct_rad() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    gls = R["glass"]
    grn = R["green"]
    org = R["orange"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Tall 3/4 Hazmat Safety Locker Cabinet (x=3..28, y=3..44)
    # 6px deep 3/4 Top Roof Plane (y=3..8)
    c.poly([(5, 3), (26, 3), (28, 8), (3, 8)], stl[4])
    c.hline(5, 26, 3, ibu[6])
    # Yellow-amber hazard trim brow (y=8)
    for hx in range(3, 29):
        c.px(hx, 8, org[5] if (hx // 2) % 2 == 0 else kur[1])

    # Front cabinet frame in slate steel with yellow outer trim (y=9..44)
    c.rect(3, 9, 28, 44, kur[3])
    c.vline(3, 9, 43, org[4])
    c.vline(4, 9, 43, org[5])
    c.vline(27, 9, 43, org[3])
    for hx in range(3, 29):
        c.px(hx, 42, org[4] if (hx // 2) % 2 == 1 else kur[1])
    c.hline(4, 27, 44, kur[1])

    # Reinforced Glass Inspection Window backing (x=6..25, y=11..40)
    c.rect(6, 11, 25, 40, gls[1])

    c.outline_silhouette(ink)
    c.shadow_under(4, 29, 45, 46, asp[0])

    # Post-outline illuminated interior: Bright yellow-amber Hazmat Suit + Geiger Scanner!
    c.rect(6, 11, 25, 40, kur[1])
    c.hline(6, 25, 11, whi[6])  # interior cabinet LED strip
    # Vertical partition inside locker (x=17)
    c.vline(17, 12, 40, stl[3])

    # Left compartment (x=7..16): Hanging bright amber-gold Hazmat Radiation Suit
    c.ellipse(11.5, 16.0, 3.0, 2.8, org[5])      # hazmat hood
    c.rect(10, 15, 13, 17, kur[0])               # dark lead-glass faceplate
    c.px(10, 15, gls[6])                         # visor glint
    c.rect(8, 20, 15, 32, org[4])                # hazmat torso
    c.vline(9, 20, 32, org[5])
    c.vline(10, 21, 31, cha[7])
    c.hline(8, 15, 26, kur[2])                   # utility belt
    c.vline(9, 33, 39, org[4])                   # left suit leg
    c.vline(13, 33, 39, org[3])                  # right suit leg

    # Right compartment (x=18..24): Shelves with Handheld Geiger Scanner & Dosimeters
    c.hline(18, 25, 23, stl[4])
    c.hline(18, 25, 32, stl[4])
    # Handheld Geiger counter on upper shelf (y=16..22)
    c.rect(19, 17, 23, 22, org[4])
    c.rect(20, 18, 22, 20, grn[5])               # glowing green rad-readout screen
    c.vline(23, 14, 17, whi[5])                  # sensor wand
    # Dosimeter canisters on middle shelf (y=26..31)
    c.rect(19, 27, 21, 31, gls[5])
    c.rect(23, 27, 24, 31, whi[5])
    # Glass reflection diagonal hint
    c.vline(6, 13, 38, gls[4])
    return c


# ---------------------------------------------------------------------------
# 9. sf-w04-rct-sgn (2x1 = 32x16, formClass A, hang=True)
# Wall-mounted illuminated amber-and-black high-voltage sci-fi hazard warning light panel.
# ---------------------------------------------------------------------------
def make_rct_sgn() -> Canvas:
    c = Canvas(2, 1)  # 32x16
    ink = R["ink"][0]
    kur = R["kuro"]
    stl = R["steel"]
    ibu = R["ibushi"]
    whi = R["white"]
    org = R["orange"]
    red = R["red"]

    # Wall-mounted hazard sign housing (hang=True: zero floor shadow!)
    c.chamfer_rect(2, 2, 29, 13, 1, kur[2])
    # 2px 3/4 Top Bezel Plane (y=2..3)
    c.hline(3, 28, 2, ibu[5])
    c.hline(3, 28, 3, stl[5])
    # Left & Right diagonal hazard-striped end cheeks (x=3..5 & x=26..28)
    for y in range(4, 13):
        c.px(3, y, org[4] if y % 2 == 0 else kur[1])
        c.px(4, y, org[5] if y % 2 == 1 else kur[1])
        c.px(27, y, org[4] if y % 2 == 0 else kur[1])
        c.px(28, y, org[5] if y % 2 == 1 else kur[1])

    c.outline_silhouette(ink)

    # Post-outline illuminated high-voltage amber LED panel (x=6..25, y=4..12)
    c.rect(6, 4, 25, 12, org[0])
    c.frame(6, 4, 25, 12, org[4])
    # Crisp glowing high-voltage lightning bolt triangle on left (x=8..14, y=5..11)
    c.px(11, 5, whi[6])
    c.hline(10, 12, 6, org[5])
    c.hline(9, 13, 7, org[5])
    c.hline(9, 14, 8, whi[6])
    c.hline(10, 12, 9, org[5])
    c.px(11, 10, whi[6])
    # Illuminated hazard telemetry bars & red alert strobe pips on right (x=16..23)
    c.hline(16, 23, 6, org[5])
    c.hline(16, 21, 8, whi[6])
    c.hline(16, 23, 10, org[4])
    c.px(23, 8, red[4])
    return c


# ---------------------------------------------------------------------------
# 10. sf-w04-rct-hz (3x2 = 48x32, formClass B, decal=True)
# Flat painted yellow-and-charcoal diagonal hazard floor striping around reactor deck.
# ---------------------------------------------------------------------------
def make_rct_hz() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tar = R["tarmac"]
    lan = R["lane"]
    pav = R["pavement"]
    org = R["orange"]

    # Flat flush floor decal (zero vertical wall, zero cast shadow, zero dark silhouette outline)
    c.chamfer_rect(2, 3, 45, 28, 3, tar[1])

    # Bold painted yellow-amber & charcoal diagonal hazard border band (4px wide)
    for y in range(4, 28):
        dy_t, dy_b = y - 4, 27 - y
        ins = max(0, 2 - min(dy_t, dy_b))
        for x in range(3 + ins, 45 - ins):
            if 8 <= x <= 39 and 8 <= y <= 23:
                continue
            stripe = ((x + y) // 4) % 2 == 0
            c.px(x, y, org[4] if stripe else tar[0])
            if stripe and ((x + y) % 4 == 1):
                c.px(x, y, org[5])

    # Inner recessed dark metallic reactor deck plate (x=8..39, y=8..23)
    c.rect(8, 8, 39, 23, tar[2])
    c.frame(8, 8, 39, 23, pav[2])
    c.hline(9, 38, 15, tar[1])
    c.vline(15, 9, 22, tar[1])
    c.vline(32, 9, 22, tar[1])

    # Painted amber radiation trefoil stencil emblem centered at (23.5, 15.5)
    c.ellipse_ring(23.5, 15.5, 5.5, 4.5, org[3], 48)
    # Three radiation blades (top-left, top-right, bottom) + center dot
    c.rect(20, 12, 22, 14, org[4])
    c.rect(25, 12, 27, 14, org[4])
    c.rect(22, 17, 25, 19, org[4])
    c.rect(23, 15, 24, 16, org[5])

    # Deck bolts at inner plate corners
    for bx, by in ((10, 10), (37, 10), (10, 21), (37, 21)):
        c.px(bx, by, lan[3])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sf-w04-rct-cor", 3, 5, "Class C", make_rct_cor),
    ("sf-w04-rct-cll", 3, 2, "Class B", make_rct_cll),
    ("sf-w04-rct-con", 4, 2, "Class B", make_rct_con),
    ("sf-w04-rct-gen", 3, 3, "Class B", make_rct_gen),
    ("sf-w04-rct-cnd", 4, 2, "Class B", make_rct_cnd),
    ("sf-w04-rct-bat", 3, 2, "Class B", make_rct_bat),
    ("sf-w04-rct-arm", 2, 3, "Class B", make_rct_arm),
    ("sf-w04-rct-rad", 2, 3, "Class B", make_rct_rad),
    ("sf-w04-rct-sgn", 2, 1, "Class A (hang)", make_rct_sgn),
    ("sf-w04-rct-hz", 3, 2, "Class B (decal)", make_rct_hz),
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
    cell_w, cell_h = 340, 444
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 20, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SF04 Cryo, Reactor, Xenolab & Fleet - Batch sf04_b02 Antimatter Reactor & Power Core (4x QA + 1x | hunter-gate.json)",
        fill=(228, 238, 248, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(24, 32, 46, 255),
            outline=(58, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 326
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (38, 46, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(48, 58, 74, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 82, 104, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 82, 104, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(96, 114, 140, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(34, 44, 58, 255), outline=(96, 114, 140, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sf-w04-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(154, 170, 192, 255))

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
        if not rep.ok:
            raise ValueError(f"{item_id}: verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("sf04_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
