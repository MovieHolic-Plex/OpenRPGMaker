#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J20 batch j20_b06:
Autumn Scarlet Momiji Maple, Golden Ginkgo, Cosmos, Susuki & Maple Arch (10 sprites).

All opaque pixels are strictly locked to harness/object-gen-v2/palettes/fable-city.json
with binary alpha (0 or 255) and zero pure black (#000000).
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Sequence

from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]


def load_ramps() -> dict[str, list[RGBA]]:
    data = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hex_list in data["ramps"].items():
        cols: list[RGBA] = []
        for hx in hex_list:
            h = hx.lstrip("#")
            r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp binary-alpha pixel canvas locked to fable-city palette tuples."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.px: list[list[RGBA]] = [[(0, 0, 0, 0) for _ in range(w)] for _ in range(h)]

    def set(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[y][x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[y][x]
        return (0, 0, 0, 0)

    def set_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.px[y][x][3] == 0:
            self.px[y][x] = c

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, c)

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA, thick: int = 1) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            if thick <= 1:
                self.set(x, y, c)
            else:
                r = thick // 2
                for oy in range(-r, thick - r):
                    for ox in range(-r, thick - r):
                        self.set(x + ox, y + oy, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse(self, cx: float, cy: float, rx: float, ry: float, c: RGBA, empty_only: bool = False) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    if empty_only:
                        self.set_if_empty(x, y, c)
                    else:
                        self.set(x, y, c)

    def clear_rect(self, x0: int, y0: int, x1: int, y1: int) -> None:
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.px[y][x] = (0, 0, 0, 0)

    def save(self, path: Path) -> None:
        im = Image.new("RGBA", (self.w, self.h))
        flat = [px for row in self.px for px in row]
        im.putdata(flat)
        im.save(path)


# ---------------------------------------------------------------------------
# Reusable botanical & craft micro-primitives
# ---------------------------------------------------------------------------

def draw_ground_shadow(cv: Canvas, cx: float, cy: float, rx: float, ry: float, seed: int = 1) -> None:
    """Two-step opaque RPG dithered/notched cast ground shadow."""
    rng = random.Random(seed)
    outer = R["pavement"][0]
    inner = R["ink"][0]
    x0 = max(0, int(cx - rx - 2))
    x1 = min(cv.w - 1, int(cx + rx + 2))
    y0 = max(0, int(cy - ry - 2))
    y1 = min(cv.h - 1, int(cy + ry + 2))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(0.5, rx)
            ny = (y - cy) / max(0.5, ry)
            d = nx * nx + ny * ny
            if d <= 0.68:
                cv.set_if_empty(x, y, inner)
            elif d <= 1.0:
                if (x + y) % 2 == 0 or d <= 0.85:
                    cv.set_if_empty(x, y, outer)
                elif rng.random() < 0.25:
                    cv.set_if_empty(x, y, outer)


def stamp_maple_leaf(cv: Canvas, x: int, y: int, tones: Sequence[RGBA], variant: int = 0) -> None:
    """Stamp a crisp 3x3 / 4x3 star-notched Japanese momiji leaf cluster."""
    dark, mid, bright = tones[0], tones[1], tones[2]
    v = variant % 4
    if v == 0:
        # 5-point mini star leaf with coherent 2px lit core
        cv.set(x, y, bright)
        cv.set(x - 1, y, bright)
        cv.set(x, y - 1, bright)
        cv.set(x + 1, y, mid)
        cv.set(x - 1, y + 1, mid)
        cv.set(x + 1, y + 1, dark)
    elif v == 1:
        # Spreading 4x3 lobed maple leaf
        cv.set(x, y, bright)
        cv.set(x + 1, y, bright)
        cv.set(x, y - 1, mid)
        cv.set(x - 1, y + 1, mid)
        cv.set(x, y + 1, mid)
        cv.set(x + 2, y + 1, dark)
    elif v == 2:
        # Tilted star leaf
        cv.set(x, y, bright)
        cv.set(x - 1, y - 1, bright)
        cv.set(x + 1, y, mid)
        cv.set(x, y + 1, mid)
        cv.set(x + 1, y + 1, dark)
    else:
        # Compact 3px notched leaf
        cv.set(x, y, bright)
        cv.set(x + 1, y, mid)
        cv.set(x, y + 1, dark)


def stamp_ginkgo_leaf(cv: Canvas, x: int, y: int, tones: Sequence[RGBA], variant: int = 0) -> None:
    """Stamp a crisp 4x3 / 3x3 fan-shaped Japanese ginkgo (icho) leaf."""
    dark, mid, bright = tones[0], tones[1], tones[2]
    v = variant % 3
    if v == 0:
        # Broad 2-lobed ginkgo fan facing top-left
        cv.set(x - 1, y, bright)
        cv.set(x + 1, y, bright)
        cv.set(x, y, bright)
        cv.set(x - 1, y + 1, mid)
        cv.set(x, y + 1, mid)
        cv.set(x + 1, y + 1, dark)
    elif v == 1:
        # Sideways fan leaf
        cv.set(x, y - 1, bright)
        cv.set(x - 1, y, bright)
        cv.set(x, y, bright)
        cv.set(x, y + 1, mid)
        cv.set(x + 1, y, dark)
    else:
        # Compact golden fan
        cv.set(x, y, bright)
        cv.set(x + 1, y, bright)
        cv.set(x, y + 1, mid)
        cv.set(x + 1, y + 1, dark)


def paint_momiji_bough(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    palette: Sequence[RGBA],
    seed: int,
    *,
    light_bias: float = 0.0,
) -> None:
    """Render an organic, serrated Japanese maple cloud-bough cluster (NO smooth circles).
    palette: [deep_outline, pocket_shadow, dark_mid, mid, bright_mid, sun_tip]
    """
    rng = random.Random(seed)
    c_out, c_shd, c_dmid, c_mid, c_bmid, c_tip = palette

    sub_lobes: list[tuple[float, float, float, float]] = [(float(cx), float(cy), float(rx), float(ry))]
    num_sub = 6
    for i in range(num_sub):
        ang = (i / num_sub) * math.tau + rng.uniform(-0.35, 0.35)
        ox = math.cos(ang) * (rx * rng.uniform(0.45, 0.72))
        oy = math.sin(ang) * (ry * rng.uniform(0.42, 0.68))
        srx = rx * rng.uniform(0.42, 0.62)
        sry = ry * rng.uniform(0.42, 0.62)
        sub_lobes.append((cx + ox, cy + oy, srx, sry))

    x0 = max(0, cx - rx - 5)
    x1 = min(cv.w - 1, cx + rx + 5)
    y0 = max(0, cy - ry - 5)
    y1 = min(cv.h - 1, cy + ry + 5)

    mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            best = 99.0
            for lcx, lcy, lrx, lry in sub_lobes:
                d = ((x - lcx) / max(1.0, lrx)) ** 2 + ((y - lcy) / max(1.0, lry)) ** 2
                if d < best:
                    best = d
            ang = math.atan2(y - cy, x - cx)
            serration = 0.13 * math.sin(ang * 9.0 + seed) + 0.08 * math.cos(ang * 15.0 - seed * 0.7)
            if best <= 0.96 + serration:
                mask.add((x, y))

    for x, y in mask:
        neighbors_out = sum(1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (x + dx, y + dy) not in mask)
        rel_x = (x - cx) / max(1.0, rx)
        rel_y = (y - cy) / max(1.0, ry)
        illum = (-0.58 * rel_x - 0.78 * rel_y) + light_bias

        if neighbors_out > 0:
            if rel_y < -0.25 and rel_x < 0.25:
                cv.set(x, y, c_dmid)
            elif rel_y > 0.25 or rel_x > 0.35:
                cv.set(x, y, c_out)
            else:
                cv.set(x, y, c_shd)
            continue

        pocket = math.sin(x * 0.85 + seed * 0.3) * 0.22 + math.cos(y * 1.05 - seed * 0.5) * 0.22
        val = illum + pocket
        if val > 0.66:
            cv.set(x, y, c_tip)
        elif val > 0.30:
            cv.set(x, y, c_bmid)
        elif val > -0.02:
            cv.set(x, y, c_mid)
        elif val > -0.34:
            cv.set(x, y, c_dmid)
        elif val > -0.62:
            cv.set(x, y, c_shd)
        else:
            cv.set(x, y, c_out)

    for _ in range(max(4, (rx * ry) // 11)):
        lx = cx + rng.randint(-int(rx * 0.75), int(rx * 0.45))
        ly = cy + rng.randint(-int(ry * 0.75), int(ry * 0.35))
        if (lx, ly) in mask and (lx + 1, ly + 1) in mask:
            rel_y = (ly - cy) / max(1.0, ry)
            rel_x = (lx - cx) / max(1.0, rx)
            if rel_x + rel_y < 0.20:
                stamp_maple_leaf(cv, lx, ly, (c_mid, c_bmid, c_tip), rng.randint(0, 3))
            else:
                stamp_maple_leaf(cv, lx, ly, (c_shd, c_dmid, c_mid), rng.randint(0, 3))


def paint_ginkgo_bough(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    palette: Sequence[RGBA],
    seed: int,
    *,
    light_bias: float = 0.0,
) -> None:
    """Render dense upward-fanned golden ginkgo leaf clusters."""
    rng = random.Random(seed)
    c_out, c_shd, c_dmid, c_mid, c_bmid, c_tip = palette

    sub_lobes: list[tuple[float, float, float, float]] = [(float(cx), float(cy), float(rx), float(ry))]
    for i in range(7):
        ang = (i / 7.0) * math.tau + rng.uniform(-0.25, 0.25)
        ox = math.cos(ang) * (rx * rng.uniform(0.45, 0.7))
        oy = math.sin(ang) * (ry * rng.uniform(0.45, 0.7))
        sub_lobes.append((cx + ox, cy + oy, rx * rng.uniform(0.45, 0.6), ry * rng.uniform(0.45, 0.6)))

    x0, x1 = max(0, cx - rx - 4), min(cv.w - 1, cx + rx + 4)
    y0, y1 = max(0, cy - ry - 4), min(cv.h - 1, cy + ry + 4)
    mask: set[tuple[int, int]] = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            best = min(
                ((x - lcx) / max(1.0, lrx)) ** 2 + ((y - lcy) / max(1.0, lry)) ** 2
                for lcx, lcy, lrx, lry in sub_lobes
            )
            ang = math.atan2(y - cy, x - cx)
            fan_notch = 0.10 * math.sin(ang * 11.0 + seed)
            if best <= 0.96 + fan_notch:
                mask.add((x, y))

    for x, y in mask:
        neighbors_out = sum(1 for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (x + dx, y + dy) not in mask)
        rel_x = (x - cx) / max(1.0, rx)
        rel_y = (y - cy) / max(1.0, ry)
        illum = (-0.55 * rel_x - 0.80 * rel_y) + light_bias
        if neighbors_out > 0:
            if rel_y < -0.2 and rel_x < 0.3:
                cv.set(x, y, c_dmid)
            elif rel_y > 0.25 or rel_x > 0.35:
                cv.set(x, y, c_out)
            else:
                cv.set(x, y, c_shd)
            continue
        pocket = math.sin((x + y * 0.5) * 0.9 + seed) * 0.20 + math.cos(y * 1.1 - seed) * 0.22
        val = illum + pocket
        if val > 0.56:
            cv.set(x, y, c_tip)
        elif val > 0.22:
            cv.set(x, y, c_bmid)
        elif val > -0.08:
            cv.set(x, y, c_mid)
        elif val > -0.36:
            cv.set(x, y, c_dmid)
        else:
            cv.set(x, y, c_shd)

    for _ in range(max(5, (rx * ry) // 10)):
        lx = cx + rng.randint(-int(rx * 0.7), int(rx * 0.5))
        ly = cy + rng.randint(-int(ry * 0.75), int(ry * 0.4))
        if (lx, ly) in mask and (lx + 1, ly + 1) in mask:
            if (lx - cx) / max(1.0, rx) + (ly - cy) / max(1.0, ry) < 0.3:
                stamp_ginkgo_leaf(cv, lx, ly, (c_mid, c_bmid, c_tip), rng.randint(0, 2))
            else:
                stamp_ginkgo_leaf(cv, lx, ly, (c_shd, c_dmid, c_mid), rng.randint(0, 2))


# ---------------------------------------------------------------------------
# 1. jp-j20-momiji-tree-rd (48x64, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_momiji_tree_rd() -> Canvas:
    cv = Canvas(48, 64)
    draw_ground_shadow(cv, 25.0, 57.5, 18.0, 5.2, seed=101)

    # Fallen scarlet & crimson maple leaves around mossy gnarled roots
    for fx, fy, v in [(10, 56, 0), (14, 59, 1), (20, 60, 2), (31, 59, 0), (36, 57, 1), (28, 55, 3)]:
        tones = (R["maple"][1], R["red"][2], R["red"][4]) if v != 1 else (R["red"][1], R["red"][3], R["orange"][4])
        stamp_maple_leaf(cv, fx, fy, tones, v)

    bark_out = R["darkwood"][0]
    bark_shd = R["darkwood"][2]
    bark_mid = R["darkwood"][4]
    bark_lit = R["wood"][4]
    bark_hi = R["cedar"][3]

    # Gnarled root flare (y=51..58)
    for x0, y0, x1, y1 in [(22, 51, 15, 58), (23, 51, 20, 59), (25, 51, 28, 59), (26, 51, 33, 57)]:
        cv.line(x0, y0, x1, y1, bark_out, thick=3)
        cv.line(x0, y0, x1, y1, bark_mid, thick=1)
        cv.set(x0 - 1, y0 + 2, R["moss"][2])
        cv.set(x1, y1 - 1, R["moss"][3])

    # Sinuous Kyoto momiji trunk (y=33..54)
    for y in range(33, 55):
        sway = int(round(1.6 * math.sin((y - 34) * 0.22)))
        cx = 23 + sway
        half = 3 if y < 47 else (4 if y < 52 else 5)
        for dx in range(-half, half + 1):
            x = cx + dx
            if dx == -half or dx == half:
                cv.set(x, y, bark_out)
            elif dx == -half + 1:
                cv.set(x, y, bark_hi if y % 3 != 0 else bark_lit)
            elif dx <= 0:
                cv.set(x, y, bark_lit if (x + y) % 4 != 0 else bark_mid)
            elif dx == 1:
                cv.set(x, y, bark_mid)
            else:
                cv.set(x, y, bark_shd)

    # Spreading boughs
    for x0, y0, x1, y1, th in [
        (23, 38, 11, 29, 3),
        (24, 37, 37, 28, 3),
        (23, 33, 17, 20, 2),
        (24, 33, 30, 19, 2),
        (13, 30, 7, 24, 2),
        (35, 29, 41, 23, 2),
    ]:
        cv.line(x0, y0, x1, y1, bark_out, thick=th)
        cv.line(x0, y0 - 1, x1, y1 - 1, bark_mid, thick=1)

    # True fiery scarlet & deep Kyoto crimson palettes (distinct from burnt-orange sapling!)
    pal_back = (R["maple"][0], R["maple"][1], R["maple"][2], R["maple"][3], R["red"][2], R["red"][3])
    pal_crimson = (R["maple"][0], R["maple"][1], R["red"][1], R["red"][2], R["red"][3], R["red"][4])
    pal_scarlet = (R["maple"][1], R["red"][1], R["red"][2], R["red"][3], R["red"][4], R["red"][5])
    pal_sun = (R["red"][0], R["red"][1], R["red"][2], R["red"][3], R["red"][4], R["orange"][4])

    # Deep back boughs
    paint_momiji_bough(cv, 14, 32, 10, 7, pal_back, seed=11, light_bias=-0.18)
    paint_momiji_bough(cv, 34, 33, 10, 7, pal_back, seed=12, light_bias=-0.22)
    paint_momiji_bough(cv, 24, 27, 12, 9, pal_crimson, seed=13, light_bias=-0.08)

    # Branch fork glimpse inside lower shadow collar
    cv.line(22, 36, 17, 31, bark_out, thick=2)
    cv.set(20, 33, bark_lit)
    cv.line(25, 36, 31, 31, bark_out, thick=2)

    # Mid-tier wide spreading Kyoto maple pads (full width x=2..45)
    paint_momiji_bough(cv, 9, 25, 8, 7, pal_scarlet, seed=14, light_bias=0.10)
    paint_momiji_bough(cv, 39, 25, 8, 7, pal_crimson, seed=15, light_bias=-0.08)
    paint_momiji_bough(cv, 11, 35, 7, 5, pal_crimson, seed=16, light_bias=-0.02)
    paint_momiji_bough(cv, 37, 36, 7, 5, pal_back, seed=17, light_bias=-0.16)

    # Upper & crown blazing scarlet clusters
    paint_momiji_bough(cv, 33, 15, 9, 7, pal_crimson, seed=18, light_bias=0.06)
    paint_momiji_bough(cv, 15, 14, 10, 8, pal_sun, seed=19, light_bias=0.18)
    paint_momiji_bough(cv, 24, 9, 10, 7, pal_sun, seed=20, light_bias=0.22)
    paint_momiji_bough(cv, 23, 21, 10, 7, pal_scarlet, seed=21, light_bias=0.12)

    return cv


# ---------------------------------------------------------------------------
# 2. jp-j20-ginkgo-tree-gd (48x64, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_ginkgo_tree_gd() -> Canvas:
    cv = Canvas(48, 64)
    draw_ground_shadow(cv, 25.5, 58.0, 16.5, 4.8, seed=202)

    # Boulevard street-tree 3/4 granite curb & cast-iron tree grate (x=13..34, y=50..60)
    c_st = R["stone"]
    # Outer granite block top surface (y=50..57) + front 2px vertical face (y=58..59)
    cv.rect(13, 50, 34, 57, c_st[4])
    cv.hline(13, 34, 50, c_st[1])          # back outer edge
    cv.vline(13, 50, 60, c_st[1])          # left outer edge
    cv.vline(34, 50, 60, c_st[0])          # right outer edge
    cv.hline(14, 33, 51, c_st[5])          # back curb top highlight
    cv.vline(14, 51, 57, c_st[5])          # left curb top highlight
    # Inner sunken cast-iron grate pit (x=16..31, y=52..55)
    cv.rect(16, 52, 31, 55, R["kuro"][1])
    cv.hline(16, 31, 52, R["kuro"][0])     # inner curb drop shadow
    for gx in range(17, 31, 2):
        cv.set(gx, 53, R["steel"][2])
        cv.set(gx, 55, R["steel"][2])
    # Front granite curb top lip (y=56..57) + front vertical stone face (y=58..59)
    cv.hline(14, 33, 56, c_st[4])
    cv.hline(14, 33, 57, c_st[5])          # crisp 1px front granite edge
    cv.rect(14, 58, 33, 59, c_st[2])       # front vertical face
    cv.vline(23, 56, 59, c_st[1])          # stone block seam
    cv.hline(13, 34, 60, c_st[0])          # bottom contact line

    # Fallen bright yellow ginkgo fan-leaves around pit & curb
    for lx, ly, v in [(9, 57, 0), (15, 55, 1), (18, 57, 2), (29, 54, 1), (32, 57, 0), (37, 57, 1), (22, 60, 0)]:
        stamp_ginkgo_leaf(cv, lx, ly, (R["yellow"][2], R["yellow"][4], R["yellow"][5]), v)

    # Straight grey-barked boulevard ginkgo trunk (y=36..54) — drawn BEFORE front canopy pads!
    t_out = R["pavement"][0]
    t_shd = R["pavement"][1]
    t_mid = R["pavement"][3]
    t_lit = R["stone"][4]
    t_hi = R["stone"][5]
    for y in range(36, 55):
        half = 3 if y < 50 else 4
        for dx in range(-half, half + 1):
            x = 24 + dx
            if dx == -half or dx == half:
                cv.set(x, y, t_out)
            elif dx == -half + 1:
                cv.set(x, y, t_hi if y % 4 != 0 else t_lit)
            elif dx <= 0:
                cv.set(x, y, t_lit if (x + y) % 3 != 0 else t_mid)
            elif dx == 1:
                cv.set(x, y, t_mid)
            else:
                cv.set(x, y, t_shd)

    # Ascending ginkgo branches behind foliage
    cv.line(23, 40, 15, 31, t_out, thick=2)
    cv.line(25, 40, 33, 31, t_out, thick=2)
    cv.line(24, 36, 24, 18, t_out, thick=2)

    pal_deep = (R["yellow"][0], R["orange"][1], R["yellow"][1], R["yellow"][2], R["yellow"][3], R["yellow"][4])
    pal_gold = (R["yellow"][0], R["yellow"][1], R["yellow"][2], R["yellow"][3], R["yellow"][4], R["yellow"][5])
    pal_sun = (R["yellow"][1], R["yellow"][2], R["yellow"][3], R["yellow"][4], R["yellow"][5], R["cream"][6])

    # Lower back side boughs (leaving tiny natural collar around y=39..41 without drawing over front leaves!)
    paint_ginkgo_bough(cv, 14, 34, 9, 7, pal_deep, seed=31, light_bias=-0.10)
    paint_ginkgo_bough(cv, 34, 34, 9, 7, pal_deep, seed=32, light_bias=-0.20)
    paint_ginkgo_bough(cv, 24, 33, 9, 6, pal_gold, seed=33, light_bias=-0.02)

    # Mid-crown broad golden clusters
    paint_ginkgo_bough(cv, 12, 25, 8, 8, pal_gold, seed=34, light_bias=0.14)
    paint_ginkgo_bough(cv, 36, 25, 8, 8, pal_deep, seed=35, light_bias=-0.14)
    paint_ginkgo_bough(cv, 24, 24, 10, 8, pal_gold, seed=36, light_bias=0.12)

    # Upper flame-tapered golden crown
    paint_ginkgo_bough(cv, 17, 15, 8, 7, pal_sun, seed=37, light_bias=0.24)
    paint_ginkgo_bough(cv, 31, 16, 8, 7, pal_gold, seed=38, light_bias=0.04)
    paint_ginkgo_bough(cv, 24, 8, 7, 6, pal_sun, seed=39, light_bias=0.28)

    return cv


# ---------------------------------------------------------------------------
# 3. jp-j20-momiji-sapling (32x48, tree-sidewalk)
# ---------------------------------------------------------------------------

def gen_momiji_sapling() -> Canvas:
    cv = Canvas(32, 48)
    draw_ground_shadow(cv, 17.0, 42.5, 10.5, 3.6, seed=303)

    # Neat garden moss & stone ring mound at base (x=9..23, y=38..44)
    cv.ellipse(16.0, 41.0, 6.5, 2.8, R["soil"][1])
    cv.ellipse(15.5, 40.5, 5.5, 2.2, R["moss"][2])
    cv.set(12, 40, R["moss"][4])
    cv.set(13, 39, R["moss"][3])
    cv.set(19, 41, R["moss"][3])
    for sx, sy in [(10, 41), (13, 43), (17, 43), (21, 42)]:
        cv.rect(sx, sy, sx + 1, sy + 1, R["stone"][3])
        cv.set(sx, sy, R["stone"][5])
        cv.set(sx + 1, sy + 1, R["stone"][1])

    stamp_maple_leaf(cv, 8, 42, (R["orange"][1], R["orange"][3], R["orange"][4]), 0)
    stamp_maple_leaf(cv, 23, 41, (R["red"][2], R["orange"][3], R["orange"][5]), 1)

    # Triangular bamboo sapling support frame (take-shichu)
    b_dark = R["straw"][1]
    b_lit = R["straw"][4]
    cv.line(11, 41, 15, 29, b_dark)
    cv.line(21, 41, 16, 29, b_dark)
    cv.set(12, 38, b_lit)
    cv.set(13, 35, b_lit)
    cv.set(19, 36, R["straw"][3])

    # Slender graceful young maple trunk (y=21..41)
    for y in range(21, 42):
        bend = int(round(1.1 * math.sin((y - 22) * 0.25)))
        tx = 15 + bend
        cv.set(tx - 1, y, R["darkwood"][1])
        cv.set(tx, y, R["wood"][4])
        cv.set(tx + 1, y, R["darkwood"][2])
    cv.rect(14, 29, 17, 30, R["kuro"][0])

    # Delicate young branches
    cv.line(15, 26, 8, 19, R["darkwood"][1])
    cv.line(16, 24, 24, 17, R["darkwood"][1])
    cv.line(15, 21, 14, 10, R["darkwood"][1])

    pal_shd = (R["orange"][0], R["maple"][1], R["orange"][1], R["orange"][2], R["red"][4], R["orange"][4])
    pal_org = (R["orange"][0], R["orange"][1], R["orange"][2], R["orange"][3], R["orange"][4], R["orange"][5])
    pal_sun = (R["red"][1], R["orange"][1], R["orange"][3], R["orange"][4], R["orange"][5], R["yellow"][5])

    # 6 balanced airy burnt-orange & vermilion clusters
    paint_momiji_bough(cv, 23, 18, 6, 5, pal_shd, seed=41, light_bias=-0.06)
    paint_momiji_bough(cv, 9, 20, 6, 5, pal_org, seed=42, light_bias=0.14)
    paint_momiji_bough(cv, 19, 25, 5, 4, pal_shd, seed=43, light_bias=-0.08)
    paint_momiji_bough(cv, 16, 16, 6, 5, pal_org, seed=46, light_bias=0.10)
    paint_momiji_bough(cv, 11, 11, 6, 5, pal_sun, seed=44, light_bias=0.22)
    paint_momiji_bough(cv, 19, 8, 6, 5, pal_org, seed=45, light_bias=0.16)

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j20-autumn-rail-v (64x32, Class A 3/4 vermilion temple railing + momiji)
# ---------------------------------------------------------------------------

def gen_autumn_rail_v() -> Canvas:
    cv = Canvas(64, 32)
    cv.rect(4, 29, 61, 30, R["pavement"][0])
    cv.rect(6, 28, 60, 29, R["ink"][0])

    # Carved temple stone foundation blocks (3/4 top ledge + front face, y=24..28)
    st = R["stone"]
    cv.rect(3, 24, 60, 25, st[4])
    cv.hline(3, 60, 24, st[2])
    cv.hline(4, 59, 25, st[5])
    cv.rect(3, 26, 60, 28, st[2])
    cv.hline(3, 60, 28, st[0])
    for jx in (16, 32, 48):
        cv.vline(jx, 24, 28, st[1])
        cv.vline(jx + 1, 26, 27, st[3])

    # Veranda wooden bottom sill beam (3/4 top + front face, y=21..24)
    cv.rect(5, 21, 58, 22, R["red"][3])
    cv.hline(5, 58, 21, R["maple"][1])
    cv.hline(5, 58, 22, R["red"][4])
    cv.hline(5, 58, 23, R["red"][1])
    cv.hline(5, 58, 24, R["maple"][0])

    # Vertical balusters between main posts
    for bx in (15, 20, 25, 39, 44, 49):
        cv.vline(bx - 1, 14, 21, R["maple"][0])
        cv.vline(bx, 14, 21, R["red"][3])
        cv.vline(bx + 1, 14, 21, R["red"][1])
        cv.vline(bx + 2, 14, 21, R["maple"][0])

    # Middle horizontal rail (y=16..18)
    for seg_x0, seg_x1 in ((11, 29), (34, 52)):
        cv.hline(seg_x0, seg_x1, 16, R["red"][4])
        cv.hline(seg_x0, seg_x1, 17, R["red"][2])
        cv.hline(seg_x0, seg_x1, 18, R["maple"][0])

    # Top main handrail (kasegi, y=8..14): Class A 4px 3/4 flat top + 1px edge + 2px front + 1px shadow
    cv.hline(3, 60, 7, R["maple"][0])
    cv.rect(4, 8, 59, 11, R["red"][3])
    cv.hline(4, 59, 8, R["red"][4])
    cv.hline(4, 59, 11, R["red"][5])
    cv.vline(3, 8, 13, R["maple"][0])
    cv.vline(60, 8, 13, R["maple"][0])
    cv.hline(4, 59, 12, R["red"][2])
    cv.hline(4, 59, 13, R["red"][1])
    cv.hline(4, 59, 14, R["maple"][0])

    def draw_post_and_giboshi(px: int) -> None:
        cv.rect(px - 2, 8, px + 3, 24, R["red"][2])
        cv.vline(px - 3, 8, 24, R["maple"][0])
        cv.vline(px + 4, 8, 24, R["maple"][0])
        cv.vline(px - 2, 8, 24, R["red"][4])
        cv.vline(px - 1, 8, 24, R["red"][3])
        cv.vline(px + 3, 8, 24, R["red"][1])
        cv.hline(px - 2, px + 3, 15, R["kuro"][1])
        cv.set(px - 1, 15, R["yellow"][3])
        # Brass Giboshi (擬宝珠 onion-top temple finial, y=2..8)
        cv.rect(px - 2, 6, px + 3, 8, R["yellow"][2])
        cv.hline(px - 2, px + 3, 6, R["yellow"][4])
        cv.vline(px - 3, 6, 8, R["yellow"][0])
        cv.vline(px + 4, 6, 8, R["yellow"][0])
        cv.rect(px - 2, 4, px + 3, 5, R["yellow"][3])
        cv.rect(px - 1, 3, px + 2, 4, R["yellow"][4])
        cv.hline(px, px + 1, 2, R["yellow"][5])
        cv.set(px - 1, 4, R["yellow"][5])
        cv.set(px + 3, 5, R["yellow"][1])
        cv.set(px - 3, 5, R["yellow"][0])
        cv.set(px + 4, 5, R["yellow"][0])

    for px in (8, 31, 54):
        draw_post_and_giboshi(px)

    # Overhanging crimson & scarlet momiji branches draped over left-mid bay & right bay
    # leaving all 3 golden brass giboshi finials gleaming and visible!
    pal_cr = (R["maple"][0], R["maple"][1], R["red"][1], R["red"][3], R["red"][4], R["red"][5])
    pal_am = (R["red"][0], R["red"][1], R["red"][2], R["orange"][3], R["orange"][4], R["orange"][5])

    # Left overhanging branch sweeping in from upper-left into bay 1 (x=13..26)
    cv.line(2, 2, 21, 7, R["darkwood"][1], thick=2)
    cv.line(15, 5, 24, 11, R["darkwood"][1], thick=1)
    paint_momiji_bough(cv, 19, 6, 6, 5, pal_cr, seed=52, light_bias=0.16)
    paint_momiji_bough(cv, 24, 11, 5, 4, pal_am, seed=55, light_bias=0.14)
    paint_momiji_bough(cv, 3, 5, 4, 4, pal_am, seed=51, light_bias=0.20)
    # Re-stamp left giboshi tip so it stands proudly in front of the background twig
    draw_post_and_giboshi(8)

    # Right overhanging branch cascading over bay 2 (x=40..49) & outer right edge
    cv.line(60, 2, 43, 7, R["darkwood"][1], thick=2)
    paint_momiji_bough(cv, 44, 6, 6, 5, pal_cr, seed=53, light_bias=0.08)
    paint_momiji_bough(cv, 60, 6, 4, 4, pal_cr, seed=54, light_bias=0.04)
    draw_post_and_giboshi(54)

    # Fallen scarlet & amber maple leaves resting on the wide 3/4 top rail and stone plinth
    stamp_maple_leaf(cv, 14, 9, (R["red"][2], R["orange"][4], R["yellow"][4]), 0)
    stamp_maple_leaf(cv, 38, 10, (R["maple"][2], R["red"][4], R["orange"][4]), 1)
    stamp_maple_leaf(cv, 18, 25, (R["red"][2], R["red"][4], R["orange"][4]), 2)
    stamp_maple_leaf(cv, 46, 25, (R["orange"][2], R["orange"][4], R["yellow"][4]), 0)

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j20-cosmos-bed-pk (64x32, Class B autumn cosmos flowerbed)
# ---------------------------------------------------------------------------

def draw_cosmos_flower(cv: Canvas, cx: int, cy: int, kind: str, size: int = 3) -> None:
    """Draw a crisp 3/4 slightly-tilted 8-petal Japanese cosmos flower head with dark green calyx."""
    if kind == "magenta":
        p_out, p_mid, p_lit = R["pink"][1], R["pink"][2], R["pink"][3]
    elif kind == "pink":
        p_out, p_mid, p_lit = R["pink"][2], R["pink"][4], R["pink"][5]
    else:
        p_out, p_mid, p_lit = R["white"][2], R["white"][5], R["white"][6]

    # Subtle dark foliage calyx shadow directly under blossom so petals pop
    cv.set(cx, cy + (3 if size >= 3 else 2), R["foliage"][0])
    cv.set(cx + 1, cy + (3 if size >= 3 else 2), R["foliage"][1])

    if size >= 3:
        offsets = [
            (-2, -1, p_lit), (-1, -2, p_lit), (1, -2, p_lit), (2, -1, p_mid),
            (-3, 0, p_lit), (-2, 0, p_lit), (2, 0, p_mid), (3, 0, p_out),
            (-2, 1, p_mid), (-1, 2, p_mid), (1, 2, p_out), (2, 1, p_out),
            (0, -2, p_mid), (0, 2, p_out), (-1, -1, p_lit), (1, -1, p_lit),
            (-1, 1, p_mid), (1, 1, p_mid),
        ]
        for dx, dy, col in offsets:
            cv.set(cx + dx, cy + dy, col)
        cv.set(cx, cy, R["yellow"][5])
        cv.set(cx + 1, cy, R["orange"][3])
        cv.set(cx, cy - 1, R["yellow"][4])
    else:
        for dx, dy, col in [
            (-1, -1, p_lit), (0, -1, p_lit), (1, -1, p_mid),
            (-2, 0, p_lit), (2, 0, p_out),
            (-1, 1, p_mid), (0, 1, p_out), (1, 1, p_out),
        ]:
            cv.set(cx + dx, cy + dy, col)
        cv.set(cx, cy, R["yellow"][5])
        cv.set(cx + 1, cy, R["orange"][3])


def gen_cosmos_bed_pk() -> Canvas:
    cv = Canvas(64, 32)
    rng = random.Random(505)

    draw_ground_shadow(cv, 33.0, 27.0, 28.0, 4.0, seed=505)
    cv.ellipse(32.0, 25.0, 27.0, 4.2, R["soil"][1])
    cv.ellipse(31.5, 24.0, 25.5, 3.6, R["foliage"][0])

    # Rustic low garden border stones scattered naturally along front edge
    for sx in (8, 14, 21, 28, 36, 43, 50, 55):
        sy = 26 + (sx % 2)
        cv.rect(sx, sy, sx + 3, sy + 2, R["stone"][2])
        cv.hline(sx, sx + 2, sy, R["stone"][4])
        cv.set(sx, sy, R["stone"][5])
        cv.hline(sx, sx + 3, sy + 2, R["stone"][0])

    # Dense feathery cosmos foliage & swaying slender stems
    g_out, g_dark, g_mid, g_lit, g_hi = (
        R["foliage"][0], R["foliage"][1], R["foliage"][2], R["foliage"][4], R["foliage"][5]
    )
    for _ in range(105):
        bx = rng.randint(6, 57)
        by = rng.randint(20, 26)
        ht = rng.randint(6, 16)
        lean = rng.randint(1, 4)
        col = g_mid if by > 22 else g_dark
        cv.line(bx, by, bx + lean, by - ht, col)
        for step in range(2, ht, 3):
            ly = by - step
            lx = bx + (lean * step) // ht
            cv.set(lx - 1, ly, g_lit if step > ht // 2 else g_mid)
            cv.set(lx + 1, ly + 1, g_dark)
            if rng.random() < 0.35:
                cv.set(lx - 2, ly - 1, g_hi)
            cv.set_if_empty(lx, ly + 1, g_out)

    # Organically staggered back & mid-high cosmos blossoms (broken rhythm, natural breezy drifts!)
    back_blossoms = [
        (10, 11, "pink", 2),
        (16, 5, "white", 2),
        (22, 9, "magenta", 2),
        (29, 4, "pink", 2),
        (35, 8, "white", 2),
        (43, 5, "magenta", 2),
        (49, 10, "white", 2),
        (56, 8, "pink", 2),
    ]
    for fx, fy, kind, sz in back_blossoms:
        cv.line(fx - 2, 23, fx, fy + 1, g_dark)
        draw_cosmos_flower(cv, fx, fy, kind, sz)

    # Unopened pink cosmos buds swaying on tall slender stems
    for bx, by in [(7, 14), (20, 3), (38, 3), (52, 4), (59, 13)]:
        cv.line(bx - 2, 22, bx, by + 1, g_mid)
        cv.set(bx, by, R["pink"][3])
        cv.set(bx, by - 1, R["pink"][5])
        cv.set(bx - 1, by + 1, g_lit)

    # Organically clustered foreground 3/4 cosmos blossoms
    front_blossoms = [
        (8, 19, "magenta", 3),
        (14, 14, "pink", 3),
        (19, 21, "white", 3),
        (26, 15, "pink", 3),
        (32, 12, "magenta", 3),
        (36, 20, "pink", 3),
        (42, 14, "white", 3),
        (47, 21, "magenta", 3),
        (53, 16, "pink", 3),
    ]
    for fx, fy, kind, sz in front_blossoms:
        cv.line(fx - 2, 25, fx, fy + 2, g_mid)
        cv.set(fx - 2, fy + 4, g_hi)
        cv.set(fx + 1, fy + 4, g_lit)
        draw_cosmos_flower(cv, fx, fy, kind, sz)

    return cv


# ---------------------------------------------------------------------------
# 6. jp-j20-susuki-plumes (48x48, Class B silvery pampas grass clump)
# ---------------------------------------------------------------------------

def draw_qbezier(
    cv: Canvas,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    c: RGBA,
    steps: int = 28,
) -> list[tuple[int, int]]:
    pts: list[tuple[int, int]] = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = int(round(mt * mt * p0[0] + 2 * mt * t * p1[0] + t * t * p2[0]))
        y = int(round(mt * mt * p0[1] + 2 * mt * t * p1[1] + t * t * p2[1]))
        cv.set(x, y, c)
        if not pts or pts[-1] != (x, y):
            pts.append((x, y))
    return pts


def gen_susuki_plumes() -> Canvas:
    cv = Canvas(48, 48)
    draw_ground_shadow(cv, 25.0, 42.5, 16.5, 4.0, seed=606)

    # Solid dark foliage/tussock core at base so there are zero transparent holes above the roots!
    cv.ellipse(23.5, 41.0, 13.0, 3.4, R["soil"][1])
    cv.ellipse(23.5, 37.5, 9.5, 5.5, R["foliage"][0])
    cv.ellipse(23.5, 36.5, 8.0, 4.5, R["moss"][1])

    # Accent mossy rock on lower-left
    cv.ellipse(14.5, 41.0, 4.5, 2.8, R["stone"][2])
    cv.ellipse(14.0, 40.0, 3.5, 1.8, R["stone"][4])
    cv.set(13, 39, R["moss"][3])
    cv.set(15, 39, R["moss"][4])

    # Back layer arching dark olive/straw grass blades
    back_blades = [
        ((21, 41), (13, 27), (5, 31), R["moss"][1]),
        ((22, 41), (15, 23), (7, 25), R["straw"][1]),
        ((23, 41), (18, 22), (12, 19), R["moss"][2]),
        ((25, 41), (31, 23), (40, 26), R["moss"][1]),
        ((26, 41), (34, 27), (43, 32), R["straw"][1]),
        ((24, 41), (28, 22), (35, 20), R["moss"][2]),
    ]
    for p0, p1, p2, col in back_blades:
        draw_qbezier(cv, p0, p1, p2, col)
        draw_qbezier(cv, (p0[0], p0[1] - 1), (p1[0], p1[1] + 1), (p2[0], p2[1] + 1), R["foliage"][0])

    # Feathery silvery-cream susuki panicles with warm golden-tan rachis core + separated silky strands!
    plumes = [
        ((21, 39), (16, 18), (6, 13), -1),
        ((22, 39), (19, 13), (11, 5), -1),
        ((23, 39), (22, 12), (18, 3), -1),
        ((24, 39), (26, 11), (29, 4), 1),
        ((25, 39), (29, 14), (37, 7), 1),
        ((26, 39), (32, 19), (42, 14), 1),
        ((23, 39), (25, 19), (32, 14), 1),
        ((22, 39), (18, 22), (10, 19), -1),
    ]
    for idx, (p0, p1, p2, dsign) in enumerate(plumes):
        spine = draw_qbezier(cv, p0, p1, p2, R["straw"][2], steps=36)
        start_i = int(len(spine) * 0.46)
        for i in range(start_i, len(spine)):
            sx, sy = spine[i]
            prog = (i - start_i) / max(1, len(spine) - 1 - start_i)
            spread = int(round(3.2 * math.sin(prog * math.pi)))
            # Warm golden-tan rachis spine core
            cv.set(sx, sy, R["straw"][4] if i % 2 == 0 else R["cream"][3])
            # Sunlit top-edge silver-white silk crest
            cv.set(sx, sy - 1, R["cream"][6] if prog < 0.4 else R["white"][6])
            # Separated feathery lateral spikelet strands every 2 steps (airy, never clubby!)
            if (i + idx) % 2 == 0:
                for k in range(1, spread + 1):
                    fx = sx + dsign * k
                    fy = sy + ((k + 1) // 2)
                    if k == 1:
                        cv.set(fx, fy - 1, R["cream"][5])
                        cv.set(fx, fy, R["cream"][3])
                    elif k == 2:
                        cv.set(fx, fy, R["kinari"][4])
                    else:
                        cv.set(fx, fy, R["cream"][2])
            else:
                if spread >= 1:
                    cv.set(sx + dsign, sy, R["cream"][2])

    # Front layer bright golden-olive arching grass blades
    front_blades = [
        ((20, 42), (14, 30), (4, 36), R["moss"][3], R["straw"][4]),
        ((21, 42), (17, 27), (9, 30), R["moss"][4], R["straw"][5]),
        ((23, 42), (21, 28), (15, 32), R["straw"][3], R["straw"][4]),
        ((24, 42), (24, 29), (24, 23), R["moss"][3], R["straw"][4]),
        ((25, 42), (27, 28), (32, 33), R["moss"][3], R["straw"][4]),
        ((26, 42), (31, 28), (39, 32), R["moss"][4], R["straw"][4]),
        ((27, 42), (34, 31), (44, 37), R["straw"][2], R["straw"][3]),
        ((22, 43), (20, 35), (14, 40), R["straw"][3], R["cream"][4]),
        ((25, 43), (28, 35), (34, 40), R["moss"][3], R["straw"][3]),
    ]
    for p0, p1, p2, c_base, c_tip in front_blades:
        pts = draw_qbezier(cv, p0, p1, p2, c_base, steps=22)
        for x, y in pts[len(pts) // 2 :]:
            cv.set(x, y, c_tip)

    for x in range(18, 29):
        cv.set(x, 42, R["straw"][1] if x % 2 == 0 else R["moss"][1])
        cv.set(x, 43, R["soil"][0])

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j20-autumn-lantern (32x48, Class A stone tachi-doro + scarlet leaves)
# ---------------------------------------------------------------------------

def gen_autumn_lantern() -> Canvas:
    cv = Canvas(32, 48)
    st = R["stone"]

    draw_ground_shadow(cv, 17.5, 43.0, 11.5, 3.5, seed=707)

    # Wide hexagonal stone kiso pedestal (y=36..44, Class A 5px 3/4 top!)
    for y in range(36, 41):
        inset = abs(y - 38)
        x0, x1 = 6 + inset, 25 - inset
        cv.hline(x0, x1, y, st[4] if y <= 38 else st[5])
        cv.set(x0, y, st[1])
        cv.set(x1, y, st[0])
    cv.rect(7, 41, 24, 43, st[2])
    cv.rect(8, 41, 15, 42, st[3])
    cv.hline(7, 24, 44, st[0])

    # Moss & vivid fallen scarlet maple leaves on pedestal & ground
    cv.rect(7, 39, 10, 41, R["moss"][2])
    cv.set(8, 39, R["moss"][4])
    stamp_maple_leaf(cv, 21, 39, (R["maple"][1], R["red"][3], R["red"][4]), 0)
    stamp_maple_leaf(cv, 9, 43, (R["red"][2], R["red"][4], R["orange"][4]), 1)
    stamp_maple_leaf(cv, 24, 42, (R["maple"][2], R["red"][3], R["orange"][4]), 2)

    # Cylindrical column shaft (sao, x=11..19, y=28..38)
    for y in range(28, 39):
        cv.set(11, y, st[0])
        cv.set(12, y, st[4])
        cv.set(13, y, st[5])
        cv.set(14, y, st[4])
        cv.set(15, y, st[3])
        cv.set(16, y, st[3])
        cv.set(17, y, st[2])
        cv.set(18, y, st[1])
        cv.set(19, y, st[0])
    cv.hline(12, 18, 33, st[4])
    cv.hline(12, 18, 34, st[1])
    cv.set(17, 36, R["moss"][2])
    cv.set(16, 37, R["moss"][3])
    cv.hline(12, 18, 39, st[1])

    # Middle platform (chudai, y=24..28, x=8..23)
    cv.hline(8, 23, 24, st[1])
    cv.hline(8, 23, 25, st[5])
    cv.set(7, 25, st[1])
    cv.set(24, 25, st[0])
    cv.hline(8, 23, 26, st[3])
    cv.hline(9, 22, 27, st[2])
    cv.hline(10, 21, 28, st[0])

    # Firebox chamber (hibukuro, y=16..24, x=10..21)
    cv.rect(10, 16, 21, 24, st[3])
    cv.vline(9, 16, 24, st[0])
    cv.vline(22, 16, 24, st[0])
    cv.vline(10, 16, 24, st[4])
    cv.vline(21, 16, 24, st[1])
    cv.rect(12, 18, 19, 23, st[1])
    cv.rect(13, 18, 18, 22, R["orange"][3])
    cv.rect(14, 19, 17, 21, R["yellow"][4])
    cv.set(15, 20, R["yellow"][5])
    cv.vline(15, 18, 22, st[2])

    # Broad 3/4 hexagonal umbrella roof (kasa, y=6..16, width x=3..28)
    for y in range(6, 15):
        t = (y - 6) / 8.0
        half = int(round(3 + t * 10.0))
        x0, x1 = 15 - half, 16 + half
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                cv.set(x, y, st[0])
            elif x < 15:
                cv.set(x, y, st[5] if (x + y) % 4 != 0 else st[4])
            elif x == 15 or x == 16:
                cv.set(x, y, st[6] if x == 15 else st[4])
            else:
                cv.set(x, y, st[3] if x < x1 - 2 else st[2])

    # Carved hexagonal facet ribs radiating from apex
    cv.line(14, 7, 8, 14, st[4])
    cv.line(17, 7, 23, 14, st[2])

    # Upturned warabi-te corner scrolls + front eave rim
    cv.rect(3, 13, 4, 15, st[4])
    cv.set(2, 13, st[1])
    cv.rect(27, 13, 28, 15, st[2])
    cv.set(29, 13, st[0])
    cv.hline(4, 27, 15, st[5])
    cv.hline(17, 27, 15, st[3])
    cv.hline(5, 26, 16, st[0])

    # Moss & rich scarlet fallen momiji leaves resting clearly on the sloped stone roof!
    cv.set(8, 12, R["moss"][3])
    cv.set(9, 13, R["moss"][2])
    cv.set(7, 13, R["moss"][4])
    stamp_maple_leaf(cv, 19, 10, (R["maple"][1], R["red"][3], R["red"][4]), 0)
    stamp_maple_leaf(cv, 22, 12, (R["red"][2], R["red"][4], R["orange"][4]), 1)
    stamp_maple_leaf(cv, 12, 12, (R["red"][1], R["red"][3], R["orange"][4]), 0)

    # Top lotus-bud finial (hoju, y=2..6)
    cv.rect(14, 5, 17, 6, st[2])
    cv.rect(14, 3, 17, 4, st[4])
    cv.set(14, 3, st[6])
    cv.hline(15, 16, 2, st[5])
    cv.set(13, 4, st[1])
    cv.set(18, 4, st[0])

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j20-ginkgo-bench (64x32, Class A dark-wood park bench + golden ginkgo)
# ---------------------------------------------------------------------------

def gen_ginkgo_bench() -> Canvas:
    cv = Canvas(64, 32)
    draw_ground_shadow(cv, 33.0, 27.0, 26.5, 3.8, seed=808)

    # Park flagstones & golden ginkgo leaf carpet around feet
    for sx, sy, sw in [(6, 26, 8), (16, 27, 10), (29, 26, 9), (41, 27, 10), (52, 25, 7)]:
        cv.rect(sx, sy, sx + sw, sy + 2, R["pavement"][2])
        cv.hline(sx, sx + sw - 1, sy, R["pavement"][3])

    ground_leaves = [
        (5, 27, 0), (9, 29, 1), (14, 28, 2), (19, 29, 0), (24, 27, 1),
        (35, 28, 0), (40, 29, 2), (46, 27, 1), (51, 29, 0), (56, 27, 1), (59, 26, 2),
    ]
    for lx, ly, v in ground_leaves:
        tones = (
            (R["yellow"][2], R["yellow"][4], R["yellow"][5])
            if (lx + ly) % 2 == 0
            else (R["orange"][2], R["yellow"][3], R["yellow"][4])
        )
        stamp_ginkgo_leaf(cv, lx, ly, tones, v)

    iron = R["kuro"]
    dw = R["darkwood"]
    wd = R["wood"]

    # Back cast-iron posts & back legs (recessed inward/upward for 3/4 depth)
    for bx in (9, 31, 52):
        cv.rect(bx, 4, bx + 2, 24, iron[0])
        cv.vline(bx + 1, 4, 23, iron[2])

    # Dark-wood park bench backrest (3 horizontal slats, y=4..12, x=9..54)
    for sy in (4, 7, 10):
        cv.hline(9, 54, sy, dw[1])
        cv.hline(9, 54, sy + 1, wd[4])
        cv.hline(9, 54, sy + 2, dw[3])
        for gx in range(13, 52, 7):
            cv.set(gx, sy + 1, wd[5])
            cv.set(gx + 3, sy + 2, dw[2])

    for sx in (10, 31, 52):
        cv.vline(sx, 4, 13, iron[1])
        cv.vline(sx + 1, 4, 13, iron[3])

    # Class A 3/4 horizontal seat plane stepping forward from x=8..55 (back) to x=6..57 (front)!
    cv.hline(8, 55, 13, dw[1])
    cv.hline(8, 55, 14, wd[4])
    cv.hline(8, 55, 15, wd[3])
    cv.hline(7, 56, 16, wd[5])
    cv.hline(7, 56, 17, wd[3])
    cv.hline(7, 56, 18, wd[5])
    cv.hline(7, 56, 19, R["cedar"][4])     # crisp 1px front edge highlight
    cv.hline(7, 56, 20, dw[2])
    cv.hline(7, 56, 21, dw[0])

    # 3/4 Cast-iron armrests stepping forward from back post (y=9) to front leg (y=12..27)
    # Left armrest: back post at x=8..9, forward bar stepping to x=6..8
    cv.line(9, 9, 6, 12, iron[4], thick=2)
    cv.line(8, 10, 6, 13, iron[1], thick=1)
    cv.rect(6, 12, 8, 27, iron[1])
    cv.vline(5, 12, 27, iron[0])
    cv.vline(6, 12, 27, iron[3])
    cv.vline(8, 13, 27, iron[0])
    cv.hline(5, 9, 27, iron[2])
    cv.hline(5, 9, 28, iron[0])

    # Right armrest: back post at x=53..54, forward bar stepping to x=55..57
    cv.line(53, 9, 56, 12, iron[4], thick=2)
    cv.line(54, 10, 56, 13, iron[1], thick=1)
    cv.rect(55, 12, 57, 27, iron[1])
    cv.vline(54, 13, 27, iron[0])
    cv.vline(55, 12, 27, iron[3])
    cv.vline(58, 12, 27, iron[0])
    cv.hline(54, 58, 27, iron[2])
    cv.hline(54, 58, 28, iron[0])

    # Center front leg under seat (x=31..32, y=21..27)
    cv.rect(31, 21, 32, 27, iron[1])
    cv.vline(31, 21, 27, iron[3])
    cv.hline(30, 33, 27, iron[0])

    # Golden ginkgo fan leaves drifted naturally across bench seat & backrest!
    seat_leaves = [
        (11, 15, 0), (14, 17, 1), (18, 16, 2),
        (26, 18, 0), (37, 15, 1), (42, 17, 0),
        (46, 16, 2), (49, 18, 0), (52, 15, 1),
    ]
    for lx, ly, v in seat_leaves:
        stamp_ginkgo_leaf(cv, lx, ly, (R["yellow"][2], R["yellow"][4], R["yellow"][5]), v)
    stamp_ginkgo_leaf(cv, 47, 5, (R["yellow"][2], R["yellow"][4], R["yellow"][5]), 0)
    stamp_ginkgo_leaf(cv, 50, 8, (R["orange"][3], R["yellow"][4], R["yellow"][5]), 1)
    stamp_ginkgo_leaf(cv, 15, 5, (R["yellow"][3], R["yellow"][4], R["yellow"][5]), 1)

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j20-autumn-maple-arch (64x48, Class A walkthrough arch — CLEAR CENTER!)
# ---------------------------------------------------------------------------

def gen_autumn_maple_arch() -> Canvas:
    cv = Canvas(64, 48)
    st = R["stone"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]

    # Left and right pier ground shadows ONLY — center passage stays 100% open!
    draw_ground_shadow(cv, 11.5, 44.0, 8.0, 3.0, seed=901)
    draw_ground_shadow(cv, 52.5, 44.0, 8.0, 3.0, seed=902)

    for x_back, x_front in ((6, 12), (47, 53)):
        # Back stone plinth (higher for 3/4 depth)
        cv.rect(x_back - 1, 38, x_back + 4, 39, st[4])
        cv.rect(x_back - 1, 40, x_back + 4, 42, st[2])
        cv.hline(x_back - 1, x_back + 4, 42, st[0])
        for y in range(15, 40):
            cv.set(x_back, y, dw[0])
            cv.set(x_back + 1, y, wd[3])
            cv.set(x_back + 2, y, wd[2])
            cv.set(x_back + 3, y, dw[1])

        # 3/4 trellis horizontal rungs connecting back post to front post
        for ry in (21, 27, 33):
            cv.hline(x_back + 2, x_front + 1, ry, cd[4])
            cv.hline(x_back + 2, x_front + 1, ry + 1, wd[2])
            cv.hline(x_back + 2, x_front + 1, ry + 2, dw[0])

        # Front carved granite plinth (3/4 top surface + front face)
        cv.rect(x_front - 1, 40, x_front + 4, 42, st[5])
        cv.hline(x_front - 1, x_front + 4, 40, st[2])
        cv.vline(x_front - 2, 40, 45, st[0])
        cv.vline(x_front + 5, 40, 45, st[0])
        cv.rect(x_front - 1, 43, x_front + 4, 45, st[2])
        cv.hline(x_front - 1, x_front + 3, 43, st[3])
        cv.hline(x_front - 2, x_front + 5, 46, st[0])
        cv.set(x_front, 42, R["moss"][3])
        cv.set(x_front + 1, 43, R["moss"][2])

        for y in range(15, 42):
            cv.set(x_front - 1, y, dw[0])
            cv.set(x_front, y, cd[4])
            cv.set(x_front + 1, y, wd[4])
            cv.set(x_front + 2, y, wd[2])
            cv.set(x_front + 3, y, dw[0])

    stamp_maple_leaf(cv, 4, 44, (R["red"][2], R["red"][4], R["orange"][4]), 0)
    stamp_maple_leaf(cv, 16, 45, (R["maple"][2], R["red"][3], R["orange"][4]), 1)
    stamp_maple_leaf(cv, 46, 45, (R["orange"][2], R["orange"][4], R["yellow"][4]), 2)
    stamp_maple_leaf(cv, 59, 44, (R["maple"][2], R["red"][4], R["red"][5]), 0)

    # Curved upper timber corner braces
    for step in range(5):
        cv.rect(16 + step, 16, 16 + step, 20 - step, wd[2])
        cv.set(16 + step, 16, cd[3])
        cv.set(16 + step, 21 - step, dw[0])
        cv.rect(47 - step, 16, 47 - step, 20 - step, wd[2])
        cv.set(47 - step, 16, cd[3])
        cv.set(47 - step, 21 - step, dw[0])

    # Overhead 3/4 pergola tie-beam, cross-rafters, and front arched lintel
    cv.rect(4, 8, 59, 11, wd[3])
    cv.hline(4, 59, 8, cd[4])
    for rx in range(7, 58, 6):
        cv.rect(rx, 7, rx + 2, 15, cd[3])
        cv.vline(rx, 7, 15, cd[5])
        cv.vline(rx + 2, 7, 15, dw[1])

    for x in range(3, 61):
        arch_lift = int(round(2.0 * math.sin(((x - 3) / 57.0) * math.pi)))
        y_top = 11 - arch_lift
        cv.set(x, y_top - 1, dw[0])
        cv.set(x, y_top, cd[5])
        cv.set(x, y_top + 1, cd[4])
        cv.set(x, y_top + 2, wd[4])
        cv.set(x, y_top + 3, wd[3])
        cv.set(x, y_top + 4, wd[1])
        cv.set(x, y_top + 5, dw[0])

    # Lush blazing crimson, scarlet, and amber momiji crown boughs
    pal_deep = (R["maple"][0], R["maple"][1], R["maple"][2], R["red"][2], R["red"][3], R["red"][4])
    pal_scarlet = (R["maple"][0], R["red"][1], R["red"][2], R["red"][3], R["red"][4], R["orange"][4])
    pal_amber = (R["red"][0], R["orange"][1], R["orange"][2], R["orange"][3], R["orange"][4], R["orange"][5])

    paint_momiji_bough(cv, 7, 21, 5, 6, pal_scarlet, seed=91, light_bias=0.14)
    paint_momiji_bough(cv, 56, 21, 5, 6, pal_deep, seed=92, light_bias=-0.10)
    paint_momiji_bough(cv, 11, 10, 8, 6, pal_amber, seed=93, light_bias=0.18)
    paint_momiji_bough(cv, 52, 10, 8, 6, pal_deep, seed=94, light_bias=-0.06)
    paint_momiji_bough(cv, 22, 6, 8, 5, pal_scarlet, seed=95, light_bias=0.18)
    paint_momiji_bough(cv, 42, 6, 8, 5, pal_scarlet, seed=96, light_bias=0.06)
    paint_momiji_bough(cv, 32, 5, 8, 5, pal_amber, seed=97, light_bias=0.20)

    # Re-expose central timber arch lintel underside so wood structure reads unmistakably
    for x in range(25, 40):
        arch_lift = int(round(2.0 * math.sin(((x - 3) / 57.0) * math.pi)))
        y_lintel = 11 - arch_lift
        cv.set(x, y_lintel + 2, wd[4])
        cv.set(x, y_lintel + 3, wd[2])
        cv.set(x, y_lintel + 4, dw[0])

    # Strictly enforce open walkthrough center passage (x=18..45, y=16..47)
    cv.clear_rect(18, 16, 45, 47)
    # Delicate hanging crimson maple leaf tips at upper inner corners only (y=15..17)
    stamp_maple_leaf(cv, 19, 15, (R["maple"][1], R["red"][3], R["red"][4]), 0)
    stamp_maple_leaf(cv, 44, 15, (R["maple"][1], R["red"][2], R["red"][4]), 1)

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j20-autumn-leaf-dc (64x32, Class C flat walkable fallen-leaf carpet)
# ---------------------------------------------------------------------------

def gen_autumn_leaf_dc() -> Canvas:
    cv = Canvas(64, 32)
    rng = random.Random(1010)

    drift_blobs = [
        (17.0, 16.0, 13.5, 9.5),
        (32.0, 15.5, 16.0, 11.0),
        (47.0, 17.0, 13.5, 9.5),
        (25.0, 20.0, 12.0, 7.5),
        (40.0, 12.0, 11.0, 7.0),
    ]

    # Coherent 2x2-clustered russet/crimson leaf-bed underlayer (avoids noisy 1px speckle!)
    for y in range(3, 29):
        for x in range(3, 61):
            d = min(((x - bx) / rx) ** 2 + ((y - by) / ry) ** 2 for bx, by, rx, ry in drift_blobs)
            wobble = 0.14 * math.sin(x * 0.45 + y * 0.7) + 0.10 * math.cos(x * 0.8 - y * 0.5)
            if d <= 0.74 + wobble:
                cell = ((x // 2) * 3 + (y // 2) * 5) % 4
                if cell == 0:
                    cv.set(x, y, R["maple"][2])
                elif cell == 1:
                    cv.set(x, y, R["red"][2])
                elif cell == 2:
                    cv.set(x, y, R["orange"][1])
                else:
                    cv.set(x, y, R["cha"][3])

    # Two flat park flagstone glimpses peeking smoothly underneath the leaf drift
    for cx, cy, rx, ry in [(23.0, 16.0, 4.4, 2.5), (42.0, 18.0, 4.6, 2.6)]:
        for y in range(int(cy - 3), int(cy + 4)):
            for x in range(int(cx - 5), int(cx + 6)):
                if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    cv.set(x, y, R["flagstone"][3] if ((x // 2 + y // 2) % 2 == 0) else R["flagstone"][4])

    maple_sets = [
        (R["maple"][1], R["maple"][3], R["red"][3]),
        (R["maple"][2], R["red"][3], R["red"][4]),
        (R["red"][2], R["red"][4], R["orange"][4]),
        (R["orange"][1], R["orange"][3], R["orange"][4]),
    ]
    ginkgo_sets = [
        (R["yellow"][1], R["yellow"][3], R["yellow"][4]),
        (R["yellow"][2], R["yellow"][4], R["yellow"][5]),
        (R["orange"][2], R["yellow"][3], R["yellow"][4]),
    ]

    # Well-spaced overlapping leaf stamps on a jittered grid so each star/fan leaf shape reads crisply!
    coords: list[tuple[int, int]] = []
    for gy in range(4, 27, 3):
        for gx in range(5, 59, 4):
            lx = gx + rng.randint(-1, 1)
            ly = gy + rng.randint(-1, 1)
            d = min(((lx - bx) / rx) ** 2 + ((ly - by) / ry) ** 2 for bx, by, rx, ry in drift_blobs)
            if d <= 0.98:
                coords.append((lx, ly))
    rng.shuffle(coords)

    for lx, ly in coords:
        # Sweeping golden ginkgo wind-band across lower-right & upper-right, crimson momiji across left & center
        ginkgo_prob = 0.68 if (lx * 0.35 + ly) > 26 or (lx > 36 and ly < 15) else 0.25
        if rng.random() < ginkgo_prob:
            tones = ginkgo_sets[rng.randrange(len(ginkgo_sets))]
            stamp_ginkgo_leaf(cv, lx, ly, tones, rng.randint(0, 2))
        else:
            tones = maple_sets[rng.randrange(len(maple_sets))]
            stamp_maple_leaf(cv, lx, ly, tones, rng.randint(0, 3))

    # Stray wind-blown satellite leaves around the perimeter for natural walkable decal feathering
    satellites = [
        (4, 11, True, 0), (6, 23, False, 1), (11, 5, False, 2), (16, 27, True, 0),
        (29, 3, False, 1), (36, 28, True, 1), (49, 5, True, 0), (57, 10, False, 2),
        (59, 22, True, 1), (53, 27, False, 0),
    ]
    for sx, sy, is_ginkgo, v in satellites:
        if is_ginkgo:
            stamp_ginkgo_leaf(cv, sx, sy, ginkgo_sets[1], v)
        else:
            stamp_maple_leaf(cv, sx, sy, maple_sets[1], v)

    return cv


# ---------------------------------------------------------------------------
# Batch driver + 4x nearest-neighbor + 1x inset QA sheet
# ---------------------------------------------------------------------------

ITEMS = [
    ("jp-j20-momiji-tree-rd", 48, 64, gen_momiji_tree_rd),
    ("jp-j20-ginkgo-tree-gd", 48, 64, gen_ginkgo_tree_gd),
    ("jp-j20-momiji-sapling", 32, 48, gen_momiji_sapling),
    ("jp-j20-autumn-rail-v", 64, 32, gen_autumn_rail_v),
    ("jp-j20-cosmos-bed-pk", 64, 32, gen_cosmos_bed_pk),
    ("jp-j20-susuki-plumes", 48, 48, gen_susuki_plumes),
    ("jp-j20-autumn-lantern", 32, 48, gen_autumn_lantern),
    ("jp-j20-ginkgo-bench", 64, 32, gen_ginkgo_bench),
    ("jp-j20-autumn-maple-arch", 64, 48, gen_autumn_maple_arch),
    ("jp-j20-autumn-leaf-dc", 64, 32, gen_autumn_leaf_dc),
]


def build_preview_4x(written_paths: Sequence[Path]) -> Path:
    """Render crisp 4x nearest-neighbor + 1x inset QA sheet at preview_4x.png."""
    cols = 5
    rows = (len(written_paths) + cols - 1) // cols
    cell_w, cell_h = 300, 320
    header_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, header_h + rows * cell_h), (24, 27, 36, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "J20 j20_b06 - Autumn Momiji, Golden Ginkgo, Cosmos, Susuki & Maple Arch (4x + 1x inset QA)",
        fill=(238, 242, 248, 255),
    )

    for idx, sp in enumerate(written_paths):
        c, r = idx % cols, idx // cols
        x0 = c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle(
            [x0 + 6, y0 + 6, x0 + cell_w - 6, y0 + cell_h - 6],
            fill=(38, 43, 56, 255),
            outline=(72, 82, 102, 255),
        )
        sx0, sy0, sx1, sy1 = x0 + 12, y0 + 28, x0 + cell_w - 12, y0 + cell_h - 12
        for cy in range(sy0, sy1, 16):
            for cx in range(sx0, sx1, 16):
                chk = (46, 52, 66, 255) if ((cx // 16 + cy // 16) % 2 == 0) else (36, 41, 53, 255)
                draw.rectangle([cx, cy, min(cx + 15, sx1), min(cy + 15, sy1)], fill=chk)

        im = Image.open(sp).convert("RGBA")
        w, h = im.size
        draw.text((x0 + 12, y0 + 10), f"{idx + 1}. {sp.stem} ({w}x{h})", fill=(230, 236, 245, 255))

        im4 = im.resize((w * 4, h * 4), Image.NEAREST)
        px = x0 + (cell_w - im4.width) // 2
        py = sy0 + ((sy1 - sy0) - im4.height) // 2
        sheet.alpha_composite(im4, (px, py))

        ix1 = sx1 - 6
        iy0 = sy0 + 6
        ix0 = ix1 - w - 8
        iy1 = iy0 + h + 8
        draw.rectangle([ix0, iy0, ix1, iy1], fill=(28, 32, 42, 255), outline=(96, 108, 132, 255))
        sheet.alpha_composite(im, (ix0 + 4, iy0 + 4))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[Path] = []
    for item_id, exp_w, exp_h, fn in ITEMS:
        cv = fn()
        assert (cv.w, cv.h) == (exp_w, exp_h), f"{item_id}: expected {exp_w}x{exp_h}, got {cv.w}x{cv.h}"
        out_path = PIECES_DIR / f"{item_id}.png"
        cv.save(out_path)
        written.append(out_path)
        print(f"Generated {out_path.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")
    prev = build_preview_4x(written)
    print(f"Wrote 4x+1x preview -> {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
