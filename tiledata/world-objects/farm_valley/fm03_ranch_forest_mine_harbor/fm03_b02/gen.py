#!/usr/bin/env python3
"""1-Pass Blank-Slate pixel-art generator for Farm Valley batch fm03_b02.

World: farm_valley / Wave: fm03_ranch_forest_mine_harbor / Batch: fm03_b02
Title: 산림 벌목·제재소·통나무·야생 채집 (10)
Palette: harness/object-gen-v2/palettes/farm-valley.json (100% locked, binary alpha, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (visible top plane + front elevation, top-left warm key light)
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
PALETTE_PATH = REPO_ROOT / "harness" / "object-gen-v2" / "palettes" / "farm-valley.json"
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
            assert rgb[:3] != (0, 0, 0), f"Pure black forbidden: {name}"
            cols.append(rgb)
        ramps[name] = cols
    return ramps


R = load_ramps()


class Canvas:
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples."""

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

    def px_if_empty(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 0:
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0:
                    self.px_if_empty(x, y, col)

    def save(self, path: Path) -> None:
        Image.fromarray(self.buf, mode="RGBA").save(path)


# ---------------------------------------------------------------------------
# Shared Woodland Foliage & Bark Sculpting Helpers
# ---------------------------------------------------------------------------
def stamp_leaf_tuft(
    c: Canvas,
    tx: int,
    ty: int,
    ramp: list[RGBA],
    ti: int,
    style: str,
    variant: int,
    canopy_mask: np.ndarray,
) -> None:
    """Stamp discrete multi-pixel botanical leaf/needle tufts (never smooth ovals)."""
    max_i = len(ramp) - 1
    c_hi = ramp[min(max_i, ti + 1)]
    c_md = ramp[max(0, min(max_i, ti))]
    c_dk = ramp[max(1, min(max_i, ti - 1))]
    c_cr = ramp[max(0, min(max_i, ti - 2))]

    def put(dx: int, dy: int, col: RGBA, only_over_canopy: bool = False) -> None:
        px_x, px_y = tx + dx, ty + dy
        if 0 <= px_x < c.w and 0 <= px_y < c.h:
            if only_over_canopy and not canopy_mask[px_y, px_x]:
                return
            c.buf[px_y, px_x] = col
            canopy_mask[px_y, px_x] = True

    if style == "pine":
        # Drooping serrated conifer needle spray (jagged downward-flaring fingers)
        v = variant % 3
        if v == 0:
            put(0, -1, c_hi)
            put(-1, -1, c_hi)
            put(-2, 0, c_hi)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-2, 1, c_md)
            put(0, 1, c_dk)
            put(2, 1, c_dk)
            put(-1, 2, c_dk)
            put(1, 2, c_cr, only_over_canopy=True)
        elif v == 1:
            put(0, -1, c_hi)
            put(1, -1, c_md)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_md)
            put(2, 0, c_dk)
            put(-1, 1, c_md)
            put(1, 1, c_dk)
            put(0, 2, c_dk)
            put(2, 1, c_cr, only_over_canopy=True)
        else:
            put(-1, -1, c_hi)
            put(0, -1, c_md)
            put(-2, 0, c_md)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-1, 1, c_dk)
            put(1, 1, c_dk)
            put(-2, 1, c_md)
            put(0, 2, c_cr, only_over_canopy=True)
    elif style == "oak":
        # Broad scalloped multi-lobed oak leaf cluster (5x3 / 4x4 notched lobes)
        if variant % 2 == 0:
            put(-1, -1, c_hi)
            put(0, -1, c_hi)
            put(1, -1, c_md)
            put(-2, 0, c_hi)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_md)
            put(2, 0, c_dk)
            put(-1, 1, c_md)
            put(0, 1, c_dk)
            put(1, 1, c_dk)
            put(0, 2, c_cr, only_over_canopy=True)
            put(2, 1, c_cr, only_over_canopy=True)
        else:
            put(0, -2, c_hi)
            put(-1, -1, c_hi)
            put(0, -1, c_md)
            put(1, -1, c_md)
            put(-2, 0, c_hi)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-1, 1, c_dk)
            put(1, 1, c_dk)
            put(0, 1, c_cr, only_over_canopy=True)
    elif style == "birch":
        # Dainty airy diamond/heart birch leaf tuft (3x3 / 4x3 fluttering leaves)
        if variant % 2 == 0:
            put(0, -1, c_hi)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_md)
            put(0, 1, c_dk)
            put(1, 1, c_cr, only_over_canopy=True)
        else:
            put(-1, -1, c_hi)
            put(0, -1, c_hi)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(0, 1, c_dk)
    elif style == "bramble":
        # Jagged thorny bramble & maple notched leaf cluster
        if variant % 2 == 0:
            put(-1, -1, c_hi)
            put(1, -1, c_md)
            put(-2, 0, c_hi)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-1, 1, c_dk)
            put(1, 1, c_dk)
            put(0, 1, c_cr, only_over_canopy=True)
        else:
            put(0, -1, c_hi)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_md)
            put(2, 0, c_dk)
            put(-1, 1, c_md)
            put(0, 1, c_dk)
            put(1, 2, c_cr, only_over_canopy=True)


