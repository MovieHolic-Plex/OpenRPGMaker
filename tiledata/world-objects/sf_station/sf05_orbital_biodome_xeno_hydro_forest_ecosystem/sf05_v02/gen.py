#!/usr/bin/env python3
"""sf05_v02 generator: 8 non-mirrored sibling variants (-v2, -v3) for coral bonsai, kelp tank, crystal shroom & spore grate."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps, tex_cluster  # noqa: E402
from _craft import (  # noqa: E402
    bio_glass_column,
    canopy_lobe,
    cleanup_confetti,
    crystal_spire,
    enforce_exact_base_mask,
    limb,
    orbital_pod_ring,
    orbital_rect_planter,
    pad_ell,
    tuft,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_coral_bonsai_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Right-sweeping cascade pink-crimson coral bonsai in circular white aero-pod + left crystal shoot (48x48)."""
    c = MaterialCanvas(48, 48, ramps)
    orbital_pod_ring(
        c, 24, 34, 16, 4, 7,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="moss", seed=601,
    )
    crystal_spire(c, 13, 34, 9, 21, 2.8, mat="blue", hi_mat="glass", core_mat="teal")
    limb(c, [(23, 35), (27, 25), (33, 19)], 5.8, 3.8, "brick", (1, 2, 4, 5), bark_seed=51)
    limb(c, [(26, 26), (17, 15)], 4.2, 2.8, "brick", (1, 3, 4, 5))

    canopy_lobe(c, 35, 20, 10, 6, main_mat="pink", sec_mat="red", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=602)
    canopy_lobe(c, 17, 13, 11, 6, main_mat="pink", sec_mat="teal", hi_mat="white", tones=(1, 2, 4, 5, 5), hi_tone=6, seed=603)
    canopy_lobe(c, 29, 11, 11, 6, main_mat="red", sec_mat="pink", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=604)
    cleanup_confetti(c)
    c.foot_shadow(8, 45, 32, h=2, mat="ink", t=0)
    return c


def build_coral_bonsai_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-trunk cyan-and-rose table coral bonsai in brushed-platinum beveled box (48x48)."""
    c = MaterialCanvas(48, 48, ramps)
    orbital_rect_planter(
        c, 6, 33, 36, 5, 6,
        body_mat="coolwhite", rim_mat="white", trim_mat="steel", soil_mat="moss", led_mat="pink", seed=605,
    )
    limb(c, [(19, 35), (15, 25), (13, 17)], 4.8, 3.2, "wood", (1, 2, 4, 5), bark_seed=52)
    limb(c, [(28, 35), (32, 24), (34, 15)], 5.0, 3.4, "wood", (0, 2, 3, 5), bark_seed=53)

    canopy_lobe(c, 13, 17, 10, 6, main_mat="teal", sec_mat="pink", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=606)
    canopy_lobe(c, 34, 15, 11, 6, main_mat="pink", sec_mat="red", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=607)
    canopy_lobe(c, 23, 9, 12, 6, main_mat="teal", sec_mat="blue", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=608)
    tuft(c, 21, 34, 5, 2, "pink", 5)
    cleanup_confetti(c)
    c.foot_shadow(6, 45, 36, h=2, mat="ink", t=0)
    return c


def build_plasma_kelp_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Square white-titanium base bio-tank with emerald kelp & glowing orange bio-nodules (32x48)."""
    c = MaterialCanvas(32, 48, ramps)
    orbital_rect_planter(
        c, 4, 35, 24, 4, 6,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="teal", seed=611,
    )
    bio_glass_column(
        c, 16, 7, 10, 3, 28,
        glass_mat="glass", cap_mat="coolwhite", trim_mat="steel", core_mat="green", seed=612,
    )
    limb(c, [(12, 34), (15, 24), (12, 13)], 3.0, 2.2, "teal", (2, 3, 4, 5))
    limb(c, [(19, 34), (17, 22), (20, 12)], 3.2, 2.2, "foliage", (1, 3, 5, 6))
    tuft(c, 13, 16, 3, 2, "orange", 5)
    tuft(c, 18, 25, 3, 2, "orange", 4)
    cleanup_confetti(c)
    c.foot_shadow(4, 45, 24, h=2, mat="ink", t=0)
    return c


