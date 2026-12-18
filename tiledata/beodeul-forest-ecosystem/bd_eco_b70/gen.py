#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b70 generator.

1-shot OPRN v5 + Derek Yu v3.1 craft mode (4 ancient forest ruin props, <= 520 lines).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b70/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px jagged stepped leaf/moss tuft (zero smooth radial domes)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 2:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def paint_moss_patch(mc: MaterialCanvas, cx: int, cy: int, w: int = 7, h: int = 4, seed: int = 0, bright: bool = True) -> None:
    """Sculpt a 3-step 45-deg top-left lit moss cushion from jagged overlapping tufts."""
    paint_tuft(mc, cx + 1, cy + 1, w, h, "moss_olive", 1, seed + 1)
    paint_tuft(mc, cx, cy, w, h, "moss_olive", 3 if bright else 2, seed + 2)
    paint_tuft(mc, cx - 1, cy - 1, max(3, w - 2), max(2, h - 1), "moss_olive", 4 if bright else 3, seed + 3)
    if bright and w >= 6:
        paint_tuft(mc, cx - 2, cy - 1, 3, 2, "moss_olive", 5, seed + 4)


def paint_fern(mc: MaterialCanvas, cx: int, cy: int, side: int = 0, scale: int = 1) -> None:
    """Sculpt a jagged stepped 3/4 woodland fern rosette (chunky 2-4px frond shelves)."""
    paint_tuft(mc, cx, cy + 1, 6 + scale, 3, "oak_foliage", 1, side)
    fronds = [
        (3 + scale, -2, 4, 2, "lush_green", 3),
        (4 + scale, 1, 4, 2, "oak_foliage", 2),
        (1, 2, 4, 2, "oak_foliage", 2),
        (-3 - scale, 1, 4, 2, "lush_green", 4),
        (-4 - scale, -1, 4, 2, "lush_green", 5),
        (-2, -3, 4, 2, "lush_green", 5),
        (1, -3, 3, 2, "lush_green", 4),
    ]
    for ox, oy, fw, fh, mat, tone in fronds:
        paint_tuft(mc, cx + ox, cy + oy, fw, fh, mat, tone, abs(ox + oy + side))
    mc.R(cx - 2, cy - 1, 3, 2, "lush_green", 6 if side <= 0 else 5)


def paint_golden_leaves(mc: MaterialCanvas, x: int, y: int, variant: int = 0) -> None:
    """Paint a cohesive 2-4px fallen golden ginkgo leaf cluster with 1px dark front edge."""
    if variant % 2 == 0:
        mc.R(x, y, 3, 2, "ginkgo_gold", 4)
        mc.R(x, y, 2, 1, "ginkgo_gold", 5)
        mc.R(x + 1, y + 2, 2, 1, "ginkgo_gold", 1)
    else:
        mc.R(x, y, 4, 2, "ginkgo_gold", 3)
        mc.R(x, y, 2, 2, "ginkgo_gold", 5)
        mc.R(x + 2, y + 1, 2, 1, "ginkgo_gold", 1)


