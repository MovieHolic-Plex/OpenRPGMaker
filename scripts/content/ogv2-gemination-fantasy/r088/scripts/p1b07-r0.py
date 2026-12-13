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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, col)


def bresenham(img, x0, y0, x1, y1, col):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_row_spans(img, y, x_start, indices, ramp):
    for i, idx in enumerate(indices):
        if idx is not None:
            put(img, x_start + i, y, ramp[idx])


def draw_plum_ball(img, cx, cy, ramp):
    # Crisp 7x7 sphere (rows of width 3, 5, 7, 7, 7, 5, 3) with top-left lighting
    rows = [
        (-3, [-1, -1, 0, 0, 0, -1, -1]),
        (-2, [-1, 0, 3, 3, 2, 0, -1]),
        (-1, [0, 3, 4, 3, 2, 1, 0]),
        (0,  [0, 3, 3, 2, 2, 1, 0]),
        (1,  [0, 2, 2, 2, 1, 1, 0]),
        (2,  [-1, 0, 1, 1, 1, 0, -1]),
        (3,  [-1, -1, 0, 0, 0, -1, -1]),
    ]
    for dy, pattern in rows:
        for i, shade in enumerate(pattern):
            if shade >= 0:
                put(img, cx - 3 + i, cy + dy, ramp[shade])


