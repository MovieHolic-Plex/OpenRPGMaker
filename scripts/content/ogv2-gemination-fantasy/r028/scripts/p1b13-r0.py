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


C = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE.items()}
ALLOWED_RGB = {(col[0], col[1], col[2]) for cols in C.values() for col in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, color)


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                )


def draw_ship_in_bottle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = C["wood"]
    cedar = C["cedar"]
    straw = C["straw"]
    green = C["green"]
    midori = C["midori"]
    teal = C["teal"]
    red = C["red"]
    cream = C["cream"]
    white = C["white"]
    ink = C["ink"]
    asphalt = C["asphalt"]

    # Contact shadow under oak stand
    hline(img, 5, 22, 30, ink[0])
    hline(img, 3, 24, 29, ink[0])
    px(img, 2, 28, asphalt[0])
    px(img, 24, 28, asphalt[0])

    # Back fork prong tips of oak stand peeking behind upper bottle contour (3/4 top-down)
    hline(img, 6, 8, 3, wood[0])
    px(img, 6, 4, wood[0])
    px(img, 7, 4, wood[5])
    px(img, 8, 4, wood[3])
    px(img, 9, 4, wood[0])

    hline(img, 17, 19, 3, wood[0])
    px(img, 17, 4, wood[0])
    px(img, 18, 4, wood[5])
    px(img, 19, 4, wood[3])
    px(img, 20, 4, wood[0])

    # Oak stand base plinth (top plane y=23..26, front face y=27..28)
    rect(img, 3, 24, 23, 28, wood[0])
    rect(img, 4, 24, 22, 26, wood[4])
    hline(img, 5, 21, 24, wood[5])
    hline(img, 10, 15, 25, wood[5])
    px(img, 11, 26, wood[3])
    px(img, 14, 26, wood[3])
    # Shadow cast by bottle onto stand top
    hline(img, 6, 20, 24, wood[1])
    hline(img, 9, 17, 25, wood[2])
    # Stand front vertical thickness face
    hline(img, 4, 17, 27, wood[3])
    hline(img, 18, 22, 27, wood[2])
    hline(img, 4, 15, 28, wood[2])
    hline(img, 16, 22, 28, wood[1])
    hline(img, 4, 22, 29, wood[0])

    # Broad green glass bottle outer silhouette & dark green outline
    bottle_spans = {
        2: (8, 20),
        3: (6, 22),
        21: (6, 22),
        22: (7, 21),
        23: (9, 19),
        24: (10, 18),
        25: (11, 17),
        26: (10, 18),
        27: (10, 18),
    }
    for x in range(4, 21):
        bottle_spans[x] = (5, 23)

    # Fill bottle outline first
    for x, (y1, y2) in bottle_spans.items():
        vline(img, x, y1, y2, green[0])

    # Bottle interior fill (translucent dark bottle-green backdrop)
    for x in range(4, 21):
        vline(img, x, 6, 8, green[2])
        vline(img, x, 9, 18, green[1])
        vline(img, x, 19, 22, midori[1])

    vline(img, 3, 7, 21, green[3])
    vline(img, 4, 6, 13, green[4])
    vline(img, 4, 14, 21, green[2])
    # 3/4 view indented glass punt shadow on left base
    vline(img, 5, 9, 18, green[1])
    vline(img, 5, 11, 16, midori[1])

    # Tapering shoulder interior on right
    vline(img, 21, 7, 21, midori[2])
    vline(img, 21, 9, 18, midori[1])
    vline(img, 22, 8, 20, midori[2])
    vline(img, 22, 10, 17, midori[1])
    vline(img, 23, 10, 18, green[2])
    vline(img, 24, 11, 17, green[2])
    vline(img, 25, 12, 16, green[3])

    # Cork visible inside translucent green glass neck
    vline(img, 24, 13, 15, midori[4])
    vline(img, 25, 12, 15, midori[5])
    px(img, 25, 16, midori[3])

    # Sea putty inside lower curve of bottle
    hline(img, 5, 20, 19, teal[2])
    hline(img, 5, 20, 20, teal[1])
    hline(img, 5, 19, 21, green[1])
    # Bottom inner glass wall refraction highlight
    hline(img, 5, 19, 22, green[3])
    hline(img, 8, 16, 22, green[4])
    # Tiny sea wave glints around hull
    px(img, 6, 19, teal[4])
    px(img, 19, 19, teal[4])
    px(img, 20, 19, teal[3])

    # Miniature ship inside bottle: masts, bowsprit & subtle rigging
    vline(img, 10, 8, 16, cedar[3])
    vline(img, 15, 8, 16, cedar[3])
    px(img, 19, 16, cedar[4])
    px(img, 20, 15, cedar[5])
    px(img, 21, 15, cedar[4])
    # Delicate rigging threads
    px(img, 19, 13, midori[4])
    px(img, 20, 14, midori[4])
    px(img, 13, 12, midori[3])
    px(img, 13, 14, midori[3])

    # Two distinct cream sails (left aft sail x=8..12, gap x=13, right fore sail x=14..18)
    # Left cream sail
    hline(img, 8, 11, 9, cream[6])
    rect(img, 8, 10, 12, 13, cream[5])
    vline(img, 8, 10, 12, cream[6])
    vline(img, 9, 9, 12, cream[6])
    vline(img, 12, 10, 14, cream[3])
    hline(img, 8, 11, 14, cream[4])
    hline(img, 8, 11, 15, cream[2])
    px(img, 10, 15, cream[1])

    # Right cream sail
    hline(img, 14, 17, 9, cream[6])
    rect(img, 14, 10, 18, 13, cream[5])
    vline(img, 14, 10, 12, cream[6])
    vline(img, 15, 9, 12, cream[6])
    vline(img, 18, 10, 14, cream[3])
    hline(img, 14, 17, 14, cream[4])
    hline(img, 14, 17, 15, cream[2])
    px(img, 15, 15, cream[1])

    # Red model hull (x=7..19, y=16..19)
    px(img, 7, 16, red[3])
    px(img, 8, 16, red[5])
    hline(img, 9, 16, 16, cedar[4])  # 3/4 visible wooden deck sheer
    px(img, 17, 16, red[4])
    px(img, 18, 16, red[5])
    px(img, 19, 16, red[3])

    px(img, 7, 17, red[2])
    hline(img, 8, 14, 17, red[4])
    px(img, 9, 17, red[5])
    px(img, 10, 17, red[5])
    hline(img, 15, 18, 17, red[3])
    px(img, 19, 17, red[1])

    px(img, 7, 18, red[0])
    hline(img, 8, 13, 18, red[3])
    hline(img, 14, 17, 18, red[2])
    px(img, 18, 18, red[0])

    px(img, 8, 19, red[0])
    hline(img, 9, 16, 19, red[1])
    px(img, 17, 19, red[0])

    # Upper green glass wall & crisp curved specular highlights
    hline(img, 4, 20, 6, green[4])
    hline(img, 6, 11, 7, white[6])
    px(img, 12, 7, green[5])
    px(img, 13, 7, green[4])
    hline(img, 14, 18, 7, white[5])
    px(img, 19, 7, green[5])
    px(img, 20, 7, green[4])
    px(img, 21, 7, green[4])
    px(img, 21, 8, green[5])
    px(img, 22, 8, green[4])
    px(img, 22, 9, white[5])
    px(img, 23, 10, green[5])
    px(img, 24, 11, white[5])
    px(img, 6, 11, green[4])
    px(img, 6, 12, green[3])

    # Flared glass bottle lip ring (x=26..27, y=10..18)
    px(img, 26, 11, green[5])
    px(img, 27, 11, white[5])
    vline(img, 26, 12, 14, green[4])
    vline(img, 27, 12, 14, green[3])
    vline(img, 26, 15, 17, green[2])
    vline(img, 27, 15, 17, green[1])

    # Cork stopper protruding from neck (x=28..30, y=11..17)
    hline(img, 28, 29, 11, cedar[0])
    hline(img, 28, 29, 17, cedar[0])
    vline(img, 30, 12, 16, cedar[0])
    px(img, 28, 12, straw[5])
    px(img, 29, 12, straw[4])
    px(img, 28, 13, cedar[5])
    px(img, 29, 13, cedar[4])
    px(img, 28, 14, cedar[4])
    px(img, 29, 14, cedar[2])  # cork pore texture
    px(img, 28, 15, cedar[3])
    px(img, 29, 15, cedar[3])
    px(img, 28, 16, cedar[2])
    px(img, 29, 16, cedar[1])

    # Front fork prongs of oak stand cradling the lower curve of the bottle
    for fx in (6, 17):
        # Left prong rising over front belly of bottle
        hline(img, fx, fx + 2, 18, wood[0])
        vline(img, fx - 1, 19, 25, wood[0])
        vline(img, fx + 3, 21, 25, wood[0])
        px(img, fx + 3, 19, wood[0])
        px(img, fx + 3, 20, wood[0])
        # Fork inner U-dip under bottle curve
        px(img, fx + 2, 19, wood[4])
        px(img, fx, 19, wood[6])
        px(img, fx + 1, 19, wood[5])
        vline(img, fx, 20, 25, wood[5])
        vline(img, fx + 1, 20, 25, wood[4])
        vline(img, fx + 2, 20, 25, wood[3])
        px(img, fx + 2, 24, wood[2])
        px(img, fx + 2, 25, wood[2])
        hline(img, fx, fx + 2, 26, wood[3])

    return img


