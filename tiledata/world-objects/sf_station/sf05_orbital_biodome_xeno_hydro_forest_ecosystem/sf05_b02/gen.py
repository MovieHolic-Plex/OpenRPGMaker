#!/usr/bin/env python3
"""sf05_b02 generator: 8 orbital xeno-coral bonsai, cryo-pine, nebula maple, spore thicket & bio-pods."""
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
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_tree_xeno_coral_bonsai(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-tree-xeno-coral-bonsai (48x48, 3x3) [base v1]: Pink-and-cyan xeno-coral bonsai in white planter."""
    c = MaterialCanvas(48, 48, ramps)
    orbital_rect_planter(
        c, 7, 33, 34, 5, 6,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="teal", seed=201,
    )
    # Sculpted S-curve coral trunk & branches
    limb(c, [(24, 35), (19, 26), (24, 18)], 6.0, 4.0, "brick", (1, 2, 4, 5), bark_seed=21)
    limb(c, [(20, 26), (12, 20)], 4.0, 2.6, "brick", (1, 3, 4, 5))
    limb(c, [(23, 22), (35, 18)], 4.0, 2.6, "brick", (1, 2, 3, 5))

    # Pink-and-cyan xeno-coral canopy pads
    canopy_lobe(c, 13, 19, 10, 6, main_mat="pink", sec_mat="red", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=202)
    canopy_lobe(c, 35, 19, 10, 6, main_mat="teal", sec_mat="pink", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=203)
    canopy_lobe(c, 24, 12, 13, 7, main_mat="pink", sec_mat="teal", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=204)
    tuft(c, 13, 34, 4, 2, "teal", 5)
    tuft(c, 30, 34, 4, 2, "pink", 4)
    cleanup_confetti(c)
    c.foot_shadow(7, 45, 34, h=2, mat="ink", t=0)
    return c


def build_tree_cryo_pine_pod(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-tree-cryo-pine-pod (48x64, 3x4): Tiered blue-teal & frost-white orbital conifer in cryo pod."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_pod_ring(
        c, 24, 50, 15, 4, 8,
        body_mat="tile", trim_mat="steel", led_mat="glass", soil_mat="coolwhite", seed=211,
    )
    limb(c, [(24, 50), (24, 14)], 5.6, 3.0, "darkwood", (1, 2, 4, 5), bark_seed=22)

    # Four tiered conical blue-teal & frost-white conifer skirts (bottom to top)
    canopy_lobe(c, 24, 38, 16, 7, main_mat="teal", sec_mat="blue", hi_mat="coolwhite", tones=(0, 1, 3, 4, 5), hi_tone=5, seed=212)
    canopy_lobe(c, 24, 29, 14, 7, main_mat="teal", sec_mat="blue", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=213)
    canopy_lobe(c, 24, 20, 11, 6, main_mat="blue", sec_mat="teal", hi_mat="coolwhite", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=214)
    canopy_lobe(c, 24, 11, 8, 6, main_mat="teal", sec_mat="glass", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=215)

    # Crisp frost-white snow caps on upper-left bough shelves
    for fx, fy, fw in ((13, 35, 5), (15, 26, 5), (18, 17, 4), (20, 8, 4)):
        tuft(c, fx, fy, fw, 2, "white", 6)
    cleanup_confetti(c)
    c.foot_shadow(9, 61, 30, h=2, mat="ink", t=0)
    return c


def build_tree_crimson_nebula_maple(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-tree-crimson-nebula-maple (48x48, 3x3): Crimson-and-rose nebula maple in brushed-platinum ring."""
    c = MaterialCanvas(48, 48, ramps)
    orbital_pod_ring(
        c, 24, 34, 15, 4, 7,
        body_mat="coolwhite", trim_mat="steel", led_mat="teal", soil_mat="moss", seed=221,
    )
    limb(c, [(24, 35), (23, 25), (24, 17)], 5.8, 3.8, "wood", (1, 2, 4, 5), bark_seed=23)
    limb(c, [(22, 25), (13, 19)], 3.8, 2.5, "wood", (1, 3, 4, 5))
    limb(c, [(26, 25), (35, 19)], 3.8, 2.5, "wood", (1, 2, 3, 5))

    canopy_lobe(c, 13, 19, 10, 7, main_mat="maple", sec_mat="red", hi_mat="pink", tones=(1, 2, 3, 4, 5), hi_tone=4, seed=222)
    canopy_lobe(c, 35, 20, 10, 7, main_mat="maple", sec_mat="red", tones=(0, 1, 3, 4, 5), seed=223)
    canopy_lobe(c, 24, 16, 13, 8, main_mat="red", sec_mat="maple", hi_mat="pink", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=224)
    canopy_lobe(c, 22, 9, 12, 6, main_mat="red", sec_mat="pink", hi_mat="pink", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=225)

    tuft(c, 14, 33, 4, 2, "red", 4)
    tuft(c, 29, 34, 4, 2, "maple", 4)
    cleanup_confetti(c)
    c.foot_shadow(9, 45, 30, h=2, mat="ink", t=0)
    return c


def build_grove_xeno_spore_thicket(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-grove-xeno-spore-thicket (64x48, 4x3): Xenobotany cluster of spore-fronds, crystals & ferns."""
    c = MaterialCanvas(64, 48, ramps)
    orbital_rect_planter(
        c, 5, 33, 54, 5, 6,
        body_mat="steel", rim_mat="white", trim_mat="kuro", soil_mat="moss", led_mat="teal", seed=231,
    )
    # Seafoam xeno-fern frond base fans
    palm_frond_plate(c, 20, 34, 5, 21, 5.0, 3.2, mat="teal", hi_mat="green", seed=232)
    palm_frond_plate(c, 44, 34, 59, 22, 5.0, 3.2, mat="foliage", hi_mat="teal", seed=233)
    canopy_lobe(c, 32, 29, 16, 7, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=234)

    # Left-center sapphire crystal spires
    crystal_spire(c, 20, 34, 14, 9, 4.4, mat="blue", hi_mat="glass", core_mat="teal")
    crystal_spire(c, 27, 34, 26, 6, 4.8, mat="navy", hi_mat="blue", core_mat="teal")

    # Right-center spiral alien spore stalks & glowing pink-orange spore crowns
    limb(c, [(41, 34), (39, 22), (41, 13)], 4.6, 3.2, "brick", (1, 2, 4, 5), bark_seed=24, spiral=True)
    limb(c, [(49, 34), (52, 24), (53, 17)], 4.0, 2.8, "brick", (1, 2, 4, 5), bark_seed=25, spiral=True)
    canopy_lobe(c, 41, 11, 8, 6, main_mat="pink", sec_mat="orange", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=235)
    canopy_lobe(c, 53, 16, 7, 5, main_mat="orange", sec_mat="pink", hi_mat="orange", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=236)

    cleanup_confetti(c)
    c.foot_shadow(5, 45, 54, h=2, mat="ink", t=0)
    return c


def build_bush_glow_plasma_kelp(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-bush-glow-plasma-kelp (32x48, 2x3) [base v1]: Cylindrical glass bio-tank with glowing plasma-kelp."""
    c = MaterialCanvas(32, 48, ramps)
    orbital_pod_ring(
        c, 16, 37, 12, 3, 6,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="steel", seed=241,
    )
    bio_glass_column(
        c, 16, 8, 10, 3, 28,
        glass_mat="glass", cap_mat="white", trim_mat="steel", core_mat="teal", seed=242,
    )
    # Swaying emerald & cyan glowing plasma-kelp ribbons inside tank
    limb(c, [(13, 35), (11, 25), (14, 15)], 3.2, 2.2, "green", (1, 3, 4, 5))
    limb(c, [(18, 35), (20, 24), (17, 13)], 3.2, 2.2, "foliage", (2, 3, 5, 6))
    tuft(c, 15, 18, 2, 2, "white", 6)
    tuft(c, 12, 28, 2, 2, "glass", 6)
    cleanup_confetti(c)
    c.foot_shadow(4, 45, 24, h=2, mat="ink", t=0)
    return c


def build_bush_crystal_xeno_shroom(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-bush-crystal-xeno-shroom (32x32, 2x2) [base v1]: Crystalline sapphire-and-cyan xeno-shroom cluster."""
    c = MaterialCanvas(32, 32, ramps)
    orbital_pod_ring(
        c, 16, 22, 12, 3, 5,
        body_mat="white", trim_mat="steel", led_mat="blue", soil_mat="moss", seed=251,
    )
    # Mini crystal shoots flanking three tiered crystalline mushroom stalks + caps
    crystal_spire(c, 8, 22, 5, 13, 2.4, mat="teal", hi_mat="glass", core_mat="glass")
    crystal_spire(c, 24, 22, 27, 14, 2.4, mat="blue", hi_mat="glass", core_mat="teal")
    for sx, sy0, sy1, crx, cry, cmat, himat, sd in (
        (11, 22, 13, 6, 4, "blue", "glass", 252),
        (21, 22, 15, 5, 4, "teal", "glass", 253),
        (16, 21, 8, 7, 5, "blue", "coolwhite", 254),
    ):
        limb(c, [(sx, sy0), (sx, sy1)], 3.2, 2.4, "coolwhite", (1, 3, 4, 5))
        canopy_lobe(c, sx, sy1 - 1, crx, cry, main_mat=cmat, sec_mat="teal", hi_mat=himat, tones=(1, 2, 3, 4, 5), hi_tone=5, seed=sd)
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_fern_xeno_prism_rosette(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-fern-xeno-prism-rosette (32x32, 2x2): Teal-emerald xeno-fern rosette with cyan crystal buds."""
    c = MaterialCanvas(32, 32, ramps)
    orbital_pod_ring(
        c, 16, 21, 12, 4, 5,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="moss", seed=261,
    )
    # Six chunky radial 3/4 xeno-fern fronds
    for x1, y1, ady, mt, sd in (
        (4, 11, 4.0, "foliage", 262),
        (28, 11, 4.0, "foliage", 263),
        (16, 4, 2.0, "teal", 264),
        (3, 19, 3.0, "teal", 265),
        (29, 19, 3.0, "teal", 266),
        (16, 24, 1.5, "green", 267),
    ):
        palm_frond_plate(c, 16, 18, x1, y1, ady, 2.8, mat=mt, hi_mat="green", seed=sd)
        tuft(c, max(1, min(28, x1 - 1)), max(1, min(26, y1 - 1)), 3, 2, "glass", 6)

    # Glowing central prism crystal bud
    crystal_spire(c, 16, 19, 16, 9, 3.0, mat="teal", hi_mat="white", core_mat="glass")
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_bush_hydro_berry_rack(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-bush-hydro-berry-rack (48x32, 3x2): Two-tier white-steel orbital hydroponic berry grow rack."""
    c = MaterialCanvas(48, 32, ramps)
    # Lower white-titanium hydroponic trough (y=19..28)
    orbital_rect_planter(
        c, 4, 19, 40, 4, 5,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="teal", seed=271,
    )
    # Lower lush berry foliage + orange berries
    canopy_lobe(c, 15, 17, 10, 5, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=272)
    canopy_lobe(c, 33, 17, 10, 5, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 4, 5), seed=273)

    # Brushed-steel side rack uprights & upper hydroponic grow tray (y=8..14)
    c.post(6, 6, 22, "steel", w=3, t=4)
    c.post(39, 6, 22, "steel", w=3, t=3)
    c.box3(7, 9, 34, 3, 4, "white", tt=5, ft=3, seed=274)
    c.HL(9, 13, 30, "teal", 5)

    # Upper lush berry foliage + glowing orange nutrient berry clusters on both tiers
    canopy_lobe(c, 17, 7, 9, 5, main_mat="green", sec_mat="foliage", hi_mat="green", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=275)
    canopy_lobe(c, 31, 7, 9, 5, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=276)
    for bx, by in ((12, 6), (22, 5), (33, 6), (11, 16), (24, 16), (35, 16)):
        tuft(c, bx, by, 3, 2, "orange", 4)
        c.P(bx, by, "orange", 5)

    cleanup_confetti(c)
    c.foot_shadow(4, 29, 40, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "sf-sf05-tree-xeno-coral-bonsai": build_tree_xeno_coral_bonsai,
    "sf-sf05-tree-cryo-pine-pod": build_tree_cryo_pine_pod,
    "sf-sf05-tree-crimson-nebula-maple": build_tree_crimson_nebula_maple,
    "sf-sf05-grove-xeno-spore-thicket": build_grove_xeno_spore_thicket,
    "sf-sf05-bush-glow-plasma-kelp": build_bush_glow_plasma_kelp,
    "sf-sf05-bush-crystal-xeno-shroom": build_bush_crystal_xeno_shroom,
    "sf-sf05-fern-xeno-prism-rosette": build_fern_xeno_prism_rosette,
    "sf-sf05-bush-hydro-berry-rack": build_bush_hydro_berry_rack,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
