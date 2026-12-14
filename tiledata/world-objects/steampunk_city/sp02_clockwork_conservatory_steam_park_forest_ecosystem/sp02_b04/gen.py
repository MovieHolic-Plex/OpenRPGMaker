#!/usr/bin/env python3
"""sp02_b04 generator: 8 Victorian barometer sundial, gaslamp post, brass apiary hive, coal brazier & 4 walkable park decals."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402
from _craft import (  # noqa: E402
    brass_urn,
    canopy_lobe,
    cleanup_confetti,
    cogwheel,
    limb,
    pad_ell,
    pressure_gauge,
    rose_clusters,
    tuft,
    water_fill_ell,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_ruin_barometer_sundial(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-ruin-barometer-sundial (32x48, 2x3): Limestone pedestal with brass gnomon sundial, glass barometer & ivy."""
    c = MaterialCanvas(32, 48, ramps)
    # Stepped carved Victorian limestone pedestal (y=18..44)
    c.box3(6, 37, 20, 3, 6, "stone", tt=5, ft=3, seed=401)
    c.post(11, 22, 38, "stone", w=10, t=5)
    c.box3(7, 17, 18, 5, 3, "stone", tt=6, ft=4, seed=402)

    # Polished 3/4 brass sundial plate + triangular gnomon fin on top plane
    pad_ell(c, 15.0, 19.0, 6.5, 2.5, "yellow", (2, 3, 4, 5), seed=403)
    c.R(14, 13, 3, 6, "yellow", 5)
    c.VL(16, 14, 5, "orange", 3)

    # Upright brass-framed glass mercury barometer column & creeping park ivy
    c.post(21, 7, 18, "yellow", w=4, t=4)
    c.VL(22, 8, 9, "glass", 6)
    c.VL(23, 10, 7, "teal", 5)
    pressure_gauge(c, 16, 28)
    canopy_lobe(c, 10, 33, 5, 5, main_mat="foliage", sec_mat="moss", tones=(1, 2, 4, 5, 6), seed=404)
    canopy_lobe(c, 22, 38, 5, 4, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=405)

    cleanup_confetti(c)
    c.foot_shadow(6, 45, 20, h=2, mat="ink", t=0)
    return c


