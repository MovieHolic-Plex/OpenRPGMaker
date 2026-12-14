#!/usr/bin/env python3
"""beodeul_city Beodeul Great Forest Master Ecosystem micro-batch bd_eco_b91.

Generates 4 woodland fauna habitat sprites in 1-shot OPRN v5 + Derek Yu v3.1 craft mode:
  - bd-eco-fauna-anthill-pine (32x32)
  - bd-eco-fauna-otter-log-slide (48x32)
  - bd-eco-fauna-badger-sett (48x32)
  - bd-eco-fauna-feather-perch-rock (32x32)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402

PALETTE_PATH = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/palette_beodeul_ecosystem_v2.json"
OUT_DIR = REPO_ROOT / "tiledata/beodeul-forest-ecosystem/bd_eco_b91/pieces"


def paint_tuft(c: MaterialCanvas, x0: int, y0: int, w: int, h: int, mat: str, t: int, notch: int = 0) -> None:
    """Paint a chunky 2-6px corner-nipped pixel tuft/clod (zero radial circles, zero 1px noise)."""
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3:
                if dy == 0 and (dx == 0 or (dx == w - 1 and notch % 2 == 0)):
                    continue
                if dy == h - 1 and ((dx == 0 and notch % 3 == 0) or dx == w - 1):
                    continue
            c.P(x0 + dx, y0 + dy, mat, t)


def paint_moss(c: MaterialCanvas, x0: int, y0: int, w: int, h: int, mat: str = "moss_olive") -> None:
    """Paint a 3D 45-deg top-left lit moss cushion with open sunlit top-left crown."""
    n = c.ramp_len(mat)
    for dy in range(h):
        for dx in range(w):
            if w >= 4 and h >= 3 and dx in (0, w - 1) and dy in (0, h - 1):
                continue
            t = (n - 1) if ((dy == 0 and dx < w - 1) or (dx == 0 and dy < h - 1)) else (
                (max(1, n - 4) if dx >= w // 2 else max(2, n - 3)) if dy == h - 1 else (
                    max(2, n - 3) if dx == w - 1 else n - 2
                )
            )
            c.P(x0 + dx, y0 + dy, mat, t)


def draw_limb(c: MaterialCanvas, pts: list[tuple[float, float, float]], mat: str = "oak_bark", bias: int = 0) -> None:
    """Sculpt a 3D 45-deg top-left lit cylindrical bark/root limb."""
    hi = c.ramp_len(mat) - 1
    for idx in range(len(pts) - 1):
        x0, y0, r0 = pts[idx]
        x1, y1, r1 = pts[idx + 1]
        steps = max(2, int(math.hypot(x1 - x0, y1 - y0) * 2.5))
        for s in range(steps + 1):
            u = s / steps
            cx, cy, rad = x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, r0 + (r1 - r0) * u
            for py in range(int(math.floor(cy - rad * 0.78)), int(math.ceil(cy + rad * 0.78)) + 1):
                for px in range(int(math.floor(cx - rad)), int(math.ceil(cx + rad)) + 1):
                    nx, ny = (px - cx) / max(0.9, rad), (py - cy) / max(0.8, rad * 0.8)
                    if nx * nx + ny * ny > 1.04:
                        continue
                    v = -0.58 * nx - 0.80 * ny + (((px // 3) + (py // 2)) % 3 - 1) * 0.14
                    t = hi if v > 0.42 else (hi - 1 if v > 0.06 else (hi - 2 if v > -0.34 else (max(1, hi - 3) if v > -0.68 else 0)))
                    c.P(px, py, mat, max(0, min(hi, t + bias)))


def paint_fern(c: MaterialCanvas, x0: int, y0: int, dx_step: int, dy_arc: list[int], mat: str = "lush_green", lit: bool = True) -> None:
    """Paint a connected 2-3px wide serrated fern frond (zero detached tip pixels)."""
    hi = c.ramp_len(mat) - 1
    for i, dy in enumerate(dy_arc):
        px, py = x0 + i * dx_step, y0 + dy
        t = (hi if i < 3 else hi - 1) if lit else (hi - 1 if i < 2 else hi - 2)
        c.P(px, py, mat, max(2, t))
        c.P(px, py + 1, mat, max(1, t - 2))
        if i % 2 == 1 and i < len(dy_arc) - 1:
            c.P(px, py - 1, mat, min(hi, t + (1 if lit and i < 3 else 0)))
            c.P(px + dx_step, py + 1, mat, max(1, t - 2))


def fill_pinholes(c: MaterialCanvas, y_max: int) -> None:
    """Close accidental 1px interior transparent pinholes surrounded on >=3 sides."""
    fills = []
    for y in range(1, min(c.h - 1, y_max)):
        for x in range(1, c.w - 1):
            if not c.on(x, y):
                valid = [c.get(x + ox, y + oy) for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))]
                valid = [g for g in valid if g is not None]
                if len(valid) >= 3:
                    best = max(set(valid), key=valid.count)
                    fills.append((x, y, best[0], best[1]))
    for x, y, mat, t in fills:
        c.P(x, y, mat, t)


def build_anthill_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-anthill-pine (32x32, 2x2): 3/4 pine-needle & soil anthill beside mossy root."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Gnarled 3/4 forest root hugging upper-left & left base of the anthill (fused cleanly, zero gap)
    draw_limb(c, [(10, 4, 3.2), (8, 9, 3.1), (6, 15, 2.8), (5, 21, 2.4), (8, 25, 1.9)])
    draw_limb(c, [(10, 7, 2.6), (14, 10, 2.4), (18, 12, 2.0)], bias=-1)
    paint_moss(c, 6, 3, 6, 3, "moss_olive")
    paint_moss(c, 4, 9, 5, 3, "moss_olive")
    paint_moss(c, 11, 6, 5, 3, "oak_foliage")
    # Small green pine-needle sprig beside left root
    for x0, y0, w, t in ((2, 15, 4, 6), (2, 16, 5, 5), (3, 17, 5, 4), (3, 18, 4, 2)):
        c.HL(x0, y0, w, "pine_teal", t)

    # 2. 3/4 Conical reddish-brown soil & pine-needle anthill mound (x=7..29, y=8..27)
    mound_rows = [
        (15, 22), (13, 23), (12, 24), (11, 25), (10, 25), (10, 26), (9, 26),
        (9, 27), (8, 27), (8, 28), (7, 28), (7, 29), (7, 29), (7, 29),
        (7, 29), (8, 28), (8, 28), (9, 27), (10, 25), (13, 23),
    ]
    for dy, (lx, rx) in enumerate(mound_rows):
        y = 8 + dy
        span = max(1.0, float(rx - lx))
        for x in range(lx, rx + 1):
            rx_f, ry_f = (x - lx) / span, dy / 19.0
            _, cl_t = tex_cluster(x, y, "red_cedar", 3, s=29, scale=3, amt=0.36)
            lit = -0.64 * (rx_f - 0.44) - 0.50 * (ry_f - 0.44)
            t = (6 if (x // 3 + y // 2) % 3 == 0 else 5) if lit > 0.23 else (
                max(3, min(5, cl_t + 1)) if lit > -0.03 else (
                    max(2, min(4, cl_t)) if lit > -0.27 else (1 if rx_f < 0.88 else 0)
                )
            )
            if (x == rx and dy >= 5) or (dy >= 17 and rx_f > 0.42):
                t = min(t, 0 if dy >= 12 else 1)
            c.P(x, y, "red_cedar", t)

    # Staggered diagonal pine-needle thatch clusters (terracotta & autumn_amber, non-brick organic flow)
    for x0, y0, w, h, mat, t in (
        (11, 12, 4, 2, "autumn_amber", 4), (13, 14, 4, 2, "terracotta", 5),
        (18, 13, 4, 2, "terracotta", 3), (9, 16, 4, 3, "autumn_amber", 3),
        (14, 17, 5, 2, "terracotta", 4), (21, 16, 4, 2, "terracotta", 2),
        (9, 20, 4, 2, "terracotta", 4), (13, 21, 5, 2, "autumn_amber", 3),
        (22, 19, 4, 3, "terracotta", 2), (11, 24, 5, 2, "terracotta", 3),
        (20, 24, 5, 2, "terracotta", 1),
    ):
        paint_tuft(c, x0, y0, w, h, mat, t, notch=x0 + y0)

    # 3. Asymmetric 3/4 summit crater + ONE lower-right main gallery tunnel (zero eye-pareidolia!)
    c.HL(15, 8, 7, "red_cedar", 4)
    c.HL(13, 9, 3, "red_cedar", 6)
    c.R(16, 9, 5, 2, "red_cedar", 0)
    c.HL(15, 11, 6, "red_cedar", 1)
    c.HL(14, 11, 3, "red_cedar", 6)
    c.HL(15, 12, 5, "birch_cream", 3)

    # Asymmetric lower-front arched ant-tunnel mouth (x=17..20, y=20..22) + sandy threshold apron
    c.HL(17, 19, 4, "terracotta", 4)
    c.HL(18, 20, 2, "red_cedar", 0)
    c.R(17, 21, 4, 2, "red_cedar", 0)
    c.HL(16, 23, 5, "birch_cream", 3)
    c.HL(17, 24, 4, "red_cedar", 5)

    # Foreground mossy root toe & fallen pine needles
    paint_moss(c, 4, 21, 5, 3, "moss_olive")
    c.HL(24, 25, 4, "pine_teal", 3)
    c.HL(25, 26, 3, "pine_teal", 2)

    fill_pinholes(c, 28)
    c.foot_shadow(5, 26, 6, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(10, 27, 16, h=2, mat="oak_foliage", t=0)
    return c


def build_otter_log_slide(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-otter-log-slide (48x32, 3x2): 3/4 hollow mossy log into water ripples + stones & bones."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. 3/4 foreshortened blue stream pool (x=17..46, y=14..29)
    water_spans = [
        (30, 43), (27, 45), (24, 46), (22, 46), (20, 46), (19, 46), (18, 46), (17, 46),
        (17, 46), (17, 45), (18, 45), (19, 44), (20, 43), (22, 42), (24, 40), (27, 37),
    ]
    for dy, (lx, rx) in enumerate(water_spans):
        y = 14 + dy
        for x in range(lx, rx + 1):
            _, wt = tex_cluster(x, y, "spring_water", 3, s=17, scale=4, amt=0.32)
            c.P(x, y, "spring_water", 2 if (x < lx + 3 and dy < 8) or dy == 15 or x == rx else max(2, min(4, wt)))

    # Mossy left earthen stream bank (x=2..22, y=13..21)
    for dy, (lx, rx) in enumerate([(3, 18), (2, 20), (2, 21), (3, 22), (3, 21), (4, 20), (5, 19)]):
        for x in range(lx, rx + 1):
            c.P(x, 14 + dy, "oak_bark", 3 if x < 10 and dy < 3 else (2 if x < 16 else 1))
    paint_moss(c, 2, 13, 7, 4, "moss_olive")
    paint_moss(c, 8, 15, 7, 4, "lush_green")

    # 2. Shiny wet river boulder in upper-right stream (x=35..45, y=9..18)
    for dy, (lx, rx) in enumerate([(37, 43), (36, 44), (35, 45), (35, 45), (36, 44)]):
        for x in range(lx, rx + 1):
            c.P(x, 9 + dy, "slate_stone", 4 if ((x <= 40 and dy <= 2) or (dy == 4 and x <= 42)) else (3 if x <= 43 else 2))
    for dy, (lx, rx) in enumerate([(35, 45), (35, 45), (36, 44), (37, 43)]):
        for x in range(lx, rx + 1):
            c.P(x, 14 + dy, "slate_stone", 2 if x <= 38 and dy <= 1 else (1 if x <= 42 else 0))
    c.R(37, 10, 3, 2, "slate_stone", 5)
    c.HL(36, 18, 8, "spring_water", 0)
    c.HL(35, 19, 5, "spring_water", 5)

    # 3. Hero diagonal 3/4 hollow mossy log with cylindrical bark ridges (x=3..34, y=4..22)
    draw_limb(c, [(6, 6, 3.0), (4, 11, 2.5), (3, 14, 1.8)])
    draw_limb(c, [(7, 9, 5.2), (13, 11, 5.2), (19, 13, 5.1), (25, 15, 5.0), (30, 16, 4.9)], "oak_bark")
    for x0, y0, w, t in (
        (7, 8, 5, 4), (12, 10, 5, 4), (18, 12, 5, 4),
        (9, 11, 5, 2), (15, 13, 6, 2), (21, 15, 5, 2),
        (11, 13, 5, 1), (17, 15, 6, 1), (14, 15, 4, 0),
    ):
        c.HL(x0, y0, w, "oak_bark", t)
    paint_moss(c, 5, 4, 8, 4, "moss_olive")
    paint_moss(c, 11, 5, 8, 4, "oak_foliage")
    paint_moss(c, 16, 7, 8, 4, "moss_olive")
    paint_moss(c, 22, 9, 6, 3, "oak_foliage")

    # 3/4 Elliptical hollow log mouth + slick wet mud slide chute into water
    for y in range(11, 22):
        for x in range(27, 35):
            dx, dy = (x - 30.5) / 3.6, (y - 16.2) / 5.0
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d >= 0.72:
                    c.P(x, y, "oak_bark", 3 if dx < 0 and dy < 0.2 else 1)
                elif d >= 0.44:
                    c.P(x, y, "birch_cream", 5 if (dx < 0 or dy > 0.3) else 3)
                else:
                    c.P(x, y, "red_cedar", 0)
    for dy, (lx, rx) in enumerate([(20, 24), (20, 25), (21, 26), (22, 27), (23, 29)]):
        for x in range(lx, rx + 1):
            c.P(x, 16 + dy, "red_cedar", 5 if x <= lx + 1 else (4 if x <= lx + 2 else 2))
    c.HL(22, 18, 2, "spring_water", 6)
    c.HL(24, 20, 3, "spring_water", 6)

    # Concentric 2:1 foreshortened otter splash & ripple arcs
    for x0, y0, w, t in (
        (28, 20, 6, 1), (21, 21, 13, 5), (24, 21, 7, 6),
        (20, 24, 14, 5), (24, 24, 5, 6), (34, 23, 8, 4),
        (23, 27, 12, 4), (27, 27, 4, 5), (36, 26, 6, 5),
    ):
        c.HL(x0, y0, w, "spring_water", t)

    # 4. Foreground-left shiny wet dining rock + crisp fish skeleton & mussel shells
    for dy, (lx, rx) in enumerate([(6, 16), (5, 18), (4, 19), (4, 19), (5, 18), (6, 17)]):
        for x in range(lx, rx + 1):
            c.P(x, 19 + dy, "slate_stone", 4 if (x <= 11 and dy <= 2) else (3 if x <= 16 else 2))
    for dy, (lx, rx) in enumerate([(4, 19), (5, 18), (6, 17)]):
        for x in range(lx, rx + 1):
            c.P(x, 25 + dy, "slate_stone", 2 if x <= 8 and dy == 0 else (1 if x <= 14 else 0))
    c.R(6, 20, 3, 2, "slate_stone", 5)

    # Crisp fish bone skeleton (head + spine + 2 rib pairs + forked tail) & clam shells
    c.R(8, 21, 2, 3, "birch_cream", 6)
    c.HL(10, 22, 5, "birch_cream", 6)
    for rx_pos in (11, 13):
        c.P(rx_pos, 21, "birch_cream", 5)
        c.P(rx_pos, 23, "birch_cream", 4)
    c.P(15, 21, "birch_cream", 6)
    c.P(15, 23, "birch_cream", 5)
    c.HL(15, 25, 3, "wisteria_violet", 5)
    c.HL(15, 26, 3, "roman_marble", 6)
    c.HL(19, 26, 3, "wisteria_violet", 4)
    c.HL(19, 27, 3, "roman_marble", 5)

    fill_pinholes(c, 28)
    c.foot_shadow(5, 28, 13, h=2, mat="oak_foliage", t=0)
    return c


def build_badger_sett(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-badger-sett (48x32, 3x2): 3/4 mossy slate slab over twin burrows + dug mounds & ferns."""
    c = MaterialCanvas(48, 32, ramps)

    # 1. Hillside earth bank sheltered beneath organic overhanging slate boulder slab
    for y in range(10, 24):
        for x in range(8 if y < 21 else 10, (40 if y < 19 else 38) + 1):
            c.P(x, y, "oak_bark", 2 if x < 24 else 1)

    # 2. Organic stepped 3/4 mossy slate capstone boulder (stepped front rim, NOT a straight bar!)
    for y in range(3, 15):
        lx = 12 if y == 3 else (9 if y <= 5 else (7 if y <= 11 else 9))
        rx = 36 if y == 3 else (39 if y <= 5 else (41 if y <= 10 else 39))
        for x in range(lx, rx + 1):
            # Organic craggy front lip y_lip(x): steps down over central pillar & slopes up over burrows
            y_lip = 10 if 12 <= x <= 19 else (11 if 20 <= x <= 26 else (9 if 28 <= x <= 35 else 10))
            y_bot = y_lip + (3 if x <= 26 else 2)
            if y > y_bot:
                continue
            _, st = tex_cluster(x, y, "slate_stone", 3, s=41, scale=3, amt=0.32)
            if y < y_lip:
                t = 5 if (x < 21 and y <= 7) else (4 if x < 26 else max(3, min(4, st)))
                if x >= 37:
                    t = 2
            elif y == y_lip:
                t = 5 if x < 23 else (4 if x < 36 else 3)
            else:
                t = 2 if (x < 14 and y == y_lip + 1) else (1 if x < 31 and y < y_bot else 0)
            c.P(x, y, "slate_stone", t)

    paint_moss(c, 9, 3, 9, 4, "moss_olive")
    paint_moss(c, 16, 4, 8, 4, "oak_foliage")
    paint_moss(c, 7, 6, 7, 3, "moss_olive")
    paint_moss(c, 28, 3, 8, 4, "moss_olive")
    paint_moss(c, 34, 5, 6, 3, "oak_foliage")

    # 3. Twin Y-staggered arched oval burrow tunnels + central root-and-stone divider
    draw_limb(c, [(22, 13, 2.2), (23, 18, 2.4), (24, 22, 2.0)], "oak_bark")
    c.R(23, 15, 3, 5, "slate_stone", 2)
    c.VL(25, 15, 5, "slate_stone", 1)

    for cx, cy, rx, ry in ((31.0, 15.8, 4.1, 3.6), (15.5, 18.5, 4.5, 4.1)):
        for y in range(int(cy - ry), int(cy + ry) + 1):
            for x in range(int(cx - rx), int(cx + rx) + 1):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1.04:
                    c.P(x, y, "red_cedar" if d > 0.58 else "oak_foliage", 1 if d > 0.76 else 0)

    # 4. Y-staggered 3/4 dug soil spoil-mounds + golden bedding straw at primary threshold
    for dy, (lx, rx) in enumerate([(28, 35), (27, 37), (26, 38), (26, 39), (27, 38), (28, 36)]):
        for x in range(lx, rx + 1):
            t = 2 if (abs(x - 31) <= 1 and dy <= 2) else (4 if x < 32 and dy <= 2 else (3 if x < 35 else 1))
            c.P(x, 19 + dy, "red_cedar", t)
    paint_tuft(c, 28, 21, 4, 2, "red_cedar", 5, notch=1)
    paint_tuft(c, 35, 22, 3, 2, "slate_stone", 3, notch=2)

    for dy, (lx, rx) in enumerate([(11, 20), (9, 22), (8, 23), (8, 23), (9, 22), (10, 21), (12, 19)]):
        for x in range(lx, rx + 1):
            t = (2 if dy <= 1 else 3) if (14 <= x <= 17 and dy <= 3) else (
                5 if (x < 14 and dy <= 3) else (4 if (x < 18 and dy <= 4) else (3 if x < 20 and dy < 5 else 1))
            )
            c.P(x, 22 + dy, "red_cedar", t)
    paint_tuft(c, 9, 24, 5, 2, "birch_cream", 4, notch=3)
    paint_tuft(c, 18, 24, 4, 2, "red_cedar", 5, notch=2)
    c.HL(11, 22, 3, "ginkgo_gold", 5)
    c.HL(12, 23, 3, "ginkgo_gold", 4)

    # 5. Connected serrated 3/4 woodland ferns flanking both sides of the sett
    paint_fern(c, 9, 17, -1, [0, -1, -2, -2, -2, -1], "lush_green", lit=True)
    paint_fern(c, 9, 19, -1, [0, -1, -1, 0, 0, 1, 2], "lush_green", lit=True)
    paint_fern(c, 10, 21, -1, [0, 0, 1, 1, 2, 3], "oak_foliage", lit=False)

    paint_fern(c, 38, 14, 1, [0, -1, -2, -2, -1, 0], "lush_green", lit=True)
    paint_fern(c, 38, 17, 1, [0, -1, -1, 0, 1, 2], "lush_green", lit=False)
    paint_fern(c, 38, 19, 1, [0, 0, 1, 2, 3], "oak_foliage", lit=False)

    fill_pinholes(c, 28)
    c.foot_shadow(27, 25, 11, h=2, mat="oak_foliage", t=0)
    c.foot_shadow(9, 28, 13, h=2, mat="oak_foliage", t=0)
    return c


