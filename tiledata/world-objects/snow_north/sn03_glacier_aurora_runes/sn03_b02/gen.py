#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN03 batch sn03_b02.

Slug: sn03_glacier_aurora_runes / Batch: sn03_b02
Title: 빙하 수정 첨탑·청빙 기둥·얼음 아치·빙정 군락 (10)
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


def draw_crystal_prism(
    c: Canvas,
    ax: float,
    ay: float,
    bx: float,
    by: float,
    half_w: float,
    c_lit: RGBA,
    c_mid: RGBA,
    c_shd: RGBA,
    c_top: RGBA,
) -> tuple[int, int]:
    """Draw a 3-faceted hexagonal crystal prism from tip (ax,ay) to base (bx,by)."""
    dx = bx - ax
    dy = by - ay
    length = max(math.hypot(dx, dy), 1.0)
    # Perpendicular vector
    px_v = -dy / length
    py_v = dx / length
    shoulder_t = min(0.24, 6.0 / length)
    sx = ax + dx * shoulder_t
    sy = ay + dy * shoulder_t

    l_sh = (sx - px_v * half_w, sy - py_v * half_w)
    c_sh = (sx - px_v * (half_w * 0.15), sy - py_v * (half_w * 0.15) + 2.0)
    r_sh = (sx + px_v * half_w, sy + py_v * half_w)

    l_bs = (bx - px_v * (half_w * 1.08), by - py_v * (half_w * 1.08))
    c_bs = (bx - px_v * (half_w * 0.1), by - py_v * (half_w * 0.1) + 1.5)
    r_bs = (bx + px_v * (half_w * 1.08), by + py_v * (half_w * 1.08))

    # Left lit facet, right shadow facet, top-left pyramidal cap, top-right cap
    c.poly([l_sh, c_sh, c_bs, l_bs], c_lit)
    c.poly([c_sh, r_sh, r_bs, c_bs], c_shd)
    c.poly([(ax, ay), c_sh, l_sh], c_top)
    c.poly([(ax, ay), r_sh, c_sh], c_mid)
    return int(round(c_sh[0])), int(round(c_sh[1]))


