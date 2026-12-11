import os
import pathlib
import random
import sys
from PIL import Image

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


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return hex_to_rgba(PALETTE[ramp][idx])


def build_allowed_rgb_set() -> set[tuple[int, int, int]]:
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


def put_px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgba)


def fill_rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, rgba)


def draw_round_plate_5x5(img: Image.Image, x0: int, y0: int) -> None:
    # 5x5 upright ceramic plate with blue dwarven rim detail, lit from top-left
    row0 = [None, col("coolwhite", 5), col("coolwhite", 4), col("coolwhite", 3), None]
    row1 = [col("coolwhite", 5), col("tile", 3), col("coolwhite", 3), col("tile", 2), col("coolwhite", 1)]
    row2 = [col("coolwhite", 4), col("coolwhite", 3), col("coolwhite", 4), col("coolwhite", 2), col("coolwhite", 1)]
    row3 = [col("coolwhite", 3), col("tile", 2), col("coolwhite", 2), col("tile", 2), col("coolwhite", 0)]
    row4 = [None, col("coolwhite", 1), col("coolwhite", 0), col("coolwhite", 0), None]
    for dy, row in enumerate([row0, row1, row2, row3, row4]):
        for dx, c in enumerate(row):
            if c is not None:
                put_px(img, x0 + dx, y0 + dy, c)


