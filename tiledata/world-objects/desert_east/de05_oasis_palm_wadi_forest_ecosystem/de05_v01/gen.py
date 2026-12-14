#!/usr/bin/env python3
"""de05_v01 generator: 12 non-mirrored sibling variants (-v2, -v3) of DE05 b01..b02.

Items (fable-city.json):
  1-2.  de-w05-tree-royal-date-palm-v2 / -v3      (64x64, 4x4)
  3-4.  de-w05-tree-desert-acacia-v2 / -v3        (64x64, 4x4)
  5-6.  de-w05-tree-pomegranate-ripe-v2 / -v3     (48x64, 3x4)
  7-8.  de-w05-tree-saguaro-giant-v2 / -v3        (32x64, 2x4)
  9-10. de-w05-bush-prickly-pear-v2 / -v3         (32x32, 2x2)
  11-12.de-w05-bush-bougainvillea-bloom-v2 / -v3  (32x32, 2x2)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.dont_write_bytecode = True

import numpy as np
from PIL import Image

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = REPO_ROOT / "tiledata/world-objects/desert_east/de05_oasis_palm_wadi_forest_ecosystem"
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402
from de05_b01.gen import (  # noqa: E402
    cleanup_confetti_and_selout,
    draw_date_bunch,
    draw_date_palm_crown,
    draw_date_palm_trunk,
    draw_palm_frond,
    draw_pomegranate_fruit,
    draw_sandstone_outcrop,
    paint_rows,
    sculpt_tuft_lobe,
    stamp_pad,
    thick_limb,
)
from de05_b02.gen import (  # noqa: E402
    draw_cactus_crown_flowers,
    draw_opuntia_pad,
    draw_prickly_tuna,
    draw_saguaro_column,
    draw_sandstone_boulder,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


# ── 1-2. Royal Date Palm Sibling Variants (64x64) ─────────────────────────────


def build_royal_date_palm_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Left-rooted trunk curving right-then-left into high wind-fanned crown + 3 date bunches."""
    c = MaterialCanvas(64, 64, ramps)

    # Asymmetric mossy sandstone slab on left + sandy turf on right (occupies rx=0..3, ry=3)
    draw_sandstone_outcrop(c, 11, 51, 24, 4, 5, top_mat="cream", front_mat="rooftile", shd_mat="soil", seed=1501)
    draw_sandstone_outcrop(c, 33, 53, 18, 3, 4, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=1502)
    stamp_pad(c, 8, 54, 7, 4, "moss", 4)
    stamp_pad(c, 47, 54, 8, 4, "foliage", 3)

    # Distinct reverse-S curve compared to base: starts x=26 -> bows right to x=35 -> rises to hub (30, 17)
    draw_date_palm_trunk(
        c,
        [
            (27.0, 54.0, 3.9),
            (33.5, 45.0, 3.3),
            (35.0, 35.0, 2.8),
            (32.5, 25.5, 2.4),
            (30.0, 17.0, 2.2),
        ],
        ring_period=3,
        ring_phase=1,
        cast_shadow_y_max=22,
    )
    paint_rows(c, 27, 54, [(-5, 0, 10, "cedar", 4), (-6, 1, 12, "wood", 3), (-5, 2, 10, "wood", 2)])

    draw_date_palm_crown(c, 30, 17, scale=1.15, lean_x=2, dates=[(-6, 8), (1, 7), (6, 8)])
    # Lower lateral fronds reaching ry=2 in rx=0 and rx=3
    draw_palm_frond(c, 28, 19, 8, 35, arch_lift=3.2, width_mid=3.3, droop_pinnae=3, lit_bias=1)
    draw_palm_frond(c, 32, 19, 56, 36, arch_lift=3.0, width_mid=3.2, droop_pinnae=4, lit_bias=-1)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(10, 59, 43, h=2, mat="ink", t=0)
    return c


