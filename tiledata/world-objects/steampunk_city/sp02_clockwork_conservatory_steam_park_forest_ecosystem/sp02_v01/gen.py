#!/usr/bin/env python3
"""sp02_v01 generator: 8 non-mirrored sibling variants (-v2, -v3) for sp02 primary street & conservatory trees."""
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
    cast_iron_grate,
    cleanup_confetti,
    cogwheel,
    copper_coil,
    enforce_exact_base_mask,
    glass_cloche,
    glass_cloche_glaze,
    limb,
    pad_ell,
    palm_frond,
    pressure_gauge,
    tuft,
    victorian_planter,
)

PALETTE_PATH = REPO_ROOT / "harness/object-gen-v2/palettes/fable-city.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def build_elm_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-bough left-leaning Victorian boulevard elm in square cast-iron & brass grate (64x64)."""
    c = MaterialCanvas(64, 64, ramps)
    c.box3(12, 50, 40, 8, 3, "kuro", tt=4, ft=2, seed=501)
    for gx in range(16, 49, 4):
        c.VL(gx, 51, 6, "steel", 4)
    c.R(14, 51, 2, 2, "yellow", 5)
    c.R(48, 51, 2, 2, "yellow", 4)
    c.R(14, 56, 2, 2, "yellow", 4)
    c.R(48, 56, 2, 2, "yellow", 3)

    limb(c, [(34, 54), (28, 39), (24, 24)], 7.6, 4.8, "cedar", (1, 2, 4, 5), bark_seed=31)
    limb(c, [(30, 38), (45, 25)], 5.0, 3.0, "cedar", (1, 2, 3, 5))
    limb(c, [(25, 31), (14, 22)], 4.4, 2.8, "cedar", (1, 3, 4, 5))

    canopy_lobe(c, 15, 22, 13, 8, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=502)
    canopy_lobe(c, 46, 24, 14, 9, main_mat="foliage", sec_mat="moss", tones=(0, 1, 3, 4, 5), seed=503)
    canopy_lobe(c, 28, 20, 15, 9, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=504)
    canopy_lobe(c, 19, 11, 13, 8, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=505)
    canopy_lobe(c, 40, 13, 14, 8, main_mat="foliage", sec_mat="moss", hi_mat="green", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=506)

    cleanup_confetti(c)
    c.foot_shadow(12, 61, 40, h=2, mat="ink", t=0)
    return c


def build_elm_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Stately multi-tiered park elm with brass trunk pressure band & raised curb grate (64x64)."""
    c = MaterialCanvas(64, 64, ramps)
    cast_iron_grate(c, 32.0, 54.0, 19.5, 5.8, iron_mat="ibushi", bolt_mat="orange", seed=511)
    limb(c, [(31, 54), (34, 39), (33, 22)], 7.8, 5.0, "darkwood", (1, 2, 4, 5), bark_seed=32)
    c.HL(29, 43, 9, "yellow", 5)
    c.HL(29, 44, 9, "orange", 3)
    pressure_gauge(c, 33, 44)

    limb(c, [(32, 35), (16, 27)], 4.6, 2.8, "darkwood", (1, 3, 4, 5))
    limb(c, [(35, 33), (49, 25)], 4.6, 2.8, "darkwood", (1, 2, 3, 4))

    canopy_lobe(c, 16, 28, 13, 7, main_mat="foliage", sec_mat="moss", tones=(0, 1, 3, 4, 5), seed=512)
    canopy_lobe(c, 48, 27, 13, 7, main_mat="foliage", sec_mat="moss", tones=(0, 1, 2, 4, 5), seed=513)
    canopy_lobe(c, 33, 21, 17, 9, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=514)
    canopy_lobe(c, 24, 12, 13, 7, main_mat="green", sec_mat="foliage", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=515)
    canopy_lobe(c, 41, 11, 12, 7, main_mat="foliage", sec_mat="green", tones=(1, 2, 4, 5, 6), seed=516)

    cleanup_confetti(c)
    c.foot_shadow(13, 61, 38, h=2, mat="ink", t=0)
    return c


def build_topiary_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Three-ball stacked pom-pom topiary with copper steam pipe & gauge in square stone-brass planter (32x64)."""
    c = MaterialCanvas(32, 64, ramps)
    victorian_planter(c, 4, 48, 24, 5, 7, body_mat="stone", band_mat="yellow", pipe_mat="orange", soil_mat="soil", seed=521)
    limb(c, [(16, 49), (16, 10)], 3.8, 2.4, "wood", (1, 2, 4, 5))

    # Three distinct separated clipped boxwood globes + copper riser & gauge
    canopy_lobe(c, 16, 39, 11, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 3, 5, 6), hi_tone=6, seed=522)
    canopy_lobe(c, 16, 25, 9, 6, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=523)
    canopy_lobe(c, 16, 12, 7, 5, main_mat="foliage", sec_mat="moss", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=524)

    copper_coil(c, 16, 14, 43, 8, turns=3, pipe_mat="orange")
    pressure_gauge(c, 22, 47)
    tuft(c, 15, 4, 3, 3, "orange", 5)

    cleanup_confetti(c)
    c.foot_shadow(4, 61, 24, h=2, mat="ink", t=0)
    return c


