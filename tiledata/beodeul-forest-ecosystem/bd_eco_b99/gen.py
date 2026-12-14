#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem variant micro-batch bd_eco_b99 (6 sprites).

Siblings (-v2 & -v3) for:
  - bd-eco-tree-birch-twin  (base: bd_eco_b35/pieces/bd-eco-tree-birch-twin.png)
  - bd-eco-tree-birch-gold  (base: bd_eco_b35/pieces/bd-eco-tree-birch-gold.png)
  - bd-eco-tree-ginkgo-tall (base: bd_eco_b36/pieces/bd-eco-tree-ginkgo-tall.png)

Craft rules:
  - OPRN v5 + Derek Yu v3.1 jagged stepped 2-5px Keyaki / ginkgo fan leaf-tuft shelves.
  - Strict 45-deg top-left sunlight (open sunlit top-left crowns, zero dark top-left outline).
  - Zero horizontal mirroring, zero smooth blob()/ellipse lollipop domes, zero #000000,
    zero semi-transparent alpha, zero 1px salt-and-pepper noise.
  - Exact 16x16 transparent cell-mask enforcement against basePng (`fitsWhereBaseFits`).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

ECO_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem"
PALETTE_PATH = ECO_DIR / "palette_beodeul_ecosystem_v2.json"
OUT_DIR = ECO_DIR / "bd_eco_b99/pieces"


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
            elif w >= 5 and h == 2 and ((dy == 0 and dx == w - 1) or (dy == 1 and dx == 0)) and shape % 2 == 0:
                continue
            mc.P(x0 + dx, y0 + dy, mat, tone)


def paint_fan_tuft(mc: MaterialCanvas, cx: int, cy: int, mat: str, t: int, flip: bool = False) -> None:
    """Paint a stepped 5x4 ginkgo fan-leaf cluster with notched fan margin."""
    rows = [(-2, -1, 1, 2), (-2, -1, 0, 1, 2), (-1, 0, 1), (0, 1) if not flip else (-1, 0)]
    for dy, xs in enumerate(rows):
        for ox in xs:
            mc.P(cx + (-ox if flip else ox), cy - 2 + dy, mat, t if dy < 3 else max(1, t - 1))


