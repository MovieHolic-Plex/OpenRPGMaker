import sys
import os
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw

PALETTE_RAW = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_RAW.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put_px(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put_px(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put_px(img, x, y, col)


def fill_ellipse_exact(img, cx, cy, rx, ry, col):
    if rx <= 0 or ry <= 0:
        return
    for y in range(int(math.floor(cy - ry - 1)), int(math.ceil(cy + ry + 1)) + 1):
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 1)) + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put_px(img, x, y, col)


def draw_copper_bowl(img, cx, rim_cy, rim_rx, rim_ry, depth, water_level=True):
    """Draws a 3/4 top-down green copper bowl with open rim, interior water, and patinated shading."""
    cop = PAL["teal"]
    pat = PAL["midori"]
    wat = PAL["glass"]

    # Bowl exterior body below rim_cy down to rim_cy + depth
    for dy in range(0, depth + 1):
        y = int(round(rim_cy + dy))
        t = dy / max(1, depth)
        cur_rx = rim_rx * math.sqrt(max(0.08, 1.0 - (t ** 1.65) * 0.78))
        x_left = int(round(cx - cur_rx))
        x_right = int(round(cx + cur_rx))
        if x_right < x_left:
            continue
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right or dy == depth:
                put_px(img, x, y, cop[0])
            else:
                nx = (x - cx) / max(1.0, cur_rx)
                light = -nx * 0.65 - t * 0.45
                if light > 0.30:
                    c = cop[4]
                elif light > 0.05:
                    c = cop[3]
                elif light > -0.22:
                    c = cop[2]
                elif light > -0.48:
                    c = cop[1]
                else:
                    c = pat[1]
                if ((x * 7 + y * 13) % 11 == 0) and nx < 0.2 and dy < depth - 1:
                    c = pat[5] if light > 0 else pat[3]
                put_px(img, x, y, c)

    # Bowl rim outer outline ellipse
    for y in range(int(rim_cy - rim_ry - 1), int(rim_cy + rim_ry + 2)):
        for x in range(int(cx - rim_rx - 1), int(cx + rim_rx + 2)):
            dx = (x - cx) / rim_rx
            dy = (y - rim_cy) / rim_ry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                in_dx = (x - cx) / max(1.0, rim_rx - 1.5)
                in_dy = (y - (rim_cy + 0.2)) / max(1.0, rim_ry - 1.1)
                in_d2 = in_dx * in_dx + in_dy * in_dy
                if in_d2 > 1.0:
                    edge_dx = (x - cx) / (rim_rx - 0.75)
                    edge_dy = (y - rim_cy) / (rim_ry - 0.75)
                    if edge_dx * edge_dx + edge_dy * edge_dy > 1.0:
                        put_px(img, x, y, cop[0])
                    else:
                        if dx + dy < -0.25:
                            put_px(img, x, y, cop[5])
                        elif dx + dy < 0.35:
                            put_px(img, x, y, cop[4])
                        else:
                            put_px(img, x, y, cop[2])
                else:
                    if not water_level:
                        put_px(img, x, y, cop[1] if dy < 0 else cop[2])
                    else:
                        if y <= rim_cy - rim_ry + 2.0:
                            put_px(img, x, y, cop[1] if dx < 0 else cop[2])
                        else:
                            if dy < -0.15 and dx < 0.1:
                                put_px(img, x, y, wat[3])
                            elif dy > 0.2 and dx > -0.2:
                                put_px(img, x, y, wat[5])
                            else:
                                put_px(img, x, y, wat[4])

    if water_level:
        put_px(img, int(cx - rim_rx * 0.35), int(rim_cy + 0.5), wat[6])
        put_px(img, int(cx - rim_rx * 0.35) + 1, int(rim_cy + 0.5), wat[5])
    put_px(img, int(cx - rim_rx * 0.55), int(rim_cy + rim_ry * 0.55), cop[5])


