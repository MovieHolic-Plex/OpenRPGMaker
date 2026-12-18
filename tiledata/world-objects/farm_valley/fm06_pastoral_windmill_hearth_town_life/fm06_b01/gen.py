#!/usr/bin/env python3
"""FM06 fm06_b01 generator — 4 repeatable pastoral village props."""
from __future__ import annotations

import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    burlap_sack_34,
    cleanup_and_selout,
    foliage_blossom_tuft,
    grounded_shadow,
    new_canvas,
    oak_barrel_34,
    oak_trough_34,
    picket_fence_34,
    pumpkin_34,
    slatted_crate_34,
    sunflower_head_34,
    tex_cluster,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_country_clothesline() -> None:
    """w=3, h=2 (48x32): 3/4 twin ash-oak T-posts, sheet, pink gingham apron, blue shirt, wicker basket."""
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 3, 27, 42, 3)

    # 3/4 timber base sleepers under left & right T-posts (shows 3px top plane + 2px front)
    c.box3(3, 24, 9, 3, 2, "wood", tt=5, ft=3, grain=False)
    c.box3(36, 24, 9, 3, 2, "wood", tt=5, ft=3, grain=False)

    # Left & right vertical ash-oak posts + diagonal braces
    c.post(6, 5, 26, "cedar", w=3, t=4)
    c.post(39, 5, 26, "cedar", w=3, t=4)
    # 3/4 angled top crossbars (visible top face extending back-left to front-right)
    c.box3(4, 4, 7, 3, 2, "cedar", tt=5, ft=3, grain=False)
    c.box3(37, 4, 7, 3, 2, "cedar", tt=5, ft=3, grain=False)
    c.line(8, 10, 11, 7, "wood", 4)
    c.line(39, 10, 36, 7, "wood", 3)

    # Twin taut hemp clotheslines (back line y=6, front main line y=8)
    for x in range(10, 38):
        sag = 1 if 17 <= x <= 30 else 0
        c.P(x, 6 + sag, "straw", 4)
        c.P(x, 8 + sag, "cha", 6 if x % 2 == 0 else 5)

    # 1) Fluttering crisp white linen bedsheet (x=10..21, y=9..23) billowing right at bottom
    for dy in range(14):
        py = 9 + dy
        billow = 1 if dy >= 9 else 0
        for dx in range(11):
            px = 10 + dx + billow
            if dy == 13 and dx in (0, 4, 5, 10):
                continue
            fold = (dx + dy // 3) % 4
            if fold == 0:
                c.P(px, py, "coolwhite", 4 if dy < 10 else 3)
            elif dx < 7 and dy < 10:
                c.P(px, py, "white", 6 if fold == 2 else 5)
            else:
                c.P(px, py, "white", 4)
    # Wooden clothespins on linen sheet
    c.VL(11, 7, 3, "cha", 6)
    c.VL(19, 8, 3, "cha", 6)

    # 2) Pink gingham farm apron (x=23..30, y=9..21) with 2x2 checkered weave & white bib/pocket
    for dy in range(12):
        py = 9 + dy
        x_start = 24 if dy < 3 else 23
        x_end = 29 if dy < 3 else 30
        for px in range(x_start, x_end + 1):
            if dy in (4, 5) and 25 <= px <= 28:
                # White apron front pocket
                c.P(px, py, "white", 6 if px <= 26 else 5)
            else:
                chk = ((px // 2) + (py // 2)) % 2 == 0
                c.P(px, py, "pink" if chk else "cream", 4 if chk else 5)
    # Apron waist ties fluttering right
    c.P(31, 13, "pink", 4)
    c.P(32, 14, "pink", 3)
    c.VL(24, 8, 3, "cha", 6)
    c.VL(29, 8, 3, "cha", 6)

    # 3) Blue chambray workshirt (x=32..38, y=9..20) with sleeves & cream collar
    for dy in range(11):
        py = 9 + dy
        for px in range(32, 39):
            in_sleeve = dy <= 4 or (33 <= px <= 37)
            if not in_sleeve:
                continue
            if dy <= 1 and px in (34, 36):
                c.P(px, py, "cream", 5)
            elif px == 35 and dy >= 2:
                c.P(px, py, "blue", 5 if dy % 2 == 0 else 3)
            else:
                _, t = tex_cluster(px, py, "blue", 4 if px <= 35 else 3, s=17, scale=2)
                c.P(px, py, "blue", max(2, min(5, t)))
    c.VL(33, 7, 3, "cha", 6)
    c.VL(37, 7, 3, "cha", 6)

    # 4) 3/4 Wicker laundry basket on ground (cx=23, cy=22, generous elliptical opening brimming with linen)
    oak_barrel_34(
        c,
        23,
        22,
        6,
        2,
        5,
        stave_mat="cha",
        hoop_mat="straw",
        lid_mat="white",
        open_fill="milk",
        seed=19,
    )
    # Folded blue & pink cloth corner peeking out of wicker basket top
    c.HL(21, 21, 4, "white", 6)
    c.HL(24, 22, 3, "pink", 4)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-country-clothesline.png")


def draw_cottage_flowerbox_planter() -> None:
    """w=2, h=2 (32x32): 3/4 whitewashed timber flowerbox with geraniums, marigolds, bluebells & ivy."""
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 3, 27, 26, 3)

    # 3/4 timber feet
    c.R(5, 26, 4, 3, "cedar", 3)
    c.R(23, 26, 4, 3, "cedar", 2)

    # 3/4 whitewashed timber flowerbox (6px visible top bed + 8px front paneled elevation)
    oak_trough_34(
        c,
        3,
        13,
        26,
        6,
        8,
        wood_mat="coolwhite",
        rim_mat="white",
        fill="soil",
        seed=31,
    )
    # Crisp cottage recessed front panel in bright whitewash
    c.R(6, 20, 8, 5, "white", 5)
    c.HL(6, 20, 8, "coolwhite", 3)
    c.R(18, 20, 8, 5, "white", 4)
    c.HL(18, 20, 8, "coolwhite", 3)

    # Lush 3/4 foliage mound overflowing top soil bed (y=4..16)
    c.blob(
        [(8.5, 11.5, 5.2), (15.5, 9.5, 5.8), (22.5, 11.5, 5.2), (12.0, 13.5, 4.5), (19.5, 13.5, 4.5)],
        "foliage",
        base=4,
        s=37,
        rim=1,
    )

    # Clustered pink geraniums (left-center), golden marigolds (center-right), and bluebells (right & left-top)
    geraniums = [(8, 9), (13, 7), (12, 12)]
    for gx, gy in geraniums:
        for ox, oy, m, t in ((0, 0, "pink", 5), (-1, 0, "pink", 4), (1, 0, "red", 4), (0, -1, "pink", 5), (0, 1, "red", 3)):
            c.P(gx + ox, gy + oy, m, t)

    marigolds = [(18, 8), (21, 12)]
    for mx, my in marigolds:
        for ox, oy, m, t in ((0, 0, "yellow", 5), (-1, 0, "yellow", 4), (1, 0, "orange", 4), (0, -1, "yellow", 5), (0, 1, "orange", 4)):
            c.P(mx + ox, my + oy, m, t)

    bluebells = [(6, 12), (24, 9), (16, 11)]
    for bx, by in bluebells:
        c.P(bx, by, "blue", 5)
        c.P(bx + 1, by, "blue", 4)
        c.P(bx, by + 1, "navy", 4)

    # Trailing green ivy vines cascading over the front whitewashed rim
    for vx, vy, ln in ((7, 17, 6), (8, 18, 4), (15, 17, 5), (23, 17, 7), (24, 18, 5)):
        for k in range(ln):
            c.P(vx + (k % 2), vy + k, "green" if k % 2 == 0 else "foliage", 4 if k < ln - 1 else 3)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-cottage-flowerbox-planter.png")


def draw_harvest_crate_cluster() -> None:
    """w=2, h=2 (32x32): 3/4 slatted wooden orchard crate with red apples, plump pumpkin & burlap grain sack."""
    c = new_canvas(2, 2, PALETTE)
    grounded_shadow(c, 2, 27, 28, 3)

    # Back-right: plump tied burlap grain sack (cx=23, cy=3, rx=6, h=19)
    burlap_sack_34(c, 23, 3, 6, 19, mat="straw", cord_mat="cha", seed=41)
    # Embroidered wheat patch on burlap belly
    c.R(22, 11, 3, 3, "cha", 5)
    c.P(23, 12, "yellow", 5)

    # Left: 3/4 slatted orchard crate brimming with crisp red & russet apples (top_h=6, front_h=11)
    slatted_crate_34(
        c,
        2,
        9,
        16,
        6,
        11,
        mat="cedar",
        trim="wood",
        fill_a="red",
        fill_b="maple",
        seed=43,
    )
    # Green apple leaf sprigs tucked among mounded apples
    c.P(7, 8, "green", 5)
    c.P(8, 8, "foliage", 4)
    c.P(13, 9, "green", 4)

    # Front-right: plump 3/4 ribbed harvest pumpkin sitting forward of sack
    pumpkin_34(c, 22, 22, 6, 5, mat="orange", rib_mat="aka", stem_mat="foliage")

    # Trio of loose spilled red orchard apples at front-center on ground
    for ax, ay, m in ((12, 25, "red"), (15, 26, "maple"), (14, 24, "red")):
        c.R(ax, ay, 3, 3, m, 4)
        c.P(ax, ay, m, 5)
        c.P(ax + 2, ay + 2, m, 2)

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-harvest-crate-cluster.png")


def draw_picket_sunflower_fence() -> None:
    """w=3, h=2 (48x32): 3/4 crisp white picket fence backed by tall nodding golden sunflowers."""
    c = new_canvas(3, 2, PALETTE)
    grounded_shadow(c, 3, 27, 42, 3)

    # Raised 3/4 garden soil & moss border mound behind fence (y=17..26)
    c.box3(4, 18, 40, 4, 5, "soil", tt=3, ft=2, seed=51)

    # Lush green sunflower stalks & broad leaf canopy behind the picket fence (y=6..21)
    c.blob(
        [
            (9.5, 14.0, 5.2),
            (18.0, 13.0, 5.8),
            (28.0, 14.0, 5.6),
            (38.5, 13.5, 5.2),
            (13.5, 17.0, 4.5),
            (33.5, 17.0, 4.5),
        ],
        "foliage",
        base=4,
        s=53,
        rim=1,
    )
    for sx in (10, 20, 30, 39):
        c.VL(sx, 8, 12, "green", 4)
        c.VL(sx + 1, 8, 12, "foliage", 3)

    # 4 tall nodding 3/4 golden-yellow sunflower heads at staggered pastoral heights
    sunflower_head_34(c, 10, 8, 4, petal_mat="yellow", disk_mat="wood")
    sunflower_head_34(c, 20, 6, 5, petal_mat="yellow", disk_mat="wood")
    sunflower_head_34(c, 30, 9, 4, petal_mat="yellow", disk_mat="wood")
    sunflower_head_34(c, 39, 7, 4, petal_mat="yellow", disk_mat="wood")

    # Front layer: 3/4 crisp white-painted wooden picket fence (x=3..45, base_y=28, h=14)
    picket_fence_34(c, 3, 45, 28, 14, picket_mat="white", rail_mat="coolwhite", pitch=5)

    # Low front grass & daisy accents hugging picket bases
    foliage_blossom_tuft(
        c,
        [(8.0, 26.5, 2.4), (24.0, 26.5, 2.6), (40.0, 26.5, 2.4)],
        leaf_mat="green",
        flower_mat="yellow",
        flower_alt="pink",
        seed=59,
    )

    cleanup_and_selout(c)
    c.save(OUT_DIR / "fm-fm06-picket-sunflower-fence.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_country_clothesline()
    draw_cottage_flowerbox_planter()
    draw_harvest_crate_cluster()
    draw_picket_sunflower_fence()
    print(f"[fm06_b01] Generated 4 sprites -> {OUT_DIR}")


if __name__ == "__main__":
    main()
