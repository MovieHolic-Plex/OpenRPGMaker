#!/usr/bin/env python3
"""1-Pass pixel-art generator for SN02 batch sn02_b01.

Slug: sn02_frost_taiga_fjord_wild / Batch: sn02_b01
Title: 눈 덮인 북방 가문비·전나무·소나무 침엽수군 (10)
Palette: harness/object-gen-v2/palettes/snow-north.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with clustered multi-lobed organic conifer
foliage, deep indigo-pine crevice shadows, textured bark trunks, and sunlit snow pillows.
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
BATCH_KEY = "sn02_b01"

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
    """Crisp pixel-art canvas strictly locked to snow-north.json RGBA tuples."""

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

    def get_a(self, x: int, y: int) -> int:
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

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Boreal Snow-Conifer Pixel-Art Helpers
# ---------------------------------------------------------------------------
def draw_snow_ground_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """Two-tone scalloped winter shadow cast onto snow/ground."""
    ink = R["ink"]
    wht = R["white"]
    cw = R["coolwhite"]
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 2))
    y_max = min(c.h - 1, int(cy + ry + 2))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if c.get_a(x, y) != 0:
                continue
            ang = math.atan2((y - cy) / max(0.5, ry), (x - cx) / max(0.5, rx))
            jag = 0.09 * math.sin(ang * 11.0 + seed) + 0.06 * math.cos(ang * 17.0 + seed * 2)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.72 + jag:
                c.px(x, y, ink[1])
            elif dist <= 0.96 + jag:
                c.px(x, y, cw[0] if (x + y) % 2 == 0 else wht[0])


def draw_base_snowdrift(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """Multi-lobed snow mound around tree roots so trees sit organically in northern snow."""
    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]
    lobes = [
        (cx - rx * 0.45, cy + 0.5, rx * 0.52, ry * 0.82),
        (cx + rx * 0.42, cy + 0.8, rx * 0.50, ry * 0.78),
        (cx - rx * 0.05, cy - 0.6, rx * 0.65, ry * 0.92),
    ]
    mask: set[tuple[int, int]] = set()
    x_min = max(0, int(cx - rx - 3))
    x_max = min(c.w - 1, int(cx + rx + 3))
    y_min = max(0, int(cy - ry - 3))
    y_max = min(c.h - 1, int(cy + ry + 3))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            for idx, (lx, ly, lrx, lry) in enumerate(lobes):
                dx = (x - lx) / max(1.0, lrx)
                dy = (y - ly) / max(1.0, lry)
                ang = math.atan2(dy, dx)
                bump = 0.08 * math.sin(ang * 7.0 + seed + idx)
                if math.hypot(dx, dy) <= 1.0 + bump:
                    mask.add((x, y))
                    break

    for x, y in mask:
        edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if edge:
            if dy > 0.25:
                c.px(x, y, ink[1])
            elif dx > 0.35:
                c.px(x, y, cw[0])
            else:
                c.px(x, y, wht[1])
            continue
        illum = -dx * 0.38 - dy * 0.65
        if illum > 0.32:
            c.px(x, y, wht[6])
        elif illum > 0.08:
            c.px(x, y, wht[5])
        elif illum > -0.18:
            c.px(x, y, wht[4])
        elif illum > -0.42:
            c.px(x, y, cw[2])
        else:
            c.px(x, y, wht[1])


def draw_bark_trunk(
    c: Canvas,
    cx_top: float,
    cx_bot: float,
    y_top: int,
    y_bot: int,
    w_top: float,
    w_mid: float,
    w_root: float,
    bark_cols: list[RGBA],
    style: str = "spruce",
    seed: int = 1,
    curve_x: float = 0.0,
) -> None:
    """Textured northern tree trunk with flared root claws and top-left lighting."""
    c_out, c_shd, c_mid, c_lit, c_hi = bark_cols
    h = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / h
        cx = cx_top + (cx_bot - cx_top) * t + curve_x * math.sin(t * math.pi)
        if t < 0.70:
            hw = w_top + (w_mid - w_top) * (t / 0.70)
        else:
            rt = (t - 0.70) / 0.30
            hw = w_mid + (w_root - w_mid) * (rt * rt)

        x0 = int(round(cx - hw))
        x1 = int(round(cx + hw))
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            if t > 0.88 and span >= 7:
                rel = (x - cx) / max(1.0, hw)
                if 0.16 < abs(rel) < 0.44 and t > 0.92:
                    continue
            if x == x0 or x == x1:
                c.px(x, y, c_out)
                continue
            u = (x - x0) / span
            hv = ((x * 29 + y * 13 + seed * 11) % 17) / 17.0
            if style == "pine_scaly":
                plate = ((y // 2 + x) % 3) == 0
                if plate and u > 0.3:
                    col = c_shd
                elif u < 0.30:
                    col = c_hi if hv > 0.35 else c_lit
                elif u < 0.65:
                    col = c_lit if hv > 0.5 else c_mid
                else:
                    col = c_shd
            elif style == "fluted":
                flute = ((x + y // 4 + seed) % 3) == 0
                if u < 0.28:
                    col = c_hi if not flute else c_lit
                elif u < 0.60:
                    col = c_lit if not flute else c_mid
                elif u < 0.82:
                    col = c_mid if not flute else c_shd
                else:
                    col = c_shd
            else:
                knot = ((x * 7 + y * 5 + seed) % 9) == 0
                if knot:
                    col = c_shd if u > 0.35 else c_mid
                elif u < 0.28:
                    col = c_hi if hv > 0.45 else c_lit
                elif u < 0.62:
                    col = c_mid if hv < 0.55 else c_lit
                else:
                    col = c_shd
            c.px(x, y, col)


def draw_wood_limb(
    c: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    thickness: int,
    cols: list[RGBA],
    snow_top: bool = False,
) -> None:
    """Gnarled branch segment with dark outline, lit core, and optional frost ridge."""
    c_out, c_shd, c_mid, c_lit, _ = cols
    steps = max(1, int(math.hypot(x1 - x0, y1 - y0) * 1.5))
    pts: set[tuple[int, int]] = set()
    for i in range(steps + 1):
        t = i / steps
        px_f = x0 + (x1 - x0) * t
        py_f = y0 + (y1 - y0) * t
        r = max(0, thickness - int(t * 0.8))
        for dy in range(-r, r + 1):
            for dx in range(-r, r + 1):
                if dx * dx + dy * dy <= r * r + 1:
                    pts.add((int(round(px_f + dx)), int(round(py_f + dy))))
    for x, y in pts:
        edge = any((x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if edge:
            if (x, y - 1) not in pts:
                c.px(x, y, c_mid)
            else:
                c.px(x, y, c_out)
        else:
            if (x, y - 2) not in pts:
                c.px(x, y, c_lit)
            else:
                c.px(x, y, c_shd)
    if snow_top:
        wht = R["white"]
        for x, y in sorted(pts):
            if (x, y - 1) not in pts and (x + y) % 3 != 0:
                c.px(x, y - 1, wht[5] if x % 2 == 0 else wht[3])


def draw_snowy_needle_lobe(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    needle_cols: list[RGBA],
    seed: int = 1,
    snow_cover: float = 0.46,
    spikiness: float = 0.26,
    droop_skirt: float = 1.8,
) -> None:
    """Draw ONE serrated multi-tufted conifer needle cluster crowned by an organic snow pillow.

    needle_cols = [c0_outline_indigo, c1_crevice, c2_dark, c3_mid, c4_lit, c5_tip]
    snow_cover: 0.0 (no snow) .. 0.72 (heavy snow pillow over upper portion of lobe).
    """
    c0, c1, c2, c3, c4, c5 = needle_cols
    wht = R["white"]
    cw = R["coolwhite"]
    ink = R["ink"]

    pad = int(max(rx, ry) * 0.45) + 4
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad + droop_skirt))

    p1 = (seed * 1.77) % 6.28
    p2 = (seed * 3.13) % 6.28
    p3 = (seed * 4.61) % 6.28

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            ang = math.atan2(dy, dx)
            # Jagged hanging conifer needle tufts on lower hemisphere, lumpy pillow on upper
            if dy > 0.0:
                jag_skirt = (
                    spikiness * 0.65 * math.sin(x * 1.45 + p1)
                    + spikiness * 0.40 * math.cos(x * 2.35 + p2)
                    + (droop_skirt / max(2.0, ry)) * 0.25 * (1.0 - min(1.0, abs(dx)))
                )
                r_lim = 1.0 + jag_skirt
            else:
                pillow_wave = (
                    spikiness * 0.42 * math.sin(ang * 5.0 + p1)
                    + spikiness * 0.24 * math.cos(ang * 11.0 + p3)
                )
                r_lim = 1.0 + pillow_wave
            if math.hypot(dx, dy) <= r_lim:
                mask.add((x, y))

    if not mask:
        return

    # Compute per-column top y so snow drapes organically from top down with scalloped fingers
    col_top: dict[int, int] = {}
    col_bot: dict[int, int] = {}
    for x, y in mask:
        if x not in col_top or y < col_top[x]:
            col_top[x] = y
        if x not in col_bot or y > col_bot[x]:
            col_bot[x] = y

    snow_mask: set[tuple[int, int]] = set()
    if snow_cover > 0.02:
        for x, y in mask:
            yt = col_top[x]
            yb = col_bot[x]
            span = max(1, yb - yt + 1)
            u = (x - cx) / max(1.0, rx)
            # Scalloped dripping snow hem + top-left windward thicker accumulation
            drip = (
                0.14 * math.sin(x * 0.95 + p2)
                + 0.09 * math.cos(x * 1.85 + p1)
                - 0.09 * u  # slightly thicker on left/top-left sunlit windward side
            )
            depth_frac = max(0.0, min(0.84, snow_cover + drip))
            snow_y_end = yt + int(round(span * depth_frac))
            # Leave occasional poking needle tufts breaking through snow hem
            if snow_y_end >= yt + 1 and y <= snow_y_end:
                snow_mask.add((x, y))

    # 1) Render conifer needles first (including deep indigo crevices)
    for x, y in mask:
        if (x, y) in snow_mask:
            continue
        edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        under_snow = (x, y - 1) in snow_mask or (x, y - 2) in snow_mask
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)

        if edge:
            if dy > 0.20 or dx > 0.45:
                c.px(x, y, c0)
            elif dx + dy < -0.45:
                c.px(x, y, c2)
            else:
                c.px(x, y, c1)
            continue

        if under_snow:
            # Crisp dark shadow cast directly beneath overhanging snow pillow
            c.px(x, y, c0 if (x + seed) % 3 == 0 else c1)
            continue

        # Vertical 1x2 / 2x2 conifer needle clump texture
        tuft = (((x + seed) // 2) * 23 + (y // 2) * 17 + seed * 5) % 13 / 13.0 - 0.5
        crevice = ((x * 11 + y * 19 + seed * 3) % 9 == 0) and dy > 0.05
        illum = -dx * 0.52 - dy * 0.62 + tuft * 0.42
        if crevice and illum < 0.22:
            col = c0 if dy > 0.35 else c1
        elif illum > 0.52:
            col = c5
        elif illum > 0.24:
            col = c4
        elif illum > -0.04:
            col = c3
        elif illum > -0.32:
            col = c2
        else:
            col = c1
        c.px(x, y, col)

    # 2) Render multi-lobed sunlit snow pillow cap on top
    for x, y in snow_mask:
        outer_edge = any((x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        lower_hem = (x, y + 1) not in snow_mask and (x, y + 1) in mask
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)

        if outer_edge:
            # Top-left sunlit snow edge uses crisp slate/cool-blue outline, right/bottom uses darker cold ink
            if dy < -0.25 and dx < 0.25:
                c.px(x, y, cw[1])
            elif dx < -0.20:
                c.px(x, y, wht[1])
            else:
                c.px(x, y, ink[2])
            continue

        if lower_hem:
            # Blue-tinted underside lip of the snow cushion
            c.px(x, y, cw[1] if dx > 0.15 else cw[2])
            continue

        # Top-left sunlit snow pillow volume
        bump = (((x // 2) * 13 + (y // 2) * 7 + seed) % 9) / 9.0 * 0.16
        illum = -dx * 0.48 - dy * 0.72 + bump
        if illum > 0.48:
            col = wht[6]
        elif illum > 0.22:
            col = wht[5]
        elif illum > -0.02:
            col = wht[4]
        elif illum > -0.26:
            col = cw[3]
        else:
            col = cw[2]
        c.px(x, y, col)

    # 3) Crisp hanging conifer needle teeth jutting 1px below the skirt
    for x in range(x_min + 1, x_max):
        if x in col_bot and (x + seed) % 2 == 0:
            yb = col_bot[x]
            if (x, yb) not in snow_mask and yb + 1 < c.h:
                dx = (x - cx) / max(1.0, rx)
                if abs(dx) < 0.88 and ((x * 7 + seed) % 3 != 0):
                    c.px(x, yb + 1, c0 if dx > 0.0 else c1)


def draw_tiered_snowy_bough(
    c: Canvas,
    cx: float,
    cy: float,
    half_w: float,
    lobe_h: float,
    droop_y: float,
    needle_cols: list[RGBA],
    seed: int = 1,
    snow_cover: float = 0.48,
    n_lobes: int = 5,
) -> None:
    """Build ONE tiered conifer bough out of overlapping multi-lobed clusters (outer-to-center)."""
    if n_lobes < 3:
        n_lobes = 3
    # Draw deep indigo under-tier shadow pocket first so stacked tiers never merge into a flat triangle
    ink = R["ink"]
    for sx in range(int(cx - half_w * 0.72), int(cx + half_w * 0.72) + 1):
        u = (sx - cx) / max(1.0, half_w)
        sy = int(round(cy + droop_y * (u * u) + lobe_h * 0.55))
        for dy in range(0, 3):
            if 0 <= sx < c.w and 0 <= sy + dy < c.h and c.get_a(sx, sy + dy) != 0:
                c.px(sx, sy + dy, ink[0])

    # Order from outer wing tips inward to center-front lobe for natural 3/4 depth overlap
    indices = list(range(n_lobes))
    center = (n_lobes - 1) / 2.0
    indices.sort(key=lambda idx: -abs(idx - center))

    for idx in indices:
        if n_lobes == 1:
            u = 0.0
        else:
            u = (idx / (n_lobes - 1)) * 2.0 - 1.0  # -1 .. +1
        au = abs(u)
        lx = cx + u * (half_w * 0.78)
        ly = cy + droop_y * (au ** 1.35) + (1.0 - au) * 1.2
        lrx = max(3.2, (half_w / (n_lobes * 0.52)) * (1.08 - 0.22 * au))
        lry = max(2.8, lobe_h * (1.05 - 0.18 * au))
        sc = max(0.25, snow_cover - 0.06 * au + (0.04 if u < 0 else -0.03))
        draw_snowy_needle_lobe(
            c,
            lx,
            ly,
            lrx,
            lry,
            needle_cols,
            seed=seed * 13 + idx * 7,
            snow_cover=sc,
            spikiness=0.25,
            droop_skirt=1.8,
        )


def draw_icicle(c: Canvas, x: int, y_top: int, length: int, thick: bool = False) -> None:
    """Glistening translucent cyan icicle hanging vertically (drawn AFTER outlines)."""
    gl = R["glass"]
    wht = R["white"]
    for i in range(length):
        t = i / max(1, length - 1)
        if i == 0:
            col = wht[6]
        elif t < 0.35:
            col = gl[6]
        elif t < 0.72:
            col = gl[5]
        else:
            col = gl[4]
        c.px(x, y_top + i, col)
        if thick and i < length // 2:
            c.px(x + 1, y_top + i, gl[3] if i > 0 else gl[5])


# ---------------------------------------------------------------------------
# Color Palettes for SN02_B01 Conifers
# ---------------------------------------------------------------------------
SPRUCE_NEEDLES = [
    R["ink"][0],       # c0 deep indigo-pine outline
    R["foliage"][0],   # c1 deep crevice
    R["foliage"][1],   # c2 dark spruce blue-green
    R["foliage"][2],   # c3 mid spruce emerald
    R["foliage"][3],   # c4 lit spruce needle
    R["foliage"][5],   # c5 frosted sunlit needle tip
]

SILVER_FIR_NEEDLES = [
    R["ink"][0],       # c0 deep outline
    R["moss"][0],      # c1 dark slate-fir crevice
    R["moss"][1],      # c2 shadow silver-fir
    R["moss"][2],      # c3 mid frosty blue-green
    R["moss"][3],      # c4 lit silver-fir
    R["moss"][5],      # c5 silvery frost needle tip
]

PINE_EMERALD_NEEDLES = [
    R["ink"][0],       # c0 deep outline
    R["green"][0],     # c1 deep pine crevice
    R["green"][1],     # c2 dark pine green
    R["green"][2],     # c3 mid pine green
    R["green"][3],     # c4 lit pine green
    R["green"][4],     # c5 sunlit pine needle
]

CEDAR_NEEDLES = [
    R["ink"][0],       # c0 deep outline
    R["midori"][0],    # c1 deep cedar shadow
    R["midori"][1],    # c2 dark olive-pine
    R["midori"][2],    # c3 mid cedar green
    R["green"][2],     # c4 rich lit cedar
    R["midori"][4],    # c5 sunlit cedar tip
]

LARCH_GOLD_NEEDLES = [
    R["wood"][0],      # c0 dark cold-brown outline
    R["orange"][0],    # c1 deep russet crevice
    R["orange"][1],    # c2 dark amber needle
    R["orange"][3],    # c3 rich golden larch
    R["orange"][4],    # c4 bright honey-gold
    R["orange"][5],    # c5 sunlit pale gold tip
]

DARK_SPRUCE_BARK = [
    R["darkwood"][0],
    R["darkwood"][1],
    R["darkwood"][2],
    R["darkwood"][4],
    R["wood"][4],
]

RED_PINE_BARK = [
    R["aka"][0],
    R["aka"][2],
    R["aka"][4],
    R["aka"][5],
    R["aka"][6],
]

RED_CEDAR_BARK = [
    R["cha"][0],
    R["cha"][1],
    R["cha"][2],
    R["cha"][4],
    R["cha"][5],
]

SILVER_BARK = [
    R["stone"][0],
    R["stone"][1],
    R["stone"][2],
    R["stone"][4],
    R["stone"][5],
]


# ---------------------------------------------------------------------------
# 10 Generators for sn02_b01
# ---------------------------------------------------------------------------
def make_tre_spr() -> Canvas:
    """1. sn-w02-tre-spr (4x6 = 64x96): Towering Nordic spruce with heavy sunlit snow pillows."""
    c = Canvas(4, 6)
    draw_snow_ground_shadow(c, 33.0, 88.0, 24.0, 5.5, seed=11)
    draw_base_snowdrift(c, 31.5, 86.0, 14.5, 4.5, seed=12)
    draw_bark_trunk(c, 31.5, 31.5, 22, 87, 2.2, 4.5, 7.8, DARK_SPRUCE_BARK, style="spruce", seed=13)

    # 6 sweeping overlapping multi-lobed bough tiers from bottom skirt up to towering spire
    tiers = [
        # (cx, cy, half_w, lobe_h, droop_y, snow_cover, n_lobes, seed)
        (31.5, 71.0, 26.5, 7.5, 4.8, 0.45, 7, 101),
        (31.5, 57.5, 23.5, 7.0, 4.4, 0.49, 7, 102),
        (31.5, 44.5, 19.5, 6.5, 3.8, 0.52, 5, 103),
        (31.5, 32.5, 15.2, 6.0, 3.2, 0.54, 5, 104),
        (31.5, 21.5, 10.8, 5.2, 2.5, 0.56, 3, 105),
        (31.5, 12.0, 6.4, 4.6, 1.6, 0.58, 3, 106),
    ]
    for cx, cy, hw, lh, dr, sc, nl, sd in tiers:
        draw_tiered_snowy_bough(c, cx, cy, hw, lh, dr, SPRUCE_NEEDLES, seed=sd, snow_cover=sc, n_lobes=nl)

    # Pointed snowy spruce leader tip at apex (y=3..9)
    draw_snowy_needle_lobe(c, 31.5, 6.5, 3.6, 3.8, SPRUCE_NEEDLES, seed=109, snow_cover=0.60, spikiness=0.28)
    c.px(31, 2, R["ink"][2])
    c.px(31, 3, R["white"][6])
    c.px(32, 3, R["coolwhite"][3])

    # Tiny glistening icicles beneath heavily laden lower boughs
    for ix, iy, il in ((11, 78, 4), (22, 79, 3), (43, 79, 4), (52, 77, 3), (16, 63, 3), (47, 63, 3)):
        draw_icicle(c, ix, iy, il)
    return c


def make_tre_fir() -> Canvas:
    """2. sn-w02-tre-fir (3x5 = 48x80): Slender alpine silver fir with frosty blue-green needle clusters."""
    c = Canvas(3, 5)
    draw_snow_ground_shadow(c, 25.0, 73.0, 17.0, 4.5, seed=21)
    draw_base_snowdrift(c, 24.0, 71.5, 11.0, 3.8, seed=22)
    draw_bark_trunk(c, 24.0, 24.0, 16, 72, 1.8, 3.4, 5.8, SILVER_BARK, style="spruce", seed=23)

    tiers = [
        (24.0, 59.5, 18.2, 5.8, 2.4, 0.42, 5, 201),
        (24.0, 49.0, 15.8, 5.4, 2.0, 0.45, 5, 202),
        (24.0, 39.0, 13.2, 5.0, 1.7, 0.48, 5, 203),
        (24.0, 29.5, 10.6, 4.6, 1.4, 0.50, 3, 204),
        (24.0, 20.5, 7.8, 4.2, 1.1, 0.52, 3, 205),
        (24.0, 12.5, 5.2, 3.8, 0.8, 0.55, 3, 206),
    ]
    for cx, cy, hw, lh, dr, sc, nl, sd in tiers:
        draw_tiered_snowy_bough(c, cx, cy, hw, lh, dr, SILVER_FIR_NEEDLES, seed=sd, snow_cover=sc, n_lobes=nl)

    # Slender alpine silver spire leader (y=2..9)
    draw_snowy_needle_lobe(c, 24.0, 6.5, 3.0, 3.6, SILVER_FIR_NEEDLES, seed=209, snow_cover=0.55, spikiness=0.26)
    c.vline(24, 2, 4, R["white"][6])
    c.px(23, 3, R["coolwhite"][3])

    # Sparkling rime-frost glints on needle tips
    for fx, fy in ((10, 61), (16, 51), (31, 50), (14, 41), (33, 40), (18, 31), (29, 30)):
        c.px(fx, fy, R["glass"][6])
    return c


def make_tre_pin() -> Canvas:
    """3. sn-w02-tre-pin (4x5 = 64x80): Windswept gnarled northern Scots pine with red trunk & cloud pads."""
    c = Canvas(4, 5)
    draw_snow_ground_shadow(c, 33.0, 73.0, 22.0, 5.0, seed=31)
    draw_base_snowdrift(c, 25.0, 71.5, 12.5, 4.0, seed=32)

    # Windswept leaning S-curved reddish Scots pine trunk sweeping up-right
    draw_bark_trunk(
        c,
        cx_top=36.0,
        cx_bot=24.5,
        y_top=26,
        y_bot=72,
        w_top=2.6,
        w_mid=4.2,
        w_root=7.2,
        bark_cols=RED_PINE_BARK,
        style="pine_scaly",
        seed=33,
        curve_x=-5.2,
    )

    # Gnarled exposed reddish pine limbs reaching out to distinct foliage clouds
    draw_wood_limb(c, 28, 49, 15, 43, 2, RED_PINE_BARK, snow_top=True)
    draw_wood_limb(c, 33, 40, 49, 37, 2, RED_PINE_BARK, snow_top=True)
    draw_wood_limb(c, 35, 28, 22, 22, 2, RED_PINE_BARK, snow_top=True)
    draw_wood_limb(c, 36, 26, 45, 20, 2, RED_PINE_BARK, snow_top=True)

    # Back-upper pine crown cloud (lush multi-tiered Scots pine umbrella pads)
    for lx, ly, rx, ry, sc, sd in (
        (17.5, 25.0, 8.8, 5.2, 0.48, 300),
        (25.0, 18.0, 9.8, 5.6, 0.50, 301),
        (37.0, 15.5, 11.2, 6.0, 0.54, 302),
        (47.5, 19.5, 9.8, 5.5, 0.48, 303),
        (32.0, 11.5, 9.5, 5.2, 0.58, 304),
    ):
        draw_snowy_needle_lobe(c, lx, ly, rx, ry, PINE_EMERALD_NEEDLES, seed=sd, snow_cover=sc, spikiness=0.25)

    # Left lower wind-sheared pine bough pad (x=4..27, y=35..48) leaving red trunk visible in middle!
    for lx, ly, rx, ry, sc, sd in (
        (11.5, 42.0, 7.2, 4.8, 0.48, 311),
        (19.5, 40.5, 7.5, 5.0, 0.52, 312),
        (15.0, 38.0, 6.8, 4.4, 0.56, 313),
    ):
        draw_snowy_needle_lobe(c, lx, ly, rx, ry, PINE_EMERALD_NEEDLES, seed=sd, snow_cover=sc, spikiness=0.26)

    # Right windswept extended bough pad (x=36..60, y=29..44)
    for lx, ly, rx, ry, sc, sd in (
        (43.0, 36.5, 7.8, 5.0, 0.46, 321),
        (52.5, 35.5, 8.2, 5.0, 0.48, 322),
        (48.0, 32.5, 7.8, 4.6, 0.55, 323),
    ):
        draw_snowy_needle_lobe(c, lx, ly, rx, ry, PINE_EMERALD_NEEDLES, seed=sd, snow_cover=sc, spikiness=0.26)

    return c


def make_tre_tws() -> Canvas:
    """4. sn-w02-tre-tws (4x5 = 64x80): Twin huddled snow-laden spruce trunks sharing layered boughs."""
    c = Canvas(4, 5)
    draw_snow_ground_shadow(c, 33.0, 73.0, 25.0, 5.2, seed=41)
    draw_base_snowdrift(c, 32.0, 71.5, 19.5, 4.5, seed=42)

    # Left taller spruce trunk (x=21) & right shorter spruce trunk (x=43)
    draw_bark_trunk(c, 20.5, 21.5, 18, 72, 1.8, 3.4, 5.6, DARK_SPRUCE_BARK, style="spruce", seed=43)
    draw_bark_trunk(c, 43.0, 42.0, 26, 73, 1.6, 3.2, 5.4, DARK_SPRUCE_BARK, style="spruce", seed=44)

    # Left taller tree boughs (apex y=4)
    left_tiers = [
        (21.0, 58.0, 17.5, 5.8, 3.2, 0.46, 5, 401),
        (21.0, 46.5, 15.2, 5.4, 2.8, 0.50, 5, 402),
        (21.0, 35.5, 12.6, 5.0, 2.4, 0.53, 5, 403),
        (21.0, 25.0, 9.8, 4.6, 1.9, 0.55, 3, 404),
        (21.0, 15.5, 6.8, 4.0, 1.4, 0.57, 3, 405),
    ]
    for cx, cy, hw, lh, dr, sc, nl, sd in left_tiers:
        draw_tiered_snowy_bough(c, cx, cy, hw, lh, dr, SPRUCE_NEEDLES, seed=sd, snow_cover=sc, n_lobes=nl)
    draw_snowy_needle_lobe(c, 21.0, 8.0, 3.5, 3.8, SPRUCE_NEEDLES, seed=409, snow_cover=0.60)
    c.px(21, 3, R["white"][6])

    # Smooth cold occlusion pocket between left and right twin trees (darken snow to cool blue-grey, needles to deep indigo)
    snow_bright_set = {R["white"][4][:3], R["white"][5][:3], R["white"][6][:3], R["coolwhite"][3][:3]}
    for oy in range(28, 64):
        for ox in range(29, 35):
            if c.get_a(ox, oy) != 0:
                cur_rgb = tuple(int(v) for v in c.buf[oy, ox, :3])
                if cur_rgb in snow_bright_set:
                    c.px(ox, oy, R["coolwhite"][1])
                else:
                    c.px(ox, oy, R["ink"][0])

    # Right slightly shorter emerald-pine twin tree (apex y=13) overlapping in front-right
    right_tiers = [
        (42.5, 60.5, 17.0, 5.8, 3.2, 0.45, 5, 411),
        (42.5, 49.5, 14.5, 5.4, 2.7, 0.49, 5, 412),
        (42.5, 39.0, 11.8, 4.8, 2.2, 0.52, 3, 413),
        (42.5, 29.0, 8.8, 4.4, 1.7, 0.55, 3, 414),
        (42.5, 20.5, 5.8, 3.8, 1.2, 0.58, 3, 415),
    ]
    for cx, cy, hw, lh, dr, sc, nl, sd in right_tiers:
        draw_tiered_snowy_bough(c, cx, cy, hw, lh, dr, PINE_EMERALD_NEEDLES, seed=sd, snow_cover=sc, n_lobes=nl)
    draw_snowy_needle_lobe(c, 42.5, 14.5, 3.2, 3.4, PINE_EMERALD_NEEDLES, seed=419, snow_cover=0.60)
    c.px(42, 10, R["white"][6])
    return c


def make_tre_sap() -> Canvas:
    """5. sn-w02-tre-sap (2x3 = 32x48): Compact young snow-dusted conifer sapling."""
    c = Canvas(2, 3)
    draw_snow_ground_shadow(c, 16.5, 43.0, 10.5, 3.2, seed=51)
    draw_base_snowdrift(c, 16.0, 41.5, 7.5, 2.8, seed=52)
    draw_bark_trunk(c, 16.0, 16.0, 16, 42, 1.2, 2.0, 3.4, DARK_SPRUCE_BARK, style="spruce", seed=53)

    # 3 lively asymmetric multi-lobed sapling whorls + puffy snow hat
    draw_tiered_snowy_bough(c, 16.0, 33.0, 11.5, 4.6, 2.0, SPRUCE_NEEDLES, seed=501, snow_cover=0.44, n_lobes=3)
    draw_tiered_snowy_bough(c, 16.0, 23.5, 9.2, 4.2, 1.6, SPRUCE_NEEDLES, seed=502, snow_cover=0.50, n_lobes=3)
    draw_tiered_snowy_bough(c, 16.0, 15.0, 6.4, 3.8, 1.2, SPRUCE_NEEDLES, seed=503, snow_cover=0.56, n_lobes=3)
    draw_snowy_needle_lobe(c, 16.0, 8.5, 3.6, 3.8, SPRUCE_NEEDLES, seed=509, snow_cover=0.64, spikiness=0.28)
    c.px(16, 4, R["white"][6])
    return c


def make_tre_ced() -> Canvas:
    """6. sn-w02-tre-ced (4x6 = 64x96): Ancient buttressed northern red cedar with drooping snowy curtains."""
    c = Canvas(4, 6)
    draw_snow_ground_shadow(c, 33.0, 88.5, 26.0, 6.0, seed=61)
    draw_base_snowdrift(c, 32.0, 86.5, 18.0, 4.8, seed=62)

    # Massive ancient fluted red-cedar trunk with wide buttress roots & dark root hollow
    draw_bark_trunk(c, 32.0, 32.0, 24, 88, 4.2, 6.8, 12.2, RED_CEDAR_BARK, style="fluted", seed=63)
    # Dark root hollow pocket at base center (x=30..33, y=81..86)
    c.polygon([(30, 86), (31, 80), (33, 81), (34, 86)], R["ink"][0])
    c.hline(30, 34, 87, R["white"][4])

    # Broad heavy drooping cedar curtain boughs with thick cascading snow blankets
    tiers = [
        (32.0, 68.0, 27.5, 8.2, 6.2, 0.50, 7, 601),
        (32.0, 54.0, 25.5, 7.8, 5.6, 0.53, 7, 602),
        (32.0, 40.5, 22.0, 7.2, 4.8, 0.56, 5, 603),
        (32.0, 28.0, 17.5, 6.6, 4.0, 0.58, 5, 604),
        (32.0, 17.5, 12.5, 5.8, 3.0, 0.60, 5, 605),
    ]
    for cx, cy, hw, lh, dr, sc, nl, sd in tiers:
        draw_tiered_snowy_bough(c, cx, cy, hw, lh, dr, CEDAR_NEEDLES, seed=sd, snow_cover=sc, n_lobes=nl)

    # Rounded ancient cedar crown dome (not sharp spire — multi-lobed old-growth dome!)
    draw_snowy_needle_lobe(c, 27.5, 10.5, 6.5, 4.8, CEDAR_NEEDLES, seed=608, snow_cover=0.62)
    draw_snowy_needle_lobe(c, 36.5, 11.0, 6.2, 4.6, CEDAR_NEEDLES, seed=609, snow_cover=0.58)
    draw_snowy_needle_lobe(c, 32.0, 8.2, 6.8, 4.8, CEDAR_NEEDLES, seed=610, snow_cover=0.65)

    for ix, iy, il in ((8, 76, 4), (19, 77, 3), (45, 77, 4), (55, 75, 4), (12, 61, 3), (52, 61, 3)):
        draw_icicle(c, ix, iy, il)
    return c


def make_tre_lrc() -> Canvas:
    """7. sn-w02-tre-lrc (3x5 = 48x80): Late-autumn northern larch blending golden-amber needles & snow."""
    c = Canvas(3, 5)
    draw_snow_ground_shadow(c, 25.0, 73.0, 18.0, 4.6, seed=71)
    draw_base_snowdrift(c, 24.0, 71.5, 11.5, 3.8, seed=72)

    # Fallen golden larch needles speckled on the base snowdrift
    for gx, gy in ((16, 72), (19, 73), (28, 72), (31, 71), (22, 74)):
        c.px(gx, gy, R["orange"][4])

    draw_bark_trunk(c, 24.0, 24.0, 14, 72, 1.8, 3.4, 6.0, DARK_SPRUCE_BARK, style="fluted", seed=73)

    # Airy larch tiers where woody limbs peek slightly between golden-amber needle puffs & fresh snow
    tiers = [
        (24.0, 58.0, 19.0, 5.6, 3.2, 0.36, 5, 701),
        (24.0, 46.5, 16.5, 5.2, 2.8, 0.39, 5, 702),
        (24.0, 35.5, 13.8, 4.8, 2.3, 0.42, 5, 703),
        (24.0, 25.0, 10.6, 4.4, 1.8, 0.45, 3, 704),
        (24.0, 15.5, 7.4, 4.0, 1.3, 0.48, 3, 705),
    ]
    for cx, cy, hw, lh, dr, sc, nl, sd in tiers:
        draw_tiered_snowy_bough(c, cx, cy, hw, lh, dr, LARCH_GOLD_NEEDLES, seed=sd, snow_cover=sc, n_lobes=nl)

    draw_snowy_needle_lobe(c, 24.0, 8.2, 4.2, 4.0, LARCH_GOLD_NEEDLES, seed=709, snow_cover=0.50, spikiness=0.28)
    c.px(24, 3, R["white"][6])
    c.px(24, 4, R["orange"][4])
    return c


def make_tre_ded() -> Canvas:
    """8. sn-w02-tre-ded (3x4 = 48x64): Bleached frost-rimed dead conifer snag bristling with cyan icicles."""
    c = Canvas(3, 4)
    draw_snow_ground_shadow(c, 25.0, 57.5, 16.0, 4.2, seed=81)
    draw_base_snowdrift(c, 23.5, 56.0, 12.0, 3.8, seed=82)

    bleached = [
        R["wood"][0],
        R["cedar"][1],
        R["cedar"][3],
        R["cedar"][5],
        R["kinari"][5],
    ]
    # Twisted skeletal dead trunk tapering to snapped lightning-splintered top
    draw_bark_trunk(c, 25.0, 23.0, 11, 57, 1.8, 4.0, 7.6, bleached, style="fluted", seed=83, curve_x=-2.2)

    # Splintered jagged top forks & dark hollow vertical bark fissure
    c.vline(23, 30, 49, R["darkwood"][0])
    c.vline(24, 34, 47, R["wood"][1])
    draw_wood_limb(c, 25, 13, 22, 5, 1, bleached, snow_top=True)
    draw_wood_limb(c, 26, 15, 29, 7, 1, bleached, snow_top=True)

    # Crooked skeletal dead conifer branches left & right
    limbs = [
        (22, 43, 7, 38, 2),
        (25, 40, 40, 35, 2),
        (22, 31, 9, 24, 2),
        (25, 28, 39, 22, 2),
        (23, 20, 13, 14, 1),
        (25, 19, 35, 14, 1),
    ]
    for x0, y0, x1, y1, th in limbs:
        draw_wood_limb(c, x0, y0, x1, y1, th, bleached, snow_top=True)
        # Secondary dead twigs
        mx, my = (x0 + x1) // 2, (y0 + y1) // 2
        tx = mx - 3 if x1 < x0 else mx + 3
        draw_wood_limb(c, mx, my, tx, my + 4, 1, bleached, snow_top=False)

    # Small snow cushion lodged in main crotch + sparkling cyan icicles hanging along limbs
    draw_base_snowdrift(c, 24.0, 28.0, 3.8, 1.8, seed=85)
    icicles = [
        (9, 39, 6, False),
        (14, 40, 5, True),
        (18, 42, 4, False),
        (31, 38, 5, True),
        (37, 36, 6, False),
        (11, 25, 5, False),
        (16, 27, 4, False),
        (32, 25, 5, False),
        (37, 23, 5, False),
        (15, 15, 4, False),
        (33, 15, 4, False),
    ]
    for ix, iy, il, thk in icicles:
        draw_icicle(c, ix, iy, il, thick=thk)
    return c


def make_tre_clm() -> Canvas:
    """9. sn-w02-tre-clm (5x5 = 80x80): Dense trio of staggered snow-capped northern conifers."""
    c = Canvas(5, 5)
    draw_snow_ground_shadow(c, 41.0, 73.0, 34.0, 5.8, seed=91)
    draw_base_snowdrift(c, 22.0, 71.0, 14.0, 4.0, seed=92)
    draw_base_snowdrift(c, 57.0, 72.0, 15.0, 4.2, seed=93)
    draw_base_snowdrift(c, 40.0, 70.0, 15.0, 4.0, seed=94)

    # 1) Back-center tallest dark Nordic spruce (cx=40, apex y=3)
    draw_bark_trunk(c, 40.0, 40.0, 16, 70, 2.0, 3.8, 6.2, DARK_SPRUCE_BARK, style="spruce", seed=95)
    for cy, hw, lh, dr, sc, nl, sd in (
        (56.0, 19.0, 6.0, 3.5, 0.45, 5, 901),
        (44.5, 16.5, 5.6, 3.0, 0.48, 5, 902),
        (33.5, 13.8, 5.2, 2.5, 0.52, 5, 903),
        (23.5, 10.5, 4.8, 2.0, 0.55, 3, 904),
        (14.5, 7.2, 4.2, 1.4, 0.58, 3, 905),
    ):
        draw_tiered_snowy_bough(c, 40.0, cy, hw, lh, dr, SPRUCE_NEEDLES, seed=sd, snow_cover=sc, n_lobes=nl)
    draw_snowy_needle_lobe(c, 40.0, 7.5, 3.6, 3.6, SPRUCE_NEEDLES, seed=909, snow_cover=0.62)
    c.px(40, 3, R["white"][6])

    # Smooth cold separation shadow on back tree before front two trees overlap
    snow_bright_set = {R["white"][4][:3], R["white"][5][:3], R["white"][6][:3], R["coolwhite"][3][:3]}
    for oy in range(24, 66):
        for ox in range(25, 55):
            if c.get_a(ox, oy) != 0 and (ox < 32 or ox > 48):
                cur_rgb = tuple(int(v) for v in c.buf[oy, ox, :3])
                if cur_rgb in snow_bright_set:
                    c.px(ox, oy, R["coolwhite"][1])
                else:
                    c.px(ox, oy, R["ink"][0])

    # 2) Mid-left frosty silver fir (cx=20, apex y=12)
    draw_bark_trunk(c, 20.0, 20.0, 24, 72, 1.6, 3.2, 5.2, SILVER_BARK, style="spruce", seed=96)
    for cy, hw, lh, dr, sc, nl, sd in (
        (60.5, 16.0, 5.4, 2.6, 0.44, 5, 911),
        (50.0, 13.8, 5.0, 2.2, 0.47, 5, 912),
        (40.0, 11.4, 4.6, 1.8, 0.50, 3, 913),
        (30.5, 8.8, 4.2, 1.4, 0.53, 3, 914),
        (21.5, 6.0, 3.8, 1.0, 0.56, 3, 915),
    ):
        draw_tiered_snowy_bough(c, 20.0, cy, hw, lh, dr, SILVER_FIR_NEEDLES, seed=sd, snow_cover=sc, n_lobes=nl)
    draw_snowy_needle_lobe(c, 20.0, 15.0, 3.2, 3.4, SILVER_FIR_NEEDLES, seed=919, snow_cover=0.58)
    c.px(20, 11, R["white"][6])

    # 3) Front-right emerald spruce-pine (cx=59, apex y=15)
    draw_bark_trunk(c, 59.0, 59.0, 28, 73, 1.6, 3.2, 5.4, RED_CEDAR_BARK, style="spruce", seed=97)
    for cy, hw, lh, dr, sc, nl, sd in (
        (62.0, 17.0, 5.6, 3.0, 0.45, 5, 921),
        (51.5, 14.5, 5.2, 2.5, 0.49, 5, 922),
        (41.5, 11.8, 4.8, 2.0, 0.52, 3, 923),
        (32.0, 8.8, 4.4, 1.5, 0.55, 3, 924),
        (23.5, 5.8, 3.8, 1.0, 0.58, 3, 925),
    ):
        draw_tiered_snowy_bough(c, 59.0, cy, hw, lh, dr, PINE_EMERALD_NEEDLES, seed=sd, snow_cover=sc, n_lobes=nl)
    draw_snowy_needle_lobe(c, 59.0, 17.5, 3.2, 3.4, PINE_EMERALD_NEEDLES, seed=929, snow_cover=0.60)
    c.px(59, 13, R["white"][6])
    return c


def make_tre_bsh() -> Canvas:
    """10. sn-w02-tre-bsh (3x2 = 48x32): Spreading alpine juniper shrub with clustered needles & snow drifts."""
    c = Canvas(3, 2)
    draw_snow_ground_shadow(c, 24.5, 27.0, 19.5, 3.8, seed=101)
    draw_base_snowdrift(c, 24.0, 26.0, 16.5, 3.2, seed=102)

    # Low gnarled juniper root branches peeking under center
    draw_wood_limb(c, 24, 25, 16, 21, 2, RED_CEDAR_BARK, snow_top=False)
    draw_wood_limb(c, 24, 25, 33, 21, 2, RED_CEDAR_BARK, snow_top=False)

    # Multi-lobed spreading alpine juniper puffs (back lobes first, front lobes overlapping)
    lobes = [
        (13.0, 17.5, 8.5, 5.4, SILVER_FIR_NEEDLES, 0.44, 1001),
        (35.0, 18.0, 8.5, 5.2, SILVER_FIR_NEEDLES, 0.42, 1002),
        (24.0, 13.5, 10.5, 6.0, SPRUCE_NEEDLES, 0.52, 1003),
        (16.5, 20.5, 8.2, 5.0, SPRUCE_NEEDLES, 0.46, 1004),
        (31.5, 20.5, 8.2, 5.0, SPRUCE_NEEDLES, 0.44, 1005),
        (24.0, 19.0, 9.0, 5.4, SILVER_FIR_NEEDLES, 0.50, 1006),
    ]
    for lx, ly, rx, ry, cols, sc, sd in lobes:
        draw_snowy_needle_lobe(c, lx, ly, rx, ry, cols, seed=sd, snow_cover=sc, spikiness=0.28, droop_skirt=1.4)

    # A few frosty dark-blue juniper berries tucked in the green needles
    for bx, by in ((12, 21), (19, 22), (28, 22), (35, 21)):
        c.px(bx, by, R["navy"][2])
        c.px(bx, by - 1, R["blue"][4])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("sn-w02-tre-spr", 4, 6, "Class A", make_tre_spr),
    ("sn-w02-tre-fir", 3, 5, "Class A", make_tre_fir),
    ("sn-w02-tre-pin", 4, 5, "Class A", make_tre_pin),
    ("sn-w02-tre-tws", 4, 5, "Class A", make_tre_tws),
    ("sn-w02-tre-sap", 2, 3, "Class A", make_tre_sap),
    ("sn-w02-tre-ced", 4, 6, "Class A", make_tre_ced),
    ("sn-w02-tre-lrc", 3, 5, "Class A", make_tre_lrc),
    ("sn-w02-tre-ded", 3, 4, "Class A", make_tre_ded),
    ("sn-w02-tre-clm", 5, 5, "Class A", make_tre_clm),
    ("sn-w02-tre-bsh", 3, 2, "Class B", make_tre_bsh),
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
        "SN02 Frost Taiga & Fjord Wild - Batch sn02_b01 Snow-Laden Nordic Conifers: Spruce, Silver Fir, Scots Pine, Cedar & Larch (4x QA)",
        fill=(235, 240, 248, 255),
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

        short_id = item_id.replace("sn-w02-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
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
        disk_buf = np.array(Image.open(out_path).convert("RGBA"), dtype=np.uint8)
        verify_buffer_strict(item_id, disk_buf, wt * 16, ht * 16, allowed_rgbs)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"PASS {out_path.name} ({canvas.w}x{canvas.h}px, pv=0, av=0, blk=0)")

    verify_against_catalog(generated)
    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH} (10/10 PASS)")


if __name__ == "__main__":
    main()
