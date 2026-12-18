#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for J20 batch j20_b03.

Theme: Rainy Season Hydrangeas (Ajisai), Copper Rain Chain, Umbrellas & Teru-Teru-Bozu (10 sprites)
Locked Palette: harness/object-gen-v2/palettes/fable-city.json (pv=0, av=0, #000000=0px)
Perspective: True 3/4 orthographic RPG top-down, top-left lighting, 100% unmanned.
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
PIECES_DIR = BATCH_DIR / "pieces"
REPO_ROOT = BATCH_DIR.parents[3]
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "fable-city.json"


def load_ramps() -> dict[str, list[tuple[int, int, int]]]:
    raw = json.loads(PALETTE_PATH.read_text(encoding="utf-8"))
    ramps: dict[str, list[tuple[int, int, int]]] = {}
    for name, hexes in raw["ramps"].items():
        cols: list[tuple[int, int, int]] = []
        for h in hexes:
            s = h.lstrip("#")
            rgb = (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16))
            assert rgb != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


def C(ramp: str, idx: int) -> tuple[int, int, int]:
    arr = R[ramp]
    return arr[max(0, min(len(arr) - 1, idx))]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.buf = np.zeros((h, w, 4), dtype=np.uint8)

    def px(self, x: int, y: int, rgb: tuple[int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.buf[y, x, 0] = rgb[0]
            self.buf[y, x, 1] = rgb[1]
            self.buf[y, x, 2] = rgb[2]
            self.buf[y, x, 3] = 255

    def get_a(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return int(self.buf[y, x, 3])
        return 0

    def get_rgb(self, x: int, y: int) -> tuple[int, int, int]:
        return (int(self.buf[y, x, 0]), int(self.buf[y, x, 1]), int(self.buf[y, x, 2]))

    def px_if_empty(self, x: int, y: int, rgb: tuple[int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
            self.px(x, y, rgb)

    def hline(self, x0: int, x1: int, y: int, rgb: tuple[int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, rgb)

    def vline(self, x: int, y0: int, y1: int, rgb: tuple[int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, rgb)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, rgb)

    def line(self, x0: int, y0: int, x1: int, y1: int, rgb: tuple[int, int, int]) -> None:
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        x, y = x0, y0
        while True:
            self.px(x, y, rgb)
            if x == x1 and y == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x += sx
            if e2 <= dx:
                err += dx
                y += sy

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, rgb: tuple[int, int, int]) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, rgb)

    def ellipse_ring(
        self,
        cx: float,
        cy: float,
        rx: float,
        ry: float,
        rgb: tuple[int, int, int],
        thickness: float = 0.28,
    ) -> None:
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        inner = max(0.0, 1.0 - thickness)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / max(0.5, rx)
                ny = (y - cy) / max(0.5, ry)
                d = math.sqrt(nx * nx + ny * ny)
                if inner <= d <= 1.04:
                    self.px(x, y, rgb)

    def save(self, out_path: Path) -> None:
        out_path.parent.mkdir(parents=True, exist_ok=True)
        Image.fromarray(self.buf, mode="RGBA").save(out_path)


# ---------------------------------------------------------------------------
# Reusable botanical & Japanese garden drawing primitives
# ---------------------------------------------------------------------------

def draw_serrated_leaf(
    cv: Canvas,
    cx: float,
    cy: float,
    dx: float,
    dy: float,
    length: float,
    half_w: float,
    tone_shift: int = 0,
    ramp: str = "foliage",
) -> None:
    """Draw a single pointed serrated hydrangea leaf blade along direction (dx, dy)."""
    mag = max(1e-5, math.hypot(dx, dy))
    ux, uy = dx / mag, dy / mag
    px_v, py_v = -uy, ux

    steps = int(max(4, round(length * 1.6)))
    c_out = C(ramp, 0)
    c_dark = C(ramp, max(1, 1 + tone_shift))
    c_mid = C(ramp, max(1, min(5, 2 + tone_shift)))
    c_lit = C(ramp, max(2, min(5, 3 + tone_shift)))
    c_hi = C(ramp, max(3, min(6, 4 + tone_shift)))

    for i in range(steps + 1):
        t = i / steps
        # Broad middle tapering to sharp serrated tip
        prof = math.sin(math.pi * (t ** 0.82))
        tooth = 0.55 if (i % 2 == 1 and 0.2 < t < 0.85) else 0.0
        w_here = half_w * prof + tooth
        bx = cx + ux * (t * length)
        by = cy + uy * (t * length)
        iw = int(math.ceil(w_here + 0.6))
        for k in range(-iw, iw + 1):
            fx = int(round(bx + px_v * k))
            fy = int(round(by + py_v * k))
            ak = abs(k)
            if ak > w_here + 0.35:
                continue
            if ak >= w_here - 0.45 or t > 0.92:
                col = c_out if (fy > cy + 1 and k >= 0) else c_dark
            else:
                # Top-left directional lighting across the two leaf halves + midrib
                light_score = -(fx - cx) * 0.08 - (fy - cy) * 0.12 - (0.35 if k < 0 else -0.2)
                if k == 0 and 0.15 < t < 0.8:
                    col = c_hi if light_score > -0.3 else c_lit
                elif light_score > 0.12:
                    col = c_hi
                elif light_score > -0.25:
                    col = c_lit
                else:
                    col = c_mid
            cv.px(fx, fy, col)


def draw_leaf_mound(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    seed: int,
    ramp: str = "foliage",
) -> None:
    """Build a multi-clustered serrated hydrangea foliage bush (never a smooth oval)."""
    rng = random.Random(seed)
    # 1) Deep interior shadow core so gaps between leaf clusters are dark green/teal
    for y in range(cy - ry + 2, cy + ry):
        for x in range(cx - rx + 3, cx + rx - 2):
            nx = (x - cx) / max(1.0, rx - 2)
            ny = (y - cy) / max(1.0, ry - 1.5)
            jitter = 0.14 * math.sin(x * 0.9 + seed) + 0.12 * math.cos(y * 1.1 - seed)
            if nx * nx + ny * ny <= 0.86 + jitter:
                cv.px(x, y, C(ramp, 0) if ny > 0.25 else C(ramp, 1))

    # 2) Outer ring of radiating serrated hydrangea leaves
    num_outer = max(12, int((rx + ry) * 0.72))
    for i in range(num_outer):
        ang = (2 * math.pi * i) / num_outer + rng.uniform(-0.14, 0.14)
        ax = cx + math.cos(ang) * (rx * 0.48)
        ay = cy + math.sin(ang) * (ry * 0.48)
        dx = math.cos(ang)
        dy = math.sin(ang) * 0.82
        tone = 1 if (dy < -0.15 and dx < 0.35) else (0 if dy < 0.35 else -1)
        draw_serrated_leaf(
            cv,
            ax,
            ay,
            dx,
            dy,
            length=rng.uniform(5.2, 7.6),
            half_w=rng.uniform(2.1, 2.9),
            tone_shift=tone,
            ramp=ramp,
        )

    # 3) Upper-mid layered leaf pockets for 3/4 canopy richness
    num_inner = max(8, num_outer // 2)
    for i in range(num_inner):
        ang = rng.uniform(0, 2 * math.pi)
        dist = rng.uniform(0.1, 0.45)
        ax = cx + math.cos(ang) * rx * dist
        ay = cy - 1 + math.sin(ang) * ry * dist
        dx = math.cos(ang + rng.uniform(-0.4, 0.4))
        dy = math.sin(ang + rng.uniform(-0.4, 0.4)) * 0.8
        tone = 1 if (ay <= cy and ax <= cx + 4) else 0
        draw_serrated_leaf(
            cv,
            ax,
            ay,
            dx,
            dy,
            length=rng.uniform(4.5, 6.2),
            half_w=rng.uniform(1.9, 2.6),
            tone_shift=tone,
            ramp=ramp,
        )


FLOWER_SCHEMES: dict[str, list[tuple[int, int, int]]] = {
    # [0: deep crevice, 1: shadow sepal, 2: mid sepal, 3: bright sepal, 4: highlight sepal, 5: center eye]
    "sky": [
        C("blue", 1),
        C("blue", 2),
        C("blue", 3),
        C("blue", 4),
        C("blue", 5),
        C("coolwhite", 5),
    ],
    "periwinkle": [
        C("navy", 1),
        C("navy", 2),
        C("navy", 3),
        C("blue", 4),
        C("coolwhite", 4),
        C("white", 6),
    ],
    "violet": [
        C("navy", 1),
        C("navy", 2),
        C("navy", 4),
        C("navy", 5),
        C("pink", 4),
        C("white", 5),
    ],
    "pink": [
        C("pink", 1),
        C("pink", 2),
        C("pink", 3),
        C("pink", 4),
        C("pink", 5),
        C("white", 6),
    ],
    "rose": [
        C("pink", 0),
        C("pink", 1),
        C("pink", 2),
        C("pink", 3),
        C("pink", 4),
        C("pink", 5),
    ],
    "lavender": [
        C("navy", 1),
        C("pink", 2),
        C("navy", 4),
        C("pink", 4),
        C("coolwhite", 4),
        C("white", 5),
    ],
}


def draw_floret(
    cv: Canvas,
    fx: int,
    fy: int,
    pal: Sequence[tuple[int, int, int]],
    lit_level: int,
    compact: bool = False,
) -> None:
    """Draw a 4-sepal hydrangea floret (+ or 2x2 blossom) at (fx, fy)."""
    # lit_level in {0: shaded bottom-right, 1: mid, 2: sunlit top-left}
    c_crev = pal[0]
    if compact:
        c_main = pal[1 + lit_level]
        c_hi = pal[min(4, 2 + lit_level)]
        cv.px(fx, fy, c_hi)
        cv.px(fx + 1, fy, c_main)
        cv.px(fx, fy + 1, c_main)
        cv.px(fx + 1, fy + 1, pal[max(0, lit_level)])
        return

    c_top = pal[min(4, 2 + lit_level)]
    c_left = pal[min(4, 2 + lit_level)]
    c_right = pal[1 + max(0, lit_level - 1)]
    c_bot = pal[max(0, lit_level)]
    c_eye = pal[5] if lit_level >= 2 else pal[min(4, 2 + lit_level)]

    cv.px(fx, fy - 1, c_top)
    cv.px(fx - 1, fy, c_left)
    cv.px(fx + 1, fy, c_right)
    cv.px(fx, fy + 1, c_bot)
    cv.px(fx, fy, c_eye)
    # Subtle dark separation in diagonal nooks if within dark core
    if lit_level == 0:
        cv.px(fx + 1, fy + 1, c_crev)


def draw_hydrangea_globe(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: float,
    ry: float,
    scheme: str,
    seed: int,
) -> None:
    """Draw a spherical 3/4 hydrangea flower head composed of crisp 4-sepal florets."""
    pal = FLOWER_SCHEMES[scheme]
    rng = random.Random(seed)

    # 1) Dark rounded under-cup so florets pop cleanly from foliage
    for y in range(int(cy - ry), int(cy + ry) + 2):
        for x in range(int(cx - rx), int(cx + rx) + 2):
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            wob = 0.08 * math.sin(x * 1.7 + y * 1.3 + seed)
            if nx * nx + ny * ny <= 0.96 + wob:
                if ny > 0.35 or nx > 0.45:
                    cv.px(x, y, pal[0])
                elif ny > -0.1:
                    cv.px(x, y, pal[1])
                else:
                    cv.px(x, y, pal[2])

    # 2) Pack staggered grid of 4-sepal florets from bottom-right (shadow) to top-left (sunlit)
    pts: list[tuple[float, int, int]] = []
    step_x = 3 if rx >= 4.5 else 2
    step_y = 2
    row_idx = 0
    for fy in range(int(cy - ry + 1), int(cy + ry), step_y):
        offset = (row_idx % 2) * (step_x // 2 + 1)
        row_idx += 1
        for fx in range(int(cx - rx + 1) + offset, int(cx + rx), step_x):
            jx = fx + rng.choice([0, 0, -1, 1]) if rx >= 5.0 else fx
            jy = fy
            nx = (jx - cx) / max(1.0, rx - 0.4)
            ny = (jy - cy) / max(1.0, ry - 0.3)
            if nx * nx + ny * ny <= 0.95:
                # Sort key: draw shaded lower-right first, sunlit upper-left last
                score = -(nx * 0.65 + ny * 0.85)
                pts.append((score, jx, jy))

    pts.sort(key=lambda t: t[0])
    for score, jx, jy in pts:
        if score < -0.22:
            lit = 0
        elif score < 0.25:
            lit = 1
        else:
            lit = 2
        draw_floret(cv, jx, jy, pal, lit, compact=(rx < 4.2))


# ---------------------------------------------------------------------------
# 1. jp-j20-ajisai-blue (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------

def make_ajisai_blue() -> Canvas:
    cv = Canvas(48, 32)
    # Opaque 2-step ground shadow (top-left light -> shadow shifted slightly bottom-right)
    cv.ellipse_fill(25, 28, 19.5, 2.8, C("ink", 0))
    cv.ellipse_fill(24, 27, 17.5, 2.5, C("foliage", 0))

    # Glimpsed wet dark woody stems at base
    for sx in (15, 22, 26, 32):
        cv.vline(sx, 24, 28, C("darkwood", 2))
        cv.vline(sx + 1, 25, 28, C("wood", 2))

    # Multi-clustered dark green serrated leaf canopy
    draw_leaf_mound(cv, 17, 18, 14, 10, seed=101, ramp="foliage")
    draw_leaf_mound(cv, 30, 18, 14, 10, seed=102, ramp="foliage")
    draw_leaf_mound(cv, 24, 14, 13, 9, seed=103, ramp="foliage")

    # Back / upper-crown flower globes
    draw_hydrangea_globe(cv, 16, 9, 5.6, 4.4, "sky", seed=11)
    draw_hydrangea_globe(cv, 30, 9, 5.8, 4.5, "periwinkle", seed=12)

    # Mid-flank globes
    draw_hydrangea_globe(cv, 8, 16, 4.8, 4.0, "periwinkle", seed=13)
    draw_hydrangea_globe(cv, 39, 16, 5.0, 4.1, "sky", seed=14)

    # Interleaving serrated leaves overlapping lower edge of back globes for 3D depth
    draw_serrated_leaf(cv, 22, 13, -0.4, -0.8, 4.5, 1.8, tone_shift=1)
    draw_serrated_leaf(cv, 24, 13, 0.5, -0.7, 4.5, 1.8, tone_shift=1)
    draw_serrated_leaf(cv, 12, 21, -0.9, 0.5, 5.2, 2.1, tone_shift=0)
    draw_serrated_leaf(cv, 35, 21, 0.9, 0.5, 5.2, 2.1, tone_shift=-1)

    # Front-elevation prominent hydrangea globes
    draw_hydrangea_globe(cv, 16, 19, 5.6, 4.5, "periwinkle", seed=15)
    draw_hydrangea_globe(cv, 26, 17, 5.8, 4.6, "sky", seed=16)
    draw_hydrangea_globe(cv, 33, 22, 4.7, 3.8, "violet", seed=17)

    # Crisp bottom-skirt leaf tips & glistening rainwater beads on leaves
    draw_serrated_leaf(cv, 21, 24, -0.3, 0.9, 4.6, 1.9, tone_shift=0)
    draw_serrated_leaf(cv, 25, 24, 0.2, 0.9, 4.5, 1.9, tone_shift=-1)
    for dx, dy in ((6, 21), (22, 25), (42, 20)):
        cv.px(dx, dy, C("glass", 6))
        cv.px(dx + 1, dy + 1, C("teal", 1))
    return cv


# ---------------------------------------------------------------------------
# 2. jp-j20-ajisai-pink (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------

def make_ajisai_pink() -> Canvas:
    cv = Canvas(48, 32)
    cv.ellipse_fill(25, 28, 20.0, 2.8, C("ink", 0))
    cv.ellipse_fill(23, 27, 18.0, 2.5, C("foliage", 0))

    # Temple garden woody base branches
    for sx, tx in ((13, 15), (20, 21), (28, 27), (35, 33)):
        cv.line(sx, 28, tx, 23, C("darkwood", 2))
        cv.line(sx + 1, 28, tx + 1, 24, C("wood", 3))

    # Distinct twin-crown dark serrated foliage (foliage + deep emerald midori accents)
    draw_leaf_mound(cv, 15, 17, 13, 10, seed=201, ramp="foliage")
    draw_leaf_mound(cv, 32, 18, 13, 10, seed=202, ramp="foliage")
    draw_leaf_mound(cv, 23, 15, 12, 9, seed=203, ramp="green")

    # Upper blossom domes (soft pink, rose, and lavender)
    draw_hydrangea_globe(cv, 13, 9, 5.7, 4.5, "pink", seed=21)
    draw_hydrangea_globe(cv, 24, 10, 5.2, 4.2, "lavender", seed=22)
    draw_hydrangea_globe(cv, 35, 11, 5.3, 4.3, "rose", seed=23)

    # Mid foliage leaves tucking between tiers
    draw_serrated_leaf(cv, 19, 14, -0.2, -0.9, 4.4, 1.8, tone_shift=1)
    draw_serrated_leaf(cv, 29, 14, 0.3, -0.8, 4.4, 1.8, tone_shift=0)
    draw_serrated_leaf(cv, 5, 20, -0.9, 0.4, 4.8, 2.0, tone_shift=0)
    draw_serrated_leaf(cv, 42, 21, 0.9, 0.4, 4.8, 2.0, tone_shift=-1)

    # Lower/front blossom clusters
    draw_hydrangea_globe(cv, 8, 19, 4.6, 3.8, "lavender", seed=24)
    draw_hydrangea_globe(cv, 19, 19, 5.7, 4.5, "rose", seed=25)
    draw_hydrangea_globe(cv, 30, 19, 5.5, 4.4, "pink", seed=26)
    draw_hydrangea_globe(cv, 40, 20, 4.4, 3.6, "lavender", seed=27)

    # Lower serrated leaves + dewdrops
    draw_serrated_leaf(cv, 14, 24, -0.4, 0.85, 4.5, 1.9, tone_shift=0)
    draw_serrated_leaf(cv, 25, 24, 0.1, 0.9, 4.6, 1.9, tone_shift=0)
    draw_serrated_leaf(cv, 35, 24, 0.5, 0.85, 4.4, 1.8, tone_shift=-1)
    for dx, dy in ((14, 26), (25, 26), (43, 16)):
        cv.px(dx, dy, C("glass", 6))
    return cv


# ---------------------------------------------------------------------------
# 3. jp-j20-ajisai-stairs (4x3 = 64x48, Class B)
# ---------------------------------------------------------------------------

def make_ajisai_stairs() -> Canvas:
    cv = Canvas(64, 48)
    rng = random.Random(303)

    # Base ground shadow across bottom width
    cv.rect(4, 45, 59, 46, C("ink", 0))
    cv.hline(8, 56, 47, C("ink", 0))

    # Central Kamakura stone temple staircase (x=18..45, parallel vertical sides - true 3/4!)
    sx0, sx1 = 18, 45
    # Top landing slab (y=2..8)
    cv.rect(sx0, 2, sx1, 7, C("stone", 4))
    cv.hline(sx0, sx1, 2, C("stone", 1))
    cv.hline(sx0 + 1, sx1 - 1, 3, C("stone", 5))
    for jx in (25, 33, 39):
        cv.vline(jx, 3, 7, C("stone", 2))

    # 5 Descending stone steps (each: 4px horizontal top tread + 1px front nose bevel + 3px vertical riser)
    steps_y = [
        (8, 11, 12, 13, 15),
        (16, 19, 20, 21, 23),
        (24, 27, 28, 29, 31),
        (32, 35, 36, 37, 39),
        (40, 43, 44, 45, 46),
    ]
    joint_offsets = [
        (24, 31, 38),
        (22, 29, 36, 41),
        (25, 33, 40),
        (23, 30, 37),
        (26, 34, 41),
    ]
    for idx, (ty0, ty1, ny, ry0, ry1) in enumerate(steps_y):
        # Horizontal top tread plane
        for y in range(ty0, ty1 + 1):
            for x in range(sx0, sx1 + 1):
                # Slight rain-slicked center sheen, darker damp stone toward borders
                dist_c = abs(x - 31.5)
                if y == ty0:
                    col = C("stone", 2)  # shadow right under upper riser
                elif dist_c < 7 and (x + y) % 5 != 0:
                    col = C("stone", 5) if y == ty1 else C("stone", 4)
                else:
                    col = C("stone", 3) if (x + idx) % 4 == 0 else C("stone", 4)
                cv.px(x, y, col)

        # Front 1px nose edge highlight
        for x in range(sx0, sx1 + 1):
            cv.px(x, ny, C("stone", 5) if 21 <= x <= 41 else C("stone", 4))

        # Vertical front riser face
        for y in range(ry0, ry1 + 1):
            for x in range(sx0, sx1 + 1):
                if y == ry0:
                    col = C("pavement", 1)
                elif y == ry1:
                    col = C("stone", 1)
                else:
                    col = C("pavement", 2) if x > 33 else C("stone", 2)
                cv.px(x, y, col)

        # Vertical stone block mortar joints across tread & riser
        for jx in joint_offsets[idx]:
            cv.vline(jx, ty0 + 1, ty1, C("stone", 2))
            cv.vline(jx, ry0, ry1, C("stone", 0))

        # Velvety temple moss creeping along left/right step corners & riser cracks
        for mx in range(sx0, sx0 + 4 + (idx % 2)):
            cv.px(mx, ty0 + 1, C("moss", 2))
            cv.px(mx, ty1, C("moss", 3))
            if mx < sx0 + 3:
                cv.px(mx, ry0 + 1, C("moss", 1))
        for mx in range(sx1 - 3 - ((idx + 1) % 2), sx1 + 1):
            cv.px(mx, ty0 + 1, C("moss", 2))
            cv.px(mx, ty1, C("moss", 3))
            if mx > sx1 - 3:
                cv.px(mx, ry0 + 1, C("moss", 1))

    # Scattered tiny fallen blue hydrangea petals & wet sheen on the stone treads
    for px_x, px_y, pcol in (
        (26, 18, C("blue", 4)),
        (36, 26, C("navy", 4)),
        (23, 34, C("blue", 5)),
        (38, 42, C("blue", 4)),
        (29, 41, C("coolwhite", 4)),
    ):
        cv.px(px_x, px_y, pcol)
        cv.px(px_x + 1, px_y, C("blue", 3))

    # Mossy stone cheek curbs flanking the steps (x=16..18 and x=45..47)
    for y in range(3, 46):
        cv.px(16, y, C("stone", 1))
        cv.px(17, y, C("moss", 2) if y % 3 != 0 else C("stone", 3))
        cv.px(46, y, C("moss", 2) if y % 3 != 1 else C("stone", 3))
        cv.px(47, y, C("stone", 0))

    # Left and Right rich hydrangea embankments cascading slightly over the stone curbs
    for bank_cx, seed_base in ((10, 310), (53, 350)):
        draw_leaf_mound(cv, bank_cx, 12, 9, 8, seed=seed_base + 1)
        draw_leaf_mound(cv, bank_cx, 24, 10, 9, seed=seed_base + 2)
        draw_leaf_mound(cv, bank_cx, 36, 10, 9, seed=seed_base + 3)

    # Drape serrated leaves slightly across the stone curbs (x=17..20, x=43..46)
    for sy, sgn in ((13, 1), (26, 1), (38, 1)):
        draw_serrated_leaf(cv, 15, sy, 0.9, 0.35, 5.2, 2.0, tone_shift=0)
        draw_serrated_leaf(cv, 48, sy + 1, -0.9, 0.35, 5.2, 2.0, tone_shift=0)

    # Left bank blooming blue & violet hydrangea globes (top to bottom)
    left_globes = [
        (11, 8, 4.8, 3.8, "sky", 31),
        (5, 15, 4.4, 3.6, "violet", 32),
        (14, 18, 5.0, 4.0, "periwinkle", 33),
        (7, 27, 4.8, 3.9, "sky", 34),
        (15, 30, 4.9, 3.9, "violet", 35),
        (9, 39, 5.2, 4.1, "periwinkle", 36),
        (16, 40, 4.2, 3.4, "sky", 37),
    ]
    # Right bank blooming blue & violet hydrangea globes
    right_globes = [
        (52, 8, 4.8, 3.8, "periwinkle", 41),
        (58, 15, 4.4, 3.6, "sky", 42),
        (49, 19, 5.0, 4.0, "violet", 43),
        (56, 27, 4.9, 3.9, "periwinkle", 44),
        (48, 31, 4.8, 3.8, "sky", 45),
        (55, 39, 5.2, 4.1, "sky", 46),
        (47, 40, 4.2, 3.4, "violet", 47),
    ]
    for gx, gy, grx, gry, sch, sd in left_globes + right_globes:
        draw_hydrangea_globe(cv, gx, gy, grx, gry, sch, seed=sd)

    return cv


# ---------------------------------------------------------------------------
# 4. jp-j20-tsukubai-moss (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------

def make_tsukubai_moss() -> Canvas:
    cv = Canvas(48, 48)

    # 1) Rounded tea-garden drainage pebble bed (gorota-ishi) & moss skirt
    cv.ellipse_fill(24, 33, 19.5, 11.5, C("ink", 0))
    cv.ellipse_fill(24, 32, 18.5, 10.5, C("asphalt", 1))

    # Individual wet river pebbles in the drainage bed
    pebble_spots = [
        (10, 31, 2.5, 1.6), (14, 36, 2.8, 1.8), (19, 40, 2.6, 1.6),
        (25, 41, 3.0, 1.7), (31, 39, 2.8, 1.7), (36, 35, 2.5, 1.6),
        (9, 35, 2.2, 1.5), (38, 31, 2.3, 1.5), (22, 38, 2.2, 1.4),
    ]
    for px_c, py_c, prx, pry in pebble_spots:
        cv.ellipse_fill(px_c, py_c, prx, pry, C("pavement", 1))
        cv.ellipse_fill(px_c - 0.4, py_c - 0.3, prx * 0.7, pry * 0.65, C("pavement", 3))
        cv.px(int(px_c - 1), int(py_c - 1), C("tile", 4))

    # Lush moss cushions & tiny fern fronds framing the stone basin
    for mx, my, mrx, mry in ((10, 26, 5.0, 3.2), (37, 27, 5.2, 3.4), (36, 38, 4.5, 2.8), (12, 39, 4.5, 2.6)):
        cv.ellipse_fill(mx, my, mrx, mry, C("moss", 1))
        cv.ellipse_fill(mx - 0.5, my - 0.5, mrx * 0.78, mry * 0.75, C("moss", 3))
        cv.ellipse_fill(mx - 1.0, my - 0.9, mrx * 0.45, mry * 0.45, C("moss", 4))
    draw_serrated_leaf(cv, 9, 24, -0.8, -0.5, 5.5, 1.9, tone_shift=0, ramp="foliage")
    draw_serrated_leaf(cv, 11, 23, -0.3, -0.9, 5.0, 1.7, tone_shift=1, ramp="foliage")

    # Companion garden rock (teshoku-ishi) on bottom-right with true 3/4 top plane + front face
    cv.ellipse_fill(38, 34, 5.2, 4.0, C("stone", 0))
    cv.ellipse_fill(38, 34, 4.5, 3.4, C("stone", 2))
    cv.ellipse_fill(37.6, 32.3, 4.0, 2.2, C("stone", 4))
    cv.hline(35, 39, 31, C("stone", 5))
    cv.px(39, 32, C("moss", 3))
    cv.px(40, 33, C("moss", 2))

    # 2) Carved Squat Granite Water Basin (Tsukubai) — Class A 3/4 cylinder/drum
    bx, by_top = 23, 22
    # Front stone elevation / carved belly (y=22..37)
    for y in range(22, 38):
        t = (y - 22) / 15.0
        # Gently rounded stone drum tapering slightly at very bottom
        half_w = 11.2 - 1.8 * (max(0.0, t - 0.55) ** 1.4) * 3.0
        x0 = int(round(bx - half_w))
        x1 = int(round(bx + half_w))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 37:
                col = C("stone", 0)
            elif y >= 35:
                col = C("moss", 1) if (x + y) % 3 == 0 else C("stone", 1)
            else:
                nx = (x - bx) / max(1.0, half_w)
                # Top-left directional cylindrical shading + organic moss clusters (no 1px checkerboard)
                in_right_moss = (
                    (x >= bx + 3 and 25 <= y <= 29)
                    or (x >= bx + 1 and 28 <= y <= 33 and (x - y) % 5 != 0)
                    or (x <= bx - 5 and y >= 31)
                )
                if in_right_moss:
                    if y <= 27 or nx < 0.25:
                        col = C("moss", 3) if (x + y * 2) % 4 == 0 else C("moss", 2)
                    else:
                        col = C("moss", 1)
                elif nx < -0.35:
                    col = C("stone", 4) if y < 29 else C("stone", 3)
                elif nx < 0.25:
                    col = C("stone", 3) if y < 31 else C("stone", 2)
                else:
                    col = C("stone", 1) if nx > 0.6 else C("stone", 2)
            cv.px(x, y, col)

    # 3/4 Top Plane of Tsukubai (10px deep elliptical top: y=17..26)
    cv.ellipse_fill(bx, 22, 11.4, 5.4, C("stone", 1))
    cv.ellipse_fill(bx, 21.8, 10.6, 4.8, C("stone", 4))
    # Sunlit top-left rim bevel & front 1px rim highlight
    cv.ellipse_ring(bx - 0.3, 21.6, 10.2, 4.5, C("stone", 5), thickness=0.22)
    # Plush green moss draped over back-left & right rim of the stone top plane
    for mx, my in ((14, 20), (15, 19), (16, 19), (15, 21), (30, 19), (31, 20), (32, 21), (31, 22), (29, 24), (30, 24)):
        cv.px(mx, my, C("moss", 4) if my <= 20 else C("moss", 3))

    # Recessed carved water cavity (tsukubai well, x=17..29, y=19..24)
    cv.ellipse_fill(bx, 21.6, 6.6, 3.0, C("stone", 1))
    cv.ellipse_fill(bx, 22.0, 6.0, 2.5, C("teal", 0))
    cv.ellipse_fill(bx - 0.3, 22.1, 5.0, 2.0, C("teal", 2))
    cv.ellipse_fill(bx - 0.5, 22.0, 3.6, 1.4, C("glass", 3))
    # Concentric water ripple where bamboo stream lands at (24, 21)
    cv.ellipse_ring(24, 21.5, 3.2, 1.3, C("glass", 5), thickness=0.35)
    cv.px(24, 21, C("white", 6))
    cv.px(25, 22, C("glass", 6))

    # 3) Back Bamboo Spout (Kakehi) with 3/4 elliptical cap & black palm-twine knot
    # Vertical bamboo post at x=31..35, y=4..22
    for y in range(5, 21):
        cv.px(31, y, C("foliage", 1))
        cv.px(32, y, C("moss", 4))
        cv.px(33, y, C("moss", 3))
        cv.px(34, y, C("foliage", 2))
        cv.px(35, y, C("foliage", 0))
    # Bamboo culm node rings
    for ny in (10, 16):
        cv.hline(31, 35, ny, C("foliage", 1))
        cv.hline(32, 34, ny - 1, C("moss", 5))
    # 3/4 elliptical cut bamboo top cap (4px deep: y=3..6)
    cv.ellipse_fill(33, 4.5, 2.6, 1.6, C("foliage", 1))
    cv.ellipse_fill(33, 4.4, 2.0, 1.1, C("straw", 4))
    cv.px(33, 4, C("straw", 2))

    # Angled bamboo water spout pipe projecting forward-left from post (x=24..33, y=11..16)
    for i in range(9):
        px_s = 32 - i
        py_s = 11 + (i // 2)
        cv.px(px_s, py_s - 1, C("foliage", 1))
        cv.px(px_s, py_s, C("moss", 5) if i % 3 != 0 else C("moss", 4))
        cv.px(px_s, py_s + 1, C("moss", 3))
        cv.px(px_s, py_s + 2, C("foliage", 0))
    # Black palm-fiber rope tie (shuro-nawa) binding spout to vertical post
    for rx_k, ry_k in ((31, 11), (32, 11), (33, 12), (32, 12), (31, 12), (33, 11)):
        cv.px(rx_k, ry_k, C("kuro", 0))
    # Open bamboo spout tip & sparkling pouring water stream
    cv.px(24, 15, C("foliage", 0))
    cv.px(24, 16, C("glass", 6))
    for wy in range(16, 22):
        cv.px(24, wy, C("white", 6) if wy % 2 == 0 else C("glass", 5))
        if wy >= 18:
            cv.px(25, wy, C("glass", 4))

    # 4) Twin Bamboo Rest Bars + Cedar Wooden Dipper (Hishaku) across front rim
    cv.hline(13, 33, 24, C("straw", 4))
    cv.hline(13, 33, 25, C("wood", 1))
    # Hishaku cup (x=16..20, y=21..25) with 3/4 oval open top + slender wooden handle
    cv.rect(16, 22, 20, 25, C("cedar", 3))
    cv.vline(16, 22, 24, C("cedar", 5))
    cv.vline(20, 22, 25, C("wood", 1))
    cv.hline(16, 20, 25, C("wood", 1))
    # 3/4 top rim of cedar cup
    cv.hline(16, 20, 21, C("cedar", 6))
    cv.hline(17, 19, 22, C("glass", 4))  # water inside ladle cup!
    # Angled wooden handle extending right
    cv.line(21, 23, 32, 22, C("cedar", 5))
    cv.line(21, 24, 32, 23, C("wood", 2))

    return cv


# ---------------------------------------------------------------------------
# 5. jp-j20-rain-chain-kw (2x4 = 32x64, Class A)
# ---------------------------------------------------------------------------

def make_rain_chain_kw() -> Canvas:
    cv = Canvas(32, 64)

    # 1) Top Traditional Japanese Kawara Tiled Eaves & Copper Gutter (y=1..15)
    # 3/4 sloped roof tiles (y=1..8, x=2..29) showing 4 curved tile flutes
    cv.rect(2, 1, 29, 8, C("kawara", 2))
    cv.vline(2, 1, 9, C("kawara", 0))
    cv.vline(29, 1, 9, C("kawara", 0))
    cv.hline(2, 29, 1, C("kawara", 0))
    for col_idx, tx in enumerate((5, 11, 17, 23)):
        # Concave pan tile (hiragawara)
        for y in range(2, 8):
            cv.hline(tx, tx + 3, y, C("kawara", 3) if y < 5 else C("kawara", 2))
        # Convex roll tile ridge (marugawara) + round nokimaru end cap
        for y in range(2, 8):
            cv.px(tx + 4, y, C("kawara", 5))
            cv.px(tx + 5, y, C("kawara", 1))
        # Round eaves-end cap (nokimaru) at y=7..9
        cv.rect(tx + 3, 7, tx + 5, 9, C("kawara", 4))
        cv.px(tx + 4, 8, C("kawara", 6))
        cv.hline(tx, tx + 2, 8, C("kawara", 4))
        cv.hline(tx, tx + 5, 9, C("kawara", 0))

    # Dark cedar fascia beam (y=10..11) + copper eaves gutter (nokidoi, y=11..14)
    cv.hline(3, 28, 10, C("darkwood", 2))
    cv.hline(3, 28, 11, C("rooftile", 5))  # copper gutter top rim highlight
    cv.hline(3, 28, 12, C("rooftile", 3))
    cv.hline(3, 28, 13, C("cha", 2))
    cv.hline(4, 27, 14, C("cha", 0))
    # Copper collector funnel (shuusuiki) centered at x=13..18, y=13..16
    cv.rect(13, 13, 18, 15, C("rooftile", 4))
    cv.vline(13, 13, 15, C("rooftile", 5))
    cv.vline(18, 13, 15, C("cha", 1))
    cv.hline(14, 17, 16, C("cha", 2))

    # 2) Bottom Carved Stone Catch Basin (Mizubachi) — drawn before bottom link so chain enters cleanly
    # Ground shadow (y=60..62)
    cv.ellipse_fill(16, 60.5, 12.2, 2.3, C("ink", 0))

    # Front stone basin elevation (y=49..60, x=4..27)
    for y in range(49, 61):
        t = (y - 49) / 11.0
        hw = 11.5 - 1.5 * (t ** 1.6)
        x0, x1 = int(round(16 - hw)), int(round(16 + hw))
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 60:
                col = C("stone", 0)
            else:
                nx = (x - 16) / max(1.0, hw)
                if y >= 58 and (x + y) % 3 == 0:
                    col = C("moss", 2) if nx < 0 else C("moss", 1)
                elif nx < -0.35:
                    col = C("stone", 4)
                elif nx < 0.25:
                    col = C("stone", 3) if (x % 4 != 0) else C("pavement", 2)
                else:
                    col = C("stone", 1) if nx > 0.6 else C("stone", 2)
            cv.px(x, y, col)

    # 3/4 Elliptical Stone Basin Top Plane (8px deep: y=45..52)
    cv.ellipse_fill(16, 48.5, 11.6, 4.2, C("stone", 0))
    cv.ellipse_fill(16, 48.5, 10.8, 3.6, C("stone", 4))
    cv.ellipse_ring(16, 48.4, 10.5, 3.4, C("stone", 5), thickness=0.25)
    # Moss accent on left/right rim
    for mx, my in ((6, 49), (7, 50), (25, 48), (26, 49)):
        cv.px(mx, my, C("moss", 3))

    # Pebble-filled inner catch bowl + glistening rainwater pool
    cv.ellipse_fill(16, 48.6, 8.2, 2.5, C("asphalt", 1))
    for px_p, py_p, pc in (
        (10, 48, C("pavement", 3)), (12, 49, C("tile", 3)), (14, 50, C("stone", 3)),
        (19, 50, C("pavement", 2)), (21, 49, C("tile", 4)), (22, 48, C("stone", 3)),
        (11, 47, C("stone", 2)), (19, 47, C("pavement", 3)),
    ):
        cv.px(px_p, py_p, pc)
        cv.px(px_p + 1, py_p, C("asphalt", 3))

    # Water splash ring at center of pebbles (x=13..19, y=47..50)
    cv.ellipse_fill(16, 48.6, 3.6, 1.5, C("teal", 2))
    cv.ellipse_ring(16, 48.6, 3.4, 1.4, C("glass", 5), thickness=0.4)
    cv.px(15, 48, C("white", 6))
    cv.px(17, 49, C("glass", 6))

    # 3) Copper-Cup Rain Chain (Kusari-doi: 5 flared lotus/tulip copper cups, y=17..48)
    cup_ys = [17, 23, 29, 35, 41]
    for idx, cy in enumerate(cup_ys):
        # Connecting bronze ring + trickling water thread above cup
        cv.px(15, cy - 1, C("cha", 3))
        cv.px(16, cy - 1, C("glass", 5))

        # Flared lotus-bell copper cup (width 7px at top rim x=12..19, tapering to 3px base at cy+3)
        # Top 3/4 open cup mouth rim (2px deep oval)
        cv.hline(13, 18, cy, C("cha", 1))
        cv.px(12, cy + 1, C("cha", 0))
        cv.px(13, cy + 1, C("cream", 5))      # bright wet copper rim highlight
        cv.px(14, cy + 1, C("rooftile", 5))
        cv.px(15, cy + 1, C("glass", 5))      # rainwater brimming inside cup!
        cv.px(16, cy + 1, C("rooftile", 3))
        cv.px(17, cy + 1, C("cha", 3))
        cv.px(18, cy + 1, C("cha", 1))
        cv.px(19, cy + 1, C("cha", 0))

        # Mid cup body (cy + 2)
        cv.px(13, cy + 2, C("cha", 0))
        cv.px(14, cy + 2, C("rooftile", 5))
        cv.px(15, cy + 2, C("rooftile", 4))
        cv.px(16, cy + 2, C("teal", 3) if idx % 2 == 1 else C("rooftile", 3))  # subtle verdigris patina
        cv.px(17, cy + 2, C("cha", 2))
        cv.px(18, cy + 2, C("cha", 0))

        # Tapered cup base (cy + 3)
        cv.px(14, cy + 3, C("cha", 0))
        cv.px(15, cy + 3, C("rooftile", 4))
        cv.px(16, cy + 3, C("cha", 3))
        cv.px(17, cy + 3, C("cha", 0))

        # Bottom ring + glistening water droplet falling to next cup
        cv.px(15, cy + 4, C("cha", 2))
        cv.px(16, cy + 4, C("white", 6) if idx % 2 == 0 else C("glass", 6))

    # Final chain link descending into the stone basin water splash (y=46..48)
    cv.px(15, 46, C("cha", 3))
    cv.px(16, 46, C("glass", 5))
    cv.px(16, 47, C("white", 6))
    cv.px(15, 48, C("cha", 2))

    # Falling tiny rain droplets beside the chain for atmosphere
    for rx_d, ry_d in ((10, 21), (21, 28), (11, 38), (20, 43)):
        cv.px(rx_d, ry_d, C("glass", 5))
        cv.px(rx_d, ry_d + 1, C("glass", 6))

    return cv


# ---------------------------------------------------------------------------
# 6. jp-j20-umbrella-rack (3x3 = 48x48, Class A)
# ---------------------------------------------------------------------------

def make_umbrella_rack() -> Canvas:
    cv = Canvas(48, 48)

    # Ground shadow under wooden stand (y=44..46)
    cv.rect(4, 44, 44, 46, C("ink", 0))
    cv.hline(6, 43, 43, C("ink", 0))

    # 1) Back timber frame & lower slatted drip-tray box (Class A 3/4 depth)
    # Recessed 3/4 drip-tray top/interior (y=36..40, 5px deep!)
    cv.rect(5, 36, 42, 40, C("darkwood", 1))
    cv.hline(5, 42, 35, C("darkwood", 0))
    cv.hline(6, 41, 36, C("wood", 3))  # back rim of drip tray
    # Slatted drain bars & pooled rainwater glints inside tray
    for sx in range(8, 40, 4):
        cv.hline(sx, sx + 1, 38, C("darkwood", 3))
    for wx in (12, 20, 28, 35):
        cv.px(wx, 39, C("glass", 5))
        cv.px(wx + 1, 39, C("glass", 3))

    # Front lip highlight + vertical front wooden kickboard of drip tray (y=40..44)
    cv.hline(5, 42, 40, C("cedar", 5))
    cv.rect(5, 41, 42, 43, C("wood", 3))
    cv.hline(5, 42, 43, C("darkwood", 2))
    cv.vline(5, 36, 44, C("darkwood", 0))
    cv.vline(42, 36, 44, C("darkwood", 0))
    # Corner block feet
    cv.rect(6, 44, 9, 45, C("darkwood", 2))
    cv.rect(38, 44, 41, 45, C("darkwood", 2))

    # Back left/right posts + horizontal hanging crossbar (y=14..16)
    for px_post in (8, 39):
        cv.vline(px_post, 12, 36, C("darkwood", 2))
        cv.vline(px_post + 1, 12, 36, C("wood", 2))
    cv.hline(7, 40, 14, C("darkwood", 0))
    cv.hline(7, 40, 15, C("cedar", 4))
    cv.hline(7, 40, 16, C("darkwood", 2))

    # 2) Four Colorful Japanese Umbrellas hanging neatly from the crossbar (100% unmanned!)
    # Hanging by J-hook handles at top -> conical semi-furled pleated canopy flaring toward bottom rib tips + bottom ferrule spike
    umbrellas = [
        (12, "clear"),
        (20, "yellow"),
        (28, "indigo"),
        (36, "coral"),
    ]
    for ux, kind in umbrellas:
        if kind == "clear":
            h_hi, h_sh = C("white", 6), C("coolwhite", 2)
            c_out = C("coolwhite", 1)
            c_sh, c_mid, c_lit, c_hi = C("glass", 3), C("coolwhite", 3), C("glass", 5), C("white", 6)
            strap = C("white", 5)
        elif kind == "yellow":
            h_hi, h_sh = C("cedar", 5), C("wood", 2)
            c_out = C("yellow", 0)
            c_sh, c_mid, c_lit, c_hi = C("yellow", 1), C("yellow", 3), C("yellow", 4), C("yellow", 5)
            strap = C("orange", 3)
        elif kind == "indigo":
            h_hi, h_sh = C("straw", 4), C("straw", 1)
            c_out = C("navy", 0)
            c_sh, c_mid, c_lit, c_hi = C("navy", 1), C("navy", 3), C("blue", 4), C("blue", 5)
            strap = C("coolwhite", 4)
        else:  # vermilion-pink / coral umbrella
            h_hi, h_sh = C("wood", 4), C("darkwood", 2)
            c_out = C("red", 0)
            c_sh, c_mid, c_lit, c_hi = C("red", 1), C("red", 3), C("red", 4), C("pink", 5)
            strap = C("cream", 5)

        # Curved J-hook handle hooking over bar at y=13..19
        cv.px(ux - 1, 13, h_hi)
        cv.px(ux, 13, h_hi)
        cv.px(ux - 2, 14, h_hi)
        cv.px(ux - 2, 15, h_sh)
        cv.px(ux, 14, h_hi)
        cv.vline(ux, 16, 19, h_hi)
        cv.vline(ux + 1, 16, 19, h_sh)

        # Conical semi-furled umbrella canopy (flares downward from top gather y=20 to scalloped rib hem y=33)
        for y in range(20, 34):
            if y <= 21:
                hw = 1
            elif y <= 26:
                hw = 2
            else:
                hw = 3
            for dx in range(-hw, hw + 1):
                # Scalloped umbrella rib tips at bottom hem (y == 33)
                if y == 33 and dx in (-2, 1):
                    continue
                x = ux + dx
                if dx == -hw:
                    col = c_out if y >= 27 else c_lit
                elif dx == hw:
                    col = c_out
                elif kind == "clear":
                    # Translucent vinyl: inner dark shaft faintly visible down center (dx==0), crisp white specular left rib
                    if dx == -hw + 1:
                        col = c_hi if y < 31 else c_lit
                    elif dx == 0:
                        col = C("steel", 3) if y % 2 == 0 else C("glass", 4)
                    else:
                        col = c_mid if dx < 0 else c_sh
                else:
                    # Opaque pleated cloth canopy with 3 distinct vertical rib folds
                    if dx == -hw + 1:
                        col = c_hi
                    elif dx == 0:
                        col = c_lit if y < 29 else c_mid
                    elif dx == -1:
                        col = c_mid  # pleat valley
                    else:
                        col = c_sh
                cv.px(x, y, col)

        # Fastening strap band at mid-body (y=26) + bottom metal ferrule tip (y=34..35)
        cv.hline(ux - 1, ux + 1, 26, strap)
        cv.px(ux, 34, C("steel", 5))
        cv.px(ux, 35, C("steel", 3))
        # Glistening raindrop dripping into the wooden tray below
        if ux in (12, 28):
            cv.px(ux, 37, C("white", 6))
        else:
            cv.px(ux - 1, 36, C("glass", 6))

    # 3) Front Vertical Timber Posts & 3/4 Slanted Cedar Shingle Roof Overhang (y=2..13)
    for px_f in (5, 41):
        cv.vline(px_f, 11, 41, C("darkwood", 0))
        cv.vline(px_f + 1, 11, 40, C("cedar", 4) if px_f == 5 else C("wood", 3))
        cv.vline(px_f + 2 if px_f == 5 else px_f - 1, 11, 40, C("wood", 2))

    # 3/4 Wooden Porch Rack Roof: 8px visible top plane (y=2..9) + 1px front lip (y=10) + 2px eaves shadow (y=11..12)
    cv.rect(3, 2, 44, 10, C("wood", 3))
    cv.hline(3, 44, 2, C("darkwood", 0))
    cv.vline(3, 2, 11, C("darkwood", 0))
    cv.vline(44, 2, 11, C("darkwood", 0))
    # Cedar roof plank courses & shingle seams on 3/4 top plane
    for y in range(3, 10):
        base_c = C("cedar", 5) if y <= 5 else (C("cedar", 4) if y <= 7 else C("wood", 4))
        cv.hline(4, 43, y, base_c)
    cv.hline(4, 43, 6, C("wood", 2))  # horizontal shingle lap line
    for rx_seam in range(8, 42, 6):
        cv.vline(rx_seam, 3, 5, C("wood", 2))
        cv.vline(rx_seam + 3, 7, 9, C("wood", 2))
    # Wet rain sheen & tiny moss touch on cedar roof
    cv.hline(6, 18, 3, C("cedar", 6))
    cv.px(40, 8, C("moss", 3))
    cv.px(41, 8, C("moss", 2))
    # Crisp 1px front roof edge highlight + 2px under-eaves shadow
    cv.hline(4, 43, 10, C("cedar", 6))
    cv.hline(4, 43, 11, C("darkwood", 0))
    cv.hline(7, 40, 12, C("darkwood", 1))
    # Raindrops dripping off roof eaves corners
    cv.px(4, 12, C("glass", 6))
    cv.px(43, 13, C("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# 7. jp-j20-teruteru-beam (3x2 = 48x32, Class A)
# ---------------------------------------------------------------------------

def make_teruteru_beam() -> Canvas:
    cv = Canvas(48, 32)

    # 1) Upper Veranda Eaves Roof Tile Strip (3/4 top plane: y=1..6, 6px deep) + Timber Beam (y=7..12)
    cv.rect(1, 1, 46, 6, C("kawara", 2))
    cv.hline(1, 46, 1, C("kawara", 0))
    cv.vline(1, 1, 7, C("kawara", 0))
    cv.vline(46, 1, 7, C("kawara", 0))

    # Curved ibushi-kawara tile ribs + round nokimaru eaves end caps
    for tx in range(3, 44, 6):
        for y in range(2, 6):
            cv.hline(tx, min(45, tx + 3), y, C("kawara", 3) if y < 4 else C("kawara", 2))
            if tx + 4 <= 45:
                cv.px(tx + 4, y, C("kawara", 5))
            if tx + 5 <= 45:
                cv.px(tx + 5, y, C("kawara", 1))
        if tx + 4 <= 45:
            cv.px(tx + 3, 5, C("kawara", 4))
            cv.px(tx + 4, 5, C("kawara", 6))
            cv.px(tx + 4, 6, C("kawara", 4))
    cv.hline(2, 45, 6, C("kawara", 0))

    # Thick Cedar Veranda Eaves Beam (y=7..12, x=2..45) with projecting rafter ends
    cv.hline(2, 45, 7, C("darkwood", 0))  # deep eaves shadow
    cv.rect(2, 8, 45, 11, C("wood", 4))
    cv.hline(3, 44, 8, C("cedar", 5))
    cv.hline(3, 44, 10, C("wood", 3))
    cv.hline(2, 45, 12, C("darkwood", 1))
    cv.vline(2, 7, 12, C("darkwood", 0))
    cv.vline(45, 7, 12, C("darkwood", 0))
    # Two projecting 3/4 square rafter pegs (taruki ends) at x=6..8 and x=39..41
    for rx in (6, 39):
        cv.rect(rx, 8, rx + 2, 11, C("darkwood", 1))
        cv.rect(rx, 9, rx + 1, 10, C("cedar", 5))
        cv.px(rx + 2, 9, C("wood", 2))

    # 2) Braided String & Three Blank White Cloth Teru-Teru-Bozu Charms (ZERO faces/people!)
    # Gently sagging twine cord beneath beam
    for x in range(6, 42):
        sag = int(round(2.2 * math.sin(math.pi * (x - 6) / 35.0)))
        sy = 12 + sag
        cv.px(x, sy, C("straw", 4) if x % 2 == 0 else C("red", 3))

    # Three blank white cloth weather charms at x=12, 24, 36
    # Strictly faceless white cotton heads + colored ribbon tie + pleated fluttering cloth skirt
    charms = [
        (12, 14, C("red", 3), C("red", 4), False),
        (24, 15, C("blue", 3), C("blue", 5), True),   # tiny brass bell on neck ribbon
        (36, 14, C("yellow", 3), C("yellow", 5), False),
    ]
    for cx, top_y, rib_sh, rib_hi, has_bell in charms:
        # Hanging knot thread up to cord
        cv.vline(cx, 13, top_y, C("straw", 4))

        # Blank white cloth spherical head (radius ~3.3px, pure shaded cloth, ZERO eyes/mouth!)
        hy = top_y + 3
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 11:
                    if dx == 3 or dy == 3 or (dx == 2 and dy == 2):
                        col = C("coolwhite", 1)
                    elif dx >= 1 or dy >= 2:
                        col = C("coolwhite", 3)
                    elif dx <= -1 and dy <= -1:
                        col = C("white", 6)
                    else:
                        col = C("white", 5)
                    cv.px(cx + dx, hy + dy, col)
        # Soft cloth outline around upper/left of white sphere so it reads crisply on any bg
        for ox, oy in ((-3, -1), (-3, 0), (-3, 1), (-2, -2), (-1, -3), (0, -3), (1, -3), (2, -2)):
            cv.px_if_empty(cx + ox, hy + oy, C("coolwhite", 1))

        # Neck ribbon tie (ny = top_y + 6)
        ny = top_y + 6
        cv.hline(cx - 2, cx + 2, ny, rib_sh)
        cv.px(cx - 1, ny, rib_hi)
        cv.px(cx, ny, rib_hi)
        cv.px(cx + 3, ny + 1, rib_sh)  # tiny fluttering ribbon tail
        if has_bell:
            cv.px(cx, ny + 1, C("yellow", 5))
            cv.px(cx + 1, ny + 1, C("yellow", 2))

        # Flared pleated white cloth skirt (7px tall: ny+1 .. ny+7, flaring from 5px to 9px)
        for sy_off in range(1, 8):
            y = ny + sy_off
            hw = 2 + (sy_off // 2)  # flares 2 -> 3 -> 4 -> 5
            if hw > 4:
                hw = 4
            # Slight breeze drift to the right at bottom hem
            drift = 1 if sy_off >= 5 else 0
            for dx in range(-hw, hw + 1):
                x = cx + dx + drift
                # Scalloped fluttering bottom hem on last row
                if sy_off == 7 and (dx in (-3, 0, 3)):
                    continue
                if dx == -hw or dx == hw:
                    col = C("coolwhite", 1)
                elif sy_off == 7:
                    col = C("coolwhite", 2)
                elif dx in (-2, 1):
                    # Vertical cloth pleat valley
                    col = C("coolwhite", 3) if dx < 0 else C("coolwhite", 2)
                elif dx < 0:
                    col = C("white", 6) if sy_off < 5 else C("white", 5)
                else:
                    col = C("white", 4) if dx == 0 else C("coolwhite", 3)
                if has_bell and sy_off == 1 and dx in (0, 1):
                    continue
                cv.px(x, y, col)

    # Shimmering raindrops dripping from eaves tiles beside the charms
    for rx_d, ry_d in ((4, 9), (4, 10), (18, 18), (30, 22), (43, 14), (43, 15)):
        cv.px(rx_d, ry_d, C("glass", 5) if ry_d % 2 == 0 else C("white", 6))

    return cv


# ---------------------------------------------------------------------------
# 8. jp-j20-wet-stone-brg (4x2 = 64x32, Class A)
# ---------------------------------------------------------------------------

def make_wet_stone_brg() -> Canvas:
    cv = Canvas(64, 32)

    # 1) Dark pond water margin & abutment shadow across lower strip
    cv.ellipse_fill(32, 26, 29.0, 4.5, C("teal", 0))
    cv.ellipse_fill(12, 26, 10.0, 4.2, C("ink", 0))
    cv.ellipse_fill(52, 26, 10.0, 4.2, C("ink", 0))

    # Back-side floating green lotus pads peeking behind bridge abutments
    for lx, ly, lrx, lry in ((8, 12, 4.5, 2.3), (55, 12, 4.8, 2.4)):
        cv.ellipse_fill(lx, ly, lrx, lry, C("foliage", 1))
        cv.ellipse_fill(lx - 0.3, ly - 0.2, lrx * 0.8, lry * 0.75, C("foliage", 3))
        cv.px(int(lx - 1), int(ly), C("glass", 6))

    # Helper: arch vertical offset dy(x) for x in 4..59 (0 at ends, -6 at center x=31.5)
    def arch_dy(x: int) -> int:
        t = max(0.0, min(1.0, (x - 6) / 51.0))
        return -int(round(6.0 * math.sin(math.pi * t)))

    # 2) Curved 3/4 Stone Footbridge (Soribashi: x=4..59)
    # At ends: back curb y=12..13, 3/4 stone deck y=14..21 (8px deep!), front curb y=22..23, arch/side wall y=24..28
    for x in range(4, 60):
        dy = arch_dy(x)
        y_bcurb = 12 + dy
        y_deck0 = 14 + dy
        y_deck1 = 21 + dy
        y_fcurb = 22 + dy
        y_arch1 = 27 + (dy // 2)  # arch ring thicker at abutments, graceful 5px crown at center

        # Outer abutment ends vertical cut
        if x in (4, 59):
            cv.vline(x, y_bcurb, 28, C("stone", 0))
            continue

        # Back stone parapet curb (2px tall)
        cv.px(x, y_bcurb, C("stone", 1))
        cv.px(x, y_bcurb + 1, C("moss", 3) if (x % 7 in (1, 2)) else C("stone", 4))

        # 3/4 Curved Stone Deck Top Plane (8px deep!)
        is_joint = (x in (10, 15, 20, 25, 31, 37, 42, 47, 52))
        for y in range(y_deck0, y_deck1 + 1):
            if y == y_deck0:
                col = C("stone", 2)  # shadow behind back curb
            elif is_joint:
                col = C("moss", 2) if (y + x) % 3 == 0 else C("pavement", 2)
            else:
                # Rain-slicked wet sheen across the curved crown (x=21..42), darker wet granite toward slopes
                crown = abs(x - 31.5)
                if crown < 10 and y in (y_deck0 + 2, y_deck0 + 3, y_deck0 + 4):
                    col = C("coolwhite", 4) if (crown < 5 and y == y_deck0 + 3) else C("stone", 5)
                elif crown < 18:
                    col = C("stone", 4) if (x + y) % 4 != 0 else C("pavement", 4)
                else:
                    col = C("stone", 3) if x < 32 else C("pavement", 3)
            cv.px(x, y, col)

        # Front stone parapet curb (1px bright top bevel + 1px dark step)
        cv.px(x, y_fcurb, C("stone", 5) if 18 <= x <= 44 else C("stone", 4))
        cv.px(x, y_fcurb + 1, C("stone", 2))

        # Front Stone Arch Elevation & Shaded Water Underpass
        in_arch_opening = 16 <= x <= 47
        arch_bottom = y_fcurb + 5 if in_arch_opening else 28
        for y in range(y_fcurb + 2, arch_bottom + 1):
            if y == arch_bottom and in_arch_opening:
                col = C("stone", 0)  # crisp dark arch intrados outline
            elif x in (13, 19, 25, 31, 37, 43, 49):
                col = C("stone", 1)  # radial voussoir stone joints
            elif y == y_fcurb + 2:
                col = C("pavement", 3) if x < 36 else C("pavement", 2)
            else:
                col = C("moss", 2) if (not in_arch_opening and y >= 26 and x % 3 == 0) else C("stone", 2)
            cv.px(x, y, col)

        # Dark reflective water under the stone arch (y > arch_bottom .. 28)
        if in_arch_opening:
            for y in range(arch_bottom + 1, 29):
                if y == arch_bottom + 1:
                    col = C("ink", 0)
                elif y == 27 and x % 5 in (1, 2):
                    col = C("glass", 3)  # subtle water reflection ripple under bridge
                else:
                    col = C("teal", 0) if y < 27 else C("teal", 1)
                cv.px(x, y, col)

    # 3) Four Carved Stone Newel Posts (Oyabashira with 3/4 pyramid caps) at both ends
    for px_post in (7, 55):
        # Back newel post
        cv.rect(px_post, 8, px_post + 2, 13, C("stone", 2))
        cv.hline(px_post, px_post + 2, 8, C("stone", 5))
        cv.px(px_post + 1, 7, C("stone", 6))
        cv.vline(px_post + 2, 8, 13, C("stone", 0))
        # Front newel post
        cv.rect(px_post, 18, px_post + 2, 24, C("stone", 3))
        cv.hline(px_post, px_post + 2, 18, C("stone", 5))
        cv.px(px_post + 1, 17, C("stone", 6))
        cv.vline(px_post + 2, 18, 24, C("stone", 0))

    # 4) Front-side Floating Green Lotus Pads with radial notches & raindrop pearls
    front_pads = [
        (11, 27, 5.5, 2.6, 1),
        (19, 29, 3.8, 1.8, -1),
        (52, 27, 5.6, 2.6, -1),
        (44, 29, 3.8, 1.8, 1),
    ]
    for lx, ly, lrx, lry, cleft_dir in front_pads:
        cv.ellipse_fill(lx, ly + 0.5, lrx, lry, C("teal", 0))
        cv.ellipse_fill(lx, ly, lrx, lry, C("foliage", 1))
        cv.ellipse_fill(lx - 0.3, ly - 0.2, lrx * 0.82, lry * 0.78, C("foliage", 4))
        cv.ellipse_fill(lx - 0.8, ly - 0.4, lrx * 0.45, lry * 0.45, C("green", 4))
        # Radial lotus pad cleft + glistening raindrop pearl
        cv.line(int(lx), int(ly), int(lx + cleft_dir * lrx), int(ly), C("teal", 1))
        cv.px(int(lx - 1), int(ly), C("white", 6))
        cv.px(int(lx), int(ly), C("glass", 5))

    return cv


# ---------------------------------------------------------------------------
# 9. jp-j20-lotus-leaf-cl (3x2 = 48x32, Class B)
# ---------------------------------------------------------------------------

def draw_peltate_lotus_leaf(
    cv: Canvas,
    cx: int,
    cy: int,
    rx: float,
    ry: float,
    is_taro: bool = False,
    seed: int = 1,
) -> None:
    """Draw a broad 3/4 cupped emerald lotus or heart-shaped taro leaf with veins & raindrop pool."""
    # Dark underside shadow & sturdy stem below leaf
    cv.vline(cx, int(cy + ry - 1), min(29, int(cy + ry + 6)), C("foliage", 0))
    cv.vline(cx - 1, int(cy + ry - 1), min(29, int(cy + ry + 5)), C("foliage", 2))

    x0, x1 = int(cx - rx - 2), int(cx + rx + 2)
    y0, y1 = int(cy - ry - 2), int(cy + ry + 2)
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            ang = math.atan2(ny, nx)
            if is_taro:
                # Heart-shaped taro blade pointing bottom-right with top-left basal notch
                r_mod = 0.94 + 0.14 * math.cos(ang - 0.7) - 0.24 * math.exp(-((ang + 2.35) ** 2) / 0.18)
            else:
                # Ruffled undulating circular lotus umbrella leaf
                r_mod = 0.95 + 0.08 * math.sin(7.0 * ang + seed)
            d = math.hypot(nx, ny)
            if d > r_mod:
                continue

            if d >= r_mod - 0.15:
                col = C("foliage", 0) if (ny > 0.15 or nx > 0.25) else C("foliage", 1)
            elif d < 0.24:
                # Cupped central navel dimple
                col = C("teal", 2)
            else:
                # Top-left directional lighting across the cupped lamina
                lit = -(nx * 0.55 + ny * 0.75) + 0.12 * (d - 0.4)
                if lit > 0.28:
                    col = C("foliage", 5) if not is_taro else C("green", 4)
                elif lit > -0.08:
                    col = C("green", 3) if (x + y) % 3 == 0 else C("foliage", 4)
                elif lit > -0.42:
                    col = C("foliage", 3)
                else:
                    col = C("foliage", 2)
            cv.px(x, y, col)

    # Radiating emerald leaf veins from center navel (smooth subtle contrast)
    num_veins = 5 if is_taro else 6
    for vi in range(num_veins):
        vang = (2 * math.pi * vi) / num_veins + 0.4
        for step in range(2, int(max(rx, ry) * 0.68)):
            vx = int(round(cx + math.cos(vang) * step * (rx / max(rx, ry))))
            vy = int(round(cy + math.sin(vang) * step * (ry / max(rx, ry))))
            if cv.get_a(vx, vy) == 255 and cv.get_rgb(vx, vy) not in (C("foliage", 0), C("foliage", 1)):
                cv.px(vx, vy, C("green", 4) if vy <= cy else C("foliage", 4))

    # Glistening pooled rainwater droplet right in the cupped center!
    cv.px(cx, cy + 1, C("foliage", 1))
    cv.px(cx + 1, cy + 1, C("teal", 1))
    cv.px(cx, cy, C("glass", 5))
    cv.px(cx + 1, cy, C("glass", 4))
    cv.px(cx - 1, cy, C("white", 6))


def make_lotus_leaf_cl() -> Canvas:
    cv = Canvas(48, 32)

    # Dark wet pond/soil shadow base
    cv.ellipse_fill(24, 28, 19.5, 3.0, C("ink", 0))
    cv.ellipse_fill(23, 27, 17.0, 2.6, C("teal", 0))

    # Back broad lotus leaf (upper center-right)
    draw_peltate_lotus_leaf(cv, 26, 9, 8.8, 4.8, is_taro=False, seed=2)

    # Pale-pink & cream pointed Lotus Flower Bud rising gracefully at (34, 4..14)
    cv.vline(34, 10, 24, C("foliage", 2))
    cv.vline(35, 11, 24, C("foliage", 0))
    # Lotus bud petals (y=3..11, x=32..36)
    bud_rows = [
        (3, 34, 34, [C("pink", 2)]),
        (4, 33, 35, [C("pink", 4), C("pink", 3), C("pink", 1)]),
        (5, 32, 36, [C("pink", 2), C("pink", 5), C("pink", 4), C("pink", 2), C("pink", 1)]),
        (6, 32, 36, [C("pink", 2), C("white", 6), C("pink", 5), C("pink", 3), C("pink", 1)]),
        (7, 32, 36, [C("coolwhite", 2), C("white", 6), C("white", 5), C("pink", 4), C("pink", 1)]),
        (8, 32, 36, [C("foliage", 2), C("white", 5), C("white", 4), C("coolwhite", 3), C("foliage", 1)]),
        (9, 33, 35, [C("foliage", 3), C("foliage", 4), C("foliage", 1)]),
    ]
    for by, bx0, bx1, cols in bud_rows:
        for i, x in enumerate(range(bx0, bx1 + 1)):
            cv.px(x, by, cols[i])

    # Large hero cupped lotus leaf (center-left)
    draw_peltate_lotus_leaf(cv, 15, 14, 11.2, 6.2, is_taro=False, seed=5)

    # Heart-shaped taro leaf (right side)
    draw_peltate_lotus_leaf(cv, 36, 19, 9.0, 5.4, is_taro=True, seed=7)

    # Lower-front lotus leaf + smaller front-left young leaf
    draw_peltate_lotus_leaf(cv, 23, 23, 8.8, 4.8, is_taro=False, seed=11)
    draw_peltate_lotus_leaf(cv, 9, 23, 5.8, 3.4, is_taro=False, seed=13)

    # Extra silver raindrop beads perched on leaf margins
    for dx, dy in ((8, 12), (21, 16), (41, 21), (27, 24)):
        cv.px(dx, dy, C("white", 6))
        cv.px(dx + 1, dy + 1, C("foliage", 0))

    return cv


# ---------------------------------------------------------------------------
# 10. jp-j20-rain-puddle-dc (3x2 = 48x32, Class C - walkable flat ground decal)
# ---------------------------------------------------------------------------

def make_rain_puddle_dc() -> Canvas:
    cv = Canvas(48, 32)

    # Organic multi-lobed flat ground puddle field (2:1 horizontal 3/4 ground ratio, ZERO vertical wall)
    lobes = [
        (19.0, 15.5, 14.5, 7.8),
        (32.5, 18.0, 11.0, 6.2),
        (11.0, 18.5, 7.5, 4.3),
        (26.0, 12.0, 8.5, 4.5),
    ]

    def puddle_field(x: int, y: int) -> float:
        # Smooth metaball-like sum + subtle stone-crack irregularity
        best = 0.0
        for cx, cy, rx, ry in lobes:
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 < 2.2:
                best += max(0.0, 1.0 - d2) ** 1.6
        wob = 0.04 * math.sin(x * 0.65 + y * 0.9) + 0.03 * math.cos(x * 1.1 - y * 0.7)
        return best + wob

    for y in range(3, 29):
        for x in range(2, 46):
            v = puddle_field(x, y)
            if v < 0.20:
                continue
            if v < 0.30:
                # Calm damp wet-stone margin (flat ground tone, blends onto slate/stone/asphalt)
                col = C("tarmac", 3) if (x + y) % 2 == 0 else C("pavement", 2)
            elif v < 0.42:
                # Shallow wet puddle edge
                col = C("asphalt", 2) if y < 16 else C("tile", 1)
            else:
                # Reflective rainwater interior with soft diagonal overcast sky reflection band
                sky_band = (x * 0.55 + y * 1.1)
                if 23.0 <= sky_band <= 31.0 and v > 0.58:
                    col = C("tile", 4) if 25.5 <= sky_band <= 28.5 else C("tile", 3)
                elif v > 0.75:
                    col = C("tile", 2)
                else:
                    col = C("tile", 1) if (x + y) % 4 != 0 else C("glass", 2)
            cv.px(x, y, col)

    # Hand-pixelled delicate 1px horizontal elliptical raindrop ripples (flat 3/4 ground plane, no boxy ring)
    # Primary ripple around (19, 15)
    for rx_p in range(13, 26):
        if rx_p not in (16, 22):
            cv.px(rx_p, 12 if 15 <= rx_p <= 23 else 13, C("tile", 4))
            cv.px(rx_p, 18 if 15 <= rx_p <= 23 else 17, C("tile", 3))
    cv.px(11, 14, C("tile", 4))
    cv.px(11, 16, C("tile", 3))
    cv.px(27, 14, C("tile", 4))
    cv.px(27, 16, C("tile", 3))
    # Inner bright ripple arc + center raindrop impact glint
    for rx_i in (17, 18, 20, 21):
        cv.px(rx_i, 14, C("glass", 5))
        cv.px(rx_i, 16, C("tile", 4))
    cv.px(16, 15, C("glass", 5))
    cv.px(22, 15, C("glass", 4))
    cv.px(19, 15, C("coolwhite", 5))

    # Secondary smaller ripple around (33, 19)
    for rx_s in (30, 31, 35, 36):
        cv.px(rx_s, 18, C("tile", 4))
        cv.px(rx_s, 20, C("tile", 3))
    cv.px(29, 19, C("tile", 4))
    cv.px(37, 19, C("tile", 4))
    cv.px(33, 19, C("glass", 5))

    # Tiny fallen sky-blue & periwinkle hydrangea florets floating flat on puddle & wet rim
    florets_flat = [
        (12, 17, C("blue", 5), C("blue", 3)),
        (25, 13, C("coolwhite", 4), C("navy", 4)),
        (28, 20, C("blue", 4), C("blue", 3)),
        (37, 17, C("blue", 5), C("navy", 3)),
        (16, 21, C("navy", 5), C("blue", 3)),
        (9, 14, C("blue", 4), C("blue", 2)),   # resting on damp stone edge
    ]
    for fx, fy, c_hi, c_lo in florets_flat:
        cv.px(fx, fy, c_hi)
        cv.px(fx + 1, fy, c_lo)
        cv.px(fx - 1, fy, c_lo)
        cv.px(fx, fy + 1, C("tile", 1))

    # One tiny fallen green hydrangea leaf at right puddle margin
    cv.hline(39, 41, 21, C("foliage", 3))
    cv.hline(40, 42, 22, C("foliage", 2))
    cv.px(40, 21, C("foliage", 4))

    return cv


# ---------------------------------------------------------------------------
# Batch registry & 4x + 1x QA Contact Sheet Builder
# ---------------------------------------------------------------------------

ITEMS = [
    ("jp-j20-ajisai-blue", 3, 2, "B", make_ajisai_blue),
    ("jp-j20-ajisai-pink", 3, 2, "B", make_ajisai_pink),
    ("jp-j20-ajisai-stairs", 4, 3, "B", make_ajisai_stairs),
    ("jp-j20-tsukubai-moss", 3, 3, "A", make_tsukubai_moss),
    ("jp-j20-rain-chain-kw", 2, 4, "A", make_rain_chain_kw),
    ("jp-j20-umbrella-rack", 3, 3, "A", make_umbrella_rack),
    ("jp-j20-teruteru-beam", 3, 2, "A", make_teruteru_beam),
    ("jp-j20-wet-stone-brg", 4, 2, "A", make_wet_stone_brg),
    ("jp-j20-lotus-leaf-cl", 3, 2, "B", make_lotus_leaf_cl),
    ("jp-j20-rain-puddle-dc", 3, 2, "C", make_rain_puddle_dc),
]


def build_preview_4x(written_paths: Sequence[tuple[str, int, int, str, Path]], out_path: Path) -> None:
    """Render crisp 4x nearest-neighbor + 1x inset QA sheet into preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 300, 356
    hdr_h = 34
    sheet = Image.new("RGBA", (cols * cell_w + 16, hdr_h + rows * cell_h + 12), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 10),
        "J20 Japanese Seasons & Nature - Batch j20_b03 Rainy Season Ajisai, Rain Chain & Umbrellas (4x QA + 1x | fable-city.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, tw, th, fcls, png_path) in enumerate(written_paths):
        c, r = idx % cols, idx // cols
        x0 = 8 + c * cell_w
        y0 = hdr_h + r * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(30, 35, 47, 255),
            outline=(58, 66, 84, 255),
        )

        im = Image.open(png_path).convert("RGBA")
        w, h = im.size
        im4 = im.resize((w * 4, h * 4), Image.NEAREST)

        # Subtle checkerboard stage sized to 4x sprite + 16px margin
        st_w, st_h = im4.width + 16, im4.height + 16
        sx = x0 + (cell_w - st_w) // 2
        sy = y0 + 12 + (276 - st_h) // 2
        stage = Image.new("RGBA", (st_w, st_h), (38, 44, 58, 255))
        sdraw = ImageDraw.Draw(stage)
        for cy_g in range(0, st_h, 16):
            for cx_g in range(0, st_w, 16):
                if ((cx_g // 16) + (cy_g // 16)) % 2 == 1:
                    sdraw.rectangle([cx_g, cy_g, cx_g + 15, cy_g + 15], fill=(45, 52, 68, 255))
        sdraw.rectangle([0, 0, st_w - 1, st_h - 1], outline=(72, 82, 104, 255))
        stage.alpha_composite(im4, (8, 8))
        sheet.alpha_composite(stage, (sx, sy))

        # Label + 1x true-scale inset box at bottom-right of card
        short_id = item_id.replace("jp-j20-", "")
        draw.text((x0 + 12, y0 + cell_h - 42), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text(
            (x0 + 12, y0 + cell_h - 24),
            f"{tw}x{th} ({w}x{h}px) | Class {fcls}",
            fill=(152, 163, 184, 255),
        )

        in_w, in_h = w + 10, h + 10
        ix = x0 + cell_w - in_w - 12
        iy = y0 + cell_h - in_h - 10
        draw.rectangle([ix, iy, ix + in_w - 1, iy + in_h - 1], fill=(42, 48, 63, 255), outline=(82, 92, 116, 255))
        sheet.alpha_composite(im, (ix + 5, iy + 5))

    sheet.save(out_path)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    written: list[tuple[str, int, int, str, Path]] = []
    for item_id, tw, th, fcls, fn in ITEMS:
        cv = fn()
        assert cv.w == tw * 16 and cv.h == th * 16, f"Size mismatch on {item_id}"
        out_png = PIECES_DIR / f"{item_id}.png"
        cv.save(out_png)
        written.append((item_id, tw, th, fcls, out_png))
        print(f"Generated {out_png.name} ({cv.w}x{cv.h})")

    preview_path = BATCH_DIR / "preview_4x.png"
    build_preview_4x(written, preview_path)
    print(f"Wrote {preview_path}")


if __name__ == "__main__":
    main()
