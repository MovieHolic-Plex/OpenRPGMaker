#!/usr/bin/env python3
"""Strict 1-Pass pixel-art generator for WF02 batch wf02_b03.

World: wild_frontier (Phase 3K)
Pack: wf02_ancient_shrine_flora_highland / Batch: wf02_b03
Title: 아칼라 단풍나무·고원 참나무·자작나무·거대 고목 (10)
Palette: harness/object-gen-v2/palettes/fable-city.json (100% locked, binary alpha 0/255, zero #000000)
Perspective: True 3/4 orthographic RPG top-down (clustered multi-lobed serrated foliage, flared roots, bark grain)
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
OBJGEN_ROOT = REPO_ROOT / "harness" / "object-gen-v2"
if str(OBJGEN_ROOT) not in sys.path:
    sys.path.insert(0, str(OBJGEN_ROOT))

from objectgen_v2.palette import load_palette, verify_sprite  # noqa: E402

PALETTE_PATH = OBJGEN_ROOT / "palettes" / "fable-city.json"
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
    """Crisp pixel-art canvas strictly locked to RGBA palette tuples and binary alpha."""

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

    def px_if_opaque(self, x: int, y: int, col: RGBA) -> None:
        if 0 <= x < self.w and 0 <= y < self.h and self.buf[y, x, 3] == 255:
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

    def shadow_ellipse(self, cx: float, cy: float, rx: float, ry: float, col: RGBA) -> None:
        x_min = max(0, int(cx - rx - 1))
        x_max = min(self.w - 1, int(cx + rx + 1))
        y_min = max(0, int(cy - ry - 1))
        y_max = min(self.h - 1, int(cy + ry + 1))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / max(rx, 0.1)
                dy = (y - cy) / max(ry, 0.1)
                if dx * dx + dy * dy <= 1.0 and self.buf[y, x, 3] == 0:
                    self.buf[y, x] = col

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


# ---------------------------------------------------------------------------
# Botanical Multi-Lobed Foliage & Bark Primitives (NEVER smooth ovals/lollipops)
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
    """Stamp serrated multi-pixel leaf/needle tufts with top-left light & deep pocket creases."""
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

    if style == "maple":
        # Palmate notched 5-point maple leaf cluster (serrated star-like points)
        v = variant % 3
        if v == 0:
            put(-1, -2, c_hi)
            put(1, -2, c_md)
            put(-2, -1, c_hi)
            put(-1, -1, c_hi)
            put(0, -1, c_md)
            put(1, -1, c_md)
            put(-2, 0, c_hi)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(2, 0, c_dk)
            put(-1, 1, c_md)
            put(0, 1, c_dk)
            put(2, 1, c_dk)
            put(1, 1, c_cr, only_over_canopy=True)
        elif v == 1:
            put(0, -2, c_hi)
            put(-1, -1, c_hi)
            put(0, -1, c_hi)
            put(2, -1, c_md)
            put(-2, 0, c_md)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-1, 1, c_dk)
            put(1, 1, c_dk)
            put(0, 2, c_dk)
            put(0, 1, c_cr, only_over_canopy=True)
        else:
            put(-1, -1, c_hi)
            put(1, -1, c_hi)
            put(-2, 0, c_hi)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(-2, 1, c_md)
            put(0, 1, c_dk)
            put(1, 2, c_cr, only_over_canopy=True)
    elif style == "birch":
        # Airy fluttering diamond/heart birch leaf spray (delicate serrated edges)
        v = variant % 3
        if v == 0:
            put(0, -1, c_hi)
            put(-1, -1, c_hi)
            put(-1, 0, c_hi)
            put(0, 0, c_md)
            put(1, 0, c_md)
            put(-1, 1, c_md)
            put(0, 1, c_dk)
            put(1, 1, c_cr, only_over_canopy=True)
        elif v == 1:
            put(0, -2, c_hi)
            put(-1, -1, c_hi)
            put(0, -1, c_md)
            put(1, -1, c_md)
            put(-1, 0, c_md)
            put(0, 0, c_dk)
            put(1, 0, c_dk)
            put(0, 1, c_cr, only_over_canopy=True)
        else:
            put(-1, -1, c_hi)
            put(0, -1, c_hi)
            put(-2, 0, c_hi)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(0, 1, c_dk)
    elif style == "oak":
        # Broad scalloped multi-lobed oak leaf cluster (5x4 notched lobes)
        v = variant % 3
        if v == 0:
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
        elif v == 1:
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
        else:
            put(-1, -1, c_hi)
            put(1, -1, c_md)
            put(-2, 0, c_hi)
            put(-1, 0, c_md)
            put(0, 0, c_md)
            put(1, 0, c_dk)
            put(2, 0, c_dk)
            put(-1, 1, c_md)
            put(0, 1, c_dk)
            put(1, 2, c_cr, only_over_canopy=True)
    elif style == "pine":
        # Drooping serrated conifer needle skirt spray (jagged downward fingers)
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
    else:
        # Jagged thorny bramble / wild berry shrub leaf tuft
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
    g_cx: float | None = None,
    g_cy: float | None = None,
    g_scale: float | None = None,
) -> None:
    """Sculpt one 3D irregular bough lobe out of shingled leaf/needle tuft clusters."""
    if g_cx is None:
        g_cx = c.w * 0.46
    if g_cy is None:
        g_cy = c.h * 0.36
    if g_scale is None:
        g_scale = max(16.0, min(c.w, c.h) * 0.42)

    # 1. Carve deep inter-bough overhang shadow onto already-drawn lower canopy pixels
    for y in range(max(0, int(cy + ry * 0.22)), min(c.h, int(cy + ry + 3))):
        for x in range(max(0, int(cx - rx - 1)), min(c.w, int(cx + rx + 2))):
            dx = (x - cx) / max(rx, 0.5)
            dy = (y - (cy + 1.5)) / max(ry, 0.5)
            if 0.60 <= dx * dx + dy * dy <= 1.25 and canopy_mask[y, x]:
                c.buf[y, x] = ramp[0] if (x + y) % 3 != 0 else ramp[1]

    # 2. Staggered tuft anchors inside harmonic notched boundary (never a smooth oval)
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
            ang_mod = 0.14 * (((tx * 13 + ty * 7 + seed) % 5) - 2)
            if ndx * ndx + ndy * ndy <= 0.88 + ang_mod:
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
    """Apply selective material-tinted dark outline & seal accidental 1px pinholes."""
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
            elif emp_rt and x >= mid_x + 4 and y >= mid_y - 8:
                edge_updates.append((x, y, ramp[0]))
            elif emp_dn or emp_rt:
                edge_updates.append((x, y, ramp[1]))
            elif x <= mid_x and y <= mid_y - 6:
                edge_updates.append((x, y, ramp[2]))
            else:
                edge_updates.append((x, y, ramp[1]))

    for x, y, col in edge_updates:
        c.buf[y, x] = col


def draw_gnarled_trunk(
    c: Canvas,
    cx: int,
    y_top: int,
    y_bot: int,
    half_w_top: int,
    half_w_bot: int,
    bark_ramp: list[RGBA],
    hi_ramp: list[RGBA],
    dk_ramp: list[RGBA],
    moss_patches: bool = True,
) -> None:
    """Sculpt a ridged trunk with vertical bark grain, overhang shadow, and flared roots."""
    mos = R["moss"]
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span_y
        # Organic curve & root flare near bottom
        sway = int(round(math.sin(t * 2.6) * 1.2))
        flare = int(round((max(0.0, t - 0.65) / 0.35) ** 1.8 * (half_w_bot - half_w_top + 2)))
        hw = half_w_top + int(round(t * (half_w_bot - half_w_top) * 0.5)) + flare
        x0 = cx + sway - hw
        x1 = cx + sway + hw
        span_x = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            rel = x - x0
            grain = ((x * 5 + y * 2) % 7)
            if rel == 0:
                col = dk_ramp[1]
            elif rel == span_x:
                col = dk_ramp[0]
            elif y < y_top + 5:
                # Deep canopy overhang shadow on upper trunk
                col = dk_ramp[1] if rel > 2 else bark_ramp[2]
            elif rel <= max(1, span_x // 4):
                col = hi_ramp[5] if grain < 3 else bark_ramp[4]
            elif rel <= span_x // 2:
                col = bark_ramp[4] if grain in (0, 2, 4) else (bark_ramp[2] if grain == 5 else bark_ramp[3])
            elif rel >= span_x - 2:
                col = dk_ramp[1] if grain != 1 else bark_ramp[1]
            else:
                col = bark_ramp[2] if grain % 2 == 0 else dk_ramp[2]
            if moss_patches and t > 0.55 and ((x * 11 + y * 7) % 13 == 0) and 1 <= rel <= span_x - 2:
                col = mos[3 if rel < span_x // 2 else 2]
            c.px(x, y, col)

    # Flaring root claws gripping ground on left, center, and right
    for side, rcol_hi, rcol_md, rcol_dk in (
        (-1, hi_ramp[4], bark_ramp[3], dk_ramp[1]),
        (0, bark_ramp[4], bark_ramp[2], dk_ramp[1]),
        (1, bark_ramp[3], bark_ramp[2], dk_ramp[0]),
    ):
        rx_start = cx + side * (half_w_bot - 1)
        for step in range(1, 5):
            rx = rx_start + side * step + (0 if side != 0 else (step % 2 - 1))
            ry = y_bot - 1 + (step + 1) // 2
            c.px(rx, ry, rcol_hi if step <= 2 else rcol_md)
            c.px(rx, ry + 1, rcol_dk)
            if side != 0:
                c.px(rx - side, ry, rcol_md)


# ---------------------------------------------------------------------------
# 1. wf-w02-flr-red (4x4 = 64x64, formClass C)
# Vibrant crimson-and-orange autumn frontier maple tree (Akkala maple)
# ---------------------------------------------------------------------------
def make_flr_red() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    wd = R["wood"]
    dw = R["darkwood"]
    cha = R["cha"]
    soi = R["soil"]

    # Rich Akkala crimson-scarlet & fiery orange-gold maple ramps
    maple_crimson = [mp[0], mp[1], mp[2], rd[2], rd[3], rd[4], og[4]]
    maple_blaze = [mp[0], rd[1], og[2], og[3], og[4], yl[4], yl[5]]

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Rear lower crimson canopy lobes behind forked limbs
    render_bough_lobe(c, mask, 14, 34, 9.5, 6.8, -0.26, maple_crimson, "maple", seed=11)
    render_bough_lobe(c, mask, 49, 35, 9.5, 6.8, -0.36, maple_crimson, "maple", seed=17)

    # Ground contact shadow
    c.shadow_ellipse(33, 58, 17.5, 4.2, soi[0])
    c.shadow_ellipse(32, 57, 13.0, 3.0, dw[0])

    # Gnarled dark Akkala trunk + wide forked branches peeking between leaf tiers
    c.line(30, 38, 19, 28, wd[3])
    c.line(30, 39, 19, 29, dw[1])
    c.line(33, 38, 45, 29, wd[2])
    c.line(33, 39, 45, 30, dw[0])
    draw_gnarled_trunk(c, 31, 35, 57, 4, 6, wd, cha, dw, moss_patches=True)

    # Tiny fallen red/orange maple leaves around flared roots
    for lx, ly, lc in ((17, 58, rd[3]), (18, 58, og[4]), (23, 60, mp[3]), (41, 59, rd[4]), (45, 58, og[3]), (38, 60, yl[4])):
        c.px(lx, ly, lc)

    # Multi-tiered irregular scalloped maple bough clusters (9 distinct overlapping lobes)
    render_bough_lobe(c, mask, 13, 27, 9.2, 7.0, 0.02, maple_crimson, "maple", seed=23, alt_ramp=maple_blaze)
    render_bough_lobe(c, mask, 50, 28, 9.2, 7.0, -0.22, maple_crimson, "maple", seed=29)
    render_bough_lobe(c, mask, 25, 32, 10.2, 6.8, -0.06, maple_crimson, "maple", seed=37, alt_ramp=maple_blaze)
    render_bough_lobe(c, mask, 39, 33, 10.0, 6.8, -0.18, maple_crimson, "maple", seed=43)

    # Mid-crown fiery crimson & orange lobes
    render_bough_lobe(c, mask, 18, 19, 9.8, 7.2, 0.18, maple_crimson, "maple", seed=53, alt_ramp=maple_blaze)
    render_bough_lobe(c, mask, 45, 20, 9.5, 7.0, -0.05, maple_crimson, "maple", seed=59, alt_ramp=maple_blaze)
    render_bough_lobe(c, mask, 32, 22, 10.8, 7.4, 0.12, maple_crimson, "maple", seed=67, alt_ramp=maple_blaze)

    # Upper sunlit flame-orange & scarlet crown peaks (asymmetric multi-peaked silhouette)
    render_bough_lobe(c, mask, 24, 11, 9.2, 6.5, 0.34, maple_blaze, "maple", seed=73, alt_ramp=maple_crimson)
    render_bough_lobe(c, mask, 38, 12, 8.6, 6.2, 0.16, maple_crimson, "maple", seed=83, alt_ramp=maple_blaze)

    finalize_canopy_outline(c, mask, maple_crimson, preserve_gaps=False)
    return c


# ---------------------------------------------------------------------------
# 2. wf-w02-flr-gld (4x4 = 64x64, formClass C)
# Tall white-barked frontier birch tree crowned with shimmering golden-yellow clusters
# ---------------------------------------------------------------------------
def make_flr_gld() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    yl = R["yellow"]
    og = R["orange"]
    rt = R["rooftile"]
    wh = R["white"]
    cr = R["cream"]
    ku = R["kuro"]
    dw = R["darkwood"]
    mos = R["moss"]
    soi = R["soil"]

    # Shimmering highland golden-birch leaf ramps (warm amber depths -> bright sunlit gold)
    birch_gold = [yl[0], og[1], yl[1], yl[2], yl[3], yl[4], yl[5]]
    birch_amber = [og[0], rt[2], og[2], og[3], yl[3], og[5], yl[5]]

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Rear lower airy golden lobes
    render_bough_lobe(c, mask, 16, 33, 8.2, 6.2, -0.22, birch_gold, "birch", seed=13, alt_ramp=birch_amber)
    render_bough_lobe(c, mask, 47, 34, 8.2, 6.2, -0.32, birch_gold, "birch", seed=19, alt_ramp=birch_amber)

    # Ground shadow
    c.shadow_ellipse(32, 59, 15.0, 3.8, soi[0])
    c.shadow_ellipse(31, 58, 10.5, 2.6, dw[0])

    # Slender forked white paper-birch trunk & twin visible white limbs (y=24..58)
    # Left & right white fork branches reaching up into golden boughs
    for step in range(14):
        lx = 29 - step // 2
        ly = 37 - step
        c.hline(lx, lx + 2, ly, wh[5] if step % 3 != 0 else ku[2])
        c.px(lx + 2, ly, cr[2])
        rx = 32 + (step * 2) // 3
        ry = 38 - step
        c.hline(rx, rx + 2, ry, wh[4] if step % 4 != 0 else ku[1])
        c.px(rx + 2, ry, ku[2])

    # Main white paper-birch trunk with horizontal dark lenticel bark eyes & dark basal fissure
    for y in range(34, 59):
        t = (y - 34) / 24.0
        flare = int(round((max(0.0, t - 0.72) / 0.28) ** 1.8 * 3))
        hw = 3 + (1 if t > 0.45 else 0) + flare
        x0, x1 = 31 - hw, 31 + hw
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            rel = x - x0
            if rel == 0:
                col = ku[3]
            elif rel == span:
                col = ku[0]
            elif y >= 54 and (rel in (span // 2, span // 2 + 1) or rel >= span - 2):
                # Characteristic rough dark fissured basal bark on mature birch
                col = ku[1] if (x + y) % 2 == 0 else dw[1]
            elif rel == 1:
                col = wh[6] if y > 37 else cr[3]
            elif rel <= span // 2 + 1:
                col = wh[5]
            elif rel == span - 1:
                col = cr[2]
            else:
                col = wh[3]
            # Horizontal dark birch lenticel dashes
            if y in (39, 43, 46, 50, 53) and 1 <= rel <= span - 2 and ((x + y) % 3 != 0):
                col = ku[1] if rel > span // 2 else ku[2]
            c.px(x, y, col)

    # Birch flared roots + moss & fallen gold leaves
    for rx, ry, rc in (
        (25, 58, wh[4]), (24, 59, cr[2]), (23, 59, ku[1]),
        (30, 59, ku[1]), (31, 59, wh[3]),
        (37, 58, cr[2]), (38, 59, ku[1]), (39, 59, ku[0]),
        (27, 58, mos[3]), (35, 58, mos[2]),
        (20, 59, yl[4]), (22, 60, og[4]), (41, 59, yl[3]), (44, 58, yl[4]),
    ):
        c.px(rx, ry, rc)

    # Airy multi-lobed golden birch crown (tall graceful highland silhouette, airy gaps preserved)
    render_bough_lobe(c, mask, 15, 25, 8.5, 6.8, 0.06, birch_gold, "birch", seed=29, alt_ramp=birch_amber)
    render_bough_lobe(c, mask, 47, 26, 8.5, 6.8, -0.18, birch_gold, "birch", seed=31, alt_ramp=birch_amber)
    render_bough_lobe(c, mask, 27, 29, 8.8, 6.2, -0.02, birch_gold, "birch", seed=37)
    render_bough_lobe(c, mask, 37, 30, 8.4, 6.0, -0.14, birch_gold, "birch", seed=41, alt_ramp=birch_amber)

    render_bough_lobe(c, mask, 20, 17, 8.8, 6.8, 0.22, birch_gold, "birch", seed=47)
    render_bough_lobe(c, mask, 43, 18, 8.5, 6.6, 0.00, birch_gold, "birch", seed=53, alt_ramp=birch_amber)
    render_bough_lobe(c, mask, 31, 19, 9.2, 6.8, 0.16, birch_gold, "birch", seed=59)

    render_bough_lobe(c, mask, 25, 10, 7.8, 6.0, 0.36, birch_gold, "birch", seed=67)
    render_bough_lobe(c, mask, 36, 11, 7.5, 5.8, 0.20, birch_gold, "birch", seed=71, alt_ramp=birch_amber)
    render_bough_lobe(c, mask, 30, 6, 5.8, 4.5, 0.42, birch_gold, "birch", seed=79)

    finalize_canopy_outline(c, mask, birch_gold, preserve_gaps=True)
    return c


# ---------------------------------------------------------------------------
# 3. wf-w02-flr-oak (5x5 = 80x80, formClass C)
# Grand open-air meadow oak tree with gnarled flared roots & sprawling green canopy
# ---------------------------------------------------------------------------
def make_flr_oak() -> Canvas:
    c = Canvas(5, 5)  # 80x80
    fol = R["foliage"]
    gn = R["green"]
    mid = R["midori"]
    mos = R["moss"]
    yl = R["yellow"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cha = R["cha"]
    soi = R["soil"]

    oak_main = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]]
    oak_lush = [mid[0], gn[0], gn[1], gn[2], gn[3], gn[4], mos[5]]

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Deep rear lower bough lobes framing the mighty trunk
    render_bough_lobe(c, mask, 15, 42, 11.5, 8.0, -0.28, oak_main, "oak", seed=11, alt_ramp=oak_lush)
    render_bough_lobe(c, mask, 64, 43, 11.5, 8.0, -0.38, oak_main, "oak", seed=17, alt_ramp=oak_lush)
    render_bough_lobe(c, mask, 39, 44, 13.0, 7.5, -0.32, oak_main, "oak", seed=21)

    # Broad meadow shadow beneath sprawling crown
    c.shadow_ellipse(41, 73, 24.0, 5.2, soi[0])
    c.shadow_ellipse(40, 72, 18.0, 3.8, dw[0])

    # Heavy sprawling oak limbs extending left & right into canopy
    c.poly([(35, 48), (19, 36), (22, 33), (38, 44)], wd[3])
    c.line(20, 35, 36, 46, cd[4])
    c.poly([(43, 48), (60, 37), (58, 34), (41, 44)], wd[2])
    c.line(43, 48, 60, 37, dw[0])

    # Mighty buttressed furrowed oak trunk (x~32..48, y=43..72)
    draw_gnarled_trunk(c, 40, 43, 71, 6, 9, wd, cd, dw, moss_patches=True)
    # Extra central twisted root buttress & mossy root pockets
    for ry in range(64, 73):
        c.px(38, ry, cd[4])
        c.px(39, ry, wd[3])
        c.px(40, ry, dw[1])
    for mx, my, mc in (
        (28, 72, mos[3]), (29, 72, mos[4]), (34, 73, mos[2]),
        (45, 73, mos[2]), (50, 72, mos[3]), (52, 73, fol[3]),
        (25, 73, yl[3]), (54, 72, fol[4]),
    ):
        c.px(mx, my, mc)

    # Tier 1: Sprawling lower-front & lateral bough clusters
    render_bough_lobe(c, mask, 13, 33, 11.2, 8.2, 0.02, oak_main, "oak", seed=29, alt_ramp=oak_lush)
    render_bough_lobe(c, mask, 66, 35, 11.2, 8.2, -0.22, oak_main, "oak", seed=31, alt_ramp=oak_lush)
    render_bough_lobe(c, mask, 28, 38, 12.0, 7.8, -0.04, oak_main, "oak", seed=37, alt_ramp=oak_lush)
    render_bough_lobe(c, mask, 52, 39, 12.0, 7.8, -0.18, oak_main, "oak", seed=41)

    # Tier 2: Broad billowing mid-canopy lobes
    render_bough_lobe(c, mask, 19, 23, 12.0, 8.5, 0.18, oak_main, "oak", seed=47, alt_ramp=oak_lush)
    render_bough_lobe(c, mask, 60, 25, 11.8, 8.5, -0.06, oak_main, "oak", seed=53, alt_ramp=oak_lush)
    render_bough_lobe(c, mask, 39, 27, 13.5, 8.8, 0.12, oak_main, "oak", seed=59, alt_ramp=oak_lush)

    # Tier 3: Sun-drenched upper-left & central dome lobes
    render_bough_lobe(c, mask, 27, 14, 11.5, 7.8, 0.34, oak_main, "oak", seed=67, alt_ramp=oak_lush)
    render_bough_lobe(c, mask, 50, 15, 11.0, 7.5, 0.14, oak_main, "oak", seed=73, alt_ramp=oak_lush)
    render_bough_lobe(c, mask, 37, 10, 10.2, 6.8, 0.38, oak_main, "oak", seed=83)

    finalize_canopy_outline(c, mask, oak_main, preserve_gaps=False)
    return c


# ---------------------------------------------------------------------------
# 4. wf-w02-flr-ced (3x5 = 48x80, formClass C)
# Tall jagged-bough highland evergreen cedar pine tree with layered serrated needle skirts
# ---------------------------------------------------------------------------
def make_flr_ced() -> Canvas:
    c = Canvas(3, 5)  # 48x80
    fol = R["foliage"]
    tl = R["teal"]
    gn = R["green"]
    mid = R["midori"]
    wd = R["wood"]
    cd = R["cedar"]
    cha = R["cha"]
    dw = R["darkwood"]
    mos = R["moss"]
    soi = R["soil"]

    cedar_main = [fol[0], fol[1], tl[2], fol[3], fol[4], fol[5], gn[5]]
    cedar_spruce = [tl[0], mid[1], tl[2], mid[3], tl[4], mid[5], fol[6]]

    # Contact shadow & fallen needle scatter
    c.shadow_ellipse(25, 74, 15.5, 4.0, soi[0])
    c.shadow_ellipse(24, 73, 11.5, 2.8, dw[0])

    # Reddish-brown highland cedar trunk & flared roots (y=56..73)
    draw_gnarled_trunk(c, 24, 55, 73, 3, 5, cd, cha, dw, moss_patches=True)
    # Inner dark trunk spine visible through jagged bough gaps
    c.rect(22, 14, 25, 57, dw[0])
    c.vline(23, 16, 56, wd[2])

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Skirt Tier 1 (Lowest wide highland boughs, y=50..64 — 5 drooping serrated lobes)
    render_bough_lobe(c, mask, 9, 57, 7.0, 5.4, -0.16, cedar_main, "pine", seed=11, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 39, 58, 7.0, 5.4, -0.34, cedar_main, "pine", seed=17, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 16, 59, 7.8, 5.6, -0.12, cedar_main, "pine", seed=23)
    render_bough_lobe(c, mask, 32, 59, 7.8, 5.6, -0.28, cedar_main, "pine", seed=29, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 24, 60, 8.2, 5.5, -0.20, cedar_main, "pine", seed=31)

    # Skirt Tier 2 (y=39..52 — 4 sweeping needle skirts)
    render_bough_lobe(c, mask, 10, 46, 7.0, 5.4, -0.02, cedar_main, "pine", seed=37, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 38, 47, 7.0, 5.4, -0.24, cedar_main, "pine", seed=41, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 18, 48, 7.6, 5.5, 0.02, cedar_main, "pine", seed=43)
    render_bough_lobe(c, mask, 30, 48, 7.6, 5.5, -0.16, cedar_main, "pine", seed=47)

    # Skirt Tier 3 (y=28..41 — 3 layered whorls)
    render_bough_lobe(c, mask, 12, 35, 6.8, 5.2, 0.10, cedar_main, "pine", seed=53, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 35, 36, 6.8, 5.2, -0.12, cedar_main, "pine", seed=59, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 24, 37, 8.0, 5.6, 0.08, cedar_main, "pine", seed=61)

    # Skirt Tier 4 (y=17..29 — 3 upper highland whorls)
    render_bough_lobe(c, mask, 15, 24, 6.4, 4.8, 0.22, cedar_main, "pine", seed=67, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 32, 25, 6.2, 4.8, 0.00, cedar_main, "pine", seed=71, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 23, 25, 7.2, 5.0, 0.20, cedar_main, "pine", seed=73)

    # Skirt Tier 5 (Upper crown & windswept leader spire, y=2..18)
    render_bough_lobe(c, mask, 19, 15, 5.6, 4.5, 0.30, cedar_main, "pine", seed=79, alt_ramp=cedar_spruce)
    render_bough_lobe(c, mask, 28, 16, 5.4, 4.4, 0.10, cedar_main, "pine", seed=83)
    render_bough_lobe(c, mask, 23, 10, 4.6, 4.2, 0.38, cedar_main, "pine", seed=89)

    # Serrated windswept cedar leader tip (never a geometric cone)
    for px_x, px_y, pc in (
        (22, 2, gn[5]), (22, 3, gn[5]), (23, 3, fol[5]),
        (21, 4, fol[6]), (22, 4, fol[5]), (23, 4, fol[4]), (24, 4, tl[2]),
        (20, 5, fol[5]), (22, 5, fol[4]), (23, 5, fol[3]), (25, 5, fol[2]),
        (21, 6, fol[5]), (23, 6, fol[4]), (24, 6, tl[3]),
    ):
        c.px(px_x, px_y, pc)
        mask[px_y, px_x] = True

    finalize_canopy_outline(c, mask, cedar_main, preserve_gaps=False)

    # Hanging brown cedar cones tucked beneath needle skirts + moss on roots
    for cx_cone, cy_cone in ((14, 29), (30, 30), (13, 40), (27, 42), (16, 52), (33, 53)):
        c.px(cx_cone, cy_cone, cha[5])
        c.px(cx_cone + 1, cy_cone, wd[3])
        c.px(cx_cone, cy_cone + 1, wd[2])
        c.px(cx_cone + 1, cy_cone + 1, dw[1])
    c.px(19, 73, mos[3])
    c.px(29, 73, mos[2])
    return c


# ---------------------------------------------------------------------------
# 5. wf-w02-flr-apl (4x4 = 64x64, formClass C)
# Irregular multi-lobed frontier wild apple tree dotted with bright crimson apples
# ---------------------------------------------------------------------------
def make_flr_apl() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    fol = R["foliage"]
    gn = R["green"]
    mos = R["moss"]
    rd = R["red"]
    yl = R["yellow"]
    pk = R["pink"]
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    soi = R["soil"]

    apple_leaf = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]]
    apple_lush = [gn[0], fol[1], gn[1], gn[2], gn[3], gn[4], mos[5]]

    mask = np.zeros((c.h, c.w), dtype=bool)

    # Back lower boughs
    render_bough_lobe(c, mask, 14, 34, 9.2, 6.8, -0.24, apple_leaf, "oak", seed=13)
    render_bough_lobe(c, mask, 49, 35, 9.2, 6.8, -0.34, apple_leaf, "oak", seed=19)

    # Contact shadow
    c.shadow_ellipse(32, 58, 17.0, 4.0, soi[0])
    c.shadow_ellipse(31, 57, 12.5, 2.8, dw[0])

    # Mossy crooked orchard-wild trunk + Y-fork limbs
    c.line(29, 38, 19, 29, wd[3])
    c.line(30, 39, 20, 30, dw[1])
    c.line(33, 38, 44, 30, wd[2])
    c.line(33, 39, 44, 31, dw[0])
    draw_gnarled_trunk(c, 31, 35, 57, 4, 6, wd, cd, dw, moss_patches=True)
    # Prominent moss patches on wild apple trunk
    for mx, my in ((29, 46), (30, 47), (30, 48), (33, 51), (34, 52), (28, 54)):
        c.px(mx, my, mos[4 if mx <= 30 else 3])

    # Layered irregular multi-lobed wild apple canopy
    render_bough_lobe(c, mask, 13, 27, 9.2, 7.0, 0.04, apple_leaf, "oak", seed=23, alt_ramp=apple_lush)
    render_bough_lobe(c, mask, 50, 28, 9.2, 7.0, -0.20, apple_leaf, "oak", seed=29, alt_ramp=apple_lush)
    render_bough_lobe(c, mask, 25, 32, 10.0, 6.8, -0.04, apple_leaf, "oak", seed=37)
    render_bough_lobe(c, mask, 39, 33, 9.8, 6.8, -0.16, apple_leaf, "oak", seed=41, alt_ramp=apple_lush)

    render_bough_lobe(c, mask, 19, 18, 9.5, 7.0, 0.20, apple_leaf, "oak", seed=47, alt_ramp=apple_lush)
    render_bough_lobe(c, mask, 44, 19, 9.2, 6.8, -0.02, apple_leaf, "oak", seed=53)
    render_bough_lobe(c, mask, 31, 21, 10.5, 7.2, 0.14, apple_leaf, "oak", seed=59, alt_ramp=apple_lush)

    render_bough_lobe(c, mask, 25, 11, 8.8, 6.2, 0.34, apple_leaf, "oak", seed=67, alt_ramp=apple_lush)
    render_bough_lobe(c, mask, 38, 12, 8.4, 6.0, 0.18, apple_leaf, "oak", seed=73)

    finalize_canopy_outline(c, mask, apple_leaf, preserve_gaps=False)

    # Plump glossy crimson wild apples nestled under & across bough clusters + 2 fallen at base
    def draw_apple(ax: int, ay: int, on_ground: bool = False) -> None:
        if not on_ground:
            c.px(ax, ay - 2, fol[0])  # Leaf stem shadow pocket
        c.rect(ax - 1, ay - 1, ax + 1, ay + 1, rd[3])
        c.px(ax - 1, ay - 1, pk[4])
        c.px(ax, ay - 1, rd[4])
        c.px(ax + 1, ay + 1, rd[1])
        c.px(ax, ay + 1, rd[2])
        c.px(ax + 1, ay - 1, rd[2])
        c.px(ax - 1, ay, rd[4])

    apple_coords = [
        (14, 24), (22, 16), (32, 13), (41, 17), (19, 30),
        (29, 25), (38, 26), (48, 26), (12, 33), (26, 35), (43, 34),
    ]
    for ax, ay in apple_coords:
        draw_apple(ax, ay, on_ground=False)

    # Two fallen wild apples beside mossy roots
    draw_apple(21, 58, on_ground=True)
    draw_apple(41, 59, on_ground=True)
    c.outline_silhouette(dw[0], 19, 56, 44, 61)
    return c


# ---------------------------------------------------------------------------
# 6. wf-w02-flr-hol (4x4 = 64x64, formClass C)
# Ancient mossy hollow giant frontier tree trunk glowing warm amber inside doorway
# ---------------------------------------------------------------------------
def make_flr_hol() -> Canvas:
    c = Canvas(4, 4)  # 64x64
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cha = R["cha"]
    cr = R["cream"]
    fol = R["foliage"]
    gn = R["green"]
    mos = R["moss"]
    og = R["orange"]
    yl = R["yellow"]
    rd = R["red"]
    soi = R["soil"]

    # Broad forest floor shadow
    c.shadow_ellipse(32, 58, 23.0, 5.0, soi[0])
    c.shadow_ellipse(32, 57, 18.5, 3.6, dw[0])

    # Giant ancient hollow tree trunk body (x=11..52, y=13..57) with dramatic flared root buttresses
    for y in range(14, 58):
        t = (y - 14) / 43.0
        flare = int(round((max(0.0, t - 0.52) / 0.48) ** 1.7 * 8))
        hw = 14 + int(round(t * 3)) + flare
        x0, x1 = 32 - hw, 32 + hw
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            rel = x - x0
            # Vertical gnarled bark ridges
            ridge = int(3.0 * math.sin((x - 32) * 0.55 + y * 0.08))
            g = (x * 3 + y + ridge) % 6
            if rel <= 1:
                col = dw[1]
            elif rel >= span - 1:
                col = dw[0]
            elif rel < span * 0.24:
                col = cd[4] if g < 3 else wd[4]
            elif rel < span * 0.55:
                col = wd[3] if g in (0, 1, 3) else (cd[3] if g == 2 else dw[2])
            elif rel < span * 0.80:
                col = wd[2] if g % 2 == 0 else dw[2]
            else:
                col = dw[1] if g != 0 else wd[1]
            c.px(x, y, col)

    # Jagged broken ancient crown rim & exposed pale heartwood (y=9..18, 3/4 oval hollow top)
    c.ellipse(32, 15, 14.5, 4.8, cd[4])
    c.ellipse(32, 15, 12.0, 3.6, cr[3])
    c.ellipse(32, 15, 9.5, 2.5, dw[1])
    # Jagged splintered bark teeth rising around broken top rim
    splinters = [(18, 11, 3), (22, 9, 4), (28, 10, 3), (37, 9, 4), (43, 11, 3), (46, 13, 2)]
    for sx, sy_top, sw in splinters:
        c.poly([(sx, 16), (sx + sw, 16), (sx + sw // 2, sy_top)], wd[3 if sx < 34 else 2])
        c.vline(sx, sy_top + 1, 15, cd[4] if sx < 34 else wd[3])

    # Thick velvety moss blankets draped over rim & side bark + hanging ivy vines
    moss_caps = [
        (20, 14, 4, 2.2), (26, 16, 5, 2.0), (39, 15, 4.5, 2.2),
        (17, 32, 3.5, 2.5), (46, 36, 4.0, 2.8), (15, 48, 4.5, 2.5), (49, 50, 4.5, 2.5),
    ]
    for mcx, mcy, mrx, mry in moss_caps:
        c.ellipse(mcx, mcy, mrx, mry, mos[2])
        c.ellipse(mcx - 0.6, mcy - 0.5, mrx * 0.72, mry * 0.72, mos[4])
        c.px(int(mcx - 1), int(mcy - 1), fol[5])

    # Hanging emerald vines trailing down trunk face
    for vx, vy0, vlen in ((21, 17, 11), (24, 18, 8), (41, 17, 13), (44, 18, 9)):
        for dy in range(vlen):
            ox = ((dy // 2) % 2) * (1 if vx < 32 else -1)
            c.px(vx + ox, vy0 + dy, fol[4 if dy < vlen // 2 else 2])
            if dy % 3 == 1:
                c.px(vx + ox + 1, vy0 + dy, gn[4])

    # Clustered living leaf boughs sprouting from upper-left & upper-right limbs
    mask = np.zeros((c.h, c.w), dtype=bool)
    sprout_ramp = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]]
    render_bough_lobe(c, mask, 13, 17, 7.5, 5.6, 0.26, sprout_ramp, "oak", seed=31)
    render_bough_lobe(c, mask, 50, 19, 7.2, 5.4, 0.04, sprout_ramp, "oak", seed=43)
    finalize_canopy_outline(c, mask, sprout_ramp, preserve_gaps=False)

    # Clawed root arches framing front threshold
    c.poly([(11, 52), (5, 58), (12, 59), (18, 55)], wd[3])
    c.line(11, 52, 6, 58, cd[4])
    c.poly([(52, 52), (58, 58), (51, 59), (45, 55)], wd[2])
    c.line(52, 52, 58, 58, dw[1])

    # Arched knot-hole fairy doorway (x=24..40, y=32..56) with carved wooden lip
    c.ellipse(32, 41, 9.5, 9.5, cd[3])
    c.rect(23, 41, 41, 56, cd[3])
    # Inner hollow aperture filled with warm amber-to-gold gradient glow
    c.ellipse(32, 42, 7.5, 8.0, og[1])
    c.rect(25, 42, 39, 56, og[1])
    c.ellipse(32, 44, 6.2, 6.8, og[2])
    c.rect(26, 44, 38, 55, og[2])
    c.ellipse(32, 46, 5.0, 5.5, og[3])
    c.rect(27, 46, 37, 55, og[3])
    c.ellipse(32, 48, 3.8, 4.2, og[4])
    c.rect(29, 48, 35, 54, yl[4])

    # Warm amber light spill onto mossy stone doorstep threshold (y=55..59)
    c.ellipse(32, 57, 8.5, 2.4, og[3])
    c.ellipse(32, 57, 5.5, 1.6, yl[4])

    # Shelf bracket fungi & tiny red fairy mushrooms on side roots
    for fx, fy in ((17, 41), (19, 43), (47, 43)):
        c.hline(fx - 1, fx + 1, fy, cr[5])
        c.hline(fx - 1, fx + 1, fy + 1, og[3])
    c.rect(19, 55, 21, 56, rd[3])
    c.px(20, 55, cr[6])
    c.px(20, 57, cr[4])

    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: bright glowing fairy light core, floating motes & warm doorway highlights
    c.ellipse(32, 49, 2.6, 3.0, yl[5])
    c.rect(31, 49, 33, 52, R["white"][6])
    # Floating golden spirit motes inside & just outside hollow doorway
    for gx, gy, gc in (
        (28, 41, yl[5]), (35, 40, yl[5]), (30, 45, R["white"][6]),
        (35, 46, yl[5]), (26, 51, og[5]), (37, 51, og[5]),
        (32, 57, yl[5]), (30, 57, yl[5]), (34, 57, og[5]),
    ):
        c.px(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 7. wf-w02-flr-shb (2x2 = 32x32, formClass B)
# Clustered irregular multi-lobed wild berry shrub dotted with bright red berries
# ---------------------------------------------------------------------------
def make_flr_shb() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    fol = R["foliage"]
    gn = R["green"]
    mos = R["moss"]
    rd = R["red"]
    pk = R["pink"]
    wd = R["wood"]
    dw = R["darkwood"]
    soi = R["soil"]

    shrub_main = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]]
    shrub_lush = [gn[0], fol[1], gn[1], gn[2], gn[3], gn[4], mos[5]]

    # Contact shadow & woody stems peeking beneath bush
    c.shadow_ellipse(16, 28, 12.0, 3.0, soi[0])
    c.line(13, 27, 10, 22, wd[2])
    c.line(16, 28, 16, 22, dw[1])
    c.line(19, 27, 22, 22, wd[1])

    mask = np.zeros((c.h, c.w), dtype=bool)

    # 5 irregular multi-lobed jagged bramble leaf clusters (never a circle/oval!)
    render_bough_lobe(c, mask, 8, 19, 6.2, 5.2, 0.04, shrub_main, "bramble", seed=11, alt_ramp=shrub_lush, step=2)
    render_bough_lobe(c, mask, 24, 20, 6.2, 5.2, -0.22, shrub_main, "bramble", seed=17, alt_ramp=shrub_lush, step=2)
    render_bough_lobe(c, mask, 16, 21, 7.2, 5.4, -0.10, shrub_main, "bramble", seed=23, step=2)
    render_bough_lobe(c, mask, 12, 12, 6.4, 5.2, 0.28, shrub_main, "bramble", seed=31, alt_ramp=shrub_lush, step=2)
    render_bough_lobe(c, mask, 20, 13, 6.2, 5.0, 0.10, shrub_main, "bramble", seed=41, step=2)

    # Irregular thorny leaf sprigs shooting outward for serrated silhouette
    for sx, sy, sc in (
        (4, 15, fol[5]), (5, 14, fol[6]), (11, 6, fol[6]), (12, 5, gn[5]),
        (21, 7, fol[5]), (27, 15, fol[3]), (28, 16, fol[2]), (6, 24, fol[3]), (25, 25, fol[2]),
    ):
        c.px(sx, sy, sc)
        mask[sy, sx] = True

    finalize_canopy_outline(c, mask, shrub_main, preserve_gaps=False)

    # Clusters of bright crimson wild raspberries/berries nestled across lobes
    berries = [(9, 14), (15, 10), (21, 13), (7, 20), (14, 18), (20, 20), (25, 18), (16, 23)]
    for bx, by in berries:
        c.px(bx, by, rd[4])
        c.px(bx + 1, by, rd[2])
        c.px(bx, by + 1, rd[3])
        c.px(bx + 1, by + 1, rd[1])
        c.px(bx - 1, by, pk[5])
    return c


# ---------------------------------------------------------------------------
# 8. wf-w02-flr-flw (3x2 = 48x32, formClass B)
# Wildflower meadow cluster of sky-blue silent-princess blooms, yellow buttercups & tall blades
# ---------------------------------------------------------------------------
def make_flr_flw() -> Canvas:
    c = Canvas(3, 2)  # 48x32
    fol = R["foliage"]
    gn = R["green"]
    mos = R["moss"]
    bl = R["blue"]
    tl = R["teal"]
    wh = R["white"]
    yl = R["yellow"]
    og = R["orange"]
    soi = R["soil"]

    # Soft ground shadow
    c.shadow_ellipse(24, 27, 19.0, 4.0, soi[0])

    # Layered basal leaf rosettes & sweeping tall meadow grass blades
    mask = np.zeros((c.h, c.w), dtype=bool)
    leaf_ramp = [fol[0], fol[1], fol[2], fol[3], fol[4], fol[5], fol[6]]
    render_bough_lobe(c, mask, 13, 21, 8.2, 5.0, 0.12, leaf_ramp, "birch", seed=17, step=2)
    render_bough_lobe(c, mask, 34, 22, 8.2, 5.0, -0.06, leaf_ramp, "birch", seed=29, step=2)
    render_bough_lobe(c, mask, 24, 20, 9.5, 5.5, 0.08, leaf_ramp, "birch", seed=43, step=2)

    # Arching individual grass blades shooting upward for natural wild meadow silhouette
    blades = [
        (7, 23, -2, 7, fol[5]), (11, 21, -2, 9, gn[4]), (16, 19, -1, 10, fol[5]),
        (21, 18, 1, 10, gn[5]), (26, 18, 2, 10, fol[5]), (31, 20, 2, 9, gn[4]),
        (36, 21, 3, 8, fol[4]), (40, 23, 2, 7, fol[3]), (19, 25, -2, 6, mos[4]), (29, 25, 2, 6, mos[4]),
    ]
    for bx0, by0, bend, blen, bcol in blades:
        for i in range(blen):
            t = i / max(1, blen - 1)
            px_x = bx0 + int(round(bend * (t ** 1.6)))
            px_y = by0 - i
            c.px(px_x, px_y, bcol if i > 2 else fol[2])
            if 0 <= px_x < c.w and 0 <= px_y < c.h:
                mask[px_y, px_x] = True

    finalize_canopy_outline(c, mask, leaf_ramp, preserve_gaps=True)

    # 4 Sky-blue 5-petal Silent-Princess-style star lily blooms
    def draw_blue_lily(fx: int, fy: int) -> None:
        # Stem connection
        c.vline(fx, fy + 2, min(26, fy + 6), gn[3])
        # Outer white-tipped sky-blue star petals
        for dx, dy, pc in (
            (0, -2, wh[6]), (-2, 0, wh[6]), (2, 0, bl[5]),
            (-1, 2, bl[5]), (1, 2, bl[4]),
            (-1, -1, bl[5]), (1, -1, bl[4]), (-1, 1, bl[4]), (1, 1, bl[3]),
            (0, 1, tl[4]), (0, -1, tl[5]), (-1, 0, tl[5]), (1, 0, bl[4]),
        ):
            c.px(fx + dx, fy + dy, pc)
        # Luminous golden-amber stamen center
        c.px(fx, fy, yl[5])

    for lx, ly in ((14, 13), (24, 10), (33, 14), (20, 19)):
        draw_blue_lily(lx, ly)

    # 6 Bright golden highland buttercups scattered across meadow tuft
    buttercups = [(9, 18), (17, 16), (28, 16), (38, 18), (13, 23), (30, 22)]
    for ux, uy in buttercups:
        c.px(ux, uy - 1, yl[5])
        c.px(ux - 1, uy, yl[5])
        c.px(ux + 1, uy, yl[3])
        c.px(ux, uy + 1, yl[4])
        c.px(ux, uy, og[4])
    return c


# ---------------------------------------------------------------------------
# 9. wf-w02-flr-msh (2x2 = 32x32, formClass B)
# Mossy cut oak stump crowned with glowing cyan and red-capped wild frontier mushrooms
# ---------------------------------------------------------------------------
def make_flr_msh() -> Canvas:
    c = Canvas(2, 2)  # 32x32
    wd = R["wood"]
    cd = R["cedar"]
    dw = R["darkwood"]
    cr = R["cream"]
    fw = R["floorwood"]
    mos = R["moss"]
    fol = R["foliage"]
    tl = R["teal"]
    gl = R["glass"]
    rd = R["red"]
    wh = R["white"]
    soi = R["soil"]

    # Contact shadow
    c.shadow_ellipse(16, 28, 12.5, 3.2, soi[0])

    # 3/4 Oak stump bark body (x=6..25, y=13..27) + flaring root claws
    for y in range(13, 28):
        t = (y - 13) / 14.0
        flare = int(round((max(0.0, t - 0.55) / 0.45) ** 1.6 * 4))
        x0, x1 = 7 - flare, 24 + flare
        span = max(1, x1 - x0)
        for x in range(x0, x1 + 1):
            rel = x - x0
            g = (x * 3 + y) % 5
            if rel == 0 or rel == span:
                col = dw[1]
            elif rel < span * 0.28:
                col = cd[4] if g < 2 else wd[4]
            elif rel < span * 0.65:
                col = wd[3] if g % 2 == 0 else dw[2]
            else:
                col = wd[2] if g == 0 else dw[1]
            c.px(x, y, col)

    # Cut heartwood top plane in 3/4 perspective (cx=15.5, cy=13, rx=9, ry=3.6) with growth rings
    c.ellipse(15.5, 13, 9.2, 3.6, wd[3])
    c.ellipse(15.5, 13, 8.0, 3.0, cr[4])
    c.ellipse(15.5, 13, 5.8, 2.1, fw[4])
    c.ellipse(15.5, 13, 4.2, 1.5, cr[5])
    c.ellipse(15.5, 13, 2.0, 0.8, cd[3])

    # Lush emerald moss cushions draped over stump edge & roots
    for mcx, mcy, mrx, mry in ((9, 15, 3.2, 2.0), (22, 16, 3.0, 1.8), (11, 26, 3.5, 1.6), (23, 26, 3.2, 1.5)):
        c.ellipse(mcx, mcy, mrx, mry, mos[2])
        c.ellipse(mcx - 0.5, mcy - 0.5, mrx * 0.65, mry * 0.65, mos[4])
        c.px(int(mcx - 1), int(mcy - 1), fol[5])

    # Mushroom helper (drawn before outline, then glowing highlights added AFTER outline)
    def draw_shroom(mx: int, my_base: int, sh_h: int, cap_rx: int, cap_ry: int, ramp: list[RGBA], spotted: bool) -> None:
        # Stalk
        c.rect(mx - 1, my_base - sh_h, mx + 1, my_base, cr[4])
        c.vline(mx - 1, my_base - sh_h, my_base, cr[5])
        c.vline(mx + 1, my_base - sh_h, my_base, cr[2])
        # Underside gills
        cy_cap = my_base - sh_h
        c.ellipse(mx, cy_cap + 1, cap_rx, max(1.0, cap_ry * 0.5), ramp[1])
        # Domed cap
        for dy in range(-cap_ry, 1):
            w_row = int(round(cap_rx * math.sqrt(max(0.0, 1.0 - (dy / max(1.0, cap_ry + 0.3)) ** 2))))
            for dx in range(-w_row, w_row + 1):
                shade = 4 if (dx < 0 and dy < 0) else (3 if dx <= 1 else 2)
                c.px(mx + dx, cy_cap + dy, ramp[shade])
        if spotted:
            c.px(mx - cap_rx // 2, cy_cap - cap_ry // 2, cr[6])
            c.px(mx + max(1, cap_rx // 2), cy_cap - 1, cr[5])

    # Tall glowing cyan mushroom & companion cyan shroom on left/center of stump crown
    draw_shroom(12, 12, 4, 4, 3, tl, spotted=False)
    draw_shroom(8, 14, 2, 2, 2, tl, spotted=False)
    # Spotted crimson Hylian mushroom on right of stump crown + mini cyan shroom by front root
    draw_shroom(19, 13, 3, 3, 3, rd, spotted=True)
    draw_shroom(24, 26, 2, 2, 2, tl, spotted=False)

    c.outline_silhouette(dw[0])

    # AFTER outline_silhouette: bright bioluminescent cyan & white glow on cyan mushroom caps/gills & motes
    glow_pixels = [
        (11, 6, wh[6]), (12, 6, tl[5]), (10, 7, tl[5]), (11, 7, gl[6]), (13, 7, tl[4]),
        (11, 8, gl[5]), (12, 9, tl[5]),  # glowing gill rim
        (7, 11, wh[6]), (8, 11, tl[5]), (8, 12, gl[5]),
        (23, 23, wh[6]), (24, 23, tl[5]), (24, 24, gl[5]),
        # Floating cyan spore motes
        (6, 8, tl[5]), (15, 4, gl[6]), (26, 20, tl[5]),
        # Specular highlight on red mushroom cap
        (18, 8, rd[5]),
    ]
    for gx, gy, gc in glow_pixels:
        c.px(gx, gy, gc)
    return c


# ---------------------------------------------------------------------------
# 10. wf-w02-flr-lvf (3x2 = 48x32, formClass B, decal: true)
# Flat wind-swept scatter of crimson, amber, and golden fallen autumn leaves on grass
# ---------------------------------------------------------------------------
def make_flr_lvf() -> Canvas:
    c = Canvas(3, 2)  # 48x32 (flat walkable decal: NO vertical trunk, NO block shadow, NO harsh outer box)
    mp = R["maple"]
    rd = R["red"]
    og = R["orange"]
    yl = R["yellow"]
    rt = R["rooftile"]
    lw = R["lawn"]
    fol = R["foliage"]
    cha = R["cha"]

    def stamp_fallen_leaf(lx: int, ly: int, ramp: list[RGBA], kind: int) -> None:
        """Stamp an individual crisp 4-5px serrated maple or diamond birch leaf lying flat on ground."""
        if kind % 3 == 0:
            # 5-point flat maple leaf with warm dark underside edge
            c.px(lx, ly + 1, ramp[1])
            c.px(lx + 1, ly + 1, ramp[1])
            c.px(lx - 1, ly, ramp[3])
            c.px(lx, ly, ramp[4])
            c.px(lx + 1, ly, ramp[3])
            c.px(lx + 2, ly, ramp[2])
            c.px(lx - 1, ly - 1, ramp[5])
            c.px(lx + 1, ly - 1, ramp[4])
            c.px(lx, ly - 2, ramp[5])
        elif kind % 3 == 1:
            # Tilted autumn oak/birch leaf
            c.px(lx, ly + 1, ramp[1])
            c.px(lx - 1, ly, ramp[4])
            c.px(lx, ly, ramp[4])
            c.px(lx + 1, ly, ramp[2])
            c.px(lx, ly - 1, ramp[5])
            c.px(lx + 1, ly - 1, ramp[3])
        else:
            # Small curled golden/crimson leaf petal
            c.px(lx, ly, ramp[4])
            c.px(lx + 1, ly, ramp[2])
            c.px(lx - 1, ly - 1, ramp[5])
            c.px(lx, ly + 1, cha[2])

    # Low-profile meadow grass tufts peeking around leaf drift
    grass_tufts = [(11, 17), (19, 12), (27, 21), (35, 14), (22, 24), (39, 20)]
    for gx, gy in grass_tufts:
        c.px(gx, gy, lw[2])
        c.px(gx - 1, gy - 1, lw[4])
        c.px(gx + 1, gy - 1, fol[4])
        c.px(gx, gy - 1, lw[3])

    # Wind-swept S-curve drift of overlapping crimson, burnt-amber, and golden leaves across 48x32
    leaves = [
        # Main central-left autumn drift
        (9, 19, mp, 0), (13, 16, rd, 1), (15, 20, og, 0), (18, 17, yl, 1),
        (12, 22, rt, 2), (21, 15, rd, 0), (24, 18, og, 0), (22, 21, mp, 1),
        (26, 15, yl, 0), (29, 18, rd, 1), (31, 14, og, 2), (28, 22, yl, 1),
        # Right wind-blown tail scatter
        (34, 17, mp, 0), (37, 15, yl, 1), (36, 20, rd, 2), (40, 17, og, 1),
        # Outlier wind-tossed single leaves (breaks any rectangular feeling!)
        (6, 14, yl, 2), (8, 25, rd, 1), (17, 10, og, 2), (25, 10, mp, 2),
        (33, 9, yl, 1), (42, 12, rd, 2), (41, 24, yl, 2), (16, 26, yl, 1), (32, 25, og, 2),
    ]
    for lx, ly, lramp, lkind in leaves:
        stamp_fallen_leaf(lx, ly, lramp, lkind)

    # Tiny fallen twig nestled in the drift
    c.line(19, 20, 24, 19, cha[3])
    c.px(21, 19, cha[5])
    return c


ITEMS: list[tuple[str, int, int, str, Callable[[], Canvas]]] = [
    ("wf-w02-flr-red", 4, 4, "Class C", make_flr_red),
    ("wf-w02-flr-gld", 4, 4, "Class C", make_flr_gld),
    ("wf-w02-flr-oak", 5, 5, "Class C", make_flr_oak),
    ("wf-w02-flr-ced", 3, 5, "Class C", make_flr_ced),
    ("wf-w02-flr-apl", 4, 4, "Class C", make_flr_apl),
    ("wf-w02-flr-hol", 4, 4, "Class C", make_flr_hol),
    ("wf-w02-flr-shb", 2, 2, "Class B", make_flr_shb),
    ("wf-w02-flr-flw", 3, 2, "Class B", make_flr_flw),
    ("wf-w02-flr-msh", 2, 2, "Class B", make_flr_msh),
    ("wf-w02-flr-lvf", 3, 2, "Class B (decal)", make_flr_lvf),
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
    """Render 5x2 4x nearest-neighbor + strictly non-overlapping 1x inset QA sheet to preview_4x.png."""
    cols, rows = 5, 2
    cell_w, cell_h = 368, 456
    hdr_h = 38
    sheet = Image.new("RGBA", (cols * cell_w, hdr_h + rows * cell_h), (24, 20, 28, 255))
    draw = ImageDraw.Draw(sheet)
    draw.text(
        (14, 11),
        "WF02 Ancient Shrine, Flora & Highland - Batch wf02_b03 Wild Trees & Flora (4x QA | fable-city.json)",
        fill=(244, 236, 220, 255),
    )

    for idx, (item_id, wt, ht, fcls, png_path) in enumerate(generated):
        col = idx % cols
        row = idx // cols
        x0 = col * cell_w
        y0 = hdr_h + row * cell_h
        draw.rectangle(
            [x0 + 4, y0 + 4, x0 + cell_w - 5, y0 + cell_h - 5],
            fill=(36, 31, 42, 255),
            outline=(86, 74, 92, 255),
        )

        sp = Image.open(png_path).convert("RGBA")
        sw, sh = sp.size
        sp4 = sp.resize((sw * 4, sh * 4), Image.NEAREST)

        stage_top = y0 + 12
        stage_zone_h = 332
        stage_x = x0 + (cell_w - sp4.width) // 2
        stage_y = stage_top + (stage_zone_h - sp4.height) // 2

        chk = Image.new("RGBA", (sp4.width, sp4.height), (52, 46, 58, 255))
        cdraw = ImageDraw.Draw(chk)
        for ty in range(0, sp4.height, 16):
            for tx in range(0, sp4.width, 16):
                if ((tx // 16) + (ty // 16)) % 2 == 1:
                    cdraw.rectangle(
                        [tx, ty, min(sp4.width - 1, tx + 15), min(sp4.height - 1, ty + 15)],
                        fill=(62, 55, 68, 255),
                    )
        for gx in range(0, sp4.width, 64):
            cdraw.line([(gx, 0), (gx, sp4.height - 1)], fill=(82, 72, 90, 255))
        for gy in range(0, sp4.height, 64):
            cdraw.line([(0, gy), (sp4.width - 1, gy)], fill=(82, 72, 90, 255))

        sheet.alpha_composite(chk, (stage_x, stage_y))
        box4 = (stage_x - 1, stage_y - 1, stage_x + sp4.width, stage_y + sp4.height)
        draw.rectangle(list(box4), outline=(116, 102, 122, 255))
        sheet.alpha_composite(sp4, (stage_x, stage_y))

        ix = x0 + cell_w - sw - 14
        iy = y0 + cell_h - sh - 12
        box1 = (ix - 3, iy - 3, ix + sw + 2, iy + sh + 2)
        overlap_x = not (box1[2] < box4[0] or box1[0] > box4[2])
        overlap_y = not (box1[3] < box4[1] or box1[1] > box4[3])
        if overlap_x and overlap_y:
            raise ValueError(f"{item_id}: 1x inset overlaps 4x box ({box1} vs {box4})")

        draw.rectangle(list(box1), fill=(48, 42, 54, 255), outline=(122, 106, 126, 255))
        sheet.alpha_composite(sp, (ix, iy))

        short_id = item_id.replace("wf-w02-", "")
        draw.text((x0 + 12, y0 + cell_h - 48), f"{idx + 1}. {short_id}", fill=(244, 236, 222, 255))
        draw.text((x0 + 12, y0 + cell_h - 28), f"{wt}x{ht} ({sw}x{sh}px) | {fcls}", fill=(186, 172, 178, 255))

    sheet.save(PREVIEW_PATH)


def main() -> None:
    PIECES_DIR.mkdir(parents=True, exist_ok=True)
    allowed_rgbs = load_palette(PALETTE_PATH)
    generated: list[tuple[str, int, int, str, Path]] = []

    for item_id, wt, ht, fcls, fn in ITEMS:
        canvas = fn()
        if (canvas.w, canvas.h) != (wt * 16, ht * 16):
            raise ValueError(f"{item_id}: wrong pixel size {(canvas.w, canvas.h)} != {(wt * 16, ht * 16)}")
        verify_buffer_strict(item_id, canvas.buf, allowed_rgbs)
        out_path = PIECES_DIR / f"{item_id}.png"
        canvas.save(out_path)
        rep = verify_sprite(out_path, allowed_rgbs, forbid_pure_black=True)
        if not rep.ok:
            raise ValueError(f"{item_id}: objectgen_v2 verify_sprite failed: {rep.errors}")
        generated.append((item_id, wt, ht, fcls, out_path))
        print(
            f"PASS {out_path.name} ({rep.width}x{rep.height}, {rep.unique_colors} colors, "
            f"pv={rep.palette_violations}, av={rep.alpha_violations}, blk={rep.pure_black_pixels})"
        )

    verify_against_catalog("wf02_b03", generated)
    build_preview_4x(generated)
    if not PREVIEW_PATH.exists():
        raise ValueError(f"Missing preview {PREVIEW_PATH}")
    print(f"Wrote {PREVIEW_PATH}")


if __name__ == "__main__":
    main()