# ---------------------------------------------------------------------------
# 1. sn-w03-cry-spr (3x5 = 48x80, Class A)
# Towering multifaceted translucent cyan-blue ice crystal spire radiating bright specular highlights.
# ---------------------------------------------------------------------------
def make_cry_spr() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]

    # Dark fjord rock & snowdrift base mound (y=62..76)
    c.ellipse(24, 70, 19, 6.5, kr[2])
    c.ellipse(24, 69, 17, 5.5, st[2])
    c.ellipse(22, 68, 15, 4.0, wh[4])

    # Back secondary angled crystal shards
    draw_crystal_prism(c, 8, 41, 16, 68, 4.2, gl[5], gl[3], bl[2], cw[5])
    draw_crystal_prism(c, 40, 44, 32, 69, 4.0, gl[4], bl[3], bl[1], gl[5])

    # Towering central hexagonal glacier crystal spire (y=3..71)
    # 3 distinct vertical faces + faceted pyramid crown (y=3..18)
    c.poly([(24, 3), (33, 18), (34, 70), (14, 70), (15, 18)], gl[4])
    # Left bright facet
    c.poly([(24, 3), (21, 18), (20, 70), (14, 70), (15, 18)], gl[5])
    c.poly([(24, 3), (21, 18), (15, 18)], cw[5])
    # Center translucent aurora-tinted facet
    c.poly([(21, 18), (27, 19), (28, 70), (20, 70)], gl[4])
    c.poly([(24, 3), (27, 19), (21, 18)], gl[6])
    # Right deep sapphire refraction facet
    c.poly([(24, 3), (33, 18), (34, 70), (28, 70), (27, 19)], bl[3])
    c.poly([(30, 18), (33, 18), (34, 70), (31, 70)], bl[2])

    # Internal diagonal refraction bands inside central spire
    for ry in (24, 36, 48, 58):
        c.line(16, ry + 3, 27, ry - 3, gl[6])
        c.line(21, ry + 2, 32, ry - 3, tl[4])
        c.line(22, ry + 3, 32, ry - 2, fl[4])

    # Foreground short crystal clusters & snowdrifts overlapping spire root
    draw_crystal_prism(c, 13, 54, 18, 73, 3.6, gl[6], gl[4], bl[3], wh[6])
    draw_crystal_prism(c, 34, 56, 29, 73, 3.4, gl[5], gl[3], bl[2], cw[5])
    c.ellipse(15, 73, 8, 2.5, wh[5])
    c.ellipse(32, 74, 8, 2.2, wh[4])
    c.hline(10, 21, 73, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Razor-crisp specular ridge highlights & inner aurora core AFTER outlining
    c.line(24, 4, 21, 18, wh[6])
    c.vline(21, 18, 66, wh[6])
    c.line(24, 5, 27, 19, cw[5])
    c.vline(27, 19, 64, gl[6])
    # Aurora emerald heart glow deep inside crystal
    for ay in range(28, 56, 2):
        c.px(24, ay, fl[6] if ay % 4 == 0 else fl[5])
        c.px(23, ay + 1, tl[4])
    # Star-like glint on upper ridge
    c.hline(19, 23, 18, wh[6])
    c.vline(21, 16, 20, wh[6])
    c.px(9, 43, wh[6])
    c.px(14, 56, wh[6])
    return c


# ---------------------------------------------------------------------------
# 2. sn-w03-cry-clt (3x3 = 48x48, Class A)
# Tight bouquet of sharp hexagonal pale-cyan and white frost crystals bursting from rock.
# ---------------------------------------------------------------------------
def make_cry_clt() -> Canvas:
    c = Canvas(3, 3)  # 48x48
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Dark frosted rock base (y=33..44)
    c.ellipse(24, 39, 18, 5.5, kr[2])
    c.ellipse(24, 38, 16, 4.5, st[3])

    # 5 bursting hexagonal crystal prisms at dramatic radial angles
    r1 = draw_crystal_prism(c, 15, 11, 20, 38, 4.0, gl[5], gl[4], bl[3], wh[5])
    r2 = draw_crystal_prism(c, 33, 13, 28, 38, 4.0, gl[5], gl[3], bl[2], cw[5])
    r0 = draw_crystal_prism(c, 24, 4, 24, 39, 4.8, gl[6], gl[4], bl[3], wh[6])
    r3 = draw_crystal_prism(c, 6, 22, 16, 40, 3.5, cw[5], gl[4], bl[3], wh[6])
    r4 = draw_crystal_prism(c, 41, 24, 31, 40, 3.5, gl[5], bl[3], bl[1], cw[5])
    # Small foreground crystal bud
    r5 = draw_crystal_prism(c, 22, 24, 23, 42, 3.2, cw[5], gl[5], gl[3], wh[6])

    # Snowdrifts banking rock & crystal roots
    c.ellipse(13, 41, 7, 2.2, wh[5])
    c.ellipse(34, 42, 7, 2.0, wh[4])
    c.hline(9, 17, 41, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Specular facet ridges AFTER outlining
    c.vline(r0[0], r0[1], 36, wh[6])
    c.line(24, 5, r0[0], r0[1], wh[6])
    c.line(15, 12, r1[0], r1[1], wh[6])
    c.line(33, 14, r2[0], r2[1], cw[5])
    c.px(r3[0], r3[1], wh[6])
    c.px(r4[0], r4[1], cw[5])
    c.px(r5[0], r5[1], wh[6])
    c.px(24, 21, fl[6])
    c.px(24, 27, fl[5])
    return c


# ---------------------------------------------------------------------------
# 3. sn-w03-cry-pil (2x4 = 32x64, Class A)
# Fluted crystalline glacial pillar capped with carved snow-stone capital and frost rings.
# ---------------------------------------------------------------------------
def make_cry_pil() -> Canvas:
    c = Canvas(2, 4)  # 32x64
    st = R["stone"]
    cn = R["concrete"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Stepped carved snow-stone pedestal base (y=49..60)
    c.chamfer_rect(4, 52, 27, 60, 2, st[1])
    c.chamfer_rect(5, 49, 26, 57, 2, cn[3])
    c.chamfer_rect(6, 47, 25, 53, 1, cn[4])
    c.hline(7, 24, 47, wh[5])
    c.hline(7, 23, 59, wh[5])

    # Fluted crystalline glacial column shaft (x=8..23, y=15..48)
    c.rect(8, 15, 23, 48, gl[4])
    # Vertical crystal flutes from left (brightest) to right (deep sapphire)
    c.rect(8, 15, 10, 48, gl[6])
    c.vline(11, 15, 48, gl[3])
    c.rect(12, 15, 14, 48, gl[5])
    c.vline(15, 15, 48, gl[3])
    c.rect(16, 15, 18, 48, gl[4])
    c.vline(19, 15, 48, bl[3])
    c.rect(20, 15, 23, 48, bl[2])

    # Two carved frost-stone collar rings clasping the crystal shaft
    for ry in (26, 38):
        c.rect(7, ry, 24, ry + 2, cn[2])
        c.hline(7, 23, ry, cn[5])
        c.hline(8, 16, ry, wh[6])

    # Carved Nordic snow-stone capital with 3/4 top abacus plane (x=4..27, y=5..16)
    c.chamfer_rect(4, 5, 27, 11, 2, cn[5])
    c.chamfer_rect(4, 10, 27, 14, 1, cn[3])
    c.rect(6, 14, 25, 16, st[2])
    c.rect(22, 9, 27, 14, st[2])
    # Snow cap perched on capital top plane
    c.chamfer_rect(6, 5, 24, 8, 1, wh[5])
    c.hline(7, 22, 6, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Specular crystal flute highlights & inner aurora shimmer AFTER outlining
    c.vline(9, 17, 25, wh[6])
    c.vline(9, 29, 37, wh[6])
    c.vline(9, 41, 46, wh[6])
    c.vline(13, 18, 25, cw[5])
    c.vline(13, 30, 37, cw[5])
    c.px(15, 21, fl[6])
    c.px(16, 33, fl[6])
    c.px(15, 44, fl[5])
    return c


# ---------------------------------------------------------------------------
# 4. sn-w03-cry-arc (4x4 = 64x64, Class A)
# Ornate curved archway of fused turquoise ice crystals framing a shimmering frost threshold.
# ---------------------------------------------------------------------------
def make_cry_arc() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]

    # Shimmering frost-stone threshold steps (x=5..58, y=51..60)
    c.chamfer_rect(5, 52, 58, 60, 2, st[1])
    c.chamfer_rect(6, 50, 57, 57, 2, st[4])
    c.hline(8, 55, 50, wh[5])
    # Glowing crystal threshold inlay strip between jambs
    c.rect(20, 52, 43, 55, gl[3])
    c.hline(21, 42, 53, gl[5])

    # Left & Right crystal pillar clusters (y=20..55)
    for side, px0 in ((-1, 7), (1, 44)):
        c.chamfer_rect(px0 - 1, 47, px0 + 13, 56, 2, st[2])
        c.hline(px0, px0 + 12, 47, wh[5])
        draw_crystal_prism(c, px0 + 6, 17, px0 + 6, 50, 5.2, gl[5], gl[4], bl[3], cw[5])
        # Outer diagonal buttress shard
        ox = px0 - 2 if side < 0 else px0 + 14
        bx = px0 + 2 if side < 0 else px0 + 10
        draw_crystal_prism(c, ox, 29, bx, 51, 3.4, gl[6] if side < 0 else gl[4], gl[3], bl[2], wh[6])

    # Curved archway of fused turquoise & ice-blue crystal segments (y=5..25)
    arch_nodes = [
        (13, 21, 6, 13),
        (19, 15, 16, 6),
        (26, 12, 24, 4),
        (31.5, 11, 31.5, 3),
        (37, 12, 39, 4),
        (44, 15, 47, 6),
        (50, 21, 57, 13),
    ]
    # Fused crystal arch body
    for i in range(len(arch_nodes) - 1):
        x1, y1, _, _ = arch_nodes[i]
        x2, y2, _, _ = arch_nodes[i + 1]
        c.poly([(x1, y1 - 5), (x2, y2 - 5), (x2, y2 + 5), (x1, y1 + 5)], gl[4] if i < 4 else bl[3])
        c.poly([(x1, y1 - 5), (x2, y2 - 5), (x2, y2), (x1, y1)], gl[6] if i < 4 else gl[5])
    # Spiky crystal finials radiating from arch crown
    for bx, by, tx, ty in arch_nodes:
        draw_crystal_prism(c, tx, ty, bx, by + 2, 3.0, gl[6], tl[4], bl[3], wh[6])

    # Hanging icicle teeth under arch soffit
    for ix, iy, ilen in ((21, 20, 4), (25, 17, 3), (31, 16, 5), (38, 17, 3), (42, 20, 4)):
        c.vline(ix, iy, iy + ilen, gl[5])
        c.px(ix, iy, wh[6])

    # Snow pockets at feet
    c.ellipse(12, 56, 6, 2.2, wh[5])
    c.ellipse(51, 56, 6, 2.2, wh[4])

    c.outline_silhouette(R["ink"][0])

    # Specular crystal facets & turquoise aurora glow AFTER outlining
    for bx, by, tx, ty in arch_nodes:
        c.line(int(tx), int(ty) + 1, int(bx), int(by), wh[6])
        c.px(int(bx), int(by), fl[6])
    c.vline(12, 23, 45, wh[6])
    c.vline(49, 23, 45, cw[5])
    c.hline(23, 40, 53, fl[6])
    c.px(31, 53, wh[6])
    return c


# ---------------------------------------------------------------------------
# 5. sn-w03-cry-orb (2x3 = 32x48, Class A)
# Carved frost pedestal suspending a radiant faceted ice sphere ringed by tiny crystals.
# ---------------------------------------------------------------------------
def make_cry_orb() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    cn = R["concrete"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]
    tl = R["teal"]

    # Carved frost-stone chalice pedestal (y=26..45)
    c.chamfer_rect(5, 38, 26, 45, 2, st[1])
    c.chamfer_rect(6, 36, 25, 42, 2, cn[3])
    c.hline(8, 23, 36, wh[5])
    c.rect(10, 29, 21, 37, cn[2])
    c.rect(10, 29, 12, 37, cn[4])
    c.rect(14, 30, 17, 36, kr[2])
    # Concave 3/4 cradle dish at top of pedestal (y=25..29)
    c.ellipse(15.5, 27, 9.5, 2.8, cn[4])
    c.ellipse(15.5, 27, 7.0, 1.8, gl[3])

    # Radiant faceted floating ice sphere (cx=15.5, cy=14, r=7.5)
    c.ellipse(15.5, 14, 7.5, 7.5, bl[2])
    c.ellipse(15.0, 13.5, 6.5, 6.5, gl[4])
    c.ellipse(14.0, 12.5, 4.8, 4.8, gl[5])
    c.ellipse(13.0, 11.5, 2.8, 2.8, gl[6])
    # Geodesic facet lattice lines across sphere
    c.line(10, 14, 21, 14, gl[3])
    c.line(15, 8, 15, 20, gl[3])
    c.line(11, 10, 20, 18, bl[3])

    # Tiny orbiting crystal shards on left & right flanks of sphere (connected cleanly or bold 3x5 shards)
    c.poly([(3, 14), (5, 11), (7, 14), (5, 17)], gl[6])
    c.poly([(24, 14), (26, 11), (28, 14), (26, 17)], gl[5])

    c.outline_silhouette(R["ink"][0])

    # Brilliant speculars, front orbit motes & pedestal glow AFTER outlining
    c.rect(12, 10, 13, 11, wh[6])
    c.px(14, 10, cw[5])
    c.px(15, 14, fl[6])
    c.px(16, 14, fl[5])
    c.px(5, 13, wh[6])
    c.px(26, 13, wh[6])
    # Front-crossing orbit crystal glint across sphere equator
    c.hline(11, 12, 16, wh[6])
    c.hline(18, 19, 15, fl[6])
    # Pedestal rune & upward levitation glow
    c.hline(13, 18, 27, fl[6])
    c.vline(15, 31, 35, fl[6])
    c.px(15, 33, wh[6])
    return c


# ---------------------------------------------------------------------------
# 6. sn-w03-cry-flw (2x2 = 32x32, Class B)
# Delicate geometric six-petaled crystalline frost lotus blooming on dark stone.
# ---------------------------------------------------------------------------
def make_cry_flw() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Dark basalt stone & frost cushion base (y=17..28)
    c.ellipse(15.5, 22, 12.5, 6.0, kr[2])
    c.ellipse(15.5, 21, 11.0, 5.0, st[2])
    c.ellipse(13.5, 24, 6.0, 2.0, wh[4])

    # Six geometric faceted frost lotus petals radiating in 3/4 perspective from (15.5, 17)
    # Back-left, Back-center, Back-right
    c.poly([(15, 16), (7, 11), (8, 6), (13, 9)], gl[5])
    c.poly([(15.5, 16), (13, 9), (15.5, 4), (18, 9)], cw[5])
    c.poly([(16, 16), (18, 9), (23, 6), (24, 11)], gl[4])
    # Left & Right wide lateral petals
    c.poly([(15, 17), (5, 18), (3, 14), (9, 12)], gl[6])
    c.poly([(16, 17), (22, 12), (28, 14), (26, 18)], bl[3])
    # Front-left, Front-center, Front-right curling petals
    c.poly([(15, 18), (6, 23), (10, 26), (14, 21)], gl[5])
    c.poly([(16, 18), (17, 21), (21, 26), (25, 23)], bl[3])
    c.poly([(15.5, 17), (12, 22), (15.5, 27), (19, 22)], gl[4])
    c.poly([(15.5, 17), (12, 22), (15.5, 27)], gl[6])

    c.outline_silhouette(R["ink"][0])

    # Crisp geometric petal midribs & glowing aurora stamen core AFTER outlining
    c.line(15, 6, 15, 15, wh[6])
    c.line(9, 8, 14, 15, wh[6])
    c.line(22, 8, 17, 15, cw[5])
    c.line(5, 15, 13, 17, wh[6])
    c.line(26, 15, 18, 17, gl[6])
    c.line(15, 19, 15, 25, wh[6])
    # Glowing emerald-white lotus core
    c.rect(14, 15, 17, 18, fl[5])
    c.rect(15, 16, 16, 17, wh[6])
    return c


# ---------------------------------------------------------------------------
# 7. sn-w03-cry-wal (4x2 = 64x32, Class B)
# Jagged barricade row of angled translucent blue ice shards jutting upward.
# ---------------------------------------------------------------------------
def make_cry_wal() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    st = R["stone"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Frozen snow & ice ridge base spanning width (x=4..59, y=20..28)
    c.chamfer_rect(4, 21, 59, 28, 3, st[2])
    c.chamfer_rect(5, 21, 58, 26, 2, wh[4])

    # Back row of angled translucent ice barricade spikes
    back_shards = [
        (8, 8, 11, 24, 3.6),
        (20, 5, 21, 24, 4.2),
        (33, 4, 32, 24, 4.5),
        (45, 6, 43, 24, 4.2),
        (56, 9, 53, 24, 3.6),
    ]
    ridges: list[tuple[int, int, int, int]] = []
    for tx, ty, bx, by, hw in back_shards:
        rx, ry = draw_crystal_prism(c, tx, ty, bx, by, hw, gl[5], gl[4], bl[2], cw[5])
        ridges.append((tx, ty, rx, ry))

    # Front interlocking row of sharp ice shards
    front_shards = [
        (14, 10, 16, 26, 3.8),
        (26, 7, 26, 27, 4.2),
        (39, 8, 38, 27, 4.0),
        (50, 11, 48, 26, 3.6),
    ]
    for tx, ty, bx, by, hw in front_shards:
        rx, ry = draw_crystal_prism(c, tx, ty, bx, by, hw, gl[6], gl[4], bl[3], wh[6])
        ridges.append((tx, ty, rx, ry))

    # Foreground snowdrifts banking barricade base
    for sx in (11, 25, 39, 52):
        c.ellipse(sx, 26.5, 6.5, 2.0, wh[5])
        c.hline(sx - 4, sx + 4, 26, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Razor specular ridges & translucent cyan glints AFTER outlining
    for idx, (tx, ty, rx, ry) in enumerate(ridges):
        col = wh[6] if idx >= 5 else cw[5]
        c.line(tx, ty + 1, rx, ry, col)
        c.vline(rx, ry, min(24, ry + 8), col)
    for gx in (20, 26, 33, 39):
        c.px(gx, 18, fl[6])
    return c


# ---------------------------------------------------------------------------
# 8. sn-w03-cry-chd (3x2 = 48x32, Class B)
# Frosted granite rock seam sparkling with embedded cyan ice-crystal veins.
# ---------------------------------------------------------------------------
def make_cry_chd() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    st = R["stone"]
    kr = R["kuro"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    tl = R["teal"]
    fl = R["foliage"]

    # Rugged fjord granite rock outcrop in 3/4 view (x=4..43, y=6..28)
    # Dark front/right cliff mass
    c.poly([(9, 8), (24, 5), (38, 8), (43, 16), (41, 26), (26, 28), (7, 27), (4, 18)], st[2])
    # Broad 3/4 upper rock table plane (y=6..15)
    c.poly([(9, 8), (24, 5), (38, 8), (40, 14), (25, 16), (7, 14)], st[4])
    # Right shadow face
    c.poly([(26, 16), (40, 14), (43, 16), (41, 26), (26, 28)], st[1])
    c.poly([(35, 14), (43, 16), (41, 26), (34, 27)], kr[2])
    # Snow cap blanketing top-left rock shelf
    c.poly([(9, 8), (24, 5), (31, 7), (22, 11), (8, 12)], wh[5])
    c.line(10, 8, 24, 6, wh[6])

    # Small jutting crystal points emerging from seams
    draw_crystal_prism(c, 16, 4, 18, 14, 2.5, gl[6], gl[4], bl[3], wh[6])
    draw_crystal_prism(c, 33, 6, 31, 16, 2.4, gl[5], gl[3], bl[2], cw[5])
    # Loose crystal shards & snow on ground
    c.ellipse(12, 27, 6, 1.8, wh[5])
    c.poly([(37, 25), (40, 22), (42, 26)], gl[5])

    c.outline_silhouette(R["ink"][0])

    # Sparkling embedded cyan-emerald ice-crystal veins splitting rock seams AFTER outlining
    vein1 = [(11, 14), (14, 16), (17, 16), (19, 19), (22, 21), (24, 25)]
    vein2 = [(30, 14), (28, 17), (26, 18), (25, 21)]
    for vx, vy in vein1:
        c.px(vx, vy - 1, tl[2])
        c.px(vx, vy, fl[6] if (vx + vy) % 2 == 0 else gl[6])
        c.px(vx, vy + 1, bl[3])
    for vx, vy in vein2:
        c.px(vx, vy, gl[6])
        c.px(vx + 1, vy, tl[4])
    c.px(17, 16, wh[6])
    c.px(22, 21, wh[6])
    c.px(17, 6, wh[6])
    c.px(32, 8, wh[6])
    return c


# ---------------------------------------------------------------------------
# 9. sn-w03-cry-mir (2x3 = 32x48, Class A)
# Tall carved ice-rimmed mirror frame holding a gleaming pale-blue reflective surface.
# ---------------------------------------------------------------------------
def make_cry_mir() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    st = R["stone"]
    cn = R["concrete"]
    wh = R["white"]
    cw = R["coolwhite"]
    gl = R["glass"]
    bl = R["blue"]
    fl = R["foliage"]

    # Stepped granite plinth base (y=37..45)
    c.chamfer_rect(4, 39, 27, 45, 2, st[1])
    c.chamfer_rect(5, 37, 26, 42, 2, cn[3])
    c.hline(7, 24, 37, wh[5])
    c.hline(8, 23, 44, wh[5])

    # Tall arched stone & frost-crystal mirror frame (x=6..25, y=5..38)
    c.chamfer_rect(6, 9, 25, 38, 3, cn[2])
    c.chamfer_rect(6, 9, 23, 37, 3, cn[4])
    # Crown crystal finial at apex & side crystal spurs
    c.poly([(15, 3), (18, 9), (13, 9)], gl[6])
    c.poly([(5, 15), (7, 12), (7, 18)], gl[5])
    c.poly([(26, 15), (24, 12), (24, 18)], bl[3])

    # Gleaming pale-blue reflective mirror surface inside bezel (x=9..22, y=11..35)
    c.chamfer_rect(8, 10, 23, 36, 2, st[1])
    c.chamfer_rect(9, 11, 22, 35, 2, gl[4])
    # Vertical gradient sheen across mirror glass
    c.rect(10, 12, 15, 34, gl[5])
    c.rect(18, 12, 21, 34, gl[3])

    # Snow dust on upper-left shoulder of frame
    c.hline(8, 14, 8, wh[6])
    c.px(7, 9, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Diagonal mirror reflection streaks & crystal apex glint AFTER outlining
    c.line(10, 20, 18, 12, wh[6])
    c.line(10, 21, 19, 12, cw[5])
    c.line(11, 31, 21, 21, cw[5])
    c.line(14, 33, 21, 26, gl[6])
    c.px(15, 5, wh[6])
    c.px(15, 6, fl[6])
    c.px(15, 23, fl[6])
    return c


# ---------------------------------------------------------------------------
# 10. sn-w03-cry-ltn (1x3 = 16x48, Class A)
# Slender forged-iron and ice pole holding a glowing pale-teal crystal shard.
# ---------------------------------------------------------------------------
def make_cry_ltn() -> Canvas:
    c = Canvas(1, 3)  # 16x48
    sl = R["steel"]
    st = R["stone"]
    wh = R["white"]
    gl = R["glass"]
    tl = R["teal"]
    fl = R["foliage"]

    # Compact octagonal stone & iron base (x=3..12, y=38..45)
    c.chamfer_rect(3, 40, 12, 45, 1, st[1])
    c.chamfer_rect(4, 38, 11, 43, 1, sl[3])
    c.hline(5, 10, 38, wh[5])
    c.hline(4, 10, 44, wh[5])

    # Slender forged-iron & ice pole shaft (x=7..8, y=19..39)
    c.vline(7, 19, 39, sl[4])
    c.vline(8, 19, 39, sl[1])
    # Frost collar rings along pole
    for ry in (25, 32):
        c.hline(6, 9, ry, gl[5])
        c.px(6, ry, wh[6])

    # Forged-iron lantern cradle & pyramidal snow-dusted cap (x=3..12, y=5..19)
    c.hline(4, 11, 18, sl[3])
    c.hline(5, 10, 19, sl[2])
    # Cage bars + glowing crystal body inside (x=5..10, y=9..17)
    c.rect(5, 9, 10, 17, tl[3])
    c.vline(4, 9, 17, sl[3])
    c.vline(11, 9, 17, sl[1])
    # Pyramidal 3/4 lantern roof (y=4..9)
    c.poly([(7.5, 4), (12, 9), (3, 9)], sl[2])
    c.poly([(7.5, 4), (8, 9), (3, 9)], sl[4])
    c.line(4, 8, 7, 5, wh[6])

    c.outline_silhouette(R["ink"][0])

    # Radiant pale-teal crystal shard inside lantern cage AFTER outlining
    c.rect(6, 10, 9, 16, fl[5])
    c.vline(7, 10, 16, fl[6])
    c.vline(7, 12, 14, wh[6])
    c.px(8, 13, wh[6])
    c.px(6, 11, gl[6])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w03-cry-spr", 3, 5, "Class A", make_cry_spr),
    ("sn-w03-cry-clt", 3, 3, "Class A", make_cry_clt),
    ("sn-w03-cry-pil", 2, 4, "Class A", make_cry_pil),
    ("sn-w03-cry-arc", 4, 4, "Class A", make_cry_arc),
    ("sn-w03-cry-orb", 2, 3, "Class A", make_cry_orb),
    ("sn-w03-cry-flw", 2, 2, "Class B", make_cry_flw),
    ("sn-w03-cry-wal", 4, 2, "Class B", make_cry_wal),
    ("sn-w03-cry-chd", 3, 2, "Class B", make_cry_chd),
    ("sn-w03-cry-mir", 2, 3, "Class A", make_cry_mir),
    ("sn-w03-cry-ltn", 1, 3, "Class A", make_cry_ltn),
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
    cell_w, cell_h = 344, 448
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (14, 22, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SN03 Glacier Aurora Runes - Batch sn03_b02 Glacial Crystal Spires & Arches (4x QA | snow-north.json)",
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
        stage_zone_h = 326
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

    verify_against_catalog("sn03_b02", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
