#!/usr/bin/env python3
"""sp02_b01 generator: 8 Victorian brass conservatory elders, rose arbor, palm copse & street/park trees."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402
from _craft import (  # noqa: E402
    brass_urn,
    canopy_lobe,
    cast_iron_grate,
    cleanup_confetti,
    cogwheel,
    copper_coil,
    glass_cloche,
    glass_cloche_glaze,
    limb,
    pad_ell,
    palm_frond,
    pressure_gauge,
    rose_clusters,
    tuft,
    victorian_planter,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_elder_brass_conservatory_tree(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-elder-brass-conservatory-tree (80x80, 5x5): Giant brass-ribbed conservatory palm & fern dome patriarch."""
    c = MaterialCanvas(80, 80, ramps)
    # Stepped Victorian dressed-limestone & brass-strapped conservatory plinth (y=60..76)
    victorian_planter(c, 10, 62, 60, 6, 9, body_mat="stone", band_mat="yellow", pipe_mat="orange", soil_mat="moss", seed=11)
    brass_urn(c, 40, 60, 18, 5, 7, body_mat="yellow", band_mat="orange", soil_mat="moss", fluted=True, seed=13)

    # Back curved glasshouse dome ribs (brass + glass panes)
    limb(c, [(13, 62), (10, 38), (20, 16), (40, 7)], 3.2, 2.4, "yellow", (1, 3, 4, 5), bark_seed=2)
    limb(c, [(67, 62), (70, 38), (60, 16), (40, 7)], 3.2, 2.4, "yellow", (1, 2, 4, 5), bark_seed=3)
    limb(c, [(24, 61), (22, 34), (31, 14), (40, 8)], 2.6, 2.2, "glass", (2, 3, 5, 6), bark_seed=4)
    limb(c, [(56, 61), (58, 34), (49, 14), (40, 8)], 2.6, 2.2, "glass", (1, 3, 4, 5), bark_seed=5)

    # Warm copper steam feed pipes & brass pressure gauge at base
    limb(c, [(15, 68), (28, 65), (36, 56)], 3.2, 2.6, "orange", (1, 3, 4, 5))
    limb(c, [(65, 68), (52, 65), (44, 56)], 3.2, 2.6, "orange", (1, 2, 4, 5))

    # Colossal ringed tropical palm patriarch trunk + flanking tree-fern stems
    limb(c, [(40, 61), (39, 44), (40, 26)], 10.5, 7.0, "wood", (1, 2, 4, 6), bark_seed=7)
    for ry in range(30, 58, 5):
        c.HL(36, ry, 8, "cedar", 5)
    limb(c, [(34, 59), (25, 44)], 5.0, 3.2, "darkwood", (1, 2, 4, 5))
    limb(c, [(46, 59), (55, 45)], 5.0, 3.2, "darkwood", (1, 2, 3, 5))

    # Deep emerald tree-fern mid-canopy shelves
    canopy_lobe(c, 24, 42, 13, 8, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=21)
    canopy_lobe(c, 56, 43, 13, 8, main_mat="foliage", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=22)
    canopy_lobe(c, 40, 25, 18, 10, main_mat="foliage", sec_mat="green", tones=(0, 1, 3, 4, 5), seed=23)

    # Monumental radiating 3/4 tropical conservatory palm fronds
    for x1, y1, arch, sd in (
        (11, 27, 8.0, 31),
        (16, 17, 7.0, 32),
        (27, 10, 5.5, 33),
        (53, 10, 5.5, 34),
        (64, 18, 7.0, 35),
        (69, 28, 8.0, 36),
        (22, 34, 6.0, 37),
        (58, 35, 6.0, 38),
    ):
        palm_frond(c, 40, 23, x1, y1, arch=arch, leaflets=6, mat="foliage", hi_mat="green", drop=5, seed=sd)
    canopy_lobe(c, 39, 18, 13, 7, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=39)

    # Front curved brass rib ring, dome finial & steam mist puffs
    c.HL(14, 38, 10, "yellow", 5)
    c.HL(56, 38, 10, "yellow", 4)
    tuft(c, 38, 4, 4, 3, "yellow", 5)
    pressure_gauge(c, 40, 65)
    tuft(c, 18, 59, 4, 2, "coolwhite", 5)
    tuft(c, 58, 59, 4, 2, "coolwhite", 4)

    cleanup_confetti(c)
    c.foot_shadow(10, 77, 60, h=2, mat="ink", t=0)
    return c


