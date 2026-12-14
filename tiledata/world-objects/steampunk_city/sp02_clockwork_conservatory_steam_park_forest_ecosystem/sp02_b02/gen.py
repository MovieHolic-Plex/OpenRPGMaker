#!/usr/bin/env python3
"""sp02_b02 generator: 8 Victorian rose standard, steam willow, hawthorn, cycad, topiary trio & planters."""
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
    cleanup_confetti,
    cogwheel,
    limb,
    pad_ell,
    palm_frond,
    pressure_gauge,
    rose_clusters,
    tuft,
    victorian_planter,
    weeping_strands,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_tree_brass_rose_standard(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-tree-brass-rose-standard (48x48, 3x3) [base v1]: Standard rose tree in banded brass pedestal urn."""
    c = MaterialCanvas(48, 48, ramps)
    # Banded Victorian brass pedestal urn on stone plinth (y=31..44)
    c.box3(13, 40, 22, 3, 4, "stone", tt=5, ft=3, seed=201)
    brass_urn(c, 24, 32, 11, 3, 9, body_mat="yellow", band_mat="orange", soil_mat="moss", fluted=True, seed=202)

    # Straight standard rose stem + brass support stake
    limb(c, [(24, 32), (24, 17)], 3.8, 2.8, "wood", (1, 2, 4, 5))
    c.VL(22, 19, 13, "yellow", 4)

    # Lush globular emerald & crimson-rose standard crown
    canopy_lobe(c, 16, 17, 9, 7, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=203)
    canopy_lobe(c, 32, 18, 9, 7, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 4, 5), seed=204)
    canopy_lobe(c, 24, 13, 12, 8, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=205)
    rose_clusters(
        c,
        [(13, 15), (19, 10), (26, 9), (32, 14), (22, 16), (16, 20), (29, 19)],
        main_mat="red",
        hi_mat="pink",
        seed=206,
    )
    tuft(c, 16, 32, 3, 2, "pink", 4)

    cleanup_confetti(c)
    c.foot_shadow(12, 45, 24, h=2, mat="ink", t=0)
    return c


def build_tree_weeping_steam_willow(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-tree-weeping-steam-willow (64x64, 4x4): Weeping park willow beside copper steam-condenser pipe stone."""
    c = MaterialCanvas(64, 64, ramps)
    # Waterside mossy stone bank + copper steam-condenser pipe & vent on lower right
    pad_ell(c, 32.0, 55.0, 22.0, 5.5, "stone", (2, 3, 4, 5), seed=211)
    pad_ell(c, 29.0, 54.0, 17.0, 4.2, "moss", (1, 2, 3, 4), seed=212)
    c.cyl3(47, 46, 5, 2, 9, "orange", top_t=5, seed=213)
    c.HL(43, 50, 8, "yellow", 5)
    tuft(c, 46, 42, 4, 3, "coolwhite", 5)

    # Graceful leaning willow trunk & sweeping boughs
    limb(c, [(28, 54), (26, 38), (29, 24)], 7.8, 5.0, "wood", (1, 2, 4, 5), bark_seed=21)
    limb(c, [(27, 31), (16, 22)], 4.5, 2.8, "wood", (1, 3, 4, 5))
    limb(c, [(31, 31), (45, 23)], 4.5, 2.8, "wood", (1, 2, 3, 5))

    # Back willow crown + cascading emerald weeping bough curtains
    canopy_lobe(c, 19, 21, 13, 8, main_mat="foliage", sec_mat="green", tones=(0, 1, 2, 4, 5), seed=214)
    canopy_lobe(c, 44, 22, 13, 8, main_mat="foliage", sec_mat="teal", tones=(0, 1, 2, 4, 5), seed=215)
    weeping_strands(c, 18, 24, 11, 22, mat="foliage", tip_mat="green", count=8, seed=216)
    weeping_strands(c, 44, 25, 11, 20, mat="foliage", tip_mat="teal", count=8, seed=217)
    weeping_strands(c, 31, 26, 9, 19, mat="green", tip_mat="foliage", count=7, seed=218)

    # Upper sunlit dome overlapping weeping curtain tops
    canopy_lobe(c, 23, 14, 13, 8, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=219)
    canopy_lobe(c, 40, 15, 13, 8, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=220)
    canopy_lobe(c, 31, 10, 14, 7, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=221)

    cleanup_confetti(c)
    c.foot_shadow(11, 61, 42, h=2, mat="ink", t=0)
    return c


def build_tree_gilded_hawthorn(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-tree-gilded-hawthorn (48x64, 3x4): Flowering cream-white hawthorn inside wrought-iron & brass tree guard."""
    c = MaterialCanvas(48, 64, ramps)
    pad_ell(c, 24.0, 55.5, 15.0, 4.5, "stone", (2, 3, 4, 5), seed=225)
    pad_ell(c, 24.0, 55.0, 11.5, 3.2, "moss", (1, 2, 3, 4), seed=226)

    # Gnarled hawthorn trunk
    limb(c, [(24, 54), (23, 38), (24, 25)], 6.2, 4.2, "wood", (1, 2, 4, 5), bark_seed=23)
    limb(c, [(22, 33), (13, 25)], 3.8, 2.5, "wood", (1, 3, 4, 5))
    limb(c, [(26, 33), (35, 26)], 3.8, 2.5, "wood", (1, 2, 3, 5))

    # Victorian wrought-iron & brass cage tree-guard encircling lower trunk (y=41..57)
    for gx in (15, 19, 24, 29, 33):
        c.VL(gx, 42, 14, "kuro", 4 if gx <= 24 else 2)
        c.P(gx, 41, "yellow", 5)
    c.HL(14, 44, 20, "yellow", 5)
    c.HL(14, 52, 20, "yellow", 4)

    # Emerald hawthorn canopy crowned with abundant cream-white May blossom clusters
    canopy_lobe(c, 14, 26, 10, 8, main_mat="foliage", sec_mat="cream", hi_mat="white", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=227)
    canopy_lobe(c, 34, 27, 10, 8, main_mat="foliage", sec_mat="cream", tones=(1, 2, 3, 4, 5), seed=228)
    canopy_lobe(c, 24, 21, 14, 9, main_mat="foliage", sec_mat="green", hi_mat="cream", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=229)
    canopy_lobe(c, 19, 13, 11, 7, main_mat="cream", sec_mat="foliage", hi_mat="white", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=230)
    canopy_lobe(c, 29, 14, 11, 7, main_mat="foliage", sec_mat="cream", hi_mat="white", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=231)
    for bx, by in ((11, 23), (17, 11), (25, 9), (32, 13), (22, 18), (34, 24)):
        tuft(c, bx, by, 4, 2, "white", 6)

    cleanup_confetti(c)
    c.foot_shadow(10, 61, 28, h=2, mat="ink", t=0)
    return c


def build_tree_cycad_brass_tub(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-tree-cycad-brass-tub (48x48, 3x3): Conservatory cycad palm in riveted oak-and-brass stave tub."""
    c = MaterialCanvas(48, 48, ramps)
    # Chunky riveted oak-stave & brass-hooped tub (y=29..44)
    brass_urn(c, 24, 31, 13, 4, 12, body_mat="wood", band_mat="yellow", soil_mat="soil", fluted=True, seed=235)
    c.HL(12, 31, 24, "yellow", 5)

    # Pineapple-textured squat cycad caudex trunk
    canopy_lobe(c, 24, 26, 7, 6, main_mat="cedar", sec_mat="wood", hi_mat="orange", tones=(1, 2, 3, 4, 5), hi_tone=4, seed=236)

    # Stiff radiating rosette of arching emerald cycad fronds
    canopy_lobe(c, 24, 19, 11, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=237)
    for x1, y1, arch, sd in (
        (4, 22, 6.0, 238),
        (7, 12, 5.5, 239),
        (17, 5, 4.0, 240),
        (31, 5, 4.0, 241),
        (41, 12, 5.5, 242),
        (44, 23, 6.0, 243),
        (13, 27, 4.0, 244),
        (35, 27, 4.0, 245),
    ):
        palm_frond(c, 24, 21, x1, y1, arch=arch, leaflets=5, mat="foliage", hi_mat="green", drop=4, seed=sd)

    cleanup_confetti(c)
    c.foot_shadow(11, 45, 26, h=2, mat="ink", t=0)
    return c


def build_grove_topiary_gear_trio(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-grove-topiary-gear-trio (64x48, 4x3): Parterre trio of sphere & cone topiaries + brass gauge post."""
    c = MaterialCanvas(64, 48, ramps)
    victorian_planter(c, 5, 32, 54, 5, 7, body_mat="stone", band_mat="yellow", pipe_mat="orange", soil_mat="moss", seed=251)

    # Central tall cone topiary (x=30)
    limb(c, [(30, 34), (30, 12)], 3.4, 2.2, "wood", (1, 2, 4, 5))
    canopy_lobe(c, 30, 25, 10, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=252)
    canopy_lobe(c, 30, 17, 8, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=253)
    canopy_lobe(c, 30, 10, 5, 5, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=254)

    # Left double-sphere boxwood topiary (x=14)
    limb(c, [(14, 34), (14, 16)], 3.0, 2.2, "wood", (1, 2, 4, 5))
    canopy_lobe(c, 14, 26, 8, 6, main_mat="foliage", sec_mat="moss", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=255)
    canopy_lobe(c, 14, 16, 6, 5, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=256)

    # Right clipped globe topiary (x=49) + brass pressure-gauge & gear post (x=40)
    c.post(40, 17, 34, "yellow", w=3, t=4)
    pressure_gauge(c, 41, 16)
    cogwheel(c, 41.0, 28.0, 3.8, 2.8, mat="orange", hub_mat="yellow", teeth=6, seed=257)

    limb(c, [(50, 34), (50, 21)], 3.0, 2.2, "wood", (1, 2, 4, 5))
    canopy_lobe(c, 50, 23, 8, 7, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=258)

    cleanup_confetti(c)
    c.foot_shadow(5, 45, 54, h=2, mat="ink", t=0)
    return c


def build_bush_steam_orchid_planter(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-bush-steam-orchid-planter (32x32, 2x2) [base v1]: Copper-piped steam planter with pink-and-cream orchids."""
    c = MaterialCanvas(32, 32, ramps)
    victorian_planter(c, 3, 19, 26, 4, 6, body_mat="brick", band_mat="yellow", pipe_mat="orange", soil_mat="moss", seed=261)
    # Broad tropical orchid leaves
    canopy_lobe(c, 11, 15, 8, 5, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=262)
    canopy_lobe(c, 21, 15, 8, 5, main_mat="green", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=263)
    # Arching orchid flower spikes with pink & cream tropical blooms
    limb(c, [(13, 16), (10, 7)], 2.4, 2.0, "green", (2, 3, 4, 5))
    limb(c, [(19, 16), (22, 6)], 2.4, 2.0, "green", (2, 3, 4, 5))
    for ox, oy, m1, m2 in ((7, 6, "pink", "white"), (13, 5, "pink", "cream"), (19, 5, "cream", "pink"), (23, 8, "pink", "white"), (15, 10, "pink", "white")):
        tuft(c, ox, oy, 4, 3, m1, 5)
        c.R(ox + 1, oy + 1, 2, 2, m2, 6 if m2 == "white" else 5)

    cleanup_confetti(c)
    c.foot_shadow(3, 29, 26, h=2, mat="ink", t=0)
    return c


def build_bush_victorian_boxwood_hedge(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-bush-victorian-boxwood-hedge (48x32, 3x2) [base v1]: Clipped boxwood hedge with cast-iron finials & stone curb."""
    c = MaterialCanvas(48, 32, ramps)
    # Dressed limestone curb base (y=21..28)
    victorian_planter(c, 3, 21, 42, 4, 4, body_mat="stone", band_mat="yellow", pipe_mat=None, soil_mat="moss", seed=271)
    # Crisp 3/4 clipped rectangular emerald boxwood hedge block with 6px visible top plane!
    c.box3(7, 8, 34, 6, 9, "foliage", tt=5, ft=3, seed=272)
    canopy_lobe(c, 16, 13, 10, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=273)
    canopy_lobe(c, 32, 13, 10, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=274)
    c.HL(9, 9, 30, "foliage", 6)

    # Left & right Victorian cast-iron corner posts with gilded brass spear finials
    c.post(4, 7, 23, "kuro", w=3, t=4)
    c.post(41, 7, 23, "kuro", w=3, t=3)
    tuft(c, 4, 4, 3, 3, "yellow", 5)
    tuft(c, 41, 4, 3, 3, "yellow", 4)

    cleanup_confetti(c)
    c.foot_shadow(3, 29, 42, h=2, mat="ink", t=0)
    return c


def build_bush_hydrangea_iron_urn(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-bush-hydrangea-iron-urn (32x32, 2x2): Fluted cast-iron park urn overflowing with sky-blue hydrangeas."""
    c = MaterialCanvas(32, 32, ramps)
    c.box3(8, 25, 16, 2, 3, "stone", tt=5, ft=3, seed=281)
    brass_urn(c, 16, 18, 10, 3, 8, body_mat="kuro", band_mat="yellow", soil_mat="moss", fluted=True, seed=282)

    # Deep-green hydrangea foliage skirt + rounded sky-blue & periwinkle bloom pom-poms
    canopy_lobe(c, 16, 15, 11, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=283)
    canopy_lobe(c, 11, 11, 7, 5, main_mat="blue", sec_mat="glass", hi_mat="coolwhite", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=284)
    canopy_lobe(c, 21, 12, 7, 5, main_mat="blue", sec_mat="teal", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=285)
    canopy_lobe(c, 16, 8, 8, 5, main_mat="blue", sec_mat="glass", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=286)

    cleanup_confetti(c)
    c.foot_shadow(7, 29, 18, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "sp-sp02-tree-brass-rose-standard": build_tree_brass_rose_standard,
    "sp-sp02-tree-weeping-steam-willow": build_tree_weeping_steam_willow,
    "sp-sp02-tree-gilded-hawthorn": build_tree_gilded_hawthorn,
    "sp-sp02-tree-cycad-brass-tub": build_tree_cycad_brass_tub,
    "sp-sp02-grove-topiary-gear-trio": build_grove_topiary_gear_trio,
    "sp-sp02-bush-steam-orchid-planter": build_bush_steam_orchid_planter,
    "sp-sp02-bush-victorian-boxwood-hedge": build_bush_victorian_boxwood_hedge,
    "sp-sp02-bush-hydrangea-iron-urn": build_bush_hydrangea_iron_urn,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
