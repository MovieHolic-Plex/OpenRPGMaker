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
VALID_RGBS = {c[:3] for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + 1))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            nx = (x - cx) / (rx + 0.32)
            ny = (y - cy) / (ry + 0.32)
            if nx * nx + ny * ny <= 1.0:
                px(img, x, y, col)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is not in palette"
                )


def draw_sand_pail(img, cx, cy_top, cy_bot, rng):
    red = PAL["red"]
    cream = PAL["cream"]
    steel = PAL["steel"]

    # Bucket body: tapered cylinder from radius 6 at cy_top+1 to radius 5 at cy_bot
    height = cy_bot - cy_top
    for y in range(cy_top, cy_bot + 3):
        t = max(0.0, min(1.0, (y - cy_top) / float(max(1, height))))
        half_w = 6 if t < 0.45 else 5
        for dx in range(-half_w, half_w + 1):
            x = cx + dx
            # Rounded bottom curve in 3/4 view
            bot_curve = cy_bot + int(round(2.0 * math.sqrt(max(0.0, 1.0 - (dx / 5.4) ** 2))))
            if y > bot_curve:
                continue
            if dx == -half_w or dx == half_w or y == bot_curve:
                col = red[0]
            elif y == bot_curve - 1:
                col = red[1] if dx >= 0 else red[2]
            else:
                if dx <= -4:
                    col = red[3]
                elif dx in (-3, -2):
                    col = red[4]
                elif dx in (-1, 0):
                    col = red[3]
                elif dx in (1, 2):
                    col = red[2]
                else:
                    col = red[1]
            px(img, x, y, col)

    # Embossed mid-rib on pail body for crisp 1x read
    for dx in range(-4, 5):
        rib_y = cy_top + 8 + (1 if abs(dx) <= 2 else 0)
        px(img, cx + dx, rib_y - 1, red[1] if dx >= 1 else red[2])
        if dx <= -1:
            px(img, cx + dx, rib_y, red[5] if dx in (-3, -2) else red[4])
        elif dx <= 1:
            px(img, cx + dx, rib_y, red[3])

    # Specular vertical highlight on upper-left wall
    vline(img, cx - 3, cy_top + 4, cy_top + 6, red[5])

    # Top rolled rim of red pail (rx=6, ry=3)
    for dy in range(-3, 4):
        for dx in range(-6, 7):
            d = (dx / 6.35) ** 2 + (dy / 3.35) ** 2
            if d <= 1.0:
                x, y = cx + dx, cy_top + dy
                # Outer rim outline & front rolled lip
                d_in = (dx / 5.15) ** 2 + (dy / 2.25) ** 2
                if d_in > 1.0:
                    if dy <= -2 or abs(dx) == 6:
                        col = red[0]
                    elif dy == 3:
                        col = red[0]
                    elif dy >= 1:
                        if dx in (-4, -3, -2):
                            col = red[5]
                        elif dx in (-5, -1, 0, 1):
                            col = red[4]
                        elif dx in (2, 3):
                            col = red[3]
                        else:
                            col = red[2]
                    else:
                        col = red[0] if dy < 0 else (red[4] if dx < 0 else red[2])
                    px(img, x, y, col)
                else:
                    # Pale sand filled level with the rim
                    if dy == -2 and dx >= -3:
                        col = cream[3]
                    elif dx <= -2 and dy <= 0:
                        col = cream[6]
                    elif dx <= 1 and dy <= 0:
                        col = cream[5]
                    elif dx >= 3 or dy >= 2:
                        col = cream[3]
                    else:
                        col = cream[4]
                    px(img, x, y, col)

    # Subtle sand mound & grain speckles inside level sand top
    px(img, cx - 1, cy_top - 1, cream[6])
    px(img, cx - 2, cy_top, cream[6])
    px(img, cx + 1, cy_top, cream[5])
    px(img, cx - 3, cy_top + 1, cream[3])
    px(img, cx + 2, cy_top - 1, cream[2])
    if rng.random() < 0.9:
        px(img, cx, cy_top + 1, cream[3])
        px(img, cx + 3, cy_top, cream[2])

    # Clean front inner lip shadow line under sand
    for dx in range(-4, 5):
        lip_y = cy_top + (2 if abs(dx) <= 3 else 1)
        if abs(dx) <= 3:
            px(img, cx + dx, lip_y + 1, red[5] if dx in (-3, -2) else (red[4] if dx <= 1 else red[2]))

    # Side handle lugs & wire bail handle resting across upper front face
    px(img, cx - 6, cy_top + 1, steel[0])
    px(img, cx - 5, cy_top + 1, steel[5])
    px(img, cx + 6, cy_top + 1, steel[0])
    px(img, cx + 5, cy_top + 1, steel[3])

    bail_pts = [
        (-5, 2, steel[4]),
        (-4, 4, steel[6]),
        (-3, 5, steel[6]),
        (-2, 6, steel[5]),
        (-1, 6, steel[5]),
        (0, 6, steel[4]),
        (1, 6, steel[4]),
        (2, 6, steel[3]),
        (3, 5, steel[3]),
        (4, 4, steel[2]),
        (5, 2, steel[2]),
    ]
    for dx, dy, scol in bail_pts:
        px(img, cx + dx, cy_top + dy + 1, red[0])
        px(img, cx + dx, cy_top + dy, scol)