def render_bough_lobe(
    c: Canvas,
    canopy_mask: np.ndarray,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    bias: float,
    ramp: list[RGBA],
    style: str,
    seed: int,
    alt_ramp: list[RGBA] | None = None,
    step: int = 3,
    g_cx: float = 23.0,
    g_cy: float = 21.0,
    g_scale: float = 19.0,
) -> None:
    """Sculpt one 3D bough lobe out of shingled leaf/needle tuft clusters."""
    # 1. Carve inter-bough overhang shadow onto already-drawn lower canopy pixels
    for y in range(max(0, int(cy + ry * 0.25)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - (cy + 1.5)) / max(ry, 0.5)
            if 0.62 <= dx * dx + dy * dy <= 1.24 and canopy_mask[y, x]:
                c.buf[y, x] = ramp[0] if (x + y) % 3 != 0 else ramp[1]

    # 2. Staggered tuft anchors inside harmonic notched boundary
    anchors: list[tuple[int, int, int]] = []
    y_start = int(cy - ry)
    y_end = int(cy + ry)
    row_idx = 0
    for base_y in range(y_start, y_end + 1, step):
        x_off = (row_idx % 2) * 2
        row_idx += 1
        for base_x in range(int(cx - rx) + x_off, int(cx + rx) + 1, step):
            hval = (base_x * 73 + base_y * 31 + seed * 19) & 0xFF
            jx = (hval % 3) - 1
            jy = ((hval >> 3) % 3) - 1
            tx = base_x + jx
            ty = base_y + jy
            ndx = (tx - cx) / max(rx, 0.5)
            ndy = (ty - cy) / max(ry, 0.5)
            ang_mod = 0.10 * (((tx * 13 + ty * 7 + seed) % 5) - 2)
            if ndx * ndx + ndy * ndy <= 0.90 + ang_mod:
                anchors.append((ty, tx, hval))

    anchors.sort(key=lambda item: (-item[0], -item[1]))
    max_i = len(ramp) - 1

    for ty, tx, hval in anchors:
        g_light = -0.50 * ((tx - g_cx) / g_scale) - 0.64 * ((ty - g_cy) / g_scale)
        l_light = -0.44 * ((tx - cx) / max(rx, 1.0)) - 0.56 * ((ty - cy) / max(ry, 1.0))
        val = 0.52 * g_light + 0.48 * l_light + bias
        norm = max(0.0, min(1.0, (val + 0.78) / 1.52))
        ti = 1 + int(round(norm * (max_i - 2)))
        use_ramp = alt_ramp if (alt_ramp is not None and (hval % 3 == 0)) else ramp
        ti_clamped = max(1, min(len(use_ramp) - 2, ti))
        stamp_leaf_tuft(c, tx, ty, use_ramp, ti_clamped, style, hval, canopy_mask)


def finalize_canopy_outline(
    c: Canvas,
    canopy_mask: np.ndarray,
    ramp: list[RGBA],
    preserve_gaps: bool = False,
) -> None:
    """Apply selective warm-dark material outline & seal unintended 1px pinholes."""
    if not preserve_gaps:
        for y in range(1, c.h - 1):
            for x in range(1, c.w - 1):
                if not canopy_mask[y, x] and c.buf[y, x, 3] == 0:
                    if (
                        canopy_mask[y - 1, x]
                        and canopy_mask[y + 1, x]
                        and canopy_mask[y, x - 1]
                        and canopy_mask[y, x + 1]
                    ):
                        c.buf[y, x] = ramp[1]
                        canopy_mask[y, x] = True

    mid_x = c.w // 2
    mid_y = c.h // 2
    edge_updates: list[tuple[int, int, RGBA]] = []
    for y in range(c.h):
        for x in range(c.w):
            if not canopy_mask[y, x]:
                continue
            emp_up = y == 0 or c.buf[y - 1, x, 3] == 0
            emp_dn = y == c.h - 1 or c.buf[y + 1, x, 3] == 0
            emp_lt = x == 0 or c.buf[y, x - 1, 3] == 0
            emp_rt = x == c.w - 1 or c.buf[y, x + 1, 3] == 0
            if not (emp_up or emp_dn or emp_lt or emp_rt):
                continue
            if emp_dn and y >= mid_y - 2:
                edge_updates.append((x, y, ramp[0]))
            elif emp_rt and x >= mid_x + 5 and y >= mid_y - 8:
                edge_updates.append((x, y, ramp[0]))
            elif emp_dn or emp_rt:
                edge_updates.append((x, y, ramp[1]))
            elif x <= mid_x and y <= mid_y - 6:
                edge_updates.append((x, y, ramp[2]))
            else:
                edge_updates.append((x, y, ramp[1]))

    for x, y, col in edge_updates:
        c.buf[y, x] = col


# ---------------------------------------------------------------------------
# 1. fm-w03-for-pine (3x4 = 48x64, Class B)
# Tall layered countryside pine tree with rich emerald boughs and textured bark.
# ---------------------------------------------------------------------------
def make_for_pine() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    fol = R["foliage"]
    tel = R["teal"]
    grn = R["green"]
    wod = R["wood"]
    dkw = R["darkwood"]
    cha = R["cha"]
    mos = R["moss"]
    soi = R["soil"]

    # Rich deep conifer ramps (emerald + blue-spruce shadow + sunlit spring needle tips)
    pine_main = [fol[0], fol[1], tel[2], fol[3], fol[4], fol[5], grn[5]]
    pine_spruce = [tel[0], fol[1], fol[2], tel[3], fol[4], tel[4], fol[6]]

    # Ground contact shadow + fallen needle mat hints
    c.shadow_ellipse(25, 59, 15.0, 4.0, soi[0])
    c.shadow_ellipse(24, 58, 11.0, 3.0, dkw[0])

    # Scaly reddish-brown pine trunk (y=41..58) + flaring roots
    for y in range(41, 58):
        half_w = 4 if y < 49 else (5 if y < 55 else 6)
        x0, x1 = 24 - half_w, 24 + half_w - 1
        for x in range(x0, x1 + 1):
            rel = x - x0
            span = max(1, x1 - x0)
            if rel == 0:
                col = wod[1]
            elif rel == span:
                col = dkw[0]
            elif rel == 1:
                col = cha[5] if (y // 2) % 2 == 0 else wod[4]
            elif rel == 2:
                col = cha[4] if (x + y) % 3 != 0 else wod[5]
            elif rel >= span - 1:
                col = dkw[1]
            else:
                plate = ((y // 3) * 3 + x) % 4
                col = [wod[1], cha[4], wod[3], wod[2]][plate]
            if y <= 46:
                col = dkw[1] if rel > 1 else wod[1]
            c.px(x, y, col)

    # Flaring pine roots & mossy base
    for rx, ry, rc in [
        (18, 56, wod[4]), (16, 57, cha[4]), (15, 58, wod[3]), (14, 59, wod[2]),
        (17, 58, wod[2]), (18, 58, dkw[1]),
        (22, 57, cha[4]), (23, 58, wod[3]), (22, 59, wod[2]), (25, 58, dkw[1]),
        (29, 56, wod[2]), (31, 57, wod[2]), (32, 58, dkw[1]), (33, 59, dkw[0]),
        (19, 58, mos[3]), (20, 58, mos[4]), (27, 58, mos[2]), (28, 59, mos[3]),
    ]:
        c.px(rx, ry, rc)

    # Inner upper trunk glimpses between conifer bough tiers
    c.rect(22, 16, 25, 42, dkw[0])
    c.vline(23, 18, 40, wod[2])

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Tier 1 (Lowest broad sweeping skirt boughs, y=36..50 — 5 distinct drooping lobes!)
    render_bough_lobe(c, mask, 9, 43, 6.8, 5.2, -0.14, pine_main, "pine", seed=11, alt_ramp=pine_spruce)
    render_bough_lobe(c, mask, 39, 44, 6.8, 5.2, -0.34, pine_main, "pine", seed=17, alt_ramp=pine_spruce)
    render_bough_lobe(c, mask, 16, 45, 7.5, 5.6, -0.12, pine_main, "pine", seed=23)
    render_bough_lobe(c, mask, 32, 45, 7.5, 5.6, -0.28, pine_main, "pine", seed=29, alt_ramp=pine_spruce)
    render_bough_lobe(c, mask, 24, 46, 8.2, 5.4, -0.20, pine_main, "pine", seed=31)

    # Tier 2 (Lower-mid heavy emerald bough whorl, y=26..39 — 4 sweeping lobes)
    render_bough_lobe(c, mask, 11, 33, 7.0, 5.4, 0.02, pine_main, "pine", seed=41, alt_ramp=pine_spruce)
    render_bough_lobe(c, mask, 37, 34, 7.0, 5.4, -0.20, pine_main, "pine", seed=47, alt_ramp=pine_spruce)
    render_bough_lobe(c, mask, 18, 35, 7.8, 5.6, 0.05, pine_main, "pine", seed=53)
    render_bough_lobe(c, mask, 29, 35, 7.8, 5.6, -0.14, pine_main, "pine", seed=59)

    # Tier 3 (Upper-mid sunlit bough whorl, y=16..28 — 3 distinct lobes)
    render_bough_lobe(c, mask, 14, 23, 6.8, 5.2, 0.18, pine_main, "pine", seed=67, alt_ramp=pine_spruce)
    render_bough_lobe(c, mask, 34, 24, 6.8, 5.2, -0.05, pine_main, "pine", seed=73, alt_ramp=pine_spruce)
    render_bough_lobe(c, mask, 24, 24, 8.0, 5.6, 0.14, pine_main, "pine", seed=79)

    # Tier 4 (Upper crown & asymmetric twin-tufted conifer spire, y=2..18 — never a triangle)
    render_bough_lobe(c, mask, 18, 14, 6.2, 4.8, 0.30, pine_main, "pine", seed=83, alt_ramp=pine_spruce)
    render_bough_lobe(c, mask, 30, 15, 6.0, 4.8, 0.08, pine_main, "pine", seed=89)
    render_bough_lobe(c, mask, 23, 9, 5.2, 4.5, 0.36, pine_main, "pine", seed=97)

    # Sculpt organic conifer leader tuft at peak (x=21..26, y=2..6)
    for px_x, px_y, pc in [
        (23, 2, grn[5]), (22, 3, grn[5]), (23, 3, fol[5]), (24, 3, fol[4]),
        (21, 4, fol[6]), (22, 4, fol[5]), (23, 4, fol[4]), (24, 4, fol[3]), (25, 4, fol[2]),
        (20, 5, fol[5]), (22, 5, fol[4]), (24, 5, fol[3]), (26, 5, fol[2]),
    ]:
        c.px(px_x, px_y, pc)
        mask[px_y, px_x] = True

    finalize_canopy_outline(c, mask, pine_main, preserve_gaps=False)

    # Hanging brown scaly pine cones tucked beneath bough tiers
    cones = [(15, 27), (31, 28), (12, 37), (26, 38), (35, 45)]
    for cx, cy in cones:
        c.px(cx, cy - 1, fol[0])
        c.px(cx, cy, cha[6])
        c.px(cx + 1, cy, cha[4])
        c.px(cx, cy + 1, cha[5])
        c.px(cx + 1, cy + 1, wod[2])
        c.px(cx, cy + 2, wod[2])
        c.px(cx + 1, cy + 2, dkw[1])

    # Fallen pine cone by left root
    c.px(13, 59, cha[5])
    c.px(14, 59, wod[3])
    c.px(14, 60, dkw[0])

    return c


# ---------------------------------------------------------------------------
# 2. fm-w03-for-oak (3x4 = 48x64, Class B)
# Broad sunlit meadow oak tree with thick furrowed trunk and multi-lobed leafy crown.
# ---------------------------------------------------------------------------
def make_for_oak() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    grn = R["green"]
    fol = R["foliage"]
    mid = R["midori"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    cha = R["cha"]
    mos = R["moss"]
    soi = R["soil"]

    oak_ramp = [fol[0], grn[0], grn[1], grn[2], grn[3], grn[4], grn[5]]
    oak_sun = [fol[0], mid[1], fol[2], grn[2], mid[5], grn[4], yel[4]]

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Back lower bough lobes behind heavy oak limbs
    render_bough_lobe(c, mask, 10, 32, 8.8, 7.0, -0.22, oak_ramp, "oak", seed=13)
    render_bough_lobe(c, mask, 38, 33, 8.8, 7.0, -0.32, oak_ramp, "oak", seed=19)

    # Broad ground contact shadow
    c.shadow_ellipse(25, 59, 16.5, 4.4, soi[0])
    c.shadow_ellipse(24, 58, 12.5, 3.2, dkw[0])

    # Mighty broad furrowed oak trunk (y=34..56, wider buttressed base)
    for y in range(34, 57):
        half_w = 5 if y < 43 else (6 if y < 51 else 7)
        x0, x1 = 24 - half_w, 24 + half_w - 1
        for x in range(x0, x1 + 1):
            rel = x - x0
            span = max(1, x1 - x0)
            if rel == 0:
                col = wod[1]
            elif rel == span:
                col = dkw[0]
            elif rel == 1:
                col = ced[4]
            elif rel == 2:
                col = ced[5] if (y + x) % 4 != 0 else wod[4]
            elif rel == 3:
                col = wod[4] if (y // 2) % 2 == 0 else ced[3]
            elif rel >= span - 1:
                col = dkw[1]
            else:
                furrow = (x * 3 + (y // 2)) % 5
                col = [wod[1], wod[4], ced[3], wod[2], dkw[2]][furrow]
            if y <= 39:
                col = dkw[1] if rel > 1 else wod[1]
            elif y <= 41 and col in (ced[4], ced[5]):
                col = wod[3]
            c.px(x, y, col)

    # Deep oak hollow / knot hole (x=24..26, y=46..49)
    c.rect(24, 46, 25, 48, dkw[0])
    c.px(23, 46, ced[4])
    c.px(23, 47, wod[4])
    c.px(26, 47, wod[1])
    c.hline(24, 25, 49, wod[2])

    # Heavy spreading oak Y-limbs reaching out under crown
    for x0, y0, x1, y1, bc in [
        (20, 37, 11, 30, wod[3]),
        (21, 37, 12, 30, ced[4]),
        (28, 37, 36, 31, dkw[1]),
        (27, 37, 35, 31, wod[2]),
    ]:
        c.line(x0, y0, x1, y1, bc)

    # Wide buttress roots + moss cushions (y=55..60)
    for i, (rx, ry) in enumerate([(17, 55), (15, 56), (13, 57), (11, 58), (10, 59)]):
        c.px(rx, ry, ced[4] if i < 3 else wod[3])
        c.px(rx + 1, ry + 1, wod[2])
    for rx, ry, rc in [
        (20, 57, ced[4]), (21, 57, wod[4]), (19, 58, wod[3]), (20, 59, wod[2]),
        (24, 57, wod[3]), (25, 58, wod[2]), (25, 59, dkw[1]),
    ]:
        c.px(rx, ry, rc)
    for i, (rx, ry) in enumerate([(30, 55), (32, 56), (34, 57), (36, 58), (37, 59)]):
        c.px(rx, ry, wod[2] if i < 3 else dkw[1])
        c.px(rx, ry + 1, dkw[0])
    for mx, my, mc in [
        (15, 58, mos[3]), (16, 58, mos[4]), (17, 57, mos[2]),
        (22, 58, mos[4]), (23, 58, mos[3]), (28, 58, mos[2]), (29, 58, mos[3]),
    ]:
        c.px(mx, my, mc)

    # Majestic broad multi-lobed summer crown (9 distinct irregular bough domes)
    render_bough_lobe(c, mask, 24, 34, 12.0, 7.5, -0.16, oak_ramp, "oak", seed=31)
    render_bough_lobe(c, mask, 8, 23, 7.8, 7.8, 0.06, oak_ramp, "oak", seed=43, alt_ramp=oak_sun)
    render_bough_lobe(c, mask, 40, 24, 7.8, 7.8, -0.14, oak_ramp, "oak", seed=53)
    render_bough_lobe(c, mask, 17, 25, 10.0, 8.0, 0.10, oak_ramp, "oak", seed=61, alt_ramp=oak_sun)
    render_bough_lobe(c, mask, 31, 25, 10.0, 8.0, -0.06, oak_ramp, "oak", seed=71)
    # Sunlit 3/4 top-plane crown lobes (y=3..21)
    render_bough_lobe(c, mask, 33, 14, 9.2, 7.2, 0.12, oak_ramp, "oak", seed=83)
    render_bough_lobe(c, mask, 14, 13, 9.8, 7.6, 0.34, oak_ramp, "oak", seed=97, alt_ramp=oak_sun)
    render_bough_lobe(c, mask, 24, 16, 10.5, 7.5, 0.22, oak_ramp, "oak", seed=103, alt_ramp=oak_sun)
    render_bough_lobe(c, mask, 23, 9, 9.8, 6.4, 0.34, oak_ramp, "oak", seed=113, alt_ramp=oak_sun)

    finalize_canopy_outline(c, mask, oak_ramp, preserve_gaps=False)

    # Small oak acorns (cupule cap + golden nut) nestled in boughs & fallen at roots
    for ax, ay in [(12, 29), (21, 33), (33, 30), (16, 20), (29, 21)]:
        c.px(ax, ay - 1, wod[1])
        c.px(ax + 1, ay - 1, wod[2])
        c.px(ax, ay, cha[6])
        c.px(ax + 1, ay, cha[4])
    # Fallen acorns by root flare
    c.px(13, 59, wod[2])
    c.px(14, 59, cha[6])
    c.px(33, 59, wod[1])
    c.px(33, 60, cha[5])

    return c


# ---------------------------------------------------------------------------
# 3. fm-w03-for-birch (3x4 = 48x64, Class B)
# Graceful white-barked birch tree with sunlit golden-green dainty foliage.
# ---------------------------------------------------------------------------
def make_for_birch() -> Canvas:
    c = Canvas(3, 4)  # 48x64
    wht = R["white"]
    cre = R["cream"]
    stn = R["stone"]
    dkw = R["darkwood"]
    ink = R["ink"]
    grn = R["green"]
    mid = R["midori"]
    yel = R["yellow"]
    mos = R["moss"]
    soi = R["soil"]

    birch_fol = [grn[0], mid[1], grn[2], mid[4], grn[4], grn[5], yel[5]]
    birch_gold = [mid[0], mid[2], yel[2], mid[5], yel[3], yel[4], yel[5]]

    # Ground shadow
    c.shadow_ellipse(24, 59, 12.0, 3.5, soi[0])
    c.shadow_ellipse(23, 58, 8.5, 2.5, dkw[0])

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Back airy foliage clusters behind white branches
    render_bough_lobe(c, mask, 12, 31, 7.2, 6.2, -0.10, birch_fol, "birch", seed=17, step=3)
    render_bough_lobe(c, mask, 35, 32, 7.2, 6.2, -0.22, birch_fol, "birch", seed=23, step=3)

    # Graceful slightly leaning main white-barked birch trunk (y=26..58)
    for y in range(26, 59):
        t = (y - 26) / 32.0
        cx = int(round(22.0 + 1.5 * math.sin(t * 2.4)))
        half_w = 2 if y < 34 else (3 if y < 49 else 4)
        x0, x1 = cx - half_w, cx + half_w
        for x in range(x0, x1 + 1):
            rel = x - x0
            span = max(1, x1 - x0)
            if rel == 0:
                col = stn[2]
            elif rel == span:
                col = ink[1]
            elif rel == 1:
                col = wht[6]
            elif rel == 2:
                col = wht[5] if (y % 3 != 0) else cre[5]
            elif rel >= span - 1:
                col = stn[3]
            else:
                col = cre[4]
            # Rough dark fissured basal bark collar at base of mature birch (y>=54)
            if y >= 55 and (x + y) % 2 == 0 and rel not in (1,):
                col = dkw[2] if rel < span else dkw[0]
            if y <= 31 and col in (wht[6], wht[5]):
                col = cre[3]
            c.px(x, y, col)

        # Characteristic horizontal dark birch lenticel eye-stripes & branch-scar chevrons
        if y in (34, 39, 43, 47, 51, 54):
            c.px(cx - 1, y, dkw[2])
            c.px(cx, y, ink[1])
            if y in (39, 47):
                c.px(cx + 1, y + 1, ink[1])
                c.px(cx - 1, y + 1, stn[2])

    # Secondary slender forked white birch stem (branching right from y=44 up to x=31, y=24)
    for step_i in range(21):
        sy = 44 - step_i
        sx = 24 + int(round(step_i * 0.36))
        c.px(sx - 1, sy, stn[2])
        c.px(sx, sy, wht[5] if sy > 30 else cre[3])
        c.px(sx + 1, sy, stn[3])
        c.px(sx + 2, sy, ink[1])
        if sy in (41, 36, 32):
            c.px(sx, sy, dkw[2])
            c.px(sx + 1, sy, ink[1])

    # Delicate white upper birch limbs visible inside airy canopy windows
    for x0, y0, x1, y1 in [(21, 32, 14, 22), (22, 27, 19, 17), (30, 27, 35, 19)]:
        c.line(x0, y0, x1, y1, cre[4])
        c.line(x0 + 1, y0, x1 + 1, y1, stn[2])

    # Slender root flare + moss tufts + fallen golden birch leaves
    for rx, ry, rc in [
        (18, 57, cre[4]), (17, 58, stn[3]), (16, 59, stn[2]),
        (21, 58, dkw[2]), (22, 59, ink[1]),
        (26, 57, stn[3]), (27, 58, dkw[2]), (28, 59, ink[1]),
        (19, 58, mos[3]), (20, 59, mos[4]), (25, 59, mos[2]),
    ]:
        c.px(rx, ry, rc)

    # Airy cascading sunlit golden-green birch foliage tufts (deliberate branch gaps preserved!)
    render_bough_lobe(c, mask, 10, 23, 7.0, 6.2, 0.12, birch_fol, "birch", seed=31, alt_ramp=birch_gold, step=3)
    render_bough_lobe(c, mask, 37, 24, 7.0, 6.2, -0.06, birch_fol, "birch", seed=41, alt_ramp=birch_gold, step=3)
    render_bough_lobe(c, mask, 24, 29, 6.8, 5.2, 0.04, birch_fol, "birch", seed=47, alt_ramp=birch_gold, step=3)
    render_bough_lobe(c, mask, 17, 17, 7.5, 6.2, 0.28, birch_fol, "birch", seed=59, alt_ramp=birch_gold, step=3)
    render_bough_lobe(c, mask, 31, 17, 7.5, 6.2, 0.12, birch_fol, "birch", seed=67, alt_ramp=birch_gold, step=3)
    render_bough_lobe(c, mask, 15, 10, 6.8, 5.5, 0.38, birch_fol, "birch", seed=79, alt_ramp=birch_gold, step=3)
    render_bough_lobe(c, mask, 28, 10, 6.8, 5.5, 0.24, birch_fol, "birch", seed=89, alt_ramp=birch_gold, step=3)
    render_bough_lobe(c, mask, 22, 6, 6.5, 4.6, 0.40, birch_fol, "birch", seed=101, alt_ramp=birch_gold, step=3)

    finalize_canopy_outline(c, mask, birch_fol, preserve_gaps=True)

    # Scattered fallen golden-green dainty leaves around white root base
    for lx, ly, lc in [(13, 58, yel[4]), (14, 59, grn[4]), (30, 58, yel[3]), (31, 59, mid[4])]:
        c.px(lx, ly, lc)

    return c


# ---------------------------------------------------------------------------
# 4. fm-w03-for-logpile (4x2 = 64x32, Class A)
# Stacked pyramid of freshly felled peeled timber logs secured by wooden chocks.
# ---------------------------------------------------------------------------
def draw_34_peeled_log(
    c: Canvas,
    ex: int,
    ey: int,
    length: int,
    rad: int,
    seed: int,
) -> None:
    """Draw one 3/4 horizontal peeled timber log with ringed left cut-face & bark patches."""
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    cha = R["cha"]
    flw = R["floorwood"]
    yel = R["yellow"]

    # 1. Cylindrical body running from ex to ex + length (slight -1px 3/4 upward recession on right)
    for dx in range(0, length + 1):
        x = ex + dx
        y_shift = -1 if dx > (length * 2) // 3 else 0
        cy = ey + y_shift
        y0 = cy - rad
        y1 = cy + rad
        for y in range(y0, y1 + 1):
            ry_off = y - cy
            # Bark strips clinging irregularly along peeled golden sapwood cylinder
            bark_patch = ((dx // 5 + seed) * 7 + ry_off * 3) % 11 == 0 or (dx in (length - 1, length))
            if y == y0:
                col = wod[2] if not bark_patch else dkw[1]
            elif y == y1:
                col = dkw[0]
            elif ry_off == -rad + 1:
                col = yel[4] if (dx + seed) % 6 != 0 else ced[6]
                if bark_patch:
                    col = wod[4]
            elif ry_off <= -1:
                col = cha[6] if (dx + ry_off + seed) % 5 != 0 else ced[5]
                if bark_patch:
                    col = wod[3]
            elif ry_off == 0:
                col = flw[4] if (dx * 3 + seed) % 4 != 0 else cha[5]
                if bark_patch:
                    col = wod[2]
            elif ry_off < rad - 1:
                col = flw[3] if (dx + seed) % 3 != 0 else ced[3]
                if bark_patch:
                    col = dkw[2]
            else:
                col = wod[2] if not bark_patch else dkw[1]
            c.px(x, y, col)

    # Rounded right end cap outline
    rx_end = ex + length
    ry_end = ey - 1
    for dy in range(-rad + 1, rad):
        c.px(rx_end + 1, ry_end + dy, wod[2] if dy < 0 else dkw[1])
    c.px(rx_end, ry_end - rad, dkw[1])
    c.px(rx_end, ry_end + rad, dkw[0])

    # 2. Left 3/4 elliptical cut end-grain face (concentric growth rings + pith + bark collar)
    rx_f = max(2.8, rad - 0.3)
    ry_f = float(rad) + 0.2
    for y in range(ey - rad - 1, ey + rad + 2):
        for x in range(ex - int(rx_f) - 1, ex + int(rx_f) + 2):
            ndx = (x - ex) / rx_f
            ndy = (y - ey) / ry_f
            d2 = ndx * ndx + ndy * ndy
            if d2 <= 1.05:
                if d2 >= 0.74:
                    col = wod[2] if (ndx + ndy) < 0 else dkw[1]
                elif d2 <= 0.10:
                    col = cha[3]  # dark heartwood pith
                elif 0.28 <= d2 <= 0.44:
                    col = cha[5] if (x + y) % 2 == 0 else flw[3]  # growth ring
                else:
                    col = yel[4] if (ndx + ndy) < -0.2 else cha[6]
                c.px(x, y, col)
    # Radial end-grain check split
    c.px(ex + 1, ey + 1, wod[2])


def make_for_logpile() -> Canvas:
    c = Canvas(4, 2)  # 64x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    cha = R["cha"]
    soi = R["soil"]
    stl = R["steel"]
    mos = R["moss"]

    # Ground contact shadow under entire timber stack
    c.shadow_ellipse(32, 28, 28.5, 3.2, soi[0])
    c.rect(7, 27, 57, 29, soi[0])

    # Two cross-laid dark timber skids resting on ground under the stack
    for sx in (17, 45):
        c.rect(sx - 2, 26, sx + 2, 29, dkw[1])
        c.hline(sx - 1, sx + 1, 26, wod[3])
        c.hline(sx - 2, sx + 2, 29, dkw[0])

    # Back-to-front pyramid stacking! (Draw back logs first, front logs last so left end-faces overlap cleanly)
    # Bottom Row (4 logs: back-right to front-left)
    draw_34_peeled_log(c, ex=21, ey=22, length=35, rad=4, seed=41)
    draw_34_peeled_log(c, ex=17, ey=23, length=36, rad=4, seed=31)
    draw_34_peeled_log(c, ex=13, ey=23, length=36, rad=4, seed=21)
    draw_34_peeled_log(c, ex=9, ey=24, length=37, rad=4, seed=11)

    # Middle Row (3 logs nestled in the grooves)
    draw_34_peeled_log(c, ex=19, ey=16, length=35, rad=4, seed=73)
    draw_34_peeled_log(c, ex=15, ey=17, length=35, rad=4, seed=63)
    draw_34_peeled_log(c, ex=11, ey=18, length=36, rad=4, seed=53)

    # Top Row (2 logs forming the pyramid crest, y=6..15)
    draw_34_peeled_log(c, ex=17, ey=10, length=34, rad=4, seed=97)
    draw_34_peeled_log(c, ex=13, ey=11, length=35, rad=4, seed=83)

    # Front-left & front-right triangular wooden wedge chocks + driven iron-banded stakes securing pile!
    # Left wooden chock + stake (x=3..8, y=21..29)
    c.rect(3, 21, 5, 29, dkw[1])       # driven vertical stake outline
    c.vline(4, 22, 28, cha[5])         # sunlit stake face
    c.px(4, 21, cha[7])                # beveled stake top
    c.hline(3, 5, 23, stl[3])          # iron binding ring
    # Wedge block braced against front-left log
    for wy in range(25, 29):
        wx0 = 5
        wx1 = 6 + (wy - 25)
        c.hline(wx0, wx1, wy, cha[5] if wy < 27 else wod[3])
        c.px(wx1 + 1, wy, dkw[0])

    # Right wooden chock + stake securing back/front right end (x=54..60, y=20..28)
    for wy in range(24, 28):
        wx0 = 53 - (wy - 24)
        c.hline(wx0, 56, wy, ced[4] if wy < 26 else wod[2])
        c.px(wx0 - 1, wy, dkw[1])
    c.rect(57, 20, 59, 28, dkw[0])
    c.vline(58, 21, 27, wod[4])
    c.px(58, 20, cha[6])
    c.hline(57, 59, 22, stl[2])

    # Tiny moss & wood-bark scraps on ground at base
    for mx, my, mc in [(11, 29, cha[6]), (12, 29, cha[5]), (26, 29, mos[3]), (27, 29, mos[4]), (50, 29, cha[5])]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 5. fm-w03-for-stump (2x2 = 32x32, Class A)
# Wide ringed oak tree stump with a gleaming iron felling axe embedded in top.
# ---------------------------------------------------------------------------
def make_for_stump() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    cha = R["cha"]
    flw = R["floorwood"]
    yel = R["yellow"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    mos = R["moss"]
    aka = R["aka"]
    soi = R["soil"]

    # Ground contact shadow
    c.shadow_ellipse(16, 26, 13.5, 4.2, soi[0])

    # 1. Furrowed vertical bark front cylinder + flaring roots (y=14..28)
    for y in range(14, 27):
        flare = 0 if y < 20 else (1 if y < 23 else 3)
        x0 = 7 - flare
        x1 = 24 + flare
        for x in range(x0, x1 + 1):
            rel = x - x0
            span = max(1, x1 - x0)
            if rel == 0:
                col = wod[1]
            elif rel == span:
                col = dkw[0]
            elif rel <= 2:
                col = ced[4] if (y + x) % 3 != 0 else wod[4]
            elif rel >= span - 2:
                col = dkw[1] if (y % 2 == 0) else wod[1]
            else:
                furrow = (x * 2 + (y // 2)) % 4
                col = [wod[1], ced[3], wod[3], wod[2]][furrow]
            c.px(x, y, col)

    # 4 gnarled spreading roots (y=24..29)
    for rx, ry, rc in [
        (4, 26, ced[4]), (3, 27, wod[3]), (2, 28, wod[2]), (4, 27, wod[2]), (5, 28, dkw[1]),
        (10, 26, ced[4]), (10, 27, wod[3]), (9, 28, wod[2]), (11, 28, dkw[1]), (10, 29, dkw[0]),
        (18, 26, wod[3]), (19, 27, wod[2]), (19, 28, dkw[1]), (20, 29, dkw[0]),
        (26, 26, wod[2]), (27, 27, dkw[2]), (28, 28, dkw[1]), (29, 28, dkw[0]),
    ]:
        c.px(rx, ry, rc)

    # Velvety green moss patches & tiny orange bracket shelf fungi on stump bark
    for mx, my, mc in [
        (6, 23, mos[3]), (7, 23, mos[4]), (6, 24, mos[4]), (7, 24, mos[2]), (8, 25, mos[3]),
        (13, 26, mos[3]), (14, 27, mos[4]), (15, 27, mos[2]),
        (23, 21, aka[6]), (24, 21, aka[5]), (25, 21, aka[3]),  # upper shelf mushroom
        (24, 23, aka[7]), (25, 23, aka[5]),                    # lower shelf mushroom
    ]:
        c.px(mx, my, mc)

    # 2. Broad 3/4 elliptical cut top plane (cx=15.5, cy=14.5, rx=9.5, ry=4.8)
    cx, cy, rx, ry = 15.5, 14.5, 9.5, 4.8
    for y in range(9, 21):
        for x in range(5, 27):
            ndx = (x - cx) / rx
            ndy = (y - cy) / ry
            d2 = ndx * ndx + ndy * ndy
            if d2 <= 1.04:
                if d2 >= 0.80:
                    col = wod[2] if ndy < 0 else dkw[1]  # bark rim
                elif d2 <= 0.08:
                    col = cha[3]  # central heartwood pith
                elif 0.22 <= d2 <= 0.34 or 0.52 <= d2 <= 0.63:
                    col = flw[3] if (x + y) % 2 == 0 else cha[5]  # concentric growth rings
                else:
                    col = yel[4] if (ndx + ndy) < -0.15 else cha[6]  # warm freshly cut sapwood
                c.px(x, y, col)

    # Fresh V-chop notch on left rim + radial heartwood split
    c.px(7, 15, wod[2])
    c.px(8, 15, cha[4])
    c.px(12, 16, wod[2])
    c.px(13, 16, flw[2])

    # Cast shadow of embedded axe across cut top plane
    for sx, sy in [(17, 15), (18, 15), (19, 14), (20, 14), (21, 13)]:
        c.px(sx, sy, cha[4])

    # 3. Gleaming iron felling axe embedded diagonally into stump top!
    # Axe bit buried at (13..18, 10..15), poll at (13..16, 7..10), curved ash handle rising to (27, 2)
    # Forged steel axe head (flaring bearded blade buried in wood)
    axe_head = [
        # Embedded sharp gleaming bevel edge inside wood kerf (y=13..14)
        (14, 14, wod[1]), (15, 14, wod[1]), (16, 14, dkw[1]),  # wood split kerf line
        (14, 13, cwh[5]), (15, 13, cwh[5]), (16, 13, stl[5]), (17, 13, stl[3]),
        (13, 12, cwh[5]), (14, 12, stl[6]), (15, 12, stl[5]), (16, 12, stl[4]), (17, 12, stl[2]),
        (13, 11, stl[5]), (14, 11, stl[5]), (15, 11, stl[4]), (16, 11, stl[3]), (17, 11, stl[1]),
        (14, 10, stl[4]), (15, 10, stl[4]), (16, 10, stl[3]), (17, 10, stl[2]), (18, 10, stl[1]),
        # Axe eye & heavy poll top (x=15..19, y=8..9)
        (15, 9, stl[5]), (16, 9, stl[4]), (17, 9, stl[3]), (18, 9, stl[2]), (19, 9, stl[0]),
        (16, 8, stl[3]), (17, 8, stl[5]), (18, 8, stl[2]),
    ]
    for ax, ay, ac in axe_head:
        c.px(ax, ay, ac)

    # Curved warm hickory felling-axe handle rising diagonally up-right (from eye (17,9) to knob (27,2))
    handle_pts = [
        (18, 8), (19, 7), (20, 7), (21, 6), (22, 5), (23, 5), (24, 4), (25, 3), (26, 3), (27, 3),
    ]
    for i, (hx, hy) in enumerate(handle_pts):
        c.px(hx, hy - 1, wod[2])                  # upper warm outline
        c.px(hx, hy, yel[4] if i < 7 else cha[7]) # sunlit top bevel of ash handle
        c.px(hx + 1, hy, cha[5])                  # midtone wood shaft
        c.px(hx, hy + 1, flw[2])                  # shaded underside
        c.px(hx + 1, hy + 1, dkw[1])              # crisp dark lower outline
    # Fawnsfoot swell knob at end of handle (x=27..28, y=2..4)
    c.px(27, 2, wod[2])
    c.px(28, 2, cha[6])
    c.px(28, 3, cha[5])
    c.px(28, 4, wod[2])
    c.px(29, 3, dkw[1])

    # Freshly chopped pale woodchips scattered on ground around stump
    for wx, wy, wc in [(5, 29, yel[4]), (6, 29, cha[5]), (14, 29, cha[7]), (23, 29, cha[6]), (24, 29, flw[3])]:
        c.px(wx, wy, wc)

    return c


# ---------------------------------------------------------------------------
# 6. fm-w03-for-sawhrse (3x2 = 48x32, Class A)
# Cross-legged wooden sawhorse holding a half-cut log beside a two-man crosscut saw.
# ---------------------------------------------------------------------------
def make_for_sawhrse() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    wod = R["wood"]
    dkw = R["darkwood"]
    ced = R["cedar"]
    cha = R["cha"]
    flw = R["floorwood"]
    yel = R["yellow"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    wht = R["white"]
    aka = R["aka"]
    soi = R["soil"]

    # Ground contact shadow under sawhorse legs & saw
    c.shadow_ellipse(24, 27, 20.0, 3.4, soi[0])

    def draw_beam(x0: int, y0: int, x1: int, y1: int, hi: RGBA, md: RGBA, out: RGBA) -> None:
        c.line(x0 - 1, y0, x1 - 1, y1, out)
        c.line(x0 + 2, y0, x1 + 2, y1, dkw[0])
        c.line(x0, y0, x1, y1, hi)
        c.line(x0 + 1, y0, x1 + 1, y1, md)

    # 1. Back X-legs of left (cx=13) and right (cx=34) sawbuck frames (drawn behind log)
    for cx in (13, 34):
        draw_beam(cx - 4, 8, cx + 4, 26, ced[4], flw[2], wod[1])

    # Horizontal lower & middle stretcher rails connecting left and right X-frames
    c.rect(11, 21, 36, 23, dkw[1])
    c.hline(11, 36, 22, flw[3])
    c.rect(12, 16, 35, 18, wod[1])
    c.hline(12, 35, 17, ced[4])

    # 2. Half-cut rough-barked timber log resting in the V-cradle (x=5..42, y=7..15)
    for dx in range(0, 36):
        x = 6 + dx
        y_sh = -1 if dx > 23 else 0
        cy = 11 + y_sh
        for dy in range(-3, 5):
            y = cy + dy
            if dy == -3:
                col = dkw[1]
            elif dy == -2:
                col = wod[4] if (dx % 4 != 0) else ced[4]
            elif dy <= 0:
                col = wod[3] if ((dx + dy) % 3 != 0) else wod[4]
            elif dy <= 2:
                col = wod[2] if (dx % 3 != 0) else dkw[2]
            elif dy == 3:
                col = dkw[1]
            else:
                col = dkw[0]
            c.px(x, y, col)
    # Right rounded bark end of log
    for dy in range(-2, 4):
        c.px(42, 10 + dy, wod[2] if dy < 1 else dkw[1])
        c.px(43, 10 + dy, dkw[0])

    # Left ringed end-grain cut face of the log on sawhorse (cx=6, cy=11, rx=2.8, ry=3.8)
    for y in range(7, 16):
        for x in range(3, 10):
            ndx = (x - 6.0) / 2.8
            ndy = (y - 11.2) / 3.8
            d2 = ndx * ndx + ndy * ndy
            if d2 <= 1.05:
                if d2 >= 0.72:
                    col = wod[2] if ndy < 0 else dkw[1]
                elif d2 <= 0.14:
                    col = cha[3]
                elif 0.34 <= d2 <= 0.52:
                    col = flw[3]
                else:
                    col = yel[4] if (ndx + ndy) < 0 else cha[6]
                c.px(x, y, col)

    # Half-sawn deep kerf notch at x=23..24 (sawn halfway down exposing bright golden heartwood!)
    c.vline(22, 8, 11, cha[6])
    c.vline(23, 8, 12, dkw[0])  # deep dark saw-cut slot
    c.vline(24, 8, 11, yel[4])  # bright freshly sawn wood lip
    c.px(23, 7, None)           # notch open at top silhouette!
    c.px(24, 7, None)

    # 3. Front crossing legs of X-frame sawbuck overlapping front of log cradle + iron pivot bolts
    for cx in (13, 34):
        draw_beam(cx + 4, 8, cx - 4, 27, cha[6], flw[4], wod[1])
        # Beveled top tips of X-horns
        c.px(cx - 4, 7, cha[6])
        c.px(cx + 4, 7, ced[5])
        # Forged iron pivot bolt at X-intersection (cx, 17)
        c.rect(cx - 1, 16, cx + 1, 18, stl[1])
        c.px(cx, 17, cwh[5])

    # Conical mound of golden sawdust directly beneath the kerf cut (x=19..27, y=25..29)
    for sy, sx0, sx1 in [(25, 22, 24), (26, 21, 25), (27, 19, 27), (28, 18, 28)]:
        for sx in range(sx0, sx1 + 1):
            col = yel[5] if sx <= 22 and sy <= 26 else (yel[4] if (sx + sy) % 2 == 0 else cha[6])
            if sx >= sx1 - 1:
                col = cha[4]
            c.px(sx, sy, col)

    # 4. Two-man crosscut logging saw resting across front-right (x=16..44, y=18..29)
    # Wide slightly curved steel blade from (17, 23) to (42, 21) with bright serrated teeth along bottom!
    for bx in range(17, 43):
        curve = int(round(1.4 * math.sin(((bx - 17) / 25.0) * math.pi)))
        by = 22 + (25 - (bx - 17)) // 14 + curve
        c.px(bx, by - 1, stl[1])                        # dark upper spine outline
        c.px(bx, by, cwh[5] if bx < 33 else stl[6])     # gleaming steel upper bevel
        c.px(bx, by + 1, stl[4] if (bx % 5 != 0) else stl[5])  # brushed steel blade belly
        c.px(bx, by + 2, stl[2])                        # lower tooth gullet line
        # Alternating M-tooth crosscut serrations along bottom edge!
        if bx % 2 == 0:
            c.px(bx, by + 3, wht[6] if bx < 34 else stl[5])
        else:
            c.px(bx, by + 3, stl[0])

    # Two upright turned hardwood handles bolted at both ends of the two-man crosscut saw!
    for hx, hy_top in [(16, 17), (43, 15)]:
        # Brass/iron ferrule bracket gripping blade end
        c.rect(hx - 1, hy_top + 5, hx + 1, hy_top + 7, stl[2])
        c.px(hx, hy_top + 6, stl[5])
        # Upright turned reddish-oak grip post
        for dy in range(0, 5):
            y = hy_top + dy
            c.px(hx - 1, y, wod[1])
            c.px(hx, y, aka[6] if dy < 2 else aka[5])
            c.px(hx + 1, y, aka[3])
            c.px(hx + 2, y, dkw[1])
        c.hline(hx, hx + 1, hy_top - 1, wod[2])

    return c


# ---------------------------------------------------------------------------
# 7. fm-w03-for-maple-s (2x3 = 32x48, Class A)
# Tree trunk fitted with metal maple-sap spile dripping into a hanging galvanized bucket.
# ---------------------------------------------------------------------------
def make_for_maple_s() -> Canvas:
    c = Canvas(2, 3)  # 32x48
    mpl = R["maple"]
    aka = R["aka"]
    org = R["orange"]
    cha = R["cha"]
    yel = R["yellow"]
    wod = R["wood"]
    ced = R["cedar"]
    dkw = R["darkwood"]
    ibu = R["ibushi"]
    stl = R["steel"]
    cwh = R["coolwhite"]
    mos = R["moss"]
    soi = R["soil"]

    # Ground contact shadow
    c.shadow_ellipse(16, 44, 12.5, 3.4, soi[0])
    c.shadow_ellipse(15, 43, 9.0, 2.4, dkw[0])

    # 1. Sturdy furrowed sugar-maple trunk (x=9..21, y=14..43) + flaring mossy roots
    for y in range(14, 44):
        half_w = 5 if y < 35 else (6 if y < 40 else 7)
        x0, x1 = 15 - half_w, 15 + half_w - 1
        for x in range(x0, x1 + 1):
            rel = x - x0
            span = max(1, x1 - x0)
            if rel == 0:
                col = wod[1]
            elif rel == span:
                col = dkw[0]
            elif rel == 1:
                col = ced[4]
            elif rel == 2:
                col = ced[5] if (y + x) % 3 != 0 else wod[4]
            elif rel >= span - 1:
                col = dkw[1]
            else:
                furrow = (x * 2 + (y // 2)) % 4
                col = [wod[1], ced[3], wod[3], wod[2]][furrow]
            if y <= 19:
                col = dkw[1] if rel > 1 else wod[1]
            c.px(x, y, col)

    # Flaring roots & velvety forest moss at base (y=41..46)
    for rx, ry, rc in [
        (7, 42, ced[4]), (6, 43, wod[3]), (5, 44, wod[2]), (7, 44, dkw[1]),
        (12, 43, ced[4]), (12, 44, wod[3]), (11, 45, wod[2]), (13, 45, dkw[1]),
        (18, 43, wod[2]), (19, 44, dkw[2]), (20, 45, dkw[0]),
        (22, 42, wod[2]), (24, 43, dkw[1]), (25, 44, dkw[0]),
        (9, 44, mos[3]), (10, 44, mos[4]), (15, 44, mos[3]), (16, 45, mos[2]),
    ]:
        c.px(rx, ry, rc)

    # 2. Multi-lobed warm scarlet & amber sugar-maple foliage fringe crowning top (y=1..18)
    maple_ramp = [mpl[0], mpl[1], mpl[2], mpl[3], mpl[4], aka[5], aka[6]]
    maple_gold = [mpl[0], aka[1], org[2], aka[4], cha[5], cha[6], yel[4]]
    mask = np.zeros((c.h, c.w), dtype=bool)
    render_bough_lobe(c, mask, 8, 12, 6.2, 5.2, 0.04, maple_ramp, "bramble", seed=17, alt_ramp=maple_gold, g_cx=14.0, g_cy=9.0, g_scale=12.0)
    render_bough_lobe(c, mask, 23, 13, 6.2, 5.2, -0.14, maple_ramp, "bramble", seed=29, alt_ramp=maple_gold, g_cx=14.0, g_cy=9.0, g_scale=12.0)
    render_bough_lobe(c, mask, 15, 13, 7.2, 5.4, 0.08, maple_ramp, "bramble", seed=41, alt_ramp=maple_gold, g_cx=14.0, g_cy=9.0, g_scale=12.0)
    render_bough_lobe(c, mask, 11, 6, 6.5, 4.6, 0.34, maple_ramp, "bramble", seed=53, alt_ramp=maple_gold, g_cx=14.0, g_cy=9.0, g_scale=12.0)
    render_bough_lobe(c, mask, 20, 7, 6.2, 4.6, 0.18, maple_ramp, "bramble", seed=67, alt_ramp=maple_gold, g_cx=14.0, g_cy=9.0, g_scale=12.0)
    finalize_canopy_outline(c, mask, maple_ramp, preserve_gaps=False)

    # Cast shadow of hanging bucket onto trunk bark (x=13..20, y=29..41)
    for sy in range(29, 41):
        c.px(13, sy, dkw[0])
        c.px(14, sy, dkw[0])

    # 3. Forged metal maple-sap spile (tap + hanging hook + spout) driven into trunk at (16..20, 23..26)
    c.px(15, 24, dkw[0])  # tap hole bore shadow
    c.rect(16, 24, 20, 25, stl[2])
    c.hline(16, 19, 24, cwh[5])  # gleaming top barrel of spile
    c.px(20, 24, stl[5])
    c.px(20, 25, stl[3])
    c.px(18, 23, stl[5])         # upright bucket hanger hook on spile
    c.px(18, 22, cwh[5])

    # Wire bail handle arching from bucket rims up to spile hook (18, 23)
    c.line(15, 29, 17, 24, stl[4])
    c.line(23, 29, 19, 24, stl[3])

    # 4. Hanging 3/4 cylindrical galvanized steel sap bucket (x=14..24, y=28..40)
    # Cylindrical metal front wall (y=30..39, slight bucket taper)
    for y in range(30, 40):
        x0 = 14 if y < 37 else 15
        x1 = 24 if y < 37 else 23
        rib = y in (33, 36)
        for x in range(x0, x1 + 1):
            if x == x0:
                col = ibu[1]
            elif x == x1:
                col = stl[0]
            elif x == x0 + 1:
                col = ibu[6] if not rib else cwh[5]
            elif x == x0 + 2:
                col = cwh[5] if not rib else ibu[7]  # crisp vertical galvanized specular highlight!
            elif x == x0 + 3:
                col = ibu[5]
            elif x <= x1 - 3:
                col = ibu[4] if not rib else ibu[5]
            elif x == x1 - 2:
                col = ibu[3]
            else:
                col = ibu[2]
            c.px(x, y, col)
    # Curved bottom rim of galvanized bucket (y=40)
    c.hline(16, 22, 40, stl[0])
    c.hline(16, 21, 39, ibu[2])
    c.px(15, 39, ibu[1])
    c.px(23, 39, stl[0])

    # 3/4 elliptical open top rim of bucket (cx=19, cy=29.5, rx=5.0, ry=2.0) brimming with golden maple sap!
    for y in range(28, 32):
        for x in range(14, 25):
            ndx = (x - 19.0) / 5.0
            ndy = (y - 29.5) / 2.0
            d2 = ndx * ndx + ndy * ndy
            if d2 <= 1.08:
                if d2 >= 0.62:
                    col = cwh[5] if ndy < 0 and ndx < 0.3 else (ibu[5] if ndy < 0 else ibu[1])
                else:
                    # Golden-amber translucent maple sap pool inside bucket + concentric drip ripple!
                    col = yel[5] if (x, y) in ((18, 29), (20, 29)) else (cha[6] if x < 20 else cha[5])
                c.px(x, y, col)

    # Glistening sap droplet mid-drip from spile tip (20, 26..27) right into golden sap pool!
    c.px(20, 26, cwh[5])
    c.px(20, 27, yel[5])
    c.px(19, 29, cwh[5])  # tiny splash sparkle on sap surface

    # Fallen scarlet maple leaf on ground beside root
    c.px(23, 45, aka[5])
    c.px(24, 45, mpl[3])

    return c


# ---------------------------------------------------------------------------
# 8. fm-w03-for-berry (2x2 = 32x32, Class B)
# Dense thorny woodland bramble bush dotted with sweet dark berries and blossoms.
# ---------------------------------------------------------------------------
def make_for_berry() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    lwn = R["lawn"]
    brk = R["brick"]
    wod = R["wood"]
    nvy = R["navy"]
    kur = R["kuro"]
    blu = R["blue"]
    cwh = R["coolwhite"]
    red = R["red"]
    pnk = R["pink"]
    wht = R["white"]
    yel = R["yellow"]
    soi = R["soil"]

    # Ground contact shadow
    c.shadow_ellipse(16, 27, 13.5, 3.6, soi[0])
    c.shadow_ellipse(16, 26, 10.5, 2.6, fol[0])

    # Arching thorny reddish-brown bramble canes peeking at base & outer tips
    canes = [
        (8, 27, 3, 21),
        (12, 27, 10, 28),
        (20, 27, 22, 28),
        (24, 26, 29, 20),
        (7, 13, 2, 10),
        (25, 13, 29, 9),
    ]
    for x0, y0, x1, y1 in canes:
        c.line(x0, y0, x1, y1, brk[2])
    # Sharp pale thorns along outer bramble canes
    for tx, ty in [(4, 21), (28, 19), (3, 9), (28, 8)]:
        c.px(tx, ty, cha := R["cha"][6])

    bramble_main = [fol[0], fol[1], fol[2], fol[3], lwn[3], grn[4], grn[5]]
    bramble_alt = [fol[0], grn[0], grn[1], fol[3], grn[3], fol[5], fol[6]]
    mask = np.zeros((c.h, c.w), dtype=bool)

    # 7 overlapping jagged thorny bramble lobes (visible sunlit 3/4 top dome + dense lower skirt)
    render_bough_lobe(c, mask, 8, 21, 6.2, 5.2, -0.10, bramble_main, "bramble", seed=11, alt_ramp=bramble_alt, g_cx=14.0, g_cy=12.0, g_scale=13.0)
    render_bough_lobe(c, mask, 24, 21, 6.2, 5.2, -0.26, bramble_main, "bramble", seed=19, alt_ramp=bramble_alt, g_cx=14.0, g_cy=12.0, g_scale=13.0)
    render_bough_lobe(c, mask, 16, 22, 7.6, 5.4, -0.16, bramble_main, "bramble", seed=29, g_cx=14.0, g_cy=12.0, g_scale=13.0)
    render_bough_lobe(c, mask, 9, 14, 6.5, 5.5, 0.14, bramble_main, "bramble", seed=41, alt_ramp=bramble_alt, g_cx=14.0, g_cy=12.0, g_scale=13.0)
    render_bough_lobe(c, mask, 23, 15, 6.5, 5.5, -0.06, bramble_main, "bramble", seed=53, g_cx=14.0, g_cy=12.0, g_scale=13.0)
    render_bough_lobe(c, mask, 19, 10, 6.2, 4.8, 0.20, bramble_main, "bramble", seed=67, g_cx=14.0, g_cy=12.0, g_scale=13.0)
    render_bough_lobe(c, mask, 13, 9, 6.5, 4.8, 0.36, bramble_main, "bramble", seed=79, alt_ramp=bramble_alt, g_cx=14.0, g_cy=12.0, g_scale=13.0)

    finalize_canopy_outline(c, mask, bramble_main, preserve_gaps=False)

    # 7 plump multi-drupelet dark blackberries (3x3 clustered drupelet beads + glossy highlight!)
    blackberries = [
        (11, 11), (19, 12), (7, 17), (15, 16), (24, 17), (12, 22), (21, 22),
    ]
    for bx, by in blackberries:
        c.px(bx, by - 2, grn[4])      # green berry calyx leaf cap
        c.px(bx - 1, by - 1, blu[4])  # glossy sunlit top-left drupelet
        c.px(bx, by - 1, cwh[5])      # crisp specular berry glint
        c.px(bx + 1, by - 1, nvy[2])
        c.px(bx - 1, by, nvy[2])
        c.px(bx, by, nvy[1])
        c.px(bx + 1, by, kur[0])
        c.px(bx, by + 1, kur[0])
        c.px(bx - 1, by + 1, nvy[0])

    # 3 ruby-purple ripening wild raspberries for rich woodland color depth
    for rx, ry in [(16, 10), (9, 20), (25, 22)]:
        c.px(rx, ry, pnk[4])
        c.px(rx + 1, ry, red[3])
        c.px(rx, ry + 1, red[2])
        c.px(rx + 1, ry + 1, red[0])

    # 4 dainty 5-petal white/pale-pink bramble blossoms with golden stamen centers
    for fx, fy in [(9, 8), (22, 9), (18, 19), (6, 23)]:
        c.px(fx, fy, yel[5])
        c.px(fx - 1, fy, wht[6])
        c.px(fx, fy - 1, wht[6])
        c.px(fx + 1, fy, pnk[5])
        c.px(fx, fy + 1, pnk[4])

    return c


# ---------------------------------------------------------------------------
# 9. fm-w03-for-fern (2x2 = 32x32, Class B)
# Lush woodland cluster of arching green ferns and tiny yellow buttercups.
# ---------------------------------------------------------------------------
def draw_fern_frond(
    c: Canvas,
    x0: float,
    y0: float,
    dx: float,
    dy: float,
    bend_y: float,
    steps: int,
    bright: bool,
) -> None:
    """Sculpt one arching pinnate woodland fern frond with paired serrated pinnae."""
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]

    # Normal vector perpendicular to frond direction for paired pinnae leaflets
    mag = max(0.5, math.hypot(dx, dy))
    nx = -dy / mag
    ny = dx / mag

    for s in range(1, steps + 1):
        t = s / float(steps)
        fx = x0 + dx * t
        fy = y0 + dy * t + bend_y * (t * t)
        ix, iy = int(round(fx)), int(round(fy))

        # Tapered leaflet span: widest around t=0.45, tapering to pointed tip at t=1.0
        wing = int(round(3.3 * math.sin(math.pi * min(0.95, t * 0.88 + 0.12))))
        if s % 2 == 1 and wing >= 1:
            for w in range(1, wing + 1):
                lx = int(round(fx + nx * w))
                ly = int(round(fy + ny * w))
                rx = int(round(fx - nx * w))
                ry = int(round(fy - ny * w))
                if bright:
                    c_up = grn[5] if (ly < iy or lx < ix) and t > 0.25 else grn[3]
                    c_dn = grn[2] if w < wing else fol[1]
                else:
                    c_up = fol[5] if t > 0.35 else fol[3]
                    c_dn = fol[2] if w < wing else fol[0]
                c.px(lx, ly, c_up if ly <= ry else c_dn)
                c.px(rx, ry, c_dn if ly <= ry else c_up)
                # Subtle dark under-outline on lower fronds for crisp separation
                if iy >= 16 and w == wing:
                    c.px_if_empty(lx, ly + 1, fol[0])
                    c.px_if_empty(rx, ry + 1, fol[0])

        # Central frond rachis stem
        stem_col = (grn[5] if t > 0.4 else mid[5]) if bright else (fol[4] if t > 0.45 else fol[2])
        if t < 0.2:
            stem_col = fol[1]
        c.px(ix, iy, stem_col)


def make_for_fern() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    grn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    yel = R["yellow"]
    cha = R["cha"]
    wht = R["white"]
    soi = R["soil"]

    # Woodland floor shadow + dark moist basal crown
    c.shadow_ellipse(16, 25, 13.0, 4.2, soi[0])
    c.ellipse(16, 20, 6.5, 4.5, fol[0])
    c.ellipse(16, 19, 4.8, 3.2, fol[1])

    # Layer 1: Back & lower-shaded outer arching fern fronds
    draw_fern_frond(c, 15, 18, -11.5, -6.5, 3.0, 12, bright=False)
    draw_fern_frond(c, 17, 18, 11.5, -6.0, 3.2, 12, bright=False)
    draw_fern_frond(c, 15, 17, -5.5, -12.5, 1.5, 12, bright=False)
    draw_fern_frond(c, 17, 17, 6.0, -12.0, 1.8, 12, bright=False)
    draw_fern_frond(c, 15, 20, -11.0, 3.5, 3.5, 11, bright=False)
    draw_fern_frond(c, 17, 20, 11.0, 3.5, 3.5, 11, bright=False)

    # Layer 2: Sunlit upper & foreground arching fern fronds (rich 3/4 radial volume!)
    draw_fern_frond(c, 16, 17, -1.0, -13.0, 1.0, 12, bright=True)
    draw_fern_frond(c, 15, 18, -9.5, -9.5, 2.2, 12, bright=True)
    draw_fern_frond(c, 17, 18, 9.0, -8.5, 2.4, 11, bright=True)
    draw_fern_frond(c, 15, 19, -11.5, -0.5, 3.5, 12, bright=True)
    draw_fern_frond(c, 17, 19, 10.5, 0.0, 3.5, 11, bright=False)
    draw_fern_frond(c, 15, 20, -5.5, 7.0, 1.8, 9, bright=True)
    draw_fern_frond(c, 17, 20, 5.5, 7.0, 1.8, 9, bright=False)
    draw_fern_frond(c, 16, 20, 0.0, 8.0, 1.0, 8, bright=True)

    # 2 tightly coiled spiral fiddlehead shoots unfurling from dark center crown!
    # Left sunlit fiddlehead (x=13..15, y=12..18)
    for fx, fy, fc in [
        (15, 18, grn[2]), (14, 17, grn[3]), (14, 16, grn[4]), (13, 15, grn[5]),
        (13, 14, yel[4]), (14, 13, yel[4]), (15, 13, grn[5]), (15, 14, grn[4]), (14, 14, fol[1]),
    ]:
        c.px(fx, fy, fc)
    # Right fiddlehead (x=17..19, y=13..18)
    for fx, fy, fc in [
        (17, 18, fol[2]), (18, 17, grn[3]), (18, 16, grn[4]),
        (19, 15, grn[5]), (18, 14, yel[4]), (17, 14, grn[4]), (18, 15, fol[1]),
    ]:
        c.px(fx, fy, fc)

    # 6 bright golden-yellow woodland buttercup wildflowers nestled among fern fronds!
    buttercups = [
        (9, 10, True), (22, 11, True), (6, 17, True),
        (25, 18, False), (11, 24, True), (21, 25, False),
    ]
    for bx, by, bright in buttercups:
        # Slender green flower pedicel stem
        c.px(bx, by + 2, grn[2])
        c.px(bx + 1, by + 1, fol[0])
        # 5-petal golden buttercup cup + warm amber heart
        c.px(bx, by, cha[5])                              # warm stamen heart
        c.px(bx - 1, by, wht[6] if bright else yel[5])    # dew-lit top-left petal
        c.px(bx, by - 1, yel[5])                          # top petal
        c.px(bx + 1, by, yel[4])                          # right petal
        c.px(bx, by + 1, yel[3])                          # lower petal

    # Soft moss tufts around basal skirt
    for mx, my, mc in [(8, 26, mos[3]), (9, 26, mos[4]), (23, 26, mos[2]), (24, 26, mos[3])]:
        c.px(mx, my, mc)

    return c


# ---------------------------------------------------------------------------
# 10. fm-w03-for-moss-dc (2x2 = 32x32, Class C, decal=True)
# Walkable forest floor decal of pine cones, moss tufts, and fallen needles.
# ---------------------------------------------------------------------------
def make_for_moss_dc() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    mos = R["moss"]
    mid = R["midori"]
    stw = R["straw"]
    cha = R["cha"]
    ced = R["cedar"]
    wod = R["wood"]
    dkw = R["darkwood"]
    aka = R["aka"]

    # Walkable low-relief forest floor decal (transparent ground, 2px clear outer border)
    # 1. Scattered wispy fallen pine-needle pairs (calm golden-straw, dry cedar & sage-moss needles)
    needles = [
        (5, 5, stw[3], stw[2], 1, 0),
        (13, 4, cha[4], stw[2], 1, 1),
        (23, 6, mos[3], mos[2], -1, 1),
        (4, 14, stw[3], ced[3], 1, 1),
        (15, 13, stw[4], stw[2], 1, 0),
        (26, 15, cha[4], wod[3], -1, 1),
        (6, 23, mos[3], stw[2], 1, 0),
        (17, 21, stw[3], cha[3], 1, 1),
        (25, 25, stw[3], stw[1], -1, 0),
        (12, 27, cha[4], stw[2], 1, 0),
    ]
    for nx, ny, c1, c2, dx, dy in needles:
        c.px(nx, ny, c1)
        c.px(nx + dx, ny + dy, c2)
        c.px(nx + dx * 2, ny + dy, stw[1] if c2 != mos[2] else mos[1])

    # 2. Three velvety low-relief cushion-moss tufts (irregular organic patches, soft contrast)
    moss_patches = [
        (9, 9, [(0, 0, mos[4]), (-1, 0, mos[4]), (1, 0, mos[3]), (-2, 1, mos[3]), (-1, 1, mid[5]),
                (0, 1, mos[3]), (1, 1, mos[2]), (2, 1, mos[2]), (-1, 2, mos[2]), (0, 2, mos[1]), (1, 2, mos[1])]),
        (22, 11, [(0, 0, mid[5]), (1, 0, mos[4]), (-1, 1, mos[4]), (0, 1, mos[3]), (1, 1, mos[3]),
                  (2, 1, mos[2]), (0, 2, mos[2]), (1, 2, mos[1])]),
        (14, 23, [(0, 0, mos[4]), (1, 0, mid[5]), (-1, 1, mos[3]), (0, 1, mos[4]), (1, 1, mos[3]),
                  (2, 1, mos[2]), (-1, 2, mos[1]), (0, 2, mos[2]), (1, 2, mos[1])]),
    ]
    for mx, my, pts in moss_patches:
        for dx, dy, mc in pts:
            c.px(mx + dx, my + dy, mc)

    # 3. Tiny fallen dry pine twig (x=15..20, y=16..18) & 2 warm russet fallen forest leaves
    for tx, ty, tc in [
        (15, 16, ced[4]), (16, 16, wod[3]), (17, 17, wod[3]),
        (18, 17, wod[2]), (19, 18, wod[2]), (20, 18, wod[1]),
        (17, 16, ced[3]), (18, 15, mos[3]),
    ]:
        c.px(tx, ty, tc)

    for lx, ly, hi, md, dk in [
        (18, 7, cha[5], aka[4], wod[2]),
        (7, 18, cha[6], cha[4], wod[2]),
    ]:
        c.px(lx, ly, hi)
        c.px(lx + 1, ly, md)
        c.px(lx + 1, ly + 1, md)
        c.px(lx + 2, ly + 1, dk)

    # 4. Four sculpted scaly woodland pine cones resting on ground with 1px soft contact shadow
    # Pine cone 1 (upper-left beside moss: x=10..12, y=10..12)
    c.hline(10, 13, 13, mos[0])
    for px_x, px_y, pc in [
        (10, 10, cha[6]), (11, 10, cha[4]),
        (10, 11, wod[3]), (11, 11, cha[5]), (12, 11, wod[2]),
        (11, 12, wod[2]), (12, 12, dkw[1]),
    ]:
        c.px(px_x, px_y, pc)

    # Pine cone 2 (upper-right: x=24..26, y=8..10)
    c.hline(24, 26, 11, mos[0])
    for px_x, px_y, pc in [
        (25, 8, cha[5]), (26, 8, wod[3]),
        (24, 9, cha[6]), (25, 9, wod[3]), (26, 9, wod[2]),
        (24, 10, wod[2]), (25, 10, dkw[1]),
    ]:
        c.px(px_x, px_y, pc)

    # Pine cone 3 (lower-right larger scaly cone: x=21..24, y=20..22)
    c.hline(21, 24, 23, mos[0])
    for px_x, px_y, pc in [
        (21, 20, cha[6]), (22, 20, wod[3]), (23, 20, cha[5]),
        (21, 21, wod[3]), (22, 21, cha[5]), (23, 21, wod[2]), (24, 21, wod[1]),
        (22, 22, wod[2]), (23, 22, dkw[1]),
    ]:
        c.px(px_x, px_y, pc)

    # Pine cone 4 (lower-left: x=9..11, y=24..26)
    c.hline(9, 11, 27, mos[0])
    for px_x, px_y, pc in [
        (9, 24, cha[6]), (10, 24, cha[4]),
        (9, 25, wod[3]), (10, 25, cha[5]), (11, 25, wod[2]),
        (10, 26, wod[2]), (11, 26, dkw[1]),
    ]:
        c.px(px_x, px_y, pc)

    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("fm-w03-for-pine", 3, 4, "Class B", make_for_pine),
    ("fm-w03-for-oak", 3, 4, "Class B", make_for_oak),
    ("fm-w03-for-birch", 3, 4, "Class B", make_for_birch),
    ("fm-w03-for-logpile", 4, 2, "Class A", make_for_logpile),
    ("fm-w03-for-stump", 2, 2, "Class A", make_for_stump),
    ("fm-w03-for-sawhrse", 3, 2, "Class A", make_for_sawhrse),
    ("fm-w03-for-maple-s", 2, 3, "Class A", make_for_maple_s),
    ("fm-w03-for-berry", 2, 2, "Class B", make_for_berry),
    ("fm-w03-for-fern", 2, 2, "Class B", make_for_fern),
    ("fm-w03-for-moss-dc", 2, 2, "Class C (decal)", make_for_moss_dc),
]


def verify_buffer_strict(name: str, buf: np.ndarray, allowed_rgbs: set[tuple[int, int, int]]) -> None:
    alphas = set(np.unique(buf[:, :, 3]).tolist())
    assert alphas.issubset({0, 255}), f"{name}: non-binary alpha {alphas}"
    opaque = buf[buf[:, :, 3] == 255][:, :3]
    assert len(opaque) > 0, f"{name}: empty sprite!"
    for r, g, b in np.unique(opaque, axis=0):
        rgb = (int(r), int(g), int(b))
        assert rgb != (0, 0, 0), f"{name}: pure #000000 pixel!"
        assert rgb in allowed_rgbs, f"{name}: off-palette RGB {rgb}"


def build_preview_4x(generated: list[tuple[str, int, int, str, Path]]) -> None:
    """Render 5x2 4x nearest-neighbor + 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 316, 344
    hdr_h = 36
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (22, 25, 34, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "FM03 Farm Valley - Batch fm03_b02 Forestry, Logging, Sawmill & Wild Foraging (4x QA + 1x | farm-valley.json)",
        fill=(228, 233, 242, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle([x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5], fill=(32, 37, 49, 255), outline=(58, 66, 84, 255))

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = y0 + 12 + (264 - sp4.height) // 2
        chk = Image.new("RGBA", (sp4.width, sp4.height), (46, 52, 66, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle([tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)], fill=(54, 61, 78, 255))
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(66, 74, 94, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(66, 74, 94, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        draw.rectangle([stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height], outline=(84, 94, 116, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        # 1x actual-size inset in bottom-right of card
        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 10
        draw.rectangle([ix - 3, iy - 3, ix + sw + 2, iy + sh + 2], fill=(44, 50, 64, 255), outline=(88, 98, 122, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("fm-w03-", "")
        draw.text((x0 + 12, y0 + cell_h - 40), f"{idx + 1}. {short_id}", fill=(235, 240, 248, 255))
        draw.text((x0 + 12, y0 + cell_h - 23), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(154, 165, 186, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = {col[:3] for cols in R.values() for col in cols}
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        assert (canvas.w, canvas.h) == (wt * 16, ht * 16), f"{item_id}: wrong size"
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        generated.append((item_id, wt, ht, fcls, out_path))
        print(f"Generated {out_path.name} ({canvas.w}x{canvas.h})")

    build_preview_4x(generated)
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
