#!/usr/bin/env python3
"""Worker W02 — Chapter 2 Master's Legacy & Apprentice Training Props (`beodeul-ogv2-v6`).

Produces 6 authentic 16px-grid 3/4 top-down pixel-art kits locked 100% to
`harness/object-gen-v2/palettes/fable-city.json` (`pv=0, av=0, #000000=0px`):
  1. `bd-v6-beach-wreckage-junk`        (3x2 = 48x32px,  1f static, land)
  2. `bd-v6-split-boulder-target`       (2x2 = 32x32px, 12f anim,   land)
  3. `bd-v6-canyon-axe-cleave`          (3x3 = 48x48px,  1f static, land)
  4. `bd-v6-solar-dragon-nest-hoard`    (4x3 = 64x48px, 12f anim,   land)
  5. `bd-v6-ancient-master-tree-grave`  (3x3 = 48x48px, 12f anim,   land)
  6. `bd-v6-phantom-mirror-mist`        (2x2 = 32x32px, 12f anim,   land)
"""
from __future__ import annotations

import math
import sys
from pathlib import Path
from PIL import Image

WORKER_DIR = Path(__file__).resolve().parent
if str(WORKER_DIR) not in sys.path:
    sys.path.insert(0, str(WORKER_DIR))

from ogv2_craft_v6 import (  # noqa: E402
    Canvas,
    draw_foliage_cluster,
    draw_ground_shadow,
    draw_sparkle,
    hash2d,
    rc,
    save_png_kit,
)


# ==============================================================================
# Local Micro-Sculpting Helpers (Material-Native Contours & 3/4 Detail)
# ==============================================================================


def _draw_blossom(
    cv: Canvas,
    cx: int,
    cy: int,
    style: int = 0,
    sway_dx: int = 0,
    gleam: bool = False,
) -> None:
    """Crisp pure-white woodland 4/5-petal blossom with warm cream-gold center."""
    px_c = cx + sway_dx
    c_top = rc("white", 6)
    c_mid = rc("white", 5 if not gleam else 6)
    c_low = rc("coolwhite", 3)
    c_shd = rc("white", 2)
    c_core = rc("yellow", 4 if not gleam else 5)
    c_rim = rc("cream", 5)

    if style % 3 == 0:
        # 5-petal lush cluster (4x4 / 5x4 footprint)
        cv.px(px_c, cy - 1, c_top)
        cv.px(px_c - 1, cy - 1, c_mid)
        cv.px(px_c - 1, cy, c_top)
        cv.px(px_c + 1, cy, c_mid)
        cv.px(px_c, cy + 1, c_low)
        cv.px(px_c + 1, cy + 1, c_shd)
        cv.px(px_c, cy, c_core)
    elif style % 3 == 1:
        # Crisp plus-star 4-petal white flower
        cv.px(px_c, cy - 1, c_top)
        cv.px(px_c - 1, cy, c_top)
        cv.px(px_c + 1, cy, c_mid)
        cv.px(px_c, cy + 1, c_low)
        cv.px(px_c, cy, c_rim if (cx + cy) % 2 == 0 else c_core)
    else:
        # Compact 3-petal angled floret bud
        cv.px(px_c, cy - 1, c_top)
        cv.px(px_c - 1, cy, c_mid)
        cv.px(px_c, cy, c_core)
        cv.px(px_c + 1, cy, c_low)


def _draw_thick_plank(
    cv: Canvas,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    *,
    ramp: str = "cedar",
    sun_bleach: bool = True,
    seed: int = 11,
) -> None:
    """Angled 3/4 driftwood plank with sunlit top bevel, wood grain, and dark underside."""
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for i in range(steps + 1):
        t = i / steps
        cx = int(round(x0 + (x1 - x0) * t))
        cy = int(round(y0 + (y1 - y0) * t))
        h = hash2d(cx, cy, seed)
        top_c = rc("stone", 6) if (sun_bleach and h % 3 == 0) else rc(ramp, 5 + (1 if h % 4 == 0 else 0))
        mid_c = rc(ramp, 3 + (h % 2))
        bot_c = rc(ramp, 1)
        con_c = rc("wood", 0)
        cv.px(cx, cy - 2, con_c)
        cv.px(cx, cy - 1, top_c)
        cv.px(cx, cy, mid_c)
        cv.px(cx, cy + 1, bot_c)
        cv.px(cx, cy + 2, con_c)
    # Jagged splintered plank ends
    cv.px(x0 - 1, y0 - 1, rc(ramp, 5))
    cv.px(x0 - 1, y0, rc("wood", 0))
    cv.px(x1 + 1, y1, rc(ramp, 4))
    cv.px(x1 + 1, y1 + 1, rc("wood", 0))


# ==============================================================================
# 1. `bd-v6-beach-wreckage-junk` (3x2 = 48x32px, 1 frame static, land)
# ==============================================================================


