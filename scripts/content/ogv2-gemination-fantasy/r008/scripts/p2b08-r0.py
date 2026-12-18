import sys
import os
import math
import random
import pathlib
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
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_rhubarb_forcer():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    aka = PAL["aka"]
    soil = PAL["soil"]
    asphalt = PAL["asphalt"]
    pink = PAL["pink"]
    maple = PAL["maple"]
    straw = PAL["straw"]
    moss = PAL["moss"]

    # Soft opaque ground contact shadow
    hline(img, 2, 13, 27, soil[0])
    hline(img, 1, 14, 28, asphalt[0])
    hline(img, 3, 13, 29, asphalt[0])
    hline(img, 5, 11, 30, asphalt[0])

    # Bell-shaped terracotta body profile: y -> (xl, xr)
    profile = {
        8: (4, 11),
        9: (3, 12),
        10: (3, 12),
        11: (3, 12),
        12: (3, 12),
        13: (3, 12),
        14: (2, 13),
        15: (2, 13),
        16: (2, 13),
        17: (2, 13),
        18: (2, 13),
        19: (2, 13),
        20: (2, 13),
        21: (2, 13),
        22: (2, 13),
        23: (1, 14),
        24: (1, 14),
        25: (1, 14),
        26: (2, 13),
        27: (4, 11),
    }

    for y, (xl, xr) in profile.items():
        span = max(1, xr - xl)
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px(img, x, y, aka[0])
                continue
            t = (x - xl) / span
            if t < 0.22:
                col = aka[4]
            elif t < 0.45:
                col = aka[6]
            elif t < 0.66:
                col = aka[5]
            elif t < 0.82:
                col = aka[3]
            else:
                col = aka[2] if y < 18 else aka[1]
            px(img, x, y, col)

    # Bottom rim outline of the terracotta skirt
    for x in (2, 3, 12, 13):
        px(img, x, 26, aka[0])
    hline(img, 4, 11, 27, aka[0])
    px(img, 1, 25, aka[0])
    px(img, 14, 25, aka[0])

    # Upper specular dome sheen (top-left lighting)
    for y in (10, 11, 12):
        px(img, 5, y, aka[7])
    px(img, 6, 10, aka[7])

    # Cast shadow under the removable lid collar
    hline(img, 4, 11, 9, aka[2])
    px(img, 9, 9, aka[1])
    px(img, 10, 9, aka[1])
    px(img, 11, 9, aka[1])

    # Curved 3/4 horizontal mid-belly rib showing cylindrical curvature
    for x in range(3, 13):
        if x in (3, 12):
            ry = 15
        elif x in (4, 5, 10, 11):
            ry = 16
        else:
            ry = 17
        hi = aka[7] if x in (4, 5, 6) else (aka[6] if x < 9 else aka[4])
        lo = aka[3] if x < 7 else (aka[2] if x < 10 else aka[1])
        px(img, x, ry, hi)
        px(img, x, ry + 1, lo)

    # Curved 3/4 flared foot rim highlight and crease
    for x in range(2, 14):
        if x in (2, 13):
            fy = 23
        elif x in (3, 4, 11, 12):
            fy = 24
        else:
            fy = 25
        hi = aka[6] if x < 7 else (aka[5] if x < 10 else aka[3])
        px(img, x, fy, hi)
        if fy - 1 >= 22:
            px(img, x, fy - 1, aka[3] if x < 8 else aka[2])

    # Subtle weathered clay speckles & damp moss touch on right base
    px(img, 4, 19, aka[5])
    px(img, 8, 13, aka[4])
    px(img, 9, 20, aka[2])
    px(img, 11, 22, moss[2])
    px(img, 12, 24, moss[1])

    # 3/4 top-down removable lid (broad elliptical top plane + overhanging collar)
    hline(img, 5, 10, 3, aka[0])
    # y=4 lid upper back plane
    px(img, 4, 4, aka[0])
    px(img, 5, 4, aka[6])
    px(img, 6, 4, aka[7])
    px(img, 7, 4, aka[6])
    px(img, 8, 4, aka[5])
    px(img, 9, 4, aka[5])
    px(img, 10, 4, aka[4])
    px(img, 11, 4, aka[0])
    # y=5..6 lid broad top plane
    for y in (5, 6):
        px(img, 3, y, aka[0])
        px(img, 4, y, aka[6])
        px(img, 5, y, aka[7] if y == 5 else aka[6])
        px(img, 6, y, aka[6])
        px(img, 7, y, aka[6])
        px(img, 8, y, aka[5])
        px(img, 9, y, aka[5])
        px(img, 10, y, aka[4])
        px(img, 11, y, aka[3])
        px(img, 12, y, aka[0])
    # y=7 front rim thickness of lid
    px(img, 3, 7, aka[0])
    px(img, 4, 7, aka[5])
    px(img, 5, 7, aka[6])
    px(img, 6, 7, aka[5])
    px(img, 7, 7, aka[5])
    px(img, 8, 7, aka[4])
    px(img, 9, 7, aka[3])
    px(img, 10, 7, aka[2])
    px(img, 11, 7, aka[1])
    px(img, 12, 7, aka[0])
    # y=8 bottom overhang outline of lid curving down across front
    px(img, 4, 8, aka[0])
    hline(img, 5, 10, 8, aka[0])
    px(img, 11, 8, aka[0])

    # Knobbed handle centered on top plane of lid (y=1..5)
    hline(img, 7, 8, 1, aka[0])
    px(img, 6, 2, aka[0])
    px(img, 7, 2, aka[7])
    px(img, 8, 2, aka[6])
    px(img, 9, 2, aka[0])
    px(img, 6, 3, aka[0])
    px(img, 7, 3, aka[5])
    px(img, 8, 3, aka[3])
    px(img, 9, 3, aka[0])
    px(img, 7, 4, aka[3])
    px(img, 8, 4, aka[1])
    px(img, 9, 4, aka[2])  # small contact shadow of knob on lid top

    # Chipped front lip arch exposing rhubarb crown underneath (x=4..8, y=22..26)
    px(img, 5, 22, aka[0])
    px(img, 6, 22, aka[0])
    px(img, 7, 22, aka[0])
    px(img, 4, 23, aka[0])
    px(img, 5, 23, aka[6])  # raw light terracotta chip edge
    px(img, 6, 23, aka[0])
    px(img, 7, 23, aka[5])
    px(img, 8, 23, aka[0])
    px(img, 4, 24, aka[6])
    px(img, 8, 24, aka[0])
    px(img, 8, 25, aka[0])

    # Rhubarb crown and dark soil glimpsed inside the chip
    px(img, 5, 24, maple[2])
    px(img, 6, 24, maple[3])
    px(img, 7, 24, soil[1])
    px(img, 7, 25, maple[1])
    px(img, 8, 26, soil[0])

    # One folded pink rhubarb stalk escaping under the chipped front lip
    # Upper emerging stalk + folded front-left knuckle (x=3..6, y=24..27)
    px(img, 3, 25, pink[0])
    px(img, 4, 25, pink[4])
    px(img, 5, 25, pink[5])
    px(img, 6, 25, pink[2])

    px(img, 3, 26, pink[0])
    px(img, 4, 26, pink[5])
    px(img, 5, 26, pink[3])
    px(img, 6, 26, pink[0])  # inner fold crease
    px(img, 7, 26, pink[0])
    px(img, 8, 26, pink[0])

    # Lower folded stalk arm extending right across foreground (x=3..9, y=27..29)
    px(img, 3, 27, pink[0])
    px(img, 4, 27, pink[4])
    px(img, 5, 27, pink[5])
    px(img, 6, 27, pink[5])
    px(img, 7, 27, pink[4])
    px(img, 8, 27, pink[3])
    px(img, 9, 27, pink[0])

    px(img, 4, 28, pink[0])
    px(img, 5, 28, pink[2])
    px(img, 6, 28, pink[3])
    px(img, 7, 28, pink[3])
    px(img, 8, 28, pink[2])
    px(img, 9, 28, pink[2])

    hline(img, 5, 9, 29, pink[0])

    # Pale crinkled yellow-green forced leaf bud at stalk tip (x=10..12, y=27..30)
    px(img, 10, 27, straw[0])
    px(img, 11, 27, straw[0])
    px(img, 10, 28, straw[4])
    px(img, 11, 28, straw[5])
    px(img, 12, 28, straw[0])
    px(img, 10, 29, moss[3])
    px(img, 11, 29, straw[3])
    px(img, 12, 29, straw[0])
    px(img, 10, 30, straw[0])
    px(img, 11, 30, straw[0])

    return img


