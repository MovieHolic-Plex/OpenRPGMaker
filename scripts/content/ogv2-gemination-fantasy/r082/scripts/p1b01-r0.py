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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
CLEAR = (0, 0, 0, 0)


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            put(img, x, y, color)


def draw_split_pea_kettle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), CLEAR)
    brass = PAL["yellow"]
    warm = PAL["orange"]
    iron = PAL["steel"]
    cream = PAL["cream"]
    straw = PAL["straw"]
    pea = PAL["foliage"]
    moss = PAL["moss"]
    shadow = PAL["kuro"]

    # Soft opaque contact shadow underneath the squat kettle
    for y in range(26, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.5
            dy = (y - 28.3) / 2.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, shadow[0] if d <= 0.62 else shadow[1])

    # Broad forged-iron lifting ears jutting from left (x=0..5) and right (x=26..31)
    # Left ear
    for y in range(9, 17):
        for x in range(0, 6):
            if (x == 0 and y in (9, 16)) or (x == 1 and y in (9, 16) and False):
                continue
            put(img, x, y, iron[0])
    hline(img, 1, 5, 9, iron[0])
    hline(img, 1, 5, 10, iron[4])
    put(img, 1, 10, iron[5])
    put(img, 2, 10, iron[5])
    vline(img, 1, 11, 14, iron[4])
    put(img, 1, 11, iron[5])
    vline(img, 2, 11, 14, iron[0])
    hline(img, 3, 4, 11, iron[0])
    # Hollow loop cutout on left ear
    rect(img, 3, 12, 4, 13, CLEAR)
    hline(img, 2, 4, 14, iron[3])
    hline(img, 1, 5, 15, iron[2])
    put(img, 1, 15, iron[3])
    hline(img, 1, 5, 16, iron[0])

    # Right ear (shaded slightly darker for top-left light)
    for y in range(9, 17):
        for x in range(26, 32):
            if x == 31 and y in (9, 16):
                continue
            put(img, x, y, iron[0])
    hline(img, 26, 30, 9, iron[0])
    hline(img, 26, 30, 10, iron[3])
    put(img, 29, 10, iron[4])
    vline(img, 30, 11, 14, iron[2])
    vline(img, 29, 11, 14, iron[0])
    hline(img, 27, 28, 11, iron[0])
    # Hollow loop cutout on right ear
    rect(img, 27, 12, 28, 13, CLEAR)
    hline(img, 27, 29, 14, iron[2])
    hline(img, 26, 30, 15, iron[1])
    hline(img, 26, 30, 16, iron[0])

    # Squat brass kettle belly (y=10..28)
    belly_spans = {
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (4, 27),
        14: (4, 27),
        15: (4, 27),
        16: (4, 27),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (4, 27),
        22: (4, 27),
        23: (5, 26),
        24: (6, 25),
        25: (7, 24),
        26: (8, 23),
        27: (10, 21),
        28: (12, 19),
    }

    for y, (xl, xr) in belly_spans.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 28:
                put(img, x, y, brass[0])
                continue
            if y == 27 and (x <= xl + 1 or x >= xr - 1):
                put(img, x, y, brass[0])
                continue

            # Normalized coordinates on the squat pot front
            nx = (x - 15.5) / 12.5
            ny = (y - 18.0) / 10.0

            # Spherical brass lighting from top-left
            lx = nx + 0.42
            ly = ny + 0.30
            dist = math.sqrt(lx * lx + ly * ly)

            if nx < -0.78:
                col = brass[2]
            elif dist < 0.30:
                col = brass[5]
            elif dist < 0.56:
                col = brass[4]
            elif dist < 0.88:
                col = brass[3]
            elif dist < 1.18:
                col = brass[2]
            else:
                col = brass[1] if nx < 0.62 else warm[1]

            if y >= 25 and col in (brass[3], brass[4], brass[5]):
                col = brass[2]
            if y == 26 and x > 18:
                col = brass[0] if x == xr - 1 else warm[1]

            put(img, x, y, col)

    # Subtle decorative hammered waist seam and brass rivets across front belly
    for x in range(5, 27):
        if x in (4, 27):
            continue
        cur = img.getpixel((x, 19))
        if cur in (brass[4], brass[5]):
            put(img, x, 19, brass[3])
        elif cur == brass[3]:
            put(img, x, 19, brass[2])
        else:
            put(img, x, 19, brass[1])
    for rx in (8, 12, 19, 23):
        put(img, rx, 18, brass[5] if rx < 16 else brass[3])

    # Iron ear mounting brackets riveted to kettle shoulder
    for y in range(12, 16):
        put(img, 4, y, iron[0])
        put(img, 5, y, iron[3] if y < 14 else iron[2])
        put(img, 26, y, iron[2] if y < 14 else iron[1])
        put(img, 27, y, iron[0])
    put(img, 5, 13, iron[5])
    put(img, 26, 13, iron[4])

    # Open oval brass rim (top plane: y=4..14 -> 11px of 25px kettle height = 44%)
    for y in range(4, 16):
        for x in range(5, 27):
            dx_o = (x - 15.5) / 10.6
            dy_o = (y - 9.2) / 5.3
            do = dx_o * dx_o + dy_o * dy_o

            dx_i = (x - 15.5) / 8.7
            dy_i = (y - 9.3) / 3.9
            di = dx_i * dx_i + dy_i * dy_i

            if do <= 1.0 and di > 1.0:
                if do > 0.80:
                    # Outer outline of rim (dark brass)
                    if y >= 13 or y <= 5 or x <= 6 or x >= 25:
                        put(img, x, y, brass[0])
                    else:
                        put(img, x, y, brass[2])
                elif di < 1.24:
                    # Inner rim edge framing the food
                    put(img, x, y, brass[0] if y >= 11 or x <= 14 else brass[1])
                else:
                    # Rolled top lip of brass rim
                    if x < 14 and y < 10:
                        put(img, x, y, brass[4])
                    elif x < 19 and y < 8:
                        put(img, x, y, brass[3])
                    elif y >= 12 and x < 15:
                        put(img, x, y, brass[4])
                    elif x >= 21 and y >= 10:
                        put(img, x, y, brass[2])
                    else:
                        put(img, x, y, brass[3])

    # Interior cavity & split contents: Left = Yellow Porridge, Right = Green Pea Soup
    for y in range(5, 14):
        for x in range(7, 25):
            dx_i = (x - 15.5) / 8.7
            dy_i = (y - 9.3) / 3.9
            if dx_i * dx_i + dy_i * dy_i <= 1.0:
                # 1px visible inner brass kettle wall along the back arc
                dx_f = (x - 15.5) / 8.5
                dy_f = (y - 9.8) / 3.5
                if dx_f * dx_f + dy_f * dy_f > 1.0 and y <= 7:
                    put(img, x, y, brass[1] if x < 15 else brass[2])
                    continue

                if x <= 13:
                    # Left half: creamy bubbling yellow porridge
                    if y <= 6 or x <= 8:
                        put(img, x, y, straw[3])
                    elif (x + y) % 3 == 0:
                        put(img, x, y, cream[5])
                    else:
                        put(img, x, y, brass[4])
                elif x >= 18:
                    # Right half: thick green split-pea soup
                    if x == 18 or y <= 6:
                        # Cast shadow from the thick iron divider and back rim
                        put(img, x, y, pea[1] if (x == 18 and y <= 8) else pea[2])
                    elif (x * 3 + y * 2) % 5 == 0:
                        put(img, x, y, moss[4])
                    else:
                        put(img, x, y, pea[3] if y < 10 else moss[3])

    # Detail highlights inside yellow porridge (thick grains & simmer bubbles)
    porridge_details = [
        (10, 8, brass[5]),
        (11, 8, cream[6]),
        (9, 9, brass[5]),
        (12, 9, brass[3]),
        (10, 10, cream[5]),
        (11, 10, brass[5]),
        (12, 11, cream[6]),
        (9, 11, straw[4]),
        (11, 12, straw[4]),
    ]
    for px, py, col in porridge_details:
        put(img, px, py, col)

    # Detail highlights inside green pea soup (whole peas & simmer swirl)
    pea_details = [
        (20, 8, pea[5]),
        (21, 8, moss[5]),
        (22, 9, pea[4]),
        (19, 10, pea[4]),
        (20, 10, moss[4]),
        (22, 10, pea[5]),
        (23, 10, pea[2]),
        (20, 11, pea[5]),
        (21, 11, pea[6]),
        (19, 12, moss[3]),
    ]
    for px, py, col in pea_details:
        put(img, px, py, col)

    # Thick iron divider splitting the open oval front-to-back (x=14..17, y=3..15)
    for y in range(4, 15):
        put(img, 14, y, iron[0])
        put(img, 15, y, iron[5] if 5 <= y <= 12 else iron[4])
        put(img, 16, y, iron[3] if 5 <= y <= 12 else iron[2])
        put(img, 17, y, iron[0])

    # Slotted iron divider clamps gripping back rim (y=3..4) and front rim (y=13..16)
    hline(img, 14, 17, 3, iron[0])
    put(img, 15, 4, iron[5])
    put(img, 16, 4, iron[3])

    put(img, 13, 14, iron[0])
    put(img, 18, 14, iron[0])
    put(img, 14, 14, iron[4])
    put(img, 15, 14, iron[5])
    put(img, 16, 14, iron[3])
    put(img, 17, 14, iron[1])
    hline(img, 14, 17, 15, iron[2])
    put(img, 14, 15, iron[3])
    put(img, 17, 15, iron[0])
    put(img, 13, 15, iron[0])
    hline(img, 14, 17, 16, iron[0])

    return img


