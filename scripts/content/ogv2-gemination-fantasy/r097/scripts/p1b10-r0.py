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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = PAL[ramp][idx]
    return (r, g, b, 255)


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hline(img: Image.Image, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, c)


def vline(img: Image.Image, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, c)


def cubic_bezier(p0, p1, p2, p3, t: float) -> tuple[float, float]:
    u = 1.0 - t
    x = (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0]
    y = (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]
    return (x, y)


def draw_curved_cucumber(
    img: Image.Image,
    p0: tuple[float, float],
    p1: tuple[float, float],
    p2: tuple[float, float],
    p3: tuple[float, float],
    radius: float,
    basket_mask: set[tuple[int, int]],
) -> None:
    samples = [cubic_bezier(p0, p1, p2, p3, i / 160.0) for i in range(161)]
    body_pixels: dict[tuple[int, int], tuple[float, float, float, float]] = {}

    for y in range(img.height):
        for x in range(img.width):
            cx_p, cy_p = x + 0.5, y + 0.5
            best_d = 999.0
            best_dx, best_dy, best_t = 0.0, 0.0, 0.0
            for idx, (sx, sy) in enumerate(samples):
                dx = cx_p - sx
                dy = cy_p - sy
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    best_dx = dx
                    best_dy = dy
                    best_t = idx / 160.0
            r_here = radius * (0.94 + 0.08 * math.sin(best_t * math.pi))
            if best_d <= r_here:
                body_pixels[(x, y)] = (best_d, r_here, best_dx, best_dy)

    # Cast contact shadow onto basket where the cucumber drapes over the rim/wall
    for (x, y) in body_pixels:
        for sx, sy in ((x + 1, y + 1), (x, y + 1)):
            if (sx, sy) not in body_pixels and (sx, sy) in basket_mask:
                px(img, sx, sy, col("wood", 0))

    # Render cucumber outline and top-left shaded cylindrical volume
    for (x, y), (d, r_here, dx, dy) in body_pixels.items():
        has_empty_neighbor = any(
            (x + ox, y + oy) not in body_pixels for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if has_empty_neighbor or d >= r_here - 0.72:
            px(img, x, y, col("foliage", 0))
            continue

        # Normalized offset relative to tube center; top-left light vector (-0.707, -0.707)
        nx = dx / max(r_here, 0.01)
        ny = dy / max(r_here, 0.01)
        light = -(nx * 0.72 + ny * 0.69)

        if light > 0.30:
            c = col("foliage", 5)
            if (x * 3 + y * 5) % 7 == 0:
                c = col("foliage", 6)
        elif light > -0.05:
            c = col("foliage", 4) if (x + y) % 3 != 0 else col("green", 3)
        elif light > -0.38:
            c = col("foliage", 3)
        else:
            c = col("foliage", 2) if light > -0.62 else col("foliage", 1)
        px(img, x, y, c)


def make_cucumber_ribbon_basket() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the shallow wicker basket
    for y in range(26, 31):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.2
            ny = (y - 28.6) / 2.1
            d = nx * nx + ny * ny
            if d <= 0.62:
                px(img, x, y, col("ink", 0))
            elif d <= 1.0:
                px(img, x, y, col("ink", 1))

    # 2. Shallow wicker basket back rim & dark interior bed (3/4 top plane)
    for y in range(13, 23):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.6
            ny = (y - 17.5) / 4.4
            d = math.hypot(nx, ny)
            if d <= 1.02:
                if d >= 0.88:
                    c = col("cedar", 0) if x < 18 and y < 17 else col("wood", 0)
                elif d >= 0.69:
                    weave = (x + y) % 3
                    if x < 12:
                        c = col("cedar", 5 if weave == 0 else (4 if weave == 1 else 3))
                    elif x < 20:
                        c = col("cedar", 4 if weave == 0 else (3 if weave == 1 else 2))
                    else:
                        c = col("cedar", 3 if weave == 0 else (2 if weave == 1 else 1))
                else:
                    c = col("wood", 1 if (y < 16 or (x + y) % 2 == 0) else 2)
                px(img, x, y, c)

    # 3. Tall central wicker handle arching cleanly above the basket bed (x=11..20, y=2..14)
    # Left handle post
    for y in range(5, 15):
        px(img, 11, y, col("cedar", 0))
        px(img, 12, y, col("cedar", 5 if y % 2 == 0 else 4))
        px(img, 13, y, col("cedar", 1 if y < 13 else 2))
    # Right handle post
    for y in range(5, 15):
        px(img, 18, y, col("cedar", 0))
        px(img, 19, y, col("cedar", 4 if y % 2 == 0 else 3))
        px(img, 20, y, col("wood", 0))
    # Top braided arch of handle
    hline(img, 13, 18, 2, col("cedar", 0))
    px(img, 12, 3, col("cedar", 0))
    px(img, 13, 3, col("cedar", 6))
    px(img, 14, 3, col("cedar", 5))
    px(img, 15, 3, col("straw", 5))
    px(img, 16, 3, col("straw", 4))
    px(img, 17, 3, col("cedar", 4))
    px(img, 18, 3, col("cedar", 3))
    px(img, 19, 3, col("wood", 0))

    px(img, 11, 4, col("cedar", 0))
    px(img, 12, 4, col("cedar", 5))
    px(img, 13, 4, col("cedar", 4))
    px(img, 14, 4, col("cedar", 0))
    px(img, 15, 4, col("straw", 3))
    px(img, 16, 4, col("straw", 2))
    px(img, 17, 4, col("cedar", 0))
    px(img, 18, 4, col("cedar", 3))
    px(img, 19, 4, col("cedar", 2))
    px(img, 20, 4, col("wood", 0))

    # Decorative ribbon/raffia knot accent on the handle apex
    px(img, 15, 2, col("red", 1))
    px(img, 16, 2, col("red", 1))
    px(img, 14, 3, col("red", 4))
    px(img, 15, 3, col("red", 5))
    px(img, 16, 3, col("red", 3))
    px(img, 17, 3, col("red", 2))
    px(img, 15, 4, col("red", 2))
    px(img, 16, 4, col("red", 1))
    px(img, 14, 5, col("red", 3))
    px(img, 17, 5, col("red", 2))

    # 4. Three straight cucumbers nestled inside the basket below the tall handle
    straight_specs = [
        (8, 23, 13, True),   # Back straight cucumber (y=13..16)
        (7, 24, 16, False),  # Middle straight cucumber (y=16..19)
        (8, 23, 19, True),   # Front straight cucumber (y=19..22)
    ]
    for x1, x2, y_top, tip_right in straight_specs:
        hline(img, x1 + 1, x2 - 1, y_top, col("foliage", 0))
        hline(img, x1 + 1, x2 - 1, y_top + 3, col("foliage", 0))
        px(img, x1, y_top + 1, col("foliage", 0))
        px(img, x1, y_top + 2, col("foliage", 0))
        px(img, x2, y_top + 1, col("foliage", 0))
        px(img, x2, y_top + 2, col("foliage", 0))

        for x in range(x1 + 1, x2):
            rel = (x - x1) / float(x2 - x1)
            c_top = col("foliage", 5 if rel < 0.68 else 4)
            if (x - x1) in (3, 7, 11, 14):
                c_top = col("foliage", 6)
            c_bot = col("foliage", 3 if rel < 0.62 else 2)
            if (x + y_top) % 4 == 0 and rel < 0.65:
                c_bot = col("green", 3)
            px(img, x, y_top + 1, c_top)
            px(img, x, y_top + 2, c_bot)

        if tip_right:
            px(img, x2 - 1, y_top + 1, col("straw", 4))
        else:
            px(img, x1 + 1, y_top + 1, col("straw", 4))

    # 5. Shallow wicker basket front braided rim & woven front face (y=17..29)
    basket_mask: set[tuple[int, int]] = set()
    for x in range(3, 29):
        nx = (x - 15.5) / 12.6
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_rim = int(round(17.5 + 4.3 * arc))
        arc_bot = math.sqrt(max(0.0, 1.0 - min(1.0, abs(nx) * 1.05) ** 2))
        y_bot = int(round(21.2 + 7.6 * arc_bot))
        if y_bot < y_rim + 1:
            y_bot = y_rim + 1

        for y in range(y_rim, y_bot + 1):
            basket_mask.add((x, y))
            if x in (3, 28) or y == y_bot:
                px(img, x, y, col("wood", 0) if (x > 16 or y == y_bot) else col("cedar", 0))
            elif y == y_rim:
                px(img, x, y, col("cedar", 0) if x < 17 else col("wood", 0))
            elif y == y_rim + 1:
                # Rolled braided front rim
                twist = (x % 3)
                if x < 12:
                    c = col("cedar", 6 if twist == 0 else 5)
                elif x < 20:
                    c = col("cedar", 5 if twist == 0 else 4)
                else:
                    c = col("cedar", 3 if twist == 0 else 2)
                px(img, x, y, c)
            else:
                # Woven wicker front face with depth shading & checkerboard reed texture
                row_idx = y - (y_rim + 2)
                reed_hi = ((x // 2) + row_idx) % 2 == 0
                depth_dark = 1 if y >= y_bot - 1 else 0
                if x < 11:
                    shade = (5 if reed_hi else 3) - depth_dark
                elif x < 19:
                    shade = (4 if reed_hi else 2) - depth_dark
                else:
                    shade = (3 if reed_hi else 1) - depth_dark
                shade = max(1, min(6, shade))
                if (y - y_rim) % 2 == 0 and (x + row_idx * 2) % 4 == 0:
                    px(img, x, y, col("wood", 2 if x > 18 else 3))
                else:
                    px(img, x, y, col("cedar", shade))

    # 6. Two long cucumbers curving over opposite sides of the basket, blunt ends framing handle
    draw_curved_cucumber(
        img,
        p0=(8.3, 5.8),
        p1=(2.6, 8.2),
        p2=(1.6, 16.5),
        p3=(4.8, 23.6),
        radius=2.25,
        basket_mask=basket_mask,
    )
    draw_curved_cucumber(
        img,
        p0=(22.7, 5.8),
        p1=(28.4, 8.2),
        p2=(29.4, 16.5),
        p3=(26.2, 23.6),
        radius=2.25,
        basket_mask=basket_mask,
    )

    # Accentuate the blunt ends framing the tall central handle & overhanging tips
    px(img, 9, 5, col("straw", 4))
    px(img, 8, 5, col("foliage", 6))
    px(img, 22, 5, col("straw", 4))
    px(img, 22, 6, col("foliage", 5))
    px(img, 4, 24, col("straw", 3))
    px(img, 26, 24, col("straw", 2))

    # Silence unused draw variable check while keeping ImageDraw available
    _ = draw
    return img


def draw_mitten(
    img: Image.Image,
    x0: int,
    y0: int,
    thumb_left: bool,
    board_top_mask: set[tuple[int, int]],
) -> set[tuple[int, int]]:
    """Draws a plate-sized 3/4 gingerbread mitten with outward thumb and 2 thick white cuff stripes."""
    occupied: set[tuple[int, int]] = set()

    # Main dome & cuff silhouette rows relative to (x0, y0), width 10 (dx=0..9), height 12 (dy=0..11)
    row_spans = {
        0: (2, 7),
        1: (1, 8),
        2: (0, 9),
        3: (0, 9),
        4: (0, 9),
        5: (0, 9),
        6: (0, 9),   # Thick white icing stripe 1 (top)
        7: (0, 9),   # Thick white icing stripe 1 (bottom)
        8: (0, 9),   # Spiced gingerbread gap between cuff stripes
        9: (0, 9),   # Thick white icing stripe 2 (top)
        10: (0, 9),  # Thick white icing stripe 2 (bottom)
        11: (1, 8),  # 3/4 baked cookie front wall thickness
    }

    # First cast subtle drop/overlap shadow onto board or underlying mitten
    for dy, (sx1, sx2) in row_spans.items():
        for dx in range(sx1, sx2 + 1):
            wx, wy = x0 + dx, y0 + dy
            occupied.add((wx, wy))

    if thumb_left:
        thumb_rows = {
            3: (-3, -2),
            4: (-4, -1),
            5: (-4, -1),
            6: (-4, -1),
            7: (-3, -1),
        }
    else:
        thumb_rows = {
            3: (11, 12),
            4: (10, 13),
            5: (10, 13),
            6: (10, 13),
            7: (10, 12),
        }

    for dy, (tx1, tx2) in thumb_rows.items():
        for dx in range(tx1, tx2 + 1):
            occupied.add((x0 + dx, y0 + dy))

    # Contact shadow 1px down/left-overlap
    for (wx, wy) in occupied:
        if (wx, wy + 1) not in occupied and (wx, wy + 1) in board_top_mask:
            px(img, wx, wy + 1, col("darkwood", 1))
        if not thumb_left and (wx - 1, wy) not in occupied:
            r, g, b, a = img.getpixel((wx - 1, wy)) if 0 <= wx - 1 < img.width else (0, 0, 0, 0)
            if a == 255:
                if (r, g, b) in PAL["white"]:
                    px(img, wx - 1, wy, col("white", 2))
                elif (r, g, b) in PAL["floorwood"]:
                    px(img, wx - 1, wy, col("floorwood", 1))

    # Draw thumb with unmistakable notch between thumb tip and hand dome
    for dy, (tx1, tx2) in thumb_rows.items():
        for dx in range(tx1, tx2 + 1):
            wx, wy = x0 + dx, y0 + dy
            is_edge = (
                dy == 3
                or dx == tx1
                or (thumb_left and dx == -1 and dy == 4)
                or ((not thumb_left) and dx == 10 and dy == 4)
            )
            if dy == 7:
                c = col("floorwood", 0 if (dx == tx1 or dx == tx2) else 1)
            elif is_edge:
                c = col("floorwood", 0)
            elif (thumb_left and dx == -1) or ((not thumb_left) and dx == 10):
                # Crease where thumb meets palm
                c = col("floorwood", 2 if dy == 5 else 3)
            else:
                if thumb_left:
                    c = col("floorwood", 5 if (dy == 4 and dx <= -2) else (4 if dx <= -2 else 3))
                else:
                    c = col("floorwood", 4 if (dy == 4 and dx <= 11) else (3 if dx <= 11 else 2))
            px(img, wx, wy, c)

    # Draw main mitten hand dome, cuff with thick white icing stripes, and 3/4 baked front edge
    for dy, (sx1, sx2) in row_spans.items():
        for dx in range(sx1, sx2 + 1):
            wx, wy = x0 + dx, y0 + dy
            if dy == 0:
                c = col("floorwood", 0)
            elif dy == 11:
                # 3/4 front baked cookie thickness below the cuff
                c = col("floorwood", 0 if (dx in (sx1, sx2)) else (2 if dx < 4 else 1))
            elif dy in (6, 7, 9, 10):
                # Thick 2px white icing stripes marking the cuff
                top_row = dy in (6, 9)
                if dx == sx1:
                    c = col("white", 1 if top_row else 0)
                elif dx == sx2:
                    c = col("white", 0)
                elif top_row:
                    c = col("white", 6 if dx <= 5 else (5 if dx <= 7 else 4))
                else:
                    c = col("white", 5 if dx <= 4 else (4 if dx <= 6 else 3))
            else:
                # Baked golden-brown gingerbread body & cuff gap (dy=1..5, 8)
                thumb_join = (thumb_left and dx == 0 and dy in (5, 6)) or (
                    (not thumb_left) and dx == 9 and dy in (5, 6)
                )
                if (dx in (sx1, sx2)) and not thumb_join:
                    c = col("floorwood", 0)
                elif thumb_join:
                    c = col("floorwood", 1 if not thumb_left else 2)
                elif dy == 1:
                    c = col("floorwood", 5 if dx <= 5 else 4)
                elif dy == 2 and dx <= 4:
                    c = col("floorwood", 5 if dx <= 2 else 4)
                else:
                    if dx <= 2:
                        c = col("floorwood", 4)
                    elif dx <= 6:
                        c = col("floorwood", 3)
                    else:
                        c = col("floorwood", 2)
                    # Subtle spiced cookie crumb texture
                    if (dx, dy) in ((4, 3), (6, 4), (3, 5)):
                        c = col("floorwood", 2 if dx >= 4 else 5)
            px(img, wx, wy, c)

    return occupied


def make_gingerbread_mitten_tray() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the dark wooden board
    hline(img, 2, 29, 15, col("ink", 0))
    px(img, 1, 14, col("ink", 0))
    px(img, 30, 14, col("ink", 0))

    # 2. Dark wooden board in 3/4 view (top surface y=2..12, front face y=13..14)
    board_top_mask: set[tuple[int, int]] = set()
    hline(img, 2, 29, 2, col("darkwood", 0))
    for y in range(3, 13):
        px(img, 1, y, col("darkwood", 0))
        px(img, 30, y, col("darkwood", 0))
        for x in range(2, 30):
            board_top_mask.add((x, y))
            if y == 3 or x == 2:
                c = col("darkwood", 5 if x < 20 else 4)
            elif y == 12:
                # Front bevel rim of the dark board
                c = col("darkwood", 4 if x < 16 else 3)
            else:
                grain = (x // 4 + y * 2) % 5
                if grain == 0 and x < 22:
                    c = col("darkwood", 4)
                elif grain == 3 or x > 25:
                    c = col("darkwood", 2)
                else:
                    c = col("darkwood", 3)
            px(img, x, y, c)

    # Front thickness of the dark board (y=13..14)
    px(img, 1, 13, col("darkwood", 0))
    px(img, 30, 13, col("darkwood", 0))
    for x in range(2, 30):
        c_front = col("darkwood", 2 if x < 16 else 1)
        if x in (5, 13, 21, 26):
            c_front = col("darkwood", 1 if x < 16 else 0)
        px(img, x, 13, c_front)
    hline(img, 2, 29, 14, col("darkwood", 0))

    # 3. Two plate-sized overlapping gingerbread mittens, thumbs pointing outward
    draw_mitten(img, x0=6, y0=0, thumb_left=True, board_top_mask=board_top_mask)
    draw_mitten(img, x0=15, y0=1, thumb_left=False, board_top_mask=board_top_mask)

    _ = draw
    return img


def draw_bell_pepper(
    img: Image.Image,
    x0: int,
    y0: int,
    height: int,
    mat_mask: set[tuple[int, int]],
) -> None:
    """Draws a plump 3-lobed yellow bell pepper (10px wide x height tall) in 3/4 view."""
    # Width is 10px (dx = 0..9), featuring 3 distinct deep-lobed shoulder humps and bottom lobes
    body_coords: set[tuple[int, int]] = set()
    for dy in range(height):
        for dx in range(10):
            if dy == 0:
                # Three deep-lobed shoulder crests at dx=(1..2), (4..5), (7..8); dips at 3 & 6
                if dx in (1, 2, 4, 5, 7, 8):
                    body_coords.add((dx, dy))
            elif dy == 1:
                if 1 <= dx <= 8:
                    body_coords.add((dx, dy))
            elif dy == height - 1:
                if dx in (1, 2, 4, 5, 7, 8):
                    body_coords.add((dx, dy))
            elif dy == height - 2:
                if 1 <= dx <= 8:
                    body_coords.add((dx, dy))
            else:
                body_coords.add((dx, dy))

    # Cast contact shadow onto straw mat or underlying pepper
    for (dx, dy) in body_coords:
        wx, wy = x0 + dx, y0 + dy
        for sx, sy in ((wx - 1, wy), (wx + 1, wy + 1), (wx, wy + 1)):
            if (sx - x0, sy - y0) not in body_coords and (sx, sy) in mat_mask:
                px(img, sx, sy, col("straw", 0))
        if (dx - 1, dy) not in body_coords and wx - 1 >= 0:
            r, g, b, a = img.getpixel((wx - 1, wy))
            if a == 255 and (r, g, b) in PAL["yellow"]:
                px(img, wx - 1, wy, col("yellow", 1))

    # Paint pepper volume, deep shoulder & vertical lobe grooves, and sunken green calyx
    for (dx, dy) in body_coords:
        wx, wy = x0 + dx, y0 + dy
        is_outline = any(
            (dx + ox, dy + oy) not in body_coords for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, wx, wy, col("yellow", 0))
            continue

        # Sunken calyx pocket in the center of the 3/4 top shoulder plane
        if dy in (1, 2) and dx in (4, 5):
            px(img, wx, wy, col("foliage", 1 if dy == 2 else 2))
            continue
        if dy == 2 and dx in (3, 6):
            px(img, wx, wy, col("foliage", 2 if dx == 3 else 1))
            continue

        # Deep-lobed shoulder and front vertical creases between the 3 plump lobes (dx=3 and dx=6)
        if dx == 3 and 1 <= dy <= height - 3:
            c = col("orange", 3 if dy <= 3 else 2)
            px(img, wx, wy, c)
            continue
        if dx == 6 and 1 <= dy <= height - 3:
            c = col("orange", 2 if dy <= 4 else 1) if dy >= height - 4 else col("yellow", 1)
            px(img, wx, wy, c)
            continue

        # Individual 3D top-left shading on each of the 3 plump lobes
        # Left lobe: dx=1..2, Center lobe: dx=4..5, Right lobe: dx=7..8
        if dx in (1, 2):
            if dy <= 2:
                c = col("cream", 6) if (dx == 1 and dy == 1) else col("yellow", 5)
            elif dy <= height - 4:
                c = col("yellow", 5 if dx == 1 and dy <= 4 else 4)
            else:
                c = col("yellow", 3)
        elif dx in (4, 5):
            if dy == 3:
                c = col("cream", 6) if dx == 4 else col("yellow", 5)
            elif dy <= height - 4:
                c = col("yellow", 4 if dx == 4 else 3)
            else:
                c = col("yellow", 3 if dx == 4 else 2)
        else:
            # Right lobe (dx=7..8) receives softer top highlight and deeper right/bottom shadow
            if dy <= 2:
                c = col("yellow", 4 if dx == 7 else 3)
            elif dy <= height - 4:
                c = col("yellow", 3 if dx == 7 else 2)
            else:
                c = col("yellow", 2 if dx == 7 else 1)

        px(img, wx, wy, c)


def make_bell_pepper_braid() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under narrow straw mat and front staggered pepper
    hline(img, 2, 29, 14, col("ink", 0))
    hline(img, 13, 18, 15, col("ink", 0))

    # 2. Narrow woven straw mat (y=7..13, x=1..30, with rustic fringe tips at x=0 and x=31)
    mat_mask: set[tuple[int, int]] = set()
    hline(img, 2, 29, 7, col("straw", 0))
    for y in range(8, 13):
        px(img, 1, y, col("straw", 0))
        px(img, 30, y, col("straw", 0))
        # Rustic straw fringe tips extending at ends
        if y in (8, 10, 12):
            px(img, 0, y, col("straw", 3 if y == 8 else 1))
            px(img, 31, y, col("straw", 2 if y == 8 else 0))
        for x in range(2, 30):
            mat_mask.add((x, y))
            if y == 12:
                # 3/4 front braided edge of straw mat
                c = col("straw", 3 if (x < 12 and x % 2 == 0) else (2 if x < 21 else 1))
            else:
                # Woven straw reed pattern + vertical binding threads near ends
                if x in (3, 28):
                    c = col("earth", 2 if y % 2 == 0 else 0)
                else:
                    weave = ((x // 2) + y) % 3
                    if x < 11:
                        c = col("straw", 5 if weave == 0 else (4 if weave == 1 else 3))
                    elif x < 21:
                        c = col("straw", 4 if weave == 0 else (3 if weave == 1 else 2))
                    else:
                        c = col("straw", 3 if weave == 0 else (2 if weave == 1 else 1))
            px(img, x, y, c)
    hline(img, 2, 29, 13, col("straw", 0))

    # 3. Three plump yellow peppers in a staggered row, deep-lobed shoulders extending beyond mat
    # Left pepper (staggered mid-high: y=3..12)
    draw_bell_pepper(img, x0=3, y0=3, height=10, mat_mask=mat_mask)
    # Right pepper (staggered highest: y=2..11)
    draw_bell_pepper(img, x0=19, y0=2, height=10, mat_mask=mat_mask)
    # Center pepper (staggered forward/lowest, overlapping neighbors: y=4..14)
    draw_bell_pepper(img, x0=11, y0=4, height=11, mat_mask=mat_mask)

    # 4. Thick curled green stalks extending well above/beyond the narrow straw mat (y=0..5)
    # Left curled green stalk (rises from calyx x=7..8, y=4 -> curls up-left to x=4..7, y=0..2)
    left_stalk = [
        (7, 4, "foliage", 3), (8, 4, "foliage", 2),
        (6, 3, "foliage", 0), (7, 3, "foliage", 5), (8, 3, "foliage", 3), (9, 3, "foliage", 0),
        (6, 2, "foliage", 0), (7, 2, "foliage", 5), (8, 2, "foliage", 3), (9, 2, "foliage", 0),
        (4, 1, "foliage", 0), (5, 1, "foliage", 6), (6, 1, "foliage", 5), (7, 1, "foliage", 4), (8, 1, "foliage", 0),
        (5, 0, "foliage", 0), (6, 0, "foliage", 0), (7, 0, "foliage", 0),
        (4, 2, "foliage", 4), (5, 2, "foliage", 0),
    ]
    # Center curled green stalk (rises from calyx x=15..16, y=5 -> curls up-left to x=13..16, y=0..2)
    center_stalk = [
        (15, 5, "foliage", 4), (16, 5, "foliage", 2),
        (14, 4, "foliage", 0), (15, 4, "foliage", 5), (16, 4, "foliage", 3), (17, 4, "foliage", 0),
        (14, 3, "foliage", 0), (15, 3, "foliage", 5), (16, 3, "foliage", 3), (17, 3, "foliage", 0),
        (14, 2, "foliage", 0), (15, 2, "foliage", 5), (16, 2, "foliage", 4), (17, 2, "foliage", 0),
        (13, 1, "foliage", 5), (14, 1, "foliage", 6), (15, 1, "foliage", 4), (16, 1, "foliage", 0),
        (13, 0, "foliage", 0), (14, 0, "foliage", 0), (15, 0, "foliage", 0),
        (12, 1, "foliage", 0), (13, 2, "foliage", 0),
    ]
    # Right curled green stalk (rises from calyx x=23..24, y=3 -> curls up-right to x=23..27, y=0..2)
    right_stalk = [
        (23, 3, "foliage", 4), (24, 3, "foliage", 2),
        (22, 2, "foliage", 0), (23, 2, "foliage", 5), (24, 2, "foliage", 3), (25, 2, "foliage", 0),
        (23, 1, "foliage", 0), (24, 1, "foliage", 6), (25, 1, "foliage", 5), (26, 1, "foliage", 4), (27, 1, "foliage", 0),
        (24, 0, "foliage", 0), (25, 0, "foliage", 0), (26, 0, "foliage", 0),
        (27, 2, "foliage", 3), (28, 2, "foliage", 0), (26, 2, "foliage", 0),
    ]

    for sx, sy, ramp, idx in left_stalk + center_stalk + right_stalk:
        px(img, sx, sy, col(ramp, idx))

    # 5. Braided hemp twine tying all three pepper stems together into a market braid
    # Braided cord spans between Left stem (x=7..8, y=2), Center stem (x=15..16, y=3), Right stem (x=23..24, y=2)
    for x in range(9, 15):
        y_cord = 2 if x < 12 else 3
        px(img, x, y_cord - 1, col("soil", 0))
        px(img, x, y_cord, col("straw", 4) if x % 2 == 0 else col("earth", 2))
        px(img, x, y_cord + 1, col("soil", 0))

    for x in range(17, 23):
        y_cord = 3 if x < 20 else 2
        px(img, x, y_cord - 1, col("soil", 0))
        px(img, x, y_cord, col("straw", 4) if x % 2 == 1 else col("earth", 2))
        px(img, x, y_cord + 1, col("soil", 0))

    # Snug knotted twine wraps directly around each of the three green stems
    # Left stem knot
    px(img, 6, 2, col("soil", 0))
    px(img, 7, 2, col("straw", 4))
    px(img, 8, 2, col("earth", 3))
    px(img, 7, 3, col("earth", 1))
    px(img, 8, 3, col("soil", 1))

    # Center stem knot
    px(img, 15, 3, col("straw", 4))
    px(img, 16, 3, col("earth", 3))
    px(img, 15, 4, col("earth", 2))
    px(img, 16, 4, col("soil", 1))

    # Right stem knot + small tied braid tail
    px(img, 23, 2, col("straw", 4))
    px(img, 24, 2, col("earth", 3))
    px(img, 25, 2, col("earth", 4))
    px(img, 26, 3, col("straw", 3))
    px(img, 25, 3, col("soil", 1))

    _ = draw
    return img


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
            if a == 255:
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: forbidden #000000 pixel at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
                    )


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-cucumber-ribbon-basket", (32, 32), make_cucumber_ribbon_basket()),
        ("fa-market-gingerbread-mitten-tray", (32, 16), make_gingerbread_mitten_tray()),
        ("fa-market-bell-pepper-braid", (32, 16), make_bell_pepper_braid()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()