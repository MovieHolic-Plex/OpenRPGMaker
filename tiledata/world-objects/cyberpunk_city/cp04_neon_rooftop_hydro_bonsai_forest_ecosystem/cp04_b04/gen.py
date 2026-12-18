#!/usr/bin/env python3
"""cp04_b04 generator: 8 cyberpunk rooftop mist shrine, garden lantern, hydro tower, hive & 4 decals."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402
from _craft import canopy_lobe, cleanup_confetti, cyber_planter, holo_ring_pedestal, limb, pad_ell, tuft, water_fill_ell  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_ruin_mist_shrine_node(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-ruin-mist-shrine-node (48x48, 3x3): Rooftop mist ventilator cyber-shrine."""
    c = MaterialCanvas(48, 48, ramps)
    cyber_planter(c, 6, 33, 36, 4, 7, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=401)
    # Industrial mist ventilator housing body
    c.box3(11, 15, 26, 4, 16, "steel", tt=5, ft=3, seed=402)
    # Louvered dark grille + glowing cyan holo-shrine core
    for gy in range(21, 30, 3):
        c.HL(14, gy, 8, "kuro", 1)
    c.window(24, 20, 10, 10, frame=("kuro", 2), glass_mat="glass", mullion=False, s=2)
    c.R(26, 22, 6, 6, "teal", 5)
    c.R(27, 23, 4, 3, "coolwhite", 5)
    # Miniature stepped kawara shrine gable roof + pink neon torii trim + creeping moss
    c.box3(7, 10, 34, 4, 3, "kawara", tt=5, ft=2, seed=403)
    c.box3(12, 6, 24, 3, 2, "kawara", tt=6, ft=3, seed=404)
    c.HL(10, 15, 28, "pink", 5)
    canopy_lobe(c, 12, 32, 6, 4, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=405)
    canopy_lobe(c, 36, 14, 5, 4, main_mat="foliage", sec_mat="teal", tones=(1, 2, 4, 5, 6), seed=406)
    cleanup_confetti(c)
    c.foot_shadow(6, 44, 36, h=2, mat="ink", t=0)
    return c


