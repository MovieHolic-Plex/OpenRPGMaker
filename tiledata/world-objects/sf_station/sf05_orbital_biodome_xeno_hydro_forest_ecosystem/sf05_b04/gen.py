#!/usr/bin/env python3
"""sf05_b04 generator: 8 orbital terraforming beacon, pollinator pod, bee hive, plasma lantern & 4 decals."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402
from _craft import (  # noqa: E402
    canopy_lobe,
    cleanup_confetti,
    limb,
    orbital_pod_ring,
    orbital_rect_planter,
    pad_ell,
    tuft,
    water_fill_ell,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_ruin_terraform_beacon(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-ruin-terraform-beacon (32x48, 2x3): White-and-slate terraforming monolith with vines & holo-lens."""
    c = MaterialCanvas(32, 48, ramps)
    orbital_rect_planter(
        c, 4, 35, 24, 4, 6,
        body_mat="steel", rim_mat="white", trim_mat="kuro", soil_mat="moss", led_mat="teal", seed=401,
    )
    # Sleek 3/4 white-and-slate terraforming monolith body (4px visible 3/4 top cap!)
    c.box3(7, 10, 18, 4, 24, "white", tt=6, ft=4, seed=402)
    c.box3(9, 6, 14, 3, 4, "tile", tt=5, ft=3, seed=403)
    # Recessed dark slate sensor aperture + glowing cyan holo-rune lens
    c.R(11, 16, 10, 12, "tile", 1)
    c.R(12, 18, 8, 8, "teal", 4)
    c.R(13, 19, 6, 5, "glass", 6)
    c.R(14, 20, 4, 2, "white", 6)

    # Living emerald oxygen vines wrapping diagonally across monolith
    limb(c, [(8, 35), (12, 28), (23, 15)], 3.0, 2.2, "foliage", (1, 3, 4, 5))
    canopy_lobe(c, 9, 33, 6, 4, main_mat="foliage", sec_mat="green", tones=(1, 2, 4, 5, 6), seed=404)
    canopy_lobe(c, 23, 13, 5, 4, main_mat="green", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=405)
    cleanup_confetti(c)
    c.foot_shadow(4, 45, 24, h=2, mat="ink", t=0)
    return c


