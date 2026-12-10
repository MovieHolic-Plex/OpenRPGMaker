import math
import os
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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def draw_tipped_charcoal_sack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    Y = RAMPS["yellow"]
    K = RAMPS["kuro"]
    INK = RAMPS["ink"]
    PAV = RAMPS["pavement"]

    # Soft opaque ground contact shadow
    hline(img, 3, 27, 14, PAV[1])
    hline(img, 5, 25, 14, INK[1])
    hline(img, 15, 28, 15, PAV[1])
    hline(img, 17, 25, 15, INK[1])

    # Far (back-right) side of rolled ochre cuff
    hline(img, 18, 20, 2, Y[0])
    for y in range(3, 13):
        put(img, 19, y, Y[1])
        put(img, 20, y, Y[2] if y <= 6 else Y[1])
        if 4 <= y <= 11:
            put(img, 21, y, Y[0])
    put(img, 20, 3, Y[0])
    put(img, 20, 12, Y[0])

    # Dark interior mouth cavity
    draw.rectangle([16, 3, 19, 12], fill=K[0])

    # Stick 1: Upper-back thick willow charcoal stick (x=18..28)
    for x in range(18, 28):
        if x <= 20:
            put(img, x, 3, K[0])
            put(img, x, 4, K[3])
            put(img, x, 5, K[2])
            put(img, x, 6, K[0])
        else:
            put(img, x, 2, K[0])
            put(img, x, 3, K[4])
            put(img, x, 4, K[2])
            put(img, x, 5, K[1])
            put(img, x, 6, K[0])
    put(img, 22, 3, K[5])
    put(img, 23, 3, K[5])
    put(img, 24, 4, K[1])
    # Stick 1 3/4 cut branch end-face
    put(img, 25, 3, K[2])
    put(img, 25, 4, K[1])
    put(img, 26, 3, K[4])
    put(img, 27, 3, K[3])
    put(img, 26, 4, K[3])
    put(img, 27, 4, K[1])
    put(img, 26, 5, K[2])
    put(img, 27, 5, K[2])
    vline(img, 28, 3, 5, K[0])

    # Stick 3: Lower-front thick willow charcoal stick (x=16..26)
    for x in range(16, 26):
        if x <= 19:
            put(img, x, 10, K[0])
            put(img, x, 11, K[3])
            put(img, x, 12, K[2])
            put(img, x, 13, K[0])
        else:
            put(img, x, 10, K[0])
            put(img, x, 11, K[4] if x <= 23 else K[3])
            put(img, x, 12, K[2])
            put(img, x, 13, K[1])
            put(img, x, 14, K[0])
    put(img, 21, 11, K[5])
    # Stick 3 3/4 cut branch end-face
    put(img, 23, 11, K[2])
    put(img, 23, 12, K[1])
    put(img, 24, 11, K[4])
    put(img, 25, 11, K[3])
    put(img, 24, 12, K[3])
    put(img, 25, 12, K[1])
    put(img, 24, 13, K[2])
    put(img, 25, 13, K[2])
    vline(img, 26, 11, 13, K[0])

    # Stick 2: Middle-front longest thick willow charcoal stick (x=17..30)
    for x in range(17, 30):
        put(img, x, 6, K[0])
        put(img, x, 7, K[4])
        put(img, x, 8, K[3] if x <= 20 else K[2])
        put(img, x, 9, K[1])
        put(img, x, 10, K[0])
    put(img, 20, 7, K[5])
    put(img, 21, 7, K[5])
    put(img, 26, 7, K[5])
    put(img, 24, 8, K[1])
    put(img, 25, 8, K[1])
    # Stick 2 3/4 cut branch end-face
    put(img, 27, 7, K[2])
    put(img, 27, 8, K[1])
    put(img, 28, 7, K[4])
    put(img, 29, 7, K[3])
    put(img, 28, 8, K[3])
    put(img, 29, 8, K[1])
    put(img, 28, 9, K[2])
    put(img, 29, 9, K[2])
    vline(img, 30, 7, 9, K[0])

    # Small spilled charcoal fragment near mouth
    put(img, 28, 12, K[0])
    put(img, 27, 13, K[0])
    put(img, 28, 13, K[3])
    put(img, 29, 13, K[1])
    put(img, 30, 13, K[0])
    hline(img, 28, 29, 14, K[0])

    # Ochre sack body lying on its side (x=1..15, y=2..13)
    # Upper-left & lower-left pinched sack corner ears
    hline(img, 2, 3, 2, Y[0])
    put(img, 1, 3, Y[0])
    put(img, 2, 3, Y[4])
    put(img, 3, 3, Y[3])
    put(img, 1, 4, Y[0])
    put(img, 2, 4, Y[3])

    put(img, 1, 11, Y[0])
    put(img, 2, 11, Y[2])
    put(img, 1, 12, Y[0])
    put(img, 2, 12, Y[1])
    put(img, 3, 12, Y[1])
    hline(img, 2, 3, 13, Y[0])

    # Sack main contours
    hline(img, 4, 12, 2, Y[0])
    hline(img, 13, 14, 3, Y[0])
    vline(img, 2, 5, 10, Y[0])
    hline(img, 4, 14, 13, Y[0])

    # Sack top plane (3/4 view lit from top-left, y=3..7) and shaded front face (y=8..12)
    for x in range(3, 15):
        y_start = 3 if x <= 12 else 4
        for y in range(y_start, 13):
            if y == 3:
                col = Y[4] if x <= 10 else Y[3]
            elif y == 4:
                col = Y[4] if 4 <= x <= 10 else Y[3]
            elif y in (5, 6):
                col = Y[3]
            elif y == 7:
                col = Y[3] if x <= 7 else Y[2]
            elif y in (8, 9):
                col = Y[2]
            elif y == 10:
                col = Y[2] if x <= 7 else Y[1]
            else:
                col = Y[1]
            put(img, x, y, col)

    # Top-left highlight, burlap weave texture & diagonal tension creases
    hline(img, 5, 8, 3, Y[5])
    put(img, 6, 4, Y[3])
    put(img, 9, 4, Y[3])
    put(img, 5, 6, Y[4])
    put(img, 8, 5, Y[4])
    # Upper diagonal fold pulling toward rolled cuff
    put(img, 10, 4, Y[4])
    put(img, 11, 5, Y[4])
    put(img, 9, 5, Y[2])
    put(img, 10, 5, Y[2])
    put(img, 11, 6, Y[2])
    put(img, 12, 6, Y[1])
    put(img, 13, 6, Y[1])
    # Front belly crease
    put(img, 6, 9, Y[1])
    put(img, 7, 9, Y[1])
    put(img, 8, 9, Y[1])
    put(img, 9, 8, Y[1])
    put(img, 10, 8, Y[1])
    put(img, 11, 8, Y[1])
    put(img, 12, 8, Y[0])
    # Neck shadow just left of rolled cuff
    vline(img, 13, 7, 11, Y[1])

    # Near (front-left) arc of outward-rolled ochre cuff (x=14..19, y=1..14)
    hline(img, 16, 18, 1, Y[0])
    put(img, 15, 2, Y[0])
    put(img, 16, 2, Y[5])
    put(img, 17, 2, Y[4])
    put(img, 18, 2, Y[3])
    put(img, 19, 2, Y[0])

    put(img, 14, 3, Y[0])
    put(img, 15, 3, Y[4])
    put(img, 16, 3, Y[4])
    put(img, 17, 3, Y[3])
    put(img, 18, 3, Y[0])

    for y in range(4, 12):
        put(img, 14, y, Y[1] if y <= 6 else Y[0])
        if y <= 6:
            c15, c16 = Y[4], Y[3]
        elif y <= 9:
            c15, c16 = Y[3], Y[2]
        else:
            c15, c16 = Y[2], Y[1]
        put(img, 15, y, c15)
        put(img, 16, y, c16)
        put(img, 17, y, Y[0])

    # Rolled fabric horizontal tuck creases on the cuff
    put(img, 15, 6, Y[3])
    put(img, 16, 6, Y[2])
    put(img, 15, 9, Y[2])
    put(img, 16, 9, Y[1])

    put(img, 14, 12, Y[0])
    put(img, 15, 12, Y[2])
    put(img, 16, 12, Y[1])
    put(img, 17, 12, Y[0])

    put(img, 15, 13, Y[0])
    put(img, 16, 13, Y[1])
    put(img, 17, 13, Y[1])
    put(img, 18, 13, Y[0])
    hline(img, 16, 18, 14, Y[0])

    return img


