#!/usr/bin/env python3
"""FM06 fm06_b05 generator — 8 distinct non-mirrored sibling variants (-v2 / -v3) locked to base cell masks."""
from __future__ import annotations

import math
import sys
from pathlib import Path

CAT_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(CAT_DIR))

from _craft import (  # noqa: E402
    REPO_ROOT,
    burlap_sack_34,
    cleanup_and_selout,
    enforce_exact_base_mask,
    foliage_blossom_tuft,
    grounded_shadow,
    new_canvas,
    oak_barrel_34,
    oak_trough_34,
    picket_fence_34,
    pumpkin_34,
    slatted_crate_34,
    sunflower_head_34,
    tex_brick,
    tex_cluster,
)

PALETTE = REPO_ROOT / "harness/object-gen-v2/palettes/farm-valley.json"
B01_DIR = CAT_DIR / "fm06_b01" / "pieces"
OUT_DIR = Path(__file__).resolve().parent / "pieces"


def draw_clothesline_variants() -> None:
    base = B01_DIR / "fm-fm06-country-clothesline.png"

    # -v2: Patchwork country quilt, yellow sunhat & banded wooden wash-tub
    c2 = new_canvas(3, 2, PALETTE)
    grounded_shadow(c2, 3, 27, 42, 3)
    c2.box3(3, 24, 9, 3, 2, "wood", tt=5, ft=3, grain=False)
    c2.box3(36, 24, 9, 3, 2, "wood", tt=5, ft=3, grain=False)
    c2.post(6, 5, 26, "wood", w=3, t=4)
    c2.post(39, 5, 26, "wood", w=3, t=4)
    c2.box3(4, 4, 7, 3, 2, "cedar", tt=5, ft=3, grain=False)
    c2.box3(37, 4, 7, 3, 2, "cedar", tt=5, ft=3, grain=False)
    for x in range(10, 38):
        sag = 1 if 16 <= x <= 31 else 0
        c2.P(x, 6 + sag, "straw", 4)
        c2.P(x, 8 + sag, "cha", 6)

    # Wide patchwork country quilt (x=10..27, y=9..23) with 4x4 colored quilt blocks
    quilt_mats = [("pink", 4), ("cream", 5), ("blue", 4), ("yellow", 5), ("green", 4)]
    for dy in range(14):
        py = 9 + dy
        sway = 1 if dy >= 10 else 0
        for dx in range(17):
            px = 10 + dx + sway
            if dy in (0, 13) or dx in (0, 16):
                c2.P(px, py, "red", 4 if dx < 10 else 3)
            else:
                qm, qt = quilt_mats[((dx - 1) // 4 + (dy - 1) // 4 * 2) % len(quilt_mats)]
                seam = ((dx - 1) % 4 == 3) or ((dy - 1) % 4 == 3)
                c2.P(px, py, qm, max(2, qt - 1 if seam else qt))
    c2.VL(11, 7, 3, "cha", 6)
    c2.VL(18, 8, 3, "cha", 6)
    c2.VL(25, 8, 3, "cha", 6)

    # Straw-yellow country sunhat with red ribbon band pegged on right (cx=33, cy=13)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            r = math.hypot(dx, dy)
            if r <= 4.3:
                if r <= 2.1:
                    c2.P(33 + dx, 13 + dy, "yellow", 5 if dx <= 0 else 4)
                elif 1.9 < r <= 2.8:
                    c2.P(33 + dx, 13 + dy, "red", 4)
                else:
                    c2.P(33 + dx, 13 + dy, "straw", 5 if dy <= 0 else 4)
    c2.VL(33, 7, 3, "cha", 6)

    # Banded wooden wash-tub with soapy water & leaning washboard on ground right-center
    oak_barrel_34(c2, 31, 21, 6, 2, 5, stave_mat="wood", hoop_mat="steel", open_fill="water", seed=501)
    c2.HL(29, 21, 4, "white", 6)  # soap suds
    c2.box3(33, 17, 3, 2, 4, "cedar", tt=5, ft=4, grain=False)  # mini washboard

    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="wood")
    c2.save(OUT_DIR / "fm-fm06-country-clothesline-v2.png")

    # -v3: Green cardigan, red-white checkered tablecloth & dual clothespinned towels + laundry bench
    c3 = new_canvas(3, 2, PALETTE)
    grounded_shadow(c3, 3, 27, 42, 3)
    c3.box3(3, 24, 8, 3, 2, "cedar", tt=5, ft=3, grain=False)
    c3.box3(37, 24, 8, 3, 2, "cedar", tt=5, ft=3, grain=False)
    c3.post(6, 5, 26, "cedar", w=3, t=4)
    c3.post(39, 5, 26, "cedar", w=3, t=4)
    c3.box3(4, 4, 7, 3, 2, "wood", tt=5, ft=3, grain=False)
    c3.box3(37, 4, 7, 3, 2, "wood", tt=5, ft=3, grain=False)
    for x in range(10, 38):
        sag = 1 if 17 <= x <= 30 else 0
        c3.P(x, 7 + sag, "cha", 5)

    # Left: Sage-green knitted cardigan with sleeves & wooden buttons (x=10..17, y=8..19)
    for dy in range(11):
        py = 8 + dy
        for px in range(10, 18):
            if dy > 4 and px in (10, 17):
                continue
            if dy <= 2 and px in (13, 14):
                c3.P(px, py, "cream", 5)
            elif px == 13 and dy >= 3:
                c3.P(px, py, "cha", 6 if dy % 2 == 1 else 4)
            else:
                c3.P(px, py, "green" if (px + py) % 3 != 0 else "moss", 4 if px <= 14 else 3)
    c3.VL(11, 6, 3, "cha", 6)
    c3.VL(16, 7, 3, "cha", 6)

    # Center: Red-and-white checkered picnic tablecloth (x=19..29, y=9..23)
    for dy in range(14):
        py = 9 + dy
        for dx in range(11):
            px = 19 + dx
            chk = (dx // 3 + dy // 3) % 2 == 0
            c3.P(px, py, "red" if chk else "white", (4 if dx < 7 else 3) if chk else (6 if dx < 7 else 5))
    c3.VL(20, 7, 3, "cha", 6)
    c3.VL(28, 7, 3, "cha", 6)

    # Right: Dual clothespinned striped hand towels (x=31..34 and x=35..38)
    for tx, stripe_m in ((31, "blue"), (35, "yellow")):
        for dy in range(10):
            py = 8 + dy
            for dx in range(3):
                is_band = dy in (7, 8)
                c3.P(tx + dx, py, stripe_m if is_band else "cream", 4 if is_band else (6 if dx < 2 else 5))
        c3.VL(tx + 1, 6, 3, "cha", 6)

    # Low 3/4 wooden bench under cardigan holding folded linen stack (x=10..18, y=22..28)
    c3.box3(10, 23, 9, 3, 3, "cedar", tt=5, ft=3, grain=False)
    c3.box3(11, 20, 6, 2, 2, "white", tt=6, ft=4, grain=False)

    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="wood")
    c3.save(OUT_DIR / "fm-fm06-country-clothesline-v3.png")


def draw_flowerbox_variants() -> None:
    base = B01_DIR / "fm-fm06-cottage-flowerbox-planter.png"

    # -v2: Terracotta brick planter box filled with lavender-blue hydrangeas & white daisies
    c2 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c2, 3, 27, 26, 3)
    oak_trough_34(
        c2,
        3,
        14,
        26,
        6,
        8,
        wood_mat="brick",
        rim_mat="rooftile",
        fill="soil",
        seed=511,
    )
    c2.F(5, 20, 22, 7, lambda wx, wy, lx, ly: tex_brick(wx, wy, "brick", 4, course=3, blen=6, s=513))

    # Deep emerald hydrangea foliage cushion
    c2.blob(
        [(8.5, 12.0, 5.2), (16.0, 10.0, 5.8), (23.5, 12.0, 5.2)],
        "foliage",
        base=4,
        s=515,
        rim=1,
    )
    # Plump round lavender-blue hydrangea flower domes (navy + blue + coolwhite florets)
    for hx, hy, hr in ((9, 10, 3.6), (16, 8, 4.0), (22, 11, 3.4)):
        for dy in range(-4, 5):
            for dx in range(-4, 5):
                if dx * dx + dy * dy <= hr * hr:
                    floret = (dx + dy) % 3
                    m = "blue" if floret != 0 else ("coolwhite" if dx <= 0 and dy <= 0 else "navy")
                    t = 5 if (dx <= 0 and dy <= 0) else 4
                    c2.P(hx + dx, hy + dy, m, t)

    # Crisp white daisies with yellow centers tucked along front rim
    for dx_d, dy_d in ((13, 13), (19, 13), (6, 14)):
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            c2.P(dx_d + ox, dy_d + oy, "white", 6)
        c2.P(dx_d, dy_d, "yellow", 5)

    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="brick")
    c2.save(OUT_DIR / "fm-fm06-cottage-flowerbox-planter-v2.png")

    # -v3: Half-barrel banded oak planter brimming with crimson roses & golden buttercups
    c3 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c3, 4, 27, 24, 3)
    oak_barrel_34(
        c3,
        16,
        15,
        12,
        4,
        9,
        stave_mat="wood",
        hoop_mat="steel",
        lid_mat="soil",
        seed=521,
    )
    # Lush dark rose bush mound
    c3.blob(
        [(9.5, 11.5, 5.2), (16.0, 9.0, 6.0), (22.5, 11.5, 5.2), (16.0, 13.5, 5.0)],
        "foliage",
        base=4,
        s=523,
        rim=1,
    )
    # Velvety crimson roses (3x3 layered rosebuds)
    for rx, ry in ((9, 10), (15, 7), (21, 9), (13, 13), (19, 13)):
        c3.R(rx - 1, ry - 1, 3, 3, "red", 4)
        c3.P(rx - 1, ry - 1, "pink", 5)
        c3.P(rx, ry, "red", 5)
        c3.P(rx + 1, ry + 1, "maple", 3)
    # Bright golden buttercups
    for bx, by in ((12, 9), (18, 10), (24, 13), (7, 13)):
        c3.R(bx, by, 2, 2, "yellow", 5)
        c3.P(bx + 1, by + 1, "orange", 4)

    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="wood")
    c3.save(OUT_DIR / "fm-fm06-cottage-flowerbox-planter-v3.png")


