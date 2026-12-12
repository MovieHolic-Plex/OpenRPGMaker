import math
import os
from pathlib import Path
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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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


C = {ramp: [hex_to_rgba(h) for h in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGB = {
    (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    for shades in PALETTE.values()
    for h in shades
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_helmet_rack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = C["wood"]
    CD = C["cedar"]
    ST = C["steel"]
    GL = C["glass"]
    CH = C["cha"]
    YL = C["yellow"]
    IN = C["ink"]
    AS = C["asphalt"]

    # 1. Contact shadows & damp cave puddle underneath post and hanging helmet
    hline(img, 3, 14, 29, IN[0])
    hline(img, 4, 13, 30, AS[0])
    px(img, 2, 29, AS[1])
    px(img, 15, 29, AS[1])

    hline(img, 17, 28, 29, AS[0])
    hline(img, 19, 26, 29, IN[0])
    hline(img, 18, 27, 30, GL[0])
    hline(img, 20, 25, 30, GL[1])
    px(img, 22, 30, GL[2])
    px(img, 28, 30, GL[2])

    # 2. Sturdy wooden post foot / base block (x=3..14, y=23..29) in 3/4 view
    hline(img, 4, 13, 23, W[0])
    for y in range(24, 29):
        px(img, 3, y, W[0])
        px(img, 14, y, W[0])
    hline(img, 4, 13, 29, W[0])

    # Base top plane (y=24..25)
    hline(img, 4, 8, 24, W[5])
    hline(img, 9, 13, 24, W[4])
    hline(img, 4, 7, 25, W[6])
    hline(img, 8, 10, 25, W[5])
    hline(img, 11, 13, 25, W[4])

    # Base front face (y=26..28)
    hline(img, 4, 8, 26, W[3])
    hline(img, 9, 13, 26, W[2])
    hline(img, 4, 6, 27, W[3])
    hline(img, 7, 10, 27, W[2])
    hline(img, 11, 13, 27, W[1])
    hline(img, 4, 5, 28, W[2])
    hline(img, 6, 13, 28, W[1])

    # 3. Short vertical wooden post (x=5..12, y=5..24)
    hline(img, 6, 11, 5, W[0])
    for y in range(6, 25):
        px(img, 5, y, W[0])
        px(img, 12, y, W[0])

    # Post 3/4 top end-grain plane (y=6..9)
    hline(img, 6, 8, 6, W[5])
    hline(img, 9, 11, 6, W[4])
    px(img, 6, 7, CD[5])
    px(img, 7, 7, CD[4])
    px(img, 8, 7, W[4])
    px(img, 9, 7, W[4])
    px(img, 10, 7, W[5])
    px(img, 11, 7, W[4])
    hline(img, 6, 9, 8, W[6])
    hline(img, 10, 11, 8, W[5])
    # Front bevel of post top plane (y=9)
    hline(img, 6, 8, 9, CD[5])
    hline(img, 9, 10, 9, W[6])
    px(img, 11, 9, W[4])

    # Post front face with vertical wood grain (y=10..24)
    for y in range(10, 25):
        px(img, 6, y, W[5] if y < 20 else W[4])
        px(img, 7, y, W[4])
        px(img, 8, y, W[3])
        px(img, 9, y, W[4] if y < 18 else W[3])
        px(img, 10, y, W[2])
        px(img, 11, y, W[1])
    # Wood grain details & base join crease
    vline(img, 7, 11, 15, W[5])
    vline(img, 8, 16, 21, W[2])
    vline(img, 10, 12, 16, W[3])
    px(img, 9, 19, W[2])
    hline(img, 6, 9, 24, W[2])
    hline(img, 10, 11, 24, W[1])

    # 4. Left wooden peg (empty, x=1..5, y=10..15)
    px(img, 1, 10, W[0])
    px(img, 2, 10, W[0])
    px(img, 1, 11, W[0])
    px(img, 2, 11, CD[5])
    hline(img, 3, 5, 11, W[0])

    px(img, 1, 12, W[0])
    hline(img, 2, 3, 12, W[6])
    hline(img, 4, 5, 12, W[5])

    px(img, 1, 13, W[0])
    hline(img, 2, 3, 13, W[4])
    hline(img, 4, 5, 13, W[3])

    px(img, 1, 14, W[0])
    px(img, 2, 14, W[0])
    hline(img, 3, 4, 14, W[2])
    px(img, 5, 14, W[1])

    hline(img, 3, 5, 15, W[0])
    px(img, 5, 16, W[1])

    # 5. Right wooden peg (holding helmet, x=12..17, y=10..15)
    hline(img, 12, 15, 11, W[0])
    px(img, 16, 10, W[0])
    px(img, 17, 10, W[0])
    px(img, 16, 11, CD[5])
    px(img, 17, 11, W[0])

    hline(img, 12, 15, 12, W[5])
    px(img, 16, 12, W[6])
    px(img, 17, 12, W[0])

    hline(img, 12, 15, 13, W[3])
    px(img, 16, 13, W[4])
    px(img, 17, 13, W[0])

    hline(img, 12, 15, 14, W[1])
    px(img, 16, 14, W[0])
    px(img, 17, 14, W[0])

    hline(img, 12, 15, 15, W[0])

    # 6. Leather hanging loop hooking upside-down helmet onto right peg (x=14..16, y=11..17)
    px(img, 14, 11, CH[0])
    px(img, 15, 11, CH[0])
    px(img, 14, 12, CH[5])
    px(img, 15, 12, CH[4])
    px(img, 14, 13, CH[4])
    px(img, 15, 13, CH[3])
    px(img, 14, 14, CH[2])
    px(img, 15, 14, CH[3])
    px(img, 15, 15, CH[2])
    px(img, 16, 15, CH[4])
    px(img, 15, 16, CH[0])
    px(img, 16, 16, CH[3])

    # 7. Upside-down iron helmet (x=15..30, y=15..29)
    # 7a. Wide oval helmet brim & open water-filled bowl (3/4 top plane, y=15..20)
    hline(img, 19, 26, 15, ST[0])

    hline(img, 17, 18, 16, ST[0])
    hline(img, 19, 22, 16, ST[4])
    hline(img, 23, 26, 16, ST[3])
    hline(img, 27, 28, 16, ST[0])

    px(img, 15, 17, ST[0])
    px(img, 16, 17, ST[5])
    px(img, 17, 17, ST[2])
    hline(img, 18, 27, 17, GL[2])
    px(img, 28, 17, ST[3])
    px(img, 29, 17, ST[2])
    px(img, 30, 17, ST[0])

    px(img, 15, 18, ST[0])
    px(img, 16, 18, ST[6])
    px(img, 17, 18, ST[1])
    hline(img, 18, 27, 18, GL[3])
    px(img, 28, 18, ST[4])
    px(img, 29, 18, ST[3])
    px(img, 30, 18, ST[0])

    px(img, 15, 19, ST[0])
    px(img, 16, 19, ST[5])
    px(img, 17, 19, YL[4])  # Brass strap rivet on left brim
    px(img, 18, 19, ST[3])
    hline(img, 19, 26, 19, GL[4])
    px(img, 27, 19, ST[3])
    px(img, 28, 19, ST[3])
    px(img, 29, 19, ST[2])
    px(img, 30, 19, ST[0])

    # Water ripples inside the upside-down helmet bowl (around x=23, y=18)
    px(img, 18, 18, GL[2])
    px(img, 27, 18, GL[2])
    px(img, 23, 18, GL[6])
    px(img, 21, 18, GL[5])
    px(img, 25, 18, GL[5])
    px(img, 22, 17, GL[5])
    px(img, 24, 17, GL[5])
    px(img, 22, 19, GL[5])
    px(img, 24, 19, GL[5])
    px(img, 19, 18, GL[4])

    # Front rim upper highlight & lower overhanging brim flange (y=20..21)
    px(img, 16, 20, ST[0])
    hline(img, 17, 18, 20, ST[5])
    hline(img, 19, 22, 20, ST[6])
    hline(img, 23, 25, 20, ST[5])
    hline(img, 26, 28, 20, ST[3])
    px(img, 29, 20, ST[0])

    px(img, 16, 21, ST[0])
    px(img, 17, 21, ST[3])
    px(img, 18, 21, ST[5])  # Brim rivet
    hline(img, 19, 21, 21, ST[4])
    px(img, 22, 21, ST[6])  # Central helmet ridge clasp
    px(img, 23, 21, ST[3])
    hline(img, 24, 25, 21, ST[3])
    px(img, 26, 21, ST[4])  # Brim rivet
    hline(img, 27, 28, 21, ST[1])
    px(img, 29, 21, ST[0])

    # 7b. Rounded upturned iron dome with central ridge & bottom apex boss (y=22..29)
    # y=22 (under-brim crease)
    px(img, 17, 22, ST[0])
    hline(img, 18, 21, 22, ST[2])
    px(img, 22, 22, ST[5])
    px(img, 23, 22, ST[2])
    hline(img, 24, 27, 22, ST[1])
    px(img, 28, 22, ST[0])

    # y=23
    px(img, 17, 23, ST[0])
    hline(img, 18, 19, 23, ST[5])
    hline(img, 20, 21, 23, ST[4])
    px(img, 22, 23, ST[6])  # Lit left edge of central crest ridge
    px(img, 23, 23, ST[3])
    hline(img, 24, 25, 23, ST[3])
    hline(img, 26, 27, 23, ST[2])
    px(img, 28, 23, ST[0])

    # y=24
    px(img, 17, 24, ST[0])
    hline(img, 18, 19, 24, ST[5])
    hline(img, 20, 21, 24, ST[4])
    px(img, 22, 24, ST[5])
    px(img, 23, 24, ST[2])
    hline(img, 24, 25, 24, ST[3])
    hline(img, 26, 27, 24, ST[1])
    px(img, 28, 24, ST[0])

    # y=25
    px(img, 17, 25, ST[0])
    px(img, 18, 25, ST[4])
    hline(img, 19, 20, 25, ST[5])
    px(img, 21, 25, ST[3])
    px(img, 22, 25, ST[5])
    px(img, 23, 25, ST[2])
    hline(img, 24, 25, 25, ST[2])
    hline(img, 26, 27, 25, ST[1])
    px(img, 28, 25, ST[0])

    # y=26
    px(img, 18, 26, ST[0])
    hline(img, 19, 20, 26, ST[4])
    px(img, 21, 26, ST[3])
    px(img, 22, 26, ST[4])
    px(img, 23, 26, ST[2])
    hline(img, 24, 25, 26, ST[2])
    px(img, 26, 26, ST[1])
    px(img, 27, 26, ST[0])

    # y=27
    px(img, 19, 27, ST[0])
    hline(img, 20, 21, 27, ST[3])
    px(img, 22, 27, ST[4])
    px(img, 23, 27, ST[2])
    hline(img, 24, 25, 27, ST[1])
    px(img, 26, 27, ST[0])

    # y=28..29 (inverted bottom dome outline + pointing-down crest finial)
    hline(img, 20, 21, 28, ST[0])
    px(img, 22, 28, ST[3])
    px(img, 23, 28, ST[1])
    hline(img, 24, 25, 28, ST[0])
    hline(img, 22, 23, 29, ST[0])

    # 8. Falling cave water drops from above into the helmet (x=19..27, y=1..17)
    # Top forming drip (y=1..4)
    hline(img, 22, 24, 1, GL[0])
    px(img, 22, 2, GL[0])
    px(img, 23, 2, GL[6])
    px(img, 24, 2, GL[0])
    px(img, 22, 3, GL[0])
    px(img, 23, 3, GL[4])
    px(img, 24, 3, GL[0])
    px(img, 23, 4, GL[0])

    # Mid-air teardrop (y=6..11)
    px(img, 23, 6, GL[0])
    px(img, 22, 7, GL[0])
    px(img, 23, 7, GL[5])
    px(img, 24, 7, GL[0])
    px(img, 21, 8, GL[0])
    px(img, 22, 8, GL[6])
    px(img, 23, 8, GL[4])
    px(img, 24, 8, GL[3])
    px(img, 25, 8, GL[0])
    px(img, 21, 9, GL[0])
    px(img, 22, 9, GL[5])
    px(img, 23, 9, GL[4])
    px(img, 24, 9, GL[2])
    px(img, 25, 9, GL[0])
    px(img, 22, 10, GL[0])
    px(img, 23, 10, GL[3])
    px(img, 24, 10, GL[0])
    px(img, 23, 11, GL[0])

    # Lower falling drop striking the pooled water (y=13..17)
    px(img, 23, 13, GL[0])
    px(img, 22, 14, GL[0])
    px(img, 23, 14, GL[6])
    px(img, 24, 14, GL[0])
    px(img, 22, 15, GL[1])
    px(img, 23, 15, GL[5])
    px(img, 24, 15, GL[1])
    px(img, 22, 16, GL[2])
    px(img, 23, 16, GL[6])
    px(img, 24, 16, GL[2])
    px(img, 23, 17, GL[6])

    # Splash beads bouncing left and right above the helmet mouth
    px(img, 19, 13, GL[0])
    px(img, 18, 14, GL[0])
    px(img, 19, 14, GL[6])
    px(img, 20, 14, GL[0])
    px(img, 19, 15, GL[1])

    px(img, 27, 13, GL[0])
    px(img, 26, 14, GL[0])
    px(img, 27, 14, GL[5])
    px(img, 28, 14, GL[0])
    px(img, 27, 15, GL[1])

    return img


def draw_dwarf_lunch_locker():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ST = C["steel"]
    RD = C["red"]
    YL = C["yellow"]
    W = C["wood"]
    IN = C["ink"]
    AS = C["asphalt"]

    # 1. Ground contact shadow & locker feet (y=45..47)
    hline(img, 4, 27, 46, AS[0])
    hline(img, 9, 22, 46, IN[0])
    hline(img, 9, 22, 47, AS[0])

    # Left iron foot (x=5..9, y=45..47)
    hline(img, 5, 9, 47, ST[0])
    px(img, 5, 46, ST[0])
    hline(img, 6, 7, 46, ST[3])
    px(img, 8, 46, ST[2])
    px(img, 9, 46, ST[0])

    # Right iron foot (x=22..26, y=45..47)
    hline(img, 22, 26, 47, ST[0])
    px(img, 22, 46, ST[0])
    px(img, 23, 46, ST[2])
    hline(img, 24, 25, 46, ST[1])
    px(img, 26, 46, ST[0])

    # 2. Tall Iron Locker Top Plane (x=4..27, y=6..16; 11px tall = ~27% of locker height)
    hline(img, 5, 26, 6, ST[0])
    for y in range(7, 17):
        px(img, 4, y, ST[0])
        px(img, 27, y, ST[0])

    # Top deck fill & subtle gradient from top-left to bottom-right
    rect(img, 5, 7, 26, 14, ST[3])
    rect(img, 5, 7, 16, 11, ST[4])
    hline(img, 5, 25, 7, ST[4])
    vline(img, 5, 7, 14, ST[5])
    vline(img, 26, 7, 14, ST[2])
    rect(img, 18, 11, 25, 14, ST[2])

    # Top corner rivets on locker roof
    px(img, 6, 8, ST[6])
    px(img, 6, 9, ST[2])
    px(img, 25, 8, ST[5])
    px(img, 25, 9, ST[1])
    px(img, 6, 13, ST[6])
    px(img, 6, 14, ST[2])
    px(img, 25, 13, ST[4])
    px(img, 25, 14, ST[1])

    # Cast shadow of lunch pail onto locker top plate (shifted down-right)
    rect(img, 11, 13, 24, 15, ST[1])
    hline(img, 10, 23, 15, ST[2])
    px(img, 24, 14, ST[2])

    # Front overhanging cornice lip of locker top plane (y=15..16)
    hline(img, 5, 13, 15, ST[6])
    hline(img, 14, 21, 15, ST[5])
    hline(img, 22, 26, 15, ST[4])
    hline(img, 5, 12, 16, ST[4])
    hline(img, 13, 20, 16, ST[3])
    hline(img, 21, 26, 16, ST[2])

    # 3. Tall Iron Locker Body Frame (x=5..26, y=17..45)
    for y in range(17, 46):
        px(img, 5, y, ST[0])
        px(img, 26, y, ST[0])
    hline(img, 5, 26, 45, ST[0])

    # Left & right heavy riveted iron stiles flanking the column of square doors
    for y in range(17, 45):
        # Left pillar (x=6..10)
        px(img, 6, y, ST[5] if y < 34 else ST[4])
        px(img, 7, y, ST[4] if y < 32 else ST[3])
        px(img, 8, y, ST[4] if y < 30 else ST[3])
        px(img, 9, y, ST[3] if y < 32 else ST[2])
        px(img, 10, y, ST[2])

        # Right pillar (x=21..25)
        px(img, 21, y, ST[4] if y < 30 else ST[3])
        px(img, 22, y, ST[3] if y < 28 else ST[2])
        px(img, 23, y, ST[3] if y < 26 else ST[2])
        px(img, 24, y, ST[2] if y < 30 else ST[1])
        px(img, 25, y, ST[1])

    # Under-cornice cast shadow across top of front face (y=17)
    hline(img, 6, 25, 17, ST[1])
    hline(img, 11, 20, 17, ST[0])

    # Horizontal iron frame dividers & side seam bands at y=26 and y=36
    for div_y in (26, 36):
        hline(img, 6, 10, div_y, ST[2])
        hline(img, 6, 9, div_y + 1, ST[5])
        hline(img, 11, 20, div_y, ST[4])
        hline(img, 17, 20, div_y, ST[3])
        hline(img, 21, 25, div_y, ST[1])
        hline(img, 21, 24, div_y + 1, ST[3])

    # Dwarven structural rivets on left and right iron pillars
    for ry in (21, 31, 41):
        px(img, 8, ry, ST[6])
        px(img, 8, ry + 1, ST[2])
        px(img, 23, ry, ST[5])
        px(img, 23, ry + 1, ST[1])

    # Bottom iron sill bevel at y=44..45
    hline(img, 6, 10, 44, ST[2])
    hline(img, 21, 25, 44, ST[1])

    # 4. Three Small Square Doors Stacked in a Column (each 8x7 slab inside 10x9 seam)
    door_tops = [18, 28, 38]
    for dy0 in door_tops:
        # 1px recessed dark door seam on all 4 sides
        hline(img, 11, 20, dy0 - 1, ST[0])
        hline(img, 11, 20, dy0 + 7, ST[0])
        vline(img, 11, dy0 - 1, dy0 + 7, ST[0])
        vline(img, 20, dy0 - 1, dy0 + 7, ST[0])

        # Square steel door plate (x=12..19 = 8px wide, y=dy0..dy0+6 = 7px tall)
        rect(img, 12, dy0, 19, dy0 + 6, ST[3])
        rect(img, 12, dy0, 16, dy0 + 3, ST[4])
        # Top and left lit bevel edges
        hline(img, 12, 17, dy0, ST[5])
        px(img, 18, dy0, ST[4])
        vline(img, 12, dy0, dy0 + 5, ST[5])
        px(img, 12, dy0, ST[6])
        # Right and bottom shaded bevel edges
        vline(img, 19, dy0 + 1, dy0 + 6, ST[2])
        hline(img, 12, 15, dy0 + 6, ST[2])
        hline(img, 16, 19, dy0 + 6, ST[1])

        # Left-edge hinge knuckles (x=11, breaking seam cleanly)
        px(img, 11, dy0 + 1, ST[5])
        px(img, 11, dy0 + 5, ST[4])

        # Right-side horizontal slot latch (x=15..18, dy0+3) + sliding brass latch tab
        hline(img, 15, 18, dy0 + 2, ST[2])
        hline(img, 15, 18, dy0 + 3, ST[0])  # Horizontal latch slot
        hline(img, 15, 18, dy0 + 4, ST[5])  # Lit lower slot catch lip
        px(img, 18, dy0 + 4, ST[4])
        # Sliding latch pin/tab inside slot
        px(img, 16, dy0 + 2, YL[5])
        px(img, 16, dy0 + 3, YL[3])
        px(img, 16, dy0 + 4, YL[1])

    # 5. Dwarf Lunch Pail Sitting on Top of Locker (x=9..22, y=1..14)
    # 5a. Red lunch pail 3/4 domed lid (top plane: y=5..8, 4px tall)
    hline(img, 11, 20, 5, RD[0])
    px(img, 10, 6, RD[0])
    hline(img, 11, 16, 6, RD[5])
    hline(img, 17, 20, 6, RD[4])
    px(img, 21, 6, RD[0])

    px(img, 9, 7, RD[0])
    hline(img, 10, 15, 7, RD[5])
    hline(img, 16, 19, 7, RD[4])
    hline(img, 20, 21, 7, RD[3])
    px(img, 22, 7, RD[0])

    px(img, 9, 8, ST[0])  # Left wire handle lug
    hline(img, 10, 14, 8, RD[5])
    hline(img, 15, 18, 8, RD[4])
    hline(img, 19, 21, 8, RD[3])
    px(img, 22, 8, ST[0])  # Right wire handle lug

    # 5b. Lunch pail front face (y=9..14)
    for y in range(9, 14):
        px(img, 9, y, RD[0])
        px(img, 22, y, RD[0])
    hline(img, 10, 21, 14, RD[0])

    # Lid seam at y=9
    hline(img, 10, 21, 9, RD[1])
    hline(img, 10, 13, 9, RD[2])

    # Pail front shading (y=10..13)
    for y in range(10, 14):
        hline(img, 10, 12, y, RD[4] if y < 13 else RD[3])
        hline(img, 13, 17, y, RD[3] if y < 13 else RD[2])
        hline(img, 18, 20, y, RD[2])
        px(img, 21, y, RD[1])
    px(img, 10, 10, RD[5])
    px(img, 10, 11, RD[5])

    # Single center brass latch clasp on lunch pail front (x=15..16, y=8..11)
    hline(img, 15, 16, 8, YL[2])
    px(img, 15, 9, YL[5])
    px(img, 16, 9, YL[4])
    px(img, 15, 10, YL[4])
    px(img, 16, 10, YL[3])
    hline(img, 15, 16, 11, YL[0])

    # 5c. Arched wire bail handle & wooden top grip (y=1..7, leaving air gap at y=4)
    # Side wire bails
    px(img, 9, 7, ST[4])
    px(img, 22, 7, ST[3])
    vline(img, 10, 4, 6, ST[0])
    vline(img, 11, 3, 5, ST[5])
    px(img, 11, 6, ST[0])
    vline(img, 21, 4, 6, ST[0])
    vline(img, 20, 3, 5, ST[3])
    px(img, 20, 6, ST[0])
    px(img, 12, 3, ST[0])
    px(img, 19, 3, ST[0])

    # Wooden carry grip at top center (x=13..18, y=1..3; y=4 stays transparent)
    hline(img, 13, 18, 1, W[0])
    px(img, 12, 2, ST[0])
    hline(img, 13, 15, 2, W[6])
    hline(img, 16, 18, 2, W[4])
    px(img, 19, 2, ST[0])
    hline(img, 13, 18, 3, W[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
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
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-drip-helmet-rack", (32, 32), draw_helmet_rack()),
        ("fa-dwarf-lunch-locker", (32, 48), draw_dwarf_lunch_locker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()