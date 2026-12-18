import math
import os
import pathlib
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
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


def put_points(img, pts, color):
    for x, y in pts:
        px(img, x, y, color)


def draw_amethyst_tooth(img, tx, ty, height, variant=0):
    ink = RAMPS["ink"]
    pink = RAMPS["pink"]
    navy = RAMPS["navy"]
    rt = RAMPS["rooftile"]
    white = RAMPS["white"]

    if variant == 0:
        px(img, tx, ty, white[6])
        if height >= 2:
            px(img, tx - 1, ty + 1, pink[4])
            px(img, tx, ty + 1, pink[2])
            px(img, tx + 1, ty + 1, rt[1])
        if height >= 3:
            px(img, tx - 1, ty + 2, pink[3])
            px(img, tx, ty + 2, pink[1])
            px(img, tx + 1, ty + 2, ink[1])
        if height >= 4:
            px(img, tx - 1, ty + 3, pink[2])
            px(img, tx, ty + 3, rt[1])
            px(img, tx + 1, ty + 3, ink[0])
    elif variant == 1:
        px(img, tx, ty, white[5])
        if height >= 2:
            px(img, tx - 1, ty + 1, navy[5])
            px(img, tx, ty + 1, navy[4])
            px(img, tx + 1, ty + 1, ink[2])
        if height >= 3:
            px(img, tx - 1, ty + 2, navy[4])
            px(img, tx, ty + 2, navy[3])
            px(img, tx + 1, ty + 2, ink[1])
        if height >= 4:
            px(img, tx - 1, ty + 3, pink[1])
            px(img, tx, ty + 3, ink[1])
            px(img, tx + 1, ty + 3, ink[0])
    else:
        px(img, tx, ty, pink[4])
        if height >= 2:
            px(img, tx, ty + 1, pink[3])
            px(img, tx + 1, ty + 1, rt[1])
        if height >= 3:
            px(img, tx, ty + 2, pink[1])
            px(img, tx + 1, ty + 2, ink[0])


