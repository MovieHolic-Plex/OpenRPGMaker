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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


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


def draw_region(img, coords, fill_fn, outline_col):
    w, h = img.size
    cset = {(x, y) for (x, y) in coords if 0 <= x < w and 0 <= y < h}
    for (x, y) in cset:
        is_edge = (
            (x - 1, y) not in cset
            or (x + 1, y) not in cset
            or (x, y - 1) not in cset
            or (x, y + 1) not in cset
        )
        if is_edge:
            img.putpixel((x, y), outline_col)
        else:
            img.putpixel((x, y), fill_fn(x, y))
    return cset


def ellipse_coords(cx, cy, rx, ry):
    pts = set()
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            val = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if val <= 1.0:
                pts.add((x, y))
    return pts


def draw_rhubarb_umbrella():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Opaque soft contact shadows under reed anchor and squat bucket
    for (x, y) in ellipse_coords(6.5, 28.0, 4.2, 1.7):
        d = ((x - 6.5) / 4.2) ** 2 + ((y - 28.0) / 1.7) ** 2
        px(img, x, y, PAL["ink"][0] if d < 0.5 else PAL["pavement"][0])

    for (x, y) in ellipse_coords(20.0, 29.0, 8.8, 2.2):
        d = ((x - 20.0) / 8.8) ** 2 + ((y - 29.0) / 2.2) ** 2
        px(img, x, y, PAL["ink"][0] if d < 0.58 else PAL["pavement"][0])

    # 2. Mossy stone clump anchoring the vertical reed stalk (3/4 top-down)
    clump_pts = set()
    for y in range(23, 29):
        for x in range(3, 11):
            if ((x - 6.5) / 3.8) ** 2 + ((y - 26.2) / 2.9) ** 2 <= 1.0:
                clump_pts.add((x, y))

    def fill_clump(x, y):
        if y <= 25:
            return PAL["moss"][4] if x <= 6 else PAL["moss"][2]
        if y == 26:
            return PAL["moss"][2] if x <= 5 else PAL["stone"][3]
        return PAL["stone"][2] if x <= 6 else PAL["stone"][1]

    draw_region(img, clump_pts, fill_clump, PAL["stone"][0])
    px(img, 5, 24, PAL["moss"][5])
    px(img, 8, 25, PAL["stone"][4])

    # 3. Split reed stalk: main vertical shaft + back split prong
    draw.rectangle([5, 11, 8, 25], fill=PAL["straw"][0])
    for y in range(12, 25):
        px(img, 6, y, PAL["straw"][4] if y < 22 else PAL["straw"][3])
        px(img, 7, y, PAL["straw"][2] if y < 22 else PAL["straw"][1])
    # Segmented reed nodes
    for ny in (16, 21):
        px(img, 6, ny, PAL["straw"][5])
        px(img, 7, ny, PAL["straw"][3])
        px(img, 6, ny + 1, PAL["straw"][2])
        px(img, 7, ny + 1, PAL["straw"][1])
    # Split notch crack down upper reed center
    vline(img, 7, 11, 14, PAL["straw"][0])

    # Back split prong (left/behind leaf stem)
    px(img, 5, 3, PAL["straw"][0])
    for y in range(4, 12):
        xl = 4 if y <= 8 else 5
        px(img, xl, y, PAL["straw"][0])
        px(img, xl + 1, y, PAL["straw"][4] if y <= 7 else PAL["straw"][3])
        px(img, xl + 2, y, PAL["straw"][0])

    # 4. Squat black bucket (x=12..28, y=17..29) in 3/4 top-down view
    bucket_pts = set()
    for y in range(19, 30):
        if y <= 23:
            hw = 8.1
        elif y <= 27:
            hw = 8.1 - (y - 23) * 0.25
        elif y == 28:
            hw = 6.2
        else:
            hw = 4.2
        for x in range(12, 29):
            if abs(x - 20.0) <= hw:
                bucket_pts.add((x, y))

    def fill_bucket(x, y):
        dx = x - 20.0
        if dx <= -6:
            return PAL["kuro"][2]
        if -5 <= dx <= -3:
            return PAL["kuro"][5] if dx == -4 else PAL["kuro"][4]
        if -2 <= dx <= 1:
            return PAL["kuro"][3]
        if 2 <= dx <= 4:
            return PAL["kuro"][2]
        return PAL["kuro"][1]

    draw_region(img, bucket_pts, fill_bucket, PAL["kuro"][0])

    # Iron hoop around squat bucket belly
    for x in range(13, 28):
        dx = x - 20.0
        hy = 25 if abs(dx) >= 5 else 26
        if -5 <= dx <= -2:
            hcol = PAL["kuro"][6] if dx == -4 else PAL["kuro"][5]
        elif -1 <= dx <= 2:
            hcol = PAL["kuro"][4]
        else:
            hcol = PAL["kuro"][2]
        px(img, x, hy, hcol)
        if hy + 1 <= 28:
            px(img, x, hy + 1, PAL["kuro"][0] if dx > 2 else PAL["kuro"][1])

    # Open elliptical mouth (top plane ~45% of bucket height: y=17..22)
    mouth_outer = ellipse_coords(20.0, 19.7, 8.2, 2.7)
    mouth_inner = ellipse_coords(20.0, 19.9, 6.8, 1.8)
    for (x, y) in mouth_outer - mouth_inner:
        is_outer = (
            (x - 1, y) not in mouth_outer
            or (x + 1, y) not in mouth_outer
            or (x, y - 1) not in mouth_outer
            or (x, y + 1) not in mouth_outer
        )
        if is_outer:
            px(img, x, y, PAL["kuro"][0])
        else:
            px(img, x, y, PAL["kuro"][4] if x < 20 else PAL["kuro"][3])

    # Dark interior wall and glistening cavern water pool inside bucket mouth
    for (x, y) in mouth_inner:
        if y <= 18:
            px(img, x, y, PAL["kuro"][0] if x >= 19 else PAL["kuro"][1])
        else:
            px(img, x, y, PAL["glass"][2] if x < 20 else PAL["glass"][1])
    px(img, 24, 20, PAL["glass"][0])
    px(img, 25, 20, PAL["glass"][0])

    # Wire bail handle resting across lower front face
    px(img, 12, 20, PAL["steel"][0])
    px(img, 12, 21, PAL["steel"][4])
    px(img, 28, 20, PAL["steel"][0])
    px(img, 28, 21, PAL["steel"][2])
    for x in range(13, 28):
        by = 21 + int(round(2.3 * math.sin(math.pi * (x - 12) / 16.0)))
        scol = PAL["steel"][5] if x < 18 else (PAL["steel"][3] if x < 23 else PAL["steel"][2])
        px(img, x, by, scol)

    # 5. Broad folded green leaf wedged in reed, pointed tip bending into bucket mouth
    # Rhubarb reddish petiole tail sticking left through the reed split
    stem_pts = {(2, 9), (2, 10), (3, 8), (3, 9), (3, 10), (4, 8), (4, 9), (4, 10),
                (5, 8), (5, 9), (6, 8), (6, 9), (7, 8), (7, 9)}
    draw_region(
        img,
        stem_pts,
        lambda x, y: PAL["aka"][5] if y == 8 else PAL["maple"][3],
        PAL["maple"][0],
    )
    px(img, 3, 9, PAL["aka"][4])
    px(img, 6, 8, PAL["aka"][4])
    px(img, 7, 8, PAL["maple"][4])

    def fold_y(x):
        table = {
            7: 8.5, 8: 8.3, 9: 8.2, 10: 8.2, 11: 8.3, 12: 8.5,
            13: 8.8, 14: 9.2, 15: 9.8, 16: 10.6, 17: 11.6,
            18: 12.9, 19: 15.0, 20: 18.2, 21: 19.5
        }
        return table.get(x, 19.5)

    top_bounds = {
        7: 6, 8: 4, 9: 3, 10: 2, 11: 2, 12: 2, 13: 2, 14: 2,
        15: 3, 16: 2, 17: 2, 18: 2, 19: 3, 20: 3, 21: 4,
        22: 5, 23: 6, 24: 8, 25: 10
    }
    bot_bounds = {
        7: 10, 8: 12, 9: 13, 10: 14, 11: 15, 12: 15, 13: 16,
        14: 16, 15: 16, 16: 15, 17: 15, 18: 16, 19: 18,
        20: 20, 21: 19, 22: 17, 23: 15, 24: 13, 25: 11
    }

    leaf_pts = set()
    for x in range(7, 26):
        for y in range(top_bounds[x], bot_bounds[x] + 1):
            leaf_pts.add((x, y))

    def fill_leaf(x, y):
        fy = fold_y(x)
        if abs(y - fy) <= 0.65:
            # Deep central fold gutter
            return PAL["foliage"][1] if x > 13 else PAL["foliage"][2]
        if y < fy:
            # Upper/far broad leaf wing angled toward top-left light
            dist_tl = math.hypot((x - 12.5) * 0.8, (y - 4.0) * 1.2)
            if dist_tl < 3.6:
                return PAL["foliage"][6]
            if dist_tl < 6.8:
                return PAL["foliage"][5]
            if dist_tl < 10.2:
                return PAL["foliage"][4]
            return PAL["foliage"][3]
        else:
            # Near folded wing curling forward and down into the bent spout
            dy = y - fy
            if dy <= 1.8:
                return PAL["foliage"][5] if x <= 16 else PAL["foliage"][4]
            if dy <= 3.4:
                return PAL["green"][3] if x <= 15 else PAL["foliage"][3]
            if dy <= 5.0:
                return PAL["foliage"][2]
            return PAL["foliage"][1]

    draw_region(img, leaf_pts, fill_leaf, PAL["foliage"][0])

    # Leaf veins & bright pointed spout details bending into mouth
    for vx, vy in [(11, 5), (12, 4), (15, 6), (16, 5), (17, 4), (19, 7), (20, 6), (21, 6)]:
        px(img, vx, vy, PAL["foliage"][6])
    for vx, vy in [(11, 12), (12, 13), (15, 13), (16, 14)]:
        px(img, vx, vy, PAL["green"][4])

    # Central fold crease water trickle & downward-bent tip inside bucket mouth
    px(img, 8, 8, PAL["maple"][3])
    px(img, 9, 8, PAL["foliage"][3])
    px(img, 15, 10, PAL["glass"][4])
    px(img, 17, 12, PAL["glass"][5])
    px(img, 19, 15, PAL["glass"][5])
    px(img, 20, 17, PAL["foliage"][4])
    px(img, 20, 18, PAL["glass"][5])
    px(img, 20, 19, PAL["foliage"][4])
    px(img, 20, 20, PAL["foliage"][0])

    # Water drip and concentric ripple right around the dipped tip at (20, 20)
    px(img, 18, 20, PAL["glass"][4])
    px(img, 19, 20, PAL["glass"][6])
    px(img, 21, 20, PAL["glass"][5])
    px(img, 22, 20, PAL["glass"][3])
    px(img, 20, 21, PAL["glass"][5])

    # 6. Occlusion pass A: Front reed prong crosses IN FRONT of wedged leaf stem
    px(img, 9, 4, PAL["straw"][0])
    for y in range(5, 12):
        xl = 8 if y <= 8 else 7
        px(img, xl, y, PAL["straw"][0])
        px(img, xl + 1, y, PAL["straw"][5] if y <= 7 else PAL["straw"][4])
        px(img, xl + 2, y, PAL["straw"][0])
    px(img, 7, 12, PAL["straw"][0])
    px(img, 8, 12, PAL["straw"][3])

    # 7. Occlusion pass B: Front rim of bucket passes cleanly in front of open mouth
    for x in range(13, 28):
        ry = 22 if 16 <= x <= 24 else 21
        if x <= 18:
            rcol = PAL["kuro"][6] if 15 <= x <= 17 else PAL["kuro"][5]
        elif x <= 23:
            rcol = PAL["kuro"][4]
        else:
            rcol = PAL["kuro"][3]
        px(img, x, ry, rcol)
        px(img, x, ry + 1, PAL["kuro"][0])

    return img