def build_craft_pollinator_drone_pod(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-craft-pollinator-drone-pod (32x32, 2x2): Domed white-titanium drone pod with orange docking ports."""
    c = MaterialCanvas(32, 32, ramps)
    orbital_pod_ring(
        c, 16, 21, 12, 3, 6,
        body_mat="steel", trim_mat="kuro", led_mat="teal", soil_mat="steel", seed=411,
    )
    # Domed 3/4 white-titanium pollinator pod hull + top telemetry hatch
    c.cyl3(16, 9, 10, 4, 12, "white", top_t=5, seed=412)
    pad_ell(c, 16.0, 8.5, 6.0, 2.4, "tile", (2, 3, 5, 6), seed=413)
    c.HL(14, 8, 4, "teal", 5)
    # Twin glowing orange-amber drone docking bays on front curved hull
    c.R(9, 14, 5, 5, "kuro", 1)
    c.R(10, 15, 3, 3, "orange", 4)
    c.P(11, 15, "orange", 5)
    c.R(18, 14, 5, 5, "kuro", 1)
    c.R(19, 15, 3, 3, "orange", 4)
    c.P(20, 15, "orange", 5)
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_craft_biodome_bee_hive(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-craft-biodome-bee-hive (32x32, 2x2): Brushed-platinum orbital bio-apiary hive + pollinator drones."""
    c = MaterialCanvas(32, 32, ramps)
    orbital_rect_planter(
        c, 5, 21, 22, 3, 5,
        body_mat="steel", rim_mat="coolwhite", trim_mat="kuro", soil_mat="moss", led_mat="teal", seed=421,
    )
    # Tiered brushed-platinum bio-apiary hive body with glowing amber honeycomb ports
    c.box3(6, 10, 20, 4, 11, "coolwhite", tt=4, ft=2, seed=422)
    c.box3(8, 6, 16, 3, 4, "white", tt=5, ft=4, seed=423)
    c.R(9, 15, 14, 5, "kuro", 1)
    c.R(10, 16, 5, 3, "orange", 4)
    c.HL(11, 16, 3, "orange", 5)
    c.R(17, 16, 5, 3, "orange", 4)
    c.HL(18, 16, 3, "orange", 5)
    # Orbiting silver-winged pollinator micro-drones flanking upper left & right
    tuft(c, 2, 8, 3, 2, "white", 6)
    tuft(c, 3, 9, 2, 2, "orange", 5)
    tuft(c, 27, 9, 3, 2, "white", 6)
    tuft(c, 27, 10, 2, 2, "orange", 5)
    cleanup_confetti(c)
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def build_craft_plasma_grow_lantern(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-craft-plasma-grow-lantern (32x48, 2x3): Solar-spectrum plasma grow-lantern column over moss."""
    c = MaterialCanvas(32, 48, ramps)
    # Moss-ringed titanium pathway base (y=35..44)
    orbital_pod_ring(
        c, 16, 37, 11, 3, 6,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="moss", seed=431,
    )
    canopy_lobe(c, 11, 36, 5, 3, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=432)
    # Brushed-steel support column (y=21..37)
    c.post(14, 21, 37, "steel", w=4, t=4)
    # Solar-spectrum plasma lantern head with 3/4 white-titanium cap (y=6..21)
    c.box3(8, 10, 16, 3, 11, "steel", tt=5, ft=2, seed=433)
    c.R(10, 13, 12, 7, "orange", 3)
    c.R(11, 14, 10, 5, "orange", 4)
    c.R(12, 15, 8, 3, "orange", 5)
    c.box3(7, 6, 18, 4, 3, "white", tt=6, ft=4, seed=434)
    c.HL(11, 7, 10, "teal", 5)
    cleanup_confetti(c)
    c.foot_shadow(5, 45, 22, h=2, mat="ink", t=0)
    return c


def build_flora_glow_spore_grate(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-flora-glow-spore-grate (32x32, 2x2, decal) [base v1]: Orbital steel deck-grate with moss & xeno-spores."""
    c = MaterialCanvas(32, 32, ramps)
    # Walkable 3/4 orbital deck grate occupying all 4 16x16 cells
    c.F(2, 3, 28, 26, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "steel", 4, s=441, scale=3))
    c.HL(2, 3, 28, "white", 5)
    c.HL(2, 28, 28, "kuro", 2)
    for gx in range(5, 28, 4):
        c.VL(gx, 6, 20, "kuro", 1)
        c.VL(gx + 1, 6, 20, "steel", 5)
    c.HL(3, 15, 26, "white", 5)
    # Emerald moss clusters & glowing cyan-teal xeno-spores across quadrants
    canopy_lobe(c, 10, 11, 6, 4, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=442)
    canopy_lobe(c, 22, 20, 6, 4, main_mat="foliage", sec_mat="moss", tones=(1, 2, 4, 5, 6), seed=443)
    for sx, sy in ((8, 10), (12, 21), (21, 9), (23, 19)):
        tuft(c, sx, sy, 3, 2, "teal", 5)
        c.P(sx, sy, "glass", 6)
    cleanup_confetti(c)
    return c


def build_water_condensation_ripple(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-water-condensation-ripple (32x32, 2x2, decal): Concentric cyan-blue condensation water ripple decal."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.0, 16.5, 13.5, 10.5, "tile", (2, 3, 4, 5), seed=451)
    water_fill_ell(c, 16.0, 16.0, 11.5, 8.5, water_mat="blue", hi_mat="teal", seed=452)
    # Concentric 3/4 cyan-white condensation ripple rings
    for rx, ry, mt, tn in ((8.5, 6.0, "teal", 5), (4.5, 3.2, "glass", 6)):
        for deg in range(0, 360, 8):
            rad = deg * 3.14159 / 180.0
            import math as _m
            px = int(round(16.0 + _m.cos(rad) * rx))
            py = int(round(16.0 + _m.sin(rad) * ry))
            c.P(px, py, mt, tn)
    tuft(c, 15, 15, 3, 2, "white", 6)
    tuft(c, 5, 22, 3, 2, "teal", 4)
    tuft(c, 24, 9, 3, 2, "teal", 4)
    cleanup_confetti(c)
    return c


def build_flora_xeno_petal_drift(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-flora-xeno-petal-drift (32x32, 2x2, decal): Bioluminescent pink-and-cyan xeno blossom petal drift."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.0, 16.0, 13.5, 10.8, "moss", (0, 1, 2, 3), seed=461)
    canopy_lobe(c, 12, 13, 7, 5, main_mat="foliage", sec_mat="moss", tones=(1, 2, 3, 4, 5), seed=462)
    canopy_lobe(c, 21, 19, 7, 5, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=463)
    # Diagonal drift of bioluminescent pink, white & cyan xeno-petals across all 4 quadrants
    for px, py, pw, ph, mt, tn in (
        (5, 8, 5, 3, "pink", 5),
        (11, 10, 5, 3, "pink", 4),
        (13, 11, 3, 2, "white", 6),
        (16, 14, 6, 3, "pink", 5),
        (22, 9, 4, 2, "teal", 5),
        (8, 19, 5, 2, "teal", 5),
        (14, 19, 5, 3, "pink", 5),
        (16, 20, 3, 2, "white", 6),
        (21, 21, 5, 2, "glass", 6),
    ):
        tuft(c, px, py, pw, ph, mt, tn)
    cleanup_confetti(c)
    return c


def build_flora_hex_turf_stepping(ramps: PaletteRamps) -> MaterialCanvas:
    """sf-sf05-flora-hex-turf-stepping (48x32, 3x2, decal): Interlocking white-titanium hex stepping plates in oxygen turf."""
    c = MaterialCanvas(48, 32, ramps)
    # Lush emerald biodome oxygen turf spanning all 6 16x16 cells
    pad_ell(c, 24.0, 16.0, 21.5, 13.0, "lawn", (0, 1, 2, 4, 5), seed=471)
    # Four interlocking foreshortened 3/4 white-titanium hexagonal stepping plates
    for hx, hy in ((13.0, 12.0), (26.0, 10.5), (21.0, 20.0), (34.5, 19.0)):
        pad_ell(c, hx, hy + 1.0, 6.2, 3.8, "steel", (1, 2, 3), seed=472)
        pad_ell(c, hx, hy, 5.8, 3.5, "white", (3, 4, 5, 6), seed=473, rim_dark=False)
        c.HL(int(hx - 2), int(hy), 4, "teal", 5)
    tuft(c, 7, 20, 4, 2, "green", 5)
    tuft(c, 38, 10, 4, 2, "teal", 5)
    cleanup_confetti(c)
    return c


BUILDERS = {
    "sf-sf05-ruin-terraform-beacon": build_ruin_terraform_beacon,
    "sf-sf05-craft-pollinator-drone-pod": build_craft_pollinator_drone_pod,
    "sf-sf05-craft-biodome-bee-hive": build_craft_biodome_bee_hive,
    "sf-sf05-craft-plasma-grow-lantern": build_craft_plasma_grow_lantern,
    "sf-sf05-flora-glow-spore-grate": build_flora_glow_spore_grate,
    "sf-sf05-water-condensation-ripple": build_water_condensation_ripple,
    "sf-sf05-flora-xeno-petal-drift": build_flora_xeno_petal_drift,
    "sf-sf05-flora-hex-turf-stepping": build_flora_hex_turf_stepping,
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    for iid, fn in BUILDERS.items():
        p = fn(ramps).save(OUT_DIR / f"{iid}.png")
        print(f"Saved {p.name}")


if __name__ == "__main__":
    main()
