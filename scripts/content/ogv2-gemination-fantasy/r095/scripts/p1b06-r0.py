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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE.values() for c in cols}


def pset(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        pset(img, x, y, color)


def point_in_poly(px: float, py: float, poly: list[tuple[float, float]]) -> bool:
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def is_mask_border(mask: set[tuple[int, int]], x: int, y: int, w: int, h: int) -> bool:
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: illegal RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_overturned_copper_helmet_lamp() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = RAMP["kuro"]
    stone = RAMP["stone"]
    copper = RAMP["orange"]
    yellow = RAMP["yellow"]
    darkwood = RAMP["darkwood"]
    straw = RAMP["straw"]
    red = RAMP["red"]
    white = RAMP["white"]

    # 1. Ground contact shadow (strictly opaque dark ramp shades)
    hline(img, 1, 30, 14, kuro[1])
    hline(img, 3, 28, 14, kuro[0])
    hline(img, 2, 29, 15, kuro[1])
    hline(img, 4, 27, 15, kuro[0])

    # 2. Left stone (x=1..8, y=6..14)
    left_stone_rows = {
        6: (3, 6),
        7: (2, 7),
        8: (1, 8),
        9: (1, 8),
        10: (1, 8),
        11: (1, 8),
        12: (1, 8),
        13: (2, 8),
        14: (3, 6),
    }
    left_mask = {
        (x, y) for y, (x1, x2) in left_stone_rows.items() for x in range(x1, x2 + 1)
    }
    for x, y in left_mask:
        if is_mask_border(left_mask, x, y, w, h):
            pset(img, x, y, stone[0])
        elif y <= 8:
            # 3/4 top plane
            c = stone[5] if x <= 4 else stone[4]
            if (x, y) == (3, 8):
                c = stone[6]
            pset(img, x, y, c)
        elif y == 9:
            pset(img, x, y, stone[4] if x <= 4 else stone[3])
        else:
            # Rocky front face
            if x <= 3 and y <= 11:
                c = stone[3]
            elif x <= 5 and y <= 11:
                c = stone[2]
            else:
                c = stone[1]
            if (x, y) in ((4, 10), (5, 11)):
                c = stone[1]
            pset(img, x, y, c)

    # 3. Right stone (x=23..30, y=5..14)
    right_stone_rows = {
        5: (25, 28),
        6: (24, 29),
        7: (23, 30),
        8: (23, 30),
        9: (23, 30),
        10: (23, 30),
        11: (23, 30),
        12: (23, 30),
        13: (23, 29),
        14: (25, 28),
    }
    right_mask = {
        (x, y) for y, (x1, x2) in right_stone_rows.items() for x in range(x1, x2 + 1)
    }
    for x, y in right_mask:
        if is_mask_border(right_mask, x, y, w, h):
            pset(img, x, y, stone[0])
        elif y <= 8:
            # 3/4 top plane lit from top-left
            if x <= 25:
                c = stone[5]
            elif x <= 27:
                c = stone[4]
            else:
                c = stone[3]
            if (x, y) == (25, 7):
                c = stone[6]
            pset(img, x, y, c)
        elif y == 9:
            pset(img, x, y, stone[4] if x <= 26 else stone[2])
        else:
            # Front/right faceted rock face
            if x <= 25 and y <= 11:
                c = stone[3]
            elif x <= 27 and y <= 12:
                c = stone[2]
            else:
                c = stone[1]
            if (x, y) in ((26, 10), (27, 11)):
                c = stone[1]
            pset(img, x, y, c)

    # 4. Overturned copper guard helmet bowl (wedged between the two stones)
    bowl_rows = {
        8: (7, 24),
        9: (7, 24),
        10: (7, 24),
        11: (8, 23),
        12: (9, 22),
        13: (10, 21),
        14: (12, 19),
    }
    bowl_mask = {
        (x, y) for y, (x1, x2) in bowl_rows.items() for x in range(x1, x2 + 1)
    }
    for x, y in bowl_mask:
        if is_mask_border(bowl_mask, x, y, w, h):
            pset(img, x, y, copper[0])
        else:
            if x <= 11:
                c = copper[4] if y <= 11 else copper[3]
            elif x <= 16:
                c = copper[3] if y <= 11 else copper[2]
            elif x <= 19:
                c = copper[2] if y <= 11 else copper[1]
            else:
                c = copper[1]
            if (x, y) in ((9, 10), (10, 10), (10, 11)):
                c = copper[5]
            if (x, y) == (21, 11):
                c = copper[2]
            pset(img, x, y, c)

    # 5. Wide upturned copper brim (3/4 top ellipse holding oil)
    brim_rows = {
        3: (10, 21),
        4: (7, 24),
        5: (5, 26),
        6: (5, 26),
        7: (5, 26),
        8: (7, 24),
        9: (10, 21),
    }
    brim_mask = {
        (x, y) for y, (x1, x2) in brim_rows.items() for x in range(x1, x2 + 1)
    }
    for x, y in brim_mask:
        if is_mask_border(brim_mask, x, y, w, h):
            pset(img, x, y, copper[0])
        else:
            # Top-left lit wide metallic brim
            if x <= 12 and y <= 7:
                c = copper[4]
            elif x <= 17 and y <= 7:
                c = copper[3]
            elif x <= 21:
                c = copper[2]
            else:
                c = copper[1] if y >= 6 else copper[2]
            if (x, y) in ((8, 4), (9, 4), (7, 5), (6, 6), (8, 7), (11, 8)):
                c = copper[5]
            pset(img, x, y, c)

    # Guard helmet rivet details on wide brim & cheek seam
    for rx, ry in ((7, 6), (24, 6), (11, 12), (20, 12)):
        pset(img, rx, ry, copper[4] if rx < 16 else copper[3])

    # 6. Pool of oil inside upturned helmet cavity
    hline(img, 10, 21, 4, copper[1])
    oil_rows = {
        5: (9, 22),
        6: (8, 23),
        7: (9, 22),
        8: (11, 20),
    }
    for y, (x1, x2) in oil_rows.items():
        for x in range(x1, x2 + 1):
            dist_flame = math.hypot(x - 15.5, (y - 7.0) * 1.4)
            if x in (x1, x2) and y <= 6:
                c = darkwood[1]
            elif dist_flame < 2.8:
                c = yellow[3]
            elif dist_flame < 4.5:
                c = yellow[2]
            elif dist_flame < 6.2:
                c = yellow[1]
            else:
                c = yellow[0]
            pset(img, x, y, c)
    # Oil surface firelight shimmer pixels
    for sx, sy in ((12, 6), (13, 7), (18, 7), (19, 6)):
        pset(img, sx, sy, yellow[4])

    # 7. Projecting nose guard at front of wide brim
    for y in range(8, 13):
        pset(img, 13, y, copper[0])
        pset(img, 18, y, copper[0])
    hline(img, 14, 17, 13, copper[0])
    # Fire-lit nasal trough & front bevel
    draw.rectangle([14, 9, 17, 12], fill=copper[3])
    pset(img, 14, 10, copper[4])
    pset(img, 15, 10, copper[5])
    pset(img, 16, 10, copper[4])
    pset(img, 14, 11, copper[4])
    pset(img, 15, 11, copper[4])
    pset(img, 17, 11, copper[2])
    pset(img, 14, 12, copper[3])
    pset(img, 15, 12, copper[4])
    pset(img, 16, 12, copper[2])
    pset(img, 17, 12, copper[1])

    # 8. Single wick & burning flame at the projecting nose guard
    pset(img, 15, 9, darkwood[1])
    pset(img, 16, 9, straw[0])
    pset(img, 15, 8, straw[2])

    flame_pixels = {
        # Outer warm outline where flame meets transparent space (copper[0] = #4a2028)
        (15, 0): copper[0],
        (14, 1): copper[0],
        (15, 1): copper[3],
        (16, 1): copper[0],
        (14, 2): copper[0],
        (15, 2): yellow[4],
        (16, 2): red[3],
        (17, 2): copper[0],
        # Lower flame overlapping brim & oil pool
        (13, 3): copper[0],
        (14, 3): red[3],
        (15, 3): yellow[4],
        (16, 3): copper[3],
        (17, 3): copper[0],
        (13, 4): red[2],
        (14, 4): copper[3],
        (15, 4): yellow[5],
        (16, 4): yellow[4],
        (17, 4): red[3],
        (13, 5): red[3],
        (14, 5): yellow[4],
        (15, 5): yellow[5],
        (16, 5): yellow[5],
        (17, 5): copper[3],
        (18, 5): red[2],
        (13, 6): copper[2],
        (14, 6): yellow[4],
        (15, 6): white[6],
        (16, 6): yellow[5],
        (17, 6): yellow[4],
        (18, 6): red[3],
        (14, 7): copper[3],
        (15, 7): yellow[5],
        (16, 7): white[6],
        (17, 7): copper[3],
        (14, 8): copper[3],
        (16, 8): yellow[4],
        (17, 8): copper[2],
    }
    for (fx, fy), col in flame_pixels.items():
        pset(img, fx, fy, col)

    return img


def draw_buried_giant_handbell() -> Image.Image:
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    kuro = RAMP["kuro"]
    ink = RAMP["ink"]
    slate = RAMP["kawara"]
    brass = RAMP["yellow"]
    wood = RAMP["wood"]
    darkwood = RAMP["darkwood"]
    soil = RAMP["soil"]
    steel = RAMP["steel"]

    # 1. Contact shadow & buried earth base
    for y in range(25, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 14.2
            dy = (y - 27.5) / 3.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                pset(img, x, y, kuro[0] if d2 < 0.72 else kuro[1])

    soil_mask: set[tuple[int, int]] = set()
    for y in range(24, 30):
        for x in range(4, 28):
            dx = (x - 15.0) / 11.8
            dy = (y - 26.8) / 2.7
            if dx * dx + dy * dy <= 1.0:
                soil_mask.add((x, y))
    for x, y in soil_mask:
        if is_mask_border(soil_mask, x, y, w, h):
            pset(img, x, y, soil[0])
        else:
            c = soil[2] if y <= 26 else soil[1]
            if (x + y) % 5 == 0:
                c = soil[3]
            pset(img, x, y, c)

    # 2. Fat wooden handle rising diagonally at the rear (crown -> top-right)
    ax, ay = 18.2, 9.8
    bx, by = 27.0, 2.8
    vx, vy = bx - ax, by - ay
    vlen2 = vx * vx + vy * vy
    vlen = math.sqrt(vlen2)
    nx_u, ny_u = vy / vlen, -vx / vlen  # points toward top-left (-ny_u.. wait: check sign)
    # Check top-left direction: vx > 0, vy < 0 => (-vy, vx) = (+, +) bottom-right; (vy, -vx) = (-, -) top-left!

    handle_mask: set[tuple[int, int]] = set()
    handle_info: dict[tuple[int, int], tuple[float, float]] = {}
    for y in range(1, 14):
        for x in range(15, 31):
            px, py = x - ax, y - ay
            t = max(0.0, min(1.0, (px * vx + py * vy) / vlen2))
            proj_x = ax + t * vx
            proj_y = ay + t * vy
            dist = math.hypot(x - proj_x, y - proj_y)
            # Fat turned handle profile: narrow neck, fat swollen belly, groove, bulbous pommel
            if t < 0.22:
                rad = 2.2 + t * 2.5
            elif t < 0.68:
                rad = 2.75 + 0.85 * math.sin((t - 0.22) / 0.46 * math.pi)
            elif t < 0.80:
                rad = 2.75
            else:
                rad = 3.25
            if dist <= rad:
                handle_mask.add((x, y))
                perp = (x - proj_x) * nx_u + (y - proj_y) * ny_u  # >0 is top-left!
                handle_info[(x, y)] = (t, perp)

    for x, y in handle_mask:
        if is_mask_border(handle_mask, x, y, w, h):
            pset(img, x, y, wood[0])
        else:
            t, perp = handle_info[(x, y)]
            groove = 0.72 <= t <= 0.79
            if perp > 1.35:
                idx = 6 if not groove else 4
            elif perp > 0.35:
                idx = 5 if not groove else 3
            elif perp > -0.75:
                idx = 4 if not groove else 2
            elif perp > -1.75:
                idx = 2
            else:
                idx = 1
            pset(img, x, y, wood[idx])

    # 3. Left and right slate rocks (main boulders flanking the giant bell)
    left_rock_poly = [
        (1.0, 13.0), (5.5, 9.0), (10.5, 11.0), (10.5, 25.0),
        (7.0, 27.5), (2.0, 26.5), (1.0, 21.0),
    ]
    left_top_poly = [
        (1.5, 13.5), (5.5, 9.5), (10.0, 11.5), (9.0, 15.8), (2.2, 16.5),
    ]
    left_rock_mask = {
        (x, y)
        for y in range(8, 29)
        for x in range(1, 12)
        if point_in_poly(x + 0.1, y + 0.1, left_rock_poly)
    }
    for x, y in left_rock_mask:
        if is_mask_border(left_rock_mask, x, y, w, h):
            pset(img, x, y, slate[0])
        elif point_in_poly(x + 0.1, y + 0.1, left_top_poly):
            c = slate[5] if x <= 6 else slate[4]
            if y <= 12 and x <= 6:
                c = slate[6]
            pset(img, x, y, c)
        else:
            # Layered slate front face
            if y in (18, 22, 25):
                c = slate[1]
            elif x <= 4:
                c = slate[3] if y < 22 else slate[2]
            else:
                c = slate[2] if y < 23 else slate[1]
            if y == 16:
                c = slate[4]
            pset(img, x, y, c)

    right_rock_poly = [
        (21.0, 14.0), (26.0, 12.0), (30.5, 14.8), (30.5, 25.5),
        (27.5, 28.0), (21.5, 27.0),
    ]
    right_top_poly = [
        (21.5, 14.2), (26.0, 12.5), (30.0, 15.0), (28.8, 18.5), (21.8, 18.2),
    ]
    right_rock_mask = {
        (x, y)
        for y in range(11, 29)
        for x in range(20, 31)
        if point_in_poly(x + 0.1, y + 0.1, right_rock_poly)
    }
    for x, y in right_rock_mask:
        if is_mask_border(right_rock_mask, x, y, w, h):
            pset(img, x, y, slate[0])
        elif point_in_poly(x + 0.1, y + 0.1, right_top_poly):
            if x <= 25 and y <= 15:
                c = slate[5]
            elif x <= 27:
                c = slate[4]
            else:
                c = slate[3]
            if (x, y) in ((24, 13), (25, 13), (23, 14)):
                c = slate[6]
            pset(img, x, y, c)
        else:
            if y in (20, 23, 26):
                c = slate[1]
            elif x <= 25:
                c = slate[3] if y < 22 else slate[2]
            else:
                c = slate[2] if y < 21 else slate[1]
            pset(img, x, y, c)

    # 4. Giant sideways brass handbell body + forward-facing flared mouth
    # Swept elliptical cross-sections from rear crown ferrule to wide flared mouth
    bell_mask: set[tuple[int, int]] = set()
    pixel_s: dict[tuple[int, int], tuple[float, float]] = {}

    # Brass ferrule ring connecting crown to wooden handle
    for y in range(6, 14):
        for x in range(15, 23):
            dx = (x - 18.6) / 2.9
            dy = (y - 9.6) / 2.5
            if dx * dx + dy * dy <= 1.0:
                bell_mask.add((x, y))
                pixel_s[(x, y)] = (-0.1, dx * 0.75 + dy * 0.35)

    steps = 48
    for i in range(steps + 1):
        s = i / steps
        cx = 17.8 + (14.0 - 17.8) * s
        cy = 10.2 + (21.6 - 10.2) * s
        flare = 0.50 + 0.24 * s + 0.26 * (s ** 3.2)
        rx = 9.3 * flare
        ry = 6.7 * flare
        for y in range(4, 30):
            for x in range(4, 26):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    bell_mask.add((x, y))
                    u = dx * 0.80 + dy * 0.32
                    # Keep most forward slice s so front moldings & flared rim overwrite rear
                    pixel_s[(x, y)] = (s, u)

    for x, y in bell_mask:
        if is_mask_border(bell_mask, x, y, w, h):
            pset(img, x, y, brass[0])
        else:
            s, u = pixel_s[(x, y)]
            if u < -0.74:
                idx = 3
            elif u < -0.44:
                idx = 5
            elif u < -0.10:
                idx = 4
            elif u < 0.28:
                idx = 3
            elif u < 0.62:
                idx = 2
            else:
                idx = 1

            # Decorative raised brass molding rings around bell shoulder & waist
            if 0.25 <= s <= 0.31 or 0.58 <= s <= 0.64:
                idx = min(5, idx + 1)
            elif 0.31 < s <= 0.35 or 0.64 < s <= 0.68:
                idx = max(1, idx - 1)

            pset(img, x, y, brass[idx])

    # 5. Distinct rolled brass flared mouth rim & dark hollow interior facing forward
    mouth_cx, mouth_cy = 14.0, 21.8
    outer_rx, outer_ry = 9.2, 6.6
    inner_rx, inner_ry = 6.9, 4.6

    # Accentuate upper-front flared lip ring so mouth plane pops from barrel
    for y in range(14, 29):
        for x in range(4, 25):
            od = ((x - mouth_cx) / outer_rx) ** 2 + ((y - mouth_cy) / outer_ry) ** 2
            id2 = ((x - mouth_cx) / (inner_rx + 0.9)) ** 2 + ((y - (mouth_cy + 0.3)) / (inner_ry + 0.8)) ** 2
            if od <= 1.0 and id2 > 1.0 and (x, y) in bell_mask and not is_mask_border(bell_mask, x, y, w, h):
                angle_light = ((x - mouth_cx) / outer_rx) * 0.72 + ((y - mouth_cy) / outer_ry) * 0.52
                if od > 0.82 and y < 18:
                    # Crease between bell waist and upturned flared lip
                    pset(img, x, y, brass[2] if x < 15 else brass[1])
                elif angle_light < -0.35:
                    pset(img, x, y, brass[5])
                elif angle_light < 0.10:
                    pset(img, x, y, brass[4])
                elif angle_light < 0.48:
                    pset(img, x, y, brass[3])
                else:
                    pset(img, x, y, brass[2] if angle_light < 0.78 else brass[1])

    # Dark flared mouth interior cavity
    hollow_mask: set[tuple[int, int]] = set()
    for y in range(16, 28):
        for x in range(6, 23):
            hd = ((x - mouth_cx) / inner_rx) ** 2 + ((y - (mouth_cy + 0.35)) / inner_ry) ** 2
            if hd <= 1.0:
                hollow_mask.add((x, y))

    for x, y in hollow_mask:
        if is_mask_border(hollow_mask, x, y, w, h):
            pset(img, x, y, brass[0])
        else:
            rel_y = (y - (mouth_cy + 0.35)) / inner_ry
            rel_x = (x - mouth_cx) / inner_rx
            if rel_y < 0.15 and rel_x < 0.45:
                c = kuro[0]
            elif rel_y < 0.48:
                c = ink[0] if rel_x < 0.3 else darkwood[1]
            elif rel_y < 0.75:
                c = darkwood[2]
            else:
                c = brass[0] if rel_x < 0.2 else brass[1]
            pset(img, x, y, c)

    # Heavy clapper rod & round clapper ball resting inside the dark mouth
    pset(img, 16, 19, steel[1])
    pset(img, 15, 20, steel[2])
    pset(img, 15, 21, steel[3])
    clapper_mask = {
        (x, y)
        for y in range(21, 26)
        for x in range(11, 16)
        if ((x - 13.2) / 2.2) ** 2 + ((y - 23.2) / 2.1) ** 2 <= 1.0
    }
    for x, y in clapper_mask:
        if is_mask_border(clapper_mask, x, y, w, h):
            pset(img, x, y, brass[0])
        else:
            c = brass[3] if (x <= 13 and y <= 23) else brass[2]
            if (x, y) == (12, 22):
                c = brass[4]
            pset(img, x, y, c)

    # 6. Foreground slate rock toes & earth clumps wedging/burying the lower flanks
    fg_left_rock = {(x, y) for y in range(23, 29) for x in range(2, 8) if (x - 2) + (28 - y) <= 8 and y >= 23 + max(0, x - 5)}
    for x, y in fg_left_rock:
        if is_mask_border(fg_left_rock, x, y, w, h):
            pset(img, x, y, slate[0])
        elif y == 24:
            pset(img, x, y, slate[5] if x <= 4 else slate[4])
        else:
            pset(img, x, y, slate[3] if x <= 4 else slate[2])

    fg_right_rock = {(x, y) for y in range(23, 29) for x in range(21, 28) if (27 - x) + (28 - y) <= 9 and y >= 23 + max(0, 23 - x)}
    for x, y in fg_right_rock:
        if is_mask_border(fg_right_rock, x, y, w, h):
            pset(img, x, y, slate[0])
        elif y == 24:
            pset(img, x, y, slate[4] if x <= 24 else slate[3])
        else:
            pset(img, x, y, slate[2] if x <= 24 else slate[1])

    # Small buried dirt tufts overlapping the lower rim corners
    for tuft_cx in (8.5, 19.5):
        tuft_mask = {
            (x, y)
            for y in range(26, 30)
            for x in range(5, 24)
            if ((x - tuft_cx) / 2.6) ** 2 + ((y - 28.0) / 1.7) ** 2 <= 1.0
        }
        for x, y in tuft_mask:
            if is_mask_border(tuft_mask, x, y, w, h):
                pset(img, x, y, soil[0])
            else:
                pset(img, x, y, soil[3] if y == 27 else soil[2])

    return img


def draw_tunnelers_slate_lunchbox() -> Image.Image:
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    kuro = RAMP["kuro"]
    copper = RAMP["orange"]
    slate = RAMP["kawara"]
    leather = RAMP["wood"]
    steel = RAMP["steel"]

    # 1. Soft opaque contact shadow under the oval copper lunchbox
    for y in range(13, 16):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.8
            dy = (y - 13.8) / 2.1
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                pset(img, x, y, kuro[0] if d2 < 0.72 else kuro[1])

    # 2. Low oval copper lunchbox body (x=4..27, y=7..14, inset beneath x=2..29 slate lid)
    copper_rows = {
        8: (4, 27),
        9: (4, 27),
        10: (4, 27),
        11: (4, 27),
        12: (5, 26),
        13: (7, 24),
        14: (10, 21),
    }
    copper_mask = {
        (x, y) for y, (x1, x2) in copper_rows.items() for x in range(x1, x2 + 1)
    }
    for x, y in copper_mask:
        if is_mask_border(copper_mask, x, y, w, h):
            pset(img, x, y, copper[0])
        else:
            # Cylindrical top-left lit copper shading
            if x == 5:
                c = copper[3]
            elif x <= 10:
                c = copper[4] if y <= 11 else copper[3]
            elif x <= 19:
                c = copper[3] if y <= 12 else copper[2]
            elif x <= 24:
                c = copper[2] if y <= 11 else copper[1]
            else:
                c = copper[1]
            # Specular highlight & bounce light on oval copper wall
            if x in (8, 9) and y in (10, 11):
                c = copper[5]
            if x == 25 and y in (10, 11):
                c = copper[2]
            pset(img, x, y, c)

    # Subtle copper rivet accents flanking front center
    pset(img, 10, 11, copper[5])
    pset(img, 21, 11, copper[3])

    # 3. Overhanging oval slate lid (x=2..29, top plane y=2..7 + overhanging front edge y=6..9)
    top_rows = {
        2: (8, 23),
        3: (4, 27),
        4: (2, 29),
        5: (2, 29),
        6: (4, 27),
        7: (8, 23),
    }
    lid_mask: set[tuple[int, int]] = set()
    top_mask: set[tuple[int, int]] = set()
    for y, (x1, x2) in top_rows.items():
        for x in range(x1, x2 + 1):
            top_mask.add((x, y))
            lid_mask.add((x, y))
            # Extrude 2px thick overhanging slate slab downward
            lid_mask.add((x, y + 1))
            lid_mask.add((x, y + 2))

    # Cast 1px overhang shadow onto the copper body directly below the slate lid
    for x in range(5, 27):
        lid_bottom_y = max(y for (lx, y) in lid_mask if lx == x)
        sy = lid_bottom_y + 1
        if (x, sy) in copper_mask and not is_mask_border(copper_mask, x, sy, w, h):
            pset(img, x, sy, copper[1] if x <= 15 else copper[0])

    for x, y in lid_mask:
        if is_mask_border(lid_mask, x, y, w, h):
            pset(img, x, y, slate[0])
        elif (x, y) in top_mask:
            # 3/4 oval slate top plane
            if x <= 12 and y <= 5:
                c = slate[5]
            elif x <= 20:
                c = slate[4]
            elif x <= 25:
                c = slate[3]
            else:
                c = slate[2]
            # Crisp front-left top bevel & natural split-slate cleavage highlights
            if (y == 6 and 5 <= x <= 11) or (y == 3 and 6 <= x <= 11) or (x == 4 and y in (4, 5)):
                c = slate[6]
            elif (x, y) in ((18, 6), (19, 6), (22, 5)):
                c = slate[3]
            pset(img, x, y, c)
        else:
            # Vertical overhanging front thickness of the slate lid
            if x <= 11:
                c = slate[3]
            elif x <= 21:
                c = slate[2]
            else:
                c = slate[1]
            pset(img, x, y, c)

    # 4. Wide leather carry loop laid across the top of the slate lid
    # Left & right riveted anchor tabs + wide 4px strap arching across y=1..4 with slate peeking inside loop at y=5..6
    loop_mask: set[tuple[int, int]] = set()
    # Left anchor pad (x=7..10, y=4..6) and right anchor pad (x=21..24, y=4..6)
    for y in range(4, 7):
        for x in range(7, 11):
            loop_mask.add((x, y))
        for x in range(21, 25):
            loop_mask.add((x, y))
    # Wide arched carry strap laid across the top (y=1..4)
    strap_rows = {
        1: (11, 20),
        2: (9, 22),
        3: (8, 23),
        4: (7, 24),
    }
    for y, (x1, x2) in strap_rows.items():
        for x in range(x1, x2 + 1):
            loop_mask.add((x, y))

    for x, y in loop_mask:
        if is_mask_border(loop_mask, x, y, w, h):
            pset(img, x, y, leather[0])
        else:
            if y == 2:
                c = leather[6] if x <= 15 else leather[5]
            elif y == 3:
                c = leather[5] if x <= 14 else (leather[4] if x <= 19 else leather[3])
            else:
                c = leather[4] if x <= 12 else leather[3]
            pset(img, x, y, c)

    # Steel rivets securing the wide leather carry loop to the slate lid
    pset(img, 8, 5, steel[6])
    pset(img, 9, 5, leather[2])
    pset(img, 23, 5, steel[5])
    pset(img, 22, 5, leather[2])

    # 5. Square latch on the front center (6x6 px at x=13..18, y=7..12)
    for y in range(7, 13):
        for x in range(13, 19):
            if x in (13, 18) or y in (7, 12):
                pset(img, x, y, steel[0])
            elif y == 8:
                c = steel[6] if x <= 15 else (steel[5] if x == 16 else steel[4])
                pset(img, x, y, c)
            elif y == 9:
                # Hinge seam across lid overhang
                c = steel[4] if x <= 15 else steel[3]
                pset(img, x, y, c)
            elif y == 10:
                if x in (15, 16):
                    # Central square catch slot
                    pset(img, x, y, steel[1])
                else:
                    pset(img, x, y, steel[5] if x == 14 else steel[3])
            elif y == 11:
                c = steel[4] if x == 14 else (steel[3] if x in (15, 16) else steel[2])
                pset(img, x, y, c)

    # Subtle 1px contact shadow directly beneath the square latch on the copper front
    hline(img, 14, 17, 13, copper[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-overturned-copper-helmet-lamp", (32, 16), draw_overturned_copper_helmet_lamp()),
        ("fa-buried-giant-handbell", (32, 32), draw_buried_giant_handbell()),
        ("fa-tunnelers-slate-lunchbox", (32, 16), draw_tunnelers_slate_lunchbox()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()