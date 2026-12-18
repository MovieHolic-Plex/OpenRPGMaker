#!/usr/bin/env python3
"""1-Pass pixel-art generator for MC03 batch mc03_b02.

Slug: mc03_quad_plaza_transit_fest / Batch: mc03_b02
Title: 캠퍼스 사계절 수목·벚나무·은행나무·화단·잔디 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with clustered, multi-lobed, serrated organic foliage
(ZERO smooth ovals/circles/lollipop blobs), gnarled trunks with flared roots, and flat ground decals.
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
BATCH_KEY = "mc03_b02"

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
    """Crisp pixel-art canvas strictly locked to fable-city.json RGBA tuples."""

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
# Organic Botanical Primitives (Anchored to mc-c-city-tree-keyaki.png)
# Multi-lobed scalloped clusters, serrated leaf tips, furrowed bark & root flare
# ---------------------------------------------------------------------------
def draw_dappled_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """Two-step jagged dappled canopy contact shadow matching keyaki reference."""
    asp = R["asphalt"]
    ink = R["ink"]
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.buf[y, x, 3] != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.11 * math.sin(ang * 14.0 + seed) + 0.07 * math.cos(ang * 9.0 + seed * 1.7)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.78 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.02 + jag and ((x + y + seed) % 2 == 0):
                c.px(x, y, asp[0])


def draw_flared_trunk(
    c: Canvas,
    spine: list[tuple[float, float, float]],
    bark_cols: list[RGBA],
    seed: int = 1,
    lenticels: bool = False,
) -> None:
    """Draw a textured bark trunk along (cx, y, half_w) points with clawed root flare.

    bark_cols = [c_out, c_shd, c_mid, c_lit, c_hi]
    """
    c_out, c_shd, c_mid, c_lit, c_hi = bark_cols
    if len(spine) < 2:
        raise ValueError("Trunk spine needs >= 2 control points")
    for seg in range(len(spine) - 1):
        xa, ya, wa = spine[seg]
        xb, yb, wb = spine[seg + 1]
        yai, ybi = int(round(ya)), int(round(yb))
        if ybi < yai:
            yai, ybi = ybi, yai
            xa, xb = xb, xa
            wa, wb = wb, wa
        span = max(1, ybi - yai)
        is_root = seg == len(spine) - 2
        for y in range(yai, ybi + 1):
            t = (y - yai) / span
            st = 0.5 - 0.5 * math.cos(t * math.pi)
            wobble = 0.45 * math.sin(y * 0.30 + seed * 1.4)
            cx = xa + (xb - xa) * st + wobble
            hw = wa + (wb - wa) * (t * t if is_root else t)
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            w_px = max(1, x1 - x0)
            for x in range(x0, x1 + 1):
                if is_root and t > 0.78 and w_px >= 8:
                    rel = (x - cx) / max(1.0, hw)
                    if (0.22 < abs(rel) < 0.48 and t > 0.85) or (-0.10 < rel < 0.10 and t > 0.91):
                        continue
                if x == x0 or x == x1:
                    c.px(x, y, c_out)
                    continue
                u = (x - x0) / w_px
                furrow = ((x * 13 + (y // 2) * 7 + seed * 5) % 9) == 0
                horiz_mark = lenticels and ((y + seed) % 4 == 0) and (0.2 < u < 0.72)
                if horiz_mark:
                    col = c_hi if u < 0.45 else c_shd
                elif furrow:
                    col = c_shd if u > 0.35 else c_mid
                elif u < 0.25:
                    col = c_hi
                elif u < 0.54:
                    col = c_lit
                elif u < 0.78:
                    col = c_mid
                else:
                    col = c_shd
                c.px(x, y, col)


def draw_bough(
    c: Canvas,
    pts: list[tuple[float, float]],
    r_start: float,
    r_end: float,
    c_out: RGBA,
    c_mid: RGBA,
    c_lit: RGBA,
) -> None:
    """Tapering woody branch connecting trunk to upper foliage clusters."""
    n = len(pts)
    if n < 2:
        return
    for i in range(n - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.6))
        for s in range(steps + 1):
            gt = (i + s / steps) / (n - 1)
            px_f = x0 + (x1 - x0) * (s / steps)
            py_f = y0 + (y1 - y0) * (s / steps)
            rad = r_start + (r_end - r_start) * gt
            ix, iy = int(round(px_f)), int(round(py_f))
            ir = max(0, int(math.ceil(rad)))
            for dy in range(-ir, ir + 1):
                for dx in range(-ir, ir + 1):
                    d = math.hypot(dx, dy)
                    if d <= rad + 0.18:
                        if d >= rad - 0.45 and rad >= 0.9:
                            c.px(ix + dx, iy + dy, c_lit if (dx + dy < -0.4) else c_out)
                        elif dx + dy <= 0.0:
                            c.px(ix + dx, iy + dy, c_lit)
                        else:
                            c.px(ix + dx, iy + dy, c_mid)


def draw_foliage_lobe(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    spikiness: float = 0.30,
    flat_bottom: float = 0.14,
    light_bias: tuple[float, float] = (-0.35, -0.38),
) -> None:
    """Multi-tufted, serrated organic leaf/blossom cluster with deep underside crevices.

    cols = [c0_edge_dark, c1_deep_shd, c2_dark_mid, c3_mid, c4_lit, c5_sun_cap]
    """
    c0, c1, c2, c3, c4, c5 = cols
    pad = int(max(rx, ry) * 0.48) + 3
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad))

    p1 = (seed * 1.79) % 6.28
    p2 = (seed * 3.13) % 6.28
    p3 = (seed * 4.61) % 6.28

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            if flat_bottom > 0.0 and dy > 0.0:
                dy = dy * (1.0 + flat_bottom)
            ang = math.atan2(dy, dx)
            scallop = (
                spikiness * 0.54 * abs(math.sin(ang * 4.5 + p1))
                - spikiness * 0.25
                + spikiness * 0.38 * math.cos(ang * 11.0 + p2)
                + spikiness * 0.24 * math.sin(ang * 17.0 + p3)
            )
            if math.hypot(dx, dy) <= 1.0 + scallop:
                mask.add((x, y))

    lx_b, ly_b = light_bias
    for x, y in mask:
        is_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if is_edge:
            if dx + dy < -0.50 and ((x + y + seed) % 3 != 0):
                c.px(x, y, c3)
            elif dx + dy < 0.08:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue

        # 2x3 leaf-tuft sub-clusters inside lobe (never smooth radial gradient)
        gx = (x + seed) // 2
        gy = (y + (x // 3) + seed) // 2
        tuft = ((gx * 29 + gy * 19 + seed * 11) % 17) / 17.0 - 0.5
        crevice = ((x * 17 + y * 23 + seed * 5) % 9 == 0) and (dy > -0.15)

        illum = -(dx * 0.54 + dy * 0.66) + tuft * 0.44
        dist_light = math.hypot(dx - lx_b, dy - ly_b)
        illum += max(0.0, 0.48 - dist_light * 0.45)

        if crevice and illum < 0.26:
            col = c1
        elif illum > 0.66:
            col = c5
        elif illum > 0.34:
            col = c4
        elif illum > 0.04:
            col = c3
        elif illum > -0.26:
            col = c2
        else:
            col = c1
        c.px(x, y, col)

    # Pixel-level serrated leaf/petal tips jutting 1-2px outside lobe perimeter
    for i in range(18):
        ang = (2.0 * math.pi * i / 18.0) + p2 * 0.25
        tx = int(round(cx + (rx + 0.85) * math.cos(ang)))
        ry_eff = ry * (0.82 if (flat_bottom > 0 and math.sin(ang) > 0) else 1.0)
        ty = int(round(cy + (ry_eff + 0.75) * math.sin(ang)))
        if (tx, ty) not in mask:
            if any((tx + ox, ty + oy) in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                tip_col = c4 if (math.cos(ang) + math.sin(ang) < -0.35) else (c2 if math.sin(ang) < 0.22 else c0)
                c.px(tx, ty, tip_col)


# ---------------------------------------------------------------------------
# 1. mc-w03-flr-skr (4x4 = 64x64, Class C)
# Lush blooming cherry blossom tree with irregular multi-lobed pink petal clusters and gnarled bark trunk.
# ---------------------------------------------------------------------------
def make_flr_skr() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    wd = R["wood"]
    ch = R["cha"]
    pk = R["pink"]
    kn = R["kinari"]
    wh = R["white"]
    fl = R["foliage"]
    mp = R["maple"]

    draw_dappled_shadow(c, 32.5, 56.5, 19.5, 4.8, seed=3)

    # Gnarled dark cherry-bark trunk with horizontal lenticels & flared root claws
    bark = [dw[0], dw[1], dw[3], wd[3], ch[5]]
    draw_flared_trunk(
        c,
        [(31.0, 32.0, 2.8), (30.5, 44.0, 3.3), (31.5, 53.0, 4.4), (31.5, 58.0, 7.8)],
        bark,
        seed=5,
        lenticels=True,
    )
    # Spreading cherry boughs visible inside deep canopy clefts
    draw_bough(c, [(30, 36), (21, 29), (14, 24)], 2.2, 0.9, dw[0], dw[2], wd[3])
    draw_bough(c, [(32, 35), (42, 28), (50, 23)], 2.2, 0.9, dw[0], dw[2], wd[2])
    draw_bough(c, [(31, 32), (28, 21), (25, 14)], 1.8, 0.8, dw[0], dw[2], wd[3])

    # Back-tier shadowed blossom masses (deep plum/rose underside depth)
    back_sakura = [dw[0], mp[1], pk[1], pk[2], pk[3], pk[4]]
    for cx, cy, rx, ry, sd in (
        (15.0, 29.5, 9.2, 6.4, 11),
        (48.5, 29.0, 9.5, 6.5, 17),
        (31.5, 32.0, 10.5, 6.2, 23),
        (20.5, 18.0, 9.5, 6.8, 29),
        (43.0, 18.5, 9.5, 6.8, 31),
    ):
        draw_foliage_lobe(c, cx, cy, rx, ry, back_sakura, seed=sd, spikiness=0.33, flat_bottom=0.16)

    # Mid & sunlit upper-left blooming sakura petal clusters (irregular scalloped lobes!)
    front_sakura = [pk[0], pk[1], pk[2], pk[3], pk[4], pk[5]]
    crown_sakura = [pk[0], pk[2], pk[3], pk[4], pk[5], wh[6]]
    for cx, cy, rx, ry, sd, pal in (
        (11.5, 23.5, 7.6, 5.6, 37, front_sakura),
        (51.0, 23.5, 7.8, 5.6, 41, front_sakura),
        (24.0, 26.0, 8.8, 5.8, 43, front_sakura),
        (39.5, 25.5, 8.6, 5.8, 47, front_sakura),
        (18.5, 13.5, 8.2, 5.8, 53, crown_sakura),
        (42.5, 14.0, 8.0, 5.6, 59, front_sakura),
        (30.5, 17.5, 9.2, 6.2, 61, crown_sakura),
        (30.0, 8.8, 8.4, 5.6, 67, crown_sakura),
    ):
        draw_foliage_lobe(c, cx, cy, rx, ry, pal, seed=sd, spikiness=0.34, flat_bottom=0.14)

    # Tiny fresh spring green leaf sprigs peeking at blossom branch junctions + sunlit white blossom tufts
    for lx, ly in ((20, 22), (35, 23), (27, 13), (15, 27), (45, 21)):
        c.px(lx, ly, fl[4])
        c.px(lx + 1, ly, fl[5])
    for wx, wy in ((26, 6), (28, 7), (16, 11), (18, 12), (27, 15), (10, 21)):
        c.px(wx, wy, wh[6])
        c.px(wx + 1, wy, kn[5])

    # Scattered fallen pink petals around root flare
    for px_p, py_p, col in ((20, 57, pk[4]), (23, 59, pk[5]), (39, 58, pk[3]), (43, 56, pk[4]), (27, 60, kn[5])):
        c.px(px_p, py_p, col)
        c.px(px_p + 1, py_p, pk[3])

    return c


# ---------------------------------------------------------------------------
# 2. mc-w03-flr-gnk (4x4 = 64x64, Class C)
# Tall golden-yellow autumn ginkgo tree with layered scalloped foliage clusters and sturdy ridged trunk.
# ---------------------------------------------------------------------------
def make_flr_gnk() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wd = R["wood"]
    dw = R["darkwood"]
    ch = R["cha"]
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]

    draw_dappled_shadow(c, 32.5, 57.0, 17.5, 4.5, seed=9)

    # Sturdy deeply ridged ginkgo trunk with flared root buttresses
    bark = [dw[0], wd[1], wd[2], wd[4], ch[6]]
    draw_flared_trunk(
        c,
        [(31.5, 26.0, 2.5), (31.5, 42.0, 3.2), (31.5, 53.0, 4.3), (31.5, 58.0, 7.5)],
        bark,
        seed=12,
    )
    draw_bough(c, [(31, 36), (21, 31), (14, 28)], 2.0, 0.8, dw[0], wd[2], wd[4])
    draw_bough(c, [(32, 35), (42, 30), (49, 27)], 2.0, 0.8, dw[0], wd[2], wd[3])
    draw_bough(c, [(31, 27), (23, 20), (18, 16)], 1.7, 0.8, dw[0], wd[2], wd[4])
    draw_bough(c, [(32, 26), (40, 19), (45, 16)], 1.7, 0.8, dw[0], wd[2], wd[3])

    # Ascending flame-tiered multi-lobed golden autumn ginkgo clusters (NOT a smooth cone or ball!)
    deep_gold = [wd[0], og[1], yl[1], og[3], yl[3], yl[4]]
    mid_gold = [yl[0], og[2], yl[2], yl[3], yl[4], yl[5]]
    sun_gold = [yl[0], yl[2], og[3], yl[4], yl[5], cr[6]]

    tiers = [
        # Lower wide spreading bough clusters (leaving negative-space clefts)
        (16.0, 31.5, 8.5, 5.5, 13, deep_gold),
        (47.0, 31.5, 8.5, 5.5, 19, deep_gold),
        (26.0, 33.5, 7.8, 5.2, 23, mid_gold),
        (37.5, 33.0, 7.8, 5.2, 29, deep_gold),
        # Middle tier scalloped fan-leaf plumes
        (19.0, 22.5, 8.2, 5.6, 31, sun_gold),
        (44.0, 23.0, 8.0, 5.6, 37, mid_gold),
        (31.5, 24.0, 8.8, 5.8, 41, mid_gold),
        # Upper ascending golden tiers & twin flame crown
        (23.5, 14.5, 7.2, 5.4, 43, sun_gold),
        (39.0, 15.0, 7.0, 5.2, 47, mid_gold),
        (31.0, 12.0, 6.8, 5.4, 53, sun_gold),
        (30.5, 6.5, 5.2, 4.4, 59, sun_gold),
    ]
    for cx, cy, rx, ry, sd, pal in tiers:
        draw_foliage_lobe(c, cx, cy, rx, ry, pal, seed=sd, spikiness=0.35, flat_bottom=0.15)

    # Fallen golden ginkgo fans around trunk base
    for lx, ly, col in ((20, 57, yl[4]), (24, 59, yl[5]), (37, 59, og[4]), (41, 57, yl[3]), (28, 60, yl[4])):
        c.hline(lx, lx + 1, ly, col)
        c.px(lx, ly - 1, yl[5])

    return c


# ---------------------------------------------------------------------------
# 3. mc-w03-flr-zel (4x4 = 64x64, Class C)
# Broad green summer zelkova shade tree with rich multi-tiered irregular leafy canopy and flared roots.
# ---------------------------------------------------------------------------
def make_flr_zel() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    dw = R["darkwood"]
    wd = R["wood"]
    fl = R["foliage"]
    gr = R["green"]
    ms = R["moss"]

    draw_dappled_shadow(c, 32.5, 56.5, 20.5, 5.0, seed=7)

    # Vase-branching zelkova (keyaki) trunk with broad root flare & mossy bark flecks
    bark = [dw[0], dw[1], wd[2], wd[4], wd[5]]
    draw_flared_trunk(
        c,
        [(31.5, 34.0, 3.0), (31.5, 45.0, 3.5), (31.5, 53.0, 4.6), (31.5, 58.0, 8.2)],
        bark,
        seed=21,
        lenticels=True,
    )
    #Moss flecks on lower root flare
    for mx, my in ((29, 52), (30, 55), (27, 56)):
        c.px(mx, my, ms[2])

    # Spreading vase-shaped zelkova scaffold branches
    draw_bough(c, [(30, 37), (20, 29), (12, 24)], 2.4, 1.0, dw[0], wd[2], wd[4])
    draw_bough(c, [(33, 37), (43, 29), (51, 24)], 2.4, 1.0, dw[0], wd[2], wd[3])
    draw_bough(c, [(31, 35), (25, 22), (20, 14)], 2.0, 0.9, dw[0], wd[2], wd[4])
    draw_bough(c, [(32, 35), (38, 22), (43, 15)], 2.0, 0.9, dw[0], wd[2], wd[3])

    # Multi-tiered broad umbrella zelkova leaf clusters (anchored to mc-c-city-tree-keyaki.png)
    deep_leaf = [fl[0], gr[0], fl[1], gr[2], fl[4], fl[5]]
    mid_leaf = [fl[0], fl[1], fl[2], fl[3], fl[5], fl[6]]
    sun_leaf = [fl[0], fl[1], fl[3], fl[4], fl[5], fl[6]]

    lobes = [
        (12.5, 28.5, 8.8, 6.0, 14, deep_leaf),
        (50.5, 28.5, 8.8, 6.0, 18, deep_leaf),
        (31.5, 31.5, 9.8, 5.8, 22, deep_leaf),
        (10.5, 21.0, 7.8, 5.6, 26, mid_leaf),
        (52.5, 21.5, 7.8, 5.6, 30, deep_leaf),
        (22.5, 24.5, 8.8, 6.0, 34, mid_leaf),
        (40.5, 24.5, 8.8, 6.0, 38, mid_leaf),
        (18.5, 13.5, 8.5, 5.8, 42, sun_leaf),
        (44.0, 14.0, 8.4, 5.8, 46, mid_leaf),
        (31.5, 17.5, 9.5, 6.2, 50, sun_leaf),
        (28.5, 8.5, 8.6, 5.4, 54, sun_leaf),
        (36.0, 9.5, 7.2, 4.8, 58, mid_leaf),
    ]
    for cx, cy, rx, ry, sd, pal in lobes:
        draw_foliage_lobe(c, cx, cy, rx, ry, pal, seed=sd, spikiness=0.33, flat_bottom=0.16)

    return c


# ---------------------------------------------------------------------------
# 4. mc-w03-flr-pin (3x4 = 48x64, Class C)
# Sculpted campus pine tree with organic tiered dark-needle cloud pads and reddish-brown bark.
# ---------------------------------------------------------------------------
def make_flr_pin() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    dw = R["darkwood"]
    br = R["brick"]
    ak = R["aka"]
    fl = R["foliage"]
    gr = R["green"]
    md = R["midori"]
    ms = R["moss"]

    draw_dappled_shadow(c, 25.0, 56.5, 14.5, 4.2, seed=15)

    # Sinuous sculpted Korean red-pine (sonamu) trunk with plated reddish-brown bark
    red_bark = [dw[0], br[1], br[2], ak[4], ak[5]]
    draw_flared_trunk(
        c,
        [
            (23.0, 13.0, 1.6),
            (26.5, 24.0, 2.1),
            (19.5, 37.0, 2.7),
            (23.0, 50.0, 3.4),
            (23.5, 57.5, 6.4),
        ],
        red_bark,
        seed=17,
    )
    # Exposed lateral red-pine branches reaching out to distinct needle cloud pads!
    draw_bough(c, [(20, 38), (12, 35), (8, 34)], 2.0, 0.9, dw[0], br[2], ak[4])
    draw_bough(c, [(23, 33), (33, 31), (38, 30)], 1.9, 0.9, dw[0], br[2], ak[3])
    draw_bough(c, [(26, 23), (15, 21), (11, 20)], 1.7, 0.8, dw[0], br[2], ak[4])
    draw_bough(c, [(26, 21), (34, 18), (37, 17)], 1.6, 0.8, dw[0], br[2], ak[3])

    # Sculpted dark-pine needle cloud pads (wide, serrated needle clusters with open sky gaps between tiers!)
    pine_lower = [fl[0], md[0], md[1], gr[1], fl[3], fl[4]]
    pine_upper = [fl[0], md[1], gr[1], fl[3], fl[4], ms[4]]

    cloud_pads = [
        (10.5, 33.0, 8.2, 3.8, 11, pine_lower),   # Lower-left sweeping cloud pad
        (36.5, 29.5, 8.6, 3.9, 19, pine_lower),   # Mid-right extending cloud pad
        (13.0, 19.5, 8.0, 3.8, 27, pine_upper),   # Mid-left cloud pad
        (35.5, 17.0, 7.6, 3.6, 35, pine_lower),   # Upper-right cloud pad
        (23.0, 10.0, 9.2, 4.4, 43, pine_upper),   # Crown main umbrella pad
        (21.5, 6.5, 6.2, 3.2, 51, pine_upper),    # Summit needle crest
    ]
    for cx, cy, rx, ry, sd, pal in cloud_pads:
        draw_foliage_lobe(c, cx, cy, rx, ry, pal, seed=sd, spikiness=0.36, flat_bottom=0.34)
        # Upward pine-needle cluster spikes along upper crown of each cloud pad
        for nx in range(int(cx - rx + 2), int(cx + rx - 1), 3):
            ny_top = int(round(cy - ry * 0.85))
            if 0 <= nx < c.w and 1 <= ny_top < c.h and c.buf[ny_top + 1, nx, 3] == 255:
                c.px(nx, ny_top, fl[4] if nx < cx + 2 else gr[2])
                if (nx + sd) % 2 == 0:
                    c.px(nx, ny_top - 1, ms[4] if nx < cx else fl[3])

    return c


# ---------------------------------------------------------------------------
# 5. mc-w03-flr-hdg (3x2 = 48x32, Class B)
# Trimmed irregular leafy boxwood hedge growing inside a low red-brick campus planter bed.
# ---------------------------------------------------------------------------
def make_flr_hdg() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    br = R["brick"]
    stn = R["stone"]
    sl = R["soil"]
    fl = R["foliage"]
    gr = R["green"]
    sh = R["asphalt"][0]

    # Low Red-Brick Campus Planter Bed (x=3..44, y=18..28)
    # Stone coping rim & dark soil trough (y=18..20)
    c.rect(3, 18, 44, 20, stn[4])
    c.hline(3, 44, 18, stn[6])
    c.rect(5, 19, 42, 20, sl[1])
    # Front running-bond red-brick planter wall (y=21..28)
    c.rect(3, 21, 44, 28, br[3])
    c.hline(3, 44, 21, br[1])  # shadow under coping lip
    for row_idx, by in enumerate((22, 25, 27)):
        c.hline(3, 44, by, br[1])
        offset = 3 if row_idx % 2 == 1 else 0
        for mx in range(6 + offset, 43, 6):
            c.vline(mx, by, min(28, by + 2), stn[3])
            if mx - 2 >= 4:
                c.px(mx - 2, min(28, by + 1), br[5] if mx < 28 else br[4])
    # Stone plinth strip at bottom
    c.hline(3, 44, 28, stn[2])

    # Organic Multi-Lobed Leafy Boxwood Hedge (NOT a smooth green block! 9 overlapping scalloped lobes)
    hedge_back = [fl[0], gr[0], fl[1], fl[2], fl[4], fl[5]]
    hedge_front = [fl[0], fl[1], fl[2], fl[4], fl[5], fl[6]]
    for cx, cy, rx, ry, sd in (
        (10.0, 14.0, 6.2, 5.2, 5),
        (19.0, 13.5, 6.5, 5.4, 11),
        (28.5, 13.5, 6.5, 5.4, 17),
        (37.5, 14.0, 6.2, 5.2, 23),
    ):
        draw_foliage_lobe(c, cx, cy, rx, ry, hedge_back, seed=sd, spikiness=0.32, flat_bottom=0.22)

    for cx, cy, rx, ry, sd in (
        (9.5, 10.5, 5.8, 4.6, 29),
        (17.0, 9.8, 6.2, 4.8, 37),
        (24.5, 9.5, 6.4, 4.8, 41),
        (32.0, 9.8, 6.2, 4.8, 47),
        (38.5, 10.5, 5.6, 4.6, 53),
    ):
        draw_foliage_lobe(c, cx, cy, rx, ry, hedge_front, seed=sd, spikiness=0.33, flat_bottom=0.18)

    c.outline_silhouette(br[0], 1, 2, 46, 30)
    c.shadow_under(5, 46, 29, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 6. mc-w03-flr-flw (3x2 = 48x32, Class B)
# Circular stone-curbed campus flowerbed bursting with clustered red tulips, yellow marigolds, and hydrangeas.
# ---------------------------------------------------------------------------
def make_flr_flw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    stn = R["stone"]
    con = R["concrete"]
    sl = R["soil"]
    fl = R["foliage"]
    bl = R["blue"]
    cw = R["coolwhite"]
    pk = R["pink"]
    rd = R["red"]
    yl = R["yellow"]
    og = R["orange"]
    sh = R["asphalt"][0]

    # 3/4 Elliptical Stone-Curbed Flowerbed Base (cx=23.5, cy=19.5, rx=20.5, ry=8.0)
    for dy in range(0, 5):
        c.ellipse(23.5, 22.5 - dy, 20.8, 7.6, stn[2])
    # Individual curved granite curb blocks along front arc
    for x in range(4, 44):
        dx_n = (x - 23.5) / 20.5
        if abs(dx_n) <= 0.98:
            y_rim = int(round(18.5 + 7.2 * math.sqrt(max(0.0, 1.0 - dx_n * dx_n))))
            y_bot = min(28, y_rim + 4)
            col = stn[5] if dx_n < -0.3 else (stn[4] if dx_n < 0.25 else stn[2])
            if x % 5 == 0:
                col = con[1]  # stone block mortar joint
            c.vline(x, y_rim, y_bot, col)
    # Stone coping rim & rich dark garden soil inside
    c.ellipse(23.5, 18.5, 20.5, 7.2, stn[5])
    c.ellipse(23.5, 18.8, 18.2, 5.8, sl[1])
    c.ellipse(23.5, 19.0, 16.5, 5.0, sl[2])

    # Lush multi-lobed green leaf cushion bursting above soil
    leaf_pal = [fl[0], fl[1], fl[2], fl[3], fl[5], fl[6]]
    for cx, cy, rx, ry, sd in (
        (13.0, 15.5, 7.2, 4.6, 7),
        (23.5, 13.5, 8.5, 5.2, 13),
        (34.0, 15.5, 7.2, 4.6, 19),
        (18.5, 17.5, 6.8, 4.2, 23),
        (29.0, 17.5, 6.8, 4.2, 29),
    ):
        draw_foliage_lobe(c, cx, cy, rx, ry, leaf_pal, seed=sd, spikiness=0.34, flat_bottom=0.15)

    # 1) Fluffy Hydrangea Clusters (left & back-center: blue & pastel pink multi-floret heads)
    hydrangea_blue = [bl[1], bl[2], bl[3], bl[4], bl[5], cw[5]]
    hydrangea_pink = [pk[1], pk[2], pk[3], pk[4], pk[5], cw[5]]
    draw_foliage_lobe(c, 12.5, 13.5, 4.4, 3.2, hydrangea_blue, seed=31, spikiness=0.35)
    draw_foliage_lobe(c, 22.0, 10.8, 4.6, 3.2, hydrangea_blue, seed=37, spikiness=0.35)
    draw_foliage_lobe(c, 28.0, 11.5, 4.0, 2.9, hydrangea_pink, seed=41, spikiness=0.35)

    # 2) Crisp Cup-Shaped Red Tulips on upright green stems (center & front-left)
    for tx, ty in ((17, 14), (20, 16), (23, 15), (26, 17), (15, 18)):
        c.vline(tx, ty + 1, ty + 3, fl[4])
        c.rect(tx - 1, ty - 1, tx + 1, ty, rd[3])
        c.px(tx - 1, ty - 2, rd[4])
        c.px(tx + 1, ty - 2, rd[2])
        c.px(tx, ty - 1, rd[5])

    # 3) Bright Golden-Yellow & Orange Marigold / Daffodil Clusters (right & front-right)
    for mx, my, is_gold in ((32, 14, True), (35, 13, False), (37, 16, True), (33, 18, True), (30, 16, False)):
        c1 = yl[5] if is_gold else og[5]
        c2 = yl[3] if is_gold else og[3]
        c.rect(mx - 1, my - 1, mx + 1, my + 1, c2)
        c.px(mx - 1, my - 1, c1)
        c.px(mx, my - 1, c1)
        c.px(mx, my, og[4] if is_gold else rd[3])

    c.outline_silhouette(stn[0], 1, 4, 46, 30)
    c.shadow_under(7, 43, 28, 30, sh)
    return c


# ---------------------------------------------------------------------------
# 7. mc-w03-flr-shb (2x2 = 32x32, Class B)
# Organic multi-lobed flowering azalea shrub bush dotted with bright magenta blossoms.
# ---------------------------------------------------------------------------
def make_flr_shb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    dw = R["darkwood"]
    fl = R["foliage"]
    gr = R["green"]
    mp = R["maple"]
    pk = R["pink"]
    rd = R["red"]

    draw_dappled_shadow(c, 16.5, 27.2, 11.5, 3.0, seed=11)

    # Multi-stemmed woody shrub base peeking beneath bottom leaves
    c.line(13, 27, 11, 22, wd[2])
    c.line(15, 27, 15, 21, wd[3])
    c.line(18, 27, 20, 22, dw[2])

    # 7 Irregular Multi-Lobed Azalea Foliage Clusters (serrated silhouette, deep crevices)
    deep_shb = [fl[0], gr[0], fl[1], fl[2], fl[4], fl[5]]
    lit_shb = [fl[0], fl[1], fl[2], fl[4], fl[5], fl[6]]
    for cx, cy, rx, ry, sd, pal in (
        (9.0, 20.0, 5.8, 4.5, 5, deep_shb),
        (22.5, 20.0, 5.8, 4.5, 9, deep_shb),
        (16.0, 21.5, 6.5, 4.4, 13, deep_shb),
        (10.5, 14.0, 6.0, 4.6, 17, lit_shb),
        (21.0, 14.5, 5.8, 4.5, 21, deep_shb),
        (15.5, 10.5, 6.4, 4.6, 25, lit_shb),
        (15.5, 16.5, 6.2, 4.4, 29, lit_shb),
    ):
        draw_foliage_lobe(c, cx, cy, rx, ry, pal, seed=sd, spikiness=0.35, flat_bottom=0.18)

    # Clustered 5-petal Magenta / Crimson Azalea Blossoms across sunlit lobes
    blossoms = [
        (8, 14), (12, 10), (16, 8), (19, 11), (14, 14),
        (10, 19), (17, 17), (22, 15), (20, 20), (14, 21),
    ]
    for bx, by in blossoms:
        c.px(bx, by, mp[1])         # dark stamen center
        c.px(bx - 1, by, pk[4])     # sunlit left petal
        c.px(bx, by - 1, pk[5])     # sunlit top petal
        c.px(bx + 1, by, mp[4])     # mid magenta right petal
        c.px(bx, by + 1, rd[2])     # shaded lower petal

    return c


# ---------------------------------------------------------------------------
# 8. mc-w03-flr-pot (2x3 = 32x48, Class B)
# Potted ornamental campus doorway tree with jagged leafy crown in a ribbed terracotta urn.
# ---------------------------------------------------------------------------
def make_flr_pot() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    br = R["brick"]
    rt = R["rooftile"]
    ak = R["aka"]
    sl = R["soil"]
    wd = R["wood"]
    stn = R["stone"]
    md = R["midori"]
    ms = R["moss"]
    fl = R["foliage"]
    ink = R["ink"]
    sh = R["asphalt"][0]

    # Ribbed Terracotta Urn Planter (x=8..23, y=30..44)
    # Flared terracotta pedestal foot (y=42..44)
    c.ellipse(15.5, 43.5, 6.2, 2.0, br[2])
    c.ellipse(15.5, 42.8, 5.6, 1.7, ak[4])
    # Tapered terracotta urn body (y=32..42)
    c.poly([(8, 32), (23, 32), (20, 42), (11, 42)], br[3])
    c.poly([(8, 32), (15, 32), (14, 42), (11, 42)], ak[4])
    c.line(9, 32, 11, 41, ak[5])
    c.line(22, 32, 20, 41, br[1])
    # Molded horizontal terracotta ribs across urn belly
    for ry in (35, 38, 41):
        c.hline(10, 21, ry, br[2])
        c.hline(10, 16, ry - 1, ak[5] if ry < 40 else ak[4])
    # 3/4 Elliptical terracotta collar rim & dark potting soil (cx=15.5, cy=31.0)
    c.ellipse(15.5, 31.2, 8.0, 2.6, br[4])
    c.ellipse(15.2, 30.8, 7.6, 2.3, rt[5])
    c.ellipse(15.5, 31.0, 6.0, 1.6, sl[1])
    c.ellipse(15.2, 31.0, 4.5, 1.1, sl[2])

    # Gnarled pale-bark ornamental olive trunk & forked branches (y=19..31)
    olive_bark = [wd[0], wd[2], stn[3], stn[4], stn[5]]
    draw_flared_trunk(c, [(15.5, 20.0, 1.4), (15.0, 26.0, 1.7), (15.5, 31.0, 2.4)], olive_bark, seed=31)
    draw_bough(c, [(15, 23), (10, 18)], 1.3, 0.7, wd[0], stn[3], stn[5])
    draw_bough(c, [(16, 22), (21, 18)], 1.3, 0.7, wd[0], stn[3], stn[4])

    # Jagged, airy silvery-sage olive crown (6 multi-lobed serrated clusters, NO smooth ball!)
    olive_back = [md[0], md[1], fl[1], md[3], ms[3], md[5]]
    olive_lit = [md[0], md[1], md[3], ms[3], md[5], md[6]]
    for cx, cy, rx, ry, sd, pal in (
        (9.5, 17.0, 5.2, 4.2, 7, olive_back),
        (21.5, 17.0, 5.2, 4.2, 13, olive_back),
        (15.5, 18.5, 5.8, 4.0, 19, olive_back),
        (11.5, 11.5, 5.6, 4.4, 23, olive_lit),
        (19.8, 12.0, 5.4, 4.2, 29, olive_back),
        (15.5, 8.5, 5.8, 4.3, 37, olive_lit),
    ):
        draw_foliage_lobe(c, cx, cy, rx, ry, pal, seed=sd, spikiness=0.38, flat_bottom=0.14)

    # Tiny dark purple-black & green olives nestled among jagged silvery leaves
    for ox, oy, col in ((11, 14, ink[1]), (18, 15, ink[2]), (14, 11, ms[4]), (20, 11, ink[1]), (9, 17, ms[3])):
        c.px(ox, oy, col)

    c.outline_silhouette(br[0], 5, 28, 26, 46)
    c.shadow_under(10, 24, 44, 46, sh)
    return c


# ---------------------------------------------------------------------------
# 9. mc-w03-flr-ptl (3x2 = 48x32, Class B, decal=True)
# Flat scattered drifts of delicate pink cherry blossom petals fallen on campus pavement.
# ---------------------------------------------------------------------------
def make_flr_ptl() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    pk = R["pink"]
    kn = R["kinari"]
    wh = R["white"]

    # Flat wind-swirled sakura petal drifts (decal=True: NO thickness, NO drop shadow, NO dark outline!)
    def draw_petal(x: int, y: int, tone: int, orient: int) -> None:
        base = [pk[2], pk[3], pk[4], pk[5]][tone % 4]
        tip = wh[6] if tone >= 2 else kn[5]
        c.px(x, y, base)
        if orient % 3 == 0:
            c.px(x + 1, y, tip)
            c.px(x, y + 1, pk[2] if tone == 0 else pk[3])
        elif orient % 3 == 1:
            c.px(x - 1, y, tip)
            c.px(x + 1, y + 1, base)
        else:
            c.px(x, y - 1, tip)
            c.px(x + 1, y, pk[3])

    # Main S-curve wind-blown drift across pavement
    for i in range(44):
        t = i / 43.0
        cx = 5.0 + 37.0 * t
        cy = 15.5 + 6.5 * math.sin(t * math.pi * 1.8 - 0.6)
        spread = 3.6 if 0.2 < t < 0.8 else 2.2
        for k in range(3):
            ang = (i * 2.3 + k * 2.1) % 6.28
            rad = ((i * 7 + k * 13) % 11) / 11.0 * spread
            px_i = int(round(cx + rad * 1.4 * math.cos(ang)))
            py_i = int(round(cy + rad * 0.9 * math.sin(ang)))
            if 2 <= px_i <= 45 and 2 <= py_i <= 29:
                draw_petal(px_i, py_i, (i + k) % 4, i + k * 2)

    # Secondary small eddy drift top-right & bottom-left + stray individual fluttering petals
    strays = [
        (31, 6, 3), (35, 7, 2), (38, 9, 3), (33, 9, 1), (41, 7, 2),
        (8, 23, 2), (11, 25, 3), (14, 24, 1), (10, 27, 2), (6, 26, 3),
        (19, 5, 3), (24, 7, 2), (4, 11, 2), (43, 15, 3), (28, 27, 2),
        (22, 26, 1), (36, 27, 3), (16, 10, 2), (40, 12, 1),
    ]
    for sx, sy, tn in strays:
        draw_petal(sx, sy, tn, sx + sy)

    return c


# ---------------------------------------------------------------------------
# 10. mc-w03-flr-lvf (3x2 = 48x32, Class B, decal=True)
# Flat irregular scatter of golden-yellow fallen ginkgo leaves carpeting the ground.
# ---------------------------------------------------------------------------
def make_flr_lvf() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    yl = R["yellow"]
    og = R["orange"]
    cr = R["cream"]
    ch = R["cha"]

    # Flat recognizable fan-shaped golden ginkgo leaves (decal=True: zero shadow/plinth)
    def draw_ginkgo_fan(x: int, y: int, orient: int, shade: int) -> None:
        if shade == 0:
            c_dark, c_mid, c_hi = og[2], og[4], yl[3]
        elif shade == 1:
            c_dark, c_mid, c_hi = yl[2], yl[3], yl[4]
        else:
            c_dark, c_mid, c_hi = og[3], yl[4], yl[5]

        d = orient % 4
        if d == 0:  # Fan opening upward-left with biloba notch
            c.px(x, y + 1, ch[4])  # stem
            c.px(x, y, c_dark)
            c.hline(x - 1, x + 1, y - 1, c_mid)
            c.px(x - 2, y - 2, c_hi)
            c.px(x - 1, y - 2, c_hi)
            c.px(x + 1, y - 2, c_mid)  # x, y-2 left open or darker for biloba V-notch!
        elif d == 1:  # Fan opening rightward
            c.px(x - 1, y, ch[4])
            c.px(x, y, c_dark)
            c.vline(x + 1, y - 1, y + 1, c_mid)
            c.px(x + 2, y - 1, c_hi)
            c.px(x + 2, y + 1, c_mid)
            c.px(x + 2, y - 2, cr[5] if shade == 2 else c_hi)
        elif d == 2:  # Fan opening downward-right
            c.px(x, y - 1, ch[3])
            c.px(x, y, c_mid)
            c.hline(x - 1, x + 1, y + 1, c_mid)
            c.px(x - 1, y + 2, c_hi)
            c.px(x + 1, y + 2, c_dark)
            c.px(x + 2, y + 2, c_mid)
        else:  # Fan opening leftward
            c.px(x + 1, y, ch[4])
            c.px(x, y, c_dark)
            c.vline(x - 1, y - 1, y + 1, c_mid)
            c.px(x - 2, y - 1, c_hi)
            c.px(x - 2, y + 1, c_hi)

    # Organic autumn carpet drifts + individual scattered ginkgo fans
    fans = [
        # Main diagonal drift cluster
        (10, 10, 0, 1), (13, 12, 1, 2), (16, 11, 2, 0), (14, 15, 3, 2), (18, 14, 0, 1),
        (21, 13, 1, 2), (20, 17, 2, 0), (24, 16, 0, 2), (27, 15, 3, 1), (25, 19, 1, 2),
        (29, 18, 2, 0), (32, 17, 0, 2), (31, 21, 3, 1), (35, 20, 1, 2), (38, 22, 0, 1),
        # Upper-right cluster
        (33, 8, 2, 1), (37, 9, 0, 2), (40, 11, 3, 0), (36, 12, 1, 2),
        # Lower-left cluster
        (8, 22, 1, 0), (11, 24, 0, 2), (15, 23, 2, 1), (12, 26, 3, 2),
        # Individual wind-scattered outlier fans
        (6, 7, 1, 2), (23, 7, 0, 1), (28, 9, 3, 2), (43, 16, 2, 1),
        (41, 25, 0, 2), (26, 26, 1, 1), (19, 25, 3, 0), (6, 16, 2, 2),
    ]
    for fx, fy, ori, shd in fans:
        draw_ginkgo_fan(fx, fy, ori, shd)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("mc-w03-flr-skr", 4, 4, "Class C", make_flr_skr),
    ("mc-w03-flr-gnk", 4, 4, "Class C", make_flr_gnk),
    ("mc-w03-flr-zel", 4, 4, "Class C", make_flr_zel),
    ("mc-w03-flr-pin", 3, 4, "Class C", make_flr_pin),
    ("mc-w03-flr-hdg", 3, 2, "Class B", make_flr_hdg),
    ("mc-w03-flr-flw", 3, 2, "Class B", make_flr_flw),
    ("mc-w03-flr-shb", 2, 2, "Class B", make_flr_shb),
    ("mc-w03-flr-pot", 2, 3, "Class B", make_flr_pot),
    ("mc-w03-flr-ptl", 3, 2, "Class B (decal)", make_flr_ptl),
    ("mc-w03-flr-lvf", 3, 2, "Class B (decal)", make_flr_lvf),
]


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
    cell_w, cell_h = 360, 400
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (18, 19, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "MC03 Modern Campus - Batch mc03_b02 Four-Season Trees & Flora (4x QA | fable-city.json)",
        fill=(235, 232, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(28, 30, 42, 255),
            outline=(70, 74, 94, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 296
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 47, 62, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(54, 58, 75, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(74, 79, 98, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(74, 79, 98, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(104, 110, 134, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(38, 41, 56, 255), outline=(112, 118, 144, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("mc-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 44), f"{idx + 1}. {short_id}", fill=(238, 236, 246, 255))
        draw.text((x0 + 12, y0 + cell_h - 26), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(170, 174, 196, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok or rep.palette_violations != 0 or rep.alpha_violations != 0 or rep.pure_black_pixels != 0:
            raise ValueError(f"{item_id}: failed objectgen_v2 verify: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog(BATCH_KEY, generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
