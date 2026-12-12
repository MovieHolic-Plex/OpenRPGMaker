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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGBS = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


def c(ramp, idx):
    return RAMPS[ramp][idx]


def pset(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        pset(img, x, y, col)


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in locked palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_sandal_unit(img, row_spans, top_y, strap_Side_bias=0):
    """
    Draws one broad golden rush sandal in 3/4 view with a pale woven oval sole,
    golden braided rush border and thick front edge, and a raised red V-strap.
    row_spans: list of (x0, x1) inclusive spans for each row r of the top oval.
    """
    num_rows = len(row_spans)

    # 1. Cast subtle ambient shadow on the reed tray directly under/right of sole
    for r, (x0, x1) in enumerate(row_spans):
        sy = top_y + r + 2
        if 5 <= sy <= 12:
            for sx in range(x0 + 1, x1 + 2):
                if 2 <= sx <= 29:
                    cur = img.getpixel((sx, sy))
                    if cur in RAMPS["moss"]:
                        pset(img, sx, sy, c("moss", 0) if sx > x1 - 1 else c("moss", 1))

    # 2. Extrude 2px thick braided golden rush sole wall below bottom contour
    min_x = min(s[0] for s in row_spans)
    max_x = max(s[1] for s in row_spans)
    mid_x = (min_x + max_x) / 2.0
    for sx in range(min_x, max_x + 1):
        bot_r = -1
        for r, (x0, x1) in enumerate(row_spans):
            if x0 <= sx <= x1:
                bot_r = r
        if bot_r >= 0:
            by = top_y + bot_r
            if sx == min_x or sx == max_x:
                pset(img, sx, by + 1, c("yellow", 0))
            else:
                # Braided rush texture along the front 3D edge
                if sx < mid_x - 1:
                    edge_col = c("yellow", 3) if (sx % 2 == 0) else c("yellow", 4)
                elif sx <= mid_x + 1:
                    edge_col = c("yellow", 2) if (sx % 2 == 0) else c("yellow", 3)
                else:
                    edge_col = c("yellow", 1) if (sx % 2 == 0) else c("yellow", 2)
                pset(img, sx, by + 1, edge_col)
                pset(img, sx, by + 2, c("yellow", 0))

    # 3. Fill top oval: dark golden outline, golden rush rim, pale woven oval footbed
    for r, (x0, x1) in enumerate(row_spans):
        y = top_y + r
        for x in range(x0, x1 + 1):
            is_top = (r == 0) or not (row_spans[r - 1][0] <= x <= row_spans[r - 1][1])
            is_bot = (r == num_rows - 1) or not (row_spans[r + 1][0] <= x <= row_spans[r + 1][1])
            is_left = (x == x0)
            is_right = (x == x1)

            if is_top or is_left or is_right:
                pset(img, x, y, c("yellow", 0))
            elif is_bot:
                # Front lip of golden rush braiding above the vertical front thickness
                lip = c("yellow", 4) if x < mid_x else c("yellow", 3)
                pset(img, x, y, lip)
            elif x == x0 + 1 or (r == 1 and x < x1 - 1):
                # Top-left lit golden rush piping
                pset(img, x, y, c("yellow", 4) if r <= 4 else c("yellow", 3))
            elif x == x1 - 1:
                # Right shaded golden rush piping
                pset(img, x, y, c("yellow", 2) if r >= 3 else c("yellow", 3))
            else:
                # Pale woven oval rush sole interior
                weave = (x + r) % 2
                if r <= 2 and x <= mid_x:
                    pset(img, x, y, c("cream", 6) if weave == 0 else c("cream", 5))
                elif x <= mid_x + 1:
                    pset(img, x, y, c("cream", 5) if weave == 0 else c("straw", 5))
                else:
                    pset(img, x, y, c("straw", 5) if weave == 0 else c("cream", 4))

    # 4. Raised red V-strap (hanao) crossing the pale oval sole + drop shadow underneath
    r_toe = 2
    cx_toe = int(round((row_spans[r_toe][0] + row_spans[r_toe][1]) / 2.0)) + strap_Side_bias
    y_toe = top_y + r_toe

    # Cast shadow on pale oval sole directly under raised arch
    shadow_pts = [
        (cx_toe - 1, y_toe + 2),
        (cx_toe, y_toe + 1),
        (cx_toe, y_toe + 2),
        (cx_toe + 1, y_toe + 2),
        (cx_toe - 2, y_toe + 3),
        (cx_toe + 2, y_toe + 3),
    ]
    for sx, sy in shadow_pts:
        pset(img, sx, sy, c("straw", 2))

    # Raised red arch apex & front toe post
    pset(img, cx_toe, y_toe, c("red", 5))
    pset(img, cx_toe + 1, y_toe, c("red", 4))
    pset(img, cx_toe, y_toe + 1, c("red", 2))

    # Left wing arching up-left and tucking into left rush rim
    pset(img, cx_toe - 1, y_toe, c("red", 5))
    pset(img, cx_toe - 1, y_toe + 1, c("red", 4))
    pset(img, cx_toe - 2, y_toe + 1, c("red", 5))
    pset(img, cx_toe - 2, y_toe + 2, c("red", 3))
    lx_anchor = row_spans[min(r_toe + 3, num_rows - 1)][0] + 1
    pset(img, max(lx_anchor, cx_toe - 3), y_toe + 2, c("red", 3))
    pset(img, max(lx_anchor, cx_toe - 3), y_toe + 3, c("red", 1))
    pset(img, max(lx_anchor - 1, row_spans[min(r_toe + 3, num_rows - 1)][0]), y_toe + 3, c("red", 0))

    # Right wing arching right and tucking into right rush rim
    pset(img, cx_toe + 1, y_toe + 1, c("red", 3))
    pset(img, cx_toe + 2, y_toe + 1, c("red", 4))
    pset(img, cx_toe + 2, y_toe + 2, c("red", 2))
    rx_anchor = row_spans[min(r_toe + 3, num_rows - 1)][1] - 1
    pset(img, min(rx_anchor, cx_toe + 3), y_toe + 2, c("red", 2))
    pset(img, min(rx_anchor, cx_toe + 3), y_toe + 3, c("red", 1))
    pset(img, min(rx_anchor + 1, row_spans[min(r_toe + 3, num_rows - 1)][1]), y_toe + 3, c("red", 0))


def make_nested_straw_sandals():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Contact shadow under flat reed tray
    hline(img, 4, 27, 15, c("ink", 1))
    hline(img, 6, 25, 15, c("ink", 0))
    hline(img, 2, 29, 14, c("ink", 0))

    # Flat reed tray: top plane (y=4..12) + bound wood/reed front rim (y=12..14)
    tray_rows = {
        4: (5, 26),
        5: (3, 28),
        6: (2, 29),
        7: (1, 30),
        8: (1, 30),
        9: (1, 30),
        10: (1, 30),
        11: (2, 29),
        12: (2, 29),
    }
    for y, (x0, x1) in tray_rows.items():
        for x in range(x0, x1 + 1):
            if y == 4 or x == x0 or x == x1:
                pset(img, x, y, c("wood", 0))
            elif y == 5:
                rim_c = c("wood", 5) if x < 15 else (c("wood", 4) if x < 24 else c("wood", 3))
                pset(img, x, y, rim_c)
            elif x == x0 + 1:
                pset(img, x, y, c("wood", 5) if y < 10 else c("wood", 4))
            elif x == x1 - 1:
                pset(img, x, y, c("wood", 2) if y < 9 else c("wood", 1))
            elif y == 12:
                # Upper lip of front bound rim
                lip_c = c("wood", 5) if x < 12 else (c("wood", 4) if x < 21 else c("wood", 3))
                pset(img, x, y, lip_c)
            else:
                # Woven olive-green reed tray surface
                band = ((x // 2) + y) % 2
                if x + y < 20:
                    rc = c("moss", 4) if band == 0 else c("moss", 3)
                elif x < 23:
                    rc = c("moss", 3) if band == 0 else c("moss", 2)
                else:
                    rc = c("moss", 2) if band == 0 else c("moss", 1)
                pset(img, x, y, rc)

    # Front thickness of flat reed tray (y=13..14) with golden reed lashing knots
    pset(img, 2, 13, c("wood", 0))
    pset(img, 29, 13, c("wood", 0))
    for x in range(3, 29):
        fc = c("wood", 3) if x < 12 else (c("wood", 2) if x < 21 else c("wood", 1))
        pset(img, x, 13, fc)
    hline(img, 4, 27, 14, c("wood", 0))

    for tie_x in (7, 13, 19, 25):
        pset(img, tie_x, 12, c("straw", 4) if tie_x < 19 else c("straw", 3))
        pset(img, tie_x, 13, c("straw", 2) if tie_x < 19 else c("straw", 1))

    # Sandal 1 (Left, angled outward top-left, bottom of overlapping fan)
    left_spans = [
        (5, 8),
        (4, 9),
        (3, 10),
        (3, 11),
        (3, 11),
        (4, 12),
        (4, 12),
        (6, 11),
    ]
    draw_sandal_unit(img, left_spans, top_y=2, strap_Side_bias=0)

    # Sandal 2 (Center, upright broad oval, overlapping Left sandal's right edge)
    center_spans = [
        (14, 17),
        (12, 19),
        (11, 20),
        (11, 20),
        (11, 20),
        (11, 20),
        (12, 19),
        (12, 19),
        (13, 18),
    ]
    draw_sandal_unit(img, center_spans, top_y=1, strap_Side_bias=0)

    # Sandal 3 (Right, angled outward top-right, overlapping Center sandal's right edge)
    right_spans = [
        (23, 26),
        (22, 27),
        (21, 28),
        (20, 28),
        (20, 28),
        (19, 27),
        (19, 27),
        (20, 25),
    ]
    draw_sandal_unit(img, right_spans, top_y=2, strap_Side_bias=0)

    return img


def draw_flatbread_wedge(img, col_intervals, tip_xy, cut_x_range, seed_offset):
    """
    Draws one thick triangular flatbread wedge:
    - col_intervals: dict x -> (y_top, y_bot) of top toasted crust plane
    - tip_xy: (tx, ty) outward toasted point
    - cut_x_range: (cx0, cx1) columns whose front bottom edge shows 3px pale cut crumb
    """
    xs = sorted(col_intervals.keys())
    min_x, max_x = xs[0], xs[-1]
    tx, ty = tip_xy
    cx0, cx1 = cut_x_range

    # Subtle contact shadow onto underlying board/bread along left/bottom overlap
    for x in xs:
        yt, yb = col_intervals[x]
        if x == min_x and x > 4:
            for sy in range(yt + 1, yb + 4):
                if 0 <= x - 1 < 32 and 0 <= sy < 16:
                    under = img.getpixel((x - 1, sy))
                    if under[3] == 255:
                        if under in RAMPS["darkwood"]:
                            pset(img, x - 1, sy, c("darkwood", 1))
                        elif under in RAMPS["cha"] or under in RAMPS["floorwood"]:
                            pset(img, x - 1, sy, c("cha", 2))
                        elif under in RAMPS["cream"]:
                            pset(img, x - 1, sy, c("cream", 2))

    # 1. Draw vertical front thickness (pale cut crumb facing front + toasted tip taper)
    for x in xs:
        yt, yb = col_intervals[x]
        if cx0 <= x <= cx1:
            # 3px thick pale cut bread cross-section facing front
            frac = (x - cx0) / max(1, (cx1 - cx0))
            for dy in (1, 2, 3):
                py = yb + dy
                if x == min_x or x == max_x:
                    pset(img, x, py, c("cha", 0))
                else:
                    if dy == 1:
                        col = c("cream", 6) if frac < 0.45 else (c("cream", 5) if frac < 0.8 else c("cream", 4))
                    elif dy == 2:
                        col = c("cream", 5) if frac < 0.4 else (c("cream", 4) if frac < 0.75 else c("cream", 3))
                    else:
                        col = c("cream", 4) if frac < 0.4 else (c("cream", 3) if frac < 0.75 else c("cream", 2))
                    # Small airy crumb pores inside the cut bread face
                    if dy == 2 and ((x + seed_offset) % 3 == 0) and (x != cx0 + 1):
                        col = c("cream", 2) if frac < 0.6 else c("cream", 1)
                    pset(img, x, py, col)
            pset(img, x, yb + 4, c("cream", 0) if cx0 < x < cx1 else c("cha", 0))
        else:
            # Tapered toasted crust thickness near extreme left/right outward point
            dist_tip = abs(x - tx)
            thick = 1 if dist_tip == 0 else 2
            for dy in range(1, thick + 1):
                pset(img, x, yb + dy, c("cha", 2) if dy == 1 else c("cha", 1))
            pset(img, x, yb + thick + 1, c("cha", 0))

    # 2. Draw toasted top triangular surface
    for x in xs:
        yt, yb = col_intervals[x]
        for y in range(yt, yb + 1):
            is_left_outline = (x == min_x)
            is_right_outline = (x == max_x)
            prev_yt, prev_yb = col_intervals.get(x - 1, (99, -99))
            next_yt, next_yb = col_intervals.get(x + 1, (99, -99))
            is_upper_edge = (y == yt) or (y < prev_yt) or (y < next_yt)

            if is_left_outline or is_right_outline or (is_upper_edge and y < yb):
                pset(img, x, y, c("cha", 0))
            elif y == yb and (cx0 < x < cx1):
                # Crisp baked golden-pale crust lip right above the pale cut front face
                lip_c = c("cha", 7) if x < (cx0 + cx1) / 2.0 else c("cha", 6)
                pset(img, x, y, lip_c)
            else:
                # Distance from outward point determines toast darkness
                d = math.hypot(x - tx, y - ty)
                if d <= 2.3:
                    col = c("cha", 2) if (x + y) % 2 == 0 else c("cha", 3)
                elif d <= 4.3:
                    col = c("floorwood", 3) if (x + y) % 2 == 0 else c("cha", 4)
                else:
                    if x < 16:
                        col = c("cha", 6) if (x * 3 + y) % 4 != 0 else c("floorwood", 4)
                    else:
                        col = c("cha", 5) if (x * 3 + y) % 4 != 0 else c("floorwood", 4)

                # Intentional hearth-baked toasted blisters + flour highlights
                hval = (x * 7 + y * 13 + seed_offset * 5) % 17
                if hval == 0 and d > 2.0:
                    col = c("cha", 2)
                elif hval == 1 and d > 3.0:
                    col = c("cha", 7)
                pset(img, x, y, col)


def make_fan_of_flatbreads():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Contact shadow under dark round board
    hline(img, 4, 27, 15, c("ink", 1))
    hline(img, 6, 25, 15, c("ink", 0))
    hline(img, 3, 28, 14, c("ink", 0))

    # Dark round wooden board in 3/4 view (ellipse top y=4..12 + front rim y=13..14)
    cx, cy = 15.5, 8.2
    rx, ry = 14.3, 4.3
    board_cols = {}
    for x in range(1, 31):
        ys = []
        for y in range(3, 13):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                ys.append(y)
        if ys:
            board_cols[x] = (min(ys), max(ys))

    # Board front vertical rim
    b_xs = sorted(board_cols.keys())
    for x in b_xs:
        yt, yb = board_cols[x]
        if x == b_xs[0] or x == b_xs[-1]:
            pset(img, x, yb + 1, c("darkwood", 0))
        else:
            rim_shade = c("darkwood", 4) if x < 11 else (c("darkwood", 3) if x < 19 else (c("darkwood", 2) if x < 25 else c("darkwood", 1)))
            pset(img, x, yb + 1, rim_shade)
            pset(img, x, yb + 2, c("darkwood", 0))

    # Board top plane with dark wood grain
    for x in b_xs:
        yt, yb = board_cols[x]
        for y in range(yt, yb + 1):
            prev_in = (x - 1 in board_cols) and (board_cols[x - 1][0] <= y <= board_cols[x - 1][1])
            next_in = (x + 1 in board_cols) and (board_cols[x + 1][0] <= y <= board_cols[x + 1][1])
            if y == yt or not prev_in or not next_in:
                pset(img, x, y, c("darkwood", 0))
            elif y == yt + 1 and x < 20:
                pset(img, x, y, c("darkwood", 5) if x < 13 else c("darkwood", 4))
            elif y == yb:
                pset(img, x, y, c("darkwood", 4) if x < 16 else c("darkwood", 3))
            else:
                grain = ((x // 4) + y) % 3
                if x < 14:
                    wc = c("darkwood", 4) if grain == 0 else c("darkwood", 3)
                elif x < 23:
                    wc = c("darkwood", 3) if grain != 2 else c("darkwood", 2)
                else:
                    wc = c("darkwood", 2)
                pset(img, x, y, wc)

    # Wedge 1 (Far left, toasted point at (2, 3), pale cut edge facing front x=5..13)
    w1 = {}
    for x in range(2, 14):
        yt = 3 + int(round((x - 2) * 6.0 / 11.0))
        if x < 5:
            yb = 3 + int(round((x - 2) * 5.0 / 3.0))
        else:
            yb = 8 + (1 if x >= 10 else 0)
        w1[x] = (min(yt, yb), max(yt, yb))
    draw_flatbread_wedge(img, w1, tip_xy=(2, 3), cut_x_range=(5, 13), seed_offset=1)

    # Wedge 2 (Mid-left, toasted point at (10, 1), pale cut edge facing front x=9..17)
    w2 = {9: (4, 8), 10: (1, 8)}
    for x in range(11, 18):
        yt = 1 + int(round((x - 10) * 8.0 / 7.0))
        yb = 8 if x < 14 else 9
        w2[x] = (min(yt, yb), max(yt, yb))
    draw_flatbread_wedge(img, w2, tip_xy=(10, 1), cut_x_range=(9, 17), seed_offset=4)

    # Wedge 3 (Mid-right, toasted point at (21, 1), pale cut edge facing front x=14..22)
    w3 = {}
    for x in range(14, 22):
        yt = 8 - int(round((x - 14) * 7.0 / 7.0))
        yb = 9 if x < 19 else 8
        w3[x] = (min(yt, yb), max(yt, yb))
    w3[22] = (4, 8)
    draw_flatbread_wedge(img, w3, tip_xy=(21, 1), cut_x_range=(14, 22), seed_offset=9)

    # Wedge 4 (Far right, toasted point at (29, 3), pale cut edge facing front x=19..26)
    w4 = {}
    for x in range(19, 30):
        yt = 9 - int(round((x - 19) * 6.0 / 10.0))
        if x <= 26:
            yb = 9 if x < 23 else 8
        else:
            yb = 8 - int(round((x - 26) * 5.0 / 3.0))
        w4[x] = (min(yt, yb), max(yt, yb))
    draw_flatbread_wedge(img, w4, tip_xy=(29, 3), cut_x_range=(19, 26), seed_offset=13)

    return img


def make_bellows_market_bag():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Contact shadow under wide flat base
    hline(img, 3, 28, 31, c("ink", 1))
    hline(img, 5, 26, 31, c("ink", 0))
    hline(img, 2, 29, 30, c("ink", 1))
    hline(img, 3, 28, 30, c("ink", 0))

    # 2. Back broad loop handle (y=1..10, x=9..22, with clear transparent inner window at y=4..5)
    hline(img, 11, 20, 1, c("aka", 0))
    pset(img, 10, 2, c("aka", 0))
    hline(img, 11, 15, 2, c("aka", 4))
    hline(img, 16, 19, 2, c("aka", 3))
    pset(img, 20, 2, c("aka", 2))
    pset(img, 21, 2, c("aka", 0))

    pset(img, 9, 3, c("aka", 0))
    hline(img, 10, 12, 3, c("aka", 3))
    hline(img, 13, 18, 3, c("aka", 0))
    hline(img, 19, 21, 3, c("aka", 2))
    pset(img, 22, 3, c("aka", 0))

    for y in range(4, 10):
        # Left leg of back handle
        pset(img, 9, y, c("aka", 0))
        pset(img, 10, y, c("aka", 3))
        pset(img, 11, y, c("aka", 2))
        pset(img, 12, y, c("aka", 0))
        # Right leg of back handle
        pset(img, 19, y, c("aka", 0))
        pset(img, 20, y, c("aka", 2))
        pset(img, 21, y, c("aka", 1))
        pset(img, 22, y, c("aka", 0))

    # 3. Open 3/4 top mouth of bag (y=9..15): hollow suede interior + zigzag bellows side rims
    hline(img, 5, 26, 9, c("aka", 0))
    hline(img, 5, 15, 10, c("aka", 4))
    hline(img, 16, 26, 10, c("aka", 3))
    pset(img, 4, 10, c("aka", 0))
    pset(img, 27, 10, c("aka", 0))

    # Deep dark hollow interior (left in cast shadow, right-back catching angled top-left light)
    for y in range(11, 15):
        for x in range(5, 27):
            if x < 12:
                ic = c("cha", 0) if (x < 9 or y >= 13) else c("cha", 1)
            elif x < 19:
                ic = c("cha", 1) if y <= 12 else c("cha", 0)
            else:
                ic = c("cha", 3) if y == 11 else (c("cha", 2) if y == 12 else c("cha", 1))
            pset(img, x, y, ic)

    # Inner pocket trim stripe inside open cavity for depth
    hline(img, 12, 19, 12, c("cha", 2))
    hline(img, 12, 19, 13, c("cha", 0))

    # Zigzag W-folded accordion side rims along left (x=3..8) and right (x=23..28) of open mouth
    left_mouth_rim = [
        (11, 5, 6, c("aka", 5)),
        (12, 6, 8, c("aka", 4)),
        (13, 4, 6, c("aka", 6)),
        (14, 5, 7, c("aka", 5)),
    ]
    for y, rx0, rx1, rcol in left_mouth_rim:
        pset(img, rx0 - 1, y, c("aka", 0))
        hline(img, rx0, rx1, y, rcol)
        pset(img, rx1 + 1, y, c("cha", 0))

    right_mouth_rim = [
        (11, 25, 26, c("aka", 3)),
        (12, 23, 25, c("aka", 3)),
        (13, 25, 27, c("aka", 4)),
        (14, 24, 26, c("aka", 3)),
    ]
    for y, rx0, rx1, rcol in right_mouth_rim:
        pset(img, rx0 - 1, y, c("cha", 0))
        hline(img, rx0, rx1, y, rcol)
        pset(img, rx1 + 1, y, c("aka", 0))

    # Front leather rim of open mouth (y=15)
    pset(img, 5, 15, c("aka", 0))
    hline(img, 6, 15, 15, c("aka", 6))
    hline(img, 16, 22, 15, c("aka", 5))
    hline(img, 23, 25, 15, c("aka", 4))
    pset(img, 26, 15, c("aka", 0))

    # 4. Deep accordion bellows folds along both sides (y=13..26, 4 stacked 3D pleats per side)
    # Each row tuple: (y, left_outer_x, left_shade_idx, right_outer_x, right_shade_idx)
    bellows_rows = [
        # Pleat 1
        (13, 3, 6, 28, 4),
        (14, 4, 2, 27, 1),
        (15, 5, 1, 26, 1),
        # Pleat 2
        (16, 3, 5, 28, 3),
        (17, 2, 6, 29, 4),
        (18, 3, 2, 28, 1),
        (19, 5, 1, 26, 1),
        # Pleat 3
        (20, 3, 5, 28, 3),
        (21, 2, 6, 29, 4),
        (22, 3, 2, 28, 1),
        (23, 5, 1, 26, 1),
        # Pleat 4
        (24, 3, 5, 28, 3),
        (25, 2, 5, 29, 3),
        (26, 3, 1, 28, 1),
    ]
    for y, lx, l_idx, rx, r_idx in bellows_rows:
        # Left accordion pleat (x = lx .. 6)
        pset(img, lx, y, c("aka", 0))
        for x in range(lx + 1, 7):
            shade = l_idx if x < 6 else max(1, l_idx - 1)
            pset(img, x, y, c("aka", shade))
        # Right accordion pleat (x = 25 .. rx)
        for x in range(25, rx):
            shade = r_idx if x > 25 else max(1, r_idx - 1)
            pset(img, x, y, c("aka", shade))
        pset(img, rx, y, c("aka", 0))

    # 5. Structured russet leather front panel (x=7..24, y=16..26)
    for y in range(16, 27):
        # Vertical piped side seams separating front face from side bellows
        pset(img, 7, y, c("aka", 1) if y < 23 else c("aka", 0))
        pset(img, 24, y, c("aka", 0))
        for x in range(8, 24):
            diag = (x - 8) + (y - 16)
            if diag < 7:
                col = c("aka", 5)
            elif diag < 15:
                col = c("aka", 4)
            elif diag < 21:
                col = c("aka", 3)
            else:
                col = c("aka", 2)
            # Soft top-left leather grain sheen
            if 12 <= x <= 15 and 17 <= y <= 18 and (x + y) % 2 == 0:
                col = c("aka", 6)
            pset(img, x, y, col)

    # Stitched decorative leather panel trim on front face
    for sx in range(10, 22, 2):
        pset(img, sx, 20, c("aka", 6) if sx < 17 else c("aka", 5))
        pset(img, sx, 25, c("aka", 3) if sx < 17 else c("aka", 1))
    for sy in (21, 23):
        pset(img, 9, sy, c("aka", 6))
        pset(img, 22, sy, c("aka", 2))

    # 6. Front broad loop handle arching above rim & riveted to front panel (y=6..19)
    hline(img, 10, 21, 6, c("aka", 0))

    pset(img, 9, 7, c("aka", 0))
    hline(img, 10, 15, 7, c("aka", 6))
    hline(img, 16, 20, 7, c("aka", 5))
    pset(img, 21, 7, c("aka", 4))
    pset(img, 22, 7, c("aka", 0))

    pset(img, 8, 8, c("aka", 0))
    hline(img, 9, 12, 8, c("aka", 5))
    hline(img, 13, 18, 8, c("aka", 4))
    hline(img, 19, 22, 8, c("aka", 3))
    pset(img, 23, 8, c("aka", 0))

    pset(img, 8, 9, c("aka", 0))
    pset(img, 9, 9, c("aka", 5))
    pset(img, 10, 9, c("aka", 4))
    hline(img, 11, 20, 9, c("aka", 0))
    pset(img, 21, 9, c("aka", 3))
    pset(img, 22, 9, c("aka", 2))
    pset(img, 23, 9, c("aka", 0))

    for y in range(10, 19):
        # Left front strap leg + mounting tab
        pset(img, 8, y, c("aka", 0))
        pset(img, 9, y, c("aka", 6) if y < 15 else c("aka", 5))
        pset(img, 10, y, c("aka", 5) if y < 15 else c("aka", 4))
        pset(img, 11, y, c("aka", 0) if y <= 15 else c("aka", 1))

        # Right front strap leg + mounting tab
        pset(img, 20, y, c("aka", 0) if y <= 15 else c("aka", 2))
        pset(img, 21, y, c("aka", 4) if y < 15 else c("aka", 3))
        pset(img, 22, y, c("aka", 3) if y < 15 else c("aka", 2))
        pset(img, 23, y, c("aka", 0))

    # Rounded bottom tab stitches + brass rivets on front handle mounts
    hline(img, 9, 10, 19, c("aka", 1))
    hline(img, 21, 22, 19, c("aka", 0))
    pset(img, 9, 17, c("yellow", 5))
    pset(img, 10, 17, c("yellow", 3))
    pset(img, 21, 17, c("yellow", 4))
    pset(img, 22, 17, c("yellow", 2))

    # 7. Wide flat reinforced saddle-leather base (y=27..29, x=2..29)
    pset(img, 2, 27, c("cha", 0))
    hline(img, 3, 9, 27, c("cha", 5))
    hline(img, 10, 17, 27, c("cha", 4))
    hline(img, 18, 24, 27, c("cha", 3))
    hline(img, 25, 28, 27, c("cha", 2))
    pset(img, 29, 27, c("cha", 0))

    pset(img, 2, 28, c("cha", 0))
    hline(img, 3, 10, 28, c("cha", 4))
    hline(img, 11, 18, 28, c("cha", 3))
    hline(img, 19, 24, 28, c("cha", 2))
    hline(img, 25, 28, 28, c("cha", 1))
    pset(img, 29, 28, c("cha", 0))

    # Corner bumper studs on wide reinforced base
    pset(img, 4, 28, c("cha", 6))
    pset(img, 27, 28, c("cha", 3))

    hline(img, 3, 28, 29, c("cha", 0))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-nested-straw-sandals", (32, 16), make_nested_straw_sandals()),
        ("fa-fan-of-flatbreads", (32, 16), make_fan_of_flatbreads()),
        ("fa-bellows-market-bag", (32, 32), make_bellows_market_bag()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()