def build_craft_holo_garden_lantern(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-craft-holo-garden-lantern (32x48, 2x3): Synth-tea stone/chrome lantern + compact cedar seat."""
    c = MaterialCanvas(32, 48, ramps)
    # Left stone-and-chrome tōrō lantern post with warm orange-gold flickering flame core (`fire` anim!)
    c.box3(4, 36, 12, 3, 6, "kuro", tt=4, ft=2, seed=411)
    c.post(8, 20, 37, "ibushi", w=4, t=4)
    c.box3(4, 12, 12, 3, 8, "kuro", tt=5, ft=2, seed=412)
    # Bright flame chamber (open top pixels above chamber rim allow sparks, bright orange/yellow triggers `fire`)
    c.R(6, 14, 8, 5, "orange", 4)
    c.R(7, 15, 6, 3, "yellow", 5)
    c.box3(3, 8, 14, 3, 2, "kawara", tt=5, ft=2, seed=413)
    tuft(c, 9, 6, 3, 2, "teal", 5)

    # Right compact synth-tea cedar slat garden bench/stool + glowing cyan tea cup
    c.box3(16, 31, 13, 5, 3, "cedar", tt=5, ft=3, seed=414)
    c.post(17, 37, 43, "kuro", w=3, t=3)
    c.post(25, 37, 43, "kuro", w=3, t=2)
    c.HL(17, 36, 11, "teal", 4)
    tuft(c, 21, 30, 3, 2, "teal", 5)
    cleanup_confetti(c)
    c.foot_shadow(4, 44, 25, h=2, mat="ink", t=0)
    return c


def build_craft_hydro_nutrient_tower(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-craft-hydro-nutrient-tower (32x48, 2x3): Vertical glass hydroponic bio-algae tower."""
    c = MaterialCanvas(32, 48, ramps)
    holo_ring_pedestal(c, 16, 36, 11, 3, 7, metal_mat="kuro", neon_mat="teal", soil_mat="steel", seed=421)
    # Cylindrical glass nutrient column
    c.cyl3(16, 10, 8, 3, 25, "glass", top_t=5, seed=422)
    # Internal glowing green-teal algae rings & side steel struts
    for ry in (15, 21, 27, 32):
        c.HL(10, ry, 12, "green", 4)
        c.HL(11, ry + 1, 10, "teal", 5)
    c.post(7, 10, 36, "steel", w=2, t=4)
    c.post(23, 10, 36, "steel", w=2, t=3)
    holo_ring_pedestal(c, 16, 8, 9, 3, 3, metal_mat="steel", neon_mat="pink", soil_mat="teal", seed=423)
    cleanup_confetti(c)
    c.foot_shadow(5, 45, 22, h=2, mat="ink", t=0)
    return c


def build_craft_pollinator_bee_hive(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-craft-pollinator-bee-hive (32x32, 2x2): Nano-pollinator rooftop hive dock (`micro_life`)."""
    c = MaterialCanvas(32, 32, ramps)
    cyber_planter(c, 5, 21, 22, 3, 5, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=431)
    # Tiered hexagonal dark-steel & golden honeycomb hive body (bright `yellow` tones trigger orbiting bees!)
    c.box3(6, 10, 20, 4, 10, "kuro", tt=4, ft=2, seed=432)
    c.R(9, 14, 14, 6, "yellow", 4)
    c.HL(10, 15, 12, "yellow", 5)
    c.R(13, 17, 6, 3, "orange", 3)
    c.box3(8, 6, 16, 3, 3, "steel", tt=5, ft=3, seed=433)
    c.HL(10, 9, 12, "yellow", 5)
    cleanup_confetti(c)
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def build_water_glow_sakura_puddle(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-water-glow-sakura-puddle (32x32, 2x2, decal) [base v1]: Neon sakura-petal rain puddle."""
    c = MaterialCanvas(32, 32, ramps)
    # Ensure all 4 cells (0,0),(1,0),(0,1),(1,1) are richly occupied
    pad_ell(c, 16.0, 16.5, 13.0, 10.0, "asphalt", (1, 2, 3, 4), seed=441)
    water_fill_ell(c, 15.5, 16.0, 11.0, 8.2, water_mat="blue", hi_mat="teal", seed=442)
    # Floating glowing magenta-pink sakura petal clusters & secondary droplet puddle
    for px, py, pw, pt in ((8, 11, 4, 5), (18, 13, 4, 4), (12, 19, 5, 5), (21, 20, 3, 5), (6, 22, 3, 4)):
        tuft(c, px, py, pw, 2, "pink", pt)
    c.HL(11, 15, 5, "glass", 6)
    cleanup_confetti(c)
    return c


def build_flora_grate_moss_cable(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-flora-grate-moss-cable (32x32, 2x2, decal): Steel deck grate with moss & routed cables."""
    c = MaterialCanvas(32, 32, ramps)
    c.F(2, 3, 28, 26, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "kuro", 3, s=451, scale=3))
    # Slotted metal grate bars
    for gx in range(5, 27, 4):
        c.VL(gx, 5, 22, "steel", 4)
        c.VL(gx + 1, 5, 22, "kuro", 1)
    c.HL(3, 15, 26, "steel", 5)
    # Routed cyan & amber data cables curving across grate
    limb(c, [(3, 9), (15, 11), (29, 8)], 2.4, 2.2, "teal", (2, 3, 4, 5))
    limb(c, [(4, 24), (18, 22), (28, 25)], 2.4, 2.2, "orange", (2, 3, 4, 5))
    # Velvet green moss tufts growing through slots
    canopy_lobe(c, 10, 17, 6, 4, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=452)
    canopy_lobe(c, 23, 15, 5, 4, main_mat="foliage", sec_mat="moss", tones=(1, 2, 4, 5, 6), seed=453)
    cleanup_confetti(c)
    return c


def build_flora_holo_zen_raked_sand(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-flora-holo-zen-raked-sand (48x32, 3x2, decal): Raked zen gravel mat with moss stones & holo lines."""
    c = MaterialCanvas(48, 32, ramps)
    pad_ell(c, 24.0, 16.0, 21.5, 13.0, "coolwhite", (1, 2, 3, 4), seed=461, rim_dark=True)
    # Concentric raked gravel wave furrows + subtle cyan holo wave lines
    for ry in range(6, 26, 3):
        c.HL(7, ry, 34, "coolwhite", 4 if (ry // 3) % 2 == 0 else 2)
    c.HL(10, 12, 28, "glass", 5)
    c.HL(12, 21, 24, "glass", 5)
    # Mossy zen rock cluster on left-center
    pad_ell(c, 17.0, 16.0, 6.0, 4.0, "kuro", (1, 3, 4, 5), seed=462)
    tuft(c, 15, 14, 4, 2, "moss", 4)
    pad_ell(c, 33.0, 18.0, 4.0, 2.8, "kuro", (1, 2, 4, 5), seed=463)
    tuft(c, 32, 17, 3, 2, "foliage", 4)
    cleanup_confetti(c)
    return c


def build_flora_fallen_ginkgo_neon_mat(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-flora-fallen-ginkgo-neon-mat (32x32, 2x2, decal): Golden ginkgo leaf drift on damp tarmac."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.0, 16.0, 13.0, 10.5, "tarmac", (1, 2, 3, 4), seed=471)
    canopy_lobe(c, 13, 14, 8, 6, main_mat="yellow", sec_mat="orange", hi_mat="yellow", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=472)
    canopy_lobe(c, 21, 19, 7, 5, main_mat="yellow", sec_mat="orange", tones=(1, 2, 3, 4, 5), seed=473)
    tuft(c, 6, 21, 4, 2, "yellow", 4)
    tuft(c, 22, 9, 4, 2, "orange", 4)
    c.HL(8, 9, 7, "teal", 4)
    cleanup_confetti(c)
    return c


BUILDERS = {
    "cp-cp04-ruin-mist-shrine-node": build_ruin_mist_shrine_node,
    "cp-cp04-craft-holo-garden-lantern": build_craft_holo_garden_lantern,
    "cp-cp04-craft-hydro-nutrient-tower": build_craft_hydro_nutrient_tower,
    "cp-cp04-craft-pollinator-bee-hive": build_craft_pollinator_bee_hive,
    "cp-cp04-water-glow-sakura-puddle": build_water_glow_sakura_puddle,
    "cp-cp04-flora-grate-moss-cable": build_flora_grate_moss_cable,
    "cp-cp04-flora-holo-zen-raked-sand": build_flora_holo_zen_raked_sand,
    "cp-cp04-flora-fallen-ginkgo-neon-mat": build_flora_fallen_ginkgo_neon_mat,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
