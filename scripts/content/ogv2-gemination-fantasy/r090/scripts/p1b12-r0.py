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


C = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in C.values()
    for rgba in shades
}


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


def spans_to_set(spans):
    pts = set()
    for y, segs in spans.items():
        if isinstance(segs[0], int):
            segs = [segs]
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                pts.add((x, y))
    return pts


def outline_and_fill_set(img, pts, outline_color, fill_color):
    for x, y in pts:
        is_edge = (
            (x - 1, y) not in pts
            or (x + 1, y) not in pts
            or (x, y - 1) not in pts
            or (x, y + 1) not in pts
        )
        px(img, x, y, outline_color if is_edge else fill_color)


def draw_horseshoe_pasty_board():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    w_ramp = C["wood"]
    o_ramp = C["orange"]
    ink = C["ink"]

    # Contact shadow under oval board
    hline(img, 8, 23, 15, ink[0])
    hline(img, 5, 7, 15, ink[1])
    hline(img, 24, 26, 15, ink[1])
    hline(img, 4, 7, 14, ink[1])
    hline(img, 24, 28, 14, ink[0])
    px(img, 29, 13, ink[1])
    px(img, 30, 11, ink[1])

    # Oval serving board top spans (y -> (x0, x1))
    board_top = {
        3: (9, 22),
        4: (5, 26),
        5: (3, 28),
        6: (2, 29),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
        10: (2, 29),
        11: (4, 27),
        12: (8, 23),
    }

    # Extrude board +2px downward for 3/4 front rim depth
    board_all = set()
    for dy in (0, 1, 2):
        for y, (x0, x1) in board_top.items():
            for x in range(x0, x1 + 1):
                board_all.add((x, y + dy))

    for x, y in board_all:
        is_outer = (
            (x - 1, y) not in board_all
            or (x + 1, y) not in board_all
            or (x, y - 1) not in board_all
            or (x, y + 1) not in board_all
        )
        if is_outer:
            px(img, x, y, w_ramp[0])
        else:
            # Front thickness face shading
            if x <= 14:
                px(img, x, y, w_ramp[3])
            elif x <= 22:
                px(img, x, y, w_ramp[2])
            else:
                px(img, x, y, w_ramp[1])

    # Board top surface & front bevel
    top_pts = spans_to_set(board_top)
    for x, y in sorted(top_pts):
        is_outer = (
            (x - 1, y) not in board_all
            or (x + 1, y) not in board_all
            or (x, y - 1) not in board_all
            or (x, y + 1) not in board_all
        )
        if is_outer:
            px(img, x, y, w_ramp[0])
            continue

        is_front_rim = (x, y + 1) not in top_pts
        if is_front_rim:
            if x <= 14:
                px(img, x, y, w_ramp[5])
            elif x <= 21:
                px(img, x, y, w_ramp[4])
            else:
                px(img, x, y, w_ramp[3])
        else:
            if x + y <= 19:
                px(img, x, y, w_ramp[5])
            elif x >= 25:
                px(img, x, y, w_ramp[3])
            else:
                px(img, x, y, w_ramp[4])

    # Subtle wood grain & top-left board catch-light
    vline(img, 2, 7, 9, w_ramp[6])
    px(img, 3, 6, w_ramp[6])
    hline(img, 13, 17, 10, w_ramp[5])
    hline(img, 14, 19, 11, w_ramp[3])
    hline(img, 26, 28, 8, w_ramp[2])

    # Cast shadow from thick horseshoe pasty onto board & inside wide front notch
    hline(img, 12, 19, 8, w_ramp[1])
    hline(img, 12, 19, 9, w_ramp[2])
    px(img, 11, 10, w_ramp[2])
    px(img, 20, 10, w_ramp[1])
    px(img, 20, 11, w_ramp[2])
    vline(img, 28, 6, 9, w_ramp[1])
    px(img, 27, 10, w_ramp[1])
    px(img, 26, 11, w_ramp[1])
    hline(img, 21, 25, 12, w_ramp[2])

    # Thick horseshoe-shaped pasty spans (wide front notch at x=12..19, y=8..12)
    pasty_spans = {
        1: [(10, 21)],
        2: [(7, 24)],
        3: [(5, 26)],
        4: [(4, 27)],
        5: [(4, 27)],
        6: [(4, 27)],
        7: [(4, 27)],
        8: [(4, 11), (20, 27)],
        9: [(4, 11), (20, 27)],
        10: [(5, 11), (20, 26)],
        11: [(5, 11), (20, 26)],
        12: [(6, 10), (21, 25)],
    }
    pasty_pts = spans_to_set(pasty_spans)
    outline_and_fill_set(img, pasty_pts, o_ramp[0], o_ramp[3])

    # Inner arch 3D front crust wall above the wide front notch
    hline(img, 13, 18, 5, o_ramp[3])
    hline(img, 13, 15, 6, o_ramp[2])
    hline(img, 16, 18, 6, o_ramp[1])
    hline(img, 13, 18, 7, o_ramp[0])
    px(img, 12, 7, o_ramp[0])
    px(img, 19, 7, o_ramp[0])

    # Plump golden egg-wash top dome along horseshoe arch and arms
    hline(img, 10, 20, 2, o_ramp[4])
    hline(img, 7, 22, 3, o_ramp[4])
    hline(img, 6, 23, 4, o_ramp[4])
    hline(img, 6, 12, 5, o_ramp[4])
    hline(img, 19, 23, 5, o_ramp[4])
    for y in (6, 7, 8):
        hline(img, 6, 9, y, o_ramp[4])
        hline(img, 22, 24, y, o_ramp[3])
    hline(img, 21, 23, 6, o_ramp[4])
    hline(img, 21, 23, 7, o_ramp[4])

    # Top-left glossy baked highlights
    hline(img, 11, 15, 2, o_ramp[5])
    hline(img, 8, 12, 3, o_ramp[5])
    vline(img, 6, 4, 6, o_ramp[5])
    px(img, 7, 4, o_ramp[5])
    px(img, 7, 5, o_ramp[5])

    # Shaded right & lower outer slopes of pasty
    vline(img, 25, 4, 9, o_ramp[2])
    vline(img, 26, 5, 9, o_ramp[1])
    px(img, 24, 3, o_ramp[2])
    px(img, 23, 2, o_ramp[2])

    # Outer perimeter rope-crimp ticks
    for y in (5, 7, 9):
        px(img, 5, y, o_ramp[2])
        px(img, 26, y, o_ramp[1])
    for y in (6, 8):
        px(img, 5, y, o_ramp[4])
        px(img, 26, y, o_ramp[2])

    # Prominent crimped brown ends framing the wide front notch
    # Left crimped brown end (x=6..10, y=8..11)
    hline(img, 9, 10, 7, o_ramp[2])
    hline(img, 8, 10, 8, o_ramp[2])
    px(img, 10, 8, o_ramp[1])
    for cx in (6, 8, 10):
        px(img, cx, 9, o_ramp[3])
        px(img, cx, 10, o_ramp[2])
        px(img, cx, 11, o_ramp[1])
    for gx in (7, 9):
        px(img, gx, 9, o_ramp[1])
        px(img, gx, 10, o_ramp[1])
        px(img, gx, 11, o_ramp[0])

    # Right crimped brown end (x=21..25, y=8..11)
    hline(img, 21, 22, 7, o_ramp[2])
    hline(img, 21, 23, 8, o_ramp[2])
    px(img, 21, 8, o_ramp[1])
    for cx in (21, 23, 25):
        px(img, cx, 9, o_ramp[3])
        px(img, cx, 10, o_ramp[2])
        px(img, cx, 11, o_ramp[1])
    px(img, 25, 10, o_ramp[1])
    for gx in (22, 24):
        px(img, gx, 9, o_ramp[1])
        px(img, gx, 10, o_ramp[1])
        px(img, gx, 11, o_ramp[0])

    # Baked steam-vent slits on top of arch
    px(img, 11, 3, o_ramp[1])
    px(img, 12, 4, o_ramp[1])
    px(img, 15, 3, o_ramp[1])
    px(img, 16, 3, o_ramp[2])
    px(img, 19, 3, o_ramp[2])
    px(img, 20, 4, o_ramp[1])

    return img