def build_elder_clockwork_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-elder-clockwork-oak (80x64, 5x4): Clockwork gear-oak patriarch with interlocking brass cogwheels."""
    c = MaterialCanvas(80, 64, ramps)
    # Carved Victorian park curb & mossy root mound (y=49..60)
    pad_ell(c, 40.0, 55.0, 31.0, 5.5, "stone", (2, 3, 4, 5), seed=41)
    pad_ell(c, 40.0, 53.5, 26.0, 4.2, "moss", (1, 2, 3, 4), seed=42)

    # Colossal gnarled darkwood & oak trunk + root buttresses
    limb(c, [(40, 54), (38, 40), (40, 27)], 13.5, 9.0, "wood", (1, 2, 4, 5), bark_seed=8)
    limb(c, [(34, 51), (21, 56), (14, 58)], 6.0, 3.0, "wood", (1, 3, 4, 5))
    limb(c, [(46, 51), (59, 56), (66, 58)], 6.0, 3.0, "darkwood", (1, 2, 3, 5))
    limb(c, [(36, 33), (20, 24)], 5.8, 3.5, "wood", (1, 3, 4, 6))
    limb(c, [(44, 33), (60, 25)], 5.8, 3.5, "darkwood", (1, 2, 4, 5))

    # Interlocking gleaming brass cogwheels & copper steam pipes set into gnarled trunk
    cogwheel(c, 37.0, 43.0, 6.5, 4.8, mat="yellow", hub_mat="orange", teeth=8, seed=45)
    cogwheel(c, 46.5, 47.0, 5.0, 3.8, mat="orange", hub_mat="yellow", teeth=6, seed=46)
    limb(c, [(27, 53), (32, 45)], 2.8, 2.4, "orange", (2, 3, 4, 5))
    pressure_gauge(c, 28, 50)

    # Broad multi-clump emerald & moss-green Keyaki oak canopy
    canopy_lobe(c, 21, 24, 16, 9, main_mat="foliage", sec_mat="moss", tones=(0, 1, 2, 4, 5), seed=51)
    canopy_lobe(c, 59, 25, 16, 9, main_mat="foliage", sec_mat="green", tones=(0, 1, 2, 4, 5), seed=52)
    canopy_lobe(c, 40, 21, 19, 10, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=53)
    canopy_lobe(c, 15, 17, 12, 8, main_mat="foliage", sec_mat="moss", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=54)
    canopy_lobe(c, 64, 18, 12, 8, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=55)
    canopy_lobe(c, 29, 12, 15, 8, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=56)
    canopy_lobe(c, 50, 13, 14, 8, main_mat="foliage", sec_mat="moss", hi_mat="yellow", tones=(1, 2, 3, 5, 6), hi_tone=4, seed=57)

    # Brass gear finial peeking at right bough joint
    cogwheel(c, 57.0, 30.0, 4.2, 3.0, mat="yellow", hub_mat="orange", teeth=6, seed=58)

    cleanup_confetti(c)
    c.foot_shadow(10, 61, 60, h=2, mat="ink", t=0)
    return c


def build_arch_iron_rose_arbor(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-arch-iron-rose-arbor (80x64, 5x4): Walkable wrought-iron & copper steam-pipe rose arbor (center open!)."""
    c = MaterialCanvas(80, 64, ramps)
    # Left & right Victorian stone-and-brass planter piers (center x=26..53 completely open!)
    victorian_planter(c, 4, 49, 20, 5, 7, body_mat="stone", band_mat="yellow", pipe_mat="orange", soil_mat="soil", seed=71)
    victorian_planter(c, 56, 49, 20, 5, 7, body_mat="stone", band_mat="yellow", pipe_mat="orange", soil_mat="soil", seed=72)

    # Twin wrought-iron lattice pillars + warm copper steam risers on left (x=8..20) and right (x=60..72)
    c.post(8, 16, 50, "kuro", w=4, t=4)
    c.post(17, 18, 50, "kuro", w=3, t=3)
    limb(c, [(14, 50), (14, 18)], 2.6, 2.4, "orange", (2, 3, 4, 5))

    c.post(60, 18, 50, "kuro", w=3, t=4)
    c.post(68, 16, 50, "kuro", w=4, t=3)
    limb(c, [(65, 50), (65, 18)], 2.6, 2.4, "orange", (1, 3, 4, 5))

    # Vaulted wrought-iron & brass arch span overhead (y=6..21, leaving y>=24 open in center!)
    limb(c, [(10, 18), (24, 10), (40, 8), (56, 10), (70, 18)], 4.8, 4.8, "kuro", (1, 2, 4, 6))
    limb(c, [(14, 21), (26, 14), (40, 12), (54, 14), (66, 21)], 3.0, 3.0, "orange", (2, 3, 4, 5))
    # Central brass clockwork keystone & finial at arch apex
    cogwheel(c, 40.0, 10.0, 5.0, 3.8, mat="yellow", hub_mat="orange", teeth=8, seed=74)
    tuft(c, 39, 3, 3, 3, "yellow", 5)

    # Climbing emerald ivy lobes hugging pillars & upper arch (strictly clear of x=27..52, y>=24!)
    for cx, cy, rx, ry, sd in (
        (13, 38, 9, 7, 75),
        (67, 38, 9, 7, 76),
        (14, 24, 11, 8, 77),
        (66, 24, 11, 8, 78),
        (24, 13, 11, 7, 79),
        (56, 13, 11, 7, 80),
        (40, 11, 10, 5, 81),
    ):
        canopy_lobe(c, cx, cy, rx, ry, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=sd)

    # Crimson & tea-pink climbing Victorian rose clusters
    rose_clusters(
        c,
        [
            (9, 40), (16, 35), (10, 26), (18, 21), (22, 11), (31, 9),
            (46, 9), (55, 12), (61, 21), (68, 27), (63, 36), (69, 41),
        ],
        main_mat="red",
        hi_mat="pink",
        seed=82,
    )

    cleanup_confetti(c)
    c.foot_shadow(4, 61, 20, h=2, mat="ink", t=0)
    c.foot_shadow(56, 61, 20, h=2, mat="ink", t=0)
    return c


