#!/usr/bin/env python3
"""SE07 se07_b01 generator — 4 repeatable Jokamachi street props."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    foliage_blossom_tuft,
    grounded_shadow,
    new_canvas,
    stone_plinth,
    tex_cluster,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_chochin(c, cx: int, cy: int, rx: int, h: int, *, top_red: bool = True) -> None:
    """Ribbed red-and-white Edo chochin paper lantern with warm glowing flame core."""
    for dy in range(h):
        u = dy / max(1.0, h - 1)
        cur_rx = max(2, int(round(rx * (0.76 + 0.28 * math.sin(u * math.pi)))))
        py = cy + dy
        is_red_half = (u < 0.45) if top_red else (u > 0.55)
        for dx in range(-cur_rx, cur_rx + 1):
            px = cx + dx
            dist = math.hypot(dx / max(1.0, cur_rx), (u - 0.5) * 1.65)
            if dist < 0.44:
                c.P(px, py, "orange", 5 if dist < 0.22 else 4)
            elif dist < 0.68 and not is_red_half:
                c.P(px, py, "yellow", 5 if dy % 2 == 0 else 4)
            elif is_red_half:
                c.P(px, py, "red", 4 if (dx < 0 and dy % 2 == 0) else 3)
            else:
                c.P(px, py, "white", 6 if (dx < 0 and dy % 2 == 0) else 4)
    c.HL(cx - rx + 1, cy - 1, max(3, (rx - 1) * 2 + 1), "kuro", 2)
    c.HL(cx - rx + 1, cy + h, max(3, (rx - 1) * 2 + 1), "kuro", 1)


def draw_clan_nobori_banner() -> None:
    c = new_canvas(2, 4, PALETTE)
    grounded_shadow(c, 4, 59, 18, 3)
    # Ishigaki granite block base + timber clamp
    stone_plinth(c, 4, 52, 13, 3, 6, mat="stone", seed=11)
    c.box3(7, 47, 7, 2, 5, "wood", tt=5, ft=3, seed=13)
    # Tall bamboo nobori L-pole with joint rings & cloth tie-loops (chichi)
    c.post(9, 5, 48, "yellow", w=3, t=3)
    for jy in range(10, 47, 7):
        c.HL(9, jy, 3, "wood", 3)
    c.tube(9, 28, 6, "yellow", t=4, th=2)
    # Tie loops along top & pole side
    for lx in range(13, 27, 4):
        c.VL(lx, 7, 2, "white", 5)
    for ly in range(11, 44, 6):
        c.HL(11, ly, 2, "white", 5)
    # Vertical fluttering crimson-and-white samurai clan nobori banner with circular kamon crest
    for dy in range(36):
        py = 9 + dy
        flutter = 1 if ((dy // 6) % 2 == 1) else 0
        x0 = 13 + flutter
        for dx in range(14):
            px = x0 + dx
            # Upper crimson field w/ white mon circle, lower white-and-red horizontal war stripes
            pleat = ((dx + dy // 4) % 4 == 0)
            if dy < 24:
                dist = math.hypot(dx - 6.5, dy - 11.5)
                if 3.2 <= dist <= 4.6 or dist <= 1.6:
                    c.P(px, py, "white", 6 if dx < 7 else 5)
                else:
                    c.P(px, py, "red", 4 if pleat else (3 if dx < 8 else 2))
            elif dy in (26, 27, 31, 32):
                c.P(px, py, "red", 4 if dx < 8 else 3)
            else:
                c.P(px, py, "white", 6 if pleat else (5 if dx < 8 else 4))
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-clan-nobori-banner.png")


def draw_chochin_lantern_post() -> None:
    c = new_canvas(2, 3, PALETTE)
    grounded_shadow(c, 4, 43, 19, 3)
    stone_plinth(c, 5, 36, 12, 3, 6, mat="stone", seed=21)
    c.post(9, 7, 37, "wood", w=4, t=4)
    # Mini ibushi-kawara shingled gable cap over crossbar
    c.HL(7, 5, 22, "ibushi", 5)
    c.HL(6, 6, 24, "ibushi", 4)
    c.HL(7, 7, 22, "kawara", 2)
    c.tube(9, 27, 8, "darkwood", t=4, th=2)
    c.line(13, 14, 18, 9, "wood", 4)
    # Swaying red-and-white chochin lantern
    c.VL(22, 10, 3, "kuro", 3)
    draw_chochin(c, 22, 14, 5, 13, top_red=True)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-chochin-lantern-post.png")


def draw_sake_barrel_stack() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 2, 27, 28, 3)

    def komodaru(cx: int, cy: int, rx: int, bh: int, seed: int) -> None:
        c.cyl3(cx, cy, rx, 2, bh, "yellow", top_t=4, seed=seed)
        # Braided dark kuro & straw diagonal rope bindings
        for dy in range(3, bh):
            py = cy + dy
            for dx in range(-rx + 1, rx):
                px = cx + dx
                if dy in (3, bh - 2) or (dx + dy) % 5 == 0:
                    c.P(px, py, "kuro", 2 if dx < 0 else 1)
        # Crisp white square brewery calligraphy label on front
        c.R(cx - 2, cy + 4, 5, 5, "white", 6)
        c.P(cx, cy + 6, "kuro", 1)
        c.P(cx - 1, cy + 5, "red", 4)

    # Bottom pair + top centered ceremonial sake cask
    komodaru(9, 15, 6, 11, 31)
    komodaru(22, 15, 6, 11, 33)
    komodaru(15, 5, 6, 11, 35)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-sake-barrel-stack.png")


def draw_machiya_camellia_planter() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 3, 27, 26, 3)
    # Charred-cedar (yakisugi) & copper-banded machiya street planter box
    c.box3(4, 17, 24, 4, 8, "darkwood", tt=4, ft=2, seed=41)
    c.HL(4, 20, 24, "cha", 5)
    c.HL(4, 24, 24, "cha", 4)
    c.HL(6, 18, 20, "moss", 3)
    # Left: sculpted crooked Japanese black pine bonsai
    c.line(10, 18, 8, 11, "wood", 4)
    c.line(9, 14, 13, 9, "wood", 3)
    c.blob([(8, 10, 4.2), (13, 8, 4.4)], "foliage", base=4, s=43, rim=1)
    # Right: glossy green camellia shrub studded with vivid crimson tsubaki blossoms + golden stamens
    foliage_blossom_tuft(
        c,
        [(20, 12, 5.2), (23, 14, 4.4), (17, 14, 4.0)],
        leaf_mat="green",
        flower_mat="red",
        flower_alt="pink",
        seed=47,
    )
    c.P(20, 11, "yellow", 5)
    c.P(23, 13, "yellow", 5)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-machiya-camellia-planter.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_clan_nobori_banner()
    draw_chochin_lantern_post()
    draw_sake_barrel_stack()
    draw_machiya_camellia_planter()
    print(f"[se07_b01] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
