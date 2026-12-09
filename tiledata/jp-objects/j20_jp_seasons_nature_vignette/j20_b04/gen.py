#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J20 batch j20_b04.

Theme: Summer Arashiyama Bamboo Grove, Sunflowers, Morning Glories,
       Furin Wind-Chime Arch & Watermelon Tub (10 sprites).
Locked palette: harness/object-gen-v2/palettes/fable-city.json
Binary alpha only (0 or 255), zero #000000 pixels.
"""
from __future__ import annotations

import json
import math
import random
from pathlib import Path
from typing import Sequence

import numpy as np
from PIL import Image, ImageDraw

BATCH_DIR = Path(__file__).resolve().parent
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PIECES_DIR = BATCH_DIR / "pieces"
PREVIEW_PATH = BATCH_DIR / "preview_4x.png"

RGBA = tuple[int, int, int, int]
TRANSPARENT: RGBA = (0, 0, 0, 0)


def load_ramps(path: Path) -> dict[str, list[RGBA]]:
    data = json.loads(path.read_text(encoding="utf-8"))
    ramps: dict[str, list[RGBA]] = {}
    for name, hexes in data["ramps"].items():
        cols: list[RGBA] = []
        for h in hexes:
            s = h.lstrip("#")
            r, g, b = int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16)
            assert (r, g, b) != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append((r, g, b, 255))
        ramps[name] = cols
    return ramps


P = load_ramps(PALETTE_PATH)


class Canvas:
    """Exact-pixel RGBA canvas locked to palette colors and binary alpha."""

    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x] = c

    def get(self, x: int, y: int) -> RGBA:
        if 0 <= x < self.w and 0 <= y < self.h:
            r, g, b, a = self.buf[y, x]
            return int(r), int(g), int(b), int(a)
        return TRANSPARENT

    def is_empty(self, x: int, y: int) -> bool:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3]) == 0
        return False

    def px_if_empty(self, x: int, y: int, c: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.buf[y, x] = c

    def hline(self, x0: int, x1: int, y: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y0: int, y1: int, c: RGBA) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, c)

    def rect(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, c)

    def line(self, x0: int, y0: int, x1: int, y1: int, c: RGBA) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, c)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, c: RGBA) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, c)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared organic & botanical helpers
# ---------------------------------------------------------------------------

def prune_isolated_pixels(cv: Canvas) -> None:
    """Remove any single 1px detached outlier pixel with zero 4-neighbors."""
    to_clear: list[tuple[int, int]] = []
    for y in range(cv.h):
        for x in range(cv.w):
            if cv.buf[y, x, 3] != 0:
                n4 = 0
                for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < cv.w and 0 <= ny < cv.h and cv.buf[ny, nx, 3] != 0:
                        n4 += 1
                if n4 == 0:
                    to_clear.append((x, y))
    for x, y in to_clear:
        cv.buf[y, x] = TRANSPARENT


def draw_bamboo_leaf(
    cv: Canvas,
    x: int,
    y: int,
    dx: int,
    dy: int,
    length: int,
    c_base: RGBA,
    c_tip: RGBA,
    c_dark: RGBA | None = None,
) -> None:
    """Draw a connected lance-shaped bamboo leaf spray blade (4-connected)."""
    prev_x, prev_y = x, y
    for i in range(length):
        t = i / max(1, length - 1)
        px = round(x + dx * t)
        py = round(y + dy * t)
        col = c_tip if t > 0.55 else (c_dark if (c_dark and i == 0) else c_base)
        # Ensure 4-connectivity from previous pixel so no isolated diagonal confetti forms
        if i > 0 and abs(px - prev_x) == 1 and abs(py - prev_y) == 1:
            cv.px(px, prev_y, c_base)
        cv.px(px, py, col)
        if 0.2 <= t <= 0.65 and length >= 4:
            if abs(dx) >= abs(dy):
                cv.px(px, py + 1, c_dark if c_dark else c_base)
            else:
                cv.px(px + 1, py, c_dark if c_dark else c_base)
        prev_x, prev_y = px, py


def draw_bamboo_sprayCluster(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    rng: random.Random,
    *,
    tone_shift: int = 0,
) -> None:
    """Multi-layered feathery bamboo leaf cluster (NOT a smooth circle)."""
    fol = P["foliage"]
    grn = P["green"]
    # Deep interior pocket blades
    for _ in range(18):
        ang = rng.uniform(0, math.tau)
        dist = rng.uniform(0.0, 0.72)
        bx = round(cx + math.cos(ang) * rx * dist)
        by = round(cy + math.sin(ang) * ry * dist)
        ldx = round(math.cos(ang) * rng.uniform(2.5, 4.5))
        ldy = round(math.sin(ang) * rng.uniform(1.8, 3.8)) + 1
        draw_bamboo_leaf(cv, bx, by, ldx, ldy, 4, fol[1], fol[2], fol[0])

    # Midtone fanning blades (radiating outward & drooping slightly at tips)
    n_mid = max(20, int(rx * ry * 0.45))
    for i in range(n_mid):
        ang = (i / n_mid) * math.tau + rng.uniform(-0.18, 0.18)
        dist = rng.uniform(0.18, 0.88)
        bx = round(cx + math.cos(ang) * rx * dist)
        by = round(cy + math.sin(ang) * ry * dist)
        # Top-left light bias
        lit = -math.cos(ang) * 0.55 - math.sin(ang) * 0.65
        ldx = round(math.cos(ang) * rng.uniform(3.0, 5.2))
        ldy = round(math.sin(ang) * rng.uniform(2.0, 4.2)) + (1 if math.sin(ang) > -0.2 else 0)
        if lit + tone_shift * 0.35 > 0.35:
            draw_bamboo_leaf(cv, bx, by, ldx, ldy, 5, fol[4], fol[5], grn[2])
        elif lit + tone_shift * 0.35 > -0.15:
            draw_bamboo_leaf(cv, bx, by, ldx, ldy, 4, grn[3], fol[4], fol[2])
        else:
            draw_bamboo_leaf(cv, bx, by, ldx, ldy, 4, fol[2], grn[2], fol[1])

    # Sunlit top-left feathery crown highlights
    if tone_shift >= 0:
        for _ in range(11):
            ang = rng.uniform(math.pi * 0.88, math.pi * 1.72)
            dist = rng.uniform(0.2, 0.78)
            bx = round(cx + math.cos(ang) * rx * dist)
            by = round(cy + math.sin(ang) * ry * dist)
            ldx = round(math.cos(ang) * rng.uniform(2.5, 4.2))
            ldy = round(math.sin(ang) * rng.uniform(1.8, 3.2))
            tip = fol[6] if tone_shift > 0 else fol[5]
            draw_bamboo_leaf(cv, bx, by, ldx, ldy, 4, fol[5], tip, fol[4])


def draw_bamboo_culm(
    cv: Canvas,
    x_base: float,
    y_top: int,
    y_bot: int,
    width: int,
    lean_top: float,
    *,
    back: bool = False,
    node_step: int = 7,
    node_phase: int = 2,
) -> None:
    """Draw a segmented cylindrical Japanese bamboo culm with node rings."""
    fol = P["foliage"]
    grn = P["green"]
    mos = P["moss"]
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span  # 0 at top, 1 at bottom
        xc = round(x_base + lean_top * (1.0 - t))
        is_node_dark = ((y + node_phase) % node_step == 0)
        is_node_lip = ((y + node_phase) % node_step == 1)
        if back:
            # Shaded background culm
            for dx in range(width):
                px = xc + dx
                if is_node_dark:
                    col = fol[0]
                elif is_node_lip:
                    col = grn[2] if dx == 0 else fol[2]
                else:
                    col = grn[2] if dx == 0 else (fol[2] if dx < width - 1 else fol[1])
                cv.px(px, y, col)
        else:
            # Foreground sunlit emerald culm
            for dx in range(width):
                px = xc + dx
                if is_node_dark:
                    col = fol[1] if dx == 0 else fol[0]
                elif is_node_lip:
                    if dx == 0:
                        col = fol[6] if width >= 4 else fol[5]
                    elif dx == 1:
                        col = mos[4]
                    else:
                        col = fol[3]
                else:
                    if width >= 4:
                        cols = [fol[5], grn[3], fol[3], fol[1]]
                        col = cols[min(dx, 3)]
                    elif width == 3:
                        cols = [fol[5], grn[3], fol[1]]
                        col = cols[dx]
                    else:
                        cols = [grn[4], fol[2]]
                        col = cols[min(dx, 1)]
                cv.px(px, y, col)
            # Subtle protruding node spurs at fushi joints
            if is_node_lip and y_top + 3 < y < y_bot - 3:
                cv.px(xc - 1, y, fol[3])
                cv.px(xc + width, y, fol[1])


# ---------------------------------------------------------------------------
# 1. jp-j20-bamboo-grove-t (48x64, Class B, tree-boulevard)
# ---------------------------------------------------------------------------

def gen_bamboo_grove_t() -> Canvas:
    cv = Canvas(48, 64)
    rng = random.Random(200401)
    fol, grn, mos, soil, kuro, straw, wood = (
        P["foliage"], P["green"], P["moss"], P["soil"], P["kuro"], P["straw"], P["wood"]
    )

    # 2-tier opaque ground shadow + mossy forest floor mound (y=51..62)
    cv.ellipse_fill(26, 58, 19, 4.3, kuro[1])
    cv.ellipse_fill(25, 57, 16, 3.6, fol[0])
    cv.ellipse_fill(23, 56, 15, 3.3, fol[1])
    cv.ellipse_fill(22, 55, 13, 2.7, mos[1])
    # Jagged pixel-art shadow & moss edge (no smooth anti-aliased ellipse look)
    for x in range(8, 41):
        if (x * 7) % 3 == 0:
            cv.px(x, 54, mos[2])
        if (x * 5) % 4 == 0:
            cv.px(x + 2, 61, kuro[1])
    for mx, my, mc in [
        (11, 55, mos[3]), (12, 55, mos[4]), (15, 56, fol[3]), (19, 55, mos[3]),
        (23, 56, mos[2]), (28, 55, mos[3]), (31, 56, fol[2]), (34, 57, mos[1]),
        (14, 58, soil[1]), (21, 58, soil[2]), (26, 58, soil[1]),
    ]:
        cv.px(mx, my, mc)

    # Back canopy dark depth mass so light filters through bamboo grove
    draw_bamboo_sprayCluster(cv, 24, 21, 16, 12, rng, tone_shift=-1)
    draw_bamboo_sprayCluster(cv, 14, 26, 10, 8, rng, tone_shift=-1)
    draw_bamboo_sprayCluster(cv, 35, 25, 10, 8, rng, tone_shift=-1)

    # Background darker bamboo culms (depth tier)
    draw_bamboo_culm(cv, 12, 22, 55, 2, -1.5, back=True, node_step=6, node_phase=1)
    draw_bamboo_culm(cv, 19, 18, 56, 3, -0.5, back=True, node_step=7, node_phase=3)
    draw_bamboo_culm(cv, 26, 17, 56, 3, 0.5, back=True, node_step=7, node_phase=0)
    draw_bamboo_culm(cv, 34, 23, 55, 2, 1.8, back=True, node_step=6, node_phase=4)

    # Foreground emerald Arashiyama culms (5 distinct segmented stalks)
    draw_bamboo_culm(cv, 9, 25, 56, 3, -2.0, back=False, node_step=7, node_phase=2)
    draw_bamboo_culm(cv, 15, 19, 58, 3, -1.0, back=False, node_step=7, node_phase=5)
    draw_bamboo_culm(cv, 22, 15, 59, 4, 0.0, back=False, node_step=8, node_phase=1)
    draw_bamboo_culm(cv, 29, 19, 58, 3, 1.0, back=False, node_step=7, node_phase=4)
    draw_bamboo_culm(cv, 35, 26, 56, 3, 2.0, back=False, node_step=6, node_phase=2)

    # Two cute conical bamboo shoots (takenoko) at base
    for sx, sy in [(13, 54), (33, 55)]:
        cv.vline(sx, sy, sy + 4, wood[2])
        cv.vline(sx + 1, sy - 1, sy + 4, straw[3])
        cv.vline(sx + 2, sy + 1, sy + 4, wood[1])
        cv.px(sx + 1, sy - 2, fol[4])
        cv.px(sx, sy + 2, straw[4])

    # Multi-clustered feathery sunlit Arashiyama canopy (7 distinct layered sprays)
    clusters = [
        (36, 27, 9, 7, -1),
        (11, 26, 9, 7, 0),
        (25, 28, 10, 6, 0),
        (34, 17, 10, 8, 0),
        (14, 16, 10, 8, 1),
        (24, 19, 10, 7, 0),
        (23, 10, 11, 7, 1),
    ]
    for cx, cy, rx, ry, ts in clusters:
        draw_bamboo_sprayCluster(cv, cx, cy, rx, ry, rng, tone_shift=ts)

    # Re-expose small glimpses of segmented culm nodes mid-canopy for unmistakable bamboo read
    for y in range(25, 34):
        is_lip = (y + 1) % 8 == 1
        cv.px(22, y, fol[6] if is_lip else fol[5])
        cv.px(23, y, mos[4] if is_lip else grn[3])
        cv.px(24, y, fol[2])
    for y in range(28, 35):
        cv.px(15, y, fol[5])
        cv.px(16, y, grn[3])
        cv.px(30, y, grn[3])
        cv.px(31, y, fol[2])

    # Fallen slender green bamboo leaves on base shadow
    for lx, ly, c in [(10, 59, fol[4]), (18, 60, grn[3]), (29, 60, fol[4]), (37, 58, mos[3])]:
        cv.px(lx, ly, c)
        cv.px(lx + 1, ly, c)

    prune_isolated_pixels(cv)
    return cv


# ---------------------------------------------------------------------------
# 2. jp-j20-bamboo-clump-s (32x48, Class B, tree-sidewalk)
# ---------------------------------------------------------------------------

def gen_bamboo_clump_s() -> Canvas:
    cv = Canvas(32, 48)
    rng = random.Random(200402)
    fol, grn, mos, stone, kuro, straw, wood = (
        P["foliage"], P["green"], P["moss"], P["flagstone"], P["kuro"], P["straw"], P["wood"]
    )

    # Ground shadow + compact mossy garden stone border (y=37..46)
    cv.rect(7, 43, 27, 45, kuro[1])
    cv.rect(8, 45, 26, 46, kuro[0])
    # 3/4 low carved stone planter curb (4px top plane y=37..40, front face y=41..44)
    cv.rect(6, 37, 25, 40, stone[4])
    cv.hline(6, 25, 37, stone[2])
    cv.rect(8, 38, 23, 39, mos[2])
    cv.hline(9, 22, 38, mos[3])
    cv.px(11, 39, mos[4])
    cv.px(19, 39, fol[3])
    cv.hline(6, 25, 40, stone[5])
    # Front stone blocks
    cv.rect(6, 41, 25, 44, stone[2])
    cv.hline(6, 25, 41, stone[3])
    cv.hline(6, 25, 44, stone[0])
    cv.vline(6, 37, 44, stone[1])
    cv.vline(25, 37, 44, stone[0])
    cv.vline(13, 41, 44, stone[1])
    cv.vline(19, 41, 44, stone[1])

    # Back leaf spray
    draw_bamboo_sprayCluster(cv, 16, 17, 9, 8, rng, tone_shift=-1)

    # 2 back culms + 3 crisp foreground green culms
    draw_bamboo_culm(cv, 13, 17, 39, 2, -0.8, back=True, node_step=6, node_phase=2)
    draw_bamboo_culm(cv, 19, 18, 39, 2, 0.8, back=True, node_step=6, node_phase=4)

    draw_bamboo_culm(cv, 10, 20, 39, 2, -1.2, back=False, node_step=6, node_phase=1)
    draw_bamboo_culm(cv, 15, 14, 39, 3, 0.0, back=False, node_step=6, node_phase=3)
    draw_bamboo_culm(cv, 20, 19, 39, 2, 1.4, back=False, node_step=6, node_phase=0)

    # Small bamboo shoot in planter
    cv.vline(22, 36, 39, straw[3])
    cv.vline(23, 37, 39, wood[2])
    cv.px(22, 35, fol[4])

    # Delicate arching leaf sprays (4 pockets)
    draw_bamboo_sprayCluster(cv, 21, 19, 6, 5, rng, tone_shift=0)
    draw_bamboo_sprayCluster(cv, 10, 18, 6, 5, rng, tone_shift=0)
    draw_bamboo_sprayCluster(cv, 17, 15, 7, 6, rng, tone_shift=0)
    draw_bamboo_sprayCluster(cv, 15, 9, 7, 6, rng, tone_shift=1)

    # Peek-through center stalk segment
    for y in range(20, 25):
        cv.px(15, y, fol[5])
        cv.px(16, y, grn[3])

    prune_isolated_pixels(cv)
    return cv


# ---------------------------------------------------------------------------
# 3. jp-j20-bamboo-fence-a (64x32, Class A — Kyoto Kurobe-Takegaki fence)
# ---------------------------------------------------------------------------

def gen_bamboo_fence_a() -> Canvas:
    cv = Canvas(64, 32)
    straw, cedar, wood, darkw, kuro, stone, mos, fol = (
        P["straw"], P["cedar"], P["wood"], P["darkwood"],
        P["kuro"], P["flagstone"], P["moss"], P["foliage"]
    )

    # Opaque ground shadow (bottom-right bias)
    cv.rect(4, 28, 61, 30, kuro[1])
    cv.rect(6, 29, 62, 30, kuro[0])

    # Low stone foundation plinth (y=24..28) with 2px top ledge + 3px front stone blocks
    cv.rect(3, 24, 59, 25, stone[4])
    cv.rect(3, 26, 59, 28, stone[2])
    cv.hline(3, 59, 26, stone[3])
    cv.hline(3, 59, 28, stone[0])
    cv.vline(3, 24, 28, stone[1])
    cv.vline(59, 24, 28, stone[0])
    for sx in range(11, 56, 9):
        cv.vline(sx, 26, 28, stone[1])
    # Moss patches along stone plinth
    for mx in [7, 8, 21, 22, 38, 39, 40, 51, 52]:
        cv.px(mx, 25, mos[3])
        cv.px(mx, 26, mos[2])

    # Class A 3/4 thick bundled dry-bamboo crest roll (tamabuchi coping, y=5..10, 6px deep!)
    # Continuous smooth cylindrical bamboo bundle with thin 1px shuro-nawa bindings
    cv.rect(4, 5, 58, 10, straw[3])
    cv.hline(4, 58, 5, wood[1])       # back top outline
    cv.hline(4, 58, 6, straw[4])      # top plane back
    cv.hline(4, 58, 7, straw[5])      # sunlit top-front crown highlight
    cv.hline(4, 58, 8, cedar[5])      # front upper curvature
    cv.hline(4, 58, 9, cedar[3])      # front lower lip
    cv.hline(4, 58, 10, darkw[2])     # 1px crisp under-coping eave shadow
    # Fine horizontal split-bamboo bundle texture on top crest
    for x in range(5, 58, 4):
        cv.px(x, 6, cedar[5])
        cv.px(x + 2, 8, straw[3])
    # Thin 1px black palm-fiber (shuro-nawa) binding bands every 10px on crest roll
    for bx in [13, 21, 41, 49]:
        cv.vline(bx, 6, 9, kuro[1])
        cv.px(bx, 8, kuro[0])

    # Vertical woven dry-bamboo body (y=11..24) between posts
    for x in range(5, 58):
        slat_idx = (x - 5) // 2
        in_seam = ((x - 5) % 2 == 1)
        for y in range(11, 25):
            if y == 11:
                cv.px(x, y, wood[1] if in_seam else cedar[2])
            else:
                if in_seam:
                    cv.px(x, y, wood[2] if (y + slat_idx) % 5 != 0 else darkw[2])
                else:
                    base_c = straw[4] if slat_idx % 3 == 0 else (cedar[5] if slat_idx % 3 == 1 else straw[3])
                    if (y + slat_idx * 2) % 6 == 0:
                        base_c = cedar[3]
                    elif (y + slat_idx * 2) % 6 == 1:
                        base_c = straw[5]
                    cv.px(x, y, base_c)

    # Two horizontal split-bamboo cross-rails (oshi-buchi) at y=14..15 and y=20..21
    for ry in [14, 20]:
        cv.hline(5, 57, ry, straw[5])
        cv.hline(5, 57, ry + 1, cedar[3])
        cv.hline(5, 57, ry + 2, wood[1])

    # Crisp black palm-fiber (shuro-nawa) X-knots along cross-rails
    for kx in [11, 17, 23, 37, 43, 49]:
        for ry in [14, 20]:
            cv.px(kx, ry, kuro[0])
            cv.px(kx + 1, ry + 1, kuro[0])
            cv.px(kx + 1, ry, kuro[2])
            cv.px(kx, ry + 1, kuro[2])

    # Three sturdy vertical round bamboo structural posts (left x=3..7, mid x=29..33, right x=55..59)
    for px0 in [3, 29, 55]:
        for dx, col in enumerate([wood[1], straw[5], straw[4], cedar[3], darkw[1]]):
            cv.vline(px0 + dx, 6, 25, col)
        for ny in [12, 18, 23]:
            cv.hline(px0 + 1, px0 + 3, ny, wood[2])
            cv.hline(px0 + 1, px0 + 3, ny + 1, straw[5])
        # 3/4 elliptical post cap (4px tall!)
        cv.hline(px0 + 1, px0 + 3, 3, wood[1])
        cv.hline(px0, px0 + 4, 4, cedar[5])
        cv.hline(px0 + 1, px0 + 3, 4, straw[5])
        cv.hline(px0, px0 + 4, 5, cedar[6])
        cv.hline(px0 + 1, px0 + 3, 6, cedar[3])
        cv.px(px0, 4, wood[1])
        cv.px(px0 + 4, 4, wood[1])
        # Black twine collar wrap below post cap
        cv.hline(px0 + 1, px0 + 3, 9, kuro[0])
        cv.hline(px0 + 1, px0 + 3, 10, kuro[1])

    # Connected green fern & bamboo sprig sprouting cleanly at left & right base
    for lx, ly, c in [
        (2, 24, fol[2]), (2, 23, fol[3]), (1, 23, fol[4]), (2, 22, fol[5]),
        (60, 25, fol[2]), (60, 24, fol[3]), (61, 24, fol[4]), (60, 23, fol[5]),
    ]:
        cv.px(lx, ly, c)

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j20-sunflower-row (64x48, Class B — Radiant Summer Sunflowers)
# ---------------------------------------------------------------------------

def draw_sunflower_head(cv: Canvas, cx: int, cy: int, radius: int, *, back: bool = False) -> None:
    """Draw a crisp 3/4 tilted golden-yellow sunflower head with dark seed disc."""
    yel, org, wood, darkw = P["yellow"], P["orange"], P["wood"], P["darkwood"]
    # Outer petal ring (slightly oval 3/4 tilt: wider horizontally than vertically)
    rx = radius
    ry = max(3, radius - 1)
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            ang = math.atan2(dy / max(1.0, ry), dx / max(1.0, rx))
            dist = math.hypot(dx / max(1.0, rx), dy / max(1.0, ry))
            # 12 distinct pointed ray petals via angular modulation
            ray = 0.84 + 0.22 * math.cos(ang * 10.0)
            if 0.38 <= dist <= ray:
                lit = -dx * 0.45 - dy * 0.65
                if back:
                    col = yel[3] if lit > 0 else org[3]
                else:
                    if dist > ray - 0.17:
                        col = yel[5] if lit > -0.2 else yel[3]
                    elif lit > 0.6:
                        col = yel[5]
                    elif lit > -0.5:
                        col = yel[4]
                    else:
                        col = org[3]
                cv.px(cx + dx, cy + dy, col)

    # Warm orange inner petal ring around seed center
    irx = max(2, radius // 2)
    iry = max(2, (radius - 1) // 2)
    for dy in range(-iry - 1, iry + 2):
        for dx in range(-irx - 1, irx + 2):
            d = math.hypot(dx / max(1.0, irx + 0.6), dy / max(1.0, iry + 0.6))
            if 0.72 <= d <= 1.05:
                cv.px(cx + dx, cy + dy, org[3] if (dx + dy < 0) else org[2])

    # Rich dark-brown textured seed disc center
    for dy in range(-iry, iry + 1):
        for dx in range(-irx, irx + 1):
            if (dx * dx) / max(1.0, irx * irx) + (dy * dy) / max(1.0, iry * iry) <= 0.88:
                if (dx + dy) % 2 == 0:
                    col = wood[3] if (dx <= 0 and dy <= 0) else darkw[3]
                else:
                    col = darkw[1] if (dx > 0 or dy > 0) else darkw[2]
                cv.px(cx + dx, cy + dy, col)


def draw_broad_leaf(cv: Canvas, cx: int, cy: int, side: int, bright: bool = True) -> None:
    """Draw a broad heart-shaped green sunflower leaf."""
    fol = P["foliage"]
    c_hi = fol[5] if bright else fol[3]
    c_mid = fol[4] if bright else fol[2]
    c_lo = fol[2] if bright else fol[1]
    c_out = fol[1] if bright else fol[0]
    for dy in range(-2, 4):
        w = 4 - abs(dy)
        for i in range(max(1, w)):
            x = cx + side * (i + 1)
            y = cy + dy + (i // 2)
            col = c_hi if dy < 0 else (c_mid if dy == 0 else c_lo)
            if i == w - 1:
                col = c_out
            cv.px(x, y, col)


def gen_sunflower_row() -> Canvas:
    cv = Canvas(64, 48)
    fol, grn, soil, earth, wood, cedar, kuro = (
        P["foliage"], P["green"], P["soil"], P["earth"], P["wood"], P["cedar"], P["kuro"]
    )

    # Ground drop shadow + raised dark garden bed / rustic timber edging (y=38..46)
    cv.rect(5, 43, 60, 46, kuro[1])
    cv.rect(4, 37, 59, 41, soil[2])
    cv.hline(4, 59, 37, soil[1])
    for x in range(5, 59):
        if (x * 3) % 4 == 0:
            cv.px(x, 39, soil[3])
        elif (x * 5) % 7 == 0:
            cv.px(x, 38, earth[2])
    # Low rustic cedar garden log border along front (y=41..44, 2px top + 2px front)
    cv.rect(4, 41, 59, 42, cedar[4])
    cv.hline(4, 59, 41, cedar[5])
    cv.rect(4, 43, 59, 44, wood[3])
    cv.hline(4, 59, 44, wood[1])
    for sx in [4, 18, 32, 46, 59]:
        cv.vline(sx, 40, 44, wood[2])

    # Deep dark foliage mass behind stalks so patch feels lush & dense
    for bx in range(7, 57, 4):
        cv.ellipse_fill(bx, 27 + (bx % 3), 5, 8, fol[1])
        cv.ellipse_fill(bx + 1, 32, 5, 6, fol[0])

    # Back row stalks & leaves (5 tall sunflowers)
    back_flowers = [(10, 11, 5), (21, 9, 6), (33, 10, 6), (45, 9, 6), (55, 12, 5)]
    for fx, fy, fr in back_flowers:
        cv.vline(fx - 1, fy + 3, 39, fol[2])
        cv.vline(fx, fy + 3, 39, fol[3])
        cv.vline(fx + 1, fy + 3, 39, fol[1])
        draw_broad_leaf(cv, fx - 1, fy + 11, -1, bright=False)
        draw_broad_leaf(cv, fx + 1, fy + 14, 1, bright=False)

    for fx, fy, fr in back_flowers:
        draw_sunflower_head(cv, fx, fy, fr, back=True)

    # Front row stalks & lush broad sunlit leaves (5 hero sunflowers)
    front_flowers = [(15, 21, 6), (27, 19, 6), (39, 21, 6), (51, 20, 6), (7, 24, 5)]
    for fx, fy, fr in front_flowers:
        cv.vline(fx - 1, fy + 3, 40, fol[4])
        cv.vline(fx, fy + 3, 40, grn[3])
        cv.vline(fx + 1, fy + 3, 40, fol[1])
        draw_broad_leaf(cv, fx - 1, fy + 8, -1, bright=True)
        draw_broad_leaf(cv, fx + 1, fy + 10, 1, bright=True)
        draw_broad_leaf(cv, fx - 1, fy + 14, -1, bright=True)
        draw_broad_leaf(cv, fx + 1, fy + 15, 1, bright=True)

    # Extra lush mid-level broad leaf clusters filling gaps between stalks
    for lx, ly in [(11, 33), (21, 31), (33, 32), (45, 31), (55, 33)]:
        draw_broad_leaf(cv, lx, ly, -1, bright=True)
        draw_broad_leaf(cv, lx, ly + 1, 1, bright=False)

    # Overhanging front leaves draping slightly over timber edging
    for lx in [10, 22, 34, 46, 56]:
        cv.px(lx, 40, fol[4])
        cv.px(lx + 1, 40, fol[3])
        cv.px(lx, 41, fol[3])
        cv.px(lx + 1, 41, fol[2])

    for fx, fy, fr in front_flowers:
        draw_sunflower_head(cv, fx, fy, fr, back=False)

    prune_isolated_pixels(cv)
    return cv


# ---------------------------------------------------------------------------
# 5. jp-j20-asagao-trellis (48x48, Class B — Morning Glory Trellis & Planter)
# ---------------------------------------------------------------------------

def draw_asagao_flower(cv: Canvas, cx: int, cy: int, kind: str, size: int = 3) -> None:
    """Draw a vivid trumpet-shaped Japanese morning glory with white star throat."""
    white = P["white"]
    if kind == "cobalt":
        ramp = P["blue"]
        rim_dark = P["navy"][1]
    elif kind == "violet":
        ramp = P["navy"]
        rim_dark = P["navy"][0]
    else:
        ramp = P["pink"]
        rim_dark = P["pink"][1]

    for dy in range(-size, size + 1):
        for dx in range(-size, size + 1):
            d = math.hypot(dx, dy)
            if d <= size + 0.35:
                if d <= 1.1:
                    col = white[6]
                elif (dx == 0 or dy == 0) and abs(dx) + abs(dy) <= 2:
                    col = white[5]
                elif d >= size - 0.35:
                    col = ramp[4] if (dx + dy < 0) else rim_dark
                else:
                    col = ramp[4] if (dx + dy < -1) else (ramp[3] if (dx + dy <= 1) else ramp[2])
                cv.px(cx + dx, cy + dy, col)
    cv.px(cx, cy, P["yellow"][4] if kind != "magenta" else white[4])


def gen_asagao_trellis() -> Canvas:
    cv = Canvas(48, 48)
    cedar, wood, darkw, straw, soil, fol, grn, kuro = (
        P["cedar"], P["wood"], P["darkwood"], P["straw"],
        P["soil"], P["foliage"], P["green"], P["kuro"]
    )

    # Ground shadow (y=43..46)
    cv.rect(6, 44, 43, 46, kuro[1])
    cv.rect(8, 45, 44, 46, kuro[0])

    # Class A lower wooden planter box (x=5..42, y=32..44)
    # 5px deep 3/4 top rim + visible rich dark potting soil bed!
    cv.rect(5, 32, 42, 36, cedar[4])
    cv.hline(5, 42, 32, wood[1])
    cv.hline(6, 41, 33, cedar[5])
    cv.rect(7, 33, 40, 35, soil[1])
    for sx in range(8, 40, 3):
        cv.px(sx, 34, soil[2])
        cv.px(sx + 1, 35, soil[0])
    cv.hline(5, 42, 36, cedar[6])
    cv.hline(5, 42, 37, darkw[2])
    # Front vertical plank face (y=38..43)
    cv.rect(5, 38, 42, 43, cedar[3])
    cv.hline(5, 42, 40, wood[2])
    cv.hline(5, 42, 41, cedar[4])
    cv.hline(5, 42, 43, darkw[1])
    cv.vline(5, 32, 44, wood[1])
    cv.vline(42, 32, 44, darkw[1])
    for bx in [6, 40]:
        cv.rect(bx, 38, bx + 1, 44, darkw[2])
    cv.rect(6, 44, 9, 45, wood[2])
    cv.rect(38, 44, 41, 45, darkw[2])

    # Wood-and-bamboo trellis frame rising from inside the planter (x=8..39, y=4..34)
    for px0 in [8, 37]:
        cv.vline(px0, 5, 34, wood[2])
        cv.vline(px0 + 1, 5, 34, cedar[4])
        cv.vline(px0 + 2, 5, 34, darkw[2])
        cv.hline(px0, px0 + 2, 3, wood[1])
        cv.hline(px0, px0 + 2, 4, cedar[6])

    # Top wooden crossbar (3px 3/4 top + 1px front lip + 1px under-shadow)
    cv.hline(7, 40, 4, wood[1])
    cv.hline(7, 40, 5, cedar[4])
    cv.hline(7, 40, 6, cedar[6])
    cv.hline(7, 40, 7, cedar[3])
    cv.hline(7, 40, 8, darkw[2])

    # Fine bamboo grid slats inside trellis (x=11..36, y=9..33)
    for gx in range(13, 36, 5):
        cv.vline(gx, 9, 34, straw[3])
        cv.vline(gx + 1, 9, 34, wood[2])
    for gy in range(11, 32, 5):
        cv.hline(11, 36, gy, straw[4])
        cv.hline(11, 36, gy + 1, cedar[2])
    for gx in range(13, 36, 5):
        for gy in range(11, 32, 5):
            cv.px(gx, gy, kuro[1])

    # Lush twining morning-glory (asagao) vines & heart-shaped leaves climbing trellis
    rng = random.Random(200405)
    vine_centers = [
        (14, 31), (19, 29), (26, 31), (32, 28),
        (13, 24), (21, 23), (28, 24), (34, 21),
        (15, 17), (23, 16), (31, 17),
        (17, 11), (25, 9), (33, 12),
    ]
    for vx, vy in vine_centers:
        for dy in range(-3, 4):
            for dx in range(-4, 5):
                if dx * dx + dy * dy <= rng.uniform(7.5, 14.5):
                    lit = -dx * 0.4 - dy * 0.6
                    col = fol[4] if lit > 0.8 else (grn[3] if lit > -0.4 else (fol[2] if lit > -1.4 else fol[1]))
                    cv.px(vx + dx, vy + dy, col)
    # Organic vine curls wrapping gracefully over top crossbar & planter front lip
    for tx, ty in [(18, 5), (19, 6), (25, 4), (26, 5), (12, 36), (13, 37), (29, 36), (30, 37)]:
        cv.px(tx, ty, fol[4])
        cv.px(tx + 1, ty, grn[3])

    # Vivid cobalt-blue, magenta-pink & violet-indigo morning glory blossoms + spiral buds!
    blossoms = [
        (15, 12, "cobalt", 3),
        (26, 10, "magenta", 3),
        (33, 14, "cobalt", 2),
        (13, 20, "magenta", 2),
        (22, 18, "cobalt", 3),
        (30, 21, "violet", 3),
        (16, 27, "cobalt", 3),
        (25, 26, "magenta", 3),
        (33, 28, "cobalt", 2),
        (19, 32, "violet", 2),
    ]
    for bx, by, kind, sz in blossoms:
        draw_asagao_flower(cv, bx, by, kind, sz)

    for ux, uy, uc in [(11, 14, P["pink"][4]), (35, 18, P["blue"][4]), (29, 32, P["pink"][4])]:
        cv.px(ux, uy, uc)
        cv.px(ux, uy - 1, P["white"][5])

    prune_isolated_pixels(cv)
    return cv


# ---------------------------------------------------------------------------
# 6. jp-j20-furin-eaves-arch (64x48, Class A — Walkthrough Furin Arch!)
# ---------------------------------------------------------------------------

def draw_furin(
    cv: Canvas,
    cx: int,
    top_y: int,
    bell_ramp: Sequence[RGBA],
    strip_col: RGBA,
    sway: int = 0,
    strip_len: int = 4,
) -> None:
    """Draw a hanging glass furin wind chime + fluttering paper tanzaku strip."""
    white, kuro = P["white"], P["kuro"]
    cv.px(cx, top_y, kuro[2])
    cv.px(cx, top_y + 1, kuro[3])
    by = top_y + 2
    cv.hline(cx - 1, cx + 1, by, bell_ramp[4])
    cv.hline(cx - 2, cx + 2, by + 1, bell_ramp[3])
    cv.hline(cx - 2, cx + 2, by + 2, bell_ramp[2])
    cv.hline(cx - 2, cx + 2, by + 3, bell_ramp[4])
    cv.px(cx - 1, by + 1, white[6])
    cv.px(cx + 1, by + 2, bell_ramp[5])
    cv.px(cx, by + 4, kuro[3])
    sx = cx + sway
    for dy in range(5, 5 + strip_len):
        tx = sx + (1 if (sway > 0 and dy >= 7) else 0)
        cv.px(tx, by + dy, white[6] if dy == 5 else strip_col)
        cv.px(tx + 1, by + dy, strip_col if dy < 4 + strip_len else white[4])


def gen_furin_eaves_arch() -> Canvas:
    cv = Canvas(64, 48)
    cedar, wood, darkw, stone, kuro, glass, blue, red, teal, yel, pink, white = (
        P["cedar"], P["wood"], P["darkwood"], P["stone"], P["kuro"],
        P["glass"], P["blue"], P["red"], P["teal"], P["yellow"], P["pink"], P["white"]
    )

    # Left & Right pillar ground shadows ONLY (center x=16..47 is 100% open walkable passage!)
    cv.rect(4, 44, 16, 46, kuro[1])
    cv.rect(48, 44, 60, 46, kuro[1])

    for side_idx, x0 in enumerate([5, 49]):
        # Carved stone plinth foundation (x0-1 .. x0+10, y=41..45)
        cv.rect(x0 - 1, 41, x0 + 10, 42, stone[5])
        cv.hline(x0 - 1, x0 + 10, 41, stone[2])
        cv.rect(x0 - 1, 43, x0 + 10, 45, stone[3])
        cv.hline(x0 - 1, x0 + 10, 43, stone[4])
        cv.hline(x0 - 1, x0 + 10, 45, stone[0])
        cv.vline(x0 - 1, 41, 45, stone[1])
        cv.vline(x0 + 10, 41, 45, stone[0])

        # Outer & inner vertical cedar timber columns framing 2 spacious side furin cubbies
        for col_x in [x0, x0 + 7]:
            cv.vline(col_x, 10, 41, wood[2])
            cv.vline(col_x + 1, 10, 41, cedar[4])
            cv.vline(col_x + 2, 10, 41, darkw[2])
        for bar_y in [15, 27, 39]:
            cv.hline(x0 + 3, x0 + 6, bar_y, cedar[5])
            cv.hline(x0 + 3, x0 + 6, bar_y + 1, wood[2])

        # Side cubby furin with clean 2px breathing space below each tanzaku!
        if side_idx == 0:
            draw_furin(cv, x0 + 4, 17, glass, pink[4], sway=0, strip_len=3)
            draw_furin(cv, x0 + 4, 29, red, white[5], sway=0, strip_len=3)
        else:
            draw_furin(cv, x0 + 4, 17, teal, yel[4], sway=0, strip_len=3)
            draw_furin(cv, x0 + 4, 29, blue, pink[5], sway=0, strip_len=3)

    # Diagonal wooden knee-braces (hozue) under main arch lintel
    for i in range(6):
        cv.px(15 + i, 19 - i, cedar[4])
        cv.px(15 + i, 20 - i, wood[2])
        cv.px(15 + i, 21 - i, darkw[2])
        cv.px(48 - i, 19 - i, cedar[4])
        cv.px(48 - i, 20 - i, wood[2])
        cv.px(48 - i, 21 - i, darkw[2])

    # Class A 3/4 Overhead Kawagoe Timber Pergola Roof & Beam (x=3..60, y=3..13)
    cv.rect(3, 3, 60, 8, cedar[4])
    cv.hline(3, 60, 3, wood[1])
    cv.hline(3, 60, 4, cedar[5])
    for rx in range(5, 59, 4):
        cv.vline(rx, 4, 8, cedar[5])
        cv.vline(rx + 1, 4, 8, wood[2])
        cv.vline(rx + 2, 4, 8, darkw[2])
    cv.hline(3, 60, 4, cedar[5])
    cv.hline(3, 60, 8, cedar[6])
    cv.hline(3, 60, 9, darkw[1])
    cv.rect(4, 10, 59, 12, cedar[3])
    cv.hline(4, 59, 10, wood[2])
    cv.hline(4, 59, 11, cedar[4])
    cv.hline(4, 59, 13, darkw[1])
    cv.vline(3, 3, 9, wood[1])
    cv.vline(60, 3, 9, darkw[1])
    cv.vline(4, 10, 13, wood[1])
    cv.vline(59, 10, 13, darkw[1])

    for kx in [9, 53]:
        cv.rect(kx, 10, kx + 1, 12, yel[3])

    # Overhead row of 5 colorful glass furin hanging under the center lintel (y=14..23)
    # Center walkthrough clearance below chimes: x=15..48, y=24..47 is 100% TRANSPARENT!
    cool = P["coolwhite"][5]
    overhead_chimes = [
        (19, blue, white[5], 1),
        (25, red, pink[5], 1),
        (32, glass, cool, 0),
        (39, yel, white[5], 1),
        (45, pink, cool, 1),
    ]
    for fx, ramp, strip_c, sw in overhead_chimes:
        draw_furin(cv, fx, 14, ramp, strip_c, sway=sw, strip_len=4)

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j20-summer-engedai (64x32, Class A — Red Cloth Summer Bench, Mugicha & Fan)
# ---------------------------------------------------------------------------

def gen_summer_engedai() -> Canvas:
    cv = Canvas(64, 32)
    cedar, wood, darkw, red, aka, yel, straw, navy, glass, org, white, cool, blue, kuro = (
        P["cedar"], P["wood"], P["darkwood"], P["red"], P["aka"], P["yellow"],
        P["straw"], P["navy"], P["glass"], P["orange"], P["white"], P["coolwhite"],
        P["blue"], P["kuro"]
    )

    # Opaque ground shadow underneath bench (y=26..30)
    cv.rect(6, 26, 59, 29, kuro[1])
    cv.rect(8, 28, 60, 30, kuro[0])

    # Back legs (3 recessed darker legs for 3/4 depth, y=21..26)
    for lx in [10, 32, 54]:
        cv.rect(lx, 21, lx + 2, 26, darkw[1])
        cv.vline(lx, 21, 26, darkw[2])

    # Lower wooden stretcher rail connecting legs (y=24..25)
    cv.hline(8, 55, 24, wood[2])
    cv.hline(8, 55, 25, darkw[1])

    # Class A 3/4 Bench Platform Top (x=5..58, y=7..17 -> 11px deep rectangular top!)
    cv.rect(5, 7, 58, 17, cedar[4])
    cv.hline(5, 58, 7, wood[1])
    for sy in [9, 12, 15]:
        cv.hline(6, 57, sy, wood[2])
        cv.hline(6, 57, sy + 1, cedar[5])
    cv.hline(5, 58, 17, cedar[6])
    cv.hline(5, 58, 18, wood[2])
    cv.hline(5, 58, 19, darkw[1])
    cv.vline(5, 7, 19, wood[1])
    cv.vline(58, 7, 19, darkw[1])

    # Front legs (3 foreground cedar legs at x=7..9, 30..32, 53..55, y=19..29)
    for lx in [7, 30, 53]:
        cv.vline(lx, 19, 29, wood[2])
        cv.vline(lx + 1, 19, 29, cedar[4])
        cv.vline(lx + 2, 19, 29, darkw[1])
        cv.hline(lx, lx + 2, 29, darkw[0])

    # Rich crimson-vermilion mosen cloth draped cleanly over center of bench (x=12..51)
    cv.rect(12, 7, 51, 17, red[3])
    cv.hline(12, 51, 7, red[1])
    cv.hline(13, 50, 8, red[4])
    for y in range(9, 17):
        for x in range(13, 51):
            if (x + y * 2) % 7 == 0:
                cv.px(x, y, aka[3])
    cv.vline(12, 7, 22, red[1])
    cv.vline(51, 7, 22, red[0])
    cv.hline(12, 51, 17, red[4])
    # Hanging front cloth valance (y=18..22) with subtle vertical pleat shading
    cv.rect(12, 18, 51, 21, red[1])
    cv.hline(13, 50, 18, red[2])
    for px in [18, 27, 36, 45]:
        cv.vline(px, 18, 20, red[2])
        cv.vline(px + 1, 18, 20, red[0])
    cv.hline(13, 50, 21, yel[3])
    cv.hline(12, 51, 22, red[0])

    # Prop 1 (Left): Woven straw zabuton square cushion (x=14..22, y=9..15)
    cv.rect(14, 9, 22, 14, straw[4])
    cv.hline(14, 22, 9, navy[2])
    cv.hline(14, 22, 14, navy[2])
    cv.vline(14, 9, 14, navy[2])
    cv.vline(22, 9, 14, navy[1])
    cv.hline(14, 22, 15, red[1])
    for x in range(15, 22, 2):
        cv.px(x, 11, straw[5])
        cv.px(x + 1, 12, straw[3])

    # Prop 2 (Center): Crisp round Japanese uchiwa bamboo paddle fan (x=25..34, y=9..16)
    cv.ellipse_fill(29.5, 12.2, 4.1, 2.9, white[5])
    cv.hline(28, 31, 10, white[6])
    # Red summer goldfish + cool blue water swirl painted on fan face
    cv.px(29, 12, red[4])
    cv.px(30, 12, red[3])
    cv.px(31, 11, red[4])
    cv.px(28, 13, blue[4])
    cv.px(29, 13, glass[5])
    # Bamboo handle extending bottom-left
    cv.px(26, 14, straw[4])
    cv.px(25, 15, straw[3])
    cv.hline(28, 32, 15, red[1])

    # Prop 3 (Right): Dark lacquer round tray (x=36..49, y=9..16) with cold mugicha carafe & 2 cups
    cv.ellipse_fill(42.5, 12.5, 6.2, 3.2, darkw[1])
    cv.ellipse_fill(42.5, 12.2, 5.4, 2.5, darkw[3])
    cv.rect(38, 4, 42, 12, glass[4])
    cv.hline(39, 41, 3, glass[6])
    cv.hline(38, 42, 4, white[5])
    cv.rect(39, 7, 41, 12, wood[3])
    cv.vline(39, 7, 12, org[3])
    cv.vline(38, 5, 12, glass[6])
    cv.vline(42, 5, 12, glass[2])
    cv.px(43, 6, glass[5])
    cv.px(43, 7, glass[4])
    cv.px(43, 8, glass[4])
    cv.px(43, 9, glass[3])
    for cx, cy in [(45, 9), (43, 11)]:
        cv.rect(cx, cy, cx + 2, cy + 2, cool[5])
        cv.px(cx + 1, cy, wood[3])
        cv.hline(cx, cx + 2, cy + 2, blue[3])

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j20-firefly-reeds (48x32, Class B — Mossy Stream Rocks, Reeds & Fireflies)
# ---------------------------------------------------------------------------

def draw_mossy_rock(cv: Canvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Sculpted 3/4 stream boulder with mossy top shelf, bright left facet & dark undercut."""
    st, pav, mos, fol = P["kawara"], P["pavement"], P["moss"], P["foliage"]
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            nx = dx / max(1.0, rx)
            ny = dy / max(1.0, ry)
            wobble = 0.08 * math.sin(dx * 1.3 + dy * 0.9)
            d2 = nx * nx + ny * ny
            if d2 <= 1.0 + wobble:
                if d2 >= 0.82 + wobble and (ny > 0.1 or nx > 0.4):
                    col = st[0]
                elif ny < -0.22 and nx < 0.5:
                    col = mos[4] if (dx + dy) % 3 == 0 else (mos[3] if nx < 0.1 else fol[2])
                elif ny < 0.22 and nx < 0.18:
                    col = pav[5] if (nx < -0.25 and ny < 0) else pav[4]
                elif ny < 0.58:
                    col = pav[3] if nx < 0.25 else st[2]
                else:
                    col = st[1]
                cv.px(cx + dx, cy + dy, col)


