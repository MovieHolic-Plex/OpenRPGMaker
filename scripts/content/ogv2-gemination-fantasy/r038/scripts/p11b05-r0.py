import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
    "ink": ["#1a1226", "#2b203f", "#3d2f52"],
    "concrete": ["#3a3452", "#544c68", "#706a80", "#908a94", "#b0aaa6", "#cdc8ba", "#e6e2d0"],
    "pavement": ["#2a2640", "#403a56", "#5a546c", "#767084", "#948e98", "#b2aca8", "#cec8bc"],
    "asphalt": ["#1c1a2c", "#2a2838", "#3a3848", "#4c4a5a", "#615f6e", "#787684"],
    "steel": ["#1c1c2c", "#30303f", "#484a58", "#646874", "#848a92", "#a8aeb0", "#cdd2d0"],
    "tile": ["#1e2440", "#2c3858", "#3e5070", "#546a88", "#7088a0", "#92a8b8", "#b8c8d0"],
    "glass": ["#0e1630", "#162a4a", "#224868", "#346a86", "#5490a8", "#86b8c8", "#c4e0e4"],
    "white": ["#6e6a84", "#9490a4", "#b4b0be", "#d0ccd4", "#e4e0e2", "#f2eeea", "#fcfaf4"],
    "coolwhite": ["#5c6480", "#8088a0", "#a4acbe", "#c4cad6", "#dde2e8", "#eef2f2"],
    "cream": ["#5e4f5c", "#857466", "#ab9a78", "#cdbd92", "#e4d6a8", "#f2e8c4", "#faf3dc"],
    "kinari": ["#6e5a6a", "#94808a", "#b8a49e", "#d6c4b4", "#ecd6c6", "#f6ead8"],
    "stone": ["#2b203f", "#4a3a52", "#6d6363", "#928484", "#aa9a94", "#c4b8ac", "#dcd4c4"],
    "flagstone": ["#2a2a30", "#44443e", "#605f52", "#7e7c68", "#9c9a82", "#bab8a0"],
    "wood": ["#1e1420", "#33202a", "#4a2e2c", "#633f2e", "#7e5536", "#9b6f44", "#b88c5c"],
    "cedar": ["#3b2634", "#5a3b38", "#7a543e", "#9a7048", "#b88e5c", "#d2ac78", "#e6c898"],
    "darkwood": ["#140c14", "#22141c", "#331e22", "#462a28", "#5c3a30", "#744e3c"],
    "floorwood": ["#3c1e24", "#5c3020", "#804818", "#a4662c", "#c48a48", "#dcb070"],
    "rooftile": ["#2b203f", "#562945", "#7a3440", "#a04a38", "#c67832", "#e0a04c", "#ecdb95"],
    "brick": ["#2e1830", "#4a2236", "#6b2c2b", "#893437", "#a8503e", "#c47452", "#dc9c74"],
    "soil": ["#2a1a24", "#44282a", "#604034", "#7e5c44", "#9c7a5a", "#b89a78"],
    "straw": ["#3c3020", "#5f5230", "#857644", "#aa9c5c", "#cabe7c", "#e4dca4"],
    "foliage": ["#0e2024", "#163428", "#204c2c", "#2f6a36", "#4b8c3c", "#73b83e", "#a4d468"],
    "moss": ["#232a1c", "#3a4526", "#566432", "#768644", "#98a85e", "#bcc884"],
    "red": ["#3a1030", "#641a30", "#8e2a30", "#b84434", "#d86a44", "#ee9a6a"],
    "orange": ["#4a2028", "#783420", "#a85420", "#d07a2c", "#e8a448", "#f6cc7c"],
    "yellow": ["#4a3020", "#7a5420", "#aa8024", "#d4ac38", "#ecd060", "#f8eca0"],
    "green": ["#0e2a2c", "#164838", "#247048", "#3c9858", "#68bc74", "#a0dca0"],
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e0"],
    "navy": ["#0e1030", "#181c4c", "#262e6c", "#3a468c", "#5a68a8", "#8690c4"],
    "teal": ["#0c2a34", "#144a50", "#20706c", "#3c9888", "#6cbca0", "#a4dcc0"],
    "pink": ["#3c1c38", "#6a3050", "#984c6a", "#c47088", "#e09aa8", "#f4c8cc"],
    "maple": ["#2c1024", "#4c1428", "#701c2c", "#942c30", "#b44c3c", "#d07850"],
    "lawn": ["#163428", "#2f6a36", "#3d7b39", "#4b8c3c", "#5c9c3d", "#73b83e"],
    "earth": ["#604034", "#7e5c44", "#8d6b4f", "#9c7a5a", "#a98866", "#b89a78"],
    "tarmac": ["#2a2838", "#3a3848", "#434151", "#4c4a5a", "#565464", "#615f6e"],
    "lane": ["#6f6a7c", "#7c7786", "#85808d", "#8d8894", "#969199", "#a09ba1"],
    "kawara": ["#1b1a33", "#2a2c4a", "#3b4263", "#51597c", "#6a7592", "#8a94a8", "#adb3ba", "#d2d2cc"],
    "ibushi": ["#1f1c2e", "#302e42", "#464558", "#5f5f70", "#7c7d88", "#9c9ca0", "#bdbcb6", "#dcd9cc"],
    "kuro": ["#14121f", "#201e30", "#2f2e42", "#414257", "#575a6c", "#727685", "#949aa2", "#b9bdbc"],
    "cha": ["#24142a", "#3d1f30", "#5a2e33", "#77423a", "#95593f", "#b47a4c", "#d0a068", "#e8c890"],
    "midori": ["#12222c", "#1c3638", "#2a4e48", "#3d6a5a", "#588868", "#7ea67e", "#a8c49a", "#d0dcb8"],
    "aka": ["#2b1430", "#4a1c34", "#6e2a36", "#8e3c38", "#ac5640", "#c87850", "#e0a070", "#f0cc9c"],
}


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(hx) for hx in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGB = {(rgba[0], rgba[1], rgba[2]) for shades in C.values() for rgba in shades}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def skiff_gunwale_y(dx, y_prow, hull_len):
    if dx <= 0:
        return y_prow
    if dx <= 2:
        return y_prow + 1
    if dx <= 5:
        return y_prow + 2
    if dx <= hull_len - 5:
        return y_prow + 3
    return y_prow + 2


