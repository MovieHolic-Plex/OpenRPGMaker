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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for shades in PAL.values()
    for rgba in shades
}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vspan(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def draw_line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in palette"
                )


def draw_peach_pit_strainer():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pave = PAL["pavement"]
    cha = PAL["cha"]
    brick = PAL["brick"]
    pink = PAL["pink"]
    aka = PAL["aka"]
    red = PAL["red"]
    orange = PAL["orange"]
    wood = PAL["wood"]

    # 1. Opaque soft contact shadow beneath both rockers and seat
    hspan(img, 27, 6, 25, pave[0])
    hspan(img, 28, 4, 13, pave[0])
    hspan(img, 28, 18, 27, pave[0])
    hspan(img, 28, 13, 18, pave[0])
    hspan(img, 29, 5, 12, pave[0])
    hspan(img, 29, 19, 26, pave[0])
    hspan(img, 30, 6, 10, pave[0])
    hspan(img, 30, 21, 25, pave[0])
    # Core dark contact points under the curved peel rockers
    hspan(img, 28, 6, 11, ink[0])
    hspan(img, 28, 20, 25, ink[0])
    hspan(img, 29, 6, 10, ink[0])
    hspan(img, 29, 21, 25, ink[0])

    # 2. Rear tails of the two curved peach-peel rockers extending behind seat
    # Left rear rocker tail
    for y, (x0, x1) in [(19, (4, 6)), (20, (3, 6)), (21, (3, 7)), (22, (4, 7)), (23, (4, 8))]:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 19:
                px(img, x, y, red[0])
            elif x == x1 - 1:
                px(img, x, y, orange[4])
            else:
                px(img, x, y, red[3])
    px(img, 5, 19, orange[3])

    # Right rear rocker tail
    for y, (x0, x1) in [(19, (25, 27)), (20, (25, 28)), (21, (24, 28)), (22, (24, 27)), (23, (23, 27))]:
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 19:
                px(img, x, y, red[0])
            elif x == x0 + 1:
                px(img, x, y, orange[3])
            else:
                px(img, x, y, red[2])
    px(img, 26, 19, orange[2])

    # 3. Upright ridged peach pit chair back (pointed apex, 3/4 top bevel + pitted face)
    pit_spans = {
        1: (15, 16),
        2: (14, 17),
        3: (12, 19),
        4: (11, 20),
        5: (10, 21),
        6: (9, 22),
        7: (8, 23),
        8: (8, 23),
        9: (7, 24),
        10: (7, 24),
        11: (7, 24),
        12: (7, 24),
        13: (7, 24),
        14: (8, 23),
        15: (8, 23),
        16: (9, 22),
        17: (10, 21),
    }

    for y, (x0, x1) in pit_spans.items():
        for x in range(x0, x1 + 1):
            prev_span = pit_spans.get(y - 1)
            next_span = pit_spans.get(y + 1)
            is_top_edge = prev_span is None or x < prev_span[0] or x > prev_span[1]
            is_bot_edge = next_span is None or x < next_span[0] or x > next_span[1]
            is_side_edge = x == x0 or x == x1

            if is_top_edge or is_side_edge or (y == 17 and is_bot_edge):
                px(img, x, y, cha[0])
            else:
                # 3/4 top thickness bevel along the upper arch of the upright peach stone
                dist_from_top = 0
                ty = y
                while ty >= 1 and pit_spans[ty][0] < x < pit_spans[ty][1]:
                    dist_from_top += 1
                    ty -= 1

                if dist_from_top <= 2 and y <= 10:
                    if x <= 14:
                        px(img, x, y, cha[6] if dist_from_top == 1 else cha[5])
                    elif x <= 17:
                        px(img, x, y, cha[5])
                    else:
                        px(img, x, y, cha[4] if dist_from_top == 1 else cha[3])
                else:
                    # Front sculpted woody pit dome lit from top-left
                    if x <= 12:
                        px(img, x, y, cha[5])
                    elif x <= 16:
                        px(img, x, y, cha[4])
                    elif x <= 20:
                        px(img, x, y, cha[3])
                    else:
                        px(img, x, y, cha[2])

    # Top-left bright bevel highlight near the pointed pit apex
    px(img, 14, 3, cha[7])
    px(img, 13, 4, cha[7])
    px(img, 12, 4, cha[6])
    px(img, 11, 5, cha[6])
    px(img, 10, 6, cha[6])

    # Deep vermicular peach-pit furrows, pores, and raised ridges on front face
    # Central woody suture ridge running down the pit
    for y in range(4, 15):
        px(img, 15, y, cha[5] if y < 12 else cha[4])
        px(img, 16, y, cha[2])

    # Left lobe carved grooves & pits with lit bottom-right lips
    left_grooves = [
        (13, 5), (12, 6), (11, 7),
        (13, 7), (12, 8), (10, 9), (9, 10),
        (14, 9), (13, 10), (11, 11), (10, 12),
        (13, 12), (12, 13), (10, 14),
        (9, 12),
    ]
    for gx, gy in left_grooves:
        px(img, gx, gy, brick[2] if (gx + gy) % 2 == 0 else cha[1])
        if gx + 1 <= 14:
            px(img, gx + 1, gy, cha[6] if gy <= 9 else cha[5])

    # Right lobe carved grooves & pits
    right_grooves = [
        (18, 5), (19, 6), (20, 7),
        (18, 8), (19, 9), (21, 10),
        (17, 10), (18, 11), (20, 12), (22, 12),
        (18, 13), (19, 14), (21, 14),
    ]
    for gx, gy in right_grooves:
        px(img, gx, gy, cha[1] if (gx + gy) % 2 == 0 else brick[1])
        if gy + 1 <= 14 and gx <= 21:
            px(img, gx, gy + 1, cha[4])

    # 4. Peach-pink cupped seat in 3/4 top-down view (top bowl plane + plump front face)
    # Seat outer silhouette spans y = 14..23, x = 6..25
    seat_spans = {
        14: (9, 22),
        15: (7, 24),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (7, 24),
        21: (7, 24),
        22: (8, 23),
        23: (10, 21),
    }

    for y, (x0, x1) in seat_spans.items():
        for x in range(x0, x1 + 1):
            is_left_or_right = x == x0 or x == x1
            is_bottom = y == 23 or (y + 1 in seat_spans and (x < seat_spans[y + 1][0] or x > seat_spans[y + 1][1]))
            is_top_back = y == 14 and (x <= 9 or x >= 22)
            if is_left_or_right or is_bottom or is_top_back:
                px(img, x, y, pink[0])
            elif y <= 19:
                # Top plane of the cupped peach-flesh cushion (y = 14..19)
                dx = (x - 15.5) / 8.0
                dy = (y - 16.8) / 2.3
                r2 = dx * dx + dy * dy
                if r2 < 0.72:
                    # Concave inner seat bowl: shadow tucked under pit, warm blush catching light on right-front
                    if y <= 15:
                        px(img, x, y, pink[1] if x >= 11 else pink[2])
                    elif x <= 12:
                        px(img, x, y, pink[2] if y <= 16 else pink[3])
                    elif x <= 17:
                        px(img, x, y, aka[6] if y == 17 else pink[3])
                    else:
                        px(img, x, y, aka[7] if y == 17 and x <= 20 else pink[4])
                else:
                    # Plump convex cushion rim around the cupped bowl
                    if x <= 12:
                        px(img, x, y, pink[5])
                    elif x <= 19:
                        px(img, x, y, pink[5] if y >= 18 else pink[4])
                    else:
                        px(img, x, y, pink[3])
            else:
                # Plump front elevation of the peach seat (y = 20..22)
                if x <= 11:
                    px(img, x, y, pink[4] if y == 20 else pink[3])
                elif x <= 18:
                    px(img, x, y, pink[3] if y == 20 else pink[2])
                else:
                    px(img, x, y, pink[2] if y == 20 else pink[1])

    # Cast shadow where upright pit meets the back of the cupped seat
    hspan(img, 14, 10, 21, cha[0])
    hspan(img, 15, 11, 20, pink[1])

    # Subtle peach-half front cleft crease on the seat cushion lip
    px(img, 15, 19, pink[3])
    px(img, 15, 20, pink[2])
    px(img, 15, 21, pink[1])
    px(img, 15, 22, pink[1])
    px(img, 16, 19, pink[5])
    px(img, 16, 20, pink[4])
    px(img, 16, 21, pink[3])

    # Short woody pegs joining the seat down onto the peel rockers
    for sx in (7, 8):
        px(img, sx, 22, wood[0])
        px(img, sx, 23, wood[4] if sx == 7 else wood[2])
        px(img, sx, 24, wood[3] if sx == 7 else wood[1])
    for sx in (23, 24):
        px(img, sx, 22, wood[0])
        px(img, sx, 23, wood[3] if sx == 23 else wood[1])
        px(img, sx, 24, wood[2] if sx == 23 else wood[0])

    # 5. Front halves & upturned curls of the two peach-peel rockers
    # Left rocker sweeping down from (4..8, 24) to ground (6..11, 27..28) and curling up at front (8..12, 22..26)
    left_rocker = {
        24: (4, 8),
        25: (5, 12),
        26: (5, 13),
        27: (6, 12),
        28: (7, 10),
    }
    for y, (x0, x1) in left_rocker.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                px(img, x, y, red[0])
            elif y == 24:
                px(img, x, y, orange[4] if x >= 6 else red[3])
            elif y == 25:
                if x >= 9:
                    px(img, x, y, red[0] if x == 12 else orange[5])
                else:
                    px(img, x, y, orange[4] if x >= 7 else red[3])
            elif y == 26:
                if x >= 9:
                    px(img, x, y, orange[4] if x <= 11 else red[4])
                else:
                    px(img, x, y, red[4] if x == 7 else red[3])
            elif y == 27:
                px(img, x, y, red[2] if x >= 9 else red[3])

    # Left rocker upturned front peel tip curl (x = 9..12, y = 22..24)
    hspan(img, 24, 9, 12, orange[5])
    px(img, 9, 24, red[0])
    px(img, 12, 24, red[0])
    px(img, 9, 23, red[0])
    px(img, 10, 23, orange[5])
    px(img, 11, 23, orange[4])
    px(img, 12, 23, red[0])
    hspan(img, 22, 10, 11, red[0])

    # Right rocker sweeping down from (23..27, 24) to ground (19..25, 27..28) and curling up at front (19..22, 22..26)
    right_rocker = {
        24: (23, 27),
        25: (19, 26),
        26: (18, 26),
        27: (19, 25),
        28: (21, 24),
    }
    for y, (x0, x1) in right_rocker.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                px(img, x, y, red[0])
            elif y == 24:
                px(img, x, y, orange[3] if x <= 25 else red[2])
            elif y == 25:
                if x <= 22:
                    px(img, x, y, orange[4])
                else:
                    px(img, x, y, orange[3] if x <= 24 else red[2])
            elif y == 26:
                if x <= 22:
                    px(img, x, y, orange[3] if x >= 20 else red[3])
                else:
                    px(img, x, y, red[2])
            elif y == 27:
                px(img, x, y, red[1] if x >= 23 else red[2])

    # Right rocker upturned front peel tip curl (x = 19..22, y = 22..24)
    hspan(img, 24, 19, 22, orange[4])
    px(img, 19, 24, red[0])
    px(img, 22, 24, red[0])
    px(img, 19, 23, red[0])
    px(img, 20, 23, orange[4])
    px(img, 21, 23, orange[3])
    px(img, 22, 23, red[0])
    hspan(img, 22, 20, 21, red[0])

    return img


