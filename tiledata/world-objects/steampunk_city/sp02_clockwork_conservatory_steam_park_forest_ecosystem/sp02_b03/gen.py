#!/usr/bin/env python3
"""sp02_b03 generator: 8 Victorian fern rosette, rose trellis, cherub steam fountain, lily pond, trough, gear rock, grafted stump & aether bell-jar."""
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
    glass_cloche,
    glass_cloche_glaze,
    limb,
    pad_ell,
    palm_frond,
    pressure_gauge,
    rose_clusters,
    tuft,
    victorian_planter,
    water_fill_ell,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_fern_conservatory_fronds(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-fern-conservatory-fronds (32x32, 2x2): Rosette of arching fern fronds in brick-and-brass floor ring."""
    c = MaterialCanvas(32, 32, ramps)
    brass_urn(c, 16, 22, 11, 3, 6, body_mat="brick", band_mat="yellow", soil_mat="moss", fluted=False, seed=301)
    canopy_lobe(c, 16, 17, 9, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=302)
    for x1, y1, arch, sd in (
        (3, 18, 4.5, 303),
        (5, 9, 4.0, 304),
        (13, 4, 3.0, 305),
        (21, 4, 3.0, 306),
        (28, 10, 4.0, 307),
        (29, 19, 4.5, 308),
    ):
        palm_frond(c, 16, 18, x1, y1, arch=arch, leaflets=4, mat="foliage", hi_mat="green", drop=3, seed=sd)
    cleanup_confetti(c)
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def build_bush_crimson_rose_trellis(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-bush-crimson-rose-trellis (48x32, 3x2): Wrought-iron & brass fan-trellis covered in crimson tea roses."""
    c = MaterialCanvas(48, 32, ramps)
    victorian_planter(c, 5, 20, 38, 4, 5, body_mat="stone", band_mat="yellow", pipe_mat="orange", soil_mat="soil", seed=311)

    # Wrought-iron & brass fan-trellis ribs spreading upward from planter
    for x1, mat, t in ((7, "kuro", 4), (15, "yellow", 5), (24, "kuro", 4), (33, "yellow", 4), (41, "kuro", 3)):
        limb(c, [(24, 21), (x1, 4)], 2.2, 2.0, mat, (1, 2, t, t))
    c.HL(9, 8, 30, "yellow", 5)
    c.HL(11, 14, 26, "kuro", 4)

    # Rich emerald climbing rose foliage + crimson & pink rose blooms
    canopy_lobe(c, 15, 14, 10, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=312)
    canopy_lobe(c, 33, 14, 10, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 4, 5), seed=313)
    canopy_lobe(c, 24, 10, 12, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=314)
    rose_clusters(
        c,
        [(10, 12), (17, 7), (24, 6), (31, 8), (36, 13), (20, 14), (28, 15)],
        main_mat="red",
        hi_mat="pink",
        seed=315,
    )
    cleanup_confetti(c)
    c.foot_shadow(5, 29, 38, h=2, mat="ink", t=0)
    return c


