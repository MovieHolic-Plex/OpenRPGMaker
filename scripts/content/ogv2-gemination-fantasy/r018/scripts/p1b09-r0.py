import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def hline(draw, y, x1, x2, color):
    if x1 <= x2:
        draw.line([(x1, y), (x2, y)], fill=color)


def px(draw, x, y, color):
    draw.point((x, y), fill=color)


def rect(draw, x1, y1, x2, y2, color):
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_beetle_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    J0, J1, J2, J3, J4, J5 = PAL["green"]
    I0, I1, I2, I3, I4, I5, I6 = PAL["cream"]
    S0, S1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # 1. Soft opaque contact shadow (shifted bottom-right for top-left light)
    hline(draw, 28, 28, 29, S1)
    hline(draw, 29, 5, 29, S1)
    hline(draw, 29, 7, 27, S0)
    hline(draw, 30, 6, 28, S1)
    hline(draw, 30, 8, 26, S0)

    # 2. Low ivory plinth in strict 3/4 top-down view (top plane y=20..24, front face y=25..29)
    hline(draw, 20, 7, 24, I0)

    hline(draw, 21, 5, 26, I0)
    hline(draw, 21, 7, 18, I6)
    hline(draw, 21, 19, 24, I5)

    hline(draw, 22, 4, 27, I0)
    hline(draw, 22, 5, 6, I6)
    hline(draw, 22, 7, 21, I5)
    hline(draw, 22, 22, 26, I4)

    hline(draw, 23, 3, 28, I0)
    hline(draw, 23, 4, 5, I6)
    hline(draw, 23, 6, 20, I5)
    hline(draw, 23, 21, 27, I4)

    # Front-top plinth bevel highlight
    hline(draw, 24, 3, 28, I0)
    hline(draw, 24, 4, 5, I5)
    hline(draw, 24, 6, 18, I6)
    hline(draw, 24, 19, 25, I4)
    hline(draw, 24, 26, 27, I3)

    # Cast shadow of the jade beetle onto the ivory plinth top surface
    hline(draw, 22, 9, 24, I3)
    hline(draw, 23, 8, 21, I3)
    hline(draw, 23, 22, 26, I2)
    hline(draw, 24, 21, 25, I3)

    # Plinth front vertical carved face (y=25..29)
    # Recessed upper molding groove
    hline(draw, 25, 3, 28, I0)
    hline(draw, 25, 4, 5, I4)
    hline(draw, 25, 6, 19, I2)
    hline(draw, 25, 20, 27, I1)

    # Carved elven relief panels on front face
    hline(draw, 26, 3, 28, I0)
    hline(draw, 26, 4, 5, I4)
    px(draw, 6, 26, I2)
    hline(draw, 26, 7, 11, I4)
    px(draw, 12, 26, I2)
    hline(draw, 26, 13, 18, I3)
    hline(draw, 26, 14, 16, I5)
    px(draw, 19, 26, I1)
    hline(draw, 26, 20, 24, I2)
    hline(draw, 26, 25, 27, I1)

    hline(draw, 27, 3, 28, I0)
    hline(draw, 27, 4, 5, I3)
    px(draw, 6, 27, I1)
    hline(draw, 27, 7, 11, I3)
    px(draw, 12, 27, I1)
    hline(draw, 27, 13, 18, I2)
    px(draw, 19, 27, I1)
    hline(draw, 27, 20, 24, I2)
    hline(draw, 27, 25, 27, I1)

    # Lower plinth base step & bottom outline
    hline(draw, 28, 4, 27, I0)
    hline(draw, 28, 6, 7, I3)
    hline(draw, 28, 8, 18, I2)
    hline(draw, 28, 19, 25, I1)
    hline(draw, 29, 6, 25, I0)

    # 3. Polished jade rhinoceros beetle body (domed back + pronotum + head)
    # y=8..9: Top peak of domed elytra and small thoracic crown horn
    hline(draw, 8, 11, 12, J0)
    hline(draw, 8, 16, 22, J0)

    px(draw, 10, 9, J0)
    px(draw, 11, 9, J5)
    px(draw, 12, 9, J4)
    hline(draw, 9, 13, 15, J0)
    hline(draw, 9, 16, 21, J4)
    px(draw, 22, 9, J3)
    hline(draw, 9, 23, 24, J0)

    # y=10..14: Broad top plane of domed carapace with 3/4 elytra suture & specular polish
    px(draw, 10, 10, J0)
    hline(draw, 10, 11, 12, J5)
    hline(draw, 10, 13, 14, J4)
    px(draw, 15, 10, J1)
    hline(draw, 10, 16, 21, J4)
    hline(draw, 10, 22, 23, J3)
    px(draw, 24, 10, J2)
    px(draw, 25, 10, J0)

    px(draw, 9, 11, J0)
    hline(draw, 11, 10, 11, J5)
    hline(draw, 11, 12, 13, J4)
    px(draw, 14, 11, J1)
    hline(draw, 11, 15, 17, J4)
    hline(draw, 11, 18, 21, J2)  # 3/4 lengthwise elytra suture across domed back
    hline(draw, 11, 22, 23, J3)
    px(draw, 24, 11, J2)
    px(draw, 25, 11, J0)

    px(draw, 8, 12, J0)
    hline(draw, 12, 9, 12, J4)
    px(draw, 13, 12, J3)
    px(draw, 14, 12, J0)  # Pronotum-elytra seam
    px(draw, 15, 12, J4)
    hline(draw, 12, 16, 19, J5)  # Polished jade specular gleam
    hline(draw, 12, 20, 21, J4)
    hline(draw, 12, 22, 23, J2)  # Suture curve
    px(draw, 24, 12, J2)
    px(draw, 25, 12, J1)
    px(draw, 26, 12, J0)

    px(draw, 8, 13, J0)
    hline(draw, 13, 9, 11, J4)
    hline(draw, 13, 12, 13, J3)
    px(draw, 14, 13, J1)
    hline(draw, 13, 15, 18, J5)
    hline(draw, 13, 19, 22, J4)
    px(draw, 23, 13, J3)
    hline(draw, 13, 24, 25, J1)
    px(draw, 26, 13, J0)

    hline(draw, 14, 6, 7, J0)
    hline(draw, 14, 8, 12, J3)
    px(draw, 13, 14, J2)
    px(draw, 14, 14, J1)
    hline(draw, 14, 15, 21, J4)
    hline(draw, 14, 22, 23, J3)
    hline(draw, 14, 24, 25, J2)
    px(draw, 26, 14, J0)

    # y=15..18: Head, eye bead, and curved front/side wall of the jade carapace
    px(draw, 6, 15, J0)
    hline(draw, 15, 7, 8, J4)
    hline(draw, 15, 9, 12, J3)
    px(draw, 13, 15, J2)
    px(draw, 14, 15, J0)
    hline(draw, 15, 15, 20, J3)
    hline(draw, 15, 21, 23, J2)
    hline(draw, 15, 24, 25, J1)
    px(draw, 26, 15, J0)

    px(draw, 6, 16, J0)
    hline(draw, 16, 7, 8, J3)
    px(draw, 9, 16, J5)  # Carved jade eye highlight
    px(draw, 10, 16, J1)
    hline(draw, 16, 11, 12, J2)
    px(draw, 13, 16, J1)
    px(draw, 14, 16, J0)
    hline(draw, 16, 15, 19, J3)
    hline(draw, 16, 20, 23, J2)
    hline(draw, 16, 24, 25, J1)
    px(draw, 26, 16, J0)

    px(draw, 6, 17, J0)
    hline(draw, 17, 7, 8, J2)
    px(draw, 9, 17, J0)
    hline(draw, 17, 10, 12, J2)
    px(draw, 13, 17, J1)
    hline(draw, 17, 14, 23, J2)
    hline(draw, 17, 24, 25, J1)
    px(draw, 26, 17, J0)

    px(draw, 6, 18, J0)
    hline(draw, 18, 7, 9, J2)
    hline(draw, 18, 10, 25, J1)
    px(draw, 26, 18, J0)

    # 4. Carved legs fused to the sides (far-left foreleg + 3 sculpted near-side legs)
    # Far-side foreleg fused on left side of head/plinth
    px(draw, 5, 19, J0)
    hline(draw, 19, 6, 7, J3)
    px(draw, 8, 19, J1)
    px(draw, 5, 20, J0)
    hline(draw, 20, 6, 7, J2)
    px(draw, 8, 20, J0)
    hline(draw, 21, 5, 7, J0)

    # Near-side Front Leg (x=8..13, y=18..23)
    hline(draw, 18, 11, 12, J4)
    px(draw, 9, 19, J0)
    hline(draw, 19, 10, 11, J4)
    px(draw, 12, 19, J2)
    px(draw, 13, 19, J0)

    px(draw, 9, 20, J0)
    px(draw, 10, 20, J4)
    hline(draw, 20, 11, 12, J2)
    px(draw, 13, 20, J1)

    px(draw, 8, 21, J0)
    hline(draw, 21, 9, 10, J3)
    px(draw, 11, 21, J2)
    hline(draw, 21, 12, 13, J1)

    px(draw, 8, 22, J0)
    hline(draw, 22, 9, 10, J2)
    px(draw, 11, 22, J1)
    hline(draw, 22, 12, 13, J0)
    hline(draw, 23, 8, 11, J0)

    # Near-side Middle Leg (x=14..18, y=18..23)
    hline(draw, 18, 15, 16, J4)
    px(draw, 14, 19, J3)
    hline(draw, 19, 15, 16, J4)
    px(draw, 17, 19, J2)
    px(draw, 18, 19, J0)

    px(draw, 14, 20, J1)
    px(draw, 15, 20, J4)
    hline(draw, 20, 16, 17, J2)
    px(draw, 18, 20, J1)

    px(draw, 14, 21, J0)
    hline(draw, 21, 15, 16, J3)
    px(draw, 17, 21, J2)
    px(draw, 18, 21, J1)

    px(draw, 14, 22, J0)
    hline(draw, 22, 15, 16, J2)
    px(draw, 17, 22, J1)
    px(draw, 18, 22, J0)
    hline(draw, 23, 14, 17, J0)

    # Near-side Hind Leg (x=19..25, y=18..23)
    hline(draw, 18, 20, 21, J3)
    px(draw, 19, 19, J2)
    hline(draw, 19, 20, 21, J3)
    hline(draw, 19, 22, 23, J2)
    px(draw, 24, 19, J1)
    px(draw, 25, 19, J0)

    px(draw, 19, 20, J1)
    px(draw, 20, 20, J2)
    hline(draw, 20, 21, 22, J3)
    hline(draw, 20, 23, 24, J1)
    px(draw, 25, 20, J0)

    hline(draw, 21, 19, 20, J0)
    hline(draw, 21, 21, 22, J2)
    hline(draw, 21, 23, 24, J1)
    px(draw, 25, 21, J0)

    px(draw, 21, 22, J0)
    hline(draw, 22, 22, 23, J2)
    px(draw, 24, 22, J1)
    px(draw, 25, 22, J0)
    hline(draw, 23, 21, 24, J0)

    # 5. Tall forked rhinoceros horn sweeping up from head and forking above the domed back
    # Base joining front of head (y=14..16)
    px(draw, 4, 16, J0)
    px(draw, 5, 16, J3)
    px(draw, 6, 16, J2)

    px(draw, 3, 15, J0)
    px(draw, 4, 15, J4)
    px(draw, 5, 15, J3)
    px(draw, 6, 15, J2)

    px(draw, 3, 14, J0)
    px(draw, 4, 14, J4)
    px(draw, 5, 14, J3)
    px(draw, 6, 14, J0)

    # Ascending curved horn shaft (y=7..13)
    px(draw, 3, 13, J0)
    px(draw, 4, 13, J5)
    px(draw, 5, 13, J3)
    px(draw, 6, 13, J0)

    for y_h in (11, 12):
        px(draw, 3, y_h, J0)
        px(draw, 4, y_h, J5)
        px(draw, 5, y_h, J4)
        px(draw, 6, y_h, J0)

    px(draw, 3, 10, J0)
    px(draw, 4, 10, J5)
    px(draw, 5, 10, J4)
    px(draw, 6, 10, J2)
    px(draw, 7, 10, J0)

    px(draw, 4, 9, J0)
    px(draw, 5, 9, J5)
    px(draw, 6, 9, J4)
    px(draw, 7, 9, J2)
    px(draw, 8, 9, J0)

    px(draw, 4, 8, J0)
    px(draw, 5, 8, J5)
    px(draw, 6, 8, J4)
    px(draw, 7, 8, J3)
    px(draw, 8, 8, J0)

    px(draw, 5, 7, J0)
    px(draw, 6, 7, J5)
    px(draw, 7, 7, J4)
    px(draw, 8, 7, J3)
    px(draw, 9, 7, J2)
    px(draw, 10, 7, J0)

    # Fork crown spreading right above the domed back (y=1..6)
    px(draw, 5, 6, J0)
    px(draw, 6, 6, J5)
    hline(draw, 6, 7, 8, J4)
    hline(draw, 6, 9, 10, J3)
    px(draw, 11, 6, J2)
    px(draw, 12, 6, J0)

    px(draw, 5, 5, J0)
    px(draw, 6, 5, J5)
    px(draw, 7, 5, J4)
    px(draw, 8, 5, J3)
    px(draw, 9, 5, J0)  # V-crotch of fork
    px(draw, 10, 5, J4)
    hline(draw, 5, 11, 12, J3)
    px(draw, 13, 5, J2)
    px(draw, 14, 5, J0)

    # Left prong & Right prong arching above the carapace
    px(draw, 5, 4, J0)
    px(draw, 6, 4, J5)
    px(draw, 7, 4, J4)
    px(draw, 8, 4, J0)
    px(draw, 11, 4, J0)
    px(draw, 12, 4, J5)
    px(draw, 13, 4, J4)
    px(draw, 14, 4, J2)
    px(draw, 15, 4, J0)

    px(draw, 5, 3, J0)
    px(draw, 6, 3, J5)
    px(draw, 7, 3, J3)
    px(draw, 8, 3, J0)
    px(draw, 12, 3, J0)
    px(draw, 13, 3, J5)
    px(draw, 14, 3, J3)
    px(draw, 15, 3, J0)

    px(draw, 6, 2, J0)
    px(draw, 7, 2, J5)
    px(draw, 8, 2, J0)
    px(draw, 13, 2, J0)
    px(draw, 14, 2, J5)
    px(draw, 15, 2, J0)

    hline(draw, 1, 6, 7, J0)
    hline(draw, 1, 14, 15, J0)

    return img


