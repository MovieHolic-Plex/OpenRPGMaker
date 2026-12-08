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
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE_HEX.values() for c in cols}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def draw_iron_roller(img, x0, y0, has_axle=True):
    """Draw a 10px-wide chunky grooved iron roller in 3/4 top-down view."""
    k = PAL["kuro"]
    st = PAL["steel"]

    # Top ellipse (5px tall: dy = 0..4, dx = 0..9)
    hline(img, x0 + 2, x0 + 7, y0 + 0, k[0])

    put(img, x0 + 1, y0 + 1, k[0])
    hline(img, x0 + 2, x0 + 4, y0 + 1, k[6])
    hline(img, x0 + 5, x0 + 7, y0 + 1, k[5])
    put(img, x0 + 8, y0 + 1, k[0])

    put(img, x0 + 0, y0 + 2, k[0])
    hline(img, x0 + 1, x0 + 3, y0 + 2, k[6])
    hline(img, x0 + 4, x0 + 6, y0 + 2, k[5])
    hline(img, x0 + 7, x0 + 8, y0 + 2, k[4])
    put(img, x0 + 9, y0 + 2, k[0])

    put(img, x0 + 0, y0 + 3, k[0])
    hline(img, x0 + 1, x0 + 2, y0 + 3, k[5])
    hline(img, x0 + 3, x0 + 6, y0 + 3, k[4])
    hline(img, x0 + 7, x0 + 8, y0 + 3, k[3])
    put(img, x0 + 9, y0 + 3, k[0])

    put(img, x0 + 0, y0 + 4, k[0])
    put(img, x0 + 1, y0 + 4, k[2])
    hline(img, x0 + 2, x0 + 4, y0 + 4, k[6])
    hline(img, x0 + 5, x0 + 7, y0 + 4, k[3])
    put(img, x0 + 8, y0 + 4, k[1])
    put(img, x0 + 9, y0 + 4, k[0])

    if has_axle:
        put(img, x0 + 4, y0 + 1, st[6])
        put(img, x0 + 5, y0 + 1, st[4])
        put(img, x0 + 4, y0 + 2, st[3])
        put(img, x0 + 5, y0 + 2, k[1])

    # Cylinder front drum with recessed middle rail-groove (dy = 5..11)
    upper_cols = [k[0], k[4], k[6], k[5], k[4], k[3], k[2], k[2], k[1], k[0]]
    groove_cols = [k[0], k[2], k[4], k[3], k[2], k[1], k[1], k[1], k[0], k[0]]
    lip_cols = [k[0], k[4], k[7], k[5], k[4], k[3], k[2], k[1], k[1], k[0]]

    for dy in (5, 6):
        for dx, col in enumerate(upper_cols):
            put(img, x0 + dx, y0 + dy, col)
    for dy in (7, 8):
        for dx, col in enumerate(groove_cols):
            put(img, x0 + dx, y0 + dy, col)
    for dx, col in enumerate(lip_cols):
        put(img, x0 + dx, y0 + 9, col)
    for dx, col in enumerate(upper_cols):
        put(img, x0 + dx, y0 + 10, col)

    # Bottom bearing collar sitting on base (dy = 11..12)
    put(img, x0 + 1, y0 + 11, k[0])
    hline(img, x0 + 2, x0 + 4, y0 + 11, k[3])
    hline(img, x0 + 5, x0 + 7, y0 + 11, k[1])
    put(img, x0 + 8, y0 + 11, k[0])
    hline(img, x0 + 2, x0 + 7, y0 + 12, k[0])


