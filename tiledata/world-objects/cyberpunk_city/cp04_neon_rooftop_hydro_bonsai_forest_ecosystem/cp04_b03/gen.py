#!/usr/bin/env python3
"""cp04_b03 generator: 8 cyberpunk rooftop shrubs, synth-fungi, neon koi pond, lotus basin & zen stone."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402
from _craft import bamboo_culm, canopy_lobe, cleanup_confetti, cyber_planter, holo_ring_pedestal, limb, pad_ell, tuft, water_fill_ell  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_bush_neon_azalea_trough(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-bush-neon-azalea-trough (48x32, 3x2): Neon magenta azalea rooftop border planter."""
    c = MaterialCanvas(48, 32, ramps)
    cyber_planter(c, 4, 18, 40, 4, 6, body_mat="concrete", rim_mat="kuro", soil_mat="moss", neon_mat="teal", seed=301)
    canopy_lobe(c, 14, 14, 10, 7, main_mat="foliage", sec_mat="pink", hi_mat="pink", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=302)
    canopy_lobe(c, 34, 14, 10, 7, main_mat="foliage", sec_mat="pink", hi_mat="pink", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=303)
    canopy_lobe(c, 24, 11, 12, 8, main_mat="pink", sec_mat="foliage", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=304)
    # Chunky magenta blossom clusters
    for bx, by in ((10, 12), (18, 9), (25, 8), (32, 11), (20, 15)):
        tuft(c, bx, by, 4, 2, "pink", 5)
    cleanup_confetti(c)
    c.foot_shadow(4, 28, 40, h=2, mat="ink", t=0)
    return c


