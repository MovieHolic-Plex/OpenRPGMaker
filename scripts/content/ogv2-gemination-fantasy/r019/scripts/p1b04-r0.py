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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


def build_allowed_rgb():
    allowed = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            allowed.add(rgba[:3])
    return allowed


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx])


def px(draw, x, y, color):
    if 0 <= x < 32 and 0 <= y < 32:
        draw.point((x, y), fill=color)


def in_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def fill_ellipse_fn(draw, cx, cy, rx, ry, color_fn):
    for y in range(32):
        for x in range(32):
            if in_ellipse(x, y, cx, cy, rx, ry):
                col = color_fn(x, y)
                if col is not None:
                    px(draw, x, y, col)


def validate_sprite(img, expected_size, allowed_rgb, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in allowed_rgb:
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_button_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow (opaque dark palette shades)
    fill_ellipse_fn(draw, 15.5, 27.6, 10.6, 2.5, lambda x, y: c("pavement", 1))
    fill_ellipse_fn(draw, 15.5, 27.6, 7.2, 1.6, lambda x, y: c("pavement", 0))
    fill_ellipse_fn(draw, 15.5, 25.4, 2.3, 1.0, lambda x, y: c("asphalt", 0))
    fill_ellipse_fn(draw, 6.8, 28.6, 2.5, 1.1, lambda x, y: c("asphalt", 0))
    fill_ellipse_fn(draw, 24.2, 28.6, 2.5, 1.1, lambda x, y: c("asphalt", 0))

    # 2. Back-center birch leg (shorter in 3/4 depth)
    for y in range(17, 26):
        if y == 25:
            px(draw, 15, y, c("stone", 0))
            px(draw, 16, y, c("stone", 0))
        else:
            px(draw, 14, y, c("stone", 0))
            px(draw, 17, y, c("stone", 0))
            under_shadow = y <= 19
            px(draw, 15, y, c("stone", 2 if under_shadow else 4))
            px(draw, 16, y, c("stone", 1 if under_shadow else 3))
    # Birch bark dark lenticels on back leg
    px(draw, 15, 22, c("stone", 1))
    px(draw, 16, 23, c("stone", 1))

    # 3. Under-seat wooden mounting hub & knotted cord loops
    draw.rectangle([11, 17, 20, 19], fill=c("wood", 2), outline=c("wood", 0))
    px(draw, 12, 18, c("wood", 4))
    px(draw, 13, 18, c("wood", 3))
    px(draw, 15, 18, c("cream", 3))
    px(draw, 16, 18, c("cream", 2))

    # 4. Front-left splayed birch leg
    for y in range(17, 29):
        t = (y - 17) / 11.0
        cx = 10.3 - 3.8 * t
        x0 = int(round(cx - 1.5))
        if y == 28:
            px(draw, x0 + 1, y, c("stone", 0))
            px(draw, x0 + 2, y, c("stone", 0))
        else:
            px(draw, x0, y, c("stone", 0))
            px(draw, x0 + 3, y, c("stone", 0))
            if y <= 18:
                px(draw, x0 + 1, y, c("stone", 3))
                px(draw, x0 + 2, y, c("stone", 2))
            else:
                px(draw, x0 + 1, y, c("stone", 6))
                px(draw, x0 + 2, y, c("stone", 4))
    # Birch lenticel marks on front-left leg
    px(draw, 9, 21, c("stone", 1))
    px(draw, 10, 21, c("stone", 1))
    px(draw, 9, 24, c("stone", 1))
    px(draw, 7, 26, c("stone", 1))

    # 5. Front-right splayed birch leg
    for y in range(17, 29):
        t = (y - 17) / 11.0
        cx = 20.7 + 3.8 * t
        x0 = int(round(cx - 1.5))
        if y == 28:
            px(draw, x0 + 1, y, c("stone", 0))
            px(draw, x0 + 2, y, c("stone", 0))
        else:
            px(draw, x0, y, c("stone", 0))
            px(draw, x0 + 3, y, c("stone", 0))
            if y <= 18:
                px(draw, x0 + 1, y, c("stone", 2))
                px(draw, x0 + 2, y, c("stone", 1))
            else:
                px(draw, x0 + 1, y, c("stone", 5))
                px(draw, x0 + 2, y, c("stone", 3))
    # Birch lenticel marks on front-right leg
    px(draw, 22, 21, c("stone", 1))
    px(draw, 23, 24, c("stone", 1))
    px(draw, 24, 24, c("stone", 1))
    px(draw, 24, 26, c("stone", 1))

    # 6. Broad Red Button Seat (3/4 extruded cylinder + raised outer/front rim + recessed dish)
    top_cx, top_cy, top_rx, top_ry = 15.5, 9.0, 12.8, 5.4
    dish_cx, dish_cy, dish_rx, dish_ry = 15.5, 8.7, 9.8, 3.6

    def in_button_body(x, y):
        for shift in (0.0, 1.0, 2.0, 3.0):
            if in_ellipse(x, y, top_cx, top_cy + shift, top_rx, top_ry):
                return True
        return False

    def in_top(x, y):
        return in_ellipse(x, y, top_cx, top_cy, top_rx, top_ry)

    def in_dish(x, y):
        return in_ellipse(x, y, dish_cx, dish_cy, dish_rx, dish_ry)

    for y in range(32):
        for x in range(32):
            if not in_button_body(x, y):
                continue

            # Outer boundary of entire button
            is_outer_edge = (
                not in_button_body(x - 1, y)
                or not in_button_body(x + 1, y)
                or not in_button_body(x, y - 1)
                or not in_button_body(x, y + 1)
            )
            if is_outer_edge:
                px(draw, x, y, c("red", 0))
                continue

            if not in_top(x, y):
                # Front vertical face of button
                if x <= 6:
                    col = c("red", 3)
                elif x <= 10:
                    col = c("red", 4) if not in_top(x, y - 2) else c("red", 3)
                elif x <= 16:
                    col = c("red", 2)
                elif x <= 22:
                    col = c("red", 1)
                else:
                    col = c("red", 1)
                # Slight shadow right under the raised front rim lip
                if in_top(x, y - 1) and x >= 11:
                    col = c("red", 1)
                px(draw, x, y, col)
            elif not in_dish(x, y):
                # Raised rim (wraps all around, thick & bright along the front edge)
                if y >= 11:
                    # Front raised rim crest & inner bevel
                    if in_dish(x, y - 1):
                        col = c("red", 2) if x <= 17 else c("red", 1)
                    else:
                        if 8 <= x <= 15:
                            col = c("red", 5)
                        elif 6 <= x <= 21:
                            col = c("red", 4)
                        else:
                            col = c("red", 3)
                else:
                    # Back and side raised rim
                    if x <= 15 and y <= 8:
                        col = c("red", 5) if (x + y <= 17) else c("red", 4)
                    elif x <= 10:
                        col = c("red", 4)
                    elif x <= 21:
                        col = c("red", 3)
                    else:
                        col = c("red", 2)
                px(draw, x, y, col)
            else:
                # Sunken inner dish (cast shadow on top-left cliff, brighter toward lower-right floor)
                if (not in_dish(x - 1, y) or not in_dish(x, y - 1)) and (x + y < 25):
                    col = c("red", 1) if (x + y < 20) else c("red", 2)
                else:
                    if x + y >= 26:
                        col = c("red", 4)
                    elif x + y >= 21:
                        col = c("red", 3)
                    else:
                        col = c("red", 2)
                px(draw, x, y, col)

    # 7. Four large button holes inside the sunken dish
    holes = [
        (10, 6), (11, 6), (12, 6), (10, 7), (11, 7), (12, 7),  # TL hole
        (19, 6), (20, 6), (21, 6), (19, 7), (20, 7), (21, 7),  # TR hole
        (10, 10), (11, 10), (12, 10), (10, 11), (11, 11), (12, 11),  # BL hole
        (19, 10), (20, 10), (21, 10), (19, 11), (20, 11), (21, 11),  # BR hole
    ]
    for hx, hy in holes:
        px(draw, hx, hy, c("red", 0))
    # Subtle lower-right rim glints on holes
    for gx, gy in [(12, 8), (21, 8), (12, 12), (21, 12)]:
        px(draw, gx, gy, c("red", 4))

    # 8. Cream cord crossed in an 'X' through the four large holes
    # Contact outline/shadow under the cord on the red dish
    for sx, sy in [(13, 10), (14, 10), (15, 10), (16, 10), (17, 10), (18, 10), (18, 8)]:
        px(draw, sx, sy, c("cream", 0))

    # Lower cord strand (TR hole -> BL hole)
    lower_strand = [
        (19, 7, 4), (20, 7, 2),
        (17, 8, 5), (18, 8, 3),
        (13, 9, 5), (14, 9, 2),
        (11, 10, 4), (12, 10, 2),
    ]
    for cx_p, cy_p, shade in lower_strand:
        px(draw, cx_p, cy_p, c("cream", shade))

    # Upper cord strand (TL hole -> BR hole, passing cleanly over the center)
    upper_strand = [
        (11, 7, 4), (12, 7, 5),
        (13, 7, 6), (13, 8, 3),
        (14, 8, 6), (15, 8, 5),
        (15, 9, 3), (16, 8, 5), (16, 9, 4),
        (17, 9, 5), (18, 9, 3),
        (19, 10, 4), (20, 10, 2),
    ]
    for cx_p, cy_p, shade in upper_strand:
        px(draw, cx_p, cy_p, c("cream", shade))

    return img


def draw_teacup_barrow():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadows under wheel, belly, and two twig feet
    fill_ellipse_fn(draw, 14.5, 27.3, 9.5, 1.8, lambda x, y: c("pavement", 1))
    fill_ellipse_fn(draw, 6.0, 28.2, 4.0, 1.3, lambda x, y: c("pavement", 0))
    fill_ellipse_fn(draw, 6.0, 28.3, 2.4, 0.9, lambda x, y: c("asphalt", 0))
    fill_ellipse_fn(draw, 17.5, 26.3, 2.4, 1.0, lambda x, y: c("pavement", 0))
    fill_ellipse_fn(draw, 22.3, 28.8, 2.6, 1.1, lambda x, y: c("asphalt", 0))

    # 2. Rear-side wooden fork strut & rear-back twig foot (further in 3/4 depth)
    draw.line([(7, 22), (16, 20)], fill=c("wood", 0), width=3)
    draw.line([(7, 22), (16, 20)], fill=c("wood", 3), width=1)

    for y in range(20, 27):
        if y == 26:
            px(draw, 17, y, c("wood", 0))
            px(draw, 18, y, c("wood", 0))
        else:
            px(draw, 16, y, c("wood", 0))
            px(draw, 17, y, c("wood", 3 if y > 21 else 2))
            px(draw, 18, y, c("wood", 0))
    # Tiny twig spur on back foot
    px(draw, 18, 23, c("wood", 2))
    px(draw, 19, 23, c("wood", 0))
    px(draw, 19, 22, c("wood", 0))

    # 3. Ornate loop handle at the rear (right side, with transparent center loop)
    handle_rows = {
        11: "  0000  ",
        12: " 055430 ",
        13: "04000430",
        14: "     030",
        15: "     030",
        16: "    0320",
        17: " 000320 ",
        18: "222210  ",
        19: "00000   ",
    }
    for hy, pattern in handle_rows.items():
        for dx, ch in enumerate(pattern):
            if ch != " ":
                px(draw, 23 + dx, hy, c("teal", int(ch)))

    # 4. Teacup back interior rim (before petals)
    fill_ellipse_fn(
        draw,
        16.5,
        12.0,
        8.8,
        3.2,
        lambda x, y: c("teal", 0)
        if not in_ellipse(x, y, 16.5, 12.2, 7.8, 2.4)
        else (c("teal", 1) if x < 16 else c("teal", 2)),
    )

    # 5. Heap of pink petals piled well above the teacup rim
    petal_lobes = [
        (15.5, 5.2, 3.1, 2.3),
        (12.6, 6.4, 2.9, 2.2),
        (18.6, 6.4, 2.9, 2.2),
        (10.7, 8.8, 2.5, 2.1),
        (21.0, 8.9, 2.6, 2.1),
        (15.4, 8.2, 3.5, 2.4),
        (12.0, 11.1, 3.1, 2.2),
        (19.8, 11.1, 3.1, 2.2),
        (16.0, 11.4, 3.7, 2.3),
    ]
    petal_mask = set()
    for cx_l, cy_l, rx_l, ry_l in petal_lobes:
        for y in range(2, 15):
            for x in range(8, 25):
                if in_ellipse(x, y, cx_l, cy_l, rx_l, ry_l):
                    petal_mask.add((x, y))
                    ux = (x - cx_l) / rx_l
                    uy = (y - cy_l) / ry_l
                    s = ux + uy
                    if s < -0.5:
                        shade = 5
                    elif s < 0.08:
                        shade = 4
                    elif s < 0.65:
                        shade = 3
                    else:
                        shade = 1 if uy > 0.45 else 2
                    px(draw, x, y, c("pink", shade))

    # Material-matched outline around exposed outer sky edge of petal heap
    for x, y in list(petal_mask):
        if y <= 11:
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) not in petal_mask and ny <= 10:
                    px(draw, x, y, c("pink", 0))
                    break

    # Crisp petal overlap highlights & creases
    for hx, hy in [(14, 4), (15, 4), (12, 5), (18, 5), (14, 7), (15, 7), (11, 10), (16, 10), (19, 10)]:
        px(draw, hx, hy, c("pink", 5))
    for sx, sy in [(14, 6), (17, 7), (13, 9), (18, 9)]:
        px(draw, sx, sy, c("pink", 1))

    # 6. Turquoise teacup front bowl & chipped front rim
    bowl_spans = {
        12: (8, 25),
        13: (8, 25),
        14: (8, 25),
        15: (9, 24),
        16: (9, 24),
        17: (10, 23),
        18: (10, 23),
        19: (11, 22),
        20: (12, 21),
        21: (13, 20),
    }

    def front_rim_y(x):
        dx = (x - 16.5) / 8.8
        if abs(dx) >= 1.0:
            return 12
        return int(round(11.6 + 3.1 * math.sqrt(1.0 - dx * dx)))

    for y, (x_min, x_max) in bowl_spans.items():
        for x in range(x_min, x_max + 1):
            ry_front = front_rim_y(x)
            if y < ry_front:
                continue
            # Outer bowl contour
            is_left_or_right = (x == x_min) or (x == x_max)
            is_bottom = (y == 21) or (y + 1 in bowl_spans and (x < bowl_spans[y + 1][0] or x > bowl_spans[y + 1][1]))
            if is_left_or_right or is_bottom:
                px(draw, x, y, c("teal", 0))
            elif y == ry_front:
                # Bright glazed front rim lip
                if x <= 15:
                    px(draw, x, y, c("teal", 5))
                elif x <= 21:
                    px(draw, x, y, c("teal", 4))
                else:
                    px(draw, x, y, c("teal", 3))
            elif y == ry_front + 2 and 10 <= x <= 22:
                # Dainty cream pinstripe band around cup
                px(draw, x, y, c("cream", 4 if x <= 16 else 2))
            else:
                # 3D ceramic bowl shading (light from top-left)
                if 10 <= x <= 11 and 14 <= y <= 17:
                    shade = 5
                elif x <= 13:
                    shade = 4
                elif x <= 17:
                    shade = 3
                elif x <= 20:
                    shade = 2
                else:
                    shade = 1
                if y >= 20:
                    shade = max(1, shade - 1)
                px(draw, x, y, c("teal", shade))

    # Carve distinct V-chip on front rim exposing pink petals, pale bisque porcelain, and hairline crack
    px(draw, 17, 14, c("pink", 2))
    px(draw, 17, 15, c("pink", 1))
    px(draw, 16, 15, c("cream", 5))
    px(draw, 16, 16, c("cream", 4))
    px(draw, 17, 16, c("cream", 4))
    px(draw, 18, 15, c("cream", 2))
    px(draw, 17, 17, c("teal", 0))
    px(draw, 18, 18, c("teal", 0))

    # One stray pink petal spilling over the front-left rim
    px(draw, 11, 14, c("pink", 5))
    px(draw, 12, 14, c("pink", 4))
    px(draw, 11, 15, c("pink", 3))
    px(draw, 12, 15, c("pink", 1))

    # 7. Front twig undercarriage rail & front-rear knobby twig foot
    rail_pts = [(7, 23), (9, 23), (11, 22), (14, 22), (17, 22), (20, 22)]
    for i in range(len(rail_pts) - 1):
        draw.line([rail_pts[i], rail_pts[i + 1]], fill=c("wood", 0), width=3)
    for i in range(len(rail_pts) - 1):
        draw.line([rail_pts[i], rail_pts[i + 1]], fill=c("wood", 5), width=1)
    for rx_p in range(12, 20):
        px(draw, rx_p, 22, c("wood", 5 if rx_p < 16 else 4))
        px(draw, rx_p, 23, c("wood", 0))

    # Front-rear twig leg (steps forward/down to y=28)
    front_leg_x = {22: 20, 23: 20, 24: 21, 25: 21, 26: 21, 27: 22, 28: 22}
    for ly, lx in front_leg_x.items():
        if ly == 28:
            px(draw, lx, ly, c("wood", 0))
            px(draw, lx + 1, ly, c("wood", 0))
        else:
            px(draw, lx - 1, ly, c("wood", 0))
            px(draw, lx, ly, c("wood", 5 if ly < 26 else 4))
            px(draw, lx + 1, ly, c("wood", 3))
            px(draw, lx + 2, ly, c("wood", 0))
    # Forked twig spur on front-rear leg
    px(draw, 23, 25, c("wood", 4))
    px(draw, 24, 25, c("wood", 0))
    px(draw, 23, 26, c("wood", 0))

    # 8. Single wooden wheel at front-left (9x10 spoked wheel with open cutouts)
    wheel_rows = {
        19: "  00000  ",
        20: " 0665430 ",
        21: "060 4 030",
        22: "060 4 020",
        23: "0544H3320",
        24: "053342220",
        25: "050 3 020",
        26: "040 3 010",
        27: " 0433210 ",
        28: "  00000  ",
    }
    for wy, pattern in wheel_rows.items():
        for dx, ch in enumerate(pattern):
            wx = 2 + dx
            if ch == " ":
                continue
            if ch == "H":
                px(draw, wx, wy, c("cedar", 5))
            else:
                px(draw, wx, wy, c("wood", int(ch)))

    return img


