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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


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


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def draw_upright_loop_hank(img, row_spans, eye_box, tie_y=None):
    crm = PAL["cream"]
    dw = PAL["darkwood"]
    min_y = min(row_spans.keys())
    max_y = max(row_spans.keys())
    ex0, ey0, ex1, ey1 = eye_box

    for y in range(min_y, max_y + 1):
        x0, x1 = row_spans[y]
        mid_x = 0.5 * (x0 + x1)
        for x in range(x0, x1 + 1):
            # Inside the loop eye opening
            if ex0 <= x <= ex1 and ey0 <= y <= ey1:
                put(img, x, y, dw[1] if y < ey1 else dw[0])
                continue

            # Outer boundary check
            is_top = (y == min_y) or (x < row_spans[y - 1][0] or x > row_spans[y - 1][1])
            is_bot = (y == max_y) or (x < row_spans[y + 1][0] or x > row_spans[y + 1][1])
            is_outer = (x == x0) or (x == x1) or is_top or is_bot

            # Inner boundary around the loop eye
            near_eye = (
                (ex0 - 1 <= x <= ex1 + 1)
                and (ey0 - 1 <= y <= ey1 + 1)
                and not ((x in (ex0 - 1, ex1 + 1)) and (y in (ey0 - 1, ey1 + 1)))
            )

            if is_outer:
                put(img, x, y, crm[0])
            elif near_eye:
                # Top-left of eye rim slightly softer dark, inner shadow crisp
                if y == ey1 + 1 and x <= mid_x:
                    put(img, x, y, crm[2])
                elif x == ex1 + 1 and y <= (ey0 + ey1) // 2:
                    put(img, x, y, crm[1])
                else:
                    put(img, x, y, crm[0] if (y == ey0 - 1 or x == ex0 - 1) else crm[1])
            else:
                # Twisted ivory thread bundle shading with top-left light
                rel_x = (x - x0) / max(1.0, float(x1 - x0))
                rel_y = (y - min_y) / max(1.0, float(max_y - min_y))

                if tie_y is not None and y in (tie_y - 1, tie_y + 1):
                    # Pinch shadow above/below horizontal thread tie
                    shade = 2 if rel_x < 0.55 else 1
                elif tie_y is not None and y == tie_y:
                    # Horizontal thread tie band
                    shade = 6 if rel_x < 0.35 else (5 if rel_x < 0.7 else 3)
                else:
                    # Base cylindrical volume + top crown brightness
                    light = (1.0 - rel_x) * 0.68 + (1.0 - rel_y) * 0.32
                    if light > 0.74:
                        shade = 6
                    elif light > 0.56:
                        shade = 5
                    elif light > 0.38:
                        shade = 4
                    elif light > 0.22:
                        shade = 3
                    else:
                        shade = 2

                    # Twisted thread strand grooves
                    strand = (x + y * 2) % 4
                    if strand == 0 and shade >= 3:
                        shade -= 1
                    elif strand == 2 and shade <= 5 and rel_x < 0.45 and rel_y < 0.55:
                        shade += 1

                    # Lower twist crease below loop eye
                    if y > ey1 + 1 and abs(x - mid_x) < 0.8:
                        shade = max(1, shade - 2)

                put(img, x, y, crm[shade])


