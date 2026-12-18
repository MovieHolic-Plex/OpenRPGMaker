#!/usr/bin/env python3
"""1-Pass pixel-art generator for GM04 batch gm04_b01.

Slug: gm04_cursed_forest_carriage / Batch: gm04_b01
Title: 뒤틀린 고딕 고목·수양버들·사이프러스·붉은 단풍 (10)
Palette: harness/object-gen-v2/palettes/gothic-manor.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down with clustered multi-lobed organic foliage,
gnarled twisting trunks, weeping willow drapes, indigo moonlight crevices, and warm lantern glow.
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "gothic-manor.json"
CATALOG_PATH = BATCH_DIR.parent / "catalog.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"
BATCH_KEY = "gm04_b01"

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
    """Crisp pixel-art canvas strictly locked to gothic-manor.json RGBA tuples."""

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
# Gothic Botanical Helpers: Jagged Moonlight Shadows, Gnarled Trunks,
# Multi-Lobed Clustered Foliage, Weeping Willow Drapes (ZERO lollipop blobs!)
# ---------------------------------------------------------------------------
def draw_scalloped_shadow(c: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """Two-tone scalloped gothic moonlight ground shadow."""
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
            jag = 0.09 * math.sin(ang * 13.0 + seed) + 0.06 * math.cos(ang * 8.0 + seed * 1.7)
            dist = math.hypot((x - cx) / max(0.5, rx), (y - cy) / max(0.5, ry))
            if dist <= 0.76 + jag:
                c.px(x, y, ink[0])
            elif dist <= 1.0 + jag:
                c.px(x, y, asp[0])


def draw_gnarled_trunk(
    c: Canvas,
    spine: list[tuple[float, float, float]],
    bark_cols: list[RGBA],
    seed: int = 1,
    style: str = "gnarled",
) -> None:
    """Draw a twisting, gnarled gothic trunk along (cx, y, half_width) control points.

    bark_cols: [c_out, c_shd, c_mid, c_lit, c_hi]
    """
    c_out, c_shd, c_mid, c_lit, c_hi = bark_cols
    if len(spine) < 2:
        raise ValueError("Trunk spine requires at least 2 control points")

    for seg in range(len(spine) - 1):
        x_a, y_a, w_a = spine[seg]
        x_b, y_b, w_b = spine[seg + 1]
        ya_i = int(round(y_a))
        yb_i = int(round(y_b))
        if yb_i < ya_i:
            ya_i, yb_i = yb_i, ya_i
            x_a, x_b = x_b, x_a
            w_a, w_b = w_b, w_a
        span_y = max(1, yb_i - ya_i)
        is_bottom_seg = seg == len(spine) - 2
        for y in range(ya_i, yb_i + 1):
            t = (y - ya_i) / span_y
            st = 0.5 - 0.5 * math.cos(t * math.pi)
            wobble = 0.65 * math.sin(y * 0.28 + seed * 1.3)
            cx = x_a + (x_b - x_a) * st + wobble
            hw = w_a + (w_b - w_a) * (t * t if is_bottom_seg else t)
            x0 = int(round(cx - hw))
            x1 = int(round(cx + hw))
            w_px = max(1, x1 - x0)
            for x in range(x0, x1 + 1):
                # Clawed root gaps along the very bottom rows
                if is_bottom_seg and t > 0.80 and w_px >= 9:
                    rel = (x - cx) / max(1.0, hw)
                    if (0.20 < abs(rel) < 0.46 and t > 0.86) or (-0.12 < rel < 0.08 and t > 0.92):
                        continue
                if x == x0 or x == x1:
                    c.px(x, y, c_out)
                    continue
                u = (x - x0) / w_px
                twist = math.sin(y * 0.35 + u * 5.2 + seed)
                knot = ((x * 19 + y * 31 + seed * 7) % 23) == 0
                if style == "braided":
                    ridge = ((x + (y // 3) + seed) % 3) == 0
                    if ridge:
                        col = c_shd if u > 0.38 else c_mid
                    elif u < 0.24:
                        col = c_hi
                    elif u < 0.54:
                        col = c_lit
                    elif u < 0.78:
                        col = c_mid
                    else:
                        col = c_shd
                elif style == "bleached":
                    crack = ((x * 11 + y * 7 + seed) % 13) == 0
                    if crack:
                        col = c_shd if u > 0.35 else c_mid
                    elif u < 0.30:
                        col = c_hi
                    elif u < 0.62:
                        col = c_lit
                    elif u < 0.82:
                        col = c_mid
                    else:
                        col = c_shd
                else:
                    if knot:
                        col = c_out if u > 0.4 else c_shd
                    elif u < 0.25 + 0.08 * twist:
                        col = c_hi if twist > 0.1 else c_lit
                    elif u < 0.56 + 0.10 * twist:
                        col = c_lit if twist > 0.25 else c_mid
                    elif u < 0.80:
                        col = c_mid if twist > 0.0 else c_shd
                    else:
                        col = c_shd
                c.px(x, y, col)


def draw_claw_branch(
    c: Canvas,
    pts: list[tuple[float, float]],
    r_start: float,
    r_end: float,
    c_out: RGBA,
    c_mid: RGBA,
    c_lit: RGBA,
) -> None:
    """Draw a tapering gnarled gothic bough or skeletal claw branch."""
    n = len(pts)
    if n < 2:
        return
    for i in range(n - 1):
        x0, y0 = pts[i]
        x1, y1 = pts[i + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 1.5))
        for s in range(steps + 1):
            gt = (i + s / steps) / (n - 1)
            px_f = x0 + (x1 - x0) * (s / steps)
            py_f = y0 + (y1 - y0) * (s / steps)
            rad = r_start + (r_end - r_start) * gt
            ix = int(round(px_f))
            iy = int(round(py_f))
            if rad <= 0.65:
                c.px(ix, iy, c_lit if gt < 0.7 else c_mid)
                if rad > 0.45:
                    c.px(ix, iy + 1, c_out)
            else:
                ir = int(math.ceil(rad))
                for dy in range(-ir, ir + 1):
                    for dx in range(-ir, ir + 1):
                        d = math.hypot(dx, dy)
                        if d <= rad + 0.22:
                            if d >= rad - 0.42:
                                c.px(ix + dx, iy + dy, c_lit if (dx + dy < -0.5) else c_out)
                            elif dx + dy <= 0.1:
                                c.px(ix + dx, iy + dy, c_lit)
                            else:
                                c.px(ix + dx, iy + dy, c_mid)


def draw_clustered_lobe(
    c: Canvas,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    cols: list[RGBA],
    seed: int = 1,
    spikiness: float = 0.26,
    flat_bottom: float = 0.12,
    light_bias: tuple[float, float] = (-0.34, -0.38),
) -> None:
    """Draw ONE scalloped, multi-tufted organic gothic foliage cluster.

    cols = [c0_outline, c1_indigo_crevice, c2_dark_mid, c3_mid, c4_moon_lit, c5_moon_rim]
    Produces jagged scalloped leaf sub-clumps and deep shadow crevices — NEVER smooth ovals!
    """
    c0, c1, c2, c3, c4, c5 = cols
    pad = int(max(rx, ry) * 0.45) + 3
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
                spikiness * 0.52 * abs(math.sin(ang * 4.5 + p1))
                - spikiness * 0.25
                + spikiness * 0.36 * math.cos(ang * 11.0 + p2)
                + spikiness * 0.22 * math.sin(ang * 17.0 + p3)
            )
            if math.hypot(dx, dy) <= 1.0 + scallop:
                mask.add((x, y))

    lx_b, ly_b = light_bias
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
            if dx + dy < -0.52 and ((x + y + seed) % 3 != 0):
                c.px(x, y, c2)
            elif dx + dy < 0.12:
                c.px(x, y, c1)
            else:
                c.px(x, y, c0)
            continue

        gx = (x + seed) // 2
        gy = (y + (x // 3) + seed) // 2
        tuft = ((gx * 29 + gy * 19 + seed * 11) % 17) / 17.0 - 0.5
        crevice = ((x * 17 + y * 23 + seed * 5) % 10 == 0) and (dy > -0.18)

        illum = -(dx * 0.54 + dy * 0.66) + tuft * 0.40
        dist_light = math.hypot(dx - lx_b, dy - ly_b)
        illum += max(0.0, 0.46 - dist_light * 0.44)

        if crevice and illum < 0.28:
            col = c1
        elif illum > 0.68:
            col = c5
        elif illum > 0.36:
            col = c4
        elif illum > 0.05:
            col = c3
        elif illum > -0.25:
            col = c2
        else:
            col = c1
        c.px(x, y, col)

    # Irregular leaf tips jutting 1px around scalloped crown
    for i in range(16):
        ang = (2.0 * math.pi * i / 16.0) + p2 * 0.25
        tx = int(round(cx + (rx + 0.75) * math.cos(ang)))
        ty = int(round(cy + (ry * (0.82 if (flat_bottom > 0 and math.sin(ang) > 0) else 1.0) + 0.65) * math.sin(ang)))
        if (tx, ty) not in mask:
            if any((tx + ox, ty + oy) in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                tip_col = c4 if (math.cos(ang) + math.sin(ang) < -0.35) else (c2 if math.sin(ang) < 0.25 else c0)
                c.px(tx, ty, tip_col)


def draw_spruce_whorl(
    c: Canvas,
    cx: float,
    cy: float,
    half_w: float,
    droop: float,
    thk: float,
    cols: list[RGBA],
    seed: int = 1,
) -> None:
    """Scalloped gothic conifer bough tier with drooping jagged needle skirts."""
    c0, c1, c2, c3, c4, c5 = cols
    x_min = max(0, int(cx - half_w - 2))
    x_max = min(c.w - 1, int(cx + half_w + 2))
    for x in range(x_min, x_max + 1):
        u = (x - cx) / max(1.0, half_w)
        au = abs(u)
        if au > 1.06:
            continue
        arch_y = cy + droop * (u * u)
        jag_bot = 1.6 * abs(math.sin(x * 0.95 + seed * 1.3)) + 0.9 * math.cos(x * 1.7 + seed)
        jag_top = 0.9 * math.sin(x * 0.8 + seed * 2.1)
        taper = max(0.22, 1.0 - 0.68 * (au ** 1.35))
        y_top = int(round(arch_y - thk * 0.48 * taper + jag_top * 0.45))
        y_bot = int(round(arch_y + thk * 0.62 * taper + jag_bot * 0.70))
        if y_bot < y_top:
            continue
        for y in range(max(0, y_top), min(c.h - 1, y_bot) + 1):
            v = (y - y_top) / max(1, y_bot - y_top)
            if y == y_bot or au > 0.96:
                c.px(x, y, c0 if (u > -0.2 or y == y_bot) else c1)
            elif y == y_top:
                c.px(x, y, c4 if u < -0.15 else (c3 if u < 0.35 else c1))
            else:
                tuft = ((x * 17 + y * 13 + seed * 7) % 11) / 11.0 - 0.5
                illum = -u * 0.48 + (0.45 - v) * 0.85 + tuft * 0.35
                if illum > 0.52:
                    c.px(x, y, c5)
                elif illum > 0.24:
                    c.px(x, y, c4)
                elif illum > -0.04:
                    c.px(x, y, c3)
                elif illum > -0.28:
                    c.px(x, y, c2)
                else:
                    c.px(x, y, c1)


def draw_raven(c: Canvas, rx: int, ry: int, facing: int = -1) -> None:
    """Crisp perched gothic black raven (kuro + silver beak + moonlight wing glint)."""
    kr = R["kuro"]
    ink = R["ink"]
    # Body & folded wing (5x5 silhouette)
    c.rect(rx - 1, ry, rx + 1, ry + 2, kr[1])
    c.px(rx - facing, ry, kr[3])  # moonlight wing ridge
    c.px(rx, ry, kr[2])
    c.px(rx + facing, ry + 2, ink[0])
    # Tail feathers angled down-back
    c.px(rx - 2 * facing, ry + 2, kr[1])
    c.px(rx - 2 * facing, ry + 3, kr[0])
    c.px(rx - 3 * facing, ry + 3, ink[0])
    # Head, bright eye & sharp silver-grey beak
    hx = rx + facing
    c.rect(hx - (1 if facing < 0 else 0), ry - 2, hx + (0 if facing < 0 else 1), ry - 1, kr[1])
    c.px(hx, ry - 2, kr[4])  # crown highlight
    c.px(hx, ry - 1, R["orange"][4])  # eerie amber raven eye
    c.px(hx + facing, ry - 1, kr[5])  # beak base
    c.px(hx + 2 * facing, ry - 1, kr[6])  # beak tip


# ---------------------------------------------------------------------------
# Color Palettes for Gothic Trees
# ---------------------------------------------------------------------------
BARK_DARK = [R["darkwood"][0], R["darkwood"][1], R["darkwood"][2], R["darkwood"][4], R["wood"][5]]
BARK_YEW = [R["darkwood"][0], R["wood"][1], R["brick"][1], R["wood"][4], R["brick"][4]]
BARK_DEAD = [R["ink"][0], R["darkwood"][2], R["cedar"][2], R["cedar"][4], R["kinari"][3]]

LEAF_OLIVE_INDIGO = [
    R["ink"][0],
    R["navy"][1],
    R["midori"][1],
    R["midori"][2],
    R["midori"][4],
    R["midori"][5],
]
LEAF_OLIVE_DEEP = [
    R["ink"][0],
    R["ink"][1],
    R["midori"][0],
    R["midori"][2],
    R["midori"][3],
    R["moss"][4],
]
LEAF_WILLOW = [
    R["ink"][0],
    R["navy"][1],
    R["foliage"][1],
    R["foliage"][2],
    R["foliage"][4],
    R["teal"][4],
]
LEAF_CRIMSON = [
    R["ink"][0],
    R["maple"][0],
    R["maple"][1],
    R["maple"][2],
    R["maple"][3],
    R["red"][4],
]
LEAF_CRIMSON_BRIGHT = [
    R["maple"][0],
    R["maple"][1],
    R["red"][1],
    R["red"][2],
    R["red"][3],
    R["red"][5],
]
LEAF_EMERALD = [
    R["ink"][0],
    R["foliage"][0],
    R["green"][0],
    R["green"][1],
    R["foliage"][3],
    R["foliage"][4],
]
LEAF_SPRUCE = [
    R["ink"][0],
    R["navy"][0],
    R["tile"][1],
    R["foliage"][1],
    R["foliage"][3],
    R["moss"][4],
]


# ---------------------------------------------------------------------------
# 10 Gothic Forest Tree Generators (gm04_b01)
# ---------------------------------------------------------------------------
def make_tre_oak() -> Canvas:
    """gm-w04-tre-oak (4x6 = 64x96): Ancient gnarled cursed black oak."""
    c = Canvas(4, 6)
    draw_scalloped_shadow(c, 32.0, 88.0, 24.5, 6.2, seed=11)

    # Sprawling gnarled roots & massive twisted S-trunk
    draw_claw_branch(c, [(26, 85), (17, 89), (11, 91)], 2.8, 0.7, BARK_DARK[0], BARK_DARK[2], BARK_DARK[3])
    draw_claw_branch(c, [(38, 85), (47, 89), (53, 91)], 2.8, 0.7, BARK_DARK[0], BARK_DARK[1], BARK_DARK[2])
    draw_gnarled_trunk(
        c,
        [(31.0, 40.0, 5.5), (29.0, 56.0, 6.2), (33.0, 72.0, 7.5), (32.0, 89.0, 12.0)],
        BARK_DARK,
        seed=3,
    )
    # Dark hollow scar knot in mid-trunk
    c.ellipse(32.0, 67.0, 2.4, 3.8, R["ink"][0])
    c.ellipse(32.2, 67.2, 1.4, 2.5, R["darkwood"][0])
    c.px(30, 65, BARK_DARK[4])
    c.px(30, 66, BARK_DARK[3])

    # Sweeping lower & upper twisted boughs visible between leaf clusters
    draw_claw_branch(c, [(29, 48), (18, 41), (10, 35)], 3.2, 1.1, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])
    draw_claw_branch(c, [(33, 47), (45, 40), (54, 34)], 3.2, 1.1, BARK_DARK[0], BARK_DARK[1], BARK_DARK[3])
    draw_claw_branch(c, [(30, 41), (22, 27), (16, 18)], 2.8, 1.0, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])
    draw_claw_branch(c, [(32, 41), (41, 26), (47, 18)], 2.8, 1.0, BARK_DARK[0], BARK_DARK[1], BARK_DARK[3])
    # Dead jagged snag twig sticking out right
    draw_claw_branch(c, [(50, 36), (57, 33), (60, 29)], 1.3, 0.4, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])

    # Back-layer deep indigo-olive shadow lobes
    back_lobes = [
        (14.0, 36.0, 10.5, 8.0, 11),
        (50.0, 37.0, 10.5, 8.0, 12),
        (23.0, 22.0, 11.5, 8.5, 13),
        (42.0, 23.0, 11.5, 8.5, 14),
        (32.0, 34.0, 13.0, 9.0, 15),
    ]
    for lx, ly, rx, ry, sd in back_lobes:
        draw_clustered_lobe(c, lx, ly, rx, ry, LEAF_OLIVE_DEEP, seed=sd, spikiness=0.28)

    # Mid & foreground multi-lobed cursed oak clusters (asymmetric gothic crown)
    front_lobes = [
        (11.5, 31.0, 9.2, 7.2, 21),
        (22.5, 38.0, 10.2, 7.4, 22),
        (41.5, 39.0, 10.0, 7.4, 23),
        (51.5, 31.5, 9.0, 7.0, 24),
        (18.0, 19.5, 10.0, 7.8, 25),
        (45.0, 20.5, 9.8, 7.6, 26),
        (31.0, 26.5, 11.2, 8.2, 27),
        (26.0, 12.0, 10.2, 7.4, 28),
        (38.0, 13.0, 9.6, 7.2, 29),
        (31.5, 9.5, 8.5, 6.2, 30),
    ]
    for lx, ly, rx, ry, sd in front_lobes:
        cols = LEAF_OLIVE_INDIGO if sd % 2 == 1 else LEAF_OLIVE_DEEP
        draw_clustered_lobe(c, lx, ly, rx, ry, cols, seed=sd, spikiness=0.27)

    # Top-left moonlit crown cluster
    draw_clustered_lobe(c, 24.5, 11.0, 7.8, 5.8, LEAF_OLIVE_INDIGO, seed=41, spikiness=0.29)
    return c


def make_tre_wil() -> Canvas:
    """gm-w04-tre-wil (4x5 = 64x80): Melancholic twisted gothic weeping willow."""
    c = Canvas(4, 5)
    draw_scalloped_shadow(c, 32.0, 73.0, 23.0, 5.5, seed=21)

    # Back-side weeping curtains behind the trunk
    fol = R["foliage"]
    nav = R["navy"]
    ink = R["ink"]
    for bx in range(11, 53, 3):
        drop = 48 + int(7 * math.sin(bx * 0.42 + 1.1))
        for y in range(24, drop):
            sway = int(round(1.2 * math.sin((y - 24) * 0.18 + bx)))
            col = ink[0] if y > drop - 4 else (nav[1] if bx > 32 else fol[0])
            c.px(bx + sway, y, col)

    # Leaning twisted willow trunk
    draw_gnarled_trunk(
        c,
        [(29.0, 30.0, 4.2), (33.5, 48.0, 5.0), (30.5, 62.0, 6.0), (31.5, 74.0, 9.5)],
        BARK_DARK,
        seed=8,
    )
    draw_claw_branch(c, [(29, 32), (17, 23), (11, 25)], 2.6, 1.0, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])
    draw_claw_branch(c, [(30, 31), (44, 22), (52, 25)], 2.6, 1.0, BARK_DARK[0], BARK_DARK[1], BARK_DARK[3])

    # Multi-lobed upper crown domes
    crown_lobes = [
        (15.0, 22.0, 9.5, 6.5, 51),
        (48.0, 23.0, 9.5, 6.5, 52),
        (25.0, 14.5, 10.5, 7.0, 53),
        (39.0, 15.5, 10.2, 6.8, 54),
        (31.5, 11.5, 9.5, 6.2, 55),
        (20.5, 17.5, 8.2, 5.8, 56),
        (43.0, 18.5, 8.2, 5.8, 57),
    ]
    for lx, ly, rx, ry, sd in crown_lobes:
        draw_clustered_lobe(c, lx, ly, rx, ry, LEAF_WILLOW, seed=sd, spikiness=0.25)

    # Foreground cascading weeping leaf curtains (scalloped multi-strand drapes, leaving trunk peek window)
    strand_specs = [
        (8, 22, 58, True), (10, 21, 64, True), (13, 19, 68, True), (16, 18, 62, True),
        (19, 17, 67, True), (22, 16, 56, True), (25, 17, 50, False), (27, 16, 44, False),
        (36, 17, 46, False), (39, 17, 57, False), (42, 18, 66, False), (45, 18, 69, False),
        (48, 19, 63, False), (51, 21, 67, False), (54, 22, 59, False), (56, 24, 53, False),
    ]
    for sx, y0, y1, is_left in strand_specs:
        for y in range(y0, y1 + 1):
            t = (y - y0) / max(1, y1 - y0)
            sway = int(round(1.4 * math.sin(t * 4.2 + sx * 0.5)))
            px_x = sx + sway
            bead = ((y + sx) % 4) != 3  # beaded leaf clusters along vine
            if y >= y1 - 1:
                c.px(px_x, y, ink[0])
            elif is_left and t < 0.45:
                c.px(px_x, y, R["teal"][4] if (y + sx) % 3 == 0 else fol[3])
                if bead:
                    c.px(px_x + 1, y, fol[2])
            elif is_left:
                c.px(px_x, y, fol[2] if bead else fol[1])
                if bead and t < 0.82:
                    c.px(px_x + 1, y, nav[1])
            else:
                c.px(px_x, y, fol[2] if (t < 0.35 and bead) else fol[1])
                if bead and t < 0.80:
                    c.px(px_x + 1, y, ink[0] if t > 0.5 else nav[1])

    # Faint ground mist wisps at base
    for mx, my in [(15, 70), (16, 70), (46, 71), (47, 71), (48, 71)]:
        c.px(mx, my, R["moss"][3])
    return c


def make_tre_cyp() -> Canvas:
    """gm-w04-tre-cyp (2x5 = 32x80): Tall slender cemetery cypress."""
    c = Canvas(2, 5)
    draw_scalloped_shadow(c, 16.0, 74.0, 10.5, 3.8, seed=31)

    # Short gnarled base trunk
    draw_gnarled_trunk(
        c,
        [(16.0, 60.0, 2.4), (15.5, 68.0, 3.0), (16.0, 75.0, 4.8)],
        BARK_DARK,
        seed=12,
    )

    # Layered flame-tufted cemetery cypress tiers (bottom-to-top overlap)
    tiers = [
        (16.0, 59.0, 9.2, 6.2, 61),
        (15.5, 51.5, 9.8, 6.5, 62),
        (16.3, 43.5, 9.4, 6.4, 63),
        (15.7, 35.5, 8.6, 6.2, 64),
        (16.2, 28.0, 7.6, 5.8, 65),
        (15.6, 21.0, 6.4, 5.4, 66),
        (16.0, 14.5, 5.0, 4.8, 67),
        (15.2, 9.2, 3.6, 4.2, 68),
    ]
    for tx, ty, rx, ry, sd in tiers:
        # Left moonlit cluster + right indigo-shaded cluster per tier for sculpted vertical ribs
        draw_clustered_lobe(c, tx + 1.4, ty + 0.5, rx * 0.82, ry * 0.92, LEAF_OLIVE_DEEP, seed=sd + 10, spikiness=0.28)
        draw_clustered_lobe(c, tx - 1.2, ty, rx * 0.85, ry * 0.95, LEAF_OLIVE_INDIGO, seed=sd, spikiness=0.30)

    # Crooked gothic flame spire tip (y=3..8)
    spire = [(14, 7), (15, 7), (14, 6), (15, 6), (14, 5), (13, 4), (14, 4), (13, 3)]
    for idx, (sx, sy) in enumerate(spire):
        c.px(sx, sy, R["midori"][4] if idx > 3 else R["midori"][2])
        c.px(sx + 1, sy, R["ink"][0])
    return c


def make_tre_red() -> Canvas:
    """gm-w04-tre-red (4x5 = 64x80): Blood-crimson gothic maple tree."""
    c = Canvas(4, 5)
    draw_scalloped_shadow(c, 32.0, 73.0, 22.5, 5.5, seed=41)

    # Scattered fallen crimson maple leaves around roots
    for fx, fy, col in [
        (13, 72, R["red"][2]), (14, 72, R["maple"][3]), (19, 75, R["red"][3]),
        (44, 74, R["maple"][2]), (45, 74, R["red"][2]), (49, 71, R["red"][3]),
        (24, 76, R["maple"][3]), (39, 75, R["red"][4]),
    ]:
        c.px(fx, fy, col)

    # Dark twisted maple trunk & three sweeping limbs
    draw_gnarled_trunk(
        c,
        [(31.5, 38.0, 4.2), (29.5, 53.0, 4.8), (32.5, 64.0, 5.8), (32.0, 74.0, 9.2)],
        BARK_DARK,
        seed=17,
    )
    draw_claw_branch(c, [(30, 44), (19, 36), (12, 30)], 2.6, 0.9, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])
    draw_claw_branch(c, [(33, 43), (45, 35), (52, 29)], 2.6, 0.9, BARK_DARK[0], BARK_DARK[1], BARK_DARK[3])
    draw_claw_branch(c, [(31, 38), (27, 24), (24, 15)], 2.4, 0.9, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])

    # Back ruby-shadow lobes
    for lx, ly, rx, ry, sd in [
        (14.0, 31.0, 9.8, 7.2, 71),
        (50.0, 32.0, 9.8, 7.2, 72),
        (32.0, 30.0, 12.0, 8.2, 73),
        (23.0, 19.0, 10.5, 7.5, 74),
        (41.0, 20.0, 10.5, 7.5, 75),
    ]:
        draw_clustered_lobe(c, lx, ly, rx, ry, LEAF_CRIMSON, seed=sd, spikiness=0.31)

    # Front serrated star-leaf maple clusters
    for lx, ly, rx, ry, sd, bright in [
        (11.5, 26.5, 8.5, 6.4, 81, True),
        (22.0, 33.5, 9.2, 6.6, 82, False),
        (42.0, 34.0, 9.2, 6.6, 83, False),
        (51.5, 27.0, 8.5, 6.4, 84, False),
        (19.5, 16.5, 9.5, 7.0, 85, True),
        (44.0, 17.5, 9.2, 6.8, 86, False),
        (31.5, 22.5, 10.2, 7.2, 87, True),
        (27.0, 10.5, 8.8, 6.2, 88, True),
        (37.5, 11.5, 8.4, 6.0, 89, False),
    ]:
        cols = LEAF_CRIMSON_BRIGHT if bright else LEAF_CRIMSON
        draw_clustered_lobe(c, lx, ly, rx, ry, cols, seed=sd, spikiness=0.32)

    return c


def make_tre_ded() -> Canvas:
    """gm-w04-tre-ded (3x5 = 48x80): Twisted bleached dead tree with perched raven."""
    c = Canvas(3, 5)
    draw_scalloped_shadow(c, 24.0, 73.0, 16.5, 4.8, seed=51)

    # Clawed skeletal roots
    draw_claw_branch(c, [(20, 70), (12, 74), (7, 76)], 2.5, 0.5, BARK_DEAD[0], BARK_DEAD[2], BARK_DEAD[4])
    draw_claw_branch(c, [(28, 70), (36, 74), (41, 76)], 2.5, 0.5, BARK_DEAD[0], BARK_DEAD[1], BARK_DEAD[3])
    draw_claw_branch(c, [(24, 71), (22, 76), (20, 78)], 2.0, 0.5, BARK_DEAD[0], BARK_DEAD[2], BARK_DEAD[3])

    # Twisted pale deadwood trunk
    draw_gnarled_trunk(
        c,
        [(23.0, 30.0, 3.4), (20.5, 45.0, 4.2), (25.5, 59.0, 5.2), (24.0, 73.0, 7.8)],
        BARK_DEAD,
        seed=23,
        style="bleached",
    )
    # Deep lightning fissure scar down center trunk
    for y in range(42, 67):
        sx = int(round(23.0 + 1.6 * math.sin(y * 0.25)))
        c.px(sx, y, R["ink"][0])
        c.px(sx + 1, y, R["darkwood"][0])

    # Skeletal reaching claw branches into moonlight
    branches = [
        ([(22, 33), (14, 24), (8, 17), (5, 10)], 2.6, 0.5),
        ([(14, 24), (7, 25), (3, 22)], 1.6, 0.4),
        ([(11, 20), (14, 12), (12, 6)], 1.4, 0.4),
        ([(24, 31), (25, 19), (22, 10), (24, 4)], 2.4, 0.5),
        ([(25, 19), (30, 12), (33, 6)], 1.5, 0.4),
        ([(24, 36), (34, 28), (41, 21), (44, 14)], 2.5, 0.5),
        ([(34, 28), (40, 30), (45, 28)], 1.5, 0.4),
        ([(21, 47), (12, 42), (6, 37), (4, 33)], 2.0, 0.4),
        ([(25, 50), (35, 45), (41, 41), (44, 37)], 2.0, 0.4),
    ]
    for pts, rs, re in branches:
        draw_claw_branch(c, pts, rs, re, BARK_DEAD[0], BARK_DEAD[2], BARK_DEAD[4])

    # Perched glossy black raven on upper-right limb (x=36, y=26)
    draw_raven(c, 36, 25, facing=-1)
    return c


def make_tre_yew() -> Canvas:
    """gm-w04-tre-yew (4x5 = 64x80): Ancient churchyard yew with braided reddish trunk."""
    c = Canvas(4, 5)
    draw_scalloped_shadow(c, 32.0, 73.0, 24.5, 5.8, seed=61)

    # Wide fluted reddish-brown ancient yew trunk
    draw_claw_branch(c, [(24, 70), (15, 74), (10, 75)], 3.0, 0.8, BARK_YEW[0], BARK_YEW[2], BARK_YEW[4])
    draw_claw_branch(c, [(40, 70), (49, 74), (54, 75)], 3.0, 0.8, BARK_YEW[0], BARK_YEW[1], BARK_YEW[3])
    draw_gnarled_trunk(
        c,
        [(32.0, 38.0, 6.2), (31.0, 54.0, 7.2), (32.5, 66.0, 8.6), (32.0, 74.0, 12.5)],
        BARK_YEW,
        seed=29,
        style="braided",
    )
    draw_claw_branch(c, [(27, 44), (15, 38), (8, 35)], 3.0, 1.0, BARK_YEW[0], BARK_YEW[2], BARK_YEW[4])
    draw_claw_branch(c, [(37, 44), (49, 38), (56, 35)], 3.0, 1.0, BARK_YEW[0], BARK_YEW[1], BARK_YEW[3])

    # Wide, low-spreading layered dark-emerald yew canopy
    back_yew = [
        (11.0, 35.0, 9.5, 6.8, 91),
        (53.0, 35.5, 9.5, 6.8, 92),
        (22.0, 37.0, 11.0, 7.2, 93),
        (42.0, 37.5, 11.0, 7.2, 94),
        (17.0, 24.0, 10.5, 7.4, 95),
        (47.0, 24.5, 10.5, 7.4, 96),
    ]
    for lx, ly, rx, ry, sd in back_yew:
        draw_clustered_lobe(c, lx, ly, rx, ry, LEAF_EMERALD, seed=sd, spikiness=0.25, flat_bottom=0.20)

    front_yew = [
        (13.5, 30.5, 9.2, 6.4, 101),
        (50.5, 31.0, 9.2, 6.4, 102),
        (26.0, 31.5, 10.8, 7.0, 103),
        (38.5, 32.0, 10.5, 7.0, 104),
        (21.0, 19.5, 10.2, 6.8, 105),
        (43.0, 20.0, 10.0, 6.8, 106),
        (32.0, 22.0, 11.2, 7.4, 107),
        (27.0, 12.5, 9.5, 6.2, 108),
        (37.0, 13.0, 9.2, 6.0, 109),
    ]
    for lx, ly, rx, ry, sd in front_yew:
        draw_clustered_lobe(c, lx, ly, rx, ry, LEAF_EMERALD, seed=sd, spikiness=0.26, flat_bottom=0.18)

    # Tiny toxic crimson yew aril berries nestled in dark emerald boughs
    berries = [
        (14, 29), (19, 22), (24, 31), (28, 16), (33, 25),
        (39, 19), (44, 29), (49, 24), (22, 14), (36, 33),
    ]
    for bx, by in berries:
        c.px(bx, by, R["red"][4])
        c.px(bx + 1, by, R["red"][2])
    return c


def make_tre_tws() -> Canvas:
    """gm-w04-tre-tws (4x5 = 64x80): Paired dark gothic spruce trees."""
    c = Canvas(4, 5)
    draw_scalloped_shadow(c, 22.0, 73.0, 15.0, 4.8, seed=71)
    draw_scalloped_shadow(c, 44.0, 74.0, 13.5, 4.5, seed=72)

    # Right companion spruce first (slightly behind/shorter, x=44, apex y=16)
    draw_gnarled_trunk(
        c,
        [(43.5, 56.0, 2.2), (44.5, 66.0, 2.8), (44.0, 75.0, 4.6)],
        BARK_DARK,
        seed=33,
    )
    r_tiers = [
        (44.0, 61.0, 14.5, 3.8, 6.5, 111),
        (44.2, 53.0, 13.0, 3.5, 6.2, 112),
        (43.8, 45.0, 11.2, 3.2, 5.8, 113),
        (44.0, 37.5, 9.2, 2.8, 5.4, 114),
        (43.6, 30.5, 7.2, 2.4, 5.0, 115),
        (43.5, 24.0, 5.2, 2.0, 4.5, 116),
        (43.5, 18.5, 3.4, 1.4, 4.0, 117),
    ]
    for cx_t, cy_t, hw, drp, thk, sd in r_tiers:
        draw_spruce_whorl(c, cx_t, cy_t, hw, drp, thk, LEAF_SPRUCE, seed=sd)
    c.vline(43, 14, 17, R["foliage"][2])
    c.vline(44, 15, 17, R["ink"][0])

    # Left taller primary gothic spruce (x=21, apex y=4)
    draw_gnarled_trunk(
        c,
        [(21.5, 54.0, 2.6), (20.8, 65.0, 3.4), (21.5, 74.0, 5.4)],
        BARK_DARK,
        seed=34,
    )
    l_tiers = [
        (21.5, 59.0, 17.5, 4.4, 7.2, 121),
        (21.0, 50.0, 15.8, 4.0, 6.8, 122),
        (21.6, 41.5, 13.8, 3.6, 6.4, 123),
        (21.2, 33.5, 11.5, 3.2, 6.0, 124),
        (21.5, 26.0, 9.2, 2.7, 5.5, 125),
        (21.0, 19.0, 6.8, 2.2, 5.0, 126),
        (21.2, 12.8, 4.6, 1.7, 4.4, 127),
        (21.0, 7.8, 2.8, 1.2, 3.6, 128),
    ]
    for cx_t, cy_t, hw, drp, thk, sd in l_tiers:
        draw_spruce_whorl(c, cx_t, cy_t, hw, drp, thk, LEAF_SPRUCE, seed=sd)
    c.vline(21, 3, 6, R["foliage"][3])
    c.vline(22, 4, 6, R["ink"][0])
    return c


def make_tre_hol() -> Canvas:
    """gm-w04-tre-hol (3x4 = 48x64): Hollow gnarled tree trunk with eerie blue mist & mushrooms."""
    c = Canvas(3, 4)
    draw_scalloped_shadow(c, 24.0, 57.0, 18.0, 5.0, seed=81)

    # Massive broken hollow stump-trunk
    draw_claw_branch(c, [(17, 53), (9, 57), (5, 59)], 2.8, 0.7, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])
    draw_claw_branch(c, [(31, 53), (39, 57), (43, 59)], 2.8, 0.7, BARK_DARK[0], BARK_DARK[1], BARK_DARK[3])
    draw_gnarled_trunk(
        c,
        [(23.5, 17.0, 8.2), (24.5, 32.0, 9.2), (23.5, 45.0, 10.5), (24.0, 57.0, 14.5)],
        BARK_DARK,
        seed=41,
    )

    # Jagged shattered crown spikes & dark hollow top opening
    c.ellipse(23.5, 17.0, 7.0, 2.8, R["darkwood"][0])
    c.ellipse(23.5, 17.3, 5.4, 1.8, R["ink"][0])
    for sx, sy0, sy1, col in [
        (15, 11, 17, BARK_DARK[3]), (16, 10, 17, BARK_DARK[4]), (17, 13, 17, BARK_DARK[2]),
        (20, 12, 16, BARK_DARK[2]), (28, 11, 16, BARK_DARK[2]), (31, 9, 17, BARK_DARK[2]),
        (32, 11, 17, BARK_DARK[1]),
    ]:
        c.vline(sx, sy0, sy1, col)
        c.px(sx + 1, sy0, BARK_DARK[0])

    # Side surviving gnarled branch with dark olive leaf tuft
    draw_claw_branch(c, [(16, 25), (9, 19), (5, 15)], 2.2, 0.7, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])
    draw_clustered_lobe(c, 8.5, 13.5, 6.2, 4.8, LEAF_OLIVE_INDIGO, seed=131, spikiness=0.28)
    draw_clustered_lobe(c, 13.5, 17.5, 5.2, 4.0, LEAF_OLIVE_DEEP, seed=132, spikiness=0.28)

    # Cavernous gothic arch hollow in front face (x=18..29, y=31..55)
    for y in range(31, 56):
        t = (y - 31) / 24.0
        hw = 5.5 * math.sqrt(max(0.08, min(1.0, t * 1.45)))
        hx0 = int(round(24.0 - hw))
        hx1 = int(round(24.0 + hw))
        for x in range(hx0 - 1, hx1 + 2):
            if x == hx0 - 1:
                c.px(x, y, BARK_DARK[3])
            elif x == hx1 + 1:
                c.px(x, y, BARK_DARK[0])
            else:
                c.px(x, y, R["ink"][0] if y < 48 else R["darkwood"][0])

    # Swirling eerie blue-teal mist rising from base hollow AND shattered top crown
    gl = R["glass"]
    mist_pixels = [
        # Lower hollow mist spill
        (22, 49, gl[3]), (23, 48, gl[4]), (24, 48, gl[5]), (25, 49, gl[4]),
        (21, 45, gl[2]), (22, 44, gl[4]), (23, 44, gl[5]), (24, 43, gl[6]), (25, 44, gl[3]),
        (23, 40, gl[3]), (24, 39, gl[5]), (25, 38, gl[4]), (26, 37, gl[2]),
        (19, 53, gl[3]), (20, 53, gl[4]), (21, 54, gl[5]), (26, 54, gl[4]), (27, 55, gl[5]), (28, 55, gl[3]),
        # Upper crown mist wisps
        (22, 16, gl[4]), (23, 15, gl[5]), (24, 15, gl[6]), (25, 16, gl[4]),
        (23, 12, gl[4]), (24, 11, gl[5]), (25, 9, gl[4]), (24, 7, gl[3]),
    ]
    for mx, my, mcol in mist_pixels:
        c.px(mx, my, mcol)

    # Tiny glowing bioluminescent teal & crimson mushrooms around hollow & roots
    tl = R["teal"]
    rd = R["red"]
    for mx, my, is_teal in [(15, 54, True), (17, 56, False), (30, 55, True), (33, 54, True), (23, 52, True)]:
        c.px(mx, my + 1, R["kinari"][3])  # pale stem
        if is_teal:
            c.hline(mx - 1, mx + 1, my, tl[4])
            c.px(mx, my - 1, tl[5])
        else:
            c.hline(mx - 1, mx + 1, my, rd[3])
            c.px(mx, my - 1, rd[4])
    return c


def make_tre_lnt() -> Canvas:
    """gm-w04-tre-lnt (3x5 = 48x80): Crooked roadside tree suspending warm iron lantern."""
    c = Canvas(3, 5)
    draw_scalloped_shadow(c, 19.0, 73.0, 14.5, 4.8, seed=91)
    # Warm amber lantern pool on ground below hanging lantern (x=37, y=73)
    draw_scalloped_shadow(c, 36.0, 73.0, 7.0, 2.8, seed=92)
    for gx, gy, gcol in [
        (35, 72, R["orange"][1]), (36, 72, R["orange"][2]), (37, 72, R["orange"][2]),
        (38, 72, R["orange"][1]), (36, 73, R["orange"][3]), (37, 73, R["orange"][2]),
    ]:
        c.px(gx, gy, gcol)

    # Crooked roadside trunk rooted left (x=17), arching bough extending right to x=38
    draw_gnarled_trunk(
        c,
        [(18.5, 31.0, 3.6), (15.5, 48.0, 4.4), (18.0, 62.0, 5.2), (17.5, 74.0, 8.2)],
        BARK_DARK,
        seed=52,
    )
    # Overarching lantern arm bough
    draw_claw_branch(
        c,
        [(19, 34), (27, 29), (35, 30), (41, 33)],
        2.8,
        0.9,
        BARK_DARK[0],
        BARK_DARK[2],
        BARK_DARK[4],
    )
    draw_claw_branch(c, [(17, 33), (10, 25), (6, 19)], 2.2, 0.8, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])

    # Clustered foliage crowning upper-left & top arch (leaving lantern clearly silhouetted!)
    lobes = [
        (10.5, 22.5, 8.2, 6.2, 141),
        (20.5, 24.0, 9.0, 6.4, 142),
        (15.0, 14.0, 9.2, 6.6, 143),
        (26.5, 16.0, 8.8, 6.2, 144),
        (34.5, 20.5, 7.5, 5.4, 145),
        (20.5, 8.8, 7.6, 5.4, 146),
    ]
    for lx, ly, rx, ry, sd in lobes:
        cols = LEAF_OLIVE_INDIGO if sd % 2 == 1 else LEAF_OLIVE_DEEP
        draw_clustered_lobe(c, lx, ly, rx, ry, cols, seed=sd, spikiness=0.28)

    # Wrought-iron chain & gothic hexagonal lantern suspended at x=37, y=31..49
    kr = R["kuro"]
    org = R["orange"]
    for cy in range(31, 38):
        c.px(37, cy, kr[4] if cy % 2 == 0 else kr[1])
    # Iron lantern cap & finial
    c.px(37, 38, kr[5])
    c.hline(35, 39, 39, kr[2])
    c.hline(34, 40, 40, kr[1])
    c.px(35, 39, kr[5])
    # Lantern cage frame & base
    c.rect(34, 41, 40, 46, kr[0])
    c.hline(35, 39, 47, kr[1])
    c.px(37, 48, kr[2])
    # Warm flickering amber gas/candle glow drawn AFTER outlining!
    c.rect(35, 41, 39, 46, org[3])
    c.rect(36, 42, 38, 45, org[4])
    c.px(37, 43, org[5])
    c.px(37, 44, org[5])
    # Central iron mullion bar
    c.vline(34, 41, 46, kr[1])
    c.vline(40, 41, 46, kr[0])
    # Warm rim-light on underside of branch above lantern
    for bx in range(34, 40):
        c.px(bx, 31, org[2] if bx in (36, 37, 38) else BARK_DARK[3])
    return c


def make_tre_sap() -> Canvas:
    """gm-w04-tre-sap (2x3 = 32x48): Young gothic forest sapling (dark-crimson & deep-teal tufts)."""
    c = Canvas(2, 3)
    draw_scalloped_shadow(c, 16.0, 43.0, 9.5, 3.2, seed=101)

    # Slender crooked dark sapling stem & forked twigs
    draw_gnarled_trunk(
        c,
        [(15.5, 23.0, 1.5), (14.5, 33.0, 2.0), (16.0, 43.0, 3.6)],
        BARK_DARK,
        seed=63,
    )
    draw_claw_branch(c, [(15, 27), (9, 21), (7, 17)], 1.4, 0.5, BARK_DARK[0], BARK_DARK[2], BARK_DARK[4])
    draw_claw_branch(c, [(16, 25), (22, 20), (25, 16)], 1.4, 0.5, BARK_DARK[0], BARK_DARK[1], BARK_DARK[3])

    # Irregular dark-teal and dark-crimson clustered leaf tufts
    draw_clustered_lobe(c, 9.5, 18.0, 5.8, 4.5, LEAF_WILLOW, seed=151, spikiness=0.30)
    draw_clustered_lobe(c, 22.5, 18.5, 5.8, 4.5, LEAF_CRIMSON, seed=152, spikiness=0.30)
    draw_clustered_lobe(c, 16.0, 19.5, 6.2, 4.8, LEAF_WILLOW, seed=153, spikiness=0.28)
    draw_clustered_lobe(c, 13.5, 11.5, 5.8, 4.6, LEAF_CRIMSON_BRIGHT, seed=154, spikiness=0.32)
    draw_clustered_lobe(c, 18.5, 12.5, 5.4, 4.2, LEAF_WILLOW, seed=155, spikiness=0.30)
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("gm-w04-tre-oak", 4, 6, "Class A", make_tre_oak),
    ("gm-w04-tre-wil", 4, 5, "Class A", make_tre_wil),
    ("gm-w04-tre-cyp", 2, 5, "Class A", make_tre_cyp),
    ("gm-w04-tre-red", 4, 5, "Class A", make_tre_red),
    ("gm-w04-tre-ded", 3, 5, "Class A", make_tre_ded),
    ("gm-w04-tre-yew", 4, 5, "Class A", make_tre_yew),
    ("gm-w04-tre-tws", 4, 5, "Class A", make_tre_tws),
    ("gm-w04-tre-hol", 3, 4, "Class A", make_tre_hol),
    ("gm-w04-tre-lnt", 3, 5, "Class A", make_tre_lnt),
    ("gm-w04-tre-sap", 2, 3, "Class A", make_tre_sap),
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

    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (16, 20, 30, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "GM04 Cursed Forest & Carriage - Batch gm04_b01 Gothic Trees: Oak, Willow, Cypress, Crimson Maple & Hollow (4x QA)",
        fill=(226, 232, 244, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(26, 31, 44, 255),
            outline=(58, 66, 86, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + stage_top_pad + (stage_h - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (40, 46, 60, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(50, 56, 72, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle(
            [stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height],
            outline=(88, 98, 122, 255),
        )
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + stage_top_pad + stage_h + (footer_h - sh) // 2 - 2
        if iy <= stage_y + sp4.height + 2:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x stage box!")
        draw.rectangle(
            [ix - 3, iy - 3, ix + sw + 2, iy + sh + 2],
            fill=(38, 44, 58, 255),
            outline=(90, 100, 124, 255),
        )
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("gm-w04-", "")
        ty_txt = y0 + stage_top_pad + stage_h + 12
        draw.text((x0 + 12, ty_txt), f"{idx + 1}. {short_id}", fill=(236, 240, 248, 255))
        draw.text((x0 + 12, ty_txt + 16), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(156, 168, 190, 255))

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