def draw_oak_block(img, x0, x1, top_y, top_h, front_h, wood_ramp):
    """Draws a 3/4 top-down oak platform step with visible top plane and front depth face."""
    bot_top = top_y + top_h - 1
    bot_front = bot_top + front_h

    # Top plane (visible 3/4 surface)
    for y in range(top_y, bot_top + 1):
        inset = 1 if (top_h >= 4 and y == top_y) else 0
        lx = x0 + inset
        rx = x1 - inset
        for x in range(lx, rx + 1):
            if y == top_y or x == lx or x == rx:
                put_px(img, x, y, wood_ramp[0])
            elif y == bot_top:
                c = wood_ramp[6] if x < (lx + rx) // 2 + 3 else wood_ramp[5]
                put_px(img, x, y, c)
            else:
                nx = (x - lx) / max(1, rx - lx)
                c = wood_ramp[5] if nx < 0.55 else wood_ramp[4]
                if (x + y * 3) % 7 == 0:
                    c = wood_ramp[6] if nx < 0.4 else wood_ramp[3]
                put_px(img, x, y, c)

    # Front vertical face
    for y in range(bot_top + 1, bot_front + 1):
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == bot_front:
                put_px(img, x, y, wood_ramp[0])
            else:
                nx = (x - x0) / max(1, x1 - x0)
                if y == bot_top + 1:
                    c = wood_ramp[3] if nx < 0.65 else wood_ramp[2]
                else:
                    if nx < 0.25:
                        c = wood_ramp[4]
                    elif nx < 0.72:
                        c = wood_ramp[3]
                    else:
                        c = wood_ramp[2]
                    if (x + y * 5) % 8 == 0:
                        c = wood_ramp[2] if nx < 0.7 else wood_ramp[1]
                put_px(img, x, y, c)


