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


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(shade) for shades in PALETTE.values() for shade in shades
}


def put(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hline(img: Image.Image, x1: int, x2: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, rgba)


def vline(img: Image.Image, x: int, y1: int, y2: int, rgba: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, rgba)


def rect_fill(
    img: Image.Image, x1: int, y1: int, x2: int, y2: int, rgba: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def draw_ice_hockey_goal() -> Image.Image:
    """48x32 px: Two bent birch poles form a low red hockey goal, with a sagging
    blue cord net behind the crossbar and a chunky black puck resting at the open front."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    def sag_top_y(x: int) -> int:
        t = max(0.0, min(1.0, (x - 10) / 27.0))
        return 3 + int(round(2.4 * math.sin(math.pi * t)))

    def sag_bot_y(x: int) -> int:
        t = max(0.0, min(1.0, (x - 10) / 27.0))
        return 18 + int(round(1.6 * math.sin(math.pi * t)))

    # 1. Ground contact shadows (opaque dark ramp shades)
    for x in range(10, 38):
        by = sag_bot_y(x)
        put(img, x, by + 1, col("pavement", 0))
        if 14 <= x <= 33:
            put(img, x, by + 2, col("pavement", 1))
    # Side skirt & post base contact shadows
    for i in range(6):
        put(img, 7 + (i // 2), 24 - i, col("pavement", 0))
        put(img, 40 - (i // 2), 24 - i, col("pavement", 0))
    hline(img, 5, 9, 26, col("pavement", 0))
    hline(img, 6, 9, 27, col("pavement", 1))
    hline(img, 39, 43, 26, col("pavement", 0))
    hline(img, 39, 42, 27, col("pavement", 1))
    # Puck contact shadow
    hline(img, 20, 27, 29, col("pavement", 0))
    hline(img, 21, 26, 30, col("pavement", 1))
    put(img, 28, 28, col("pavement", 1))

    # 2. Sagging blue cord net - Top Plane (behind/above crossbar, y = sag_top_y..9)
    for x in range(10, 38):
        ty = sag_top_y(x)
        # Sagging back perimeter cord of top net shelf
        put(img, x, ty, col("blue", 0))
        if x < 23:
            put(img, x, ty + 1, col("blue", 5) if x < 17 else col("blue", 4))
        else:
            put(img, x, ty + 1, col("blue", 4) if x < 30 else col("blue", 3))

        sag_shift = ty - 3
        for y in range(ty + 2, 10):
            sy = y - sag_shift
            is_cord = ((x + sy) % 3 == 0) or ((x - sy) % 3 == 0)
            is_shadow = ((x + sy - 1) % 3 == 0) and not is_cord
            if is_cord:
                if x < 19 and y <= ty + 3:
                    put(img, x, y, col("blue", 5))
                elif x < 28:
                    put(img, x, y, col("blue", 4))
                else:
                    put(img, x, y, col("blue", 3))
            elif is_shadow:
                put(img, x, y, col("blue", 1) if y < 9 else col("blue", 0))

    # 3. Sagging blue cord net - Interior Back Wall (visible inside open front mouth)
    for x in range(11, 37):
        by = sag_bot_y(x)
        sag_shift = by - 18
        # Under-crossbar shadow cord
        put(img, x, 13, col("blue", 0))
        for y in range(14, by):
            sy = y - sag_shift
            is_cord = ((x + sy) % 4 == 0) or ((x - sy) % 4 == 0)
            is_shadow = (((x + sy - 1) % 4 == 0) or ((x - sy + 1) % 4 == 0)) and not is_cord
            if is_cord:
                shade = 3 if (x < 22 and y > 14) else (2 if x < 31 else 1)
                put(img, x, y, col("blue", shade))
            elif is_shadow and (x + y) % 2 == 0:
                put(img, x, y, col("blue", 0))

        # Weighted bottom skirt rope of net resting on the ice
        put(img, x, by - 1, col("blue", 2) if x < 25 else col("blue", 1))
        put(img, x, by, col("blue", 0))

    # 4. Left & right side net panels (between front posts and rear bent birch arches)
    for y in range(6, 24):
        # Left side mesh triangle/strip
        lx_min = 6 if y >= 11 else (7 if y >= 8 else 8)
        lx_max = 9 if y < 19 else max(7, 9 - (y - 18) // 2)
        for x in range(lx_min, lx_max + 1):
            if (x + y) % 2 == 0:
                put(img, x, y, col("blue", 4 if y < 12 else 3))
            else:
                put(img, x, y, col("blue", 1))
        # Right side mesh strip (shaded)
        rx_min = 38 if y < 19 else min(40, 38 + (y - 18) // 2)
        rx_max = 41 if y >= 11 else (40 if y >= 8 else 39)
        for x in range(rx_min, rx_max + 1):
            if (x + y) % 2 == 0:
                put(img, x, y, col("blue", 2 if y < 12 else 1))
            else:
                put(img, x, y, col("blue", 0))

    # Left & right bottom side net cords connecting rear base to front posts
    for i in range(7):
        lx = 9 - (i // 3)
        ly = 18 + i
        put(img, lx, ly, col("blue", 2))
        put(img, lx + 1, ly, col("blue", 0))

        rx = 38 + (i // 3)
        ry = 18 + i
        put(img, rx, ry, col("blue", 1))
        put(img, rx - 1, ry, col("blue", 0))

    # 5. Two Bent Birch Poles (creamy white bark with dark lenticel notches forming side/rear bows)
    # Left bent birch pole: curves from front-top corner (7,9) up over apex (10,3) and down to rear base (9,18)
    left_top_arch = [
        (6, 8), (7, 7), (7, 6), (8, 5), (9, 4), (10, 3), (11, 4)
    ]
    for px, py in left_top_arch:
        put(img, px - 1, py, col("wood", 0))
        put(img, px, py - 1, col("wood", 0))
        put(img, px, py, col("cream", 6))
        put(img, px + 1, py, col("cream", 4))
        put(img, px + 2, py, col("wood", 0))
    # Birch bark dark lenticel dashes on left top bow
    put(img, 8, 6, col("wood", 1))
    put(img, 10, 4, col("wood", 1))

    # Left rear descending birch pole limb (visible above & inside open mouth x=9..11)
    for y in range(5, 19):
        bx = 10 if y < 12 else 9
        put(img, bx - 1, y, col("wood", 0))
        put(img, bx, y, col("cream", 5) if y < 15 else col("cream", 4))
        put(img, bx + 1, y, col("cream", 3))
        put(img, bx + 2, y, col("wood", 0))
        if y in (7, 14, 17):
            put(img, bx, y, col("wood", 1))
    hline(img, 8, 11, 19, col("wood", 0))

    # Right bent birch pole: curves from front-top corner (40,9) up over apex (37,3) and down to rear base (38,18)
    right_top_arch = [
        (41, 8), (40, 7), (40, 6), (39, 5), (38, 4), (37, 3), (36, 4)
    ]
    for px, py in right_top_arch:
        put(img, px + 1, py, col("wood", 0))
        put(img, px, py - 1, col("wood", 0))
        put(img, px - 1, py, col("cream", 5))
        put(img, px, py, col("cream", 3))
        put(img, px - 2, py, col("wood", 0))
    put(img, 39, 6, col("wood", 1))
    put(img, 37, 4, col("wood", 1))

    # Right rear descending birch pole limb (visible inside right post x=36..38)
    for y in range(5, 19):
        bx = 37 if y < 12 else 38
        put(img, bx - 2, y, col("wood", 0))
        put(img, bx - 1, y, col("cream", 4) if y < 15 else col("cream", 3))
        put(img, bx, y, col("cream", 2))
        put(img, bx + 1, y, col("wood", 0))
        if y in (7, 15, 17):
            put(img, bx - 1, y, col("wood", 1))
    hline(img, 36, 39, 19, col("wood", 0))

    # 6. Low Red Hockey Goal Front Bent Frame (bent corners, horizontal crossbar, vertical posts)
    # Horizontal red crossbar (x=9..38, y=9..12)
    hline(img, 9, 38, 9, col("red", 0))
    for x in range(9, 39):
        top_c = col("red", 5) if x < 23 else col("red", 4)
        mid_c = col("red", 3) if x < 28 else col("red", 2)
        put(img, x, 10, top_c)
        put(img, x, 11, mid_c)
    hline(img, 9, 38, 12, col("red", 0))
    # Subtle chipped red paint showing birch bark underneath
    put(img, 16, 10, col("cream", 5))
    put(img, 17, 10, col("cream", 4))
    put(img, 31, 11, col("cream", 4))

    # Smoothly bent top-left red corner (x=5..9, y=9..13)
    rect_fill(img, 6, 10, 9, 13, col("red", 3))
    put(img, 7, 9, col("red", 0))
    put(img, 8, 9, col("red", 0))
    put(img, 6, 10, col("red", 0))
    put(img, 5, 11, col("red", 0))
    put(img, 5, 12, col("red", 0))
    put(img, 5, 13, col("red", 0))
    put(img, 7, 10, col("red", 5))
    put(img, 8, 10, col("red", 5))
    put(img, 6, 11, col("red", 5))
    put(img, 7, 11, col("red", 4))
    put(img, 6, 12, col("red", 4))
    put(img, 6, 13, col("red", 4))
    put(img, 9, 13, col("red", 0))
    put(img, 8, 13, col("red", 2))

    # Smoothly bent top-right red corner (x=38..42, y=9..13)
    rect_fill(img, 38, 10, 41, 13, col("red", 2))
    put(img, 39, 9, col("red", 0))
    put(img, 40, 9, col("red", 0))
    put(img, 41, 10, col("red", 0))
    put(img, 42, 11, col("red", 0))
    put(img, 42, 12, col("red", 0))
    put(img, 42, 13, col("red", 0))
    put(img, 39, 10, col("red", 4))
    put(img, 40, 10, col("red", 3))
    put(img, 40, 11, col("red", 3))
    put(img, 41, 11, col("red", 2))
    put(img, 41, 12, col("red", 1))
    put(img, 41, 13, col("red", 1))
    put(img, 38, 13, col("red", 0))
    put(img, 39, 13, col("red", 3))

    # Front-left vertical red post (x=5..8, y=14..25)
    for y in range(14, 25):
        put(img, 5, y, col("red", 0))
        put(img, 6, y, col("red", 4) if y < 21 else col("red", 3))
        put(img, 7, y, col("red", 3) if y < 22 else col("red", 2))
        put(img, 8, y, col("red", 0))
    put(img, 6, 18, col("cream", 5))  # small birch bark chip
    # Exposed birch pole foot & bottom outline
    put(img, 6, 24, col("cream", 5))
    put(img, 7, 24, col("cream", 3))
    hline(img, 5, 8, 25, col("wood", 0))

    # Front-right vertical red post (x=39..42, y=14..25)
    for y in range(14, 25):
        put(img, 39, y, col("red", 0))
        put(img, 40, y, col("red", 3) if y < 20 else col("red", 2))
        put(img, 41, y, col("red", 2) if y < 19 else col("red", 1))
        put(img, 42, y, col("red", 0))
    put(img, 40, 24, col("cream", 4))
    put(img, 41, 24, col("cream", 2))
    hline(img, 39, 42, 25, col("wood", 0))

    # Blue cord lashings binding the bent birch arches to the red goal corners
    for lx, ly in [(8, 9), (9, 10), (7, 10)]:
        put(img, lx, ly, col("blue", 4))
    for rx, ry in [(39, 9), (38, 10), (40, 10)]:
        put(img, rx, ry, col("blue", 3))

    # 7. Chunky black puck resting at the open front (x=19..27, y=24..29)
    hline(img, 21, 25, 24, col("kuro", 0))
    # Top oval face of puck
    put(img, 19, 25, col("kuro", 0))
    put(img, 20, 25, col("kuro", 5))
    put(img, 21, 25, col("kuro", 4))
    put(img, 22, 25, col("kuro", 4))
    put(img, 23, 25, col("kuro", 3))
    put(img, 24, 25, col("kuro", 3))
    put(img, 25, 25, col("kuro", 2))
    put(img, 26, 25, col("kuro", 0))

    put(img, 19, 26, col("kuro", 0))
    put(img, 20, 26, col("kuro", 4))
    hline(img, 21, 23, 26, col("kuro", 3))
    hline(img, 24, 25, 26, col("kuro", 2))
    put(img, 26, 26, col("kuro", 0))

    # Chunky 2px vertical rubber cylinder sidewall + bottom outline
    put(img, 19, 27, col("kuro", 0))
    put(img, 20, 27, col("kuro", 3))
    put(img, 21, 27, col("kuro", 2))
    hline(img, 22, 24, 27, col("kuro", 1))
    put(img, 25, 27, col("kuro", 1))
    put(img, 26, 27, col("kuro", 0))

    put(img, 19, 28, col("kuro", 0))
    put(img, 20, 28, col("kuro", 2))
    hline(img, 21, 25, 28, col("kuro", 1))
    put(img, 26, 28, col("kuro", 0))

    hline(img, 20, 25, 29, col("kuro", 0))

    return img


def draw_winter_tube_sled() -> Image.Image:
    """32x16 px: A squat plum-colored snow tube lies flat with a solid yellow seat
    sunk into its center and two thick hand loops rising at opposite sides."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Soft opaque ground contact shadow
    hline(img, 8, 23, 15, col("pavement", 0))
    hline(img, 6, 7, 15, col("pavement", 1))
    hline(img, 24, 25, 15, col("pavement", 1))
    hline(img, 5, 7, 14, col("pavement", 0))
    hline(img, 24, 26, 14, col("pavement", 0))

    # 2. Squat plum-colored snow tube (3/4 top-down plump torus: top y=3..10, front face y=10..14)
    spans = {
        3: (10, 21),
        4: (7, 24),
        5: (5, 26),
        6: (4, 27),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (4, 27),
        12: (5, 26),
        13: (7, 24),
        14: (9, 22),
    }

    for y, (x1, x2) in spans.items():
        if y in (3, 14):
            hline(img, x1, x2, y, col("pink", 0))
            continue
        put(img, x1, y, col("pink", 0))
        put(img, x2, y, col("pink", 0))
        for x in range(x1 + 1, x2):
            if y == 4:
                c = col("pink", 3) if x < 18 else col("pink", 2)
            elif y <= 9:
                # Top plane of plump inflatable ring
                if x < 11:
                    c = col("pink", 3)
                elif x < 21:
                    c = col("pink", 3) if y <= 6 else col("pink", 2)
                elif x < 25:
                    c = col("pink", 2)
                else:
                    c = col("pink", 1)
            elif y == 10:
                # Front-top crest separating top plane from squat front face
                if x < 14:
                    c = col("pink", 3)
                elif x < 22:
                    c = col("pink", 2)
                else:
                    c = col("pink", 1)
            elif y == 11:
                # Upper front face + heat-welded equator seam detail
                if x < 12:
                    c = col("pink", 2) if x % 2 == 0 else col("pink", 3)
                elif x < 22:
                    c = col("pink", 1) if x % 2 == 0 else col("pink", 2)
                else:
                    c = col("rooftile", 1)
            elif y == 12:
                # Squat lower front face volume
                if x < 13:
                    c = col("pink", 1)
                elif x < 23:
                    c = col("rooftile", 1)
                else:
                    c = col("pink", 0)
            else:  # y == 13
                if x in (x1 + 1, x2 - 1):
                    c = col("pink", 0)
                else:
                    c = col("rooftile", 1)
            put(img, x, y, c)

    # Specular rubber sheen highlights on top-left and front-left plum curvature
    for hx, hy in [(8, 4), (9, 4), (6, 5), (7, 5), (5, 6), (6, 6), (5, 7), (7, 10), (8, 10), (9, 10)]:
        put(img, hx, hy, col("pink", 4))
    # Small inflation valve cap on front-left sidewall
    put(img, 8, 11, col("kuro", 1))
    put(img, 8, 12, col("kuro", 3))

    # 3. Solid yellow seat sunk into center (x=9..22, y=5..9, concave bowl shading)
    # Recessed top inner crease (cast shadow from back-top plum wall)
    hline(img, 11, 16, 5, col("yellow", 0))
    hline(img, 17, 20, 5, col("yellow", 1))

    # Row y=6
    put(img, 9, 6, col("yellow", 0))
    hline(img, 10, 12, 6, col("yellow", 1))
    hline(img, 13, 17, 6, col("yellow", 2))
    hline(img, 18, 21, 6, col("yellow", 3))
    put(img, 22, 6, col("yellow", 0))

    # Row y=7 (concave center seat floor catching top-left light on right/lower slope)
    put(img, 9, 7, col("yellow", 0))
    hline(img, 10, 11, 7, col("yellow", 2))
    hline(img, 12, 14, 7, col("yellow", 3))
    # Center seat seam/dimple
    put(img, 15, 7, col("yellow", 2))
    put(img, 16, 7, col("yellow", 2))
    hline(img, 17, 20, 7, col("yellow", 4))
    put(img, 21, 7, col("yellow", 3))
    put(img, 22, 7, col("yellow", 0))

    # Row y=8
    put(img, 10, 8, col("yellow", 0))
    hline(img, 11, 13, 8, col("yellow", 3))
    hline(img, 14, 19, 8, col("yellow", 4))
    put(img, 17, 8, col("yellow", 5))
    put(img, 18, 8, col("yellow", 5))
    put(img, 20, 8, col("yellow", 3))
    put(img, 21, 8, col("yellow", 0))

    # Row y=9 (front recessed seam behind front plum cushion)
    hline(img, 12, 16, 9, col("yellow", 0))
    hline(img, 17, 19, 9, col("yellow", 1))

    # 4. Two thick hand loops rising at opposite sides (left x=2..7, right x=24..29, y=1..7)
    # Left thick hand loop with clear 2x2 through-hole at x=4..5, y=3..4
    hline(img, 3, 6, 1, col("kuro", 0))
    put(img, 2, 2, col("kuro", 0))
    put(img, 3, 2, col("kuro", 5))
    put(img, 4, 2, col("kuro", 5))
    put(img, 5, 2, col("kuro", 4))
    put(img, 6, 2, col("kuro", 3))
    put(img, 7, 2, col("kuro", 0))

    for ly in (3, 4):
        put(img, 2, ly, col("kuro", 0))
        put(img, 3, ly, col("kuro", 4))
        put(img, 4, ly, (0, 0, 0, 0))  # open loop interior
        put(img, 5, ly, (0, 0, 0, 0))  # open loop interior
        put(img, 6, ly, col("kuro", 3) if ly == 3 else col("kuro", 2))
        put(img, 7, ly, col("kuro", 0))

    put(img, 2, 5, col("kuro", 0))
    put(img, 3, 5, col("kuro", 3))
    put(img, 4, 5, col("kuro", 0))
    put(img, 5, 5, col("kuro", 0))
    put(img, 6, 5, col("kuro", 2))
    put(img, 7, 5, col("kuro", 0))
    # Left handle anchor patch on tube
    hline(img, 3, 6, 6, col("kuro", 2))
    put(img, 3, 6, col("kuro", 0))
    put(img, 7, 6, col("kuro", 0))
    hline(img, 4, 6, 7, col("kuro", 0))

    # Right thick hand loop with clear 2x2 through-hole at x=26..27, y=3..4
    hline(img, 25, 28, 1, col("kuro", 0))
    put(img, 24, 2, col("kuro", 0))
    put(img, 25, 2, col("kuro", 4))
    put(img, 26, 2, col("kuro", 4))
    put(img, 27, 2, col("kuro", 3))
    put(img, 28, 2, col("kuro", 2))
    put(img, 29, 2, col("kuro", 0))

    for ry in (3, 4):
        put(img, 24, ry, col("kuro", 0))
        put(img, 25, ry, col("kuro", 3))
        put(img, 26, ry, (0, 0, 0, 0))  # open loop interior
        put(img, 27, ry, (0, 0, 0, 0))  # open loop interior
        put(img, 28, ry, col("kuro", 2) if ry == 3 else col("kuro", 1))
        put(img, 29, ry, col("kuro", 0))

    put(img, 24, 5, col("kuro", 0))
    put(img, 25, 5, col("kuro", 2))
    put(img, 26, 5, col("kuro", 0))
    put(img, 27, 5, col("kuro", 0))
    put(img, 28, 5, col("kuro", 1))
    put(img, 29, 5, col("kuro", 0))
    # Right handle anchor patch on tube
    hline(img, 25, 28, 6, col("kuro", 1))
    put(img, 24, 6, col("kuro", 0))
    put(img, 28, 6, col("kuro", 0))
    hline(img, 25, 27, 7, col("kuro", 0))

    return img


def draw_mitten_cookie_sled() -> Image.Image:
    """32x16 px: A mitten-shaped gingerbread slab rests on two peppermint runners,
    with a thumb jutting sideways and white icing ridges across the cuff."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    def pep_color(x: int, y: int, tone: str) -> tuple[int, int, int, int]:
        """Diagonal red-and-white peppermint candy-cane stripe colors."""
        is_white = (((x - y) // 2) % 2) == 0
        if is_white:
            if tone == "outline":
                return col("white", 0)
            if tone == "bright":
                return col("white", 6)
            if tone == "mid":
                return col("white", 4)
            return col("white", 2)
        else:
            if tone == "outline":
                return col("red", 0)
            if tone == "bright":
                return col("red", 4)
            if tone == "mid":
                return col("red", 3)
            return col("red", 1)

    # 1. Opaque ground contact shadow beneath runners
    hline(img, 5, 28, 14, col("pavement", 0))
    hline(img, 7, 26, 15, col("pavement", 0))
    put(img, 4, 14, col("pavement", 1))
    put(img, 29, 14, col("pavement", 1))
    put(img, 6, 15, col("pavement", 1))
    put(img, 27, 15, col("pavement", 1))
    hline(img, 28, 30, 10, col("pavement", 0))

    # 2. Far (second) peppermint runner peeking behind front nose curl & back cuff tail
    # Far front candy-cane curl (x=4..7, y=2..6)
    put(img, 5, 2, pep_color(5, 2, "outline"))
    put(img, 6, 2, pep_color(6, 2, "outline"))
    put(img, 4, 3, pep_color(4, 3, "outline"))
    put(img, 5, 3, pep_color(5, 3, "mid"))
    put(img, 6, 3, pep_color(6, 3, "mid"))
    put(img, 7, 3, pep_color(7, 3, "outline"))
    for fy in (4, 5, 6):
        put(img, 4, fy, pep_color(4, fy, "outline"))
        put(img, 5, fy, pep_color(5, fy, "mid"))
        put(img, 6, fy, pep_color(6, fy, "dark"))
        if fy == 4:
            put(img, 7, fy, pep_color(7, fy, "outline"))

    # Far rear runner tail peeking behind right cuff (x=27..30, y=7..9)
    for fx in range(27, 30):
        put(img, fx, 7, pep_color(fx, 7, "outline"))
        put(img, fx, 8, pep_color(fx, 8, "mid"))
        put(img, fx, 9, pep_color(fx, 9, "outline"))
    put(img, 30, 8, pep_color(30, 8, "outline"))

    # 3. Mitten-shaped gingerbread slab (top plane y=4..8 + sideways thumb y=1..4, front crust y=9..11)
    # Thumb jutting sideways from upper palm (x=12..19, y=1..4) with open notch at x=10..12
    hline(img, 13, 16, 1, col("floorwood", 0))
    put(img, 12, 2, col("floorwood", 0))
    hline(img, 13, 15, 2, col("floorwood", 5))
    hline(img, 16, 17, 2, col("floorwood", 4))
    put(img, 18, 2, col("floorwood", 0))

    put(img, 12, 3, col("floorwood", 0))
    hline(img, 13, 15, 3, col("floorwood", 4))
    hline(img, 16, 18, 3, col("floorwood", 3))
    put(img, 19, 3, col("floorwood", 0))

    # Thumb front crust overhang at notch (x=12..14, y=4) + base joining palm (x=15..19, y=4)
    put(img, 12, 4, col("floorwood", 0))
    put(img, 13, 4, col("floorwood", 1))
    put(img, 14, 4, col("floorwood", 0))
    hline(img, 15, 19, 4, col("floorwood", 3))
    put(img, 20, 4, col("floorwood", 0))

    # Main mitten fingers, palm & cuff top plane
    hline(img, 8, 10, 4, col("floorwood", 0))

    # Row y=5 (deep thumb-finger notch at x=11..13)
    put(img, 7, 5, col("floorwood", 0))
    hline(img, 8, 10, 5, col("floorwood", 5))
    hline(img, 11, 13, 5, col("floorwood", 0))
    hline(img, 14, 16, 5, col("floorwood", 4))
    hline(img, 17, 26, 5, col("floorwood", 3))
    put(img, 27, 5, col("floorwood", 0))

    # Rows y=6..8 (flat baked gingerbread top surface)
    for gy in (6, 7, 8):
        put(img, 6, gy, col("floorwood", 0))
        for gx in range(7, 27):
            if gx < 10 and gy <= 7:
                c = col("floorwood", 5)
            elif gx < 15:
                c = col("floorwood", 4)
            else:
                c = col("floorwood", 3)
            put(img, gx, gy, c)
        put(img, 27, gy, col("floorwood", 0))

    # Baked gingerbread spice/crumb texture speckles on top slab
    put(img, 10, 7, col("floorwood", 2))
    put(img, 13, 8, col("floorwood", 5))
    put(img, 16, 6, col("floorwood", 4))
    put(img, 18, 7, col("floorwood", 2))

    # Thick gingerbread front face (y=9..11: bevel lip + vertical baked crust + dark bottom outline)
    put(img, 6, 9, col("floorwood", 0))
    hline(img, 7, 14, 9, col("floorwood", 4))
    hline(img, 15, 26, 9, col("floorwood", 3))
    put(img, 27, 9, col("floorwood", 0))

    put(img, 7, 10, col("floorwood", 0))
    hline(img, 8, 15, 10, col("floorwood", 2))
    hline(img, 16, 26, 10, col("floorwood", 1))
    put(img, 27, 10, col("floorwood", 0))

    hline(img, 8, 26, 11, col("floorwood", 0))

    # 4. White icing ridges across the cuff (3 raised piped ribs at x=21..26 wrapping over front edge)
    for rx in (21, 23, 25):
        # Scalloped raised top crest
        put(img, rx, 3, col("white", 0))
        put(img, rx, 4, col("white", 6))
        put(img, rx + 1, 4, col("white", 1) if rx < 25 else col("white", 0))
        # Puffy ridge across cuff top plane
        for ry in range(5, 9):
            put(img, rx, ry, col("white", 6) if ry < 7 else col("white", 5))
            put(img, rx + 1, ry, col("white", 2) if rx < 25 else col("white", 1))
        # Ridge draping down over front cookie thickness
        put(img, rx, 9, col("white", 5))
        put(img, rx + 1, 9, col("white", 1))
        put(img, rx, 10, col("white", 3))
        put(img, rx + 1, 10, col("white", 0))
    put(img, 20, 4, col("floorwood", 0))

    # 5. Front (near) peppermint runner with front-left candy-cane curl (x=2..29, y=7..14)
    # Front horizontal runner stick (x=5..28, y=12..14)
    for rx in range(5, 29):
        put(img, rx, 12, pep_color(rx, 12, "bright"))
        put(img, rx, 13, pep_color(rx, 13, "mid"))
        put(img, rx, 14, pep_color(rx, 14, "outline"))
    put(img, 29, 12, pep_color(29, 12, "outline"))
    put(img, 29, 13, pep_color(29, 13, "outline"))

    # Curved front-left candy-cane hook curling upward (x=2..5, y=7..13)
    put(img, 4, 13, pep_color(4, 13, "outline"))
    put(img, 3, 12, pep_color(3, 12, "outline"))
    put(img, 4, 12, pep_color(4, 12, "mid"))

    for cy in (9, 10, 11):
        put(img, 2, cy, pep_color(2, cy, "outline"))
        put(img, 3, cy, pep_color(3, cy, "bright"))
        put(img, 4, cy, pep_color(4, cy, "mid"))
        put(img, 5, cy, pep_color(5, cy, "outline"))

    # Top of front candy-cane curl (y=7..8)
    put(img, 3, 7, pep_color(3, 7, "outline"))
    put(img, 4, 7, pep_color(4, 7, "outline"))
    put(img, 2, 8, pep_color(2, 8, "outline"))
    put(img, 3, 8, pep_color(3, 8, "bright"))
    put(img, 4, 8, pep_color(4, 8, "bright"))
    put(img, 5, 8, pep_color(5, 8, "outline"))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ice-hockey-goal", (48, 32), draw_ice_hockey_goal()),
        ("fa-winter-tube-sled", (32, 16), draw_winter_tube_sled()),
        ("fa-mitten-cookie-sled", (32, 16), draw_mitten_cookie_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()