def draw_stitch_pony():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    fw = PAL["floorwood"]  # 0..5 honey wood bench
    cd = PAL["cedar"]      # 0..6 sycamore seed-wing jaws
    gr = PAL["green"]      # 0..5 folded green leather
    cr = PAL["cream"]      # stitch highlights
    ink = PAL["ink"]       # contact shadow

    # 1. Soft opaque contact shadow under bench legs and trestle
    hline(img, 6, 16, 28, ink[1])
    hline(img, 5, 17, 29, ink[0])
    hline(img, 7, 15, 30, ink[1])

    hline(img, 32, 42, 28, ink[1])
    hline(img, 31, 43, 29, ink[0])
    hline(img, 33, 41, 30, ink[1])

    hline(img, 17, 31, 29, ink[1])

    # 2. Rear legs (3/4 inset)
    for lx in (11, 33):
        rect(img, lx, 22, lx + 3, 27, fw[0])
        vline(img, lx + 1, 23, 26, fw[2])
        vline(img, lx + 2, 23, 26, fw[1])

    # 3. Low trestle stretcher bar connecting legs
    hline(img, 9, 39, 25, fw[0])
    hline(img, 9, 39, 26, fw[2])
    hline(img, 10, 24, 26, fw[3])
    hline(img, 9, 39, 27, fw[0])

    # 4. Long honey-colored bench seat (3/4 top plane y=16..21 + front apron y=22..24)
    hline(img, 6, 42, 16, fw[0])
    # Top plane (6px tall)
    put(img, 5, 17, fw[0])
    hline(img, 6, 42, 17, fw[5])
    put(img, 43, 17, fw[0])

    for y in (18, 19, 20):
        put(img, 4, y, fw[0])
        hline(img, 5, 43, y, fw[4])
        put(img, 44, y, fw[0])

    # Subtle honey wood grain & sculpted craftsperson saddle contour on right half
    hline(img, 6, 11, 18, fw[5])
    hline(img, 24, 31, 18, fw[5])
    hline(img, 29, 39, 19, fw[3])
    hline(img, 30, 38, 18, fw[3])
    hline(img, 30, 38, 20, fw[5])
    hline(img, 22, 27, 20, fw[3])
    put(img, 41, 19, fw[3])
    put(img, 42, 19, fw[3])

    # Front top bevel highlight
    put(img, 4, 21, fw[0])
    hline(img, 5, 36, 21, fw[5])
    hline(img, 37, 43, 21, fw[4])
    put(img, 44, 21, fw[0])

    # Front apron face (y=22..24) showing thickness and elven relief carving
    put(img, 4, 22, fw[0])
    hline(img, 5, 35, 22, fw[3])
    hline(img, 36, 43, 22, fw[2])
    put(img, 44, 22, fw[0])

    put(img, 5, 23, fw[0])
    hline(img, 6, 34, 23, fw[2])
    hline(img, 35, 42, 23, fw[1])
    for nx in (15, 18, 24, 28, 32):
        put(img, nx, 23, fw[1])
        put(img, nx + 1, 22, fw[4])
    put(img, 43, 23, fw[0])

    hline(img, 6, 42, 24, fw[0])

    # 5. Front legs with carved elven taper
    # Front-left leg (x=7..11, y=23..29)
    for y in range(23, 29):
        put(img, 7, y, fw[0])
        put(img, 8, y, fw[4] if y < 27 else fw[3])
        put(img, 9, y, fw[3] if y < 28 else fw[2])
        put(img, 10, y, fw[2] if y < 27 else fw[1])
        put(img, 11, y, fw[0])
    hline(img, 7, 11, 29, fw[0])

    # Front-right leg (x=37..41, y=23..29)
    for y in range(23, 29):
        put(img, 37, y, fw[0])
        put(img, 38, y, fw[3])
        put(img, 39, y, fw[2])
        put(img, 40, y, fw[1])
        put(img, 41, y, fw[0])
    hline(img, 37, 41, 29, fw[0])

    # Mortise mounting block on left end of bench top where jaws rise (x=11..22, y=18..20)
    hline(img, 12, 21, 19, fw[1])
    hline(img, 12, 21, 20, fw[2])
    put(img, 11, 19, fw[3])
    put(img, 22, 19, fw[3])

    # 6. Horizontal wooden clamping screw & toggle passing through jaws (y=13..14)
    # Left toggle knob
    rect(img, 6, 12, 8, 15, fw[0])
    put(img, 7, 12, fw[5])
    put(img, 7, 13, fw[4])
    put(img, 7, 14, fw[3])
    # Screw shaft across center gap and right end
    hline(img, 8, 26, 13, fw[4])
    hline(img, 8, 26, 14, fw[2])
    hline(img, 14, 19, 12, fw[0])
    hline(img, 14, 19, 15, fw[0])
    put(img, 26, 13, fw[0])
    put(img, 26, 14, fw[0])
    put(img, 25, 12, fw[0])
    put(img, 25, 15, fw[0])

    # 7. Folded strip of green leather (lower tail between jaws + upper 3/4 folded loop)
    # Lower tail hanging between jaws above clamping screw (y=6..12, x=15..18)
    for y in range(6, 12):
        put(img, 15, y, gr[0])
        put(img, 16, y, gr[3] if y < 10 else gr[2])
        put(img, 17, y, gr[2] if y < 10 else gr[1])
        put(img, 18, y, gr[0])
    hline(img, 15, 18, 12, gr[0])

    # Trailing back portion of folded green strip extending slightly right in 3/4 depth (drawn before right jaw tip)
    draw_row_spans(img, 5, 21, [2, 2, 1, 2, 0], gr)
    draw_row_spans(img, 6, 22, [0, 1, 1, 0], gr)

    # 8. Two stout sycamore seed-wing jaws rising together at left end (x=8..25, y=5..19)
    # Left jaw: plump samara seed-base at bottom, winged blade flaring left with veins, curving in to pinch
    left_jaw = {
        19: (12, [0, 0, 0, 0]),
        18: (11, [0, 4, 3, 2, 0]),
        17: (11, [0, 5, 4, 3, 0]),
        16: (10, [0, 5, 5, 4, 2, 0]),
        15: (10, [0, 5, 4, 3, 0]),
        14: (9,  [0, 6, 4, 5, 3, 0]),
        13: (9,  [0, 6, 5, 3, 4, 0]),
        12: (8,  [0, 6, 5, 4, 2, 3, 0]),
        11: (8,  [0, 6, 4, 5, 3, 2, 0]),
        10: (8,  [0, 6, 5, 3, 4, 2, 0]),
        9:  (9,  [0, 6, 5, 4, 3, 2, 0]),
        8:  (9,  [0, 6, 5, 4, 4, 3, 0]),
        7:  (10, [0, 6, 5, 4, 3, 0]),
        6:  (11, [0, 6, 5, 4, 0]),
        5:  (12, [0, 5, 4, 0]),
        4:  (13, [0, 0]),
    }
    for y, (xs, cols) in left_jaw.items():
        draw_row_spans(img, y, xs, cols, cd)

    # Right jaw: paired stout samara seed-wing flaring right with veins, curving in to pinch leather
    right_jaw = {
        19: (18, [0, 0, 0, 0]),
        18: (18, [0, 4, 3, 1, 0]),
        17: (18, [0, 4, 3, 2, 0]),
        16: (18, [0, 4, 4, 3, 1, 0]),
        15: (19, [0, 4, 3, 2, 0]),
        14: (19, [0, 5, 3, 4, 2, 0]),
        13: (19, [0, 4, 4, 2, 1, 0]),
        12: (19, [0, 5, 3, 4, 2, 1, 0]),
        11: (19, [0, 4, 4, 2, 3, 1, 0]),
        10: (19, [0, 5, 3, 3, 2, 1, 0]),
        9:  (18, [0, 5, 4, 3, 2, 1, 0]),
        8:  (18, [0, 5, 4, 4, 3, 2, 0]),
        7:  (18, [0, 5, 4, 3, 2, 0]),
        6:  (18, [0, 5, 4, 3, 0]),
        5:  (18, [0, 4, 3, 0]),
        4:  (19, [0, 0]),
    }
    for y, (xs, cols) in right_jaw.items():
        draw_row_spans(img, y, xs, cols, cd)

    # 9. Upper folded crest of green leather strip pinched tightly above the jaws (y=1..6, x=14..26)
    leather_top = {
        1: (15, [0, 0, 0, 0, 0, 0, 0, 0]),
        2: (14, [0, 5, 5, 5, 5, 5, 5, 4, 4, 4, 0]),
        3: (14, [0, 4, 4, 4, 4, 4, 4, 4, 3, 3, 1, 0]),
        4: (14, [0, 3, 3, 3, 3, 3, 3, 3, 2, 0, 2, 0]),
        5: (15, [0, 3, 2, 0]),
    }
    for y, (xs, cols) in leather_top.items():
        draw_row_spans(img, y, xs, cols, gr)

    # Connect right end of folded U-crease smoothly
    put(img, 25, 2, gr[0])
    put(img, 26, 3, gr[0])
    put(img, 26, 4, gr[0])
    put(img, 25, 5, gr[0])

    # Fine pale leather stitching dots along upper seam
    for sx in (16, 18, 20, 22):
        put(img, sx, 3, cr[5])

    return img


