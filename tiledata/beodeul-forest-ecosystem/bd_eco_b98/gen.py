#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem variant micro-batch bd_eco_b98 (6 sprites).

Siblings (-v2 & -v3) for:
  - bd-eco-tree-dead-mossy   (base: bd_eco_b04/pieces/bd-eco-tree-dead-mossy.png)
  - bd-eco-tree-burl-ancient (base: bd_eco_b04/pieces/bd-eco-tree-burl-ancient.png)
  - bd-eco-tree-birch-single (base: bd_eco_b35/pieces/bd-eco-tree-birch-single.png)

Craft rules:
  - OPRN v5 + Derek Yu v3.1 jagged stepped 2-5px Keyaki leaf-tuft shelves.
  - Strict 45-deg top-left sunlight (open sunlit top-left crowns, zero dark top-left outline).
  - Zero horizontal mirroring, zero smooth blob()/ellipse lollipop domes, zero #000000,
    zero semi-transparent alpha, zero 1px salt-and-pepper noise.
  - Exact 16x16 transparent cell-mask enforcement against basePng (`fitsWhereBaseFits`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_DIR / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_DIR / "bd_eco_b98/pieces"


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Draw a chunky 2-8px stepped pixel tuft pad with corner notches (zero radial rings)."""
    tone = max(0, min(c.ramp_len(mat) - 1, t))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, tone)


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px corner-nipped stepped leaf/moss cluster (zero 1px noise)."""
    x0, y0 = cx - w // 2, cy - h // 2
    tone = max(0, min(mc.ramp_len(mat) - 1, t))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, tone)