def draw_cork_brick_seat() -> Image.Image:
    img = Image.new("RGBA", (48, 32), CLEAR)
    rng = random.Random(2026)

    dwood = PAL["darkwood"]
    cork = PAL["cream"]
    leather = PAL["floorwood"]
    brass = PAL["yellow"]
    iron = PAL["steel"]
    shadow = PAL["kuro"]

    # Contact shadows strictly under the left and right cork blocks (leaving wide middle gap transparent)
    for bx0, bx1 in ((4, 16), (31, 43)):
        hline(img, bx0 - 1, bx1 + 1, 28, shadow[1])
        hline(img, bx0, bx1, 28, shadow[0])
        hline(img, bx0 - 1, bx1 + 1, 29, shadow[0])
        put(img, bx0 - 1, 29, shadow[1])
        put(img, bx1 + 1, 29, shadow[1])
        hline(img, bx0 + 1, bx1 - 1, 30, shadow[1])

    # Two thick pale cork blocks (Left: x=4..16, Right: x=31..43, y=15..28), wide 14px gap x=17..30
    for block_idx, (bx0, bx1) in enumerate(((4, 16), (31, 43))):
        for y in range(15, 29):
            for x in range(bx0, bx1 + 1):
                # Rounded bottom corners
                if y == 28 and (x == bx0 or x == bx1):
                    continue
                # Outer outline in darkest shade of cream ramp
                if x == bx0 or x == bx1 or y == 28 or (y == 27 and (x == bx0 + 1 and False)):
                    put(img, x, y, cork[0])
                    continue

                # Cast shadow directly beneath the dark plank seat overhang
                if y == 15:
                    put(img, x, y, cork[1])
                    continue
                if y == 16:
                    put(img, x, y, cork[2] if x > bx0 + 2 else cork[3])
                    continue

                # Volume shading across thick cork block face
                rel_x = x - bx0
                if rel_x == 1:
                    base = cork[5] if block_idx == 0 else cork[4]
                elif rel_x <= 4:
                    base = cork[5] if (y < 20 and block_idx == 0) else cork[4]
                elif rel_x <= 9:
                    base = cork[4]
                elif rel_x == 10:
                    base = cork[3]
                else:
                    base = cork[2]

                # Slight compressed-brick pillow bulge above and below the cinched strap (y=19, y=24)
                if y in (19, 24) and 2 <= rel_x <= 9:
                    base = cork[5]
                if y == 27 and rel_x >= 3:
                    base = cork[2]

                put(img, x, y, base)

        # Porous cork texture flecks and compressed cork brick grain
        for y in range(17, 27):
            for x in range(bx0 + 1, bx1):
                if 20 <= y <= 23:
                    continue
                r = rng.random()
                if r < 0.16:
                    put(img, x, y, cork[2])
                elif r < 0.24:
                    put(img, x, y, cork[1])
                elif r < 0.36 and (x - bx0) <= 8:
                    put(img, x, y, cork[5])

        # Leather strap crossing each pale cork block horizontally (y=20..23, wrapping 1px around sides)
        sx0, sx1 = bx0 - 1, bx1 + 1
        hline(img, sx0 + 1, sx1 - 1, 20, leather[0])
        vline(img, sx0, 21, 22, leather[0])
        vline(img, sx1, 21, 22, leather[0])
        hline(img, sx0 + 1, sx1 - 1, 23, leather[0])

        for x in range(sx0 + 1, sx1):
            rel = x - sx0
            # Top lit half of leather strap
            if rel <= 3:
                c_top = leather[4]
                c_bot = leather[3]
            elif rel <= 10:
                c_top = leather[3] if rel % 2 == 0 else leather[4]
                c_bot = leather[2]
            else:
                c_top = leather[2]
                c_bot = leather[1]
            put(img, x, 21, c_top)
            put(img, x, 22, c_bot)

        # Saddle stitch highlights on strap
        for sx in range(bx0 + 1, bx1, 2):
            if abs(sx - (bx0 + 6)) > 2:
                put(img, sx, 21, leather[5] if sx < bx0 + 8 else leather[3])

        # Brass buckle centered on each leather strap
        cx = bx0 + 6
        rect(img, cx - 1, 20, cx + 1, 23, brass[1])
        put(img, cx - 1, 20, brass[4])
        put(img, cx, 20, brass[5])
        put(img, cx + 1, 20, brass[3])
        put(img, cx - 1, 21, brass[5])
        put(img, cx - 1, 22, brass[3])
        put(img, cx + 1, 21, brass[3])
        put(img, cx + 1, 22, brass[2])
        hline(img, cx - 1, cx + 1, 23, brass[0])
        # Buckle center pin & leather tongue
        put(img, cx, 21, brass[4])
        put(img, cx, 22, leather[1])

    # Dark plank seat spanning across both cork blocks (x=2..45, y=4..14)
    # Top plane: y=4..11 (8px + bevel at y=12 -> 36% of 25px bench height), front face: y=12..14
    for y in range(4, 15):
        for x in range(2, 46):
            # Chamfer outer 4 corners of the heavy timber plank
            if (y == 4 and x in (2, 45)) or (y == 14 and x in (2, 45)):
                continue
            # Darkwood outline
            if (
                y == 4
                or y == 14
                or x == 2
                or x == 45
                or (y == 5 and x in (2, 45))
                or (y == 13 and x in (2, 45))
            ):
                put(img, x, y, dwood[0])
                continue

            if y <= 10:
                # Top surface of dark plank seat (lit from top-left)
                if y == 5 and x < 36:
                    col = dwood[4]
                elif x == 3:
                    col = dwood[4]
                elif x < 18:
                    col = dwood[3]
                elif x < 34:
                    col = dwood[3] if (y % 2 == 1) else dwood[2]
                else:
                    col = dwood[2]
                put(img, x, y, col)
            elif y == 11:
                # Crisp front-top bevel edge catching light
                if x < 16:
                    put(img, x, y, dwood[5])
                elif x < 35:
                    put(img, x, y, dwood[4])
                else:
                    put(img, x, y, dwood[3])
            elif y == 12:
                # Upper front thickness face
                put(img, x, y, dwood[2] if x < 30 else dwood[1])
            elif y == 13:
                # Lower front thickness face
                put(img, x, y, dwood[1])

    # Lengthwise plank split seam & rich wood grain streaks across top plane
    hline(img, 4, 43, 8, dwood[1])
    hline(img, 4, 30, 9, dwood[4])
    for gx, gy, gl, gcol in (
        (6, 6, 9, dwood[4]),
        (9, 6, 4, dwood[5]),
        (19, 6, 8, dwood[2]),
        (22, 7, 7, dwood[4]),
        (31, 6, 8, dwood[1]),
        (7, 10, 10, dwood[2]),
        (21, 10, 11, dwood[3]),
        (35, 10, 7, dwood[1]),
    ):
        hline(img, gx, gx + gl - 1, gy, gcol)

    # Wood knots and recessed iron dowel pins anchoring plank over each cork block
    for kx, ky in ((17, 6), (30, 10)):
        put(img, kx, ky, dwood[1])
        put(img, kx + 1, ky, dwood[1])
        put(img, kx - 1, ky, dwood[4])

    for px in (8, 12, 35, 39):
        put(img, px, 6, iron[1])
        put(img, px, 7, iron[3])
        put(img, px, 10, iron[1])

    # Vertical end-check grain ticks on front plank face
    for fx in (10, 20, 27, 37):
        put(img, fx, 12, dwood[1])
        put(img, fx + 1, 12, dwood[3] if fx < 28 else dwood[2])

    return img


