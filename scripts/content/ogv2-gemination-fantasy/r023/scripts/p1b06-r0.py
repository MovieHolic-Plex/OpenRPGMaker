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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put_px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def draw_dulcimer():
    """fa-elven-sycamore-dulcimer: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # Soft stepped opaque contact shadow under body and two short feet
    hline(img, 5, 42, 30, pavement[1])
    hline(img, 3, 44, 29, pavement[1])
    hline(img, 4, 43, 28, pavement[1])
    hline(img, 6, 41, 29, pavement[0])
    hline(img, 5, 42, 28, pavement[0])
    hline(img, 6, 41, 27, pavement[0])
    hline(img, 7, 14, 28, ink[0])
    hline(img, 33, 40, 28, ink[0])
    hline(img, 9, 38, 26, ink[0])
    hline(img, 12, 35, 27, ink[0])

    # Two short carved sycamore/cedar feet (left: x=6..13, right: x=34..41, y=24..28)
    # Left foot
    for y in range(24, 29):
        put_px(img, 6, y, cedar[0])
    hline(img, 6, 12, 28, cedar[0])
    put_px(img, 13, 25, cedar[0])
    put_px(img, 13, 26, cedar[0])
    put_px(img, 12, 27, cedar[0])
    for y in range(25, 28):
        put_px(img, 7, y, cedar[5])
        put_px(img, 8, y, cedar[4])
        put_px(img, 9, y, cedar[4])
        put_px(img, 10, y, cedar[3])
        put_px(img, 11, y, cedar[2])
    put_px(img, 12, 25, cedar[2])
    put_px(img, 12, 26, cedar[1])
    hline(img, 7, 12, 24, cedar[1])

    # Right foot (shaded slightly darker from top-left light)
    for y in range(24, 29):
        put_px(img, 41, y, cedar[0])
    hline(img, 35, 41, 28, cedar[0])
    put_px(img, 34, 25, cedar[0])
    put_px(img, 34, 26, cedar[0])
    put_px(img, 35, 27, cedar[0])
    for y in range(25, 28):
        put_px(img, 36, y, cedar[4])
        put_px(img, 37, y, cedar[3])
        put_px(img, 38, y, cedar[3])
        put_px(img, 39, y, cedar[2])
        put_px(img, 40, y, cedar[1])
    put_px(img, 35, 25, cedar[3])
    put_px(img, 35, 26, cedar[2])
    hline(img, 35, 40, 24, cedar[1])

    # Front trapezoid body / resonance box face (y=16..24, x=2..45)
    # Overhang shadow line at y=16
    put_px(img, 2, 16, cedar[0])
    put_px(img, 45, 16, cedar[0])
    hline(img, 3, 23, 16, cedar[3])
    hline(img, 24, 44, 16, cedar[2])

    # Main front cabinet apron y=17..22
    for y in range(17, 23):
        put_px(img, 2, y, cedar[0])
        put_px(img, 45, y, cedar[0])
        put_px(img, 3, y, cedar[5])
        put_px(img, 4, y, cedar[4])
        put_px(img, 5, y, cedar[3])
        put_px(img, 23, y, cedar[4])
        put_px(img, 24, y, cedar[2])
        put_px(img, 42, y, cedar[3])
        put_px(img, 43, y, cedar[2])
        put_px(img, 44, y, cedar[1])

    hline(img, 6, 22, 17, cedar[4])
    hline(img, 25, 41, 17, cedar[3])
    hline(img, 6, 22, 22, cedar[4])
    hline(img, 25, 41, 22, cedar[2])

    # Pale sycamore inlaid front panels with elven leaf-scroll relief (y=18..21)
    rect(img, 6, 18, 22, 21, cream[4])
    hline(img, 6, 22, 18, cream[2])
    vline(img, 22, 18, 21, cream[2])
    hline(img, 7, 21, 21, cream[5])
    # Relief scroll left panel
    for px_x in (9, 12, 15, 18):
        put_px(img, px_x, 19, cream[2])
        put_px(img, px_x + 1, 20, cream[3])
        put_px(img, px_x + 1, 19, cream[5])

    rect(img, 25, 18, 41, 21, cream[3])
    hline(img, 25, 41, 18, cream[1])
    vline(img, 41, 18, 21, cream[1])
    hline(img, 26, 40, 21, cream[4])
    # Relief scroll right panel
    for px_x in (28, 31, 34, 37):
        put_px(img, px_x, 19, cream[1])
        put_px(img, px_x + 1, 20, cream[2])
        put_px(img, px_x + 1, 19, cream[4])

    # Base molding at y=23..24
    put_px(img, 2, 23, cedar[0])
    put_px(img, 45, 23, cedar[0])
    hline(img, 3, 20, 23, cedar[5])
    hline(img, 21, 35, 23, cedar[4])
    hline(img, 36, 44, 23, cedar[2])
    hline(img, 3, 44, 24, cedar[0])

    # Top plane trapezoid (y=5..15, ~44% of total height)
    trap_bounds = {
        5: (10, 37),
        6: (9, 38),
        7: (8, 39),
        8: (7, 40),
        9: (7, 40),
        10: (6, 41),
        11: (5, 42),
        12: (4, 43),
        13: (4, 43),
        14: (3, 44),
        15: (2, 45),
    }

    # Back outline y=5 & back molding y=6
    hline(img, 10, 37, 5, cedar[0])
    put_px(img, 9, 6, cedar[0])
    put_px(img, 38, 6, cedar[0])
    hline(img, 10, 23, 6, cedar[5])
    hline(img, 24, 37, 6, cedar[4])

    # Front top bevel rail y=15
    put_px(img, 2, 15, cedar[0])
    put_px(img, 45, 15, cedar[0])
    hline(img, 3, 19, 15, cedar[6])
    hline(img, 20, 34, 15, cedar[5])
    hline(img, 35, 44, 15, cedar[4])

    # Soundboard and slanted left/right pinblocks (y=7..14)
    rng = random.Random(101)
    for y in range(7, 15):
        xl, xr = trap_bounds[y]
        put_px(img, xl, y, cedar[0])
        put_px(img, xr, y, cedar[0])

        # Left slanted pinblock (lit from top-left)
        put_px(img, xl + 1, y, cedar[5])
        put_px(img, xl + 2, y, cedar[5])
        put_px(img, xl + 3, y, cedar[4])
        put_px(img, xl + 4, y, cedar[2])

        # Right slanted pinblock (shaded)
        put_px(img, xr - 4, y, cedar[1])
        put_px(img, xr - 3, y, cedar[3])
        put_px(img, xr - 2, y, cedar[3])
        put_px(img, xr - 1, y, cedar[2])

        # Pale sycamore soundboard interior
        sb_l = xl + 5
        sb_r = xr - 5
        for x in range(sb_l, sb_r + 1):
            if y == 7:
                col = cream[3] if x < 24 else cream[2]
            else:
                diag = x + y
                if diag < 28:
                    col = cream[6] if (x % 5 == 0 and y == 8) else cream[5]
                elif diag < 41:
                    col = cream[4]
                else:
                    col = cream[3]
                if rng.random() < 0.08 and col == cream[4]:
                    col = cream[3]
            put_px(img, x, y, col)

    # Dark leaf-shaped sound holes near all four corners of the pale sycamore soundboard
    # Upper-left leaf hole
    ul_leaf = [(15, 8), (16, 8), (14, 9), (15, 9)]
    for lx, ly in ul_leaf:
        put_px(img, lx, ly, darkwood[0])
    put_px(img, 15, 7, cream[2])
    put_px(img, 13, 9, cream[2])

    # Upper-right leaf hole
    ur_leaf = [(31, 8), (32, 8), (32, 9), (33, 9)]
    for lx, ly in ur_leaf:
        put_px(img, lx, ly, darkwood[0])
    put_px(img, 32, 7, cream[1])
    put_px(img, 34, 9, cream[1])

    # Lower-left prominent pointed leaf hole
    ll_rim = [(13, 10), (14, 10), (11, 11), (12, 11), (15, 12), (13, 13), (10, 14), (11, 14)]
    for lx, ly in ll_rim:
        put_px(img, lx, ly, cream[2])
    ll_leaf = [
        (13, 11), (14, 11),
        (11, 12), (12, 12), (13, 12), (14, 12),
        (10, 13), (11, 13), (12, 13),
    ]
    for lx, ly in ll_leaf:
        put_px(img, lx, ly, darkwood[0])
    put_px(img, 13, 11, darkwood[2])
    put_px(img, 11, 12, darkwood[1])

    # Lower-right prominent pointed leaf hole
    lr_rim = [(33, 10), (34, 10), (35, 11), (36, 11), (32, 12), (34, 13), (36, 14), (37, 14)]
    for lx, ly in lr_rim:
        put_px(img, lx, ly, cream[1])
    lr_leaf = [
        (33, 11), (34, 11),
        (33, 12), (34, 12), (35, 12), (36, 12),
        (35, 13), (36, 13), (37, 13),
    ]
    for lx, ly in lr_leaf:
        put_px(img, lx, ly, darkwood[0])
    put_px(img, 34, 11, darkwood[2])
    put_px(img, 36, 12, darkwood[1])

    # Two raised hardwood bridges crossing the soundboard (standing proud up onto y=6)
    left_bridge_x = {}
    right_bridge_x = {}
    for y in range(6, 15):
        bx1 = 20 if y < 10 else (19 if y < 14 else 18)
        bx2 = 27 if y < 10 else (28 if y < 14 else 29)
        left_bridge_x[y] = bx1
        right_bridge_x[y] = bx2
        if y == 6:
            put_px(img, bx1, y, cedar[0])
            put_px(img, bx1 + 1, y, cedar[0])
            put_px(img, bx2, y, cedar[0])
            put_px(img, bx2 + 1, y, cedar[0])
        else:
            put_px(img, bx1, y, floorwood[5])
            put_px(img, bx1 + 1, y, cedar[1])
            put_px(img, bx2, y, floorwood[4])
            put_px(img, bx2 + 1, y, cedar[1])
            if y >= 8:
                put_px(img, bx1 + 2, y, cream[1])
                put_px(img, bx2 + 2, y, cream[1])

    # Silver strings crossing the two raised bridges + silver tuning pins on pinblocks
    hole_set = set(ul_leaf + ur_leaf + ll_leaf + lr_leaf)
    for sy in (8, 10, 12, 14):
        xl, xr = trap_bounds[sy]
        pin_l = xl + 2
        pin_r = xr - 2
        bx1 = left_bridge_x[sy]
        bx2 = right_bridge_x[sy]

        for x in range(pin_l + 1, pin_r):
            if x in (bx1, bx2):
                put_px(img, x, sy, coolwhite[5])
            elif x in (bx1 + 1, bx2 + 1):
                put_px(img, x, sy, steel[6])
            elif (x, sy) in hole_set:
                put_px(img, x, sy, steel[3])
            elif x <= xl + 4 or x >= xr - 4:
                put_px(img, x, sy, steel[6])
            else:
                # Cool metallic silver contrasts crisply against warm pale sycamore
                col = coolwhite[1] if (x + sy) % 3 != 0 else steel[4]
                if x in (bx1 - 1, bx2 - 1):
                    col = coolwhite[2]
                put_px(img, x, sy, col)

        # Left and right raised tuning pins
        put_px(img, pin_l, sy, steel[1])
        put_px(img, pin_l, sy - 1, coolwhite[5])
        put_px(img, pin_r, sy, steel[1])
        put_px(img, pin_r, sy - 1, steel[6])

    return img


def draw_bath_screen():
    """fa-elven-petal-bath-screen: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]
    concrete = PAL["concrete"]
    white = PAL["white"]
    rooftile = PAL["rooftile"]
    cream = PAL["cream"]

    # Contact shadow under left/right forked hazel trestle feet and low central cape point
    hline(img, 2, 12, 30, pavement[1])
    hline(img, 35, 45, 30, pavement[1])
    hline(img, 18, 29, 30, pavement[1])
    hline(img, 2, 13, 29, pavement[0])
    hline(img, 34, 45, 29, pavement[0])
    hline(img, 14, 33, 29, pavement[1])
    hline(img, 20, 27, 29, pavement[0])
    hline(img, 3, 11, 28, ink[0])
    hline(img, 36, 44, 28, ink[0])
    hline(img, 22, 25, 28, ink[0])

    # Low hazel back stretcher bar (y=22..24, x=7..40) behind the silk points
    hline(img, 7, 40, 22, wood[0])
    hline(img, 7, 23, 23, wood[4])
    hline(img, 24, 40, 23, wood[3])
    hline(img, 7, 40, 24, wood[0])

    # Top horizontal hazel crossbar spanning between the Y-forks (visible across deep neck notch!)
    hline(img, 5, 42, 4, wood[0])
    hline(img, 5, 24, 5, wood[6])
    hline(img, 25, 42, 5, wood[5])
    hline(img, 5, 24, 6, wood[4])
    hline(img, 25, 42, 6, wood[3])
    hline(img, 5, 42, 7, wood[0])

    # Left hazel upright post, splayed 3/4 trestle base foot, and back Y-fork prong
    # Left splayed trestle foot (y=25..29, x=3..11)
    hline(img, 3, 11, 29, wood[0])
    hline(img, 3, 11, 27, wood[0])
    put_px(img, 2, 28, wood[0])
    put_px(img, 12, 28, wood[0])
    hline(img, 3, 7, 28, wood[6])
    hline(img, 8, 11, 28, wood[4])
    # Back foot spur
    hline(img, 8, 11, 25, wood[0])
    hline(img, 8, 10, 26, wood[3])
    put_px(img, 11, 26, wood[0])

    # Left upright trunk (x=5..8, y=8..27)
    for y in range(8, 28):
        put_px(img, 5, y, wood[0])
        put_px(img, 6, y, wood[6] if y % 4 != 0 else wood[5])
        put_px(img, 7, y, wood[4])
        put_px(img, 8, y, wood[0])

    # Left back Y-fork prong rising to y=2..5
    put_px(img, 4, 2, wood[0])
    put_px(img, 5, 2, wood[0])
    put_px(img, 6, 2, wood[0])
    put_px(img, 4, 3, wood[0])
    put_px(img, 5, 3, wood[6])
    put_px(img, 6, 3, wood[4])
    put_px(img, 7, 3, wood[0])
    put_px(img, 4, 4, wood[0])
    put_px(img, 5, 4, wood[5])
    put_px(img, 6, 4, wood[4])

    # Right hazel upright post, splayed 3/4 trestle base foot, and back Y-fork prong
    hline(img, 36, 44, 29, wood[0])
    hline(img, 36, 44, 27, wood[0])
    put_px(img, 35, 28, wood[0])
    put_px(img, 45, 28, wood[0])
    hline(img, 36, 40, 28, wood[5])
    hline(img, 41, 44, 28, wood[3])
    hline(img, 36, 39, 25, wood[0])
    hline(img, 37, 39, 26, wood[2])
    put_px(img, 36, 26, wood[0])

    for y in range(8, 28):
        put_px(img, 39, y, wood[0])
        put_px(img, 40, y, wood[5])
        put_px(img, 41, y, wood[3] if y % 4 != 0 else wood[2])
        put_px(img, 42, y, wood[0])

    put_px(img, 41, 2, wood[0])
    put_px(img, 42, 2, wood[0])
    put_px(img, 43, 2, wood[0])
    put_px(img, 40, 3, wood[0])
    put_px(img, 41, 3, wood[5])
    put_px(img, 42, 3, wood[3])
    put_px(img, 43, 3, wood[0])
    put_px(img, 41, 4, wood[4])
    put_px(img, 42, 4, wood[3])
    put_px(img, 43, 4, wood[0])

    # Semicircular festival cape fully spread, with deep neck notch above 5 broad violet silk points
    y_top = {}
    for x in range(6, 42):
        if x in (6, 41):
            y_top[x] = 11
        elif x in (7, 40):
            y_top[x] = 7
        elif x in (8, 9, 38, 39):
            y_top[x] = 5
        elif (10 <= x <= 18) or (29 <= x <= 37):
            y_top[x] = 4
        elif x in (19, 28):
            y_top[x] = 5
        elif x in (20, 27):
            y_top[x] = 8
        elif x in (21, 26):
            y_top[x] = 11
        elif x in (22, 25):
            y_top[x] = 13
        else:  # x in (23, 24) - bottom of deep neck notch!
            y_top[x] = 14

    y_bot_left = {
        6: 17,
        7: 20,
        8: 22,   # Point 1 (far left)
        9: 21,
        10: 20,
        11: 19,
        12: 17,  # Cleft 1
        13: 20,
        14: 23,
        15: 26,  # Point 2 (mid left)
        16: 25,
        17: 23,
        18: 20,
        19: 19,  # Cleft 2
        20: 22,
        21: 24,
        22: 26,
        23: 28,  # Point 3 (center bottom)
    }
    y_bot = {}
    for x in range(6, 24):
        y_bot[x] = y_bot_left[x]
        y_bot[47 - x] = y_bot_left[x]

    # Front shoulder ridge dividing 3/4 top mantle plane (y=4..12) from hanging silk petals
    y_fold = {}
    for x in range(6, 42):
        dx = abs(x - 23.5)
        if dx >= 11:
            y_fold[x] = 11
        elif dx >= 7:
            y_fold[x] = 12
        elif dx >= 4:
            y_fold[x] = 13
        else:
            y_fold[x] = 15

    # Determine lobe index (0..4) and local position within each of the 5 broad silk points
    def get_lobe_info(x, y):
        # Radial angle/ray from neck center (23.5, 9.0)
        vx = x - 23.5
        vy = max(1.0, y - 8.5)
        ratio = vx / vy
        if ratio < -0.78:
            return 0, (ratio + 1.45) / 0.67
        elif ratio < -0.24:
            return 1, (ratio + 0.78) / 0.54
        elif ratio <= 0.24:
            return 2, (ratio + 0.24) / 0.48
        elif ratio <= 0.78:
            return 3, (ratio - 0.24) / 0.54
        else:
            return 4, (ratio - 0.78) / 0.67

    # Fill cape body
    for x in range(6, 42):
        yt = y_top[x]
        yb = y_bot[x]
        yf = y_fold[x]
        for y in range(yt, yb + 1):
            if y <= yf:
                # 3/4 top draped shoulder plane (lit strongly from top-left)
                if y == yt + 1 and (10 <= x <= 18 or 29 <= x <= 37):
                    col = white[2] if x < 24 else white[1]
                elif x < 20:
                    col = white[1] if (x + y) % 5 != 0 else white[0]
                    if y <= 7 and 10 <= x <= 17:
                        col = white[2]
                elif x > 27:
                    col = white[0] if (x + y) % 5 != 0 else concrete[1]
                    if y <= 7 and 29 <= x <= 34:
                        col = white[1]
                else:
                    col = concrete[1]
                if y == yf and (10 <= x <= 19 or 28 <= x <= 37):
                    col = white[1] if x < 24 else white[0]
            else:
                # Hanging front face with 5 convex silk petal pleats
                lobe, t = get_lobe_info(x, y)
                if t < 0.14 or t > 0.88:
                    # Radial fold valley running into the V-clefts
                    col = ink[1] if t > 0.88 else ink[2]
                elif t < 0.38:
                    # Top-left lit side of each broad silk petal
                    if lobe <= 1:
                        col = white[1] if y < yb - 2 else white[0]
                    elif lobe == 2:
                        col = white[0] if y < 22 else concrete[1]
                        if 21 <= x <= 22 and y < 23:
                            col = white[1]
                    else:
                        col = white[0] if y < 17 else concrete[1]
                elif t < 0.66:
                    # Mid royal violet silk body
                    col = concrete[1] if lobe <= 2 else pavement[1]
                else:
                    # Shaded right side of each petal with warm silk iridescence
                    col = rooftile[1] if (y + lobe) % 3 == 0 else ink[2]
            put_px(img, x, y, col)

    # Crisp dark-violet silk outline (ink[0]) around the entire cape, neck notch, and 5 points
    for x in range(6, 42):
        yt = y_top[x]
        yb = y_bot[x]
        put_px(img, x, yt, ink[0])
        put_px(img, x, yb, ink[0])
        if x > 6:
            prev_yt = y_top[x - 1]
            if yt > prev_yt + 1:
                vline(img, x - 1, prev_yt + 1, yt - 1, ink[0])
            elif prev_yt > yt + 1:
                vline(img, x, yt + 1, prev_yt - 1, ink[0])

            prev_yb = y_bot[x - 1]
            if yb > prev_yb + 1:
                vline(img, x, prev_yb + 1, yb - 1, ink[0])
            elif prev_yb > yb + 1:
                vline(img, x - 1, yb + 1, prev_yb - 1, ink[0])

    vline(img, 6, y_top[6], y_bot[6], ink[0])
    vline(img, 41, y_top[41], y_bot[41], ink[0])

    # Delicate festival collar piping around the deep neck notch + subtle sheen accents
    neck_trim = [(19, 6), (20, 9), (21, 12), (22, 14), (23, 15), (24, 15), (25, 14), (26, 12), (27, 9), (28, 6)]
    for tx, ty in neck_trim:
        put_px(img, tx, ty, cream[4] if tx <= 24 else cream[3])

    # Small golden festival clasps at neck corners & tiny embroidery stitch inside each of 5 tips
    put_px(img, 18, 5, cream[5])
    put_px(img, 29, 5, cream[4])
    for tip_x, tip_y in ((8, 20), (15, 24), (23, 26), (24, 26), (32, 24), (39, 20)):
        put_px(img, tip_x, tip_y, cream[3])

    # Front Y-fork hazel prongs wrapping visibly in front of the left and right outer shoulders (3/4 depth!)
    # Left front fork prong (x=2..6, y=7..11)
    left_fork_pts = [
        (2, 7, wood[0]), (3, 7, wood[0]), (4, 7, wood[0]),
        (2, 8, wood[0]), (3, 8, wood[6]), (4, 8, wood[5]), (5, 8, wood[0]),
        (3, 9, wood[0]), (4, 9, wood[6]), (5, 9, wood[4]), (6, 9, wood[0]),
        (4, 10, wood[0]), (5, 10, wood[5]), (6, 10, wood[4]), (7, 10, wood[0]),
        (5, 11, wood[0]), (6, 11, wood[4]), (7, 11, wood[0]),
    ]
    for fx, fy, fc in left_fork_pts:
        put_px(img, fx, fy, fc)

    # Right front fork prong (x=41..45, y=7..11)
    right_fork_pts = [
        (43, 7, wood[0]), (44, 7, wood[0]), (45, 7, wood[0]),
        (42, 8, wood[0]), (43, 8, wood[5]), (44, 8, wood[3]), (45, 8, wood[0]),
        (41, 9, wood[0]), (42, 9, wood[5]), (43, 9, wood[3]), (44, 9, wood[0]),
        (40, 10, wood[0]), (41, 10, wood[4]), (42, 10, wood[3]), (43, 10, wood[0]),
        (40, 11, wood[0]), (41, 11, wood[3]), (42, 11, wood[0]),
    ]
    for fx, fy, fc in right_fork_pts:
        put_px(img, fx, fy, fc)

    return img


