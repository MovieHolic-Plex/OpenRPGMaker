#!/usr/bin/env python3
"""sp02_v02 generator: 8 non-mirrored sibling variants (-v2, -v3) for sp02 rose standard, orchid planter, boxwood hedge & gear-moss cobble decal."""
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
    brass_urn,
    canopy_lobe,
    cleanup_confetti,
    cogwheel,
    enforce_exact_base_mask,
    glass_cloche,
    glass_cloche_glaze,
    limb,
    pad_ell,
    pressure_gauge,
    rose_clusters,
    tuft,
    victorian_planter,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_rose_standard_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-stem tea-pink & cream Victorian standard rose in square stone-and-brass steam box (48x48)."""
    c = MaterialCanvas(48, 48, ramps)
    victorian_planter(c, 10, 32, 28, 5, 7, body_mat="stone", band_mat="yellow", pipe_mat="orange", soil_mat="moss", seed=601)
    limb(c, [(21, 34), (17, 18)], 3.4, 2.5, "wood", (1, 2, 4, 5))
    limb(c, [(27, 34), (31, 19)], 3.4, 2.5, "wood", (1, 2, 3, 5))

    canopy_lobe(c, 15, 16, 10, 7, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=602)
    canopy_lobe(c, 33, 17, 10, 7, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=603)
    canopy_lobe(c, 24, 11, 11, 7, main_mat="foliage", sec_mat="pink", hi_mat="white", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=604)
    rose_clusters(
        c,
        [(11, 14), (17, 9), (24, 7), (31, 11), (35, 16), (21, 15), (27, 17)],
        main_mat="pink",
        hi_mat="white",
        seed=605,
    )
    cleanup_confetti(c)
    c.foot_shadow(10, 45, 28, h=2, mat="ink", t=0)
    return c


def build_rose_standard_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Hoop-trellised crimson & golden-apricot standard rose in dark cast-iron & brass urn (48x48)."""
    c = MaterialCanvas(48, 48, ramps)
    brass_urn(c, 24, 32, 12, 3, 11, body_mat="kuro", band_mat="yellow", soil_mat="soil", fluted=True, seed=611)
    limb(c, [(24, 32), (25, 17)], 3.8, 2.6, "darkwood", (1, 2, 4, 5))
    # Gilded circular brass trellis hoop framing rose crown
    pad_ell(c, 24.0, 15.0, 13.5, 8.5, "yellow", (2, 3, 4, 5), seed=612)
    canopy_lobe(c, 24, 15, 12, 8, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=613)
    canopy_lobe(c, 15, 13, 8, 6, main_mat="foliage", sec_mat="moss", tones=(1, 2, 4, 5, 6), seed=614)
    canopy_lobe(c, 34, 16, 8, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 4, 5), seed=615)
    rose_clusters(
        c,
        [(13, 11), (20, 8), (28, 9), (34, 14), (18, 17), (26, 16), (23, 12)],
        main_mat="red",
        hi_mat="orange",
        seed=616,
    )
    cleanup_confetti(c)
    c.foot_shadow(12, 45, 24, h=2, mat="ink", t=0)
    return c


def build_orchid_planter_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Fluted cylindrical brass tub brimming with golden-amber & crimson tiger orchids (32x32)."""
    c = MaterialCanvas(32, 32, ramps)
    brass_urn(c, 16, 20, 11, 3, 8, body_mat="yellow", band_mat="orange", soil_mat="moss", fluted=True, seed=621)
    canopy_lobe(c, 16, 16, 10, 5, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=622)
    limb(c, [(14, 16), (9, 6)], 2.4, 2.0, "green", (2, 3, 4, 5))
    limb(c, [(19, 16), (24, 7)], 2.4, 2.0, "green", (2, 3, 4, 5))
    for ox, oy, m1, m2 in ((6, 5, "yellow", "red"), (12, 4, "orange", "yellow"), (18, 5, "yellow", "red"), (23, 7, "orange", "cream"), (14, 10, "yellow", "red")):
        tuft(c, ox, oy, 4, 3, m1, 5)
        c.R(ox + 1, oy + 1, 2, 2, m2, 4)
    cleanup_confetti(c)
    c.foot_shadow(5, 29, 22, h=2, mat="ink", t=0)
    return c


def build_orchid_planter_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Cast-iron & copper-piped steam planter with cream-white orchids & miniature humidity bell-jar (32x32)."""
    c = MaterialCanvas(32, 32, ramps)
    victorian_planter(c, 3, 19, 26, 4, 6, body_mat="kuro", band_mat="yellow", pipe_mat="orange", soil_mat="moss", seed=626)
    # Left miniature glass specimen dome + right cascading white/pink orchid spray
    glass_cloche(c, 10, 8, 5, 2, 10, collar_mat="yellow", steam=False, seed=627)
    tuft(c, 9, 12, 3, 3, "pink", 5)
    glass_cloche_glaze(c, 10, 8, 5, 10, collar_mat="yellow")

    canopy_lobe(c, 21, 15, 7, 5, main_mat="green", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=628)
    limb(c, [(20, 15), (23, 5)], 2.4, 2.0, "foliage", (2, 3, 5, 6))
    for ox, oy in ((17, 6), (22, 4), (24, 9), (18, 11)):
        tuft(c, ox, oy, 4, 3, "white", 6)
        c.P(ox + 1, oy + 1, "pink", 5)

    cleanup_confetti(c)
    c.foot_shadow(3, 29, 26, h=2, mat="ink", t=0)
    return c