def draw_harvest_crate_variants() -> None:
    base = B01_DIR / "fm-fm06-harvest-crate-cluster.png"

    # -v2: Double-stacked corn-and-carrot harvest crates beside wicker berry basket
    c2 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c2, 2, 27, 28, 3)

    # Lower crate (carrots peeking out) + upper slightly offset crate brimming with golden corn & husks
    slatted_crate_34(c2, 2, 16, 15, 5, 7, mat="wood", trim="darkwood", fill_a="orange", fill_b="green", seed=531)
    slatted_crate_34(c2, 3, 5, 14, 5, 7, mat="cedar", trim="wood", fill_a="yellow", fill_b="green", seed=533)

    # Right: Round woven wicker berry basket heaped with red/pink berries + arched wicker handle
    oak_barrel_34(
        c2,
        23,
        15,
        6,
        3,
        9,
        stave_mat="cha",
        hoop_mat="straw",
        open_fill="jam",
        seed=535,
    )
    # Arched wicker basket handle above berries
    for dx in range(-5, 6):
        hy = 9 + (dx * dx) // 5
        c2.P(23 + dx, hy, "cha", 6 if dx <= 0 else 4)
        c2.P(23 + dx, hy + 1, "straw", 4)

    # Pair of fresh orange carrots with green leafy tops on ground front-center
    c2.line(14, 26, 18, 27, "orange", 5)
    c2.line(14, 27, 17, 27, "aka", 5)
    c2.P(13, 25, "green", 5)
    c2.P(13, 26, "foliage", 4)

    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="wood")
    c2.save(OUT_DIR / "fm-fm06-harvest-crate-cluster-v2.png")

    # -v3: Pair of plump pumpkins, striped green melon & tied flour sacks on low wooden pallet
    c3 = new_canvas(2, 2, PALETTE)
    grounded_shadow(c3, 2, 27, 28, 3)

    # Low 3/4 slatted wooden farm pallet spanning base
    c3.box3(2, 22, 28, 4, 3, "floorwood", tt=5, ft=3, seed=541)
    for sx in range(5, 28, 5):
        c3.VL(sx, 22, 4, "wood", 3)

    # Back-left & center: pair of tied cream/burlap flour sacks
    burlap_sack_34(c3, 9, 3, 6, 18, mat="cream", cord_mat="red", seed=543)
    burlap_sack_34(c3, 18, 5, 5, 15, mat="straw", cord_mat="cha", seed=545)

    # Front-left: plump striped green farm watermelon
    for dy in range(-4, 5):
        for dx in range(-5, 6):
            if (dx / 5.0) ** 2 + (dy / 4.0) ** 2 <= 1.05:
                stripe = (dx + dy // 2) % 3 == 0
                c3.P(9 + dx, 21 + dy, "foliage" if stripe else "green", 3 if stripe else (5 if dy <= 0 else 4))

    # Front-right: large orange harvest pumpkin + golden buttercup squash beside it
    pumpkin_34(c3, 23, 19, 6, 5, mat="orange", rib_mat="aka", stem_mat="foliage")
    pumpkin_34(c3, 16, 22, 4, 3, mat="yellow", rib_mat="cha", stem_mat="green")

    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="wood")
    c3.save(OUT_DIR / "fm-fm06-harvest-crate-cluster-v3.png")


