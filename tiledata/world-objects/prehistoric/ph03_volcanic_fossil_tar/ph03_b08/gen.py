#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b08.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b08
Title: 황금 호박 원석 광맥·화산 수정·원시 적철광·부싯돌 노두 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (crystal/amber/mineral highlights drawn AFTER outlining)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "prehistoric.json"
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
            rgb: RGBA = (int(hs[0:2], 16), int(hs[2:4], 16), int(hs[4:6], 16), 255)
            if rgb[:3] == (0, 0, 0):
                raise ValueError(f"Pure black forbidden in palette ramp: {name}")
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

    def disk(self, cx: float, cy: float, r: float, col: RGBA) -> None:
        x_min = max(0, int(math.floor(cx - r - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + r + 1)))
        y_min = max(0, int(math.floor(cy - r - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + r + 1)))
        rr = r * r
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if (x - cx) ** 2 + (y - cy) ** 2 <= rr:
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
            yc = y + 0.01
            xs: list[float] = []
            for i in range(n):
                x1, y1 = pts[i]
                x2, y2 = pts[(i + 1) % n]
                if (y1 <= yc < y2) or (y2 <= yc < y1):
                    t = (yc - y1) / (y2 - y1)
                    xs.append(x1 + t * (x2 - x1))
            xs.sort()
            for j in range(0, len(xs) - 1, 2):
                xa = int(math.ceil(xs[j]))
                xb = int(math.floor(xs[j + 1]))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def poly_outline(self, pts: list[tuple[int, int]], col: RGBA) -> None:
        for i in range(len(pts)):
            p0 = pts[i]
            p1 = pts[(i + 1) % len(pts)]
            self.line(p0[0], p0[1], p1[0], p1[1], col)

    def shadow_under(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.px(x, y, col)

    def moss_tuft(self, cx: int, cy: int, moss_r: list[RGBA]) -> None:
        self.px(cx, cy, moss_r[2])
        self.px(cx - 1, cy, moss_r[3])
        self.px(cx + 1, cy, moss_r[1])
        self.px(cx, cy - 1, moss_r[4])
        self.px(cx - 1, cy - 1, moss_r[5])

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# 1. ph-w03-ore-amb (3x3 = 48x48, Class A)
# Mossy ancient cliff boulder inlaid with huge glowing golden amber chunks.
# ---------------------------------------------------------------------------
def make_ore_amb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    kur = R["kuro"]
    ced = R["cedar"]
    org = R["orange"]
    rft = R["rooftile"]
    cha = R["cha"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]
    whi = R["white"]

    # Massive 3/4 Ancient Mossy Cliff Boulder (x=5..42, y=4..43)
    boulder = [
        (12, 4), (27, 3), (38, 6), (42, 13), (42, 38),
        (36, 43), (11, 43), (5, 38), (5, 13), (8, 7),
    ]
    c.poly(boulder, stn[2])
    # 8px-deep 3/4 mossy rock & fossilized bark-peat top plane (y=4..12)
    c.poly([(12, 4), (27, 3), (38, 6), (40, 11), (34, 13), (12, 13), (7, 10)], stn[4])
    c.poly([(13, 5), (25, 4), (31, 8), (27, 11), (13, 11), (9, 8)], ced[4])
    c.hline(12, 34, 13, stn[5])
    # Shaded right vertical cliff face & dark rock crevices
    c.poly([(33, 13), (41, 13), (41, 38), (35, 42), (32, 35)], stn[1])
    c.line(13, 15, 19, 21, kur[1])
    c.line(28, 25, 35, 33, kur[1])
    c.poly_outline(boulder, kur[1])

    def amber_nodule(cx: int, cy: int, rx: int, ry: int) -> None:
        pts = [
            (cx - rx + 1, cy - ry + 1),
            (cx + 1, cy - ry),
            (cx + rx, cy - 1),
            (cx + rx - 1, cy + ry - 1),
            (cx - 1, cy + ry),
            (cx - rx, cy + 1),
        ]
        # Deep mahogany fossil-resin seat shadow
        c.poly([(x, y + 1) for x, y in pts], org[0])
        c.poly(pts, org[2])
        # Warm glowing honey-amber core
        c.ellipse(cx, cy, max(1.5, rx - 1.2), max(1.5, ry - 1.2), org[4])
        c.ellipse(cx - 0.5, cy - 0.5, max(1.0, rx - 2.2), max(1.0, ry - 2.2), org[5])
        c.poly_outline(pts, cha[1])

    # Three Huge Bulging Golden Amber Nodules + Top Seam Pocket
    amber_nodule(21, 24, 7, 6)    # central giant amber gem
    amber_nodule(33, 17, 5, 4)    # upper-right amber pocket
    amber_nodule(13, 33, 5, 4)    # lower-left amber pocket
    amber_nodule(22, 9, 4, 3)     # top-plane amber outcrop

    # Tiny prehistoric trapped insect silhouette inside main amber gem + radiant glints AFTER outline!
    c.px(21, 24, cha[1])
    c.px(22, 24, org[1])
    c.px(21, 23, org[3])
    for hx, hy in [(18, 21), (19, 20), (20, 20), (31, 15), (11, 31), (20, 8)]:
        c.px(hx, hy, whi[6])
    for gx, gy in [(22, 26), (23, 25), (34, 18), (14, 34)]:
        c.px(gx, gy, rft[6])

    # Lush prehistoric forest moss & loose amber nuggets at cliff foot
    for mx, my in [(11, 6), (16, 12), (35, 10), (9, 40), (28, 42), (38, 40)]:
        c.moss_tuft(mx, my, mos)
    c.px(12, 5, fol[5])
    c.rect(22, 42, 24, 43, org[4])
    c.px(22, 42, whi[6])

    c.shadow_under(24.5, 43.8, 20.0, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-ore-flt (3x2 = 48x32, Class B)
# Dark chert-and-obsidian seam chipped with prehistoric mining marks and loose nodules.
# ---------------------------------------------------------------------------
def make_ore_flt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    crm = R["cream"]
    stn = R["stone"]
    kur = R["kuro"]
    kaw = R["kawara"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]
    whi = R["white"]

    # Pale Chalk-Limestone Country-Rock Outcrop hosting a dark Flint/Obsidian Seam (x=4..44, y=4..28)
    outcrop = [
        (9, 5), (26, 4), (39, 6), (44, 12), (43, 23),
        (36, 27), (12, 27), (4, 23), (4, 11),
    ]
    c.poly(outcrop, stn[3])
    # 3/4 pale chalky cortex top plane (y=4..12)
    c.poly([(9, 5), (26, 4), (39, 6), (41, 11), (35, 13), (11, 13), (6, 10)], crm[5])
    c.hline(10, 36, 13, crm[6])

    # Thick Glossy Blue-Black Chert & Obsidian Seam exposed across front & upper-right (y=10..23)
    seam = [
        (7, 15), (18, 13), (29, 10), (41, 12),
        (41, 21), (32, 23), (17, 22), (7, 20),
    ]
    c.poly(seam, kur[0])
    # Scalloped conchoidal Paleolithic quarry flake scars inside obsidian seam
    for fx, fy, fw in [(11, 17, 4), (19, 16, 5), (28, 15, 5), (36, 16, 4)]:
        c.ellipse(fx, fy, fw, 2.6, kaw[2])
        c.ellipse(fx - 0.5, fy - 0.4, fw - 1.2, 1.6, gls[2])

    c.poly_outline(outcrop, kur[1])

    # Loose quarried chalk-rind flint nodules & chipped obsidian blades at base (y=22..29)
    for nx, ny in [(13, 25), (24, 26), (34, 25)]:
        c.ellipse(nx, ny, 3.4, 2.2, crm[5])
        c.ellipse(nx + 0.4, ny + 0.2, 2.2, 1.4, kur[0])
        c.ellipse_ring(nx, ny, 3.4, 2.2, kur[1], steps=24)

    # Razor-sharp vitreous obsidian & flint fracture glints AFTER outlining!
    for gx, gy in [(10, 16), (18, 15), (27, 14), (35, 15), (13, 25), (24, 26)]:
        c.px(gx, gy, gls[5])
        c.px(gx + 1, gy, cwh[5])
    c.px(27, 13, whi[6])

    c.shadow_under(24.5, 27.5, 20.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-ore-och (3x2 = 48x32, Class B)
# Rust-crimson hematite ochre outcrop streaked with powdery red pigment.
# ---------------------------------------------------------------------------
def make_ore_och() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    red = R["red"]
    mpl = R["maple"]
    aka = R["aka"]
    ibu = R["ibushi"]
    brk = R["brick"]
    kur = R["kuro"]
    asp = R["asphalt"]

    # Powdery red-ochre pigment apron spilled around base (x=3..45, y=20..29)
    c.ellipse(24.0, 24.5, 20.5, 4.5, mpl[1])
    c.ellipse(23.5, 24.0, 17.5, 3.5, red[2])
    c.ellipse(21.0, 24.5, 11.0, 2.2, red[3])

    # Heavy Ironstone & Crimson Hematite Outcrop (x=5..42, y=4..25)
    rock = [
        (11, 5), (24, 4), (36, 6), (42, 12), (41, 22),
        (33, 25), (14, 25), (6, 22), (5, 12),
    ]
    c.poly(rock, ibu[1])
    # 3/4 metallic ironstone top shelf streaked with ochre
    c.poly([(11, 5), (24, 4), (36, 6), (39, 11), (32, 13), (12, 13), (7, 10)], ibu[3])
    c.poly([(14, 6), (25, 5), (31, 9), (25, 12), (14, 11)], aka[4])

    # Botryoidal ("kidney-ore") rounded crimson hematite bands & pigment streaks
    for bx, by, br in [(14, 16, 4.2), (22, 15, 4.8), (30, 16, 4.2), (26, 19, 3.8)]:
        c.disk(bx, by, br, mpl[1])
        c.disk(bx - 0.4, by - 0.4, br - 1.0, red[2])
        c.disk(bx - 0.8, by - 0.8, max(1.0, br - 2.2), red[4])
    # Vertical powdery pigment streaks weeping down front rock face
    for sx in (13, 18, 23, 29, 34):
        c.vline(sx, 14, 24, red[3] if sx % 2 == 1 else mpl[3])

    c.poly_outline(rock, mpl[0])

    # Botryoidal specular hematite sheen & loose pigment chunks AFTER outlining
    for hx, hy in [(13, 14), (20, 13), (21, 13), (29, 14), (16, 26), (31, 26)]:
        c.px(hx, hy, red[5])
    c.px(20, 12, brk[6])

    c.shadow_under(24.5, 27.2, 21.0, 3.2, asp[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-ore-cop (2x2 = 32x32, Class B)
# Heavy weathered boulder veined with raw coppery-orange metal and teal verdigris.
# ---------------------------------------------------------------------------
def make_ore_cop() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stn = R["stone"]
    kur = R["kuro"]
    org = R["orange"]
    flw = R["floorwood"]
    tel = R["teal"]
    fol = R["foliage"]
    asp = R["asphalt"]
    whi = R["white"]

    # Heavy 3/4 Weathered Basalt-Quartz Host Boulder (x=3..28, y=5..27)
    rock = [(8, 5), (21, 4), (27, 9), (28, 21), (23, 27), (9, 27), (4, 22), (4, 10)]
    c.poly(rock, stn[1])
    c.poly([(8, 5), (21, 4), (26, 9), (23, 13), (9, 13), (5, 9)], stn[4])
    c.hline(9, 23, 13, stn[5])
    c.poly([(5, 10), (12, 13), (12, 25), (5, 22)], stn[2])
    c.poly_outline(rock, kur[1])

    # Vivid Malachite-Teal Verdigris Oxidation Halos around copper veins
    vein_path = [(9, 8), (14, 11), (16, 16), (13, 22), (20, 18), (24, 13)]
    for vx, vy in vein_path:
        c.disk(vx, vy, 2.6, tel[2])
        c.disk(vx - 0.3, vy - 0.3, 1.8, tel[4])
    c.px(11, 10, fol[6])
    c.px(21, 19, tel[5])

    # Dendritic Raw Metallic Copper Veins & Nuggets (drawn crisp over verdigris)
    c.line(8, 7, 15, 12, flw[2])
    c.line(15, 12, 17, 17, flw[2])
    c.line(17, 17, 12, 23, flw[2])
    c.line(16, 15, 24, 12, flw[2])
    for nx, ny in [(10, 8), (15, 12), (16, 16), (13, 21), (21, 14)]:
        c.rect(nx - 1, ny - 1, nx + 1, ny + 1, org[3])
        c.px(nx - 1, ny - 1, org[5])

    # Metallic hammered-copper specular glints AFTER outlining!
    for hx, hy in [(10, 7), (15, 11), (16, 15), (21, 13)]:
        c.px(hx, hy, whi[6])

    c.shadow_under(16.5, 27.2, 13.0, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-ore-jad (2x2 = 32x32, Class B)
# Smooth stream-washed boulder revealing lustrous deep-emerald prehistoric jade core.
# ---------------------------------------------------------------------------
def make_ore_jad() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    stw = R["straw"]
    stn = R["stone"]
    fol = R["foliage"]
    lwn = R["lawn"]
    grn = R["green"]
    kur = R["kuro"]
    asp = R["asphalt"]
    whi = R["white"]

    # Smooth Stream-Washed Russet-Tan Cortex River Boulder (x=3..28, y=5..27)
    boulder = [(9, 5), (21, 5), (27, 10), (28, 20), (23, 26), (9, 27), (4, 21), (4, 11)]
    c.poly(boulder, stw[2])
    # Smooth rounded 3/4 river-skin top dome
    c.poly([(9, 5), (21, 5), (25, 10), (20, 14), (8, 14), (5, 10)], stw[4])
    c.ellipse(14.0, 8.5, 5.5, 2.2, stw[5])
    c.poly_outline(boulder, kur[1])

    # Fractured Polished Emerald Jade Window on angled front-right face (x=9..24, y=10..24)
    jade_win = [(11, 10), (21, 9), (24, 15), (22, 23), (13, 24), (9, 18)]
    c.poly(jade_win, fol[1])
    c.poly([(12, 11), (20, 10), (23, 15), (21, 22), (13, 23), (10, 18)], fol[3])
    c.poly([(12, 11), (19, 11), (20, 17), (14, 20), (11, 16)], lwn[4])
    c.ellipse(15.0, 14.5, 3.2, 2.4, grn[4])
    c.poly_outline(jade_win, fol[0])

    # Waxy translucent imperial-jade sheen & stream pebbles AFTER outlining
    c.line(13, 12, 16, 12, fol[6])
    c.px(14, 13, whi[6])
    c.px(13, 12, whi[6])
    c.px(18, 19, fol[5])
    c.rect(6, 26, 8, 27, stn[3])
    c.rect(24, 25, 26, 26, stn[4])

    c.shadow_under(16.5, 27.2, 13.0, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-ore-qtz (2x2 = 32x32, Class B)
# Angular milky-white quartz veins cutting sharply across dark slate rock.
# ---------------------------------------------------------------------------
def make_ore_qtz() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    kaw = R["kawara"]
    cwh = R["coolwhite"]
    whi = R["white"]
    asp = R["asphalt"]

    # Angular 3/4 Dark Blue-Charcoal Slate Rock Cluster (x=3..28, y=5..27)
    slate = [(8, 6), (19, 4), (27, 9), (28, 21), (22, 27), (8, 27), (3, 21), (4, 11)]
    c.poly(slate, kur[1])
    # Angular 3/4 slate top facets
    c.poly([(8, 6), (19, 4), (26, 9), (22, 14), (9, 14), (5, 10)], kur[3])
    c.poly([(9, 6), (18, 5), (19, 11), (10, 12)], kaw[3])
    # Smaller companion slate rock on lower-left
    c.poly([(3, 20), (10, 18), (13, 23), (9, 27), (4, 25)], kur[2])
    c.poly_outline(slate, kur[0])

    # Sharp Angular Milky-White Hydrothermal Quartz Veins cutting across top & front planes
    # Main thick vein band
    vein1 = [(11, 5), (15, 5), (19, 12), (24, 22), (20, 24), (16, 14), (11, 8)]
    c.poly(vein1, cwh[3])
    c.line(12, 6, 17, 13, whi[5])
    c.line(17, 13, 22, 23, whi[5])
    # Cross-cutting secondary quartz vein & small crystal points at crest
    c.line(7, 15, 17, 12, cwh[4])
    c.line(17, 12, 25, 14, cwh[3])
    c.line(7, 16, 17, 13, whi[5])

    # Small bull-quartz crystal points & bright glints AFTER outlining
    c.poly([(13, 5), (15, 2), (17, 5)], whi[5])
    c.line(13, 5, 15, 2, kur[1])
    c.line(17, 5, 15, 2, kur[1])
    for hx, hy in [(15, 3), (14, 7), (17, 13), (12, 14), (21, 21)]:
        c.px(hx, hy, whi[6])

    c.shadow_under(16.5, 27.2, 13.0, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-ore-slt (3x2 = 48x32, Class B)
# Crystalline pinkish-white rock-salt outcrop licked smooth by prehistoric herds.
# ---------------------------------------------------------------------------
def make_ore_slt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pnk = R["pink"]
    brk = R["brick"]
    kin = R["kinari"]
    ear = R["earth"]
    whi = R["white"]
    asp = R["asphalt"]

    # Reddish mineral earth base sprinkled with white halite crystals
    c.ellipse(24.0, 25.0, 20.0, 4.2, ear[0])
    c.ellipse(23.5, 24.2, 17.5, 3.2, ear[2])

    def halite_block(x0: int, y0: int, w: int, h: int, top_d: int) -> None:
        # Orthographic cubic halite crystal shelf (zero trapezoid/iso distortion!)
        c.rect(x0, y0, x0 + w, y0 + top_d, kin[5])                  # flat cubic top face
        c.rect(x0, y0 + top_d + 1, x0 + w // 2, y0 + h, pnk[4])     # sunlit pink halite front-left
        c.rect(x0 + w // 2 + 1, y0 + top_d + 1, x0 + w, y0 + h, brk[4])  # deeper rose halite right
        c.hline(x0, x0 + w, y0 + top_d, whi[6])                     # crisp cubic lip
        c.poly_outline(
            [(x0, y0), (x0 + w, y0), (x0 + w, y0 + h), (x0, y0 + h)],
            brk[1],
        )

    # Stepped cluster of cubic Himalayan pinkish-white rock-salt blocks
    halite_block(7, 9, 12, 15, 4)
    halite_block(29, 10, 11, 14, 4)
    halite_block(16, 4, 15, 21, 5)

    # Smooth Concave Tongue-Licked Hollows worn into lower salt face by prehistoric herds!
    c.ellipse(22.0, 19.5, 4.8, 3.2, pnk[3])
    c.ellipse(22.5, 20.0, 3.6, 2.2, kin[4])
    c.ellipse(12.5, 19.5, 3.2, 2.2, pnk[3])
    c.ellipse(34.5, 19.5, 3.0, 2.0, brk[3])

    # Sparkling translucent halite cleavage glints & spilled salt grains AFTER outlining
    for hx, hy in [(17, 5), (18, 9), (24, 9), (9, 10), (31, 11), (21, 18), (14, 26), (28, 26), (35, 25)]:
        c.px(hx, hy, whi[6])

    c.shadow_under(24.5, 27.2, 20.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-ore-pyt (2x2 = 32x32, Class B)
# Cubic brassy-gold iron pyrite crystals clustered inside dark volcanic basalt.
# ---------------------------------------------------------------------------
def make_ore_pyt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    yel = R["yellow"]
    rft = R["rooftile"]
    stw = R["straw"]
    asp = R["asphalt"]
    whi = R["white"]

    # Dark Vesicular Volcanic Basalt Host Rock (x=3..28, y=9..27)
    basalt = [(5, 14), (12, 10), (22, 10), (28, 15), (27, 24), (21, 27), (9, 27), (4, 23)]
    c.poly(basalt, kur[1])
    c.poly([(6, 14), (12, 11), (21, 11), (25, 15), (16, 18)], kur[2])
    c.poly_outline(basalt, kur[0])

    def pyrite_cube(x0: int, y0: int, w: int, h_front: int, top_d: int) -> None:
        """Crisp orthographic 3/4 metallic brassy-gold pyrite cube."""
        # Top square/rectangular 3/4 plane
        c.rect(x0, y0, x0 + w, y0 + top_d, yel[4])
        # Striated pyrite front face (left sunlit brass, right shaded bronze)
        mid = x0 + (w * 3) // 5
        c.rect(x0, y0 + top_d + 1, mid, y0 + top_d + h_front, rft[5])
        c.rect(mid + 1, y0 + top_d + 1, x0 + w, y0 + top_d + h_front, yel[1])
        # Fine crystal growth striations on top & front
        for sy in range(y0 + 1, y0 + top_d, 2):
            c.hline(x0 + 1, x0 + w - 1, sy, yel[5])
        for vx in range(x0 + 2, mid, 2):
            c.vline(vx, y0 + top_d + 2, y0 + top_d + h_front - 1, yel[3])
        c.hline(x0, x0 + w, y0 + top_d, yel[5])
        c.poly_outline(
            [(x0, y0), (x0 + w, y0), (x0 + w, y0 + top_d + h_front), (x0, y0 + top_d + h_front)],
            yel[0],
        )

    # Interlocking Cluster of 4 Metallic Brassy Pyrite Cubes emerging from basalt
    pyrite_cube(6, 11, 7, 7, 3)
    pyrite_cube(19, 10, 7, 8, 3)
    pyrite_cube(11, 4, 9, 11, 4)
    pyrite_cube(14, 15, 7, 7, 3)

    # Metallic spark glints on cube corners AFTER outlining!
    for hx, hy in [(12, 5), (12, 8), (19, 8), (7, 12), (20, 11), (15, 16), (15, 18)]:
        c.px(hx, hy, whi[6])
    c.px(13, 8, rft[6])
    c.px(8, 24, stw[4])

    c.shadow_under(16.5, 27.2, 13.0, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-ore-geo (3x2 = 48x32, Class B)
# Cracked spherical basalt geode exposing a dazzling hollow of cyan-purple crystals.
# ---------------------------------------------------------------------------
def make_ore_geo() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    nav = R["navy"]
    pnk = R["pink"]
    brk = R["brick"]
    gls = R["glass"]
    tel = R["teal"]
    cwh = R["coolwhite"]
    asp = R["asphalt"]
    whi = R["white"]

    # 1) Main Cracked 3/4 Spherical Basalt Geode Half (x=5..31, y=4..27)
    # Rough pitted dark basalt outer shell dome
    c.ellipse(18.0, 15.5, 13.0, 11.2, kur[0])
    c.ellipse(17.5, 15.0, 12.0, 10.2, kur[2])
    c.ellipse(15.5, 11.5, 8.5, 6.0, stn[2])  # sunlit top-left rough basalt rind
    # Pale banded chalcedony/agate cross-section wall (angled 3/4 cavity face)
    c.ellipse(19.5, 16.5, 10.2, 8.6, cwh[4])
    c.ellipse(19.5, 16.5, 9.2, 7.6, pnk[3])
    # Deep hollow druzy crystal vug interior
    c.ellipse(19.5, 16.5, 8.0, 6.5, nav[0])
    c.ellipse(19.8, 16.8, 6.8, 5.3, pnk[0])

    # Inward-pointing Amethyst-Purple & Glowing Cyan Druzy Crystal Teeth lining cavity!
    for deg in range(0, 360, 26):
        rad = math.radians(deg)
        rx0 = 19.5 + 7.6 * math.cos(rad)
        ry0 = 16.5 + 6.1 * math.sin(rad)
        tx = 19.5 + 4.3 * math.cos(rad)
        ty = 16.5 + 3.3 * math.sin(rad)
        is_cyan = (deg % 52 == 0)
        col_tooth = tel[4] if is_cyan else pnk[3]
        c.line(int(round(rx0)), int(round(ry0)), int(round(tx)), int(round(ty)), col_tooth)
        c.px(int(round(tx)), int(round(ty)), gls[6] if is_cyan else pnk[5])

    # 2) Smaller Split Geode Wedge resting on right foreground (x=30..44, y=15..27)
    wedge = [(31, 19), (37, 15), (44, 18), (43, 25), (35, 27), (30, 24)]
    c.poly(wedge, kur[2])
    c.poly([(32, 19), (37, 16), (42, 18), (39, 22), (33, 22)], cwh[4])
    c.poly([(33, 19), (37, 17), (41, 19), (38, 21), (34, 21)], nav[2])
    c.poly_outline(wedge, kur[0])

    # Dazzling crystal sparkles inside both geode cavities AFTER outlining!
    for hx, hy in [(16, 13), (22, 13), (15, 18), (23, 19), (19, 15), (36, 19), (39, 18)]:
        c.px(hx, hy, whi[6])
    c.px(18, 16, gls[6])
    c.px(21, 17, pnk[5])
    c.px(37, 20, tel[5])

    c.shadow_under(24.5, 27.2, 20.5, 3.2, asp[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-ore-pet (3x2 = 48x32, Class B)
# Fallen prehistoric tree trunk completely petrified into banded ochre, red, and stone.
# ---------------------------------------------------------------------------
def make_ore_pet() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    ced = R["cedar"]
    kur = R["kuro"]
    cha = R["cha"]
    org = R["orange"]
    red = R["red"]
    crm = R["cream"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Fallen 3/4 Petrified Conifer Trunk Cylinder (x=5..43, y=7..26)
    trunk = [
        (10, 9), (39, 7), (43, 11), (43, 20),
        (39, 24), (11, 26), (5, 21), (5, 13),
    ]
    c.poly(trunk, stn[2])
    # Sunlit 3/4 stone-bark upper cylinder surface + longitudinal bark ridges
    c.poly([(10, 9), (39, 7), (42, 11), (40, 15), (12, 17), (7, 12)], ced[4])
    for by_off, col_b in [(0, stn[4]), (2, ced[2]), (5, stn[3]), (8, kur[2]), (11, stn[1])]:
        c.line(13, 10 + by_off, 41, 8 + by_off, col_b)
    # Stone knot & jagged mid-trunk agate fracture window (x=25..34, y=11..20)
    win = [(25, 13), (31, 11), (34, 15), (32, 20), (26, 20)]
    c.poly(win, red[2])
    c.poly([(26, 14), (31, 12), (33, 15), (30, 18), (27, 18)], org[4])
    c.line(27, 15, 31, 14, crm[5])
    c.poly_outline(win, kur[1])
    c.poly_outline(trunk, kur[1])

    # Brilliant Agatized Concentric Tree-Ring Cross-Section on Left-Front End (cx=10.5, cy=17.5)
    c.ellipse(10.5, 17.5, 5.6, 7.6, kur[1])
    c.ellipse(10.5, 17.5, 4.8, 6.8, crm[5])    # pale chalcedony sapwood ring
    c.ellipse(10.5, 17.5, 3.8, 5.5, cha[5])    # golden ochre ring
    c.ellipse(10.5, 17.5, 2.8, 4.1, red[3])    # jasper crimson heartwood ring
    c.ellipse(10.5, 17.5, 1.6, 2.4, org[5])    # glowing amber pith
    c.px(10, 17, red[1])                        # central pith point
    # Radial fossilized wood cracks across agate end-face
    c.line(10, 17, 7, 14, kur[2])
    c.line(10, 17, 14, 20, red[1])

    # Glossy quartz-agate highlights & moss tufts AFTER outlining
    for hx, hy in [(9, 12), (9, 15), (28, 14), (30, 13)]:
        c.px(hx, hy, whi[6])
    c.moss_tuft(20, 25, mos)
    c.moss_tuft(37, 23, mos)

    c.shadow_under(25.0, 26.8, 20.5, 3.2, asp[0])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-ore-amb", 3, 3, "Class A", make_ore_amb),
    ("ph-w03-ore-flt", 3, 2, "Class B", make_ore_flt),
    ("ph-w03-ore-och", 3, 2, "Class B", make_ore_och),
    ("ph-w03-ore-cop", 2, 2, "Class B", make_ore_cop),
    ("ph-w03-ore-jad", 2, 2, "Class B", make_ore_jad),
    ("ph-w03-ore-qtz", 2, 2, "Class B", make_ore_qtz),
    ("ph-w03-ore-slt", 3, 2, "Class B", make_ore_slt),
    ("ph-w03-ore-pyt", 2, 2, "Class B", make_ore_pyt),
    ("ph-w03-ore-geo", 3, 2, "Class B", make_ore_geo),
    ("ph-w03-ore-pet", 3, 2, "Class B", make_ore_pet),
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


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet."""
    cols, rows = 5, 2
    cell_w, cell_h = 336, 368
    stage_box_h = 264
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 22, 32, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b08 Amber, Flint, Hematite, Geode & Ores (4x QA | prehistoric.json)",
        fill=(228, 236, 246, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 34, 46, 255),
            outline=(56, 68, 88, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (stage_box_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 49, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 74, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 74, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(82, 96, 120, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 16
        iy = y0 + cell_h - sh - 14
        if iy - 4 <= stage_y + sp4.height:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(40, 47, 62, 255),
            outline=(86, 100, 126, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(235, 242, 250, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(150, 166, 190, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
