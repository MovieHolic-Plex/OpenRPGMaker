#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b02.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b02
Title: 바람에 날리는 하늘 버들·에테르 소나무·구름 나무군 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with clustered multi-lobed organic foliage,
cascading willow curtains, tiered pine needle pads, feathery fronds, and blooming shrubs.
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
BATCH_KEY = "si03_b02"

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
    """Crisp pixel-art canvas strictly locked to sky-island.json RGBA tuples."""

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
# Shared Botanical & Foliage Primitives
# ---------------------------------------------------------------------------
PALE_BARK = [R["cedar"][0], R["cedar"][1], R["cedar"][3], R["cedar"][5], R["cedar"][6]]
PINE_BARK = [R["wood"][0], R["wood"][2], R["cedar"][2], R["cedar"][4], R["cedar"][6]]

EMERALD_DEEP = [R["foliage"][0], R["foliage"][1], R["foliage"][2], R["foliage"][3], R["foliage"][4], R["foliage"][5]]
EMERALD_SUN = [R["foliage"][0], R["foliage"][2], R["foliage"][3], R["foliage"][4], R["foliage"][5], R["foliage"][6]]
MEADOW_SUN = [R["green"][0], R["green"][1], R["green"][2], R["green"][3], R["green"][4], R["green"][5]]
AETHER_TEAL = [R["teal"][0], R["teal"][1], R["teal"][2], R["teal"][3], R["teal"][4], R["teal"][5]]
CLOUD_PUFF = [R["tile"][2], R["tile"][3], R["tile"][5], R["coolwhite"][3], R["white"][5], R["white"][6]]


def draw_sky_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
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
            jag = 0.09 * math.sin(ang * 11.0 + seed) + 0.06 * math.cos(ang * 7.0 - seed)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.74 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[1])