def wood_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    seed: int = 0,
    heartwood: bool = False,
) -> None:
    """Draw a chunky >=2-15px 3D furrowed oak/deadwood trunk, bough, spire, or root buttress."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        dx_seg, dy_seg = x1 - x0, y1 - y0
        steps = max(1, int(math.ceil(max(abs(dx_seg), abs(dy_seg)) * 1.7)))
        horiz = abs(dx_seg) > abs(dy_seg) * 1.22

        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy = x0 + dx_seg * u, y0 + dy_seg * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            if horiz:
                y_start, px = int(round(cy)) - half, int(round(cx))
                for k in range(w):
                    py = y_start + k
                    t = 3 if (k == 0 and (w >= 3 and ((px // 3 + seed) % 3 != 2))) else (
                        0 if k == w - 1 else (2 if (k <= 1 and w >= 3) else 1)
                    )
                    c.P(px, py, mat, t)
                    c.P(px + 1, py, mat, t)
            else:
                x_start, py = int(round(cx)) - half, int(round(cy))
                for k in range(w):
                    px = x_start + k
                    rel = k / float(max(1, w - 1))
                    plate = ((py + k * 2 + seed) // 3) % 4
                    if k == 0:
                        t = 3 if (w >= 3 and plate != 3) else 2
                    elif k == w - 1:
                        t = 0
                    elif rel < 0.42:
                        t = 3 if (w >= 6 and plate == 0) else 2
                    elif rel < 0.72:
                        t = 0 if (w >= 6 and k == (w // 2) and ((py + seed) // 3) % 2 == 0) else 1
                    else:
                        t = 1 if (plate == 1 and k < w - 2) else 0
                    if heartwood and k == 1 and w >= 5 and ((py // 4 + seed) % 2 == 0):
                        c.P(px, py, "oak_bark", 3)
                    else:
                        c.P(px, py, mat, t)


def moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, beard: int = 0, bright: bool = True) -> None:
    """Sculpt a plush 3/4 moss cushion (`oak_foliage`) with ~40% sunlit top plane and optional beard."""
    pad(c, x + 1, y + h - 2, max(3, w - 1), 2, "oak_foliage", 0, notch=12)
    pad(c, x, y + 1, w, max(2, h - 1), "oak_foliage", 1, notch=15)
    pad(c, x, y, max(3, w - 1), max(2, h - 1), "oak_foliage", 2, notch=15)
    pad(c, x, y, max(3, w - 2), max(2, h - 2), "oak_foliage", 3, notch=7)
    top_w, top_h = max(2, (w * 3) // 5), max(2, (h + 1) // 2)
    pad(c, x + 1, y, top_w, top_h, "oak_foliage", 4, notch=3)
    if bright and w >= 5:
        c.R(x + 1, y, max(2, top_w - 2), min(2, top_h), "oak_foliage", 5)
    if beard > 0 and w >= 5:
        c.R(x + 1, y + h - 1, 2, beard, "oak_foliage", 2)
        c.VL(x + 2, y + h - 1, beard, "oak_foliage", 1)
        if w >= 8:
            c.R(x + w - 4, y + h - 1, 2, max(2, beard - 1), "oak_foliage", 1)


def shelf_fungus(c: MaterialCanvas, x: int, y: int, w: int, h: int = 3) -> None:
    """Sculpt a 3/4 amber shelf mushroom (`fungi_berry` stops 1,2,4,5) with cream-ochre top & rust pore rim."""
    w, h = max(5, w), max(3, h)
    c.R(x + 1, y + h, max(2, w - 2), 1, "oak_bark", 0)
    pad(c, x, y + 1, w, h - 1, "fungi_berry", 1, notch=15)
    pad(c, x, y + 1, w - 1, h - 1, "fungi_berry", 2, notch=15)
    pad(c, x, y, max(3, w - 1), max(2, h - 1), "fungi_berry", 4, notch=2)
    c.R(x + 1, y, max(2, (w + 1) // 2), 1, "fungi_berry", 5)
    c.P(x, y + 1, "fungi_berry", 5)


def forest_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, moss_cap: bool = True) -> None:
    """Sculpt a faceted 3/4 root-nestled forest stone (`slate_stone` stops 0,2,3,4,5) matching base dead-mossy."""
    pad(c, x + 1, y + h - 3, max(4, w - 2), 3, "slate_stone", 0, notch=12)
    pad(c, x, y + 2, w, max(3, h - 3), "slate_stone", 2, notch=15)
    pad(c, x, y + 1, max(4, w - 2), max(3, h - 4), "slate_stone", 3, notch=7)
    top_w, top_h = max(4, (w * 3) // 5), max(2, h // 3)
    pad(c, x + 1, y, top_w, top_h + 1, "slate_stone", 4, notch=3)
    c.R(x + 2, y, max(2, top_w - 2), max(2, top_h), "slate_stone", 5)
    if moss_cap and w >= 8:
        pad(c, x + 1, y, max(4, w // 3 + 1), 2, "oak_foliage", 3, notch=2)
        c.R(x + 1, y, max(2, w // 4), 1, "oak_foliage", 4)


def burl_knot(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, sun_left: bool = True) -> None:
    """Sculpt an organic rounded 3D bulbous burl nodule swelling out of the ancient trunk."""
    for dy in range(-ry, ry + 1):
        for dx in range(-rx, rx + 1):
            d = (dx / float(max(1, rx))) ** 2 + (dy / float(max(1, ry))) ** 2
            if d > 1.05:
                continue
            if dy == ry or (dx == rx and not sun_left) or (d > 0.78 and dy > 0):
                t = 0
            elif (sun_left and dx <= 0 and dy <= 0 and d < 0.58) or (not sun_left and dx < 0 and dy <= 0 and d < 0.45):
                t = 3
            elif dy <= 0 or (sun_left and dx < rx // 2):
                t = 2
            else:
                t = 1
            if 0.22 <= d <= 0.44 and dy >= 0 and abs(dx) <= max(1, rx - 2):
                t = max(0, t - 1)
            c.P(cx + dx, cy + dy, "oak_bark", t)


def oak_shelf_lobe(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    h: int,
    *,
    mat: str = "oak_foliage",
    bright_crown: bool = True,
    deep_base: bool = True,
    variant: int = 0,
) -> None:
    """Sculpt one layered 3/4 broadleaf shelf from stepped 2-5px Keyaki leaf tufts (45-deg top-left lit)."""
    if deep_base:
        pad(c, x + w // 4, y + h - 3, max(3, w - w // 4 - 2), 3, mat, 0, notch=12)
        pad(c, x + w - 4, y + h // 3, 4, max(3, h - h // 3 - 1), mat, 0, notch=10)
    pad(c, x + 2, y + h - 4, max(4, w - 4), 3, mat, 1, notch=15)
    pad(c, x + w - 5, y + 2, 4, max(3, h - 4), mat, 1, notch=10)

    pad(c, x + 1, y + h // 2, max(4, w - 3), max(3, h // 2 - 1), mat, 2, notch=15)
    pad(c, x + w // 2, y + 1, max(3, w // 2 - 1), max(3, h - 3), mat, 2, notch=11)

    pad(c, x + 1, y + 1, max(4, w - 3), max(3, h - 4), mat, 3, notch=15)
    pad(c, x, y + 2 + (variant % 2), 3, max(2, h // 2 - 1), mat, 3, notch=5)
    pad(c, x + 3 + (variant % 3), y + h - 3, max(3, w // 3), 2, mat, 2, notch=12)
    if w >= 10:
        pad(c, x + w // 2 + 1, y + h // 2 + (variant % 2), 3, 2, mat, 1, notch=0)
        pad(c, x + w // 3, y + h // 2, 3, 2, mat, 2, notch=0)

    tw, th = max(3, (w * 3) // 5), max(2, (h * 3) // 5)
    pad(c, x + 2, y, max(3, tw - 1), max(2, th - 1), mat, 4, notch=3)
    pad(c, x, y + 1, max(3, tw - 1), max(2, th - 1), mat, 4, notch=5)
    if w >= 9:
        pad(c, x + tw, y + 2 + (variant % 2), max(2, w - tw - 3), 2, mat, 4, notch=0)

    if bright_crown:
        cw = max(2, min(6, w // 3 + 1))
        pad(c, x + 2, y, cw, 2, mat, 5, notch=1)
        if w >= 9 and h >= 7:
            pad(c, x + 1, y + 2, max(2, cw - 1), 2, mat, 5, notch=0)
        if w >= 12:
            pad(c, x + 2 + cw + 1, y + 1, 3, 2, mat, 5, notch=0)


def draw_birch_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a 3D 45-deg top-left lit silver birch cylinder using birch_cream (7 stops, 0..6)."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.6), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.62)), int(math.ceil(cy + rad * 0.62))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.85, rad)) ** 2 + ((py - cy) / max(0.75, rad * 0.68)) ** 2 > 1.06:
                        continue
                    rel = (px - ix0) / span
                    band = ((py // 3) + (px // 2)) % 3
                    if rel < 0.24:
                        tone = 6 + lit_bias
                    elif rel < 0.48:
                        tone = (6 if band == 0 else 5) + lit_bias
                    elif rel < 0.70:
                        tone = 4 + lit_bias
                    elif rel < 0.86:
                        tone = 2 + min(0, lit_bias)
                    else:
                        tone = (0 if dark_right else 1) + min(0, lit_bias)
                    mc.P(px, py, "birch_cream", max(0, min(6, tone)))


def _contiguous_birch_runs(mc: MaterialCanvas, y: int) -> list[tuple[int, int]]:
    runs: list[tuple[int, int]] = []
    start: int | None = None
    for x in range(mc.w):
        is_b = (mc.get(x, y) or ("", 0))[0] == "birch_cream"
        if is_b and start is None:
            start = x
        elif not is_b and start is not None:
            runs.append((start, x - 1))
            start = None
    if start is not None:
        runs.append((start, mc.w - 1))
    return runs


def add_birch_lenticels_and_collar(
    mc: MaterialCanvas,
    lenticel_rows: list[tuple[int, int, int, int]],
    base_y0: int,
    base_y1: int,
) -> None:
    """Stamp 2-4px horizontal dark bark lenticel bands & rough fissured base collar per trunk run."""
    for y in range(base_y0, base_y1 + 1):
        for x_min, x_max in _contiguous_birch_runs(mc, y):
            if x_max - x_min + 1 < 3:
                continue
            span = max(1, x_max - x_min)
            depth_v = (y - base_y0) / max(1.0, float(base_y1 - base_y0))
            for x in range(x_min, x_max + 1):
                rel = (x - x_min) / span
                fissure = ((x - x_min + (y % 2)) % 4) in (1, 2)
                if depth_v > 0.52 and (rel > 0.66 or (fissure and 0.24 <= rel <= 0.66)):
                    mc.P(x, y, "oak_bark", 0 if rel > 0.72 else 1)
                elif depth_v > 0.16 and (rel > 0.74 or (fissure and 0.34 <= rel <= 0.62)):
                    mc.P(x, y, "birch_cream", 0 if rel > 0.70 else 1)

    for y, run_idx, x_bias, width_pref in lenticel_rows:
        runs = [r for r in _contiguous_birch_runs(mc, y) if r[1] - r[0] + 1 >= 3]
        if not runs or run_idx >= len(runs):
            continue
        x_min, x_max = runs[run_idx]
        avail = x_max - x_min + 1
        lw = min(width_pref, max(2, avail - 1))
        start = (
            x_min
            if x_bias < 0
            else (max(x_min + 1, x_max - lw + 1) if x_bias > 0 else x_min + (avail - lw) // 2)
        )
        for dx in range(lw):
            px = start + dx
            rel = (px - x_min) / max(1.0, float(x_max - x_min))
            mc.P(px, y, "birch_cream", 0 if (rel >= 0.45 or dx == lw - 1) else 1)


def sculpt_foliage_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    mat: str,
    seed: int,
    tone_shift: int = 0,
    crevice_top: bool = False,
    sun_crown: bool = True,
) -> None:
    """Sculpt a 3D stepped leaf-tuft birch canopy lobe from overlapping jagged 2-5px tuft shelves."""
    hi = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 3),
        (-1, 0, rx * 2 - 3, ry * 2 - 1),
        (-rx // 2 + 1, -ry // 2 + 1, max(4, rx), max(3, ry)),
        (rx // 2 - 1, -ry // 2 + 1, max(4, rx - 1), max(3, ry)),
        (-rx // 2 + 1, ry // 2 - 1, max(4, rx), max(3, ry - 1)),
        (rx // 2 - 1, ry // 2 - 1, max(4, rx), max(3, ry - 1)),
        (-rx + 2, 0, 5, max(3, ry - 1)),
        (rx - 2, 1, 5, max(3, ry - 1)),
        (-1, -ry + 2, max(4, rx), 4),
        (1, ry - 2, max(4, rx - 1), 4),
    ]
    lobe_pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 5) % 3) - 1 if idx >= 2 else 0
        bx, by = cx + ox + jx - bw // 2, cy + oy - bh // 2
        for dy in range(max(3, bh)):
            for dx in range(max(4, bw)):
                if (dy == 0 or dy == bh - 1) and (dx == 0 or dx == bw - 1):
                    continue
                if bw >= 7 and (dy == 0 or dy == bh - 1) and (dx == 1 or dx == bw - 2):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < mc.w - 1 and 1 <= py < mc.h - 1:
                    lobe_pts.add((px, py))
    if not lobe_pts:
        return

    if crevice_top:
        for (px, py) in lobe_pts:
            if (px, py - 1) not in lobe_pts and mc.on(px, py - 1):
                g = mc.get(px, py - 1)
                if g and g[0] == mat:
                    mc.P(px, py - 1, g[0], max(1, g[1] - (1 if g[1] >= hi - 1 else 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] == mat:
                    mc.P(px - 1, py, g[0], max(1, g[1] - 1))

    for (px, py) in lobe_pts:
        nx = ((px // 3) * 3 + 1 - cx) / max(1.0, float(rx))
        ny = ((py // 2) * 2 + 1 - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 2)) % 3
        score = -0.58 * nx - 0.80 * ny + (jag - 1) * 0.16
        t = (
            (hi if sun_crown else hi - 1)
            if score > 0.54
            else (
                hi - 1
                if score > 0.18
                else (max(2, hi - 2) if score > -0.18 else (max(1, hi - 3) if score > -0.54 else 1))
            )
        )
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 13, scale=3, amt=0.26)
        tone = max(1, min(hi, ct))

        is_bot, is_rt = (px, py + 1) not in lobe_pts, (px + 1, py) not in lobe_pts
        is_top, is_lf = (px, py - 1) not in lobe_pts, (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.28) or (is_rt and nx > 0.36 and ny > -0.05):
            tone = 0 if (ny > 0.60 or (nx > 0.60 and ny > 0.22)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))
        mc.P(px, py, mat, tone)

    peak_t = hi if sun_crown else hi - 1
    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 5, 3, min(hi, peak_t + tone_shift)),
        (0, -ry // 2 + 1, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 + 1, 0, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (2, -1, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (-1, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 1, 2, 4, 2, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            paint_tuft(mc, tx, ty, tw, th, mat, tt, shape=seed + idx)
            if 2 <= tt <= hi - 1 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)


def fill_tiny_pinholes(mc: MaterialCanvas, max_y: int) -> None:
    """Close accidental 1px interior canopy pinholes."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, max_y)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                opaque = [
                    g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None
                ]
                if len(opaque) >= 3:
                    best = max(set(opaque), key=opaque.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)