def draw_butterfly_bookstand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pave = PAL["pavement"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    coolwhite = PAL["coolwhite"]
    cream = PAL["cream"]
    foliage = PAL["foliage"]
    pink = PAL["pink"]
    red = PAL["red"]

    # 1. Opaque soft contact shadow under walnut base
    hspan(img, 27, 7, 24, pave[0])
    hspan(img, 28, 6, 25, pave[0])
    hspan(img, 29, 7, 24, pave[0])
    hspan(img, 30, 10, 21, pave[0])
    hspan(img, 28, 8, 23, ink[0])
    hspan(img, 29, 9, 22, ink[0])

    # 2. Carved walnut base in 3/4 top-down view (top oval plane + grained front rim)
    base_spans = {
        21: (10, 21),
        22: (8, 23),
        23: (7, 24),
        24: (7, 24),
        25: (7, 24),
        26: (7, 24),
        27: (8, 23),
        28: (10, 21),
    }
    for y, (x0, x1) in base_spans.items():
        for x in range(x0, x1 + 1):
            is_side = x == x0 or x == x1
            is_top = y == 21 or (y == 22 and (x <= 9 or x >= 22))
            is_bot = y == 28 or (y == 27 and (x <= 9 or x >= 22))
            if is_side or is_top or is_bot:
                px(img, x, y, wood[0])
            elif y <= 24:
                # Top walnut plane (y = 22..24)
                if y == 22 and 12 <= x <= 19:
                    px(img, x, y, wood[2])  # shadow under twig/stand
                elif x <= 12:
                    px(img, x, y, wood[6] if y == 23 and x >= 10 else wood[5])
                elif x <= 18:
                    px(img, x, y, wood[4])
                else:
                    px(img, x, y, wood[3])
            else:
                # Front walnut skirt (y = 25..27) with subtle bevel ring at y = 25
                if y == 25 and 10 <= x <= 14:
                    px(img, x, y, wood[5])
                elif x <= 11:
                    px(img, x, y, wood[4])
                elif x <= 17:
                    px(img, x, y, wood[3])
                elif x <= 21:
                    px(img, x, y, wood[2])
                else:
                    px(img, x, y, wood[1])

    # Central walnut butterfly-body column rising from base with carved antennae finials
    for y in range(5, 24):
        px(img, 14, y, wood[0])
        px(img, 15, y, wood[5] if y < 10 else wood[4])
        px(img, 16, y, wood[3] if y < 10 else wood[2])
        px(img, 17, y, wood[0])
    hspan(img, 5, 15, 16, wood[0])
    # Walnut antennae finial nubs at top center
    px(img, 13, 4, wood[4])
    px(img, 12, 3, wood[5])
    px(img, 13, 3, wood[0])
    px(img, 18, 4, wood[2])
    px(img, 19, 3, wood[3])
    px(img, 18, 3, wood[0])

    # 3. Two broad blue butterfly-wing panels opening left and right from the walnut spine
    # Left wing spans (x0, x1) for y = 2..21; mirrored for right wing at 31 - x
    left_wing_spans = {
        2: (3, 7),
        3: (2, 10),
        4: (1, 12),
        5: (1, 13),
        6: (1, 14),
        7: (1, 14),
        8: (1, 14),
        9: (2, 14),
        10: (2, 14),
        11: (3, 14),
        12: (4, 14),
        13: (3, 14),
        14: (2, 14),
        15: (2, 14),
        16: (2, 14),
        17: (3, 14),
        18: (3, 14),
        19: (4, 14),
        20: (5, 13),
        21: (7, 11),
    }

    for side in ("left", "right"):
        for y, (lx0, lx1) in left_wing_spans.items():
            for lx in range(lx0, lx1 + 1):
                x = lx if side == "left" else 31 - lx
                prev_s = left_wing_spans.get(y - 1)
                next_s = left_wing_spans.get(y + 1)
                is_outer = lx == lx0
                is_inner = lx == lx1 and (y <= 5 or y >= 20)
                is_top = prev_s is None or lx < prev_s[0] or lx > prev_s[1]
                is_bot = next_s is None or lx < next_s[0] or lx > next_s[1]

                if is_outer or is_inner or is_top or is_bot:
                    px(img, x, y, blue[0])
                elif prev_s is not None and (y - 1 == 2 or lx <= prev_s[0] + 1) and y <= 5:
                    # 3/4 top thickness bevel of the carved wing panel
                    px(img, x, y, blue[5] if side == "left" else blue[4])
                elif lx <= lx0 + 1 or (is_bot is False and next_s and lx < next_s[0] + 1):
                    # Dark morpho wing margin
                    px(img, x, y, navy[1] if side == "left" else blue[0])
                else:
                    # Iridescent blue wing interior lit from top-left
                    if side == "left":
                        if y <= 8 and lx >= 5:
                            px(img, x, y, blue[5] if (lx + y) % 3 != 0 else blue[4])
                        elif y <= 13:
                            px(img, x, y, blue[4] if lx >= 5 else blue[3])
                        else:
                            px(img, x, y, blue[3] if lx >= 6 else blue[2])
                    else:
                        if y <= 8 and lx >= 6:
                            px(img, x, y, blue[4])
                        elif y <= 14:
                            px(img, x, y, blue[3] if lx >= 5 else blue[2])
                        else:
                            px(img, x, y, blue[2] if lx >= 6 else blue[1])

    # Radiating dark butterfly wing veins on both panels
    left_veins = [
        (13, 7, 4, 4),
        (13, 9, 3, 8),
        (13, 12, 5, 12),
        (13, 15, 4, 16),
        (13, 17, 6, 19),
    ]
    for x0, y0, x1, y1 in left_veins:
        draw_line(img, x0, y0, x1, y1, blue[1])
        draw_line(img, 31 - x0, y0, 31 - x1, y1, blue[1])

    # Crisp pale fairy margin spots along the dark outer wing borders
    wing_spots = [(3, 4), (2, 7), (3, 10), (3, 15), (5, 18)]
    for lx, sy in wing_spots:
        px(img, lx, sy, coolwhite[5])
        px(img, 31 - lx, sy, blue[5])

    # 1px drop shadow cast by the picture book onto the wings
    vspan(img, 24, 10, 18, navy[0])
    vspan(img, 7, 11, 18, blue[1])

    # 4. Open cream picture book resting against the wings (x = 8..23, y = 9..18)
    # Book binding outer border
    for y in range(9, 19):
        for x in range(8, 24):
            top_y = 9 if (10 <= x <= 14 or 17 <= x <= 21) else 10
            if y < top_y:
                continue
            if x == 8 or x == 23 or y == top_y or y == 18:
                px(img, x, y, cream[0])
            elif y == 17:
                # 3/4 bottom page-block thickness showing stacked pages
                if x in (15, 16):
                    px(img, x, y, cream[1])
                elif x < 15:
                    px(img, x, y, cream[4] if x % 2 == 0 else cream[3])
                else:
                    px(img, x, y, cream[3] if x % 2 == 0 else cream[2])
            else:
                # Open left and right cream pages with center gutter at x = 15..16
                if x == 15:
                    px(img, x, y, cream[2])
                elif x == 16:
                    px(img, x, y, cream[3])
                elif x < 15:
                    px(img, x, y, cream[6] if x <= 12 else cream[5])
                else:
                    px(img, x, y, cream[5] if x <= 20 else cream[4])

    # Bottom shadow crease separating page face from 3/4 page-block edge
    hspan(img, 16, 9, 14, cream[3])
    hspan(img, 16, 17, 22, cream[2])

    # Tiny fairy picture illustration on left page (sky, blossom, meadow)
    hspan(img, 11, 10, 13, blue[4])
    px(img, 11, 11, blue[5])
    px(img, 11, 12, pink[4])
    px(img, 12, 12, red[4])
    px(img, 11, 13, red[3])
    px(img, 12, 13, foliage[4])
    hspan(img, 14, 10, 13, foliage[4])
    px(img, 10, 14, foliage[5])

    # Tiny lines of picture-book text on right page
    hspan(img, 11, 18, 21, cream[1])
    hspan(img, 13, 18, 21, cream[2])
    hspan(img, 15, 18, 20, cream[2])

    # 5. Thick twig ledge supporting the picture book across the lower wings (x = 3..28, y = 17..22)
    # Main cylindrical twig shaft (x = 4..27, y = 18..21)
    for x in range(4, 28):
        y_off = 1 if 12 <= x <= 20 else 0  # subtle organic bow in the twig
        yt = 18 + y_off
        px(img, x, yt, wood[0])
        px(img, x, yt + 1, cedar[5] if x <= 15 else cedar[4])
        px(img, x, yt + 2, cedar[3] if x <= 17 else wood[4])
        px(img, x, yt + 3, wood[0])

    # Contact occlusion line right under the book on the top surface of the twig
    for x in range(9, 23):
        y_off = 1 if 12 <= x <= 20 else 0
        px(img, x, 18 + y_off, wood[1])

    # Left cut wood end-grain face of the thick twig (x = 3..6, y = 18..21)
    for dy in range(4):
        px(img, 3, 18 + dy, wood[0])
    px(img, 4, 18, wood[0])
    px(img, 5, 18, wood[0])
    px(img, 4, 19, cedar[6])
    px(img, 5, 19, cedar[5])
    px(img, 4, 20, cedar[5])
    px(img, 5, 20, cedar[3])
    px(img, 4, 21, wood[0])
    px(img, 5, 21, wood[0])
    px(img, 6, 19, wood[1])
    px(img, 6, 20, wood[1])

    # Right twig end & small forked knot stub (x = 25..28, y = 17..21)
    px(img, 26, 17, wood[0])
    px(img, 27, 17, wood[0])
    px(img, 26, 18, cedar[4])
    px(img, 27, 18, cedar[3])
    px(img, 28, 18, wood[0])
    px(img, 28, 19, wood[0])
    px(img, 28, 20, wood[0])

    # Bark texture knots on the twig ledge
    px(img, 10, 20, wood[1])
    px(img, 16, 21, wood[1])
    px(img, 17, 20, cedar[5])
    px(img, 22, 20, wood[1])

    return img


def draw_lemon_wheel(img, cx, cy):
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    white = PAL["white"]
    wood = PAL["wood"]

    # Subtle 1px 3/4 slice-thickness bevel on the top-left / left arc of the wheel
    for dy in range(-6, 6):
        for dx in range(-6, 6):
            if dx * dx + dy * dy <= 41 and dx + dy <= 1:
                bx, by = cx + dx - 1, cy + dy
                if (dx - 1) * (dx - 1) + dy * dy > 41:
                    is_outer_bevel = (dx - 2) * (dx - 2) + dy * dy > 41
                    px(img, bx, by, yellow[0] if is_outer_bevel else yellow[2])

    # 13x13 crisp lemon-slice face (d2 <= 41)
    for dy in range(-6, 7):
        for dx in range(-6, 7):
            d2 = dx * dx + dy * dy
            if d2 > 41:
                continue

            x, y = cx + dx, cy + dy
            # Check 4-neighbors to detect exact 1px perimeter outline
            is_perimeter = any(
                (dx + ndx) ** 2 + (dy + ndy) ** 2 > 41
                for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )

            if is_perimeter:
                px(img, x, y, yellow[1] if (dx + dy < -1) else yellow[0])
            elif d2 > 22:
                # Bright yellow lemon rind + pale pith ring just inside perimeter
                if d2 >= 29:
                    px(img, x, y, yellow[5] if (dx + dy <= 0) else yellow[3])
                else:
                    px(img, x, y, white[6] if (dx + dy <= 0) else cream[5])
            elif d2 <= 1:
                # 5-pixel 3D wooden axle peg at center
                if dx == 0 and dy == 0:
                    px(img, x, y, wood[6])
                elif dx + dy < 0:
                    px(img, x, y, wood[5])
                else:
                    px(img, x, y, wood[0])
            elif d2 == 2:
                # Central white pith ring around the wooden hub
                px(img, x, y, white[6] if (dx + dy <= 0) else cream[5])
            else:
                # 8 radial pith membranes (cardinal + 45-degree diagonals) vs 8 juicy citrus wedges
                is_cardinal_spoke = (dx == 0 or dy == 0)
                is_diag_spoke = (abs(dx) == abs(dy))
                if is_cardinal_spoke or is_diag_spoke:
                    px(img, x, y, white[6] if (dx + dy <= 1) else cream[5])
                else:
                    # Juicy golden-yellow citrus pulp wedges with glistening highlight droplets
                    if (dx, dy) in ((-3, -1), (-1, -3), (2, -3), (-3, 2)):
                        px(img, x, y, yellow[5])
                    elif dx + dy <= -2:
                        px(img, x, y, yellow[4])
                    elif dx + dy <= 2:
                        px(img, x, y, yellow[3] if (dx * dy >= 0) else orange[4])
                    else:
                        px(img, x, y, orange[4] if d2 <= 13 else yellow[2])


def draw_lemon_slice_wheel():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    pave = PAL["pavement"]
    foliage = PAL["foliage"]
    green = PAL["green"]
    moss = PAL["moss"]
    pink = PAL["pink"]
    red = PAL["red"]
    wood = PAL["wood"]

    # 1. Opaque soft contact shadow beneath both lemon-slice wheels and leaf belly
    hspan(img, 27, 12, 37, pave[0])
    hspan(img, 28, 9, 40, pave[0])
    hspan(img, 29, 10, 22, pave[0])
    hspan(img, 29, 27, 39, pave[0])
    hspan(img, 30, 12, 20, pave[0])
    hspan(img, 30, 29, 37, pave[0])
    # Core dark contact shadows right under the two wheels
    hspan(img, 29, 13, 19, ink[0])
    hspan(img, 29, 30, 36, ink[0])
    hspan(img, 30, 14, 18, ink[0])
    hspan(img, 30, 31, 35, ink[0])

    # Helper curves for the long green leaf cart (x = 8..45)
    def leaf_back_y(x):
        # Sweeps from (8, 11) up to y=6 across the bed and tapers to pointed tip (45, 12)
        t = (x - 8) / 37.0
        arch = math.sin(math.pi * (t ** 0.85))
        return int(round(11.5 - 5.6 * arch + 0.5 * t))

    def leaf_front_y(x):
        # Sweeps from (8, 13) down to y=16 across the bed and rises to pointed tip (45, 12)
        t = (x - 8) / 37.0
        dip = math.sin(math.pi * (t ** 0.9))
        return int(round(12.8 + 3.4 * dip - 0.8 * t))

    def leaf_bot_y(x):
        # Exterior bottom hull curve from (8, 15) down to y=23 and up to pointed tip (45, 12)
        t = (x - 8) / 37.0
        belly = math.sin(math.pi * (t ** 0.82))
        return int(round(15.0 + 8.0 * belly - 3.0 * t))

    # 2. Curved leaf-stem pull-handle on the left (x = 2..8, y = 10..15)
    stem_pixels = [
        (8, 11, foliage[0]), (8, 12, foliage[5]), (8, 13, foliage[4]), (8, 14, foliage[2]), (8, 15, foliage[0]),
        (7, 10, foliage[0]), (7, 11, foliage[6]), (7, 12, foliage[4]), (7, 13, foliage[2]), (7, 14, foliage[0]),
        (6, 10, foliage[0]), (6, 11, foliage[6]), (6, 12, foliage[4]), (6, 13, foliage[0]),
        (5, 10, foliage[0]), (5, 11, foliage[5]), (5, 12, foliage[3]), (5, 13, foliage[0]),
        (4, 10, foliage[0]), (4, 11, foliage[5]), (4, 12, foliage[2]), (4, 13, foliage[0]),
        (3, 11, foliage[0]), (3, 12, foliage[4]), (3, 13, foliage[2]), (3, 14, foliage[0]),
        (2, 12, foliage[0]), (2, 13, foliage[3]), (2, 14, foliage[0]),
    ]
    for sx, sy, col in stem_pixels:
        px(img, sx, sy, col)

    # 3. Back rim & recessed 3/4 interior cavity of the leaf cart bed
    for x in range(8, 46):
        yb = leaf_back_y(x)
        yf = leaf_front_y(x)
        px(img, x, yb, foliage[0])
        if yb + 1 <= yf:
            px(img, x, yb + 1, foliage[4] if x <= 32 else foliage[3])
        for y in range(yb + 2, yf + 1):
            # Shaded concave interior leaf bed with diagonal inner ribs
            if (x + y) % 6 == 0:
                px(img, x, y, green[2])
            elif y <= yb + 3:
                px(img, x, y, foliage[2])
            else:
                px(img, x, y, foliage[1])

    # 4. Single folded pink rosebud filling the pointed leaf bed (x = 10..42, y = 4..16)
    # Drawn before the front leaf wall so it nestles authentically inside the leaf boat!
    # First: plump folded pink rosebud cone (x = 14..42)
    for x in range(14, 43):
        if x <= 25:
            t = (x - 14) / 11.0
            half_h = 2.8 + 2.8 * math.sin(0.5 * math.pi * t)
            cy_bud = 10.2 - 0.5 * t
        else:
            t = (x - 25) / 17.0
            half_h = 5.6 * ((1.0 - t) ** 0.85)
            cy_bud = 9.7 + 1.8 * t

        yt = int(round(cy_bud - half_h))
        yb = int(round(cy_bud + half_h))
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 42:
                px(img, x, y, pink[0])
            else:
                # Base dome shading across the rosebud
                rel = (y - yt) / max(1, (yb - yt))
                if rel <= 0.25:
                    px(img, x, y, pink[5] if x <= 33 else pink[4])
                elif rel <= 0.55:
                    px(img, x, y, pink[4] if x <= 35 else pink[3])
                elif rel <= 0.8:
                    px(img, x, y, pink[3] if x <= 32 else pink[2])
                else:
                    px(img, x, y, pink[1])

    # Sculpted overlapping furled petal folds & spiral bud crease
    # Foreground wrapping petal S-curve lip running from (17, 12) up-right to (35, 11)
    for x in range(17, 36):
        t = (x - 17) / 18.0
        y_fold = int(round(12.2 - 3.0 * math.sin(math.pi * (t ** 0.85)) - 0.6 * t))
        px(img, x, y_fold - 1, pink[1] if x >= 21 else pink[2])  # tuck shadow under fold
        px(img, x, y_fold, pink[5])  # crisp bright rolled petal edge
        px(img, x, y_fold + 1, pink[4] if x <= 30 else pink[3])

    # Inner spiral cone fold reaching toward the pointed rosebud tip (x = 26..41)
    for x in range(26, 41):
        t = (x - 26) / 15.0
        y_spiral = int(round(7.4 + 3.6 * t))
        px(img, x, y_spiral, red[2] if x >= 31 else pink[1])
        if x <= 39:
            px(img, x, y_spiral + 1, pink[5] if x <= 36 else pink[4])

    # Outer upper-back petal overlap crease (x = 19..30)
    for x in range(19, 30):
        y_top_fold = 6 if x <= 26 else 7
        px(img, x, y_top_fold, pink[3])
        px(img, x, y_top_fold - 1, pink[5])

    # Green rose hip/receptacle base & 3 pointed clasping calyx sepals (x = 10..22, y = 6..15)
    receptacle_spans = {
        9: (11, 15),
        10: (10, 16),
        11: (10, 16),
        12: (10, 16),
        13: (11, 16),
        14: (12, 16),
    }
    for y, (x0, x1) in receptacle_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 9 or y == 14:
                px(img, x, y, foliage[0])
            elif y <= 10:
                px(img, x, y, moss[4])
            elif y <= 12:
                px(img, x, y, foliage[4] if x <= 14 else moss[3])
            else:
                px(img, x, y, foliage[2])

    # Upper pointed green sepal hugging top shoulder of rosebud
    upper_sepal = [
        (14, 7, foliage[0]), (15, 6, foliage[0]), (16, 6, foliage[0]), (17, 6, foliage[0]), (18, 6, foliage[0]),
        (14, 8, moss[4]), (15, 7, moss[5]), (16, 7, moss[4]), (17, 7, moss[4]), (18, 7, foliage[4]), (19, 7, foliage[3]), (20, 7, foliage[0]),
        (15, 8, foliage[3]), (16, 8, foliage[2]), (17, 8, foliage[2]),
    ]
    for sx, sy, col in upper_sepal:
        px(img, sx, sy, col)

    # Middle pointed green sepal clasping across the pink petals
    mid_sepal = [
        (15, 10, moss[4]), (16, 10, moss[4]), (17, 10, moss[3]), (18, 10, foliage[2]),
        (15, 11, moss[4]), (16, 11, moss[5]), (17, 11, moss[4]), (18, 11, moss[3]), (19, 11, foliage[4]), (20, 11, foliage[3]), (21, 11, foliage[2]), (22, 11, foliage[0]),
        (15, 12, foliage[3]), (16, 12, foliage[2]), (17, 12, foliage[1]), (18, 12, foliage[1]), (19, 12, pink[1]),
    ]
    for sx, sy, col in mid_sepal:
        px(img, sx, sy, col)

    # Lower green sepal cradling underside of the bud
    low_sepal = [
        (14, 13, foliage[3]), (15, 13, foliage[3]), (16, 13, moss[3]), (17, 13, foliage[3]), (18, 13, foliage[2]),
        (14, 14, foliage[1]), (15, 14, foliage[2]), (16, 14, foliage[2]), (17, 14, foliage[1]), (18, 14, foliage[0]), (19, 14, foliage[0]),
    ]
    for sx, sy, col in low_sepal:
        px(img, sx, sy, col)

    # 5. Foreground rolled rim & ribbed exterior hull of the long green leaf cart
    for x in range(8, 47):
        if x == 46:
            px(img, 46, 12, foliage[0])
            continue
        yf = leaf_front_y(x)
        ybot = leaf_bot_y(x)
        if ybot < yf:
            ybot = yf

        for y in range(yf, ybot + 1):
            if y == ybot or x == 8 or (x == 45 and y == yf):
                px(img, x, y, foliage[0])
            elif y == yf:
                # Crisp top-lit rolled leaf edge along the foreground rim
                if x <= 32:
                    px(img, x, y, foliage[6])
                elif x <= 41:
                    px(img, x, y, foliage[5])
                else:
                    px(img, x, y, foliage[4])
            elif y == yf + 1:
                px(img, x, y, foliage[5] if x <= 28 else foliage[4])
            else:
                # Ribbed curved green exterior hull shaded toward bottom-right
                rel = (y - yf) / max(1, (ybot - yf))
                if rel < 0.45:
                    px(img, x, y, foliage[4] if x <= 30 else green[3])
                elif rel < 0.78:
                    px(img, x, y, foliage[3] if x <= 32 else foliage[2])
                else:
                    px(img, x, y, foliage[1])

    # Curved lateral leaf veins sweeping up-right along the exterior leaf cart body
    for vx_start in (13, 19, 25, 31, 37):
        for step in range(6):
            vx = vx_start + step
            vy = leaf_bot_y(vx) - 2 - (step * 2) // 3
            if leaf_front_y(vx) + 1 <= vy < leaf_bot_y(vx):
                px(img, vx, vy, green[4] if vx <= 30 else foliage[5])
                if vy + 1 < leaf_bot_y(vx):
                    px(img, vx, vy + 1, foliage[2])

    # Dark occlusion shadow on the leaf hull right behind the two lemon-slice wheels
    for wx in (16, 33):
        for dy in range(-7, 2):
            for dx in range(-7, 8):
                if 41 < dx * dx + dy * dy <= 54:
                    sx, sy = wx + dx, 23 + dy
                    if 8 <= sx <= 44 and leaf_front_y(sx) < sy <= leaf_bot_y(sx):
                        px(img, sx, sy, foliage[0])

    # Small wooden axle blocks under the leaf cart body
    for ax in (15, 16, 17, 32, 33, 34):
        px(img, ax, 16, foliage[2] if ax in (15, 32) else foliage[3])

    # 6. Two bright 13x13 lemon-slice wheels supporting the cart
    draw_lemon_wheel(img, 16, 23)
    draw_lemon_wheel(img, 33, 23)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-peach-pit-strainer", (32, 32), draw_peach_pit_strainer()),
        ("fa-fairy-butterfly-bookstand", (32, 32), draw_butterfly_bookstand()),
        ("fa-fairy-lemon-slice-wheel", (48, 32), draw_lemon_slice_wheel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()