def build_boxwood_hedge_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Scalloped castellated Victorian boxwood hedge in red-brick & copper-piped steam curb (48x32)."""
    c = MaterialCanvas(48, 32, ramps)
    victorian_planter(c, 3, 20, 42, 4, 5, body_mat="brick", band_mat="yellow", pipe_mat="orange", soil_mat="moss", seed=631)
    # Wave-crested clipped boxwood: central raised arch flanked by lower clipped shoulders
    c.box3(6, 11, 36, 5, 6, "foliage", tt=5, ft=3, seed=632)
    canopy_lobe(c, 12, 13, 7, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=633)
    canopy_lobe(c, 36, 13, 7, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=634)
    canopy_lobe(c, 24, 9, 10, 7, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=635)
    tuft(c, 23, 3, 3, 2, "yellow", 5)

    cleanup_confetti(c)
    c.foot_shadow(3, 29, 42, h=2, mat="ink", t=0)
    return c


def build_boxwood_hedge_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Clipped emerald hedge inlaid with central brass clockwork gear medallion & rose accents (48x32)."""
    c = MaterialCanvas(48, 32, ramps)
    victorian_planter(c, 4, 21, 40, 4, 4, body_mat="kuro", band_mat="yellow", pipe_mat=None, soil_mat="moss", seed=636)
    c.box3(8, 8, 32, 6, 9, "green", tt=4, ft=2, seed=637)
    canopy_lobe(c, 15, 13, 9, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=638)
    canopy_lobe(c, 33, 13, 9, 6, main_mat="foliage", sec_mat="moss", tones=(1, 2, 3, 5, 6), seed=639)

    # Central brass cogwheel emblem mounted on hedge front + flanking tea roses & iron ball posts
    cogwheel(c, 24.0, 15.0, 4.5, 3.5, mat="yellow", hub_mat="orange", teeth=8, seed=640)
    rose_clusters(c, [(13, 12), (32, 12)], main_mat="red", hi_mat="pink", seed=641)
    c.post(4, 9, 23, "yellow", w=3, t=4)
    c.post(41, 9, 23, "yellow", w=3, t=3)

    cleanup_confetti(c)
    c.foot_shadow(4, 29, 40, h=2, mat="ink", t=0)
    return c


def build_gear_cobble_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Diagonal brick-and-limestone cobble decal with exposed copper steam pipe & large right gear (32x32, decal)."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.0, 16.0, 13.5, 11.5, "stone", (1, 2, 4, 5), seed=645)
    # Brick pavers + diagonal sunken copper steam-pipe conduit
    for bx, by in ((6, 7), (14, 7), (7, 21), (15, 22)):
        c.R(bx, by, 5, 3, "brick", 4)
    limb(c, [(4, 15), (16, 12), (27, 9)], 2.8, 2.6, "orange", (2, 3, 4, 5))
    cogwheel(c, 20.5, 18.5, 5.8, 4.2, mat="yellow", hub_mat="orange", teeth=8, seed=646)
    canopy_lobe(c, 10, 18, 5, 4, main_mat="moss", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=647)
    tuft(c, 19, 8, 4, 2, "moss", 4)
    cleanup_confetti(c)
    return c


def build_gear_cobble_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Circular stone medallion cobble decal framing three interlocking brass/iron gears & moss (32x32, decal)."""
    c = MaterialCanvas(32, 32, ramps)
    pad_ell(c, 16.0, 16.0, 13.5, 11.5, "flagstone", (1, 2, 3, 5), seed=651)
    pad_ell(c, 16.0, 16.0, 10.0, 8.0, "kuro", (1, 2, 3), seed=652)
    cogwheel(c, 12.5, 13.5, 4.5, 3.4, mat="yellow", hub_mat="orange", teeth=6, seed=653)
    cogwheel(c, 20.5, 15.0, 4.2, 3.2, mat="steel", hub_mat="yellow", teeth=6, seed=654)
    cogwheel(c, 15.5, 20.0, 3.8, 2.8, mat="orange", hub_mat="yellow", teeth=6, seed=655)
    for mx, my in ((6, 9), (22, 9), (7, 21), (21, 22)):
        tuft(c, mx, my, 4, 2, "foliage", 4)
    cleanup_confetti(c)
    return c


BUILDERS = {
    "sp-sp02-tree-brass-rose-standard-v2": (build_rose_standard_v2, "foliage", 4),
    "sp-sp02-tree-brass-rose-standard-v3": (build_rose_standard_v3, "foliage", 4),
    "sp-sp02-bush-steam-orchid-planter-v2": (build_orchid_planter_v2, "foliage", 4),
    "sp-sp02-bush-steam-orchid-planter-v3": (build_orchid_planter_v3, "foliage", 4),
    "sp-sp02-bush-victorian-boxwood-hedge-v2": (build_boxwood_hedge_v2, "foliage", 4),
    "sp-sp02-bush-victorian-boxwood-hedge-v3": (build_boxwood_hedge_v3, "foliage", 4),
    "sp-sp02-flora-gear-moss-cobble-v2": (build_gear_cobble_v2, "moss", 3),
    "sp-sp02-flora-gear-moss-cobble-v3": (build_gear_cobble_v3, "moss", 3),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    cat = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = cat["batches"]["sp02_v02"]["items"]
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
    print("sp02_v02 verified OK.")


if __name__ == "__main__":
    main()
