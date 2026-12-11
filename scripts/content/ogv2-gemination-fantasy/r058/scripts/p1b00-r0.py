import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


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


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    data = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = data[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette")


def draw_bread_stamp_stool():
    """32x32: Heavy square oak stool with flat iron seat, four block feet, and broad copper bread stamp in front slot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    DW = PAL["darkwood"]
    ST = PAL["steel"]
    CU = PAL["orange"]
    SH1 = PAL["asphalt"][0]
    SH2 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under the four block feet and arch
    hline(img, 9, 22, 26, SH1)
    hline(img, 5, 26, 27, SH2)
    hline(img, 10, 21, 27, SH1)
    hline(img, 4, 11, 28, SH1)
    hline(img, 12, 19, 28, SH2)
    hline(img, 20, 27, 28, SH1)
    hline(img, 5, 10, 29, SH2)
    hline(img, 21, 26, 29, SH2)

    # 2. Rear two oak block feet peeking beneath the heavy apron (3/4 depth cue)
    rect(img, 11, 23, 14, 26, W[0])
    rect(img, 11, 23, 13, 25, W[1])
    vline(img, 11, 24, 25, W[2])

    rect(img, 17, 23, 20, 26, W[0])
    rect(img, 18, 23, 20, 25, W[1])
    px(img, 18, 24, W[2])

    # 3. Front two heavy oak block feet
    # Front-left block foot
    rect(img, 5, 23, 10, 28, W[0])
    vline(img, 6, 24, 26, W[5])
    vline(img, 7, 24, 26, W[4])
    vline(img, 8, 24, 26, W[3])
    vline(img, 9, 24, 27, W[2])
    px(img, 6, 27, W[3])
    px(img, 7, 27, W[3])
    px(img, 8, 27, W[2])

    # Front-right block foot
    rect(img, 21, 23, 26, 28, W[0])
    vline(img, 22, 24, 26, W[4])
    vline(img, 23, 24, 26, W[3])
    vline(img, 24, 24, 26, W[2])
    vline(img, 25, 24, 27, W[1])
    px(img, 22, 27, W[2])
    px(img, 23, 27, W[2])
    px(img, 24, 27, W[1])

    # 4. Heavy square oak body / front apron
    rect(img, 5, 15, 26, 23, W[0])
    # Shadow directly beneath overhanging iron seat
    hline(img, 6, 10, 15, W[2])
    hline(img, 11, 25, 15, W[1])
    # Upper oak rail with grain highlights
    hline(img, 6, 11, 16, W[5])
    hline(img, 7, 9, 16, W[6])
    hline(img, 12, 18, 16, W[4])
    px(img, 14, 16, W[3])
    hline(img, 19, 23, 16, W[3])
    hline(img, 24, 25, 16, W[2])
    # Left & right vertical oak stiles
    vline(img, 6, 16, 22, W[5])
    px(img, 6, 18, W[6])
    vline(img, 25, 16, 22, W[2])
    vline(img, 24, 16, 22, W[3])
    # Lower oak sill below slot
    hline(img, 6, 15, 22, W[5])
    hline(img, 16, 21, 22, W[4])
    hline(img, 22, 24, 22, W[3])

    # 5. Deep horizontal slot across the front of the oak body
    rect(img, 7, 17, 24, 21, DW[0])
    vline(img, 7, 18, 21, W[1])
    vline(img, 24, 18, 21, DW[1])
    px(img, 8, 21, DW[2])
    px(img, 23, 21, DW[1])

    # 6. Broad copper bread stamp docked in the deep front slot
    rect(img, 9, 18, 22, 22, CU[0])
    # Protruding top copper lip emerging from slot
    hline(img, 10, 13, 18, CU[5])
    hline(img, 14, 18, 18, CU[4])
    hline(img, 19, 21, 18, CU[3])
    # Broad copper stamp die face with embossed dwarven bread-mark grooves
    rect(img, 10, 19, 15, 21, CU[3])
    rect(img, 16, 19, 19, 21, CU[2])
    rect(img, 20, 19, 21, 21, CU[1])
    # Left embossed die marks
    px(img, 10, 19, CU[4])
    vline(img, 11, 19, 21, CU[0])
    vline(img, 12, 19, 20, CU[4])
    px(img, 13, 20, CU[1])
    # Right embossed die marks
    px(img, 18, 20, CU[1])
    vline(img, 19, 19, 20, CU[3])
    vline(img, 20, 19, 21, CU[0])
    px(img, 21, 19, CU[2])
    # Stout central copper pull-knob projecting forward from the stamp
    rect(img, 14, 18, 17, 22, CU[0])
    px(img, 14, 18, CU[5])
    px(img, 15, 18, CU[5])
    px(img, 16, 18, CU[4])
    px(img, 14, 19, CU[5])
    px(img, 15, 19, CU[4])
    px(img, 16, 19, CU[3])
    px(img, 14, 20, CU[4])
    px(img, 15, 20, CU[3])
    px(img, 16, 20, CU[2])
    hline(img, 14, 16, 21, CU[1])

    # 7. Flat forged iron seat (top plane ~40% of height + front thickness)
    hline(img, 5, 26, 4, ST[0])
    vline(img, 4, 5, 13, ST[0])
    vline(img, 27, 5, 13, ST[0])
    hline(img, 5, 26, 14, ST[0])

    # Top plane fill with top-left lighting gradient
    for y in range(5, 12):
        for x in range(5, 27):
            s = x + y
            if s <= 19:
                c = ST[4]
            elif s >= 31:
                c = ST[2]
            else:
                c = ST[3]
            px(img, x, y, c)

    # Top & left forged bevel highlights
    hline(img, 5, 16, 5, ST[5])
    hline(img, 6, 11, 5, ST[6])
    hline(img, 17, 25, 5, ST[4])
    vline(img, 5, 5, 9, ST[5])
    vline(img, 5, 6, 7, ST[6])
    vline(img, 5, 10, 11, ST[4])
    vline(img, 26, 6, 11, ST[2])

    # Subtle brushed iron streaks
    hline(img, 11, 15, 8, ST[4])
    hline(img, 16, 21, 9, ST[2])
    hline(img, 12, 16, 10, ST[3])

    # Four recessed corner iron rivets
    for rx, ry, hi in ((7, 7, ST[5]), (23, 7, ST[4]), (7, 10, ST[5]), (23, 10, ST[4])):
        px(img, rx, ry, ST[1])
        px(img, rx + 1, ry, hi)

    # Front edge bevel & heavy slab thickness
    hline(img, 5, 14, 12, ST[5])
    hline(img, 6, 10, 12, ST[6])
    hline(img, 15, 22, 12, ST[4])
    hline(img, 23, 26, 12, ST[3])
    hline(img, 5, 12, 13, ST[3])
    hline(img, 13, 20, 13, ST[2])
    hline(img, 21, 26, 13, ST[1])

    return img


def draw_ore_scoop_rocker():
    """32x32: Deep iron ore scoop bucket seat on two oak rockers, tall squared back handle, low open front lip."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    ST = PAL["steel"]
    SH1 = PAL["asphalt"][0]
    SH2 = PAL["pavement"][0]

    # 1. Ground contact shadow beneath the two curved oak rockers
    rect(img, 9, 27, 22, 28, SH2)
    rect(img, 5, 28, 10, 30, SH2)
    rect(img, 6, 28, 9, 29, SH1)
    rect(img, 21, 28, 26, 30, SH2)
    rect(img, 22, 28, 25, 29, SH1)

    # 2. Two oak rockers (rear upturned tails, cross-stretcher, front curved runners)
    # Left rear rocker tail
    rect(img, 3, 18, 5, 21, W[0])
    px(img, 4, 18, W[5])
    px(img, 4, 19, W[4])
    px(img, 4, 20, W[3])
    # Right rear rocker tail
    rect(img, 26, 18, 28, 21, W[0])
    px(img, 27, 18, W[4])
    px(img, 27, 19, W[3])
    px(img, 27, 20, W[2])

    # Oak cross-stretcher bar beneath scoop front
    rect(img, 9, 24, 22, 26, W[0])
    hline(img, 10, 15, 25, W[3])
    hline(img, 16, 21, 25, W[2])

    # Front-left oak rocker post & curved upturned toe
    rect(img, 6, 21, 9, 25, W[0])
    vline(img, 7, 22, 24, W[4])
    vline(img, 8, 22, 24, W[2])
    rect(img, 5, 24, 9, 28, W[0])
    hline(img, 6, 8, 29, W[0])
    px(img, 6, 24, W[5])
    px(img, 6, 25, W[6])
    px(img, 7, 25, W[5])
    px(img, 6, 26, W[5])
    px(img, 7, 26, W[4])
    px(img, 8, 26, W[3])
    px(img, 6, 27, W[4])
    px(img, 7, 27, W[3])
    px(img, 8, 27, W[2])
    px(img, 6, 28, W[2])
    px(img, 7, 28, W[2])
    px(img, 8, 28, W[1])

    # Front-right oak rocker post & curved upturned toe
    rect(img, 22, 21, 25, 25, W[0])
    vline(img, 23, 22, 24, W[3])
    vline(img, 24, 22, 24, W[1])
    rect(img, 22, 24, 26, 28, W[0])
    hline(img, 23, 25, 29, W[0])
    px(img, 25, 24, W[4])
    px(img, 24, 25, W[5])
    px(img, 25, 25, W[4])
    px(img, 23, 26, W[4])
    px(img, 24, 26, W[3])
    px(img, 25, 26, W[2])
    px(img, 23, 27, W[3])
    px(img, 24, 27, W[2])
    px(img, 25, 27, W[1])
    px(img, 23, 28, W[2])
    px(img, 24, 28, W[1])
    px(img, 25, 28, W[1])

    # 3. Tall squared handle behind the back of the scoop
    # Top horizontal bar (y=1..3) + left upright (x=10..13) + right upright (x=18..21)
    rect(img, 10, 1, 21, 3, ST[0])
    rect(img, 10, 3, 13, 8, ST[0])
    rect(img, 18, 3, 21, 8, ST[0])
    # Top plane & upright highlights
    hline(img, 11, 15, 2, ST[6])
    hline(img, 16, 19, 2, ST[5])
    px(img, 20, 2, ST[4])
    vline(img, 11, 3, 7, ST[5])
    vline(img, 12, 3, 7, ST[3])
    vline(img, 19, 3, 7, ST[4])
    vline(img, 20, 3, 7, ST[2])

    # 4. Deep iron ore scoop bucket seat
    # Outer silhouette outline
    hline(img, 8, 23, 7, ST[0])
    hline(img, 6, 7, 8, ST[0])
    hline(img, 24, 25, 8, ST[0])
    vline(img, 5, 9, 20, ST[0])
    vline(img, 26, 9, 20, ST[0])
    vline(img, 6, 21, 22, ST[0])
    vline(img, 25, 21, 22, ST[0])
    hline(img, 7, 8, 22, ST[0])
    hline(img, 23, 24, 22, ST[0])
    hline(img, 8, 23, 23, ST[0])

    # Exterior riveted side cheeks tapering down toward front lip
    for y in range(13, 22):
        px(img, 6, y, ST[3])
        px(img, 7, y, ST[2])
        px(img, 24, y, ST[2])
        px(img, 25, y, ST[1])
    px(img, 6, 15, ST[5])
    px(img, 6, 18, ST[5])
    px(img, 25, 15, ST[3])
    px(img, 25, 18, ST[3])

    # Deep concave interior basin (back wall + scooped seat pan)
    for y in range(10, 20):
        for x in range(8, 24):
            if y <= 12:
                # Deeply shadowed inner rear/left wall under top-left light
                if x <= 15 - (y - 10):
                    c = ST[1]
                elif x <= 20:
                    c = ST[2]
                else:
                    c = ST[3]
            elif y <= 14:
                # Concave rear-to-seat transition crease
                if x <= 13:
                    c = ST[1] if y == 14 else ST[2]
                elif x <= 19:
                    c = ST[2]
                else:
                    c = ST[3]
            elif y <= 16:
                if x <= 12:
                    c = ST[2]
                elif x <= 19:
                    c = ST[3]
                else:
                    c = ST[4]
            else:
                # Seat pan opening forward toward the low front lip
                if x <= 13:
                    c = ST[3]
                else:
                    c = ST[4]
            px(img, x, y, c)

    # Forged vertical bucket plate seams & wear gleam inside basin
    vline(img, 12, 10, 12, ST[0])
    vline(img, 12, 13, 15, ST[1])
    vline(img, 19, 10, 12, ST[1])
    vline(img, 19, 13, 15, ST[2])
    hline(img, 15, 19, 18, ST[5])

    # Thick U-shaped top rim (high rear wall + forward-sloping side rims)
    hline(img, 8, 16, 8, ST[5])
    hline(img, 17, 23, 8, ST[4])
    px(img, 10, 8, ST[6])
    px(img, 15, 8, ST[6])
    px(img, 20, 8, ST[5])
    hline(img, 8, 23, 9, ST[0])

    # Sloping left side rim dropping toward front lip
    for y in range(9, 14):
        px(img, 6, y, ST[6] if y <= 11 else ST[5])
        px(img, 7, y, ST[5])
        px(img, 8, y, ST[0])
    for y in range(14, 19):
        px(img, 7, y, ST[5])
        px(img, 8, y, ST[4])
        px(img, 9, y, ST[1])
    px(img, 7, 19, ST[5])

    # Sloping right side rim dropping toward front lip
    for y in range(9, 14):
        px(img, 24, y, ST[4])
        px(img, 25, y, ST[3])
        px(img, 23, y, ST[1])
    for y in range(14, 19):
        px(img, 23, y, ST[4])
        px(img, 24, y, ST[3])
    px(img, 24, 19, ST[4])

    # 5. Low open lip at the front (beveled ore-scoop leading blade)
    hline(img, 7, 15, 20, ST[6])
    hline(img, 16, 21, 20, ST[5])
    hline(img, 22, 24, 20, ST[4])
    # Outer lip corners
    hline(img, 7, 8, 21, ST[2])
    hline(img, 23, 24, 21, ST[1])
    # Forward-bowed center scoop edge
    hline(img, 9, 15, 21, ST[5])
    hline(img, 16, 22, 21, ST[4])
    hline(img, 9, 16, 22, ST[2])
    hline(img, 17, 22, 22, ST[1])

    return img


def draw_copper_cylinder_tier(img, xl, xr, y_shoulder, y_wall_top, y_wall_bot, bow_margin=3):
    """Draws one graduated cylindrical copper tin tier in 3/4 view with rolled rim & specular shading."""
    CU = PAL["orange"]
    span = max(1, (xr - 1) - (xl + 1))

    # Top 3/4 shoulder ellipse band
    hline(img, xl + 1, xr - 1, y_shoulder, CU[0])
    px(img, xl, y_shoulder + 1, CU[0])
    px(img, xr, y_shoulder + 1, CU[0])
    for x in range(xl + 1, xr):
        t = (x - (xl + 1)) / span
        if t < 0.35:
            c = CU[5] if t > 0.12 else CU[4]
        elif t < 0.70:
            c = CU[4]
        else:
            c = CU[3] if t < 0.86 else CU[2]
        px(img, x, y_shoulder + 1, c)

    # Cylindrical vertical wall with 1px downward front bow
    for y in range(y_wall_top, y_wall_bot + 1):
        px(img, xl, y, CU[0])
        px(img, xr, y, CU[0])
        for x in range(xl + 1, xr):
            t = (x - (xl + 1)) / span
            if t < 0.13:
                c = CU[2]
            elif t < 0.27:
                c = CU[4]
            elif t < 0.38:
                c = CU[5] if y < y_wall_bot else CU[4]
            elif t < 0.64:
                c = CU[3]
            elif t < 0.82:
                c = CU[2]
            else:
                c = CU[1]
            # Rolled rim catch-light along top row of front wall
            if y == y_wall_top and 0.15 <= t <= 0.55:
                c = CU[5] if t < 0.38 else CU[4]
            px(img, x, y, c)

    # Bowed bottom cylinder edge (1px lower across the front center)
    bx1 = xl + bow_margin
    bx2 = xr - bow_margin
    hline(img, xl + 1, bx1 - 1, y_wall_bot + 1, CU[0])
    hline(img, bx2 + 1, xr - 1, y_wall_bot + 1, CU[0])
    for x in range(bx1, bx2 + 1):
        t = (x - (xl + 1)) / span
        if t < 0.18:
            c = CU[2]
        elif t < 0.42:
            c = CU[4]
        elif t < 0.65:
            c = CU[3]
        elif t < 0.82:
            c = CU[2]
        else:
            c = CU[1]
        px(img, x, y_wall_bot + 1, c)
    hline(img, bx1, bx2, y_wall_bot + 2, CU[0])


def draw_mushroom_lunch_carrier():
    """32x32: Four graduated copper lunch tins locked beneath a thick squared handle; top tin open with 2 mushroom caps."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    CU = PAL["orange"]
    ST = PAL["steel"]
    CR = PAL["cream"]
    SOIL = PAL["soil"]
    SH1 = PAL["asphalt"][0]
    SH2 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow beneath bottom tin
    hline(img, 5, 26, 29, SH1)
    hline(img, 6, 25, 30, SH2)
    hline(img, 9, 22, 30, SH1)

    # 2. Four graduated copper lunch tins (drawn bottom-largest to top-smallest)
    # Tin 1 (bottom, largest: width 26, x=3..28)
    draw_copper_cylinder_tier(img, 3, 28, y_shoulder=22, y_wall_top=24, y_wall_bot=27, bow_margin=4)
    # Cast shadow under Tin 2 onto Tin 1
    hline(img, 6, 25, 24, CU[1])
    hline(img, 9, 14, 24, CU[2])

    # Tin 2 (third from top: width 22, x=5..26)
    draw_copper_cylinder_tier(img, 5, 26, y_shoulder=18, y_wall_top=20, y_wall_bot=22, bow_margin=4)
    hline(img, 8, 23, 20, CU[1])
    hline(img, 10, 14, 20, CU[2])

    # Tin 3 (second from top: width 18, x=7..24)
    draw_copper_cylinder_tier(img, 7, 24, y_shoulder=14, y_wall_top=16, y_wall_bot=18, bow_margin=3)
    hline(img, 10, 21, 16, CU[1])
    hline(img, 11, 14, 16, CU[2])

    # Tin 4 (top, smallest: width 14, x=9..22, open on top!)
    draw_copper_cylinder_tier(img, 9, 22, y_shoulder=10, y_wall_top=12, y_wall_bot=14, bow_margin=2)

    # 3. Open oval mouth of smallest top tin (y=6..12, x=9..22)
    hline(img, 11, 20, 6, CU[0])
    hline(img, 9, 10, 7, CU[0])
    hline(img, 21, 22, 7, CU[0])
    vline(img, 9, 8, 12, CU[0])
    vline(img, 22, 8, 12, CU[0])
    # Inner back copper rim & dark open tin cavity
    hline(img, 11, 15, 7, CU[3])
    hline(img, 16, 20, 7, CU[2])
    rect(img, 10, 8, 21, 11, SOIL[0])
    hline(img, 10, 21, 11, CU[0])

    # 4. Two broad rounded mushroom caps nestled inside the open top tin
    # Cap 1 (left-back broad cap, x=10..15, y=7..10)
    px(img, 11, 7, CR[0])
    px(img, 12, 7, CR[5])
    px(img, 13, 7, CR[4])
    px(img, 14, 7, CR[0])

    px(img, 10, 8, CR[3])
    px(img, 11, 8, CR[6])
    px(img, 12, 8, CR[6])
    px(img, 13, 8, CR[4])
    px(img, 14, 8, CR[3])
    px(img, 15, 8, CR[0])

    px(img, 10, 9, CR[2])
    px(img, 11, 9, CR[4])
    px(img, 12, 9, CR[4])
    px(img, 13, 9, CR[3])
    px(img, 14, 9, CR[2])
    px(img, 15, 9, CR[0])

    px(img, 10, 10, CR[1])
    px(img, 11, 10, CR[2])
    px(img, 12, 10, CR[2])
    px(img, 13, 10, CR[1])
    px(img, 14, 10, CR[0])

    # Cap 2 (right-front broad cap, x=15..21, y=7..10)
    px(img, 16, 7, CR[0])
    px(img, 17, 7, CR[4])
    px(img, 18, 7, CR[4])
    px(img, 19, 7, CR[2])
    px(img, 20, 7, CR[0])

    px(img, 15, 8, CR[0])
    px(img, 16, 8, CR[5])
    px(img, 17, 8, CR[6])
    px(img, 18, 8, CR[5])
    px(img, 19, 8, CR[3])
    px(img, 20, 8, CR[2])
    px(img, 21, 8, CR[0])

    px(img, 15, 9, CR[0])
    px(img, 16, 9, CR[4])
    px(img, 17, 9, CR[5])
    px(img, 18, 9, CR[4])
    px(img, 19, 9, CR[3])
    px(img, 20, 9, CR[2])
    px(img, 21, 9, CR[1])

    px(img, 15, 10, CR[0])
    px(img, 16, 10, CR[2])
    px(img, 17, 10, CR[3])
    px(img, 18, 10, CR[2])
    px(img, 19, 10, CR[1])
    px(img, 20, 10, CR[1])
    px(img, 21, 10, CR[0])

    # Front open rim of Tin 4 curving cleanly in front of the mushroom caps
    px(img, 10, 11, CU[4])
    px(img, 21, 11, CU[2])
    hline(img, 11, 20, 11, CU[0])
    hline(img, 11, 14, 12, CU[5])
    hline(img, 15, 18, 12, CU[4])
    hline(img, 19, 20, 12, CU[3])

    # 5. Thick squared carrying handle & stepped side locking brackets
    # Top thick squared horizontal beam (y=1..4, x=7..24)
    rect(img, 7, 1, 24, 4, ST[0])
    hline(img, 8, 15, 2, ST[6])
    hline(img, 16, 21, 2, ST[5])
    hline(img, 22, 23, 2, ST[4])
    hline(img, 8, 14, 3, ST[4])
    hline(img, 15, 20, 3, ST[3])
    hline(img, 21, 23, 3, ST[2])

    # Squared handle vertical posts locking onto Tin 4 (leaving y=5, x=10..21 transparent)
    rect(img, 7, 4, 9, 12, ST[0])
    vline(img, 8, 4, 11, ST[5])
    px(img, 8, 10, ST[6])

    rect(img, 22, 4, 24, 12, ST[0])
    vline(img, 23, 4, 11, ST[3])
    px(img, 23, 10, ST[4])

    # Stepped steel locking clasps descending both flanks to lock all 4 graduated tins
    # Lock Tin 4 -> Tin 3
    rect(img, 6, 13, 8, 16, ST[0])
    vline(img, 7, 14, 15, ST[5])
    rect(img, 23, 13, 25, 16, ST[0])
    vline(img, 24, 14, 15, ST[3])

    # Lock Tin 3 -> Tin 2
    rect(img, 4, 17, 6, 20, ST[0])
    vline(img, 5, 18, 19, ST[5])
    rect(img, 25, 17, 27, 20, ST[0])
    vline(img, 26, 18, 19, ST[3])

    # Lock Tin 2 -> Tin 1
    rect(img, 2, 21, 4, 24, ST[0])
    vline(img, 3, 22, 23, ST[5])
    rect(img, 27, 21, 29, 24, ST[0])
    vline(img, 28, 22, 23, ST[3])

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-bread-stamp-stool": draw_bread_stamp_stool(),
        "fa-dwarven-ore-scoop-rocker": draw_ore_scoop_rocker(),
        "fa-dwarven-mushroom-lunch-carrier": draw_mushroom_lunch_carrier(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()