def draw_spool_table():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow under wide spool base
    fill_ellipse_fn(draw, 15.5, 28.0, 12.2, 2.5, lambda x, y: c("pavement", 1))
    fill_ellipse_fn(draw, 15.5, 28.3, 9.8, 1.8, lambda x, y: c("pavement", 0))
    fill_ellipse_fn(draw, 15.5, 28.6, 7.2, 1.2, lambda x, y: c("asphalt", 0))

    # 2. Bottom wooden spool flange (base disk)
    bot_cx, bot_cy, bot_rx, bot_ry = 15.5, 23.8, 11.8, 3.8

    def in_bot_body(x, y):
        for s in (0.0, 1.0, 2.0):
            if in_ellipse(x, y, bot_cx, bot_cy + s, bot_rx, bot_ry):
                return True
        return False

    def in_bot_top(x, y):
        return in_ellipse(x, y, bot_cx, bot_cy, bot_rx, bot_ry)

    for y in range(19, 31):
        for x in range(3, 29):
            if not in_bot_body(x, y):
                continue
            edge = (
                not in_bot_body(x - 1, y)
                or not in_bot_body(x + 1, y)
                or not in_bot_body(x, y - 1)
                or not in_bot_body(x, y + 1)
            )
            if edge:
                px(draw, x, y, c("cha", 0))
            elif not in_bot_top(x, y):
                # Vertical turned-wood rim of bottom disk
                if x <= 7:
                    col = c("cha", 5)
                elif x <= 11:
                    col = c("cha", 6)
                elif x <= 16:
                    col = c("cha", 5)
                elif x <= 21:
                    col = c("cha", 3)
                else:
                    col = c("cha", 2)
                if x in (9, 15, 20):
                    col = c("cha", 4 if x < 16 else 2)
                px(draw, x, y, col)
            else:
                # Visible top shelf of bottom flange around thread waist
                if not in_bot_top(x, y + 1):
                    col = c("cha", 7) if x <= 14 else (c("cha", 6) if x <= 19 else c("cha", 4))
                elif x <= 10:
                    col = c("cha", 6)
                elif x <= 16:
                    col = c("cha", 4)
                else:
                    col = c("cha", 2)
                px(draw, x, y, col)

    # 3. Plum-colored thread wound thickly around the narrow waist
    plum_ramp = [
        c("pink", 0),      # 0: #3c1c38 dark plum outline & deep groove
        c("rooftile", 1),  # 1: #562945 deep rich purple-plum
        c("pink", 1),      # 2: #6a3050 mid rich plum
        c("pink", 2),      # 3: #984c6a lit plum
        c("pink", 3),      # 4: #c47088 silky thread highlight
    ]

    # Cast shadow of thread cylinder onto the bottom wooden shelf
    for y in range(23, 27):
        for x in range(9, 25):
            if in_ellipse(x, y, 16.5, 24.3, 8.2, 2.2) and in_bot_top(x, y):
                px(draw, x, y, c("cha", 2 if x < 21 else 1))

    for y in range(13, 26):
        # Slight scalloped bulge on alternating thread coil rows
        bulge = 1 if (y % 2 == 0) else 0
        x_left = 8 - bulge
        x_right = 23 + bulge
        for x in range(x_left, x_right + 1):
            nx = (x - 15.5) / 8.5
            arc = 1.9 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))
            y_bot = int(round(23.1 + arc))
            if y > y_bot:
                continue

            # Outer boundary of thread waist
            if x == x_left or x == x_right or y == y_bot:
                px(draw, x, y, plum_ramp[0])
                continue

            # Curved horizontal thread coil phase
            v = (y - arc) / 1.85
            coil_idx = int(math.floor(v))
            phase = v - coil_idx

            # Base cylinder shading across waist (light from top-left)
            if x <= 9:
                lvl = 2
            elif x <= 13:
                lvl = 3
            elif x <= 17:
                lvl = 2
            elif x <= 20:
                lvl = 1
            else:
                lvl = 1

            # Groove vs crest + subtle criss-cross wound strand texture
            if phase < 0.36:
                lvl = max(0, lvl - 1)
            else:
                if 10 <= x <= 13 and ((x + coil_idx) % 3 != 0):
                    lvl = 4
                elif (x + coil_idx * 2) % 5 == 0:
                    lvl = max(0, lvl - 1)

            # Overhang cast shadow right below the broad top wooden disk
            top_rim_bottom = int(round(9.5 + 5.3 * math.sqrt(max(0.0, 1.0 - ((x - 15.5) / 12.8) ** 2))))
            if y <= top_rim_bottom + 1:
                lvl = 0 if y <= top_rim_bottom else min(lvl, 1)

            px(draw, x, y, plum_ramp[lvl])

    # Loose tail end of plum thread resting on the bottom flange
    px(draw, 20, 25, plum_ramp[2])
    px(draw, 21, 25, plum_ramp[3])
    px(draw, 22, 26, plum_ramp[2])
    px(draw, 23, 26, plum_ramp[0])

    # 4. Broad top wooden disk of the spool table
    top_cx, top_cy, top_rx, top_ry = 15.5, 7.5, 12.8, 5.3

    def in_top_body(x, y):
        if in_ellipse(x, y, top_cx, top_cy, top_rx, top_ry):
            return True
        if in_ellipse(x, y, top_cx, top_cy + 1.0, top_rx, top_ry):
            return True
        if in_ellipse(x, y, top_cx, top_cy + 2.0, top_rx, top_ry):
            return True
        if in_ellipse(x, y, top_cx, top_cy + 2.5, top_rx - 0.8, top_ry):
            return True
        return False

    def in_tabletop(x, y):
        return in_ellipse(x, y, top_cx, top_cy, top_rx, top_ry)

    for y in range(1, 17):
        for x in range(2, 30):
            if not in_top_body(x, y):
                continue
            edge = (
                not in_top_body(x - 1, y)
                or not in_top_body(x + 1, y)
                or not in_top_body(x, y - 1)
                or not in_top_body(x, y + 1)
            )
            if edge:
                px(draw, x, y, c("cha", 0))
            elif not in_tabletop(x, y):
                # Thick vertical wooden rim of tabletop
                if x <= 6:
                    col = c("cha", 5)
                elif x <= 12:
                    col = c("cha", 6)
                elif x <= 17:
                    col = c("cha", 5)
                elif x <= 22:
                    col = c("cha", 3)
                else:
                    col = c("cha", 2)
                # Subtle turned-wood vertical grain ticks
                if x in (8, 14, 19, 24) and in_tabletop(x, y - 1):
                    col = c("cha", max(1, (5 if x < 16 else 2) - 1))
                px(draw, x, y, col)
            else:
                # Broad flat wooden top disk
                d_sq = ((x - top_cx) / top_rx) ** 2 + ((y - top_cy) / top_ry) ** 2
                if not in_tabletop(x, y - 1) or not in_tabletop(x - 1, y):
                    col = c("cha", 7 if x <= 18 else 6)
                elif not in_tabletop(x, y + 1):
                    col = c("cha", 7 if x <= 15 else (6 if x <= 21 else 5))
                elif 0.28 <= d_sq <= 0.36 and x <= 16:
                    # Concentric turned-wood grain ring
                    col = c("cha", 5)
                elif 0.20 <= d_sq < 0.28 and x <= 13 and y <= 8:
                    col = c("cha", 7)
                else:
                    col = c("cha", 6 if (x + y <= 31) else 5)
                px(draw, x, y, col)

    # Center spool spindle hole at exact center (15..16, 7..8)
    px(draw, 14, 7, c("cha", 4))
    px(draw, 15, 7, c("cha", 0))
    px(draw, 16, 7, c("cha", 0))
    px(draw, 15, 8, c("cha", 1))
    px(draw, 16, 8, c("cha", 2))
    px(draw, 15, 9, c("cha", 7))
    px(draw, 16, 9, c("cha", 7))

    # 5. One folded leaf resting on the broad top disk (right half, x=17..26, y=4..11)
    # Soft cast shadow of leaf onto wooden tabletop
    for sx, sy in [(20, 11), (21, 11), (22, 11), (23, 11), (24, 10), (25, 9)]:
        if in_tabletop(sx, sy):
            px(draw, sx, sy, c("cha", 3))

    # Explicit pixel map for folded leaf:
    # 0=outline, 1=fold shadow, 2..4=lower flat blade, 5=upturned folded flap, 6=bright fold crease & vein
    leaf_rows = {
        4: "  0000    ",
        5: "0266550   ",
        6: " 0565540  ",
        7: " 055641430",
        8: " 011513430",
        9: " 03413420 ",
        10: "  023320  ",
        11: "   0000   ",
    }
    for ly, pattern in leaf_rows.items():
        for dx, ch in enumerate(pattern):
            if ch != " ":
                px(draw, 17 + dx, ly, c("foliage", int(ch)))

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    allowed_rgb = build_allowed_rgb()

    sprites = {
        "fa-fairy-button-stool": draw_button_stool(),
        "fa-fairy-teacup-barrow": draw_teacup_barrow(),
        "fa-fairy-spool-table": draw_spool_table(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, (32, 32), allowed_rgb, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()