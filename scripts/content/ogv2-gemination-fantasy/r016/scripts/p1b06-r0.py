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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


HEX_MAP = {}
ALLOWED_RGB = set()
for _ramp in PALETTE.values():
    for _c in _ramp:
        _rgba = hex_to_rgba(_c)
        HEX_MAP[_c] = _rgba
        ALLOWED_RGB.add(_rgba[:3])


def c(ramp_name, idx):
    return HEX_MAP[PALETTE[ramp_name][idx]]


def put(img, x, y, ramp_name, idx):
    if 0 <= x < 32 and 0 <= y < 32:
        img.putpixel((x, y), c(ramp_name, idx))


def hspan(img, y, x0, x1, ramp_name, idx):
    for x in range(x0, x1 + 1):
        put(img, x, y, ramp_name, idx)


def dist_to_segment(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    l2 = dx * dx + dy * dy
    if l2 == 0:
        return math.hypot(px - x0, py - y0), 0.0
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    proj_x = x0 + t * dx
    proj_y = y0 + t * dy
    dist = math.hypot(px - proj_x, py - proj_y)
    # Normal pointing toward top-left (-0.707, -0.707)
    nx = px - proj_x
    ny = py - proj_y
    top_left_dot = (-0.7071 * nx) + (-0.7071 * ny)
    return dist, top_left_dot


def draw_wood_beam(img, x0, y0, x1, y1, ramp_name, shades, r_inner=0.95, r_outer=1.78):
    # shades = (outline_idx, shadow_idx, mid_idx, light_idx)
    min_x = max(0, int(min(x0, x1) - 3))
    max_x = min(31, int(max(x0, x1) + 3))
    min_y = max(0, int(min(y0, y1) - 3))
    max_y = min(31, int(max(y0, y1) + 3))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            d, _ = dist_to_segment(x, y, x0, y0, x1, y1)
            if d <= r_outer:
                put(img, x, y, ramp_name, shades[0])

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            d, tl = dist_to_segment(x, y, x0, y0, x1, y1)
            if d <= r_inner:
                if tl > 0.25:
                    put(img, x, y, ramp_name, shades[3])
                elif tl < -0.25:
                    put(img, x, y, ramp_name, shades[1])
                else:
                    put(img, x, y, ramp_name, shades[2])


def draw_folding_stool():
    """fa-lodge-folding-stool: 32x32 3/4 top-down sagging russet leather stool on crossed ash frames with brass pivot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow on floor under the four feet and frame
    draw.ellipse([4, 25, 27, 30], fill=c("pavement", 1))
    draw.ellipse([6, 24, 11, 27], fill=c("pavement", 0))
    draw.ellipse([20, 24, 25, 27], fill=c("pavement", 0))
    draw.ellipse([4, 27, 9, 30], fill=c("pavement", 0))
    draw.ellipse([22, 27, 27, 30], fill=c("pavement", 0))

    # 2. Far/back crossed ash X-frame (cream ramp = pale ash wood, darker shades for depth)
    draw_wood_beam(img, 8, 7, 23, 25, "cream", (0, 1, 2, 3), r_inner=0.82, r_outer=1.62)
    draw_wood_beam(img, 23, 7, 8, 25, "cream", (0, 1, 2, 3), r_inner=0.82, r_outer=1.62)

    # Lower side stretchers linking back feet to front feet
    draw_wood_beam(img, 8, 25, 6, 28, "cream", (0, 1, 2, 4), r_inner=0.80, r_outer=1.60)
    draw_wood_beam(img, 23, 25, 25, 28, "cream", (0, 1, 2, 3), r_inner=0.80, r_outer=1.60)

    # 3. Left and right ash top side rails (back-to-front perspective bars supporting the leather loops)
    draw_wood_beam(img, 8, 4, 5, 12, "cream", (0, 2, 4, 5), r_inner=0.95, r_outer=1.75)
    draw_wood_beam(img, 23, 4, 26, 12, "cream", (0, 1, 3, 4), r_inner=0.95, r_outer=1.75)

    # 4. Near crossed ash X-frame (drawn before front leather apron overhang, then refined)
    # Back-most leg of the near X (top-right to bottom-left)
    draw_wood_beam(img, 25, 13, 6, 28, "cream", (0, 1, 3, 4), r_inner=0.98, r_outer=1.78)
    # Foremost leg of the near X (top-left to bottom-right)
    draw_wood_beam(img, 6, 13, 25, 28, "cream", (0, 2, 4, 5), r_inner=0.98, r_outer=1.78)
    # Extra top-left wood grain highlight on foremost ash leg
    for step in range(3, 8):
        put(img, 6 + step, 12 + step, "cream", 6)

    # 5. Sagging square of russet leather seat (3/4 top plane y=4..15, aka ramp)
    for x in range(6, 26):
        # Foreshortened trapezoid side bounds with gentle hammock sag across x
        tb = (x - 15.5) / 8.2
        sag_back = int(round(2.1 * max(0.0, 1.0 - tb * tb)))
        tf = (x - 15.5) / 10.2
        sag_front = int(round(2.4 * max(0.0, 1.0 - tf * tf)))

        if x == 6:
            y_top = 9
        elif x == 7:
            y_top = 6
        elif x == 24:
            y_top = 6
        elif x == 25:
            y_top = 9
        else:
            y_top = 4 + sag_back

        y_front_lip = 11 + sag_front

        # Back outline of leather seat
        put(img, x, y_top, "aka", 0)

        # Top plane of sagging russet leather
        for y in range(y_top + 1, y_front_lip + 1):
            if x <= 7 or x >= 24:
                # Wrapped leather sleeves over the ash side rails
                shade = 5 if x <= 7 else 3
            else:
                # Concave hammock shading under top-left light:
                # Left inner slope tilts away slightly, right inner slope tilts toward top-left light
                if y == y_front_lip:
                    shade = 5 if x < 19 else 4
                elif 10 <= x <= 14 and y >= y_top + 2:
                    shade = 3 if (x + y) % 2 == 0 else 2
                elif 16 <= x <= 20 and y_top + 2 <= y <= y_front_lip - 1:
                    shade = 6 if (y <= y_top + 3 and x <= 18) else 5
                elif x < 15:
                    shade = 4 if y <= y_top + 2 else 3
                else:
                    shade = 4
            put(img, x, y, "aka", shade)

        # Rolled front leather thickness & stitched hem hanging over top of X-frame
        put(img, x, y_front_lip + 1, "aka", 2 if x < 18 else 1)
        if x in (8, 10, 12, 14, 17, 19, 21, 23):
            put(img, x, y_front_lip + 1, "aka", 5)
        put(img, x, y_front_lip + 2, "aka", 0)

    # Leather side outline stitches along left and right rail sleeves
    for y in range(10, 13):
        put(img, 5, y, "aka", 0)
        put(img, 26, y, "aka", 0)

    # Ash dowel front end-caps peeking out from the front corners of the leather sleeves
    for dx, dy, sh in [
        (4, 11, 0), (5, 11, 0), (6, 11, 0),
        (4, 12, 0), (5, 12, 5), (6, 12, 4), (7, 12, 0),
        (4, 13, 0), (5, 13, 4), (6, 13, 3), (7, 13, 0),
        (5, 14, 0), (6, 14, 0),
    ]:
        put(img, dx, dy, "cream", sh)

    for dx, dy, sh in [
        (25, 11, 0), (26, 11, 0), (27, 11, 0),
        (24, 12, 0), (25, 12, 4), (26, 12, 2), (27, 12, 0),
        (24, 13, 0), (25, 13, 3), (26, 13, 1), (27, 13, 0),
        (25, 14, 0), (26, 14, 0),
    ]:
        put(img, dx, dy, "cream", sh)

    # 6. Large brass pivot at the center of the near X (centered at x=15..16, y=20..21)
    pivot_rows = {
        18: [(14, 0), (15, 0), (16, 0), (17, 0)],
        19: [(13, 0), (14, 5), (15, 4), (16, 3), (17, 2), (18, 0)],
        20: [(13, 0), (14, 4), (15, 5), (16, 1), (17, 3), (18, 0)],
        21: [(13, 0), (14, 3), (15, 1), (16, 3), (17, 2), (18, 0)],
        22: [(13, 0), (14, 2), (15, 2), (16, 1), (17, 1), (18, 0)],
        23: [(14, 0), (15, 0), (16, 0), (17, 0)],
    }
    for py, entries in pivot_rows.items():
        for px, sh in entries:
            put(img, px, py, "yellow", sh)

    return img


def draw_boot_jack():
    """fa-lodge-boot-jack: Two tall brown riding boots inverted on a low wooden peg rack, chunky soles uppermost, toes pointing apart, oak base below cuffs."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Floor contact shadow beneath oak rack
    draw.ellipse([2, 26, 29, 30], fill=c("pavement", 1))
    hspan(img, 28, 4, 27, "pavement", 0)
    hspan(img, 29, 5, 26, "pavement", 0)

    # 2. Low oak peg rack base (cedar ramp = warm golden oak, y=22..29)
    # Low oak block feet
    for fx0, fx1 in [(4, 8), (23, 27)]:
        hspan(img, 28, fx0, fx1, "cedar", 2)
        hspan(img, 29, fx0, fx1, "cedar", 0)
        put(img, fx0, 28, "cedar", 0)
        put(img, fx1, 28, "cedar", 0)

    # Top plane of oak base (3/4 perspective trapezoid y=22..25)
    for y in range(22, 26):
        xl = 5 - ((y - 22 + 1) // 2)  # 5, 4, 4, 3
        xr = 26 + ((y - 22 + 1) // 2)  # 26, 27, 27, 28
        for x in range(xl, xr + 1):
            if y == 22 or x == xl or x == xr:
                put(img, x, y, "cedar", 0)
            else:
                # Top-left lit oak grain with subtle peg base contact shadows
                if (8 <= x <= 13 or 18 <= x <= 23) and y in (23, 24):
                    put(img, x, y, "cedar", 2)
                elif 14 <= x <= 17 and y in (23, 24):
                    # Classic boot-jack carved center notch detail on oak deck
                    put(img, x, y, "cedar", 3 if x <= 15 else 2)
                elif x < 15 and y == 23:
                    put(img, x, y, "cedar", 6 if x % 3 == 0 else 5)
                elif x < 18:
                    put(img, x, y, "cedar", 5 if (x + y) % 3 != 0 else 4)
                else:
                    put(img, x, y, "cedar", 4 if y == 23 else 3)

    # Front vertical edge of oak plank (y=26..28, x=3..28)
    for x in range(3, 29):
        if x in (3, 28):
            put(img, x, 26, "cedar", 0)
            put(img, x, 27, "cedar", 0)
            put(img, x, 28, "cedar", 0)
        else:
            put(img, x, 26, "cedar", 5 if x < 17 else 4)
            put(img, x, 27, "cedar", 3 if (x < 19 and x % 5 != 0) else 2)
            put(img, x, 28, "cedar", 0)

    # 3. Vertical wooden pegs rising from oak deck into inverted boot cuffs (visible at y=21..24)
    for y in range(20, 25):
        # Left peg (x=9..12)
        put(img, 9, y, "cedar", 0)
        put(img, 10, y, "cedar", 5 if y < 24 else 3)
        put(img, 11, y, "cedar", 3 if y < 24 else 2)
        put(img, 12, y, "cedar", 0)
        # Right peg (x=19..22)
        put(img, 19, y, "cedar", 0)
        put(img, 20, y, "cedar", 4 if y < 24 else 3)
        put(img, 21, y, "cedar", 2 if y < 24 else 1)
        put(img, 22, y, "cedar", 0)
    hspan(img, 24, 10, 11, "cedar", 1)
    hspan(img, 24, 20, 21, "cedar", 1)

    # 4. Left Tall Brown Riding Boot (inverted, toe pointing LEFT x=2..14, wood ramp)
    # Tall cylindrical riding shaft (y=9..18, x=8..14)
    left_shaft_cols = [(8, 0), (9, 5), (10, 4), (11, 3), (12, 2), (13, 1), (14, 0)]
    for y in range(9, 19):
        for x, sh in left_shaft_cols:
            shade = 6 if (x == 9 and 12 <= y <= 16) else sh
            if y == 11 and x in (10, 11, 12):
                # Subtle ankle leather flex crease
                shade = max(1, shade - 1)
            put(img, x, y, "wood", shade)

    # Flared riding-boot cuff at bottom of inverted shaft (y=19..21, x=7..14)
    put(img, 7, 19, "wood", 0)
    for x, sh in [(8, 2), (9, 3), (10, 2), (11, 2), (12, 1), (13, 1)]:
        put(img, x, 19, "wood", sh)
    put(img, 14, 19, "wood", 0)

    for x, sh in [(7, 0), (8, 5), (9, 5), (10, 4), (11, 3), (12, 2), (13, 1), (14, 0)]:
        put(img, x, 20, "wood", sh)
    hspan(img, 21, 8, 13, "wood", 0)

    # Inverted leather foot vamp & toe pointing LEFT (y=6..10, x=2..14)
    left_vamp = {
        6: [(2, 0), (3, 4), (14, 0)],
        7: [(2, 0), (3, 5), (4, 5), (5, 4), (6, 4), (7, 4), (8, 3), (9, 4), (10, 3), (11, 3), (12, 2), (13, 1), (14, 0)],
        8: [(2, 0), (3, 5), (4, 4), (5, 4), (6, 3), (7, 3), (8, 3), (9, 4), (10, 3), (11, 2), (12, 2), (13, 1), (14, 0)],
        9: [(3, 0), (4, 0), (5, 3), (6, 2), (7, 2)],
        10: [(5, 0), (6, 0), (7, 0)],
    }
    for y, row in left_vamp.items():
        for x, sh in row:
            put(img, x, y, "wood", sh)

    # Ankle strap & tiny brass buckle on left boot
    put(img, 9, 10, "wood", 2)
    put(img, 10, 10, "yellow", 4)
    put(img, 11, 10, "yellow", 2)
    put(img, 12, 10, "wood", 1)

    # Chunky Sole Uppermost on Left Boot (3/4 top face + lugged welt, asphalt ramp, y=2..7, x=2..14)
    left_sole = {
        2: [(4, 0), (5, 0), (6, 0), (7, 0), (10, 0), (11, 0), (12, 0), (13, 0)],
        3: [(3, 0), (4, 5), (5, 5), (6, 4), (7, 4), (8, 0), (9, 0), (10, 5), (11, 5), (12, 4), (13, 4), (14, 0)],
        4: [(2, 0), (3, 5), (4, 5), (5, 2), (6, 4), (7, 2), (8, 3), (9, 3), (10, 1), (11, 4), (12, 4), (13, 3), (14, 0)],
        5: [(2, 0), (3, 4), (4, 2), (5, 4), (6, 2), (7, 3), (8, 2), (9, 2), (10, 1), (11, 3), (12, 3), (13, 2), (14, 0)],
        6: [(2, 0), (3, 2), (4, 0), (5, 2), (6, 0), (7, 2), (8, 0), (9, 0), (10, 0), (11, 2), (12, 0), (13, 2), (14, 0)],
        7: [(3, 0), (5, 0), (7, 0), (11, 0), (13, 0)],
    }
    for y, row in left_sole.items():
        for x, sh in row:
            put(img, x, y, "asphalt", sh)

    # 5. Right Tall Brown Riding Boot (inverted, toe pointing RIGHT x=17..29, top-left lit)
    # Tall cylindrical riding shaft (y=9..18, x=17..23)
    right_shaft_cols = [(17, 0), (18, 5), (19, 4), (20, 3), (21, 2), (22, 1), (23, 0)]
    for y in range(9, 19):
        for x, sh in right_shaft_cols:
            shade = 6 if (x == 18 and 12 <= y <= 16) else sh
            if y == 11 and x in (19, 20, 21):
                shade = max(1, shade - 1)
            put(img, x, y, "wood", shade)

    # Flared riding-boot cuff at bottom of right shaft (y=19..21, x=17..24)
    put(img, 17, 19, "wood", 0)
    for x, sh in [(18, 3), (19, 2), (20, 2), (21, 2), (22, 1), (23, 1)]:
        put(img, x, 19, "wood", sh)
    put(img, 24, 19, "wood", 0)

    for x, sh in [(17, 0), (18, 5), (19, 4), (20, 3), (21, 2), (22, 1), (23, 1), (24, 0)]:
        put(img, x, 20, "wood", sh)
    hspan(img, 21, 18, 23, "wood", 0)

    # Inverted leather foot vamp & toe pointing RIGHT (y=6..10, x=17..29)
    right_vamp = {
        6: [(17, 0), (28, 2), (29, 0)],
        7: [(17, 0), (18, 5), (19, 4), (20, 4), (21, 3), (22, 3), (23, 3), (24, 3), (25, 3), (26, 2), (27, 2), (28, 2), (29, 0)],
        8: [(17, 0), (18, 4), (19, 4), (20, 3), (21, 3), (22, 2), (23, 2), (24, 2), (25, 2), (26, 2), (27, 1), (28, 1), (29, 0)],
        9: [(24, 2), (25, 1), (26, 1), (27, 0), (28, 0)],
        10: [(24, 0), (25, 0), (26, 0)],
    }
    for y, row in right_vamp.items():
        for x, sh in row:
            put(img, x, y, "wood", sh)

    # Ankle strap & tiny brass buckle on right boot
    put(img, 18, 10, "wood", 3)
    put(img, 19, 10, "yellow", 4)
    put(img, 20, 10, "yellow", 2)
    put(img, 21, 10, "wood", 1)

    # Chunky Sole Uppermost on Right Boot (3/4 top face + lugged welt, asphalt ramp, y=2..7, x=17..29)
    right_sole = {
        2: [(18, 0), (19, 0), (20, 0), (21, 0), (24, 0), (25, 0), (26, 0), (27, 0)],
        3: [(17, 0), (18, 5), (19, 5), (20, 4), (21, 4), (22, 0), (23, 0), (24, 4), (25, 4), (26, 4), (27, 3), (28, 0)],
        4: [(17, 0), (18, 4), (19, 4), (20, 3), (21, 1), (22, 3), (23, 3), (24, 2), (25, 4), (26, 2), (27, 3), (28, 3), (29, 0)],
        5: [(17, 0), (18, 3), (19, 3), (20, 2), (21, 1), (22, 2), (23, 2), (24, 3), (25, 1), (26, 3), (27, 1), (28, 2), (29, 0)],
        6: [(17, 0), (18, 2), (19, 0), (20, 2), (21, 0), (22, 0), (23, 0), (24, 2), (25, 0), (26, 2), (27, 0), (28, 2), (29, 0)],
        7: [(18, 0), (20, 0), (24, 0), (26, 0), (28, 0)],
    }
    for y, row in right_sole.items():
        for x, sh in row:
            put(img, x, y, "asphalt", sh)

    return img


def draw_trail_creel():
    """fa-lodge-trail-creel: Broad wicker fishing creel flat on floor, square opening in domed lid, wide green shoulder strap looped down bulging front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Floor contact shadow beneath flat creel bottom
    draw.ellipse([3, 25, 28, 30], fill=c("pavement", 1))
    draw.ellipse([5, 26, 26, 29], fill=c("pavement", 0))

    # 2. Bulging wicker creel front & body sitting flat on floor (y=13..27, straw ramp)
    body_bounds = {
        13: (5, 26),
        14: (4, 27),
        15: (4, 27),
        16: (3, 28),
        17: (3, 28),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (2, 29),
        23: (2, 29),
        24: (3, 28),
        25: (4, 27),
        26: (5, 26),
        27: (6, 25),
    }
    body_interior = set()
    for y, (xl, xr) in body_bounds.items():
        for x in range(xl, xr + 1):
            if y == 27 or x == xl or x == xr:
                put(img, x, y, "straw", 0)
            else:
                body_interior.add((x, y))
                # 3D bulging belly lighting (lit from top-left) + crisp woven wicker texture
                nx = (x - 11.0) / 14.0
                ny = (y - 18.5) / 7.5
                light = 1.0 - 0.55 * (nx * nx) - 0.35 * (ny * ny)
                if x > 18:
                    light -= 0.18 * ((x - 18) / 10.0)
                if y >= 25:
                    light -= 0.25

                # Alternating basket reed weave pattern
                weave = 0.16 if (((x // 2) + (y % 2)) % 2 == 0) else -0.12
                rib = 0.08 if (y % 2 == 0) else -0.06
                val = light + weave + rib

                if val > 0.96:
                    sh = 5
                elif val > 0.78:
                    sh = 4
                elif val > 0.56:
                    sh = 3
                elif val > 0.34:
                    sh = 2
                else:
                    sh = 1
                put(img, x, y, "straw", sh)

    # 3. Domed wicker lid (3/4 top plane y=4..14, ~44% of creel height)
    lid_bounds = {
        4: (10, 21),
        5: (7, 24),
        6: (6, 25),
        7: (5, 26),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
        13: (5, 26),
        14: (8, 23),
    }

    def lid_front_y(x):
        if x in (4, 27):
            return 12
        if x in (5, 6, 7, 24, 25, 26):
            return 13
        return 14

    for y, (xl, xr) in lid_bounds.items():
        for x in range(xl, xr + 1):
            yf = lid_front_y(x)
            if y > yf:
                continue
            prev_bounds = lid_bounds.get(y - 1)
            is_top_outline = (y == 4) or (prev_bounds is not None and (x < prev_bounds[0] or x > prev_bounds[1]))
            if is_top_outline or x == xl or x == xr or y == yf:
                put(img, x, y, "straw", 0)
            elif y == yf - 1:
                # Braided overhanging front lid rim
                if (x % 3) == 0:
                    put(img, x, y, "straw", 3 if x < 20 else 2)
                else:
                    put(img, x, y, "straw", 5 if x < 16 else (4 if x < 22 else 3))
            else:
                # Curved dome shading + concentric wicker weave
                dx = (x - 11.5) / 13.0
                dy = (y - 7.5) / 5.5
                dome_l = 1.05 - 0.55 * (dx * dx) - 0.30 * (dy * dy)
                if x > 19:
                    dome_l -= 0.18
                weave = 0.14 if (((x // 2) + y) % 2 == 0) else -0.10
                v = dome_l + weave
                if v > 0.96:
                    sh = 5
                elif v > 0.76:
                    sh = 4
                elif v > 0.52:
                    sh = 3
                else:
                    sh = 2
                put(img, x, y, "straw", sh)

    # Under-lid cast shadow across the top of the bulging wicker front
    for x in range(5, 27):
        yf = lid_front_y(x)
        if (x, yf + 1) in body_interior:
            put(img, x, yf + 1, "straw", 1)

    # 4. Square opening in the center of the domed lid (x=12..19, y=6..11)
    # Framed by a dark-outlined saddle-leather collar (wood ramp) with deep dark hole (ink ramp)
    for x in range(12, 20):
        put(img, x, 6, "wood", 0 if x in (12, 19) else (2 if x < 16 else 1))
        put(img, x, 11, "wood", 0 if x in (12, 19) else (5 if x < 16 else 4))
    for y in range(7, 11):
        put(img, 12, y, "wood", 0)
        put(img, 19, y, "wood", 0)
    # Subtle rim shadow below front lip of square opening collar
    hspan(img, 12, 13, 18, "straw", 2)

    # Interior of square opening (6x4 foreshortened square hole x=13..18, y=7..10)
    for x in range(13, 19):
        # Inner back wall thickness visible in 3/4 view
        put(img, x, 7, "wood", 2 if x == 13 else 1)
        for y in range(8, 11):
            put(img, x, y, "ink", 1 if (x >= 17 and y == 10) else 0)

    # Small vertical leather front lid latch strap & brass stud (x=15..16, y=13..17)
    for y in range(13, 18):
        put(img, 14, y, "wood", 0)
        put(img, 17, y, "wood", 0)
        if y in (13, 17):
            put(img, 15, y, "wood", 0)
            put(img, 16, y, "wood", 0)
        else:
            put(img, 15, y, "wood", 4)
            put(img, 16, y, "wood", 3)
    put(img, 15, 15, "yellow", 4)
    put(img, 16, 15, "yellow", 2)

    # 5. Wide green shoulder strap looped down its bulging front (green ramp)
    # Sample smooth catenary/parabolic curve across the bulging front from left anchor to right anchor
    curve_pts = []
    steps = 240
    for i in range(steps + 1):
        t = -1.0 + 2.0 * (i / steps)  # -1 to +1
        cx = 15.5 + 11.2 * t
        cy = 13.6 + 10.9 * (1.0 - t * t)
        curve_pts.append((cx, cy))

    def strap_metrics(px, py):
        best_d = 999.0
        best_dy = 0.0
        for cx, cy in curve_pts:
            d = math.hypot(px - cx, py - cy)
            if d < best_d:
                best_d = d
                best_dy = py - cy
        return best_d, best_dy

    # Cast shadow from looped strap onto the bulging wicker belly (offset +1 right, +1 down)
    for (bx, by) in body_interior:
        d_sh, _ = strap_metrics(bx - 0.8, by - 1.1)
        if d_sh <= 2.25 and by >= 14:
            put(img, bx, by, "straw", 0 if d_sh <= 1.4 else 1)

    # Strap outer outline (green[0]) and wide 3-4px green webbing interior (green[1..4])
    for y in range(12, 28):
        for x in range(3, 29):
            d, s_dy = strap_metrics(x, y)
            if d <= 2.28:
                put(img, x, y, "green", 0)

    for y in range(12, 28):
        for x in range(3, 29):
            d, s_dy = strap_metrics(x, y)
            if d <= 1.38:
                # Lit from top-left: upper edge of strap & left side catch brighter green highlights
                if s_dy < -0.45:
                    sh = 4 if x < 20 else 3
                elif s_dy > 0.55:
                    sh = 2 if x < 19 else 1
                else:
                    if x < 12:
                        sh = 4 if ((x + y) % 3 == 0) else 3
                    elif x < 20:
                        sh = 3
                    else:
                        sh = 2
                put(img, x, y, "green", sh)

    # Brass D-ring anchors where strap meets upper left and right shoulders of creel
    for bx, by, sh in [
        (4, 12, 0), (5, 12, 0),
        (3, 13, 0), (4, 13, 5), (5, 13, 3), (6, 13, 0),
        (4, 14, 0), (5, 14, 2),
    ]:
        put(img, bx, by, "yellow", sh)

    for bx, by, sh in [
        (26, 12, 0), (27, 12, 0),
        (25, 13, 0), (26, 13, 4), (27, 13, 2), (28, 13, 0),
        (26, 14, 2), (27, 14, 0),
    ]:
        put(img, bx, by, "yellow", sh)

    # Brass slide adjustment buckle along the left front drop of the green strap
    buckle_pixels = [
        (7, 18, "yellow", 0), (8, 18, "yellow", 5), (9, 18, "yellow", 4), (10, 18, "yellow", 0),
        (6, 19, "yellow", 0), (7, 19, "yellow", 4), (8, 19, "green", 2), (9, 19, "yellow", 3), (10, 19, "yellow", 0),
        (7, 20, "yellow", 0), (8, 20, "yellow", 3), (9, 20, "yellow", 2), (10, 20, "yellow", 0),
    ]
    for bx, by, rmp, sh in buckle_pixels:
        put(img, bx, by, rmp, sh)

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")

    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(2026)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-lodge-folding-stool": draw_folding_stool(),
        "fa-lodge-boot-jack": draw_boot_jack(),
        "fa-lodge-trail-creel": draw_trail_creel(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()