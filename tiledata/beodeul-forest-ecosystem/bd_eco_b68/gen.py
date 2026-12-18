#!/usr/bin/env python3
"""Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b68 generator.

OPRN v5 + Derek Yu v3.1 craft mode (4 Roman-druidic forest ruin props, <= 520 lines).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b68/pieces"


def paint_tuft(mc: MaterialCanvas, cx: int, cy: int, w: int, h: int, mat: str, t: int, shape: int = 0) -> None:
    """Paint a crisp 2-6px stepped pixel leaf/moss/blossom tuft (zero smooth domes, zero 1px noise)."""
    x0, y0 = cx - w // 2, cy - h // 2
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            mc.P(x0 + dx, y0 + dy, mat, t)


def paint_moss_patch(
    mc: MaterialCanvas,
    cx: int,
    cy: int,
    shelves: list[tuple[int, int, int, int, int]],
    *,
    mat: str = "moss_olive",
) -> None:
    """Build an overlapping stepped 2-5px moss cushion with 45-deg top-left shelf lighting & drop shadow."""
    for idx, (ox, oy, w, h, t) in enumerate(shelves):
        paint_tuft(mc, cx + ox, cy + oy, w, h, mat, t, shape=idx + abs(ox))
    pts = {
        (x, y)
        for y in range(max(0, cy - 10), min(mc.h, cy + 12))
        for x in range(max(0, cx - 16), min(mc.w, cx + 16))
        if (mc.get(x, y) or ("", 0))[0] == mat
    }
    for (x, y) in pts:
        if (x, y + 1) not in pts and mc.on(x, y + 1):
            mc.shift(x, y + 1, -1, keep=(mat, "oak_foliage", "lush_green"))


def paint_fern_clump(
    mc: MaterialCanvas,
    bx: int,
    by: int,
    fronds: list[tuple[int, int, int, int]],
    *,
    mat: str = "lush_green",
) -> None:
    """Sculpt serrated 3/4 arching fern fronds from 2-4px stepped pinnae leaflets."""
    n = mc.ramp_len(mat)
    for dx, dy, length, lit in fronds:
        for s in range(length):
            u = s / max(1.0, float(length - 1))
            fx = round(bx + dx * u)
            fy = round(by + dy * u + 1.8 * (u * u))
            tone = min(n - 1, max(1, lit + (1 if u < 0.45 else 0 if u < 0.78 else -1)))
            mc.R(fx, fy, 2, 2, mat, tone)
            if s % 2 == 1 and s < length - 1:
                wt = max(1, tone - (1 if dx > 0 else 0))
                if abs(dx) >= abs(dy):
                    mc.R(fx, fy - 1, 2, 1, mat, min(n - 1, tone + (1 if dy <= 0 and u < 0.5 else 0)))
                    mc.R(fx, fy + 2, 2, 1, mat, max(0, wt - 1))
                else:
                    mc.R(fx - 1, fy, 1, 2, mat, min(n - 1, tone + 1))
                    mc.R(fx + 2, fy, 1, 2, mat, max(0, wt - 1))
    mc.R(bx - 1, by, 3, 2, "oak_foliage", 1)


def draw_root_limb(mc: MaterialCanvas, pts: list[tuple[float, float, float]], *, mat: str = "oak_bark", lit_bias: int = 0) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical oak root (lit left ridge, textured mid, dark right)."""
    n = mc.ramp_len(mat)
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.5), 2)
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            ix0, ix1 = int(math.floor(cx - rad)), int(math.ceil(cx + rad))
            iy0, iy1 = int(math.floor(cy - rad * 0.7)), int(math.ceil(cy + rad * 0.7))
            span = max(1.0, float(ix1 - ix0))
            for py in range(iy0, iy1 + 1):
                for px in range(ix0, ix1 + 1):
                    if ((px - cx) / max(0.9, rad)) ** 2 + ((py - cy) / max(0.8, rad * 0.75)) ** 2 > 1.05:
                        continue
                    rel = (px - ix0 + (py - iy0) * 0.35) / (span * 1.25)
                    plate = ((py // 3) + (px // 3)) % 3
                    if rel < 0.28:
                        t = n - 1 + lit_bias
                    elif rel < 0.56:
                        t = (n - 2 if plate != 2 else n - 3) + lit_bias
                    elif rel < 0.82:
                        t = max(1, n - 4 + lit_bias)
                    else:
                        t = 0
                    mc.P(px, py, mat, max(0, min(n - 1, t)))


def paint_fluted_drum(
    mc: MaterialCanvas,
    x0: int,
    x1: int,
    y_left: float,
    y_right: float,
    radius: int,
    *,
    broken_left: bool,
    broken_right: bool,
    seed: int,
) -> None:
    """Sculpt a 3/4 horizontal fluted Roman marble column drum with longitudinal flutes & 38% lit top plane."""
    length = max(1, x1 - x0)
    for ix in range(x0, x1 + 1):
        u = (ix - x0) / float(length)
        cy = y_left + (y_right - y_left) * u
        arc_l = int(round(2.4 * math.sqrt(max(0.0, 1.0))))
        for dy in range(-radius, radius + 1):
            py = int(round(cy + dy))
            ny = dy / float(max(1, radius))
            end_bulge = int(round(2.2 * math.sqrt(max(0.0, 1.0 - ny * ny))))
            if broken_left and ix < x0 + (2 - end_bulge) + (abs(dy + seed) % 2):
                continue
            if broken_right and ix > x1 - (2 - end_bulge) - (abs(dy + seed + 1) % 2):
                continue
            # Longitudinal horizontal flutes running along the cylinder's axis!
            if dy == -radius:
                t = 4  # crisp warm stone top horizon (readable on white & dark, not pitch black)
            elif dy in (-radius + 1, -radius + 2):
                t = 6 if dy == -radius + 1 else 5  # bright sunlit 3/4 top plane
            elif dy == -radius + 3:
                t = 3  # upper longitudinal flute channel
            elif dy == -radius + 4:
                t = 5  # lit longitudinal arris ridge
            elif dy in (-radius + 5, -radius + 6):
                t = 2 if dy == -radius + 5 else 4  # mid longitudinal flute groove + arris ridge
            elif dy in (1, 2):
                t = 2 if dy == 1 else 3  # lower longitudinal flute groove + arris
            elif dy < radius - 1:
                t = 1
            else:
                t = 0
            # Subtle weathered stone cluster breaks along flutes + drum joint seam
            if (ix - x0) == length // 2 and abs(dy) < radius:
                t = max(1, t - 1)
            elif ((ix + seed) // 4 + dy) % 5 == 0 and -radius < dy < radius - 1:
                t = max(1, min(6, t + (-1 if dy > 0 else 0)))
            mc.P(ix, py, "roman_marble", t)
        _ = arc_l

    # Sculpt 3/4 elliptical fractured marble cross-section plane + Roman iron-dowel mortise socket
    if broken_left:
        cx_f, cy_f = x0 + 2, int(round(y_left))
        for dy in range(-radius + 1, radius):
            for dx in range(-2, 3):
                if (dx / 2.5) ** 2 + (dy / float(radius - 0.4)) ** 2 <= 1.0:
                    ft = 5 if (dx <= 0 and dy < 1) else (4 if dy < 3 else 2)
                    if dx in (-1, 0) and abs(dy) <= 1:
                        ft = 1  # square dowel socket
                    mc.P(cx_f + dx, cy_f + dy, "roman_marble", ft)
    if broken_right:
        cx_f, cy_f = x1 - 2, int(round(y_right))
        for dy in range(-radius + 1, radius):
            for dx in range(-2, 3):
                if (dx / 2.5) ** 2 + (dy / float(radius - 0.4)) ** 2 <= 1.0:
                    ft = 4 if dy < 0 else (3 if dy < 3 else 1)
                    if dx == 0 and abs(dy) <= 1:
                        ft = 0
                    mc.P(cx_f + dx, cy_f + dy, "roman_marble", ft)


def clean_isolated_speckles(mc: MaterialCanvas) -> None:
    """Eliminate accidental 1px single-tone confetti while keeping >=2px crisp pixel clusters."""
    for _ in range(2):
        updates: list[tuple[int, int, str, int]] = []
        for y in range(mc.h):
            for x in range(mc.w):
                cur = mc.get(x, y)
                if cur is None:
                    continue
                nbs = [g for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)) if (g := mc.get(x + ox, y + oy)) is not None]
                if len(nbs) >= 3 and all(g != cur for g in nbs):
                    best = max(set(nbs), key=nbs.count)
                    updates.append((x, y, best[0], best[1]))
        for x, y, mat, t in updates:
            mc.P(x, y, mat, t)


def build_fallen_pillar(ramps: PaletteRamps) -> MaterialCanvas:
    """64x32 Fallen 3/4 cylindrical fluted marble column in two Y-staggered drums with moss & ferns."""
    mc = MaterialCanvas(64, 32, ramps)

    paint_fern_clump(mc, 19, 8, [(-5, -5, 5, 4), (-1, -6, 6, 5), (4, -5, 5, 4), (7, -3, 4, 3)], mat="oak_foliage")

    # 1. Back-left Roman Attic plinth slab + double torus collar + longitudinal fluted drum (x=3..30, y=5..21)
    mc.box3(3, 5, 6, 9, 6, "roman_marble", tt=5, ft=3, back=True, seed=7)
    mc.R(8, 6, 3, 13, "roman_marble", 4)
    mc.R(8, 6, 3, 3, "roman_marble", 6)
    mc.R(8, 10, 3, 2, "roman_marble", 2)
    mc.R(8, 16, 3, 3, "roman_marble", 1)
    paint_fluted_drum(mc, 10, 30, 12.2, 14.4, 6, broken_left=False, broken_right=True, seed=13)

    # 2. Foreground-right Y-staggered displaced fluted marble drum + astragal end collar (x=32..59, y=12..27)
    paint_fluted_drum(mc, 32, 56, 17.0, 18.8, 6, broken_left=True, broken_right=False, seed=29)
    mc.R(55, 13, 4, 3, "roman_marble", 5)
    mc.R(55, 16, 4, 5, "roman_marble", 3)
    mc.R(55, 21, 4, 4, "roman_marble", 1)
    mc.R(58, 14, 2, 10, "roman_marble", 2)
    mc.box3(28, 21, 5, 2, 3, "roman_marble", tt=5, ft=2, back=False, seed=3)

    # 3. Stepped 2-5px moss blankets & woodland ferns (zero smooth blobs!)
    paint_moss_patch(mc, 19, 10, [(-3, -2, 6, 3, 5), (2, -1, 6, 3, 4), (-1, 1, 7, 3, 3), (3, 3, 5, 3, 2), (-4, 2, 4, 2, 3)])
    paint_moss_patch(mc, 44, 15, [(-4, -2, 6, 3, 5), (1, -2, 6, 3, 4), (-2, 0, 7, 3, 3), (3, 2, 6, 3, 2), (0, 3, 5, 2, 1)])
    paint_fern_clump(mc, 31, 24, [(-6, -4, 5, 5), (-2, -6, 5, 5), (3, -4, 4, 4), (-5, 1, 4, 3)], mat="lush_green")
    paint_fern_clump(mc, 51, 26, [(-5, -3, 4, 5), (4, -4, 5, 4), (7, -1, 4, 3)], mat="lush_green")

    clean_isolated_speckles(mc)
    mc.foot_shadow(4, 20, 25, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(28, 26, 31, h=2, mat="oak_foliage", t=0)
    return mc


def build_corinthian_capital(ramps: PaletteRamps) -> MaterialCanvas:
    """32x32 Half-buried 3/4 carved Roman acanthus marble capital with moss & wild bellflowers."""
    mc = MaterialCanvas(32, 32, ramps)

    paint_fern_clump(mc, 8, 12, [(-5, -5, 5, 4), (-2, -7, 5, 5)], mat="oak_foliage")

    # 1. Wide 3/4 Corinthian abacus top slab (38% visible 3/4 top surface: x=5..26, y=5..13)
    mc.box3(5, 5, 22, 8, 3, "roman_marble", tt=4, ft=3, back=True, seed=19)
    mc.R(6, 6, 9, 3, "roman_marble", 5)  # sunlit top-left marble plane + crisp 6 front bevel from box3
    mc.HL(6, 12, 14, "roman_marble", 6)
    mc.R(25, 5, 2, 2, None)  # weathered chipped back-right corner
    mc.R(14, 11, 4, 2, "roman_marble", 6)  # central carved abacus fleuron rosette boss
    mc.R(14, 13, 4, 2, "roman_marble", 3)
    mc.R(15, 12, 2, 2, "ginkgo_gold", 4)

    # 2. Carved Corinthian bell body, spiral corner volutes & two tiers of acanthus leaves (y=14..26)
    mc.F(6, 14, 20, 11, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "roman_marble", 3 if lx < 12 else 2, s=5, scale=3))
    mc.R(5, 13, 5, 5, "roman_marble", 5)   # left lit volute scroll
    mc.R(6, 14, 3, 3, "roman_marble", 3)
    mc.R(7, 15, 2, 2, "roman_marble", 1)
    mc.R(22, 13, 5, 5, "roman_marble", 3)  # right shaded volute scroll
    mc.R(23, 14, 3, 3, "roman_marble", 1)
    mc.R(23, 15, 2, 2, "roman_marble", 0)

    for ax, ay, aw, lit_t, sh_t in (
        (7, 18, 4, 5, 1), (12, 17, 4, 5, 1), (17, 17, 4, 4, 0), (21, 18, 4, 3, 0),
        (9, 21, 4, 5, 1), (15, 21, 5, 4, 0), (20, 21, 4, 3, 0),
    ):
        mc.R(ax, ay, aw, 2, "roman_marble", lit_t)
        mc.R(ax + 1, ay + 2, max(2, aw - 1), 2, "roman_marble", max(1, lit_t - 2))
        mc.R(ax, ay - 1, aw, 1, "roman_marble", sh_t)

    # 3. Draped forest moss blanket & half-buried forest floor turf collar
    paint_moss_patch(mc, 20, 9, [(-3, -3, 6, 3, 5), (2, -2, 6, 3, 4), (0, 0, 7, 3, 3), (3, 2, 5, 3, 2)])
    paint_moss_patch(mc, 10, 25, [(-5, -1, 6, 3, 4), (-1, 0, 7, 3, 3), (-4, 2, 6, 2, 2), (3, 1, 6, 3, 2)])
    paint_moss_patch(mc, 22, 25, [(-3, 0, 6, 3, 3), (2, -1, 6, 3, 2), (0, 2, 7, 2, 1)], mat="oak_foliage")

    # 4. Wild nodding forest bellflowers (chunky 3x3 violet-blue bells on arching green stems)
    mc.R(4, 19, 2, 6, "lush_green", 4)
    mc.R(5, 18, 3, 2, "lush_green", 5)
    mc.R(3, 18, 3, 3, "wisteria_violet", 5)
    mc.R(3, 18, 2, 2, "wisteria_violet", 6)
    mc.R(7, 20, 3, 3, "wisteria_violet", 4)
    mc.R(7, 20, 2, 2, "wisteria_violet", 6)
    mc.R(25, 20, 2, 6, "lush_green", 3)
    mc.R(26, 19, 3, 3, "wisteria_violet", 5)
    mc.R(26, 19, 2, 2, "wisteria_violet", 6)

    clean_isolated_speckles(mc)
    mc.foot_shadow(5, 28, 22, h=2, mat="oak_foliage", t=0)
    return mc


def paint_brick_wall_face(mc: MaterialCanvas, x: int, y: int, w: int, h: int, *, lit: int, seed: int) -> None:
    """Paint weathered Roman opus-testaceum terracotta brick courses with lime-mortar seams."""
    for dy in range(h):
        row, in_row = dy // 3, dy % 3
        for dx in range(w):
            stag = dx + (4 if row % 2 else 0)
            col, in_col = stag // 7, stag % 7
            if in_row == 2 or in_col == 6:
                use_lime = ((row + col + seed) % 3 == 0) and dx < w - 2
                mc.P(x + dx, y + dy, "roman_marble" if use_lime else "terracotta", 2 if use_lime else max(0, lit - 2))
            else:
                v = (col * 3 + row * 5 + seed) % 4
                bt = lit + (1 if (v == 0 and in_row == 0 and in_col < 4) else (-1 if v == 3 else 0))
                mc.P(x + dx, y + dy, "terracotta", max(1, min(5, bt)))


def build_brick_watchbase(ramps: PaletteRamps) -> MaterialCanvas:
    """64x48 Crumbling 3/4 Roman terracotta-brick & stone L-corner wall reclaimed by oak roots & ferns."""
    mc = MaterialCanvas(64, 48, ramps)

    paint_fern_clump(mc, 12, 12, [(-5, -5, 5, 4), (-1, -6, 5, 5), (3, -4, 4, 4)], mat="oak_foliage")

    # 1. Left/Back Wing of 3/4 Roman Watchtower Base (x=6..36, y=8..35)
    mc.box3(6, 28, 30, 2, 5, "slate_stone", tt=4, ft=2, back=False, seed=11)
    mc.VL(16, 30, 5, "slate_stone", 1)
    mc.VL(26, 30, 5, "slate_stone", 1)
    paint_brick_wall_face(mc, 7, 15, 29, 14, lit=4, seed=7)
    mc.box3(7, 8, 22, 7, 2, "slate_stone", tt=4, ft=2, back=True, seed=21)
    mc.R(8, 9, 12, 3, "slate_stone", 5)
    mc.box3(25, 10, 10, 5, 2, "terracotta", tt=4, ft=2, back=True, seed=31)

    # Recessed Roman stone-voussoir arched culvert / arrow-slit niche (x=14..23, y=17..29)
    mc.R(14, 17, 9, 3, "slate_stone", 4)
    mc.R(14, 17, 5, 2, "slate_stone", 5)
    mc.R(14, 20, 2, 9, "slate_stone", 4)
    mc.R(21, 20, 2, 9, "slate_stone", 2)
    mc.R(16, 19, 5, 10, "terracotta", 0)
    mc.R(16, 20, 2, 8, "oak_foliage", 0)

    # 2. Foreground Y-Staggered Corner Pier & Crumbling Right Wing (x=32..54, y=12..40)
    mc.box3(32, 33, 21, 2, 5, "slate_stone", tt=4, ft=2, back=False, seed=41)
    mc.VL(42, 35, 5, "slate_stone", 1)
    paint_brick_wall_face(mc, 33, 19, 13, 15, lit=3, seed=19)
    paint_brick_wall_face(mc, 45, 24, 8, 10, lit=2, seed=23)
    for qy in (19, 25, 30):
        mc.R(32, qy, 5, 3, "slate_stone", 4)
        mc.HL(32, qy, 4, "slate_stone", 5)
    mc.box3(32, 12, 14, 7, 2, "slate_stone", tt=4, ft=2, back=True, seed=51)
    mc.R(33, 13, 7, 3, "roman_marble", 5)
    mc.box3(45, 19, 8, 5, 2, "terracotta", tt=4, ft=2, back=True, seed=61)

    # 3. Fallen 3/4 Roman Rubble Blocks on right foreground floor
    mc.box3(51, 35, 7, 3, 3, "slate_stone", tt=4, ft=2, back=True, seed=71)
    mc.box3(46, 38, 6, 3, 3, "terracotta", tt=4, ft=2, back=True, seed=81)
    mc.box3(55, 38, 5, 2, 3, "terracotta", tt=3, ft=1, back=True, seed=91)

    # 4. Gnarled 3D Cylindrical Oak Roots gripping over the broken wall & splitting the corner masonry
    draw_root_limb(mc, [(27, 9, 2.4), (30, 13, 2.8), (31, 21, 2.6), (29, 30, 2.3), (24, 37, 2.0), (19, 39, 1.5)])
    draw_root_limb(mc, [(31, 14, 2.5), (36, 19, 2.4), (38, 28, 2.3), (40, 37, 2.1), (43, 42, 1.6)], lit_bias=-1)
    draw_root_limb(mc, [(30, 26, 2.0), (34, 34, 1.9), (33, 41, 1.6)])

    # 5. Stepped 2-5px Moss Cushions & Woodland Ferns reclaiming the watchbase
    paint_moss_patch(mc, 14, 9, [(-4, -1, 6, 3, 5), (1, 0, 6, 3, 4), (-1, 2, 5, 2, 3)])
    paint_moss_patch(mc, 40, 14, [(-3, -1, 5, 3, 5), (1, 0, 6, 3, 4), (0, 2, 5, 2, 2)])
    paint_fern_clump(mc, 10, 34, [(-5, -4, 5, 5), (-1, -5, 5, 5), (4, -3, 4, 4), (-4, 1, 4, 3)], mat="lush_green")
    paint_fern_clump(mc, 38, 41, [(-5, -3, 5, 5), (0, -5, 5, 4), (5, -3, 4, 4)], mat="lush_green")

    clean_isolated_speckles(mc)
    mc.foot_shadow(6, 35, 26, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(31, 40, 29, h=2, mat="oak_foliage", t=0)
    mc.foot_shadow(46, 43, 14, h=2, mat="oak_foliage", t=0)
    return mc


def build_stag_statue(ramps: PaletteRamps) -> MaterialCanvas:
    """32x48 Regal 3/4 carved stone forest-spirit stag statue on mossy pedestal with flower offerings."""
    mc = MaterialCanvas(32, 48, ramps)

    # 1. Two-Tiered 3/4 Carved Stone Pedestal (x=4..27, y=28..44)
    mc.box3(4, 39, 24, 3, 3, "slate_stone", tt=4, ft=2, back=False, seed=15)
    mc.R(6, 34, 20, 6, "slate_stone", 2)
    mc.VL(6, 34, 6, "slate_stone", 4)
    mc.VL(25, 34, 6, "slate_stone", 0)
    mc.R(9, 35, 14, 4, "slate_stone", 1)
    mc.R(14, 36, 4, 2, "slate_stone", 4)
    mc.box3(5, 28, 22, 6, 2, "roman_marble", tt=4, ft=2, back=True, seed=25)
    mc.R(6, 29, 10, 3, "roman_marble", 5)

    # 2. Regal 3/4 Carved Stone Stag (crisp weathered stone contrast + sel-out shaded contours)
    # Far-side legs (darker cool stone depth behind near legs, 2-3px wide)
    mc.R(9, 22, 2, 8, "roman_marble", 2)
    mc.R(16, 22, 2, 8, "roman_marble", 2)
    mc.R(9, 29, 3, 2, "slate_stone", 1)
    mc.R(16, 29, 3, 2, "slate_stone", 1)

    # Short carved tail + sculpted 3/4 torso, sunlit dorsal plane & shaded chest/underbelly
    mc.R(6, 16, 2, 3, "roman_marble", 4)
    mc.R(6, 18, 2, 1, "roman_marble", 2)
    mc.R(8, 16, 13, 3, "roman_marble", 4)
    mc.R(9, 15, 8, 2, "roman_marble", 5)   # sunlit 3/4 dorsal back plane
    mc.R(8, 19, 14, 2, "roman_marble", 3)
    mc.R(9, 21, 12, 2, "roman_marble", 1)  # shaded underbelly overhang
    mc.R(16, 14, 6, 4, "roman_marble", 4)
    mc.R(16, 14, 4, 2, "roman_marble", 5)
    mc.R(17, 17, 5, 4, "roman_marble", 3)
    mc.R(21, 15, 2, 6, "roman_marble", 1)  # right chest sel-out shadow contour

    # Near-side foreground legs (Y-staggered lower onto pedestal front plane)
    for lx, lh in ((12, 10), (19, 11)):
        mc.R(lx, 21, 3, lh, "roman_marble", 4)
        mc.VL(lx, 21, lh, "roman_marble", 5)
        mc.VL(lx + 2, 22, lh - 1, "roman_marble", 1)
        mc.R(lx, 21 + lh, 3, 1, "slate_stone", 1)

    # Proud arched neck, alert ears & noble 3/4 stag head/muzzle (x=15..26, y=7..15)
    mc.R(17, 10, 5, 5, "roman_marble", 4)
    mc.VL(17, 10, 5, "roman_marble", 5)
    mc.VL(21, 10, 5, "roman_marble", 2)
    mc.R(15, 8, 3, 2, "roman_marble", 4)   # carved stone ear
    mc.HL(15, 8, 2, "roman_marble", 5)
    mc.R(18, 8, 6, 4, "roman_marble", 4)
    mc.HL(18, 8, 5, "roman_marble", 5)
    mc.R(23, 9, 3, 3, "roman_marble", 3)
    mc.R(24, 10, 2, 2, "roman_marble", 1)  # carved stone nose tip
    mc.R(20, 9, 2, 2, "slate_stone", 1)    # calm carved eye socket

    # Grand Branching Stone Antler Crown (solidly rooted at y=6..8, readable on BOTH light & dark bg!)
    # Pedicles joining crown of head -> sweeping left & right beams
    mc.R(17, 6, 2, 3, "roman_marble", 4)
    mc.R(20, 6, 2, 3, "roman_marble", 3)
    # Left/back sweeping antler beam & 3 tines (x=8..18, y=2..7)
    mc.R(10, 5, 8, 2, "roman_marble", 4)
    mc.HL(10, 6, 8, "roman_marble", 2)     # shaded underside of left antler beam
    for tx, ty, th in ((8, 2, 4), (12, 2, 4), (15, 3, 3)):
        mc.R(tx, ty, 2, th, "roman_marble", 5)
        mc.VL(tx + 1, ty + 1, th - 1, "roman_marble", 3)  # right-edge stone thickness (zero dark top wrap!)
    # Right/forward sweeping antler beam & 2 tines (x=20..27, y=2..7)
    mc.R(20, 5, 6, 2, "roman_marble", 4)
    mc.HL(20, 6, 6, "roman_marble", 2)
    for tx, ty, th in ((21, 2, 4), (25, 2, 4)):
        mc.R(tx, ty, 2, th, "roman_marble", 5)
        mc.VL(tx + 1, ty + 1, th - 1, "roman_marble", 2)

    # 3. Ancient Forest Moss Drapes on Stag Haunch, Pedestal Corner & Base Ferns
    paint_moss_patch(mc, 11, 16, [(-2, 0, 5, 2, 5), (1, 1, 5, 2, 4), (0, 2, 4, 2, 3)])
    paint_moss_patch(mc, 8, 31, [(-2, -1, 5, 3, 5), (1, 1, 5, 3, 4), (-1, 3, 5, 3, 3)])
    paint_fern_clump(mc, 6, 42, [(-3, -3, 4, 5), (1, -4, 4, 4), (-3, 0, 3, 3)], mat="lush_green")

    # 4. Sacred Flower Offerings at Hooves (pedestal top y=29..33 & pedestal foot y=41..44)
    mc.R(13, 30, 9, 3, "lush_green", 4)
    mc.R(14, 29, 3, 3, "ginkgo_gold", 4)
    mc.R(14, 29, 2, 2, "ginkgo_gold", 5)
    mc.R(17, 30, 3, 2, "cherry_pink", 4)
    mc.R(21, 29, 3, 3, "wisteria_violet", 5)
    mc.R(18, 42, 8, 3, "lush_green", 3)
    mc.R(19, 41, 3, 3, "cherry_pink", 4)
    mc.R(19, 41, 2, 2, "cherry_pink", 5)
    mc.R(23, 41, 3, 3, "ginkgo_gold", 4)
    mc.R(23, 41, 2, 2, "ginkgo_gold", 5)

    clean_isolated_speckles(mc)
    mc.foot_shadow(4, 44, 24, h=2, mat="oak_foliage", t=0)
    return mc


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-ruin-fallen-pillar": build_fallen_pillar,
        "bd-eco-ruin-corinthian-capital": build_corinthian_capital,
        "bd-eco-ruin-brick-watchbase": build_brick_watchbase,
        "bd-eco-ruin-stag-statue": build_stag_statue,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
