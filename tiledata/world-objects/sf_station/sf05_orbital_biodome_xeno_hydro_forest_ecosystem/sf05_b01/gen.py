#!/usr/bin/env python3
"""sf05_b01 generator: 8 orbital biodome elders, walkable vine airlock arch, grove & primary trees."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402
from _craft import (  # noqa: E402
    bio_glass_column,
    canopy_lobe,
    cleanup_confetti,
    crystal_spire,
    limb,
    orbital_pod_ring,
    orbital_rect_planter,
    pad_ell,
    palm_frond_plate,
    tuft,
    weeping_strands,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_elder_oxygen_mother_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-elder-oxygen-mother-tree (80x80, 5x5): Colossal orbital oxygen-generator mother bio-tree."""
    c = MaterialCanvas(80, 80, ramps)
    # Wide white-titanium life-support deck plinth + raised central aero-pod collar (y=58..76)
    orbital_rect_planter(
        c, 10, 62, 60, 6, 9,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="teal", seed=11,
    )
    orbital_pod_ring(
        c, 40, 60, 21, 6, 8,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="lawn", seed=13,
    )
    # Left & right pressurized oxygen manifold tanks on plinth
    c.cyl3(16, 56, 4, 2, 7, "glass", top_t=5, seed=14)
    c.cyl3(64, 56, 4, 2, 7, "glass", top_t=5, seed=15)

    # Colossal gnarled bio-trunk + glowing cyan life-support conduit pipes
    limb(c, [(40, 62), (38, 47), (40, 33)], 12.0, 8.0, "wood", (1, 2, 4, 6), bark_seed=2)
    limb(c, [(35, 58), (24, 64), (19, 67)], 5.5, 3.2, "wood", (1, 3, 4, 5))
    limb(c, [(45, 58), (56, 64), (61, 67)], 5.5, 3.2, "wood", (0, 2, 3, 5))
    # White-titanium & glowing cyan conduit arteries hugging trunk
    limb(c, [(36, 61), (35, 46), (26, 34)], 3.0, 2.4, "white", (2, 4, 5, 6))
    limb(c, [(43, 61), (44, 47), (54, 35)], 2.8, 2.2, "teal", (2, 4, 5, 5))
    limb(c, [(40, 58), (40, 39)], 2.6, 2.2, "glass", (3, 5, 6, 6))

    # Sweeping upper boughs
    limb(c, [(37, 37), (22, 28), (13, 24)], 6.0, 3.4, "wood", (1, 2, 4, 6))
    limb(c, [(43, 37), (58, 29), (67, 25)], 6.0, 3.4, "wood", (0, 2, 3, 5))
    limb(c, [(40, 34), (40, 18)], 5.4, 3.2, "wood", (1, 2, 4, 5))

    # Back deep emerald occlusion canopy
    canopy_lobe(c, 23, 25, 17, 10, main_mat="foliage", sec_mat="teal", tones=(0, 1, 2, 4, 5), seed=21)
    canopy_lobe(c, 57, 26, 17, 10, main_mat="foliage", sec_mat="teal", tones=(0, 1, 2, 3, 5), seed=22)
    canopy_lobe(c, 40, 18, 20, 11, main_mat="foliage", sec_mat="green", tones=(0, 1, 3, 4, 5), seed=23)

    # Mid & foreground sculpted lush emerald-mint oxygen canopy shelves
    for cx, cy, rx, ry, hi, ht, sd in (
        (15, 28, 12, 8, "green", 5, 31),
        (65, 29, 12, 8, "teal", 5, 32),
        (29, 24, 15, 9, "green", 5, 33),
        (52, 25, 15, 9, "teal", 5, 34),
        (22, 15, 14, 8, "foliage", 6, 35),
        (57, 16, 13, 8, "teal", 5, 36),
        (40, 11, 17, 9, "green", 5, 37),
    ):
        canopy_lobe(
            c, cx, cy, rx, ry,
            main_mat="foliage", sec_mat="green", hi_mat=hi, tones=(1, 2, 3, 5, 6), hi_tone=ht, seed=sd,
        )

    # Glowing cyan bio-oxygen spore/dew nodes hanging under lower boughs
    weeping_strands(c, 22, 33, 7, 8, mat="teal", tip_mat="glass", count=4, seed=41)
    weeping_strands(c, 58, 34, 7, 8, mat="teal", tip_mat="glass", count=4, seed=42)
    cleanup_confetti(c)
    c.foot_shadow(10, 77, 60, h=2, mat="ink", t=0)
    return c


