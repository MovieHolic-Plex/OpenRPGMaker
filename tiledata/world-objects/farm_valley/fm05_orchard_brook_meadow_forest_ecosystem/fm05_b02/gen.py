#!/usr/bin/env python3
"""fm05_b02 generator: Peach Bloom, Golden Orange, Honey Pear, Meadow Oak, Brook Willow."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, h32  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"
TARGETS = (
    "fm-w05-tree-peach-bloom",
    "fm-w05-tree-golden-orange",
    "fm-w05-tree-honey-pear",
    "fm-w05-tree-meadow-oak",
    "fm-w05-tree-brook-willow",
)


def stamp_pad(c: MaterialCanvas, x: int, y: int, w: int, h: int, mat: str, t: int) -> None:
    """Paint a stepped 2-6px chunky leaf, petal, or moss cluster."""
    w, h = max(2, int(w)), max(2, int(h))
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dy in (0, h - 1) and dx in (0, w - 1):
                continue
            c.P(x + dx, y + dy, mat, t)


def thick_limb(
    c: MaterialCanvas,
    pts: list[tuple[float, float, int]],
    mat_lit: str = "cedar",
    mat_mid: str = "wood",
    mat_shd: str = "darkwood",
    *,
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    horiz: bool = False,
) -> None:
    """Sculpt a curved 3-7px 3D trunk, root, or bough with 45-deg top-left lighting."""
    for idx in range(len(pts) - 1):
        x0, y0, w0 = pts[idx]
        x1, y1, w1 = pts[idx + 1]
        steps = max(int(math.hypot(x1 - x0, y1 - y0) * 2.2), 1)
        for k in range(steps + 1):
            u = k / steps
            cx, cy = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u
            w = max(2, int(round(w0 + (w1 - w0) * u)))
            half = w // 2
            for o in range(-half, -half + w):
                px = int(round(cx)) + (0 if horiz else o)
                py = int(round(cy)) + (o if horiz else 0)
                frac = (o + half) / max(1, w - 1)
                if frac <= 0.30:
                    c.P(px, py, mat_lit, lit_t)
                elif frac <= 0.68:
                    c.P(px, py, mat_mid, mid_t)
                else:
                    c.P(px, py, mat_shd, shd_t)


def paint_trunk_column(
    c: MaterialCanvas,
    x_center: int,
    y_top: int,
    y_bot: int,
    w_top: int,
    w_bot: int,
    *,
    warm_cedar: bool = False,
    seed: int = 7,
) -> None:
    """Sculpt a textured 3/4 bark trunk column."""
    span_y = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / span_y
        w = max(3, int(round(w_top + (w_bot - w_top) * (u * u))))
        xl = x_center - w // 2
        xr = xl + w - 1
        for x in range(xl, xr + 1):
            fx = (x - xl) / max(1, w - 1)
            plate = h32(x // 2, y // 4, seed) % 3
            if warm_cedar:
                if fx < 0.28:
                    c.P(x, y, "cedar", 6 if fx < 0.14 else 5)
                elif fx < 0.60:
                    c.P(x, y, "cedar", 4 if plate != 1 else 3)
                elif fx < 0.82:
                    c.P(x, y, "wood", 3)
                else:
                    c.P(x, y, "wood", 1)
            else:
                if fx < 0.26:
                    c.P(x, y, "cedar" if plate != 2 else "wood", 5 if fx < 0.14 else 4)
                elif fx < 0.56:
                    c.P(x, y, "wood", 4 if plate == 0 else 3)
                elif fx < 0.80:
                    c.P(x, y, "wood", 2)
                else:
                    c.P(x, y, "darkwood" if fx > 0.88 else "wood", 1)


def sculpt_tuft_lobe(
    c: MaterialCanvas,
    cx: int,
    cy: int,
    rx: int,
    ry: int,
    *,
    main_mat: str = "foliage",
    sec_mat: str = "green",
    accent_mat: str | None = "lawn",
    top_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    seed: int = 1,
) -> None:
    """Sculpt one distinct 3D Keyaki leaf/blossom-tuft lobe with serrated shelves & 45-deg top-left light."""
    mask: set[tuple[int, int]] = set()
    for row in range(-ry + 1, ry):
        ny = row / max(1.0, float(ry))
        span = int(round(rx * math.sqrt(max(0.0, 1.0 - ny * ny * 0.90))))
        if span < 2:
            continue
        band = (row + ry) // 2
        jl = (h32(band, 1, seed) % 3) - 1
        jr = (h32(band, 2, seed) % 3) - 1
        for x in range(cx - span + jl, cx + span + jr + 1):
            mask.add((x, cy + row))

    n_tabs = max(7, (rx + ry) // 2 + 2)
    for k in range(n_tabs):
        ang = (k / n_tabs) * math.tau + (h32(k, 3, seed) % 5 - 2) * 0.07
        tx = int(round(cx + math.cos(ang) * (rx - 0.4)))
        ty = int(round(cy + math.sin(ang) * (ry - 0.4)))
        tw, th = 3 + (h32(k, 4, seed) % 3), 2 + (h32(k, 5, seed) % 2)
        for dy in range(th):
            for dx in range(tw):
                if tw >= 4 and th >= 3 and dy in (0, th - 1) and dx in (0, tw - 1):
                    continue
                mask.add((tx - tw // 2 + dx, ty - th // 2 + dy))

    cast_mats = {"foliage", "green", "moss", "lawn", "teal", "pink", "cream"}
    for (x, y) in mask:
        for ox, oy in ((0, 1), (0, 2), (1, 1), (2, 1), (-1, 1)):
            qx, qy = x + ox, y + oy
            if (qx, qy) not in mask and c.on(qx, qy):
                g = c.get(qx, qy)
                if g and g[0] in cast_mats:
                    c.P(qx, qy, g[0], min(g[1], max(0, shd_t - 1)))

    n_main, n_sec = c.ramp_len(main_mat), c.ramp_len(sec_mat)
    for (x, y) in sorted(mask, key=lambda p: (p[1], p[0])):
        nx = (x - cx) / max(1.0, float(rx))
        ny = (y - cy) / max(1.0, float(ry))
        bx, by = x // 3, y // 2
        cj = ((h32(bx, by, seed + 17) % 3) - 1) * 0.14
        lit = -0.54 * nx - 0.80 * ny + cj
        use_sec = h32(bx, by, seed + 31) % 3 == 0
        mat = sec_mat if use_sec else main_mat
        rmax = (n_sec if use_sec else n_main) - 1
        if ny > 0.52 or lit < -0.44:
            t = min(rmax, shd_t)
        elif lit < -0.08:
            t = min(rmax, max(shd_t, mid_t - 1))
        elif lit < 0.34:
            t = min(rmax, mid_t)
        else:
            t = min(rmax, max(mid_t, top_t - 1))
        c.P(x, y, mat, max(0, t))

    fan_offsets = [
        (-rx // 2, -ry // 2, 4, 2, top_t, main_mat),
        (-2, -ry + 2, 4, 2, top_t, sec_mat),
        (2, -ry // 2 + 1, 4, 2, max(mid_t, top_t - 1), accent_mat or main_mat),
        (-rx // 2 + 1, 0, 4, 3, min(n_main - 1, mid_t + 1), main_mat),
        (1, 1, 4, 2, mid_t, sec_mat),
    ]
    for ox, oy, fw, fh, ft, fmat in fan_offsets:
        rmax = c.ramp_len(fmat) - 1
        tone = max(1, min(rmax, ft))
        fx, fy = cx + ox, cy + oy
        for dy in range(fh):
            for dx in range(fw):
                if (dx in (0, fw - 1) and dy == fh - 1) or (fx + dx, fy + dy) not in mask:
                    continue
                c.P(fx + dx, fy + dy, fmat, tone)
        for dx in range(1, fw - 1):
            if (fx + dx, fy + fh) in mask:
                c.P(fx + dx, fy + fh, sec_mat, max(0, min(n_sec - 1, shd_t)))


def draw_willow_curtain(
    c: MaterialCanvas,
    x0: int,
    y_top: int,
    y_bot: int,
    width: int,
    *,
    mat_lit: str = "green",
    mat_shd: str = "foliage",
    lit_t: int = 5,
    mid_t: int = 3,
    shd_t: int = 1,
    sway: int = 1,
    seed: int = 5,
) -> None:
    """Paint a graceful 3-4px trailing willow frond curtain with stepped leaf bands (zero 1px strings)."""
    w = max(3, width)
    span = max(1, y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        u = (y - y_top) / span
        dx_sway = int(round(math.sin(u * 2.6 + (seed % 3) * 0.5) * sway))
        cur_w = max(2, w - (1 if y >= y_bot - 2 else 0))
        band = (y // 3 + h32(x0, y // 3, seed)) % 3
        for ox in range(cur_w):
            px = x0 + dx_sway + ox
            if ox == 0:
                c.P(px, y, mat_lit, lit_t if band != 2 else max(2, lit_t - 1))
            elif ox < cur_w - 1:
                c.P(px, y, mat_lit if band == 0 else mat_shd, mid_t)
            else:
                c.P(px, y, mat_shd, shd_t)


def stamp_orange_fruit(c: MaterialCanvas, x: int, y: int) -> None:
    """Stamp a chunky 3x3 rich tangerine-orange citrus fruit nestled in dark foliage."""
    c.R(x + 1, y + 3, 2, 1, "foliage", 0)
    c.R(x, y, 3, 3, "maple", 5)
    c.R(x, y, 2, 2, "orange", 4)
    c.R(x, y, 2, 1, "yellow", 5)
    c.R(x + 1, y + 2, 2, 1, "maple", 4)


def stamp_pear_fruit(c: MaterialCanvas, x: int, y: int) -> None:
    """Stamp a chunky 3x4 bell-shaped honey-pear cluster."""
    c.R(x + 1, y, 2, 1, "yellow", 4)
    c.R(x, y + 1, 3, 2, "yellow", 4)
    c.R(x, y + 1, 2, 1, "yellow", 5)
    c.R(x + 1, y + 2, 2, 2, "orange", 3)
    c.R(x, y + 3, 2, 1, "yellow", 3)


def cleanup_confetti_and_selout(c: MaterialCanvas) -> None:
    """Merge isolated 1px interior speckles, then apply 45-deg top-left Derek Yu v3.1 sel-out."""
    for _ in range(2):
        snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
        for y in range(c.h):
            for x in range(c.w):
                cur = snap[y][x]
                if cur is None or cur[0] == "ink":
                    continue
                orth = [
                    snap[y + dy][x + dx]
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    if 0 <= x + dx < c.w and 0 <= y + dy < c.h and snap[y + dy][x + dx] is not None
                ]
                if len(orth) >= 3 and cur not in orth:
                    best = max(sorted(set(orth)), key=orth.count)
                    c.P(x, y, best[0], best[1])

    snap = [[c.get(x, y) for x in range(c.w)] for y in range(c.h)]
    foliage_mats = {"foliage", "green", "moss", "lawn", "teal", "pink", "cream"}
    for y in range(c.h):
        for x in range(c.w):
            cell = snap[y][x]
            if cell is None or cell[0] == "ink":
                continue
            mat, tone = cell
            up_e = y == 0 or snap[y - 1][x] is None
            dn_e = y == c.h - 1 or snap[y + 1][x] is None
            lf_e = x == 0 or snap[y][x - 1] is None
            rt_e = x == c.w - 1 or snap[y][x + 1] is None
            if not (up_e or dn_e or lf_e or rt_e):
                continue
            if mat in foliage_mats:
                if dn_e or (rt_e and not up_e):
                    c.P(x, y, mat, min(tone, 0 if (dn_e and rt_e) else 1))
                elif up_e or lf_e:
                    floor_t = 3 if (x < c.w * 0.65 and y < c.h * 0.45) else 2
                    c.P(x, y, mat, max(tone, min(c.ramp_len(mat) - 2, floor_t)))
            else:
                if dn_e:
                    c.P(x, y, mat, min(tone, 0 if y >= c.h - 6 else 1))
                elif rt_e and not up_e:
                    c.P(x, y, mat, min(tone, 1))
                elif lf_e and not up_e:
                    c.P(x, y, mat, max(tone, 2))


def build_tree_peach_bloom(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-peach-bloom (64x64): Sunny 3/4 pink-and-cream blossom canopy over warm cedar trunk."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear spring-green shoots & warm cedar branches
    sculpt_tuft_lobe(c, 15, 29, 9, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=11)
    sculpt_tuft_lobe(c, 48, 30, 9, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=12)
    thick_limb(c, [(28, 36, 5), (19, 30, 4)], "cedar", "cedar", "wood", lit_t=6, mid_t=4, shd_t=2, horiz=True)
    thick_limb(c, [(35, 36, 5), (44, 31, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)

    # 2. Warm cedar trunk & flared roots (staying inside x=17..46 on bottom row y>=48)
    paint_trunk_column(c, 31, 33, 57, 10, 14, warm_cedar=True, seed=15)
    c.R(32, 43, 2, 11, "wood", 1)
    thick_limb(c, [(27, 50, 4), (20, 57, 4)], "cedar", "cedar", "wood", lit_t=5, mid_t=4, shd_t=2)
    thick_limb(c, [(35, 50, 4), (42, 57, 4)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    stamp_pad(c, 18, 56, 27, 4, "green", 3)

    # 3. Multi-lobed sunny pink-and-cream blossom clouds (y=4..44, x=4..59)
    sculpt_tuft_lobe(c, 14, 28, 10, 7, main_mat="pink", sec_mat="cream", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=21)
    sculpt_tuft_lobe(c, 49, 29, 10, 7, main_mat="pink", sec_mat="red", accent_mat="pink", top_t=4, mid_t=2, shd_t=0, seed=22)
    sculpt_tuft_lobe(c, 31, 33, 12, 6, main_mat="pink", sec_mat="cream", accent_mat="pink", top_t=5, mid_t=3, shd_t=1, seed=23)

    sculpt_tuft_lobe(c, 18, 19, 12, 7, main_mat="pink", sec_mat="cream", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=24)
    sculpt_tuft_lobe(c, 45, 20, 12, 7, main_mat="pink", sec_mat="pink", accent_mat="cream", top_t=5, mid_t=3, shd_t=1, seed=25)
    sculpt_tuft_lobe(c, 31, 21, 13, 7, main_mat="pink", sec_mat="cream", accent_mat="coolwhite", top_t=5, mid_t=4, shd_t=1, seed=26)

    sculpt_tuft_lobe(c, 24, 11, 10, 6, main_mat="cream", sec_mat="pink", accent_mat="coolwhite", top_t=6, mid_t=4, shd_t=2, seed=27)
    sculpt_tuft_lobe(c, 39, 12, 10, 6, main_mat="pink", sec_mat="cream", top_t=5, mid_t=4, shd_t=1, seed=28)

    c.R(0, 48, 16, 16, None)
    c.R(48, 48, 16, 16, None)

    cleanup_confetti_and_selout(c)

    # Fresh green leaf buds peeking + fallen blossom petals around roots
    for gx, gy in ((11, 33), (26, 36), (44, 34)):
        c.R(gx, gy, 3, 2, "green", 4)
        c.R(gx + 1, gy + 1, 2, 1, "foliage", 2)
    for px, py, pmat, pt in ((18, 57, "pink", 4), (24, 58, "cream", 6), (37, 57, "pink", 5), (42, 58, "cream", 5)):
        c.R(px, py, 3, 2, pmat, pt)

    c.foot_shadow(18, 59, 28, h=2, mat="ink", t=0)
    return c


def build_tree_golden_orange(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-golden-orange (48x64): Crisp 3/4 rich dark-green citrus crown studded with bright oranges."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Sturdy citrus trunk & root grass collar
    paint_trunk_column(c, 23, 36, 57, 8, 12, seed=31)
    c.R(24, 44, 2, 10, "darkwood", 1)
    thick_limb(c, [(20, 50, 4), (15, 57, 3)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 50, 4), (31, 57, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 12, 56, 24, 4, "foliage", 3)

    # 2. Compact, glossy rich dark-emerald citrus dome crown (foliage + lawn + green)
    sculpt_tuft_lobe(c, 13, 30, 9, 6, main_mat="foliage", sec_mat="lawn", accent_mat="green", top_t=4, mid_t=3, shd_t=0, seed=32)
    sculpt_tuft_lobe(c, 34, 31, 9, 6, main_mat="foliage", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=33)
    sculpt_tuft_lobe(c, 23, 33, 11, 6, main_mat="foliage", sec_mat="lawn", top_t=4, mid_t=3, shd_t=1, seed=34)

    sculpt_tuft_lobe(c, 15, 20, 10, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=35)
    sculpt_tuft_lobe(c, 32, 21, 10, 7, main_mat="foliage", sec_mat="lawn", top_t=4, mid_t=2, shd_t=0, seed=36)
    sculpt_tuft_lobe(c, 24, 21, 11, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=37)

    sculpt_tuft_lobe(c, 20, 11, 9, 6, main_mat="foliage", sec_mat="green", top_t=6, mid_t=4, shd_t=1, seed=38)
    sculpt_tuft_lobe(c, 29, 12, 9, 6, main_mat="foliage", sec_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=39)

    cleanup_confetti_and_selout(c)

    # 3. Bright golden-orange citrus fruits + white citrus blossom buds + 1 fallen orange
    for ox, oy in (
        (9, 27), (14, 17), (20, 10), (23, 22), (30, 14),
        (34, 24), (17, 30), (28, 30), (11, 21), (36, 18),
    ):
        stamp_orange_fruit(c, ox, oy)
    for bx, by in ((17, 13), (26, 17)):
        c.R(bx, by, 2, 2, "cream", 6)
    stamp_orange_fruit(c, 15, 56)

    c.foot_shadow(12, 59, 24, h=2, mat="ink", t=0)
    return c


def build_tree_honey_pear(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-honey-pear (48x64): 3/4 tiered spring-green pear tree bearing golden-yellow fruit clusters."""
    c = MaterialCanvas(48, 64, ramps)

    # 1. Warm cedar/wood trunk & mossy root collar
    paint_trunk_column(c, 23, 37, 57, 8, 11, warm_cedar=True, seed=41)
    thick_limb(c, [(20, 51, 4), (15, 57, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(26, 51, 4), (31, 57, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 13, 56, 22, 4, "green", 3)

    # 2. Upright 3-tiered pyramidal spring-green pear crown (distinct from spherical orange crown!)
    # Lower wide skirt tier (y=26..39)
    sculpt_tuft_lobe(c, 13, 32, 9, 6, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=42)
    sculpt_tuft_lobe(c, 34, 33, 9, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=0, seed=43)
    sculpt_tuft_lobe(c, 24, 34, 10, 6, main_mat="green", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=44)
    # Mid stepped tier (y=15..27)
    sculpt_tuft_lobe(c, 16, 21, 9, 6, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=45)
    sculpt_tuft_lobe(c, 31, 22, 9, 6, main_mat="green", sec_mat="foliage", top_t=4, mid_t=3, shd_t=1, seed=46)
    sculpt_tuft_lobe(c, 24, 22, 9, 6, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=47)
    # Upper conical apex tier (y=4..16)
    sculpt_tuft_lobe(c, 23, 11, 9, 6, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=48)
    sculpt_tuft_lobe(c, 23, 6, 6, 4, main_mat="moss", sec_mat="green", top_t=5, mid_t=4, shd_t=2, seed=49)

    cleanup_confetti_and_selout(c)

    # 3. Bell-shaped golden-yellow honey-pear clusters + 1 fallen pear
    for px, py in (
        (10, 29), (16, 19), (22, 9), (28, 18), (33, 29),
        (21, 26), (27, 31), (15, 31),
    ):
        stamp_pear_fruit(c, px, py)
    c.R(29, 56, 3, 2, "yellow", 4)
    c.R(29, 56, 2, 1, "yellow", 5)

    c.foot_shadow(13, 59, 22, h=2, mat="ink", t=0)
    return c


def build_tree_meadow_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-meadow-oak (64x64): Broad 3/4 Keyaki-tufted sunlit green farm oak casting cool shade."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear cool shaded canopy & wide Y-forked oak boughs
    sculpt_tuft_lobe(c, 15, 25, 10, 6, main_mat="teal", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=51)
    sculpt_tuft_lobe(c, 48, 26, 10, 6, main_mat="foliage", sec_mat="teal", top_t=3, mid_t=1, shd_t=0, seed=52)
    thick_limb(c, [(28, 35, 6), (17, 28, 5), (10, 25, 4)], lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 35, 6), (46, 29, 5), (53, 26, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)

    # 2. Sturdy broad farm oak trunk, bark hollow & mossy root collar (x=17..46 on y>=48)
    paint_trunk_column(c, 31, 32, 57, 11, 16, seed=55)
    c.R(30, 43, 3, 9, "darkwood", 0)
    c.VL(29, 43, 9, "cedar", 4)
    thick_limb(c, [(26, 49, 5), (19, 57, 4)], lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(31, 51, 4), (31, 58, 4)], lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(36, 49, 5), (43, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    stamp_pad(c, 17, 56, 29, 4, "moss", 3)
    stamp_pad(c, 25, 45, 5, 3, "moss", 4)

    # 3. Broad horizontal Keyaki-tufted meadow oak crown (y=4..42, x=3..60)
    sculpt_tuft_lobe(c, 12, 27, 10, 6, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=61)
    sculpt_tuft_lobe(c, 51, 28, 10, 6, main_mat="foliage", sec_mat="teal", top_t=4, mid_t=2, shd_t=0, seed=62)
    sculpt_tuft_lobe(c, 26, 31, 11, 6, main_mat="foliage", sec_mat="lawn", top_t=5, mid_t=3, shd_t=1, seed=63)
    sculpt_tuft_lobe(c, 39, 31, 11, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=2, shd_t=1, seed=64)

    sculpt_tuft_lobe(c, 17, 18, 12, 7, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=65)
    sculpt_tuft_lobe(c, 46, 19, 12, 7, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=66)
    sculpt_tuft_lobe(c, 31, 19, 13, 7, main_mat="foliage", sec_mat="green", accent_mat="lawn", top_t=6, mid_t=4, shd_t=1, seed=67)

    sculpt_tuft_lobe(c, 23, 10, 10, 6, main_mat="green", sec_mat="moss", top_t=5, mid_t=4, shd_t=2, seed=68)
    sculpt_tuft_lobe(c, 40, 11, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=69)

    c.R(0, 48, 16, 16, None)
    c.R(48, 48, 16, 16, None)

    cleanup_confetti_and_selout(c)

    # Tiny yellow meadow buttercups & cool stone beside oak root
    c.R(19, 57, 3, 2, "yellow", 5)
    c.R(41, 56, 4, 3, "stone", 4)
    c.HL(41, 58, 4, "stone", 1)

    c.foot_shadow(17, 59, 30, h=2, mat="ink", t=0)
    return c


def build_tree_brook_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """fm-w05-tree-brook-willow (64x64): Graceful 3/4 trailing lime-and-emerald willow curtains beside waterside roots."""
    c = MaterialCanvas(64, 64, ramps)

    # 1. Rear dark-emerald & teal willow curtain backdrop (creates cavernous 3/4 depth behind trunk!)
    for rx, y0, yb, sd in ((10, 20, 43, 71), (16, 18, 45, 72), (44, 18, 45, 73), (50, 20, 43, 74)):
        draw_willow_curtain(c, rx, y0, yb, 4, mat_lit="teal", mat_shd="foliage", lit_t=3, mid_t=2, shd_t=0, sway=1, seed=sd)

    # 2. Gracefully curving waterside willow trunk, mossy river stones & blue brook splash (x=17..46 on y>=48)
    thick_limb(c, [(31, 56, 11), (29, 45, 9), (30, 33, 8), (32, 23, 7)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(29, 27, 5), (18, 20, 4), (10, 22, 3)], "cedar", "wood", "wood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(33, 27, 5), (44, 20, 4), (52, 22, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(27, 51, 4), (20, 57, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(35, 51, 4), (42, 57, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    # Waterside mossy stones & blue brook water edge at roots
    stamp_pad(c, 17, 55, 29, 5, "moss", 3)
    c.R(36, 56, 9, 3, "blue", 4)
    c.R(38, 56, 5, 1, "coolwhite", 5)
    c.R(18, 55, 6, 4, "stone", 4)
    c.HL(18, 58, 6, "stone", 1)

    # 3. Upper fountain-arched willow crown domes (y=4..24)
    sculpt_tuft_lobe(c, 17, 17, 11, 6, main_mat="green", sec_mat="moss", accent_mat="foliage", top_t=5, mid_t=4, shd_t=1, seed=81)
    sculpt_tuft_lobe(c, 46, 18, 11, 6, main_mat="foliage", sec_mat="green", accent_mat="teal", top_t=5, mid_t=3, shd_t=1, seed=82)
    sculpt_tuft_lobe(c, 31, 13, 13, 7, main_mat="green", sec_mat="foliage", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=83)
    sculpt_tuft_lobe(c, 26, 8, 9, 5, main_mat="moss", sec_mat="green", top_t=5, mid_t=4, shd_t=2, seed=84)
    sculpt_tuft_lobe(c, 38, 9, 9, 5, main_mat="green", sec_mat="foliage", top_t=5, mid_t=3, shd_t=1, seed=85)

    # 4. Cascading front 3-4px lime-and-emerald willow curtains (staggered lengths so trunk peeks cleanly!)
    front_curtains = [
        (6, 18, 41, 3, "green", "foliage", 5, 4, 1, 86),
        (11, 16, 45, 4, "moss", "green", 5, 4, 2, 87),
        (17, 17, 43, 4, "green", "foliage", 5, 3, 1, 88),
        (23, 15, 39, 3, "moss", "foliage", 5, 4, 1, 89),
        (36, 16, 40, 3, "green", "foliage", 4, 3, 1, 90),
        (41, 17, 44, 4, "foliage", "teal", 5, 3, 1, 91),
        (47, 16, 45, 4, "green", "foliage", 4, 3, 1, 92),
        (53, 19, 41, 3, "foliage", "teal", 4, 2, 0, 93),
    ]
    for cx, y0, yb, cw, ml, ms, lt, mt, st, sd in front_curtains:
        draw_willow_curtain(c, cx, y0, yb, cw, mat_lit=ml, mat_shd=ms, lit_t=lt, mid_t=mt, shd_t=st, sway=1, seed=sd)

    c.R(0, 48, 16, 16, None)
    c.R(48, 48, 16, 16, None)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(17, 59, 29, h=2, mat="ink", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    builders = {
        "fm-w05-tree-peach-bloom": build_tree_peach_bloom,
        "fm-w05-tree-golden-orange": build_tree_golden_orange,
        "fm-w05-tree-honey-pear": build_tree_honey_pear,
        "fm-w05-tree-meadow-oak": build_tree_meadow_oak,
        "fm-w05-tree-brook-willow": build_tree_brook_willow,
    }
    for sprite_id in TARGETS:
        canvas = builders[sprite_id](ramps)
        out_path = OUT_DIR / f"{sprite_id}.png"
        canvas.save(out_path)
        print(f"Generated {out_path} ({canvas.w}x{canvas.h})")


if __name__ == "__main__":
    main()