def draw_papoose():
    """fa-elven-wicker-papoose: 32x48 px."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    moss = PAL["moss"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    pavement = PAL["pavement"]
    ink = PAL["ink"]

    # Soft stepped opaque contact shadow beneath the flattened heel
    hline(img, 6, 23, 46, pavement[1])
    hline(img, 4, 25, 45, pavement[1])
    hline(img, 4, 25, 44, pavement[1])
    hline(img, 5, 24, 43, pavement[1])
    hline(img, 6, 23, 45, pavement[0])
    hline(img, 5, 23, 44, pavement[0])
    hline(img, 6, 22, 43, pavement[0])
    hline(img, 7, 20, 44, ink[0])

    # Two broad shoulder loops visible at the right side (x=23..30)
    # Loop 1: upper/farther broad shoulder loop (y=13..23, open hole at x=25..26, y=16..20)
    for y in range(13, 24):
        for x in range(23, 30):
            in_hole = (25 <= x <= 26 and 16 <= y <= 20)
            in_outer = (
                (13 <= y <= 15 and 23 <= x <= 28)
                or (15 <= y <= 21 and 27 <= x <= 29)
                or (21 <= y <= 23 and 23 <= x <= 28)
            )
            if in_outer and not in_hole:
                if (
                    y == 13
                    or y == 23
                    or (x == 28 and y in (13, 23))
                    or (x == 29 and 15 <= y <= 21)
                    or (x == 27 and 16 <= y <= 20)
                    or (y == 15 and 25 <= x <= 26)
                    or (y == 21 and 25 <= x <= 26)
                ):
                    put_px(img, x, y, wood[0])
                elif y == 14 or (x == 28 and 15 <= y <= 19):
                    put_px(img, x, y, wood[5])
                else:
                    put_px(img, x, y, wood[3])

    # Loop 2: lower/nearer broad shoulder loop (y=26..36, open hole at x=25..27, y=29..33)
    for y in range(26, 37):
        for x in range(22, 31):
            in_hole = (25 <= x <= 27 and 29 <= y <= 33)
            in_outer = (
                (26 <= y <= 28 and 23 <= x <= 29)
                or (28 <= y <= 34 and 28 <= x <= 30)
                or (34 <= y <= 36 and 22 <= x <= 29)
            )
            if in_outer and not in_hole:
                if (
                    y == 26
                    or y == 36
                    or (x == 29 and y in (26, 36))
                    or (x == 30 and 28 <= y <= 34)
                    or (x == 28 and 29 <= y <= 33)
                    or (y == 28 and 25 <= x <= 27)
                    or (y == 34 and 25 <= x <= 27)
                ):
                    put_px(img, x, y, wood[0])
                elif y == 27 or (x == 29 and 28 <= y <= 32):
                    put_px(img, x, y, wood[6] if y == 27 else wood[5])
                else:
                    put_px(img, x, y, wood[4] if y < 34 else wood[2])

    # Tall oval wicker carrier silhouette leaning slightly back on its flattened heel (y=3..43)
    oval_bounds = {
        3: (11, 17),
        4: (9, 19),
        5: (8, 20),
        6: (7, 21),
        7: (6, 22),
        8: (6, 22),
        9: (5, 23),
        10: (5, 23),
        11: (5, 23),
        12: (5, 23),
        13: (4, 24),
        14: (4, 24),
        15: (4, 24),
        16: (4, 24),
        17: (3, 24),
        18: (3, 24),
        19: (3, 24),
        20: (3, 24),
        21: (3, 24),
        22: (3, 24),
        23: (3, 24),
        24: (3, 24),
        25: (3, 24),
        26: (3, 24),
        27: (3, 24),
        28: (3, 24),
        29: (3, 24),
        30: (3, 24),
        31: (3, 24),
        32: (4, 23),
        33: (4, 23),
        34: (4, 23),
        35: (4, 23),
        36: (5, 22),
        37: (5, 22),
        38: (6, 21),
        39: (6, 21),
        40: (6, 21),
        41: (6, 21),
        42: (6, 21),
        43: (7, 20),
    }

    # Sun hood front arch curve (x=4..21)
    def hood_arch_y(x):
        if x <= 5 or x >= 20:
            return 16
        elif x in (6, 7, 18, 19):
            return 15
        elif x in (8, 9, 16, 17):
            return 14
        else:
            return 13

    # 1. Small woven sun hood dome (y=3..16, ~33% top plane) & 3/4 right wicker side wall
    for y in range(3, 44):
        xl, xr = oval_bounds[y]
        for x in range(xl, xr + 1):
            # Outer wicker outline
            if y == 3 or y == 43 or x == xl or x == xr:
                put_px(img, x, y, cedar[0])
                continue
            if oval_bounds.get(y - 1) and (x < oval_bounds[y - 1][0] or x > oval_bounds[y - 1][1]):
                put_px(img, x, y, cedar[0])
                continue
            if oval_bounds.get(y + 1) and (x < oval_bounds[y + 1][0] or x > oval_bounds[y + 1][1]):
                put_px(img, x, y, cedar[0])
                continue

            # Top plane of woven sun hood (above front arch)
            if y <= 16 and (x >= 21 or y < hood_arch_y(x)):
                rib = (y in (6, 9, 12))
                chk = (x + y) % 2 == 0
                if x < 12 and y < 10:
                    col = straw[3] if rib else (straw[5] if chk else straw[4])
                elif x < 17:
                    col = cedar[3] if rib else (straw[4] if chk else cedar[5])
                else:
                    col = cedar[1] if rib else (cedar[3] if chk else cedar[2])
                put_px(img, x, y, col)
            else:
                # 3/4 right wicker side shell (shaded right side wall of basket)
                chk = (x + y) % 2 == 0
                if x >= xr - 3:
                    col = cedar[2] if chk else cedar[1]
                    if y % 3 == 0:
                        col = straw[1]
                    put_px(img, x, y, col)
                else:
                    put_px(img, x, y, cedar[3])

    # Braided front arch rim of the small woven sun hood
    for x in range(5, 21):
        ay = hood_arch_y(x)
        twist = (x % 2 == 0)
        if x < 15:
            c_top = straw[5] if twist else cedar[5]
            c_mid = straw[4] if twist else cedar[4]
        else:
            c_top = straw[3] if twist else cedar[4]
            c_mid = cedar[3] if twist else cedar[2]
        put_px(img, x, ay - 1, cedar[2] if x >= 15 else straw[3])
        put_px(img, x, ay, c_top)
        put_px(img, x, ay + 1, c_mid)
        put_px(img, x, ay + 2, cedar[0])

    # 2. Recessed hood interior & small cream pillow peek (y=15..20, x=6..18)
    for y in range(15, 21):
        for x in range(6, 19):
            if y > hood_arch_y(x) + 2:
                put_px(img, x, y, darkwood[1] if x > 14 or y == hood_arch_y(x) + 3 else darkwood[2])

    # Cozy cream head pillow tucked inside hood shadow
    for y in range(17, 20):
        for x in range(8, 17):
            if (x in (8, 16) and y == 17):
                continue
            if y == 17:
                put_px(img, x, y, cream[3] if x > 13 else cream[4])
            elif y == 18:
                put_px(img, x, y, cream[5] if x < 13 else cream[4])
            else:
                put_px(img, x, y, cream[3])

    # 3. Left and right braided oval wicker front rims framing the cradle opening (y=16..38)
    for y in range(16, 39):
        xl, _ = oval_bounds[y]
        twist = (y % 2 == 0)
        # Left lit braided rim
        put_px(img, xl, y, cedar[0])
        put_px(img, xl + 1, y, straw[5] if twist else cedar[5])
        put_px(img, xl + 2, y, straw[4] if not twist else cedar[4])
        # Right front braided rim (separating quilt cavity from 3/4 right side wicker wall)
        rx = 19 if y <= 34 else (18 if y <= 36 else 17)
        put_px(img, rx, y, straw[3] if twist else cedar[4])
        put_px(img, rx + 1, y, cedar[2] if not twist else cedar[3])

    # 4. Moss-green quilt tucked snugly into the oval carrier (y=19..38)
    for y in range(19, 39):
        ql = oval_bounds[y][0] + 3
        qr = 18 if y <= 34 else (17 if y <= 36 else 16)
        if ql > qr:
            continue

        for x in range(ql, qr + 1):
            if y == 19:
                # Top outline of folded quilt cuff
                col = moss[0] if (7 <= x <= 17) else darkwood[1]
                if 7 <= x <= 17:
                    put_px(img, x, y, col)
                continue
            if y in (20, 21):
                # Plush folded-over top quilt collar
                if x == ql or x == qr:
                    col = moss[0]
                elif y == 20:
                    col = moss[5] if x < 14 else moss[4]
                else:
                    col = moss[4] if x < 13 else moss[3]
                put_px(img, x, y, col)
                continue
            if y == 22:
                # Under-collar crease
                put_px(img, x, y, moss[0] if (x == ql or x == qr) else moss[1])
                continue

            # Main diamond-quilted moss-green blanket body (y=23..38)
            if x == ql or x == qr or y == 38:
                put_px(img, x, y, moss[0])
                continue

            seam = ((x + y) % 5 == 0) or ((x - y) % 5 == 0)
            puff_hi = ((x + y) % 5 == 2) and ((x - y) % 5 in (2, 3))

            if seam:
                col = moss[2] if (x < 12 and y < 31) else moss[1]
            else:
                if x < 12 and y < 31:
                    col = moss[5] if puff_hi else moss[4]
                elif x < 15 and y < 35:
                    col = moss[4] if puff_hi else moss[3]
                else:
                    col = moss[2]
            put_px(img, x, y, col)

    # Small straw lacing ties securing the quilt to the wicker rim
    for ty in (25, 30, 35):
        ql = oval_bounds[ty][0] + 2
        qr = 19 if ty <= 34 else 18
        put_px(img, ql, ty, straw[5])
        put_px(img, ql + 1, ty, straw[4])
        put_px(img, qr - 1, ty, straw[3])
        put_px(img, qr, ty, straw[4])

    # 5. Stout flattened wicker heel at the bottom (y=39..43, x=6..21)
    hline(img, 6, 21, 39, cedar[0])
    for x in range(7, 21):
        put_px(img, x, 39, straw[4] if (x < 14 and x % 2 == 0) else (cedar[4] if x < 15 else cedar[2]))

    for y in range(40, 43):
        put_px(img, 6, y, cedar[0])
        put_px(img, 21, y, cedar[0])
        for x in range(7, 21):
            rib = (x % 2 == 0)
            if x < 11:
                col = straw[4] if rib else cedar[5]
            elif x < 16:
                col = cedar[4] if rib else cedar[3]
            else:
                col = cedar[2] if rib else cedar[1]
            if y == 42 and x >= 15:
                col = cedar[1]
            put_px(img, x, y, col)

    # Crisp flat bottom base resting stably on the floor
    hline(img, 7, 20, 43, cedar[0])

    # Small silver/steel rivets anchoring the two broad shoulder loops to the wicker right wall
    for rx, ry in ((23, 14), (23, 22), (23, 27), (22, 35)):
        put_px(img, rx, ry, steel[6])
        put_px(img, rx, ry + 1, steel[1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is empty")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-sycamore-dulcimer", (48, 32), draw_dulcimer()),
        ("fa-elven-petal-bath-screen", (48, 32), draw_bath_screen()),
        ("fa-elven-wicker-papoose", (32, 48), draw_papoose()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()