import math
import os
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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGB = {(c[0], c[1], c[2]) for ramp in RAMP.values() for c in ramp}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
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


def fill_rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x_min = max(0, int(math.floor(cx - rx - 1)))
    x_max = min(img.width - 1, int(math.ceil(cx + rx + 1)))
    y_min = max(0, int(math.floor(cy - ry - 1)))
    y_max = min(img.height - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(img, x, y, col)


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_croquet_mallet(img, x0, y0, shaft_x, shaft_y_end):
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    red = RAMP["red"]
    gold = RAMP["yellow"]

    # Vertical shaft extending down into the caddy slot
    for y in range(y0 + 5, shaft_y_end + 1):
        put(img, shaft_x - 1, y, wood[0])
        shade = cedar[5] if y < y0 + 9 else (cedar[4] if y < y0 + 13 else cedar[3])
        put(img, shaft_x, y, shade)
        put(img, shaft_x + 1, y, wood[0])

    # 9x6 horizontal red-ended cylindrical mallet head in 3/4 top-down view
    for dy in range(6):
        for dx in range(9):
            if dx in (0, 8) and dy in (0, 5):
                continue
            px, py = x0 + dx, y0 + dy

            # Left red end cap (dx = 0..2)
            if dx <= 2:
                if dx == 0 or dy in (0, 5):
                    col = red[0]
                elif dy == 1:
                    col = red[5] if dx == 1 else red[4]
                elif dy == 2:
                    col = red[4] if dx == 1 else red[3]
                elif dy == 3:
                    col = red[3] if dx == 1 else red[2]
                else:
                    col = red[1]
                put(img, px, py, col)

            # Center brass collar (dx = 4)
            elif dx == 4:
                if dy in (0, 5):
                    col = gold[0]
                elif dy == 1:
                    col = gold[5]
                elif dy == 2:
                    col = gold[4]
                elif dy == 3:
                    col = gold[3]
                else:
                    col = gold[1]
                put(img, px, py, col)

            # Turned hardwood barrel (dx = 3 or 5)
            elif dx in (3, 5):
                if dy in (0, 5):
                    col = wood[0]
                elif dy == 1:
                    col = cedar[5] if dx == 3 else cedar[4]
                elif dy == 2:
                    col = cedar[4] if dx == 3 else cedar[3]
                elif dy == 3:
                    col = cedar[3] if dx == 3 else cedar[2]
                else:
                    col = wood[3] if dx == 3 else wood[2]
                put(img, px, py, col)

            # Right red end cap (dx = 6..8)
            else:
                if dx == 8 or dy in (0, 5):
                    col = red[0]
                elif dy == 1:
                    col = red[4] if dx == 6 else red[3]
                elif dy == 2:
                    col = red[3] if dx == 6 else red[2]
                elif dy == 3:
                    col = red[2] if dx == 6 else red[1]
                else:
                    col = red[1]
                put(img, px, py, col)


def draw_wooden_ball(img, bx, by, ramp):
    # 5x5 round wooden croquet ball
    for dy in range(5):
        for dx in range(5):
            if dx in (0, 4) and dy in (0, 4):
                continue
            px, py = bx + dx, by + dy
            if dx in (0, 4) or dy in (0, 4):
                put(img, px, py, ramp[0])
            else:
                if dx == 1 and dy == 1:
                    col = ramp[5]
                elif (dx == 2 and dy == 1) or (dx == 1 and dy == 2):
                    col = ramp[4]
                elif (dx == 2 and dy == 2) or (dx == 3 and dy == 1) or (dx == 1 and dy == 3):
                    col = ramp[3]
                elif (dx == 3 and dy == 2) or (dx == 2 and dy == 3):
                    col = ramp[2]
                else:
                    col = ramp[1]
                put(img, px, py, col)


def build_royal_croquet_caddy():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cream = RAMP["cream"]
    gold = RAMP["yellow"]
    wood = RAMP["wood"]
    asphalt = RAMP["asphalt"]

    # 1. Soft opaque contact shadow on ground
    fill_ellipse(img, 15.5, 44.0, 13.0, 2.5, asphalt[1])
    fill_ellipse(img, 15.5, 44.0, 10.2, 1.7, asphalt[0])
    fill_rect(img, 2, 42, 5, 45, asphalt[1])
    fill_rect(img, 3, 43, 5, 44, asphalt[0])
    fill_rect(img, 26, 42, 29, 45, asphalt[1])
    fill_rect(img, 26, 43, 28, 44, asphalt[0])

    # 2. Rear push-handle arch behind mallets
    for y in range(11, 16):
        put(img, 7, y, gold[0])
        put(img, 8, y, gold[4])
        put(img, 9, y, gold[0])
        put(img, 22, y, gold[0])
        put(img, 23, y, gold[3])
        put(img, 24, y, gold[0])

    hline(img, 8, 23, 9, cream[0])
    for x in range(9, 23):
        c = cream[6] if x < 14 else (cream[5] if x < 19 else cream[4])
        put(img, x, 10, c)
    hline(img, 8, 23, 11, cream[0])
    # Gilt handle finials
    for fx, hi in ((7, gold[5]), (24, gold[3])):
        put(img, fx, 9, gold[0])
        put(img, fx, 10, hi)
        put(img, fx, 11, gold[0])
    put(img, 6, 10, gold[0])
    put(img, 25, 10, gold[0])

    # 3. Upper ivory caddy box top plane (slotted mallet mouth)
    hline(img, 6, 25, 15, cream[0])
    put(img, 5, 16, cream[0])
    for x in range(6, 26):
        put(img, x, 16, cream[6] if x < 15 else (cream[5] if x < 21 else cream[4]))
    put(img, 26, 16, cream[0])

    for y in range(17, 21):
        put(img, 5, y, cream[0])
        put(img, 6, y, cream[5])
        for x in range(7, 25):
            put(img, x, y, wood[0] if y == 17 else wood[1])
        # Slot dividers separating the 3 mallet compartments
        put(img, 12, y, cream[4] if y < 19 else cream[3])
        put(img, 19, y, cream[3] if y < 19 else cream[2])
        put(img, 25, y, cream[3])
        put(img, 26, y, cream[0])

    # 4. Three upright red-ended croquet mallets (staggered heights for silhouette clarity)
    draw_croquet_mallet(img, 11, 1, 15, 20)
    draw_croquet_mallet(img, 4, 7, 8, 20)
    draw_croquet_mallet(img, 19, 7, 23, 20)

    # 5. Front lip of upper caddy rim & upper paneled ivory front face
    put(img, 5, 20, cream[0])
    for x in range(6, 26):
        put(img, x, 20, cream[6] if x < 15 else (cream[5] if x < 21 else cream[4]))
    put(img, 26, 20, cream[0])

    put(img, 5, 21, cream[0])
    for x in range(6, 26):
        put(img, x, 21, cream[5] if x < 14 else (cream[4] if x < 21 else cream[3]))
    put(img, 26, 21, cream[0])

    # Royal gilt molding band
    put(img, 5, 22, gold[0])
    for x in range(6, 26):
        put(img, x, 22, gold[5] if x < 12 else (gold[4] if x < 19 else (gold[3] if x < 23 else gold[2])))
    put(img, 26, 22, gold[0])

    for y in range(23, 27):
        put(img, 5, y, cream[0])
        for x in range(6, 26):
            c = cream[5] if x < 11 else (cream[4] if x < 19 else (cream[3] if x < 23 else cream[2]))
            put(img, x, y, c)
        put(img, 26, y, cream[0])

    # Small royal gilt crest on upper body
    put(img, 15, 23, gold[5])
    put(img, 16, 23, gold[3])
    put(img, 14, 24, gold[4])
    put(img, 15, 24, gold[5])
    put(img, 16, 24, gold[3])
    put(img, 17, 24, gold[2])
    put(img, 15, 25, gold[3])
    put(img, 16, 25, gold[2])

    # 6. Low front pocket open top plane holding brightly colored wooden balls
    put(img, 5, 26, cream[0])
    hline(img, 6, 25, 26, cream[2])
    put(img, 26, 26, cream[0])

    for y in range(27, 33):
        put(img, 4, y, cream[0])
        put(img, 5, y, cream[6] if y < 31 else cream[5])
        for x in range(6, 26):
            put(img, x, y, wood[0] if y <= 28 else wood[1])
        put(img, 26, y, cream[3])
        put(img, 27, y, cream[0])

    # Four brightly colored wooden croquet balls nestled inside pocket
    draw_wooden_ball(img, 10, 26, RAMP["yellow"])
    draw_wooden_ball(img, 20, 27, RAMP["red"])
    draw_wooden_ball(img, 6, 28, RAMP["blue"])
    draw_wooden_ball(img, 15, 28, RAMP["green"])

    # Front rim & sculpted ivory front face of the low pocket
    put(img, 4, 32, cream[0])
    for x in range(5, 27):
        put(img, x, 32, cream[6] if x < 15 else (cream[5] if x < 22 else cream[4]))
    put(img, 27, 32, cream[0])

    put(img, 4, 33, cream[0])
    for x in range(5, 27):
        put(img, x, 33, cream[5] if x < 15 else (cream[4] if x < 22 else cream[3]))
    put(img, 27, 33, cream[0])

    put(img, 4, 34, gold[0])
    for x in range(5, 27):
        put(img, x, 34, gold[4] if x < 15 else (gold[3] if x < 22 else gold[2]))
    put(img, 27, 34, gold[0])

    for y in range(35, 41):
        put(img, 4, y, cream[0])
        for x in range(5, 27):
            base = cream[5] if x < 10 else (cream[4] if x < 19 else (cream[3] if x < 24 else cream[2]))
            # Subtle vertical ivory fluting
            if x in (9, 13, 18, 22) and 36 <= y <= 39:
                base = cream[3] if x < 16 else cream[2]
            if x == 26 and y >= 38:
                base = cream[1]
            put(img, x, y, base)
        put(img, 27, y, cream[0])

    # Gilt-trimmed decorative frame on pocket front
    hline(img, 8, 23, 36, gold[4])
    hline(img, 8, 23, 39, gold[2])
    vline(img, 8, 36, 39, gold[4])
    vline(img, 23, 36, 39, gold[2])

    put(img, 5, 41, cream[0])
    for x in range(6, 26):
        put(img, x, 41, cream[3] if x < 14 else (cream[2] if x < 21 else cream[1]))
    put(img, 26, 41, cream[0])
    hline(img, 6, 25, 42, cream[0])

    # Small front gilt stand rest
    for y in range(43, 45):
        put(img, 14, y, gold[0])
        put(img, 15, y, gold[4])
        put(img, 16, y, gold[2])
        put(img, 17, y, gold[0])
    hline(img, 14, 17, 45, gold[0])

    # 7. Two ivory-and-gilt wheels on left and right sides in 3/4 view
    # Left wheel (x = 1..4, y = 29..43)
    put(img, 3, 29, cream[0])
    put(img, 4, 29, cream[0])
    for y in range(30, 42):
        put(img, 2, y, cream[0])
        if y <= 32:
            put(img, 3, y, cream[6])
            put(img, 4, y, gold[4])
        elif y <= 37:
            put(img, 3, y, cream[5])
            put(img, 4, y, gold[3])
        else:
            put(img, 3, y, cream[3])
            put(img, 4, y, gold[1])
    put(img, 2, 42, cream[0])
    put(img, 3, 42, cream[2])
    put(img, 4, 42, cream[0])
    put(img, 3, 43, cream[0])
    # Left wheel gilt hubcap
    vline(img, 1, 35, 37, gold[0])
    put(img, 2, 34, gold[0])
    put(img, 2, 35, gold[5])
    put(img, 2, 36, gold[4])
    put(img, 2, 37, gold[2])
    put(img, 2, 38, gold[0])

    # Right wheel (x = 27..30, y = 29..43)
    put(img, 27, 29, cream[0])
    put(img, 28, 29, cream[0])
    for y in range(30, 42):
        put(img, 29, y, cream[0])
        if y <= 32:
            put(img, 28, y, cream[4])
            put(img, 27, y, gold[3])
        elif y <= 37:
            put(img, 28, y, cream[3])
            put(img, 27, y, gold[2])
        else:
            put(img, 28, y, cream[1])
            put(img, 27, y, gold[1])
    put(img, 27, 42, cream[0])
    put(img, 28, 42, cream[1])
    put(img, 29, 42, cream[0])
    put(img, 28, 43, cream[0])
    # Right wheel gilt hubcap
    vline(img, 30, 35, 37, gold[0])
    put(img, 29, 34, gold[0])
    put(img, 29, 35, gold[4])
    put(img, 29, 36, gold[3])
    put(img, 29, 37, gold[1])
    put(img, 29, 38, gold[0])

    return img


def draw_gilt_wheel(img, wx, wy):
    gold = RAMP["yellow"]
    asphalt = RAMP["asphalt"]

    for dy in range(10):
        for dx in range(10):
            r = math.hypot(dx - 4.5, dy - 4.5)
            px, py = wx + dx, wy + dy
            if 3.95 <= r <= 5.05:
                put(img, px, py, gold[0])
            elif 2.85 <= r < 3.95:
                s = dx + dy
                col = gold[5] if s < 6 else (gold[4] if s < 9 else (gold[3] if s < 12 else gold[2]))
                if dx >= 7 and dy >= 6:
                    col = gold[1]
                put(img, px, py, col)
            elif r < 2.85:
                put(img, px, py, asphalt[0])

    # 3D rim depth on right outer arc
    for dy in range(3, 7):
        put(img, wx + 9, wy + dy, gold[0])

    # 8-spoke pattern + raised gilt center hub
    spokes = [
        (4, 2, gold[4]),
        (5, 7, gold[2]),
        (2, 4, gold[4]),
        (7, 5, gold[2]),
        (3, 3, gold[4]),
        (6, 3, gold[3]),
        (3, 6, gold[3]),
        (6, 6, gold[2]),
    ]
    for dx, dy, col in spokes:
        put(img, wx + dx, wy + dy, col)

    put(img, wx + 4, wy + 4, gold[5])
    put(img, wx + 5, wy + 4, gold[4])
    put(img, wx + 4, wy + 5, gold[3])
    put(img, wx + 5, wy + 5, gold[1])


def draw_gold_tassel(img, cx, top_y):
    gold = RAMP["yellow"]
    # Knot
    put(img, cx - 1, top_y, gold[0])
    put(img, cx, top_y, gold[5])
    put(img, cx + 1, top_y, gold[0])
    # Neck
    put(img, cx - 1, top_y + 1, gold[0])
    put(img, cx, top_y + 1, gold[4])
    put(img, cx + 1, top_y + 1, gold[0])
    # Flared fringe skirt projecting down
    put(img, cx - 2, top_y + 2, gold[0])
    put(img, cx - 1, top_y + 2, gold[5])
    put(img, cx, top_y + 2, gold[4])
    put(img, cx + 1, top_y + 2, gold[3])
    put(img, cx + 2, top_y + 2, gold[0])

    put(img, cx - 2, top_y + 3, gold[0])
    put(img, cx - 1, top_y + 3, gold[4])
    put(img, cx, top_y + 3, gold[1])
    put(img, cx + 1, top_y + 3, gold[3])
    put(img, cx + 2, top_y + 3, gold[0])

    hline(img, cx - 1, cx + 1, top_y + 4, gold[0])


def draw_court_cushion(img, x0, x1, y0, shades, button_hi, button_lo, right_bias=False):
    gold = RAMP["yellow"]
    c0, c1, c2, c3, c4, c5 = shades
    w = x1 - x0 + 1
    cx = (x0 + x1) // 2

    # Back tasseled corners at top-left and top-right of square cushion
    for tx in (x0, x1):
        put(img, tx, y0, gold[0])
        put(img, tx, y0 + 1, gold[5] if tx == x0 else gold[4])
        put(img, tx, y0 + 2, gold[0])
    put(img, x0 - 1, y0 + 1, gold[4])
    put(img, x0 - 1, y0 + 2, gold[0])
    put(img, x1 + 1, y0 + 1, gold[3])
    put(img, x1 + 1, y0 + 2, gold[0])

    # Top outline (crowned square cushion)
    hline(img, x0 + 2, x1 - 2, y0, c0)
    put(img, x0 + 1, y0 + 1, c0)
    put(img, x1 - 1, y0 + 1, c0)

    # Broad square top plane (y0+1 .. y0+10, 10px tall)
    for y in range(y0 + 1, y0 + 11):
        dy = y - (y0 + 1)
        put(img, x0, y, c0)
        put(img, x1, y, c0)
        for x in range(x0 + 1, x1):
            if y == y0 + 1 and x in (x0 + 1, x1 - 1):
                continue
            nx = (x - x0) / max(1.0, w - 1.0)
            ny = dy / 9.0
            light = (1.0 - nx) * 0.62 + (1.0 - ny) * 0.38
            if right_bias:
                light -= 0.08
            if light > 0.74:
                col = c5
            elif light > 0.50:
                col = c4
            elif light > 0.26:
                col = c3
            else:
                col = c2
            put(img, x, y, col)

    # Center button tuft & pillow creases on top plane
    ty = y0 + 5
    put(img, cx - 2, ty - 1, c5)
    put(img, cx - 1, ty - 1, c5)
    put(img, cx + 1, ty - 1, c2)
    put(img, cx - 1, ty + 1, c2)
    put(img, cx + 2, ty + 1, c2)
    put(img, cx, ty, button_hi)
    put(img, cx + 1, ty, button_lo)

    # Corded piping ridge dividing top plane and plump front face
    for x in range(x0 + 1, x1):
        dip = 1 if (x0 + 3 <= x <= x1 - 3) else 0
        py = y0 + 10 + dip
        nx = (x - x0) / max(1.0, w - 1.0)
        put(img, x, py, c5 if nx < 0.45 else (c4 if nx < 0.8 else c3))

    # Plump front face (y0+11 .. y0+14)
    for y in range(y0 + 11, y0 + 15):
        put(img, x0, y, c0)
        put(img, x1, y, c0)
        for x in range(x0 + 1, x1):
            dip = 1 if (x0 + 3 <= x <= x1 - 3) else 0
            py_top = y0 + 10 + dip
            if y <= py_top:
                continue
            nx = (x - x0) / max(1.0, w - 1.0)
            if y == y0 + 11:
                col = c3 if nx < 0.65 else c2
            elif y == y0 + 12:
                col = c3 if nx < 0.35 else (c2 if nx < 0.78 else c1)
            elif y == y0 + 13:
                col = c2 if nx < 0.5 else c1
            else:
                col = c1
            put(img, x, y, col)

    # Bottom cushion contour + pinched front corner ears
    hline(img, x0 + 3, x1 - 3, y0 + 15, c0)
    for ex in (x0 + 1, x0 + 2):
        put(img, ex, y0 + 14, c2)
        put(img, ex, y0 + 15, c0)
    for ex in (x1 - 2, x1 - 1):
        put(img, ex, y0 + 14, c1)
        put(img, ex, y0 + 15, c0)


def build_court_cushion_carriage():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    gold = RAMP["yellow"]
    blue = RAMP["blue"]
    cream_raw = RAMP["cream"]
    cream_shades = [cream_raw[0], cream_raw[1], cream_raw[3], cream_raw[4], cream_raw[5], cream_raw[6]]
    asphalt = RAMP["asphalt"]

    # 1. Ground contact shadow
    fill_ellipse(img, 25.5, 28.2, 20.5, 2.3, asphalt[1])
    fill_ellipse(img, 25.5, 28.2, 17.5, 1.5, asphalt[0])
    fill_ellipse(img, 12.5, 28.8, 5.2, 1.6, asphalt[1])
    fill_ellipse(img, 12.5, 28.8, 3.8, 1.1, asphalt[0])
    fill_ellipse(img, 37.5, 28.8, 5.2, 1.6, asphalt[1])
    fill_ellipse(img, 37.5, 28.8, 3.8, 1.1, asphalt[0])

    # 2. Gilt push-handle bars on left in 3/4 perspective
    # Far handle bar
    hline(img, 2, 7, 7, gold[0])
    hline(img, 2, 7, 8, gold[4])
    hline(img, 3, 7, 9, gold[0])
    # Near handle bar
    hline(img, 2, 7, 15, gold[0])
    for x in range(2, 8):
        put(img, x, 16, gold[5] if x < 5 else gold[4])
    hline(img, 2, 7, 17, gold[0])
    # Crossbar grip connecting far & near handle bars
    vline(img, 1, 8, 16, gold[0])
    for y in range(8, 17):
        put(img, 2, y, gold[5] if y < 13 else gold[4])
    put(img, 2, 7, gold[0])
    put(img, 2, 17, gold[0])
    vline(img, 3, 9, 15, gold[0])
    # Curved gilt brace from handle down to carriage undercarriage
    for step, (bx, by) in enumerate([(4, 18), (5, 19), (6, 20)]):
        put(img, bx - 1, by, gold[0])
        put(img, bx, by, gold[3] if step < 2 else gold[2])
        put(img, bx + 1, by, gold[0])

    # Right end gilt gallery rail & scrolled finial
    put(img, 45, 6, gold[0])
    put(img, 46, 6, gold[0])
    put(img, 45, 7, gold[5])
    put(img, 46, 7, gold[0])
    for y in range(8, 22):
        put(img, 45, y, gold[3] if y < 16 else gold[2])
        put(img, 46, y, gold[0])

    # 3. Low gilt carriage tray & scrolled openwork apron
    hline(img, 6, 45, 18, gold[0])
    put(img, 6, 19, gold[0])
    for x in range(7, 46):
        put(img, x, 19, gold[5] if x < 20 else (gold[4] if x < 35 else gold[3]))
    put(img, 46, 19, gold[0])

    put(img, 6, 20, gold[0])
    for x in range(7, 46):
        put(img, x, 20, gold[3] if x < 28 else gold[2])
    put(img, 46, 20, gold[0])

    put(img, 6, 21, gold[0])
    for x in range(7, 46):
        # Openwork gilt filigree notches
        if x % 4 == 1:
            put(img, x, 21, gold[0])
        else:
            put(img, x, 21, gold[2] if x < 28 else gold[1])
    put(img, 46, 21, gold[0])
    hline(img, 6, 45, 22, gold[0])

    # 4. Two front spoked gilt wheels (drawn before projecting front cushion tassels)
    draw_gilt_wheel(img, 8, 20)
    draw_gilt_wheel(img, 33, 20)

    # 5. Three broad square cushions in alternating blue, cream, blue
    draw_court_cushion(img, 7, 19, 4, blue, gold[5], gold[3], right_bias=False)
    draw_court_cushion(img, 19, 32, 4, cream_shades, blue[4], blue[2], right_bias=False)
    draw_court_cushion(img, 32, 44, 4, blue, gold[5], gold[3], right_bias=True)

    # Projecting golden tasseled corners hanging over the gilt rail and over the two front wheels
    draw_gold_tassel(img, 9, 19)
    draw_gold_tassel(img, 17, 19)
    draw_gold_tassel(img, 21, 18)
    draw_gold_tassel(img, 30, 18)
    draw_gold_tassel(img, 34, 19)
    draw_gold_tassel(img, 41, 19)

    return img


def build_royal_bath_shell_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pink = RAMP["pink"]
    kinari = RAMP["kinari"]
    asphalt = RAMP["asphalt"]

    # 1. Soft opaque contact shadow on ground
    fill_ellipse(img, 15.5, 28.0, 11.8, 2.2, asphalt[1])
    fill_ellipse(img, 15.5, 28.0, 9.2, 1.4, asphalt[0])

    # Geometry helpers for scallop shell back + shallow concave seat + dipped front lip
    hx, hy = 15.5, 17.5
    num_flutes = 7
    theta_span = 1.28
    delta = (2.0 * theta_span) / num_flutes

    def y_back_crease(x):
        dx = (x - 15.5) / 12.5
        dx = max(-1.0, min(1.0, dx))
        return 14.2 + 2.2 * (1.0 - dx * dx)

    def y_front_lip(x):
        dx = (x - 15.5) / 12.5
        if abs(dx) > 1.0:
            return -1.0
        y_ell = 14.4 + 5.1 * math.sqrt(max(0.0, 1.0 - dx * dx))
        dip = 2.4 * math.exp(-((dx / 0.35) ** 2)) - 0.85 * math.exp(-(((abs(dx) - 0.58) / 0.22) ** 2))
        return y_ell + dip

    def y_apron_bottom(x):
        dx = (x - 15.5) / 12.2
        if abs(dx) > 1.0:
            return -1.0
        lip = y_front_lip(x)
        thickness = 2.6 + 1.2 * math.sqrt(max(0.0, 1.0 - dx * dx))
        return min(25.4, lip + thickness)

    # Build full shell mask (high fluted back + shallow seat + dipped front apron)
    mask = [[False] * 32 for _ in range(32)]
    flute_info = [[None] * 32 for _ in range(32)]

    for y in range(32):
        for x in range(32):
            # Check high fluted scallop back
            ddx = x - hx
            ddy = hy - y
            r = math.hypot(ddx, ddy)
            in_back = False
            if ddy >= 0.5:
                theta = math.atan2(ddx, ddy)
                if abs(theta) <= theta_span:
                    k = int((theta + theta_span) / delta)
                    k = max(0, min(num_flutes - 1, k))
                    theta_k = -theta_span + (k + 0.5) * delta
                    u = (theta - theta_k) / (0.5 * delta)
                    r_env = 15.4 - 2.1 * ((theta / theta_span) ** 2)
                    r_max = r_env + 1.45 * max(0.0, 1.0 - u * u)
                    if r <= r_max:
                        in_back = True
                        flute_info[y][x] = (k, u, r, r_max, theta)

            # Check shallow horizontal bath seat + sculpted dipped front apron
            in_seat = False
            if 3 <= x <= 28:
                lip = y_front_lip(x)
                bot = y_apron_bottom(x)
                top_s = y_back_crease(x) - 1.0
                if lip > 0 and top_s <= y <= bot:
                    in_seat = True

            if in_back or in_seat:
                mask[y][x] = True

    def is_outline(x, y):
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if nx < 0 or nx >= 32 or ny < 0 or ny >= 32 or not mask[ny][nx]:
                return True
        return False

    # 2. Render shell body (high fluted back, shallow concave seat bowl, dipped front lip)
    for y in range(32):
        for x in range(32):
            if not mask[y][x]:
                continue
            if is_outline(x, y):
                put(img, x, y, pink[0])
                continue

            crease_y = y_back_crease(x)
            lip_y = y_front_lip(x)
            dx_norm = (x - 15.5) / 12.5

            # Region A: Sculpted front apron below the dipped front lip
            if lip_y > 0 and y >= lip_y - 0.6:
                dist_from_lip = y - (lip_y - 0.6)
                # Bright rolled dipped front lip top edge
                if dist_from_lip < 1.35:
                    if dx_norm < -0.15:
                        col = kinari[5]
                    elif dx_norm < 0.38:
                        col = pink[5]
                    else:
                        col = pink[4]
                else:
                    # Front marble apron thickness with subtle scallop ribs
                    rib = math.sin((x - 15.5) * 1.15)
                    shade = 3
                    if dist_from_lip > 2.3:
                        shade -= 1
                    if dx_norm > 0.25:
                        shade -= 1
                    if dx_norm > 0.65:
                        shade -= 1
                    if rib < -0.55:
                        shade -= 1
                    shade = max(1, min(4, shade))
                    col = pink[shade]
                put(img, x, y, col)

            # Region B: Shallow concave bath seat basin (top plane, ~35% height)
            elif lip_y > 0 and y >= crease_y:
                depth_t = (y - crease_y) / max(1.0, (lip_y - 0.6) - crease_y)
                # Concave basin: shaded near back hinge/left overhang, glowing on polished bowl floor
                shade = 4
                if depth_t < 0.26:
                    shade = 2 if dx_norm > 0.2 else 3
                elif depth_t > 0.68 and dx_norm < 0.35:
                    shade = 5
                if dx_norm > 0.55:
                    shade = max(2, shade - 1)
                # Subtle radial shell grooves across shallow seat floor
                angle_seat = math.atan2(x - 15.5, 22.0 - y)
                if abs(math.sin(angle_seat * 5.5)) > 0.92 and depth_t < 0.78:
                    shade = max(2, shade - 1)
                col = pink[shade]
                put(img, x, y, col)

            # Region C: High fluted scallop back
            else:
                info = flute_info[y][x]
                if info is not None:
                    k, u, r, r_max, theta = info
                    shade = 3
                    # Top-left global light bias across the 7 flutes
                    if theta < -0.25:
                        shade += 1
                    elif theta > 0.45:
                        shade -= 1

                    # Individual 3D flute ridge & groove shading
                    if abs(u) > 0.76 and r > 4.0:
                        shade -= 1
                    elif -0.62 <= u <= -0.05:
                        shade += 1
                    elif u > 0.40:
                        shade -= 1

                    # Top carved scallop rim thickness highlight
                    if r >= r_max - 1.9 and theta < 0.55:
                        shade += 1

                    if shade >= 6:
                        col = kinari[5]
                    else:
                        shade = max(1, min(5, shade))
                        col = pink[shade]
                else:
                    col = pink[3] if dx_norm < 0.2 else pink[2]
                put(img, x, y, col)

    # Delicate pink marble veining across fluted back and shallow seat bowl
    veins = [
        (9, 6, kinari[5]),
        (10, 7, pink[5]),
        (11, 8, pink[5]),
        (11, 9, kinari[5]),
        (12, 10, pink[4]),
        (19, 5, pink[5]),
        (20, 6, pink[5]),
        (20, 7, pink[4]),
        (21, 8, pink[4]),
        (9, 17, kinari[5]),
        (10, 17, pink[5]),
        (11, 18, kinari[5]),
        (12, 18, pink[5]),
        (18, 18, pink[5]),
        (19, 19, kinari[5]),
        (20, 18, pink[4]),
    ]
    for vx, vy, vcol in veins:
        if mask[vy][vx] and not is_outline(vx, vy):
            put(img, vx, vy, vcol)

    # 3. Three squat carved pink marble feet (left, center-front, right)
    # Left squat foot (x = 5..9, y = 23..27)
    for y in range(23, 27):
        put(img, 5, y, pink[0])
        put(img, 6, y, pink[5] if y <= 24 else pink[4])
        put(img, 7, y, pink[3] if y < 26 else pink[1])
        put(img, 8, y, pink[2])
        put(img, 9, y, pink[0])
    hline(img, 5, 8, 27, pink[0])

    # Right squat foot (x = 22..26, y = 23..27)
    for y in range(23, 27):
        put(img, 22, y, pink[0])
        put(img, 23, y, pink[4] if y <= 24 else pink[3])
        put(img, 24, y, pink[2] if y < 26 else pink[1])
        put(img, 25, y, pink[1])
        put(img, 26, y, pink[0])
    hline(img, 23, 26, 27, pink[0])

    # Center-front squat foot under dipped lip (x = 13..18, y = 25..29)
    hline(img, 14, 17, 24, pink[0])
    for y in range(25, 29):
        put(img, 13, y, pink[0])
        put(img, 14, y, pink[5] if y <= 26 else pink[4])
        put(img, 15, y, pink[4] if y < 28 else pink[1])
        put(img, 16, y, pink[3] if y < 28 else pink[1])
        put(img, 17, y, pink[2] if y <= 26 else pink[1])
        put(img, 18, y, pink[0])
    hline(img, 14, 17, 29, pink[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-royal-croquet-caddy", (32, 48), build_royal_croquet_caddy()),
        ("fa-court-cushion-carriage", (48, 32), build_court_cushion_carriage()),
        ("fa-royal-bath-shell-seat", (32, 32), build_royal_bath_shell_seat()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()