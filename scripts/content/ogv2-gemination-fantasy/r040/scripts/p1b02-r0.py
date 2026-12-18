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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(draw, x0, x1, y, color):
    if x0 <= x1:
        draw.line([(x0, y), (x1, y)], fill=color)


def draw_split_aloe_leaf():
    """32x16: Thick aloe leaf lying open in two tapered halves, pale gel faces inside dark green sawtooth edges."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fol = PAL["foliage"]
    mid = PAL["midori"]
    gls = PAL["glass"]
    cwh = PAL["coolwhite"]
    wht = PAL["white"]
    ink = PAL["ink"]

    # Upper half vertical bounds (x -> (y_top, y_bot))
    upper_bounds = {}
    for x in range(2, 29):
        if x == 2:
            upper_bounds[x] = (3, 6)
        elif x == 3:
            upper_bounds[x] = (2, 6)
        elif 4 <= x <= 14:
            upper_bounds[x] = (1, 6)
        elif 15 <= x <= 19:
            upper_bounds[x] = (1, 5)
        elif 20 <= x <= 23:
            upper_bounds[x] = (1, 4)
        elif 24 <= x <= 26:
            upper_bounds[x] = (1, 3)
        elif x == 27:
            upper_bounds[x] = (1, 3)
        else:
            upper_bounds[x] = (2, 2)

    # Lower half vertical bounds (x -> (y_top, y_bot))
    lower_bounds = {}
    for x in range(2, 31):
        if x == 2:
            lower_bounds[x] = (8, 12)
        elif x == 3:
            lower_bounds[x] = (8, 13)
        elif 4 <= x <= 11:
            lower_bounds[x] = (7, 14)
        elif 12 <= x <= 18:
            lower_bounds[x] = (8, 14)
        elif 19 <= x <= 23:
            lower_bounds[x] = (8, 13)
        elif 24 <= x <= 27:
            lower_bounds[x] = (9, 12)
        elif x == 28:
            lower_bounds[x] = (10, 12)
        elif x == 29:
            lower_bounds[x] = (10, 11)
        else:
            lower_bounds[x] = (11, 11)

    # 1. Ground contact shadows (drawn beneath both splayed halves)
    for x, (_, yb) in upper_bounds.items():
        if 3 <= x <= 27:
            col = ink[1] if x in (3, 26, 27) else ink[0]
            put(img, x, yb + 1, col)

    for x, (_, yb) in lower_bounds.items():
        if 3 <= x <= 29 and yb + 1 < 16:
            col = ink[1] if x in (3, 4, 27, 28, 29) else ink[0]
            put(img, x, yb + 1, col)

    # 2. Draw back/upper tapered aloe half (3/4 view: wide pale gel top face + sawtooth edges + green rind depth)
    put(img, 1, 4, fol[0])
    put(img, 1, 5, fol[0])

    for x, (yt, yb) in upper_bounds.items():
        if x == 2:
            put(img, x, 3, fol[0])
            put(img, x, 4, fol[3])
            put(img, x, 5, fol[2])
            put(img, x, 6, fol[0])
        elif x == 3:
            put(img, x, 2, fol[0])
            put(img, x, 3, mid[6])
            put(img, x, 4, cwh[5])
            put(img, x, 5, fol[3])
            put(img, x, 6, fol[0])
        elif 4 <= x <= 14:
            # Back dark green sawtooth rim
            put(img, x, 1, fol[0])
            if x in (5, 9, 13):
                put(img, x, 0, fol[0])
                put(img, x, 1, fol[6])
            # Pale watery gel top plane (3px tall)
            put(img, x, 2, gls[5] if x % 3 == 0 else mid[6])
            if x in (6, 7, 11, 12):
                put(img, x, 3, wht[6])
            else:
                put(img, x, 3, cwh[5] if x % 2 == 0 else gls[6])
            put(img, x, 4, mid[7] if x % 2 == 0 else gls[6])
            # Front sawtooth rim + 3/4 outer rind shadow
            if x in (6, 10, 14):
                put(img, x, 5, fol[6])
            else:
                put(img, x, 5, fol[3] if x < 11 else fol[2])
            put(img, x, 6, fol[0])
        elif 15 <= x <= 19:
            put(img, x, 1, fol[0])
            if x == 17:
                put(img, x, 0, fol[0])
                put(img, x, 1, fol[6])
            put(img, x, 2, wht[6] if x == 16 else cwh[5])
            put(img, x, 3, mid[7] if x % 2 == 0 else gls[6])
            put(img, x, 4, fol[6] if x == 18 else fol[3])
            put(img, x, 5, fol[0])
        elif 20 <= x <= 23:
            put(img, x, 1, fol[0])
            if x == 21:
                put(img, x, 0, fol[0])
                put(img, x, 1, fol[6])
            put(img, x, 2, gls[6] if x < 22 else mid[7])
            put(img, x, 3, fol[6] if x == 22 else fol[3])
            put(img, x, 4, fol[0])
        elif 24 <= x <= 26:
            put(img, x, 1, fol[0])
            if x == 25:
                put(img, x, 0, fol[0])
                put(img, x, 1, fol[5])
            put(img, x, 2, mid[6] if x < 26 else fol[3])
            put(img, x, 3, fol[0])
        elif x == 27:
            put(img, x, 1, fol[0])
            put(img, x, 2, fol[2])
            put(img, x, 3, fol[0])
        else:
            put(img, x, 2, fol[0])

    # Shared fleshy cut-hinge bridge at left base
    put(img, 2, 7, fol[0])
    put(img, 3, 7, fol[1])

    # 3. Draw front/lower tapered aloe half (wide pale gel top plane + sawtooth edge + plump 3/4 green front rind)
    put(img, 1, 9, fol[0])
    put(img, 1, 10, fol[0])
    put(img, 1, 11, fol[0])

    for x, (yt, yb) in lower_bounds.items():
        if x == 2:
            put(img, x, 8, fol[0])
            put(img, x, 9, fol[3])
            put(img, x, 10, mid[6])
            put(img, x, 11, fol[2])
            put(img, x, 12, fol[0])
        elif x == 3:
            put(img, x, 8, fol[0])
            put(img, x, 9, mid[6])
            put(img, x, 10, cwh[5])
            put(img, x, 11, fol[4])
            put(img, x, 12, fol[2])
            put(img, x, 13, fol[0])
        elif 4 <= x <= 11:
            # Back green sawtooth edge
            put(img, x, 7, fol[0])
            if x in (4, 8):
                put(img, x, 6, fol[0])
                put(img, x, 7, fol[6])
            # Broad 3px pale translucent gel cut face (top plane)
            put(img, x, 8, gls[5] if x in (6, 10) else mid[6])
            if x in (5, 6, 9, 10):
                put(img, x, 9, wht[6])
            else:
                put(img, x, 9, cwh[5])
            put(img, x, 10, gls[6] if x % 2 == 0 else mid[7])
            # Front dark green sawtooth margin
            if x in (5, 9):
                put(img, x, 11, fol[6])
            else:
                put(img, x, 11, fol[4] if x < 8 else fol[3])
            # Plump 3/4 front & lower succulent green rind
            put(img, x, 12, fol[3] if x < 7 else fol[2])
            put(img, x, 13, fol[1])
            put(img, x, 14, fol[0])
        elif 12 <= x <= 18:
            put(img, x, 8, fol[0])
            if x in (12, 16):
                put(img, x, 7, fol[0])
                put(img, x, 8, fol[6])
            if x in (14, 15):
                put(img, x, 9, wht[6])
            else:
                put(img, x, 9, cwh[5] if x % 2 == 0 else gls[6])
            put(img, x, 10, mid[7] if x % 2 == 1 else mid[6])
            if x in (13, 17):
                put(img, x, 11, fol[6])
            else:
                put(img, x, 11, fol[3])
            put(img, x, 12, fol[2])
            put(img, x, 13, fol[1])
            put(img, x, 14, fol[0])
        elif 19 <= x <= 23:
            put(img, x, 8, fol[0])
            if x == 20:
                put(img, x, 7, fol[0])
                put(img, x, 8, fol[6])
            put(img, x, 9, cwh[5] if x == 19 else gls[6])
            put(img, x, 10, mid[7] if x < 22 else mid[6])
            put(img, x, 11, fol[6] if x == 21 else fol[3])
            put(img, x, 12, fol[2] if x < 21 else fol[1])
            put(img, x, 13, fol[0])
        elif 24 <= x <= 27:
            put(img, x, 9, fol[0])
            if x == 24:
                put(img, x, 8, fol[0])
                put(img, x, 9, fol[6])
            if x <= 25:
                put(img, x, 10, gls[6])
            elif x == 26:
                put(img, x, 10, mid[6])
            else:
                put(img, x, 10, fol[4])
            put(img, x, 11, fol[6] if x == 25 else fol[2])
            put(img, x, 12, fol[0])
        elif x == 28:
            put(img, x, 10, fol[0])
            put(img, x, 11, fol[3])
            put(img, x, 12, fol[0])
        else:
            for y in range(yt, yb + 1):
                put(img, x, y, fol[0])

    return img


def draw_banded_powder_horn():
    """32x16: Broad cream powder horn lying on its outside curve, flat brass cap at thick end, short red stopper at tip."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    crm = PAL["cream"]
    yel = PAL["yellow"]
    red = PAL["red"]
    ink = PAL["ink"]

    # Cream horn body curve (x=7..24): concave upper curve, broad convex outside resting curve on bottom
    horn_bounds = {
        7: (3, 12),
        8: (3, 13),
        9: (3, 13),
        10: (4, 14),
        11: (4, 14),
        12: (4, 14),
        13: (5, 14),
        14: (5, 14),
        15: (5, 14),
        16: (5, 14),
        17: (5, 14),
        18: (5, 13),
        19: (5, 13),
        20: (5, 12),
        21: (5, 12),
        22: (5, 11),
        23: (4, 10),
        24: (4, 9),
    }

    # 1. Contact shadow beneath resting convex outside curve
    hline(draw, 4, 5, 12, ink[1])
    hline(draw, 6, 7, 13, ink[0])
    hline(draw, 8, 9, 14, ink[0])
    put(img, 9, 15, ink[1])
    hline(draw, 10, 18, 15, ink[0])
    hline(draw, 19, 20, 14, ink[0])
    put(img, 19, 15, ink[1])
    hline(draw, 21, 22, 13, ink[0])
    put(img, 23, 12, ink[1])
    put(img, 24, 11, ink[1])

    # 2. Draw broad cream horn body in 3/4 cylindrical shading
    grain_dark = {(11, 10), (12, 10), (13, 10), (18, 9), (19, 9), (21, 8)}
    grain_mid = {(9, 8), (10, 8), (17, 8), (20, 7), (22, 7)}

    for x, (yt, yb) in horn_bounds.items():
        h_col = yb - yt
        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                put(img, x, y, crm[0])
                continue
            rel = (y - yt) / float(h_col)
            # Top plane (~38% height) brightly lit from top-left; front/lower face curved into warm shadow
            if rel <= 0.18:
                col = crm[5] if x < 23 else crm[4]
            elif rel <= 0.36:
                col = crm[6] if x < 23 else crm[5]
            elif rel <= 0.52:
                col = crm[5] if x < 14 else crm[4]
            elif rel <= 0.70:
                col = crm[3]
            elif rel <= 0.84:
                col = crm[2]
            else:
                col = crm[1]

            if (x, y) in grain_dark:
                col = crm[2]
            elif (x, y) in grain_mid:
                col = crm[4]
            put(img, x, y, col)

    # 3. Flat brass cap at the thick left end (x=2..7), angled in 3/4 perspective to show flat end-plate + brass rim collar
    # x=2: left outer rim outline
    for y in range(4, 10):
        put(img, 2, y, yel[0])

    # x=3..4: flat circular brass end-cap face
    put(img, 3, 3, yel[0])
    put(img, 3, 4, yel[5])
    put(img, 3, 5, yel[5])
    put(img, 3, 6, yel[4])
    put(img, 3, 7, yel[3])
    put(img, 3, 8, yel[3])
    put(img, 3, 9, yel[2])
    put(img, 3, 10, yel[0])

    put(img, 4, 2, yel[0])
    put(img, 4, 3, yel[5])
    put(img, 4, 4, yel[4])
    put(img, 4, 5, yel[4])
    put(img, 4, 6, yel[5])  # central brass boss highlight
    put(img, 4, 7, yel[1])  # central brass boss shadow
    put(img, 4, 8, yel[3])
    put(img, 4, 9, yel[2])
    put(img, 4, 10, yel[2])
    put(img, 4, 11, yel[0])

    # x=5: recessed bevel crease separating flat cap face from cylindrical collar band
    put(img, 5, 2, yel[0])
    put(img, 5, 3, yel[4])
    put(img, 5, 4, yel[2])
    put(img, 5, 5, yel[2])
    put(img, 5, 6, yel[2])
    put(img, 5, 7, yel[1])
    put(img, 5, 8, yel[1])
    put(img, 5, 9, yel[1])
    put(img, 5, 10, yel[1])
    put(img, 5, 11, yel[0])

    # x=6..7: elliptical brass collar band wrapping thick horn mouth
    put(img, 6, 2, yel[0])
    put(img, 6, 3, yel[5])
    put(img, 6, 4, yel[5])
    put(img, 6, 5, yel[4])
    put(img, 6, 6, yel[4])
    put(img, 6, 7, yel[3])
    put(img, 6, 8, yel[3])
    put(img, 6, 9, yel[2])
    put(img, 6, 10, yel[2])
    put(img, 6, 11, yel[1])
    put(img, 6, 12, yel[0])

    # Elliptical forward curve of collar at x=7..8
    put(img, 7, 3, yel[0])
    put(img, 7, 4, yel[5])
    put(img, 7, 5, yel[4])
    put(img, 7, 6, yel[3])
    put(img, 7, 7, yel[3])
    put(img, 7, 8, yel[2])
    put(img, 7, 9, yel[2])
    put(img, 7, 10, yel[1])
    put(img, 7, 11, yel[0])
    put(img, 7, 12, yel[0])
    for y in range(5, 10):
        put(img, 8, y, yel[0])

    # 4. Decorative mid-body 3/4 elliptical brass band (x=14..16)
    put(img, 14, 5, yel[0])
    put(img, 15, 5, yel[0])
    put(img, 14, 6, yel[0])
    put(img, 15, 6, yel[5])
    put(img, 16, 6, yel[0])
    for y, c_left, c_right in [
        (7, yel[5], yel[3]),
        (8, yel[4], yel[3]),
        (9, yel[4], yel[0]),  # small brass rivet at (16, 9)
        (10, yel[3], yel[2]),
        (11, yel[2], yel[1]),
        (12, yel[2], yel[1]),
    ]:
        put(img, 14, y, yel[0])
        put(img, 15, y, c_left)
        put(img, 16, y, c_right)
        put(img, 17, y, yel[0])
    put(img, 14, 13, yel[0])
    put(img, 15, 13, yel[1])
    put(img, 16, 13, yel[0])
    put(img, 14, 14, yel[0])
    put(img, 15, 14, yel[2])  # small strap ring lug at bottom
    put(img, 16, 14, yel[0])

    # 5. Brass nozzle ferrule at narrow upturned tip (x=25..26, y=4..8)
    for x in (25, 26):
        put(img, x, 4, yel[0])
        put(img, x, 8, yel[0])
    put(img, 24, 5, yel[0])
    put(img, 24, 6, yel[0])
    put(img, 24, 7, yel[0])
    put(img, 25, 5, yel[5])
    put(img, 25, 6, yel[3])
    put(img, 25, 7, yel[1])
    put(img, 26, 5, yel[4])
    put(img, 26, 6, yel[2])
    put(img, 26, 7, yel[0])

    # 6. Short red stopper protruding from the tip (x=27..30, y=3..7)
    # Stopper neck entering brass ferrule
    put(img, 27, 4, red[0])
    put(img, 27, 5, red[4])
    put(img, 27, 6, red[2])
    put(img, 27, 7, red[0])

    # Flared short stopper head with top-left highlight
    put(img, 28, 3, red[0])
    put(img, 28, 4, red[5])
    put(img, 28, 5, red[3])
    put(img, 28, 6, red[1])
    put(img, 28, 7, red[0])

    put(img, 29, 3, red[0])
    put(img, 29, 4, red[4])
    put(img, 29, 5, red[3])
    put(img, 29, 6, red[1])
    put(img, 29, 7, red[0])

    # Rounded end cap of short red stopper
    put(img, 30, 4, red[0])
    put(img, 30, 5, red[2])
    put(img, 30, 6, red[0])

    return img