def build_beach_wreckage_junk() -> list[Canvas]:
    """Washed-up coastal shipwreck salvage pile: sun-bleached oak hull ribs & broken planks,
    rusted iron ship anchor, tangled hemp rigging & green kelp half-buried in sand pebbles.
    """
    cv = Canvas(48, 32)

    # 1) Grounded contact shadows under keel, broken crate, and heavy iron anchor
    draw_ground_shadow(cv, 17.5, 24.5, 14.5, 5.2, outer=rc("pavement", 1), inner=rc("stone", 0))
    draw_ground_shadow(cv, 33.5, 25.0, 11.5, 4.8, outer=rc("pavement", 1), inner=rc("stone", 0))

    # 2) Coastal sand drift mounds, tide-washed shingle & beach pebbles at base (y=21..30)
    pebble_mounds = [
        (9, 26, 6.5, 2.8),
        (19, 27, 8.0, 3.0),
        (31, 27, 7.5, 2.8),
        (39, 26, 5.8, 2.6),
    ]
    for mcx, mcy, mrx, mry in pebble_mounds:
        for y in range(int(mcy - mry - 1), int(mcy + mry + 1) + 1):
            for x in range(int(mcx - mrx - 1), int(mcx + mrx + 1) + 1):
                d = ((x - mcx) / mrx) ** 2 + ((y - mcy) / mry) ** 2
                if d <= 1.0:
                    h = hash2d(x, y, 201)
                    if d > 0.78:
                        cv.px(x, y, rc("soil", 1 if y > mcy else 2))
                    elif h % 5 == 0:
                        cv.px(x, y, rc("stone", 4 + (h % 2)))
                    elif h % 4 == 1:
                        cv.px(x, y, rc("cream", 3 + (h % 3)))
                    else:
                        cv.px(x, y, rc("earth", 2 + (h % 3)))

    # Distinct rounded beach cobbles & white seashells around the salvage
    cobbles = [
        (4, 26, "stone", 4),
        (7, 28, "stone", 5),
        (13, 28, "cream", 5),
        (16, 29, "stone", 3),
        (24, 28, "stone", 5),
        (28, 29, "cream", 6),
        (36, 28, "stone", 4),
        (42, 27, "cream", 5),
        (44, 25, "stone", 3),
    ]
    for px_x, px_y, r_name, r_idx in cobbles:
        cv.px(px_x, px_y, rc(r_name, r_idx))
        cv.px(px_x + 1, px_y, rc(r_name, max(1, r_idx - 1)))
        cv.px(px_x, px_y + 1, rc("stone", 1))

    # 3) Canted Sun-Bleached Oak Hull Ribs arcing diagonally from tilted keel (x=3..25, y=5..25)
    rib_specs = [
        (8, 23, 4, 7),
        (14, 24, 10, 5),
        (20, 24, 17, 6),
    ]
    for bx, by, tx, ty in rib_specs:
        steps = by - ty
        for s in range(steps + 1):
            t = s / max(1, steps)
            bow = -math.sin(t * math.pi) * 2.2
            rx = int(round(bx + (tx - bx) * t + bow))
            ry = int(round(by - s))
            cv.px(rx - 1, ry, rc("wood", 0))
            cv.px(rx, ry, rc("stone", 6) if t > 0.62 else rc("cedar", 6 if t > 0.30 else 5))
            cv.px(rx + 1, ry, rc("wood", 4 if t > 0.4 else 3))
            cv.px(rx + 2, ry, rc("darkwood", 1 if t < 0.8 else 2))
            if t < 0.85:
                cv.px(rx + 3, ry, rc("wood", 0))
        cv.px(tx, ty - 1, rc("wood", 0))
        cv.px(tx + 1, ty - 1, rc("cedar", 6))
        cv.px(tx + 2, ty - 1, rc("wood", 0))

    # 4) Tilted broken spar / snapped mast boom jutting up-right in background (x=19..43, y=5..19)
    for i in range(23):
        sx = 19 + i
        sy = 18 - (i * 12) // 22
        h = hash2d(sx, sy, 211)
        cv.px(sx, sy - 2, rc("wood", 0))
        cv.px(sx, sy - 1, rc("stone", 5) if (i > 12 and h % 3 == 0) else rc("cedar", 5))
        cv.px(sx, sy, rc("cedar", 3 + (h % 2)))
        cv.px(sx, sy + 1, rc("wood", 2))
        cv.px(sx, sy + 2, rc("wood", 0))
    for dy in range(-2, 3):
        cv.px(30, 12 + dy, rc("steel", 0 if abs(dy) == 2 else (5 if dy == -1 else 2)))
        cv.px(31, 12 + dy, rc("cha", 3 if dy == 0 else 1))
    cv.px(42, 6, rc("cedar", 6))
    cv.px(43, 6, rc("wood", 0))

    # 5) Canted Heavy Oak Keel Timber & Broken Hull Planks (x=3..27, y=13..26)
    for i in range(23):
        kx = 5 + i
        ky = 22 + (i // 8)
        cv.px(kx, ky - 1, rc("wood", 4 if i < 14 else 3))
        cv.px(kx, ky, rc("darkwood", 3))
        cv.px(kx, ky + 1, rc("darkwood", 1))
        cv.px(kx, ky + 2, rc("darkwood", 0))

    _draw_thick_plank(cv, 4, 17, 23, 20, ramp="cedar", sun_bleach=True, seed=31)
    _draw_thick_plank(cv, 3, 21, 21, 24, ramp="cedar", sun_bleach=False, seed=59)

    for rx, ry in [(8, 17), (14, 18), (20, 19), (7, 21), (15, 23)]:
        cv.px(rx, ry, rc("steel", 1))
        cv.px(rx + 1, ry, rc("cha", 3))

    # 6) Tangled Hemp Rigging & Wet Green Kelp (draped across ribs & keel BEFORE foreground anchor)
    rope_path = [
        (29, 12), (26, 14), (24, 17), (22, 20), (19, 23),
        (16, 25), (13, 26), (11, 24), (13, 22), (17, 24), (21, 26), (25, 26),
    ]
    for idx_r, (rx, ry) in enumerate(rope_path):
        twist_hi = (idx_r % 2 == 0)
        cv.px(rx, ry - 1, rc("straw", 0))
        cv.px(rx, ry, rc("straw", 5 if twist_hi else 3))
        cv.px(rx + 1, ry, rc("straw", 4 if not twist_hi else 2))
        cv.px(rx, ry + 1, rc("straw", 1 if twist_hi else 0))

    kelp_strands = [
        [(6, 14), (7, 16), (6, 18), (7, 20), (8, 22), (7, 24), (8, 26)],
        [(13, 15), (14, 17), (15, 19), (14, 21), (15, 23)],
        [(21, 22), (22, 24), (24, 25), (25, 27)],
    ]
    for strand in kelp_strands:
        for idx_k, (kx, ky) in enumerate(strand):
            cv.px(kx - 1, ky, rc("moss", 0))
            cv.px(kx, ky, rc("moss", 4 if idx_k % 2 == 0 else 3))
            cv.px(kx + 1, ky, rc("foliage", 2 if idx_k % 2 == 0 else 1))

    # 7) Heavy Rusted Iron Ship Anchor in Right Foreground (x=25..45, y=9..27) — crisp iconic silhouette!
    # Top shackle ring at (31..35, 9..13)
    cv.ring_ellipse(33.0, 11.0, 2.5, 2.2, 1.2, rc("steel", 4))
    cv.px(32, 9, rc("steel", 6))
    cv.px(33, 9, rc("steel", 6))
    cv.px(31, 10, rc("steel", 5))
    cv.px(35, 11, rc("cha", 3))
    cv.px(33, 13, rc("steel", 0))

    # Cross-stock bar at neck (`x=28..38, y=13..15`)
    cv.rect(28, 13, 38, 15, rc("wood", 0))
    cv.hline(29, 37, 14, rc("cedar", 5))
    cv.px(29, 13, rc("cedar", 6))
    cv.px(37, 14, rc("wood", 3))

    # Heavy vertical-tilted forged iron shank from (33, 13) down to crown (35, 25)
    for i in range(13):
        ax = 33 + (i // 5)
        ay = 13 + i
        is_rust = (i in (3, 4, 8, 9))
        cv.px(ax - 1, ay, rc("steel", 0))
        cv.px(ax, ay, rc("cha", 4) if is_rust else rc("steel", 6 if i < 6 else 5))
        cv.px(ax + 1, ay, rc("cha", 3) if is_rust else rc("steel", 3))
        cv.px(ax + 2, ay, rc("steel", 0))

    # Wide Continuous Crescent Anchor Arms + Twin Pointed Flukes (`x=26..44, y=18..26`)
    arm_chain = [(28, 20), (30, 23), (33, 25), (37, 25), (40, 23), (42, 20)]
    for (x0_a, y0_a), (x1_a, y1_a) in zip(arm_chain, arm_chain[1:]):
        cv.line(x0_a, y0_a + 2, x1_a, y1_a + 2, rc("steel", 0))
        cv.line(x0_a, y0_a - 1, x1_a, y1_a - 1, rc("steel", 0))
    for (x0_a, y0_a), (x1_a, y1_a) in zip(arm_chain, arm_chain[1:]):
        cv.line(x0_a, y0_a + 1, x1_a, y1_a + 1, rc("cha", 3) if x0_a >= 33 else rc("steel", 3))
        cv.line(x0_a, y0_a, x1_a, y1_a, rc("steel", 5) if x0_a < 37 else rc("cha", 4))

    # Left broad triangular fluke tip (`x=26..30, y=18..22`)
    cv.poly([(26, 21), (28, 18), (31, 20), (29, 22)], rc("steel", 5))
    cv.line(26, 21, 28, 18, rc("steel", 6))
    cv.px(26, 22, rc("steel", 0))
    cv.px(28, 17, rc("steel", 0))

    # Right broad triangular fluke tip (`x=40..44, y=18..22`) + sand pebble overlap at crown base
    cv.poly([(40, 20), (42, 18), (44, 21), (41, 22)], rc("cha", 4))
    cv.line(40, 20, 42, 18, rc("steel", 6))
    cv.px(44, 22, rc("steel", 0))
    cv.px(42, 17, rc("steel", 0))
    for sx, sy, sc in [(33, 27, rc("cream", 5)), (35, 27, rc("earth", 4)), (37, 27, rc("cream", 4))]:
        cv.px(sx, sy, sc)
    cv.px(39, 25, rc("moss", 3))
    cv.px(40, 25, rc("moss", 2))

    return [cv]


# ==============================================================================
# 2. `bd-v6-split-boulder-target` (2x2 = 32x32px, 12 frames, land)
# ==============================================================================


def build_split_boulder_target() -> list[Canvas]:
    """Giant mossy forest granite boulder sliced cleanly down the middle by an apprentice's
    piercing mana blast — left & right halves tilted apart with razor-smooth inner cut planes
    and residual pale-cyan/white mana sparks shimmering inside `x=12..19, y=5..24` across 12f.
    """
    base = Canvas(32, 32)

    # 1) Grounded contact shadow under the two separated granite halves
    draw_ground_shadow(base, 9.5, 26.2, 8.2, 4.2, outer=rc("pavement", 1), inner=rc("ibushi", 0))
    draw_ground_shadow(base, 22.8, 26.5, 8.2, 4.2, outer=rc("pavement", 1), inner=rc("ibushi", 0))

    # Dark cleft floor & fallen stone splinters in the central gap (y=24..29)
    base.rect(12, 23, 19, 28, rc("ibushi", 0))
    base.hline(13, 18, 27, rc("ibushi", 1))
    for sx, sy, sc in [
        (11, 28, rc("coolwhite", 4)), (14, 29, rc("ibushi", 4)),
        (17, 28, rc("coolwhite", 3)), (20, 29, rc("stone", 4)),
        (4, 28, rc("moss", 2)), (27, 28, rc("moss", 2)),
    ]:
        base.px(sx, sy, sc)
        base.px(sx + 1, sy, rc("ibushi", 2))

    # 2) Left Granite Half (`x=1..13, y=5..27`) — organic rounded dome tilted slightly outward-left
    left_poly = [
        (7, 5), (11, 5), (12, 8), (13, 24), (10, 27), (5, 27), (2, 24), (1, 18), (2, 11), (4, 7),
    ]
    base.poly(left_poly, rc("ibushi", 3))

    # Sculpt 3/4 granite facets, fracture seams, and directional shading on Left Half
    for y in range(5, 28):
        x_cut_l = 12 if y < 17 else 13
        for x in range(1, 14):
            if base.get(x, y)[3] == 0:
                continue
            is_outer = any(
                base.get(x + dx, y + dy)[3] == 0
                for dx, dy in ((-1, 0), (0, -1), (0, 1))
            )
            if is_outer and x < x_cut_l - 1:
                base.px(x, y, rc("ibushi", 1 if (x + y < 19) else 0))
                continue
            h = hash2d(x, y, 307)
            if y <= 12 and x <= 10:
                idx = 6 if (x <= 8 and y <= 9 and h % 3 != 0) else (5 + (1 if h % 5 == 0 else 0))
                base.px(x, y, rc("ibushi", idx))
            elif y <= 19:
                idx = 4 + (1 if x <= 6 else 0) - (1 if h % 5 == 0 else 0)
                base.px(x, y, rc("stone" if h % 4 == 0 else "ibushi", idx))
            else:
                idx = 2 + (1 if x <= 6 and y < 24 else 0) - (1 if y >= 25 else 0)
                base.px(x, y, rc("ibushi", max(1, idx)))

    base.line(3, 16, 8, 20, rc("ibushi", 1))
    base.line(4, 17, 8, 21, rc("ibushi", 5))

    # Razor-smooth diagonal sheared cut lip along Left Half's inner edge (`x=11..13, y=6..25`)
    for y in range(6, 26):
        x_cut = 12 if y < 17 else 13
        base.px(x_cut - 1, y, rc("coolwhite", 4 if y < 15 else 3))
        base.px(x_cut, y, rc("coolwhite", 5 if y < 14 else 4))
    base.px(11, 5, rc("ibushi", 0))
    base.px(12, 6, rc("coolwhite", 5))
    base.px(12, 26, rc("ibushi", 0))

    # Forest moss blanket on Left Half's rounded upper dome (`x=3..10, y=5..12`)
    for y in range(5, 13):
        for x in range(2, 11):
            h = hash2d(x, y, 317)
            if y <= 8 or (y <= 11 and x <= 8 and h % 3 != 0):
                if base.get(x, y)[3] != 0:
                    m_idx = 4 if (x <= 7 and y <= 8) else (3 if y <= 10 else 2)
                    if h % 4 == 0:
                        m_idx = min(5, m_idx + 1)
                    base.px(x, y, rc("moss", m_idx))
    base.hline(6, 10, 5, rc("moss", 0))
    base.px(4, 7, rc("moss", 0))

    # 3) Right Granite Half (`x=17..30, y=6..27`) — rounded dome tilted outward-right, exposing smooth cut wall!
    right_poly = [
        (19, 6), (24, 6), (27, 8), (29, 12), (30, 18), (29, 24), (26, 27), (19, 27), (17, 24), (18, 15),
    ]
    base.poly(right_poly, rc("ibushi", 3))

    # Rough granite exterior on `x=21..30, y=6..27`
    for y in range(6, 28):
        for x in range(21, 31):
            if base.get(x, y)[3] == 0:
                continue
            is_outer = any(
                base.get(x + dx, y + dy)[3] == 0
                for dx, dy in ((1, 0), (0, -1), (0, 1))
            )
            if is_outer:
                base.px(x, y, rc("ibushi", 0))
                continue
            h = hash2d(x, y, 331)
            if y <= 13 and x <= 26:
                idx = 5 if h % 3 != 0 else 4
                base.px(x, y, rc("ibushi", idx))
            elif y <= 20:
                idx = 3 + (1 if x <= 24 else 0) - (1 if x >= 27 else 0)
                base.px(x, y, rc("ibushi", max(1, idx)))
            else:
                idx = 2 - (1 if (x >= 26 or y >= 25) else 0)
                base.px(x, y, rc("ibushi", max(1, idx)))
    base.line(23, 17, 27, 21, rc("ibushi", 1))
    base.line(23, 18, 26, 21, rc("ibushi", 4))

    # Razor-Smooth Planar Cut Face prominently visible in 3/4 on `x=17..21, y=7..25`!
    for y in range(7, 26):
        x_left = 19 if y < 12 else (18 if y < 19 else 17)
        x_right = 21 if y < 19 else 20
        for x in range(x_left, x_right + 1):
            band = (x + y) % 7
            if x == x_right:
                c = rc("coolwhite", 5 if y < 16 else 4)
            elif y < 12:
                c = rc("coolwhite", 5 if band < 3 else 4)
            elif y < 20:
                c = rc("coolwhite", 4 if band < 4 else 3)
            else:
                c = rc("coolwhite", 3 if band < 3 else 2)
            base.px(x, y, c)
    base.hline(19, 24, 6, rc("ibushi", 0))
    base.hline(19, 26, 27, rc("ibushi", 0))

    # Creeping green moss on Right Half's rounded shoulder (`x=21..27, y=7..13`) + base fern
    for y in range(7, 14):
        for x in range(21, 28):
            h = hash2d(x, y, 349)
            if base.get(x, y)[3] != 0 and (y <= 10 or (h % 3 == 0 and x <= 26)):
                base.px(x, y, rc("moss", 3 if y <= 9 else 2))
    for fx, fy, fc in [(2, 25, 2), (3, 26, 3), (27, 25, 2), (28, 26, 1)]:
        base.px(fx, fy, rc("moss", fc))

    # 4) 12-Frame Residual Mana Spark & Cut-Edge Refraction Loop (`x=12..19, y=5..24` ONLY)
    frames: list[Canvas] = []
    n_frames = 12
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        wave_y = 22 - int((f / n_frames) * 16)
        for y in range(7, 24):
            dist_w = min(abs(y - wave_y), abs(y - (wave_y + 16)), abs(y - (wave_y - 16)))
            if dist_w <= 2:
                c_edge = rc("white", 6) if dist_w == 0 else rc("glass", 6 if dist_w == 1 else 5)
                lx = 12 if y < 17 else 13
                rx = 19 if y < 12 else (18 if y < 19 else 17)
                cv.px(lx, y, c_edge)
                cv.px(rx, y, c_edge)

        arc_y1 = 19 - ((f * 2) % 12)
        if 8 <= arc_y1 <= 21:
            xl_a = 13 if arc_y1 < 17 else 14
            xr_a = 18 if arc_y1 < 12 else 17
            for ax in range(xl_a, xr_a + 1):
                ay = arc_y1 + int(round(math.sin(phase + ax * 0.9) * 0.7))
                if 6 <= ay <= 23:
                    cv.px(ax, ay, rc("white", 6) if ax == 15 else rc("glass", 6))

        spark_tracks = [
            (15, 23, 6, 0.00),
            (14, 22, 7, 0.25),
            (16, 23, 5, 0.50),
            (15, 20, 8, 0.75),
        ]
        for idx_s, (base_x, y_start, y_end, offset) in enumerate(spark_tracks):
            prog = ((f / n_frames) + offset) % 1.0
            sy = int(round(y_start - prog * (y_start - y_end)))
            sx = base_x + int(round(math.sin(prog * 2.0 * math.pi + idx_s * 1.7) * 1.0))
            sx = max(14, min(17, sx))
            sy = max(6, min(23, sy))
            if prog < 0.22 or prog > 0.85:
                cv.px(sx, sy, rc("glass", 4))
            elif 0.42 <= prog <= 0.62 and idx_s % 2 == 0:
                draw_sparkle(cv, sx, sy, 2, core=rc("white", 6), arm=rc("glass", 5))
            else:
                cv.px(sx, sy, rc("white", 6) if prog < 0.55 else rc("glass", 6))
                if sy + 1 <= 24:
                    cv.px(sx, sy + 1, rc("glass", 4))

        frames.append(cv)

    return frames


# ==============================================================================
# 3. `bd-v6-canyon-axe-cleave` (3x3 = 48x48px, 1 frame static, land)
# ==============================================================================


def build_canyon_axe_cleave() -> list[Canvas]:
    """Towering stratified red-ochre canyon cliff rock cleft vertically by a young warrior's
    relentless daily axe swings — deep jagged V-shaped chasm scar down the center rock face,
    fallen red stone chips, and a heavy double-bitted battleaxe wedged in a foreground stump.
    """
    cv = Canvas(48, 48)

    # 1) Grounded base shadows under towering cliff & foreground chopping stump
    draw_ground_shadow(cv, 22.5, 37.5, 20.5, 6.0, outer=rc("soil", 1), inner=rc("soil", 0))
    draw_ground_shadow(cv, 35.5, 42.5, 8.5, 3.8, outer=rc("soil", 1), inner=rc("soil", 0))

    # 2) Towering Stratified Red-Ochre Canyon Cliff Mass (`x=2..45, y=3..39`)
    # Sculpt Left Cliff Buttress (`x=2..22`) and Right Cliff Buttress (`x=25..45`)
    left_cliff = [
        (6, 3), (17, 3), (20, 6), (22, 16), (22, 37),
        (16, 39), (6, 38), (2, 34), (2, 16), (4, 7),
    ]
    right_cliff = [
        (27, 6), (30, 3), (40, 3), (43, 7), (45, 16), (45, 34),
        (41, 38), (29, 39), (25, 37), (25, 16),
    ]
    cv.poly(left_cliff, rc("brick", 3))
    cv.poly(right_cliff, rc("brick", 3))
    # Bridge lower canyon base behind V-chasm (`x=19..28, y=22..38`) before carving the deep gash
    cv.rect(19, 22, 28, 38, rc("brick", 1))

    # Stratified horizontal & gently dipping red-ochre sedimentary bands across both cliff faces
    for y in range(2, 40):
        # Sedimentary stratum index (3..4px per geological bed)
        bed = y // 4
        bed_rem = y % 4
        for x in range(2, 46):
            if cv.get(x, y)[3] == 0:
                continue
            h = hash2d(x, y, 409)
            # Check outer cliff silhouette contour
            is_edge = any(
                cv.get(x + dx, y + dy)[3] == 0
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                cv.px(x, y, rc("rooftile" if y < 14 else "brick", 0))
                continue

            # 3/4 Mesa Caprock Top Terraces (`y=3..11` on left, `y=4..12` on right)
            on_left_top = (x <= 19 and y <= 10 - (1 if x > 16 else 0))
            on_right_top = (x >= 28 and y <= 11 - (1 if x > 40 else 0))
            if on_left_top or on_right_top:
                if y in (10, 11) and ((on_left_top and y == 10) or (on_right_top and y == 11)):
                    # Crisp sunlit caprock rim lip
                    cv.px(x, y, rc("rooftile", 5))
                else:
                    t_ramp = "rooftile" if (x + y + h) % 3 != 0 else "soil"
                    t_idx = 5 if (x < 16 or (28 <= x <= 36)) else 4
                    if h % 5 == 0:
                        t_idx -= 1
                    cv.px(x, y, rc(t_ramp, t_idx))
                continue

            # Vertical canyon front faces with layered red sandstone, ochre & umber strata
            dip = 1 if (x > 30 and bed % 2 == 1) else 0
            eff_rem = (bed_rem + dip) % 4
            shade = 0
            if x < 9 or (26 <= x <= 31):
                shade = 1
            elif x > 39 or (18 <= x <= 21):
                shade = -1

            if eff_rem == 0:
                # Dark bedding seam / shale parting line
                r_name = "soil" if bed % 2 == 0 else "brick"
                r_idx = max(1, 2 + shade - (1 if h % 4 == 0 else 0))
            elif bed % 3 == 0:
                r_name = "rooftile"
                r_idx = max(1, min(5, 3 + shade + (1 if eff_rem == 1 else 0)))
            elif bed % 3 == 1:
                r_name = "brick"
                r_idx = max(1, min(5, 3 + shade + (1 if eff_rem == 1 and h % 2 == 0 else 0)))
            else:
                r_name = "soil"
                r_idx = max(1, min(5, 3 + shade))

            cv.px(x, y, rc(r_name, r_idx))

    # Vertical crag fissures & stepped cliff ledges on outer flanks
    cv.line(9, 12, 8, 30, rc("brick", 1))
    cv.line(10, 13, 9, 29, rc("rooftile", 4))
    cv.line(37, 13, 38, 31, rc("brick", 1))
    cv.line(36, 14, 37, 30, rc("brick", 4))

    # Sparse dry cliff-top scrub tufts (`moss` / `straw`)
    for tx, ty, tr in [(8, 5, "moss"), (13, 4, "straw"), (33, 6, "moss"), (38, 5, "straw")]:
        cv.px(tx, ty, rc(tr, 3))
        cv.px(tx + 1, ty, rc(tr, 4))
        cv.px(tx, ty + 1, rc(tr, 1))

    # 3) Deep Jagged V-Shaped Central Axe-Cleave Chasm (`x=17..29, y=3..39`)
    for y in range(3, 39):
        # Wide shattered V-mouth at cliff top (`w=5.5` half-width) narrowing to a deep razor gash
        t = (y - 2) / 36.0
        jitter = (1 if (y % 5 in (1, 2)) else (-1 if y % 7 == 4 else 0))
        cx = 23 + (0 if y < 18 else (1 if y % 6 < 3 else 0)) + jitter * (0 if y > 30 else 1)
        half_w = max(1.2, 5.2 * ((1.0 - t) ** 1.35) + (0.8 if y % 4 == 0 else 0.2))
        xl = int(round(cx - half_w))
        xr = int(round(cx + half_w))

        # Clear upper sky notch (`y <= 8`) so silhouette unmistakably splits at the top!
        for x in range(xl, xr + 1):
            if y <= 7 and abs(x - cx) <= half_w - 1.0:
                cv.px(x, y, (0, 0, 0, 0))
            elif abs(x - cx) <= max(0.8, half_w * 0.48):
                # Deepest abyssal axe-cut core
                cv.px(x, y, rc("ink", 0) if y > 10 else rc("rooftile", 0))
            else:
                # Steep inner V-cleft walls scarred by repeated axe impacts
                is_right_wall = (x > cx)
                cv.px(x, y, rc("brick", 4 if is_right_wall else 1))

        # Raw freshly-chipped axe-strike bevels & diagonal gouge marks flanking the chasm
        cv.px(xl - 1, y, rc("brick", 1))
        cv.px(xl - 2, y, rc("rooftile", 4 if y % 3 != 0 else 5))
        cv.px(xr + 1, y, rc("brick", 5 if y % 2 == 0 else 6))
        if y % 5 == 2 and y > 9:
            # Diagonal stray axe-bite scar radiating into cliff wall
            cv.line(xl - 4, y - 1, xl - 1, y + 1, rc("brick", 1))
            cv.line(xl - 4, y, xl - 2, y + 2, rc("brick", 5))
            cv.line(xr + 1, y + 1, xr + 4, y - 1, rc("brick", 1))
            cv.line(xr + 1, y + 2, xr + 4, y, rc("rooftile", 5))

    # 4) Fallen Shattered Red-Ochre Rock Chips & Talus below the Chasm (`x=9..29, y=37..45`)
    chips = [
        (11, 40, 3, 2, "brick", 4),
        (15, 42, 2, 2, "rooftile", 4),
        (19, 39, 4, 3, "brick", 5),
        (22, 43, 3, 2, "rooftile", 3),
        (24, 40, 3, 2, "soil", 4),
        (17, 44, 2, 1, "brick", 6),
        (26, 43, 2, 2, "brick", 4),
        (13, 39, 2, 2, "stone", 4),
    ]
    for cx_p, cy_p, cw, ch, cr_name, cr_idx in chips:
        cv.rect(cx_p, cy_p, cx_p + cw - 1, cy_p + ch - 1, rc(cr_name, cr_idx))
        cv.hline(cx_p, cx_p + cw - 1, cy_p + ch, rc("brick", 0))
        cv.px(cx_p, cy_p, rc(cr_name, min(6, cr_idx + 1)))

    # 5) Foreground Chopping Stump (`x=29..42, y=34..45`) & Wedged Double-Bitted Battleaxe
    # Furrowed oak stump bark & flaring roots (`y=36..45`)
    for y in range(36, 45):
        flare = 1 if y >= 42 else 0
        x0_s = 30 - flare
        x1_s = 41 + flare
        for x in range(x0_s, x1_s + 1):
            if x == x0_s or x == x1_s or y == 44:
                cv.px(x, y, rc("wood", 0))
            else:
                bark_col = (x - 30) % 3
                b_idx = 4 if (x < 34 and bark_col == 1) else (3 if bark_col != 0 else 1)
                if x > 38:
                    b_idx = max(1, b_idx - 1)
                cv.px(x, y, rc("wood" if bark_col != 0 else "darkwood", b_idx))

    # 3/4 Oval Growth-Ring Stump Top (`cx=35.5, cy=36.0, rx=5.8, ry=2.4`)
    cv.ellipse(35.5, 36.0, 6.0, 2.5, rc("wood", 0))
    cv.ellipse(35.5, 36.0, 5.0, 1.8, rc("cedar", 5))
    cv.ring_ellipse(35.5, 36.0, 3.6, 1.2, 0.9, rc("cedar", 4))
    cv.px(35, 36, rc("cream", 5))
    cv.px(36, 36, rc("cedar", 6))

    # Heavy Double-Bitted Training Battleaxe wedged into stump top (`x=27..45, y=20..37`)
    # Opposing twin crescent blades flanking central eye `(34, 29)`:
    # (a) Upper-left crescent blade arcing above haft (`x=27..34, y=22..29`)
    cv.poly([(34, 28), (32, 22), (28, 25), (27, 28), (32, 30)], rc("steel", 4))
    cv.line(32, 22, 28, 25, rc("steel", 6))
    cv.line(28, 25, 27, 28, rc("steel", 6))
    cv.line(32, 21, 34, 27, rc("steel", 0))
    cv.line(27, 29, 32, 31, rc("steel", 0))

    # (b) Lower-right crescent blade arcing below haft & wedged deep into stump (`x=33..40, y=29..36`)
    cv.poly([(35, 29), (40, 31), (38, 35), (33, 36), (33, 31)], rc("steel", 3))
    cv.line(40, 31, 38, 35, rc("steel", 6))
    cv.line(39, 31, 37, 35, rc("steel", 5))
    cv.line(35, 28, 40, 30, rc("steel", 0))
    cv.vline(32, 31, 36, rc("steel", 0))
    # Deep split notch in oak stump top where lower blade is wedged
    cv.hline(32, 38, 36, rc("darkwood", 0))
    cv.px(31, 35, rc("cedar", 6))

    # Sturdy angled ashwood haft passing through central axe-eye `(34, 29)` up-right to `(43, 20)`
    for i in range(-1, 10):
        hx = 34 + i
        hy = 29 - i
        is_grip = (4 <= i <= 7)
        cv.px(hx - 1, hy, rc("wood", 0))
        cv.px(hx, hy, rc("cha", 4) if is_grip else rc("cedar", 5))
        cv.px(hx + 1, hy, rc("cha", 2) if is_grip else rc("wood", 3))
        cv.px(hx + 1, hy + 1, rc("wood", 0))
    # Forged steel axe-eye collar at (33..35, 28..30) & steel pommel cap at (43..44, 19..21)
    cv.rect(33, 28, 35, 30, rc("steel", 4))
    cv.px(34, 28, rc("steel", 6))
    cv.rect(43, 19, 44, 20, rc("steel", 5))
    cv.px(44, 19, rc("steel", 6))
    cv.px(45, 20, rc("steel", 0))

    return [cv]


# ==============================================================================
# 4. `bd-v6-solar-dragon-nest-hoard` (4x3 = 64x48px, 12 frames, land)
# ==============================================================================


def build_solar_dragon_nest_hoard() -> list[Canvas]:
    """Craggy mountain-cliff woven branch & stone dragon nest (`x=2..61, y=6..45`), piled in
    the center (`x=16..47, y=12..35`) with glittering gold coins, shed crimson dragon scales,
    a dented knight's helm, weird magic curios, and a glowing purple potion bottle & grimoire
    sparkling across 12 frames. Outer nest rim cells stay 100% static!
    """
    base = Canvas(64, 48)

    # 1) Broad mountain-ledge contact shadow (`x=3..61, y=22..46`)
    draw_ground_shadow(base, 32.0, 29.5, 29.0, 16.0, outer=rc("pavement", 1), inner=rc("stone", 0))

    # 2) Outer Craggy Cliff Stone Ring Foundation (`x=2..61, y=14..45`)
    crags = [
        (8, 28, 6, 7), (14, 37, 8, 6), (26, 41, 9, 5), (39, 41, 9, 5),
        (50, 37, 8, 6), (56, 28, 6, 7), (11, 17, 7, 5), (52, 17, 7, 5),
        (22, 11, 8, 4), (41, 11, 8, 4),
    ]
    for ccx, ccy, crx, cry in crags:
        for y in range(ccy - cry, ccy + cry + 1):
            for x in range(ccx - crx, ccx + crx + 1):
                d = ((x - ccx) / crx) ** 2 + ((y - ccy) / cry) ** 2
                if d <= 1.0:
                    h = hash2d(x, y, 503)
                    if d > 0.78:
                        base.px(x, y, rc("stone", 0))
                    elif y < ccy - cry * 0.25:
                        base.px(x, y, rc("stone", 4 + (h % 2)))
                    elif x < ccx:
                        base.px(x, y, rc("ibushi", 3 + (h % 2)))
                    else:
                        base.px(x, y, rc("ibushi", 1 + (h % 2)))

    # 3) Sweeping 3/4 Woven Gnarled Branch & Deadwood Dragon Nest (`cx=31.5, cy=24.5`)
    for y in range(6, 44):
        for x in range(4, 60):
            dx = (x - 31.5) / 27.5
            dy = (y - 24.5) / 17.5
            r2 = dx * dx + dy * dy
            if r2 > 1.04:
                continue
            # Inner nest hollow (`x=14..49, y=13..34`) vs thick woven branch rim
            in_dx = (x - 31.5) / 18.0
            in_dy = (y - 23.5) / 10.5
            in_r2 = in_dx * in_dx + in_dy * in_dy
            h = hash2d(x, y, 521)

            if in_r2 < 1.0:
                # Deep warm-dark nest floor bedding of twigs, straw & charred bark
                weave = (x + y * 2) % 5
                if weave == 0 and h % 3 == 0:
                    base.px(x, y, rc("straw", 2))
                elif weave == 2:
                    base.px(x, y, rc("wood", 2))
                else:
                    base.px(x, y, rc("darkwood", 1 + (h % 2)))
            else:
                # Interlaced curved branches around the 3/4 rim!
                ang = math.atan2(dy, dx)
                radial = math.sqrt(r2)
                # Criss-crossing helical branch strands
                strand = math.sin(ang * 9.0 + radial * 14.0) + 0.6 * math.cos(ang * 6.0 - radial * 11.0)
                if r2 > 0.92:
                    base.px(x, y, rc("darkwood", 0))
                elif strand > 0.55:
                    # Sunlit top-left rim branches vs shaded bottom-right rim
                    sun = (1 if (x < 34 and y < 24) else 0) + (1 if y < 15 else 0)
                    base.px(x, y, rc("cedar" if h % 3 == 0 else "wood", min(6, 3 + sun)))
                elif strand > -0.25:
                    base.px(x, y, rc("wood", 2 + (1 if y < 20 else 0)))
                else:
                    # Deep shadow interstices between woven boughs
                    base.px(x, y, rc("darkwood", 0 if h % 3 == 0 else 1))

    # Crisp protruding branch forks & deadwood twigs around outer rim for silhouette richness
    twig_spurs = [
        (9, 18, 4, 15), (7, 25, 2, 24), (11, 35, 6, 38), (21, 41, 18, 44),
        (43, 41, 46, 44), (53, 34, 58, 37), (56, 23, 61, 21), (51, 14, 56, 11),
        (31, 7, 34, 5), (20, 8, 16, 6),
    ]
    for x0_t, y0_t, x1_t, y1_t in twig_spurs:
        base.line(x0_t, y0_t, x1_t, y1_t, rc("wood", 4 if y0_t < 25 else 3))
        base.line(x0_t, y0_t + 1, x1_t, y1_t + 1, rc("darkwood", 0))

    # 4) Central Glittering Gold & Curio Hoard (`x=16..47, y=12..34`)
    # Mound of gleaming gold coins (`yellow[1..5]`, `orange[2..4]`, `cream[5]`)
    gold_lobes = [
        (31.5, 24.5, 14.5, 8.2),
        (25.0, 22.0, 8.5, 6.2),
        (37.5, 22.5, 8.5, 6.0),
        (31.5, 18.5, 7.5, 5.2),
    ]
    for y in range(12, 34):
        for x in range(16, 48):
            in_gold = any(
                ((x - gx) / grx) ** 2 + ((y - gy) / gry) ** 2 <= 1.0
                for gx, gy, grx, gry in gold_lobes
            )
            if not in_gold:
                continue
            # Edge contour of gold mound
            is_g_edge = not all(
                any(
                    ((x + dx - gx) / grx) ** 2 + ((y + dy - gy) / gry) ** 2 <= 1.0
                    for gx, gy, grx, gry in gold_lobes
                )
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_g_edge:
                base.px(x, y, rc("yellow", 0) if y >= 24 else rc("orange", 2))
                continue
            # Individual stacked coin rims (`2x2` / `3x2` glinting gold discs)
            h = hash2d(x, y, 547)
            coin_row = (y + (x // 3)) % 3
            if coin_row == 0 and x < 39:
                base.px(x, y, rc("yellow", 5 if h % 3 != 0 else 4))
            elif coin_row == 1:
                base.px(x, y, rc("yellow", 3 + (h % 2)))
            else:
                base.px(x, y, rc("orange", 3 if x < 35 else 2))

    # Golden Crown / Circlet near hoard peak (`x=29..35, y=13..17`) + emerald & sapphire gems
    base.rect(29, 15, 35, 17, rc("yellow", 4))
    base.hline(29, 35, 17, rc("orange", 2))
    for px_sp in (29, 31, 33, 35):
        base.px(px_sp, 13, rc("yellow", 5))
        base.px(px_sp, 14, rc("yellow", 4))
    base.px(31, 16, rc("green", 4))
    base.px(33, 16, rc("blue", 4))

    # Tilted Golden Goblet (`x=37..40, y=15..19`)
    base.rect(37, 15, 40, 17, rc("yellow", 5))
    base.hline(38, 39, 16, rc("ink", 0))
    base.px(38, 18, rc("orange", 3))
    base.hline(37, 40, 19, rc("yellow", 4))

    # 5 Shed Crimson Solar-Dragon Scales (`red[0..5]`, `orange[4]`) scattered across the hoard!
    scales = [(18, 22), (22, 28), (33, 29), (43, 25), (41, 18)]
    for sx, sy in scales:
        # 5x5 pointed shield-shaped dragon scale
        base.poly([(sx, sy - 2), (sx + 2, sy), (sx + 1, sy + 2), (sx - 1, sy + 2), (sx - 2, sy)], rc("red", 3))
        base.px(sx - 1, sy - 1, rc("orange", 4))
        base.px(sx, sy - 1, rc("red", 5))
        base.px(sx, sy, rc("red", 4))
        base.px(sx + 1, sy + 1, rc("red", 2))
        base.px(sx, sy + 2, rc("red", 0))
        base.px(sx + 2, sy + 1, rc("red", 0))
        base.px(sx - 2, sy + 1, rc("red", 1))

    # Dented Steel Knight's Great-Helm (`x=19..25, y=16..23`) tilted on left slope of hoard
    base.poly([(20, 16), (24, 16), (25, 19), (25, 22), (20, 23), (19, 20)], rc("steel", 3))
    base.hline(20, 23, 16, rc("steel", 5))
    base.px(21, 17, rc("steel", 6))
    base.px(22, 17, rc("steel", 5))
    # Dark T-shaped visor slit + battle dent crease
    base.hline(20, 24, 19, rc("steel", 0))
    base.vline(22, 19, 22, rc("steel", 0))
    base.px(23, 18, rc("steel", 1))  # dented brow
    base.line(19, 20, 20, 23, rc("steel", 0))
    # Torn crimson knight plume behind helm
    base.px(18, 16, rc("red", 4))
    base.px(19, 15, rc("red", 5))
    base.px(18, 17, rc("red", 2))

    # Weird Magic Curios: Curved ivory horn (`x=44..46, y=20..23`) & teal crystal (`x=25..27, y=25..28`)
    base.line(44, 23, 46, 20, rc("cream", 6))
    base.line(45, 23, 46, 21, rc("cream", 3))
    base.poly([(25, 27), (26, 24), (27, 27), (26, 28)], rc("teal", 4))
    base.px(26, 25, rc("teal", 5))
    base.px(27, 28, rc("teal", 1))

    # Glowing Purple Potion Bottle (`x=28..33, y=19..27`) — nestled dead-center!
    # Cork & glass neck (`y=19..21`)
    base.rect(30, 19, 31, 19, rc("cedar", 4))
    base.rect(29, 20, 32, 20, rc("coolwhite", 5))
    base.rect(30, 21, 31, 21, rc("glass", 4))
    # Round glass flask body (`x=28..33, y=22..27`)
    base.poly([(29, 22), (32, 22), (33, 24), (33, 26), (32, 27), (29, 27), (28, 26), (28, 24)], rc("ink", 1))
    base.rect(29, 23, 32, 26, rc("pink", 2))
    base.rect(29, 24, 31, 25, rc("pink", 4))
    base.px(29, 23, rc("white", 6))  # crisp glass highlight
    base.hline(29, 32, 27, rc("ink", 0))

    # Open Arcane Grimoire (`x=35..43, y=21..27`) tilted on right slope of hoard
    base.poly([(35, 23), (42, 21), (43, 26), (36, 28)], rc("maple", 1))
    base.poly([(36, 23), (39, 22), (40, 26), (37, 27)], rc("cream", 5))
    base.poly([(39, 22), (42, 22), (42, 25), (40, 26)], rc("cream", 4))
    base.line(39, 22, 40, 26, rc("wood", 2))  # spine crease
    base.px(35, 23, rc("yellow", 5))  # brass book corner clasp
    base.px(43, 26, rc("yellow", 4))
    base.px(37, 24, rc("pink", 3))
    base.px(41, 24, rc("ink", 2))

    # 5) 12-Frame Hoard Glint, Swirling Purple Potion & Grimoire Rune Loop
    # STRICTLY confined to `x=17..45, y=13..30` so ALL outer nest rim cells (`x<16`, `x>=48`, `y>=32`)
    # stay 100% static!
    frames: list[Canvas] = []
    n_frames = 12
    glint_sites = [
        (31, 14, rc("yellow", 4)),   # crown peak
        (21, 17, rc("coolwhite", 5)),  # knight helm brow
        (39, 15, rc("yellow", 5)),   # golden goblet
        (26, 25, rc("teal", 5)),     # curio crystal
        (43, 24, rc("orange", 4)),   # crimson dragon scale
        (24, 21, rc("yellow", 4)),   # left coin stack
    ]
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Swirling luminescent purple potion liquid (`x=29..32, y=23..26`) + rising arcane mote
        swirl = f % 4
        cv.rect(29, 23, 32, 26, rc("pink", 2))
        cv.px(29 + (swirl % 3), 24, rc("pink", 4))
        cv.px(30 + ((swirl + 1) % 2), 25, rc("pink", 5))
        cv.px(31 - (swirl % 2), 26, rc("pink", 3))
        cv.px(29, 23, rc("white", 6))
        # Tiny violet vapor mote above cork (`y=16..18`)
        mote_y = 18 - (f % 3)
        if f % 6 < 4:
            cv.px(30 + (f % 2), mote_y, rc("pink", 5 if f % 3 == 0 else 4))

        # Pulsing arcane rune script on the open grimoire pages (`x=37..41, y=23..25`)
        rune_bright = 4 + int(round(0.5 + 0.5 * math.sin(phase)))
        cv.px(37, 24, rc("pink", rune_bright))
        cv.px(38, 25, rc("glass", 4 + (f % 3)))
        cv.px(41, 23, rc("pink", 3 + ((f + 2) % 3)))

        # Staggered star sparkles across coins, crown, helm, and curios (strictly inside x=18..44, y=13..29)
        for idx_g, (gx, gy, g_arm) in enumerate(glint_sites):
            local_t = (f + idx_g * 2) % n_frames
            if local_t == 0:
                draw_sparkle(cv, gx, gy, 1, core=rc("white", 6), arm=g_arm)
            elif local_t == 1:
                draw_sparkle(cv, gx, gy, 2, core=rc("white", 6), arm=g_arm)
            elif local_t == 2:
                draw_sparkle(cv, gx, gy, 1, core=g_arm, arm=g_arm)

        frames.append(cv)

    return frames


# ==============================================================================
# 5. `bd-v6-ancient-master-tree-grave` (3x3 = 48x48px, 12 frames, land)
# ==============================================================================


def build_ancient_master_tree_grave() -> list[Canvas]:
    """Woodland burial mound of a legendary human archmage master: gnarled mossy ancient tree
    roots & arched bough (`y=2..32`) embracing a small weathered stone headstone (`x=19..28,
    y=18..33`), surrounded across the base (`y=26..45`) by a lush carpet of pure white blossoms
    swaying gently with 3 rising white-gold petals in the center cells across 12 frames.
    """
    base = Canvas(48, 48)

    # 1) Grounded woodland mound shadow (`x=3..44, y=32..46`)
    draw_ground_shadow(base, 24.0, 39.0, 20.5, 6.8, outer=rc("foliage", 0), inner=rc("darkwood", 0))

    # 2) Lush Dark-Green Woodland Turf & Flowerbed Mound (`x=3..44, y=26..45`)
    mound_lobes = [
        (24.0, 36.5, 19.5, 8.2),
        (13.0, 34.5, 9.5, 6.2),
        (35.0, 35.0, 9.5, 6.0),
        (24.0, 31.5, 14.0, 5.5),
    ]
    for y in range(25, 46):
        for x in range(3, 45):
            inside = any(
                ((x - mx) / mrx) ** 2 + ((y - my) / mry) ** 2 <= 1.0
                for mx, my, mrx, mry in mound_lobes
            )
            if not inside:
                continue
            is_m_edge = not all(
                any(
                    ((x + dx - mx) / mrx) ** 2 + ((y + dy - my) / mry) ** 2 <= 1.0
                    for mx, my, mrx, mry in mound_lobes
                )
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_m_edge:
                base.px(x, y, rc("foliage", 0 if y >= 36 else 1))
                continue
            h = hash2d(x // 2, y // 2, 613)
            sub = hash2d(x, y, 619)
            if y < 33 and x < 28:
                base.px(x, y, rc("foliage", 3 + (h % 2)))
            elif sub % 5 == 0:
                base.px(x, y, rc("moss", 2 + (h % 2)))
            else:
                base.px(x, y, rc("foliage", 1 + (h % 3)))

    # 3) Gnarled Ancient Tree Trunk, Protective Arched Bough & Embracing Roots (`y=2..34`)
    # Dark shaded shrine hollow behind where the headstone sits (`x=16..30, y=15..32`)
    base.ellipse(23.5, 24.0, 7.5, 8.5, rc("darkwood", 0))
    base.ellipse(23.5, 24.5, 6.2, 7.2, rc("darkwood", 1))

    # Gnarled main trunk rising on left-center (`x=11..22, y=9..29`) & sweeping right bough (`x=15..39, y=5..16`)
    trunk_bands = [
        # Left main trunk column
        (15.5, 19.0, 5.0, 10.0),
        # Sweeping protective arch bough over the headstone
        (25.0, 10.5, 13.5, 4.5),
        # Right descending support bough / root buttress
        (32.5, 19.5, 4.2, 9.0),
    ]
    for tcx, tcy, trx, try_r in trunk_bands:
        for y in range(int(tcy - try_r - 1), int(tcy + try_r + 1) + 1):
            for x in range(int(tcx - trx - 1), int(tcx + trx + 1) + 1):
                if ((x - tcx) / trx) ** 2 + ((y - tcy) / try_r) ** 2 <= 1.0:
                    # Carve out the arched shrine alcove (`x=18..29, y=16..33`)
                    if ((x - 23.5) / 6.2) ** 2 + ((y - 25.0) / 9.2) ** 2 < 1.0:
                        continue
                    bark_streak = (x + y // 3) % 3
                    sun = 1 if (x < 22 and y < 18) else 0
                    if bark_streak == 0:
                        base.px(x, y, rc("darkwood", 2 + sun))
                    else:
                        base.px(x, y, rc("wood", 2 + sun + (1 if bark_streak == 1 and x < 26 else 0)))

    # Two gnarled S-curved mossy roots embracing the stone tablet on left (`x=7..19`) & right (`x=28..40`)
    for i in range(11):
        # Left curving root flare
        lx = 16 - int(round(i * 0.85))
        ly = 24 + int(round((i / 10.0) ** 1.3 * 9.0))
        base.rect(lx - 1, ly, lx + 2, ly + 2, rc("wood", 3 if i < 6 else 2))
        base.px(lx - 1, ly, rc("wood", 5 if i < 7 else 4))
        base.px(lx + 1, ly + 1, rc("darkwood", 1))
        base.px(lx - 2, ly + 1, rc("darkwood", 0))
        if i % 3 == 1:
            base.px(lx, ly, rc("moss", 3))
        # Right curving root flare
        rx = 31 + int(round(i * 0.85))
        ry = 24 + int(round((i / 10.0) ** 1.3 * 9.0))
        base.rect(rx - 2, ry, rx + 1, ry + 2, rc("wood", 2))
        base.px(rx - 1, ry, rc("wood", 4 if i < 6 else 3))
        base.px(rx + 1, ry + 1, rc("darkwood", 0))
        if i % 3 == 0:
            base.px(rx - 1, ry + 1, rc("moss", 2))

    # Multi-lobed ancient mossy canopy clusters (`y=2..17`) framing the top arch
    canopy_nodes = [
        (13, 9, 6, "foliage", 701),
        (21, 6, 6, "moss", 709),
        (29, 7, 6, "foliage", 719),
        (36, 10, 5, "moss", 727),
        (9, 13, 5, "moss", 733),
        (39, 13, 4, "foliage", 739),
    ]
    for cx_c, cy_c, rad_c, r_can, s_can in canopy_nodes:
        draw_foliage_cluster(base, cx_c, cy_c, rad_c, ramp=r_can, seed=s_can)

    # Hanging moss tendrils beneath the arch bough (`y=13..17`)
    for mx, my_len in [(18, 3), (22, 2), (26, 2), (30, 3)]:
        for dy in range(my_len):
            base.px(mx, 13 + dy, rc("moss", 3 - dy))

    # 4) Small Weathered Stone Headstone (`x=19..28, y=18..33`) embraced at the center!
    # Rounded-shoulder weathered limestone tablet
    head_poly = [
        (21, 18), (26, 18), (28, 20), (28, 33), (19, 33), (19, 20),
    ]
    base.poly(head_poly, rc("stone", 4))
    # Material-native stone contour & sunlit top-left chamfer bevel
    base.hline(21, 26, 18, rc("stone", 0))
    base.px(20, 19, rc("stone", 0))
    base.px(27, 19, rc("stone", 0))
    base.vline(19, 20, 32, rc("stone", 1))
    base.vline(28, 20, 32, rc("stone", 0))
    base.hline(19, 28, 33, rc("stone", 0))
    # Sunlit top arch & left bevel (`stone[6]` / `coolwhite[4]`)
    base.hline(21, 25, 19, rc("stone", 6))
    base.vline(20, 20, 31, rc("stone", 6))
    base.vline(27, 21, 32, rc("stone", 2))
    base.hline(20, 27, 32, rc("stone", 2))

    # Subtle weathered stone grain + creeping moss on upper-right corner of headstone
    for y in range(20, 32):
        for x in range(21, 27):
            h = hash2d(x, y, 641)
            if h % 7 == 0:
                base.px(x, y, rc("stone", 5 if x < 24 else 3))
    for mx, my, mc in [
        (25, 19, 4), (26, 19, 3), (26, 20, 4), (27, 20, 2), (26, 21, 3), (27, 22, 2),
    ]:
        base.px(mx, my, rc("moss", mc))

    # Carved Arcane Crescent-Star & Mage Staff Emblem on Headstone Face (`x=21..25, y=21..30`)
    base.vline(23, 25, 30, rc("stone", 2))
    base.vline(24, 25, 30, rc("stone", 5))  # sunlit carved groove edge
    # Crescent & radiant star jewel crown of the archmage staff (`y=21..24`)
    base.px(23, 21, rc("stone", 2))
    base.px(21, 22, rc("stone", 2))
    base.px(25, 22, rc("stone", 2))
    base.px(22, 24, rc("stone", 2))
    base.px(24, 24, rc("stone", 2))
    base.px(23, 23, rc("coolwhite", 5))     # luminous carved star center
    base.hline(22, 25, 28, rc("stone", 3))  # subtle epitaph line

    # 5) Lush Carpet of Pure White Woodland Blossoms (`y=27..44`)
    # Outer blossoms (`x < 16` or `x >= 32`) baked onto static `base` so outer columns stay 100% static!
    outer_blossoms = [
        (6, 35, 0), (9, 32, 1), (11, 37, 2), (7, 40, 1), (12, 41, 0), (14, 35, 1),
        (14, 43, 2), (34, 35, 0), (37, 32, 1), (36, 38, 2), (40, 36, 0), (39, 41, 1),
        (34, 42, 0), (42, 39, 2),
    ]
    for bx, by, bst in outer_blossoms:
        _draw_blossom(base, bx, by, style=bst, sway_dx=0, gleam=False)

    # Center-column blossoms (`x=17..30, y=31..44`) sway gently in a 12-frame woodland breeze!
    center_blossoms = [
        (17, 34, 0), (20, 35, 1), (24, 35, 0), (28, 34, 1), (30, 36, 2),
        (18, 38, 1), (22, 38, 0), (26, 38, 1), (29, 39, 0),
        (17, 42, 2), (21, 42, 0), (25, 41, 1), (28, 43, 0), (23, 44, 2),
    ]

    frames: list[Canvas] = []
    n_frames = 12
    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)

        # Gentle breeze ripple across center flowerbed (`x=16..31` ONLY)
        for idx_b, (bx, by, bst) in enumerate(center_blossoms):
            wave = math.sin(phase - (bx - 16) * 0.28 + idx_b * 0.35)
            sway_dx = 1 if (wave > 0.68 and bx < 30) else 0
            gleam = (wave > 0.45)
            _draw_blossom(cv, bx, by, style=bst, sway_dx=sway_dx, gleam=gleam)

        # 3 Rising White-Gold Petals drifting upward in the center cells (`x=17..30, y=10..34`)
        petal_tracks = [
            (20, 33, 12, 0.00),
            (26, 34, 11, 0.33),
            (23, 32, 10, 0.67),
        ]
        for idx_p, (px_base, py_start, py_end, p_off) in enumerate(petal_tracks):
            prog = ((f / n_frames) + p_off) % 1.0
            py = int(round(py_start - prog * (py_start - py_end)))
            px = px_base + int(round(math.sin(prog * 2.0 * math.pi + idx_p * 2.1) * 2.0))
            px = max(17, min(30, px))
            py = max(10, min(34, py))
            if prog < 0.82:
                # 2px fluttering white-gold blossom petal
                cv.px(px, py, rc("white", 6))
                if int(prog * 12 + idx_p) % 2 == 0:
                    cv.px(min(30, px + 1), py, rc("cream", 5) if prog < 0.5 else rc("yellow", 4))
                else:
                    cv.px(px, max(10, py - 1), rc("cream", 6))
            else:
                # Soft fading petal glint at top of drift
                cv.px(px, py, rc("coolwhite", 4))

        frames.append(cv)

    return frames


# ==============================================================================
# 6. `bd-v6-phantom-mirror-mist` (2x2 = 32x32px, 12 frames, land)
# ==============================================================================


def build_phantom_mirror_mist() -> list[Canvas]:
    """Deep-forest mossy stone basin/mirror rock (`ibushi`/`moss`) over which a pale
    blue-silver phantom mist silhouette (`coolwhite[2..5]`/`glass[4..6]`) condenses,
    shimmers gently, and dissipates in a seamless 12-frame loop (`rep_frame=2` = condensed).
    """
    base = Canvas(32, 32)

    # 1) Grounded woodland contact shadow & dark forest ferns around base (`y=21..30`)
    draw_ground_shadow(base, 16.0, 25.5, 13.0, 4.8, outer=rc("foliage", 0), inner=rc("ibushi", 0))

    fern_tufts = [
        (4, 24), (3, 25), (5, 26), (27, 24), (28, 25), (26, 26), (7, 28), (24, 28),
    ]
    for fx, fy in fern_tufts:
        base.px(fx, fy, rc("foliage", 2))
        base.px(fx + (1 if fx < 16 else -1), fy + 1, rc("moss", 3))
        base.px(fx, fy + 1, rc("foliage", 0))

    # 2) Ancient Carved Mossy Basalt & Slate Mirror-Stone Basin (`x=3..28, y=16..29`)
    # Chunky 3/4 octagonal/oval stone pedestal & rim
    for y in range(16, 30):
        for x in range(3, 29):
            # Upper basin bowl (`cx=15.5, cy=20.5, rx=12.2, ry=4.8`) + thick stone skirt (`y=21..29`)
            in_rim = (((x - 15.5) / 12.2) ** 2 + ((y - 20.5) / 4.8) ** 2 <= 1.0)
            in_skirt = (20 <= y <= 28 and (((x - 15.5) / 11.4) ** 2 + ((y - 22.5) / 6.6) ** 2 <= 1.0))
            if not (in_rim or in_skirt):
                continue
            h = hash2d(x, y, 809)
            # Outer stone contour
            in_next = [
                (((x + dx - 15.5) / 12.2) ** 2 + ((y + dy - 20.5) / 4.8) ** 2 <= 1.0)
                or (20 <= y + dy <= 28 and (((x + dx - 15.5) / 11.4) ** 2 + ((y + dy - 22.5) / 6.6) ** 2 <= 1.0))
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            ]
            if not all(in_next):
                base.px(x, y, rc("ibushi", 1 if (x + y < 34) else 0))
                continue

            if y <= 23 and in_rim:
                # 3/4 Top stone rim bevel
                sun = 5 if (x < 17 and y < 21) else (4 if x < 22 else 3)
                if h % 5 == 0:
                    sun += 1
                base.px(x, y, rc("ibushi", min(6, sun)))
            else:
                # Front carved basalt apron with weathered vertical rune flutes
                flute = (x - 6) % 4
                idx = 3 if (x < 16 and flute != 0) else (2 if flute != 0 else 1)
                if y >= 27:
                    idx = max(1, idx - 1)
                base.px(x, y, rc("ibushi", idx))

    # Creeping forest moss pads hugging left & right corners of the stone basin
    moss_blobs = [
        (5, 19, 3), (6, 20, 4), (7, 20, 3), (6, 21, 2), (7, 25, 3), (8, 26, 2),
        (24, 19, 3), (25, 20, 4), (26, 21, 2), (23, 25, 3), (24, 26, 2), (22, 26, 4),
    ]
    for mx, my, mc in moss_blobs:
        base.px(mx, my, rc("moss", mc))
        base.px(mx, my + 1, rc("moss", max(1, mc - 2)))

    # 3) Still Reflective Mirror-Water Pool inside the Basin (`cx=15.5, cy=20.2, rx=8.8, ry=2.9`)
    for y in range(17, 24):
        for x in range(6, 26):
            d = ((x - 15.5) / 8.8) ** 2 + ((y - 20.2) / 2.9) ** 2
            if d <= 1.0:
                if d > 0.78:
                    # Inner submerged stone lip & pale meniscus
                    base.px(x, y, rc("ibushi", 1) if y <= 19 else rc("tile", 3))
                elif y <= 19:
                    base.px(x, y, rc("glass", 1 if x > 14 else 2))
                else:
                    base.px(x, y, rc("glass", 2 if (x + y) % 3 != 0 else 3))

    # Crisp front inner rim catchlight below the water pool (`y=23`)
    base.hline(10, 20, 23, rc("ibushi", 5))

    # 4) 12-Frame Seamless Phantom Mist Silhouette Condensation & Dissipation (`x=7..24, y=2..22`)
    # Designed so `rep_frame=2` (and frames 1..4) displays the clear, serene cloaked phantom
    # silhouette rising from the mirror water, then parting gracefully into silver-blue mist wisps!
    frames: list[Canvas] = []
    n_frames = 12

    for f in range(n_frames):
        cv = base.clone()
        phase = 2.0 * math.pi * (f / n_frames)
        sway = math.sin(phase) * 0.75

        # Mirror-water concentric shimmer ripple (`y=19..22, x=9..22`)
        rip_r = 2.5 + ((f % 6) * 1.05)
        for x in range(8, 24):
            for y in range(18, 23):
                d_pool = ((x - 15.5) / 8.0) ** 2 + ((y - 20.2) / 2.4) ** 2
                if d_pool > 0.92:
                    continue
                d_ring = math.sqrt(((x - 15.5) ** 2) + (((y - 20.2) * 2.6) ** 2))
                if abs(d_ring - rip_r) <= 0.65:
                    cv.px(x, y, rc("glass", 5 if f in (1, 2, 3, 4) else 4))
                elif f in (1, 2, 3, 4, 5) and abs(x - 15.5) <= 2.2 and 19 <= y <= 21:
                    # Pale silver reflection directly beneath the phantom figure
                    cv.px(x, y, rc("coolwhite", 4 if abs(x - 15.5) <= 1.0 else 3))

        if f in (1, 2, 3, 4, 5):
            # Condensed Ethereal Cloaked Human Phantom Silhouette (`y=3..20`)
            # `f=2, 3` = fullest clarity; `f=1` = coalescing; `f=4, 5` = beginning to veil in mist
            density = {1: 0.82, 2: 1.00, 3: 1.00, 4: 0.90, 5: 0.74}[f]
            head_cy = 6.2 + (0.4 if f == 1 else (-0.3 if f in (4, 5) else 0.0))
            cx_fig = 15.5 + sway * 0.6

            for y in range(4, 21):
                # Clear serene hooded/cloaked human bust & flowing mist robe silhouette
                if y <= 8:
                    # Rounded hooded head (`y=4..8`, 5-6px wide at center)
                    dy_h = (y - 6.0) / 2.6
                    half_w = 2.8 * math.sqrt(max(0.0, 1.0 - dy_h * dy_h)) * density
                elif y == 9:
                    # Gentle neck / collar indentation so head & shoulders read unmistakably!
                    half_w = 1.9 * density
                elif y <= 14:
                    # Cloaked shoulders & folded sleeves (`y=10..14`, ~9-10px wide)
                    t_b = (y - 9.5) / 5.0
                    half_w = (3.1 + 1.7 * math.sin(t_b * math.pi * 0.85)) * density
                else:
                    # Trailing mist robe tapering gracefully into mirror water (`y=15..20`)
                    t_l = (y - 14.0) / 6.5
                    half_w = (4.1 * (1.0 - 0.56 * t_l) + 0.55 * math.sin(phase + y)) * density

                if half_w < 0.45:
                    continue
                row_cx = cx_fig + (math.sin(phase + y * 0.45) * (0.45 if y > 13 else 0.2))
                x_min = int(math.floor(row_cx - half_w - 1))
                x_max = int(math.ceil(row_cx + half_w + 1))

                for x in range(x_min, x_max + 1):
                    dist = abs(x - row_cx)
                    if dist > half_w:
                        continue
                    # Dissolve edges slightly on f=1 and f=5 for organic mist condensation
                    if f in (1, 5) and dist > half_w - 0.8 and (x + y + f) % 2 == 1:
                        continue
                    if dist > half_w - 0.95:
                        # Material-native pale slate-blue mist contour (never black!)
                        cv.px(x, y, rc("coolwhite", 2) if x < row_cx else rc("tile", 3))
                    elif dist > half_w * 0.48:
                        cv.px(x, y, rc("glass", 5) if (x + y) % 2 == 0 else rc("coolwhite", 4))
                    else:
                        # Luminous silver-white spirit core
                        is_heart = (10 <= y <= 12 and abs(x - row_cx) <= 0.9)
                        if is_heart and f in (2, 3):
                            cv.px(x, y, rc("white", 6))
                        else:
                            cv.px(x, y, rc("coolwhite", 5) if y < 15 else rc("glass", 6))

            # Delicate floating spirit motes beside the condensed phantom (`f=2..5`)
            if f in (2, 3, 4):
                draw_sparkle(cv, 11, 9 - (f - 2), 1, core=rc("glass", 6), arm=rc("glass", 4))
                draw_sparkle(cv, 20, 12 - (f - 2), 1, core=rc("white", 6), arm=rc("coolwhite", 4))

        elif f in (6, 7, 8):
            # Parting upward-curling silver-cyan mist ribbons & rising spirit motes (`y=3..20`)
            prog_d = (f - 5) / 4.0  # 0.25, 0.50, 0.75
            top_y = int(round(4 + prog_d * 4))
            for ribbon_i, x_off in ((-1, -1.8), (1, 1.8)):
                for y in range(top_y, 21):
                    t_r = (20 - y) / max(1.0, 20 - top_y)
                    rx = int(round(15.5 + x_off * (0.6 + t_r) + math.sin(phase + y * 0.55 + ribbon_i) * 1.4))
                    if (y + f) % 4 == 0 and f == 8:
                        continue
                    cv.px(rx, y, rc("coolwhite", 4 if t_r < 0.6 else 3))
                    if f <= 7 and t_r < 0.75:
                        cv.px(rx + ribbon_i, y, rc("glass", 5 if t_r < 0.45 else 4))
            # Rising luminous spirit motes before vanishing
            for m_i, (mx0, my0) in enumerate([(14, 11), (17, 9), (15, 6)]):
                my = my0 - (f - 6) * 2
                mx = mx0 + ((f + m_i) % 2)
                if 2 <= my <= 18 and (f < 8 or m_i < 2):
                    cv.px(mx, my, rc("white", 6) if f == 6 else rc("glass", 5))

        else:
            # Frames 9, 10, 11, 0: Low surface mist curling & gathering over the mirror pool (`y=11..20`)
            gather = {9: 0.25, 10: 0.40, 11: 0.62, 0: 0.85}[f]
            max_h = int(round(3 + gather * 8))
            for dy in range(max_h):
                y = 20 - dy
                t_g = dy / max(1.0, max_h)
                w_g = (4.8 * (1.0 - t_g * 0.65)) * gather
                rcx = 15.5 + math.sin(phase + dy * 0.7) * 1.2
                for x in range(int(math.floor(rcx - w_g)), int(math.ceil(rcx + w_g)) + 1):
                    if abs(x - rcx) > w_g:
                        continue
                    if (x + y + f) % 3 == 0 and t_g > 0.55:
                        continue
                    c_m = rc("coolwhite", 4) if abs(x - rcx) < w_g * 0.45 else rc("glass", 4 if dy < 4 else 3)
                    cv.px(x, y, c_m)
            if f == 0:
                cv.px(15, 11, rc("glass", 5))
                cv.px(16, 12, rc("coolwhite", 4))

        frames.append(cv)

    return frames


# ==============================================================================
# Batch Entry Point & Optional 4x Contact QA Sheet
# ==============================================================================


def _render_qa_sheet(kits: list[tuple[str, list[Canvas], int]], out_path: Path) -> None:
    """Render a 4x NEAREST visual QA contact sheet for local worker verification."""
    scale = 4
    pad = 12
    cols = 3
    cell_w = 64 * scale + pad * 2
    cell_h = 48 * scale + pad * 2
    rows = (len(kits) + cols - 1) // cols
    sheet = Image.new("RGBA", (cols * cell_w, rows * cell_h), (34, 32, 46, 255))
    for idx, (_kit_id, frames, rep_idx) in enumerate(kits):
        col = idx % cols
        row = idx // cols
        im = frames[rep_idx].to_image()
        up = im.resize((im.width * scale, im.height * scale), Image.Resampling.NEAREST)
        ox = col * cell_w + (cell_w - up.width) // 2
        oy = row * cell_h + (cell_h - up.height) // 2
        sheet.alpha_composite(up, (ox, oy))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)


def build_all(qa_path: Path | None = None) -> None:
    """Build and verify all 6 W02 kits against `fable-city.json`."""
    specs: list[tuple[str, list[Canvas], int]] = [
        ("bd-v6-beach-wreckage-junk", build_beach_wreckage_junk(), 0),
        ("bd-v6-split-boulder-target", build_split_boulder_target(), 2),
        ("bd-v6-canyon-axe-cleave", build_canyon_axe_cleave(), 0),
        ("bd-v6-solar-dragon-nest-hoard", build_solar_dragon_nest_hoard(), 2),
        ("bd-v6-ancient-master-tree-grave", build_ancient_master_tree_grave(), 2),
        ("bd-v6-phantom-mirror-mist", build_phantom_mirror_mist(), 2),
    ]
    for kit_id, frames, rep_f in specs:
        save_png_kit(kit_id, frames, rep_frame=rep_f)
    if qa_path is not None:
        _render_qa_sheet(specs, qa_path)


if __name__ == "__main__":
    qa_out: Path | None = None
    if len(sys.argv) >= 3 and sys.argv[1] == "--qa":
        qa_out = Path(sys.argv[2])
    build_all(qa_path=qa_out)