def make_split_geode():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pav = RAMPS["pavement"]
    asp = RAMPS["asphalt"]
    wht = RAMPS["white"]
    ink = RAMPS["ink"]
    rt = RAMPS["rooftile"]
    pink = RAMPS["pink"]

    # --- LEFT GEODE HALF (x=1..15, y=4..25) ---
    # Opaque ground contact shadow
    hline(img, 3, 13, 23, asp[0])
    hline(img, 4, 12, 24, asp[0])
    hline(img, 5, 10, 25, asp[0])

    # Rough grey rock outer shell
    left_rock_poly = [
        (3, 5), (8, 4), (12, 5), (14, 7), (15, 10),
        (15, 18), (13, 22), (9, 23), (4, 22), (2, 19),
        (1, 14), (1, 8),
    ]
    draw.polygon(left_rock_poly, fill=pav[0])
    hline(img, 5, 10, 4, pav[0])
    put_points(img, [(3, 5), (4, 5), (11, 5), (12, 5), (2, 6), (2, 7), (13, 6)], pav[0])

    # 3D cleaved grey rock front & side facets
    draw.polygon([(2, 8), (4, 6), (5, 13), (5, 20), (3, 19), (2, 14)], fill=pav[4])
    draw.polygon([(5, 13), (9, 14), (9, 22), (5, 21)], fill=pav[3])
    draw.polygon([(9, 14), (12, 13), (12, 21), (9, 22)], fill=pav[2])
    draw.polygon([(12, 12), (14, 8), (14, 18), (12, 21)], fill=pav[1])

    # Rock crags, chips, highlights, and strata
    put_points(img, [(2, 8), (2, 9), (2, 10), (3, 12), (3, 13), (4, 14), (5, 14), (6, 14)], pav[5])
    put_points(img, [(7, 15), (8, 15), (4, 15), (3, 15)], pav[4])
    put_points(img, [(3, 17), (4, 18), (5, 21), (6, 21), (7, 22), (8, 22)], pav[2])
    put_points(img, [(6, 18), (7, 18), (7, 19), (8, 19)], pav[1])
    put_points(img, [(10, 16), (11, 16), (13, 9), (13, 10)], pav[3])
    put_points(img, [(10, 17), (11, 17), (9, 21), (10, 21), (11, 20), (12, 20), (12, 21)], pav[1])

    # Thick irregular white quartz rim (3/4 top open face)
    left_rim_poly = [
        (4, 6), (8, 5), (12, 6), (13, 8), (13, 11),
        (12, 13), (8, 14), (4, 13), (2, 11), (2, 8),
    ]
    draw.polygon(left_rim_poly, fill=wht[2])
    draw.polygon([(4, 6), (8, 5), (9, 7), (4, 12), (2, 11), (2, 8)], fill=wht[5])
    put_points(img, [(4, 6), (5, 6), (7, 5), (8, 5), (2, 9), (3, 11), (3, 12)], wht[6])
    put_points(img, [(12, 7), (13, 8), (13, 9), (13, 10)], wht[3])
    put_points(img, [(13, 11), (12, 12), (12, 13)], wht[1])

    # Deep crystal bed base
    left_bed_poly = [
        (5, 7), (8, 6), (11, 7), (12, 9),
        (11, 11), (8, 12), (4, 11), (3, 9),
    ]
    draw.polygon(left_bed_poly, fill=rt[1])
    put_points(img, [(5, 8), (10, 8), (11, 10), (7, 11)], ink[1])

    # Sharp purple crystal points packed across cavity (no dark central circle)
    draw_amethyst_tooth(img, 6, 5, 4, variant=1)
    draw_amethyst_tooth(img, 9, 5, 4, variant=0)
    draw_amethyst_tooth(img, 11, 6, 3, variant=2)
    draw_amethyst_tooth(img, 4, 7, 4, variant=0)
    draw_amethyst_tooth(img, 8, 7, 4, variant=0)
    draw_amethyst_tooth(img, 11, 8, 3, variant=1)
    draw_amethyst_tooth(img, 6, 9, 3, variant=1)
    draw_amethyst_tooth(img, 9, 9, 3, variant=0)
    draw_amethyst_tooth(img, 4, 9, 2, variant=2)
    px(img, 7, 9, pink[3])

    # Re-establish front white quartz lip overlapping front crystal bases
    put_points(img, [(3, 12), (4, 12), (5, 13), (6, 13), (7, 13)], wht[5])
    put_points(img, [(4, 13), (8, 13)], wht[6])
    put_points(img, [(8, 14), (9, 13), (10, 13), (11, 12)], wht[4])
    put_points(img, [(11, 13), (12, 12)], wht[2])
    put_points(img, [(4, 14), (5, 14), (6, 14), (7, 14)], wht[1])
    put_points(img, [(9, 14), (10, 14), (12, 13)], wht[0])

    # Ensure outer rock outline integrity on Left Half
    hline(img, 5, 10, 4, pav[0])
    put_points(img, [(3, 5), (11, 5), (12, 5), (1, 8), (1, 14), (15, 10), (15, 18)], pav[0])

    # --- RIGHT GEODE HALF (x=17..30, y=8..29; col 16 completely transparent gap) ---
    hline(img, 19, 28, 27, asp[0])
    hline(img, 20, 27, 28, asp[0])
    hline(img, 21, 26, 29, asp[0])

    right_rock_poly = [
        (20, 9), (25, 8), (29, 10), (30, 14), (30, 21),
        (28, 26), (23, 28), (19, 26), (17, 21), (17, 13),
    ]
    draw.polygon(right_rock_poly, fill=pav[0])
    hline(img, 22, 26, 8, pav[0])
    put_points(img, [(20, 9), (21, 9), (27, 9), (28, 9), (19, 10), (18, 11), (18, 12)], pav[0])

    # 3D angular rock facets on Right Half
    draw.polygon([(18, 13), (20, 10), (21, 16), (21, 25), (19, 25), (18, 20)], fill=pav[4])
    draw.polygon([(21, 16), (25, 17), (24, 27), (21, 26)], fill=pav[3])
    draw.polygon([(25, 17), (28, 15), (27, 25), (24, 27)], fill=pav[2])
    draw.polygon([(28, 14), (29, 11), (29, 21), (27, 25)], fill=pav[1])

    put_points(img, [(18, 13), (18, 14), (18, 15), (19, 15), (19, 16), (20, 17)], pav[5])
    put_points(img, [(21, 17), (22, 18), (23, 18)], pav[4])
    put_points(img, [(19, 21), (20, 22), (21, 26), (22, 26), (23, 27)], pav[2])
    put_points(img, [(22, 21), (23, 22), (24, 22)], pav[1])
    put_points(img, [(26, 19), (27, 19)], pav[3])
    put_points(img, [(25, 25), (25, 26), (26, 25), (27, 24), (27, 25)], pav[1])

    # Irregular white quartz rim on Right Half
    right_rim_poly = [
        (20, 10), (25, 9), (28, 11), (28, 14),
        (27, 16), (23, 17), (19, 16), (18, 13),
    ]
    draw.polygon(right_rim_poly, fill=wht[2])
    draw.polygon([(20, 10), (25, 9), (25, 11), (20, 15), (18, 13)], fill=wht[5])
    put_points(img, [(21, 10), (24, 9), (25, 9), (18, 13), (19, 14)], wht[6])
    put_points(img, [(28, 11), (28, 12), (28, 13)], wht[3])
    put_points(img, [(28, 14), (27, 15)], wht[1])

    right_bed_poly = [
        (21, 11), (25, 10), (27, 12),
        (26, 14), (23, 15), (20, 14), (19, 12),
    ]
    draw.polygon(right_bed_poly, fill=rt[1])
    put_points(img, [(21, 12), (26, 13)], ink[1])

    # Sharp purple crystal points filling Right Half
    draw_amethyst_tooth(img, 22, 9, 4, variant=0)
    draw_amethyst_tooth(img, 25, 10, 4, variant=1)
    draw_amethyst_tooth(img, 20, 11, 4, variant=1)
    draw_amethyst_tooth(img, 23, 11, 4, variant=0)
    draw_amethyst_tooth(img, 26, 12, 3, variant=0)
    draw_amethyst_tooth(img, 21, 13, 3, variant=0)
    draw_amethyst_tooth(img, 24, 13, 3, variant=1)
    px(img, 22, 13, pink[3])

    # Front quartz rim overlap on Right Half
    put_points(img, [(19, 15), (20, 16), (21, 16), (22, 16)], wht[5])
    put_points(img, [(21, 16), (23, 16)], wht[6])
    put_points(img, [(23, 17), (24, 16), (25, 16), (26, 15)], wht[4])
    put_points(img, [(26, 16), (27, 15)], wht[2])
    put_points(img, [(20, 17), (21, 17), (22, 17)], wht[1])
    put_points(img, [(24, 17), (25, 17), (27, 16)], wht[0])

    # Ensure outer rock crown outline on Right Half
    hline(img, 22, 26, 8, pav[0])
    put_points(img, [(20, 9), (21, 9), (27, 9), (28, 9), (29, 10)], pav[0])

    return img


