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


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in RAMP.values() for c in cols}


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


def fill_poly(draw, pts, color):
    draw.polygon(pts, fill=color)
    draw.line(list(pts) + [pts[0]], fill=color, width=1)


def draw_burrow_bank():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    T = RAMP["foliage"]
    C = RAMP["cha"]
    S = RAMP["soil"]
    INK = RAMP["ink"]

    # Soft opaque contact shadow under earth bank flanks and front soil fan
    hline(img, 2, 7, 12, S[0])
    hline(img, 24, 29, 12, S[0])
    hline(img, 3, 6, 13, S[0])
    hline(img, 25, 28, 13, S[0])
    hline(img, 5, 26, 14, S[0])
    hline(img, 8, 12, 15, S[0])
    hline(img, 14, 19, 15, S[0])
    hline(img, 21, 23, 15, S[0])

    # Ocher earth hump front face
    bank_pts = [
        (1, 9), (2, 6), (7, 4), (24, 4), (29, 6),
        (30, 9), (30, 11), (26, 12), (5, 12), (1, 11)
    ]
    fill_poly(draw, bank_pts, C[0])

    # Shade earth hump from top-left light (C[6]/C[5]) to right/bottom shade (C[2]/C[1])
    for y in range(5, 12):
        for x in range(2, 30):
            if img.getpixel((x, y)) == C[0]:
                if x == 2 and y >= 10:
                    continue
                if x == 29 and y >= 10:
                    continue
                if y == 11 and (x <= 4 or x >= 27):
                    continue
                if x < 9:
                    col = C[5] if y < 10 else C[4]
                elif x < 20:
                    col = C[4] if y < 10 else C[3]
                elif x < 26:
                    col = C[3] if y < 10 else C[2]
                else:
                    col = C[2] if y < 10 else C[1]
                px(img, x, y, col)

    #Bank highlights, pebbles, and exposed root details on left & right walls
    hline(img, 3, 7, 7, C[6])
    hline(img, 4, 8, 8, C[6])
    px(img, 5, 8, C[7])
    px(img, 6, 9, C[3])
    px(img, 3, 9, C[5])
    px(img, 8, 9, C[5])
    px(img, 22, 8, C[4])
    px(img, 23, 9, C[2])
    px(img, 26, 8, C[3])
    # Bank outer 1px outline cleanup
    px(img, 1, 9, C[0])
    px(img, 1, 10, C[0])
    px(img, 1, 11, C[0])
    px(img, 30, 9, C[0])
    px(img, 30, 10, C[0])
    px(img, 30, 11, C[0])
    hline(img, 2, 5, 12, C[0])
    hline(img, 26, 29, 12, C[0])

    # Broad dark burrow mouth arched under the turf overhang (x=10..21, y=5..10)
    # Recessed bevel frame: left wall shaded, right inner lip catching diagonal top-left light
    vline(img, 10, 7, 10, C[2])
    px(img, 10, 6, C[1])
    vline(img, 20, 7, 9, C[4])
    px(img, 20, 8, C[5])
    vline(img, 21, 7, 10, C[2])

    # Deep tunnel interior
    hline(img, 12, 18, 5, INK[0])
    hline(img, 11, 19, 6, INK[0])
    hline(img, 11, 19, 7, INK[0])
    hline(img, 11, 19, 8, INK[0])
    hline(img, 11, 19, 9, C[0])
    hline(img, 12, 18, 9, INK[0])
    # Subtle depth transition at tunnel floor/right inner wall
    px(img, 18, 8, C[0])
    px(img, 19, 8, C[1])
    px(img, 18, 9, C[1])
    px(img, 19, 9, C[2])
    hline(img, 12, 18, 10, C[1])

    # Fan of excavated soil spilling forward from burrow mouth (y=9..14, x=5..26)
    fan_pts = [
        (12, 10), (18, 10), (23, 11), (26, 12), (25, 13),
        (21, 14), (10, 14), (6, 13), (5, 12), (8, 11)
    ]
    fill_poly(draw, fan_pts, C[4])

    # Outline & lobed outer edge of the spilled dirt apron
    hline(img, 6, 9, 14, C[0])
    hline(img, 10, 13, 14, C[3])
    hline(img, 10, 13, 15, C[0])
    px(img, 13, 14, C[0])
    hline(img, 14, 19, 14, C[3])
    hline(img, 15, 19, 15, C[0])
    px(img, 20, 14, C[0])
    hline(img, 21, 24, 14, C[0])
    px(img, 5, 12, C[0])
    px(img, 5, 13, C[0])
    px(img, 6, 11, C[0])
    px(img, 25, 11, C[0])
    px(img, 26, 12, C[0])
    px(img, 25, 13, C[0])

    # Volumetric top-left lighting & radial spill furrows on excavated soil fan
    hline(img, 11, 15, 10, C[5])
    hline(img, 12, 14, 10, C[6])
    hline(img, 8, 15, 11, C[5])
    hline(img, 9, 13, 11, C[6])
    px(img, 10, 11, C[7])
    px(img, 11, 11, C[7])
    hline(img, 7, 14, 12, C[5])
    hline(img, 8, 11, 12, C[6])
    px(img, 9, 12, C[7])
    hline(img, 7, 12, 13, C[4])
    px(img, 10, 13, C[5])
    px(img, 11, 13, C[5])

    # Radial excavation furrows & clods fanning outward from tunnel mouth
    px(img, 14, 11, C[3])
    px(img, 13, 12, C[3])
    px(img, 12, 13, C[2])
    px(img, 16, 10, C[3])
    px(img, 17, 11, C[3])
    px(img, 18, 12, C[2])
    px(img, 19, 13, C[2])
    # Mid/right lobes of spilled fan
    hline(img, 15, 16, 11, C[5])
    hline(img, 14, 17, 12, C[5])
    px(img, 15, 12, C[6])
    hline(img, 15, 18, 13, C[4])
    px(img, 16, 13, C[5])
    hline(img, 18, 22, 11, C[4])
    hline(img, 19, 24, 12, C[3])
    px(img, 20, 12, C[5])
    px(img, 21, 13, C[2])
    hline(img, 22, 24, 13, C[2])

    # Ragged cap of turf (3/4 top plane y=1..6 + overhanging tufts y=5..8)
    turf_spans = {
        1: (10, 20),
        2: (6, 24),
        3: (4, 27),
        4: (2, 29),
        5: (2, 29),
    }
    for y, (x1, x2) in turf_spans.items():
        hline(img, x1, x2, y, T[3])

    # Top outline of turf hump
    hline(img, 10, 20, 1, T[0])
    hline(img, 6, 9, 2, T[0])
    hline(img, 21, 24, 2, T[0])
    hline(img, 4, 5, 3, T[0])
    hline(img, 25, 27, 3, T[0])
    hline(img, 2, 3, 4, T[0])
    hline(img, 28, 29, 4, T[0])
    px(img, 1, 5, T[0])
    px(img, 30, 5, T[0])

    # Shade turf top plane (top-left bright foliage, right side deeper green)
    hline(img, 10, 17, 2, T[5])
    hline(img, 18, 20, 2, T[4])
    hline(img, 6, 16, 3, T[5])
    hline(img, 17, 21, 3, T[4])
    hline(img, 22, 24, 3, T[3])
    hline(img, 4, 14, 4, T[4])
    hline(img, 7, 12, 4, T[5])
    hline(img, 15, 22, 4, T[3])
    hline(img, 23, 27, 4, T[2])
    hline(img, 3, 12, 5, T[3])
    hline(img, 5, 9, 5, T[4])
    hline(img, 13, 22, 5, T[3])
    hline(img, 23, 28, 5, T[2])

    # Crisp grass blade highlights & tuft texture on top plane
    for gx, gy in [(11, 2), (12, 2), (15, 2), (8, 3), (9, 3), (13, 3), (14, 3), (6, 4), (10, 4)]:
        px(img, gx, gy, T[6])
    for gx, gy in [(16, 3), (19, 3), (12, 4), (18, 4), (21, 4)]:
        px(img, gx, gy, T[4])
    for gx, gy in [(14, 4), (20, 4), (25, 4)]:
        px(img, gx, gy, T[2])

    # Ragged overhanging turf fringe across front edge (x=2..29)
    # Higher arch over burrow mouth (x=11..19) so dark entrance reads bold and open
    fringe_bottom = {
        2: 6, 3: 7, 4: 6, 5: 8, 6: 7, 7: 6, 8: 7, 9: 7, 10: 6,
        11: 5, 12: 5, 13: 6, 14: 5, 15: 5, 16: 5, 17: 6, 18: 5, 19: 5,
        20: 6, 21: 7, 22: 6, 23: 8, 24: 7, 25: 6, 26: 7, 27: 7, 28: 6, 29: 6
    }
    for x, yb in fringe_bottom.items():
        for y in range(5, yb):
            shade = T[3] if x < 14 else (T[2] if x < 23 else T[1])
            if y == 5 and x < 11:
                shade = T[4]
            px(img, x, y, shade)
        # Dark foliage outline at ragged grass tips
        tip_col = T[0] if (x <= 3 or x >= 27 or yb >= 7 or 11 <= x <= 19) else T[1]
        px(img, x, yb, tip_col)
        # Cast shadow on ocher earth directly beneath overhanging turf flanks
        if x < 10 or x > 20:
            if yb + 1 <= 10:
                px(img, x, yb + 1, C[1] if x > 18 else C[2])

    return img


