#!/usr/bin/env python3
"""cp04_b02 generator: 8 cyberpunk holo-bonsai trees, twin palms, terrace grove & glowing hydro pods."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402
from _craft import canopy_lobe, cleanup_confetti, cyber_planter, holo_ring_pedestal, limb, pad_ell, tuft  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_tree_holo_bonsai_pine(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-tree-holo-bonsai-pine (48x48, 3x3) [base v1]: Wind-swept bonsai pine on holo-pedestal."""
    c = MaterialCanvas(48, 48, ramps)
    holo_ring_pedestal(c, 24, 34, 13, 4, 8, metal_mat="kuro", neon_mat="teal", soil_mat="moss", seed=201)
    # Projected cyan holo-grid halo around bonsai trunk base
    for dx in (-11, -10, 10, 11):
        c.P(24 + dx, 31, "teal", 5)
    c.HL(15, 32, 18, "glass", 5)

    # Dramatic S-curved gnarled darkwood bonsai trunk
    limb(c, [(24, 35), (18, 28), (23, 21), (29, 15)], 5.8, 3.4, "wood", (1, 2, 4, 6), bark_seed=15)
    limb(c, [(20, 26), (11, 22)], 3.5, 2.4, "wood", (1, 3, 4, 5))
    limb(c, [(26, 19), (37, 18)], 3.5, 2.4, "wood", (0, 2, 4, 5))

    # Flat-topped Japanese cloud-pad pine needle tiers
    canopy_lobe(c, 11, 20, 9, 5, main_mat="midori", sec_mat="foliage", hi_mat="teal", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=202)
    canopy_lobe(c, 37, 17, 9, 5, main_mat="midori", sec_mat="teal", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=203)
    canopy_lobe(c, 25, 11, 13, 6, main_mat="foliage", sec_mat="midori", hi_mat="teal", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=204)

    cleanup_confetti(c)
    c.foot_shadow(11, 45, 26, h=2, mat="ink", t=0)
    return c


