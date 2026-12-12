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


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x0, x1), max(x0, x1) + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(min(y0, y1), max(y0, y1) + 1):
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_iron_bowl_barrows() -> Image.Image:
    """Three unmounted iron wheelbarrow bowls nested on the floor with one broad open top,
    pointed noses on the right, and three stepped blue-black rims across the front."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kawara = PAL["kawara"]
    tile = PAL["tile"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    def rim_bounds(x: int) -> tuple[int, int]:
        if x == 3:
            return (6, 11)
        if x == 4:
            return (4, 12)
        if x == 5:
            return (4, 13)
        if x == 6:
            return (3, 13)
        if 7 <= x <= 16:
            return (3, 14)
        if 17 <= x <= 18:
            return (3, 13)
        if 19 <= x <= 20:
            return (4, 13)
        if 21 <= x <= 22:
            return (4, 12)
        if 23 <= x <= 24:
            return (5, 11)
        if 25 <= x <= 26:
            return (6, 10)
        if x == 27:
            return (6, 9)
        if x == 28:
            return (7, 9)
        return (8, 8)

    # Soft opaque floor contact shadow under bottom bowl
    draw.rectangle([7, 29, 20, 29], fill=ink[0])
    px(img, 6, 29, asphalt[1])
    px(img, 21, 29, asphalt[1])
    px(img, 22, 29, asphalt[1])
    draw.rectangle([9, 30, 18, 30], fill=asphalt[0])
    px(img, 8, 30, asphalt[1])
    px(img, 19, 30, asphalt[1])
    px(img, 21, 28, ink[0])
    px(img, 22, 28, asphalt[1])
    px(img, 23, 27, asphalt[1])

    # Helper to draw one bowl layer from bottom (dy=10) to middle (dy=5) to top (dy=0)
    for layer_idx, dy in enumerate((10, 5, 0)):
        is_bottom = (dy == 10)
        is_top = (dy == 0)

        # 1. Outer sloped forged-iron tub wall below this bowl's front rim
        for x in range(4, 29):
            yb, yf = rim_bounds(x)
            y_rim_bot = yf + dy
            if is_bottom:
                if x == 4:
                    y_wall_bot = 23
                elif x == 5:
                    y_wall_bot = 25
                elif x == 6:
                    y_wall_bot = 27
                elif 7 <= x <= 19:
                    y_wall_bot = 28
                else:
                    y_wall_bot = 28 - (x - 19)
            else:
                # Upper bowls tuck into the bowl 5px below, with sloped nose underside
                y_tuck = yf + dy + 4
                if x >= 20:
                    y_slope = (18 + dy) - (x - 19)
                    y_wall_bot = min(y_tuck, y_slope)
                else:
                    y_wall_bot = y_tuck

            for y in range(y_rim_bot + 1, y_wall_bot + 1):
                if is_bottom and (y == y_wall_bot or x == 4 or (x >= 20 and y == y_wall_bot)):
                    col = kuro[0]
                elif y == y_rim_bot + 1:
                    # Cast shadow directly beneath overhanging rolled rim
                    col = kuro[0] if x >= 17 else kuro[1]
                else:
                    if x <= 10:
                        col = kuro[3]
                    elif x <= 16:
                        col = kuro[2]
                    elif x <= 21:
                        col = kuro[1]
                    else:
                        col = kuro[0]
                px(img, x, y, col)

        # Bottom bowl subtle specular rib/rivet sheen on iron tub front
        if is_bottom:
            hline(img, 7, 12, 26, kuro[4])
            hline(img, 13, 17, 26, kuro[3])
            px(img, 9, 27, kuro[3])
            px(img, 15, 27, kuro[2])

        # 2. Hollow interior pocket (full broad open top on Bowl 3, visible nose hollow on Bowls 1 & 2)
        for x in range(4, 29):
            yb, yf = rim_bounds(x)
            yt = yb + dy
            yfr = yf + dy
            if not is_top and x < 22:
                continue
            for y in range(yt + 1, yfr - 1):
                if not is_top:
                    # Deep shadowed nose pocket peeking out under the upper bowl's sloped nose
                    col = kuro[0] if y <= yt + 2 else kuro[1]
                    px(img, x, y, col)
                else:
                    # Broad open top interior of uppermost wheelbarrow bowl (lit from top-left)
                    if y <= yt + 1 or x <= 5:
                        # Overhanging top-left rim casts deep shadow inside upper/left walls
                        col = kuro[1]
                    elif y == yt + 2 or x == 6:
                        col = kuro[2]
                    elif x >= 20:
                        # Inner sloped nose scoop faces up-left directly toward the light
                        if x >= 24:
                            col = kawara[4] if y >= yt + 2 else kuro[4]
                        else:
                            col = kuro[5] if y >= yt + 3 else kuro[4]
                    else:
                        # Broad flat stamped floor of top pan
                        col = kuro[4] if (x + y) % 7 != 0 else steel[3]
                        if y >= yfr - 2:
                            col = kuro[3]
                    px(img, x, y, col)

        # Stamped reinforcement ribs on the floor of the open top bowl
        if is_top:
            vline(img, 10, 6, 11, kuro[2])
            vline(img, 11, 6, 11, kuro[5])
            vline(img, 15, 6, 11, kuro[2])
            vline(img, 16, 6, 11, kuro[5])
            hline(img, 8, 18, 11, kuro[3])

        # 3. Rolled blue-black rim (full loop on top bowl; rear wrap, stepped front rim & pointed nose on lower bowls)
        for x in range(3, 30):
            yb, yf = rim_bounds(x)
            yt = yb + dy
            yfr = yf + dy

            if x == 3:
                # Rounded rear-left rolled rim edge
                px(img, 3, yt, kawara[0])
                for y in range(yt + 1, yfr):
                    px(img, 3, y, kawara[0])
                    px(img, 4, y, tile[4] if y < (yt + yfr) // 2 else kawara[3])
                px(img, 3, yfr, kawara[0])
                continue

            if x == 29:
                # Sharp pointed nose tip
                px(img, 29, yt - 1, kawara[0])
                px(img, 29, yt, kawara[0])
                px(img, 28, yt, tile[4] if is_top else kawara[4])
                continue

            # Back (upper) rolled rim on top bowl + exposed nose tip edges on lower bowls
            if is_top or x >= 25:
                px(img, x, yt, kawara[0])
                if yt + 1 < yfr:
                    if x <= 14:
                        back_hi = tile[5] if x <= 10 else tile[4]
                    elif x <= 22:
                        back_hi = kawara[4]
                    else:
                        back_hi = kawara[3]
                    px(img, x, yt + 1, back_hi)

            # Stepped blue-black rolled rim sweeping across the front
            px(img, x, yfr, kawara[0])
            if yfr - 1 > yt:
                if x <= 6:
                    front_hi = tile[4]
                elif x <= 11:
                    front_hi = tile[6] if (is_top and 7 <= x <= 9) else tile[5]
                elif x <= 17:
                    front_hi = tile[4]
                elif x <= 22:
                    front_hi = kawara[4]
                elif x <= 26:
                    front_hi = kawara[3]
                else:
                    front_hi = kawara[2]
                px(img, x, yfr - 1, front_hi)

            # Upper inner crease of the front rolled lip on the open top bowl
            if is_top and 5 <= x <= 23 and yfr - 2 > yt + 1:
                px(img, x, yfr - 2, kawara[2] if x <= 16 else kawara[1])

    return img


def draw_giant_brass_tap() -> Image.Image:
    """A barrel-sized brass tap resting on its flat mounting flange, with a broad T-handle
    across the top and a downturned spout projecting to the right."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ylw = PAL["yellow"]
    org = PAL["orange"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Floor contact shadow under flat mounting flange and overhanging right spout
    draw.rectangle([5, 28, 19, 29], fill=ink[0])
    px(img, 4, 28, asphalt[1])
    px(img, 20, 28, asphalt[1])
    px(img, 4, 29, asphalt[1])
    px(img, 20, 29, asphalt[1])
    draw.rectangle([7, 30, 17, 30], fill=asphalt[0])
    # Drop shadow on floor beneath the downturned right spout
    hline(img, 23, 27, 29, ink[0])
    px(img, 22, 29, asphalt[1])
    px(img, 28, 29, asphalt[1])
    hline(img, 24, 26, 30, asphalt[1])

    # 2. Flat circular/octagonal mounting flange resting on the floor (x=3..21, y=21..28)
    flange_spans = {
        21: (7, 17),
        22: (5, 19),
        23: (4, 20),
        24: (3, 21),
        25: (3, 21),
        26: (4, 20),
        27: (4, 20),
        28: (5, 19),
    }
    for y, (x0, x1) in flange_spans.items():
        for x in range(x0, x1 + 1):
            if y == 21 or y == 28 or x == x0 or x == x1:
                px(img, x, y, ylw[0])
            elif y == 27:
                # Thick vertical front edge of mounting flange
                if x <= 7:
                    px(img, x, y, ylw[3])
                elif x <= 10:
                    px(img, x, y, ylw[4])
                elif x <= 14:
                    px(img, x, y, ylw[2])
                else:
                    px(img, x, y, ylw[1])
            elif y == 26 and (x == x0 + 1 or x == x1 - 1):
                px(img, x, y, ylw[0] if x > 12 else ylw[2])
            else:
                # Flat top plane of mounting flange in 3/4 top-down view
                if x <= 9 and y <= 24:
                    col = ylw[5] if (y == 22 or x <= 6) else ylw[4]
                elif x <= 13:
                    col = ylw[4] if y <= 25 else ylw[5]
                elif x <= 16:
                    col = ylw[3] if y >= 25 else ylw[2]
                else:
                    col = ylw[1] if y <= 24 else ylw[2]
                px(img, x, y, col)

    # Bottom bevel outline separating top face of flange from its thick vertical edge
    hline(img, 6, 11, 26, ylw[4])
    hline(img, 12, 16, 26, ylw[2])
    hline(img, 17, 18, 26, ylw[1])

    # Four bolt holes punched into the flat mounting flange
    px(img, 6, 23, kuro[0])
    px(img, 18, 23, kuro[0])
    px(img, 5, 25, kuro[0])
    px(img, 6, 25, kuro[1])
    px(img, 7, 25, ylw[5])
    px(img, 18, 25, kuro[0])
    px(img, 19, 25, kuro[1])

    # 3. Barrel-sized central cast-brass valve body (x=6..18, y=10..24)
    # Base mounting collar joining body to flange (y=22..24)
    hline(img, 8, 16, 24, ylw[0])
    px(img, 7, 23, ylw[0])
    px(img, 17, 23, ylw[0])
    for x in range(8, 17):
        col = ylw[4] if x <= 10 else (ylw[3] if x <= 13 else ylw[1])
        px(img, x, 23, col)
        px(img, x, 22, col)

    # Stout bulbous barrel valve chamber (y=13..21)
    for y in range(13, 22):
        x0, x1 = (6, 18) if 15 <= y <= 19 else (7, 17)
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, ylw[0])
            elif y in (14, 20):
                # Cast horizontal reinforcement rings around the valve drum
                if x <= 8:
                    px(img, x, y, ylw[4])
                elif x <= 10:
                    px(img, x, y, ylw[5])
                elif x <= 13:
                    px(img, x, y, ylw[3])
                elif x <= 15:
                    px(img, x, y, ylw[2])
                else:
                    px(img, x, y, ylw[1])
            else:
                if x == x0 + 1:
                    col = ylw[3]
                elif x <= 9:
                    col = ylw[5] if (x == 8 and 15 <= y <= 18) else ylw[4]
                elif x <= 12:
                    col = ylw[3]
                elif x <= 14:
                    col = ylw[2]
                elif x == 15:
                    col = ylw[1]
                else:
                    col = org[1]
                px(img, x, y, col)

    # Hexagonal packing nut / valve bonnet on top of chamber (x=8..16, y=10..13)
    hline(img, 9, 15, 13, ylw[0])
    px(img, 8, 10, ylw[0])
    px(img, 16, 10, ylw[0])
    # Bonnet top plane (y=10)
    hline(img, 9, 12, 10, ylw[4])
    hline(img, 13, 15, 10, ylw[3])
    hline(img, 9, 15, 9, ylw[0])
    # Bonnet hexagonal front facets (y=11..12)
    for y in (11, 12):
        px(img, 8, y, ylw[0])
        px(img, 9, y, ylw[4])
        px(img, 10, y, ylw[5] if y == 11 else ylw[4])
        px(img, 11, y, ylw[2])  # facet ridge seam
        px(img, 12, y, ylw[3])
        px(img, 13, y, ylw[3])
        px(img, 14, y, ylw[1])  # facet ridge seam
        px(img, 15, y, org[1])
        px(img, 16, y, ylw[0])

    # 4. Downturned brass spout projecting to the right (x=17..29, y=13..25)
    # Raised spout boss ring on right side of valve drum (x=17..18, y=13..20)
    px(img, 17, 13, ylw[0])
    px(img, 18, 13, ylw[0])
    px(img, 17, 20, ylw[0])
    px(img, 18, 20, ylw[0])
    for y in range(14, 20):
        c_ring = ylw[5] if y == 14 else (ylw[4] if y == 15 else (ylw[3] if y <= 17 else ylw[1]))
        px(img, 17, y, ylw[1] if y >= 16 else ylw[2])
        px(img, 18, y, c_ring)

    # Curved 90-degree downturned pipe (x=19..28)
    spout_cols = {
        19: (13, 19),
        20: (13, 19),
        21: (13, 20),
        22: (13, 22),
        23: (13, 22),
        24: (13, 22),
        25: (14, 22),
        26: (14, 22),
        27: (15, 22),
        28: (16, 22),
    }
    for x, (yt, yb) in spout_cols.items():
        for y in range(yt, yb + 1):
            is_top_out = (y == yt) or (x == 25 and y == 14) or (x == 27 and y == 15) or (x == 28 and y >= 16)
            is_bot_out = (x <= 21 and y == yb) or (x == 22 and y >= 20)
            if is_top_out or is_bot_out:
                px(img, x, y, ylw[0])
            else:
                # Top-left lit curved pipe volume
                if y == yt + 1 and x <= 25:
                    col = ylw[5] if x <= 23 else ylw[4]
                elif y == yt + 2 and x <= 26:
                    col = ylw[4] if x <= 24 else ylw[3]
                elif x >= 23 and y >= 18:
                    # Vertical downward pipe section
                    if x == 23:
                        col = ylw[4]
                    elif x == 24:
                        col = ylw[3]
                    elif x in (25, 26):
                        col = ylw[2]
                    else:
                        col = ylw[1]
                else:
                    # Horizontal pipe lower curve
                    col = ylw[3] if y <= 16 else (ylw[2] if y == 17 else ylw[1])
                px(img, x, y, col)

    # Flared nozzle cuff at the bottom of the downturned spout (x=21..29, y=22..25)
    hline(img, 21, 29, 22, ylw[0])
    hline(img, 22, 24, 22, ylw[4])
    hline(img, 25, 27, 22, ylw[2])
    px(img, 28, 22, ylw[1])
    for y in (23, 24):
        px(img, 21, y, ylw[0])
        px(img, 22, y, ylw[4])
        px(img, 23, y, ylw[5] if y == 23 else ylw[4])
        px(img, 24, y, ylw[3])
        px(img, 25, y, ylw[3])
        px(img, 26, y, ylw[2])
        px(img, 27, y, ylw[1])
        px(img, 28, y, org[1])
        px(img, 29, y, ylw[0])
    hline(img, 22, 28, 25, ylw[0])

    # 5. Vertical valve stem & broad T-handle across the top (x=2..22, y=2..9)
    # Valve stem (x=10..14, y=8..9) with clear air gap under both T-handle arms
    for y in (8, 9):
        px(img, 10, y, ylw[0])
        px(img, 11, y, ylw[4])
        px(img, 12, y, ylw[3])
        px(img, 13, y, ylw[1])
        px(img, 14, y, ylw[0])

    # T-handle horizontal crossbar (x=5..19, y=3..7) showing 2px top plane (y=4..5) + 1px front (y=6)
    hline(img, 5, 19, 3, ylw[0])
    hline(img, 5, 13, 4, ylw[5])
    hline(img, 14, 19, 4, ylw[4])
    hline(img, 5, 14, 5, ylw[4])
    hline(img, 15, 19, 5, ylw[3])
    hline(img, 5, 10, 6, ylw[3])
    hline(img, 11, 16, 6, ylw[2])
    hline(img, 17, 19, 6, ylw[1])
    hline(img, 5, 19, 7, ylw[0])

    # Central T-handle boss/hub swelling at x=9..15, y=2..8
    hline(img, 10, 14, 2, ylw[0])
    px(img, 9, 3, ylw[0])
    px(img, 15, 3, ylw[0])
    hline(img, 10, 14, 3, ylw[5])
    hline(img, 10, 14, 4, ylw[4])
    # Steel valve stem retaining nut/pin on top center of T-handle
    px(img, 12, 3, steel[5])
    px(img, 12, 4, kuro[1])
    hline(img, 10, 12, 7, ylw[2])
    hline(img, 13, 14, 7, ylw[1])
    hline(img, 10, 14, 8, ylw[0])
    px(img, 9, 7, ylw[0])
    px(img, 15, 7, ylw[0])

    # Flared bulbous finial knob on left end (x=2..5, y=3..8)
    hline(img, 3, 4, 2, ylw[0])
    vline(img, 2, 3, 7, ylw[0])
    hline(img, 3, 4, 8, ylw[0])
    px(img, 5, 8, ylw[0])
    px(img, 3, 3, ylw[5])
    px(img, 4, 3, ylw[5])
    px(img, 3, 4, ylw[5])
    px(img, 4, 4, ylw[4])
    px(img, 3, 5, ylw[4])
    px(img, 4, 5, ylw[3])
    px(img, 3, 6, ylw[3])
    px(img, 4, 6, ylw[2])
    px(img, 3, 7, ylw[2])
    px(img, 4, 7, ylw[1])

    # Flared bulbous finial knob on right end (x=19..22, y=3..8)
    hline(img, 20, 21, 2, ylw[0])
    vline(img, 22, 3, 7, ylw[0])
    hline(img, 20, 21, 8, ylw[0])
    px(img, 19, 8, ylw[0])
    px(img, 20, 3, ylw[5])
    px(img, 21, 3, ylw[4])
    px(img, 20, 4, ylw[4])
    px(img, 21, 4, ylw[3])
    px(img, 20, 5, ylw[3])
    px(img, 21, 5, ylw[2])
    px(img, 20, 6, ylw[2])
    px(img, 21, 6, ylw[1])
    px(img, 20, 7, ylw[1])
    px(img, 21, 7, org[1])

    return img