def draw_sculpted_trunk(
    c: Canvas,
    pts_center: list[tuple[float, float, float]],
    bark_cols: list[RGBA],
    style: str = "fluted",
    seed: int = 1,
) -> None:
    c_out, c_shd, c_mid, c_lit, c_hi = bark_cols
    for seg_i in range(len(pts_center) - 1):
        x_a, y_a, w_a = pts_center[seg_i]
        x_b, y_b, w_b = pts_center[seg_i + 1]
        ya = int(round(y_a))
        yb = int(round(y_b))
        steps = max(1, yb - ya)
        is_last = seg_i == len(pts_center) - 2
        for s in range(steps + 1):
            t = s / steps
            y = ya + s
            st = t * t * (3.0 - 2.0 * t)
            cx = x_a + (x_b - x_a) * st
            hw = w_a + (w_b - w_a) * (t * t if is_last else st)
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            span = max(1, x1 - x0)
            for x in range(x0, x1 + 1):
                if is_last and t > 0.75 and span >= 7:
                    rel = (x - cx) / max(1.0, hw)
                    if 0.20 < abs(rel) < 0.44 and t > 0.84:
                        continue
                if x == x0 or x == x1:
                    c.px(x, y, c_out if x == x1 else c_shd)
                    continue
                u = (x - x0) / span
                if style == "ringed":
                    ring = (y + seed) % 4 == 0
                    if ring:
                        col = c_shd if u > 0.4 else c_mid
                    elif u < 0.35:
                        col = c_hi
                    elif u < 0.72:
                        col = c_lit
                    else:
                        col = c_mid
                elif style == "scaly":
                    scale = ((x + (y // 2) + seed) % 3 == 0) and (y % 2 == 0)
                    if scale:
                        col = c_shd if u > 0.45 else c_mid
                    elif u < 0.32:
                        col = c_hi
                    elif u < 0.68:
                        col = c_lit
                    else:
                        col = c_shd
                else:
                    flute = ((x + (y // 4) + seed) % 3) == 0
                    if u < 0.28:
                        col = c_hi if not flute else c_lit
                    elif u < 0.58:
                        col = c_lit if not flute else c_mid
                    elif u < 0.82:
                        col = c_mid if not flute else c_shd
                    else:
                        col = c_shd
                c.px(x, y, col)


def draw_bough(c: Canvas, x0: int, y0: int, x1: int, y1: int, bark_cols: list[RGBA], thick: int = 2) -> None:
    c_out, c_shd, c_mid, c_lit, c_hi = bark_cols
    if thick >= 3:
        c.line(x0, y0 + 2, x1, y1 + 2, c_out)
        c.line(x0, y0 + 1, x1, y1 + 1, c_mid)
        c.line(x0, y0, x1, y1, c_lit)
        c.line(x0, y0 - 1, x1, y1 - 1, c_hi)
    elif thick == 2:
        c.line(x0, y0 + 1, x1, y1 + 1, c_shd)
        c.line(x0, y0, x1, y1, c_lit)
        c.line(x0, y0 - 1, x1, y1 - 1, c_mid)
    else:
        c.line(x0, y0 + 1, x1, y1 + 1, c_shd)
        c.line(x0, y0, x1, y1, c_lit)


def draw_foliage_lobe(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    scallop: float = 0.26,
    flat_bottom: float = 0.15,
    sprigs: int = 11,
) -> None:
    """Multi-lobed scalloped pixel-art leaf cluster (NEVER a smooth oval!)."""
    c0, c1, c2, c3, c4, c5 = cols
    pad = int(max(rx, ry) * 0.45) + 3
    x_min = max(0, int(cx - rx - pad))
    x_max = min(c.w - 1, int(cx + rx + pad))
    y_min = max(0, int(cy - ry - pad))
    y_max = min(c.h - 1, int(cy + ry + pad))

    p1 = (seed * 1.91) % 6.28
    p2 = (seed * 3.17) % 6.28
    p3 = (seed * 4.73) % 6.28

    mask: set[tuple[int, int]] = set()
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            dx = (x - cx) / max(1.0, rx)
            dy = (y - cy) / max(1.0, ry)
            if flat_bottom > 0.0 and dy > 0.0:
                dy *= 1.0 + flat_bottom
            ang = math.atan2(dy, dx)
            bump = (
                scallop * 0.52 * math.sin(ang * 5.0 + p1)
                + scallop * 0.34 * math.cos(ang * 9.0 + p2)
                + scallop * 0.22 * math.sin(ang * 15.0 + p3)
            )
            if math.hypot(dx, dy) <= 1.0 + bump:
                mask.add((x, y))

    for x, y in mask:
        is_edge = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        dx = (x - cx) / max(1.0, rx)
        dy = (y - cy) / max(1.0, ry)
        if is_edge:
            if dx + dy < -0.50:
                c.px(x, y, c2 if (x + y + seed) % 2 == 0 else c3)
            elif dx + dy < 0.20:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue

        cell_x = (x + seed * 3) // 3
        cell_y = (y + (cell_x % 2) + seed) // 2
        clump_h = ((cell_x * 29 + cell_y * 19 + seed * 11) % 17) / 17.0 - 0.5
        local_top = ((y + (cell_x % 2) + seed) % 2) == 0
        crevice = (((x * 11 + y * 23 + seed * 7) % 13) == 0) and (dy > -0.15)

        illum = -(dx * 0.50 + dy * 0.72) + clump_h * 0.36 + (0.10 if local_top else -0.08)
        d_sun = math.hypot(dx + 0.34, dy + 0.38)
        illum += max(0.0, 0.42 - d_sun * 0.40)

        if crevice and illum < 0.22:
            col = c1
        elif illum > 0.65:
            col = c5
        elif illum > 0.35:
            col = c4
        elif illum > 0.04:
            col = c3
        elif illum > -0.26:
            col = c2
        else:
            col = c1
        c.px(x, y, col)

    for i in range(sprigs):
        ang = (2.0 * math.pi * i / max(1, sprigs)) + p1 * 0.4
        ca, sa = math.cos(ang), math.sin(ang)
        eff_ry = ry * (0.82 if (flat_bottom > 0 and sa > 0) else 1.0)
        tx = int(round(cx + (rx + 0.6) * ca))
        ty = int(round(cy + (eff_ry + 0.6) * sa))
        if ca + sa < -0.25:
            c.px(tx, ty, c4 if i % 2 == 0 else c3)
        elif ca + sa < 0.45:
            c.px(tx, ty, c2)
        else:
            c.px(tx, ty, c0)


def draw_root_turf(c: Canvas, cx: int, cy: int, rx: int, seed: int = 1) -> None:
    fol = R["foliage"]
    grn = R["green"]
    for i in range(-rx, rx + 1, 2):
        by = cy + (((i * 13 + seed * 7) % 5) - 2)
        bx = cx + i
        c.px(bx, by, fol[2])
        if (i + seed) % 3 == 0:
            c.px(bx, by - 1, grn[4])


# ---------------------------------------------------------------------------
# 10 Sky-Flora Tree & Garden Generators (si03_b02)
# ---------------------------------------------------------------------------
def gen_flr_wil() -> Canvas:
    """si-w03-flr-wil (4x5 = 64x80): Graceful weeping sky-willow with cascading leaf curtains."""
    c = Canvas(4, 5)
    draw_sky_shadow(c, 32, 72, 23, 5.5, seed=11)

    # Back willow curtains (darker teal/emerald)
    for sx in range(11, 54, 4):
        y_start = 24 + int(4 * abs(sx - 32) / 22.0)
        y_end = 56 + ((sx * 7) % 10)
        sway = 1 if sx > 30 else 0
        for y in range(y_start, y_end):
            drift = int(((y - y_start) ** 1.25) * 0.06) + sway
            col = R["foliage"][1] if (y + sx) % 3 == 0 else R["teal"][1]
            c.px(sx + drift, y, col)

    # Graceful S-curved pale willow trunk + arching fountain branches
    draw_sculpted_trunk(
        c,
        [(31, 28, 2.5), (29, 46, 3.6), (32, 60, 4.8), (32, 72, 10.5)],
        PALE_BARK,
        style="fluted",
        seed=12,
    )
    draw_bough(c, 30, 38, 16, 26, PALE_BARK, thick=3)
    draw_bough(c, 32, 37, 48, 26, PALE_BARK, thick=3)
    draw_root_turf(c, 32, 73, 17, seed=13)

    # Multi-lobed dome crown pads where weeping curtains originate
    for lx, ly, rx, ry, cols, sd in [
        (16, 25, 9.5, 6.5, EMERALD_SUN, 14),
        (48, 26, 9.5, 6.5, EMERALD_SUN, 15),
        (24, 17, 10, 6.5, AETHER_TEAL, 16),
        (40, 18, 10, 6.5, AETHER_TEAL, 17),
        (32, 13, 10.5, 6.5, MEADOW_SUN, 18),
        (32, 23, 9.5, 6, AETHER_TEAL, 19),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.26)

    # Front cascading beaded pale-teal & emerald willow leaf curtains (sweeping slightly rightward in breeze)
    curtains = [
        (9, 27, 58, True),
        (13, 25, 63, True),
        (17, 23, 60, True),
        (21, 22, 54, True),
        (25, 25, 49, False),
        (39, 25, 51, False),
        (43, 23, 59, False),
        (47, 24, 64, False),
        (51, 26, 61, False),
        (55, 28, 55, False),
    ]
    for sx, y0, y1, sunlit_left in curtains:
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            wx = sx + int(round(t * t * 3.2))
            bead = (y + sx) % 3
            if y == y1:
                c.px(wx, y, R["teal"][5] if sunlit_left else R["foliage"][5])
            elif bead == 0:
                c.px(wx, y, R["teal"][5] if sunlit_left else R["teal"][4])
                c.px(wx - 1, y, R["green"][5] if sunlit_left else R["foliage"][3])
            elif bead == 1:
                c.px(wx, y, R["foliage"][4] if sunlit_left else R["foliage"][2])
                c.px(wx + 1, y, R["teal"][2])
            else:
                c.px(wx, y, R["teal"][3] if sunlit_left else R["foliage"][1])

    # Luminous sky motes around willow curtains (drawn AFTER everything)
    for mx, my in [(6, 48), (58, 46), (20, 66), (45, 67)]:
        c.px(mx, my, R["white"][6])
        c.px(mx + 1, my, R["teal"][5])
    return c


def gen_flr_pin() -> Canvas:
    """si-w03-flr-pin (4x5 = 64x80): Wind-sculpted sky-pine with horizontal tiered needle pads."""
    c = Canvas(4, 5)
    draw_sky_shadow(c, 31, 72, 22, 5.5, seed=21)

    # Back lower needle cloud pad
    draw_foliage_lobe(c, 45, 44, 11, 5.0, EMERALD_DEEP, seed=22, scallop=0.28, flat_bottom=0.45)
    draw_foliage_lobe(c, 19, 38, 11, 5.0, EMERALD_DEEP, seed=23, scallop=0.28, flat_bottom=0.45)

    # Sinuous bonsai-like wind-sculpted pine trunk with scaly bark & horizontal branches!
    draw_sculpted_trunk(
        c,
        [(33, 18, 1.8), (25, 32, 2.8), (35, 48, 3.8), (29, 61, 4.8), (31, 72, 10.5)],
        PINE_BARK,
        style="scaly",
        seed=24,
    )
    # Exposed horizontal crooked pine limbs holding each flat needle pad
    draw_bough(c, 34, 49, 49, 46, PINE_BARK, thick=3)
    draw_bough(c, 27, 39, 14, 37, PINE_BARK, thick=3)
    draw_bough(c, 27, 29, 46, 28, PINE_BARK, thick=2)
    draw_bough(c, 30, 22, 18, 20, PINE_BARK, thick=2)
    draw_root_turf(c, 31, 73, 17, seed=25)

    # Distinct flat-bottomed horizontal cloud-pine needle pads (clearly separated so branches show!)
    pine_pads = [
        # (cx, cy, rx, ry, cols, seed)
        (48, 43, 11.5, 4.8, EMERALD_SUN, 26),
        (41, 45, 8.5, 4.2, EMERALD_DEEP, 27),
        (14, 35, 11.5, 5.0, EMERALD_SUN, 28),
        (23, 36, 8.5, 4.2, MEADOW_SUN, 29),
        (46, 26, 11.5, 5.0, EMERALD_SUN, 30),
        (37, 28, 8.5, 4.2, AETHER_TEAL, 31),
        (17, 19, 10.5, 4.8, MEADOW_SUN, 32),
        (33, 12, 12.5, 5.5, MEADOW_SUN, 33),
        (26, 13, 8.5, 4.5, AETHER_TEAL, 34),
    ]
    for lx, ly, rx, ry, cols, sd in pine_pads:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.29, flat_bottom=0.50, sprigs=13)
    return c


def gen_flr_cld() -> Canvas:
    """si-w03-flr-cld (3x4 = 48x64): Whimsical sky-island cotton tree with cream & powder-blue puffs."""
    c = Canvas(3, 4)
    draw_sky_shadow(c, 24, 57, 15, 4.5, seed=31)

    # Back powder-blue shaded cloud puffs
    draw_foliage_lobe(c, 13, 29, 8.5, 6.5, CLOUD_PUFF, seed=32, scallop=0.25)
    draw_foliage_lobe(c, 35, 28, 8.5, 6.5, CLOUD_PUFF, seed=33, scallop=0.25)

    # Whimsical slender warm trunk splitting into 3 delicate branches
    draw_sculpted_trunk(
        c,
        [(24, 27, 1.8), (23, 42, 2.6), (24, 57, 6.8)],
        PALE_BARK,
        style="fluted",
        seed=34,
    )
    draw_bough(c, 23, 37, 12, 29, PALE_BARK, thick=2)
    draw_bough(c, 24, 36, 36, 28, PALE_BARK, thick=2)
    draw_root_turf(c, 24, 57, 12, seed=35)

    # Billowy cumulus cotton-candy cream & powder-blue multi-lobed puffs
    bright_cloud = [R["tile"][3], R["tile"][4], R["coolwhite"][3], R["white"][4], R["white"][5], R["white"][6]]
    for lx, ly, rx, ry, cols, sd in [
        (11, 26, 8.5, 6.5, CLOUD_PUFF, 36),
        (37, 25, 8.5, 6.5, CLOUD_PUFF, 37),
        (24, 28, 9.0, 6.5, bright_cloud, 38),
        (17, 17, 9.0, 7.0, bright_cloud, 39),
        (31, 17, 8.5, 6.5, CLOUD_PUFF, 40),
        (24, 11, 9.5, 6.5, bright_cloud, 41),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.26, flat_bottom=0.18)

    # Tiny floating cotton fluff wisps
    for wx, wy in [(5, 35), (42, 34), (9, 11), (39, 10)]:
        c.px(wx, wy, R["white"][6])
        c.px(wx + 1, wy, R["coolwhite"][4])
    return c


def gen_flr_cyp() -> Canvas:
    """si-w03-flr-cyp (2x5 = 32x80): Slender spire-shaped sky-cypress with tufted tiers."""
    c = Canvas(2, 5)
    draw_sky_shadow(c, 16, 73, 9, 3.5, seed=41)

    # Short sturdy trunk base & mossy turf
    draw_sculpted_trunk(
        c,
        [(16, 56, 2.0), (16, 73, 4.8)],
        PINE_BARK,
        style="fluted",
        seed=42,
    )
    draw_root_turf(c, 16, 73, 8, seed=43)

    # 8 stacked overlapping flame-tufted cypress foliage tiers (bottom -> top spire!)
    # NEVER a smooth cigar oval: each tier has scalloped jagged bough tufts & distinct overlap shadow
    tiers = [
        (16, 58, 9.2, 6.0, EMERALD_DEEP, 44),
        (14, 52, 7.5, 5.5, EMERALD_SUN, 45),
        (18, 50, 7.2, 5.2, EMERALD_DEEP, 46),
        (16, 43, 8.0, 5.8, EMERALD_SUN, 47),
        (15, 35, 7.2, 5.5, MEADOW_SUN, 48),
        (17, 28, 6.2, 5.0, EMERALD_SUN, 49),
        (16, 21, 5.0, 4.8, MEADOW_SUN, 50),
        (16, 14, 3.8, 4.5, AETHER_TEAL, 51),
    ]
    for lx, ly, rx, ry, cols, sd in tiers:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.28, flat_bottom=0.10, sprigs=9)

    # Pointed spire tip tuft at top (y=6..11)
    c.vline(16, 6, 11, R["foliage"][4])
    c.vline(15, 8, 11, R["green"][5])
    c.vline(17, 8, 11, R["foliage"][1])
    c.px(16, 5, R["teal"][5])
    return c


def draw_palm_frond(
    c: Canvas,
    x0: int,
    y0: int,
    ang_deg: float,
    length: float,
    droop: float,
    bright: bool = True,
) -> None:
    """Draw an arching pinnate sky-palm frond with serrated drooping leaflets."""
    rad = math.radians(ang_deg)
    steps = int(length * 1.4)
    spine_col = R["green"][5] if bright else R["foliage"][4]
    leaf_hi = R["teal"][5] if bright else R["foliage"][5]
    leaf_mid = R["foliage"][4] if bright else R["foliage"][3]
    leaf_shd = R["foliage"][1] if bright else R["foliage"][0]

    for s in range(1, steps + 1):
        t = s / steps
        fx = x0 + math.cos(rad) * length * t
        fy = y0 + math.sin(rad) * length * t + droop * (t * t)
        ix, iy = int(round(fx)), int(round(fy))
        # Drooping feathery leaflets every 2 steps
        if s % 2 == 0 and 0.15 < t < 0.96:
            llen = int(round((1.0 - abs(t - 0.52) * 1.4) * 5.0))
            for k in range(1, max(2, llen) + 1):
                col = leaf_hi if k == 1 else (leaf_mid if k < llen else leaf_shd)
                c.px(ix, iy + k, col)
                if math.cos(rad) < 0:
                    c.px(ix - 1, iy + k, leaf_mid if k == 1 else leaf_shd)
                else:
                    c.px(ix + 1, iy + k, leaf_mid if k == 1 else leaf_shd)
        c.px(ix, iy, spine_col)


def gen_flr_plm() -> Canvas:
    """si-w03-flr-plm (3x4 = 48x64): Curved slender sky-palm with arching feathery frond sprays."""
    c = Canvas(3, 4)
    draw_sky_shadow(c, 23, 57, 13, 4, seed=51)

    # Back darker palm fronds
    draw_palm_frond(c, 26, 19, -145, 16, 4.5, bright=False)
    draw_palm_frond(c, 26, 19, -35, 16, 4.5, bright=False)
    draw_palm_frond(c, 26, 19, -90, 12, 2.0, bright=False)

    # Curved ringed slender sky-palm trunk sweeping right-upward
    draw_sculpted_trunk(
        c,
        [(26, 20, 1.8), (21, 38, 2.4), (23, 57, 5.2)],
        PALE_BARK,
        style="ringed",
        seed=52,
    )
    draw_root_turf(c, 23, 57, 10, seed=53)

    # Golden sky-coconuts clustered at crown heart
    for cx_n, cy_n in [(24, 21), (27, 21), (26, 23)]:
        c.ellipse(cx_n, cy_n, 1.8, 1.8, R["orange"][2])
        c.px(cx_n, cy_n, R["orange"][4])
        c.px(cx_n - 1, cy_n - 1, R["yellow"][5])

    # Front sunlit arching feathery palm frond sprays
    draw_palm_frond(c, 26, 19, 172, 18, 6.5, bright=True)
    draw_palm_frond(c, 26, 19, -162, 17, 5.0, bright=True)
    draw_palm_frond(c, 26, 19, -118, 14, 3.0, bright=True)
    draw_palm_frond(c, 26, 19, -62, 14, 3.0, bright=True)
    draw_palm_frond(c, 26, 19, -15, 17, 5.5, bright=True)
    draw_palm_frond(c, 26, 19, 12, 17, 7.0, bright=False)
    return c


def draw_tiny_bloom(c: Canvas, x: int, y: int, petal_hi: RGBA, petal_shd: RGBA, center: RGBA) -> None:
    """Crisp 3x3 / 4x4 celestial flower bloom."""
    c.px(x - 1, y, petal_hi)
    c.px(x, y - 1, petal_hi)
    c.px(x + 1, y, petal_shd)
    c.px(x, y + 1, petal_shd)
    c.px(x, y, center)


def gen_flr_hed() -> Canvas:
    """si-w03-flr-hed (4x2 = 64x32): Lush irregular flowering emerald garden hedge."""
    c = Canvas(4, 2)
    draw_sky_shadow(c, 32, 26, 27, 4.5, seed=61)

    # Woody hedge stems peeking underneath along bottom edge
    for sx in [14, 26, 38, 50]:
        c.vline(sx, 22, 26, R["cedar"][2])
        c.vline(sx - 1, 22, 26, R["cedar"][4])

    # Back/lower shaded front wall puffs of hedge (3/4 front elevation)
    for lx, ly, rx, ry, sd in [
        (11, 19, 8.0, 6.5, 62),
        (22, 20, 8.5, 6.5, 63),
        (33, 19, 8.5, 6.5, 64),
        (44, 20, 8.5, 6.5, 65),
        (53, 19, 8.0, 6.5, 66),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, EMERALD_DEEP, seed=sd, scallop=0.25, flat_bottom=0.22, sprigs=8)

    # Upper sunlit top-plane irregular multi-lobed hedge puffs
    for lx, ly, rx, ry, cols, sd in [
        (10, 13, 7.5, 5.5, EMERALD_SUN, 67),
        (20, 12, 8.0, 6.0, MEADOW_SUN, 68),
        (31, 13, 8.5, 6.0, EMERALD_SUN, 69),
        (42, 11, 8.0, 6.0, MEADOW_SUN, 70),
        (53, 13, 7.5, 5.5, AETHER_TEAL, 71),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.27, sprigs=9)

    # Tiny sky-blue & sakura-pink blooms studded across the hedge (drawn AFTER foliage!)
    blooms = [
        (9, 12, True),
        (15, 17, False),
        (21, 10, True),
        (27, 16, False),
        (33, 12, True),
        (39, 18, True),
        (44, 10, False),
        (50, 15, True),
        (55, 12, False),
    ]
    for bx, by, is_blue in blooms:
        if is_blue:
            draw_tiny_bloom(c, bx, by, R["glass"][6], R["blue"][4], R["white"][6])
        else:
            draw_tiny_bloom(c, bx, by, R["pink"][5], R["pink"][3], R["yellow"][5])
    return c


def gen_flr_bsh() -> Canvas:
    """si-w03-flr-bsh (2x2 = 32x32): Clustered sky-meadow shrub dotted with golden sun-berries."""
    c = Canvas(2, 2)
    draw_sky_shadow(c, 16, 26, 12, 3.8, seed=71)

    # Multi-lobed 5-puff emerald shrub
    draw_foliage_lobe(c, 10, 19, 6.8, 5.5, EMERALD_DEEP, seed=72, scallop=0.27, sprigs=8)
    draw_foliage_lobe(c, 22, 19, 6.8, 5.5, EMERALD_DEEP, seed=73, scallop=0.27, sprigs=8)
    draw_foliage_lobe(c, 16, 20, 7.2, 5.5, EMERALD_SUN, seed=74, scallop=0.26, sprigs=8)
    draw_foliage_lobe(c, 12, 13, 6.8, 5.2, MEADOW_SUN, seed=75, scallop=0.27, sprigs=8)
    draw_foliage_lobe(c, 20, 13, 6.5, 5.2, EMERALD_SUN, seed=76, scallop=0.27, sprigs=8)
    draw_foliage_lobe(c, 16, 10, 6.0, 4.8, MEADOW_SUN, seed=77, scallop=0.26, sprigs=7)

    draw_root_turf(c, 16, 26, 10, seed=78)

    # Plump glowing golden sun-berries (3x3 clustered berries with highlight glint)
    for bx, by in [(9, 16), (14, 12), (21, 14), (17, 19), (11, 21), (23, 20), (16, 8)]:
        c.rect(bx, by, bx + 1, by + 1, R["orange"][4])
        c.px(bx + 1, by + 1, R["orange"][2])
        c.px(bx, by, R["yellow"][5])
        c.px(bx + 2, by + 1, R["orange"][0])
    return c


def draw_celestial_rose(c: Canvas, rx_c: int, ry_c: int) -> None:
    """Radiant 5x5 spiral-petaled cyan-blue celestial rose."""
    blu = R["blue"]
    gls = R["glass"]
    wht = R["white"]
    c.ellipse(rx_c, ry_c, 2.3, 2.1, blu[1])
    c.px(rx_c - 1, ry_c - 1, gls[5])
    c.px(rx_c, ry_c - 2, gls[6])
    c.px(rx_c - 2, ry_c, gls[5])
    c.px(rx_c + 1, ry_c - 1, blu[4])
    c.px(rx_c - 1, ry_c + 1, blu[4])
    c.px(rx_c + 1, ry_c + 1, blu[2])
    c.px(rx_c, ry_c, wht[6])
    c.px(rx_c + 1, ry_c, gls[6])


def gen_flr_ros() -> Canvas:
    """si-w03-flr-ros (2x2 = 32x32): Leafy emerald bush blooming with cyan-blue celestial roses."""
    c = Canvas(2, 2)
    draw_sky_shadow(c, 16, 26, 12, 3.8, seed=81)

    # Multi-lobed thorny rose bush foliage
    draw_foliage_lobe(c, 9, 19, 6.5, 5.5, EMERALD_DEEP, seed=82, scallop=0.29, sprigs=9)
    draw_foliage_lobe(c, 23, 19, 6.5, 5.5, EMERALD_DEEP, seed=83, scallop=0.29, sprigs=9)
    draw_foliage_lobe(c, 16, 19, 7.5, 6.0, EMERALD_SUN, seed=84, scallop=0.28, sprigs=9)
    draw_foliage_lobe(c, 12, 12, 6.5, 5.2, EMERALD_SUN, seed=85, scallop=0.28, sprigs=8)
    draw_foliage_lobe(c, 20, 13, 6.5, 5.2, AETHER_TEAL, seed=86, scallop=0.28, sprigs=8)

    # Arching vine tendrils jutting out gracefully
    c.line(7, 14, 4, 11, R["foliage"][3])
    c.px(4, 10, R["green"][5])
    c.line(25, 14, 28, 12, R["foliage"][2])
    c.px(28, 11, R["teal"][5])

    # Radiant cyan-blue celestial roses
    for rx_c, ry_c in [(11, 13), (20, 12), (15, 18), (9, 20), (22, 19), (16, 9)]:
        draw_celestial_rose(c, rx_c, ry_c)
    return c


def gen_flr_top() -> Canvas:
    """si-w03-flr-top (2x3 = 32x48): Wing-sculpted emerald garden topiary in a white marble pot."""
    c = Canvas(2, 3)
    draw_sky_shadow(c, 16, 43, 9, 3.0, seed=91)

    # Ornate white marble pot at bottom (y=32..43) in 3/4 view
    wht = R["white"]
    crm = R["cream"]
    stn = R["stone"]
    org = R["orange"]
    # Pot body trapezoid
    c.polygon([(9, 33), (23, 33), (21, 43), (11, 43)], crm[3])
    # Left sunlit marble flutes & right shadow
    for y in range(34, 43):
        c.px(11, y, wht[6])
        c.px(12, y, wht[5])
        c.px(14, y, wht[5])
        c.px(16, y, crm[4])
        c.px(19, y, crm[1])
        c.px(20, y, stn[2])
    # Pot outline & golden brass band
    c.line(9, 33, 11, 43, stn[1])
    c.line(23, 33, 21, 43, stn[0])
    c.hline(11, 21, 43, stn[0])
    c.hline(10, 22, 36, org[3])
    c.hline(11, 16, 36, org[5])
    # Top 3/4 marble rim + dark soil ellipse
    c.ellipse(16, 32.5, 7.5, 2.5, stn[1])
    c.ellipse(16, 32.5, 6.6, 1.9, wht[5])
    c.ellipse(16, 32.5, 5.2, 1.3, R["soil"][1])

    # Short manicured cedar stem rising from pot
    draw_sculpted_trunk(c, [(16, 25, 1.3), (16, 32, 1.8)], PALE_BARK, style="fluted", seed=92)

    # Twin rising celestial wings sculpted from layered emerald feather-leaf tufts!
    # Left wing (curving out & up to x=3, y=7) + Right wing (curving out & up to x=28, y=7)
    wing_tufts = [
        # Center heart base
        (16, 23, 5.2, 4.5, EMERALD_DEEP, 93),
        # Left wing tiered feather-leaf puffs ascending
        (10, 21, 5.0, 3.8, EMERALD_SUN, 94),
        (7, 16, 5.2, 3.6, MEADOW_SUN, 95),
        (6, 11, 4.8, 3.2, MEADOW_SUN, 96),
        (8, 7, 3.8, 2.6, AETHER_TEAL, 97),
        # Right wing tiered feather-leaf puffs ascending
        (22, 21, 5.0, 3.8, EMERALD_DEEP, 98),
        (25, 16, 5.2, 3.6, EMERALD_SUN, 99),
        (26, 11, 4.8, 3.2, EMERALD_SUN, 100),
        (24, 7, 3.8, 2.6, MEADOW_SUN, 101),
        # Central crown crest
        (16, 21, 4.5, 3.8, MEADOW_SUN, 102),
    ]
    for lx, ly, rx, ry, cols, sd in wing_tufts:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.25, sprigs=6)

    # Crisp feather-tip accents on outer wingtips
    c.px(3, 6, R["green"][5])
    c.px(4, 6, R["teal"][5])
    c.px(28, 6, R["foliage"][5])
    c.px(27, 6, R["green"][4])
    return c


def draw_bamboo_spray(c: Canvas, cx: int, cy: int, bright: bool = True) -> None:
    """Airy feathery lance-shaped bamboo leaf spray radiating from a culm node."""
    hi = R["teal"][5] if bright else R["foliage"][5]
    mid = R["green"][4] if bright else R["foliage"][4]
    shd = R["foliage"][2] if bright else R["foliage"][1]
    out = R["foliage"][0]
    # 5 radiating pointed bamboo blades
    blades = [(-5, -2), (-4, 2), (5, -2), (4, 2), (0, -4)]
    for dx, dy in blades:
        c.line(cx, cy, cx + dx, cy + dy, mid)
        c.px(cx + dx // 2, cy + dy // 2 - 1, hi if dx <= 0 else mid)
        c.px(cx + dx, cy + dy + 1, shd if dx <= 0 else out)
        c.px(cx + dx, cy + dy, hi if dy < 0 else shd)


def gen_flr_bmb() -> Canvas:
    """si-w03-flr-bmb (2x4 = 32x64): Slender clustered pale-teal sky-bamboo stalks & feathery sprays."""
    c = Canvas(2, 4)
    draw_sky_shadow(c, 16, 58, 10, 3.2, seed=111)

    # Back bamboo leaf sprays
    for bx, by in [(9, 24), (23, 22), (15, 14), (22, 35)]:
        draw_bamboo_spray(c, bx, by, bright=False)

    # Mossy pale stone clump at base
    c.ellipse(13, 57, 4.5, 2.2, R["stone"][3])
    c.ellipse(12, 56.5, 3.5, 1.5, R["cream"][5])
    draw_root_turf(c, 16, 58, 9, seed=112)

    # 5 slender segmented pale-teal sky-bamboo stalks (culms with crisp horizontal joint rings)
    stalks = [
        # (x_base, x_top, y_top, y_bot, bright)
        (10, 8, 16, 57, True),
        (13, 12, 9, 58, True),
        (16, 16, 12, 58, True),
        (19, 20, 10, 58, False),
        (22, 24, 18, 57, False),
    ]
    for xb, xt, yt, yb, is_lit in stalks:
        steps = max(1, yb - yt)
        for y in range(yt, yb + 1):
            t = (y - yt) / steps
            sx = int(round(xt + (xb - xt) * t))
            is_node = (y - yt) % 7 == 0 and y > yt + 2
            if is_node:
                c.px(sx - 1, y, R["teal"][5] if is_lit else R["teal"][3])
                c.px(sx, y, R["white"][6] if is_lit else R["teal"][4])
                c.px(sx + 1, y, R["teal"][1])
            else:
                c.px(sx, y, R["teal"][5] if is_lit else R["teal"][3])
                c.px(sx + 1, y, R["teal"][2] if is_lit else R["teal"][0])

    # Front airy feathery bamboo leaf sprays at upper & mid nodes
    for bx, by, lit in [
        (8, 16, True),
        (12, 9, True),
        (16, 12, True),
        (20, 10, False),
        (24, 18, False),
        (9, 31, True),
        (16, 26, True),
        (23, 29, False),
        (11, 42, True),
    ]:
        draw_bamboo_spray(c, bx, by, bright=lit)

    # Tiny glowing dewdrop motes around bamboo
    c.px(5, 22, R["white"][6])
    c.px(27, 15, R["teal"][5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-flr-wil", 4, 5, "A", gen_flr_wil),
    ("si-w03-flr-pin", 4, 5, "A", gen_flr_pin),
    ("si-w03-flr-cld", 3, 4, "A", gen_flr_cld),
    ("si-w03-flr-cyp", 2, 5, "A", gen_flr_cyp),
    ("si-w03-flr-plm", 3, 4, "A", gen_flr_plm),
    ("si-w03-flr-hed", 4, 2, "B", gen_flr_hed),
    ("si-w03-flr-bsh", 2, 2, "B", gen_flr_bsh),
    ("si-w03-flr-ros", 2, 2, "B", gen_flr_ros),
    ("si-w03-flr-top", 2, 3, "A", gen_flr_top),
    ("si-w03-flr-bmb", 2, 4, "A", gen_flr_bmb),
]


# ---------------------------------------------------------------------------
# Strict 1-Pass Validation & 4x QA Sheet Renderer
# ---------------------------------------------------------------------------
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
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(64, max_sp_h + 20)
    cell_w = max(320, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Aether Flora & Cloud Wild - Batch si03_b02 Sky Willow, Cloud Pine, Cotton Tree & Shrubs (4x QA)",
        fill=(235, 242, 252, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 35, 46, 255),
            outline=(62, 72, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (44, 50, 64, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(53, 60, 76, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(68, 78, 96, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(68, 78, 96, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(92, 104, 128, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2
        if iy <= stage_y + sp4.height + 3:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(42, 48, 60, 255),
            outline=(92, 104, 128, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("si-w03-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(238, 244, 252, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(160, 174, 196, 255))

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
