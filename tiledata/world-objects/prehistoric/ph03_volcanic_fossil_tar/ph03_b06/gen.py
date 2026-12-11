#!/usr/bin/env python3
"""1-Pass pixel-art generator for PH03 batch ph03_b06.

Slug: ph03_volcanic_fossil_tar / Batch: ph03_b06
Title: 암모나이트·삼엽충·거대 어룡 석회암 화석 벽면/석판 (10)
Palette: harness/object-gen-v2/palettes/prehistoric.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (respecting hang=True and decal=True)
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
# 1. ph-w03-slb-amm (3x3 = 48x48, Class A)
# Standing mossy limestone slab displaying a huge ribbed spiral ammonite fossil.
# ---------------------------------------------------------------------------
def make_slb_amm() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    stn = R["stone"]
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    kur = R["kuro"]
    mos = R["moss"]
    fol = R["foliage"]
    asp = R["asphalt"]
    whi = R["white"]

    # Standing 3/4 Thick Limestone Monolith Stele (x=6..41, y=4..43)
    monolith = [
        (11, 4), (25, 3), (37, 5), (41, 10),
        (41, 40), (37, 43), (10, 43), (6, 40), (6, 9),
    ]
    c.poly(monolith, stn[2])
    # 7px-deep 3/4 Top Weathered Limestone Cap Plane (y=4..10)
    top_cap = [(11, 4), (25, 3), (37, 5), (40, 9), (36, 11), (11, 11), (7, 9)]
    c.poly(top_cap, stn[5])
    c.poly([(11, 4), (25, 3), (29, 7), (25, 10), (11, 10), (7, 8)], crm[5])
    c.hline(10, 37, 11, crm[6])  # crisp 1px front lip
    c.hline(9, 38, 12, stn[1])   # overhang shadow
    # Front elevation face shading (left sunlit, right darker)
    c.rect(7, 13, 13, 41, stn[3])
    c.rect(35, 13, 40, 41, stn[1])
    c.line(9, 18, 14, 21, stn[1])
    c.line(35, 33, 40, 36, kur[2])
    c.poly_outline(monolith, kur[1])

    # Giant Ribbed Logarithmic Spiral Ammonite Relief (cx=23.5, cy=26.5)
    cx, cy = 23.5, 26.5
    # Recessed fossil matrix halo
    c.disk(cx, cy, 12.8, stn[1])
    # Draw coiled spiral tube from outer aperture (theta=0) inward 2.75 turns
    total_steps = 150
    for i in range(total_steps):
        t = i / total_steps
        ang = t * 2.65 * 2.0 * math.pi + 0.3
        rad_c = 10.6 * (1.0 - 0.82 * t)
        tube_r = max(0.7, 3.1 * (1.0 - 0.78 * t))
        sx = cx + rad_c * math.cos(ang)
        sy = cy + rad_c * math.sin(ang)
        c.disk(sx, sy, tube_r + 0.6, wd[1])

    for i in range(total_steps):
        t = i / total_steps
        ang = t * 2.65 * 2.0 * math.pi + 0.3
        rad_c = 10.6 * (1.0 - 0.82 * t)
        tube_r = max(0.6, 2.9 * (1.0 - 0.78 * t))
        sx = cx + rad_c * math.cos(ang)
        sy = cy + rad_c * math.sin(ang)
        is_rib_groove = (i % 7 == 0)
        if is_rib_groove:
            c.disk(sx, sy, tube_r, stw[1])
        else:
            c.disk(sx + 0.25, sy + 0.25, tube_r, stw[3])
            c.disk(sx - 0.25, sy - 0.25, max(0.45, tube_r * 0.72), crm[5])
            if i % 7 in (2, 3) and tube_r > 1.3:
                c.px(int(round(sx - 0.5)), int(round(sy - 0.5)), crm[6])

    # Central umbilicus swirl highlight & bright outer whorl glints (AFTER outline)
    c.px(23, 26, wd[1])
    c.px(24, 26, crm[6])
    for hx, hy in [(15, 19), (19, 16), (25, 15), (30, 17), (13, 25)]:
        c.px(hx, hy, whi[6])

    # Mossy base boulders & lush prehistoric moss draping upper slab shoulder
    for bx, bw in [(9, 4), (17, 3), (32, 4), (38, 4)]:
        c.ellipse(bx, 42.5, bw, 2.2, stn[3])
        c.ellipse_ring(bx, 42.5, bw, 2.2, kur[1], steps=24)
    for mx, my in [(10, 6), (13, 11), (36, 9), (9, 42), (16, 43), (33, 43), (39, 41)]:
        c.moss_tuft(mx, my, mos)
    c.px(11, 5, fol[5])
    c.px(35, 8, fol[4])

    c.shadow_under(24.5, 44.0, 19.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 2. ph-w03-slb-trl (3x2 = 48x32, Class B)
# Flat dark shale slab studded with three finely ridged prehistoric trilobites.
# ---------------------------------------------------------------------------
def make_slb_trl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    ibu = R["ibushi"]
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Broad 3/4 Dark Fissile Shale Outcrop Slab (x=3..44, y=4..28)
    shale_bot = [
        (7, 7), (22, 4), (38, 5), (44, 11), (44, 23),
        (38, 28), (18, 28), (5, 25), (3, 15),
    ]
    shale_top = [
        (8, 6), (22, 4), (38, 5), (43, 10),
        (41, 20), (35, 23), (16, 23), (5, 20), (4, 12),
    ]
    c.poly(shale_bot, kur[1])
    # Layered fissile shale front elevation (y=21..27)
    c.hline(7, 39, 24, kur[2])
    c.hline(10, 36, 26, kur[0])
    c.poly(shale_top, kur[3])
    c.poly([(9, 6), (23, 5), (36, 6), (39, 13), (28, 19), (11, 18), (6, 12)], ibu[2])
    c.hline(7, 38, 22, kur[5])  # 1px front shale lip
    c.poly_outline(shale_bot, kur[0])

    def draw_trilobite(cx: int, cy: int, scale: int, facing_up_left: bool = True) -> None:
        # scale=2 (large 13x10) or scale=1 (compact 9x7)
        rx = 5 if scale == 2 else 4
        ry = 6 if scale == 2 else 4
        c.ellipse(cx + 0.5, cy + 0.5, rx + 0.8, ry + 0.8, kur[0])
        # Cephalon (crescent head shield at top)
        hy = cy - ry + 2
        c.ellipse(cx, hy, rx, 2.3, stw[3])
        c.hline(cx - rx + 1, cx + rx - 1, hy - 1, crm[5])
        # Genal cheek spines & crescent compound eyes
        c.vline(cx - rx, hy, hy + 3, stw[2])
        c.vline(cx + rx, hy, hy + 3, stw[1])
        c.px(cx - 2, hy, wd[0])
        c.px(cx + 2, hy, wd[0])
        c.px(cx, hy - 1, crm[6])  # glabella dome
        # Three-lobed segmented thorax (axial central lobe + left/right pleural ribs)
        n_rows = 5 if scale == 2 else 3
        for r_i in range(n_rows):
            ty = hy + 2 + r_i
            w_row = rx - (1 if r_i >= n_rows - 1 else 0)
            c.hline(cx - w_row, cx + w_row, ty, stw[3] if r_i % 2 == 0 else stw[2])
            # Axial lobe separation grooves
            c.px(cx - 2, ty, wd[1])
            c.px(cx + 2, ty, wd[1])
            # Central axial highlight & left sunlit pleura
            c.px(cx, ty, crm[5] if r_i % 2 == 0 else stw[4])
            c.px(cx - w_row + 1, ty, crm[4])
        # Pygidium (rounded tail shield)
        py = hy + 2 + n_rows
        c.hline(cx - rx + 2, cx + rx - 2, py, stw[3])
        c.hline(cx - rx + 3, cx + rx - 3, py + 1, stw[2])
        if facing_up_left:
            c.px(cx - 1, hy - 1, whi[6])

    draw_trilobite(15, 13, 2, True)
    draw_trilobite(32, 10, 1, True)
    draw_trilobite(30, 18, 1, False)

    c.moss_tuft(7, 23, mos)
    c.moss_tuft(40, 22, mos)
    c.shadow_under(24.5, 27.5, 20.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 3. ph-w03-slb-fsh (3x2 = 48x32, Class B)
# Split pale sedimentary slab preserving a complete ribbed prehistoric fish skeleton.
# ---------------------------------------------------------------------------
def make_slb_fsh() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    crm = R["cream"]
    kin = R["kinari"]
    stw = R["straw"]
    wd = R["wood"]
    cha = R["cha"]
    stn = R["stone"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Split Green-River Pale Marlstone Sedimentary Block (x=4..44, y=4..28)
    slab_bot = [
        (9, 5), (27, 4), (41, 6), (44, 12), (43, 24),
        (36, 28), (13, 28), (5, 24), (4, 12),
    ]
    slab_top = [
        (9, 5), (27, 4), (41, 6), (43, 11),
        (41, 20), (35, 22), (13, 22), (5, 19), (5, 11),
    ]
    c.poly(slab_bot, stw[1])
    # Sedimentary bedding strata on front 6px cliff face (y=22..27)
    c.hline(7, 40, 24, crm[2])
    c.hline(9, 38, 25, stw[2])
    c.hline(11, 36, 27, stw[0])
    c.poly(slab_top, crm[4])
    c.poly([(10, 6), (28, 5), (39, 7), (39, 18), (13, 19), (7, 15)], kin[4])
    c.hline(10, 38, 21, crm[6])  # crisp 1px front lip
    c.poly_outline(slab_bot, wd[1])

    # Carbonized Brown-Ochre Prehistoric Bony Fish Fossil (Knightia, x=9..40, y=7..19)
    # Faint mineral body stain halo on limestone
    c.ellipse(22.5, 13.5, 10.5, 4.0, crm[3])
    # Skull & operculum plates (x=10..16, y=10..16)
    c.poly([(10, 13), (13, 10), (16, 10), (16, 16), (12, 16)], cha[3])
    c.line(10, 13, 15, 10, cha[1])
    c.line(10, 14, 14, 16, wd[1])   # upturned lower jaw
    c.px(12, 12, wd[0])              # dark fossil eye orbit
    c.vline(15, 11, 15, wd[2])       # gill operculum groove

    # Articulated Vertebral Backbone (x=16..34, y=13)
    for vx in range(16, 35):
        vy = 13 if vx < 29 else 14
        c.px(vx, vy, wd[1] if vx % 2 == 0 else cha[2])

    # Fine Herringbone Dorsal & Ventral Ribs (x=17..31)
    for rx in range(17, 31, 2):
        span = 4 if 19 <= rx <= 26 else 3
        c.line(rx, 12, rx + 2, 13 - span, cha[2])
        c.line(rx, 14, rx + 2, 13 + span, cha[2])

    # Spiked Dorsal Fin, Ventral Fins, and Deeply Forked Caudal Tail Fin (x=34..40)
    c.line(22, 9, 25, 7, cha[3])
    c.line(24, 9, 27, 8, cha[2])
    c.line(17, 16, 20, 19, cha[3])   # pectoral fin
    c.line(26, 16, 29, 18, cha[3])   # anal fin
    # Forked tail rays
    for ty_end in (9, 10, 11, 16, 17, 18):
        c.line(34, 14, 39, ty_end, cha[2] if ty_end in (9, 18) else cha[4])
    c.px(11, 12, whi[6])
    c.moss_tuft(8, 25, mos)

    c.shadow_under(24.5, 27.5, 20.0, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 4. ph-w03-slb-frn (2x2 = 32x32, Class B)
# Dark slate stone imprinted with delicate pale prehistoric fern frond impressions.
# ---------------------------------------------------------------------------
def make_slb_frn() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    kur = R["kuro"]
    kaw = R["kawara"]
    crm = R["cream"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # 3/4 Split Carboniferous Coal-Slate Boulder (x=3..28, y=4..28)
    bot = [(7, 5), (21, 4), (28, 9), (28, 23), (22, 28), (8, 28), (3, 23), (3, 10)]
    top = [(7, 5), (21, 4), (27, 9), (26, 19), (21, 22), (8, 22), (4, 18), (4, 10)]
    c.poly(bot, kur[1])
    c.hline(6, 24, 25, kur[2])
    c.poly(top, kur[2])
    c.poly([(8, 6), (20, 5), (25, 10), (24, 18), (19, 20), (8, 20), (5, 15)], kaw[1])
    c.hline(8, 22, 22, kur[5])
    c.poly_outline(bot, kur[0])

    # Primary Pale Fern Frond Impression arching from bottom-left (9,20) to top-right (21,6)
    c.line(9, 20, 15, 13, crm[4])
    c.line(15, 13, 21, 6, crm[5])
    pinnules = [
        (11, 18, 7, 16), (11, 18, 14, 20),
        (13, 16, 8, 13), (13, 16, 17, 18),
        (15, 14, 10, 10), (15, 14, 19, 15),
        (17, 11, 13, 8), (17, 11, 21, 12),
        (19, 9, 16, 6), (19, 9, 23, 9),
    ]
    for x0, y0, x1, y1 in pinnules:
        c.line(x0, y0, x1, y1, mos[5] if (x0 + y0) % 2 == 0 else crm[5])
    c.px(21, 6, whi[6])

    # Secondary smaller fern leaflet twig on lower-right (x=19..25, y=14..20)
    c.line(20, 20, 24, 15, mos[4])
    c.px(19, 18, mos[5])
    c.px(22, 19, crm[4])
    c.px(21, 16, crm[5])
    c.px(24, 17, mos[5])

    c.shadow_under(16.5, 27.5, 13.0, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 5. ph-w03-slb-ich (4x2 = 64x32, Class B)
# Broad limestone outcrop exposing a long-snouted ichthyosaur fossil in relief.
# ---------------------------------------------------------------------------
def make_slb_ich() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    stn = R["stone"]
    pav = R["pavement"]
    kur = R["kuro"]
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Broad 3/4 Jurassic Blue-Grey Limestone Ledge (x=3..60, y=4..28)
    ledge_bot = [
        (8, 5), (30, 4), (53, 5), (60, 10), (60, 23),
        (53, 28), (32, 28), (10, 28), (3, 23), (3, 11),
    ]
    ledge_top = [
        (8, 5), (30, 4), (53, 5), (59, 10),
        (58, 19), (52, 22), (11, 22), (4, 18), (4, 11),
    ]
    c.poly(ledge_bot, stn[1])
    # Layered limestone cliff front elevation (y=22..27)
    c.hline(7, 55, 24, stn[2])
    c.hline(12, 50, 26, kur[2])
    for vx in (18, 34, 47):
        c.vline(vx, 22, 27, kur[1])
    c.poly(ledge_top, stn[3])
    c.poly([(9, 6), (32, 5), (52, 6), (56, 11), (54, 19), (11, 20), (6, 15)], pav[4])
    c.hline(9, 53, 21, stn[5])  # 1px top lip
    c.poly_outline(ledge_bot, kur[1])

    # Complete Articulated Ichthyosaur Relief Skeleton (x=7..57, y=7..20)
    # 1) Long needle-snouted skull + characteristic bony sclerotic eye ring (x=7..21)
    c.line(7, 13, 19, 10, crm[6])      # upper rostrum
    c.line(7, 14, 19, 15, stw[3])      # lower jaw
    c.poly([(14, 10), (20, 9), (21, 15), (15, 15)], crm[4])
    # Sclerotic bony eye ring!
    c.rect(16, 11, 19, 14, crm[6])
    c.rect(17, 12, 18, 13, kur[0])
    # Tiny needle teeth along beak
    for tx in (9, 11, 13):
        c.px(tx, 13, whi[6])

    # 2) Arched Dorsal Spine + Dense Ribcage + Down-bent Fluke Tail (x=21..56)
    spine = [
        (21, 11), (26, 9), (32, 9), (38, 10),
        (44, 12), (49, 13), (53, 15), (56, 18),
    ]
    for s in range(len(spine) - 1):
        x0, y0 = spine[s]
        x1, y1 = spine[s + 1]
        c.line(x0, y0 + 1, x1, y1 + 1, wd[1])
        c.line(x0, y0, x1, y1, crm[6])
    # Upper fluke lobe of crescent tail fin
    c.line(50, 13, 55, 8, crm[5])
    c.line(51, 13, 56, 9, stw[3])
    # Dorsal fin cartilage trace
    c.poly([(30, 8), (33, 6), (35, 8)], stw[3])

    # Curved ribs inside torso (x=22..41)
    for rx in range(22, 41, 2):
        depth = 7 if 25 <= rx <= 35 else 5
        ry0 = 10 if rx <= 36 else 11
        c.line(rx + 1, ry0 + 1, rx, ry0 + depth, wd[1])
        c.line(rx, ry0 + 1, rx - 1, ry0 + depth, crm[5] if rx % 4 == 0 else stw[4])

    # Multi-digit polygonal fore-flipper & smaller hind-flipper
    c.poly([(21, 16), (25, 16), (23, 21), (19, 20)], wd[1])
    c.line(22, 16, 20, 20, crm[5])
    c.line(24, 16, 22, 20, stw[4])
    c.poly([(38, 15), (41, 15), (40, 19), (37, 19)], wd[1])
    c.line(39, 15, 38, 18, crm[5])

    c.moss_tuft(8, 22, mos)
    c.moss_tuft(43, 26, mos)
    c.moss_tuft(55, 22, mos)
    c.shadow_under(32.0, 27.8, 28.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 6. ph-w03-slb-crn (3x3 = 48x48, Class A, hang=True)
# Vertical pale fossil slab carved with feathery prehistoric crinoid stems.
# ---------------------------------------------------------------------------
def make_slb_crn() -> Canvas:
    c = Canvas(3, 3)  # 48x48 (WALL-MOUNTED SLAB: hang=True, flush wall shadow, no floor puddle)
    crm = R["cream"]
    kin = R["kinari"]
    stw = R["straw"]
    stn = R["stone"]
    wd = R["wood"]
    kur = R["kuro"]
    whi = R["white"]

    # Flush 1px right/bottom wall-mount drop shadow
    slab_pts = [
        (9, 4), (38, 4), (42, 8), (42, 40),
        (38, 44), (9, 44), (5, 40), (5, 8),
    ]
    c.poly([(x + 1, y + 1) for x, y in slab_pts], kur[1])
    c.poly(slab_pts, stw[2])

    # Chiseled 2px top & left stone thickness bevel for wall-hung relief plaque
    c.hline(9, 38, 5, crm[6])
    c.vline(6, 8, 40, crm[5])
    # Recessed fossil matrix bed (x=8..39, y=7..41)
    c.rect(8, 7, 39, 41, stn[2])
    c.rect(9, 8, 38, 40, crm[2])
    c.hline(8, 39, 7, wd[2])     # inner top recess shadow
    c.vline(8, 7, 41, wd[2])     # inner left recess shadow
    c.hline(8, 39, 41, crm[5])   # inner bottom sunlit bevel
    # Carved rock mounting cleats on left/right borders
    for cy_m in (13, 35):
        c.rect(5, cy_m, 7, cy_m + 2, stn[4])
        c.rect(40, cy_m, 42, cy_m + 2, stn[2])
    c.poly_outline(slab_pts, kur[1])

    # Three Intertwined Feathery Prehistoric Crinoid ("Sea Lily") Fossils
    # Root holdfast cluster at bottom of plaque (x=18..30, y=38..40)
    c.hline(19, 29, 39, wd[1])
    c.hline(20, 28, 38, stw[4])

    # Three beaded segmented crinoid stalks (left, center-tall, right)
    stalks = [
        [(22, 38), (19, 33), (16, 28), (15, 22)],
        [(24, 38), (24, 31), (25, 24), (24, 17)],
        [(26, 38), (30, 33), (33, 28), (33, 23)],
    ]
    for s_pts in stalks:
        for i in range(len(s_pts) - 1):
            x0, y0 = s_pts[i]
            x1, y1 = s_pts[i + 1]
            steps = max(abs(x1 - x0), abs(y1 - y0), 1)
            for st in range(steps + 1):
                px_x = int(round(x0 + (x1 - x0) * st / steps))
                px_y = int(round(y0 + (y1 - y0) * st / steps))
                c.px(px_x + 1, px_y, wd[1])
                c.px(px_x, px_y, crm[6] if st % 2 == 0 else stw[3])

    # Three Feathery Crinoid Calyx Crowns with radiating pinnulate arms
    crowns = [
        (15, 21, [(-4, -7), (-2, -8), (1, -8), (4, -6)]),
        (24, 16, [(-5, -7), (-2, -8), (0, -8), (3, -8), (5, -6)]),
        (33, 22, [(-4, -6), (-1, -8), (2, -8), (4, -7)]),
    ]
    for cx_c, cy_c, arms in crowns:
        # Calyx cup
        c.rect(cx_c - 1, cy_c - 1, cx_c + 1, cy_c + 1, crm[5])
        c.px(cx_c + 2, cy_c + 1, wd[1])
        for dx, dy in arms:
            ax1, ay1 = cx_c + dx, cy_c + dy
            c.line(cx_c + 1, cy_c, ax1 + 1, ay1, wd[2])
            c.line(cx_c, cy_c - 1, ax1, ay1, crm[5])
            # Feathery side pinnules along each arm
            mx, my = (cx_c + ax1) // 2, (cy_c + ay1) // 2
            c.px(mx - 1, my, kin[5])
            c.px(mx + 1, my - 1, crm[4])
            c.px(ax1, ay1, whi[6])

    return c


# ---------------------------------------------------------------------------
# 7. ph-w03-slb-drg (2x2 = 32x32, Class B)
# Fine-grained limestone plate preserving giant veined dragonfly wings.
# ---------------------------------------------------------------------------
def make_slb_drg() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    crm = R["cream"]
    yel = R["yellow"]
    stw = R["straw"]
    cha = R["cha"]
    wd = R["wood"]
    asp = R["asphalt"]
    whi = R["white"]

    # Solnhofen Lithographic Fine Cream-Yellow Limestone Plate (x=3..28, y=4..28)
    bot = [(6, 5), (24, 4), (28, 8), (28, 23), (24, 27), (7, 27), (3, 23), (3, 9)]
    top = [(6, 5), (24, 4), (27, 8), (27, 19), (23, 22), (7, 22), (4, 19), (4, 9)]
    c.poly(bot, yel[1])
    c.hline(6, 25, 24, stw[2])
    c.hline(7, 24, 26, yel[0])
    c.poly(top, yel[4])
    c.poly([(7, 6), (23, 5), (26, 9), (25, 18), (22, 21), (8, 21), (5, 17)], crm[5])
    c.hline(7, 23, 22, crm[6])  # crisp 1px front lip
    c.poly_outline(bot, wd[1])

    # Giant Meganeura Dragonfly Fossil (cx=15..16, y=7..20)
    # Compound-eye head, robust thorax, long segmented needle abdomen
    c.rect(15, 7, 16, 8, wd[0])
    c.px(15, 7, cha[4])
    c.rect(15, 9, 16, 12, cha[2])
    c.px(15, 10, cha[5])
    for ay in range(13, 21):
        c.px(15, ay, wd[1] if ay % 2 == 0 else cha[3])
        if ay < 19:
            c.px(16, ay, cha[1])

    # Four Outstretched Veined Amber-Brown Wings (forewings & hindwings)
    # Left forewing & hindwing (x=5..14)
    c.poly([(14, 10), (6, 8), (5, 10), (13, 11)], yel[3])
    c.line(14, 9, 6, 8, cha[3])
    c.line(14, 11, 6, 10, cha[4])
    c.px(8, 9, cha[2])
    c.px(11, 9, whi[6])

    c.poly([(14, 12), (6, 13), (7, 15), (14, 14)], yel[3])
    c.line(14, 12, 6, 13, cha[3])
    c.line(14, 14, 7, 15, cha[4])
    c.px(10, 14, cha[2])

    # Right forewing & hindwing (x=17..26)
    c.poly([(17, 10), (25, 8), (26, 10), (18, 11)], yel[3])
    c.line(17, 9, 25, 8, cha[3])
    c.line(17, 11, 25, 10, cha[4])
    c.px(23, 9, cha[2])
    c.px(20, 9, whi[6])

    c.poly([(17, 12), (25, 13), (24, 15), (17, 14)], yel[3])
    c.line(17, 12, 25, 13, cha[3])
    c.line(17, 14, 24, 15, cha[4])
    c.px(21, 14, cha[2])

    c.shadow_under(16.5, 27.2, 13.0, 2.8, asp[0])
    return c


# ---------------------------------------------------------------------------
# 8. ph-w03-slb-str (3x2 = 48x32, Class B)
# Cluster of banded domed primordial microbial reef mounds near shallow water.
# ---------------------------------------------------------------------------
def make_slb_str() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    tel = R["teal"]
    gls = R["glass"]
    cwh = R["coolwhite"]
    cha = R["cha"]
    stw = R["straw"]
    mos = R["moss"]
    wd = R["wood"]
    asp = R["asphalt"]

    # Shallow Primordial Cyan-Teal Lagoon Pool Base (x=3..45, y=14..29)
    c.ellipse(24.0, 22.5, 20.5, 6.5, tel[0])
    c.ellipse(24.0, 22.0, 19.5, 5.8, tel[1])
    c.ellipse(23.5, 21.5, 16.5, 4.5, tel[2])

    def stromatolite_dome(cx: int, cy: int, rx: int, ry_top: int, h_col: int) -> None:
        # Submerged & emergent banded microbial column
        c.rect(cx - rx + 1, cy, cx + rx - 1, cy + h_col, cha[2])
        for by in range(cy + 1, cy + h_col, 2):
            c.hline(cx - rx + 1, cx + rx - 1, by, stw[2] if by % 4 == 1 else mos[1])
        c.vline(cx - rx, cy - 1, cy + h_col - 1, wd[1])
        c.vline(cx + rx, cy - 1, cy + h_col - 1, wd[1])
        c.hline(cx - rx + 1, cx + rx - 1, cy + h_col, tel[3])  # water ripple collar
        c.hline(cx - rx + 3, cx + rx - 3, cy + h_col + 1, cwh[5])

        # Concentric 3/4 Banded Accretionary Dome Cap
        c.ellipse(cx, cy - 1, rx, ry_top, wd[1])
        c.ellipse(cx, cy - 1, rx - 0.8, ry_top - 0.6, mos[2])
        c.ellipse(cx - 0.3, cy - 1.3, rx - 2.0, max(1.5, ry_top - 1.4), cha[4])
        c.ellipse(cx - 0.5, cy - 1.6, max(1.8, rx - 3.4), max(1.0, ry_top - 2.2), stw[4])
        c.px(cx - 1, cy - 2, stw[5])

    # Back-row & Front-row Stromatolite Domes (painter's order back -> front)
    stromatolite_dome(22, 11, 7, 4, 7)
    stromatolite_dome(35, 14, 6, 4, 7)
    stromatolite_dome(12, 15, 7, 4, 8)
    stromatolite_dome(25, 19, 6, 3, 6)

    # Shimmering lagoon water ripples
    c.hline(8, 12, 26, gls[5])
    c.hline(34, 39, 25, gls[5])
    c.px(19, 27, cwh[5])

    c.shadow_under(24.5, 27.5, 20.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 9. ph-w03-slb-shl (3x2 = 48x32, Class B)
# Long tapering chambered prehistoric nautiloid shell embedded in grey stone.
# ---------------------------------------------------------------------------
def make_slb_shl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    kur = R["kuro"]
    stn = R["stone"]
    crm = R["cream"]
    stw = R["straw"]
    wd = R["wood"]
    mos = R["moss"]
    asp = R["asphalt"]
    whi = R["white"]

    # Sculpted Moroccan Atlas Grey-Black Fossil Limestone Boulder (x=3..45, y=5..28)
    boulder_bot = [
        (10, 6), (29, 4), (42, 7), (45, 13), (44, 23),
        (37, 28), (12, 28), (4, 23), (3, 13),
    ]
    boulder_top = [
        (10, 6), (29, 4), (42, 7), (44, 12),
        (42, 19), (36, 22), (12, 22), (4, 18), (4, 12),
    ]
    c.poly(boulder_bot, kur[1])
    c.hline(8, 39, 24, kur[2])
    c.hline(11, 36, 26, kur[0])
    c.poly(boulder_top, kur[3])
    c.poly([(11, 7), (30, 5), (40, 8), (41, 17), (35, 20), (12, 20), (6, 15)], stn[2])
    c.hline(10, 38, 21, stn[4])
    c.poly_outline(boulder_bot, kur[0])

    # Primary Giant Tapering Conical Orthoceras Nautiloid Shell (x=7..40, y=8..18)
    # Wide living-chamber aperture at left (x=7..11, y=9..17) tapering to sharp apex at right (x=40, y=12)
    cone_pts = [(8, 9), (40, 11), (40, 13), (8, 17)]
    c.poly([(x, y + 1) for x, y in cone_pts], kur[0])
    c.poly(cone_pts, crm[4])
    # Top sunlit conical ridge & bottom shaded curve
    c.line(8, 10, 39, 11, crm[6])
    c.line(8, 16, 39, 13, stw[2])
    # Dark matrix-filled aperture opening on left + central siphuncle canal trace
    c.ellipse(8.0, 13.0, 1.5, 3.6, kur[1])
    c.line(10, 13, 37, 12, stw[3])
    # Curved concave septa chamber sutures dividing the orthocone into 10 chambers!
    for sx in (12, 15, 18, 21, 24, 27, 30, 33, 36):
        t = (sx - 8) / 32.0
        half_h = max(1, int(round(3.6 * (1.0 - 0.75 * t))))
        cy_s = int(round(13.0 - 1.0 * t))
        c.vline(sx, cy_s - half_h, cy_s + half_h, wd[1])
        c.px(sx + 1, cy_s - half_h + 1, whi[6] if sx < 26 else crm[6])

    # Secondary Smaller Companion Orthoceras Shell angled below-right (x=18..34, y=17..20)
    c.poly([(18, 18), (34, 17), (34, 19), (18, 20)], crm[3])
    for sx2 in (21, 24, 27, 30):
        c.vline(sx2, 18, 19, wd[1])
    c.line(19, 18, 33, 17, crm[5])

    c.moss_tuft(7, 22, mos)
    c.moss_tuft(40, 23, mos)
    c.shadow_under(24.5, 27.5, 20.5, 3.0, asp[0])
    return c


# ---------------------------------------------------------------------------
# 10. ph-w03-slb-fpt (3x2 = 48x32, Class B, decal=True)
# Hardened sandstone slab bearing twin sunken fossil dinosaur tracks.
# ---------------------------------------------------------------------------
def make_slb_fpt() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (FLAT FLOOR DECAL: hardened sandstone trackway slab)
    cha = R["cha"]
    aka = R["aka"]
    stw = R["straw"]
    sol = R["soil"]
    wd = R["wood"]
    crm = R["cream"]

    # Flat weathered ochre-terracotta sandstone slab hugging ground (1-2px ragged edge)
    slab = [
        (8, 4), (24, 3), (39, 4), (45, 9), (45, 21),
        (39, 27), (23, 29), (9, 27), (3, 21), (3, 10),
    ]
    c.poly([(x, y + 1) for x, y in slab], cha[1])
    c.poly(slab, cha[4])
    c.poly([(10, 6), (25, 5), (38, 6), (42, 11), (41, 20), (36, 25), (11, 25), (6, 19), (6, 11)], cha[5])
    # Subtle ancient mud-ripple wave striations across sandstone surface
    for ry in (8, 14, 20, 24):
        c.hline(9, 18, ry, aka[5])
        c.hline(27, 38, ry - 1, aka[5])
    c.line(7, 17, 13, 24, cha[3])
    c.line(36, 7, 41, 13, cha[3])
    c.poly_outline(slab, wd[1])

    def sunken_tridactyl_track(hx: int, hy: int) -> None:
        """Draw a deeply sunken 3-toed theropod dinosaur footprint striding top-right."""
        # Sunken heel pad + 3 splayed toes (left, long middle, right)
        toes = [
            (hx - 1, hy - 7),   # inner left toe
            (hx + 5, hy - 8),   # long central 3rd digit
            (hx + 8, hy - 3),   # outer right toe
        ]
        # Bright sunlit bottom-right rim around depression first
        c.disk(hx + 1, hy + 1, 3.2, cha[7])
        for tx, ty in toes:
            c.line(hx + 1, hy + 1, tx + 1, ty + 1, cha[7])
            c.line(hx + 2, hy + 1, tx + 2, ty + 1, crm[5])

        # Deep shaded track depression (top-left inner wall darkest = sunken relief!)
        c.disk(hx, hy, 2.6, cha[1])
        c.disk(hx - 0.5, hy - 0.5, 1.8, sol[0])
        for tx, ty in toes:
            c.line(hx, hy, tx, ty, cha[1])
            c.line(hx - 1, hy, tx - 1, ty, sol[0])
            c.line(hx, hy - 1, tx, ty - 1, sol[0])
            # Sharp claw pit at tip
            c.px(tx + 1, ty - 1, wd[0])

    # Twin striding theropod tracks (left-rear & right-forward)
    sunken_tridactyl_track(14, 20)
    sunken_tridactyl_track(30, 15)

    # Small pebble grit on slab edge
    c.px(23, 24, stw[4])
    c.px(10, 9, stw[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("ph-w03-slb-amm", 3, 3, "Class A", make_slb_amm),
    ("ph-w03-slb-trl", 3, 2, "Class B", make_slb_trl),
    ("ph-w03-slb-fsh", 3, 2, "Class B", make_slb_fsh),
    ("ph-w03-slb-frn", 2, 2, "Class B", make_slb_frn),
    ("ph-w03-slb-ich", 4, 2, "Class B", make_slb_ich),
    ("ph-w03-slb-crn", 3, 3, "Class A (hang)", make_slb_crn),
    ("ph-w03-slb-drg", 2, 2, "Class B", make_slb_drg),
    ("ph-w03-slb-str", 3, 2, "Class B", make_slb_str),
    ("ph-w03-slb-shl", 3, 2, "Class B", make_slb_shl),
    ("ph-w03-slb-fpt", 3, 2, "Class B (decal)", make_slb_fpt),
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
        "PH03 Volcanic, Fossil & Tar - Batch ph03_b06 Ammonite, Trilobite & Marine Fossil Slabs (4x QA | prehistoric.json)",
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