def build_craft_gaslamp_conservatory_post(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-craft-gaslamp-conservatory-post (32x64, 2x4): Cast-iron & brass gaslamp post with warm flame & hanging basket."""
    c = MaterialCanvas(32, 64, ramps)
    # Fluted cast-iron base plinth & slender column (x=12..18, y=20..60)
    c.box3(8, 53, 14, 3, 7, "kuro", tt=4, ft=2, seed=411)
    c.HL(9, 53, 12, "yellow", 5)
    c.post(13, 18, 54, "kuro", w=4, t=4)
    c.HL(11, 34, 8, "yellow", 5)

    # Scrollwork bracket arm extending right (x=17..26, y=21) supporting floral hanging basket
    c.HL(17, 22, 9, "kuro", 5)
    c.VL(24, 22, 5, "yellow", 4)
    canopy_lobe(c, 24, 29, 5, 4, main_mat="foliage", sec_mat="green", tones=(1, 2, 4, 5, 6), seed=412)
    rose_clusters(c, [(22, 27), (25, 28)], main_mat="pink", hi_mat="white", seed=413)

    # Hexagonal brass-and-glass Victorian lantern housing glowing with warm amber-gold gas flame
    c.box3(9, 8, 12, 3, 9, "glass", tt=5, ft=4, seed=414)
    c.R(12, 11, 6, 5, "orange", 4)
    c.R(13, 12, 4, 3, "yellow", 5)
    c.box3(8, 5, 14, 3, 2, "kuro", tt=5, ft=2, seed=415)
    tuft(c, 14, 3, 3, 2, "yellow", 5)

    cleanup_confetti(c)
    c.foot_shadow(8, 61, 14, h=2, mat="ink", t=0)
    return c


def build_craft_brass_apiary_hive(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-craft-brass-apiary-hive (32x32, 2x2): Cream-wood & brass-domed apiary hive stand with golden honeycomb & bees."""
    c = MaterialCanvas(32, 32, ramps)
    # Four-legged oak stand & landing board
    c.box3(6, 22, 20, 3, 3, "wood", tt=5, ft=3, seed=421)
    c.post(7, 25, 29, "wood", w=3, t=3)
    c.post(22, 25, 29, "wood", w=3, t=2)

    # Victorian cream-painted clapboard hive supers + golden honeycomb slot
    c.box3(7, 12, 18, 4, 10, "cream", tt=5, ft=4, seed=422)
    c.HL(7, 18, 18, "cream", 2)
    c.R(12, 19, 8, 3, "yellow", 4)
    c.R(14, 20, 4, 2, "ink", 1)

    # Ribbed brass clockwork dome roof + finial + orbiting golden bees
    canopy_lobe(c, 16, 9, 10, 5, main_mat="yellow", sec_mat="orange", hi_mat="cream", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=423)
    tuft(c, 15, 3, 3, 2, "yellow", 5)
    tuft(c, 4, 11, 2, 2, "yellow", 5)
    tuft(c, 26, 13, 2, 2, "yellow", 5)

    cleanup_confetti(c)
    c.foot_shadow(6, 29, 20, h=2, mat="ink", t=0)
    return c


def build_craft_steam_brazier_planter(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-craft-steam-brazier-planter (32x32, 2x2): Cast-iron coal brazier glowing with warm embers beside copper leaf pot."""
    c = MaterialCanvas(32, 32, ramps)
    # Stone hearth base pad
    c.box3(3, 23, 26, 3, 4, "stone", tt=5, ft=3, seed=431)

    # Left ornate cast-iron coal brazier bowl with glowing orange-gold embers
    brass_urn(c, 11, 13, 7, 3, 10, body_mat="kuro", band_mat="yellow", soil_mat="red", fluted=True, seed=432)
    pad_ell(c, 11.0, 12.5, 5.5, 2.2, "orange", (2, 4, 5, 5), seed=433)
    tuft(c, 9, 11, 4, 2, "yellow", 5)

    # Right riveted copper plant pot warmed by brazier
    brass_urn(c, 23, 18, 5, 2, 6, body_mat="orange", band_mat="yellow", soil_mat="moss", fluted=False, seed=434)
    canopy_lobe(c, 23, 13, 5, 5, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=435)

    cleanup_confetti(c)
    c.foot_shadow(3, 29, 26, h=2, mat="ink", t=0)
    return c


def build_flora_gear_moss_cobble(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-flora-gear-moss-cobble (32x32, 2x2, decal) [base v1]: Park cobblestone inlaid with sunken brass gears & moss."""
    c = MaterialCanvas(32, 32, ramps)
    # Ensure all 4 16x16 cells are richly occupied; zero foot_shadow on walkable decal!
    pad_ell(c, 16.0, 16.0, 13.5, 11.5, "pavement", (1, 2, 4, 5), seed=441)
    # Individual dressed cobble blocks
    for bx, by, t in ((6, 8, 4), (13, 6, 5), (20, 8, 4), (5, 15, 4), (21, 16, 3), (8, 21, 4), (16, 22, 3)):
        c.R(bx, by, 5, 3, "stone", t)
    # Sunken brass clockwork cogwheels inlaid flush in cobbles
    cogwheel(c, 13.5, 14.5, 5.5, 4.0, mat="yellow", hub_mat="orange", teeth=8, seed=442)
    cogwheel(c, 21.5, 19.0, 3.8, 2.8, mat="orange", hub_mat="yellow", teeth=6, seed=443)
    # Velvet green moss seams & tufts across all 4 quadrants
    for mx, my, mw in ((7, 11, 4), (18, 10, 4), (8, 19, 5), (17, 23, 4)):
        tuft(c, mx, my, mw, 2, "moss", 4)
    cleanup_confetti(c)
    return c


def build_flora_copper_leaf_grate(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-flora-copper-leaf-grate (32x32, 2x2, decal): Cast-iron steam-vent grate scattered with copper-orange autumn leaves."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.0, 16.0, 14.0, 11.8, "stone", (2, 3, 4, 5), seed=450)
    c.F(5, 6, 22, 20, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "kuro", 3, s=451, scale=2))
    # Brass rim bolts & slotted cast-iron vent bars
    for gx in range(8, 25, 4):
        c.VL(gx, 7, 18, "steel", 4)
        c.VL(gx + 1, 7, 18, "kuro", 1)
    c.HL(5, 15, 22, "yellow", 4)
    c.R(6, 7, 2, 2, "yellow", 5)
    c.R(24, 7, 2, 2, "yellow", 4)
    c.R(6, 23, 2, 2, "yellow", 4)
    c.R(24, 23, 2, 2, "yellow", 3)
    # Drifted copper-orange & golden autumn leaf clusters + wisp of steam
    canopy_lobe(c, 11, 11, 6, 4, main_mat="orange", sec_mat="yellow", hi_mat="yellow", tones=(2, 3, 4, 4, 5), hi_tone=5, seed=452)
    canopy_lobe(c, 21, 20, 6, 4, main_mat="cha", sec_mat="orange", hi_mat="yellow", tones=(2, 3, 4, 5, 6), hi_tone=5, seed=453)
    tuft(c, 8, 21, 4, 2, "yellow", 5)
    tuft(c, 19, 9, 4, 2, "coolwhite", 5)
    cleanup_confetti(c)
    return c


def build_water_steam_condensate_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-water-steam-condensate-puddle (32x32, 2x2, decal): Blue condensate puddle with crimson rose petals & copper joint."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.5, 16.5, 13.0, 10.5, "stone", (1, 2, 3, 4), seed=461)
    water_fill_ell(c, 16.5, 16.5, 10.8, 8.2, water_mat="blue", hi_mat="teal", seed=462)
    # Corner exposed copper steam-pipe elbow joint leaking warm condensate
    limb(c, [(4, 7), (10, 9), (11, 13)], 3.2, 2.6, "orange", (2, 3, 4, 5))
    c.R(8, 7, 3, 3, "yellow", 5)
    # Floating crimson & pink rose petals across puddle
    for px, py, mat, t in ((13, 12, "red", 4), (20, 14, "pink", 5), (11, 19, "pink", 4), (19, 20, "red", 4), (22, 10, "pink", 5)):
        tuft(c, px, py, 3, 2, mat, t)
    cleanup_confetti(c)
    return c


def build_flora_parterre_clover_tiles(ramps: PaletteRamps) -> MaterialCanvas:
    """sp-sp02-flora-parterre-clover-tiles (48x32, 3x2, decal): Stone-and-brick mosaic floor tiles bordered by green clover tufts."""
    c = MaterialCanvas(48, 32, ramps)
    pad_ell(c, 24.0, 16.0, 21.5, 13.0, "moss", (1, 2, 3, 4), seed=471)
    # Victorian conservatory checkerboard brick & cream-limestone mosaic diamond/tile inlay
    c.F(
        7,
        6,
        34,
        20,
        lambda wx, wy, lx, ly: (
            ("cream", 5 if ((lx // 6 + ly // 4) % 3 == 0) else 4)
            if ((lx // 6 + ly // 4) % 2 == 0)
            else ("brick", 4 if (lx % 6 < 4) else 3)
        ),
    )
    # Brass mosaic border strip & central medallion
    c.HL(7, 6, 34, "yellow", 4)
    c.HL(7, 25, 34, "yellow", 3)
    pad_ell(c, 24.0, 16.0, 5.5, 3.8, "yellow", (2, 3, 4, 5), seed=472)
    # Soft green lawn clover tufts encroaching corners across all 6 cells
    for cx, cy, sd in ((8, 8, 473), (40, 8, 474), (9, 23, 475), (39, 23, 476), (24, 6, 477)):
        canopy_lobe(c, cx, cy, 5, 3, main_mat="lawn", sec_mat="foliage", hi_mat="green", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=sd)
    cleanup_confetti(c)
    return c


BUILDERS = {
    "sp-sp02-ruin-barometer-sundial": build_ruin_barometer_sundial,
    "sp-sp02-craft-gaslamp-conservatory-post": build_craft_gaslamp_conservatory_post,
    "sp-sp02-craft-brass-apiary-hive": build_craft_brass_apiary_hive,
    "sp-sp02-craft-steam-brazier-planter": build_craft_steam_brazier_planter,
    "sp-sp02-flora-gear-moss-cobble": build_flora_gear_moss_cobble,
    "sp-sp02-flora-copper-leaf-grate": build_flora_copper_leaf_grate,
    "sp-sp02-water-steam-condensate-puddle": build_water_steam_condensate_puddle,
    "sp-sp02-flora-parterre-clover-tiles": build_flora_parterre_clover_tiles,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
