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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PALETTE.values() for rgb in cols}


def c(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=col)


def draw_bedroll_sling_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow
    hline(img, 8, 23, 27, c("asphalt", 1))
    hline(img, 5, 26, 28, c("asphalt", 1))
    hline(img, 7, 24, 28, c("asphalt", 0))
    hline(img, 4, 27, 29, c("asphalt", 1))
    hline(img, 6, 11, 29, c("asphalt", 0))
    hline(img, 13, 18, 29, c("asphalt", 0))
    hline(img, 20, 25, 29, c("asphalt", 0))
    hline(img, 5, 10, 30, c("asphalt", 1))
    hline(img, 21, 26, 30, c("asphalt", 1))

    # 2. Rear oak frame posts & distant back leg tips
    hline(img, 6, 7, 1, c("wood", 0))
    px(img, 5, 2, c("wood", 0))
    px(img, 6, 2, c("wood", 6))
    px(img, 7, 2, c("wood", 5))
    px(img, 8, 2, c("wood", 0))
    for y in range(3, 6):
        px(img, 5, y, c("wood", 0))
        px(img, 6, y, c("wood", 5))
        px(img, 7, y, c("wood", 3))
        px(img, 8, y, c("wood", 0))

    hline(img, 24, 25, 1, c("wood", 0))
    px(img, 23, 2, c("wood", 0))
    px(img, 24, 2, c("wood", 5))
    px(img, 25, 2, c("wood", 4))
    px(img, 26, 2, c("wood", 0))
    for y in range(3, 6):
        px(img, 23, y, c("wood", 0))
        px(img, 24, y, c("wood", 4))
        px(img, 25, y, c("wood", 2))
        px(img, 26, y, c("wood", 0))

    # Distant rear leg stubs under seat
    rect(img, 10, 25, 12, 27, c("wood", 0))
    px(img, 11, 25, c("wood", 2))
    px(img, 11, 26, c("wood", 1))
    rect(img, 19, 25, 21, 27, c("wood", 0))
    px(img, 20, 25, c("wood", 2))
    px(img, 20, 26, c("wood", 1))

    # 3. Crossed oak feet beneath the front edge (X-frame)
    # Back diagonal of X: upper-right (25,19) -> lower-left foot (7,28)
    for x in range(7, 26):
        yc = 28.0 - (x - 7) * 0.5
        y0 = int(math.floor(yc)) - 1
        px(img, x, y0, c("wood", 0))
        px(img, x, y0 + 1, c("wood", 3 if y0 < 22 else 4))
        px(img, x, y0 + 2, c("wood", 2 if y0 < 22 else 3))
        px(img, x, y0 + 3, c("wood", 0))

    # Planted left oak foot
    rect(img, 5, 27, 8, 29, c("wood", 0))
    px(img, 6, 27, c("wood", 5))
    px(img, 7, 27, c("wood", 4))
    px(img, 6, 28, c("wood", 4))
    px(img, 7, 28, c("wood", 3))

    # Front diagonal of X: upper-left (6,19) -> lower-right foot (24,28)
    for x in range(6, 25):
        yc = 19.0 + (x - 6) * 0.5
        y0 = int(math.floor(yc)) - 1
        top_shade = 3 if y0 < 21 else (6 if x < 16 else 5)
        bot_shade = 2 if y0 < 21 else 3
        px(img, x, y0, c("wood", 0))
        px(img, x, y0 + 1, c("wood", top_shade))
        px(img, x, y0 + 2, c("wood", bot_shade))
        px(img, x, y0 + 3, c("wood", 0))

    # Planted right oak foot
    rect(img, 23, 27, 26, 29, c("wood", 0))
    px(img, 24, 27, c("wood", 4))
    px(img, 25, 27, c("wood", 3))
    px(img, 24, 28, c("wood", 3))
    px(img, 25, 28, c("wood", 2))

    # Center brass pivot pin at X-intersection
    px(img, 15, 24, c("yellow", 5))
    px(img, 16, 24, c("yellow", 3))

    # Side oak rail ends directly below the rolled blanket arms
    rect(img, 4, 20, 7, 22, c("wood", 0))
    px(img, 5, 21, c("wood", 5))
    px(img, 6, 21, c("wood", 3))
    rect(img, 24, 20, 27, 22, c("wood", 0))
    px(img, 25, 21, c("wood", 4))
    px(img, 26, 21, c("wood", 2))

    # 4. Sagging canvas sling backrest & concave seat
    for x in range(9, 23):
        d = abs(x - 15.5)
        top_y = 2 if d >= 5.5 else (3 if d >= 3.0 else 4)
        crease_y = 10 if d >= 5.0 else (11 if d >= 2.5 else 12)
        crest_y = 17 if d >= 5.0 else (18 if d >= 2.5 else 19)
        bot_y = crest_y + 2

        for y in range(top_y, bot_y + 1):
            if y == top_y:
                col = c("cream", 0)
            elif y == top_y + 1:
                col = c("cream", 5 if x <= 17 else 4)
            elif y < crease_y:
                # Sloping canvas backrest
                if y <= top_y + 3:
                    s = 4
                elif y <= crease_y - 2:
                    s = 3
                else:
                    s = 2
                if x in (9, 10):
                    s = max(1, s - 1)
                elif x in (17, 18, 19) and y <= top_y + 4:
                    s = min(5, s + 1)
                col = c("cream", s)
            elif y == crease_y:
                col = c("cream", 1 if (x <= 11 or 13 <= x <= 18) else 2)
            elif y < crest_y:
                # Top plane of sagging canvas seat bowl
                frac = (y - crease_y) / float(max(1, crest_y - crease_y))
                if frac < 0.3:
                    s = 2
                elif frac < 0.6:
                    s = 3
                elif frac < 0.85:
                    s = 4
                else:
                    s = 5
                if x in (9, 10):
                    s = max(1, s - 1)
                elif x in (20, 21):
                    s = max(2, s - 1)
                col = c("cream", s)
            elif y == crest_y:
                col = c("cream", 6 if 13 <= x <= 17 else (5 if 11 <= x <= 19 else 4))
            elif y == crest_y + 1:
                s = 3 if x <= 16 else 2
                if x in (9, 22):
                    s = 1
                col = c("cream", s)
            else:
                col = c("cream", 0)
            px(img, x, y, col)

    # Subtle tension folds in canvas bowl
    for fx, fy, fs in [
        (11, 14, 2), (12, 15, 2), (13, 16, 3),
        (20, 14, 2), (19, 15, 2), (18, 16, 3),
        (13, 7, 3), (14, 8, 2), (18, 7, 3), (17, 8, 2),
    ]:
        px(img, fx, fy, c("cream", fs))

    # 5. Two thick rolled blue blanket arms (with cinch straps & spiral front faces)
    def draw_blanket_arm(x0, is_left):
        # Back rounded end
        hline(img, x0 + 2, x0 + 5, 5, c("blue", 0))
        back_row = [0, 0, 4, 5, 4, 2, 0, 0] if is_left else [0, 0, 4, 4, 3, 2, 0, 0]
        for dx, s in enumerate(back_row):
            if dx in (1, 6):
                px(img, x0 + dx, 6, c("blue", 0))
            elif 2 <= dx <= 5:
                px(img, x0 + dx, 6, c("blue", s))

        # Cylindrical top surface (3/4 view)
        cyl_profile = [0, 3, 5, 4, 3, 2, 1, 0] if is_left else [0, 3, 4, 4, 3, 2, 1, 0]
        for y in range(7, 14):
            for dx, s in enumerate(cyl_profile):
                col = c("blue", s)
                if not is_left and dx == 2 and y <= 9:
                    col = c("blue", 5)
                px(img, x0 + dx, y, col)

        # Blanket roll tuck seam along cylinder
        px(img, x0 + 5, 8, c("blue", 1))
        px(img, x0 + 4, 9, c("blue", 2))
        px(img, x0 + 4, 12, c("blue", 2))
        px(img, x0 + 5, 13, c("blue", 1))

        # Leather/oak bedroll cinch strap & brass buckle
        strap_top = [
            c("wood", 0), c("wood", 4), c("wood", 6), c("yellow", 5),
            c("wood", 4), c("wood", 3), c("wood", 1), c("wood", 0),
        ]
        strap_bot = [
            c("wood", 0), c("wood", 3), c("wood", 5), c("yellow", 3),
            c("wood", 3), c("wood", 2), c("wood", 1), c("wood", 0),
        ]
        for dx in range(8):
            px(img, x0 + dx, 10, strap_top[dx])
            px(img, x0 + dx, 11, strap_bot[dx])

        # Front spiral cross-section of rolled blue blanket (y = 14..20)
        spiral_rows = [
            [0, 0, 2, 2, 1, 1, 0, 0],
            [0, 4, 5, 5, 4, 3, 1, 0],
            [0, 5, 1, 1, 1, 4, 2, 0],
            [0, 4, 1, 4, 3, 1, 2, 0],
            [0, 3, 3, 1, 1, 2, 1, 0],
            [0, 2, 3, 3, 2, 2, 1, 0],
        ]
        for ry, row in enumerate(spiral_rows):
            y = 14 + ry
            for dx, s in enumerate(row):
                if not is_left and s == 5 and ry >= 2:
                    s = 4
                px(img, x0 + dx, y, c("blue", s))
        hline(img, x0 + 1, x0 + 6, 20, c("blue", 0))

    draw_blanket_arm(2, True)
    draw_blanket_arm(22, False)

    return img


