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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def draw_brass_bunk_warmer():
    """
    32x16 px strict 3/4 top-down long-handled brass bed warming pan:
    round lidded brass coal-pan with pierced rosette lid & central finial knob
    on the left, brass hinge & socket ferrule, and long straight turned wooden
    handle with brass end-pommel on the right.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    B = PAL["yellow"]
    W = PAL["wood"]
    INK = PAL["ink"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow under pan basin and handle
    px(img, 4, 14, SH[1])
    hspan(img, 5, 10, 14, SH[0])
    px(img, 11, 14, SH[1])

    px(img, 3, 13, SH[1])
    px(img, 4, 13, SH[0])
    px(img, 11, 13, SH[0])
    px(img, 12, 13, SH[1])

    px(img, 12, 12, SH[0])
    px(img, 13, 12, SH[1])
    px(img, 13, 11, SH[0])
    px(img, 14, 11, SH[1])

    hspan(img, 14, 28, 10, SH[0])
    px(img, 29, 10, SH[1])

    # 2. Lower curved brass coal-pan basin (y = 7..13, front face showing depth)
    # Row 13: bottom outline
    hspan(img, 5, 10, 13, B[0])

    # Row 12
    row12 = [B[0], B[2], B[3], B[3], B[2], B[2], B[1], B[0]]
    for i, c in enumerate(row12):
        px(img, 4 + i, 12, c)

    # Row 11
    row11 = [B[0], B[3], B[4], B[4], B[3], B[3], B[2], B[2], B[1], B[0]]
    for i, c in enumerate(row11):
        px(img, 3 + i, 11, c)

    # Row 10: main gleaming front belly of the brass pan
    row10 = [B[0], B[3], B[5], B[5], B[4], B[4], B[3], B[3], B[2], B[2], B[1], B[0]]
    for i, c in enumerate(row10):
        px(img, 2 + i, 10, c)

    # Row 9: core shadow crease directly under overhanging lid lip
    row9 = [B[0], B[3], B[4], B[2], B[1], B[1], B[1], B[1], B[1], B[2], B[1], B[0]]
    for i, c in enumerate(row9):
        px(img, 2 + i, 9, c)

    # Row 8: bowl upper sides flanking the lid front overhang
    row8 = [B[0], B[2], B[1], B[0], B[0], B[0], B[0], B[0], B[0], B[1], B[1], B[0]]
    for i, c in enumerate(row8):
        px(img, 2 + i, 8, c)

    # 3. Round hinged brass lid in 3/4 top-down ellipse (x = 1..14, y = 1..8)
    # Row 1: top outline
    hspan(img, 5, 10, 1, B[0])

    # Row 2: upper dome highlight
    row2 = [B[0], B[0], B[4], B[5], B[5], B[4], B[3], B[2], B[0], B[0]]
    for i, c in enumerate(row2):
        px(img, 3 + i, 2, c)

    # Row 3: pierced holes at x=6 and x=9 (isolated, non-adjacent)
    row3 = [B[0], B[4], B[5], B[5], INK[0], B[4], B[4], INK[0], B[3], B[3], B[2], B[0]]
    for i, c in enumerate(row3):
        px(img, 2 + i, 3, c)

    # Row 4: central raised brass knob top at x=7..8, rim glints below upper holes
    row4 = [B[0], B[4], B[5], B[4], B[4], B[4], B[5], B[4], B[3], B[4], B[3], B[2], B[2], B[0]]
    for i, c in enumerate(row4):
        px(img, 1 + i, 4, c)

    # Row 5: pierced holes at x=4 and x=11, knob base/shadow at x=7..8, hinge tab at x=13
    row5 = [B[0], B[3], B[4], INK[0], B[4], B[3], B[3], B[1], B[3], B[3], INK[0], B[2], B[4], B[0]]
    for i, c in enumerate(row5):
        px(img, 1 + i, 5, c)

    # Row 6: pierced holes at x=6 and x=9, bright rim glints, hinge pin at x=13..14
    row6 = [B[0], B[3], B[4], B[5], INK[0], B[3], B[3], INK[0], B[3], B[2], B[4], B[5], B[3]]
    for i, c in enumerate(row6):
        px(img, 2 + i, 6, c)

    # Row 7: rolled overhanging brass lid rim + lower hinge block at x=13..14
    px(img, 2, 7, B[0])
    row7 = [B[0], B[4], B[5], B[5], B[4], B[4], B[3], B[3], B[2], B[0], B[2], B[1]]
    for i, c in enumerate(row7):
        px(img, 3 + i, 7, c)
    px(img, 14, 8, B[0])

    # 4. Brass socket ferrule collar (x = 15..17, y = 5..9)
    hspan(img, 15, 17, 5, B[0])
    px(img, 15, 6, B[4])
    px(img, 16, 6, B[5])
    px(img, 17, 6, B[5])
    px(img, 15, 7, B[3])
    px(img, 16, 7, B[3])
    px(img, 17, 7, B[4])
    px(img, 15, 8, B[1])
    px(img, 16, 8, B[2])
    px(img, 17, 8, B[2])
    hspan(img, 15, 17, 9, B[0])

    # 5. Long straight turned wooden handle (x = 18..27)
    # Turned neck (x = 18..19, y = 6..9)
    for x, top_c, bot_c in [(18, W[4], W[2]), (19, W[5], W[3])]:
        px(img, x, 6, W[0])
        px(img, x, 7, top_c)
        px(img, x, 8, bot_c)
        px(img, x, 9, W[0])

    # Swelled turned walnut grip (x = 20..26, y = 5..9) with decorative lathe ring at x=23
    grip_cols = [
        (20, W[5], W[4], W[2]),
        (21, W[6], W[4], W[2]),
        (22, W[6], W[5], W[2]),
        (23, W[4], W[2], W[1]),
        (24, W[6], W[4], W[2]),
        (25, W[5], W[4], W[2]),
        (26, W[5], W[3], W[1]),
    ]
    for x, c_top, c_mid, c_bot in grip_cols:
        px(img, x, 5, W[0])
        px(img, x, 6, c_top)
        px(img, x, 7, c_mid)
        px(img, x, 8, c_bot)
        px(img, x, 9, W[0])

    # Rear wooden taper (x = 27, y = 6..9)
    px(img, 27, 6, W[0])
    px(img, 27, 7, W[5])
    px(img, 27, 8, W[2])
    px(img, 27, 9, W[0])

    # 6. Brass acorn end-pommel finial (x = 28..30)
    px(img, 28, 5, B[0])
    px(img, 28, 6, B[5])
    px(img, 28, 7, B[3])
    px(img, 28, 8, B[1])
    px(img, 28, 9, B[0])

    px(img, 29, 6, B[0])
    px(img, 29, 7, B[4])
    px(img, 29, 8, B[0])

    px(img, 30, 7, B[0])

    return img


def draw_iron_sphere_8x8(img, ox, oy, shade_bias=0):
    """
    Draws a plain, smooth, heavy 8x8 dark iron ball with NO holes,
    top-left specular gleam, spherical shading, and subtle lower-right bounce light.
    """
    K = PAL["kuro"]
    hi = K[7] if shade_bias == 0 else K[6]
    gl = K[6] if shade_bias == 0 else K[5]

    rows = [
        (2, [K[0], K[0], K[0], K[0]]),
        (1, [K[0], K[4], K[5], K[4], K[3], K[0]]),
        (0, [K[0], K[4], hi,   gl,   K[4], K[3], K[2], K[0]]),
        (0, [K[0], K[4], gl,   K[5], K[4], K[3], K[1], K[0]]),
        (0, [K[0], K[3], K[4], K[3], K[2], K[2], K[1], K[0]]),
        (0, [K[0], K[2], K[2], K[2], K[1], K[1], K[2], K[0]]),
        (1, [K[0], K[1], K[1], K[1], K[2], K[0]]),
        (2, [K[0], K[0], K[0], K[0]]),
    ]
    for dy, (dx_start, cols) in enumerate(rows):
        for i, c in enumerate(cols):
            px(img, ox + dx_start + i, oy + dy, c)


def draw_iron_bowling_ball_cradle():
    """
    32x32 px strict 3/4 top-down low dwarf wooden rack holding a horizontal row
    of three plain smooth dark iron balls (no holes), with visible top planes on
    the end-posts, rear rail, divider saddles, and front retaining ledge above
    a stout plank front face and flared trestle feet.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    B = PAL["yellow"]
    SH = PAL["asphalt"]

    # 1. Opaque ground contact shadow under feet and recessed span (y = 24..26)
    hspan(img, 7, 24, 24, SH[0])
    hspan(img, 7, 24, 25, SH[0])
    hspan(img, 8, 23, 26, SH[1])

    px(img, 1, 26, SH[1])
    hspan(img, 2, 6, 26, SH[0])
    px(img, 7, 26, SH[0])

    px(img, 24, 26, SH[0])
    hspan(img, 25, 29, 26, SH[0])
    px(img, 30, 26, SH[1])

    hspan(img, 2, 5, 27, SH[1])
    hspan(img, 26, 29, 27, SH[1])

    # 2. Rear horizontal wooden rail & recessed brass-lined V-trough (behind balls)
    hspan(img, 4, 27, 7, W[0])
    hspan(img, 4, 15, 8, W[5])
    hspan(img, 16, 27, 8, W[4])
    hspan(img, 4, 15, 9, W[4])
    hspan(img, 16, 27, 9, W[3])
    hspan(img, 4, 27, 10, W[1])
    hspan(img, 4, 27, 11, B[2])
    hspan(img, 4, 27, 12, B[1])

    # 3. Sturdy left & right wooden end-posts (y = 6..20)
    # Left post top plane (x = 1..4, y = 6..9)
    hspan(img, 1, 4, 6, W[0])
    px(img, 1, 7, W[0])
    px(img, 2, 7, W[6])
    px(img, 3, 7, W[6])
    px(img, 4, 7, W[5])

    px(img, 1, 8, W[0])
    px(img, 2, 8, W[5])
    px(img, 3, 8, W[5])
    px(img, 4, 8, W[4])

    px(img, 1, 9, W[0])
    px(img, 2, 9, W[3])
    px(img, 3, 9, W[3])
    px(img, 4, 9, W[0])

    # Right post top plane (x = 27..30, y = 6..9)
    hspan(img, 27, 30, 6, W[0])
    px(img, 27, 7, W[5])
    px(img, 28, 7, W[5])
    px(img, 29, 7, W[4])
    px(img, 30, 7, W[0])

    px(img, 27, 8, W[4])
    px(img, 28, 8, W[4])
    px(img, 29, 8, W[3])
    px(img, 30, 8, W[0])

    px(img, 27, 9, W[0])
    px(img, 28, 9, W[2])
    px(img, 29, 9, W[2])
    px(img, 30, 9, W[0])

    # Left & right post vertical front faces (y = 10..20)
    for y in range(10, 21):
        px(img, 1, y, W[0])
        px(img, 2, y, W[4] if y < 18 else W[3])
        px(img, 3, y, W[3] if y < 18 else W[2])
        px(img, 4, y, W[0])

        px(img, 27, y, W[0])
        px(img, 28, y, W[3] if y < 18 else W[2])
        px(img, 29, y, W[2] if y < 18 else W[1])
        px(img, 30, y, W[0])

    # Brass corner reinforcement rivets on end-posts
    px(img, 2, 15, B[4])
    px(img, 3, 15, B[2])
    px(img, 2, 19, B[4])
    px(img, 3, 19, B[2])

    px(img, 28, 15, B[3])
    px(img, 29, 15, B[1])
    px(img, 28, 19, B[3])
    px(img, 29, 19, B[1])

    # 4. Row of three plain smooth dark iron balls (8x8 each, NO holes)
    draw_iron_sphere_8x8(img, 4, 5, shade_bias=0)
    draw_iron_sphere_8x8(img, 12, 5, shade_bias=0)
    draw_iron_sphere_8x8(img, 20, 5, shade_bias=1)

    # 5. Front wooden retaining rail: notched divider saddles & 3/4 top ledge
    # Divider saddle peaks between balls (y = 11..12)
    px(img, 11, 11, W[0])
    px(img, 12, 11, W[0])
    px(img, 19, 11, W[0])
    px(img, 20, 11, W[0])

    px(img, 5, 12, W[5])
    px(img, 10, 12, W[5])
    px(img, 11, 12, W[6])
    px(img, 12, 12, W[5])
    px(img, 13, 12, W[5])

    px(img, 18, 12, W[5])
    px(img, 19, 12, W[5])
    px(img, 20, 12, W[4])
    px(img, 21, 12, W[4])
    px(img, 26, 12, W[4])

    # Continuous 3/4 top ledge of front wooden rail (y = 13..14) with ball contact AO
    for x in range(5, 27):
        base_top = W[5] if x < 18 else W[4]
        if x in (7, 8, 15, 16, 23, 24):
            px(img, x, 13, W[3])
        elif x in (6, 9, 14, 17, 22, 25):
            px(img, x, 13, W[4])
        else:
            px(img, x, 13, W[6] if x < 14 else base_top)

        # Crisp lit top-front corner bevel at y = 14
        if x < 13:
            px(img, x, 14, W[6])
        elif x < 21:
            px(img, x, 14, W[5])
        else:
            px(img, x, 14, W[4])

    # 6. Front timber apron plank face (x = 5..26, y = 15..19) + bottom edge (y = 20)
    for x in range(5, 27):
        # Upper plank (y = 15..16)
        px(img, x, 15, W[3] if x < 20 else W[2])
        grain16 = W[4] if (x in (6, 7, 8, 13, 14, 15, 21, 22)) else W[3]
        if x >= 23:
            grain16 = W[2]
        px(img, x, 16, grain16)

        # Horizontal plank join groove at y = 17
        px(img, x, 17, W[1] if x >= 18 else W[2])

        # Lower plank (y = 18..19)
        grain18 = W[4] if (x in (5, 6, 10, 11, 12, 17, 18)) else W[3]
        if x >= 22:
            grain18 = W[2]
        px(img, x, 18, grain18)
        px(img, x, 19, W[2] if x < 19 else W[1])

    # Small brass divider pins on front rail under the two saddles
    px(img, 11, 16, B[4])
    px(img, 12, 16, B[2])
    px(img, 19, 16, B[3])
    px(img, 20, 16, B[1])

    hspan(img, 7, 24, 20, W[0])

    # 7. Stout flared dwarf trestle block feet & recessed stretcher (y = 20..25)
    # Left flared foot (x = 1..6, y = 20..25)
    px(img, 5, 20, W[0])
    px(img, 6, 20, W[0])
    px(img, 1, 21, W[0])
    px(img, 2, 21, W[4])
    px(img, 3, 21, W[3])
    px(img, 4, 21, W[4])
    px(img, 5, 21, W[5])
    px(img, 6, 21, W[0])
    for y in range(22, 25):
        px(img, 1, y, W[0])
        px(img, 2, y, W[4] if y < 24 else W[3])
        px(img, 3, y, W[3])
        px(img, 4, y, W[3] if y < 24 else W[2])
        px(img, 5, y, W[2])
        px(img, 6, y, W[0])
    hspan(img, 1, 6, 25, W[0])

    # Right flared foot (x = 25..30, y = 20..25)
    px(img, 25, 20, W[0])
    px(img, 26, 20, W[0])
    px(img, 25, 21, W[0])
    px(img, 26, 21, W[4])
    px(img, 27, 21, W[3])
    px(img, 28, 21, W[2])
    px(img, 29, 21, W[1])
    px(img, 30, 21, W[0])
    for y in range(22, 25):
        px(img, 25, y, W[0])
        px(img, 26, y, W[3] if y < 24 else W[2])
        px(img, 27, y, W[2])
        px(img, 28, y, W[2] if y < 24 else W[1])
        px(img, 29, y, W[1])
        px(img, 30, y, W[0])
    hspan(img, 25, 30, 25, W[0])

    # Recessed lower tie-stretcher under rack (x = 7..24, y = 21..23)
    hspan(img, 7, 24, 21, W[1])
    hspan(img, 7, 15, 22, W[2])
    hspan(img, 16, 24, 22, W[1])
    hspan(img, 7, 24, 23, W[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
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
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-brass-bunk-warmer", (32, 16), draw_brass_bunk_warmer()),
        ("fa-dwarf-iron-bowling-ball-cradle", (32, 32), draw_iron_bowling_ball_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()