def build_elder_xeno_crystal_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-elder-xeno-crystal-tree (80x64, 5x4): Crystalline xeno-coral spire tree with pink polyps."""
    c = MaterialCanvas(80, 64, ramps)
    # Brushed white-titanium & slate containment cradle holding dark asteroid regolith
    orbital_rect_planter(
        c, 10, 48, 60, 5, 8,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="kuro", led_mat="blue", seed=51,
    )
    pad_ell(c, 40.0, 49.0, 23.0, 4.5, "kuro", (1, 2, 3, 5), seed=52)

    # Monumental faceted sapphire-cyan & indigo-amethyst crystal spire boughs
    crystal_spire(c, 27, 49, 12, 16, 5.8, mat="blue", hi_mat="glass", core_mat="teal")
    crystal_spire(c, 53, 49, 68, 17, 5.8, mat="navy", hi_mat="blue", core_mat="teal")
    crystal_spire(c, 34, 50, 24, 7, 6.4, mat="blue", hi_mat="glass", core_mat="teal")
    crystal_spire(c, 46, 50, 56, 8, 6.2, mat="blue", hi_mat="glass", core_mat="navy")
    crystal_spire(c, 40, 51, 40, 3, 7.6, mat="blue", hi_mat="glass", core_mat="teal")
    # Secondary lower flanking crystal shards
    crystal_spire(c, 20, 50, 7, 29, 4.4, mat="teal", hi_mat="glass", core_mat="glass")
    crystal_spire(c, 60, 50, 73, 30, 4.4, mat="navy", hi_mat="blue", core_mat="teal")

    # Vivid alien pink-coral polyp shelves & glowing orange/cyan spore pods nestled around crystal spires
    canopy_lobe(c, 16, 28, 11, 6, main_mat="pink", sec_mat="red", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=55)
    canopy_lobe(c, 64, 29, 11, 6, main_mat="pink", sec_mat="brick", hi_mat="pink", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=56)
    canopy_lobe(c, 29, 23, 11, 6, main_mat="pink", sec_mat="teal", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=57)
    canopy_lobe(c, 51, 24, 11, 6, main_mat="pink", sec_mat="red", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=58)
    canopy_lobe(c, 40, 19, 10, 5, main_mat="teal", sec_mat="pink", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=59)

    # Glowing orange-amber alien spore pods at crystal base & junctions
    for sx, sy in ((23, 45), (53, 45), (37, 34), (44, 29), (26, 25)):
        tuft(c, sx, sy, 4, 3, "orange", 4)
        tuft(c, sx + 1, sy, 2, 2, "orange", 5)

    cleanup_confetti(c)
    c.foot_shadow(10, 61, 60, h=2, mat="ink", t=0)
    return c


def build_arch_biodome_vine_ring(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-arch-biodome-vine-ring (80x64, 5x4): Walkable orbital airlock ring arch (x=26..53 open!)."""
    c = MaterialCanvas(80, 64, ramps)
    # Left & right armored white-titanium airlock anchor pods (center x=25..54 completely open!)
    orbital_rect_planter(
        c, 4, 49, 20, 5, 7,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="teal", seed=71,
    )
    orbital_rect_planter(
        c, 56, 49, 20, 5, 7,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="pink", seed=72,
    )

    # Sculpted 3/4 white-titanium & steel orbital airlock ring arch spanning up and over
    limb(c, [(13, 50), (11, 34), (16, 18), (28, 10), (40, 8), (52, 10), (64, 18), (69, 34), (67, 50)], 7.6, 7.6, "white", (2, 4, 5, 6), bark_seed=73)
    # Inner dark-steel airlock gasket rim & glowing cyan telemetry arc along upper ring
    limb(c, [(16, 49), (15, 34), (20, 20), (30, 13), (40, 11), (50, 13), (60, 20), (65, 34), (64, 49)], 3.2, 3.2, "steel", (1, 2, 4, 5), bark_seed=74)
    c.box3(34, 4, 12, 4, 7, "white", tt=5, ft=3, seed=75)
    c.R(36, 8, 8, 3, "teal", 5)
    c.HL(37, 9, 6, "glass", 6)

    # Living emerald oxygen vines & cyan-pink bioluminescent blooms wrapping ring (keeping x=26..53, y>=23 clear!)
    limb(c, [(10, 49), (13, 31), (22, 16)], 3.8, 2.6, "foliage", (1, 3, 4, 5))
    limb(c, [(70, 49), (67, 31), (58, 16)], 3.8, 2.6, "foliage", (1, 2, 4, 5))
    canopy_lobe(c, 13, 27, 10, 7, main_mat="foliage", sec_mat="green", hi_mat="teal", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=76)
    canopy_lobe(c, 67, 28, 10, 7, main_mat="foliage", sec_mat="green", hi_mat="pink", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=77)
    canopy_lobe(c, 22, 13, 11, 6, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=78)
    canopy_lobe(c, 58, 13, 11, 6, main_mat="foliage", sec_mat="pink", hi_mat="pink", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=79)
    canopy_lobe(c, 12, 41, 8, 5, main_mat="green", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=80)
    canopy_lobe(c, 68, 41, 8, 5, main_mat="green", sec_mat="pink", tones=(1, 2, 3, 4, 5), seed=81)

    # Glowing pink & cyan blossom clusters on vines
    for bx, by, bm in ((10, 24, "pink"), (21, 11, "teal"), (57, 11, "pink"), (68, 25, "teal"), (14, 48, "pink"), (63, 48, "teal")):
        tuft(c, bx, by, 4, 2, bm, 5)

    cleanup_confetti(c)
    c.foot_shadow(4, 61, 20, h=2, mat="ink", t=0)
    c.foot_shadow(56, 61, 20, h=2, mat="ink", t=0)
    return c