def draw_cupboard() -> Image.Image:
    random.seed(42)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on the floor (y=44..47)
    hline(img, 9, 22, 44, col("asphalt", 1))
    hline(img, 8, 23, 45, col("asphalt", 1))
    hline(img, 10, 21, 45, col("asphalt", 0))
    hline(img, 9, 22, 46, col("asphalt", 1))
    hline(img, 11, 20, 46, col("ink", 0))
    hline(img, 11, 20, 47, col("asphalt", 0))
    hline(img, 13, 18, 47, col("ink", 0))

    # 2. 3/4 Top-Down Corner Cupboard Top Plane (y=1..12, ~26% of object height)
    # Tucked into 90-degree rear room corner at y=1, flaring to broad shoulders at y=9..11, flat front at y=12
    top_bounds = {
        1: (13, 18),
        2: (11, 20),
        3: (10, 21),
        4: (8, 23),
        5: (7, 24),
        6: (5, 26),
        7: (4, 27),
        8: (3, 28),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (3, 28),
    }

    for y, (xl, xr) in top_bounds.items():
        for x in range(xl, xr + 1):
            # Outer material outline: steel[0]
            if x == xl or x == xr or y == 1:
                if y == 1 and x <= 15:
                    put_px(img, x, y, col("steel", 1))
                elif x == xl and y <= 10:
                    put_px(img, x, y, col("steel", 1))
                else:
                    put_px(img, x, y, col("steel", 0))
            # 2px riveted iron perimeter frame around top surface
            elif y <= 3 or x <= xl + 2 or x >= xr - 2 or y >= 11:
                if x < 16:
                    put_px(img, x, y, col("steel", 4))
                else:
                    put_px(img, x, y, col("steel", 3))
            # Recessed flat horizontal wood planks on top plane
            else:
                if y == 4:
                    put_px(img, x, y, col("wood", 3))
                elif y == 7:
                    put_px(img, x, y, col("wood", 3))
                elif y == 10:
                    put_px(img, x, y, col("wood", 4))
                else:
                    if x <= 13:
                        put_px(img, x, y, col("cedar", 5) if y in (5, 8) else col("cedar", 4))
                    elif x <= 19:
                        put_px(img, x, y, col("cedar", 4))
                    else:
                        put_px(img, x, y, col("wood", 5))

    # Wood top-plane plank join ticks (horizontal flat board joinery, no roof ridge)
    put_px(img, 13, 5, col("wood", 2))
    put_px(img, 13, 6, col("wood", 2))
    put_px(img, 19, 8, col("wood", 2))
    put_px(img, 19, 9, col("wood", 2))

    # Crisp front bevel highlight on horizontal top iron rim (y=11..12)
    hline(img, 4, 16, 11, col("steel", 4))
    hline(img, 17, 27, 11, col("steel", 3))
    hline(img, 4, 17, 12, col("steel", 5))
    hline(img, 18, 26, 12, col("steel", 4))
    put_px(img, 27, 12, col("steel", 2))

    # Top-plane iron frame rivets
    put_px(img, 15, 2, col("steel", 6))
    put_px(img, 8, 6, col("steel", 6))
    put_px(img, 23, 6, col("steel", 5))
    put_px(img, 4, 9, col("steel", 6))
    put_px(img, 27, 9, col("steel", 4))
    for rx, shade in [(6, 6), (12, 6), (19, 5), (25, 5)]:
        put_px(img, rx, 11, col("steel", shade))

    # 3. Front Cornice Riveted Iron Band (y=13..14)
    put_px(img, 2, 13, col("steel", 0))
    hline(img, 3, 16, 13, col("steel", 3))
    hline(img, 17, 27, 13, col("steel", 2))
    put_px(img, 28, 13, col("steel", 1))
    put_px(img, 29, 13, col("steel", 0))
    for rx, shade in [(7, 5), (15, 5), (24, 4)]:
        put_px(img, rx, 13, col("steel", shade))

    put_px(img, 2, 14, col("steel", 0))
    put_px(img, 3, 14, col("steel", 2))
    hline(img, 4, 5, 14, col("steel", 3))
    hline(img, 6, 25, 14, col("steel", 0))  # Lintel overhang edge
    hline(img, 26, 27, 14, col("steel", 2))
    put_px(img, 28, 14, col("steel", 1))
    put_px(img, 29, 14, col("steel", 0))

    # 4. Upper Broad Shield-Backed Hutch Frame & Recessed Corner Interior (y=15..27)
    for y in range(15, 27):
        # Broad shield-backed outer wood side bevels (x=2..3 left, x=28..29 right)
        put_px(img, 2, y, col("wood", 0))
        put_px(img, 3, y, col("wood", 4) if y < 23 else col("wood", 3))
        put_px(img, 28, y, col("wood", 1))
        put_px(img, 29, y, col("wood", 0))

        # Front vertical riveted iron straps (x=4..5 left, x=26..27 right)
        put_px(img, 4, y, col("steel", 4))
        put_px(img, 5, y, col("steel", 3))
        put_px(img, 26, y, col("steel", 3))
        put_px(img, 27, y, col("steel", 2))

        # Recessed 90-degree darkwood back corner walls (x=6..25)
        for x in range(6, 26):
            if x == 15:
                put_px(img, x, y, col("darkwood", 0))
            elif x < 15:
                put_px(img, x, y, col("darkwood", 1) if x <= 7 else col("darkwood", 2))
            else:
                put_px(img, x, y, col("darkwood", 2) if x >= 24 else col("darkwood", 3))

    # Overhang cast shadow under top cornice
    hline(img, 6, 15, 15, col("darkwood", 0))
    hline(img, 16, 25, 15, col("darkwood", 1))

    # Iron wrap strap around side bevels at Shelf 1 level (y=19..20)
    for y in (19, 20):
        put_px(img, 2, y, col("steel", 0))
        put_px(img, 3, y, col("steel", 3))
        put_px(img, 28, y, col("steel", 1))
        put_px(img, 29, y, col("steel", 0))

    # Rivets on upper vertical iron pillars
    for ry in (17, 23):
        put_px(img, 4, ry, col("steel", 6))
        put_px(img, 5, ry, col("steel", 2))
        put_px(img, 26, ry, col("steel", 5))
        put_px(img, 27, ry, col("steel", 1))

    # 5. Projecting Triangular Corner Shelf 1 & Asymmetric Plates (y=15..20)
    # Visible 3/4 shelf floor at y=19
    hline(img, 6, 15, 19, col("cedar", 4))
    hline(img, 16, 25, 19, col("wood", 5))

    # Projecting chamfered triangular front lip at y=20
    hline(img, 6, 8, 20, col("wood", 3))
    put_px(img, 9, 20, col("steel", 4))
    hline(img, 10, 15, 20, col("cedar", 5))
    hline(img, 16, 21, 20, col("wood", 5))
    put_px(img, 22, 20, col("steel", 2))
    hline(img, 23, 25, 20, col("wood", 2))

    # Cast shadow under Shelf 1 onto Shelf 2 recess
    hline(img, 6, 25, 21, col("darkwood", 0))

    # Shelf 1 contents: two 5x5 blue-trimmed plates on left, 4x4 cream saucer, copper mug on right
    draw_round_plate_5x5(img, 7, 15)
    draw_round_plate_5x5(img, 12, 15)

    # 4x4 cream stoneware saucer (x=17..20, y=16..19)
    put_px(img, 18, 16, col("cream", 6))
    put_px(img, 19, 16, col("cream", 4))
    put_px(img, 17, 17, col("cream", 5))
    put_px(img, 18, 17, col("cream", 3))
    put_px(img, 19, 17, col("cream", 4))
    put_px(img, 20, 17, col("cream", 1))
    put_px(img, 17, 18, col("cream", 3))
    put_px(img, 18, 18, col("cream", 2))
    put_px(img, 19, 18, col("cream", 2))
    put_px(img, 20, 18, col("cream", 0))
    put_px(img, 18, 19, col("cream", 1))
    put_px(img, 19, 19, col("cream", 0))

    # Small brass-rimmed copper mug on right (x=22..24, y=16..19)
    put_px(img, 22, 16, col("yellow", 4))
    put_px(img, 23, 16, col("yellow", 3))
    put_px(img, 22, 17, col("brick", 5))
    put_px(img, 23, 17, col("brick", 3))
    put_px(img, 24, 17, col("brick", 2))
    put_px(img, 22, 18, col("brick", 4))
    put_px(img, 23, 18, col("brick", 2))
    put_px(img, 24, 18, col("brick", 1))
    put_px(img, 22, 19, col("brick", 1))
    put_px(img, 23, 19, col("brick", 0))

    # 6. Projecting Triangular Corner Shelf 2 & Asymmetric Plates (y=21..27)
    # Visible 3/4 shelf floor at y=26
    hline(img, 6, 15, 26, col("cedar", 4))
    hline(img, 16, 25, 26, col("wood", 5))

    # Stack of 3 flat horizontal plates on left (x=7..13, y=22..25)
    stack_rows = [
        (22, 8, [col("coolwhite", 5), col("coolwhite", 5), col("coolwhite", 4), col("coolwhite", 4), col("coolwhite", 3)]),
        (23, 7, [col("coolwhite", 4), col("tile", 3), col("coolwhite", 3), col("tile", 3), col("coolwhite", 2), col("tile", 2), col("coolwhite", 1)]),
        (24, 7, [col("coolwhite", 1), col("coolwhite", 5), col("coolwhite", 4), col("coolwhite", 4), col("coolwhite", 3), col("coolwhite", 2), col("coolwhite", 0)]),
        (25, 7, [col("coolwhite", 0), col("coolwhite", 4), col("tile", 3), col("coolwhite", 3), col("tile", 2), col("coolwhite", 1), col("coolwhite", 0)]),
    ]
    for sy, sx0, pixels in stack_rows:
        for dx, c in enumerate(pixels):
            put_px(img, sx0 + dx, sy, c)
    hline(img, 8, 12, 26, col("wood", 2))

    # Upright 6x5 blue-and-white platter right-of-center (x=15..20, y=21..25)
    platter_rows = [
        (21, 16, [col("coolwhite", 5), col("coolwhite", 5), col("coolwhite", 4), col("coolwhite", 3)]),
        (22, 15, [col("coolwhite", 5), col("tile", 3), col("coolwhite", 3), col("coolwhite", 3), col("tile", 2), col("coolwhite", 1)]),
        (23, 15, [col("coolwhite", 4), col("coolwhite", 3), col("coolwhite", 4), col("coolwhite", 3), col("coolwhite", 2), col("coolwhite", 1)]),
        (24, 15, [col("coolwhite", 3), col("tile", 2), col("coolwhite", 2), col("coolwhite", 2), col("tile", 2), col("coolwhite", 0)]),
        (25, 16, [col("coolwhite", 1), col("coolwhite", 1), col("coolwhite", 0), col("coolwhite", 0)]),
    ]
    for py, px0, pixels in platter_rows:
        for dx, c in enumerate(pixels):
            put_px(img, px0 + dx, py, c)
    hline(img, 16, 19, 26, col("wood", 2))

    # Small stoneware bowl on far right (x=21..24, y=23..25)
    for dx, c in enumerate([col("cream", 6), col("cream", 5), col("cream", 4), col("cream", 3)]):
        put_px(img, 21 + dx, 23, c)
    for dx, c in enumerate([col("cream", 4), col("cream", 3), col("cream", 2), col("cream", 1)]):
        put_px(img, 21 + dx, 24, c)
    put_px(img, 22, 25, col("cream", 1))
    put_px(img, 23, 25, col("cream", 0))
    hline(img, 22, 23, 26, col("wood", 2))

    # Projecting riveted iron waist counter rim (y=27, x=2..29)
    put_px(img, 2, 27, col("steel", 0))
    hline(img, 3, 7, 27, col("steel", 4))
    hline(img, 8, 16, 27, col("steel", 5))
    hline(img, 17, 23, 27, col("steel", 4))
    hline(img, 24, 28, 27, col("steel", 2))
    put_px(img, 29, 27, col("steel", 0))
    for rx, shade in [(5, 6), (11, 6), (20, 5), (26, 4)]:
        put_px(img, rx, 27, col("steel", shade))

    # 7. Lower Enclosed Cupboard: Two Plain Wooden Doors + Single Ring Handle (y=28..37)
    for y in range(28, 38):
        put_px(img, 3, y, col("steel", 0))
        put_px(img, 4, y, col("steel", 4))
        put_px(img, 5, y, col("steel", 3))
        put_px(img, 26, y, col("steel", 3))
        put_px(img, 27, y, col("steel", 2))
        put_px(img, 28, y, col("steel", 0))

        # Left plain door (x=6..14)
        for x in range(6, 15):
            if y == 28:
                put_px(img, x, y, col("wood", 1))
            elif y == 37:
                put_px(img, x, y, col("wood", 2))
            elif x == 10:
                put_px(img, x, y, col("wood", 3))
            elif x <= 8 and y <= 32:
                put_px(img, x, y, col("cedar", 4))
            elif x <= 9:
                put_px(img, x, y, col("wood", 5))
            else:
                put_px(img, x, y, col("wood", 4))

        # Center vertical door seam (x=15)
        put_px(img, 15, y, col("wood", 0))

        # Right plain door (x=16..25)
        for x in range(16, 26):
            if y == 28:
                put_px(img, x, y, col("wood", 1))
            elif y == 37:
                put_px(img, x, y, col("wood", 1))
            elif x == 16:
                put_px(img, x, y, col("wood", 5))
            elif x == 21:
                put_px(img, x, y, col("wood", 2))
            elif x <= 20:
                put_px(img, x, y, col("wood", 4))
            elif x == 25 and y >= 33:
                put_px(img, x, y, col("wood", 2))
            else:
                put_px(img, x, y, col("wood", 3))

    # Iron hinge straps & vertical frame rivets on doors
    for hy in (30, 35):
        put_px(img, 4, hy, col("steel", 6))
        put_px(img, 6, hy, col("steel", 4))
        put_px(img, 7, hy, col("steel", 4))
        put_px(img, 8, hy, col("steel", 6))
        hline(img, 6, 8, hy + 1, col("wood", 2))

        put_px(img, 23, hy, col("steel", 5))
        put_px(img, 24, hy, col("steel", 2))
        put_px(img, 25, hy, col("steel", 2))
        put_px(img, 27, hy, col("steel", 4))
        hline(img, 23, 25, hy + 1, col("wood", 1))

    # Single brass ring handle mounted on right door latch (x=17..19, y=31..35)
    put_px(img, 18, 31, col("steel", 1))
    put_px(img, 17, 32, col("yellow", 5))
    put_px(img, 18, 32, col("yellow", 4))
    put_px(img, 19, 32, col("yellow", 2))
    put_px(img, 17, 33, col("yellow", 4))
    put_px(img, 18, 33, col("wood", 1))  # Hollow center of ring
    put_px(img, 19, 33, col("yellow", 3))
    put_px(img, 17, 34, col("yellow", 2))
    put_px(img, 18, 34, col("yellow", 3))
    put_px(img, 19, 34, col("yellow", 1))
    put_px(img, 18, 35, col("wood", 1))
    put_px(img, 19, 35, col("wood", 0))

    # 8. Lower Riveted Iron Cross-Band & Low Drawer (y=38..41)
    put_px(img, 3, 38, col("steel", 0))
    hline(img, 4, 15, 38, col("steel", 4))
    hline(img, 16, 27, 38, col("steel", 3))
    put_px(img, 28, 38, col("steel", 0))
    for rx, shade in [(5, 6), (11, 6), (20, 5), (26, 4)]:
        put_px(img, rx, 38, col("steel", shade))

    for y in range(39, 42):
        put_px(img, 4, y, col("steel", 0))
        put_px(img, 5, y, col("steel", 3))
        put_px(img, 6, y, col("wood", 0))
        put_px(img, 25, y, col("wood", 0))
        put_px(img, 26, y, col("steel", 2))
        put_px(img, 27, y, col("steel", 0))

    hline(img, 7, 15, 39, col("wood", 5))
    hline(img, 16, 24, 39, col("wood", 4))
    hline(img, 7, 14, 40, col("wood", 4))
    put_px(img, 15, 40, col("yellow", 4))  # Compact brass drawer knob
    put_px(img, 16, 40, col("yellow", 2))
    hline(img, 17, 24, 40, col("wood", 3))
    hline(img, 6, 25, 41, col("wood", 0))

    # 9. Shield-Tapered Iron Apron & Single Forged Brass Foot (y=42..46)
    put_px(img, 6, 42, col("steel", 0))
    hline(img, 7, 13, 42, col("steel", 3))
    put_px(img, 8, 42, col("steel", 5))
    put_px(img, 14, 42, col("yellow", 3))
    put_px(img, 15, 42, col("yellow", 4))
    put_px(img, 16, 42, col("yellow", 3))
    put_px(img, 17, 42, col("yellow", 2))
    hline(img, 18, 24, 42, col("steel", 2))
    put_px(img, 23, 42, col("steel", 4))
    put_px(img, 25, 42, col("steel", 0))

    put_px(img, 9, 43, col("steel", 0))
    hline(img, 10, 12, 43, col("steel", 2))
    put_px(img, 13, 43, col("yellow", 0))
    put_px(img, 14, 43, col("yellow", 4))
    put_px(img, 15, 43, col("yellow", 5))
    put_px(img, 16, 43, col("yellow", 3))
    put_px(img, 17, 43, col("yellow", 2))
    put_px(img, 18, 43, col("yellow", 0))
    hline(img, 19, 21, 43, col("steel", 1))
    put_px(img, 22, 43, col("steel", 0))

    # Central splayed brass foot (y=44..46)
    foot_row_44 = [0, 4, 5, 4, 3, 2, 1, 0]
    foot_row_45 = [0, 3, 4, 2, 3, 2, 1, 0]
    for dx, idx in enumerate(foot_row_44):
        put_px(img, 12 + dx, 44, col("yellow", idx))
    for dx, idx in enumerate(foot_row_45):
        put_px(img, 12 + dx, 45, col("yellow", idx))
    hline(img, 13, 18, 46, col("yellow", 0))

    return img


def validate_sprite(
    img: Image.Image,
    allowed_rgbs: set[tuple[int, int, int]],
    expected_size: tuple[int, int],
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in allowed_rgbs:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)
    allowed_rgbs = build_allowed_rgb_set()

    sprite_id = "fa-dwarven-rivet-cupboard"
    sprite = draw_cupboard()
    validate_sprite(sprite, allowed_rgbs, (32, 48))
    sprite.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()