def make_water_clock():
    """fa-temple-water-clock: 32x48 px.
    Two green copper bowls sit one above the other on a stepped oak stand,
    with a short spout projecting from the upper bowl over the lower bowl's open rim.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    wood = PAL["wood"]
    cop = PAL["teal"]
    wat = PAL["glass"]
    shad = PAL["ink"]

    # 1. Soft opaque contact shadow on the ground at bottom (y=43..46)
    fill_ellipse_exact(img, 15.5, 44.5, 14.2, 2.4, shad[1])
    fill_ellipse_exact(img, 15.5, 44.2, 12.8, 1.8, shad[0])

    # 2. Stepped Oak Stand
    draw_oak_block(img, 2, 29, top_y=34, top_h=5, front_h=6, wood_ramp=wood)
    draw_oak_block(img, 3, 17, top_y=25, top_h=4, front_h=7, wood_ramp=wood)
    hline(img, 18, 20, 35, wood[2])
    hline(img, 18, 19, 36, wood[2])

    draw_oak_block(img, 4, 16, top_y=15, top_h=4, front_h=8, wood_ramp=wood)
    vline(img, 6, 20, 25, wood[2])
    vline(img, 14, 20, 25, wood[1])
    vline(img, 5, 30, 34, wood[2])
    vline(img, 15, 30, 34, wood[1])
    put_px(img, 6, 41, wood[1])
    put_px(img, 16, 41, wood[1])
    put_px(img, 25, 41, wood[1])

    # 3. Lower green copper bowl sitting on the right step of the oak stand
    fill_ellipse_exact(img, 21.0, 35.5, 6.5, 1.8, wood[1])
    draw_copper_bowl(img, cx=21.0, rim_cy=25.5, rim_rx=8.2, rim_ry=4.0, depth=10, water_level=True)

    hline(img, 17, 25, 35, cop[1])
    hline(img, 18, 24, 35, cop[2])
    put_px(img, 16, 35, cop[0])
    put_px(img, 26, 35, cop[0])
    hline(img, 17, 25, 36, cop[0])

    # 4. Upper green copper bowl sitting on the top oak step (left/upper)
    fill_ellipse_exact(img, 10.0, 16.8, 5.2, 1.4, wood[1])
    draw_copper_bowl(img, cx=10.0, rim_cy=7.5, rim_rx=7.2, rim_ry=3.6, depth=9, water_level=True)

    hline(img, 7, 13, 16, cop[2])
    put_px(img, 6, 16, cop[0])
    put_px(img, 14, 16, cop[0])
    hline(img, 7, 13, 17, cop[0])

    # 5. Short copper spout projecting rightwards from the upper bowl over the lower bowl's open rim
    vline(img, 16, 9, 13, cop[0])
    put_px(img, 16, 10, cop[3])
    put_px(img, 16, 11, cop[2])
    hline(img, 17, 20, 9, cop[0])
    put_px(img, 21, 10, cop[0])
    put_px(img, 17, 10, cop[5])
    put_px(img, 18, 10, cop[4])
    put_px(img, 19, 10, cop[4])
    put_px(img, 20, 10, wat[4])
    put_px(img, 17, 11, cop[3])
    put_px(img, 18, 11, cop[3])
    put_px(img, 19, 11, cop[2])
    put_px(img, 20, 11, cop[3])
    put_px(img, 21, 11, wat[5])
    hline(img, 17, 19, 12, cop[0])
    put_px(img, 20, 12, cop[0])

    # 6. Thin water trickle / droplets falling straight down from spout tip into lower bowl's open water
    vline(img, 21, 12, 17, wat[5])
    put_px(img, 21, 13, wat[6])
    put_px(img, 21, 16, wat[4])
    put_px(img, 21, 19, wat[6])
    put_px(img, 21, 20, wat[4])
    put_px(img, 21, 22, wat[6])
    put_px(img, 21, 24, wat[5])

    # Concentric ripple ring around impact point inside lower bowl water
    hline(img, 19, 23, 25, wat[5])
    hline(img, 19, 23, 27, wat[5])
    put_px(img, 18, 26, wat[6])
    put_px(img, 24, 26, wat[5])
    put_px(img, 21, 26, wat[6])

    return img


def make_moon_boat_lamp():
    """fa-temple-moon-boat-lamp: 32x16 px.
    A shallow brass lamp rests on a broad oval foot with both ends curled high
    like a crescent boat and a single flame at the higher prow.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    brass = PAL["yellow"]
    gold_warm = PAL["orange"]
    oil = PAL["cha"]
    flame_y = PAL["yellow"]
    flame_o = PAL["orange"]
    flame_w = PAL["cream"]
    shad = PAL["ink"]

    # 1. Ground contact shadow under broad oval foot (y=13..15)
    fill_ellipse_exact(img, 16.0, 14.0, 11.5, 1.4, shad[1])
    fill_ellipse_exact(img, 16.0, 13.8, 9.8, 1.1, shad[0])

    # 2. Broad oval brass foot in 3/4 view (cx=16, y=11..14, rx=8.5)
    hline(img, 8, 24, 14, brass[0])
    put_px(img, 7, 13, brass[0])
    put_px(img, 25, 13, brass[0])
    hline(img, 8, 24, 13, brass[2])
    hline(img, 8, 12, 13, brass[4])
    hline(img, 13, 18, 13, brass[3])
    hline(img, 19, 22, 13, brass[2])
    hline(img, 23, 24, 13, brass[1])
    hline(img, 8, 24, 12, brass[3])
    hline(img, 9, 14, 12, brass[5])
    put_px(img, 7, 12, brass[0])
    put_px(img, 25, 12, brass[0])
    hline(img, 9, 23, 11, brass[0])
    hline(img, 12, 20, 12, brass[1])
    hline(img, 13, 17, 12, brass[2])

    # 3. Shallow crescent boat lamp body (3/4 top-down view)
    back_rim = {
        5: 5, 6: 6, 7: 6, 8: 6, 9: 6, 10: 6, 11: 6, 12: 6, 13: 6,
        14: 6, 15: 6, 16: 6, 17: 6, 18: 6, 19: 6, 20: 6, 21: 6,
        22: 6, 23: 6, 24: 6, 25: 6, 26: 6,
    }
    front_rim = {
        5: 7, 6: 8, 7: 8, 8: 9, 9: 9, 10: 9, 11: 9, 12: 9, 13: 9,
        14: 9, 15: 9, 16: 9, 17: 9, 18: 9, 19: 9, 20: 9, 21: 9,
        22: 9, 23: 9, 24: 8, 25: 8, 26: 7,
    }
    hull_bot = {
        5: 8, 6: 9, 7: 10, 8: 10, 9: 11, 10: 11, 11: 11, 12: 11, 13: 11,
        14: 11, 15: 11, 16: 11, 17: 11, 18: 11, 19: 11, 20: 11, 21: 11,
        22: 11, 23: 10, 24: 10, 25: 9, 26: 8,
    }

    for x in range(5, 27):
        by = back_rim[x]
        fy = front_rim[x]
        hy = hull_bot[x]

        put_px(img, x, by, brass[0])

        for y in range(by + 1, fy):
            if 8 <= x <= 23:
                if x < 12:
                    put_px(img, x, y, flame_o[4] if y == fy - 1 else oil[5])
                elif x < 19:
                    put_px(img, x, y, oil[4] if y == by + 1 else oil[5])
                else:
                    put_px(img, x, y, oil[3])
            else:
                put_px(img, x, y, brass[3] if x < 16 else brass[2])

        if x < 13:
            put_px(img, x, fy, brass[5])
        elif x < 21:
            put_px(img, x, fy, brass[4])
        else:
            put_px(img, x, fy, brass[3])

        for y in range(fy + 1, hy):
            if x < 11:
                put_px(img, x, y, brass[4])
            elif x < 18:
                put_px(img, x, y, brass[3])
            elif x < 23:
                put_px(img, x, y, brass[2])
            else:
                put_px(img, x, y, brass[1])

        put_px(img, x, hy, brass[0])

    put_px(img, 13, 10, brass[2])
    put_px(img, 16, 10, brass[2])
    put_px(img, 19, 10, brass[1])

    # 4. Left Higher Prow curled high like a crescent boat (x=2..6, y=3..8)
    prow_pixels = [
        (4, 8, brass[0]), (3, 7, brass[0]), (2, 6, brass[0]), (2, 5, brass[0]),
        (2, 4, brass[0]), (3, 3, brass[0]), (4, 3, brass[0]), (5, 3, brass[0]),
        (6, 4, brass[0]), (6, 5, brass[0]),
        (4, 7, brass[4]), (3, 6, brass[5]), (3, 5, brass[5]), (3, 4, brass[5]),
        (4, 4, brass[5]), (5, 4, brass[4]),
        (4, 6, brass[4]), (5, 6, brass[3]), (5, 7, brass[3]),
    ]
    for px, py, col in prow_pixels:
        put_px(img, px, py, col)

    # 5. Right Stern curled high like a crescent boat, slightly lower than the higher left prow
    stern_pixels = [
        (27, 8, brass[0]), (28, 7, brass[0]), (29, 6, brass[0]), (29, 5, brass[0]),
        (28, 4, brass[0]), (27, 4, brass[0]), (26, 4, brass[0]), (25, 5, brass[0]),
        (27, 7, brass[2]), (28, 6, brass[2]), (28, 5, brass[3]),
        (27, 5, brass[4]), (26, 5, brass[3]),
        (27, 6, brass[1]), (26, 6, brass[2]), (26, 7, brass[2]),
    ]
    for px, py, col in stern_pixels:
        put_px(img, px, py, col)

    # 6. Single bright flame burning at the higher prow wick spout (x=5..8, y=0..6)
    put_px(img, 6, 6, gold_warm[1])
    put_px(img, 7, 6, oil[1])

    flame_pixels = [
        (6, 0, flame_o[2]),
        (5, 1, flame_o[2]), (7, 1, flame_o[2]),
        (5, 2, flame_o[3]), (8, 2, flame_o[2]),
        (5, 3, flame_o[3]), (8, 3, flame_o[3]),
        (5, 4, flame_o[3]), (8, 4, flame_o[2]),
        (6, 5, flame_o[3]), (7, 5, flame_o[2]),
        (6, 1, flame_y[4]),
        (6, 2, flame_y[5]), (7, 2, flame_o[4]),
        (7, 3, flame_y[4]),
        (7, 4, flame_o[4]),
        (6, 3, flame_w[6]),
        (6, 4, flame_y[5]),
    ]
    for px, py, col in flame_pixels:
        put_px(img, px, py, col)

    put_px(img, 4, 5, flame_y[5])
    put_px(img, 8, 7, flame_y[4])
    put_px(img, 9, 7, flame_o[4])
    put_px(img, 10, 7, oil[6])

    return img


