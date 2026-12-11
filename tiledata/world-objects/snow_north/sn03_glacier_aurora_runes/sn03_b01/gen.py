#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b01.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b01
Title: 오로라 청록 발광 룬석비·고대 노르드 비문 돌기둥 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "snow-north.json"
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


def draw_futhark_glyph(c: Canvas, gx: int, gy: int, kind: int, glow: RGBA, halo: RGBA, core: RGBA | None = None) -> None:
    """Draw a crisp 5x7 Elder Futhark rune glyph with subtle 1px halo."""
    pts: list[tuple[int, int]] = []
    if kind == 0:  # Fehu / Ansuz
        pts = [(1, 0), (1, 1), (1, 2), (1, 3), (1, 4), (1, 5), (1, 6), (2, 1), (3, 0), (2, 3), (3, 2)]
    elif kind == 1:  # Othala
        pts = [(2, 0), (1, 1), (3, 1), (0, 2), (4, 2), (1, 3), (3, 3), (2, 4), (1, 5), (3, 5), (0, 6), (4, 6)]
    elif kind == 2:  # Algiz
        pts = [(2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (0, 1), (1, 2), (4, 1), (3, 2)]
    elif kind == 3:  # Sowilo / Dagaz
        pts = [(3, 0), (2, 1), (1, 2), (2, 3), (3, 4), (2, 5), (1, 6)]
    elif kind == 4:  # Tiwaz
        pts = [(2, 0), (2, 1), (2, 2), (2, 3), (2, 4), (2, 5), (2, 6), (1, 1), (0, 2), (3, 1), (4, 2)]
    else:  # Ingwaz diamond
        pts = [(2, 0), (1, 1), (3, 1), (0, 2), (4, 2), (1, 3), (3, 3), (2, 4), (1, 5), (3, 5), (2, 6)]

    for dx, dy in pts:
        for hx, hy in ((gx + dx - 1, gy + dy), (gx + dx + 1, gy + dy)):
            if c.get_alpha(hx, hy) == 255:
                c.px(hx, hy, halo)
    for dx, dy in pts:
        c.px(gx + dx, gy + dy, glow)
    if core is not None and pts:
        mx, my = pts[len(pts) // 2]
        c.px(gx + mx, gy + my, core)


def draw_snow_cap(c: Canvas, x0: int, x1: int, y: int, depth: int = 2) -> None:
    wh = R["white"]
    cw = R["coolwhite"]
    c.hline(x0, x1, y, wh[6])
    if depth >= 2:
        c.hline(x0 + 1, x1 - 1, y + 1, wh[4])
    for x in range(x0 + 1, x1, 3):
        c.px(x, y + depth, cw[3])


# ---------------------------------------------------------------------------
# 1. sn-w03-run-mon (3x4 = 48x64, Class A)
# Tall weathered Nordic granite monolith etched with glowing cyan-emerald aurora runes.
# ---------------------------------------------------------------------------
def make_run_mon() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]

    # Stepped granite dais & snowdrifts at base (y=47..60)
    c.chamfer_rect(6, 51, 41, 60, 3, st[1])
    c.chamfer_rect(7, 49, 40, 56, 3, st[3])
    c.chamfer_rect(8, 48, 39, 53, 2, st[4])
    c.hline(10, 36, 48, st[5])
    # Second tier plinth
    c.chamfer_rect(10, 44, 37, 51, 2, st[2])
    c.chamfer_rect(11, 43, 36, 48, 2, st[4])
    c.hline(12, 34, 43, st[6])
    # Vertical stone block joints on plinth
    for jx in (16, 24, 31):
        c.vline(jx, 54, 59, kr[2])
        c.px(jx + 1, 55, st[4])

    # Towering tapered monolith body (y=5..46)
    # 3/4 view: left lit bevel (x=13..16), wide front carved face (x=17..30), right shadow side (x=31..34)
    c.poly([(22, 4), (26, 4), (34, 15), (35, 45), (12, 45), (13, 15)], st[2])
    # Left lit bevel plane
    c.poly([(22, 4), (17, 15), (16, 45), (12, 45), (13, 15)], st[5])
    # Top-left bright facet of apex
    c.poly([(22, 4), (26, 4), (28, 13), (17, 14), (13, 15)], st[5])
    c.line(14, 14, 22, 5, st[6])
    # Front slab face
    c.poly([(17, 14), (30, 14), (31, 45), (16, 45)], st[3])
    # Right dark shadow bevel
    c.poly([(26, 4), (34, 15), (35, 45), (31, 45), (30, 14)], st[1])
    c.vline(34, 16, 44, kr[2])

    # Recessed dark rune channel panel on front face
    c.rect(19, 16, 28, 43, kr[2])
    c.vline(18, 16, 43, st[1])
    c.vline(29, 16, 43, st[4])
    c.hline(19, 28, 15, st[1])

    # Nordic knotwork border dots & weathered cracks
    for ky in range(17, 43, 3):
        c.px(17, ky, st[4])
        c.px(30, ky, st[2])
    c.line(13, 27, 17, 29, kr[1])
    c.line(31, 21, 34, 23, kr[1])

    # Snowdrifts clinging to apex shoulder & base
    c.poly([(13, 14), (22, 4), (24, 6), (17, 15)], wh[5])
    c.line(14, 13, 22, 5, wh[6])
    c.ellipse(11, 56, 6, 3, wh[4])
    c.ellipse(11, 55, 5, 2, wh[6])
    c.ellipse(37, 57, 5, 2.5, wh[3])
    c.ellipse(36, 56, 4, 1.5, wh[5])
    draw_snow_cap(c, 11, 20, 44, 2)

    c.outline_silhouette(R["ink"][0])

    # Luminous cyan-emerald aurora runes AFTER outlining
    draw_futhark_glyph(c, 21, 17, 2, fl[5], tl[2], wh[6])
    draw_futhark_glyph(c, 21, 26, 1, fl[6], tl[2], wh[6])
    draw_futhark_glyph(c, 21, 35, 4, tl[5], fl[3], wh[6])
    # Apex rune diamond
    c.px(23, 9, fl[5])
    c.px(23, 10, wh[6])
    c.px(23, 11, fl[6])
    c.px(22, 10, tl[4])
    c.px(24, 10, tl[4])
    # Faint cyan bounce glow on base snow
    c.hline(19, 28, 45, gl[4])
    c.hline(21, 26, 46, tl[4])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-run-arc (4x4 = 64x64, Class A)
# Monumental snow-dusted Nordic stone portal archway pulsing with teal runic carvings.
# ---------------------------------------------------------------------------
def make_run_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]

    # Threshold stone steps spanning portal base (y=50..60)
    c.chamfer_rect(5, 51, 58, 60, 2, st[1])
    c.chamfer_rect(6, 49, 57, 57, 2, st[3])
    c.hline(8, 55, 49, st[5])
    # Threshold flagstones between pillars
    for fx in (23, 31, 39):
        c.vline(fx, 50, 57, kr[2])
        c.px(fx + 1, 51, st[4])

    # Left & Right monumental jamb pillars (x=7..21 and x=42..56, y=18..56)
    for px0 in (7, 42):
        # Plinth base
        c.rect(px0 - 1, 46, px0 + 15, 56, st[2])
        c.rect(px0, 45, px0 + 13, 53, st[4])
        c.hline(px0, px0 + 13, 45, st[6])
        # Shaft with 3/4 left highlight & right shadow
        c.rect(px0 + 1, 18, px0 + 13, 45, st[3])
        c.rect(px0 + 1, 18, px0 + 3, 45, st[5])
        c.rect(px0 + 11, 18, px0 + 13, 45, st[1])
        # Recessed dark rune channel
        c.rect(px0 + 4, 21, px0 + 10, 43, kr[2])
        # Capital block
        c.rect(px0 - 1, 16, px0 + 15, 20, st[2])
        c.hline(px0 - 1, px0 + 14, 16, st[5])

    # Monumental arched lintel & roof slab (y=5..23)
    # 3/4 top roof plane (y=5..10)
    c.chamfer_rect(4, 5, 59, 12, 3, st[5])
    c.hline(7, 56, 5, wh[5])
    # Front frieze elevation (y=11..21)
    c.chamfer_rect(4, 11, 59, 20, 2, st[3])
    c.rect(55, 11, 59, 19, st[1])
    c.rect(4, 11, 8, 19, st[5])
    # Recessed frieze band
    c.rect(9, 12, 54, 17, kr[2])
    # Curved inner stone arch spandrels under lintel (y=20..28)
    c.poly([(21, 20), (30, 20), (21, 29)], st[2])
    c.poly([(42, 20), (33, 20), (42, 29)], st[1])
    c.line(21, 28, 29, 20, st[4])

    # Central keystone crest (x=27..36, y=8..22)
    c.chamfer_rect(27, 8, 36, 22, 2, st[4])
    c.chamfer_rect(28, 9, 35, 21, 1, kr[2])
    c.hline(28, 35, 8, st[6])

    # Heavy snowdrifts atop lintel & at pillar bases
    c.chamfer_rect(6, 5, 56, 9, 2, wh[5])
    c.hline(8, 53, 6, wh[6])
    c.hline(7, 55, 9, cw[3])
    # Hanging icicles along inner arch soffit & lintel eaves
    for ix, ilen in ((10, 3), (23, 4), (26, 3), (37, 4), (40, 3), (52, 3)):
        sy = 21 if 22 <= ix <= 41 else 20
        c.vline(ix, sy, sy + ilen, gl[5])
        c.px(ix, sy, wh[6])
    c.ellipse(11, 56, 6, 2.5, wh[5])
    c.ellipse(52, 57, 6, 2.5, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Pulsing teal & emerald runes on pillars, frieze & keystone AFTER outlining
    draw_futhark_glyph(c, 12, 23, 0, fl[5], tl[2], wh[6])
    draw_futhark_glyph(c, 12, 33, 2, fl[6], tl[2], wh[6])
    draw_futhark_glyph(c, 47, 23, 4, fl[5], tl[2], wh[6])
    draw_futhark_glyph(c, 47, 33, 1, fl[6], tl[2], wh[6])
    # Keystone glowing sigil
    c.frame(30, 12, 33, 18, fl[5])
    c.vline(31, 11, 19, fl[6])
    c.px(31, 15, wh[6])
    c.px(32, 15, wh[6])
    # Frieze rune dashes
    for rx in (12, 17, 22, 39, 44, 49):
        c.hline(rx, rx + 2, 14, tl[5])
        c.px(rx + 1, 13, fl[5])
        c.px(rx + 1, 15, tl[3])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-run-tri (3x3 = 48x48, Class A)
# Cluster of three staggered frosted standing stones inscribed with luminous blue runes.
# ---------------------------------------------------------------------------
def make_run_tri() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]

    # Shared frosted earth & snowdrift mound base (y=33..45)
    c.ellipse(24, 39, 20, 6, st[2])
    c.ellipse(23, 38, 18, 5, wh[4])
    c.ellipse(21, 37, 14, 3.5, wh[6])

    # Stone 1 (Back-center tall standing stone, x=17..30, y=5..36)
    c.poly([(22, 5), (26, 5), (30, 12), (30, 36), (17, 36), (17, 12)], st[3])
    c.poly([(22, 5), (20, 12), (20, 36), (17, 36), (17, 12)], st[5])
    c.poly([(26, 5), (30, 12), (30, 36), (28, 36), (27, 12)], st[1])
    c.rect(21, 13, 26, 33, kr[2])
    c.poly([(18, 11), (22, 5), (25, 6), (20, 12)], wh[6])

    # Stone 2 (Front-left medium standing stone, x=5..18, y=15..42)
    c.poly([(10, 15), (14, 15), (18, 21), (18, 42), (5, 42), (6, 20)], st[3])
    c.poly([(10, 15), (9, 21), (8, 42), (5, 42), (6, 20)], st[5])
    c.poly([(14, 15), (18, 21), (18, 42), (15, 42), (15, 21)], st[1])
    c.rect(9, 22, 14, 39, kr[2])
    c.poly([(6, 20), (10, 15), (13, 16), (9, 21)], wh[6])

    # Stone 3 (Front-right angled standing stone, x=29..42, y=18..43)
    c.poly([(34, 18), (38, 18), (42, 24), (41, 43), (29, 43), (30, 23)], st[3])
    c.poly([(34, 18), (33, 24), (32, 43), (29, 43), (30, 23)], st[5])
    c.poly([(38, 18), (42, 24), (41, 43), (38, 43), (39, 24)], st[1])
    c.rect(33, 25, 38, 40, kr[2])
    c.poly([(30, 23), (34, 18), (36, 19), (33, 24)], wh[5])

    # Foreground snow pockets banking stones
    c.ellipse(12, 42, 7, 2, wh[5])
    c.ellipse(24, 41, 6, 2, wh[4])
    c.ellipse(35, 43, 6, 2, wh[4])
    c.hline(8, 16, 42, wh[6])
    c.hline(31, 39, 43, cw[4])

    c.outline_silhouette(R["ink"][0])

    # Luminous ice-blue runes AFTER outlining
    draw_futhark_glyph(c, 22, 15, 2, gl[6], bl[3], wh[6])
    draw_futhark_glyph(c, 22, 24, 3, gl[5], bl[3], wh[6])
    draw_futhark_glyph(c, 10, 25, 0, gl[6], bl[3], wh[6])
    draw_futhark_glyph(c, 34, 28, 5, gl[6], bl[3], wh[6])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-run-brk (3x3 = 48x48, Class A)
