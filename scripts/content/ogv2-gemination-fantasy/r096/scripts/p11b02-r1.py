import math
import os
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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in cols] for k, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def put_row(img, x_start, y, colors):
    for i in range(len(colors)):
        c = colors[i]
        if c is not None:
            px(img, x_start + i, y, c)


def draw_overturned_barrow_wheel_rack():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    INK = PAL["ink"]
    WOOD = PAL["wood"]
    CEDAR = PAL["cedar"]
    KURO = PAL["kuro"]
    STEEL = PAL["steel"]

    # Ground contact shadows
    hline(img, 4, 8, 26, INK[0])
    px(img, 3, 26, INK[1])
    px(img, 9, 26, INK[1])

    hline(img, 37, 41, 26, INK[0])
    px(img, 36, 26, INK[1])
    px(img, 42, 26, INK[1])

    hline(img, 6, 12, 29, INK[0])
    hline(img, 7, 11, 30, INK[0])
    px(img, 5, 29, INK[1])
    px(img, 6, 30, INK[1])
    px(img, 12, 30, INK[1])

    hline(img, 32, 38, 29, INK[0])
    hline(img, 33, 37, 30, INK[0])
    px(img, 31, 29, INK[1])
    px(img, 39, 29, INK[1])
    px(img, 32, 30, INK[1])
    px(img, 38, 30, INK[1])

    hline(img, 13, 30, 29, INK[1])
    hline(img, 16, 27, 29, INK[0])

    # Back oak legs and back rail
    rect(img, 4, 14, 7, 25, WOOD[0])
    hline(img, 5, 6, 15, CEDAR[4])
    vline(img, 5, 16, 24, CEDAR[2])
    vline(img, 6, 16, 24, WOOD[3])

    rect(img, 38, 14, 41, 25, WOOD[0])
    hline(img, 39, 40, 15, CEDAR[3])
    vline(img, 39, 16, 24, CEDAR[1])
    vline(img, 40, 16, 24, WOOD[2])

    hline(img, 7, 38, 15, WOOD[0])
    hline(img, 7, 38, 16, CEDAR[3])
    hline(img, 8, 14, 16, CEDAR[4])
    hline(img, 7, 38, 17, WOOD[3])
    hline(img, 7, 38, 18, WOOD[0])

    # Left and right 3/4 cross-bearers
    px(img, 5, 16, WOOD[0])
    hline(img, 6, 8, 16, CEDAR[4])
    px(img, 9, 16, WOOD[0])

    px(img, 5, 17, WOOD[0])
    px(img, 6, 17, CEDAR[3])
    hline(img, 7, 9, 17, CEDAR[5])
    px(img, 10, 17, WOOD[0])

    px(img, 6, 18, WOOD[0])
    px(img, 7, 18, CEDAR[3])
    hline(img, 8, 10, 18, CEDAR[5])
    px(img, 11, 18, WOOD[0])

    px(img, 6, 19, WOOD[0])
    px(img, 7, 19, CEDAR[3])
    hline(img, 8, 10, 19, CEDAR[4])
    px(img, 11, 19, WOOD[0])

    px(img, 36, 16, WOOD[0])
    hline(img, 37, 39, 16, CEDAR[3])
    px(img, 40, 16, WOOD[0])

    px(img, 35, 17, WOOD[0])
    hline(img, 36, 38, 17, CEDAR[4])
    px(img, 39, 17, WOOD[2])
    px(img, 40, 17, WOOD[0])

    px(img, 35, 18, WOOD[0])
    hline(img, 36, 38, 18, CEDAR[4])
    px(img, 39, 18, WOOD[2])
    px(img, 40, 18, WOOD[0])

    px(img, 34, 19, WOOD[0])
    hline(img, 35, 37, 19, CEDAR[3])
    px(img, 38, 19, WOOD[2])
    px(img, 39, 19, WOOD[0])

    # Far wheel strut and far handle sleeve pointing right
    far_strut = [(9, 7), (10, 8), (11, 10), (12, 11), (13, 13), (14, 14)]
    for fx, fy in far_strut:
        px(img, fx, fy, KURO[2])
        px(img, fx + 1, fy, KURO[0])
        px(img, fx, fy + 1, KURO[1])

    hline(img, 34, 43, 11, KURO[0])
    hline(img, 34, 42, 12, KURO[4])
    px(img, 38, 12, STEEL[4])
    px(img, 39, 12, STEEL[4])
    px(img, 43, 12, STEEL[5])
    px(img, 44, 12, KURO[1])
    hline(img, 34, 42, 13, KURO[2])
    px(img, 43, 13, STEEL[3])
    px(img, 44, 13, KURO[0])
    hline(img, 34, 44, 14, KURO[0])

    # Single spoked wheel sticking up at left end
    wheel_grid = [
        "....OOOOO....",
        "..OOTTsTTOO..",
        ".OT...s...TO.",
        ".O.s..s..s.O.",
        "OT..s.s.s..TO",
        "OT...HHH...TO",
        "OssssHAHssssO",
        "OT...HHH...TO",
        "OT..s.s.s..TO",
        ".O.s..s..s.O.",
        ".OT...s...TO.",
        "..OOTTsTTOO..",
        "....OOOOO....",
    ]
    cx, cy = 8, 8
    for r_idx in range(len(wheel_grid)):
        row = wheel_grid[r_idx]
        dy = r_idx - 6
        for c_idx in range(len(row)):
            ch = row[c_idx]
            dx = c_idx - 6
            if ch == "O" and dx >= 0:
                shade = KURO[1] if dy < 0 else KURO[0]
                px(img, cx + dx + 1, cy + dy, shade)
                if dx >= 4:
                    px(img, cx + dx + 1, cy + dy, KURO[0])

    for r_idx in range(len(wheel_grid)):
        row = wheel_grid[r_idx]
        dy = r_idx - 6
        for c_idx in range(len(row)):
            ch = row[c_idx]
            dx = c_idx - 6
            x, y = cx + dx, cy + dy
            lit = (dx + dy) <= 0
            if ch == "O":
                px(img, x, y, KURO[0])
            elif ch == "T":
                px(img, x, y, STEEL[4] if lit else KURO[3])
            elif ch == "s":
                px(img, x, y, CEDAR[5] if lit else CEDAR[3])
            elif ch == "H":
                if dx == -1 and dy == -1:
                    px(img, x, y, STEEL[5])
                elif lit:
                    px(img, x, y, KURO[3])
                else:
                    px(img, x, y, KURO[1])
            elif ch == "A":
                px(img, x, y, STEEL[6])

    # Overturned black-iron wheelbarrow pan (3/4 upturned bottom plane + side walls)
    hline(img, 19, 33, 7, KURO[0])

    px(img, 18, 8, KURO[0])
    hline(img, 19, 32, 8, KURO[5])
    px(img, 33, 8, KURO[4])
    px(img, 34, 8, KURO[0])

    px(img, 17, 9, KURO[0])
    px(img, 18, 9, KURO[5])
    hline(img, 19, 33, 9, KURO[4])
    hline(img, 21, 30, 9, KURO[5])
    px(img, 34, 9, KURO[1])
    px(img, 35, 9, KURO[0])

    px(img, 16, 10, KURO[0])
    hline(img, 17, 18, 10, KURO[5])
    hline(img, 19, 33, 10, KURO[4])
    hline(img, 21, 30, 10, KURO[3])
    px(img, 34, 10, KURO[1])
    px(img, 35, 10, KURO[0])

    px(img, 16, 11, KURO[0])
    px(img, 17, 11, KURO[5])
    px(img, 18, 11, KURO[4])
    hline(img, 19, 33, 11, KURO[4])
    hline(img, 20, 30, 11, KURO[5])
    hline(img, 34, 35, 11, KURO[1])
    px(img, 36, 11, KURO[0])

    px(img, 15, 12, KURO[0])
    hline(img, 16, 17, 12, KURO[5])
    hline(img, 18, 28, 12, KURO[6])
    hline(img, 29, 33, 12, KURO[5])
    hline(img, 34, 35, 12, KURO[1])
    px(img, 36, 12, KURO[0])

    px(img, 15, 13, KURO[0])
    px(img, 16, 13, KURO[5])
    px(img, 17, 13, KURO[4])
    hline(img, 18, 29, 13, KURO[3])
    hline(img, 30, 33, 13, KURO[2])
    hline(img, 34, 35, 13, KURO[1])
    px(img, 36, 13, KURO[0])

    px(img, 14, 14, KURO[0])
    px(img, 15, 14, KURO[5])
    px(img, 16, 14, KURO[4])
    hline(img, 17, 27, 14, KURO[3])
    hline(img, 28, 34, 14, KURO[2])
    hline(img, 35, 36, 14, KURO[1])
    px(img, 37, 14, KURO[0])

    px(img, 14, 15, KURO[0])
    px(img, 15, 15, KURO[4])
    px(img, 16, 15, KURO[3])
    hline(img, 17, 30, 15, KURO[2])
    hline(img, 31, 34, 15, KURO[1])
    px(img, 20, 15, KURO[4])
    px(img, 26, 15, KURO[4])
    px(img, 32, 15, KURO[3])
    hline(img, 35, 36, 15, KURO[1])
    px(img, 37, 15, KURO[0])

    px(img, 14, 16, KURO[0])
    px(img, 15, 16, KURO[4])
    hline(img, 16, 28, 16, KURO[2])
    hline(img, 29, 36, 16, KURO[1])
    px(img, 20, 16, KURO[1])
    px(img, 26, 16, KURO[1])
    px(img, 32, 16, KURO[0])
    px(img, 37, 16, KURO[0])

    px(img, 14, 17, KURO[0])
    px(img, 15, 17, KURO[3])
    hline(img, 16, 25, 17, KURO[2])
    hline(img, 26, 36, 17, KURO[1])
    px(img, 37, 17, KURO[0])

    px(img, 13, 18, KURO[0])
    hline(img, 14, 24, 18, KURO[5])
    hline(img, 25, 33, 18, KURO[4])
    hline(img, 34, 36, 18, KURO[2])
    px(img, 37, 18, KURO[0])
    hline(img, 13, 37, 19, KURO[0])

    # Near wheel strut and near handle sleeve pointing right
    near_strut_top = [(9, 9), (10, 10), (11, 12), (12, 13), (13, 15), (14, 16), (15, 17)]
    near_strut_bot = [(8, 10), (9, 11), (10, 12), (11, 14), (12, 15), (13, 17), (14, 18)]
    for fx, fy in near_strut_bot:
        px(img, fx, fy, KURO[0])
        px(img, fx + 1, fy, KURO[1])
    for fx, fy in near_strut_top:
        px(img, fx, fy, STEEL[4])
        px(img, fx + 1, fy, KURO[0])
    px(img, 8, 8, STEEL[6])
    px(img, 15, 18, STEEL[5])

    hline(img, 36, 45, 16, KURO[0])
    hline(img, 35, 44, 17, KURO[5])
    px(img, 39, 17, STEEL[4])
    px(img, 40, 17, STEEL[4])
    px(img, 41, 17, STEEL[4])
    px(img, 45, 17, STEEL[6])
    px(img, 46, 17, KURO[1])
    hline(img, 35, 44, 18, KURO[2])
    px(img, 45, 18, STEEL[3])
    px(img, 46, 18, KURO[0])
    hline(img, 35, 46, 19, KURO[0])

    # Front oak cradle rail, legs, and knee braces
    hline(img, 5, 12, 19, WOOD[0])
    px(img, 5, 20, WOOD[0])
    hline(img, 6, 13, 20, CEDAR[5])
    hline(img, 14, 28, 20, CEDAR[4])
    hline(img, 29, 39, 20, CEDAR[3])
    px(img, 40, 20, WOOD[0])

    px(img, 5, 21, WOOD[0])
    hline(img, 6, 25, 21, CEDAR[5])
    hline(img, 12, 18, 21, CEDAR[6])
    hline(img, 26, 39, 21, CEDAR[4])
    px(img, 40, 21, WOOD[0])

    px(img, 5, 22, WOOD[0])
    hline(img, 6, 28, 22, CEDAR[4])
    hline(img, 29, 39, 22, CEDAR[3])
    hline(img, 15, 19, 22, CEDAR[3])
    hline(img, 25, 29, 22, CEDAR[2])
    px(img, 40, 22, WOOD[0])

    px(img, 5, 23, WOOD[0])
    hline(img, 6, 24, 23, CEDAR[3])
    hline(img, 25, 39, 23, CEDAR[2])
    hline(img, 13, 17, 23, CEDAR[2])
    px(img, 40, 23, WOOD[0])

    hline(img, 5, 40, 24, WOOD[0])

    hline(img, 7, 10, 18, WOOD[0])
    px(img, 7, 19, WOOD[0])
    px(img, 8, 19, CEDAR[6])
    px(img, 9, 19, CEDAR[4])
    px(img, 10, 19, WOOD[0])

    vline(img, 7, 20, 29, WOOD[0])
    vline(img, 8, 20, 28, CEDAR[5])
    px(img, 8, 20, CEDAR[6])
    vline(img, 9, 20, 28, CEDAR[4])
    vline(img, 10, 20, 28, CEDAR[2])
    vline(img, 11, 20, 29, WOOD[0])
    hline(img, 7, 11, 29, WOOD[0])
    px(img, 9, 22, CEDAR[6])
    px(img, 9, 23, WOOD[2])

    vline(img, 33, 20, 29, WOOD[0])
    vline(img, 34, 20, 28, CEDAR[4])
    px(img, 34, 20, CEDAR[5])
    vline(img, 35, 20, 28, CEDAR[3])
    vline(img, 36, 20, 28, WOOD[3])
    vline(img, 37, 20, 29, WOOD[0])
    hline(img, 33, 37, 29, WOOD[0])
    px(img, 35, 22, CEDAR[5])
    px(img, 35, 23, WOOD[2])

    px(img, 12, 25, CEDAR[3])
    px(img, 13, 25, CEDAR[2])
    px(img, 14, 25, WOOD[0])
    px(img, 12, 26, WOOD[2])
    px(img, 13, 26, WOOD[0])
    px(img, 12, 27, WOOD[0])

    px(img, 30, 25, WOOD[0])
    px(img, 31, 25, CEDAR[2])
    px(img, 32, 25, WOOD[2])
    px(img, 31, 26, WOOD[0])
    px(img, 32, 26, WOOD[1])
    px(img, 32, 27, WOOD[0])

    return img