def draw_moonleaf_fan_bed():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    kw = PAL["kawara"]     # 0..7 silver moonleaf
    cw = PAL["coolwhite"]  # 5 gleaming silver sheen
    bl = PAL["blue"]       # 0..5 blue mattress
    wh = PAL["white"]      # 0..6 pillow
    wd = PAL["wood"]       # 0..6 low root feet
    ink = PAL["ink"]       # contact shadow

    # 1. Soft opaque contact shadow beneath the root feet and silver leaf belly
    hline(img, 8, 20, 28, ink[1])
    hline(img, 7, 21, 29, ink[0])
    hline(img, 9, 19, 30, ink[1])

    hline(img, 28, 41, 28, ink[1])
    hline(img, 27, 42, 29, ink[0])
    hline(img, 29, 40, 30, ink[1])

    hline(img, 20, 28, 29, ink[1])

    # 2. Two low gnarled wooden root feet (left x=8..19, right x=29..40, y=24..29)
    left_root = {
        24: (11, [0, 4, 4, 3, 2, 0]),
        25: (10, [0, 5, 4, 3, 3, 2, 1, 0]),
        26: (9,  [0, 5, 4, 3, 0, 3, 2, 1, 0]),
        27: (8,  [0, 5, 4, 2, 0, 0, 3, 2, 1, 0]),
        28: (8,  [0, 4, 3, 0, None, None, 0, 3, 2, 1, 0]),
        29: (8,  [0, 0, 0, None, None, None, None, 0, 0, 0, 0]),
    }
    for y, (xs, cols) in left_root.items():
        draw_row_spans(img, y, xs, cols, wd)

    right_root = {
        24: (31, [0, 4, 4, 3, 2, 0]),
        25: (30, [0, 5, 4, 3, 3, 2, 1, 0]),
        26: (29, [0, 5, 4, 2, 0, 3, 2, 1, 0]),
        27: (28, [0, 4, 3, 2, 0, 0, 3, 2, 1, 0]),
        28: (28, [0, 4, 2, 0, None, None, 0, 3, 1, 1, 0]),
        29: (28, [0, 0, 0, None, None, None, None, 0, 0, 0, 0]),
    }
    for y, (xs, cols) in right_root.items():
        draw_row_spans(img, y, xs, cols, wd)

    # 3. Silver leaf back folded edge (fan-shaped scalloped backrest behind mattress, x=8..45, y=5..16)
    def back_top_y(x):
        if x < 11:
            return 13 - (x - 8)
        if x <= 17:
            return 6 if x >= 15 else 8 - (x - 12) // 2
        # Scalloped moonleaf fan lobes
        if 18 <= x <= 23:
            return 5 if 19 <= x <= 22 else 6
        if 24 <= x <= 30:
            return 5 if 25 <= x <= 29 else 6
        if 31 <= x <= 37:
            return 6 if 32 <= x <= 36 else 7
        if 38 <= x <= 42:
            return 8 if x <= 40 else 10
        return 12 + (x - 43)

    for x in range(8, 46):
        yt = back_top_y(x)
        yb = 17 if x < 42 else 21
        if yt >= yb:
            continue
        put(img, x, yt, kw[0])
        if yt + 1 < yb:
            put(img, x, yt + 1, cw[5] if x < 37 else kw[7])
        for y in range(yt + 2, yb):
            # Smooth vertical concave shading down toward mattress crease
            t = (y - yt) / max(1, (yb - yt))
            if t < 0.35:
                col = kw[6]
            elif t < 0.65:
                col = kw[5]
            else:
                col = kw[4] if x < 34 else kw[3]
            put(img, x, y, col)

    # Left & right outline closure of back folded leaf
    vline(img, 8, 13, 16, kw[0])
    vline(img, 45, 13, 19, kw[0])

    # Radiating silver fan veins across the folded-up back leaf
    veins = [
        (10, 14, 19, 6),
        (12, 14, 26, 6),
        (15, 14, 34, 7),
        (18, 15, 41, 10),
    ]
    for x0, y0, x1, y1 in veins:
        bresenham(img, x0, y0, x1, y1, kw[7])
        bresenham(img, x0 + 1, y0, x1 + 1, y1 + 1, kw[3])

    # Re-enforce crisp top outline of back leaf scallops after vein lines
    for x in range(8, 46):
        put(img, x, back_top_y(x), kw[0])

    # 4. Blue mattress resting lengthwise in 3/4 view (x=9..41, y=12..21)
    for x in range(10, 42):
        # Taper slightly at head and foot to nestle organically into the leaf
        yt = 12 if 13 <= x <= 36 else (13 if 11 <= x <= 39 else 14)
        yb = 21 if 12 <= x <= 38 else 20
        put(img, x, yt, bl[0])
        for y in range(yt + 1, yb + 1):
            if y <= yt + 1:
                col = bl[5] if x < 28 else bl[4]
            elif y <= 17:
                col = bl[4] if (x + y < 48) else bl[3]
            elif y == 18:
                col = bl[3] if x < 32 else bl[2]
            else:
                # Shaded front face of mattress above silver leaf lip
                col = bl[2] if y == 19 else bl[1]
            put(img, x, y, col)
    vline(img, 9, 14, 19, bl[0])
    vline(img, 41, 14, 19, bl[0])

    # Tufted elven quilting dimples on mattress top plane
    for tx, ty in ((22, 15), (28, 15), (34, 16), (25, 17), (31, 17)):
        put(img, tx, ty, bl[2])
        put(img, tx - 1, ty, bl[5])

    # 5. Plump white pillow at head end (x=9..18, y=12..18)
    pillow_rows = {
        12: (11, [0, 0, 0, 0, 0, 0]),
        13: (10, [0, 6, 6, 6, 5, 4, 0]),
        14: (9,  [0, 6, 6, 5, 5, 5, 3, 0]),
        15: (9,  [0, 6, 5, 4, 5, 4, 3, 2, 0]),
        16: (9,  [0, 5, 5, 4, 4, 3, 2, 1, 0]),
        17: (10, [0, 4, 3, 3, 2, 2, 1, 0]),
        18: (11, [0, 0, 0, 0, 0, 0]),
    }
    for y, (xs, cols) in pillow_rows.items():
        draw_row_spans(img, y, xs, cols, wh)
    # Soft pillow contact shadow on blue mattress
    vline(img, 18, 14, 17, bl[1])
    hline(img, 12, 17, 19, bl[1])

    # 6. Lower silver leaf cradle, rolled front lip, and scalloped right fan-tip (x=5..46, y=14..25)
    # Right scalloped fan foot-end wrapping around mattress end (x=39..46, y=13..22)
    fan_foot = {
        13: (42, [0, 7, 6, 0]),
        14: (41, [0, 7, 6, 5, 0]),
        15: (41, [0, 6, 7, 5, 4, 0]),
        16: (40, [0, 7, 6, 5, 4, 0]),
        17: (40, [0, 6, 7, 5, 4, 3, 0]),
        18: (39, [0, 7, 6, 5, 4, 3, 0]),
        19: (38, [0, 7, 6, 5, 4, 3, 0]),
        20: (37, [0, 7, 6, 5, 4, 2, 0]),
    }
    for y, (xs, cols) in fan_foot.items():
        draw_row_spans(img, y, xs, cols, kw)

    # Front rolled silver leaf rim & shaded under-cradle (x=6..43, y=20..25)
    for x in range(6, 44):
        if x < 9:
            yt = 18 + (8 - x) // 2
            yb = 23
        elif x > 39:
            yt = 20
            yb = 24 - (x - 39) // 2
        else:
            # Gentle fan wave along the front rolled edge
            yt = 20 if (x % 9 not in (0, 1)) else 21
            yb = 25 if 12 <= x <= 36 else 24

        put(img, x, yt, kw[0])
        if yt + 1 < yb:
            put(img, x, yt + 1, cw[5] if x < 33 else kw[7])
        for y in range(yt + 2, yb):
            if y == yt + 2:
                col = kw[5] if x < 30 else kw[4]
            elif y == yb - 1:
                col = kw[2]
            else:
                col = kw[3]
            put(img, x, y, col)
        put(img, x, yb, kw[0])

    # Subtle diagonal fan rib highlights on front leaf belly
    for rx in (15, 22, 29, 36):
        put(img, rx, 22, kw[6])
        put(img, rx + 1, 23, kw[5])
        put(img, rx + 2, 23, kw[2])

    # 7. Pointed silver stem end sweeping up on the left and curling above the pillow (x=2..17, y=2..21)
    # Clear air gap left at y=9..11 above pillow (y=12) so curl silhouette reads sharply at 1x
    stem_rows = {
        2:  (7,  [0, 0, 0, 0, 0, 0, 0]),
        3:  (5,  [0, 0, 7, 8, 8, 8, 7, 7, 6, 0, 0]),
        4:  (4,  [0, 7, 8, 6, 4, 3, 3, 4, 6, 7, 6, 0]),
        5:  (3,  [0, 7, 6, 4, 0, 0, 0, 0, 0, 0, 4, 6, 5, 0]),
        6:  (2,  [0, 7, 6, 3, 0, None, None, None, None, None, None, 0, 5, 4, 0]),
        7:  (2,  [0, 8, 5, 3, 0, None, None, None, None, None, None, 0, 6, 2, 0]),
        8:  (2,  [0, 7, 5, 2, 0, None, None, None, None, None, 0, 6, 0]),
        9:  (2,  [0, 7, 5, 2, 0, None, None, None, None, None, 0]),
        10: (2,  [0, 7, 5, 2, 0]),
        11: (2,  [0, 7, 5, 3, 0]),
        12: (2,  [0, 7, 6, 3, 0]),
        13: (2,  [0, 7, 6, 4, 2, 0]),
        14: (3,  [0, 7, 6, 4, 2, 0]),
        15: (3,  [0, 7, 6, 5, 3, 2, 0]),
        16: (4,  [0, 7, 6, 5, 4, 2, 0]),
        17: (4,  [0, 6, 6, 5, 4, 3, 0]),
        18: (5,  [0, 6, 5, 4, 3, 0]),
        19: (5,  [0, 5, 4, 3, 0]),
        20: (6,  [0, 4, 3, 0]),
    }
    silver_ramp = kw + [cw[5]]  # index 8 -> cw[5]
    for y, (xs, cols) in stem_rows.items():
        draw_row_spans(img, y, xs, cols, silver_ramp)

    return img