def build_plasma_kelp_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Double-chamber clamped glass bio-tank with cyan-and-pink spiral plasma-kelp (32x48)."""
    c = MaterialCanvas(32, 48, ramps)
    orbital_pod_ring(
        c, 16, 37, 12, 3, 6,
        body_mat="steel", trim_mat="kuro", led_mat="pink", soil_mat="steel", seed=615,
    )
    bio_glass_column(
        c, 16, 8, 10, 3, 28,
        glass_mat="glass", cap_mat="white", trim_mat="steel", core_mat="teal", seed=616,
    )
    # Mid-height white-titanium pressure clamp ring dividing upper & lower chambers
    orbital_pod_ring(
        c, 16, 22, 11, 3, 3,
        body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="teal", seed=617,
    )
    limb(c, [(13, 35), (18, 28)], 3.2, 2.4, "pink", (2, 3, 4, 5))
    limb(c, [(18, 19), (13, 12)], 3.2, 2.4, "pink", (2, 3, 4, 5))
    cleanup_confetti(c)
    c.foot_shadow(4, 45, 24, h=2, mat="ink", t=0)
    return c


def build_crystal_shroom_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Left-leaning giant indigo-sapphire crystal mushroom + twin seafoam caps in square white tray (32x32)."""
    c = MaterialCanvas(32, 32, ramps)
    orbital_rect_planter(
        c, 4, 20, 24, 4, 5,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="teal", seed=621,
    )
    limb(c, [(13, 21), (10, 10)], 3.8, 2.8, "coolwhite", (1, 3, 4, 5))
    canopy_lobe(c, 10, 8, 8, 5, main_mat="navy", sec_mat="blue", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=622)
    limb(c, [(20, 21), (22, 14)], 3.0, 2.2, "coolwhite", (1, 2, 4, 5))
    canopy_lobe(c, 22, 13, 6, 4, main_mat="teal", sec_mat="blue", hi_mat="white", tones=(1, 2, 4, 5, 5), hi_tone=6, seed=623)
    crystal_spire(c, 17, 21, 18, 13, 2.4, mat="blue", hi_mat="glass", core_mat="teal")
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_crystal_shroom_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Central sapphire crystal spire ringed by cyan-and-pink xeno-shroom caps in dark steel pod (32x32)."""
    c = MaterialCanvas(32, 32, ramps)
    orbital_pod_ring(
        c, 16, 22, 12, 3, 5,
        body_mat="steel", trim_mat="kuro", led_mat="teal", soil_mat="moss", seed=625,
    )
    crystal_spire(c, 16, 22, 16, 5, 3.6, mat="blue", hi_mat="glass", core_mat="teal")
    for sx, sy, crx, cry, cm, hm, sd in (
        (9, 14, 5, 4, "pink", "white", 626),
        (23, 14, 5, 4, "teal", "glass", 627),
        (14, 18, 5, 3, "teal", "glass", 628),
    ):
        limb(c, [(sx, 22), (sx, sy + 1)], 2.8, 2.2, "coolwhite", (1, 3, 4, 5))
        canopy_lobe(c, sx, sy, crx, cry, main_mat=cm, sec_mat="blue", hi_mat=hm, tones=(1, 2, 3, 4, 5), hi_tone=6, seed=sd)
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_spore_grate_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Horizontal-slotted white-and-steel hatch grate with diagonal cyan conduit & moss corners (32x32, decal)."""
    c = MaterialCanvas(32, 32, ramps)
    c.F(2, 3, 28, 26, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "coolwhite", 3, s=631, scale=3))
    for gy in range(6, 27, 4):
        c.HL(5, gy, 22, "kuro", 1)
        c.HL(5, gy + 1, 22, "steel", 4)
    limb(c, [(4, 24), (16, 16), (28, 8)], 2.4, 2.2, "teal", (2, 4, 5, 5))
    canopy_lobe(c, 22, 10, 6, 4, main_mat="foliage", sec_mat="moss", tones=(1, 2, 3, 5, 6), seed=632)
    canopy_lobe(c, 10, 21, 6, 4, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=633)
    tuft(c, 7, 9, 4, 2, "pink", 5)
    tuft(c, 21, 21, 4, 2, "teal", 5)
    cleanup_confetti(c)
    return c


def build_spore_grate_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Four-quadrant slate-steel orbital vent plate with central moss ring & cyan-orange spores (32x32, decal)."""
    c = MaterialCanvas(32, 32, ramps)
    c.F(2, 3, 28, 26, lambda wx, wy, lx, ly: tex_cluster(wx, wy, "tile", 3, s=635, scale=3))
    c.HL(2, 15, 28, "white", 5)
    c.VL(15, 3, 26, "white", 5)
    for qx, qy in ((5, 6), (18, 6), (5, 18), (18, 18)):
        c.R(qx, qy, 9, 7, "kuro", 1)
        c.HL(qx + 1, qy + 3, 7, "steel", 4)
    pad_ell(c, 16.0, 16.0, 7.5, 5.5, "moss", (1, 2, 3, 5), seed=636)
    for sx, sy, mt in ((7, 8, "teal"), (22, 9, "glass"), (8, 21, "glass"), (21, 20, "orange"), (15, 15, "teal")):
        tuft(c, sx, sy, 3, 2, mt, 5)
    cleanup_confetti(c)
    return c


BUILDERS = {
    "sf-sf05-tree-xeno-coral-bonsai-v2": (build_coral_bonsai_v2, "pink", 4),
    "sf-sf05-tree-xeno-coral-bonsai-v3": (build_coral_bonsai_v3, "teal", 4),
    "sf-sf05-bush-glow-plasma-kelp-v2": (build_plasma_kelp_v2, "teal", 4),
    "sf-sf05-bush-glow-plasma-kelp-v3": (build_plasma_kelp_v3, "teal", 4),
    "sf-sf05-bush-crystal-xeno-shroom-v2": (build_crystal_shroom_v2, "blue", 4),
    "sf-sf05-bush-crystal-xeno-shroom-v3": (build_crystal_shroom_v3, "teal", 4),
    "sf-sf05-flora-glow-spore-grate-v2": (build_spore_grate_v2, "moss", 3),
    "sf-sf05-flora-glow-spore-grate-v3": (build_spore_grate_v3, "moss", 3),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    cat = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = cat["batches"]["sf05_v02"]["items"]
    gen_arrs: dict[str, np.ndarray] = {}
    by_base: dict[str, list[str]] = {}
    for it in items:
        iid = it["id"]
        fn, fmat, ft = BUILDERS[iid]
        mc = fn(ramps)
        im = enforce_exact_base_mask(mc, CAT_DIR / it["basePng"], iid, fill_mat=fmat, fill_tone=ft)
        im.save(OUT_DIR / f"{iid}.png")
        gen_arrs[iid] = np.array(im, dtype=np.uint8)
        by_base.setdefault(it["variantOf"], []).append(iid)
        print(f"Saved {iid}.png")
    for bid, sibs in by_base.items():
        a, b = gen_arrs[sibs[0]], gen_arrs[sibs[1]]
        assert not np.array_equal(a, b) and not np.array_equal(a, np.fliplr(b)), f"{bid}: sibling collision"
    print("sf05_v02 verified OK.")


if __name__ == "__main__":
    main()
