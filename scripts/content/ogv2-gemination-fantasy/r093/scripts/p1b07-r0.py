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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def C(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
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


def fill_rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def draw_aspen_pendulum():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under splayed roots
    hline(img, 8, 23, 42, C("asphalt", 0))
    hline(img, 5, 26, 43, C("asphalt", 1))
    hline(img, 7, 24, 43, C("asphalt", 0))
    hline(img, 3, 28, 44, C("asphalt", 1))
    hline(img, 6, 25, 44, C("asphalt", 0))
    hline(img, 4, 27, 45, C("asphalt", 1))
    hline(img, 7, 24, 45, C("asphalt", 0))
    hline(img, 8, 23, 46, C("asphalt", 1))

    # 2. Back splayed roots (left and right)
    # Back-left root
    hline(img, 5, 9, 39, C("cream", 0))
    hline(img, 3, 9, 40, C("cream", 0))
    hline(img, 4, 8, 40, C("cream", 5))
    hline(img, 2, 8, 41, C("cream", 0))
    hline(img, 3, 7, 41, C("cream", 4))
    put(img, 3, 41, C("cream", 5))
    hline(img, 3, 7, 42, C("cream", 0))

    # Back-right root
    hline(img, 22, 26, 39, C("cream", 0))
    hline(img, 22, 28, 40, C("cream", 0))
    hline(img, 23, 27, 40, C("cream", 3))
    hline(img, 23, 29, 41, C("cream", 0))
    hline(img, 24, 28, 41, C("cream", 2))
    hline(img, 24, 28, 42, C("cream", 0))

    # 3. Lower trunk fork saddle (3/4 upward-facing inner cradle + front rootstock)
    hline(img, 10, 21, 36, C("cream", 0))
    hline(img, 9, 22, 37, C("cream", 0))
    hline(img, 10, 15, 37, C("cream", 5))
    hline(img, 16, 21, 37, C("cream", 4))
    hline(img, 9, 22, 38, C("cream", 0))
    hline(img, 10, 14, 38, C("cream", 6))
    hline(img, 15, 18, 38, C("cream", 4))
    hline(img, 19, 21, 38, C("cream", 3))

    for y in range(39, 42):
        hline(img, 9, 22, y, C("cream", 0))
        hline(img, 10, 13, y, C("cream", 5))
        hline(img, 14, 17, y, C("cream", 4))
        hline(img, 18, 20, y, C("cream", 2))
        put(img, 21, y, C("cream", 1))

    # Front-left splayed root
    front_left = [
        (40, 8, 12),
        (41, 7, 11),
        (42, 6, 10),
        (43, 5, 9),
        (44, 5, 8),
    ]
    for y, x1, x2 in front_left:
        hline(img, x1 - 1, x2 + 1, y, C("cream", 0))
        hline(img, x1, x1 + 1, y, C("cream", 6))
        if x1 + 2 <= x2:
            hline(img, x1 + 2, x2, y, C("cream", 4))
            put(img, x2, y, C("cream", 2))
    hline(img, 5, 8, 45, C("cream", 0))

    # Center-front root toe
    for y, (x1, x2) in [(41, (14, 17)), (42, (14, 17)), (43, (14, 16))]:
        hline(img, x1 - 1, x2 + 1, y, C("cream", 0))
        put(img, x1, y, C("cream", 5))
        hline(img, x1 + 1, x2, y, C("cream", 3))
    hline(img, 14, 16, 44, C("cream", 0))

    # Front-right splayed root
    front_right = [
        (40, 19, 23),
        (41, 20, 24),
        (42, 21, 25),
        (43, 22, 26),
        (44, 23, 26),
    ]
    for y, x1, x2 in front_right:
        hline(img, x1 - 1, x2 + 1, y, C("cream", 0))
        hline(img, x1, x1 + 1, y, C("cream", 4))
        if x1 + 2 <= x2:
            hline(img, x1 + 2, x2, y, C("cream", 2))
            put(img, x2, y, C("cream", 1))
    hline(img, 23, 26, 45, C("cream", 0))

    # 4. Open fork limbs in the cream aspen trunk (y 23..37)
    for y in range(23, 38):
        if y <= 25:
            lx = 7
            rx = 20
        elif y <= 34:
            lx = 6
            rx = 21
        else:
            lx = 7
            rx = 20

        # Left limb (5px wide: outline, sunlit outer, bright mid, 3/4 inner bevel, inner outline)
        put(img, lx, y, C("cream", 0))
        put(img, lx + 1, y, C("cream", 6))
        put(img, lx + 2, y, C("cream", 5))
        put(img, lx + 3, y, C("cream", 3))
        put(img, lx + 4, y, C("cream", 0))

        # Right limb (5px wide: inner outline, top-left lit inner edge, mid, shaded right, outer outline)
        put(img, rx, y, C("cream", 0))
        put(img, rx + 1, y, C("cream", 4))
        put(img, rx + 2, y, C("cream", 3))
        put(img, rx + 3, y, C("cream", 1))
        put(img, rx + 4, y, C("cream", 0))

    # Smooth transition of fork inner arch at y=36..37
    hline(img, 10, 11, 37, C("cream", 5))
    hline(img, 20, 21, 37, C("cream", 3))

    # 5. Upper narrow cream clock trunk & 3/4 arched top plane (y 2..24)
    # Front face of upper clock housing (y 11..23, x 8..23)
    for y in range(11, 24):
        put(img, 8, y, C("cream", 0))
        put(img, 9, y, C("cream", 5))
        put(img, 10, y, C("cream", 6))
        hline(img, 11, 14, y, C("cream", 5))
        hline(img, 15, 18, y, C("cream", 4))
        hline(img, 19, 20, y, C("cream", 3))
        put(img, 21, y, C("cream", 2))
        put(img, 22, y, C("cream", 1))
        put(img, 23, y, C("cream", 0))

    # Fork upper crotch outline under dial housing
    hline(img, 11, 20, 24, C("cream", 0))
    hline(img, 10, 21, 23, C("cream", 2))
    put(img, 8, 23, C("cream", 0))
    put(img, 23, 23, C("cream", 0))

    # 3/4 Top plane: sculpted domed aspen crown hood (y 2..12, ~25% of sprite height)
    top_bounds = {
        2: (12, 19),
        3: (10, 21),
        4: (8, 23),
        5: (7, 24),
        6: (7, 24),
        7: (7, 24),
        8: (7, 24),
        9: (7, 24),
        10: (7, 24),
        11: (7, 24),
    }
    for y, (x1, x2) in top_bounds.items():
        put(img, x1, y, C("cream", 0))
        put(img, x2, y, C("cream", 0))
        for x in range(x1 + 1, x2):
            if y == 2 or (y == 3 and (x <= 11 or x >= 20)) or (y == 4 and (x <= 9 or x >= 22)):
                put(img, x, y, C("cream", 0))
            else:
                # Top-left lit curved wood roof plane
                score = (x - 10) + (y - 3) * 0.8
                if score < 5:
                    put(img, x, y, C("cream", 6))
                elif score < 9:
                    put(img, x, y, C("cream", 5))
                elif score < 13:
                    put(img, x, y, C("cream", 4))
                else:
                    put(img, x, y, C("cream", 3))

    # Subtle wood-ring grain arc on the 3/4 top hood surface
    hline(img, 12, 18, 5, C("cream", 4))
    put(img, 10, 6, C("cream", 5))
    put(img, 11, 6, C("cream", 4))
    put(img, 19, 6, C("cream", 3))
    put(img, 20, 6, C("cream", 3))
    hline(img, 12, 19, 8, C("cream", 4))

    # Small golden leaf-bud finial on center of top plane
    put(img, 15, 3, C("yellow", 0))
    put(img, 16, 3, C("yellow", 0))
    put(img, 14, 4, C("yellow", 0))
    put(img, 15, 4, C("yellow", 5))
    put(img, 16, 4, C("yellow", 3))
    put(img, 17, 4, C("yellow", 0))
    put(img, 15, 5, C("yellow", 4))
    put(img, 16, 5, C("yellow", 1))
    hline(img, 15, 16, 6, C("yellow", 0))

    # Front brow edge of 3/4 top canopy + overhang shadow onto trunk
    for x in range(8, 24):
        dx = abs(x - 15.5)
        brow_y = 10 if dx < 4.5 else (11 if dx < 6.5 else 12)
        put(img, x, brow_y - 1, C("cream", 6) if x < 16 else C("cream", 4))
        put(img, x, brow_y, C("cream", 0))
        if 9 <= x <= 22 and brow_y + 1 <= 13:
            put(img, x, brow_y + 1, C("cream", 2) if x < 16 else C("cream", 1))
    put(img, 7, 11, C("cream", 0))
    put(img, 24, 11, C("cream", 0))

    # Characteristic dark aspen bark eye/lenticel markings
    put(img, 9, 15, C("cream", 2))
    put(img, 21, 14, C("cream", 1))
    put(img, 22, 14, C("cream", 0))
    put(img, 7, 28, C("cream", 2))
    put(img, 8, 28, C("cream", 1))
    put(img, 8, 33, C("cream", 2))
    put(img, 22, 27, C("cream", 1))
    put(img, 23, 27, C("cream", 0))
    put(img, 23, 32, C("cream", 0))
    put(img, 11, 39, C("cream", 2))
    put(img, 12, 39, C("cream", 1))
    put(img, 19, 40, C("cream", 1))

    # 6. Round unmarked dial (cx=15.5, cy=17.5, radius ~5.3)
    cx, cy = 15.5, 17.5
    for y in range(12, 24):
        for x in range(10, 22):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if 4.15 < d <= 5.45:
                if d > 4.85:
                    put(img, x, y, C("yellow", 0))
                else:
                    if dx + dy < -1.5:
                        put(img, x, y, C("yellow", 5))
                    elif dx + dy < 1.0:
                        put(img, x, y, C("yellow", 4))
                    elif dx + dy < 3.5:
                        put(img, x, y, C("yellow", 3))
                    else:
                        put(img, x, y, C("yellow", 1))
            elif d <= 4.15:
                # Smooth unmarked pearl-white dial face (no numerals or tick marks)
                if d > 3.2 and (dx + dy) < -1.2:
                    put(img, x, y, C("white", 2))
                elif dx + dy < 1.5:
                    put(img, x, y, C("white", 6))
                else:
                    put(img, x, y, C("white", 5))

    # Delicate center pin & two minimal hands on the unmarked dial
    put(img, 15, 18, C("yellow", 0))
    put(img, 14, 17, C("yellow", 1))
    put(img, 16, 17, C("yellow", 1))
    put(img, 17, 16, C("yellow", 1))

    # 7. Large golden leaf pendulum framed inside the open fork (y 24..35, x 12..19)
    # Suspension rod
    put(img, 15, 24, C("yellow", 4))
    put(img, 16, 24, C("yellow", 0))
    put(img, 15, 25, C("yellow", 4))
    put(img, 16, 25, C("yellow", 0))

    # Golden aspen leaf blade (8px wide x 10px tall, surrounded by transparent air inside fork)
    leaf_rows = {
        26: [14, 17, [("0", 14), ("5", 15), ("3", 16), ("0", 17)]],
        27: [13, 18, [("0", 13), ("5", 14), ("4", 15), ("2", 16), ("3", 17), ("0", 18)]],
        28: [12, 19, [("0", 12), ("5", 13), ("5", 14), ("3", 15), ("4", 16), ("3", 17), ("1", 18), ("0", 19)]],
        29: [12, 19, [("0", 12), ("5", 13), ("4", 14), ("2", 15), ("4", 16), ("3", 17), ("1", 18), ("0", 19)]],
        30: [12, 19, [("0", 12), ("4", 13), ("4", 14), ("2", 15), ("3", 16), ("2", 17), ("1", 18), ("0", 19)]],
        31: [12, 19, [("0", 12), ("4", 13), ("3", 14), ("2", 15), ("3", 16), ("2", 17), ("1", 18), ("0", 19)]],
        32: [13, 18, [("0", 13), ("4", 14), ("2", 15), ("3", 16), ("1", 17), ("0", 18)]],
        33: [14, 17, [("0", 14), ("4", 15), ("2", 16), ("0", 17)]],
        34: [15, 16, [("3", 15), ("0", 16)]],
        35: [15, 15, [("0", 15)]],
    }
    for y, (_, _, cols) in leaf_rows.items():
        for shade_str, x in cols:
            put(img, x, y, C("yellow", int(shade_str)))

    return img


def draw_iris_cradle_lyre():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the broad cradle base
    hline(img, 7, 24, 43, C("asphalt", 0))
    hline(img, 4, 27, 44, C("asphalt", 1))
    hline(img, 6, 25, 44, C("asphalt", 0))
    hline(img, 4, 27, 45, C("asphalt", 1))
    hline(img, 7, 24, 45, C("asphalt", 0))
    hline(img, 8, 23, 46, C("asphalt", 1))

    # 2. Broad wooden soundbox (3/4 top soundboard deck y 27..35 + curved cradle front y 36..44)
    # Carved wooden cradle feet (y 42..44)
    for y in (43, 44):
        hline(img, 6, 10, y, C("wood", 0))
        hline(img, 21, 25, y, C("wood", 0))
    hline(img, 7, 9, 43, C("wood", 4))
    put(img, 7, 43, C("wood", 5))
    hline(img, 22, 24, 43, C("wood", 2))
    put(img, 24, 43, C("wood", 1))

    # Curved boat/cradle front face (y 35..43)
    front_spans = {
        35: (3, 28),
        36: (3, 28),
        37: (3, 28),
        38: (3, 28),
        39: (4, 27),
        40: (4, 27),
        41: (5, 26),
        42: (7, 24),
        43: (10, 21),
    }
    for y, (x1, x2) in front_spans.items():
        put(img, x1, y, C("wood", 0))
        put(img, x2, y, C("wood", 0))
        if y == 43:
            hline(img, x1, x2, y, C("wood", 0))
            continue
        for x in range(x1 + 1, x2):
            if y == 42 and (x <= 9 or x >= 22):
                put(img, x, y, C("wood", 0))
                continue
            # Top-left lit curved wooden hull shading
            t = (x - 3) / 25.0 + (y - 35) * 0.05
            if t < 0.22:
                col = C("wood", 6)
            elif t < 0.44:
                col = C("wood", 5)
            elif t < 0.65:
                col = C("wood", 4)
            elif t < 0.84:
                col = C("wood", 3)
            else:
                col = C("wood", 2)
            if y >= 41 and col != C("wood", 2):
                col = C("wood", 2) if x > 16 else C("wood", 3)
            put(img, x, y, col)

    # Carved elven soundbox front trim & grain detail
    hline(img, 6, 25, 38, C("wood", 2))
    hline(img, 7, 17, 39, C("cedar", 5))
    hline(img, 18, 24, 39, C("wood", 4))
    put(img, 15, 38, C("cedar", 6))
    put(img, 16, 38, C("cedar", 5))
    put(img, 15, 40, C("wood", 1))
    put(img, 16, 40, C("wood", 1))

    # 3/4 Top plane: broad wooden soundboard deck (y 27..35, 9px deep)
    deck_spans = {
        27: (7, 24),
        28: (5, 26),
        29: (4, 27),
        30: (4, 27),
        31: (4, 27),
        32: (4, 27),
        33: (4, 27),
        34: (3, 28),
        35: (3, 28),
    }
    for y, (x1, x2) in deck_spans.items():
        put(img, x1, y, C("wood", 0))
        put(img, x2, y, C("wood", 0))
        if y == 27:
            hline(img, x1, x2, y, C("wood", 0))
            continue
        if y == 35:
            # Crisp sunlit front bevel rim separating top plane from front face
            hline(img, 4, 15, 35, C("cedar", 6))
            hline(img, 16, 22, 35, C("cedar", 5))
            hline(img, 23, 27, 35, C("cedar", 3))
            continue
        for x in range(x1 + 1, x2):
            if y == 28 and (x <= 6 or x >= 25):
                put(img, x, y, C("wood", 0))
            else:
                score = (x - 4) + (y - 28) * 0.7
                if score < 9:
                    put(img, x, y, C("cedar", 5))
                elif score < 17:
                    put(img, x, y, C("cedar", 4))
                else:
                    put(img, x, y, C("cedar", 3))

    # Recessed soundhole on the 3/4 top soundboard (y 28..31, x 11..20)
    hline(img, 12, 19, 28, C("wood", 0))
    hline(img, 11, 20, 29, C("wood", 0))
    hline(img, 12, 19, 29, C("darkwood", 0))
    hline(img, 11, 20, 30, C("wood", 0))
    hline(img, 12, 19, 30, C("darkwood", 1))
    hline(img, 13, 18, 30, C("cedar", 2))
    hline(img, 12, 19, 31, C("wood", 1))

    # Raised wooden bridge on top soundboard (y 32..33, x 10..21)
    hline(img, 10, 21, 32, C("wood", 0))
    hline(img, 11, 17, 32, C("cedar", 6))
    hline(img, 18, 20, 32, C("cedar", 4))
    hline(img, 10, 21, 33, C("wood", 1))

    # 3. Straight silver crossbar across the upper arms (y 5..10, x 3..28)
    # 3/4 top plane (y 6..7) + shaded front face (y 8..9) + silver end finials
    hline(img, 5, 26, 5, C("steel", 0))
    hline(img, 3, 28, 6, C("steel", 0))
    hline(img, 4, 17, 6, C("coolwhite", 5))
    hline(img, 18, 27, 6, C("steel", 6))

    hline(img, 2, 29, 7, C("steel", 0))
    put(img, 3, 7, C("coolwhite", 5))
    hline(img, 4, 16, 7, C("steel", 6))
    hline(img, 17, 27, 7, C("steel", 5))
    put(img, 28, 7, C("steel", 3))

    hline(img, 2, 29, 8, C("steel", 0))
    put(img, 3, 8, C("steel", 5))
    hline(img, 4, 16, 8, C("steel", 4))
    hline(img, 17, 27, 8, C("steel", 3))
    put(img, 28, 8, C("steel", 2))

    hline(img, 3, 28, 9, C("steel", 0))
    hline(img, 4, 16, 9, C("steel", 2))
    hline(img, 17, 27, 9, C("steel", 1))
    hline(img, 5, 26, 10, C("steel", 0))

    # 4. Two pointed violet iris leaves curving up from soundbox to support the crossbar
    # Secondary outer basal iris bracts (y 22..30)
    left_bract = {
        22: (1, 2),
        23: (1, 3),
        24: (1, 4),
        25: (2, 4),
        26: (2, 5),
        27: (3, 5),
        28: (3, 6),
        29: (4, 6),
    }
    for y, (bx1, bx2) in left_bract.items():
        for x in range(bx1, bx2 + 1):
            if x == bx1 or y == 22 or (y == 23 and x == bx2):
                put(img, x, y, C("ink", 0))
            elif x == bx1 + 1:
                put(img, x, y, C("navy", 4))
            else:
                put(img, x, y, C("rooftile", 1))
        # Right mirror basal bract
        rx1, rx2 = 31 - bx2, 31 - bx1
        for x in range(rx1, rx2 + 1):
            if x == rx2 or y == 22 or (y == 23 and x == rx1):
                put(img, x, y, C("ink", 0))
            elif x == rx1:
                put(img, x, y, C("navy", 3))
            else:
                put(img, x, y, C("ink", 1))

    # Main sweeping pointed violet iris leaves (y 2..31)
    # Left leaf spans (x1, x2); Right leaf mirrors at (31 - x2, 31 - x1)
    leaf_spans = {
        2: (7, 7),
        3: (6, 8),
        4: (5, 8),
        5: (5, 9),
        10: (3, 8),
        11: (3, 8),
        12: (2, 8),
        13: (2, 8),
        14: (2, 8),
        15: (2, 8),
        16: (2, 8),
        17: (2, 8),
        18: (2, 8),
        19: (2, 8),
        20: (2, 8),
        21: (3, 8),
        22: (3, 8),
        23: (3, 8),
        24: (4, 8),
        25: (4, 9),
        26: (4, 9),
        27: (5, 9),
        28: (5, 9),
        29: (5, 9),
        30: (6, 9),
    }

    for y, (lx1, lx2) in leaf_spans.items():
        w = lx2 - lx1 + 1
        # Draw left violet leaf blade with folded 3/4 bevel volume
        for i, x in enumerate(range(lx1, lx2 + 1)):
            if w == 1 or i == 0 or i == w - 1 or (y == 3 and i == w - 1) or (y == 30):
                put(img, x, y, C("ink", 0))
            else:
                if i == 1:
                    put(img, x, y, C("navy", 5))
                elif i == 2:
                    put(img, x, y, C("navy", 4))
                elif i == 3:
                    put(img, x, y, C("navy", 3))
                elif i == 4:
                    put(img, x, y, C("rooftile", 1))
                else:
                    put(img, x, y, C("ink", 1))

        # Draw right violet leaf blade (inner-left plane lit from top-left, outer-right shaded)
        rx1, rx2 = 31 - lx2, 31 - lx1
        for i, x in enumerate(range(rx1, rx2 + 1)):
            if w == 1 or i == 0 or i == w - 1 or (y == 3 and i == 0) or (y == 30):
                put(img, x, y, C("ink", 0))
            else:
                if i == 1:
                    put(img, x, y, C("navy", 5) if y < 18 else C("navy", 4))
                elif i == 2:
                    put(img, x, y, C("navy", 4))
                elif i == 3:
                    put(img, x, y, C("navy", 3))
                elif i == 4:
                    put(img, x, y, C("rooftile", 1))
                else:
                    put(img, x, y, C("ink", 1))

    # Leaf cradle clasps wrapping around & supporting the silver crossbar at y 6..9
    for y in range(6, 10):
        # Left leaf outer cradle sheath (x 4..5) wrapping the crossbar
        put(img, 4, y, C("ink", 0))
        put(img, 5, y, C("navy", 5) if y <= 7 else C("navy", 4))
        put(img, 6, y, C("navy", 3) if y <= 8 else C("rooftile", 1))
        put(img, 7, y, C("ink", 0))
        # Right leaf outer cradle sheath (x 24..27) wrapping the crossbar
        put(img, 24, y, C("ink", 0))
        put(img, 25, y, C("navy", 4) if y <= 7 else C("navy", 3))
        put(img, 26, y, C("rooftile", 1) if y <= 8 else C("ink", 1))
        put(img, 27, y, C("ink", 0))

    # 5. Three thick strings visible in the open center (each 2px thick, 2px clear gaps)
    # Open center spans x 9..22, y 11..26; strings at x=(11,12), (15,16), (19,20)
    string_xs = [11, 15, 19]
    for sx in string_xs:
        # Silver/gold tuning pegs & crossbar wraps (y 4..10)
        put(img, sx, 4, C("steel", 0))
        put(img, sx + 1, 4, C("steel", 0))
        put(img, sx, 5, C("coolwhite", 5))
        put(img, sx + 1, 5, C("steel", 2))
        for y in range(6, 10):
            put(img, sx, y, C("yellow", 5) if y <= 7 else C("yellow", 4))
            put(img, sx + 1, y, C("yellow", 1))
        put(img, sx, 10, C("yellow", 3))
        put(img, sx + 1, 10, C("yellow", 0))

        # Thick taut braided strings spanning open center (y 11..26) down to bridge (y 31)
        for y in range(11, 32):
            lit = C("yellow", 5) if (y % 2 == 1) else C("yellow", 4)
            put(img, sx, y, lit)
            put(img, sx + 1, y, C("yellow", 0))

        # String anchor saddle points on the bridge (y 32)
        put(img, sx, 32, C("yellow", 5))
        put(img, sx + 1, 32, C("yellow", 2))

    return img


def draw_birch_scroll_satchel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under flattened base
    hline(img, 4, 27, 28, C("asphalt", 0))
    hline(img, 3, 28, 29, C("asphalt", 1))
    hline(img, 5, 26, 29, C("asphalt", 0))
    hline(img, 6, 25, 30, C("asphalt", 1))
    hline(img, 9, 22, 30, C("asphalt", 0))

    # 2. Open scalloped white birch-bark flap standing behind the scrolls (y 1..10, x 5..26)
    # 3 distinct rounded scallops: left (x 5..11), center peak (x 12..19), right (x 20..26)
    flap_top = {}
    for x in range(5, 27):
        if x in (5, 11, 12, 19, 20, 26):
            flap_top[x] = 3
        elif x in (14, 15, 16, 17):
            flap_top[x] = 1
        else:
            flap_top[x] = 2

    for x, ty in flap_top.items():
        put(img, x, ty, C("white", 0))
        for y in range(ty + 1, 11):
            if x == 5 or x == 26:
                put(img, x, y, C("white", 0))
            elif y == ty + 1:
                # Crisp sunlit scalloped birch rim
                put(img, x, y, C("white", 6) if x < 20 else C("white", 5))
            else:
                # Underside of open birch flap
                if x < 13:
                    put(img, x, y, C("white", 5))
                elif x < 21:
                    put(img, x, y, C("white", 4))
                else:
                    put(img, x, y, C("white", 3))

    # Deepen the two scallop cusps so the scalloped silhouette reads clearly at 1x
    for cx in (11, 12, 19, 20):
        put(img, cx, 4, C("white", 0) if cx in (11, 19) else C("white", 2))
    # Birch lenticel marks on the open inner flap
    hline(img, 7, 9, 5, C("white", 2))
    hline(img, 15, 17, 4, C("white", 2))
    hline(img, 22, 24, 5, C("white", 1))

    # 3. Open satchel top mouth cavity & 3/4 left birch side gusset
    fill_rect(img, 5, 9, 26, 16, C("darkwood", 0))
    fill_rect(img, 6, 10, 25, 15, C("darkwood", 1))

    # Left 3/4 side gusset showing satchel thickness/volume (x 3..6, y 9..27)
    put(img, 4, 9, C("white", 0))
    put(img, 5, 9, C("white", 0))
    for y in range(10, 28):
        put(img, 3, y, C("white", 0))
        put(img, 4, y, C("white", 6))
        put(img, 5, y, C("white", 5))
        put(img, 6, y, C("white", 3))
    put(img, 4, 27, C("white", 0))

    # Right outer side rim above front pocket (x 26..28, y 9..16)
    put(img, 26, 9, C("white", 0))
    put(img, 27, 10, C("white", 0))
    for y in range(11, 17):
        put(img, 27, y, C("white", 3))
        put(img, 28, y, C("white", 0))

    # 4. Two thick green scroll rolls nestled in front of the scalloped flap (y 6..15)
    # Left thick green scroll roll (x 6..15, y 6..15 — 10px wide!)
    # 3/4 oval coiled spiral top face (y 6..10)
    hline(img, 8, 13, 6, C("green", 0))
    left_coil = {
        7: [(7, 0), (8, 5), (9, 5), (10, 4), (11, 4), (12, 3), (13, 2), (14, 0)],
        8: [(6, 0), (7, 5), (8, 1), (9, 0), (10, 5), (11, 4), (12, 0), (13, 4), (14, 2), (15, 0)],
        9: [(6, 0), (7, 5), (8, 4), (9, 3), (10, 0), (11, 1), (12, 4), (13, 3), (14, 2), (15, 0)],
        10: [(6, 0), (7, 2), (8, 5), (9, 5), (10, 4), (11, 4), (12, 3), (13, 2), (14, 1), (15, 0)],
    }
    for y, row in left_coil.items():
        for x, s in row:
            put(img, x, y, C("green", s))

    # Left thick scroll cylindrical body (y 11..15)
    for y in range(11, 16):
        put(img, 6, y, C("green", 0))
        put(img, 7, y, C("green", 4))
        put(img, 8, y, C("green", 5))
        put(img, 9, y, C("green", 4))
        put(img, 10, y, C("green", 3))
        put(img, 11, y, C("green", 1))  # Rolled outer leaf-parchment edge seam
        put(img, 12, y, C("green", 3))
        put(img, 13, y, C("green", 2))
        put(img, 14, y, C("green", 1))
        put(img, 15, y, C("green", 0))
    # Golden scroll tie cord peeking on left scroll
    for x, s in [(7, 4), (8, 5), (9, 4), (10, 3), (11, 2), (12, 3), (13, 2), (14, 1)]:
        put(img, x, 13, C("yellow", s))

    # Right thick green scroll roll (x 16..25, y 7..15 — 10px wide, offset 1px lower)
    hline(img, 18, 23, 7, C("green", 0))
    right_coil = {
        8: [(17, 0), (18, 5), (19, 4), (20, 4), (21, 3), (22, 3), (23, 2), (24, 0)],
        9: [(16, 0), (17, 4), (18, 1), (19, 0), (20, 5), (21, 3), (22, 0), (23, 3), (24, 1), (25, 0)],
        10: [(16, 0), (17, 4), (18, 4), (19, 3), (20, 0), (21, 1), (22, 3), (23, 2), (24, 1), (25, 0)],
        11: [(16, 0), (17, 2), (18, 4), (19, 4), (20, 3), (21, 3), (22, 2), (23, 2), (24, 1), (25, 0)],
    }
    for y, row in right_coil.items():
        for x, s in row:
            put(img, x, y, C("green", s))

    # Right thick scroll cylindrical body (y 12..15)
    for y in range(12, 16):
        put(img, 16, y, C("green", 0))
        put(img, 17, y, C("green", 3))
        put(img, 18, y, C("green", 4))
        put(img, 19, y, C("green", 4))
        put(img, 20, y, C("green", 3))
        put(img, 21, y, C("green", 1))  # Rolled outer edge seam
        put(img, 22, y, C("green", 2))
        put(img, 23, y, C("green", 2))
        put(img, 24, y, C("green", 1))
        put(img, 25, y, C("green", 0))
    # Golden scroll tie cord peeking on right scroll
    for x, s in [(17, 3), (18, 4), (19, 4), (20, 3), (21, 1), (22, 2), (23, 1), (24, 0)]:
        put(img, x, 14, C("yellow", s))

    # 5. Broad white birch-bark satchel front body & flattened base (y 15..28, x 4..28)
    # Front upper rim overlapping the scroll bases
    hline(img, 6, 27, 15, C("white", 0))
    hline(img, 6, 17, 16, C("white", 6))
    hline(img, 18, 24, 16, C("white", 5))
    hline(img, 25, 27, 16, C("white", 3))
    put(img, 28, 16, C("white", 0))

    # Broad white birch front panel (y 17..25)
    for y in range(17, 26):
        put(img, 6, y, C("white", 3))
        hline(img, 7, 13, y, C("white", 6))
        hline(img, 14, 19, y, C("white", 5))
        hline(img, 20, 23, y, C("white", 4))
        hline(img, 24, 25, y, C("white", 3))
        put(img, 26, y, C("white", 2))
        put(img, 27, y, C("white", 1))
        put(img, 28, y, C("white", 0))

    # Authentic white birch-bark horizontal lenticels (dark bark dashes + crisp peel highlights)
    hline(img, 8, 11, 17, C("white", 1))
    put(img, 9, 17, C("wood", 1))
    hline(img, 21, 24, 17, C("white", 0))
    put(img, 22, 18, C("white", 5))

    hline(img, 9, 13, 24, C("white", 1))
    hline(img, 10, 11, 24, C("white", 0))
    hline(img, 9, 12, 25, C("white", 6))

    hline(img, 19, 21, 24, C("white", 1))
    hline(img, 23, 26, 25, C("white", 0))
    put(img, 24, 25, C("wood", 1))

    # Flattened sturdy base (y 26..28, horizontal bottom resting squarely on ground)
    put(img, 3, 26, C("white", 0))
    hline(img, 4, 14, 26, C("white", 3))
    hline(img, 15, 23, 26, C("white", 2))
    hline(img, 24, 27, 26, C("white", 1))
    put(img, 28, 26, C("white", 0))

    put(img, 4, 27, C("white", 0))
    hline(img, 5, 13, 27, C("white", 5))
    hline(img, 14, 21, 27, C("white", 4))
    hline(img, 22, 26, 27, C("white", 2))
    put(img, 27, 27, C("white", 0))

    hline(img, 5, 26, 28, C("white", 0))

    # 6. Dark leather strap across the front + side anchor tabs (y 14..22, x 3..28)
    # Side strap anchor tabs wrapping the left and right gussets
    for y in range(14, 19):
        put(img, 3, y, C("darkwood", 0))
        put(img, 4, y, C("darkwood", 3))
        put(img, 5, y, C("darkwood", 0))
        put(img, 27, y, C("darkwood", 1))
        put(img, 28, y, C("darkwood", 0))

    # Prominent dark strap spanning horizontally across the broad front (y 19..22)
    hline(img, 3, 28, 19, C("darkwood", 0))

    put(img, 3, 20, C("darkwood", 0))
    hline(img, 4, 14, 20, C("darkwood", 4))
    hline(img, 15, 22, 20, C("darkwood", 3))
    hline(img, 23, 27, 20, C("darkwood", 2))
    put(img, 28, 20, C("darkwood", 0))

    put(img, 3, 21, C("darkwood", 0))
    hline(img, 4, 15, 21, C("darkwood", 2))
    hline(img, 16, 27, 21, C("darkwood", 1))
    put(img, 28, 21, C("darkwood", 0))

    hline(img, 3, 28, 22, C("darkwood", 0))

    # 1px cast shadow directly beneath the dark front strap onto the birch bark
    hline(img, 6, 17, 23, C("white", 2))
    hline(img, 18, 26, 23, C("white", 1))

    # Center dark leather keeper loop & small brass clasp pin (x 15..18, y 18..23)
    hline(img, 15, 18, 18, C("darkwood", 0))
    hline(img, 15, 18, 23, C("darkwood", 0))
    for y in range(19, 23):
        put(img, 15, y, C("darkwood", 0))
        put(img, 16, y, C("darkwood", 4) if y <= 20 else C("darkwood", 2))
        put(img, 17, y, C("darkwood", 3) if y <= 20 else C("darkwood", 1))
        put(img, 18, y, C("darkwood", 0))
    put(img, 16, 20, C("yellow", 4))
    put(img, 16, 21, C("yellow", 2))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-aspen-pendulum", (32, 48), draw_aspen_pendulum()),
        ("fa-elven-iris-cradle-lyre", (32, 48), draw_iris_cradle_lyre()),
        ("fa-elven-birch-scroll-satchel", (32, 32), draw_birch_scroll_satchel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()