def make_thread_basket():
    """fa-library-bookbinder-thread-basket: 32x32 px."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow (opaque dark ramp pixels)
    hline(img, 8, 23, 28, asp[0])
    hline(img, 7, 24, 29, asp[0])
    put(img, 7, 29, asp[1])
    put(img, 24, 29, asp[1])
    hline(img, 10, 21, 30, asp[1])
    hline(img, 12, 19, 30, asp[0])

    # 2. Basket back rim & dark woven interior (3/4 top opening ellipse: cx=15.5, cy=15.0, rx=12.5, ry=4.8)
    for y in range(10, 20):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.4
            ny = (y - 15.0) / 4.8
            d_out = nx * nx + ny * ny
            if d_out <= 1.0:
                inx = (x - 15.5) / 10.2
                iny = (y - 15.3) / 3.2
                d_in = inx * inx + iny * iny
                if d_in <= 1.0:
                    # Dark interior back wicker weave
                    if y <= 13:
                        weave = ((x // 2) + y) % 2
                        col = dw[2] if (weave == 0 and x < 16) else dw[1]
                    else:
                        col = dw[0]
                    put(img, x, y, col)
                elif y <= 16:
                    # Back half of rolled braided wicker rim
                    edge_check = ((x - 15.5) / 11.4) ** 2 + ((y - 15.0) / 4.0) ** 2
                    if d_out > 0.84 or y == 10:
                        put(img, x, y, dw[0])
                    elif edge_check < 1.05:
                        put(img, x, y, dw[1])
                    else:
                        braid = (x + y) % 3
                        if x < 14:
                            col = wd[5] if braid == 0 else (dw[5] if braid == 1 else dw[4])
                        elif x < 21:
                            col = dw[4] if braid == 0 else dw[3]
                        else:
                            col = dw[3] if braid == 0 else dw[2]
                        put(img, x, y, col)

    # 3. Three upright thick hanks of ivory binding thread standing like loops inside the basket
    # Center-back tall loop hank
    hank_center = {
        2: (14, 17),
        3: (12, 19),
        4: (11, 20),
        5: (11, 20),
        6: (11, 20),
        7: (11, 20),
        8: (11, 20),
        9: (11, 20),
        10: (11, 20),
        11: (11, 20),
        12: (11, 20),
        13: (12, 19),
        14: (12, 19),
        15: (12, 19),
        16: (12, 19),
        17: (13, 18),
    }
    draw_upright_loop_hank(img, hank_center, eye_box=(15, 6, 16, 10), tie_y=14)

    # Left upright loop hank
    hank_left = {
        5: (7, 10),
        6: (5, 12),
        7: (4, 13),
        8: (4, 13),
        9: (4, 13),
        10: (4, 13),
        11: (4, 13),
        12: (4, 13),
        13: (4, 13),
        14: (5, 12),
        15: (5, 12),
        16: (5, 12),
        17: (5, 12),
        18: (6, 12),
    }
    draw_upright_loop_hank(img, hank_left, eye_box=(8, 9, 9, 12), tie_y=15)

    # Right-front upright loop hank (whose lower body drapes forward over the low front edge)
    hank_right = {
        5: (21, 24),
        6: (19, 26),
        7: (18, 27),
        8: (18, 27),
        9: (18, 27),
        10: (18, 27),
        11: (18, 27),
        12: (18, 27),
        13: (18, 27),
        14: (18, 26),
        15: (18, 26),
        16: (18, 25),
        17: (18, 25),
    }
    draw_upright_loop_hank(img, hank_right, eye_box=(22, 9, 23, 12), tie_y=None)

    # 4. Basket low front woven wicker wall & rolled braided front rim
    wall_spans = {
        15: (3, 28),
        16: (3, 28),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (5, 26),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (6, 25),
        26: (7, 24),
        27: (9, 22),
        28: (11, 20),
    }

    def front_rim_center_y(x):
        nx = max(-1.0, min(1.0, (x - 15.5) / 12.2))
        return 15.0 + 4.4 * math.sqrt(max(0.0, 1.0 - nx * nx))

    # Draw woven front wall below the front rim
    for y in range(15, 29):
        wx0, wx1 = wall_spans[y]
        for x in range(wx0, wx1 + 1):
            rc = front_rim_center_y(x)
            if y < int(math.floor(rc)) - 1:
                continue

            is_left_right = (x == wx0) or (x == wx1)
            is_bot = (y == 28) or (x < wall_spans[y + 1][0] or x > wall_spans[y + 1][1])

            if is_bot or is_left_right:
                put(img, x, y, dw[0])
            else:
                # Cylindrical horizontal lighting + woven wicker ribs
                row_idx = int(round(y - rc))
                col_stake = x in (7, 11, 15, 19, 23)
                checker = ((x // 2) + row_idx) % 2

                if x < 11:
                    base = 4 if checker == 0 else 3
                    if col_stake and checker == 0:
                        base = 5
                elif x < 19:
                    base = 3 if checker == 0 else 2
                    if col_stake and checker == 0:
                        base = 4
                else:
                    base = 2 if checker == 0 else 1
                    if col_stake and checker == 1:
                        base = 1

                # Darken directly under the rolled rim lip and near bottom curve
                if row_idx == 2:
                    base = max(1, base - 2)
                elif y >= 26:
                    base = max(1, base - 1)

                put(img, x, y, dw[base])

    # Draw the continuous rolled braided front rim arc on top of the front wall
    for x in range(3, 29):
        rc = int(round(front_rim_center_y(x)))
        # Inner dark edge of rim
        if 4 <= x <= 27:
            put(img, x, rc - 1, dw[0])
        # Top/front braided roll (2px thick)
        braid = x % 3
        if x in (3, 28):
            put(img, x, rc, dw[0])
            put(img, x, rc + 1, dw[0])
        else:
            if x < 13:
                c_top = wd[5] if braid == 0 else (dw[5] if braid == 1 else dw[4])
                c_low = dw[4] if braid != 2 else dw[3]
            elif x < 21:
                c_top = dw[5] if braid == 0 else (dw[4] if braid == 1 else dw[3])
                c_low = dw[3] if braid != 2 else dw[2]
            else:
                c_top = dw[3] if braid == 0 else dw[2]
                c_low = dw[2] if braid == 0 else dw[1]
            put(img, x, rc, c_top)
            put(img, x, rc + 1, c_low)

    # 5. Draped front portion of the right-front ivory thread hank hanging over the low front edge
    drape_spans = {
        15: (18, 25),
        16: (17, 24),
        17: (16, 24),
        18: (16, 23),
        19: (16, 23),
        20: (17, 22),
        21: (16, 23),
        22: (15, 23),
        23: (15, 23),
        24: (15, 23),
        25: (16, 22),
        26: (16, 22),
        27: (17, 21),
    }

    # Cast shadow from draped hank onto the basket front wall
    for y in range(18, 28):
        _, dx1 = drape_spans[y]
        wx0, wx1 = wall_spans[y]
        for sx in (dx1 + 1, dx1 + 2):
            if wx0 < sx < wx1:
                put(img, sx, y, dw[0] if sx == dx1 + 1 else dw[1])
    for sx in range(17, 22):
        put(img, sx, 28, dw[0])

    # Render draped ivory hank with crest highlight, cinched tie, and bottom loop slit
    for y in range(15, 28):
        x0, x1 = drape_spans[y]
        for x in range(x0, x1 + 1):
            is_left = x == x0
            is_right = x == x1
            is_bot = (y == 27) or (y < 27 and (x < drape_spans[y + 1][0] or x > drape_spans[y + 1][1]))
            is_top_step = (y > 15) and (x < drape_spans[y - 1][0] or x > drape_spans[y - 1][1])

            if is_left or is_right or is_bot or (is_top_step and y >= 21):
                put(img, x, y, crm[0])
                continue

            # Small dark loop slit in the hanging lower skein (x=19, y=22..24)
            if x == 19 and 22 <= y <= 24:
                put(img, x, y, crm[0] if y == 23 else crm[1])
                continue

            rel_x = (x - x0) / max(1.0, float(x1 - x0))
            if y in (16, 17, 18):
                # Cresting upward over the front wicker rim -> catches strong top-left light
                if rel_x < 0.45:
                    shade = 6
                elif rel_x < 0.78:
                    shade = 5
                else:
                    shade = 4
                if (x + y) % 3 == 0 and shade >= 5:
                    shade -= 1
            elif y == 19:
                shade = 3 if rel_x < 0.5 else 2
            elif y == 20:
                # Cinched horizontal thread tie band below rim
                shade = 6 if rel_x < 0.35 else (5 if rel_x < 0.7 else 3)
            elif y == 21:
                shade = 3 if rel_x < 0.5 else 2
            else:
                # Plump hanging skein loop
                if rel_x < 0.32:
                    shade = 6 if y <= 24 else 5
                elif rel_x < 0.58:
                    shade = 5 if y <= 24 else 4
                elif rel_x < 0.80:
                    shade = 4 if y <= 24 else 3
                else:
                    shade = 2
                # Vertical strand grooves & inner crease next to loop slit
                if x == 18 and 22 <= y <= 24:
                    shade = 4
                elif x == 20 and 22 <= y <= 24:
                    shade = 2
                elif (x + y) % 3 == 0 and shade >= 4:
                    shade -= 1

            put(img, x, y, crm[shade])

    return img


def make_open_folio_screen():
    """fa-library-open-folio-screen: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    mp = PAL["maple"]
    crm = PAL["cream"]
    asp = PAL["asphalt"]

    def y_left_top(x):
        return int(round(13.0 - (x - 4) * 5.0 / 11.0))

    def y_mid_front_top(x):
        return int(round(6.0 + (x - 15) * 5.0 / 15.0))

    def y_mid_back_top(x):
        return int(round(2.0 + (x - 18) * 6.0 / 17.0))

    def y_right_top(x):
        return int(round(12.0 - (x - 35) * 5.0 / 9.0))

    # 1. Ground contact shadow following the zigzag lower edges
    for x in range(4, 16):
        yb = y_left_top(x) + 14
        put(img, x, yb + 1, asp[0])
        if x % 2 == 0:
            put(img, x, yb + 2, asp[1])
    for x in range(15, 31):
        yb = y_mid_front_top(x) + 18
        put(img, x, min(31, yb + 1), asp[0])
        if yb + 2 <= 30:
            put(img, x, yb + 2, asp[1])
    for x in range(31, 36):
        yb = int(round(29.0 - (x - 30) * 3.0 / 5.0))
        put(img, x, min(31, yb + 1), asp[0])
    for x in range(35, 45):
        yb = y_right_top(x) + 14
        put(img, x, yb + 1, asp[0])
        if x % 2 == 1:
            put(img, x, yb + 2, asp[1])

    # 2. Right stiff folio cover (shorter wing, x=35..44, height=14, angled back-right '/')
    for x in range(35, 45):
        yt = y_right_top(x)
        yb = yt + 14
        # 2px thick 3/4 top board edge
        put(img, x, yt - 2, mp[0])
        put(img, x, yt - 1, mp[4] if x < 41 else mp[3])
        # Front-right vertical oxblood board face
        for y in range(yt, yb + 1):
            dy = y - yt
            if y == yb or x == 44:
                put(img, x, y, mp[0])
            elif dy == 0:
                put(img, x, y, mp[3])
            elif x == 35:
                put(img, x, y, mp[0] if dy % 3 == 0 else mp[1])
            elif x == 36:
                put(img, x, y, mp[1])
            else:
                # Blind-tooled rectangular inset panel
                in_box_x = 37 <= x <= 42
                in_box_y = 3 <= dy <= 11
                if in_box_x and in_box_y:
                    if x == 37 or dy == 3:
                        col = mp[1]
                    elif x == 42 or dy == 11:
                        col = mp[3]
                    else:
                        col = mp[2] if dy < 9 else mp[1]
                else:
                    col = mp[2] if dy < 10 else mp[1]
                put(img, x, y, col)

    # 3. Back projecting oxblood board of taller middle folio (x=18..35, height=19)
    for x in range(18, 36):
        yt = y_mid_back_top(x)
        yb = yt + 18
        for y in range(yt, yb + 1):
            dy = y - yt
            if y == yt or y == yb or x == 18 or x == 35:
                put(img, x, y, mp[0])
            elif dy == 1:
                # Bright top-facing edge of projecting back oxblood board
                put(img, x, y, mp[5] if x < 28 else mp[4])
            elif x == 34:
                # Projecting fore-edge square of back oxblood board visible past paper block
                put(img, x, y, mp[3] if dy < 10 else mp[2])
            else:
                put(img, x, y, mp[1])

    # 4. Thick cream paper block sandwiched between projecting oxblood boards (x=16..33)
    # 4a. Top plane (head of cream paper block, 5px deep in 3/4 view)
    for x in range(17, 34):
        y_back = int(round(3.0 + (x - 17) * 6.0 / 16.0))
        y_front = y_back + 4
        for y in range(y_back, y_front + 1):
            if x == 17 and y == y_back:
                put(img, x, y, crm[0])
            elif x == 33 and y == y_back:
                put(img, x, y, crm[4])
            else:
                # Crisp lengthwise page-sheet striations on top plane
                sheet_idx = (y - y_back)
                if sheet_idx in (0, 2):
                    col = crm[6] if x < 27 else crm[5]
                elif sheet_idx in (1, 3):
                    col = crm[4] if x < 29 else crm[3]
                else:
                    col = crm[5]
                put(img, x, y, col)

    # 4b. Vertical fore-edge plane of cream paper block (x=30..33, recessed 1-2px inside projecting boards)
    for x in range(30, 34):
        y_top_edge = int(round(9.0 + (33 - x) * 0.5))
        y_bot_edge = int(round(27.0 - (x - 30) * 0.7))
        for y in range(y_top_edge, y_bot_edge + 1):
            if y == y_bot_edge:
                put(img, x, y, crm[0])
            elif y == y_top_edge:
                # Sharp corner highlight separating top head plane from vertical fore-edge
                put(img, x, y, crm[5] if x <= 32 else crm[4])
            else:
                # Horizontal stacked page lines shaded slightly darker than top plane
                stripe = (y + x) % 3
                if x == 31 and y < y_top_edge + 3:
                    col = crm[2]
                elif stripe == 0:
                    col = crm[4] if y < 20 else crm[3]
                elif stripe == 1:
                    col = crm[3] if y < 22 else crm[2]
                else:
                    col = crm[2]
                put(img, x, y, col)

    # 5. Rounded spine cap & front projecting oxblood board of taller middle folio (x=15..30, height=19)
    # Connect curved spine head from front board (15,6) back-right to back board (18,2)
    spine_head = [
        (15, 5, mp[0]), (16, 4, mp[0]), (17, 3, mp[0]),
        (15, 6, mp[5]), (16, 5, mp[5]), (17, 4, mp[4]),
        (16, 6, mp[4]), (17, 5, mp[3]),
    ]
    for sx, sy, scol in spine_head:
        put(img, sx, sy, scol)

    for x in range(15, 31):
        yt = y_mid_front_top(x)
        yb = yt + 18
        # 2px thick 3/4 top edge of front projecting oxblood board
        put(img, x, yt - 1, mp[0] if x in (15, 30) else mp[5])
        for y in range(yt, yb + 1):
            dy = y - yt
            if y == yb or x == 30 or (x == 15 and y == yt):
                put(img, x, y, mp[0])
            elif dy == 0:
                put(img, x, y, mp[5] if x < 24 else mp[4])
            elif x in (15, 16):
                # Spine edge with raised bookbinding bands
                if dy in (3, 7, 11, 15):
                    put(img, x, y, mp[5] if x == 16 else mp[4])
                elif dy in (4, 8, 12, 16):
                    put(img, x, y, mp[1])
                else:
                    put(img, x, y, mp[3] if x == 16 else mp[2])
            else:
                # Broad front oxblood board facing top-left light
                in_frame_x = 19 <= x <= 28
                in_frame_y = 3 <= dy <= 15
                if in_frame_x and in_frame_y:
                    if x == 19 or dy == 3:
                        col = mp[2]
                    elif x == 28 or dy == 15:
                        col = mp[4] if (x + dy < 38) else mp[3]
                    elif 23 <= x <= 24 and 8 <= dy <= 10:
                        # Small central blind-stamped diamond ornament
                        col = mp[5] if (x == 23 and dy == 8) else mp[2]
                    else:
                        col = mp[4] if (x < 23 and dy < 9) else (mp[3] if dy < 13 else mp[2])
                else:
                    col = mp[4] if (x < 23 and dy < 8) else (mp[3] if dy < 14 else mp[2])
                put(img, x, y, col)

    # 6. Left stiff folio cover (shorter wing, x=4..15, height=14, angled forward-left '/')
    for x in range(4, 16):
        yt = y_left_top(x)
        yb = yt + 14
        # 2px thick 3/4 top board edge
        put(img, x, yt - 2, mp[0])
        put(img, x, yt - 1, mp[5] if x < 10 else mp[4])
        for y in range(yt, yb + 1):
            dy = y - yt
            if y == yb or x == 4:
                put(img, x, y, mp[0])
            elif x == 5:
                # Left thick board fore-edge catching top-left light
                put(img, x, y, mp[5] if dy < 7 else mp[4])
            elif dy == 0:
                put(img, x, y, mp[3])
            elif x == 15:
                # Valley hinge crease meeting the middle taller spine
                put(img, x, y, mp[0] if dy % 4 == 0 else mp[1])
            elif x == 14:
                put(img, x, y, mp[1])
            else:
                # Inset blind-tooled rectangular panel on shaded down-right wing
                in_box_x = 7 <= x <= 12
                in_box_y = 3 <= dy <= 11
                if in_box_x and in_box_y:
                    if x == 7 or dy == 3:
                        col = mp[1]
                    elif x == 12 or dy == 11:
                        col = mp[3]
                    else:
                        col = mp[2] if dy < 9 else mp[1]
                else:
                    col = mp[2] if dy < 10 else mp[1]
                put(img, x, y, col)

    return img


