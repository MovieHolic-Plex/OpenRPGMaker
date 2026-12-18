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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def interp_pts(keypoints, x):
    if x <= keypoints[0][0]:
        return keypoints[0][1]
    if x >= keypoints[-1][0]:
        return keypoints[-1][1]
    for i in range(len(keypoints) - 1):
        x0, y0 = keypoints[i]
        x1, y1 = keypoints[i + 1]
        if x0 <= x <= x1:
            if x1 == x0:
                return y0
            t = (x - x0) / float(x1 - x0)
            return int(round(y0 + t * (y1 - y0)))
    return keypoints[-1][1]


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % img.width
            y = idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_snow_laden_juniper():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["teal"]
    wd = PAL["wood"]
    sh = PAL["tile"]

    # Ground contact shadows under the three spreading fans
    hline(img, 2, 11, 13, sh[0])
    hline(img, 3, 10, 14, sh[1])
    hline(img, 20, 29, 13, sh[0])
    hline(img, 21, 28, 14, sh[1])
    hline(img, 8, 23, 14, sh[0])
    hline(img, 10, 21, 15, sh[1])
    hline(img, 12, 19, 15, sh[0])

    # Central woody crown bridge connecting the three fans
    hline(img, 13, 18, 2, cw[0])
    hline(img, 13, 16, 3, cw[4])
    hline(img, 17, 18, 3, cw[3])
    hline(img, 12, 19, 4, tl[0])
    hline(img, 13, 18, 5, tl[1])

    # --- LEFT FAN (x=1..13, y=2..12) ---
    # Exposed dark teal needles beneath left overhang
    hline(img, 2, 12, 7, tl[0])
    hline(img, 1, 12, 8, tl[1])
    put(img, 1, 8, tl[0])
    put(img, 12, 8, tl[0])

    left_needles = [
        (9, [(1, 0), (2, 3), (3, 3), (4, 2), (5, 1), (6, 3), (7, 2), (8, 2), (9, 1), (10, 1), (11, 0)]),
        (10, [(1, 0), (2, 4), (3, 2), (4, 2), (5, 0), (6, 2), (7, 2), (8, 1), (9, 1), (10, 0)]),
        (11, [(2, 0), (3, 2), (4, 0), (6, 0), (7, 2), (8, 1), (9, 0)]),
        (12, [(3, 0), (7, 0), (8, 0)]),
    ]
    for y, row in left_needles:
        for x, idx in row:
            put(img, x, y, tl[idx])

    # Thick upper snow pad on left fan
    hline(img, 5, 11, 2, cw[0])
    hline(img, 3, 4, 3, cw[0])
    hline(img, 5, 9, 3, wh[6])
    hline(img, 10, 11, 3, cw[5])
    put(img, 12, 3, cw[0])

    put(img, 2, 4, cw[0])
    hline(img, 3, 7, 4, wh[6])
    hline(img, 8, 11, 4, cw[5])
    put(img, 12, 4, cw[4])
    put(img, 13, 4, cw[0])

    put(img, 2, 5, cw[0])
    hline(img, 3, 5, 5, cw[5])
    hline(img, 6, 10, 5, cw[4])
    hline(img, 11, 12, 5, cw[3])
    put(img, 13, 5, cw[0])

    put(img, 2, 6, cw[0])
    hline(img, 3, 4, 6, cw[3])
    hline(img, 5, 8, 6, cw[2])
    hline(img, 9, 11, 6, cw[3])
    put(img, 12, 6, cw[2])

    hline(img, 3, 4, 7, cw[0])
    hline(img, 5, 8, 7, cw[1])
    hline(img, 9, 10, 7, cw[0])
    put(img, 11, 7, cw[1])
    hline(img, 5, 8, 8, cw[0])
    put(img, 11, 8, cw[0])

    # --- RIGHT FAN (x=18..30, y=2..12) ---
    # Exposed dark teal needles beneath right overhang
    hline(img, 19, 29, 7, tl[0])
    hline(img, 19, 29, 8, tl[1])
    put(img, 19, 8, tl[0])
    put(img, 30, 8, tl[0])

    right_needles = [
        (9, [(20, 2), (21, 2), (22, 1), (23, 1), (24, 3), (25, 2), (26, 2), (27, 1), (28, 1), (29, 1), (30, 0)]),
        (10, [(21, 2), (22, 1), (23, 0), (24, 2), (25, 2), (26, 1), (27, 1), (28, 1), (29, 0), (30, 0)]),
        (11, [(22, 0), (24, 1), (25, 2), (26, 0), (27, 0), (28, 1), (29, 0)]),
        (12, [(24, 0), (25, 0), (28, 0)]),
    ]
    for y, row in right_needles:
        for x, idx in row:
            put(img, x, y, tl[idx])

    # Thick upper snow pad on right fan
    hline(img, 20, 26, 2, cw[0])
    put(img, 19, 3, cw[0])
    hline(img, 20, 23, 3, cw[5])
    hline(img, 24, 26, 3, cw[4])
    hline(img, 27, 28, 3, cw[0])

    put(img, 18, 4, cw[0])
    hline(img, 19, 22, 4, wh[6])
    hline(img, 23, 26, 4, cw[4])
    hline(img, 27, 28, 4, cw[3])
    put(img, 29, 4, cw[0])

    put(img, 18, 5, cw[0])
    hline(img, 19, 21, 5, cw[4])
    hline(img, 22, 26, 5, cw[3])
    hline(img, 27, 28, 5, cw[2])
    put(img, 29, 5, cw[0])

    put(img, 19, 6, cw[2])
    hline(img, 20, 24, 6, cw[2])
    hline(img, 25, 28, 6, cw[1])
    put(img, 29, 6, cw[0])

    hline(img, 19, 23, 7, cw[0])
    hline(img, 24, 27, 7, cw[1])
    put(img, 28, 7, cw[0])
    hline(img, 24, 27, 8, cw[0])

    # --- CENTER-FRONT FAN (x=7..24, y=4..14) ---
    # Exposed dark teal needles & low woody stem peek beneath front overhang
    hline(img, 8, 23, 9, tl[0])
    hline(img, 8, 23, 10, tl[1])
    put(img, 7, 10, tl[0])
    put(img, 24, 10, tl[0])

    center_needles = [
        (11, [(7, 0), (8, 3), (9, 4), (10, 2), (11, 1), (12, 1), (13, 1), (14, 1), (15, 0), (16, 0), (17, 1), (18, 2), (19, 1), (20, 1), (21, 2), (22, 1), (23, 1), (24, 0)]),
        (12, [(8, 0), (9, 2), (10, 2), (11, 0), (12, 2), (13, 3), (14, 2), (17, 2), (18, 2), (19, 1), (20, 0), (21, 1), (22, 1), (23, 0)]),
        (13, [(9, 0), (10, 0), (12, 0), (13, 2), (14, 1), (17, 1), (18, 2), (19, 0), (21, 0), (22, 0)]),
        (14, [(13, 0), (14, 0), (18, 0)]),
    ]
    for y, row in center_needles:
        for x, idx in row:
            put(img, x, y, tl[idx])

    # Low woody trunk peek under central overhang
    put(img, 15, 12, wd[2])
    put(img, 16, 12, wd[1])
    put(img, 15, 13, wd[1])
    put(img, 16, 13, wd[0])

    # Thick upper snow pad on center-front fan
    hline(img, 11, 20, 4, cw[0])
    hline(img, 9, 10, 5, cw[0])
    hline(img, 11, 16, 5, wh[6])
    hline(img, 17, 20, 5, cw[5])
    hline(img, 21, 22, 5, cw[0])

    put(img, 8, 6, cw[0])
    hline(img, 9, 15, 6, wh[6])
    hline(img, 16, 20, 6, cw[5])
    hline(img, 21, 22, 6, cw[4])
    put(img, 23, 6, cw[0])

    put(img, 8, 7, cw[0])
    hline(img, 9, 12, 7, cw[5])
    hline(img, 13, 18, 7, cw[4])
    hline(img, 19, 22, 7, cw[3])
    put(img, 23, 7, cw[0])

    put(img, 8, 8, cw[0])
    hline(img, 9, 11, 8, cw[3])
    hline(img, 12, 15, 8, cw[2])
    hline(img, 16, 18, 8, cw[3])
    hline(img, 19, 22, 8, cw[1])
    put(img, 23, 8, cw[0])

    hline(img, 9, 11, 9, cw[0])
    hline(img, 12, 15, 9, cw[1])
    hline(img, 16, 18, 9, cw[0])
    hline(img, 19, 21, 9, cw[1])
    put(img, 22, 9, cw[0])

    hline(img, 12, 15, 10, cw[0])
    hline(img, 19, 21, 10, cw[0])

    return img


