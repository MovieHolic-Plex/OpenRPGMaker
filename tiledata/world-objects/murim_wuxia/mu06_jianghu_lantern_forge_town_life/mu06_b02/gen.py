#!/usr/bin/env python3
"""MU06 mu06_b02 generator — Sword Forge Hearth, Steaming Dimsum Cart, Canal Sampan & Dragon Basin."""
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
    tex_brick,
    tex_cluster,
    tex_plank,
    water_ellipse_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_sword_forge_hearth() -> None:
    c = new_canvas(3, 3, PALETTE)
    grounded_shadow(c, 3, 42, 42, 3)
    # Main blue-stone & kawara brick blacksmith hearth base (left + center)
    c.box3(4, 21, 28, 7, 16, "kawara", tt=5, ft=3, seed=101)
    # Masonry courses on front wall
    c.F(5, 28, 26, 14, lambda wx, wy, lx, ly: tex_brick(wx, wy, "kawara", 3, course=4, blen=7, s=7))
    # Chimney hood rising at back-center
    c.box3(8, 4, 18, 5, 17, "ibushi", tt=5, ft=3, seed=103)
    c.box3(11, 2, 12, 2, 3, "stone", tt=5, ft=3, seed=105)
    # Arched firebox mouth with roaring coal embers & flames
    for dy in range(10):
        py = 25 + dy
        aw = 12 if dy >= 3 else (10 if dy == 2 else 6)
        ax = 17 - aw // 2
        c.HL(ax, py, aw, "darkwood", 1)
    # Bed of glowing charcoal + roaring forge fire
    c.HL(12, 33, 10, "red", 3)
    c.HL(13, 34, 8, "aka", 5)
    flame_cluster_34(c, 17, 33, 5, 8, seed=11)
    # Glowing heated Wuxia jian sword blade resting on front forge lip
    c.line(8, 25, 23, 25, "orange", 5)
    c.line(8, 26, 18, 26, "aka", 6)
    c.HL(5, 25, 3, "cha", 5)  # brass hilt guard
    # Side wooden piston bellows box on right
    c.box3(32, 25, 12, 5, 11, "wood", tt=5, ft=3, seed=109)
    c.HL(34, 27, 8, "cha", 5)
    c.tube(29, 33, 31, "steel", t=4, th=2)  # iron tuyere pipe feeding hearth
    c.post(41, 20, 27, "darkwood", w=2, t=4)  # bellows pull handle
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-sword-forge-hearth.png")


def draw_bamboo_dimsum_fire_cart() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 4, 27, 40, 3)
    # Darkwood push-cart bed & front panel
    c.box3(7, 13, 32, 5, 8, "wood", tt=5, ft=3, seed=121)
    # Push handles on left & supporting leg on right
    c.tube(2, 8, 15, "darkwood", t=4, th=2)
    c.post(35, 21, 28, "darkwood", w=3, t=3)
    c.post(9, 21, 28, "darkwood", w=3, t=3)
    # Spoked wooden cart wheel front-center
    for dy in range(-5, 6):
        for dx in range(-5, 6):
            d2 = dx * dx + dy * dy
            if 15 <= d2 <= 26:
                c.P(21 + dx, 23 + dy, "darkwood", 4 if dy < 0 else 2)
            elif d2 <= 2:
                c.P(21 + dx, 23 + dy, "cha", 6)
            elif (dx == 0 or dy == 0 or abs(dx) == abs(dy)) and d2 < 15:
                c.P(21 + dx, 23 + dy, "cedar", 4)
    # Glowing charcoal brazier firebox embedded in cart front
    c.R(12, 18, 7, 4, "darkwood", 1)
    flame_cluster_34(c, 15, 21, 3, 4, seed=19)
    # Stacked round bamboo dimsum steamers (using midori/moss + cha rims so breeze animates steam/bamboo!)
    for tier, sy in enumerate((11, 8, 5)):
        c.cyl3(15, sy, 5, 2, 3, "cha" if tier == 1 else "midori", top_t=5, seed=130 + tier)
        c.HL(11, sy + 2, 9, "darkwood", 2)
    # Rising white wisps of dimsum steam above top steamer
    for sx, sy, t in ((13, 2, 6), (14, 1, 5), (17, 2, 5), (16, 0, 4)):
        c.P(sx, sy, "coolwhite", t)
    # Brass tea kettle & porcelain bowls on right side of cart
    c.cyl3(28, 10, 4, 2, 4, "cha", top_t=6, seed=141)
    c.line(32, 11, 35, 9, "cha", 6)  # kettle spout
    c.HL(34, 13, 3, "white", 6)
    c.HL(34, 14, 3, "blue", 4)
    # Small overhead bamboo pole & red tea pennant on right corner
    c.post(37, 2, 14, "midori", w=2, t=4)
    for dy in range(7):
        for dx in range(6):
            if not (dy >= 5 and dx in (2, 3)):
                c.P(39 + dx, 3 + dy, "red", 4 if dx < 3 else 3)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-bamboo-dimsum-fire-cart.png")


