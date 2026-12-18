#!/usr/bin/env python3
"""FM06 fm06_b02 generator — Bread Hearth Oven, Timber Wind-Pump, Handpump Trough & Apiary Beehive."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    flame_cluster_34,
    foliage_blossom_tuft,
    grounded_shadow,
    new_canvas,
    oak_trough_34,
    river_stone_dome_34,
    stone_plinth,
    tex_brick,
    tex_cluster,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_stone_bread_hearth_oven() -> None:
    """w=3, h=3 (48x48): 3/4 domed river-stone & brick bread oven, fire, chimney, peel & firewood."""
    c = new_canvas(3, 3, PALETTE)
    grounded_shadow(c, 3, 42, 42, 3)

    # Lower 3/4 stone hearth plinth (6px visible top apron shelf + 14px masonry front)
    c.box3(4, 23, 33, 6, 15, "stone", tt=5, ft=3, seed=101)
    c.F(5, 29, 31, 13, lambda wx, wy, lx, ly: tex_brick(wx, wy, "stone", 3, course=4, blen=7, s=11))

    # Recessed firewood storage alcove under hearth front (x=11..29, y=32..42)
    c.R(11, 32, 18, 10, "darkwood", 1)
    c.HL(11, 32, 18, "flagstone", 2)
    # Stacked split oak & cedar firewood log ends (3x3 round logs)
    logs = [(13, 39, "cedar"), (17, 39, "wood"), (21, 39, "cedar"), (25, 39, "wood"), (15, 35, "wood"), (19, 35, "cedar"), (23, 35, "wood")]
    for lx, ly, lm in logs:
        c.R(lx, ly, 3, 3, lm, 4)
        c.P(lx + 1, ly + 1, "cha", 6)
        c.P(lx + 2, ly + 2, lm, 2)

    # Broad 3/4 river-stone dome resting atop stone deck (cx=20, base_y=24, rx=15, ry_top=3, dome_h=13)
    river_stone_dome_34(c, 20, 24, 15, 3, 13, mat="stone", seed=107)

    # Cast-iron chimney pipe rising from back-top of stone dome with 3/4 elliptical cap
    c.cyl3(20, 4, 3, 1, 8, "steel", top_t=5, seed=109)
    c.HL(16, 2, 9, "steel", 5)
    c.HL(18, 1, 5, "steel", 6)

    # Terracotta red-brick arch framing oven mouth (x=12..28, y=16..26)
    for dy in range(11):
        py = 16 + dy
        outer_w = 16 if dy >= 3 else (14 if dy == 2 else (12 if dy == 1 else 8))
        ox0 = 20 - outer_w // 2
        for dx in range(outer_w):
            px = ox0 + dx
            in_arch = dy >= 3 and 3 <= dx <= outer_w - 4
            if in_arch:
                c.P(px, py, "darkwood", 1)
            else:
                bt = 5 if (dx < outer_w // 2 and dy < 5) else (4 if dx < outer_w - 3 else 2)
                if (dx + dy) % 3 == 0:
                    bt = max(2, bt - 1)
                c.P(px, py, "brick", bt)

    # Glowing hearth coals, roaring wood fire & crusty golden boule loaf inside oven mouth
    c.HL(15, 25, 10, "red", 3)
    flame_cluster_34(c, 18, 25, 4, 6, seed=113)
    # Golden-brown country bread boule baking on right hearth stone (x=21..25, y=23..26)
    c.R(22, 24, 4, 3, "cha", 6)
    c.HL(22, 23, 3, "yellow", 5)
    # Freshly baked warm loaf resting on front stone apron shelf (x=7..11, y=24..27)
    c.R(7, 25, 5, 3, "cha", 5)
    c.HL(8, 24, 3, "yellow", 5)

    # Long-handled wooden baker's peel leaning in 3/4 on right side of oven (x=37..44, y=12..43)
    c.post(40, 12, 33, "cedar", w=2, t=4)
    # Broad 3/4 angled wooden peel paddle at bottom (x=37..44, y=32..42)
    c.box3(37, 32, 7, 4, 7, "floorwood", tt=5, ft=3, grain=False)
    c.HL(38, 34, 5, "cedar", 5)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-stone-bread-hearth-oven.png")


def draw_timber_wind_pump() -> None:
    """w=2, h=4 (32x64): 3/4 tapered 4-legged ash-timber derrick crowned with white-and-red windmill wheel."""
    c = new_canvas(2, 4, PALETTE)
    grounded_shadow(c, 3, 59, 26, 3)

    # 3/4 stone & timber wellhead base platform (5px visible top plank deck + 6px stone base)
    stone_plinth(c, 4, 50, 24, 5, 6, mat="stone", seed=121)
    c.F(6, 50, 20, 4, lambda wx, wy, lx, ly: ("cedar", 5 if ly < 3 else 6))
    # Iron wellhead pump collar in center of deck
    c.cyl3(16, 48, 3, 1, 4, "steel", top_t=5, seed=123)

    # Back 2 derrick legs (darker wood for 3/4 depth) + vertical steel pump rod down center
    c.line(10, 50, 13, 23, "wood", 3)
    c.line(22, 50, 19, 23, "wood", 2)
    c.VL(16, 20, 29, "steel", 4)

    # Horizontal girts & X-diagonal ash-timber cross-bracing across 3 tiers
    for gy, x_l, x_r in ((44, 8, 24), (35, 10, 22), (27, 12, 20)):
        c.tube(x_l, x_r + 1, gy, "cedar", t=4, th=2)
    c.line(8, 49, 21, 36, "wood", 4)
    c.line(23, 49, 10, 36, "wood", 3)
    c.line(10, 35, 20, 27, "wood", 4)
    c.line(21, 35, 12, 27, "wood", 3)

    # Front 2 tapered ash-oak derrick legs (2px thick, lit left / shaded right)
    for k in range(29):
        py = 23 + k
        lx = int(round(12 - k * 5.0 / 28.0))
        rx = int(round(19 + k * 5.0 / 28.0))
        c.P(lx, py, "cedar", 5)
        c.P(lx + 1, py, "cedar", 4)
        c.P(rx, py, "cedar", 4)
        c.P(rx + 1, py, "wood", 3)

    # 3/4 upper timber maintenance platform beneath rotor head (3px visible top plane)
    c.box3(9, 21, 14, 3, 2, "cedar", tt=5, ft=3, grain=False)

    # Projecting white-and-red directional tail vane extending back-right (x=21..30, y=10..17)
    for dy in range(7):
        py = 10 + dy
        x0 = 21 + (dy // 3)
        for px in range(x0, 30):
            is_stripe = px in (26, 27)
            c.P(px, py, "red" if is_stripe else "white", 4 if is_stripe else (5 if dy < 4 else 4))
    c.HL(17, 14, 6, "steel", 4)

    # Multi-bladed circular white-and-red windmill vane wheel (cx=14, cy=13, r=10.5)
    cx, cy = 14, 13
    # Outer steel tension ring
    for r_dy in range(-8, 9):
        for r_dx in range(-8, 9):
            r = math.hypot(r_dx * 1.04, r_dy)
            if 6.0 <= r <= 7.3:
                c.P(cx + r_dx, cy + r_dy, "steel", 5 if r_dy < 0 else 3)

    # 8 crisp angled white-painted turbine blades with bright farm-red tips
    angles = [i * (math.pi / 4.0) + 0.24 for i in range(8)]
    for ang in angles:
        ca, sa = math.cos(ang), math.sin(ang)
        pa, qa = -sa, ca
        for step_i in range(5, 22):
            step = step_i * 0.5
            bx = cx + ca * step * 0.96
            by = cy + sa * step
            is_tip = step >= 8.5
            lit_blade = (by < cy + 1) and (bx < cx + 3)
            b_mat = "red" if is_tip else ("white" if lit_blade else "coolwhite")
            b_tone = (5 if lit_blade else 4) if is_tip else (6 if lit_blade else 4)
            half_w = 1.1 if step >= 5.0 else 0.7
            for w_off in (-half_w, -0.4, 0.0, 0.4, half_w):
                px = int(round(bx + pa * w_off))
                py = int(round(by + qa * w_off))
                c.P(px, py, b_mat, b_tone)

    # Central cast-iron & brass rotor hub
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if dx * dx + dy * dy <= 5:
                c.P(cx + dx, cy + dy, "cha" if (dx <= 0 and dy <= 0) else "steel", 6 if dx <= 0 else 3)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-timber-wind-pump.png")


def draw_handpump_water_trough() -> None:
    """w=3, h=2 (48x32): 3/4 cast-iron lever hand-pump on timber stand pouring water into oak trough."""
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 2, 27, 44, 3)

    # Left: 3/4 raised ash-timber & river-stone pump stand (5px visible top deck + 7px front)
    stone_plinth(c, 3, 16, 12, 5, 7, mat="stone", seed=131)
    c.box3(3, 15, 12, 4, 2, "cedar", tt=5, ft=3, grain=False)

    # Cast-iron vintage pitcher hand-pump (painted deep emerald/steel iron)
    c.cyl3(9, 12, 3, 1, 5, "steel", top_t=5, seed=133)
    c.cyl3(9, 7, 4, 2, 5, "midori", top_t=5, seed=135)
    c.P(9, 5, "steel", 6)
    # Curved cast-iron pump lever handle extending left (x=2..8, y=5..14)
    c.line(8, 6, 3, 9, "steel", 5)
    c.line(3, 9, 2, 13, "steel", 4)
    c.P(2, 14, "cha", 6)
    # Spout projecting right over water trough
    c.tube(12, 18, 10, "midori", t=4, th=2)
    c.P(17, 12, "steel", 3)

    # Right: Brimming 3/4 banded oak farm water trough (7px visible top water/rim plane + 8px front!)
    oak_trough_34(
        c,
        15,
        13,
        30,
        7,
        8,
        wood_mat="wood",
        rim_mat="cedar",
        fill="water",
        seed=137,
    )

    # Cascading sparkling blue spring water arc + white splash ripples into trough!
    for py in range(12, 18):
        c.P(17, py, "blue", 5 if py % 2 == 0 else 4)
        c.P(18, py, "teal", 5 if py % 2 == 1 else 4)
    for ox, oy, m, t in ((-1, 0, "coolwhite", 5), (0, 0, "white", 6), (1, 0, "coolwhite", 5), (2, 0, "teal", 5), (0, 1, "teal", 5)):
        c.P(18 + ox, 17 + oy, m, t)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-handpump-water-trough.png")


def draw_golden_apiary_beehive() -> None:
    """w=2, h=2 (32x32): 3/4 stacked golden-ochre Langstroth beehive, gable lid, honey entrance & clover."""
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 4, 27, 24, 3)

    # Lush meadow clover cushions & blossoms around hive stand base
    foliage_blossom_tuft(
        c,
        [(5.5, 24.5, 3.6), (26.5, 24.5, 3.6)],
        leaf_mat="foliage",
        flower_mat="pink",
        flower_alt="white",
        seed=141,
    )

    # 3/4 timber hive stand legs & sloped landing board
    c.R(7, 25, 3, 4, "wood", 3)
    c.R(22, 25, 3, 4, "wood", 2)
    c.box3(6, 22, 20, 3, 3, "cedar", tt=5, ft=3, grain=False)

    # Lower brood box & upper honey super in warm golden-ochre painted wood (cha + yellow)
    c.box3(7, 15, 18, 3, 7, "cha", tt=6, ft=5, seed=143)
    c.box3(7, 10, 18, 2, 6, "yellow", tt=5, ft=4, seed=145)
    # Recessed hand-grip slots on front of both boxes + box seam shadow
    c.HL(7, 16, 18, "cha", 3)
    c.HL(13, 13, 6, "cha", 3)
    c.HL(13, 19, 6, "cha", 3)

    # Dark bee entrance slot & glistening golden honey drips on landing board
    c.HL(11, 22, 10, "darkwood", 1)
    for hx, hy, ht in ((12, 23, 5), (13, 23, 4), (18, 23, 5), (18, 24, 4), (19, 23, 5)):
        c.P(hx, hy, "yellow", ht)

    # 3/4 overhanging pitched gable hive roof (6px visible lit top slope + front gable eaves)
    for dy in range(6):
        py = 4 + dy
        inset = max(0, 2 - dy // 2)
        x0, x1 = 5 + inset, 26 - inset
        for px in range(x0, x1 + 1):
            if dy == 0:
                c.P(px, py, "white", 6)
            elif dy == 5:
                c.P(px, py, "white", 6 if px < 18 else 5)
            else:
                _, t = tex_cluster(px, py, "cream", 6 if px < 17 else 4, s=149, scale=2)
                c.P(px, py, "cream", max(3, min(6, t)))
    # Front roof overhang eave lip
    c.HL(5, 10, 22, "coolwhite", 3)

    # Two tiny 2px golden-and-dark honeybees hovering near landing board & gable
    c.P(4, 15, "yellow", 5)
    c.P(5, 15, "darkwood", 2)
    c.P(27, 12, "yellow", 5)
    c.P(28, 12, "darkwood", 2)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-golden-apiary-beehive.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_stone_bread_hearth_oven()
    draw_timber_wind_pump()
    draw_handpump_water_trough()
    draw_golden_apiary_beehive()
    print(f"[fm06_b02] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