def draw_frozen_cattails():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    wd = PAL["wood"]
    st = PAL["straw"]
    yl = PAL["yellow"]
    sh = PAL["tile"]

    # Ground contact shadow beneath white hummock
    hline(img, 2, 13, 29, sh[0])
    hline(img, 2, 13, 30, sh[1])
    hline(img, 4, 11, 30, sh[0])

    # Small broken ochre stub peeking behind on left & dry reed stub on right
    put(img, 1, 19, yl[0])
    put(img, 1, 20, yl[3])
    put(img, 2, 20, yl[0])
    put(img, 1, 21, yl[2])
    put(img, 2, 21, yl[1])
    put(img, 2, 22, yl[1])
    put(img, 14, 19, st[1])
    put(img, 14, 20, st[2])
    put(img, 13, 21, st[1])

    # --- WHITE SNOW HUMMOCK (x=1..14, y=21..29) ---
    hline(img, 4, 11, 21, cw[0])

    hline(img, 2, 3, 22, cw[0])
    hline(img, 4, 8, 22, wh[6])
    hline(img, 9, 11, 22, cw[5])
    hline(img, 12, 13, 22, cw[0])

    put(img, 1, 23, cw[0])
    hline(img, 2, 7, 23, wh[6])
    hline(img, 8, 11, 23, cw[5])
    hline(img, 12, 13, 23, cw[4])
    put(img, 14, 23, cw[0])

    put(img, 1, 24, cw[0])
    hline(img, 2, 5, 24, cw[5])
    hline(img, 6, 10, 24, cw[4])
    hline(img, 11, 13, 24, cw[3])
    put(img, 14, 24, cw[0])

    put(img, 1, 25, cw[0])
    hline(img, 2, 4, 25, cw[4])
    hline(img, 5, 9, 25, cw[3])
    hline(img, 10, 13, 25, cw[2])
    put(img, 14, 25, cw[0])

    put(img, 1, 26, cw[0])
    hline(img, 2, 4, 26, cw[3])
    hline(img, 5, 9, 26, cw[2])
    hline(img, 10, 13, 26, cw[1])
    put(img, 14, 26, cw[0])

    put(img, 1, 27, cw[0])
    hline(img, 2, 5, 27, cw[2])
    hline(img, 6, 12, 27, cw[1])
    hline(img, 13, 14, 27, cw[0])

    put(img, 2, 28, cw[0])
    hline(img, 3, 8, 28, cw[1])
    hline(img, 9, 13, 28, cw[0])
    hline(img, 3, 10, 29, cw[0])

    # --- STALKS RISING FROM HUMMOCK ---
    # Tallest center stalk (x=7..8)
    vline(img, 7, 13, 23, st[3])
    vline(img, 8, 13, 23, st[0])
    put(img, 7, 23, st[2])
    put(img, 6, 23, cw[3])

    # Medium right stalk (x=11..12)
    vline(img, 11, 17, 23, st[2])
    vline(img, 12, 17, 23, st[0])
    put(img, 11, 17, st[1])
    put(img, 12, 23, cw[2])

    # Shortest left stalk (x=3..4)
    vline(img, 3, 21, 24, st[2])
    vline(img, 4, 21, 24, st[0])
    put(img, 3, 24, cw[3])

    # --- THREE THICK BROWN CATTAIL HEADS ---
    # 1. Medium cattail head (right, x=10..14, y=7..16)
    put(img, 12, 5, st[1])
    put(img, 12, 6, wd[0])
    hline(img, 11, 13, 7, wd[0])
    # 3/4 top oval plane
    put(img, 10, 8, wd[0])
    put(img, 11, 8, wd[5])
    put(img, 12, 8, wd[2])
    put(img, 13, 8, wd[4])
    put(img, 14, 8, wd[0])
    for y in range(9, 16):
        put(img, 10, y, wd[0])
        put(img, 11, y, wd[5] if y < 13 else wd[4])
        put(img, 12, y, wd[4] if y in (10, 13) else wd[3])
        put(img, 13, y, wd[2] if y < 12 else wd[1])
        put(img, 14, y, wd[0])
    hline(img, 11, 13, 16, wd[0])

    # 2. Tallest cattail head (center, x=5..9, y=2..12) + snowcap
    put(img, 7, 0, st[1])
    for y in range(4, 12):
        put(img, 5, y, wd[0])
        put(img, 6, y, wd[1] if y == 5 else (wd[5] if y < 10 else wd[4]))
        put(img, 7, y, wd[1] if y == 5 else (wd[4] if y in (7, 10) else wd[3]))
        put(img, 8, y, wd[1] if y in (5, 9, 10, 11) else wd[2])
        put(img, 9, y, wd[0])
    hline(img, 6, 8, 12, wd[0])

    # Snowcap perched on tallest head (x=4..9, y=1..5)
    put(img, 6, 1, cw[0])
    put(img, 7, 1, wd[0])
    put(img, 8, 1, cw[0])

    put(img, 5, 2, cw[0])
    hline(img, 6, 7, 2, wh[6])
    put(img, 8, 2, cw[5])
    put(img, 9, 2, cw[0])

    put(img, 4, 3, cw[0])
    hline(img, 5, 6, 3, wh[6])
    put(img, 7, 3, cw[5])
    put(img, 8, 3, cw[3])
    put(img, 9, 3, cw[0])

    put(img, 4, 4, cw[0])
    put(img, 5, 4, cw[3])
    hline(img, 6, 7, 4, cw[2])
    put(img, 8, 4, cw[1])
    put(img, 9, 4, cw[0])

    put(img, 5, 5, cw[0])
    hline(img, 6, 8, 5, cw[0])

    # 3. Shortest cattail head (left, x=1..5, y=12..20)
    put(img, 3, 10, st[1])
    put(img, 3, 11, wd[0])
    hline(img, 2, 4, 12, wd[0])
    # 3/4 top oval plane
    put(img, 1, 13, wd[0])
    put(img, 2, 13, wd[5])
    put(img, 3, 13, wd[2])
    put(img, 4, 13, wd[4])
    put(img, 5, 13, wd[0])
    for y in range(14, 20):
        put(img, 1, y, wd[0])
        put(img, 2, y, wd[5] if y < 18 else wd[4])
        put(img, 3, y, wd[4] if y == 16 else wd[3])
        put(img, 4, y, wd[2] if y < 17 else wd[1])
        put(img, 5, y, wd[0])
    hline(img, 2, 4, 20, wd[0])

    # --- BROKEN OCHRE LEAVES FOLDED ACROSS THE FRONT ---
    # Secondary folded ochre leaf (rises on right x=11, kinks at x=10,y=19, folds down-left to x=3,y=26)
    put(img, 11, 22, yl[1])
    put(img, 11, 21, yl[2])
    put(img, 10, 20, yl[2])
    put(img, 10, 18, yl[0])
    put(img, 10, 19, yl[4])
    put(img, 9, 19, yl[3])

    leaf_a_fold = [
        (8, 20, yl[3]), (9, 20, yl[1]),
        (7, 21, yl[3]), (8, 21, yl[1]),
        (6, 22, yl[3]), (7, 22, yl[1]),
        (5, 23, yl[3]), (6, 23, yl[2]), (6, 24, yl[0]),
        (4, 24, yl[3]), (5, 24, yl[2]), (5, 25, yl[0]),
        (3, 25, yl[2]), (4, 25, yl[1]), (4, 26, cw[1]),
        (3, 26, yl[0]), (3, 27, cw[1]),
    ]
    for x, y, col in leaf_a_fold:
        put(img, x, y, col)

    # Primary prominent folded ochre leaf (rises x=5,y=22 -> sharp kink x=6..7,y=17 -> folds down-right to x=13,y=25)
    put(img, 5, 22, yl[1])
    put(img, 5, 21, yl[2])
    put(img, 5, 20, yl[2])
    put(img, 6, 19, yl[2])
    put(img, 5, 19, yl[0])
    put(img, 6, 18, yl[3])
    put(img, 5, 18, yl[0])

    # Sharp broken fold knee highlight
    hline(img, 6, 7, 16, yl[0])
    hline(img, 6, 7, 17, yl[4])

    leaf_b_fold = [
        (7, 18, yl[4]), (8, 18, yl[0]), (7, 19, yl[0]),
        (8, 19, yl[4]), (9, 19, yl[0]), (8, 20, yl[2]),
        (9, 20, yl[3]), (10, 20, yl[0]), (9, 21, yl[0]),
        (10, 21, yl[3]), (11, 21, yl[0]), (10, 22, yl[1]), (10, 23, yl[0]),
        (11, 22, yl[3]), (12, 22, yl[0]), (11, 23, yl[2]), (11, 24, yl[0]),
        (12, 23, yl[3]), (13, 23, yl[0]), (12, 24, yl[1]), (12, 25, yl[0]), (12, 26, cw[1]),
        (13, 24, yl[2]), (13, 25, yl[0]), (13, 26, cw[1]),
    ]
    for x, y, col in leaf_b_fold:
        put(img, x, y, col)

    return img