def build_grove_conservatory_palm_copse(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-grove-conservatory-palm-copse (80x64, 5x4): Glasshouse tropical palm & fern grove with brass misting manifold."""
    c = MaterialCanvas(80, 64, ramps)
    victorian_planter(c, 6, 48, 68, 6, 7, body_mat="brick", band_mat="yellow", pipe_mat="orange", soil_mat="moss", seed=85)

    # Central riveted brass misting manifold standpipe + pressure gauge + steam puffs
    c.post(39, 26, 50, "yellow", w=4, t=4)
    c.HL(35, 30, 12, "orange", 4)
    pressure_gauge(c, 41, 39)
    tuft(c, 31, 28, 4, 2, "coolwhite", 5)
    tuft(c, 47, 28, 4, 2, "coolwhite", 5)

    # Left twin tropical palm trunks & arching fronds
    limb(c, [(23, 50), (20, 34), (21, 20)], 6.8, 4.5, "wood", (1, 2, 4, 5), bark_seed=11)
    limb(c, [(31, 50), (33, 38), (34, 27)], 5.0, 3.4, "cedar", (1, 3, 4, 5), bark_seed=12)
    canopy_lobe(c, 23, 21, 13, 7, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=86)
    for x0, y0, x1, y1, arch, sd in (
        (21, 19, 5, 24, 6.0, 87),
        (21, 19, 9, 12, 5.0, 88),
        (21, 19, 24, 7, 4.5, 89),
        (21, 19, 37, 13, 5.5, 90),
        (34, 26, 46, 22, 4.5, 91),
        (34, 26, 20, 30, 4.5, 92),
    ):
        palm_frond(c, x0, y0, x1, y1, arch=arch, leaflets=5, mat="foliage", hi_mat="green", drop=4, seed=sd)

    # Right emerald tree-fern & broad tropical foliage copse
    limb(c, [(58, 50), (59, 35)], 5.8, 4.0, "darkwood", (1, 2, 4, 5), bark_seed=13)
    canopy_lobe(c, 58, 35, 14, 8, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=93)
    for x1, y1, sd in ((44, 28, 94), (49, 17, 95), (61, 14, 96), (72, 20, 97), (74, 31, 98)):
        palm_frond(c, 59, 32, x1, y1, arch=5.0, leaflets=5, mat="green", hi_mat="foliage", drop=4, seed=sd)
    canopy_lobe(c, 47, 44, 9, 5, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=99)

    cleanup_confetti(c)
    c.foot_shadow(6, 61, 68, h=2, mat="ink", t=0)
    return c


def build_tree_victorian_elm_grate(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-tree-victorian-elm-grate (64x64, 4x4) [base v1]: Classic Victorian elm rooted in circular cast-iron grate."""
    c = MaterialCanvas(64, 64, ramps)
    # Ornate circular 3/4 cast-iron street grate with brass corner bolts (y=47..60)
    cast_iron_grate(c, 32.0, 54.0, 19.0, 6.0, iron_mat="kuro", bolt_mat="yellow", seed=101)

    # Sturdy plane/elm boulevard trunk & spreading upper boughs
    limb(c, [(32, 54), (31, 39), (32, 25)], 7.6, 5.2, "wood", (1, 2, 4, 6), bark_seed=15)
    limb(c, [(30, 34), (17, 25)], 4.8, 3.0, "wood", (1, 3, 4, 5))
    limb(c, [(34, 34), (47, 26)], 4.8, 3.0, "wood", (1, 2, 3, 5))

    # Classic rounded multi-clump emerald Victorian elm crown
    canopy_lobe(c, 18, 25, 13, 8, main_mat="foliage", sec_mat="moss", tones=(0, 1, 3, 4, 5), seed=102)
    canopy_lobe(c, 46, 26, 13, 8, main_mat="foliage", sec_mat="green", tones=(0, 1, 2, 4, 5), seed=103)
    canopy_lobe(c, 32, 22, 16, 9, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=104)
    canopy_lobe(c, 22, 14, 13, 8, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=105)
    canopy_lobe(c, 42, 15, 12, 8, main_mat="foliage", sec_mat="moss", tones=(1, 2, 3, 5, 6), seed=106)
    canopy_lobe(c, 32, 10, 13, 7, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=107)

    cleanup_confetti(c)
    c.foot_shadow(13, 61, 38, h=2, mat="ink", t=0)
    return c


def build_tree_copper_spiral_topiary(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-tree-copper-spiral-topiary (32x64, 2x4) [base v1]: Helical emerald topiary wrapped in copper warming coil."""
    c = MaterialCanvas(32, 64, ramps)
    # Riveted fluted brass pedestal urn (y=46..60)
    brass_urn(c, 16, 48, 10, 3, 11, body_mat="yellow", band_mat="orange", soil_mat="soil", fluted=True, seed=111)
    limb(c, [(16, 48), (16, 10)], 3.8, 2.4, "wood", (1, 2, 4, 5))

    # Four sculpted helical clipped emerald topiary tiers tapering upward
    canopy_lobe(c, 16, 40, 11, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=112)
    canopy_lobe(c, 15, 30, 10, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=113)
    canopy_lobe(c, 17, 20, 8, 5, main_mat="foliage", sec_mat="moss", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=114)
    canopy_lobe(c, 16, 12, 6, 5, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=115)

    # Polished helical copper warming-coil tube + brass top finial & side valve
    copper_coil(c, 16, 12, 44, 9, turns=4, pipe_mat="orange")
    tuft(c, 15, 4, 3, 3, "yellow", 5)
    tuft(c, 5, 50, 3, 2, "orange", 4)

    cleanup_confetti(c)
    c.foot_shadow(6, 61, 20, h=2, mat="ink", t=0)
    return c


def build_tree_cloche_tropical_fern(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-tree-cloche-tropical-fern (48x64, 3x4) [base v1]: Tropical tree fern rising from brass-collared glass cloche."""
    c = MaterialCanvas(48, 64, ramps)
    # Brass-collared Victorian glass cloche cylinder housing lower humid fern base (y=36..59)
    glass_cloche(c, 24, 37, 13, 4, 16, collar_mat="yellow", steam=True, seed=121)

    # Fibrous tree-fern trunk rising through cloche opening
    limb(c, [(24, 53), (24, 37), (24, 24)], 6.4, 4.5, "darkwood", (1, 2, 4, 5), bark_seed=17)
    canopy_lobe(c, 24, 46, 9, 5, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 5, 6), seed=122)
    glass_cloche_glaze(c, 24, 37, 13, 16, collar_mat="yellow")
    # Upper brass cloche collar ring gripping trunk throat
    pad_ell(c, 24.0, 37.0, 12.0, 3.2, "yellow", (2, 3, 4, 5), seed=123)
    pad_ell(c, 24.0, 37.0, 6.0, 1.8, "darkwood", (1, 2, 4), seed=124)

    # Exuberant rosette of arching emerald tropical tree-fern fronds above cloche
    canopy_lobe(c, 24, 23, 12, 7, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=125)
    for x1, y1, arch, sd in (
        (5, 26, 6.0, 126),
        (8, 15, 5.5, 127),
        (18, 7, 4.5, 128),
        (31, 7, 4.5, 129),
        (40, 15, 5.5, 130),
        (43, 27, 6.0, 131),
    ):
        palm_frond(c, 24, 22, x1, y1, arch=arch, leaflets=5, mat="foliage", hi_mat="green", drop=4, seed=sd)
    tuft(c, 11, 33, 4, 2, "coolwhite", 5)

    cleanup_confetti(c)
    c.foot_shadow(10, 61, 28, h=2, mat="ink", t=0)
    return c


def build_tree_copper_beech_autumn(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-tree-copper-beech-autumn (64x64, 4x4) [base v1]: Copper-bronze & russet autumn beech with brass trunk collar."""
    c = MaterialCanvas(64, 64, ramps)
    # Park stone curb & earth pad scattered with fallen russet/gold leaves
    pad_ell(c, 32.0, 55.0, 19.5, 5.5, "stone", (2, 3, 4, 5), seed=135)
    pad_ell(c, 32.0, 54.5, 15.5, 4.0, "soil", (1, 2, 3, 4), seed=136)
    tuft(c, 17, 54, 5, 2, "orange", 4)
    tuft(c, 41, 55, 5, 2, "yellow", 4)

    # Smooth beech trunk fitted with riveted brass collar & sap gauge
    limb(c, [(32, 54), (33, 39), (32, 25)], 7.8, 5.2, "cha", (1, 3, 5, 6), bark_seed=19)
    c.R(28, 43, 9, 4, "yellow", 4)
    c.HL(28, 43, 9, "yellow", 5)
    c.HL(28, 46, 9, "orange", 2)
    c.R(35, 43, 2, 3, "glass", 6)

    limb(c, [(30, 34), (17, 25)], 4.6, 3.0, "cha", (1, 3, 5, 6))
    limb(c, [(34, 34), (47, 26)], 4.6, 3.0, "cha", (1, 2, 4, 5))

    # Broad sculpted copper-bronze, russet-orange & golden-amber autumn beech crown
    canopy_lobe(c, 18, 26, 13, 8, main_mat="cha", sec_mat="brick", tones=(1, 2, 3, 5, 6), seed=137)
    canopy_lobe(c, 46, 27, 13, 8, main_mat="brick", sec_mat="orange", tones=(1, 2, 3, 4, 5), seed=138)
    canopy_lobe(c, 32, 22, 16, 9, main_mat="orange", sec_mat="cha", hi_mat="yellow", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=139)
    canopy_lobe(c, 22, 14, 13, 8, main_mat="orange", sec_mat="yellow", hi_mat="yellow", tones=(2, 3, 4, 4, 5), hi_tone=5, seed=140)
    canopy_lobe(c, 42, 15, 13, 8, main_mat="cha", sec_mat="orange", hi_mat="orange", tones=(2, 3, 4, 5, 6), hi_tone=5, seed=141)
    canopy_lobe(c, 32, 9, 13, 7, main_mat="orange", sec_mat="yellow", hi_mat="cream", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=142)

    cleanup_confetti(c)
    c.foot_shadow(13, 61, 38, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "sp-sp02-elder-brass-conservatory-tree": build_elder_brass_conservatory_tree,
    "sp-sp02-elder-clockwork-oak": build_elder_clockwork_oak,
    "sp-sp02-arch-iron-rose-arbor": build_arch_iron_rose_arbor,
    "sp-sp02-grove-conservatory-palm-copse": build_grove_conservatory_palm_copse,
    "sp-sp02-tree-victorian-elm-grate": build_tree_victorian_elm_grate,
    "sp-sp02-tree-copper-spiral-topiary": build_tree_copper_spiral_topiary,
    "sp-sp02-tree-cloche-tropical-fern": build_tree_cloche_tropical_fern,
    "sp-sp02-tree-copper-beech-autumn": build_tree_copper_beech_autumn,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