def build_royal_date_palm_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Regal oasis palm with sun-dried golden-straw lower frond skirt + lush emerald apex."""
    c = MaterialCanvas(64, 64, ramps)

    draw_sandstone_outcrop(c, 15, 51, 35, 4, 5, top_mat="straw", front_mat="rooftile", shd_mat="soil", seed=1521)
    stamp_pad(c, 9, 53, 8, 4, "foliage", 4)
    stamp_pad(c, 47, 53, 8, 4, "moss", 4)
    stamp_pad(c, 34, 50, 8, 3, "foliage", 4)

    # Tall right-rooted trunk sweeping smoothly upward-left to hub (29, 17)
    draw_date_palm_trunk(
        c,
        [
            (35.0, 54.0, 3.8),
            (34.5, 44.0, 3.2),
            (32.5, 34.0, 2.8),
            (30.5, 25.0, 2.4),
            (29.5, 17.5, 2.2),
        ],
        ring_period=3,
        ring_phase=2,
        cast_shadow_y_max=24,
    )

    # Sun-dried golden-straw older lower frond skirt drooping into ry=2 across rx=0..3!
    draw_palm_frond(c, 28, 21, 9, 36, arch_lift=2.2, width_mid=3.0, droop_pinnae=3, lit_bias=0, dry_mat="straw")
    draw_palm_frond(c, 31, 21, 54, 37, arch_lift=2.2, width_mid=3.0, droop_pinnae=3, lit_bias=-1, dry_mat="straw")
    draw_palm_frond(c, 29, 22, 22, 34, arch_lift=1.6, width_mid=2.8, droop_pinnae=2, lit_bias=0, dry_mat="moss")

    # Lush emerald upper crown + sweeping upper-right frond reaching (3,0) + twin heavy ripe date bunches
    draw_date_palm_crown(c, 31, 17, scale=1.16, lean_x=0, dates=[(-5, 9), (5, 9)])
    draw_palm_frond(c, 32, 16, 53, 10, arch_lift=3.2, width_mid=3.2, droop_pinnae=2, lit_bias=0)
    draw_date_bunch(c, 31, 19, 0, drop=6)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(11, 59, 42, h=2, mat="ink", t=0)
    return c


# ── 3-4. Desert Acacia Sibling Variants (64x64, empty ry=2 rx=0 & rx=3) ───────


def build_desert_acacia_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin-table asymmetric savanna acacia (tall left table + lower right shelf)."""
    c = MaterialCanvas(64, 64, ramps)

    # Wide root base across rx=0..3 in ry=3 (y=51..59)
    draw_sandstone_outcrop(c, 13, 52, 38, 4, 4, top_mat="cream", front_mat="rooftile", shd_mat="soil", seed=1701)
    stamp_pad(c, 9, 53, 8, 4, "moss", 4)
    stamp_pad(c, 47, 53, 8, 4, "straw", 4)

    # Wide Y-forked darkwood trunk (stays strictly within x=18..45 during y=32..47 so rx=0 & rx=3 stay clear!)
    thick_limb(c, [(28, 40, 5), (21, 31, 4), (12, 22, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(35, 41, 5), (43, 33, 4), (52, 26, 3)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(29, 38, 5), (24, 23, 4), (20, 14, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)
    thick_limb(c, [(30, 38, 7), (29, 47, 7), (27, 55, 8)], "wood", "darkwood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(32, 46, 5), (39, 55, 5)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=0)

    # Lower cantilevered right savanna shelf (y=19..29, stays <= 30 in rx=3!)
    sculpt_tuft_lobe(c, 49, 24, 11, 4, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1711)
    sculpt_tuft_lobe(c, 39, 22, 10, 4, main_mat="foliage", sec_mat="moss", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=1712)

    # Mid-left spreading savanna wing (y=16..27, stays <= 29 in rx=0!)
    sculpt_tuft_lobe(c, 14, 21, 11, 4, main_mat="moss", sec_mat="foliage", accent_mat="straw", top_t=5, mid_t=4, shd_t=1, seed=1713)
    sculpt_tuft_lobe(c, 28, 17, 12, 5, main_mat="foliage", sec_mat="moss", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=1714)

    # High broad left-center golden savanna table (y=5..15, spans into rx=0..3 at ry=0!)
    sculpt_tuft_lobe(c, 18, 10, 12, 4, main_mat="moss", sec_mat="straw", accent_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=1715)
    sculpt_tuft_lobe(c, 34, 10, 12, 4, main_mat="moss", sec_mat="foliage", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=1716)
    sculpt_tuft_lobe(c, 48, 12, 9, 4, main_mat="foliage", sec_mat="moss", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=1717)
    stamp_pad(c, 13, 7, 10, 2, "yellow", 4)
    stamp_pad(c, 26, 7, 10, 2, "straw", 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(12, 58, 40, h=2, mat="ink", t=0)
    return c


def build_desert_acacia_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Wind-swept leaning savanna acacia with 3 cascading golden-olive plates."""
    c = MaterialCanvas(64, 64, ramps)

    # Red-ochre sandstone root outcrop + savanna grass across rx=0..3 in ry=3
    draw_sandstone_outcrop(c, 14, 51, 36, 4, 5, top_mat="straw", front_mat="brick", shd_mat="soil", seed=1731)
    stamp_pad(c, 9, 53, 8, 4, "straw", 5)
    stamp_pad(c, 47, 53, 8, 4, "foliage", 3)

    # Leaning wind-sculpted trunk (x=21..43 during y=32..47 so rx=0 & rx=3 remain open air!)
    thick_limb(c, [(27, 42, 5), (20, 32, 4), (12, 24, 3)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(34, 38, 5), (43, 30, 4), (52, 22, 3)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(25, 55, 8), (28, 45, 7), (33, 35, 6), (37, 21, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(29, 49, 4), (38, 55, 5)], "wood", "darkwood", "darkwood", lit_t=3, mid_t=2, shd_t=1)

    # 3 Cascading flat-topped savanna plates (low left -> mid center -> high right-center!)
    sculpt_tuft_lobe(c, 14, 24, 11, 4, main_mat="foliage", sec_mat="moss", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=1741)
    sculpt_tuft_lobe(c, 29, 20, 12, 5, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1742)
    sculpt_tuft_lobe(c, 49, 20, 11, 4, main_mat="foliage", sec_mat="moss", accent_mat="straw", top_t=5, mid_t=3, shd_t=1, seed=1743)

    sculpt_tuft_lobe(c, 18, 13, 11, 4, main_mat="moss", sec_mat="foliage", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=1744)
    sculpt_tuft_lobe(c, 35, 13, 13, 4, main_mat="moss", sec_mat="straw", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=1745)
    sculpt_tuft_lobe(c, 46, 10, 11, 4, main_mat="moss", sec_mat="foliage", accent_mat="yellow", top_t=5, mid_t=4, shd_t=1, seed=1746)
    sculpt_tuft_lobe(c, 28, 8, 11, 4, main_mat="moss", sec_mat="straw", accent_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=1747)
    stamp_pad(c, 22, 6, 9, 2, "yellow", 5)
    stamp_pad(c, 37, 7, 9, 2, "straw", 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(13, 58, 38, h=2, mat="ink", t=0)
    return c


# ── 5-6. Ripe Pomegranate Sibling Variants (48x64) ────────────────────────────


def build_pomegranate_ripe_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Twin-forked orchard pomegranate with split sky notch & split ruby fruit on stone."""
    c = MaterialCanvas(48, 64, ramps)

    sculpt_tuft_lobe(c, 11, 27, 8, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=1801)
    sculpt_tuft_lobe(c, 37, 27, 8, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=1802)

    draw_sandstone_outcrop(c, 8, 51, 32, 4, 4, top_mat="cream", front_mat="rooftile", shd_mat="soil", seed=1803)
    stamp_pad(c, 5, 54, 7, 3, "foliage", 4)
    stamp_pad(c, 36, 54, 7, 3, "moss", 3)

    # Low V-forked twin orchard trunks diverging left & right
    thick_limb(c, [(23, 47, 5), (17, 37, 5), (12, 27, 4)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(25, 47, 5), (31, 37, 5), (36, 28, 4)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1)
    thick_limb(c, [(24, 45, 7), (24, 55, 8)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)

    # Twin billowing orchard sub-crowns with central upper notch
    sculpt_tuft_lobe(c, 10, 23, 8, 6, main_mat="foliage", sec_mat="green", accent_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=1811)
    sculpt_tuft_lobe(c, 38, 24, 8, 6, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=1812)
    sculpt_tuft_lobe(c, 24, 24, 9, 5, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1813)

    sculpt_tuft_lobe(c, 13, 13, 9, 6, main_mat="foliage", sec_mat="moss", top_t=6, mid_t=4, shd_t=1, seed=1814)
    sculpt_tuft_lobe(c, 35, 14, 9, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1815)
    sculpt_tuft_lobe(c, 23, 15, 7, 5, main_mat="moss", sec_mat="foliage", top_t=6, mid_t=4, shd_t=2, seed=1816)

    for fx, fy, rt in (
        (6, 23, 5),
        (14, 17, 5),
        (11, 10, 5),
        (21, 21, 5),
        (28, 25, 4),
        (33, 16, 5),
        (39, 23, 4),
        (30, 51, 4),
    ):
        draw_pomegranate_fruit(c, fx, fy, ripe_t=rt)

    cleanup_confetti_and_selout(c, foliage_mats={"foliage", "green", "moss"})
    c.foot_shadow(8, 58, 32, h=2, mat="ink", t=0)
    return c


def build_pomegranate_ripe_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Winding S-trunk oasis pomegranate with low side fruiting bough & sun-gold upper crest."""
    c = MaterialCanvas(48, 64, ramps)

    sculpt_tuft_lobe(c, 14, 26, 8, 6, main_mat="green", sec_mat="foliage", top_t=3, mid_t=2, shd_t=0, seed=1831)
    sculpt_tuft_lobe(c, 35, 29, 8, 5, main_mat="green", sec_mat="foliage", top_t=3, mid_t=1, shd_t=0, seed=1832)

    draw_sandstone_outcrop(c, 9, 52, 29, 3, 4, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=1833)
    stamp_pad(c, 6, 53, 7, 4, "moss", 4)
    stamp_pad(c, 35, 53, 7, 4, "foliage", 3)

    # S-curving main trunk + low sweeping right-side fruiting limb in ry=2!
    thick_limb(c, [(26, 43, 4), (35, 38, 3), (40, 35, 3)], "wood", "wood", "darkwood", lit_t=4, mid_t=2, shd_t=1, horiz=True)
    thick_limb(c, [(21, 39, 4), (11, 31, 3)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1, horiz=True)
    thick_limb(c, [(20, 55, 7), (25, 45, 6), (22, 34, 5)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)

    # Low right side-bough leaf tuft + main tall dome crown
    sculpt_tuft_lobe(c, 38, 33, 7, 4, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=1840)
    sculpt_tuft_lobe(c, 10, 26, 8, 5, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=3, shd_t=1, seed=1841)
    sculpt_tuft_lobe(c, 25, 26, 10, 6, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1842)
    sculpt_tuft_lobe(c, 36, 22, 8, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=1843)

    sculpt_tuft_lobe(c, 15, 16, 9, 6, main_mat="foliage", sec_mat="moss", accent_mat="straw", top_t=6, mid_t=4, shd_t=1, seed=1844)
    sculpt_tuft_lobe(c, 31, 15, 9, 5, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=1845)
    sculpt_tuft_lobe(c, 23, 8, 10, 5, main_mat="moss", sec_mat="foliage", accent_mat="yellow", top_t=5, mid_t=4, shd_t=2, seed=1846)

    for fx, fy, rt in (
        (38, 34, 4),
        (8, 26, 5),
        (18, 23, 5),
        (28, 25, 4),
        (13, 14, 5),
        (24, 15, 5),
        (34, 19, 4),
        (20, 8, 5),
    ):
        draw_pomegranate_fruit(c, fx, fy, ripe_t=rt)

    cleanup_confetti_and_selout(c, foliage_mats={"foliage", "green", "moss"})
    c.foot_shadow(9, 58, 29, h=2, mat="ink", t=0)
    return c


# ── 7-8. Giant Saguaro Sibling Variants (32x64) ───────────────────────────────


def build_saguaro_giant_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Three-armed patriarch saguaro (high left arm, low right arm, mid-left budding nub)."""
    c = MaterialCanvas(32, 64, ramps)

    draw_sandstone_boulder(c, 4, 53, 24, 3, 4, top_mat="cream", front_mat="rooftile", shd_mat="soil", seed=1901)
    stamp_pad(c, 3, 55, 5, 3, "straw", 4)
    stamp_pad(c, 24, 55, 5, 3, "moss", 4)

    # High left upturned arm (reversed relative to base! elbow y=27..31, column x=3..9, y=12..30)
    for py in range(27, 32):
        for px in range(5, 14):
            c.P(px, py, "foliage" if py <= 28 else "green", 5 if py == 27 else (4 if py <= 29 else 2))
    draw_saguaro_column(c, 6, 12, 30, 3, is_right_arm=False)
    draw_cactus_crown_flowers(c, 6, 12)

    # Lower right upturned arm (elbow y=37..41, column x=23..29, y=23..40)
    for py in range(37, 42):
        for px in range(19, 27):
            c.P(px, py, "green" if py <= 39 else "teal", 4 if py == 37 else (3 if py <= 39 else 1))
    draw_saguaro_column(c, 26, 23, 40, 3, is_right_arm=True)
    draw_cactus_crown_flowers(c, 26, 23)

    # Stout mid-left budding 3rd saguaro arm nub at y=39..46!
    draw_saguaro_column(c, 8, 39, 45, 2, is_right_arm=False)
    c.R(10, 42, 3, 4, "green", 3)

    # Main central fluted saguaro trunk (cx=16 -> spans x=12..20 across rx=0 and rx=1!)
    draw_saguaro_column(c, 16, 5, 55, 4, is_right_arm=False)
    draw_cactus_crown_flowers(c, 16, 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 58, 22, h=2, mat="ink", t=0)
    return c


def build_saguaro_giant_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Desert saguaro with owl-nest bark callus hollow, low left J-arm & tall twin-bloom crown."""
    c = MaterialCanvas(32, 64, ramps)

    # Red-brick desert sandstone boulder base
    draw_sandstone_boulder(c, 4, 52, 24, 4, 4, top_mat="straw", front_mat="brick", shd_mat="soil", seed=1921)
    stamp_pad(c, 22, 50, 6, 3, "teal", 4)

    # Sweeping low left J-arm (elbow y=40..44, column x=3..9, y=25..43)
    for py in range(40, 45):
        for px in range(5, 13):
            c.P(px, py, "foliage" if py <= 41 else "green", 5 if py == 40 else (3 if py <= 42 else 2))
    draw_saguaro_column(c, 6, 25, 43, 3, is_right_arm=False)
    draw_cactus_crown_flowers(c, 6, 25)

    # High right vertical arm (elbow y=25..29, column x=22..28, y=10..28)
    for py in range(25, 30):
        for px in range(18, 26):
            c.P(px, py, "green" if py <= 27 else "teal", 4 if py == 25 else (3 if py <= 27 else 1))
    draw_saguaro_column(c, 25, 10, 28, 3, is_right_arm=True)
    draw_cactus_crown_flowers(c, 25, 10)

    # Central saguaro column (cx=15, y=6..54) + healed desert owl-nest hollow at y=22..27!
    draw_saguaro_column(c, 15, 6, 54, 4, is_right_arm=False)
    draw_cactus_crown_flowers(c, 15, 6)
    # Woody callused nest cavity (distinct storytelling landmark!)
    c.R(13, 22, 4, 5, "straw", 3)
    c.R(14, 23, 2, 3, "darkwood", 1)
    c.HL(13, 26, 4, "wood", 3)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 58, 22, h=2, mat="ink", t=0)
    return c


# ── 9-10. Prickly Pear Bush Sibling Variants (32x32) ──────────────────────────


def build_prickly_pear_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Asymmetric double-mound prickly pear (taller left stack + low right fan + yellow blooms)."""
    c = MaterialCanvas(32, 32, ramps)

    draw_sandstone_boulder(c, 4, 23, 24, 2, 4, top_mat="cream", front_mat="rooftile", shd_mat="soil", seed=2001)

    draw_opuntia_pad(c, 10, 12, 4, 5, tilt=-0.18, shade_bias=0, seed=2011)
    draw_opuntia_pad(c, 18, 14, 4, 4, tilt=0.15, shade_bias=-1, seed=2012)
    draw_opuntia_pad(c, 9, 20, 5, 4, tilt=-0.22, shade_bias=0, seed=2013)
    draw_opuntia_pad(c, 17, 20, 4, 4, tilt=0.05, shade_bias=0, seed=2014)
    draw_opuntia_pad(c, 24, 19, 4, 4, tilt=0.30, shade_bias=-1, seed=2015)
    draw_opuntia_pad(c, 12, 8, 4, 3, tilt=-0.10, shade_bias=1, seed=2016)

    draw_prickly_tuna(c, 8, 3, bloom=True)
    draw_prickly_tuna(c, 13, 4, bloom=False)
    draw_prickly_tuna(c, 5, 10, bloom=False)
    draw_prickly_tuna(c, 18, 8, bloom=True)
    draw_prickly_tuna(c, 23, 12, bloom=False)
    draw_prickly_tuna(c, 26, 14, bloom=True)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 28, 10, h=2, mat="ink", t=0)
    c.foot_shadow(17, 28, 10, h=2, mat="ink", t=0)
    return c


def build_prickly_pear_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Sandstone-anchored prickly pear fanning upward-right with abundant ruby tunas."""
    c = MaterialCanvas(32, 32, ramps)

    # Prominent red-ochre sandstone slab on front-left + low sandy rim on right
    draw_sandstone_boulder(c, 4, 19, 12, 3, 6, top_mat="straw", front_mat="brick", shd_mat="soil", seed=2031)
    draw_sandstone_boulder(c, 14, 23, 14, 2, 4, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=2032)

    draw_opuntia_pad(c, 13, 13, 4, 5, tilt=-0.12, shade_bias=0, seed=2041)
    draw_opuntia_pad(c, 21, 11, 4, 5, tilt=0.22, shade_bias=0, seed=2042)
    draw_opuntia_pad(c, 8, 15, 4, 4, tilt=-0.30, shade_bias=1, seed=2043)
    draw_opuntia_pad(c, 17, 19, 5, 5, tilt=0.10, shade_bias=0, seed=2044)
    draw_opuntia_pad(c, 24, 19, 4, 4, tilt=0.28, shade_bias=-1, seed=2045)

    draw_prickly_tuna(c, 5, 9, bloom=False)
    draw_prickly_tuna(c, 11, 6, bloom=False)
    draw_prickly_tuna(c, 18, 4, bloom=True)
    draw_prickly_tuna(c, 22, 5, bloom=False)
    draw_prickly_tuna(c, 25, 11, bloom=False)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 28, 10, h=2, mat="ink", t=0)
    c.foot_shadow(17, 28, 10, h=2, mat="ink", t=0)
    return c


# ── 11-12. Bougainvillea Bloom Bush Sibling Variants (32x32) ──────────────────


def build_bougainvillea_bloom_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant B (-v2): Asymmetric bougainvillea spilling over a front-left carved sandstone block."""
    c = MaterialCanvas(32, 32, ramps)

    # Carved oasis garden sandstone block at front-left + woody stems on right
    draw_sandstone_boulder(c, 4, 19, 11, 3, 6, top_mat="cream", front_mat="rooftile", shd_mat="soil", seed=2101)
    draw_sandstone_boulder(c, 14, 24, 13, 2, 3, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=2102)
    thick_limb(c, [(19, 24, 3), (21, 16, 2)], "cedar", "wood", "darkwood", lit_t=4, mid_t=3, shd_t=1)

    # Emerald foliage mounds
    sculpt_tuft_lobe(c, 11, 15, 6, 4, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=2111)
    sculpt_tuft_lobe(c, 21, 19, 7, 5, main_mat="foliage", sec_mat="green", top_t=4, mid_t=3, shd_t=1, seed=2112)
    sculpt_tuft_lobe(c, 19, 12, 7, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=2113)

    # Tall upper-right magenta spire spilling down toward the left stone!
    sculpt_tuft_lobe(c, 20, 8, 7, 4, main_mat="pink", sec_mat="red", accent_mat="kinari", top_t=5, mid_t=4, shd_t=2, seed=2121)
    sculpt_tuft_lobe(c, 12, 11, 6, 4, main_mat="pink", sec_mat="red", top_t=5, mid_t=4, shd_t=2, seed=2122)
    sculpt_tuft_lobe(c, 22, 16, 6, 4, main_mat="red", sec_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=2123)
    sculpt_tuft_lobe(c, 15, 19, 5, 4, main_mat="pink", sec_mat="maple", top_t=4, mid_t=3, shd_t=1, seed=2124)

    c.HL(18, 7, 2, "yellow", 5)
    c.HL(11, 10, 2, "yellow", 5)
    c.HL(21, 15, 2, "kinari", 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 28, 10, h=2, mat="ink", t=0)
    c.foot_shadow(17, 28, 10, h=2, mat="ink", t=0)
    return c


def build_bougainvillea_bloom_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Variant C (-v3): Twin-dome oasis bougainvillea with upper-left magenta crown & coral-red cascade."""
    c = MaterialCanvas(32, 32, ramps)

    draw_sandstone_boulder(c, 5, 24, 22, 2, 3, top_mat="straw", front_mat="cedar", shd_mat="soil", seed=2131)
    # Intertwined woody trellis stems visible at center base
    thick_limb(c, [(15, 25, 3), (11, 16, 2)], "cedar", "wood", "darkwood", lit_t=5, mid_t=3, shd_t=1)
    thick_limb(c, [(17, 25, 3), (22, 18, 2)], "wood", "darkwood", "darkwood", lit_t=4, mid_t=2, shd_t=1)

    sculpt_tuft_lobe(c, 9, 18, 6, 5, main_mat="foliage", sec_mat="green", top_t=5, mid_t=3, shd_t=1, seed=2141)
    sculpt_tuft_lobe(c, 22, 20, 7, 4, main_mat="green", sec_mat="foliage", top_t=4, mid_t=2, shd_t=1, seed=2142)
    sculpt_tuft_lobe(c, 14, 13, 7, 5, main_mat="foliage", sec_mat="moss", top_t=5, mid_t=4, shd_t=1, seed=2143)

    # Distinct upper-left magenta dome + lower-right warm coral-crimson cascade
    sculpt_tuft_lobe(c, 11, 8, 7, 4, main_mat="pink", sec_mat="red", accent_mat="kinari", top_t=5, mid_t=4, shd_t=2, seed=2151)
    sculpt_tuft_lobe(c, 8, 14, 5, 4, main_mat="pink", sec_mat="red", top_t=5, mid_t=3, shd_t=2, seed=2152)
    sculpt_tuft_lobe(c, 21, 13, 6, 4, main_mat="red", sec_mat="orange", accent_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=2153)
    sculpt_tuft_lobe(c, 22, 18, 6, 4, main_mat="red", sec_mat="pink", top_t=4, mid_t=3, shd_t=1, seed=2154)

    c.HL(10, 7, 2, "yellow", 5)
    c.HL(20, 12, 2, "yellow", 5)
    c.HL(21, 17, 2, "orange", 5)

    cleanup_confetti_and_selout(c)
    c.foot_shadow(5, 28, 10, h=2, mat="ink", t=0)
    c.foot_shadow(17, 28, 10, h=2, mat="ink", t=0)
    return c


# ── Cell-Mask Enforcement & Sibling Distinctness Verification ─────────────────


BUILDERS = {
    "de-w05-tree-royal-date-palm-v2": build_royal_date_palm_v2,
    "de-w05-tree-royal-date-palm-v3": build_royal_date_palm_v3,
    "de-w05-tree-desert-acacia-v2": build_desert_acacia_v2,
    "de-w05-tree-desert-acacia-v3": build_desert_acacia_v3,
    "de-w05-tree-pomegranate-ripe-v2": build_pomegranate_ripe_v2,
    "de-w05-tree-pomegranate-ripe-v3": build_pomegranate_ripe_v3,
    "de-w05-tree-saguaro-giant-v2": build_saguaro_giant_v2,
    "de-w05-tree-saguaro-giant-v3": build_saguaro_giant_v3,
    "de-w05-bush-prickly-pear-v2": build_prickly_pear_v2,
    "de-w05-bush-prickly-pear-v3": build_prickly_pear_v3,
    "de-w05-bush-bougainvillea-bloom-v2": build_bougainvillea_bloom_v2,
    "de-w05-bush-bougainvillea-bloom-v3": build_bougainvillea_bloom_v3,
}


def apply_base_cell_mask(var_img: Image.Image, base_img: Image.Image, item_id: str) -> Image.Image:
    """Clear any 16x16 cell where basePng has alpha.max() == 0 and verify non-mirrored distinct geometry."""
    base_arr = np.array(base_img.convert("RGBA"), dtype=np.uint8)
    var_arr = np.array(var_img.convert("RGBA"), dtype=np.uint8)
    assert var_arr.shape == base_arr.shape, f"{item_id}: shape mismatch {var_arr.shape} != {base_arr.shape}"
    h, w, _ = base_arr.shape
    for ry in range(h // 16):
        for rx in range(w // 16):
            y0, y1 = ry * 16, (ry + 1) * 16
            x0, x1 = rx * 16, (rx + 1) * 16
            if base_arr[y0:y1, x0:x1, 3].max() == 0:
                var_arr[y0:y1, x0:x1, :] = 0
            else:
                assert var_arr[y0:y1, x0:x1, 3].max() > 0, f"{item_id}: lost occupied 16x16 cell ({rx},{ry})"

    assert not np.array_equal(var_arr, base_arr), f"{item_id} identical to basePng!"
    assert not np.array_equal(var_arr, np.fliplr(base_arr)), f"{item_id} is horizontally mirrored basePng!"
    return Image.fromarray(var_arr, mode="RGBA")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    catalog = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = catalog["batches"]["de05_v01"]["items"]

    generated: dict[str, np.ndarray] = {}
    by_variant_of: dict[str, list[str]] = {}

    for item in items:
        item_id = item["id"]
        base_img = Image.open(CAT_DIR / item["basePng"]).convert("RGBA")
        canvas = BUILDERS[item_id](ramps)
        masked_img = apply_base_cell_mask(canvas.to_image(), base_img, item_id)
        out_path = OUT_DIR / f"{item_id}.png"
        masked_img.save(out_path)
        generated[item_id] = np.array(masked_img, dtype=np.uint8)
        by_variant_of.setdefault(item["variantOf"], []).append(item_id)
        print(f"Generated {out_path.name} ({masked_img.width}x{masked_img.height})")

    for base_id, sibs in by_variant_of.items():
        assert len(sibs) == 2, f"Expected 2 siblings for {base_id}, got {sibs}"
        a, b = generated[sibs[0]], generated[sibs[1]]
        assert not np.array_equal(a, b), f"{sibs[0]} == {sibs[1]}"
        assert not np.array_equal(a, np.fliplr(b)), f"{sibs[0]} is mirrored {sibs[1]}"
    print("Verified all 12 de05_v01 sibling cell masks and non-mirrored distinct geometry.")


if __name__ == "__main__":
    main()
