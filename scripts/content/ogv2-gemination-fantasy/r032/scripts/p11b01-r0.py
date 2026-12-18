import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_HEX = {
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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vspan(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def validate_image(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: invalid mode or size {img.mode} {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_pack_drum():
    """
    fa-camp-pack-drum (32x32):
    Squat round wooden storage drum with a fitted wooden lid on its left end,
    lying horizontally on its side in 3/4 top-down view, with two dark saddle-leather
    shoulder straps looped around the body, gleaming brass buckles on the front,
    and wearable shoulder-strap loops bowing out along the front-bottom. No window.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    cedar = PAL["cedar"]
    cha = PAL["cha"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]
    cream = PAL["cream"]

    # 1. Opaque contact shadow on ground beneath horizontal drum & front loops
    hspan(img, 5, 28, 24, asphalt[0])
    hspan(img, 4, 29, 25, asphalt[0])
    put_px(img, 4, 25, asphalt[1])
    put_px(img, 29, 25, asphalt[1])
    hspan(img, 5, 28, 26, asphalt[0])
    put_px(img, 5, 26, asphalt[1])
    put_px(img, 28, 26, asphalt[1])
    hspan(img, 9, 25, 27, asphalt[1])
    hspan(img, 10, 15, 28, asphalt[1])
    hspan(img, 18, 23, 28, asphalt[1])
    hspan(img, 11, 14, 29, asphalt[1])
    hspan(img, 19, 22, 29, asphalt[1])

    # 2. Squat cylindrical wooden drum body lying horizontally (x=8..29, y=6..24)
    # Right end curves smoothly to match 3/4 foreshortened cylinder geometry
    row_bounds = {
        6: (12, 23),
        7: (8, 26),
        8: (8, 27),
        9: (9, 28),
        10: (9, 28),
        11: (9, 28),
        12: (9, 29),
        13: (9, 29),
        14: (9, 29),
        15: (9, 29),
        16: (9, 29),
        17: (9, 29),
        18: (9, 29),
        19: (9, 28),
        20: (9, 28),
        21: (9, 28),
        22: (8, 27),
        23: (8, 26),
        24: (12, 23),
    }

    for y, (x0, x1) in row_bounds.items():
        for x in range(x0, x1 + 1):
            # Top/bottom/right outer cylinder outline in cedar[0]
            is_top = (y == 6) or (y - 1 in row_bounds and (x < row_bounds[y - 1][0] or x > row_bounds[y - 1][1]))
            is_bot = (y == 24) or (y + 1 in row_bounds and (x < row_bounds[y + 1][0] or x > row_bounds[y + 1][1]))
            if is_top or is_bot or x == x1:
                put_px(img, x, y, cedar[0])
                continue

            # 3/4 top-down lighting: top plane (y=7..13) bright, front/bottom (y=14..23) shaded
            if y == 7:
                idx = 4 if x < 24 else 3
            elif y in (8, 9, 10):
                idx = 6 if x < 21 else (5 if x < 26 else 4)
            elif y == 11:
                # Top-plane stave seam
                idx = 3 if x < 24 else 2
            elif y in (12, 13, 14):
                idx = 5 if x < 23 else (4 if x < 27 else 3)
            elif y == 15:
                # Front upper stave seam
                idx = 2 if x < 25 else 1
            elif y in (16, 17, 18):
                idx = 4 if x < 23 else (3 if x < 27 else 2)
            elif y == 19:
                # Front lower stave seam
                idx = 2 if x < 23 else 1
            elif y in (20, 21):
                idx = 3 if x < 22 else 2
            else:
                idx = 1

            # Drop shadow just to the right of the fitted lid collar
            put_px(img, x, y, cedar[idx])

    # Specular wood highlight & birchwood grain flecks on top/front staves
    hspan(img, 15, 19, 9, cream[5])
    for gx, gy, gc in [
        (11, 9, cedar[4]),
        (17, 10, cedar[4]),
        (18, 13, cedar[4]),
        (11, 17, cedar[3]),
        (18, 17, cedar[3]),
        (25, 14, cedar[3]),
        (17, 21, cedar[2]),
    ]:
        put_px(img, gx, gy, gc)

    # 3. Riveted steel chime hoop near the right end of the drum (curving in 3D)
    for y in range(7, 24):
        hx = 25 if y in (7, 8, 22, 23) else 26
        if y in (7, 23):
            put_px(img, hx, y, steel[0])
            put_px(img, hx + 1, y, steel[0])
        else:
            if y <= 10:
                c_l, c_r = steel[5], steel[4]
            elif y <= 14:
                c_l, c_r = steel[4], steel[3]
            elif y <= 19:
                c_l, c_r = steel[3], steel[2]
            else:
                c_l, c_r = steel[2], steel[1]
            put_px(img, hx, y, c_l)
            put_px(img, hx + 1, y, c_r)
    put_px(img, 26, 9, steel[6])
    put_px(img, 26, 16, steel[5])

    # 4. Fitted slip-on wooden lid on the left end (x=2..9, y=6..24) - solid wood, NO window
    lid_rows = {
        6: (5, 5, 7),
        7: (4, 6, 8),
        8: (4, 6, 8),
        9: (3, 7, 9),
        10: (3, 7, 9),
        11: (3, 7, 9),
        12: (2, 7, 9),
        13: (2, 7, 9),
        14: (2, 7, 9),
        15: (2, 7, 9),
        16: (2, 7, 9),
        17: (2, 7, 9),
        18: (2, 7, 9),
        19: (3, 7, 9),
        20: (3, 7, 9),
        21: (3, 7, 9),
        22: (4, 6, 8),
        23: (4, 6, 8),
        24: (5, 5, 7),
    }

    for y, (xl, x_rim, xs) in lid_rows.items():
        # Cast 1px shadow from overlapping lid skirt onto the birchwood drum
        if 7 <= y <= 23:
            put_px(img, xs + 1, y, cedar[1] if y >= 15 else cedar[2])

        for x in range(xl, xs + 1):
            is_top = (y == 6) or (x < lid_rows[y - 1][0] or x > lid_rows[y - 1][2])
            is_bot = (y == 24) or (x < lid_rows[y + 1][0] or x > lid_rows[y + 1][2])
            if is_top or is_bot or x == xl or x == xs:
                put_px(img, x, y, cha[0])
            elif x > x_rim:
                # Overlapping cylindrical lid collar/skirt
                if y <= 10:
                    put_px(img, x, y, cha[6])
                elif y <= 14:
                    put_px(img, x, y, cha[5])
                elif y <= 18:
                    put_px(img, x, y, cha[4])
                elif y <= 21:
                    put_px(img, x, y, cha[2])
                else:
                    put_px(img, x, y, cha[1])
            elif x == x_rim:
                # Raised rim lip separating flat lid face from skirt
                put_px(img, x, y, cha[2] if y <= 15 else cha[1])
            else:
                # Solid recessed wooden lid disk with vertical plank seam & bevel
                if x == xl + 1 and y <= 16:
                    put_px(img, x, y, cha[5])
                elif x == 5:
                    put_px(img, x, y, cha[2] if y <= 15 else cha[1])
                else:
                    put_px(img, x, y, cha[4] if y <= 13 else (cha[3] if y <= 18 else cha[2]))

    # Small steel lid-clasp hooking the fitted lid collar onto the drum body
    draw.rectangle([8, 10, 11, 11], fill=steel[0])
    put_px(img, 9, 10, steel[6])
    put_px(img, 10, 10, steel[4])

    # 5. Two thick leather straps wrapped around drum + bowed front shoulder loops + buckles
    for cx in (14, 22):
        # Tight cinch strap wrapping over top (1px proud at y=5) and down front (y=5..24)
        hspan(img, cx - 1, cx + 1, 5, dwood[0])
        for y in range(6, 25):
            sx = cx if 9 <= y <= 21 else cx - 1
            if y == 24:
                hspan(img, sx, sx + 2, y, dwood[0])
            else:
                put_px(img, sx, y, dwood[0])
                if y <= 9:
                    mid_c = wood[4]
                elif y <= 16:
                    mid_c = dwood[5]
                elif y <= 20:
                    mid_c = dwood[4]
                else:
                    mid_c = dwood[2]
                put_px(img, sx + 1, y, mid_c)
                put_px(img, sx + 2, y, dwood[0])

        # Punched adjustment holes below buckle
        put_px(img, cx + 1, 17, dwood[0])
        put_px(img, cx + 1, 19, dwood[0])

        # Wearable leather shoulder-strap loop bowing forward-left onto ground (y=17..28)
        # Leaves open window at x = cx - 1 (y=18..25) showing drum & shadow through loop!
        lx = cx - 4  # x=10 for left loop, x=18 for right loop
        put_px(img, lx + 2, 16, dwood[0])
        put_px(img, lx + 3, 16, dwood[4])
        put_px(img, lx + 1, 17, dwood[0])
        put_px(img, lx + 2, 17, dwood[5])
        put_px(img, lx + 3, 17, dwood[0])

        for y in range(18, 26):
            put_px(img, lx, y, dwood[0])
            put_px(img, lx + 1, y, wood[4] if y <= 21 else dwood[5])
            put_px(img, lx + 2, y, dwood[0])

        # Bottom curve of shoulder loop resting on ground (y=26..28) and tucking under drum
        put_px(img, lx, 26, dwood[0])
        hspan(img, lx + 1, lx + 3, 26, dwood[4])
        put_px(img, lx + 4, 26, dwood[3])
        put_px(img, lx + 5, 26, dwood[0])

        put_px(img, lx + 1, 27, dwood[0])
        hspan(img, lx + 2, lx + 4, 27, dwood[3])
        put_px(img, lx + 5, 27, dwood[0])

        hspan(img, lx + 2, lx + 4, 28, dwood[0])

        # Tuck-under return at bottom of drum (y=25)
        put_px(img, lx + 4, 25, dwood[2])
        put_px(img, lx + 5, 25, dwood[0])

        # Crisp 5x4 gleaming brass/gold buckle centered on front face (y=12..15)
        bx = cx - 1  # x=13..17 and x=21..25
        # Top buckle frame bar
        put_px(img, bx, 12, yellow[0])
        put_px(img, bx + 1, 12, yellow[4])
        put_px(img, bx + 2, 12, yellow[5])
        put_px(img, bx + 3, 12, yellow[4])
        put_px(img, bx + 4, 12, yellow[1])
        # Middle buckle sides + center gold tongue/prong over dark leather
        put_px(img, bx, 13, yellow[4])
        put_px(img, bx + 1, 13, dwood[1])
        put_px(img, bx + 2, 13, yellow[5])
        put_px(img, bx + 3, 13, dwood[1])
        put_px(img, bx + 4, 13, yellow[2])

        put_px(img, bx, 14, yellow[3])
        put_px(img, bx + 1, 14, dwood[2])
        put_px(img, bx + 2, 14, yellow[4])
        put_px(img, bx + 3, 14, dwood[1])
        put_px(img, bx + 4, 14, yellow[2])
        # Bottom buckle frame bar
        put_px(img, bx, 15, yellow[0])
        put_px(img, bx + 1, 15, yellow[3])
        put_px(img, bx + 2, 15, yellow[4])
        put_px(img, bx + 3, 15, yellow[3])
        put_px(img, bx + 4, 15, yellow[0])

    return img


def draw_straw_food_safe():
    """
    fa-camp-straw-food-safe (32x32):
    Small wooden box on four legs in strict 3/4 top-down perspective, with a rounded
    domed thatched straw lid closed snugly on top, a silver/brass metal latch on the
    front face, and two plump tied sacks of food stacked beside it on the right.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    straw = PAL["straw"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    earth = PAL["earth"]
    soil = PAL["soil"]
    red = PAL["red"]
    green = PAL["green"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under the raised box legs and stacked food sacks
    # Shadow pads around legs (leaving y=24..25 under box open so legs read clearly!)
    hspan(img, 3, 7, 27, asphalt[1])
    hspan(img, 14, 19, 27, asphalt[1])
    hspan(img, 8, 13, 27, asphalt[1])
    hspan(img, 2, 6, 28, asphalt[0])
    put_px(img, 2, 28, asphalt[1])
    hspan(img, 14, 18, 28, asphalt[0])
    hspan(img, 3, 5, 29, asphalt[1])
    hspan(img, 15, 17, 29, asphalt[1])

    # Shadow under stacked sacks on right
    hspan(img, 18, 29, 27, asphalt[0])
    hspan(img, 18, 30, 28, asphalt[0])
    put_px(img, 30, 28, asphalt[1])
    hspan(img, 19, 29, 29, asphalt[0])
    put_px(img, 19, 29, asphalt[1])
    put_px(img, 29, 29, asphalt[1])
    hspan(img, 21, 27, 30, asphalt[1])

    # 2. Wooden box legs (4 legs: 2 back legs in shadow + 2 front legs)
    # Back-left leg peeking behind front-left
    vspan(img, 6, 24, 26, wood[1])
    vspan(img, 7, 24, 26, wood[0])
    put_px(img, 6, 26, wood[0])
    # Back-right leg under right side panel
    vspan(img, 18, 22, 26, wood[1])
    vspan(img, 19, 22, 26, wood[0])
    put_px(img, 18, 26, wood[0])

    # Front-left leg (x=3..5, y=23..28)
    vspan(img, 3, 23, 28, wood[0])
    vspan(img, 4, 23, 25, wood[4])
    vspan(img, 4, 26, 27, wood[3])
    put_px(img, 4, 28, wood[0])
    vspan(img, 5, 23, 28, wood[0])

    # Front-right leg (x=15..17, y=23..28)
    vspan(img, 15, 23, 28, wood[0])
    vspan(img, 16, 23, 25, wood[3])
    vspan(img, 16, 26, 27, wood[2])
    put_px(img, 16, 28, wood[0])
    vspan(img, 17, 23, 28, wood[0])

    # 3. Small wooden box body (front face x=3..17, y=13..23; right side x=18..19, y=12..22)
    # Right receding 3/4 side plane
    for y in range(12, 23):
        put_px(img, 18, y, wood[2] if y <= 17 else wood[1])
        put_px(img, 19, y, wood[0])
    put_px(img, 18, 22, wood[0])

    # Front face outlines & corner framing stiles
    vspan(img, 3, 13, 23, wood[0])
    vspan(img, 17, 13, 23, wood[1])
    hspan(img, 3, 17, 23, wood[0])
    for y in range(14, 23):
        put_px(img, 4, y, wood[4] if y <= 19 else wood[3])
        put_px(img, 16, y, wood[3] if y <= 19 else wood[2])

    # Horizontal wooden planks on front face (x=5..15, y=13..22) - no symmetrical dots/eyes
    for x in range(5, 16):
        put_px(img, x, 13, wood[1])  # Cast shadow under overhanging straw lid
        put_px(img, x, 14, wood[2])
        put_px(img, x, 15, wood[5] if x <= 8 else (wood[4] if x <= 12 else wood[3]))
        put_px(img, x, 16, wood[4] if x <= 11 else wood[3])
        put_px(img, x, 17, wood[1])  # Plank groove
        put_px(img, x, 18, wood[4] if x <= 10 else wood[3])
        put_px(img, x, 19, wood[3] if x <= 11 else wood[2])
        put_px(img, x, 20, wood[1])  # Plank groove
        put_px(img, x, 21, wood[3] if x <= 10 else wood[2])
        put_px(img, x, 22, wood[2] if x <= 9 else wood[1])

    # 4. Closed domed thatched straw lid on top (x=2..20, y=4..13)
    dome_rows = {
        4: (7, 14),
        5: (5, 16),
        6: (4, 18),
        7: (3, 19),
        8: (2, 20),
        9: (2, 20),
        10: (2, 20),
        11: (2, 20),
        12: (2, 20),
        13: (2, 20),
    }

    for y, (x0, x1) in dome_rows.items():
        for x in range(x0, x1 + 1):
            is_top = (y == 4) or (x < dome_rows[y - 1][0] or x > dome_rows[y - 1][1])
            if is_top or x == x0 or x == x1 or y == 13:
                put_px(img, x, y, straw[0])
                continue

            # Base 3/4 dome illumination (top-left bright, bottom-right shaded)
            dist_tl = (x - 6) * 0.65 + (y - 5) * 1.15
            if dist_tl < 3.2:
                idx = 5
            elif dist_tl < 6.2:
                idx = 4
            elif dist_tl < 9.5:
                idx = 3
            elif dist_tl < 12.2:
                idx = 2
            else:
                idx = 1

            # Thatched straw bundle streak texture radiating downward
            if 6 <= y <= 10:
                streak = (x + (y // 2)) % 4
                if streak == 0 and idx > 1:
                    idx -= 1
                elif streak == 2 and idx < 5 and x <= 14:
                    idx += 1

            put_px(img, x, y, straw[idx])

    # Woven horizontal thatch binding cord at y=11 & thick cut eave bundle at y=12
    for x in range(3, 20):
        if x % 2 == 0:
            put_px(img, x, 11, straw[1])
            put_px(img, x, 12, straw[3] if x <= 13 else straw[2])
        else:
            put_px(img, x, 11, straw[3] if x <= 14 else straw[2])
            put_px(img, x, 12, straw[2] if x <= 14 else straw[1])

    # Scalloped ragged straw overhang tips along y=13..14
    for tx in (4, 6, 13, 15):
        put_px(img, tx, 13, straw[2] if tx < 10 else straw[1])
        put_px(img, tx, 14, straw[0])

    # 5. Metal front latch fastening lid down to the wooden box (centered at x=8..12, y=11..17)
    # Upper hinge strap on straw lid edge
    hspan(img, 9, 11, 11, steel[0])
    put_px(img, 8, 12, steel[0])
    put_px(img, 9, 12, steel[6])
    put_px(img, 10, 12, steel[4])
    put_px(img, 11, 12, steel[2])
    put_px(img, 12, 12, steel[0])

    # Vertical hasp strap crossing the closed seam
    for hy in (13, 14):
        put_px(img, 8, hy, steel[0])
        put_px(img, 9, hy, steel[5] if hy == 13 else steel[6])
        put_px(img, 10, hy, steel[4])
        put_px(img, 11, hy, steel[2])
        put_px(img, 12, hy, steel[0])

    # Catch escutcheon plate on box front with brass locking toggle pin
    draw.rectangle([8, 15, 12, 17], fill=steel[0])
    put_px(img, 9, 15, steel[5])
    put_px(img, 10, 15, yellow[5])
    put_px(img, 11, 15, steel[3])
    put_px(img, 9, 16, steel[4])
    put_px(img, 10, 16, yellow[3])
    put_px(img, 11, 16, steel[2])

    # 6. Stacked sacks of food beside the safe on the right (x=17..30, y=10..28)
    # 6A. Bottom horizontal plump burlap food sack resting on the ground (x=17..30, y=20..28)
    bot_sack = {
        20: (19, 26),
        21: (18, 29),
        22: (17, 30),
        23: (17, 30),
        24: (17, 30),
        25: (17, 30),
        26: (18, 30),
        27: (18, 29),
        28: (20, 27),
    }

    for y, (x0, x1) in bot_sack.items():
        for x in range(x0, x1 + 1):
            is_top = (y == 20) or (x < bot_sack[y - 1][0] or x > bot_sack[y - 1][1])
            is_bot = (y == 28) or (x < bot_sack[y + 1][0] or x > bot_sack[y + 1][1])
            if is_top or is_bot or x == x0 or x == x1:
                put_px(img, x, y, soil[0])
            elif x >= 28:
                # Flared ruffled burlap mouth on right end
                if y == 24:
                    put_px(img, x, y, earth[0])
                elif y < 24:
                    put_px(img, x, y, earth[4] if x == 28 else earth[3])
                else:
                    put_px(img, x, y, earth[2] if x == 28 else earth[1])
            else:
                # Plump burlap sack belly with contact shadow from upper sack
                if y == 21 and 20 <= x <= 26:
                    c = earth[0]
                elif y <= 23:
                    c = earth[5] if x <= 21 else (earth[4] if x <= 24 else earth[3])
                elif y <= 25:
                    c = earth[4] if x <= 20 else (earth[3] if x <= 24 else earth[2])
                else:
                    c = earth[2] if x <= 21 else earth[1]
                # Subtle burlap cross-weave
                if (x + y) % 4 == 0 and c in (earth[4], earth[3]):
                    c = earth[2]
                put_px(img, x, y, c)

    # Cinched green twine tie around neck of bottom sack (x=27, y=21..27)
    put_px(img, 27, 21, green[0])
    put_px(img, 27, 22, green[4])
    put_px(img, 27, 23, green[3])
    put_px(img, 27, 24, green[2])
    put_px(img, 27, 25, green[2])
    put_px(img, 27, 26, green[1])
    put_px(img, 27, 27, green[0])

    # 6B. Top plump oat-linen food sack stacked atop the bottom sack (x=19..29, y=10..21)
    # Ruffled gathered cloth crown (y=10..12)
    hspan(img, 22, 23, 10, cream[0])
    hspan(img, 25, 26, 10, cream[0])
    hspan(img, 21, 27, 11, cream[0])
    put_px(img, 22, 11, cream[5])
    put_px(img, 23, 11, cream[4])
    put_px(img, 24, 11, cream[1])
    put_px(img, 25, 11, cream[4])
    put_px(img, 26, 11, cream[3])

    put_px(img, 21, 12, cream[0])
    put_px(img, 22, 12, cream[4])
    put_px(img, 23, 12, cream[3])
    put_px(img, 24, 12, cream[1])
    put_px(img, 25, 12, cream[3])
    put_px(img, 26, 12, cream[2])
    put_px(img, 27, 12, cream[0])

    # Upper sack body (y=14..21)
    top_sack = {
        14: (21, 27),
        15: (20, 28),
        16: (19, 29),
        17: (19, 29),
        18: (19, 29),
        19: (19, 29),
        20: (20, 28),
        21: (21, 27),
    }

    for y, (x0, x1) in top_sack.items():
        for x in range(x0, x1 + 1):
            is_top = (y == 14) and (x in (21, 27))
            is_side_step = (y > 14 and (x < top_sack[y - 1][0] or x > top_sack[y - 1][1])) or (
                y < 21 and (x < top_sack[y + 1][0] or x > top_sack[y + 1][1])
            )
            if y == 21 or x == x0 or x == x1 or is_top or is_side_step:
                put_px(img, x, y, cream[0])
            else:
                dist = (x - 21) * 0.7 + (y - 15) * 0.9
                if dist < 2.2:
                    c = cream[6]
                elif dist < 4.2:
                    c = cream[5]
                elif dist < 6.4:
                    c = cream[4]
                elif dist < 8.2:
                    c = cream[3]
                else:
                    c = cream[2]
                put_px(img, x, y, c)

    # Gathered cloth tension creases below neck & crimson tie-cord at y=13
    put_px(img, 23, 14, cream[2])
    put_px(img, 22, 15, cream[3])
    put_px(img, 25, 14, cream[2])
    put_px(img, 26, 15, cream[2])

    put_px(img, 22, 13, red[0])
    put_px(img, 23, 13, red[4])
    put_px(img, 24, 13, red[3])
    put_px(img, 25, 13, red[2])
    put_px(img, 26, 13, red[0])
    put_px(img, 24, 14, red[3])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-pack-drum": draw_pack_drum(),
        "fa-camp-straw-food-safe": draw_straw_food_safe(),
    }

    for sprite_id, img in sprites.items():
        validate_image(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()