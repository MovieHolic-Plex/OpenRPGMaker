#!/usr/bin/env python3
"""FM06 fm06_b03 generator — Cider Press, Milk & Butter Cart, Farm Shop Sign & Chicken Coop."""
from __future__ import annotations

import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    foliage_blossom_tuft,
    grounded_shadow,
    new_canvas,
    oak_barrel_34,
    oak_trough_34,
    spoked_wheel_34,
    stone_plinth,
    tex_cluster,
    tex_plank,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_farmstead_cider_press() -> None:
    """w=2, h=3 (32x48): 3/4 heavy oak frame, iron screw-spindle cider press, apple vat & stoneware jug."""
    c = new_canvas(2, 3, PALETTE)
    grounded_shadow(c, 2, 43, 28, 3)

    # Stout 3/4 oak legs under press table
    c.post(4, 34, 44, "wood", w=3, t=4)
    c.post(20, 34, 44, "wood", w=3, t=3)

    # Heavy 3/4 oak juice-collection press bed (5px visible top tray + 5px front)
    c.box3(3, 28, 21, 5, 5, "wood", tt=5, ft=3, seed=201)
    # Juice groove channel & pouring lip projecting right
    c.HL(5, 30, 17, "cha", 5)
    c.box3(22, 30, 4, 2, 2, "wood", tt=5, ft=3, grain=False)

    # Slatted stave cider vat brimming with crushed red orchard apples (rx=6, ry=3, body_h=11)
    oak_barrel_34(
        c,
        13,
        18,
        6,
        3,
        11,
        stave_mat="cedar",
        hoop_mat="steel",
        open_fill="apples",
        seed=203,
    )
    # Heavy oak pressing block resting inside top of stave cage
    c.HL(9, 18, 9, "wood", 5)
    c.HL(10, 19, 7, "wood", 4)

    # Twin upright heavy oak press columns + 3/4 overhead press crossbeam (4px visible top face!)
    c.post(4, 7, 30, "wood", w=3, t=4)
    c.post(20, 7, 30, "wood", w=3, t=3)
    c.box3(2, 6, 23, 4, 4, "cedar", tt=5, ft=3, seed=205)
    # Iron corner bolts on crossbeam
    c.P(4, 11, "steel", 5)
    c.P(21, 11, "steel", 4)

    # Central wrought-iron threaded screw spindle & turn-bar handle
    for py in range(2, 18):
        if 6 <= py <= 9:
            continue
        c.P(13, py, "steel", 5 if py % 2 == 0 else 3)
        c.P(14, py, "steel", 3 if py % 2 == 0 else 2)
    # Iron collar nut on top of beam + T-bar lever with wooden end grips
    c.R(12, 5, 4, 2, "steel", 5)
    c.HL(7, 3, 13, "steel", 5)
    c.R(6, 2, 2, 3, "cha", 6)
    c.R(19, 2, 2, 3, "cha", 5)

    # Golden-amber apple cider pouring from press spout into two-tone 3/4 stoneware jug!
    for py in range(32, 37):
        c.P(24, py, "cha", 6)
        c.P(25, py, "yellow", 4)
    # Plump two-tone 3/4 stoneware cider jug (wide elliptical mouth + cream shoulder + brick belly)
    for dy in range(9):
        py = 36 + dy
        rx = 3 if dy in (0, 1) else (4 if dy < 7 else 3)
        for dx in range(-rx, rx + 1):
            mat = "cream" if dy <= 3 else "brick"
            t = 5 if dx <= 0 else 3
            c.P(24 + dx, py, mat, t)
    c.HL(23, 36, 3, "cha", 4)   # brimming cider inside 3/4 jug mouth
    c.R(28, 38, 2, 4, "cream", 4)  # stoneware ear handle

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-farmstead-cider-press.png")