def draw_shell_ginger():
    img = Image.new("RGBA", (16, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    L = RAMP["foliage"]
    R = RAMP["red"]
    Y = RAMP["yellow"]
    S = RAMP["soil"]

    # Ground contact shadow
    hline(img, 4, 11, 30, S[0])
    hline(img, 3, 12, 29, S[0])
    px(img, 2, 28, L[0])
    px(img, 13, 28, L[0])

    # Central ginger pseudostem base (x=6..9, y=23..29)
    fill_poly(draw, [(6, 23), (9, 23), (9, 29), (6, 29)], L[0])
    vline(img, 7, 24, 28, L[4])
    vline(img, 8, 24, 28, L[2])
    px(img, 7, 28, L[3])

    # Left broad waxy leaf arching out in 3/4 view (x=0..7, y=15..26)
    left_leaf = [
        (6, 19), (5, 16), (3, 15), (2, 16), (1, 18),
        (0, 20), (0, 23), (1, 24), (2, 23), (4, 25), (6, 26)
    ]
    fill_poly(draw, left_leaf, L[3])
    draw.line(left_leaf + [left_leaf[0]], fill=L[0], width=1)

    # Waxy 3/4 upper surface shading & midrib on left leaf
    hline(img, 3, 4, 16, L[5])
    hline(img, 2, 5, 17, L[5])
    px(img, 3, 16, L[6])
    px(img, 4, 16, L[6])
    px(img, 2, 17, L[6])
    hline(img, 2, 5, 18, L[4])
    px(img, 2, 18, L[5])
    hline(img, 1, 5, 19, L[4])
    px(img, 1, 19, L[5])
    hline(img, 1, 6, 20, L[3])
    px(img, 1, 20, L[4])
    px(img, 2, 20, L[5])
    # Left leaf midrib and shaded lower fold
    for mx, my in [(5, 22), (4, 21), (3, 20), (2, 21), (1, 22)]:
        px(img, mx, my, L[2])
    px(img, 1, 21, L[4])
    px(img, 3, 22, L[4])
    px(img, 4, 23, L[3])
    px(img, 5, 24, L[2])
    px(img, 5, 25, L[1])
    px(img, 4, 24, L[2])

    # Right broad waxy leaf arching out in 3/4 view (x=8..15, y=16..27)
    right_leaf = [
        (9, 19), (10, 17), (12, 16), (13, 17), (14, 19),
        (15, 21), (15, 24), (14, 25), (13, 24), (11, 26), (9, 26)
    ]
    fill_poly(draw, right_leaf, L[2])
    draw.line(right_leaf + [right_leaf[0]], fill=L[0], width=1)

    # Waxy upper plane & specular streak on right leaf
    hline(img, 11, 12, 17, L[5])
    px(img, 11, 17, L[6])
    hline(img, 10, 13, 18, L[4])
    px(img, 12, 18, L[5])
    hline(img, 10, 13, 19, L[4])
    px(img, 13, 19, L[5])
    hline(img, 10, 14, 20, L[3])
    px(img, 13, 20, L[4])
    hline(img, 10, 14, 21, L[3])
    px(img, 14, 21, L[4])
    # Shaded lower fold and midrib of right leaf
    for mx, my in [(10, 23), (11, 22), (12, 21), (13, 22), (14, 23)]:
        px(img, mx, my, L[1])
    px(img, 11, 24, L[2])
    px(img, 10, 25, L[1])
    px(img, 12, 23, L[2])
    px(img, 14, 22, L[3])

    # Green calyx collar cradling cone base (x=5..10, y=18..22)
    hline(img, 6, 9, 21, L[3])
    px(img, 6, 21, L[4])
    px(img, 9, 21, L[1])
    hline(img, 6, 9, 22, L[2])
    px(img, 7, 22, L[4])
    px(img, 5, 20, L[0])
    px(img, 10, 20, L[0])

    # Thick cone of overlapping scarlet bracts (x=3..12, y=1..18)
    cone_pts = [
        (7, 1), (8, 1), (10, 3), (11, 6), (12, 9), (12, 14),
        (11, 17), (9, 18), (6, 18), (4, 17), (3, 14), (3, 9),
        (4, 6), (5, 3)
    ]
    fill_poly(draw, cone_pts, R[3])
    draw.line(cone_pts + [cone_pts[0]], fill=R[0], width=1)

    # Tier 4: Apex bud bract (y=1..5, x=5..10)
    px(img, 7, 2, R[5])
    px(img, 8, 2, R[4])
    px(img, 6, 3, R[5])
    px(img, 7, 3, R[4])
    px(img, 8, 3, R[3])
    px(img, 9, 3, R[2])
    px(img, 6, 4, R[4])
    px(img, 7, 4, R[3])
    px(img, 8, 4, R[2])
    px(img, 9, 4, R[1])
    # Overlap seam below apex bract
    px(img, 6, 5, R[1])
    px(img, 7, 5, R[0])
    px(img, 8, 5, R[0])
    px(img, 9, 5, R[1])

    # Tier 3: Upper-middle imbricated left & right scarlet bracts (y=5..9, x=4..11)
    # Left bract (lit top-left with waxy pale-scarlet lip)
    px(img, 5, 5, R[5])
    px(img, 5, 6, R[5])
    px(img, 6, 6, R[4])
    px(img, 7, 6, R[3])
    px(img, 5, 7, R[4])
    px(img, 6, 7, R[4])
    px(img, 7, 7, R[3])
    px(img, 5, 8, R[3])
    px(img, 6, 8, R[2])
    # Seam dividing left & right bracts
    px(img, 8, 6, R[0])
    px(img, 8, 7, R[1])
    px(img, 7, 8, R[0])
    # Right bract
    px(img, 10, 5, R[4])
    px(img, 9, 6, R[4])
    px(img, 10, 6, R[3])
    px(img, 9, 7, R[3])
    px(img, 10, 7, R[2])
    px(img, 8, 8, R[3])
    px(img, 9, 8, R[2])
    px(img, 10, 8, R[1])

    # Tier 2: Broadest plump middle bracts (y=8..14, x=3..12)
    # Dark cupped pocket seams defining 3 overlapping shell scales
    for sx, sy in [(4, 9), (5, 9), (6, 10), (9, 9), (10, 9), (11, 10)]:
        px(img, sx, sy, R[1])
    # Center-middle scale (x=6..9, y=9..12)
    px(img, 7, 9, R[5])
    px(img, 8, 9, R[4])
    px(img, 6, 10, R[4])
    px(img, 7, 10, R[4])
    px(img, 8, 10, R[3])
    px(img, 9, 10, R[2])
    px(img, 7, 11, R[3])
    px(img, 8, 11, R[2])
    px(img, 6, 11, R[1])
    px(img, 9, 11, R[0])
    px(img, 7, 12, R[0])
    px(img, 8, 12, R[0])

    # Left middle scale (x=4..6, y=9..13)
    px(img, 4, 9, R[5])
    px(img, 4, 10, R[5])
    px(img, 5, 10, R[4])
    px(img, 4, 11, R[4])
    px(img, 5, 11, R[4])
    px(img, 4, 12, R[3])
    px(img, 5, 12, R[3])
    px(img, 6, 12, R[2])
    px(img, 4, 13, R[2])
    px(img, 5, 13, R[1])

    # Right middle scale (x=9..11, y=10..14)
    px(img, 11, 9, R[4])
    px(img, 10, 10, R[3])
    px(img, 11, 10, R[2])
    px(img, 10, 11, R[3])
    px(img, 11, 11, R[2])
    px(img, 9, 12, R[2])
    px(img, 10, 12, R[2])
    px(img, 11, 12, R[1])
    px(img, 10, 13, R[1])
    px(img, 11, 13, R[1])

    # Tier 1: Lowest front bract flaring open to cradle the flower (x=4..11, y=13..17)
    px(img, 5, 13, R[5])
    px(img, 6, 13, R[4])
    px(img, 9, 13, R[3])
    px(img, 10, 13, R[2])
    px(img, 5, 14, R[4])
    px(img, 10, 14, R[2])
    px(img, 4, 15, R[3])
    px(img, 5, 15, R[4])
    px(img, 10, 15, R[1])
    px(img, 11, 15, R[0])
    # Dark interior pocket of lowest front bract
    hline(img, 6, 9, 14, R[0])
    px(img, 6, 15, R[0])
    px(img, 9, 15, R[1])

    # Curled yellow flower peeking from lowest front bract (x=4..10, y=15..20)
    px(img, 7, 15, Y[5])
    px(img, 8, 15, Y[4])

    px(img, 5, 16, Y[0])
    px(img, 6, 16, Y[5])
    px(img, 7, 16, Y[5])
    px(img, 8, 16, Y[4])
    px(img, 9, 16, Y[3])
    px(img, 10, 16, Y[0])

    px(img, 4, 17, Y[0])
    px(img, 5, 17, Y[5])
    px(img, 6, 17, Y[4])
    px(img, 7, 17, R[3])  # Scarlet-speckled inner throat inside curl
    px(img, 8, 17, Y[4])
    px(img, 9, 17, Y[2])
    px(img, 10, 17, Y[0])

    px(img, 4, 18, Y[0])
    px(img, 5, 18, Y[4])
    px(img, 6, 18, Y[2])  # Spiral curl crease
    px(img, 7, 18, Y[5])
    px(img, 8, 18, Y[3])
    px(img, 9, 18, Y[0])

    px(img, 4, 19, Y[0])
    px(img, 5, 19, Y[3])
    px(img, 6, 19, Y[4])
    px(img, 7, 19, Y[3])
    px(img, 8, 19, Y[0])

    hline(img, 5, 7, 20, Y[0])

    return img


def draw_hex_prism(img, draw, top_pts, dx, base_y, face_cols, top_cols):
    K = RAMP["kuro"]
    v0, v1, v2, v3, v4, v5 = top_pts
    b0 = (v0[0] + dx, base_y)
    b5 = (v5[0] + dx, base_y + 1)
    b4 = (v4[0] + dx, base_y + 1)
    b3 = (v3[0] + dx, base_y)

    # Three front planar faces of the prism
    fill_poly(draw, [v0, v5, b5, b0], face_cols[0])
    fill_poly(draw, [v5, v4, b4, b5], face_cols[1])
    fill_poly(draw, [v4, v3, b3, b4], face_cols[2])

    # Outer column edges & long dark seams dividing the front faces
    draw.line([v0, b0], fill=K[0], width=1)
    draw.line([v3, b3], fill=K[0], width=1)
    draw.line([b0, b5, b4, b3], fill=K[0], width=1)
    draw.line([v5, b5], fill=K[0], width=1)
    draw.line([v4, b4], fill=K[0], width=1)

    # Subtle columnar jointing / rock fracture accents along faces
    mid_y1 = (v5[1] + base_y) // 2
    mid_x_l = (v0[0] + v5[0] + dx) // 2
    mid_x_c = (v5[0] + v4[0] + dx) // 2
    px(img, mid_x_l, mid_y1 - 1, K[4])
    px(img, mid_x_c, mid_y1 + 2, K[1])

    # Flat pale polygonal top end
    fill_poly(draw, top_pts, top_cols[1])
    # Top-left planar gradient across polygonal top
    fill_poly(draw, [v0, v1, v5], top_cols[2])
    draw.line([v2, v3, v4], fill=top_cols[0], width=1)

    # Crisp dark outline around back/side perimeter of polygon cap
    draw.line([v0, v1, v2, v3], fill=K[0], width=1)
    # Bright pale bevel highlight along front rim separating top plane from front faces
    draw.line([v0, v5], fill=top_cols[2], width=1)
    draw.line([v5, v4], fill=top_cols[2], width=1)
    draw.line([v4, v3], fill=top_cols[1], width=1)
    px(img, v0[0], v0[1], K[0])
    px(img, v3[0], v3[1], K[0])


def draw_basalt_rosette():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    K = RAMP["kuro"]
    IB = RAMP["ibushi"]
    S = RAMP["soil"]

    # Back soil bed & contact shadow silhouette
    back_soil = [
        (2, 25), (6, 22), (25, 22), (29, 25),
        (30, 27), (28, 29), (23, 30), (8, 30), (3, 29), (1, 27)
    ]
    fill_poly(draw, back_soil, S[1])
    draw.line(back_soil + [back_soil[0]], fill=S[0], width=1)

    # 1. Outer-Left basalt prism (tilted outward up-left)
    p1_top = [(1, 8), (3, 6), (7, 6), (9, 8), (7, 11), (4, 11)]
    draw_hex_prism(
        img, draw, p1_top, dx=2, base_y=24,
        face_cols=(K[4], K[3], K[2]),
        top_cols=(K[5], K[6], IB[7])
    )

    # 2. Outer-Right basalt prism (tilted outward up-right)
    p5_top = [(22, 9), (24, 7), (28, 7), (30, 9), (27, 12), (24, 12)]
    draw_hex_prism(
        img, draw, p5_top, dx=-2, base_y=24,
        face_cols=(K[3], K[2], K[1]),
        top_cols=(K[5], K[6], K[7])
    )

    # 3. Tall Center basalt prism (upright crown of fan, central shaft visible to base)
    p3_top = [(11, 4), (13, 2), (18, 2), (20, 4), (17, 7), (14, 7)]
    draw_hex_prism(
        img, draw, p3_top, dx=0, base_y=26,
        face_cols=(K[4], K[3], K[1]),
        top_cols=(K[6], K[7], IB[7])
    )
    # Extra mineral highlight & joint detail on tall center prism
    vline(img, 12, 8, 12, K[4])
    px(img, 15, 10, K[4])
    px(img, 15, 19, K[2])

    # 4. Front-Left basalt prism (jutting forward-left)
    p2_top = [(4, 14), (6, 12), (11, 12), (13, 14), (10, 17), (7, 17)]
    draw_hex_prism(
        img, draw, p2_top, dx=1, base_y=27,
        face_cols=(K[4], K[3], K[2]),
        top_cols=(K[6], K[7], IB[7])
    )
    px(img, 6, 19, K[5])
    px(img, 9, 22, K[2])

    # 5. Front-Right basalt prism (jutting forward-right)
    p4_top = [(18, 15), (20, 13), (25, 13), (27, 15), (24, 18), (21, 18)]
    draw_hex_prism(
        img, draw, p4_top, dx=-1, base_y=27,
        face_cols=(K[3], K[2], K[1]),
        top_cols=(K[5], K[6], K[7])
    )
    px(img, 19, 20, K[4])
    px(img, 22, 23, K[1])

    # Foreground displaced soil clods wrapping around the jutting prism bases
    # Contact shadow along very bottom rim
    hline(img, 3, 28, 29, S[0])
    hline(img, 7, 24, 30, S[0])
    hline(img, 2, 4, 28, S[0])
    hline(img, 27, 29, 28, S[0])

    # Left soil mound (x=2..10, y=24..28)
    fill_poly(draw, [(2, 26), (4, 24), (8, 25), (9, 28), (3, 28)], S[3])
    hline(img, 4, 6, 24, S[4])
    px(img, 4, 25, S[5])
    px(img, 5, 25, S[5])
    hline(img, 3, 7, 26, S[4])
    hline(img, 3, 8, 27, S[2])
    hline(img, 3, 8, 28, S[1])
    px(img, 1, 26, S[0])
    px(img, 1, 27, S[0])
    px(img, 2, 25, S[0])

    # Center soil collar pushed up between & across front prisms (x=8..23, y=25..29)
    fill_poly(draw, [(8, 27), (14, 26), (16, 25), (18, 27), (23, 27), (23, 29), (8, 29)], S[2])
    hline(img, 9, 13, 27, S[4])
    px(img, 10, 27, S[5])
    hline(img, 14, 16, 25, S[4])
    px(img, 15, 25, S[5])
    hline(img, 14, 17, 26, S[3])
    hline(img, 18, 22, 27, S[3])
    hline(img, 8, 17, 28, S[2])
    hline(img, 18, 23, 28, S[1])
    hline(img, 8, 23, 29, S[1])
    hline(img, 10, 21, 29, S[0])

    # Right soil mound (x=22..29, y=24..28)
    fill_poly(draw, [(23, 26), (26, 24), (29, 26), (28, 28), (23, 28)], S[2])
    hline(img, 25, 27, 25, S[3])
    px(img, 25, 25, S[4])
    hline(img, 24, 28, 27, S[1])
    px(img, 30, 26, S[0])
    px(img, 30, 27, S[0])
    px(img, 29, 25, S[0])

    # Small loose basalt chips resting on soil
    px(img, 6, 26, K[4])
    px(img, 7, 26, K[1])
    px(img, 24, 27, K[3])
    px(img, 25, 27, K[0])

    return img


def validate_sprite(name, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main():
    random.seed(16)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-burrow-bank", (32, 16), draw_burrow_bank()),
        ("fa-shell-ginger", (16, 32), draw_shell_ginger()),
        ("fa-basalt-rosette", (32, 32), draw_basalt_rosette()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()