# Shattered ancient rune pillar resting beside its snow-covered top segment glowing faintly.
# ---------------------------------------------------------------------------
def make_run_brk() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]

    # Standing broken pillar stump on left (x=5..22, y=14..43)
    c.chamfer_rect(4, 36, 23, 43, 2, st[1])
    c.chamfer_rect(5, 34, 22, 40, 2, st[4])
    c.hline(6, 20, 34, st[6])
    # Shaft
    c.rect(7, 17, 20, 36, st[3])
    c.rect(7, 17, 9, 36, st[5])
    c.rect(18, 18, 20, 36, st[1])
    c.rect(11, 20, 16, 34, kr[2])
    # Jagged 3/4 fracture top plane (y=13..19) showing rough stone cross-section
    c.poly([(7, 17), (10, 13), (15, 15), (20, 14), (20, 18), (14, 19)], st[5])
    c.poly([(10, 14), (15, 16), (19, 15), (18, 18), (12, 18)], st[4])
    c.px(11, 15, st[6])
    c.px(16, 16, kr[2])
    # Partial snow tuft on broken rim
    c.hline(8, 12, 14, wh[6])
    c.hline(9, 13, 15, wh[4])

    # Fallen shattered top segment resting diagonally in right snowdrift (x=22..44, y=26..44)
    c.ellipse(33, 40, 11, 4.5, wh[3])
    c.poly([(24, 31), (37, 26), (43, 31), (42, 39), (28, 43), (23, 38)], st[2])
    # Visible 3/4 top bevel of fallen shaft
    c.poly([(24, 31), (37, 26), (42, 30), (28, 35)], st[5])
    # Broken cross-section end facing left-front
    c.poly([(24, 31), (28, 35), (28, 43), (23, 38)], st[4])
    c.rect(25, 34, 27, 39, kr[3])
    # Carved rune groove on fallen side
    c.line(30, 35, 39, 32, kr[2])
    c.line(30, 36, 39, 33, kr[2])
    # Snow blanket draped over fallen pillar & rubble chunks
    c.poly([(29, 29), (38, 26), (41, 29), (32, 32)], wh[6])
    c.hline(31, 39, 30, wh[4])
    c.ellipse(34, 42, 9, 2, wh[5])
    c.hline(29, 39, 42, wh[6])
    # Small stone rubble shards
    c.rect(20, 41, 23, 43, st[3])
    c.px(21, 41, wh[5])

    c.outline_silhouette(R["ink"][0])

    # Glowing rune on stump + faintly flickering cracked rune on fallen piece
    draw_futhark_glyph(c, 12, 23, 4, fl[5], tl[2], wh[6])
    c.px(13, 19, tl[5])
    c.px(14, 20, fl[6])
    # Faint glow on fallen top
    c.line(31, 35, 34, 34, tl[4])
    c.px(33, 34, fl[5])
    c.px(37, 33, gl[5])
    c.px(38, 32, tl[4])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-run-way (2x3 = 32x48, Class A)
