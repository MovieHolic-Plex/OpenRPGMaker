"""Trios 7..12 (`bd-life-*`, each with distinct v1, v2, v3 sibling forms & 4-frame animations)."""
from __future__ import annotations

from PIL import Image

from .common import (
    ashlar_box,
    burlap_sack,
    draw_striped_awning,
    new_canvas,
    plank_box,
    selective_outline,
    wooden_barrel,
    wooden_crate,
)


def draw_planter_flowerbox(variant: int = 1, frame: int = 0) -> Image.Image:
    """2x1 (32x16) Carved stone/oak street flowerbox with blossoms & butterfly micro-life (2fps)."""
    cv = new_canvas(2, 1)
    if variant == 1:
        ashlar_box(cv, 2, 5, 28, 4, 5, mat="stone", seed=51)
        bloom_a, bloom_b = "crimson", "copper"
    elif variant == 2:
        plank_box(cv, 2, 5, 28, 4, 5, mat="oak", top_t=5, front_t=3, seed=52)
        cv.VL(5, 9, 5, "iron", 4)
        cv.VL(26, 9, 5, "iron", 3)
        bloom_a, bloom_b = "plum", "petal"
    else:
        ashlar_box(cv, 2, 5, 28, 4, 5, mat="brick", seed=53)
        bloom_a, bloom_b = "royal", "linen"

    # Lush multi-lobe 3/4 foliage mounds spilling over top rim
    clumps = [(7, 5, 4.0), (13, 4, 4.4), (19, 5, 4.2), (25, 5, 3.8)]
    cv.blob(clumps, "foliage", base=4, s=10 + variant, rim=1)
    # 2x2 chunky flower clusters (gentle breeze glint shift on frame 2)
    spots = [(6, 3, bloom_a), (11, 2, bloom_b), (16, 4, bloom_a), (21, 3, bloom_b), (25, 4, bloom_a)]
    for idx, (fx, fy, bmat) in enumerate(spots):
        ox = 1 if (frame == 2 and idx % 2 == 0) else 0
        cv.R(fx + ox, fy, 2, 2, bmat, 5)
        cv.P(fx + ox, fy, bmat, 6)

    # Orbiting / fluttering 2px butterfly above blossoms across 4 frames
    bf_pos = [(9, 1), (14, 0), (20, 1), (15, 1)][frame % 4]
    bx, by = bf_pos
    wing_open = (frame % 2 == 0)
    cv.P(bx, by + 1, "copper", 6)
    if wing_open:
        cv.P(bx - 1, by, "linen", 6)
        cv.P(bx + 1, by, "copper", 5)
    else:
        cv.P(bx, by, "linen", 6)

    cv.foot_shadow(2, 14, 28, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_cargo_crate_cluster(variant: int = 1, frame: int = 0) -> Image.Image:
    """2x2 (32x32) Harbor merchant branded wooden cargo crates & burlap sacks (static trio)."""
    cv = new_canvas(2, 2)
    if variant == 1:
        # Large oak shipping crate back-left + small top-right crate + tied burlap sack front-right
        wooden_crate(cv, 2, 6, 15, 6, 12, mat="oak", brace=True, iron_corners=True, seed=61)
        cv.R(7, 14, 4, 3, "crimson", 4)  # red guild wax brand
        wooden_crate(cv, 17, 4, 12, 5, 9, mat="pine", brace=False, iron_corners=True, seed=62)
        burlap_sack(cv, 22, 22, 5, 5, mat="linen", tie_mat="crimson", seed=63)
        # Coiled hemp rope front-left
        cv.cyl3(9, 23, 4, 2, 3, "straw", top_t=5, seed=64)
    elif variant == 2:
        # Blue-tarpaulin draped merchant chest back-left + twin stepped pine crates right
        plank_box(cv, 2, 8, 14, 6, 11, mat="oak", seed=65)
        # Folded royal-blue waterproof canvas tarp draped over top half
        cv.box3(2, 7, 14, 6, 4, "royal", tt=5, ft=3, seed=66)
        wooden_crate(cv, 16, 11, 14, 6, 11, mat="pine", brace=True, iron_corners=True, seed=67)
        wooden_crate(cv, 18, 3, 10, 4, 7, mat="oak", brace=False, iron_corners=False, seed=68)
        burlap_sack(cv, 9, 23, 4, 4, mat="warmstone", tie_mat="royal", seed=69)
    else:
        # Wide merchant stencil chest back + twin spice sacks front-left + small tea crate front-right
        wooden_crate(cv, 4, 4, 24, 6, 11, mat="oak", brace=True, iron_corners=True, seed=70)
        cv.R(14, 11, 4, 3, "copper", 5)  # brass lock plate
        burlap_sack(cv, 8, 22, 5, 5, mat="linen", tie_mat="plum", seed=71)
        burlap_sack(cv, 15, 23, 4, 4, mat="straw", tie_mat="crimson", seed=72)
        wooden_crate(cv, 20, 16, 10, 5, 8, mat="pine", brace=False, iron_corners=True, seed=73)

    cv.foot_shadow(2, 28, 28, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_oak_barrel_trio(variant: int = 1, frame: int = 0) -> Image.Image:
    """2x2 (32x32) Tavern/brewery iron-hooped oak barrels & wine amphora (static trio)."""
    cv = new_canvas(2, 2)
    if variant == 1:
        wooden_barrel(cv, 9, 8, 6, 3, 12, mat="oak", hoop_mat="iron", seed=81)
        wooden_barrel(cv, 21, 6, 6, 3, 12, mat="pine", hoop_mat="iron", seed=82)
        wooden_barrel(cv, 14, 15, 5, 3, 10, mat="oak", hoop_mat="copper", seed=83)
        # Glazed terracotta-plum wine jar front-right
        cv.cyl3(24, 20, 4, 2, 6, "plum", top_t=5, seed=84)
        cv.R(23, 17, 3, 2, "crimson", 5)  # wax cork seal
    elif variant == 2:
        # Large upright brewer's tun right + horizontal tapped ale cask on chocks left
        wooden_barrel(cv, 22, 8, 7, 3, 14, mat="oak", hoop_mat="iron", seed=85)
        # Horizontal barrel on wooden cradle (x=2..15, y=12..25)
        plank_box(cv, 3, 21, 12, 2, 4, mat="pine", seed=86)
        cv.box3(2, 12, 13, 5, 7, "oak", tt=5, ft=3, seed=87)
        cv.VL(5, 12, 12, "iron", 4)
        cv.VL(12, 12, 12, "iron", 3)
        cv.R(8, 18, 2, 3, "copper", 6)  # brass tap spigot
        # Small ale mug on top of upright barrel
        cv.R(20, 5, 3, 4, "pine", 5)
        cv.HL(20, 4, 3, "linen", 6)
    else:
        # Three staggered vintage casks + straw-wrapped wine demijohn
        wooden_barrel(cv, 8, 7, 5, 3, 11, mat="pine", hoop_mat="iron", seed=88)
        wooden_barrel(cv, 19, 5, 6, 3, 12, mat="oak", hoop_mat="iron", seed=89)
        wooden_barrel(cv, 11, 16, 6, 3, 10, mat="oak", hoop_mat="iron", seed=90)
        cv.P(11, 16, "crimson", 4)  # red bung plug
        cv.cyl3(24, 18, 4, 2, 7, "straw", top_t=5, seed=91)
        cv.R(23, 15, 3, 3, "water", 4)  # glass bottle neck

    cv.foot_shadow(2, 28, 28, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_stall_market_produce(variant: int = 1, frame: int = 0) -> Image.Image:
    """3x2 (48x32) Striped-awning produce & bakery display stall counter (3fps)."""
    cv = new_canvas(3, 2)
    mat_a = "crimson" if variant == 1 else ("foliage" if variant == 2 else "copper")
    mat_b = "linen"

    # Corner support poles
    cv.post(4, 5, 27, "oak", w=2, t=4)
    cv.post(42, 5, 27, "oak", w=2, t=4)
    # 3/4 counter table body spanning all 3 columns
    plank_box(cv, 3, 15, 42, 6, 8, mat="oak" if variant != 2 else "pine", top_t=5, front_t=3, seed=100 + variant)

    # Display goods in baskets/trays on lit counter top (y=13..19)
    if variant == 1:
        # Red apples, green cabbages, golden bread loaves + front wicker basket
        for bx, gmat in ((7, "crimson"), (19, "foliage"), (31, "straw")):
            plank_box(cv, bx, 13, 9, 4, 3, mat="pine", top_t=4, front_t=2, seed=bx)
            cv.R(bx + 1, 12, 7, 3, gmat, 5)
            cv.HL(bx + 2, 12, 5, gmat, 6)
        burlap_sack(cv, 11, 25, 4, 4, mat="linen", tie_mat="crimson", seed=104)
    elif variant == 2:
        # Orange pumpkins/citrus, plum berries, leafy greens + wooden crate under counter
        for bx, gmat in ((7, "fire"), (19, "plum"), (31, "foliage")):
            plank_box(cv, bx, 13, 9, 4, 3, mat="oak", top_t=4, front_t=2, seed=bx + 3)
            cv.R(bx + 1, 12, 7, 3, gmat, 4)
            cv.HL(bx + 2, 12, 4, gmat, 5)
        wooden_crate(cv, 30, 21, 9, 3, 6, mat="pine", brace=False, iron_corners=False, seed=105)
    else:
        # Bakery stall: golden loaves, braided pretzels, honey jars & flour sack
        for bx, gmat in ((7, "straw"), (18, "copper"), (30, "linen")):
            plank_box(cv, bx, 13, 10, 4, 3, mat="oak", top_t=4, front_t=2, seed=bx + 7)
            cv.R(bx + 1, 12, 8, 3, gmat, 5)
            cv.HL(bx + 2, 11, 5, gmat, 6)
        burlap_sack(cv, 24, 25, 4, 4, mat="linen", tie_mat="copper", seed=106)

    # Pitched striped cloth sunshade + 4-frame breezy valance fringe in top row (y=2..10)
    draw_striped_awning(cv, 2, 2, 44, 6, 3, frame, mat_a=mat_a, mat_b=mat_b, stripe_w=4)
    cv.foot_shadow(3, 29, 42, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_stall_harbor_fish(variant: int = 1, frame: int = 0) -> Image.Image:
    """3x2 (48x32) Harbor fishmonger ice trough & salt-barrel counter with awning & ice glint (3fps)."""
    cv = new_canvas(3, 2)
    mat_a = "royal" if variant != 2 else "water"
    cv.post(4, 5, 27, "oak", w=2, t=4)
    cv.post(42, 5, 27, "oak", w=2, t=4)

    # Stone/timber wet fish slab counter
    if variant == 3:
        ashlar_box(cv, 3, 15, 32, 6, 8, mat="stone", seed=113)
    else:
        plank_box(cv, 3, 15, 32, 6, 8, mat="oak", top_t=4, front_t=3, seed=110 + variant)

    # Crushed-ice bed on counter top with animated sparkling ice glints
    cv.R(5, 14, 28, 5, "water", 5)
    for gx in range(6, 32, 3):
        glint = ((gx + frame * 2) % 4 == 0)
        cv.P(gx, 15 + (gx % 3), "water", 6 if glint else 4)

    # Fresh silver-blue mackerel / red snapper / shellfish laid diagonally on ice
    fish_cols = [("royal", 4), ("royal", 3), ("crimson", 4)] if variant == 2 else [("royal", 4), ("iron", 5), ("royal", 3)]
    for idx, (fmat, ft) in enumerate(fish_cols):
        fx = 7 + idx * 8
        cv.HL(fx, 15, 5, fmat, ft)
        cv.HL(fx + 1, 16, 4, "linen", 6)
        cv.P(fx + 5, 15, fmat, max(2, ft - 1))  # tail fin

    # Right side salt barrel / crab basket occupying column 2 cleanly
    if variant == 1:
        wooden_barrel(cv, 39, 17, 5, 2, 9, mat="oak", hoop_mat="iron", seed=115)
        cv.R(36, 16, 6, 2, "linen", 6)  # white coarse sea salt mound
    elif variant == 2:
        plank_box(cv, 35, 18, 10, 4, 7, mat="straw", top_t=5, front_t=3, seed=116)
        cv.R(37, 17, 6, 2, "crimson", 5)  # crabs in wicker basket
    else:
        wooden_crate(cv, 35, 17, 10, 4, 8, mat="pine", brace=False, iron_corners=True, seed=117)
        cv.R(37, 16, 6, 2, "water", 6)

    draw_striped_awning(cv, 2, 2, 44, 6, 3, frame, mat_a=mat_a, mat_b="linen", stripe_w=4)
    cv.foot_shadow(3, 29, 42, h=2)
    selective_outline(cv)
    return cv.to_image()


def draw_fence_garden_post(variant: int = 1, frame: int = 0) -> Image.Image:
    """2x1 (32x16) Flowering vine-wrapped village timber rail & stone boundary post (static trio)."""
    cv = new_canvas(2, 1)
    if variant == 1:
        # Left carved limestone cap-pillar + double oak mortised rails + pink climbing rose vine
        ashlar_box(cv, 2, 2, 8, 4, 9, mat="stone", seed=121)
        cv.tube(10, 29, 5, "oak", t=4, th=2)
        cv.tube(10, 29, 10, "oak", t=4, th=2)
        cv.post(27, 3, 14, "oak", w=3, t=4)
        cv.blob([(9, 7, 3.2), (14, 6, 3.0), (19, 9, 2.8)], "foliage", base=4, s=121, rim=1)
        for fx, fy in ((9, 5), (14, 5), (18, 8)):
            cv.R(fx, fy, 2, 2, "petal", 5)
    elif variant == 2:
        # Low cobble stone curb + twin oak finial posts + golden flowering creeper
        ashlar_box(cv, 2, 9, 28, 3, 3, mat="warmstone", seed=122)
        cv.post(4, 2, 12, "oak", w=4, t=4)
        cv.post(24, 2, 12, "oak", w=4, t=4)
        cv.tube(8, 24, 5, "pine", t=4, th=2)
        cv.blob([(12, 7, 3.3), (17, 6, 3.5), (21, 8, 2.8)], "foliage", base=4, s=122, rim=1)
        for fx, fy in ((11, 5), (16, 4), (20, 7)):
            cv.R(fx, fy, 2, 2, "copper", 6)
    else:
        # Woven wattle-and-rail garden fence + right stone bollard + lavender-plum blooms
        plank_box(cv, 2, 5, 20, 3, 7, mat="pine", top_t=5, front_t=3, pitch=2, seed=123)
        ashlar_box(cv, 22, 2, 8, 4, 10, mat="stone", seed=124)
        cv.blob([(7, 6, 3.0), (13, 8, 3.2), (21, 6, 3.2)], "foliage", base=4, s=125, rim=1)
        for fx, fy in ((6, 5), (13, 7), (20, 4)):
            cv.R(fx, fy, 2, 2, "plum", 5)

    cv.foot_shadow(2, 14, 28, h=2)
    selective_outline(cv)
    return cv.to_image()