def draw_connected_blade(cv: Canvas, x0: int, y0: int, dx: int, dy: int, c_low: RGBA, c_mid: RGBA, c_tip: RGBA) -> None:
    """Draw a 4-connected curving reed blade with zero diagonal gaps."""
    steps = max(abs(dx), abs(dy))
    px_prev, py_prev = x0, y0
    for s in range(steps + 1):
        t = s / max(1, steps)
        bx = round(x0 + dx * (t * t))
        by = round(y0 + dy * t)
        col = c_low if t < 0.4 else (c_mid if t < 0.78 else c_tip)
        if s > 0 and abs(bx - px_prev) == 1 and abs(by - py_prev) == 1:
            cv.px(px_prev, by, c_mid)
        cv.px(bx, by, col)
        px_prev, py_prev = bx, by


def gen_firefly_reeds() -> Canvas:
    cv = Canvas(48, 32)
    fol, grn, teal, mos, wood, straw, yel, kuro, glass = (
        P["foliage"], P["green"], P["teal"], P["moss"],
        P["wood"], P["straw"], P["yellow"], P["kuro"], P["glass"]
    )

    # Dark wet stream-bank base shadow + cool stream water ripples (y=24..30)
    cv.ellipse_fill(24, 27, 20, 3.8, kuro[0])
    cv.ellipse_fill(24, 26, 18, 3.2, teal[0])
    for wx, wy, wc in [
        (8, 29, teal[2]), (9, 29, glass[4]), (10, 29, teal[2]),
        (21, 29, teal[2]), (22, 29, glass[4]), (23, 29, glass[5]), (24, 29, teal[2]),
        (35, 29, teal[2]), (36, 29, glass[4]), (37, 29, teal[1]),
    ]:
        cv.px(wx, wy, wc)

    # Back dark reed mass
    reed_blades_back = [
        (10, 25, -4, -18), (13, 25, -2, -20), (16, 25, 1, -21),
        (20, 25, -2, -22), (23, 25, 2, -21), (26, 25, 4, -19),
        (30, 25, -1, -20), (33, 25, 3, -19), (37, 25, 5, -16),
    ]
    for x0, y0, dx, dy in reed_blades_back:
        draw_connected_blade(cv, x0, y0, dx, dy, fol[0], fol[1], teal[2])

    # Two brown cattail (gama) reed spikes
    for cx, top_y in [(18, 5), (31, 6)]:
        cv.vline(cx, top_y, 24, fol[2])
        cv.rect(cx - 1, top_y + 2, cx + 1, top_y + 7, wood[2])
        cv.vline(cx, top_y + 2, top_y + 7, wood[4])
        cv.px(cx, top_y, straw[3])

    # Three sculpted mossy stream-bank boulders in 3/4 view
    draw_mossy_rock(cv, 35, 23, 8, 5)
    draw_mossy_rock(cv, 13, 23, 8, 5)
    draw_mossy_rock(cv, 24, 25, 6, 4)

    # Foreground crisp emerald reed & sedge blades arching out between rocks
    reed_blades_front = [
        (8, 25, -3, -14), (11, 24, -2, -18), (15, 24, 2, -19),
        (19, 25, -3, -17), (22, 24, 1, -21), (25, 25, 3, -18),
        (28, 24, -2, -17), (32, 24, 3, -17), (36, 23, 4, -14),
        (39, 24, 4, -11),
    ]
    for idx, (x0, y0, dx, dy) in enumerate(reed_blades_front):
        if idx % 2 == 0:
            draw_connected_blade(cv, x0, y0, dx, dy, fol[2], grn[3], fol[5])
        else:
            draw_connected_blade(cv, x0, y0, dx, dy, fol[2], fol[3], grn[4])

    # Warm golden-chartreuse firefly (hotaru) sparks!
    fireflies_on_foliage = [(14, 13), (21, 9), (28, 14), (34, 11), (19, 19)]
    for fx, fy in fireflies_on_foliage:
        for hx, hy in [(fx - 1, fy), (fx + 1, fy), (fx, fy - 1), (fx, fy + 1)]:
            cv.px(hx, hy, yel[3] if not cv.is_empty(hx, hy) else fol[5])
        cv.px(fx, fy, yel[5])
    for fx, fy in [(9, 9), (25, 4), (40, 8)]:
        cv.px(fx, fy, yel[5])
        cv.px(fx + 1, fy, fol[6])

    prune_isolated_pixels(cv)
    return cv


