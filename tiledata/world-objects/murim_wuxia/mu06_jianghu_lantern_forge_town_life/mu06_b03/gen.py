#!/usr/bin/env python3
"""MU06 mu06_b03 generator — Inn Calligraphy Banner, Martial Gong Rack, Herbalist Cabinet, Lotus Rainjar."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    cleanup_and_selout,
    grounded_shadow,
    new_canvas,
    stone_plinth,
    tex_cluster,
    water_ellipse_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_inn_calligraphy_banner() -> None:
    c = new_canvas(2, 3, PALETTE)
    grounded_shadow(c, 4, 43, 22, 3)
    # Twin carved stone foot blocks + A-frame darkwood sign stand
    stone_plinth(c, 4, 37, 10, 3, 5, mat="stone", seed=301)
    c.post(7, 5, 38, "darkwood", w=4, t=4)
    c.tube(6, 28, 7, "darkwood", t=4, th=2)
    c.line(11, 14, 17, 9, "wood", 4)
    # Hanging cream & vermilion cloth wine-shop calligraphy banner ("客棧 / 酒")
    for dy in range(24):
        py = 10 + dy
        sway = 1 if (dy // 6) % 2 == 1 else 0
        x0 = 13 + sway
        for dx in range(14):
            px = x0 + dx
            if dy >= 20 and abs(dx - 6.5) > (24 - dy) * 1.6:
                continue
            is_trim = dx in (0, 1, 12, 13) or dy in (0, 1, 19)
            if is_trim:
                c.P(px, py, "red", 4 if dx < 7 else 2)
            else:
                pleat = 5 if ((dx + dy // 3) % 3 != 0) else 4
                c.P(px, py, "cream", pleat)
    # Bold ink calligraphy strokes + red vermilion seal stamp in center
    for sx, sy in ((18, 14), (19, 14), (20, 14), (21, 14), (19, 15), (19, 16), (18, 17), (20, 17), (21, 18)):
        c.P(sx, sy, "darkwood", 1)
    c.R(20, 21, 3, 3, "red", 4)
    # Crimson hanging tassels at bottom tip
    c.VL(20, 33, 4, "red", 4)
    c.P(19, 35, "cha", 6)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-inn-calligraphy-banner.png")


def draw_martial_gong_rack() -> None:
    c = new_canvas(3, 3, PALETTE)
    grounded_shadow(c, 4, 42, 40, 3)
    # Left & right granite base feet
    stone_plinth(c, 4, 36, 10, 3, 6, mat="stone", seed=311)
    stone_plinth(c, 34, 36, 10, 3, 6, mat="stone", seed=313)
    # Vermilion-lacquered upright pillars & upturned temple crossbar
    c.post(7, 8, 37, "red", w=4, t=3)
    c.post(37, 8, 37, "red", w=4, t=3)
    c.tube(3, 45, 7, "darkwood", t=4, th=3)
    c.HL(2, 6, 44, "red", 4)
    c.P(2, 5, "cha", 6)
    c.P(45, 5, "cha", 6)
    c.tube(10, 38, 12, "red", t=3, th=2)
    # Hanging cords
    c.VL(19, 10, 5, "cha", 5)
    c.VL(27, 10, 5, "cha", 5)
    # Hammered bronze martial gong disk (center)
    for dy in range(-9, 10):
        for dx in range(-9, 10):
            r = math.hypot(dx, dy)
            if r <= 9.2:
                px, py = 23 + dx, 24 + dy
                if r <= 3.0:
                    # Raised central boss
                    c.P(px, py, "cha", 7 if (dx <= 0 and dy <= 0) else 5)
                elif 7.6 <= r <= 9.2:
                    c.P(px, py, "cha", 3 if dx > 0 else 5)
                else:
                    shine = ((dx + dy) in (-3, -2, -1) and dx < 3)
                    c.P(px, py, "cha", 6 if shine else (5 if dx < 0 else 4))
    # Small side war-drum mounted on right post + padded striker mallet on left hook
    c.cyl3(36, 21, 4, 2, 6, "cream", top_t=5, seed=319)
    c.HL(32, 23, 9, "red", 4)
    c.VL(12, 18, 10, "cedar", 5)
    c.R(11, 26, 3, 3, "red", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-martial-gong-rack.png")


def draw_herbalist_drying_cabinet() -> None:
    c = new_canvas(3, 3, PALETTE)
    grounded_shadow(c, 4, 42, 40, 3)
    # Tall multi-drawer cedar apothecary medicine chest (back-left) with full 7px Class A 3/4 top deck!
    c.box3(5, 5, 22, 7, 29, "wood", tt=5, ft=3, seed=331)
    # Plank joinery on 3/4 top deck + crisp front bevel & eave shadow
    c.HL(6, 8, 20, "wood", 4)
    c.HL(6, 11, 20, "cedar", 5)
    c.HL(6, 12, 20, "darkwood", 1)
    # Grid of 4x3 apothecary herb drawers with brass pulls & paper labels
    for row in range(4):
        for col in range(3):
            dx0 = 7 + col * 6
            dy0 = 14 + row * 6
            c.R(dx0, dy0, 5, 5, "cedar", 4 if col == 0 else 3)
            c.HL(dx0, dy0 + 4, 5, "darkwood", 1)
            c.P(dx0 + 1, dy0 + 1, "cream", 5)  # herb label
            c.P(dx0 + 3, dy0 + 2, "cha", 6)    # brass ring pull
    # Porcelain mortar & pestle + celadon medicine gourd resting clearly ON the 3/4 top deck
    c.R(8, 6, 5, 3, "white", 6)
    c.HL(9, 8, 3, "coolwhite", 4)
    c.P(12, 5, "cha", 5)
    c.R(19, 3, 4, 6, "teal", 4)
    c.P(19, 4, "teal", 5)
    c.P(20, 2, "red", 4)
    # Front-right tilted bamboo A-frame herb-drying rack with 2 woven trays
    c.post(28, 16, 41, "darkwood", w=2, t=4)
    c.post(41, 16, 41, "darkwood", w=2, t=3)
    for ty, herb_mat in ((18, "foliage"), (29, "red")):
        c.box3(27, ty, 17, 6, 3, "cha", tt=6, ft=4, seed=340 + ty)
        # Dried herbs, wolfberries & pale ginseng roots in 2-3px chunks inside tray
        for hx in range(29, 41, 3):
            c.R(hx, ty + 2, 2, 2, herb_mat, 4 if hx < 36 else 3)
            c.R(hx + 1, ty + 3, 2, 1, "cream", 5)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-herbalist-drying-cabinet.png")


def draw_courtyard_lotus_rainjar() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 5, 27, 22, 3)
    # Wide celadon-glazed courtyard rainwater vat
    for dy in range(16):
        py = 12 + dy
        u = dy / 15.0
        rx = int(round(11 * (0.85 + 0.18 * math.sin(u * math.pi * 0.85))))
        for dx in range(-rx, rx + 1):
            px = 16 + dx
            nx = dx / max(1.0, float(rx))
            base_t = 4 if nx < -0.25 else (3 if nx < 0.35 else 1)
            if dy in (4, 5):
                # Carved dragon-scroll relief band
                c.P(px, py, "moss", max(1, base_t + 1))
            else:
                _, ct = tex_cluster(px, py, "teal", base_t, s=351, scale=2)
                c.P(px, py, "teal", max(1, min(5, ct)))
    # Thick glazed rim + rippling azure rainwater inside mouth
    for y in range(7, 15):
        for x in range(5, 28):
            dx = (x - 16.0) / 10.8
            dy = (y - 11.0) / 3.8
            if dx * dx + dy * dy <= 1.05:
                c.P(x, y, "moss", 5 if dy > 0 else 3)
    water_ellipse_34(c, 16.0, 11.0, 8.8, 2.7, deep_mat="blue", ripple_mat="teal", seed=357)
    # Floating round jade lotus pads + blooming pink-white lotus blossom
    for lx, ly in ((11, 11), (12, 11), (12, 12), (20, 11), (21, 11)):
        c.P(lx, ly, "foliage", 5 if lx < 16 else 4)
    for ox, oy, m, t in ((0, -2, "pink", 5), (-1, -1, "pink", 4), (0, -1, "white", 6), (1, -1, "pink", 4), (0, 0, "orange", 5)):
        c.P(16 + ox, 10 + oy, m, t)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-courtyard-lotus-rainjar.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_inn_calligraphy_banner()
    draw_martial_gong_rack()
    draw_herbalist_drying_cabinet()
    draw_courtyard_lotus_rainjar()
    print(f"[mu06_b03] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
