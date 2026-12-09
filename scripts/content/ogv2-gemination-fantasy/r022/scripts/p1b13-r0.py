import math
import os
import random
import sys
from pathlib import Path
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
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put_px(img, x, y, color)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: size must be (32, 32), got {img.size}")
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_cushion_unit(img, x0, x1, y_top, y_bot, y_pipe_mid):
    navy = PAL["navy"]
    cream = PAL["cream"]
    cx = (x0 + x1) / 2.0
    rx = (x1 - x0) / 2.0

    col_bounds = {}
    for x in range(x0, x1 + 1):
        nx = abs((x - cx) / rx)
        if nx >= 0.99:
            yt = y_top + 5
            yb = y_bot - 5
        elif nx >= 0.89:
            yt = y_top + 3
            yb = y_bot - 3
        elif nx >= 0.76:
            yt = y_top + 2
            yb = y_bot - 2
        elif nx >= 0.54:
            yt = y_top + 1
            yb = y_bot - 1
        else:
            yt = y_top
            yb = y_bot
        if yt > yb:
            mid = (y_top + y_bot) // 2
            yt, yb = mid, mid
        col_bounds[x] = (yt, yb)

    mask = set()
    for x, (yt, yb) in col_bounds.items():
        for y in range(yt, yb + 1):
            mask.add((x, y))

    pipe_y = {}
    for x in range(x0 + 1, x1):
        nx = abs((x - cx) / rx)
        if nx >= 0.85:
            py = y_pipe_mid - 2
        elif nx >= 0.62:
            py = y_pipe_mid - 1
        else:
            py = y_pipe_mid
        yt, yb = col_bounds[x]
        py = max(yt + 1, min(yb - 1, py))
        pipe_y[x] = py

    pleat_xs = [
        int(round(cx - rx * 0.44)),
        int(round(cx)),
        int(round(cx + rx * 0.44)),
    ]

    for x, y in sorted(mask):
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                is_border = True
                break
        if is_border:
            put_px(img, x, y, navy[0])
            continue

        sx = (x - cx) / rx
        py = pipe_y.get(x, y_pipe_mid)
        yt, yb = col_bounds[x]

        if y < py:
            ty = (y - yt) / max(1.0, float(py - yt))
            light = -0.62 * sx - 0.48 * (ty - 0.45)
            if light > 0.34:
                c = navy[5]
            elif light > 0.08:
                c = navy[4]
            elif light > -0.22:
                c = navy[3]
            else:
                c = navy[2]
            put_px(img, x, y, c)
        elif y == py:
            if x == x0 + 1:
                c = cream[4]
            elif x == x1 - 1:
                c = cream[1]
            elif sx < -0.45:
                c = cream[6]
            elif sx < 0.05:
                c = cream[5]
            elif sx < 0.45:
                c = cream[4]
            elif sx < 0.74:
                c = cream[3]
            else:
                c = cream[2]
            put_px(img, x, y, c)
        else:
            fy = (y - py) / max(1.0, float(yb - py))
            if y == yb - 1 and sx > -0.25:
                idx = 1
            else:
                light = -0.65 * sx + 0.25 * (1.0 - fy)
                if light > 0.48 and y <= py + 2:
                    idx = 5
                elif light > 0.22:
                    idx = 4
                elif light > -0.10:
                    idx = 3
                elif light > -0.38:
                    idx = 2
                else:
                    idx = 1

            if x in pleat_xs and py + 1 <= y <= yb - 1:
                idx = max(1, idx - 1)
            elif (x + 1) in pleat_xs and py + 1 <= y <= yb - 2 and sx < 0.5:
                idx = min(5, idx + 1)

            if y == py + 1 and sx > 0.25:
                idx = max(1, idx - 1)

            put_px(img, x, y, navy[idx])

    put_px(img, x0, pipe_y[x0 + 1], cream[0])
    put_px(img, x1, pipe_y[x1 - 1], cream[0])