# ---------------------------------------------------------------------------
# 9. jp-j20-watermelon-tub (48x32, Class A — Cedar Water Tub, Suika & Ramune)
# ---------------------------------------------------------------------------

def gen_watermelon_tub() -> Canvas:
    cv = Canvas(48, 32)
    cedar, wood, darkw, stone, glass, teal, blue, red, grn, fol, white, kuro, copper = (
        P["cedar"], P["wood"], P["darkwood"], P["flagstone"],
        P["glass"], P["teal"], P["blue"], P["red"], P["green"],
        P["foliage"], P["white"], P["kuro"], P["rooftile"]
    )

    # Wet wellside stone slab + ground shadow underneath tub & right side (y=19..30)
    cv.ellipse_fill(24, 25.5, 19.5, 5.0, kuro[1])
    cv.rect(28, 19, 44, 26, stone[3])
    cv.hline(28, 44, 19, stone[4])
    cv.rect(28, 26, 44, 28, stone[1])
    cv.hline(28, 44, 28, stone[0])
    cv.vline(44, 19, 28, stone[0])
    cv.vline(37, 20, 26, stone[2])
    # Dark wet water splash patches on wellside stone
    cv.ellipse_fill(38, 23.5, 4.5, 1.8, stone[1])
    cv.px(40, 23, glass[5])
    cv.px(36, 24, glass[4])

    # Cylindrical Cedar Wooden Wash-Tub (tarai) — pure 3/4 barrel/tub grammar!
    cx = 19.0
    rx_top, ry_top, cy_top = 14.0, 6.4, 13.0
    rx_bot, ry_bot, cy_bot = 13.5, 5.8, 21.5

    # Front & lower cylindrical wooden stave wall
    for y in range(13, 29):
        for x in range(4, 35):
            nx_t = (x - cx) / rx_top
            nx_b = (x - cx) / rx_bot
            if abs(nx_t) <= 1.0:
                y_front_top = cy_top + ry_top * math.sqrt(max(0.0, 1.0 - nx_t * nx_t))
                y_front_bot = (
                    cy_bot + ry_bot * math.sqrt(max(0.0, 1.0 - nx_b * nx_b))
                    if abs(nx_b) <= 1.0
                    else cy_bot
                )
                if y_front_top - 1.0 <= y <= y_front_bot:
                    is_seam = ((x - 5) % 4 == 0)
                    if abs(nx_t) > 0.91 or y >= y_front_bot - 0.85:
                        col = darkw[1]
                    elif is_seam:
                        col = wood[2] if nx_t < 0.3 else darkw[2]
                    elif nx_t < -0.35:
                        col = cedar[4]
                    elif nx_t < 0.25:
                        col = cedar[5]
                    elif nx_t < 0.65:
                        col = cedar[3]
                    else:
                        col = wood[2]
                    cv.px(x, y, col)

    # Two continuous braided copper/iron hoops cleanly wrapping the curved front staves
    for hoop_offset in [3.1, 6.2]:
        prev_hy: int | None = None
        for x in range(6, 33):
            nx = (x - cx) / rx_top
            if abs(nx) <= 0.94:
                hy = round(cy_top + hoop_offset + (ry_top * 0.86) * math.sqrt(max(0.0, 1.0 - nx * nx)))
                h_col = copper[4] if nx < -0.1 else (copper[3] if nx < 0.45 else copper[1])
                if 15 <= hy <= 26:
                    cv.px(x, hy, h_col)
                    if prev_hy is not None and abs(hy - prev_hy) == 1:
                        cv.px(x, prev_hy, copper[2])
                    prev_hy = hy

    # 3/4 Top Elliptical Wooden Rim + Brimming Cool Clear Water!
    for y in range(6, 21):
        for x in range(4, 35):
            nx = (x - cx) / rx_top
            ny = (y - cy_top) / ry_top
            d = math.hypot(nx, ny)
            if d <= 1.03:
                if d >= 0.84:
                    if d >= 0.96:
                        col = wood[1] if ny < 0 else darkw[2]
                    else:
                        col = cedar[6] if (nx + ny < 0.2) else cedar[4]
                    cv.px(x, y, col)
                else:
                    if ny < -0.35:
                        col = teal[2]
                    elif nx + ny < -0.15:
                        col = glass[5]
                    elif nx + ny < 0.45:
                        col = teal[4]
                    else:
                        col = glass[4]
                    cv.px(x, y, col)

    # Whole Striped Green Japanese Watermelon (suika) floating half-submerged at left-center
    wcx, wcy, wrx, wry = 15.0, 10.8, 5.6, 5.2
    for y in range(5, 16):
        for x in range(9, 22):
            nx = (x - wcx) / wrx
            ny = (y - wcy) / wry
            d = math.hypot(nx, ny)
            if d <= 1.0:
                angle_lon = nx + 0.18 * math.sin(y * 1.4)
                is_stripe = (abs((angle_lon * 3.2) - round(angle_lon * 3.2)) < 0.22)
                lit = -nx * 0.55 - ny * 0.65
                if d > 0.88:
                    col = fol[0] if (nx > 0 or ny > 0) else fol[1]
                elif is_stripe:
                    col = fol[0] if lit < 0.2 else fol[1]
                else:
                    if lit > 0.48:
                        col = grn[5]
                    elif lit > 0.05:
                        col = grn[4]
                    elif lit > -0.35:
                        col = grn[3]
                    else:
                        col = fol[2]
                cv.px(x, y, col)
    cv.px(13, 8, white[6])
    cv.px(12, 9, grn[5])
    cv.px(15, 5, wood[2])
    cv.px(16, 5, fol[3])
    for rx_pt, ry_pt in [(9, 14), (10, 15), (12, 16), (15, 16), (18, 16), (20, 15), (21, 14)]:
        cv.px(rx_pt, ry_pt, white[6] if rx_pt % 2 == 0 else glass[6])

    # Two iconic aqua-glass Ramune soda bottles chilling on the right side of the tub
    for bx, by, label_c in [(23, 7, blue[4]), (27, 9, red[3])]:
        cv.hline(bx + 1, bx + 2, by, blue[4])
        cv.rect(bx + 1, by + 1, bx + 2, by + 2, glass[6])
        cv.rect(bx, by + 3, bx + 3, by + 6, glass[5])
        cv.vline(bx, by + 3, by + 6, white[6])
        cv.vline(bx + 3, by + 3, by + 6, teal[2])
        cv.hline(bx + 1, bx + 2, by + 4, label_c)
        cv.hline(bx, bx + 3, by + 6, glass[6])

    # Traditional cedar wooden water dipper (hishaku) resting on the right wellside stone
    cv.ellipse_fill(39, 18.5, 2.8, 2.0, cedar[5])
    cv.ellipse_fill(39, 18.2, 1.8, 1.2, glass[5])
    cv.hline(37, 41, 20, cedar[3])
    cv.hline(37, 41, 21, wood[2])
    cv.line(31, 15, 36, 18, cedar[6])
    cv.line(31, 16, 36, 19, wood[2])

    prune_isolated_pixels(cv)
    return cv