def draw_root(mc: MaterialCanvas, pts: list[tuple[float, float, float]], lit_bias: int = 0) -> None:
    """Sculpt a tapered 3D 45-deg top-left lit living oak root cylinder + subtle cast shadow."""
    n = mc.ramp_len("oak_bark")
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + (x1 - x0) * u + 1.0, y0 + (y1 - y0) * u + 1.2
            rad = (r0 + (r1 - r0) * u) * 0.85
            for py in range(int(cy - rad * 0.6), int(cy + rad * 0.7) + 1):
                for px in range(int(cx - rad), int(cx + rad) + 1):
                    g = mc.get(px, py)
                    if g is not None and g[0] != "oak_bark":
                        mc.P(px, py, g[0], max(0, g[1] - 1))

    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        dx_s, dy_s = x1 - x0, y1 - y0
        slen = max(0.01, math.hypot(dx_s, dy_s))
        nx_l, ny_l = -dy_s / slen, dx_s / slen
        if nx_l * (-0.7) + ny_l * (-0.7) < 0:
            nx_l, ny_l = -nx_l, -ny_l
        steps = max(int(slen * 3.0), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy = x0 + dx_s * u, y0 + dy_s * u
            rad = r0 + (r1 - r0) * u
            for py in range(int(math.floor(cy - rad)), int(math.ceil(cy + rad)) + 1):
                for px in range(int(math.floor(cx - rad)), int(math.ceil(cx + rad)) + 1):
                    ox, oy = px - cx, py - cy
                    if ox * ox + oy * oy > rad * rad + 0.25:
                        continue
                    across = (ox * nx_l + oy * ny_l) / max(0.85, rad)
                    plate = ((px // 3) + (py // 3)) % 3
                    t = (
                        4 + lit_bias
                        if across > 0.35
                        else (3 if plate != 1 else 2) + lit_bias
                        if across > -0.15
                        else 1 + min(0, lit_bias)
                        if across > -0.58
                        else 0
                    )
                    mc.P(px, py, "oak_bark", max(0, min(n - 1, t)))


def draw_slab(
    mc: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    mat: str = "slate_stone",
    top_t: int = 5,
    front_t: int = 2,
    seams: tuple[int, ...] = (),
    chip_r: int = 0,
    seed: int = 0,
) -> None:
    """Sculpt a 3/4 stone tread/lintel slab with bright top plane, crisp nosing & shaded riser."""
    n = mc.ramp_len(mat)
    for dy in range(top_h):
        rw = max(2, w - (chip_r if dy < 2 else chip_r // 2 if dy < 4 else 0))
        for dx in range(rw):
            px, py = x + dx, y + dy
            _, ct = tex_cluster(px, py, mat, top_t, s=seed + 11, scale=3, amt=0.25)
            if dx > w * 0.78:
                ct -= 1
            if dy == 0:
                ct = max(2, top_t - 1)
            elif dy == top_h - 1:
                ct = min(n - 1, top_t + 1)
            if dx == 0 and dy > 0:
                ct = min(n - 1, top_t + 1)
            elif dx == rw - 1:
                ct = max(2, top_t - 1)
            mc.P(px, py, mat, max(0, min(n - 1, ct)))

    for dy in range(front_h):
        rw = max(2, w - (chip_r // 2 if dy == 0 else 0))
        for dx in range(rw):
            px, py = x + dx, y + top_h + dy
            _, ct = tex_cluster(px, py, mat, front_t, s=seed + 29, scale=3, amt=0.28)
            if dy == 0:
                ct = 0 if front_t <= 1 else front_t - 1  # crisp overhang shadow under tread lip
            elif dy == front_h - 1:
                ct = max(0, front_t - 1)
            if dx == 0 and dy > 0:
                ct = min(n - 1, front_t + 1)
            elif dx == rw - 1:
                ct = max(0, front_t - 1)
            mc.P(px, py, mat, max(0, min(n - 1, ct)))

    for sx in seams:
        if x + 2 <= sx <= x + w - 3:
            mc.VL(sx, y + 1, max(1, top_h - 2), mat, max(2, top_t - 1))
            if front_h >= 2:
                mc.VL(sx, y + top_h + 1, front_h - 1, mat, max(1, front_t - 1))


def draw_baluster(mc: MaterialCanvas, x: int, y: int, w: int, top_h: int, shaft_h: int, broken_r: bool = False, seed: int = 0) -> None:
    """Sculpt a 3/4 broken carved marble baluster pillar with beveled top plane & waist."""
    draw_slab(mc, x - 1, y + top_h + shaft_h - 4, w + 2, 2, 3, mat="roman_marble", top_t=4, front_t=2, seed=seed + 5)
    for dy in range(shaft_h - 3):
        py = y + top_h + dy
        inset = 1 if (2 <= dy <= shaft_h - 6 and w >= 6) else 0
        sw, sx = w - inset * 2, x + inset
        for dx in range(sw):
            rel = dx / max(1.0, float(sw - 1))
            t = 5 if rel < 0.25 else 4 if rel < 0.55 else 2 if rel < 0.82 else 1
            if dy in (0, 3):
                t = max(1, t - 1)
            mc.P(sx + dx, py, "roman_marble", t)
    draw_slab(mc, x, y, w, top_h, 2, mat="roman_marble", top_t=5, front_t=3, chip_r=2 if broken_r else 0, seed=seed)


def build_ruin_stone_stairs(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 Four ascending 3/4 mossy stone steps leading nowhere, flanked by broken balusters & ferns."""
    mc = MaterialCanvas(48, 48, ramps)
    paint_fern(mc, 38, 17, side=1, scale=1)

    # Step 4 (topmost broken landing leading nowhere in the woods: jagged fractured back/right blocks)
    draw_slab(mc, 13, 8, 19, 5, 3, mat="slate_stone", top_t=5, front_t=1, seams=(21,), chip_r=5, seed=40)
    draw_slab(mc, 14, 6, 7, 3, 2, mat="slate_stone", top_t=5, front_t=2, seed=41)
    draw_slab(mc, 23, 7, 6, 3, 2, mat="slate_stone", top_t=4, front_t=1, seed=42)

    # Back-row Y-staggered broken balusters
    draw_baluster(mc, 7, 7, 6, 4, 12, broken_r=False, seed=10)
    draw_baluster(mc, 33, 13, 5, 3, 9, broken_r=True, seed=20)

    # Step 3, Step 2, Step 1 (ascending 3/4 sunlit horizontal stone treads + dark shaded risers)
    draw_slab(mc, 11, 15, 23, 5, 3, mat="slate_stone", top_t=5, front_t=1, seams=(19, 27), chip_r=3, seed=30)
    draw_slab(mc, 10, 23, 26, 5, 3, mat="slate_stone", top_t=5, front_t=1, seams=(17, 27), seed=20)
    draw_slab(mc, 9, 31, 28, 6, 4, mat="slate_stone", top_t=5, front_t=1, seams=(18, 28), seed=10)
    # Warm carved marble front nosing highlights & weathered step chip
    mc.R(12, 19, 17, 1, "roman_marble", 6)
    mc.R(11, 27, 21, 1, "roman_marble", 6)
    mc.R(10, 36, 23, 1, "roman_marble", 6)
    mc.R(29, 36, 3, 2, "slate_stone", 2)
    mc.R(30, 38, 2, 2, "slate_stone", 0)

    # Front-row Y-staggered broken balusters & fallen stone rubble block
    draw_baluster(mc, 5, 23, 6, 4, 15, broken_r=False, seed=15)
    draw_baluster(mc, 36, 26, 6, 4, 13, broken_r=True, seed=25)
    draw_slab(mc, 36, 38, 8, 3, 3, mat="roman_marble", top_t=5, front_t=2, seams=(40,), seed=55)

    # Stepped moss cushions, flanking ferns & fallen golden leaves
    for mx, my, mw, mh, sd, br in (
        (16, 9, 6, 3, 1, True),
        (29, 16, 6, 3, 2, False),
        (13, 24, 7, 4, 3, True),
        (33, 32, 6, 3, 4, False),
        (13, 40, 7, 3, 6, True),
    ):
        paint_moss_patch(mc, mx, my, mw, mh, sd, br)
    paint_fern(mc, 6, 39, side=-1, scale=1)
    paint_fern(mc, 42, 33, side=1, scale=1)
    paint_golden_leaves(mc, 21, 33, 0)
    paint_golden_leaves(mc, 23, 17, 1)

    mc.foot_shadow(4, 41, 40, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(8, 42, 34, h=2, mat="oak_foliage", t=0)
    return mc


def build_ruin_sealed_crypt_door(ramps: PaletteRamps) -> MaterialCanvas:
    """48x48 3/4 recessed ancient stone doorway built into a mossy earth mound, barred by oak roots."""
    mc = MaterialCanvas(48, 48, ramps)

    # 1. Flared 3/4 Mossy Earth Barrow Mound (broad sunlit top dome y=4..17 tapering wider at base x=3..44)
    slices = [
        (14, 4, 20, 4, 5),
        (10, 7, 28, 5, 4),
        (7, 11, 34, 6, 4),
        (5, 16, 38, 8, 3),
        (4, 23, 40, 9, 2),
        (3, 31, 42, 10, 1),
    ]
    for mx, my, mw, mh, bt in slices:
        for dy in range(mh):
            for dx in range(mw):
                if (dy == 0 or dy == mh - 1) and (dx < 2 or dx >= mw - 2):
                    continue
                px, py = mx + dx, my + dy
                score = -0.60 * ((px - 24) / 20.0) - 0.80 * ((py - 14) / 24.0)
                mat = "moss_olive" if (py < 21 or score > -0.12) else "oak_foliage"
                n = mc.ramp_len(mat)
                _, ct = tex_cluster(px, py, mat, bt + (1 if score > 0.35 else -1 if score < -0.35 else 0), s=71, scale=3, amt=0.30)
                mc.P(px, py, mat, max(0, min(n - 1, ct)))

    for tx, ty, tw, th, mat, tt in (
        (17, 5, 7, 3, "moss_olive", 5),
        (25, 5, 8, 3, "moss_olive", 4),
        (12, 8, 7, 4, "lush_green", 5),
        (21, 8, 8, 4, "moss_olive", 5),
        (31, 8, 7, 4, "moss_olive", 3),
        (8, 13, 7, 4, "lush_green", 5),
        (37, 13, 7, 4, "oak_foliage", 3),
        (6, 20, 6, 5, "lush_green", 4),
        (41, 21, 6, 5, "oak_foliage", 2),
    ):
        paint_tuft(mc, tx, ty, tw, th, mat, tt, tx + ty)

    # Embedded flank retaining boulders
    draw_slab(mc, 5, 25, 6, 3, 5, mat="slate_stone", top_t=4, front_t=2, seed=61)
    draw_slab(mc, 37, 26, 6, 3, 5, mat="slate_stone", top_t=3, front_t=1, seed=62)

    # 2. Heavy 3/4 Carved Stone Portal Frame & Deeply Recessed Sealed Double-Doors
    draw_slab(mc, 11, 18, 5, 3, 21, mat="slate_stone", top_t=4, front_t=3, seed=72)
    draw_slab(mc, 32, 18, 5, 3, 21, mat="slate_stone", top_t=3, front_t=2, seed=73)
    for jy in (25, 31, 36):
        mc.R(11, jy, 5, 1, "slate_stone", 1)
        mc.R(32, jy, 5, 1, "slate_stone", 0)
    # 2px inner reveal wall showing 3/4 recessed portal depth
    mc.R(16, 21, 2, 19, "slate_stone", 1)
    mc.R(30, 21, 2, 19, "slate_stone", 2)

    # Recessed ancient carved stone doors (x=18..29, y=21..39)
    for py in range(21, 40):
        for px in range(18, 30):
            _, ct = tex_cluster(px, py, "roman_marble", 1 if py < 24 else 2, s=83, scale=3, amt=0.26)
            mc.P(px, py, "roman_marble", max(0, min(3, ct)))
    mc.R(16, 21, 16, 2, "slate_stone", 0)
    mc.VL(24, 21, 19, "terracotta", 0)
    for cx0, cy0 in ((19, 25), (26, 25), (19, 32), (26, 32)):
        mc.R(cx0, cy0, 3, 5, "roman_marble", 0)
    # Carved ancient golden rune/ring seal at door center
    mc.R(22, 28, 5, 3, "ginkgo_gold", 2)
    mc.R(23, 28, 3, 2, "ginkgo_gold", 4)

    # Projecting 5px-deep 3/4 Stone Lintel Top Slab (y=13..17) + 4px entablature (y=18..21) + threshold
    draw_slab(mc, 10, 13, 28, 5, 4, mat="roman_marble", top_t=5, front_t=3, seams=(18, 30), seed=75)
    draw_slab(mc, 21, 13, 6, 5, 5, mat="roman_marble", top_t=6, front_t=4, seed=76)
    draw_slab(mc, 9, 39, 30, 3, 2, mat="slate_stone", top_t=4, front_t=2, seams=(19, 29), seed=79)
    paint_moss_patch(mc, 13, 14, 6, 3, 11, True)
    paint_moss_patch(mc, 34, 14, 6, 3, 12, False)

    # 3. Gnarled Tapered Cylindrical Living Oak Roots Barring the Doorway (leaving portal architecture crisp!)
    draw_root(mc, [(15, 8, 2.2), (16, 15, 2.0), (20, 24, 1.9), (28, 31, 1.7), (35, 40, 1.3)], lit_bias=0)
    draw_root(mc, [(32, 10, 2.0), (31, 17, 1.9), (26, 27, 1.8), (18, 35, 1.6), (13, 41, 1.2)], lit_bias=0)
    draw_root(mc, [(9, 17, 1.8), (14, 27, 1.6), (23, 29, 1.4), (32, 27, 1.2)], lit_bias=0)

    paint_fern(mc, 7, 39, side=-1, scale=0)
    paint_moss_patch(mc, 39, 40, 7, 3, 14, False)
    mc.R(34, 41, 2, 2, "birch_cream", 5)
    mc.R(33, 39, 4, 2, "fungi_berry", 4)
    mc.R(33, 39, 2, 1, "fungi_berry", 5)

    mc.foot_shadow(5, 43, 38, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(9, 44, 30, h=2, mat="oak_foliage", t=0)
    return mc


def build_ruin_sundial_altar(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 3/4 carved round marble sundial pedestal speckled with moss cushions & golden leaves."""
    mc = MaterialCanvas(32, 32, ramps)
    cx = 16

    # 1. Wide 3/4 Stepped Round Marble Base Plinth (visible elliptical top ledge y=21..26 + front skirt)
    for py in range(21, 30):
        for px in range(4, 28):
            dx = (px - cx) / 11.5
            dy_top = (py - 24.0) / 3.2
            bot_y = 26.5 + 2.5 * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            if dx * dx + dy_top * dy_top <= 1.0:
                t = 5 if (dx < -0.15 and dy_top < 0.2) else 4 if dx < 0.35 else 3
                if dy_top > 0.68:
                    t = 6 if dx < 0.2 else 4
                mc.P(px, py, "roman_marble", t)
            elif 24 <= py <= int(round(bot_y)) and abs(dx) <= 1.0:
                t = 3 if dx < -0.30 else 2 if dx < 0.30 else 1
                if py == int(round(bot_y)):
                    t = max(0, t - 1)
                mc.P(px, py, "roman_marble", t)

    # 2. 3D Fluted Cylindrical Marble Pedestal Column (x=10..22, y=13..24)
    for py in range(13, 25):
        for px in range(10, 23):
            dx = (px - cx) / 6.0
            bot_c = 23.2 + 1.4 * math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            if py > int(round(bot_c)):
                continue
            flute = (px - 10) in (3, 6, 9)
            t = 5 if dx < -0.50 else (3 if flute else 5) if dx < 0.0 else (2 if flute else 3) if dx < 0.58 else 1
            if py <= 15:
                t = max(0, t - 2)
            elif py == int(round(bot_c)):
                t = max(1, t - 1)
            mc.P(px, py, "roman_marble", t)

    # 3. Carved 3px Stone Drum Rim + Broad 3/4 Elliptical Marble Sundial Top Face (22x10 px)
    for py in range(10, 16):
        for px in range(5, 28):
            dx = (px - cx) / 11.2
            if abs(dx) <= 1.0:
                rim_b = int(round(12.6 + 3.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
                if py <= rim_b:
                    t = 4 if dx < -0.35 else 3 if dx < 0.25 else 1
                    if (px % 4 == 0 and 11 <= py <= 14) or py == rim_b:
                        t = max(0, t - 1)
                    mc.P(px, py, "roman_marble", t)

    for py in range(4, 15):
        for px in range(5, 28):
            dx, dy = (px - cx) / 11.2, (py - 9.2) / 4.8
            d = dx * dx + dy * dy
            if d > 1.0:
                continue
            _, ct = tex_cluster(px, py, "roman_marble", 5, s=91, scale=3, amt=0.22)
            t = 6 if (dx < -0.20 and dy < 0.10) else 4 if (dx > 0.38 or dy > 0.45) else max(4, min(6, ct))
            if d >= 0.80 and dy > 0.15:
                t = 6 if dx < 0.15 else 5
            elif 0.46 <= d <= 0.62 and ((px + py) % 2 == 0):
                t = 3
            mc.P(px, py, "roman_marble", t)

    for hx, hy in ((8, 9), (23, 9), (15, 6), (15, 12), (10, 7), (21, 7)):
        mc.R(hx, hy, 2, 1, "roman_marble", 2)

    # Diagonal cast shadow + 3/4 Bronze Triangular Gnomon Fin
    mc.line(16, 9, 23, 7, "roman_marble", 2)
    mc.line(17, 10, 23, 8, "roman_marble", 2)
    mc.poly([(13, 10), (16, 4), (16, 10)], lambda x, y: ("ginkgo_gold", 5 if x <= 14 else 4))
    mc.poly([(16, 4), (18, 9), (16, 10)], lambda x, y: ("autumn_amber", 2 if y < 8 else 1))

    paint_moss_patch(mc, 8, 24, 6, 3, 21, True)
    paint_moss_patch(mc, 24, 12, 5, 3, 22, False)
    paint_moss_patch(mc, 22, 27, 6, 3, 23, False)
    paint_golden_leaves(mc, 9, 10, 0)
    paint_golden_leaves(mc, 18, 25, 1)
    paint_golden_leaves(mc, 6, 27, 0)

    mc.foot_shadow(6, 29, 20, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(9, 30, 14, h=1, mat="oak_foliage", t=0)
    return mc


def build_ruin_moss_lantern(ramps: PaletteRamps) -> MaterialCanvas:
    """16x32 3/4 weathered carved stone forest lantern glowing softly with a warm candle inside."""
    mc = MaterialCanvas(16, 32, ramps)

    # 1. Stepped 3/4 Stone Plinth + Cylindrical Pedestal Shaft + Firebox Support Shelf
    draw_slab(mc, 2, 25, 12, 2, 3, mat="slate_stone", top_t=4, front_t=2, seams=(8,), seed=101)
    for py in range(19, 26):
        for px in range(5, 11):
            t = 4 if px == 5 else 3 if px <= 7 else 2 if px <= 9 else 1
            mc.P(px, py, "slate_stone", max(0, t - 2) if py == 19 else t)
    draw_slab(mc, 2, 17, 12, 2, 2, mat="slate_stone", top_t=4, front_t=2, seed=103)
    mc.R(5, 17, 6, 1, "ginkgo_gold", 4)
    mc.R(6, 18, 4, 1, "autumn_amber", 3)

    # 2. Carved Stone Firebox Mullions & Warm Radiant Candle Window
    mc.R(3, 10, 2, 7, "slate_stone", 4)
    mc.VL(3, 11, 6, "slate_stone", 5)
    mc.R(11, 10, 2, 7, "slate_stone", 2)
    mc.VL(12, 11, 6, "slate_stone", 1)
    mc.R(5, 11, 6, 6, "autumn_amber", 2)
    mc.R(5, 12, 6, 5, "autumn_amber", 4)
    mc.R(6, 12, 4, 4, "ginkgo_gold", 4)
    mc.R(7, 15, 2, 2, "birch_cream", 5)
    mc.R(6, 13, 4, 2, "ginkgo_gold", 5)
    mc.R(7, 12, 2, 3, "fungi_berry", 5)

    # 3. Broad 3/4 Hip/Pagoda Carved Stone Roof Cap (visible top cap plane + bevel eaves, no harsh dark right ring)
    roof_rows = [
        (6, 2, 4, "finial"),
        (5, 3, 6, "cap_top"),
        (4, 4, 8, "cap_top"),
        (3, 5, 10, "slope"),
        (2, 6, 12, "slope"),
        (1, 7, 14, "eave_top"),
        (1, 8, 14, "eave_bevel"),
        (2, 9, 12, "eave_lip"),
    ]
    for rx, ry, rw, kind in roof_rows:
        for dx in range(rw):
            px = rx + dx
            lh = px < 8
            if kind == "finial":
                t = 5 if lh else 3
            elif kind == "cap_top":
                t = 5 if px <= 8 else 4
            elif kind == "eave_bevel":
                t = 5 if px <= 9 else 4 if px <= 12 else 3
            elif kind == "eave_lip":
                t = 3 if lh else 2
            else:
                t = 5 if px <= rx + 3 else 4 if lh else 3 if px < rx + rw - 1 else 2
            mc.P(px, ry, "slate_stone", t)
    mc.R(3, 10, 10, 1, "slate_stone", 0)

    # 4. Jagged Stepped Moss Eave Cushion & Climbing Forest Ivy Vine
    paint_moss_patch(mc, 5, 7, 5, 3, 31, True)
    paint_moss_patch(mc, 4, 27, 5, 3, 32, True)
    for ix, iy, imat, itone in (
        (4, 24, "oak_foliage", 3),
        (6, 22, "lush_green", 4),
        (8, 20, "lush_green", 5),
        (10, 18, "oak_foliage", 3),
        (11, 15, "lush_green", 4),
    ):
        mc.R(ix, iy, 3, 2, imat, itone)
        mc.P(ix, iy, "lush_green", min(6, itone + 1))

    mc.foot_shadow(3, 29, 10, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-ruin-stone-stairs": build_ruin_stone_stairs,
        "bd-eco-ruin-sealed-crypt-door": build_ruin_sealed_crypt_door,
        "bd-eco-ruin-sundial-altar": build_ruin_sundial_altar,
        "bd-eco-ruin-moss-lantern": build_ruin_moss_lantern,
    }
    for sprite_id, builder in targets.items():
        BuilderCanvas = builder(ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        BuilderCanvas.save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
