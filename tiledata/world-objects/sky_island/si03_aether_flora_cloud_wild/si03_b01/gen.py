#!/usr/bin/env python3
"""1-Pass pixel-art generator for SI03 batch si03_b01.

Slug: si03_aether_flora_cloud_wild / Batch: si03_b01
Title: 황금잎·은빛잎·창공 벚꽃 천공 거목군 (10)
Palette: harness/object-gen-v2/palettes/sky-island.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with clustered multi-lobed organic foliage
(overlapping layered leaf puffs, deep shaded bough crevices, sculptural pale/birch/cedar trunks).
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
BATCH_KEY = "si03_b01"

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
# Sky-Island Botanical Primitives: Scalloped Ground Shadow, Sculptural Trunks,
# Visible Boughs, and Multi-Lobed Clustered Leaf Puffs (NEVER lollipop ovals)
# ---------------------------------------------------------------------------
def draw_sky_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """Scalloped two-tone ground shadow under trees."""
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


def draw_root_turf(c: Canvas, cx: int, cy: int, rx: int, petals: list[RGBA] | None = None, seed: int = 1) -> None:
    """Small grass blades, moss tufts, and optional fallen petals/leaves around trunk roots."""
    fol = R["foliage"]
    grn = R["green"]
    for i in range(-rx, rx + 1, 2):
        h_off = ((i * 17 + seed * 11) % 5) - 2
        bx = cx + i
        by = cy + h_off
        if abs(i) > rx - 3:
            c.px(bx, by, fol[2])
            c.px(bx, by - 1, grn[4])
        elif (i + seed) % 3 == 0:
            c.px(bx, by + 1, fol[1])
            c.px(bx, by, fol[4])
            if (i + seed) % 2 == 0:
                c.px(bx - 1, by - 1, grn[5])
    if petals:
        for k in range(7):
            ang = (k * 0.93 + seed * 0.4) % 6.28
            rad = 0.55 + ((k * 7 + seed) % 5) * 0.11
            px_x = int(round(cx + math.cos(ang) * rx * rad))
            px_y = int(round(cy + math.sin(ang) * 4.5 * rad))
            col = petals[k % len(petals)]
            c.px(px_x, px_y, col)
            if k % 2 == 0:
                c.px(px_x + 1, px_y, col)


def draw_sculpted_trunk(
    c: Canvas,
    pts_center: list[tuple[float, float, float]],
    bark_cols: list[RGBA],
    style: str = "celestial",
    seed: int = 1,
) -> None:
    """Draw a smooth piecewise-curved tree trunk with flared roots and bark texture.

    pts_center: list of (cx, y, half_width) sorted from top to bottom.
    bark_cols: [outline, deep_shd, mid_shd, mid_lit, bright_hi]
    """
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
            # Smooth cubic ease
            st = t * t * (3.0 - 2.0 * t)
            cx = x_a + (x_b - x_a) * st
            hw = w_a + (w_b - w_a) * (t * t if is_last else st)
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            span = max(1, x1 - x0)
            for x in range(x0, x1 + 1):
                # Root claw notches at very bottom
                if is_last and t > 0.72 and span >= 7:
                    rel = (x - cx) / max(1.0, hw)
                    if (0.20 < abs(rel) < 0.44 and t > 0.82) or (abs(rel) < 0.12 and t > 0.90):
                        continue
                if x == x0 or x == x1:
                    c.px(x, y, c_out if x == x1 else c_shd)
                    continue
                u = (x - x0) / span
                if style == "birch":
                    lenticel = ((y + seed) % 5 == 0) and (0.22 < u < 0.72) and ((x + y) % 2 == 0)
                    if lenticel:
                        col = c_shd
                    elif u < 0.36:
                        col = c_hi
                    elif u < 0.70:
                        col = c_lit
                    elif u < 0.86:
                        col = c_mid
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
    """Draw a structural wooden bough visible between foliage clusters."""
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
    sprigs: int = 12,
) -> None:
    """Draw ONE scalloped, leaf-clustered pixel-art lobe (NEVER a smooth oval!).

    cols = [c0_outline, c1_deep_crevice, c2_shade, c3_mid, c4_sunlit, c5_highlight]
    Combines multi-harmonic boundary scalloping, internal crescent leaf clumps, deep
    under-crevice pockets, and 1-2px protruding leaf sprigs around the perimeter.
    """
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
            # Scalloped multi-bumped leaf-puff silhouette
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
            # Soft sunlit top-left edge, crisp dark crevice bottom-right edge
            if dx + dy < -0.50:
                c.px(x, y, c2 if (x + y + seed) % 2 == 0 else c3)
            elif dx + dy < 0.20:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue

        # 3x2 miniature leaf-cluster platelet shading inside each lobe
        cell_x = (x + seed * 3) // 3
        cell_y = (y + (cell_x % 2) + seed) // 2
        clump_h = ((cell_x * 29 + cell_y * 19 + seed * 11) % 17) / 17.0 - 0.5
        local_top = ((y + (cell_x % 2) + seed) % 2) == 0

        # Crevice dimples dividing internal sub-puffs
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

    # Individual protruding leaf sprigs around the lobe perimeter so outline is broken organically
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


def draw_sparkle_mote(c: Canvas, x: int, y: int, core: RGBA, halo: RGBA | None = None) -> None:
    """Crisp sky-aether mote / glint drawn AFTER outlines."""
    if halo is not None:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c.px(x + ox, y + oy, halo)
    c.px(x, y, core)


# ---------------------------------------------------------------------------
# Color Palettes for Trunks & Foliage Ramps
# ---------------------------------------------------------------------------
PALE_BARK = [R["cedar"][0], R["cedar"][1], R["cedar"][3], R["cedar"][5], R["cedar"][6]]
WARM_OAK_BARK = [R["wood"][0], R["wood"][2], R["wood"][4], R["cedar"][4], R["cedar"][6]]
BIRCH_BARK = [R["stone"][1], R["coolwhite"][1], R["coolwhite"][3], R["white"][5], R["white"][6]]
MARBLE_BARK = [R["stone"][1], R["cream"][1], R["cream"][3], R["white"][5], R["white"][6]]

GOLD_LEAF = [R["orange"][0], R["orange"][1], R["orange"][2], R["orange"][3], R["orange"][4], R["orange"][5]]
GOLD_CROWN = [R["orange"][1], R["orange"][2], R["orange"][3], R["orange"][4], R["orange"][5], R["yellow"][5]]

SAKURA_LEAF = [R["pink"][0], R["pink"][1], R["pink"][2], R["pink"][3], R["pink"][4], R["pink"][5]]
SAKURA_CROWN = [R["pink"][1], R["pink"][2], R["pink"][3], R["pink"][4], R["pink"][5], R["white"][6]]

SILVER_CYAN = [R["glass"][1], R["glass"][2], R["tile"][4], R["glass"][5], R["coolwhite"][4], R["white"][6]]
AETHER_TEAL = [R["teal"][0], R["teal"][1], R["teal"][2], R["teal"][3], R["teal"][4], R["teal"][5]]

EMERALD_DEEP = [R["foliage"][0], R["foliage"][1], R["foliage"][2], R["foliage"][3], R["foliage"][4], R["foliage"][5]]
EMERALD_SUN = [R["foliage"][0], R["foliage"][2], R["foliage"][3], R["foliage"][4], R["foliage"][5], R["foliage"][6]]
MEADOW_SUN = [R["green"][0], R["green"][1], R["green"][2], R["green"][3], R["green"][4], R["green"][5]]

MAPLE_CRIMSON = [R["maple"][0], R["maple"][1], R["maple"][2], R["maple"][3], R["maple"][4], R["maple"][5]]
MAPLE_CORAL = [R["red"][0], R["red"][1], R["red"][2], R["red"][3], R["red"][4], R["red"][5]]


# ---------------------------------------------------------------------------
# 10 Celestial Tree Generators (si03_b01)
# ---------------------------------------------------------------------------
def gen_tre_gld() -> Canvas:
    """si-w03-tre-gld (4x6 = 64x96): Towering pale-barked golden-amber celestial tree."""
    c = Canvas(4, 6)
    draw_sky_shadow(c, 32, 87, 23, 6, seed=11)

    # Back deep-shadow golden foliage tier
    back_lobes = [
        (17, 46, 11, 8, 1),
        (47, 47, 11, 8, 2),
        (22, 30, 12, 9, 3),
        (43, 31, 12, 9, 4),
        (32, 22, 13, 9, 5),
    ]
    for lx, ly, rx, ry, sd in back_lobes:
        draw_foliage_lobe(c, lx, ly, rx, ry, GOLD_LEAF, seed=sd, scallop=0.28)

    # Towering sculptural pale celestial trunk + exposed boughs
    draw_sculpted_trunk(
        c,
        [(31, 36, 2.5), (32, 56, 4.0), (31, 74, 5.2), (32, 87, 11.5)],
        PALE_BARK,
        style="celestial",
        seed=3,
    )
    # Root flares left & right
    draw_bough(c, 25, 84, 18, 88, PALE_BARK, thick=2)
    draw_bough(c, 38, 84, 45, 88, PALE_BARK, thick=2)
    # Structural upper boughs peeking between canopy clouds
    draw_bough(c, 31, 53, 16, 45, PALE_BARK, thick=3)
    draw_bough(c, 33, 51, 48, 44, PALE_BARK, thick=3)
    draw_bough(c, 31, 41, 22, 31, PALE_BARK, thick=2)
    draw_bough(c, 32, 40, 42, 30, PALE_BARK, thick=2)

    draw_root_turf(c, 32, 87, 18, petals=[R["orange"][4], R["orange"][5], R["yellow"][5]], seed=9)

    # Mid-tier multi-lobed golden foliage clouds (left, right, center-low, mid-left, mid-right)
    mid_lobes = [
        (14, 42, 10, 7.5, 11),
        (50, 43, 10, 7.5, 12),
        (26, 48, 9.5, 7, 13),
        (39, 47, 9.5, 7, 14),
        (16, 29, 10.5, 8, 15),
        (48, 30, 10.5, 8, 16),
        (32, 36, 11, 8, 17),
    ]
    for lx, ly, rx, ry, sd in mid_lobes:
        draw_foliage_lobe(c, lx, ly, rx, ry, GOLD_LEAF, seed=sd, scallop=0.27)

    # Upper sunlit crown clouds with cream-gold highlights
    top_lobes = [
        (23, 21, 10.5, 8, 21),
        (41, 22, 10, 7.5, 22),
        (31, 13, 11, 7.5, 23),
        (21, 35, 8.5, 6.5, 24),
        (42, 36, 8.5, 6.5, 25),
        (31, 26, 9.5, 7, 26),
    ]
    for lx, ly, rx, ry, sd in top_lobes:
        draw_foliage_lobe(c, lx, ly, rx, ry, GOLD_CROWN, seed=sd, scallop=0.26)

    # Floating golden leaves & luminous sky motes (drawn AFTER all outlines)
    for mx, my in [(8, 52), (55, 54), (11, 18), (52, 17), (27, 6)]:
        draw_sparkle_mote(c, mx, my, R["white"][6], R["orange"][5])
    for lx, ly in [(10, 61), (53, 64), (18, 69), (46, 62)]:
        c.px(lx, ly, R["orange"][4])
        c.px(lx + 1, ly, R["yellow"][5])
    return c


def gen_tre_blm() -> Canvas:
    """si-w03-tre-blm (4x5 = 64x80): Graceful twisted pale-wood sky-blossom tree."""
    c = Canvas(4, 5)
    draw_sky_shadow(c, 32, 72, 22, 5.5, seed=21)

    # Back deep pink blossom clouds
    for lx, ly, rx, ry, sd in [
        (16, 38, 10.5, 7.5, 31),
        (48, 36, 10.5, 7.5, 32),
        (25, 22, 11, 8, 33),
        (41, 23, 11, 8, 34),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, SAKURA_LEAF, seed=sd, scallop=0.28)

    # Graceful S-curved pale trunk
    draw_sculpted_trunk(
        c,
        [(34, 32, 2.2), (28, 48, 3.4), (33, 61, 4.4), (31, 72, 9.5)],
        PALE_BARK,
        style="celestial",
        seed=22,
    )
    draw_bough(c, 29, 46, 15, 38, PALE_BARK, thick=3)
    draw_bough(c, 31, 43, 48, 35, PALE_BARK, thick=3)
    draw_bough(c, 33, 34, 22, 24, PALE_BARK, thick=2)
    draw_bough(c, 34, 33, 43, 24, PALE_BARK, thick=2)

    draw_root_turf(c, 31, 72, 17, petals=[R["pink"][4], R["pink"][5], R["white"][6]], seed=25)

    # Mid blossom puffs
    for lx, ly, rx, ry, sd in [
        (13, 34, 9.5, 7, 41),
        (50, 32, 9.5, 7, 42),
        (24, 39, 9, 6.5, 43),
        (41, 38, 9, 6.5, 44),
        (18, 22, 9.5, 7.5, 45),
        (45, 21, 9.5, 7.5, 46),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, SAKURA_LEAF, seed=sd, scallop=0.27)

    # Front & crown cream-tipped blossom puffs
    for lx, ly, rx, ry, sd in [
        (31, 28, 10, 7.5, 51),
        (26, 14, 10, 7, 52),
        (39, 15, 9.5, 7, 53),
        (19, 29, 8, 6, 54),
        (43, 28, 8, 6, 55),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, SAKURA_CROWN, seed=sd, scallop=0.26)

    # Drifting blossom petals in the wind (drawn AFTER outlines)
    for px_x, px_y, col in [
        (8, 45, R["pink"][5]),
        (55, 44, R["white"][6]),
        (52, 53, R["pink"][4]),
        (13, 55, R["pink"][5]),
        (45, 60, R["pink"][5]),
        (20, 63, R["white"][6]),
        (9, 19, R["pink"][5]),
        (54, 16, R["white"][6]),
    ]:
        c.px(px_x, px_y, col)
        c.px(px_x + 1, px_y, R["pink"][3] if col == R["pink"][5] else R["pink"][5])
    return c


def gen_tre_slv() -> Canvas:
    """si-w03-tre-slv (3x5 = 48x80): Slender white-bark aether birch with cyan-silver leaf crowns."""
    c = Canvas(3, 5)
    draw_sky_shadow(c, 24, 72, 15, 4.5, seed=31)

    # Back teal-silver under-foliage pads
    for lx, ly, rx, ry, sd in [
        (14, 38, 8.5, 6, 61),
        (34, 35, 8.5, 6, 62),
        (23, 21, 10, 7, 63),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, AETHER_TEAL, seed=sd, scallop=0.28)

    # Slender white birch trunk splitting gracefully upward
    draw_sculpted_trunk(
        c,
        [(23, 28, 1.6), (25, 46, 2.3), (23, 61, 3.0), (24, 72, 6.2)],
        BIRCH_BARK,
        style="birch",
        seed=33,
    )
    draw_bough(c, 24, 45, 13, 37, BIRCH_BARK, thick=2)
    draw_bough(c, 25, 42, 35, 33, BIRCH_BARK, thick=2)
    draw_bough(c, 23, 31, 16, 22, BIRCH_BARK, thick=2)
    draw_bough(c, 24, 30, 32, 20, BIRCH_BARK, thick=2)

    draw_root_turf(c, 24, 72, 12, petals=[R["glass"][6], R["white"][6]], seed=35)

    # Shimmering cyan-and-silver multi-lobed birch leaf clouds (airy separated tiers)
    for lx, ly, rx, ry, sd in [
        (12, 35, 8, 6, 71),
        (36, 32, 8, 6, 72),
        (16, 22, 8.5, 6.5, 73),
        (32, 21, 8.5, 6.5, 74),
        (24, 28, 8.5, 6, 75),
        (24, 13, 9.5, 6.5, 76),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, SILVER_CYAN, seed=sd, scallop=0.27)

    # Luminous aether motes floating around silver birch
    for mx, my in [(6, 44), (41, 41), (8, 16), (39, 13), (17, 53), (33, 57)]:
        draw_sparkle_mote(c, mx, my, R["white"][6], R["glass"][5])
    return c


def gen_tre_emr() -> Canvas:
    """si-w03-tre-emr (4x5 = 64x80): Lush sunlit sky-island oak with gnarled roots & emerald canopy."""
    c = Canvas(4, 5)
    draw_sky_shadow(c, 32, 72, 23, 6, seed=41)

    # Deep emerald back boughs
    for lx, ly, rx, ry, sd in [
        (15, 39, 11, 8, 81),
        (49, 39, 11, 8, 82),
        (23, 24, 12, 8.5, 83),
        (41, 24, 12, 8.5, 84),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, EMERALD_DEEP, seed=sd, scallop=0.28)

    # Stout gnarled oak trunk with wide buttress roots
    draw_sculpted_trunk(
        c,
        [(32, 33, 3.2), (31, 49, 4.6), (32, 62, 5.8), (32, 72, 12.5)],
        WARM_OAK_BARK,
        style="celestial",
        seed=44,
    )
    draw_bough(c, 29, 46, 15, 38, WARM_OAK_BARK, thick=3)
    draw_bough(c, 34, 46, 49, 38, WARM_OAK_BARK, thick=3)
    draw_bough(c, 24, 70, 16, 73, WARM_OAK_BARK, thick=2)
    draw_bough(c, 40, 70, 48, 73, WARM_OAK_BARK, thick=2)

    draw_root_turf(c, 32, 73, 19, petals=[R["glass"][6], R["yellow"][5]], seed=46)

    # Mid-tier emerald oak puffs
    for lx, ly, rx, ry, sd in [
        (13, 34, 10, 7.5, 91),
        (51, 35, 10, 7.5, 92),
        (25, 40, 9.5, 7, 93),
        (40, 40, 9.5, 7, 94),
        (18, 22, 10.5, 7.5, 95),
        (46, 23, 10.5, 7.5, 96),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, EMERALD_SUN, seed=sd, scallop=0.26)

    # Sunlit meadow-emerald top crown lobes
    for lx, ly, rx, ry, sd in [
        (32, 29, 10.5, 7.5, 101),
        (25, 14, 10.5, 7.5, 102),
        (39, 15, 10, 7, 103),
        (32, 11, 9, 6.5, 104),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, MEADOW_SUN, seed=sd, scallop=0.25)

    for mx, my in [(9, 23), (55, 22), (20, 6)]:
        draw_sparkle_mote(c, mx, my, R["white"][6], R["foliage"][6])
    return c


def gen_tre_tws() -> Canvas:
    """si-w03-tre-tws (5x5 = 80x80): Twin intertwined sakura & emerald sky-trees."""
    c = Canvas(5, 5)
    draw_sky_shadow(c, 40, 72, 28, 6, seed=51)

    # Back lobes: emerald left-back, sakura right-back
    draw_foliage_lobe(c, 20, 37, 11, 8, EMERALD_DEEP, seed=111, scallop=0.28)
    draw_foliage_lobe(c, 33, 24, 11, 8, EMERALD_DEEP, seed=112, scallop=0.28)
    draw_foliage_lobe(c, 60, 37, 11, 8, SAKURA_LEAF, seed=113, scallop=0.28)
    draw_foliage_lobe(c, 48, 23, 11, 8, SAKURA_LEAF, seed=114, scallop=0.28)

    # Twin helical intertwined trunks!
    # Trunk A (warm oak-cedar, roots right -> twists left -> branches left emerald crown)
    draw_sculpted_trunk(
        c,
        [(28, 33, 2.2), (43, 47, 3.0), (35, 59, 3.8), (44, 72, 7.5)],
        WARM_OAK_BARK,
        style="celestial",
        seed=52,
    )
    # Trunk B (luminous white-marble bark, roots left -> twists right over A -> branches right sakura crown)
    draw_sculpted_trunk(
        c,
        [(52, 33, 2.2), (37, 46, 3.0), (44, 58, 3.7), (35, 72, 7.5)],
        MARBLE_BARK,
        style="celestial",
        seed=53,
    )
    # Re-overlap upper segment of Trunk A so they genuinely braid
    draw_sculpted_trunk(
        c,
        [(28, 33, 2.2), (38, 43, 2.7)],
        WARM_OAK_BARK,
        style="celestial",
        seed=54,
    )

    draw_bough(c, 29, 36, 16, 32, WARM_OAK_BARK, thick=2)
    draw_bough(c, 51, 36, 64, 32, MARBLE_BARK, thick=2)
    draw_root_turf(c, 40, 73, 22, petals=[R["pink"][5], R["foliage"][6], R["white"][6]], seed=55)

    # Interlocking left/upper emerald lobes & right/center sakura blossom lobes
    for lx, ly, rx, ry, cols, sd in [
        (14, 33, 10, 7.5, EMERALD_SUN, 121),
        (26, 38, 9.5, 7, EMERALD_SUN, 122),
        (21, 22, 10.5, 7.5, MEADOW_SUN, 123),
        (33, 15, 10.5, 7.5, MEADOW_SUN, 124),
        (66, 33, 10, 7.5, SAKURA_LEAF, 125),
        (54, 38, 9.5, 7, SAKURA_LEAF, 126),
        (59, 22, 10.5, 7.5, SAKURA_CROWN, 127),
        (47, 15, 10.5, 7.5, SAKURA_CROWN, 128),
        # Center shared harmony crown puffs (sakura kissing emerald)
        (37, 28, 9, 6.5, SAKURA_CROWN, 129),
        (43, 25, 8.5, 6.5, MEADOW_SUN, 130),
        (40, 13, 9.5, 6.5, SAKURA_CROWN, 131),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.26)

    # Drifting blossom petals & emerald sparkles
    for px_x, px_y, col in [
        (9, 46, R["foliage"][6]),
        (70, 47, R["pink"][5]),
        (63, 56, R["white"][6]),
        (18, 55, R["pink"][5]),
        (40, 5, R["white"][6]),
    ]:
        draw_sparkle_mote(c, px_x, px_y, col, None)
    return c


def gen_tre_sap() -> Canvas:
    """si-w03-tre-sap (2x3 = 32x48): Young glowing aether sapling."""
    c = Canvas(2, 3)
    draw_sky_shadow(c, 16, 42, 9, 3, seed=61)

    # Slender young curved stem
    draw_sculpted_trunk(
        c,
        [(16, 18, 1.1), (14, 29, 1.5), (16, 42, 3.6)],
        PALE_BARK,
        style="celestial",
        seed=62,
    )
    draw_bough(c, 15, 27, 9, 22, PALE_BARK, thick=1)
    draw_bough(c, 15, 25, 23, 20, PALE_BARK, thick=1)
    draw_root_turf(c, 16, 42, 8, petals=[R["teal"][5]], seed=63)

    # Irregular clustered pale-teal and emerald leaf tufts
    draw_foliage_lobe(c, 9, 21, 6.2, 4.8, EMERALD_SUN, seed=141, scallop=0.28, sprigs=8)
    draw_foliage_lobe(c, 23, 19, 6.2, 4.8, AETHER_TEAL, seed=142, scallop=0.28, sprigs=8)
    draw_foliage_lobe(c, 16, 12, 7.2, 5.5, AETHER_TEAL, seed=143, scallop=0.27, sprigs=10)
    draw_foliage_lobe(c, 15, 17, 5.5, 4.2, MEADOW_SUN, seed=144, scallop=0.25, sprigs=7)

    # Tiny glowing motes around sapling
    for mx, my in [(5, 13), (27, 12), (24, 29), (8, 31)]:
        draw_sparkle_mote(c, mx, my, R["white"][6], R["teal"][5])
    return c


def draw_aether_fruit(c: Canvas, fx: int, fy: int) -> None:
    """Glowing cyan crystal sky-fruit hanging from canopy boughs."""
    gls = R["glass"]
    wht = R["white"]
    # Stem
    c.px(fx, fy - 3, R["cedar"][4])
    # Diamond-teardrop crystal fruit body with dark rim & bright core
    for ox, oy in [(0, -2), (-1, -1), (1, -1), (-2, 0), (2, 0), (-1, 1), (1, 1), (0, 2)]:
        c.px(fx + ox, fy + oy, gls[2] if oy >= 0 else gls[3])
    c.px(fx, fy - 1, gls[6])
    c.px(fx - 1, fy, gls[5])
    c.px(fx, fy, wht[6])
    c.px(fx + 1, fy, gls[4])
    c.px(fx, fy + 1, gls[5])


def gen_tre_aet() -> Canvas:
    """si-w03-tre-aet (4x6 = 64x96): Ancient white-barked tree with glowing cyan crystal fruit."""
    c = Canvas(4, 6)
    draw_sky_shadow(c, 32, 87, 23, 6, seed=71)

    for lx, ly, rx, ry, sd in [
        (15, 46, 11, 8, 151),
        (49, 46, 11, 8, 152),
        (22, 29, 12, 8.5, 153),
        (42, 29, 12, 8.5, 154),
        (32, 20, 12.5, 8.5, 155),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, EMERALD_DEEP, seed=sd, scallop=0.28)

    # Ancient white-marble trunk with glowing cyan aether vein
    draw_sculpted_trunk(
        c,
        [(32, 36, 3.0), (31, 56, 4.5), (33, 73, 5.8), (32, 87, 12.5)],
        MARBLE_BARK,
        style="celestial",
        seed=72,
    )
    # Glowing cyan aether sap vein winding down the white bark
    vein_pts = [(31, 48), (30, 53), (31, 58), (32, 63), (33, 68), (32, 74), (30, 80)]
    for i in range(len(vein_pts) - 1):
        c.line(vein_pts[i][0], vein_pts[i][1], vein_pts[i + 1][0], vein_pts[i + 1][1], R["glass"][5])
    c.px(31, 58, R["white"][6])
    c.px(32, 68, R["white"][6])

    draw_bough(c, 30, 52, 15, 44, MARBLE_BARK, thick=3)
    draw_bough(c, 33, 51, 49, 44, MARBLE_BARK, thick=3)
    draw_root_turf(c, 32, 88, 19, petals=[R["glass"][6], R["teal"][5]], seed=73)

    # Layered emerald & aether-teal foliage clouds
    for lx, ly, rx, ry, cols, sd in [
        (13, 41, 10, 7.5, EMERALD_SUN, 161),
        (51, 41, 10, 7.5, EMERALD_SUN, 162),
        (25, 46, 9.5, 7, EMERALD_SUN, 163),
        (39, 46, 9.5, 7, EMERALD_SUN, 164),
        (17, 27, 10.5, 8, AETHER_TEAL, 165),
        (47, 27, 10.5, 8, AETHER_TEAL, 166),
        (32, 34, 11, 8, EMERALD_SUN, 167),
        (23, 18, 10.5, 7.5, MEADOW_SUN, 168),
        (41, 18, 10.5, 7.5, MEADOW_SUN, 169),
        (32, 12, 11, 7.5, AETHER_TEAL, 170),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.26)

    # Glowing cyan crystal fruits suspended beneath & inside foliage lobes (drawn AFTER foliage!)
    for fx, fy in [(13, 50), (24, 54), (41, 54), (51, 50), (19, 35), (46, 35), (32, 41), (28, 24), (38, 23)]:
        draw_aether_fruit(c, fx, fy)
    for mx, my in [(8, 32), (56, 31), (32, 4)]:
        draw_sparkle_mote(c, mx, my, R["white"][6], R["glass"][5])
    return c


def gen_tre_cli() -> Canvas:
    """si-w03-tre-cli (4x4 = 64x64): Windswept leaning cliff-edge sky-tree."""
    c = Canvas(4, 4)
    draw_sky_shadow(c, 22, 57, 16, 4.5, seed=81)

    # Pale sky-limestone cliff outcrop on bottom-left anchoring the roots
    stn = R["stone"]
    crm = R["cream"]
    c.polygon([(5, 56), (9, 46), (22, 45), (31, 51), (29, 59), (8, 59)], stn[2])
    c.polygon([(7, 48), (21, 46), (28, 51), (18, 53), (8, 52)], crm[5])
    c.polygon([(8, 52), (18, 53), (28, 51), (27, 58), (9, 58)], stn[4])
    # Outline rock base
    c.line(5, 56, 9, 46, stn[0])
    c.line(9, 46, 22, 45, stn[1])
    c.line(22, 45, 31, 51, stn[0])
    c.line(8, 59, 29, 59, stn[0])
    # Moss cap on cliff stone
    c.hline(10, 21, 46, R["foliage"][4])
    c.hline(12, 19, 45, R["green"][4])

    # Back wind-swept lobes
    draw_foliage_lobe(c, 34, 29, 11, 6.5, EMERALD_DEEP, seed=181, scallop=0.28)
    draw_foliage_lobe(c, 48, 25, 10, 6, EMERALD_DEEP, seed=182, scallop=0.28)

    # Dramatically leaning windswept trunk sweeping from left rock (x=17,y=49) -> right crown (x=42,y=25)
    draw_sculpted_trunk(
        c,
        [(43, 24, 1.8), (34, 32, 2.6), (24, 41, 3.6), (17, 50, 6.0)],
        PALE_BARK,
        style="celestial",
        seed=82,
    )
    # Gripping cliff roots
    draw_bough(c, 14, 49, 9, 54, PALE_BARK, thick=2)
    draw_bough(c, 20, 49, 26, 55, PALE_BARK, thick=2)
    # Sweeping horizontal wind boughs
    draw_bough(c, 32, 33, 49, 31, PALE_BARK, thick=2)
    draw_bough(c, 28, 37, 20, 27, PALE_BARK, thick=2)

    # Streaming multi-lobed sunlit foliage pads swept rightward by the sky breeze
    for lx, ly, rx, ry, cols, sd in [
        (21, 24, 9.5, 6, EMERALD_SUN, 183),
        (35, 31, 10, 6, EMERALD_SUN, 184),
        (50, 29, 9.5, 5.5, AETHER_TEAL, 185),
        (33, 19, 11, 6.5, MEADOW_SUN, 186),
        (47, 19, 10, 6, MEADOW_SUN, 187),
        (25, 15, 8.5, 5.5, GOLD_CROWN, 188),
        (39, 13, 9.5, 5.5, MEADOW_SUN, 189),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.27, flat_bottom=0.22)

    # Trailing windblown leaves flying right
    for lx, ly, col in [(58, 20, R["green"][5]), (60, 26, R["teal"][5]), (56, 34, R["foliage"][5]), (61, 16, R["yellow"][5])]:
        c.px(lx, ly, col)
        c.px(lx + 1, ly, R["white"][6] if lx > 59 else col)
    return c


def gen_tre_aut() -> Canvas:
    """si-w03-tre-aut (4x5 = 64x80): Radiant sunset-orange and crimson sky-maple."""
    c = Canvas(4, 5)
    draw_sky_shadow(c, 32, 72, 22, 5.5, seed=91)

    # Deep crimson back maple clusters
    for lx, ly, rx, ry, sd in [
        (15, 39, 10.5, 7.5, 191),
        (49, 38, 10.5, 7.5, 192),
        (24, 24, 11.5, 8, 193),
        (40, 24, 11.5, 8, 194),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, MAPLE_CRIMSON, seed=sd, scallop=0.30)

    # Sculpted dark-etched warm maple trunk
    draw_sculpted_trunk(
        c,
        [(31, 33, 2.4), (33, 48, 3.6), (31, 61, 4.6), (32, 72, 10.0)],
        WARM_OAK_BARK,
        style="celestial",
        seed=92,
    )
    draw_bough(c, 31, 46, 15, 37, WARM_OAK_BARK, thick=3)
    draw_bough(c, 33, 45, 48, 36, WARM_OAK_BARK, thick=3)
    draw_bough(c, 31, 35, 21, 25, WARM_OAK_BARK, thick=2)
    draw_bough(c, 32, 35, 43, 25, WARM_OAK_BARK, thick=2)

    draw_root_turf(c, 32, 72, 18, petals=[R["maple"][4], R["red"][4], R["orange"][4]], seed=93)

    # Mid-tier fiery coral-red maple clusters
    for lx, ly, rx, ry, sd in [
        (13, 34, 9.5, 7, 195),
        (51, 34, 9.5, 7, 196),
        (25, 40, 9, 6.5, 197),
        (40, 39, 9, 6.5, 198),
        (18, 22, 10, 7, 199),
        (46, 22, 10, 7, 200),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, MAPLE_CORAL, seed=sd, scallop=0.29)

    # Sunlit sunset-orange & golden upper maple clusters
    for lx, ly, rx, ry, cols, sd in [
        (32, 29, 10, 7, MAPLE_CORAL, 201),
        (24, 15, 10, 7, GOLD_LEAF, 202),
        (40, 16, 9.5, 7, GOLD_LEAF, 203),
        (32, 11, 10, 6.5, GOLD_CROWN, 204),
    ]:
        draw_foliage_lobe(c, lx, ly, rx, ry, cols, seed=sd, scallop=0.28)

    # Drifting autumn maple leaves
    for lx, ly, col in [(10, 51, R["red"][4]), (53, 49, R["orange"][4]), (17, 61, R["maple"][4]), (48, 58, R["orange"][5])]:
        c.px(lx, ly, col)
        c.px(lx + 1, ly + 1, R["orange"][5])
    return c


def gen_tre_hol() -> Canvas:
    """si-w03-tre-hol (3x4 = 48x64): Weathered hollow sky-tree trunk with moss & side boughs."""
    c = Canvas(3, 4)
    draw_sky_shadow(c, 24, 56, 17, 5, seed=101)

    # Back side bough lobes
    draw_foliage_lobe(c, 10, 28, 8, 6, EMERALD_DEEP, seed=211, scallop=0.28)
    draw_foliage_lobe(c, 38, 25, 8, 6, EMERALD_DEEP, seed=212, scallop=0.28)

    # Thick ancient weathered hollow trunk
    draw_sculpted_trunk(
        c,
        [(24, 18, 6.5), (24, 34, 7.2), (24, 47, 8.2), (24, 56, 12.5)],
        WARM_OAK_BARK,
        style="celestial",
        seed=102,
    )
    # Jagged hollow top opening (3/4 dark interior rim)
    c.ellipse(24, 18, 5.5, 2.5, R["wood"][0])
    c.ellipse(24, 18.5, 4.2, 1.6, R["darkwood"][0])
    # Broken bark spikes along top rim
    for sx, sy in [(18, 16), (20, 15), (28, 15), (30, 16)]:
        c.vline(sx, sy, 18, R["cedar"][4])

    # Arched dark hollow cavity at lower front of trunk
    c.ellipse(24, 46, 4.2, 7.5, R["wood"][1])
    c.ellipse(24, 47, 3.2, 6.2, R["darkwood"][0])
    # Tiny glowing sky-mushrooms inside the hollow!
    c.px(23, 51, R["cream"][5])
    c.px(23, 50, R["glass"][6])
    c.px(22, 50, R["glass"][5])
    c.px(25, 52, R["cream"][5])
    c.px(25, 51, R["orange"][5])

    # Lush emerald mossblanket draping over broken crown & roots
    moss_cols = [R["foliage"][0], R["foliage"][2], R["foliage"][3], R["foliage"][4], R["green"][4], R["green"][5]]
    draw_foliage_lobe(c, 22, 16, 6.5, 4.0, moss_cols, seed=213, scallop=0.26, sprigs=7)
    # Trailing moss vines hanging down bark
    for vx, vy0, vy1 in [(19, 19, 28), (21, 20, 26), (28, 19, 25)]:
        c.vline(vx, vy0, vy1, R["foliage"][4])
        c.px(vx, vy1, R["green"][5])

    # Side branches & vigorous live emerald/teal side bough clusters
    draw_bough(c, 18, 31, 9, 25, WARM_OAK_BARK, thick=2)
    draw_bough(c, 30, 29, 39, 22, WARM_OAK_BARK, thick=2)
    draw_foliage_lobe(c, 9, 23, 7.5, 5.5, EMERALD_SUN, seed=214, scallop=0.27, sprigs=9)
    draw_foliage_lobe(c, 14, 18, 6.5, 4.8, MEADOW_SUN, seed=215, scallop=0.26, sprigs=8)
    draw_foliage_lobe(c, 39, 21, 7.5, 5.5, EMERALD_SUN, seed=216, scallop=0.27, sprigs=9)
    draw_foliage_lobe(c, 34, 15, 6.8, 5.0, AETHER_TEAL, seed=217, scallop=0.26, sprigs=8)

    draw_root_turf(c, 24, 57, 15, petals=[R["glass"][6], R["orange"][5]], seed=105)
    draw_sparkle_mote(c, 24, 44, R["white"][6], R["glass"][5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("si-w03-tre-gld", 4, 6, "A", gen_tre_gld),
    ("si-w03-tre-blm", 4, 5, "A", gen_tre_blm),
    ("si-w03-tre-slv", 3, 5, "A", gen_tre_slv),
    ("si-w03-tre-emr", 4, 5, "A", gen_tre_emr),
    ("si-w03-tre-tws", 5, 5, "A", gen_tre_tws),
    ("si-w03-tre-sap", 2, 3, "A", gen_tre_sap),
    ("si-w03-tre-aet", 4, 6, "A", gen_tre_aet),
    ("si-w03-tre-cli", 4, 4, "A", gen_tre_cli),
    ("si-w03-tre-aut", 4, 5, "A", gen_tre_aut),
    ("si-w03-tre-hol", 3, 4, "A", gen_tre_hol),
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
    """Render 5x2 4x nearest-neighbor + non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    max_sp4_w = max(wt * 64 for _, wt, _, _, _ in generated)
    max_sp4_h = max(ht * 64 for _, _, ht, _, _ in generated)
    max_sp_h = max(ht * 16 for _, _, ht, _, _ in generated)

    stage_top_pad = 14
    stage_h = max(200, max_sp4_h + 16)
    footer_h = max(64, max_sp_h + 20)
    cell_w = max(340, max_sp4_w + 36)
    cell_h = stage_top_pad + stage_h + footer_h
    hdr_h = 34

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (20, 24, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "SI03 Aether Flora & Cloud Wild - Batch si03_b01 Celestial Giant Trees (4x QA)",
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