def build_topiary_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Clipped emerald obelisk topiary in dark cast-iron urn with brass coil & cogwheel finial (32x64)."""
    c = MaterialCanvas(32, 64, ramps)
    brass_urn(c, 16, 48, 11, 3, 11, body_mat="kuro", band_mat="yellow", soil_mat="moss", fluted=True, seed=526)
    limb(c, [(16, 48), (16, 11)], 3.6, 2.4, "darkwood", (1, 2, 4, 5))

    # Faceted obelisk boxwood silhouette + golden brass warming coil + cogwheel crown
    canopy_lobe(c, 17, 41, 10, 6, main_mat="green", sec_mat="foliage", hi_mat="foliage", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=527)
    canopy_lobe(c, 15, 31, 9, 6, main_mat="foliage", sec_mat="moss", hi_mat="foliage", tones=(1, 2, 4, 5, 6), hi_tone=6, seed=528)
    canopy_lobe(c, 16, 21, 8, 6, main_mat="green", sec_mat="foliage", hi_mat="foliage", tones=(1, 2, 3, 5, 5), hi_tone=6, seed=529)
    canopy_lobe(c, 16, 13, 6, 4, main_mat="foliage", sec_mat="green", hi_mat="foliage", tones=(2, 3, 4, 5, 6), hi_tone=6, seed=530)

    copper_coil(c, 16, 13, 45, 8, turns=4, pipe_mat="yellow")
    cogwheel(c, 16.0, 6.0, 3.8, 3.0, mat="yellow", hub_mat="orange", teeth=6, seed=531)

    cleanup_confetti(c)
    c.foot_shadow(5, 61, 22, h=2, mat="ink", t=0)
    return c


def build_cloche_fern_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-stemmed tropical tree fern in brick-and-brass steam cloche with side gauge (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    victorian_planter(c, 7, 50, 34, 4, 6, body_mat="brick", band_mat="yellow", pipe_mat="orange", soil_mat="moss", seed=535)
    glass_cloche(c, 24, 37, 13, 3, 13, collar_mat="orange", steam=True, seed=536)
    limb(c, [(21, 51), (18, 35), (17, 23)], 5.2, 3.6, "darkwood", (1, 2, 4, 5), bark_seed=35)
    limb(c, [(27, 51), (30, 37), (31, 26)], 4.8, 3.4, "wood", (1, 2, 3, 5), bark_seed=36)
    glass_cloche_glaze(c, 24, 37, 13, 13, collar_mat="yellow")
    pressure_gauge(c, 24, 55)

    canopy_lobe(c, 18, 22, 10, 6, main_mat="foliage", sec_mat="green", tones=(1, 2, 3, 5, 6), seed=537)
    canopy_lobe(c, 31, 25, 10, 6, main_mat="green", sec_mat="teal", tones=(1, 2, 3, 4, 5), seed=538)
    for x0, y0, x1, y1, arch, sd in (
        (17, 21, 4, 24, 5.5, 539),
        (17, 21, 7, 11, 5.0, 540),
        (17, 21, 21, 6, 4.0, 541),
        (31, 24, 28, 9, 4.5, 542),
        (31, 24, 41, 14, 5.0, 543),
        (31, 24, 44, 27, 5.5, 544),
    ):
        palm_frond(c, x0, y0, x1, y1, arch=arch, leaflets=5, mat="foliage", hi_mat="green", drop=4, seed=sd)

    cleanup_confetti(c)
    c.foot_shadow(7, 61, 34, h=2, mat="ink", t=0)
    return c


def build_cloche_fern_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Tall copper-coiled glass cloche tree fern with emerald-and-teal cascading fronds (48x64)."""
    c = MaterialCanvas(48, 64, ramps)
    glass_cloche(c, 24, 32, 14, 4, 21, collar_mat="kuro", steam=True, seed=546)
    limb(c, [(24, 53), (25, 35), (24, 19)], 6.4, 4.4, "wood", (1, 2, 4, 5), bark_seed=38)
    canopy_lobe(c, 24, 44, 10, 6, main_mat="teal", sec_mat="foliage", tones=(1, 2, 3, 4, 5), seed=547)
    glass_cloche_glaze(c, 24, 32, 14, 21, collar_mat="yellow")
    copper_coil(c, 24, 39, 52, 13, turns=2, pipe_mat="orange")
    pad_ell(c, 24.0, 32.0, 12.5, 3.2, "yellow", (2, 3, 4, 5), seed=548)

    canopy_lobe(c, 24, 19, 13, 7, main_mat="foliage", sec_mat="teal", tones=(1, 2, 3, 5, 6), seed=549)
    for x1, y1, mat, sd in (
        (4, 22, "foliage", 550),
        (9, 10, "green", 551),
        (20, 5, "foliage", 552),
        (33, 6, "teal", 553),
        (42, 13, "green", 554),
        (44, 24, "foliage", 555),
    ):
        palm_frond(c, 24, 18, x1, y1, arch=5.5, leaflets=5, mat=mat, hi_mat="green", drop=4, seed=sd)

    cleanup_confetti(c)
    c.foot_shadow(9, 61, 30, h=2, mat="ink", t=0)
    return c