def make_rice_sheaf_offering():
    """fa-temple-rice-sheaf-offering: 32x32 px.
    A sheaf of golden rice fans outward from a tight red sash,
    with the cut stalks standing in a shallow black lacquer dish on the ground.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    random.seed(2026)

    lacq = PAL["kuro"]
    straw = PAL["straw"]
    gold = PAL["yellow"]
    warm = PAL["orange"]
    sash = PAL["red"]
    shad = PAL["ink"]

    # 1. Soft opaque contact shadow under the shallow black lacquer dish (y=28..30)
    fill_ellipse_exact(img, 15.5, 28.8, 12.2, 2.2, shad[1])
    fill_ellipse_exact(img, 15.5, 28.5, 10.6, 1.7, shad[0])

    # 2. Shallow black lacquer dish on the ground (3/4 top-down view, y=21..29, x=4..27)
    hline(img, 9, 22, 29, lacq[0])
    hline(img, 8, 23, 28, lacq[1])
    hline(img, 10, 15, 28, lacq[2])

    for y, rx in [(25, 11.5), (26, 10.8), (27, 9.2)]:
        xl = int(round(15.5 - rx))
        xr = int(round(15.5 + rx))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or (y == 27 and (x <= xl + 1 or x >= xr - 1)):
                put_px(img, x, y, lacq[0])
            else:
                nx = (x - 15.5) / rx
                if y == 26 and -0.65 <= nx <= -0.25:
                    put_px(img, x, y, lacq[5])
                elif -0.75 <= nx <= -0.10:
                    put_px(img, x, y, lacq[3])
                elif nx < 0.35:
                    put_px(img, x, y, lacq[2])
                else:
                    put_px(img, x, y, lacq[1])

    for y in range(21, 28):
        for x in range(3, 29):
            dx = (x - 15.5) / 11.5
            dy = (y - 24.2) / 3.3
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                in_dx = (x - 15.5) / 10.1
                in_dy = (y - 24.3) / 2.3
                in_d2 = in_dx * in_dx + in_dy * in_dy
                if in_d2 > 1.0:
                    out_dx = (x - 15.5) / 10.8
                    out_dy = (y - 24.2) / 2.8
                    if out_dx * out_dx + out_dy * out_dy > 1.0:
                        put_px(img, x, y, lacq[0])
                    else:
                        if dx + dy < -0.2:
                            put_px(img, x, y, lacq[5])
                        elif dy > 0.3 and dx < 0.1:
                            put_px(img, x, y, lacq[4])
                        else:
                            put_px(img, x, y, lacq[2])
                else:
                    if dx < -0.2 and dy > 0:
                        put_px(img, x, y, lacq[2])
                    else:
                        put_px(img, x, y, lacq[1])

    put_px(img, 7, 25, lacq[6])
    put_px(img, 8, 25, lacq[5])

    # 3. Cut rice stalks standing upright/slightly splayed in the dish
    fill_ellipse_exact(img, 15.8, 24.6, 5.8, 1.4, lacq[0])

    stalk_columns = [
        (10, 12, 24, 1),
        (11, 12, 25, 2),
        (12, 13, 25, 4),
        (13, 13, 25, 5),
        (14, 14, 26, 3),
        (15, 15, 26, 4),
        (16, 16, 26, 3),
        (17, 16, 26, 2),
        (18, 17, 25, 3),
        (19, 18, 25, 2),
        (20, 18, 25, 1),
        (21, 19, 24, 1),
    ]
    for y in range(19, 25):
        lx = 11 if y < 22 else 10
        rx = 20 if y < 22 else 21
        put_px(img, lx - 1, y, straw[0])
        put_px(img, rx + 1, y, straw[0])

    for bx, tx, by_end, shade_idx in stalk_columns:
        steps = max(1, by_end - 18)
        for i in range(steps + 1):
            y = 18 + i
            x = int(round(tx + (bx - tx) * (i / steps)))
            if y == by_end:
                put_px(img, x, y, straw[0])
                if 12 <= bx <= 19:
                    put_px(img, x, y - 1, straw[min(5, shade_idx + 1)])
            else:
                c_idx = max(1, shade_idx - 1) if y == 19 else shade_idx
                put_px(img, x, y, straw[c_idx])

    for cx_cut, cy_cut, c_col in [
        (11, 24, straw[3]), (13, 25, straw[5]), (15, 25, straw[4]),
        (17, 25, straw[3]), (19, 24, straw[2]),
    ]:
        put_px(img, cx_cut, cy_cut, c_col)
        put_px(img, cx_cut, cy_cut + 1, straw[0])

    # 4. Sheaf of golden rice fanning outward above the tight red sash (y=2..16, x=2..29)
    def draw_panicle(x_end, y_peak, x_tip, y_tip, layer="mid"):
        steps = 22
        x0, y0 = 15.5, 16.0
        pts = []
        for s in range(steps + 1):
            t = s / steps
            bx = (1 - t) ** 2 * x0 + 2 * (1 - t) * t * x_end + t ** 2 * x_tip
            by = (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y_peak + t ** 2 * y_tip
            pts.append((int(round(bx)), int(round(by)), t))

        for px, py, t in pts:
            is_left = px <= 16
            if t < 0.28:
                c = gold[2] if layer == "back" else (gold[4] if is_left else gold[3])
                put_px(img, px, py, c)
            else:
                if layer == "back":
                    base_c = warm[2] if not is_left else gold[2]
                    hi_c = gold[3]
                    out_c = gold[0]
                elif layer == "mid":
                    base_c = gold[3] if is_left else warm[3]
                    hi_c = gold[4] if is_left else gold[3]
                    out_c = gold[0]
                else:
                    base_c = gold[4] if is_left else gold[3]
                    hi_c = gold[5] if is_left else gold[4]
                    out_c = gold[0]

                for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    qx, qy = px + ox, py + oy
                    if 0 <= qx < 32 and 0 <= qy < 32:
                        if img.getpixel((qx, qy))[3] == 0:
                            put_px(img, qx, qy, out_c)

                put_px(img, px, py, hi_c if (px + py) % 2 == 0 else base_c)
                if 0.40 <= t <= 0.85:
                    side_x = px - 1 if px < 15 else px + 1
                    put_px(img, side_x, py, hi_c if is_left else base_c)
                    for ox, oy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                        qx, qy = side_x + ox, py + oy
                        if 0 <= qx < 32 and 0 <= qy < 32 and img.getpixel((qx, qy))[3] == 0:
                            put_px(img, qx, qy, out_c)

    back_panicles = [
        (7, 5, 2, 11),
        (10, 2, 5, 6),
        (13, 1, 11, 3),
        (16, 1, 16, 2),
        (19, 1, 21, 3),
        (22, 2, 27, 6),
        (25, 5, 29, 11),
    ]
    for xe, yp, xt, yt in back_panicles:
        draw_panicle(xe, yp, xt, yt, layer="back")

    mid_panicles = [
        (6, 8, 2, 14),
        (8, 5, 3, 9),
        (11, 3, 7, 5),
        (14, 2, 12, 3),
        (17, 2, 19, 3),
        (20, 3, 24, 5),
        (23, 5, 28, 9),
        (25, 8, 29, 14),
    ]
    for xe, yp, xt, yt in mid_panicles:
        draw_panicle(xe, yp, xt, yt, layer="mid")

    front_panicles = [
        (8, 7, 4, 12),
        (11, 4, 8, 7),
        (14, 3, 13, 5),
        (17, 3, 18, 5),
        (20, 4, 23, 7),
        (23, 7, 27, 12),
    ]
    for xe, yp, xt, yt in front_panicles:
        draw_panicle(xe, yp, xt, yt, layer="front")

    grain_highlights = [
        (6, 8), (8, 6), (10, 4), (12, 3), (14, 3), (16, 3), (18, 4),
        (5, 11), (9, 8), (12, 6), (15, 6), (11, 10), (14, 9), (17, 7), (20, 6),
    ]
    for gx, gy in grain_highlights:
        put_px(img, gx, gy, gold[5])
        if gx < 16 and img.getpixel((gx + 1, gy + 1))[3] == 255:
            put_px(img, gx + 1, gy + 1, warm[3])

    grain_shadows = [
        (23, 8), (25, 10), (27, 12), (21, 10), (19, 12), (24, 6), (26, 8),
    ]
    for gx, gy in grain_shadows:
        if img.getpixel((gx, gy))[3] == 255:
            put_px(img, gx, gy, warm[2])

    # 5. Tight red sash cinching the narrow waist of the sheaf (x=10..21, y=15..19)
    put_px(img, 11, 15, sash[0])
    hline(img, 12, 19, 15, sash[0])
    put_px(img, 20, 15, sash[0])

    put_px(img, 10, 16, sash[0])
    put_px(img, 11, 16, sash[4])
    put_px(img, 12, 16, sash[5])
    put_px(img, 13, 16, sash[4])
    hline(img, 14, 17, 16, sash[3])
    hline(img, 18, 19, 16, sash[2])
    put_px(img, 20, 16, sash[1])
    put_px(img, 21, 16, sash[0])

    put_px(img, 10, 17, sash[0])
    put_px(img, 11, 17, sash[3])
    hline(img, 12, 14, 17, sash[4])
    hline(img, 15, 17, 17, sash[3])
    hline(img, 18, 19, 17, sash[2])
    put_px(img, 20, 17, sash[1])
    put_px(img, 21, 17, sash[0])

    put_px(img, 10, 18, sash[0])
    hline(img, 11, 13, 18, sash[2])
    hline(img, 14, 17, 18, sash[2])
    hline(img, 18, 20, 18, sash[1])
    put_px(img, 21, 18, sash[0])

    hline(img, 11, 20, 19, sash[0])

    put_px(img, 15, 16, sash[5])
    put_px(img, 16, 16, sash[4])
    put_px(img, 15, 17, sash[4])
    put_px(img, 16, 17, sash[3])
    put_px(img, 17, 17, sash[1])
    put_px(img, 14, 17, sash[1])

    put_px(img, 14, 19, sash[3])
    put_px(img, 14, 20, sash[4])
    put_px(img, 13, 20, sash[0])
    put_px(img, 15, 20, sash[0])
    put_px(img, 14, 21, sash[0])

    put_px(img, 17, 19, sash[2])
    put_px(img, 17, 20, sash[3])
    put_px(img, 18, 21, sash[2])
    put_px(img, 16, 20, sash[0])
    put_px(img, 18, 20, sash[0])
    put_px(img, 17, 21, sash[0])
    put_px(img, 19, 21, sash[0])
    put_px(img, 18, 22, sash[0])

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    pixels = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-temple-water-clock", (32, 48), make_water_clock()),
        ("fa-temple-moon-boat-lamp", (32, 16), make_moon_boat_lamp()),
        ("fa-temple-rice-sheaf-offering", (32, 32), make_rice_sheaf_offering()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()