def build_tree_twin_neon_palm(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-tree-twin-neon-palm (48x64, 3x4): Twin leaning rooftop cyber-palms."""
    c = MaterialCanvas(48, 64, ramps)
    cyber_planter(c, 6, 49, 36, 5, 7, body_mat="concrete", rim_mat="kuro", soil_mat="soil", neon_mat="pink", seed=211)
    # Twin curved ringed palm trunks leaning apart
    limb(c, [(20, 51), (16, 36), (13, 20)], 5.2, 3.6, "cedar", (1, 2, 4, 5), bark_seed=21)
    limb(c, [(28, 51), (32, 38), (35, 24)], 5.0, 3.4, "cedar", (0, 2, 4, 5), bark_seed=22)
    # Neon magenta collar rings on trunks
    c.HL(14, 34, 4, "pink", 5)
    c.HL(31, 37, 4, "teal", 5)

    # Arching 3/4 palm frond crowns (left taller, right lower)
    for cx, cy, rx, sd in ((14, 16, 12, 212), (34, 21, 11, 213)):
        for k in range(7):
            ang = -math.pi * 0.95 + (k / 6.0) * math.pi * 1.35
            ex = cx + math.cos(ang) * rx
            ey = cy + math.sin(ang) * (rx * 0.62) + 2.5
            mx = (cx + ex) * 0.5
            my = (cy + ey) * 0.5 - 2.5
            limb(c, [(cx, cy), (mx, my), (ex, ey)], 3.4, 2.2, "foliage" if k % 2 == 0 else "teal", (1, 3, 4, 5))
        canopy_lobe(c, cx, cy - 1, 7, 5, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=sd)
        tuft(c, cx - 2, cy + 2, 3, 2, "pink", 4)

    cleanup_confetti(c)
    c.foot_shadow(6, 61, 36, h=2, mat="ink", t=0)
    return c


def build_tree_chrome_maple_pod(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-tree-chrome-maple-pod (48x48, 3x3): Crimson-and-orange cyber maple in chrome hydro-ring."""
    c = MaterialCanvas(48, 48, ramps)
    holo_ring_pedestal(c, 24, 35, 14, 4, 7, metal_mat="steel", neon_mat="orange", soil_mat="moss", seed=221)
    limb(c, [(24, 36), (23, 27), (24, 19)], 5.6, 3.8, "darkwood", (1, 2, 4, 5))
    limb(c, [(22, 26), (14, 20)], 3.6, 2.4, "darkwood", (1, 3, 4, 5))
    limb(c, [(26, 26), (34, 20)], 3.6, 2.4, "darkwood", (1, 2, 3, 4))

    canopy_lobe(c, 14, 19, 10, 7, main_mat="red", sec_mat="maple", hi_mat="orange", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=222)
    canopy_lobe(c, 34, 20, 10, 7, main_mat="maple", sec_mat="red", tones=(0, 1, 3, 4, 5), seed=223)
    canopy_lobe(c, 24, 16, 13, 8, main_mat="red", sec_mat="orange", hi_mat="orange", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=224)
    canopy_lobe(c, 23, 9, 11, 6, main_mat="orange", sec_mat="red", hi_mat="yellow", tones=(1, 2, 3, 4, 5), hi_tone=4, seed=225)

    tuft(c, 15, 35, 4, 2, "red", 4)
    cleanup_confetti(c)
    c.foot_shadow(10, 45, 28, h=2, mat="ink", t=0)
    return c


def build_tree_cyber_juniper_cascade(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-tree-cyber-juniper-cascade (48x48, 3x3): Cascading kengai juniper bonsai on tall cyber plinth."""
    c = MaterialCanvas(48, 48, ramps)
    # Tall right-side stepped cyber pedestal so cascade spills dramatically down-left
    cyber_planter(c, 20, 26, 20, 5, 14, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=231)
    limb(c, [(30, 28), (27, 17), (19, 20), (11, 30)], 5.2, 3.0, "cedar", (1, 2, 4, 6), bark_seed=24)

    canopy_lobe(c, 30, 13, 11, 6, main_mat="foliage", sec_mat="teal", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=232)
    canopy_lobe(c, 18, 21, 10, 6, main_mat="foliage", sec_mat="green", hi_mat="teal", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=233)
    canopy_lobe(c, 10, 31, 8, 5, main_mat="green", sec_mat="teal", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=234)

    cleanup_confetti(c)
    c.foot_shadow(18, 43, 22, h=2, mat="ink", t=0)
    return c


def build_grove_hydro_bonsai_terrace(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-grove-hydro-bonsai-terrace (64x48, 4x3): Stepped 3/4 rooftop bonsai display rack."""
    c = MaterialCanvas(64, 48, ramps)
    # Two-tier dark-steel hydro bench + glowing cyan nutrient pipe
    cyber_planter(c, 6, 33, 52, 5, 7, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=241)
    c.box3(10, 23, 44, 5, 6, "steel", tt=5, ft=2, seed=242)
    c.tube(8, 56, 31, "teal", t=3, th=2)

    # Upper left emerald pine bonsai
    c.box3(13, 19, 12, 3, 3, "kuro", tt=4, ft=2, seed=243)
    limb(c, [(19, 20), (17, 13)], 3.6, 2.4, "wood", (1, 3, 4, 5))
    canopy_lobe(c, 18, 10, 9, 5, main_mat="foliage", sec_mat="teal", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=244)

    # Upper right neon sakura bonsai
    c.box3(37, 19, 13, 3, 3, "kuro", tt=4, ft=2, seed=245)
    limb(c, [(43, 20), (45, 13)], 3.6, 2.4, "kuro", (1, 2, 4, 5))
    canopy_lobe(c, 44, 10, 10, 5, main_mat="pink", sec_mat="aka", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=246)

    # Lower center golden ginkgo dwarf bonsai
    c.box3(25, 30, 14, 3, 3, "brick", tt=4, ft=2, seed=247)
    limb(c, [(32, 31), (32, 24)], 3.4, 2.4, "wood", (1, 3, 4, 5))
    canopy_lobe(c, 32, 21, 9, 5, main_mat="yellow", sec_mat="orange", hi_mat="yellow", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=248)

    cleanup_confetti(c)
    c.foot_shadow(6, 43, 52, h=2, mat="ink", t=0)
    return c


def build_tree_holo_plum_blossom(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-tree-holo-plum-blossom (48x48, 3x3): Gnarled dark plum tree with pink-cream blooms."""
    c = MaterialCanvas(48, 48, ramps)
    holo_ring_pedestal(c, 24, 35, 14, 4, 7, metal_mat="ibushi", neon_mat="pink", soil_mat="moss", seed=251)
    limb(c, [(24, 36), (19, 28), (24, 19)], 6.0, 3.8, "kuro", (0, 2, 4, 6), bark_seed=26)
    limb(c, [(20, 27), (12, 18)], 3.6, 2.4, "kuro", (1, 3, 4, 5))
    limb(c, [(25, 22), (36, 17)], 3.6, 2.4, "kuro", (0, 2, 3, 5))

    canopy_lobe(c, 12, 16, 8, 6, main_mat="pink", sec_mat="aka", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=252)
    canopy_lobe(c, 36, 16, 8, 6, main_mat="pink", sec_mat="brick", hi_mat="cream", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=253)
    canopy_lobe(c, 24, 11, 11, 7, main_mat="pink", sec_mat="pink", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=254)

    tuft(c, 16, 35, 3, 2, "pink", 4)
    cleanup_confetti(c)
    c.foot_shadow(10, 45, 28, h=2, mat="ink", t=0)
    return c


def build_bush_glow_hydro_herb_pod(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-bush-glow-hydro-herb-pod (32x32, 2x2) [base v1]: LED glass hydroponic herb pod."""
    c = MaterialCanvas(32, 32, ramps)
    # Dark steel base tray
    cyber_planter(c, 3, 20, 26, 4, 5, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=261)
    # Glass grow-hood canopy frame + bright cyan LED grow-bar at top
    c.window(4, 5, 24, 16, frame=("steel", 4), glass_mat="glass", mullion=False, s=3)
    c.HL(6, 7, 20, "teal", 5)
    c.HL(7, 8, 18, "coolwhite", 5)
    # Lush glowing emerald-mint hydro herbs inside glass chamber
    canopy_lobe(c, 11, 16, 6, 5, main_mat="green", sec_mat="teal", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=262)
    canopy_lobe(c, 20, 16, 6, 5, main_mat="foliage", sec_mat="green", hi_mat="teal", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=263)
    canopy_lobe(c, 16, 13, 6, 4, main_mat="teal", sec_mat="green", hi_mat="coolwhite", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=264)

    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_fern_glow_cyber_planter(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-fern-glow-cyber-planter (32x32, 2x2) [base v1]: Bioluminescent cyber-fern planter."""
    c = MaterialCanvas(32, 32, ramps)
    cyber_planter(c, 4, 19, 24, 4, 6, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=271)
    # Rosette of chunky 3px arching bioluminescent teal & emerald fern fronds
    canopy_lobe(c, 16, 15, 9, 6, main_mat="foliage", sec_mat="teal", tones=(0, 1, 3, 4, 5), seed=272)
    for ex, ey, mt in ((4, 12, "teal"), (7, 6, "green"), (16, 4, "teal"), (25, 6, "green"), (28, 13, "teal"), (9, 18, "foliage"), (23, 18, "foliage")):
        mx = (16 + ex) * 0.5
        my = (17 + ey) * 0.5 - 2.0
        limb(c, [(16, 18), (mx, my), (ex, ey)], 3.4, 2.2, mt, (1, 3, 4, 5))
        tuft(c, int(ex) - 1, int(ey), 2, 2, "teal", 5)

    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "cp-cp04-tree-holo-bonsai-pine": build_tree_holo_bonsai_pine,
    "cp-cp04-tree-twin-neon-palm": build_tree_twin_neon_palm,
    "cp-cp04-tree-chrome-maple-pod": build_tree_chrome_maple_pod,
    "cp-cp04-tree-cyber-juniper-cascade": build_tree_cyber_juniper_cascade,
    "cp-cp04-grove-hydro-bonsai-terrace": build_grove_hydro_bonsai_terrace,
    "cp-cp04-tree-holo-plum-blossom": build_tree_holo_plum_blossom,
    "cp-cp04-bush-glow-hydro-herb-pod": build_bush_glow_hydro_herb_pod,
    "cp-cp04-fern-glow-cyber-planter": build_fern_glow_cyber_planter,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
