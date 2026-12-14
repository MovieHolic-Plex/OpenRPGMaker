import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def pset(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hspan(img, x0, x1, y, col):
    for x in range(x0, x1 + 1):
        pset(img, x, y, col)


def vspan(img, x, y0, y1, col):
    for y in range(y0, y1 + 1):
        pset(img, x, y, col)


def frect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def draw_ellipse_shadow(img, cx, cy, rx, ry, outer_col, inner_col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.55:
                pset(img, x, y, inner_col)
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    pset(img, x, y, outer_col)


def draw_peaked_slipper_rack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    yl = PAL["yellow"]
    cha = PAL["cha"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Contact shadow under feet, low rack apron, and projecting tassels
    draw_ellipse_shadow(img, 15.5, 26.2, 13.8, 2.6, pav[0], ink[0])
    hspan(img, 2, 6, 27, ink[0])
    hspan(img, 25, 29, 27, ink[0])
    hspan(img, 8, 12, 29, pav[0])
    hspan(img, 19, 23, 29, pav[0])
    hspan(img, 9, 11, 28, ink[0])
    hspan(img, 20, 22, 28, ink[0])

    # Red lacquer rack: back elevated crossbar (y=4..8, x=4..27)
    hspan(img, 4, 27, 4, red[0])
    for x in range(5, 27):
        top_c = red[5] if x < 12 else (red[4] if x < 20 else red[3])
        front_c = red[3] if x < 16 else red[2]
        pset(img, x, 5, top_c)
        pset(img, x, 6, front_c)
        pset(img, x, 7, red[1])

    # Slanted red lacquer display deck (y=8..18, x=5..26)
    for y in range(8, 19):
        for x in range(5, 27):
            if y in (12, 16):
                c = red[1]
            elif y >= 17:
                c = red[1] if x > 14 else red[2]
            else:
                c = red[3] if x < 13 else (red[2] if x < 22 else red[1])
            pset(img, x, y, c)

    # Lower red lacquer scalloped apron beneath dark front rail (y=22..23)
    for x in range(5, 27):
        c22 = red[2] if x < 14 else red[1]
        pset(img, x, 22, c22)
        pset(img, x, 23, red[0])
    pset(img, 5, 24, red[0])
    pset(img, 6, 24, red[0])
    pset(img, 25, 24, red[0])
    pset(img, 26, 24, red[0])

    # Left red lacquer side cheek & squat foot (x=2..5, y=4..26)
    vspan(img, 2, 5, 25, red[0])
    pset(img, 3, 4, red[0])
    pset(img, 4, 4, red[0])
    pset(img, 3, 5, red[5])
    pset(img, 4, 5, red[4])
    for y in range(6, 19):
        pset(img, 3, y, red[4] if y < 14 else red[3])
        pset(img, 4, y, red[2] if y < 15 else red[1])
    # Left front squat foot (x=2..5, y=22..26)
    for y in range(22, 26):
        pset(img, 3, y, red[4] if y < 25 else red[3])
        pset(img, 4, y, red[3] if y < 25 else red[2])
        pset(img, 5, y, red[0] if y >= 24 else red[1])
    hspan(img, 3, 4, 26, red[0])

    # Right red lacquer side cheek & squat foot (x=26..29, y=4..26)
    vspan(img, 29, 5, 25, red[0])
    pset(img, 27, 4, red[0])
    pset(img, 28, 4, red[0])
    pset(img, 27, 5, red[3])
    pset(img, 28, 5, red[4])
    for y in range(6, 19):
        pset(img, 27, y, red[1])
        pset(img, 28, y, red[3] if y < 13 else red[2])
    # Right front squat foot (x=26..29, y=22..26)
    for y in range(22, 26):
        pset(img, 26, y, red[0] if y >= 24 else red[1])
        pset(img, 27, y, red[3] if y < 24 else red[2])
        pset(img, 28, y, red[2] if y < 24 else red[1])
    hspan(img, 27, 28, 26, red[0])

    # Dark front rail across the rack (x=3..28, y=19..21)
    hspan(img, 3, 28, 18, dw[0])
    for x in range(3, 29):
        if x in (3, 28):
            pset(img, x, 19, dw[0])
            pset(img, x, 20, dw[0])
        else:
            top_c = dw[5] if x < 11 else (dw[4] if x < 21 else dw[3])
            mid_c = dw[3] if x < 14 else (dw[2] if x < 23 else dw[1])
            pset(img, x, 19, top_c)
            pset(img, x, 20, mid_c)
        pset(img, x, 21, dw[0])

    # Cast shadows of slippers on red deck and dark rail
    for sx in (15, 26):
        for sy in range(9, 18):
            pset(img, sx, sy, red[0] if sy > 13 else red[1])
        pset(img, sx, 19, dw[1])
        pset(img, sx, 20, dw[0])

    # Draw two large cream ceremonial slippers toe-first (x0=6 and x0=17, width 9 each)
    def draw_slipper(x0, is_right):
        s = -1 if is_right else 0

        # Heel back collar (y=6..7)
        hspan(img, x0 + 2, x0 + 6, 6, cr[0])
        pset(img, x0 + 1, 7, cr[0])
        pset(img, x0 + 2, 7, cr[6 + s])
        pset(img, x0 + 3, 7, cr[5])
        pset(img, x0 + 4, 7, cr[5 + s])
        pset(img, x0 + 5, 7, cr[4 + s])
        pset(img, x0 + 6, 7, cr[3 + s])
        pset(img, x0 + 7, 7, cr[0])

        # Open hollow foot cavity in 3/4 top-down view (y=8..11)
        for y in range(8, 12):
            pset(img, x0 + 1, y, cr[0])
            pset(img, x0 + 7, y, cr[0])
            pset(img, x0 + 2, y, cr[6 + s] if y < 10 else cr[5 + s])
            pset(img, x0 + 6, y, cr[3 + s] if y < 10 else cr[2])
            for dx in (3, 4, 5):
                if y == 8:
                    ic = cha[1]
                elif y == 11:
                    ic = cha[0]
                else:
                    ic = cha[3] if dx == 3 else (cha[2] if dx == 4 else cha[1])
                pset(img, x0 + dx, y, ic)

        # Transition arch into wide ceremonial vamp (y=12..15)
        for y in range(12, 16):
            pset(img, x0 + 0, y, cr[0])
            pset(img, x0 + 8, y, cr[0])
            if y == 12:
                cols = [cr[5], cr[6 + s], cr[5], cr[4], cr[4 + s], cr[3], cr[2]]
            elif y == 13:
                cols = [cr[5], cr[6], cr[6 + s], cr[5], cr[4], cr[3], cr[2 + s]]
            elif y == 14:
                cols = [cr[5 + s], cr[5], cr[6], yl[4], cr[4], cr[3 + s], cr[1]]
            else:
                cols = [cr[4], cr[5 + s], yl[5], cr[5], yl[3], cr[2], cr[1]]
            for i, col in enumerate(cols):
                pset(img, x0 + 1 + i, y, col)

        # Concave saddle dip behind the upward curling peak (y=16)
        pset(img, x0 + 0, 16, cr[0])
        pset(img, x0 + 1, 16, cr[4])
        pset(img, x0 + 2, 16, cr[2])
        pset(img, x0 + 3, 16, cr[1])
        pset(img, x0 + 4, 16, cr[1])
        pset(img, x0 + 5, 16, cr[1])
        pset(img, x0 + 6, 16, cr[2])
        pset(img, x0 + 7, 16, cr[1])
        pset(img, x0 + 8, 16, cr[0])

        # High curling peaked toe rising out of saddle and projecting beyond dark front rail (y=17..23)
        # y=17: curled horn tip rises up overlapping the saddle crease
        pset(img, x0 + 0, 17, cr[0])
        pset(img, x0 + 1, 17, cr[4 + s])
        pset(img, x0 + 2, 17, cr[1])
        pset(img, x0 + 3, 17, cr[6])
        pset(img, x0 + 4, 17, cr[6])
        pset(img, x0 + 5, 17, cr[4])
        pset(img, x0 + 6, 17, cr[1])
        pset(img, x0 + 7, 17, cr[1])
        pset(img, x0 + 8, 17, cr[0])

        # y=18: upper neck of curl
        pset(img, x0 + 1, 18, cr[0])
        pset(img, x0 + 2, 18, cr[2])
        pset(img, x0 + 3, 18, cr[6])
        pset(img, x0 + 4, 18, cr[6 + s])
        pset(img, x0 + 5, 18, cr[4])
        pset(img, x0 + 6, 18, cr[1])
        pset(img, x0 + 7, 18, cr[0])

        # y=19..21: sweeping out across and over the dark front rail
        row_19 = [cr[0], cr[5], cr[6], cr[5], cr[4 + s], cr[2], cr[0]]
        row_20 = [cr[0], cr[5 + s], cr[5], cr[5 + s], cr[3], cr[1], cr[0]]
        row_21 = [cr[0], cr[4], cr[4], cr[3], cr[2], cr[1], cr[0]]
        for i, c in enumerate(row_19):
            pset(img, x0 + 1 + i, 19, c)
        for i, c in enumerate(row_20):
            pset(img, x0 + 1 + i, 20, c)
        for i, c in enumerate(row_21):
            pset(img, x0 + 1 + i, 21, c)

        # y=22..23: prow projecting beyond dark front rail
        pset(img, x0 + 2, 22, cr[0])
        pset(img, x0 + 3, 22, cr[3])
        pset(img, x0 + 4, 22, cr[4 + s])
        pset(img, x0 + 5, 22, cr[2])
        pset(img, x0 + 6, 22, cr[0])

        pset(img, x0 + 3, 23, cr[0])
        pset(img, x0 + 5, 23, cr[0])

        # Gold tassel hanging from projecting curled toe (y=23..28)
        pset(img, x0 + 4, 23, yl[5])

        pset(img, x0 + 2, 24, yl[0])
        pset(img, x0 + 3, 24, yl[5])
        pset(img, x0 + 4, 24, yl[4])
        pset(img, x0 + 5, 24, yl[3])
        pset(img, x0 + 6, 24, yl[0])

        pset(img, x0 + 2, 25, yl[0])
        pset(img, x0 + 3, 25, yl[5])
        pset(img, x0 + 4, 25, yl[4])
        pset(img, x0 + 5, 25, yl[2])
        pset(img, x0 + 6, 25, yl[0])

        pset(img, x0 + 2, 26, yl[0])
        pset(img, x0 + 3, 26, yl[4])
        pset(img, x0 + 4, 26, yl[3])
        pset(img, x0 + 5, 26, yl[2])
        pset(img, x0 + 6, 26, yl[0])

        pset(img, x0 + 2, 27, yl[0])
        pset(img, x0 + 3, 27, yl[4])
        pset(img, x0 + 4, 27, yl[0])
        pset(img, x0 + 5, 27, yl[2])
        pset(img, x0 + 6, 27, yl[0])

        pset(img, x0 + 3, 28, yl[0])
        pset(img, x0 + 5, 28, yl[0])

    draw_slipper(6, False)
    draw_slipper(17, True)
    return img


def draw_waterfall_censer():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    bl = PAL["blue"]
    wh = PAL["white"]
    kr = PAL["kuro"]
    cha = PAL["cha"]
    org = PAL["orange"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Soft contact shadow beneath bowl and front waterfall base
    draw_ellipse_shadow(img, 15.5, 25.0, 12.2, 3.8, pav[0], ink[0])
    draw_ellipse_shadow(img, 15.5, 27.2, 9.2, 2.4, pav[0], ink[0])

    # Dark glazed ceramic / kuro pedestal & front catch-basin base (y=20..28)
    base_mask = [[False] * 32 for _ in range(32)]
    for y in range(20, 29):
        for x in range(5, 27):
            dx = x - 15.5
            in_back = ((dx / 9.8) ** 2 + ((y - 22.0) / 3.2) ** 2) <= 1.0
            in_front = ((dx / 8.8) ** 2 + ((y - 25.8) / 2.8) ** 2) <= 1.0
            if in_back or in_front:
                base_mask[y][x] = True

    for y in range(20, 29):
        for x in range(5, 27):
            if not base_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and base_mask[ny][nx]):
                    is_edge = True
                    break
            if is_edge:
                pset(img, x, y, kr[0])
            else:
                dx = x - 15.5
                c = kr[4] if dx < -4 else (kr[3] if dx < 1 else (kr[2] if dx < 5 else kr[1]))
                pset(img, x, y, c)

    # Low blue-glazed incense bowl silhouette (y=4..21, x=3..28)
    bowl_mask = [[False] * 32 for _ in range(32)]
    for y in range(4, 22):
        for x in range(3, 29):
            dx = x - 15.5
            if y <= 9:
                if (dx / 11.6) ** 2 + ((y - 9.0) / 5.0) ** 2 <= 1.0:
                    bowl_mask[y][x] = True
            else:
                # Plump glazed belly curving inward to base
                u = (y - 9.0) / 12.0
                rx = 11.6 + 1.3 * math.sin(u * math.pi * 0.7) - 3.6 * (u ** 2.1)
                y_bot = 17.5 + 4.0 * math.sqrt(max(0.0, 1.0 - min(1.0, (dx / 12.6) ** 2)))
                if abs(dx) <= rx and y <= y_bot:
                    bowl_mask[y][x] = True

    for y in range(4, 22):
        for x in range(3, 29):
            if not bowl_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < 32 and 0 <= ny < 32 and bowl_mask[ny][nx]):
                    is_edge = True
                    break
            dx = x - 15.5
            # Top rim ellipse calculations
            rim_d = (dx / 11.6) ** 2 + ((y - 9.0) / 5.0) ** 2
            cav_d = (dx / 8.8) ** 2 + ((y - 9.2) / 3.5) ** 2

            if is_edge:
                pset(img, x, y, bl[0])
            elif cav_d <= 1.0 and y <= 13:
                # Inside hollow of the incense bowl
                in_edge = ((dx / 8.8) ** 2 + (((y - 1) - 9.2) / 3.5) ** 2) > 1.0
                if in_edge and y <= 8:
                    pset(img, x, y, bl[0])
                elif y <= 9:
                    # Interior glazed wall (top-left light illuminates right interior wall)
                    ic = bl[1] if dx < -1 else (bl[2] if dx < 4 else bl[3])
                    pset(img, x, y, ic)
                else:
                    pset(img, x, y, bl[1])
            elif rim_d <= 1.05 and y <= 14:
                # Thick glazed top rim
                if dx < -2 and y <= 11:
                    c = bl[5] if (dx < -4 and y <= 9) else bl[4]
                elif dx < 4:
                    c = bl[4] if y <= 7 else bl[3]
                else:
                    c = bl[3] if y <= 9 else bl[2]
                pset(img, x, y, c)
            else:
                # Exterior glazed belly with specular highlight on front-left bulge
                if -10.0 <= dx <= -6.0 and 11 <= y <= 16:
                    c = bl[5] if (-9.0 <= dx <= -7.0 and 12 <= y <= 15) else bl[4]
                elif dx < -3.0:
                    c = bl[4] if y < 19 else bl[3]
                elif dx < 2.5:
                    c = bl[3] if y < 19 else bl[2]
                elif dx < 7.5:
                    c = bl[2] if y < 18 else bl[1]
                else:
                    c = bl[1]
                if y >= 20:
                    c = bl[1]
                pset(img, x, y, c)

    # Pooled backflow white smoke inside the bowl floor (y=9..12, x=8..23)
    for y in range(9, 13):
        for x in range(8, 24):
            dx = x - 15.5
            if (dx / 8.2) ** 2 + ((y - 10.3) / 2.5) ** 2 <= 1.0:
                if y == 9 and abs(dx) > 5:
                    c = wh[2]
                elif dx < -2:
                    c = wh[6] if y >= 10 else wh[5]
                elif dx < 3:
                    c = wh[5] if y >= 10 else wh[4]
                else:
                    c = wh[4] if y == 11 else wh[3]
                pset(img, x, y, c)

    # Small glowing backflow incense cone at back-center of bowl (x=14..17, y=5..9)
    hspan(img, 14, 17, 9, wh[4])
    pset(img, 14, 8, cha[0])
    pset(img, 15, 8, cha[4])
    pset(img, 16, 8, cha[2])
    pset(img, 17, 8, cha[0])
    pset(img, 14, 7, cha[0])
    pset(img, 15, 7, cha[3])
    pset(img, 16, 7, cha[1])
    pset(img, 17, 7, cha[0])
    pset(img, 15, 6, org[4])
    pset(img, 16, 6, org[2])
    pset(img, 15, 5, org[5])
    pset(img, 16, 5, org[0])

    # Crescent cut carved into front rim (x=11..20, y=12..15)
    # Left and right glazed horns framing the crescent cutout
    pset(img, 11, 13, bl[5])
    pset(img, 11, 14, bl[4])
    pset(img, 12, 13, bl[0])
    pset(img, 12, 14, bl[0])
    pset(img, 19, 13, bl[0])
    pset(img, 19, 14, bl[0])
    pset(img, 20, 13, bl[3])
    pset(img, 20, 14, bl[2])

    # Two broad blue-glazed ceramic lips stepping down the front face
    # Lip 1 (Upper broad ceramic lip: x=9..22, y=15..19)
    for y in range(15, 20):
        x_lo = 10 if y in (15, 19) else 9
        x_hi = 21 if y in (15, 19) else 22
        for x in range(x_lo, x_hi + 1):
            if y in (15, 19) or x in (x_lo, x_hi):
                pset(img, x, y, bl[0])
            else:
                dx = x - 15.5
                if y == 16:
                    c = bl[5] if dx < -2 else (bl[4] if dx < 2 else bl[3])
                elif y == 17:
                    c = bl[4] if dx < -1 else (bl[3] if dx < 3 else bl[2])
                else:
                    c = bl[3] if dx < -1 else (bl[2] if dx < 3 else bl[1])
                pset(img, x, y, c)

    # Lip 2 (Lower broader ceramic lip: x=7..24, y=19..23)
    for y in range(19, 24):
        x_lo = 8 if y in (19, 23) else 7
        x_hi = 23 if y in (19, 23) else 24
        for x in range(x_lo, x_hi + 1):
            if y in (19, 23) or x in (x_lo, x_hi):
                pset(img, x, y, bl[0])
            else:
                dx = x - 15.5
                if y == 20:
                    c = bl[5] if dx < -3 else (bl[4] if dx < 2 else bl[3])
                elif y == 21:
                    c = bl[4] if dx < -2 else (bl[3] if dx < 3 else bl[2])
                else:
                    c = bl[3] if dx < -2 else (bl[2] if dx < 3 else bl[1])
                pset(img, x, y, c)

    # Ribbon of white smoke spilling through crescent cut, down both ceramic lips, to base
    # 1. Crest pouring through crescent notch (y=12..15, x=13..18)
    for y in range(12, 16):
        for x in range(13, 19):
            if x in (13, 18) and y >= 14:
                c = wh[1] if x == 13 else wh[0]
            elif y in (12, 13):
                c = wh[6] if x <= 16 else wh[5]
            else:
                c = wh[5] if x in (14, 15) else (wh[4] if x == 16 else wh[3])
            pset(img, x, y, c)

    # 2. Spreading over Upper Ceramic Lip 1 (y=16..18, x=12..19 -> leaves x=9..11 & x=20..22 blue!)
    for y in range(16, 19):
        for x in range(12, 20):
            if x == 12:
                c = wh[1] if y < 18 else wh[0]
            elif x == 19:
                c = wh[0]
            elif y == 16:
                c = wh[6] if x <= 16 else wh[5]
            elif y == 17:
                c = wh[6] if x <= 15 else (wh[5] if x <= 17 else wh[4])
            else:
                c = wh[5] if x in (14, 15) else (wh[4] if x <= 16 else wh[3])
            pset(img, x, y, c)

    # Step drop from Lip 1 onto Lip 2 (y=19, x=13..18)
    pset(img, 13, 19, wh[1])
    pset(img, 14, 19, wh[5])
    pset(img, 15, 19, wh[4])
    pset(img, 16, 19, wh[3])
    pset(img, 17, 19, wh[2])
    pset(img, 18, 19, wh[0])

    # 3. Spreading wider over Lower Ceramic Lip 2 (y=20..22, x=11..20 -> leaves x=7..10 & x=21..24 blue!)
    for y in range(20, 23):
        for x in range(11, 21):
            if x == 11:
                c = wh[1] if y < 22 else wh[0]
            elif x == 20:
                c = wh[0]
            elif y == 20:
                c = wh[6] if x <= 16 else wh[5]
            elif y == 21:
                c = wh[6] if x <= 15 else (wh[5] if x <= 17 else wh[4])
            else:
                c = wh[5] if x in (13, 14, 15) else (wh[4] if x <= 17 else wh[3])
            pset(img, x, y, c)

    # Second drop from Lip 2 to the base catch-basin (y=23..24, x=12..19)
    for y in (23, 24):
        pset(img, 12, y, wh[0])
        pset(img, 13, y, wh[4] if y == 23 else wh[5])
        pset(img, 14, y, wh[5] if y == 23 else wh[6])
        pset(img, 15, y, wh[4] if y == 23 else wh[5])
        pset(img, 16, y, wh[3] if y == 23 else wh[4])
        pset(img, 17, y, wh[3])
        pset(img, 18, y, wh[2])
        pset(img, 19, y, wh[0])

    # 4. Billowy white smoke pool settling in the base catch-basin (y=24..27, x=10..21)
    pool_rows = {
        24: (11, 20, [wh[0], wh[5], wh[6], wh[6], wh[5], wh[5], wh[4], wh[3], wh[2], wh[0]]),
        25: (10, 21, [wh[0], wh[5], wh[6], wh[6], wh[6], wh[5], wh[5], wh[4], wh[4], wh[3], wh[2], wh[0]]),
        26: (10, 21, [wh[0], wh[3], wh[5], wh[5], wh[4], wh[4], wh[3], wh[3], wh[2], wh[2], wh[1], wh[0]]),
        27: (11, 20, [wh[0], wh[0], wh[0], wh[0], wh[0], wh[0], wh[0], wh[0], wh[0], wh[0]]),
    }
    for y, (x0, x1, cols) in pool_rows.items():
        for i, col in enumerate(cols):
            pset(img, x0 + i, y, col)

    return img


def compute_cone_layer(cx, y_peak, yc, rx, ry):
    mask = [[False] * 32 for _ in range(32)]
    surf = [[None] * 32 for _ in range(32)]
    steps = 220
    for k in range(steps + 1):
        t = k / float(steps)
        yc_t = y_peak + t * (yc - y_peak)
        a = max(0.85, t * rx)
        b = max(0.65, t * ry)
        y_min = max(0, int(math.floor(yc_t - b - 1)))
        y_max = min(31, int(math.ceil(yc_t + b + 1)))
        x_min = max(0, int(math.floor(cx - a - 1)))
        x_max = min(31, int(math.ceil(cx + a + 1)))
        for y in range(y_min, y_max + 1):
            dy_n = (y - yc_t) / b
            if abs(dy_n) > 1.0:
                continue
            for x in range(x_min, x_max + 1):
                dx_n = (x - cx) / a
                if dx_n * dx_n + dy_n * dy_n <= 1.0:
                    mask[y][x] = True
                    # Smallest t hits the camera-facing front surface of the 3/4 cone
                    if surf[y][x] is None:
                        surf[y][x] = (t, dx_n, dy_n)
    return mask, surf


def draw_pilgrim_hat_stack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    st = PAL["straw"]
    red = PAL["red"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # Ground contact shadow under the two squat feet and stand
    draw_ellipse_shadow(img, 15.5, 27.6, 11.2, 2.2, pav[0], ink[0])
    frect(img, 6, 27, 11, 28, ink[0])
    frect(img, 20, 27, 25, 28, ink[0])

    # Low red lacquer stand & two squat feet visible beneath the widest hat (y=21..28)
    # Upper curved red stand apron / cradle rail (x=6..25, y=21..25)
    for x in range(6, 26):
        dx = abs(x - 15.5)
        y_bot = 25 if dx < 5.0 else 24
        for y in range(21, y_bot + 1):
            if x in (6, 25) or y == y_bot:
                pset(img, x, y, red[0])
            elif y <= 22:
                pset(img, x, y, red[1])
            else:
                c = red[4] if x < 12 else (red[3] if x < 19 else red[2])
                pset(img, x, y, c)

    # Left squat foot (x=6..11, y=24..28)
    for y in range(24, 29):
        for x in range(6, 12):
            if y == 28:
                if 7 <= x <= 10:
                    pset(img, x, y, red[0])
            elif x in (6, 11):
                pset(img, x, y, red[0])
            elif y == 24:
                c = red[3] if x <= 8 else red[2]
                pset(img, x, y, c)
            else:
                if x == 7 and y == 25:
                    c = red[5]
                elif x <= 8:
                    c = red[4]
                elif x == 9:
                    c = red[3]
                else:
                    c = red[2]
                pset(img, x, y, c)

    # Right squat foot (x=20..25, y=24..28)
    for y in range(24, 29):
        for x in range(20, 26):
            if y == 28:
                if 21 <= x <= 24:
                    pset(img, x, y, red[0])
            elif x in (20, 25):
                pset(img, x, y, red[0])
            elif y == 24:
                c = red[2] if x <= 22 else red[1]
                pset(img, x, y, c)
            else:
                c = red[3] if x <= 21 else (red[2] if x <= 23 else red[1])
                pset(img, x, y, c)

    # Three broad conical pilgrim hats nested point-up (drawn bottom-widest to top)
    hats = [
        # (y_peak, yc, rx, ry, is_top)
        (9.5, 18.0, 12.5, 4.2, False),  # Bottom widest hat: x=3..28 (width 26), front brim y=22
        (5.8, 14.0, 11.5, 4.2, False),  # Middle hat: x=4..27 (width 24), front brim y=18
        (2.2, 10.0, 10.5, 4.2, True),   # Top point-up hat: x=5..26 (width 22), peak y=2, front brim y=14
    ]

    rendered_masks = []
    for idx, (y_peak, yc, rx, ry, is_top) in enumerate(hats):
        mask, surf = compute_cone_layer(15.5, y_peak, yc, rx, ry)

        # Cast crisp brim shadow from this hat onto the lower hat before painting this hat
        if idx > 0:
            prev_mask = rendered_masks[-1]
            for y in range(1, 31):
                for x in range(1, 31):
                    if not mask[y][x] and prev_mask[y][x]:
                        # Check if not an outline pixel of previous hat
                        prev_edge = any(
                            not prev_mask[ny][nx]
                            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
                        )
                        if not prev_edge:
                            if mask[y - 1][x]:
                                pset(img, x, y, st[1])
                            elif y >= 2 and mask[y - 2][x] and x > 16:
                                pset(img, x, y, st[1])

        # Also cast shadow from bottom widest hat onto top of the red stand
        if idx == 0:
            for y in range(21, 25):
                for x in range(7, 25):
                    if not mask[y][x] and mask[y - 1][x]:
                        cur = img.getpixel((x, y))
                        if cur[3] == 255 and cur != red[0]:
                            pset(img, x, y, red[1])

        # Paint current conical straw hat
        for y in range(32):
            for x in range(32):
                if not mask[y][x]:
                    continue
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if not (0 <= nx < 32 and 0 <= ny < 32 and mask[ny][nx]):
                        is_edge = True
                        break
                if is_edge:
                    pset(img, x, y, st[0])
                    continue

                t, cos_th, sin_th = surf[y][x]
                # Top-left directional light across 3D conical slope
                light = -0.68 * cos_th + 0.20 * (1.0 - t) + 0.14 * sin_th

                # Radial woven straw rib modulation
                ang = math.atan2(sin_th, cos_th)
                rib = int(round(ang * 5.5)) % 2

                if light > 0.44:
                    si = 5 if (rib == 0 or t > 0.82) else 4
                elif light > 0.16:
                    si = 4 if rib == 0 else 3
                elif light > -0.14:
                    si = 3 if rib == 0 else 2
                elif light > -0.42:
                    si = 2
                else:
                    si = 1

                # Bound bamboo outer brim highlight along each staggered hat rim
                if t >= 0.83 and sin_th > -0.15:
                    si = min(5, si + 1)

                # Traditional concentric woven bamboo binding rings on the exposed top cone
                if is_top:
                    if 0.24 <= t <= 0.31 or 0.54 <= t <= 0.61:
                        if (x + y) % 2 == 0 and cos_th < 0.2:
                            si = min(5, si + 1)
                        else:
                            si = max(1, si - 1)

                pset(img, x, y, st[si])

        rendered_masks.append(mask)

    # Crisp hand-tuned apex knot on top point-up pilgrim hat
    pset(img, 15, 2, st[0])
    pset(img, 16, 2, st[0])
    pset(img, 14, 3, st[0])
    pset(img, 15, 3, st[5])
    pset(img, 16, 3, st[3])
    pset(img, 17, 3, st[0])

    return img


def validate_sprite(name, img):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{name}: expected (32, 32), got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{name}: unauthorized RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite is completely empty")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-temple-peaked-slipper-rack": draw_peaked_slipper_rack(),
        "fa-temple-waterfall-censer": draw_waterfall_censer(),
        "fa-temple-pilgrim-hat-stack": draw_pilgrim_hat_stack(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()