def draw_canal_sampan_boat() -> None:
    c = new_canvas(4, 2, PALETTE)
    # Rippling azure-teal canal water cushion around moored hull
    water_ellipse_34(c, 32.0, 22.0, 29.5, 8.2, deep_mat="blue", ripple_mat="teal", seed=201)
    # Tapered 3/4 wooden Jiangnan sampan hull
    for y in range(9, 25):
        v = (y - 16.5) / 8.0
        half_w = int(round(26 * math.sqrt(max(0.08, 1.0 - v * v * 0.78))))
        for dx in range(-half_w, half_w + 1):
            px = 32 + dx
            nx = dx / max(1.0, float(half_w))
            is_rim = abs(dx) >= half_w - 1 or y in (9, 10)
            if y >= 20:
                # Hull outer plank side above waterline
                _, t = tex_plank(px, y, "wood", 4 if nx < 0.2 else 2, pitch=2, s=9)
                c.P(px, y, "wood", max(1, min(6, t)))
            elif is_rim:
                c.P(px, y, "cedar", 5 if y <= 12 else 3)
            else:
                # Interior deck planks & thwarts
                thwart = (dx in (-12, -11, 11, 12))
                mat = "cedar" if thwart else "floorwood"
                c.P(px, y, mat, 4 if thwart else (3 if (px // 4) % 2 == 0 else 2))
    # Arched woven bamboo mat cabin canopy amidships
    for y in range(5, 19):
        arch = math.sin(max(0.0, min(1.0, (y - 5) / 13.0)) * math.pi)
        for x in range(21, 43):
            weave = ((x + y) % 3 == 0)
            t = 6 if y < 9 else (5 if y < 14 else 3)
            if weave:
                t = max(2, t - 1)
            if x in (21, 42):
                c.P(x, y, "darkwood", 3)
            else:
                c.P(x, y, "cha", min(7, t))
    # Warm small hanging bow lantern & coiled mooring rope + wooden oar
    c.P(10, 13, "orange", 5)
    c.P(10, 14, "red", 4)
    c.P(11, 13, "orange", 4)
    c.line(45, 14, 57, 24, "cedar", 5)
    c.line(45, 15, 56, 25, "wood", 3)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-canal-sampan-boat.png")


def draw_dragon_water_basin() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 5, 27, 38, 3)
    # Octagonal carved granite courtyard water basin (center-right)
    for y in range(11, 28):
        inset = max(0, 14 - y) if y < 14 else (max(0, y - 24) if y > 24 else 0)
        x0, x1 = 10 + inset, 42 - inset
        for x in range(x0, x1 + 1):
            if y <= 19:
                # Stone rim around top plane
                on_rim = x <= x0 + 2 or x >= x1 - 2 or y <= 12 or y >= 18
                if on_rim:
                    c.P(x, y, "stone", 6 if (y <= 13 and x < 30) else 4)
            else:
                # Carved front lotus-panel granite wall
                _, t = tex_cluster(x, y, "stone", 4 if x < 26 else 2, s=211, scale=3)
                if y == 20:
                    t = 2
                elif (x - 14) % 6 == 0 and 22 <= y <= 26:
                    t = 1
                c.P(x, y, "stone", max(1, min(6, t)))
    # Sparkling rippling azure water inside basin
    water_ellipse_34(c, 26.0, 15.2, 12.2, 2.7, deep_mat="blue", ripple_mat="teal", seed=223)
    # Carved stone dragon-head spout pillar on left pouring water arc into basin
    stone_plinth(c, 5, 4, 9, 3, 18, mat="kawara", seed=227)
    # Sculpted dragon head & jaws projecting right
    c.R(12, 6, 7, 5, "stone", 5)
    c.HL(13, 5, 4, "stone", 6)
    c.P(11, 4, "cha", 6)  # horn
    c.P(15, 7, "orange", 5)  # dragon eye glint
    # Vertical cascading azure water jet + splash foam into basin!
    for py in range(9, 16):
        c.P(18, py, "blue", 5 if py % 2 == 0 else 4)
        c.P(19, py, "teal", 4 if py % 2 == 1 else 5)
    c.P(17, 15, "coolwhite", 5)
    c.P(20, 15, "teal", 5)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-dragon-water-basin.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_sword_forge_hearth()
    draw_bamboo_dimsum_fire_cart()
    draw_canal_sampan_boat()
    draw_dragon_water_basin()
    print(f"[mu06_b02] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
