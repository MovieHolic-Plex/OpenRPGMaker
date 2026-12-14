#!/usr/bin/env python3
"""sf05_v01 generator: 8 non-mirrored sibling variants (-v2, -v3) for sf05 primary trees."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np

REPO_ROOT = Path("/home/main/.t3/worktrees/OpenRPGMaker/t3-a8b54361-ed93512e7eaadfb9")
CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "harness/object-gen-v2"))
sys.path.insert(0, str(CAT_DIR))

from objectgen_v2.primitives import MaterialCanvas, PaletteRamps  # noqa: E402
from _craft import (  # noqa: E402
    bio_glass_column,
    canopy_lobe,
    cleanup_confetti,
    enforce_exact_base_mask,
    limb,
    orbital_pod_ring,
    orbital_rect_planter,
    palm_frond_plate,
    tuft,
    weeping_strands,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/hunter-gate.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_birch_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Three-stem asymmetric silver-birch in beveled square white aero-planter (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_rect_planter(
        c, 7, 48, 34, 5, 8,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="lawn", led_mat="teal", seed=501,
    )
    limb(c, [(19, 50), (14, 37), (12, 24)], 5.0, 3.4, "white", (1, 3, 5, 6), bark_seed=31, lenticels=True)
    limb(c, [(25, 50), (26, 35), (28, 19)], 5.6, 3.6, "coolwhite", (1, 3, 4, 5), bark_seed=32, lenticels=True)
    limb(c, [(31, 50), (35, 39), (37, 29)], 4.4, 3.0, "coolwhite", (1, 2, 4, 5), bark_seed=33, lenticels=True)

    canopy_lobe(c, 12, 23, 10, 8, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=502)
    canopy_lobe(c, 36, 28, 10, 7, main_mat="teal", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=503)
    canopy_lobe(c, 24, 18, 13, 8, main_mat="green", sec_mat="teal", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=504)
    canopy_lobe(c, 28, 9, 12, 7, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(2, 3, 4, 5, 6), hi_tone=5, seed=505)
    canopy_lobe(c, 15, 13, 9, 6, main_mat="teal", sec_mat="green", hi_mat="teal", tones=(1, 2, 4, 5, 5), hi_tone=5, seed=506)
    c.post(33, 43, 50, "steel", w=2, t=4)
    c.R(33, 41, 2, 2, "teal", 5)
    cleanup_confetti(c)
    c.foot_shadow(7, 61, 34, h=2, mat="ink", t=0)
    return c


def build_birch_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Right-curving forked silver-birch with pagoda-tier seafoam shelves in platinum ring (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_pod_ring(
        c, 24, 50, 15, 4, 8,
        body_mat="coolwhite", trim_mat="steel", led_mat="blue", soil_mat="moss", seed=507,
    )
    limb(c, [(21, 50), (26, 36), (25, 20)], 6.2, 4.0, "white", (1, 3, 5, 6), bark_seed=34, lenticels=True)
    limb(c, [(25, 35), (12, 29)], 4.0, 2.6, "coolwhite", (1, 3, 4, 5))
    limb(c, [(26, 30), (37, 24)], 4.0, 2.6, "coolwhite", (1, 2, 4, 5))

    canopy_lobe(c, 12, 29, 10, 7, main_mat="teal", sec_mat="foliage", hi_mat="green", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=508)
    canopy_lobe(c, 36, 24, 10, 7, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=509)
    canopy_lobe(c, 24, 19, 14, 8, main_mat="foliage", sec_mat="teal", hi_mat="teal", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=510)
    canopy_lobe(c, 22, 9, 12, 7, main_mat="green", sec_mat="teal", hi_mat="teal", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=511)
    tuft(c, 15, 49, 5, 2, "green", 5)
    cleanup_confetti(c)
    c.foot_shadow(9, 61, 30, h=2, mat="ink", t=0)
    return c


def build_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Asymmetric right-swept cyan-sapphire xeno-willow in white-titanium rectangular planter (64x64)."""
    c = MaterialCanvas(64, 64, ramps)
    orbital_rect_planter(
        c, 13, 49, 38, 5, 7,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="teal", seed=515,
    )
    limb(c, [(27, 51), (24, 37), (29, 24)], 7.6, 5.0, "darkwood", (0, 2, 4, 5), bark_seed=35)
    limb(c, [(25, 33), (14, 22)], 4.6, 3.0, "darkwood", (1, 3, 4, 5))
    limb(c, [(29, 30), (48, 21)], 4.8, 3.0, "darkwood", (0, 2, 3, 4))

    canopy_lobe(c, 16, 20, 13, 8, main_mat="teal", sec_mat="foliage", tones=(0, 1, 3, 4, 5), seed=516)
    canopy_lobe(c, 46, 20, 15, 8, main_mat="blue", sec_mat="teal", tones=(0, 1, 2, 4, 5), seed=517)
    weeping_strands(c, 15, 23, 10, 19, mat="green", tip_mat="teal", count=7, seed=518)
    weeping_strands(c, 46, 23, 13, 23, mat="teal", tip_mat="glass", count=9, seed=519)
    weeping_strands(c, 30, 25, 9, 17, mat="blue", tip_mat="glass", count=6, seed=520)
    canopy_lobe(c, 21, 13, 13, 7, main_mat="teal", sec_mat="green", hi_mat="glass", tones=(1, 2, 4, 5, 5), hi_tone=6, seed=521)
    canopy_lobe(c, 41, 12, 14, 8, main_mat="teal", sec_mat="blue", hi_mat="coolwhite", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=522)
    cleanup_confetti(c)
    c.foot_shadow(13, 61, 38, h=2, mat="ink", t=0)
    return c


