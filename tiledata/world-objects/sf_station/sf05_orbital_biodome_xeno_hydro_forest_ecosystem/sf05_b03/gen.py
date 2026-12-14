#!/usr/bin/env python3
"""sf05_b03 generator: 8 orbital micro-dome orchid, reed filter, zero-G water, bio-pool, cascade, asteroid, spore pod & stump."""
from __future__ import annotations

import math
import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402
from _craft import (  # noqa: E402
    canopy_lobe,
    cleanup_confetti,
    crystal_spire,
    limb,
    orbital_pod_ring,
    orbital_rect_planter,
    pad_ell,
    tuft,
    water_fill_ell,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_bush_nebula_orchid_dome(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-bush-nebula-orchid-dome (32x32, 2x2): Hemispherical glass micro-dome sheltering pink xeno-orchids."""
    c = MaterialCanvas(32, 32, ramps)
    orbital_pod_ring(
        c, 16, 22, 12, 3, 5,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="moss", seed=301,
    )
    # Hemispherical 3/4 pressurized glass dome shell (y=5..21)
    for py in range(5, 22):
        dy = (py - 21.0) / 16.0
        rx_here = 11.5 * math.sqrt(max(0.0, 1.0 - dy * dy))
        for px in range(max(0, int(16 - rx_here - 1)), min(32, int(16 + rx_here + 2))):
            dx = (px + 0.5 - 16.0) / 11.5
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d >= 0.80:
                    c.P(px, py, "glass", 5 if dx < 0 else 2)
                else:
                    c.P(px, py, "glass", 3 if dx < 0 else 2)

    # Emerald moss & vivid pink-and-white xeno-orchid blooms sheltered inside dome
    canopy_lobe(c, 16, 18, 8, 4, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=302)
    canopy_lobe(c, 13, 13, 5, 4, main_mat="pink", sec_mat="red", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=303)
    canopy_lobe(c, 19, 14, 5, 4, main_mat="pink", sec_mat="white", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=304)
    # Translucent 3/4 glass micro-dome outer contour & upper-left specular arc
    for deg in range(185, 356, 5):
        rad = deg * math.pi / 180.0
        gx = int(round(16.0 + math.cos(rad) * 11.2))
        gy = int(round(21.0 + math.sin(rad) * 15.5))
        c.P(gx, gy, "glass", 6 if deg < 265 else 4)
        c.P(gx, gy + 1, "glass", 5 if deg < 265 else 3)
    tuft(c, 9, 8, 3, 3, "glass", 6)
    c.R(10, 7, 3, 2, "white", 6)
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_bush_oxygen_reed_filter(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-bush-oxygen-reed-filter (32x32, 2x2): Vertical teal bio-scrubber reeds in vented steel trough."""
    c = MaterialCanvas(32, 32, ramps)
    orbital_rect_planter(
        c, 4, 19, 24, 4, 6,
        body_mat="steel", rim_mat="white", trim_mat="kuro", soil_mat="moss", led_mat="teal", seed=311,
    )
    # Dark intake vent louvers on front face
    for vx in (8, 14, 20):
        c.R(vx, 25, 4, 2, "kuro", 1)
    # Five chunky vertical jointed teal-emerald bio-scrubber reeds
    for rx, yt, mt in ((7, 7, "teal"), (11, 4, "green"), (15, 3, "foliage"), (19, 5, "teal"), (23, 8, "green")):
        c.post(rx, yt + 3, 21, mt, w=2, t=3)
        tuft(c, rx, yt, 2, 4, "glass", 6)
    canopy_lobe(c, 16, 18, 9, 4, main_mat="foliage", sec_mat="teal", tones=(1, 2, 3, 5, 6), seed=312)
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_water_zerog_sphere_basin(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-water-zerog-sphere-basin (48x48, 3x3): Zero-G magnetic fountain suspending a 3D cyan water sphere."""
    c = MaterialCanvas(48, 48, ramps)
    # Sleek 3/4 circular white-titanium magnetic basin
    orbital_pod_ring(
        c, 24, 31, 19, 6, 8,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="blue", seed=321,
    )
    water_fill_ell(c, 24.0, 30.5, 15.5, 4.5, water_mat="blue", hi_mat="teal", seed=322)

    # Curved white-titanium magnetic stabilizer arms cradling zero-G field
    limb(c, [(9, 29), (7, 18), (12, 11)], 3.4, 2.4, "white", (2, 4, 5, 6))
    limb(c, [(39, 29), (41, 18), (36, 11)], 3.4, 2.4, "coolwhite", (1, 3, 4, 5))
    c.R(11, 10, 2, 3, "teal", 5)
    c.R(35, 10, 2, 3, "teal", 5)

    # Luminous suspended 3D cyan-blue zero-G water sphere (cx=24, cy=16, r=8.2)
    for py in range(7, 26):
        for px in range(15, 34):
            dx = (px + 0.5 - 24.0) / 8.2
            dy = (py + 0.5 - 16.0) / 8.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                lit = -0.6 * dx - 0.7 * dy + 0.35 * math.sqrt(max(0.0, 1.0 - d))
                if d >= 0.82 and (dx + dy > 0.2):
                    c.P(px, py, "blue", 1)
                elif lit > 0.52:
                    c.P(px, py, "glass", 6)
                elif lit > 0.18:
                    c.P(px, py, "teal", 5)
                elif lit > -0.18:
                    c.P(px, py, "blue", 4)
                else:
                    c.P(px, py, "blue", 2)
    tuft(c, 20, 11, 3, 2, "white", 6)
    # Orbiting zero-G water droplets
    for dx, dy in ((12, 19), (34, 18), (23, 4)):
        tuft(c, dx, dy, 3, 2, "glass", 6)

    cleanup_confetti(c)
    c.foot_shadow(6, 44, 36, h=2, mat="ink", t=0)
    return c


def build_water_nutrient_bio_pool(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-water-nutrient-bio-pool (64x48, 4x3): White-titanium aquaculture pool with mist nozzles & bio-pads."""
    c = MaterialCanvas(64, 48, ramps)
    c.box3(4, 12, 56, 22, 9, "white", tt=5, ft=3, seed=331)
    c.HL(6, 13, 52, "steel", 3)
    c.HL(6, 37, 52, "teal", 5)
    c.HL(7, 38, 50, "teal", 3)
    water_fill_ell(c, 32.0, 23.0, 23.5, 8.8, water_mat="blue", hi_mat="teal", seed=332)

    # Top-left titanium mist/oxygen injector manifold + sparkling vertical stream
    c.box3(8, 4, 11, 4, 6, "white", tt=6, ft=4, seed=333)
    c.R(12, 10, 4, 10, "teal", 4)
    c.VL(13, 10, 10, "glass", 6)
    tuft(c, 11, 19, 6, 2, "white", 6)
    # Right-side mist nozzle head
    c.box3(47, 7, 8, 3, 4, "steel", tt=5, ft=3, seed=334)
    tuft(c, 45, 13, 5, 2, "glass", 6)

    # Floating emerald oxygen bio-pads & pink xeno-lotus buds
    pad_ell(c, 27.0, 24.0, 5.2, 2.6, "foliage", (2, 3, 5, 6), seed=335)
    pad_ell(c, 42.0, 21.0, 5.5, 2.8, "teal", (1, 3, 4, 5), seed=336)
    tuft(c, 41, 19, 3, 2, "pink", 5)
    tuft(c, 26, 22, 3, 2, "glass", 6)

    cleanup_confetti(c)
    c.foot_shadow(5, 44, 54, h=2, mat="ink", t=0)
    return c


def build_water_hydro_cascade_wall(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-water-hydro-cascade-wall (48x48, 3x3): Stepped titanium-and-moss oxygen waterfall wall."""
    c = MaterialCanvas(48, 48, ramps)
    # Lower deck catch-basin (y=28..42)
    c.box3(5, 28, 38, 8, 7, "white", tt=5, ft=3, seed=341)
    c.HL(7, 39, 34, "teal", 5)
    water_fill_ell(c, 24.0, 32.0, 15.0, 3.2, water_mat="blue", hi_mat="teal", seed=342)

    # Stepped two-tier 3/4 titanium waterfall wall (visible 4px top decks on both tiers!)
    c.box3(7, 15, 34, 4, 13, "coolwhite", tt=5, ft=3, seed=343)
    c.box3(11, 5, 26, 4, 11, "white", tt=6, ft=4, seed=344)

    # Wide sparkling cyan-blue oxygenated water cascade streaming over both tiers
    c.R(18, 8, 12, 23, "blue", 3)
    c.R(20, 8, 8, 23, "teal", 4)
    c.VL(21, 8, 23, "glass", 6)
    c.VL(25, 9, 22, "teal", 5)
    c.HL(18, 18, 12, "white", 6)
    tuft(c, 17, 30, 14, 2, "white", 6)

    # Living emerald moss cushions colonizing wall shoulders
    canopy_lobe(c, 12, 16, 6, 4, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=345)
    canopy_lobe(c, 36, 17, 6, 4, main_mat="foliage", sec_mat="teal", tones=(1, 2, 4, 5, 6), seed=346)
    cleanup_confetti(c)
    c.foot_shadow(5, 45, 38, h=2, mat="ink", t=0)
    return c


def build_rock_asteroid_moss_core(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-rock-asteroid-moss-core (48x32, 3x2): Faceted dark asteroid boulder with moss & cyan crystal core."""
    c = MaterialCanvas(48, 32, ramps)
    pad_ell(c, 24.0, 24.5, 19.0, 4.8, "steel", (2, 3, 4, 5), seed=351)
    # Faceted dark asteroid regolith boulder masses
    canopy_lobe(c, 21, 16, 14, 9, main_mat="kuro", sec_mat="ibushi", hi_mat="steel", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=352)
    canopy_lobe(c, 35, 19, 9, 6, main_mat="kuro", sec_mat="ibushi", tones=(1, 2, 3, 4, 5), seed=353)
    # Glowing cyan-sapphire crystal core seam & emerging spire
    crystal_spire(c, 25, 20, 29, 6, 3.6, mat="blue", hi_mat="glass", core_mat="teal")
    c.HL(15, 17, 10, "teal", 5)
    c.HL(16, 18, 8, "glass", 6)
    # Colonizing emerald moss pads on upper-left & base
    canopy_lobe(c, 17, 10, 8, 4, main_mat="moss", sec_mat="foliage", hi_mat="foliage", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=354)
    tuft(c, 32, 22, 5, 2, "moss", 4)
    cleanup_confetti(c)
    c.foot_shadow(6, 29, 36, h=2, mat="ink", t=0)
    return c


def build_fungi_spore_incubator_pod(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-fungi-spore-incubator-pod (32x32, 2x2): Open titanium bio-incubator dish sprouting glowing spore pods."""
    c = MaterialCanvas(32, 32, ramps)
    # Open hinged back titanium lid collar
    pad_ell(c, 16.0, 10.0, 10.0, 4.0, "coolwhite", (2, 3, 5, 5), seed=361)
    orbital_pod_ring(
        c, 16, 21, 12, 4, 6,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="moss", seed=362,
    )
    # Three bulbous pink-and-cyan glowing alien spore pods sprouting from dish
    canopy_lobe(c, 11, 15, 5, 5, main_mat="pink", sec_mat="red", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=363)
    canopy_lobe(c, 21, 16, 5, 4, main_mat="teal", sec_mat="blue", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=364)
    canopy_lobe(c, 16, 11, 6, 5, main_mat="pink", sec_mat="teal", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=365)
    tuft(c, 15, 9, 2, 2, "white", 6)
    tuft(c, 20, 14, 2, 2, "glass", 6)
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_stump_petrified_xeno_trunk(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-stump-petrified-xeno-trunk (32x32, 2x2): Mounted petrified alien stump with cyan crystal heartwood rings."""
    c = MaterialCanvas(32, 32, ramps)
    # Brushed-titanium specimen display plinth
    orbital_rect_planter(
        c, 4, 21, 24, 3, 5,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="kuro", led_mat="teal", seed=371,
    )
    # Petrified dark alien bark cylinder + flared root spurs (y=10..22)
    c.cyl3(16, 11, 9, 5, 11, "darkwood", top_t=4, seed=372)
    limb(c, [(9, 19), (6, 23)], 3.4, 2.4, "darkwood", (1, 2, 4, 5))
    limb(c, [(23, 19), (26, 23)], 3.4, 2.4, "darkwood", (0, 2, 3, 4))
    # 3/4 elliptical cut top revealing concentric glowing cyan crystal heartwood rings!
    pad_ell(c, 16.0, 11.0, 8.2, 4.3, "blue", (1, 2, 3, 4), seed=373)
    pad_ell(c, 16.0, 11.0, 5.8, 3.0, "teal", (2, 3, 4, 5), seed=374, rim_dark=False)
    pad_ell(c, 16.0, 11.0, 3.0, 1.6, "glass", (4, 5, 6), seed=375, rim_dark=False)
    tuft(c, 7, 21, 4, 2, "moss", 4)
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "sf-sf05-bush-nebula-orchid-dome": build_bush_nebula_orchid_dome,
    "sf-sf05-bush-oxygen-reed-filter": build_bush_oxygen_reed_filter,
    "sf-sf05-water-zerog-sphere-basin": build_water_zerog_sphere_basin,
    "sf-sf05-water-nutrient-bio-pool": build_water_nutrient_bio_pool,
    "sf-sf05-water-hydro-cascade-wall": build_water_hydro_cascade_wall,
    "sf-sf05-rock-asteroid-moss-core": build_rock_asteroid_moss_core,
    "sf-sf05-fungi-spore-incubator-pod": build_fungi_spore_incubator_pod,
    "sf-sf05-stump-petrified-xeno-trunk": build_stump_petrified_xeno_trunk,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
