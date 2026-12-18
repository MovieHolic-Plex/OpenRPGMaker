#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH01 batch ph01_b07.

Slug: ph01_tribal_village_craft / Batch: ph01_b07
Title: 동굴 벽화 제단·적토 안료·주술사 영약·뼈 점술 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left light)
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
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "ph01_b07"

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
    """Crisp pixel-art canvas strictly locked to prehistoric.json RGBA tuples."""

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

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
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

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        col: RGBA,
        steps: int = 96,
    ) -> None:
        for i in range(steps):
            ang = 2.0 * math.pi * i / steps
            x = int(round(cx + rx * math.cos(ang)))
            y = int(round(cy + ry * math.sin(ang)))
            self.px(x, y, col)

    def polygon(self, pts: list[tuple[float, float]], col: RGBA) -> None:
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
                xa = int(math.ceil(xs[k] - 0.5))
                xb = int(math.floor(xs[k + 1] - 0.5))
                if xa <= xb:
                    self.hline(xa, xb, y, col)

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                if self.buf[y, x, 3] == 0:
                    dx = (x - cx) / max(rx, 0.1)
                    dy = (y - cy) / max(ry, 0.1)
                    if dx * dx + dy * dy <= 1.0:
                        self.px(x, y, col)

    def outline_silhouette(self, col: RGBA) -> None:
        """Add 1px exterior silhouette outline only on transparent neighbors (never overwrites interior)."""
        coords: list[tuple[int, int]] = []
        for y in range(self.h):
            for x in range(self.w):
                if self.buf[y, x, 3] == 0:
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        if 0 <= nx < self.w and 0 <= ny < self.h and self.buf[ny, nx, 3] == 255:
                            coords.append((x, y))
                            break
        for x, y in coords:
            self.px(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


def draw_mini_skull(c: Canvas, cx: int, cy: int, facing: int = 0) -> None:
    """Draw a bleached prehistoric animal skull with ochre paint at (cx, cy)."""
    crm = R["cream"]
    ink = R["ink"]
    red = R["red"]
    c.ellipse(cx, cy, 3.3, 2.6, crm[0])
    c.ellipse(cx, cy - 0.3, 2.5, 1.9, crm[5])
    c.px(cx - 1, cy - 1, crm[6])
    # Snout / teeth
    c.rect(cx - 1 + facing, cy + 1, cx + 1 + facing, cy + 2, crm[4])
    c.px(cx - 1 + facing, cy + 3, crm[5])
    c.px(cx + 1 + facing, cy + 3, crm[5])
    # Eye sockets
    c.px(cx - 1, cy, ink[0])
    c.px(cx + 1, cy, ink[0])
    # Red ochre forehead mark
    c.px(cx, cy - 1, red[3])


# ---------------------------------------------------------------------------
# 1. ph-w01-shm-alt (3x2 = 48x32, Class B)
# Wide dark basalt altar lined with painted skulls, smoldering sage, and crystal shards.
# ---------------------------------------------------------------------------
def make_shm_alt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    red = R["red"]
    crm = R["cream"]
    tel = R["teal"]
    gls = R["glass"]
    whi = R["white"]
    mos = R["moss"]
    org = R["orange"]
    cwh = R["coolwhite"]
    strw = R["straw"]

    # Twin heavy basalt support pillars (x=6..16, x=31..41, y=17..29)
    for px0 in (6, 31):
        c.chamfer_rect(px0, 17, px0 + 10, 29, 2, kur[0])
        c.rect(px0 + 1, 18, px0 + 9, 28, asp[2])
        c.vline(px0 + 1, 18, 28, stn[2])  # left lit edge
        c.vline(px0 + 9, 18, 28, kur[1])  # right shade
        # Painted red-ochre clan chevron glyph on front pillar face
        c.px(px0 + 5, 21, red[3])
        c.px(px0 + 4, 22, red[4])
        c.px(px0 + 6, 22, red[3])
        c.px(px0 + 3, 23, red[3])
        c.px(px0 + 7, 23, red[2])
        c.px(px0 + 5, 25, crm[5])

    # Recessed dark hide/stone apron between pillars (x=17..30, y=18..26)
    c.rect(17, 18, 30, 25, kur[0])
    c.rect(18, 19, 29, 24, red[1])
    # Hanging bone & fang fetish tassels under altar center
    for bx in (19, 22, 25, 28):
        c.vline(bx, 20, 25, strw[3])
        c.vline(bx, 24, 27, crm[5])
        c.px(bx, 23, red[4])

    # Massive chiseled dark basalt altar top slab (x=2..45, y=7..18)
    c.chamfer_rect(2, 7, 45, 18, 3, kur[0])
    # 7px deep 3/4 top stone plane (y=8..14)
    c.chamfer_rect(3, 8, 44, 14, 2, asp[3])
    c.chamfer_rect(5, 9, 42, 13, 2, asp[4])
    # Stone fractures & red-ochre ritual circle painted on top surface
    c.hline(5, 16, 8, stn[3])
    c.ellipse_ring(23.5, 11.0, 7.5, 2.2, red[3], steps=48)
    c.px(12, 12, asp[2])
    c.px(35, 10, asp[2])
    # Crisp 1px front bevel lip (y=15) + 2px chiseled slab riser (y=16..17) + overhang shadow (y=18)
    c.hline(4, 43, 15, stn[4])
    c.hline(3, 44, 16, asp[2])
    c.hline(4, 43, 17, kur[1])
    # Ochre hand-dot border along stone riser
    for rx in range(7, 41, 4):
        c.px(rx, 16, red[4])

    # Left & Right offerings on altar top:
    # 1) Horned beast skull on left (cx=10, cy=9)
    c.line(6, 7, 4, 5, crm[4])
    c.line(14, 7, 16, 5, crm[3])
    draw_mini_skull(c, 10, 9, facing=0)

    # 2) Smoldering sage bundle in stone dish at center (cx=23, cy=10)
    c.ellipse(23.5, 11.0, 4.5, 2.0, kur[1])
    c.ellipse(23.5, 10.2, 3.6, 1.5, mos[2])
    c.hline(21, 25, 10, mos[4])
    c.px(22, 10, red[3])  # binding cord

    # 3) Second smaller painted skull + bone dagger (x=31..35)
    draw_mini_skull(c, 32, 10, facing=-1)

    # 4) Cluster of teal-cyan ritual crystal shards on right (x=37..42, y=4..12)
    c.polygon([(38, 12), (37, 6), (39, 4), (40, 12)], tel[2])
    c.vline(38, 5, 11, tel[4])
    c.polygon([(40, 12), (41, 5), (43, 7), (42, 12)], tel[3])
    c.vline(41, 6, 11, tel[5])
    c.polygon([(36, 12), (35, 8), (37, 8), (37, 12)], gls[4])

    # Ground contact shadow
    c.shadow_ellipse(24.5, 29.0, 20.5, 2.5, asp[0])

    # Glowing highlights & smoke wisps drawn AFTER structure
    c.px(25, 10, org[5])
    c.px(24, 9, red[4])
    c.px(24, 7, cwh[4])
    c.px(23, 5, cwh[5])
    c.px(24, 3, whi[6])
    c.px(38, 5, whi[6])
    c.px(41, 6, whi[6])
    c.px(36, 9, gls[6])

    return c


# ---------------------------------------------------------------------------
# 2. ph-w01-shm-pig (2x2 = 32x32, Class B)
# Hollowed stone palettes holding ground red ochre, yellow limonite, and white chalk.
# ---------------------------------------------------------------------------
def make_shm_pig() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    asp = R["asphalt"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    crm = R["cream"]
    whi = R["white"]
    ced = R["cedar"]
    wod = R["wood"]

    # Ground shadow
    c.shadow_ellipse(16.5, 26.5, 13.5, 4.0, asp[0])

    # Heavy flat-topped river sandstone grinding slab (x=2..27, y=8..26)
    c.chamfer_rect(2, 8, 27, 26, 4, kur[0])
    # 12px visible 3/4 stone top surface (y=9..20)
    c.chamfer_rect(3, 9, 26, 20, 3, stn[3])
    c.chamfer_rect(4, 10, 25, 19, 2, stn[4])
    # Sunlit top-left edge bevel
    c.hline(6, 22, 9, stn[5])
    c.vline(3, 12, 18, stn[5])
    # Crisp 1px front rim lip (y=21) + 4px chiseled front rock elevation (y=22..25)
    c.hline(5, 24, 21, stn[5])
    c.hline(4, 25, 22, stn[2])
    c.hline(4, 25, 23, stn[1])
    c.hline(5, 24, 24, asp[1])
    c.hline(6, 23, 25, kur[1])
    # Ochre smears along front stone lip
    c.hline(7, 10, 21, red[4])
    c.hline(15, 17, 21, org[4])

    # Basin 1 (Top-Left): Crimson Red Ochre well (cx=9.5, cy=13.5)
    c.ellipse(9.5, 13.5, 4.2, 2.8, stn[1])
    c.ellipse(9.5, 13.8, 3.4, 2.1, red[2])
    c.ellipse(9.2, 13.6, 2.4, 1.4, red[4])
    c.px(8, 13, red[5])

    # Basin 2 (Top-Right): Golden-Yellow Limonite well (cx=19.5, cy=13.0)
    c.ellipse(19.5, 13.0, 3.8, 2.5, stn[1])
    c.ellipse(19.5, 13.3, 3.0, 1.8, org[3])
    c.ellipse(19.2, 13.1, 2.1, 1.2, org[5])
    c.px(19, 13, yel[5])

    # Basin 3 (Bottom-Center): Pure White Chalk well (cx=14.5, cy=17.8)
    c.ellipse(14.5, 17.8, 3.8, 2.2, stn[1])
    c.ellipse(14.5, 18.0, 3.0, 1.6, crm[4])
    c.ellipse(14.3, 17.9, 2.0, 1.0, whi[6])

    # Small rounded stone muller / pestle sitting on slab corner (x=21..25, y=16..20)
    c.ellipse(23.0, 18.0, 2.4, 2.0, kur[0])
    c.ellipse(23.0, 17.6, 1.7, 1.4, stn[5])
    c.px(22, 17, whi[5])
    c.px(23, 19, org[4])  # pigment dust on bottom of pestle

    # Rawhide-bound bone & bristle cave-painting brushes leaning on right (x=25..30, y=18..28)
    c.line(25, 27, 29, 19, wod[1])
    c.line(24, 27, 28, 19, ced[4])
    c.px(28, 19, red[4])
    c.px(29, 18, red[5])
    c.line(27, 28, 30, 21, crm[4])
    c.px(30, 20, yel[5])

    # Raw red-ochre lump stone beside left base (x=2..6, y=24..28)
    c.ellipse(4.5, 26.0, 2.5, 1.8, red[0])
    c.ellipse(4.5, 25.7, 1.8, 1.2, red[3])
    c.px(4, 25, red[5])

    return c


# ---------------------------------------------------------------------------
# 3. ph-w01-shm-hrb (3x3 = 48x48, Class A)
# Pole frame hung with inverted bundles of wild herbs, dried mushrooms, and roots.
# ---------------------------------------------------------------------------
def make_shm_hrb() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    fol = R["foliage"]
    grn = R["green"]
    mos = R["moss"]
    red = R["red"]
    org = R["orange"]
    crm = R["cream"]
    cha = R["cha"]
    asp = R["asphalt"]

    # Ground contact shadows under 4 posts & central basket
    c.shadow_ellipse(9.5, 42.5, 4.5, 2.0, asp[0])
    c.shadow_ellipse(38.5, 42.5, 4.5, 2.0, asp[0])
    c.shadow_ellipse(13.5, 36.5, 3.5, 1.6, asp[0])
    c.shadow_ellipse(34.5, 36.5, 3.5, 1.6, asp[0])
    c.shadow_ellipse(24.0, 41.5, 9.5, 3.0, asp[0])

    # Back two vertical cedar posts (x=12..14, x=33..35, y=5..36) - darker for 3/4 depth
    for bx in (12, 33):
        c.rect(bx, 5, bx + 2, 36, dw[1])
        c.vline(bx + 1, 6, 35, wod[3])

    # Back horizontal cross-pole (y=6..8, x=10..37)
    c.rect(10, 6, 37, 8, dw[1])
    c.hline(11, 36, 7, wod[4])

    # Back row of hanging dried roots & dark herbs (y=9..23)
    for hx, kind in ((17, "herb"), (23, "root"), (29, "mush")):
        c.vline(hx, 8, 11, strw[2])
        if kind == "herb":
            c.polygon([(hx, 11), (hx - 3, 21), (hx + 3, 21)], fol[1])
            c.vline(hx - 1, 12, 20, fol[3])
            c.vline(hx + 1, 13, 19, mos[2])
        elif kind == "root":
            c.vline(hx, 11, 22, cha[2])
            c.line(hx, 15, hx - 2, 21, cha[3])
            c.line(hx, 16, hx + 2, 22, cha[4])
        else:
            for my in (12, 16, 20):
                c.ellipse(hx, my, 2.2, 1.4, red[1])
                c.hline(hx - 1, hx + 1, my, red[3])

    # Side 3/4 depth rails connecting back posts (y=6) to front posts (y=12)
    c.line(12, 6, 8, 12, dw[1])
    c.line(13, 6, 9, 12, ced[4])
    c.line(14, 7, 10, 12, wod[3])
    c.line(33, 7, 37, 12, wod[3])
    c.line(34, 6, 38, 12, ced[4])
    c.line(35, 6, 39, 12, dw[1])
    # Center longitudinal ridge pole showing 3/4 roof plane (x=23..24, y=6..12)
    c.vline(23, 6, 12, ced[3])
    c.vline(24, 6, 12, wod[2])

    # Small woven reed herb-gathering basket sitting on floor below rack (cx=24, cy=38)
    c.ellipse(24.0, 39.0, 7.5, 3.8, dw[1])
    c.rect(17, 35, 31, 39, strw[1])
    c.hline(18, 30, 36, strw[3])
    c.hline(18, 30, 38, strw[2])
    c.ellipse(24.0, 35.0, 7.2, 2.8, dw[1])
    c.ellipse(24.0, 35.0, 6.2, 2.1, fol[2])
    c.ellipse(23.0, 34.8, 3.5, 1.3, grn[4])
    c.px(26, 35, red[4])
    c.px(25, 34, org[4])

    # Front two tall forked cedar posts (x=7..10, x=37..40, y=10..43) - brighter foreground
    for fx in (7, 37):
        c.rect(fx, 10, fx + 3, 43, dw[0])
        c.vline(fx + 1, 11, 42, ced[4])
        c.vline(fx + 2, 11, 42, ced[2])
        # Stone chock at post foot
        c.ellipse(fx + 1.5, 42.5, 3.0, 1.5, R["stone"][2])
        c.px(fx + 1, 42, R["stone"][4])

    # Front horizontal cross-beam (x=5..42, y=11..14)
    c.rect(5, 11, 42, 14, dw[0])
    c.hline(6, 41, 12, ced[5])  # sunlit top of pole
    c.hline(6, 41, 13, ced[3])
    # Braided straw/vine lashings at corners
    for lx in (7, 37):
        c.rect(lx, 11, lx + 3, 14, strw[3])
        c.px(lx + 1, 12, strw[5])
        c.px(lx + 2, 13, strw[2])

    # Front row of lush inverted wild herb bundles, mushroom garlands & amber roots (y=14..32)
    # Bundle 1 (x=14): Emerald wild sage & mint bouquet
    c.vline(14, 14, 17, strw[4])
    c.hline(13, 15, 17, red[3])
    c.polygon([(14, 17), (10, 28), (18, 28)], fol[0])
    c.polygon([(14, 18), (11, 27), (17, 27)], fol[3])
    c.vline(13, 19, 26, fol[5])
    c.vline(15, 20, 27, grn[3])
    c.px(12, 27, fol[6])
    c.px(14, 28, grn[4])
    c.px(16, 27, red[4])  # tiny dried blossom tips
    c.px(12, 25, red[5])

    # Bundle 2 (x=21): Hanging string of spotted red & cream shaman caps
    c.vline(21, 14, 31, strw[4])
    for my, cap_col, dot_col in ((18, red[3], crm[6]), (23, org[4], crm[5]), (28, red[4], crm[6])):
        c.rect(20, my + 1, 22, my + 3, crm[4])
        c.ellipse(21.0, my, 3.2, 1.8, dw[0])
        c.ellipse(21.0, my - 0.2, 2.4, 1.2, cap_col)
        c.px(20, my - 1, dot_col)
        c.px(22, my, dot_col)

    # Bundle 3 (x=27): Forked golden-ochre ginseng / mandrake roots
    c.vline(27, 14, 17, strw[4])
    c.hline(26, 28, 17, strw[5])
    c.rect(26, 18, 28, 24, dw[0])
    c.vline(27, 18, 25, cha[5])
    c.vline(26, 19, 24, cha[6])
    c.line(26, 24, 24, 30, cha[5])
    c.line(28, 24, 30, 29, cha[4])
    c.line(27, 25, 27, 31, cha[3])

    # Bundle 4 (x=33): Blue-teal spirit-leaf bundle
    c.vline(33, 14, 17, strw[4])
    c.polygon([(33, 17), (30, 27), (36, 27)], fol[0])
    c.polygon([(33, 18), (31, 26), (35, 26)], R["teal"][2])
    c.vline(32, 19, 25, R["teal"][4])
    c.px(32, 26, R["teal"][5])
    c.px(34, 24, R["teal"][3])

    return c


# ---------------------------------------------------------------------------
# 4. ph-w01-shm-bwl (2x2 = 32x32, Class B)
# Woven grass circle holding cracked scapulae oracle bones and charcoal tongs.
# ---------------------------------------------------------------------------
def make_shm_bwl() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    dw = R["darkwood"]
    strw = R["straw"]
    crm = R["cream"]
    red = R["red"]
    org = R["orange"]
    yel = R["yellow"]
    wod = R["wood"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(16.5, 21.0, 14.0, 8.5, asp[0])

    # Thick coiled-grass divination mat/tray with 3px front rim elevation (cx=15.5, cy=17.5)
    c.ellipse(15.5, 19.5, 13.5, 8.5, dw[0])
    c.ellipse(15.5, 19.0, 12.6, 7.6, strw[1])  # front coiled rim wall
    c.ellipse(15.5, 17.0, 13.2, 8.0, dw[0])
    c.ellipse(15.5, 17.0, 12.2, 7.0, strw[3])  # 3/4 top woven grass surface
    c.ellipse_ring(15.5, 17.0, 10.5, 5.8, strw[4], steps=64)
    c.ellipse_ring(15.5, 17.0, 8.5, 4.5, red[2], steps=48)  # woven ochre ring
    c.ellipse(15.5, 17.0, 7.8, 4.0, strw[2])

    # Large cracked deer/bovid scapula oracle bone #1 (x=7..18, y=12..20)
    pts1 = [(7, 15), (10, 12), (17, 13), (18, 17), (12, 20), (8, 18)]
    c.polygon(pts1, crm[1])
    pts1_in = [(8, 15), (10, 13), (16, 14), (17, 17), (12, 19), (9, 17)]
    c.polygon(pts1_in, crm[5])
    c.hline(10, 15, 14, crm[6])
    # Charred divination burn pit & branching oracle cracks!
    c.px(12, 16, dw[0])
    c.px(13, 16, org[3])
    c.line(12, 16, 10, 14, wod[1])
    c.line(13, 16, 15, 15, wod[1])
    c.px(12, 18, wod[1])

    # Second smaller oracle bone piece on right (x=18..24, y=14..19)
    c.polygon([(18, 15), (23, 14), (24, 18), (19, 19)], crm[0])
    c.polygon([(19, 15), (22, 15), (23, 17), (19, 18)], crm[4])
    c.px(21, 16, dw[0])
    c.px(20, 17, wod[1])
    c.px(22, 15, red[3])

    # Wooden Split-Branch Charcoal Tongs gripping a glowing ember (bottom-right across mat)
    c.line(17, 22, 28, 27, dw[0])
    c.line(17, 21, 28, 26, wod[5])
    c.line(19, 19, 29, 24, dw[0])
    c.line(19, 18, 29, 23, wod[4])
    # Rawhide pivot wrap on tongs
    c.rect(24, 23, 25, 25, red[3])

    # Glowing hot charcoal chunk held in tong tips (x=16..18, y=19..21)
    c.rect(16, 19, 18, 21, dw[0])
    c.px(17, 20, org[5])
    c.px(16, 20, red[4])
    c.px(17, 19, yel[5])

    return c


# ---------------------------------------------------------------------------
# 5. ph-w01-shm-inc (2x2 = 32x32, Class B)
# Carved stone basin framed by curved horns releasing pale aromatic smoke wisps.
# ---------------------------------------------------------------------------
def make_shm_inc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    stn = R["stone"]
    asp = R["asphalt"]
    crm = R["cream"]
    strw = R["straw"]
    red = R["red"]
    org = R["orange"]
    mos = R["moss"]
    cwh = R["coolwhite"]
    whi = R["white"]

    # Ground shadow
    c.shadow_ellipse(16.0, 27.5, 12.0, 3.2, asp[0])

    # Sweeping Left & Right Curved Beast Horns cradling the stone basin
    # Left horn curving up from x=9,y=23 out to x=2,y=14 and tip x=4,y=8
    for i in range(16):
        t = i / 15.0
        lx = int(round(9 - 6.5 * math.sin(t * 2.1) + 1.5 * t))
        ly = int(round(23 - 15.0 * t))
        rx_h = int(round(22 + 6.5 * math.sin(t * 2.1) - 1.5 * t))
        rad = max(1.0, 2.4 * (1.0 - 0.65 * t))
        c.ellipse(lx, ly, rad + 0.6, rad + 0.6, kur[0])
        c.ellipse(rx_h, ly, rad + 0.6, rad + 0.6, kur[0])
    for i in range(16):
        t = i / 15.0
        lx = int(round(9 - 6.5 * math.sin(t * 2.1) + 1.5 * t))
        ly = int(round(23 - 15.0 * t))
        rx_h = int(round(22 + 6.5 * math.sin(t * 2.1) - 1.5 * t))
        rad = max(0.7, 1.7 * (1.0 - 0.65 * t))
        col_l = crm[5] if i % 3 != 0 else strw[3]
        col_r = crm[4] if i % 3 != 0 else strw[2]
        c.ellipse(lx, ly, rad, rad, col_l)
        c.ellipse(rx_h, ly, rad, rad, col_r)
    # Crimson leather lashings on horns
    c.rect(4, 15, 6, 16, red[3])
    c.rect(25, 15, 27, 16, red[2])

    # Carved Basalt Censer Basin & Tripod Feet (cx=15.5, y=13..28)
    # Three short stone feet
    for fx in (10, 15, 20):
        c.rect(fx, 25, fx + 2, 28, kur[0])
        c.px(fx + 1, 26, stn[2])
    # Rounded carved stone bowl body (x=8..23, y=14..26)
    c.ellipse(15.5, 21.0, 8.0, 5.5, kur[0])
    c.ellipse(15.5, 20.8, 7.0, 4.6, asp[2])
    c.ellipse(14.5, 20.5, 5.2, 3.6, stn[2])
    # Red-ochre spiral band carved around censer belly
    for gx in range(10, 22, 3):
        c.px(gx, 22, red[4])
        c.px(gx + 1, 23, crm[5])

    # 3/4 Top Elliptical Stone Rim & Smoldering Herb Bed (cy=15.5)
    c.ellipse(15.5, 15.5, 8.2, 3.6, kur[0])
    c.ellipse(15.5, 15.5, 7.2, 2.8, stn[4])
    c.hline(10, 21, 18, stn[5])  # sunlit front rim lip
    c.ellipse(15.5, 15.3, 5.6, 1.9, kur[1])  # inner ash pit
    c.ellipse(15.5, 15.3, 4.3, 1.4, mos[2])  # aromatic herbs
    c.px(13, 15, mos[4])
    c.px(17, 15, mos[3])

    # Glowing embers & delicate curling pale smoke wisps rising from center
    c.px(15, 15, org[5])
    c.px(16, 15, red[4])
    c.px(15, 14, R["yellow"][5])
    smoke_pts = [
        (15, 12, cwh[3]), (16, 11, cwh[4]),
        (14, 10, cwh[4]), (15, 9, cwh[5]),
        (16, 8, cwh[4]), (17, 7, cwh[5]),
        (16, 6, whi[6]), (14, 5, cwh[4]),
        (15, 4, whi[6]), (16, 2, cwh[5]),
    ]
    for sx, sy, scol in smoke_pts:
        c.px(sx, sy, scol)

    return c


# ---------------------------------------------------------------------------
# 6. ph-w01-shm-stf (2x3 = 32x48, Class A)
# Twisted driftwood rack cradling ritual shaman staffs adorned with feathers and quartz.
# ---------------------------------------------------------------------------
def make_shm_stf() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    stn = R["stone"]
    asp = R["asphalt"]
    crm = R["cream"]
    red = R["red"]
    org = R["orange"]
    tel = R["teal"]
    gls = R["glass"]
    whi = R["white"]
    strw = R["straw"]

    # Ground contact shadow
    c.shadow_ellipse(16.5, 43.5, 13.0, 3.2, asp[0])

    # Heavy 3/4 Driftwood & Stone Base Slab (x=4..27, y=36..44)
    c.chamfer_rect(4, 36, 27, 44, 2, dw[0])
    # 5px visible 3/4 top deck (y=37..41)
    c.chamfer_rect(5, 37, 26, 41, 1, ced[3])
    c.hline(6, 25, 37, ced[4])
    # Notched sockets on base deck
    for sx in (9, 16, 22):
        c.rect(sx - 1, 38, sx + 1, 40, dw[1])
    # 1px crisp front lip + 2px front timber face
    c.hline(5, 26, 41, ced[5])
    c.hline(5, 26, 42, wod[3])
    c.hline(5, 26, 43, dw[1])
    # River-stone weights anchoring left/right corners
    c.ellipse(6.5, 42.5, 2.5, 1.6, stn[1])
    c.px(6, 42, stn[4])
    c.ellipse(25.5, 42.5, 2.5, 1.6, stn[1])
    c.px(25, 42, stn[3])

    # Twisted Driftwood Side Uprights & Crossbar Rack (y=19..39)
    for ux in (6, 25):
        c.vline(ux, 20, 39, dw[0])
        c.vline(ux + 1, 20, 39, ced[3])
    c.rect(5, 22, 26, 25, dw[0])
    c.hline(6, 25, 23, ced[4])
    c.hline(6, 25, 24, wod[3])
    c.rect(6, 22, 7, 25, strw[4])
    c.rect(24, 22, 25, 25, strw[3])

    # --- Staff 1 (Left, x=9..10, y=5..39): Glowing Teal Quartz & Feather Staff ---
    c.vline(9, 11, 39, dw[0])
    c.vline(10, 11, 39, ced[4])
    # Forked driftwood claw cradling crystal at top (y=4..12)
    c.line(9, 12, 7, 7, wod[2])
    c.line(10, 12, 12, 7, ced[3])
    c.polygon([(8, 9), (9, 4), (11, 5), (11, 10)], tel[3])
    c.vline(9, 5, 9, tel[5])
    # Hanging red & cream feathers below crystal
    c.vline(7, 10, 15, red[4])
    c.px(7, 15, crm[5])
    c.hline(9, 10, 12, red[3])

    # --- Staff 2 (Center, x=15..16, y=3..39): Horned Skull Shaman Fetish Staff ---
    c.vline(15, 10, 39, dw[0])
    c.vline(16, 10, 39, wod[4])
    # Spiral ochre bands along shaft
    for sy in (16, 20, 28, 33):
        c.hline(15, 16, sy, red[4])
    # Horned beast skull crown (cx=16, cy=7)
    c.line(13, 6, 11, 3, crm[4])
    c.line(19, 6, 21, 3, crm[3])
    draw_mini_skull(c, 16, 7, facing=0)
    # Hanging bone chimes under skull
    c.vline(13, 10, 14, crm[5])
    c.vline(18, 10, 13, crm[4])

    # --- Staff 3 (Right, x=22..23, y=7..39): Sun-Amber & Eagle-Plume Staff ---
    c.vline(22, 12, 39, dw[0])
    c.vline(23, 12, 39, ced[5])
    # Golden amber sphere & splayed crimson/orange feather crown (cx=22.5, cy=9)
    c.line(22, 9, 19, 6, red[3])
    c.line(23, 9, 26, 6, red[4])
    c.line(22, 8, 22, 4, org[4])
    c.ellipse(22.5, 10.0, 2.3, 2.0, dw[0])
    c.ellipse(22.5, 10.0, 1.6, 1.4, org[4])

    # Glowing crystal & amber highlights last
    c.px(9, 5, whi[6])
    c.px(10, 7, gls[6])
    c.px(22, 9, R["yellow"][5])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w01-shm-pot (2x2 = 32x32, Class B)
# Glowing emerald herbal brew simmering inside a tripod clay pot over blue-hot embers.
# ---------------------------------------------------------------------------
def make_shm_pot() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    rof = R["rooftile"]
    aka = R["aka"]
    dw = R["darkwood"]
    fol = R["foliage"]
    grn = R["green"]
    tel = R["teal"]
    gls = R["glass"]
    blu = R["blue"]
    whi = R["white"]
    ced = R["cedar"]

    # Ground ash circle & shadow
    c.shadow_ellipse(16.0, 26.0, 13.0, 4.8, asp[0])
    c.ellipse(16.0, 25.5, 11.5, 4.0, asp[1])

    # Ring of river cobble hearth stones + blue-hot spirit embers (y=22..29)
    back_stones = [(8, 23), (12, 22), (20, 22), (24, 23)]
    for sx, sy in back_stones:
        c.ellipse(sx, sy, 2.5, 1.6, kur[0])
        c.ellipse(sx, sy - 0.2, 1.8, 1.1, stn[3])
    # Mystical blue-cyan hot ember bed in center
    c.ellipse(16.0, 25.2, 7.5, 2.4, blu[1])
    c.ellipse(16.0, 25.2, 5.5, 1.7, blu[3])

    # Three stout terracotta tripod legs (left x=8..10, center-front x=15..17, right x=21..23)
    c.polygon([(9, 19), (7, 26), (10, 26), (11, 20)], dw[0])
    c.line(8, 25, 10, 20, aka[4])
    c.polygon([(22, 19), (24, 26), (21, 26), (20, 20)], dw[0])
    c.line(22, 25, 21, 20, aka[2])

    # Plump Terracotta Cauldron Belly (cx=15.5, cy=16.5, rx=9.5, ry=6.5)
    c.ellipse(15.5, 16.5, 9.5, 6.5, dw[0])
    c.ellipse(15.5, 16.4, 8.5, 5.6, aka[3])
    c.ellipse(13.8, 16.0, 6.2, 4.5, rof[4])  # warm sunlit left clay swell
    c.ellipse(12.2, 15.2, 3.2, 2.5, rof[5])
    # Prehistoric comb-pattern (빗살무늬) zigzag incisions around pot belly
    for zx in range(9, 23, 2):
        zy = 17 if (zx // 2) % 2 == 0 else 18
        c.px(zx, zy, aka[1])
        c.px(zx, zy + 2, aka[2])

    # Front center tripod leg overlapping pot bottom + front hearth stones
    c.rect(14, 21, 17, 27, dw[0])
    c.rect(15, 22, 16, 26, aka[4])
    for sx, sy in ((6, 26), (11, 28), (20, 28), (25, 26)):
        c.ellipse(sx, sy, 2.6, 1.7, kur[0])
        c.ellipse(sx, sy - 0.3, 1.9, 1.1, stn[3])
        c.px(sx - 1, sy - 1, stn[4])

    # Wide 3/4 Terracotta Collar Rim & Simmering Emerald Brew (cy=10.5)
    c.ellipse(15.5, 10.5, 8.8, 3.8, dw[0])
    c.ellipse(15.5, 10.5, 7.8, 3.0, rof[4])
    c.hline(10, 21, 13, rof[5])  # crisp sunlit front clay rim
    # Bubbling emerald potion surface inside mouth
    c.ellipse(15.5, 10.4, 6.5, 2.1, fol[2])
    c.ellipse(15.5, 10.4, 5.2, 1.6, fol[4])
    c.ellipse(14.8, 10.3, 3.5, 1.1, fol[5])

    # Wooden stirring ladle resting diagonally in brew (x=18..26, y=4..10)
    c.line(18, 10, 25, 4, dw[0])
    c.line(18, 9, 24, 4, ced[5])

    # Glowing blue-hot embers & emerald potion bubbles/vapor AFTER outlines
    c.px(12, 25, gls[5])
    c.px(13, 26, whi[6])
    c.px(18, 25, gls[6])
    c.px(19, 24, tel[5])
    c.px(13, 10, fol[6])
    c.px(16, 10, whi[6])
    c.px(15, 7, fol[6])
    c.px(14, 5, tel[5])
    c.px(16, 3, grn[5])

    return c


# ---------------------------------------------------------------------------
# 8. ph-w01-shm-wll (3x3 = 48x48, Class A, hang=True)
# Upright limestone slab painted with ancient ochre handprints and running bison.
# ---------------------------------------------------------------------------
def make_shm_wll() -> Canvas:
    c = Canvas(3, 3)  # 48x48 (wall-mounted slab: hang=True)
    kur = R["kuro"]
    asp = R["asphalt"]
    crm = R["cream"]
    kin = R["kinari"]
    strw = R["straw"]
    red = R["red"]
    rof = R["rooftile"]
    org = R["orange"]
    dw = R["darkwood"]
    wod = R["wood"]

    # Subtle wall drop shadow behind mounted limestone tablet
    c.chamfer_rect(6, 6, 44, 45, 4, asp[0])

    # Irregular chiseled natural limestone slab silhouette (x=4..42, y=3..43)
    slab_pts = [
        (8, 3), (22, 2), (37, 3), (42, 7),
        (43, 21), (41, 38), (37, 43),
        (10, 43), (5, 39), (4, 22), (5, 7),
    ]
    c.polygon(slab_pts, crm[0])

    # 3/4 Top Chiseled Rock Thickness Bevel (3-4px visible top ledge y=3..6)
    top_ledge = [(8, 4), (22, 3), (37, 4), (41, 7), (6, 7)]
    c.polygon(top_ledge, crm[5])
    c.hline(10, 35, 4, crm[6])
    c.hline(7, 40, 7, crm[3])  # front edge of top bevel

    # Warm limestone rock front face (y=8..42)
    face_pts = [
        (6, 8), (41, 8), (42, 21), (40, 37),
        (36, 42), (11, 42), (6, 38), (5, 22),
    ]
    c.polygon(face_pts, crm[3])
    # Natural sedimentary rock mottling & subtle cracks
    c.ellipse(19.0, 22.0, 12.0, 10.0, crm[4])
    c.ellipse(29.0, 26.0, 9.0, 8.0, kin[3])
    c.line(8, 13, 13, 15, crm[2])
    c.line(34, 35, 39, 33, crm[1])
    c.line(12, 39, 16, 37, crm[2])

    # Top Bone Pegs & Braided Vine Wall-Hanging Loops (x=11, x=35, y=2..9)
    for px0 in (11, 35):
        c.rect(px0 - 1, 5, px0 + 1, 9, dw[1])
        c.vline(px0, 2, 8, strw[3])
        c.px(px0, 6, crm[6])  # carved bone wall peg head

    # --- Lascaux / Altamira Cave Painting: Galloping Prehistoric Bison (center, x=13..34, y=17..35) ---
    # Charcoal & dark-ochre contour + rich red-ochre / sienna fill
    # Massive shoulder hump & body
    c.ellipse(22.5, 24.5, 5.8, 4.2, red[2])
    c.ellipse(27.5, 25.5, 4.8, 3.3, rof[3])
    c.ellipse(23.0, 24.0, 4.2, 2.8, red[3])
    c.ellipse(26.5, 25.0, 3.2, 2.2, org[3])
    # Shaggy bison head & beard (facing left, x=14..19, y=22..28)
    c.ellipse(16.8, 25.0, 2.8, 2.6, dw[1])
    c.ellipse(17.0, 24.8, 2.0, 1.8, red[1])
    c.vline(16, 27, 29, dw[1])  # beard
    # Sweeping pale-chalk & charcoal horns
    c.line(16, 23, 14, 20, crm[6])
    c.line(18, 23, 17, 20, dw[1])
    c.px(16, 24, crm[6])  # eye dot
    # Charcoal dorsal spine outline (classic cave art stroke)
    c.line(17, 22, 22, 20, dw[1])
    c.line(22, 20, 31, 23, dw[1])
    # Galloping legs & flying tail
    c.line(18, 28, 15, 33, dw[1])
    c.line(21, 28, 19, 34, red[1])
    c.line(28, 28, 30, 34, dw[1])
    c.line(30, 28, 33, 33, red[1])
    c.line(32, 24, 35, 21, dw[1])
    # Painted diagonal hunter spears flying toward bison
    c.line(33, 16, 27, 21, wod[1])
    c.px(27, 21, red[4])
    c.line(36, 19, 30, 23, wod[1])

    # --- Three Stenciled Prehistoric Ochre Handprints ---
    # Handprint 1 (Top-Left, x=10..14, y=10..16): Stenciled red-ochre halo with pale palm!
    c.ellipse(12.0, 13.5, 3.2, 3.0, red[3])
    c.rect(11, 13, 13, 15, crm[5])
    for fx, fy in ((10, 11), (11, 10), (12, 10), (13, 10), (14, 12)):
        c.vline(fx, fy, 12, crm[5])

    # Handprint 2 (Top-Center, x=23..27, y=10..15): Solid crimson-ochre palm print
    c.rect(24, 13, 26, 15, red[3])
    for fx, fy in ((23, 12), (24, 10), (25, 10), (26, 10), (27, 11)):
        c.vline(fx, fy, 12, red[4])

    # Handprint 3 (Bottom-Left, x=9..13, y=34..39): Warm amber-ochre palm print
    c.rect(10, 37, 12, 39, org[3])
    for fx, fy in ((9, 36), (10, 34), (11, 34), (12, 34), (13, 35)):
        c.vline(fx, fy, 36, org[4])

    # Spiral sun glyph at top-right (cx=35, cy=12)
    c.ellipse_ring(35.0, 12.0, 2.5, 2.5, red[3], steps=24)
    c.px(35, 12, org[4])

    return c


# ---------------------------------------------------------------------------
# 9. ph-w01-shm-tnt (3x2 = 48x32, Class B)
# Two-tier branch shelf stocked with clay vials, amber resin lumps, and feather fans.
# ---------------------------------------------------------------------------
def make_shm_tnt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    dw = R["darkwood"]
    wod = R["wood"]
    ced = R["cedar"]
    strw = R["straw"]
    rof = R["rooftile"]
    aka = R["aka"]
    org = R["orange"]
    yel = R["yellow"]
    tel = R["teal"]
    red = R["red"]
    crm = R["cream"]
    fol = R["foliage"]
    asp = R["asphalt"]

    # Ground contact shadow
    c.shadow_ellipse(24.5, 29.0, 20.5, 2.4, asp[0])

    # Back 2 vertical cedar posts (x=7..8, x=39..40, y=3..26)
    for bx in (7, 39):
        c.rect(bx, 3, bx + 1, 26, dw[1])
        c.vline(bx + 1, 4, 25, wod[3])

    # --- Lower Tier 3/4 Bark-Plank Shelf (x=5..42, y=17..23) ---
    c.chamfer_rect(5, 17, 42, 23, 1, dw[0])
    c.rect(6, 18, 41, 21, ced[3])   # 4px visible 3/4 shelf top surface
    c.hline(6, 41, 21, ced[4])      # crisp front shelf lip
    c.hline(6, 41, 22, wod[2])      # shelf front edge thickness

    # Items stocked on Lower Shelf (y=13..20):
    # 1) Glowing golden amber resin lumps in bark dish (x=10..17)
    c.ellipse(13.5, 19.5, 4.0, 1.5, dw[1])
    c.ellipse(12.5, 18.2, 2.0, 1.6, org[3])
    c.px(12, 17, org[5])
    c.px(13, 18, yel[5])
    c.ellipse(15.2, 18.5, 1.8, 1.4, org[4])
    c.px(15, 18, yel[5])
    # 2) Coiled hide medicine pouch & bone mortar (x=20..27)
    c.ellipse(23.5, 18.5, 3.2, 2.2, dw[0])
    c.ellipse(23.5, 18.2, 2.4, 1.6, crm[4])
    c.hline(22, 25, 18, red[3])
    # 3) Splayed crimson & ivory shaman feather fan (x=30..37, y=13..20)
    for ang_dx, col_f in ((-3, red[3]), (-1, crm[5]), (1, red[4]), (3, org[4])):
        c.line(33, 20, 33 + ang_dx, 14, col_f)
    c.rect(32, 19, 34, 20, wod[4])

    # --- Upper Tier 3/4 Bark-Plank Shelf (x=5..42, y=6..12) ---
    c.chamfer_rect(5, 6, 42, 12, 1, dw[0])
    c.rect(6, 7, 41, 10, ced[4])    # 4px visible 3/4 top surface
    c.hline(6, 41, 10, ced[5])      # sunlit front lip
    c.hline(6, 41, 11, wod[2])      # front plank edge

    # Items stocked on Upper Shelf (y=1..9):
    # 1) Trio of stoppered terracotta potion vials (x=10..21)
    for vx, vcol, cork in ((11, rof[4], tel[4]), (15, aka[4], yel[4]), (19, tel[3], red[4])):
        c.ellipse(vx + 0.5, 7.5, 2.2, 2.2, dw[0])
        c.ellipse(vx + 0.5, 7.5, 1.5, 1.6, vcol)
        c.rect(vx, 4, vx + 1, 5, crm[4])
        c.hline(vx, vx + 1, 3, cork)
    # 2) Carved bone jar with emerald salve (x=24..28)
    c.rect(24, 4, 28, 9, dw[0])
    c.rect(25, 5, 27, 8, crm[5])
    c.hline(25, 27, 4, fol[5])
    c.px(26, 7, red[3])
    # 3) Dried herb bundle & amber nodule on right (x=31..37)
    c.ellipse(33.5, 7.8, 3.0, 1.6, fol[2])
    c.hline(32, 35, 7, fol[4])
    c.px(33, 8, red[4])

    # Foreground Left & Right Vertical Cedar Posts + Rawhide Lashings (x=4..6, x=41..43, y=5..29)
    for fx in (4, 41):
        c.rect(fx, 5, fx + 2, 29, dw[0])
        c.vline(fx + 1, 6, 28, ced[5])
        for ly in (10, 21):
            c.rect(fx, ly, fx + 2, ly + 2, strw[4])
            c.px(fx + 1, ly + 1, strw[5])

    return c


# ---------------------------------------------------------------------------
# 10. ph-w01-shm-crs (2x2 = 32x32, Class B)
# Mossy stone pedestal cradling a glowing teal-white natural quartz crystal cluster.
# ---------------------------------------------------------------------------
def make_shm_crs() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    asp = R["asphalt"]
    stn = R["stone"]
    mos = R["moss"]
    fol = R["foliage"]
    tel = R["teal"]
    gls = R["glass"]
    whi = R["white"]
    red = R["red"]

    # Ground contact shadow
    c.shadow_ellipse(16.5, 28.0, 12.5, 3.2, asp[0])

    # Stepped Carved Basalt Pedestal Base (x=4..27, y=22..29)
    c.chamfer_rect(4, 22, 27, 29, 3, kur[0])
    c.chamfer_rect(5, 23, 26, 26, 2, stn[3])
    c.hline(7, 24, 26, stn[4])
    c.hline(6, 25, 27, asp[2])
    c.hline(7, 24, 28, kur[1])

    # Upper Stone Cradle Collar & 3/4 Top Basin (x=6..25, y=15..24)
    c.chamfer_rect(6, 15, 25, 24, 3, kur[0])
    c.chamfer_rect(7, 16, 24, 20, 2, stn[4])  # 5px 3/4 stone collar top
    c.hline(9, 22, 20, stn[5])                # front collar lip
    c.rect(7, 21, 24, 23, stn[2])             # carved front elevation
    # Ochre rune dots on pedestal front
    for rx in (11, 15, 19):
        c.px(rx, 22, red[4])

    # Lush Emerald Cushion Moss draping stone rim (around crystal base)
    for mx, my, mr in ((8, 19, 2.2), (11, 20, 1.8), (21, 19, 2.3), (23, 21, 1.7), (15, 19, 2.5)):
        c.ellipse(mx, my, mr, 1.4, fol[1])
        c.ellipse(mx - 0.3, my - 0.3, mr - 0.6, 1.0, mos[3])
        c.px(int(mx), int(my - 0.5), fol[5])

    # --- Natural Multi-Spire Teal-White Quartz Crystal Cluster (y=2..19) ---
    # Back-left crystal spire
    c.polygon([(8, 18), (6, 11), (8, 8), (11, 10), (12, 18)], tel[0])
    c.polygon([(9, 17), (7, 11), (8, 9), (10, 11), (11, 17)], tel[3])
    c.line(7, 11, 8, 9, tel[5])

    # Back-right crystal spire
    c.polygon([(19, 18), (21, 9), (24, 7), (25, 10), (23, 18)], tel[0])
    c.polygon([(20, 17), (21, 10), (24, 8), (24, 11), (22, 17)], gls[3])
    c.line(21, 10, 24, 8, tel[4])

    # Tallest Central Master Hexagonal Quartz Spire (x=12..19, y=2..19)
    c.polygon([(12, 19), (12, 7), (15, 2), (19, 7), (19, 19)], tel[0])
    # Left sunlit facet (x=13..15)
    c.polygon([(13, 18), (13, 7), (15, 3), (15, 18)], tel[5])
    # Right deeper cyan facet (x=16..18)
    c.polygon([(16, 18), (16, 4), (18, 7), (18, 18)], gls[4])

    # Front-left medium angled crystal shard
    c.polygon([(10, 19), (9, 14), (11, 12), (13, 15), (13, 19)], tel[1])
    c.polygon([(10, 18), (10, 14), (11, 13), (12, 15), (12, 18)], tel[4])

    # Front-right stubby crystal point
    c.polygon([(17, 19), (18, 13), (20, 12), (21, 14), (20, 19)], tel[1])
    c.polygon([(18, 18), (18, 14), (20, 13), (20, 18)], gls[5])

    # Pure crisp glowing specular ridges & apex sparkles drawn LAST
    c.vline(15, 3, 17, whi[6])
    c.line(13, 7, 15, 3, whi[6])
    c.px(14, 6, whi[6])
    c.px(8, 9, whi[6])
    c.px(23, 8, gls[6])
    c.px(11, 13, whi[6])
    c.px(19, 13, whi[6])

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w01-shm-alt", 3, 2, "Class B", make_shm_alt),
    ("ph-w01-shm-pig", 2, 2, "Class B", make_shm_pig),
    ("ph-w01-shm-hrb", 3, 3, "Class A", make_shm_hrb),
    ("ph-w01-shm-bwl", 2, 2, "Class B", make_shm_bwl),
    ("ph-w01-shm-inc", 2, 2, "Class B", make_shm_inc),
    ("ph-w01-shm-stf", 2, 3, "Class A", make_shm_stf),
    ("ph-w01-shm-pot", 2, 2, "Class B", make_shm_pot),
    ("ph-w01-shm-wll", 3, 3, "Class A (hang)", make_shm_wll),
    ("ph-w01-shm-tnt", 3, 2, "Class B", make_shm_tnt),
    ("ph-w01-shm-crs", 2, 2, "Class B", make_shm_crs),
]


def verify_buffer_strict(
    name: str,
    buf: np.ndarray,
    expected_w: int,
    expected_h: int,
    allowed_rgbs: set[tuple[int, int, int]],
) -> None:
    if buf.shape != (expected_h, expected_w, 4):
        raise ValueError(f"{name}: wrong buffer shape {buf.shape}, expected {(expected_h, expected_w, 4)}")
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    if not alphas.issubset({0, 255}):
        raise ValueError(f"{name}: non-binary alpha values {alphas}")
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    if len(opaque) == 0:
        raise ValueError(f"{name}: empty sprite (0 opaque pixels)")
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        if rgb == (0, 0, 0):
            raise ValueError(f"{name}: pure #000000 pixel found")
        if rgb not in allowed_rgbs:
            raise ValueError(f"{name}: off-palette RGB {rgb}")


def verify_against_catalog(generated: list[tuple[str, int, int, str, Path]]) -> None:
    cat = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    batch_spec = cat["batches"][BATCH_KEY]["items"]
    if len(generated) != len(batch_spec):
        raise ValueError(f"Item count mismatch: generated {len(generated)} vs catalog {len(batch_spec)}")
    spec_map = {it["id"]: it for it in batch_spec}
    for item_id, wt, ht, _fcls, png_path in generated:
        if item_id not in spec_map:
            raise ValueError(f"{item_id} missing from catalog {BATCH_KEY}")
        it = spec_map[item_id]
        if wt != it["w"] or ht != it["h"]:
            raise ValueError(f"{item_id}: tile size {wt}x{ht} != catalog {it['w']}x{it['h']}")
        with Image.open(png_path) as im:
            if im.size != (wt * 16, ht * 16):
                raise ValueError(f"{item_id}: PNG size {im.size} != {(wt * 16, ht * 16)}")


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(62, max_sp_h + 18)
    cell_w = max(300, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 22, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "PH01 Tribal Village & Craft - Batch ph01_b07 Cave Mural Altar, Ochre & Shaman Props (4x QA | prehistoric.json)",
        fill=(235, 238, 230, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 33, 41, 255),
            outline=(62, 68, 82, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 48, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 58, 70, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 74, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 74, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(90, 98, 118, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x inset placed strictly in the footer band outside the 4x sprite stage box
        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 46, 56, 255),
            outline=(92, 100, 120, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("ph-w01-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 8
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 242, 246, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(158, 168, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        verify_buffer_strict(item_id, canvas.buf, wt * 16, ht * 16, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        # Re-read PNG from disk to verify saved file integrity
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