# ---------------------------------------------------------------------------
# 10. jp-j20-bamboo-shd-dc (64x32, Class C — Flat Walkable Bamboo Path Decal!)
# ---------------------------------------------------------------------------

def draw_flat_stepping_stone(
    cv: Canvas, cx: int, cy: int, rx: int, ry: int, seed: int
) -> None:
    """Draw a calm-contrast flat garden stepping stone (tobi-ishi) with 1px bevel."""
    pav, lane, mid = P["pavement"], P["lane"], P["midori"]
    for dy in range(-ry - 1, ry + 2):
        for dx in range(-rx - 1, rx + 2):
            nx = dx / max(1.0, rx)
            ny = dy / max(1.0, ry)
            wob = 0.10 * math.sin(dx * 0.8 + seed) + 0.08 * math.cos(dy * 1.2 - seed)
            d2 = nx * nx + ny * ny
            if d2 <= 1.0 + wob:
                shade = math.sin((cx + dx) * 0.35 + (cy + dy) * 0.55)
                if d2 > 0.78 + wob and dy > 0:
                    col = pav[2]
                elif shade > 0.25:
                    col = lane[3] if (dx + dy) % 5 != 0 else lane[4]
                elif shade > -0.35:
                    col = lane[1]
                else:
                    col = mid[3] if (dx + cy) % 4 == 0 else pav[3]
                cv.px(cx + dx, cy + dy, col)


