import math
import os
import pathlib
import random
import sys
from PIL import Image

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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def draw_footlocker():
    """fa-harbor-knotwork-footlocker: 32x32 semicircular sea-green locker with half-moon lid and 3-scallop cream rope."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    teal = RAMPS["teal"]
    cream = RAMPS["cream"]
    steel = RAMPS["steel"]
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]

    lid_front = {}
    for x in range(2, 30):
        nx = (x - 15.5) / 13.8
        lid_front[x] = int(round(5.0 + 9.5 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    body_bot = {}
    for x in range(3, 29):
        bnx = (x - 15.5) / 12.8
        body_bot[x] = int(round(5.5 + 9.0 * math.sqrt(max(0.0, 1.0 - bnx * bnx)))) + 12

    # 1. Soft opaque contact shadow under semicircular base (shifted slightly bottom-right)
    for x in range(4, 30):
        snx = (x - 16.2) / 13.0
        if abs(snx) <= 1.0:
            sy = int(round(6.0 + 9.0 * math.sqrt(max(0.0, 1.0 - snx * snx)))) + 12
            put(img, x, sy + 1, ink[0])
            if 7 <= x <= 26:
                put(img, x, sy + 2, pave[0])

    # 2. Curved sea-green body wall
    for x in range(3, 29):
        y_top = lid_front[x] + 1
        y_bot = body_bot[x]
        for y in range(y_top, y_bot + 1):
            if x == 3 or x == 28 or y == y_bot:
                col = teal[0]
            elif y == y_top:
                col = teal[1] if x < 16 else teal[0]
            elif y == y_bot - 1:
                # Base plinth trim
                if x < 7:
                    col = teal[3]
                elif x < 12:
                    col = teal[4]
                elif x < 19:
                    col = teal[3]
                elif x < 24:
                    col = teal[2]
                else:
                    col = teal[1]
            elif y == y_bot - 2:
                col = teal[1] if x < 18 else teal[0]
            else:
                # Smooth cylindrical top-left lighting across curved front
                if x <= 5:
                    col = teal[3]
                elif x <= 10:
                    col = teal[5] if (7 <= x <= 8 and y <= y_top + 3) else teal[4]
                elif x <= 17:
                    col = teal[3]
                elif x <= 23:
                    col = teal[2]
                else:
                    col = teal[1]

                # Subtle vertical stave joints
                if x == 9 and y > y_top + 1:
                    col = teal[3]
                elif x == 15 and y > y_top + 1:
                    col = teal[2]
                elif x == 21 and y > y_top + 1:
                    col = teal[1]
            put(img, x, y, col)

    # 3. Flat half-moon lid (top plane ~41% of object height)
    for x in range(2, 30):
        yf = lid_front[x]
        y_start = 6 if (x == 2 or x == 29) else 5
        for y in range(y_start, yf + 1):
            if y == y_start or y == yf or x == 2 or x == 29:
                col = teal[0]
            elif (x == 3 or x == 28) and y == 5:
                col = teal[0]
            elif y == yf - 1:
                # Curved front lip highlight bevel
                if x <= 13:
                    col = teal[5]
                elif x <= 21:
                    col = teal[4]
                elif x <= 26:
                    col = teal[3]
                else:
                    col = teal[2]
            elif y == 6:
                col = teal[5] if x <= 15 else teal[4]
            else:
                # Flat half-moon plank surface
                if x + y <= 23:
                    col = teal[4]
                elif x <= 23:
                    col = teal[3]
                else:
                    col = teal[2]

                # Horizontal plank grain seams on flat lid
                if y == 8 and 5 <= x <= 25 and x != 13:
                    col = teal[3] if x <= 14 else teal[2]
                elif y == 11 and 7 <= x <= 23 and x != 17:
                    col = teal[3] if x <= 13 else teal[2]
            put(img, x, y, col)

    # Small steel hinges along straight back edge of half-moon lid
    for hx in (7, 23):
        put(img, hx, 5, steel[0])
        put(img, hx + 1, 5, steel[0])
        put(img, hx, 6, steel[5])
        put(img, hx + 1, 6, steel[3])
        put(img, hx, 7, steel[1])
        put(img, hx + 1, 7, steel[0])

    # Small recessed clasp plate at front lip center
    put(img, 15, 14, steel[5])
    put(img, 16, 14, steel[3])
    put(img, 15, 15, steel[0])
    put(img, 16, 15, steel[0])

    # 4. One thick cream rope threaded into three deep scallops across curved front
    # Map each column x in 4..27 to (y_core_top, y_core_bot)
    rope_spans = {
        # Scallop 1 (left, foreshortened)
        4: (12, 13),
        5: (14, 16),
        6: (17, 18),
        7: (19, 20),
        8: (19, 20),
        9: (18, 19),
        10: (16, 17),
        # Grommet peak 1 -> Scallop 2 (broad front center)
        11: (15, 16),
        12: (17, 18),
        13: (19, 20),
        14: (21, 22),
        15: (22, 23),
        16: (22, 23),
        17: (21, 22),
        18: (19, 20),
        19: (17, 18),
        # Grommet peak 2 -> Scallop 3 (right, foreshortened)
        20: (15, 16),
        21: (16, 17),
        22: (18, 19),
        23: (19, 20),
        24: (19, 20),
        25: (17, 18),
        26: (14, 16),
        27: (12, 13),
    }

    rope_core = set()
    for rx, (ry1, ry2) in rope_spans.items():
        for ry in range(ry1, ry2 + 1):
            rope_core.add((rx, ry))

    # Cast shadow on sea-green wall beneath scallops
    for rx, (ry1, ry2) in rope_spans.items():
        sy = ry2 + 2
        if sy < body_bot[rx]:
            put(img, rx, sy, teal[0] if rx >= 14 else teal[1])

    # Cream[0] outline around the thick cream rope
    for rx, ry in rope_core:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx_p, ny_p = rx + dx, ry + dy
            if (nx_p, ny_p) not in rope_core:
                if 3 < nx_p < 28 and lid_front[nx_p] < ny_p < body_bot[nx_p]:
                    put(img, nx_p, ny_p, cream[0])

    # Twisted cream rope core strands
    for rx, (ry1, ry2) in rope_spans.items():
        twist = (rx % 2 == 0)
        for idx, ry in enumerate(range(ry1, ry2 + 1)):
            if idx == 0:
                if rx < 12:
                    col = cream[6] if twist else cream[5]
                elif rx < 21:
                    col = cream[6] if twist else cream[4]
                else:
                    col = cream[5] if twist else cream[3]
            else:
                if rx < 14:
                    col = cream[4] if twist else cream[3]
                elif rx < 22:
                    col = cream[3] if twist else cream[2]
                else:
                    col = cream[2] if twist else cream[1]
            put(img, rx, ry, col)

    # Dark metal eyelets / grommets where the continuous rope threads into the chest
    for gx, gy in ((4, 11), (11, 14), (20, 14), (27, 11)):
        put(img, gx, gy, steel[0])
        put(img, gx, gy + 1, cream[6] if gx < 18 else cream[4])

    return img


def draw_lunch_carrier():
    """fa-harbor-ferry-lunch-carrier: 32x32 3 nested shallow oval tins, high wooden handle, cream lids, tar black & copper bands."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cream = RAMPS["cream"]
    kuro = RAMPS["kuro"]
    orange = RAMPS["orange"]
    wood = RAMPS["wood"]
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]

    # 1. Oval contact shadow under bottom tin
    for y in range(26, 31):
        for x in range(5, 28):
            dx = (x - 16.0) / 10.8
            dy = (y - 27.6) / 2.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, ink[0] if d < 0.72 else pave[0])

    # Precompute 3/4 oval front curve offsets
    tin_dy = {}
    for x in range(6, 26):
        nx = (x - 15.5) / 10.0
        tin_dy[x] = int(round(3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    lid_dy = {}
    for x in range(5, 27):
        nx = (x - 15.5) / 11.0
        lid_dy[x] = int(round(3.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    def tar_shade(x):
        if x == 6 or x == 25:
            return kuro[0]
        if x in (8, 9):
            return kuro[5]
        if x in (7, 10, 11):
            return kuro[4]
        if x <= 15:
            return kuro[3]
        if x <= 20:
            return kuro[2]
        return kuro[1]

    def copper_shade(x, is_bottom_edge=False):
        if x == 6 or x == 25 or is_bottom_edge:
            return orange[0]
        if x in (8, 9):
            return orange[5]
        if x in (7, 10, 11):
            return orange[4]
        if x <= 16:
            return orange[3]
        if x <= 21:
            return orange[2]
        return orange[1]

    def cream_rim_shade(x):
        if x == 5 or x == 26:
            return cream[0]
        if 7 <= x <= 11:
            return cream[6]
        if x <= 16:
            return cream[5]
        if x <= 21:
            return cream[4]
        return cream[2]

    # 2. Draw stacked shallow oval tins (from bottom Tin 3 up to Tin 1) so nesting overlaps naturally
    # Base row offsets at sides (where dy=0); center adds +4
    # Tin 1 body: rows 11..14 (+dy -> 15..18 at center)
    # Tin 2 lid:  row  15     (+lid_dy -> 19 at center)
    # Tin 2 body: rows 16..19 (+dy -> 20..23 at center)
    # Tin 3 lid:  row  20     (+lid_dy -> 24 at center)
    # Tin 3 body: rows 21..25 (+dy -> 25..29 at center, row 25 is dark copper bottom outline)

    # Tin 3 body (tar black band + copper band)
    for x in range(6, 26):
        dy = tin_dy[x]
        put(img, x, 21 + dy, kuro[0] if x >= 18 else tar_shade(x))
        put(img, x, 22 + dy, tar_shade(x))
        put(img, x, 23 + dy, copper_shade(x))
        put(img, x, 24 + dy, copper_shade(x))
        put(img, x, 25 + dy, orange[0])

    # Tin 3 protruding cream lid rim
    for x in range(5, 27):
        dy = lid_dy[x]
        put(img, x, 20 + dy, cream_rim_shade(x))
        if x == 5 or x == 26:
            put(img, x, 19 + dy, cream[0])

    # Tin 2 body (tar black band + copper band)
    for x in range(6, 26):
        dy = tin_dy[x]
        put(img, x, 16 + dy, kuro[0] if x >= 18 else tar_shade(x))
        put(img, x, 17 + dy, tar_shade(x))
        put(img, x, 18 + dy, copper_shade(x))
        put(img, x, 19 + dy, copper_shade(x))

    # Tin 2 protruding cream lid rim
    for x in range(5, 27):
        dy = lid_dy[x]
        put(img, x, 15 + dy, cream_rim_shade(x))
        if x == 5 or x == 26:
            put(img, x, 14 + dy, cream[0])

    # Tin 1 body (tar black band + copper band)
    for x in range(6, 26):
        dy = tin_dy[x]
        put(img, x, 11 + dy, kuro[0])
        put(img, x, 12 + dy, tar_shade(x))
        put(img, x, 13 + dy, copper_shade(x))
        put(img, x, 14 + dy, copper_shade(x))

    # 3. Top Tin full 3/4 oval cream lid (y = 7..14)
    cx, cy = 15.5, 10.6
    rx_o, ry_o = 10.8, 3.8
    for y in range(6, 16):
        for x in range(5, 27):
            nx = (x - cx) / rx_o
            ny = (y - cy) / ry_o
            d = nx * nx + ny * ny
            if d <= 1.0:
                # Check if boundary pixel of the lid ellipse
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    enx = (x + ox - cx) / rx_o
                    eny = (y + oy - cy) / ry_o
                    if enx * enx + eny * eny > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    col = cream[0]
                elif d > 0.60:
                    # Raised rolled outer lid rim
                    if nx + ny < -0.2:
                        col = cream[6]
                    elif nx + ny < 0.45:
                        col = cream[5]
                    else:
                        col = cream[3]
                elif 0.44 <= d <= 0.60:
                    # Stepped inner recess ring
                    col = cream[3] if (nx + ny < 0.1) else cream[5]
                else:
                    # Inner flat cream lid top plane
                    if nx + ny < -0.15:
                        col = cream[5]
                    elif nx + ny < 0.35:
                        col = cream[4]
                    else:
                        col = cream[3]
                put(img, x, y, col)

    # 4. Single high wooden handle clamping the sides and arching high over top lid
    # Left upright wooden side post (x = 3..5, y = 4..25)
    for y in range(4, 26):
        put(img, 3, y, wood[0])
        put(img, 4, y, wood[5] if y < 16 else wood[4])
        put(img, 5, y, wood[0] if y > 5 else wood[3])
    hline(img, 3, 5, 25, wood[0])

    # Right upright wooden side post (x = 26..28, y = 4..25)
    for y in range(4, 26):
        put(img, 26, y, wood[0])
        put(img, 27, y, wood[3] if y < 16 else wood[2])
        put(img, 28, y, wood[0])
    hline(img, 26, 28, 25, wood[0])

    # Copper rivets fastening wooden uprights to the carrier frame
    for ry in (11, 22):
        put(img, 4, ry, orange[5])
        put(img, 27, ry, orange[3])

    # High wooden arch shoulders (y = 2..5) & turned central wooden grip (y = 1..4)
    # Note: y = 5..6 across x = 6..25 stays completely transparent air gap beneath handle
    for x in range(4, 28):
        if x in (4, 5):
            put(img, x, 3, wood[0])
            put(img, x, 4, wood[5])
            if x == 5:
                put(img, x, 5, wood[0])
        elif x in (26, 27):
            put(img, x, 3, wood[0])
            put(img, x, 4, wood[3])
            if x == 26:
                put(img, x, 5, wood[0])
        elif 6 <= x <= 10:
            put(img, x, 2, wood[0])
            put(img, x, 3, wood[5])
            put(img, x, 4, wood[0])
        elif 21 <= x <= 25:
            put(img, x, 2, wood[0])
            put(img, x, 3, wood[3])
            put(img, x, 4, wood[0])
        else:
            # Thicker turned wooden handle grip in center (x = 11..20, y = 1..4)
            put(img, x, 1, wood[0])
            if x in (11, 20):
                put(img, x, 2, wood[3])
                put(img, x, 3, wood[2])
            else:
                put(img, x, 2, wood[6] if x <= 16 else wood[5])
                put(img, x, 3, wood[4] if x <= 16 else wood[3])
            put(img, x, 4, wood[0])

    return img


def draw_rudder_coat_stand():
    """fa-harbor-rudder-coat-stand: 32x48 broad blue rudder blade in forked oak foot, ochre coat on projecting tiller & folded sleeve."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    blue = RAMPS["blue"]
    wood = RAMPS["wood"]
    yellow = RAMPS["yellow"]
    steel = RAMPS["steel"]
    ink = RAMPS["ink"]
    pave = RAMPS["pavement"]

    # 1. Grounded contact shadow beneath the forked oak foot (two front lobes + rear bridge)
    for y in range(40, 47):
        for x in range(3, 29):
            dl = ((x - 7.0) / 4.8) ** 2 + ((y - 44.6) / 1.8) ** 2
            dr = ((x - 23.2) / 4.8) ** 2 + ((y - 44.6) / 1.8) ** 2
            dc = ((x - 15.0) / 6.5) ** 2 + ((y - 41.2) / 1.8) ** 2
            d = min(dl, dr, dc)
            if d <= 1.0:
                put(img, x, y, ink[0] if d < 0.68 else pave[0])

    # 2. Rear oak socket collar behind the rudder blade (3/4 top plane of oak block)
    for y in range(34, 39):
        for x in range(8, 22):
            if y == 34 or x == 8 or x == 21:
                col = wood[0]
            elif y == 35:
                col = wood[5] if x <= 14 else wood[4]
            else:
                col = wood[4] if x <= 14 else wood[3]
            put(img, x, y, col)

    # 3. Broad blue rudder blade standing upright (y = 3..39)
    # Rudder stock / head post (x = 7..13, y = 3..12) with visible 3/4 top plane cap
    for y in range(3, 13):
        for x in range(7, 14):
            if y == 3 or x == 7 or x == 13:
                col = blue[0]
            elif y == 4:
                col = blue[5]
            elif y == 5:
                col = blue[5] if x <= 10 else blue[4]
            elif y == 6 and 8 <= x <= 12:
                col = blue[2]
            else:
                # 3/4 left thickness bevel at x=8..9, corner highlight at x=10, front face x=11..12
                if x in (8, 9):
                    col = blue[4]
                elif x == 10:
                    col = blue[5]
                else:
                    col = blue[3]
            put(img, x, y, col)

    # Broad flared lower rudder blade (y = 12..39, x = 6..22)
    r_right = {}
    for y in range(12, 40):
        if y == 12:
            r_right[y] = 15
        elif y == 13:
            r_right[y] = 18
        elif y == 14:
            r_right[y] = 20
        elif y == 15:
            r_right[y] = 21
        elif y <= 35:
            r_right[y] = 22
        elif y == 36:
            r_right[y] = 21
        elif y == 37:
            r_right[y] = 19
        else:
            r_right[y] = 17

    for y in range(12, 40):
        xr = r_right[y]
        for x in range(6, xr + 1):
            if x == 6 or x == xr or y == 39:
                col = blue[0]
            elif y == 12 and x >= 13:
                col = blue[0]
            elif (y == 13 and x >= 15) or (y == 14 and x >= 18) or (y == 15 and x >= 20):
                col = blue[0] if x == xr else blue[5]
            elif (y == 14 and 14 <= x <= 17) or (y == 15 and 17 <= x <= 19) or (y == 16 and 19 <= x <= 21):
                # 3/4 top bevel along flared rudder shoulder
                col = blue[5] if x <= 18 else blue[4]
            elif x in (7, 8):
                # 3/4 thick leading-edge plane of wooden rudder
                col = blue[4] if y < 32 else blue[3]
            elif x == 9:
                col = blue[5] if y < 26 else blue[4]
            else:
                # Broad front blade face with top-left lighting and vertical plank seams
                if x + (y // 2) < 23:
                    col = blue[3]
                elif x < 19 and y < 34:
                    col = blue[2]
                else:
                    col = blue[1]

                # Vertical rudder plank join lines
                if x == 13 and y > 13:
                    col = blue[2] if y < 26 else blue[1]
                elif x == 17 and y > 15:
                    col = blue[1]
            put(img, x, y, col)

    # Iron pintle straps on the rudder blade (upper at y=15..16, lower at y=31..32)
    for sy, sx_end in ((15, 15), (31, 16)):
        # Pintle pin knuckle on left edge
        put(img, 5, sy, steel[0])
        put(img, 5, sy + 1, steel[4])
        put(img, 5, sy + 2, steel[0])
        for sx in range(6, sx_end + 1):
            if sx == 6 or sx == sx_end:
                put(img, sx, sy, steel[0])
                put(img, sx, sy + 1, steel[0])
            else:
                put(img, sx, sy, steel[5] if sx in (10, 13) else steel[4])
                put(img, sx, sy + 1, steel[1])

    # 4. Forked oak foot in front (clamping the rudder base and splaying into two thick 3/4 oak prongs)
    # Central front clamping beam (x = 9..20, y = 37..40)
    for x in range(9, 21):
        put(img, x, 37, wood[0])
        put(img, x, 38, wood[5] if x <= 14 else wood[4])
        put(img, x, 39, wood[3] if x <= 14 else wood[2])
        if 12 <= x <= 17:
            put(img, x, 40, wood[0])

    # Left splayed fork prong (sweeping forward-left from x=8..12, y=38 to x=3..9, y=45)
    left_prong = [
        (38, 7, 12),
        (39, 6, 12),
        (40, 5, 11),
        (41, 4, 11),
        (42, 3, 10),
        (43, 3, 9),
        (44, 3, 9),
        (45, 4, 8),
    ]
    for py, x1, x2 in left_prong:
        for px in range(x1, x2 + 1):
            if px == x1 or px == x2 or py == 45 or (py == 38 and px <= 8):
                col = wood[0]
            elif py <= 41:
                # 3/4 lit top plane of left oak fork leg
                if px <= x1 + 2:
                    col = wood[6]
                elif px <= x2 - 2:
                    col = wood[5]
                else:
                    col = wood[4]
            elif py == 42:
                col = wood[5] if px <= x1 + 3 else wood[3]
            elif py == 43:
                col = wood[3] if px <= x1 + 3 else wood[2]
            else:
                col = wood[2] if px <= x1 + 2 else wood[1]
            put(img, px, py, col)

    # Right splayed fork prong (sweeping forward-right from x=17..22, y=38 to x=20..26, y=45)
    right_prong = [
        (38, 17, 22),
        (39, 17, 23),
        (40, 18, 24),
        (41, 18, 25),
        (42, 19, 26),
        (43, 20, 26),
        (44, 20, 26),
        (45, 21, 25),
    ]
    for py, x1, x2 in right_prong:
        for px in range(x1, x2 + 1):
            if px == x1 or px == x2 or py == 45 or (py == 38 and px >= 21):
                col = wood[0]
            elif py <= 41:
                # 3/4 lit top plane of right oak fork leg
                if px <= x1 + 2:
                    col = wood[5]
                elif px <= x2 - 2:
                    col = wood[4]
                else:
                    col = wood[3]
            elif py == 42:
                col = wood[4] if px <= x1 + 3 else wood[2]
            elif py == 43:
                col = wood[2] if px <= x1 + 3 else wood[1]
            else:
                col = wood[1]
            put(img, px, py, col)

    # 5. Projecting wooden tiller slotting through rudder stock and jutting out right (x = 4..29)
    # Short rear tenon stub behind rudder post (x = 4..6, y = 6..9)
    for tx in range(4, 7):
        put(img, tx, 6, wood[0])
        put(img, tx, 7, wood[0] if tx == 4 else wood[5])
        put(img, tx, 8, wood[0] if tx == 4 else wood[3])
        put(img, tx, 9, wood[0])

    # Main projecting tiller arm jutting forward-right (x = 11..29)
    for tx in range(11, 30):
        if tx <= 14:
            ty = 7
        elif tx <= 20:
            ty = 8
        elif tx <= 25:
            ty = 9
        else:
            ty = 8  # Turned upward-curving tiller tip

        if tx == 29:
            vline(img, tx, ty, ty + 3, wood[0])
        else:
            put(img, tx, ty, wood[0])
            put(img, tx, ty + 1, wood[6] if tx >= 25 else wood[5])
            put(img, tx, ty + 2, wood[4] if tx >= 25 else wood[3])
            put(img, tx, ty + 3, wood[0])
    # Dark mortise socket crease on rudder post
    vline(img, 11, 7, 10, wood[0])

    # 6. Ochre coat draped over the projecting tiller, with one sleeve folded across the blue blade
    # First cast dark blue shadows onto the rudder blade behind coat & beneath folded sleeve
    for sy in range(13, 29):
        if 16 < r_right.get(sy, 0):
            put(img, 16, sy, blue[0])
    for sx in range(8, 18):
        put(img, sx, 23, blue[0])
        if sx >= 10:
            put(img, sx, 24, blue[1])

    # Draped top shoulders & collar over the tiller (x = 14..24, y = 6..13) + hanging right coat skirt (x = 17..26, y = 12..31)
    coat_spans = {
        6: (15, 20),
        7: (14, 23),
        8: (14, 24),
        9: (14, 25),
        10: (14, 25),
        11: (15, 25),
        12: (16, 25),
        13: (17, 25),
        14: (17, 26),
        15: (17, 26),
        16: (17, 26),
        17: (17, 26),
        18: (17, 26),
        19: (17, 26),
        20: (17, 26),
        21: (17, 26),
        22: (17, 26),
        23: (17, 26),
        24: (17, 26),
        25: (17, 26),
        26: (17, 26),
        27: (17, 26),
        28: (17, 26),
        29: (19, 26),
        30: (21, 25),
        31: (22, 25),
    }

    coat_pixels = set()
    for cy_p, (cx1, cx2) in coat_spans.items():
        for cx_p in range(cx1, cx2 + 1):
            coat_pixels.add((cx_p, cy_p))

    for cx_p, cy_p in coat_pixels:
        is_border = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (cx_p + ox, cy_p + oy) not in coat_pixels:
                is_border = True
                break
        if is_border:
            col = yellow[0]
        elif cy_p <= 12:
            # Rounded 3/4 top plane of coat collar & shoulders draped over the tiller
            if cy_p <= 8 and cx_p <= 19:
                col = yellow[5]
            elif cy_p == 9 and 16 <= cx_p <= 19:
                col = yellow[2]  # Collar fold crease
            elif cx_p <= 21 and cy_p <= 10:
                col = yellow[5] if cx_p <= 18 else yellow[4]
            else:
                col = yellow[4] if cx_p <= 21 else yellow[3]
        else:
            # Hanging harbor coat body with lapel, buttons, and heavy vertical cloth folds
            if cx_p == 18:
                col = yellow[4]
            elif cx_p == 19:
                col = yellow[0] if cy_p in (16, 20, 24) else yellow[2]
            elif cx_p in (20, 21):
                col = yellow[4] if (cx_p == 20 and cy_p < 24) else yellow[3]
            elif cx_p == 22:
                col = yellow[1]  # Deep drapery valley
            elif cx_p == 23:
                col = yellow[3]
            elif cx_p == 24:
                col = yellow[2]
            else:
                col = yellow[1]
        put(img, cx_p, cy_p, col)

    # One ochre sleeve dropping from shoulder/elbow (x = 17..21, y = 13..20) and folded across the blue blade (x = 8..20, y = 18..22)
    sleeve_pixels = set()
    # Upper arm & elbow bend
    for sy in range(12, 19):
        for sx in range(17, 22):
            sleeve_pixels.add((sx, sy))
    # Forearm & turned cuff folded horizontally across the broad blue rudder blade
    for sy in range(18, 23):
        x_end = 21 if sy <= 20 else (20 if sy == 21 else 19)
        for sx in range(8, x_end + 1):
            sleeve_pixels.add((sx, sy))

    for sx, sy in sleeve_pixels:
        # Outline outer sleeve boundary, while blending seamlessly at shoulder (sy <= 14, sx >= 18)
        is_shoulder_join = (sy <= 14 and sx >= 18)
        is_edge = False
        if not is_shoulder_join:
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nb = (sx + ox, sy + oy)
                if nb not in sleeve_pixels and not (sy <= 15 and sx >= 18 and nb in coat_pixels):
                    is_edge = True
                    break

        if is_edge:
            col = yellow[0]
        elif sx in (9, 10) and 19 <= sy <= 21:
            # Turned sleeve cuff resting on the blue rudder blade
            if sx == 9 and sy == 20:
                col = yellow[1]
            elif sy == 19:
                col = yellow[5]
            elif sy == 20:
                col = yellow[4]
            else:
                col = yellow[2]
        elif sx == 11 and 19 <= sy <= 21:
            # Cuff seam crease
            col = yellow[2] if sy == 19 else yellow[1]
        elif sy <= 17:
            # Upper arm dropping to elbow
            if sx == 18:
                col = yellow[4]
            elif sx == 19:
                col = yellow[5] if sy <= 14 else yellow[3]
            else:
                col = yellow[3] if sy <= 15 else yellow[2]
        else:
            # Folded forearm across the rudder blade (3/4 top plane lit at y=19)
            if sx == 17 and sy == 18:
                col = yellow[0]  # Crisp inner elbow tuck
            elif sy == 19:
                col = yellow[5] if sx <= 15 else yellow[4]
            elif sy == 20:
                col = yellow[4] if sx <= 14 else yellow[3]
            else:
                col = yellow[2] if sx <= 15 else yellow[1]
        put(img, sx, sy, col)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-knotwork-footlocker", (32, 32), draw_footlocker()),
        ("fa-harbor-ferry-lunch-carrier", (32, 32), draw_lunch_carrier()),
        ("fa-harbor-rudder-coat-stand", (32, 48), draw_rudder_coat_stand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(pathlib.Path(out_path), format="PNG")


if __name__ == "__main__":
    main()