def draw_clamp_lid_balm_crock():
    """32x32: Squat blue crock carrying a thick ivory lid under a red wooden crossbar protruding through two raised clay ears."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    blu = PAL["blue"]
    crm = PAL["cream"]
    red = PAL["red"]
    stn = PAL["stone"]
    cwh = PAL["coolwhite"]
    ink = PAL["ink"]

    # 1. Grounded elliptical contact shadow (y=28..30)
    hline(draw, 6, 25, 28, ink[1])
    hline(draw, 5, 26, 29, ink[1])
    hline(draw, 7, 24, 29, ink[0])
    hline(draw, 8, 23, 30, ink[1])
    hline(draw, 10, 21, 30, ink[0])

    # 2. Squat blue crock body (y=13..28) + unglazed stoneware clay foot ring
    crock_rows = {
        13: (6, 25),
        14: (5, 26),
        15: (5, 26),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (4, 27),
        24: (5, 26),
        25: (5, 26),
        26: (6, 25),
        27: (7, 24),
        28: (9, 22),
    }
    crock_mask = {
        (x, y)
        for y, (xl, xr) in crock_rows.items()
        for x in range(xl, xr + 1)
    }

    def is_crock_border(x, y):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in crock_mask:
                return True
        return False

    for (x, y) in sorted(crock_mask):
        xl, xr = crock_rows[y]
        u = (x - xl) / float(max(1, xr - xl))

        # Unglazed stoneware clay foot along curved bottom base
        is_foot = (y == 28) or (y == 27 and (x <= 9 or x >= 22 or (x, 28) not in crock_mask))
        if is_foot:
            if is_crock_border(x, y):
                put(img, x, y, stn[0])
            else:
                if u < 0.30:
                    put(img, x, y, stn[5])
                elif u < 0.62:
                    put(img, x, y, stn[4])
                else:
                    put(img, x, y, stn[2])
            continue

        if is_crock_border(x, y):
            put(img, x, y, blu[0])
            continue

        # 3/4 curved horizontal potter's rib across belly
        dx_norm = (x - 15.5) / 11.5
        curve_dy = 2.2 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
        y_groove = int(round(18.0 + curve_dy))

        # Cylindrical top-left ceramic shading
        if 0.14 <= u <= 0.27 and 17 <= y <= 22:
            col = cwh[5] if (0.18 <= u <= 0.22 and 18 <= y <= 20 and y != y_groove) else blu[5]
        elif u < 0.14:
            col = blu[3] if y > 23 else blu[4]
        elif u < 0.46:
            col = blu[3] if y > 23 else blu[4]
        elif u < 0.72:
            col = blu[2] if y > 24 else blu[3]
        elif x == xr - 1 and 17 <= y <= 23:
            col = blu[2]  # subtle glossy ceramic reflected rim light
        else:
            col = blu[1]

        # Lower belly vertical falloff
        if y >= 25 and col in (blu[4], blu[5]):
            col = blu[3]
        elif y == 26 and col == blu[3]:
            col = blu[2]

        # Potter's sunken glaze groove + lower catch-light ridge
        if y == y_groove:
            col = blu[2] if u < 0.45 else blu[1]
        elif y == y_groove + 1:
            if u < 0.38:
                col = blu[5]
            elif u < 0.68:
                col = blu[4]
            else:
                col = blu[2]

        put(img, x, y, col)

    # 3. Thick ivory lid in strict 3/4 top-down view (elliptical top plane y=5..13 + 3px vertical front rim y=13..16)
    cx, cy = 15.5, 9.2
    rx, ry = 9.6, 4.0
    lid_top_back = {}
    lid_top_front = {}
    lid_bot = {}

    for x in range(6, 26):
        nx = (x - cx) / rx
        span = ry * math.sqrt(max(0.0, 1.0 - nx * nx))
        yt_b = int(round(cy - span))
        yt_f = int(round(cy + span))
        lid_top_back[x] = yt_b
        lid_top_front[x] = yt_f
        lid_bot[x] = yt_f + 3  # 3px thick overhanging ivory slab rim

    # Overhang cast shadow from thick ivory lid onto blue crock neck/shoulder
    for x in range(7, 25):
        sy = lid_bot[x] + 1
        if (x, sy) in crock_mask:
            put(img, x, sy, blu[1] if x < 12 else blu[0])

    # Draw thick front vertical ivory edge first, then top elliptical plane
    for x in range(6, 26):
        yt_f = lid_top_front[x]
        yb = lid_bot[x]
        for y in range(yt_f + 1, yb + 1):
            if x in (6, 25) or y == yb:
                put(img, x, y, crm[0])
            else:
                if x <= 10:
                    put(img, x, y, crm[4])
                elif x <= 15:
                    put(img, x, y, crm[3])
                elif x <= 20:
                    put(img, x, y, crm[2])
                else:
                    put(img, x, y, crm[1])

    # Draw elliptical top plane of thick ivory lid
    for x in range(6, 26):
        yt_b = lid_top_back[x]
        yt_f = lid_top_front[x]
        for y in range(yt_b, yt_f + 1):
            if x in (6, 25) or y == yt_b:
                put(img, x, y, crm[0])
                continue
            # Bright front bevel edge where top plane meets vertical lid thickness
            if y == yt_f:
                put(img, x, y, crm[6] if x <= 16 else crm[5])
                continue

            # Normalized elliptical radius for subtle turned inner ring detail
            er = math.hypot((x - cx) / rx, (y - cy) / ry)
            light_val = (15.5 - x) * 0.06 + (9.2 - y) * 0.12
            if 0.64 <= er <= 0.76:
                col = crm[4] if light_val >= 0.0 else crm[6]
            else:
                if light_val > 0.25:
                    col = crm[6]
                elif light_val > -0.35:
                    col = crm[5]
                else:
                    col = crm[4]
            put(img, x, y, col)

    # 1px contact shadow of wooden crossbar across center of ivory lid top plane
    for x in range(9, 23):
        put(img, x, 12, crm[2] if x < 16 else crm[1])

    # 4. Red wooden crossbar (x=1..30, y=6..11) clamping down across lid and protruding left & right
    # Left chamfered wooden end outline
    for y in range(7, 11):
        put(img, 1, y, red[0])

    # Right chamfered wooden end outline
    for y in range(7, 11):
        put(img, 30, y, red[0])

    grain_top_shade = {4, 11, 15, 20, 28}
    grain_front_dark = {13, 19, 21, 27}

    for x in range(2, 30):
        put(img, x, 6, red[0])   # top back outline
        put(img, x, 11, red[0])  # bottom front outline

        # 3/4 left end-face bevel at x=2
        if x == 2:
            put(img, x, 7, red[4])
            put(img, x, 8, red[4])
            put(img, x, 9, red[2])
            put(img, x, 10, red[2])
            continue

        # Slight aperture occlusion shadow right beside ear slots (x=9 and x=22)
        if x in (9, 22):
            put(img, x, 7, red[3])
            put(img, x, 8, red[2])
            put(img, x, 9, red[1])
            put(img, x, 10, red[1])
            continue

        # 2px lit wooden top plane (y=7..8)
        if x <= 17:
            c7 = red[4] if x in grain_top_shade else red[5]
            c8 = red[5] if x in (3, 10, 12) else red[4]
        else:
            c7 = red[3] if x in grain_top_shade else red[4]
            c8 = red[3]
        put(img, x, 7, c7)
        put(img, x, 8, c8)

        # 2px vertical shaded wooden front face (y=9..10)
        c9 = red[3] if x <= 16 else red[2]
        if x in grain_front_dark:
            c9 = red[1] if x > 16 else red[2]
        c10 = red[2] if x <= 10 else red[1]
        put(img, x, 9, c9)
        put(img, x, 10, c10)

    # 5. Two raised clay ears (left x=4..8, right x=23..27, rising to y=3) with crossbar ends protruding through
    # --- Left Raised Clay Ear ---
    # Arched top plane rising above lid & crossbar
    hline(draw, 5, 7, 3, blu[0])
    put(img, 4, 4, blu[0])
    put(img, 5, 4, blu[5])
    put(img, 6, 4, blu[5])
    put(img, 7, 4, blu[4])
    put(img, 8, 4, blu[0])

    # Upper socket lip at (4, 5) framing the protruding left crossbar end
    put(img, 4, 5, blu[0])
    put(img, 5, 5, blu[4])
    put(img, 6, 5, blu[4])
    put(img, 7, 5, blu[3])
    put(img, 8, 5, blu[0])

    # Front clay ear bridge passing down over the crossbar hole (x=5..8, y=6..11)
    for y in range(6, 12):
        put(img, 5, y, blu[0])
        if y == 6:
            put(img, 6, y, cwh[5])  # glossy ceramic catch-light on left ear shoulder
            put(img, 7, y, blu[3])
        elif y <= 8:
            put(img, 6, y, blu[4])
            put(img, 7, y, blu[3])
        else:
            put(img, 6, y, blu[3])
            put(img, 7, y, blu[2])
        put(img, 8, y, blu[0])

    # Lower socket lip at (4, 12) & seamless flare into left crock shoulder (y=12..15)
    put(img, 4, 12, blu[0])
    put(img, 5, 12, blu[3])
    put(img, 6, 12, blu[4])
    put(img, 7, 12, blu[3])
    put(img, 8, 12, blu[0])

    put(img, 4, 13, blu[0])
    put(img, 5, 13, blu[3])
    put(img, 6, 13, blu[4])
    put(img, 7, 13, blu[3])
    put(img, 8, 13, blu[1])

    put(img, 4, 14, blu[0])
    put(img, 5, 14, blu[3])
    put(img, 6, 14, blu[4])
    put(img, 7, 14, blu[3])

    put(img, 4, 15, blu[0])
    put(img, 5, 15, blu[3])
    put(img, 6, 15, blu[4])

    # --- Right Raised Clay Ear (shaded for top-left lighting) ---
    hline(draw, 24, 26, 3, blu[0])
    put(img, 23, 4, blu[0])
    put(img, 24, 4, blu[4])
    put(img, 25, 4, blu[4])
    put(img, 26, 4, blu[3])
    put(img, 27, 4, blu[0])

    # Upper socket lip at (27, 5) framing the protruding right crossbar end
    put(img, 23, 5, blu[0])
    put(img, 24, 5, blu[3])
    put(img, 25, 5, blu[3])
    put(img, 26, 5, blu[2])
    put(img, 27, 5, blu[0])

    # Front clay ear bridge passing down over the right crossbar hole (x=23..26, y=6..11)
    for y in range(6, 12):
        put(img, 23, y, blu[0])
        if y <= 8:
            put(img, 24, y, blu[3])
            put(img, 25, y, blu[2])
        else:
            put(img, 24, y, blu[2])
            put(img, 25, y, blu[1])
        put(img, 26, y, blu[0])

    # Lower socket lip at (27, 12) & seamless flare into right crock shoulder (y=12..15)
    put(img, 23, 12, blu[0])
    put(img, 24, 12, blu[2])
    put(img, 25, 12, blu[2])
    put(img, 26, 12, blu[1])
    put(img, 27, 12, blu[0])

    put(img, 23, 13, blu[1])
    put(img, 24, 13, blu[2])
    put(img, 25, 13, blu[2])
    put(img, 26, 13, blu[1])
    put(img, 27, 13, blu[0])

    put(img, 24, 14, blu[2])
    put(img, 25, 14, blu[2])
    put(img, 26, 14, blu[1])
    put(img, 27, 14, blu[0])

    put(img, 25, 15, blu[2])
    put(img, 26, 15, blu[1])
    put(img, 27, 15, blu[0])

    return img


def validate_sprite(sprite_id, img, expected_size):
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
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-aloe-leaf", (32, 16), draw_split_aloe_leaf()),
        ("fa-banded-powder-horn", (32, 16), draw_banded_powder_horn()),
        ("fa-clamp-lid-balm-crock", (32, 32), draw_clamp_lid_balm_crock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()