def draw_split_anvil() -> Image.Image:
    """A squat iron anvil standing on four flared feet, its bright flat top ending in a
    jagged break above the detached horn lying against its front foot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = PAL["steel"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows under all four flared feet, base arch, and fallen horn
    hline(img, 3, 6, 22, asphalt[1])
    hline(img, 19, 23, 21, asphalt[1])
    hline(img, 10, 13, 26, asphalt[0])
    hline(img, 10, 13, 27, ink[0])
    draw.rectangle([3, 28, 9, 28], fill=ink[0])
    px(img, 2, 28, asphalt[1])
    px(img, 10, 28, asphalt[1])
    draw.rectangle([14, 28, 29, 29], fill=ink[0])
    px(img, 30, 28, asphalt[1])
    hline(img, 18, 27, 30, asphalt[0])
    px(img, 17, 30, asphalt[1])
    px(img, 28, 30, asphalt[1])

    # 2. Back-left flared foot (x=2..6, y=17..21)
    hline(img, 4, 6, 17, kuro[0])
    px(img, 3, 18, kuro[0])
    px(img, 4, 18, kuro[5])
    px(img, 5, 18, kuro[4])
    px(img, 6, 18, kuro[3])
    px(img, 2, 19, kuro[0])
    px(img, 3, 19, kuro[5])
    px(img, 4, 19, kuro[4])
    px(img, 5, 19, kuro[3])
    px(img, 2, 20, kuro[0])
    hline(img, 3, 5, 20, kuro[2])
    hline(img, 2, 5, 21, kuro[0])

    # 3. Back-right flared foot (x=18..23, y=17..21), unobstructed since horn snapped off
    hline(img, 18, 21, 17, kuro[0])
    px(img, 18, 18, kuro[3])
    px(img, 19, 18, kuro[4])
    px(img, 20, 18, kuro[3])
    px(img, 21, 18, kuro[2])
    px(img, 22, 18, kuro[0])
    px(img, 18, 19, kuro[3])
    px(img, 19, 19, kuro[3])
    px(img, 20, 19, kuro[2])
    px(img, 21, 19, kuro[1])
    px(img, 22, 19, kuro[1])
    px(img, 23, 19, kuro[0])
    hline(img, 19, 22, 20, kuro[1])
    px(img, 23, 20, kuro[0])
    hline(img, 19, 23, 21, kuro[0])

    # 4. Squat central forged-iron anvil waist & arched base with two front flared feet
    # Squat waist (x=5..19, y=14..20)
    for y in range(14, 21):
        x0 = 4 if y == 14 else (5 if y == 15 else 6)
        x1 = 19 if y <= 16 else 18
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, kuro[0])
            elif y == 14:
                # Deep undercut shadow under top steel overhang
                px(img, x, y, kuro[0])
            elif y == 15:
                px(img, x, y, kuro[1] if x >= 13 else kuro[2])
            else:
                if x <= 8:
                    col = kuro[4]
                elif x <= 11:
                    col = kuro[3]
                elif x <= 15:
                    col = kuro[2]
                else:
                    col = kuro[1]
                px(img, x, y, col)

    # Arched bridge between front-left and front-right flared feet (y=21..23)
    for y, (x0, x1) in ((21, (5, 19)), (22, (4, 20)), (23, (3, 21))):
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1:
                px(img, x, y, kuro[0])
            elif y == 23 and 10 <= x <= 13:
                # Arch cutout ceiling between the two front feet
                px(img, x, y, kuro[0])
            else:
                if x <= 8:
                    col = kuro[5] if (x <= 6 and y >= 22) else kuro[4]
                elif x <= 13:
                    col = kuro[2]
                elif x <= 17:
                    col = kuro[4] if (15 <= x <= 16 and y == 22) else kuro[3]
                else:
                    col = kuro[1]
                px(img, x, y, col)

    # Front-left flared foot (x=2..9, y=24..27)
    for y in range(24, 27):
        px(img, 2, y, kuro[0])
        px(img, 9, y, kuro[0])
        for x in range(3, 9):
            if y == 24:
                col = kuro[5] if x <= 5 else (kuro[4] if x <= 7 else kuro[3])
            else:
                col = kuro[4] if x <= 4 else (kuro[3] if x <= 6 else kuro[2])
            px(img, x, y, col)
    hline(img, 3, 9, 27, kuro[0])

    # Front-right flared foot (x=14..21, y=24..27)
    for y in range(24, 27):
        px(img, 14, y, kuro[0])
        px(img, 21, y, kuro[0])
        for x in range(15, 21):
            if y == 24:
                col = kuro[4] if x <= 16 else (kuro[3] if x <= 18 else kuro[2])
            else:
                col = kuro[3] if x == 15 else (kuro[2] if x <= 17 else kuro[1])
            px(img, x, y, col)
    hline(img, 14, 20, 27, kuro[0])

    # 5. Rough fractured iron cross-section below/right of the jagged top break (x=18..22, y=6..16)
    fracture_right = {
        6: 21,
        7: 22,
        8: 22,
        9: 22,
        10: 22,
        11: 21,
        12: 21,
        13: 21,
        14: 20,
        15: 20,
        16: 19,
    }
    for y, xr in fracture_right.items():
        px(img, xr, y, kuro[0])
        for x in range(18, xr):
            grain = (x * 3 + y * 5) % 4
            if grain == 0:
                col = steel[3]
            elif grain == 1:
                col = steel[2]
            elif grain == 2:
                col = kuro[3]
            else:
                col = kuro[1]
            px(img, x, y, col)

    # 6. Bright flat steel top of anvil ending on the right in a sharp jagged break (x=3..21, y=5..13)
    jagged_top_end = {
        6: 20,
        7: 18,
        8: 21,
        9: 18,
        10: 21,
        11: 18,
        12: 20,
    }
    hline(img, 4, 20, 5, steel[0])
    vline(img, 3, 6, 13, steel[0])

    for y in range(6, 13):
        x_end = jagged_top_end[y]
        for x in range(4, x_end + 1):
            if y == 6 or x == 4:
                col = steel[6]
            elif y == 12:
                # Crisp bright front bevel of the flat steel face
                col = steel[6] if x <= 11 else steel[5]
            elif x >= x_end - 1:
                col = steel[4] if (y % 2 == 0) else steel[6]
            elif x <= 12 and y <= 8:
                col = steel[6] if (x + y) % 3 != 0 else steel[5]
            else:
                col = steel[5]
            px(img, x, y, col)
        # High-contrast dark fracture shadow pixel right at each jagged tooth tip
        px(img, x_end + 1, y, kuro[0] if y in (6, 8, 10, 12) else steel[1])

    # Hardened vertical steel face plate overhang (y=13, x=4..19)
    for x in range(4, 20):
        col = steel[4] if x <= 8 else (steel[3] if x <= 14 else steel[2])
        px(img, x, 13, col)
    px(img, 20, 13, kuro[0])

    # Square hardy hole punched near the left heel of the bright flat top
    px(img, 6, 8, kuro[0])
    px(img, 7, 8, kuro[0])
    px(img, 6, 9, kuro[0])
    px(img, 7, 9, steel[1])
    px(img, 8, 8, steel[6])
    px(img, 8, 9, steel[6])
    px(img, 6, 10, steel[6])
    px(img, 7, 10, steel[6])

    # 7. Detached conical horn lying on the floor right against the front-right foot (x=17..30, y=22..28)
    # Jagged fractured left butt leaning against the front-right foot (x=17..19)
    px(img, 17, 24, kuro[0])
    px(img, 17, 26, kuro[0])
    px(img, 18, 23, kuro[0])
    px(img, 18, 24, steel[4])
    px(img, 18, 25, kuro[1])
    px(img, 18, 26, steel[3])
    px(img, 18, 27, kuro[0])

    horn_cols = {
        19: (22, 28),
        20: (22, 28),
        21: (22, 28),
        22: (23, 28),
        23: (23, 28),
        24: (23, 28),
        25: (23, 27),
        26: (24, 28),
        27: (24, 28),
        28: (25, 28),
        29: (25, 27),
        30: (26, 26),
    }
    for x, (yt, yb) in horn_cols.items():
        if x == 30:
            px(img, 30, 26, steel[0])
            continue
        for y in range(yt, yb + 1):
            if y == yt:
                px(img, x, y, steel[0])
            elif y == yb:
                px(img, x, y, kuro[0])
            elif x == 19 and y in (24, 26):
                # Craggy fracture grain at broken end of horn
                px(img, x, y, steel[3] if y == 24 else kuro[2])
            elif y == yt + 1:
                # Bright steel upper table/ridge matching the flat top of the anvil above
                px(img, x, y, steel[6] if x <= 24 else steel[5])
            elif y == yt + 2:
                px(img, x, y, steel[5] if x <= 22 else (steel[4] if x <= 26 else kuro[2]))
            elif y == yb - 1:
                px(img, x, y, kuro[1])
            else:
                px(img, x, y, steel[3] if x <= 21 else kuro[2])

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-iron-bowl-barrows": draw_iron_bowl_barrows(),
        "fa-giant-brass-tap": draw_giant_brass_tap(),
        "fa-split-anvil": draw_split_anvil(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()