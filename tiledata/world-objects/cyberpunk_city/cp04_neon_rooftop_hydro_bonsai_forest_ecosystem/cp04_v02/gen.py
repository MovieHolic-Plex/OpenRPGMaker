#!/usr/bin/env python3
"""cp04_v02 generator: 8 non-mirrored sibling variants (-v2, -v3) for cp04 bonsai, pods, ferns & puddle decal."""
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
from _craft import canopy_lobe, cleanup_confetti, cyber_planter, enforce_exact_base_mask, holo_ring_pedestal, limb, pad_ell, tuft, water_fill_ell  # noqa: E402

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_bonsai_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Right-leaning rock-clasping bonsai pine on rectangular neon-pink cyber stand (48x48)."""
    c = MaterialCanvas(48, 48, ramps)
    cyber_planter(c, 9, 33, 30, 5, 7, body_mat="kuro", rim_mat="steel", soil_mat="moss", neon_mat="pink", seed=601)
    canopy_lobe(c, 20, 32, 6, 4, main_mat="ibushi", sec_mat="kuro", tones=(1, 2, 4, 5, 6), seed=602)
    limb(c, [(22, 34), (29, 26), (25, 18), (17, 13)], 5.6, 3.2, "wood", (1, 2, 4, 6), bark_seed=51)
    limb(c, [(28, 25), (37, 21)], 3.4, 2.4, "wood", (0, 2, 4, 5))
    canopy_lobe(c, 36, 19, 9, 5, main_mat="foliage", sec_mat="teal", hi_mat="teal", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=603)
    canopy_lobe(c, 15, 18, 9, 5, main_mat="midori", sec_mat="foliage", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=604)
    canopy_lobe(c, 22, 10, 12, 6, main_mat="foliage", sec_mat="midori", hi_mat="teal", tones=(2, 3, 4, 5, 6), hi_tone=5, seed=605)
    cleanup_confetti(c)
    c.foot_shadow(9, 45, 30, h=2, mat="ink", t=0)
    return c


def build_bonsai_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-crown formal upright cyber bonsai pine with dual holo-rings (48x48)."""
    c = MaterialCanvas(48, 48, ramps)
    holo_ring_pedestal(c, 24, 34, 14, 4, 8, metal_mat="steel", neon_mat="teal", soil_mat="moss", seed=606)
    c.HL(13, 27, 22, "teal", 5)
    limb(c, [(24, 35), (24, 22), (24, 13)], 5.8, 3.4, "darkwood", (1, 2, 4, 5), bark_seed=52)
    limb(c, [(23, 25), (12, 22)], 3.6, 2.4, "darkwood", (1, 3, 4, 5))
    limb(c, [(25, 23), (36, 20)], 3.6, 2.4, "darkwood", (1, 2, 3, 4))
    canopy_lobe(c, 12, 21, 9, 5, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=607)
    canopy_lobe(c, 36, 19, 9, 5, main_mat="foliage", sec_mat="midori", tones=(1, 2, 3, 5, 6), seed=608)
    canopy_lobe(c, 24, 15, 11, 5, main_mat="midori", sec_mat="teal", hi_mat="teal", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=609)
    canopy_lobe(c, 24, 8, 9, 5, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=610)
    cleanup_confetti(c)
    c.foot_shadow(10, 45, 28, h=2, mat="ink", t=0)
    return c


def build_herb_pod_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Domed cylindrical glass LED herb pod with pink-spectrum grow ring (32x32)."""
    c = MaterialCanvas(32, 32, ramps)
    holo_ring_pedestal(c, 16, 22, 12, 3, 5, metal_mat="kuro", neon_mat="pink", soil_mat="moss", seed=615)
    c.cyl3(16, 7, 10, 3, 13, "glass", top_t=5, seed=616)
    c.HL(9, 8, 14, "pink", 5)
    canopy_lobe(c, 13, 16, 6, 5, main_mat="foliage", sec_mat="teal", hi_mat="green", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=617)
    canopy_lobe(c, 19, 15, 6, 5, main_mat="teal", sec_mat="green", hi_mat="pink", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=618)
    cleanup_confetti(c)
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def build_herb_pod_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Two-shelf open-front stainless LED hydro herb micro-rack (32x32)."""
    c = MaterialCanvas(32, 32, ramps)
    cyber_planter(c, 3, 21, 26, 3, 5, body_mat="steel", rim_mat="coolwhite", soil_mat="moss", neon_mat="teal", seed=620)
    c.post(4, 5, 22, "steel", w=2, t=4)
    c.post(26, 5, 22, "steel", w=2, t=3)
    c.box3(3, 4, 26, 3, 2, "kuro", tt=5, ft=2, seed=621)
    c.HL(6, 7, 20, "teal", 5)
    c.HL(6, 15, 20, "teal", 4)
    canopy_lobe(c, 12, 12, 6, 4, main_mat="green", sec_mat="teal", hi_mat="teal", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=622)
    canopy_lobe(c, 20, 12, 6, 4, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=623)
    canopy_lobe(c, 16, 20, 9, 4, main_mat="teal", sec_mat="foliage", hi_mat="coolwhite", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=624)
    cleanup_confetti(c)
    c.foot_shadow(4, 29, 24, h=2, mat="ink", t=0)
    return c


