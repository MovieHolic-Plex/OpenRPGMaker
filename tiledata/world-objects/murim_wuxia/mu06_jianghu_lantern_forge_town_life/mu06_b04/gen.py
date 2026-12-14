#!/usr/bin/env python3
"""MU06 mu06_b04 generator — Bronze Incense Censer, Plum Puddle Decal, Festive Cracker Decal, Bamboo Fence Lantern."""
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
    silk_lantern_34,
    stone_plinth,
    tex_cluster,
    water_ellipse_34,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/murim-wuxia.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_bronze_incense_censer() -> None:
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 5, 27, 22, 3)
    # Octagonal stone courtyard plinth
    stone_plinth(c, 6, 22, 20, 3, 4, mat="stone", seed=401)
    # Tripod bronze legs
    c.post(9, 17, 23, "cha", w=2, t=4)
    c.post(15, 18, 24, "cha", w=3, t=5)
    c.post(21, 17, 23, "cha", w=2, t=3)
    # Ornate bronze ding cauldron belly + twin upright ear-handles
    c.cyl3(16, 11, 7, 2, 7, "cha", top_t=6, seed=405)
    c.R(7, 9, 2, 5, "cha", 6)
    c.R(23, 9, 2, 5, "cha", 4)
    # Glowing incense embers & warm flame core visible through pierced bronze lid
    flame_cluster_34(c, 16, 12, 4, 5, seed=409)
    # Pierced dome lid & dragon finial above ember vents
    c.HL(12, 7, 9, "cha", 5)
    c.HL(14, 6, 5, "cha", 6)
    c.P(16, 4, "cha", 7)
    c.P(16, 5, "cha", 6)
    # Subtle pale incense smoke curl
    c.P(15, 2, "coolwhite", 5)
    c.P(17, 1, "coolwhite", 4)
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-bronze-incense-censer.png")


def draw_decal_plum_puddle() -> None:
    c = new_canvas(2, 2, PALETTE)
    # Wet blue-grey cobblestone margin around irregular courtyard puddle
    for y in range(4, 28):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.5
            dy = (y - 16.0) / 10.5
            wob = 0.14 * math.sin(x * 0.45 + y * 0.3)
            if dx * dx + dy * dy + wob <= 1.0:
                _, t = tex_cluster(x, y, "flagstone", 3 if y < 16 else 2, s=419, scale=3)
                if (x % 6 == 0) or (y % 5 == 0):
                    t = 1
                c.P(x, y, "flagstone", t)
    # Rippling azure rainwater puddle inside flagstone depression
    water_ellipse_34(c, 16.0, 16.0, 9.6, 7.2, deep_mat="blue", ripple_mat="teal", seed=421)
    water_ellipse_34(c, 11.5, 18.0, 5.2, 3.8, deep_mat="blue", ripple_mat="teal", seed=423)
    # Floating crimson & pink fallen plum blossom petals
    petals = ((11, 14, "red", 5), (12, 14, "pink", 5), (18, 13, "pink", 5), (20, 17, "red", 4), (14, 19, "pink", 4), (8, 22, "red", 4), (23, 12, "pink", 5))
    for px, py, pm, pt in petals:
        c.P(px, py, pm, pt)
        c.P(px + 1, py, pm, max(3, pt - 1))
    cleanup_and_selout(c, decal=True)
    c.save(OUT_DIR / "mu-mu06-decal-plum-puddle.png")


def draw_decal_festive_cracker_mat() -> None:
    c = new_canvas(2, 2, PALETTE)
    # Organic courtyard stone scatter + sinuous braided red-and-gold Jianghu firecracker string & 2-4px burst crimson paper clusters (zero rigid square rug!)
    for sx, sy, rx, ry in ((11, 13, 6.2, 4.0), (20, 18, 6.8, 4.4), (13, 22, 5.4, 3.5)):
        for y in range(int(sy - ry - 1), int(sy + ry + 2)):
            for x in range(int(sx - rx - 1), int(sx + rx + 2)):
                dd = ((x - sx) / rx) ** 2 + ((y - sy) / ry) ** 2
                if dd <= 1.0:
                    _, t = tex_cluster(x, y, "flagstone", 3 if y <= sy else 2, s=431, scale=2)
                    c.P(x, y, "flagstone", t)
    # S-curved braided crimson & gold firecracker string across flagstones
    spine = [(7, 9), (10, 11), (13, 13), (16, 15), (19, 17), (22, 20), (24, 23)]
    for idx, (cx, cy) in enumerate(spine):
        c.R(cx - 1, cy - 1, 2, 2, "cha", 6)
        # Flanking 3x2 / 2x3 chunky red firecracker cylinders with gold end-caps
        ox, oy = (-3, 1) if idx % 2 == 0 else (2, -2)
        c.R(cx + ox, cy + oy, 3, 2, "red", 5 if idx % 2 == 0 else 4)
        c.P(cx + ox, cy + oy, "cha", 6)
    # Chunky 2-4px burst red paper husks & festive gold coin clusters
    for bx, by, bw, bh, m, t in (
        (6, 15, 3, 2, "red", 4),
        (21, 11, 3, 2, "red", 5),
        (15, 8, 2, 2, "cha", 6),
        (9, 22, 3, 2, "red", 4),
        (17, 23, 3, 2, "aka", 4),
        (24, 15, 2, 2, "red", 4),
    ):
        c.R(bx, by, bw, bh, m, t)
    cleanup_and_selout(c, decal=True)
    c.save(OUT_DIR / "mu-mu06-decal-festive-cracker-mat.png")


def draw_fence_lantern_segment() -> None:
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 3, 27, 42, 3)
    # Left & right granite courtyard posts
    stone_plinth(c, 3, 14, 7, 3, 13, mat="stone", seed=441)
    stone_plinth(c, 38, 10, 7, 3, 17, mat="stone", seed=443)
    # Green-bamboo horizontal rails & diamond lattice fence span between posts
    c.tube(10, 38, 15, "foliage", t=4, th=2)
    c.tube(10, 38, 24, "foliage", t=3, th=2)
    for x in range(11, 38):
        for y in range(17, 24):
            if (x + y) % 4 == 0 or (x - y) % 4 == 0:
                c.P(x, y, "midori", 5 if y < 20 else 3)
        # Bamboo joint rings on top rail
        if x % 7 == 0:
            c.VL(x, 15, 2, "cha", 5)
    # Warm glowing stone/wood post-lantern mounted atop right granite pillar
    silk_lantern_34(c, 41, 3, 3, 7, silk_mat="red", glow_mat="orange", cap_mat="darkwood", tassel_mat="red")
    cleanup_and_selout(c)
    c.save(OUT_DIR / "mu-mu06-fence-lantern-segment.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_bronze_incense_censer()
    draw_decal_plum_puddle()
    draw_decal_festive_cracker_mat()
    draw_fence_lantern_segment()
    print(f"[mu06_b04] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
