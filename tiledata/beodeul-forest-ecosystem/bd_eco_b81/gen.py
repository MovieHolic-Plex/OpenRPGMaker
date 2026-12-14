#!/usr/bin/env python3
"""OPRN v5 + Derek Yu v3.1 generator for beodeul_city micro-batch bd_eco_b81 (4 sprites).

Targets:
  - bd-eco-bush-autumn-sumac.png    (32x32, 2x2, formClass=A, decal=False)
  - bd-eco-bush-elderberry-dark.png (32x32, 2x2, formClass=A, decal=False)
  - bd-eco-fern-autumn-bronze.png   (32x32, 2x2, formClass=A, decal=False)
  - bd-eco-fern-royal-tall.png      (48x32, 3x2, formClass=A, decal=False)
"""
from __future__ import annotations

import sys
from pathlib import Path
from typing import Sequence

sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

REPO = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
PALETTE_PATH = REPO / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO / "tiledata/beodeul-forest-ecosystem/bd_eco_b81/pieces"


def paint_pad(
    mc: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int, *, notch: int = 15, seed: int = 0, cluster: bool = False
) -> None:
    """Paint a stepped 2-6px chunky pixel shelf with notched corners (zero smooth radial domes)."""
    hi = mc.ramp_len(mat) - 1
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if ((notch & 1) and dx == 0 and dy == 0) or ((notch & 2) and dx == w - 1 and dy == 0):
                    continue
                if ((notch & 4) and dx == 0 and dy == h - 1) or ((notch & 8) and dx == w - 1 and dy == h - 1):
                    continue
            px, py = x + dx, y + dy
            tone = max(1, min(hi, tex_cluster(px, py, mat, t, s=seed + 13, scale=3, amt=0.24)[1])) if cluster else t
            mc.P(px, py, mat, tone)


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, tone: int, *, shape: int = 0) -> None:
    """Crisp diamond-stepped 3-7px Keyaki leaf-tuft cluster with organic leaf notches."""
    w, h = max(3, w), max(2, h)
    x0, y0 = cx - w // 2, cy - h // 2
    if h >= 3:
        paint_pad(mc, x0, y0 + 1, w, max(2, h - 2), mat, tone, notch=15)
        paint_pad(mc, x0 + 1, y0, max(2, w - 2), h, mat, tone, notch=5 if shape % 2 == 0 else 10)
    else:
        paint_pad(mc, x0, y0, w, h, mat, tone, notch=0)


def darken_pocket(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, drop: int = 2, floor: int = 0) -> None:
    """Carve an inter-lobe 3/4 occlusion crease onto existing opaque foliage pixels."""
    for dy in range(h):
        for dx in range(w):
            cur = mc.get(x + dx, y + dy)
            if cur is not None:
                mc.P(x + dx, y + dy, cur[0], max(floor, cur[1] - drop))


