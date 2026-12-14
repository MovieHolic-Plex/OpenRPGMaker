#!/usr/bin/env python3
"""cp04_v01 generator: 8 non-mirrored sibling variants (-v2, -v3) for cp04 primary trees."""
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
from _craft import bamboo_culm, canopy_lobe, cleanup_confetti, cyber_planter, enforce_exact_base_mask, holo_ring_pedestal, limb, tuft, weeping_strands  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_sakura_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Left-leaning twin-bough cyber-sakura in cyan-trimmed planter (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    cyber_planter(c, 7, 48, 34, 5, 8, body_mat="ibushi", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=501)
    limb(c, [(26, 50), (21, 37), (18, 25)], 6.6, 4.4, "kuro", (0, 2, 4, 6), bark_seed=31)
    limb(c, [(22, 36), (34, 24)], 4.4, 2.8, "kuro", (0, 2, 3, 5))
    limb(c, [(19, 30), (10, 21)], 3.8, 2.5, "kuro", (1, 3, 4, 5))
    canopy_lobe(c, 12, 22, 10, 8, main_mat="pink", sec_mat="aka", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=502)
    canopy_lobe(c, 34, 23, 11, 8, main_mat="pink", sec_mat="brick", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=503)
    canopy_lobe(c, 22, 18, 13, 9, main_mat="pink", sec_mat="aka", hi_mat="white", tones=(1, 2, 4, 4, 5), hi_tone=6, seed=504)
    canopy_lobe(c, 16, 10, 11, 7, main_mat="pink", sec_mat="pink", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=505)
    canopy_lobe(c, 31, 13, 10, 6, main_mat="pink", sec_mat="aka", tones=(1, 2, 3, 4, 5), seed=506)
    tuft(c, 29, 49, 5, 2, "pink", 4)
    cleanup_confetti(c)
    c.foot_shadow(7, 61, 34, h=2, mat="ink", t=0)
    return c


def build_sakura_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Multi-tiered upright pagoda-crown cyber-sakura with holo-ring collar (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    holo_ring_pedestal(c, 24, 50, 15, 4, 8, metal_mat="kuro", neon_mat="pink", soil_mat="moss", seed=507)
    limb(c, [(22, 50), (26, 36), (25, 22)], 6.4, 4.2, "kuro", (0, 2, 4, 6), bark_seed=32)
    limb(c, [(25, 34), (13, 28)], 4.0, 2.6, "kuro", (1, 2, 4, 5))
    limb(c, [(26, 31), (37, 25)], 4.0, 2.6, "kuro", (0, 2, 3, 5))
    canopy_lobe(c, 13, 28, 10, 7, main_mat="pink", sec_mat="brick", hi_mat="white", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=508)
    canopy_lobe(c, 35, 26, 11, 7, main_mat="pink", sec_mat="aka", hi_mat="pink", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=509)
    canopy_lobe(c, 25, 19, 14, 8, main_mat="pink", sec_mat="aka", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=510)
    canopy_lobe(c, 25, 9, 12, 7, main_mat="pink", sec_mat="white", hi_mat="white", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=511)
    tuft(c, 14, 50, 4, 2, "pink", 5)
    cleanup_confetti(c)
    c.foot_shadow(9, 61, 30, h=2, mat="ink", t=0)
    return c


def build_willow_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Asymmetric right-swept cyan & emerald fiber-optic willow in square steel planter (64x64)."""
    c = MaterialCanvas(64, 64, ramps)
    cyber_planter(c, 14, 49, 36, 5, 7, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="teal", seed=515)
    limb(c, [(28, 51), (25, 37), (29, 24)], 7.6, 5.0, "kuro", (1, 2, 4, 6), bark_seed=34)
    limb(c, [(26, 32), (15, 21)], 4.5, 3.0, "steel", (1, 3, 5, 6))
    limb(c, [(29, 30), (47, 21)], 4.8, 3.0, "steel", (1, 2, 4, 5))
    canopy_lobe(c, 17, 20, 13, 8, main_mat="teal", sec_mat="green", tones=(0, 1, 3, 4, 5), seed=516)
    canopy_lobe(c, 45, 20, 15, 8, main_mat="teal", sec_mat="blue", tones=(0, 1, 2, 4, 5), seed=517)
    weeping_strands(c, 16, 23, 10, 19, mat="green", tip_mat="teal", count=7, seed=518)
    weeping_strands(c, 45, 23, 13, 23, mat="teal", tip_mat="glass", count=9, seed=519)
    weeping_strands(c, 31, 26, 9, 17, mat="teal", tip_mat="coolwhite", count=6, seed=520)
    canopy_lobe(c, 22, 13, 13, 7, main_mat="teal", sec_mat="foliage", hi_mat="coolwhite", tones=(1, 2, 4, 5, 5), hi_tone=5, seed=521)
    canopy_lobe(c, 40, 13, 14, 8, main_mat="teal", sec_mat="blue", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=522)
    cleanup_confetti(c)
    c.foot_shadow(14, 61, 36, h=2, mat="ink", t=0)
    return c


def build_willow_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-forked cyan-magenta bioluminescent willow over double holo-collar (64x64)."""
    c = MaterialCanvas(64, 64, ramps)
    holo_ring_pedestal(c, 33, 50, 17, 4, 8, metal_mat="ibushi", neon_mat="pink", soil_mat="moss", seed=525)
    limb(c, [(33, 51), (36, 38), (34, 26)], 7.4, 4.8, "steel", (1, 2, 4, 6), bark_seed=36)
    limb(c, [(34, 34), (19, 24)], 4.6, 3.0, "steel", (1, 3, 5, 6))
    limb(c, [(36, 32), (49, 24)], 4.6, 3.0, "steel", (1, 2, 4, 5))
    weeping_strands(c, 19, 25, 12, 22, mat="teal", tip_mat="pink", count=8, seed=526)
    weeping_strands(c, 47, 25, 11, 20, mat="blue", tip_mat="glass", count=8, seed=527)
    weeping_strands(c, 33, 24, 10, 19, mat="teal", tip_mat="glass", count=7, seed=528)
    canopy_lobe(c, 19, 17, 13, 8, main_mat="teal", sec_mat="blue", hi_mat="glass", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=529)
    canopy_lobe(c, 46, 17, 13, 8, main_mat="teal", sec_mat="pink", hi_mat="pink", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=530)
    canopy_lobe(c, 33, 11, 15, 8, main_mat="teal", sec_mat="green", hi_mat="coolwhite", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=531)
    cleanup_confetti(c)
    c.foot_shadow(15, 61, 36, h=2, mat="ink", t=0)
    return c


def build_bamboo_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Two-clump parted rooftop bamboo stand with central magenta sensor post (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    cyber_planter(c, 6, 49, 36, 5, 7, body_mat="concrete", rim_mat="kuro", soil_mat="moss", neon_mat="pink", seed=535)
    c.post(23, 35, 51, "kuro", w=3, t=3)
    c.R(23, 33, 3, 3, "pink", 5)
    for bx, yt, ln, mt in ((10, 11, -1.0, "green"), (15, 6, 0.5, "foliage"), (29, 7, -0.5, "foliage"), (34, 12, 1.5, "teal"), (38, 18, 2.0, "green")):
        bamboo_culm(c, bx, 51, yt, w=3, lean=ln, mat=mt, node_step=5)
    canopy_lobe(c, 14, 15, 11, 8, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=536)
    canopy_lobe(c, 34, 16, 11, 8, main_mat="foliage", sec_mat="teal", hi_mat="teal", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=537)
    canopy_lobe(c, 12, 28, 8, 6, main_mat="green", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=538)
    canopy_lobe(c, 36, 29, 8, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=539)
    canopy_lobe(c, 24, 9, 12, 6, main_mat="teal", sec_mat="foliage", hi_mat="green", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=540)
    cleanup_confetti(c)
    c.foot_shadow(6, 61, 36, h=2, mat="ink", t=0)
    return c


def build_bamboo_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Dense golden-and-emerald cyber bamboo cluster in round chrome pod (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    holo_ring_pedestal(c, 24, 51, 16, 4, 7, metal_mat="kuro", neon_mat="teal", soil_mat="moss", seed=545)
    for bx, yt, ln, mt in ((13, 16, -2.0, "green"), (18, 9, -1.0, "straw"), (23, 5, 0.0, "foliage"), (28, 8, 1.0, "straw"), (33, 14, 2.0, "teal")):
        bamboo_culm(c, bx, 51, yt, w=3, lean=ln, mat=mt, node_step=6)
    canopy_lobe(c, 15, 24, 10, 7, main_mat="foliage", sec_mat="yellow", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=546)
    canopy_lobe(c, 33, 25, 10, 7, main_mat="teal", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=547)
    canopy_lobe(c, 24, 14, 15, 9, main_mat="foliage", sec_mat="teal", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=548)
    canopy_lobe(c, 22, 7, 10, 5, main_mat="green", sec_mat="yellow", hi_mat="yellow", tones=(2, 3, 4, 5, 5), hi_tone=4, seed=549)
    cleanup_confetti(c)
    c.foot_shadow(8, 61, 32, h=2, mat="ink", t=0)
    return c


def build_ginkgo_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-trunk boulevard golden ginkgo in octagonal neon-pink street grate (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    c.box3(7, 50, 34, 8, 3, "ibushi", tt=4, ft=2, seed=555)
    for gx in range(11, 38, 5):
        c.VL(gx, 51, 6, "kuro", 1)
    c.HL(9, 57, 30, "pink", 5)
    limb(c, [(21, 54), (17, 37), (16, 22)], 5.2, 3.6, "wood", (1, 2, 4, 5), bark_seed=41)
    limb(c, [(26, 54), (30, 38), (32, 24)], 5.0, 3.4, "wood", (0, 2, 3, 5), bark_seed=42)
    canopy_lobe(c, 14, 24, 11, 9, main_mat="yellow", sec_mat="orange", hi_mat="cream", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=556)
    canopy_lobe(c, 33, 25, 11, 9, main_mat="orange", sec_mat="yellow", hi_mat="yellow", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=557)
    canopy_lobe(c, 22, 15, 13, 9, main_mat="yellow", sec_mat="orange", hi_mat="yellow", tones=(2, 3, 4, 4, 5), hi_tone=5, seed=558)
    canopy_lobe(c, 27, 9, 10, 6, main_mat="yellow", sec_mat="cream", hi_mat="cream", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=559)
    tuft(c, 12, 54, 6, 2, "yellow", 5)
    cleanup_confetti(c)
    c.foot_shadow(7, 61, 34, h=2, mat="ink", t=0)
    return c


def build_ginkgo_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Broad umbrella-tier golden-amber ginkgo in raised curb steel grate (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    cyber_planter(c, 8, 50, 32, 5, 6, body_mat="kuro", rim_mat="steel", soil_mat="soil", neon_mat="teal", seed=565)
    limb(c, [(24, 52), (26, 37), (24, 21)], 6.4, 4.2, "cedar", (1, 2, 4, 5), bark_seed=43)
    limb(c, [(25, 34), (13, 27)], 4.0, 2.6, "cedar", (1, 3, 4, 5))
    limb(c, [(26, 33), (36, 26)], 4.0, 2.6, "cedar", (1, 2, 3, 4))
    canopy_lobe(c, 13, 28, 10, 7, main_mat="yellow", sec_mat="foliage", hi_mat="yellow", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=566)
    canopy_lobe(c, 35, 27, 10, 7, main_mat="orange", sec_mat="yellow", tones=(1, 2, 3, 4, 5), seed=567)
    canopy_lobe(c, 24, 20, 15, 9, main_mat="yellow", sec_mat="orange", hi_mat="cream", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=568)
    canopy_lobe(c, 21, 10, 12, 7, main_mat="yellow", sec_mat="yellow", hi_mat="cream", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=569)
    tuft(c, 29, 51, 5, 2, "yellow", 4)
    cleanup_confetti(c)
    c.foot_shadow(8, 61, 32, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "cp-cp04-tree-neon-sakura-planter-v2": (build_sakura_v2, "pink", 4),
    "cp-cp04-tree-neon-sakura-planter-v3": (build_sakura_v3, "pink", 4),
    "cp-cp04-tree-fiber-optic-willow-v2": (build_willow_v2, "teal", 4),
    "cp-cp04-tree-fiber-optic-willow-v3": (build_willow_v3, "teal", 4),
    "cp-cp04-tree-hydro-bamboo-stand-v2": (build_bamboo_v2, "foliage", 4),
    "cp-cp04-tree-hydro-bamboo-stand-v3": (build_bamboo_v3, "foliage", 4),
    "cp-cp04-tree-golden-ginkgo-grate-v2": (build_ginkgo_v2, "yellow", 4),
    "cp-cp04-tree-golden-ginkgo-grate-v3": (build_ginkgo_v3, "yellow", 4),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    cat = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = cat["batches"]["cp04_v01"]["items"]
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
    print("cp04_v01 verified OK.")


if __name__ == "__main__":
    main()