def draw_bathysphere_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadows under stone chocks and sphere belly
    for cx, cy, rx, ry in [(7.5, 28.6, 5.2, 1.6), (15.5, 28.0, 4.8, 1.4), (23.5, 28.6, 5.2, 1.6)]:
        for (x, y) in ellipse_coords(cx, cy, rx, ry):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            px(img, x, y, PAL["ink"][0] if d < 0.52 else PAL["pavement"][0])

    # 2. Copper diving sphere hull (x=3..28, y=2..26)
    sphere_pts = ellipse_coords(15.5, 14.0, 12.2, 12.0)

    def fill_copper(x, y):
        d = math.hypot(x - 10.0, y - 8.0)
        if d < 3.4:
            return PAL["orange"][5]
        if d < 7.2:
            return PAL["orange"][4]
        if d < 11.8:
            return PAL["orange"][3]
        if d < 16.0:
            return PAL["orange"][2]
        return PAL["orange"][1]

    draw_region(img, sphere_pts, fill_copper, PAL["orange"][0])

    # Riveted copper plate seams & subtle verdigris patina on exterior hull
    for x in range(5, 26):
        sy = int(round(8.2 + 1.8 * math.sin(math.pi * (x - 4) / 22.0)))
        if (x, sy) in sphere_pts and 4 < x < 27:
            px(img, x, sy, PAL["orange"][2] if x < 14 else PAL["orange"][1])
            if x % 3 == 0:
                px(img, x, sy - 1, PAL["orange"][5] if x < 14 else PAL["orange"][3])
    for y in range(9, 22):
        lx = int(round(7.8 - 1.4 * math.sin(math.pi * (y - 6) / 17.0)))
        if (lx, y) in sphere_pts:
            px(img, lx, y, PAL["orange"][2])

    for vx, vy, vc in [
        (8, 19, PAL["teal"][2]), (9, 20, PAL["teal"][3]), (10, 20, PAL["teal"][2]),
        (14, 24, PAL["teal"][2]), (15, 24, PAL["teal"][1]), (22, 21, PAL["teal"][2]),
    ]:
        px(img, vx, vy, vc)

    # Top plane hatch turret & steel hoist ring (establishes 3/4 top-down view)
    turret_pts = ellipse_coords(15.5, 4.0, 4.6, 2.0)
    draw_region(
        img,
        turret_pts,
        lambda x, y: PAL["orange"][5] if (x < 16 and y <= 4) else PAL["orange"][3],
        PAL["orange"][0],
    )
    # Lifting lugs & top shackle
    draw.rectangle([14, 1, 17, 3], outline=PAL["steel"][0], fill=PAL["steel"][4])
    px(img, 15, 2, PAL["steel"][6])
    for lx in (9, 21):
        px(img, lx, 4, PAL["orange"][0])
        px(img, lx, 5, PAL["orange"][4] if lx < 15 else PAL["orange"][2])

    # Small left auxiliary glass porthole
    port_pts = ellipse_coords(6.2, 13.5, 2.0, 2.4)
    draw_region(
        img,
        port_pts,
        lambda x, y: PAL["glass"][5] if (x <= 6 and y <= 13) else PAL["glass"][1],
        PAL["yellow"][0],
    )
    px(img, 6, 14, PAL["glass"][3])

    # 3. Two sculpted 3/4 stone chocks cradling the lower left and right of sphere
    left_chock = set()
    for x in range(3, 13):
        top_y = 21 if x <= 6 else 21 + int(round((x - 6) * 0.65))
        for y in range(top_y, 29):
            left_chock.add((x, y))

    def fill_left_chock(x, y):
        top_y = 21 if x <= 6 else 21 + int(round((x - 6) * 0.65))
        if y <= top_y + 1 and y <= 24:
            return PAL["stone"][5] if x <= 7 else PAL["stone"][4]
        if x >= 11:
            return PAL["stone"][1]
        if y == 24 and x <= 7:
            return PAL["stone"][4]
        return PAL["stone"][3] if x <= 7 else PAL["stone"][2]

    draw_region(img, left_chock, fill_left_chock, PAL["stone"][0])
    px(img, 6, 26, PAL["stone"][1])
    px(img, 7, 26, PAL["stone"][2])

    right_chock = set()
    for x in range(19, 29):
        top_y = 21 if x >= 25 else 21 + int(round((25 - x) * 0.65))
        for y in range(top_y, 29):
            right_chock.add((x, y))

    def fill_right_chock(x, y):
        top_y = 21 if x >= 25 else 21 + int(round((25 - x) * 0.65))
        if y <= top_y + 1 and y <= 24:
            return PAL["stone"][4] if x <= 25 else PAL["stone"][3]
        if x <= 20:
            return PAL["stone"][2]
        if y == 24 and x >= 24:
            return PAL["stone"][3]
        return PAL["stone"][2] if x <= 24 else PAL["stone"][1]

    draw_region(img, right_chock, fill_right_chock, PAL["stone"][0])
    px(img, 24, 26, PAL["stone"][1])

    # 4. Wide circular cutaway opening with thick bolted brass rim & padded seat
    rim_outer = ellipse_coords(16.2, 14.2, 8.0, 8.0)
    hole_pts = ellipse_coords(16.8, 14.7, 5.5, 5.5)

    # Dark hollow interior inside cutaway hole
    for (x, y) in hole_pts:
        px(img, x, y, PAL["kuro"][0])
    # Curved interior hull ribs & small gauge on back wall
    for y in range(10, 17):
        for rx in (19, 21):
            if (rx, y) in hole_pts:
                px(img, rx, y, PAL["kuro"][1])
    if (20, 12) in hole_pts:
        px(img, 20, 12, PAL["yellow"][3])
    if (20, 13) in hole_pts:
        px(img, 20, 13, PAL["kuro"][2])

    def set_in_hole(x, y, col):
        if (x, y) in hole_pts:
            px(img, x, y, col)

    # Padded seat inside cutaway (3/4 backrest + horizontal seat pad + pedestal)
    # Steel pedestal base beneath seat
    for sx in range(15, 19):
        for sy in (19, 20):
            set_in_hole(sx, sy, PAL["steel"][3] if sx == 16 else PAL["steel"][1])

    # Backrest cushion (x=12..18, y=10..15)
    back_pts = {(x, y) for x in range(12, 19) for y in range(10, 16) if (x, y) in hole_pts}
    for (x, y) in back_pts:
        if x in (12, 18) or y == 10:
            set_in_hole(x, y, PAL["maple"][0])
        elif y == 11:
            set_in_hole(x, y, PAL["red"][5] if x <= 15 else PAL["red"][4])
        else:
            c = PAL["red"][3] if x <= 14 else (PAL["maple"][4] if x <= 16 else PAL["maple"][2])
            set_in_hole(x, y, c)
    # Button tufts on padded backrest
    set_in_hole(14, 13, PAL["maple"][1])
    set_in_hole(14, 14, PAL["red"][4])
    set_in_hole(16, 13, PAL["maple"][1])
    set_in_hole(16, 14, PAL["red"][4])

    # Horizontal 3/4 seat bottom cushion projecting forward-right (x=13..21, y=15..19)
    seat_pts = {(x, y) for x in range(13, 22) for y in range(15, 20) if (x, y) in hole_pts}
    for (x, y) in seat_pts:
        if x in (13, 21) or y in (15, 19):
            set_in_hole(x, y, PAL["maple"][0])
        elif y == 16:
            # Top padded plane of seat cushion
            set_in_hole(x, y, PAL["red"][4] if x <= 17 else PAL["maple"][4])
        elif y == 17:
            # Plump sunlit front-top bolster ridge
            set_in_hole(x, y, PAL["red"][5] if x <= 17 else PAL["red"][4])
        elif y == 18:
            # Shaded front cushion thickness
            set_in_hole(x, y, PAL["maple"][3] if x <= 17 else PAL["maple"][2])
    # Cushion tuft seam on horizontal seat top
    set_in_hole(16, 16, PAL["maple"][2])
    set_in_hole(17, 16, PAL["maple"][2])

    # Thick brass rim collar with 3D inner bore bevel and flange bolts
    collar_pts = rim_outer - hole_pts
    bore_inner_ref = ellipse_coords(16.2, 14.2, 5.6, 5.6)
    for (x, y) in collar_pts:
        outer_edge = (
            (x - 1, y) not in rim_outer
            or (x + 1, y) not in rim_outer
            or (x, y - 1) not in rim_outer
            or (x, y + 1) not in rim_outer
        )
        inner_edge = (
            (x - 1, y) in hole_pts
            or (x + 1, y) in hole_pts
            or (x, y - 1) in hole_pts
            or (x, y + 1) in hole_pts
        )
        if outer_edge:
            px(img, x, y, PAL["yellow"][0])
        elif inner_edge:
            # Top-left inner lip shows 3D bore thickness; bottom-right has crisp rim shadow
            if (x - 16.5) + (y - 14.5) < 0:
                px(img, x, y, PAL["yellow"][1])
            else:
                px(img, x, y, PAL["yellow"][0])
        elif (x, y) in bore_inner_ref:
            px(img, x, y, PAL["yellow"][2])
        else:
            d = math.hypot(x - 11.5, y - 9.5)
            if d < 4.5:
                px(img, x, y, PAL["yellow"][5])
            elif d < 8.5:
                px(img, x, y, PAL["yellow"][4])
            elif d < 12.5:
                px(img, x, y, PAL["yellow"][3])
            else:
                px(img, x, y, PAL["yellow"][2])

    # Brass flange bolts spaced around thick rim
    for i in range(8):
        ang = i * (math.pi / 4.0) + 0.25
        bx = int(round(16.3 + 6.7 * math.cos(ang)))
        by = int(round(14.3 + 6.7 * math.sin(ang)))
        if (bx, by) in collar_pts:
            px(img, bx, by, PAL["yellow"][5] if bx + by < 31 else PAL["yellow"][1])

    return img