def darken_navy_region(img, x_min, x_max, y_min, y_max, steps=1):
    navy = PAL["navy"]
    navy_map = {c: i for i, c in enumerate(navy)}
    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            if 0 <= x < 32 and 0 <= y < 32:
                px = img.getpixel((x, y))
                if px in navy_map and navy_map[px] > 0:
                    new_idx = max(1, navy_map[px] - steps)
                    put_px(img, x, y, navy[new_idx])


def make_meditation_cushions():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    navy = PAL["navy"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Soft opaque contact shadow under the bottom cushion
    hline(img, 9, 28, 30, pavement[0])
    hline(img, 11, 26, 30, asphalt[0])
    hline(img, 7, 29, 29, pavement[0])
    hline(img, 9, 28, 29, asphalt[0])

    # Bottom cushion (offset right)
    draw_cushion_unit(img, x0=6, x1=29, y_top=17, y_bot=29, y_pipe_mid=24)
    darken_navy_region(img, 7, 24, 20, 23, steps=2)
    darken_navy_region(img, 7, 22, 25, 25, steps=1)

    # Middle cushion (offset left)
    draw_cushion_unit(img, x0=2, x1=25, y_top=10, y_bot=22, y_pipe_mid=17)
    darken_navy_region(img, 6, 24, 13, 16, steps=2)
    darken_navy_region(img, 8, 22, 18, 18, steps=1)

    # Top cushion (offset back toward center-right)
    draw_cushion_unit(img, x0=5, x1=27, y_top=2, y_bot=15, y_pipe_mid=10)

    # Deep central dimple on top plane of top cushion (centered around 16, 6)
    # Deep shadow inside top-left wall of concave pit
    for x in (15, 16, 17):
        put_px(img, x, 6, navy[0])
    for x in (14, 15, 16, 17):
        put_px(img, x, 5, navy[1])
    put_px(img, 14, 6, navy[1])
    put_px(img, 13, 6, navy[2])
    put_px(img, 18, 5, navy[2])
    put_px(img, 18, 6, navy[2])
    put_px(img, 15, 4, navy[3])
    put_px(img, 16, 4, navy[2])
    put_px(img, 17, 4, navy[2])

    # Sunlit bottom-right inner slope of the dimple
    put_px(img, 14, 7, navy[3])
    put_px(img, 15, 7, navy[4])
    put_px(img, 16, 7, navy[5])
    put_px(img, 17, 7, navy[5])
    put_px(img, 18, 7, navy[4])
    put_px(img, 16, 8, navy[4])
    put_px(img, 17, 8, navy[4])

    # Radial gather creases radiating from the dimple
    put_px(img, 12, 4, navy[3])
    put_px(img, 13, 5, navy[2])
    put_px(img, 19, 4, navy[2])
    put_px(img, 20, 4, navy[2])
    put_px(img, 12, 7, navy[2])
    put_px(img, 11, 8, navy[3])
    put_px(img, 19, 7, navy[1])
    put_px(img, 20, 8, navy[2])

    return img


def make_tortoise_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    teal = PAL["teal"]
    conc = PAL["concrete"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Contact shadow under rectangular plinth
    hline(img, 4, 30, 30, pavement[0])
    hline(img, 6, 28, 30, asphalt[0])
    vline(img, 30, 26, 29, pavement[0])
    put_px(img, 29, 30, asphalt[0])

    # Pale rectangular plinth in strict 3/4 top-down view (x=3..29, y=17..29)
    draw.rectangle([3, 17, 29, 29], outline=conc[0], fill=conc[4])

    # Plinth top plane (y=18..23) + bright top-front bevel edge (y=24)
    for y in range(18, 24):
        for x in range(4, 29):
            if x < 14 and y < 22:
                c = conc[5]
            elif x < 21:
                c = conc[4]
            else:
                c = conc[3] if y == 18 and x > 25 else conc[4]
            put_px(img, x, y, c)
    # Left top rim highlight
    vline(img, 4, 18, 24, conc[6])
    hline(img, 4, 18, 24, conc[6])
    hline(img, 19, 27, 24, conc[5])
    put_px(img, 28, 24, conc[4])

    # Subtle stone speckles on plinth top
    for sx, sy, sc in ((6, 22, 6), (15, 22, 5), (25, 22, 3), (27, 19, 3)):
        put_px(img, sx, sy, conc[sc])

    # Plinth front face (y=25..28) with carved recessed panel detail
    for x in range(4, 29):
        base_c = conc[4] if x < 11 else (conc[3] if x < 22 else conc[2])
        for y in range(25, 29):
            put_px(img, x, y, base_c)
    vline(img, 4, 25, 28, conc[5])
    vline(img, 28, 25, 28, conc[1])
    hline(img, 4, 15, 28, conc[3])
    hline(img, 16, 27, 28, conc[2])

    # Carved architectural groove on plinth front face
    hline(img, 6, 20, 26, conc[2])
    hline(img, 21, 26, 26, conc[1])
    hline(img, 6, 16, 27, conc[4])
    hline(img, 17, 26, 27, conc[3])
    put_px(img, 6, 27, conc[2])
    put_px(img, 26, 27, conc[1])

    # Cast shadow of tortoise body on plinth top surface
    for y in range(19, 23):
        for x in range(9, 25):
            put_px(img, x, y, conc[3])
    for y in range(19, 22):
        for x in range(12, 22):
            put_px(img, x, y, conc[2])

    # Far-left (front-right anatomical) squared jade foot carved into plinth (x=5..8, y=16..20)
    draw.rectangle([5, 16, 8, 20], outline=teal[0], fill=teal[3])
    put_px(img, 6, 17, teal[4])
    put_px(img, 7, 17, teal[3])
    put_px(img, 6, 18, teal[3])
    put_px(img, 7, 18, teal[2])
    put_px(img, 6, 19, teal[3])
    put_px(img, 7, 19, teal[2])
    # Carved plinth socket lines around far-left foot
    put_px(img, 4, 20, conc[6])
    hline(img, 5, 8, 21, conc[2])

    # Far-right (hind-right anatomical) squared jade foot carved into plinth (x=25..28, y=16..20)
    draw.rectangle([25, 16, 28, 20], outline=teal[0], fill=teal[2])
    put_px(img, 26, 17, teal[3])
    put_px(img, 27, 17, teal[2])
    put_px(img, 26, 18, teal[2])
    put_px(img, 27, 18, teal[1])
    put_px(img, 26, 19, teal[2])
    put_px(img, 27, 19, teal[1])
    # Carved plinth socket lines around far-right foot
    hline(img, 25, 28, 21, conc[2])
    put_px(img, 28, 21, conc[1])

    # Stubby carved jade tail (x=25..28, y=12..14), separated cleanly from far-right foot
    hline(img, 25, 27, 12, teal[0])
    put_px(img, 28, 13, teal[0])
    hline(img, 25, 27, 14, teal[0])
    put_px(img, 25, 13, teal[2])
    put_px(img, 26, 13, teal[2])
    put_px(img, 27, 13, teal[1])

    # Shaded jade plastron / underbelly bridge between feet
    hline(img, 10, 22, 18, teal[1])
    hline(img, 13, 19, 19, teal[1])
    hline(img, 14, 18, 20, teal[0])

    # Blunt extended jade head (x=1..8, y=9..15) projecting left
    hline(img, 2, 6, 9, teal[0])
    hline(img, 7, 8, 10, teal[0])
    vline(img, 1, 10, 14, teal[0])
    hline(img, 2, 8, 15, teal[0])

    # Flat top plane of blunt head & snout
    put_px(img, 2, 10, teal[5])
    put_px(img, 3, 10, teal[5])
    hline(img, 4, 6, 10, teal[4])
    put_px(img, 2, 11, teal[5])
    hline(img, 3, 5, 11, teal[4])
    hline(img, 6, 8, 11, teal[3])

    # Side of blunt snout, carved eye, and jaw groove
    put_px(img, 2, 12, teal[4])
    put_px(img, 3, 12, teal[4])
    put_px(img, 4, 12, teal[0])  # eye
    put_px(img, 5, 12, teal[2])
    put_px(img, 6, 12, teal[3])
    hline(img, 7, 8, 12, teal[2])

    hline(img, 2, 5, 13, teal[3])
    put_px(img, 6, 13, teal[2])
    hline(img, 7, 8, 13, teal[1])

    hline(img, 2, 4, 14, teal[1])  # blunt mouth groove
    hline(img, 5, 6, 14, teal[2])
    hline(img, 7, 8, 14, teal[1])

    # High faceted jade shell (x=8..25, y=3..18)
    shell_rows = {
        3: (14, 19),
        4: (12, 21),
        5: (10, 23),
        6: (10, 23),
        7: (9, 24),
        8: (9, 24),
        9: (9, 24),
        10: (9, 24),
        11: (8, 25),
        12: (8, 25),
        13: (8, 25),
        14: (8, 25),
        15: (8, 25),
        16: (8, 25),
        17: (8, 25),
        18: (9, 24),
    }
    shell_mask = set()
    for y, (xl, xr) in shell_rows.items():
        for x in range(xl, xr + 1):
            shell_mask.add((x, y))

    for x, y in sorted(shell_mask):
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in shell_mask:
                is_border = True
                break
        if is_border:
            put_px(img, x, y, teal[0])
            continue

        y_mid = 9 if 13 <= x <= 20 else 10

        if y < y_mid:
            # Upper dorsal facets (3 distinct flat planes + sharp facet seams)
            if x < 14:
                c = teal[4]
                if (y == 5 and 11 <= x <= 13) or (x == 10 and 6 <= y <= 8):
                    c = teal[5]
            elif x == 14:
                c = teal[2]
            elif x < 19:
                c = teal[3]
                if y == 4 and 15 <= x <= 17:
                    c = teal[5]
                elif x == 15:
                    c = teal[4]
            elif x == 19:
                c = teal[1]
            else:
                c = teal[2]
                if x == 20 and y <= 6:
                    c = teal[3]
            put_px(img, x, y, c)
        elif y == y_mid:
            # Sharp zig-zag facet ridge dividing top plane from steep side scutes
            if x <= 12:
                c = teal[5]
            elif x <= 16:
                c = teal[4]
            elif x <= 19:
                c = teal[3]
            else:
                c = teal[1]
            put_px(img, x, y, c)
        elif y <= 15:
            # Steep lateral facets (4 planar scutes)
            if x < 12:
                c = teal[5] if x == 9 and y <= 14 else teal[4]
            elif x == 12:
                c = teal[2]
            elif x < 16:
                c = teal[4] if (x == 13 and y <= 12) else teal[3]
            elif x == 16:
                c = teal[1]
            elif x < 20:
                c = teal[2]
            elif x == 20:
                c = teal[1]
            else:
                c = teal[1]
            put_px(img, x, y, c)
        elif y == 16:
            # Carved marginal groove above flared carapace skirt
            c = teal[2] if x <= 15 else teal[1]
            put_px(img, x, y, c)
        else:
            # y == 17 flared carapace rim
            if x <= 11:
                c = teal[5]
            elif x <= 15:
                c = teal[4]
            elif x <= 19:
                c = teal[3]
            elif x <= 22:
                c = teal[2]
            else:
                c = teal[1]
            put_px(img, x, y, c)

    # Near-left (front-left anatomical) squared jade foot carved into plinth (x=9..13, y=18..23)
    draw.rectangle([9, 18, 13, 23], outline=teal[0], fill=teal[3])
    put_px(img, 10, 19, teal[5])
    put_px(img, 11, 19, teal[4])
    put_px(img, 12, 19, teal[3])
    for y in range(20, 23):
        put_px(img, 10, y, teal[4])
        put_px(img, 11, y, teal[3])
        put_px(img, 12, y, teal[2])
    put_px(img, 11, 22, teal[1])  # squared toe carving
    # Chiseled relief lines on plinth top flanking near-left foot
    put_px(img, 8, 22, conc[6])
    put_px(img, 8, 23, conc[6])
    put_px(img, 14, 22, conc[1])
    put_px(img, 14, 23, conc[1])

    # Near-right (hind-left anatomical) squared jade foot carved into plinth (x=19..23, y=18..23)
    draw.rectangle([19, 18, 23, 23], outline=teal[0], fill=teal[2])
    put_px(img, 20, 19, teal[4])
    put_px(img, 21, 19, teal[3])
    put_px(img, 22, 19, teal[2])
    for y in range(20, 23):
        put_px(img, 20, y, teal[3])
        put_px(img, 21, y, teal[2])
        put_px(img, 22, y, teal[1])
    put_px(img, 21, 22, teal[0])  # squared toe carving
    # Chiseled relief lines on plinth top flanking near-right foot
    put_px(img, 18, 22, conc[5])
    put_px(img, 18, 23, conc[5])
    put_px(img, 24, 22, conc[1])
    put_px(img, 24, 23, conc[1])

    return img


def mirror_rows(row_dict):
    return {y: (31 - xr, 31 - xl) for y, (xl, xr) in row_dict.items()}


def draw_granite_petal(img, row_dict, bias=0, is_front=False, skip_right_seam=False):
    pink = PAL["pink"]
    mask = set()
    for y, (xl, xr) in row_dict.items():
        for x in range(xl, xr + 1):
            mask.add((x, y))

    y_min = min(row_dict.keys())
    y_max = max(row_dict.keys())

    for x, y in sorted(mask):
        if skip_right_seam and x == 15 and 13 <= y <= 17:
            put_px(img, x, y, pink[2])
            continue

        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in mask:
                is_border = True
                break
        if is_border:
            put_px(img, x, y, pink[0])
            continue

        xl, xr = row_dict[y]
        mid_x = (xl + xr) / 2.0
        rel_y = (y - y_min) / max(1.0, float(y_max - y_min))

        top_bevel = (x, y - 1) not in mask or (x, y - 2) not in mask
        left_bevel = (x - 1, y) not in mask or (x - 2, y) not in mask

        if not is_front:
            # Back/side cupped chunky petals: thick lit top bevel + concave inner bowl
            if top_bevel and x <= mid_x + 1:
                idx = 5 if bias >= 0 else 4
            elif top_bevel:
                idx = 4 if bias >= 0 else 3
            elif x <= mid_x:
                idx = 4 if bias > 0 else (3 if bias == 0 else 2)
            else:
                idx = 3 if bias > 0 else (2 if bias == 0 else 1)
            if rel_y > 0.68:
                idx = max(1, idx - 1)
        else:
            # Front opening chunky petals: upper open plane + thick V-faceted front tip
            if rel_y < 0.45:
                idx = 4 if (x <= mid_x or bias > 0) else 3
                if left_bevel and bias >= 0:
                    idx = 5
            else:
                if x < mid_x - 0.3:
                    idx = 4 if bias >= 0 else 3
                    if left_bevel and bias >= 0 and rel_y < 0.8:
                        idx = 5
                elif abs(x - mid_x) <= 0.6:
                    idx = 4 if bias >= 0 else 3
                else:
                    idx = 2 if bias >= 0 else 1
                    if x >= xr - 1:
                        idx = 1

        # Subtle deterministic rose-granite mineral flecks
        fleck = (x * 11 + y * 17) % 13
        if fleck == 0 and not top_bevel:
            idx = min(5, idx + 1)
        elif fleck == 6 and not top_bevel:
            idx = max(1, idx - 1)

        put_px(img, x, y, pink[idx])


def make_stone_lotus():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    pink = PAL["pink"]
    yellow = PAL["yellow"]
    stone = PAL["stone"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # Contact shadow under short square stone foot
    hline(img, 6, 27, 30, pavement[0])
    hline(img, 8, 25, 30, ink[0])
    put_px(img, 27, 29, pavement[0])

    # Short square stone foot in strict 3/4 top-down view (x=6..25, y=20..26; base x=5..26, y=27..29)
    draw.rectangle([6, 20, 25, 27], outline=stone[0], fill=stone[3])
    draw.rectangle([5, 27, 26, 29], outline=stone[0], fill=stone[3])

    # Top corner shoulders of square stone foot
    hline(img, 7, 10, 21, stone[6])
    hline(img, 7, 10, 22, stone[5])
    hline(img, 21, 24, 21, stone[4])
    hline(img, 21, 24, 22, stone[4])

    # Vertical front face of square stone foot
    for y in range(23, 27):
        put_px(img, 7, y, stone[5])
        for x in range(8, 14):
            put_px(img, x, y, stone[4])
        for x in range(14, 19):
            put_px(img, x, y, stone[3])
        for x in range(19, 24):
            put_px(img, x, y, stone[2])
        put_px(img, 24, y, stone[1])

    # Stepped base plinth molding (y=27..28)
    hline(img, 6, 13, 27, stone[5])
    hline(img, 14, 20, 27, stone[4])
    hline(img, 21, 25, 27, stone[3])
    hline(img, 6, 12, 28, stone[4])
    hline(img, 13, 19, 28, stone[3])
    hline(img, 20, 24, 28, stone[2])
    put_px(img, 25, 28, stone[1])

    # --- TIER 1 (OUTER) BACK & LATERAL PETALS ---
    back_center_outer = {
        2: (14, 17),
        3: (13, 18),
        4: (12, 19),
        5: (11, 20),
        6: (11, 20),
        7: (11, 20),
        8: (11, 20),
        9: (12, 19),
    }
    back_left_outer = {
        3: (7, 9),
        4: (6, 11),
        5: (5, 12),
        6: (5, 12),
        7: (5, 13),
        8: (5, 13),
        9: (5, 13),
        10: (6, 13),
    }
    lat_left_outer = {
        8: (4, 9),
        9: (3, 10),
        10: (2, 11),
        11: (1, 11),
        12: (1, 11),
        13: (1, 11),
        14: (2, 11),
        15: (3, 11),
        16: (4, 10),
        17: (6, 10),
    }

    draw_granite_petal(img, back_center_outer, bias=0, is_front=False)
    draw_granite_petal(img, back_left_outer, bias=1, is_front=False)
    draw_granite_petal(img, mirror_rows(back_left_outer), bias=-1, is_front=False)
    draw_granite_petal(img, lat_left_outer, bias=1, is_front=False)
    draw_granite_petal(img, mirror_rows(lat_left_outer), bias=-1, is_front=False)

    # --- TIER 2 (INNER) BACK & MID-SIDE PETALS ---
    back_left_inner = {
        4: (10, 12),
        5: (9, 14),
        6: (8, 15),
        7: (8, 15),
        8: (8, 15),
        9: (8, 15),
        10: (8, 15),
        11: (9, 15),
    }
    mid_left_inner = {
        7: (5, 9),
        8: (4, 10),
        9: (3, 11),
        10: (3, 11),
        11: (3, 11),
        12: (4, 11),
        13: (4, 11),
        14: (5, 11),
        15: (7, 11),
    }

    draw_granite_petal(img, back_left_inner, bias=1, is_front=False)
    draw_granite_petal(img, mirror_rows(back_left_inner), bias=-1, is_front=False)
    draw_granite_petal(img, mid_left_inner, bias=1, is_front=False)
    draw_granite_petal(img, mirror_rows(mid_left_inner), bias=-1, is_front=False)

    # --- SOLID GOLD CENTER (x=10..21, y=7..14) ---
    gold_rows = {
        7: (12, 19),
        8: (11, 20),
        9: (10, 21),
        10: (10, 21),
        11: (10, 21),
        12: (10, 21),
        13: (11, 20),
        14: (12, 19),
    }
    gold_mask = set()
    for y, (xl, xr) in gold_rows.items():
        for x in range(xl, xr + 1):
            gold_mask.add((x, y))

    for x, y in sorted(gold_mask):
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in gold_mask:
                is_border = True
                break
        if is_border:
            put_px(img, x, y, yellow[0])
            continue

        if y <= 11:
            if x <= 14 and y <= 9:
                c = yellow[5]
            elif x <= 16 and y <= 10:
                c = yellow[4]
            elif x <= 18:
                c = yellow[3]
            else:
                c = yellow[2]
        else:
            if x <= 14:
                c = yellow[3]
            elif x <= 17:
                c = yellow[2]
            else:
                c = yellow[1]
        put_px(img, x, y, c)

    # Golden seed-pod beads / lotus torus detail on top of solid gold center
    for bx, by, hi, lo in (
        (13, 10, 5, 2),
        (16, 9, 5, 2),
        (18, 10, 4, 1),
        (15, 11, 4, 2),
    ):
        put_px(img, bx, by, yellow[hi])
        put_px(img, bx + 1, by, yellow[lo])

    # --- TIER 1 (LOWEST / OUTER) FRONT PETALS OVERLAPPING SQUARE STONE FOOT ---
    front_left_lowest = {
        14: (5, 11),
        15: (3, 12),
        16: (3, 12),
        17: (3, 12),
        18: (3, 12),
        19: (4, 12),
        20: (5, 12),
        21: (6, 11),
        22: (7, 11),
        23: (7, 10),
        24: (8, 9),
    }
    front_right_lowest = mirror_rows(front_left_lowest)
    front_center_lowest = {
        16: (12, 19),
        17: (11, 20),
        18: (10, 21),
        19: (10, 21),
        20: (10, 21),
        21: (10, 21),
        22: (11, 20),
        23: (12, 19),
        24: (13, 18),
        25: (14, 17),
        26: (15, 16),
    }

    # Cast shadows of overlapping lowest petals onto the square stone foot
    for y, (xl, xr) in front_left_lowest.items():
        for x in range(xl, xr + 1):
            if 7 <= x <= 24 and 21 <= y + 1 <= 26:
                put_px(img, x, y + 1, stone[1])
    for y, (xl, xr) in front_right_lowest.items():
        for x in range(xl, xr + 1):
            if 7 <= x <= 24 and 21 <= y + 1 <= 26:
                put_px(img, x, y + 1, stone[1])
    for y, (xl, xr) in front_center_lowest.items():
        for x in range(xl, xr + 1):
            if 7 <= x <= 24 and 21 <= y + 1 <= 27:
                put_px(img, x, y + 1, stone[1])

    draw_granite_petal(img, front_left_lowest, bias=1, is_front=True)
    draw_granite_petal(img, front_right_lowest, bias=-1, is_front=True)
    draw_granite_petal(img, front_center_lowest, bias=0, is_front=True)

    # 1px shadow cast by upper front tier onto lower front tier
    for sx in range(7, 25):
        for sy in (19, 20, 21):
            if img.getpixel((sx, sy))[3] == 255 and img.getpixel((sx, sy)) in pink[2:]:
                if (7 <= sx <= 13 or 18 <= sx <= 24) and sy <= 21:
                    put_px(img, sx, sy, pink[1])

    # --- TIER 2 (UPPER / INNER) FRONT PETALS ---
    front_left_inner = {
        12: (6, 11),
        13: (6, 15),
        14: (6, 15),
        15: (6, 15),
        16: (6, 15),
        17: (7, 15),
        18: (7, 14),
        19: (8, 13),
        20: (9, 12),
    }
    front_right_inner = mirror_rows(front_left_inner)

    draw_granite_petal(img, front_left_inner, bias=1, is_front=True, skip_right_seam=True)
    draw_granite_petal(img, front_right_inner, bias=-1, is_front=True, skip_right_seam=False)

    return img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-meditation-cushions": make_meditation_cushions(),
        "fa-tortoise-statue": make_tortoise_statue(),
        "fa-stone-lotus": make_stone_lotus(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()