# Carved frost-stone beacon obelisk topped with a hovering pale-cyan aurora crystal.
# ---------------------------------------------------------------------------
def make_run_way() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]

    # Base plinth & snow rim (y=36..45)
    c.chamfer_rect(5, 38, 26, 45, 2, st[1])
    c.chamfer_rect(6, 36, 25, 42, 2, st[4])
    c.hline(8, 23, 36, st[6])
    c.ellipse(15.5, 44, 9, 1.8, wh[5])
    c.hline(9, 22, 44, wh[6])

    # Carved obelisk shaft (x=9..22, y=22..38)
    c.rect(9, 22, 22, 38, st[3])
    c.rect(9, 22, 11, 38, st[5])
    c.rect(20, 22, 22, 38, st[1])
    c.rect(13, 25, 18, 36, kr[2])

    # Crowned 3/4 cradle prongs at top of obelisk (y=17..23)
    c.chamfer_rect(7, 20, 24, 24, 1, st[4])
    c.hline(8, 23, 20, wh[5])
    # Left & right stone prongs curving upward
    c.poly([(7, 21), (9, 15), (11, 16), (10, 21)], st[5])
    c.poly([(24, 21), (22, 15), (20, 16), (21, 21)], st[2])

    # Hovering pale-cyan multifaceted aurora crystal (x=11..20, y=4..17)
    c.poly([(15, 4), (16, 4), (20, 10), (16, 17), (15, 17), (11, 10)], gl[4])
    # Left-top bright facet
    c.poly([(15, 4), (15, 17), (11, 10)], gl[6])
    # Right deeper facet
    c.poly([(16, 4), (20, 10), (16, 17)], gl[3])

    c.outline_silhouette(R["ink"][0])

    # Brilliant speculars & shaft aurora rune AFTER outlining
    c.vline(15, 6, 14, wh[6])
    c.px(14, 9, wh[6])
    c.px(16, 10, fl[6])
    c.px(17, 11, tl[5])
    c.px(13, 10, fl[6])
    # Energy beam motes between cradle and crystal
    c.px(15, 19, fl[6])
    c.px(16, 19, wh[6])
    draw_futhark_glyph(c, 13, 27, 2, fl[6], tl[2], wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-run-tbl (3x2 = 48x32, Class B)
# Slanted snow-rimmed limestone lectern slab carved with intricate glowing Norse script.
# ---------------------------------------------------------------------------
def make_run_tbl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    cn = R["concrete"]
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]

    # Twin carved limestone base pedestals & lower shelf (y=17..29)
    c.chamfer_rect(7, 22, 40, 29, 2, st[1])
    c.chamfer_rect(8, 21, 39, 26, 2, cn[2])
    c.rect(10, 16, 17, 25, cn[3])
    c.rect(30, 16, 37, 25, cn[2])
    c.rect(18, 18, 29, 24, st[1])
    # Snowdrifts at feet
    c.ellipse(13, 28, 6, 1.8, wh[5])
    c.ellipse(34, 28, 6, 1.8, wh[4])

    # Slanted wide limestone reading tablet in 3/4 view (x=5..42, y=4..20)
    # Top stone thickness lip (y=4..6) + angled face (y=6..18) + front lip thickness (y=18..20)
    c.poly([(8, 4), (39, 4), (43, 17), (43, 20), (4, 20), (4, 17)], cn[2])
    c.poly([(8, 4), (39, 4), (43, 17), (4, 17)], cn[4])
    c.hline(8, 39, 4, cn[6])
    c.hline(5, 42, 17, cn[5])
    c.rect(5, 18, 42, 19, st[2])
    # Recessed dark slate inscription bed on slanted slab
    c.poly([(10, 6), (37, 6), (40, 15), (7, 15)], kr[2])
    # Central divider rib
    c.vline(23, 6, 15, cn[3])
    c.vline(24, 6, 15, st[1])

    # Snow crust along top-left corner of tablet
    c.poly([(7, 4), (17, 4), (14, 7), (6, 8)], wh[6])
    c.hline(7, 14, 6, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Glowing Norse script lines & rune compass circle AFTER outlining
    for ry, x0, x1 in ((8, 12, 20), (10, 11, 21), (12, 10, 20), (14, 11, 18)):
        for rx in range(x0, x1 + 1, 2):
            c.px(rx, ry, fl[6] if (rx + ry) % 4 == 0 else tl[5])
            c.px(rx + 1, ry, tl[2])
    # Right tablet page: circular rune diagram + script
    c.ellipse_ring(31, 10, 4, 3, fl[5], steps=24)
    c.px(31, 10, wh[6])
    c.hline(27, 36, 14, tl[5])
    c.px(29, 14, wh[6])
    c.px(34, 14, fl[6])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-run-bnd (3x3 = 48x48, Class A)
# Pair of narrow carved granite obelisks linked by faint shimmering cyan energy sparks.
# ---------------------------------------------------------------------------
def make_run_bnd() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]

    # Draw left (x=4..16) and right (x=31..43) ward obelisks
    for ox in (4, 31):
        # Stepped plinth
        c.chamfer_rect(ox - 1, 37, ox + 13, 44, 2, st[1])
        c.chamfer_rect(ox, 35, ox + 12, 41, 2, st[4])
        c.hline(ox + 1, ox + 11, 35, st[6])
        # Narrow tapering shaft (y=13..36)
        c.rect(ox + 2, 13, ox + 10, 36, st[3])
        c.rect(ox + 2, 13, ox + 4, 36, st[5])
        c.rect(ox + 9, 13, ox + 10, 36, st[1])
        # Pyramidal apex (y=6..13)
        c.poly([(ox + 6, 6), (ox + 10, 13), (ox + 2, 13)], st[3])
        c.poly([(ox + 6, 6), (ox + 6, 13), (ox + 2, 13)], st[5])
        # Recessed rune groove
        c.rect(ox + 5, 15, ox + 7, 33, kr[2])
        # Snow cap & foot drift
        c.line(ox + 2, 12, ox + 6, 6, wh[6])
        c.hline(ox + 2, ox + 9, 43, wh[5])

    # Shimmering ward tether bridge connecting the two obelisks (x=15..32, y=18..27)
    # Draw crisp energy arc core before outline? No—if outlined with ink[0], thin 1px sparks get chunky.
    # Let's outline the stone obelisks FIRST, then render luminous multi-tone cyan/teal energy arcs!
    c.outline_silhouette(R["ink"][0])

    # Obelisk rune cores
    for ox in (4, 31):
        c.vline(ox + 6, 17, 31, tl[4])
        for ry in (18, 22, 26, 30):
            c.px(ox + 6, ry, fl[6])
            c.px(ox + 5, ry, tl[3])
        c.px(ox + 6, 22, wh[6])

    # Shimmering cyan-emerald ward arcs between x=15 and x=32
    for x in range(15, 33):
        t = (x - 15) / 17.0
        ya = int(round(22 - 3.0 * math.sin(math.pi * t)))
        yb = int(round(23 + 2.5 * math.sin(math.pi * t)))
        c.px(x, ya - 1, tl[1])
        c.px(x, ya, fl[6] if x % 2 == 0 else gl[6])
        if x in (19, 23, 24, 28):
            c.px(x, ya, wh[6])
        c.px(x, yb, tl[4] if x % 2 == 1 else gl[4])
        c.px(x, yb + 1, tl[1])
    # Floating ward spark diamond at midpoint (23..24, 21..22)
    c.px(23, 21, wh[6])
    c.px(24, 21, fl[6])
    c.px(23, 22, fl[5])
    c.px(24, 22, gl[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-run-ser (3x3 = 48x48, Class A)
# Circular carved stone stele framed by a biting serpent knotwork ring glowing teal.
# ---------------------------------------------------------------------------
def make_run_ser() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    tl = R["teal"]
    fl = R["foliage"]
    gl = R["glass"]

    # Wide stepped granite pedestal cradling the circular stele (y=35..45)
    c.chamfer_rect(7, 38, 40, 45, 2, st[1])
    c.chamfer_rect(8, 36, 39, 42, 2, st[4])
    c.hline(10, 37, 36, st[6])
    # Side stone cheek blocks clasping disc
    c.rect(9, 32, 15, 38, st[3])
    c.rect(32, 32, 38, 38, st[2])

    # Circular stone disc stele with 3/4 depth rim (cx=23.5, cy=21)
    # Back-right 3/4 stone thickness offset
    c.ellipse(25, 21, 15.5, 15.5, st[1])
    # Main front granite disc
    c.ellipse(23, 21, 15.5, 15.5, st[3])
    # Top-left lit outer bevel
    for ang_deg in range(135, 315, 3):
        rad = math.radians(ang_deg)
        bx = int(round(23 + 15.0 * math.cos(rad)))
        by = int(round(21 + 15.0 * math.sin(rad)))
        c.px(bx, by, st[5])

    # Carved ouroboros Jormungandr serpent knotwork ring (r=11..14)
    for y in range(6, 37):
        for x in range(8, 39):
            dist = math.hypot(x - 23, y - 21)
            if 10.8 <= dist <= 13.8:
                ang = math.atan2(y - 21, x - 23)
                seg = int((ang + math.pi) * 9.0) % 2
                c.px(x, y, st[4] if seg == 0 else st[2])
            elif dist < 10.8:
                c.px(x, y, kr[2])

    # Jormungandr serpent head at top-center biting tail (x=20..27, y=7..11)
    c.rect(20, 7, 26, 11, st[5])
    c.px(25, 8, st[2])
    c.px(27, 9, st[4])

    # Snow cap draped along upper-left curve of disc & base snow
    for ang_deg in range(215, 305, 3):
        rad = math.radians(ang_deg)
        sx = int(round(23 + 15.2 * math.cos(rad)))
        sy = int(round(21 + 15.2 * math.sin(rad)))
        c.px(sx, sy, wh[6])
        c.px(sx, sy + 1, wh[4])
    c.ellipse(12, 43, 5, 1.5, wh[5])
    c.ellipse(35, 43, 5, 1.5, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Glowing teal serpent eye, inner rune ring & Yggdrasil sigil AFTER outlining
    c.px(22, 8, fl[6])
    c.px(23, 8, wh[6])
    # Inner glowing rune ring (r=9)
    for i in range(16):
        ang = 2.0 * math.pi * i / 16.0
        rx = int(round(23 + 8.6 * math.cos(ang)))
        ry = int(round(21 + 8.6 * math.sin(ang)))
        c.px(rx, ry, fl[5] if i % 2 == 0 else tl[4])
    # Central glowing Valknut / Yggdrasil rune emblem
    draw_futhark_glyph(c, 21, 18, 2, fl[6], tl[2], wh[6])
    c.px(23, 21, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-run-brz (2x3 = 32x48, Class A)
# Ancient carved stone pedestal brazier burning with cold luminous cyan-blue spirit fire.
# ---------------------------------------------------------------------------
def make_run_brz() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    wh = R["white"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]

    # Stepped granite base plinth (y=36..45)
    c.chamfer_rect(5, 38, 26, 45, 2, st[1])
    c.chamfer_rect(6, 36, 25, 42, 2, st[4])
    c.hline(8, 23, 36, st[6])
    c.hline(9, 22, 44, wh[5])

    # Carved rune pedestal shaft (x=10..21, y=26..37)
    c.rect(10, 26, 21, 37, st[3])
    c.rect(10, 26, 12, 37, st[5])
    c.rect(19, 26, 21, 37, st[1])
    c.rect(13, 28, 18, 35, kr[2])

    # Wide iron-and-granite brazier bowl in 3/4 view (x=4..27, y=18..26)
    c.poly([(4, 20), (27, 20), (23, 26), (8, 26)], sl[2])
    c.poly([(4, 20), (13, 20), (11, 26), (8, 26)], sl[4])
    # 3/4 elliptical bowl rim & dark ember basin
    c.ellipse(15.5, 19.5, 11.5, 3.2, sl[4])
    c.ellipse(15.5, 19.5, 9.5, 2.2, kr[1])
    # Iron corner spikes on rim
    for sx in (5, 11, 20, 26):
        c.vline(sx, 18, 21, sl[5] if sx < 16 else sl[2])

    # Cold cyan-blue spirit fire tongues rising from basin (y=4..19)
    # Outer deep blue flame silhouette
    c.poly([(9, 19), (8, 14), (11, 9), (13, 12), (15, 3), (18, 8), (20, 6), (23, 13), (22, 19)], bl[2])
    c.poly([(10, 19), (10, 13), (12, 10), (15, 5), (18, 10), (21, 14), (20, 19)], gl[4])

    c.outline_silhouette(R["ink"][0])

    # Luminous inner flame tongues, white-hot spirit core & pedestal rune AFTER outlining
    c.poly([(11, 19), (12, 13), (15, 7), (18, 12), (19, 19)], gl[5])
    c.poly([(13, 19), (14, 13), (15, 10), (17, 14), (18, 19)], fl[6])
    c.vline(15, 13, 19, wh[6])
    c.vline(16, 15, 19, wh[6])
    c.px(12, 15, wh[6])
    c.px(19, 11, gl[6])
    c.px(15, 6, gl[6])
    # Pedestal glowing rune
    c.vline(15, 29, 34, fl[6])
    c.px(14, 30, tl[4])
    c.px(16, 32, tl[4])
    c.px(15, 31, wh[6])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-run-wll (3x3 = 48x48, Class A, hang=True)
# Rectangular frost-etched granite tablet inlaid with glowing Elder Futhark runes.
# ---------------------------------------------------------------------------
def make_run_wll() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    kr = R["kuro"]
    sl = R["steel"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]

    # Wall-mounted stone plaque (x=5..42, y=6..40) — no floor shadow (hang=True)
    # 3/4 top stone ledge thickness (y=6..8) + chiseled tablet body (y=8..40)
    c.chamfer_rect(5, 6, 42, 40, 2, st[2])
    c.chamfer_rect(5, 6, 41, 38, 2, st[4])
    c.hline(7, 40, 6, st[6])
    c.vline(5, 8, 37, st[5])
    c.hline(7, 40, 39, st[1])
    c.vline(42, 8, 38, st[1])

    # Carved inner molding & dark slate rune field (x=9..38, y=11..35)
    c.frame(8, 10, 39, 36, st[2])
    c.rect(9, 11, 38, 35, kr[1])
    # Horizontal stone register dividers
    c.hline(9, 38, 19, st[2])
    c.hline(9, 38, 27, st[2])

    # Forged dark-iron wall mounting brackets & rivets at 4 corners
    for bx, by in ((5, 9), (39, 9), (5, 34), (39, 34)):
        c.rect(bx, by, bx + 3, by + 3, sl[2])
        c.px(bx + 1, by + 1, sl[5])

    # Frost dust on upper rim & small hanging icicles under bottom lip (y=40..44)
    c.hline(8, 22, 7, wh[6])
    c.hline(9, 19, 8, wh[4])
    for ix, ilen in ((11, 3), (15, 2), (33, 4), (36, 2)):
        c.vline(ix, 40, 40 + ilen, gl[5])
        c.px(ix, 40, wh[5])

    c.outline_silhouette(R["ink"][0])

    # Glowing inlaid Elder Futhark runes in 3 rows AFTER outlining
    for col_idx, gx in enumerate((11, 18, 25, 32)):
        draw_futhark_glyph(c, gx, 12, (col_idx + 0) % 6, fl[6], tl[2], wh[6])
        draw_futhark_glyph(c, gx, 20, (col_idx + 2) % 6, tl[5], tl[1], fl[6])
        draw_futhark_glyph(c, gx, 28, (col_idx + 4) % 6, fl[5], tl[2], wh[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-run-mon", 3, 4, "Class A", make_run_mon),
    ("sn-w03-run-arc", 4, 4, "Class A", make_run_arc),
    ("sn-w03-run-tri", 3, 3, "Class A", make_run_tri),
    ("sn-w03-run-brk", 3, 3, "Class A", make_run_brk),
    ("sn-w03-run-way", 2, 3, "Class A", make_run_way),
    ("sn-w03-run-tbl", 3, 2, "Class B", make_run_tbl),
    ("sn-w03-run-bnd", 3, 3, "Class A", make_run_bnd),
    ("sn-w03-run-ser", 3, 3, "Class A", make_run_ser),
    ("sn-w03-run-brz", 2, 3, "Class A", make_run_brz),
    ("sn-w03-run-wll", 3, 3, "Class A (hang)", make_run_wll),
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
    cell_w, cell_h = 336, 420
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 22, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN03 Glacier Aurora Runes - Batch sn03_b01 Glowing Aurora Runestones (4x QA | snow-north.json)",
        fill=(228, 240, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(22, 32, 48, 255),
            outline=(58, 78, 104, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 312
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (34, 46, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(44, 58, 78, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(64, 84, 110, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(64, 84, 110, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(92, 118, 148, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(30, 42, 60, 255), outline=(96, 124, 156, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("sn-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 46), f"{idx + 1}. {short_id}", fill=(230, 242, 252, 255))
        draw.text((x0 + 12, y0 + cell_h - 28), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 180, 206, 255))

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

    verify_against_catalog("sn03_b01", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
