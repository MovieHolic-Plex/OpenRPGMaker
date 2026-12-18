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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        put_px(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_cherry_wheel(img, ox, oy):
    red = PAL["red"]
    fol = PAL["foliage"]
    ced = PAL["cedar"]
    wht = PAL["white"]

    grid = [
        "..OOgOO..",
        ".OO4G3OO.",
        "O4W54321O",
        "O5443321O",
        "O443H221O",
        "O333s221O",
        "O3222111O",
        ".O22111O.",
        "..OOOOO..",
    ]
    cmap = {
        "O": red[0],
        "1": red[1],
        "2": red[2],
        "3": red[3],
        "4": red[4],
        "5": red[5],
        "W": wht[6],
        "g": fol[0],
        "G": fol[4],
        "H": ced[6],
        "s": ced[1],
    }
    for dy, row in enumerate(grid):
        for dx, ch in enumerate(row):
            if ch != ".":
                put_px(img, ox + dx, oy + dy, cmap[ch])
    put_px(img, ox + 5, oy + 4, ced[1])


def draw_cherry_stem_luggage_cart():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    pav = PAL["pavement"]
    ced = PAL["cedar"]
    flw = PAL["floorwood"]
    stw = PAL["straw"]
    yel = PAL["yellow"]
    stl = PAL["steel"]
    fol = PAL["foliage"]
    wod = PAL["wood"]
    wht = PAL["white"]
    tel = PAL["teal"]
    blu = PAL["blue"]

    # 1. Opaque ground contact shadow under cart and wheels
    hline(img, 10, 29, 28, pav[1])
    hline(img, 11, 17, 28, pav[0])
    hline(img, 22, 28, 28, pav[0])
    hline(img, 9, 30, 29, pav[1])
    hline(img, 11, 18, 29, pav[0])
    hline(img, 21, 28, 29, pav[0])
    hline(img, 11, 17, 30, pav[1])
    hline(img, 22, 28, 30, pav[1])

    # 2. Joined green cherry-stem under-frame connecting axles beneath wooden bed
    hline(img, 18, 21, 22, fol[0])
    hline(img, 18, 21, 23, fol[3])
    put_px(img, 18, 23, fol[4])
    hline(img, 18, 21, 24, fol[0])
    # Stem strut from left axle up to pull-handle hinge bracket
    put_px(img, 10, 21, fol[0])
    put_px(img, 9, 20, fol[4])
    put_px(img, 9, 21, fol[3])
    put_px(img, 9, 22, fol[0])
    put_px(img, 8, 21, fol[0])

    # 3. Flat birch wooden bed (3/4 top-down deck y=13..18 + front plank face y=19..22)
    hline(img, 10, 29, 13, ced[0])
    hline(img, 10, 29, 22, ced[0])
    vline(img, 9, 14, 21, ced[0])
    vline(img, 30, 14, 21, ced[0])

    # Top plane of birch bed (birch planks + pale highlights + bark flecks)
    rect(img, 10, 14, 29, 18, ced[5])
    rect(img, 10, 14, 13, 15, ced[6])
    vline(img, 29, 14, 17, ced[4])
    hline(img, 10, 29, 16, ced[4])
    hline(img, 10, 24, 18, ced[6])
    hline(img, 25, 29, 18, ced[4])
    put_px(img, 11, 15, ced[3])
    put_px(img, 28, 15, ced[3])
    put_px(img, 11, 17, ced[3])
    put_px(img, 28, 17, ced[3])

    # Front thickness apron of wooden bed
    hline(img, 10, 23, 19, ced[4])
    hline(img, 24, 29, 19, ced[3])
    hline(img, 10, 24, 20, ced[3])
    hline(img, 25, 29, 20, ced[2])
    hline(img, 10, 23, 21, ced[2])
    hline(img, 24, 29, 21, ced[1])
    # Plank joints, birch lenticels, and corner steel bolts
    put_px(img, 16, 19, ced[3])
    put_px(img, 16, 20, ced[2])
    put_px(img, 23, 19, ced[2])
    put_px(img, 23, 20, ced[1])
    put_px(img, 12, 20, ced[2])
    put_px(img, 20, 20, ced[2])
    put_px(img, 10, 20, stl[5])
    put_px(img, 29, 20, stl[4])

    # 4. Little suitcase sitting on the flat wooden bed (3/4 top-down view)
    # Contact shadow of suitcase cast onto wooden bed
    vline(img, 28, 14, 16, ced[3])
    hline(img, 14, 27, 17, ced[3])

    # Suitcase arched top carry handle
    hline(img, 19, 21, 3, flw[0])
    put_px(img, 18, 4, flw[0])
    put_px(img, 19, 4, flw[5])
    put_px(img, 20, 4, flw[5])
    put_px(img, 21, 4, flw[4])
    put_px(img, 22, 4, flw[0])
    put_px(img, 18, 5, flw[3])
    put_px(img, 22, 5, flw[2])

    # Suitcase body outline
    hline(img, 14, 26, 5, flw[0])
    hline(img, 14, 26, 16, flw[0])
    vline(img, 13, 6, 15, flw[0])
    vline(img, 27, 6, 15, flw[0])

    # Suitcase top plane (y=6..9) - clearly visible 3/4 top face
    rect(img, 14, 6, 19, 8, flw[5])
    rect(img, 20, 6, 24, 8, flw[4])
    rect(img, 25, 6, 26, 8, flw[3])
    hline(img, 14, 21, 9, flw[5])
    hline(img, 22, 26, 9, flw[4])
    # Brass handle post mounts on top plane
    put_px(img, 18, 6, yel[4])
    put_px(img, 22, 6, yel[3])

    # Suitcase lid opening seam (y=10)
    hline(img, 14, 26, 10, flw[1])

    # Suitcase front face (y=11..15)
    rect(img, 14, 11, 21, 13, flw[3])
    rect(img, 22, 11, 26, 13, flw[2])
    rect(img, 14, 14, 20, 15, flw[2])
    rect(img, 21, 14, 26, 15, flw[1])
    # Brass bottom corner caps
    put_px(img, 14, 15, yel[3])
    put_px(img, 26, 15, yel[2])

    # Two vertical luggage straps wrapping over top face & front face + brass clasps
    for y in (6, 7):
        put_px(img, 16, y, stw[5])
        put_px(img, 24, y, stw[4])
    for y in (8, 9):
        put_px(img, 16, y, stw[4])
        put_px(img, 24, y, stw[3])
    put_px(img, 16, 10, yel[5])
    put_px(img, 16, 11, yel[4])
    put_px(img, 24, 10, yel[4])
    put_px(img, 24, 11, yel[3])
    for y in (12, 13, 14):
        put_px(img, 16, y, stw[3])
        put_px(img, 24, y, stw[2])
    put_px(img, 16, 15, stw[2])
    put_px(img, 24, 15, stw[1])

    # Tiny travel sticker on front center of suitcase
    put_px(img, 19, 12, wht[6])
    put_px(img, 20, 12, tel[4])
    put_px(img, 21, 12, tel[3])
    put_px(img, 19, 13, tel[4])
    put_px(img, 20, 13, wht[5])
    put_px(img, 21, 13, blu[3])

    # 5. Two glossy red cherries serving as wheels
    draw_cherry_wheel(img, 10, 21)
    draw_cherry_wheel(img, 21, 21)

    # 6. Steel hinge bracket + strictly straight cherry-stem pull handle + woody T-grip
    put_px(img, 8, 18, stl[0])
    put_px(img, 9, 18, stl[5])
    put_px(img, 10, 18, stl[4])
    put_px(img, 8, 19, stl[4])
    put_px(img, 9, 19, stl[3])
    put_px(img, 10, 19, stl[1])
    put_px(img, 8, 20, stl[0])
    put_px(img, 9, 20, stl[0])

    # Straight 45-degree green cherry-stem pull shaft (zero curve)
    for i in range(5):
        sx = 8 - i
        sy = 18 - i
        put_px(img, sx, sy, fol[5] if i > 0 else fol[4])
        put_px(img, sx - 1, sy, fol[3])
        put_px(img, sx, sy - 1, fol[0])
        put_px(img, sx - 1, sy + 1, fol[0])
    put_px(img, 3, 13, fol[4])

    # Perpendicular woody stem-node T-bar pull grip at top-left end
    tbar_outline = [
        (1, 12), (2, 11), (3, 10), (4, 9),
        (5, 9), (6, 10), (5, 11), (4, 12),
        (0, 13), (1, 14), (2, 14),
    ]
    for tx, ty in tbar_outline:
        put_px(img, tx, ty, wod[0])
    put_px(img, 1, 13, wod[5])
    put_px(img, 2, 12, wod[6])
    put_px(img, 3, 11, wod[6])
    put_px(img, 4, 10, wod[5])
    put_px(img, 2, 13, wod[4])
    put_px(img, 3, 12, wod[4])
    put_px(img, 4, 11, wod[4])
    put_px(img, 5, 10, wod[3])

    return img


def draw_teabag_satchel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    pav = PAL["pavement"]
    crm = PAL["cream"]
    stw = PAL["straw"]
    sol = PAL["soil"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    mid = PAL["midori"]
    wod = PAL["wood"]
    yel = PAL["yellow"]
    wht = PAL["white"]
    grn = PAL["green"]
    stl = PAL["steel"]

    # 1. Opaque ground contact shadow
    hline(img, 6, 25, 27, pav[1])
    hline(img, 8, 23, 27, pav[0])
    hline(img, 5, 26, 28, pav[1])
    hline(img, 7, 24, 28, pav[0])
    hline(img, 8, 23, 29, pav[1])
    hline(img, 10, 21, 29, pav[0])

    # 2. Left-side shoulder strap anchor & upper strap segment passing behind satchel
    vline(img, 3, 13, 18, mid[0])
    put_px(img, 4, 12, mid[0])
    vline(img, 4, 13, 15, mid[5])
    vline(img, 4, 16, 18, mid[4])
    put_px(img, 4, 19, mid[0])
    put_px(img, 5, 11, mid[0])
    vline(img, 5, 12, 15, mid[4])
    vline(img, 5, 16, 19, mid[3])
    put_px(img, 5, 20, mid[0])
    # Left leather tab & brass D-ring
    put_px(img, 5, 12, yel[4])
    put_px(img, 5, 13, yel[3])
    put_px(img, 6, 12, wod[3])

    # 3. Right-side broad woven shoulder strap loop (anchored top & bottom with brass buckle)
    # Strap loop spans x=25..29, y=11..24
    hline(img, 25, 27, 11, mid[0])
    put_px(img, 28, 12, mid[0])
    vline(img, 29, 13, 22, mid[0])
    put_px(img, 28, 23, mid[0])
    hline(img, 25, 27, 24, mid[0])
    vline(img, 26, 14, 21, mid[0])

    # Flat woven green strap ribbon pixels
    hline(img, 25, 27, 12, mid[5])
    put_px(img, 25, 12, mid[6])
    hline(img, 25, 28, 13, mid[5])
    put_px(img, 28, 13, mid[4])
    for y in range(14, 22):
        put_px(img, 27, y, mid[5] if y < 18 else mid[4])
        put_px(img, 28, y, mid[4] if y < 18 else mid[3])
    hline(img, 25, 28, 22, mid[3])
    hline(img, 25, 27, 23, mid[2])

    # Square golden brass adjustment buckle in middle of shoulder strap (y=17..19)
    hline(img, 26, 29, 17, yel[4])
    put_px(img, 26, 17, yel[5])
    put_px(img, 29, 17, yel[2])
    put_px(img, 26, 18, yel[5])
    put_px(img, 27, 18, mid[3])
    put_px(img, 28, 18, yel[4])
    put_px(img, 29, 18, yel[2])
    hline(img, 26, 29, 19, yel[3])
    put_px(img, 29, 19, yel[1])

    # 4. Main tea-bag-shaped linen cloth satchel body (x=6..25, y=5..27)
    # Row-by-row silhouette with clipped tea-bag shoulders widening into plump base
    bounds = {
        6: (10, 22),
        7: (10, 22),
        8: (10, 22),
        9: (10, 22),
        10: (9, 23),
        11: (8, 24),
        12: (7, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (6, 25),
        24: (6, 25),
        25: (6, 24),
        26: (7, 23),
        27: (8, 22),
    }

    # Back rim outline of top mouth
    hline(img, 11, 21, 5, crm[0])

    for y, (lx, rx) in bounds.items():
        if y == 27:
            hline(img, lx, rx, y, crm[0])
            continue
        put_px(img, lx, y, crm[0])
        put_px(img, rx, y, crm[0])

        # Determine gusset seam x separating front face from right depth gusset
        if y <= 9:
            gx = 22
        elif y == 10:
            gx = 19
        else:
            gx = 20

        for x in range(lx + 1, rx):
            if y <= 8:
                # Dark open mouth cavity of satchel
                put_px(img, x, y, sol[0] if y >= 7 else sol[1])
            elif y == 9:
                # Rolled top linen collar rim facing viewer
                if x <= 16:
                    put_px(img, x, y, crm[6])
                elif x <= 19:
                    put_px(img, x, y, crm[5])
                else:
                    put_px(img, x, y, crm[4])
            elif x > gx:
                # Shaded right side gusset plane (3/4 depth)
                put_px(img, x, y, crm[2] if y < 18 else crm[1])
            elif x == gx:
                # Stitched gusset edge seam
                put_px(img, x, y, crm[2] if y < 15 else crm[1])
            elif y <= 13:
                # Top-facing sloped tea-bag shoulder plane (lit from top-left)
                if y == 10:
                    put_px(img, x, y, crm[3] if x > 15 else crm[4])
                else:
                    put_px(img, x, y, crm[6] if x <= 14 else crm[5])
            else:
                # Plump front linen face (y=14..26)
                if y == 14:
                    put_px(img, x, y, crm[5] if x <= 15 else crm[4])
                elif y >= 25:
                    put_px(img, x, y, crm[2] if x <= 15 else crm[1])
                else:
                    # Subtle woven linen grain + darker steeped tea blend tint in lower pouch
                    in_tea_belly = (9 <= x <= 18) and (19 <= y <= 24)
                    weave = ((x + y) % 2 == 0)
                    if in_tea_belly:
                        if y >= 22 and 11 <= x <= 17:
                            put_px(img, x, y, stw[2] if not weave else stw[3])
                        else:
                            put_px(img, x, y, crm[3] if weave else stw[3])
                    else:
                        if x <= 13 and y <= 18:
                            put_px(img, x, y, crm[5] if weave else crm[4])
                        elif x >= 17 or y >= 22:
                            put_px(img, x, y, crm[3] if weave else crm[2])
                        else:
                            put_px(img, x, y, crm[4] if weave else crm[3])

    # Tea-bag diagonal fold creases on upper shoulder plane + front stitched hem
    put_px(img, 9, 12, crm[4])
    put_px(img, 10, 11, crm[4])
    put_px(img, 18, 12, crm[3])
    put_px(img, 17, 11, crm[3])
    for y in range(15, 25, 2):
        put_px(img, 7, y, crm[3])
    for x in range(9, 19, 2):
        put_px(img, x, 25, crm[2])

    # Right-side leather strap mounting tabs & brass D-ring on the right gusset
    put_px(img, 23, 11, wod[3])
    put_px(img, 24, 11, yel[5])
    put_px(img, 24, 12, yel[4])
    put_px(img, 23, 12, wod[4])
    put_px(img, 23, 23, wod[2])
    put_px(img, 24, 23, yel[3])

    # 5. Tea leaves peeking abundantly from the open top mouth (y=2..8, x=11..21)
    # Left-front fresh green tea leaf
    left_leaf = [
        (12, 4, fol[0]), (13, 4, fol[0]),
        (11, 5, fol[0]), (12, 5, fol[6]), (13, 5, fol[5]),
        (11, 6, fol[5]), (12, 6, fol[5]), (13, 6, fol[4]),
        (11, 7, fol[4]), (12, 7, fol[3]), (13, 7, fol[3]),
        (11, 8, fol[3]), (12, 8, fol[2]),
    ]
    # Center-tall pointed tea leaf rising above rim
    center_leaf = [
        (15, 2, fol[0]), (16, 2, fol[0]),
        (14, 3, fol[0]), (15, 3, fol[6]), (16, 3, fol[4]), (17, 3, fol[0]),
        (14, 4, fol[0]), (15, 4, fol[5]), (16, 4, fol[3]), (17, 4, fol[4]), (18, 4, fol[0]),
        (14, 5, fol[5]), (15, 5, fol[4]), (16, 5, fol[2]), (17, 5, fol[3]),
        (14, 6, fol[4]), (15, 6, fol[3]), (16, 6, fol[2]),
    ]
    # Right tea leaf peeking over right rim
    right_leaf = [
        (19, 3, fol[0]), (20, 3, fol[0]),
        (18, 4, fol[0]), (19, 4, fol[5]), (20, 4, fol[3]), (21, 4, fol[0]),
        (18, 5, fol[4]), (19, 5, fol[4]), (20, 5, fol[2]), (21, 5, fol[0]),
        (18, 6, fol[3]), (19, 6, fol[3]), (20, 6, fol[2]), (21, 6, fol[1]),
        (18, 7, fol[2]), (19, 7, fol[2]), (20, 7, fol[1]), (21, 7, fol[1]),
        (19, 8, fol[2]), (20, 8, fol[1]), (21, 8, fol[1]),
    ]
    # Dried olive-green tea leaf tucked at front-center of opening
    front_olive_leaf = [
        (14, 6, mos[4]), (15, 6, mos[5]), (16, 6, mos[3]),
        (13, 7, mos[4]), (14, 7, mos[4]), (15, 7, mos[3]), (16, 7, mos[2]), (17, 7, mos[3]),
        (13, 8, mos[3]), (14, 8, mos[2]), (15, 8, mos[3]), (16, 8, mos[2]), (17, 8, mos[2]), (18, 8, mos[1]),
    ]
    for seq in (left_leaf, center_leaf, right_leaf, front_olive_leaf):
        for lx, ly, col in seq:
            put_px(img, lx, ly, col)

    # 6. Silver tea-bag staple + SHORT STRAIGHT vertical string + clipped paper tea tag
    # Metallic staple crimping top collar at x=11..12, y=9
    put_px(img, 11, 9, stl[6])
    put_px(img, 12, 9, stl[4])

    # Short strictly vertical 4px white cotton string (x=11, y=10..13) + crisp 1px cast shadow
    for sy in range(10, 14):
        put_px(img, 10, sy, crm[3])
        put_px(img, 11, sy, wht[6] if sy > 10 else wht[4])
        put_px(img, 12, sy, crm[1])

    # Drop shadow of paper tag cast onto linen satchel front
    vline(img, 15, 15, 21, crm[1])
    hline(img, 9, 15, 21, crm[1])

    # Clipped-corner 7x7 paper tea-bag tag (x=8..14, y=14..20)
    hline(img, 9, 13, 14, wht[0])
    put_px(img, 11, 14, wht[4])  # string attachment notch
    vline(img, 8, 15, 20, wht[0])
    vline(img, 14, 15, 20, wht[0])
    hline(img, 8, 14, 20, wht[0])

    # Paper tag interior fill
    rect(img, 9, 15, 13, 19, wht[6])
    vline(img, 13, 16, 19, wht[5])
    hline(img, 9, 13, 19, wht[5])
    put_px(img, 13, 19, wht[4])
    # String punch hole at top center of paper tag
    put_px(img, 11, 15, wht[1])

    # Tiny green tea-leaf icon printed on the paper tag
    put_px(img, 11, 17, grn[4])
    put_px(img, 10, 17, grn[3])
    put_px(img, 10, 18, grn[3])
    put_px(img, 11, 18, grn[2])
    put_px(img, 12, 18, grn[3])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-fairy-cherry-stem-luggage-cart": draw_cherry_stem_luggage_cart(),
        "fa-fairy-teabag-satchel": draw_teabag_satchel(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()