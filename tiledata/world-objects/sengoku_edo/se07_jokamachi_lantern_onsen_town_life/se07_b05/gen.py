#!/usr/bin/env python3
"""SE07 se07_b05 generator — 8 distinct non-mirrored sibling variants (-v2 / -v3) locked to base cell masks."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    enforce_exact_base_mask,
    foliage_blossom_tuft,
    grounded_shadow,
    new_canvas,
    stone_plinth,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
B01_DIR = CAT_DIR / "se07_b01" / "pieces"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_nobori_variants() -> None:
    base = B01_DIR / "se-se07-clan-nobori-banner.png"

    # -v2: Indigo-navy samurai war-banner with golden Takeda-diamond four-lozenge mon
    c2 = new_canvas(2, 4, PALETTE)
    grounded_shadow(c2, 4, 59, 18, 3)
    stone_plinth(c2, 4, 51, 13, 4, 7, mat="kawara", seed=501)
    c2.post(9, 5, 51, "darkwood", w=3, t=4)
    c2.tube(9, 28, 6, "darkwood", t=4, th=2)
    for dy in range(36):
        py = 9 + dy
        x0 = 13 + (0 if (dy // 5) % 2 == 0 else 1)
        for dx in range(14):
            d_diamond = abs(dx - 6.5) + abs(dy - 12.0)
            if d_diamond <= 4.5 and (int(dx + dy) % 2 == 0):
                c2.P(x0 + dx, py, "yellow", 5)
            elif dy in (27, 28, 32, 33):
                c2.P(x0 + dx, py, "yellow", 4 if dx < 8 else 3)
            else:
                c2.P(x0 + dx, py, "navy", 4 if ((dx + dy // 3) % 3 == 0) else 3)
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="stone")
    c2.save(OUT_DIR / "se-se07-clan-nobori-banner-v2.png")

    # -v3: Crisp shikkui-white & kuro-banded samurai banner with golden crescent-moon Date crest
    c3 = new_canvas(2, 4, PALETTE)
    grounded_shadow(c3, 4, 59, 18, 3)
    stone_plinth(c3, 5, 52, 12, 3, 6, mat="stone", seed=505)
    c3.post(9, 5, 52, "yellow", w=3, t=4)
    c3.tube(9, 28, 6, "yellow", t=4, th=2)
    for dy in range(36):
        py = 9 + dy
        x0 = 13 + (1 if (dy // 4) % 2 == 0 else 0)
        for dx in range(14):
            r1 = math.hypot(dx - 6.5, dy - 12.0)
            r2 = math.hypot(dx - 6.5, dy - 10.2)
            if r1 <= 4.8 and r2 >= 3.6:
                c3.P(x0 + dx, py, "orange", 5)
            elif dy < 3 or dy >= 31 or dy in (24, 25):
                c3.P(x0 + dx, py, "kuro", 3 if dx < 7 else 2)
            else:
                c3.P(x0 + dx, py, "white", 6 if dx < 8 else 5)
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="stone")
    c3.save(OUT_DIR / "se-se07-clan-nobori-banner-v3.png")


def draw_chochin_variants() -> None:
    base = B01_DIR / "se-se07-chochin-lantern-post.png"

    # -v2: Twin stacked festival chochin lanterns (upper cream/red, lower vermilion)
    c2 = new_canvas(2, 3, PALETTE)
    grounded_shadow(c2, 4, 43, 19, 3)
    stone_plinth(c2, 5, 36, 12, 3, 6, mat="kawara", seed=511)
    c2.post(9, 6, 37, "darkwood", w=4, t=4)
    c2.tube(8, 27, 7, "darkwood", t=4, th=2)
    c2.tube(12, 23, 21, "wood", t=4, th=2)
    for cx, cy, rx, h, mat_top in ((22, 10, 4, 9, "white"), (19, 24, 4, 9, "red")):
        for dy in range(h):
            for dx in range(-rx, rx + 1):
                if abs(dx) == rx and dy in (0, h - 1):
                    continue
                core = abs(dx) <= 1 and 2 <= dy <= h - 3
                c2.P(cx + dx, cy + dy, "orange" if core else mat_top, 5 if core else (5 if mat_top == "white" else 4))
        c2.HL(cx - 2, cy - 1, 5, "kuro", 2)
        c2.HL(cx - 2, cy + h, 5, "kuro", 1)
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="stone")
    c2.save(OUT_DIR / "se-se07-chochin-lantern-post-v2.png")

    # -v3: Tall cylindrical takahari guard-post paper lantern with bold black calligraphy & wood rooflet
    c3 = new_canvas(2, 3, PALETTE)
    grounded_shadow(c3, 4, 43, 19, 3)
    stone_plinth(c3, 5, 35, 13, 4, 7, mat="stone", seed=515)
    c3.post(9, 6, 36, "cedar", w=4, t=4)
    c3.HL(7, 5, 22, "wood", 5)
    c3.tube(8, 28, 7, "wood", t=4, th=2)
    for dy in range(16):
        py = 11 + dy
        for dx in range(-4, 5):
            if abs(dx) == 4 and dy in (0, 15):
                continue
            core = abs(dx) <= 1 and 4 <= dy <= 11
            ink_mark = (dx == 0 and dy in (3, 12))
            if ink_mark:
                c3.P(22 + dx, py, "kuro", 2)
            elif core:
                c3.P(22 + dx, py, "orange", 5 if dy % 2 == 0 else 4)
            else:
                c3.P(22 + dx, py, "yellow" if abs(dx) <= 2 else "white", 5)
    c3.HL(19, 10, 7, "kuro", 2)
    c3.HL(19, 27, 7, "kuro", 1)
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="stone")
    c3.save(OUT_DIR / "se-se07-chochin-lantern-post-v3.png")


def draw_sake_variants() -> None:
    base = B01_DIR / "se-se07-sake-barrel-stack.png"

    # -v2: Celebratory red-and-white rope komodaru barrel + stacked cedar sake crates
    c2 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c2, 2, 27, 28, 3)
    c2.cyl3(10, 10, 7, 2, 15, "yellow", top_t=5, seed=521)
    for dy in (13, 18, 22):
        c2.HL(4, dy, 13, "red" if dy == 18 else "kuro", 4 if dy == 18 else 2)
    c2.R(8, 14, 5, 5, "white", 6)
    c2.P(10, 16, "red", 4)
    c2.box3(18, 14, 12, 4, 10, "cedar", tt=5, ft=3, seed=523)
    c2.box3(19, 6, 10, 3, 8, "wood", tt=5, ft=3, seed=525)
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="wood")
    c2.save(OUT_DIR / "se-se07-sake-barrel-stack-v2.png")

    # -v3: Large straw sake cask on right + wooden bench with cedar masu cups & white tokuri flasks on left
    c3 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c3, 2, 27, 28, 3)
    c3.cyl3(21, 8, 8, 3, 17, "straw", top_t=5, seed=531)
    c3.R(19, 13, 5, 6, "white", 6)
    c3.P(21, 15, "navy", 3)
    c3.box3(2, 18, 12, 4, 6, "wood", tt=5, ft=3, seed=533)
    c3.R(4, 15, 3, 3, "cedar", 5)  # masu square sake cup
    c3.R(9, 13, 3, 5, "white", 6)  # ceramic tokuri flask
    c3.P(10, 12, "blue", 4)
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="wood")
    c3.save(OUT_DIR / "se-se07-sake-barrel-stack-v3.png")


def draw_planter_variants() -> None:
    base = B01_DIR / "se-se07-machiya-camellia-planter.png"

    # -v2: Green-glazed Oribe ceramic tub with scarlet momiji autumn maple & white camellia
    c2 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c2, 3, 27, 26, 3)
    c2.cyl3(16, 18, 10, 2, 8, "teal", top_t=4, seed=541)
    c2.line(15, 18, 12, 10, "darkwood", 3)
    c2.line(16, 16, 20, 9, "wood", 4)
    foliage_blossom_tuft(
        c2,
        [(11, 9, 5.0), (19, 8, 5.2), (16, 13, 4.6)],
        leaf_mat="maple",
        flower_mat="white",
        flower_alt="orange",
        seed=545,
    )
    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="stone")
    c2.save(OUT_DIR / "se-se07-machiya-camellia-planter-v2.png")

    # -v3: Carved granite trough with dwarf jade bamboo culms & pink winter sasanqua camellias
    c3 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c3, 3, 27, 26, 3)
    stone_plinth(c3, 4, 17, 24, 4, 8, mat="stone", seed=551)
    c3.HL(6, 18, 20, "moss", 4)
    for bx in (9, 12, 15):
        c3.VL(bx, 6, 12, "foliage", 5)
        c3.P(bx + 1, 8, "green", 5)
    foliage_blossom_tuft(
        c3,
        [(20, 12, 5.0), (23, 14, 4.2)],
        leaf_mat="foliage",
        flower_mat="pink",
        flower_alt="red",
        seed=555,
    )
    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="stone")
    c3.save(OUT_DIR / "se-se07-machiya-camellia-planter-v3.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_nobori_variants()
    draw_chochin_variants()
    draw_sake_variants()
    draw_planter_variants()
    print(f"[se07_b05] Generated 8 sibling variants -> {OUT_DIR}")


if __name__ == "__main__":
    main()
