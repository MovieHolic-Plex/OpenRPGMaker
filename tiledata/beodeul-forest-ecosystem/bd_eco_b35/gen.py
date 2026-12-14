#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b35 (4 sprites).

Craft mode: OPRN v5 + Derek Yu v3.1 (jagged stepped 2-5px leaf-tuft shelves,
45-deg top-left lighting, cylindrical bark with 2-4px horizontal birch lenticels,
Y-depth staggered twin trunks, flat 2:1 foreshortened fallen leaf mats,
open sunlit crowns with zero dark top-left outline rings, zero #000000).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b35/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px corner-nipped stepped leaf/moss cluster (zero 1px noise, zero smooth circles)."""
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


def paint_fallen_leaf_mat(
    mc: MaterialCanvas, x0: int, y0: int, w: int, mat: str, hi_t: int, mid_t: int, rim_t: int,
    accent_mat: str | None = None, accent_t: int = 3,
) -> None:
    """Paint a flat 2:1 foreshortened 3/4 fallen leaf cluster (flat lit top + 1px front rim)."""
    for dx in range(w):
        px = x0 + dx
        if dx < w - 1:
            top_m = accent_mat if (accent_mat and dx == w - 2 and w >= 5) else mat
            mc.P(px, y0, top_m, accent_t if top_m != mat else (hi_t if dx <= w // 2 else mid_t))
        if dx >= 1:
            bot_m = accent_mat if (accent_mat and dx == w - 1) else mat
            mc.P(px, y0 + 1, bot_m, max(0, accent_t - 1) if bot_m != mat else (mid_t if dx == 1 else rim_t))


def draw_birch_limb(
    mc: MaterialCanvas, pts: list[tuple[float, float, float]], *, lit_bias: int = 0, dark_right: bool = True,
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
    mc: MaterialCanvas, lenticel_rows: list[tuple[int, int, int, int]], base_y0: int, base_y1: int,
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
        start = x_min if x_bias < 0 else (max(x_min + 1, x_max - lw + 1) if x_bias > 0 else x_min + (avail - lw) // 2)
        for dx in range(lw):
            px = start + dx
            rel = (px - x_min) / max(1.0, float(x_max - x_min))
            mc.P(px, y, "birch_cream", 0 if (rel >= 0.45 or dx == lw - 1) else 1)


def draw_furrowed_bark(mc: MaterialCanvas, pts: list[tuple[float, float, float]], *, lit_bias: int = 0) -> None:
    """Sculpt warm furrowed Ginkgo trunk/bough cylinders (oak_bark 0..4 + warm red_cedar ridge)."""
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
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
                    furrow = ((py // 4) + px) % 3 == 1
                    if rel < 0.28:
                        mc.P(px, py, "red_cedar", max(2, min(6, 5 + lit_bias)))
                    elif rel < 0.56:
                        mc.P(px, py, "oak_bark", max(0, min(4, (2 if furrow else 3) + lit_bias)))
                    elif rel < 0.80:
                        mc.P(px, py, "oak_bark", max(0, min(4, 1 + min(0, lit_bias))))
                    else:
                        mc.P(px, py, "oak_bark", 0)


def sculpt_foliage_lobe(
    mc: MaterialCanvas, cx: int, cy: int, rx: int, ry: int, *, mat: str, seed: int,
    tone_shift: int = 0, crevice_top: bool = False, sun_crown: bool = True,
    amber_accent: bool = False, fan_notched: bool = False,
) -> None:
    """Sculpt a 3D stepped leaf-tuft canopy lobe from overlapping jagged 2-5px tuft shelves."""
    hi = mc.ramp_len(mat) - 1
    blocks = [
        (0, 0, rx * 2 - 2, ry * 2 - 3),
        (-1, 0, rx * 2 - 3, ry * 2 - 1),
        (-rx // 2 + 1, -ry // 2 + 1, max(4, rx), max(3, ry)),
        (rx // 2 - 1, -ry // 2 + 1, max(4, rx - 1), max(3, ry)),
        (-rx // 2 + 1, ry // 2 - 1, max(4, rx), max(3, ry - 1)),
        (rx // 2 - 1, ry // 2 - 1, max(4, rx), max(3, ry - 1)),
        (-rx + 2, -1 if fan_notched else 0, 5, max(3, ry - 1)),
        (rx - 2, 0 if fan_notched else 1, 5, max(3, ry - 1)),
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
                if fan_notched and dy == 0 and bw >= 5 and dx == bw // 2 and idx in (0, 2, 3):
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
                if g and g[0] in (mat, "autumn_amber"):
                    mc.P(px, py - 1, g[0], max(1, g[1] - (1 if g[1] >= hi - 1 else 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] in (mat, "autumn_amber"):
                    mc.P(px - 1, py, g[0], max(1, g[1] - 1))

    hi_cut = 0.72 if mat == "ginkgo_gold" else 0.54
    mid_hi_cut = 0.26 if mat == "ginkgo_gold" else 0.18
    for (px, py) in lobe_pts:
        nx = ((px // 3) * 3 + 1 - cx) / max(1.0, float(rx))
        ny = ((py // 2) * 2 + 1 - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 2)) % 3
        score = -0.58 * nx - 0.80 * ny + (jag - 1) * 0.16
        t = (
            (hi if sun_crown else hi - 1) if score > hi_cut
            else (hi - 1 if score > mid_hi_cut else (max(2, hi - 2) if score > -0.18 else (max(1, hi - 3) if score > -0.54 else 1)))
        )
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 13, scale=3, amt=0.26)
        ceil_t = hi if (mat != "ginkgo_gold" or score > 0.52) else (hi - 1)
        tone = max(1, min(ceil_t, ct))

        is_bot, is_rt = (px, py + 1) not in lobe_pts, (px + 1, py) not in lobe_pts
        is_top, is_lf = (px, py - 1) not in lobe_pts, (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.28) or (is_rt and nx > 0.36 and ny > -0.05):
            tone = 0 if (ny > 0.60 or (nx > 0.60 and ny > 0.22)) else min(tone, 1)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))

        use_mat = mat
        if amber_accent and 1 <= tone <= 2 and nx > 0.05 and ny > 0.05 and ((px // 3 + py // 2 + seed) % 2 == 0):
            use_mat, tone = "autumn_amber", min(3, tone + 1)
        mc.P(px, py, use_mat, tone)

    peak_t = (hi if sun_crown else hi - 1) if mat != "ginkgo_gold" else (hi if (sun_crown and tone_shift >= 0) else hi - 1)
    shelf_hi = hi - 1 if mat == "ginkgo_gold" else hi
    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 5, 3, min(hi, peak_t + tone_shift)),
        (0, -ry // 2 + 1, 5, 3, min(hi, shelf_hi + tone_shift)),
        (-rx // 2 + 1, 0, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (2, -1, 5, 3, max(2, min(hi, hi - 2 + (0 if mat == "ginkgo_gold" else 1) + tone_shift))),
        (-1, 2, 5, 3, max(2, min(hi - 1, hi - 2 + tone_shift))),
        (rx // 2 - 1, 2, 4, 2, max(1, min(hi - 2, hi - 3 + tone_shift))),
    ]
    for idx, (ox, oy, tw, th, tt) in enumerate(tuft_specs):
        tx, ty = cx + ox, cy + oy
        if (tx, ty) in lobe_pts:
            t_mat = "autumn_amber" if (amber_accent and idx == 5) else mat
            t_val = min(mc.ramp_len(t_mat) - 1, tt + (1 if t_mat == "autumn_amber" else 0))
            paint_tuft(mc, tx, ty, tw, th, t_mat, t_val, shape=seed + idx)
            if 2 <= tt <= hi - 1 and (tx + 1, ty + 2) in lobe_pts:
                paint_tuft(mc, tx + 1, ty + 2, 4, 2, mat, max(1, tt - 1), shape=idx)


def fill_tiny_pinholes(mc: MaterialCanvas, max_y: int) -> None:
    for _ in range(2):
        fills: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, max_y)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                opaque = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if len(opaque) >= 3:
                    best = max(set(opaque), key=opaque.count)
                    fills.append((x, y, best[0], best[1]))
        for x, y, mat, t in fills:
            mc.P(x, y, mat, t)


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                opaque = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if cur not in opaque and len(opaque) >= 3:
                    best = max(set(opaque), key=opaque.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_birch_single(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-tree-birch-single (48x64, 3x4, formClass=A, decal=False)."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_foliage_lobe(mc, 29, 20, 8, 6, mat="lush_green", seed=7, tone_shift=-1, sun_crown=False)
    sculpt_foliage_lobe(mc, 19, 22, 8, 5, mat="lush_green", seed=13, tone_shift=-1, sun_crown=False)

    draw_birch_limb(mc, [(25, 55, 2.3), (30, 58, 1.8), (33, 59, 1.3)], lit_bias=-1)
    draw_birch_limb(mc, [(23.5, 58, 3.4), (22.5, 50, 2.7), (23.0, 41, 2.4), (24.0, 32, 2.1), (23.5, 22, 1.7)])
    draw_birch_limb(mc, [(21.5, 55, 2.5), (17.5, 59, 1.9), (14.5, 60, 1.3)])
    draw_birch_limb(mc, [(24.0, 56, 2.1), (25.5, 60, 1.6)])
    draw_birch_limb(mc, [(23.0, 33, 1.9), (17.5, 26, 1.5), (13.0, 22, 1.2)])
    draw_birch_limb(mc, [(24.0, 30, 1.8), (30.5, 24, 1.5), (35.5, 20, 1.2)], lit_bias=-1)
    draw_birch_limb(mc, [(23.5, 24, 1.6), (20.0, 16, 1.3)])

    add_birch_lenticels_and_collar(
        mc,
        [(51, 0, 1, 3), (48, 0, -1, 3), (45, 0, 1, 4), (42, 0, 0, 3), (39, 0, 1, 3), (36, 0, -1, 2), (33, 0, 1, 3), (29, 0, 0, 2)],
        base_y0=53, base_y1=60,
    )
    paint_tuft(mc, 18, 58, 5, 3, "moss_olive", 3, shape=1)
    paint_tuft(mc, 17, 57, 4, 2, "moss_olive", 5, shape=2)
    paint_tuft(mc, 28, 59, 4, 2, "moss_olive", 2, shape=0)

    for cx, cy, rx, ry, sd, ts, sun in (
        (22, 10, 9, 6, 21, 0, True), (14, 17, 8, 5, 29, 0, True), (32, 17, 8, 6, 37, 0, True),
        (23, 18, 8, 5, 43, 0, True), (12, 25, 7, 5, 53, 0, True), (35, 25, 7, 5, 61, -1, False),
        (24, 25, 7, 4, 67, -1, False),
    ):
        sculpt_foliage_lobe(mc, cx, cy, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    mc.R(20, 21, 2, 2, "birch_cream", 5)
    mc.R(22, 22, 2, 2, "birch_cream", 2)
    mc.R(28, 22, 2, 2, "birch_cream", 4)
    mc.R(29, 23, 2, 2, "birch_cream", 1)
    for tx, ty, tw, th in ((19, 6, 5, 3), (24, 7, 5, 3), (11, 14, 5, 3), (17, 14, 5, 3), (9, 22, 4, 3)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", 6, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=55)
    clean_isolated_speckles(mc)
    mc.foot_shadow(13, 60, 21, h=2, mat="lush_green", t=0)
    return mc


def build_birch_twin(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-tree-birch-twin (48x64, 3x4, formClass=A, decal=False)."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_foliage_lobe(mc, 22, 18, 8, 5, mat="lush_green", seed=11, tone_shift=-1, sun_crown=False)
    sculpt_foliage_lobe(mc, 34, 22, 8, 5, mat="lush_green", seed=17, tone_shift=-1, sun_crown=False)

    draw_birch_limb(mc, [(27.0, 54, 2.2), (31.5, 57, 1.7), (35.0, 58, 1.3)], lit_bias=-1)
    draw_birch_limb(mc, [(25.5, 52, 2.6), (29.5, 44, 2.3), (33.5, 36, 2.0), (36.5, 28, 1.7)], lit_bias=-1)
    draw_birch_limb(mc, [(33.5, 35, 1.5), (29.5, 28, 1.3)], lit_bias=-1)
    draw_birch_limb(mc, [(36.5, 29, 1.5), (41.0, 24, 1.2)], lit_bias=-1)

    draw_birch_limb(mc, [(23.5, 58, 3.8), (23.5, 52, 3.5)])
    draw_birch_limb(mc, [(21.5, 55, 2.5), (17.0, 59, 1.9), (13.5, 60, 1.3)])
    draw_birch_limb(mc, [(24.0, 56, 2.2), (26.0, 60, 1.6)], lit_bias=-1)
    draw_birch_limb(mc, [(22.0, 52, 2.9), (19.0, 44, 2.5), (16.5, 35, 2.2), (15.5, 26, 1.8), (17.0, 18, 1.4)])
    draw_birch_limb(mc, [(16.5, 33, 1.6), (10.5, 26, 1.3)])
    draw_birch_limb(mc, [(16.5, 29, 1.5), (22.0, 22, 1.2)])

    mc.R(24, 49, 2, 4, "oak_bark", 0)
    mc.R(23, 47, 2, 3, "birch_cream", 0)
    add_birch_lenticels_and_collar(
        mc,
        [
            (51, 0, -1, 3), (47, 0, 1, 3), (46, 1, 1, 3), (43, 0, -1, 3), (42, 1, 0, 3),
            (39, 0, 1, 3), (38, 1, 1, 3), (35, 0, 0, 2), (34, 1, -1, 2), (31, 0, 1, 2), (31, 1, 1, 2),
        ],
        base_y0=53, base_y1=60,
    )
    paint_tuft(mc, 18, 58, 6, 3, "moss_olive", 3, shape=1)
    paint_tuft(mc, 17, 57, 4, 2, "moss_olive", 5, shape=2)
    paint_tuft(mc, 28, 57, 4, 2, "moss_olive", 2, shape=0)

    for cx, cy, rx, ry, sd, ts, sun in (
        (17, 10, 9, 6, 71, 0, True), (10, 18, 7, 6, 79, 0, True), (11, 25, 7, 5, 83, -1, False),
        (22, 19, 7, 6, 89, 0, True), (16, 18, 8, 6, 97, 0, True),
        (36, 18, 8, 6, 103, 0, True), (40, 26, 6, 5, 109, -1, False), (32, 26, 7, 5, 113, -1, False),
    ):
        sculpt_foliage_lobe(mc, cx, cy, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    mc.R(17, 22, 2, 2, "birch_cream", 5)
    mc.R(18, 23, 2, 2, "birch_cream", 1)
    mc.R(35, 24, 2, 2, "birch_cream", 4)
    mc.R(36, 25, 2, 2, "birch_cream", 0)
    for tx, ty, tw, th in ((14, 6, 5, 3), (19, 7, 5, 3), (8, 15, 5, 3), (14, 14, 5, 3), (34, 14, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", 6, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=55)
    clean_isolated_speckles(mc)
    mc.foot_shadow(13, 60, 17, h=2, mat="lush_green", t=0)
    mc.foot_shadow(28, 58, 9, h=2, mat="lush_green", t=0)
    return mc


def build_birch_gold(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-tree-birch-gold (48x64, 3x4, formClass=A, decal=False)."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_foliage_lobe(mc, 29, 19, 8, 6, mat="ginkgo_gold", seed=19, tone_shift=-1, sun_crown=False, amber_accent=True)
    sculpt_foliage_lobe(mc, 18, 21, 8, 5, mat="ginkgo_gold", seed=23, tone_shift=-1, sun_crown=False, amber_accent=True)

    draw_birch_limb(mc, [(27.0, 54, 2.3), (31.5, 57, 1.8), (34.5, 58, 1.3)], lit_bias=-1)
    draw_birch_limb(mc, [(24.5, 57, 3.5), (25.5, 49, 2.8), (24.5, 40, 2.5), (23.0, 31, 2.1), (22.0, 21, 1.7)])
    draw_birch_limb(mc, [(22.5, 54, 2.5), (18.5, 58, 1.9), (15.5, 59, 1.3)])
    draw_birch_limb(mc, [(25.0, 55, 2.1), (26.5, 59, 1.6)])
    draw_birch_limb(mc, [(25.0, 37, 1.9), (32.0, 31, 1.6), (36.5, 27, 1.3)], lit_bias=-1)
    draw_birch_limb(mc, [(23.0, 29, 1.8), (15.5, 23, 1.4), (12.0, 20, 1.2)])
    draw_birch_limb(mc, [(23.5, 25, 1.6), (29.5, 19, 1.3)], lit_bias=-1)

    add_birch_lenticels_and_collar(
        mc,
        [
            (50, 0, 1, 3), (47, 0, -1, 3), (44, 0, 1, 4), (41, 0, 0, 3),
            (38, 0, 1, 3), (34, 0, -1, 2), (33, 1, 1, 2), (30, 0, 1, 2), (30, 1, 0, 2),
        ],
        base_y0=52, base_y1=59,
    )
    mc.foot_shadow(15, 58, 19, h=2, mat="oak_bark", t=0)
    mc.foot_shadow(14, 59, 21, h=2, mat="oak_bark", t=0)
    paint_tuft(mc, 20, 57, 5, 2, "moss_olive", 3, shape=1)
    paint_fallen_leaf_mat(mc, 9, 57, 5, "ginkgo_gold", 5, 4, 1, accent_mat="autumn_amber", accent_t=4)
    paint_fallen_leaf_mat(mc, 14, 60, 6, "ginkgo_gold", 5, 4, 1, accent_mat="autumn_amber", accent_t=3)
    paint_fallen_leaf_mat(mc, 26, 60, 6, "ginkgo_gold", 4, 3, 0, accent_mat="autumn_amber", accent_t=3)
    paint_fallen_leaf_mat(mc, 33, 58, 5, "ginkgo_gold", 4, 3, 1, accent_mat="autumn_amber", accent_t=2)
    paint_fallen_leaf_mat(mc, 36, 55, 4, "ginkgo_gold", 4, 3, 1)

    for cx, cy, rx, ry, sd, ts, sun in (
        (22, 10, 10, 6, 31, 0, True), (13, 17, 8, 6, 41, 0, True), (32, 16, 8, 6, 47, 0, True),
        (23, 18, 9, 6, 59, 0, True), (12, 24, 7, 5, 67, 0, True), (36, 25, 7, 5, 73, -1, False),
    ):
        sculpt_foliage_lobe(
            mc, cx, cy, rx, ry, mat="ginkgo_gold", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun, amber_accent=True
        )

    mc.R(20, 22, 2, 2, "birch_cream", 6)
    mc.R(22, 23, 2, 2, "birch_cream", 2)
    mc.R(31, 23, 2, 2, "birch_cream", 4)
    mc.R(32, 24, 2, 2, "birch_cream", 1)
    for tx, ty, tw, th in ((18, 6, 5, 3), (24, 7, 5, 3), (10, 14, 5, 3), (17, 14, 5, 3), (30, 12, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "ginkgo_gold", 5, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=61)
    clean_isolated_speckles(mc)
    return mc


def build_ginkgo_young(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-tree-ginkgo-young (32x48, 2x3, formClass=A, decal=False)."""
    mc = MaterialCanvas(32, 48, ramps)
    sculpt_foliage_lobe(mc, 16, 25, 9, 5, mat="ginkgo_gold", seed=15, tone_shift=-1, sun_crown=False, fan_notched=True)

    draw_furrowed_bark(mc, [(17.5, 41, 2.0), (21.0, 43, 1.5)], lit_bias=-1)
    draw_furrowed_bark(mc, [(15.5, 43, 3.2), (15.5, 37, 2.7), (15.5, 29, 2.2), (15.5, 19, 1.7)])
    draw_furrowed_bark(mc, [(13.8, 41, 2.2), (10.2, 44, 1.5)])
    draw_furrowed_bark(mc, [(15.0, 32, 1.6), (10.5, 28, 1.2)])
    draw_furrowed_bark(mc, [(16.5, 32, 1.6), (21.0, 28, 1.2)], lit_bias=-1)
    mc.VL(16, 32, 10, "oak_bark", 1)
    mc.VL(14, 31, 11, "red_cedar", 5)

    mc.foot_shadow(9, 44, 14, h=2, mat="oak_bark", t=0)
    paint_tuft(mc, 12, 43, 4, 2, "moss_olive", 3, shape=1)
    paint_fallen_leaf_mat(mc, 5, 43, 4, "ginkgo_gold", 5, 4, 1)
    paint_fallen_leaf_mat(mc, 21, 44, 5, "ginkgo_gold", 4, 3, 0)

    for cx, cy, rx, ry, sd, ts, sun in (
        (10, 26, 6, 5, 33, 0, True), (22, 26, 6, 5, 39, -1, False), (16, 27, 6, 5, 45, 0, True),
        (12, 18, 6, 5, 55, 0, True), (20, 18, 6, 5, 63, 0, False), (15, 19, 6, 4, 71, 0, True),
        (15, 10, 6, 5, 85, 0, True),
    ):
        sculpt_foliage_lobe(
            mc, cx, cy, rx, ry, mat="ginkgo_gold", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun, fan_notched=True
        )

    mc.R(15, 22, 2, 2, "red_cedar", 4)
    mc.R(16, 23, 2, 2, "oak_bark", 1)
    for tx, ty, tw, th in ((15, 5, 4, 3), (13, 7, 5, 3), (10, 15, 5, 3), (8, 23, 5, 3), (14, 16, 4, 2)):
        paint_tuft(mc, tx, ty, tw, th, "ginkgo_gold", 5, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=45)
    clean_isolated_speckles(mc)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-tree-birch-single": build_birch_single,
        "bd-eco-tree-birch-twin": build_birch_twin,
        "bd-eco-tree-birch-gold": build_birch_gold,
        "bd-eco-tree-ginkgo-young": build_ginkgo_young,
    }
    for sprite_id, builder in targets.items():
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / f"{sprite_id}.png")
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
