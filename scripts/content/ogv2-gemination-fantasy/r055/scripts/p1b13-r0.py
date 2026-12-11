import math
import os
import random
import sys
from PIL import Image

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


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in RAMP.values() for c in shades}


def put(px, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        px[x, y] = color


def hline(px, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(px, x, y, color)


def vline(px, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(px, x, y, color)


def rect(px, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            put(px, x, y, color)


def fill_ellipse(px, cx, cy, rx, ry, color):
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(px, x, y, color)


def draw_split_beer_jug():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    fw = RAMP["floorwood"]
    org = RAMP["orange"]
    cr = RAMP["cream"]
    asp = RAMP["asphalt"]

    # Ground contact shadow
    hline(px, 6, 21, 28, asp[1])
    hline(px, 8, 19, 28, asp[0])
    hline(px, 6, 21, 29, asp[1])
    hline(px, 8, 19, 29, asp[0])
    hline(px, 9, 18, 30, asp[1])

    # Thick arched handle rising behind the open rim and looping down to back-right shoulder
    hline(px, 16, 22, 1, fw[0])
    hline(px, 15, 24, 2, fw[0])
    hline(px, 16, 19, 2, fw[5])
    hline(px, 20, 22, 2, fw[4])
    put(px, 23, 2, fw[3])

    hline(px, 14, 26, 3, fw[0])
    hline(px, 15, 18, 3, fw[5])
    hline(px, 19, 22, 3, fw[4])
    hline(px, 23, 25, 3, fw[3])

    # Handle left root behind back rim + inner arch ceiling + right shoulder bend
    hline(px, 14, 27, 4, fw[0])
    hline(px, 15, 17, 4, fw[4])
    hline(px, 24, 24, 4, fw[4])
    put(px, 25, 4, fw[3])
    put(px, 26, 4, fw[2])

    hline(px, 14, 17, 5, fw[3])
    put(px, 13, 5, fw[0])
    put(px, 18, 5, fw[0])

    # Right descending strap of handle (leaves x=22..24 transparent hole)
    for y in range(5, 13):
        x0 = 24 if y in (5, 12) else 25
        put(px, x0, y, fw[0])
        put(px, x0 + 1, y, fw[4])
        put(px, x0 + 2, y, fw[3] if y < 9 else fw[2])
        if x0 == 24:
            put(px, 27, y, fw[2] if y == 5 else fw[1])
            put(px, 28, y, fw[0])
        else:
            put(px, 28, y, fw[0])

    hline(px, 23, 27, 13, fw[0])
    put(px, 24, 13, fw[3])
    put(px, 25, 13, fw[2])
    put(px, 26, 13, fw[1])

    hline(px, 22, 27, 14, fw[0])
    hline(px, 23, 25, 14, fw[3])
    put(px, 26, 14, fw[1])

    hline(px, 22, 26, 15, fw[0])
    hline(px, 22, 24, 15, fw[2])
    put(px, 25, 15, fw[1])

    # Broad bulbous amber pitcher body (y=13..28)
    body_spans = {
        13: (6, 20),
        14: (5, 21),
        15: (4, 22),
        16: (3, 23),
        17: (3, 23),
        18: (3, 23),
        19: (3, 23),
        20: (3, 23),
        21: (3, 23),
        22: (4, 22),
        23: (4, 22),
        24: (5, 21),
        25: (6, 20),
        26: (7, 19),
        27: (6, 20),  # Flared foot ring
        28: (8, 18),  # Curved base bottom
    }

    for y, (x1, x2) in body_spans.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 28:
                put(px, x, y, fw[0])
                continue
            if y == 27:
                # Foot ring highlight and shading
                if x <= 10:
                    put(px, x, y, fw[4])
                elif x <= 15:
                    put(px, x, y, fw[3])
                else:
                    put(px, x, y, fw[1])
                continue
            if y == 26:
                # Cinch shadow above foot
                put(px, x, y, fw[2] if x <= 12 else fw[1])
                continue

            # Spherical top-left lit amber stoneware shading
            nx = (x - 13.0) / 10.0
            ny = (y - 19.0) / 7.0
            light = -0.62 * nx - 0.48 * ny + 0.25 * (1.0 - nx * nx - 0.5 * ny * ny)

            if light > 0.58:
                col = fw[5]
            elif light > 0.32:
                col = fw[4]
            elif light > 0.05:
                col = fw[3]
            elif light > -0.22:
                col = org[2] if y <= 21 else fw[2]
            else:
                col = fw[1]

            # Subtle reflected bounce light inside far-right contour
            if x == x2 - 1 and 17 <= y <= 21:
                col = fw[2]

            put(px, x, y, col)

    # Potter's wheel incised groove band on lower belly
    for x in range(5, 22):
        put(px, x, 23, fw[2] if x <= 11 else fw[1])
    for x in range(6, 21):
        if x <= 11:
            put(px, x, 24, fw[4])
        elif x <= 16:
            put(px, x, 24, fw[3])

    # Specular ceramic highlight arc on upper-left belly
    vline(px, 6, 17, 20, org[4])
    vline(px, 7, 17, 19, org[5])
    put(px, 7, 20, org[4])
    put(px, 5, 18, fw[5])

    # Blend lower handle root onto right shoulder
    put(px, 23, 15, fw[2])
    put(px, 22, 15, fw[2])
    put(px, 23, 16, fw[0])
    put(px, 22, 16, fw[1])

    # Open rim back arc & hollow interior filled with amber beer
    hline(px, 8, 18, 5, cr[0])
    hline(px, 9, 17, 6, cr[5])
    put(px, 7, 6, cr[0])
    put(px, 8, 6, cr[5])
    put(px, 18, 6, cr[4])
    put(px, 19, 6, cr[0])

    for y, (lx, rx) in [(7, (6, 20)), (8, (5, 21)), (9, (5, 21)), (10, (5, 21))]:
        put(px, lx, y, cr[0])
        put(px, rx, y, cr[0])
        put(px, lx + 1, y, cr[6] if y <= 8 else cr[5])
        put(px, rx - 1, y, cr[3] if y <= 8 else cr[2])
        for x in range(lx + 2, rx - 1):
            if y == 7:
                # Inner ceramic back wall (lit on inside-right)
                put(px, x, y, fw[1] if x <= 12 else fw[2])
            elif y == 8:
                put(px, x, y, fw[0] if x <= 10 else org[2])
            else:
                # Warm amber ale surface inside jug with tiny foam flecks
                put(px, x, y, org[3] if 11 <= x <= 16 else org[2])
    put(px, 10, 9, cr[5])
    put(px, 15, 8, cr[4])

    # Cream glaze collar & running drips down the front (drawn with relief shadow)
    drips = [
        # (x, y_start, y_end, shade_mode)
        (4, 11, 16, "left"),
        (5, 10, 17, "left"),
        (6, 11, 15, "mid_hi"),
        (7, 12, 22, "spout_l"),
        (8, 13, 23, "spout_l_core"),
        (9, 12, 22, "spout_l_sh"),
        (10, 11, 16, "mid_sh"),
        (11, 11, 14, "mid_hi"),
        (12, 10, 18, "center_hi"),
        (13, 10, 19, "center_mid"),
        (14, 10, 17, "center_sh"),
        (15, 11, 14, "mid_hi"),
        (16, 11, 16, "mid_hi"),
        (17, 12, 21, "spout_r_hi"),
        (18, 13, 22, "spout_r_core"),
        (19, 12, 21, "spout_r_sh"),
        (20, 11, 15, "right"),
        (21, 10, 16, "right_edge"),
    ]

    # First pass: 1px warm drop shadow beneath glaze drips on the amber clay
    for x, ys, ye, mode in drips:
        if ye + 1 <= 25:
            put(px, x, ye + 1, fw[1] if x >= 14 else fw[2])
        if mode in ("spout_l_sh", "center_sh", "spout_r_sh") and x + 1 <= 21:
            for y in range(ys + 2, ye + 1):
                put(px, x + 1, y, fw[1] if x >= 14 else fw[2])

    # Second pass: opaque thick cream glaze streams
    for x, ys, ye, mode in drips:
        for y in range(ys, ye + 1):
            if x == 4 and y <= 15:
                put(px, x, y, cr[0] if x == 4 and y == 11 else cr[4])
            elif mode == "left":
                put(px, x, y, cr[5] if y < ye else cr[4])
            elif mode in ("spout_l", "center_hi"):
                put(px, x, y, cr[6] if y >= ye - 2 else cr[5])
            elif mode == "spout_l_core":
                put(px, x, y, cr[6] if y in (15, 21, 22) else cr[5])
            elif mode in ("spout_l_sh", "center_sh", "mid_sh"):
                put(px, x, y, cr[3] if y < ye else cr[2])
            elif mode in ("mid_hi", "center_mid", "spout_r_hi"):
                put(px, x, y, cr[5] if y < ye else cr[4])
            elif mode == "spout_r_core":
                put(px, x, y, cr[5] if y == 20 else cr[4])
            elif mode in ("spout_r_sh", "right"):
                put(px, x, y, cr[3] if y < ye - 1 else cr[2])
            elif mode == "right_edge":
                put(px, x, y, cr[2])

    # Restore clean cream outer outline where glaze touches transparent background
    for y in range(10, 15):
        if px[4, y][3] == 255 and (3 < 0 or px[3, y][3] == 0):
            put(px, 4, y, cr[0])
    put(px, 5, 10, cr[0])
    put(px, 21, 10, cr[0])
    put(px, 22, 14, cr[0] if px[22, 14] in cr else px[22, 14])

    # Sculpt TWO distinct pinched pouring lips into the front of the open rim:
    # Left pouring lip (x=6..10, y=9..13) with deep pinched pouring channel (x=7..8)
    put(px, 6, 10, cr[6])
    put(px, 6, 11, cr[6])
    put(px, 6, 12, cr[4])
    put(px, 10, 10, cr[4])
    put(px, 10, 11, cr[3])
    put(px, 7, 9, fw[0])
    put(px, 8, 9, org[2])
    put(px, 9, 9, fw[1])
    put(px, 7, 10, fw[0])
    put(px, 8, 10, fw[1])
    put(px, 9, 10, cr[5])
    put(px, 7, 11, fw[0])
    put(px, 8, 11, fw[0])
    put(px, 9, 11, cr[4])
    # Left lip front spout rim at y=12..13
    put(px, 7, 12, cr[6])
    put(px, 8, 12, cr[6])
    put(px, 9, 12, cr[4])
    put(px, 7, 13, cr[4])
    put(px, 8, 13, cr[5])
    put(px, 9, 13, cr[3])

    # Center inward-tucked pinch divider between the two pouring lips (x=11..15, y=9..11)
    hline(px, 12, 14, 9, cr[6])
    hline(px, 11, 15, 10, cr[4])
    put(px, 13, 10, cr[5])
    # Shadow crease directly beneath the tucked central pinch to separate the twin spouts
    put(px, 11, 11, cr[2])
    hline(px, 12, 14, 11, cr[1])
    put(px, 15, 11, cr[2])

    # Right pouring lip (x=16..20, y=9..13) with deep pinched pouring channel (x=17..18)
    put(px, 16, 10, cr[5])
    put(px, 16, 11, cr[5])
    put(px, 16, 12, cr[4])
    put(px, 20, 10, cr[3])
    put(px, 20, 11, cr[2])
    put(px, 17, 9, fw[0])
    put(px, 18, 9, org[2])
    put(px, 19, 9, fw[1])
    put(px, 17, 10, fw[0])
    put(px, 18, 10, fw[1])
    put(px, 19, 10, cr[4])
    put(px, 17, 11, fw[0])
    put(px, 18, 11, fw[0])
    put(px, 19, 11, cr[3])
    # Right lip front spout rim at y=12..13
    put(px, 17, 12, cr[5])
    put(px, 18, 12, cr[5])
    put(px, 19, 12, cr[3])
    put(px, 17, 13, cr[3])
    put(px, 18, 13, cr[4])
    put(px, 19, 13, cr[2])

    return img


def draw_arm_wrestling_table():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    wd = RAMP["wood"]
    cd = RAMP["cedar"]
    dw = RAMP["darkwood"]
    rd = RAMP["red"]
    st = RAMP["steel"]
    cr = RAMP["cream"]
    asp = RAMP["asphalt"]

    # Soft floor contact shadow under legs and X-brace
    hline(px, 2, 29, 28, asp[1])
    hline(px, 3, 28, 28, asp[0])
    hline(px, 2, 10, 29, asp[0])
    hline(px, 11, 20, 29, asp[1])
    hline(px, 21, 29, 29, asp[0])
    hline(px, 3, 8, 30, asp[1])
    hline(px, 23, 28, 30, asp[1])

    # Back legs tucked in depth behind the front X-braced frame
    for y in range(18, 27):
        put(px, 7, y, dw[0])
        put(px, 8, y, dw[3])
        put(px, 9, y, dw[1])
        put(px, 22, y, dw[1])
        put(px, 23, y, dw[2])
        put(px, 24, y, dw[0])
    hline(px, 7, 9, 27, dw[0])
    hline(px, 22, 24, 27, dw[0])

    # Heavy X-braced oak beams beneath front edge (x=6..25, y=18..27)
    # Back diagonal beam: bottom-left (6, 26.5) -> top-right (25, 18.5)
    for x in range(6, 26):
        yc = 26.6 - (x - 6) * (8.2 / 19.0)
        yt = int(round(yc - 1.5))
        put(px, x, yt, wd[0])
        put(px, x, yt + 1, wd[4] if x < 16 else wd[3])
        put(px, x, yt + 2, wd[2])
        put(px, x, yt + 3, wd[0])

    # Front diagonal beam overlapping back beam: top-left (6, 18.5) -> bottom-right (25, 26.5)
    for x in range(6, 26):
        yc = 18.4 + (x - 6) * (8.2 / 19.0)
        yt = int(round(yc - 1.5))
        put(px, x, yt, wd[0])
        put(px, x, yt + 1, wd[6] if x < 13 else wd[5])
        put(px, x, yt + 2, wd[4] if x < 17 else wd[3])
        put(px, x, yt + 3, wd[0])

    # Heavy iron bolt at center X-crossing
    put(px, 15, 22, st[6])
    put(px, 16, 22, st[3])
    put(px, 15, 23, st[2])
    put(px, 16, 23, st[0])

    # Heavy front vertical oak legs (left x=3..6, right x=25..28, y=18..29)
    for y in range(18, 28):
        # Front-left leg
        put(px, 3, y, wd[0])
        put(px, 4, y, wd[5] if y < 24 else wd[4])
        put(px, 5, y, wd[4] if y < 24 else wd[3])
        put(px, 6, y, wd[1] if y in (18, 19, 25, 26) else wd[0])
        # Front-right leg
        put(px, 25, y, wd[1] if y in (18, 19, 25, 26) else wd[0])
        put(px, 26, y, wd[4] if y < 23 else wd[3])
        put(px, 27, y, wd[2])
        put(px, 28, y, wd[0])

    # Iron leg caps/ferrules at bottom of front posts
    for lx, hi, sh in [(3, st[4], st[2]), (25, st[3], st[1])]:
        put(px, lx, 28, st[0])
        put(px, lx + 1, 28, hi)
        put(px, lx + 2, 28, sh)
        put(px, lx + 3, 28, st[0])
        hline(px, lx, lx + 3, 29, st[0])

    # Square oak tabletop in 3/4 perspective (y=3..14, subtle perspective flare)
    top_spans = {
        3: (4, 27),
        4: (4, 27),
        5: (4, 27),
        6: (3, 28),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (2, 29),
        14: (2, 29),
    }

    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            if y == 3 or x == x1 or x == x2:
                put(px, x, y, wd[0])
                continue
            if y == 4:
                put(px, x, y, cd[5] if x <= 15 else wd[6])
                continue
            if y == 14:
                # Front bevel highlight between top surface and front apron
                if x <= 14:
                    put(px, x, y, cd[5])
                elif x <= 23:
                    put(px, x, y, wd[6])
                else:
                    put(px, x, y, wd[5])
                continue

            # Oak plank shading & wood grain
            base = wd[5] if x <= 18 else wd[4]
            if x == x1 + 1:
                base = wd[6]
            elif x == x2 - 1:
                base = wd[3]

            # Horizontal plank seams
            if y in (7, 11):
                base = wd[3] if x <= 19 else wd[2]
            elif (x + y * 3) % 7 == 0 and 6 <= x <= 25:
                base = wd[6] if x <= 15 else wd[5]

            put(px, x, y, base)

    # Subtle inlaid tavern match center line down middle of oak tabletop
    for y in range(4, 14):
        put(px, 15, y, cr[2] if y not in (7, 11) else wd[3])
        put(px, 16, y, wd[3] if y not in (7, 11) else wd[2])

    # Thick oak front apron (y=15..17, x=2..29)
    for x in range(2, 30):
        if x in (2, 29):
            put(px, x, 15, wd[0])
            put(px, x, 16, wd[0])
        else:
            put(px, x, 15, wd[4] if x <= 17 else wd[3])
            put(px, x, 16, wd[3] if x <= 16 else wd[2])
        put(px, x, 17, wd[0])

    # Iron corner reinforcement brackets on front apron corners
    for bx in (2, 26):
        rect(px, bx, 14, bx + 3, 17, st[0])
        put(px, bx + 1, 15, st[4] if bx == 2 else st[3])
        put(px, bx + 2, 15, st[2])
        put(px, bx + 1, 16, st[2])
        put(px, bx + 2, 16, st[1])
        put(px, bx + 1, 14, st[5] if bx == 2 else st[4])
        put(px, bx + 2, 14, st[3])

    # Helper for drawing a large raised red leather elbow pad (8x6 px)
    def draw_elbow_pad(px0, py0):
        # Cast shadow on oak top to right of pad
        for sy in range(py0 + 2, py0 + 6):
            if py0 + 5 <= 13:
                put(px, px0 + 8, sy, wd[2])
        # Rounded top outline
        hline(px, px0 + 1, px0 + 6, py0, rd[0])
        # Top leather cushion surface
        for dy in (1, 2, 3):
            y = py0 + dy
            put(px, px0, y, rd[0])
            put(px, px0 + 7, y, rd[0])
            for dx in range(1, 7):
                x = px0 + dx
                if dy == 1 and dx <= 4:
                    col = rd[5]
                elif dx == 1 and dy <= 2:
                    col = rd[5]
                elif dx <= 4 and dy <= 2:
                    col = rd[4]
                elif dx == 6:
                    col = rd[2]
                else:
                    col = rd[3]
                put(px, x, y, col)
        # Front leather bevel/thickness
        y_side = py0 + 4
        put(px, px0, y_side, rd[0])
        hline(px, px0 + 1, px0 + 3, y_side, rd[2])
        hline(px, px0 + 4, px0 + 6, y_side, rd[1])
        put(px, px0 + 7, y_side, rd[0])
        # Bottom dark red outline
        hline(px, px0, px0 + 7, py0 + 5, rd[0])

    # Two large red elbow pads on opposite corners (top-left & bottom-right)
    draw_elbow_pad(4, 2)    # Protrudes 1px above back edge y=3 for 3D profile
    draw_elbow_pad(20, 8)   # Front-right corner

    # Helper for drawing a short sturdy steel hand grip beside each pad (4x4 px)
    def draw_short_grip(gx, gy):
        # Cast shadow on oak tabletop
        put(px, gx + 4, gy + 2, wd[2])
        put(px, gx + 4, gy + 3, wd[2])
        # Top T-cap of grip
        put(px, gx, gy, st[0])
        put(px, gx + 1, gy, st[6])
        put(px, gx + 2, gy, st[4])
        put(px, gx + 3, gy, st[0])
        # Grip cylinder upper shaft
        put(px, gx, gy + 1, st[0])
        put(px, gx + 1, gy + 1, st[5])
        put(px, gx + 2, gy + 1, st[3])
        put(px, gx + 3, gy + 1, st[0])
        # Grip cylinder lower shaft / collar
        put(px, gx, gy + 2, st[0])
        put(px, gx + 1, gy + 2, st[3])
        put(px, gx + 2, gy + 2, st[1])
        put(px, gx + 3, gy + 2, st[0])
        # Bolted base ring outline
        hline(px, gx, gx + 3, gy + 3, st[0])

    # Short grip beside each pad along left and right edges (1px clean oak gap from each pad)
    draw_short_grip(5, 9)    # Left side beside top-left elbow pad
    draw_short_grip(23, 3)   # Right side beside bottom-right elbow pad

    return img


def draw_pancake_warmer():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    cp = RAMP["aka"]
    ch = RAMP["cha"]
    cd = RAMP["cedar"]
    fw = RAMP["floorwood"]
    org = RAMP["orange"]
    yl = RAMP["yellow"]
    cr = RAMP["cream"]
    asp = RAMP["asphalt"]

    # Soft ground contact shadow beneath copper feet and low platter
    hline(px, 5, 26, 28, asp[1])
    hline(px, 7, 24, 28, asp[0])
    hline(px, 5, 26, 29, asp[1])
    hline(px, 6, 25, 29, asp[0])
    hline(px, 7, 24, 30, asp[1])

    # Back rim and interior well of low copper platter (y=17..24, x=3..28)
    fill_ellipse(px, 15.5, 21.2, 12.6, 4.0, cp[0])
    fill_ellipse(px, 15.5, 21.2, 11.6, 3.1, cp[4])
    # Shade back/side arcs of platter rim
    for y in range(17, 24):
        for x in range(3, 29):
            if px[x, y] == cp[4]:
                if x <= 10:
                    put(px, x, y, cp[6] if y <= 20 else cp[5])
                elif x >= 21:
                    put(px, x, y, cp[3] if y <= 20 else cp[2])
    # Pooled dark golden syrup inside left and right platter wings
    fill_ellipse(px, 15.5, 21.6, 10.2, 2.3, fw[1])
    fill_ellipse(px, 15.0, 21.6, 9.2, 1.9, fw[2])
    put(px, 6, 21, org[4])
    put(px, 7, 22, fw[3])
    put(px, 24, 21, fw[2])

    # Small side loop handles on copper platter (x=1..3 and x=28..30, y=20..22)
    for hx, hi, sh in [(2, cp[6], cp[4]), (29, cp[4], cp[2])]:
        put(px, hx, 19, cp[0])
        put(px, hx, 20, hi)
        put(px, hx, 21, sh)
        put(px, hx, 22, cp[0])
    put(px, 1, 20, cp[0])
    put(px, 1, 21, cp[0])
    put(px, 30, 20, cp[0])
    put(px, 30, 21, cp[0])

    # Tall stack of 5 thick buckwheat pancakes drawn from bottom disc (k=4) to top disc (k=0)
    random.seed(42)
    pancakes = [
        # (cy_top, cy_bot, rx, ry)
        (18.0, 20.4, 8.6, 3.2),
        (15.3, 17.7, 8.8, 3.2),
        (12.6, 15.0, 8.5, 3.2),
        (9.9, 12.3, 8.7, 3.2),
        (7.3, 9.6, 8.5, 3.4),
    ]

    for idx, (cy_top, cy_bot, rx, ry) in enumerate(pancakes):
        is_top = idx == len(pancakes) - 1
        x_min = int(math.floor(15.5 - rx - 1))
        x_max = int(math.ceil(15.5 + rx + 1))

        # 1. Cylindrical side & bottom toasted crease of this pancake
        for x in range(x_min, x_max + 1):
            dx = (x - 15.5) / rx
            if abs(dx) > 1.0:
                continue
            arc = math.sqrt(max(0.0, 1.0 - dx * dx))
            y_front_top = int(round(cy_top + ry * arc))
            y_front_bot = int(round(cy_bot + ry * arc))
            is_outer_side = abs(dx) > 0.88

            for y in range(int(round(cy_top)), y_front_bot + 1):
                if is_outer_side:
                    put(px, x, y, ch[0])
                elif y == y_front_bot:
                    # Toasted crease line separating stacked pancakes
                    if x <= 11:
                        put(px, x, y, ch[2])
                    elif x <= 19:
                        put(px, x, y, ch[1])
                    else:
                        put(px, x, y, ch[0])
                elif y >= y_front_top:
                    # Fluffy cooked buckwheat golden-beige rim band
                    if x <= 11:
                        col = cd[6] if y == y_front_top + 1 else cd[5]
                    elif x <= 17:
                        col = cd[5] if y == y_front_top + 1 else cd[4]
                    elif x <= 21:
                        col = cd[4] if y == y_front_top + 1 else cd[3]
                    else:
                        col = cd[2]
                    # Occasional buckwheat grain speckle on fluffy edge
                    if (x * 5 + idx * 3 + y) % 11 == 0:
                        col = ch[3] if x <= 17 else ch[2]
                    put(px, x, y, col)

        # 2. Griddled buckwheat brown top plane of this pancake
        for y in range(int(math.floor(cy_top - ry - 1)), int(math.ceil(cy_top + ry + 1)) + 1):
            for x in range(x_min, x_max + 1):
                dx = (x - 15.5) / rx
                dy = (y - cy_top) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    if is_top and y <= int(round(cy_top)) and d2 >= 0.80:
                        # Back outer outline of top pancake
                        put(px, x, y, ch[0])
                    elif d2 >= 0.70:
                        # Pale cooked batter ring around top perimeter
                        if x <= 14:
                            put(px, x, y, cd[6] if dy < 0 else cd[5])
                        elif x <= 20:
                            put(px, x, y, cd[5])
                        else:
                            put(px, x, y, cd[3])
                    else:
                        # Rich toasted buckwheat brown center
                        light = -0.5 * dx - 0.4 * dy
                        if light > 0.18:
                            col = ch[5]
                        elif light > -0.15:
                            col = ch[4]
                        else:
                            col = ch[3]
                        # Buckwheat griddled pores/flecks
                        if is_top and ((x * 7 + y * 13) % 17 == 0):
                            col = ch[2]
                        put(px, x, y, col)

    # Raised front copper platter rim cradling the bottom of the pancake stack
    for x in range(3, 29):
        dx = (x - 15.5) / 12.6
        if abs(dx) > 1.0:
            continue
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_rim = int(round(20.8 + 3.4 * arc))
        if y_rim < 22 and 7 <= x <= 24:
            continue

        if x in (3, 28):
            put(px, x, y_rim, cp[0])
            put(px, x, y_rim + 1, cp[0])
            continue

        # Rolled metallic top lip of low copper platter
        if 6 <= x <= 12:
            lip = cp[7] if 7 <= x <= 10 else cp[6]
            mid = cp[5]
        elif x <= 18:
            lip = cp[5]
            mid = cp[4]
        elif x <= 23:
            lip = cp[4]
            mid = cp[2]
        else:
            lip = cp[3]
            mid = cp[1]

        put(px, x, y_rim, lip)
        put(px, x, y_rim + 1, mid)
        put(px, x, y_rim + 2, cp[0])

    # Three short splayed copper feet under the platter (left, center-front, right)
    # Left foot (x=6..9, y=26..29)
    hline(px, 6, 9, 29, cp[0])
    put(px, 5, 28, cp[0])
    put(px, 6, 28, cp[6])
    put(px, 7, 28, cp[5])
    put(px, 8, 28, cp[3])
    put(px, 9, 28, cp[0])
    put(px, 6, 27, cp[0])
    put(px, 7, 27, cp[5])
    put(px, 8, 27, cp[3])
    put(px, 9, 27, cp[0])

    # Center low foot (x=14..17, y=27..29)
    hline(px, 14, 17, 29, cp[0])
    put(px, 14, 28, cp[0])
    put(px, 15, 28, cp[5])
    put(px, 16, 28, cp[3])
    put(px, 17, 28, cp[0])
    put(px, 14, 27, cp[0])
    put(px, 15, 27, cp[4])
    put(px, 16, 27, cp[2])
    put(px, 17, 27, cp[0])

    # Right foot (x=22..25, y=26..29)
    hline(px, 22, 25, 29, cp[0])
    put(px, 22, 28, cp[0])
    put(px, 23, 28, cp[4])
    put(px, 24, 28, cp[2])
    put(px, 25, 28, cp[1])
    put(px, 26, 28, cp[0])
    put(px, 22, 27, cp[0])
    put(px, 23, 27, cp[3])
    put(px, 24, 27, cp[1])
    put(px, 25, 27, cp[0])

    # Broad glossy ribbon of maple syrup pouring from under butter down the near edge
    syrup_rows = {
        7: (12, 18),
        8: (11, 18),
        9: (11, 18),
        10: (10, 18),
        11: (10, 18),
        12: (10, 18),
        13: (10, 19),
        14: (10, 18),
        15: (10, 18),
        16: (12, 19),
        17: (12, 18),
        18: (12, 18),
        19: (11, 19),
        20: (12, 18),
        21: (12, 18),
        22: (12, 19),
        23: (12, 18),
        24: (13, 17),
    }

    for y, (sx1, sx2) in syrup_rows.items():
        for x in range(sx1, sx2 + 1):
            # Left branch small secondary drip ends cleanly at y=15
            if x == 10 and y == 15:
                put(px, x, y, fw[0])
                continue
            if x == 11 and y in (14, 15):
                put(px, x, y, fw[1])
                continue

            if x == sx1 or x == sx2 or y == 24:
                put(px, x, y, fw[0] if (x == sx2 or y == 24) else fw[1])
            elif x <= sx1 + 2:
                put(px, x, y, org[3] if y % 3 == 1 else fw[3])
            elif x >= sx2 - 1:
                put(px, x, y, fw[1])
            else:
                put(px, x, y, fw[2])

    # Wet specular syrup highlights stepping down each pancake ridge
    for hy in (10, 13, 16, 19, 22):
        put(px, 13, hy, cr[6] if hy <= 16 else org[5])
        put(px, 14, hy, org[5])
    put(px, 11, 11, org[5])
    put(px, 14, 23, org[4])

    # Melted butter halo around square butter pat on top pancake
    hline(px, 12, 19, 6, yl[3])
    hline(px, 12, 18, 7, yl[4])
    put(px, 12, 5, yl[3])
    put(px, 19, 5, yl[2])

    # Square pat of butter on top (x=13..18, y=3..7)
    hline(px, 13, 18, 3, yl[1])
    # Top creamy yellow face
    put(px, 13, 4, yl[1])
    hline(px, 14, 16, 4, yl[5])
    put(px, 17, 4, yl[4])
    put(px, 18, 4, yl[1])

    put(px, 13, 5, yl[1])
    hline(px, 14, 15, 5, yl[5])
    hline(px, 16, 17, 5, yl[4])
    put(px, 18, 5, yl[1])

    # Front thickness of butter pat
    put(px, 13, 6, yl[1])
    hline(px, 14, 15, 6, yl[3])
    hline(px, 16, 17, 6, yl[2])
    put(px, 18, 6, yl[1])

    # Bottom edge of butter pat melting onto syrup
    hline(px, 13, 18, 7, yl[1])
    put(px, 14, 7, yl[4])
    put(px, 15, 7, yl[3])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-tavern-split-beer-jug": draw_split_beer_jug(),
        "fa-tavern-arm-wrestling-table": draw_arm_wrestling_table(),
        "fa-tavern-pancake-warmer": draw_pancake_warmer(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()