def draw_woody_stem(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, mat: str = "oak_bark", lit: bool = True) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical woody stem at the shrub base."""
    for dy in range(h):
        for dx in range(w):
            t = (3 if lit else 2) if dx == 0 else ((2 if lit else 1) if dx < w - 1 else 0)
            mc.P(x + dx, y + dy, mat, t)


def hug_foot_shadow(mc: MaterialCanvas, x0: int, x1: int, y_min: int, *, mat: str = "oak_foliage", t: int = 0) -> None:
    """Paint a grounded 1-2px contact shadow strictly hugging the bottom opaque silhouette (no floating bridges)."""
    drops: list[tuple[int, int]] = []
    for x in range(max(1, x0), min(mc.w - 1, x1)):
        bot = -1
        for y in range(y_min, mc.h - 2):
            if mc.on(x, y):
                bot = y
        if bot >= y_min:
            drops.append((x, bot))
    for x, bot in drops:
        if bot + 1 < mc.h and not mc.on(x, bot + 1):
            mc.P(x, bot + 1, mat, t)
        if bot + 2 < mc.h and not mc.on(x, bot + 2) and x0 + 2 <= x < x1 - 2:
            mc.P(x, bot + 2, mat, t)


def polish_canvas(mc: MaterialCanvas, y_max: int) -> None:
    """Close accidental 1px interior pinholes and remove any isolated 1px single-tone confetti."""
    for _ in range(2):
        holes: list[tuple[int, int, str, int]] = []
        for y in range(1, min(mc.h - 1, y_max)):
            for x in range(1, mc.w - 1):
                if mc.on(x, y):
                    continue
                valid = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid_g = [g for g in valid if g is not None]
                if len(valid_g) >= 3:
                    best = max(set(valid_g), key=valid_g.count)
                    holes.append((x, y, best[0], best[1]))
        for x, y, mat, t in holes:
            mc.P(x, y, mat, t)
    for _ in range(2):
        specks: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs = [mc.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid_g = [g for g in nbs if g is not None]
                if len(valid_g) >= 3 and all(g != cur for g in valid_g):
                    best = max(set(valid_g), key=valid_g.count)
                    specks.append((x, y, best[0], best[1]))
        for x, y, mat, t in specks:
            mc.P(x, y, mat, t)


def sculpt_shrub_lobe(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    base_mat: str,
    sun_mat: str,
    shaded: bool = False,
    sun_crown: bool = True,
    seed: int = 0,
) -> None:
    """Sculpt one multi-shelf jagged 3/4 shrub lobe from overlapping 3-6px leaf tufts (open top-left sel-out)."""
    nb, ns = mc.ramp_len(base_mat), mc.ramp_len(sun_mat)
    tw, th = max(4, int(round(rx * 0.85))), max(3, int(round(ry * 0.82)))

    paint_tuft(mc, cx + rx // 2, cy + ry - 1, tw, th, base_mat, 0, shape=seed + 1)
    paint_tuft(mc, cx + rx - 1, cy + ry // 3, tw - 1, th, base_mat, 1 if not shaded else 0, shape=seed + 2)
    paint_tuft(mc, cx - rx // 3, cy + ry - 1, tw, th - 1, base_mat, 1, shape=seed + 3)

    t_lo = max(1, nb - 5) if shaded else max(2, nb - 4)
    t_mid = max(2, nb - 4) if shaded else max(3, nb - 3)
    paint_tuft(mc, cx - rx + 2, cy + ry // 3, tw, th, base_mat, t_lo, shape=seed + 4)
    paint_tuft(mc, cx + rx // 3, cy, tw, th, base_mat, t_lo, shape=seed + 5)
    paint_pad(mc, cx - tw // 2, cy - th // 2, tw + 1, th, base_mat, t_mid, notch=15, seed=seed, cluster=True)
    paint_tuft(mc, cx - rx + 2, cy - ry // 4, tw, th - 1, base_mat, t_mid, shape=seed + 6)

    if not shaded:
        paint_tuft(mc, cx - rx // 2, cy - ry // 2, tw, th - 1, base_mat, nb - 2, shape=seed + 7)
        paint_pad(mc, cx - 2, cy - ry, max(3, tw - 1), 3, sun_mat, max(2, ns - 3), notch=10)
        if sun_crown:
            paint_pad(mc, cx - rx // 2 - 2, cy - ry + 1, 4, 2, sun_mat, ns - 2, notch=0)
            mc.R(cx - rx // 2 - 1, cy - ry, 3, 2, sun_mat, ns - 2)
            mc.R(cx - rx // 2 - 1, cy - ry, 2, 1, sun_mat, ns - 1)
    else:
        paint_tuft(mc, cx - rx // 3, cy - ry // 2, tw - 1, th - 1, base_mat, t_mid, shape=seed + 8)
    darken_pocket(mc, cx + 1, cy + 1, 3, 2, drop=1, floor=0 if shaded else 1)


def paint_sumac_cone(mc: MaterialCanvas, x: int, y: int, *, lit: bool = True) -> None:
    """Nestled 4x3 pyramidal crimson-burgundy sumac drupe cluster tucked into leaf shoulders."""
    darken_pocket(mc, x, y + 1, 4, 2, drop=1, floor=0)
    mc.R(x, y + 1, 4, 2, "maple_crimson", 1)
    mc.R(x + 1, y, 2, 2, "maple_crimson", 3 if lit else 2)
    mc.R(x, y + 1, 2, 1, "fungi_berry", 1 if lit else 0)
    mc.R(x + 2, y + 1, 2, 2, "maple_crimson", 0)


def build_bush_autumn_sumac(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-bush-autumn-sumac (32x32): 3/4 low multi-lobed fiery scarlet & amber sumac shrub."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Multi-stemmed 3D cylindrical woody sumac forks peeking cleanly beneath the lower skirt
    draw_woody_stem(mc, 10, 21, 3, 4, mat="red_cedar", lit=True)
    draw_woody_stem(mc, 18, 21, 3, 4, mat="red_cedar", lit=False)

    # 2. Seven Y-staggered 3/4 compound-leaf lobes (fiery maple_crimson body + autumn_amber sunlit crowns)
    sculpt_shrub_lobe(mc, 20, 11, 6, 5, base_mat="maple_crimson", sun_mat="autumn_amber", shaded=True, sun_crown=False, seed=3)
    sculpt_shrub_lobe(mc, 11, 10, 6, 5, base_mat="maple_crimson", sun_mat="autumn_amber", shaded=False, sun_crown=True, seed=9)
    sculpt_shrub_lobe(mc, 24, 16, 5, 5, base_mat="maple_crimson", sun_mat="maple_crimson", shaded=True, sun_crown=False, seed=15)
    sculpt_shrub_lobe(mc, 6, 15, 5, 5, base_mat="maple_crimson", sun_mat="autumn_amber", shaded=False, sun_crown=True, seed=21)
    darken_pocket(mc, 12, 13, 8, 3, drop=2, floor=0)

    sculpt_shrub_lobe(mc, 16, 14, 6, 5, base_mat="maple_crimson", sun_mat="autumn_amber", shaded=False, sun_crown=True, seed=27)
    darken_pocket(mc, 7, 19, 17, 2, drop=2, floor=0)

    sculpt_shrub_lobe(mc, 20, 20, 6, 5, base_mat="maple_crimson", sun_mat="maple_crimson", shaded=False, sun_crown=False, seed=33)
    sculpt_shrub_lobe(mc, 10, 20, 6, 5, base_mat="maple_crimson", sun_mat="autumn_amber", shaded=False, sun_crown=True, seed=39)

    # 3. Jagged pinnate sumac compound-leaf notches (stepped 2-4px organic leaflets, zero blocky tabs)
    paint_tuft(mc, 4, 15, 4, 3, "autumn_amber", 4, shape=1)
    paint_pad(mc, 8, 5, 4, 2, "autumn_amber", 4, notch=2)
    paint_pad(mc, 14, 8, 4, 2, "autumn_amber", 4, notch=2)
    paint_tuft(mc, 26, 18, 4, 3, "maple_crimson", 1, shape=2)
    paint_sumac_cone(mc, 13, 6, lit=True)
    paint_sumac_cone(mc, 20, 8, lit=False)
    paint_sumac_cone(mc, 16, 15, lit=True)

    # Snug overhanging lower autumn foliage skirt + subtle tucked root-collar peek (zero vertical peg-legs)
    paint_tuft(mc, 9, 24, 7, 3, "maple_crimson", 1, shape=1)
    paint_tuft(mc, 21, 24, 8, 3, "maple_crimson", 0, shape=2)
    draw_woody_stem(mc, 14, 24, 3, 2, mat="red_cedar", lit=True)
    mc.R(11, 25, 3, 1, "moss_olive", 3)

    polish_canvas(mc, 25)
    mc.foot_shadow(5, 25, 21, h=2, mat="maple_crimson", t=0)
    return mc


def paint_elderberry_umbel(mc: MaterialCanvas, x: int, y: int, *, wide: bool = True, lit: bool = True) -> None:
    """Sculpt a drooping scalloped 3/4 cluster of deep purple-indigo elderberries (wisteria_violet 0..5)."""
    w = 5 if wide else 4
    darken_pocket(mc, x - 1, y, w + 2, 4, drop=2, floor=0)
    # Subtle olive-plum pedicel stem fork holding the heavy drooping berry corymb
    mc.R(x + 1, y - 1, 2, 1, "moss_olive", 3 if lit else 2)
    # Scalloped drooping berry cluster (wider top arch + hanging center tip)
    mc.R(x, y, w, 2, "wisteria_violet", 2 if lit else 1)
    mc.R(x + 1, y + 1, w - 1, 2, "wisteria_violet", 1)
    mc.R(x + 1, y + 2, 2, 2 if wide else 1, "wisteria_violet", 0)
    if wide:
        mc.R(x + 3, y + 1, 2, 2, "wisteria_violet", 0)
    # Chunky 2px top-left periwinkle-indigo berry dome catchlights
    mc.R(x, y, 2, 2, "wisteria_violet", 3 if lit else 2)
    if lit:
        mc.R(x, y, 2, 1, "wisteria_violet", 5)
        if wide:
            mc.R(x + 2, y, 2, 1, "wisteria_violet", 3)


def build_bush_elderberry_dark(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-bush-elderberry-dark (32x32): 3/4 leafy green elderberry bush with drooping purple-indigo berry umbels."""
    mc = MaterialCanvas(32, 32, ramps)

    draw_woody_stem(mc, 10, 21, 3, 4, mat="oak_bark", lit=True)
    draw_woody_stem(mc, 18, 21, 3, 4, mat="oak_bark", lit=False)

    sculpt_shrub_lobe(mc, 20, 10, 6, 5, base_mat="oak_foliage", sun_mat="lush_green", shaded=True, sun_crown=False, seed=5)
    sculpt_shrub_lobe(mc, 11, 9, 6, 5, base_mat="oak_foliage", sun_mat="lush_green", shaded=False, sun_crown=True, seed=11)
    sculpt_shrub_lobe(mc, 24, 16, 5, 5, base_mat="oak_foliage", sun_mat="oak_foliage", shaded=True, sun_crown=False, seed=17)
    sculpt_shrub_lobe(mc, 6, 15, 5, 5, base_mat="oak_foliage", sun_mat="lush_green", shaded=False, sun_crown=True, seed=23)
    darken_pocket(mc, 12, 12, 8, 3, drop=2, floor=0)

    sculpt_shrub_lobe(mc, 16, 13, 6, 5, base_mat="oak_foliage", sun_mat="lush_green", shaded=False, sun_crown=True, seed=29)
    darken_pocket(mc, 6, 18, 18, 2, drop=2, floor=0)

    sculpt_shrub_lobe(mc, 20, 20, 6, 5, base_mat="oak_foliage", sun_mat="oak_foliage", shaded=False, sun_crown=False, seed=35)
    sculpt_shrub_lobe(mc, 10, 20, 6, 5, base_mat="oak_foliage", sun_mat="lush_green", shaded=False, sun_crown=True, seed=41)

    paint_tuft(mc, 4, 14, 4, 3, "lush_green", 5, shape=0)
    paint_pad(mc, 8, 4, 4, 2, "lush_green", 5, notch=2)
    paint_tuft(mc, 26, 17, 4, 3, "oak_foliage", 1, shape=1)

    # Five heavy drooping deep purple-indigo elderberry umbels staggered across 3/4 foliage shelves
    paint_elderberry_umbel(mc, 9, 10, wide=True, lit=True)
    paint_elderberry_umbel(mc, 19, 11, wide=False, lit=False)
    paint_elderberry_umbel(mc, 5, 17, wide=True, lit=True)
    paint_elderberry_umbel(mc, 14, 17, wide=True, lit=True)
    paint_elderberry_umbel(mc, 20, 20, wide=False, lit=False)

    # Snug overhanging lower foliage skirt + subtle woody collar peek tucked in center saddle
    paint_tuft(mc, 9, 24, 7, 3, "oak_foliage", 1, shape=0)
    paint_tuft(mc, 21, 24, 8, 3, "oak_foliage", 0, shape=1)
    draw_woody_stem(mc, 14, 24, 3, 2, mat="oak_bark", lit=True)

    polish_canvas(mc, 25)
    mc.foot_shadow(5, 25, 21, h=2, mat="oak_foliage", t=0)
    return mc


