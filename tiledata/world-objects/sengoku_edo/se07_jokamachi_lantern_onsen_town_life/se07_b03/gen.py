#!/usr/bin/env python3
"""SE07 se07_b03 generator — Shop Noren Rack, Temple Incense Koro, River Pleasure-Skiff & Yagura Watch Bell."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    flame_cluster_34,
    grounded_shadow,
    new_canvas,
    stone_plinth,
    tex_cluster,
    tex_plank,
    water_ellipse_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/sengoku-edo.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_shop_noren_rack() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 4, 27, 40, 3)
    # Stone foot blocks & freestanding darkwood storefront frame
    stone_plinth(c, 4, 23, 8, 2, 4, mat="stone", seed=201)
    stone_plinth(c, 36, 23, 8, 2, 4, mat="stone", seed=203)
    c.post(6, 5, 24, "darkwood", w=3, t=4)
    c.post(39, 5, 24, "darkwood", w=3, t=3)
    # Mini tiled lintel eave & bamboo rod
    c.HL(3, 3, 42, "ibushi", 5)
    c.HL(2, 4, 44, "ibushi", 4)
    c.tube(5, 43, 6, "yellow", t=4, th=2)
    # 4 split indigo-navy machiya noren curtain panels with white kamon crests fluttering
    for idx in range(4):
        px0 = 10 + idx * 7
        for dy in range(15):
            py = 8 + dy
            sway = 1 if (dy >= 9 and (idx + dy // 4) % 2 == 0) else 0
            for dx in range(6):
                px = px0 + dx + sway
                in_mon = (1 <= dx <= 4 and 4 <= dy <= 8 and ((dx - 2.5) ** 2 + (dy - 6.0) ** 2 <= 3.2))
                if in_mon:
                    c.P(px, py, "white", 6 if dx <= 2 else 5)
                else:
                    c.P(px, py, "navy", 4 if (dx < 3 and dy % 3 != 0) else 3)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-shop-noren-rack.png")


def draw_temple_incense_koro() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 5, 27, 22, 3)
    stone_plinth(c, 5, 22, 22, 3, 4, mat="stone", seed=211)
    # Heavy cast-iron temple incense cauldron (jokoro) with lion-paw legs & side handles
    c.post(8, 18, 23, "kuro", w=2, t=3)
    c.post(15, 19, 24, "kuro", w=3, t=4)
    c.post(22, 18, 23, "kuro", w=2, t=2)
    c.cyl3(16, 11, 8, 3, 8, "kuro", top_t=4, seed=213)
    c.R(6, 11, 2, 5, "cha", 5)
    c.R(24, 11, 2, 5, "cha", 4)
    # White ash bed inside cauldron + glowing incense sticks & orange ember tips
    c.HL(10, 11, 12, "kinari", 4)
    c.HL(11, 12, 10, "kinari", 5)
    flame_cluster_34(c, 16, 12, 4, 5, seed=217)
    # Rising pale incense smoke ribbon
    for sx, sy, t in ((15, 5, 5), (16, 4, 6), (17, 3, 5), (15, 2, 4)):
        c.P(sx, sy, "coolwhite", t)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-temple-incense-koro.png")


def draw_river_pleasure_skiff() -> None:
    c = new_canvas(4, 2, PALETTE)
    water_ellipse_34(c, 32.0, 22.0, 29.5, 8.2, deep_mat="blue", ripple_mat="teal", seed=221)
    # Sleek tapered Edo cedar river pleasure-skiff (chokibune)
    for y in range(9, 25):
        v = (y - 16.5) / 8.0
        half_w = int(round(27 * math.sqrt(max(0.06, 1.0 - v * v * 0.80))))
        for dx in range(-half_w, half_w + 1):
            px = 32 + dx
            nx = dx / max(1.0, float(half_w))
            is_rim = abs(dx) >= half_w - 1 or y in (9, 10)
            if y >= 20:
                _, t = tex_plank(px, y, "cedar", 5 if nx < 0.2 else 3, pitch=2, s=15)
                c.P(px, y, "cedar", max(1, min(6, t)))
            elif is_rim:
                c.P(px, y, "wood", 5 if y <= 12 else 3)
            elif -13 <= dx <= 13:
                # Woven pale-green/straw tatami mat seating deck amidships
                border = dx in (-13, 13) or y in (11, 19)
                c.P(px, y, "navy" if border else "midori", 3 if border else (6 if (px + y) % 2 == 0 else 5))
            else:
                c.P(px, y, "floorwood", 4 if nx < 0 else 3)
    # Low red-lacquer tea table with sake flask & zabuton cushions on tatami
    c.box3(28, 12, 8, 3, 3, "red", tt=4, ft=2, seed=225)
    c.P(31, 11, "white", 6)
    c.P(33, 12, "white", 5)
    c.R(22, 13, 4, 4, "navy", 4)
    c.R(38, 13, 4, 4, "red", 4)
    # Bow copper fitting + resting sculling oar (ro)
    c.HL(5, 15, 3, "cha", 6)
    c.line(44, 15, 58, 24, "yellow", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-river-pleasure-skiff.png")


def draw_watch_yagura_bell() -> None:
    c = new_canvas(2, 4, PALETTE)
    grounded_shadow(c, 4, 59, 24, 3)
    # Four corner stone footings
    stone_plinth(c, 5, 54, 7, 2, 4, mat="stone", seed=231)
    stone_plinth(c, 20, 54, 7, 2, 4, mat="stone", seed=233)
    # Tapered timber A-frame fire-watch tower legs & cross-braces + climbing ladder rungs
    c.line(7, 54, 9, 14, "wood", 5)
    c.line(8, 54, 10, 14, "wood", 4)
    c.line(23, 54, 21, 14, "wood", 3)
    c.line(24, 54, 22, 14, "darkwood", 2)
    # X-braces and horizontal ladder rungs
    for ry in range(20, 53, 5):
        w_span = int(round(12 + (ry - 14) * 0.12))
        x0 = 16 - w_span // 2
        c.HL(x0, ry, w_span, "cedar", 5)
    c.line(9, 26, 22, 38, "darkwood", 3)
    c.line(22, 26, 9, 38, "darkwood", 3)
    c.line(8, 40, 23, 52, "darkwood", 3)
    c.line(23, 40, 8, 52, "darkwood", 3)
    # Upper watch platform railing & pitched ibushi-kawara gable rooflet
    c.box3(7, 15, 18, 3, 3, "wood", tt=5, ft=3, seed=237)
    for dy in range(6):
        py = 3 + dy
        rw = 10 + dy * 3
        c.HL(16 - rw // 2, py, rw, "ibushi", 6 if dy < 2 else (4 if dy < 5 else 2))
    # Hanging bronze hansho alarm bell under rooflet + wooden striker mallet
    c.cyl3(16, 10, 3, 1, 5, "cha", top_t=6, seed=239)
    c.HL(12, 14, 9, "cha", 5)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "se-se07-watch-yagura-bell.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_shop_noren_rack()
    draw_temple_incense_koro()
    draw_river_pleasure_skiff()
    draw_watch_yagura_bell()
    print(f"[se07_b03] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