def draw_water_can():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    mid = PAL["midori"]
    yel = PAL["yellow"]
    teal = PAL["teal"]
    glass = PAL["glass"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow
    hline(img, 5, 18, 14, asphalt[0])
    hline(img, 6, 17, 15, asphalt[0])
    hline(img, 19, 22, 14, asphalt[1])

    # Squat sage-green reservoir body (x=5..18, y=5..14)
    for y in range(6, 14):
        xl = 6 if y == 13 else 5
        xr = 17 if y == 13 else 18
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                px(img, x, y, mid[0])
                continue
            if x == 6:
                c = mid[4]
            elif x == 7:
                c = mid[5]
            elif x in (8, 9):
                c = mid[6]
            elif x in (10, 11):
                c = mid[5]
            elif x in (12, 13):
                c = mid[4]
            elif x in (14, 15):
                c = mid[3]
            elif x == 16:
                c = mid[2]
            else:
                c = mid[1]
            px(img, x, y, c)

    # Rounded bottom outline of squat body
    px(img, 6, 13, mid[0])
    px(img, 7, 13, mid[0])
    hline(img, 8, 15, 14, mid[0])
    px(img, 16, 13, mid[0])
    px(img, 17, 13, mid[0])

    # Specular vertical sheen + curved belly bead on cylinder
    vline(img, 8, 9, 12, mid[7])
    for x in range(6, 18):
        by = 10 if x in (6, 7, 16, 17) else 11
        hi = mid[7] if x <= 10 else (mid[5] if x <= 14 else mid[3])
        sh = mid[3] if x <= 10 else (mid[2] if x <= 14 else mid[1])
        px(img, x, by, hi)
        if by - 1 >= 9:
            px(img, x, by - 1, sh)

    # 3/4 Open Top plane (x=5..18, y=4..8) showing rim and water inside
    hline(img, 8, 15, 4, mid[0])
    # y=5 back rim
    px(img, 6, 5, mid[0])
    px(img, 7, 5, mid[0])
    hline(img, 8, 12, 5, mid[5])
    hline(img, 13, 15, 5, mid[4])
    px(img, 16, 5, mid[0])
    px(img, 17, 5, mid[0])

    # y=6 open interior upper half (shaded inside wall + water edge)
    px(img, 5, 6, mid[0])
    px(img, 6, 6, mid[6])
    px(img, 7, 6, mid[1])
    px(img, 8, 6, mid[0])
    hline(img, 9, 14, 6, teal[1])
    px(img, 15, 6, mid[0])
    px(img, 16, 6, mid[1])
    px(img, 17, 6, mid[4])
    px(img, 18, 6, mid[0])

    # y=7 open interior water surface with light glint
    px(img, 5, 7, mid[0])
    px(img, 6, 7, mid[7])
    px(img, 7, 7, mid[5])
    px(img, 8, 7, teal[2])
    px(img, 9, 7, teal[3])
    px(img, 10, 7, glass[5])
    px(img, 11, 7, teal[3])
    px(img, 12, 7, teal[2])
    px(img, 13, 7, teal[2])
    px(img, 14, 7, teal[1])
    px(img, 15, 7, mid[2])
    px(img, 16, 7, mid[4])
    px(img, 17, 7, mid[3])
    px(img, 18, 7, mid[0])

    # y=8 front rolled lip of the open top
    px(img, 6, 8, mid[5])
    px(img, 7, 8, mid[6])
    hline(img, 8, 11, 8, mid[7])
    hline(img, 12, 14, 8, mid[6])
    px(img, 15, 8, mid[5])
    px(img, 16, 8, mid[4])
    px(img, 17, 8, mid[2])
    hline(img, 8, 15, 9, mid[3])
    px(img, 14, 9, mid[2])
    px(img, 15, 9, mid[2])

    # Broad continuous sage-green loop handle arching over open top and behind body
    # Top arch (x=5..14, y=1..3) leaving open water clearly visible below
    hline(img, 5, 13, 1, mid[0])
    px(img, 5, 2, mid[6])
    hline(img, 6, 10, 2, mid[7])
    hline(img, 11, 13, 2, mid[6])
    px(img, 14, 2, mid[0])
    hline(img, 6, 12, 3, mid[0])

    # Front-right mount attaching loop to upper-right rim (x=13..16, y=3..5)
    px(img, 13, 3, mid[6])
    px(img, 14, 3, mid[5])
    px(img, 15, 3, mid[0])
    px(img, 13, 4, mid[0])
    px(img, 14, 4, mid[5])
    px(img, 15, 4, mid[4])
    px(img, 16, 4, mid[0])
    px(img, 15, 5, mid[4])
    px(img, 16, 5, mid[3])

    # Rear-left sweep forming pouring grip behind body (x=1..5, y=2..12)
    px(img, 4, 2, mid[0])
    px(img, 3, 3, mid[0])
    px(img, 4, 3, mid[6])
    px(img, 5, 3, mid[5])
    px(img, 2, 4, mid[0])
    px(img, 3, 4, mid[6])
    px(img, 4, 4, mid[0])
    px(img, 5, 4, mid[0])

    for y in range(5, 10):
        px(img, 1, y, mid[0])
        px(img, 2, y, mid[6] if y <= 7 else mid[5])
        px(img, 3, y, mid[0])

    px(img, 1, 10, mid[0])
    px(img, 2, 10, mid[4])
    px(img, 3, 10, mid[4])
    px(img, 4, 10, mid[0])

    px(img, 2, 11, mid[0])
    px(img, 3, 11, mid[3])
    px(img, 4, 11, mid[3])
    px(img, 5, 11, mid[3])
    px(img, 3, 12, mid[0])
    px(img, 4, 12, mid[0])

    # Long rising spout from lower front-right of body up-right to brass sprinkler
    spout_cols = [
        (18, [(10, mid[5]), (11, mid[3]), (12, mid[1]), (13, mid[0])]),
        (19, [(9, mid[0]), (10, mid[6]), (11, mid[4]), (12, mid[2]), (13, mid[0])]),
        (20, [(8, mid[0]), (9, mid[6]), (10, mid[4]), (11, mid[2]), (12, mid[0])]),
        (21, [(7, mid[0]), (8, mid[6]), (9, mid[4]), (10, mid[2]), (11, mid[0])]),
        (22, [(6, mid[0]), (7, mid[6]), (8, mid[4]), (9, mid[2]), (10, mid[0])]),
        (23, [(6, mid[0]), (7, mid[6]), (8, mid[3]), (9, mid[0])]),
        (24, [(5, mid[0]), (6, mid[6]), (7, mid[3]), (8, mid[0])]),
    ]
    for x, pts in spout_cols:
        for y, c in pts:
            px(img, x, y, c)

    # Flared brass neck & round 3/4 brass sprinkler face (rose) at x=25..30, y=1..7
    # Brass collar at x=25
    px(img, 25, 4, yel[0])
    px(img, 25, 5, yel[4])
    px(img, 25, 6, yel[2])
    px(img, 25, 7, yel[0])

    # Round tilted brass sprinkler face with pinhole pattern
    hline(img, 27, 29, 1, yel[0])

    px(img, 26, 2, yel[0])
    px(img, 27, 2, yel[5])
    px(img, 28, 2, yel[4])
    px(img, 29, 2, yel[3])
    px(img, 30, 2, yel[0])

    px(img, 26, 3, yel[0])
    px(img, 27, 3, yel[5])
    px(img, 28, 3, yel[1])  # sprinkler hole
    px(img, 29, 3, yel[4])
    px(img, 30, 3, yel[0])

    px(img, 26, 4, yel[4])
    px(img, 27, 4, yel[1])  # sprinkler hole
    px(img, 28, 4, yel[5])  # center brass gleam
    px(img, 29, 4, yel[1])  # sprinkler hole
    px(img, 30, 4, yel[0])

    px(img, 26, 5, yel[3])
    px(img, 27, 5, yel[4])
    px(img, 28, 5, yel[1])  # sprinkler hole
    px(img, 29, 5, yel[3])
    px(img, 30, 5, yel[0])

    px(img, 26, 6, yel[0])
    px(img, 27, 6, yel[2])
    px(img, 28, 6, yel[3])
    px(img, 29, 6, yel[2])
    px(img, 30, 6, yel[0])

    hline(img, 27, 29, 7, yel[0])

    return img


def draw_lawn_roller():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(20261207)
    conc = PAL["concrete"]
    pave = PAL["pavement"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]
    red = PAL["red"]
    wood = PAL["wood"]
    steel = PAL["steel"]

    # Ground contact shadow beneath wide granite roller
    hline(img, 4, 27, 29, asphalt[0])
    hline(img, 5, 26, 30, asphalt[0])
    px(img, 4, 30, asphalt[1])
    px(img, 27, 30, asphalt[1])
    px(img, 3, 28, asphalt[1])
    px(img, 28, 28, asphalt[1])

    # --- Red forked handle rising behind the roller ---
    # Central red neck below wooden crossgrip (x=14..17, y=6..8)
    for y in range(6, 9):
        px(img, 14, y, red[0])
        px(img, 15, y, red[4])
        px(img, 16, y, red[2])
        px(img, 17, y, red[0])

    # Wide fork split behind roller (y=9..13), leaving clear gap above drum (y=16)
    # y=9
    hline(img, 11, 20, 9, red[0])
    px(img, 14, 9, red[4])
    px(img, 15, 9, red[4])
    px(img, 16, 9, red[3])
    px(img, 17, 9, red[2])
    # y=10
    hline(img, 7, 24, 10, red[0])
    hline(img, 10, 15, 10, red[4])
    hline(img, 16, 21, 10, red[3])
    # y=11
    hline(img, 4, 6, 11, red[0])
    hline(img, 7, 11, 11, red[4])
    px(img, 12, 11, red[2])
    hline(img, 13, 18, 11, red[0])  # inner arch bottom outline
    px(img, 19, 11, red[3])
    hline(img, 20, 24, 11, red[3])
    hline(img, 25, 27, 11, red[0])
    # y=12
    hline(img, 2, 3, 12, red[0])
    hline(img, 4, 7, 12, red[4])
    px(img, 8, 12, red[2])
    hline(img, 9, 12, 12, red[0])
    hline(img, 19, 22, 12, red[0])
    px(img, 23, 12, red[3])
    hline(img, 24, 27, 12, red[2])
    hline(img, 28, 29, 12, red[0])
    # y=13
    px(img, 1, 13, red[0])
    hline(img, 2, 4, 13, red[4])
    px(img, 5, 13, red[2])
    hline(img, 6, 8, 13, red[0])
    hline(img, 23, 25, 13, red[0])
    px(img, 26, 13, red[3])
    hline(img, 27, 29, 13, red[2])
    px(img, 30, 13, red[0])

    # Left vertical prong descending to left axle (x=1..4, y=14..24)
    for y in range(14, 24):
        px(img, 1, y, red[0])
        px(img, 2, y, red[4] if y < 20 else red[3])
        px(img, 3, y, red[2] if y in (14, 22, 23) else red[0])
    px(img, 4, 14, red[0])
    px(img, 5, 14, red[0])
    px(img, 4, 15, red[0])
    hline(img, 2, 3, 24, red[0])

    # Right vertical prong descending outside right end to axle height (x=27..30, y=14..23)
    px(img, 26, 14, red[0])
    px(img, 27, 14, red[0])
    px(img, 27, 15, red[0])
    for y in range(14, 24):
        px(img, 28, y, red[0])
        px(img, 29, y, red[3] if y < 19 else red[2])
        px(img, 30, y, red[0])

    # --- Thick wooden crossgrip at top (x=8..23, y=1..5) ---
    hline(img, 9, 22, 1, wood[0])
    hline(img, 9, 22, 5, wood[0])
    vline(img, 8, 2, 4, wood[0])
    vline(img, 23, 2, 4, wood[0])

    # 3/4 top plane of wooden crossgrip (y=2)
    for x in range(9, 23):
        c = wood[6] if x in (10, 11, 12, 18, 19) else wood[5]
        px(img, x, 2, c)
    px(img, 13, 2, wood[4])
    px(img, 20, 2, wood[4])

    # Front face of wooden crossgrip (y=3..4)
    for x in range(9, 23):
        c3 = wood[5] if x < 12 else (wood[4] if x < 20 else wood[3])
        c4 = wood[3] if x < 13 else (wood[2] if x < 20 else wood[1])
        px(img, x, 3, c3)
        px(img, x, 4, c4)

    # Red metal center T-clamp collar wrapping crossgrip (x=14..17, y=1..5)
    hline(img, 14, 17, 1, red[0])
    hline(img, 14, 17, 5, red[0])
    for y, c_l, c_r in [(2, red[5], red[4]), (3, red[4], red[3]), (4, red[3], red[2])]:
        px(img, 14, y, red[0])
        px(img, 15, y, c_l)
        px(img, 16, y, c_r)
        px(img, 17, y, red[0])

    # --- Wide granite roller resting across foreground (x=4..27, y=16..29) ---
    # Row bounds matching foreshortened 8x14 circular end ellipse
    end_half_w = {
        16: (22, 25),
        17: (21, 26),
        18: (21, 26),
        19: (20, 27),
        20: (20, 27),
        21: (20, 27),
        22: (20, 27),
        23: (20, 27),
        24: (20, 27),
        25: (20, 27),
        26: (20, 27),
        27: (21, 26),
        28: (21, 26),
        29: (22, 25),
    }

    # Main cylindrical granite barrel (from left curved cap x=4..6 to right end x=23)
    for y in range(16, 30):
        exl, _ = end_half_w[y]
        xl = 4 + (20 - exl)  # mirrors left curvature cleanly: 6, 5, 5, 4..4, 5, 5, 6
        xr = exl
        if y in (16, 29):
            hline(img, xl, xr, y, conc[0])
            continue

        # Base cylindrical shade by vertical normal (broad 3/4 top plane y=17..21, front y=22..28)
        if y == 17:
            base_idx = 5
        elif y in (18, 19):
            base_idx = 6
        elif y in (20, 21):
            base_idx = 5
        elif y in (22, 23):
            base_idx = 4
        elif y in (24, 25):
            base_idx = 3
        elif y in (26, 27):
            base_idx = 2
        else:
            base_idx = 1

        for x in range(xl, xr + 1):
            if x == xl:
                px(img, x, y, conc[0])
                continue
            idx = base_idx
            # Slight rim catch-light near left chamfer
            if x == xl + 1 and idx < 6:
                idx += 1
            # Deterministic coarse granite mineral grain stippling
            roll = rng.random()
            if roll < 0.16:
                col = conc[max(1, idx - 1)]
            elif roll < 0.25:
                col = pave[max(1, min(5, idx - 1))]
            elif roll < 0.34:
                col = white[5] if idx == 6 else conc[min(6, idx + 1)]
            else:
                col = conc[idx]
            px(img, x, y, col)

    # Exposed circular granite end face on the right (x=20..27, y=16..29)
    for y in range(16, 30):
        exl, exr = end_half_w[y]
        if y in (16, 29):
            hline(img, exl, exr, y, conc[0])
            continue
        for x in range(exl, exr + 1):
            if x == exr:
                px(img, x, y, conc[0])
            elif x == exl:
                # Crisp bevel highlight ring separating barrel from circular end plane
                bevel = conc[5] if y <= 21 else (conc[4] if y <= 25 else conc[2])
                px(img, x, y, bevel)
            else:
                # Shaded flat circular granite face (darker than top-lit barrel)
                d_shade = 3 if (x + y) < 44 else (2 if (x + y) < 49 else 1)
                r2 = rng.random()
                if r2 < 0.20:
                    c = conc[min(5, d_shade + 1)]
                elif r2 < 0.35:
                    c = pave[d_shade]
                else:
                    c = conc[d_shade]
                px(img, x, y, c)

    # Subtle inner chamfer detail on circular end face
    px(img, 22, 17, conc[4])
    px(img, 23, 17, conc[4])
    px(img, 25, 28, conc[0])

    # Central steel axle hub on exposed circular end (center around x=23..24, y=22..23)
    px(img, 23, 21, steel[0])
    px(img, 24, 21, steel[0])
    px(img, 22, 22, steel[0])
    px(img, 23, 22, steel[6])
    px(img, 24, 22, steel[4])
    px(img, 22, 23, steel[0])
    px(img, 23, 23, steel[4])
    px(img, 24, 23, steel[2])
    px(img, 23, 24, steel[0])
    px(img, 24, 24, steel[0])

    # Right red fork arm hooking inward onto the exposed circular end's axle
    hline(img, 25, 28, 21, red[0])
    hline(img, 25, 28, 22, red[4])
    px(img, 29, 22, red[3])
    px(img, 30, 22, red[0])
    hline(img, 25, 28, 23, red[2])
    px(img, 29, 23, red[1])
    px(img, 30, 23, red[0])
    hline(img, 25, 29, 24, red[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-rhubarb-forcer", (16, 32), draw_rhubarb_forcer()),
        ("fa-garden-water-can", (32, 16), draw_water_can()),
        ("fa-garden-lawn-roller", (32, 32), draw_lawn_roller()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()