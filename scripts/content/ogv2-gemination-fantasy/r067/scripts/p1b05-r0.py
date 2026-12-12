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
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def validate_sprite(img: Image.Image, sprite_id: str, size: tuple[int, int] = (32, 32)) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != size:
        raise ValueError(f"{sprite_id}: expected size {size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_inkwell_footstool() -> Image.Image:
    """
    fa-inkwell-footstool (32x32):
    A squat blue-black footstool with the broad shoulders of a square ink bottle,
    a round cork-colored cushion on top, and four short feet below.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    navy = PAL["navy"]
    tile = PAL["tile"]
    cedar = PAL["cedar"]
    asphalt = PAL["asphalt"]

    # 1. Opaque soft contact shadow beneath stool & feet
    draw.rectangle([5, 26, 26, 28], fill=asphalt[0])
    draw.rectangle([7, 29, 24, 29], fill=asphalt[0])
    draw.rectangle([4, 27, 27, 27], fill=asphalt[0])
    draw.rectangle([7, 26, 24, 28], fill=kuro[0])

    # 2. Back/side peeking corner feet (two of the four short feet)
    # Back-left foot
    for y in range(21, 26):
        put_px(img, 3, y, kuro[0])
    put_px(img, 4, 21, kuro[0])
    put_px(img, 4, 22, tile[2])
    put_px(img, 4, 23, tile[2])
    put_px(img, 4, 24, tile[1])
    put_px(img, 4, 25, kuro[0])

    # Back-right foot
    for y in range(21, 26):
        put_px(img, 28, y, kuro[0])
    put_px(img, 27, 21, kuro[0])
    put_px(img, 27, 22, tile[0])
    put_px(img, 27, 23, navy[0])
    put_px(img, 27, 24, navy[0])
    put_px(img, 27, 25, kuro[0])

    # 3. Squat square ink-bottle body and broad 3/4 top shoulders
    def bounds_for_y(y: int) -> tuple[int, int]:
        if y == 7:
            return (8, 23)
        if y == 8:
            return (6, 25)
        if y == 9:
            return (5, 26)
        if 10 <= y <= 23:
            return (4, 27)
        if y == 24:
            return (5, 26)
        return (6, 25)

    for y in range(7, 26):
        xl, xr = bounds_for_y(y)
        for x in range(xl, xr + 1):
            if y in (7, 25) or x in (xl, xr):
                put_px(img, x, y, kuro[0])
                continue

            if y <= 14:
                # 3/4 broad square inkwell top shoulders
                if x <= 14 and y <= 12:
                    col = tile[3]
                    if 7 <= x <= 12 and 9 <= y <= 11:
                        col = tile[4]
                elif x <= 20:
                    col = tile[2]
                elif x <= 24:
                    col = tile[1]
                else:
                    col = tile[0]
                put_px(img, x, y, col)
            elif y == 15:
                # Crisp horizontal glass shoulder ridge
                if x <= 6:
                    col = tile[3]
                elif x <= 11:
                    col = tile[5]
                elif x <= 16:
                    col = tile[4]
                elif x <= 21:
                    col = tile[3]
                elif x <= 24:
                    col = tile[1]
                else:
                    col = tile[0]
                put_px(img, x, y, col)
            else:
                # Squat front body with beveled vertical bottle corners
                if x == 5:
                    col = tile[3]
                elif x == 6:
                    col = tile[2]
                elif x == 25:
                    col = tile[0]
                elif x == 26:
                    col = navy[0]
                elif y == 24:
                    col = tile[1] if x <= 13 else (tile[0] if x <= 20 else navy[0])
                else:
                    if x <= 14 and y <= 17:
                        col = tile[2]
                    elif x <= 21:
                        col = tile[1]
                    else:
                        col = tile[0]
                put_px(img, x, y, col)

    # Diagonal corner facet bevels on the square bottle shoulders
    for bx, by, c in [
        (6, 9, tile[4]),
        (7, 8, tile[4]),
        (5, 14, tile[4]),
        (6, 13, tile[4]),
        (7, 12, tile[4]),
        (6, 14, tile[5]),
        (7, 13, tile[5]),
        (26, 14, tile[1]),
        (25, 13, tile[1]),
        (24, 12, tile[1]),
    ]:
        put_px(img, bx, by, c)

    # Recessed square inkwell panel on the front glass face (x=8..23, y=18..23)
    for x in range(9, 23):
        put_px(img, x, 18, navy[0])
        if x <= 15:
            put_px(img, x, 23, tile[3])
        elif x <= 19:
            put_px(img, x, 23, tile[2])
        else:
            put_px(img, x, 23, tile[1])
    for y in range(18, 23):
        put_px(img, 8, y, tile[0])
        put_px(img, 23, y, tile[2] if y < 22 else tile[1])

    for y in range(19, 23):
        for x in range(9, 23):
            s = x + y
            if s <= 31:
                col = tile[1]
            elif s <= 36:
                col = tile[0]
            else:
                col = navy[0]
            put_px(img, x, y, col)

    # Specular glass reflection streaks across the dark ink reservoir panel
    for gx, gy, gc in [
        (10, 19, tile[5]),
        (11, 19, tile[4]),
        (9, 20, tile[4]),
        (10, 20, tile[4]),
        (9, 21, tile[3]),
        (13, 19, tile[2]),
        (12, 20, tile[2]),
        (11, 21, tile[2]),
        (10, 22, tile[2]),
    ]:
        put_px(img, gx, gy, gc)

    # 4. Front two short feet below the corners
    # Front-left foot (x=5..9, y=25..28)
    for y in range(25, 28):
        put_px(img, 5, y, kuro[0])
        put_px(img, 6, y, tile[3])
        put_px(img, 7, y, tile[2])
        put_px(img, 8, y, tile[1])
        put_px(img, 9, y, kuro[0])
    put_px(img, 6, 25, tile[4])
    for x in range(6, 9):
        put_px(img, x, 28, kuro[0])

    # Front-right foot (x=22..26, y=25..28)
    for y in range(25, 28):
        put_px(img, 22, y, kuro[0])
        put_px(img, 23, y, tile[2])
        put_px(img, 24, y, tile[1])
        put_px(img, 25, y, navy[0])
        put_px(img, 26, y, kuro[0])
    for x in range(23, 26):
        put_px(img, x, 28, kuro[0])

    # 5. Raised round inkwell glass neck collar around the cushion base
    collar_mask = set()
    for y in range(5, 14):
        for x in range(6, 26):
            if ((x - 15.5) / 9.2) ** 2 + ((y - 9.3) / 4.1) ** 2 <= 1.0:
                collar_mask.add((x, y))

    for x, y in collar_mask:
        is_edge = any((x + dx, y + dy) not in collar_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, kuro[0] if (y >= 11 or x >= 20) else tile[0])
        else:
            if x <= 14 and y >= 11:
                col = tile[5] if x in (10, 11) and y == 12 else tile[4]
            elif x <= 9:
                col = tile[3]
            elif x <= 19:
                col = tile[2]
            else:
                col = tile[1] if y <= 10 else tile[0]
            put_px(img, x, y, col)

    # 6. Round cork-colored cushion sitting inside the inkwell neck
    top_ellipse = set()
    cork_mask = set()
    for y in range(3, 12):
        for x in range(8, 24):
            if ((x - 15.5) / 7.6) ** 2 + ((y - 6.6) / 3.5) ** 2 <= 1.0:
                top_ellipse.add((x, y))
                cork_mask.add((x, y))
            if ((x - 15.5) / 7.6) ** 2 + ((y - 8.0) / 3.4) ** 2 <= 1.0:
                cork_mask.add((x, y))

    cork_edge = set()
    for x, y in cork_mask:
        if any((x + dx, y + dy) not in cork_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))):
            cork_edge.add((x, y))
            put_px(img, x, y, cedar[0])
        else:
            if (x, y) in top_ellipse and (x, y + 1) in top_ellipse:
                dist = math.hypot(x - 12.0, (y - 5.2) * 1.65)
                if dist < 2.2:
                    col = cedar[6]
                elif dist < 4.7:
                    col = cedar[5]
                elif dist < 7.6:
                    col = cedar[4]
                elif dist < 10.3:
                    col = cedar[3]
                else:
                    col = cedar[2]
            else:
                # Plump rounded front edge of cork cushion
                if x <= 12:
                    col = cedar[4]
                elif x <= 17:
                    col = cedar[3]
                elif x <= 20:
                    col = cedar[2]
                else:
                    col = cedar[1]
            put_px(img, x, y, col)

    # Natural cork pores/flecks
    for px, py, shade in [
        (13, 5, 4),
        (10, 6, 3),
        (15, 6, 3),
        (12, 8, 2),
        (17, 5, 2),
        (16, 8, 2),
        (19, 7, 1),
        (20, 8, 1),
        (14, 9, 1),
    ]:
        if (px, py) in cork_mask and (px, py) not in cork_edge:
            put_px(img, px, py, cedar[shade])

    return img


def draw_crescent_book_bin() -> Image.Image:
    """
    fa-crescent-book-bin (32x32):
    A deep blue crescent-shaped floor bin curving upward at both ends,
    with three tall picture books showing their stepped corners above the low front lip.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    blue = PAL["blue"]
    navy = PAL["navy"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    cream = PAL["cream"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    teal = PAL["teal"]
    orange = PAL["orange"]

    # 1. Opaque contact shadow beneath the crescent base
    draw.rectangle([8, 27, 23, 29], fill=asphalt[0])
    draw.rectangle([7, 28, 24, 28], fill=asphalt[0])
    draw.rectangle([10, 27, 21, 28], fill=kuro[0])

    # Curve profile tables for x in 3..28 (symmetric around 15.5)
    def crescent_curves(x: int) -> tuple[int, int, int]:
        dx = abs(x - 15.5)
        if dx >= 12.0:  # x=3, 28
            return (8, 10, 19)
        if dx >= 11.0:  # x=4, 27
            return (8, 11, 21)
        if dx >= 10.0:  # x=5, 26
            return (9, 12, 22)
        if dx >= 9.0:   # x=6, 25
            return (10, 14, 23)
        if dx >= 8.0:   # x=7, 24
            return (11, 15, 24)
        if dx >= 7.0:   # x=8, 23
            return (12, 16, 25)
        if dx >= 6.0:   # x=9, 22
            return (12, 17, 26)
        if dx >= 5.0:   # x=10, 21
            return (13, 18, 26)
        if dx >= 4.0:   # x=11, 20
            return (13, 18, 27)
        return (13, 19, 27)

    # 2. Back crescent wall, upswept horn top faces, and shaded interior trough
    for x in range(3, 29):
        yb, yf, _ = crescent_curves(x)
        for y in range(yb, yf + 1):
            if y == yb:
                put_px(img, x, y, blue[0])
            elif x <= 5:
                # Left upswept horn 3/4 top rim
                if x == 3 and y <= 9:
                    put_px(img, x, y, blue[0])
                elif x == 5 and y == yb:
                    put_px(img, x, y, blue[0])
                else:
                    put_px(img, x, y, blue[5] if (x == 4 and y == 9) else blue[4])
            elif x >= 26:
                # Right upswept horn 3/4 top rim
                if x == 28 and y <= 9:
                    put_px(img, x, y, blue[0])
                elif x == 26 and y == yb:
                    put_px(img, x, y, blue[0])
                else:
                    put_px(img, x, y, blue[3] if y == 9 else blue[2])
            else:
                # Open crescent interior cavity behind/around the books
                if y == yb + 1:
                    put_px(img, x, y, blue[3] if x < 16 else blue[2])
                else:
                    if x >= 23:
                        put_px(img, x, y, blue[2] if x == 24 else blue[1])
                    elif x >= 21:
                        put_px(img, x, y, blue[0])
                    else:
                        put_px(img, x, y, navy[0])

    # Inner horn edge definitions at x=6 and x=25
    put_px(img, 6, 11, blue[0])
    put_px(img, 25, 11, blue[0])

    # 3. Three tall picture books with stepped 3/4 corners inside the trough
    def draw_picture_book(x0: int, y0: int, w: int, y_end: int, ramp: list) -> None:
        # Row y0: back board top edge (offset 1px right for rounded spine corner)
        for x in range(x0 + 1, x0 + w):
            put_px(img, x, y0, ramp[0])

        # Rows y0+1..y0+2: visible 3/4 cream top page block
        for dy, p_hi, p_lo in [(1, cream[5], cream[4]), (2, cream[4], cream[3])]:
            yy = y0 + dy
            put_px(img, x0, yy, ramp[0])
            put_px(img, x0 + 1, yy, ramp[4])
            for x in range(x0 + 2, x0 + w - 1):
                put_px(img, x, yy, p_hi if x < x0 + w - 3 else p_lo)
            put_px(img, x0 + w - 1, yy, ramp[0])

        # Row y0+3: front cover top bevel + side page corner
        yy = y0 + 3
        put_px(img, x0, yy, ramp[0])
        for x in range(x0 + 1, x0 + w - 2):
            put_px(img, x, yy, ramp[5] if x <= x0 + 4 else ramp[4])
        put_px(img, x0 + w - 2, yy, cream[3])
        put_px(img, x0 + w - 1, yy, ramp[0])

        # Rows y0+4..y_end: rounded spine, front cover face, and right page edge
        for yy in range(y0 + 4, y_end + 1):
            put_px(img, x0, yy, ramp[0])
            spine_col = ramp[4] if yy < y0 + 8 else (ramp[3] if yy < y0 + 12 else ramp[2])
            put_px(img, x0 + 1, yy, spine_col)
            for x in range(x0 + 2, x0 + w - 2):
                if (x - x0) + (yy - y0) < 9:
                    c = ramp[4]
                elif (x - x0) + (yy - y0) < 14:
                    c = ramp[3]
                else:
                    c = ramp[2]
                put_px(img, x, yy, c)
            put_px(img, x0 + w - 2, yy, cream[3] if yy < y0 + 9 else cream[2])
            put_px(img, x0 + w - 1, yy, ramp[0])

    # Book 1 (left-back, tallest: y=3): crimson picture book
    draw_picture_book(6, 3, 10, 20, red)
    # Visible upper-left cover picture motif on Book 1
    put_px(img, 8, 8, cream[5])
    put_px(img, 8, 9, cream[4])
    put_px(img, 8, 10, yellow[4])

    # Cast shadow from Book 2 onto Book 1
    for yy in range(7, 19):
        put_px(img, 9, yy, red[1])

    # Book 2 (middle step: y=6): golden-ochre picture book
    draw_picture_book(10, 6, 10, 21, yellow)
    put_px(img, 12, 11, cream[6])
    put_px(img, 12, 12, orange[2])
    put_px(img, 12, 13, orange[2])

    # Cast shadow from Book 3 onto Book 2
    for yy in range(10, 20):
        put_px(img, 13, yy, yellow[1])

    # Book 3 (front-right step: y=9): teal picture book with cover illustration
    draw_picture_book(14, 9, 10, 21, teal)
    # Framed picture illustration on Book 3 above the low front lip
    for px in range(17, 21):
        for py in range(14, 18):
            put_px(img, px, py, teal[1])
    put_px(img, 18, 14, yellow[5])
    put_px(img, 19, 14, yellow[4])
    put_px(img, 18, 15, yellow[4])
    put_px(img, 17, 16, cream[5])
    put_px(img, 18, 16, cream[5])
    put_px(img, 19, 16, cream[4])
    put_px(img, 20, 16, cream[4])

    # 4. Crescent bin outer horn bulges (x=2 and x=29) and curved low front wall
    for y in range(10, 17):
        put_px(img, 2, y, blue[0])
        put_px(img, 29, y, blue[0])

    for x in range(3, 29):
        _, yf, ybot = crescent_curves(x)
        for y in range(yf, ybot + 1):
            # Outer perimeter outlines
            if y == ybot:
                put_px(img, x, y, blue[0])
            elif x == 3 and (y < 10 or y > 16):
                put_px(img, x, y, blue[0])
            elif x == 28 and (y < 10 or y > 16):
                put_px(img, x, y, blue[0])
            elif y == yf and 6 <= x <= 25:
                # Crisp dark inner lip line cradling the three books
                put_px(img, x, y, blue[0])
            elif y == yf + 1 and 5 <= x <= 26:
                # 3/4 top bevel of the curved low front lip
                if x <= 16:
                    put_px(img, x, y, blue[4])
                elif x <= 22:
                    put_px(img, x, y, blue[3])
                else:
                    put_px(img, x, y, blue[2])
            else:
                # Curved front crescent face with top-left lighting and decorative groove
                if x <= 9:
                    col = blue[4] if (x <= 5 and y <= 14) else (blue[3] if y < ybot - 2 else blue[2])
                elif x <= 19:
                    col = blue[3] if (x <= 14 and y == yf + 2) else (blue[2] if y < ybot - 1 else blue[1])
                elif x <= 24:
                    col = blue[2] if y <= yf + 3 else blue[1]
                else:
                    col = blue[1] if y < ybot - 2 else blue[0]

                # Recessed crescent molding arc along the front face
                if 7 <= x <= 24 and y == yf + 4 and y < ybot - 1:
                    col = blue[1] if x <= 19 else blue[0]
                elif 7 <= x <= 21 and y == yf + 5 and y < ybot - 1:
                    col = blue[3] if x <= 15 else blue[2]

                put_px(img, x, y, col)

    # Subtle stabilizing floor rail under the center belly (x=11..20, y=28)
    put_px(img, 10, 27, blue[0])
    put_px(img, 21, 27, blue[0])
    for x in range(11, 21):
        put_px(img, x, 27, blue[2] if x <= 15 else blue[1])
        put_px(img, x, 28, blue[0])

    return img


def draw_tortoiseshell_reading_lamp() -> Image.Image:
    """
    fa-tortoiseshell-reading-lamp (32x32):
    A broad mushroom-shaped amber glass shade sits low over a thick bronze stem,
    with a dark scalloped rim and a heavy round foot resting on the floor.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]
    straw = PAL["straw"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    darkwood = PAL["darkwood"]

    # 1. Opaque elliptical contact shadow on the floor (y=26..30, x=6..25)
    for y in range(26, 31):
        for x in range(6, 26):
            d = ((x - 15.5) / 9.6) ** 2 + ((y - 27.8) / 2.3) ** 2
            if d <= 1.0:
                put_px(img, x, y, kuro[0] if d < 0.62 else asphalt[0])

    # 2. Heavy round bronze foot resting on the floor (x=7..24, y=22..29)
    foot_top = set()
    foot_all = set()
    for y in range(22, 30):
        for x in range(7, 25):
            if ((x - 15.5) / 8.6) ** 2 + ((y - 24.8) / 2.8) ** 2 <= 1.0:
                foot_top.add((x, y))
                foot_all.add((x, y))
            if ((x - 15.5) / 8.6) ** 2 + ((y - 26.3) / 2.8) ** 2 <= 1.0:
                foot_all.add((x, y))

    for x, y in foot_all:
        is_edge = any((x + dx, y + dy) not in foot_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put_px(img, x, y, straw[0])
            continue

        if (x, y) in foot_top and (x, y + 1) in foot_top:
            # 3/4 top plane of heavy circular bronze foot with warm shade bounce glow
            collar_d = ((x - 15.5) / 5.2) ** 2 + ((y - 24.7) / 1.8) ** 2
            if collar_d <= 1.0:
                col = yellow[3] if x <= 14 else (yellow[2] if x <= 17 else straw[2])
            elif x <= 13:
                col = straw[4] if (x in (9, 10, 11) and y in (24, 25)) else straw[3]
            elif x <= 18:
                col = straw[2]
            else:
                col = straw[1]
        else:
            # Heavy stepped vertical rim of the round foot
            if x <= 10:
                col = straw[3]
            elif x <= 14:
                col = straw[4] if y == 27 else straw[3]
            elif x <= 18:
                col = straw[2]
            else:
                col = straw[1]
        put_px(img, x, y, col)

    # 3. Thick bronze stem (x=12..19, y=16..25) with turned base collar ring
    for y in range(16, 26):
        widen = 1 if y in (23, 24) else 0
        xl, xr = 12 - widen, 19 + widen
        if y == 25:
            xl, xr = 13, 18
        for x in range(xl, xr + 1):
            if y == 25:
                put_px(img, x, y, straw[0])
                continue
            if x in (xl, xr):
                put_px(img, x, y, straw[0])
                continue

            # Cylindrical metallic bronze shading + under-shade cast shadow
            under_shade = y <= 19
            if x <= 13:
                col = straw[1] if under_shade else straw[2]
            elif x == 14:
                col = yellow[2] if under_shade else straw[4]
            elif x == 15:
                col = yellow[1] if under_shade else yellow[3]
            elif x == 16:
                col = straw[1] if under_shade else straw[2]
            else:
                col = straw[0] if (under_shade and x == 18) else straw[1]
            put_px(img, x, y, col)

    # 4. Broad mushroom-shaped amber glass shade (x=3..28, y=2..18) with 5 dark scallops
    # Top arch y_top(x) for x=3..28
    def dome_top(x: int) -> int:
        dx = abs(x - 15.5)
        if dx <= 3.5:
            return 2
        if dx <= 5.5:
            return 3
        if dx <= 7.5:
            return 4
        if dx <= 8.5:
            return 5
        if dx <= 9.5:
            return 6
        if dx <= 10.5:
            return 7
        if dx <= 11.5:
            return 9
        return 11

    # 5 symmetric scallops across x=3..28 (notches at x=7, 12, 19, 24)
    scallop_rim = {
        3: 14, 4: 16, 5: 16, 6: 15,
        7: 14,
        8: 16, 9: 17, 10: 17, 11: 16,
        12: 15,
        13: 17, 14: 18, 15: 18, 16: 18, 17: 18, 18: 17,
        19: 15,
        20: 16, 21: 17, 22: 17, 23: 16,
        24: 14,
        25: 15, 26: 16, 27: 16, 28: 14,
    }

    shade_mask = set()
    for x in range(3, 29):
        yt = dome_top(x)
        yb = scallop_rim[x]
        for y in range(yt, yb + 1):
            shade_mask.add((x, y))

    for x, y in shade_mask:
        yb = scallop_rim[x]
        is_outer = any((x + dx, y + dy) not in shade_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))

        if y == yb:
            # Dark scalloped bottom rim outline
            put_px(img, x, y, darkwood[0])
        elif y == yb - 1:
            # Thick dark leaded scallop trim
            put_px(img, x, y, orange[0] if x <= 14 else darkwood[1])
        elif is_outer:
            put_px(img, x, y, orange[0] if x <= 17 else darkwood[0])
        else:
            # 3/4 glowing amber glass mushroom dome gradient
            dist = math.hypot(x - 12.2, (y - 7.5) * 1.25)
            if dist < 3.8:
                col = yellow[4]
            elif dist < 6.2:
                col = orange[5]
            elif dist < 9.2:
                col = orange[4]
            elif dist < 12.2:
                col = orange[3]
            elif dist < 15.2:
                col = orange[2]
            else:
                col = orange[1]
            put_px(img, x, y, col)

    # Vertical dark scallop panel divider ribs above the 4 scallop notches
    for nx, rc1, rc2 in [
        (7, orange[0], orange[1]),
        (12, darkwood[2], orange[0]),
        (19, darkwood[1], darkwood[2]),
        (24, darkwood[1], darkwood[2]),
    ]:
        ny = scallop_rim[nx]
        put_px(img, nx, ny - 1, rc1)
        put_px(img, nx, ny - 2, rc2)

    # Organic tortoiseshell mottling across the amber glass dome
    tortoiseshell_spots = [
        (7, 8, orange[2]), (8, 8, orange[2]), (7, 9, orange[2]),
        (5, 11, orange[1]), (6, 11, orange[1]), (6, 12, orange[0]),
        (9, 12, orange[1]), (10, 12, orange[1]), (10, 13, orange[0]), (11, 13, orange[0]),
        (11, 6, orange[3]), (12, 6, orange[3]),
        (14, 9, orange[2]), (15, 9, orange[1]), (15, 10, orange[0]), (16, 10, orange[1]),
        (14, 13, orange[1]), (15, 13, orange[0]), (15, 14, darkwood[2]), (16, 14, orange[0]),
        (19, 6, orange[1]), (20, 6, orange[1]), (20, 7, orange[0]), (21, 7, orange[1]),
        (18, 11, orange[0]), (19, 11, darkwood[2]), (19, 12, darkwood[2]), (20, 12, orange[0]),
        (21, 13, darkwood[2]), (22, 13, darkwood[1]), (22, 14, darkwood[1]),
        (24, 9, darkwood[2]), (25, 9, darkwood[1]), (25, 10, darkwood[1]), (26, 11, darkwood[1]),
    ]
    for sx, sy, scol in tortoiseshell_spots:
        if (sx, sy) in shade_mask and sy < scallop_rim[sx] - 1:
            put_px(img, sx, sy, scol)

    # Curved glass specular highlight on upper-left dome
    for gx, gy in [(8, 6), (9, 5), (10, 5), (8, 7)]:
        put_px(img, gx, gy, yellow[5])

    # 5. Small 3/4 bronze finial cap & vent ring on top of the mushroom dome (x=13..18, y=1..4)
    put_px(img, 15, 1, straw[0])
    put_px(img, 16, 1, straw[0])
    put_px(img, 14, 2, straw[0])
    put_px(img, 15, 2, straw[4])
    put_px(img, 16, 2, straw[2])
    put_px(img, 17, 2, straw[0])
    put_px(img, 13, 3, straw[0])
    put_px(img, 14, 3, straw[4])
    put_px(img, 15, 3, straw[3])
    put_px(img, 16, 3, straw[2])
    put_px(img, 17, 3, straw[1])
    put_px(img, 18, 3, straw[0])
    for fx in range(14, 18):
        put_px(img, fx, 4, straw[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-inkwell-footstool": draw_inkwell_footstool(),
        "fa-crescent-book-bin": draw_crescent_book_bin(),
        "fa-tortoiseshell-reading-lamp": draw_tortoiseshell_reading_lamp(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()