def build_water_brass_steam_fountain(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-water-brass-steam-fountain (64x64, 4x4): Multi-tiered brass cherub steam-fountain in octagonal stone basin."""
    c = MaterialCanvas(64, 64, ramps)
    # Lower octagonal dressed-stone fountain basin (y=36..59) with wide 3/4 water surface
    c.cyl3(32, 42, 26, 11, 10, "stone", top_t=5, seed=321)
    pad_ell(c, 32.0, 42.0, 26.0, 11.0, "stone", (2, 4, 5, 6), seed=322)
    water_fill_ell(c, 32.0, 42.5, 22.0, 8.8, water_mat="blue", hi_mat="teal", seed=323)
    # Riveted brass trim band & copper steam feed valves around stone curb
    c.HL(14, 54, 36, "yellow", 5)
    cogwheel(c, 14.0, 52.0, 3.5, 2.5, mat="orange", hub_mat="yellow", teeth=6, seed=324)
    cogwheel(c, 50.0, 52.0, 3.5, 2.5, mat="orange", hub_mat="yellow", teeth=6, seed=325)

    # Central brass pedestal column + mid-tier gilded bowl (y=24..42)
    c.post(29, 25, 43, "yellow", w=6, t=4)
    brass_urn(c, 32, 25, 14, 5, 6, body_mat="yellow", band_mat="orange", soil_mat="blue", fluted=True, seed=326)
    water_fill_ell(c, 32.0, 25.0, 11.5, 3.8, water_mat="blue", hi_mat="glass", seed=327)

    # Vertical cascading blue-white water curtains (>=8px vertical columns!)
    for wx in (21, 31, 41):
        c.R(wx, 29, 3, 12, "blue", 4)
        c.VL(wx + 1, 29, 12, "glass", 6)
        tuft(c, wx - 1, 40, 5, 2, "coolwhite", 5)

    # Gilded brass cherub statue & top steam/water plume (y=5..24)
    c.post(30, 13, 25, "yellow", w=4, t=5)
    canopy_lobe(c, 32, 14, 6, 4, main_mat="yellow", sec_mat="cream", hi_mat="cream", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=328)
    tuft(c, 30, 9, 4, 4, "yellow", 5)
    # Sparkling water jet + warm steam puffs at fountain crown
    c.R(31, 4, 3, 6, "glass", 6)
    tuft(c, 25, 6, 4, 3, "coolwhite", 5)
    tuft(c, 36, 6, 4, 3, "coolwhite", 5)

    cleanup_confetti(c)
    c.foot_shadow(7, 61, 50, h=2, mat="ink", t=0)
    return c


def build_water_condenser_lily_pond(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-water-condenser-lily-pond (64x48, 4x3): Warm steam-condenser lily pond with copper pipes, lilypads & lotus."""
    c = MaterialCanvas(64, 48, ramps)
    # Carved stone pond coaming (y=13..43)
    c.box3(4, 14, 56, 20, 9, "stone", tt=5, ft=3, seed=331)
    c.HL(6, 37, 52, "yellow", 4)
    water_fill_ell(c, 33.0, 24.0, 23.0, 8.8, water_mat="blue", hi_mat="teal", seed=332)

    # Top-left copper steam-condenser header, brass pressure gauge & pouring warm water stream
    c.cyl3(13, 6, 6, 2, 10, "orange", top_t=5, seed=333)
    pressure_gauge(c, 13, 11)
    c.R(12, 16, 3, 8, "teal", 4)
    c.VL(13, 16, 8, "glass", 6)
    tuft(c, 10, 23, 6, 2, "coolwhite", 5)
    tuft(c, 19, 5, 4, 3, "coolwhite", 5)

    # Giant Victoria amazonica green lilypads & pink lotus blooms
    for lx, ly, lrx in ((27.0, 23.0, 5.5), (43.0, 26.0, 6.0), (36.0, 19.5, 4.5)):
        pad_ell(c, lx, ly, lrx, 2.8, "foliage", (2, 3, 5, 6), seed=334)
    rose_clusters(c, [(26, 20), (42, 23)], main_mat="pink", hi_mat="white", seed=335)

    cleanup_confetti(c)
    c.foot_shadow(5, 44, 54, h=2, mat="ink", t=0)
    return c


def build_water_copper_spout_trough(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-water-copper-spout-trough (48x32, 3x2): Riveted stone-and-copper trough fed by brass wheel-valve spout."""
    c = MaterialCanvas(48, 32, ramps)
    # Stone & copper-banded conservatory watering trough (y=15..28)
    victorian_planter(c, 5, 15, 38, 6, 7, body_mat="stone", band_mat="orange", pipe_mat="yellow", soil_mat="blue", seed=341)
    water_fill_ell(c, 25.0, 18.0, 15.0, 2.4, water_mat="blue", hi_mat="teal", seed=342)

    # Left upright copper standpipe + crimson/brass wheel-valve + streaming blue water jet
    c.post(10, 4, 17, "orange", w=4, t=4)
    c.HL(12, 6, 8, "orange", 5)
    cogwheel(c, 9.0, 9.0, 3.5, 3.0, mat="red", hub_mat="yellow", teeth=6, seed=343)
    c.R(18, 7, 3, 11, "blue", 4)
    c.VL(19, 7, 11, "glass", 6)
    tuft(c, 17, 17, 5, 2, "coolwhite", 5)

    cleanup_confetti(c)
    c.foot_shadow(5, 29, 38, h=2, mat="ink", t=0)
    return c


def build_rock_mossy_gear_outcrop(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-rock-mossy-gear-outcrop (48x32, 3x2): Mossy limestone boulder outcrop enveloping antique brass gearwheel."""
    c = MaterialCanvas(48, 32, ramps)
    pad_ell(c, 24.0, 24.5, 19.5, 4.8, "moss", (1, 2, 3, 4), seed=351)

    # Large antique brass-and-iron clockwork gearwheel wedged at 3/4 angle
    cogwheel(c, 29.0, 15.0, 10.0, 7.2, mat="yellow", hub_mat="orange", teeth=10, seed=352)

    # Sculpted park limestone boulders partially enveloping gear lower-left & lower-right
    canopy_lobe(c, 16, 17, 11, 8, main_mat="stone", sec_mat="flagstone", hi_mat="concrete", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=353)
    canopy_lobe(c, 35, 21, 8, 5, main_mat="stone", sec_mat="flagstone", tones=(1, 2, 3, 4, 5), seed=354)
    # Velvet emerald moss caps draping rock & gear rim
    canopy_lobe(c, 16, 12, 8, 4, main_mat="moss", sec_mat="foliage", hi_mat="foliage", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=355)
    tuft(c, 26, 21, 5, 3, "moss", 4)

    cleanup_confetti(c)
    c.foot_shadow(5, 29, 38, h=2, mat="ink", t=0)
    return c


def build_stump_brass_grafted_oak(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-stump-brass-grafted-oak (32x32, 2x2): Oak stump capped with riveted brass pressure plate, glass sap gauge & sprouts."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.0, 25.0, 13.0, 4.0, "moss", (1, 2, 3, 4), seed=361)
    # Gnarled oak stump body + root flares
    c.cyl3(16, 13, 9, 4, 11, "wood", top_t=5, seed=362)
    limb(c, [(9, 22), (4, 26)], 3.8, 2.2, "wood", (1, 2, 4, 5))
    limb(c, [(23, 22), (28, 26)], 3.8, 2.2, "darkwood", (1, 2, 3, 4))

    # Riveted brass pressure cap plate over cut top + vertical glass sap gauge tube
    pad_ell(c, 16.0, 13.0, 8.2, 3.4, "yellow", (2, 3, 4, 5), seed=363)
    c.R(14, 5, 4, 8, "glass", 5)
    c.VL(15, 6, 6, "teal", 5)
    c.HL(13, 5, 6, "yellow", 5)

    # Fresh emerald oak shoots sprouting from stump side
    canopy_lobe(c, 8, 13, 5, 4, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=364)
    tuft(c, 22, 16, 4, 3, "foliage", 5)

    cleanup_confetti(c)
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def build_fungi_glow_aether_belljar(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-fungi-glow-aether-belljar (32x32, 2x2): Brass-rimmed specimen bell-jar sheltering glowing cyan-teal aether mushrooms."""
    c = MaterialCanvas(32, 32, ramps)
    glass_cloche(c, 16, 6, 10, 3, 17, collar_mat="yellow", steam=False, seed=371)

    # Three glowing cyan-teal aether mushrooms inside glass bell-jar
    for sx, sy0, sy1, crx, cry, sd in ((12, 22, 14, 4, 3, 372), (20, 22, 16, 4, 3, 373), (16, 22, 11, 5, 4, 374)):
        limb(c, [(sx, sy0), (sx, sy1)], 2.8, 2.2, "cream", (2, 3, 5, 6))
        canopy_lobe(c, sx, sy1, crx, cry, main_mat="teal", sec_mat="glass", hi_mat="coolwhite", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=sd)
    glass_cloche_glaze(c, 16, 6, 10, 17, collar_mat="yellow")

    cleanup_confetti(c)
    c.foot_shadow(6, 29, 20, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "sp-sp02-fern-conservatory-fronds": build_fern_conservatory_fronds,
    "sp-sp02-bush-crimson-rose-trellis": build_bush_crimson_rose_trellis,
    "sp-sp02-water-brass-steam-fountain": build_water_brass_steam_fountain,
    "sp-sp02-water-condenser-lily-pond": build_water_condenser_lily_pond,
    "sp-sp02-water-copper-spout-trough": build_water_copper_spout_trough,
    "sp-sp02-rock-mossy-gear-outcrop": build_rock_mossy_gear_outcrop,
    "sp-sp02-stump-brass-grafted-oak": build_stump_brass_grafted_oak,
    "sp-sp02-fungi-glow-aether-belljar": build_fungi_glow_aether_belljar,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