def gen_bamboo_shd_dc() -> Canvas:
    cv = Canvas(64, 32)
    mos, mid, fol, straw, pav = (
        P["moss"], P["midori"], P["foliage"], P["straw"], P["pavement"]
    )

    moss_patches = [
        (14, 17, 10, 5), (27, 15, 11, 6), (40, 18, 11, 6), (51, 15, 8, 5),
    ]
    for cx, cy, rx, ry in moss_patches:
        for dy in range(-ry, ry + 1):
            for dx in range(-rx, rx + 1):
                nx = dx / max(1.0, rx)
                ny = dy / max(1.0, ry)
                if nx * nx + ny * ny <= 0.92 + 0.12 * math.sin(dx + dy):
                    col = mid[2] if (dx * 3 + dy) % 3 == 0 else (mos[2] if (dx + dy) % 2 == 0 else mid[3])
                    cv.px(cx + dx, cy + dy, col)

    stones = [
        (12, 17, 7, 4, 1),
        (25, 13, 7, 4, 2),
        (33, 21, 6, 4, 3),
        (43, 15, 7, 5, 4),
        (54, 18, 6, 4, 5),
    ]
    for cx, cy, rx, ry, sd in stones:
        draw_flat_stepping_stone(cv, cx, cy, rx, ry, sd)

    for px, py, pc in [
        (19, 19, pav[3]), (20, 19, pav[4]), (20, 16, mos[3]), (21, 16, mid[4]),
        (35, 14, pav[3]), (36, 14, pav[4]), (48, 21, mos[3]), (49, 21, mos[4]),
        (7, 21, mos[3]), (8, 21, mos[2]), (58, 15, mid[4]), (57, 15, mid[3]),
    ]:
        cv.px(px, py, pc)

    leaves = [
        (9, 15, 3, 1, mid[5], fol[4]),
        (13, 19, 3, -1, straw[3], straw[4]),
        (22, 12, 4, 1, fol[4], mid[5]),
        (26, 15, -3, 1, mid[4], mid[5]),
        (31, 20, 3, 1, fol[4], fol[5]),
        (35, 22, 3, 0, straw[3], straw[4]),
        (41, 13, 4, 1, mid[5], fol[4]),
        (45, 17, -3, 1, straw[2], straw[3]),
        (52, 17, 3, 1, fol[4], mid[5]),
        (56, 19, -2, 1, mid[5], straw[4]),
        (17, 14, 3, 1, fol[3], mid[4]),
        (38, 17, 3, -1, fol[3], fol[4]),
    ]
    for lx, ly, ldx, ldy, cb, ct in leaves:
        steps = max(abs(ldx), abs(ldy))
        px_prev, py_prev = lx, ly
        for s in range(steps + 1):
            t = s / max(1, steps)
            bx, by = round(lx + ldx * t), round(ly + ldy * t)
            if s > 0 and abs(bx - px_prev) == 1 and abs(by - py_prev) == 1:
                cv.px(bx, py_prev, cb)
            cv.px(bx, by, ct if t > 0.5 else cb)
            px_prev, py_prev = bx, by

    prune_isolated_pixels(cv)
    return cv