def stamp_frond(
    mc: MaterialCanvas,
    blocks: Sequence[tuple[int, int, int, int]],
    hi: tuple[str, int],
    mid: tuple[str, int],
    lo: tuple[str, int],
) -> None:
    """Sculpt a cohesive 3/4 pinnate fern blade from overlapping 3-5px stepped pinnae blocks."""
    for bx, by, bw, bh in blocks:
        for dy in range(bh):
            for dx in range(bw):
                px, py = bx + dx, by + dy
                mat, t = (
                    hi
                    if ((dy == 0 and dx < bw - 1) or (dx == 0 and dy < bh - 1))
                    else (lo if ((dy == bh - 1 and dx > 0) or (dx == bw - 1 and dy > 0)) else mid)
                )
                mc.P(px, py, mat, t)


def build_fern_autumn_bronze(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fern-autumn-bronze (32x32): 3/4 radial rosette of warm russet-amber autumn bracken fronds."""
    mc = MaterialCanvas(32, 32, ramps)
    cx, cy = 15, 16

    # 1. Dense lower russet-bronze bracken basal skirt & mossy rhizome clod (zero hollow gaps above ground!)
    paint_tuft(mc, 10, 22, 8, 5, "red_cedar", 2, shape=1)
    paint_tuft(mc, 16, 23, 9, 5, "autumn_amber", 1, shape=2)
    paint_tuft(mc, 21, 22, 8, 5, "maple_crimson", 1, shape=0)
    paint_tuft(mc, 12, 16, 10, 7, "autumn_amber", 1, shape=1)
    paint_tuft(mc, 19, 17, 10, 7, "red_cedar", 1, shape=2)

    # 2. Foreshortened 3/4 back-arching russet-amber bracken fronds (8-ray asymmetric 3/4 funnel)
    stamp_frond(
        mc,
        [(cx - 5, cy - 4, 4, 3), (cx - 7, cy - 7, 5, 3), (cx - 10, cy - 9, 4, 3), (cx - 12, cy - 10, 3, 2)],
        ("autumn_amber", 5), ("autumn_amber", 3), ("red_cedar", 2),
    )
    stamp_frond(
        mc,
        [(cx - 2, cy - 5, 4, 3), (cx - 2, cy - 8, 5, 3), (cx - 1, cy - 11, 4, 3), (cx, cy - 12, 3, 2)],
        ("ginkgo_gold", 4), ("autumn_amber", 4), ("autumn_amber", 2),
    )
    stamp_frond(
        mc,
        [(cx + 2, cy - 4, 4, 3), (cx + 5, cy - 7, 5, 3), (cx + 8, cy - 9, 4, 3), (cx + 10, cy - 10, 3, 2)],
        ("autumn_amber", 4), ("autumn_amber", 2), ("maple_crimson", 1),
    )

    # 3. Broad winged lateral bracken fronds with serrated pinnae notches
    stamp_frond(
        mc,
        [(cx - 6, cy - 2, 5, 3), (cx - 9, cy - 3, 5, 4), (cx - 12, cy - 3, 4, 3), (cx - 14, cy - 2, 3, 2)],
        ("autumn_amber", 5), ("autumn_amber", 4), ("autumn_amber", 2),
    )
    paint_pad(mc, cx - 10, cy + 1, 4, 2, "autumn_amber", 3, notch=0)
    stamp_frond(
        mc,
        [(cx + 3, cy - 2, 5, 3), (cx + 7, cy - 3, 5, 4), (cx + 10, cy - 2, 4, 3), (cx + 13, cy - 1, 3, 2)],
        ("autumn_amber", 3), ("maple_crimson", 2), ("autumn_amber", 0),
    )

    # 4. Deep 3/4 woody scaly vase heart + curled bronze fiddlehead shoot inside the funnel
    mc.R(cx - 3, cy - 2, 7, 5, "autumn_amber", 0)
    mc.R(cx - 2, cy - 1, 5, 4, "oak_bark", 0)
    mc.R(cx - 1, cy, 3, 2, "oak_bark", 2)
    mc.R(cx, cy - 3, 3, 2, "autumn_amber", 4)
    mc.R(cx, cy - 3, 2, 1, "ginkgo_gold", 4)

    # 5. Five cascading foreground 3/4 russet-amber & copper-crimson fronds fanning across lower front
    stamp_frond(
        mc,
        [(cx - 5, cy + 1, 5, 3), (cx - 8, cy + 3, 5, 3), (cx - 10, cy + 5, 4, 3), (cx - 12, cy + 7, 3, 2)],
        ("autumn_amber", 5), ("autumn_amber", 3), ("autumn_amber", 1),
    )
    stamp_frond(
        mc,
        [(cx - 4, cy + 3, 4, 3), (cx - 6, cy + 6, 4, 3), (cx - 7, cy + 8, 3, 2)],
        ("autumn_amber", 4), ("red_cedar", 3), ("autumn_amber", 1),
    )
    stamp_frond(
        mc,
        [(cx - 1, cy + 2, 5, 3), (cx - 1, cy + 5, 5, 3), (cx, cy + 8, 4, 3)],
        ("autumn_amber", 4), ("autumn_amber", 3), ("autumn_amber", 0),
    )
    stamp_frond(
        mc,
        [(cx + 2, cy + 3, 4, 3), (cx + 4, cy + 6, 4, 3), (cx + 5, cy + 8, 4, 2)],
        ("autumn_amber", 3), ("maple_crimson", 2), ("autumn_amber", 0),
    )
    stamp_frond(
        mc,
        [(cx + 3, cy + 1, 5, 3), (cx + 6, cy + 3, 5, 3), (cx + 9, cy + 5, 4, 3), (cx + 11, cy + 7, 3, 2)],
        ("autumn_amber", 3), ("maple_crimson", 2), ("maple_crimson", 0),
    )

    # Organic forest-floor moss cushion tucked at left rhizome base
    paint_tuft(mc, 11, 24, 5, 3, "moss_olive", 3, shape=1)
    mc.R(10, 23, 3, 1, "moss_olive", 4)

    polish_canvas(mc, 26)
    hug_foot_shadow(mc, 2, 29, 20, mat="autumn_amber", t=0)
    return mc


def draw_royal_crown(mc: MaterialCanvas, cx: int, cy: int, *, lg: bool = True, cool: bool = False) -> None:
    """Sculpt one 3/4 giant emerald woodland shield-fern (관중) funnel rosette with emerging croziers."""
    hi = ("lush_green", 5 if cool else 6)
    up = ("lush_green", 4 if cool else 5)
    mid = ("oak_foliage", 3) if cool else ("lush_green", 4)
    lo = ("pine_teal", 1) if cool else ("oak_foliage", 1)

    # Cohesive under-crown leaf mass so overlapping fronds never leave hollow interior gaps
    paint_tuft(mc, cx, cy + 1, 14 if lg else 11, 8 if lg else 7, "oak_foliage", 1 if not cool else 0, shape=cx)
    paint_tuft(mc, cx - 3, cy + 3, 10 if lg else 8, 6 if lg else 5, "oak_foliage", 1, shape=cy)
    paint_tuft(mc, cx + 3, cy + 3, 10 if lg else 8, 6 if lg else 5, "pine_teal", 1, shape=cx + 1)

    if lg:
        stamp_frond(mc, [(cx - 5, cy - 4, 4, 3), (cx - 7, cy - 7, 5, 3), (cx - 10, cy - 9, 4, 3), (cx - 12, cy - 10, 3, 2)], up, mid, lo)
        stamp_frond(mc, [(cx - 2, cy - 5, 4, 3), (cx - 3, cy - 8, 5, 3), (cx - 2, cy - 10, 4, 3)], hi, up, mid)
        stamp_frond(mc, [(cx + 2, cy - 4, 4, 3), (cx + 5, cy - 7, 4, 3), (cx + 7, cy - 9, 4, 3), (cx + 9, cy - 10, 3, 2)], up, ("oak_foliage", 3), ("pine_teal", 1))
        stamp_frond(mc, [(cx - 6, cy - 2, 5, 3), (cx - 10, cy - 3, 5, 4), (cx - 13, cy - 3, 4, 3), (cx - 16, cy - 2, 3, 2)], hi, up, ("oak_foliage", 2))
        stamp_frond(mc, [(cx + 3, cy - 2, 5, 3), (cx + 7, cy - 3, 5, 4), (cx + 11, cy - 2, 4, 3), (cx + 14, cy - 1, 3, 2)], ("lush_green", 4), ("oak_foliage", 3), ("pine_teal", 1))
        mc.R(cx - 3, cy - 2, 7, 5, "oak_foliage", 0)
        mc.R(cx - 2, cy, 4, 2, "oak_bark", 1)
        mc.R(cx - 1, cy - 3, 3, 2, "lush_green", 6)
        mc.R(cx + 1, cy - 2, 2, 2, "lush_green", 4)
        stamp_frond(mc, [(cx - 5, cy + 1, 5, 3), (cx - 8, cy + 2, 5, 3), (cx - 11, cy + 4, 4, 3), (cx - 13, cy + 6, 3, 2)], hi, up, lo)
        stamp_frond(mc, [(cx + 2, cy + 1, 5, 3), (cx + 6, cy + 2, 5, 3), (cx + 9, cy + 4, 4, 3), (cx + 11, cy + 6, 3, 2)], ("lush_green", 4), ("oak_foliage", 2), ("oak_foliage", 0))
        stamp_frond(mc, [(cx - 2, cy + 2, 5, 3), (cx - 2, cy + 5, 5, 3), (cx - 1, cy + 7, 4, 2)], up, ("lush_green", 3), lo)
    else:
        stamp_frond(mc, [(cx - 4, cy - 4, 4, 3), (cx - 6, cy - 6, 4, 3), (cx - 8, cy - 7, 3, 2)], hi, mid, lo)
        stamp_frond(mc, [(cx - 1, cy - 5, 4, 3), (cx - 1, cy - 7, 3, 3)], hi, up, mid)
        stamp_frond(mc, [(cx + 2, cy - 4, 4, 3), (cx + 4, cy - 6, 4, 3), (cx + 6, cy - 7, 3, 2)], ("lush_green", 4), ("oak_foliage", 2), ("pine_teal", 1))
        stamp_frond(mc, [(cx - 5, cy - 2, 4, 3), (cx - 8, cy - 2, 4, 3), (cx - 10, cy - 1, 3, 2)], hi, mid, lo)
        stamp_frond(mc, [(cx + 2, cy - 2, 4, 3), (cx + 5, cy - 2, 4, 3), (cx + 8, cy - 1, 3, 2)], ("lush_green", 4), ("oak_foliage", 2), ("pine_teal", 0))
        mc.R(cx - 2, cy - 1, 5, 4, "oak_foliage", 0)
        mc.R(cx - 1, cy, 3, 2, "oak_bark", 1)
        mc.R(cx - 1, cy - 2, 2, 2, "lush_green", 5 if cool else 6)
        stamp_frond(mc, [(cx - 5, cy + 1, 4, 3), (cx - 7, cy + 3, 4, 3), (cx - 9, cy + 5, 3, 2)], hi, mid, lo)
        stamp_frond(mc, [(cx - 3, cy + 3, 4, 3), (cx - 4, cy + 5, 4, 2)], up, ("oak_foliage", 3), ("oak_foliage", 1))
        stamp_frond(mc, [(cx - 1, cy + 2, 4, 3), (cx - 1, cy + 5, 4, 2)], up, ("lush_green", 3), ("oak_foliage", 0))
        stamp_frond(mc, [(cx + 2, cy + 1, 4, 3), (cx + 4, cy + 3, 4, 3), (cx + 6, cy + 5, 3, 2)], ("lush_green", 4), ("oak_foliage", 2), ("oak_foliage", 0))


def build_fern_royal_tall(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fern-royal-tall (48x32): Lush 3/4 overlapping triple-crown giant emerald woodland fern thicket."""
    mc = MaterialCanvas(48, 32, ramps)

    # Deep woodland understory fern core bridging all 3 staggered crowns (zero hollow tunnels!)
    paint_tuft(mc, 24, 20, 16, 9, "oak_foliage", 1, shape=0)
    paint_tuft(mc, 25, 22, 14, 7, "pine_teal", 1, shape=1)

    # 1. Tallest dominant back-center emerald crown (cy=12, highest in 3/4 Y-depth)
    draw_royal_crown(mc, 23, 12, lg=True, cool=False)
    darken_pocket(mc, 11, 14, 26, 8, drop=2, floor=0)

    # 2. Mid-right Y-staggered secondary emerald-teal crown (cx=35, cy=18)
    draw_royal_crown(mc, 35, 18, lg=False, cool=True)
    darken_pocket(mc, 18, 16, 8, 9, drop=2, floor=0)

    # 3. Foreground-left sunlit crown (cx=13, cy=20, staggered lowest in Y-depth, closest to viewer)
    draw_royal_crown(mc, 13, 20, lg=False, cool=False)

    # Mossy woodland floor cushion & scaly dark rhizome base between foreground crowns
    paint_tuft(mc, 23, 24, 7, 3, "moss_olive", 3, shape=1)
    mc.R(21, 23, 4, 1, "moss_olive", 4)
    mc.R(25, 24, 3, 2, "oak_bark", 1)

    polish_canvas(mc, 27)
    hug_foot_shadow(mc, 3, 45, 20, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-bush-autumn-sumac.png": build_bush_autumn_sumac,
        "bd-eco-bush-elderberry-dark.png": build_bush_elderberry_dark,
        "bd-eco-fern-autumn-bronze.png": build_fern_autumn_bronze,
        "bd-eco-fern-royal-tall.png": build_fern_royal_tall,
    }
    for filename, builder in targets.items():
        canvas = builder(ramps)
        out_path = canvas.save(OUT_DIR / filename)
        print(f"Wrote {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
