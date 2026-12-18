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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(min(x1, x2), max(x1, x2) + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        put(img, x, y, color)


def fill_rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def in_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def draw_rope_bucket_seat():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    ch = PAL["cha"]
    st = PAL["steel"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Soft opaque floor contact shadow (offset bottom-right)
    for y in range(26, 31):
        for x in range(4, 29):
            d = ((x - 16.3) / 11.4) ** 2 + ((y - 28.2) / 2.3) ** 2
            if d <= 0.55:
                put(img, x, y, asp[0])
            elif d <= 1.0:
                put(img, x, y, pav[0])

    # 2. Deep brown leather bucket seat body resting on the floor
    spans = {
        15: (5, 26),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (4, 27),
        23: (4, 27),
        24: (4, 27),
        25: (4, 27),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
        29: (11, 20),
    }

    for y, (xl, xr) in spans.items():
        for x in range(xl, xr + 1):
            is_outline = (
                x == xl
                or x == xr
                or y == 29
                or (y + 1 in spans and (x < spans[y + 1][0] or x > spans[y + 1][1]))
            )
            if is_outline:
                put(img, x, y, dw[0])
                continue

            nx = (x - 4) / 23.0
            if nx < 0.12:
                col = dw[3] if y <= 24 else dw[2]
            elif nx < 0.36:
                col = wd[4] if 19 <= y <= 23 else dw[5]
                if y >= 27:
                    col = dw[3]
            elif nx < 0.58:
                col = dw[4] if y <= 25 else dw[3]
            elif nx < 0.78:
                col = dw[3] if y <= 24 else dw[2]
            else:
                col = dw[2] if y <= 21 else dw[1]
            put(img, x, y, col)

    # Leather floor-settle compression fold & highlights
    for x in range(7, 24):
        put(img, x, 25, dw[2] if x < 15 else dw[1])
    for x in range(8, 17):
        put(img, x, 26, dw[5] if x < 13 else dw[4])

    # Vertical saddle-stitched leather panel seams
    for y in range(19, 28):
        sx1 = 10 if y <= 24 else 11
        sx2 = 21 if y <= 24 else 20
        put(img, sx1, y, dw[1])
        put(img, sx2, y, dw[0] if y >= 24 else dw[1])
        if y % 2 == 0 and y <= 26:
            put(img, sx1 - 1, y, wd[5])
            put(img, sx2 - 1, y, dw[4])

    # Cast shadow directly under the overhanging rigid oval rim
    for y in range(18, 23):
        for x in range(5, 27):
            if in_ellipse(x, y, 15.5, 17.3, 11.4, 4.3):
                if img.getpixel((x, y)) != TRANSPARENT and img.getpixel((x, y)) != dw[0]:
                    put(img, x, y, dw[1] if x < 19 else dw[0])

    # 3. Rigid oval rim (3/4 top plane + 2px front hoop thickness)
    rim_mask = set()
    top_mask = set()
    for y in range(11, 22):
        for x in range(3, 29):
            in_top = in_ellipse(x, y, 15.5, 15.3, 12.0, 4.0)
            in_bot = in_ellipse(x, y, 15.5, 16.4, 12.0, 4.1)
            if in_top or in_bot:
                rim_mask.add((x, y))
            if in_top:
                top_mask.add((x, y))

    for (x, y) in rim_mask:
        is_edge = any(
            (x + dx, y + dy) not in rim_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, wd[0])
        elif (x, y) not in top_mask:
            # Rigid front hoop side thickness
            if x < 11:
                put(img, x, y, wd[4])
            elif x < 19:
                put(img, x, y, wd[3])
            else:
                put(img, x, y, wd[2] if x < 24 else wd[1])
        else:
            # Top plane of rigid rim
            score = (x - 15.5) * 0.8 + (y - 15.3) * 1.1
            if score < -5.0:
                put(img, x, y, wd[6])
            elif score < -0.5:
                put(img, x, y, wd[5])
            elif score < 4.5:
                put(img, x, y, wd[4])
            else:
                put(img, x, y, wd[3] if x < 24 else wd[2])

    # Inner deep seat cavity inside rigid oval rim
    hole_mask = {
        (x, y)
        for y in range(12, 20)
        for x in range(6, 26)
        if in_ellipse(x, y, 15.5, 15.4, 8.8, 2.5)
    }
    for (x, y) in hole_mask:
        is_inner_border = any(
            (x + dx, y + dy) not in hole_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_inner_border:
            put(img, x, y, wd[0] if (y <= 15 or x <= 11) else wd[1])
        else:
            # Deep cupped leather interior catching slight top-left light on bottom-right floor
            if y <= 14 or x <= 10:
                put(img, x, y, dw[0])
            elif y == 15 and x <= 15:
                put(img, x, y, dw[1])
            elif 14 <= x <= 20 and y >= 16:
                put(img, x, y, dw[4] if (15 <= x <= 18 and y == 16) else dw[3])
            else:
                put(img, x, y, dw[2])

    # Subtle tuft button inside cushioned leather seat & iron rim rivets
    put(img, 16, 16, dw[1])
    put(img, 9, 19, st[5])
    put(img, 15, 20, st[4])
    put(img, 22, 19, st[3])

    # 4. Two thick leather straps rising from side iron clasps to top iron ring
    # Left iron rim clasp
    fill_rect(img, 3, 15, 6, 18, st[0])
    put(img, 4, 16, st[6])
    put(img, 5, 16, st[4])
    put(img, 4, 17, st[4])
    put(img, 5, 17, st[2])

    # Right iron rim clasp
    fill_rect(img, 25, 15, 28, 18, st[0])
    put(img, 26, 16, st[4])
    put(img, 27, 16, st[3])
    put(img, 26, 17, st[2])
    put(img, 27, 17, st[1])

    # Left thick strap
    for y in range(6, 16):
        t = (y - 6) / 9.0
        cx_s = 13.4 - (13.4 - 5.2) * t
        x0 = int(round(cx_s)) - 1
        put(img, x0, y, ch[0])
        put(img, x0 + 1, y, ch[6] if y < 14 else ch[5])
        put(img, x0 + 2, y, ch[5] if y % 2 == 0 else ch[4])
        put(img, x0 + 3, y, ch[0])

    # Right thick strap
    for y in range(6, 16):
        t = (y - 6) / 9.0
        cx_s = 17.6 + (25.8 - 17.6) * t
        x0 = int(round(cx_s)) - 2
        put(img, x0, y, ch[0])
        put(img, x0 + 1, y, ch[5] if y % 2 == 0 else ch[4])
        put(img, x0 + 2, y, ch[3] if y < 13 else ch[2])
        put(img, x0 + 3, y, ch[0])

    # 5. Heavy iron ring at top center + cinched strap loops
    hline(img, 14, 17, 1, st[0])
    row2 = {13: st[0], 14: st[6], 15: st[6], 16: st[5], 17: st[4], 18: st[0]}
    row3 = {12: st[0], 13: st[6], 14: st[0], 15: TRANSPARENT, 16: TRANSPARENT, 17: st[0], 18: st[3], 19: st[0]}
    row4 = {12: st[0], 13: st[5], 14: st[0], 15: TRANSPARENT, 16: TRANSPARENT, 17: st[0], 18: st[2], 19: st[0]}
    row5 = {12: st[0], 13: st[4], 14: st[4], 15: st[3], 16: st[3], 17: st[2], 18: st[1], 19: st[0]}
    row6 = {12: ch[0], 13: ch[6], 14: ch[5], 15: st[3], 16: st[2], 17: ch[4], 18: ch[3], 19: ch[0]}
    row7 = {12: ch[0], 13: ch[6], 14: ch[5], 15: ch[0], 16: ch[0], 17: ch[4], 18: ch[3], 19: ch[0]}

    for y, rmap in ((2, row2), (3, row3), (4, row4), (5, row5), (6, row6), (7, row7)):
        for x, col in rmap.items():
            put(img, x, y, col)

    return img


def draw_copper_echo_horn():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    br = PAL["brick"]
    org = PAL["orange"]
    con = PAL["concrete"]
    pav = PAL["pavement"]
    asp = PAL["asphalt"]
    ink = PAL["ink"]
    dw = PAL["darkwood"]

    # 1. Ground contact shadow beneath stone foot
    for y in range(27, 31):
        for x in range(3, 26):
            d = ((x - 13.5) / 10.8) ** 2 + ((y - 28.6) / 1.9) ** 2
            if d <= 0.55:
                put(img, x, y, asp[0])
            elif d <= 1.0:
                put(img, x, y, pav[0])

    # 2. Wedge-shaped stone foot cradling the lower copper horn
    wedge_spans = {
        20: (6, 19),
        21: (5, 20),
        22: (4, 21),
        23: (3, 22),
        24: (3, 22),
        25: (3, 22),
        26: (3, 22),
        27: (3, 22),
        28: (4, 21),
    }
    wedge_mask = {
        (x, y)
        for y, (xl, xr) in wedge_spans.items()
        for x in range(xl, xr + 1)
    }

    for (x, y) in wedge_mask:
        is_edge = any(
            (x + dx, y + dy) not in wedge_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, con[0])
            continue

        if y <= 23:
            # Angled top planes of stone wedge shoulders
            if x <= 11:
                put(img, x, y, con[5] if x <= 7 else con[4])
            else:
                put(img, x, y, con[3] if x <= 18 else con[2])
        elif y == 24:
            # Sharp front bevel edge between top slope and front face
            if x <= 9:
                put(img, x, y, con[6] if x <= 6 else con[5])
            elif x <= 16:
                put(img, x, y, con[4])
            else:
                put(img, x, y, con[3])
        else:
            # Chiseled vertical stone front face
            if x <= 9:
                put(img, x, y, con[3] if y < 27 else con[2])
            elif x <= 16:
                put(img, x, y, con[2] if y == 27 else con[1])
            else:
                put(img, x, y, con[1])

    # Chiseled stone crack / masonry detail on wedge front
    put(img, 6, 26, con[1])
    put(img, 6, 27, con[1])
    put(img, 7, 26, con[4])
    put(img, 19, 25, con[2])

    # 3. Short curved copper earpiece tube turning upward on the right
    tube_nodes = [
        (18.0, 12.2, 2.3),
        (19.8, 13.2, 2.2),
        (21.8, 14.0, 2.1),
        (23.8, 13.8, 2.0),
        (25.3, 12.6, 1.9),
        (26.0, 10.8, 1.8),
        (26.0, 8.8, 1.8),
        (26.0, 7.0, 1.9),
    ]
    tube_mask = set()
    for y in range(6, 18):
        for x in range(16, 30):
            for nx, ny, nr in tube_nodes:
                if (x - nx) ** 2 + (y - ny) ** 2 <= nr ** 2:
                    tube_mask.add((x, y))
                    break

    for (x, y) in tube_mask:
        is_edge = any(
            (x + dx, y + dy) not in tube_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, br[0])
        else:
            # Shading across J-bend and vertical stalk
            if y <= 11:
                if x <= 25:
                    put(img, x, y, org[5] if y in (9, 10) else org[4])
                elif x == 26:
                    put(img, x, y, org[3])
                else:
                    put(img, x, y, org[1])
            else:
                if y <= 13:
                    put(img, x, y, org[4] if x <= 23 else org[3])
                elif y == 14:
                    put(img, x, y, org[3] if x <= 23 else org[2])
                else:
                    put(img, x, y, org[1])

    # Copper coupling ring on vertical stalk
    for x, col in ((24, br[0]), (25, org[5]), (26, org[4]), (27, org[2]), (28, br[0])):
        put(img, x, 8, col)

    # Upward-facing flared listening earpiece cup (y=2..6, x=23..29)
    hline(img, 24, 28, 2, br[0])
    cup_rows = {
        3: {23: br[0], 24: org[5], 25: br[0], 26: ink[0], 27: br[0], 28: org[3], 29: br[0]},
        4: {23: br[0], 24: org[4], 25: ink[0], 26: ink[0], 27: dw[0], 28: org[2], 29: br[0]},
        5: {23: br[0], 24: org[5], 25: org[4], 26: org[3], 27: org[2], 28: org[1], 29: br[0]},
        6: {24: br[0], 25: org[4], 26: org[3], 27: org[2], 28: br[0]},
    }
    for y, rmap in cup_rows.items():
        for x, col in rmap.items():
            put(img, x, y, col)

    # 4. 3/4 Top plane of flared copper horn barrel receding from front bell
    barrel_mask = {}
    steps = 24
    for i in range(steps):
        t = i / float(steps - 1)
        cx = 14.2 + (12.5 - 14.2) * t
        cy = 7.6 + (17.5 - 7.6) * t
        rx = 4.6 + (9.3 - 4.6) * (t ** 0.85)
        ry = 3.4 + (8.0 - 3.4) * (t ** 0.85)
        for y in range(3, 26):
            for x in range(2, 23):
                if in_ellipse(x, y, cx, cy, rx, ry):
                    u = (x - cx) / rx
                    # Keep lowest/earliest t for back-to-front barrel cross-section info
                    if (x, y) not in barrel_mask or t > barrel_mask[(x, y)][0]:
                        barrel_mask[(x, y)] = (t, u)

    for (x, y), (t, u) in barrel_mask.items():
        is_edge = any(
            (x + dx, y + dy) not in barrel_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, br[0])
            continue

        # Raised copper reinforcement band midway along top cowl
        is_band = 0.34 <= t <= 0.45
        if u < -0.58:
            col = org[4] if not is_band else org[5]
        elif u < -0.22:
            col = org[5]
        elif u < 0.16:
            col = org[4] if not is_band else org[5]
        elif u < 0.48:
            col = org[3] if not is_band else org[4]
        elif u < 0.75:
            col = org[2]
        else:
            col = org[1]

        if 0.45 < t <= 0.51:
            # Subtle seam shadow right in front of the barrel band
            col = org[2] if u < 0.1 else org[1]
        put(img, x, y, col)

    # 5. Huge dark forward-facing bell (x=3..21, y=9..25)
    bell_cx, bell_cy = 12.5, 17.5
    bell_rx, bell_ry = 9.3, 8.0
    bell_mask = {
        (x, y)
        for y in range(9, 27)
        for x in range(2, 23)
        if in_ellipse(x, y, bell_cx, bell_cy, bell_rx, bell_ry)
    }

    for (x, y) in bell_mask:
        is_edge = any(
            (x + dx, y + dy) not in bell_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        dx = (x - bell_cx) / bell_rx
        dy = (y - bell_cy) / bell_ry
        r_norm = math.sqrt(dx * dx + dy * dy)

        if is_edge:
            # Crisp dark copper outline around outer bell, dark crease where top lip meets cowl
            if y <= 12 and (x, y - 1) in barrel_mask:
                put(img, x, y, org[1] if x > 12 else org[2])
            else:
                put(img, x, y, br[0])
            continue

        if r_norm > 0.74:
            # Thick rolled copper bell rim
            light = -dx * 0.72 - dy * 0.68
            if light > 0.48:
                put(img, x, y, org[5])
            elif light > 0.12:
                put(img, x, y, org[4])
            elif light > -0.25:
                put(img, x, y, org[3])
            elif light > -0.58:
                put(img, x, y, org[2])
            else:
                # Subtle bounce highlight on inner lower-right rolled lip
                if r_norm < 0.83 and dx > 0.2 and dy > 0.2:
                    put(img, x, y, org[3])
                else:
                    put(img, x, y, org[1])
        else:
            # Huge dark acoustic interior tapering toward rear-right throat
            tx = (x - 13.7) / 6.4
            ty = (y - 16.7) / 5.5
            d_throat = math.sqrt(tx * tx + ty * ty)
            if d_throat <= 0.42:
                put(img, x, y, ink[0])
            elif d_throat <= 0.66:
                put(img, x, y, dw[0] if (dx + dy < 0.15) else dw[1])
            else:
                if dx + dy < -0.1:
                    put(img, x, y, br[0])
                elif dx > 0.15 and dy > 0.15 and 0.67 < d_throat <= 0.84:
                    # Subtle internal copper cone reflection
                    put(img, x, y, br[2])
                else:
                    put(img, x, y, org[0] if dy > 0 else br[1])

    # Stone cradle cast shadow directly below lower lip of copper bell
    for x in range(8, 17):
        if img.getpixel((x, 26)) in con:
            put(img, x, 26, con[0] if x >= 13 else con[1])

    return img


def draw_grate_basket():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    st = PAL["steel"]
    kr = PAL["kuro"]
    fol = PAL["foliage"]
    ms = PAL["moss"]
    wd = PAL["wood"]
    org = PAL["orange"]
    strw = PAL["straw"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    tl = PAL["tile"]
    asp = PAL["asphalt"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow + dark wet drain dampness
    hline(img, 5, 27, 28, asp[0])
    hline(img, 4, 28, 29, pav[0])
    hline(img, 6, 26, 29, asp[0])
    hline(img, 7, 25, 30, pav[0])
    # Tiny wet water spot draining on right
    put(img, 25, 29, gl[0])
    put(img, 26, 29, tl[0])
    put(img, 23, 30, gl[0])

    # 2. Iron basket flat bottom flange (y=26..28, x=4..27)
    hline(img, 5, 26, 28, st[0])
    put(img, 4, 27, st[0])
    put(img, 27, 27, st[0])
    for x in range(5, 27):
        if x <= 10:
            put(img, x, 27, st[4])
        elif x <= 18:
            put(img, x, 27, st[3])
        elif x <= 23:
            put(img, x, 27, st[2])
        else:
            put(img, x, 27, st[1])

    put(img, 4, 26, st[0])
    put(img, 27, 26, st[0])
    for x in range(5, 27):
        if x <= 9:
            put(img, x, 26, st[3])
        elif x <= 20:
            # Slight shadow recess under bowed front belly onto flat base plate
            put(img, x, 26, st[1])
        else:
            put(img, x, 26, st[1])

    # 3. Bowed iron front wall (y=13..25, x=4..27)
    for y in range(13, 26):
        put(img, 4, y, st[0])
        put(img, 27, y, st[0])
        for x in range(5, 27):
            if x == 5:
                col = st[3]
            elif x <= 7:
                col = st[4]
            elif x <= 12:
                col = st[5]
            elif x <= 16:
                col = st[4]
            elif x <= 20:
                col = st[3]
            elif x <= 24:
                col = st[2]
            else:
                col = st[1]
            put(img, x, y, col)

    # Crisp vertical shading on the 3 intermediate grate bars between the 4 slots
    for y in range(18, 26):
        put(img, 10, y, st[5])
        put(img, 11, y, st[3])
        put(img, 15, y, st[5] if y <= 22 else st[4])
        put(img, 16, y, st[2])
        put(img, 20, y, st[3])
        put(img, 21, y, st[1])

    # Four large slots across the bowed front (inner two drop 1px lower to show bow)
    slots = [
        (7, 9, 18, 24, st[4], [fol[2], ms[1]]),
        (12, 14, 19, 25, st[4], [fol[2], wd[2]]),
        (17, 19, 19, 25, st[3], [ms[1], fol[1]]),
        (22, 24, 18, 24, st[2], [fol[1], wd[1]]),
    ]
    for xs, xe, yt, yb, sill_col, leaf_cols in slots:
        hline(img, xs, xe, yt, st[0])
        for x in range(xs, xe + 1):
            put(img, x, yb, st[1] if x == xs else sill_col)
        for y in range(yt + 1, yb):
            for x in range(xs, xe + 1):
                if x == xs:
                    put(img, x, y, kr[0])
                elif y <= yt + 2:
                    put(img, x, y, kr[0] if y == yt + 1 else fol[0])
                else:
                    # Subtle damp dark leaves glimpsed behind iron grate slots
                    put(img, x, y, leaf_cols[(x + y) % 2])

    # 4. Oval iron top rim & cast shadow below rim overhang
    for y in range(15, 20):
        for x in range(5, 27):
            if in_ellipse(x, y, 15.5, 14.3, 11.4, 4.1) and not in_ellipse(x, y, 15.5, 13.3, 11.8, 4.1):
                if img.getpixel((x, y)) != st[0]:
                    put(img, x, y, st[1] if x < 20 else st[0])

    rim_mask = {
        (x, y)
        for y in range(9, 18)
        for x in range(4, 28)
        if in_ellipse(x, y, 15.5, 13.2, 11.8, 4.1)
    }
    for (x, y) in rim_mask:
        is_edge = any(
            (x + dx, y + dy) not in rim_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, st[0])
        else:
            score = (x - 15.5) * 0.75 + (y - 13.2) * 1.1
            if score < -4.5:
                put(img, x, y, st[6])
            elif score < 0.0:
                put(img, x, y, st[5])
            elif score < 4.5:
                put(img, x, y, st[4])
            else:
                put(img, x, y, st[3] if x < 24 else st[2])

    # Dark inner basket opening
    cavity_mask = {
        (x, y)
        for y in range(10, 17)
        for x in range(6, 26)
        if in_ellipse(x, y, 15.5, 13.2, 9.5, 2.7)
    }
    for (x, y) in cavity_mask:
        is_border = any(
            (x + dx, y + dy) not in cavity_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        put(img, x, y, st[0] if is_border else kr[0])

    # 5. Wet leaves heaped under the handle (x=7..24, y=7..15)
    heap_cols = {
        7: (12, 13),
        8: (10, 14),
        9: (10, 14),
        10: (8, 14),
        11: (8, 15),
        12: (7, 15),
        13: (7, 15),
        14: (7, 15),
        15: (8, 15),
        16: (8, 15),
        17: (7, 15),
        18: (7, 15),
        19: (7, 15),
        20: (8, 15),
        21: (9, 14),
        22: (10, 14),
        23: (11, 14),
        24: (12, 13),
    }
    heap_mask = {
        (x, y)
        for x, (yt, yb) in heap_cols.items()
        for y in range(yt, yb + 1)
    }

    for (x, y) in heap_mask:
        is_top_outline = (x, y - 1) not in heap_mask or (x - 1, y) not in heap_mask or (x + 1, y) not in heap_mask
        if is_top_outline and y <= 12:
            put(img, x, y, fol[0] if x != 15 else ms[0])
        elif (x, y + 1) not in heap_mask:
            put(img, x, y, fol[0])
        else:
            put(img, x, y, fol[1] if (x + y) % 2 == 0 else ms[1])

    # Sculpt distinct overlapping wet leaf clusters + wet sheen glints
    leaf_pixels = [
        # Upper-left olive moss leaf
        (11, 8, ms[3]), (12, 8, gl[5]), (13, 8, ms[4]), (14, 8, ms[3]),
        (10, 9, ms[2]), (11, 9, ms[3]), (12, 9, ms[4]), (13, 9, ms[2]), (14, 9, fol[0]),
        # Front-left emerald wet leaf
        (9, 11, fol[3]), (10, 11, cw[4]), (11, 11, fol[4]), (12, 11, fol[3]),
        (8, 12, fol[2]), (9, 12, fol[4]), (10, 12, fol[4]), (11, 12, fol[3]), (12, 12, fol[2]),
        (9, 13, fol[2]), (10, 13, fol[3]), (11, 13, fol[1]),
        # Center soggy amber/brown autumn leaf
        (13, 10, strw[1]), (14, 10, org[2]), (15, 10, strw[2]), (16, 10, wd[2]),
        (13, 11, wd[2]), (14, 11, strw[4]), (15, 11, org[2]), (16, 11, org[1]),
        (13, 12, fol[0]), (14, 12, org[2]), (15, 12, strw[1]), (16, 12, wd[2]),
        (14, 13, wd[2]), (15, 13, org[1]), (12, 14, fol[2]), (13, 14, ms[2]), (16, 14, fol[2]),
        # Upper-right wet forest green leaf
        (17, 8, gl[5]), (18, 8, fol[4]), (19, 8, fol[3]),
        (16, 9, fol[2]), (17, 9, fol[4]), (18, 9, fol[3]), (19, 9, fol[2]), (20, 9, fol[1]),
        (17, 10, fol[0]), (18, 10, fol[3]), (19, 10, fol[2]),
        # Lower-right damp olive/russet leaves
        (18, 11, ms[2]), (19, 11, ms[3]), (20, 11, cw[4]), (21, 11, ms[2]),
        (17, 12, ms[1]), (18, 12, ms[3]), (19, 12, ms[2]), (20, 12, ms[2]), (21, 12, strw[1]), (22, 12, fol[1]),
        (17, 13, fol[2]), (18, 13, ms[1]), (19, 13, strw[1]), (20, 13, wd[2]), (21, 13, fol[1]),
        (17, 14, fol[1]), (18, 14, fol[2]), (19, 14, ms[1]),
    ]
    for lx, ly, lcol in leaf_pixels:
        put(img, lx, ly, lcol)

    # Restore crisp front iron rim lip in front of lower leaf edge
    for x in range(8, 24):
        for y in range(15, 18):
            if (x, y) in rim_mask and not in_ellipse(x, y, 15.5, 13.0, 9.4, 2.5):
                is_edge = any(
                    (x + dx, y + dy) not in rim_mask
                    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    put(img, x, y, st[0])
                else:
                    put(img, x, y, st[5] if x < 14 else (st[4] if x < 20 else st[3]))

    # 6. Arched iron lifting handle & riveted side lugs (clean gap above leaf heap!)
    # Left & right side handle lugs
    fill_rect(img, 3, 11, 5, 14, st[0])
    put(img, 4, 12, st[6])
    put(img, 4, 13, st[4])

    fill_rect(img, 26, 11, 28, 14, st[0])
    put(img, 27, 12, st[4])
    put(img, 27, 13, st[2])

    # Top arch bar + central forged grip collar (y=1..4)
    hline(img, 14, 17, 1, st[0])
    for x in range(11, 21):
        if 14 <= x <= 17:
            put(img, x, 2, st[6] if x <= 15 else st[5])
        else:
            put(img, x, 2, st[0])

    put(img, 10, 3, st[0])
    put(img, 21, 3, st[0])
    for x in range(11, 21):
        if x <= 13:
            put(img, x, 3, st[6])
        elif x <= 16:
            put(img, x, 3, st[5])
        elif x <= 18:
            put(img, x, 3, st[4])
        else:
            put(img, x, 3, st[3])
    hline(img, 11, 20, 4, st[0])

    # Left & right curved iron handle arms
    left_arm = {
        4: {8: st[0], 9: st[6], 10: st[5]},
        5: {7: st[0], 8: st[6], 9: st[4], 10: st[0]},
        6: {6: st[0], 7: st[5], 8: st[4], 9: st[0]},
        7: {5: st[0], 6: st[5], 7: st[4], 8: st[0]},
        8: {4: st[0], 5: st[5], 6: st[3], 7: st[0]},
        9: {4: st[0], 5: st[4], 6: st[3], 7: st[0]},
        10: {4: st[0], 5: st[4], 6: st[2], 7: st[0]},
    }
    right_arm = {
        4: {21: st[3], 22: st[3], 23: st[0]},
        5: {21: st[0], 22: st[3], 23: st[2], 24: st[0]},
        6: {22: st[0], 23: st[3], 24: st[2], 25: st[0]},
        7: {23: st[0], 24: st[3], 25: st[2], 26: st[0]},
        8: {24: st[0], 25: st[3], 26: st[1], 27: st[0]},
        9: {24: st[0], 25: st[2], 26: st[1], 27: st[0]},
        10: {24: st[0], 25: st[2], 26: st[1], 27: st[0]},
    }
    for y in range(4, 11):
        for x, col in left_arm[y].items():
            put(img, x, y, col)
        for x, col in right_arm[y].items():
            put(img, x, y, col)

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-rope-bucket-seat": draw_rope_bucket_seat(),
        "fa-copper-echo-horn": draw_copper_echo_horn(),
        "fa-grate-basket": draw_grate_basket(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()