def make_buttress_root_fan():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    w = RAMPS["wood"]
    dw = RAMPS["darkwood"]
    m = RAMPS["moss"]
    s = RAMPS["soil"]

    # 1. Deep recessed inner root-bay soil pockets (only close to trunk so outer walls fan out cleanly)
    draw.polygon([(12, 21), (21, 20), (21, 24), (14, 24)], fill=s[1])
    hline(img, 14, 21, 24, s[0])
    hline(img, 15, 20, 25, s[0])

    draw.polygon([(26, 20), (35, 21), (33, 24), (26, 24)], fill=s[1])
    hline(img, 26, 33, 24, s[0])
    hline(img, 27, 32, 25, s[0])

    # 2. Central massive tree trunk cylinder & deep shaded alcoves between front plank walls
    for x in range(15, 33):
        if x == 15:
            vline(img, x, 5, 19, w[0])
        elif x in (16, 17):
            vline(img, x, 5, 20, w[4] if x == 16 else w[3])
        elif x == 18:
            vline(img, x, 6, 21, w[3])
        elif 19 <= x <= 22:
            # Alcove B recessed bark behind Plank 2 & Plank 3
            col = w[2] if x == 19 else (w[1] if x == 20 else dw[2])
            vline(img, x, 7, 22, col)
            if x == 21:
                vline(img, x, 11, 21, dw[1])
        elif 23 <= x <= 25:
            vline(img, x, 7, 22, w[2])
        elif 26 <= x <= 29:
            # Alcove C deep shaded recess between Plank 3 & Plank 4
            col = dw[1] if x in (26, 27) else dw[2]
            vline(img, x, 7, 22, col)
            if x == 27:
                vline(img, x, 11, 22, dw[0])
        elif x in (30, 31):
            vline(img, x, 5, 20, w[1] if x == 30 else dw[1])
        else:
            vline(img, x, 5, 19, dw[0])

    # Small moss tufts nestled inside the dark ground bays
    put_points(img, [(17, 23), (18, 22), (19, 23)], m[2])
    put_points(img, [(17, 22), (18, 21)], m[3])
    put_points(img, [(16, 23), (19, 24)], m[0])
    put_points(img, [(28, 23), (29, 22), (30, 23)], m[1])
    px(img, 29, 23, m[2])

    # 3. PLANK 1: Far-Left Buttress Wall (x=2..16, fanning West-Southwest)
    p1_spines = {}
    p1_bases = {}
    for x in range(2, 17):
        t = (16 - x) / 14.0
        p1_spines[x] = int(round(6 + 11.0 * (t ** 0.85)))
        p1_bases[x] = int(round(18 + 4.0 * t))

    for x in range(2, 17):
        ys = p1_spines[x]
        yb = p1_bases[x]
        has_moss = 9 <= x <= 14

        # Continuous top outline along slope
        top_out_start = ys - 1
        if x < 16 and p1_spines[x + 1] < ys - 1:
            top_out_start = p1_spines[x + 1]
        if x <= 15:
            vline(img, x, top_out_start, ys - 1, m[0] if has_moss else w[0])

        # 2px top ridge of plank wall
        if has_moss:
            px(img, x, ys, m[4] if x <= 12 else m[3])
            px(img, x, ys + 1, m[2])
            if x in (11, 13):
                px(img, x, ys + 2, m[1])
        else:
            px(img, x, ys, w[6] if x >= 6 else w[5])
            px(img, x, ys + 1, w[5] if x >= 6 else w[4])

        # Tall flat vertical plank wall
        wall_start = ys + (3 if (has_moss and x in (11, 13)) else 2)
        for y in range(wall_start, yb):
            rel = y - ys
            if x >= 12 and y >= 13:
                col = dw[1]  # Cast shadow pocket behind Plank 2
            elif y == yb - 1:
                col = w[1]
            elif rel == 2:
                col = w[4] if x <= 10 else w[3]
            elif (x + y) % 4 == 0:
                col = w[2]
            else:
                col = w[3]
            px(img, x, y, col)

        px(img, x, yb, w[0])
        if x <= 12:
            px(img, x, yb + 1, s[0])

    # Blunt outer left end cap of Plank 1
    vline(img, 1, p1_spines[2], p1_bases[2], w[0])
    px(img, 1, p1_bases[2] + 1, s[0])

    # 4. PLANK 5: Far-Right Buttress Wall (x=31..45, fanning East-Southeast)
    p5_spines = {}
    p5_bases = {}
    for x in range(31, 46):
        t = (x - 31) / 14.0
        p5_spines[x] = int(round(6 + 11.0 * (t ** 0.85)))
        p5_bases[x] = int(round(17 + 4.0 * t))

    for x in range(31, 46):
        ys = p5_spines[x]
        yb = p5_bases[x]
        has_moss = 32 <= x <= 36

        top_out_start = ys - 1
        if x > 31 and p5_spines[x - 1] < ys - 1:
            top_out_start = p5_spines[x - 1]
        if x >= 32:
            vline(img, x, top_out_start, ys - 1, m[0] if has_moss else w[0])

        # 2px top ridge (shaded slightly cooler/dimmer on right side)
        if has_moss:
            px(img, x, ys, m[3])
            px(img, x, ys + 1, m[2])
        else:
            px(img, x, ys, w[5] if x <= 40 else w[4])
            px(img, x, ys + 1, w[4] if x <= 40 else w[3])

        # Shaded vertical front-right plank wall
        for y in range(ys + 2, yb):
            if x <= 37 and y >= 12:
                col = dw[1]  # Cast shadow behind Plank 4
            elif y == yb - 1:
                col = dw[1]
            elif (x - y) % 4 == 0:
                col = w[1]
            else:
                col = w[2]
            px(img, x, y, col)

        px(img, x, yb, dw[0])
        if x >= 35:
            px(img, x, yb + 1, s[0])

    vline(img, 46, p5_spines[45], p5_bases[45], dw[0])
    px(img, 46, p5_bases[45] + 1, s[0])

    # 5. 3/4 TOP PLANE OF BIG TREE TRUNK BASE (x=16..31, y=2..9) + MOSS CUSHIONS
    trunk_top_outer = [
        (16, 5), (18, 3), (23, 2), (29, 3), (31, 5),
        (31, 7), (28, 9), (24, 9), (19, 9), (16, 7),
    ]
    draw.polygon(trunk_top_outer, fill=w[0])
    draw.polygon(
        [(17, 5), (19, 3), (24, 3), (29, 4), (30, 6), (28, 8), (24, 8), (19, 8), (17, 7)],
        fill=w[3],
    )
    # Weathered brown heartwood cross-section (not golden)
    draw.polygon(
        [(18, 5), (20, 4), (27, 4), (29, 6), (27, 7), (20, 7)],
        fill=w[4],
    )
    hline(img, 20, 26, 4, w[5])
    put_points(img, [(19, 5), (20, 5), (21, 7), (26, 7)], w[5])
    put_points(img, [(20, 6), (21, 4), (25, 4)], w[6])
    # Concentric growth ring & dark central split
    put_points(img, [(21, 5), (22, 4), (26, 5), (27, 6), (25, 7), (22, 7)], w[2])
    hline(img, 22, 25, 5, w[1])
    hline(img, 23, 25, 6, dw[1])

    # Lush green moss pillow blanketing top-left of trunk rim
    hline(img, 18, 23, 1, m[0])
    put_points(img, [(16, 2), (17, 2), (24, 2), (15, 3), (15, 4)], m[0])
    draw.polygon([(16, 3), (18, 2), (23, 2), (24, 3), (22, 5), (18, 6), (16, 5)], fill=m[3])
    put_points(img, [(17, 3), (18, 2), (19, 2), (20, 2), (21, 2), (17, 4), (18, 3), (19, 3)], m[4])
    put_points(img, [(18, 2), (19, 3)], m[5])
    put_points(img, [(17, 5), (18, 5), (19, 5), (21, 4), (22, 4), (23, 4)], m[2])
    put_points(img, [(18, 6), (20, 5), (23, 5)], m[1])

    # Smaller moss pad on upper-right bark collar
    put_points(img, [(28, 2), (29, 2), (30, 3)], m[0])
    put_points(img, [(28, 3), (29, 3), (30, 4)], m[3])
    put_points(img, [(27, 4), (28, 4), (29, 4), (30, 5)], m[2])
    px(img, 29, 5, m[1])

    # 6. PLANK 2: Tall Front-Left Buttress Wall (x=9..19, fanning Southwest)
    p2_spines = {}
    p2_bases = {}
    for x in range(9, 20):
        t = (19 - x) / 10.0
        p2_spines[x] = int(round(8 + 16.0 * (t ** 0.9)))
        p2_bases[x] = int(round(22 + 6.0 * t))

    for x in range(9, 20):
        ys = p2_spines[x]
        yb = p2_bases[x]
        has_moss = 14 <= x <= 17

        # Continuous steep left-top outline (skip inside trunk collar at x>=18)
        if x <= 17:
            out_top = ys - 1
            if p2_spines[x + 1] < ys - 1:
                out_top = p2_spines[x + 1]
            vline(img, x, out_top, ys - 1, m[0] if has_moss else w[0])

        # 2-3px lit flat plank top ridge
        if has_moss:
            px(img, x, ys, m[4])
            px(img, x, ys + 1, m[3])
            px(img, x, ys + 2, m[2])
            if x == 16:
                px(img, x, ys, m[5])
        else:
            px(img, x, ys, w[6] if x <= 16 else w[5])
            px(img, x, ys + 1, w[5])
            if x >= 12:
                px(img, x, ys + 2, w[4])

        # Tall shaded SE-facing vertical plank wall
        wall_top = ys + (3 if (has_moss or x >= 12) else 2)
        for y in range(wall_top, yb):
            if y >= yb - 1 or x == 19:
                col = w[1]
            elif (y - ys) <= 3:
                col = w[3]
            elif (x + y) % 3 == 0:
                col = w[1]
            else:
                col = w[2]
            px(img, x, y, col)

        px(img, x, yb, w[0] if x <= 16 else dw[0])
        if x <= 15:
            px(img, x, yb + 1, s[0])

    # Ensure steep slope left-side outline closure on Plank 2
    for x in range(9, 18):
        if p2_spines[x] > p2_spines[x + 1] + 1:
            vline(img, x, p2_spines[x + 1], p2_spines[x] - 1, m[0] if 14 <= x <= 17 else w[0])
    vline(img, 8, p2_spines[9], p2_bases[9], w[0])
    px(img, 8, p2_bases[9] + 1, s[0])

    # 7. PLANK 4: Tall Front-Right Buttress Wall (x=28..39, fanning Southeast)
    p4_spines = {}
    p4_bases = {}
    for x in range(28, 40):
        t = (x - 28) / 11.0
        p4_spines[x] = int(round(8 + 15.0 * (t ** 0.9)))
        p4_bases[x] = int(round(22 + 5.0 * t))

    for x in range(28, 40):
        ys = p4_spines[x]
        yb = p4_bases[x]
        has_moss = 29 <= x <= 33

        if x >= 30:
            out_top = ys - 1
            if p4_spines[x - 1] < ys - 1:
                out_top = p4_spines[x - 1]
            vline(img, x, out_top, ys - 1, m[0] if has_moss else w[0])

        # 2px lit plank top ridge
        if has_moss:
            px(img, x, ys, m[4] if x <= 31 else m[3])
            px(img, x, ys + 1, m[2])
        else:
            px(img, x, ys, w[6] if x <= 35 else w[5])
            px(img, x, ys + 1, w[5] if x <= 35 else w[4])

        # Broad SW-facing vertical plank wall (catches top-left light)
        for y in range(ys + 2, yb):
            if y == yb - 1:
                col = w[2] if x >= 32 else w[1]
            elif x <= 29 and y >= 18:
                col = w[2]
            elif (y - ys) <= 3:
                col = w[4]
            elif (x - y) % 3 == 0:
                col = w[4]
            else:
                col = w[3]
            px(img, x, y, col)

        px(img, x, yb, dw[0] if x >= 35 else w[0])
        if x >= 33:
            px(img, x, yb + 1, s[0])

    for x in range(30, 40):
        if p4_spines[x] > p4_spines[x - 1] + 1:
            vline(img, x, p4_spines[x - 1], p4_spines[x] - 1, m[0] if 29 <= x <= 33 else w[0])
    vline(img, 40, p4_spines[39], p4_bases[39], dw[0])
    px(img, 40, p4_bases[39] + 1, s[0])

    # Small moss clump clinging to lower wall of Plank 4
    put_points(img, [(33, 24), (34, 24), (35, 25)], m[2])
    px(img, 34, 23, m[3])
    px(img, 35, 24, m[1])

    # 8. PLANK 3: Center-Front Buttress Wall (x=20..26, y=9..29, jutting forward)
    for y in range(9, 29):
        if y <= 11:
            px(img, 22, y, w[4])
            px(img, 23, y, m[4] if y >= 10 else w[5])
            px(img, 24, y, m[3] if y >= 10 else w[4])
            px(img, 25, y, w[1])
        elif y <= 15:
            px(img, 21, y, w[0])
            px(img, 22, y, w[4])
            if y <= 14:
                px(img, 23, y, m[4] if y <= 12 else m[3])
                px(img, 24, y, m[2])
            else:
                px(img, 23, y, w[6])
                px(img, 24, y, w[5])
            px(img, 25, y, w[1])
            px(img, 26, y, dw[0])
        elif y <= 24:
            px(img, 20, y, w[0])
            px(img, 21, y, w[4] if y % 3 != 0 else w[5])
            px(img, 22, y, w[3] if y <= 22 else w[2])
            px(img, 23, y, w[6] if y <= 22 else w[5])
            px(img, 24, y, w[5] if y <= 22 else w[4])
            px(img, 25, y, w[1])
            px(img, 26, y, dw[0])
        elif y <= 27:
            # Blunt front vertical edge of center plank
            px(img, 20, y, w[0])
            px(img, 21, y, w[3] if y == 25 else w[2])
            px(img, 22, y, w[3] if y <= 26 else w[2])
            nose_col = w[4] if y == 25 else (w[3] if y == 26 else w[2])
            px(img, 23, y, nose_col)
            px(img, 24, y, w[3] if y == 25 else w[2])
            px(img, 25, y, w[1])
            px(img, 26, y, dw[0])
        else:
            # y == 28
            px(img, 21, y, w[0])
            px(img, 22, y, w[2])
            px(img, 23, y, w[1])
            px(img, 24, y, w[1])
            px(img, 25, y, dw[0])

    hline(img, 21, 24, 29, w[0])
    px(img, 25, 29, dw[0])
    hline(img, 21, 25, 30, s[0])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-geode", (32, 32), make_split_geode()),
        ("fa-buttress-root-fan", (48, 32), make_buttress_root_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()