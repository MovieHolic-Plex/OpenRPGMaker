#!/usr/bin/env python3
"""cp04_b01 generator: 8 cyberpunk rooftop elders, sky-arch, grove & primary planter trees."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402
from _craft import bamboo_culm, canopy_lobe, cleanup_confetti, cyber_planter, holo_ring_pedestal, limb, pad_ell, tuft, weeping_strands  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_elder_holo_sakura(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-elder-holo-sakura (80x80, 5x5): Cyber-sakura hologram mother tree with neon roots."""
    c = MaterialCanvas(80, 80, ramps)
    # Terraced octagonal dark-steel & neon cyber plinth (y=60..76)
    cyber_planter(c, 12, 62, 56, 6, 9, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=11)
    holo_ring_pedestal(c, 40, 61, 18, 5, 7, metal_mat="kuro", neon_mat="pink", soil_mat="moss", seed=13)

    # Gnarled ancient dark kuro trunk + glowing cyan & magenta fiber-root cables
    limb(c, [(40, 63), (38, 48), (39, 34)], 11.0, 7.5, "kuro", (0, 2, 4, 6), bark_seed=2)
    limb(c, [(35, 59), (24, 65), (18, 69)], 5.5, 3.0, "kuro", (1, 2, 4, 5))
    limb(c, [(45, 59), (56, 65), (62, 69)], 5.5, 3.0, "kuro", (0, 1, 3, 5))
    # Glowing neon root veins & holo projection rings
    limb(c, [(37, 61), (26, 66)], 2.4, 2.0, "teal", (2, 3, 4, 5))
    limb(c, [(43, 61), (54, 66)], 2.4, 2.0, "pink", (2, 3, 4, 5))
    limb(c, [(39, 56), (39, 41)], 2.4, 2.0, "teal", (2, 4, 5, 5))
    # Wide sweeping boughs
    limb(c, [(37, 39), (23, 30), (14, 25)], 5.6, 3.2, "kuro", (1, 2, 4, 6))
    limb(c, [(42, 39), (56, 31), (65, 26)], 5.6, 3.2, "kuro", (0, 2, 3, 5))
    limb(c, [(39, 35), (39, 19)], 5.0, 3.0, "kuro", (1, 2, 4, 5))

    # Back deep blossom occlusion canopy
    canopy_lobe(c, 25, 25, 16, 10, main_mat="pink", sec_mat="brick", tones=(0, 1, 2, 3, 4), seed=21)
    canopy_lobe(c, 55, 26, 16, 10, main_mat="pink", sec_mat="brick", tones=(0, 1, 2, 3, 4), seed=22)
    canopy_lobe(c, 40, 18, 19, 11, main_mat="pink", sec_mat="aka", tones=(0, 1, 2, 4, 5), seed=23)

    # Mid & foreground sculpted magenta-pink + holo-cyan sakura blossom shelves
    for cx, cy, rx, ry, hi, ht, sd in (
        (16, 28, 12, 8, "white", 6, 31),
        (63, 29, 12, 8, "pink", 5, 32),
        (30, 24, 14, 9, "white", 6, 33),
        (51, 25, 14, 9, "teal", 5, 34),
        (23, 15, 13, 8, "white", 6, 35),
        (55, 16, 12, 8, "pink", 5, 36),
        (39, 12, 16, 9, "white", 6, 37),
    ):
        canopy_lobe(c, cx, cy, rx, ry, main_mat="pink", sec_mat="aka", hi_mat=hi, tones=(1, 2, 3, 4, 5), hi_tone=ht, seed=sd)

    # Holographic cyan blossom filaments hanging from boughs & petal drifts on plinth
    weeping_strands(c, 24, 33, 8, 9, mat="pink", tip_mat="teal", count=5, seed=41)
    weeping_strands(c, 55, 34, 8, 9, mat="pink", tip_mat="teal", count=5, seed=42)
    tuft(c, 16, 64, 5, 2, "pink", 4)
    tuft(c, 58, 65, 5, 2, "pink", 3)
    cleanup_confetti(c)
    c.foot_shadow(11, 77, 58, h=2, mat="ink", t=0)
    return c


