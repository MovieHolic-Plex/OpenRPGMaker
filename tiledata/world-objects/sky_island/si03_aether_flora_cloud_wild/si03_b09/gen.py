#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b09.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b09
Title: 천공 수정 동굴·하늘광석 노두·부유석 채굴기·광차 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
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

    def outline_silhouette(
        self, col: RGBA, x0: int = 0, y0: int = 0, x1: int | None = None, y1: int | None = None
    ) -> None:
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


def draw_crystal_prism(
    c: Canvas, cx: int, by: int, hw: int, hh: int, tilt: int, hi: RGBA, mid: RGBA, lo: RGBA
) -> None:
    """Draw a faceted 3/4 hexagonal crystal prism rising from base (cx, by) with tilt."""
    tx = cx + tilt
    ty = by - hh
    # Left sunlit facet
    c.poly([(cx - hw, by), (cx, by + 1), (tx, ty + 2), (tx - hw + 1, ty + 3)], hi)
    # Right deeper facet
    c.poly([(cx, by + 1), (cx + hw, by), (tx + hw - 1, ty + 3), (tx, ty + 2)], lo)
    # Pointed pyramid tip
    c.poly([(tx - hw + 1, ty + 3), (tx, ty + 2), (tx + hw - 1, ty + 3), (tx, ty)], mid)
    c.line(tx - hw + 1, ty + 3, tx, ty, hi)


# ---------------------------------------------------------------------------
# 1. si-w03-min-flt (3x2 = 48x32, Class B)
# Pale sky-rock seam pulsing with buoyant glowing cyan floatstone crystal veins.
# ---------------------------------------------------------------------------
def make_min_flt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sn = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]

    # Sculpted 3/4 pale sky-limestone outcrop with flat sunlit upper shelves + steep front faces
    # Main rock mass
    c.poly([(5, 22), (10, 12), (23, 10), (37, 11), (43, 20), (41, 26), (8, 26)], sn[3])
    # Sunlit 3/4 top rock planes
    c.poly([(10, 12), (23, 10), (35, 11), (32, 17), (13, 17)], cr[5])
    c.hline(12, 26, 11, cr[6])
    # Front rock elevation planes & chiseled steps
    c.poly([(8, 25), (13, 17), (32, 17), (38, 25)], sn[4])
    c.poly([(29, 18), (37, 12), (42, 20), (39, 25)], sn[2])
    c.hline(14, 30, 17, cr[6])

    # Pulsing cyan floatstone crystal veins coursing through limestone fissures
    c.line(11, 22, 18, 16, gl[5])
    c.line(18, 16, 27, 18, tl[4])
    c.line(27, 18, 35, 23, gl[5])
    c.line(12, 23, 18, 17, bl[4])

    # Protruding faceted glowing cyan floatstone crystal prisms
    draw_crystal_prism(c, 22, 17, 3, 12, -1, gl[6], tl[5], gl[4])
    draw_crystal_prism(c, 16, 19, 2, 9, -2, gl[6], gl[5], bl[4])
    draw_crystal_prism(c, 28, 18, 3, 10, 2, tl[5], gl[5], gl[3])
    draw_crystal_prism(c, 34, 21, 2, 7, 2, gl[6], tl[4], bl[3])

    c.outline_silhouette(sn[0])
    c.shadow_ellipse(25, 27, 18, 3, sn[1])

    # Buoyant levitating tiny crystal motes & specular sparkles AFTER outline
    for fx, fy, fc in ((11, 7, gl[6]), (35, 7, tl[5]), (21, 6, wh[6]), (29, 10, wh[6]), (18, 17, wh[6])):
        c.px(fx, fy, fc)
    return c


