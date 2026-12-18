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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {name: [hex_to_rgb(h) for h in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for shades in PALETTE.values() for rgb in shades}


def col(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img, y, x0, x1, color):
    if 0 <= y < img.height:
        for x in range(max(0, x0), min(img.width - 1, x1) + 1):
            img.putpixel((x, y), color)


def vspan(img, x, y0, y1, color):
    if 0 <= x < img.width:
        for y in range(max(0, y0), min(img.height - 1, y1) + 1):
            img.putpixel((x, y), color)


def rect_fill(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"Forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError("Sprite contains no opaque pixels")


def make_hotplate():
    """fa-dwarf-hex-stone-hotplate: 32x32 px.
    A single golden flatbread covers the hexagonal granite top of a squat iron stove,
    with a bright wedge of fire visible through the front opening.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under squat hexagonal iron stove
    shadow_spans = {
        26: (4, 27, "asphalt", 1),
        27: (4, 27, "asphalt", 1),
        28: (6, 25, "asphalt", 1),
        29: (8, 23, "asphalt", 1),
        30: (9, 22, "asphalt", 1),
    }
    for y, (x0, x1, rmp, idx) in shadow_spans.items():
        hspan(img, y, x0, x1, col(rmp, idx))
    hspan(img, 27, 6, 25, col("asphalt", 0))
    hspan(img, 28, 8, 23, col("asphalt", 0))
    hspan(img, 29, 10, 21, col("asphalt", 0))

    # 2. Hexagonal granite top plane geometry (y=3..14)
    hex_rows = {
        3: (10, 21),
        4: (8, 23),
        5: (7, 24),
        6: (5, 26),
        7: (4, 27),
        8: (3, 28),
        9: (3, 28),
        10: (4, 27),
        11: (5, 26),
        12: (7, 24),
        13: (8, 23),
        14: (10, 21),
    }
    y_top_bot = {}
    for y, (x0, x1) in hex_rows.items():
        for x in range(x0, x1 + 1):
            y_top_bot[x] = max(y_top_bot.get(x, y), y)

    # 3. Squat hexagonal iron stove body (x=5..26, sitting under granite slab)
    stove_bot = {
        5: 25, 6: 26, 7: 27, 8: 27, 9: 28,
        10: 28, 11: 28, 12: 28, 13: 28, 14: 28, 15: 28,
        16: 28, 17: 28, 18: 28, 19: 28, 20: 28, 21: 28,
        22: 28, 23: 27, 24: 27, 25: 26, 26: 25,
    }
    for x in range(5, 27):
        y_start = y_top_bot[x] + 4
        y_end = stove_bot[x]
        for y in range(y_start, y_end + 1):
            if x == 5 or x == 26 or y == y_end:
                c = col("kuro", 0)
            elif y == y_start:
                # Overhang shadow beneath granite top
                c = col("kuro", 1)
            elif x <= 9:
                # Left angled iron face (top-left lit)
                if x == 9:
                    c = col("kuro", 5) if y < y_end - 1 else col("kuro", 4)
                else:
                    c = col("kuro", 4) if (x + y) % 5 != 0 else col("kuro", 3)
            elif x <= 21:
                # Center front iron face
                if y == y_start + 1:
                    c = col("kuro", 4)
                elif y >= y_end - 2:
                    c = col("kuro", 2)
                else:
                    c = col("kuro", 3)
            else:
                # Right angled iron face (shaded)
                if x == 22:
                    c = col("kuro", 2)
                else:
                    c = col("kuro", 1) if y > y_start + 2 else col("kuro", 2)
            px(img, x, y, c)

    # Squat dwarf iron corner feet
    # Outer left foot
    rect_fill(img, 5, 25, 6, 27, col("kuro", 0))
    px(img, 6, 25, col("kuro", 4))
    px(img, 6, 26, col("kuro", 3))
    # Front-left corner foot
    rect_fill(img, 9, 27, 11, 29, col("kuro", 0))
    px(img, 10, 27, col("kuro", 5))
    px(img, 10, 28, col("kuro", 3))
    # Front-right corner foot
    rect_fill(img, 20, 27, 22, 29, col("kuro", 0))
    px(img, 21, 27, col("kuro", 3))
    px(img, 21, 28, col("kuro", 2))
    # Outer right foot
    rect_fill(img, 25, 25, 26, 27, col("kuro", 0))
    px(img, 25, 25, col("kuro", 2))
    px(img, 25, 26, col("kuro", 1))

    # Iron rivets on stove facets
    px(img, 7, 20, col("kuro", 5))
    px(img, 7, 21, col("kuro", 1))
    px(img, 10, 20, col("kuro", 5))
    px(img, 21, 20, col("kuro", 4))
    px(img, 24, 20, col("kuro", 3))
    px(img, 24, 21, col("kuro", 0))

    # 4. Front stove opening & bright wedge of fire (x=11..20, y=19..27)
    hspan(img, 19, 13, 18, col("kuro", 0))
    px(img, 12, 20, col("kuro", 0))
    px(img, 19, 20, col("kuro", 0))
    vspan(img, 11, 21, 26, col("kuro", 0))
    vspan(img, 20, 21, 26, col("kuro", 0))

    # Warm fire-lit hearth lip at bottom of opening
    hspan(img, 27, 11, 20, col("kuro", 0))
    hspan(img, 27, 12, 19, col("orange", 1))
    hspan(img, 27, 14, 17, col("orange", 2))
    px(img, 12, 26, col("orange", 0))
    px(img, 19, 26, col("orange", 0))

    # Deep firebox interior background
    for y in range(20, 27):
        x0 = 13 if y == 20 else 12
        x1 = 18 if y == 20 else 19
        for x in range(x0, x1 + 1):
            if y <= 21:
                px(img, x, y, col("red", 1))
            elif y <= 23:
                px(img, x, y, col("red", 2))
            else:
                px(img, x, y, col("orange", 1))

    # Bright wedge of fire licking upward through front opening
    # Base coals & wide lower flame
    hspan(img, 26, 12, 19, col("orange", 2))
    hspan(img, 26, 13, 18, col("orange", 4))
    hspan(img, 26, 14, 17, col("yellow", 4))

    hspan(img, 25, 13, 18, col("orange", 3))
    hspan(img, 25, 14, 17, col("yellow", 5))
    px(img, 13, 25, col("orange", 4))

    # Mid flame wedge tapering diagonally/upward
    px(img, 13, 24, col("orange", 3))
    px(img, 14, 24, col("yellow", 4))
    px(img, 15, 24, col("yellow", 5))
    px(img, 16, 24, col("yellow", 5))
    px(img, 17, 24, col("yellow", 4))
    px(img, 18, 24, col("orange", 2))

    px(img, 14, 23, col("orange", 4))
    px(img, 15, 23, col("yellow", 4))
    px(img, 16, 23, col("yellow", 5))
    px(img, 17, 23, col("orange", 4))

    px(img, 14, 22, col("orange", 2))
    px(img, 15, 22, col("orange", 4))
    px(img, 16, 22, col("yellow", 5))
    px(img, 17, 22, col("yellow", 3))

    px(img, 15, 21, col("orange", 3))
    px(img, 16, 21, col("yellow", 4))
    px(img, 16, 20, col("orange", 4))

    # 5. Hexagonal granite top slab + 3px thick front granite facets
    for y, (x0, x1) in hex_rows.items():
        for x in range(x0, x1 + 1):
            if y == 3 or x == x0 or x == x1:
                c = col("concrete", 0)
            elif y <= 5 or x <= x0 + 2:
                c = col("concrete", 5)
            elif x >= x1 - 2:
                c = col("concrete", 3)
            else:
                c = col("concrete", 4)
            px(img, x, y, c)

    # Granite mineral speckles on exposed top rim/corners
    speckles_light = [(9, 4), (6, 7), (4, 8), (5, 10), (9, 13), (12, 13), (20, 4)]
    speckles_dark = [(8, 5), (4, 9), (7, 11), (11, 14), (25, 7), (26, 9), (23, 12)]
    for sx, sy in speckles_light:
        px(img, sx, sy, col("concrete", 6))
    for sx, sy in speckles_dark:
        px(img, sx, sy, col("concrete", 2))

    # Granite front 3px bevel (3 visible facets: left-front, center-front, right-front)
    for x in range(3, 29):
        yb = y_top_bot[x]
        # Crisp front lip of top plane
        if x not in (3, 28):
            if x <= 9:
                px(img, x, yb, col("concrete", 6))
            elif x <= 21:
                px(img, x, yb, col("concrete", 5))
            else:
                px(img, x, yb, col("concrete", 3))

        for dy in (1, 2, 3):
            yy = yb + dy
            if x == 3 or x == 28 or dy == 3:
                c = col("concrete", 0)
            elif x <= 9:
                if x == 9 and dy == 1:
                    c = col("concrete", 5)
                else:
                    c = col("concrete", 4) if dy == 1 else col("concrete", 3)
            elif x <= 21:
                c = col("concrete", 3) if dy == 1 else col("concrete", 2)
            else:
                if x == 22 and dy == 1:
                    c = col("concrete", 2)
                else:
                    c = col("concrete", 2) if dy == 1 else col("concrete", 1)
            px(img, x, yy, c)

    # Extra granite speckles on front bevel
    px(img, 6, 12, col("concrete", 5))
    px(img, 12, 15, col("concrete", 4))
    px(img, 15, 16, col("concrete", 1))
    px(img, 19, 15, col("concrete", 4))
    px(img, 24, 15, col("concrete", 3))

    # 6. Single golden flatbread covering the hexagonal granite top (y=4..13)
    bread_rows = {
        4: (11, 20),
        5: (9, 22),
        6: (7, 24),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (7, 24),
        11: (8, 23),
        12: (10, 21),
        13: (12, 19),
    }
    bread_pixels = set()
    for y, (x0, x1) in bread_rows.items():
        for x in range(x0, x1 + 1):
            bread_pixels.add((x, y))

    for (x, y) in sorted(bread_pixels):
        is_edge = any(
            (x + dx, y + dy) not in bread_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, col("orange", 0))
        elif (x, y + 1) not in bread_pixels or (
            (x, y + 2) not in bread_pixels and y >= 11
        ):
            # Baked puffy golden-brown bottom crust rim
            px(img, x, y, col("orange", 3) if x < 18 else col("orange", 2))
        else:
            # Top-left to bottom-right golden baked shading
            d = (x - 8) + (y - 5) * 1.4
            if d < 5.5:
                px(img, x, y, col("yellow", 5))
            elif d < 12.0:
                px(img, x, y, col("yellow", 4))
            elif d < 16.5:
                px(img, x, y, col("orange", 4))
            else:
                px(img, x, y, col("yellow", 3))

    # Toasted flatbread char blisters & raised golden bubbles
    blisters = [(11, 6), (16, 6), (13, 8), (19, 8), (10, 9), (16, 10), (21, 9)]
    for bx, by in blisters:
        px(img, bx, by, col("orange", 2))
        px(img, bx - 1, by, col("yellow", 5))
    px(img, 14, 8, col("orange", 3))
    px(img, 17, 10, col("orange", 3))

    return img


def make_sugar_bin():
    """fa-dwarf-faceted-copper-sugar-bin: 32x32 px.
    A faceted copper bin flares outward at its open rim, with three large white
    sugar blocks jutting above the lip and a square scoop notch cut into the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under faceted copper base
    hspan(img, 26, 6, 25, col("asphalt", 1))
    hspan(img, 27, 6, 25, col("asphalt", 1))
    hspan(img, 28, 7, 24, col("asphalt", 1))
    hspan(img, 29, 9, 22, col("asphalt", 1))
    hspan(img, 30, 11, 20, col("asphalt", 1))
    hspan(img, 27, 8, 23, col("asphalt", 0))
    hspan(img, 28, 9, 22, col("asphalt", 0))
    hspan(img, 29, 11, 20, col("asphalt", 0))

    # 2. Flared open rim geometry (x=2..29, y=5..13)
    y_back_rim = {
        2: 9, 3: 8, 4: 8, 5: 7, 6: 7, 7: 6, 8: 6,
        9: 5, 10: 5, 11: 5, 12: 5, 13: 5, 14: 5, 15: 5,
        16: 5, 17: 5, 18: 5, 19: 5, 20: 5, 21: 5, 22: 5,
        23: 6, 24: 6, 25: 7, 26: 7, 27: 8, 28: 8, 29: 9,
    }
    y_front_rim = {
        2: 10, 3: 10, 4: 11, 5: 11, 6: 12, 7: 12, 8: 13,
        9: 13, 10: 13, 11: 13, 12: 13, 13: 13, 14: 13, 15: 13,
        16: 13, 17: 13, 18: 13, 19: 13, 20: 13, 21: 13, 22: 13,
        23: 13, 24: 12, 25: 12, 26: 11, 27: 11, 28: 10, 29: 10,
    }

    # Back rim lip & shaded interior copper walls
    for x in range(2, 30):
        yb = y_back_rim[x]
        yf = y_front_rim[x]
        for y in range(yb, yf + 1):
            if y == yb or x in (2, 29):
                px(img, x, y, col("aka", 0))
            elif y == yb + 1:
                # Top plane of back flared copper lip
                if x <= 10:
                    px(img, x, y, col("aka", 5))
                elif x <= 21:
                    px(img, x, y, col("aka", 4))
                else:
                    px(img, x, y, col("aka", 3))
            else:
                # Inside wall of copper bin (left interior shaded, right interior lit)
                if x <= 15:
                    px(img, x, y, col("aka", 1))
                else:
                    px(img, x, y, col("aka", 2))

    # 3. Loose granular white sugar bed inside open bin & behind front notch
    for x in range(4, 28):
        y0 = y_back_rim[x] + 2
        y1 = 17 if (12 <= x <= 19) else y_front_rim[x]
        for y in range(y0, y1 + 1):
            if x < 14:
                c = col("white", 4)
            elif x < 21:
                c = col("white", 3)
            else:
                c = col("white", 2)
            if (x * 3 + y * 5) % 7 == 0:
                c = col("white", 5)
            px(img, x, y, c)

    # Helper to draw a chunky 3D 3/4-view white sugar block
    def draw_sugar_cube(x0, y0, w, h_top, h_front):
        # x0..x0+w-1 total width; top plane height h_top, front height h_front
        x1 = x0 + w - 1
        split_x = x0 + w - 3  # right shaded facet starts here
        y_mid = y0 + h_top
        y1 = y_mid + h_front - 1

        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                # Trim upper corners slightly for 3/4 perspective block
                if y == y0 and x in (x0, x1):
                    continue
                is_top_edge = (y == y0) or (y == y0 + 1 and x in (x0, x1))
                is_side_edge = (x == x0 or x == x1)
                is_bot_edge = (y == y1)
                if is_top_edge or is_side_edge:
                    px(img, x, y, col("white", 0))
                elif is_bot_edge:
                    px(img, x, y, col("white", 1))
                elif y < y_mid:
                    # Bright top plane of sugar block
                    c = col("white", 6) if (x < split_x) else col("white", 5)
                    px(img, x, y, c)
                elif y == y_mid:
                    # Crisp front-top highlight ridge
                    c = col("white", 6) if x < split_x else col("white", 3)
                    px(img, x, y, c)
                else:
                    # Front face vs right shaded face
                    if x < split_x:
                        c = col("white", 5) if (x + y) % 3 != 0 else col("white", 4)
                    elif x == split_x:
                        c = col("white", 3)
                    else:
                        c = col("white", 2)
                    px(img, x, y, c)

    # 4. Three large white sugar blocks jutting boldly above the copper lip
    # Left sugar block (x=5..11, y=3..11)
    draw_sugar_cube(5, 3, 7, 3, 6)
    # Right sugar block (x=20..26, y=3..11)
    draw_sugar_cube(20, 3, 7, 3, 6)
    # Center tallest sugar block (x=12..19, y=1..12)
    draw_sugar_cube(12, 1, 8, 3, 9)

    # Crystalline white sugar blocks/granules visible down inside the square front notch
    for y in range(12, 18):
        for x in range(13, 19):
            if y == 12:
                c = col("white", 2) if x >= 17 else col("white", 3)
            elif x <= 15:
                c = col("white", 5) if (x + y) % 2 == 0 else col("white", 6)
            elif x == 16:
                c = col("white", 4)
            else:
                c = col("white", 2) if y >= 15 else col("white", 3)
            px(img, x, y, c)
    # Distinct lower block edge inside notch
    px(img, 14, 14, col("white", 6))
    px(img, 15, 14, col("white", 6))
    px(img, 16, 15, col("white", 3))
    px(img, 13, 16, col("white", 4))

    # 5. Faceted copper front body flaring outward from base (y=28) to rim (y=10..13)
    x_outer_l = {
        10: 2, 11: 3, 12: 3, 13: 4, 14: 4, 15: 5, 16: 5, 17: 5,
        18: 6, 19: 6, 20: 6, 21: 6, 22: 7, 23: 7, 24: 7, 25: 7,
        26: 8, 27: 9, 28: 10,
    }
    x_seam_l = {
        13: 9, 14: 9, 15: 9, 16: 10, 17: 10, 18: 10, 19: 10,
        20: 10, 21: 11, 22: 11, 23: 11, 24: 11, 25: 11, 26: 11, 27: 11, 28: 11,
    }
    y_bot = {
        7: 25, 8: 26, 9: 27, 10: 28,
        11: 28, 12: 28, 13: 28, 14: 28, 15: 28,
        16: 28, 17: 28, 18: 28, 19: 28, 20: 28,
        21: 28, 22: 27, 23: 26, 24: 25,
    }

    # Square scoop notch region cut cleanly out of the front center rim: x=13..18, y=12..17
    def in_notch(x, y):
        return 13 <= x <= 18 and 12 <= y <= 17

    for y in range(10, 29):
        xl = x_outer_l[y]
        xr = 31 - xl
        sl = x_seam_l.get(y, 9)
        sr = 31 - sl
        for x in range(xl, xr + 1):
            if y < y_front_rim.get(x, 10):
                continue
            if x in y_bot and y > y_bot[x]:
                continue
            if in_notch(x, y):
                continue

            is_bottom = (x in y_bot and y == y_bot[x]) or (x < 7 or x > 24) and (
                y + 1 > 28 or x < x_outer_l.get(y + 1, 99) or x > 31 - x_outer_l.get(y + 1, 99)
            )
            is_outer_side = (x == xl or x == xr)

            if is_outer_side or is_bottom:
                c = col("aka", 0)
            elif y == y_front_rim[x]:
                # Wide flared copper rim highlight
                if x < sl:
                    c = col("aka", 7)
                elif x <= sr:
                    c = col("aka", 6)
                else:
                    c = col("aka", 4)
            elif y == y_front_rim[x] + 1:
                # Underside bevel of flared lip
                if x < sl:
                    c = col("aka", 5)
                elif x <= sr:
                    c = col("aka", 3)
                else:
                    c = col("aka", 1)
            elif x < sl:
                # Left front copper facet (lit from top-left)
                c = col("aka", 6) if y < 20 else col("aka", 5)
            elif x == sl:
                # Specular facet ridge between left and center facets
                c = col("aka", 7) if y < 21 else col("aka", 6)
            elif x < sr:
                # Center front copper facet
                if y == 22:
                    c = col("aka", 5)  # dwarf copper reinforcement band
                elif y == 23:
                    c = col("aka", 2)
                elif y >= 26:
                    c = col("aka", 3)
                else:
                    c = col("aka", 4)
            elif x == sr:
                # Dark crease between center and right facets
                c = col("aka", 2)
            else:
                # Right front copper facet (shaded)
                if y == 21:
                    c = col("aka", 3)
                elif y == 22:
                    c = col("aka", 1)
                else:
                    c = col("aka", 2) if x < xr - 1 else col("aka", 1)
            px(img, x, y, c)

    # Dark inner rim border separating front copper lip from white sugar behind it
    for x in range(3, 29):
        if 13 <= x <= 18:
            continue
        px(img, x, y_front_rim[x] - 1, col("aka", 0))

    # Crisp 3D cut walls & lit sill of the square scoop notch (x=13..18, y=12..17)
    # Left cut edge
    vspan(img, 12, 12, 18, col("aka", 0))
    vspan(img, 11, 14, 18, col("aka", 5))
    # Right cut wall showing 1px top-left-lit copper plate thickness + dark outer crease
    vspan(img, 19, 13, 18, col("aka", 6))
    px(img, 19, 12, col("aka", 0))
    vspan(img, 20, 13, 18, col("aka", 0))
    # Bottom horizontal cut sill catching top-left light
    hspan(img, 18, 13, 19, col("aka", 6))
    px(img, 13, 18, col("aka", 7))
    hspan(img, 19, 12, 20, col("aka", 0))

    # Small copper rivets along lower band
    px(img, 8, 21, col("aka", 7))
    px(img, 13, 22, col("aka", 6))
    px(img, 18, 22, col("aka", 6))
    px(img, 23, 21, col("aka", 4))

    return img


def make_standing_mirror():
    """fa-dwarf-anvil-finial-standing-mirror: 32x48 px.
    A tall octagonal mirror pivots between two short copper arms on an anvil-shaped
    base, with the iron horn sticking distinctly out to one side.
    """
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Mirror & anvil body centered around x=11 so the forged iron horn juts
    # distinctly out to the right from x=20 all the way to x=30.

    # 1. Soft opaque contact shadow under anvil base (x=2..21, y=43..46)
    hspan(img, 43, 3, 20, col("asphalt", 1))
    hspan(img, 44, 2, 21, col("asphalt", 1))
    hspan(img, 45, 2, 21, col("asphalt", 1))
    hspan(img, 46, 4, 19, col("asphalt", 1))
    hspan(img, 44, 4, 19, col("asphalt", 0))
    hspan(img, 45, 4, 19, col("asphalt", 0))

    # 2. Anvil-shaped iron base (kuro ramp)
    # Splayed anvil feet (x=3..19, y=42..45) with center arch cutout (x=9..13, y=44..45)
    for y in range(42, 46):
        for x in range(3, 20):
            if y >= 44 and 9 <= x <= 13:
                continue  # arched gap under center of anvil base
            if x in (3, 19) or y == 45 or (y == 43 and 9 <= x <= 13) or (
                y == 44 and x in (8, 14)
            ):
                c = col("kuro", 0)
            elif y == 42:
                # 3/4 top step plane of splayed anvil feet
                if x <= 7:
                    c = col("kuro", 6)
                elif x <= 15:
                    c = col("kuro", 4)
                else:
                    c = col("kuro", 3)
            else:
                if x <= 7:
                    c = col("kuro", 4) if y == 43 else col("kuro", 3)
                elif x <= 15:
                    c = col("kuro", 2)
                else:
                    c = col("kuro", 2) if y == 43 else col("kuro", 1)
            px(img, x, y, c)

    # Pinched anvil waist (x=5..17, y=38..41)
    for y in range(38, 42):
        x0 = 5 if y in (38, 41) else 6
        x1 = 17 if y in (38, 41) else 16
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c = col("kuro", 0)
            elif y == 38:
                c = col("kuro", 1)  # overhang shadow under anvil table
            elif x <= 9:
                c = col("kuro", 4) if x <= 7 else col("kuro", 3)
            elif x <= 13:
                c = col("kuro", 2)
            else:
                c = col("kuro", 1)
            px(img, x, y, c)

    # Upper anvil block + broad 3/4 top table (x=4..19, y=31..37)
    for y in range(31, 38):
        for x in range(4, 20):
            if y in (31, 37) or x in (4, 19):
                c = col("kuro", 0)
            elif y <= 34:
                # Broad flat 3/4 top face of anvil
                if 8 <= x <= 14 and y in (32, 33):
                    c = col("kuro", 3)  # subtle shadow cast by hovering mirror
                elif x <= 8:
                    c = col("kuro", 6)
                elif x <= 15:
                    c = col("kuro", 5)
                else:
                    c = col("kuro", 4)
            elif y == 35:
                # Crisp front top bevel ridge of anvil face
                c = col("kuro", 6) if x <= 13 else col("kuro", 5)
            else:
                # Front vertical face of anvil block (y=36)
                c = col("kuro", 3) if x <= 11 else col("kuro", 2)
            px(img, x, y, c)

    # Squared left anvil heel with hardy hole (x=1..4, y=32..36)
    for y in range(32, 37):
        for x in range(1, 5):
            if y in (32, 36) or x == 1:
                px(img, x, y, col("kuro", 0))
            elif y in (33, 34):
                px(img, x, y, col("kuro", 6) if y == 33 else col("kuro", 5))
            else:
                px(img, x, y, col("kuro", 3))
    # Square hardy hole punched in top plane of left heel
    px(img, 2, 33, col("kuro", 0))
    px(img, 3, 33, col("kuro", 1))

    # Distinct conical iron horn sticking far out to the right (x=19..30, y=31..38)
    horn_spans = {
        19: (32, 37),
        20: (32, 38),
        21: (32, 38),
        22: (32, 38),
        23: (32, 37),
        24: (32, 37),
        25: (33, 37),
        26: (33, 36),
        27: (33, 36),
        28: (33, 36),
        29: (34, 36),
        30: (34, 35),
    }
    for x, (hy0, hy1) in horn_spans.items():
        for y in range(hy0, hy1 + 1):
            if x == 30:
                px(img, x, y, col("kuro", 0))
            elif y == hy0 or y == hy1:
                px(img, x, y, col("kuro", 0))
            elif y == hy0 + 1:
                # Rounded top surface of conical horn catching top-left light
                px(img, x, y, col("kuro", 6) if x <= 26 else col("kuro", 5))
            elif y == hy0 + 2 and hy1 - hy0 >= 4:
                px(img, x, y, col("kuro", 4))
            else:
                # Shaded underside curve of iron horn
                px(img, x, y, col("kuro", 2) if x <= 24 else col("kuro", 1))
    # Sharp metallic glint near tip of horn
    px(img, 29, 35, col("kuro", 4))
    px(img, 28, 34, col("kuro", 6))

    # 3. Tall octagonal mirror (x=3..20, y=2..29; front octagon x=3..19, y=5..29)
    # 3/4 receding top plane of heavy octagonal frame (ibushi ramp, y=2..8)
    top_depth_cols = {
        3: (6, 8),
        4: (5, 7),
        5: (4, 6),
        6: (3, 5),
        7: (2, 4),
        8: (2, 4),
        9: (2, 4),
        10: (2, 4),
        11: (2, 4),
        12: (2, 4),
        13: (2, 4),
        14: (2, 4),
        15: (2, 4),
        16: (3, 5),
        17: (4, 6),
        18: (5, 7),
        19: (6, 8),
    }
    for x, (ty0, ty1) in top_depth_cols.items():
        for y in range(ty0, ty1 + 1):
            if y == ty0 or x in (3, 19):
                c = col("ibushi", 0)
            elif x < 7:
                # Top-left diagonal top facet (brightest)
                c = col("ibushi", 7) if y > ty0 + 1 else col("ibushi", 6)
            elif x <= 15:
                # Top-center flat facet
                c = col("ibushi", 6) if x <= 12 else col("ibushi", 5)
            else:
                # Top-right diagonal top facet
                c = col("ibushi", 4)
            px(img, x, y, c)

    # Right-side 1px 3D frame thickness (x=20, y=7..25)
    vspan(img, 20, 7, 25, col("ibushi", 0))
    vspan(img, 19, 9, 24, col("ibushi", 2))

    # Front octagonal mirror bezel (x=3..19, y=5..29)
    front_oct = {
        5: (7, 15),
        6: (6, 16),
        7: (5, 17),
        8: (4, 18),
        25: (4, 18),
        26: (5, 17),
        27: (6, 16),
        28: (7, 15),
        29: (7, 15),
    }
    for y in range(9, 25):
        front_oct[y] = (3, 19)

    for y, (x0, x1) in sorted(front_oct.items()):
        for x in range(x0, x1 + 1):
            if y == 29 or x == x0 or (x == x1 and y not in range(9, 25)):
                c = col("ibushi", 0)
            elif x == 19 and y in range(9, 25):
                c = col("ibushi", 2)
            elif y == 5:
                # Specular ridge between top plane and front octagonal bezel
                c = col("ibushi", 7) if x <= 13 else col("ibushi", 6)
            elif x <= x0 + 1:
                c = col("ibushi", 6) if y < 18 else col("ibushi", 5)
            elif x >= x1 - 1:
                c = col("ibushi", 3)
            elif y >= 27:
                c = col("ibushi", 3)
            else:
                c = col("ibushi", 4)
            px(img, x, y, c)

    # Inner octagonal mirror opening & 3/4 recessed bottom sill (x=5..17, y=7..26)
    glass_oct = {
        7: (8, 14),
        8: (7, 15),
        9: (6, 16),
        24: (6, 16),
        25: (7, 15),
        26: (8, 14),
    }
    for y in range(10, 24):
        glass_oct[y] = (5, 17)

    for y, (x0, x1) in sorted(glass_oct.items()):
        for x in range(x0, x1 + 1):
            if y in (25, 26) or (y == 24 and x in (x0, x1)):
                # Visible 3/4 bottom inner frame ledge inside recessed bezel
                c = col("ibushi", 6) if x <= 11 else col("ibushi", 5)
            elif y == 7:
                # Top inner bezel overhang shadow on mirror glass
                c = col("glass", 0)
            elif y == 8 or x == x0:
                c = col("glass", 1)
            else:
                # Reflective octagonal glass surface with diagonal sky sheen
                diag = x + y
                if diag == 23:
                    c = col("white", 6)
                elif diag in (22, 24):
                    c = col("glass", 6)
                elif diag in (21, 25, 28):
                    c = col("glass", 5)
                elif diag == 29:
                    c = col("glass", 6)
                elif y < 15:
                    c = col("glass", 3) if x > 9 else col("glass", 2)
                else:
                    c = col("glass", 4)
            px(img, x, y, c)

    # Subtle dwarf corner rivets on octagonal mirror frame
    px(img, 7, 6, col("ibushi", 7))
    px(img, 15, 6, col("ibushi", 5))
    px(img, 7, 27, col("ibushi", 5))
    px(img, 15, 27, col("ibushi", 2))

    # 4. Two short copper arms pivoting the mirror on the anvil top (aka ramp)
    # Left short copper arm (x=1..5, y=18..33)
    # Base mount bolted onto left side of anvil top face
    rect_fill(img, 3, 31, 5, 33, col("aka", 0))
    px(img, 4, 31, col("aka", 6))
    px(img, 4, 32, col("aka", 5))
    # Lower elbow & short vertical post (x=1..3, y=18..31)
    rect_fill(img, 1, 18, 3, 31, col("aka", 0))
    px(img, 2, 31, col("aka", 4))
    px(img, 3, 31, col("aka", 5))
    vspan(img, 2, 20, 30, col("aka", 6))
    px(img, 2, 19, col("aka", 7))  # 3/4 top cap of left copper arm
    px(img, 3, 19, col("aka", 6))
    px(img, 4, 18, col("aka", 0))
    px(img, 4, 19, col("aka", 0))
    # Left copper pivot trunnion clamping into mirror side at y=20..22
    rect_fill(img, 2, 20, 5, 22, col("aka", 0))
    px(img, 2, 20, col("aka", 7))
    px(img, 3, 20, col("aka", 6))
    px(img, 4, 20, col("aka", 5))
    px(img, 2, 21, col("aka", 6))
    px(img, 3, 21, col("aka", 5))
    px(img, 4, 21, col("aka", 4))

    # Right short copper arm (x=17..22, y=18..33)
    # Base mount bolted onto right side of anvil top face (just inboard of iron horn)
    rect_fill(img, 17, 31, 19, 33, col("aka", 0))
    px(img, 18, 31, col("aka", 5))
    px(img, 18, 32, col("aka", 3))
    # Lower elbow & short vertical post (x=20..22, y=18..31)
    rect_fill(img, 20, 18, 22, 31, col("aka", 0))
    px(img, 19, 31, col("aka", 3))
    px(img, 20, 31, col("aka", 4))
    px(img, 21, 31, col("aka", 3))
    vspan(img, 21, 20, 30, col("aka", 4))
    px(img, 20, 19, col("aka", 6))  # 3/4 top cap of right copper arm
    px(img, 21, 19, col("aka", 5))
    # Right copper pivot trunnion clamping into mirror side at y=20..22
    rect_fill(img, 18, 20, 21, 22, col("aka", 0))
    px(img, 19, 20, col("aka", 5))
    px(img, 20, 20, col("aka", 6))
    px(img, 21, 20, col("aka", 4))
    px(img, 19, 21, col("aka", 4))
    px(img, 20, 21, col("aka", 3))
    px(img, 21, 21, col("aka", 2))

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-hex-stone-hotplate", (32, 32), make_hotplate()),
        ("fa-dwarf-faceted-copper-sugar-bin", (32, 32), make_sugar_bin()),
        ("fa-dwarf-anvil-finial-standing-mirror", (32, 48), make_standing_mirror()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()