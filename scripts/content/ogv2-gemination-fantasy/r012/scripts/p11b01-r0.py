import math
import os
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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def hline(px, w, h, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Color {(r, g, b)} not in locked palette at pixel index {idx}")


def draw_cheese_wheel():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    dw = PAL["darkwood"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    cr = PAL["cream"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the dark wooden board
    hline(px, w, h, 5, 25, 15, ink[0])
    for x in (4, 26, 27):
        put(px, w, h, x, 15, ink[1])
    put(px, w, h, 3, 14, ink[0])
    put(px, w, h, 28, 14, ink[0])
    put(px, w, h, 29, 14, ink[1])
    put(px, w, h, 30, 13, ink[1])

    # 2. Dark wooden serving board (3/4 top-down rounded platter + 2px front thickness)
    hline(px, w, h, 4, 27, 14, dw[0])

    put(px, w, h, 2, 13, dw[0])
    put(px, w, h, 3, 13, dw[0])
    hline(px, w, h, 4, 10, 13, dw[3])
    hline(px, w, h, 11, 19, 13, dw[2])
    hline(px, w, h, 20, 27, 13, dw[1])
    put(px, w, h, 28, 13, dw[0])
    put(px, w, h, 29, 13, dw[0])

    board_spans = {
        5: (4, 27),
        6: (2, 29),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
        10: (1, 30),
        11: (1, 30),
        12: (2, 29),
    }
    for y, (x0, x1) in board_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                y == 5
                or x == x0
                or x == x1
                or (y == 6 and (x <= 3 or x >= 28))
            )
            if is_edge:
                put(px, w, h, x, y, dw[0])
            else:
                base = dw[3] if x < 21 else dw[2]
                put(px, w, h, x, y, base)

    # Board top-left rim sheen and subtle horizontal wood grain
    put(px, w, h, 2, 7, dw[5])
    put(px, w, h, 2, 8, dw[4])
    put(px, w, h, 2, 9, dw[4])
    hline(px, w, h, 21, 25, 6, dw[4])
    hline(px, w, h, 3, 10, 12, dw[4])
    hline(px, w, h, 11, 19, 12, dw[3])
    hline(px, w, h, 22, 27, 8, dw[2])
    hline(px, w, h, 2, 4, 10, dw[4])

    # Cast shadows from wheel and cut wedge onto board top
    for y in range(7, 11):
        hline(px, w, h, 14, 20, y, dw[1])
    hline(px, w, h, 19, 21, 8, dw[2])
    hline(px, w, h, 6, 17, 11, dw[1])
    hline(px, w, h, 8, 16, 12, dw[1])
    hline(px, w, h, 23, 28, 12, dw[1])
    put(px, w, h, 29, 11, dw[1])

    # 3. Big round cheese wheel (x=2..20, top ellipse y=0..7, cylinder height=4 -> bottom y=11)
    # Front-right 1/6th wedge removed (cut A along y=3 for x=12..20, cut B from (12,3) to (14,7))
    top_spans = {
        0: (8, 14),
        1: (5, 17),
        2: (3, 19),
        3: (2, 20),
        4: (2, 12),
        5: (3, 13),
        6: (5, 13),
        7: (8, 14),
    }

    # Draw russet rind front cylinder wall first (4 px deep below intact front rim)
    front_bottom_top = {}
    for y in range(0, 8):
        x0, x1 = top_spans[y]
        for x in range(x0, x1 + 1):
            if x <= 14:
                front_bottom_top[x] = y

    for x, y_top_front in front_bottom_top.items():
        y_bot = y_top_front + 4
        for y in range(y_top_front + 1, y_bot + 1):
            if x == 2 or x == 14 or y == y_bot:
                put(px, w, h, x, y, og[0])
            else:
                if x == 3:
                    col = og[2]
                elif x in (4, 5, 6):
                    col = og[4] if (x in (5, 6) and y == y_top_front + 1) else og[3]
                elif x in (7, 8, 9, 10):
                    col = og[3] if y == y_top_front + 1 else og[2]
                else:
                    col = og[2] if y == y_top_front + 1 else og[1]
                put(px, w, h, x, y, col)

    # Vertical pale cut interior wall inside the wedge notch (below Cut A: y=3, x=12..20)
    for x in range(13, 20):
        for y in range(4, 7):
            if x <= 14:
                col = cr[4] if y == 6 else cr[5]
            elif x <= 17:
                col = cr[6] if y == 4 else cr[5]
            else:
                col = yl[5] if y == 4 else cr[5]
            put(px, w, h, x, y, col)
    # Bottom crease of cut interior resting on the dark board
    hline(px, w, h, 15, 19, 7, yl[0])
    # Outer right russet rind cut thickness at x=20
    for y in range(3, 8):
        put(px, w, h, 20, y, og[0] if y in (3, 7) else og[1])
    put(px, w, h, 19, 7, og[0])

    # Cheese holes (eyes) inside the pale cut interior wall
    put(px, w, h, 15, 5, yl[2])
    put(px, w, h, 16, 5, yl[3])
    put(px, w, h, 18, 4, yl[2])
    put(px, w, h, 17, 6, yl[3])

    # Intact elliptical top face of the yellow cheese wheel
    full_ellipse = {
        0: (8, 14),
        1: (5, 17),
        2: (3, 19),
        3: (2, 20),
        4: (2, 20),
        5: (3, 19),
        6: (5, 17),
        7: (8, 14),
    }
    for y, (x0, x1) in top_spans.items():
        fx0, fx1 = full_ellipse[y]
        for x in range(x0, x1 + 1):
            on_outer_back = (
                y == 0
                or (y == 1 and (x < 8 or x > 14))
                or (y == 2 and (x < 5 or x > 17))
                or (y in (3, 4) and (x == 2 or x == 20))
            )
            on_outer_front = (
                y == 7
                or (y == 6 and x < 8)
                or (y == 5 and x < 5)
            )
            on_cut_a = (y == 3 and x >= 12 and x < 20)
            on_cut_b = (y >= 4 and x == x1)

            if on_outer_back:
                put(px, w, h, x, y, yl[0] if x < 16 else og[0])
            elif on_cut_a:
                put(px, w, h, x, y, yl[2] if x < 18 else og[2])
            elif on_cut_b:
                put(px, w, h, x, y, yl[2] if y < 7 else og[2])
            elif on_outer_front:
                # Warm russet-golden rim transitioning top ellipse to russet vertical side
                put(px, w, h, x, y, og[4] if x <= 9 else og[3])
            else:
                # Broad golden-yellow top ellipse shaded top-left -> bottom-right
                dist_tl = (x - 6) * 0.6 + (y - 2) * 1.1
                if dist_tl < 2.2:
                    col = yl[5]
                elif dist_tl < 6.2:
                    col = yl[4]
                else:
                    col = yl[3]
                # Subtle warm russet wax inner rim near perimeter
                if x == fx0 + 1 or x == fx1 - 1 or y == 1:
                    if col == yl[3]:
                        col = og[4]
                put(px, w, h, x, y, col)

    # 4. Matching cut triangular wedge lying just forward-right of the gap (x=22..29, y=6..12)
    wedge_pixels = [
        # y = 6: back-top outline
        (25, 6, yl[0]), (26, 6, yl[0]), (27, 6, yl[0]), (28, 6, og[0]),
        # y = 7: tip + golden top + right russet rim
        (22, 7, yl[0]), (23, 7, yl[0]), (24, 7, yl[0]),
        (25, 7, yl[5]), (26, 7, yl[5]), (27, 7, yl[4]), (28, 7, og[3]), (29, 7, og[0]),
        # y = 8: pale cut corner + golden top + russet rim
        (22, 8, yl[0]), (23, 8, cr[6]), (24, 8, yl[4]),
        (25, 8, yl[4]), (26, 8, yl[4]), (27, 8, yl[3]), (28, 8, og[3]), (29, 8, og[0]),
        # y = 9: pale cut face with cheese hole + front tip + russet cylinder side
        (22, 9, yl[0]), (23, 9, cr[5]), (24, 9, yl[2]), (25, 9, cr[6]),
        (26, 9, yl[3]), (27, 9, og[3]), (28, 9, og[2]), (29, 9, og[0]),
        # y = 10: lower pale cut face with second hole + russet side
        (22, 10, yl[0]), (23, 10, cr[4]), (24, 10, cr[5]), (25, 10, yl[3]),
        (26, 10, cr[5]), (27, 10, og[2]), (28, 10, og[1]), (29, 10, og[0]),
        # y = 11: bottom left outline + front corner + russet base
        (23, 11, yl[0]), (24, 11, yl[0]), (25, 11, cr[4]), (26, 11, cr[4]),
        (27, 11, og[1]), (28, 11, og[0]),
        # y = 12: frontmost bottom outline
        (25, 12, yl[0]), (26, 12, yl[0]), (27, 12, og[0]),
    ]
    for x, y, col in wedge_pixels:
        put(px, w, h, x, y, col)

    return img


def draw_butter_churn():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    cr = PAL["cream"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    kr = PAL["kuro"]
    ink = PAL["ink"]

    # 1. Ground contact shadow ellipse (opaque dark shades, shifted slightly bottom-right)
    put(px, w, h, 3, 27, ink[1])
    hline(px, w, h, 27, 28, 27, ink[1])
    hline(px, w, h, 4, 6, 28, ink[1])
    hline(px, w, h, 25, 26, 28, ink[0])
    hline(px, w, h, 27, 28, 28, ink[1])
    hline(px, w, h, 5, 9, 29, ink[0])
    hline(px, w, h, 22, 26, 29, ink[0])
    put(px, w, h, 27, 29, ink[1])
    hline(px, w, h, 8, 10, 30, ink[1])
    hline(px, w, h, 11, 22, 30, ink[0])
    hline(px, w, h, 23, 24, 30, ink[1])

    # 2. Tall tapered coopered stave body narrowing toward the top, standing on broad foot
    body_spans = {
        10: (8, 23),
        11: (8, 23),
        12: (8, 23),
        13: (7, 24),
        14: (7, 24),
        15: (7, 24),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (4, 27),  # broad sturdy foot chime flare
        27: (5, 26),
        28: (7, 24),
        29: (10, 21),
    }

    def hoop_dy(x):
        d = abs(x - 15.5)
        if d > 6.5:
            return 0
        if d > 3.5:
            return 1
        return 2

    upper_hoop_y0 = 15
    lower_hoop_y0 = 21
    stave_seams_u = (0.19, 0.39, 0.61, 0.82)

    for y in range(10, 30):
        x0, x1 = body_spans[y]
        span = float(x1 - x0)
        seam_xs = {}
        for idx, u_s in enumerate(stave_seams_u):
            sx = int(round(x0 + u_s * span))
            seam_xs[sx] = idx

        next_x0, next_x1 = body_spans.get(y + 1, (99, -99))
        prev_x0, prev_x1 = body_spans.get(y - 1, (x0, x1))

        for x in range(x0, x1 + 1):
            is_outline = (
                x == x0
                or x == x1
                or y == 29
                or x < next_x0
                or x > next_x1
                or x < prev_x0
                or x > prev_x1
            )
            if is_outline:
                put(px, w, h, x, y, cr[0])
                continue

            u = (x - x0) / span
            # Cylindrical cream wood shading from top-left light
            if u < 0.14:
                shade = 4
            elif u < 0.38:
                shade = 6 if (0.20 <= u <= 0.30 and y < 23) else 5
            elif u < 0.61:
                shade = 5 if (u < 0.46 and y < 18) else 4
            elif u < 0.82:
                shade = 3
            else:
                shade = 1 if (u > 0.90 and y > 20) else 2

            # Broad foot chime subtle bevel highlight & lower grounding shade
            if y == 26 and x in (5, 6, 7):
                shade = min(6, shade + 1)
            if (y == 28 and 10 <= x <= 21) or (y == 27 and (x <= 8 or x >= 23)):
                shade = max(1, shade - 1)

            # Vertical stave plank grooves and adjacent plank catch-lights
            if x in seam_xs:
                s_idx = seam_xs[x]
                shade = 2 if s_idx <= 1 else 1
            elif (x - 1) in seam_xs and y < 27:
                s_idx = seam_xs[x - 1]
                if s_idx == 0:
                    shade = 6
                elif s_idx == 1 and y < 22:
                    shade = min(6, shade + 1)

            # 1px cast shadow immediately beneath each iron hoop
            dy = hoop_dy(x)
            if y == upper_hoop_y0 + dy + 2 or y == lower_hoop_y0 + dy + 2:
                shade = max(1, shade - 2 if shade >= 5 else shade - 1)

            put(px, w, h, x, y, cr[shade])

    # 3. Two flush curved dark iron hoops across the front (2px tall bands + rivets)
    for hoop_y0 in (upper_hoop_y0, lower_hoop_y0):
        for x in range(4, 28):
            dy = hoop_dy(x)
            for row_off in (0, 1):
                y = hoop_y0 + dy + row_off
                if y not in body_spans:
                    continue
                x0, x1 = body_spans[y]
                if x < x0 or x > x1:
                    continue
                u = (x - x0) / float(x1 - x0)
                if x == x0 or x == x1:
                    col = kr[0]
                elif row_off == 0:
                    if 0.21 <= u <= 0.30:
                        col = kr[5]
                    elif 0.14 <= u <= 0.44:
                        col = kr[4]
                    elif 0.44 < u <= 0.68:
                        col = kr[3]
                    elif u < 0.14:
                        col = kr[2]
                    else:
                        col = kr[1]
                else:
                    if 0.16 <= u <= 0.44:
                        col = kr[2]
                    elif 0.44 < u <= 0.70:
                        col = kr[1]
                    else:
                        col = kr[0]
                put(px, w, h, x, y, col)

        # Crisp iron rivets on each hoop
        dy_l = hoop_dy(11)
        put(px, w, h, 11, hoop_y0 + dy_l, kr[6])
        dy_r = hoop_dy(20)
        put(px, w, h, 20, hoop_y0 + dy_r, kr[4])

    # 4. 3/4 Top plane (y=7..13): thick cream stave rim encircling recessed round wooden lid
    # Back top outline & stave rim
    hline(px, w, h, 12, 19, 7, cr[0])

    put(px, w, h, 10, 8, cr[0])
    put(px, w, h, 11, 8, cr[0])
    hline(px, w, h, 12, 16, 8, cr[5])
    hline(px, w, h, 17, 19, 8, cr[4])
    put(px, w, h, 20, 8, cr[0])
    put(px, w, h, 21, 8, cr[0])

    put(px, w, h, 9, 9, cr[0])
    put(px, w, h, 10, 9, cr[6])
    put(px, w, h, 11, 9, cr[5])
    hline(px, w, h, 12, 19, 9, wd[1])  # inner shadow cast onto recessed lid
    put(px, w, h, 20, 9, cr[4])
    put(px, w, h, 21, 9, cr[3])
    put(px, w, h, 22, 9, cr[0])

    # Row 10: widest equator of top lid + rim
    put(px, w, h, 8, 10, cr[0])
    put(px, w, h, 9, 10, cr[6])
    put(px, w, h, 10, 10, wd[2])
    hline(px, w, h, 11, 13, 10, cd[5])
    hline(px, w, h, 14, 17, 10, cd[4])
    hline(px, w, h, 18, 20, 10, cd[3])
    put(px, w, h, 21, 10, wd[1])
    put(px, w, h, 22, 10, cr[3])
    put(px, w, h, 23, 10, cr[0])

    # Row 11: lower half of recessed wooden lid + dasher cast shadow to bottom-right
    put(px, w, h, 9, 11, cr[3])
    put(px, w, h, 10, 11, cr[6])
    hline(px, w, h, 11, 13, 11, cd[4])
    hline(px, w, h, 14, 17, 11, cd[3])
    hline(px, w, h, 18, 19, 11, wd[2])  # cast shadow of upright dasher on lid
    put(px, w, h, 20, 11, cd[2])
    put(px, w, h, 21, 11, cr[4])
    put(px, w, h, 22, 11, cr[2])

    # Row 12: bright front cream stave rim lip
    put(px, w, h, 10, 12, cr[2])
    hline(px, w, h, 11, 15, 12, cr[6])
    hline(px, w, h, 16, 18, 12, cr[5])
    hline(px, w, h, 19, 20, 12, cr[4])
    put(px, w, h, 21, 12, cr[1])

    # Row 13 & 14: crisp front lip border separating top plane from front vertical staves
    hline(px, w, h, 12, 15, 13, cr[2])
    hline(px, w, h, 16, 19, 13, cr[1])
    hline(px, w, h, 12, 15, 14, cr[4])
    hline(px, w, h, 16, 19, 14, cr[3])

    # 5. Center splash collar on lid & thick upright wooden dasher handle (x=14..17, y=1..11)
    # Raised wooden collar surrounding the lid center hole
    put(px, w, h, 13, 10, cd[1])
    put(px, w, h, 18, 10, wd[0])
    put(px, w, h, 13, 11, cd[2])
    put(px, w, h, 14, 11, cd[5])
    put(px, w, h, 15, 11, cd[4])
    put(px, w, h, 16, 11, cd[3])
    put(px, w, h, 17, 11, cd[2])
    put(px, w, h, 18, 11, wd[1])
    hline(px, w, h, 14, 17, 12, cr[5])  # front stave lip remains intact in front of lid collar

    # Dark fitted hole grommet right around dasher base at y=10
    put(px, w, h, 14, 10, wd[0])
    put(px, w, h, 15, 10, cd[4])
    put(px, w, h, 16, 10, cd[2])
    put(px, w, h, 17, 10, wd[0])

    # Thick upright wooden dasher pole (4px wide: x=14..17, y=1..9)
    put(px, w, h, 15, 1, cd[0])
    put(px, w, h, 16, 1, cd[0])

    # Visible 3/4 top circular end-grain of dasher handle at y=2
    put(px, w, h, 14, 2, cd[0])
    put(px, w, h, 15, 2, cd[6])
    put(px, w, h, 16, 2, cd[5])
    put(px, w, h, 17, 2, wd[0])

    put(px, w, h, 14, 3, cd[0])
    put(px, w, h, 15, 3, cd[5])
    put(px, w, h, 16, 3, cd[4])
    put(px, w, h, 17, 3, wd[0])

    # Subtle turned grip groove at y=4
    put(px, w, h, 14, 4, wd[0])
    put(px, w, h, 15, 4, cd[3])
    put(px, w, h, 16, 4, cd[2])
    put(px, w, h, 17, 4, wd[0])

    # Main vertical dasher shaft plunging down into the lid
    for y in range(5, 10):
        put(px, w, h, 14, y, cd[0])
        put(px, w, h, 15, y, cd[6] if y <= 6 else cd[5])
        put(px, w, h, 16, y, cd[3] if y <= 8 else cd[2])
        put(px, w, h, 17, y, wd[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-cheese-wheel", (32, 16), draw_cheese_wheel()),
        ("fa-market-butter-churn", (32, 32), draw_butter_churn()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()