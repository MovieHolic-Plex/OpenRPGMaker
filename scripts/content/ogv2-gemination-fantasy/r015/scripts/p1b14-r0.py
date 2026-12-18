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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def draw_concertina_case():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    red = PAL["red"]
    ink = PAL["ink"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]

    # Soft opaque contact shadow beneath and to the right of the floor case
    hline(img, 4, 29, 29, kuro[0])
    hline(img, 6, 28, 30, asphalt[0])
    vline(img, 30, 15, 28, asphalt[0])
    put(img, 29, 28, kuro[0])

    # Shallow black floor case (3/4 top-down tray: top rim + plush interior + shallow front face)
    # Outer dark outline (kuro[0])
    hline(img, 3, 28, 12, kuro[0])
    vline(img, 2, 13, 27, kuro[0])
    vline(img, 29, 13, 27, kuro[0])
    hline(img, 3, 28, 28, kuro[0])

    # Top back & side rims of the shallow tray
    hline(img, 3, 15, 13, kuro[4])
    hline(img, 16, 28, 13, kuro[3])
    vline(img, 3, 14, 23, kuro[4])
    vline(img, 28, 14, 23, kuro[3])

    # Plush deep crimson/plum interior floor of the shallow case
    rect(img, 4, 14, 27, 22, red[0])
    hline(img, 4, 27, 14, ink[0])
    vline(img, 4, 14, 22, ink[0])
    vline(img, 27, 14, 22, kuro[1])
    hline(img, 5, 26, 21, red[1])
    hline(img, 5, 26, 22, ink[0])

    # Front rim top plane (y=23..24) and shallow front wall (y=25..27)
    hline(img, 3, 18, 23, kuro[3])
    hline(img, 19, 28, 23, kuro[2])
    hline(img, 3, 13, 24, kuro[5])
    hline(img, 14, 23, 24, kuro[4])
    hline(img, 24, 28, 24, kuro[3])

    hline(img, 3, 20, 25, kuro[2])
    hline(img, 21, 28, 25, kuro[1])
    rect(img, 3, 26, 21, 27, kuro[1])
    rect(img, 22, 26, 28, 27, asphalt[1])
    hline(img, 23, 28, 27, kuro[1])
    vline(img, 3, 25, 26, kuro[3])

    # Two silver/steel case clasps on the shallow front wall
    for cx, hi, mid, lo in [(8, steel[6], steel[5], steel[3]), (22, steel[5], steel[4], steel[2])]:
        put(img, cx, 24, hi)
        put(img, cx + 1, 24, mid)
        put(img, cx, 25, mid)
        put(img, cx + 1, 25, lo)
        put(img, cx, 26, lo)
        put(img, cx + 1, 26, steel[1])
        hline(img, cx, cx + 1, 27, steel[0])

    # Red zigzag bellows (x=11..20), slightly arched/fanned open between the maple ends
    # Columns alternate ridge peaks and folded valleys with top plane (y=4..11) + front pleats (y=11..21)
    pleat_cols = [
        # (x, top_y, bot_y, is_peak)
        (11, 6, 20, False),
        (12, 5, 21, True),
        (13, 6, 20, False),
        (14, 4, 20, True),
        (15, 5, 19, False),
        (16, 4, 20, True),
        (17, 5, 19, False),
        (18, 5, 21, True),
        (19, 6, 20, False),
        (20, 6, 20, True),
    ]
    for x, ty, by, is_peak in pleat_cols:
        put(img, x, ty, red[0])
        put(img, x, by, red[0])
        mid_ridge = ty + 9
        if is_peak:
            # Top plane of lit zigzag ridge
            for y in range(ty + 1, ty + 5):
                put(img, x, y, red[5] if y <= ty + 2 else red[4])
            # Front upper facet approaching hexagonal bellows corner
            for y in range(ty + 5, mid_ridge):
                put(img, x, y, red[4])
            # Gusset fold diamond tip at hexagonal front ridge
            put(img, x, mid_ridge, cream[5] if x in (12, 14, 16, 18) else red[5])
            put(img, x, mid_ridge + 1, red[4])
            # Lower front bellows slope
            for y in range(mid_ridge + 2, by):
                put(img, x, y, red[3] if y < by - 1 else red[2])
        else:
            # Top plane of recessed zigzag valley
            for y in range(ty + 1, ty + 5):
                put(img, x, y, red[2])
            # Front valley shadow crease
            for y in range(ty + 5, mid_ridge):
                put(img, x, y, red[1])
            put(img, x, mid_ridge, red[2])
            for y in range(mid_ridge + 1, by):
                put(img, x, y, red[1] if y < by - 1 else red[0])

    # Left chunky hexagonal maple end (x=4..11, y=5..21)
    left_spans = {
        5: (6, 9),
        6: (5, 10),
        7: (5, 10),
        8: (5, 11),
        9: (5, 11),
        10: (4, 11),
        11: (4, 11),
        12: (4, 11),
        13: (4, 11),
        14: (4, 11),
        15: (4, 11),
        16: (4, 11),
        17: (5, 11),
        18: (5, 11),
        19: (5, 10),
        20: (5, 10),
        21: (6, 9),
    }
    for y, (x1, x2) in left_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                y in (5, 21)
                or x in (x1, x2)
                or (y - 1 in left_spans and (x < left_spans[y - 1][0] or x > left_spans[y - 1][1]))
                or (y + 1 in left_spans and (x < left_spans[y + 1][0] or x > left_spans[y + 1][1]))
            )
            if is_border:
                put(img, x, y, cedar[0])
            elif y <= 8:
                # Clear 3/4 top plane of chunky maple hexagon
                put(img, x, y, cedar[6] if (y == 6 or x <= 7) else cedar[5])
            elif y == 9:
                # Top-to-front hexagonal bevel ridge
                put(img, x, y, cedar[6] if x <= 7 else cedar[5])
            else:
                # Front hexagonal maple face + chunky inner thickness bevel at x=10
                if x == 10:
                    put(img, x, y, cedar[5] if y <= 12 else (cedar[3] if y <= 16 else cedar[2]))
                elif y <= 13:
                    put(img, x, y, cedar[5] if x == x1 + 1 else cedar[4])
                elif y <= 17:
                    put(img, x, y, cedar[3])
                else:
                    put(img, x, y, cedar[2])

    # Left end leather hand strap, fretwork slots, and silver/pearl buttons
    vline(img, 5, 11, 16, darkwood[1])
    vline(img, 6, 10, 11, cha[2])
    vline(img, 6, 16, 17, cha[2])
    for bx, by, col in [(7, 11, steel[6]), (8, 13, steel[6]), (7, 15, steel[5]), (8, 17, steel[4])]:
        put(img, bx, by, col)
    put(img, 9, 12, cedar[1])
    put(img, 9, 15, cedar[1])

    # Right chunky hexagonal maple end (x=20..27, y=6..22, shifted 1px lower for open angle)
    right_spans = {
        6: (22, 25),
        7: (21, 26),
        8: (21, 26),
        9: (20, 26),
        10: (20, 26),
        11: (20, 27),
        12: (20, 27),
        13: (20, 27),
        14: (20, 27),
        15: (20, 27),
        16: (20, 27),
        17: (20, 27),
        18: (20, 26),
        19: (20, 26),
        20: (21, 26),
        21: (21, 26),
        22: (22, 25),
    }
    for y, (x1, x2) in right_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                y in (6, 22)
                or x in (x1, x2)
                or (y - 1 in right_spans and (x < right_spans[y - 1][0] or x > right_spans[y - 1][1]))
                or (y + 1 in right_spans and (x < right_spans[y + 1][0] or x > right_spans[y + 1][1]))
            )
            if is_border:
                put(img, x, y, cedar[0])
            elif y <= 9:
                # 3/4 top plane of right maple hexagon
                put(img, x, y, cedar[6] if x <= 23 else cedar[5])
            elif y == 10:
                put(img, x, y, cedar[5] if x <= 24 else cedar[4])
            else:
                # Chunky left inner thickness bevel (x=21) + front hexagonal face (x=22..26)
                if x == 21:
                    put(img, x, y, cedar[5] if y <= 14 else cedar[4])
                elif y <= 14:
                    put(img, x, y, cedar[4] if x <= 24 else cedar[3])
                elif y <= 18:
                    put(img, x, y, cedar[3] if x <= 24 else cedar[2])
                else:
                    put(img, x, y, cedar[2] if x <= 23 else cedar[1])

    # Right end fretwork slots, pearl buttons, and outer strap loop
    put(img, 22, 13, cedar[1])
    put(img, 22, 16, cedar[1])
    for bx, by, col in [(23, 12, steel[6]), (24, 14, steel[6]), (23, 16, steel[5]), (24, 18, steel[4])]:
        put(img, bx, by, col)
    vline(img, 26, 12, 16, cha[2])
    put(img, 25, 12, darkwood[1])
    put(img, 25, 16, darkwood[1])

    return img