def make_sand_pail_sled():
    # 48x32: A low forked wooden sled carries two red pails filled level with pale sand,
    # with the curled runner tips projecting past the front pail.
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    rng = random.Random(101)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow under forked rear, sled runners, and curled front
    hline(img, 3, 7, 23, asphalt[1])
    hline(img, 4, 7, 24, asphalt[0])
    for y in range(26, 31):
        x0 = 8 if y < 30 else 10
        x1 = 42 if y < 29 else (40 if y == 29 else 38)
        col = asphalt[0] if y in (28, 29) else asphalt[1]
        hline(img, x0, x1, y, col)
    hline(img, 11, 37, 28, asphalt[0])
    hline(img, 39, 43, 27, asphalt[1])

    # 2. Far sled runner (y=16..19) and rear upper fork arm
    # Forked stem at left (x=2..7, y=19..23) splitting into far & near runners
    fork_upper = [
        (6, 18, 20),
        (7, 17, 19),
        (8, 16, 19),
        (9, 16, 19),
    ]
    for x, y0, y1 in fork_upper:
        px(img, x, y0, wood[0])
        px(img, x, y0 + 1, wood[5])
        if y1 - y0 >= 2:
            px(img, x, y0 + 2, wood[3])
        px(img, x, y1, wood[0])

    # Far horizontal runner x=10..37, y=16..19
    hline(img, 10, 37, 16, wood[0])
    hline(img, 10, 37, 17, wood[5])
    hline(img, 10, 37, 18, wood[3])
    hline(img, 10, 37, 19, wood[0])

    # Far curled runner tip projecting past front pail (x=37..43, y=9..18)
    far_curl_fill = [
        (37, 15, 18),
        (38, 14, 17),
        (39, 13, 16),
        (40, 11, 15),
        (41, 9, 14),
        (42, 9, 13),
        (39, 8, 10),
        (40, 8, 10),
        (38, 9, 11),
    ]
    far_mask = set()
    for x, y0, y1 in far_curl_fill:
        for y in range(y0, y1 + 1):
            far_mask.add((x, y))
    for (x, y) in sorted(far_mask):
        is_edge = any((x + dx, y + dy) not in far_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and x >= 37 and not (x == 37 and 16 <= y <= 18):
            px(img, x, y, wood[0])
        else:
            if (x - 1, y) not in far_mask or (x, y - 1) not in far_mask:
                px(img, x, y, wood[5])
            elif (x + 1, y) not in far_mask or (x, y + 1) not in far_mask:
                px(img, x, y, wood[2])
            else:
                px(img, x, y, wood[4])

    # 3. Cross-slats / wooden sled bed spanning between far & near runners (3/4 top deck)
    slat_xs = [(9, 12), (14, 17), (20, 23), (26, 29), (32, 35), (36, 38)]
    for sx0, sx1 in slat_xs:
        for y in range(17, 26):
            for x in range(sx0, sx1 + 1):
                if x == sx0 or x == sx1:
                    px(img, x, y, wood[0])
                elif y == 17:
                    px(img, x, y, cedar[4])
                elif y == 25:
                    px(img, x, y, wood[2])
                else:
                    col = cedar[4] if (x + y) % 3 != 0 else cedar[3]
                    if x == sx0 + 1 and y <= 21:
                        col = cedar[5]
                    px(img, x, y, col)

    # 4. Rear trunk stem & lower fork arm leading into near sled runner
    # Main forked butt stem (x=2..6, y=19..23)
    rect(img, 2, 19, 6, 23, wood[0])
    hline(img, 3, 6, 20, wood[6])
    hline(img, 3, 6, 21, wood[4])
    hline(img, 3, 6, 22, wood[2])
    px(img, 2, 20, wood[0])
    px(img, 2, 21, wood[0])
    px(img, 2, 22, wood[0])
    # Tow notch hole in stem
    px(img, 4, 21, wood[0])
    px(img, 5, 20, wood[5])

    fork_lower = [
        (6, 21, 24),
        (7, 22, 25),
        (8, 23, 26),
        (9, 24, 27),
        (10, 25, 28),
    ]
    for x, y0, y1 in fork_lower:
        px(img, x, y0, wood[0])
        px(img, x, y0 + 1, wood[5])
        px(img, x, y0 + 2, wood[3])
        px(img, x, y1, wood[0])

    # Two red pails filled level with pale sand sitting on the sled deck
    # Rear/left pail at cx=16, Front/right pail at cx=30 (ending at x=36 so curls project to x=45)
    # Cast dark contact shadow on slats right around pail bases
    hline(img, 11, 21, 24, wood[1])
    hline(img, 25, 35, 24, wood[1])

    draw_sand_pail(img, 16, 7, 22, rng)
    draw_sand_pail(img, 30, 7, 22, rng)

    # 5. Near sled runner along front edge (x=10..39, y=25..28) showing top plane + side depth
    hline(img, 10, 39, 25, wood[0])
    for x in range(10, 39):
        top_c = wood[6] if x % 5 in (0, 1) else wood[5]
        mid_c = wood[4] if x % 4 != 0 else wood[3]
        px(img, x, 25, wood[0] if x in (16, 30) else top_c)
        px(img, x, 26, mid_c)
        px(img, x, 27, wood[2] if x < 32 else wood[1])
        px(img, x, 28, wood[0])
    # Crisp upper edge separation where runner meets slats/pails
    for x in (10, 22, 23, 24, 36, 37, 38):
        px(img, x, 24, wood[0])

    # Near curled runner tip projecting well past front pail (x=38..45, y=14..28)
    near_curl_spans = [
        (38, 24, 28),
        (39, 24, 28),
        (40, 23, 27),
        (41, 22, 26),
        (42, 20, 25),
        (43, 18, 24),
        (44, 15, 22),
        (45, 15, 20),
        (43, 14, 17),
        (42, 13, 16),
        (41, 13, 16),
        (40, 14, 16),
    ]
    near_mask = set()
    for x, y0, y1 in near_curl_spans:
        for y in range(y0, y1 + 1):
            near_mask.add((x, y))
    for (x, y) in sorted(near_mask):
        if x == 38 and 25 <= y <= 27:
            continue
        is_edge = any((x + dx, y + dy) not in near_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            px(img, x, y, wood[0])
        else:
            if (x - 1, y - 1) not in near_mask or (x, y - 1) not in near_mask:
                px(img, x, y, wood[6] if y <= 18 else wood[5])
            elif (x + 1, y) not in near_mask or (x, y + 1) not in near_mask:
                px(img, x, y, wood[2])
            else:
                px(img, x, y, wood[4])

    # Wood plank end-grain pegs on near runner
    for peg_x in (11, 22, 34):
        px(img, peg_x, 26, cedar[5])

    return img


def make_cookbook_lid():
    # 32x32: A black pot lid rests upright on two iron feet, with an open cream
    # cookbook cradled in its lower rim and a loop handle rising above the pages.
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    kuro = PAL["kuro"]
    cream = PAL["cream"]
    brick = PAL["brick"]
    foliage = PAL["foliage"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow under two iron feet and upright pot lid
    hline(img, 6, 25, 28, asphalt[1])
    hline(img, 5, 26, 29, asphalt[1])
    hline(img, 7, 12, 29, asphalt[0])
    hline(img, 19, 24, 29, asphalt[0])
    hline(img, 6, 11, 30, asphalt[1])
    hline(img, 20, 25, 30, asphalt[1])

    # 2. Black pot lid upright tilted-back circular disc (3/4 top-down depth)
    cx, cy = 15.5, 16.2
    rx, ry = 11.6, 9.8
    # Back/upper 3/4 thickness bevel of cast-iron pot lid (shifted -1.5 in y)
    for y in range(5, 27):
        for x in range(3, 29):
            d_back = ((x - cx) / rx) ** 2 + ((y - (cy - 1.3)) / ry) ** 2
            d_front = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d_back <= 1.0 or d_front <= 1.0:
                # Check outline
                nb_out = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    db2 = ((x + ox - cx) / rx) ** 2 + ((y + oy - (cy - 1.3)) / ry) ** 2
                    df2 = ((x + ox - cx) / rx) ** 2 + ((y + oy - cy) / ry) ** 2
                    if db2 > 1.0 and df2 > 1.0:
                        nb_out = True
                        break
                if nb_out:
                    px(img, x, y, kuro[0])
                elif d_front > 1.0:
                    # Top plane / upper thickness of the tilted black pot lid
                    if x < 14:
                        px(img, x, y, kuro[5])
                    elif x < 20:
                        px(img, x, y, kuro[4])
                    else:
                        px(img, x, y, kuro[3])
                else:
                    # Stepped outer flange vs recessed inner dish
                    d_dish = ((x - cx) / (rx - 2.1)) ** 2 + ((y - (cy + 0.4)) / (ry - 2.0)) ** 2
                    if d_dish > 1.0:
                        if x + y < 27:
                            px(img, x, y, kuro[4])
                        elif x < 18:
                            px(img, x, y, kuro[3])
                        else:
                            px(img, x, y, kuro[2])
                    else:
                        # Inner recessed cast-iron lid face
                        d_dish_in = ((x - cx) / (rx - 2.9)) ** 2 + ((y - (cy + 0.5)) / (ry - 2.7)) ** 2
                        if d_dish_in > 1.0 and y < 16:
                            px(img, x, y, kuro[0])
                        elif x + y < 25:
                            px(img, x, y, kuro[3])
                        elif x < 17 and y < 19:
                            px(img, x, y, kuro[2])
                        else:
                            px(img, x, y, kuro[1])

    # 3. Iron loop handle rising above the pages (y=1..9, x=11..20)
    # Clear open hole at x=14..17, y=4 inside the arched strap loop
    hline(img, 13, 18, 1, kuro[0])
    px(img, 12, 2, kuro[0])
    hline(img, 13, 15, 2, kuro[5])
    hline(img, 16, 17, 2, kuro[4])
    px(img, 18, 2, kuro[3])
    px(img, 19, 2, kuro[0])

    px(img, 11, 3, kuro[0])
    px(img, 12, 3, kuro[5])
    hline(img, 13, 18, 3, kuro[0])
    px(img, 19, 3, kuro[3])
    px(img, 20, 3, kuro[0])

    for y in (4, 5):
        px(img, 11, y, kuro[0])
        px(img, 12, y, kuro[4] if y == 4 else kuro[5])
        px(img, 13, y, kuro[0])
        if y == 4:
            for hx in range(14, 18):
                px(img, hx, y, TRANSPARENT)
        px(img, 18, y, kuro[0])
        px(img, 19, y, kuro[3] if y == 4 else kuro[2])
        px(img, 20, y, kuro[0])

    # Handle pillars anchor onto riveted bosses on upper lid face (y=6..8) above pages
    for y in (6, 7, 8):
        px(img, 11, y, kuro[0])
        px(img, 12, y, kuro[4] if y < 8 else kuro[5])
        px(img, 13, y, kuro[0])
        px(img, 18, y, kuro[0])
        px(img, 19, y, kuro[2] if y < 8 else kuro[4])
        px(img, 20, y, kuro[0])
    hline(img, 11, 13, 9, kuro[0])
    hline(img, 18, 20, 9, kuro[0])

    # 4. Open cream cookbook leaning against lid & cradled in lower rim (x=6..25, y=10..24)
    # Thin russet cookbook cover peeking 1px at left/right edges
    vline(img, 6, 11, 22, brick[0])
    vline(img, 7, 11, 22, brick[3])
    vline(img, 25, 11, 22, brick[0])
    vline(img, 24, 11, 22, brick[2])

    # Open double-page cream spread (left page x=7..15, right page x=16..24)
    for x in range(7, 25):
        # Arched top contour of open pages dipping into spine at x=15..16
        if x in (9, 10, 11, 12, 13, 18, 19, 20, 21, 22):
            y_top = 10
        elif x in (15, 16):
            y_top = 12
        else:
            y_top = 11
        y_face_bot = 20 if x not in (15, 16) else 21
        y_edge_bot = y_face_bot + 3

        px(img, x, y_top, cream[0])
        for y in range(y_top + 1, y_face_bot + 1):
            if x == 7 or x == 24:
                col = cream[0]
            elif x in (15, 16):
                col = cream[1] if x == 15 else cream[2]
            elif x == 8:
                col = cream[4]
            elif x in (9, 10, 11, 12):
                col = cream[6] if y <= 16 else cream[5]
            elif x == 13:
                col = cream[5]
            elif x == 14:
                col = cream[3]
            elif x == 17:
                col = cream[3]
            elif x in (18, 19, 20, 21):
                col = cream[5] if y <= 15 else cream[4]
            elif x == 22:
                col = cream[4]
            else:
                col = cream[3]
            px(img, x, y, col)

        # 3/4 bottom stacked-page thickness (y_face_bot+1 .. y_edge_bot)
        px(img, x, y_face_bot + 1, cream[0] if x in (7, 24) else (cream[2] if x < 16 else cream[1]))
        px(img, x, y_face_bot + 2, cream[0] if x in (7, 24) else (cream[3] if x < 16 else cream[2]))
        px(img, x, y_edge_bot, cream[0])

    # Tiny recipe details on the open cream pages
    # Left page small recipe sketch + text lines
    rect(img, 9, 13, 11, 14, brick[4])
    px(img, 10, 12, foliage[3])
    px(img, 9, 16, cream[2])
    px(img, 10, 16, cream[1])
    px(img, 12, 16, cream[2])
    px(img, 13, 16, cream[1])
    px(img, 9, 18, cream[1])
    px(img, 11, 18, cream[2])
    px(img, 12, 18, cream[1])

    # Right page recipe text lines
    for ry_line, cols_x in ((13, (18, 19, 21, 22)), (15, (18, 20, 21)), (17, (18, 19, 20, 22)), (19, (18, 19, 21))):
        for idx, tx in enumerate(cols_x):
            px(img, tx, ry_line, cream[1] if idx % 2 == 0 else cream[2])

    # 5. Upturned lower rim of black pot lid cradling the bottom of the cookbook
    for x in range(7, 25):
        curve = int(round(1.8 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 9.5) ** 2))))
        rim_top = 22 + curve
        rim_bot = rim_top + 2
        px(img, x, rim_top - 1, kuro[0])
        if x < 14:
            px(img, x, rim_top, kuro[5])
        elif x < 20:
            px(img, x, rim_top, kuro[4])
        else:
            px(img, x, rim_top, kuro[3])
        px(img, x, rim_top + 1, kuro[2] if x < 17 else kuro[1])
        px(img, x, rim_bot, kuro[0])

    # 6. Two sturdy splayed iron feet supporting the upright pot lid (y=25..29)
    # Left iron foot (x=6..11, y=25..29)
    rect(img, 6, 25, 11, 29, kuro[0])
    hline(img, 7, 10, 26, kuro[5])
    px(img, 10, 26, kuro[4])
    hline(img, 7, 10, 27, kuro[3])
    hline(img, 7, 10, 28, kuro[2])

    # Right iron foot (x=20..25, y=25..29)
    rect(img, 20, 25, 25, 29, kuro[0])
    hline(img, 21, 24, 26, kuro[4])
    px(img, 24, 26, kuro[3])
    hline(img, 21, 24, 27, kuro[2])
    hline(img, 21, 24, 28, kuro[1])

    return img