def render_ice_plate(
    img,
    x0,
    x1,
    back_pts,
    lip_pts,
    base_pts,
    tilt_mode,
    crack_xs,
    step_ranges,
):
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["teal"]

    prev_back = None
    prev_base = None

    for x in range(x0, x1 + 1):
        yb = interp_pts(back_pts, x)
        yl = interp_pts(lip_pts, x)
        ybase = interp_pts(base_pts, x)

        # Determine top snow lighting and front turquoise lighting from tilt & light direction
        if tilt_mode == "ridge":
            lit = x <= 24
        elif tilt_mode == "right_slab":
            lit = x <= 24
        else:  # front-left upward-tilted slab facing top-left light
            lit = True

        # 1. Snowy flat top plane (yb .. yl - 1)
        for y in range(yb, yl):
            if y == yb or x == x0 or x == x1:
                put(img, x, y, cw[0])
            elif y == yl - 1:
                # Transition from snow pad to bare fractured lake-ice rim
                put(img, x, y, cw[3] if (x + y) % 3 != 0 else cw[2])
            else:
                rel = y - yb
                if tilt_mode == "left_slab":
                    if rel <= 2 and x < x1 - 2:
                        col = wh[6] if (x + y) % 5 != 0 else cw[5]
                    elif rel <= 4:
                        col = cw[5] if x < 24 else cw[4]
                    else:
                        col = cw[4]
                elif tilt_mode == "ridge":
                    if lit:
                        col = wh[6] if rel <= 2 else cw[5]
                    else:
                        col = cw[4] if rel <= 2 else cw[3]
                else:  # right_slab tilted up-left
                    if x < 25 and rel <= 2:
                        col = cw[5]
                    elif rel <= 2:
                        col = cw[4]
                    else:
                        col = cw[3]
                put(img, x, y, col)

        # Ensure watertight top outline if back slope steps steeply
        if prev_back is not None and abs(yb - prev_back) > 1:
            vline(img, x if yb > prev_back else x - 1, min(yb, prev_back), max(yb, prev_back), cw[0])

        # 2. Fractured bare turquoise ice lip at yl
        if x == x0 or x == x1:
            put(img, x, yl, tl[0])
        else:
            put(img, x, yl, tl[5] if lit else tl[4])

        # 3. Thick turquoise front edge (yl + 1 .. ybase)
        in_step = any(sa <= x <= sb for sa, sb in step_ranges)
        is_crack = x in crack_xs

        for y in range(yl + 1, ybase + 1):
            dy = y - yl
            if y == ybase or x == x0 or x == x1:
                put(img, x, y, tl[0])
            elif is_crack:
                put(img, x, y, tl[1] if dy < 3 else tl[0])
            elif in_step and dy == 2:
                # Undercut shadow above mid-thickness step shelf
                put(img, x, y, tl[1])
            elif in_step and dy == 3:
                # Bright horizontal step ledge across the thick turquoise front edge
                put(img, x, y, tl[5] if lit else tl[4])
            else:
                # Vertical block-fractured turquoise ice facets
                if (x - 1) in crack_xs:
                    col = tl[5] if (lit and dy <= 2) else tl[4]
                elif lit:
                    if dy == 1:
                        col = tl[4]
                    elif dy <= 4:
                        col = tl[3] if (x // 3) % 2 == 0 else tl[4]
                    else:
                        col = tl[2]
                else:
                    if dy == 1:
                        col = tl[3]
                    elif dy <= 4:
                        col = tl[2] if (x // 3) % 2 == 0 else tl[3]
                    else:
                        col = tl[1]
                put(img, x, y, col)

        if prev_base is not None and abs(ybase - prev_base) > 1:
            vline(img, x if ybase > prev_base else x - 1, min(ybase, prev_base), max(ybase, prev_base), tl[0])

        prev_back = yb
        prev_base = ybase


def draw_ice_pressure_ridge():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    tl = PAL["teal"]
    sh = PAL["tile"]

    # Piecewise linear geometry for the three broad tilted lake-ice plates
    # Plate 1: Upper/back broad plate tilting up to central ridge peak at x=24
    back_1 = [(5, 5), (14, 3), (24, 1), (34, 3), (41, 5)]
    lip_1 = [(5, 10), (14, 8), (24, 6), (34, 9), (41, 10)]
    base_1 = [(5, 16), (14, 14), (24, 12), (34, 15), (41, 16)]

    # Plate 2: Middle-right broad plate tilting up-left against Plate 1
    back_2 = [(17, 11), (26, 10), (37, 11), (46, 13)]
    lip_2 = [(17, 15), (27, 16), (38, 17), (46, 18)]
    base_2 = [(17, 22), (27, 23), (38, 24), (46, 24)]

    # Plate 3: Front-left broad plate tilting up-right, overlapping Plate 1 & Plate 2 like thick steps
    back_3 = [(1, 16), (12, 15), (24, 13), (30, 12), (32, 14)]
    lip_3 = [(1, 21), (13, 22), (25, 20), (30, 18), (32, 18)]
    base_3 = [(1, 27), (13, 28), (25, 27), (30, 25), (32, 24)]

    # Ground contact shadow beneath front plates
    for x in range(2, 33):
        yb3 = interp_pts(base_3, x)
        put(img, x, yb3 + 1, sh[0])
        if 4 <= x <= 31:
            put(img, x, yb3 + 2, sh[1])
    for x in range(32, 46):
        yb2 = interp_pts(base_2, x)
        put(img, x, yb2 + 1, sh[0])
        if 33 <= x <= 44:
            put(img, x, yb2 + 2, sh[1])

    # Render Plate 1 (back/highest tilted plate)
    render_ice_plate(
        img,
        5,
        41,
        back_1,
        lip_1,
        base_1,
        tilt_mode="ridge",
        crack_xs={11, 18, 24, 31, 37},
        step_ranges=[(7, 16), (26, 36)],
    )
    # Crisp crest highlight along Plate 1 fracture peak
    vline(img, 24, 2, 5, wh[6])
    vline(img, 23, 2, 5, wh[6])

    # Render Plate 2 (middle-right tilted plate leaning up against Plate 1)
    render_ice_plate(
        img,
        17,
        46,
        back_2,
        lip_2,
        base_2,
        tilt_mode="right_slab",
        crack_xs={22, 29, 36, 42},
        step_ranges=[(20, 28), (34, 44)],
    )

    # Shadow cast by Plate 3's overlapping thrust edge onto Plate 2
    for x in range(31, 35):
        yb2 = interp_pts(back_2, x)
        yl2 = interp_pts(lip_2, x)
        ybase2 = interp_pts(base_2, x)
        for y in range(yb2 + 1, yl2):
            if x <= 33:
                put(img, x, y, cw[1] if x == 33 else cw[0])
        for y in range(yl2, ybase2):
            put(img, x, y, tl[0] if x == 33 else tl[1])

    # Render Plate 3 (front-left tilted plate thrusting over Plate 2)
    render_ice_plate(
        img,
        1,
        32,
        back_3,
        lip_3,
        base_3,
        tilt_mode="left_slab",
        crack_xs={7, 14, 21, 27},
        step_ranges=[(3, 12), (16, 26)],
    )

    # Add wind-swept snow drift texture on the three snowy flat tops
    snow_ripples = [
        (9, 7, cw[4]), (10, 7, cw[4]), (11, 6, cw[4]),
        (28, 6, cw[2]), (29, 6, cw[2]), (30, 7, cw[2]),
        (36, 14, cw[2]), (37, 14, cw[2]), (38, 15, cw[2]), (39, 15, cw[2]),
        (6, 18, cw[4]), (7, 18, cw[4]), (8, 19, cw[4]),
        (17, 18, wh[6]), (18, 18, wh[6]), (19, 17, wh[6]), (20, 17, wh[6]),
        (26, 15, wh[6]), (27, 15, wh[6]), (28, 14, wh[6]),
    ]
    for x, y, col in snow_ripples:
        put(img, x, y, col)

    # Emphasize Plate 3's thick right-facing step wall (x=30..32) overlapping Plate 2
    vline(img, 31, 14, 17, cw[2])
    vline(img, 32, 14, 18, cw[0])
    vline(img, 31, 19, 24, tl[2])
    vline(img, 32, 18, 24, tl[0])

    # Small broken turquoise lake-ice rubble blocks at the stepped seam & front base
    # Chunk 1 at step overlap corner (x=33..37, y=23..26)
    hline(img, 34, 36, 23, tl[0])
    put(img, 33, 24, tl[0])
    put(img, 34, 24, wh[6])
    put(img, 35, 24, tl[5])
    put(img, 36, 24, tl[3])
    put(img, 37, 24, tl[0])
    put(img, 33, 25, tl[0])
    put(img, 34, 25, tl[4])
    put(img, 35, 25, tl[3])
    put(img, 36, 25, tl[1])
    put(img, 37, 25, tl[0])
    hline(img, 34, 36, 26, tl[0])

    # Chunk 2 near left-front base (x=9..12, y=27..29)
    hline(img, 10, 11, 27, tl[0])
    put(img, 9, 28, tl[0])
    put(img, 10, 28, tl[5])
    put(img, 11, 28, tl[3])
    put(img, 12, 28, tl[0])
    hline(img, 10, 11, 29, tl[0])

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snow-laden-juniper", (32, 16), draw_snow_laden_juniper()),
        ("fa-frozen-cattails", (16, 32), draw_frozen_cattails()),
        ("fa-ice-pressure-ridge", (48, 32), draw_ice_pressure_ridge()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()