def build_elder_cyber_banyan(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-elder-cyber-banyan (80x64, 5x4): Chrome-pipe banyan data-tree cradling glowing server core."""
    c = MaterialCanvas(80, 64, ramps)
    cyber_planter(c, 10, 49, 60, 5, 7, body_mat="asphalt", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=17)
    # Central glowing cyan data-crystal core nestled inside banyan root cage
    c.box3(34, 41, 12, 4, 8, "glass", tt=5, ft=3, seed=19)
    c.R(36, 45, 8, 5, "teal", 5)
    c.HL(37, 46, 6, "coolwhite", 5)

    # Massive chrome-pipe + darkwood banyan trunk & aerial root columns
    limb(c, [(27, 51), (30, 38), (36, 28)], 6.5, 5.0, "wood", (1, 2, 4, 5), bark_seed=4)
    limb(c, [(53, 51), (50, 38), (44, 28)], 6.5, 5.0, "wood", (0, 2, 3, 5), bark_seed=5)
    limb(c, [(19, 51), (21, 33)], 4.0, 3.0, "steel", (1, 3, 5, 6), bark_seed=6)
    limb(c, [(61, 51), (59, 34)], 4.0, 3.0, "steel", (1, 2, 4, 5), bark_seed=7)
    limb(c, [(37, 29), (21, 21)], 5.0, 3.2, "wood", (1, 3, 4, 5))
    limb(c, [(43, 29), (59, 22)], 5.0, 3.2, "wood", (0, 2, 4, 5))

    # Multi-tier emerald & cyber-teal banyan canopy
    canopy_lobe(c, 22, 22, 16, 9, main_mat="foliage", sec_mat="teal", tones=(0, 1, 3, 4, 5), seed=51)
    canopy_lobe(c, 58, 23, 16, 9, main_mat="foliage", sec_mat="teal", tones=(0, 1, 2, 4, 5), seed=52)
    canopy_lobe(c, 40, 19, 18, 10, main_mat="foliage", sec_mat="green", hi_mat="teal", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=53)
    canopy_lobe(c, 27, 13, 14, 8, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=54)
    canopy_lobe(c, 52, 14, 14, 8, main_mat="green", sec_mat="teal", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=55)
    canopy_lobe(c, 39, 10, 15, 7, main_mat="foliage", sec_mat="teal", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=56)

    # Aerial chrome/cyan fiber root strands
    weeping_strands(c, 21, 28, 5, 11, mat="teal", tip_mat="glass", count=3, seed=61)
    weeping_strands(c, 59, 29, 5, 11, mat="teal", tip_mat="glass", count=3, seed=62)
    cleanup_confetti(c)
    c.foot_shadow(9, 61, 62, h=2, mat="ink", t=0)
    return c


def build_arch_neon_bamboo_gate(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-arch-neon-bamboo-gate (80x64, 5x4): Walkable neon bamboo torii sky-arch (center x=26..53 open!)."""
    c = MaterialCanvas(80, 64, ramps)
    # Left & right armored hydro-planter pillar bases (center x=25..54 completely open walkable path!)
    cyber_planter(c, 4, 50, 20, 4, 7, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=71)
    cyber_planter(c, 56, 50, 20, 4, 7, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="pink", seed=72)

    # Clustered bamboo culm pillars on left (x=8..21) and right (x=59..72)
    for bx, yt, ln, mt in ((8, 12, 1.5, "green"), (13, 8, 2.0, "foliage"), (18, 14, 1.0, "teal")):
        bamboo_culm(c, bx, 51, yt, w=3, lean=ln, mat=mt, node_step=6)
    for bx, yt, ln, mt in ((59, 14, -1.0, "teal"), (64, 8, -2.0, "foliage"), (69, 12, -1.5, "green")):
        bamboo_culm(c, bx, 51, yt, w=3, lean=ln, mat=mt, node_step=6)

    # Cyberpunk torii double crossbeams spanning across y=10..21 (leaving y>=25 clear in center!)
    c.box3(6, 9, 68, 3, 4, "kuro", tt=5, ft=2, seed=73)
    c.HL(8, 13, 64, "pink", 5)
    c.HL(9, 14, 62, "pink", 3)
    c.box3(12, 18, 56, 2, 3, "steel", tt=5, ft=3, seed=74)
    c.HL(16, 20, 48, "teal", 5)
    # Center holo-emblem plaque at top arch keystone (y=7..19, x=35..44)
    c.box3(35, 7, 10, 4, 7, "kuro", tt=5, ft=2, seed=75)
    c.R(37, 11, 6, 4, "teal", 5)
    c.R(38, 12, 4, 2, "coolwhite", 5)

    # Overhead arching bamboo leaf plumes & neon sakura accents (strictly keeping x=27..52, y>=25 clear!)
    canopy_lobe(c, 15, 13, 12, 8, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=76)
    canopy_lobe(c, 65, 13, 12, 8, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=77)
    canopy_lobe(c, 27, 11, 10, 6, main_mat="green", sec_mat="pink", hi_mat="pink", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=78)
    canopy_lobe(c, 53, 11, 10, 6, main_mat="green", sec_mat="pink", hi_mat="pink", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=79)
    canopy_lobe(c, 13, 27, 9, 6, main_mat="foliage", sec_mat="teal", tones=(1, 2, 3, 5, 6), seed=80)
    canopy_lobe(c, 67, 27, 9, 6, main_mat="foliage", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=81)

    cleanup_confetti(c)
    c.foot_shadow(4, 61, 20, h=2, mat="ink", t=0)
    c.foot_shadow(56, 61, 20, h=2, mat="ink", t=0)
    return c


def build_grove_rooftop_sakura_bamboo(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-grove-rooftop-sakura-bamboo (80x64, 5x4): Multi-tree rooftop sakura + hydro bamboo grove."""
    c = MaterialCanvas(80, 64, ramps)
    cyber_planter(c, 6, 48, 68, 6, 7, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=85)
    # Right bamboo stand culms
    for bx, yt, ln in ((50, 10, -1.0), (55, 6, 0.5), (60, 9, 1.5), (65, 13, 2.0)):
        bamboo_culm(c, bx, 50, yt, w=3, lean=ln, mat="green", node_step=6)
    # Left cyber-sakura trunk & boughs
    limb(c, [(26, 51), (24, 37), (26, 26)], 7.5, 5.0, "kuro", (0, 2, 4, 5))
    limb(c, [(24, 33), (14, 24)], 4.5, 2.8, "kuro", (1, 2, 4, 5))
    limb(c, [(28, 33), (38, 25)], 4.5, 2.8, "kuro", (0, 2, 3, 5))
    # Bamboo emerald-teal foliage crowns on right
    canopy_lobe(c, 58, 17, 15, 9, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=86)
    canopy_lobe(c, 65, 25, 11, 7, main_mat="green", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=87)
    canopy_lobe(c, 52, 10, 12, 7, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=88)
    # Magenta sakura blossom crowns on left-center overlapping bamboo
    canopy_lobe(c, 16, 24, 12, 8, main_mat="pink", sec_mat="aka", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=89)
    canopy_lobe(c, 37, 25, 12, 8, main_mat="pink", sec_mat="brick", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=90)
    canopy_lobe(c, 26, 15, 15, 9, main_mat="pink", sec_mat="aka", hi_mat="white", tones=(1, 2, 4, 4, 5), hi_tone=6, seed=91)
    # Fallen petals & moss mounds in hydro bed
    tuft(c, 12, 50, 5, 2, "pink", 4)
    tuft(c, 36, 50, 4, 2, "teal", 4)
    cleanup_confetti(c)
    c.foot_shadow(6, 61, 68, h=2, mat="ink", t=0)
    return c


def build_tree_neon_sakura_planter(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-tree-neon-sakura-planter (48x64, 3x4) [base v1]: Neon magenta sakura planter tree."""
    c = MaterialCanvas(48, 64, ramps)
    cyber_planter(c, 8, 48, 32, 5, 8, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="pink", seed=101)
    limb(c, [(24, 50), (23, 37), (24, 26)], 6.5, 4.5, "kuro", (0, 2, 4, 6), bark_seed=9)
    limb(c, [(22, 34), (13, 25)], 4.2, 2.6, "kuro", (1, 2, 4, 5))
    limb(c, [(26, 34), (35, 26)], 4.2, 2.6, "kuro", (0, 2, 3, 5))
    # Horizontal cyan fiber ring around trunk
    c.HL(21, 41, 6, "teal", 5)

    canopy_lobe(c, 14, 25, 11, 8, main_mat="pink", sec_mat="brick", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=102)
    canopy_lobe(c, 34, 26, 11, 8, main_mat="pink", sec_mat="aka", tones=(0, 1, 3, 4, 5), seed=103)
    canopy_lobe(c, 24, 22, 14, 9, main_mat="pink", sec_mat="aka", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=104)
    canopy_lobe(c, 19, 13, 12, 8, main_mat="pink", sec_mat="pink", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=105)
    canopy_lobe(c, 30, 14, 11, 7, main_mat="pink", sec_mat="aka", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=106)

    tuft(c, 11, 49, 4, 2, "pink", 4)
    tuft(c, 32, 49, 4, 2, "pink", 3)
    cleanup_confetti(c)
    c.foot_shadow(8, 61, 32, h=2, mat="ink", t=0)
    return c


def build_tree_fiber_optic_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-tree-fiber-optic-willow (64x64, 4x4) [base v1]: Cyan fiber-optic weeping willow."""
    c = MaterialCanvas(64, 64, ramps)
    holo_ring_pedestal(c, 32, 50, 16, 4, 8, metal_mat="kuro", neon_mat="teal", soil_mat="moss", seed=111)
    limb(c, [(32, 51), (30, 38), (32, 25)], 7.5, 5.0, "steel", (1, 2, 4, 6), bark_seed=11)
    limb(c, [(30, 31), (18, 22)], 4.5, 3.0, "steel", (1, 3, 4, 6))
    limb(c, [(34, 31), (46, 23)], 4.5, 3.0, "steel", (1, 2, 3, 5))

    # Back willow dome + cascading fiber-optic weeping curtains
    canopy_lobe(c, 20, 21, 14, 8, main_mat="teal", sec_mat="foliage", tones=(0, 1, 2, 4, 5), seed=112)
    canopy_lobe(c, 44, 22, 14, 8, main_mat="teal", sec_mat="blue", tones=(0, 1, 2, 3, 4), seed=113)
    weeping_strands(c, 18, 24, 11, 21, mat="teal", tip_mat="glass", count=8, seed=114)
    weeping_strands(c, 46, 25, 11, 21, mat="teal", tip_mat="glass", count=8, seed=115)
    weeping_strands(c, 32, 27, 10, 18, mat="green", tip_mat="teal", count=7, seed=116)

    # Upper sunlit dome crown overlapping strand tops
    canopy_lobe(c, 24, 14, 13, 8, main_mat="teal", sec_mat="green", hi_mat="coolwhite", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=117)
    canopy_lobe(c, 40, 15, 13, 8, main_mat="teal", sec_mat="blue", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=118)
    canopy_lobe(c, 32, 11, 14, 7, main_mat="teal", sec_mat="green", hi_mat="coolwhite", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=119)

    cleanup_confetti(c)
    c.foot_shadow(15, 61, 34, h=2, mat="ink", t=0)
    return c


def build_tree_hydro_bamboo_stand(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-tree-hydro-bamboo-stand (48x64, 3x4) [base v1]: Rooftop hydroponic bamboo stand."""
    c = MaterialCanvas(48, 64, ramps)
    cyber_planter(c, 6, 49, 36, 5, 7, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=121)
    # Nutrient glow strip in trough
    c.HL(10, 51, 28, "teal", 4)
    for bx, yt, ln, mt in (
        (12, 14, -1.5, "teal"),
        (18, 8, -0.5, "green"),
        (24, 6, 0.5, "foliage"),
        (30, 10, 1.5, "green"),
        (35, 16, 2.0, "teal"),
    ):
        bamboo_culm(c, bx, 51, yt, w=3, lean=ln, mat=mt, node_step=6)

    # Layered feathery bamboo leaf plumes at staggered heights
    canopy_lobe(c, 13, 27, 9, 6, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=122)
    canopy_lobe(c, 35, 29, 9, 6, main_mat="green", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=123)
    canopy_lobe(c, 18, 17, 11, 7, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=124)
    canopy_lobe(c, 31, 18, 11, 7, main_mat="foliage", sec_mat="teal", hi_mat="teal", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=125)
    canopy_lobe(c, 24, 10, 13, 7, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=126)

    cleanup_confetti(c)
    c.foot_shadow(6, 61, 36, h=2, mat="ink", t=0)
    return c


def build_tree_golden_ginkgo_grate(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-tree-golden-ginkgo-grate (48x64, 3x4) [base v1]: Golden ginkgo in dark steel LED street grate."""
    c = MaterialCanvas(48, 64, ramps)
    # Street-grate frame flush with sidewalk (y=50..60)
    c.box3(6, 50, 36, 8, 3, "kuro", tt=3, ft=1, seed=131)
    for gx in range(10, 39, 4):
        c.VL(gx, 51, 6, "steel", 4)
    c.R(8, 51, 2, 2, "teal", 5)
    c.R(38, 51, 2, 2, "teal", 4)
    tuft(c, 11, 55, 5, 2, "yellow", 4)
    tuft(c, 31, 54, 4, 2, "orange", 4)

    # Tall tapered ginkgo trunk & ascending fan boughs
    limb(c, [(24, 54), (23, 38), (24, 22)], 6.2, 4.0, "wood", (1, 2, 4, 5), bark_seed=14)
    limb(c, [(23, 35), (14, 26)], 3.8, 2.5, "wood", (1, 3, 4, 5))
    limb(c, [(25, 35), (34, 27)], 3.8, 2.5, "wood", (1, 2, 3, 4))

    # Flame-shaped golden-yellow & warm-amber ginkgo fan crown
    canopy_lobe(c, 14, 29, 10, 7, main_mat="yellow", sec_mat="orange", hi_mat="yellow", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=132)
    canopy_lobe(c, 34, 30, 10, 7, main_mat="yellow", sec_mat="orange", tones=(1, 2, 3, 4, 4), seed=133)
    canopy_lobe(c, 24, 24, 14, 9, main_mat="yellow", sec_mat="orange", hi_mat="yellow", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=134)
    canopy_lobe(c, 19, 15, 11, 8, main_mat="yellow", sec_mat="yellow", hi_mat="cream", tones=(2, 3, 4, 4, 5), hi_tone=6, seed=135)
    canopy_lobe(c, 29, 16, 10, 7, main_mat="yellow", sec_mat="orange", tones=(1, 2, 3, 4, 5), seed=136)
    canopy_lobe(c, 24, 9, 9, 6, main_mat="yellow", sec_mat="cream", hi_mat="yellow", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=137)

    cleanup_confetti(c)
    c.foot_shadow(7, 61, 34, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "cp-cp04-elder-holo-sakura": build_elder_holo_sakura,
    "cp-cp04-elder-cyber-banyan": build_elder_cyber_banyan,
    "cp-cp04-arch-neon-bamboo-gate": build_arch_neon_bamboo_gate,
    "cp-cp04-grove-rooftop-sakura-bamboo": build_grove_rooftop_sakura_bamboo,
    "cp-cp04-tree-neon-sakura-planter": build_tree_neon_sakura_planter,
    "cp-cp04-tree-fiber-optic-willow": build_tree_fiber_optic_willow,
    "cp-cp04-tree-hydro-bamboo-stand": build_tree_hydro_bamboo_stand,
    "cp-cp04-tree-golden-ginkgo-grate": build_tree_golden_ginkgo_grate,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