# ---------------------------------------------------------------------------
# Batch registry & 4x + 1x inset QA sheet builder
# ---------------------------------------------------------------------------

ITEMS = [
    ("jp-j20-bamboo-grove-t", "3x4 (48x64px) | Class B | tree-boulevard", gen_bamboo_grove_t),
    ("jp-j20-bamboo-clump-s", "2x3 (32x48px) | Class B | tree-sidewalk", gen_bamboo_clump_s),
    ("jp-j20-bamboo-fence-a", "4x2 (64x32px) | Class A", gen_bamboo_fence_a),
    ("jp-j20-sunflower-row", "4x3 (64x48px) | Class B", gen_sunflower_row),
    ("jp-j20-asagao-trellis", "3x3 (48x48px) | Class B", gen_asagao_trellis),
    ("jp-j20-furin-eaves-arch", "4x3 (64x48px) | Class A | walkthrough", gen_furin_eaves_arch),
    ("jp-j20-summer-engedai", "4x2 (64x32px) | Class A", gen_summer_engedai),
    ("jp-j20-firefly-reeds", "3x2 (48x32px) | Class B", gen_firefly_reeds),
    ("jp-j20-watermelon-tub", "3x2 (48x32px) | Class A", gen_watermelon_tub),
    ("jp-j20-bamboo-shd-dc", "4x2 (64x32px) | Class C | ground decal", gen_bamboo_shd_dc),
]


