#!/usr/bin/env python3
"""MU06 mu06_b05 generator — 8 distinct non-mirrored sibling variants (-v2 / -v3) locked to base cell masks."""
from __future__ import annotations

import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    ceramic_jar_34,
    cleanup_and_selout,
    enforce_exact_base_mask,
    foliage_blossom_tuft,
    grounded_shadow,
    new_canvas,
    silk_lantern_34,
    stone_plinth,
    tex_cluster,
    wooden_crate_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
B01_DIR = CAT_DIR / "mu06_b01" / "pieces"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_lantern_variants() -> None:
    base = B01_DIR / "mu-mu06-inn-lantern-post.png"

    # -v2: Twin staggered palace lanterns (upper large crimson, lower compact gold-silk)
    c2 = new_canvas(2, 3, PALETTE)
    grounded_shadow(c2, 5, 43, 19, 3)
    stone_plinth(c2, 5, 36, 13, 3, 6, mat="kawara", seed=501)
    c2.post(9, 5, 36, "darkwood", w=4, t=4)
    c2.tube(7, 27, 7, "wood", t=4, th=2)
    c2.tube(12, 23, 21, "darkwood", t=3, th=2)
    silk_lantern_34(c2, 23, 10, 4, 9, silk_mat="red", glow_mat="orange", cap_mat="darkwood", tassel_mat="red")
    silk_lantern_34(c2, 19, 24, 3, 8, silk_mat="aka", glow_mat="orange", cap_mat="darkwood", tassel_mat="cha")
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="stone")
    c2.save(OUT_DIR / "mu-mu06-inn-lantern-post-v2.png")

    # -v3: Curved eave-roofed hexagonal Jiangnan pavilion post lantern with jade tassel
    c3 = new_canvas(2, 3, PALETTE)
    grounded_shadow(c3, 4, 43, 19, 3)
    stone_plinth(c3, 4, 35, 13, 4, 7, mat="stone", seed=503)
    c3.post(8, 6, 35, "wood", w=4, t=4)
    c3.tube(7, 28, 8, "darkwood", t=4, th=2)
    # Mini curved tile roof canopy over lantern
    c3.HL(17, 11, 11, "rooftile", 5)
    c3.HL(15, 12, 15, "rooftile", 4)
    c3.HL(16, 13, 13, "rooftile", 2)
    silk_lantern_34(c3, 22, 15, 5, 11, silk_mat="maple", glow_mat="orange", cap_mat="darkwood", tassel_mat="teal")
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="stone")
    c3.save(OUT_DIR / "mu-mu06-inn-lantern-post-v3.png")