def skiff_keel_y(dx, y_prow, hull_len):
    if dx <= 0:
        return y_prow - 1
    if dx == 1:
        return y_prow - 3
    if dx == 2:
        return y_prow - 4
    if dx <= 4:
        return y_prow - 5
    if dx <= hull_len - 7:
        return y_prow - 6
    return y_prow - 5


def skiff_far_top_y(dx, yk, hull_len):
    if dx <= 3:
        return yk
    if dx <= 5:
        return yk - 1
    if dx <= 9:
        return yk - 2
    if dx <= hull_len - 7:
        return yk - 3
    if dx <= hull_len - 2:
        return yk - 2
    return yk - 1


def draw_overturned_skiff(img, x_bow, y_prow, hull_len, ramp):
    wood = C["wood"]
    cedar = C["cedar"]

    for dx in range(0, hull_len + 1):
        x = x_bow + dx
        yg = skiff_gunwale_y(dx, y_prow, hull_len)
        yk = skiff_keel_y(dx, y_prow, hull_len)
        yf = skiff_far_top_y(dx, yk, hull_len)

        # Far-side upturned hull plane (visible in 3/4 top-down view above the central keel)
        if yf < yk:
            px(img, x, yf, ramp[0])
            for y in range(yf + 1, yk):
                if y == yf + 1:
                    px(img, x, y, ramp[5] if dx < hull_len - 8 else ramp[4])
                else:
                    # Longitudinal far-side plank step
                    px(img, x, y, ramp[3] if dx > 12 else ramp[4])

        # Bow stempost (sharp overturned wooden prow sweeping up into forefoot keel)
        if dx == 0:
            px(img, x, y_prow - 1, wood[0])
            px(img, x, y_prow, wood[0])
            continue
        elif dx == 1:
            px(img, x, yk, wood[0])
            for y in range(yk + 1, yg):
                px(img, x, y, cedar[5] if y <= yk + 2 else cedar[3])
            px(img, x, yg, wood[0])
            continue
        elif dx == 2:
            px(img, x, yk, wood[0])
            px(img, x, yk + 1, cedar[5])
            px(img, x, yk + 2, cedar[4])
            for y in range(yk + 3, yg - 1):
                px(img, x, y, ramp[3] if y == yk + 3 else ramp[1])
            px(img, x, yg - 1, cedar[4])
            px(img, x, yg, wood[0])
            continue

        # Central raised wooden keel spine
        if dx == 3 and yf == yk:
            px(img, x, yk - 1, wood[0])
        keel_top_col = cedar[6] if dx < 14 else (cedar[5] if dx < hull_len - 8 else cedar[4])
        keel_side_col = wood[3] if dx < hull_len - 8 else wood[2]
        px(img, x, yk, keel_top_col)
        px(img, x, yk + 1, keel_side_col)

        # Stern wooden skeg fin rising near transom
        if hull_len - 5 <= dx <= hull_len - 1:
            skeg_h = 2 if dx >= hull_len - 3 else 1
            px(img, x, yk - skeg_h, wood[0])
            for sy in range(yk - skeg_h + 1, yk):
                px(img, x, sy, cedar[4] if dx < hull_len - 2 else wood[4])

        # Near-side clinker (lapstrake) wooden planks with continuous fore-to-aft plank seams
        p_top = yk + 2
        p_bot = yg - 2
        stern_shade = 1 if dx > hull_len - 6 else 0
        for y in range(p_top, p_bot + 1):
            ry = y - p_top
            if ry == 0:
                col = ramp[max(2, 4 - stern_shade)]
            elif ry == 1:
                col = ramp[1]  # Upper clinker lap seam
            elif ry == 2:
                col = ramp[max(2, 3 - stern_shade)]
            elif ry == 3:
                col = ramp[0]  # Lower clinker lap seam
            elif ry == 4:
                col = ramp[max(1, 2 - stern_shade)]
            else:
                col = ramp[1] if stern_shade == 0 else ramp[0]
            px(img, x, y, col)

        # Wooden gunwale rubrail + dark wood bottom outline
        if dx % 5 == 0:
            rail_col = wood[3]
        elif dx < 15:
            rail_col = cedar[4]
        elif dx < hull_len - 7:
            rail_col = cedar[3]
        else:
            rail_col = wood[4]
        px(img, x, yg - 1, rail_col)
        px(img, x, yg, wood[0])

    # Angled 3/4 wooden stern transom (inverted-V / trapezoid end board)
    xs = x_bow + hull_len
    ys_top = y_prow - 5
    ys_bot = y_prow + 2

    # Column xs: left frame bevel of transom
    px(img, xs, ys_top - 1, wood[0])
    px(img, xs, ys_top, cedar[4])
    for y in range(ys_top + 1, ys_bot):
        px(img, xs, y, cedar[2] if y != ys_top + 3 else wood[1])
    px(img, xs, ys_bot, wood[0])

    # Column xs + 1: transom peak with keel end block & horizontal plank seam
    px(img, xs + 1, ys_top - 1, wood[0])
    px(img, xs + 1, ys_top, cedar[4])
    px(img, xs + 1, ys_top + 1, wood[3])
    px(img, xs + 1, ys_top + 2, wood[3])
    px(img, xs + 1, ys_top + 3, wood[1])  # Transom plank seam
    px(img, xs + 1, ys_top + 4, wood[2])
    px(img, xs + 1, ys_top + 5, wood[2])
    px(img, xs + 1, ys_bot - 1, wood[3])
    px(img, xs + 1, ys_bot, wood[0])

    # Column xs + 2: right shaded half of transom
    px(img, xs + 2, ys_top, wood[0])
    px(img, xs + 2, ys_top + 1, wood[2])
    px(img, xs + 2, ys_top + 2, wood[2])
    px(img, xs + 2, ys_top + 3, wood[1])  # Transom plank seam
    px(img, xs + 2, ys_top + 4, wood[2])
    px(img, xs + 2, ys_top + 5, wood[1])
    px(img, xs + 2, ys_bot - 1, wood[0])

    # Column xs + 3: far-right transom chine outline
    for y in range(ys_top + 1, ys_bot - 1):
        px(img, xs + 3, y, wood[0])