def draw_campfire_toast_rack():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(107)

    # 1. Ground contact shadow
    hline(img, 8, 23, 27, c("asphalt", 0))
    hline(img, 6, 25, 28, c("asphalt", 1))
    hline(img, 8, 23, 28, c("asphalt", 0))
    hline(img, 3, 9, 29, c("asphalt", 1))
    hline(img, 10, 21, 29, c("asphalt", 1))
    hline(img, 22, 28, 29, c("asphalt", 1))
    hline(img, 4, 6, 29, c("asphalt", 0))
    hline(img, 25, 27, 29, c("asphalt", 0))
    hline(img, 2, 7, 30, c("asphalt", 1))
    hline(img, 24, 29, 30, c("asphalt", 1))

    # Helper to draw one thick pan-loaf bread slice with browned top crust
    def draw_bread_slice(y_top, y_bot):
        for x in range(7, 25):
            if x in (7, 24):
                arch = 2
            elif x in (8, 23, 15, 16):
                arch = 1
            else:
                arch = 0

            y_start = y_top + arch
            ear_bot = y_top + 5

            for y in range(y_start, y_bot + 1):
                in_ear = y <= ear_bot
                x_min = 7 if in_ear else 8
                x_max = 24 if in_ear else 23
                if x < x_min or x > x_max:
                    continue

                # Outer crust perimeter outline
                if x == x_min or x == x_max or y == y_start or y == y_bot:
                    px(img, x, y, c("floorwood", 0))
                    continue
                if in_ear and y == ear_bot and x in (7, 24):
                    px(img, x, y, c("floorwood", 0))
                    continue

                dy = y - y_start
                # Thick 3/4 top-down browned crust top plane (3 interior rows + outline = 4px)
                if dy == 1:
                    if x <= 13:
                        col = c("floorwood", 5)
                    elif x <= 18:
                        col = c("floorwood", 4)
                    else:
                        col = c("floorwood", 3)
                elif dy == 2:
                    if x <= 10:
                        col = c("floorwood", 4)
                    elif x <= 19:
                        # Rich campfire-browned top patches
                        col = c("floorwood", 2 if (x + y_top) % 3 == 0 else 3)
                    else:
                        col = c("floorwood", 2)
                elif dy == 3:
                    if x <= 10:
                        col = c("floorwood", 3)
                    elif x <= 19:
                        col = c("floorwood", 2)
                    else:
                        col = c("floorwood", 1)
                else:
                    # Front cut face of bread slice (side/bottom crust + toasted crumb)
                    if x == x_min + 1:
                        col = c("floorwood", 3 if dy <= 6 else 2)
                    elif x == x_max - 1:
                        col = c("floorwood", 2 if dy <= 5 else 1)
                    elif y == y_bot - 1:
                        col = c("floorwood", 2)
                    else:
                        crumb_dy = dy - 4
                        if crumb_dy == 0:
                            # Browned toast glow directly below top crust
                            col = c("orange", 4) if 12 <= x <= 19 else c("floorwood", 5)
                        elif crumb_dy == 1:
                            if 13 <= x <= 18:
                                col = c("floorwood", 5)
                            elif x <= 16:
                                col = c("yellow", 4)
                            else:
                                col = c("cream", 4)
                        else:
                            # Warm campfire-toasted center gradient & crumb texture
                            dist_center = abs(x - 15.5) + abs(crumb_dy - 3.0) * 1.1
                            if dist_center < 3.2:
                                col = c("yellow", 4) if (x + y) % 2 == 0 else c("floorwood", 5)
                            elif dist_center < 5.0:
                                col = c("cream", 4) if x >= 17 else c("cream", 5)
                            else:
                                col = c("cream", 5 if x <= 15 else 4)
                            if rng.random() < 0.14:
                                col = c("cream", 3 if x >= 14 else 6)
                px(img, x, y, col)

    # Helper for low iron side divider horns/loops
    def draw_iron_divider(y_horn, y_slot):
        # Left horn
        px(img, 4, y_horn, c("kuro", 0))
        for y in range(y_horn + 1, y_horn + 7):
            px(img, 3, y, c("kuro", 0))
            px(img, 4, y, c("kuro", 5 if y <= y_horn + 2 else 4))
            px(img, 5, y, c("kuro", 0 if y < y_slot else 2))
        hline(img, 5, 8, y_slot, c("kuro", 0))
        hline(img, 5, 8, y_slot + 1, c("kuro", 4))
        hline(img, 5, 8, y_slot + 2, c("kuro", 0))

        # Right horn
        px(img, 27, y_horn, c("kuro", 0))
        for y in range(y_horn + 1, y_horn + 7):
            px(img, 26, y, c("kuro", 0 if y < y_slot else 2))
            px(img, 27, y, c("kuro", 4 if y == y_horn + 1 else 3))
            px(img, 28, y, c("kuro", 0))
        hline(img, 23, 26, y_slot, c("kuro", 0))
        hline(img, 23, 26, y_slot + 1, c("kuro", 3))
        hline(img, 23, 26, y_slot + 2, c("kuro", 0))

    # 2. Rear iron rack horns & small rear foot pads (behind Slice 1)
    px(img, 5, 8, c("kuro", 0))
    for y in range(9, 15):
        px(img, 4, y, c("kuro", 0))
        px(img, 5, y, c("kuro", 5 if y == 9 else 3))
        px(img, 6, y, c("kuro", 0))
    rect(img, 4, 15, 6, 16, c("kuro", 0))
    px(img, 5, 15, c("kuro", 2))

    px(img, 26, 8, c("kuro", 0))
    for y in range(9, 15):
        px(img, 25, y, c("kuro", 0))
        px(img, 26, y, c("kuro", 4 if y == 9 else 2))
        px(img, 27, y, c("kuro", 0))
    rect(img, 25, 15, 27, 16, c("kuro", 0))
    px(img, 26, 15, c("kuro", 1))

    # 3. Back bread slice (Slice 1)
    draw_bread_slice(2, 15)

    # 4. Iron divider #2 (between Slice 1 and Slice 2)
    draw_iron_divider(11, 13)

    # 5. Middle bread slice (Slice 2)
    draw_bread_slice(8, 20)

    # 6. Iron divider #3 (between Slice 2 and Slice 3)
    draw_iron_divider(16, 18)

    # 7. Front bread slice (Slice 3)
    draw_bread_slice(14, 25)

    # 8. Low black iron side rails tying dividers together
    for step in range(11):
        ry = 14 + step
        lx = 4 if step < 4 else 5
        rx = 27 if step < 4 else 26
        px(img, lx - 1, ry, c("kuro", 0))
        px(img, lx, ry, c("kuro", 4 if step % 3 != 0 else 5))
        px(img, lx + 1, ry, c("kuro", 2))
        px(img, lx + 2, ry, c("kuro", 0))

        px(img, rx - 2, ry, c("kuro", 0))
        px(img, rx - 1, ry, c("kuro", 3))
        px(img, rx, ry, c("kuro", 1))
        px(img, rx + 1, ry, c("kuro", 0))

    # 9. Front low black iron retention bar, corner horns & short vertical prongs
    # Left & right front corner horns
    px(img, 6, 20, c("kuro", 0))
    for y in range(21, 25):
        px(img, 5, y, c("kuro", 0))
        px(img, 6, y, c("kuro", 6 if y == 21 else 4))
        px(img, 7, y, c("kuro", 0))

    px(img, 25, 20, c("kuro", 0))
    for y in range(21, 25):
        px(img, 24, y, c("kuro", 0))
        px(img, 25, y, c("kuro", 4 if y == 21 else 2))
        px(img, 26, y, c("kuro", 0))

    # Horizontal low front bar (y = 24..26)
    hline(img, 7, 24, 24, c("kuro", 0))
    px(img, 5, 25, c("kuro", 0))
    for x in range(6, 26):
        if x <= 11:
            s = 5
        elif x <= 17:
            s = 4
        elif x <= 22:
            s = 3
        else:
            s = 2
        px(img, x, 25, c("kuro", s))
    px(img, 26, 25, c("kuro", 0))
    hline(img, 5, 26, 26, c("kuro", 0))

    # Two short forged vertical front tines clasping Slice 3
    px(img, 12, 21, c("kuro", 0))
    for y in (22, 23):
        px(img, 11, y, c("kuro", 0))
        px(img, 12, y, c("kuro", 5 if y == 22 else 4))
        px(img, 13, y, c("kuro", 0))
    px(img, 12, 24, c("kuro", 4))

    px(img, 19, 21, c("kuro", 0))
    for y in (22, 23):
        px(img, 18, y, c("kuro", 0))
        px(img, 19, y, c("kuro", 4 if y == 22 else 3))
        px(img, 20, y, c("kuro", 0))
    px(img, 19, 24, c("kuro", 3))

    # 10. Pair of splayed black iron feet facing forward
    # Seamless join at front corners (y=26) splaying down-left and down-right
    # Left splayed foot (x = 3..8, y = 26..30)
    px(img, 5, 26, c("kuro", 0))
    px(img, 6, 26, c("kuro", 5))
    px(img, 7, 26, c("kuro", 3))
    px(img, 8, 26, c("kuro", 0))

    px(img, 4, 27, c("kuro", 0))
    px(img, 5, 27, c("kuro", 5))
    px(img, 6, 27, c("kuro", 3))
    px(img, 7, 27, c("kuro", 1))
    px(img, 8, 27, c("kuro", 0))

    px(img, 3, 28, c("kuro", 0))
    px(img, 4, 28, c("kuro", 6))
    px(img, 5, 28, c("kuro", 4))
    px(img, 6, 28, c("kuro", 2))
    px(img, 7, 28, c("kuro", 0))

    px(img, 2, 29, c("kuro", 0))
    px(img, 3, 29, c("kuro", 4))
    px(img, 4, 29, c("kuro", 3))
    px(img, 5, 29, c("kuro", 1))
    px(img, 6, 29, c("kuro", 0))
    hline(img, 2, 5, 30, c("kuro", 0))

    # Right splayed foot (x = 23..29, y = 26..30)
    px(img, 23, 26, c("kuro", 0))
    px(img, 24, 26, c("kuro", 4))
    px(img, 25, 26, c("kuro", 2))
    px(img, 26, 26, c("kuro", 0))

    px(img, 23, 27, c("kuro", 0))
    px(img, 24, 27, c("kuro", 2))
    px(img, 25, 27, c("kuro", 4))
    px(img, 26, 27, c("kuro", 2))
    px(img, 27, 27, c("kuro", 0))

    px(img, 24, 28, c("kuro", 0))
    px(img, 25, 28, c("kuro", 3))
    px(img, 26, 28, c("kuro", 4))
    px(img, 27, 28, c("kuro", 2))
    px(img, 28, 28, c("kuro", 0))

    px(img, 25, 29, c("kuro", 0))
    px(img, 26, 29, c("kuro", 2))
    px(img, 27, 29, c("kuro", 3))
    px(img, 28, 29, c("kuro", 1))
    px(img, 29, 29, c("kuro", 0))
    hline(img, 26, 29, 30, c("kuro", 0))

    return img


