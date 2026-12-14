#!/usr/bin/env python3
"""MU06 mu06_b01 generator — 4 repeatable Jianghu street/courtyard props."""
from __future__ import annotations

import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    ceramic_jar_34,
    cleanup_and_selout,
    foliage_blossom_tuft,
    grounded_shadow,
    new_canvas,
    silk_lantern_34,
    stone_plinth,
    tex_cluster,
    wooden_crate_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_inn_lantern_post() -> None:
    c = new_canvas(2, 3, PALETTE)
    grounded_shadow(c, 5, 43, 18, 3)
    # Carved stone plinth (left-center)
    stone_plinth(c, 5, 36, 12, 3, 6, mat="stone", seed=11)
    stone_plinth(c, 7, 33, 8, 2, 3, mat="stone", seed=13)
    # Vertical darkwood post + diagonal brace + carved top arm
    c.post(9, 6, 34, "darkwood", w=4, t=4)
    c.P(10, 4, "cha", 6)
    c.HL(9, 5, 4, "cha", 5)
    c.tube(8, 27, 8, "darkwood", t=4, th=2)
    c.P(27, 8, "cha", 6)
    c.P(27, 9, "cha", 4)
    # Curved diagonal wooden strut
    c.line(13, 15, 19, 10, "wood", 4)
    c.line(13, 16, 20, 10, "darkwood", 2)
    # Hanging chain + swaying vermilion silk Jianghu inn lantern (right overhang)
    c.VL(22, 10, 4, "cha", 5)
    silk_lantern_34(c, 22, 15, 5, 12, silk_mat="red", glow_mat="orange", cap_mat="darkwood", tassel_mat="red")
    # Small secondary tea-cup talisman ribbon on post
    c.P(8, 20, "red", 4)
    c.P(8, 21, "red", 3)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-inn-lantern-post.png")


def draw_sect_banner_pole() -> None:
    c = new_canvas(2, 4, PALETTE)
    grounded_shadow(c, 4, 59, 18, 3)
    # Heavy granite dragon-carved pedestal
    stone_plinth(c, 4, 52, 13, 3, 6, mat="stone", seed=21)
    stone_plinth(c, 6, 48, 9, 2, 4, mat="kawara", seed=23)
    # Tall lacquered pole + spear finial
    c.post(9, 7, 49, "darkwood", w=3, t=4)
    c.VL(10, 3, 4, "steel", 5)
    c.P(10, 2, "steel", 6)
    c.HL(9, 6, 3, "cha", 6)
    c.P(8, 5, "red", 4)
    c.P(12, 5, "red", 3)
    # Top crossbar
    c.tube(8, 29, 9, "darkwood", t=4, th=2)
    c.P(29, 9, "cha", 6)
    # Embroidered orthodox sect crimson-and-gold war banner (waving folds)
    for dy in range(32):
        py = 11 + dy
        wave = 1 if (dy // 5) % 2 == 0 else 0
        x0 = 13 + wave
        bw = 14 - (2 if dy >= 28 and (dy % 2 == 1) else 0)
        for dx in range(bw):
            px = x0 + dx
            # Swallowtail notch at bottom
            if dy >= 27 and 4 <= dx <= 9 and (dy - 26) > (5 - abs(dx - 6.5)):
                continue
            border = dx in (0, bw - 1) or dy in (0, 1)
            pleat = ((dx + dy // 4) % 4 == 0)
            if border:
                c.P(px, py, "cha", 6 if dx < bw // 2 else 4)
            elif 4 <= dx <= 9 and 8 <= dy <= 19 and ((dx in (6, 7)) or (dy in (10, 14, 18) and 4 <= dx <= 9)):
                # Embroidered sword-crest seal in bright gold/cream
                c.P(px, py, "cha", 7 if dx <= 6 else 5)
            else:
                t = 4 if pleat else (3 if dx < bw // 2 else 2)
                c.P(px, py, "red", t)
    # Jade & gold hanging side tassel
    c.VL(28, 11, 6, "teal", 4)
    c.P(28, 17, "cha", 6)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-sect-banner-pole.png")


def draw_winejar_crate_stack() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 2, 27, 28, 3)
    # Woven bamboo cargo crate at back-left (using moss/midori + cha bamboo straps)
    wooden_crate_34(c, 3, 5, 13, 5, 10, mat="midori", trim="cha", seed=31)
    # Second lower cedar crate front-left
    wooden_crate_34(c, 2, 15, 12, 4, 9, mat="cedar", trim="darkwood", seed=37)
    # Back tall Shaoxing wine jar
    ceramic_jar_34(c, 21, 5, 5, 14, mat="brick", seal_mat="red", seed=41)
    # Front plump Shaoxing wine jar with white/red talisman label
    ceramic_jar_34(c, 22, 14, 6, 14, mat="wood", seal_mat="red", seed=43)
    # Diamond paper wine label ("酒") on front jar belly
    for ox, oy in ((0, 0), (-1, 1), (0, 1), (1, 1), (0, 2)):
        c.P(22 + ox, 20 + oy, "cream", 5 if ox <= 0 else 4)
    c.P(22, 21, "red", 3)
    # Small porcelain wine bowl resting on crate lid
    c.HL(6, 14, 4, "white", 5)
    c.HL(7, 15, 2, "teal", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-winejar-crate-stack.png")


def draw_teahouse_plum_planter() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 5, 27, 22, 3)
    # Blue-and-white Jiangnan porcelain wide planter tub
    for dy in range(11):
        py = 17 + dy
        rx = 10 if dy < 3 else (9 if dy < 8 else 7)
        for dx in range(-rx, rx + 1):
            px = 16 + dx
            nx = dx / float(rx)
            if dy in (0, 1):
                c.P(px, py, "white", 6 if nx < 0.2 else 4)
            elif dy in (4, 7) and (dx + dy) % 3 != 0:
                # Cobalt-blue Ming cloud scroll band
                c.P(px, py, "blue", 4 if nx < 0 else 2)
            else:
                _, t = tex_cluster(px, py, "coolwhite", 5 if nx < -0.2 else (4 if nx < 0.35 else 2), s=51, scale=2)
                c.P(px, py, "coolwhite", t)
    # Dark soil & moss rim inside planter mouth
    c.HL(8, 17, 16, "soil", 2)
    c.HL(9, 16, 14, "moss", 3)
    # Gnarled crooked plum bonsai trunk + lush crimson plum & pink peony crown
    c.line(15, 17, 12, 11, "darkwood", 3)
    c.line(16, 17, 20, 12, "darkwood", 2)
    c.line(14, 15, 16, 8, "wood", 4)
    foliage_blossom_tuft(
        c,
        [(11, 10, 5.2), (16, 7, 5.6), (22, 11, 4.8), (15, 12, 4.5)],
        leaf_mat="foliage",
        flower_mat="red",
        flower_alt="pink",
        seed=59,
    )
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-teahouse-plum-planter.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_inn_lantern_post()
    draw_sect_banner_pole()
    draw_winejar_crate_stack()
    draw_teahouse_plum_planter()
    print(f"[mu06_b01] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