def make_hazel_pack_hoop():
    # 32x48: A bent hazel hoop stands on two splayed feet around a squat ochre pack,
    # leaving a broad opening above its flap.
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    asphalt = PAL["asphalt"]

    # 1. Opaque contact shadow under two splayed feet & squat pack
    for y in range(42, 47):
        if y in (43, 44):
            hline(img, 2, 10, y, asphalt[0])
            hline(img, 10, 21, y, asphalt[0] if y == 43 else asphalt[1])
            hline(img, 21, 29, y, asphalt[0])
        elif y == 42:
            hline(img, 3, 28, y, asphalt[1])
        elif y == 45:
            hline(img, 2, 9, y, asphalt[0])
            hline(img, 9, 22, y, asphalt[1])
            hline(img, 22, 29, y, asphalt[0])
        else:
            hline(img, 3, 8, y, asphalt[1])
            hline(img, 23, 28, y, asphalt[1])

    # 2. Low rear hazel cross-stretcher behind base of pack (y=38..40)
    hline(img, 7, 24, 38, wood[0])
    hline(img, 7, 24, 39, wood[3])
    hline(img, 7, 24, 40, wood[0])

    # 3. Bent hazel hoop: tall inverted-U sapling arch (x=4..27, y=2..40)
    # Arch centered at (15.5, 13.5), leaving broad transparent opening x=8..23, y=7..20
    hoop_mask = set()
    cx_arch, cy_arch = 15.5, 13.5
    for y in range(2, 15):
        for x in range(4, 28):
            d_out = ((x - cx_arch) / 11.8) ** 2 + ((y - cy_arch) / 11.6) ** 2
            d_in = ((x - cx_arch) / 7.8) ** 2 + ((y - (cy_arch + 0.9)) / 7.2) ** 2
            if d_out <= 1.0 and d_in > 1.0:
                hoop_mask.add((x, y))

    # Straight vertical legs of bent hazel hoop (x=4..7 and x=24..27, y=13..39)
    for y in range(13, 40):
        for x in (4, 5, 6, 7, 24, 25, 26, 27):
            hoop_mask.add((x, y))

    # Tiny pruned hazel twig nodes on outer branches
    hoop_mask.add((3, 15))
    hoop_mask.add((3, 16))
    hoop_mask.add((28, 18))
    hoop_mask.add((28, 19))

    for (x, y) in sorted(hoop_mask):
        is_edge = any((x + dx, y + dy) not in hoop_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            px(img, x, y, wood[0])
        else:
            if y <= 7:
                # 3/4 top plane of arched crown vs underside
                if y <= 4:
                    px(img, x, y, wood[6] if x < 17 else wood[5])
                elif y == 5:
                    px(img, x, y, wood[5] if x < 16 else wood[4])
                else:
                    px(img, x, y, wood[3] if x < 16 else wood[2])
            elif x < 16:
                # Left leg shading + subtle hazel bark rings
                if x == 5:
                    px(img, x, y, wood[4] if y % 6 == 0 else wood[6])
                else:
                    px(img, x, y, wood[3] if y % 6 == 1 else wood[4])
            else:
                # Right leg shading + subtle hazel bark rings
                if x == 25:
                    px(img, x, y, wood[3] if y % 7 == 0 else wood[5])
                else:
                    px(img, x, y, wood[2] if y % 7 == 1 else wood[3])

    # 4. Two splayed wooden feet at bottom of hazel hoop (3/4 top plane + front depth)
    # Left splayed foot (x=1..9, y=38..45) flaring outward-left and forward/back
    left_foot_mask = set()
    left_spans = [
        (38, 4, 8),
        (39, 3, 9),
        (40, 2, 9),
        (41, 1, 8),
        (42, 1, 7),
        (43, 1, 7),
        (44, 1, 6),
        (45, 2, 5),
    ]
    for y, x0, x1 in left_spans:
        for x in range(x0, x1 + 1):
            left_foot_mask.add((x, y))

    for (x, y) in sorted(left_foot_mask):
        is_edge = any((x + dx, y + dy) not in left_foot_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and y >= 39:
            px(img, x, y, wood[0])
        elif y <= 42:
            # Splayed foot 3/4 top plane
            px(img, x, y, wood[6] if x <= 5 else wood[4])
        else:
            # Splayed foot front thickness
            px(img, x, y, wood[3] if x <= 4 else wood[2])

    # Right splayed foot (x=22..30, y=38..45) flaring outward-right and forward/back
    right_foot_mask = set()
    right_spans = [
        (38, 23, 27),
        (39, 22, 28),
        (40, 22, 29),
        (41, 23, 30),
        (42, 24, 30),
        (43, 24, 30),
        (44, 25, 30),
        (45, 26, 29),
    ]
    for y, x0, x1 in right_spans:
        for x in range(x0, x1 + 1):
            right_foot_mask.add((x, y))

    for (x, y) in sorted(right_foot_mask):
        is_edge = any((x + dx, y + dy) not in right_foot_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge and y >= 39:
            px(img, x, y, wood[0])
        elif y <= 42:
            # Splayed foot 3/4 top plane
            px(img, x, y, wood[5] if x <= 27 else wood[4])
        else:
            # Splayed foot shaded front/right thickness
            px(img, x, y, wood[2] if x <= 27 else wood[1])

    # Foot joint cord wraps at y=38..39
    for fx in (4, 5, 6, 7):
        px(img, fx, 38, straw[0] if fx in (4, 7) else straw[4])
        px(img, fx, 39, straw[0] if fx in (4, 7) else straw[3])
    for fx in (24, 25, 26, 27):
        px(img, fx, 38, straw[0] if fx in (24, 27) else straw[3])
        px(img, fx, 39, straw[0] if fx in (24, 27) else straw[2])

    # 5. Squat ochre pack nestled inside lower hoop (x=7..24, y=21..41)
    # Note: y=7..20 above the flap remains a broad 16x14 open arch window!
    # Lower squat pack body (y=28..41, x=7..24) with front face x=8..19 and 3/4 side gusset x=20..23
    for y in range(27, 42):
        x0 = 8 if y in (27, 41) else 7
        x1 = 23 if y in (27, 41) else 24
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 41:
                px(img, x, y, yellow[0])
            elif y == 40:
                px(img, x, y, yellow[1])
            elif x >= 20:
                # 3/4 right side gusset plane (darker shade for clear 3D box volume)
                if x == 20:
                    px(img, x, y, yellow[1])
                else:
                    px(img, x, y, yellow[2] if y < 35 else yellow[1])
            else:
                # Front plump ochre belly
                if x <= 11:
                    col = yellow[4] if 33 <= y <= 36 and x in (9, 10) else yellow[3]
                elif x <= 16:
                    col = yellow[3]
                else:
                    col = yellow[2]
                px(img, x, y, col)

    # Small side gusset cinch patch on right plane (x=21..22, y=33..36)
    px(img, 21, 34, darkwood[2])
    px(img, 22, 34, darkwood[1])
    px(img, 21, 35, steel[4])

    # Cream canvas drawstring collar peeking just under the flap on right gusset
    px(img, 20, 28, cream[3])
    px(img, 21, 28, cream[4])
    px(img, 22, 28, cream[2])

    # Pack top flap: 3/4 top plane (y=21..27, ~33% of pack height) + overhanging front lip (y=27..31)
    for y in range(21, 32):
        if y == 21:
            x0, x1 = 9, 22
        elif y == 22:
            x0, x1 = 8, 23
        elif y <= 29:
            x0, x1 = 7, 23
        elif y == 30:
            x0, x1 = 7, 20
        else:
            x0, x1 = 8, 19

        for x in range(x0, x1 + 1):
            # Outline of flap
            if y == 21 or x == x0 or x == x1:
                px(img, x, y, yellow[0])
            elif (y == 22 and x in (8, 23)) or (y == 30 and x in (7, 20)) or y == 31:
                px(img, x, y, yellow[0])
            elif y <= 26:
                # Broad 3/4 top plane of ochre flap
                if x <= 14 and y <= 24:
                    col = yellow[5]
                elif x <= 18:
                    col = yellow[4]
                else:
                    col = yellow[3]
                px(img, x, y, col)
            elif y == 27:
                # Crisp front fold ridge catching top-left light
                col = yellow[5] if x <= 16 else yellow[4]
                px(img, x, y, col)
            else:
                # Vertical front overhanging lip of flap (y=28..30)
                if x >= 20:
                    col = yellow[1] if y == 29 else yellow[2]
                elif x <= 13:
                    col = yellow[4] if x <= 10 and y == 28 else yellow[3]
                else:
                    col = yellow[2]
                px(img, x, y, col)

    # Drop shadow cast by overhanging flap onto front pack belly (y=32, x=8..19)
    hline(img, 8, 19, 32, yellow[1])

    # Two vertical dark-leather buckle straps across front flap & belly (x=9..10 and x=16..17)
    for sx in (9, 16):
        # Top fold transition of strap
        px(img, sx, 25, darkwood[4])
        px(img, sx + 1, 25, darkwood[3])
        px(img, sx, 26, darkwood[4])
        px(img, sx + 1, 26, darkwood[3])
        for sy in range(27, 38):
            px(img, sx, sy, darkwood[3] if sy < 34 else darkwood[2])
            px(img, sx + 1, sy, darkwood[1] if sy >= 32 else darkwood[2])
        px(img, sx, 38, darkwood[0])
        px(img, sx + 1, 38, darkwood[0])
        # Steel buckle right below flap edge (y=31..33)
        px(img, sx, 31, steel[6])
        px(img, sx + 1, 31, steel[4])
        px(img, sx, 32, steel[5])
        px(img, sx + 1, 32, darkwood[1])
        px(img, sx, 33, steel[4])
        px(img, sx + 1, 33, steel[3])

    # Rawhide / straw cord lashings tying squat pack securely to both hazel hoop pillars
    for ly in (25, 26, 34, 35):
        # Left lashing across hoop x=4..7
        px(img, 4, ly, straw[0])
        px(img, 5, ly, straw[5] if ly in (25, 34) else straw[4])
        px(img, 6, ly, straw[4] if ly in (25, 34) else straw[3])
        px(img, 7, ly, straw[2])
        px(img, 8, ly, straw[0])
        # Right lashing across hoop x=24..27
        px(img, 23, ly, straw[0])
        px(img, 24, ly, straw[3])
        px(img, 25, ly, straw[4] if ly in (25, 34) else straw[3])
        px(img, 26, ly, straw[2])
        px(img, 27, ly, straw[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-sand-pail-sled", (48, 32), make_sand_pail_sled()),
        ("fa-camp-cookbook-lid", (32, 32), make_cookbook_lid()),
        ("fa-camp-hazel-pack-hoop", (32, 48), make_hazel_pack_hoop()),
    ]

    for sprite_id, expected_size, img in sprites:
        # Ensure dummy ImageDraw touch is compatible and verify strict pixel rules
        _ = ImageDraw.Draw(img)
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()