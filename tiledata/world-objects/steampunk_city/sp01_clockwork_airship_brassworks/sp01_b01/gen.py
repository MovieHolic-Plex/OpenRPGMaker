#!/usr/bin/env python3
"""1-Pass pixel-art generator for SP01 batch sp01_b01.

World: steampunk_city / Wave: sp01_clockwork_airship_brassworks / Batch: sp01_b01
Title: 증기 기관·황동 보일러·톱니바퀴 프레스·공방 작업대 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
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

PALETTE_PATH = HARNESS_ROOT / "palettes" / "fable-city.json"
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

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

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
# 1. sp-w01-eng-blr (3x4 = 48x64, formClass C)
# Riveted copper-and-brass Victorian steam boiler furnace glowing hot coals with pressure dials and steam valve.
# ---------------------------------------------------------------------------
def make_eng_blr() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    cp = R["orange"]
    rt = R["rooftile"]
    br = R["yellow"]
    rd = R["red"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Heavy octagonal cast-iron furnace plinth (x=7..40, y=51..60)
    c.ellipse(23.5, 58.0, 16.5, 3.8, kr[1])
    c.rect(8, 52, 39, 58, kr[2])
    c.hline(9, 38, 52, st[4])
    c.hline(9, 26, 53, st[3])
    for bx in (10, 15, 32, 37):
        c.px(bx, 55, ib[5])
        c.px(bx, 57, kr[0])

    # Left & right copper steam manifold pipes branching from boiler sides
    # Left outlet pipe + crimson handwheel valve (x=4..10, y=24..39)
    c.rect(5, 27, 10, 29, cp[3])
    c.hline(5, 10, 27, cp[5])
    c.rect(5, 29, 7, 39, cp[3])
    c.vline(5, 29, 39, cp[4])
    c.hline(4, 8, 39, br[3])
    # Right sight-glass & return copper tube (x=37..42, y=22..38)
    c.rect(37, 22, 41, 24, br[3])
    c.rect(37, 35, 41, 37, br[2])
    c.vline(39, 24, 35, gl[2])
    c.vline(40, 24, 35, gl[5])
    c.vline(40, 29, 34, gl[6])  # condensed water level gleam

    # Central copper cylindrical boiler body (x=10..37, y=15..53)
    for y in range(15, 53):
        for x in range(10, 38):
            nx = (x - 10) / 27.0
            if nx < 0.14:
                col = cp[2]
            elif nx < 0.34:
                col = cp[4]
            elif nx < 0.48:
                col = rt[5]
            elif nx < 0.68:
                col = cp[3]
            elif nx < 0.86:
                col = cp[2]
            else:
                col = cp[1]
            c.px(x, y, col)
        c.px(15, y, cp[5])  # vertical specular sheen down copper drum

    # 3/4 Domed copper boiler crown + top brass manhole & twin safety whistle valves (y=9..18)
    c.ellipse(23.5, 15.0, 13.6, 5.2, cp[3])
    c.ellipse(22.5, 14.2, 11.2, 3.8, cp[4])
    c.ellipse(20.5, 13.5, 6.5, 2.2, cp[5])
    # Top central cast-iron & brass flue smokestack (x=20..27, y=3..13)
    c.rect(20, 4, 27, 13, kr[2])
    c.vline(21, 4, 12, st[4])
    c.vline(22, 4, 12, st[3])
    c.vline(26, 4, 12, kr[1])
    c.hline(19, 28, 12, br[3])
    c.hline(20, 25, 12, br[4])
    # 3/4 open top rim of smokestack
    c.ellipse(23.5, 4.0, 4.2, 1.8, br[4])
    c.ellipse(23.5, 4.0, 2.8, 1.0, kr[0])
    # Brass safety whistle & pop-valve on crown shoulders
    c.rect(14, 8, 16, 13, br[3])
    c.vline(14, 8, 12, br[5])
    c.rect(31, 9, 33, 13, br[2])
    c.vline(31, 9, 12, br[4])

    # Three gleaming horizontal riveted brass boiler bands (y=20..21, y=33..34, y=49..50)
    for by in (20, 33, 49):
        for x in range(10, 38):
            nx = (x - 10) / 27.0
            bcol = br[4] if 0.12 <= nx <= 0.52 else (br[3] if nx < 0.8 else br[1])
            c.px(x, by, bcol)
            c.px(x, by + 1, br[2] if nx <= 0.6 else br[0])
        c.px(15, by, br[5])
        c.px(16, by, br[5])
        for rx in range(12, 37, 4):
            c.px(rx, by, wh[5] if rx < 24 else br[4])

    # Twin round white-faced brass pressure gauges on upper chest (y=23..30)
    for gcx in (17, 30):
        c.ellipse(gcx, 26.5, 3.6, 3.6, br[3])
        c.ellipse(gcx - 0.3, 26.2, 3.0, 3.0, br[4])
        c.ellipse(gcx, 26.5, 2.2, 2.2, wh[5])
        c.px(gcx - 1, 26, wh[6])
        c.px(gcx, 26, rd[3])      # red pressure needle
        c.px(gcx + 1, 25, rd[4])

    # Crimson spoked handwheel on left steam valve (cx=6, cy=25)
    c.ellipse(6.0, 25.0, 3.0, 3.0, rd[2])
    c.ellipse_ring(6.0, 25.0, 2.6, 2.6, rd[4])
    c.px(6, 25, br[4])

    # Arched cast-iron firebox door & heavy grate on lower belly (x=14..33, y=36..50)
    c.rect(14, 38, 33, 49, kr[1])
    c.ellipse(23.5, 38.5, 9.5, 3.2, kr[2])
    c.hline(15, 32, 37, st[4])
    c.frame(15, 39, 32, 49, st[2])
    # Dark firebox interior recess
    c.rect(17, 40, 30, 48, kr[0])
    # Vertical iron grate bars across glowing firebox
    for gx in (19, 22, 25, 28):
        c.vline(gx, 40, 48, kr[2])
    # Cast-iron hinge lugs & latch handle
    c.rect(13, 40, 15, 42, st[3])
    c.rect(13, 46, 15, 48, st[3])
    c.rect(32, 43, 34, 45, br[4])

    c.shadow_under(9, 41, 59, 61, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Blazing hot furnace coals, ember sparks & pale steam wisps!
    for gx in (18, 20, 21, 23, 24, 26, 27, 29):
        c.px(gx, 47, rd[3])
        c.px(gx, 46, cp[4])
        if gx in (20, 23, 26):
            c.px(gx, 45, br[4])
            c.px(gx, 44, rd[4])
    c.px(21, 46, br[5])
    c.px(24, 45, wh[6])
    c.px(27, 46, br[5])
    # Warm under-glow on ash lip
    c.hline(18, 29, 48, rd[2])
    # Escaping white steam puffs from safety whistle & left valve
    for sx, sy, scol in (
        (14, 6, cw[4]), (13, 5, wh[5]), (12, 4, wh[6]), (13, 3, cw[5]),
        (4, 21, cw[4]), (3, 20, wh[5]), (3, 19, wh[6]),
    ):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 2. sp-w01-eng-grs (3x3 = 48x48, formClass B)
# Interlocking gleaming brass-and-iron clockwork gearwheel mechanism mounted on heavy cast-iron frame.
# ---------------------------------------------------------------------------
def draw_spoked_gear(
    c: Canvas, cx: int, cy: int, r_outer: int, r_rim: int, teeth: int, ramp: list[RGBA], phase: float = 0.0
) -> None:
    # 3/4 depth offset rim (1px bottom-right thickness)
    c.ellipse(cx + 1, cy + 1, r_rim, r_rim, ramp[0])
    # Gear teeth radiating around circumference
    for i in range(teeth):
        ang = phase + 2.0 * math.pi * i / teeth
        for tr in range(r_rim, r_outer + 1):
            tx = int(round(cx + tr * math.cos(ang)))
            ty = int(round(cy + tr * math.sin(ang)))
            tcol = ramp[4] if (math.cos(ang) + math.sin(ang)) < 0 else ramp[2]
            c.rect(tx - 1, ty - 1, tx, ty, tcol)
    # Outer ring body + cut-out inner window + 4/6 spokes
    for y in range(cy - r_rim, cy + r_rim + 1):
        for x in range(cx - r_rim, cx + r_rim + 1):
            dist = math.hypot(x - cx, y - cy)
            if r_rim - 2.6 <= dist <= r_rim:
                lit = (x - cx) + (y - cy)
                col = ramp[5] if lit < -r_rim * 0.5 else (ramp[4] if lit < 0 else (ramp[3] if lit < r_rim * 0.6 else ramp[1]))
                c.px(x, y, col)
    # Radial spokes
    n_spokes = 6 if r_rim >= 9 else 4
    for s in range(n_spokes):
        sang = phase + 2.0 * math.pi * s / n_spokes
        x1 = int(round(cx + (r_rim - 2) * math.cos(sang)))
        y1 = int(round(cy + (r_rim - 2) * math.sin(sang)))
        c.line(cx, cy, x1, y1, ramp[3])
    # Hub boss
    c.ellipse(cx, cy, 2.6, 2.6, ramp[2])
    c.ellipse(cx - 0.3, cy - 0.3, 1.6, 1.6, ramp[5])
    c.px(cx, cy, R["kuro"][1])


def make_eng_grs() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    br = R["yellow"]
    cp = R["orange"]

    # Rear recessed cast-iron gearwheel for 3/4 layered clockwork depth (cx=27, cy=17)
    draw_spoked_gear(c, 27, 17, 10, 8, 10, st, phase=0.25)

    # Heavy bolted cast-iron bedplate & A-frame stanchions (x=4..43, y=35..44)
    c.rect(5, 37, 42, 43, kr[2])
    c.rect(6, 36, 41, 39, st[3])  # 3/4 top deck of iron machine bed
    c.hline(6, 41, 36, ib[6])
    c.hline(6, 41, 40, kr[1])
    for rx in range(8, 41, 5):
        c.px(rx, 41, ib[5])
        c.px(rx, 37, st[5])

    # Rear support stanchion & copper oil reservoir cup (x=25..29, y=10..36)
    c.rect(25, 11, 29, 36, kr[2])
    c.vline(26, 11, 35, st[3])
    c.rect(25, 7, 29, 10, cp[3])
    c.hline(25, 28, 7, cp[5])

    # Foreground large master gleaming brass gearwheel (cx=17, cy=22, r_outer=13)
    draw_spoked_gear(c, 17, 22, 13, 11, 12, br, phase=0.1)

    # Interlocking right-front copper/bronze bevel pinion gear (cx=33, cy=27, r_outer=8)
    draw_spoked_gear(c, 33, 27, 8, 6, 8, cp, phase=0.45)

    # Upper-left precision steel escapement wheel (cx=12, cy=10, r_outer=5)
    draw_spoked_gear(c, 12, 10, 5, 4, 8, ib, phase=0.0)

    # Front cast-iron A-frame bearing pedestals anchoring the gear shafts (y=21..39)
    for px_c, py_top in ((17, 21), (33, 26)):
        c.poly([(px_c - 3, py_top + 2), (px_c + 3, py_top + 2), (px_c + 5, 38), (px_c - 5, 38)], kr[2])
        c.line(px_c - 2, py_top + 2, px_c - 4, 38, st[4])
        c.rect(px_c - 2, py_top - 1, px_c + 2, py_top + 2, br[3])
        c.hline(px_c - 2, px_c + 1, py_top - 1, br[5])
        c.px(px_c, py_top, cp[4])

    # Side vertical cast-iron flywheel on far right (x=40..43, y=16..35)
    c.rect(40, 16, 43, 35, st[2])
    c.vline(40, 17, 34, ib[6])
    c.vline(41, 17, 34, st[4])
    c.hline(36, 40, 26, st[3])

    c.shadow_under(6, 43, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 3. sp-w01-eng-dsk (4x2 = 64x32, formClass B)
# Cluttered steampunk inventor mahogany workbench with cyan blueprint scroll, brass goggles, and precision gears.
# ---------------------------------------------------------------------------
def make_eng_dsk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["yellow"]
    cp = R["orange"]
    st = R["steel"]
    ib = R["ibushi"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    kr = R["kuro"]

    # Rear legs & lower wooden tool shelf visible beneath bench (x=6..57, y=22..28)
    c.rect(8, 24, 55, 26, dw[2])
    c.hline(8, 55, 24, wd[3])
    # Rolled copper tubes & spare gear sitting on lower shelf
    c.rect(13, 22, 22, 24, cp[3])
    c.hline(13, 22, 22, cp[5])
    c.rect(39, 22, 46, 24, st[3])

    # Four sturdy mahogany workbench legs (x=5..8, x=55..58, y=19..29)
    for lx in (5, 55):
        c.rect(lx, 19, lx + 3, 29, dw[2])
        c.vline(lx, 19, 28, wd[4])
        c.vline(lx + 1, 19, 28, wd[3])
        c.rect(lx, 27, lx + 3, 29, br[2])  # brass foot ferrules
        c.px(lx, 27, br[4])

    # Front mahogany apron with two wide brass-handled tool drawers (x=6..57, y=18..23)
    c.rect(6, 18, 57, 23, dw[2])
    for dx0, dx1 in ((10, 30), (33, 53)):
        c.rect(dx0, 19, dx1, 22, wd[2])
        c.hline(dx0, dx1, 19, wd[4])
        mx = (dx0 + dx1) // 2
        c.hline(mx - 2, mx + 2, 20, br[4])
        c.px(mx - 2, 21, br[2])
        c.px(mx + 2, 21, br[2])

    # Thick 3/4 mahogany workbench top slab (x=3..60, y=8..18)
    c.rect(3, 8, 60, 17, wd[3])
    c.hline(4, 59, 8, cd[5])  # sunlit top-back edge
    c.vline(3, 8, 17, cd[4])
    # Rich plank seams & woodgrain across 3/4 tabletop
    for py in (11, 14):
        c.hline(4, 59, py, wd[2])
        c.hline(6, 48, py + 1, wd[4])
    c.hline(3, 60, 17, cd[4])  # crisp front tabletop bevel
    c.hline(3, 60, 18, dw[1])
    # Riveted brass corner L-plates reinforcing bench corners
    for cx0 in (3, 57):
        c.rect(cx0, 8, cx0 + 2, 10, br[4])
        c.rect(cx0, 16, cx0 + 2, 17, br[3])
        c.px(cx0 + 1, 9, br[5])

    # --- Workbench Clutter on 3/4 Top Surface ---
    # 1) Unrolled cyan engineering blueprint scroll (x=18..41, y=9..16)
    c.rect(19, 10, 39, 16, gl[3])
    c.frame(19, 10, 39, 16, gl[5])
    # Rolled scroll cylinders on left & right ends
    c.rect(17, 9, 19, 16, gl[4])
    c.vline(18, 9, 16, wh[5])
    c.rect(39, 9, 41, 16, gl[4])
    c.vline(40, 9, 16, gl[6])
    # Crisp white technical schematic drawing of an airship gear inside blueprint
    c.ellipse_ring(28.0, 13.0, 3.2, 2.2, wh[6], steps=24)
    c.hline(22, 36, 13, gl[6])
    c.vline(28, 11, 15, wh[5])
    c.px(34, 11, wh[6])
    c.px(35, 11, wh[5])

    # 2) Cast-iron bench vise clamped to front-left lip (x=5..10, y=14..21)
    c.rect(5, 15, 10, 19, st[3])
    c.hline(5, 10, 15, ib[6])
    c.hline(4, 11, 20, st[4])  # T-bar vise screw handle
    c.px(7, 18, st[5])

    # 3) Brass-and-leather inventor goggles on upper-left (x=8..15, y=10..14)
    c.hline(8, 15, 10, dw[3])  # leather strap
    for gx in (9, 13):
        c.rect(gx, 11, gx + 2, 13, br[4])
        c.px(gx + 1, 12, tl[5])  # glowing teal-tinted lens
    c.px(12, 12, br[3])

    # 4) Scattered miniature brass cogs, screwdriver & caliper on right (x=43..52, y=10..16)
    c.ellipse(45.5, 13.5, 2.2, 1.8, br[4])
    c.px(45, 13, br[5])
    c.px(46, 14, dw[1])
    c.ellipse(49.5, 11.5, 1.8, 1.5, cp[4])
    c.line(44, 16, 50, 14, ib[6])  # steel caliper/wrench
    c.px(43, 16, R["red"][3])      # wood screwdriver handle

    # 5) Articulated brass magnifying-glass desk lamp at back-right (x=51..58, y=2..12)
    c.ellipse(55.0, 11.0, 2.5, 1.4, br[3])
    c.line(55, 10, 57, 5, br[4])
    c.line(57, 5, 53, 3, br[5])
    c.rect(50, 3, 54, 5, cp[4])
    c.hline(50, 53, 3, br[5])
    c.hline(50, 53, 6, wh[6])  # warm magnifying lamp bulb

    c.shadow_under(5, 59, 29, 30, kr[1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 4. sp-w01-eng-tsl (2x4 = 32x64, formClass C)
# Tall brass-and-copper spiral Tesla coil tower crackling bright luminous cyan electric arcs at its sphere.
# ---------------------------------------------------------------------------
def make_eng_tsl() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    cp = R["orange"]
    br = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]
    rd = R["red"]

    # Heavy octagonal slate & brass high-voltage transformer cabinet base (x=5..26, y=46..60)
    c.rect(5, 47, 26, 59, kr[2])
    c.rect(6, 46, 25, 50, st[3])  # 3/4 slate top deck
    c.hline(7, 24, 46, ib[5])
    c.hline(6, 25, 51, br[3])     # brass trim molding
    # Front panel voltage dial, copper busbars & red knife-switch (y=52..58)
    c.rect(8, 53, 13, 57, br[3])
    c.rect(9, 54, 12, 56, wh[5])
    c.px(10, 55, rd[4])
    c.rect(16, 53, 22, 57, kr[1])
    c.vline(18, 53, 56, cp[4])
    c.vline(20, 53, 56, cp[4])
    c.px(19, 54, rd[4])
    # Brass corner feet
    c.rect(5, 58, 8, 60, br[3])
    c.rect(23, 58, 26, 60, br[2])

    # Four ribbed porcelain/glass stand-off insulators at deck corners
    for ix in (6, 23):
        c.rect(ix, 41, ix + 2, 47, gl[3])
        c.hline(ix, ix + 2, 42, gl[5])
        c.hline(ix, ix + 2, 44, gl[5])
        c.px(ix + 1, 40, br[4])

    # Conical spiral primary copper ribbon coil around lower base (x=7..24, y=41..47)
    for ring_y, rx in ((46, 8.5), (44, 7.5), (42, 6.5)):
        c.ellipse_ring(15.5, ring_y, rx, 2.0, cp[4], steps=48)
        c.hline(int(15.5 - rx + 1), int(15.5 + rx - 1), ring_y + 1, cp[3])

    # Tall secondary copper-wound resonator column (x=12..19, y=17..44)
    for y in range(17, 45):
        is_groove = (y % 2 == 0)
        for x in range(12, 20):
            nx = x - 12
            if nx <= 1:
                col = cp[3] if is_groove else cp[4]
            elif nx <= 3:
                col = cp[4] if is_groove else cp[5]
            elif nx <= 5:
                col = cp[2] if is_groove else cp[3]
            else:
                col = cp[1] if is_groove else cp[2]
            c.px(x, y, col)
    # Brass vertical clamp bars & collar rings
    c.hline(11, 20, 17, br[4])
    c.hline(11, 20, 30, br[4])
    c.hline(11, 20, 44, br[3])

    # Spun-brass corona discharge toroid ring (cx=15.5, cy=15.0, rx=7.5, ry=2.6)
    c.ellipse(15.5, 15.0, 7.5, 2.7, br[2])
    c.ellipse(15.2, 14.6, 6.8, 2.1, br[4])
    c.hline(10, 18, 14, br[5])
    c.ellipse(15.5, 15.0, 3.2, 1.0, kr[2])

    # Top gleaming brass high-voltage discharge sphere (cx=15.5, cy=8.5, r=4.4)
    c.vline(15, 12, 15, br[3])
    c.vline(16, 12, 15, br[4])
    for y in range(4, 14):
        for x in range(11, 21):
            dist = math.hypot(x - 15.5, y - 8.5)
            if dist <= 4.3:
                d_lit = math.hypot(x - 14.0, y - 7.0)
                col = wh[6] if d_lit < 1.3 else (br[5] if d_lit < 2.6 else (br[4] if d_lit < 4.2 else br[2]))
                c.px(x, y, col)

    c.shadow_under(6, 26, 60, 61, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Jagged luminous cyan Tesla lightning arcs!
    arcs = [
        # Left upper arc branching outward
        [(11, 8), (8, 6), (6, 8), (3, 7), (2, 10)],
        [(6, 8), (5, 12), (7, 14)],
        # Top crown arc
        [(15, 4), (14, 2), (17, 1), (19, 3)],
        # Right sweeping arc down toward right insulator
        [(20, 8), (24, 6), (27, 9), (29, 13), (26, 16)],
        [(23, 15), (26, 20), (24, 25), (27, 30), (24, 39)],
        # Left secondary arc toward left insulator
        [(8, 15), (5, 19), (7, 24), (4, 29), (7, 39)],
    ]
    for pts in arcs:
        for i in range(len(pts) - 1):
            x0, y0 = pts[i]
            x1, y1 = pts[i + 1]
            c.line(x0, y0, x1, y1, gl[5])
        for px_x, px_y in pts[1:-1]:
            c.px(px_x, px_y, wh[6])
            if 0 <= px_x + 1 < c.w:
                if c.get_alpha(px_x + 1, px_y) == 0:
                    c.px(px_x + 1, px_y, tl[4])
    # Cyan corona glow pixels around sphere & insulator tips
    for gx, gy in ((11, 5), (20, 5), (7, 39), (24, 39)):
        c.px(gx, gy, gl[6])
    return c


# ---------------------------------------------------------------------------
# 5. sp-w01-eng-aut (2x3 = 32x48, formClass B)
# Articulated gleaming brass-and-enamel Victorian clockwork automaton standing in a wooden calibration frame.
# ---------------------------------------------------------------------------
def make_eng_aut() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["yellow"]
    cp = R["orange"]
    cr = R["cream"]
    mp = R["maple"]
    st = R["steel"]
    gl = R["glass"]
    wh = R["white"]

    # 3/4 Stepped walnut & brass calibration platform base (x=3..28, y=38..45)
    c.rect(3, 39, 28, 44, dw[2])
    c.rect(4, 38, 27, 41, wd[4])
    c.hline(4, 27, 38, cd[5])
    c.ellipse(15.5, 40.0, 7.5, 1.8, br[2])  # inlaid brass calibration turntable disc
    c.ellipse(15.5, 39.8, 6.0, 1.2, br[4])
    c.hline(4, 27, 42, wd[2])

    # Walnut calibration gantry posts & top beam (x=4..6, x=25..27, y=4..40)
    for px0 in (4, 25):
        c.rect(px0, 5, px0 + 2, 40, dw[2])
        c.vline(px0, 5, 39, wd[4])
        c.rect(px0, 20, px0 + 2, 22, br[3])  # sliding brass caliper clamp
    # Top 3/4 gantry crossbar (x=3..28, y=3..7)
    c.rect(3, 3, 28, 6, wd[3])
    c.hline(4, 27, 3, cd[5])
    c.hline(4, 27, 6, dw[2])
    # Hanging copper umbilical calibration cables from crossbar
    c.line(8, 7, 11, 16, cp[3])
    c.line(23, 7, 20, 16, cp[3])
    # Caliper arms pointing inward at waist height
    c.hline(7, 9, 21, st[4])
    c.hline(22, 24, 21, st[4])

    # --- Victorian Brass Automaton Butler (x=9..23, y=9..40) ---
    # Large brass clockwork winding key sticking out from right-back shoulder (x=21..25, y=16..21)
    c.hline(20, 23, 18, br[4])
    c.ellipse_ring(24.0, 17.0, 1.5, 1.5, br[5], steps=12)
    c.ellipse_ring(24.0, 20.0, 1.5, 1.5, br[4], steps=12)

    # Piston legs & riveted brass boots (y=29..40)
    for lx in (12, 17):
        c.rect(lx, 29, lx + 2, 38, br[3])
        c.vline(lx, 29, 38, br[4])
        c.rect(lx, 33, lx + 2, 34, st[4])  # knee ball-joint
        c.rect(lx - 1, 38, lx + 2, 40, cp[3])
        c.hline(lx - 1, lx + 1, 38, br[5])

    # Broad Victorian cream-enamel & burgundy waistcoat torso (x=10..21, y=17..28)
    c.rect(10, 17, 21, 28, mp[3])  # burgundy tailcoat vest
    c.vline(11, 18, 27, mp[4])
    c.poly([(13, 17), (18, 17), (16, 23), (15, 23)], cr[5])  # crisp cream dress shirt front
    c.px(15, 18, mp[2])  # bow tie
    c.px(16, 18, mp[2])
    # Open brass chest gear window at abdomen (x=13..18, y=23..27)
    c.rect(13, 23, 18, 27, dw[1])
    c.frame(13, 23, 18, 27, br[4])
    c.px(14, 25, br[5])
    c.px(15, 24, cp[4])
    c.px(17, 25, br[4])

    # Ball-jointed brass shoulders & articulated arms (one holding silver pocket-watch/tray)
    c.rect(8, 17, 10, 20, br[4])
    c.rect(8, 21, 10, 26, st[4])
    c.rect(8, 25, 11, 27, br[5])  # left hand raised slightly with brass tray lip
    c.hline(6, 11, 25, st[6])
    c.rect(21, 17, 23, 20, br[3])
    c.rect(21, 21, 22, 27, br[2])

    # Articulated brass butler head with Victorian bowler-brim ridge (x=12..19, y=8..16)
    c.rect(12, 10, 19, 16, br[3])
    c.vline(13, 10, 15, br[5])
    # Mini dark-steel bowler derby crown atop brass skull (y=8..10)
    c.rect(12, 8, 19, 9, st[2])
    c.hline(11, 20, 10, st[4])
    c.hline(13, 18, 8, st[4])
    # Riveted brass jawline
    c.hline(13, 18, 15, cp[3])

    c.shadow_under(4, 28, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Luminous cyan optical eye lenses!
    c.px(14, 12, gl[6])
    c.px(14, 13, gl[5])
    c.px(17, 12, gl[6])
    c.px(17, 13, gl[5])
    c.px(15, 25, wh[6])  # tiny spark inside chest clockwork
    return c


# ---------------------------------------------------------------------------
# 6. sp-w01-eng-prs (3x3 = 48x48, formClass B)
# Heavy cast-iron and brass steam-powered industrial stamping press with twin vertical pressure cylinders.
# ---------------------------------------------------------------------------
def make_eng_prs() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    br = R["yellow"]
    cp = R["orange"]
    rd = R["red"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Massive cast-iron anvil bedplate (x=5..42, y=34..44)
    c.rect(5, 35, 42, 43, kr[2])
    c.rect(6, 34, 41, 38, st[3])  # 3/4 top stamping bed
    c.hline(6, 41, 34, ib[6])
    c.hline(6, 41, 39, kr[1])
    for bx in (8, 14, 33, 39):
        c.px(bx, 41, ib[5])
    # Heavy lower die block centered on 3/4 anvil table (x=15..32, y=33..37)
    c.rect(15, 33, 32, 37, kr[1])
    c.hline(15, 32, 33, st[4])

    # Twin heavy cast-iron vertical portal columns (x=7..12 & x=35..40, y=12..36)
    for cx0, is_left in ((7, True), (35, False)):
        c.rect(cx0, 12, cx0 + 5, 36, kr[2])
        c.vline(cx0 + 1, 12, 35, st[4] if is_left else st[3])
        c.vline(cx0 + 2, 12, 35, st[2])
        for ry in range(15, 34, 5):
            c.px(cx0 + 4, ry, br[3])

    # Heavy 3/4 cast-iron upper crown crosshead beam (x=5..42, y=8..14)
    c.rect(5, 8, 42, 14, kr[2])
    c.rect(6, 8, 41, 10, st[4])  # 3/4 top plane of crown
    c.hline(6, 41, 8, ib[6])
    c.hline(6, 41, 11, br[3])    # brass nameplate strip

    # Twin gleaming vertical brass steam cylinders mounted atop crown (x=13..19 & x=28..34, y=2..12)
    for sx0 in (13, 28):
        c.rect(sx0, 3, sx0 + 6, 11, br[3])
        c.vline(sx0 + 1, 3, 11, br[5])
        c.vline(sx0 + 2, 3, 11, br[4])
        c.vline(sx0 + 5, 3, 11, br[1])
        c.ellipse(sx0 + 3, 3.0, 3.2, 1.3, br[4])
        c.hline(sx0, sx0 + 6, 7, cp[3])
    # Copper steam crossover supply pipe linking both cylinders (x=19..28, y=4..6)
    c.rect(19, 4, 28, 5, cp[4])
    c.hline(19, 28, 4, cp[5])
    # Central round pressure gauge (cx=23.5, cy=10.5)
    c.ellipse(23.5, 10.5, 2.5, 2.5, br[4])
    c.ellipse(23.5, 10.5, 1.5, 1.5, wh[6])
    c.px(24, 10, rd[4])

    # Polished steel piston rods driving heavy guided stamping ram (y=15..30)
    for rx in (15, 30):
        c.rect(rx, 15, rx + 2, 23, ib[6])
        c.vline(rx + 2, 15, 23, st[3])
    # Guided upper stamping ram & brass guide shoes (x=13..34, y=22..29)
    c.rect(13, 22, 34, 29, kr[2])
    c.hline(13, 34, 22, st[5])
    c.rect(13, 23, 14, 28, br[4])
    c.rect(33, 23, 34, 28, br[3])
    c.rect(17, 29, 30, 30, st[4])  # upper stamping punch die

    # Right-side crimson flywheel & brass steam-release lever (x=41..45, y=16..29)
    c.rect(41, 16, 44, 27, rd[3])
    c.vline(42, 16, 27, rd[4])
    c.hline(40, 42, 21, br[4])
    c.line(4, 29, 7, 24, br[4])
    c.px(4, 29, rd[4])

    c.shadow_under(6, 43, 44, 45, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE GLOW: Red-hot stamped brass workpiece on anvil die + white steam puffs!
    c.hline(19, 28, 32, cp[4])
    c.hline(20, 27, 31, br[5])
    c.px(23, 31, wh[6])
    for sx, sy, scol in ((11, 16, cw[4]), (10, 15, wh[5]), (36, 16, cw[4]), (37, 15, wh[6])):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 7. sp-w01-eng-pip (3x2 = 48x32, formClass B)
# Bundled polished-copper steam pipes fitted with red wheel valves, glass gauges, and pale steam puffs.
# ---------------------------------------------------------------------------
def make_eng_pip() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    cp = R["orange"]
    br = R["yellow"]
    rd = R["red"]
    gl = R["glass"]
    wh = R["white"]
    cw = R["coolwhite"]

    # Cast-iron floor anchor saddles (x=8..13 & x=34..39, y=21..28)
    for sx0 in (8, 34):
        c.rect(sx0, 21, sx0 + 5, 28, kr[2])
        c.hline(sx0 - 1, sx0 + 6, 27, st[4])
        c.hline(sx0 - 1, sx0 + 6, 28, kr[1])
        c.vline(sx0 + 1, 21, 26, st[3])

    # Three bundled horizontal polished-copper steam pipes (top y=7..10, mid y=13..16, low y=19..22)
    for py, x_start, x_end in ((7, 6, 41), (13, 3, 44), (19, 5, 42)):
        c.hline(x_start, x_end, py, cp[5])
        c.hline(x_start, x_end, py + 1, cp[4])
        c.hline(x_start, x_end, py + 2, cp[3])
        c.hline(x_start, x_end, py + 3, cp[1])
        # Bolted brass coupling flanges along pipe run
        for fx in (x_start + 1, 21, x_end - 1):
            c.rect(fx, py - 1, fx + 1, py + 4, br[3])
            c.px(fx, py - 1, br[5])
            c.px(fx, py + 1, br[4])

    # 3/4 Open dark flanged pipe mouths on left & right ends of middle main header
    c.ellipse(3.5, 14.5, 1.5, 2.2, br[4])
    c.px(3, 14, kr[0])
    c.px(3, 15, kr[0])
    c.ellipse(44.0, 14.5, 1.5, 2.2, br[3])
    c.px(44, 14, kr[1])

    # Twin vertical brass/copper manifold risers cross-linking all three pipes (x=14..17 & x=30..33)
    for rx in (14, 30):
        c.rect(rx, 5, rx + 3, 24, cp[3])
        c.vline(rx, 5, 24, cp[5])
        c.vline(rx + 1, 5, 24, cp[4])
        c.hline(rx - 1, rx + 4, 5, br[4])

    # Vertical cyan pressure sight-glass column in center (x=23..25, y=10..20)
    c.rect(23, 10, 25, 20, gl[2])
    c.vline(24, 11, 19, gl[5])
    c.vline(24, 15, 19, gl[6])
    c.hline(22, 26, 10, br[4])
    c.hline(22, 26, 20, br[3])

    # Top central brass pressure dial gauge (cx=24, cy=5)
    c.ellipse(24.0, 5.5, 3.2, 3.2, br[4])
    c.ellipse(24.0, 5.5, 2.0, 2.0, wh[5])
    c.px(24, 5, rd[4])
    c.px(25, 4, rd[3])

    # Two crimson spoked valve wheels mounted on the risers (cx=15.5, cy=14.5 & cx=31.5, cy=19.5)
    for vx, vy in ((15.5, 14.5), (31.5, 19.5)):
        c.ellipse(vx, vy, 3.2, 3.2, rd[2])
        c.ellipse_ring(vx, vy, 2.7, 2.7, rd[4], steps=24)
        c.px(int(vx), int(vy), br[5])

    c.shadow_under(6, 42, 29, 30, R["stone"][1])
    c.outline_silhouette(ink)

    # POST-OUTLINE pale steam puffs escaping from upper-right flange & left valve!
    for sx, sy, scol in (
        (38, 4, cw[4]), (39, 3, wh[5]), (40, 2, wh[6]), (38, 2, cw[5]),
        (11, 4, cw[4]), (10, 3, wh[5]), (9, 2, wh[6]),
    ):
        c.px(sx, sy, scol)
    return c


# ---------------------------------------------------------------------------
# 8. sp-w01-eng-cab (2x3 = 32x48, formClass B)
# Dark-walnut and brass glass-front workshop cabinet filled with glowing vacuum tubes, gears, and lenses.
# ---------------------------------------------------------------------------
def make_eng_cab() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    ink = R["ink"][0]
    dw = R["darkwood"]
    wd = R["wood"]
    cd = R["cedar"]
    br = R["yellow"]
    cp = R["orange"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]

    # Dark-walnut cabinet outer body & short bracket feet (x=4..27, y=4..45)
    c.rect(4, 9, 27, 43, dw[2])
    c.rect(4, 43, 7, 45, dw[3])
    c.rect(24, 43, 27, 45, dw[1])

    # 3/4 Top walnut cornice deck (x=3..28, y=4..9) with small brass astrolabe & rolled chart on top
    c.rect(3, 4, 28, 9, wd[3])
    c.hline(4, 27, 4, cd[5])
    c.vline(3, 4, 9, cd[4])
    c.hline(3, 28, 9, cd[4])
    c.hline(3, 28, 10, dw[1])
    # Mini brass armillary ring & leather scroll tube resting on top plane
    c.ellipse_ring(10.0, 5.0, 2.5, 2.0, br[4], steps=16)
    c.hline(8, 12, 7, br[3])
    c.rect(17, 5, 24, 7, cp[3])
    c.hline(17, 24, 5, cp[5])

    # Brass corner trim & twin glass-front cabinet doors (x=5..26, y=11..34)
    c.frame(5, 11, 26, 34, br[3])
    c.vline(15, 11, 34, wd[3])
    c.vline(16, 11, 34, br[4])  # brass center astragal strip
    c.px(14, 23, br[5])         # left door knob
    c.px(17, 23, br[5])         # right door knob

    # Dark recessed cabinet interior + 3 display shelves (y=12..33)
    for dx0, dx1 in ((6, 14), (17, 25)):
        c.rect(dx0, 12, dx1, 33, gl[0])
        c.hline(dx0, dx1, 19, wd[4])  # shelf 1
        c.hline(dx0, dx1, 26, wd[4])  # shelf 2
        c.hline(dx0, dx1, 33, wd[3])  # shelf 3

    # Shelf 1 (y=13..18): Glowing amber & cyan glass vacuum tubes on brass sockets
    for tx, is_cyan in ((7, False), (11, True), (18, True), (22, False)):
        c.rect(tx, 17, tx + 2, 18, br[3])
        c.rect(tx, 14, tx + 2, 16, gl[4] if is_cyan else cp[4])
        c.px(tx + 1, 15, wh[6] if is_cyan else br[5])
        c.px(tx + 1, 13, gl[5])

    # Shelf 2 (y=20..25): Mounted optical teal lens & interlocking brass cogs
    c.ellipse(10.0, 23.0, 2.2, 2.2, br[4])
    c.px(10, 23, tl[5])
    c.ellipse(20.0, 23.0, 2.3, 2.0, br[4])
    c.px(20, 23, gl[0])
    c.rect(23, 22, 24, 25, cp[4])

    # Shelf 3 (y=27..32): Coiled copper spring, glass jar & brass sextant triangle
    c.rect(7, 28, 10, 32, cp[3])
    c.hline(7, 10, 29, cp[5])
    c.rect(12, 29, 13, 32, gl[4])
    c.poly([(18, 32), (24, 32), (21, 28)], br[4])
    c.px(21, 29, br[5])

    # Subtle diagonal glass pane reflection streaks over cabinet doors
    c.line(7, 15, 10, 12, gl[5])
    c.line(18, 16, 22, 12, gl[5])
    c.line(8, 30, 12, 26, gl[4])

    # Lower walnut drawer base (x=5..26, y=35..42)
    c.rect(5, 36, 15, 41, wd[2])
    c.hline(5, 15, 36, wd[4])
    c.hline(9, 11, 38, br[5])
    c.rect(16, 36, 26, 41, wd[2])
    c.hline(16, 26, 36, wd[4])
    c.hline(20, 22, 38, br[5])

    c.shadow_under(5, 28, 45, 46, R["stone"][1])
    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 9. sp-w01-eng-clk (2x2 = 32x32, formClass B, hang=True)
# Ornate wall-mounted steampunk brass open-gear skeleton clock with Roman numerals and pendulum.
# ---------------------------------------------------------------------------
def make_eng_clk() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    ink = R["ink"][0]
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    br = R["yellow"]
    cp = R["orange"]
    cr = R["cream"]
    dw = R["darkwood"]

    # Wall-mounted cast-iron backing bracket lugs & hanging pendulum/weights (NO ground shadow!)
    # Twin brass weight chains & bob weights hanging below dial (y=21..29)
    for wx in (10, 21):
        for cy_chain in range(21, 26):
            c.px(wx, cy_chain, st[4] if cy_chain % 2 == 0 else kr[2])
        c.rect(wx - 1, 26, wx + 1, 29, cp[3])
        c.vline(wx - 1, 26, 29, br[4])

    # Central swinging brass pendulum rod & gleaming lenticular bob (x=13..18, y=21..30)
    c.vline(15, 21, 26, st[4])
    c.vline(16, 21, 26, br[4])
    c.ellipse(15.5, 27.5, 2.8, 2.4, br[3])
    c.ellipse(15.2, 27.2, 1.8, 1.5, br[5])

    # Top ornate brass finial & 3/4 top bezel thickness of wall clock (y=2..5)
    c.rect(14, 2, 17, 4, br[4])
    c.px(15, 1, br[5])
    # Cast-iron wall mounting ears on left/right (y=11..13)
    c.rect(3, 11, 5, 13, st[3])
    c.rect(26, 11, 28, 13, st[2])

    # Circular skeleton clock chapter ring (cx=15.5, cy=12.5, r=10.2)
    cx, cy = 15.5, 12.5
    # Dark iron rear skeleton frame cross & inner gear ring
    c.hline(7, 24, 12, kr[2])
    c.vline(15, 4, 21, kr[2])
    c.vline(16, 4, 21, st[2])

    # Open-gear internal clockwork cogs visible inside skeleton frame
    c.ellipse(13.0, 11.0, 4.0, 4.0, cp[3])
    c.ellipse_ring(13.0, 11.0, 3.8, 3.8, cp[4], steps=24)
    c.ellipse(18.0, 14.0, 3.5, 3.5, st[3])
    c.ellipse_ring(18.0, 14.0, 3.3, 3.3, ib[5], steps=20)
    c.ellipse(15.5, 12.5, 2.5, 2.5, br[4])

    # Outer brass chapter ring (radius 7.5..10.2)
    for y in range(2, 24):
        for x in range(4, 28):
            dist = math.hypot(x - cx, y - cy)
            if 7.4 <= dist <= 10.2:
                lit = (x - cx) + (y - cy)
                col = br[5] if lit < -6 else (br[4] if lit < 2 else (br[3] if lit < 8 else br[1]))
                c.px(x, y, col)

    # 12 crisp cream-enamel Roman numeral plaques around chapter ring
    for hr in range(12):
        ang = -math.pi / 2 + 2.0 * math.pi * hr / 12.0
        nx = int(round(cx + 8.8 * math.cos(ang)))
        ny = int(round(cy + 8.8 * math.sin(ang)))
        c.px(nx, ny, cr[6])
        if hr % 3 == 0:
            c.px(nx, ny + (1 if hr == 0 else 0), dw[2])

    # Crisp dark-steel clock hands set to 10:10 + brass center pin
    c.line(15, 12, 11, 9, kr[0])   # hour hand
    c.line(16, 12, 21, 8, kr[0])   # minute hand
    c.px(15, 12, br[5])
    c.px(16, 12, cp[4])

    c.outline_silhouette(ink)
    return c


# ---------------------------------------------------------------------------
# 10. sp-w01-eng-grd (3x2 = 48x32, formClass B, decal=True)
# Flat riveted cast-iron and brass floor grate venting subtle wisps of pale steam.
# ---------------------------------------------------------------------------
def make_eng_grd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kr = R["kuro"]
    st = R["steel"]
    ib = R["ibushi"]
    br = R["yellow"]
    sw = R["straw"]
    cp = R["orange"]
    cw = R["coolwhite"]
    wh = R["white"]

    # Flush riveted floor grate plate with chamfered corners (decal=True: NO drop shadow!)
    c.rect(2, 3, 45, 28, kr[1])
    c.rect(3, 2, 44, 29, kr[1])

    # Flush brass outer frame collar (low-contrast floor-friendly brass/straw tones)
    c.frame(3, 3, 44, 28, br[2])
    c.hline(4, 43, 3, sw[4])
    c.vline(3, 4, 27, br[3])
    c.hline(4, 43, 4, br[2])
    c.hline(4, 43, 27, br[1])
    c.frame(5, 5, 42, 26, st[2])

    # Dark recessed under-floor steam sump pit (x=6..41, y=6..25)
    c.rect(6, 6, 41, 25, kr[0])

    # Parallel cast-iron grating bars spanning horizontally with 2 vertical cross-bearers
    for gy in range(7, 25, 3):
        c.hline(6, 41, gy, st[3])
        c.hline(6, 41, gy + 1, st[1])
    for vx in (15, 32):
        c.vline(vx, 6, 25, ib[3])
        c.vline(vx + 1, 6, 25, kr[2])

    # Central flush riveted brass diamond/circle inspection hub (cx=23.5, cy=15.5)
    c.rect(20, 12, 27, 19, br[1])
    c.frame(20, 12, 27, 19, sw[3])
    c.rect(22, 14, 25, 17, cp[2])
    c.px(22, 14, sw[4])
    c.px(25, 17, br[0])

    # Flush copper corner & edge rivets around brass floor frame
    for rx in (4, 11, 19, 28, 36, 43):
        c.px(rx, 4, cp[4])
        c.px(rx, 27, cp[3])
    for ry in (9, 15, 22):
        c.px(4, ry, cp[4])
        c.px(43, ry, cp[3])

    # Subtle wisps of pale steam rising gently through two grate slots
    for sx, sy, scol in (
        (11, 14, cw[2]), (12, 13, cw[4]), (11, 12, wh[5]),
        (36, 17, cw[2]), (35, 16, cw[4]), (36, 15, wh[5]),
        (26, 9, cw[2]), (27, 8, cw[4]),
    ):
        c.px(sx, sy, scol)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sp-w01-eng-blr", 3, 4, "Class C", make_eng_blr),
    ("sp-w01-eng-grs", 3, 3, "Class B", make_eng_grs),
    ("sp-w01-eng-dsk", 4, 2, "Class B", make_eng_dsk),
    ("sp-w01-eng-tsl", 2, 4, "Class C", make_eng_tsl),
    ("sp-w01-eng-aut", 2, 3, "Class B", make_eng_aut),
    ("sp-w01-eng-prs", 3, 3, "Class B", make_eng_prs),
    ("sp-w01-eng-pip", 3, 2, "Class B", make_eng_pip),
    ("sp-w01-eng-cab", 2, 3, "Class B", make_eng_cab),
    ("sp-w01-eng-clk", 2, 2, "Class B (hang)", make_eng_clk),
    ("sp-w01-eng-grd", 3, 2, "Class B (decal)", make_eng_grd),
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
    cell_w, cell_h = 340, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 18, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SP01 Steampunk Brassworks - Batch sp01_b01 Steam Boiler, Gears, Tesla Coil & Workbench (4x QA | fable-city.json)",
        fill=(246, 234, 216, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(32, 30, 48, 255),
            outline=(75, 72, 96, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw_px, sh_px = sp.size
        sp4 = sp.resize((sw_px * 4, sh_px * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 280
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 44, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(58, 56, 80, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(84, 82, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(84, 82, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(120, 116, 148, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw_px - 14
        iy = y0 + cell_h - sh_px - 12
        box1 = (ix - 3, iy - 3, ix + sw_px + 2, iy + sh_px + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(42, 40, 62, 255), outline=(120, 116, 148, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sp-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(246, 234, 216, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw_px}x{sh_px}px) | {fcls}", fill=(172, 168, 192, 255))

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

    verify_against_catalog("sp01_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
