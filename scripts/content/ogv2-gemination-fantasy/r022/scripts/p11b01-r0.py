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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (r, g, b) for cols in RAMPS.values() for (r, g, b, _) in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def put_px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Pixel RGB {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_step_stool() -> Image.Image:
    """Draw fa-library-step-stool: short round low-drum oak step stool with worn top ring and casters."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Smooth 26x10 elliptical top plane (3/4 top-down view)
    top_spans = {
        5: (11, 20),
        6: (8, 23),
        7: (6, 25),
        8: (4, 27),
        9: (3, 28),
        10: (3, 28),
        11: (4, 27),
        12: (6, 25),
        13: (8, 23),
        14: (11, 20),
    }

    y_top_min: dict[int, int] = {}
    y_front: dict[int, int] = {}
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            if x not in y_top_min or y < y_top_min[x]:
                y_top_min[x] = y
            if x not in y_front or y > y_front[x]:
                y_front[x] = y

    # Straight cylindrical drum skirt (11 px vertical wall height)
    wall_h = 11
    y_bot = {x: y_front[x] + wall_h for x in range(3, 29)}

    # 1. Opaque contact shadow on floor (offset slightly down-right from top-left light)
    for x in range(4, 29):
        yb = y_bot[min(x, 28)]
        put_px(img, x, yb + 1, col("asphalt", 0))
        if 5 <= x <= 28:
            put_px(img, min(30, x + 1), yb + 1, col("asphalt", 0))
            put_px(img, min(30, x + 1), yb + 2, col("pavement", 0))

    # Extra grounding shadow pads right beneath the 3 casters
    for sx, sy in [
        (6, 26), (7, 27), (8, 27), (9, 26),
        (14, 28), (15, 29), (16, 29), (17, 29), (18, 28),
        (22, 26), (23, 27), (24, 27), (25, 26), (26, 26),
    ]:
        put_px(img, sx, sy, col("asphalt", 0))
    for sx, sy in [(10, 26), (19, 28), (26, 25)]:
        put_px(img, sx, sy, col("pavement", 0))

    # 2. Three small swivel casters peeking underneath the drum rim (left, center-front, right)
    # Left caster
    put_px(img, 6, 24, col("steel", 0))
    put_px(img, 7, 24, col("steel", 5))
    put_px(img, 6, 25, col("steel", 0))
    put_px(img, 7, 25, col("steel", 4))
    put_px(img, 8, 25, col("steel", 2))
    put_px(img, 9, 25, col("steel", 0))
    put_px(img, 7, 26, col("steel", 0))
    put_px(img, 8, 26, col("steel", 0))

    # Front-center caster
    put_px(img, 14, 26, col("steel", 0))
    put_px(img, 15, 26, col("steel", 5))
    put_px(img, 16, 26, col("steel", 3))
    put_px(img, 17, 26, col("steel", 0))
    put_px(img, 14, 27, col("steel", 0))
    put_px(img, 15, 27, col("steel", 4))
    put_px(img, 16, 27, col("steel", 1))
    put_px(img, 17, 27, col("steel", 0))
    put_px(img, 15, 28, col("steel", 0))
    put_px(img, 16, 28, col("steel", 0))

    # Right caster (slightly darker on shadowed side)
    put_px(img, 24, 24, col("steel", 3))
    put_px(img, 25, 24, col("steel", 0))
    put_px(img, 22, 25, col("steel", 0))
    put_px(img, 23, 25, col("steel", 3))
    put_px(img, 24, 25, col("steel", 1))
    put_px(img, 25, 25, col("steel", 0))
    put_px(img, 23, 26, col("steel", 0))
    put_px(img, 24, 26, col("steel", 0))

    # 3. Cylindrical wooden drum side wall (no holes on the front)
    def cyl_shade(x_pos: int) -> int:
        if x_pos == 4:
            return 3
        if x_pos in (5, 6):
            return 5
        if 7 <= x_pos <= 11:
            return 6
        if 12 <= x_pos <= 16:
            return 5
        if 17 <= x_pos <= 20:
            return 4
        if 21 <= x_pos <= 23:
            return 3
        if 24 <= x_pos <= 25:
            return 2
        return 1

    stave_seams = {7, 12, 17, 22}

    for x in range(3, 29):
        yf = y_front[x]
        yb = y_bot[x]
        if x in (3, 28):
            for y in range(yf, yb + 1):
                put_px(img, x, y, col("wood", 0))
            continue

        s = cyl_shade(x)
        for dy in range(1, wall_h + 1):
            y = yf + dy
            if dy == wall_h:
                # Bottom outline of oak drum
                c = col("wood", 0)
            elif dy == 1:
                # Thick top step plate vertical edge
                if 7 <= x <= 11:
                    c = col("cedar", 4)
                else:
                    c = col("wood", s)
            elif dy == 2:
                # Overhang crease shadow beneath the top lid
                c = col("wood", max(1, s - 2))
            elif dy == 9:
                # Top bevel highlight of lower drum hoop band
                if 7 <= x <= 12:
                    c = col("cedar", 4)
                else:
                    c = col("wood", min(6, s + 1) if x < 24 else s)
            elif dy == 10:
                # Lower wooden hoop band face
                c = col("wood", s)
            else:
                # Vertical oak staves with subtle wood grain
                if x in stave_seams:
                    c = col("wood", max(1, s - 1))
                elif 8 <= x <= 10 and dy in (3, 4):
                    c = col("cedar", 4)
                elif (x, dy) in {(10, 6), (14, 5), (15, 7), (19, 6), (21, 5)}:
                    c = col("wood", max(1, s - 1))
                else:
                    c = col("wood", s)
            put_px(img, x, y, c)

    # 4. Flat circular top plane seen from above with a pale scuffed/worn ring
    for y, (x0, x1) in top_spans.items():
        for x in range(x0, x1 + 1):
            is_back_outline = (
                y == 5
                or x in (3, 28)
                or (y <= 9 and (x == x0 or x == x1))
                or (y > 5 and y <= 9 and (x < top_spans[y - 1][0] or x > top_spans[y - 1][1]))
            )
            is_front_bevel = (y == y_front[x]) and (3 < x < 28)

            if is_back_outline:
                put_px(img, x, y, col("wood", 0))
            elif is_front_bevel:
                if 5 <= x <= 13:
                    put_px(img, x, y, col("cedar", 5))
                elif 14 <= x <= 19:
                    put_px(img, x, y, col("cedar", 4))
                elif 20 <= x <= 24:
                    put_px(img, x, y, col("wood", 5))
                else:
                    put_px(img, x, y, col("wood", 3))
            else:
                rn = math.hypot((x - 15.5) / 11.4, (y - 9.5) / 4.15)
                if 0.72 <= rn < 0.85:
                    # Thin recessed tread groove framing the worn ring
                    c = col("wood", 3 if (x + y < 26) else 2)
                elif 0.44 <= rn < 0.72:
                    # Worn pale scuffed ring on flat step top
                    if x <= 15 and y <= 10:
                        c = col("cedar", 6)
                    elif x >= 21 and y >= 10:
                        c = col("cedar", 4)
                    elif (x, y) in {(9, 10), (16, 12), (21, 8)}:
                        c = col("cedar", 4)
                    else:
                        c = col("cedar", 5)
                else:
                    # Oak plank grain inside center medallion and outer margin
                    if y in (7, 9, 11) and x < 18:
                        c = col("wood", 6)
                    elif x >= 22 or y == 13:
                        c = col("wood", 4)
                    else:
                        c = col("wood", 5)
                put_px(img, x, y, c)

    return img


def draw_reading_carrel() -> Image.Image:
    """Draw fa-reading-carrel: oak study desk with tall side panels, top shelf, closed book, inkwell & candle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Floor contact shadow (opaque dark palette shades)
    # Shadow under left side panel foot
    draw.rectangle([3, 29, 7, 30], fill=col("asphalt", 0))
    put_px(img, 8, 29, col("pavement", 0))
    # Shadow under right side panel foot
    draw.rectangle([24, 29, 29, 30], fill=col("asphalt", 0))
    put_px(img, 30, 29, col("pavement", 0))
    put_px(img, 30, 30, col("pavement", 0))
    # Shadow inside recessed knee opening
    draw.rectangle([6, 27, 25, 27], fill=col("asphalt", 0))
    draw.rectangle([6, 28, 25, 28], fill=col("pavement", 0))

    # 2. Deep knee opening & recessed modesty backboard (x=6..25, y=24..28)
    # Inner leg thickness columns
    for y in range(24, 29):
        put_px(img, 6, y, col("darkwood", 2 if y < 27 else 1))
        put_px(img, 25, y, col("darkwood", 0))
    put_px(img, 6, 28, col("darkwood", 0))

    # Recessed modesty panel under desk apron
    draw.rectangle([7, 24, 24, 24], fill=col("darkwood", 0))
    draw.rectangle([7, 25, 24, 25], fill=col("darkwood", 1))
    draw.rectangle([10, 25, 20, 25], fill=col("darkwood", 2))
    draw.rectangle([7, 26, 24, 26], fill=col("darkwood", 0))

    # 3. Upper shelf spanning between tall side panels (x=6..25, y=2..8)
    draw.rectangle([6, 2, 25, 2], fill=col("wood", 0))
    for y in range(3, 6):
        for x in range(6, 26):
            if y == 3:
                c = col("wood", 6 if x < 18 else 5)
            elif y == 4:
                if x < 14:
                    c = col("cedar", 4)
                elif x < 21:
                    c = col("wood", 6)
                else:
                    c = col("wood", 5)
            else:
                c = col("wood", 6 if x < 16 else 5)
            if (x, y) in {(11, 3), (19, 5), (8, 5)}:
                c = col("wood", 4)
            put_px(img, x, y, c)
    # Shelf top front edge bevel
    for x in range(6, 26):
        if x < 14:
            put_px(img, x, 6, col("cedar", 5))
        elif x < 21:
            put_px(img, x, 6, col("cedar", 4))
        else:
            put_px(img, x, 6, col("wood", 6))
    # Shelf front thickness fascia & underside outline
    for x in range(6, 26):
        put_px(img, x, 7, col("wood", 4 if x < 17 else 3))
        put_px(img, x, 8, col("wood", 0))

    # 4. Recessed wooden backboard under the top shelf (x=6..25, y=9..12)
    for x in range(6, 26):
        put_px(img, x, 9, col("darkwood", 1))
        seam = x in (10, 15, 20)
        left_cast = x in (6, 7)
        if seam or left_cast:
            put_px(img, x, 10, col("darkwood", 1))
            put_px(img, x, 11, col("darkwood", 2))
        else:
            put_px(img, x, 10, col("darkwood", 3))
            put_px(img, x, 11, col("darkwood", 4 if x < 19 else 3))
        put_px(img, x, 12, col("darkwood", 1))

    # Subtle warm candlelight bounce on backboard behind right-side candle
    for bx, by, b_idx in [(21, 11, 3), (22, 10, 4), (23, 10, 3), (24, 11, 3)]:
        put_px(img, bx, by, col("wood", b_idx))

    # 5. Pale reading desk surface seen clearly from above (x=6..25, y=13..20)
    for y in range(13, 20):
        for x in range(6, 26):
            if x == 6 or (x == 7 and y <= 15):
                # Cast shadow from tall left side panel
                c = col("cedar", 3)
            elif y <= 16 and 8 <= x <= 18:
                c = col("cedar", 6)
            elif x >= 23 or y == 19:
                c = col("cedar", 4)
            else:
                c = col("cedar", 5)
            # Subtle pale wood grain streaks
            if (x, y) in {(9, 13), (12, 13), (19, 17), (16, 18), (21, 19)}:
                c = col("cedar", 4)
            put_px(img, x, y, c)

    # Front lip highlight of pale reading desk surface (y=20)
    for x in range(6, 26):
        if x in (6, 25):
            put_px(img, x, 20, col("cedar", 3))
        elif x < 17:
            put_px(img, x, 20, col("cedar", 6))
        else:
            put_px(img, x, 20, col("cedar", 5))

    # 6. Desk front oak apron above knee opening (x=6..25, y=21..23)
    for x in range(6, 26):
        if x == 6:
            put_px(img, x, 21, col("wood", 2))
            put_px(img, x, 22, col("wood", 1))
        elif x < 17:
            put_px(img, x, 21, col("wood", 4))
            put_px(img, x, 22, col("wood", 3))
        else:
            put_px(img, x, 21, col("wood", 3))
            put_px(img, x, 22, col("wood", 2))
        put_px(img, x, 23, col("wood", 0))

    # 7. Tall oak side panels on left (x=2..5) and right (x=26..29), stepped forward in 3/4 view
    # Left tall side panel
    for y in range(2, 30):
        put_px(img, 2, y, col("wood", 0))
        if 3 <= y <= 6:
            # Joinery seam flush with top shelf
            put_px(img, 5, y, col("wood", 2))
        else:
            put_px(img, 5, y, col("wood", 0))
    put_px(img, 3, 2, col("wood", 0))
    put_px(img, 4, 2, col("wood", 0))
    put_px(img, 3, 29, col("wood", 0))
    put_px(img, 4, 29, col("wood", 0))

    # Left panel upper shelf-level cap (y=3..6), step drop (y=7..9), forward wing top (y=10..14), front post (y=15..28)
    for y in range(3, 6):
        put_px(img, 3, y, col("cedar", 4))
        put_px(img, 4, y, col("wood", 6))
    put_px(img, 3, 3, col("cedar", 5))
    put_px(img, 3, 6, col("cedar", 5))
    put_px(img, 4, 6, col("cedar", 4))
    for y in range(7, 10):
        put_px(img, 3, y, col("wood", 4))
        put_px(img, 4, y, col("wood", 3))
    for y in range(10, 14):
        put_px(img, 3, y, col("cedar", 4))
        put_px(img, 4, y, col("wood", 6))
    put_px(img, 3, 14, col("cedar", 5))
    put_px(img, 4, 14, col("cedar", 4))
    for y in range(15, 29):
        left_c = col("wood", 5 if y < 25 else 4)
        right_c = col("wood", 4 if y < 25 else 3)
        if y in (17, 18):
            left_c = col("wood", 6)
        elif y in (22, 27):
            right_c = col("wood", 2)
        put_px(img, 3, y, left_c)
        put_px(img, 4, y, right_c)

    # Right tall side panel (shaded slightly darker from top-left light)
    for y in range(2, 30):
        put_px(img, 29, y, col("wood", 0))
        if 3 <= y <= 6:
            put_px(img, 26, y, col("wood", 2))
        else:
            put_px(img, 26, y, col("wood", 0))
    put_px(img, 27, 2, col("wood", 0))
    put_px(img, 28, 2, col("wood", 0))
    put_px(img, 27, 29, col("wood", 0))
    put_px(img, 28, 29, col("wood", 0))

    for y in range(3, 6):
        put_px(img, 27, y, col("wood", 6))
        put_px(img, 28, y, col("wood", 5))
    put_px(img, 27, 6, col("cedar", 4))
    put_px(img, 28, 6, col("wood", 6))
    for y in range(7, 10):
        put_px(img, 27, y, col("wood", 3))
        put_px(img, 28, y, col("wood", 2))
    for y in range(10, 14):
        put_px(img, 27, y, col("wood", 6))
        put_px(img, 28, y, col("wood", 5))
    put_px(img, 27, 14, col("cedar", 4))
    put_px(img, 28, 14, col("wood", 5))
    for y in range(15, 29):
        left_c = col("wood", 4 if y < 25 else 3)
        right_c = col("wood", 2 if y < 26 else 1)
        if y in (19, 24):
            left_c = col("wood", 3)
        put_px(img, 27, y, left_c)
        put_px(img, 28, y, right_c)

    # 8. Off-center props on the reading desk surface: closed book, inkwell, and candle
    # Prop A: Closed blue hardcover book (left-of-center, x=7..13, y=14..19)
    # Subtle drop shadow on desk
    for y in range(15, 20):
        put_px(img, 14, y, col("cedar", 3))
    for x in range(8, 14):
        put_px(img, x, 20, col("cedar", 4))

    # Closed book cover & spine
    for x in range(7, 14):
        put_px(img, x, 14, col("blue", 0))
        put_px(img, x, 19, col("blue", 0))
    for y in range(14, 20):
        put_px(img, 7, y, col("blue", 0))
    for y in range(14, 18):
        put_px(img, 13, y, col("blue", 0))

    put_px(img, 8, 15, col("blue", 5))
    put_px(img, 9, 15, col("blue", 4))
    put_px(img, 10, 15, col("blue", 4))
    put_px(img, 11, 15, col("blue", 4))
    put_px(img, 12, 15, col("blue", 3))

    put_px(img, 8, 16, col("blue", 4))
    put_px(img, 9, 16, col("blue", 3))
    put_px(img, 10, 16, col("yellow", 4))  # single gold foil emblem on closed cover
    put_px(img, 11, 16, col("blue", 3))
    put_px(img, 12, 16, col("blue", 3))

    put_px(img, 8, 17, col("blue", 2))
    for x in range(9, 13):
        put_px(img, x, 17, col("blue", 2))

    # Closed paper page block along front thickness
    put_px(img, 8, 18, col("blue", 1))
    put_px(img, 9, 18, col("cream", 5))
    put_px(img, 10, 18, col("cream", 5))
    put_px(img, 11, 18, col("cream", 5))
    put_px(img, 12, 18, col("cream", 4))
    put_px(img, 13, 18, col("cream", 1))
    put_px(img, 10, 19, col("red", 3))  # tiny bookmark ribbon tip

    # Prop B: Squat dark glass inkwell (off-center back-mid-right, x=15..18, y=13..16)
    put_px(img, 16, 13, col("glass", 4))
    put_px(img, 17, 13, col("ink", 0))
    put_px(img, 15, 14, col("glass", 0))
    put_px(img, 16, 14, col("glass", 6))  # specular glass glint
    put_px(img, 17, 14, col("glass", 2))
    put_px(img, 18, 14, col("glass", 0))
    put_px(img, 15, 15, col("glass", 0))
    put_px(img, 16, 15, col("glass", 3))
    put_px(img, 17, 15, col("ink", 1))
    put_px(img, 18, 15, col("glass", 0))
    put_px(img, 16, 16, col("glass", 0))
    put_px(img, 17, 16, col("glass", 0))
    # Inkwell contact shadow on desk
    put_px(img, 15, 16, col("cedar", 3))
    put_px(img, 18, 16, col("cedar", 3))
    put_px(img, 19, 15, col("cedar", 3))
    put_px(img, 19, 16, col("cedar", 3))

    # Prop C: Off-center candle in small brass saucer on right side (x=20..24, y=10..18)
    # Warm flame tip rising in front of dark recessed backboard
    put_px(img, 22, 10, col("orange", 3))
    put_px(img, 22, 11, col("yellow", 5))
    put_px(img, 23, 11, col("orange", 4))
    put_px(img, 22, 12, col("yellow", 4))
    put_px(img, 23, 12, col("orange", 2))

    # Cream wax pillar (x=21..24, y=13..16)
    for y in range(13, 17):
        put_px(img, 21, y, col("cream", 0))
        put_px(img, 24, y, col("cream", 0))
    put_px(img, 22, 13, col("cream", 6))
    put_px(img, 23, 13, col("cream", 5))
    put_px(img, 22, 14, col("cream", 5))
    put_px(img, 23, 14, col("cream", 4))
    put_px(img, 22, 15, col("cream", 5))
    put_px(img, 23, 15, col("cream", 4))
    put_px(img, 22, 16, col("cream", 4))
    put_px(img, 23, 16, col("cream", 3))

    # Brass candlestick saucer base (x=20..24, y=17..18)
    put_px(img, 20, 17, col("yellow", 0))
    put_px(img, 21, 17, col("yellow", 4))
    put_px(img, 22, 17, col("yellow", 5))
    put_px(img, 23, 17, col("yellow", 3))
    put_px(img, 24, 17, col("yellow", 0))
    put_px(img, 21, 18, col("yellow", 0))
    put_px(img, 22, 18, col("yellow", 1))
    put_px(img, 23, 18, col("yellow", 0))
    # Candle holder cast shadow on desk
    put_px(img, 22, 19, col("cedar", 3))
    put_px(img, 23, 19, col("cedar", 3))
    put_px(img, 24, 18, col("cedar", 3))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-step-stool": draw_step_stool(),
        "fa-reading-carrel": draw_reading_carrel(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()