def draw_ale_mug_biscuit_bin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    tin = C["orange"]
    brass = C["yellow"]
    foam = C["white"]
    ink = C["ink"]

    # Contact shadow under square tin
    hline(img, 6, 26, 29, ink[0])
    px(img, 5, 29, ink[1])
    hline(img, 27, 28, 29, ink[1])
    hline(img, 8, 26, 30, ink[1])
    px(img, 27, 28, ink[0])
    px(img, 28, 28, ink[1])
    px(img, 28, 27, ink[1])

    # Square honey-colored biscuit tin body (x=4..27, y=12..28)
    rect(img, 5, 12, 26, 27, tin[3])
    vline(img, 4, 12, 26, tin[0])
    vline(img, 27, 12, 26, tin[0])
    px(img, 5, 27, tin[0])
    px(img, 26, 27, tin[0])
    hline(img, 6, 25, 28, tin[0])

    # Vertical rounded-square tin corner bevels & front shading
    vline(img, 5, 13, 26, tin[4])
    vline(img, 6, 13, 25, tin[5])
    rect(img, 7, 13, 11, 25, tin[4])
    rect(img, 12, 13, 20, 25, tin[3])
    rect(img, 21, 13, 24, 25, tin[2])
    vline(img, 25, 13, 26, tin[2])
    vline(img, 26, 13, 26, tin[1])

    # Embossed ale-tankard fluted panels on left and right of front face
    vline(img, 8, 16, 24, tin[2])
    hline(img, 8, 10, 16, tin[2])
    vline(img, 9, 17, 23, tin[3])
    vline(img, 10, 17, 24, tin[5])
    px(img, 9, 24, tin[5])

    vline(img, 21, 16, 24, tin[1])
    hline(img, 21, 23, 16, tin[1])
    vline(img, 22, 17, 23, tin[2])
    vline(img, 23, 17, 24, tin[3])
    px(img, 22, 24, tin[3])

    # Rolled metal bottom rim
    hline(img, 6, 11, 25, tin[3])
    hline(img, 12, 20, 25, tin[2])
    hline(img, 21, 25, 25, tin[1])
    hline(img, 6, 13, 26, tin[5])
    hline(img, 14, 20, 26, tin[4])
    hline(img, 21, 25, 26, tin[3])
    hline(img, 6, 25, 27, tin[1])

    # Under-lid cast shadow along upper tin wall
    rect(img, 5, 12, 26, 14, tin[1])
    hline(img, 5, 10, 14, tin[2])
    hline(img, 20, 26, 15, tin[1])

    # Brass front clasp (x=12..19, y=14..23) + cast shadow on tin
    hline(img, 13, 19, 22, tin[1])
    vline(img, 20, 16, 21, tin[1])
    hline(img, 14, 18, 24, tin[1])

    rect(img, 12, 14, 19, 21, brass[0])
    rect(img, 13, 15, 18, 20, brass[4])
    vline(img, 13, 15, 19, brass[5])
    hline(img, 13, 17, 15, brass[5])
    vline(img, 17, 16, 20, brass[3])
    vline(img, 18, 16, 20, brass[2])
    hline(img, 13, 18, 20, brass[2])

    # Lower brass latch toggle
    rect(img, 14, 21, 17, 23, brass[0])
    hline(img, 15, 16, 21, brass[5])
    px(img, 15, 22, brass[4])
    px(img, 16, 22, brass[2])

    # Corner brass rivets & cast shadow under drooping foam lobe
    px(img, 13, 19, brass[1])
    px(img, 18, 19, brass[1])
    hline(img, 13, 18, 18, brass[1])
    hline(img, 14, 17, 19, brass[1])

    # Three rolling lobes of white ale foam lid
    lobe1_spans = {
        2: (7, 13),
        3: (5, 15),
        4: (4, 16),
        5: (3, 16),
        6: (3, 16),
        7: (3, 16),
        8: (3, 16),
        9: (3, 16),
        10: (3, 16),
        11: (3, 15),
        12: (4, 13),
        13: (5, 10),
    }
    lobe2_spans = {
        2: (18, 23),
        3: (16, 25),
        4: (15, 27),
        5: (15, 28),
        6: (15, 28),
        7: (15, 28),
        8: (15, 28),
        9: (15, 28),
        10: (15, 28),
        11: (15, 28),
        12: (16, 28),
        13: (18, 27),
        14: (21, 25),
    }
    lobe3_spans = {
        6: (12, 19),
        7: (10, 21),
        8: (9, 22),
        9: (9, 22),
        10: (9, 22),
        11: (9, 22),
        12: (9, 21),
        13: (10, 20),
        14: (13, 18),
        15: (13, 18),
        16: (13, 18),
        17: (13, 18),
        18: (14, 17),
        19: (15, 16),
    }

    l1 = spans_to_set(lobe1_spans)
    l2 = spans_to_set(lobe2_spans)
    l3 = spans_to_set(lobe3_spans)
    foam_all = l1 | l2 | l3

    def is_foam_outline(x, y):
        return (
            (x - 1, y) not in foam_all
            or (x + 1, y) not in foam_all
            or (x, y - 1) not in foam_all
            or (x, y + 1) not in foam_all
        )

    # Base fill and outer outline of combined foam lid
    outline_and_fill_set(img, foam_all, foam[0], foam[5])

    # Shade Lobe 1 (top-left rolling lobe)
    for x, y in l1 - l3:
        if is_foam_outline(x, y):
            continue
        if y <= 7 and x <= 12:
            px(img, x, y, foam[6])
        elif y >= 12:
            px(img, x, y, foam[2])
        elif y == 11:
            px(img, x, y, foam[3])
        elif y == 10 and x <= 7:
            px(img, x, y, foam[4])
        else:
            px(img, x, y, foam[5])

    # Shade Lobe 2 (right rolling lobe)
    for x, y in l2 - l3:
        if is_foam_outline(x, y):
            continue
        if 17 <= x <= 22 and 3 <= y <= 6:
            px(img, x, y, foam[6])
        elif x <= 23 and y <= 9:
            px(img, x, y, foam[5])
        elif x >= 26 or y >= 12:
            px(img, x, y, foam[2] if y < 13 and x < 27 else foam[1])
        elif x >= 24 or y == 11:
            px(img, x, y, foam[3])
        else:
            px(img, x, y, foam[4])

    # Valley crease between Lobe 1 and Lobe 2
    px(img, 15, 3, foam[0])
    px(img, 15, 4, foam[1])
    px(img, 16, 4, foam[3])
    px(img, 14, 5, foam[1])
    px(img, 15, 5, foam[2])

    # Shade Lobe 3 (front-center rolling lobe drooping over brass clasp)
    for x, y in l3:
        if is_foam_outline(x, y):
            continue
        on_l3_upper_seam = (
            (x, y - 1) not in l3
            or ((x - 1, y) not in l3 and y <= 11)
            or ((x + 1, y) not in l3 and y <= 11)
        )
        if on_l3_upper_seam and y <= 11:
            px(img, x, y, foam[2] if x <= 14 else foam[1])
        elif y <= 12:
            if 11 <= x <= 16 and 8 <= y <= 10:
                px(img, x, y, foam[6])
            elif x >= 20:
                px(img, x, y, foam[2])
            elif x == 19 or y == 12:
                px(img, x, y, foam[3] if x >= 17 else foam[4])
            else:
                px(img, x, y, foam[5])
        else:
            # Drooping foam tongue over brass clasp (y=13..18)
            if y == 18:
                px(img, x, y, foam[2] if x == 15 else foam[1])
            elif x == 14 and 14 <= y <= 16:
                px(img, x, y, foam[6])
            elif x == 15 and y == 15:
                px(img, x, y, foam[6])
            elif x <= 15 and y <= 16:
                px(img, x, y, foam[5])
            elif x == 17:
                px(img, x, y, foam[2])
            else:
                px(img, x, y, foam[3] if y >= 16 else foam[4])

    # Frothy ale-foam bubble dimples
    px(img, 7, 9, foam[3])
    px(img, 8, 9, foam[6])
    px(img, 23, 7, foam[2])
    px(img, 22, 7, foam[5])
    px(img, 18, 10, foam[3])
    px(img, 17, 10, foam[5])

    return img


