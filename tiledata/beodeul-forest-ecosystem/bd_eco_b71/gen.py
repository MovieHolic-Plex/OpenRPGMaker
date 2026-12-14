#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b71 (4 ruin sprites).

Craft mode: OPRN v5 + Derek Yu v3.1 (jagged stepped 2-5px moss/foliage clusters,
45-deg top-left lighting, unmistakable 30-45% 3/4 top planes, Y-depth staggering,
flat 2:1 foreshortened mosaic decal, open sunlit crowns, zero 1px noise, zero #000000).
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b71/pieces"


def paint_moss_pad(
    c: MaterialCanvas, x0: int, y0: int, w: int, h: int, *,
    mat: str = "moss_olive", hi: int = 5, mid: int = 3, lo: int = 1, shape: int = 0,
) -> None:
    """Paint a crisp corner-nipped 2-6px stepped moss/turf cluster (zero smooth circles)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and shape % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and shape % 3 == 0) or dx == w - 1):
                    continue
            if (dy == 0 and dx < w - 1) or (dx == 0 and dy < h - 1):
                t = hi
            elif dy == h - 1 and dx >= w // 2:
                t = lo
            elif dy == h - 1 or dx == w - 1:
                t = max(lo, mid - 1)
            else:
                t = mid + (1 if (dx + dy) <= (w + h) // 3 else 0)
            c.P(x0 + dx, y0 + dy, mat, t)


def build_roman_milestone(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-ruin-roman-milestone (16x32, 1x2, formClass=A, decal=False)."""
    c = MaterialCanvas(16, 32, ramps)

    # 1) Grounded mossy turf base mound (y=23..29)
    paint_moss_pad(c, 1, 24, 7, 4, mat="oak_foliage", hi=4, mid=3, lo=1, shape=1)
    paint_moss_pad(c, 8, 24, 7, 5, mat="oak_foliage", hi=4, mid=2, lo=0, shape=2)
    paint_moss_pad(c, 3, 23, 6, 3, mat="moss_olive", hi=5, mid=4, lo=2, shape=0)

    # 2) Half-sunk weathered 3/4 slate plinth (x=3..12, y=21..26)
    c.HL(3, 21, 5, "slate_stone", 5)
    c.HL(8, 21, 4, "slate_stone", 3)
    c.HL(3, 22, 6, "slate_stone", 4)
    c.HL(9, 22, 4, "slate_stone", 2)
    for py in range(23, 27):
        for dx, t in enumerate([3, 2, 2, 2, 2, 1, 1, 1, 0, 0]):
            c.P(3 + dx, py, "slate_stone", t)

    # 3) Smoothly tilted cylindrical 3/4 weathered Roman marble shaft (y=7..23)
    # Continuous subtle rightward lean: x_center shifts smoothly from 7.5 (base) to 8.5 (top)
    shaft_tones = [4, 5, 5, 4, 3, 2, 1, 0]
    for py in range(7, 24):
        cx = 8.6 - (py - 7) * 0.065
        x0 = int(round(cx - 3.5))
        for lx in range(8):
            px = x0 + lx
            base_t = shaft_tones[lx]
            if 1 <= lx <= 5:
                _, ct = tex_cluster(px, py, "roman_marble", base_t, s=31, scale=3, amt=0.26)
                t = max(1, min(6, ct))
            else:
                t = base_t
            if lx in (1, 2) and py <= 13:
                t = 6 if (lx == 1 and py <= 11) else 5
            if py == 9:  # curved 3/4 under-cap necking groove
                t = max(0, t - (2 if lx >= 3 else 1))
            elif py == 10 and lx <= 4:
                t = min(6, t + 1)
            if py >= 22 and lx >= 3:
                t = max(0, t - 1)
            c.P(px, py, "roman_marble", t)

    # Chiseled Roman numeral "X" + distance bar incised on front face (y=12..18)
    for px, py, t in [
        (6, 12, 5), (7, 12, 5), (8, 12, 4), (9, 12, 3),
        (6, 14, 2), (9, 14, 1), (7, 15, 2), (8, 15, 1),
        (7, 16, 2), (8, 16, 1), (6, 17, 2), (9, 17, 1),
        (7, 18, 5), (8, 18, 4), (8, 19, 1), (9, 19, 1), (7, 20, 2),
    ]:
        c.P(px, py, "roman_marble", t)

    # 4) Unmistakable 3/4 tilted elliptical top plane (y=4..8, open sunlit crown!)
    top_rows = [
        (4, 6, [6, 6, 6, 5, 5]),
        (5, 5, [6, 6, 6, 5, 5, 4, 4]),
        (6, 5, [6, 6, 5, 5, 4, 4, 3, 2]),
        (7, 5, [5, 5, 5, 4, 4, 3, 3, 2]),
        (8, 6, [6, 6, 6, 5, 5, 3]),  # curved 1px bright front ellipse lip
    ]
    for py, x0, tones in top_rows:
        for dx, t in enumerate(tones):
            c.P(x0 + dx, py, "roman_marble", t)

    # Moss cushions clinging to chipped upper-right rim & lower shaft
    paint_moss_pad(c, 10, 5, 3, 2, mat="moss_olive", hi=5, mid=4, lo=2, shape=1)
    c.P(11, 7, "moss_olive", 2)
    paint_moss_pad(c, 3, 21, 4, 3, mat="moss_olive", hi=5, mid=4, lo=2, shape=2)
    paint_moss_pad(c, 2, 25, 6, 4, mat="moss_olive", hi=5, mid=3, lo=1, shape=0)
    paint_moss_pad(c, 7, 26, 6, 3, mat="oak_foliage", hi=5, mid=3, lo=1, shape=1)

    # Wildflowers in mossy turf (left golden buttercup + right rose blossom, >=2-3px clusters)
    c.R(1, 24, 2, 2, "ginkgo_gold", 5)
    c.P(3, 25, "ginkgo_gold", 4)
    c.HL(1, 26, 2, "lush_green", 5)
    c.R(12, 24, 2, 2, "cherry_pink", 5)
    c.P(13, 25, "cherry_pink", 3)
    c.HL(11, 25, 2, "lush_green", 4)

    c.foot_shadow(2, 29, 12, h=2, mat="oak_foliage", t=0)
    return c


def _draw_stone_pier(c: MaterialCanvas, x0: int, y_top: int, y_bot: int, *, seed: int) -> None:
    """Sculpt a 7px-wide 3/4 stone pier (2px lit left return + 5px front ashlar face)."""
    for py in range(y_top, y_bot):
        ry = py - y_top
        is_seam, is_bevel = ry in (7, 15), ry in (8, 16)
        for dx in range(7):
            px = x0 + dx
            if dx == 0:
                t = 3 if is_seam else (5 if ry < 10 else 4)
            elif dx == 1:
                t = 2 if is_seam else 4
            elif dx == 6:
                t = 0
            else:
                _, ct = tex_cluster(px, py, "slate_stone", 2, s=seed, scale=3, amt=0.32)
                t = 1 if is_seam else max(1, min(3, ct))
                if is_bevel and dx <= 4:
                    t = min(4, t + 1)
            c.P(px, py, "slate_stone", max(0, t - 2) if ry <= 1 else t)


def _draw_stepped_plinth(c: MaterialCanvas, x0: int, y0: int, *, seed: int) -> None:
    """Sculpt an 11x7 stepped 3/4 stone plinth base (3px lit top ledge + 4px front face)."""
    for dy in range(3):
        for dx in range(11):
            if dy == 0 and dx in (0, 10):
                continue
            _, ct = tex_cluster(x0 + dx, y0 + dy, "slate_stone", 4, s=seed, scale=3, amt=0.25)
            t = 3 if dx >= 9 else (5 if (dx < 5 and dy >= 1) else max(3, min(5, ct)))
            c.P(x0 + dx, y0 + dy, "slate_stone", t)
    for dy in range(3, 7):
        for dx in range(11):
            if dx <= 1:
                t = 4 if dy < 6 else 3
            elif dx == 10 or dy == 6:
                t = 0
            else:
                _, ct = tex_cluster(x0 + dx, y0 + dy, "slate_stone", 2, s=seed + 9, scale=3, amt=0.30)
                t = 1 if (dy == 3 or dx >= 8) else max(1, min(3, ct))
            c.P(x0 + dx, y0 + dy, "slate_stone", t)


def build_bell_frame(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-ruin-bell-frame (32x48, 2x3, formClass=A, decal=False)."""
    c = MaterialCanvas(32, 48, ramps)

    # 1) Y-depth staggered 3/4 stone piers & plinths (right-back 2px higher than left-front)
    _draw_stepped_plinth(c, 19, 35, seed=41)
    _draw_stone_pier(c, 21, 15, 36, seed=43)
    c.box3(20, 13, 8, 2, 2, "slate_stone", tt=4, ft=2, back=False, seed=47)

    _draw_stepped_plinth(c, 2, 37, seed=19)
    _draw_stone_pier(c, 4, 16, 38, seed=23)
    c.box3(3, 14, 8, 2, 2, "slate_stone", tt=4, ft=2, back=False, seed=29)

    # 2) Massive unified 3/4 stone lintel beam (x=2..29, y=4..15, 6px top slab = 50% top plane!)
    for dy in range(6):
        py = 4 + dy
        lx, rx = (3 if dy == 0 else 2), (27 if dy == 0 else (28 if dy == 1 else 29))
        for px in range(lx, rx + 1):
            if dy == 0 and px in (15, 16, 26, 27):
                continue
            base = 5 if (px < 15 and dy >= 1) else 4
            _, ct = tex_cluster(px, py, "slate_stone", base, s=61, scale=3, amt=0.28)
            c.P(px, py, "slate_stone", min(3, ct) if px >= 25 else max(3, min(5, ct)))

    c.HL(2, 10, 20, "slate_stone", 5)
    c.HL(22, 10, 8, "slate_stone", 4)
    for dy in range(4):
        py = 11 + dy
        for px in range(2, 30):
            if px <= 3:
                t = 4 if dy < 3 else 3
            elif px == 29:
                t = 0
            else:
                _, ct = tex_cluster(px, py, "slate_stone", 2, s=73, scale=3, amt=0.34)
                t = 1 if (dy == 0 or px >= 24) else max(1, min(3, ct))
            c.P(px, py, "slate_stone", t)
    c.HL(3, 15, 26, "slate_stone", 0)

    # Carved Roman marble keystone block in center of lintel (x=13..18, y=5..14)
    for py in range(5, 10):
        c.HL(13, py, 5, "roman_marble", 5 if py < 9 else 6)
    c.HL(13, 10, 6, "roman_marble", 6)
    for py in range(11, 15):
        for dx, (m, t) in enumerate([
            ("roman_marble", 4), ("roman_marble", 3), ("roman_marble", 3),
            ("roman_marble", 2), ("roman_marble", 1), ("slate_stone", 0),
        ]):
            c.P(13 + dx, py, m, t)

    # 3) Suspended tarnished green-patina bronze forest bell (x=10..21, y=15..33)
    c.R(13, 15, 6, 2, "oak_bark", 2)
    c.HL(13, 15, 3, "oak_bark", 3)
    c.P(18, 16, "oak_bark", 0)
    c.R(15, 17, 2, 2, "ginkgo_gold", 3)
    c.P(15, 17, "ginkgo_gold", 4)
    c.P(16, 18, "ginkgo_gold", 1)

    bell_rows = [
        (19, 14, [("glow_cyan", 5), ("glow_cyan", 5), ("pine_teal", 4), ("pine_teal", 4)]),
        (20, 13, [("glow_cyan", 5), ("glow_cyan", 5), ("glow_cyan", 5), ("pine_teal", 4), ("pine_teal", 4), ("pine_teal", 2)]),
        (21, 13, [("glow_cyan", 4), ("glow_cyan", 5), ("pine_teal", 5), ("pine_teal", 4), ("pine_teal", 3), ("pine_teal", 1)]),
        (22, 12, [("pine_teal", 4), ("glow_cyan", 5), ("glow_cyan", 4), ("pine_teal", 4), ("pine_teal", 3), ("pine_teal", 2), ("pine_teal", 1), ("pine_teal", 0)]),
        (23, 12, [("pine_teal", 4), ("glow_cyan", 4), ("pine_teal", 5), ("pine_teal", 4), ("pine_teal", 3), ("pine_teal", 2), ("pine_teal", 1), ("pine_teal", 0)]),
        (24, 12, [("ginkgo_gold", 3), ("ginkgo_gold", 4), ("ginkgo_gold", 4), ("ginkgo_gold", 3), ("ginkgo_gold", 2), ("ginkgo_gold", 2), ("ginkgo_gold", 1), ("ginkgo_gold", 0)]),
        (25, 12, [("pine_teal", 3), ("glow_cyan", 4), ("ginkgo_gold", 3), ("pine_teal", 3), ("ginkgo_gold", 2), ("pine_teal", 2), ("pine_teal", 1), ("pine_teal", 0)]),
        (26, 11, [("pine_teal", 3), ("glow_cyan", 4), ("glow_cyan", 4), ("pine_teal", 4), ("pine_teal", 3), ("pine_teal", 3), ("pine_teal", 2), ("pine_teal", 1), ("pine_teal", 1), ("pine_teal", 0)]),
        (27, 11, [("pine_teal", 3), ("glow_cyan", 4), ("pine_teal", 5), ("pine_teal", 4), ("pine_teal", 3), ("pine_teal", 2), ("pine_teal", 2), ("pine_teal", 1), ("pine_teal", 1), ("pine_teal", 0)]),
        (28, 11, [("pine_teal", 4), ("glow_cyan", 5), ("glow_cyan", 4), ("pine_teal", 4), ("pine_teal", 3), ("pine_teal", 2), ("pine_teal", 2), ("pine_teal", 1), ("pine_teal", 0), ("pine_teal", 0)]),
        (29, 10, [("ginkgo_gold", 3), ("ginkgo_gold", 5), ("ginkgo_gold", 4), ("glow_cyan", 4), ("ginkgo_gold", 3), ("ginkgo_gold", 3), ("pine_teal", 3), ("ginkgo_gold", 2), ("ginkgo_gold", 2), ("pine_teal", 1), ("ginkgo_gold", 1), ("pine_teal", 0)]),
        (30, 10, [("ginkgo_gold", 3), ("ginkgo_gold", 4), ("pine_teal", 1), ("pine_teal", 0), ("pine_teal", 0), ("pine_teal", 0), ("pine_teal", 0), ("pine_teal", 0), ("pine_teal", 0), ("pine_teal", 1), ("ginkgo_gold", 1), ("pine_teal", 0)]),
    ]
    for py, x0, pixels in bell_rows:
        for dx, (m, t) in enumerate(pixels):
            c.P(x0 + dx, py, m, t)
    c.HL(12, 31, 8, "pine_teal", 0)
    for py, t0, t1 in [(31, 4, 2), (32, 4, 2), (33, 1, 1)]:
        c.P(15, py, "ginkgo_gold", t0)
        c.P(16, py, "ginkgo_gold", t1)

    # 4) Stepped forest moss cushions & grounded shadows
    for args in [
        (3, 4, 8, 5, "moss_olive", 5, 4, 2, 0), (5, 8, 6, 4, "oak_foliage", 5, 3, 1, 1),
        (22, 5, 6, 4, "moss_olive", 5, 3, 1, 2), (4, 24, 4, 3, "moss_olive", 5, 3, 1, 1),
        (23, 28, 4, 3, "oak_foliage", 4, 3, 1, 0), (1, 41, 6, 4, "oak_foliage", 5, 3, 1, 2),
        (9, 41, 6, 4, "moss_olive", 5, 3, 1, 0), (18, 39, 6, 4, "moss_olive", 5, 3, 1, 1),
        (25, 39, 6, 4, "oak_foliage", 4, 2, 0, 2),
    ]:
        paint_moss_pad(c, args[0], args[1], args[2], args[3], mat=args[4], hi=args[5], mid=args[6], lo=args[7], shape=args[8])
    c.R(11, 41, 2, 2, "ginkgo_gold", 5)
    c.R(14, 40, 4, 2, "oak_foliage", 0)
    c.foot_shadow(2, 44, 12, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(19, 42, 11, h=2, mat="oak_foliage", t=0)
    return c


def build_offering_table(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-ruin-offering-table (48x32, 3x2, formClass=B, decal=False)."""
    c = MaterialCanvas(48, 32, ramps)

    # 1) Recessed under-table cross-beam & two heavy 3/4 stone pedestal legs (y=19..28)
    c.R(17, 19, 14, 3, "slate_stone", 0)
    c.HL(18, 22, 12, "slate_stone", 1)
    for lx0, seed in [(8, 17), (30, 53)]:
        c.HL(lx0 - 1, 25, 6, "slate_stone", 4)
        c.HL(lx0 + 5, 25, 6, "slate_stone", 3)
        for py in range(26, 29):
            c.HL(lx0 - 1, py, 2, "slate_stone", 3)
            c.HL(lx0 + 1, py, 7, "slate_stone", 2 if py < 28 else 1)
            c.HL(lx0 + 8, py, 3, "slate_stone", 0)
        for py in range(19, 26):
            for dx in range(10):
                px = lx0 + dx
                if py == 19:
                    t = 1 if dx < 2 else 0
                elif dx < 2:
                    t = 4 if dx == 0 else 3
                elif dx == 9:
                    t = 0
                else:
                    _, ct = tex_cluster(px, py, "slate_stone", 2, s=seed, scale=3, amt=0.30)
                    t = max(1, min(3, ct))
                c.P(px, py, "slate_stone", t)

    # 2) Unified broad flat-topped 3/4 ancient marble/limestone altar slab (x=3..44, y=6..18)
    for dy in range(10):
        py = 6 + dy
        lx = 5 if dy == 0 else (4 if dy == 1 else 3)
        rx = 42 if dy == 0 else (43 if dy in (1, 9) else 44)
        for px in range(lx, rx + 1):
            if dy == 0 and px in (27, 28, 41, 42):
                continue
            base = 5 if (px < 26 and dy < 8) else 4
            _, ct = tex_cluster(px, py, "roman_marble", base, s=83, scale=3, amt=0.28)
            t = max(3, min(6, ct))
            if px >= 39:
                t = min(t, 4)
            if (py == 8 and 7 <= px <= 40) or (px == 7 and 8 <= py <= 13):
                t = 2
            elif (py == 13 and 7 <= px <= 40) or (px == 40 and 8 <= py <= 13):
                t = min(6, t + 1)
            c.P(px, py, "roman_marble", t)

    c.HL(4, 15, 24, "roman_marble", 6)
    c.HL(28, 15, 16, "roman_marble", 5)
    for dy in range(3):
        py = 16 + dy
        for px in range(3, 45):
            if px <= 4:
                t = 4 if dy < 2 else 3
            elif px >= 43:
                t = 0
            else:
                t = 1 if dy in (0, 2) else 2
                if dy == 1 and (px % 6 in (0, 1)) and 8 <= px <= 38:
                    t = 3 if px % 6 == 0 else 1
            c.P(px, py, "roman_marble", t)

    for args in [
        (4, 6, 7, 4, "moss_olive", 5, 4, 2, 0), (36, 13, 8, 5, "moss_olive", 5, 3, 1, 1),
        (38, 16, 6, 3, "oak_foliage", 4, 2, 0, 2), (4, 26, 7, 4, "oak_foliage", 5, 3, 1, 1),
        (14, 26, 7, 4, "moss_olive", 5, 3, 1, 0), (27, 26, 7, 4, "moss_olive", 5, 3, 1, 2),
        (37, 26, 7, 4, "oak_foliage", 4, 2, 0, 1),
    ]:
        paint_moss_pad(c, args[0], args[1], args[2], args[3], mat=args[4], hi=args[5], mid=args[6], lo=args[7], shape=args[8])

    # 3) Offerings on the broad 3/4 slab: (A) Melted white candle, (B) Red apples, (C) Chestnuts
    c.HL(10, 12, 4, "terracotta", 4)
    c.HL(14, 12, 4, "terracotta", 2)
    c.HL(11, 13, 6, "roman_marble", 1)
    c.HL(11, 11, 3, "birch_cream", 6)
    c.HL(14, 11, 3, "birch_cream", 4)
    c.R(12, 11, 2, 3, "birch_cream", 5)
    for py in range(5, 11):
        for dx, t in enumerate([6, 6 if py == 5 else 5, 5, 3]):
            c.P(12 + dx, py, "birch_cream", t)
    c.P(11, 8, "birch_cream", 6)
    c.P(11, 9, "birch_cream", 5)
    c.HL(13, 1, 2, "autumn_amber", 4)
    c.HL(13, 2, 2, "ginkgo_gold", 4)
    c.R(13, 3, 2, 2, "fungi_berry", 5)

    paint_moss_pad(c, 19, 11, 11, 3, mat="lush_green", hi=5, mid=4, lo=2, shape=1)
    c.R(23, 7, 4, 4, "maple_crimson", 4)
    c.R(23, 7, 2, 2, "maple_crimson", 5)
    c.HL(25, 10, 2, "maple_crimson", 2)
    c.HL(25, 6, 2, "lush_green", 5)
    for ax, hi_t, lo_t in [(20, 6, 2), (25, 5, 1)]:
        for dy in range(5):
            for dx in range(5):
                if dy in (0, 4) and dx in (0, 4):
                    continue
                t = hi_t if (dx <= 1 and dy <= 1) else (hi_t - 1 if dx + dy <= 3 else (4 if dx + dy <= 5 else lo_t))
                c.P(ax + dx, 9 + dy, "maple_crimson", t)
    c.P(22, 9, "oak_bark", 2)
    c.HL(21, 14, 8, "roman_marble", 1)

    for cx0, cy0 in [(33, 9), (31, 11), (35, 11)]:
        c.R(cx0, cy0, 4, 3, "oak_bark", 2)
        c.HL(cx0, cy0, 2, "oak_bark", 4)
        c.P(cx0 + 2, cy0, "red_cedar", 4)
        c.HL(cx0 + 1, cy0 + 2, 2, "birch_cream", 3)
        c.P(cx0 + 3, cy0 + 2, "oak_bark", 0)
    c.HL(32, 14, 7, "roman_marble", 2)

    c.foot_shadow(5, 29, 16, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(27, 29, 17, h=2, mat="oak_foliage", t=0)
    return c


def _mosaic_shader(px: int, py: int, *, ox: int = 0, oy: int = 0) -> tuple[str, int]:
    """2:1 foreshortened ancient Roman terracotta-and-marble geometric mosaic plane."""
    ux, uy = px - ox, py - oy
    dx, dy = (ux - 19.5) / 9.0, (uy - 15.5) / 5.0
    md = abs(dx) + abs(dy)
    if md <= 0.36:
        return ("ginkgo_gold", 5 if (ux + uy) % 3 != 0 else 4)
    if md <= 0.62:
        return ("terracotta", 5 if dx + dy < 0 else 4)
    if md <= 0.88:
        return ("roman_marble", 6 if dx + dy < 0 else 5)
    if md <= 1.12:
        return ("terracotta", 4 if dx + dy < 0.2 else 3)
    if (8 <= uy <= 23 and ux in (9, 10, 29, 30)) or (9 <= ux <= 30 and uy in (8, 23)):
        return ("slate_stone", 3 if (ux + uy) < 38 else 2)
    if ux < 9 or ux > 30 or uy < 8 or uy > 23:
        if ux % 4 == 0 and uy % 2 == 0:
            return ("roman_marble", 3)
        if ((ux // 4) + (uy // 2)) % 2 == 1:
            return ("terracotta", 5 if (ux % 4 < 2 and uy % 2 == 0) else 4)
        return ("roman_marble", 6 if (ux % 4 < 2) else 5)
    if ux % 4 == 0 and uy % 2 == 1:
        return ("roman_marble", 4)
    _, ct = tex_cluster(px, py, "roman_marble", 5, s=97, scale=3, amt=0.28)
    return ("roman_marble", max(4, min(6, ct)))


def build_mosaic_remnant(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-ruin-mosaic-remnant (48x32, 3x2, formClass=C, decal=True)."""
    c = MaterialCanvas(48, 32, ramps)
    main_spans = [
        (4, 11, 27), (5, 8, 31), (6, 6, 33), (7, 5, 34), (8, 5, 35),
        (9, 4, 35), (10, 4, 34), (11, 4, 33), (12, 5, 32), (13, 5, 31),
        (14, 4, 31), (15, 4, 32), (16, 4, 32), (17, 5, 31), (18, 5, 30),
        (19, 6, 30), (20, 6, 29), (21, 7, 29), (22, 7, 28), (23, 8, 28),
        (24, 9, 27), (25, 11, 25), (26, 14, 22),
    ]
    shard_spans = [
        (14, 35, 41), (15, 34, 43), (16, 34, 44), (17, 34, 44), (18, 33, 44),
        (19, 33, 43), (20, 32, 43), (21, 32, 42), (22, 31, 42), (23, 31, 41),
        (24, 31, 40), (25, 32, 39), (26, 33, 38),
    ]
    tile_pts: set[tuple[int, int]] = set()
    for py, x0, x1 in main_spans:
        for px in range(x0, x1 + 1):
            m, t = _mosaic_shader(px, py)
            c.P(px, py, m, t)
            tile_pts.add((px, py))
    for py, x0, x1 in shard_spans:
        for px in range(x0, x1 + 1):
            m, t = _mosaic_shader(px, py, ox=2, oy=1)
            c.P(px, py, m, t)
            tile_pts.add((px, py))
    for py, x0, x1 in [(6, 38, 41), (7, 37, 42), (8, 37, 42), (9, 38, 41)]:
        for px in range(x0, x1 + 1):
            m = "terracotta" if px < 40 else "roman_marble"
            c.P(px, py, m, 4 if m == "terracotta" else 5)
            tile_pts.add((px, py))

    # Flat 1px front tile thickness rim ONLY on exposed southern broken edges (NO box shadow!)
    for (px, py) in sorted(tile_pts):
        if (px, py + 1) not in tile_pts:
            cur = c.get(px, py)
            if cur is not None:
                c.P(px, py + 1, cur[0], 1 if cur[0] in ("terracotta", "slate_stone") else 2)

    # Low flat stepped forest moss mats framing & fissures across the mosaic
    for x0, y0, w, h, mat, hi, mid, lo, shp in [
        (3, 4, 7, 4, "moss_olive", 5, 4, 2, 0), (2, 8, 4, 5, "oak_foliage", 4, 3, 2, 1),
        (26, 3, 8, 4, "moss_olive", 5, 4, 2, 2), (34, 5, 5, 3, "oak_foliage", 4, 3, 2, 0),
        (31, 11, 5, 4, "oak_foliage", 4, 3, 2, 1), (30, 15, 4, 5, "moss_olive", 5, 4, 2, 2),
        (28, 19, 4, 5, "oak_foliage", 4, 3, 1, 0), (26, 23, 6, 4, "moss_olive", 5, 4, 2, 1),
        (4, 21, 5, 4, "moss_olive", 5, 4, 2, 2), (8, 24, 7, 4, "oak_foliage", 4, 3, 2, 0),
        (20, 25, 6, 4, "moss_olive", 5, 4, 2, 1), (40, 19, 5, 5, "oak_foliage", 4, 3, 2, 2),
        (36, 24, 6, 4, "moss_olive", 5, 4, 2, 0),
    ]:
        paint_moss_pad(c, x0, y0, w, h, mat=mat, hi=hi, mid=mid, lo=lo, shape=shp)
    c.R(5, 6, 2, 2, "birch_cream", 6)
    c.R(38, 25, 2, 2, "ginkgo_gold", 5)
    return c


def main() -> None:
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    targets = {
        "bd-eco-ruin-roman-milestone.png": build_roman_milestone(ramps),
        "bd-eco-ruin-bell-frame.png": build_bell_frame(ramps),
        "bd-eco-ruin-offering-table.png": build_offering_table(ramps),
        "bd-eco-ruin-mosaic-remnant.png": build_mosaic_remnant(ramps),
    }
    for filename, canvas in targets.items():
        canvas.save(OUT_DIR / filename)


if __name__ == "__main__":
    main()