def draw_collapsed_wicker_cradle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft contact shadow along ground (y = 14..15)
    hline(img, 5, 26, 14, c("asphalt", 1))
    hline(img, 8, 23, 14, c("asphalt", 0))
    hline(img, 7, 24, 15, c("asphalt", 1))
    hline(img, 11, 20, 15, c("asphalt", 0))

    # 2. Rear detached curved wooden rocker (upturned scroll ends framing back of basket)
    # Left back rocker tip (x = 1..5, y = 1..5)
    px(img, 2, 1, c("wood", 0))
    px(img, 3, 1, c("wood", 0))
    px(img, 1, 2, c("wood", 0))
    px(img, 2, 2, c("wood", 6))
    px(img, 3, 2, c("wood", 5))
    px(img, 4, 2, c("wood", 0))
    px(img, 1, 3, c("wood", 0))
    px(img, 2, 3, c("wood", 5))
    px(img, 3, 3, c("wood", 4))
    px(img, 4, 3, c("wood", 0))
    px(img, 2, 4, c("wood", 0))
    px(img, 3, 4, c("wood", 5))
    px(img, 4, 4, c("wood", 3))
    px(img, 5, 4, c("wood", 0))
    px(img, 3, 5, c("wood", 0))
    px(img, 4, 5, c("wood", 4))
    px(img, 4, 6, c("wood", 0))

    # Right back rocker tip (x = 26..30, y = 1..5)
    px(img, 28, 1, c("wood", 0))
    px(img, 29, 1, c("wood", 0))
    px(img, 27, 2, c("wood", 0))
    px(img, 28, 2, c("wood", 5))
    px(img, 29, 2, c("wood", 3))
    px(img, 30, 2, c("wood", 0))
    px(img, 27, 3, c("wood", 0))
    px(img, 28, 3, c("wood", 4))
    px(img, 29, 3, c("wood", 2))
    px(img, 30, 3, c("wood", 0))
    px(img, 26, 4, c("wood", 0))
    px(img, 27, 4, c("wood", 4))
    px(img, 28, 4, c("wood", 2))
    px(img, 29, 4, c("wood", 0))
    px(img, 27, 5, c("wood", 2))
    px(img, 28, 5, c("wood", 0))
    px(img, 27, 6, c("wood", 0))

    # 3. Shallow oval woven wicker baby basket (x = 5..26, y = 1..12)
    # Back rim outline & braided back rim
    hline(img, 9, 22, 1, c("cedar", 0))
    px(img, 7, 2, c("cedar", 0))
    px(img, 8, 2, c("cedar", 0))
    for x in range(9, 23):
        s = (6 if x % 2 == 0 else 5) if x <= 16 else (5 if x % 2 == 0 else 4)
        px(img, x, 2, c("cedar", s))
    px(img, 23, 2, c("cedar", 0))
    px(img, 24, 2, c("cedar", 0))

    # Side rims & yellow interior cradle bedding (y = 3..6, ~43% top plane)
    px(img, 6, 3, c("cedar", 0))
    px(img, 7, 3, c("cedar", 6))
    px(img, 8, 3, c("cedar", 5))
    for x in range(9, 23):
        # Back-left interior rim shadow vs lit right-interior yellow bedding
        px(img, x, 3, c("yellow", 2 if x <= 14 else 3))
    px(img, 23, 3, c("cedar", 4))
    px(img, 24, 3, c("cedar", 3))
    px(img, 25, 3, c("cedar", 0))

    for y in (4, 5):
        px(img, 5, y, c("cedar", 0))
        px(img, 6, y, c("cedar", 6 if y == 4 else 5))
        for x in range(7, 25):
            if x == 7:
                col = c("yellow", 3 if y == 4 else 2)
            elif 8 <= x <= 12:
                # Plump baby pillow fold on left side of interior
                col = c("yellow", 5 if y == 4 else 4)
            elif x == 13:
                col = c("yellow", 2)
            elif 14 <= x <= 20:
                col = c("yellow", 5 if (x in (16, 17, 18)) else 4)
            else:
                col = c("yellow", 3)
            px(img, x, y, col)
        px(img, 25, y, c("cedar", 4 if y == 4 else 3))
        px(img, 26, y, c("cedar", 0))

    # Front rim transition (y = 6..7)
    px(img, 5, 6, c("cedar", 0))
    px(img, 6, 6, c("cedar", 6))
    for x in range(7, 11):
        px(img, x, 6, c("cedar", 2))
    for x in range(21, 25):
        px(img, x, 6, c("cedar", 1))
    px(img, 25, 6, c("cedar", 3))
    px(img, 26, 6, c("cedar", 0))

    px(img, 5, 7, c("cedar", 0))
    for x in range(6, 11):
        px(img, x, 7, c("cedar", 6 if x % 2 == 0 else 5))
    for x in range(21, 26):
        px(img, x, 7, c("cedar", 4 if x % 2 == 0 else 3))
    px(img, 26, 7, c("cedar", 0))

    # Front shallow woven wicker wall (y = 8..12)
    row_spans = {8: (6, 25), 9: (6, 25), 10: (6, 25), 11: (7, 24)}
    for y, (x1, x2) in row_spans.items():
        px(img, x1, y, c("cedar", 0))
        px(img, x2, y, c("cedar", 0))
        for x in range(x1 + 1, x2):
            even = (x + y) % 2 == 0
            if x <= 10:
                s = (5 if even else 3) if y >= 9 else (4 if even else 2)
            elif x <= 20:
                s = 4 if even else 2
                if y == 11 and 12 <= x <= 19:
                    s = 2 if even else 1
            else:
                s = (3 if even else 2) if y >= 9 else (2 if even else 1)
                if x >= 23:
                    s = 2 if even else 1
            px(img, x, y, c("cedar", s))
    hline(img, 8, 23, 12, c("cedar", 0))

    # 4. Folded yellow lining draped visibly over the front rim (x = 11..20, y = 6..10)
    # y = 6: top rollover over front wicker rim
    px(img, 11, 6, c("yellow", 0))
    for x in range(12, 17):
        px(img, x, 6, c("yellow", 5))
    for x in range(17, 20):
        px(img, x, 6, c("yellow", 4))
    px(img, 20, 6, c("yellow", 0))

    # y = 7: upper front drape with pleat
    px(img, 11, 7, c("yellow", 0))
    for x in (12, 13, 14):
        px(img, x, 7, c("yellow", 5))
    px(img, 15, 7, c("yellow", 4))
    px(img, 16, 7, c("yellow", 3))
    px(img, 17, 7, c("yellow", 4))
    px(img, 18, 7, c("yellow", 4))
    px(img, 19, 7, c("yellow", 3))
    px(img, 20, 7, c("yellow", 0))

    # y = 8: mid drape
    px(img, 11, 8, c("yellow", 0))
    for x in (12, 13, 14):
        px(img, x, 8, c("yellow", 4))
    px(img, 15, 8, c("yellow", 3))
    px(img, 16, 8, c("yellow", 4))
    px(img, 17, 8, c("yellow", 3))
    px(img, 18, 8, c("yellow", 3))
    px(img, 19, 8, c("yellow", 2))
    px(img, 20, 8, c("yellow", 0))
    px(img, 21, 8, c("cedar", 1))

    # y = 9..10: natural angled bottom fold edge & crisp yellow[0] outline
    px(img, 11, 9, c("yellow", 0))
    for x in (12, 13, 14):
        px(img, x, 9, c("yellow", 3))
    for x in (15, 16, 17):
        px(img, x, 9, c("yellow", 2))
    px(img, 18, 9, c("yellow", 1))
    px(img, 19, 9, c("yellow", 0))
    px(img, 20, 9, c("cedar", 1))
    hline(img, 12, 18, 10, c("yellow", 0))
    px(img, 19, 10, c("cedar", 1))

    # 5. Front detached curved wooden rocker cradling the shallow basket (x = 1..30, y = 7..14)
    # Left upturned rocker curve (x = 1..9)
    px(img, 2, 7, c("wood", 0))
    px(img, 3, 7, c("wood", 0))

    px(img, 1, 8, c("wood", 0))
    px(img, 2, 8, c("wood", 6))
    px(img, 3, 8, c("wood", 5))
    px(img, 4, 8, c("wood", 0))

    px(img, 1, 9, c("wood", 0))
    px(img, 2, 9, c("wood", 5))
    px(img, 3, 9, c("wood", 4))
    px(img, 4, 9, c("wood", 0))

    px(img, 2, 10, c("wood", 0))
    px(img, 3, 10, c("wood", 5))
    px(img, 4, 10, c("wood", 4))
    px(img, 5, 10, c("wood", 0))

    px(img, 3, 11, c("wood", 0))
    px(img, 4, 11, c("wood", 5))
    px(img, 5, 11, c("wood", 4))
    px(img, 6, 11, c("wood", 0))
    px(img, 7, 11, c("wood", 0))

    px(img, 4, 12, c("wood", 0))
    px(img, 5, 12, c("wood", 0))
    px(img, 6, 12, c("wood", 5))
    px(img, 7, 12, c("wood", 5))
    px(img, 8, 12, c("wood", 0))
    px(img, 9, 12, c("wood", 0))

    px(img, 6, 13, c("wood", 0))
    px(img, 7, 13, c("wood", 0))
    px(img, 8, 13, c("wood", 5))
    px(img, 9, 13, c("wood", 5))

    # Center low sweeping rocker base with detached mortise notches (x = 10..21)
    hline(img, 10, 21, 12, c("wood", 0))
    px(img, 10, 13, c("wood", 1))  # detached mortise notch
    for x in range(11, 16):
        px(img, x, 13, c("wood", 5))
    for x in range(16, 20):
        px(img, x, 13, c("wood", 4))
    px(img, 20, 13, c("wood", 3))
    px(img, 21, 13, c("wood", 1))  # detached mortise notch
    hline(img, 8, 23, 14, c("wood", 0))

    # Right upturned rocker curve (x = 22..30)
    px(img, 22, 12, c("wood", 0))
    px(img, 23, 12, c("wood", 0))
    px(img, 24, 12, c("wood", 4))
    px(img, 25, 12, c("wood", 3))
    px(img, 26, 12, c("wood", 0))
    px(img, 27, 12, c("wood", 0))

    px(img, 22, 13, c("wood", 3))
    px(img, 23, 13, c("wood", 2))
    px(img, 24, 13, c("wood", 0))
    px(img, 25, 13, c("wood", 0))

    px(img, 24, 11, c("wood", 0))
    px(img, 25, 11, c("wood", 0))
    px(img, 26, 11, c("wood", 4))
    px(img, 27, 11, c("wood", 2))
    px(img, 28, 11, c("wood", 0))

    px(img, 26, 10, c("wood", 0))
    px(img, 27, 10, c("wood", 4))
    px(img, 28, 10, c("wood", 2))
    px(img, 29, 10, c("wood", 0))

    px(img, 27, 9, c("wood", 0))
    px(img, 28, 9, c("wood", 4))
    px(img, 29, 9, c("wood", 2))
    px(img, 30, 9, c("wood", 0))

    px(img, 27, 8, c("wood", 0))
    px(img, 28, 8, c("wood", 5))
    px(img, 29, 8, c("wood", 3))
    px(img, 30, 8, c("wood", 0))

    px(img, 28, 7, c("wood", 0))
    px(img, 29, 7, c("wood", 0))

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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-bedroll-sling-chair", (32, 32), draw_bedroll_sling_chair()),
        ("fa-campfire-toast-rack", (32, 32), draw_campfire_toast_rack()),
        ("fa-collapsed-wicker-cradle", (32, 16), draw_collapsed_wicker_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()