def build_beech_v2(ramps: PaletteRamps) -> MaterialCanvas:
    """Twin-forked crimson-russet & golden copper beech with interlocking gear collar (64x64)."""
    c = MaterialCanvas(64, 64, ramps)
    cast_iron_grate(c, 32.0, 54.5, 18.5, 5.5, iron_mat="kuro", bolt_mat="yellow", seed=561)
    tuft(c, 15, 54, 6, 2, "brick", 5)
    tuft(c, 42, 55, 5, 2, "orange", 5)

    limb(c, [(30, 54), (24, 38), (20, 24)], 6.6, 4.2, "wood", (1, 2, 4, 5), bark_seed=41)
    limb(c, [(34, 54), (40, 39), (44, 25)], 6.4, 4.0, "cha", (1, 2, 4, 5), bark_seed=42)
    cogwheel(c, 32.0, 44.0, 5.2, 3.8, mat="yellow", hub_mat="orange", teeth=8, seed=562)

    canopy_lobe(c, 16, 25, 13, 9, main_mat="brick", sec_mat="maple", hi_mat="orange", tones=(1, 2, 3, 5, 6), hi_tone=5, seed=563)
    canopy_lobe(c, 47, 26, 13, 9, main_mat="cha", sec_mat="brick", tones=(1, 2, 3, 5, 6), seed=564)
    canopy_lobe(c, 31, 20, 16, 9, main_mat="orange", sec_mat="brick", hi_mat="yellow", tones=(1, 2, 3, 4, 5), hi_tone=5, seed=565)
    canopy_lobe(c, 22, 11, 13, 7, main_mat="orange", sec_mat="yellow", hi_mat="yellow", tones=(2, 3, 4, 5, 5), hi_tone=5, seed=566)
    canopy_lobe(c, 41, 13, 13, 8, main_mat="brick", sec_mat="orange", hi_mat="orange", tones=(1, 2, 4, 5, 6), hi_tone=5, seed=567)

    cleanup_confetti(c)
    c.foot_shadow(13, 61, 38, h=2, mat="ink", t=0)
    return c