def draw_sunken_helm_silt_bank():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadow under low clay/silt bank (y=14..15)
    hline(img, 3, 28, 15, PAL["pavement"][0])
    hline(img, 6, 25, 15, PAL["soil"][0])

    # 2. Low bank of sculpted clay/silt in 3/4 top-down perspective (x=1..30, y=8..14)
    bank_top = {
        1: 12, 2: 10, 3: 9, 4: 9, 5: 8, 6: 8, 7: 8, 8: 8, 9: 8, 10: 8,
        11: 9, 12: 9, 13: 9, 14: 9, 15: 9, 16: 9, 17: 9, 18: 9, 19: 9, 20: 9,
        21: 9, 22: 9, 23: 9, 24: 9, 25: 9, 26: 10, 27: 10, 28: 11, 29: 11, 30: 12
    }
    bank_bot = {x: (13 if x in (1, 2, 3, 28, 29, 30) else 14) for x in range(1, 31)}
    bank_pts = set()
    for x in range(1, 31):
        for y in range(bank_top[x], bank_bot[x] + 1):
            bank_pts.add((x, y))

    def fill_bank(x, y):
        # Sunken depression around helmet base
        if 7 <= x <= 20 and 10 <= y <= 12:
            return PAL["soil"][2] if y == 10 else PAL["soil"][1]
        # Top plane of clay bank
        if y <= 10:
            if 4 <= x <= 8:
                return PAL["soil"][5]
            return PAL["earth"][4] if x < 25 else PAL["soil"][4]
        if y == 11:
            return PAL["earth"][3] if x < 10 else PAL["soil"][4]
        if y == 12:
            return PAL["soil"][3] if x < 24 else PAL["soil"][2]
        # Shaded front face of clay bank
        return PAL["soil"][2] if x < 16 else PAL["soil"][1]

    draw_region(img, bank_pts, fill_bank, PAL["soil"][0])
    # Clay ripples and silt highlights
    px(img, 5, 9, PAL["soil"][5])
    px(img, 6, 9, PAL["soil"][5])
    px(img, 24, 10, PAL["soil"][5])
    px(img, 25, 10, PAL["soil"][5])
    px(img, 4, 12, PAL["soil"][2])
    px(img, 26, 12, PAL["soil"][2])

    # 3. Tilted bronze helmet dome sunken in clay (x=7..19, y=5..12)
    dome_pts = set()
    for y in range(5, 13):
        for x in range(7, 20):
            # Tilted oval bowl
            u = (x - 13.0) * 0.94 + (y - 8.7) * 0.34
            v = -(x - 13.0) * 0.34 + (y - 8.7) * 0.94
            if (u / 5.7) ** 2 + (v / 3.7) ** 2 <= 1.0:
                dome_pts.add((x, y))

    def fill_dome(x, y):
        d = math.hypot(x - 10.5, y - 6.5)
        if d < 2.6:
            return PAL["yellow"][5]
        if d < 4.6:
            return PAL["yellow"][4]
        if d < 6.5:
            return PAL["yellow"][3]
        if y >= 11:
            return PAL["yellow"][1]
        return PAL["cedar"][3] if x < 13 else PAL["yellow"][2]

    draw_region(img, dome_pts, fill_dome, PAL["yellow"][0])

    # Dark hollow interior opening of tilted helmet (right/front-right side)
    for hx, hy in [
        (16, 7), (17, 7), (18, 7), (19, 7),
        (15, 8), (16, 8),
        (15, 9), (16, 9), (17, 9),
        (15, 10), (16, 10), (17, 10), (18, 10), (19, 10),
        (16, 11), (17, 11),
    ]:
        px(img, hx, hy, PAL["ink"][0] if hx >= 16 else PAL["darkwood"][1])
    px(img, 19, 6, PAL["yellow"][0])
    px(img, 20, 7, PAL["yellow"][0])

    # Raised bronze brow band curving across front of tilted bowl
    for bx, by, bc in [
        (14, 6, PAL["yellow"][4]), (15, 6, PAL["yellow"][5]),
        (15, 7, PAL["yellow"][4]), (16, 6, PAL["yellow"][3]),
        (14, 7, PAL["yellow"][3]), (14, 8, PAL["yellow"][3]),
        (14, 9, PAL["yellow"][2]), (14, 10, PAL["yellow"][2]),
    ]:
        px(img, bx, by, bc)

    # Projecting bronze nasal guard splitting the dark hollow face opening
    hline(img, 17, 20, 8, PAL["yellow"][4])
    px(img, 18, 8, PAL["yellow"][5])
    hline(img, 18, 20, 9, PAL["yellow"][2])
    px(img, 21, 8, PAL["yellow"][0])
    px(img, 21, 9, PAL["yellow"][0])
    px(img, 20, 10, PAL["yellow"][0])

    # Displaced front clay lip pushed up against sunken lower dome
    hline(img, 8, 15, 12, PAL["soil"][4])
    px(img, 10, 12, PAL["soil"][5])
    px(img, 11, 12, PAL["soil"][5])
    hline(img, 8, 16, 13, PAL["soil"][2])
    hline(img, 9, 14, 11, PAL["soil"][0])

    # 4. Opposite cheek guard lying flat and touching the clay ground (x=17..25, y=11..13)
    # Contact shadow pressed directly beneath cheek guard on clay
    hline(img, 18, 25, 14, PAL["soil"][0])
    # Cheek guard plate with visible top plane (y=11..12) and front edge touching ground (y=13)
    px(img, 17, 11, PAL["yellow"][2])
    hline(img, 18, 23, 11, PAL["yellow"][4])
    px(img, 20, 11, PAL["straw"][4])
    px(img, 24, 11, PAL["yellow"][0])

    px(img, 17, 12, PAL["yellow"][0])
    hline(img, 18, 21, 12, PAL["yellow"][3])
    hline(img, 22, 24, 12, PAL["yellow"][2])
    px(img, 25, 12, PAL["yellow"][0])

    hline(img, 18, 25, 13, PAL["yellow"][0])
    hline(img, 19, 23, 12, PAL["yellow"][3])

    # 5. Broad bronze wing standing upright from upper helmet side (x=10..22, y=0..7)
    Y = PAL["yellow"]
    S = PAL["straw"]
    wing_rows = {
        0: [(15, Y[0]), (16, Y[0]), (17, Y[0]), (18, Y[0]), (19, Y[0]), (20, Y[0]), (21, Y[0])],
        1: [(12, Y[0]), (13, Y[0]), (14, Y[5]), (15, Y[5]), (16, Y[4]), (17, Y[4]),
            (18, Y[5]), (19, Y[4]), (20, Y[3]), (21, Y[3]), (22, Y[0])],
        2: [(11, Y[0]), (12, Y[5]), (13, Y[5]), (14, Y[4]), (15, Y[4]), (16, Y[3]),
            (17, Y[2]), (18, Y[1]), (19, Y[2]), (20, Y[2]), (21, Y[0]), (22, Y[0])],
        3: [(10, Y[0]), (11, Y[5]), (12, Y[5]), (13, Y[4]), (14, Y[4]), (15, Y[3]),
            (16, Y[4]), (17, Y[4]), (18, Y[3]), (19, Y[3]), (20, Y[2]), (21, Y[0])],
        4: [(10, Y[0]), (11, Y[4]), (12, Y[4]), (13, Y[3]), (14, Y[3]), (15, Y[2]),
            (16, S[1]), (17, Y[1]), (18, Y[3]), (19, Y[3]), (20, Y[2]), (21, Y[0])],
        5: [(10, Y[0]), (11, Y[4]), (12, Y[3]), (13, Y[3]), (14, S[3]), (15, Y[3]),
            (16, Y[3]), (17, Y[2]), (18, Y[2]), (19, Y[1]), (20, Y[0])],
        6: [(11, Y[0]), (12, Y[5]), (13, Y[4]), (14, Y[3]), (15, Y[1]), (16, Y[0]),
            (17, Y[0]), (18, Y[0]), (19, Y[0])],
        7: [(11, Y[0]), (12, Y[3]), (13, Y[2]), (14, Y[1]), (15, Y[0])],
    }
    for wy, entries in wing_rows.items():
        for wx, wcol in entries:
            px(img, wx, wy, wcol)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: pure black #000000 forbidden at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                    )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cavern-rhubarb-umbrella", (32, 32), draw_rhubarb_umbrella()),
        ("fa-lost-copper-bathysphere-seat", (32, 32), draw_bathysphere_seat()),
        ("fa-sunken-helm-silt-bank", (32, 16), draw_sunken_helm_silt_bank()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()