def draw_banner_variants() -> None:
    base = B01_DIR / "mu-mu06-sect-banner-pole.png"

    # -v2: Righteous azure-and-cream sword-sect swallowtail war banner
    c2 = new_canvas(2, 4, PALETTE)
    grounded_shadow(c2, 4, 59, 18, 3)
    stone_plinth(c2, 4, 51, 13, 4, 7, mat="stone", seed=511)
    c2.post(9, 6, 51, "darkwood", w=3, t=4)
    c2.VL(10, 2, 4, "cha", 6)
    c2.tube(8, 29, 8, "darkwood", t=4, th=2)
    for dy in range(34):
        py = 10 + dy
        wave = 0 if (dy // 6) % 2 == 0 else 1
        x0 = 13 + wave
        for dx in range(14):
            if dy >= 28 and abs(dx - 6.5) < (dy - 27) * 1.1:
                continue
            border = dx in (0, 13) or dy in (0, 1)
            if border:
                c2.P(x0 + dx, py, "cream", 5 if dx < 7 else 4)
            elif dx in (6, 7) and 6 <= dy <= 21:
                c2.P(x0 + dx, py, "coolwhite", 5)
            else:
                c2.P(x0 + dx, py, "blue", 4 if ((dx + dy // 3) % 3 == 0) else 3)
    c2.VL(28, 10, 7, "red", 4)
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="stone")
    c2.save(OUT_DIR / "mu-mu06-sect-banner-pole-v2.png")

    # -v3: Jade-and-gold bamboo-clan tiered streamer banner
    c3 = new_canvas(2, 4, PALETTE)
    grounded_shadow(c3, 4, 59, 18, 3)
    stone_plinth(c3, 5, 52, 12, 3, 6, mat="kawara", seed=517)
    c3.post(9, 7, 52, "foliage", w=3, t=4)  # thick giant jade bamboo pole
    for jy in range(12, 50, 8):
        c3.HL(9, jy, 3, "cha", 6)
    c3.tube(8, 29, 9, "cha", t=5, th=2)
    for dy in range(31):
        py = 11 + dy
        x0 = 13 + (1 if (dy // 4) % 2 == 1 else 0)
        for dx in range(14):
            if dy >= 25 and dx % 4 == 3:
                continue
            border = dx in (0, 13) or dy in (0, 1, 14)
            if border:
                c3.P(x0 + dx, py, "cha", 6 if dx < 7 else 4)
            elif 4 <= dx <= 9 and 5 <= dy <= 11 and (dx + dy) % 2 == 0:
                c3.P(x0 + dx, py, "cha", 7)
            else:
                c3.P(x0 + dx, py, "teal", 4 if dx < 8 else 3)
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="stone")
    c3.save(OUT_DIR / "mu-mu06-sect-banner-pole-v3.png")


def draw_winejar_variants() -> None:
    base = B01_DIR / "mu-mu06-winejar-crate-stack.png"

    # -v2: Tall rope-netted celadon wine jar on left + double stacked dark tea crates on right
    c2 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c2, 2, 27, 28, 3)
    ceramic_jar_34(c2, 9, 7, 6, 20, mat="teal", seal_mat="red", seed=521)
    # Rope netting crosshatch over celadon jar
    for ry in range(12, 25, 3):
        for rx in range(5, 14, 3):
            if c2.on(rx, ry):
                c2.P(rx, ry, "cha", 5)
    wooden_crate_34(c2, 16, 14, 13, 4, 10, mat="wood", trim="darkwood", seed=523)
    wooden_crate_34(c2, 17, 5, 11, 4, 8, mat="cedar", trim="cha", seed=527)
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="wood")
    c2.save(OUT_DIR / "mu-mu06-winejar-crate-stack-v2.png")

    # -v3: Trio of red-sealed clay jars on low timber pallet + woven round tea basket
    c3 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c3, 2, 27, 28, 3)
    c3.box3(3, 22, 26, 3, 3, "floorwood", tt=4, ft=2, seed=531)
    c3.cyl3(10, 6, 6, 2, 12, "cha", top_t=6, seed=533)
    ceramic_jar_34(c3, 22, 6, 5, 13, mat="brick", seal_mat="red", seed=535)
    ceramic_jar_34(c3, 16, 12, 5, 12, mat="wood", seal_mat="maple", seed=537)
    ceramic_jar_34(c3, 8, 13, 4, 11, mat="brick", seal_mat="red", seed=539)
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="wood")
    c3.save(OUT_DIR / "mu-mu06-winejar-crate-stack-v3.png")


def draw_planter_variants() -> None:
    base = B01_DIR / "mu-mu06-teahouse-plum-planter.png"

    # -v2: Octagonal celadon bowl with sweeping cliff-bonsai red plum & Taihu mini-rock
    c2 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c2, 4, 27, 24, 3)
    c2.box3(5, 18, 22, 4, 6, "teal", tt=4, ft=2, seed=541)
    c2.HL(7, 19, 18, "moss", 4)
    # Mini Taihu scholar stone on right side of bowl
    c2.R(19, 11, 5, 8, "stone", 5)
    c2.P(21, 14, "moss", 3)
    c2.line(12, 18, 9, 10, "darkwood", 3)
    c2.line(13, 16, 17, 8, "wood", 4)
    foliage_blossom_tuft(
        c2,
        [(9, 9, 4.8), (15, 7, 5.2), (13, 12, 4.2)],
        leaf_mat="moss",
        flower_mat="red",
        flower_alt="maple",
        seed=547,
    )
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="stone")
    c2.save(OUT_DIR / "mu-mu06-teahouse-plum-planter-v2.png")

    # -v3: Carved darkwood stand holding rectangular white-porcelain trough of pink peach & white orchids
    c3 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c3, 4, 27, 24, 3)
    c3.post(6, 23, 28, "darkwood", w=3, t=3)
    c3.post(23, 23, 28, "darkwood", w=3, t=2)
    c3.HL(6, 24, 20, "darkwood", 3)
    c3.box3(5, 16, 22, 4, 7, "coolwhite", tt=5, ft=4, seed=551)
    for bx in range(7, 25, 3):
        c3.P(bx, 21, "blue", 3)
    foliage_blossom_tuft(
        c3,
        [(10, 11, 5.0), (16, 8, 5.4), (22, 11, 4.8)],
        leaf_mat="green",
        flower_mat="pink",
        flower_alt="white",
        seed=557,
    )
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="stone")
    c3.save(OUT_DIR / "mu-mu06-teahouse-plum-planter-v3.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_lantern_variants()
    draw_banner_variants()
    draw_winejar_variants()
    draw_planter_variants()
    print(f"[mu06_b05] Generated 8 sibling variants -> {OUT_DIR}")


if __name__ == "__main__":
    main()