def draw_cupboard_pie_safe():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    midori = PAL["midori"]
    aka = PAL["aka"]
    cha = PAL["cha"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # Soft opaque contact shadow under short feet and recessed skirt
    rect(img, 5, 43, 27, 45, kuro[0])
    hline(img, 6, 27, 46, asphalt[0])
    vline(img, 28, 43, 45, asphalt[0])

    # 3/4 Top plane assembly (y=2..17: 16px tall out of 44px cupboard = 36% of height)
    # 1) Scalloped top back gallery board (3 rounded scallops across x=4..27)
    scallop_crest = {
        4: 4, 5: 3, 6: 2, 7: 2, 8: 2, 9: 2, 10: 3, 11: 4,
        12: 4, 13: 3, 14: 2, 15: 2, 16: 2, 17: 2, 18: 3, 19: 4,
        20: 4, 21: 3, 22: 2, 23: 2, 24: 2, 25: 2, 26: 3, 27: 4,
    }
    vline(img, 3, 4, 16, midori[0])
    vline(img, 28, 4, 16, midori[0])
    for x, top_y in scallop_crest.items():
        put(img, x, top_y, midori[0])
        if top_y + 1 <= 5:
            put(img, x, top_y + 1, midori[7] if x < 20 else midori[6])
        for y in range(top_y + 2, 6):
            put(img, x, y, midori[5] if x < 22 else midori[4])
        put(img, x, 6, midori[3])

    # 2) Broad flat sage-green top board plane (y=7..14, x=4..27)
    for y in range(7, 15):
        for x in range(4, 28):
            if x == 4 or (y == 7 and x <= 16):
                put(img, x, y, midori[7])
            elif x <= 19:
                put(img, x, y, midori[6])
            elif x <= 25:
                put(img, x, y, midori[5])
            else:
                put(img, x, y, midori[4])
    # Plank seams across the top plane
    hline(img, 5, 27, 9, midori[4])
    hline(img, 5, 16, 10, midori[7])
    hline(img, 5, 27, 12, midori[4])
    hline(img, 5, 14, 13, midori[7])

    # 3) Scalloped front overhanging rim of the top board (y=15..17)
    hline(img, 4, 17, 15, midori[7])
    hline(img, 18, 27, 15, midori[6])
    hline(img, 4, 19, 16, midori[4])
    hline(img, 20, 27, 16, midori[3])
    # 4 scalloped lobes overhanging the front face at y=17
    lobe_xs = {(5, 8), (11, 14), (17, 20), (23, 26)}
    put(img, 3, 16, midori[0])
    put(img, 28, 16, midori[0])
    for x in range(4, 28):
        in_lobe = any(a <= x <= b for a, b in lobe_xs)
        if in_lobe:
            put(img, x, 17, midori[3] if x < 20 else midori[2])
            put(img, x, 18, midori[0])
        else:
            put(img, x, 17, midori[0])

    # Narrow sage-green cupboard body (x=4..27, y=18..42)
    vline(img, 4, 18, 45, midori[0])
    vline(img, 27, 18, 45, midori[0])

    for y in range(18, 42):
        for x in range(5, 27):
            # Preserve scalloped shadow outline pixels at y=18
            if y == 18 and img.getpixel((x, y)) == midori[0]:
                continue
            if y == 18:
                put(img, x, y, midori[1])
            elif x == 5:
                put(img, x, y, midori[5])
            elif x == 6:
                put(img, x, y, midori[4])
            elif x == 25:
                put(img, x, y, midori[3])
            elif x == 26:
                put(img, x, y, midori[2])
            else:
                put(img, x, y, midori[4] if x < 19 else midori[3])

    # Door middle rail (y=29..30) and lower rail (y=41)
    hline(img, 7, 18, 29, midori[5])
    hline(img, 19, 24, 29, midori[4])
    hline(img, 7, 17, 30, midori[4])
    hline(img, 18, 24, 30, midori[3])
    hline(img, 5, 17, 41, midori[3])
    hline(img, 18, 26, 41, midori[2])

    # Helper to draw a broad copper mesh panel revealing two golden domed pies
    def draw_mesh_panel(py1, py2, pie_specs):
        # Outer panel bezel (x=7..24, y=py1..py2: 18px wide x 10px tall)
        hline(img, 7, 24, py1, aka[0])
        vline(img, 7, py1, py2, aka[0])
        hline(img, 8, 19, py2, aka[5])
        hline(img, 20, 24, py2, aka[4])
        vline(img, 24, py1 + 1, py2, aka[3])

        # Dark interior + woven copper mesh screen (x=8..23, y=py1+1..py2-1)
        for y in range(py1 + 1, py2):
            for x in range(8, 24):
                if (x + y) % 2 == 0:
                    if x <= 13 and y <= py1 + 4:
                        put(img, x, y, aka[6] if (x + y) % 4 == 0 else aka[5])
                    elif x <= 19:
                        put(img, x, y, aka[4])
                    else:
                        put(img, x, y, aka[3])
                else:
                    put(img, x, y, cha[0] if y < py2 - 2 else aka[1])

        # Golden domed pies sitting on interior shelf behind the copper mesh
        by = py2 - 1
        for px1, pw in pie_specs:
            px2 = px1 + pw - 1
            # Flared pie tin base at y=by
            for x in range(px1 + 1, px2):
                if x <= px1 + 2:
                    put(img, x, by, steel[5])
                elif x >= px2 - 1:
                    put(img, x, by, steel[2])
                else:
                    put(img, x, by, steel[3])
            # Crimped golden pie crust rim at y=by-1
            for x in range(px1, px2 + 1):
                put(img, x, by - 1, yellow[4] if (x - px1) % 2 == 0 else orange[3])
            # Lower golden dome at y=by-2
            for x in range(px1 + 1, px2):
                if x == (px1 + px2) // 2:
                    put(img, x, by - 2, orange[2])  # Vent slit
                elif x < (px1 + px2) // 2:
                    put(img, x, by - 2, yellow[4])
                else:
                    put(img, x, by - 2, yellow[3] if x < px2 - 1 else orange[3])
            # Upper golden dome at y=by-3
            for x in range(px1 + 1, px2):
                if x <= px1 + 2:
                    put(img, x, by - 3, yellow[5])
                elif x < px2 - 1:
                    put(img, x, by - 3, yellow[4])
                else:
                    put(img, x, by - 3, orange[4])
            # Dome peak crown at y=by-4
            for x in range(px1 + 2, px2 - 1):
                put(img, x, by - 4, yellow[5] if x == px1 + 2 else yellow[4])

            # Subtle sparse copper mesh wires crossing in front of the pie
            for y in range(by - 3, by + 1):
                for x in range(px1, px2 + 1):
                    if (x + y) % 4 == 0 and not (y == by - 3 and x == px1 + 2):
                        put(img, x, y, aka[4] if x < 18 else aka[3])

    # Upper and lower broad copper mesh panels revealing golden domed pies
    draw_mesh_panel(19, 28, [(8, 7), (16, 7)])
    draw_mesh_panel(31, 40, [(8, 8), (16, 7)])

    # Small dark hinges on left door stile & brass turn-latch on right stile
    for hy in (22, 35):
        put(img, 6, hy, steel[4])
        put(img, 6, hy + 1, steel[1])
    put(img, 25, 29, yellow[5])
    put(img, 25, 30, yellow[3])
    put(img, 26, 30, yellow[0])

    # Short sage-green feet (y=42..45) with arched lower apron between them
    hline(img, 9, 22, 42, midori[0])
    put(img, 9, 43, midori[0])
    put(img, 22, 43, midori[0])

    # Left foot (x=4..8, y=42..45)
    vline(img, 8, 42, 45, midori[0])
    hline(img, 4, 8, 45, midori[0])
    for y in range(42, 45):
        put(img, 5, y, midori[5])
        put(img, 6, y, midori[4])
        put(img, 7, y, midori[3])

    # Right foot (x=23..27, y=42..45)
    vline(img, 23, 42, 45, midori[0])
    hline(img, 23, 27, 45, midori[0])
    for y in range(42, 45):
        put(img, 24, y, midori[4])
        put(img, 25, y, midori[3])
        put(img, 26, y, midori[2])

    return img


def draw_ice_tongs_block():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    glass = PAL["glass"]
    coolwhite = PAL["coolwhite"]
    straw = PAL["straw"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    random.seed(107)

    # Soft opaque contact shadow beneath the straw pad
    hline(img, 4, 28, 29, kuro[0])
    hline(img, 6, 27, 30, asphalt[0])
    vline(img, 29, 20, 28, asphalt[0])
    put(img, 28, 28, kuro[0])

    # Thick yellow straw pad (3/4 top plane y=16..23 + chunky bundled front edge y=24..28)
    pad_spans = {
        16: (5, 26),
        17: (4, 27),
        18: (3, 28),
        19: (2, 28),
        20: (3, 29),
        21: (3, 28),
        22: (2, 28),
        23: (3, 29),
        24: (3, 28),
        25: (3, 28),
        26: (2, 29),
        27: (3, 28),
        28: (4, 27),
    }
    for y, (x1, x2) in pad_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                y in (16, 28)
                or x in (x1, x2)
                or (y - 1 in pad_spans and (x < pad_spans[y - 1][0] or x > pad_spans[y - 1][1]))
                or (y + 1 in pad_spans and (x < pad_spans[y + 1][0] or x > pad_spans[y + 1][1]))
            )
            if is_border:
                put(img, x, y, straw[0])
            elif y <= 23:
                # Top surface of thick yellow straw pad
                if 5 <= x <= 26 and 18 <= y <= 23:
                    # Damp darkened straw ring right around the melting ice block
                    put(img, x, y, yellow[1] if (x + y) % 2 == 0 else straw[1])
                elif x <= 8:
                    put(img, x, y, yellow[5] if (x + y) % 3 == 0 else yellow[4])
                elif x >= 24:
                    put(img, x, y, yellow[3] if (x + y) % 2 == 0 else straw[3])
                else:
                    put(img, x, y, yellow[4])
            elif y == 24:
                # Upper crest of thick bundled straw front face
                if x in (9, 10, 11, 14, 15, 16, 17, 21):
                    put(img, x, y, yellow[2])  # Damp spots under melt streaks
                elif x < 20:
                    put(img, x, y, yellow[5] if x % 3 == 0 else yellow[4])
                else:
                    put(img, x, y, straw[4])
            else:
                # Chunky front thickness (y=25..27) with woven horizontal straw stalk texture
                if y == 27:
                    put(img, x, y, straw[1] if x > 18 else straw[2])
                elif x in (10, 15, 16) and y == 25:
                    put(img, x, y, yellow[1])  # Soaked meltwater drip into pad
                elif x > 21:
                    put(img, x, y, yellow[2] if (x + y) % 2 == 0 else straw[2])
                else:
                    shades = [yellow[4], yellow[3], straw[4], yellow[3]]
                    put(img, x, y, shades[(x + y * 2) % len(shades)])

    # Extra crisp horizontal straw fiber highlights on the thick pad
    hline(img, 5, 8, 25, yellow[4])
    hline(img, 12, 13, 25, straw[5])
    hline(img, 18, 20, 25, yellow[4])
    hline(img, 6, 9, 26, yellow[3])
    hline(img, 17, 20, 26, straw[4])

    # Single square block of pale blue ice (x=6..25, y=2..23)
    # Upper-right corner (x=19..25, y=2..8) has a chipped silhouette bite
    ice_spans = {
        2: (7, 19),
        3: (6, 20),
        4: (6, 22),
        5: (6, 23),
        6: (6, 23),
        7: (6, 24),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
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
        23: (7, 24),
    }

    for y, (x1, x2) in ice_spans.items():
        for x in range(x1, x2 + 1):
            is_border = (
                y in (2, 23)
                or x in (x1, x2)
                or (y - 1 in ice_spans and (x < ice_spans[y - 1][0] or x > ice_spans[y - 1][1]))
                or (y + 1 in ice_spans and (x < ice_spans[y + 1][0] or x > ice_spans[y + 1][1]))
            )
            if is_border:
                put(img, x, y, glass[0])
            elif y <= 9:
                # 3/4 Top plane of pale blue ice block (9px tall = 41% of ice height)
                if x == 7 or (y == 3 and x <= 17):
                    put(img, x, y, coolwhite[5])
                elif (x + y) in (14, 15):
                    put(img, x, y, coolwhite[5] if (x + y) == 14 else coolwhite[4])
                elif x >= 15 and y >= 6:
                    put(img, x, y, glass[5])
                else:
                    put(img, x, y, glass[6])
            elif y == 10:
                # Sharp frosted front-top horizontal rim (intact on x=7..18)
                put(img, x, y, coolwhite[5] if x <= 18 else glass[5])
            else:
                # Front face base ice gradient (y=11..22)
                if y <= 15:
                    put(img, x, y, glass[5] if x <= 21 else glass[4])
                elif y <= 19:
                    if x <= 11:
                        put(img, x, y, glass[5])
                    elif x <= 21:
                        put(img, x, y, glass[4])
                    else:
                        put(img, x, y, glass[3])
                else:
                    if x <= 11:
                        put(img, x, y, glass[4])
                    elif x <= 20:
                        put(img, x, y, glass[3])
                    else:
                        put(img, x, y, glass[2])
                # Left inner vertical translucent edge highlight
                if x == 7 and 11 <= y <= 19:
                    put(img, x, y, glass[6])

    # Sculpted chipped upper-right corner facets (concoidal stepped fracture across x=18..24, y=4..13)
    # Inner fracture boundary step line separating intact top/front from chipped pocket
    fracture_rim = [(19, 4), (19, 5), (18, 6), (18, 7), (18, 8), (18, 9), (19, 10), (20, 11), (21, 12), (22, 12), (23, 11), (24, 10)]
    for fx, fy in fracture_rim:
        put(img, fx, fy, glass[3])

    # Bright crystalline stepped facets inside the chipped corner
    upper_chip_facet = [(20, 4), (20, 5), (21, 5), (19, 6), (20, 6), (19, 7), (20, 7), (19, 8), (19, 9)]
    for fx, fy in upper_chip_facet:
        put(img, fx, fy, coolwhite[5] if fx <= 20 and fy <= 7 else glass[6])

    # Sharp internal step ridge inside the chip
    inner_step = [(21, 6), (21, 7), (20, 8), (20, 9), (21, 10), (22, 10), (23, 9)]
    for fx, fy in inner_step:
        put(img, fx, fy, glass[2] if fy >= 9 else glass[3])

    # Lower angled fracture plane on upper-right corner
    lower_chip_facet = [(22, 6), (22, 7), (23, 7), (21, 8), (22, 8), (23, 8), (21, 9), (22, 9), (24, 9), (20, 10), (23, 10)]
    for fx, fy in lower_chip_facet:
        put(img, fx, fy, coolwhite[4] if (fx + fy) % 3 == 0 else glass[5])

    # Broad vertical melt streaks down the front face of the ice block
    # Streak 1: Left broad melt channel (x=9..11, y=10..22)
    put(img, 10, 10, glass[6])  # Rounded melt notch spilling over top rim
    for y in range(11, 23):
        put(img, 9, y, glass[3] if y < 22 else glass[4])
        put(img, 10, y, coolwhite[5] if y in (12, 13, 19, 20) else glass[6])
        if y <= 16 or y >= 20:
            put(img, 11, y, glass[6])
        else:
            put(img, 11, y, glass[5])
    put(img, 12, 22, glass[6])

    # Streak 2: Center broad 4px melt channel (x=14..17, y=10..22)
    put(img, 15, 10, glass[6])
    put(img, 16, 10, glass[5])
    for y in range(11, 23):
        put(img, 14, y, glass[2] if 17 <= y <= 20 else glass[3])
        put(img, 15, y, coolwhite[5] if y in (11, 12, 13, 14, 19, 20) else glass[6])
        put(img, 16, y, coolwhite[5] if y == 20 else glass[6])
        put(img, 17, y, glass[6] if y >= 18 else glass[5])
    put(img, 13, 22, glass[5])
    put(img, 18, 22, glass[6])

    # Streak 3: Right melt streak draining from the chipped upper corner (x=20..22, y=13..22)
    for y in range(13, 23):
        put(img, 20, y, glass[2] if y >= 17 else glass[3])
        put(img, 21, y, coolwhite[5] if y in (16, 17) else glass[6])
        if y >= 15:
            put(img, 22, y, glass[5])

    # Small chipped ice shard & meltwater glint resting on the right straw pad below the chipped corner
    put(img, 26, 20, glass[0])
    put(img, 27, 20, glass[0])
    put(img, 25, 21, glass[0])
    put(img, 26, 21, coolwhite[5])
    put(img, 27, 21, glass[5])
    put(img, 28, 21, glass[0])
    put(img, 26, 22, glass[0])
    put(img, 27, 22, glass[0])

    # Tiny meltwater droplets glistening on the front straw pad
    put(img, 10, 24, glass[6])
    put(img, 15, 24, glass[6])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-concertina-case", (32, 32), draw_concertina_case()),
        ("fa-cupboard-pie-safe", (32, 48), draw_cupboard_pie_safe()),
        ("fa-ice-tongs-block", (32, 32), draw_ice_tongs_block()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()