def cast_under_gunwale_shadow(img, x_bow_upper, y_prow_upper, len_upper, x_start, x_end, shadow_col):
    for x in range(x_start, x_end + 1):
        dx = x - x_bow_upper
        if 0 <= dx <= len_upper:
            yg = skiff_gunwale_y(dx, y_prow_upper, len_upper)
            px(img, x, yg + 1, shadow_col)


def draw_nested_harbor_skiffs():
    random.seed(101)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    cream = C["cream"]
    straw = C["straw"]
    soil = C["soil"]
    wood = C["wood"]
    cedar = C["cedar"]
    steel = C["steel"]

    # 1. Harbor sand mound base (x = 1..46, y = 21..30)
    for x in range(1, 47):
        if x == 1:
            yt, yb = 26, 27
        elif x == 2:
            yt, yb = 24, 28
        elif x <= 4:
            yt, yb = 23, 29
        elif x <= 7:
            yt, yb = 22, 29
        elif x <= 23:
            yt, yb = 22, 30
        elif x <= 26:
            yt, yb = 22, 29
        elif x <= 39:
            yt, yb = 22, 30
        elif x <= 42:
            yt, yb = 21, 29
        elif x <= 44:
            yt, yb = 22, 28
        elif x == 45:
            yt, yb = 24, 28
        else:
            yt, yb = 25, 27

        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 1 or x == 46:
                px(img, x, y, cream[0])
            else:
                # Top-left sunlit dry sand grading to shaded damp sand on bottom-right
                if x < 14 and y <= 27:
                    col = cream[5]
                elif x < 28 and y <= 28:
                    col = cream[4]
                elif x < 38 and y <= 28:
                    col = cream[3]
                elif x < 43:
                    col = cream[2]
                else:
                    col = cream[1]
                px(img, x, y, col)

    # Subtle dry sand wind ripples & warm grain speckles
    hline(img, 5, 11, 28, cream[3])
    hline(img, 18, 25, 28, cream[3])
    hline(img, 27, 34, 29, cream[2])
    px(img, 4, 26, straw[4])
    px(img, 9, 27, cream[6])
    px(img, 21, 29, cream[2])
    px(img, 37, 28, cream[1])
    px(img, 43, 25, cream[3])

    # Contact shadow of bottom skiff pressed into the sand
    for x in range(3, 42):
        dx = min(max(x - 3, 0), 34)
        yg1 = skiff_gunwale_y(dx, 23, 34)
        px(img, x, yg1 + 1, soil[0])
        if 6 <= x <= 40 and yg1 + 2 <= 29:
            px(img, x, yg1 + 2, soil[1] if x > 22 else cream[1])

    # Two weathered wooden beach skids peeking out from beneath bottom skiff on the sand
    for sx in (13, 29):
        hline(img, sx, sx + 3, 27, wood[4])
        hline(img, sx, sx + 3, 28, wood[2])
        hline(img, sx, sx + 3, 29, wood[0])
        px(img, sx - 1, 28, wood[0])
        px(img, sx + 4, 28, soil[0])
        px(img, sx + 4, 29, soil[0])
        px(img, sx + 1, 27, cedar[4])

    # 2. Bottom Skiff (Boat 1: deep navy-blue painted clinker wood)
    draw_overturned_skiff(img, x_bow=3, y_prow=23, hull_len=34, ramp=C["navy"])

    # Short hemp mooring rope trailing from bottom skiff's bow onto the sand
    px(img, 3, 24, straw[1])
    px(img, 2, 25, straw[3])
    px(img, 3, 25, straw[0])
    px(img, 2, 26, straw[0])
    px(img, 3, 26, straw[4])
    px(img, 4, 27, straw[2])
    px(img, 5, 27, straw[0])

    # 3. Middle Skiff (Boat 2: weathered slate-blue painted clinker wood, staggered up-right)
    draw_overturned_skiff(img, x_bow=7, y_prow=17, hull_len=32, ramp=C["tile"][:6])
    cast_under_gunwale_shadow(img, 7, 17, 32, 8, 37, C["navy"][0])
    px(img, 38, 20, wood[0])
    px(img, 39, 20, wood[0])

    # 4. Top Skiff (Boat 3: bright harbor-blue painted clinker wood, staggered up-right)
    draw_overturned_skiff(img, x_bow=11, y_prow=11, hull_len=31, ramp=C["blue"])
    cast_under_gunwale_shadow(img, 11, 11, 31, 12, 39, C["tile"][0])
    px(img, 40, 14, wood[0])
    px(img, 41, 14, wood[0])

    # Small iron mooring ring at top skiff's bow stem
    px(img, 11, 9, steel[1])
    px(img, 10, 10, steel[4])
    px(img, 11, 10, steel[1])

    # Sand grains lapping slightly against bottom skiff's prow
    px(img, 6, 26, cream[4])
    px(img, 7, 27, cream[3])

    return img