def build_feather_perch_rock(ramps: PaletteRamps) -> MaterialCanvas:
    """bd-eco-fauna-feather-perch-rock (32x32, 2x2): Tall 3/4 mossy perch crag + crisp eagle feathers."""
    c = MaterialCanvas(32, 32, ramps)

    # 1. Forest mossy clearing turf & soil base apron (y=21..29) so white feathers pop on any bg!
    apron_rows = [
        (5, 26), (3, 28), (2, 29), (2, 29), (2, 29), (3, 28), (4, 27), (8, 24),
    ]
    for dy, (lx, rx) in enumerate(apron_rows):
        y = 21 + dy
        for x in range(lx, rx + 1):
            _, gt = tex_cluster(x, y, "oak_foliage", 2, s=67, scale=3, amt=0.35)
            t = 3 if (x < 12 and dy <= 3) else (1 if (dy >= 6 or x >= rx - 2) else max(1, min(3, gt)))
            c.P(x, y, "oak_foliage", t)
    paint_moss(c, 3, 21, 6, 3, "moss_olive")
    paint_tuft(c, 11, 24, 8, 3, "oak_bark", 1, notch=1)

    # 2. Tall angular 3/4 craggy perch monolith with tilted summit perch ledge (x=6..26, y=2..24)
    rock_rows = [
        (11, 16), (10, 19), (9, 21), (9, 21), (10, 22), (9, 22),
        (7, 23), (6, 23), (6, 24), (6, 24), (6, 25), (6, 25),
        (6, 25), (6, 26), (5, 26), (5, 26), (5, 26), (6, 26),
        (6, 25), (7, 25), (8, 24), (10, 22),
    ]
    for dy, (lx, rx) in enumerate(rock_rows):
        y = 2 + dy
        # Diagonal facet ridges (angled with y so facets look truly sculpted, never vertical bars!)
        ridge_l = 12 + (y - 8) // 3
        ridge_r = 18 + (y - 8) // 4
        for x in range(lx, rx + 1):
            _, st = tex_cluster(x, y, "slate_stone", 3, s=53, scale=3, amt=0.30)
            if y <= 6:
                t = 5 if (x <= 16 and y <= 4) else (4 if x <= 19 else 3)
                if y == 6 and x <= 19:
                    t = 5 if x <= 15 else 4
            elif x <= ridge_l:
                t = 5 if y <= 10 else (4 if y <= 17 else 3)
            elif x <= ridge_r:
                t = 1 if (y == 7 or x - y // 2 == 10) else max(2, min(3, st))
            else:
                t = 1 if (x <= ridge_r + 3 and y <= 15) else 0
            if y >= 22 and x >= 13:
                t = min(t, 1 if y == 22 else 0)
            c.P(x, y, "slate_stone", t)

    # Raptor chalk marks beneath perch lip + 3D moss cushions on shoulder & right buttress
    c.VL(14, 7, 3, "roman_marble", 6)
    c.VL(15, 7, 2, "roman_marble", 5)
    c.VL(17, 7, 2, "roman_marble", 5)
    paint_moss(c, 6, 8, 7, 4, "moss_olive")
    paint_moss(c, 19, 16, 7, 4, "oak_foliage")

    # 3. Three crisp bi-colored white-and-brown eagle feathers scattered across dark mossy base
    # Feather A (front-left primary, x=3..10, y=24..26): snowy white shaft -> banded eagle-brown tip
    c.HL(7, 24, 4, "roman_marble", 6)
    c.HL(6, 25, 4, "birch_cream", 6)
    c.HL(4, 25, 2, "red_cedar", 4)
    c.HL(3, 26, 3, "oak_bark", 1)
    c.HL(6, 26, 3, "oak_bark", 2)

    # Feather B (front-right primary, x=19..27, y=24..26): bright white quill -> dark brown tip
    c.HL(19, 24, 4, "roman_marble", 6)
    c.HL(20, 25, 4, "birch_cream", 6)
    c.HL(24, 25, 2, "red_cedar", 4)
    c.HL(25, 26, 3, "oak_bark", 1)
    c.HL(22, 26, 3, "oak_bark", 2)

    # Feather C (center-front plume, x=11..17, y=26..27): white downy base + brown tip
    c.HL(11, 26, 4, "roman_marble", 6)
    c.HL(12, 27, 3, "birch_cream", 5)
    c.HL(15, 26, 2, "red_cedar", 4)
    c.HL(15, 27, 3, "oak_bark", 1)

    fill_pinholes(c, 28)
    c.foot_shadow(4, 28, 23, h=2, mat="oak_foliage", t=0)
    return c


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    targets = {
        "bd-eco-fauna-anthill-pine": build_anthill_pine,
        "bd-eco-fauna-otter-log-slide": build_otter_log_slide,
        "bd-eco-fauna-badger-sett": build_badger_sett,
        "bd-eco-fauna-feather-perch-rock": build_feather_perch_rock,
    }
    for sprite_id, builder in targets.items():
        out_path = OUT_DIR / f"{sprite_id}.png"
        builder(ramps).save(out_path)
        print(f"Wrote {out_path}")


if __name__ == "__main__":
    main()