def draw_lifeboat_jacket():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yel = C["yellow"]
    straw = C["straw"]
    kuro = C["kuro"]
    steel = C["steel"]
    ink = C["ink"]
    pave = C["pavement"]

    # Contact shadow on quay
    hline(img, 5, 14, 28, ink[0])
    hline(img, 18, 28, 28, ink[0])
    hline(img, 16, 18, 29, ink[0])
    px(img, 4, 27, pave[0])
    px(img, 28, 27, pave[0])
    hline(img, 2, 3, 22, pave[0])
    hline(img, 28, 30, 22, pave[0])

    # Recessed back interior canvas beneath deep neck notch & open front gap
    hline(img, 12, 19, 7, yel[0])
    rect(img, 12, 8, 19, 13, straw[1])
    vline(img, 13, 8, 13, yel[0])  # cast shadow from left thick panel
    px(img, 15, 9, straw[2])
    px(img, 16, 9, straw[2])
    px(img, 16, 10, straw[2])
    rect(img, 14, 14, 17, 24, straw[0])
    vline(img, 15, 14, 24, yel[0])
    hline(img, 15, 16, 25, yel[0])

    # --- LEFT THICK FRONT PANEL (x=4..14, y=3..27) ---
    # Shoulder lobe
    hline(img, 7, 11, 3, yel[0])
    px(img, 6, 4, yel[0])
    hline(img, 7, 10, 4, yel[5])
    px(img, 11, 4, yel[4])
    px(img, 12, 4, yel[0])

    px(img, 5, 5, yel[0])
    px(img, 6, 5, yel[5])
    hline(img, 7, 11, 5, yel[4])
    px(img, 12, 5, yel[0])

    px(img, 5, 6, yel[0])
    px(img, 6, 6, yel[4])
    hline(img, 7, 11, 6, yel[3])
    px(img, 12, 6, yel[0])

    px(img, 5, 7, yel[0])
    hline(img, 6, 11, 7, yel[1])
    px(img, 12, 7, yel[0])

    # Upper chest cork tier framing left wall of deep neck notch (y=8..12)
    vline(img, 4, 8, 12, yel[0])
    vline(img, 12, 8, 12, yel[1])  # inner 3D bevel dropping into neck notch
    vline(img, 13, 9, 12, yel[0])
    rect(img, 5, 8, 11, 11, yel[3])
    hline(img, 5, 7, 8, yel[5])
    hline(img, 9, 11, 8, yel[5])
    hline(img, 5, 7, 9, yel[4])
    hline(img, 9, 10, 9, yel[4])
    vline(img, 8, 8, 11, yel[2])  # cork block seam
    hline(img, 5, 11, 11, yel[2])
    hline(img, 5, 11, 12, yel[1])

    # Mid chest cork tier below neck notch (y=13..17, x=4..14)
    vline(img, 4, 13, 17, yel[0])
    px(img, 13, 12, yel[0])
    px(img, 14, 13, yel[0])
    vline(img, 14, 14, 17, yel[1])
    vline(img, 15, 14, 17, yel[0])
    rect(img, 5, 13, 13, 16, yel[3])
    hline(img, 5, 8, 13, yel[5])
    hline(img, 10, 13, 13, yel[5])
    hline(img, 5, 8, 14, yel[4])
    hline(img, 10, 12, 14, yel[4])
    vline(img, 9, 13, 16, yel[2])  # cork block seam
    hline(img, 5, 13, 16, yel[2])
    hline(img, 5, 13, 17, yel[1])

    # Lower waist cork tier with thick 3/4 front block face (y=21..27, x=4..14)
    vline(img, 4, 21, 26, yel[0])
    vline(img, 14, 21, 25, yel[1])
    px(img, 14, 26, yel[0])
    vline(img, 15, 21, 25, yel[0])
    rect(img, 5, 21, 13, 24, yel[3])
    hline(img, 5, 8, 21, yel[4])
    hline(img, 10, 13, 21, yel[4])
    hline(img, 5, 8, 24, yel[4])  # front upper ridge highlight
    hline(img, 10, 13, 24, yel[4])
    vline(img, 9, 21, 24, yel[2])
    # 3D vertical front thickness face of thick cork panels
    hline(img, 5, 8, 25, yel[2])
    px(img, 9, 25, yel[1])
    hline(img, 10, 13, 25, yel[2])
    hline(img, 5, 13, 26, yel[1])
    hline(img, 5, 13, 27, yel[0])

    # --- RIGHT THICK FRONT PANEL (x=17..28, y=3..27) ---
    # Shoulder lobe
    hline(img, 20, 24, 3, yel[0])
    px(img, 19, 4, yel[0])
    hline(img, 20, 23, 4, yel[5])
    px(img, 24, 4, yel[3])
    px(img, 25, 4, yel[0])

    px(img, 19, 5, yel[0])
    px(img, 20, 5, yel[4])
    hline(img, 21, 24, 5, yel[3])
    px(img, 25, 5, yel[2])
    px(img, 26, 5, yel[0])

    px(img, 19, 6, yel[0])
    hline(img, 20, 24, 6, yel[3])
    px(img, 25, 6, yel[2])
    px(img, 26, 6, yel[0])

    px(img, 19, 7, yel[0])
    hline(img, 20, 25, 7, yel[1])
    px(img, 26, 7, yel[0])

    # Upper chest cork tier framing right wall of deep neck notch (y=8..12)
    vline(img, 18, 9, 12, yel[0])
    vline(img, 19, 8, 12, yel[4])  # lit left-facing inner notch bevel
    vline(img, 26, 8, 12, yel[1])
    vline(img, 27, 8, 12, yel[0])
    rect(img, 20, 8, 25, 11, yel[3])
    hline(img, 20, 21, 8, yel[5])
    hline(img, 23, 25, 8, yel[4])
    px(img, 20, 9, yel[4])
    vline(img, 22, 8, 11, yel[2])
    hline(img, 20, 25, 11, yel[2])
    hline(img, 19, 26, 12, yel[1])

    # Mid chest cork tier (y=13..17, x=17..28)
    px(img, 18, 12, yel[0])
    px(img, 17, 13, yel[0])
    vline(img, 16, 14, 17, yel[0])
    vline(img, 17, 14, 17, yel[4])
    vline(img, 27, 13, 17, yel[1])
    vline(img, 28, 13, 17, yel[0])
    rect(img, 18, 13, 26, 16, yel[3])
    hline(img, 18, 21, 13, yel[5])
    hline(img, 23, 26, 13, yel[4])
    hline(img, 18, 21, 14, yel[4])
    vline(img, 22, 13, 16, yel[2])
    hline(img, 18, 26, 16, yel[2])
    hline(img, 17, 26, 17, yel[1])

    # Lower waist cork tier with thick 3/4 front & right block faces (y=21..27, x=17..28)
    vline(img, 16, 21, 25, yel[0])
    px(img, 17, 26, yel[0])
    vline(img, 27, 21, 26, yel[1])
    vline(img, 28, 21, 26, yel[0])
    rect(img, 17, 21, 26, 24, yel[3])
    hline(img, 17, 21, 21, yel[4])
    hline(img, 23, 26, 21, yel[4])
    hline(img, 18, 21, 24, yel[4])
    hline(img, 23, 26, 24, yel[3])
    vline(img, 22, 21, 24, yel[2])
    # 3D vertical front thickness face
    hline(img, 18, 21, 25, yel[2])
    px(img, 22, 25, yel[1])
    hline(img, 23, 26, 25, yel[2])
    hline(img, 18, 27, 26, yel[1])
    hline(img, 18, 27, 27, yel[0])

    # --- LOOSE BLACK BELT (kuro ramp, never #000000) ---
    # Left slack side loop (x=2..4, y=17..21)
    hline(img, 3, 4, 17, kuro[0])
    vline(img, 2, 18, 20, kuro[0])
    hline(img, 3, 4, 21, kuro[0])
    px(img, 3, 18, kuro[4])
    px(img, 3, 19, kuro[3])
    px(img, 3, 20, kuro[1])

    # Right slack side loop (x=28..30, y=17..21)
    hline(img, 28, 29, 17, kuro[0])
    vline(img, 30, 18, 20, kuro[0])
    hline(img, 28, 29, 21, kuro[0])
    px(img, 29, 18, kuro[3])
    px(img, 29, 19, kuro[2])
    px(img, 29, 20, kuro[1])

    # Main waist belt across left & right panels
    hline(img, 4, 13, 18, kuro[0])
    hline(img, 4, 12, 19, kuro[3])
    hline(img, 5, 9, 19, kuro[4])
    hline(img, 4, 11, 20, kuro[2])
    hline(img, 4, 10, 21, kuro[0])

    hline(img, 19, 28, 18, kuro[0])
    hline(img, 19, 28, 19, kuro[3])
    hline(img, 25, 28, 19, kuro[2])
    hline(img, 20, 28, 20, kuro[1])
    hline(img, 21, 28, 21, kuro[0])

    # Mustard canvas belt keeper loops on left (x=7) and right (x=24)
    vline(img, 7, 18, 20, yel[4])
    px(img, 7, 20, yel[2])
    vline(img, 24, 18, 20, yel[3])
    px(img, 24, 20, yel[1])

    # Left unbuckled belt end drooping forward with steel buckle (x=11..15, y=19..23)
    px(img, 11, 21, kuro[0])
    px(img, 11, 22, kuro[0])
    px(img, 12, 20, kuro[3])
    px(img, 13, 19, kuro[3])
    px(img, 13, 20, kuro[2])
    px(img, 14, 19, kuro[0])
    px(img, 14, 20, kuro[0])
    # Steel buckle
    rect(img, 12, 21, 15, 23, steel[0])
    px(img, 12, 21, steel[6])
    px(img, 13, 21, steel[5])
    px(img, 14, 21, steel[4])
    px(img, 12, 22, steel[5])
    px(img, 13, 22, kuro[1])
    px(img, 14, 22, steel[4])
    px(img, 12, 23, steel[3])
    px(img, 13, 23, steel[4])
    px(img, 14, 23, steel[2])
    hline(img, 12, 14, 24, steel[0])

    # Right loose belt strap tail draping diagonally down onto quay (x=16..20, y=19..28)
    px(img, 18, 19, kuro[0])
    px(img, 18, 20, kuro[3])
    px(img, 19, 20, kuro[2])
    px(img, 20, 20, kuro[0])

    px(img, 17, 20, kuro[0])
    px(img, 17, 21, kuro[0])
    px(img, 18, 21, kuro[4])
    px(img, 19, 21, kuro[2])
    px(img, 20, 21, kuro[0])

    px(img, 17, 22, kuro[3])
    px(img, 18, 22, kuro[2])
    px(img, 19, 22, kuro[0])
    px(img, 16, 22, kuro[0])

    px(img, 16, 23, kuro[0])
    px(img, 17, 23, kuro[4])
    px(img, 18, 23, kuro[2])
    px(img, 19, 23, kuro[0])

    px(img, 16, 24, kuro[0])
    px(img, 17, 24, kuro[3])
    px(img, 18, 24, kuro[1])
    px(img, 19, 24, kuro[0])

    px(img, 15, 25, kuro[0])
    px(img, 16, 25, kuro[4])
    px(img, 17, 25, kuro[2])
    px(img, 18, 25, kuro[0])

    px(img, 15, 26, kuro[0])
    px(img, 16, 26, kuro[3])
    px(img, 17, 26, kuro[1])
    px(img, 18, 26, kuro[0])

    # Metal aglet tip at end of loose strap
    px(img, 15, 27, steel[0])
    px(img, 16, 27, steel[5])
    px(img, 17, 27, steel[3])
    px(img, 18, 27, steel[0])
    hline(img, 16, 17, 28, kuro[0])

    return img