def draw_copper_hip_flask_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    INK = PAL["ink"]
    AKA = PAL["aka"]
    ORG = PAL["orange"]
    STL = PAL["steel"]

    # Ground contact shadow
    px(img, 3, 14, INK[1])
    hline(img, 4, 20, 14, INK[0])
    px(img, 21, 14, INK[1])
    hline(img, 24, 26, 14, INK[0])

    # Bottom copper flask and lower screw cap
    px(img, 2, 10, AKA[0])
    px(img, 3, 10, ORG[4])
    hline(img, 4, 22, 10, AKA[0])

    px(img, 2, 11, AKA[0])
    hline(img, 3, 8, 11, ORG[4])
    px(img, 5, 11, AKA[7])
    hline(img, 9, 15, 11, ORG[3])
    hline(img, 16, 19, 11, AKA[4])
    px(img, 20, 11, AKA[2])
    px(img, 21, 11, AKA[1])
    hline(img, 22, 23, 11, AKA[0])
    put_row(img, 24, 11, [STL[1], STL[5], STL[6], STL[1]])

    px(img, 2, 12, AKA[0])
    hline(img, 3, 10, 12, ORG[2])
    hline(img, 11, 16, 12, AKA[4])
    hline(img, 17, 19, 12, AKA[3])
    px(img, 20, 12, AKA[2])
    px(img, 21, 12, AKA[1])
    put_row(img, 22, 12, [ORG[3], AKA[4]])
    put_row(img, 24, 12, [STL[2], STL[6], STL[3], STL[2]])

    px(img, 2, 13, AKA[0])
    hline(img, 3, 6, 13, AKA[1])
    hline(img, 7, 21, 13, AKA[0])
    hline(img, 22, 23, 13, AKA[0])
    put_row(img, 24, 13, [STL[0], STL[2], STL[1], STL[0]])

    # Middle staggered copper flask and middle screw cap
    hline(img, 22, 23, 6, AKA[0])

    hline(img, 3, 20, 7, AKA[0])
    put_row(img, 21, 7, [ORG[3], AKA[4], AKA[1]])
    hline(img, 24, 25, 7, AKA[0])
    put_row(img, 26, 7, [STL[1], STL[5], STL[6], STL[1]])

    px(img, 4, 8, AKA[0])
    px(img, 5, 8, AKA[3])
    hline(img, 6, 12, 8, ORG[4])
    px(img, 8, 8, AKA[7])
    hline(img, 13, 18, 8, ORG[3])
    hline(img, 19, 21, 8, AKA[4])
    put_row(img, 22, 8, [AKA[2], AKA[1]])
    put_row(img, 24, 8, [ORG[4], ORG[3]])
    put_row(img, 26, 8, [STL[2], STL[6], STL[3], STL[2]])

    px(img, 4, 9, AKA[0])
    hline(img, 5, 12, 9, ORG[2])
    hline(img, 13, 18, 9, AKA[4])
    hline(img, 19, 21, 9, AKA[3])
    put_row(img, 22, 9, [AKA[1], AKA[0]])
    hline(img, 24, 25, 9, AKA[0])
    put_row(img, 26, 9, [STL[0], STL[2], STL[1], STL[0]])

    # Top copper flask with broad oval dent on 3/4 top face and upper screw cap
    hline(img, 5, 21, 1, AKA[0])

    px(img, 4, 2, AKA[0])
    put_row(img, 5, 2, [ORG[4], AKA[7], ORG[4], AKA[6]])
    put_row(img, 9, 2, [AKA[2], AKA[1], AKA[1], AKA[2], AKA[3], ORG[2]])
    put_row(img, 15, 2, [ORG[3], ORG[3], AKA[5], AKA[5], AKA[4], AKA[3]])
    px(img, 21, 2, AKA[2])
    px(img, 22, 2, AKA[0])

    px(img, 3, 3, AKA[0])
    put_row(img, 4, 3, [ORG[4], AKA[6], ORG[3], ORG[3]])
    put_row(img, 8, 3, [AKA[1], AKA[1], AKA[2], AKA[3], ORG[2], ORG[3], ORG[4], AKA[6]])
    put_row(img, 16, 3, [ORG[3], AKA[5], AKA[5], AKA[4]])
    put_row(img, 20, 3, [AKA[3], AKA[1]])
    hline(img, 22, 23, 3, AKA[0])
    put_row(img, 24, 3, [STL[1], STL[5], STL[6], STL[1]])

    px(img, 3, 4, AKA[0])
    put_row(img, 4, 4, [ORG[4], ORG[3], AKA[5], ORG[3], AKA[4]])
    put_row(img, 9, 4, [AKA[3], ORG[3], ORG[4], AKA[6], AKA[7], ORG[5]])
    put_row(img, 15, 4, [ORG[4], ORG[3], AKA[5], AKA[4], AKA[3]])
    put_row(img, 20, 4, [AKA[2], AKA[1]])
    put_row(img, 22, 4, [ORG[4], ORG[3]])
    put_row(img, 24, 4, [STL[2], STL[6], STL[3], STL[2]])

    px(img, 2, 5, AKA[0])
    put_row(img, 3, 5, [ORG[4], AKA[7], AKA[7], ORG[5], ORG[4], AKA[6], ORG[4], ORG[4]])
    put_row(img, 11, 5, [AKA[6], AKA[7], ORG[4], ORG[4], AKA[6], ORG[3], ORG[3], AKA[5], AKA[4]])
    put_row(img, 20, 5, [AKA[2], AKA[1]])
    hline(img, 22, 23, 5, AKA[0])
    put_row(img, 24, 5, [STL[0], STL[2], STL[1], STL[0]])

    px(img, 2, 6, AKA[0])
    hline(img, 3, 10, 6, ORG[3])
    hline(img, 11, 15, 6, AKA[4])
    hline(img, 16, 19, 6, AKA[3])
    put_row(img, 20, 6, [AKA[2], AKA[0]])

    return img


def validate_sprite(img, expected_size, slug):
    if img.mode != "RGBA":
        raise ValueError(slug + ": invalid mode")
    if img.size != expected_size:
        raise ValueError(slug + ": invalid size")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a != 0 and a != 255:
                raise ValueError(slug + ": non-binary alpha")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(slug + ": pixel color outside palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Missing output folder argument")
    out_folder = sys.argv[1]
    os.makedirs(out_folder, exist_ok=True)

    sprites = [
        ("fa-overturned-barrow-wheel-rack", (48, 32), draw_overturned_barrow_wheel_rack()),
        ("fa-copper-hip-flask-stack", (32, 16), draw_copper_hip_flask_stack()),
    ]

    for i in range(len(sprites)):
        slug, expected_size, img = sprites[i]
        validate_sprite(img, expected_size, slug)
        img.save(os.path.join(out_folder, slug + ".png"))


if __name__ == "__main__":
    main()