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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


VALID_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


def put(img: Image.Image, x: int, y: int, hex_color: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(hex_color))


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def draw_cloud_inkwell() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    glass = PALETTE["glass"]
    blue = PALETTE["blue"]
    navy = PALETTE["navy"]
    cw = PALETTE["coolwhite"]
    white = PALETTE["white"]
    cream = PALETTE["cream"]
    ink = PALETTE["ink"]
    asphalt = PALETTE["asphalt"]

    # 1. Soft opaque contact shadow under the squat round glass ink pot
    for x in range(7, 22):
        put(img, x, 28, asphalt[1])
    for x in range(6, 23):
        put(img, x, 29, ink[0] if 8 <= x <= 20 else asphalt[1])
    for x in range(9, 20):
        put(img, x, 30, ink[0] if 11 <= x <= 17 else asphalt[1])

    # 2. Low round glass ink pot silhouette with wide neck/lip
    pot_spans = {
        11: (10, 18),
        12: (8, 20),
        13: (7, 21),
        14: (7, 21),
        15: (8, 20),
        16: (7, 21),
        17: (5, 23),
        18: (4, 24),
        19: (3, 25),
        20: (3, 25),
        21: (3, 25),
        22: (3, 25),
        23: (3, 25),
        24: (4, 24),
        25: (5, 23),
        26: (6, 22),
        27: (7, 21),
        28: (9, 19),
        29: (11, 17),
    }
    pot_cells = {
        (x, y)
        for y, (xl, xr) in pot_spans.items()
        for x in range(xl, xr + 1)
    }
    outline_cells = {
        (x, y)
        for (x, y) in pot_cells
        if any((x + dx, y + dy) not in pot_cells for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
    }
    inner_cells = pot_cells - outline_cells

    for x, y in outline_cells:
        put(img, x, y, glass[0])

    # Interior glass walls and full dark blue ink volume
    for x, y in inner_cells:
        if y >= 17:
            is_wall = any(
                (x + dx, y + dy) in outline_cells
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_wall:
                if y <= 19 and x < 14:
                    col = glass[5] if x <= 9 else glass[4]
                elif y <= 19:
                    col = glass[3] if x <= 18 else glass[2]
                elif y >= 27:
                    col = glass[3] if x <= 15 else glass[1]
                elif x < 14:
                    col = glass[3]
                else:
                    col = glass[1]
                put(img, x, y, col)
            else:
                d = math.hypot(x - 10.5, (y - 20.5) * 1.18)
                if d < 3.3:
                    col = blue[3]
                elif d < 5.8:
                    col = blue[2]
                elif d < 8.4:
                    col = blue[1]
                elif d < 10.8:
                    col = navy[1]
                else:
                    col = navy[0]
                put(img, x, y, col)
        elif y == 16:
            # Pinched neck shadow directly below the wide glass lip
            if x <= 10:
                put(img, x, y, glass[3])
            elif x <= 15:
                put(img, x, y, glass[2])
            elif x <= 18:
                put(img, x, y, glass[1])
            else:
                put(img, x, y, glass[0])
        elif y == 15:
            # Front glass rim wrapping in front of the ink pool
            if x in (10, 11):
                put(img, x, y, glass[6])
            elif x <= 13:
                put(img, x, y, glass[5])
            elif x <= 16:
                put(img, x, y, glass[4])
            else:
                put(img, x, y, glass[2])
        elif y == 12:
            # Back glass rim
            if x <= 13:
                put(img, x, y, glass[5])
            elif x <= 16:
                put(img, x, y, glass[4])
            else:
                put(img, x, y, glass[3])
        elif y in (13, 14):
            # Side lip edges + wide open dark blue ink surface inside mouth
            if x == 8:
                put(img, x, y, glass[6] if y == 13 else glass[5])
            elif x == 20:
                put(img, x, y, glass[2])
            else:
                if y == 13:
                    col = blue[1] if 11 <= x <= 16 else (navy[1] if x < 11 else navy[0])
                else:
                    col = blue[2] if 10 <= x <= 14 else (blue[1] if x <= 17 else navy[1])
                put(img, x, y, col)

    # Ink surface gleam & meniscus where the quill enters
    put(img, 11, 14, blue[4])
    put(img, 12, 14, blue[3])
    put(img, 14, 14, blue[3])

    # Single asymmetric glass crescent reflection on upper-left belly (avoids symmetrical face)
    for gx, gy, gc in [
        (7, 18, glass[6]),
        (8, 18, glass[6]),
        (6, 19, glass[6]),
        (9, 18, glass[5]),
        (5, 20, glass[5]),
        (6, 20, glass[5]),
        (6, 21, glass[5]),
        (5, 22, glass[4]),
        (7, 24, glass[5]),
    ]:
        put(img, gx, gy, gc)

    # 3. Feather quill leaning out of the inkwell mouth to the top-right
    # Lower shaft dipping behind the front glass lip (y=15) into the ink at y=13..14
    put(img, 15, 14, blue[4])
    put(img, 16, 14, blue[3])

    put(img, 16, 13, cream[5])
    put(img, 17, 13, cream[3])
    put(img, 18, 13, cream[0])

    put(img, 16, 12, cream[0])
    put(img, 17, 12, cream[5])
    put(img, 18, 12, cream[3])
    put(img, 19, 12, cream[0])

    put(img, 17, 11, cream[0])
    put(img, 18, 11, cream[5])
    put(img, 19, 11, cream[3])
    put(img, 20, 11, cream[0])

    feather_pixels = {
        # y = 10
        (19, 10): cream[6],
        (20, 10): cream[3],
        (21, 10): cream[2],
        # y = 9
        (19, 9): cream[5],
        (20, 9): cream[6],
        (21, 9): cream[3],
        (22, 9): cream[2],
        # y = 8
        (20, 8): cream[5],
        (21, 8): cream[6],
        (22, 8): cream[3],
        (23, 8): cream[2],
        # y = 7 (with classic feather barb notch on lower-right edge)
        (20, 7): cream[5],
        (21, 7): cream[4],
        (22, 7): cream[6],
        (23, 7): cream[2],
        # y = 6
        (21, 6): cream[5],
        (22, 6): cream[5],
        (23, 6): cream[6],
        (24, 6): cream[3],
        (25, 6): cream[3],
        (26, 6): cream[2],
        # y = 5
        (22, 5): cream[5],
        (23, 5): cream[5],
        (24, 5): cream[6],
        (25, 5): cream[4],
        (26, 5): cream[3],
        (27, 5): cream[2],
        # y = 4
        (23, 4): cream[6],
        (24, 4): cream[5],
        (25, 4): cream[6],
        (26, 4): cream[4],
        (27, 4): cream[3],
        (28, 4): cream[2],
        # y = 3 (tapered tip)
        (25, 3): cream[6],
        (26, 3): cream[6],
        (27, 3): cream[5],
        (28, 3): cream[3],
    }
    shaft_bridge = {(18, 11), (19, 11)}
    for (fx, fy) in feather_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = fx + dx, fy + dy
            if (nx, ny) not in feather_pixels and (nx, ny) not in shaft_bridge:
                put(img, nx, ny, cream[0])
    for (fx, fy), col in feather_pixels.items():
        put(img, fx, fy, col)

    # 4. Small white cloud puff floating just above the inkwell's mouth (y=2..9, x=5..15)
    cloud_pixels = {
        # y = 3
        (9, 3): white[6],
        (10, 3): white[6],
        (11, 3): white[5],
        # y = 4
        (8, 4): white[6],
        (9, 4): white[6],
        (10, 4): white[5],
        (11, 4): white[5],
        (12, 4): cw[4],
        # y = 5
        (6, 5): white[6],
        (7, 5): white[6],
        (8, 5): white[5],
        (9, 5): white[5],
        (10, 5): cw[4],
        (11, 5): cw[3],
        (12, 5): white[5],
        (13, 5): white[5],
        (14, 5): cw[4],
        # y = 6
        (6, 6): white[5],
        (7, 6): white[5],
        (8, 6): cw[4],
        (9, 6): cw[4],
        (10, 6): cw[3],
        (11, 6): cw[3],
        (12, 6): cw[4],
        (13, 6): cw[3],
        (14, 6): cw[2],
        # y = 7
        (6, 7): cw[4],
        (7, 7): cw[3],
        (8, 7): cw[3],
        (9, 7): cw[2],
        (10, 7): cw[2],
        (11, 7): cw[2],
        (12, 7): cw[2],
        (13, 7): cw[1],
        (14, 7): cw[1],
        # y = 8 (billowy underside)
        (7, 8): cw[2],
        (8, 8): cw[1],
        (10, 8): cw[2],
        (11, 8): cw[1],
        (12, 8): cw[1],
        (13, 8): cw[1],
    }
    for (cx, cy) in cloud_pixels:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = cx + dx, cy + dy
            if (nx, ny) not in cloud_pixels:
                put(img, nx, ny, cw[0])
    for (cx, cy), col in cloud_pixels.items():
        put(img, cx, fy := cy, col)

    return img


def draw_iron_nail(
    img: Image.Image,
    pixel_map: dict[tuple[int, int], str],
    shadow_pts: list[tuple[int, int]] | None = None,
    skip_outline_pts: set[tuple[int, int]] | None = None,
) -> None:
    kuro = PALETTE["kuro"]
    asphalt = PALETTE["asphalt"]
    if shadow_pts:
        for sx, sy in shadow_pts:
            put(img, sx, sy, asphalt[1])
    skip = skip_outline_pts or set()
    for (px, py) in pixel_map:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = px + dx, py + dy
            if (nx, ny) not in pixel_map and (nx, ny) not in skip:
                put(img, nx, ny, kuro[0])
    for (px, py), col in pixel_map.items():
        put(img, px, py, col)


def draw_wishbone_magnet() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    red = PALETTE["red"]
    steel = PALETTE["steel"]
    kuro = PALETTE["kuro"]
    ink = PALETTE["ink"]
    asphalt = PALETTE["asphalt"]

    # 1. Ground contact shadow under the side-lying horseshoe magnet
    for x in range(3, 9):
        put(img, x, 23, asphalt[1])
    for x in range(5, 22):
        put(img, x, 24, ink[0] if 8 <= x <= 19 else asphalt[1])
    for x in range(10, 22):
        put(img, x, 11, asphalt[1])

    # 2. Top plane of the big horseshoe magnet lying horizontally on its side (C-shape opening right)
    top_spans = {
        3: [(8, 21)],
        4: [(6, 21)],
        5: [(5, 21)],
        6: [(4, 21)],
        7: [(3, 10)],
        8: [(3, 9)],
        9: [(2, 8)],
        10: [(2, 7)],
        11: [(2, 7)],
        12: [(2, 7)],
        13: [(2, 8)],
        14: [(3, 9)],
        15: [(3, 10)],
        16: [(4, 21)],
        17: [(5, 21)],
        18: [(6, 21)],
        19: [(8, 21)],
    }
    top_cells = {
        (x, y)
        for y, segs in top_spans.items()
        for (xl, xr) in segs
        for x in range(xl, xr + 1)
    }

    # Extrude 3px downward for the 3/4 vertical front face thickness
    extruded = {
        (x, y + dy)
        for (x, y) in top_cells
        for dy in (1, 2, 3)
    }
    wall_cells = extruded - top_cells
    body_cells = top_cells | wall_cells

    # Material-matched 1px outer silhouette outline (red[0] on red body, steel[0] on silver tips)
    for (bx, by) in body_cells:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = bx + dx, by + dy
            if (nx, ny) not in body_cells:
                is_silver = bx >= 17
                put(img, nx, ny, steel[0] if is_silver else red[0])

    # Shade vertical front walls (depth face)
    for (x, y) in wall_cells:
        # Vertical distance below the top plane directly above (x, y)
        depth = 1
        while (x, y - depth) in wall_cells:
            depth += 1
        if x >= 17:
            # Silver tip front wall
            if x == 21:
                col = steel[1]
            elif depth == 1:
                col = steel[3] if x > 17 else steel[2]
            elif depth == 2:
                col = steel[2]
            else:
                col = steel[1]
        else:
            # Red horseshoe front & inner arch walls
            if x == 16:
                col = red[1]
            elif depth == 1:
                col = red[2]
            elif depth == 2:
                col = red[2] if x <= 9 else red[1]
            else:
                col = red[1]
        put(img, x, y, col)

    # Shade flat top plane (top-left lit + front bevel highlight separating top from front wall)
    for (x, y) in top_cells:
        has_front_wall = (x, y + 1) in wall_cells
        has_top_outline = (x, y - 1) not in body_cells
        if x >= 17:
            # Squared silver pole tip top plane
            if x == 21:
                col = steel[4]
            elif has_front_wall or has_top_outline:
                col = steel[6]
            elif (x + y) % 4 == 0:
                col = steel[6]
            elif x == 17:
                col = steel[4]
            else:
                col = steel[5]
        else:
            # Red painted horseshoe top plane
            if x == 16:
                col = red[2]
            elif x <= 8 and 4 <= y <= 9 and (x <= 5 or y <= 5):
                col = red[5]
            elif has_front_wall:
                col = red[4]
            elif has_top_outline and y <= 16:
                col = red[4]
            elif y <= 11 and x <= 12:
                col = red[4]
            else:
                col = red[3]
        put(img, x, y, col)

    # Crisp 3D inner-arch overlap crease where upper inner wall tucks behind lower arm's top plane
    put(img, 7, 12, red[1])
    put(img, 8, 12, red[0])
    put(img, 9, 13, red[0])

    # 3. Small iron nails stuck to the silver tips (kuro ramp)
    # Stuck Nail 1: clinging to upper silver tip, pointing diagonally up-right
    nail_1 = {
        (22, 4): kuro[3],
        (23, 4): kuro[4],
        (24, 4): kuro[4],
        (24, 3): kuro[5],
        (25, 3): kuro[6],
        (26, 2): kuro[7],
        (26, 3): kuro[6],
        (26, 4): kuro[4],
    }
    draw_iron_nail(img, nail_1, skip_outline_pts={(21, 4)})

    # Stuck Nail 2: clinging to upper silver tip's front-right corner, jutting out horizontally
    nail_2 = {
        (22, 8): kuro[3],
        (23, 8): kuro[4],
        (24, 8): kuro[5],
        (25, 8): kuro[5],
        (26, 8): kuro[6],
        (27, 7): kuro[7],
        (27, 8): kuro[6],
        (27, 9): kuro[4],
    }
    draw_iron_nail(img, nail_2, skip_outline_pts={(21, 8)})

    # Stuck Nail 3: clinging to lower silver tip's right end, jutting out horizontally
    nail_3 = {
        (22, 19): kuro[3],
        (23, 19): kuro[4],
        (24, 19): kuro[5],
        (25, 19): kuro[5],
        (26, 19): kuro[6],
        (27, 18): kuro[7],
        (27, 19): kuro[6],
        (27, 20): kuro[4],
    }
    draw_iron_nail(img, nail_3, skip_outline_pts={(21, 19)})

    # 4. Small iron nails scattered on the ground nearby
    # Ground Nail 4: scattered on ground to the mid-right, point pulled toward magnet
    nail_4 = {
        (25, 14): kuro[3],
        (26, 14): kuro[4],
        (27, 14): kuro[5],
        (28, 14): kuro[6],
        (29, 13): kuro[7],
        (29, 14): kuro[6],
        (29, 15): kuro[4],
    }
    draw_iron_nail(img, nail_4, shadow_pts=[(26, 16), (27, 16), (28, 16)])

    # Ground Nail 5: scattered on ground at bottom-right (head on left, point on right)
    nail_5 = {
        (22, 26): kuro[7],
        (22, 27): kuro[6],
        (22, 28): kuro[4],
        (23, 27): kuro[6],
        (24, 27): kuro[5],
        (25, 27): kuro[4],
        (26, 27): kuro[3],
    }
    draw_iron_nail(img, nail_5, shadow_pts=[(23, 29), (24, 29), (25, 29)])

    # Ground Nail 6: scattered on ground in front of magnet (head on right, point on left)
    nail_6 = {
        (10, 28): kuro[3],
        (11, 28): kuro[4],
        (12, 28): kuro[5],
        (13, 28): kuro[6],
        (14, 27): kuro[7],
        (14, 28): kuro[6],
        (14, 29): kuro[4],
    }
    draw_iron_nail(img, nail_6, shadow_pts=[(11, 30), (12, 30), (13, 30)])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Reference ImageDraw per contract availability
    _ = ImageDraw

    sprites = {
        "fa-cloud-inkwell": (draw_cloud_inkwell(), (32, 32)),
        "fa-wishbone-magnet": (draw_wishbone_magnet(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()