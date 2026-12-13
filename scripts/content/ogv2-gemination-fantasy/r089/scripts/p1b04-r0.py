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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def c(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


VALID_RGBS = {
    hex_to_rgb(hex_code)
    for shades in PALETTE.values()
    for hex_code in shades
}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, col)


def paint_outlined_layer(img, pixel_map, outline_col):
    for (x, y) in list(pixel_map.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in pixel_map:
                put(img, nx, ny, outline_col)
    for (x, y), col in pixel_map.items():
        put(img, x, y, col)


def draw_glossy_cherry(img, x0, y0):
    """Draws a plump 10x10 glossy red cherry wheel with top cleft at (x0..x0+9, y0..y0+9)."""
    row_spans = {
        0: [(2, 3), (6, 7)],
        1: [(1, 8)],
        2: [(0, 9)],
        3: [(0, 9)],
        4: [(0, 9)],
        5: [(0, 9)],
        6: [(0, 9)],
        7: [(1, 8)],
        8: [(2, 7)],
        9: [(3, 6)],
    }
    inside = set()
    for dy, spans in row_spans.items():
        for sx, ex in spans:
            for dx in range(sx, ex + 1):
                inside.add((dx, dy))

    for (dx, dy) in inside:
        is_border = False
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (dx + ox, dy + oy) not in inside:
                is_border = True
                break
        if is_border:
            col = c("red", 0)
        else:
            dist_tl = math.hypot(dx - 3.0, dy - 3.0)
            if dist_tl < 1.9:
                col = c("red", 4)
            elif dist_tl < 3.4:
                col = c("red", 3)
            elif dx + dy <= 10:
                col = c("red", 2)
            else:
                col = c("red", 1)
        put(img, x0 + dx, y0 + dy, col)

    # Cleft crease & stem dimple shadow at top center
    put(img, x0 + 4, y0 + 1, c("red", 0))
    put(img, x0 + 5, y0 + 1, c("red", 0))
    put(img, x0 + 4, y0 + 2, c("red", 1))
    put(img, x0 + 5, y0 + 2, c("red", 1))

    # Crisp glossy window highlight (top-left) + subtle rim bounce (bottom-right)
    put(img, x0 + 2, y0 + 2, c("white", 6))
    put(img, x0 + 3, y0 + 2, c("white", 6))
    put(img, x0 + 2, y0 + 3, c("white", 6))
    put(img, x0 + 3, y0 + 3, c("pink", 5))
    put(img, x0 + 4, y0 + 3, c("red", 5))
    put(img, x0 + 7, y0 + 6, c("red", 2))
    put(img, x0 + 6, y0 + 7, c("red", 2))


def make_cherry_stem_luggage_cart():
    """32x32: Two glossy red cherries as wheels beneath a shallow birch tray,
    their joined green stems curving forward into a push handle."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on ground
    hline(img, 4, 24, 28, c("pavement", 0))
    hline(img, 3, 23, 29, c("pavement", 0))
    hline(img, 4, 10, 30, c("pavement", 0))
    hline(img, 16, 22, 30, c("pavement", 0))
    hline(img, 4, 9, 29, c("asphalt", 0))
    hline(img, 16, 21, 29, c("asphalt", 0))

    # 2. Far green stem (rising behind right end of tray and curving forward)
    far_stem = {}
    far_coords = [
        (23, 12), (24, 12),
        (24, 11), (25, 11),
        (24, 10), (25, 10),
        (25, 9), (25, 8), (25, 7), (25, 6),
        (24, 5), (25, 5),
        (24, 4), (23, 4),
        (23, 3), (22, 3), (21, 3), (20, 3), (19, 3),
        (19, 4), (18, 4),
    ]
    for (x, y) in far_coords:
        if y <= 4:
            far_stem[(x, y)] = c("foliage", 5) if y == 3 else c("foliage", 4)
        elif x == 24:
            far_stem[(x, y)] = c("foliage", 4)
        else:
            far_stem[(x, y)] = c("foliage", 3)
    paint_outlined_layer(img, far_stem, c("foliage", 0))

    # 3. Under-tray green stem chassis connecting left cherry to right stem riser
    hline(img, 10, 15, 22, c("foliage", 0))
    hline(img, 10, 15, 23, c("foliage", 3))
    hline(img, 11, 14, 22, c("foliage", 4))
    hline(img, 10, 15, 24, c("foliage", 0))

    # 4. Two glossy red cherries serving as wheels beneath the tray
    draw_glossy_cherry(img, 2, 20)
    draw_glossy_cherry(img, 14, 20)

    # Green stem stubs plugging right into each cherry's top dimple
    put(img, 6, 21, c("foliage", 4))
    put(img, 7, 21, c("foliage", 3))
    put(img, 18, 21, c("foliage", 4))
    put(img, 19, 21, c("foliage", 3))

    # 5. Shallow birch tray in strict 3/4 top-down perspective (x=2..23, y=11..22)
    # Top plane: y=11..18 (8px tall), Front birch-bark face: y=19..22 (4px tall)
    # Outer dark outline of tray (wood[1])
    hline(img, 3, 22, 11, c("wood", 1))
    vline(img, 2, 12, 21, c("wood", 1))
    vline(img, 23, 12, 21, c("wood", 1))

    # Top rim surfaces (back, left, right, front top edge)
    hline(img, 3, 15, 12, c("white", 6))
    hline(img, 16, 22, 12, c("cream", 5))
    vline(img, 3, 12, 18, c("white", 6))
    vline(img, 22, 12, 18, c("cream", 4))
    hline(img, 3, 14, 18, c("white", 6))
    hline(img, 15, 22, 18, c("cream", 5))

    # Shallow interior recessed birch plank bed (x=4..21, y=13..17)
    # Inner drop wall shadow along top (y=13) and left (x=4)
    hline(img, 4, 21, 13, c("cream", 2))
    put(img, 4, 13, c("cream", 1))
    rect(img, 4, 14, 21, 17, c("cream", 5))
    vline(img, 4, 14, 17, c("cream", 3))
    # Subtle birch plank grain & joint inside shallow bed
    hline(img, 5, 21, 15, c("cream", 4))
    hline(img, 5, 13, 16, c("cream", 6))
    put(img, 9, 14, c("cream", 3))
    put(img, 16, 16, c("cream", 3))
    vline(img, 21, 14, 17, c("cream", 4))

    # Front face of birch tray (y=19..21, bottom outline y=22 with wheel arches)
    rect(img, 3, 19, 10, 21, c("white", 5))
    rect(img, 11, 19, 17, 21, c("cream", 6))
    rect(img, 18, 19, 22, 21, c("cream", 4))
    hline(img, 3, 22, 21, c("white", 3))
    hline(img, 17, 22, 21, c("cream", 3))

    # Distinct dark horizontal birch-bark lenticel markings on front face
    hline(img, 4, 6, 19, c("wood", 2))
    put(img, 5, 19, c("wood", 1))
    hline(img, 10, 11, 20, c("wood", 2))
    hline(img, 14, 16, 19, c("wood", 1))
    put(img, 16, 19, c("wood", 2))
    hline(img, 19, 21, 20, c("wood", 2))
    put(img, 7, 20, c("kinari", 1))

    # Tray bottom edge with subtle wheel-well arches over both cherries
    hline(img, 3, 4, 22, c("wood", 1))
    hline(img, 5, 9, 21, c("wood", 1))
    hline(img, 10, 15, 22, c("wood", 1))
    hline(img, 16, 20, 21, c("wood", 1))
    hline(img, 21, 22, 22, c("wood", 1))

    # Re-poke cherry stem tips subtly beneath wheel arches
    put(img, 6, 22, c("foliage", 4))
    put(img, 7, 22, c("foliage", 2))
    put(img, 18, 22, c("foliage", 4))
    put(img, 19, 22, c("foliage", 2))

    # 6. Near green stem + joined forward-curving push handle bar & woody pedicel node
    near_and_handle = {}
    near_coords = [
        (22, 21), (23, 21), (24, 21),
        (24, 20), (25, 20), (26, 20),
        (26, 19), (27, 19),
        (27, 18), (28, 18),
        (28, 17), (28, 16), (29, 16),
        (28, 15), (29, 15),
        (28, 14), (29, 14),
        (28, 13), (29, 13),
        (28, 12), (29, 12),
        (28, 11), (29, 11),
        (28, 10), (29, 10),
        (28, 9), (29, 9),
        (28, 8), (27, 8),
        (28, 7), (27, 7),
        (27, 6), (26, 6), (25, 6),
        (25, 5), (24, 5), (23, 5), (22, 5), (21, 5),
        (21, 6), (20, 6),
    ]
    for (x, y) in near_coords:
        if y <= 6:
            near_and_handle[(x, y)] = c("foliage", 5) if y == 5 else c("foliage", 4)
        elif x == 28 and 8 <= y <= 16:
            near_and_handle[(x, y)] = c("foliage", 5)
        elif y >= 20:
            near_and_handle[(x, y)] = c("foliage", 3)
        else:
            near_and_handle[(x, y)] = c("foliage", 4) if x <= 28 else c("foliage", 2)

    # Joined push-handle crossbar where both stems fuse forward over the tray
    grip_coords = [
        (17, 4), (18, 4), (18, 3), (19, 3),
        (18, 5), (19, 5), (19, 4), (20, 4),
        (19, 6), (20, 6), (20, 5),
    ]
    for (x, y) in grip_coords:
        if y <= 4 and x <= 19:
            near_and_handle[(x, y)] = c("foliage", 6)
        elif y == 5:
            near_and_handle[(x, y)] = c("foliage", 5)
        else:
            near_and_handle[(x, y)] = c("foliage", 3)

    paint_outlined_layer(img, near_and_handle, c("foliage", 0))

    # Re-open clean gap between far stem and near stem so both stems read crisply
    # and add authentic woody brown-tan cherry pedicel knot where the two stems join
    put(img, 16, 4, c("wood", 1))
    put(img, 16, 5, c("wood", 1))
    put(img, 17, 3, c("wood", 1))
    put(img, 17, 4, c("straw", 4))
    put(img, 17, 5, c("straw", 2))
    put(img, 18, 4, c("foliage", 6))

    return img


def make_teabag_satchel():
    """32x32: A plump triangular linen tea bag stands upright as a fairy backpack,
    with two broad green shoulder loops and a leaf-shaped tag resting on the ground."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque ground contact shadows under bag and under leaf tag
    hline(img, 5, 20, 27, c("pavement", 0))
    hline(img, 4, 21, 28, c("pavement", 0))
    hline(img, 6, 19, 29, c("pavement", 0))
    hline(img, 6, 19, 28, c("asphalt", 0))

    hline(img, 22, 29, 28, c("pavement", 0))
    hline(img, 23, 28, 27, c("asphalt", 0))

    # 2. Back/inner return segments of the two broad green shoulder loops
    # Left loop dark inner return (visible through the loop opening x=3..6)
    left_back = {}
    for y in range(11, 22):
        left_back[(4, y)] = c("foliage", 1)
        if y in (11, 12, 20, 21):
            left_back[(5, y)] = c("foliage", 2)
    paint_outlined_layer(img, left_back, c("foliage", 0))

    # Right loop dark inner return (visible through the loop opening x=19..23)
    right_back = {}
    for y in range(11, 22):
        right_back[(21, y)] = c("foliage", 1)
        if y in (11, 12, 20, 21):
            right_back[(20, y)] = c("foliage", 2)
    paint_outlined_layer(img, right_back, c("foliage", 0))

    # 3. Plump upright triangular linen tea bag in 3/4 top-down perspective
    # y=3..5: crimped top linen seal ridge
    # y=6..12: brightly top-lit 3/4 upper pyramid top slope (~35% height)
    # y=13..27: plump rounded triangular front face + shaded right 3D gusset
    bag_spans = {
        3: (10, 15),
        4: (9, 16),
        5: (9, 16),
        6: (8, 17),
        7: (8, 18),
        8: (7, 18),
        9: (7, 19),
        10: (6, 19),
        11: (6, 20),
        12: (6, 20),
        13: (6, 20),
        14: (5, 20),
        15: (5, 21),
        16: (5, 21),
        17: (5, 21),
        18: (5, 21),
        19: (4, 21),
        20: (4, 21),
        21: (4, 21),
        22: (4, 21),
        23: (4, 21),
        24: (5, 20),
        25: (5, 20),
        26: (6, 19),
        27: (7, 18),
    }
    bag_inside = set()
    for y, (sx, ex) in bag_spans.items():
        for x in range(sx, ex + 1):
            bag_inside.add((x, y))

    for (x, y) in bag_inside:
        sx, ex = bag_spans[y]
        is_border = any(
            (x + dx, y + dy) not in bag_inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, c("cream", 0))
            continue

        # Gusset boundary on right side for 3D satchel thickness
        gusset_x = ex - 3 if y >= 11 else ex - 2

        if y == 4:
            # Crimped linen seal texture at top
            col = c("cream", 6) if x % 2 == 0 else c("cream", 3)
        elif y == 5:
            # Pinched seam under crimp
            col = c("cream", 2) if x < gusset_x else c("cream", 1)
        elif 6 <= y <= 11:
            # 3/4 Top-facing upper slope of the plump triangular bag (brightly top-left lit)
            if x >= gusset_x:
                col = c("cream", 3) if y <= 9 else c("cream", 2)
            elif x <= sx + 3:
                col = c("cream", 6)
            elif x <= sx + 7:
                col = c("cream", 5) if (x + y) % 3 != 0 else c("cream", 6)
            else:
                col = c("cream", 4)
        elif y == 12:
            # Soft woven shoulder ridge separating top slope from vertical plump belly
            if x >= gusset_x:
                col = c("cream", 2)
            else:
                col = c("cream", 5) if x <= 11 else c("cream", 3)
        else:
            # Plump vertical front linen face + shaded right gusset
            if x == gusset_x:
                col = c("cream", 2) if y < 22 else c("cream", 1)
            elif x > gusset_x:
                col = c("cream", 2) if y <= 17 else c("cream", 1)
            else:
                # Front belly with fine linen weave and subtle dark dried-tea mottling lower down
                if y >= 25:
                    col = c("cream", 2) if x <= 12 else c("cream", 1)
                elif y >= 19 and 7 <= x <= 15 and ((x * 5 + y * 3) % 7 in (0, 1)):
                    # Subtle loose tea leaves visible through woven linen belly
                    col = c("straw", 2) if (x + y) % 2 == 0 else c("cream", 2)
                else:
                    if x <= sx + 2 and y <= 21:
                        base = c("cream", 5)
                    elif x <= 13 and y <= 22:
                        base = c("cream", 4)
                    else:
                        base = c("cream", 3)
                    # Subtle woven linen cross-grain fleck
                    if (x + y) % 4 == 0 and base == c("cream", 4):
                        col = c("kinari", 3)
                    elif (x - y) % 5 == 0 and base == c("cream", 3):
                        col = c("cream", 4)
                    else:
                        col = base
        put(img, x, y, col)

    # Tiny metal staple / stitch glint on top crimp where string anchors
    put(img, 13, 4, c("steel", 4))
    put(img, 14, 4, c("white", 6))

    # 4. Front/outer arches of the two broad green shoulder loops
    left_loop = {}
    left_rows = {
        8: (8, 9),
        9: (5, 9),
        10: (3, 7),
        11: (2, 4),
        12: (2, 3),
        13: (1, 3),
        14: (1, 3),
        15: (1, 3),
        16: (1, 3),
        17: (1, 3),
        18: (1, 3),
        19: (2, 3),
        20: (2, 4),
        21: (3, 5),
        22: (4, 6),
        23: (5, 7),
    }
    for y, (sx, ex) in left_rows.items():
        for x in range(sx, ex + 1):
            if y <= 10 or x == sx:
                left_loop[(x, y)] = c("foliage", 6) if y <= 14 else c("foliage", 5)
            elif x == ex and y >= 15:
                left_loop[(x, y)] = c("foliage", 3)
            else:
                left_loop[(x, y)] = c("foliage", 4)
    paint_outlined_layer(img, left_loop, c("foliage", 0))

    right_loop = {}
    right_rows = {
        8: (15, 16),
        9: (15, 19),
        10: (17, 21),
        11: (20, 23),
        12: (22, 24),
        13: (22, 24),
        14: (23, 25),
        15: (23, 25),
        16: (23, 25),
        17: (23, 25),
        18: (23, 25),
        19: (22, 24),
        20: (21, 24),
        21: (20, 23),
        22: (19, 21),
        23: (18, 20),
    }
    for y, (sx, ex) in right_rows.items():
        for x in range(sx, ex + 1):
            if y <= 10 and x == sx:
                right_loop[(x, y)] = c("foliage", 5)
            elif x == sx and y <= 18:
                right_loop[(x, y)] = c("foliage", 5)
            elif x == ex or y >= 21:
                right_loop[(x, y)] = c("foliage", 3)
            else:
                right_loop[(x, y)] = c("foliage", 4)
    paint_outlined_layer(img, right_loop, c("foliage", 0))

    # Neat linen anchor stitches where shoulder loops attach to the tea bag
    put(img, 8, 9, c("cream", 6))
    put(img, 6, 23, c("cream", 5))
    put(img, 16, 9, c("cream", 5))
    put(img, 19, 23, c("cream", 4))

    # 5. Tea-bag cotton string trailing from top crimp down to ground on the right
    string_pts = [
        (14, 3, c("white", 6)),
        (15, 2, c("white", 6)),
        (16, 2, c("white", 6)),
        (17, 2, c("cream", 5)),
        (18, 3, c("cream", 5)),
        (19, 4, c("cream", 5)),
        (20, 5, c("cream", 4)),
        (21, 6, c("cream", 4)),
        (22, 7, c("cream", 4)),
        (23, 8, c("cream", 4)),
        (24, 9, c("cream", 3)),
        (25, 10, c("cream", 3)),
        (26, 11, c("cream", 3)),
        (27, 12, c("cream", 3)),
        (27, 13, c("cream", 4)),
        (27, 14, c("cream", 4)),
        (27, 15, c("cream", 3)),
        (27, 16, c("cream", 3)),
        (27, 17, c("cream", 3)),
        (27, 18, c("cream", 3)),
        (27, 19, c("cream", 2)),
        (26, 20, c("cream", 2)),
        (26, 21, c("cream", 3)),
        (25, 22, c("cream", 3)),
        (24, 23, c("cream", 4)),
        (23, 24, c("white", 5)),
    ]
    for sx, sy, scol in string_pts:
        put(img, sx, sy, scol)

    # 6. Leaf-shaped green tag resting flat on the ground in 3/4 perspective (x=21..30, y=23..27)
    leaf_tag = {
        (24, 24): c("foliage", 5),
        (25, 24): c("foliage", 6),
        (26, 24): c("foliage", 5),
        (27, 24): c("foliage", 4),
        (22, 25): c("white", 6),     # String knot eyelet on tag base
        (23, 25): c("foliage", 6),   # Central pale leaf midrib vein
        (24, 25): c("foliage", 6),
        (25, 25): c("foliage", 6),
        (26, 25): c("foliage", 6),
        (27, 25): c("foliage", 5),
        (28, 25): c("foliage", 5),
        (29, 25): c("foliage", 4),   # Pointed leaf tip
        (23, 26): c("foliage", 4),
        (24, 26): c("green", 3),
        (25, 26): c("green", 3),
        (26, 26): c("foliage", 3),
        (27, 26): c("foliage", 3),
        (28, 26): c("foliage", 2),
    }
    paint_outlined_layer(img, leaf_tag, c("foliage", 0))

    return img


def make_pistachio_wardrobe():
    """32x48: A pale pistachio shell stands upright on two root feet,
    its halves parted to reveal a purple petal coat and a low green shelf."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # 1. Soft opaque ground contact shadow under the two splayed root feet
    hline(img, 4, 27, 44, c("pavement", 0))
    hline(img, 3, 12, 45, c("pavement", 0))
    hline(img, 19, 28, 45, c("pavement", 0))
    hline(img, 5, 11, 46, c("pavement", 0))
    hline(img, 20, 26, 46, c("pavement", 0))
    hline(img, 4, 11, 45, c("asphalt", 0))
    hline(img, 20, 27, 45, c("asphalt", 0))

    # 2. Upright pale pistachio shell outer silhouette + dark interior cavity
    # y=2..14: 3/4 top dome (~30% of wardrobe height) with top split seam parting into V-opening
    # y=14..39: parted left & right shell halves revealing deep woody nut interior
    outer_spans = {
        2: (14, 17),
        3: (11, 20),
        4: (9, 22),
        5: (8, 23),
        6: (7, 24),
        7: (6, 25),
        8: (5, 26),
        9: (4, 27),
        10: (4, 27),
        11: (3, 28),
        12: (3, 28),
        13: (3, 28),
        14: (3, 28),
        15: (2, 29),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (2, 29),
        20: (2, 29),
        21: (2, 29),
        22: (2, 29),
        23: (2, 29),
        24: (2, 29),
        25: (2, 29),
        26: (2, 29),
        27: (2, 29),
        28: (3, 28),
        29: (3, 28),
        30: (3, 28),
        31: (3, 28),
        32: (4, 27),
        33: (4, 27),
        34: (4, 27),
        35: (5, 26),
        36: (5, 26),
        37: (6, 25),
        38: (7, 24),
        39: (9, 22),
        40: (11, 20),
    }

    # Parted interior cavity spans (widening from the V-split on the 3/4 top dome at y=8)
    cavity_spans = {
        8: (15, 16),
        9: (13, 18),
        10: (12, 19),
        11: (11, 20),
        12: (10, 21),
        13: (9, 22),
    }
    for y in range(14, 37):
        cavity_spans[y] = (9, 22)
    cavity_spans[37] = (10, 21)
    cavity_spans[38] = (11, 20)

    shell_set = set()
    for y, (sx, ex) in outer_spans.items():
        for x in range(sx, ex + 1):
            shell_set.add((x, y))

    # Paint exterior pale pistachio shell dome + parted halves + dark woody interior lining
    for (x, y) in shell_set:
        is_outer_border = any(
            (x + dx, y + dy) not in shell_set
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outer_border:
            put(img, x, y, c("cream", 0))
            continue

        if y in cavity_spans and cavity_spans[y][0] <= x <= cavity_spans[y][1]:
            csx, cex = cavity_spans[y]
            # Crisp inner shell rim outline framing the open cavity
            if x == csx:
                put(img, x, y, c("cream", 1))
            elif x == cex:
                put(img, x, y, c("cream", 0))
            elif y == 8 or (y in (9, 10) and (x == csx + 1 or x == cex - 1)):
                put(img, x, y, c("wood", 0))
            else:
                # Deep warm pistachio-lining woody interior cavity
                if y >= 36:
                    put(img, x, y, c("darkwood", 0))
                elif x <= 12:
                    put(img, x, y, c("wood", 1))
                elif x <= 18:
                    put(img, x, y, c("darkwood", 1))
                else:
                    put(img, x, y, c("darkwood", 0))
            continue

        # Shell thickness bevel right next to cavity opening
        if y in cavity_spans:
            csx, cex = cavity_spans[y]
            if x == csx - 1:
                # Left shell cut lip faces right (shaded)
                put(img, x, y, c("cream", 3))
                continue
            if x == cex + 1:
                # Right shell cut lip faces left toward top-left light (bright)
                put(img, x, y, c("cream", 6) if y <= 26 else c("cream", 5))
                continue

        # Closed top-dome longitudinal split seam from apex (y=3..7)
        if 3 <= y <= 7 and x == 15:
            put(img, x, y, c("cream", 0))
            continue
        if 4 <= y <= 7 and x == 14:
            put(img, x, y, c("cream", 3))
            continue
        if 4 <= y <= 7 and x == 16:
            put(img, x, y, c("cream", 6))
            continue

        # Smooth 3D shading across the 3/4 pale pistachio top dome and parted shell walls
        dist_hi = math.hypot((x - 9.0) * 0.9, (y - 7.0) * 0.85)
        if dist_hi < 3.4:
            col = c("white", 6)
        elif dist_hi < 7.0:
            col = c("cream", 6)
        elif x <= 13 and y <= 24:
            col = c("cream", 5)
        elif x <= 10 and 25 <= y <= 34:
            # Subtle warm rosy-beige pistachio blush near lower shell half
            col = c("kinari", 4) if (x + y) % 2 == 0 else c("cream", 4)
        elif x <= 20 and y <= 14:
            col = c("cream", 5)
        elif x <= 24 and y <= 24:
            col = c("cream", 4)
        elif x <= 26 and y <= 33:
            col = c("cream", 3)
        elif x >= 27 or y >= 37:
            col = c("cream", 1) if x >= 27 else c("cream", 2)
        else:
            col = c("cream", 2)

        # Delicate natural vertical pistachio shell striations
        if x == 5 and 16 <= y <= 28:
            col = c("cream", 4)
        elif x == 26 and 16 <= y <= 28:
            col = c("cream", 2)

        put(img, x, y, col)

    # Woody pistachio base scar at bottom center (x=15..16, y=39..40)
    put(img, 15, 39, c("wood", 3))
    put(img, 16, 39, c("wood", 2))
    put(img, 15, 40, c("wood", 1))
    put(img, 16, 40, c("wood", 1))

    # 3. Interior twig hanger rod & tiny hanger at top of cavity (y=13..15)
    hline(img, 10, 21, 13, c("wood", 4))
    put(img, 10, 13, c("wood", 2))
    put(img, 21, 13, c("wood", 2))
    hline(img, 12, 18, 12, c("wood", 5))
    put(img, 15, 13, c("straw", 4))
    put(img, 15, 14, c("straw", 3))

    # 4. Purple petal coat hanging inside (x=10..21, y=15..30)
    # Tailored coat silhouette with upturned petal collar, angled sleeves,
    # cinched waist bud button, and 3 overlapping scalloped flower-petal skirt lobes
    coat = {}

    # Petal collar / lapels (y=15..16)
    coat[(13, 15)] = c("white", 1)
    coat[(14, 15)] = c("pink", 2)
    coat[(17, 15)] = c("pink", 1)
    coat[(18, 15)] = c("ink", 2)
    coat[(13, 16)] = c("pink", 2)
    coat[(14, 16)] = c("white", 0)
    coat[(15, 16)] = c("ink", 1)
    coat[(16, 16)] = c("ink", 1)
    coat[(17, 16)] = c("pink", 1)
    coat[(18, 16)] = c("rooftile", 1)

    # Left angled petal sleeve (x=10..12, y=17..23)
    for y in range(17, 23):
        sx = 11 if y <= 18 else 10
        for x in range(sx, 13):
            if x == sx:
                coat[(x, y)] = c("white", 1) if y <= 19 else c("pink", 2)
            elif x == 12:
                coat[(x, y)] = c("ink", 1) if y >= 19 else c("pink", 1)
            else:
                coat[(x, y)] = c("pink", 2)
    coat[(10, 23)] = c("pink", 2)
    coat[(11, 23)] = c("pink", 1)

    # Right angled petal sleeve (x=19..21, y=17..23)
    for y in range(17, 23):
        ex = 20 if y <= 18 else 21
        for x in range(19, ex + 1):
            if x == 19:
                coat[(x, y)] = c("ink", 1) if y >= 19 else c("rooftile", 1)
            elif x == ex:
                coat[(x, y)] = c("ink", 1)
            else:
                coat[(x, y)] = c("ink", 2)
    coat[(20, 23)] = c("rooftile", 1)
    coat[(21, 23)] = c("ink", 1)

    # Fitted coat bodice & waist (x=13..18, y=17..21)
    for y in range(17, 22):
        for x in range(13, 19):
            if x == 13:
                coat[(x, y)] = c("pink", 2) if y <= 19 else c("white", 0)
            elif x == 14:
                coat[(x, y)] = c("white", 0) if y == 18 else c("pink", 1)
            elif x == 15:
                coat[(x, y)] = c("pink", 1)
            elif x == 16:
                coat[(x, y)] = c("ink", 2)
            elif x == 17:
                coat[(x, y)] = c("rooftile", 1)
            else:
                coat[(x, y)] = c("ink", 1)

    # Tiny pale-green flower-calyx waist clasp
    coat[(15, 21)] = c("moss", 5)

    # Flared 3-petal scalloped coat skirt (x=11..20, y=22..29)
    for y in range(22, 29):
        sx = 12 if y == 22 else 11
        ex = 19 if y == 22 else 20
        for x in range(sx, ex + 1):
            # Overlapping petal crease lines at x=13 and x=17
            if x == 13 and y >= 24:
                coat[(x, y)] = c("ink", 1)
            elif x == 17 and y >= 24:
                coat[(x, y)] = c("ink", 1)
            elif x < 13:
                # Left flower petal lobe
                coat[(x, y)] = c("white", 1) if (x == 11 and y <= 25) else c("pink", 2)
            elif 14 <= x <= 16:
                # Center overlapping flower petal lobe
                if x == 14:
                    coat[(x, y)] = c("pink", 2) if y <= 26 else c("white", 0)
                elif x == 15:
                    coat[(x, y)] = c("white", 1) if 23 <= y <= 25 else c("pink", 1)
                else:
                    coat[(x, y)] = c("rooftile", 1)
            else:
                # Right flower petal lobe
                coat[(x, y)] = c("rooftile", 1) if x == 18 else c("ink", 2)

    # Scalloped rounded bottom tips of the 3 overlapping petals (leaving y=28 notches)
    coat.pop((13, 28), None)
    coat.pop((17, 28), None)
    coat[(14, 29)] = c("pink", 1)
    coat[(15, 29)] = c("pink", 1)
    coat[(16, 29)] = c("rooftile", 1)

    # Paint purple petal coat with dark violet ink[0] outline clipped strictly inside cavity
    for (x, y) in list(coat.keys()):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in coat and 10 <= nx <= 21 and 14 <= ny <= 30:
                put(img, nx, ny, c("ink", 0))
    for (x, y), col in coat.items():
        put(img, x, y, col)

    # 5. Low green shelf in 3/4 top-down perspective (x=10..21, y=32..36)
    # Visible 3px deep top surface (y=32..34) + front lip thickness (y=35) + dark outline (y=36)
    hline(img, 10, 21, 32, c("foliage", 3))
    hline(img, 10, 16, 33, c("foliage", 5))
    hline(img, 17, 21, 33, c("foliage", 4))
    hline(img, 10, 16, 34, c("foliage", 6))
    hline(img, 17, 21, 34, c("foliage", 5))
    # Subtle leaf-wood grain on shelf top
    put(img, 12, 33, c("moss", 5))
    put(img, 13, 33, c("moss", 5))
    put(img, 18, 32, c("foliage", 2))
    # Shelf front face & bottom outline above deep under-shelf recess
    hline(img, 10, 15, 35, c("foliage", 2))
    hline(img, 16, 21, 35, c("foliage", 1))
    hline(img, 10, 21, 36, c("foliage", 0))

    # 6. Two gnarled wooden root feet gripping the shell base and splaying onto the ground
    roots = {}

    # Left root foot: collar around lower-left shell (x=6..11, y=37..40) + 2 splayed root toes
    left_root_rows = {
        37: [(6, 8)],
        38: [(6, 10)],
        39: [(6, 11)],
        40: [(5, 11)],
        41: [(5, 11)],
        42: [(4, 7), (9, 11)],
        43: [(3, 6), (9, 12)],
        44: [(3, 5), (10, 12)],
    }
    for y, spans in left_root_rows.items():
        for sx, ex in spans:
            for x in range(sx, ex + 1):
                if x == sx or (y <= 39 and x <= sx + 1):
                    roots[(x, y)] = c("wood", 6) if y <= 41 else c("wood", 5)
                elif x == ex or y == 44:
                    roots[(x, y)] = c("wood", 3)
                else:
                    roots[(x, y)] = c("wood", 5) if y <= 40 else c("wood", 4)

    # Right root foot: collar around lower-right shell (x=20..25, y=37..40) + 2 splayed root toes
    right_root_rows = {
        37: [(23, 25)],
        38: [(21, 25)],
        39: [(20, 25)],
        40: [(20, 26)],
        41: [(20, 26)],
        42: [(20, 22), (24, 27)],
        43: [(19, 22), (25, 28)],
        44: [(19, 21), (26, 28)],
    }
    for y, spans in right_root_rows.items():
        for sx, ex in spans:
            for x in range(sx, ex + 1):
                if x == sx and y <= 42:
                    roots[(x, y)] = c("wood", 5)
                elif x == ex or y == 44:
                    roots[(x, y)] = c("wood", 2)
                else:
                    roots[(x, y)] = c("wood", 4) if x <= sx + 1 else c("wood", 3)

    paint_outlined_layer(img, roots, c("wood", 0))

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fairy-cherry-stem-luggage-cart", (32, 32), make_cherry_stem_luggage_cart()),
        ("fa-fairy-teabag-satchel", (32, 32), make_teabag_satchel()),
        ("fa-fairy-pistachio-wardrobe", (32, 48), make_pistachio_wardrobe()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()