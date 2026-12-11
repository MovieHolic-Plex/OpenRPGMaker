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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def get_a(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))[3]
    return 0


def in_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette"
                )


def draw_wicker_hound_travel_bed():
    """32x32 low oval wicker bed with deep front scoop, russet wool pad, and 2 broad side loops."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    straw = PAL["straw"]
    brick = PAL["brick"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    cx = 15.5

    # 1. Soft opaque contact shadow underneath the oval bed
    for y in range(21, 31):
        for x in range(2, 30):
            if in_ellipse(x, y, cx, 24.6, 13.4, 5.2):
                put(img, x, y, pave[0])
            if in_ellipse(x, y, cx, 24.3, 12.0, 4.4):
                put(img, x, y, ink[0])

    # Helper geometry for tapered oval wicker tub
    # Top rim: cy=13.0, rx=13.2, ry=5.0
    # Bottom base: cy=21.8, rx=12.0, ry=5.0
    def scoop_drop(x):
        dist = abs(x - cx)
        if dist >= 6.5:
            return 0.0
        u = dist / 6.5
        return 5.2 * (1.0 - u * u)

    # 2. Back rim & inner back wicker wall
    for y in range(7, 20):
        for x in range(2, 30):
            if in_ellipse(x, y, cx, 13.0, 13.2, 5.1):
                if in_ellipse(x, y, cx, 13.4, 11.2, 3.8):
                    # Inner back wicker wall visible above wool pad
                    nx = (x - cx) / 11.2
                    shade = straw[2] if nx < -0.15 else straw[1]
                    if (x + y) % 3 == 0 and y < 12:
                        shade = straw[3] if nx < -0.15 else straw[2]
                    put(img, x, y, shade)
                else:
                    # Back & side braided rim top
                    nx = (x - cx) / 13.2
                    ny = (y - 13.0) / 5.1
                    if ny < -0.2 and nx < 0.25:
                        col = straw[5] if (x % 2 == 0) else straw[4]
                    elif nx < 0.0:
                        col = straw[4]
                    elif nx < 0.55:
                        col = straw[3]
                    else:
                        col = straw[2]
                    put(img, x, y, col)

    # Outline top back arc of basket rim
    for y in range(7, 15):
        for x in range(2, 30):
            if in_ellipse(x, y, cx, 13.0, 13.2, 5.1):
                if (
                    not in_ellipse(x, y - 1, cx, 13.0, 13.2, 5.1)
                    or not in_ellipse(x - 1, y, cx, 13.0, 13.2, 5.1)
                    or not in_ellipse(x + 1, y, cx, 13.0, 13.2, 5.1)
                ):
                    put(img, x, y, straw[0])

    # 3. Plush russet wool pad inside cavity and bulging into the front scoop
    for y in range(10, 24):
        for x in range(4, 28):
            if in_ellipse(x, y, cx, 16.0, 11.1, 5.3):
                # Keep pad inside outer basket lateral bounds
                if not in_ellipse(x, y, cx, 17.5, 11.8, 7.8):
                    continue
                nx = (x - cx) / 11.1
                ny = (y - 15.2) / 5.3
                light = -0.55 * nx - 0.65 * ny
                if light > 0.36:
                    col = brick[5]
                elif light > 0.08:
                    col = brick[4]
                elif light > -0.24:
                    col = brick[3]
                else:
                    col = brick[2]

                # Soft wool fleece texture highlights on top-left dome
                if light > 0.25 and ((x * 3 + y * 5) % 7 in (0, 1)) and y <= 17:
                    col = brick[6]
                put(img, x, y, col)

    # Quilted wool tufts & soft fold lines on the russet pad
    tufts = [(10, 14), (15, 15), (20, 14), (13, 18), (18, 18)]
    for tx, ty in tufts:
        put(img, tx, ty, brick[1])
        put(img, tx + 1, ty, brick[2])
        put(img, tx - 1, ty - 1, brick[6] if tx < 17 else brick[5])

    # Dark russet outline around top/back edge of wool pad where it meets inner wicker wall
    for x in range(5, 27):
        for y in range(10, 15):
            if in_ellipse(x, y, cx, 16.0, 11.1, 5.3) and not in_ellipse(
                x, y - 1, cx, 16.0, 11.1, 5.3
            ):
                put(img, x, y, brick[0])

    #Russet pad front lip outline where exposed in the front scoop
    for x in range(9, 23):
        for y in range(19, 24):
            if in_ellipse(x, y, cx, 16.0, 11.1, 5.3) and not in_ellipse(
                x, y + 1, cx, 16.0, 11.1, 5.3
            ):
                put(img, x, y, brick[0])
                put(img, x, y - 1, brick[2])

    # 4. Front & side wicker exterior wall with deep front U-scoop
    wall_mask = set()
    scoop_rim_mask = set()

    for x in range(2, 30):
        # Compute top front rim y and bottom base y at this x
        dx_top = abs(x - cx) / 13.2
        dx_bot = abs(x - cx) / 12.1
        if dx_top > 1.0 and dx_bot > 1.0:
            continue

        y_top_front = 13.0 + 5.1 * math.sqrt(max(0.0, 1.0 - min(1.0, dx_top) ** 2))
        y_top_back = 13.0 - 5.1 * math.sqrt(max(0.0, 1.0 - min(1.0, dx_top) ** 2))
        y_scooped = y_top_front + scoop_drop(x)

        if dx_bot <= 1.0:
            y_bot_front = 22.0 + 5.0 * math.sqrt(max(0.0, 1.0 - dx_bot ** 2))
        else:
            y_bot_front = 20.0

        # Side wrap near extreme left/right connects from mid-ellipse down to base
        y_start = int(round(y_scooped))
        if abs(x - cx) > 10.6:
            y_start = min(y_start, int(round(max(12.0, y_top_back + 2.0))))
        y_end = int(round(y_bot_front))

        for y in range(y_start, y_end + 1):
            wall_mask.add((x, y))
            if y <= int(round(y_scooped)) + 1:
                scoop_rim_mask.add((x, y))

    # Paint woven wicker exterior wall
    for (x, y) in wall_mask:
        nx = (x - cx) / 13.0
        row = y // 2
        weave_phase = (x + (row % 2) * 2) % 4
        if nx < -0.35:
            base_idx = 4
        elif nx < 0.25:
            base_idx = 3
        elif nx < 0.65:
            base_idx = 2
        else:
            base_idx = 1

        if weave_phase in (0, 1):
            idx = min(5, base_idx + (1 if (y % 2 == 0) else 0))
        else:
            idx = max(1, base_idx - (1 if (y % 2 == 1) else 0))

        # Braided rim trim along front rim and dipping into the scoop
        if (x, y) in scoop_rim_mask:
            twist = (x + y) % 2
            if nx < -0.2:
                idx = 5 if twist == 0 else 4
            elif nx < 0.35:
                idx = 4 if twist == 0 else 3
            else:
                idx = 3 if twist == 0 else 2

        put(img, x, y, straw[idx])

    # Crisp wicker dark outline along outer edges, base, and scooped threshold rim
    for (x, y) in wall_mask:
        is_bottom = (x, y + 1) not in wall_mask
        is_left = (x - 1, y) not in wall_mask and x < 15
        is_right = (x + 1, y) not in wall_mask and x > 16
        is_scoop_top = (x, y - 1) not in wall_mask and 8 <= x <= 23
        if is_bottom or is_left or is_right or is_scoop_top:
            put(img, x, y, straw[0])
        elif (x, y + 2) not in wall_mask and (x % 2 == 0):
            # Subtle braided base foot roll
            put(img, x, y, straw[2] if x < 17 else straw[1])

    # 5. Two broad carrying loops rising above the left and right sides
    # Left loop: x=1..6, y=4..14 with 2x4 open hole at x=3..4, y=6..9
    left_loop_solid = [
        (2, 4), (3, 4), (4, 4), (5, 4),
        (1, 5), (2, 5), (3, 5), (4, 5), (5, 5), (6, 5),
        (1, 6), (2, 6), (5, 6), (6, 6),
        (1, 7), (2, 7), (5, 7), (6, 7),
        (1, 8), (2, 8), (5, 8), (6, 8),
        (1, 9), (2, 9), (5, 9), (6, 9),
        (1, 10), (2, 10), (3, 10), (4, 10), (5, 10), (6, 10),
        (1, 11), (2, 11), (3, 11), (4, 11), (5, 11),
        (2, 12), (3, 12), (4, 12),
        (2, 13), (3, 13),
    ]
    left_hole = {(3, 6), (4, 6), (3, 7), (4, 7), (3, 8), (4, 8), (3, 9), (4, 9)}
    for hx, hy in left_hole:
        put(img, hx, hy, TRANSPARENT)

    left_set = set(left_loop_solid)
    for (lx, ly) in left_loop_solid:
        # Check if bordering transparent or hole for outline
        border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = lx + dx, ly + dy
            if (nx, ny) in left_hole or (
                (nx, ny) not in left_set and ly <= 10 and get_a(img, nx, ny) == 0
            ):
                border = True
        if lx == 1 or ly == 4 or (lx in (2, 5) and 6 <= ly <= 9 and False):
            border = True
        if border:
            put(img, lx, ly, straw[0])
        else:
            col = straw[5] if (ly <= 7 and lx <= 4) else straw[4]
            if (lx + ly) % 2 == 1 and ly >= 8:
                col = straw[3]
            put(img, lx, ly, col)
    # Ensure crisp inner & outer outline on left loop while preserving 1-2px woven band body
    for ly in range(6, 10):
        put(img, 1, ly, straw[0])
        put(img, 2, ly, straw[5] if ly < 8 else straw[4])
        put(img, 5, ly, straw[3])
        put(img, 6, ly, straw[0])
    for lx in (3, 4):
        put(img, lx, 4, straw[0])
        put(img, lx, 5, straw[5])
        put(img, lx, 10, straw[0])
        put(img, lx, 11, straw[4])
    put(img, 2, 4, straw[0])
    put(img, 5, 4, straw[0])
    put(img, 1, 5, straw[0])
    put(img, 2, 5, straw[5])
    put(img, 5, 5, straw[4])
    put(img, 6, 5, straw[0])
    put(img, 1, 10, straw[0])
    put(img, 2, 10, straw[4])
    put(img, 5, 10, straw[3])
    put(img, 6, 10, straw[0])
    put(img, 1, 11, straw[0])
    put(img, 2, 11, straw[4])
    put(img, 2, 12, straw[0])
    put(img, 3, 12, straw[3])

    # Right carrying loop: mirrored at x=25..30, y=4..13 (shaded slightly darker on right)
    right_hole = {(27, 6), (28, 6), (27, 7), (28, 7), (27, 8), (28, 8), (27, 9), (28, 9)}
    for hx, hy in right_hole:
        put(img, hx, hy, TRANSPARENT)

    for ly in range(6, 10):
        put(img, 25, ly, straw[0])
        put(img, 26, ly, straw[4] if ly < 8 else straw[3])
        put(img, 29, ly, straw[2])
        put(img, 30, ly, straw[0])
    for rx in (27, 28):
        put(img, rx, 4, straw[0])
        put(img, rx, 5, straw[4])
        put(img, rx, 10, straw[0])
        put(img, rx, 11, straw[3])
    put(img, 26, 4, straw[0])
    put(img, 29, 4, straw[0])
    put(img, 25, 5, straw[0])
    put(img, 26, 5, straw[4])
    put(img, 29, 5, straw[3])
    put(img, 30, 5, straw[0])
    put(img, 25, 10, straw[0])
    put(img, 26, 10, straw[3])
    put(img, 29, 10, straw[2])
    put(img, 30, 10, straw[0])
    put(img, 30, 11, straw[0])
    put(img, 29, 11, straw[2])
    put(img, 29, 12, straw[0])
    put(img, 28, 12, straw[2])

    return img


def draw_hunters_corner_settle():
    """48x32 L-shaped pine corner settle with continuous slatted back, green corner cushion, open front, thick feet."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    pine = PAL["cha"]
    grn = PAL["green"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadows under the L-shaped bench footprint (leaving open arch space above floor)
    draw.rectangle([20, 25, 45, 26], fill=pave[0])
    draw.rectangle([21, 26, 44, 26], fill=ink[0])
    draw.rectangle([3, 29, 19, 30], fill=pave[0])
    draw.rectangle([4, 30, 18, 30], fill=ink[0])
    # Diagonal shadow step connecting inner L-corner on floor
    draw.polygon([(18, 29), (22, 25), (23, 26), (19, 30)], fill=pave[0])

    # 2. Recessed back legs peeking from under the open rear corners
    draw.rectangle([38, 23, 40, 25], fill=pine[1])
    draw.rectangle([38, 23, 38, 25], fill=pine[0])
    draw.rectangle([9, 14, 11, 25], fill=pine[1])

    # 3. Back-right horizontal wing: continuous slatted back (x=8..45, y=2..13)
    # Corner post (x=8..11) and right end post (x=42..45)
    draw.rectangle([8, 2, 11, 14], fill=pine[4])
    draw.line([(8, 2), (8, 14)], fill=pine[0])
    draw.line([(11, 5), (11, 13)], fill=pine[0])

    draw.rectangle([42, 2, 45, 26], fill=pine[4])
    draw.line([(42, 5), (42, 13)], fill=pine[0])
    draw.line([(45, 2), (45, 26)], fill=pine[0])
    draw.line([(43, 3), (43, 25)], fill=pine[5])
    draw.line([(44, 5), (44, 25)], fill=pine[3])

    # Top backrest rail (horizontal section x=8..45, y=2..5)
    draw.line([(8, 2), (45, 2)], fill=pine[0])
    draw.line([(9, 3), (32, 3)], fill=pine[7])
    draw.line([(33, 3), (44, 3)], fill=pine[6])
    draw.line([(9, 4), (44, 4)], fill=pine[5])
    draw.line([(11, 5), (42, 5)], fill=pine[0])

    # Bottom backrest rail (horizontal section x=11..42, y=12..13)
    draw.line([(11, 12), (42, 12)], fill=pine[0])
    draw.line([(11, 13), (42, 13)], fill=pine[3])

    # 6 vertical pine slats (y=6..11) with open 1px transparent gaps between them
    slat_xs = [13, 18, 23, 28, 33, 38]
    for i, sx in enumerate(slat_xs):
        lit = pine[6] if i < 4 else pine[5]
        mid = pine[4] if i < 5 else pine[3]
        for sy in range(6, 12):
            put(img, sx, sy, pine[0])
            put(img, sx + 1, sy, lit if sy < 10 else mid)
            put(img, sx + 2, sy, mid)
            put(img, sx + 3, sy, pine[0])

    # 4. Left forward wing: continuous slatted back wrapping 90 degrees forward (x=3..10)
    # Column-by-column oblique 3/4 construction from back corner (x=10) to front-left post (x=3..5)
    left_rail_cols = {
        9: (3, 7, 14),
        8: (5, 9, 16),
        7: (7, 11, 18),
        6: (9, 13, 20),
    }
    for lx, (yt, yb_top, y_low) in left_rail_cols.items():
        # Top rail top plane stepping forward
        put(img, lx, yt, pine[0])
        put(img, lx, yt + 1, pine[7])
        put(img, lx, yt + 2, pine[6])
        put(img, lx, yt + 3, pine[5])
        put(img, lx, yb_top, pine[0])

        # Vertical inner slatted face (alternating foreshortened pine slats & dark slots)
        is_slot = lx in (6, 8)
        for sy in range(yb_top + 1, y_low):
            if is_slot:
                put(img, lx, sy, pine[0] if sy in (yb_top + 1, y_low - 1) else pine[1])
            else:
                put(img, lx, sy, pine[4] if sy < yb_top + 4 else pine[3])

        # Lower backrest rail on left wing
        put(img, lx, y_low, pine[0])
        put(img, lx, y_low + 1, pine[3])

    # Outer left silhouette outline of left backrest
    for lx, (yt, _, y_low) in left_rail_cols.items():
        put(img, lx - 1, yt + 1, pine[0])
        if lx == 6:
            for sy in range(yt + 2, 15):
                put(img, 5, sy, pine[0])

    # Front-left vertical post (x=3..5, y=12..25)
    for sy in range(12, 26):
        put(img, 3, sy, pine[0])
        put(img, 4, sy, pine[6] if sy < 15 else pine[5])
        put(img, 5, sy, pine[5] if sy < 15 else pine[4])
    put(img, 3, 12, TRANSPARENT)
    put(img, 3, 13, pine[0])
    put(img, 4, 12, pine[0])
    put(img, 5, 11, pine[0])
    put(img, 5, 12, pine[7])
    put(img, 4, 13, pine[7])

    # 5. Two short pine seats meeting at a right angle
    # Right horizontal pine seat top plane (x=11..44, y=14..20)
    for sy in range(14, 21):
        for sx in range(11, 45):
            if sx == 45:
                continue
            if sy == 14:
                col = pine[4]
            elif sy == 17:
                # Horizontal plank seam
                col = pine[3] if (sx % 7 != 0) else pine[2]
            elif sy == 20:
                col = pine[6] if sx < 36 else pine[5]
            else:
                col = pine[6] if (sx < 28 and sy in (15, 18)) else pine[5]
                if sx > 38:
                    col = pine[4]
                # Subtle pine woodgrain streaks
                if (sx + sy * 3) % 11 == 0:
                    col = pine[4]
            put(img, sx, sy, col)
    draw.line([(45, 14), (45, 21)], fill=pine[0])

    # Right wing front seat apron (x=19..44, y=21..22)
    draw.line([(19, 21), (35, 21)], fill=pine[4])
    draw.line([(36, 21), (44, 21)], fill=pine[3])
    draw.line([(20, 22), (44, 22)], fill=pine[0])

    # Left forward pine seat top plane (meeting right seat along 90-degree corner seam)
    for sy in range(15, 25):
        x_left = max(6, 10 - (sy - 14) // 2)
        for sx in range(x_left, 20):
            # Miter/butt seam at right-angle junction with horizontal seat
            if sy <= 20 and sx > 11 + (sy - 14):
                continue
            if sx == 11 + (sy - 14) and sy <= 20:
                put(img, sx, sy, pine[3])
                continue
            if sx == 12:
                # Front-to-back plank seam perpendicular to right wing's planks
                col = pine[3]
            elif sy == 24:
                col = pine[7] if sx < 14 else pine[6]
            else:
                col = pine[6] if sx < 13 else pine[5]
                if (sy + sx * 2) % 9 == 0:
                    col = pine[4]
            put(img, sx, sy, col)
        put(img, 19, max(20, sy), pine[0])

    # Left seat front apron (x=5..19, y=25..26)
    draw.line([(5, 25), (14, 25)], fill=pine[4])
    draw.line([(15, 25), (18, 25)], fill=pine[3])
    put(img, 19, 25, pine[0])
    draw.line([(4, 26), (19, 26)], fill=pine[0])

    # 6. Thick pine feet below the open fronts
    # Foot 1: Front-left thick foot (x=3..7, y=25..30)
    for sy in range(25, 30):
        put(img, 3, sy, pine[0])
        put(img, 4, sy, pine[5])
        put(img, 5, sy, pine[4])
        put(img, 6, sy, pine[3])
        put(img, 7, sy, pine[0])
    draw.line([(3, 30), (7, 30)], fill=pine[0])

    # Foot 2: Left-wing front-right thick foot (x=15..19, y=26..30)
    for sy in range(26, 30):
        put(img, 15, sy, pine[0])
        put(img, 16, sy, pine[5])
        put(img, 17, sy, pine[4])
        put(img, 18, sy, pine[3])
        put(img, 19, sy, pine[0])
    draw.line([(15, 30), (19, 30)], fill=pine[0])

    # Clear open front arch under left wing (x=8..14, y=27..28 transparent above y=29..30 floor shadow)
    for sy in (27, 28):
        for sx in range(8, 15):
            put(img, sx, sy, TRANSPARENT)

    # Foot 3: Inner corner junction thick foot (x=20..23, y=22..26)
    for sy in range(22, 26):
        put(img, 20, sy, pine[0])
        put(img, 21, sy, pine[4])
        put(img, 22, sy, pine[3])
        put(img, 23, sy, pine[0])
    draw.line([(20, 26), (23, 26)], fill=pine[0])

    # Foot 4: Far-right outer thick foot (x=41..45, y=22..26)
    for sy in range(22, 26):
        put(img, 41, sy, pine[0])
        put(img, 42, sy, pine[5])
        put(img, 43, sy, pine[4])
        put(img, 44, sy, pine[3])
        put(img, 45, sy, pine[0])
    draw.line([(41, 26), (45, 26)], fill=pine[0])

    # 7. Single green cushion tucked snugly into the corner (x=9..20, y=9..19)
    # Contact shadow of cushion on pine seats
    for sx in range(10, 21):
        if sx < 20:
            put(img, sx, 19, pine[2])
    for sy in range(14, 19):
        put(img, 20, sy, pine[3])

    cushion_mask = set()
    for cy in range(9, 19):
        for cx_p in range(9, 20):
            # Plump rounded corner pillow silhouette tucked into back-left angle
            if in_ellipse(cx_p, cy, 14.2, 14.0, 5.3, 4.8):
                cushion_mask.add((cx_p, cy))

    for (cx_p, cy) in cushion_mask:
        is_edge = any(
            (cx_p + dx, cy + dy) not in cushion_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, cx_p, cy, grn[0])
        else:
            nx = (cx_p - 14.2) / 5.3
            ny = (cy - 14.0) / 4.8
            light = -0.6 * nx - 0.65 * ny
            if light > 0.35:
                col = grn[5]
            elif light > 0.05:
                col = grn[4]
            elif light > -0.28:
                col = grn[3]
            else:
                col = grn[2]
            if cy >= 17 or cx_p >= 18:
                col = grn[1] if (cx_p + cy > 34) else grn[2]
            put(img, cx_p, cy, col)

    # Central button tuft & soft fabric creases on green corner cushion
    put(img, 14, 14, grn[1])
    put(img, 15, 14, grn[2])
    put(img, 13, 13, grn[5])
    put(img, 13, 15, grn[4])
    put(img, 15, 13, grn[4])

    return img


def draw_oatcake(img, ox, oy, yel):
    """Draws one crisp 5x4 round toasted oatcake with dark outline and oat speckle."""
    outline_pts = [(1, 0), (2, 0), (3, 0), (0, 1), (4, 1), (0, 2), (4, 2), (1, 3), (2, 3), (3, 3)]
    for dx, dy in outline_pts:
        put(img, ox + dx, oy + dy, yel[0])
    put(img, ox + 1, oy + 1, yel[5])
    put(img, ox + 2, oy + 1, yel[4])
    put(img, ox + 3, oy + 1, yel[3])
    put(img, ox + 1, oy + 2, yel[4])
    put(img, ox + 2, oy + 2, yel[2])  # Toasted oat flake center fleck
    put(img, ox + 3, oy + 2, yel[3])


def draw_field_breakfast_hamper():
    """32x32 squat oval birch provision chest, one lid folded over the other, 3 oatcakes, broad middle leather handle."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    birch = PAL["stone"]
    leather = PAL["wood"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    cx = 15.5

    # 1. Soft opaque contact shadow underneath the squat oval chest
    for y in range(21, 31):
        for x in range(2, 30):
            if in_ellipse(x, y, cx, 24.5, 13.8, 5.3):
                put(img, x, y, pave[0])
            if in_ellipse(x, y, cx, 24.2, 12.4, 4.5):
                put(img, x, y, ink[0])

    # 2. Squat oval bentwood birch chest body
    # Top rim: cy=12.8, rx=13.4, ry=5.3 (y=7..18)
    # Bottom base: cy=22.4, rx=13.0, ry=5.1 (y=17..28)
    body_mask = set()
    for x in range(2, 30):
        dx_t = abs(x - cx) / 13.4
        dx_b = abs(x - cx) / 13.0
        if dx_t > 1.0 and dx_b > 1.0:
            continue
        yt_front = 12.8 + 5.3 * math.sqrt(max(0.0, 1.0 - min(1.0, dx_t) ** 2))
        yt_back = 12.8 - 5.3 * math.sqrt(max(0.0, 1.0 - min(1.0, dx_t) ** 2))
        yb_front = 22.4 + 5.1 * math.sqrt(max(0.0, 1.0 - min(1.0, dx_b) ** 2))

        y0 = int(round(yt_front))
        if abs(x - cx) > 10.8:
            y0 = min(y0, int(round(max(12.0, yt_back + 1.0))))
        y1 = int(round(yb_front))
        for y in range(y0, y1 + 1):
            body_mask.add((x, y))

    for (x, y) in body_mask:
        nx = (x - cx) / 13.4
        dx_t = min(1.0, abs(x - cx) / 13.4)
        yt_f = 12.8 + 5.3 * math.sqrt(max(0.0, 1.0 - dx_t ** 2))
        dy_from_rim = y - yt_f

        if nx < -0.4:
            idx = 6
        elif nx < 0.15:
            idx = 5
        elif nx < 0.55:
            idx = 4
        else:
            idx = 3 if nx < 0.8 else 2

        # Bentwood upper hoop band step & shadow line
        if 2.2 <= dy_from_rim < 3.2:
            idx = max(1, idx - 2)
        elif dy_from_rim < 2.2:
            idx = min(6, idx + (1 if idx < 5 else 0))

        put(img, x, y, birch[idx])

    # Birch bark horizontal lenticel dashes & bentwood root-lacing overlap seam on front face
    lenticels = [(6, 20), (7, 20), (10, 23), (11, 23), (12, 23), (8, 25), (19, 22), (20, 22), (25, 21), (26, 21)]
    for lx, ly in lenticels:
        if (lx, ly) in body_mask:
            put(img, lx, ly, birch[2] if lx < 16 else birch[1])

    # Bentwood vertical lap seam with root stitches at x=22
    for sy in range(18, 27):
        if (22, sy) in body_mask:
            put(img, 22, sy, birch[2])
            if sy in (19, 22, 25) and (23, sy) in body_mask:
                put(img, 21, sy, birch[5])
                put(img, 23, sy, birch[4])

    # Outline chest body exterior
    for (x, y) in body_mask:
        if (
            (x, y + 1) not in body_mask
            or ((x - 1, y) not in body_mask and x < 15)
            or ((x + 1, y) not in body_mask and x > 16)
        ):
            put(img, x, y, birch[0])

    # 3. Open left half of oval top plane (x=2..14) exposing interior & three round oatcakes
    for y in range(7, 19):
        for x in range(2, 16):
            if in_ellipse(x, y, cx, 12.8, 13.4, 5.3):
                if in_ellipse(x, y, cx, 13.0, 11.6, 4.1):
                    # Inner birch wall top band + dark interior chest depth
                    if not in_ellipse(x, y - 2, cx, 13.0, 11.6, 4.1):
                        put(img, x, y, birch[2] if x < 10 else birch[1])
                    else:
                        put(img, x, y, leather[0] if y > 12 else leather[1])
                else:
                    # Pale birch open rim
                    put(img, x, y, birch[6] if y < 14 else birch[5])

    # Outline left open birch rim (outer edge and inner lip)
    for y in range(7, 19):
        for x in range(2, 15):
            if in_ellipse(x, y, cx, 12.8, 13.4, 5.3):
                if (
                    not in_ellipse(x, y - 1, cx, 12.8, 13.4, 5.3)
                    or not in_ellipse(x - 1, y, cx, 12.8, 13.4, 5.3)
                    or not in_ellipse(x, y + 1, cx, 12.8, 13.4, 5.3)
                ):
                    put(img, x, y, birch[0])

    # Three round golden oatcakes nestled inside the open left compartment
    draw_oatcake(img, 4, 9, yel)   # Oatcake 1: back-left
    draw_oatcake(img, 9, 9, yel)   # Oatcake 2: back-middle beside handle
    draw_oatcake(img, 6, 12, yel)  # Oatcake 3: front-center overlapping slightly

    # Re-affirm front-left birch rim lip overlapping bottom pixel of front oatcake cavity cleanly
    for x in range(3, 15):
        for y in range(15, 19):
            if in_ellipse(x, y, cx, 12.8, 13.4, 5.3) and not in_ellipse(
                x, y, cx, 13.0, 11.6, 4.1
            ):
                is_outer = not in_ellipse(x, y + 1, cx, 12.8, 13.4, 5.3)
                put(img, x, y, birch[0] if is_outer else birch[5])

    # 4. Right half: closed birch lid + folded-over left birch lid stacked on top (x=17..29)
    # Lower closed right half-lid sitting on rim (cy=12.6)
    lower_lid = set()
    for y in range(7, 19):
        for x in range(17, 30):
            if in_ellipse(x, y, cx, 12.5, 13.4, 5.3):
                lower_lid.add((x, y))

    for (x, y) in lower_lid:
        is_edge = any(
            (x + dx, y + dy) not in lower_lid
            for dx, dy in ((1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, birch[0])
        else:
            # Shaded because the folded upper lid rests right on top of it
            put(img, x, y, birch[2] if y >= 15 else birch[3])

    # Upper birch lid folded 180 degrees over onto the right lid (shifted up by 2px: cy=10.3)
    upper_lid = set()
    for y in range(5, 17):
        for x in range(17, 29):
            if in_ellipse(x, y, 15.2, 10.4, 13.2, 5.1):
                upper_lid.add((x, y))

    for (x, y) in upper_lid:
        is_edge = any(
            (x + dx, y + dy) not in upper_lid
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put(img, x, y, birch[0])
        elif (x, y + 1) not in upper_lid or (x + 1, y) not in upper_lid:
            # Thickness bevel of the folded upper birch lid
            put(img, x, y, birch[3] if x < 24 else birch[2])
        else:
            nx = (x - 17.0) / 11.0
            ny = (y - 10.4) / 5.1
            if nx < 0.45 and ny < 0.25:
                col = birch[6]
            elif nx < 0.75:
                col = birch[5]
            else:
                col = birch[4]
            # Subtle birch plank grain & lenticel fleck on folded lid
            if (x, y) in ((20, 8), (21, 8), (24, 11), (25, 11), (20, 13)):
                col = birch[3]
            put(img, x, y, col)

    # Drop shadow cast by folded upper lid onto lower lid peeking out at y=16..17
    for (x, y) in lower_lid:
        if (x, y) not in upper_lid and (x, y - 1) in upper_lid:
            if any((x + dx, y + dy) not in lower_lid for dx, dy in ((1, 0), (0, 1))):
                put(img, x, y, birch[0])
            else:
                put(img, x, y, birch[1])

    # Small folded hinge straps at center spine connecting folded lid at x=17..18
    for hy in (8, 13):
        put(img, 17, hy, leather[0])
        put(img, 18, hy, leather[3])
        put(img, 19, hy, leather[1])

    # 5. Broad leather handle crossing the middle from back rim to front face (x=14..17)
    # Arches from y=6 (back) across middle divider down to front mounting tab y=18..22
    for y in range(6, 23):
        put(img, 14, y, leather[0])
        put(img, 17, y, leather[0])
        if y == 6 or y == 22:
            put(img, 15, y, leather[0])
            put(img, 16, y, leather[0])
        elif y <= 8:
            put(img, 15, y, leather[4])
            put(img, 16, y, leather[3])
        elif y <= 14:
            # Top of broad leather handle arch catching top-left light
            put(img, 15, y, leather[5])
            put(img, 16, y, leather[4] if y < 12 else leather[3])
        elif y <= 17:
            # Front curve over chest rim
            put(img, 15, y, leather[4])
            put(img, 16, y, leather[2])
        else:
            # Riveted front leather mounting tab on chest front wall
            put(img, 15, y, leather[3])
            put(img, 16, y, leather[2])

    # Transverse seam at rim bend + brass rivet on front leather tab
    put(img, 15, 18, leather[1])
    put(img, 16, 18, leather[1])
    put(img, 15, 20, yel[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wicker-hound-travel-bed", (32, 32), draw_wicker_hound_travel_bed()),
        ("fa-hunters-corner-settle", (48, 32), draw_hunters_corner_settle()),
        ("fa-field-breakfast-hamper", (32, 32), draw_field_breakfast_hamper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()