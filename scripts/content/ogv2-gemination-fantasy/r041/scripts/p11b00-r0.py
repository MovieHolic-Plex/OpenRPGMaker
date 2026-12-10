import os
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    draw = ImageDraw.Draw(img)
    draw.line([(x1, y), (x2, y)], fill=color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_kettlebottom_anvil():
    """32x32 classic blacksmith anvil on a wooden oak stump in 3/4 top-down perspective."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    INK = PAL["ink"]
    ASPHALT = PAL["asphalt"]
    STEEL = PAL["steel"]
    WOOD = PAL["wood"]
    CEDAR = PAL["cedar"]

    # 1. Ground contact shadow (opaque dark ramp shades)
    hline(img, 9, 25, 30, ASPHALT[0])
    hline(img, 7, 27, 29, INK[0])
    px(img, 6, 29, ASPHALT[1])
    px(img, 28, 29, ASPHALT[1])
    hline(img, 27, 28, 28, INK[0])
    px(img, 29, 28, ASPHALT[1])

    # 2. Wooden stump / hewn oak block - 3/4 top end-grain plane (y=15..20)
    hline(img, 8, 25, 15, WOOD[0])
    px(img, 7, 16, WOOD[0])
    hline(img, 8, 16, 16, CEDAR[5])
    hline(img, 17, 25, 16, CEDAR[4])
    px(img, 26, 16, WOOD[0])

    for yy in (17, 18, 19):
        px(img, 6, yy, WOOD[0])
        hline(img, 7, 15, yy, CEDAR[5])
        hline(img, 16, 25, yy, CEDAR[4])
        px(img, 26, yy, WOOD[0])

    # End-grain oak ring highlights and cast shadow from anvil feet
    px(img, 7, 17, CEDAR[6])
    px(img, 8, 17, CEDAR[6])
    px(img, 7, 18, CEDAR[6])
    px(img, 8, 19, CEDAR[4])
    px(img, 9, 19, CEDAR[4])
    px(img, 24, 17, CEDAR[3])
    px(img, 25, 17, CEDAR[3])

    # Cast shadow under the anvil arch and to the bottom-right of feet
    hline(img, 14, 19, 18, WOOD[3])
    hline(img, 14, 19, 19, CEDAR[2])
    hline(img, 24, 25, 18, CEDAR[2])
    hline(img, 24, 25, 19, CEDAR[2])

    # Front rim highlight of oak top surface (y=20)
    px(img, 6, 20, WOOD[0])
    hline(img, 7, 14, 20, CEDAR[6])
    hline(img, 15, 20, 20, CEDAR[5])
    hline(img, 21, 25, 20, CEDAR[3])
    px(img, 26, 20, WOOD[0])

    # 3. Front face of the wooden stump / oak block (y=21..28)
    for yy in range(21, 28):
        xl, xr = (6, 26) if yy < 27 else (5, 27)
        if yy == 27:
            px(img, 6, yy, WOOD[4])
            px(img, 26, yy, WOOD[1])
        px(img, 7, yy, WOOD[6] if yy in (21, 22) else WOOD[5])
        px(img, 8, yy, WOOD[5])
        px(img, 9, yy, WOOD[4])
        px(img, 10, yy, WOOD[5] if yy < 26 else WOOD[4])
        px(img, 11, yy, WOOD[5] if yy < 26 else WOOD[4])
        px(img, 12, yy, WOOD[4] if yy < 25 else WOOD[3])
        px(img, 13, yy, WOOD[3])
        px(img, 14, yy, WOOD[4])
        px(img, 15, yy, WOOD[4])
        # Deep vertical seasoning crack in the stump
        px(img, 16, yy, WOOD[1] if yy < 27 else WOOD[2])
        px(img, 17, yy, WOOD[5] if yy < 26 else WOOD[4])
        px(img, 18, yy, WOOD[3])
        px(img, 19, yy, WOOD[3])
        px(img, 20, yy, WOOD[3] if yy < 24 else WOOD[2])
        px(img, 21, yy, WOOD[2])
        px(img, 22, yy, WOOD[3] if yy < 23 else WOOD[2])
        px(img, 23, yy, WOOD[3] if yy < 23 else WOOD[2])
        px(img, 24, yy, WOOD[2] if yy < 23 else WOOD[1])
        px(img, 25, yy, WOOD[1])
        px(img, xl, yy, WOOD[0])
        px(img, xr, yy, WOOD[0])

    # Bottom stump root contour (y=28..29)
    hline(img, 5, 27, 28, WOOD[0])
    hline(img, 7, 10, 28, WOOD[4])
    hline(img, 7, 10, 29, WOOD[0])
    hline(img, 14, 19, 28, WOOD[3])
    hline(img, 14, 19, 29, WOOD[0])

    # Forged iron binding band across stump (y=24) + 1px shadow beneath (y=25)
    px(img, 6, 24, STEEL[0])
    hline(img, 7, 10, 24, STEEL[4])
    px(img, 11, 24, STEEL[6])
    hline(img, 12, 17, 24, STEEL[3])
    hline(img, 18, 20, 24, STEEL[2])
    px(img, 21, 24, STEEL[4])
    hline(img, 22, 25, 24, STEEL[1])
    px(img, 26, 24, STEEL[0])

    hline(img, 7, 12, 25, WOOD[3])
    hline(img, 13, 19, 25, WOOD[2])
    hline(img, 20, 25, 25, WOOD[1])
    px(img, 16, 25, WOOD[0])

    # 4. Classic Blacksmith Anvil (y=4..19)
    # Wide splayed twin feet resting on oak top plane (y=16..19)
    hline(img, 8, 14, 19, STEEL[0])
    hline(img, 19, 25, 19, STEEL[0])

    px(img, 8, 18, STEEL[0])
    hline(img, 9, 11, 18, STEEL[3])
    hline(img, 12, 13, 18, STEEL[2])
    px(img, 14, 18, STEEL[0])

    px(img, 19, 18, STEEL[0])
    hline(img, 20, 21, 18, STEEL[2])
    hline(img, 22, 24, 18, STEEL[1])
    px(img, 25, 18, STEEL[0])

    px(img, 8, 17, STEEL[0])
    hline(img, 9, 11, 17, STEEL[4])
    hline(img, 12, 14, 17, STEEL[3])
    hline(img, 15, 18, 17, STEEL[0])
    hline(img, 19, 21, 17, STEEL[3])
    hline(img, 22, 23, 17, STEEL[2])
    px(img, 24, 17, STEEL[1])
    px(img, 25, 17, STEEL[0])

    px(img, 9, 16, STEEL[0])
    px(img, 10, 16, STEEL[0])
    hline(img, 11, 13, 16, STEEL[5])
    hline(img, 14, 15, 16, STEEL[4])
    hline(img, 16, 18, 16, STEEL[2])
    hline(img, 19, 21, 16, STEEL[3])
    px(img, 22, 16, STEEL[2])
    px(img, 23, 16, STEEL[1])
    px(img, 24, 16, STEEL[0])

    # Flare and narrow waist (y=12..15)
    px(img, 11, 15, STEEL[0])
    hline(img, 12, 14, 15, STEEL[5])
    hline(img, 15, 17, 15, STEEL[3])
    hline(img, 18, 20, 15, STEEL[2])
    px(img, 21, 15, STEEL[1])
    px(img, 22, 15, STEEL[0])

    px(img, 12, 14, STEEL[0])
    hline(img, 13, 14, 14, STEEL[4])
    hline(img, 15, 17, 14, STEEL[3])
    hline(img, 18, 19, 14, STEEL[2])
    px(img, 20, 14, STEEL[1])
    px(img, 21, 14, STEEL[0])

    px(img, 12, 13, STEEL[0])
    hline(img, 13, 14, 13, STEEL[3])
    hline(img, 15, 17, 13, STEEL[2])
    hline(img, 18, 20, 13, STEEL[1])
    px(img, 21, 13, STEEL[0])

    hline(img, 10, 11, 12, STEEL[0])
    hline(img, 12, 14, 12, STEEL[3])
    hline(img, 15, 18, 12, STEEL[2])
    hline(img, 19, 21, 12, STEEL[1])
    hline(img, 22, 24, 12, STEEL[0])

    # Upper anvil face side & overhanging right heel (y=10..11)
    px(img, 9, 11, STEEL[0])
    hline(img, 10, 12, 11, STEEL[3])
    hline(img, 13, 18, 11, STEEL[2])
    hline(img, 19, 23, 11, STEEL[1])
    hline(img, 24, 28, 11, STEEL[0])

    hline(img, 9, 10, 10, STEEL[2])
    hline(img, 11, 16, 10, STEEL[3])
    hline(img, 17, 22, 10, STEEL[2])
    hline(img, 23, 27, 10, STEEL[1])
    px(img, 28, 10, STEEL[0])

    # Long pointed conical horn sticking out on the left (x=1..8)
    px(img, 1, 8, STEEL[0])

    px(img, 2, 7, STEEL[0])
    px(img, 2, 8, STEEL[5])
    px(img, 2, 9, STEEL[0])

    px(img, 3, 7, STEEL[0])
    px(img, 3, 8, STEEL[6])
    px(img, 3, 9, STEEL[2])
    px(img, 3, 10, STEEL[0])

    px(img, 4, 6, STEEL[0])
    px(img, 4, 7, STEEL[5])
    px(img, 4, 8, STEEL[6])
    px(img, 4, 9, STEEL[2])
    px(img, 4, 10, STEEL[0])

    px(img, 5, 6, STEEL[0])
    px(img, 5, 7, STEEL[6])
    px(img, 5, 8, STEEL[4])
    px(img, 5, 9, STEEL[2])
    px(img, 5, 10, STEEL[0])

    px(img, 6, 6, STEEL[0])
    px(img, 6, 7, STEEL[6])
    px(img, 6, 8, STEEL[4])
    px(img, 6, 9, STEEL[2])
    px(img, 6, 10, STEEL[1])
    px(img, 6, 11, STEEL[0])

    px(img, 7, 5, STEEL[0])
    px(img, 7, 6, STEEL[5])
    px(img, 7, 7, STEEL[6])
    px(img, 7, 8, STEEL[4])
    px(img, 7, 9, STEEL[3])
    px(img, 7, 10, STEEL[1])
    px(img, 7, 11, STEEL[0])

    px(img, 8, 5, STEEL[0])
    px(img, 8, 6, STEEL[5])
    px(img, 8, 7, STEEL[5])
    px(img, 8, 8, STEEL[4])
    px(img, 8, 9, STEEL[3])
    px(img, 8, 10, STEEL[2])
    px(img, 8, 11, STEEL[0])

    # Stepped cutting table (x=9..10, y=5..9)
    hline(img, 9, 10, 5, STEEL[0])
    px(img, 9, 6, STEEL[5])
    px(img, 10, 6, STEEL[4])
    hline(img, 9, 10, 7, STEEL[4])
    hline(img, 9, 10, 8, STEEL[4])
    hline(img, 9, 10, 9, STEEL[5])

    # Flat polished steel top plane (x=11..28, y=4..9)
    hline(img, 11, 28, 4, STEEL[0])
    for yy in range(5, 9):
        px(img, 11, yy, STEEL[6] if yy == 5 else STEEL[5])
        hline(img, 12, 21, yy, STEEL[5])
        hline(img, 22, 27, yy, STEEL[4])
        px(img, 28, yy, STEEL[0])

    # Specular top-left sheen on flat steel top
    hline(img, 12, 18, 5, STEEL[6])
    hline(img, 12, 16, 6, STEEL[6])
    hline(img, 12, 14, 7, STEEL[6])

    # Hardie hole (2x2 square) and pritchel hole (1x1) on heel
    px(img, 23, 6, STEEL[0])
    px(img, 24, 6, STEEL[0])
    px(img, 23, 7, STEEL[0])
    px(img, 24, 7, STEEL[1])
    px(img, 23, 8, STEEL[5])
    px(img, 24, 8, STEEL[6])
    px(img, 25, 7, STEEL[5])

    px(img, 26, 6, STEEL[0])
    px(img, 26, 7, STEEL[5])

    # Front steel bevel (y=9) with deep forged hammer dents across front edge
    hline(img, 11, 21, 9, STEEL[6])
    hline(img, 22, 27, 9, STEEL[5])
    px(img, 28, 9, STEEL[0])

    # Hammer dent 1 (x=14..15)
    px(img, 15, 8, STEEL[3])
    px(img, 14, 9, STEEL[2])
    px(img, 15, 9, STEEL[1])
    px(img, 14, 10, STEEL[1])
    px(img, 15, 10, STEEL[4])

    # Hammer dent 2 (x=18)
    px(img, 18, 9, STEEL[1])
    px(img, 18, 10, STEEL[4])

    # Hammer dent 3 (x=20..21)
    px(img, 21, 8, STEEL[3])
    px(img, 20, 9, STEEL[2])
    px(img, 21, 9, STEEL[1])
    px(img, 20, 10, STEEL[1])
    px(img, 21, 10, STEEL[4])

    return img


def draw_copper_helmet_scuttle():
    """32x32 hammered copper helmet coal scuttle with top carry handle and black coal lumps."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    INK = PAL["ink"]
    ASPHALT = PAL["asphalt"]
    STEEL = PAL["steel"]
    ORANGE = PAL["orange"]
    AKA = PAL["aka"]
    KURO = PAL["kuro"]

    # 1. Ground contact shadow under pedestal base
    hline(img, 11, 20, 30, ASPHALT[0])
    hline(img, 9, 22, 29, INK[0])
    px(img, 8, 29, ASPHALT[1])
    px(img, 23, 29, ASPHALT[1])
    hline(img, 22, 23, 28, INK[0])

    # 2. Flared copper pedestal foot (y=24..28)
    px(img, 10, 24, AKA[0])
    hline(img, 11, 13, 24, ORANGE[2])
    hline(img, 14, 16, 24, ORANGE[1])
    hline(img, 17, 18, 24, ORANGE[0])
    px(img, 19, 24, AKA[0])

    px(img, 8, 25, AKA[0])
    hline(img, 9, 12, 25, ORANGE[4])
    hline(img, 13, 15, 25, ORANGE[3])
    hline(img, 16, 18, 25, ORANGE[2])
    hline(img, 19, 20, 25, ORANGE[1])
    px(img, 21, 25, AKA[0])

    px(img, 7, 26, AKA[0])
    px(img, 8, 26, ORANGE[4])
    hline(img, 9, 11, 26, ORANGE[5])
    hline(img, 12, 14, 26, ORANGE[4])
    hline(img, 15, 17, 26, ORANGE[3])
    hline(img, 18, 19, 26, ORANGE[2])
    hline(img, 20, 21, 26, ORANGE[1])
    px(img, 22, 26, AKA[0])

    px(img, 7, 27, AKA[0])
    px(img, 8, 27, AKA[0])
    hline(img, 9, 11, 27, ORANGE[3])
    hline(img, 12, 15, 27, ORANGE[2])
    hline(img, 16, 18, 27, ORANGE[1])
    hline(img, 19, 20, 27, ORANGE[0])
    hline(img, 21, 22, 27, AKA[0])

    hline(img, 9, 20, 28, AKA[0])

    # 3. Rear copper grab/pouring loop handle on back-left (x=2..6, y=13..19)
    hline(img, 3, 5, 13, AKA[0])
    px(img, 2, 14, AKA[0])
    hline(img, 3, 4, 14, ORANGE[4])
    px(img, 5, 14, AKA[0])
    for yy, col in ((15, ORANGE[5]), (16, ORANGE[4]), (17, ORANGE[3])):
        px(img, 2, yy, AKA[0])
        px(img, 3, yy, col)
        px(img, 4, yy, AKA[0])
    px(img, 2, 18, AKA[0])
    hline(img, 3, 4, 18, ORANGE[2])
    px(img, 5, 18, ORANGE[1])
    hline(img, 3, 6, 19, AKA[0])

    # 4. Tilted hammered copper helmet body & wide open front-right scoop (y=8..23)
    hline(img, 10, 17, 8, AKA[0])

    hline(img, 8, 9, 9, AKA[0])
    hline(img, 10, 16, 9, ORANGE[4])
    hline(img, 17, 19, 9, ORANGE[3])
    hline(img, 20, 21, 9, AKA[0])

    px(img, 7, 10, AKA[0])
    hline(img, 8, 14, 10, ORANGE[5])
    hline(img, 15, 21, 10, ORANGE[4])
    hline(img, 22, 23, 10, ORANGE[3])
    px(img, 24, 10, AKA[0])

    px(img, 6, 11, AKA[0])
    hline(img, 7, 12, 11, ORANGE[5])
    hline(img, 13, 15, 11, ORANGE[4])
    hline(img, 23, 25, 11, ORANGE[3])
    px(img, 26, 11, AKA[0])

    px(img, 6, 12, AKA[0])
    hline(img, 7, 13, 12, ORANGE[4])
    px(img, 26, 12, ORANGE[3])
    px(img, 27, 12, AKA[0])

    px(img, 6, 13, AKA[0])
    hline(img, 7, 11, 13, ORANGE[4])
    px(img, 12, 13, ORANGE[5])
    px(img, 27, 13, ORANGE[3])
    px(img, 28, 13, AKA[0])

    px(img, 6, 14, AKA[0])
    hline(img, 7, 11, 14, ORANGE[4])
    px(img, 12, 14, ORANGE[5])
    px(img, 28, 14, ORANGE[3])
    px(img, 29, 14, AKA[0])

    for yy in (15, 16):
        px(img, 6, yy, AKA[0])
        hline(img, 7, 11, yy, ORANGE[3])
        px(img, 12, yy, ORANGE[4])
        px(img, 28, yy, ORANGE[4])
        px(img, 29, yy, AKA[0])

    px(img, 6, 17, AKA[0])
    hline(img, 7, 12, 17, ORANGE[3])
    px(img, 13, 17, ORANGE[4])
    px(img, 27, 17, ORANGE[4])
    px(img, 28, 17, AKA[0])

    px(img, 6, 18, AKA[0])
    hline(img, 7, 13, 18, ORANGE[3])
    px(img, 14, 18, ORANGE[4])
    hline(img, 26, 27, 18, ORANGE[4])
    px(img, 28, 18, AKA[0])

    px(img, 6, 19, AKA[0])
    hline(img, 7, 11, 19, ORANGE[2])
    hline(img, 12, 14, 19, ORANGE[3])
    hline(img, 15, 17, 19, ORANGE[4])
    hline(img, 25, 26, 19, ORANGE[4])
    px(img, 27, 19, AKA[0])

    # Gleaming rolled low front scoop lip (y=20)
    px(img, 7, 20, AKA[0])
    hline(img, 8, 12, 20, ORANGE[2])
    hline(img, 13, 16, 20, ORANGE[3])
    hline(img, 17, 24, 20, ORANGE[5])
    px(img, 25, 20, ORANGE[3])
    px(img, 26, 20, AKA[0])

    # Lower copper belly & shaded scoop chin (y=21..23)
    px(img, 7, 21, AKA[0])
    hline(img, 8, 16, 21, ORANGE[2])
    hline(img, 17, 21, 21, ORANGE[1])
    hline(img, 22, 24, 21, ORANGE[0])
    px(img, 25, 21, AKA[0])

    px(img, 8, 22, AKA[0])
    hline(img, 9, 12, 22, ORANGE[2])
    hline(img, 13, 17, 22, ORANGE[1])
    hline(img, 18, 21, 22, ORANGE[0])
    px(img, 22, 22, ORANGE[1])
    px(img, 23, 22, AKA[0])

    px(img, 9, 23, AKA[0])
    hline(img, 10, 13, 23, ORANGE[2])
    hline(img, 14, 17, 23, ORANGE[1])
    hline(img, 18, 20, 23, ORANGE[0])
    px(img, 21, 23, AKA[0])

    # Hammered copper planishing dimples across dome & belly
    hammer_facets = [
        (9, 11, ORANGE[3]), (10, 12, AKA[7]),
        (8, 13, ORANGE[3]), (9, 14, ORANGE[5]),
        (7, 16, ORANGE[2]), (8, 17, ORANGE[4]),
        (9, 18, ORANGE[2]), (10, 19, ORANGE[3]),
        (12, 18, ORANGE[2]), (13, 19, ORANGE[4]),
        (11, 21, ORANGE[1]), (12, 22, ORANGE[2]),
        (14, 21, ORANGE[1]), (15, 21, ORANGE[3]),
    ]
    for fx, fy, fc in hammer_facets:
        px(img, fx, fy, fc)

    # 5. Wide open scoop filled with faceted black coal lumps (no bars, no pale logs)
    mouth_spans = {
        11: (16, 22),
        12: (14, 25),
        13: (13, 26),
        14: (13, 27),
        15: (13, 27),
        16: (13, 27),
        17: (14, 26),
        18: (15, 25),
        19: (18, 24),
    }
    for yy, (x1, x2) in mouth_spans.items():
        hline(img, x1, x2, yy, KURO[0])

    coal_pixels = [
        # Lump A (upper-left inside hood)
        (14, 12, KURO[3]), (15, 12, KURO[4]), (16, 12, KURO[2]),
        (14, 13, KURO[3]), (15, 13, KURO[2]), (16, 13, KURO[1]),
        (14, 14, KURO[1]), (15, 14, KURO[1]),
        # Lump B (top center mounding coal chunk)
        (18, 11, KURO[3]), (19, 11, KURO[4]), (20, 11, KURO[2]),
        (18, 12, KURO[4]), (19, 12, KURO[3]), (20, 12, KURO[2]), (21, 12, KURO[1]),
        (18, 13, KURO[2]), (19, 13, KURO[1]), (20, 13, KURO[1]),
        # Lump C (upper-right coal chunk)
        (23, 12, KURO[4]), (24, 12, KURO[3]),
        (22, 13, KURO[3]), (23, 13, KURO[3]), (24, 13, KURO[2]), (25, 13, KURO[1]),
        (23, 14, KURO[2]), (24, 14, KURO[1]), (25, 14, KURO[1]),
        # Lump D (mid-left coal chunk)
        (13, 15, KURO[2]), (14, 15, KURO[4]), (15, 15, KURO[3]),
        (13, 16, KURO[2]), (14, 16, KURO[3]), (15, 16, KURO[2]), (16, 16, KURO[1]),
        (14, 17, KURO[1]), (15, 17, KURO[1]),
        # Lump E (large center anthracite chunk with sharp glassy facet glint)
        (18, 14, KURO[4]), (19, 14, KURO[3]), (20, 14, KURO[2]),
        (17, 15, KURO[3]), (18, 15, KURO[5]), (19, 15, KURO[4]), (20, 15, KURO[2]), (21, 15, KURO[1]),
        (17, 16, KURO[2]), (18, 16, KURO[3]), (19, 16, KURO[2]), (20, 16, KURO[1]), (21, 16, KURO[1]),
        (18, 17, KURO[1]), (19, 17, KURO[1]),
        # Lump F (mid-right coal chunk)
        (23, 15, KURO[4]), (24, 15, KURO[4]), (25, 15, KURO[3]), (26, 15, KURO[2]),
        (23, 16, KURO[3]), (24, 16, KURO[2]), (25, 16, KURO[2]), (26, 16, KURO[1]), (27, 16, KURO[1]),
        (24, 17, KURO[1]), (25, 17, KURO[1]),
        # Lump G (front-left lump)
        (15, 18, KURO[3]), (16, 18, KURO[2]), (17, 18, KURO[1]),
        # Lump H (front-center lump resting behind low copper lip)
        (19, 18, KURO[4]), (20, 18, KURO[3]), (21, 18, KURO[2]),
        (18, 19, KURO[2]), (19, 19, KURO[3]), (20, 19, KURO[2]), (21, 19, KURO[1]), (22, 19, KURO[1]),
        # Lump I (front-right lump near pouring lip)
        (23, 18, KURO[3]), (24, 18, KURO[2]), (25, 18, KURO[1]),
        (23, 19, KURO[2]), (24, 19, KURO[1]),
    ]
    for cx, cy, cc in coal_pixels:
        px(img, cx, cy, cc)

    # 6. Arched copper carry handle on top (y=2..16) with clear open loop window
    # Near-side pivot lug & rivet
    hline(img, 9, 11, 16, AKA[0])
    px(img, 9, 15, AKA[0])
    px(img, 10, 15, STEEL[6])
    px(img, 11, 15, AKA[0])
    px(img, 9, 14, AKA[0])
    px(img, 10, 14, ORANGE[4])
    px(img, 11, 14, AKA[0])

    # Near rising handle arm
    for yy in (13, 12, 11, 10, 9):
        px(img, 9, yy, AKA[0])
        px(img, 10, yy, ORANGE[4] if yy == 13 else ORANGE[5])
        px(img, 11, yy, AKA[0])

    for yy in (8, 7):
        px(img, 10, yy, AKA[0])
        px(img, 11, yy, ORANGE[5])
        px(img, 12, yy, AKA[0])

    px(img, 11, 6, AKA[0])
    px(img, 12, 6, ORANGE[5])
    px(img, 13, 6, AKA[0])

    px(img, 11, 5, AKA[0])
    px(img, 12, 5, ORANGE[5])
    px(img, 13, 5, ORANGE[4])
    px(img, 14, 5, AKA[0])

    # Top carry grip (y=2..4)
    hline(img, 14, 19, 2, AKA[0])
    px(img, 13, 3, AKA[0])
    hline(img, 14, 17, 3, AKA[7])
    hline(img, 18, 19, 3, ORANGE[4])
    px(img, 20, 3, AKA[0])

    px(img, 12, 4, AKA[0])
    px(img, 13, 4, ORANGE[5])
    hline(img, 14, 19, 4, AKA[0])
    px(img, 20, 4, ORANGE[3])
    px(img, 21, 4, AKA[0])

    # Far descending handle arm & rivet lug
    px(img, 20, 5, AKA[0])
    px(img, 21, 5, ORANGE[3])
    px(img, 22, 5, AKA[0])

    px(img, 21, 6, AKA[0])
    px(img, 22, 6, ORANGE[3])
    px(img, 23, 6, AKA[0])

    for yy in (7, 8):
        px(img, 21, yy, AKA[0])
        px(img, 22, yy, ORANGE[2])
        px(img, 23, yy, AKA[0])

    px(img, 21, 9, AKA[0])
    px(img, 22, 9, STEEL[5])
    px(img, 23, 9, AKA[0])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-kettlebottom-anvil": draw_kettlebottom_anvil(),
        "fa-copper-helmet-scuttle": draw_copper_helmet_scuttle(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()