def build_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-crown cyan-and-pink dual-spectrum bioluminescent xeno-willow in white aero-pod (64x64)."""
    c = MaterialCanvas(64, 64, ramps)
    orbital_pod_ring(
        c, 33, 50, 17, 4, 8,
        body_mat="white", trim_mat="steel", led_mat="pink", soil_mat="moss", seed=525,
    )
    limb(c, [(32, 51), (26, 37), (20, 24)], 6.6, 4.2, "wood", (1, 2, 4, 5), bark_seed=36)
    limb(c, [(35, 51), (41, 37), (46, 23)], 6.4, 4.2, "wood", (0, 2, 3, 5), bark_seed=37)

    weeping_strands(c, 18, 24, 12, 22, mat="teal", tip_mat="pink", count=8, seed=526)
    weeping_strands(c, 46, 24, 12, 21, mat="teal", tip_mat="glass", count=8, seed=527)
    weeping_strands(c, 32, 25, 9, 18, mat="blue", tip_mat="pink", count=6, seed=528)
    canopy_lobe(c, 19, 16, 14, 8, main_mat="teal", sec_mat="pink", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=529)
    canopy_lobe(c, 45, 16, 14, 8, main_mat="teal", sec_mat="blue", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=530)
    canopy_lobe(c, 32, 10, 14, 7, main_mat="teal", sec_mat="pink", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=531)
    cleanup_confetti(c)
    c.foot_shadow(16, 61, 34, h=2, mat="ink", t=0)
    return c


def build_palm_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Right-leaning S-curve spiral palm + basal left pup sprout in white rectangular planter (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_rect_planter(
        c, 8, 49, 32, 5, 7,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="teal", seed=535,
    )
    # Main right-leaning spiral trunk + small left offshoot pup trunk
    limb(c, [(23, 51), (28, 36), (27, 19)], 6.6, 4.6, "brick", (0, 2, 4, 5), bark_seed=38, spiral=True)
    limb(c, [(17, 51), (13, 41), (12, 33)], 4.2, 3.0, "brick", (1, 2, 4, 5), bark_seed=39, spiral=True)

    # Lower left pup fronds
    palm_frond_plate(c, 12, 33, 3, 27, 4.0, 2.8, mat="green", hi_mat="teal", seed=536)
    palm_frond_plate(c, 13, 33, 21, 28, 3.5, 2.6, mat="teal", hi_mat="green", seed=537)
    # Main upper crown fronds
    palm_frond_plate(c, 27, 18, 7, 10, 6.0, 3.3, mat="foliage", hi_mat="teal", seed=538)
    palm_frond_plate(c, 27, 18, 44, 12, 5.5, 3.3, mat="foliage", hi_mat="teal", seed=539)
    palm_frond_plate(c, 27, 19, 26, 4, 2.5, 3.4, mat="teal", hi_mat="green", seed=540)
    palm_frond_plate(c, 26, 20, 7, 24, 6.0, 3.5, mat="teal", hi_mat="green", seed=541)
    palm_frond_plate(c, 28, 20, 45, 27, 6.0, 3.5, mat="green", hi_mat="teal", seed=542)
    palm_frond_plate(c, 28, 21, 38, 34, 4.0, 3.2, mat="foliage", hi_mat="teal", seed=543)

    canopy_lobe(c, 27, 17, 7, 5, main_mat="teal", sec_mat="green", hi_mat="glass", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=544)
    for bx, by, bm in ((21, 21, "pink"), (31, 22, "orange"), (11, 34, "pink")):
        tuft(c, bx, by, 4, 3, bm, 5)
    cleanup_confetti(c)
    c.foot_shadow(8, 61, 32, h=2, mat="ink", t=0)
    return c


def build_palm_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-headed forked spiral alien spore-palm in brushed-steel deck collar (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_pod_ring(
        c, 24, 51, 15, 4, 7,
        body_mat="steel", trim_mat="kuro", led_mat="teal", soil_mat="moss", seed=545,
    )
    limb(c, [(24, 51), (20, 37), (16, 23)], 6.0, 4.2, "wood", (1, 2, 4, 5), bark_seed=40, spiral=True)
    limb(c, [(25, 46), (30, 32), (32, 16)], 5.6, 4.0, "wood", (0, 2, 3, 5), bark_seed=41, spiral=True)

    # Left lower crown (cx=16, cy=23)
    palm_frond_plate(c, 16, 23, 3, 16, 4.5, 3.2, mat="teal", hi_mat="green", seed=546)
    palm_frond_plate(c, 16, 24, 3, 31, 4.5, 3.3, mat="green", hi_mat="teal", seed=547)
    palm_frond_plate(c, 17, 23, 27, 28, 3.5, 3.0, mat="foliage", hi_mat="teal", seed=548)
    canopy_lobe(c, 16, 21, 6, 4, main_mat="teal", sec_mat="green", tones=(2, 3, 4, 5, 5), seed=549)
    tuft(c, 13, 25, 4, 3, "orange", 5)

    # Right taller crown (cx=32, cy=16)
    palm_frond_plate(c, 32, 15, 13, 7, 5.0, 3.3, mat="foliage", hi_mat="teal", seed=550)
    palm_frond_plate(c, 32, 15, 45, 9, 4.5, 3.2, mat="teal", hi_mat="green", seed=551)
    palm_frond_plate(c, 33, 16, 45, 26, 5.5, 3.4, mat="teal", hi_mat="green", seed=552)
    palm_frond_plate(c, 31, 16, 20, 20, 3.5, 3.0, mat="green", hi_mat="teal", seed=553)
    canopy_lobe(c, 32, 14, 6, 4, main_mat="green", sec_mat="teal", hi_mat="glass", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=554)
    tuft(c, 29, 18, 4, 3, "pink", 5)
    tuft(c, 34, 19, 3, 3, "orange", 5)

    cleanup_confetti(c)
    c.foot_shadow(9, 61, 30, h=2, mat="ink", t=0)
    return c


def build_algae_column_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin narrow glass hydro-tubes in white rectangular base with asymmetric two-tier citrus crown (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_rect_planter(
        c, 8, 50, 32, 5, 7,
        body_mat="white", rim_mat="coolwhite", trim_mat="steel", soil_mat="moss", led_mat="teal", seed=561,
    )
    # Twin side-by-side pressurized algae tubes spanning x=12..36 (occupying all 3 columns!)
    bio_glass_column(c, 18, 28, 5, 3, 22, glass_mat="glass", cap_mat="white", trim_mat="steel", core_mat="teal", seed=562)
    bio_glass_column(c, 30, 28, 5, 3, 22, glass_mat="glass", cap_mat="white", trim_mat="steel", core_mat="green", seed=563)
    c.post(23, 26, 51, "white", w=2, t=5)

    # Asymmetric lush citrus canopy (taller left dome, lower right shelf)
    canopy_lobe(c, 14, 21, 11, 8, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=564)
    canopy_lobe(c, 34, 24, 11, 7, main_mat="foliage", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=565)
    canopy_lobe(c, 25, 17, 13, 8, main_mat="green", sec_mat="foliage", hi_mat="green", tones=(1, 2, 4, 5, 5), hi_tone=5, seed=566)
    canopy_lobe(c, 18, 9, 12, 7, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(2, 3, 4, 5, 6), hi_tone=5, seed=567)
    for fx, fy in ((10, 20), (17, 11), (26, 15), (35, 22), (22, 22)):
        tuft(c, fx, fy, 3, 2, "orange", 5)
    cleanup_confetti(c)
    c.foot_shadow(8, 61, 32, h=2, mat="ink", t=0)
    return c


def build_algae_column_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Clamped bioreactor algae column with cyan-pink status collar & tiered citrus bonsai crown (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    orbital_pod_ring(
        c, 24, 51, 15, 4, 7,
        body_mat="coolwhite", trim_mat="steel", led_mat="pink", soil_mat="moss", seed=571,
    )
    bio_glass_column(c, 24, 26, 9, 3, 24, glass_mat="glass", cap_mat="white", trim_mat="steel", core_mat="teal", seed=572)
    # Mid-column white-titanium pressure clamp ring (x=13..35 ensures row 2 cells 0,1,2 occupied!)
    orbital_pod_ring(c, 24, 38, 11, 3, 3, body_mat="white", trim_mat="steel", led_mat="teal", soil_mat="green", seed=573)

    # Sculpted three-pad bonsai citrus canopy + bright orange fruit clusters
    canopy_lobe(c, 13, 24, 10, 6, main_mat="foliage", sec_mat="green", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=574)
    canopy_lobe(c, 35, 22, 10, 7, main_mat="green", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=575)
    canopy_lobe(c, 25, 16, 14, 8, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=576)
    canopy_lobe(c, 27, 8, 11, 6, main_mat="green", sec_mat="foliage", hi_mat="green", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=577)
    for fx, fy in ((12, 23), (21, 16), (30, 10), (36, 21), (26, 20)):
        tuft(c, fx, fy, 3, 2, "orange", 4)
        c.P(fx, fy, "orange", 5)
    cleanup_confetti(c)
    c.foot_shadow(9, 61, 30, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "sf-sf05-tree-aeropod-silver-birch-v2": (build_birch_v2, "foliage", 4),
    "sf-sf05-tree-aeropod-silver-birch-v3": (build_birch_v3, "foliage", 4),
    "sf-sf05-tree-glow-xeno-willow-v2": (build_willow_v2, "teal", 4),
    "sf-sf05-tree-glow-xeno-willow-v3": (build_willow_v3, "teal", 4),
    "sf-sf05-tree-alien-spore-palm-v2": (build_palm_v2, "teal", 4),
    "sf-sf05-tree-alien-spore-palm-v3": (build_palm_v3, "teal", 4),
    "sf-sf05-tree-hydro-algae-column-v2": (build_algae_column_v2, "foliage", 4),
    "sf-sf05-tree-hydro-algae-column-v3": (build_algae_column_v3, "foliage", 4),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    cat = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = cat["batches"]["sf05_v01"]["items"]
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
    print("sf05_v01 verified OK.")


if __name__ == "__main__":
    main()
