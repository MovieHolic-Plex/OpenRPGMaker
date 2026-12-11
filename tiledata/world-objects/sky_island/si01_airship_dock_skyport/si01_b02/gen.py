#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI01 batch si01_b02.

Slug: si01_airship_dock_skyport / Batch: si01_b02
Title: 비공정 정비 격납고·프로펠러·엔진 코어·황동 공구대 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (top plane + front elevation, top-left sunlit light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "sky-island.json"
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

    def thick_line(self, x0: int, y0: int, x1: int, y1: int, r: int, col: RGBA) -> None:
        steps = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(steps + 1):
            t = i / steps
            cx = x0 + (x1 - x0) * t
            cy = y0 + (y1 - y0) * t
            self.ellipse(cx, cy, r, r, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, col)

    def chamfer_rect(self, x0: int, y0: int, x1: int, y1: int, cut: int, col: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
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
        """1px outer contour on transparent neighbors within bounding box."""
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
# 1. si-w01-eng-prp (3x3 = 48x48, Class A)
# Massive four-blade mahogany-and-brass airship propeller resting upright on a workshop cradle.
# ---------------------------------------------------------------------------
def make_eng_prp() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    br = R["brick"]
    ak = R["aka"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sl = R["steel"]
    kr = R["kuro"]

    # Heavy 3/4 timber-and-iron workshop cradle base (x=7..40, y=33..44)
    # 6px 3/4 slotted top platform (y=33..38) + 5px front beam (y=39..43)
    c.chamfer_rect(7, 33, 40, 38, 1, cd[4])
    c.hline(8, 39, 33, cd[5])
    c.rect(14, 35, 33, 36, wd[1])  # recessed propeller slot channel
    c.hline(8, 39, 38, cd[6])
    c.rect(7, 39, 40, 43, wd[2])
    c.hline(7, 40, 39, wd[1])
    c.rect(9, 40, 22, 42, fw[2])
    c.rect(25, 40, 38, 42, fw[1])
    # Steel corner brackets & V-notch axle stanchions rising from cradle
    for bx in (8, 37):
        c.rect(bx, 39, bx + 2, 43, sl[3])
        c.px(bx + 1, 40, sl[5])
    c.poly([(15, 36), (19, 24), (21, 24), (19, 36)], fw[3])
    c.poly([(32, 36), (28, 24), (26, 24), (28, 36)], wd[2])

    # Four massive pitched mahogany blades in dynamic X-configuration around hub (23.5, 21.0)
    # Top-left blade
    c.poly([(21, 19), (7, 5), (12, 3), (23, 17)], br[4])
    c.poly([(21, 19), (6, 8), (7, 5), (19, 18)], br[2])
    c.line(12, 4, 22, 17, br[5])
    # Brass tip sheath on top-left blade
    c.poly([(6, 8), (7, 5), (12, 3), (14, 5), (9, 10)], og[4])
    c.line(8, 5, 12, 4, yl[5])

    # Top-right blade
    c.poly([(24, 17), (35, 3), (40, 5), (26, 19)], br[4])
    c.poly([(26, 19), (40, 5), (41, 8), (28, 20)], br[2])
    c.line(25, 17, 36, 4, br[5])
    # Brass tip sheath on top-right blade
    c.poly([(33, 5), (35, 3), (40, 5), (41, 8), (38, 10)], og[3])
    c.line(35, 4, 39, 5, yl[4])

    # Bottom-left blade
    c.poly([(21, 22), (7, 34), (9, 38), (23, 25)], br[3])
    c.poly([(20, 21), (6, 31), (7, 34), (21, 22)], br[5])
    # Brass tip sheath on bottom-left blade
    c.poly([(6, 31), (9, 29), (13, 34), (9, 38), (7, 34)], og[3])
    c.line(7, 31, 9, 30, og[4])

    # Bottom-right blade
    c.poly([(24, 25), (38, 38), (40, 34), (26, 22)], br[2])
    c.poly([(26, 22), (40, 34), (41, 31), (27, 21)], br[4])
    # Brass tip sheath on bottom-right blade
    c.poly([(38, 29), (41, 31), (40, 34), (38, 38), (34, 34)], og[2])
    c.line(38, 30, 40, 32, og[4])

    # Central bolted brass hub & 3/4 projecting nose-cone spinner (cx=23.5, cy=21.0)
    c.ellipse(23.5, 21.5, 5.8, 5.8, ch[2])
    c.ellipse(23.5, 21.0, 5.2, 5.2, og[3])
    c.ellipse(23.0, 20.5, 3.6, 3.6, og[4])
    # Ring of 6 steel mounting bolts around hub flange
    for ang_deg in range(0, 360, 60):
        rad = math.radians(ang_deg)
        bx = int(round(23.5 + 4.2 * math.cos(rad)))
        by = int(round(21.0 + 4.2 * math.sin(rad)))
        c.px(bx, by, sl[5])

    c.outline_silhouette(kr[0], 3, 1, 44, 45)
    c.shadow_under(8, 42, 44, 46, R["asphalt"][1])

    # Post-outline gleaming gold nose-cone & tip highlights
    c.ellipse(22.5, 19.8, 1.8, 1.5, yl[5])
    c.px(10, 4, yl[5])
    c.px(37, 4, yl[5])
    c.px(8, 32, yl[4])
    return c


# ---------------------------------------------------------------------------
# 2. si-w01-eng-cor (3x3 = 48x48, Class A)
# Spherical brass-ribbed levitation engine housing a luminous cyan-blue aether crystal heart.
# ---------------------------------------------------------------------------
def make_eng_cor() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    wh = R["white"]
    nv = R["navy"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ak = R["aka"]
    sl = R["steel"]
    kr = R["kuro"]

    # Heavy octagonal marble-and-steel reactor pedestal (x=7..40, y=33..44)
    # 6px 3/4 top platform (y=33..38) + 5px front control base (y=39..43)
    c.chamfer_rect(7, 33, 40, 38, 3, st[4])
    c.chamfer_rect(9, 34, 38, 37, 2, wh[4])
    c.hline(10, 37, 38, wh[6])
    c.rect(7, 39, 40, 43, st[2])
    c.hline(7, 40, 39, st[1])
    # Copper power conduits & twin status gauges on pedestal front
    c.rect(11, 40, 16, 42, ak[4])
    c.rect(31, 40, 36, 42, ak[3])
    c.rect(20, 40, 27, 42, sl[2])
    c.px(22, 41, tl[5])
    c.px(25, 41, yl[5])

    # Spherical brass-ribbed reactor chamber (cx=23.5, cy=20.0, r=13.5)
    c.ellipse(23.5, 20.0, 13.5, 13.5, nv[0])
    c.ellipse(23.5, 20.0, 12.0, 12.0, gl[1])
    c.ellipse(23.5, 20.0, 9.5, 9.5, gl[2])

    # Radiant faceted cyan aether crystal heart suspended inside (cx=23.5, cy=20.0)
    c.poly([(23.5, 11), (30, 20), (23.5, 29), (17, 20)], tl[3])
    c.poly([(23.5, 12), (28, 20), (23.5, 27), (18, 20)], tl[4])
    c.poly([(23.5, 13), (25, 20), (23.5, 25), (19, 20)], tl[5])
    # Energy discharge arcs to side electrodes
    c.line(13, 20, 17, 20, gl[5])
    c.line(30, 20, 34, 20, gl[5])

    # Outer spherical brass containment ribs & 3/4 equatorial gimbal ring
    c.ellipse_ring(23.5, 20.0, 13.5, 13.5, ch[3], 96)
    c.ellipse_ring(23.5, 20.0, 12.6, 12.6, og[4], 96)
    # Vertical front brass meridian rib
    c.ellipse_ring(23.5, 20.0, 5.2, 13.2, og[3], 72)
    # Thick 3/4 tilted equatorial brass gimbal belt (y=17..24)
    c.ellipse_ring(23.5, 21.0, 14.8, 4.2, ch[2], 80)
    c.ellipse_ring(23.5, 20.2, 14.8, 4.2, og[4], 80)
    # Side trunnion struts anchoring sphere to pedestal
    for sx in (8, 38):
        c.rect(sx, 19, sx + 1, 35, sl[3])
        c.px(sx, 20, og[4])

    # Top 3/4 brass pressure crown cap & finial valve (y=4..8)
    c.ellipse(23.5, 6.8, 5.2, 2.0, og[3])
    c.ellipse(23.5, 6.2, 4.0, 1.4, og[4])
    c.rect(22, 4, 25, 6, og[4])

    c.outline_silhouette(kr[0], 5, 2, 42, 45)
    c.shadow_under(8, 42, 44, 46, R["asphalt"][1])

    # Post-outline dazzling white-cyan crystal heart & gold gimbal speculars
    c.rect(21, 17, 24, 22, gl[6])
    c.rect(21, 18, 23, 20, wh[6])
    c.px(23, 14, wh[6])
    c.hline(14, 22, 23, yl[5])
    c.hline(22, 25, 4, yl[5])
    c.px(14, 11, yl[5])
    c.px(15, 10, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. si-w01-eng-bnk (4x2 = 64x32, Class B)
# Heavy oak hangar workbench spread with blueprints, brass gears, wrenches, and crystal gauges.
# ---------------------------------------------------------------------------
def make_eng_bnk() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    bl = R["blue"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ak = R["aka"]
    tl = R["teal"]
    gl = R["glass"]
    sl = R["steel"]
    kr = R["kuro"]

    # Lower oak legs & 3/4 under-shelf (x=5..58, y=18..28)
    # Recessed under-shelf (x=8..55, y=22..26) holding copper pipes & tool crate
    c.rect(8, 22, 55, 25, wd[2])
    c.hline(9, 54, 23, fw[2])
    c.hline(12, 28, 24, ak[4])  # spare copper conduit pipes on shelf
    c.hline(12, 28, 25, ak[5])
    c.rect(38, 22, 47, 25, ch[3])  # spare parts box on lower shelf

    # Four thick oak workbench legs
    for lx in (5, 55):
        c.rect(lx, 17, lx + 3, 28, wd[2])
        c.rect(lx + 1, 17, lx + 2, 27, fw[3])

    # Front drawer apron under tabletop (x=5..58, y=17..22)
    c.rect(5, 17, 58, 22, wd[2])
    c.hline(5, 58, 17, wd[1])  # 1px tabletop overhang shadow
    for dx in (9, 25, 41):
        c.rect(dx, 18, dx + 13, 21, fw[2])
        c.hline(dx + 5, dx + 8, 19, og[4])  # brass drawer pull

    # Broad 9px deep 3/4 oak tabletop (x=3..60, y=8..16)
    c.chamfer_rect(3, 8, 60, 16, 1, fw[4])
    c.hline(4, 59, 8, cd[5])
    c.hline(4, 59, 12, fw[3])  # oak plank seam
    c.hline(4, 59, 16, cd[6])  # crisp front edge highlight

    # Benchtop Item 1: Mounted steel machinist vise on left (x=5..11, y=5..12)
    c.rect(5, 7, 10, 12, sl[3])
    c.rect(6, 5, 9, 8, sl[5])
    c.hline(4, 7, 10, sl[4])  # vise screw handle
    c.hline(8, 11, 6, tl[5])  # glowing cyan crystal rod clamped in jaws

    # Benchtop Item 2: Unrolled sky-blue airship hull blueprint (x=14..31, y=9..15)
    c.rect(14, 9, 31, 15, bl[3])
    c.rect(15, 10, 30, 14, bl[4])
    c.vline(14, 9, 15, wh[5])   # rolled left scroll edge
    c.vline(31, 9, 15, bl[5])
    # Tiny white airship hull & propeller schematic lines on blueprint
    c.ellipse_ring(22.5, 12.0, 5.0, 1.6, wh[6], 24)
    c.hline(18, 27, 12, wh[5])

    # Benchtop Item 3: Gleaming brass cogwheels & steel spanner wrench (x=34..48)
    c.ellipse(36.5, 11.5, 3.0, 2.2, og[3])
    c.ellipse(36.5, 11.2, 2.2, 1.5, og[4])
    c.px(36, 11, wd[2])
    c.ellipse(41.0, 13.5, 2.2, 1.6, ch[4])
    c.px(41, 13, yl[5])
    # Diagonal steel wrench
    c.line(44, 10, 48, 14, sl[5])
    c.px(43, 10, sl[6])
    c.px(49, 14, sl[4])

    # Benchtop Item 4: Upright brass-and-cyan crystal pressure gauge stand (x=51..57, y=4..14)
    c.rect(51, 12, 57, 14, og[3])
    c.rect(52, 5, 56, 12, gl[3])
    c.rect(53, 6, 55, 11, tl[4])
    c.hline(52, 56, 4, og[4])

    c.outline_silhouette(kr[0], 1, 3, 62, 29)
    c.shadow_under(6, 59, 28, 30, R["asphalt"][1])

    # Post-outline highlights
    c.px(9, 6, wh[6])
    c.px(36, 10, yl[5])
    c.px(53, 7, wh[6])
    c.px(54, 8, tl[5])
    c.px(53, 4, yl[5])
    return c


# ---------------------------------------------------------------------------
# 4. si-w01-eng-hoist (3x4 = 48x64, Class A)
# Braced timber-and-iron gantry hoist suspending a heavy brass turbine casing by chain.
# ---------------------------------------------------------------------------
def make_eng_hoist() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    wh = R["white"]
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    tl = R["teal"]
    gl = R["glass"]
    sl = R["steel"]
    kr = R["kuro"]

    # Left & right 3/4 stone-and-iron gantry foot skids (x=4..13 and x=34..43, y=49..59)
    for fx in (4, 34):
        c.chamfer_rect(fx, 49, fx + 9, 53, 1, st[4])  # 5px 3/4 top skid plane
        c.hline(fx + 1, fx + 8, 49, st[5])
        c.hline(fx + 1, fx + 8, 53, wh[5])
        c.rect(fx, 54, fx + 9, 59, st[2])
        c.hline(fx, fx + 9, 54, st[1])
        c.rect(fx + 2, 47, fx + 7, 51, sl[3])  # steel post shoe
        c.px(fx + 3, 48, sl[5])
        c.px(fx + 6, 48, sl[5])

    # Tall upright cedar gantry columns (x=7..10 and x=37..40, y=12..49)
    for px_x in (7, 37):
        c.rect(px_x, 12, px_x + 3, 49, wd[2])
        c.rect(px_x + 1, 12, px_x + 2, 48, cd[4])
        c.vline(px_x + 1, 12, 48, cd[5])
    # Diagonal iron-and-timber knee braces at top corners
    c.thick_line(10, 21, 17, 13, 1, wd[3])
    c.line(10, 20, 16, 13, fw[4])
    c.thick_line(37, 21, 30, 13, 1, wd[2])
    c.line(37, 20, 31, 13, fw[3])

    # Overhead 3/4 gantry crossbar beam (x=3..44, y=5..13)
    # 5px 3/4 top flange (y=5..9) + 4px front beam elevation (y=10..13)
    c.chamfer_rect(3, 5, 44, 9, 1, fw[4])
    c.hline(4, 43, 5, cd[5])
    c.hline(4, 43, 9, cd[6])
    c.rect(3, 10, 44, 13, wd[2])
    c.hline(3, 44, 10, wd[1])
    # Bolted steel gusset plates at left, center & right of header beam
    for gx in (6, 36):
        c.rect(gx, 10, gx + 5, 14, sl[3])
        c.px(gx + 1, 11, sl[5])
        c.px(gx + 4, 11, sl[5])

    # Central steel chain-fall trolley block & dangling hand-chain loop
    c.rect(20, 6, 27, 16, sl[2])
    c.rect(21, 7, 26, 15, sl[4])
    c.ellipse(23.5, 14.0, 2.5, 2.2, og[3])  # brass chain gear
    # Thin Slack pull-chain loop hanging on right side of hoist (x=29..31, y=14..38)
    for cy in range(14, 38, 2):
        c.px(29, cy, sl[4])
        c.px(31, cy + 1, sl[3])
    c.hline(29, 31, 38, sl[4])

    # Heavy load chain & forged hook suspending turbine (x=23..24, y=16..26)
    for cy in range(16, 25):
        c.px(23, cy, sl[5] if cy % 2 == 0 else sl[2])
        c.px(24, cy, sl[2] if cy % 2 == 0 else sl[4])
    c.hline(22, 25, 25, og[4])  # lifting eye shackle

    # Suspended heavy brass airship turbine engine casing (x=15..32, y=26..44)
    # 3/4 cylindrical barrel oriented forward: 5px elliptical top saddle + front intake rotor!
    c.rect(16, 27, 31, 42, ch[2])
    c.rect(17, 27, 29, 41, og[3])
    c.hline(18, 28, 27, og[4])
    c.hline(18, 28, 28, yl[4])
    # Brass cooling ribs flanking casing
    for rx in (17, 19, 28, 30):
        c.vline(rx, 28, 41, ch[4] if rx < 24 else ch[1])
    # Front circular turbine stator intake & glowing cyan aether rotor hub (cx=23.5, cy=35.0)
    c.ellipse(23.5, 35.0, 5.5, 5.5, sl[1])
    c.ellipse_ring(23.5, 35.0, 5.5, 5.5, og[4], 40)
    # Radial turbine blades
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        tx = int(round(23.5 + 4.2 * math.cos(rad)))
        ty = int(round(35.0 + 4.2 * math.sin(rad)))
        c.line(23, 35, tx, ty, sl[4])
    c.ellipse(23.5, 35.0, 2.2, 2.2, tl[4])

    c.outline_silhouette(kr[0], 2, 3, 45, 60)
    c.shadow_under(5, 15, 60, 61, R["asphalt"][1])
    c.shadow_under(35, 45, 60, 61, R["asphalt"][1])
    # Cast drop shadow directly beneath suspended turbine!
    c.shadow_ellipse(23.5, 55.0, 8.5, 2.5, R["asphalt"][1])

    # Post-outline glowing cyan turbine core & brass glints
    c.px(23, 34, wh[6])
    c.px(24, 35, tl[5])
    c.hline(19, 25, 27, yl[5])
    c.px(23, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 5. si-w01-eng-tnk (3x2 = 48x32, Class B)
# Horizontal riveted copper-and-steel gas cylinder mounted on wooden chocks with pressure dial.
# ---------------------------------------------------------------------------
def make_eng_tnk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    ak = R["aka"]
    ch = R["cha"]
    og = R["orange"]
    yl = R["yellow"]
    sl = R["steel"]
    wh = R["white"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    kr = R["kuro"]

    # Timber skid base & twin notched cedar chock saddles (x=7..40, y=19..28)
    c.chamfer_rect(7, 22, 40, 25, 1, cd[4])  # 4px 3/4 skid top plane
    c.hline(8, 39, 25, cd[5])
    c.rect(7, 26, 40, 28, wd[2])
    for sx in (10, 32):
        c.rect(sx, 19, sx + 5, 27, wd[3])
        c.rect(sx + 1, 19, sx + 3, 26, cd[3])

    # Horizontal riveted copper pressure tank (x=5..42, y=9..22)
    # Left & right domed steel end-caps
    c.ellipse(8.0, 15.5, 3.5, 6.2, sl[3])
    c.ellipse(7.5, 15.0, 2.5, 4.8, sl[4])
    c.ellipse(39.5, 15.5, 3.5, 6.2, sl[2])
    # Main cylindrical copper body shaded top-to-bottom for crisp 3D cylinder depth
    c.rect(8, 9, 39, 22, ch[2])
    c.rect(8, 10, 39, 20, ak[3])
    c.rect(8, 10, 39, 17, ak[5])
    c.hline(9, 38, 11, ak[6])
    c.hline(9, 38, 12, ak[7])  # sunlit cylindrical specular ridge!
    c.hline(8, 39, 21, ch[1])

    # Three riveted steel reinforcing bands encircling tank
    for bx in (13, 23, 34):
        c.rect(bx, 9, bx + 1, 22, sl[2])
        c.vline(bx, 10, 19, sl[4])
        c.px(bx, 11, sl[6])
        c.px(bx, 15, sl[5])
        c.px(bx, 19, sl[3])

    # Glowing cyan liquid-aether sight-glass tube on front flank (x=27..31, y=14..17)
    c.rect(27, 14, 31, 17, og[2])
    c.rect(28, 15, 30, 16, tl[4])

    # Top brass turret manifold, red shutoff handwheel & round white pressure dial (y=3..9)
    c.rect(21, 7, 26, 9, og[3])
    c.ellipse(23.5, 5.0, 2.6, 2.4, og[3])
    c.ellipse(23.5, 5.0, 1.8, 1.6, wh[5])
    c.px(24, 5, rd[3])
    # Red valve wheel on left manifold pipe
    c.vline(17, 6, 9, og[3])
    c.hline(15, 19, 5, rd[4])
    c.px(17, 5, yl[5])

    c.outline_silhouette(kr[0], 3, 1, 44, 29)
    c.shadow_under(8, 42, 28, 30, R["asphalt"][1])

    # Post-outline highlights
    c.px(28, 15, wh[6])
    c.px(29, 15, tl[5])
    c.px(23, 4, wh[6])
    c.hline(15, 22, 11, yl[5])
    return c


# ---------------------------------------------------------------------------
# 6. si-w01-eng-tlr (2x2 = 32x32, Class B)
# Rolling iron-and-wood hangar tool cart stocked with calipers, oil cans, and brass rivets.
# ---------------------------------------------------------------------------
def make_eng_tlr() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    rd = R["red"]
    bl = R["blue"]
    kr = R["kuro"]

    # Lower 3/4 storage shelf (x=6..24, y=18..24) holding red toolbox & blue shop rag
    c.rect(6, 18, 24, 22, wd[3])
    c.hline(7, 23, 19, cd[3])
    c.rect(8, 17, 15, 21, rd[3])  # red mechanic toolbox on lower shelf
    c.hline(9, 14, 17, rd[4])
    c.px(11, 19, yl[5])
    c.rect(17, 18, 22, 21, bl[4])  # folded sky-blue shop cloth
    c.rect(6, 22, 24, 24, sl[2])

    # Four angle-iron corner posts & right tubular push-handle (x=24..28, y=8..14)
    for lx in (6, 23):
        c.vline(lx, 12, 25, sl[3])
        c.vline(lx + 1, 12, 25, sl[2])
    c.hline(24, 27, 9, sl[4])
    c.vline(27, 9, 13, sl[3])
    c.hline(24, 27, 13, sl[2])

    # Upper 3/4 rimmed cedar-and-steel tool tray (x=5..25, y=7..14)
    # 6px 3/4 recessed tray top (y=7..12) + 2px steel front wall (y=13..14)
    c.rect(5, 7, 25, 12, sl[4])
    c.rect(6, 8, 24, 11, cd[3])  # recessed wooden tray floor
    c.hline(5, 25, 12, sl[5])
    c.rect(5, 13, 25, 14, sl[2])

    # Stocked tools in upper tray:
    # 1) Gleaming brass long-spout oil can (x=7..11, y=4..10)
    c.rect(7, 7, 10, 10, og[3])
    c.hline(7, 10, 7, og[4])
    c.line(9, 7, 11, 4, og[4])  # tall oil spout
    # 2) Steel calipers & spanner (x=12..17, y=8..11)
    c.line(13, 8, 16, 11, sl[6])
    c.line(16, 8, 14, 11, sl[5])
    # 3) Brass rivet bin compartment (x=18..23, y=8..11)
    c.rect(18, 8, 23, 11, wd[1])
    c.px(19, 9, yl[5])
    c.px(21, 9, og[4])
    c.px(20, 10, yl[4])
    c.px(22, 10, yl[5])

    # Caster wheels at bottom corners (cx=8, 22, y=25..28)
    for wx in (8, 22):
        c.ellipse(wx, 26.5, 2.0, 2.0, kr[2])
        c.px(wx, 26, og[4])

    c.outline_silhouette(kr[0], 3, 2, 29, 29)
    c.shadow_under(6, 26, 28, 30, R["asphalt"][1])

    # Post-outline highlights
    c.px(8, 7, yl[5])
    c.px(11, 4, yl[5])
    c.px(26, 9, sl[6])
    return c


# ---------------------------------------------------------------------------
# 7. si-w01-eng-fin (4x2 = 64x32, Class B)
# Ribbed cream-canvas and cedar airship tailfin resting on twin timber sawhorses.
# ---------------------------------------------------------------------------
def make_eng_fin() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    cr = R["cream"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    ch = R["cha"]
    bl = R["blue"]
    sl = R["steel"]
    kr = R["kuro"]

    # Twin 3/4 cedar A-frame sawhorses supporting the tailfin at x=12..21 and x=43..52
    for sx in (12, 43):
        # Back sawhorse crossbeam tip poking out above/behind wing
        c.rect(sx + 1, 5, sx + 7, 7, fw[4])
        # Front A-frame legs beneath wing (y=19..28)
        c.thick_line(sx + 2, 19, sx, 27, 1, wd[2])
        c.line(sx + 2, 19, sx, 27, fw[3])
        c.thick_line(sx + 6, 19, sx + 8, 27, 1, wd[2])
        c.line(sx + 6, 19, sx + 8, 27, fw[2])
        c.hline(sx + 1, sx + 7, 24, cd[4])  # horizontal sawhorse brace

    # Swept aerodynamic airship tailfin laid flat in 3/4 top-down view (x=4..59, y=7..21)
    # Wing top polygon (12px deep 3/4 top surface!)
    wing_top = [(9, 7), (54, 7), (59, 13), (57, 19), (5, 19), (4, 13)]
    c.poly(wing_top, cr[5])
    # Cream-white sunlit cloth highlights & subtle rib shading across canvas
    c.poly([(10, 8), (53, 8), (57, 13), (55, 18), (7, 18), (6, 13)], wh[5])
    for rx in range(13, 34, 4):
        c.vline(rx, 8, 18, cr[3])
        c.vline(rx + 1, 8, 18, wh[6])

    # Painted sky-blue & gold squadron chevron emblem near left fin tip (x=9..18, y=8..18)
    c.poly([(11, 8), (16, 8), (13, 18), (8, 18)], bl[4])
    c.line(16, 8, 13, 18, og[4])

    # Riveted brass leading-edge armor along top-back curve (x=9..54, y=7..8)
    c.hline(9, 54, 7, og[4])
    c.hline(8, 55, 8, ch[4])
    for bx in range(11, 54, 5):
        c.px(bx, 7, yl[5])

    # Open repair bay on right half exposing internal cedar lattice ribs & C-clamps (x=35..49, y=10..17)
    c.rect(35, 10, 49, 17, wd[1])
    c.frame(35, 10, 49, 17, cd[4])
    # Exposed cedar wing spars & diagonal ribs inside open canvas bay
    c.hline(36, 48, 13, fw[4])
    for sx in (38, 42, 46):
        c.vline(sx, 10, 17, cd[5])
        c.line(sx, 11, sx + 3, 16, fw[3])
    # Brass repair C-clamps holding spare rib patch
    c.rect(49, 11, 51, 13, og[4])
    c.rect(34, 15, 36, 17, og[4])

    # 3px front thickness elevation of tailfin frame (x=5..57, y=19..21)
    c.hline(5, 57, 19, wh[6])  # bright front edge of wing
    c.rect(5, 20, 57, 21, fw[2])
    c.hline(35, 49, 20, cd[4])  # exposed cedar trailing spar

    c.outline_silhouette(kr[0], 2, 3, 61, 29)
    c.shadow_under(10, 23, 28, 29, R["asphalt"][1])
    c.shadow_under(41, 54, 28, 29, R["asphalt"][1])
    c.shadow_under(16, 46, 23, 24, R["asphalt"][1])

    # Post-outline gleams on brass leading edge & repair clamps
    c.px(50, 11, yl[5])
    c.px(35, 15, yl[5])
    return c


# ---------------------------------------------------------------------------
# 8. si-w01-eng-wel (2x2 = 32x32, Class B)
# Wheeled brass welding caddy with twin blue-tinted pressure bottles and coiled torch hose.
# ---------------------------------------------------------------------------
def make_eng_wel() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    bl = R["blue"]
    tl = R["teal"]
    gl = R["glass"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sl = R["steel"]
    kr = R["kuro"]

    # Wheeled brass-and-steel L-frame base plate (x=6..23, y=20..26)
    # 5px 3/4 base platform (y=20..24) + 2px front lip (y=25..26)
    c.chamfer_rect(6, 20, 23, 24, 1, sl[4])
    c.hline(7, 22, 24, sl[5])
    c.rect(6, 25, 23, 26, sl[2])
    # Arched brass pull-handle frame behind bottles (x=9..19, y=3..8)
    c.hline(10, 18, 3, og[4])
    c.vline(9, 4, 9, og[3])
    c.vline(19, 4, 9, ch[3])

    # Bottle 1 (left): Sky-blue pressurized oxygen/air cylinder (x=8..13, y=8..24)
    c.rect(8, 10, 13, 24, bl[2])
    c.rect(9, 10, 11, 23, bl[4])
    c.vline(9, 10, 23, bl[5])
    # 4px 3/4 domed cylinder shoulder & top brass regulator valve
    c.ellipse(10.5, 9.8, 2.8, 2.0, bl[4])
    c.ellipse(10.2, 9.2, 1.8, 1.2, bl[5])
    c.rect(10, 6, 11, 8, og[4])
    c.px(8, 6, wh[6])  # mini regulator gauge

    # Bottle 2 (right): Teal-cyan pressurized aether-arc cylinder (x=15..20, y=8..24)
    c.rect(15, 10, 20, 24, tl[2])
    c.rect(16, 10, 18, 23, tl[4])
    c.vline(16, 10, 23, tl[5])
    c.ellipse(17.5, 9.8, 2.8, 2.0, tl[4])
    c.ellipse(17.2, 9.2, 1.8, 1.2, tl[5])
    c.rect(17, 6, 18, 8, og[4])
    c.px(20, 6, wh[6])  # mini regulator gauge

    # Brass safety clamp bar chaining both cylinders together at waist (y=16..17)
    c.rect(8, 16, 20, 17, og[3])
    c.hline(9, 19, 16, og[4])

    # Coiled rubber hose & brass arc-welding torch wand on right bracket (x=21..27, y=10..22)
    c.hline(20, 23, 14, og[3])
    c.ellipse_ring(23.5, 18.0, 2.4, 3.5, kr[2], 24)
    c.ellipse_ring(23.5, 18.0, 1.6, 2.6, sl[3], 20)
    # Brass welding wand pointing up-right with bright cyan arc tip
    c.line(23, 15, 25, 11, og[4])
    c.px(26, 10, gl[6])

    # Twin spoked caddy wheels (cx=8, 21, y=25..28)
    for wx in (8, 21):
        c.ellipse(wx, 26.5, 2.2, 2.2, kr[2])
        c.px(wx, 26, og[4])

    c.outline_silhouette(kr[0], 4, 1, 28, 29)
    c.shadow_under(6, 25, 28, 30, R["asphalt"][1])

    # Post-outline gleaming cyan spark & gold valve glints
    c.px(26, 10, wh[6])
    c.px(25, 10, tl[5])
    c.hline(11, 17, 3, yl[5])
    c.px(10, 6, yl[5])
    c.px(17, 6, yl[5])
    return c


# ---------------------------------------------------------------------------
# 9. si-w01-eng-prt (2x2 = 32x32, Class B)
# Open slatted crate overflowing with gleaming brass cogwheels, pipes, and gauge dials.
# ---------------------------------------------------------------------------
def make_eng_prt() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    ak = R["aka"]
    wh = R["white"]
    bl = R["blue"]
    sl = R["steel"]
    kr = R["kuro"]

    # 2x2 Open slatted cedar parts crate (x=4..27, y=9..27)
    # 8px deep 3/4 open crate top mouth (y=9..16)
    c.rect(4, 9, 27, 16, fw[4])
    c.rect(6, 10, 25, 15, wd[1])  # dark open interior cavity
    c.hline(4, 27, 9, cd[5])

    # Overflowing gleaming brass spare parts inside & rising out of open crate mouth:
    # 1) Large toothed brass cogwheel on left (cx=11.5, cy=10.5)
    c.ellipse(11.5, 10.5, 4.5, 4.2, ch[3])
    c.ellipse(11.5, 10.2, 3.8, 3.5, og[4])
    for ang_deg in range(0, 360, 45):
        rad = math.radians(ang_deg)
        tx = int(round(11.5 + 4.8 * math.cos(rad)))
        ty = int(round(10.2 + 4.5 * math.sin(rad)))
        c.px(tx, ty, og[4])
    c.ellipse(11.5, 10.2, 1.4, 1.2, wd[1])  # axle hole

    # 2) Curved copper L-elbow pipe protruding up-right (x=17..23, y=5..13)
    c.rect(18, 6, 20, 13, ak[4])
    c.rect(18, 6, 23, 8, ak[5])
    c.vline(23, 5, 9, og[4])  # brass pipe flange mouth
    c.hline(17, 21, 12, og[3])

    # 3) Round white-faced brass pressure dial & smaller gear tucked at front-right (x=15..24, y=11..15)
    c.ellipse(16.0, 13.5, 2.6, 2.2, og[3])
    c.ellipse(16.0, 13.5, 1.6, 1.4, wh[5])
    c.ellipse(22.0, 13.5, 2.4, 1.8, og[4])

    # Redraw front crate rim overlapping bottom of parts so parts sit INSIDE the crate!
    c.hline(4, 27, 15, fw[4])
    c.hline(4, 27, 16, cd[6])  # bright front top rim edge

    # Slatted front elevation of wooden crate (x=4..27, y=17..27)
    c.rect(4, 17, 27, 27, wd[1])  # dark slat gaps
    for sy in (17, 21, 25):
        c.rect(5, sy, 26, sy + 2, fw[3])
        c.hline(5, 26, sy, cd[4])
    # Vertical corner battens & diagonal brace
    c.rect(4, 17, 6, 27, fw[4])
    c.rect(25, 17, 27, 27, fw[2])
    c.line(7, 26, 24, 18, cd[3])
    # Small sky-blue stenciled skyport wing mark on crate slat
    c.hline(10, 14, 22, bl[4])
    c.px(12, 21, bl[5])

    c.outline_silhouette(kr[0], 2, 3, 29, 28)
    c.shadow_under(5, 28, 28, 29, R["asphalt"][1])

    # Post-outline metallic specular glints on brass gear teeth, pipe flange & dial
    c.px(10, 7, yl[5])
    c.px(11, 6, yl[5])
    c.px(23, 6, yl[5])
    c.px(16, 13, wh[6])
    c.px(22, 13, yl[5])
    return c


# ---------------------------------------------------------------------------
# 10. si-w01-eng-oil (2x2 = 32x32, Class B)
# Cluster of three sky-blue and brass-hooped hangar lubricant casks with hand pump.
# ---------------------------------------------------------------------------
def make_eng_oil() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    bl = R["blue"]
    cw = R["coolwhite"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    sl = R["steel"]
    kr = R["kuro"]

    def draw_cask(cx: int, y_top: int, y_bot: int) -> None:
        # Cylindrical sky-blue body
        c.ellipse(cx, y_bot - 1.5, 5.2, 2.2, bl[1])
        c.rect(cx - 5, y_top + 2, cx + 5, y_bot - 2, bl[2])
        c.rect(cx - 4, y_top + 2, cx + 2, y_bot - 2, bl[3])
        c.rect(cx - 3, y_top + 2, cx - 1, y_bot - 2, bl[4])
        # Two gleaming brass rolling hoops
        for hy in (y_top + 6, y_bot - 5):
            c.hline(cx - 5, cx + 5, hy, ch[3])
            c.hline(cx - 4, cx + 2, hy, og[4])
            c.px(cx - 2, hy, yl[5])
        # 5px 3/4 elliptical top lid (strictly >=4-5px ellipse cap!)
        c.ellipse(cx, y_top + 2.2, 5.2, 2.5, cw[4])
        c.ellipse(cx, y_top + 2.2, 4.2, 1.8, bl[4])
        c.hline(cx - 3, cx + 2, y_top + 1, bl[5])
        c.px(cx - 2, y_top + 2, kr[1])  # bung plug

    # Back-center cask (cx=15, y=6..22)
    draw_cask(15, 6, 22)
    # Front-right cask (cx=21, y=10..26)
    draw_cask(21, 10, 26)
    # Front-left cask (cx=10, y=11..27)
    draw_cask(10, 11, 27)

    # Tall brass rotary crank hand-pump mounted in front-right cask bung (x=20..27, y=3..12)
    c.vline(22, 4, 12, og[3])
    c.vline(23, 5, 12, ch[3])
    c.ellipse(22.5, 7.0, 2.0, 2.0, og[4])  # rotary pump housing
    # Crank arm on left & arched spout on right dripping golden lubricant into tiny catch cup
    c.line(20, 5, 22, 7, sl[5])
    c.hline(23, 26, 4, og[4])
    c.vline(26, 4, 7, og[3])
    # Small brass oil measure mug perched on front-right drum lid
    c.rect(24, 10, 26, 12, og[4])

    c.outline_silhouette(kr[0], 3, 2, 28, 29)
    c.shadow_under(5, 27, 28, 29, R["asphalt"][1])

    # Post-outline golden oil droplet & pump gleams
    c.px(26, 8, yl[5])  # golden oil drop!
    c.px(22, 6, yl[5])
    c.px(24, 4, yl[5])
    c.px(10, 14, wh[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w01-eng-prp", 3, 3, "Class A", make_eng_prp),
    ("si-w01-eng-cor", 3, 3, "Class A", make_eng_cor),
    ("si-w01-eng-bnk", 4, 2, "Class B", make_eng_bnk),
    ("si-w01-eng-hoist", 3, 4, "Class A", make_eng_hoist),
    ("si-w01-eng-tnk", 3, 2, "Class B", make_eng_tnk),
    ("si-w01-eng-tlr", 2, 2, "Class B", make_eng_tlr),
    ("si-w01-eng-fin", 4, 2, "Class B", make_eng_fin),
    ("si-w01-eng-wel", 2, 2, "Class B", make_eng_wel),
    ("si-w01-eng-prt", 2, 2, "Class B", make_eng_prt),
    ("si-w01-eng-oil", 2, 2, "Class B", make_eng_oil),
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
    cell_w, cell_h = 340, 400
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 26, 40, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI01 Sky Island Airship Dock - Batch si01_b02 Hangar Propellers, Aether Cores & Tools (4x QA | sky-island.json)",
        fill=(235, 244, 255, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 36, 54, 255),
            outline=(66, 88, 118, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 290
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 74, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 88, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 94, 122, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 94, 122, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 130, 164, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 48, 68, 255), outline=(112, 140, 176, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w01-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(238, 245, 255, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(166, 188, 216, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        uniq = len(np.unique(canvas.buf[canvas.buf[:, :, 3] == 255][:, :3], axis=0))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}, {uniq} colors, pv=0, av=0, blk=0)")

    verify_against_catalog("si01_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
