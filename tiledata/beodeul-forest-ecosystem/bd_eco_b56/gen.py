#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b56 (1 sprite).

Generates ONLY the target PNG into bd_eco_b56/pieces/<id>.png:
  - bd-eco-elder-silver-birch.png (80x96, 5x6 tiles, 버들 하얀 숲의 어머니 자작거목, formClass=A, decal=False)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from typing import Sequence

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b56/pieces"


def pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, notch: int = 3) -> None:
    """Paint a chunky 2-7px stepped pixel tuft/stone pad with optional corner notches (zero radial circles)."""
    tone = max(0, min(c.ramp_len(mat) - 1, t))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            c.P(x + dx, y + dy, mat, tone)


def paint_flat_leaf_mat(c: MaterialCanvas, x0: int, y0: int, w: int, *, lit: bool = True) -> None:
    """Paint a flat 2:1 foreshortened horizontal fallen birch-leaf mat (flat lit top + 1px dark front rim)."""
    for dx in range(w):
        px = x0 + dx
        if dx < w - 1:
            top_mat = "ginkgo_gold" if (lit and dx < w // 2) else "moss_olive"
            top_t = 4 if top_mat == "ginkgo_gold" else (5 if lit else 4)
            c.P(px, y0, top_mat, top_t)
        if dx >= 1:
            c.P(px, y0 + 1, "moss_olive", 2 if lit else 1)


def draw_birch_limb(
    c: MaterialCanvas,
    pts: Sequence[tuple[float, float, float]],
    *,
    lit_bias: int = 0,
    dark_right: bool = True,
    seed: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit silver-white birch cylinder using birch_cream (7 stops, 0..6)."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.6))
        for s in range(steps + 1):
            u = s / float(steps)
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.85, rad)) ** 2 + ((py - cy) / max(0.75, rad * 0.70)) ** 2 > 1.06:
                        continue
                    rel = (px - ix0) / span
                    band = ((py + seed) // 3 + (px // 2)) % 3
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
                    c.P(px, py, "birch_cream", max(0, min(6, tone)))


def _birch_runs_at_y(c: MaterialCanvas, y: int) -> list[tuple[int, int]]:
    runs: list[tuple[int, int]] = []
    start: int | None = None
    for x in range(c.w):
        g = c.get(x, y)
        is_birch = g is not None and g[0] in ("birch_cream", "oak_bark")
        if is_birch and start is None:
            start = x
        elif not is_birch and start is not None:
            runs.append((start, x - 1))
            start = None
    if start is not None:
        runs.append((start, c.w - 1))
    return [r for r in runs if r[1] - r[0] + 1 >= 3]


def sculpt_ancient_birch_bark_scars(
    c: MaterialCanvas,
    lenticels: Sequence[tuple[int, int, int, int, int]],
    chevrons: Sequence[tuple[int, int, int]],
    base_y0: int,
    base_y1: int,
) -> None:
    """Carve craggy fissured basal bark plates, chunky 3-5px horizontal lenticels, & branch-collar chevron scars."""
    # 1. Ancient fissured dark basal bark collar transitioning organically into pale silver-cream stems
    for y in range(base_y0, base_y1 + 1):
        depth_v = (y - base_y0) / max(1.0, float(base_y1 - base_y0))
        for x_min, x_max in _birch_runs_at_y(c, y):
            span = max(1, x_max - x_min)
            for x in range(x_min, x_max + 1):
                rel = (x - x_min) / float(span)
                fissure = ((x - x_min + (y // 2)) % 5) in (1, 2)
                if depth_v > 0.56 and (rel > 0.68 or (fissure and 0.22 <= rel <= 0.68)):
                    c.P(x, y, "oak_bark", 0 if rel > 0.74 else 1)
                elif depth_v > 0.22 and (rel > 0.76 or (fissure and 0.32 <= rel <= 0.62)):
                    c.P(x, y, "birch_cream", 0 if rel > 0.72 else 1)

    # 2. Cohesive 3-5px x 1-2px horizontal birch lenticel scars following 3D cylinder shading
    for y, run_idx, x_bias, width_pref, thickness in lenticels:
        runs = _birch_runs_at_y(c, y)
        if not runs or run_idx >= len(runs):
            continue
        x_min, x_max = runs[run_idx]
        avail = x_max - x_min + 1
        lw = min(width_pref, max(2, avail - 1))
        if x_bias < 0:
            start = x_min + 1 if avail > lw + 1 else x_min
        elif x_bias > 0:
            start = max(x_min + 1, x_max - lw + 1)
        else:
            start = x_min + (avail - lw) // 2
        for dy in range(thickness):
            py = y + dy
            for dx in range(lw):
                if thickness == 2 and dy == 1 and (dx == 0 or dx == lw - 1) and lw >= 4:
                    continue
                px = start + dx
                rel = (px - x_min) / max(1.0, float(x_max - x_min))
                if rel >= 0.58:
                    c.P(px, py, "oak_bark" if dy == 0 else "birch_cream", 0)
                else:
                    c.P(px, py, "birch_cream", 1 if dy == 0 else 2)

    # 3. Healed ancient triangular branch-collar chevron scars (dark brow + pale callused lower lip)
    for cx, cy, hw in chevrons:
        for dx in range(-hw, hw + 1):
            drop = abs(dx) // 2
            c.P(cx + dx, cy + drop, "oak_bark", 0 if dx >= 0 else 1)
            c.P(cx + dx, cy + drop + 1, "birch_cream", 1 if dx > 0 else 3)


def draw_shelf_fungus(c: MaterialCanvas, cx: int, cy: int, w: int, *, lit_left: bool = True) -> None:
    """Sculpt a 3/4 bracket/shelf polypore fungus (sunlit creamy-gold 3/4 top cap + russet rim + dark gill shadow)."""
    x0 = cx - w // 2
    # Cast shadow onto pale birch bark directly beneath the overhanging bracket
    for dx in range(1, w):
        g = c.get(x0 + dx, cy + 2)
        if g and g[0] in ("birch_cream", "oak_bark"):
            c.P(x0 + dx, cy + 2, "oak_bark", 0 if dx >= w // 2 else 1)

    # 3/4 top cap plane (2px visible sunlit horizontal cap shelf)
    top_w = max(3, w - 2)
    for dx in range(top_w):
        px = x0 + 1 + dx
        is_hi = (dx < (top_w + 1) // 2) if lit_left else (dx < top_w // 3)
        c.P(px, cy - 1, "fungi_berry", 5 if is_hi else 4)
    for dx in range(w):
        px = x0 + dx
        if dx == 0:
            c.P(px, cy, "fungi_berry", 5 if lit_left else 4)
        elif dx < w - 2:
            c.P(px, cy, "fungi_berry", 4 if (lit_left and dx <= w // 2) else 3)
        else:
            c.P(px, cy, "fungi_berry", 2)

    # Underside shaded pore rim
    for dx in range(1, w - 1):
        c.P(x0 + dx, cy + 1, "fungi_berry", 1 if (lit_left and dx == 1) else 0)


def sculpt_moss_cushion(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, seed: int = 1) -> None:
    """Sculpt a stepped 2-5px 3/4 woodland moss cushion (sunlit upper-left shelf + olive belly, zero smooth blobs)."""
    pad(c, x, y + 1, w, max(2, h - 1), "moss_olive", 1, notch=12)
    pad(c, x, y, max(3, w - 1), max(2, h - 1), "moss_olive", 2, notch=15)
    if w >= 6 and h >= 3:
        pad(c, x + 1, y, max(3, w - 3), max(2, h - 2), "moss_olive", 3, notch=3)
        pad(c, x + 1, y, max(3, w // 2), 2, "moss_olive", 4, notch=1)
        if w >= 9:
            c.R(x + 2, y, 3, 2, "moss_olive", 5)
            pad(c, x + w // 2 + 1, y + 1, max(3, w // 3), 2, "moss_olive", 4, notch=2)
    elif w >= 4:
        c.R(x + 1, y, max(2, w - 2), 2, "moss_olive", 4 if (seed % 2 == 0) else 3)


def draw_mossy_slate_boulder(c: MaterialCanvas, x: int, y: int, w: int, h: int) -> None:
    """Sculpt an organic multi-faceted 3/4 woodland slate boulder (~42% visible top plane + beveled rock shelves)."""
    t1, t2 = max(3, int(round(h * 0.40))), max(4, int(round(h * 0.48)))
    mid_x = x + (w * 5) // 9
    c.poly(
        [
            (x + 3, y + 1), (mid_x, y), (x + w - 3, y + 2), (x + w - 1, y + 4),
            (x + w - 1, y + h - 2), (x + w - 4, y + h - 1), (x + 2, y + h - 1), (x, y + h - 3), (x + 1, y + 3),
        ],
        lambda px, py: ("slate_stone", 2 if px < mid_x + 1 else 1),
    )
    c.poly(
        [
            (x + 3, y + 1), (mid_x, y), (x + w - 3, y + 2), (x + w - 2, y + t1),
            (mid_x + 1, y + t2), (x + 2, y + t1), (x + 1, y + 3),
        ],
        lambda px, py: ("slate_stone", 4 if (px - x) + (py - y) < (w // 2 + 3) else 3),
    )
    c.HL(x + 2, y + t1, max(2, mid_x - x - 2), "slate_stone", 4)
    c.HL(mid_x, y + t2, max(2, x + w - mid_x - 2), "slate_stone", 3)
    c.HL(x + 2, y + t1 + 1, max(2, mid_x - x - 2), "slate_stone", 1)
    c.HL(mid_x, y + t2 + 1, max(2, x + w - mid_x - 2), "slate_stone", 0)
    c.line(mid_x, y + t2, mid_x - 1, y + h - 2, "slate_stone", 0)
    pad(c, x + w - 4, y + t1 + 1, 3, max(2, h - t1 - 2), "slate_stone", 0, notch=2)
    sculpt_moss_cushion(c, x + 1, y, max(5, w // 2), 3, seed=x)


def cast_canopy_crevice(c: MaterialCanvas, cx: int, cy: int, rx: int, ry: int) -> None:
    """Darken background foliage shelves inside an overlapping foreground shelf halo for deep 3/4 separation."""
    for py in range(max(0, cy - ry), min(c.h, cy + ry + 1)):
        for px in range(max(0, cx - rx), min(c.w, cx + rx + 1)):
            d = ((px - cx) / max(1.0, float(rx))) ** 2 + ((py - cy) / max(1.0, float(ry))) ** 2
            if d <= 1.0:
                g = c.get(px, py)
                if g and g[0] in ("lush_green", "oak_foliage", "moss_olive"):
                    c.P(px, py, "oak_foliage" if d < 0.52 else "lush_green", 0 if d < 0.52 else min(g[1], 1))


def sculpt_lime_emerald_shelf(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    seed: int,
    tone_shift: int = 0,
    sun_crown: bool = True,
    lower_skirt: bool = False,
) -> None:
    """Sculpt a jagged stepped 2-5px Keyaki leaf-tuft canopy shelf in luminous lime-emerald (`lush_green`)."""
    mat = "lush_green"
    hi = c.ramp_len(mat) - 1  # 6 (#a4d468 luminous lime)
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 4),
        (-1, 0, rx * 2 - 4, ry * 2 - 2),
        (-rx // 2, -ry // 2 + 1, rx, ry),
        (rx // 2 - 1, -ry // 2 + 2, max(4, rx - 1), ry),
        (-rx // 2 + 1, ry // 2 - 1, rx, max(3, ry - 1)),
        (rx // 2, ry // 2 - 1, max(4, rx - 1), max(3, ry - 1)),
        (-rx + 1, -1 + (seed % 2), 5, max(4, ry - 1)),
        (rx - 1, 1 - (seed % 2), 5, max(4, ry - 1)),
        (-3 + (seed % 3), -ry + 1, max(5, rx - 1), 4),
        (2 - (seed % 2), ry - 1, max(5, rx - 1), 4),
        (-rx + 3, -ry // 2, 5, 4),
        (rx - 3, ry // 2 - 1, 5, 4),
    ]
    pts: set[tuple[int, int]] = set()
    for idx, (ox, oy, bw, bh) in enumerate(blocks):
        jx = ((seed + idx * 7) % 3) - 1 if idx >= 2 else 0
        wb, hb = max(4, bw), max(3, bh)
        bx, by = cx + ox + jx - wb // 2, cy + oy - hb // 2
        for dy in range(hb):
            for dx in range(wb):
                if (dy in (0, hb - 1)) and (dx in (0, wb - 1)):
                    continue
                px, py = bx + dx, by + dy
                if 1 <= px < c.w - 1 and 1 <= py < c.h - 1:
                    pts.add((px, py))

    # Soft inter-shelf pocket shadow cast onto background foliage above/left (never dark outline on sky!)
    for px, py in pts:
        if (px, py - 1) not in pts and c.on(px, py - 1) and ((px + seed) // 3) % 2 == 0:
            g = c.get(px, py - 1)
            if g and g[0] in ("lush_green", "oak_foliage"):
                c.P(px, py - 1, g[0], max(1, g[1] - 1))

    for px, py in pts:
        qx, qy = (px // 3) * 3 + 1, (py // 2) * 2 + 1
        nx, ny = (qx - cx) / max(1.0, float(rx)), (qy - cy) / max(1.0, float(ry))
        shelf = ((((px + seed) // 3) * 2 + (py // 2)) % 3 - 1) * 0.19
        score = -0.56 * nx - 0.82 * ny + shelf
        if score > 0.52:
            t = hi if sun_crown else hi - 1
        elif score > 0.16:
            t = hi - 1
        elif score > -0.18:
            t = hi - 2
        elif score > -0.54:
            t = hi - 3
        else:
            t = max(1, hi - 4)
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 19, scale=3, amt=0.26)
        tone = max(1, min(hi, ct))
        use_mat = mat

        is_bot, is_rt = (px, py + 1) not in pts, (px + 1, py) not in pts
        is_top, is_lf = (px, py - 1) not in pts, (px - 1, py) not in pts

        if lower_skirt and is_bot and ny > 0.28:
            if ny > 0.56 and ((px + seed) // 3) % 2 == 0:
                use_mat, tone = "oak_foliage", 0
            else:
                tone = 0 if ny > 0.54 else min(tone, 1)
        elif is_rt and nx > 0.46 and ny > 0.04:
            tone = 0 if (lower_skirt and ny > 0.34) else min(tone, 1)
        elif is_bot and ny > 0.40:
            tone = min(tone, 1 if (((px + seed) // 4) % 2 == 0 or nx > 0.25) else 2)
        elif (is_top or is_lf) and nx <= 0.26 and ny <= 0.26:
            # Open sunlit top-left crown — ZERO dark sel-out border!
            tone = max(tone, (hi - 1) if sun_crown else (hi - 2))

        c.P(px, py, use_mat, tone)

    # Crisp foreground stepped 4-6px Keyaki leaf-tuft shelves + localized 2-3px emerald cleft pockets
    tufts = [
        (-rx // 2 + 1, -ry // 2, 6, 3, min(hi, hi + tone_shift)),
        (0, -ry // 2 - 1, 5, 3, min(hi, hi + tone_shift)),
        (-rx // 2 - 1, -1, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (2, -2, 6, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (-2, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 2, 1, 5, 3, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tufts):
        if (cx + ox + 2, cy + oy + 1) in pts:
            pad(c, cx + ox, cy + oy, tw, th, mat, tt, notch=(1 + (idx % 3)))
            if 3 <= tt <= hi - 1 and (cx + ox + 2, cy + oy + 3) in pts and idx % 2 == 1:
                pad(c, cx + ox + 1, cy + oy + 3, 4, 2, mat, max(1, tt - 2), notch=0)


def polish_canvas(
    c: MaterialCanvas,
    *,
    keep_open_rects: Sequence[tuple[int, int, int, int]] = (),
    max_y: int = 89,
) -> None:
    """Close accidental 1px interior pinholes (preserving trunk sky windows) and scrub any 1px confetti."""
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(c.h - 1, max_y)):
            for x in range(1, c.w - 1):
                if any(x0 <= x < x1 and y0 <= y < y1 for x0, y0, x1, y1 in keep_open_rects):
                    continue
                if not c.on(x, y):
                    valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                    if len(valid) >= 3:
                        best = max(set(valid), key=valid.count)
                        fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            c.P(x, y, mat, t)

    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(c.h):
            for x in range(c.w):
                cur = c.get(x, y)
                if cur is None:
                    continue
                valid = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := c.get(x + ox, y + oy)) is not None]
                if not valid:
                    updates.append((x, y, "", -1))
                    continue
                nbs = [
                    g for ox in (-1, 0, 1) for oy in (-1, 0, 1)
                    if (ox or oy) and (g := c.get(x + ox, y + oy)) is not None
                ]
                if not any(g == cur for g in nbs) and len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            c.P(x, y, None if t < 0 else mat, max(0, t))


def build_elder_silver_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-elder-silver-birch (80x96, 5x6): Monumental 3/4 multi-trunk ancient white birch elder."""
    c = MaterialCanvas(80, 96, ramps)

    # 1. Grounded 3/4 Woodland Moss Sanctuary Mound & Weathered Slate Boulders (y=79..91)
    sculpt_moss_cushion(c, 15, 80, 50, 9, seed=2)
    sculpt_moss_cushion(c, 19, 78, 38, 6, seed=4)
    draw_mossy_slate_boulder(c, 13, 82, 11, 7)
    draw_mossy_slate_boulder(c, 49, 80, 14, 9)

    # 2. Deep Shaded Emerald Back-Canopy Mass behind the Multi-Trunk Upper Forks
    for bx, by, brx, bry, sd in ((25, 35, 13, 8, 5), (41, 33, 14, 9, 11), (57, 36, 12, 8, 17)):
        sculpt_lime_emerald_shelf(c, bx, by, brx, bry, seed=sd, tone_shift=-1, sun_crown=False, lower_skirt=True)

    # 3. Monumental Y-Staggered Multi-Trunk Ancient White Birch Architecture
    # Back-splayed 3/4 anchor roots (higher Y = deeper in 3/4 space)
    draw_birch_limb(c, [(32.0, 75.0, 3.1), (22.0, 79.0, 2.3), (15.0, 82.0, 1.6)], seed=3)
    draw_birch_limb(c, [(46.0, 75.0, 3.0), (56.0, 78.5, 2.3), (64.0, 81.5, 1.6)], lit_bias=-1, seed=7)

    # TRUNK 3 (Back-Right Secondary Elder Stem — staggered deeper/cooler at lit_bias=-1)
    draw_birch_limb(
        c,
        [(44.5, 78.0, 4.3), (48.0, 68.0, 3.8), (51.8, 58.0, 3.4), (55.0, 47.0, 3.0), (57.5, 36.0, 2.5)],
        lit_bias=-1,
        seed=13,
    )
    draw_birch_limb(c, [(53.5, 49.0, 2.3), (47.5, 40.0, 1.9), (44.0, 31.0, 1.6)], lit_bias=-1, seed=17)
    draw_birch_limb(c, [(56.5, 42.0, 2.2), (63.5, 34.0, 1.8), (68.5, 28.0, 1.5)], lit_bias=-1, seed=19)

    # Fused Ancient Mother Collar + TRUNK 1 (Colossal Central-Left Matriarch Stem)
    draw_birch_limb(c, [(36.5, 84.0, 5.8), (36.5, 74.0, 5.4)], seed=23)
    draw_birch_limb(c, [(41.5, 83.0, 4.9), (41.0, 74.5, 4.5)], lit_bias=-1, seed=29)
    draw_birch_limb(
        c,
        [(36.5, 74.0, 4.8), (35.5, 63.0, 4.3), (34.5, 52.0, 3.9), (34.2, 41.0, 3.5), (34.8, 29.0, 2.8)],
        seed=31,
    )
    # Spreading primary upper boughs of Central Mother Stem
    draw_birch_limb(c, [(33.5, 43.0, 2.7), (26.5, 34.0, 2.2), (21.0, 25.0, 1.8)], seed=37)
    draw_birch_limb(c, [(34.5, 33.0, 2.6), (35.5, 21.0, 2.1), (36.5, 13.0, 1.7)], seed=41)
    draw_birch_limb(c, [(35.5, 40.0, 2.5), (42.5, 31.0, 2.0), (48.0, 23.0, 1.6)], lit_bias=-1, seed=43)

    # TRUNK 2 (Foreground-Left Graceful Daughter Stem — staggered forward-left with open sky window to Trunk 1)
    draw_birch_limb(
        c,
        [(30.5, 80.0, 4.0), (25.0, 70.0, 3.4), (21.2, 59.0, 3.0), (18.2, 48.0, 2.6), (15.5, 37.0, 2.2)],
        seed=47,
    )
    draw_birch_limb(c, [(17.5, 46.0, 2.0), (11.5, 38.0, 1.6), (8.5, 32.0, 1.3)], seed=53)
    draw_birch_limb(c, [(18.5, 43.0, 1.9), (23.5, 34.0, 1.5)], seed=59)

    # Four Forward-Sweeping 3/4 Root Buttresses Gripping Boulders & Framing Basal Bark Cleft
    draw_birch_limb(c, [(28.5, 79.0, 3.3), (21.5, 84.5, 2.5), (15.5, 88.5, 1.8)], seed=61)
    draw_birch_limb(c, [(33.0, 81.0, 3.6), (29.5, 87.0, 2.8), (26.5, 90.5, 2.0)], seed=67)
    draw_birch_limb(c, [(42.5, 81.0, 3.5), (45.0, 87.0, 2.7), (47.5, 90.5, 2.0)], lit_bias=-1, seed=71)
    draw_birch_limb(c, [(46.5, 79.0, 3.2), (53.5, 83.5, 2.4), (60.0, 88.0, 1.7)], lit_bias=-1, seed=73)

    # 4. Craggy Basal Bark Hollow, Horizontal Birch Lenticel Scars, & Chevron Branch-Collar Scars
    sculpt_ancient_birch_bark_scars(
        c,
        lenticels=[
            # y, run_idx (left->right trunk order at y), x_bias, width, thickness
            (69, 0, -1, 3, 1), (68, 1, 1, 4, 2), (67, 2, 1, 4, 1),
            (64, 0, 1, 3, 1),  (64, 1, -1, 4, 1), (63, 2, 0, 4, 2),
            (59, 0, 0, 3, 1),  (55, 1, 0, 4, 2),  (59, 2, 1, 3, 1),
            (54, 0, 1, 3, 1),  (50, 1, -1, 4, 1), (52, 2, -1, 3, 1),
            (49, 0, -1, 3, 1), (46, 1, 1, 4, 1),  (47, 2, 1, 3, 1),
            (44, 0, 1, 2, 1),  (42, 1, 0, 3, 1),  (43, 2, 0, 3, 1),
        ],
        chevrons=[(35, 67, 2), (34, 48, 2), (53, 61, 2)],
        base_y0=73,
        base_y1=90,
    )

    # Deep V-crook saddle shadows & scarred ancient basal hollow cleft (x=36..41, y=76..87)
    c.R(31, 73, 2, 4, "oak_bark", 0)
    c.R(41, 72, 3, 5, "oak_bark", 0)
    c.poly(
        [(36, 87), (36, 79), (38, 76), (40, 77), (41, 81), (41, 87)],
        lambda px, py: ("red_cedar", 0) if (37 <= px <= 39 and py < 85) else ("oak_bark", 0),
    )
    c.VL(35, 78, 9, "birch_cream", 4)  # Sunlit peeled birch bark lip alongside hollow
    c.VL(41, 79, 8, "oak_bark", 1)
    sculpt_moss_cushion(c, 35, 86, 8, 3, seed=9)
    sculpt_moss_cushion(c, 25, 84, 6, 3, seed=10)

    # Flat 2:1 foreshortened fallen leaf clusters flanking the mossy root flare
    paint_flat_leaf_mat(c, 9, 88, 5, lit=True)
    paint_flat_leaf_mat(c, 19, 90, 6, lit=True)
    paint_flat_leaf_mat(c, 53, 90, 6, lit=False)
    paint_flat_leaf_mat(c, 64, 87, 5, lit=False)

    # 5. Sculpted 3/4 Polypore Shelf Fungi Brackets Jutting from the Scarred Birch Trunks
    draw_shelf_fungus(c, 33, 58, 6, lit_left=True)
    draw_shelf_fungus(c, 37, 62, 7, lit_left=True)
    draw_shelf_fungus(c, 20, 62, 5, lit_left=True)
    draw_shelf_fungus(c, 52, 55, 6, lit_left=False)
    draw_shelf_fungus(c, 49, 65, 5, lit_left=False)

    # 6. Multi-Tiered Luminous Lime-Emerald Jagged Keyaki Canopy (13 overlapping 3/4 tuft shelves)
    # Tier A: Lower bough skirt shelves (arched around y=41..47 so all 3 pale trunks & fungi read clearly!)
    sculpt_lime_emerald_shelf(c, 13, 41, 10, 6, seed=51, sun_crown=True, lower_skirt=True)
    sculpt_lime_emerald_shelf(c, 26, 41, 10, 6, seed=57, sun_crown=True, lower_skirt=True)
    sculpt_lime_emerald_shelf(c, 47, 41, 10, 6, seed=61, tone_shift=-1, sun_crown=False, lower_skirt=True)
    sculpt_lime_emerald_shelf(c, 64, 41, 11, 6, seed=67, tone_shift=-1, sun_crown=False, lower_skirt=True)

    cast_canopy_crevice(c, 19, 34, 12, 5)
    cast_canopy_crevice(c, 39, 34, 15, 5)
    cast_canopy_crevice(c, 60, 34, 12, 5)

    # Tier B: Broad billowing mid-crown lime-emerald shelves (x=3..76, y=21..38)
    sculpt_lime_emerald_shelf(c, 14, 29, 11, 7, seed=71, sun_crown=True, lower_skirt=False)
    sculpt_lime_emerald_shelf(c, 30, 29, 12, 7, seed=77, sun_crown=True, lower_skirt=False)
    sculpt_lime_emerald_shelf(c, 48, 30, 12, 7, seed=83, sun_crown=True, lower_skirt=False)
    sculpt_lime_emerald_shelf(c, 65, 30, 11, 7, seed=89, tone_shift=-1, sun_crown=False, lower_skirt=True)

    cast_canopy_crevice(c, 25, 21, 12, 5)
    cast_canopy_crevice(c, 49, 22, 14, 5)

    # Tier C: Towering sunlit Mother Crown & asymmetric right Elder Crown (y=3..25)
    sculpt_lime_emerald_shelf(c, 20, 18, 11, 7, seed=97, sun_crown=True, lower_skirt=False)
    sculpt_lime_emerald_shelf(c, 58, 19, 12, 7, seed=103, sun_crown=True, lower_skirt=False)
    sculpt_lime_emerald_shelf(c, 44, 12, 12, 7, seed=109, sun_crown=True, lower_skirt=False)
    sculpt_lime_emerald_shelf(c, 30, 10, 13, 7, seed=113, sun_crown=True, lower_skirt=False)
    sculpt_lime_emerald_shelf(c, 36, 17, 11, 6, seed=121, sun_crown=True, lower_skirt=False)

    # Gleaming pale silver-birch upper bough glimpses inside deep emerald canopy pockets
    for bx, by in ((21, 35), (35, 35), (54, 35), (27, 21), (46, 22)):
        c.R(bx, by, 3, 2, "birch_cream", 5 if bx < 42 else 4)
        c.R(bx + 1, by + 1, 2, 2, "birch_cream", 1)

    # Radiant sunlit top-left lime-chartreuse crown tufts (lush_green[6] #a4d468 — ZERO dark top-left outline!)
    for tx, ty, tw, th in (
        (24, 4, 6, 3),
        (32, 3, 7, 3),
        (41, 6, 6, 3),
        (13, 12, 6, 3),
        (21, 13, 6, 3),
        (7, 23, 6, 3),
        (24, 24, 6, 3),
        (6, 36, 5, 3),
        (53, 13, 6, 3),
    ):
        pad(c, tx, ty, tw, th, "lush_green", 6, notch=3)

    polish_canvas(
        c,
        keep_open_rects=((23, 47, 31, 73), (39, 47, 50, 72), (36, 76, 41, 86)),
        max_y=90,
    )
    c.foot_shadow(13, 89, 17, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(26, 91, 25, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(49, 89, 16, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    canvas = build_elder_silver_birch(ramps)
    out_path = canvas.save(OUT_DIR / "bd-eco-elder-silver-birch.png")
    print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
