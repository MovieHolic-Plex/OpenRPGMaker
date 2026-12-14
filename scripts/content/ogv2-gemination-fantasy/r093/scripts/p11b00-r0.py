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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_coffee_grinder():
    """
    fa-dwarven-rivet-coffee-grinder (32x32)
    Riveted iron box grinder in 3/4 top-down view with a flared funnel hopper on top,
    four sturdy block feet, a side crank handle on the right ending in a turned wooden knob,
    and one small drawer pulled open at the bottom showing freshly ground grain.
    """
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    steel = PAL["steel"]
    stone = PAL["stone"]
    kawara = PAL["kawara"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cha = PAL["cha"]
    straw = PAL["straw"]
    orange = PAL["orange"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under feet and pulled-out drawer
    fill_rect(img, 4, 28, 22, 29, asphalt[1])
    fill_rect(img, 5, 28, 21, 29, ink[0])
    fill_rect(img, 7, 30, 19, 30, asphalt[1])
    fill_rect(img, 9, 30, 17, 30, ink[0])
    put(img, 3, 28, asphalt[1])
    put(img, 23, 28, asphalt[1])

    # 2. Granite block feet (front-left x=4..7, front-right x=19..22, y=26..29)
    # Front-left foot
    fill_rect(img, 4, 26, 7, 29, stone[0])
    put(img, 5, 26, stone[4])
    put(img, 6, 26, stone[3])
    put(img, 5, 27, stone[5])
    put(img, 6, 27, stone[3])
    put(img, 5, 28, stone[4])
    put(img, 6, 28, stone[2])

    # Front-right foot
    fill_rect(img, 19, 26, 22, 29, stone[0])
    put(img, 20, 26, stone[3])
    put(img, 21, 26, stone[1])
    put(img, 20, 27, stone[4])
    put(img, 21, 27, stone[2])
    put(img, 20, 28, stone[2])
    put(img, 21, 28, stone[1])

    # Recessed undercarriage iron bar between feet
    fill_rect(img, 8, 26, 18, 26, steel[0])

    # 3. Riveted iron box grinder body (x=4..22, y=9..25)
    # Top plane (x=4..22, y=9..14)
    fill_rect(img, 5, 9, 21, 9, steel[0])
    fill_rect(img, 4, 10, 4, 14, steel[0])
    fill_rect(img, 22, 10, 22, 14, steel[0])

    for y in range(10, 14):
        for x in range(5, 22):
            if y == 10 and x <= 12:
                c = steel[5]
            elif x == 5 and y <= 13:
                c = steel[5]
            elif x <= 13:
                c = steel[4]
            elif x <= 19:
                c = steel[3]
            else:
                c = steel[2]
            put(img, x, y, c)

    # Top deck bevel rim separating top plane from front face (y=14)
    for x in range(5, 22):
        if x <= 10:
            put(img, x, 14, steel[6])
        elif x <= 16:
            put(img, x, 14, steel[5])
        else:
            put(img, x, 14, steel[4])

    # Corner rivets on top iron plate
    put(img, 6, 11, steel[6])
    put(img, 20, 11, steel[5])
    put(img, 6, 13, steel[6])
    put(img, 20, 13, steel[5])

    # Front face of riveted iron box (x=4..22, y=15..25)
    fill_rect(img, 4, 15, 4, 25, steel[0])
    fill_rect(img, 22, 15, 22, 25, steel[0])
    fill_rect(img, 5, 25, 21, 25, steel[1])
    fill_rect(img, 5, 15, 21, 15, steel[1])  # overhang shadow below top deck

    # Left vertical riveted corner strap (x=5..7, y=16..24)
    for y in range(16, 25):
        put(img, 5, y, steel[4])
        put(img, 6, y, steel[3])
        put(img, 7, y, steel[1])
    for ry in (16, 19, 22):
        put(img, 6, ry, steel[6])
        put(img, 6, ry + 1, steel[1])

    # Right vertical riveted corner strap (x=19..21, y=16..24)
    for y in range(16, 25):
        put(img, 19, y, steel[1])
        put(img, 20, y, steel[3])
        put(img, 21, y, steel[2])
    for ry in (16, 19, 22):
        put(img, 20, ry, steel[5])
        put(img, 20, ry + 1, steel[1])

    # Recessed central forged metal/granite panel (x=8..18, y=16..19)
    # Brushed diagonal sheen without symmetric eye-like features
    for y in range(16, 20):
        for x in range(8, 19):
            d = x + y
            if d <= 26:
                c = kawara[4]
            elif d <= 29:
                c = kawara[3]
            elif d <= 32:
                c = kawara[2]
            else:
                c = kawara[1]
            put(img, x, y, c)

    # Subtle diagonal specular highlight across upper-left of recessed chest panel
    put(img, 9, 16, kawara[5])
    put(img, 8, 17, kawara[5])

    # 4. Flared iron funnel hopper on top (x=6..20, y=1..12)
    # Contact shadow of hopper collar on top plate
    for x in range(10, 18):
        put(img, x, 13, steel[2] if x <= 13 else steel[1])
    put(img, 17, 12, steel[1])

    # Warm copper/bronze throat collar (y=11..12, x=9..17)
    collar_y12 = [cha[0], cha[5], cha[6], cha[5], cha[4], cha[3], cha[0]]
    for i, c in enumerate(collar_y12):
        put(img, 10 + i, 12, c)
    put(img, 9, 11, cha[0])
    put(img, 17, 11, cha[0])
    collar_y11 = [cha[5], cha[6], cha[5], cha[4], cha[3], cha[2], cha[1]]
    for i, c in enumerate(collar_y11):
        put(img, 10 + i, 11, c)

    # Flared conical iron funnel exterior (y=5..10)
    cone_spans = {
        10: (9, 17),
        9: (8, 18),
        8: (7, 19),
        7: (6, 20),
        6: (6, 20),
        5: (6, 20),
    }
    for y, (xl, xr) in cone_spans.items():
        put(img, xl, y, steel[0])
        put(img, xr, y, steel[0])
        span = max(1, (xr - 1) - (xl + 1))
        for x in range(xl + 1, xr):
            t = (x - (xl + 1)) / span
            if t < 0.16:
                c = steel[5]
            elif t < 0.34:
                c = steel[6]
            elif t < 0.58:
                c = steel[4]
            elif t < 0.80:
                c = steel[3]
            elif t < 0.92:
                c = steel[2]
            else:
                c = steel[1]
            put(img, x, y, c)

    # Open 3/4 elliptical funnel mouth (y=1..7, x=6..20)
    # y=1: back rim outline
    fill_rect(img, 10, 1, 16, 1, steel[0])

    # y=2: back rolled rim
    put(img, 8, 2, steel[0])
    put(img, 9, 2, steel[0])
    for x in range(10, 13):
        put(img, x, 2, steel[5])
    for x in range(13, 17):
        put(img, x, 2, steel[4])
    put(img, 17, 2, steel[0])
    put(img, 18, 2, steel[0])

    # y=3: shaded left inner wall, lit right inner wall
    put(img, 7, 3, steel[0])
    put(img, 8, 3, steel[5])
    put(img, 9, 3, steel[0])
    put(img, 10, 3, steel[1])
    put(img, 11, 3, steel[1])
    put(img, 12, 3, steel[2])
    put(img, 13, 3, steel[2])
    put(img, 14, 3, steel[3])
    put(img, 15, 3, steel[4])
    put(img, 16, 3, steel[4])
    put(img, 17, 3, steel[3])
    put(img, 18, 3, steel[3])
    put(img, 19, 3, steel[0])

    # y=4: whole grain/beans sitting deep in the funnel throat
    put(img, 6, 4, steel[0])
    put(img, 7, 4, steel[6])
    put(img, 8, 4, steel[1])
    put(img, 9, 4, steel[1])
    put(img, 10, 4, steel[2])
    throat_y4 = [cha[3], straw[4], cha[5], straw[3], cha[4]]
    for i, c in enumerate(throat_y4):
        put(img, 11 + i, 4, c)
    put(img, 16, 4, steel[4])
    put(img, 17, 4, steel[4])
    put(img, 18, 4, steel[3])
    put(img, 19, 4, steel[3])
    put(img, 20, 4, steel[0])

    # y=5: grain/beans mound against front funnel throat
    put(img, 6, 5, steel[0])
    put(img, 7, 5, steel[6])
    put(img, 8, 5, steel[1])
    put(img, 9, 5, steel[2])
    throat_y5 = [cha[2], cha[5], straw[4], cha[6], cha[4], straw[3], cha[3]]
    for i, c in enumerate(throat_y5):
        put(img, 10 + i, 5, c)
    put(img, 17, 5, steel[3])
    put(img, 18, 5, steel[3])
    put(img, 19, 5, steel[3])
    put(img, 20, 5, steel[0])

    # y=6: bright rolled front iron rim of funnel
    put(img, 6, 6, steel[0])
    put(img, 7, 6, steel[5])
    put(img, 8, 6, steel[5])
    for x in range(9, 14):
        put(img, x, 6, steel[6] if x <= 11 else steel[5])
    for x in range(14, 18):
        put(img, x, 6, steel[4])
    put(img, 18, 6, steel[3])
    put(img, 19, 6, steel[3])
    put(img, 20, 6, steel[0])

    # y=7: subtle lip shadow crease under front rolled funnel rim
    for x in range(8, 19):
        put(img, x, 7, steel[2] if x <= 14 else steel[1])

    # 5. Pulled-open small bottom drawer showing ground grain (x=8..18, y=19..28)
    # Recessed drawer slot top shadow
    fill_rect(img, 8, 19, 18, 19, steel[0])

    # Drawer side rails (x=8 and x=18, y=20..23)
    fill_rect(img, 8, 20, 8, 23, wood[0])
    fill_rect(img, 18, 20, 18, 23, wood[0])

    # Heaped mound of ground grain inside the pulled-out drawer (x=9..17, y=20..23)
    grain_rows = {
        20: [wood[4], cha[3], cha[5], straw[4], cha[6], cha[5], cha[4], cha[2], wood[2]],
        21: [cha[4], cha[6], straw[5], cha[6], straw[4], cha[6], cha[5], cha[4], cha[3]],
        22: [cha[5], straw[4], cha[6], cha[5], cha[6], straw[3], cha[5], cha[3], cha[2]],
        23: [cha[4], cha[5], cha[4], straw[3], cha[5], cha[4], cha[3], cha[3], cha[2]],
    }
    for y, row_cols in grain_rows.items():
        for i, c in enumerate(row_cols):
            put(img, 9 + i, y, c)

    # Drawer front board (x=8..18, y=24..28)
    put(img, 8, 24, wood[0])
    for x in range(9, 14):
        put(img, x, 24, cedar[5])
    for x in range(14, 18):
        put(img, x, 24, cedar[4])
    put(img, 18, 24, wood[0])

    for y in range(25, 28):
        put(img, 8, y, wood[0])
        put(img, 18, y, wood[0])
        for x in range(9, 18):
            if x <= 11:
                c = wood[5] if y <= 26 else wood[4]
            elif x <= 14:
                c = wood[4] if y == 25 else wood[3]
            else:
                c = wood[3] if y == 25 else wood[2]
            put(img, x, y, c)

    # Bottom outline of pulled-out drawer
    fill_rect(img, 8, 28, 18, 28, wood[0])

    # Small copper/brass pull knob centered on drawer front
    put(img, 13, 26, orange[5])
    put(img, 14, 26, orange[3])
    put(img, 13, 27, orange[2])
    put(img, 14, 27, wood[1])

    # 6. Side crank handle with turned wooden knob on the right (x=22..30, y=8..19)
    # Axle mounting boss on right side wall (x=22..25, y=16..19)
    put(img, 22, 16, steel[0])
    put(img, 23, 16, steel[4])
    put(img, 24, 16, steel[0])
    put(img, 22, 17, steel[4])
    put(img, 23, 17, steel[5])
    put(img, 24, 17, steel[4])
    put(img, 22, 18, steel[2])
    put(img, 23, 18, steel[3])
    put(img, 24, 18, steel[2])
    fill_rect(img, 22, 19, 26, 19, steel[0])

    # Forged vertical/curved iron crank arm (x=24..27, y=10..18)
    fill_rect(img, 24, 11, 24, 16, steel[0])
    put(img, 25, 9, steel[0])
    for y in range(10, 19):
        put(img, 25, y, steel[5] if y <= 13 else (steel[4] if y <= 17 else steel[2]))
        put(img, 26, y, steel[3] if y <= 14 else steel[2])
    fill_rect(img, 27, 13, 27, 18, steel[0])

    # Turned plump wooden handle knob at top-right of crank arm (x=26..30, y=8..12)
    fill_rect(img, 27, 8, 29, 8, wood[0])
    fill_rect(img, 27, 12, 29, 12, wood[0])
    put(img, 26, 9, wood[0])
    put(img, 30, 9, wood[0])
    put(img, 30, 10, wood[0])
    put(img, 30, 11, wood[0])

    # Wooden knob 3D shading (lit top-left, shaded bottom-right)
    put(img, 27, 9, cedar[6])
    put(img, 28, 9, cedar[5])
    put(img, 29, 9, wood[5])

    put(img, 26, 10, cedar[5])
    put(img, 27, 10, cedar[5])
    put(img, 28, 10, wood[5])
    put(img, 29, 10, wood[4])

    put(img, 26, 11, wood[4])
    put(img, 27, 11, wood[4])
    put(img, 28, 11, wood[3])
    put(img, 29, 11, wood[2])

    return img


def draw_pickled_egg_keg():
    """
    fa-dwarven-pickled-egg-keg (32x32)
    Upright iron-banded wooden half-barrel seen from above at a 3/4 angle, filled with
    glowing golden-amber brine and three plump pale cream eggs floating asymmetrically,
    with its circular planked lid off and leaning beside the barrel on the right.
    """
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under barrel base and leaning lid
    for y in range(25, 31):
        for x in range(3, 31):
            db = ((x - 12.0) / 9.8) ** 2 + ((y - 26.8) / 3.1) ** 2
            dl = ((x - 26.5) / 4.2) ** 2 + ((y - 28.4) / 1.8) ** 2
            if db <= 0.72 or dl <= 0.65:
                put(img, x, y, ink[0])
            elif db <= 1.0 or dl <= 1.0:
                put(img, x, y, asphalt[1])

    # 2. Upright wooden half-barrel cylinder body (x=2..22, y=9..28)
    cx_b = 12.0
    stave_bounds = {}
    for y in range(9, 29):
        if y <= 17:
            hw = 10.0
        elif y <= 23:
            hw = 10.0 - (y - 17) * 0.16
        else:
            dy_norm = (y - 24.3) / 4.0
            if dy_norm >= 1.0:
                continue
            hw = 9.0 * math.sqrt(max(0.0, 1.0 - dy_norm * dy_norm))
        xl = int(math.ceil(cx_b - hw))
        xr = int(math.floor(cx_b + hw))
        if xl <= xr:
            stave_bounds[y] = (xl, xr)

    max_y_for_col = {}
    for y, (xl, xr) in stave_bounds.items():
        for x in range(xl, xr + 1):
            if x not in max_y_for_col or y > max_y_for_col[x]:
                max_y_for_col[x] = y

    seam_u = (-0.68, -0.34, 0.0, 0.34, 0.68)
    for y, (xl, xr) in stave_bounds.items():
        hw = max(1.0, (xr - xl) / 2.0)
        mid = (xl + xr) / 2.0
        seam_xs = {int(round(mid + su * hw)) for su in seam_u}
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == max_y_for_col.get(x, -1):
                put(img, x, y, wood[0])
                continue
            u = (x - mid) / hw
            is_seam = x in seam_xs
            if u < -0.72:
                idx = 4
            elif u < -0.36:
                idx = 6 if y <= 18 else 5
            elif u < -0.02:
                idx = 5 if y <= 19 else 4
            elif u < 0.34:
                idx = 4 if y <= 18 else 3
            elif u < 0.68:
                idx = 3 if y <= 17 else 2
            else:
                idx = 1

            if is_seam:
                idx = max(1, idx - 1)

            if idx == 6 and (x + y) % 3 == 0:
                c = cedar[4]
            else:
                c = wood[idx]
            put(img, x, y, c)

    # Subtle highlight grain on lit front-left stave
    for gy in (16, 17, 18):
        put(img, 6, gy, cedar[5])

    # Two curved riveted iron bands wrapping the coopered half-barrel
    def draw_iron_hoop(base_y, curve_amp, radius_x, rivet_xs):
        for x in range(2, 23):
            t_rad = (x - cx_b) / radius_x
            if abs(t_rad) > 1.0:
                continue
            dy = curve_amp * math.sqrt(max(0.0, 1.0 - t_rad * t_rad))
            yt = int(round(base_y + dy))
            u = t_rad
            for row_offset in (0, 1):
                yy = yt + row_offset
                if yy not in stave_bounds:
                    continue
                xl, xr = stave_bounds[yy]
                if x < xl or x > xr:
                    continue
                if x == xl or x == xr:
                    put(img, x, yy, steel[0])
                else:
                    if u < -0.65:
                        c = steel[4] if row_offset == 0 else steel[3]
                    elif u < -0.20:
                        c = steel[5] if row_offset == 0 else steel[4]
                    elif u < 0.25:
                        c = steel[4] if row_offset == 0 else steel[3]
                    elif u < 0.65:
                        c = steel[3] if row_offset == 0 else steel[2]
                    else:
                        c = steel[1]
                    put(img, x, yy, c)

            # Rivets along hoop
            if x in rivet_xs and yt in stave_bounds:
                xl, xr = stave_bounds[yt]
                if xl < x < xr:
                    put(img, x, yt, steel[6] if u < 0.4 else steel[4])

            # 1px drop shadow directly below hoop on wood staves
            ys = yt + 2
            if ys in stave_bounds:
                xl, xr = stave_bounds[ys]
                if xl < x < xr and ys < max_y_for_col.get(x, -1):
                    put(img, x, ys, wood[1] if u < 0.35 else darkwood[1])

    draw_iron_hoop(base_y=12.0, curve_amp=3.1, radius_x=10.0, rivet_xs={5, 10, 15, 19})
    draw_iron_hoop(base_y=19.5, curve_amp=2.7, radius_x=9.4, rivet_xs={6, 12, 17})

    # 3. 3/4 Top-down elliptical barrel rim, inner back staves, amber brine, and floating pale eggs
    # Outer top rim ellipse: center (12.0, 9.0), rx=10.2, ry=5.0 -> spans x=2..22, y=4..14
    top_outer = set()
    top_inner = set()
    brine_pts = set()

    for y in range(4, 15):
        for x in range(2, 23):
            do = ((x - 12.0) / 10.2) ** 2 + ((y - 9.0) / 5.0) ** 2
            if do <= 1.0:
                top_outer.add((x, y))
                di = ((x - 12.0) / 8.3) ** 2 + ((y - 9.1) / 3.6) ** 2
                if di <= 1.0:
                    top_inner.add((x, y))
                    dbr = ((x - 12.0) / 8.2) ** 2 + ((y - 9.9) / 3.1) ** 2
                    if dbr <= 1.0 and y >= 7:
                        brine_pts.add((x, y))

    # Draw wooden stave rim
    for (x, y) in top_outer:
        if (x, y) in top_inner:
            continue
        is_perimeter = any(
            (x + dx, y + dy) not in top_outer
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_perimeter and y <= 9:
            put(img, x, y, wood[0])
        elif is_perimeter and y > 9:
            if x == 2 or x == 22:
                put(img, x, y, wood[0])
            else:
                put(img, x, y, wood[2] if x <= 14 else wood[1])
        else:
            if x <= 11 and y <= 11:
                put(img, x, y, cedar[5])
            elif x <= 16:
                put(img, x, y, cedar[4])
            else:
                put(img, x, y, wood[5] if y <= 10 else wood[4])

    # Stave joint ticks around the flat wooden rim
    for tx, ty in ((7, 5), (12, 5), (17, 5), (6, 12), (12, 13), (17, 12)):
        if (tx, ty) in top_outer and (tx, ty) not in top_inner:
            put(img, tx, ty, wood[3])

    # Draw inner back wooden barrel wall above the brine waterline
    for (x, y) in top_inner:
        if (x, y) in brine_pts:
            continue
        if (x, y - 1) not in top_inner:
            put(img, x, y, wood[1] if x <= 13 else wood[2])
        else:
            if x < 11:
                put(img, x, y, wood[1] if x < 8 else wood[2])
            elif x == 16:
                put(img, x, y, wood[2])
            elif x < 15:
                put(img, x, y, wood[4])
            else:
                put(img, x, y, wood[5])

    # Draw golden-amber brine surface
    for (x, y) in brine_pts:
        if x <= 6 or (x <= 8 and y == 7):
            c = orange[1] if x <= 5 else orange[2]
        elif (x, y - 1) not in brine_pts and x <= 12:
            c = orange[2]
        elif 10 <= x <= 18 and 8 <= y <= 11:
            c = yellow[3] if (x + y) % 2 == 0 else orange[4]
        else:
            c = orange[3]
        put(img, x, y, c)

    # Warm translucent glow pockets in the amber brine
    for gx, gy in ((13, 8), (14, 9), (18, 10), (9, 10)):
        if (gx, gy) in brine_pts:
            put(img, gx, gy, yellow[4])

    # Three plump pale cream eggs floating asymmetrically in the amber brine
    # (No dark outlines between eggs; warm amber submerged undersides + surface ripples)
    def put_brine(x, y, color):
        if (x, y) in brine_pts or (x, y) in top_inner:
            put(img, x, y, color)

    # Egg 1: upper-left cluster
    put_brine(9, 7, cream[6])
    put_brine(10, 7, cream[5])
    put_brine(8, 8, cream[5])
    put_brine(9, 8, cream[5])
    put_brine(10, 8, cream[4])
    put_brine(11, 8, cream[3])
    put_brine(8, 9, yellow[4])
    put_brine(9, 9, yellow[4])
    put_brine(10, 9, orange[4])
    put_brine(7, 8, yellow[5])  # meniscus glint

    # Egg 2: mid-right
    put_brine(16, 8, cream[6])
    put_brine(17, 8, cream[5])
    put_brine(15, 9, cream[5])
    put_brine(16, 9, cream[4])
    put_brine(17, 9, cream[4])
    put_brine(18, 9, cream[3])
    put_brine(15, 10, yellow[4])
    put_brine(16, 10, yellow[4])
    put_brine(17, 10, orange[4])
    put_brine(19, 9, yellow[5])  # meniscus glint

    # Egg 3: foreground center-left
    put_brine(12, 10, cream[6])
    put_brine(13, 10, cream[5])
    put_brine(11, 11, cream[5])
    put_brine(12, 11, cream[5])
    put_brine(13, 11, cream[4])
    put_brine(14, 11, cream[3])
    put_brine(11, 12, orange[4])
    put_brine(12, 12, yellow[4])
    put_brine(13, 12, orange[4])
    put_brine(10, 11, yellow[5])  # meniscus glint
    put_brine(15, 11, yellow[5])  # meniscus glint

    # 4. Cast shadow on barrel's lower-right flank where the lid leans against it
    for y in range(14, 27):
        if y not in stave_bounds:
            continue
        xl, xr = stave_bounds[y]
        for x in range(max(xl + 1, 18), xr):
            cur = img.getpixel((x, y))
            if cur in steel:
                put(img, x, y, steel[0] if x >= 20 else steel[1])
            else:
                put(img, x, y, darkwood[1] if x >= 19 else wood[1])

    # 5. Round wooden barrel lid leaning beside the barrel on the right (x=19..30, y=12..29)
    theta = -0.28
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)
    rx_l = 4.0
    ry_l = 8.4

    def in_tilted_ellipse(px, py, cx, cy):
        dx = px - cx
        dy = py - cy
        u = dx * cos_t + dy * sin_t
        v = -dx * sin_t + dy * cos_t
        d = (u / rx_l) ** 2 + (v / ry_l) ** 2
        return d <= 1.0, u, v

    back_disk = {}
    front_disk = {}
    for y in range(11, 30):
        for x in range(18, 31):
            ok_b, ub, vb = in_tilted_ellipse(x, y, 24.0, 20.6)
            if ok_b:
                back_disk[(x, y)] = (ub, vb)
            ok_f, uf, vf = in_tilted_ellipse(x, y, 25.3, 20.4)
            if ok_f:
                front_disk[(x, y)] = (uf, vf)

    lid_union = set(back_disk.keys()) | set(front_disk.keys())

    # Draw wooden thickness edge of leaning lid (back_disk minus front_disk)
    for (x, y) in back_disk:
        if (x, y) in front_disk:
            continue
        is_outer = any(
            (x + dx, y + dy) not in lid_union
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer:
            put(img, x, y, wood[0])
        else:
            if y < 19:
                put(img, x, y, cedar[5])
            elif y < 24:
                put(img, x, y, cedar[4])
            else:
                put(img, x, y, wood[4])

    # Draw planked front face of leaning lid
    for (x, y), (uf, vf) in front_disk.items():
        is_outer_union = any(
            (x + dx, y + dy) not in lid_union
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_front_ridge = any(
            (x + dx, y + dy) not in front_disk and (x + dx, y + dy) in back_disk
            for dx, dy in ((-1, 0), (0, -1))
        )
        if is_outer_union:
            put(img, x, y, wood[0])
        elif is_front_ridge:
            put(img, x, y, cedar[6] if y < 18 else (cedar[5] if y < 24 else wood[5]))
        else:
            is_plank_seam = abs(uf - (-1.3)) < 0.42 or abs(uf - 1.3) < 0.42
            if vf < -3.0:
                idx = 5
            elif vf < 2.0:
                idx = 4 if uf < 1.2 else 3
            else:
                idx = 3 if uf < 0.5 else 2
            if is_plank_seam:
                idx = max(1, idx - 1)
            put(img, x, y, wood[idx])

    # Riveted iron cross-cleat / batten bar across middle of leaning lid + grab handle
    for (x, y), (uf, vf) in front_disk.items():
        is_outer_union = any(
            (x + dx, y + dy) not in lid_union
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer_union:
            continue
        if abs(vf) <= 1.15 and abs(uf) <= 3.1:
            if vf < -0.25:
                c = steel[5] if uf < 0.8 else steel[4]
            else:
                c = steel[3] if uf < 0.8 else steel[2]
            if abs(uf + 2.1) < 0.55 or abs(uf - 2.1) < 0.55:
                c = steel[6] if uf < 0 else steel[5]
            put(img, x, y, c)
        elif 1.15 < vf <= 2.0 and abs(uf) <= 3.0:
            put(img, x, y, wood[1])

    # Raised iron handle grip at center of the lid's cross-cleat
    put(img, 26, 19, steel[0])
    put(img, 27, 19, steel[0])
    put(img, 26, 20, steel[6])
    put(img, 27, 20, steel[4])
    put(img, 28, 20, steel[0])
    put(img, 26, 21, steel[3])
    put(img, 27, 21, steel[1])
    put(img, 28, 21, steel[0])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(
                    f"{sprite_id}: non-binary alpha {a} at ({x}, {y})"
                )
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-rivet-coffee-grinder": draw_coffee_grinder(),
        "fa-dwarven-pickled-egg-keg": draw_pickled_egg_keg(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()