def build_preview_4x(written_paths: Sequence[tuple[str, str, Path]]) -> Path:
    """Render crisp 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 330
    header_h = 34
    sheet_w = cols * cell_w + 16
    sheet_h = header_h + rows * cell_h + 12
    sheet = Image.new("RGBA", (sheet_w, sheet_h), (18, 22, 31, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "J20 Japanese Seasons & Nature Vignette - Batch j20_b04 Summer Bamboo, Sunflowers & Furin (4x QA + 1x | fable-city.json)",
        fill=(226, 232, 240, 255),
    )

    for idx, (item_id, meta, png_path) in enumerate(written_paths):
        c, r = idx % cols, idx // cols
        x0 = 8 + c * cell_w
        y0 = header_h + r * cell_h
        draw.rectangle(
            [x0 + 3, y0 + 3, x0 + cell_w - 4, y0 + cell_h - 4],
            fill=(25, 30, 41, 255),
            outline=(55, 65, 81, 255),
        )
        sp = Image.open(png_path).convert("RGBA")
        w, h = sp.size
        sp4 = sp.resize((w * 4, h * 4), Image.NEAREST)

        # Checkerboard stage behind 4x sprite
        stg_w, stg_h = sp4.width + 16, sp4.height + 16
        sx = x0 + (cell_w - stg_w) // 2
        sy = y0 + 14 + (256 - stg_h) // 2
        checker = Image.new("RGBA", (stg_w, stg_h), (31, 37, 50, 255))
        cdraw = ImageDraw.Draw(checker)
        for cy in range(0, stg_h, 8):
            for cx in range(0, stg_w, 8):
                if ((cx // 8) + (cy // 8)) % 2 == 1:
                    cdraw.rectangle([cx, cy, cx + 7, cy + 7], fill=(38, 45, 60, 255))
        cdraw.rectangle([0, 0, stg_w - 1, stg_h - 1], outline=(62, 72, 92, 255))
        sheet.alpha_composite(checker, (sx, sy))
        sheet.alpha_composite(sp4, (sx + 8, sy + 8))

        # 1x inset box at bottom-right of card
        in_w, in_h = w + 12, h + 12
        ix = x0 + cell_w - in_w - 12
        iy = y0 + cell_h - in_h - 10
        draw.rectangle([ix, iy, ix + in_w, iy + in_h], fill=(32, 38, 52, 255), outline=(75, 85, 105, 255))
        sheet.alpha_composite(sp, (ix + 6, iy + 6))

        short_name = item_id.removeprefix("jp-j20-")
        draw.text((x0 + 12, y0 + cell_h - 38), f"{idx + 1}. {short_name}", fill=(241, 245, 249, 255))
        draw.text((x0 + 12, y0 + cell_h - 22), meta, fill=(148, 163, 184, 255))

    sheet.save(PREVIEW_PATH)
    return PREVIEW_PATH


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, str, Path]] = []
    for item_id, meta, fn in ITEMS:
        cv = fn()
        out_path = PIECES_DIR / f"{item_id}.png"
        cv.save(out_path)
        written.append((item_id, meta, out_path))
        print(f"Generated {out_path.relative_to(REPO_ROOT)} ({cv.w}x{cv.h})")
    prev = build_preview_4x(written)
    print(f"Generated {prev.relative_to(REPO_ROOT)}")


if __name__ == "__main__":
    main()