def draw_picket_fence_variants() -> None:
    base = B01_DIR / "fm-fm06-picket-sunflower-fence.png"

    # -v2: White picket fence intertwined with climbing pink hollyhocks & twin tall sunflowers
    c2 = new_canvas(3, 2, PALETTE)
    grounded_shadow(c2, 3, 27, 42, 3)
    c2.box3(4, 18, 40, 4, 5, "soil", tt=3, ft=2, seed=551)

    c2.blob(
        [(10.0, 14.5, 5.2), (22.0, 13.0, 5.8), (30.0, 14.0, 5.4), (39.0, 14.5, 5.2)],
        "foliage",
        base=4,
        s=553,
        rim=1,
    )

    # Tall blooming pink & crimson hollyhock flower spires on left (x=9, 14) & right (x=36, 40)
    for hx, top_y in ((9, 4), (14, 6), (36, 5), (40, 4)):
        c2.VL(hx, top_y, 16, "green", 4)
        for fy in range(top_y + 1, 17, 4):
            m = "pink" if (hx + fy) % 2 == 0 else "red"
            c2.R(hx - 1, fy, 3, 3, m, 5 if m == "pink" else 4)
            c2.P(hx, fy + 1, "yellow", 5)

    # Twin tall golden sunflowers in center
    c2.VL(22, 7, 13, "green", 4)
    c2.VL(29, 9, 11, "green", 4)
    sunflower_head_34(c2, 22, 6, 5, petal_mat="yellow", disk_mat="wood")
    sunflower_head_34(c2, 29, 9, 4, petal_mat="yellow", disk_mat="wood")

    # Crisp 3/4 white picket fence + climbing hollyhock vine weaving over front left & right rails
    picket_fence_34(c2, 3, 45, 28, 14, picket_mat="white", rail_mat="coolwhite", pitch=5)
    for vx, vy in ((11, 18), (12, 20), (37, 17), (38, 19)):
        c2.R(vx, vy, 2, 2, "green", 4)
        c2.R(vx + 1, vy - 1, 2, 2, "pink", 5)

    cleanup_and_selout(c2)
    enforce_exact_base_mask(c2, base, fill_mat="soil")
    c2.save(OUT_DIR / "fm-fm06-picket-sunflower-fence-v2.png")

    # -v3: Natural cedar rail-and-picket fence with sunflower cluster & perched pastoral bluebird
    c3 = new_canvas(3, 2, PALETTE)
    grounded_shadow(c3, 3, 27, 42, 3)
    c3.box3(4, 18, 40, 4, 5, "soil", tt=3, ft=2, seed=561)

    # Dense sunflower leaf bush concentrated on left-to-center (x=5..33) + low meadow shrub on right
    c3.blob(
        [(10.0, 13.5, 5.5), (19.0, 12.5, 6.0), (27.5, 14.0, 5.2), (37.0, 17.5, 4.2)],
        "foliage",
        base=4,
        s=563,
        rim=1,
    )
    for sx in (10, 19, 27):
        c3.VL(sx, 7, 13, "green", 4)
    sunflower_head_34(c3, 10, 7, 5, petal_mat="yellow", disk_mat="wood")
    sunflower_head_34(c3, 19, 6, 5, petal_mat="yellow", disk_mat="wood")
    sunflower_head_34(c3, 27, 9, 4, petal_mat="yellow", disk_mat="wood")

    # Natural cedar & oak rail-and-picket fence across foreground
    picket_fence_34(c3, 3, 45, 28, 14, picket_mat="cedar", rail_mat="wood", pitch=5)

    # Charming plump pastoral bluebird perched atop right fence post (x=37..45, y=8..14)
    c3.R(39, 9, 4, 3, "blue", 5)       # bright azure head & back
    c3.HL(40, 11, 3, "coolwhite", 5)   # crisp pale wing bar
    c3.R(39, 12, 3, 2, "orange", 5)    # warm robin-orange breast
    c3.HL(43, 10, 3, "blue", 4)        # perched tail feathers extending right
    c3.HL(43, 11, 2, "navy", 3)
    c3.P(38, 10, "yellow", 5)          # beak facing left toward sunflowers
    c3.P(40, 10, "ink", 1)             # crisp dark bird eye

    foliage_blossom_tuft(
        c3,
        [(9.0, 26.5, 2.4), (25.0, 26.5, 2.5), (39.0, 26.5, 2.4)],
        leaf_mat="moss",
        flower_mat="white",
        flower_alt="yellow",
        seed=569,
    )

    cleanup_and_selout(c3)
    enforce_exact_base_mask(c3, base, fill_mat="soil")
    c3.save(OUT_DIR / "fm-fm06-picket-sunflower-fence-v3.png")


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    draw_clothesline_variants()
    draw_flowerbox_variants()
    draw_harvest_crate_variants()
    draw_picket_fence_variants()
    print(f"[fm06_b05] Generated 8 sibling variants -> {OUT_DIR}")


if __name__ == "__main__":
    main()