def draw_milk_butter_cart() -> None:
    """w=3, h=2 (48x32): 3/4 two-wheeled dairy pushcart with steel milk churns, butter barrel & cheese."""
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 4, 27, 40, 3)

    # Back wheel upper rim peeking above back rail for 3/4 depth
    c.HL(24, 9, 6, "steel", 4)
    c.HL(25, 10, 4, "wood", 4)

    # Push handles extending left + resting wooden support leg
    c.tube(2, 10, 14, "wood", t=4, th=2)
    c.tube(3, 10, 11, "wood", t=3, th=2)
    c.post(10, 21, 28, "darkwood", w=2, t=3)
    c.post(38, 21, 27, "darkwood", w=2, t=3)

    # 3/4 wooden dairy pushcart tray bed (6px visible top deck + 5px slatted side wall)
    c.box3(8, 12, 35, 6, 5, "cedar", tt=5, ft=3, seed=211)
    c.HL(9, 19, 33, "wood", 3)

    # 1) Twin gleaming stainless-steel dairy milk churns on left-center of cart bed
    for cx_m, cy_m in ((15, 7), (22, 9)):
        c.cyl3(cx_m, cy_m + 2, 3, 1, 6, "steel", top_t=5, seed=213 + cx_m)
        # Tapered churn neck + wide 3/4 mushroom lid cap
        c.HL(cx_m - 2, cy_m + 1, 5, "steel", 4)
        c.HL(cx_m - 3, cy_m, 7, "steel", 6)
        c.HL(cx_m - 2, cy_m - 1, 5, "white", 6)
        # Side carry handles
        c.P(cx_m - 4, cy_m + 3, "steel", 5)
        c.P(cx_m + 4, cy_m + 3, "steel", 3)

    # 2) Banded oak butter barrel in back-right of cart bed (brass hoops)
    oak_barrel_34(
        c,
        31,
        6,
        5,
        2,
        8,
        stave_mat="wood",
        hoop_mat="cha",
        lid_mat="cedar",
        seed=219,
    )

    # 3) Plump golden farmhouse cheese wheel in front-right (with cut wedge highlight)
    c.cyl3(38, 11, 4, 2, 4, "yellow", top_t=5, seed=223)
    c.R(38, 11, 3, 2, "cream", 6)  # pale interior cheese wedge cut

    # Front-center 3/4 spoked wooden & iron cart wheel (cx=25, cy=23, rx=6, ry=5)
    spoked_wheel_34(c, 25, 23, 6, 5, tire_mat="steel", wood_mat="wood", hub_mat="cha")

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-milk-butter-cart.png")


def draw_farm_shop_sign() -> None:
    """w=2, h=3 (32x48): 3/4 oak timber post, wrought-iron bracket & carved signboard with apple & wheat."""
    c = new_canvas(2, 3, PALETTE)
    grounded_shadow(c, 3, 43, 24, 3)

    # 3/4 river-stone plinth & wildflower base tuft
    stone_plinth(c, 3, 36, 13, 4, 6, mat="stone", seed=231)
    foliage_blossom_tuft(
        c,
        [(16.5, 41.0, 3.2), (19.5, 42.0, 2.6)],
        leaf_mat="foliage",
        flower_mat="yellow",
        flower_alt="pink",
        seed=233,
    )

    # Tall 3/4 ash-oak vertical post (left lit, right shaded, 3/4 pyramid cap)
    c.post(7, 5, 37, "wood", w=4, t=4)
    c.box3(6, 3, 6, 2, 2, "cedar", tt=6, ft=4, grain=False)
    # Diagonal wooden brace supporting top arm
    c.line(11, 15, 16, 9, "cedar", 5)
    c.line(11, 16, 17, 9, "wood", 3)

    # Wrought-iron horizontal scroll bracket arm & hanging chains
    c.tube(11, 29, 7, "steel", t=4, th=2)
    c.P(29, 6, "steel", 5)
    c.P(29, 9, "steel", 4)
    c.P(28, 5, "steel", 5)
    c.VL(16, 9, 4, "steel", 4)
    c.VL(25, 9, 4, "steel", 4)

    # Carved 3/4 hanging wooden signboard (3px visible top thickness + framed cream/cedar face)
    c.box3(13, 13, 16, 3, 17, "wood", tt=5, ft=3, seed=237)
    # Warm cream painted recessed sign panel (x=15..26, y=18..28)
    c.F(15, 18, 12, 11, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "cream", 5, s=239, scale=3))

    # Hand-painted red orchard apple emblem (left-center of board: x=16..21, y=20..26)
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            c.P(18 + dx, 23 + dy, "red", 5 if (dx <= 0 and dy <= 0) else (4 if dx <= 1 else 3))
    c.P(18, 20, "wood", 3)     # apple stem
    c.P(19, 20, "green", 5)    # bright green apple leaf
    c.P(20, 20, "foliage", 4)

    # Golden wheat stalk motif painted on right side of board (x=23..25, y=19..27)
    c.VL(24, 20, 7, "cha", 5)
    for wy in (20, 22, 24):
        c.P(23, wy, "yellow", 5)
        c.P(25, wy + 1, "yellow", 4)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-farm-shop-sign.png")


