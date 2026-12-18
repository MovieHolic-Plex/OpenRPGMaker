import sys
import os
import math
import random
from pathlib import Path
from PIL import Image

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(img, x, y, col)


def oval_fill(img, cx, cy, rx, ry, col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            dx = (x - cx) / max(0.5, rx)
            dy = (y - cy) / max(0.5, ry)
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


def verify_and_save(img, out_path):
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x},{y}) in {out_path}")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} not in palette at ({x},{y}) in {out_path}")
    img.save(out_path, "PNG")


def draw_squash_sack():
    """
    fa-split-winter-squash-sack (32x32):
    An open wool sack holds two long tan winter squashes, with one orange cut half
    wedged upright against the rolled front lip.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wool = PAL["stone"]
    kin = PAL["kinari"]
    tan = PAL["cedar"]
    crm = PAL["cream"]
    org = PAL["orange"]
    stem = PAL["moss"]
    shd = PAL["pavement"]

    # 1. Contact shadow under sack (y=28..30)
    oval_fill(img, 16, 29, 12, 2.0, shd[1])
    oval_fill(img, 16, 29, 10, 1.3, shd[0])

    # 2. Back rim of open wool sack mouth (top plane back edge, y=9..14)
    oval_fill(img, 16, 13, 12, 4.5, wool[0])
    oval_fill(img, 16, 13, 11, 3.6, wool[1])
    oval_fill(img, 16, 14, 9.5, 3.2, PAL["wood"][0])
    oval_fill(img, 16, 14, 8.5, 2.5, PAL["wood"][1])

    # 3. Left long tan winter squash leaning up-left from inside sack (y=3..17)
    squash1_pts = []
    for y in range(4, 18):
        if y <= 7:
            cx, rx = 10 + (y - 4) * 0.3, 3.0 + (y - 4) * 0.25
        elif y <= 11:
            cx, rx = 11.0 + (y - 7) * 0.35, 3.6
        else:
            cx, rx = 12.5 + (y - 11) * 0.3, 4.3
        x1, x2 = int(round(cx - rx)), int(round(cx + rx))
        squash1_pts.append((y, x1, x2))
        hline(img, x1, x2, y, tan[0])

    hline(img, 8, 12, 3, tan[0])
    for y, x1, x2 in squash1_pts:
        if y == 4:
            hline(img, x1 + 1, x2 - 1, y, tan[5])
        elif y == 17:
            hline(img, x1 + 1, x2 - 1, y, tan[1])
        else:
            for x in range(x1 + 1, x2):
                t = (x - x1) / max(1, (x2 - x1))
                if t < 0.28:
                    col = tan[6] if y < 11 else tan[5]
                elif t < 0.58:
                    col = tan[5] if y < 12 else tan[4]
                elif t < 0.82:
                    col = tan[3]
                else:
                    col = tan[2]
                if x == int((x1 + x2) // 2) and 6 <= y <= 14:
                    col = tan[4]
                put(img, x, y, col)

    put(img, 8, 5, crm[5])
    put(img, 8, 6, crm[5])
    put(img, 9, 5, crm[4])
    put(img, 9, 1, stem[0])
    put(img, 10, 1, stem[0])
    put(img, 9, 2, stem[3])
    put(img, 10, 2, stem[1])
    put(img, 9, 3, stem[2])
    put(img, 10, 3, stem[0])

    # 4. Right long tan winter squash angled up-right from sack mouth (y=4..17)
    squash2_pts = []
    for y in range(5, 18):
        if y <= 8:
            cx, rx = 22.0 - (y - 5) * 0.25, 2.8 + (y - 5) * 0.25
        elif y <= 12:
            cx, rx = 21.0 - (y - 8) * 0.25, 3.4
        else:
            cx, rx = 20.0 - (y - 12) * 0.2, 4.1
        x1, x2 = int(round(cx - rx)), int(round(cx + rx))
        squash2_pts.append((y, x1, x2))
        hline(img, x1, x2, y, tan[0])

    hline(img, 20, 24, 4, tan[0])
    for y, x1, x2 in squash2_pts:
        if y == 5:
            hline(img, x1 + 1, x2 - 1, y, tan[5])
        elif y == 17:
            hline(img, x1 + 1, x2 - 1, y, tan[1])
        else:
            for x in range(x1 + 1, x2):
                t = (x - x1) / max(1, (x2 - x1))
                if t < 0.30:
                    col = tan[5] if y < 11 else tan[4]
                elif t < 0.62:
                    col = tan[4] if y < 13 else tan[3]
                elif t < 0.84:
                    col = tan[2]
                else:
                    col = tan[1]
                put(img, x, y, col)

    put(img, 20, 6, crm[4])
    put(img, 20, 7, crm[4])
    put(img, 22, 2, stem[0])
    put(img, 23, 2, stem[0])
    put(img, 22, 3, stem[3])
    put(img, 23, 3, stem[1])
    put(img, 22, 4, stem[2])

    # 5. Lower wool sack body (y=14..28)
    for y in range(14, 29):
        if y < 18:
            rx = 11.5 + (y - 14) * 0.4
        elif y < 24:
            rx = 13.0
        elif y < 27:
            rx = 12.2 - (y - 24) * 0.8
        else:
            rx = 9.5 - (y - 27) * 2.0
        x1, x2 = int(round(16 - rx)), int(round(16 + rx))
        hline(img, x1, x2, y, wool[0])
        if y == 28:
            continue
        for x in range(x1 + 1, x2):
            t = (x - x1) / max(1, (x2 - x1))
            yb = (y - 14) / 14.0
            shade_val = 1.0 - 0.55 * t - 0.35 * yb
            if shade_val > 0.72:
                col = wool[5]
            elif shade_val > 0.54:
                col = wool[4]
            elif shade_val > 0.36:
                col = wool[3]
            elif shade_val > 0.20:
                col = wool[2]
            else:
                col = wool[1]
            if (x + y) % 2 == 0 and 18 <= y <= 26 and x1 + 2 < x < x2 - 2:
                if col == wool[4] and x % 3 == 0:
                    col = wool[5]
                elif col == wool[3] and x % 3 == 1:
                    col = wool[2]
            put(img, x, y, col)

    # Sack bottom gathered corner ears & front creases
    put(img, 4, 26, wool[0])
    put(img, 3, 27, wool[0])
    put(img, 4, 27, wool[3])
    put(img, 5, 27, wool[2])
    put(img, 27, 26, wool[0])
    put(img, 28, 27, wool[0])
    put(img, 27, 27, wool[1])
    put(img, 9, 22, wool[2])
    put(img, 10, 23, wool[2])
    put(img, 11, 24, wool[1])
    put(img, 22, 23, wool[1])
    put(img, 21, 24, wool[1])

    # 6. Rolled front wool lip
    for x in range(3, 29):
        dx = (x - 16) / 12.5
        curve = int(round(2.5 * (1.0 - dx * dx)))
        ry_top = 13 + curve
        ry_bot = ry_top + 4
        put(img, x, ry_top, wool[0])
        put(img, x, ry_top + 1, kin[4] if x < 18 else kin[3])
        put(img, x, ry_top + 2, kin[3] if x < 16 else kin[2])
        put(img, x, ry_top + 3, wool[2] if x < 17 else wool[1])
        put(img, x, ry_bot, wool[0])
        if x % 3 == 0 and 5 <= x <= 26:
            put(img, x, ry_top + 2, wool[2])
            put(img, x, ry_top + 1, kin[5] if x < 15 else kin[3])

    # 7. Orange cut winter squash half wedged upright against the rolled front lip
    for y in range(8, 21):
        if y <= 12:
            rx = 3.2 + (y - 8) * 0.2
            cx = 16.0
        else:
            dy = (y - 16.0) / 4.5
            rx = 5.0 * math.sqrt(max(0.15, 1.0 - 0.55 * dy * dy))
            cx = 16.0
        x1, x2 = int(round(cx - rx)), int(round(cx + rx))
        hline(img, x1, x2 + 1, y, tan[0])
        if y == 8 or y == 20:
            hline(img, x1 + 1, x2, y, tan[3] if y == 8 else org[0])
            continue
        put(img, x2, y, tan[3] if y < 14 else tan[2])
        put(img, x1, y, org[0])
        put(img, x2 - 1, y, org[1])
        for x in range(x1 + 1, x2 - 1):
            if x == x1 + 1 and y < 16:
                col = org[5]
            elif x < 16 and y < 15:
                col = org[4]
            elif x > 17 or y > 18:
                col = org[2]
            else:
                col = org[3]
            put(img, x, y, col)

    hline(img, 14, 18, 7, tan[0])
    hline(img, 14, 17, 8, org[5])
    put(img, 16, 6, stem[0])
    put(img, 15, 6, stem[2])

    # Scooped oval seed cavity with cream seeds
    oval_fill(img, 16, 16, 2.3, 2.2, org[1])
    oval_fill(img, 16.2, 16.2, 1.6, 1.5, org[0])
    put(img, 15, 15, crm[5])
    put(img, 16, 15, crm[4])
    put(img, 17, 16, crm[5])
    put(img, 15, 17, crm[4])
    put(img, 16, 17, crm[6])

    # Front pinch of rolled wool lip overlapping base of cut squash half
    for x in range(12, 21):
        put(img, x, 19, wool[0])
        put(img, x, 20, kin[4] if x < 16 else kin[3])
        put(img, x, 21, kin[2] if x < 16 else wool[2])
        put(img, x, 22, wool[0])
    put(img, 14, 20, kin[5])
    put(img, 15, 20, kin[5])

    return img


def draw_pinecone_pendulum_clock():
    """
    fa-frosted-pinecone-pendulum (32x48):
    A white birch floor clock stands on splayed feet, with a plain blue dial above
    a single large brown pinecone pendulum visible in the open lower case.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    birch = PAL["white"]
    bark = PAL["stone"]
    frost = PAL["coolwhite"]
    blue = PAL["blue"]
    cone = PAL["cha"]
    wood = PAL["darkwood"]
    brass = PAL["straw"]
    shd = PAL["pavement"]

    # 1. Soft contact shadow under splayed feet (y=44..46)
    oval_fill(img, 16, 45, 12, 2.0, shd[1])
    oval_fill(img, 16, 45, 9.5, 1.2, shd[0])

    # 2. Splayed white birch feet (y=40..45)
    for x, y in [
        (5, 42), (6, 42), (7, 42), (8, 42), (9, 42),
        (4, 43), (5, 43), (6, 43), (7, 43), (8, 43), (9, 43),
        (4, 44), (5, 44), (6, 44), (7, 44), (8, 44),
        (5, 45), (6, 45), (7, 45),
    ]:
        put(img, x, y, birch[0])
    put(img, 6, 42, birch[5])
    put(img, 7, 42, birch[4])
    put(img, 5, 43, birch[6])
    put(img, 6, 43, birch[5])
    put(img, 7, 43, birch[3])
    put(img, 5, 44, birch[4])
    put(img, 6, 44, birch[3])

    for x, y in [
        (22, 42), (23, 42), (24, 42), (25, 42), (26, 42),
        (22, 43), (23, 43), (24, 43), (25, 43), (26, 43), (27, 43),
        (23, 44), (24, 44), (25, 44), (26, 44), (27, 44),
        (24, 45), (25, 45), (26, 45),
    ]:
        put(img, x, y, birch[0])
    put(img, 23, 42, birch[4])
    put(img, 24, 42, birch[3])
    put(img, 24, 43, birch[4])
    put(img, 25, 43, birch[3])
    put(img, 26, 43, birch[2])
    put(img, 25, 44, birch[2])
    put(img, 26, 44, birch[1])

    rect(img, 5, 40, 6, 41, birch[0])
    put(img, 6, 40, birch[2])
    rect(img, 25, 40, 26, 41, birch[0])
    put(img, 25, 40, birch[1])

    # 3. Clock Top Plane (3/4 top-down hood roof: y=2..11)
    for y in range(2, 12):
        pad = int(round((11 - y) * 0.22))
        x1, x2 = 5 + pad, 26 - pad
        hline(img, x1, x2, y, birch[0])
        if y == 2:
            continue
        if y == 11:
            hline(img, x1 + 1, x2 - 1, y, birch[6])
            put(img, x2 - 1, y, birch[4])
            continue
        for x in range(x1 + 1, x2):
            if x - x1 <= 3 or y <= 4:
                col = birch[6]
            elif x > x2 - 4:
                col = birch[4]
            else:
                col = birch[5]
            put(img, x, y, col)

    hline(img, 9, 22, 4, birch[3])
    hline(img, 8, 23, 9, birch[6])
    vline(img, 8, 5, 8, birch[3])
    vline(img, 23, 5, 8, birch[4])
    put(img, 12, 6, birch[4])
    put(img, 13, 6, birch[4])
    put(img, 18, 7, birch[4])
    put(img, 19, 7, birch[4])

    # 4. Upper Hood Front Face (y=12..24, x=5..26)
    hline(img, 5, 26, 12, birch[5])
    put(img, 5, 12, birch[0])
    put(img, 26, 12, birch[0])
    put(img, 6, 12, birch[6])
    put(img, 25, 12, birch[3])
    hline(img, 5, 26, 13, birch[0])
    hline(img, 6, 25, 13, birch[2])

    rect(img, 6, 14, 25, 24, birch[0])
    for y in range(14, 24):
        for x in range(7, 25):
            if x <= 8:
                col = birch[5]
            elif x >= 23:
                col = birch[2]
            else:
                col = birch[4]
            put(img, x, y, col)

    put(img, 7, 16, bark[2])
    put(img, 8, 16, birch[3])
    put(img, 7, 21, birch[2])
    put(img, 23, 18, bark[1])
    put(img, 24, 18, bark[2])

    # 5. Plain Blue Dial (cx=15.5, cy=18.5)
    for y in range(14, 24):
        for x in range(11, 21):
            dx = x - 15.5
            dy = y - 18.5
            d2 = dx * dx + dy * dy
            if d2 <= 23.0:
                if d2 >= 15.2:
                    put(img, x, y, blue[0])
                else:
                    if dx + dy < -2.2:
                        put(img, x, y, blue[4])
                    elif dx + dy < 1.5:
                        put(img, x, y, blue[3])
                    else:
                        put(img, x, y, blue[2])

    put(img, 15, 18, frost[5])
    put(img, 15, 17, frost[5])
    put(img, 15, 16, frost[4])
    put(img, 16, 18, frost[4])
    put(img, 17, 19, frost[3])

    # 6. Waist Molding Ledge (y=24..25)
    hline(img, 6, 25, 24, birch[0])
    hline(img, 6, 25, 25, birch[6])
    put(img, 6, 25, birch[0])
    put(img, 25, 25, birch[0])
    put(img, 24, 25, birch[3])

    # 7. Lower Birch Case with Open Front Cavity (y=26..42, x=6..25)
    rect(img, 6, 26, 25, 42, birch[0])
    for y in range(26, 42):
        for x in range(7, 25):
            if x <= 9:
                col = birch[5] if x == 7 else birch[4]
            elif x >= 22:
                col = birch[3] if x == 22 else birch[2]
            elif y >= 40:
                col = birch[5] if y == 40 else birch[3]
            else:
                col = birch[4]
            put(img, x, y, col)

    for bx, by, bc in [
        (7, 29, bark[2]), (8, 29, birch[2]),
        (8, 34, bark[1]), (9, 34, birch[2]),
        (7, 38, birch[2]),
        (23, 28, bark[1]), (24, 28, bark[2]),
        (22, 33, birch[1]), (23, 33, bark[1]),
        (23, 37, bark[2]),
    ]:
        put(img, bx, by, bc)

    # Open lower case cavity (x=10..21, y=27..39)
    rect(img, 10, 27, 21, 39, wood[0])
    for y in range(28, 38):
        for x in range(11, 21):
            if x == 11:
                put(img, x, y, birch[1])
            elif y <= 29:
                put(img, x, y, wood[0])
            else:
                put(img, x, y, wood[1] if x < 17 else wood[0])
    hline(img, 11, 20, 38, birch[3])
    put(img, 11, 38, birch[2])
    put(img, 19, 38, birch[2])
    put(img, 20, 38, birch[1])
    hline(img, 10, 21, 40, birch[6])

    # 8. Single Large Brown Pinecone Pendulum inside Open Lower Case
    put(img, 15, 28, brass[4])
    put(img, 16, 28, brass[1])
    put(img, 15, 29, brass[5])
    put(img, 16, 29, brass[2])

    cone_rows = [
        (30, 14, 17),
        (31, 13, 18),
        (32, 12, 19),
        (33, 12, 19),
        (34, 12, 19),
        (35, 12, 19),
        (36, 13, 18),
        (37, 14, 17),
        (38, 15, 16),
    ]
    for cy, x1, x2 in cone_rows:
        hline(img, x1, x2, cy, cone[0])

    # Overlapping brown pinecone scales with frosted silver-white tips
    put(img, 15, 30, frost[4])
    put(img, 16, 30, cone[4])
    put(img, 14, 31, frost[5])
    put(img, 15, 31, cone[5])
    put(img, 16, 31, cone[4])
    put(img, 17, 31, cone[2])

    put(img, 13, 32, frost[5])
    put(img, 14, 32, cone[5])
    put(img, 15, 32, cone[1])
    put(img, 16, 32, frost[3])
    put(img, 17, 32, cone[4])
    put(img, 18, 32, cone[2])

    put(img, 13, 33, cone[4])
    put(img, 14, 33, cone[1])
    put(img, 15, 33, frost[5])
    put(img, 16, 33, cone[5])
    put(img, 17, 33, cone[1])
    put(img, 18, 33, cone[3])

    put(img, 13, 34, frost[4])
    put(img, 14, 34, cone[5])
    put(img, 15, 34, cone[2])
    put(img, 16, 34, cone[1])
    put(img, 17, 34, frost[3])
    put(img, 18, 34, cone[2])

    put(img, 13, 35, cone[3])
    put(img, 14, 35, cone[1])
    put(img, 15, 35, frost[4])
    put(img, 16, 35, cone[4])
    put(img, 17, 35, cone[2])
    put(img, 18, 35, cone[1])

    put(img, 14, 36, frost[3])
    put(img, 15, 36, cone[4])
    put(img, 16, 36, cone[1])
    put(img, 17, 36, cone[3])

    put(img, 15, 37, cone[4])
    put(img, 16, 37, cone[2])

    return img


