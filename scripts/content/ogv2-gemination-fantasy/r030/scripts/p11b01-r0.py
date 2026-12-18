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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def paint_map(img: Image.Image, pixels: dict[tuple[int, int], tuple[int, int, int, int]]) -> None:
    for (x, y), col in pixels.items():
        put(img, x, y, col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_spiral_orange_peel() -> Image.Image:
    random.seed(101)
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ink = PAL["ink"]
    tile = PAL["tile"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    white = PAL["white"]
    foliage = PAL["foliage"]

    # 1. Soft opaque contact shadow beneath the small plate (shifted slightly down-right)
    for y in range(6, h):
        for x in range(2, w):
            d = ((x - 16.2) / 14.2) ** 2 + ((y - 10.6) / 4.7) ** 2
            if d <= 1.0:
                put(img, x, y, ink[1] if d > 0.82 else ink[0])

    # 2. Small blue-grey glazed ceramic plate in 3/4 top-down perspective
    # Lower/front plate rim thickness (base ellipse shifted down by 1.1px)
    base_mask = set()
    for y in range(4, h):
        for x in range(1, w - 1):
            if ((x - 15.5) / 14.6) ** 2 + ((y - 9.6) / 4.7) ** 2 <= 1.0:
                base_mask.add((x, y))

    top_mask = set()
    for y in range(3, h):
        for x in range(1, w - 1):
            if ((x - 15.5) / 14.6) ** 2 + ((y - 8.5) / 4.6) ** 2 <= 1.0:
                top_mask.add((x, y))

    for (x, y) in base_mask:
        is_edge = any((x + dx, y + dy) not in base_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, tile[0])
        else:
            put(img, x, y, tile[2] if x < 15 else tile[1])

    for (x, y) in top_mask:
        is_top_edge = any((x + dx, y + dy) not in top_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        well_d = ((x - 15.5) / 11.6) ** 2 + ((y - 8.7) / 3.3) ** 2
        if is_top_edge:
            # Front lip sits above the vertical base rim; back/upper edge is outer contour
            if (x, y + 1) in base_mask and y >= 9:
                put(img, x, y, tile[6] if x < 14 else (tile[5] if x < 23 else tile[4]))
            else:
                put(img, x, y, tile[1] if (x + y * 2 < 27) else tile[0])
        elif well_d > 1.0:
            # Raised rim plane of plate
            if x + y * 2 < 28:
                put(img, x, y, tile[6])
            elif x + y * 2 < 36:
                put(img, x, y, tile[5])
            else:
                put(img, x, y, tile[4])
        else:
            # Recessed inner well of plate with top-left step shadow
            step_d = ((x - 16.2) / 11.4) ** 2 + ((y - 9.2) / 3.2) ** 2
            if step_d > 0.96 and (x < 22 and y < 9):
                put(img, x, y, tile[3])
            else:
                put(img, x, y, tile[5] if (x > 16 and y > 8) else tile[4])

    # Contact shadows cast onto plate well by the whole orange and the spiral peel
    for y in range(6, 13):
        for x in range(4, 28):
            if (x, y) in top_mask:
                if ((x - 9.2) / 5.5) ** 2 + ((y - 10.2) / 2.2) ** 2 <= 1.0:
                    put(img, x, y, tile[1] if y >= 10 else tile[2])
                elif 15 <= x <= 27 and 6 <= y <= 12:
                    if ((x - 21.0) / 6.2) ** 2 + ((y - 9.2) / 2.8) ** 2 <= 1.0:
                        put(img, x, y, tile[2])

    # 3. Whole partially-peeled orange on the left of the plate (x=3..13, y=1..11)
    orange_mask = set()
    for y in range(1, 12):
        for x in range(3, 14):
            if ((x - 8.0) / 5.3) ** 2 + ((y - 6.0) / 5.2) ** 2 <= 1.0:
                orange_mask.add((x, y))

    # Define exposed peeled window on the right/front half of the whole orange
    peeled_window = set()
    for (x, y) in orange_mask:
        if (y == 3 and x >= 9) or (y in (4, 8) and x >= 8) or (y in (5, 6, 7) and x >= 7) or (y == 9 and x >= 10):
            peeled_window.add((x, y))

    for (x, y) in orange_mask:
        is_outer = any((x + dx, y + dy) not in orange_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if (x, y) in peeled_window:
            if is_outer:
                # Outline exposed pale segments with darkest shade of yellow/cream ramp
                put(img, x, y, yellow[0])
            else:
                # 3 distinct curved pale citrus segments separated by 2 curved meridians
                if x == 9 or x == 11:
                    put(img, x, y, cream[2] if y >= 6 else yellow[3])
                elif x <= 8:
                    put(img, x, y, cream[6] if y <= 5 else (yellow[5] if y == 6 else cream[5]))
                elif x == 10:
                    put(img, x, y, cream[6] if y <= 5 else (yellow[5] if y == 6 else cream[4]))
                else:
                    put(img, x, y, cream[4] if y <= 6 else cream[3])
        else:
            # Check if pixel sits right along the cut border next to the peeled segments (white pith rim)
            touches_peeled = any((x + dx, y + dy) in peeled_window for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if touches_peeled and not is_outer:
                put(img, x, y, white[6] if y <= 7 else cream[5])
            elif is_outer:
                put(img, x, y, orange[1] if (x <= 6 and y <= 4) else orange[0])
            else:
                # Lit spherical orange peel shading from top-left with subtle dimple texture
                dist_hl = math.hypot(x - 5.2, y - 3.6)
                if dist_hl < 1.7:
                    put(img, x, y, orange[5])
                elif dist_hl < 3.4:
                    put(img, x, y, orange[3] if (x == 5 and y == 5) else orange[4])
                elif dist_hl < 5.2:
                    put(img, x, y, orange[2] if (x == 6 and y == 8) else orange[3])
                else:
                    put(img, x, y, orange[2] if y <= 9 else orange[1])

    # Crisp white pith transitions at upper/lower cut corners
    put(img, 8, 3, white[6])
    put(img, 7, 4, white[6])
    put(img, 6, 5, white[6])
    put(img, 6, 6, white[6])
    put(img, 6, 7, cream[5])
    put(img, 7, 8, cream[5])
    put(img, 8, 9, cream[5])
    put(img, 9, 9, cream[4])

    # Small green calyx & leaf at crown of the orange
    leaf_pixels = {
        (8, 1): foliage[0],
        (9, 1): foliage[4],
        (10, 1): foliage[5],
        (11, 1): foliage[1],
        (8, 2): foliage[2],
        (9, 2): foliage[3],
        (10, 2): foliage[4],
    }
    paint_map(img, leaf_pixels)

    # 4. Long continuous spiral strip of orange peel unwinding from the orange onto the plate
    # Cast shadow under the lifted inner pith end first
    for sx in range(20, 25):
        put(img, sx, 9, tile[1])

    spiral_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    # Back sweep of Turn 1 across upper-right plate (x=17..25, y=3..6)
    for x in range(17, 26):
        spiral_pixels[(x, 3)] = orange[0]
    for x in range(17, 25):
        spiral_pixels[(x, 4)] = orange[4] if x <= 21 else orange[3]
        spiral_pixels[(x, 5)] = white[5] if 18 <= x <= 21 else cream[5]
    for x in range(18, 25):
        spiral_pixels[(x, 6)] = orange[0]

    # Right outer turn connecting front strip up into back sweep (x=25..28, y=4..11)
    right_turn = {
        (26, 4): orange[0], (25, 4): orange[3],
        (27, 5): orange[0], (26, 5): orange[3], (25, 5): cream[5],
        (28, 6): orange[0], (27, 6): orange[3], (26, 6): cream[5], (25, 6): orange[0],
        (28, 7): orange[0], (27, 7): orange[3], (26, 7): cream[5], (25, 7): orange[0],
        (28, 8): orange[0], (27, 8): orange[3], (26, 8): cream[5], (25, 8): orange[0],
        (28, 9): orange[0], (27, 9): orange[2], (26, 9): cream[4], (25, 9): orange[0],
        (27, 10): orange[0], (26, 10): orange[2], (25, 10): cream[4],
        (26, 11): orange[0], (25, 11): orange[2],
    }
    spiral_pixels.update(right_turn)

    # Left bend of Turn 2 + inner coil + lifted end with white pith facing forward (x=15..24, y=5..9)
    inner_turn = {
        (16, 4): orange[0],
        (16, 5): orange[4], (15, 5): orange[0], (17, 5): cream[5],
        (15, 6): orange[0], (16, 6): orange[5], (17, 6): cream[5],
        (15, 7): orange[0], (16, 7): orange[4], (17, 7): cream[5], (18, 7): orange[0],
        (15, 8): orange[0], (16, 8): orange[4], (17, 8): orange[4], (18, 8): cream[5],
        (19, 8): white[6], (20, 8): white[6],
        (16, 9): orange[0], (17, 9): orange[0], (18, 9): orange[0], (19, 9): orange[0], (20, 9): orange[0],
        # Lifted inner end (x=21..24, y=6..8) showing white pith facing forward
        (20, 7): orange[0], (21, 6): orange[0], (22, 6): orange[0], (23, 6): orange[0],
        (21, 7): orange[4], (22, 7): white[6], (23, 7): white[6], (24, 7): orange[0],
        (21, 8): white[6], (22, 8): cream[5], (23, 8): orange[4], (24, 8): orange[0],
        (21, 9): orange[0], (22, 9): orange[0], (23, 9): orange[0],
    }
    spiral_pixels.update(inner_turn)

    # Front outgoing strip attached directly to the bottom peel of the orange (x=7..25, y=10..12)
    spiral_pixels[(7, 10)] = orange[2]
    spiral_pixels[(8, 10)] = orange[3]
    spiral_pixels[(9, 10)] = orange[4]
    spiral_pixels[(10, 10)] = cream[5]
    spiral_pixels[(7, 11)] = orange[0]
    spiral_pixels[(8, 11)] = orange[0]
    spiral_pixels[(9, 11)] = orange[2]
    spiral_pixels[(10, 11)] = orange[3]
    spiral_pixels[(9, 12)] = orange[0]
    spiral_pixels[(10, 12)] = orange[0]

    for x in range(11, 25):
        # Upper cut edge showing pale/white inner pith
        if x in (12, 13, 15, 16, 17, 19, 20):
            spiral_pixels[(x, 10)] = white[6]
        elif x <= 22:
            spiral_pixels[(x, 10)] = cream[5]
        else:
            spiral_pixels[(x, 10)] = cream[4]
        # Thick bright orange outer rind below pith
        if x <= 18:
            spiral_pixels[(x, 11)] = orange[3] if x in (14, 18) else orange[4]
        else:
            spiral_pixels[(x, 11)] = orange[3]
        # Crisp dark orange outline along bottom resting on plate
        spiral_pixels[(x, 12)] = orange[0]
    spiral_pixels[(25, 12)] = orange[0]

    paint_map(img, spiral_pixels)
    return img


def draw_honey_dipper_crock() -> Image.Image:
    random.seed(202)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    _ = ImageDraw.Draw(img)

    ink = PAL["ink"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    floorwood = PAL["floorwood"]
    white = PAL["white"]

    # 1. Ground contact shadow beneath the squat clay honey pot
    for y in range(26, 31):
        for x in range(4, 28):
            d = ((x - 15.8) / 11.2) ** 2 + ((y - 28.6) / 2.2) ** 2
            if d <= 1.0:
                put(img, x, y, ink[1] if d > 0.78 else ink[0])

    # 2. Squat yellow-glazed clay honey pot body (x=3..27, y=13..29)
    rx_by_y = {
        13: 9.5,
        14: 10.3,
        15: 11.2,
        16: 11.8,
        17: 12.1,
        18: 12.3,
        19: 12.3,
        20: 12.3,
        21: 12.2,
        22: 12.0,
        23: 11.6,
        24: 11.0,
        25: 10.2,
        26: 9.2,
        27: 7.8,
        28: 5.8,
        29: 3.3,
    }
    belly_mask = set()
    for y, rx in rx_by_y.items():
        for x in range(w):
            if abs(x - 15.0) <= rx:
                belly_mask.add((x, y))

    for (x, y) in belly_mask:
        is_outline = any((x + dx, y + dy) not in belly_mask for dx, dy in ((-1, 0), (1, 0), (0, 1)))
        if is_outline:
            put(img, x, y, yellow[0])
            continue

        rx = rx_by_y[y]
        nx = (x - 15.0) / rx
        ny = (y - 20.0) / 9.0
        # Smooth 3/4 top-left lit bulbous clay shading
        light_dist = math.hypot((nx + 0.44) * 1.15, (ny + 0.22) * 0.95)

        if light_dist < 0.46:
            col = yellow[4]
        elif light_dist < 0.92:
            # Reflected slightly warmer clay tone right inside far-left outline
            col = yellow[3]
        elif light_dist < 1.32:
            col = yellow[3] if ((x + y) % 2 == 0 and light_dist < 1.02) else yellow[2]
        else:
            col = yellow[2] if ((x + y) % 2 == 0 and light_dist < 1.44) else yellow[1]

        put(img, x, y, col)

    # Glossy ceramic highlight on upper-left belly
    glaze_gleam = [
        (7, 17), (8, 17),
        (7, 18), (8, 18),
        (7, 19), (8, 19),
        (7, 20),
        (8, 22),
    ]
    for gx, gy in glaze_gleam:
        put(img, gx, gy, yellow[5])

    # Overhang shadow directly beneath the thick rolled dark rim
    for y in range(13, 18):
        for x in range(4, 27):
            if (x, y) in belly_mask:
                if ((x - 15.0) / 10.8) ** 2 + ((y - 12.5) / 4.6) ** 2 <= 1.0:
                    put(img, x, y, yellow[1] if x < 19 else yellow[0])

    # 3. Rolled dark-glazed rim around the wide open top (y=6..16, ~42% top plane visibility)
    rim_top = set()
    rim_all = set()
    for y in range(5, 18):
        for x in range(3, 28):
            in_top = ((x - 15.0) / 10.6) ** 2 + ((y - 10.3) / 4.4) ** 2 <= 1.0
            in_low = ((x - 15.0) / 10.6) ** 2 + ((y - 11.5) / 4.5) ** 2 <= 1.0
            if in_top:
                rim_top.add((x, y))
            if in_top or in_low:
                rim_all.add((x, y))

    for (x, y) in rim_all:
        is_rim_edge = any((x + dx, y + dy) not in rim_all for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_rim_edge:
            put(img, x, y, wood[0])
        elif (x, y) not in rim_top:
            # Front thickness of the dark brown glazed rim
            if x < 12:
                put(img, x, y, floorwood[1])
            elif x < 19:
                put(img, x, y, wood[2])
            else:
                put(img, x, y, wood[1])
        else:
            # Top rounded ridge of the dark glazed rim
            if x + y < 22:
                put(img, x, y, floorwood[2])
            elif x < 18:
                put(img, x, y, wood[3])
            else:
                put(img, x, y, wood[2])

    # Small glazed sheen on top-left lip of dark rim
    for hx, hy in ((8, 7), (9, 7), (10, 7), (7, 8)):
        put(img, hx, hy, yellow[2] if hx in (7, 10) else yellow[3])

    # 4. Wide open mouth seen from above, full to the brim with golden honey
    mouth_mask = set()
    for y in range(6, 15):
        for x in range(6, 25):
            if ((x - 15.0) / 8.5) ** 2 + ((y - 10.4) / 3.2) ** 2 <= 1.0:
                mouth_mask.add((x, y))

    for (x, y) in mouth_mask:
        is_mouth_top = (x, y - 1) not in mouth_mask
        if is_mouth_top:
            put(img, x, y, wood[0])
        elif (x, y - 2) not in mouth_mask and y <= 8:
            # 1px inner back rim wall above the brimming golden honey surface
            put(img, x, y, wood[1] if x >= 14 else wood[2])
        else:
            # Rich golden honey pool filling the open mouth
            hd = ((x - 14.2) / 7.5) ** 2 + ((y - 11.2) / 2.4) ** 2
            if (x, y - 2) not in mouth_mask and x < 14:
                put(img, x, y, orange[2])
            elif hd < 0.25:
                put(img, x, y, yellow[4])
            elif hd < 0.58:
                put(img, x, y, orange[5] if x < 16 else orange[4])
            elif hd < 0.88:
                put(img, x, y, orange[4] if y >= 11 else orange[3])
            else:
                put(img, x, y, orange[3] if y >= 11 else orange[2])

    # Concentric glossy liquid highlights on the golden honey pool
    put(img, 10, 11, yellow[5])
    put(img, 11, 11, white[6])
    put(img, 12, 11, yellow[5])
    put(img, 9, 10, orange[5])
    put(img, 10, 10, yellow[4])

    # Contact shadow of leaning dipper shaft on upper-right rim
    for sx, sy in ((22, 8), (23, 8), (24, 8), (22, 9), (23, 9)):
        if (sx, sy) in rim_all:
            put(img, sx, sy, wood[0])

    # 5. Broad ribbed wooden honey dipper leaning diagonally out of the open honey pot (up-right)
    ax, ay = 14.4, 11.2
    bx, by = 29.2, 1.8
    dx_v, dy_v = bx - ax, by - ay
    length = math.hypot(dx_v, dy_v)
    ux, uy = dx_v / length, dy_v / length
    # Unit normal pointing toward top-left light source
    nx_v, ny_v = -0.539, -0.842

    rib_centers = (1.1, 2.9, 4.7, 6.5)
    groove_centers = (2.0, 3.8, 5.6)

    dipper_mask: dict[tuple[int, int], tuple[float, float, bool]] = {}
    for y in range(0, 16):
        for x in range(11, 32):
            rx_p, ry_p = x - ax, y - ay
            t = rx_p * ux + ry_p * uy
            s = rx_p * nx_v + ry_p * ny_v
            if t < 0.1 or t > 17.4:
                continue

            # Submerge bottom-left tip cleanly into the open honey pool
            if t < 1.8 and y >= 12:
                continue
            if t < 1.0 and y >= 11 and x <= 14:
                continue

            is_groove = False
            if t <= 7.5:
                # Broad ribbed barrel head
                barrel_u = (t - 3.8) / 3.9
                r_max = 3.55 * math.sqrt(max(0.28, 1.0 - 0.55 * barrel_u * barrel_u))
                min_g = min(abs(t - gc) for gc in groove_centers)
                if min_g < 0.46:
                    r_max -= 0.65
                    is_groove = True
            elif t <= 15.1:
                # Turned wooden handle shaft leaning out past the rim
                r_max = 1.38
            else:
                # Turned ball knob at end of handle
                ku = (t - 16.25) / 1.18
                r_max = 1.95 * math.sqrt(max(0.0, 1.0 - ku * ku))

            if abs(s) <= r_max:
                dipper_mask[(x, y)] = (t, s / max(0.5, r_max), is_groove)

    for (x, y), (t, sn, is_groove) in dipper_mask.items():
        is_edge = any((x + ox, y + oy) not in dipper_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        # Bottom immersion border sits directly in golden honey rather than dark wood outline
        in_honey_border = (y >= 11 and x <= 18 and (x, y + 1) not in dipper_mask)
        if in_honey_border:
            put(img, x, y, yellow[4] if x <= 15 else orange[4])
        elif is_edge:
            put(img, x, y, cedar[0])
        elif is_groove:
            # Deep dark ribs between the stacked wooden discs
            put(img, x, y, cedar[2] if sn > 0.25 else (cedar[1] if sn > -0.2 else cedar[0]))
        else:
            # Cylindrical top-left lit cedar wood shading on discs, shaft, and end knob
            if sn > 0.42:
                col = cedar[6] if (t < 7.5 or t > 15.2) else cedar[5]
            elif sn > 0.0:
                col = cedar[5] if t < 7.5 else cedar[4]
            elif sn > -0.45:
                col = cedar[4] if t < 7.5 else cedar[3]
            else:
                col = cedar[2]
            # Confirm nearest rib crest gets bright top-left highlight
            if t <= 7.5 and min(abs(t - rc) for rc in rib_centers) < 0.45 and sn > 0.2:
                col = cedar[6]
            put(img, x, y, col)

    # Honey clinging and trailing from the lower side of the ribbed dipper back into the pool
    dipper_honey = {
        (14, 11): yellow[5],
        (15, 11): orange[5],
        (16, 11): orange[4],
        (17, 11): orange[5],
        (18, 10): orange[4],
        (18, 11): orange[5],
        (18, 12): orange[4],
        (19, 10): orange[3],
        (19, 11): orange[4],
    }
    paint_map(img, dipper_honey)

    # 6. Thick amber honey drips crossing the dark rim on ONE side only (right-front x=19..24)
    side_drips = {
        # Thick honey cresting over the dark right-front rim
        (19, 12): orange[4], (20, 12): orange[5], (21, 12): orange[4], (22, 12): orange[4], (23, 12): orange[3],
        (19, 13): orange[4], (20, 13): yellow[5], (21, 13): orange[4], (22, 13): orange[4], (23, 13): orange[3], (24, 13): orange[1],
        (19, 14): orange[4], (20, 14): orange[5], (21, 14): orange[3], (22, 14): orange[4], (23, 14): orange[3], (24, 14): orange[1],
        (19, 15): orange[4], (20, 15): orange[4], (21, 15): orange[2], (22, 15): orange[4], (23, 15): orange[3], (24, 15): orange[1],
        # Shorter secondary bead on far right (x=22..24, y=16..18)
        (22, 16): yellow[5], (23, 16): orange[4], (24, 16): orange[1],
        (22, 17): orange[3], (23, 17): orange[3], (24, 17): orange[1],
        (22, 18): orange[2], (23, 18): orange[1],
        # Main thick teardrop drip flowing down right side only (x=19..22, y=16..23)
        (19, 16): orange[3], (20, 16): orange[4], (21, 16): orange[2],
        (20, 17): orange[4], (21, 17): orange[2],
        (20, 18): orange[4], (21, 18): orange[3], (22, 18): orange[1],
        (19, 19): orange[4], (20, 19): orange[4], (21, 19): orange[3], (22, 19): orange[1],
        (19, 20): orange[5], (20, 20): orange[4], (21, 20): orange[3], (22, 20): orange[1],
        (19, 21): white[6],  (20, 21): orange[4], (21, 21): orange[2], (22, 21): yellow[1],
        (19, 22): orange[3], (20, 22): orange[3], (21, 22): orange[1], (22, 22): yellow[1],
        (19, 23): orange[2], (20, 23): orange[1], (21, 23): yellow[1],
    }
    paint_map(img, side_drips)
    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-spiral-orange-peel", (32, 16), draw_spiral_orange_peel()),
        ("fa-honey-dipper-crock", (32, 32), draw_honey_dipper_crock()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()