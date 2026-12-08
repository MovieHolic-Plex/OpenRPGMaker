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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
VALID_RGBS = {rgba[:3] for cols in PAL.values() for rgba in cols}


def put_row(px, y, x_start, colors):
    for i, col in enumerate(colors):
        if col is not None:
            px[x_start + i, y] = col


def draw_leaf_cradle():
    """Draw 32x16 elven leaf cradle in 3/4 top-down view."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    F0, F1, F2, F3, F4, F5, F6 = PAL["foliage"]
    S0, S1, S2, S3, S4, S5, S6 = PAL["steel"]
    WD0, WD1, WD2, WD3, WD4, WD5, WD6 = PAL["wood"]
    W0, W1, W2, W3, W4, W5, W6 = PAL["white"]
    CR0, CR1, CR2, CR3, CR4, CR5, CR6 = PAL["cream"]
    K0, K1, K2, K3, K4, K5 = PAL["kinari"]
    A0, A1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # y=0..2: Curled willow leaf hood arching up on left + back leaf top rim
    put_row(px, 0, 4, [F0, F0, F0, F0, F0])
    put_row(px, 1, 3, [F0, F6, F6, F5, F5, F4, F0])
    put_row(
        px,
        2,
        2,
        [
            F0, F5, F5, F4,          # lit left outer curve of hood
            F1, F0, F1,              # shaded underside of overhanging hood
            F5, F6, F0,              # curled pointed leaf tip of hood
            F0, F0, F0, F0, F0, F0, F0, F0, F0, F0, F0, F0, F0, F0, F0,  # back leaf rim (12..26)
            F0, F0, F0,              # sweeping up toward right foot tip (27..29)
        ],
    )

    # y=3..7: 5 full interior rows of plump pillow + folded sheet cuff + blanket + cream wool mattress
    # Row y=3
    put_row(
        px,
        3,
        1,
        [
            F0, F5, F4, F3, F1,                      # hood wall + inner cast shadow (1..5)
            W1, W4, W5, W5, W4, CR1,                 # pillow top row (6..11)
            CR5, CR6,                                # folded cream sheet cuff (12..13)
            K3, K4, K4, K2, K4, K4, K3, K2, K3, CR3, CR2,  # blanket & mattress top (14..24)
            F2, F3, F4, F5, F6, F0,                  # tapered right pointed leaf tip (25..30)
        ],
    )

    # Row y=4
    put_row(
        px,
        4,
        1,
        [
            F0, F5, F4, F3, F1,                      # hood wall (1..5)
            W2, W5, W6, W6, W5, W2,                  # plump bright pillow (6..11)
            CR1, CR6, CR5,                           # crease + cream cuff (12..14)
            K4, K5, K4, K3, K5, K5, K4, K3, K4, CR4, CR3, CR2,  # quilted blanket + cream mattress (15..26)
            F3, F4, F2, F0,                          # right pointed willow end (27..30)
        ],
    )

    # Row y=5
    put_row(
        px,
        5,
        1,
        [
            F0, F5, F4, F5, F2,                      # hood edge catching light (1..5)
            W3, W5, W6, W5, W4, W2,                  # pillow middle row (6..11)
            CR1, CR6, CR5,                           # crease + cream cuff (12..14)
            K4, K5, K5, K3, K5, K4, K4, K2, K4, CR4, CR3, CR2,  # blanket + cream wool (15..26)
            F5, F3, F0,                              # right leaf rim sweeping forward (27..29)
        ],
    )

    # Row y=6
    put_row(
        px,
        6,
        1,
        [
            F0, F4, S5, F5, F2,                      # silver midrib starting down left leaf spine (1..5)
            W2, W4, W5, W4, W3, W1,                  # pillow lower curve (6..11)
            CR1, CR5, CR4,                           # crease + cream cuff (12..14)
            K3, K4, K4, K2, K4, K4, K3, K2, CR4, CR3, CR2,  # blanket + cream wool (15..25)
            F6, F3, F0,                              # right near leaf rim (26..28)
        ],
    )

    # Row y=7
    put_row(
        px,
        7,
        1,
        [
            F0, F3, S5, S3, F6,                      # silver midrib + curving near lip (1..5)
            F5, W2, W3, W3, W2, CR0,                 # pillow bottom tuck behind front rim (6..11)
            CR3, CR3,                                # cuff bottom tuck (12..13)
            K2, K3, K3, K1, K3, K2, K2, K1, CR2, CR2,  # blanket bottom tuck (14..23)
            F5, F6, F4, S4, F0,                      # right leaf lip + silver rib end (24..28)
        ],
    )

    # y=8: Rolled bright upper lip of the near curled willow leaf
    put_row(
        px,
        8,
        2,
        [
            F0, F3, S6, S3, F5,
            F6, F6, F5, F6, F6, F5, F5, F6, F5, F5, F6, F5, F5, F5, F4, F5, F5,
            F5, S5, S3, F2, F0,
        ],
    )

    # y=9: Deep rounded front willow leaf belly with diagonal leaf veins + silver midrib sweep
    put_row(
        px,
        9,
        2,
        [
            F0, F2, F4, S6, S5, S2,
            F4, F4, F5, F4, F3, F4, F4, F5, F4, F3, F4, F3, F4, F3, F3,
            S5, S4, F3, F1, F0,
        ],
    )

    # y=10: Thick silver midrib upper bright ridge across near leaf belly
    put_row(
        px,
        10,
        3,
        [
            F0, F2, F3, S5, S6,
            S6, S6, S5, S6, S5, S5, S6, S5, S5, S5, S4, S5, S4, S4, S5,
            S3, F3, F2, F1, F0,
        ],
    )

    # y=11: Thick silver midrib lower shaded ridge + outer vine rocker curl tips
    px[3, 11] = WD0
    put_row(
        px,
        11,
        4,
        [
            F0, F1, F2, S2,
            S3, S2, S2, S3, S2, S1, S2, S2, S1, S2, S2, S1, S2, S3, S2,
            F2, F1, F1, F0,
        ],
    )
    px[28, 11] = WD0

    # y=12: Cradle hull bottom outline + silver midrib clasps descending to rockers + curled rocker tips
    put_row(px, 12, 2, [WD0, WD5, WD0])
    put_row(
        px,
        12,
        5,
        [
            F0, F0, F1, S5, S2, F1, F0,              # left hull bottom + silver clasp at x=8..9
            F0, F0, F0, F0, F0, F0, F0, F0,          # center hull outline above open gap (12..19)
            F0, F1, S5, S2, F1, F0,                  # right silver clasp at x=22..23 + hull bottom
        ],
    )
    put_row(px, 12, 27, [WD0, WD4, WD0])

    # y=13..15: Two separate curved crescent vine rockers with central gap (x=14..17 open)
    # Left crescent vine rocker (x=3..13)
    put_row(px, 13, 3, [WD0, WD5, WD4, WD3, WD2, S5, S2, WD3, WD4, WD5, WD0])
    put_row(px, 14, 4, [WD0, WD2, WD4, WD4, WD3, WD3, WD2, WD1, WD0])
    put_row(px, 15, 4, [A1, A0, WD0, WD0, WD0, WD0, WD0, A0, A1])

    # Right crescent vine rocker (x=18..28)
    put_row(px, 13, 18, [WD0, WD4, WD4, WD3, S5, S2, WD2, WD3, WD4, WD3, WD0])
    put_row(px, 14, 19, [WD0, WD2, WD3, WD4, WD3, WD3, WD2, WD1, WD0])
    put_row(px, 15, 19, [A1, A0, WD0, WD0, WD0, WD0, WD0, A0, A1])

    return img


def draw_moth_screen():
    """Draw 32x32 three-panel folding elven moth-wing fire screen in a zigzag on small feet."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # Bronze ramp (cha)
    B0, B1, B2, B3, B4, B5, B6, B7 = PAL["cha"]
    # Pale cream & warm silk tones
    CR3, CR4, CR5, CR6 = PAL["cream"][3], PAL["cream"][4], PAL["cream"][5], PAL["cream"][6]
    K1, K3, K4 = PAL["kinari"][1], PAL["kinari"][3], PAL["kinari"][4]
    # Lilac / lavender tones
    L_DEEP = PAL["concrete"][1]   # #544c68 deep violet-lilac
    L_DARK = PAL["concrete"][2]   # #706a80 dark lilac
    L_MID = PAL["white"][1]       # #9490a4 medium dusty lilac
    L_PERI = PAL["navy"][5]       # #8690c4 soft periwinkle lilac
    L_SOFT = PAL["white"][2]      # #b4b0be soft lavender lilac
    L_PALE = PAL["white"][3]      # #d0ccd4 pale lilac
    L_BLUSH = PAL["pink"][4]      # #e09aa8 warm orchid-lilac highlight
    # Contact shadows
    A0, A1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # 1. Small splayed bronze feet + tight contact shadows at the 4 zigzag corners
    # Foot 0: Back-left outer foot (under x=3, y=23)
    put_row(px, 24, 2, [B0, B5, B0])
    put_row(px, 25, 1, [B0, B6, B3, B0])
    put_row(px, 26, 1, [A1, A0, A0, A1])

    # Foot 1: Front Hinge 1 foot (under x=10..11, y=27)
    put_row(px, 28, 9, [B0, B5, B2, B0])
    put_row(px, 29, 8, [B0, B6, B4, B3, B2, B0])
    put_row(px, 30, 8, [A1, B0, B0, B0, B0, A1])
    put_row(px, 31, 8, [A1, A0, A0, A0, A0, A1])

    # Foot 2: Back Hinge 2 foot (under x=20..21, y=23)
    put_row(px, 24, 19, [B0, B4, B2])
    put_row(px, 25, 19, [B0, B5, B0])
    put_row(px, 26, 19, [A1, A0, A1])

    # Foot 3: Front-right outer foot (under x=28, y=27)
    put_row(px, 28, 27, [B0, B4, B0])
    put_row(px, 29, 27, [B0, B5, B3, B0])
    put_row(px, 30, 27, [A1, B0, B0, A1])
    put_row(px, 31, 27, [A1, A0, A0, A1])

    # 2. Panel 1: Left wing-shaped panel (x=1..9), sloping forward-right from back-left (3,23) to front Hinge 1 (10,27)
    y_top_l = {1: 4, 2: 3, 3: 2, 4: 2, 5: 2, 6: 3, 7: 4, 8: 5, 9: 6}
    y_bot_l = {1: 11, 2: 21, 3: 23, 4: 23, 5: 24, 6: 24, 7: 25, 8: 25, 9: 26}
    x_left_edge = {}
    for y in range(2, 27):
        if y == 2:
            x_left_edge[y] = 3
        elif y == 3:
            x_left_edge[y] = 2
        elif 4 <= y <= 11:
            x_left_edge[y] = 1  # upper forewing lobe
        elif y == 12:
            x_left_edge[y] = 2
        elif 13 <= y <= 14:
            x_left_edge[y] = 3  # moth-wing waist notch
        elif 15 <= y <= 21:
            x_left_edge[y] = 2  # lower hindwing lobe
        else:
            x_left_edge[y] = 3

    panel1_mask = set()
    for x in range(1, 10):
        for y in range(y_top_l[x], y_bot_l[x] + 1):
            if x >= x_left_edge[y]:
                panel1_mask.add((x, y))

    panel1_silk = set()
    for x, y in sorted(panel1_mask):
        is_outline = (
            (x - 1, y) not in panel1_mask
            or (x, y - 1) not in panel1_mask
            or (x, y + 1) not in panel1_mask
            or (x < 9 and (x + 1, y) not in panel1_mask)
        )
        if is_outline:
            px[x, y] = B0
        elif y == y_top_l[x] + 1:
            px[x, y] = B7  # bright 3/4 top bronze plane
        elif y == y_top_l[x] + 2:
            px[x, y] = B4  # top rail front molding
        elif y == y_bot_l[x] - 1:
            px[x, y] = B3  # bottom rail front face
        elif y == y_bot_l[x] - 2:
            px[x, y] = B5  # bottom rail 3/4 top sill
        elif x == x_left_edge[y] + 1:
            px[x, y] = B6 if y < 14 else B5  # lit left bronze wing rim
        else:
            panel1_silk.add((x, y))
            dist_edge = x - (x_left_edge[y] + 2)
            dist_top = y - (y_top_l[x] + 3)
            dist_bot = (y_bot_l[x] - 3) - y
            if dist_top == 0:
                px[x, y] = L_MID if dist_edge == 0 else L_SOFT
            elif dist_edge == 0:
                px[x, y] = L_PERI if y < 13 else L_MID
            elif dist_edge == 1 or dist_top == 1 or dist_bot <= 1:
                if y <= 8 and dist_edge <= 1:
                    px[x, y] = L_BLUSH
                elif dist_bot == 0:
                    px[x, y] = L_SOFT
                else:
                    px[x, y] = L_PALE
            else:
                px[x, y] = CR6 if (x + y < 22) else (CR5 if y < 20 else CR4)

    # Fine branching moth-wing veins on Panel 1 (strictly linear branches, zero spots)
    p1_veins = [
        (9, 13, L_MID), (8, 12, L_MID), (7, 10, L_MID), (6, 9, L_MID), (5, 7, L_DARK), (4, 6, L_DARK),
        (6, 10, L_SOFT), (5, 10, L_MID), (4, 9, L_DARK),
        (9, 15, L_MID), (8, 15, L_MID), (7, 14, L_MID), (6, 14, L_DARK),
        (9, 18, L_MID), (8, 18, L_MID), (7, 18, L_MID), (6, 19, L_MID), (5, 20, L_DARK),
        (7, 19, L_SOFT), (6, 21, L_DARK),
    ]
    for vx, vy, vc in p1_veins:
        if (vx, vy) in panel1_silk:
            px[vx, vy] = vc

    # 3. Panel 2: Center wing/crest panel (x=12..19), receding back-right from Hinge 1 (11,27) to Hinge 2 (20,23)
    y_top_c = {12: 6, 13: 5, 14: 4, 15: 3, 16: 3, 17: 3, 18: 4, 19: 5}
    y_bot_c = {12: 26, 13: 26, 14: 25, 15: 25, 16: 24, 17: 24, 18: 23, 19: 23}

    panel2_silk = set()
    for x in range(12, 20):
        yt = y_top_c[x]
        yb = y_bot_c[x]
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                px[x, y] = B0
            elif y == yt + 1:
                px[x, y] = B6  # 3/4 top plane of center arch
            elif y == yt + 2:
                px[x, y] = B3
            elif y == yb - 1:
                px[x, y] = B2
            elif y == yb - 2:
                px[x, y] = B4  # 3/4 top sill of center bottom rail
            else:
                panel2_silk.add((x, y))
                dt = y - (yt + 3)
                db = (yb - 3) - y
                # Center panel angles away from top-left light -> 1 step deeper shading
                if x == 12 or dt == 0:
                    px[x, y] = L_DARK
                elif dt == 1 or db == 0 or x == 19:
                    px[x, y] = L_MID
                elif dt == 2 or db == 1 or x == 13 or x == 18:
                    px[x, y] = L_SOFT
                else:
                    px[x, y] = CR4 if y < 16 else (K4 if y < 19 else CR3)

    # Raised central bronze finial crest (single central lance/diamond crest, avoiding ear tufts)
    put_row(px, 1, 15, [B0, B0])
    put_row(px, 2, 14, [B0, B7, B5, B0])
    put_row(px, 3, 15, [B6, B5])

    # Fine branching veins on Panel 2 (slender Y-fan venation, zero round shapes)
    p2_veins = [
        (15, 13, K1), (15, 14, K1), (15, 15, K1), (15, 16, K1),
        (14, 12, L_DARK), (14, 10, L_DARK), (13, 8, L_DARK),
        (16, 12, L_DARK), (17, 10, L_DARK), (18, 8, L_DARK),
        (14, 17, L_DARK), (13, 19, L_DARK),
        (16, 17, L_DARK), (17, 18, L_DARK), (18, 19, L_DARK),
    ]
    for vx, vy, vc in p2_veins:
        if (vx, vy) in panel2_silk:
            px[vx, vy] = vc

    # 4. Panel 3: Right wing-shaped panel (x=22..30), advancing front-right from Hinge 2 (21,23) to front-right (28,27)
    y_top_r = {22: 5, 23: 5, 24: 4, 25: 4, 26: 4, 27: 4, 28: 5, 29: 6, 30: 7}
    y_bot_r = {22: 24, 23: 24, 24: 25, 25: 25, 26: 26, 27: 26, 28: 27, 29: 24, 30: 14}
    x_right_edge = {}
    for y in range(4, 28):
        if y == 4:
            x_right_edge[y] = 27
        elif y == 5:
            x_right_edge[y] = 28
        elif y == 6:
            x_right_edge[y] = 29
        elif 7 <= y <= 14:
            x_right_edge[y] = 30  # broad upper forewing lobe
        elif y == 15:
            x_right_edge[y] = 29
        elif 16 <= y <= 17:
            x_right_edge[y] = 28  # moth-wing waist notch
        elif 18 <= y <= 24:
            x_right_edge[y] = 29  # rounded lower hindwing lobe
        else:
            x_right_edge[y] = 28

    panel3_mask = set()
    for x in range(22, 31):
        for y in range(y_top_r[x], y_bot_r[x] + 1):
            if x <= x_right_edge[y]:
                panel3_mask.add((x, y))

    panel3_silk = set()
    for x, y in sorted(panel3_mask):
        is_outline = (
            (x + 1, y) not in panel3_mask
            or (x, y - 1) not in panel3_mask
            or (x, y + 1) not in panel3_mask
            or (x > 22 and (x - 1, y) not in panel3_mask)
        )
        if is_outline:
            px[x, y] = B0
        elif y == y_top_r[x] + 1:
            px[x, y] = B7  # bright 3/4 top bronze plane
        elif y == y_top_r[x] + 2:
            px[x, y] = B4  # top rail front molding
        elif y == y_bot_r[x] - 1:
            px[x, y] = B2  # bottom rail front face
        elif y == y_bot_r[x] - 2:
            px[x, y] = B5  # bottom rail 3/4 top sill
        elif x == x_right_edge[y] - 1:
            px[x, y] = B4 if y < 16 else B3  # right bronze wing frame bar
        else:
            panel3_silk.add((x, y))
            dist_edge = (x_right_edge[y] - 2) - x
            dist_top = y - (y_top_r[x] + 3)
            dist_bot = (y_bot_r[x] - 3) - y
            if dist_top == 0 or x == 22:
                px[x, y] = L_MID if dist_top == 0 else L_SOFT
            elif dist_edge == 0:
                px[x, y] = L_PERI if y < 16 else L_MID
            elif dist_edge == 1 or dist_top == 1 or dist_bot <= 1:
                if y <= 10 and dist_edge <= 1:
                    px[x, y] = L_BLUSH
                elif dist_bot == 0:
                    px[x, y] = L_SOFT
                else:
                    px[x, y] = L_PALE
            else:
                px[x, y] = CR6 if y < 15 else (CR5 if y < 21 else CR4)

    # Fine branching moth-wing veins on Panel 3 (radiating outward from hinge, zero spots)
    p3_veins = [
        (22, 12, L_MID), (23, 11, L_MID), (24, 10, L_MID), (25, 9, L_MID), (26, 8, L_DARK), (27, 8, L_DARK),
        (25, 10, L_SOFT), (26, 11, L_MID), (27, 11, L_DARK),
        (22, 15, L_MID), (23, 15, L_MID), (24, 15, L_MID), (25, 16, L_DARK),
        (22, 18, L_MID), (23, 18, L_MID), (24, 19, L_MID), (25, 20, L_MID), (26, 21, L_DARK),
        (24, 20, L_SOFT), (25, 22, L_DARK),
    ]
    for vx, vy, vc in p3_veins:
        if (vx, vy) in panel3_silk:
            px[vx, vy] = vc

    # 5. Vertical bronze hinge posts at the two zigzag folds (Hinge 1 front at x=10..11, Hinge 2 back at x=20..21)
    # Hinge 1 (convex front fold: bright left face x=10, shaded right turn x=11)
    put_row(px, 6, 10, [B0, B0])
    for y in range(7, 27):
        if y in (10, 11, 21, 22):
            px[10, y] = B7
            px[11, y] = B4
        else:
            px[10, y] = B6 if y < 17 else B5
            px[11, y] = B2 if y < 17 else B1
    put_row(px, 27, 10, [B0, B0])

    # Hinge 2 (concave back fold: shaded valley x=20, lit turn x=21)
    put_row(px, 4, 20, [B0, B0])
    for y in range(5, 23):
        if y in (8, 9, 18, 19):
            px[20, y] = B3
            px[21, y] = B6
        else:
            px[20, y] = B1
            px[21, y] = B5 if y < 15 else B4
    put_row(px, 23, 20, [B0, B0])

    return img


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{name}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-leaf-cradle", (32, 16), draw_leaf_cradle()),
        ("fa-elven-moth-screen", (32, 32), draw_moth_screen()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()