def draw_swan_neck_vase():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    T0, T1, T2, T3, T4, T5 = PAL["teal"]
    I0, I1, I2, I3, I4, I5, I6 = PAL["cream"]
    S0, S1 = PAL["asphalt"][0], PAL["asphalt"][1]

    # 1. Soft opaque contact shadow under the vase foot
    px(draw, 23, 28, S1)
    hline(draw, 29, 10, 24, S1)
    hline(draw, 29, 11, 22, S0)
    hline(draw, 30, 11, 22, S1)
    hline(draw, 30, 13, 20, S0)

    # 2. Vase row spans (y -> (x_left, x_right)):
    # Heavy pear-shaped belly (y=13..26) on curved foot (y=27..29),
    # rising into an S-curved swan neck (y=6..12) and flared open 3/4 lip (y=1..5)
    spans = {
        1: (13, 20),
        2: (11, 22),
        3: (10, 23),
        4: (10, 23),
        5: (10, 22),
        6: (11, 20),
        7: (11, 18),
        8: (10, 16),
        9: (9, 15),
        10: (9, 15),
        11: (9, 16),
        12: (10, 18),
        13: (9, 20),
        14: (8, 22),
        15: (7, 23),
        16: (6, 24),
        17: (6, 25),
        18: (5, 25),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (6, 25),
        25: (7, 24),
        26: (9, 22),
        27: (9, 22),
        28: (10, 21),
        29: (12, 19),
    }

    # Base fill with core sea-green glaze midtone
    for y, (xl, xr) in spans.items():
        hline(draw, y, xl, xr, T3)

    # 3. 3/4 Top-down volume & cylindrical/spherical glaze shading
    # Heavy pear-shaped belly (y=13..26):
    # Broad upward-facing rounded shoulder plane (y=13..19) lit from top-left
    for y in range(13, 27):
        xl, xr = spans[y]
        w = xr - xl + 1
        # Cylindrical right-side shadow wrap
        sh1_start = xr - max(2, w // 5)
        sh2_start = xr - max(4, (w * 2) // 5)
        hline(draw, y, sh2_start, xr, T2)
        hline(draw, y, sh1_start, xr, T1)

    # Bottom rounding shadow of the heavy pear belly (y=24..26)
    hline(draw, 24, 7, 19, T2)
    hline(draw, 24, 20, 24, T1)
    hline(draw, 25, 8, 16, T2)
    hline(draw, 25, 17, 23, T1)
    hline(draw, 26, 9, 14, T2)
    hline(draw, 26, 15, 21, T1)

    # Subtle glazed reflected bounce light along far-right belly curve
    for y_ref in range(19, 23):
        px(draw, 24, y_ref, T2)

    # Broad 3/4 top-plane lit shoulder crescent curving downward across the front (y=13..19)
    hline(draw, 13, 10, 17, T4)
    hline(draw, 14, 9, 19, T4)
    hline(draw, 15, 8, 19, T4)
    hline(draw, 16, 7, 19, T4)
    hline(draw, 17, 7, 18, T4)
    hline(draw, 18, 6, 16, T4)
    hline(draw, 19, 6, 13, T4)
    hline(draw, 20, 6, 9, T4)
    hline(draw, 21, 6, 8, T4)
    hline(draw, 22, 6, 7, T4)

    # Crisp glazed ceramic specular highlight window on top-left pear shoulder
    hline(draw, 14, 10, 12, T5)
    hline(draw, 15, 9, 12, T5)
    hline(draw, 16, 8, 11, T5)
    hline(draw, 17, 8, 10, T5)
    hline(draw, 18, 7, 9, T5)
    px(draw, 7, 20, T5)
    px(draw, 7, 21, T5)

    # Molded foot ring detail (y=27..28)
    hline(draw, 27, 10, 13, T4)
    hline(draw, 27, 14, 17, T3)
    hline(draw, 27, 18, 21, T1)
    hline(draw, 28, 11, 13, T3)
    hline(draw, 28, 14, 17, T2)
    hline(draw, 28, 18, 20, T1)

    # 4. Curved swan neck shading (y=6..12)
    # y=6: Shaded overhang directly beneath the flared lip
    hline(draw, 6, 12, 13, T3)
    hline(draw, 6, 14, 17, T2)
    hline(draw, 6, 18, 19, T1)

    # y=7..12: Graceful S-curve neck with left-edge glaze highlight & right-edge shadow
    neck_rows = [
        (7, 12, 12, 13, 14, 15, 16, 17),
        (8, 11, 11, 12, 13, 14, 14, 15),
        (9, 10, 10, 11, 12, 13, 13, 14),
        (10, 10, 10, 11, 11, 12, 13, 14),
        (11, 10, 10, 11, 12, 13, 14, 15),
        (12, 11, 11, 12, 13, 14, 15, 17),
    ]
    for y_n, s5a, s5b, s4a, s4b, s3b, s2b, s1b in neck_rows:
        hline(draw, y_n, s4a, s4b, T4)
        hline(draw, y_n, s5a, s5b, T5)
        hline(draw, y_n, s4b + 1, s3b, T3)
        if s3b + 1 <= s2b:
            hline(draw, y_n, s3b + 1, s2b, T2)
        if s2b + 1 <= s1b:
            hline(draw, y_n, s2b + 1, s1b, T1)

    # 5. Flared open 3/4 elliptical lip & hollow open mouth (y=1..5)
    # y=2: Upper back flared rim bevel
    hline(draw, 2, 13, 17, T5)
    hline(draw, 2, 18, 20, T4)

    # y=3..4: Open dark hollow throat inside the flared elliptical rim
    px(draw, 11, 3, T5)
    px(draw, 12, 3, T4)
    hline(draw, 3, 13, 16, T0)  # Deep shaded left interior throat
    hline(draw, 3, 17, 19, T1)
    px(draw, 20, 3, T2)         # Top-left light hitting far-right inner wall
    hline(draw, 3, 21, 22, T3)

    hline(draw, 4, 11, 12, T5)
    px(draw, 13, 4, T4)
    hline(draw, 4, 14, 17, T0)  # Hollow opening
    hline(draw, 4, 18, 19, T1)
    hline(draw, 4, 20, 21, T4)
    px(draw, 22, 4, T2)

    # y=5: Gleaming front upturned lip ridge
    hline(draw, 5, 11, 12, T4)
    hline(draw, 5, 13, 17, T5)
    hline(draw, 5, 18, 20, T4)
    px(draw, 21, 5, T2)

    # 6. Watertight own-material dark sea-green outline (T0) around entire vase silhouette
    min_y, max_y = min(spans.keys()), max(spans.keys())
    for y in range(min_y, max_y + 1):
        xl, xr = spans[y]
        if y == min_y or y == max_y:
            hline(draw, y, xl, xr, T0)
            continue
        prev_l, prev_r = spans[y - 1]
        next_l, next_r = spans[y + 1]

        left_in = max(xl, prev_l - 1, next_l - 1)
        right_in = min(xr, prev_r + 1, next_r + 1)
        hline(draw, y, xl, left_in, T0)
        hline(draw, y, right_in, xr, T0)

    # 7. One ivory reed sweeping gracefully across the glazed front belly (x=9..22, y=15..25)
    # Subtle relief glaze shadow beneath the raised ivory motif
    reed_glaze_shadow = [
        (10, 26), (11, 25), (12, 24), (15, 22), (17, 21), (19, 20),
        (20, 19), (21, 18), (22, 18), (15, 24), (16, 24), (17, 24),
        (18, 25), (19, 25),
    ]
    for sx, sy in reed_glaze_shadow:
        px(draw, sx, sy, T1)

    # Dark ivory anchor/relief accents (cream[0] & cream[1])
    px(draw, 9, 26, I0)
    px(draw, 22, 17, I0)
    px(draw, 19, 24, I1)
    px(draw, 21, 18, I1)

    # Sweeping main ivory reed stalk (lower-left front belly up-right toward shoulder)
    stalk_lit = [
        (9, 25, I4), (10, 24, I5), (11, 23, I5), (12, 22, I6),
        (13, 21, I6), (14, 21, I5), (15, 20, I6), (16, 20, I4),
        (17, 19, I5), (18, 18, I5),
    ]
    stalk_shade = [
        (10, 25, I2), (11, 24, I3), (12, 23, I3), (13, 22, I4),
        (15, 21, I3), (17, 20, I3), (18, 19, I3),
    ]
    for rx, ry, col in stalk_shade + stalk_lit:
        px(draw, rx, ry, col)

    # One slender sweeping reed leaf arching rightward off the lower stalk
    leaf_pixels = [
        (13, 23, I4), (14, 23, I5), (15, 23, I5), (16, 23, I4),
        (17, 23, I3), (17, 24, I4), (18, 24, I3),
    ]
    for lx, ly, col in leaf_pixels:
        px(draw, lx, ly, col)

    # Feathery ivory reed plume / seed-head at upper-right tip (x=18..22, y=15..18)
    plume_pixels = [
        (19, 18, I4), (20, 18, I3),
        (18, 17, I6), (19, 17, I5), (20, 17, I4), (21, 17, I3),
        (19, 16, I6), (20, 16, I5), (21, 16, I4), (22, 16, I3),
        (20, 15, I5), (21, 15, I4),
    ]
    for px_x, px_y, col in plume_pixels:
        px(draw, px_x, px_y, col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) is outside the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-queen-beetle-statue", (32, 32), draw_beetle_statue()),
        ("fa-elven-swan-neck-vase", (32, 32), draw_swan_neck_vase()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()