# ---------------------------------------------------------------------------
# 2. si-w03-min-gld (3x2 = 48x32, Class B)
# Sunlit limestone boulder veined with radiant golden-amber sunstone crystal clusters.
# ---------------------------------------------------------------------------
def make_min_gld() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    sn = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    fl = R["foliage"]

    # Twin-lobed 3/4 sunlit pale-limestone boulders (left main boulder + right shoulder)
    c.poly([(5, 23), (8, 13), (20, 9), (32, 12), (42, 16), (43, 24), (36, 26), (9, 26)], sn[3])
    # Top 3/4 sunlit planes
    c.poly([(9, 13), (20, 10), (30, 12), (27, 17), (11, 17)], cr[5])
    c.poly([(30, 14), (39, 15), (41, 19), (32, 19)], cr[4])
    c.hline(12, 24, 11, cr[6])
    # Front vertical limestone faces
    c.poly([(9, 25), (11, 17), (27, 17), (29, 25)], cr[3])
    c.hline(11, 27, 17, wh[5])
    # Tiny emerald moss accent at rock base
    c.ellipse(11, 25, 3, 1.2, fl[4])

    # Radiant golden-amber sunstone veins & faceted crystal clusters bursting from rock
    c.line(13, 23, 19, 17, og[4])
    c.line(14, 23, 20, 17, yl[5])
    c.line(28, 22, 34, 18, og[5])

    draw_crystal_prism(c, 23, 17, 3, 12, 0, yl[5], og[5], og[3])
    draw_crystal_prism(c, 18, 19, 2, 9, -2, yl[5], og[4], ch[4])
    draw_crystal_prism(c, 29, 19, 3, 9, 2, og[5], og[4], og[2])
    draw_crystal_prism(c, 35, 21, 2, 7, 2, yl[5], og[4], ch[4])

    c.outline_silhouette(sn[0])
    c.shadow_ellipse(25, 27, 18, 3, sn[1])

    # Radiant sunstone sparkles AFTER outline
    for sx, sy in ((23, 6), (22, 9), (16, 12), (30, 12), (24, 14)):
        c.px(sx, sy, wh[6])
        c.px(sx, sy + 1, yl[5])
    return c


