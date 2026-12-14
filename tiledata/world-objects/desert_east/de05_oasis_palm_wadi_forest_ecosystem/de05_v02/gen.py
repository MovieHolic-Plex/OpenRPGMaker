#!/usr/bin/env python3
"""DE05 de05_v02 generator: 4 Distinct Non-Mirrored Sibling Variants (-v2/-v3) of de05_b03 & de05_b04.

Sprites (4, locked to fable-city.json):
  1. de-w05-rock-sandstone-arch-sm-v2 (48x48, 3x3, formClass=B) -> base de05_b03/pieces/de-w05-rock-sandstone-arch-sm.png
  2. de-w05-rock-sandstone-arch-sm-v3 (48x48, 3x3, formClass=B) -> base de05_b03/pieces/de-w05-rock-sandstone-arch-sm.png
  3. de-w05-water-oasis-puddle-v2     (32x32, 2x2, formClass=C, decal=True) -> base de05_b04/pieces/de-w05-water-oasis-puddle.png
  4. de-w05-water-oasis-puddle-v3     (32x32, 2x2, formClass=C, decal=True) -> base de05_b04/pieces/de-w05-water-oasis-puddle.png
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
PACK_ROOT = Path(__file__).resolve().parent.parent
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TILE = 16


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped >=2x2 chamfered cluster block (zero 1px confetti)."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def sculpt_sandstone_34(
    c: MaterialCanvas,
    x: int,
    y: int,
    w: int,
    top_h: int,
    front_h: int,
    *,
    top_mat: str = "cream",
    warm_mat: str = "straw",
    face_mat: str = "cedar",
    shd_mat: str = "cha",
    tt: int = 5,
    ft: int = 4,
    seed: int = 1,
) -> None:
    """Sculpt a warm 3/4 desert sandstone mesa/block with clear horizontal top plane, sunlit bevel, & eroded strata."""
    nt = c.ramp_len(top_mat)
    hi = min(nt - 1, tt + 1)

    for dy in range(top_h):
        inset_l = 2 if (dy == 0 and w >= 9) else (1 if (dy in (0, top_h - 1) and w >= 5) else 0)
        inset_r = 2 if (dy == 0 and w >= 8) else (1 if (dy == 1 and w >= 10) else 0)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + dy
            m_cur = warm_mat if (h32(wx // 3, wy // 2, seed + 7) % 3 == 0) else top_mat
            tb = min(c.ramp_len(m_cur) - 2, tt - (1 if dx > (w * 2) // 3 else 0))
            _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 13, scale=3, amt=0.32)
            c.P(wx, wy, m_cur, max(2, min(c.ramp_len(m_cur) - 1, t)))

    if w >= 6 and top_h >= 3:
        stamp_pad(c, x + 2, y + 1, max(3, (w * 2) // 5), max(2, top_h // 2), top_mat, hi)
    c.HL(x + 1, y + top_h - 1, max(2, w - 3), top_mat, hi)

    for dy in range(front_h):
        inset_l = 1 if (dy == front_h - 1 and w >= 6) else 0
        inset_r = 1 if (dy >= front_h - 2 and w >= 7) else 0
        is_groove = (dy > 0 and dy < front_h - 1 and dy % 4 == 2)
        for dx in range(inset_l, max(inset_l + 2, w - inset_r)):
            wx, wy = x + dx, y + top_h + dy
            rt_shd = dx >= (w * 2) // 3
            if dy == 0:
                c.P(wx, wy, shd_mat, 3 if not rt_shd else 2)
            elif is_groove:
                c.P(wx, wy, shd_mat if not rt_shd else "soil", 3 if not rt_shd else 1)
            else:
                m_cur = shd_mat if (rt_shd or (h32(wx // 4, wy // 2, seed + 29) % 3 == 0)) else face_mat
                tb = (ft - 2) if rt_shd else (ft - 1 if dy >= front_h - 2 else ft)
                tb = max(1, min(c.ramp_len(m_cur) - 2, tb))
                _, t = tex_cluster(wx, wy, m_cur, tb, s=seed + 41, scale=3, amt=0.34)
                c.P(wx, wy, m_cur, max(1, min(c.ramp_len(m_cur) - 1, t)))


def paint_oasis_moss(c: MaterialCanvas, x: int, y: int, w: int, h: int, *, cool: bool = False, seed: int = 1) -> None:
    """Paint a damp 3/4 oasis moss/succulent cushion in 2-4px stepped clusters."""
    mat_a = "green" if cool else "moss"
    mat_b = "teal" if cool else "foliage"
    for dy in range(h):
        inset = 1 if (dy in (0, h - 1) and w >= 5) else 0
        for dx in range(inset, max(inset + 2, w - inset)):
            wx, wy = x + dx, y + dy
            mat = mat_b if (h32(wx // 3, wy // 2, seed) % 3 == 0) else mat_a
            base = 4 if (dy < h // 2 and dx < (w * 3) // 5) else (3 if dy < h - 1 else 2)
            _, t = tex_cluster(wx, wy, mat, base, s=seed + 17, scale=3, amt=0.32)
            c.P(wx, wy, mat, max(1, min(c.ramp_len(mat) - 1, t)))
    stamp_pad(c, x + 1, y, max(2, w // 3), 2, mat_a, 5)


def paint_spans_clustered(
    c: MaterialCanvas,
    x_off: int,
    y_off: int,
    spans: list[tuple[int, int]],
    mat_a: str,
    mat_b: str,
    base_t: int,
    *,
    seed: int = 1,
) -> None:
    """Paint an organic ground decal patch using 2-4px clusters."""
    h = len(spans)
    for dy, (x0, x1) in enumerate(spans):
        for dx in range(x0, x1 + 1):
            wx, wy = x_off + dx, y_off + dy
            mat = mat_b if (h32(wx // 3, wy // 2, seed) % 3 == 0) else mat_a
            n = c.ramp_len(mat)
            tb = max(1, min(n - 2, base_t + (1 if dy == 0 else (-1 if dy == h - 1 else 0))))
            _, t = tex_cluster(wx, wy, mat, tb, s=seed + 13, scale=3, amt=0.38)
            c.P(wx, wy, mat, max(0, min(n - 1, t)))


def clustered_foot_shadow(c: MaterialCanvas, x: int, y: int, w: int, *, h: int = 2, seed: int = 1) -> None:
    """Paint a grounded 2px opaque shadow modulated across ink/soil tones (ONLY for solid props!)."""
    for dy in range(h):
        inset = 1 if (dy == h - 1 and w >= 6) else 0
        for dx in range(inset, max(inset, w - inset)):
            px, py = x + dx, y + dy
            if 0 <= px < c.w and 0 <= py < c.h and not c.on(px, py):
                band = ((dx + seed) // 4 + dy) % 3
                mat, tone = ("ink", 0) if band == 0 else (("soil", 0) if band == 1 else ("ink", 1))
                c.P(px, py, mat, tone)


def polish_canvas(c: MaterialCanvas, *, decal: bool = False, preserve_mats: tuple[str, ...] = ("ink",)) -> None:
    """Remove 1px isolated confetti and apply directional sel-out for solid props."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] in preserve_mats:
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(set(orth), key=orth.count)
                    c.P(x, y, best[0], best[1])

    if decal:
        return

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    cy_mid = c.h * 0.50
    for y in range(c.h):
        for x in range(c.w):
            cur = snap[y][x]
            if cur is None or cur[0] in preserve_mats:
                continue
            mat, tone = cur
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if dn_e or (rt_e and not up_e and y >= cy_mid):
                floor_t = 1 if (x // 3) % 2 == 0 else 0
                c.P(x, y, mat, min(tone, floor_t))
            elif rt_e and not up_e:
                c.P(x, y, mat, min(tone, max(1, tone - 1)))


def paint_alcove_hollow(c: MaterialCanvas, cx_a: int, y0: int, y1: int, half_w_max: float) -> None:
    """Carve a 3/4 shaded desert sandstone alcove hollow with overhanging lintel shadow & sandy floor."""
    h_span = max(1.0, float(y1 - y0))
    for y in range(y0, y1 + 1):
        ny = (y - (y0 + h_span * 0.55)) / (h_span * 0.55)
        half_w = int(round(half_w_max * math.sqrt(max(0.18, 1.0 - min(0.0, ny) ** 2 * 0.90))))
        for x in range(cx_a - half_w, cx_a + half_w + 1):
            if y <= y0 + 2:
                c.P(x, y, "wood", 2 if x < cx_a else 1)
            elif y >= y1 - 3:
                band = (x // 3 + y) % 3
                c.P(x, y, "soil" if band != 0 else "cedar", 2 if x < cx_a + 2 else 1)
            else:
                deep = (x > cx_a - 3) and (y0 + 3 <= y <= y1 - 4)
                band_d = ((x // 3) + (y // 2)) % 3
                if deep:
                    mat_i = "ink" if band_d == 0 else ("darkwood" if band_d == 1 else "soil")
                    t_i = 0 if band_d < 2 else 1
                else:
                    mat_i = "soil" if band_d != 0 else "wood"
                    t_i = 1 if x >= cx_a else 2
                c.P(x, y, mat_i, t_i)
    c.HL(cx_a - int(half_w_max) + 2, y0 - 1, int(half_w_max * 2) - 3, "cha", 3)
    c.VL(cx_a - int(half_w_max), y0 + 3, max(3, y1 - y0 - 6), "cedar", 4)


# ═══════════════════════════════════════════════════════════════════════════
# 1 & 2. de-w05-rock-sandstone-arch-sm-v2 & -v3 (48x48, formClass=B)
# ═══════════════════════════════════════════════════════════════════════════


def build_rock_sandstone_arch_sm_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Asymmetric upper-right crowned desert mesa overhanging a left-center shaded alcove + wide right terrace."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Upper-left secondary stepped sandstone shoulder (occupies top-left cell (0,0) & mid-left (0,1))
    sculpt_sandstone_34(
        c, 3, 8, 18, 6, 15,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=19,
    )
    c.R(5, 17, 13, 2, "rooftile", 5)

    # 2. Dominant upper-right/center 3/4 sandstone mesa caprock (x=15..45, y=4..31 -> wide 8px horizontal plateau top!)
    sculpt_sandstone_34(
        c, 15, 4, 30, 8, 19,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=31,
    )
    stamp_pad(c, 18, 5, 7, 3, "cream", 6)
    stamp_pad(c, 26, 6, 6, 3, "straw", 5)
    stamp_pad(c, 33, 7, 7, 3, "straw", 4)

    # Warm ochre-terracotta wind-eroded strata across upper mesa cliff
    for sy, mat_s, t_s in ((15, "rooftile", 5), (19, "brick", 4), (23, "floorwood", 4)):
        for sx in range(16, 44):
            if (sx + sy) % 5 != 0:
                c.P(sx, sy, mat_s, t_s - (1 if sx > 33 else 0))

    # 3. Left buttress toe & broad projecting lower-right 3/4 sandstone bench terrace (x=25..46, y=24..40)
    sculpt_sandstone_34(
        c, 2, 24, 13, 5, 12,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=47,
    )
    sculpt_sandstone_34(
        c, 25, 24, 20, 6, 13,
        top_mat="straw", warm_mat="cream", face_mat="cedar", shd_mat="soil",
        tt=5, ft=3, seed=59,
    )
    c.R(27, 33, 15, 2, "brick", 4)

    # 4. Left-center shaded wind-eroded desert alcove hollow (cx=18, y=21..39)
    paint_alcove_hollow(c, cx_a=18, y0=21, y1=39, half_w_max=7.2)
    sculpt_sandstone_34(
        c, 11, 37, 13, 3, 3,
        top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil",
        tt=4, ft=2, seed=71,
    )

    # 5. Oasis desert moss & blooming prickly succulent on the wide lower-right terrace & left base
    paint_oasis_moss(c, 28, 23, 9, 4, cool=True, seed=83)
    c.R(31, 22, 3, 2, "pink", 5)
    paint_oasis_moss(c, 4, 36, 7, 4, cool=False, seed=97)

    polish_canvas(c, decal=False, preserve_mats=("ink", "pink"))
    clustered_foot_shadow(c, 3, 41, 42, h=2, seed=11)
    return c


def build_rock_sandstone_arch_sm_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-monolith natural desert sandstone bridge-arch spanning a right-center alcove + left stepped terrace."""
    c = MaterialCanvas(48, 48, ramps)

    # 1. Right-rear towering sandstone monolith column (x=27..45, y=5..39 -> 7px horizontal 3/4 caprock top!)
    sculpt_sandstone_34(
        c, 27, 5, 18, 7, 27,
        top_mat="straw", warm_mat="cream", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=17,
    )
    # Tall left sandstone monolith column (x=3..21, y=4..38 -> 7px horizontal 3/4 caprock top!)
    sculpt_sandstone_34(
        c, 3, 4, 18, 7, 26,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=29,
    )

    # 2. Spanning 3/4 natural sandstone arch lintel bridge joining the two monoliths (x=14..35, y=8..21 -> 6px flat top!)
    sculpt_sandstone_34(
        c, 14, 8, 21, 6, 8,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=43,
    )
    stamp_pad(c, 6, 5, 7, 3, "cream", 6)
    stamp_pad(c, 17, 9, 8, 3, "cream", 6)

    # Horizontal terracotta-ochre desert strata lines across pillars & bridge
    for sy, mat_s, t_s in ((16, "rooftile", 5), (21, "brick", 5), (27, "floorwood", 4)):
        for sx in range(4, 44):
            if c.on(sx, sy) and (sx + sy) % 4 != 0:
                c.P(sx, sy, mat_s, t_s - (1 if sx > 28 else 0))

    # 3. Broad stepped foreground-left sandstone ledge (x=3..20, y=26..40) & right-base boulder (x=33..46, y=29..40)
    sculpt_sandstone_34(
        c, 3, 26, 17, 6, 9,
        top_mat="cream", warm_mat="straw", face_mat="cedar", shd_mat="cha",
        tt=5, ft=4, seed=57,
    )
    sculpt_sandstone_34(
        c, 33, 28, 13, 5, 8,
        top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil",
        tt=4, ft=3, seed=69,
    )

    # 4. Deep shaded bridge-alcove hollow framed beneath the central-right arch span (cx=26, y=20..39)
    paint_alcove_hollow(c, cx_a=26, y0=20, y1=39, half_w_max=7.5)
    sculpt_sandstone_34(
        c, 19, 37, 14, 3, 3,
        top_mat="straw", warm_mat="cedar", face_mat="cha", shd_mat="soil",
        tt=4, ft=2, seed=81,
    )

    # 5. Hardy blue-green agave/moss pads on the stepped left ledge & upper bridge saddle
    paint_oasis_moss(c, 5, 25, 9, 4, cool=True, seed=91)
    c.R(8, 24, 3, 2, "yellow", 5)
    paint_oasis_moss(c, 22, 7, 7, 3, cool=False, seed=103)

    polish_canvas(c, decal=False, preserve_mats=("ink", "yellow"))
    clustered_foot_shadow(c, 3, 41, 42, h=2, seed=13)
    return c


# ═══════════════════════════════════════════════════════════════════════════
# 3 & 4. de-w05-water-oasis-puddle-v2 & -v3 (32x32, formClass=C, decal=True)
# ═══════════════════════════════════════════════════════════════════════════


def paint_water_lobes(c: MaterialCanvas, lobes: tuple[tuple[int, int, list[tuple[int, int]]], ...], *, seed: int = 1) -> None:
    """Fill organic 3/4 puddle water basins with modulated blue & turquoise clusters (fl <= 0.03)."""
    for wx0, wy0, spans in lobes:
        for dy, (x0, x1) in enumerate(spans):
            for dx in range(x0, x1 + 1):
                px, py = wx0 + dx, wy0 + dy
                band = ((px // 3) + (py // 2) + h32(px // 3, py // 2, seed)) % 4
                if dy == 0:
                    c.P(px, py, "teal" if band % 2 == 0 else "blue", 2)
                elif dx in (x0, x1):
                    c.P(px, py, "teal", 4 if band < 2 else 3)
                else:
                    tone = 5 if band == 0 else (4 if band == 1 else (3 if band == 2 else 2))
                    c.P(px, py, "blue", tone)


def build_water_oasis_puddle_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Diagonal NE-to-SW crescent oasis seep puddle + NW & SE splash pockets (decal=True, zero foot_shadow)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp oasis moss & sandy verge rims across all 4 quadrants (~60% transparent!)
    rim_lobes = (
        # Upper-right main spring seep lobe (cell (1,0))
        (14, 3, [(3, 12), (1, 14), (0, 15), (0, 15), (0, 14), (1, 13), (2, 11), (4, 9)], "moss", "green", 2, 19),
        # Lower-left connected oasis basin lobe (cells (0,1) + center)
        (2, 14, [(4, 14), (2, 16), (0, 17), (0, 17), (0, 17), (0, 16), (1, 15), (2, 13), (4, 11)], "moss", "foliage", 2, 37),
        # Top-left small satellite seep pocket (cell (0,0))
        (3, 3, [(2, 7), (0, 9), (0, 9), (1, 8), (3, 6)], "straw", "moss", 3, 53),
        # Bottom-right small satellite splash pocket (cell (1,1))
        (20, 20, [(2, 7), (0, 9), (0, 9), (1, 8), (3, 6)], "foliage", "moss", 2, 71),
    )
    for rx, ry, spans, ma, mb, bt, s in rim_lobes:
        paint_spans_clustered(c, rx, ry, spans, ma, mb, bt, seed=s)

    # 2. Clear BLUE & turquoise oasis water interiors (rich blue animation hook!)
    water_lobes = (
        (15, 4, [(3, 10), (1, 12), (0, 13), (0, 13), (0, 12), (2, 9)]),
        (3, 15, [(4, 12), (2, 14), (0, 15), (0, 15), (0, 15), (1, 13), (3, 10)]),
        (4, 4, [(1, 5), (0, 7), (1, 6)]),
        (21, 21, [(1, 5), (0, 7), (1, 6)]),
    )
    paint_water_lobes(c, water_lobes, seed=67)

    # Sky reflection ripples & floating golden acacia bloom / green water-fern pad
    c.R(19, 6, 4, 2, "glass", 5)
    c.HL(20, 6, 3, "coolwhite", 5)
    c.R(7, 17, 5, 2, "glass", 5)
    c.HL(8, 17, 3, "coolwhite", 5)
    c.R(12, 20, 4, 2, "glass", 4)
    c.R(6, 5, 2, 2, "coolwhite", 5)
    c.R(23, 22, 2, 2, "glass", 5)

    c.R(14, 17, 3, 2, "yellow", 5)
    c.P(15, 17, "white", 6)
    c.R(23, 8, 3, 2, "green", 5)

    polish_canvas(c, decal=True, preserve_mats=("white", "coolwhite", "yellow"))
    return c


def build_water_oasis_puddle_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin transverse upper seep & lower-right oasis pool joined by trickle neck + SW mossy seep (decal=True)."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Damp oasis moss & sandy verge rims across all 4 quadrants (~59% transparent!)
    rim_lobes = (
        # Broad upper transverse seep pool spanning (0,0) -> (1,0)
        (3, 3, [(3, 18), (1, 21), (0, 22), (0, 22), (0, 21), (1, 19), (3, 16)], "moss", "foliage", 2, 23),
        # Central connecting seep neck + wide lower-right pool in (1,1)
        (12, 10, [(1, 6), (0, 7), (0, 8), (1, 8)], "straw", "moss", 3, 41),
        (13, 14, [(2, 13), (1, 15), (0, 16), (0, 16), (0, 16), (0, 15), (1, 14), (3, 12)], "moss", "green", 2, 59),
        # Distinct lower-left mossy splash puddle in (0,1)
        (2, 18, [(2, 7), (0, 9), (0, 9), (0, 9), (1, 8), (3, 6)], "foliage", "moss", 2, 79),
    )
    for rx, ry, spans, ma, mb, bt, s in rim_lobes:
        paint_spans_clustered(c, rx, ry, spans, ma, mb, bt, seed=s)

    # 2. Sparkling clear BLUE water interior across upper basin, trickle channel, & lower pools
    water_lobes = (
        (4, 4, [(3, 16), (1, 19), (0, 20), (0, 20), (2, 17)]),
        (13, 10, [(1, 4), (0, 5), (0, 6), (1, 6)]),
        (14, 15, [(2, 11), (1, 13), (0, 14), (0, 14), (0, 14), (2, 12)]),
        (3, 19, [(2, 5), (0, 7), (0, 7), (2, 5)]),
    )
    paint_water_lobes(c, water_lobes, seed=89)

    # Sky reflection highlights & floating crimson-pink bougainvillea petals
    c.R(8, 6, 5, 2, "glass", 5)
    c.HL(9, 6, 3, "coolwhite", 5)
    c.R(18, 5, 4, 2, "glass", 4)
    c.R(18, 17, 5, 2, "glass", 5)
    c.HL(19, 17, 3, "coolwhite", 5)
    c.R(5, 20, 3, 2, "coolwhite", 5)

    c.R(15, 7, 3, 2, "pink", 5)
    c.P(16, 7, "white", 6)
    c.R(23, 19, 3, 2, "pink", 4)

    polish_canvas(c, decal=True, preserve_mats=("white", "coolwhite", "pink"))
    return c


BUILDERS = {
    "de-w05-rock-sandstone-arch-sm-v2": build_rock_sandstone_arch_sm_v2,
    "de-w05-rock-sandstone-arch-sm-v3": build_rock_sandstone_arch_sm_v3,
    "de-w05-water-oasis-puddle-v2": build_water_oasis_puddle_v2,
    "de-w05-water-oasis-puddle-v3": build_water_oasis_puddle_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell (rx, ry) where basePng has alpha.max() == 0 and assert non-mirror distinctness."""
    base_arr = np.array(base_img.convert("RGBA"), dtype=np.uint8)
    var_arr = np.array(var_img.convert("RGBA"), dtype=np.uint8)
    if var_arr.shape != base_arr.shape:
        raise ValueError(f"{item_id}: shape mismatch {var_arr.shape} != {base_arr.shape}")
    h, w, _ = base_arr.shape
    for ry in range(h // TILE):
        for rx in range(w // TILE):
            y0, y1 = ry * TILE, (ry + 1) * TILE
            x0, x1 = rx * TILE, (rx + 1) * TILE
            if base_arr[y0:y1, x0:x1, 3].max() == 0:
                var_arr[y0:y1, x0:x1, :] = 0
            elif var_arr[y0:y1, x0:x1, 3].max() == 0:
                raise AssertionError(f"{item_id}: lost occupied 16x16 cell ({rx},{ry}) required by basePng")

    if np.array_equal(var_arr, base_arr):
        raise AssertionError(f"{item_id} is identical to basePng!")
    if np.array_equal(var_arr, np.fliplr(base_arr)):
        raise AssertionError(f"{item_id} is horizontally mirrored basePng!")
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((PACK_ROOT / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["de05_v02"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_path = PACK_ROOT / item["basePng"]
        if not base_path.is_file():
            raise FileNotFoundError(f"Missing basePng {base_path} — generate de05_b03 & de05_b04 first!")
        base_img = Image.open(base_path).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        masked_img = apply_base_cell_mask(canvas.to_image(), base_img, item_id)
        out_path = OUT_DIR / f"{item_id}.png"
        masked_img.save(out_path)
        generated[item_id] = np.array(masked_img, dtype=np.uint8)
        by_variant_of.setdefault(item["variantOf"], []).append(item_id)
        print(f"Generated {out_path.name} ({masked_img.width}x{masked_img.height})")

    for base_id, sibs in by_variant_of.items():
        if len(sibs) != 2:
            raise AssertionError(f"Expected 2 siblings for {base_id}, got {sibs}")
        a, b = generated[sibs[0]], generated[sibs[1]]
        if np.array_equal(a, b):
            raise AssertionError(f"{sibs[0]} is identical to {sibs[1]}!")
        if np.array_equal(a, np.fliplr(b)):
            raise AssertionError(f"{sibs[0]} is horizontally mirrored {sibs[1]}!")


if __name__ == "__main__":
    main()