def draw_harbor_seal_statue():
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    stone = C["stone"]
    pave = C["pavement"]
    mid = C["midori"]
    cha = C["cha"]
    yel = C["yellow"]

    # 1. Opaque ground contact shadow under granite plinth
    hline(img, 5, 28, 30, pave[0])
    px(img, 4, 30, pave[1])
    px(img, 28, 29, pave[0])
    px(img, 29, 29, pave[1])

    # 2. Square Granite Plinth in strict 3/4 top-down view (y = 17..29, x = 3..28)
    # Top plane (y = 17..20, ~35% of plinth height)
    hline(img, 5, 26, 17, stone[0])
    for y in range(18, 21):
        x_l = 5 if y == 18 else 4
        x_r = 26 if y == 18 else 27
        px(img, x_l, y, stone[0])
        px(img, x_r, y, stone[0])
        for x in range(x_l + 1, x_r):
            if x < 15:
                col = stone[6]
            elif x < 23:
                col = stone[5]
            else:
                col = stone[4]
            px(img, x, y, col)

    # Subtle granite speckles on exposed top plane corners
    px(img, 6, 19, stone[5])
    px(img, 25, 19, stone[3])

    # Cast shadow of the seal's body across plinth top plane
    hline(img, 10, 25, 19, stone[2])
    hline(img, 10, 26, 20, stone[2])
    hline(img, 18, 25, 20, stone[1])
    # Keep gap between front flippers sunlit on the front edge of top plane
    hline(img, 10, 12, 20, stone[6])

    # Projecting upper granite cornice rim (y = 21..22, x = 3..28)
    px(img, 3, 21, stone[0])
    px(img, 28, 21, stone[0])
    for x in range(4, 28):
        col = stone[6] if x < 14 else (stone[5] if x < 23 else stone[4])
        px(img, x, 21, col)

    px(img, 3, 22, stone[0])
    px(img, 28, 22, stone[0])
    for x in range(4, 28):
        col = stone[4] if x < 14 else (stone[3] if x < 23 else stone[2])
        px(img, x, 22, col)

    # Undercut shadow groove below cornice (y = 23, x = 4..27)
    px(img, 4, 23, stone[0])
    px(img, 27, 23, stone[0])
    hline(img, 5, 15, 23, stone[2])
    hline(img, 16, 26, 23, stone[1])

    # Main granite plinth front shaft (y = 24..27, x = 4..27)
    for y in range(24, 28):
        px(img, 4, y, stone[0])
        px(img, 27, y, stone[0])
        px(img, 5, y, stone[4])
        for x in range(6, 26):
            if x < 15:
                col = stone[3]
            elif x < 23:
                col = stone[2]
            else:
                col = stone[1]
            px(img, x, y, col)
        px(img, 26, y, stone[1])

    # Granite texture flecks + recessed architectural panel & small bronze plaque on shaft
    px(img, 7, 25, stone[4])
    px(img, 11, 26, stone[2])
    px(img, 16, 24, stone[3])
    hline(img, 8, 23, 25, stone[1])
    hline(img, 8, 23, 27, stone[4])
    px(img, 8, 26, stone[1])
    px(img, 23, 26, stone[3])
    # Small weathered bronze plaque on right half of panel
    hline(img, 19, 22, 25, cha[2])
    px(img, 19, 26, cha[5])
    px(img, 20, 26, cha[4])
    px(img, 21, 26, cha[3])
    px(img, 22, 26, cha[1])

    # Stepped granite base molding (y = 28..29, x = 3..28)
    px(img, 3, 28, stone[0])
    px(img, 28, 28, stone[0])
    for x in range(4, 28):
        col = stone[5] if x < 14 else (stone[4] if x < 23 else stone[2])
        px(img, x, 28, col)
    hline(img, 3, 28, 29, stone[0])

    # 3. Patina Green-Bronze Seal Statue (midori ramp)
    # Far/left broad front flipper planted forward onto and draping over the left granite rim
    far_flipper = {
        19: (7, [mid[0], mid[4], mid[3]]),
        20: (6, [mid[0], mid[5], mid[4], mid[2]]),
        21: (5, [mid[0], mid[6], mid[5], mid[3], mid[0]]),
        22: (5, [mid[0], mid[5], mid[3], mid[2], mid[0]]),
        23: (5, [mid[0], mid[0], mid[0], mid[0]]),
    }
    for y, (xs, cols) in far_flipper.items():
        for i, c in enumerate(cols):
            px(img, xs + i, y, c)
    # Flipper shadow on plinth cornice/shaft
    hline(img, 6, 9, 24, stone[1])
    px(img, 9, 23, stone[1])

    # Smooth rounded seal torso lying horizontally, arched neck, raised head & upturned muzzle
    body_rows = {
        6: (8, [mid[0], mid[6], mid[0]]),
        7: (8, [mid[0], mid[6], mid[5], mid[3], mid[0]]),
        8: (8, [mid[0], mid[4], mid[6], mid[7], mid[0], mid[4], mid[0]]),  # mid[0] at x=12 is sculpted eye
        9: (9, [mid[0], mid[5], mid[6], mid[5], mid[4], mid[2], mid[0]]),
        10: (9, [mid[0], mid[6], mid[5], mid[4], mid[3], mid[1], mid[0]]),
        11: (9, [mid[0], mid[6], mid[6], mid[4], mid[3], mid[2], mid[0]]),
        12: (8, [mid[0], mid[5], mid[7], mid[6], mid[4], mid[3], mid[2], mid[1], mid[0]]),
        13: (8, [mid[0], mid[5], mid[7], mid[6], mid[5], mid[4], mid[3], mid[4], mid[5], mid[3], mid[0]]),
        14: (8, [mid[0], mid[5], mid[6], mid[5], mid[4], mid[4], mid[5], mid[6], mid[7], mid[7], mid[6], mid[5], mid[3], mid[1], mid[0]]),
        15: (8, [mid[0], mid[5], mid[6], mid[5], mid[4], mid[3], mid[4], mid[5], mid[6], mid[6], mid[5], mid[4], mid[4], mid[3], mid[2], mid[0]]),
        16: (8, [mid[0], mid[4], mid[5], mid[4], mid[3], mid[3], mid[4], mid[4], mid[5], mid[4], mid[4], mid[3], mid[3], mid[2], mid[2], mid[1], mid[0]]),
        17: (8, [mid[0], mid[4], mid[4], mid[3], mid[2], mid[3], mid[3], mid[3], mid[4], mid[3], mid[3], mid[3], mid[2], mid[2], mid[1], mid[1], mid[0]]),
        18: (8, [mid[0], mid[3], mid[3], mid[2], mid[2], mid[2], mid[2], mid[2], mid[2], mid[2], mid[2], mid[2], mid[1], mid[1], mid[1], mid[1], mid[0]]),
        19: (9, [mid[0], mid[2], mid[1], mid[1], mid[1], mid[1], mid[1], mid[1], mid[1], mid[1], mid[1], mid[1], mid[1], mid[1], mid[0]]),
        20: (10, [mid[0]] * 13),
    }
    for y, (xs, cols) in body_rows.items():
        for i, c in enumerate(cols):
            px(img, xs + i, y, c)

    # Fanned split hind / tail flippers resting on right end of plinth top (x = 23..27, y = 16..20)
    tail_rows = {
        16: (24, [mid[0], mid[4], mid[0]]),
        17: (23, [mid[2], mid[5], mid[4], mid[2], mid[0]]),
        18: (23, [mid[2], mid[3], mid[0]]),  # Forked V-notch at x = 26..27
        19: (23, [mid[1], mid[4], mid[3], mid[2], mid[0]]),
        20: (23, [mid[0], mid[0], mid[0], mid[0], mid[0]]),
    }
    for y, (xs, cols) in tail_rows.items():
        for i, c in enumerate(cols):
            px(img, xs + i, y, c)

    # Near/right broad front flipper sculpted from shoulder & gripping over front plinth rim
    near_flipper = {
        17: (13, [mid[5], mid[6], mid[4], mid[1]]),
        18: (13, [mid[2], mid[6], mid[5], mid[1]]),
        19: (13, [mid[0], mid[6], mid[5], mid[3], mid[0]]),
        20: (13, [mid[0], mid[7], mid[6], mid[4], mid[2], mid[0]]),
        21: (13, [mid[0], mid[6], mid[5], mid[3], mid[4], mid[0]]),
        22: (13, [mid[0], mid[5], mid[3], mid[2], mid[2], mid[0]]),
        23: (13, [mid[0], mid[2], mid[1], mid[1], mid[0]]),
        24: (14, [mid[0], mid[0], mid[0]]),
    }
    for y, (xs, cols) in near_flipper.items():
        for i, c in enumerate(cols):
            px(img, xs + i, y, c)
    # Cast shadow of near overhanging flipper onto granite front face
    px(img, 18, 23, stone[0])
    hline(img, 17, 18, 24, stone[1])
    hline(img, 14, 17, 25, stone[1])

    # 4. Polished Golden-Bronze Ball balanced on the tip of the seal's upturned nose (x = 7..11, y = 1..5)
    ball_rows = {
        1: (8, [cha[0], cha[2], cha[0]]),
        2: (7, [cha[0], yel[5], yel[4], cha[5], cha[0]]),
        3: (7, [cha[0], yel[4], cha[5], cha[3], cha[0]]),
        4: (7, [cha[0], cha[4], cha[3], cha[2], cha[0]]),
        5: (8, [cha[0], cha[1], cha[0]]),
    }
    for y, (xs, cols) in ball_rows.items():
        for i, c in enumerate(cols):
            px(img, xs + i, y, c)

    return img


def validate_sprite(img, name, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: RGB {(r, g, b)} at ({x}, {y}) is not in locked palette")


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-nested-harbor-skiffs", (48, 32), draw_nested_harbor_skiffs()),
        ("fa-harbor-seal-statue", (32, 32), draw_harbor_seal_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()