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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def is_border(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def wrap_angle(a):
    while a > math.pi:
        a -= 2.0 * math.pi
    while a < -math.pi:
        a += 2.0 * math.pi
    return a


def draw_sunflower_bread_mold():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ink = PAL["ink"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    wood = PAL["wood"]

    # 1. Soft opaque contact shadow under the lacquer board (shifted bottom-right)
    for y in range(10, 16):
        for x in range(2, 31):
            d_outer = ((x - 16.0) / 14.2) ** 2 + ((y - 9.8) / 5.7) ** 2
            d_inner = ((x - 15.8) / 13.4) ** 2 + ((y - 9.5) / 5.2) ** 2
            if d_inner <= 1.0:
                put(img, x, y, ink[0])
            elif d_outer <= 1.0:
                put(img, x, y, ink[1])

    # 2. Round red-lacquer board (3/4 top plane + 2px turned front face)
    board_top = set()
    board_mask = set()
    for y in range(h):
        for x in range(w):
            if ((x - 15.5) / 13.8) ** 2 + ((y - 6.8) / 5.45) ** 2 <= 1.0:
                board_top.add((x, y))
                board_mask.add((x, y))
            elif ((x - 15.5) / 13.8) ** 2 + ((y - 7.8) / 5.45) ** 2 <= 1.0:
                board_mask.add((x, y))
            elif ((x - 15.5) / 13.6) ** 2 + ((y - 8.75) / 5.45) ** 2 <= 1.0:
                board_mask.add((x, y))

    for (x, y) in board_mask:
        if is_border(board_mask, x, y):
            put(img, x, y, maple[0])
        elif (x, y) not in board_top:
            # Vertical front thickness of lacquer board
            if x < 10:
                col = maple[4] if (6 <= x <= 8 and y == 12) else maple[3]
            elif x < 19:
                col = maple[2]
            else:
                col = maple[1]
            put(img, x, y, col)
        else:
            # Top plane of lacquer board: glossy raised outer rim + dark recessed bed
            r_norm = math.hypot((x - 15.5) / 13.8, (y - 6.8) / 5.45)
            if r_norm > 0.80:
                if x + y * 2 < 26:
                    col = maple[5] if (r_norm > 0.86 and x < 13 and y < 6) else maple[4]
                elif x < 21:
                    col = maple[3]
                else:
                    col = maple[2]
            else:
                col = maple[2] if (x < 15 and y < 7) else maple[1]
            put(img, x, y, col)

    # 3. Ten thick pointed golden rice cakes circling the center
    cake_top = {}
    num_cakes = 10
    step_ang = 2.0 * math.pi / num_cakes
    for y in range(h):
        for x in range(w):
            nx = (x - 15.5) / 11.9
            ny = (y - 6.5) / 4.35
            r = math.hypot(nx, ny)
            ang = math.atan2(ny, nx)
            sec = int(round(ang / step_ang)) % num_cakes
            da = abs(wrap_angle(ang - sec * step_ang)) / (step_ang * 0.5)
            r_tip = 1.03 - 0.41 * (da ** 0.92)
            if 0.24 <= r <= r_tip:
                cake_top[(x, y)] = (sec, da, r, nx, ny)

    cake_mask = set(cake_top.keys())
    for (x, y) in list(cake_top.keys()):
        cake_mask.add((x, y + 1))
        if y >= 9:
            cake_mask.add((x, y + 2))

    # Drop shadow of cakes onto lacquer board
    for (x, y) in cake_mask:
        if (x + 1, y + 1) in board_top and (x + 1, y + 1) not in cake_mask:
            if not is_border(board_mask, x + 1, y + 1):
                put(img, x + 1, y + 1, maple[0])

    for (x, y) in cake_mask:
        if is_border(cake_mask, x, y):
            put(img, x, y, yellow[0])
        elif (x, y) not in cake_top:
            # Front 3D side wall of the thick pointed rice cakes
            if x < 13:
                put(img, x, y, yellow[2])
            else:
                put(img, x, y, yellow[1])
        else:
            sec, da, r, nx, ny = cake_top[(x, y)]
            # Crevice grooves between adjacent rice cakes
            seam = False
            for ox, oy in ((x + 1, y), (x, y + 1)):
                if (ox, oy) in cake_top and cake_top[(ox, oy)][0] != sec:
                    seam = True
                    break
            if seam:
                put(img, x, y, yellow[0] if r > 0.65 else yellow[1])
            else:
                g_light = -0.65 * nx - 0.75 * ny
                p_dome = (1.0 - 0.65 * da) - 0.30 * ((r - 0.60) ** 2)
                val = 0.54 + 0.30 * g_light + 0.30 * p_dome
                if val > 0.91:
                    col = yellow[5]
                elif val > 0.71:
                    col = yellow[4]
                elif val > 0.49:
                    col = yellow[3]
                else:
                    col = yellow[2]
                put(img, x, y, col)

    # 4. Raised brown center dome with sunflower seed-head stipple
    center_top = set()
    center_mask = set()
    for y in range(h):
        for x in range(w):
            if ((x - 15.5) / 4.3) ** 2 + ((y - 5.2) / 2.25) ** 2 <= 1.0:
                center_top.add((x, y))
                center_mask.add((x, y))
            elif ((x - 15.5) / 4.4) ** 2 + ((y - 5.9) / 2.3) ** 2 <= 1.0:
                center_mask.add((x, y))
            elif ((x - 15.5) / 4.5) ** 2 + ((y - 6.5) / 2.35) ** 2 <= 1.0:
                center_mask.add((x, y))

    # Subtle contact shadow from raised brown center onto inner ring of cakes
    for (x, y) in center_mask:
        sx, sy = x + 1, y + 1
        if (sx, sy) in cake_top and (sx, sy) not in center_mask and not is_border(cake_mask, sx, sy):
            put(img, sx, sy, yellow[1])

    for (x, y) in center_mask:
        if is_border(center_mask, x, y):
            put(img, x, y, wood[0])
        elif (x, y) not in center_top:
            # Raised vertical wall of brown center
            if x <= 14:
                put(img, x, y, wood[3])
            elif x <= 17:
                put(img, x, y, wood[2])
            else:
                put(img, x, y, wood[1])
        else:
            checker = (x + y) % 2 == 0
            if x <= 15 and y <= 5:
                col = wood[6] if checker else wood[4]
            elif x >= 17 and y >= 5:
                col = wood[3] if checker else wood[2]
            else:
                col = wood[5] if checker else wood[3]
            put(img, x, y, col)

    return img


def draw_kneeling_potter():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ink = PAL["ink"]
    fl = PAL["flagstone"]
    cr = PAL["cream"]
    br = PAL["brick"]

    # 1. Soft opaque contact shadow below square plinth
    for y in range(27, 31):
        for x in range(4, 29):
            if (y == 30 and (x == 4 or x == 28)) or (y == 27 and (x == 4 or x == 28)):
                continue
            if x in (4, 28) or y == 30:
                put(img, x, y, ink[1])
            else:
                put(img, x, y, ink[0])

    # 2. Square stone plinth in 3/4 view (foreshortened top plane y=20..25 + front face y=26..29)
    plinth_bounds = {
        20: (7, 24),
        21: (7, 24),
        22: (6, 25),
        23: (6, 25),
        24: (5, 26),
        25: (5, 26),
        26: (5, 26),
        27: (5, 26),
        28: (5, 26),
        29: (5, 26),
    }
    plinth_mask = {
        (x, y)
        for y, (x1, x2) in plinth_bounds.items()
        for x in range(x1, x2 + 1)
    }

    for (x, y) in plinth_mask:
        if is_border(plinth_mask, x, y):
            put(img, x, y, fl[0])
        elif y <= 24:
            # Top surface of square plinth
            x1, _ = plinth_bounds[y]
            if x == x1 + 1:
                put(img, x, y, fl[5])
            elif 8 <= x <= 23 and 22 <= y <= 24:
                put(img, x, y, fl[2])
            elif x < 16:
                put(img, x, y, fl[4])
            else:
                put(img, x, y, fl[3])
        elif y == 25:
            # Beveled front edge between top plane and front face
            if x <= 15:
                put(img, x, y, fl[5])
            elif x <= 21:
                put(img, x, y, fl[4])
            else:
                put(img, x, y, fl[3])
        elif y == 26:
            # Under-bevel shadow groove
            put(img, x, y, fl[2] if x < 15 else fl[1])
        else:
            # Carved front stone block face (y=27..28)
            if x == 15:
                put(img, x, y, fl[1])
            elif x <= 12:
                put(img, x, y, fl[4] if (7 <= x <= 9 and y == 27) else fl[3])
            elif x <= 19:
                put(img, x, y, fl[2])
            else:
                put(img, x, y, fl[1])

    # 3. Kneeling lower robe & folded knees resting on the plinth
    robe_mask = set()
    for y in range(18, 25):
        for x in range(8, 24):
            if y in (18, 19) and 9 <= x <= 22:
                robe_mask.add((x, y))
            elif 20 <= y <= 22 and 8 <= x <= 23:
                robe_mask.add((x, y))
            elif y == 23 and (8 <= x <= 14 or 17 <= x <= 23 or x in (15, 16)):
                robe_mask.add((x, y))
            elif y == 24 and (9 <= x <= 13 or 18 <= x <= 22):
                robe_mask.add((x, y))

    # Contact shadow of kneeling robe on plinth top
    for x in range(8, 24):
        put(img, x, 24, fl[1])
    hline(img, 14, 17, 24, fl[1])

    for (x, y) in robe_mask:
        if is_border(robe_mask, x, y):
            put(img, x, y, cr[0])
        else:
            # Left kneeling knee, central robe folds, right kneeling knee
            if x <= 13:
                if y <= 21 and x <= 12:
                    put(img, x, y, cr[5] if (x in (10, 11) and y == 20) else cr[4])
                else:
                    put(img, x, y, cr[3] if y <= 22 else cr[2])
            elif x <= 17:
                if x == 15:
                    put(img, x, y, cr[1])
                elif x == 16:
                    put(img, x, y, cr[3])
                else:
                    put(img, x, y, cr[2])
            else:
                if y <= 21 and x <= 20:
                    put(img, x, y, cr[4] if (x == 19 and y == 20) else cr[3])
                elif x <= 21 and y <= 22:
                    put(img, x, y, cr[2])
                else:
                    put(img, x, y, cr[1])

    # 4. Torso, shoulders, and bent elbows projecting beyond the robe
    upper_rows = {
        8: [(11, 20)],
        9: [(9, 22)],
        10: [(8, 23)],
        11: [(6, 25)],
        12: [(4, 27)],
        13: [(3, 28)],
        14: [(2, 29)],
        15: [(2, 10), (11, 20), (21, 29)],
        16: [(3, 10), (21, 28)],
        17: [(5, 10), (21, 26)],
        18: [(9, 22)],
    }
    upper_mask = set()
    for y, spans in upper_rows.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                upper_mask.add((x, y))

    for (x, y) in upper_mask:
        if is_border(upper_mask, x, y) and y < 18:
            put(img, x, y, cr[0])
        else:
            if x <= 8:
                # Left projecting bent elbow & sleeve
                if (x in (7, 8) and y in (13, 14)):
                    put(img, x, y, cr[1])  # inner elbow crook crease
                elif y <= 13:
                    put(img, x, y, cr[5] if y <= 12 else cr[4])
                elif y == 14:
                    put(img, x, y, cr[5] if x <= 5 else cr[4])
                elif y == 15:
                    put(img, x, y, cr[4] if x <= 6 else cr[3])
                else:
                    put(img, x, y, cr[2])
            elif x >= 23:
                # Right projecting bent elbow & sleeve
                if (x in (23, 24) and y in (13, 14)):
                    put(img, x, y, cr[1])  # inner elbow crook crease
                elif y <= 13:
                    put(img, x, y, cr[3])
                elif y == 14:
                    put(img, x, y, cr[3] if x <= 26 else cr[2])
                elif y == 15:
                    put(img, x, y, cr[2])
                else:
                    put(img, x, y, cr[1])
            else:
                # Central shoulders & crossed temple robe collar
                if (x == 13 and y == 10) or (x == 14 and y == 11) or (x == 18 and y == 10) or (x == 17 and y == 11):
                    put(img, x, y, cr[1])
                elif (x == 14 and y == 10) or (x == 15 and y == 11):
                    put(img, x, y, cr[5])
                elif x < 16:
                    put(img, x, y, cr[4] if y <= 11 else cr[3])
                else:
                    put(img, x, y, cr[3] if y <= 10 else cr[2])

    # 5. Broad terracotta clay bowl held at chest/lap height (x=9..22, y=12..19)
    bowl_mouth = set()
    bowl_mask = set()
    for y in range(12, 21):
        for x in range(9, 23):
            dm = ((x - 15.5) / 6.3) ** 2 + ((y - 14.2) / 2.25) ** 2
            db = ((x - 15.5) / 6.1) ** 2 + ((y - 15.3) / 4.4) ** 2
            if dm <= 1.0:
                bowl_mouth.add((x, y))
                bowl_mask.add((x, y))
            elif y >= 14 and db <= 1.0:
                bowl_mask.add((x, y))

    # Bowl shadow cast onto sandstone lap below
    for x in range(11, 21):
        if (x, 20) in robe_mask:
            put(img, x, 20, cr[1])

    for (x, y) in bowl_mask:
        if is_border(bowl_mask, x, y):
            put(img, x, y, br[0])
        elif (x, y) in bowl_mouth:
            d_in = ((x - 15.5) / 4.9) ** 2 + ((y - 14.1) / 1.35) ** 2
            if d_in <= 1.0:
                # Hollow interior: left wall in cast shadow, right inner wall catching top-left light
                if x <= 13:
                    put(img, x, y, br[1])
                elif x <= 15:
                    put(img, x, y, br[2])
                elif x <= 17:
                    put(img, x, y, br[3])
                elif x <= 19:
                    put(img, x, y, br[4])
                else:
                    put(img, x, y, br[5])
            else:
                # Thick rounded clay lip of open bowl
                if y >= 15:
                    put(img, x, y, br[6] if x <= 16 else br[5])
                else:
                    put(img, x, y, br[5] if x <= 15 else br[4])
        else:
            # Curved exterior terracotta belly
            if x <= 13 and y <= 17:
                put(img, x, y, br[6] if (x == 12 and y == 17) else br[5])
            elif x <= 16 and y <= 18:
                put(img, x, y, br[4])
            elif x <= 18 and y <= 18:
                put(img, x, y, br[3])
            else:
                put(img, x, y, br[2] if y <= 18 else br[1])

    # 6. Both sandstone hands cupping the broad clay bowl from left and right
    left_hand = {
        (8, 14), (9, 14), (10, 14),
        (7, 15), (8, 15), (9, 15), (10, 15),
        (7, 16), (8, 16), (9, 16), (10, 16), (11, 16),
        (7, 17), (8, 17), (9, 17), (10, 17), (11, 17),
        (8, 18), (9, 18), (10, 18), (11, 18),
        (9, 19), (10, 19), (11, 19),
    }
    for (x, y) in left_hand:
        if (x + 1, y) not in left_hand or (x, y + 1) not in left_hand or (y == 14 and (x, y - 1) not in left_hand):
            put(img, x, y, cr[0])
        elif y in (14, 15):
            put(img, x, y, cr[5])
        elif y == 16:
            put(img, x, y, cr[5] if x <= 9 else cr[4])
        elif y == 17:
            put(img, x, y, cr[2] if x >= 9 else cr[3])
        else:
            put(img, x, y, cr[4] if x <= 9 else cr[3])

    right_hand = {
        (21, 14), (22, 14), (23, 14),
        (21, 15), (22, 15), (23, 15), (24, 15),
        (20, 16), (21, 16), (22, 16), (23, 16), (24, 16),
        (20, 17), (21, 17), (22, 17), (23, 17), (24, 17),
        (20, 18), (21, 18), (22, 18), (23, 18),
        (20, 19), (21, 19), (22, 19),
    }
    for (x, y) in right_hand:
        if (x - 1, y) not in right_hand or (x, y + 1) not in right_hand or (y == 14 and (x, y - 1) not in right_hand):
            put(img, x, y, cr[0])
        elif y in (14, 15):
            put(img, x, y, cr[3])
        elif y == 16:
            put(img, x, y, cr[3] if x <= 22 else cr[2])
        elif y == 17:
            put(img, x, y, cr[1])
        else:
            put(img, x, y, cr[2])

    # 7. Potter's head in 3/4 top-down view (bowed gently toward the bowl)
    head_mask = set()
    for y in range(1, 11):
        for x in range(10, 22):
            if ((x - 15.5) / 4.8) ** 2 + ((y - 5.5) / 4.7) ** 2 <= 1.0:
                head_mask.add((x, y))
    # Carved sandstone ears
    for y in (5, 6, 7):
        head_mask.add((10, y))
        head_mask.add((21, y))

    for (x, y) in head_mask:
        if is_border(head_mask, x, y):
            put(img, x, y, cr[0])
        else:
            if y <= 4:
                # Visible rounded top plane of cranium
                if x <= 15 and y <= 3:
                    put(img, x, y, cr[6] if (x in (13, 14) and y == 2) else cr[5])
                elif x <= 17:
                    put(img, x, y, cr[4])
                else:
                    put(img, x, y, cr[3])
            elif y == 5:
                put(img, x, y, cr[4] if x <= 16 else cr[3])
            elif y == 6:
                # Serene downcast eyes looking at the clay bowl
                if x in (13, 14, 17, 18):
                    put(img, x, y, cr[1])
                elif x == 15:
                    put(img, x, y, cr[5])
                elif x < 13:
                    put(img, x, y, cr[4])
                else:
                    put(img, x, y, cr[3] if x == 16 else cr[2])
            elif y == 7:
                if x == 15:
                    put(img, x, y, cr[5])
                elif x < 15:
                    put(img, x, y, cr[4])
                elif x == 16:
                    put(img, x, y, cr[3])
                else:
                    put(img, x, y, cr[2])
            elif y == 8:
                if x in (15, 16):
                    put(img, x, y, cr[2])
                elif x < 15:
                    put(img, x, y, cr[4] if x == 13 else cr[3])
                else:
                    put(img, x, y, cr[2] if x <= 18 else cr[1])
            else:
                put(img, x, y, cr[3] if x <= 15 else cr[2])

    return img


def draw_fan_shell_censer():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ink = PAL["ink"]
    cha = PAL["cha"]
    ash = PAL["concrete"]

    # 1. Soft opaque ground contact shadow under censer and its three feet
    for y in range(24, 31):
        for x in range(4, 28):
            d_out = ((x - 15.8) / 11.4) ** 2 + ((y - 26.8) / 3.2) ** 2
            d_in = ((x - 15.6) / 10.2) ** 2 + ((y - 26.7) / 2.6) ** 2
            if d_in <= 1.0:
                put(img, x, y, ink[0])
            elif d_out <= 1.0:
                put(img, x, y, ink[1])
    for fx1, fx2, fy in ((6, 9, 28), (14, 17, 29), (22, 25, 28)):
        hline(img, fx1, fx2, fy, ink[0])
        hline(img, fx1 - 1, fx2 + 1, fy + 1, ink[1])
        hline(img, fx1, fx2, fy + 1, ink[0])

    # 2. Upright ribbed back scallop shell valve forming a 7-lobed bronze fan
    fan_info = {}
    for y in range(1, 18):
        for x in range(2, 30):
            dx = x - 15.5
            dy = 16.5 - y
            if dy < 0:
                continue
            phi = math.atan2(dx, max(dy, 0.01))
            u = phi / 1.18
            v = (u + 1.0) * 0.5
            lobe_phase = (v * 7.0) % 1.0
            bump = math.sin(math.pi * lobe_phase)
            r_fan = math.hypot(dx / 13.0, dy / 13.8)
            r_max = 0.89 + 0.11 * bump
            in_main = abs(phi) <= 1.18 and r_fan <= r_max
            in_ears = dy <= 2.7 and abs(dx) <= 7.6
            if in_main or in_ears:
                fan_info[(x, y)] = (lobe_phase, r_fan, dy, dx, in_ears and not in_main)

    fan_mask = set(fan_info.keys())
    for (x, y), (lobe_phase, r_fan, dy, dx, is_ear) in fan_info.items():
        if is_border(fan_mask, x, y):
            put(img, x, y, cha[0])
        elif (x, y - 1) not in fan_mask or is_border(fan_mask, x, y - 1):
            # Visible 3/4 top rim thickness along scalloped upright fan arc
            if x <= 17:
                put(img, x, y, cha[7] if 0.25 <= lobe_phase <= 0.75 else cha[6])
            else:
                put(img, x, y, cha[5] if 0.25 <= lobe_phase <= 0.75 else cha[4])
        elif is_ear:
            put(img, x, y, cha[5] if dx < 0 else cha[3])
        else:
            # 7 radiating 3D scallop ribs fanning upward from the hinge
            if r_fan > 0.20 and (lobe_phase < 0.13 or lobe_phase > 0.87):
                base_idx = 2 if x <= 18 else 1
            elif lobe_phase < 0.52:
                base_idx = 6 if x <= 13 else (5 if x <= 21 else 4)
            else:
                base_idx = 4 if x <= 14 else (3 if x <= 21 else 2)
            if dy <= 2.8:
                base_idx = max(1, base_idx - 2)
            elif dy <= 4.8:
                base_idx = max(1, base_idx - 1)
            put(img, x, y, cha[base_idx])

    # 3. Left and right low bronze feet (drawn under lower shell corners so they emerge below)
    def draw_bronze_foot(x1, x2, y1, y2, shade_bias):
        fmask = {(x, y) for y in range(y1, y2 + 1) for x in range(x1, x2 + 1)}
        fmask.discard((x1, y2))
        fmask.discard((x2, y2))
        for (fx, fy) in fmask:
            if is_border(fmask, fx, fy):
                put(img, fx, fy, cha[0])
            elif fx == x1 + 1:
                put(img, fx, fy, cha[min(7, 5 + shade_bias)])
            else:
                put(img, fx, fy, cha[max(1, 3 + shade_bias)])

    draw_bronze_foot(6, 9, 23, 28, 1)
    draw_bronze_foot(22, 25, 23, 28, -1)

    # 4. Shallow front scallop shell half (3/4 top plane + ribbed front belly)
    lower_top = {}
    for y in range(15, 24):
        for x in range(2, 30):
            dx = x - 15.5
            dy_fwd = max(0.2, y - 14.6)
            psi = math.atan2(dx, dy_fwd * 1.82)
            v2 = (psi / 1.22 + 1.0) * 0.5
            lp2 = (v2 * 7.0) % 1.0
            bump2 = math.sin(math.pi * lp2)
            r_h = math.hypot(dx / 13.4, (y - 14.6) / 8.0)
            r2_max = 0.90 + 0.10 * bump2
            in_fan = abs(psi) <= 1.22 and r_h <= r2_max
            in_hinge = y <= 17 and abs(dx) <= 7.6
            if in_fan or in_hinge:
                lower_top[(x, y)] = (lp2, bump2, r_h, dx)

    lower_mask = set(lower_top.keys())
    lower_lobe_map = {k: v[0] for k, v in lower_top.items()}
    for (x, y), (lp2, _, _, dx) in list(lower_top.items()):
        for drop in (1, 2, 3):
            if drop == 3 and abs(dx) > 11.2:
                continue
            ny = y + drop
            lower_mask.add((x, ny))
            if (x, ny) not in lower_lobe_map:
                lower_lobe_map[(x, ny)] = lp2

    for (x, y) in lower_mask:
        if is_border(lower_mask, x, y):
            put(img, x, y, cha[0])
        elif y == 15:
            # Deep bronze hinge crease separating upright fan from horizontal front half
            put(img, x, y, cha[0] if 8 <= x <= 23 else cha[1])
        elif (x, y) not in lower_top:
            # Curved ribbed front face of shallow lower bronze shell
            lp2 = lower_lobe_map[(x, y)]
            if lp2 < 0.14 or lp2 > 0.86:
                put(img, x, y, cha[2] if x < 16 else cha[1])
            elif x <= 11:
                put(img, x, y, cha[6] if lp2 < 0.52 else cha[5])
            elif x <= 18:
                put(img, x, y, cha[5] if lp2 < 0.45 else cha[3])
            else:
                put(img, x, y, cha[3] if lp2 < 0.45 else cha[2])
        else:
            # Top scalloped bronze lip around the ash basin
            lp2, _, _, _ = lower_top[(x, y)]
            if x <= 16:
                put(img, x, y, cha[7] if (0.3 <= lp2 <= 0.7 and y >= 19) else cha[6])
            elif x <= 22:
                put(img, x, y, cha[5])
            else:
                put(img, x, y, cha[4])

    # Third low bronze foot centered in front below the shell belly
    draw_bronze_foot(14, 17, 25, 29, 0)

    # 5. Shallow powdery incense ash bed filling the horizontal front shell half
    ash_mask = set()
    for (x, y), (lp2, bump2, r_h, dx) in lower_top.items():
        if 16 <= y <= 21 and r_h <= (0.74 + 0.04 * bump2) and not is_border(lower_mask, x, y):
            if not is_border(lower_mask, x - 1, y) and not is_border(lower_mask, x + 1, y):
                ash_mask.add((x, y))

    for (x, y) in ash_mask:
        if is_border(ash_mask, x, y):
            # Darkest shade of ash's own ramp outlines the ash material inside the basin
            put(img, x, y, ash[0])
        else:
            # Soft mounded temple incense ash lit from top-left with subtle grain
            d_mound = math.hypot((x - 13.5) / 6.5, (y - 18.2) / 2.0)
            if (x, y) in ((14, 18), (18, 19)):
                put(img, x, y, ash[2])  # spent incense ash flecks
            elif d_mound < 0.55:
                put(img, x, y, ash[6] if (x + y) % 3 != 0 else ash[5])
            elif d_mound < 0.95 and x < 19:
                put(img, x, y, ash[5] if (x + y) % 2 == 0 else ash[4])
            elif x < 21:
                put(img, x, y, ash[4])
            else:
                put(img, x, y, ash[3])

    return img


def verify_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to ensure PIL drawing module availability per contract
    _ = ImageDraw.Draw

    sprites = [
        ("fa-temple-sunflower-bread-mold", (32, 16), draw_sunflower_bread_mold()),
        ("fa-temple-kneeling-potter", (32, 32), draw_kneeling_potter()),
        ("fa-temple-fan-shell-censer", (32, 32), draw_fan_shell_censer()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()