def draw_rail_bender():
    """fa-dwarven-rail-bender: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    yl = PAL["yellow"]
    k = PAL["kuro"]
    bl = PAL["blue"]
    st = PAL["steel"]
    fw = PAL["floorwood"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under squat ochre base
    hline(img, 5, 42, 28, asp[1])
    hline(img, 4, 43, 29, asp[1])
    hline(img, 6, 41, 28, asp[0])
    hline(img, 6, 12, 30, asp[1])
    hline(img, 20, 27, 30, asp[1])
    hline(img, 35, 41, 30, asp[1])
    hline(img, 6, 11, 29, asp[0])
    hline(img, 21, 26, 29, asp[0])
    hline(img, 36, 41, 29, asp[0])

    # 2. Squat ochre base - Top Plane (y = 9..19, ~45% of base height)
    top_spans = {
        9: (9, 38),
        10: (7, 40),
        11: (6, 41),
        12: (5, 42),
        13: (5, 42),
        14: (5, 42),
        15: (5, 42),
        16: (5, 42),
        17: (5, 42),
        18: (5, 42),
        19: (6, 41),
    }
    for y, (xl, xr) in top_spans.items():
        if y == 9:
            hline(img, xl, xr, y, yl[0])
        else:
            put(img, xl, y, yl[0])
            put(img, xr, y, yl[0])
            for x in range(xl + 1, xr):
                if y == 10:
                    col = yl[4] if x < 28 else yl[3]
                elif y == 19:
                    col = yl[4] if x < 24 else (yl[3] if x < 35 else yl[2])
                else:
                    if x <= xl + 2 and y <= 16:
                        col = yl[4]
                    elif x < 28 and y <= 14:
                        col = yl[3]
                    elif x < 33:
                        col = yl[3]
                    else:
                        col = yl[2]
                put(img, x, y, col)

    # Top-left bright specular glint & deck bolts on ochre top plane
    hline(img, 8, 19, 10, yl[5])
    put(img, 7, 11, yl[5])
    put(img, 6, 12, yl[5])
    for bx, by in [(7, 17), (40, 17), (18, 11), (29, 11)]:
        put(img, bx, by, yl[4])
        put(img, bx, by + 1, yl[1])

    # Center mechanical adjustment channel on top deck for front roller
    rect(img, 20, 11, 27, 19, yl[1])
    rect(img, 21, 12, 26, 18, k[1])
    vline(img, 22, 12, 18, k[3])
    vline(img, 25, 12, 18, k[2])

    # 3. Squat ochre base - Front Face (y = 20..28)
    # Recessed side bays first (x = 12..20 and x = 27..35, y = 20..27)
    rect(img, 12, 20, 20, 26, yl[2])
    hline(img, 12, 20, 20, yl[1])
    hline(img, 13, 19, 21, yl[1])
    hline(img, 13, 19, 25, yl[3])
    hline(img, 12, 20, 27, yl[0])
    put(img, 15, 23, yl[4])
    put(img, 15, 24, yl[1])
    put(img, 18, 23, yl[4])
    put(img, 18, 24, yl[1])

    rect(img, 27, 20, 35, 26, yl[1])
    rect(img, 28, 22, 34, 25, yl[2])
    hline(img, 27, 35, 20, yl[1])
    hline(img, 27, 35, 27, yl[0])
    put(img, 29, 23, yl[3])
    put(img, 29, 24, yl[0])
    put(img, 32, 23, yl[3])
    put(img, 32, 24, yl[0])

    # Left corner pier (x = 5..12, y = 19..28)
    vline(img, 5, 19, 27, yl[0])
    vline(img, 6, 20, 27, yl[4])
    vline(img, 7, 20, 27, yl[4])
    rect(img, 8, 20, 10, 27, yl[3])
    vline(img, 11, 20, 27, yl[2])
    vline(img, 12, 20, 27, yl[0])
    hline(img, 6, 11, 20, yl[1])
    put(img, 6, 20, yl[4])
    hline(img, 6, 11, 28, yl[0])
    put(img, 9, 23, yl[5])
    put(img, 9, 24, yl[1])

    # Right corner pier (x = 35..42, y = 19..28)
    vline(img, 35, 20, 27, yl[0])
    vline(img, 36, 20, 27, yl[3])
    rect(img, 37, 20, 39, 27, yl[2])
    vline(img, 40, 20, 27, yl[1])
    vline(img, 41, 20, 27, yl[1])
    vline(img, 42, 19, 27, yl[0])
    hline(img, 36, 41, 20, yl[1])
    hline(img, 36, 41, 28, yl[0])
    put(img, 38, 23, yl[4])
    put(img, 38, 24, yl[0])

    # Center tension-screw housing boss (x = 20..27, y = 20..28)
    vline(img, 20, 20, 27, yl[0])
    vline(img, 21, 20, 27, yl[4])
    rect(img, 22, 20, 24, 27, yl[3])
    rect(img, 25, 20, 26, 27, yl[2])
    vline(img, 27, 20, 27, yl[0])
    hline(img, 21, 26, 20, yl[1])
    hline(img, 21, 26, 28, yl[0])
    # Iron lead-screw end bolt on front center boss
    rect(img, 22, 23, 25, 26, k[0])
    put(img, 23, 24, st[5])
    put(img, 24, 24, st[3])
    put(img, 23, 25, st[3])
    put(img, 24, 25, k[2])

    # 4. Rear-left and Rear-right chunky iron rollers (behind the bent rail)
    draw_iron_roller(img, 8, 2, has_axle=True)
    draw_iron_roller(img, 30, 2, has_axle=True)

    # 5. Bent length of blue rail curving between the rear rollers and front roller
    for x in range(1, 47):
        t = (x - 23.5) / 22.5
        yt = int(round(7.6 + 8.4 * (t * t)))
        right_shade = x > 31
        far_right = x > 39

        top_hi = bl[3] if far_right else (bl[4] if right_shade else bl[5])
        top_mid = bl[2] if far_right else (bl[3] if right_shade else bl[4])
        web_col = bl[1] if right_shade else bl[2]
        foot_col = bl[2] if right_shade else bl[3]

        put(img, x, yt + 0, bl[0])
        put(img, x, yt + 1, top_hi)
        put(img, x, yt + 2, top_mid)
        put(img, x, yt + 3, web_col)
        put(img, x, yt + 4, foot_col)
        put(img, x, yt + 5, bl[0])

    # Left I-rail cut cross-section end cap (x = 1..2, y = 16..21)
    vline(img, 1, 16, 21, bl[0])
    put(img, 2, 16, bl[0])
    put(img, 2, 17, bl[5])
    put(img, 3, 17, bl[5])
    put(img, 2, 18, bl[4])
    put(img, 2, 19, bl[4])
    put(img, 2, 20, bl[5])
    put(img, 2, 21, bl[0])

    # Right I-rail cut cross-section end cap (x = 45..46, y = 16..21)
    vline(img, 46, 16, 21, bl[0])
    put(img, 45, 16, bl[0])
    put(img, 45, 17, bl[3])
    put(img, 45, 18, bl[1])
    put(img, 45, 19, bl[1])
    put(img, 45, 20, bl[2])
    put(img, 45, 21, bl[0])

    # 6. Front-center chunky iron roller (sits in front of rail's apex)
    draw_iron_roller(img, 19, 11, has_axle=False)

    # 7. Broad crank on the front roller (hub at (23..24, 13) sweeping to (32, 18))
    # Crank hub mounted on front roller top
    hline(img, 22, 25, 12, st[0])
    put(img, 21, 13, st[0])
    put(img, 22, 13, st[6])
    put(img, 23, 13, k[1])
    put(img, 24, 13, st[5])
    put(img, 25, 13, st[4])
    put(img, 26, 13, st[0])

    put(img, 21, 14, st[0])
    put(img, 22, 14, st[5])
    put(img, 23, 14, st[6])
    put(img, 24, 14, st[6])
    put(img, 25, 14, st[5])
    put(img, 26, 14, st[5])
    put(img, 27, 14, st[0])

    # Broad flanged crank arm sweeping forward-right
    put(img, 22, 15, st[0])
    hline(img, 23, 24, 15, st[3])
    hline(img, 25, 27, 15, st[6])
    put(img, 28, 15, st[5])
    put(img, 29, 15, st[0])

    hline(img, 23, 24, 16, st[0])
    hline(img, 25, 26, 16, st[3])
    hline(img, 27, 28, 16, st[6])
    hline(img, 29, 30, 16, st[5])
    put(img, 31, 16, st[0])

    hline(img, 25, 26, 17, st[0])
    hline(img, 27, 28, 17, st[3])
    hline(img, 29, 30, 17, st[5])
    hline(img, 31, 32, 17, st[4])
    put(img, 33, 17, st[0])

    hline(img, 27, 28, 18, st[0])
    hline(img, 29, 32, 18, st[2])
    put(img, 33, 18, st[0])

    hline(img, 29, 33, 19, st[0])

    # Upright turned wooden grip handle with brass cap at crank tip (x = 30..33, y = 12..17)
    hline(img, 31, 32, 12, yl[0])
    put(img, 30, 13, fw[0])
    put(img, 31, 13, yl[5])
    put(img, 32, 13, yl[3])
    put(img, 33, 13, fw[0])
    for hy, c_left, c_right in [(14, fw[5], fw[3]), (15, fw[5], fw[3]), (16, fw[4], fw[2])]:
        put(img, 30, hy, fw[0])
        put(img, 31, hy, c_left)
        put(img, 32, hy, c_right)
        put(img, 33, hy, fw[0])
    hline(img, 31, 32, 17, fw[0])

    return img


def draw_rock_splitter():
    """fa-dwarven-rock-splitter: 32x48 px."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    k = PAL["kuro"]
    st = PAL["steel"]
    sn = PAL["stone"]
    yl = PAL["yellow"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow
    hline(img, 3, 28, 44, asp[0])
    hline(img, 2, 29, 45, asp[1])
    hline(img, 4, 27, 45, asp[0])
    hline(img, 3, 8, 46, asp[1])
    hline(img, 23, 28, 46, asp[1])

    # 2. Machine's low front bed - Top Plane (y = 28..39, x = 2..29)
    bed_spans = {
        28: (4, 27),
        29: (3, 28),
        30: (2, 29),
        31: (2, 29),
        32: (2, 29),
        33: (2, 29),
        34: (2, 29),
        35: (2, 29),
        36: (2, 29),
        37: (2, 29),
        38: (2, 29),
        39: (2, 29),
    }
    for y, (xl, xr) in bed_spans.items():
        if y == 28:
            hline(img, xl, xr, y, k[0])
        else:
            put(img, xl, y, k[0])
            put(img, xr, y, k[0])
            for x in range(xl + 1, xr):
                if y == 39:
                    col = k[6] if x < 14 else (k[5] if x < 23 else k[4])
                elif x == xl + 1:
                    col = k[5]
                elif x == xr - 1:
                    col = k[2]
                else:
                    col = k[3] if x < 18 else k[2]
                put(img, x, y, col)

    # Slide track grooves across the low front bed top plane
    hline(img, 4, 27, 34, k[1])
    hline(img, 4, 20, 35, k[4])
    hline(img, 4, 27, 37, k[1])
    hline(img, 4, 19, 38, k[4])

    # Low front bed - Front Face (y = 40..44)
    # Center low beam (x = 9..22, y = 40..43)
    rect(img, 9, 40, 22, 42, k[2])
    hline(img, 9, 22, 40, k[1])
    hline(img, 9, 22, 43, k[0])
    # Center V-channel notch under splitter line
    vline(img, 15, 40, 42, k[1])
    vline(img, 16, 40, 42, k[0])

    # Left corner bed bolster foot (x = 2..8, y = 40..44)
    vline(img, 2, 40, 43, k[0])
    vline(img, 3, 40, 43, k[5])
    rect(img, 4, 40, 7, 43, k[3])
    vline(img, 4, 41, 43, k[4])
    vline(img, 8, 40, 43, k[0])
    hline(img, 3, 7, 40, k[1])
    put(img, 3, 40, k[5])
    hline(img, 3, 7, 44, k[0])
    put(img, 5, 41, yl[4])
    put(img, 5, 42, yl[1])

    # Right corner bed bolster foot (x = 23..29, y = 40..44)
    vline(img, 23, 40, 43, k[0])
    vline(img, 24, 40, 43, k[3])
    rect(img, 25, 40, 27, 43, k[2])
    vline(img, 28, 40, 43, k[1])
    vline(img, 29, 40, 43, k[0])
    hline(img, 24, 28, 40, k[1])
    hline(img, 24, 28, 44, k[0])
    put(img, 26, 41, yl[3])
    put(img, 26, 42, yl[0])

    # 3. Iron press side pillars & rear guide shaft (y = 19..31)
    # Rear center guide column behind the wedge
    rect(img, 13, 19, 18, 28, k[1])
    vline(img, 13, 19, 28, k[0])
    vline(img, 18, 19, 28, k[0])

    # Left square pillar (x = 4..8, y = 19..31)
    for y in range(19, 30):
        put(img, 4, y, k[0])
        put(img, 5, y, k[5])
        put(img, 6, y, k[4])
        put(img, 7, y, k[2])
        put(img, 8, y, k[0])
    rect(img, 3, 30, 9, 31, k[0])
    hline(img, 4, 7, 30, k[5])
    put(img, 8, 30, k[3])

    # Right square pillar (x = 23..27, y = 19..31)
    for y in range(19, 30):
        put(img, 23, y, k[0])
        put(img, 24, y, k[3])
        put(img, 25, y, k[2])
        put(img, 26, y, k[1])
        put(img, 27, y, k[0])
    rect(img, 22, 30, 28, 31, k[0])
    hline(img, 23, 26, 30, k[3])
    put(img, 27, 30, k[1])

    # 4. Split granite block - Two halves spreading across the low front bed
    # Contact shadows of granite halves on the iron bed
    hline(img, 3, 14, 38, k[1])
    hline(img, 17, 28, 38, k[1])

    # LEFT GRANITE HALF (x = 2..14, y = 26..37)
    # Top plane of left granite half (y = 26..31)
    left_top = {
        26: (4, 11),
        27: (3, 12),
        28: (2, 12),
        29: (2, 13),
        30: (2, 13),
        31: (2, 13),
    }
    for y, (xl, xr) in left_top.items():
        if y == 26:
            hline(img, xl, xr, y, sn[0])
        else:
            put(img, xl, y, sn[0])
            put(img, xr, y, sn[0])
            for x in range(xl + 1, xr):
                col = sn[6] if (y <= 28 or x <= 4) else sn[5]
                put(img, x, y, col)
    hline(img, 3, 12, 31, sn[6])
    put(img, 2, 31, sn[0])
    put(img, 13, 31, sn[0])

    # Front face & jagged inner right cleavage wall of left granite half (y = 32..37)
    for y in range(32, 38):
        xr = 13 if y <= 33 else 14
        if y == 37:
            hline(img, 2, xr, y, sn[0])
        else:
            put(img, 2, y, sn[0])
            put(img, xr, y, sn[0])
            # Front face (x = 3..11)
            for x in range(3, 12):
                put(img, x, y, sn[4] if x < 8 else sn[3])
            # Shaded inner cleavage face pointing into the split (x = 12..xr-1)
            for x in range(12, xr):
                put(img, x, y, sn[2] if x == 12 else sn[1])

    # Granite mineral speckles on left half
    for gx, gy, gc in [
        (5, 28, sn[4]), (8, 29, sn[3]), (10, 28, sn[6]), (6, 30, sn[6]),
        (4, 33, sn[5]), (6, 34, sn[2]), (9, 33, sn[5]), (8, 35, sn[2]), (10, 35, sn[4]),
    ]:
        put(img, gx, gy, gc)

    # RIGHT GRANITE HALF (x = 17..29, y = 26..37)
    # Top plane of right granite half (y = 26..31)
    right_top = {
        26: (20, 27),
        27: (19, 28),
        28: (19, 29),
        29: (18, 29),
        30: (18, 29),
        31: (18, 29),
    }
    for y, (xl, xr) in right_top.items():
        if y == 26:
            hline(img, xl, xr, y, sn[0])
        else:
            put(img, xl, y, sn[0])
            put(img, xr, y, sn[0])
            for x in range(xl + 1, xr):
                col = sn[6] if x <= xl + 2 else (sn[5] if x < 26 else sn[4])
                put(img, x, y, col)
    hline(img, 19, 28, 31, sn[5])
    put(img, 19, 31, sn[6])
    put(img, 18, 31, sn[0])
    put(img, 29, 31, sn[0])

    # Inner lit cleavage wall & front face of right granite half (y = 32..37)
    for y in range(32, 38):
        xl = 18 if y <= 33 else 17
        if y == 37:
            hline(img, xl, 29, y, sn[0])
        else:
            put(img, xl, y, sn[0])
            put(img, 29, y, sn[0])
            # Inner freshly split fracture wall catching top-left light
            for x in range(xl + 1, 20):
                put(img, x, y, sn[5] if y <= 34 else sn[4])
            # Front face (x = 20..28)
            for x in range(20, 29):
                put(img, x, y, sn[3] if x < 25 else sn[2])

    # Granite mineral speckles on right half
    for gx, gy, gc in [
        (22, 28, sn[3]), (25, 29, sn[6]), (23, 30, sn[4]), (27, 29, sn[3]),
        (21, 33, sn[5]), (23, 34, sn[1]), (26, 33, sn[4]), (25, 35, sn[1]), (22, 35, sn[2]),
    ]:
        put(img, gx, gy, gc)

    # Small split granite chips resting in the gap on the bed
    put(img, 15, 36, sn[5])
    put(img, 16, 36, sn[0])
    put(img, 16, 35, sn[4])

    # 5. Broad steel wedge pointing down from the square iron press into the split cleft
    # Upper wedge mounting collar (y = 20..21, x = 9..22)
    for y in (20, 21):
        put(img, 9, y, st[0])
        put(img, 10, y, st[6])
        hline(img, 11, 15, y, st[5])
        hline(img, 16, 19, y, st[4])
        hline(img, 20, 21, y, st[2])
        put(img, 22, y, st[0])
    hline(img, 10, 21, 21, st[2])
    put(img, 10, 21, st[5])

    # Tapered broad steel wedge blade (y = 22..33)
    wedge_spans = [
        (22, 9, 22),
        (23, 9, 22),
        (24, 10, 21),
        (25, 10, 21),
        (26, 11, 20),
        (27, 11, 20),
        (28, 12, 19),
        (29, 12, 19),
        (30, 13, 18),
        (31, 13, 18),
        (32, 14, 17),
    ]
    for y, xl, xr in wedge_spans:
        put(img, xl, y, st[0])
        put(img, xr, y, st[0])
        for x in range(xl + 1, xr):
            if x == xl + 1:
                col = st[6]
            elif x <= 15:
                col = st[5] if x < 15 else st[6]
            elif x == 16:
                col = st[3]
            elif x == xr - 1:
                col = st[2]
            else:
                col = st[4]
            put(img, x, y, col)
    # Biting chisel tip deep in the granite cleft
    hline(img, 15, 16, 33, st[0])

    # 6. Square iron press head (Top Plane y = 5..13, Front Face y = 14..19, x = 4..27)
    press_top = {
        5: (6, 25),
        6: (5, 26),
        7: (4, 27),
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (4, 27),
        13: (4, 27),
    }
    for y, (xl, xr) in press_top.items():
        if y == 5:
            hline(img, xl, xr, y, k[0])
        else:
            put(img, xl, y, k[0])
            put(img, xr, y, k[0])
            for x in range(xl + 1, xr):
                if y == 6:
                    col = k[6] if x < 18 else k[5]
                elif y == 13:
                    col = k[6] if x < 16 else (k[5] if x < 23 else k[4])
                elif x == xl + 1:
                    col = k[6]
                elif x == xr - 1:
                    col = k[3]
                else:
                    col = k[5] if (x + y < 25) else k[4]
                put(img, x, y, col)

    # Recessed panel & corner bolts on press top plane
    hline(img, 7, 24, 8, k[3])
    hline(img, 7, 24, 11, k[6])
    for bx, by in [(6, 7), (25, 7), (6, 12), (25, 12)]:
        put(img, bx, by, yl[4])

    # Square iron press - Front Face (y = 14..19, x = 4..27)
    for y in range(14, 19):
        put(img, 4, y, k[0])
        put(img, 27, y, k[0])
        for x in range(5, 27):
            if y == 14:
                col = k[2] if x > 6 else k[4]
            elif x <= 6:
                col = k[5]
            elif x < 12:
                col = k[4]
            elif x <= 19:
                col = k[4] if x < 16 else k[3]
            elif x < 25:
                col = k[2]
            else:
                col = k[1]
            put(img, x, y, col)
    hline(img, 4, 27, 19, k[0])

    # Brass dwarven bolster plate & rivets on press front face
    rect(img, 12, 15, 19, 17, yl[0])
    rect(img, 13, 15, 18, 17, yl[2])
    hline(img, 13, 16, 15, yl[4])
    put(img, 13, 16, yl[4])
    put(img, 7, 16, k[6])
    put(img, 7, 17, k[1])
    put(img, 24, 16, k[4])
    put(img, 24, 17, k[0])

    # 7. Center press screw & brass thrust collar on top of square press (y = 1..9)
    # Brass collar nut (x = 11..20, y = 7..10)
    hline(img, 12, 19, 7, yl[0])
    for y in (8, 9):
        put(img, 11, y, yl[0])
        put(img, 12, y, yl[5])
        hline(img, 13, 15, y, yl[4])
        hline(img, 16, 17, y, yl[3])
        hline(img, 18, 19, y, yl[1])
        put(img, 20, y, yl[0])
    hline(img, 12, 19, 10, yl[0])

    # Threaded vertical steel screw (x = 13..18, y = 3..7)
    for y in range(3, 8):
        put(img, 13, y, st[0])
        put(img, 18, y, st[0])
        if y % 2 == 1:
            put(img, 14, y, st[6])
            put(img, 15, y, st[5])
            put(img, 16, y, st[4])
            put(img, 17, y, st[2])
        else:
            put(img, 14, y, st[4])
            put(img, 15, y, st[3])
            put(img, 16, y, st[2])
            put(img, 17, y, st[1])

    # Top cross-head capstan bar (x = 9..22, y = 1..3)
    hline(img, 10, 21, 1, k[0])
    put(img, 9, 2, yl[0])
    put(img, 10, 2, yl[5])
    hline(img, 11, 15, 2, k[6])
    hline(img, 16, 20, 2, k[4])
    put(img, 21, 2, yl[3])
    put(img, 22, 2, yl[0])
    hline(img, 10, 21, 3, k[0])

    return img


def draw_oversized_dome(img, cx, cy):
    """Draw a chunky 6x4 steel rivet head dome centered around (cx, cy)."""
    st = PAL["steel"]
    hline(img, cx - 1, cx + 2, cy - 1, st[0])

    put(img, cx - 2, cy + 0, st[0])
    put(img, cx - 1, cy + 0, st[6])
    put(img, cx + 0, cy + 0, st[6])
    put(img, cx + 1, cy + 0, st[5])
    put(img, cx + 2, cy + 0, st[3])
    put(img, cx + 3, cy + 0, st[0])

    put(img, cx - 2, cy + 1, st[0])
    put(img, cx - 1, cy + 1, st[5])
    put(img, cx + 0, cy + 1, st[4])
    put(img, cx + 1, cy + 1, st[3])
    put(img, cx + 2, cy + 1, st[2])
    put(img, cx + 3, cy + 1, st[0])

    put(img, cx - 1, cy + 2, st[0])
    put(img, cx + 0, cy + 2, st[2])
    put(img, cx + 1, cy + 2, st[1])
    put(img, cx + 2, cy + 2, st[0])


def draw_rivet_keg():
    """fa-dwarven-rivet-keg: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    og = PAL["orange"]
    st = PAL["steel"]
    k = PAL["kuro"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow under splayed feet and hopper
    hline(img, 2, 29, 28, asp[1])
    hline(img, 5, 26, 28, asp[0])
    hline(img, 1, 6, 29, asp[1])
    hline(img, 25, 30, 29, asp[1])
    hline(img, 7, 24, 29, asp[1])
    hline(img, 2, 5, 29, asp[0])
    hline(img, 26, 29, 29, asp[0])
    hline(img, 2, 5, 30, asp[1])
    hline(img, 26, 29, 30, asp[1])

    # 2. Rear short splayed feet peeking out at sides for 3/4 depth
    # Rear-left splayed foot (x = 2..5, y = 19..23)
    put(img, 4, 19, k[0])
    put(img, 3, 20, k[0])
    put(img, 4, 20, k[4])
    put(img, 2, 21, k[0])
    put(img, 3, 21, k[5])
    put(img, 4, 21, k[3])
    put(img, 2, 22, k[0])
    put(img, 3, 22, k[3])
    put(img, 4, 22, k[2])
    hline(img, 2, 4, 23, k[0])

    # Rear-right splayed foot (x = 26..29, y = 19..23)
    put(img, 27, 19, k[0])
    put(img, 27, 20, k[2])
    put(img, 28, 20, k[0])
    put(img, 27, 21, k[2])
    put(img, 28, 21, k[1])
    put(img, 29, 21, k[0])
    put(img, 27, 22, k[1])
    put(img, 28, 22, k[1])
    put(img, 29, 22, k[0])
    hline(img, 27, 29, 23, k[0])

    # 3. Square copper hopper body (tapered front elevation y = 13..24)
    body_spans = {
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (6, 25),
        23: (6, 25),
        24: (6, 25),
    }
    for y, (xl, xr) in body_spans.items():
        if y == 24:
            hline(img, xl, xr, y, og[0])
        else:
            put(img, xl, y, og[0])
            put(img, xr, y, og[0])
            for x in range(xl + 1, xr):
                if y == 13:
                    col = og[1] if x > xl + 1 else og[3]
                elif x <= xl + 2:
                    col = og[4]
                elif x < 16:
                    col = og[3]
                elif x < xr - 2:
                    col = og[2]
                else:
                    col = og[1]
                put(img, x, y, col)

    # Horizontal copper reinforcing band & structural rivets at y = 15..16
    hline(img, 5, 26, 15, og[1])
    hline(img, 6, 16, 16, og[4])
    hline(img, 17, 25, 16, og[3])
    for rx in (7, 11, 20, 24):
        put(img, rx, 14, og[5] if rx < 16 else og[4])

    # 4. Open square copper top plane (y = 2..12, x = 3..28)
    # Back & side copper rim bars + dark hopper interior cavity
    hline(img, 4, 27, 2, og[0])
    put(img, 3, 3, og[0])
    hline(img, 4, 18, 3, og[5])
    hline(img, 19, 27, 3, og[4])
    put(img, 28, 3, og[0])

    for y in range(4, 11):
        put(img, 3, y, og[0])
        put(img, 4, y, og[5])
        put(img, 5, y, og[4])
        # Dark interior cavity
        hline(img, 6, 25, y, k[0] if y > 4 else og[0])
        put(img, 26, y, og[3])
        put(img, 27, y, og[2])
        put(img, 28, y, og[0])

    # Oversized steel rivet heads filling the open square top (staggered 2 rows)
    for dcx, dcy in [(9, 4), (15, 3), (21, 4)]:
        draw_oversized_dome(img, dcx, dcy)
    for dcx, dcy in [(8, 7), (13, 8), (18, 7), (22, 8)]:
        draw_oversized_dome(img, dcx, dcy)

    # Front bar of the open copper top rim (y = 10..12, clips bottom of front domes cleanly)
    put(img, 3, 10, og[0])
    put(img, 4, 10, og[5])
    hline(img, 5, 26, 10, og[0])
    put(img, 27, 10, og[2])
    put(img, 28, 10, og[0])

    put(img, 3, 11, og[0])
    hline(img, 4, 13, 11, og[5])
    hline(img, 14, 22, 11, og[4])
    hline(img, 23, 27, 11, og[3])
    put(img, 28, 11, og[0])

    hline(img, 4, 27, 12, og[0])
    hline(img, 5, 15, 12, og[3])
    hline(img, 16, 26, 12, og[2])
    # Corner rim bolts
    put(img, 5, 11, og[5])
    put(img, 26, 11, og[4])

    # 5. Short splayed front feet (forged dark iron bolted at lower corners)
    # Front-left splayed foot (x = 1..6, y = 21..28)
    hline(img, 4, 6, 21, k[0])
    put(img, 3, 22, k[0])
    put(img, 4, 22, k[5])
    put(img, 5, 22, st[5])
    put(img, 6, 22, k[0])

    put(img, 3, 23, k[0])
    put(img, 4, 23, k[5])
    put(img, 5, 23, k[3])
    put(img, 6, 23, k[0])

    put(img, 2, 24, k[0])
    put(img, 3, 24, k[5])
    put(img, 4, 24, k[4])
    put(img, 5, 24, k[2])
    put(img, 6, 24, k[0])

    put(img, 2, 25, k[0])
    put(img, 3, 25, k[5])
    put(img, 4, 25, k[3])
    put(img, 5, 25, k[0])

    put(img, 1, 26, k[0])
    put(img, 2, 26, k[6])
    put(img, 3, 26, k[4])
    put(img, 4, 26, k[2])
    put(img, 5, 26, k[0])

    put(img, 1, 27, k[0])
    hline(img, 2, 3, 27, k[4])
    put(img, 4, 27, k[2])
    put(img, 5, 27, k[0])
    hline(img, 1, 5, 28, k[0])

    # Front-right splayed foot (x = 25..30, y = 21..28)
    hline(img, 25, 27, 21, k[0])
    put(img, 25, 22, k[0])
    put(img, 26, 22, st[4])
    put(img, 27, 22, k[2])
    put(img, 28, 22, k[0])

    put(img, 25, 23, k[0])
    put(img, 26, 23, k[3])
    put(img, 27, 23, k[2])
    put(img, 28, 23, k[0])

    put(img, 25, 24, k[0])
    put(img, 26, 24, k[3])
    put(img, 27, 24, k[2])
    put(img, 28, 24, k[1])
    put(img, 29, 24, k[0])

    put(img, 26, 25, k[0])
    put(img, 27, 25, k[3])
    put(img, 28, 25, k[1])
    put(img, 29, 25, k[0])

    put(img, 26, 26, k[0])
    put(img, 27, 26, k[3])
    put(img, 28, 26, k[2])
    put(img, 29, 26, k[1])
    put(img, 30, 26, k[0])

    put(img, 26, 27, k[0])
    put(img, 27, 27, k[2])
    hline(img, 28, 29, 27, k[1])
    put(img, 30, 27, k[0])
    hline(img, 26, 30, 28, k[0])

    # 6. Projecting copper front chute (x = 6..25, y = 17..27)
    # Chute opening lintel & recessed copper floor
    hline(img, 7, 24, 17, og[0])
    for y in range(18, 25):
        put(img, 6, y, og[0])
        put(img, 7, y, og[5] if y < 23 else og[4])
        hline(img, 8, 23, y, og[0] if y <= 19 else og[1])
        put(img, 24, y, og[3] if y < 23 else og[2])
        put(img, 25, y, og[0])

    # Three blunt steel rivets resting side-by-side in the projecting front chute
    # Centered across inner chute x = 8..23: heads at [8..13], [13..18], [18..23]
    for rx in (8, 13, 18):
        # Broad mushroom rivet cap (6px wide with outline, 4px inner steel dome)
        hline(img, rx + 1, rx + 4, 18, st[0])

        put(img, rx + 0, 19, st[0])
        put(img, rx + 1, 19, st[6])
        put(img, rx + 2, 19, st[6])
        put(img, rx + 3, 19, st[5])
        put(img, rx + 4, 19, st[3])
        put(img, rx + 5, 19, st[0])

        put(img, rx + 0, 20, st[0])
        put(img, rx + 1, 20, st[5])
        put(img, rx + 2, 20, st[4])
        put(img, rx + 3, 20, st[3])
        put(img, rx + 4, 20, st[2])
        put(img, rx + 5, 20, st[0])

        # Cap underside & blunt cylindrical shank (4px wide with outline, flat bottom)
        put(img, rx + 1, 21, st[0])
        put(img, rx + 2, 21, st[4])
        put(img, rx + 3, 21, st[2])
        put(img, rx + 4, 21, st[0])

        for sy in (22, 23, 24):
            put(img, rx + 1, sy, st[0])
            put(img, rx + 2, sy, st[5])
            put(img, rx + 3, sy, st[3])
            put(img, rx + 4, sy, st[0])

    # Upturned projecting copper catch-lip at the front of the chute (y = 25..27)
    put(img, 6, 25, og[0])
    hline(img, 7, 15, 25, og[5])
    hline(img, 16, 24, 25, og[4])
    put(img, 25, 25, og[0])

    put(img, 6, 26, og[0])
    hline(img, 7, 15, 26, og[3])
    hline(img, 16, 24, 26, og[2])
    put(img, 25, 26, og[0])

    hline(img, 7, 24, 27, og[0])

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
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-rail-bender", (48, 32), draw_rail_bender()),
        ("fa-dwarven-rock-splitter", (32, 48), draw_rock_splitter()),
        ("fa-dwarven-rivet-keg", (32, 32), draw_rivet_keg()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()