def build_beech_v3(ramps: PaletteRamps) -> MaterialCanvas:
    """Golden-bronze early-autumn park beech in raised stone-and-brass steam planter ring (64x64)."""
    c = MaterialCanvas(64, 64, ramps)
    victorian_planter(c, 13, 49, 38, 5, 6, body_mat="stone", band_mat="yellow", pipe_mat="orange", soil_mat="soil", seed=571)
    limb(c, [(33, 51), (31, 37), (32, 22)], 7.8, 5.0, "cha", (1, 3, 5, 6), bark_seed=44)
    limb(c, [(30, 33), (16, 25)], 4.6, 3.0, "cha", (1, 3, 5, 6))
    limb(c, [(34, 32), (48, 24)], 4.6, 3.0, "cha", (1, 2, 4, 5))

    # Early-autumn blend of golden yellow, copper-orange & olive-moss undertones
    canopy_lobe(c, 17, 27, 13, 8, main_mat="moss", sec_mat="orange", tones=(1, 2, 3, 4, 5), seed=572)
    canopy_lobe(c, 47, 26, 13, 8, main_mat="cha", sec_mat="yellow", tones=(1, 2, 3, 5, 6), seed=573)
    canopy_lobe(c, 32, 21, 17, 9, main_mat="yellow", sec_mat="orange", hi_mat="cream", tones=(1, 2, 3, 4, 5), hi_tone=6, seed=574)
    canopy_lobe(c, 23, 12, 13, 7, main_mat="yellow", sec_mat="orange", hi_mat="cream", tones=(2, 3, 4, 5, 5), hi_tone=6, seed=575)
    canopy_lobe(c, 40, 12, 12, 7, main_mat="orange", sec_mat="yellow", hi_mat="yellow", tones=(2, 3, 4, 4, 5), hi_tone=5, seed=576)
    tuft(c, 17, 50, 5, 2, "yellow", 5)

    cleanup_confetti(c)
    c.foot_shadow(13, 61, 38, h=2, mat="ink", t=0)
    return c


BUILDERS = {
    "sp-sp02-tree-victorian-elm-grate-v2": (build_elm_v2, "foliage", 4),
    "sp-sp02-tree-victorian-elm-grate-v3": (build_elm_v3, "foliage", 4),
    "sp-sp02-tree-copper-spiral-topiary-v2": (build_topiary_v2, "foliage", 4),
    "sp-sp02-tree-copper-spiral-topiary-v3": (build_topiary_v3, "foliage", 4),
    "sp-sp02-tree-cloche-tropical-fern-v2": (build_cloche_fern_v2, "foliage", 4),
    "sp-sp02-tree-cloche-tropical-fern-v3": (build_cloche_fern_v3, "foliage", 4),
    "sp-sp02-tree-copper-beech-autumn-v2": (build_beech_v2, "orange", 4),
    "sp-sp02-tree-copper-beech-autumn-v3": (build_beech_v3, "yellow", 4),
}


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    ramps = PaletteRamps.from_json(PALETTE_PATH)
    cat = json.loads((CAT_DIR / "catalog.json").read_text(encoding="utf-8"))
    items = cat["batches"]["sp02_v01"]["items"]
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
    print("sp02_v01 verified OK.")


if __name__ == "__main__":
    main()