def draw_broad_flask(img, cx, liquid_ramp):
    G = RAMPS["kawara"]
    C = RAMPS["cedar"]
    WHT = RAMPS["white"]
    CW = RAMPS["coolwhite"]

    # Broad globular belly (x in cx-5..cx+5, y in 12..25)
    cy = 18.5
    rx = 5.3
    ry = 7.0
    mask = set()
    for y in range(12, 26):
        for x in range(cx - 5, cx + 6):
            norm = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if norm <= 1.0:
                mask.add((x, y))

    for x, y in mask:
        is_edge = any(
            (nx, ny) not in mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            if y <= 13:
                put(img, x, y, G[0])
            else:
                put(img, x, y, liquid_ramp[0])
        else:
            if y <= 13:
                # Upper clear glass dome above potion level
                put(img, x, y, G[6] if x < cx else G[4])
            elif y == 14 or (y == 15 and abs(x - cx) <= 3):
                # 3/4 elliptical liquid top meniscus
                if y == 14 and abs(x - cx) <= 3:
                    put(img, x, y, liquid_ramp[5])
                else:
                    put(img, x, y, liquid_ramp[4])
            else:
                # 3D spherical potion shading lit from top-left
                dist = math.hypot(x - (cx - 2.0), y - 17.0)
                if dist < 2.5:
                    col = liquid_ramp[4]
                elif dist < 4.6:
                    col = liquid_ramp[3]
                elif dist < 6.8:
                    col = liquid_ramp[2]
                else:
                    col = liquid_ramp[1]
                # Subtle bottom-right internal refraction bounce
                if x == cx + 3 and y in (21, 22):
                    col = liquid_ramp[2]
                put(img, x, y, col)

    # Specular glass reflections (upper shoulder & lower belly exposed in cutout)
    put(img, cx - 2, 13, WHT[6])
    put(img, cx - 3, 14, WHT[6])
    put(img, cx - 3, 15, CW[4])
    put(img, cx - 2, 20, WHT[6])
    put(img, cx - 2, 21, CW[4])

    # Glass neck & collar (y=10..12)
    for y in (10, 11):
        put(img, cx - 2, y, G[0])
        put(img, cx - 1, y, G[7])
        put(img, cx, y, G[5])
        put(img, cx + 1, y, G[3])
        put(img, cx + 2, y, G[0])
    put(img, cx - 2, 12, G[0])
    put(img, cx - 1, 12, G[6])
    put(img, cx, 12, G[4])
    put(img, cx + 1, 12, G[3])
    put(img, cx + 2, 12, G[0])

    # Flared glass lip in 3/4 top-down view (y=8..9)
    put(img, cx - 3, 8, G[0])
    put(img, cx - 2, 8, G[7])
    put(img, cx - 1, 8, G[6])
    put(img, cx, 8, G[6])
    put(img, cx + 1, 8, G[5])
    put(img, cx + 2, 8, G[4])
    put(img, cx + 3, 8, G[0])

    put(img, cx - 3, 9, G[0])
    put(img, cx - 2, 9, G[6])
    put(img, cx - 1, 9, G[7])
    put(img, cx, 9, G[5])
    put(img, cx + 1, 9, G[4])
    put(img, cx + 2, 9, G[2])
    put(img, cx + 3, 9, G[0])

    # Cork stopper rising from mouth (y=5..8)
    hline(img, cx - 1, cx + 1, 5, C[0])
    put(img, cx - 2, 6, C[0])
    put(img, cx - 1, 6, C[6])
    put(img, cx, 6, C[5])
    put(img, cx + 1, 6, C[4])
    put(img, cx + 2, 6, C[0])

    put(img, cx - 2, 7, C[0])
    put(img, cx - 1, 7, C[4])
    put(img, cx, 7, C[3])
    put(img, cx + 1, 7, C[2])
    put(img, cx + 2, 7, C[0])

    put(img, cx - 1, 8, C[3])
    put(img, cx, 8, C[2])
    put(img, cx + 1, 8, C[1])


def draw_apothecary_flask_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    W = RAMPS["wood"]
    RED = RAMPS["red"]
    BLU = RAMPS["blue"]
    STL = RAMPS["steel"]
    INK = RAMPS["ink"]
    PAV = RAMPS["pavement"]

    # Ground contact shadow
    hline(img, 2, 29, 30, PAV[1])
    hline(img, 4, 27, 30, INK[1])

    # Back wall & dark compartment interior of wooden carrier box
    hline(img, 3, 28, 13, W[0])
    hline(img, 3, 28, 14, W[5])
    hline(img, 4, 13, 14, W[6])
    hline(img, 21, 27, 14, W[4])
    draw.rectangle([3, 15, 28, 25], fill=W[0])
    draw.rectangle([4, 16, 27, 24], fill=W[1])

    # 3/4 side walls sloping forward from back board (y=13) to front board (y=18)
    # Left side wall
    put(img, 2, 14, W[0])
    put(img, 3, 14, W[6])
    put(img, 2, 15, W[6])
    put(img, 3, 15, W[5])
    put(img, 1, 16, W[0])
    put(img, 2, 16, W[6])
    put(img, 3, 16, W[5])
    put(img, 1, 17, W[0])
    put(img, 2, 17, W[6])
    put(img, 3, 17, W[4])
    # Right side wall
    put(img, 28, 14, W[4])
    put(img, 29, 14, W[0])
    put(img, 28, 15, W[4])
    put(img, 29, 15, W[3])
    put(img, 28, 16, W[3])
    put(img, 29, 16, W[4])
    put(img, 30, 16, W[0])
    put(img, 28, 17, W[2])
    put(img, 29, 17, W[3])
    put(img, 30, 17, W[0])

    # Two broad flasks: left red (cx=8), right blue (cx=23)
    draw_broad_flask(img, 8, RED)
    draw_broad_flask(img, 23, BLU)

    # High wooden carrying handle rising between the two flasks (x=11..20, y=1..18)
    hline(img, 12, 19, 1, W[0])

    # Top plane of carrying handle bar (y=2)
    put(img, 11, 2, W[0])
    put(img, 12, 2, W[6])
    put(img, 13, 2, W[6])
    put(img, 14, 2, W[5])
    put(img, 15, 2, W[5])
    put(img, 16, 2, W[5])
    put(img, 17, 2, W[5])
    put(img, 18, 2, W[4])
    put(img, 19, 2, W[4])
    put(img, 20, 2, W[0])

    # Upper front grip bar & slotted hand-hole (y=3..6)
    put(img, 11, 3, W[0])
    put(img, 12, 3, W[5])
    put(img, 13, 3, W[4])
    hline(img, 14, 17, 3, W[0])
    put(img, 18, 3, W[3])
    put(img, 19, 3, W[2])
    put(img, 20, 3, W[0])

    for y in (4, 5):
        put(img, 11, y, W[0])
        put(img, 12, y, W[5] if y == 4 else W[4])
        put(img, 13, y, W[0])
        # (14..17, 4..5) kept transparent for slotted handle grip
        put(img, 18, y, W[0])
        put(img, 19, y, W[2])
        put(img, 20, y, W[0])

    put(img, 12, 6, W[0])
    put(img, 13, 6, W[4])
    hline(img, 14, 17, 6, W[0])
    put(img, 18, 6, W[3])
    put(img, 19, 6, W[0])

    put(img, 13, 7, W[0])
    put(img, 14, 7, W[5])
    put(img, 15, 7, W[5])
    put(img, 16, 7, W[4])
    put(img, 17, 7, W[3])
    put(img, 18, 7, W[0])

    # Central upright wooden divider post (x=14..17, y=8..18)
    for y in range(8, 19):
        put(img, 14, y, W[0])
        put(img, 15, y, W[5] if y <= 13 else W[4])
        put(img, 16, y, W[3] if y <= 14 else W[2])
        put(img, 17, y, W[0])

    # Front board with semicircular cutouts exposing both flask bellies (x=1..30, y=18..29)
    # Exact semicircular open row depths for dx = -4..4 around cx=8 and cx=23
    cutout_open_y = {0: 23, 1: 23, 2: 22, 3: 21, 4: 19}

    def in_cutout(x, y):
        for cx in (8, 23):
            dx = abs(x - cx)
            if dx <= 4 and 18 <= y <= cutout_open_y[dx]:
                return True
        return False

    for y in range(18, 30):
        for x in range(1, 31):
            if in_cutout(x, y):
                continue
            # Outer border of front board
            if x in (1, 30) or y == 29:
                put(img, x, y, W[0])
                continue
            # Top inner edge of front board pillars (y=18)
            if y == 18:
                if x in (15, 16):
                    put(img, x, y, W[4] if x == 15 else W[3])
                else:
                    put(img, x, y, W[0])
                continue
            # Top thickness plane of front board pillars (y=19)
            if y == 19:
                if x in (2, 3):
                    put(img, x, y, W[6])
                elif x in (13, 14, 15, 16, 17, 18):
                    put(img, x, y, W[5] if x <= 16 else W[4])
                else:
                    put(img, x, y, W[4])
                continue

            # Check adjacency to semicircular cutout for outline & 3D thickness bevel
            adj_open_above = in_cutout(x, y - 1)
            adj_open_side = in_cutout(x - 1, y) or in_cutout(x + 1, y)
            if adj_open_above or adj_open_side:
                put(img, x, y, W[0])
            elif y >= 21 and in_cutout(x, y - 2):
                # Upward-facing 3/4 wooden bevel inside the semicircular cutout
                put(img, x, y, W[6] if x in (7, 8, 9, 22, 23) else W[5])
            else:
                # Front wooden plank grain and top-left lighting
                if x == 2:
                    col = W[4]
                elif x in (28, 29):
                    col = W[1] if x == 29 else W[2]
                elif y == 26:
                    col = W[2]
                elif y == 28:
                    col = W[2] if x < 22 else W[1]
                elif y <= 23 and x < 20:
                    col = W[4] if (x + y) % 5 != 0 else W[3]
                else:
                    col = W[3] if (x + y) % 7 != 0 else W[4]
                put(img, x, y, col)

    # Metallic joinery pins on front corners
    for px_x, hi in ((3, STL[5]), (28, STL[4])):
        put(img, px_x, 21, hi)
        put(img, px_x, 22, STL[1])
        put(img, px_x, 26, STL[4] if px_x == 3 else STL[3])
        put(img, px_x, 27, STL[1])

    return img


def draw_poppy_salve_tin():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    RED = RAMPS["red"]
    STL = RAMPS["steel"]
    PNK = RAMPS["pink"]
    INK = RAMPS["ink"]
    PAV = RAMPS["pavement"]

    # Ground contact shadow under upright lid and broad tin
    hline(img, 23, 28, 13, PAV[1])
    hline(img, 23, 26, 13, INK[1])
    hline(img, 20, 26, 14, PAV[1])
    hline(img, 5, 21, 15, PAV[1])
    hline(img, 7, 19, 15, INK[1])

    # Upright red lid tucked behind the silver rim (x=15..29, y=1..12)
    cx_lid, cy_lid = 22.0, 6.8
    lid_face = set()
    lid_flange = set()
    for y in range(1, 14):
        for x in range(15, 31):
            dx = x - cx_lid
            dy = y - cy_lid
            u = dx * 0.96 + dy * 0.24
            v = -dx * 0.24 + dy * 0.96
            d = math.hypot(u / 6.8, v / 5.7)
            if d <= 1.0:
                lid_face.add((x, y))
            # Back-right 1px rim flange thickness
            dx_f = (x - 0.9) - cx_lid
            dy_f = (y - 0.3) - cy_lid
            uf = dx_f * 0.96 + dy_f * 0.24
            vf = -dx_f * 0.24 + dy_f * 0.96
            if math.hypot(uf / 6.8, vf / 5.7) <= 1.0:
                lid_flange.add((x, y))

    lid_all = lid_face | lid_flange
    for x, y in lid_all:
        is_edge = any(
            (nx, ny) not in lid_all
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, RED[0])
        elif (x, y) not in lid_face:
            put(img, x, y, RED[1])
        else:
            dx = x - cx_lid
            dy = y - cy_lid
            u = dx * 0.96 + dy * 0.24
            v = -dx * 0.24 + dy * 0.96
            d = math.hypot(u / 6.8, v / 5.7)
            light = u + v
            if d >= 0.75:
                # Rolled lid outer bezel
                if light < -2.2:
                    col = RED[5]
                elif light < 0.5:
                    col = RED[4]
                elif light < 3.2:
                    col = RED[3]
                else:
                    col = RED[2]
            elif d >= 0.62:
                # Stamped circular lid groove
                col = RED[1] if light < 0.0 else RED[4]
            else:
                # Central red lid panel
                if light < -1.2:
                    col = RED[4]
                elif light < 2.2:
                    col = RED[3]
                else:
                    col = RED[2]
            put(img, x, y, col)

    # Subtle stamped poppy mark on upright lid center & occlusion shadow behind tin
    put(img, 23, 5, RED[4])
    put(img, 24, 5, RED[4])
    put(img, 23, 6, RED[1])
    put(img, 24, 6, RED[3])
    for y in range(4, 13):
        for x in range(15, 25):
            if (x, y) in lid_face and img.getpixel((x, y)) != RED[0]:
                if (x <= 23 and y >= 4) or (x == 24 and 6 <= y <= 12):
                    put(img, x, y, RED[1])

    # Broad shallow silver tin (x=2..23, y=5..14)
    # Column geometry for parallel-walled shallow 3/4 cylinder
    for x in range(2, 24):
        dx = abs(x - 12.5)
        if dx == 10.5:
            vline(img, x, 7, 11, STL[0])
            continue
        elif dx == 9.5:
            y_top, y_front, y_bot = 6, 9, 12
        elif dx == 8.5:
            y_top, y_front, y_bot = 6, 9, 13
        elif dx == 7.5:
            y_top, y_front, y_bot = 5, 9, 13
        else:
            y_top, y_front, y_bot = 5, 10, 14

        # Back silver rim & outline
        put(img, x, y_top, STL[0])
        if dx in (7.5, 9.5):
            for y in range(y_top + 1, y_front):
                put(img, x, y, STL[5] if x < 12 else STL[3])
        elif dx == 6.5:
            put(img, x, y_top + 1, STL[5] if x < 12 else STL[4])

        # Front silver rim
        if x <= 5:
            rim_c = STL[5] if x == 3 else STL[6]
        elif x <= 11:
            rim_c = STL[6]
        elif x <= 15:
            rim_c = STL[5]
        elif x <= 19:
            rim_c = STL[4]
        else:
            rim_c = STL[3] if x <= 21 else STL[2]
        put(img, x, y_front, rim_c)

        # Rolled lip crease right under front rim
        if y_front + 1 < y_bot:
            if x <= 5:
                lip_c = STL[3] if x == 3 else STL[4]
            elif x <= 9:
                lip_c = STL[5]
            elif x <= 14:
                lip_c = STL[3]
            elif x <= 19:
                lip_c = STL[2]
            else:
                lip_c = STL[1]
            put(img, x, y_front + 1, lip_c)

        # Gleaming shallow cylindrical silver body (anisotropic metallic bands)
        for y in range(y_front + 2, y_bot):
            if x in (3, 4):
                body_c = STL[3] if x == 3 else STL[4]
            elif x in (5, 8):
                body_c = STL[5]
            elif x in (6, 7):
                body_c = STL[6]
            elif 9 <= x <= 12:
                body_c = STL[4]
            elif 13 <= x <= 16:
                body_c = STL[3]
            elif 17 <= x <= 19:
                body_c = STL[2]
            elif x == 21:
                body_c = STL[2]
            else:
                body_c = STL[1]
            put(img, x, y, body_c)

        # Bottom outline of tin
        put(img, x, y_bot, STL[0])

    # Single spiral mound of rose salve filling the tin and peaking at center (x=4..21, y=3..9)
    salve_rows = {
        3: (10, [0, 0, 0, 0, 0]),
        4: (9, [0, 4, 5, 4, 4, 3, 0]),
        5: (7, [3, 4, 5, 1, 1, 1, 1, 3, 4, 3, 2]),
        6: (6, [3, 4, 1, 5, 4, 5, 5, 4, 1, 2, 4, 3, 2, 1]),
        7: (4, [3, 4, 5, 1, 1, 2, 1, 1, 1, 1, 1, 1, 3, 4, 3, 2, 2, 1]),
        8: (4, [2, 3, 4, 5, 5, 4, 5, 5, 4, 4, 4, 3, 4, 3, 2, 2, 1, 1]),
        9: (6, [2, 3, 3, 3, 3, 3, 3, 2, 2, 2, 2, 2, 1, 1]),
    }
    for y, (x_start, shades) in salve_rows.items():
        for i, s_idx in enumerate(shades):
            put(img, x_start + i, y, PNK[s_idx])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tipped-charcoal-sack", (32, 16), draw_tipped_charcoal_sack()),
        ("fa-apothecary-flask-carrier", (32, 32), draw_apothecary_flask_carrier()),
        ("fa-poppy-salve-tin", (32, 16), draw_poppy_salve_tin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()