def build_grove_oxygen_birch_cluster(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-grove-oxygen-birch-cluster (80x64, 5x4): Overlapping grove of silver-white oxygen birches."""
    c = MaterialCanvas(80, 64, ramps)
    orbital_rect_planter(
        c, 6, 48, 68, 6, 7,
        body_mat="steel", rim_mat="white", trim_mat="kuro", soil_mat="lawn", led_mat="teal", seed=85,
    )
    # Four silver-white oxygen birch trunks with dark horizontal lenticel notches
    limb(c, [(20, 51), (17, 36), (16, 22)], 6.0, 4.0, "coolwhite", (1, 3, 4, 5), bark_seed=3, lenticels=True)
    limb(c, [(35, 50), (34, 34), (33, 17)], 6.6, 4.2, "white", (1, 3, 5, 6), bark_seed=5, lenticels=True)
    limb(c, [(49, 51), (51, 35), (50, 19)], 6.2, 4.0, "coolwhite", (1, 2, 4, 5), bark_seed=7, lenticels=True)
    limb(c, [(62, 51), (65, 38), (66, 26)], 5.2, 3.4, "coolwhite", (1, 2, 4, 5), bark_seed=9, lenticels=True)

    # Overlapping seafoam-emerald crowns across full 5x4 grove width
    canopy_lobe(c, 16, 24, 13, 8, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=86)
    canopy_lobe(c, 65, 26, 12, 8, main_mat="foliage", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=87)
    canopy_lobe(c, 32, 20, 15, 9, main_mat="green", sec_mat="teal", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=88)
    canopy_lobe(c, 51, 21, 15, 9, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=89)
    canopy_lobe(c, 23, 12, 13, 7, main_mat="green", sec_mat="teal", hi_mat="teal", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=90)
    canopy_lobe(c, 42, 10, 16, 8, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(2, 3, 4, 5, 6), hi_tone=5, seed=91)
    canopy_lobe(c, 58, 13, 12, 7, main_mat="teal", sec_mat="foliage", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=92)

    # Brushed-steel root sensor nodes & glowing cyan pips on turf bed
    for sx in (14, 28, 43, 57):
        c.R(sx, 50, 3, 2, "white", 6)
        c.R(sx + 1, 51, 2, 1, "teal", 5)
    cleanup_confetti(c)
    c.foot_shadow(6, 61, 68, h=2, mat="ink", t=0)
    return c


def build_tree_aeropod_silver_birch(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-tree-aeropod-silver-birch (48x64, 3x4) [base v1]: Twin silver birch in circular white aero-pod."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_pod_ring(
        c, 24, 50, 16, 4, 8,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="lawn", seed=101,
    )
    # Twin pale silver birch trunks with horizontal dark bark lenticels
    limb(c, [(22, 50), (18, 36), (16, 23)], 5.4, 3.6, "white", (1, 3, 5, 6), bark_seed=11, lenticels=True)
    limb(c, [(26, 50), (30, 37), (32, 24)], 5.0, 3.4, "coolwhite", (1, 2, 4, 5), bark_seed=13, lenticels=True)
    limb(c, [(18, 33), (11, 26)], 3.4, 2.4, "coolwhite", (1, 3, 4, 5))
    limb(c, [(30, 34), (37, 27)], 3.4, 2.4, "coolwhite", (1, 2, 3, 5))

    # Layered mint-emerald & seafoam oxygen leaf clusters
    canopy_lobe(c, 13, 26, 10, 7, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=102)
    canopy_lobe(c, 35, 27, 10, 7, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 4, 5), seed=103)
    canopy_lobe(c, 24, 21, 14, 9, main_mat="green", sec_mat="foliage", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=104)
    canopy_lobe(c, 18, 12, 11, 7, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(2, 3, 4, 5, 6), hi_tone=5, seed=105)
    canopy_lobe(c, 30, 13, 11, 7, main_mat="teal", sec_mat="foliage", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=106)

    tuft(c, 13, 49, 4, 2, "teal", 5)
    tuft(c, 31, 49, 4, 2, "green", 4)
    cleanup_confetti(c)
    c.foot_shadow(8, 61, 32, h=2, mat="ink", t=0)
    return c


def build_tree_glow_xeno_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-tree-glow-xeno-willow (64x64, 4x4) [base v1]: Cyan bioluminescent xeno-willow."""
    c = MaterialCanvas(64, 64, ramps)
    orbital_pod_ring(
        c, 32, 50, 17, 4, 8,
        body_mat="steel", trim_mat="kuro", led_mat="teal", soil_mat="moss", seed=111,
    )
    # Dark alien xeno-trunk & sweeping boughs
    limb(c, [(32, 51), (30, 38), (32, 24)], 7.6, 5.0, "darkwood", (0, 2, 4, 5), bark_seed=15)
    limb(c, [(30, 32), (18, 22)], 4.6, 3.0, "darkwood", (1, 2, 4, 5))
    limb(c, [(34, 32), (46, 23)], 4.6, 3.0, "darkwood", (0, 2, 3, 4))

    # Back willow dome + cascading cyan-and-teal bioluminescent tendrils
    canopy_lobe(c, 19, 21, 14, 8, main_mat="teal", sec_mat="foliage", tones=(0, 1, 2, 4, 5), seed=112)
    canopy_lobe(c, 45, 22, 14, 8, main_mat="teal", sec_mat="blue", tones=(0, 1, 2, 3, 4), seed=113)
    weeping_strands(c, 18, 24, 12, 21, mat="teal", tip_mat="glass", count=8, seed=114)
    weeping_strands(c, 46, 25, 12, 21, mat="teal", tip_mat="glass", count=8, seed=115)
    weeping_strands(c, 32, 26, 10, 18, mat="blue", tip_mat="teal", count=7, seed=116)

    # Upper glowing dome crown overlapping tendril tops
    canopy_lobe(c, 23, 14, 13, 8, main_mat="teal", sec_mat="green", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=117)
    canopy_lobe(c, 41, 15, 13, 8, main_mat="teal", sec_mat="blue", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=118)
    canopy_lobe(c, 32, 10, 14, 7, main_mat="teal", sec_mat="green", hi_mat="coolwhite", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=119)

    cleanup_confetti(c)
    c.foot_shadow(15, 61, 34, h=2, mat="ink", t=0)
    return c


def build_tree_alien_spore_palm(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-tree-alien-spore-palm (48x64, 3x4) [base v1]: Spiral-ribbed alien spore-palm."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_pod_ring(
        c, 24, 51, 14, 4, 7,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="moss", seed=121,
    )
    # Curved spiral-ribbed alien trunk
    limb(c, [(24, 51), (21, 37), (24, 21)], 6.8, 4.8, "brick", (0, 2, 4, 5), bark_seed=17, spiral=True)

    # Back arching palm frond plates
    palm_frond_plate(c, 24, 20, 6, 13, 6.0, 3.2, mat="foliage", hi_mat="teal", seed=122)
    palm_frond_plate(c, 24, 20, 42, 14, 6.0, 3.2, mat="foliage", hi_mat="teal", seed=123)
    palm_frond_plate(c, 24, 19, 24, 5, 3.0, 3.5, mat="teal", hi_mat="green", seed=124)

    # Foreground broad teal-emerald frond plates radiating in 3/4 perspective
    palm_frond_plate(c, 23, 21, 4, 27, 7.0, 3.6, mat="teal", hi_mat="green", seed=125)
    palm_frond_plate(c, 25, 21, 44, 28, 7.0, 3.6, mat="teal", hi_mat="green", seed=126)
    palm_frond_plate(c, 23, 22, 11, 34, 4.5, 3.3, mat="green", hi_mat="teal", seed=127)
    palm_frond_plate(c, 25, 22, 37, 34, 4.5, 3.3, mat="foliage", hi_mat="teal", seed=128)

    # Central crown rosette + glowing pink-orange alien spore bladders tucked beneath fronds
    canopy_lobe(c, 24, 18, 7, 5, main_mat="teal", sec_mat="green", hi_mat="glass", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=129)
    for bx, by, bm in ((18, 23, "orange"), (28, 23, "pink"), (23, 25, "orange")):
        tuft(c, bx, by, 4, 3, bm, 4)
        tuft(c, bx + 1, by, 2, 2, bm, 5)

    cleanup_confetti(c)
    c.foot_shadow(10, 61, 28, h=2, mat="ink", t=0)
    return c


def build_tree_hydro_algae_column(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-tree-hydro-algae-column (48x64, 3x4) [base v1]: Glass hydroponic algae column + citrus canopy."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_pod_ring(
        c, 24, 51, 14, 4, 7,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="moss", seed=131,
    )
    # Pressurized glass-and-titanium hydroponic algae column (y=27..51)
    bio_glass_column(
        c, 24, 27, 9, 3, 23,
        glass_mat="glass", cap_mat="white", trim_mat="steel", core_mat="green", seed=132,
    )
    # Internal glowing cyan nutrient spiral rings inside column
    for ry in (33, 39, 45):
        c.HL(19, ry, 10, "teal", 5)

    # Sculpted emerald citrus canopy crowning the top titanium ring (y=5..28)
    canopy_lobe(c, 14, 22, 10, 7, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=133)
    canopy_lobe(c, 34, 23, 10, 7, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 4, 5), seed=134)
    canopy_lobe(c, 24, 18, 14, 9, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=135)
    canopy_lobe(c, 20, 10, 11, 7, main_mat="green", sec_mat="foliage", hi_mat="green", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=136)
    canopy_lobe(c, 29, 11, 10, 6, main_mat="foliage", sec_mat="teal", tones=(1, 2, 4, 5, 6), seed=137)

    # Bright orange citrus fruit clusters studding the canopy
    for fx, fy in ((12, 21), (20, 15), (29, 17), (35, 22), (24, 9), (16, 11)):
        tuft(c, fx, fy, 3, 2, "orange", 4)
        c.P(fx, fy, "orange", 5)

    cleanup_confetti(c)
    c.foot_shadow(10, 61, 28, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "sf-sf05-elder-oxygen-mother-tree": build_elder_oxygen_mother_tree,
    "sf-sf05-elder-xeno-crystal-tree": build_elder_xeno_crystal_tree,
    "sf-sf05-arch-biodome-vine-ring": build_arch_biodome_vine_ring,
    "sf-sf05-grove-oxygen-birch-cluster": build_grove_oxygen_birch_cluster,
    "sf-sf05-tree-aeropod-silver-birch": build_tree_aeropod_silver_birch,
    "sf-sf05-tree-glow-xeno-willow": build_tree_glow_xeno_willow,
    "sf-sf05-tree-alien-spore-palm": build_tree_alien_spore_palm,
    "sf-sf05-tree-hydro-algae-column": build_tree_hydro_algae_column,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