def draw_sea_chest_desk():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    navy = C["navy"]
    wood = C["wood"]
    cedar = C["cedar"]
    dwood = C["darkwood"]
    yel = C["yellow"]
    cream = C["cream"]
    ink = C["ink"]
    asphalt = C["asphalt"]

    # Contact shadow under squat sea chest
    hline(img, 4, 27, 30, ink[0])
    hline(img, 9, 22, 29, ink[0])
    px(img, 3, 29, asphalt[0])
    px(img, 28, 29, asphalt[0])

    # --- UPRIGHT BACK TOP PLANE (y=2..7, x=4..27) ---
    hline(img, 5, 26, 2, navy[0])
    hline(img, 5, 7, 2, yel[0])
    hline(img, 24, 26, 2, yel[0])
    vline(img, 4, 3, 14, navy[0])
    vline(img, 27, 3, 14, navy[0])

    rect(img, 5, 3, 26, 6, navy[3])
    rect(img, 5, 3, 17, 5, navy[4])
    hline(img, 8, 19, 6, navy[5])
    hline(img, 20, 23, 6, navy[4])

    # Brass corner mounts on chest top plane
    rect(img, 5, 3, 6, 4, yel[4])
    px(img, 5, 3, yel[5])
    rect(img, 25, 3, 26, 4, yel[3])
    px(img, 25, 3, yel[4])
    hline(img, 5, 6, 6, yel[4])
    hline(img, 25, 26, 6, yel[3])

    # Top cabinet header bar
    hline(img, 5, 26, 7, navy[1])
    px(img, 15, 7, yel[3])
    px(img, 16, 7, yel[2])

    # --- UPRIGHT BACK INTERIOR WITH THREE PIGEONHOLES (y=8..13, x=5..26) ---
    # Navy outer side walls framing open desk interior
    vline(img, 5, 8, 13, navy[3])
    vline(img, 6, 8, 13, navy[2])
    vline(img, 25, 8, 13, navy[2])
    vline(img, 26, 8, 13, navy[1])

    # Warm oak/cedar interior cabinet frame (x=7..24, y=8..13)
    rect(img, 7, 8, 24, 13, cedar[3])
    hline(img, 7, 16, 8, cedar[4])
    vline(img, 7, 8, 13, cedar[4])
    vline(img, 24, 8, 13, wood[3])

    # Three distinct symmetric arched pigeonholes:
    # P1: x=8..11, Divider1: x=12..13, P2: x=14..17, Divider2: x=18..19, P3: x=20..23
    for px1 in (8, 14, 20):
        rect(img, px1, 9, px1 + 3, 12, dwood[0])
        hline(img, px1, px1 + 3, 12, dwood[1])
        hline(img, px1, px1 + 3, 13, wood[1])
        # Arched top corners of each pigeonhole
        px(img, px1, 9, wood[2])
        px(img, px1 + 3, 9, wood[2])

    # Vertical wooden dividers between pigeonholes
    for dx in (12, 18):
        vline(img, dx, 9, 13, wood[3])
        vline(img, dx + 1, 9, 13, cedar[4])
        px(img, dx + 1, 13, cedar[3])

    # Small tucked paper slips at bottom of P1 and P3 (leaving dark upper cubbies crisp)
    hline(img, 9, 10, 12, cream[5])
    hline(img, 9, 10, 13, cream[3])
    px(img, 21, 12, cream[5])
    px(img, 22, 12, cream[4])
    hline(img, 21, 22, 13, cream[3])

    # --- BROAD PROJECTING BRASS-HINGED WRITING FLAP (y=14..22, x=2..29) ---
    # Hinge crease at y=14
    hline(img, 5, 26, 14, wood[2])

    # Flap steps outward as it projects forward toward viewer (x=3..28 at y=15, x=2..29 at y=16..22)
    px(img, 3, 15, wood[0])
    px(img, 28, 15, wood[0])
    hline(img, 4, 27, 15, cedar[4])
    vline(img, 2, 16, 21, navy[0])
    vline(img, 29, 16, 21, navy[0])

    # Flap top writing surface (y=16..20, x=3..28)
    rect(img, 3, 16, 28, 20, cedar[4])
    # Lit left/front wooden frame molding around writing bed
    hline(img, 3, 20, 16, cedar[5])
    vline(img, 3, 16, 20, cedar[5])
    vline(img, 4, 16, 19, cedar[5])
    vline(img, 27, 16, 20, cedar[3])
    vline(img, 28, 16, 20, wood[4])
    # Slightly inset warm wood desk surface
    rect(img, 6, 16, 25, 19, cedar[3])
    hline(img, 6, 18, 16, cedar[4])
    hline(img, 6, 14, 17, cedar[4])
    # Crisp front-top bevel highlight of projecting flap
    hline(img, 3, 22, 20, cedar[6])
    hline(img, 23, 28, 20, cedar[5])

    # Two broad brass strap hinges bridging cabinet and projecting flap (x=8..11 & x=20..23, y=13..15)
    for hx in (8, 20):
        px(img, hx, 13, yel[2])
        px(img, hx + 1, 13, yel[4])
        px(img, hx + 2, 13, yel[4])
        px(img, hx + 3, 13, yel[1])

        px(img, hx, 14, yel[1])
        px(img, hx + 1, 14, yel[5])
        px(img, hx + 2, 14, yel[4])
        px(img, hx + 3, 14, yel[0])

        px(img, hx, 15, yel[2])
        px(img, hx + 1, 15, yel[5])
        px(img, hx + 2, 15, yel[3])
        px(img, hx + 3, 15, yel[1])

    # Brass quadrant side stays supporting the projecting flap
    px(img, 6, 12, yel[4])
    px(img, 5, 14, yel[5])
    px(img, 4, 16, yel[3])

    px(img, 25, 12, yel[3])
    px(img, 26, 14, yel[4])
    px(img, 27, 16, yel[2])

    # Small cream parchment writing sheet resting on open flap
    rect(img, 12, 16, 17, 19, cream[5])
    hline(img, 12, 16, 16, cream[6])
    vline(img, 12, 16, 18, cream[6])
    hline(img, 13, 16, 17, ink[2])
    hline(img, 13, 15, 18, ink[2])

    # Front vertical edge thickness of projecting flap (y=21..22, x=3..28)
    hline(img, 3, 20, 21, navy[3])
    hline(img, 21, 28, 21, navy[2])
    # Brass corner bindings & center lock hasp on front edge of flap
    hline(img, 3, 5, 20, yel[5])
    hline(img, 3, 5, 21, yel[3])
    hline(img, 26, 28, 20, yel[4])
    hline(img, 26, 28, 21, yel[2])
    hline(img, 15, 16, 20, yel[5])
    hline(img, 15, 16, 21, yel[3])
    # Flap bottom outline
    hline(img, 3, 28, 22, navy[0])

    # --- SQUAT NAVY SEA CHEST LOWER BODY (y=23..29, x=4..27) ---
    vline(img, 4, 23, 28, navy[0])
    vline(img, 27, 23, 28, navy[0])

    # Deep overhang shadow cast by projecting flap onto lower chest face
    hline(img, 5, 26, 23, navy[0])
    hline(img, 5, 26, 24, navy[1])

    # Squat navy chest front drawer/panel
    rect(img, 5, 25, 26, 27, navy[2])
    rect(img, 5, 25, 16, 27, navy[3])
    vline(img, 25, 25, 27, navy[1])
    vline(img, 26, 25, 27, navy[1])

    # Central brass escutcheon / drawer pull
    hline(img, 14, 17, 26, yel[4])
    px(img, 14, 26, yel[5])
    hline(img, 15, 16, 27, yel[2])

    # Heavy brass bottom corner brackets
    px(img, 5, 26, yel[4])
    hline(img, 5, 7, 27, yel[4])
    px(img, 5, 27, yel[5])
    hline(img, 5, 8, 28, yel[3])

    px(img, 26, 26, yel[3])
    hline(img, 24, 26, 27, yel[3])
    hline(img, 23, 26, 28, yel[2])

    # Squat plinth feet & recessed lower apron
    hline(img, 9, 22, 28, navy[0])
    hline(img, 5, 8, 29, navy[0])
    hline(img, 23, 26, 29, navy[0])

    # Side sea-chest drop handles peeking out left (x=2..3) & right (x=28..29)
    vline(img, 2, 24, 26, yel[0])
    px(img, 3, 24, yel[4])
    px(img, 3, 25, yel[3])
    px(img, 3, 26, yel[1])
    px(img, 3, 27, yel[0])

    vline(img, 29, 24, 26, yel[0])
    px(img, 28, 24, yel[3])
    px(img, 28, 25, yel[2])
    px(img, 28, 26, yel[1])
    px(img, 28, 27, yel[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-harbor-ship-in-bottle": draw_ship_in_bottle(),
        "fa-harbor-lifeboat-jacket": draw_lifeboat_jacket(),
        "fa-harbor-sea-chest-desk": draw_sea_chest_desk(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()