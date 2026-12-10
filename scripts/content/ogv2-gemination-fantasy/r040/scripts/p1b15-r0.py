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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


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
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def paint_rows(img, x0, y0, rows, cmap):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                px(img, x0 + dx, y0 + dy, cmap[ch])


def draw_supper_bellows_screen():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    YEL = PAL["yellow"]
    ORG = PAL["orange"]
    STR = PAL["straw"]
    KUR = PAL["kuro"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # Ground contact shadow (opaque dark shades only)
    draw.polygon([(6, 27), (25, 27), (27, 29), (4, 29)], fill=PAV[0])
    hline(img, 7, 24, 27, INK[0])
    hline(img, 7, 24, 28, INK[0])
    hline(img, 5, 11, 29, PAV[0])
    hline(img, 6, 10, 30, PAV[0])
    hline(img, 7, 10, 29, INK[0])
    hline(img, 20, 26, 29, PAV[0])
    hline(img, 21, 25, 30, PAV[0])
    hline(img, 21, 24, 29, INK[0])

    # Flared mesh panel & sculpted brass sheaf-skirt frame (Y = 15..26)
    bounds = {
        15: (9, 22),
        16: (8, 23),
        17: (8, 23),
        18: (7, 24),
        19: (7, 24),
        20: (6, 25),
        21: (6, 25),
        22: (5, 26),
        23: (5, 26),
    }
    for y, (xL, xR) in bounds.items():
        # Brass frame outer outline
        px(img, xL, y, YEL[0])
        px(img, xR, y, YEL[0])

        # Left 3D brass frame molding (top-left lit)
        px(img, xL + 1, y, YEL[5] if y <= 19 else YEL[4])
        px(img, xL + 2, y, YEL[3])
        px(img, xL + 3, y, YEL[0] if y % 2 == 0 else YEL[1])

        # Right 3D brass frame molding (inner bevel lit, outer shaded)
        px(img, xR - 3, y, YEL[3] if y % 2 == 0 else YEL[2])
        px(img, xR - 2, y, YEL[2])
        px(img, xR - 1, y, YEL[1])

        # Interior recessed fire-screen wire mesh
        for x in range(xL + 4, xR - 3):
            if y <= 16:
                # Overhang shadow below thick 3D waist collar
                c = KUR[0] if (x + y) % 2 == 1 else KUR[2]
            else:
                if (x + y) % 2 == 0:
                    if x + y < 34:
                        c = YEL[1]
                    elif x + y < 40:
                        c = STR[1]
                    else:
                        c = KUR[3]
                else:
                    c = KUR[1] if x + y < 36 else KUR[0]
            px(img, x, y, c)

    # 3/4 top-down stepped brass plinth at base of mesh panel (Y = 24..26)
    px(img, 4, 24, YEL[0])
    hline(img, 5, 16, 24, YEL[5])
    hline(img, 17, 26, 24, YEL[4])
    px(img, 27, 24, YEL[0])

    px(img, 4, 25, YEL[0])
    hline(img, 5, 14, 25, YEL[4])
    hline(img, 15, 23, 25, YEL[3])
    hline(img, 24, 26, 25, YEL[2])
    px(img, 27, 25, YEL[0])

    hline(img, 5, 26, 26, YEL[0])
    hline(img, 11, 16, 26, YEL[2])
    hline(img, 17, 20, 26, YEL[1])
    hline(img, 11, 20, 27, YEL[0])

    # Two forward-projecting sculpted brass feet (Y = 25..29) showing top planes
    left_foot = [
        "05540",
        "05430",
        "05420",
        "03210",
        "00000",
    ]
    right_foot = [
        "04430",
        "04320",
        "04320",
        "02110",
        "00000",
    ]
    ymap = {str(i): YEL[i] for i in range(6)}
    paint_rows(img, 6, 25, left_foot, ymap)
    paint_rows(img, 21, 25, right_foot, ymap)

    # Three broad sculpted 3D barley seed heads in 3/4 top-down view (Y = 1..12)
    # Left broad seed head (arching upper-left, thick sunlit top crown)
    left_head = [
        ".0.0000......",  # Y=3
        "0.0555540....",  # Y=4
        ".05555540....",  # Y=5 (broad sunlit top plane)
        ".05425430....",  # Y=6
        ".04314320....",  # Y=7
        "..04314310...",  # Y=8
        "...0421320...",  # Y=9
        "....0431320..",  # Y=10
        "......04320..",  # Y=11
        ".......0421..",  # Y=12
    ]
    paint_rows(img, 2, 3, left_head, ymap)

    # Right broad seed head (arching upper-right, top ridge lit, right underside shaded)
    right_head = [
        ".....0000.0.",  # Y=3
        "...0544430.0",  # Y=4
        "..05554430..",  # Y=5 (broad top plane)
        "..04314320..",  # Y=6
        "..04313210..",  # Y=7
        ".04321320...",  # Y=8
        ".0321310....",  # Y=9
        "0321210.....",  # Y=10
        "03210.......",  # Y=11
        "1210........",  # Y=12
    ]
    paint_rows(img, 19, 3, right_head, ymap)

    # Center broad seed head (tall central barley head with deep V-clefts on both sides)
    center_head = [
        "..0..0..",  # Y=1 (barley awn tips)
        ".000000.",  # Y=2
        "05555440",  # Y=3 (sunlit 3/4 top crown)
        "05555440",  # Y=4
        "05424320",  # Y=5
        "05314320",  # Y=6
        "04313210",  # Y=7
        ".042320.",  # Y=8
        ".043210.",  # Y=9
        ".043120.",  # Y=10
        ".043210.",  # Y=11
        ".143211.",  # Y=12
    ]
    paint_rows(img, 12, 1, center_head, ymap)

    # 3D burnished copper-bronze tied waist collar & front knot (Y = 12..16)
    omap = {str(i): ORG[i] for i in range(6)}
    tie_collar = [
        "05400000000430",  # Y=12
        "04355554444320",  # Y=13 (curved 3/4 top rim of tie band)
        "00043054021000",  # Y=14 (central knot framed in dark outline)
        "...00042000...",  # Y=15
        "....030.20....",  # Y=16 (short ribbon tails)
    ]
    paint_rows(img, 9, 12, tie_collar, omap)

    return img


def draw_split_cask_dog_bed():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    WOOD = PAL["wood"]
    DWOOD = PAL["darkwood"]
    STEEL = PAL["steel"]
    RED = PAL["red"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # Ground contact shadow underneath curved half-cask
    draw.polygon([(5, 28), (26, 28), (24, 30), (7, 30)], fill=PAV[0])
    hline(img, 6, 25, 29, PAV[0])
    hline(img, 7, 24, 28, INK[0])
    hline(img, 9, 22, 29, INK[0])

    # Dark-wood cradle chocks keeping the split cask stable on its curved side
    rect(img, 5, 26, 8, 28, DWOOD[0])
    px(img, 6, 26, DWOOD[4])
    px(img, 7, 26, DWOOD[3])
    px(img, 6, 27, DWOOD[3])
    px(img, 7, 27, DWOOD[2])

    rect(img, 23, 26, 26, 28, DWOOD[0])
    px(img, 24, 26, DWOOD[3])
    px(img, 25, 26, DWOOD[2])
    px(img, 24, 27, DWOOD[2])
    px(img, 25, 27, DWOOD[1])

    # Back rim top plane & interior wooden staves of the bilged half-cask
    def y_back(x):
        if 10 <= x <= 21:
            return 5
        if 6 <= x <= 25:
            return 6
        return 7

    for x in range(4, 28):
        yb = y_back(x)
        px(img, x, yb, WOOD[0])
        c1 = WOOD[6] if x < 16 else (WOOD[5] if x < 23 else WOOD[4])
        c2 = WOOD[5] if x < 14 else (WOOD[4] if x < 22 else WOOD[3])
        px(img, x, yb + 1, c1)
        px(img, x, yb + 2, c2)
        if x in (9, 14, 19, 23):
            px(img, x, yb + 1, WOOD[3])
        px(img, x, yb + 3, WOOD[0])
        vline(img, x, yb + 4, 13, WOOD[2] if x < 16 else WOOD[1])

    # Left & right semicircular wooden end-heads (X = 2..5 and X = 26..29)
    vline(img, 2, 12, 19, WOOD[0])
    vline(img, 3, 9, 11, WOOD[0])
    vline(img, 3, 20, 22, WOOD[0])
    vline(img, 3, 12, 15, WOOD[6])
    vline(img, 3, 16, 19, WOOD[5])
    px(img, 4, 7, WOOD[0])
    px(img, 4, 8, WOOD[0])
    vline(img, 4, 9, 15, WOOD[6])
    vline(img, 4, 16, 19, WOOD[5])
    vline(img, 4, 20, 22, WOOD[3])
    px(img, 4, 23, WOOD[0])
    px(img, 4, 24, WOOD[0])
    vline(img, 5, 8, 16, WOOD[0])

    vline(img, 29, 12, 19, WOOD[0])
    vline(img, 28, 9, 11, WOOD[0])
    vline(img, 28, 20, 22, WOOD[0])
    vline(img, 28, 12, 15, WOOD[3])
    vline(img, 28, 16, 19, WOOD[2])
    px(img, 27, 7, WOOD[0])
    px(img, 27, 8, WOOD[0])
    vline(img, 27, 9, 15, WOOD[4])
    vline(img, 27, 16, 19, WOOD[3])
    vline(img, 27, 20, 22, WOOD[1])
    px(img, 27, 23, WOOD[0])
    px(img, 27, 24, WOOD[0])
    vline(img, 26, 8, 16, WOOD[0])

    # Plump red wool cushion tucked inside (X = 5..26, Y = 8..20)
    for x in range(5, 27):
        if x in (5, 26):
            yt = 10
        elif x in (6, 7, 8, 23, 24, 25):
            yt = 9
        else:
            yt = 8
        px(img, x, yt, RED[0])
        for y in range(yt + 1, 20):
            if x == 5 or x == 26:
                c = RED[0]
            elif x == 6:
                c = RED[4] if y < 14 else RED[3]
            elif x >= 24:
                c = RED[1]
            elif x >= 22:
                c = RED[2] if y < 15 else RED[1]
            else:
                if y <= 11 and x <= 17:
                    c = RED[4]
                elif y <= 14 and x <= 14:
                    c = RED[4]
                elif y <= 16:
                    c = RED[3] if x <= 20 else RED[2]
                elif y == 17:
                    # Front bolster catch-light exposed in the low notch
                    c = RED[4] if 11 <= x <= 15 else RED[3]
                elif y == 18:
                    c = RED[3] if x <= 15 else RED[2]
                else:
                    c = RED[2] if x <= 14 else RED[1]
            px(img, x, y, c)
        px(img, x, 20, RED[0])

    # Soft wool fleece highlights & two quilted button tufts on top plane
    for hx, hy in [(8, 9), (9, 9), (10, 9), (14, 9), (15, 9), (7, 11), (8, 11), (13, 11), (17, 10)]:
        px(img, hx, hy, RED[5])
    for fx, fy in [(9, 14), (15, 13), (18, 15), (13, 16)]:
        px(img, fx, fy, RED[4])
    for sx, sy in [(16, 12), (22, 11), (14, 15)]:
        px(img, sx, sy, RED[2])

    # Left button tuft at (11, 13)
    px(img, 11, 13, RED[0])
    px(img, 12, 13, RED[1])
    px(img, 11, 14, RED[2])
    px(img, 10, 13, RED[2])
    px(img, 11, 12, RED[2])
    px(img, 10, 12, RED[5])
    px(img, 12, 12, RED[4])

    # Right button tuft at (20, 13)
    px(img, 20, 13, RED[0])
    px(img, 21, 13, RED[1])
    px(img, 20, 14, RED[1])
    px(img, 19, 13, RED[2])
    px(img, 20, 12, RED[2])
    px(img, 19, 12, RED[4])

    # Front curved exterior barrel staves WITH low central dog-entry notch (X = 11..20)
    def y_bot(x):
        if 11 <= x <= 20:
            return 28
        if 7 <= x <= 24:
            return 27
        if 5 <= x <= 26:
            return 25
        return 24

    for x in range(4, 28):
        yb = y_bot(x)
        if x <= 9:
            # High left stave wing
            px(img, x, 15, WOOD[0])
            px(img, x, 16, WOOD[6] if x >= 6 else WOOD[5])
            px(img, x, 17, WOOD[5])
            y_start = 18
        elif x == 10:
            # Left vertical cheek of the low cut notch
            px(img, 10, 15, WOOD[0])
            vline(img, 10, 16, 21, WOOD[0])
            vline(img, 9, 17, 20, WOOD[5])
            y_start = 22
        elif 11 <= x <= 20:
            # Low central notch sill: red wool bolster sits at Y<=20, cut stave sill top plane at Y=21..22
            px(img, x, 20, RED[0])
            px(img, x, 21, WOOD[6] if x <= 15 else WOOD[5])
            px(img, x, 22, WOOD[5] if x <= 15 else WOOD[4])
            y_start = 23
        elif x == 21:
            # Right inner cut cheek of the low notch (catches top-left light)
            px(img, 21, 15, WOOD[0])
            vline(img, 21, 16, 21, WOOD[0])
            y_start = 22
        else:
            # High right stave wing (with 1px lit cut end-grain at x=22)
            px(img, x, 15, WOOD[0])
            px(img, x, 16, WOOD[5] if x <= 24 else WOOD[4])
            px(img, x, 17, WOOD[4] if x <= 24 else WOOD[3])
            y_start = 18

        # Fill curved front wooden staves down to belly bottom yb
        for y in range(y_start, yb):
            if x == 22 and y <= 20:
                c = WOOD[4]
            else:
                seam1 = yb - 3
                seam2 = yb - 6
                if y == seam1 or y == seam2:
                    c = WOOD[2] if x < 11 else WOOD[1]
                elif y == seam1 + 1:
                    c = WOOD[4] if x < 14 else (WOOD[3] if x < 22 else WOOD[2])
                elif y >= yb - 2:
                    c = WOOD[2] if x < 14 else WOOD[1]
                elif y <= 19:
                    c = WOOD[5] if x < 12 else WOOD[3]
                else:
                    c = WOOD[4] if x < 14 else (WOOD[3] if x < 22 else WOOD[2])
            px(img, x, y, c)
        px(img, x, yb, WOOD[0])

    # Iron barrel hoops strapping left & right ends (outlined in STEEL[0])
    # Back rim hoop crossings
    for hx, c_hi in [(7, STEEL[6]), (24, STEEL[4])]:
        px(img, hx - 1, 6, STEEL[0])
        px(img, hx, 6, STEEL[0])
        px(img, hx + 1, 6, STEEL[0])
        px(img, hx - 1, 7, STEEL[0])
        px(img, hx, 7, c_hi)
        px(img, hx + 1, 7, STEEL[0])
        px(img, hx - 1, 8, STEEL[0])
        px(img, hx, 8, STEEL[4] if hx < 16 else STEEL[3])
        px(img, hx + 1, 8, STEEL[0])

    # Front left curved iron hoop
    for y in range(15, 28):
        cx = 7 if y < 24 else 8
        yb = y_bot(cx)
        if y > yb:
            continue
        px(img, cx - 1, y, STEEL[0])
        px(img, cx + 1, y, STEEL[0])
        if y == 15 or y == yb:
            px(img, cx, y, STEEL[0])
        elif y in (16, 17):
            px(img, cx, y, STEEL[6] if y == 16 else STEEL[5])
        elif y == 20:
            px(img, cx, y, STEEL[6])  # rivet glint
        elif y < 22:
            px(img, cx, y, STEEL[4])
        elif y < 25:
            px(img, cx, y, STEEL[3])
        else:
            px(img, cx, y, STEEL[1])

    # Front right curved iron hoop
    for y in range(15, 28):
        cx = 24 if y < 24 else 23
        yb = y_bot(cx)
        if y > yb:
            continue
        px(img, cx - 1, y, STEEL[0])
        px(img, cx + 1, y, STEEL[0])
        if y == 15 or y == yb:
            px(img, cx, y, STEEL[0])
        elif y in (16, 17):
            px(img, cx, y, STEEL[5] if y == 16 else STEEL[4])
        elif y == 20:
            px(img, cx, y, STEEL[5])  # rivet glint
        elif y < 22:
            px(img, cx, y, STEEL[3])
        elif y < 25:
            px(img, cx, y, STEEL[2])
        else:
            px(img, cx, y, STEEL[1])

    return img


def draw_pickle_fork_caddy():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    BLUE = PAL["blue"]
    NAVY = PAL["navy"]
    STEEL = PAL["steel"]
    CEDAR = PAL["cedar"]
    INK = PAL["ink"]
    PAV = PAL["pavement"]

    # Ground contact shadow beneath squat wooden caddy (X = 3..27)
    draw.rectangle([4, 29, 27, 30], fill=PAV[0])
    hline(img, 6, 24, 29, INK[0])
    hline(img, 9, 21, 28, INK[0])

    # Squat blue wooden caddy — 3/4 top plane & open interior wells (X = 3..27, Y = 17..22)
    hline(img, 4, 26, 17, BLUE[0])
    px(img, 3, 18, BLUE[0])
    hline(img, 4, 15, 18, BLUE[5])
    hline(img, 16, 26, 18, BLUE[4])
    px(img, 27, 18, BLUE[0])

    for y in range(19, 22):
        # Left & right thick wooden side rims (top plane visible)
        px(img, 3, y, BLUE[0])
        px(img, 4, y, BLUE[5])
        px(img, 5, y, BLUE[4])

        px(img, 25, y, BLUE[4])
        px(img, 26, y, BLUE[3])
        px(img, 27, y, BLUE[0])

        # Open dark interior compartment troughs
        for x in range(6, 25):
            px(img, x, y, BLUE[1] if y == 19 else NAVY[0])

    # Front rim top plane of squat caddy (Y = 22)
    px(img, 3, 22, BLUE[0])
    hline(img, 4, 15, 22, BLUE[5])
    hline(img, 16, 26, 22, BLUE[4])
    px(img, 27, 22, BLUE[0])

    # Squat blue wooden caddy — front carpenter face with recessed panel & bracket feet (Y = 23..29)
    px(img, 3, 23, BLUE[0])
    hline(img, 4, 15, 23, BLUE[3])
    hline(img, 16, 26, 23, BLUE[2])
    px(img, 27, 23, BLUE[0])

    for y in range(24, 28):
        px(img, 3, y, BLUE[0])
        px(img, 4, y, BLUE[4])
        px(img, 5, y, BLUE[3])
        px(img, 25, y, BLUE[2])
        px(img, 26, y, BLUE[1])
        px(img, 27, y, BLUE[0])

    # Recessed front panel (X = 6..24, Y = 24..27)
    hline(img, 6, 24, 24, BLUE[1])
    hline(img, 6, 15, 25, BLUE[3])
    hline(img, 16, 24, 25, BLUE[2])
    hline(img, 6, 13, 26, BLUE[3])
    hline(img, 14, 24, 26, BLUE[2])
    hline(img, 6, 16, 27, BLUE[4])
    hline(img, 17, 24, 27, BLUE[3])

    # Base rail & squat corner bracket feet (Y = 28..29)
    px(img, 3, 28, BLUE[0])
    hline(img, 4, 8, 28, BLUE[2])
    hline(img, 9, 21, 28, BLUE[0])
    hline(img, 22, 26, 28, BLUE[1])
    px(img, 27, 28, BLUE[0])

    hline(img, 3, 8, 29, BLUE[0])
    hline(img, 22, 27, 29, BLUE[0])

    smap = {str(i): STEEL[i] for i in range(7)}

    # Center broad two-pronged pickle fork (tines upright at Y = 1..10, stem passing behind loop)
    center_fork_head = [
        ".0.....0.",  # Y=1
        "060...050",  # Y=2
        "060...050",  # Y=3
        "060...050",  # Y=4
        "050...040",  # Y=5
        "0540.0440",  # Y=6
        "055404430",  # Y=7
        ".0554430.",  # Y=8
        "..05430..",  # Y=9
        "...040...",  # Y=10
    ]
    paint_rows(img, 11, 1, center_fork_head, smap)

    # Shaded center fork shaft & cedar handle ferrule behind the open carrying loop hole
    for y in range(14, 18):
        px(img, 14, y, STEEL[0])
        px(img, 15, y, STEEL[2])
        px(img, 16, y, STEEL[0])
    px(img, 14, 18, CEDAR[0])
    px(img, 15, 18, CEDAR[3])
    px(img, 16, 18, CEDAR[0])

    # High central carrying loop (X = 9..21, Y = 11..20) rising from central divider
    bmap = {str(i): BLUE[i] for i in range(6)}
    carrying_loop = [
        ".00000000000.",  # Y=11 (top arch outline)
        "0555555444440",  # Y=12 (3/4 top plane of arched loop)
        "0444443333320",  # Y=13 (front face of top arch)
        "0400000000020",  # Y=14 (inner ceiling of finger hole)
        "040.......030",  # Y=15 (7px wide open loop window X=12..18)
        "040.......030",  # Y=16
        "040.......020",  # Y=17
        "030.......020",  # Y=18
        "0430000000320",  # Y=19 (base of loop)
        "0555555444440",  # Y=20 (top plane of central divider plank)
    ]
    paint_rows(img, 9, 11, carrying_loop, bmap)

    # Left splayed broad two-pronged pickle fork (X = 1..9, Y = 3..16)
    left_fork = [
        "...00....",  # Y=3
        "...060...",  # Y=4
        "00..060..",  # Y=5
        "060..050.",  # Y=6
        ".060..050",  # Y=7
        "..0600540",  # Y=8
        "...055430",  # Y=9
        "....0540.",  # Y=10
        "....0530.",  # Y=11
        "....040..",  # Y=12
        "....040..",  # Y=13
        "....040..",  # Y=14
        "....030..",  # Y=15
        ".....030.",  # Y=16
    ]
    paint_rows(img, 1, 3, left_fork, smap)

    # Turned cedar handle ferrule emerging from left open caddy well (Y = 17..20)
    for y in range(17, 21):
        px(img, 6, y, CEDAR[0])
        px(img, 7, y, CEDAR[5] if y <= 18 else CEDAR[4])
        px(img, 8, y, CEDAR[3] if y <= 18 else CEDAR[2])
        if y <= 18:
            px(img, 9, y, CEDAR[0])

    # Right splayed broad two-pronged pickle fork (X = 21..29, Y = 3..16)
    right_fork = [
        "....00...",  # Y=3
        "...050...",  # Y=4
        "..050..00",  # Y=5
        ".050..040",  # Y=6
        "050..040.",  # Y=7
        "0540040..",  # Y=8
        "054330...",  # Y=9
        ".0430....",  # Y=10
        ".0420....",  # Y=11
        "..030....",  # Y=12
        "..030....",  # Y=13
        "..030....",  # Y=14
        "..020....",  # Y=15
        ".020.....",  # Y=16
    ]
    paint_rows(img, 21, 3, right_fork, smap)

    # Turned cedar handle ferrule emerging from right open caddy well (Y = 17..20)
    for y in range(17, 21):
        if y <= 18:
            px(img, 21, y, CEDAR[0])
        px(img, 22, y, CEDAR[4] if y <= 18 else CEDAR[3])
        px(img, 23, y, CEDAR[2] if y <= 18 else CEDAR[1])
        px(img, 24, y, CEDAR[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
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
                    f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-supper-bellows-screen": draw_supper_bellows_screen(),
        "fa-split-cask-dog-bed": draw_split_cask_dog_bed(),
        "fa-pickle-fork-caddy": draw_pickle_fork_caddy(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()