# ---------------------------------------------------------------------------
# 3. si-w03-min-crt (3x2 = 48x32, Class B)
# Brass-trimmed timber sky-mine cart heaped high with glowing cyan crystal chunks.
# ---------------------------------------------------------------------------
def make_min_crt() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    wd = R["wood"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    bl = R["blue"]
    wh = R["white"]
    sn = R["stone"]

    # Short section of mine track sleepers & steel rails underneath cart (x=3..44, y=24..28)
    for tx in range(6, 43, 6):
        c.rect(tx, 25, tx + 3, 27, wd[3])
        c.hline(tx, tx + 3, 25, cd[4])
    c.hline(3, 44, 24, sl[4])  # back rail
    c.hline(3, 44, 26, sl[5])  # front rail
    c.hline(3, 44, 27, sl[2])

    # Heavy steel under-chassis beam & bumpers (x=7..40, y=21..24)
    c.rect(7, 21, 40, 23, sl[2])
    c.rect(5, 21, 7, 23, og[3])   # left brass coupler bumper
    c.rect(40, 21, 42, 23, og[3])  # right brass coupler bumper

    # Rectangular 3/4 cedar-and-brass mine cart tub (x=8..39, y=10..21 — strict parallel edges!)
    c.rect(8, 10, 39, 21, wd[2])
    c.rect(9, 11, 38, 20, cd[3])
    # Horizontal plank seams & sunlit upper plank
    c.hline(9, 38, 13, cd[4])
    c.hline(9, 38, 16, wd[2])
    # Top 3/4 rim frame of tub (y=9..12) filled with glowing cyan floatstone ore!
    c.rect(8, 9, 39, 12, og[3])
    c.hline(8, 39, 9, yl[4])

    # Heaped glowing cyan & turquoise floatstone crystal chunks overflowing cart top (x=10..37, y=4..12)
    chunks = [
        (13, 11, 2, 5, -1, gl[6], gl[5], bl[3]),
        (18, 11, 3, 7, -1, tl[5], gl[5], gl[3]),
        (24, 11, 3, 8, 0, gl[6], tl[5], bl[4]),
        (30, 11, 3, 7, 1, gl[6], gl[5], gl[3]),
        (35, 11, 2, 5, 1, tl[5], gl[4], bl[3]),
    ]
    for cx_k, by_k, hw_k, hh_k, tilt_k, hi_k, mid_k, lo_k in chunks:
        draw_crystal_prism(c, cx_k, by_k, hw_k, hh_k, tilt_k, hi_k, mid_k, lo_k)

    # Front brass rim lip & vertical riveted brass reinforcement straps overlapping front of ore heap
    c.hline(8, 39, 11, yl[5])
    c.hline(8, 39, 12, og[4])
    for sx in (9, 23, 37):
        c.rect(sx, 11, sx + 1, 21, og[4])
        c.vline(sx, 11, 20, yl[4])

    # Two flanged forged-steel & brass rail wheels in front (cx=15, cy=24 and cx=32, cy=24)
    for wx in (15, 32):
        c.ellipse(wx, 24, 3, 3, sl[2])
        c.ellipse(wx, 24, 2, 2, sl[5])
        c.px(wx, 24, og[5])  # brass axle hub
        c.px(wx - 1, 23, sl[6])

    c.outline_silhouette(wd[0])
    c.shadow_under(5, 43, 28, 29, sn[1])
    # Crystal sparkles AFTER outline
    for sx, sy in ((24, 4), (18, 6), (30, 6), (22, 9), (27, 9)):
        c.px(sx, sy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. si-w03-min-drl (3x4 = 48x64, Class A)
# Brass tripod quarry drill rig extracting glowing sky-crystal cores from pale rock.
# ---------------------------------------------------------------------------
def make_min_drl() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    sn = R["stone"]
    cr = R["cream"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]
    bl = R["blue"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]

    # 3/4 fractured pale-limestone quarry bed at base with glowing cyan core borehole (x=7..40, y=46..59)
    c.chamfer_rect(8, 47, 39, 58, 3, sn[3])
    c.chamfer_rect(9, 47, 38, 53, 3, cr[5])  # sunlit 3/4 rock top plane
    c.hline(12, 35, 47, cr[6])
    # Glowing cyan borehole & extracted crystal shards around drill bit (cx=23, cy=51)
    c.ellipse(23.5, 51, 5, 2.5, gl[3])
    c.ellipse(23.5, 51, 3.5, 1.8, gl[6])
    c.line(18, 52, 14, 54, tl[5])
    c.line(29, 52, 33, 54, gl[5])

    # Back tripod leg (recessed higher at y=48 for true 3/4 tripod depth)
    c.thick_line(23, 21, 24, 47, 1, ch[3])

    # Spiral fluted steel auger drill shaft boring straight into cyan seam (x=22..25, y=25..51)
    c.rect(22, 25, 25, 51, sl[3])
    c.vline(22, 25, 50, sl[5])
    for sy in range(27, 50, 3):
        c.line(22, sy, 25, sy + 2, sl[1])
        c.line(22, sy - 1, 25, sy + 1, sl[6])

    # Front-left & front-right heavy brass-and-steel tripod legs anchored on rock pads (y=21..58)
    c.thick_line(19, 22, 8, 57, 1, og[3])
    c.line(18, 22, 7, 57, yl[4])
    c.thick_line(28, 22, 39, 57, 1, og[2])
    c.line(27, 22, 38, 57, og[4])
    # Steel foot pads
    c.rect(6, 56, 10, 58, sl[4])
    c.rect(37, 56, 41, 58, sl[3])
    # Horizontal steel collar ring bracing tripod mid-height (y=36)
    c.hline(14, 33, 36, sl[4])
    c.hline(14, 33, 37, sl[2])

    # Brass clockwork gearbox housing & side flywheel (x=17..30, y=15..25)
    c.chamfer_rect(17, 15, 30, 25, 1, og[2])
    c.rect(18, 15, 29, 18, yl[4])  # 4px 3/4 top plate of gearbox
    c.hline(18, 29, 15, yl[5])
    c.rect(18, 19, 29, 24, og[4])
    # Glowing cyan power gauge window on front of gearbox
    c.rect(22, 20, 25, 22, gl[6])
    # Brass side flywheel on right (x=31..34, y=17..24)
    c.rect(31, 17, 33, 24, og[4])
    c.vline(32, 17, 24, yl[5])

    # 4-vane sky-wind turbine rotor spinning atop vertical drive mast (y=3..15)
    c.rect(23, 8, 24, 15, sl[5])
    # Left & right white-and-azure canvas wind-cups / blades (x=9..38, y=5..12)
    c.poly([(10, 7), (21, 8), (21, 11), (11, 12)], wh[6])
    c.hline(11, 21, 11, bl[4])
    c.poly([(26, 7), (37, 6), (36, 10), (26, 10)], wh[5])
    c.hline(26, 36, 10, bl[4])
    # Front/back foreshortened blades
    c.rect(22, 3, 25, 6, bl[5])
    c.ellipse(23.5, 9, 2, 2, yl[5])

    c.outline_silhouette(sn[0])
    c.shadow_ellipse(24, 59, 17, 3, sn[1])
    # Glowing cyan drill sparks & gauge gleam AFTER outline
    for sx, sy in ((23, 21), (20, 50), (27, 50), (18, 48), (29, 49)):
        c.px(sx, sy, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. si-w03-min-ent (4x3 = 64x48, Class A)
# Timber-and-marble sky-quarry tunnel entrance lit by glowing crystal lanterns.
# ---------------------------------------------------------------------------
def make_min_ent() -> Canvas:
    c = Canvas(4, 3)  # 64x48
    sn = R["stone"]
    cr = R["cream"]
    wh = R["white"]
    cd = R["cedar"]
    wd = R["wood"]
    ik = R["ink"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]
    gn = R["green"]

    # Sculpted pale-limestone & emerald-moss cliff shoulders flanking portal (x=4..59, y=6..42)
    c.poly([(4, 39), (7, 17), (17, 7), (46, 7), (56, 17), (59, 39), (54, 42), (9, 42)], sn[3])
    # 3/4 sunlit cliff shelf & mossy crown across top (y=6..14)
    c.poly([(15, 7), (48, 7), (52, 13), (11, 13)], cr[4])
    for mx, my, rx in ((14, 9, 4), (24, 7, 5), (39, 7, 5), (49, 10, 4)):
        c.ellipse(mx, my, rx, 2, fl[4])
        c.px(mx - 1, my - 1, gn[5])
    # Dressed rock facets on left & right shoulders
    c.poly([(6, 38), (9, 18), (15, 14), (15, 41)], cr[4])
    c.poly([(48, 14), (54, 18), (57, 38), (48, 41)], sn[2])

    # Carved white-marble & heavy cedar post-and-lintel quarry portal frame (x=14..49, y=10..42)
    # 3/4 projecting marble & cedar header lintel (x=13..50, y=10..17 -> 5px top + 3px front!)
    c.rect(13, 10, 50, 17, wd[2])
    c.rect(14, 10, 49, 13, wh[5])  # 4px marble lintel top slab
    c.hline(14, 49, 10, wh[6])
    c.rect(14, 14, 49, 17, cd[4])  # heavy cedar lintel beam
    c.hline(14, 49, 14, cd[6])

    # Left & right stout marble-and-timber portal pillars (x=15..20 and x=43..48, y=17..42)
    for px0, is_left in ((15, True), (43, False)):
        c.rect(px0, 17, px0 + 5, 42, wd[2])
        c.rect(px0 + 1, 17, px0 + 4, 42, cd[4] if is_left else cd[3])
        c.vline(px0 + 1, 18, 41, cd[5])
        # Marble plinth blocks at pillar feet (y=37..42)
        c.rect(px0, 37, px0 + 5, 42, cr[4] if is_left else cr[3])
        c.hline(px0, px0 + 5, 37, wh[6])

    # Deep dark quarry tunnel mouth interior (x=21..42, y=18..42)
    c.rect(21, 18, 42, 42, ik[0])
    # Angled timber roof braces & faint glowing cyan floatstone ore veins deep inside cave
    c.line(21, 22, 25, 18, wd[2])
    c.line(42, 22, 38, 18, wd[2])
    c.line(24, 25, 27, 22, gl[4])
    c.px(26, 23, tl[5])
    c.line(37, 27, 39, 24, gl[3])

    # Twin steel mine-cart rails & wooden sleepers emerging from tunnel floor (y=35..44)
    for sy in (37, 40, 43):
        c.hline(23, 40, sy, wd[2])
    c.line(27, 35, 24, 44, sl[5])
    c.line(36, 35, 39, 44, sl[5])

    # Twin hanging brass-and-cyan-crystal quarry lanterns flanking tunnel mouth (x=17 and x=46, y=21..28)
    for lx in (17, 46):
        c.hline(lx - 1, lx + 1, 21, og[4])
        c.rect(lx - 1, 22, lx + 1, 27, og[3])
        c.rect(lx, 23, lx + 1, 26, gl[5])
        c.hline(lx - 1, lx + 1, 27, yl[4])

    c.outline_silhouette(sn[0])
    c.shadow_under(6, 58, 43, 44, sn[1])
    # Glowing lantern cores & deep-cave crystal glints AFTER outline
    c.px(17, 24, wh[6])
    c.px(46, 24, wh[6])
    c.px(25, 24, gl[6])
    c.px(38, 25, gl[5])
    return c


# ---------------------------------------------------------------------------
# 6. si-w03-min-pck (2x2 = 32x32, Class B)
# Wooden quarry tool rack holding steel picks, stone chisels, and brass lanterns.
# ---------------------------------------------------------------------------
def make_min_pck() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    cd = R["cedar"]
    wd = R["wood"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    wh = R["white"]
    sn = R["stone"]

    # 3/4 cedar quarry tool rack frame with lower storage tray (x=4..26, y=6..27)
    # Lower 3/4 tool tray box (x=5..25, y=20..26 -> 4px top tray + 3px front lip)
    c.rect(5, 20, 25, 26, wd[2])
    c.rect(6, 20, 24, 23, cd[4])
    c.hline(6, 24, 20, cd[6])
    c.hline(6, 24, 24, cd[3])
    # Left & right vertical rack uprights + notched tool crossbar (y=9..26)
    for ux in (5, 23):
        c.rect(ux, 8, ux + 2, 26, wd[2])
        c.vline(ux, 8, 25, cd[5])
    c.rect(4, 9, 26, 11, wd[2])
    c.hline(4, 26, 9, cd[5])

    # Two forged-steel quarry pickaxes racked upright with curved steel heads clearly above rail!
    for px_t in (10, 17):
        # Ash/cedar pick handle
        c.vline(px_t, 5, 23, cd[5])
        c.vline(px_t + 1, 5, 23, wd[3])
        # Curved forged-steel double-pointed pick head (y=5..7)
        c.hline(px_t - 3, px_t + 4, 5, sl[6])
        c.hline(px_t - 2, px_t + 3, 6, sl[4])
        c.px(px_t - 4, 6, sl[5])
        c.px(px_t - 4, 7, sl[4])
        c.px(px_t + 4, 6, sl[4])
        c.px(px_t + 5, 7, sl[3])

    # Stone chisels resting in right slot of tray (x=20..22, y=15..22)
    c.vline(20, 15, 22, sl[5])
    c.px(20, 15, sl[6])
    c.vline(22, 16, 22, sl[4])
    c.px(22, 15, og[4])  # brass mallet head

    # Glowing cyan-crystal brass miner's lantern hanging from right side hook (x=25..28, y=9..17)
    c.hline(25, 27, 9, og[4])
    c.rect(25, 11, 28, 16, og[3])
    c.hline(25, 28, 11, yl[5])
    c.rect(26, 12, 27, 15, gl[5])

    c.outline_silhouette(wd[0])
    c.shadow_under(6, 26, 27, 28, sn[1])
    c.px(26, 13, wh[6])
    c.px(27, 14, gl[6])
    return c


# ---------------------------------------------------------------------------
# 7. si-w03-min-cag (3x4 = 48x64, Class A)
# Open brass-and-wood mine hoist cage suspended on taut cable beside a crank wheel.
# ---------------------------------------------------------------------------
def make_min_cag() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    sn = R["stone"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]

    # 3/4 dressed limestone & timber shaft-collar platform base (x=5..43, y=49..59)
    c.chamfer_rect(5, 49, 43, 59, 2, sn[2])
    c.chamfer_rect(6, 49, 42, 54, 2, cr[5])  # 6px visible top slab
    c.hline(7, 41, 49, cr[6])
    c.rect(6, 55, 42, 58, sn[3])
    c.hline(6, 42, 54, cr[6])
    # Dark square mine shaft opening recessed in stone platform beneath hoist cage (x=11..27, y=50..53)
    c.rect(11, 50, 27, 53, R["ink"][0])

    # Tall timber-and-brass gantry headframe posts (left x=7..9, right x=29..31, y=7..53)
    for gx in (7, 29):
        c.rect(gx, 7, gx + 2, 53, wd[2])
        c.vline(gx, 7, 52, cd[5])
        c.vline(gx + 1, 7, 52, cd[4])
    # Top 3/4 gantry cross-beam & central brass pulley sheave wheel (x=6..33, y=5..10)
    c.rect(6, 5, 33, 9, wd[2])
    c.rect(7, 5, 32, 7, cd[5])
    c.hline(7, 32, 5, cd[6])
    c.ellipse(19, 9, 3, 3, og[4])
    c.px(19, 8, yl[5])

    # Taut steel hoist cable running from top sheave down to cage + angled down to winch drum!
    c.vline(19, 11, 20, sl[5])
    c.line(21, 8, 36, 38, sl[4])

    # Suspended open 3/4 brass-and-wood hoist elevator cage (x=12..26, y=20..45)
    # 3/4 brass cage roof frame (y=20..24)
    c.rect(12, 20, 26, 23, og[3])
    c.rect(13, 20, 25, 22, yl[4])
    c.hline(14, 24, 20, yl[5])
    # 3/4 cedar cage floor deck (y=41..45)
    c.rect(12, 41, 26, 45, wd[2])
    c.rect(13, 41, 25, 43, cd[5])
    # Glowing cyan crystal ore crate inside hoist cage (x=15..23, y=34..42)
    c.rect(15, 36, 23, 41, wd[3])
    c.hline(15, 23, 36, cd[4])
    draw_crystal_prism(c, 18, 36, 2, 5, -1, gl[6], tl[5], gl[4])
    draw_crystal_prism(c, 21, 36, 2, 4, 1, tl[5], gl[5], gl[3])
    # Corner brass cage bars & mid waist safety rail (drawn in front of ore crate)
    for bx in (12, 16, 22, 26):
        c.vline(bx, 23, 43, yl[4] if bx <= 16 else og[3])
    c.hline(12, 26, 33, og[4])
    c.hline(12, 26, 32, yl[5])

    # Spoked golden-brass crank wheel & steel cable winch drum on right stand (x=32..42, y=34..52)
    c.rect(34, 41, 39, 52, wd[2])
    c.vline(34, 41, 51, cd[4])
    # Cable drum
    c.rect(33, 38, 38, 43, sl[3])
    c.hline(33, 38, 39, sl[5])
    # Large spoked brass hand-crank wheel (cx=38, cy=40, r=5)
    c.ellipse_ring(38, 40, 5, 5, og[4], steps=36)
    c.ellipse_ring(38, 40, 4, 4, yl[4], steps=32)
    c.hline(34, 42, 40, og[4])
    c.vline(38, 36, 44, og[4])
    c.px(38, 40, yl[5])
    c.rect(42, 39, 44, 40, cd[5])  # wooden crank handle knob

    c.outline_silhouette(wd[0])
    c.shadow_under(7, 43, 60, 61, sn[1])
    c.px(18, 33, wh[6])
    c.px(21, 34, wh[6])
    return c


# ---------------------------------------------------------------------------
# 8. si-w03-min-stk (3x2 = 48x32, Class B)
# Freshly quarried crisp white-marble building blocks strapped on wooden skids.
# ---------------------------------------------------------------------------
def make_min_stk() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wh = R["white"]
    cw = R["coolwhite"]
    cr = R["cream"]
    sn = R["stone"]
    cd = R["cedar"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    ch = R["cha"]

    # Heavy cedar timber pallet skids underneath (x=5..42, y=23..27)
    c.rect(5, 23, 42, 25, cd[4])
    c.hline(5, 42, 23, cd[5])
    for sx in (8, 22, 36):
        c.rect(sx, 24, sx + 3, 27, wd[2])
        c.hline(sx, sx + 3, 25, cd[3])

    def draw_marble_block(x0: int, y0: int, bw: int, top_h: int, front_h: int) -> None:
        x1 = x0 + bw - 1
        y_mid = y0 + top_h - 1
        y1 = y_mid + front_h
        # Crisp 3/4 rectangular top plane (zero trapezoid!)
        c.rect(x0, y0, x1, y_mid, wh[5])
        c.hline(x0, x1, y0, wh[6])
        c.vline(x0, y0, y_mid, wh[6])
        # Subtle pale marble vein on top
        c.line(x0 + 2, y0 + 2, x0 + bw // 2, y_mid - 1, cw[4])
        # 1px sunlit front arris edge + shaded front chiseled face
        c.hline(x0, x1, y_mid, wh[6])
        c.rect(x0, y_mid + 1, x1, y1, cw[3])
        c.rect(x0 + 1, y_mid + 1, x1 - 2, y1 - 1, cr[4])
        c.vline(x1, y0 + 1, y1, sn[3])  # 1px block seam divider

    # Bottom tier: 3 crisp white-marble ashlar blocks (y=14..23)
    draw_marble_block(6, 14, 12, 5, 5)
    draw_marble_block(18, 14, 12, 5, 5)
    draw_marble_block(30, 14, 11, 5, 5)

    # Upper tier: 2 centered white-marble ashlar blocks (y=6..15)
    c.hline(11, 36, 16, sn[3])  # tier contact shadow
    draw_marble_block(11, 6, 13, 5, 5)
    draw_marble_block(24, 6, 12, 5, 5)

    # Twin taut leather/hemp cargo straps with golden-brass buckles binding the stack (x=15 and x=31)
    for bx in (15, 31):
        c.vline(bx, 6, 25, ch[4])
        c.vline(bx + 1, 6, 25, ch[2])
        # Brass tension ratchet buckle on front face
        c.rect(bx, 18, bx + 1, 20, og[4])
        c.px(bx, 18, yl[5])

    c.outline_silhouette(sn[0])
    c.shadow_under(7, 42, 28, 29, sn[1])
    return c


# ---------------------------------------------------------------------------
# 9. si-w03-min-cut (3x2 = 48x32, Class B)
# Brass-geared quarry cutting bench slicing a pale marble slab with water trough.
# ---------------------------------------------------------------------------
def make_min_cut() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cd = R["cedar"]
    fw = R["floorwood"]
    wd = R["wood"]
    wh = R["white"]
    cw = R["coolwhite"]
    sn = R["stone"]
    sl = R["steel"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]

    # Lower stone cooling-water trough between bench legs (x=15..33, y=20..27)
    c.rect(15, 20, 33, 26, sn[3])
    c.rect(16, 21, 32, 24, gl[4])
    c.hline(17, 31, 22, tl[5])
    c.hline(15, 33, 25, sn[4])

    # Sturdy 4-legged cedar quarry workbench (x=5..42, y=11..27 — strict parallel 3/4 table!)
    for lx in (6, 39):
        c.rect(lx, 18, lx + 2, 27, wd[2])
        c.vline(lx, 18, 26, cd[5])
    # 7px deep 3/4 workbench top + 2px front apron beam
    c.rect(5, 11, 42, 19, wd[2])
    c.rect(6, 11, 41, 17, cd[4])
    c.hline(6, 41, 11, cd[6])
    c.hline(6, 41, 18, fw[2])

    # Brass gear-train drive box mounted on front-left of bench (x=8..14, y=16..23)
    c.rect(8, 16, 14, 23, og[2])
    c.rect(9, 17, 13, 22, og[4])
    c.ellipse(11, 19, 2, 2, yl[4])
    c.px(11, 19, yl[5])

    # Pale white-marble slab resting flat on 3/4 table being sliced down center (x=11..36, y=10..16)
    c.rect(11, 10, 36, 14, wh[5])
    c.hline(11, 36, 10, wh[6])
    c.rect(11, 15, 36, 16, cw[3])
    # Dark kerf saw-cut groove already sliced through left half of slab (x=11..24, y=12..16)
    c.hline(11, 24, 13, sn[2])
    c.vline(24, 14, 16, sn[1])

    # Gleaming toothed circular steel saw blade rising vertically out of kerf slot (cx=24, cy=11)
    # Foreshortened vertical disc seen slightly from left-front (rx=4, ry=6, upper half above slab)
    for dy in range(-6, 3):
        hw = int(round(4.0 * math.sqrt(max(0.0, 1.0 - (dy / 6.0) ** 2))))
        for dx in range(-hw, hw + 1):
            col_b = sl[6] if (dx + dy) % 3 == 0 else sl[4]
            c.px(24 + dx, 11 + dy, col_b)
    # Saw teeth serrations & golden-brass arbor collar
    for tx, ty in ((20, 9), (22, 5), (25, 5), (28, 8), (28, 11)):
        c.px(tx, ty, wh[6])
    c.rect(23, 10, 25, 12, og[5])
    c.px(24, 11, yl[5])

    c.outline_silhouette(wd[0])
    c.shadow_under(6, 42, 28, 29, sn[1])
    # Tiny cyan cooling-water spray droplets flying off blade AFTER outline
    c.px(19, 6, gl[6])
    c.px(21, 4, wh[6])
    c.px(23, 22, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. si-w03-min-lmp (1x3 = 16x48, Class A)
# Slender brass-and-wood mine stanchion suspending a bright cyan crystal lamp.
# ---------------------------------------------------------------------------
def make_min_lmp() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    sn = R["stone"]
    cr = R["cream"]
    cd = R["cedar"]
    wd = R["wood"]
    og = R["orange"]
    yl = R["yellow"]
    gl = R["glass"]
    tl = R["teal"]
    wh = R["white"]

    # 3/4 carved pale-stone plinth base (x=3..11, y=38..45 -> 4px top face + 4px front step)
    c.chamfer_rect(3, 38, 11, 44, 1, sn[2])
    c.rect(4, 38, 10, 41, cr[5])
    c.hline(4, 10, 38, cr[6])
    c.rect(4, 42, 10, 44, sn[3])
    c.hline(4, 10, 41, cr[6])

    # Slender vertical cedar-and-brass stanchion post (x=5..7, y=7..40)
    c.rect(5, 7, 7, 40, wd[2])
    c.vline(5, 7, 39, cd[5])
    c.vline(6, 7, 39, cd[4])
    # Brass collar bands & finial cap
    for by in (14, 26, 37):
        c.hline(5, 7, by, og[4])
        c.px(5, by, yl[5])
    c.rect(5, 5, 7, 7, og[4])
    c.px(5, 5, yl[5])

    # Curved brass swan-neck arm arching right (x=7..12, y=7..12)
    c.hline(8, 11, 7, yl[5])
    c.hline(8, 12, 8, og[4])
    c.line(7, 11, 10, 8, og[3])  # decorative scroll brace
    c.vline(11, 9, 11, og[4])

    # Faceted glowing cyan crystal lantern suspended from arm (x=9..13, y=12..21)
    c.hline(9, 13, 12, yl[4])
    c.hline(10, 12, 11, og[5])
    c.rect(9, 13, 13, 19, gl[4])
    c.rect(10, 13, 12, 18, gl[6])
    c.vline(9, 13, 19, og[3])
    c.vline(13, 13, 19, og[2])
    c.hline(9, 13, 19, og[4])
    c.px(11, 20, yl[4])

    c.outline_silhouette(wd[0])
    c.shadow_under(4, 12, 45, 46, sn[1])
    # Radiant cyan-white crystal core & halo sparkles AFTER outline
    c.px(11, 15, wh[6])
    c.px(11, 16, wh[6])
    c.px(10, 15, tl[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-min-flt", 3, 2, "B", make_min_flt),
    ("si-w03-min-gld", 3, 2, "B", make_min_gld),
    ("si-w03-min-crt", 3, 2, "B", make_min_crt),
    ("si-w03-min-drl", 3, 4, "A", make_min_drl),
    ("si-w03-min-ent", 4, 3, "A", make_min_ent),
    ("si-w03-min-pck", 2, 2, "B", make_min_pck),
    ("si-w03-min-cag", 3, 4, "A", make_min_cag),
    ("si-w03-min-stk", 3, 2, "B", make_min_stk),
    ("si-w03-min-cut", 3, 2, "B", make_min_cut),
    ("si-w03-min-lmp", 1, 3, "A", make_min_lmp),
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
    cell_w, cell_h = 360, 376
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Sky Island Aether Flora & Wild - Batch si03_b09 Floatstone Quarries & Mine Carts (4x QA | sky-island.json)",
        fill=(232, 242, 254, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 35, 48, 255),
            outline=(64, 82, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 264
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (42, 54, 70, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(52, 66, 84, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(72, 90, 112, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(72, 90, 112, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 128, 156, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(36, 46, 62, 255), outline=(110, 136, 164, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(236, 244, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(164, 184, 206, 255))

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

    verify_against_catalog("si03_b09", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