def make_spectacle_stand():
    """fa-library-spectacle-stand: 48x32 px."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    wd = PAL["wood"]
    yl = PAL["yellow"]
    gl = PAL["glass"]
    wh = PAL["white"]
    crm = PAL["cream"]
    nv = PAL["navy"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow under short oak foot
    hline(img, 4, 12, 30, asp[0])
    hline(img, 35, 43, 30, asp[0])
    put(img, 3, 29, asp[1])
    put(img, 44, 29, asp[1])
    hline(img, 13, 34, 29, asp[1])
    hline(img, 15, 32, 28, asp[0])

    # 2. Short oak foot (wide 3/4 top deck y=18..24 + sculpted front bracket feet y=25..29)
    oak_top_spans = {
        18: (6, 41),
        19: (5, 42),
        20: (5, 42),
        21: (4, 43),
        22: (4, 43),
        23: (3, 44),
        24: (3, 44),
    }
    for y, (x0, x1) in oak_top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 18 or x == x0 or x == x1:
                put(img, x, y, wd[0])
            elif y == 24:
                # Front bevel highlight of oak top plane
                col = wd[6] if x < 16 else (wd[5] if x < 34 else wd[4])
                put(img, x, y, col)
            else:
                # Warm oak top woodgrain lines
                grain = (x // 3 + y * 2) % 4
                if x < 18:
                    col = wd[6] if grain == 0 else (wd[5] if grain < 3 else wd[4])
                elif x < 32:
                    col = wd[4]
                else:
                    col = wd[5] if grain == 0 else (wd[4] if grain < 3 else wd[3])
                put(img, x, y, col)

    # Molded front face & stubby left/right carved oak bracket feet
    for x in range(3, 45):
        if x in (3, 44):
            vline(img, x, 25, 28, wd[0])
            continue
        # y=25 upper front molding groove
        put(img, x, 25, wd[3] if x < 16 else (wd[2] if x < 34 else wd[2]))
        # y=26..27 carved apron
        for y in (26, 27):
            if x <= 12:
                col = wd[4] if (y == 26 and x < 9) else wd[3]
            elif x >= 35:
                col = wd[3] if y == 26 else wd[2]
            else:
                col = wd[2] if y == 26 else wd[1]
            put(img, x, y, col)
        # y=28..29 bracket feet on left (4..11) and right (36..43), arched cutout in center
        if 4 <= x <= 11:
            put(img, x, 28, wd[2] if x < 9 else wd[1])
            put(img, x, 29, wd[0])
        elif x == 12:
            put(img, x, 28, wd[0])
        elif 13 <= x <= 34:
            put(img, x, 28, wd[0])
        elif x == 35:
            put(img, x, 28, wd[0])
        elif 36 <= x <= 43:
            put(img, x, 28, wd[1])
            put(img, x, 29, wd[0])

    # 3. Open book resting on the center of the oak stand directly below the nose notch (x=11..36)
    # Gull-wing open page arch profile across x=12..35 (gutter dip at x=23..24)
    def page_arch(x):
        d = x - 12 if x <= 23 else 35 - x
        # d=0 is outer fore-edge, d=11 is inner spine gutter
        profile = [1, 0, 0, -1, -1, -1, -1, 0, 0, 1, 1, 2]
        return profile[max(0, min(11, d))]

    # Book dark binding boards peeking 1px around and below the cream page block
    for y in range(18, 27):
        put(img, 11, y, nv[0] if y in (18, 26) else nv[2])
        put(img, 36, y, nv[0] if y in (18, 26) else nv[1])

    for x in range(12, 36):
        a = page_arch(x)
        yt = 17 + a
        y_surf_bot = 23 + a
        y_block_bot = 25 + a

        # Top outline of open book pages
        put(img, x, yt - 1, crm[0])

        # Open page top surface (3/4 perspective)
        for y in range(yt, y_surf_bot + 1):
            dy = y - yt
            if x == 23:
                col = crm[2] if dy % 2 == 0 else crm[3]
            elif x == 24:
                col = crm[1] if dy % 2 == 0 else crm[2]
            elif x < 23:
                # Left open page (brightly lit)
                base = 6 if (14 <= x <= 20) else 5
                if x == 22:
                    base = 4
                # Subtle ink text lines
                if dy in (2, 4) and 14 <= x <= 21 and x != 18:
                    col = crm[3]
                else:
                    col = crm[base]
            else:
                # Right open page
                base = 5 if (26 <= x <= 32) else 4
                if x == 25:
                    base = 3
                if dy in (2, 4) and 26 <= x <= 33 and x != 30:
                    col = crm[2]
                else:
                    col = crm[base]
            put(img, x, y, col)

        # Front page-block thickness (2px) + binding cover bottom edge
        put(img, x, y_surf_bot + 1, crm[3] if x < 23 else crm[2])
        put(img, x, y_block_bot, crm[2] if x < 23 else crm[1])
        put(img, x, y_block_bot + 1, nv[2] if x not in (23, 24) else nv[1])
        put(img, x, y_block_bot + 2, nv[0])

        # Cast subtle shadow from oak book edge onto oak base
        if y_block_bot + 3 <= 27:
            put(img, x, y_block_bot + 3, wd[1])

    # 4. Short brass side-posts anchoring the spectacle frame to the left & right oak deck wings
    # Left brass post & stepped ferrule collar (x=4..8, y=8..22)
    for y in range(9, 21):
        put(img, 5, y, yl[0])
        put(img, 6, y, yl[5] if y < 14 else yl[4])
        put(img, 7, y, yl[2])
        put(img, 8, y, yl[0])
    # Left hinge lug & base collar
    hline(img, 5, 7, 8, yl[0])
    put(img, 5, 9, yl[5])
    put(img, 6, 9, yl[4])
    hline(img, 4, 8, 20, yl[0])
    put(img, 4, 21, yl[0])
    put(img, 5, 21, yl[5])
    put(img, 6, 21, yl[4])
    put(img, 7, 21, yl[2])
    put(img, 8, 21, yl[0])
    hline(img, 4, 8, 22, yl[0])
    put(img, 9, 22, wd[1])

    # Right brass post & stepped ferrule collar (x=39..43, y=8..22)
    for y in range(9, 21):
        put(img, 39, y, yl[0])
        put(img, 40, y, yl[4] if y < 14 else yl[3])
        put(img, 41, y, yl[2])
        put(img, 42, y, yl[0])
    hline(img, 40, 42, 8, yl[0])
    put(img, 41, 9, yl[4])
    put(img, 42, 9, yl[3])
    hline(img, 39, 43, 20, yl[0])
    put(img, 39, 21, yl[0])
    put(img, 40, 21, yl[4])
    put(img, 41, 21, yl[3])
    put(img, 42, 21, yl[1])
    put(img, 43, 21, yl[0])
    hline(img, 39, 43, 22, yl[0])
    put(img, 44, 22, wd[0])

    # 5. Oversized circular reading lenses in a 3/4-depth brass spectacle frame
    # Hand-tuned pixel circle half-widths for crisp 15x15 outer rim and 11x11 inner lens
    outer_hw = {0: 7, 1: 7, 2: 7, 3: 6, 4: 6, 5: 5, 6: 4, 7: 2}
    inner_hw = {0: 5, 1: 5, 2: 5, 3: 4, 4: 3, 5: 2}

    def in_circle(dx, dy, hw_map):
        ady = abs(dy)
        return ady in hw_map and abs(dx) <= hw_map[ady]

    for cx in (14, 33):
        cy_front = 10
        # Build union mask of 2px upward 3/4 brass cylinder extrusion (cy=8, 9) + front rim (cy=10)
        brass_mask = set()
        front_outer = set()
        glass_mask = set()
        for y in range(1, 19):
            for x in range(cx - 8, cx + 9):
                if in_circle(x - cx, y - cy_front, inner_hw):
                    glass_mask.add((x, y))
                if in_circle(x - cx, y - cy_front, outer_hw):
                    front_outer.add((x, y))
                if (
                    in_circle(x - cx, y - 8, outer_hw)
                    or in_circle(x - cx, y - 9, outer_hw)
                    or in_circle(x - cx, y - cy_front, outer_hw)
                ):
                    brass_mask.add((x, y))

        # Render 3/4 brass cylinder & front bezel
        for (x, y) in brass_mask:
            if (x, y) in glass_mask:
                continue
            # Check 4-connected boundary for crisp dark brass outline
            is_edge = any(
                (nx, ny) not in brass_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            near_glass = any(
                (nx, ny) in glass_mask
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            dx = x - cx
            dy = y - cy_front

            if is_edge:
                put(img, x, y, yl[0])
            elif (x, y) not in front_outer:
                # 3/4 top cylindrical brass hood plane (y=2..6)
                if dx < -2:
                    col = yl[5]
                elif dx < 3:
                    col = yl[4]
                else:
                    col = yl[3]
                put(img, x, y, col)
            elif near_glass and dy >= 0 and dx >= 0:
                put(img, x, y, yl[1])
            else:
                # Front circular brass bezel lit from top-left
                angle_score = -dx - dy
                if angle_score >= 5:
                    col = yl[5]
                elif angle_score >= 1:
                    col = yl[4]
                elif angle_score >= -4:
                    col = yl[3]
                else:
                    col = yl[2] if dy < 5 else yl[1]
                put(img, x, y, col)

        # Render oversized circular glass reading lens (with 1px 3/4 inner top brass barrel wall)
        for (x, y) in glass_mask:
            dx = x - cx
            dy = y - cy_front
            if dy == -5 or (dy == -4 and abs(dx) == 3):
                # 3/4 top inner barrel thickness seen inside upper rim
                put(img, x, y, yl[1] if dx <= 0 else yl[2])
                continue
            if dy == -4 or (dy == -3 and abs(dx) == 4):
                # Inner rim shadow on glass
                put(img, x, y, gl[1] if dx < 0 else gl[2])
                continue

            # Convex reading glass gradient + diagonal specular highlights
            diag = dx + dy
            if (dx, dy) in ((-2, -2), (-1, -3), (-3, -1)):
                col = wh[6]
            elif -4 <= diag <= -2 and dx <= 1 and dy <= 1:
                col = gl[6]
            elif diag == 1 and -2 <= dx <= 2:
                col = gl[6] if dx <= 0 else gl[5]
            elif dy >= 3:
                # Lower magnified light focus above open book pages
                col = gl[5] if dx >= -1 else gl[4]
            elif dx + dy < 0:
                col = gl[3]
            else:
                col = gl[4] if dx < 3 else gl[5]
            put(img, x, y, col)

    # 6. High arched brass nose bridge (x=20..27, y=4..8), leaving a distinct nose notch (y=8..16) above the open book
    hline(img, 22, 25, 4, yl[0])
    put(img, 21, 5, yl[0])
    put(img, 22, 5, yl[5])
    put(img, 23, 5, yl[5])
    put(img, 24, 5, yl[4])
    put(img, 25, 5, yl[4])
    put(img, 26, 5, yl[0])

    put(img, 21, 6, yl[4])
    put(img, 22, 6, yl[4])
    put(img, 23, 6, yl[3])
    put(img, 24, 6, yl[3])
    put(img, 25, 6, yl[3])
    put(img, 26, 6, yl[2])

    put(img, 21, 7, yl[3])
    hline(img, 22, 25, 7, yl[0])
    put(img, 26, 7, yl[2])

    put(img, 21, 8, yl[0])
    put(img, 26, 8, yl[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-bookbinder-thread-basket", (32, 32), make_thread_basket()),
        ("fa-library-open-folio-screen", (48, 32), make_open_folio_screen()),
        ("fa-library-spectacle-stand", (48, 32), make_spectacle_stand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()