def build_fern_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Round holo-collar bioluminescent cyan-and-pink cyber-fern clump (32x32)."""
    c = MaterialCanvas(32, 32, ramps)
    holo_ring_pedestal(c, 16, 21, 11, 3, 6, metal_mat="ibushi", neon_mat="pink", soil_mat="moss", seed=630)
    canopy_lobe(c, 16, 15, 9, 6, main_mat="teal", sec_mat="foliage", tones=(0, 1, 3, 4, 5), seed=631)
    for ex, ey, mt in ((3, 14, "teal"), (6, 7, "foliage"), (14, 3, "teal"), (22, 5, "green"), (28, 11, "teal"), (26, 18, "foliage")):
        limb(c, [(16, 18), ((16 + ex) * 0.5, (18 + ey) * 0.5 - 2), (ex, ey)], 3.4, 2.2, mt, (1, 3, 4, 5))
        tuft(c, int(ex) - 1, int(ey), 2, 2, "pink" if ex > 16 else "glass", 5)
    cleanup_confetti(c)
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def build_fern_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-tuft upright sword-fern cyber trough with emerald & cyan fronds (32x32)."""
    c = MaterialCanvas(32, 32, ramps)
    cyber_planter(c, 3, 20, 26, 4, 5, body_mat="concrete", rim_mat="kuro", soil_mat="moss", neon_mat="teal", seed=635)
    for bx, ex, ey, mt in ((11, 5, 8, "green"), (11, 11, 4, "teal"), (11, 15, 9, "foliage"), (21, 18, 6, "teal"), (21, 24, 5, "green"), (21, 28, 12, "teal")):
        limb(c, [(bx, 19), ((bx + ex) * 0.5, (19 + ey) * 0.5 - 1.5), (ex, ey)], 3.2, 2.2, mt, (1, 3, 4, 5))
        tuft(c, ex - 1, ey, 2, 2, "teal", 5)
    canopy_lobe(c, 12, 16, 6, 4, main_mat="foliage", sec_mat="teal", tones=(1, 2, 4, 5, 6), seed=636)
    canopy_lobe(c, 21, 16, 6, 4, main_mat="green", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=637)
    cleanup_confetti(c)
    c.foot_shadow(3, 29, 26, h=2, mat="ink", t=0)
    return c


def build_puddle_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Diagonal twin-lobe neon puddle decal with drifting sakura petals & cyan reflection (32x32, decal)."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 11.5, 12.0, 8.5, 6.8, "asphalt", (1, 2, 3, 4), seed=640)
    pad_ell(c, 20.5, 20.0, 9.0, 7.2, "asphalt", (1, 2, 3, 4), seed=641)
    water_fill_ell(c, 11.5, 12.0, 7.0, 5.4, water_mat="blue", hi_mat="teal", seed=642)
    water_fill_ell(c, 20.5, 20.0, 7.5, 5.8, water_mat="blue", hi_mat="teal", seed=643)
    for px, py in ((8, 10), (14, 13), (18, 18), (23, 21), (21, 9), (7, 22)):
        tuft(c, px, py, 4, 2, "pink", 5)
    cleanup_confetti(c)
    return c


def build_puddle_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Crescent rain puddle hugging a sunken steel drain seam with glowing petals (32x32, decal)."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.5, 15.5, 13.0, 10.2, "tarmac", (1, 2, 3, 4), seed=645)
    water_fill_ell(c, 17.5, 15.0, 10.2, 7.8, water_mat="teal", hi_mat="glass", seed=646)
    c.R(5, 18, 8, 5, "kuro", 2)
    c.HL(6, 19, 6, "steel", 4)
    for px, py, pt in ((14, 10, 5), (21, 13, 4), (16, 19, 5), (9, 12, 4), (22, 21, 5)):
        tuft(c, px, py, 4, 2, "pink", pt)
    cleanup_confetti(c)
    return c


BUILDERS = {
    "cp-cp04-tree-holo-bonsai-pine-v2": (build_bonsai_v2, "foliage", 4),
    "cp-cp04-tree-holo-bonsai-pine-v3": (build_bonsai_v3, "foliage", 4),
    "cp-cp04-bush-glow-hydro-herb-pod-v2": (build_herb_pod_v2, "teal", 4),
    "cp-cp04-bush-glow-hydro-herb-pod-v3": (build_herb_pod_v3, "teal", 4),
    "cp-cp04-fern-glow-cyber-planter-v2": (build_fern_v2, "teal", 4),
    "cp-cp04-fern-glow-cyber-planter-v3": (build_fern_v3, "teal", 4),
    "cp-cp04-water-glow-sakura-puddle-v2": (build_puddle_v2, "pink", 4),
    "cp-cp04-water-glow-sakura-puddle-v3": (build_puddle_v3, "pink", 4),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    cat = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = cat["batches"]["cp04_v02"]["items"]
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
    print("cp04_v02 verified OK.")


if __name__ == "__main__":
    main()