def draw_hazel_bowling_return():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    hz = PAL["cedar"]  # 0..6 pale hazel wood rails, scoop & forked feet
    pl = PAL["pink"]   # 0..5 plum-colored wooden balls
    ink = PAL["ink"]   # contact shadow

    # 1. Soft opaque contact shadows under the three forked stands
    hline(img, 5, 16, 28, ink[1])
    hline(img, 4, 17, 29, ink[0])
    hline(img, 6, 15, 30, ink[1])

    hline(img, 22, 32, 28, ink[1])
    hline(img, 21, 33, 29, ink[0])
    hline(img, 23, 31, 30, ink[1])

    hline(img, 34, 44, 28, ink[1])
    hline(img, 33, 45, 29, ink[0])
    hline(img, 35, 43, 30, ink[1])

    hline(img, 17, 22, 29, ink[1])

    # 2. Forked hazel branch feet
    # Left tall Y-forked stand (supports both high rails and splits into forked toes at floor)
    left_stand = {
        8:  (11, [0, 4, 2, 0]),
        9:  (11, [0, 4, 2, 0]),
        10: (11, [0, 4, 2, 0]),
        11: (11, [0, 4, 3, 0]),
        12: (10, [0, 5, 3, 2, 0]),
        13: (10, [0, 5, 4, 2, 0]),
        16: (8,  [0, 5, 4, 3, 2, 0]),
        17: (8,  [0, 5, 4, 3, 2, 0]),
        18: (9,  [0, 5, 4, 2, 0]),
        19: (9,  [0, 5, 4, 2, 0]),
        20: (9,  [0, 5, 4, 2, 0]),
        21: (9,  [0, 5, 3, 2, 0]),
        22: (8,  [0, 5, 4, 3, 2, 0]),
        23: (8,  [0, 5, 4, 3, 2, 1, 0]),
        24: (7,  [0, 5, 4, 2, 0, 3, 2, 1, 0]),
        25: (6,  [0, 5, 4, 2, 0, None, 0, 3, 2, 1, 0]),
        26: (6,  [0, 5, 3, 0, None, None, None, 0, 3, 2, 0]),
        27: (5,  [0, 5, 4, 0, None, None, None, None, 0, 3, 1, 0]),
        28: (5,  [0, 4, 3, 0, None, None, None, None, 0, 3, 1, 0]),
        29: (5,  [0, 0, 0, 0, None, None, None, None, 0, 0, 0, 0]),
    }
    for y, (xs, cols) in left_stand.items():
        draw_row_spans(img, y, xs, cols, hz)

    # Rear support glimpse behind scoop
    rect(img, 30, 22, 33, 26, hz[0])
    vline(img, 31, 23, 25, hz[2])
    vline(img, 32, 23, 25, hz[1])

    # Two stout low forked feet under the broad scoop (x=22..32 and x=34..44, y=23..29)
    for fx in (22, 34):
        scoop_foot = {
            23: (fx + 2, [0, 4, 4, 3, 2, 0]),
            24: (fx + 1, [0, 5, 4, 3, 3, 2, 1, 0]),
            25: (fx + 1, [0, 5, 4, 0, 0, 3, 2, 0]),
            26: (fx,     [0, 5, 4, 2, 0, 0, 3, 2, 1, 0]),
            27: (fx,     [0, 5, 3, 0, None, None, 0, 3, 2, 0]),
            28: (fx,     [0, 4, 2, 0, None, None, 0, 3, 1, 0]),
            29: (fx,     [0, 0, 0, None, None, None, None, 0, 0, 0]),
        }
        for y, (xs, cols) in scoop_foot.items():
            draw_row_spans(img, y, xs, cols, hz)

    # 3. Broad concave hazel scoop at the low front-right end (x=23..45, y=10..25)
    # Draw interior basin & back rim first so balls can nestle inside behind front rim
    for x in range(23, 46):
        dx = (x - 34.5) / 11.5
        curve = dx * dx
        yt = int(round(10 + 3.2 * curve))
        yb_inner = int(round(21 - 2.6 * curve))
        yb_outer = int(round(25 - 3.0 * curve))
        if yt >= yb_outer:
            continue

        # Back outer outline & bright pale hazel back rim (2px)
        put(img, x, yt, hz[0])
        if yt + 1 <= yb_outer:
            put(img, x, yt + 1, hz[6] if x < 41 else hz[5])
        if yt + 2 <= yb_outer:
            put(img, x, yt + 2, hz[5] if x < 40 else hz[4])

        # Concave interior of the broad scoop
        for y in range(yt + 3, yb_inner + 1):
            if y == yt + 3:
                col = hz[2]  # overhang shadow inside upper bowl wall
            elif y <= yt + 5:
                col = hz[3] if x < 39 else hz[2]
            else:
                col = hz[4] if x < 38 else hz[3]
            put(img, x, y, col)

        # Store front wall base (will re-draw front lip over bottom of balls)
        for y in range(yb_inner + 1, yb_outer):
            put(img, x, y, hz[3] if x < 36 else hz[2])
        put(img, x, yb_outer, hz[0])

    # Side outlines of scoop nose
    vline(img, 45, 13, 21, hz[0])
    vline(img, 44, 13, 21, hz[4])
    put(img, 44, 12, hz[0])
    put(img, 44, 22, hz[0])

    # Small wooden cross-spacer tying the two rails at x=19..21 before dipping into scoop
    for x in range(19, 22):
        vline(img, x, 11, 18, hz[0] if x in (19, 21) else hz[3])

    # 4. Two parallel pale hazel rails dipping smoothly down-right into the broad scoop (x=3..25)
    def rail_y(x):
        t = max(0.0, (x - 4) / 21.0)
        return int(round(3 + 8.0 * (t ** 1.2)))

    # Back rail (x=4..25)
    for x in range(4, 26):
        yb = rail_y(x)
        put(img, x, yb, hz[0])
        put(img, x, yb + 1, hz[6])  # pale top plane
        put(img, x, yb + 2, hz[5])  # pale top plane front bevel
        put(img, x, yb + 3, hz[3])  # inner vertical rail face
        if x < 24:
            put(img, x, yb + 4, hz[0])  # bottom outline (merges smoothly into scoop at x=24..25)
    # Rounded intake cap of back rail
    vline(img, 3, 4, 6, hz[0])

    # Front rail (x=3..25, offset +7px in Y leaving a clean 2px open channel between rails!)
    for x in range(4, 26):
        yf = rail_y(x) + 7
        if x < 24:
            put(img, x, yf, hz[0])
        put(img, x, yf + 1, hz[6])  # pale top plane
        put(img, x, yf + 2, hz[5])  # pale top plane
        put(img, x, yf + 3, hz[4] if x < 16 else hz[3])  # outer front face
        put(img, x, yf + 4, hz[0])  # bottom outline
    vline(img, 3, 11, 13, hz[0])

    # 5. Cast shadow of the three balls inside the concave wooden scoop
    rect(img, 28, 17, 41, 20, hz[2])
    hline(img, 29, 40, 19, hz[1])

    # 6. Three plum-colored wooden balls nestled together at the low front end of the scoop
    # Back-top ball, front-left ball, front-right ball
    draw_plum_ball(img, 35, 13, pl)
    draw_plum_ball(img, 30, 16, pl)
    draw_plum_ball(img, 37, 17, pl)

    # 7. Front curved rim & exterior wall of the hazel scoop cradling the bottom edge of the front balls
    for x in range(24, 45):
        dx = (x - 34.5) / 11.5
        curve = dx * dx
        y_lip = int(round(20 - 1.8 * curve))
        yb_outer = int(round(25 - 3.0 * curve))
        if x <= 25:
            y_lip = max(y_lip, 19)
        # Inner edge outline along front rim where it overlaps the nestled balls
        if 27 <= x <= 42:
            put(img, x, y_lip, hz[0])
        put(img, x, y_lip + 1, hz[6] if x < 39 else hz[5])
        for y in range(y_lip + 2, yb_outer):
            if y == y_lip + 2:
                col = hz[4] if x < 36 else hz[3]
            else:
                col = hz[3] if x < 33 else hz[2]
            put(img, x, y, col)
        put(img, x, yb_outer, hz[0])

    # Subtle curved wood-grain highlights along front wall of the scoop
    hline(img, 27, 34, 22, hz[5])
    hline(img, 36, 41, 22, hz[3])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-sycamore-wing-stitch-pony", (48, 32), draw_stitch_pony()),
        ("fa-elven-moonleaf-fan-bed", (48, 32), draw_moonleaf_fan_bed()),
        ("fa-elven-hazel-bowling-return", (48, 32), draw_hazel_bowling_return()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()