def clean_single_speckles(c: MaterialCanvas) -> None:
    """Eliminate any accidental 1px isolated alpha pixel or 1px single-tone confetti island."""
    for _ in range(2):
        for y in range(c.h):
            for x in range(c.w):
                if c.on(x, y) and not any(c.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    c.P(x, y, None)

        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                orth = [
                    g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None
                ]
                if cur not in orth and len(orth) >= 3:
                    best = max(set(orth), key=orth.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, mat, t)


def save_with_base_cell_mask(mc: MaterialCanvas, out_path: Path, base_png_path: Path) -> None:
    """Clear every 16x16 cell where basePng is 100% transparent so fitsWhereBaseFits passes 100%."""
    base_im = Image.open(base_png_path).convert("RGBA")
    if (mc.w, mc.h) != base_im.size:
        raise ValueError(f"Canvas size {(mc.w, mc.h)} != basePng size {base_im.size}")

    gw, gh = mc.w // 16, mc.h // 16
    empty_cells: list[tuple[int, int]] = []
    occupied_cells: list[tuple[int, int]] = []
    for ry in range(gh):
        for rx in range(gw):
            box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
            a_max = base_im.crop(box).getchannel("A").getextrema()[1]
            if a_max == 0:
                empty_cells.append((rx, ry))
                for py in range(ry * 16, (ry + 1) * 16):
                    for px in range(rx * 16, (rx + 1) * 16):
                        mc.P(px, py, None)
            else:
                occupied_cells.append((rx, ry))

    clean_single_speckles(mc)
    out_im = mc.to_image()
    for rx, ry in empty_cells:
        out_im.paste((0, 0, 0, 0), (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16))

    # Self-verify exact cell-mask compliance before writing
    for rx, ry in empty_cells:
        box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
        assert out_im.crop(box).getchannel("A").getextrema()[1] == 0, f"Cell {(rx, ry)} leaked pixels in {out_path.name}"
    for rx, ry in occupied_cells:
        box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
        assert out_im.crop(box).getchannel("A").getextrema()[1] > 0, f"Cell {(rx, ry)} empty in {out_path.name}"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_im.save(out_path)


# ─────────────────────────────────────────────────────────────────────────────
# 1. bd-eco-tree-dead-mossy (-v2 & -v3)
# ─────────────────────────────────────────────────────────────────────────────

def build_dead_mossy_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Opposite rightward-leaning twin-spire deadwood snag + left root boulder + left-flank conks."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Wide counter-balanced roots arching over a mossy boulder on the left-center
    c.R(15, 53, 18, 4, "oak_bark", 0)
    wood_limb(c, [(19, 46, 7), (12, 52, 5), (6, 57, 4)], seed=5)
    wood_limb(c, [(28, 47, 7), (35, 52, 5), (42, 57, 4)], seed=9)
    wood_limb(c, [(21, 50, 5), (22, 56, 4), (23, 58, 4)], seed=13)
    wood_limb(c, [(27, 49, 5), (31, 55, 4), (33, 58, 4)], seed=17)

    # 2. Rightward-sweeping furrowed deadwood trunk & asymmetric twin upper-right spire + broken left limb
    wood_limb(
        c,
        [(22, 54, 13), (22, 44, 12), (24, 34, 11), (26, 24, 9), (29, 14, 7), (32, 4, 3)],
        seed=21,
        heartwood=True,
    )
    # Secondary jagged spire tine on upper-right
    wood_limb(c, [(28, 17, 5), (34, 12, 4), (38, 7, 3)], seed=25, heartwood=True)
    # Heavy broken dead limb reaching upper-left with dark hollow knot at snapped tip
    wood_limb(c, [(22, 28, 6), (15, 22, 5), (8, 16, 5), (5, 13, 4)], seed=29, heartwood=True)
    pad(c, 5, 13, 3, 3, "oak_foliage", 0, notch=0)
    # Lower-right snapped stub bough
    wood_limb(c, [(28, 34, 5), (35, 30, 4), (42, 27, 3)], seed=33)

    # 3. Dark 3/4 basal-mid hollow cavity & root-nestled mossy forest boulder shifted left-center
    pad(c, 22, 40, 6, 8, "oak_foliage", 0, notch=3)
    c.R(21, 41, 2, 6, "oak_bark", 2)
    forest_boulder(c, 10, 48, 13, 10, moss_cap=True)

    # 4. Lush 3/4 moss cushions perched in upper-right spire fork, left broken limb, and right root flare
    moss_cushion(c, 26, 15, 8, 5, beard=2, bright=True)
    moss_cushion(c, 11, 18, 8, 5, beard=2, bright=True)
    moss_cushion(c, 20, 26, 8, 5, beard=2, bright=True)
    moss_cushion(c, 33, 52, 7, 4, bright=False)

    # 5. Stepped amber-cream 3/4 shelf mushrooms clustered down the left-center flank & lower-right knee
    shelf_fungus(c, 16, 32, 6, 3)
    shelf_fungus(c, 14, 36, 7, 3)
    shelf_fungus(c, 17, 40, 6, 3)
    shelf_fungus(c, 29, 45, 7, 3)

    c.foot_shadow(5, 58, 6, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(11, 58, 24, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(39, 57, 6, h=2, mat="oak_foliage", t=0)
    clean_single_speckles(c)
    return c


def build_dead_mossy_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Squat gnarled 3-pronged staghorn snag + shattered central heartwood top + right root boulder."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Squat wide veteran root flare framing a cavernous center-right hollow & right root boulder
    c.R(14, 53, 20, 4, "oak_bark", 0)
    wood_limb(c, [(18, 46, 7), (11, 52, 5), (6, 57, 4)], seed=7)
    wood_limb(c, [(29, 46, 7), (36, 51, 5), (42, 56, 4)], seed=11)
    wood_limb(c, [(20, 49, 6), (17, 55, 5), (15, 58, 4)], seed=15)
    wood_limb(
        c,
        [(24, 54, 15), (23, 44, 14), (23, 33, 12), (23, 22, 10), (24, 12, 8)],
        seed=19,
        heartwood=True,
    )

    # Shattered central heartwood snag crown cross-section (~35% warm top plane)
    pad(c, 20, 10, 8, 4, "fungi_berry", 4, notch=3)
    c.R(21, 10, 4, 2, "fungi_berry", 5)
    c.R(26, 9, 2, 4, "oak_bark", 2)

    # 2. Staghorn trident: tall jagged left spire + forked upper-right gnarled dead arm + lower-left spur
    wood_limb(c, [(19, 27, 6), (14, 19, 5), (11, 11, 4), (10, 4, 3)], seed=23, heartwood=True)
    wood_limb(c, [(14, 17, 4), (17, 11, 3), (17, 7, 2)], seed=27)
    wood_limb(c, [(28, 28, 6), (34, 21, 5), (40, 14, 4), (42, 9, 3)], seed=31, heartwood=True)
    wood_limb(c, [(34, 21, 4), (40, 22, 4), (43, 23, 3)], seed=35)
    pad(c, 35, 18, 3, 3, "oak_foliage", 0, notch=0)
    wood_limb(c, [(18, 37, 5), (11, 35, 4), (6, 33, 3)], seed=39)

    # 3. Deep center-left hollow opening & mossy stone tucked under right root buttress
    pad(c, 20, 41, 7, 9, "oak_foliage", 0, notch=3)
    c.R(19, 42, 2, 7, "oak_bark", 2)
    forest_boulder(c, 24, 48, 13, 10, moss_cap=True)

    # 4. Plush draped 3/4 moss cushions across central broken crown, staghorn crooks & left root toe
    moss_cushion(c, 19, 12, 9, 5, beard=3, bright=True)
    moss_cushion(c, 10, 19, 8, 5, beard=2, bright=True)
    moss_cushion(c, 31, 19, 8, 5, beard=2, bright=True)
    moss_cushion(c, 8, 32, 7, 4, bright=True)
    moss_cushion(c, 8, 52, 7, 5, bright=True)

    # 5. Tiered amber shelf mushroom staircase on right-mid bark & lower-left trunk
    shelf_fungus(c, 27, 29, 6, 3)
    shelf_fungus(c, 28, 34, 7, 3)
    shelf_fungus(c, 26, 39, 6, 3)
    shelf_fungus(c, 14, 44, 7, 3)

    c.foot_shadow(5, 58, 14, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(22, 58, 18, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(39, 57, 6, h=2, mat="oak_foliage", t=0)
    clean_single_speckles(c)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 2. bd-eco-tree-burl-ancient (-v2 & -v3)
# ─────────────────────────────────────────────────────────────────────────────

def build_burl_ancient_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Opposite S-twisted ancient burl oak with upper-right canopy crest & high-left/mid-right burls."""
    c = MaterialCanvas(48, 64, ramps)

    # Shaded interior back canopy mass so zero white pinholes appear behind limbs
    sculpt_foliage_lobe(c, 24, 17, 11, 7, mat="oak_foliage", seed=7, tone_shift=-1, sun_crown=False)
    sculpt_foliage_lobe(c, 33, 24, 10, 6, mat="oak_foliage", seed=13, tone_shift=-1, sun_crown=False)

    # 1. Wide splayed root buttresses framing a left-shifted arched basal hollow
    c.R(13, 54, 22, 5, "oak_bark", 0)
    wood_limb(c, [(17, 47, 6), (11, 53, 5), (5, 57, 4)], seed=5)
    wood_limb(c, [(30, 47, 6), (36, 53, 5), (42, 57, 4)], seed=9)
    wood_limb(c, [(23, 55, 16), (22, 45, 15), (22, 35, 14), (25, 25, 11)], seed=13)
    wood_limb(c, [(18, 50, 5), (15, 56, 4), (14, 59, 4)], seed=17)
    wood_limb(c, [(28, 49, 6), (31, 55, 5), (33, 59, 4)], seed=21)

    # Arched dark triangular root cave (shifted slightly left-of-center)
    pad(c, 20, 48, 5, 10, "oak_foliage", 0, notch=3)
    c.R(21, 46, 3, 3, "oak_foliage", 0)
    c.R(19, 49, 2, 8, "oak_bark", 2)
    c.VL(25, 48, 9, "oak_bark", 0)

    # 2. Asymmetric bulbous 3D burl nodules seamlessly fused into the ancient trunk
    c.R(26, 38, 8, 10, "oak_bark", 1)
    burl_knot(c, 15, 37, 5, 3, sun_left=True)
    burl_knot(c, 31, 39, 5, 4, sun_left=False)
    burl_knot(c, 33, 45, 5, 3, sun_left=False)
    burl_knot(c, 16, 47, 4, 3, sun_left=True)
    burl_knot(c, 24, 39, 4, 3, sun_left=True)

    moss_cushion(c, 29, 34, 7, 4, bright=True)
    moss_cushion(c, 7, 52, 8, 4, bright=True)
    moss_cushion(c, 34, 53, 7, 4, bright=False)

    # 3. Heavy primary boughs + jagged stepped Keyaki broadleaf shelves peaking on right-center
    wood_limb(c, [(18, 30, 6), (11, 26, 4), (6, 24, 3)], seed=25)
    wood_limb(c, [(29, 30, 6), (36, 25, 5), (41, 22, 3)], seed=29)

    for cx, cy, rx, ry, sd, ts, sun in (
        (10, 25, 9, 6, 19, 0, True),
        (37, 26, 9, 6, 23, -1, False),
        (22, 24, 10, 6, 29, -1, False),
        (11, 16, 9, 6, 37, 0, True),
        (36, 17, 10, 6, 43, 0, True),
        (23, 17, 10, 6, 53, 0, True),
        (27, 9, 11, 6, 61, 0, True),
        (18, 10, 8, 5, 67, 0, True),
    ):
        sculpt_foliage_lobe(c, cx, cy, rx, ry, mat="oak_foliage", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    # Peek-through gnarled bough glimpses & crisp sunlit Keyaki crown tufts
    c.R(15, 27, 3, 2, "oak_bark", 2)
    c.R(16, 28, 3, 2, "oak_bark", 0)
    c.R(33, 28, 3, 2, "oak_bark", 2)
    for tx, ty, tw, th in ((23, 5, 6, 3), (29, 6, 5, 3), (15, 7, 5, 3), (7, 13, 5, 3), (6, 22, 5, 3), (20, 14, 5, 3)):
        paint_tuft(c, tx, ty, tw, th, "oak_foliage", 5, shape=tx + ty)

    fill_tiny_pinholes(c, max_y=55)
    c.foot_shadow(5, 58, 6, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(13, 59, 23, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(38, 58, 6, h=2, mat="oak_foliage", t=0)
    clean_single_speckles(c)
    return c


def build_burl_ancient_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Gnarled twin-arm ancient burl oak with 3-deck pagoda broadleaf shelves & left crown crest."""
    c = MaterialCanvas(48, 64, ramps)

    # Deep shaded interior back foliage bridging the twin primary arms
    sculpt_foliage_lobe(c, 24, 23, 11, 7, mat="oak_foliage", seed=9, tone_shift=-1, sun_crown=False)
    sculpt_foliage_lobe(c, 24, 15, 10, 6, mat="oak_foliage", seed=15, tone_shift=-1, sun_crown=False)

    # 1. Massive ancient root collar & central arched basal cave flanked by heavy twin root buttresses
    c.R(12, 54, 24, 5, "oak_bark", 0)
    wood_limb(c, [(16, 47, 6), (10, 53, 5), (5, 57, 4)], seed=7)
    wood_limb(c, [(32, 47, 6), (38, 53, 5), (43, 57, 4)], seed=11)
    wood_limb(c, [(24, 55, 17), (24, 45, 16), (24, 34, 15), (24, 27, 12)], seed=15)
    wood_limb(c, [(19, 49, 6), (16, 55, 5), (15, 59, 4)], seed=19)
    wood_limb(c, [(29, 49, 6), (32, 55, 5), (33, 59, 4)], seed=23)

    # Twin spreading gnarled primary arms
    wood_limb(c, [(19, 34, 7), (13, 29, 5), (8, 25, 4)], seed=27)
    wood_limb(c, [(29, 34, 7), (35, 29, 5), (40, 25, 4)], seed=31)

    pad(c, 22, 47, 5, 11, "oak_foliage", 0, notch=3)
    c.R(23, 45, 3, 3, "oak_foliage", 0)
    c.R(21, 48, 2, 9, "oak_bark", 2)
    c.VL(27, 48, 9, "oak_bark", 0)

    # 2. Prominent twin-flank bulbous burls + moss cushions on burl shelves & root toes
    burl_knot(c, 15, 41, 5, 4, sun_left=True)
    burl_knot(c, 33, 40, 5, 4, sun_left=False)
    burl_knot(c, 17, 48, 4, 3, sun_left=True)
    burl_knot(c, 31, 48, 4, 3, sun_left=False)
    burl_knot(c, 24, 38, 5, 3, sun_left=True)

    moss_cushion(c, 12, 35, 6, 4, bright=True)
    moss_cushion(c, 22, 33, 6, 3, bright=True)
    moss_cushion(c, 7, 53, 7, 4, bright=True)
    moss_cushion(c, 35, 53, 7, 4, bright=False)

    # 3. Three-deck multi-tiered stepped broadleaf canopy with left-of-center crown spire
    for cx, cy, rx, ry, sd, ts, sun in (
        (10, 26, 9, 6, 21, 0, True),
        (38, 26, 9, 6, 27, -1, False),
        (24, 26, 9, 5, 33, -1, False),
        (12, 17, 10, 6, 41, 0, True),
        (36, 17, 10, 6, 49, 0, True),
        (24, 18, 10, 6, 57, 0, True),
        (19, 9, 11, 6, 65, 0, True),
        (29, 10, 8, 5, 73, 0, True),
    ):
        sculpt_foliage_lobe(c, cx, cy, rx, ry, mat="oak_foliage", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    c.R(14, 28, 3, 2, "oak_bark", 2)
    c.R(15, 29, 3, 2, "oak_bark", 0)
    c.R(33, 28, 3, 2, "oak_bark", 2)
    for tx, ty, tw, th in ((15, 5, 6, 3), (21, 6, 5, 3), (8, 14, 6, 3), (33, 14, 5, 3), (6, 23, 5, 3), (21, 15, 5, 3)):
        paint_tuft(c, tx, ty, tw, th, "oak_foliage", 5, shape=tx + ty)

    fill_tiny_pinholes(c, max_y=55)
    c.foot_shadow(5, 58, 7, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(14, 59, 21, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(37, 58, 7, h=2, mat="oak_foliage", t=0)
    clean_single_speckles(c)
    return c


# ─────────────────────────────────────────────────────────────────────────────
# 3. bd-eco-tree-birch-single (-v2 & -v3)
#    Base cell mask: [[1, 1, 1], [1, 1, 1], [0, 1, 0], [1, 1, 1]]
#    (y=32..47 strictly occupies only center column x=16..31!)
# ─────────────────────────────────────────────────────────────────────────────

def build_birch_single_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Opposite rightward S-curve silver birch with right-shifted high crown & cascading left shelf."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_foliage_lobe(mc, 18, 20, 8, 5, mat="lush_green", seed=11, tone_shift=-1, sun_crown=False)
    sculpt_foliage_lobe(mc, 30, 21, 8, 5, mat="lush_green", seed=17, tone_shift=-1, sun_crown=False)

    # Flared roots spanning rx=0..2 in ry=3 (y=53..60) + slender trunk inside x=20..28 across y=32..47
    draw_birch_limb(mc, [(24.0, 55, 2.4), (29.5, 58, 1.9), (33.5, 59, 1.3)], lit_bias=-1)
    draw_birch_limb(
        mc,
        [(22.5, 58, 3.4), (24.0, 50, 2.7), (25.2, 41, 2.4), (24.5, 32, 2.1), (25.0, 22, 1.7)],
    )
    draw_birch_limb(mc, [(20.5, 55, 2.5), (16.5, 58, 1.9), (13.5, 60, 1.3)])
    draw_birch_limb(mc, [(23.0, 56, 2.1), (22.0, 60, 1.6)])
    # Upper crown fork above y=31
    draw_birch_limb(mc, [(24.2, 30, 1.9), (18.0, 24, 1.5), (12.5, 21, 1.2)])
    draw_birch_limb(mc, [(25.0, 28, 1.8), (31.5, 22, 1.5), (36.5, 19, 1.2)], lit_bias=-1)
    draw_birch_limb(mc, [(25.0, 23, 1.6), (27.5, 15, 1.3)])

    add_birch_lenticels_and_collar(
        mc,
        [
            (52, 0, -1, 3),
            (49, 0, 1, 3),
            (46, 0, 0, 4),
            (43, 0, 1, 3),
            (40, 0, -1, 3),
            (37, 0, 1, 3),
            (34, 0, 0, 2),
            (31, 0, 1, 2),
        ],
        base_y0=53,
        base_y1=60,
    )
    paint_tuft(mc, 29, 58, 6, 3, "moss_olive", 3, shape=2)
    paint_tuft(mc, 28, 57, 4, 2, "moss_olive", 5, shape=1)
    paint_tuft(mc, 17, 59, 4, 2, "moss_olive", 3, shape=0)

    # Asymmetric airy foliage shelves (outer columns strictly y<=30 so ry=2 rx=0,2 remain naturally clear)
    for cx, cy, rx, ry, sd, ts, sun in (
        (26, 9, 9, 5, 23, 0, True),
        (16, 15, 8, 5, 31, 0, True),
        (34, 16, 8, 5, 39, 0, True),
        (24, 18, 8, 5, 47, 0, True),
        (12, 23, 7, 5, 55, 0, True),
        (36, 24, 7, 4, 63, -1, False),
        (24, 25, 7, 4, 71, -1, False),
    ):
        sculpt_foliage_lobe(mc, cx, cy, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    mc.R(18, 22, 2, 2, "birch_cream", 5)
    mc.R(20, 23, 2, 2, "birch_cream", 2)
    mc.R(27, 20, 2, 2, "birch_cream", 4)
    mc.R(28, 21, 2, 2, "birch_cream", 1)
    for tx, ty, tw, th in ((23, 6, 5, 3), (28, 7, 5, 3), (13, 12, 5, 3), (20, 13, 5, 3), (9, 20, 4, 3)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", 6, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=55)
    clean_single_speckles(mc)
    mc.foot_shadow(13, 60, 22, h=2, mat="lush_green", t=0)
    return mc


def build_birch_single_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Left-bowed Y-forked silver birch with 3 layered horizontal spring-green leaf shelves."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_foliage_lobe(mc, 23, 20, 9, 5, mat="lush_green", seed=15, tone_shift=-1, sun_crown=False)

    # Flared roots spanning x=13..34 in ry=3 + subtle leftward-bowed slender trunk inside x=19..26 in y=32..47
    draw_birch_limb(mc, [(25.5, 55, 2.4), (30.5, 58, 1.8), (34.0, 59, 1.3)], lit_bias=-1)
    draw_birch_limb(
        mc,
        [(24.0, 58, 3.5), (22.5, 50, 2.8), (21.5, 41, 2.4), (22.2, 32, 2.1), (22.5, 24, 1.7)],
    )
    draw_birch_limb(mc, [(22.0, 55, 2.5), (17.5, 58, 1.9), (13.5, 60, 1.3)])
    draw_birch_limb(mc, [(24.5, 56, 2.1), (26.0, 60, 1.6)])
    # High Y-fork branches above y=30
    draw_birch_limb(mc, [(22.0, 29, 1.9), (15.5, 23, 1.5), (11.0, 19, 1.2)])
    draw_birch_limb(mc, [(23.0, 29, 1.8), (30.0, 23, 1.5), (35.5, 19, 1.2)], lit_bias=-1)
    draw_birch_limb(mc, [(22.2, 24, 1.6), (18.5, 14, 1.3)])

    add_birch_lenticels_and_collar(
        mc,
        [
            (51, 0, 1, 3),
            (47, 0, -1, 4),
            (44, 0, 1, 3),
            (41, 0, -1, 3),
            (38, 0, 0, 3),
            (35, 0, 1, 3),
            (32, 0, -1, 2),
        ],
        base_y0=53,
        base_y1=60,
    )
    paint_tuft(mc, 16, 58, 5, 3, "moss_olive", 3, shape=1)
    paint_tuft(mc, 15, 57, 4, 2, "moss_olive", 5, shape=0)
    paint_tuft(mc, 24, 59, 5, 2, "moss_olive", 4, shape=2)
    paint_tuft(mc, 31, 58, 4, 2, "moss_olive", 2, shape=1)

    # Multi-tiered layered birch shelves: left-shifted top spire + wide upper-right tier + twin lower tiers
    for cx, cy, rx, ry, sd, ts, sun in (
        (18, 9, 9, 5, 27, 0, True),
        (31, 13, 8, 5, 35, 0, True),
        (22, 17, 8, 5, 45, 0, True),
        (12, 21, 8, 5, 57, 0, True),
        (34, 23, 8, 5, 65, -1, False),
        (23, 25, 7, 4, 77, -1, False),
    ):
        sculpt_foliage_lobe(mc, cx, cy, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    mc.R(16, 22, 2, 2, "birch_cream", 6)
    mc.R(18, 23, 2, 2, "birch_cream", 2)
    mc.R(29, 21, 2, 2, "birch_cream", 4)
    mc.R(30, 22, 2, 2, "birch_cream", 1)
    for tx, ty, tw, th in ((15, 6, 5, 3), (20, 7, 5, 3), (28, 10, 5, 3), (9, 18, 5, 3), (19, 14, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", 6, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=55)
    clean_single_speckles(mc)
    mc.foot_shadow(13, 60, 22, h=2, mat="lush_green", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-tree-dead-mossy-v2", build_dead_mossy_v2, ECO_DIR / "bd_eco_b04/pieces/bd-eco-tree-dead-mossy.png"),
        ("bd-eco-tree-dead-mossy-v3", build_dead_mossy_v3, ECO_DIR / "bd_eco_b04/pieces/bd-eco-tree-dead-mossy.png"),
        ("bd-eco-tree-burl-ancient-v2", build_burl_ancient_v2, ECO_DIR / "bd_eco_b04/pieces/bd-eco-tree-burl-ancient.png"),
        ("bd-eco-tree-burl-ancient-v3", build_burl_ancient_v3, ECO_DIR / "bd_eco_b04/pieces/bd-eco-tree-burl-ancient.png"),
        ("bd-eco-tree-birch-single-v2", build_birch_single_v2, ECO_DIR / "bd_eco_b35/pieces/bd-eco-tree-birch-single.png"),
        ("bd-eco-tree-birch-single-v3", build_birch_single_v3, ECO_DIR / "bd_eco_b35/pieces/bd-eco-tree-birch-single.png"),
    ]
    for sprite_id, builder, base_png in targets:
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        save_with_base_cell_mask(canvas, out_path, base_png)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
