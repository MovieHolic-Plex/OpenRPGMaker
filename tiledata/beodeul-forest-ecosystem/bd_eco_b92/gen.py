#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b92 generator (OPRN v5 + Derek Yu v3.1)."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, "/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9/harness/object-gen-v2")

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b92/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-5px jagged stepped leaf/moss cluster (zero radial ellipses, zero 1px noise)."""
    x0 = cx - w // 2
    y0 = cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 3 and h >= 2:
                if dy == 0 and dx == w - 1 and (shape % 2 == 0):
                    continue
                if dy == h - 1 and dx == 0 and (shape % 2 == 1) and w >= 4:
                    continue
                if h >= 3 and dy == 0 and dx == 0 and (shape % 3 == 0):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def draw_wood_limb(
    mc: MaterialCanvas,
    pts: list[tuple[float, float, float]],
    *,
    bark_mat: str = "oak_bark",
    bleach_mat: str | None = None,
    lit_bias: int = 0,
) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical deadwood/bark limb with chunky bark plates."""
    n_bark = mc.ramp_len(bark_mat)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 3.0), 2)
        for s in range(steps + 1):
            u = s / steps
            cx = x0 + (x1 - x0) * u
            cy = y0 + (y1 - y0) * u
            rad = r0 + (r1 - r0) * u
            ix0 = int(math.floor(cx - rad))
            ix1 = int(math.ceil(cx + rad))
            iy0 = int(math.floor(cy - rad * 0.75))
            iy1 = int(math.ceil(cy + rad * 0.75))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    nx = (px - cx) / max(0.75, rad)
                    ny = (py - cy) / max(0.65, rad * 0.78)
                    if nx * nx + ny * ny > 1.06:
                        continue
                    lit = -0.62 * nx - 0.52 * ny
                    grain = (((px // 2) + (py // 3)) % 3 - 1) * 0.14
                    val = lit + grain
                    if bleach_mat is not None and val > 0.34:
                        mc.P(px, py, bleach_mat, 3 if val > 0.58 else 2)
                        continue
                    if val > 0.36:
                        tone = n_bark - 1
                    elif val > 0.04:
                        tone = n_bark - 2
                    elif val > -0.32:
                        tone = max(1, n_bark - 3)
                    else:
                        tone = 0 if val < -0.56 else 1
                    mc.P(px, py, bark_mat, max(0, min(n_bark - 1, tone + lit_bias)))


def build_chestnut_squirrel_log(ramps: PaletteRamps) -> MaterialCanvas:
    """32x16 compact 3/4 hollow mossy log overflowing with golden chestnuts, acorns, and pinecones."""
    mc = MaterialCanvas(32, 16, ramps)

    # 1. Grounded 3/4 horizontal hollow log cylinder spanning x=3..28, y=2..13
    # Visible 3/4 top bark plane (y=3..6, ~40% height) + shaded cylindrical front bark (y=7..12)
    for x in range(5, 28):
        arch = 0 if 8 <= x <= 24 else 1
        y_top = 3 + arch
        y_bot = 12 - (1 if x >= 26 else 0)
        span = max(1, y_bot - y_top)
        for y in range(y_top, y_bot + 1):
            rel = (y - y_top) / span
            _, g_shift = tex_cluster(x, y, "oak_bark", 2, s=19, scale=3, amt=0.32)
            ridge_dt = g_shift - 2
            if rel <= 0.16:
                t = 4 if x < 23 else 3
            elif rel <= 0.42:
                t = max(2, min(4, 3 + ridge_dt))
            elif rel <= 0.72:
                t = max(1, min(3, 2 + ridge_dt))
            elif rel < 0.92:
                t = 1
            else:
                t = 0
            # Chunky horizontal bark furrow plates (3-4px wide)
            if y in (6, 9) and ((x // 4) % 2 == (y % 2)) and 8 <= x <= 25:
                t = max(1, t - 1)
            mc.P(x, y, "oak_bark", t)

    # Right cut end of the log (3/4 receding foreshortened end cap at x=26..29, y=4..11)
    for y in range(4, 12):
        for x in range(26, 30):
            dx = (x - 27.2) / 2.0
            dy = (y - 7.5) / 3.8
            if dx * dx + dy * dy <= 1.0:
                mc.P(x, y, "oak_bark", 0 if x == 29 or y >= 10 else 2)
    mc.R(26, 6, 2, 4, "red_cedar", 2)
    mc.R(26, 5, 2, 1, "birch_cream", 2)

    # 2. Left-front 3/4 foreshortened hollow opening (x=3..11, y=4..12)
    for y in range(3, 13):
        for x in range(2, 12):
            dx = (x - 6.8) / 4.4
            dy = (y - 8.0) / 4.6
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.62:
                    # Pale sapwood rim lit on top-left, shaded on bottom-right
                    if x <= 7 and y <= 7:
                        mc.P(x, y, "birch_cream", 5 if y <= 5 else 4)
                    elif y <= 10 and x <= 9:
                        mc.P(x, y, "birch_cream", 3)
                    else:
                        mc.P(x, y, "oak_bark", 1 if y < 12 else 0)
                else:
                    # Deep dark hollow interior
                    mc.P(x, y, "red_cedar", 0 if y <= 8 else 1)

    # Top organic bark hollow notch (x=14..20, y=4..7) holding stashed acorns
    mc.R(14, 5, 6, 2, "red_cedar", 0)
    mc.HL(15, 4, 4, "oak_bark", 1)
    mc.HL(15, 7, 5, "oak_bark", 3)

    # 3. Stepped 2-5px moss shelf draped across upper-right log crown (sunlit top-left, zero dark crown outline)
    paint_tuft(mc, 22, 3, 6, 3, "moss_olive", 4, shape=1)
    paint_tuft(mc, 20, 2, 4, 2, "moss_olive", 5, shape=0)
    paint_tuft(mc, 25, 4, 5, 3, "moss_olive", 3, shape=2)
    paint_tuft(mc, 24, 5, 4, 2, "oak_foliage", 2, shape=1)
    mc.HL(19, 5, 5, "oak_foliage", 1)  # 1px moss overhang crease on bark

    # 4. Overflowing golden chestnuts, capped acorns & scaled pinecone (chunky 3x3 clusters separated by warm creases)
    # Pinecone spilling at front-right of mouth (x=12..15, y=10..13)
    mc.R(12, 10, 4, 4, "red_cedar", 2)
    mc.R(12, 10, 2, 2, "red_cedar", 4)
    mc.R(14, 11, 2, 2, "red_cedar", 1)
    mc.HL(12, 13, 4, "red_cedar", 0)

    # Chestnut 1 nestled inside hollow mouth (x=5..8, y=7..9)
    mc.R(5, 7, 4, 3, "autumn_amber", 3)
    mc.R(5, 7, 2, 2, "ginkgo_gold", 5)
    mc.HL(5, 9, 4, "autumn_amber", 1)
    # Acorn 2 spilled forward-left (x=3..6, y=10..13) with dark cupule cap
    mc.R(3, 10, 2, 3, "oak_bark", 1)
    mc.R(4, 10, 3, 3, "ginkgo_gold", 4)
    mc.P(4, 10, "ginkgo_gold", 5)
    mc.VL(6, 10, 3, "autumn_amber", 1)
    mc.HL(4, 13, 3, "autumn_amber", 1)
    # Chestnut 3 spilled front-center (x=8..11, y=10..13) cleanly separated from Acorn 2
    mc.R(8, 10, 4, 3, "autumn_amber", 4)
    mc.R(8, 10, 2, 2, "fungi_berry", 5)
    mc.R(10, 11, 2, 2, "autumn_amber", 2)
    mc.HL(8, 13, 4, "autumn_amber", 1)

    # Stashed acorns peeking out of top bark notch (x=15..19, y=4..6)
    mc.R(15, 4, 2, 3, "ginkgo_gold", 4)
    mc.P(15, 4, "ginkgo_gold", 5)
    mc.R(17, 4, 3, 1, "oak_bark", 1)
    mc.R(17, 5, 3, 2, "autumn_amber", 4)

    # 5. Grounded 2px contact shadow under log & spilled nuts
    mc.foot_shadow(3, 13, 26, h=2, mat="oak_foliage", t=0)
    return mc


def build_spiderweb_snag(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 forked 3/4 deadwood branch spanning a pale-silver orb web glistening with cyan dew."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Crisp geometric pale-silver orb web painted first so foreground deadwood prongs overlap anchor tips cleanly
    hx, hy = 16, 13
    anchors = [
        (7, 6),    # top-left prong
        (16, 4),   # top silk bridge thread between fork tips
        (26, 8),   # top-right prong
        (27, 15),  # mid-right silk span
        (24, 21),  # lower-right twig
        (15, 22),  # bottom crotch
        (9, 17),   # left limb
    ]
    # Top bridge thread connecting upper fork tips
    mc.line(6, 5, 16, 4, "roman_marble", 6)
    mc.line(16, 4, 26, 7, "roman_marble", 5)

    # Concentric polygonal orb-web spiral rings (3 distinct rings, lit top-left -> shaded bottom-right)
    for ring_scale, hi_t, lo_t in ((0.36, 6, 4), (0.64, 5, 4), (0.90, 5, 3)):
        ring_pts: list[tuple[int, int]] = []
        for ax, ay in anchors:
            rx = round(hx + (ax - hx) * ring_scale)
            ry = round(hy + (ay - hy) * ring_scale)
            ring_pts.append((rx, ry))
        for i in range(len(ring_pts)):
            x0, y0 = ring_pts[i]
            x1, y1 = ring_pts[(i + 1) % len(ring_pts)]
            t_seg = hi_t if (y0 + y1) // 2 <= hy else lo_t
            mc.line(x0, y0, x1, y1, "roman_marble", t_seg)

    # Radial spokes from hub to fork anchors
    for ax, ay in anchors:
        t_spoke = 6 if (ax <= hx and ay <= hy) else 5 if ay <= hy + 2 else 4
        mc.line(hx, hy, ax, ay, "roman_marble", t_spoke)
    # Dense 2x2 silk hub knot
    mc.R(hx - 1, hy - 1, 2, 2, "roman_marble", 6)

    # 2. Forked 3/4 deadwood snag trunk & staggered roots (cylindrical 45-deg top-left bark + bleached wood ridges)
    # Back root spur (higher Y)
    draw_wood_limb(mc, [(13, 24, 2.2), (18, 25, 1.8), (22, 25, 1.3)], bark_mat="oak_bark", lit_bias=-1)
    # Main gnarled snag trunk & left/front root flare (staggered in Y-depth)
    draw_wood_limb(
        mc,
        [(10, 27, 3.4), (11, 23, 3.0), (11, 19, 2.6)],
        bark_mat="oak_bark",
        bleach_mat="birch_cream",
    )
    draw_wood_limb(mc, [(9, 26, 2.4), (5, 28, 1.8), (3, 28, 1.2)], bark_mat="oak_bark")
    draw_wood_limb(mc, [(12, 26, 2.3), (15, 28, 1.8), (18, 29, 1.3)], bark_mat="oak_bark", lit_bias=-1)

    # 3/4 broken deadwood stump collar plane at base right (visible pale heartwood top ellipse)
    mc.R(13, 22, 4, 2, "birch_cream", 4)
    mc.HL(13, 24, 4, "oak_bark", 1)

    # Upper-left deadwood prong rising to (5, 4) + jagged side spur
    draw_wood_limb(
        mc,
        [(10, 19, 2.4), (8, 13, 2.0), (6, 7, 1.6), (5, 3, 1.1)],
        bark_mat="oak_bark",
        bleach_mat="birch_cream",
    )
    draw_wood_limb(mc, [(7, 11, 1.3), (4, 9, 1.0)], bark_mat="oak_bark", bleach_mat="birch_cream")

    # Sweeping right deadwood limb & lower-right fork prong
    draw_wood_limb(
        mc,
        [(12, 20, 2.3), (18, 17, 2.0), (24, 12, 1.7), (27, 7, 1.2)],
        bark_mat="oak_bark",
        bleach_mat="birch_cream",
    )
    draw_wood_limb(
        mc,
        [(19, 17, 1.7), (23, 20, 1.4), (26, 22, 1.1)],
        bark_mat="oak_bark",
        lit_bias=-1,
    )

    # Stepped 2-5px woodland moss cushions at damp snag base (sunlit upper-left)
    paint_tuft(mc, 7, 25, 5, 3, "moss_olive", 4, shape=0)
    paint_tuft(mc, 6, 24, 3, 2, "moss_olive", 5, shape=1)
    paint_tuft(mc, 9, 27, 4, 2, "oak_foliage", 2, shape=2)

    # 3. Cohesive 2x2 / 3x2 cyan morning-dew droplets glistening on web intersections (zero 1px noise!)
    dew_beads = [
        (12, 9, True),
        (20, 10, True),
        (13, 16, False),
        (21, 16, True),
        (17, 6, False),
    ]
    for dx, dy, large in dew_beads:
        mc.R(dx, dy, 2, 2, "glow_cyan", 4)
        mc.P(dx, dy, "glow_cyan", 5)
        mc.P(dx + 1, dy + 1, "glow_cyan", 2)
        if large:
            mc.P(dx - 1, dy, "spring_water", 6)
            mc.P(dx, dy + 1, "glow_cyan", 3)

    # 4. Grounded 2px contact shadow under snag base
    mc.foot_shadow(3, 28, 19, h=2, mat="oak_foliage", t=0)
    return mc


def build_snail_moss_stone(ramps: PaletteRamps) -> MaterialCanvas:
    """16x16 plump 3/4 mossy boulder topped with a warm spiral golden-amber woodland snail shell."""
    mc = MaterialCanvas(16, 16, ramps)

    # 1. Plump 3/4 boulder (x=1..14, y=6..14) with unmistakable beveled 3/4 top plane (y=6..9) + shaded front (y=10..13)
    for y in range(6, 15):
        for x in range(1, 15):
            # Stepped polygonal boulder silhouette (not a pillow circle)
            if y == 6 and (x < 3 or x > 12):
                continue
            if y == 7 and (x < 2 or x > 13):
                continue
            if y == 13 and (x < 2 or x > 13):
                continue
            if y == 14 and (x < 3 or x > 12):
                continue
            # 3/4 top plane vs front/right facets
            if y <= 9:
                t = 5 if (x <= 7 and y <= 7) else 4 if x <= 11 else 3
            elif y <= 11:
                t = 3 if x <= 5 else 2 if x <= 11 else 1
            elif y == 12:
                t = 2 if x <= 4 else 1 if x <= 11 else 0
            else:
                t = 0
            if x == 14 or (x == 13 and y >= 11):
                t = min(t, 0)
            mc.P(x, y, "slate_stone", t)

    # Crisp 2-3px stone facet bevel & dark crevice notch on front face
    mc.HL(4, 9, 7, "slate_stone", 4)
    mc.HL(8, 11, 3, "slate_stone", 1)
    mc.HL(5, 12, 3, "slate_stone", 0)

    # 2. Velvety stepped silk-moss cushion draped over top-left & front-left stone shoulder (x=1..8, y=5..10)
    paint_tuft(mc, 4, 7, 5, 3, "moss_olive", 4, shape=0)
    paint_tuft(mc, 3, 6, 4, 2, "moss_olive", 5, shape=1)
    paint_tuft(mc, 6, 8, 4, 3, "lush_green", 4, shape=2)
    paint_tuft(mc, 4, 9, 5, 2, "lush_green", 2, shape=1)
    mc.HL(3, 10, 4, "oak_foliage", 1)  # 1px moss overhang shadow on stone front

    # 3. Warm golden-amber spiral woodland snail shell perched on 3/4 stone top (x=6..13, y=1..7)
    # Contact shadow of shell resting on stone top plane
    mc.HL(6, 7, 7, "slate_stone", 1)
    mc.HL(7, 8, 5, "slate_stone", 2)

    # Chunky 7x6 coiled shell silhouette with top-left golden dome & inward dark amber whorl spiral
    shell_rows: list[tuple[int, int, str, list[int]]] = [
        (8, 1, "ginkgo_gold", [5, 5, 4]),
        (7, 2, "ginkgo_gold", [5, 5, 4, 3, 2]),
        (6, 3, "autumn_amber", [5, 4, 2, 4, 3, 2]),
        (6, 4, "autumn_amber", [4, 3, 1, 5, 4, 2, 1]),
        (6, 5, "autumn_amber", [3, 2, 4, 3, 1, 2, 0]),
        (5, 6, "autumn_amber", [4, 3, 2, 1, 1, 0]),
    ]
    for sx, sy, smat, tones in shell_rows:
        for i, st in enumerate(tones):
            mc.P(sx + i, sy, smat, st)
    # Bright golden-cream specular crest on upper-left whorl & pale shell aperture lip at front-left (x=5..6, y=5..6)
    mc.R(7, 2, 2, 2, "ginkgo_gold", 5)
    mc.R(5, 5, 2, 2, "birch_cream", 5)
    mc.P(7, 4, "red_cedar", 1)  # crisp spiral umbilicus center

    # 4. Grounded contact shadow under boulder base
    mc.foot_shadow(3, 14, 10, h=1, mat="oak_foliage", t=0)
    return mc


def draw_arching_blade(
    mc: MaterialCanvas,
    x0: int,
    y0: int,
    dx_tip: int,
    height: int,
    *,
    width: int,
    mat: str,
    base_t: int,
    tip_t: int,
) -> None:
    """Sculpt a 2-3px wide arching 3/4 sedge/reed leaf blade (chunky readable ribbon, zero 1px detached pixels)."""
    for step in range(height + 1):
        v = step / max(1.0, float(height))
        bend = int(round(dx_tip * (v ** 1.55)))
        py = y0 - step
        px = x0 + bend
        cur_w = width if v < 0.72 else max(2, width - 1)
        tone = round(base_t + (tip_t - base_t) * v)
        for w_i in range(cur_w):
            # Left edge catches moonlight; right edge shaded
            dt = 0 if w_i == 0 else -1
            mc.P(px + w_i, py, mat, max(0, min(mc.ramp_len(mat) - 1, tone + dt)))


def build_firefly_reed_clump(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 dark-emerald evening sedge & fern clump dotted with warm golden-cream firefly light motes."""
    mc = MaterialCanvas(32, 32, ramps)

    # 1. Back-row taller evening sedge blades & dark emerald foliage mass (Y-depth background, y=4..22)
    back_blades = [
        (11, 21, -5, 14, 3, "pine_teal", 1, 4),
        (14, 20, -2, 16, 3, "pine_teal", 1, 5),
        (17, 20, 3, 15, 3, "pine_teal", 1, 4),
        (20, 21, 6, 13, 3, "pine_teal", 0, 3),
        (9, 22, -6, 11, 2, "oak_foliage", 1, 3),
        (22, 22, 6, 10, 2, "oak_foliage", 0, 2),
    ]
    for bx, by, dx_t, bh, bw, bmat, bt0, bt1 in back_blades:
        draw_arching_blade(mc, bx, by, dx_t, bh, width=bw, mat=bmat, base_t=bt0, tip_t=bt1)

    # Two cylindrical 3/4 velvet reed/cattail plumes staggered in X and Y depth
    # Back-left reed plume (x=11..12, y=5..9)
    mc.VL(11, 4, 9, "pine_teal", 4)
    mc.R(11, 5, 2, 5, "red_cedar", 3)
    mc.VL(11, 5, 4, "oak_bark", 4)
    mc.VL(12, 6, 4, "red_cedar", 1)
    # Mid-right reed plume (x=19..20, y=7..11)
    mc.VL(19, 6, 9, "pine_teal", 3)
    mc.R(19, 7, 2, 5, "red_cedar", 2)
    mc.VL(19, 7, 4, "oak_bark", 3)
    mc.VL(20, 8, 4, "red_cedar", 0)

    # 2. Stepped 3/4 woodland fern & sedge crown tufts staggered back-to-front (jagged 2-5px shelves, zero smooth blobs!)
    tuft_layers = [
        # Deep mid-core shadow pockets
        (12, 21, 7, 4, "oak_foliage", 1, 0),
        (19, 21, 8, 4, "pine_teal", 1, 1),
        (15, 24, 12, 5, "oak_foliage", 0, 2),
        # Upper-mid moonlit fern fronds
        (9, 18, 6, 3, "pine_teal", 3, 1),
        (15, 18, 6, 3, "lush_green", 3, 0),
        (22, 19, 6, 3, "pine_teal", 2, 2),
        # Left & center-left sunlit/moonlit upper shelves
        (7, 21, 6, 3, "pine_teal", 4, 0),
        (6, 20, 4, 2, "pine_teal", 5, 1),
        (12, 22, 6, 3, "lush_green", 4, 2),
        # Foreground overlapping fern & sedge tufts (lower Y, darker bottom-right overhang)
        (9, 25, 7, 3, "lush_green", 3, 1),
        (8, 24, 4, 2, "lush_green", 4, 0),
        (16, 25, 7, 3, "oak_foliage", 3, 2),
        (15, 27, 8, 3, "oak_foliage", 1, 1),
        (22, 24, 7, 3, "pine_teal", 3, 0),
        (23, 26, 7, 3, "pine_teal", 1, 2),
        (21, 28, 6, 2, "oak_foliage", 0, 1),
        (10, 28, 7, 2, "oak_foliage", 1, 0),
    ]
    for tx, ty, tw, th, tmat, tt, sh in tuft_layers:
        paint_tuft(mc, tx, ty, tw, th, tmat, tt, shape=sh)

    # Foreground arching moonlit sedge blades overlapping the fern base
    fg_blades = [
        (13, 25, -6, 10, 2, "lush_green", 2, 5),
        (16, 26, -1, 11, 2, "pine_teal", 2, 5),
        (18, 26, 5, 10, 2, "lush_green", 1, 4),
        (21, 25, 7, 8, 2, "pine_teal", 1, 4),
    ]
    for bx, by, dx_t, bh, bw, bmat, bt0, bt1 in fg_blades:
        draw_arching_blade(mc, bx, by, dx_t, bh, width=bw, mat=bmat, base_t=bt0, tip_t=bt1)

    # 3. Warm leaf-rim illumination where firefly light hits nearby sedge & fern tips (2-3px warm lime clusters)
    paint_tuft(mc, 9, 12, 3, 2, "lush_green", 6, shape=0)
    paint_tuft(mc, 14, 17, 3, 2, "lush_green", 6, shape=1)
    paint_tuft(mc, 22, 11, 3, 2, "lush_green", 5, shape=0)
    paint_tuft(mc, 24, 21, 3, 2, "lush_green", 5, shape=1)

    # 4. Delicate 3x2 / 3x3 warm golden-cream glowing firefly light motes (2x2 bright core + soft amber glow, zero 1px noise!)
    fireflies = [
        (6, 9, True),    # upper-left hovering mote
        (23, 7, True),   # upper-right hovering mote
        (14, 14, True),  # nestled mid-clump mote
        (24, 18, False), # lower-right hovering mote
    ]
    for fx, fy, with_tail in fireflies:
        mc.R(fx, fy, 3, 2, "ginkgo_gold", 4)
        if with_tail:
            mc.R(fx + 1, fy + 2, 2, 1, "ginkgo_gold", 3)
        mc.R(fx, fy, 2, 2, "fungi_berry", 5)
        mc.P(fx + 1, fy + 1, "ginkgo_gold", 5)

    # 5. Grounded 2px contact shadow under sedge/fern clump base
    mc.foot_shadow(6, 28, 21, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)

    targets = {
        "bd-eco-fauna-chestnut-squirrel-log.png": build_chestnut_squirrel_log(ramps),
        "bd-eco-fauna-spiderweb-snag.png": build_spiderweb_snag(ramps),
        "bd-eco-fauna-snail-moss-stone.png": build_snail_moss_stone(ramps),
        "bd-eco-fauna-firefly-reed-clump.png": build_firefly_reed_clump(ramps),
    }
    for filename, canvas in targets.items():
        out_path = canvas.save(OUT_DIR / filename)
        print(f"Saved {out_path.name} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