def draw_flap_down_washstand() -> Image.Image:
    img = Image.new("RGBA", (48, 32), CLEAR)

    pine = PAL["cedar"]
    cavity = PAL["wood"]
    basin = PAL["blue"]
    iron = PAL["steel"]
    towel = PAL["cream"]
    shadow = PAL["kuro"]

    # Contact shadow underneath squat pine chest
    hline(img, 4, 43, 28, shadow[1])
    hline(img, 5, 42, 29, shadow[0])
    put(img, 4, 29, shadow[1])
    put(img, 43, 29, shadow[1])
    hline(img, 5, 42, 30, shadow[1])
    hline(img, 6, 10, 30, shadow[0])
    hline(img, 37, 41, 30, shadow[0])

    # Squat pine chest main cabinet body (x=5..42, y=2..29)
    # Top plane: y=2..11 (10px of 28px total height = 35.7%)
    for y in range(2, 12):
        for x in range(5, 43):
            if y == 2 and x in (5, 42):
                continue
            if y == 2 or x == 5 or x == 42:
                put(img, x, y, pine[0])
                continue
            if y == 11:
                # Front molded lip of chest top plane
                put(img, x, y, pine[6] if x < 20 else (pine[5] if x < 35 else pine[4]))
                continue

            # Pine top surface shading (top-left light)
            if y == 3 and x < 34:
                col = pine[6]
            elif x == 6:
                col = pine[6]
            elif x < 16:
                col = pine[5]
            elif x < 33:
                col = pine[4]
            else:
                col = pine[4] if y < 6 else pine[3]
            put(img, x, y, col)

    # Pine plank seams and subtle wood grain on top plane around the basin
    hline(img, 7, 41, 6, pine[3])
    hline(img, 7, 13, 7, pine[5])
    hline(img, 34, 40, 9, pine[3])
    vline(img, 8, 3, 10, pine[3])
    vline(img, 39, 3, 10, pine[3])

    # Nested blue enamel basin in the top of the pine chest (centered at x=23.5, y=6.5)
    for y in range(3, 11):
        for x in range(12, 36):
            dx_o = (x - 23.5) / 11.2
            dy_o = (y - 6.6) / 3.9
            do = dx_o * dx_o + dy_o * dy_o

            dx_i = (x - 23.5) / 8.8
            dy_i = (y - 6.8) / 2.6
            di = dx_i * dx_i + dy_i * dy_i

            if do <= 1.0:
                if do > 0.78:
                    # Outer basin rim outline seated in pine cutout
                    put(img, x, y, basin[0])
                elif di > 1.0:
                    # Glossy rolled blue enamel rim
                    if x < 24 and y <= 6:
                        put(img, x, y, basin[5])
                    elif x < 18 or y <= 5:
                        put(img, x, y, basin[4])
                    elif x > 30 and y >= 8:
                        put(img, x, y, basin[3])
                    else:
                        put(img, x, y, basin[4])
                else:
                    # Concave basin bowl interior (inverted shading: top-left wall in shadow, bottom-right bowl lit)
                    if di > 0.76 and y <= 6:
                        put(img, x, y, basin[0] if y == 4 else basin[1])
                    elif y <= 5 or (y == 6 and x < 23):
                        put(img, x, y, basin[1])
                    elif y == 6 or x < 20:
                        put(img, x, y, basin[2])
                    elif y == 7:
                        put(img, x, y, basin[3] if x < 27 else basin[4])
                    else:
                        put(img, x, y, basin[4])

    # Glossy enamel / water curved catchlight inside lower-right of blue basin
    hline(img, 25, 28, 8, basin[5])
    put(img, 29, 7, basin[5])

    # Chest front face below top counter (y=12..29, x=5..42)
    hline(img, 5, 42, 12, pine[0])
    for y in range(13, 30):
        for x in range(5, 43):
            # Squat cutout under center apron at y=29 leaving sturdy corner feet (x=5..10 and x=37..42)
            if y == 29 and 11 <= x <= 36:
                continue
            if x == 5 or x == 42:
                put(img, x, y, pine[0])
                continue
            if y == 29 and (5 <= x <= 10 or 37 <= x <= 42):
                put(img, x, y, pine[0])
                continue
            if y == 28 and 10 <= x <= 37:
                put(img, x, y, pine[0])
                continue

            # Left corner post (x=6..8) and right corner post (x=39..41)
            if 6 <= x <= 8:
                col = pine[5] if x == 6 else (pine[4] if x == 7 else pine[2])
                if y == 28 and x == 8:
                    col = pine[3]
                put(img, x, y, col)
            elif 39 <= x <= 41:
                col = pine[4] if x == 39 else (pine[3] if x == 40 else pine[2])
                put(img, x, y, col)
            else:
                # Center span (x=9..38)
                if y <= 16:
                    # Open recessed chest interior behind the folded-down front flap
                    if y == 13 or x == 9:
                        put(img, x, y, cavity[0])
                    elif y == 14 or x <= 12:
                        put(img, x, y, cavity[1])
                    else:
                        put(img, x, y, cavity[2] if x > 32 else cavity[1])
                else:
                    # Lower pine chest front panel beneath the flap (y=24..27)
                    if y == 24:
                        put(img, x, y, pine[1])
                    elif y == 25:
                        put(img, x, y, pine[2])
                    else:
                        put(img, x, y, pine[3] if x < 26 else pine[2])

    # Vertical post divider grooves
    vline(img, 8, 13, 28, pine[1])
    vline(img, 39, 13, 28, pine[1])

    # Outward-folded front pine flap (hinged at y=17, jutting forward to y=23, x=7..40)
    for y in range(17, 24):
        x0 = 8 if y == 17 else 7
        x1 = 39 if y == 17 else 40
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 23:
                put(img, x, y, pine[0])
                continue
            if y == 17:
                # Back hinge seam of open flap
                put(img, x, y, pine[2])
            elif y <= 20:
                # Horizontal top plane of the folded-out flap
                if x < 16:
                    put(img, x, y, pine[5] if y > 18 else pine[4])
                elif x < 33:
                    put(img, x, y, pine[4])
                else:
                    put(img, x, y, pine[4] if y == 20 else pine[3])
            elif y == 21:
                # Front-top bevel of the horizontal flap
                put(img, x, y, pine[6] if x < 18 else (pine[5] if x < 34 else pine[4]))
            elif y == 22:
                # Front thickness edge of the pine flap board
                put(img, x, y, pine[3] if x < 26 else pine[2])

    # Two broad forged-steel braces supporting the outward-folded flap (left x=9..14, right x=33..38)
    # 1) Broad angled stay-arms connecting chest opening (y=14..16) out onto flap top sides (y=17..19)
    for bx0, is_left in ((9, True), (35, False)):
        for dy in range(0, 6):
            y = 14 + dy
            shift = 0 if dy < 3 else 1
            x_start = bx0 - (shift if not is_left else 0)
            # Keep clean 4px broad stay strap
            x_s = bx0
            put(img, x_s, y, iron[0])
            put(img, x_s + 1, y, iron[4] if dy >= 2 else iron[3])
            put(img, x_s + 2, y, iron[3] if dy >= 2 else iron[2])
            put(img, x_s + 3, y, iron[0])
        hline(img, bx0, bx0 + 3, 19, iron[0])
        put(img, bx0 + 1, 18, iron[5])

    # 2) Broad heavy under-flap corbel support braces (y=24..28, left x=9..14 and right x=33..38)
    for bx0, is_left in ((9, True), (33, False)):
        # 6px wide at top under flap (y=24..25), stepping cleanly to 4px wide base (y=26..27)
        for y in range(24, 29):
            inset = 0 if y <= 25 else 1
            x0 = bx0 + inset
            x1 = bx0 + 5 - inset
            if y == 28:
                hline(img, x0, x1, y, iron[0])
                continue
            for x in range(x0, x1 + 1):
                if x == x0 or x == x1:
                    put(img, x, y, iron[0])
                elif y == 24:
                    # Under-flap contact shadow
                    put(img, x, y, iron[1])
                elif x == x0 + 1:
                    put(img, x, y, iron[4] if is_left else iron[3])
                elif x == x1 - 1:
                    put(img, x, y, iron[2] if is_left else iron[1])
                else:
                    put(img, x, y, iron[3] if is_left else iron[2])
            # Cast shadow to the right of each broad brace onto the pine panel
            if x1 + 1 <= 38:
                put(img, x1 + 1, y, pine[1])
        # Bright steel rivets on the broad braces
        put(img, bx0 + 2, 25, iron[5])
        put(img, bx0 + 3, 25, iron[4])
        put(img, bx0 + 2, 27, iron[4])

    # Folded cream towel resting on the outward-folded flap and draping over its front edge (x=16..31, y=16..27)
    # Cast shadow from towel onto pine flap and lower panel
    vline(img, 32, 18, 22, pine[2])
    hline(img, 17, 32, 28, pine[0])
    vline(img, 32, 24, 27, pine[1])

    for y in range(16, 28):
        for x in range(16, 32):
            if y == 16 and x in (16, 31):
                continue
            # Scalloped / fringed towel hem at y=27
            if y == 27:
                if x in (16, 31):
                    continue
                put(img, x, y, towel[0] if x % 2 == 0 else towel[1])
                continue

            if x == 16 or x == 31 or y == 16:
                put(img, x, y, towel[0])
                continue

            if y <= 19:
                # Top folded surface of cream towel resting horizontally on flap
                if y == 17 and x < 27:
                    col = towel[6]
                elif y == 19:
                    # Subtle towel double-layer fold crease
                    col = towel[3] if x > 22 else towel[4]
                else:
                    col = towel[5] if x < 26 else towel[4]
                put(img, x, y, col)
            elif y == 20:
                col = towel[5] if x < 28 else towel[4]
                put(img, x, y, col)
            elif y == 21:
                # Rounded cloth roll bending over the front edge of the flap (bright highlight)
                col = towel[6] if x < 25 else towel[5]
                put(img, x, y, col)
            else:
                # Vertical draped front of towel (y=22..26) with soft fabric pleats
                if x in (20, 26):
                    col = towel[3] if y < 25 else towel[2]
                elif x in (18, 23):
                    col = towel[5]
                elif x >= 29:
                    col = towel[3]
                else:
                    col = towel[4]

                # Classic woven dobby border stripe near bottom hem (y=25)
                if y == 25:
                    col = towel[2] if (x % 2 == 0) else towel[3]
                elif y == 26:
                    col = towel[4] if x < 26 else towel[3]

                put(img, x, y, col)

    return img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    valid_rgbs: set[tuple[int, int, int]],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in valid_rgbs:
            x, y = idx % img.width, idx // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-split-pea-kettle", (32, 32), draw_split_pea_kettle()),
        ("fa-camp-cork-brick-seat", (48, 32), draw_cork_brick_seat()),
        ("fa-camp-flap-down-washstand", (48, 32), draw_flap_down_washstand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, VALID_RGBS, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()