def draw_snowbound_milk_splash():
    """
    fa-snowbound-milk-splash (32x32):
    Three stout glass milk bottles stand in a red wooden carrier, with frozen white milk
    lifting one blue cap clear above the other two.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PAL["red"]
    maple = PAL["maple"]
    glass = PAL["glass"]
    milk = PAL["white"]
    frost = PAL["coolwhite"]
    cap = PAL["blue"]
    shd = PAL["pavement"]

    # 1. Contact shadow beneath carrier (y=29..30)
    rect(img, 4, 29, 28, 30, shd[1])
    hline(img, 6, 27, 29, shd[0])
    put(img, 3, 29, shd[2])
    put(img, 29, 29, shd[2])

    # 2. Red Wooden Carrier Back Rim & Interior (3/4 top plane y=14..21)
    for y in range(15, 22):
        x_left = max(3, 6 - (y - 14))
        x_right = min(28, 28 - max(0, y - 18))
        hline(img, x_left, x_right, y, maple[0])

    hline(img, 6, 29, 14, red[0])
    hline(img, 6, 28, 15, red[4])
    hline(img, 6, 28, 16, maple[1])

    for i in range(5):
        lx, ly = 6 - i, 14 + i
        put(img, lx, ly, red[0])
        put(img, lx + 1, ly, red[4])
        put(img, lx + 2, ly, red[3])

    vline(img, 11, 15, 20, maple[1])
    vline(img, 19, 15, 20, maple[1])

    def draw_stout_bottle(cx, neck_top_y, body_bot_y, expanded=False):
        for y in range(neck_top_y + 3, body_bot_y + 1):
            if y == neck_top_y + 3:
                x1, x2 = cx - 2, cx + 2
            else:
                x1, x2 = cx - 3, cx + 3
            put(img, x1, y, glass[1])
            put(img, x2, y, glass[0])
            for x in range(x1 + 1, x2):
                if x == x1 + 1:
                    col = milk[6]
                elif x == x2 - 1:
                    col = frost[3]
                elif y == neck_top_y + 3:
                    col = milk[6]
                else:
                    col = milk[5]
                put(img, x, y, col)

        for y in range(neck_top_y, neck_top_y + 3):
            x1, x2 = cx - 2, cx + 2
            put(img, x1, y, glass[1])
            put(img, x2, y, glass[0])
            if y == neck_top_y + 1:
                put(img, cx - 1, y, glass[6])
                put(img, cx, y, milk[5])
                put(img, cx + 1, y, glass[4])
            else:
                put(img, cx - 1, y, milk[6])
                put(img, cx, y, milk[5])
                put(img, cx + 1, y, frost[3])

        if expanded:
            for y in range(5, neck_top_y + 1):
                put(img, cx - 2, y, frost[1])
                put(img, cx + 2, y, frost[0])
                put(img, cx - 1, y, milk[6])
                put(img, cx, y, milk[5])
                put(img, cx + 1, y, frost[4])
            put(img, cx - 3, neck_top_y, frost[1])
            put(img, cx - 2, neck_top_y, milk[6])
            put(img, cx - 2, neck_top_y + 1, milk[5])
            put(img, cx - 3, neck_top_y + 1, frost[1])

            # Lifted blue cap perched high above the other two
            hline(img, cx - 2, cx + 2, 2, cap[0])
            put(img, cx - 3, 3, cap[0])
            put(img, cx - 2, 3, cap[5])
            put(img, cx - 1, 3, cap[5])
            put(img, cx, 3, cap[4])
            put(img, cx + 1, 3, cap[3])
            put(img, cx + 2, 3, cap[1])
            put(img, cx + 3, 3, cap[0])

            put(img, cx - 3, 4, cap[0])
            put(img, cx - 2, 4, cap[4])
            put(img, cx - 1, 4, cap[3])
            put(img, cx, 4, cap[2])
            put(img, cx + 1, 4, cap[1])
            put(img, cx + 2, 4, cap[0])
        else:
            cy_cap = neck_top_y - 2
            hline(img, cx - 2, cx + 2, cy_cap, cap[0])
            put(img, cx - 3, cy_cap + 1, cap[0])
            put(img, cx - 2, cy_cap + 1, cap[5])
            put(img, cx - 1, cy_cap + 1, cap[5])
            put(img, cx, cy_cap + 1, cap[4])
            put(img, cx + 1, cy_cap + 1, cap[3])
            put(img, cx + 2, cy_cap + 1, cap[0])

            put(img, cx - 3, cy_cap + 2, cap[0])
            put(img, cx - 2, cy_cap + 2, cap[3])
            put(img, cx - 1, cy_cap + 2, cap[3])
            put(img, cx, cy_cap + 2, cap[2])
            put(img, cx + 1, cy_cap + 2, cap[1])
            put(img, cx + 2, cy_cap + 2, cap[0])

    # 3. Three Stout Glass Milk Bottles inside the carrier
    draw_stout_bottle(cx=7, neck_top_y=12, body_bot_y=22, expanded=False)
    draw_stout_bottle(cx=23, neck_top_y=11, body_bot_y=21, expanded=False)
    draw_stout_bottle(cx=15, neck_top_y=12, body_bot_y=22, expanded=True)

    # 4. Red Wooden Carrier Front & Right 3/4 Side Panels
    hline(img, 2, 25, 18, red[0])
    hline(img, 3, 24, 19, red[5])
    for y in range(20, 23):
        put(img, 2, y, red[0])
        put(img, 25, y, red[0])
        for x in range(3, 25):
            if x <= 5:
                col = red[4]
            elif x >= 22:
                col = red[2]
            else:
                col = red[3]
            put(img, x, y, col)

    hline(img, 2, 25, 23, red[0])
    for gx in (6, 7, 14, 15, 21, 22):
        put(img, gx, 23, frost[2])

    for y in range(24, 28):
        put(img, 2, y, red[0])
        put(img, 25, y, red[0])
        for x in range(3, 25):
            if y == 24:
                col = red[4] if x < 18 else red[3]
            elif x <= 5:
                col = red[3]
            elif x >= 21:
                col = red[1]
            else:
                col = red[2]
            put(img, x, y, col)
    hline(img, 2, 25, 28, red[0])

    for y in range(19, 28):
        put(img, 3, y, red[4] if y < 24 else red[3])
        put(img, 4, y, red[2])
        put(img, 24, y, red[1])
    for nx, ny in [(3, 20), (3, 26), (23, 20), (23, 26)]:
        put(img, nx, ny, PAL["steel"][2])

    for dx in range(1, 5):
        x = 25 + dx
        y_top = 18 - dx
        y_bot = 28 - dx
        put(img, x, y_top, red[0])
        put(img, x, y_top + 1, red[3])
        for y in range(y_top + 2, y_bot):
            if dx == 4 or y == y_top + 5:
                put(img, x, y, red[0])
            else:
                put(img, x, y, red[1] if y < y_top + 6 else maple[1])
        put(img, x, y_bot, red[0])

    # Frost/snow accents on top rim of red carrier
    put(img, 3, 18, milk[6])
    put(img, 4, 18, milk[6])
    put(img, 5, 18, frost[4])
    put(img, 4, 19, frost[4])
    put(img, 20, 19, milk[6])
    put(img, 21, 19, frost[4])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(42)
    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-split-winter-squash-sack": (32, 32, draw_squash_sack),
        "fa-frosted-pinecone-pendulum": (32, 48, draw_pinecone_pendulum_clock),
        "fa-snowbound-milk-splash": (32, 32, draw_snowbound_milk_splash),
    }

    for sprite_id, (w, h, fn) in sprites.items():
        img = fn()
        if img.mode != "RGBA" or img.size != (w, h):
            raise ValueError(f"Sprite {sprite_id} has mode={img.mode} size={img.size}, expected RGBA {(w, h)}")
        verify_and_save(img, os.path.join(str(out_dir), f"{sprite_id}.png"))


if __name__ == "__main__":
    main()