def build_bush_fiber_reed_planter(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-bush-fiber-reed-planter (32x32, 2x2): Vertical fiber-optic reeds in dark-steel hydro box."""
    c = MaterialCanvas(32, 32, ramps)
    cyber_planter(c, 4, 20, 24, 4, 5, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=311)
    for rx, yt, ln, mt in ((8, 7, -1.0, "teal"), (12, 4, -0.5, "green"), (16, 3, 0.0, "foliage"), (20, 5, 0.8, "teal"), (23, 8, 1.2, "green")):
        bamboo_culm(c, rx, 21, yt, w=2, lean=ln, mat=mt, node_step=7)
        tuft(c, int(rx + ln), yt, 2, 3, "glass", 6)
    canopy_lobe(c, 16, 18, 9, 4, main_mat="foliage", sec_mat="teal", tones=(1, 2, 3, 5, 6), seed=312)
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_bush_bonsai_moss_mound(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-bush-bonsai-moss-mound (32x32, 2x2): Velvet moss dome & dwarf bamboo on basalt boulder."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.0, 22.0, 12.5, 6.0, "kuro", (1, 2, 3, 5), seed=321)
    c.HL(8, 25, 16, "teal", 4)
    canopy_lobe(c, 15, 18, 10, 6, main_mat="moss", sec_mat="foliage", hi_mat="foliage", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=322)
    bamboo_culm(c, 19, 18, 5, w=2, lean=1.0, mat="green", node_step=5)
    bamboo_culm(c, 22, 19, 8, w=2, lean=1.5, mat="teal", node_step=5)
    canopy_lobe(c, 21, 7, 6, 4, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=323)
    cleanup_confetti(c)
    c.foot_shadow(5, 28, 22, h=2, mat="ink", t=0)
    return c


def build_fungi_glow_synth_shroom(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-fungi-glow-synth-shroom (32x32, 2x2): Glowing pink-and-cyan synthetic bio-mushrooms."""
    c = MaterialCanvas(32, 32, ramps)
    holo_ring_pedestal(c, 16, 22, 11, 3, 5, metal_mat="kuro", neon_mat="teal", soil_mat="moss", seed=331)
    # Three chunky bioluminescent mushroom stalks + domed caps
    for sx, sy0, sy1, crx, cry, cmat, himat, sd in (
        (10, 21, 13, 6, 4, "teal", "coolwhite", 332),
        (21, 22, 15, 5, 4, "pink", "white", 333),
        (16, 20, 9, 7, 5, "pink", "teal", 334),
    ):
        limb(c, [(sx, sy0), (sx, sy1)], 3.4, 2.6, "coolwhite", (1, 2, 4, 5))
        canopy_lobe(c, sx, sy1 - 1, crx, cry, main_mat=cmat, sec_mat=himat, hi_mat=himat, tones=(1, 2, 3, 4, 5), hi_tone=5, seed=sd)
    cleanup_confetti(c)
    c.foot_shadow(6, 28, 20, h=2, mat="ink", t=0)
    return c


def build_water_neon_koi_pond(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-water-neon-koi-pond (64x48, 4x3): Cooling-tower rooftop neon koi pond with coolant pipe."""
    c = MaterialCanvas(64, 48, ramps)
    # Heavy beveled dark-steel & concrete octagonal pond coaming
    c.box3(4, 12, 56, 22, 9, "kuro", tt=4, ft=2, seed=341)
    c.HL(6, 37, 52, "teal", 5)
    # Recessed rippling cyan-blue pond water
    water_fill_ell(c, 32.0, 23.0, 23.5, 9.0, water_mat="blue", hi_mat="teal", seed=342)
    # Top-left chrome coolant pipe spouting vertical cyan cascade (>=7px vertical column so vert_fall animates!)
    c.box3(8, 4, 10, 4, 6, "steel", tt=5, ft=3, seed=343)
    c.R(11, 10, 4, 11, "teal", 4)
    c.VL(12, 10, 11, "glass", 6)
    tuft(c, 10, 20, 6, 2, "coolwhite", 5)
    # Two sculpted orange-gold & white cyber koi swimming + emerald lily pads
    tuft(c, 25, 22, 5, 2, "orange", 5)
    tuft(c, 28, 21, 2, 2, "white", 6)
    tuft(c, 41, 25, 5, 2, "red", 4)
    pad_ell(c, 47.0, 19.5, 4.5, 2.5, "foliage", (2, 3, 5, 6), seed=344)
    tuft(c, 46, 18, 3, 2, "pink", 5)
    cleanup_confetti(c)
    c.foot_shadow(5, 43, 54, h=2, mat="ink", t=0)
    return c


def build_water_cyber_lotus_basin(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-water-cyber-lotus-basin (48x48, 3x3): Rain-slicked octagonal cyber lotus basin."""
    c = MaterialCanvas(48, 48, ramps)
    holo_ring_pedestal(c, 24, 24, 19, 10, 12, metal_mat="kuro", neon_mat="pink", soil_mat="blue", seed=351)
    pad_ell(c, 24.0, 23.5, 18.5, 9.5, "steel", (2, 3, 5, 6), seed=352)
    water_fill_ell(c, 24.0, 23.5, 15.5, 7.5, water_mat="blue", hi_mat="teal", seed=353)
    # Floating teal cyber-lily pads & glowing magenta-pink lotus blooms
    for lx, ly, lrx in ((15.5, 23.0, 4.2), (31.5, 25.0, 4.5), (24.0, 19.5, 3.8)):
        pad_ell(c, lx, ly, lrx, 2.3, "teal", (1, 3, 4, 5), seed=354)
    canopy_lobe(c, 23, 18, 5, 4, main_mat="pink", sec_mat="white", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=355)
    tuft(c, 30, 23, 4, 3, "pink", 5)
    cleanup_confetti(c)
    c.foot_shadow(8, 44, 32, h=2, mat="ink", t=0)
    return c


def build_water_bamboo_coolant_spout(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-water-bamboo-coolant-spout (32x32, 2x2): Cyberpunk bamboo shishiodoshi coolant basin."""
    c = MaterialCanvas(32, 32, ramps)
    # Dark stone & chrome basin on lower right
    holo_ring_pedestal(c, 18, 20, 10, 4, 7, metal_mat="ibushi", neon_mat="teal", soil_mat="blue", seed=361)
    water_fill_ell(c, 18.0, 19.5, 7.5, 3.0, water_mat="blue", hi_mat="teal", seed=362)
    # Upright bamboo feed post on left + angled bamboo spout pouring cyan water stream
    bamboo_culm(c, 6, 26, 5, w=3, lean=0.0, mat="green", node_step=6)
    limb(c, [(7, 9), (17, 13)], 3.4, 2.8, "foliage", (1, 3, 5, 6))
    # Vertical falling cyan water stream (7px tall so vert_fall cascade animates!)
    c.R(16, 13, 3, 7, "teal", 4)
    c.VL(17, 13, 7, "glass", 6)
    tuft(c, 22, 24, 5, 3, "moss", 4)
    cleanup_confetti(c)
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def build_rock_neon_zen_monolith(ramps: PaletteRamps) -> MaterialCanvas:
    """cp-cp04-rock-neon-zen-monolith (48x32, 3x2): Faceted dark-slate rooftop zen boulder with cyan circuit seams."""
    c = MaterialCanvas(48, 32, ramps)
    pad_ell(c, 24.0, 24.5, 19.0, 4.8, "concrete", (2, 3, 4, 5), seed=371)
    # Main sculpted boulder + secondary flanking stone
    canopy_lobe(c, 21, 16, 13, 9, main_mat="kuro", sec_mat="ibushi", hi_mat="steel", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=372)
    canopy_lobe(c, 35, 20, 8, 6, main_mat="kuro", sec_mat="steel", tones=(1, 2, 3, 4, 5), seed=373)
    # Velvet emerald moss caps & recessed glowing cyan circuit traces
    canopy_lobe(c, 19, 10, 8, 4, main_mat="moss", sec_mat="foliage", hi_mat="foliage", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=374)
    c.HL(14, 16, 9, "teal", 5)
    c.VL(22, 16, 6, "teal", 4)
    c.HL(22, 21, 7, "glass", 6)
    cleanup_confetti(c)
    c.foot_shadow(6, 29, 36, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "cp-cp04-bush-neon-azalea-trough": build_bush_neon_azalea_trough,
    "cp-cp04-bush-fiber-reed-planter": build_bush_fiber_reed_planter,
    "cp-cp04-bush-bonsai-moss-mound": build_bush_bonsai_moss_mound,
    "cp-cp04-fungi-glow-synth-shroom": build_fungi_glow_synth_shroom,
    "cp-cp04-water-neon-koi-pond": build_water_neon_koi_pond,
    "cp-cp04-water-cyber-lotus-basin": build_water_cyber_lotus_basin,
    "cp-cp04-water-bamboo-coolant-spout": build_water_bamboo_coolant_spout,
    "cp-cp04-rock-neon-zen-monolith": build_rock_neon_zen_monolith,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