def draw_bards_boot_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = C["red"]
    cream = C["cream"]
    dwood = C["darkwood"]
    brass = C["yellow"]
    ink = C["ink"]

    # Contact shadow under heel-down base, arch gap, and projecting square toe
    hline(img, 5, 13, 27, ink[0])
    px(img, 4, 27, ink[1])
    hline(img, 6, 12, 28, ink[1])
    hline(img, 12, 14, 26, ink[0])
    hline(img, 13, 14, 28, ink[1])
    hline(img, 15, 27, 29, ink[0])
    px(img, 14, 29, ink[1])
    px(img, 28, 29, ink[1])
    hline(img, 16, 26, 30, ink[1])
    px(img, 27, 28, ink[0])
    px(img, 28, 28, ink[1])

    # Stacked heel block standing flat heel-down (x=5..11, y=22..26)
    rect(img, 5, 22, 11, 26, dwood[0])
    hline(img, 6, 7, 23, dwood[5])
    hline(img, 8, 9, 23, dwood[4])
    px(img, 10, 23, dwood[2])
    hline(img, 6, 7, 24, dwood[3])
    hline(img, 8, 9, 24, dwood[2])
    px(img, 10, 24, dwood[1])
    hline(img, 6, 7, 25, dwood[4])
    hline(img, 8, 9, 25, dwood[3])
    px(img, 10, 25, dwood[1])

    # Stepped arch sole between heel and square forefoot
    hline(img, 12, 13, 23, dwood[3])
    hline(img, 12, 13, 24, dwood[0])
    px(img, 14, 24, dwood[4])
    px(img, 14, 25, dwood[3])
    px(img, 14, 26, dwood[0])

    # Square toe stitched welt & flat front sole (x=14..27, y=26..28)
    px(img, 14, 27, dwood[0])
    px(img, 27, 26, dwood[0])
    px(img, 27, 27, dwood[0])
    hline(img, 15, 26, 28, dwood[0])
    hline(img, 15, 20, 27, dwood[3])
    hline(img, 21, 24, 27, dwood[2])
    hline(img, 25, 26, 27, dwood[1])
    hline(img, 15, 25, 26, dwood[4])
    px(img, 26, 26, dwood[2])
    for sx in (16, 18, 20, 22, 24):
        px(img, sx, 26, cream[4])

    # Fat red leather boot shaft, cuff, instep, and boxy projecting square toe
    boot_spans = {
        10: (4, 24),
        11: (4, 24),
        12: (4, 24),
        13: (4, 24),
        14: (4, 24),
        15: (5, 23),
        16: (5, 22),
        17: (5, 22),
        18: (5, 23),
        19: (5, 24),
        20: (5, 25),
        21: (5, 26),
        22: (5, 27),
        23: (12, 27),
        24: (14, 27),
        25: (15, 27),
    }
    boot_pts = spans_to_set(boot_spans)
    for x, y in boot_pts:
        x0, x1 = boot_spans[y]
        if x == x0 or x == x1:
            px(img, x, y, red[0])
        else:
            px(img, x, y, red[3])

    # Wide flared red leather cuff shading (y=11..15)
    for y in range(11, 15):
        hline(img, 6, 11, y, red[4])
        hline(img, 8, 9, y, red[5])
        hline(img, 12, 17, y, red[3])
        hline(img, 18, 20, y, red[2])
        hline(img, 21, 23, y, red[1])
    hline(img, 6, 17, 15, red[2])
    hline(img, 18, 22, 15, red[1])
    hline(img, 6, 12, 16, red[2])
    hline(img, 13, 21, 16, red[1])

    # Plump rounded shaft & heel counter shading (y=17..22)
    for y in range(17, 23):
        px(img, 6, y, red[3])
        hline(img, 7, 11, y, red[4])
        if 18 <= y <= 20:
            hline(img, 8, 9, y, red[5])
        if y <= 18:
            hline(img, 17, 19, y, red[2])
            hline(img, 20, 21, y, red[1])
    hline(img, 6, 11, 22, red[2])

    # Natural ankle flex fold at instep transition
    hline(img, 12, 19, 18, red[2])
    hline(img, 13, 18, 19, red[4])

    # Projecting square toe box: flat lit top plane (y=19..22)
    hline(img, 14, 21, 19, red[4])
    hline(img, 22, 23, 19, red[3])

    hline(img, 14, 22, 20, red[4])
    hline(img, 15, 18, 20, red[5])
    hline(img, 23, 24, 20, red[3])

    hline(img, 15, 23, 21, red[4])
    hline(img, 15, 19, 21, red[5])
    hline(img, 24, 25, 21, red[3])

    # Razor-crisp horizontal front crest of the square toe box (y=22, x=15..26)
    hline(img, 12, 14, 22, red[3])
    hline(img, 15, 21, 22, red[5])
    hline(img, 22, 25, 22, red[4])
    px(img, 26, 22, red[3])

    # Left forefoot wall & vertical front-left corner of square toe
    hline(img, 13, 14, 23, red[3])
    vline(img, 15, 23, 24, red[4])
    px(img, 15, 25, red[3])

    # Blunt vertical square front cliff of the toe (x=16..26, y=23..25)
    rect(img, 16, 23, 21, 25, red[2])
    rect(img, 22, 23, 26, 25, red[1])

    # Stretched cream rawhide drum apron & V-tabs over wide upper cuff (y=10..13)
    px(img, 5, 10, cream[0])
    px(img, 23, 10, cream[0])
    px(img, 5, 11, cream[0])
    px(img, 23, 11, cream[0])
    hline(img, 6, 14, 11, cream[4])
    hline(img, 15, 19, 11, cream[3])
    hline(img, 20, 22, 11, cream[2])

    # Scalloped V-tabs & brass tension tacks
    hline(img, 6, 22, 12, cream[0])
    for tx0, tx1, col, tack_x, tack_col in (
        (7, 8, cream[4], 7, brass[5]),
        (11, 12, cream[5], 12, brass[5]),
        (16, 17, cream[3], 16, brass[4]),
        (20, 21, cream[2], 21, brass[3]),
    ):
        hline(img, tx0, tx1, 12, col)
        hline(img, tx0, tx1, 13, cream[0])
        px(img, tack_x, 14, tack_col)
        px(img, tack_x, 15, red[1])

    # Wide oval cream drumhead stretched across top cuff (x=5..23, y=2..11)
    drum_spans = {
        2: (10, 18),
        3: (7, 21),
        4: (6, 22),
        5: (5, 23),
        6: (5, 23),
        7: (5, 23),
        8: (5, 23),
        9: (6, 22),
        10: (7, 21),
        11: (10, 18),
    }
    drum_pts = spans_to_set(drum_spans)
    for x, y in sorted(drum_pts):
        is_edge = (
            (x - 1, y) not in drum_pts
            or (x + 1, y) not in drum_pts
            or (x, y - 1) not in drum_pts
            or (x, y + 1) not in drum_pts
        )
        if is_edge:
            if y >= 9 and 7 <= x <= 21 and (x, y + 1) not in drum_pts:
                # Front cuff hoop ridge where drumskin wraps over cuff rim
                if x <= 14:
                    px(img, x, y, cream[6])
                elif x <= 18:
                    px(img, x, y, cream[5])
                else:
                    px(img, x, y, cream[3])
            else:
                px(img, x, y, cream[0])
        else:
            if x + y <= 19:
                px(img, x, y, cream[6])
            elif x >= 19 or (x >= 17 and y >= 8):
                px(img, x, y, cream[3] if x >= 20 else cream[4])
            else:
                px(img, x, y, cream[5])

    # Inner cuff hoop tension crease & center drumskin patina
    hline(img, 10, 17, 4, cream[3])
    px(img, 8, 5, cream[3])
    vline(img, 7, 6, 7, cream[3])
    hline(img, 9, 14, 6, cream[6])
    hline(img, 9, 13, 7, cream[6])
    px(img, 14, 7, cream[4])
    px(img, 15, 6, cream[4])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-horseshoe-pasty-board", (32, 16), draw_horseshoe_pasty_board()),
        ("fa-ale-mug-biscuit-bin", (32, 32), draw_ale_mug_biscuit_bin()),
        ("fa-bards-boot-drum", (32, 32), draw_bards_boot_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()