def draw_chicken_feeder_coop() -> None:
    """w=3, h=2 (48x32): 3/4 pitched-roof wooden hen nesting coop with straw & eggs + grain-feeder trough."""
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 2, 27, 44, 3)

    # Short 3/4 timber coop legs
    c.R(5, 25, 3, 4, "wood", 3)
    c.R(24, 25, 3, 4, "wood", 2)

    # Coop wooden cabin walls (x=4..27, y=13..25)
    c.box3(4, 13, 23, 3, 10, "cedar", tt=5, ft=4, seed=241)
    c.F(5, 16, 21, 9, lambda wx, wy, lx, ly: tex_plank(wx, wy, "cedar", 4, pitch=3, s=243))

    # Broad 3/4 pitched terracotta-shingle coop roof (y=4..14, 9px visible top roof plane!)
    for dy in range(10):
        py = 4 + dy
        inset = max(0, (4 - dy // 2))
        x0, x1 = 2 + inset, 28 - inset
        for px in range(x0, x1 + 1):
            if dy <= 1:
                # Ridge timber cap
                c.P(px, py, "wood", 5 if dy == 0 else 4)
            else:
                shingle = ((px + (dy % 2) * 2) % 4 == 0) or (dy % 3 == 0)
                bt = 5 if px < 17 else 4
                c.P(px, py, "rooftile", max(2, bt - 1 if shingle else bt))
    # Crisp roof front overhang eave shadow
    c.HL(3, 14, 25, "brick", 2)

    # Cozy arched hen nesting doorway (x=10..21, y=17..24) lined with golden straw & 3 farm eggs!
    for py in range(17, 25):
        w_in = 10 if py >= 19 else 8
        ix0 = 15 - w_in // 2
        c.HL(ix0, py, w_in, "darkwood", 1)
    # Golden straw nest cushion spilling over doorway sill
    for py in range(21, 26):
        for px in range(9, 22):
            if py == 25 and px in (9, 21):
                continue
            c.P(px, py, "yellow" if (px + py) % 3 == 0 else "straw", 5 if py <= 23 else 4)
    # Three plump white & cream eggs nestled in golden straw
    for ex, ey, em in ((12, 21, "white"), (15, 22, "cream"), (18, 21, "white")):
        c.R(ex, ey, 2, 2, em, 6)
        c.P(ex + 1, ey + 1, em, 4)

    # Small 3/4 slatted hen ramp leading down from coop threshold (x=12..19, y=25..29)
    c.box3(12, 25, 7, 3, 2, "floorwood", tt=5, ft=3, grain=False)
    c.HL(13, 26, 5, "wood", 3)

    # Right: 3/4 open timber grain-feeder trough brimming with golden corn feed (6px top plane + 6px front)
    oak_trough_34(
        c,
        30,
        16,
        16,
        6,
        6,
        wood_mat="cedar",
        rim_mat="wood",
        fill="grain",
        seed=247,
    )
    # Protective wooden anti-perch spinner bar across top of grain feeder
    c.HL(31, 15, 14, "wood", 5)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-chicken-feeder-coop.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_farmstead_cider_press()
    draw_milk_butter_cart()
    draw_farm_shop_sign()
    draw_chicken_feeder_coop()
    print(f"[fm06_b03] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