def paint_fallen_leaf_mat(
    mc: MaterialCanvas,
    x0: int,
    y0: int,
    w: int,
    mat: str,
    hi_t: int,
    mid_t: int,
    rim_t: int,
    accent_mat: str | None = None,
    accent_t: int = 3,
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


def paint_fallen_leaf_pad(mc: MaterialCanvas, cx: int, cy: int, w: int, mat: str, t_top: int, t_rim: int) -> None:
    """Paint a flat 2:1 foreshortened horizontal golden ginkgo fallen-leaf mat on ground."""
    x0 = cx - w // 2
    mc.HL(x0 + 1, cy, max(2, w - 2), mat, t_top)
    mc.HL(x0, cy + 1, w, mat, max(1, t_top - 1))
    mc.HL(x0 + 1, cy + 2, max(2, w - 2), mat, t_rim)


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


def draw_oak_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    mat: str = "oak_bark",
    max_tone: int = 4,
    lit_bias: int = 0,
    dark_right: bool = True,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical ginkgo trunk, bough, or root flare."""
    hi = min(mc.ramp_len(mat) - 1, max_tone)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.6), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.65)), int(math.ceil(cy + rad * 0.65))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.9, rad)
                    ny = (py - cy) / max(0.75, rad * 0.7)
                    if nx * nx + ny * ny > 1.05:
                        continue
                    rel = (px - ix0) / span
                    plate = ((py // 4) + (px // 2)) % 3
                    if rel < 0.26:
                        tone = hi + lit_bias
                    elif rel < 0.56:
                        tone = (hi if (plate == 0 and rel < 0.40) else hi - 1) + lit_bias
                    elif rel < 0.80:
                        tone = max(1, hi - 2) + min(0, lit_bias)
                    else:
                        tone = 0 if dark_right else 1
                    mc.P(px, py, mat, max(0, min(hi, tone)))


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
    amber_accent: bool = False,
    outer_bottom: bool = True,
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
                if g and g[0] in (mat, "autumn_amber"):
                    mc.P(px, py - 1, g[0], max(1, g[1] - (1 if g[1] >= hi - 1 else 2)))
            if (px - 1, py) not in lobe_pts and mc.on(px - 1, py) and py > cy - 1:
                g = mc.get(px - 1, py)
                if g and g[0] in (mat, "autumn_amber"):
                    mc.P(px - 1, py, g[0], max(1, g[1] - 1))

    hi_cut = 0.72 if (mat == "ginkgo_gold" and amber_accent) else 0.55
    mid_hi_cut = 0.26 if (mat == "ginkgo_gold" and amber_accent) else 0.18
    for (px, py) in lobe_pts:
        nx = ((px // 3) * 3 + 1 - cx) / max(1.0, float(rx))
        ny = ((py // 2) * 2 + 1 - cy) / max(1.0, float(ry))
        jag = (((px + seed) // 3) * 2 + (py // 2)) % 3
        score = -0.58 * nx - 0.80 * ny + (jag - 1) * 0.16
        t = (
            (hi if sun_crown else hi - 1)
            if score > hi_cut
            else (
                hi - 1
                if score > mid_hi_cut
                else (max(2, hi - 2) if score > -0.20 else (max(1, hi - 3) if score > -0.56 else 1))
            )
        )
        _, ct = tex_cluster(px, py, mat, t + tone_shift, s=seed + 13, scale=3, amt=0.25)
        ceil_t = hi if (not amber_accent or score > 0.52) else (hi - 1)
        tone = max(1, min(ceil_t, ct))

        is_bot, is_rt = (px, py + 1) not in lobe_pts, (px + 1, py) not in lobe_pts
        is_top, is_lf = (px, py - 1) not in lobe_pts, (px - 1, py) not in lobe_pts
        if (is_bot and ny > 0.28) or (is_rt and nx > 0.36 and ny > -0.05):
            if outer_bottom and (ny > 0.60 or (nx > 0.60 and ny > 0.22)):
                tone = 0
            else:
                tone = min(tone, 1 if outer_bottom else 2)
        elif (is_top or is_lf) and nx <= 0.22 and ny <= 0.22:
            tone = max(tone, (hi - 1) if sun_crown else max(2, hi - 2))

        use_mat = mat
        if amber_accent and 1 <= tone <= 2 and nx > 0.05 and ny > 0.05 and ((px // 3 + py // 2 + seed) % 2 == 0):
            use_mat, tone = "autumn_amber", min(3, tone + 1)
        mc.P(px, py, use_mat, tone)

    peak_t = (hi if sun_crown else hi - 1) if not amber_accent else (hi if (sun_crown and tone_shift >= 0) else hi - 1)
    shelf_hi = hi - 1 if amber_accent else hi
    tuft_specs = [
        (-rx // 2 + 2, -ry // 2 + 1, 5, 3, min(hi, peak_t + tone_shift)),
        (0, -ry // 2 + 1, 5, 3, min(hi, shelf_hi + tone_shift)),
        (-rx // 2 + 1, 0, 5, 3, max(2, min(hi, hi - 1 + tone_shift))),
        (2, -1, 5, 3, max(2, min(hi, hi - 2 + (0 if amber_accent else 1) + tone_shift))),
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
    """Close accidental 1-2px interior canopy pinholes."""
    for _ in range(3):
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


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    """Eliminate accidental 1px isolated alpha pixels and 1px single-tone confetti islands."""
    for _ in range(2):
        for y in range(mc.h):
            for x in range(mc.w):
                if mc.on(x, y) and not any(mc.on(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
                    mc.P(x, y, None)

        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                opaque = [
                    g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None
                ]
                if cur not in opaque and len(opaque) >= 3:
                    best = max(set(opaque), key=opaque.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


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

    clean_isolated_speckles(mc)
    out_im = mc.to_image()
    for rx, ry in empty_cells:
        out_im.paste((0, 0, 0, 0), (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16))

    for rx, ry in empty_cells:
        box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
        assert out_im.crop(box).getchannel("A").getextrema()[1] == 0, f"Cell {(rx, ry)} leaked pixels in {out_path.name}"
    for rx, ry in occupied_cells:
        box = (rx * 16, ry * 16, (rx + 1) * 16, (ry + 1) * 16)
        assert out_im.crop(box).getchannel("A").getextrema()[1] > 0, f"Cell {(rx, ry)} empty in {out_path.name}"

    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_im.save(out_path)


# ─────────────────────────────────────────────────────────────────────────────
# 1. bd-eco-tree-birch-twin (-v2 & -v3)
#    Base cell mask: [[1, 1, 1], [1, 1, 1], [1, 1, 1], [1, 1, 1]]
# ─────────────────────────────────────────────────────────────────────────────

def build_birch_twin_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Reversed twin dominance (taller dominant right leader + lower sweeping left stem)."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_foliage_lobe(mc, 15, 22, 8, 5, mat="lush_green", seed=13, tone_shift=-1, sun_crown=False)
    sculpt_foliage_lobe(mc, 27, 17, 8, 5, mat="lush_green", seed=19, tone_shift=-1, sun_crown=False)

    # Shared cream root collar (y=51..60) + tall dominant right leader & lower wide-leaning left stem
    draw_birch_limb(mc, [(27.5, 54, 2.3), (32.0, 57, 1.8), (35.5, 58, 1.3)], lit_bias=-1)
    draw_birch_limb(
        mc,
        [(25.5, 52, 2.9), (29.5, 44, 2.5), (32.8, 35, 2.2), (32.2, 25, 1.8), (30.5, 17, 1.4)],
    )
    draw_birch_limb(mc, [(32.5, 31, 1.6), (38.5, 25, 1.3)], lit_bias=-1)
    draw_birch_limb(mc, [(31.5, 27, 1.5), (25.5, 20, 1.2)])

    draw_birch_limb(mc, [(24.0, 58, 3.8), (24.0, 52, 3.5)])
    draw_birch_limb(mc, [(21.5, 55, 2.5), (17.0, 59, 1.9), (13.0, 60, 1.3)])
    draw_birch_limb(mc, [(24.5, 56, 2.2), (26.5, 60, 1.6)], lit_bias=-1)
    draw_birch_limb(mc, [(22.2, 52, 2.6), (18.0, 44, 2.3), (14.5, 36, 2.0), (12.0, 28, 1.7)])
    draw_birch_limb(mc, [(14.5, 35, 1.5), (18.5, 28, 1.3)])
    draw_birch_limb(mc, [(12.2, 29, 1.5), (7.5, 24, 1.2)])

    mc.R(23, 49, 2, 4, "oak_bark", 0)
    mc.R(24, 47, 2, 3, "birch_cream", 0)
    add_birch_lenticels_and_collar(
        mc,
        [
            (51, 0, 1, 3),
            (47, 0, -1, 3),
            (46, 1, 1, 3),
            (43, 0, 1, 3),
            (42, 1, -1, 3),
            (39, 0, 0, 2),
            (38, 1, 1, 3),
            (35, 0, 1, 2),
            (34, 1, 0, 2),
            (30, 1, 1, 2),
        ],
        base_y0=53,
        base_y1=60,
    )
    paint_tuft(mc, 29, 58, 6, 3, "moss_olive", 3, shape=2)
    paint_tuft(mc, 28, 57, 4, 2, "moss_olive", 5, shape=1)
    paint_tuft(mc, 17, 59, 5, 2, "moss_olive", 3, shape=0)

    # High right-center dominant crown + lower airy left & right stepped foliage shelves
    for cx, cy, rx, ry, sd, ts, sun in (
        (30, 9, 9, 6, 73, 0, True),
        (23, 17, 7, 5, 81, 0, True),
        (37, 17, 7, 6, 89, 0, True),
        (36, 25, 7, 5, 97, -1, False),
        (30, 18, 8, 6, 101, 0, True),
        (12, 18, 8, 6, 107, 0, True),
        (8, 26, 6, 5, 113, 0, True),
        (16, 26, 7, 5, 127, -1, False),
    ):
        sculpt_foliage_lobe(mc, cx, cy, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    mc.R(12, 24, 2, 2, "birch_cream", 5)
    mc.R(13, 25, 2, 2, "birch_cream", 1)
    mc.R(30, 22, 2, 2, "birch_cream", 5)
    mc.R(31, 23, 2, 2, "birch_cream", 1)
    for tx, ty, tw, th in ((27, 6, 5, 3), (32, 7, 5, 3), (20, 14, 5, 3), (34, 13, 5, 3), (9, 14, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", 6, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=55)
    clean_isolated_speckles(mc)
    mc.foot_shadow(13, 60, 16, h=2, mat="lush_green", t=0)
    mc.foot_shadow(28, 59, 9, h=2, mat="lush_green", t=0)
    return mc


def build_birch_twin_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Wide-bowed lyrical twin silver birch with inner sub-fork & 3-cluster tiered canopy."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_foliage_lobe(mc, 24, 18, 9, 5, mat="lush_green", seed=15, tone_shift=-1, sun_crown=False)

    # Low basal split with wide-bowing outer twin trunks & inner ascending branch
    draw_birch_limb(mc, [(27.0, 54, 2.3), (31.5, 57, 1.8), (35.5, 58, 1.3)], lit_bias=-1)
    draw_birch_limb(
        mc,
        [(25.2, 53, 2.7), (30.5, 45, 2.4), (33.8, 37, 2.1), (34.5, 28, 1.8), (33.0, 20, 1.4)],
        lit_bias=-1,
    )
    draw_birch_limb(mc, [(33.5, 33, 1.5), (27.5, 24, 1.3)], lit_bias=-1)
    draw_birch_limb(mc, [(34.5, 28, 1.5), (40.5, 23, 1.2)], lit_bias=-1)

    draw_birch_limb(mc, [(23.5, 58, 3.9), (23.5, 53, 3.6)])
    draw_birch_limb(mc, [(21.0, 55, 2.5), (16.5, 59, 1.9), (12.5, 60, 1.3)])
    draw_birch_limb(mc, [(24.0, 56, 2.2), (25.5, 60, 1.6)], lit_bias=-1)
    draw_birch_limb(
        mc,
        [(21.8, 53, 2.8), (17.2, 45, 2.4), (14.5, 37, 2.1), (14.2, 28, 1.8), (15.5, 20, 1.4)],
    )
    # Inner sub-branch rising into central crown spire
    draw_birch_limb(mc, [(15.2, 33, 1.6), (20.5, 24, 1.4), (22.5, 16, 1.2)])
    draw_birch_limb(mc, [(14.2, 29, 1.5), (8.5, 23, 1.2)])

    mc.R(23, 50, 2, 4, "oak_bark", 0)
    mc.R(22, 48, 2, 3, "birch_cream", 0)
    add_birch_lenticels_and_collar(
        mc,
        [
            (51, 0, -1, 3),
            (48, 0, 1, 3),
            (47, 1, 1, 3),
            (44, 0, -1, 3),
            (43, 1, 0, 3),
            (40, 0, 1, 3),
            (39, 1, 1, 3),
            (36, 0, -1, 2),
            (35, 1, -1, 2),
            (32, 0, 1, 2),
            (31, 1, 1, 2),
        ],
        base_y0=53,
        base_y1=60,
    )
    paint_tuft(mc, 16, 58, 6, 3, "moss_olive", 3, shape=1)
    paint_tuft(mc, 15, 57, 4, 2, "moss_olive", 5, shape=2)
    paint_tuft(mc, 23, 58, 5, 2, "slate_stone", 3, shape=0)
    paint_tuft(mc, 31, 57, 5, 2, "moss_olive", 3, shape=2)

    # Symphonic 3-cluster tiered crown (central-left peak + distinct left & right twin canopies)
    for cx, cy, rx, ry, sd, ts, sun in (
        (22, 9, 9, 5, 67, 0, True),
        (11, 16, 8, 5, 75, 0, True),
        (35, 15, 8, 5, 83, 0, True),
        (23, 17, 8, 5, 91, 0, True),
        (12, 24, 8, 5, 99, 0, True),
        (36, 24, 8, 5, 105, -1, False),
        (24, 24, 6, 4, 115, -1, False),
    ):
        sculpt_foliage_lobe(mc, cx, cy, rx, ry, mat="lush_green", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun)

    mc.R(14, 23, 2, 2, "birch_cream", 5)
    mc.R(15, 24, 2, 2, "birch_cream", 1)
    mc.R(33, 23, 2, 2, "birch_cream", 4)
    mc.R(34, 24, 2, 2, "birch_cream", 0)
    for tx, ty, tw, th in ((19, 6, 5, 3), (24, 7, 5, 3), (8, 13, 5, 3), (32, 12, 5, 3), (9, 21, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "lush_green", 6, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=55)
    clean_isolated_speckles(mc)
    mc.foot_shadow(12, 60, 17, h=2, mat="lush_green", t=0)
    mc.foot_shadow(28, 58, 9, h=2, mat="lush_green", t=0)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 2. bd-eco-tree-birch-gold (-v2 & -v3)
#    Base cell mask: [[1, 1, 1], [1, 1, 1], [0, 1, 1], [1, 1, 1]]
#    (y=32..47 strictly keeps rx=0 [x=0..15] empty while occupying rx=1 & rx=2!)
# ─────────────────────────────────────────────────────────────────────────────

def build_birch_gold_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Twin-forked mid-trunk golden birch (forks at y=39 into tall right leader & spreading left limb)."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_foliage_lobe(mc, 18, 21, 8, 5, mat="ginkgo_gold", seed=17, tone_shift=-1, sun_crown=False, amber_accent=True)
    sculpt_foliage_lobe(mc, 31, 19, 8, 6, mat="ginkgo_gold", seed=23, tone_shift=-1, sun_crown=False, amber_accent=True)

    # Single cream base trunk splitting at y=40 into a tall right-ascending stem (entering cell 2,2) & left-ascending stem
    draw_birch_limb(mc, [(26.5, 54, 2.3), (31.5, 57, 1.8), (35.0, 58, 1.3)], lit_bias=-1)
    draw_birch_limb(mc, [(23.0, 57, 3.6), (22.2, 49, 3.0), (23.0, 41, 2.7)])
    draw_birch_limb(mc, [(21.0, 54, 2.5), (17.2, 58, 1.9), (14.5, 59, 1.3)])
    draw_birch_limb(mc, [(23.8, 55, 2.1), (25.2, 59, 1.6)])
    # Tall right fork rising up into high right-center golden crown (crosses x=32..34 at y=32..34)
    draw_birch_limb(mc, [(24.0, 41, 2.1), (29.5, 35, 1.8), (33.0, 29, 1.6), (31.0, 19, 1.3)], lit_bias=-1)
    # Left fork rising steeper inside x>=18 through y=32..40, then flaring left above y=30
    draw_birch_limb(mc, [(22.2, 41, 2.2), (20.2, 33, 1.9), (16.5, 25, 1.5), (12.0, 20, 1.2)])

    add_birch_lenticels_and_collar(
        mc,
        [
            (51, 0, -1, 3),
            (48, 0, 1, 3),
            (45, 0, 0, 4),
            (42, 0, 1, 3),
            (38, 0, -1, 2),
            (37, 1, 1, 2),
            (34, 0, 1, 2),
            (34, 1, 0, 2),
        ],
        base_y0=52,
        base_y1=59,
    )
    mc.foot_shadow(14, 58, 20, h=2, mat="oak_bark", t=0)
    mc.foot_shadow(13, 59, 22, h=2, mat="oak_bark", t=0)
    paint_tuft(mc, 28, 57, 5, 2, "moss_olive", 3, shape=2)
    paint_fallen_leaf_mat(mc, 8, 56, 5, "ginkgo_gold", 5, 4, 1, accent_mat="autumn_amber", accent_t=4)
    paint_fallen_leaf_mat(mc, 12, 60, 6, "ginkgo_gold", 5, 4, 1, accent_mat="autumn_amber", accent_t=3)
    paint_fallen_leaf_mat(mc, 24, 60, 6, "ginkgo_gold", 4, 3, 0, accent_mat="autumn_amber", accent_t=3)
    paint_fallen_leaf_mat(mc, 32, 59, 6, "ginkgo_gold", 4, 3, 1, accent_mat="autumn_amber", accent_t=2)
    paint_fallen_leaf_mat(mc, 36, 55, 4, "ginkgo_gold", 4, 3, 1)

    # Asymmetric golden-amber autumn crown peaking right-of-center (left lobes strictly y<=29)
    for cx, cy, rx, ry, sd, ts, sun in (
        (29, 9, 10, 6, 33, 0, True),
        (15, 16, 8, 5, 43, 0, True),
        (36, 17, 8, 6, 51, 0, True),
        (24, 18, 8, 5, 61, 0, True),
        (11, 23, 7, 5, 69, 0, True),
        (36, 25, 7, 5, 79, -1, False),
    ):
        sculpt_foliage_lobe(
            mc, cx, cy, rx, ry, mat="ginkgo_gold", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun, amber_accent=True
        )

    mc.R(16, 23, 2, 2, "birch_cream", 6)
    mc.R(18, 24, 2, 2, "birch_cream", 2)
    mc.R(31, 23, 2, 2, "birch_cream", 5)
    mc.R(32, 24, 2, 2, "birch_cream", 1)
    for tx, ty, tw, th in ((25, 6, 5, 3), (31, 7, 5, 3), (12, 13, 5, 3), (21, 14, 5, 3), (34, 13, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "ginkgo_gold", 5, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=61)
    clean_isolated_speckles(mc)
    return mc


def build_birch_gold_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Graceful S-curved single-bole golden birch with high left spire & drooping lower-right golden cluster."""
    mc = MaterialCanvas(48, 64, ramps)
    sculpt_foliage_lobe(mc, 24, 19, 9, 5, mat="ginkgo_gold", seed=21, tone_shift=-1, sun_crown=False, amber_accent=True)

    # S-curved cream bole (no low right fork — clean single trunk up to y=29, low drooping right foliage touches y=32)
    draw_birch_limb(mc, [(27.5, 54, 2.3), (32.0, 57, 1.8), (35.5, 58, 1.3)], lit_bias=-1)
    draw_birch_limb(
        mc,
        [(25.5, 57, 3.5), (27.0, 48, 2.8), (25.2, 39, 2.5), (22.5, 30, 2.2), (21.5, 22, 1.7)],
    )
    draw_birch_limb(mc, [(23.0, 54, 2.5), (18.5, 58, 1.9), (15.0, 59, 1.3)])
    draw_birch_limb(mc, [(25.5, 55, 2.1), (27.0, 59, 1.6)])
    # High crown forks at y=29 (distinct from v1 & v2!)
    draw_birch_limb(mc, [(23.2, 29, 1.8), (31.5, 25, 1.5), (36.5, 24, 1.2)], lit_bias=-1)
    draw_birch_limb(mc, [(22.0, 28, 1.8), (15.0, 22, 1.5), (11.5, 19, 1.2)])
    draw_birch_limb(mc, [(21.5, 23, 1.6), (18.0, 14, 1.3)])

    add_birch_lenticels_and_collar(
        mc,
        [
            (50, 0, 1, 3),
            (47, 0, -1, 4),
            (44, 0, 1, 3),
            (41, 0, -1, 3),
            (38, 0, 1, 3),
            (35, 0, 0, 3),
            (32, 0, -1, 2),
        ],
        base_y0=52,
        base_y1=59,
    )
    mc.foot_shadow(15, 58, 20, h=2, mat="oak_bark", t=0)
    mc.foot_shadow(14, 59, 22, h=2, mat="oak_bark", t=0)
    paint_tuft(mc, 19, 57, 5, 2, "moss_olive", 4, shape=1)
    paint_tuft(mc, 29, 57, 4, 2, "moss_olive", 2, shape=0)
    paint_fallen_leaf_mat(mc, 9, 58, 5, "ginkgo_gold", 5, 4, 1, accent_mat="autumn_amber", accent_t=4)
    paint_fallen_leaf_mat(mc, 16, 60, 6, "ginkgo_gold", 5, 4, 1, accent_mat="autumn_amber", accent_t=3)
    paint_fallen_leaf_mat(mc, 28, 60, 6, "ginkgo_gold", 4, 3, 0, accent_mat="autumn_amber", accent_t=3)
    paint_fallen_leaf_mat(mc, 35, 57, 5, "ginkgo_gold", 4, 3, 1, accent_mat="autumn_amber", accent_t=2)

    # Multi-tiered golden shelves: high left-center spire + upper-right tier + drooping lower-right golden cluster (y<=33)
    for cx, cy, rx, ry, sd, ts, sun in (
        (17, 9, 9, 6, 37, 0, True),
        (31, 14, 8, 5, 45, 0, True),
        (22, 17, 8, 5, 55, 0, True),
        (12, 22, 8, 5, 65, 0, True),
        (36, 27, 7, 6, 77, -1, False),
        (23, 24, 7, 4, 85, -1, False),
    ):
        sculpt_foliage_lobe(
            mc, cx, cy, rx, ry, mat="ginkgo_gold", seed=sd, tone_shift=ts, crevice_top=True, sun_crown=sun, amber_accent=True
        )

    mc.R(16, 22, 2, 2, "birch_cream", 6)
    mc.R(18, 23, 2, 2, "birch_cream", 2)
    mc.R(31, 24, 2, 2, "birch_cream", 4)
    mc.R(32, 25, 2, 2, "birch_cream", 1)
    for tx, ty, tw, th in ((14, 6, 5, 3), (19, 7, 5, 3), (28, 11, 5, 3), (9, 19, 5, 3), (19, 14, 5, 3)):
        paint_tuft(mc, tx, ty, tw, th, "ginkgo_gold", 5, shape=tx + ty)

    fill_tiny_pinholes(mc, max_y=61)
    clean_isolated_speckles(mc)
    return mc


# ─────────────────────────────────────────────────────────────────────────────
# 3. bd-eco-tree-ginkgo-tall (-v2 & -v3)
#    Base cell mask: [[1, 1, 1], [1, 1, 1], [1, 1, 1], [1, 1, 1]]
# ─────────────────────────────────────────────────────────────────────────────

def build_ginkgo_tall_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B: Asymmetric wind-swept golden ginkgo spire peaking left-center + visible lower-left fork bough."""
    mc = MaterialCanvas(48, 64, ramps)

    # 1. Back arc of flat 2:1 foreshortened golden fallen-leaf ring behind flared roots
    for lx, ly, lw, tt, tr in ((13, 55, 6, 4, 2), (20, 54, 7, 3, 1), (29, 54, 6, 3, 1), (35, 55, 6, 2, 1)):
        paint_fallen_leaf_pad(mc, lx, ly, lw, "ginkgo_gold", tt, tr)

    # 2. Shaded back canopy lobes
    sculpt_foliage_lobe(mc, 26, 27, 10, 6, mat="ginkgo_gold", seed=9, tone_shift=-1, sun_crown=False)
    sculpt_foliage_lobe(mc, 23, 18, 9, 6, mat="ginkgo_gold", seed=15, tone_shift=-1, sun_crown=False)

    # 3. Gracefully leaning grooved ginkgo trunk + clearly visible lower-left fork limb
    draw_oak_limb(mc, [(25.5, 54, 2.4), (31.0, 57, 1.8), (35.5, 58, 1.3)], lit_bias=-1)
    draw_oak_limb(
        mc,
        [(22.5, 57, 3.8), (24.5, 49, 3.3), (25.8, 40, 2.9), (24.0, 30, 2.4), (21.0, 20, 1.9)],
    )
    draw_oak_limb(mc, [(20.5, 54, 2.6), (15.5, 57, 1.9), (11.5, 58, 1.3)])
    draw_oak_limb(mc, [(23.0, 55, 2.3), (24.5, 59, 1.7)], lit_bias=-1)
    # Prominent lower-left ascending limb visible beneath the left fan shelf
    draw_oak_limb(mc, [(24.5, 45, 2.3), (17.0, 40, 1.9), (11.5, 36, 1.5)])
    draw_oak_limb(mc, [(25.8, 37, 2.1), (33.5, 32, 1.7), (38.0, 29, 1.3)], lit_bias=-1)
    mc.R(25, 46, 2, 4, "oak_bark", 0)

    # 4. Asymmetric foreground crescent of flat 2:1 golden fallen-leaf pads
    for lx, ly, lw, tt, tr in (
        (10, 57, 6, 5, 2),
        (15, 59, 7, 5, 2),
        (22, 59, 6, 4, 2),
        (29, 59, 7, 4, 1),
        (35, 58, 6, 3, 1),
        (38, 56, 5, 3, 1),
    ):
        paint_fallen_leaf_pad(mc, lx, ly, lw, "ginkgo_gold", tt, tr)

    # 5. Asymmetric flame spire peaking left-of-center + raised left fan shelf revealing the fork bough
    sculpt_foliage_lobe(mc, 36, 36, 8, 5, mat="ginkgo_gold", seed=19, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_foliage_lobe(mc, 10, 32, 8, 5, mat="ginkgo_gold", seed=25, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_foliage_lobe(mc, 26, 36, 8, 5, mat="ginkgo_gold", seed=31, tone_shift=0, crevice_top=True, sun_crown=True)

    sculpt_foliage_lobe(
        mc, 34, 25, 9, 6, mat="ginkgo_gold", seed=39, tone_shift=-1, crevice_top=True, sun_crown=False, outer_bottom=False
    )
    sculpt_foliage_lobe(
        mc, 13, 22, 8, 6, mat="ginkgo_gold", seed=45, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False
    )
    sculpt_foliage_lobe(
        mc, 24, 25, 9, 6, mat="ginkgo_gold", seed=51, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False
    )

    sculpt_foliage_lobe(
        mc, 30, 15, 8, 6, mat="ginkgo_gold", seed=57, tone_shift=0, crevice_top=True, sun_crown=False, outer_bottom=False
    )
    sculpt_foliage_lobe(
        mc, 15, 13, 8, 6, mat="ginkgo_gold", seed=63, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False
    )
    sculpt_foliage_lobe(
        mc, 19, 8, 8, 6, mat="ginkgo_gold", seed=71, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False
    )

    for fx, fy, ft, flp in (
        (17, 4, 5, False),
        (11, 11, 5, False),
        (8, 20, 5, False),
        (5, 30, 5, False),
        (22, 12, 5, True),
        (28, 12, 4, True),
        (39, 23, 3, True),
        (40, 35, 2, True),
    ):
        paint_fan_tuft(mc, fx, fy, "ginkgo_gold", ft, flip=flp)
    mc.R(18, 32, 3, 2, "oak_bark", 2)
    mc.R(19, 33, 3, 2, "oak_bark", 0)

    fill_tiny_pinholes(mc, max_y=48)
    clean_isolated_speckles(mc)
    mc.foot_shadow(11, 60, 25, h=2, mat="oak_bark", t=0)
    return mc


def build_ginkgo_tall_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C: Ancient twin-leader temple ginkgo with 4 horizontal pagoda fan-leaf decks & right-center crest."""
    mc = MaterialCanvas(48, 64, ramps)

    # 1. Back arc of flat 2:1 foreshortened golden fallen-leaf ring
    for lx, ly, lw, tt, tr in ((12, 55, 6, 4, 2), (18, 54, 6, 3, 1), (29, 54, 7, 3, 1), (36, 55, 6, 2, 1)):
        paint_fallen_leaf_pad(mc, lx, ly, lw, "ginkgo_gold", tt, tr)

    # 2. Shaded interior back canopy bridging twin leaders
    sculpt_foliage_lobe(mc, 24, 31, 11, 6, mat="ginkgo_gold", seed=11, tone_shift=-1, sun_crown=False)
    sculpt_foliage_lobe(mc, 24, 20, 10, 6, mat="ginkgo_gold", seed=17, tone_shift=-1, sun_crown=False)

    # 3. Broad ancient temple trunk dividing into twin ascending leaders + mossy root buttress
    draw_oak_limb(mc, [(27.0, 54, 2.5), (32.5, 57, 1.9), (36.5, 58, 1.3)], lit_bias=-1)
    draw_oak_limb(mc, [(24.0, 57, 4.1), (24.0, 48, 3.6), (24.0, 40, 3.2)])
    draw_oak_limb(mc, [(21.0, 54, 2.7), (15.5, 57, 2.0), (11.5, 58, 1.3)])
    draw_oak_limb(mc, [(24.0, 55, 2.3), (25.5, 59, 1.7)], lit_bias=-1)
    # Twin ascending leaders splitting at y=40
    draw_oak_limb(mc, [(22.5, 40, 2.4), (17.5, 32, 2.0), (17.0, 21, 1.6)])
    draw_oak_limb(mc, [(25.5, 40, 2.4), (30.5, 32, 2.0), (29.5, 19, 1.6)], lit_bias=-1)
    mc.R(24, 46, 2, 5, "oak_bark", 0)
    paint_tuft(mc, 18, 56, 5, 2, "moss_olive", 3, shape=1)

    # 4. Foreground golden fallen-leaf ring around wide temple roots
    for lx, ly, lw, tt, tr in (
        (9, 57, 6, 5, 2),
        (15, 58, 7, 5, 2),
        (21, 59, 6, 4, 2),
        (28, 59, 7, 4, 1),
        (34, 58, 7, 3, 1),
        (39, 57, 5, 3, 1),
    ):
        paint_fallen_leaf_pad(mc, lx, ly, lw, "ginkgo_gold", tt, tr)

    # 5. Four pagoda-like horizontal golden fan-leaf decks culminating in a right-of-center crest
    sculpt_foliage_lobe(mc, 37, 36, 8, 5, mat="ginkgo_gold", seed=21, tone_shift=-1, crevice_top=True, sun_crown=False)
    sculpt_foliage_lobe(mc, 11, 36, 8, 5, mat="ginkgo_gold", seed=27, tone_shift=0, crevice_top=True, sun_crown=True)
    sculpt_foliage_lobe(mc, 24, 38, 8, 5, mat="ginkgo_gold", seed=33, tone_shift=0, crevice_top=True, sun_crown=True)

    sculpt_foliage_lobe(
        mc, 35, 26, 9, 6, mat="ginkgo_gold", seed=41, tone_shift=-1, crevice_top=True, sun_crown=False, outer_bottom=False
    )
    sculpt_foliage_lobe(
        mc, 13, 26, 9, 6, mat="ginkgo_gold", seed=47, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False
    )
    sculpt_foliage_lobe(
        mc, 24, 27, 9, 5, mat="ginkgo_gold", seed=53, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False
    )

    sculpt_foliage_lobe(
        mc, 32, 17, 8, 6, mat="ginkgo_gold", seed=59, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False
    )
    sculpt_foliage_lobe(
        mc, 16, 16, 8, 6, mat="ginkgo_gold", seed=65, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False
    )
    sculpt_foliage_lobe(
        mc, 26, 9, 9, 6, mat="ginkgo_gold", seed=73, tone_shift=0, crevice_top=True, sun_crown=True, outer_bottom=False
    )

    for fx, fy, ft, flp in (
        (24, 4, 5, False),
        (13, 13, 5, False),
        (8, 23, 5, False),
        (6, 34, 4, False),
        (21, 14, 5, False),
        (30, 13, 4, True),
        (40, 24, 3, True),
        (41, 35, 2, True),
    ):
        paint_fan_tuft(mc, fx, fy, "ginkgo_gold", ft, flip=flp)

    # Peek-through twin-leader bark fork inside lower canopy
    mc.R(22, 33, 2, 3, "oak_bark", 2)
    mc.R(24, 33, 2, 3, "oak_bark", 0)

    fill_tiny_pinholes(mc, max_y=48)
    clean_isolated_speckles(mc)
    mc.foot_shadow(11, 60, 26, h=2, mat="oak_bark", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = [
        ("bd-eco-tree-birch-twin-v2", build_birch_twin_v2, ECO_DIR / "bd_eco_b35/pieces/bd-eco-tree-birch-twin.png"),
        ("bd-eco-tree-birch-twin-v3", build_birch_twin_v3, ECO_DIR / "bd_eco_b35/pieces/bd-eco-tree-birch-twin.png"),
        ("bd-eco-tree-birch-gold-v2", build_birch_gold_v2, ECO_DIR / "bd_eco_b35/pieces/bd-eco-tree-birch-gold.png"),
        ("bd-eco-tree-birch-gold-v3", build_birch_gold_v3, ECO_DIR / "bd_eco_b35/pieces/bd-eco-tree-birch-gold.png"),
        ("bd-eco-tree-ginkgo-tall-v2", build_ginkgo_tall_v2, ECO_DIR / "bd_eco_b36/pieces/bd-eco-tree-ginkgo-tall.png"),
        ("bd-eco-tree-ginkgo-tall-v3", build_ginkgo_tall_v3, ECO_DIR / "bd_eco_b36/pieces/bd-eco-tree-ginkgo-tall.png"),
    ]
    for sprite_id, builder, base_png in targets:
        canvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        save_with_base_cell_mask(canvas, out_path, base_png)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
