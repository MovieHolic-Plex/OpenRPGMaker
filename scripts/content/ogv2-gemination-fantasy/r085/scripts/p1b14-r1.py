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


def hex_to_rgba(h, alpha=255):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def is_border(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_onion_braid_doorstop():
    """32x16 px: Heavy cloth doorstop shaped like three golden onions on a flat leather sole,
    with broad green tops braided into a single carrying loop."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    kuro = RAMPS["kuro"]
    wood = RAMPS["wood"]
    yel = RAMPS["yellow"]
    fol = RAMPS["foliage"]

    # 1. Soft opaque contact shadow under the flat leather sole
    for x in range(3, 29):
        put(img, x, 15, kuro[0] if 5 <= x <= 26 else kuro[1])
    put(img, 2, 14, kuro[1])
    put(img, 29, 14, kuro[1])

    # 2. Flat leather sole in 3/4 view (top plane y=11..12, front edge y=13, outline y=14)
    sole_rows = {
        10: range(3, 29),
        11: range(1, 31),
        12: range(1, 31),
        13: range(1, 31),
        14: range(2, 30),
    }
    sole_mask = {(x, y) for y, xs in sole_rows.items() for x in xs}
    for x, y in sole_mask:
        if is_border(sole_mask, x, y):
            put(img, x, y, wood[0])
        elif y == 11:
            put(img, x, y, wood[5] if x < 16 else wood[4])
        elif y == 12:
            if x in (3, 5, 11, 20, 26, 28):
                put(img, x, y, wood[6] if x < 18 else wood[5])
            elif x in (4, 12, 21, 27):
                put(img, x, y, wood[3])
            else:
                put(img, x, y, wood[4] if x < 16 else wood[3])
        elif y == 13:
            if x < 11:
                put(img, x, y, wood[3])
            elif x < 22:
                put(img, x, y, wood[2])
            else:
                put(img, x, y, wood[1])

    # Helper to paint a plump cloth golden onion with 3/4 top plane and sewn fabric gores
    def paint_onion(rows_dict, cx, y_top, is_right_bulb=False):
        mask = {(x, y) for y, xs in rows_dict.items() for x in xs}
        for x, y in mask:
            if is_border(mask, x, y):
                put(img, x, y, yel[0])
                continue
            dy = y - y_top
            dx = x - cx
            if dy <= 2:
                if dx <= -1.0:
                    col = yel[5]
                elif dx <= 1.5:
                    col = yel[4]
                else:
                    col = yel[3]
                if abs(dx + 0.5) < 0.6 and dy == 2:
                    col = yel[3]
                elif abs(dx - 2.2) < 0.6 and dy == 2:
                    col = yel[2]
            elif dy <= 4:
                if dx <= -2.2:
                    col = yel[4] if dy == 3 else yel[3]
                elif dx <= 0.8:
                    col = yel[3]
                elif dx <= 2.5:
                    col = yel[2]
                else:
                    col = yel[1]
                if round(dx) in (-2, 2):
                    col = yel[2] if dx < 0 else yel[1]
                if dy == 3 and round(dx) in (-3, -1):
                    col = yel[5] if not is_right_bulb else yel[4]
            else:
                if dx < -0.5:
                    col = yel[2]
                else:
                    col = yel[1]
            put(img, x, y, col)

    # 3. Left and Right golden cloth onions (y=5..11)
    left_onion = {
        5: range(4, 10),
        6: range(3, 11),
        7: range(2, 12),
        8: range(2, 12),
        9: range(2, 12),
        10: range(3, 11),
        11: range(4, 10),
    }
    right_onion = {
        5: range(22, 28),
        6: range(21, 29),
        7: range(20, 30),
        8: range(20, 30),
        9: range(20, 30),
        10: range(21, 29),
        11: range(22, 28),
    }
    paint_onion(left_onion, cx=6.5, y_top=5, is_right_bulb=False)
    paint_onion(right_onion, cx=24.5, y_top=5, is_right_bulb=True)

    # 4. Center golden cloth onion positioned 1px forward in 3/4 cluster (x=10..21, y=6..12)
    center_onion = {
        6: range(13, 19),
        7: range(11, 21),
        8: range(10, 22),
        9: range(10, 22),
        10: range(10, 22),
        11: range(11, 21),
        12: range(13, 19),
    }
    paint_onion(center_onion, cx=15.5, y_top=6, is_right_bulb=False)

    # 5. Broad green cloth tops sweeping inward and braided into a single carrying loop
    green_mask = set()
    for x in range(12, 20):
        green_mask.add((x, 0))
    for x in range(11, 21):
        green_mask.add((x, 1))
    for x in range(10, 22):
        green_mask.add((x, 2))
    # Row y=3 leaves a crisp 4px transparent carrying hole at x=14..17
    for x in list(range(10, 14)) + list(range(18, 22)):
        green_mask.add((x, 3))
    for x in range(6, 26):
        green_mask.add((x, 4))
    for x in range(5, 27):
        green_mask.add((x, 5))
    for x in list(range(6, 11)) + list(range(12, 20)) + list(range(21, 26)):
        green_mask.add((x, 6))
    for x in range(13, 19):
        green_mask.add((x, 7))

    for x, y in green_mask:
        if is_border(green_mask, x, y):
            put(img, x, y, fol[0])
            continue
        if y == 1:
            seg = (x - 12) % 3
            if seg == 0:
                col = fol[6] if x < 17 else fol[5]
            elif seg == 1:
                col = fol[5] if x < 17 else fol[4]
            else:
                col = fol[2]
            put(img, x, y, col)
        elif y in (2, 3):
            if x < 14:
                put(img, x, y, fol[5] if (x + y) % 2 == 0 else fol[4])
            else:
                put(img, x, y, fol[4] if (x + y) % 2 == 0 else fol[3])
        elif y == 4:
            if x < 14:
                put(img, x, y, fol[5] if x % 2 == 0 else fol[6])
            else:
                put(img, x, y, fol[4] if x % 2 == 0 else fol[3])
        elif y == 5:
            if x <= 10:
                col = fol[5] if x < 9 else fol[4]
                if x == 8:
                    col = fol[6]
            elif 12 <= x <= 19:
                braid_pattern = [fol[5], fol[6], fol[2], fol[4], fol[5], fol[1], fol[4], fol[3]]
                col = braid_pattern[x - 12]
            else:
                col = fol[4] if x < 24 else fol[3]
                if x == 22:
                    col = fol[5]
            put(img, x, y, col)
        elif y == 6:
            if x <= 10:
                put(img, x, y, fol[4] if x < 8 else fol[3])
            elif 12 <= x <= 19:
                braid_lower = [fol[3], fol[4], fol[5], fol[2], fol[4], fol[5], fol[3], fol[2]]
                put(img, x, y, braid_lower[x - 12])
            else:
                put(img, x, y, fol[3] if x < 24 else fol[2])

    return img


def draw_sausage_link_draft_stop():
    """48x16 px: Long stuffed leather draft stopper lying in a shallow curve
    with three plump russet links, pinched waists and a knotted cloth tail at either end."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    kuro = RAMPS["kuro"]
    aka = RAMPS["aka"]
    cream = RAMPS["cream"]

    def centerline_y(x):
        u = (x - 23.5) / 17.5
        return 8.8 - 2.9 * (u * u)

    def link_half_height(x):
        if x < 17.5:
            t = (x - 6.0) / 11.5
        elif x <= 29.5:
            t = (x - 17.5) / 12.0
        else:
            t = (x - 29.5) / 11.5
        t = max(0.0, min(1.0, t))
        swell = math.sin(math.pi * t) ** 0.58
        return 1.9 + 2.55 * swell

    leather_mask = set()
    col_bounds = {}
    for x in range(6, 42):
        yc = centerline_y(x)
        hh = link_half_height(x)
        y0 = int(math.floor(yc - hh + 0.35))
        y1 = int(math.ceil(yc + hh - 0.35))
        y0 = max(1, y0)
        y1 = min(13, y1)
        col_bounds[x] = (y0, y1)
        for y in range(y0, y1 + 1):
            leather_mask.add((x, y))

    left_tail_rows = {
        1: range(1, 4),
        2: range(1, 5),
        3: range(1, 7),
        4: range(1, 7),
        5: range(2, 7),
        6: range(2, 7),
        7: range(1, 7),
        8: range(1, 7),
        9: range(1, 5),
        10: range(2, 4),
    }
    right_tail_rows = {y: [47 - x for x in xs] for y, xs in left_tail_rows.items()}
    left_tail_mask = {(x, y) for y, xs in left_tail_rows.items() for x in xs}
    right_tail_mask = {(x, y) for y, xs in right_tail_rows.items() for x in xs}

    waist1_mask = {(x, y) for x in (17, 18) for y in range(6, 12)}
    waist2_mask = {(x, y) for x in (29, 30) for y in range(6, 12)}

    # 1. Soft opaque contact shadow following the curved draft stopper contour
    all_shape = leather_mask | left_tail_mask | right_tail_mask | waist1_mask | waist2_mask
    for x in range(1, 47):
        ys = [y for (px, y) in all_shape if px == x]
        if not ys:
            continue
        yb = max(ys)
        if yb + 1 < 16:
            put(img, x, yb + 1, kuro[0] if 5 <= x <= 42 else kuro[1])
        if yb + 2 < 16 and 7 <= x <= 40:
            put(img, x, yb + 2, kuro[1])

    # 2. Render the three plump russet stuffed leather links
    for x, y in sorted(leather_mask):
        if is_border(leather_mask, x, y):
            put(img, x, y, aka[0])
            continue
        y0, y1 = col_bounds[x]
        span = max(1, y1 - y0)
        ny = (y - y0) / span

        if x < 17:
            lx = (x - 11.5) / 5.5
        elif x <= 29:
            lx = (x - 23.5) / 6.0
        else:
            lx = (x - 35.5) / 5.5

        if ny <= 0.24:
            idx = 6 if lx < 0.2 else 5
        elif ny <= 0.42:
            idx = 5 if lx < 0.45 else 4
            if -0.55 <= lx <= 0.05 and ny <= 0.34:
                idx = 6
        elif ny <= 0.62:
            idx = 4 if lx < 0.4 else 3
        elif ny <= 0.78:
            idx = 3 if lx < 0.35 else 2
        else:
            idx = 2 if lx < -0.1 else 1

        if x in (9, 10, 21, 22, 33, 34) and y == y0 + 2:
            idx = 7

        seam_y = int(round(centerline_y(x) + 0.5))
        if y == seam_y and abs(lx) < 0.78:
            idx = 2 if (x % 2 == 0) else min(6, idx + 1)

        if x in (8, 15, 16, 19, 20, 27, 28, 31, 32, 39):
            if y == int(round(centerline_y(x) - 1)):
                idx = max(2, idx - 1)
            elif y == int(round(centerline_y(x) + 1)):
                idx = max(1, idx - 1)

        put(img, x, y, aka[idx])

    # 3. Twine and cloth pinch ties at the two pinched waists
    for wmask in (waist1_mask, waist2_mask):
        for x, y in wmask:
            if y in (6, 11):
                put(img, x, y, cream[0])
            elif y == 7:
                put(img, x, y, cream[5] if x % 2 == 1 else cream[4])
            elif y == 8:
                put(img, x, y, cream[4])
            elif y == 9:
                put(img, x, y, cream[3])
            else:
                put(img, x, y, cream[1])

    # 4. Knotted cloth tails at either end
    def paint_cloth_tail(mask, is_left):
        for x, y in mask:
            if is_border(mask, x, y):
                put(img, x, y, cream[0])
                continue
            knot_xs = (4, 5) if is_left else (42, 43)
            if x in knot_xs:
                if y <= 4:
                    col = cream[6] if (is_left or x == 42) else cream[5]
                elif y == 5:
                    col = cream[2] if (x + y) % 2 == 0 else cream[5]
                elif y == 6:
                    col = cream[4] if x == knot_xs[0] else cream[3]
                else:
                    col = cream[2]
            else:
                if y in (5, 6):
                    col = cream[1]
                elif y < 5:
                    col = cream[6] if y == 2 else (cream[5] if y == 3 else cream[4])
                else:
                    col = cream[4] if y == 7 else (cream[3] if y == 8 else cream[2])
            put(img, x, y, col)

    paint_cloth_tail(left_tail_mask, is_left=True)
    paint_cloth_tail(right_tail_mask, is_left=False)

    return img


def draw_pretzel_back_mug_tree():
    """32x48 px: Floor-standing oak mug tree with a broad pretzel-shaped crown,
    two pewter tankards hooked into the lower loops above a square foot."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    kuro = RAMPS["kuro"]
    oak = RAMPS["cha"]
    pewter = RAMPS["steel"]

    # 1. Soft opaque contact shadow under the square oak foot
    for x in range(7, 26):
        put(img, x, 46, kuro[0] if 8 <= x <= 24 else kuro[1])
    for x in range(9, 24):
        put(img, x, 47, kuro[1])
    for y in range(38, 46):
        put(img, 25, y, kuro[1] if y < 41 else kuro[0])

    # 2. Square oak foot in strict 3/4 top-down perspective (x=7..24, y=36..45)
    draw.rectangle([7, 37, 24, 45], fill=oak[0])
    for x in range(8, 24):
        put(img, x, 36, oak[0])

    for y in range(37, 42):
        for x in range(8, 24):
            if y == 37:
                col = oak[7] if x < 17 else oak[6]
            elif y == 41:
                col = oak[7] if x < 15 else (oak[6] if x < 20 else oak[5])
            else:
                base = 6 if x < 14 else (5 if x < 20 else 4)
                if (x + y * 3) % 5 == 0:
                    base = max(4, base - 1)
                if x == 8:
                    base = 7
                col = oak[base]
            put(img, x, y, col)

    for x in range(18, 22):
        for y in range(38, 41):
            put(img, x, y, oak[3] if x < 20 else oak[4])

    for y in range(42, 45):
        for x in range(8, 24):
            if x < 13:
                idx = 4 if y == 42 else 3
            elif x < 19:
                idx = 3 if y == 42 else 2
            else:
                idx = 2 if y == 42 else 1
            if y == 43 and x in (10, 11, 16, 17):
                idx = min(4, idx + 1)
            put(img, x, y, oak[idx])

    # 3. Stepped base collar and central vertical oak trunk (x=12..19, y=23..39)
    for y in range(35, 40):
        x0, x1 = (13, 18) if y == 35 else (12, 19)
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 35:
                if y == 35 and 14 <= x <= 17:
                    put(img, x, y, oak[0])
                elif x in (x0, x1):
                    put(img, x, y, oak[0])
            elif y == 39:
                put(img, x, y, oak[1])
            elif y in (36, 37):
                put(img, x, y, oak[7] if x <= 14 else (oak[6] if x <= 16 else oak[4]))
            else:
                put(img, x, y, oak[4] if x <= 14 else (oak[3] if x <= 16 else oak[2]))

    for y in range(23, 36):
        is_ring = y in (29, 30)
        x0, x1 = (12, 19) if is_ring else (13, 18)
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                put(img, x, y, oak[0])
            else:
                rel = x - x0
                if is_ring:
                    if y == 29:
                        shades = [6, 7, 6, 5, 4, 2]
                    else:
                        shades = [4, 5, 4, 3, 2, 1]
                    put(img, x, y, oak[shades[rel - 1]])
                else:
                    shades = [5, 6, 4, 2]
                    s = shades[rel - 1]
                    if y in (24, 31):
                        s = max(1, s - 1)
                    elif (y + rel) % 6 == 0 and rel in (1, 2):
                        s = min(7, s + 1)
                    put(img, x, y, oak[s])

    # 4. Broad pretzel-shaped oak crown (x=1..30, y=1..23)
    crown_template = [
        "................................",
        "......######........######......",
        "....##########....##########....",
        "...############..############...",
        "..############################..",
        "..#####.....########.....#####..",
        ".#####.......######.......#####.",
        ".####........######........####.",
        ".####........######........####.",
        ".#####.......######.......#####.",
        "..#####.....########.....#####..",
        "..############################..",
        ".##############################.",
        ".##############################.",
        "..############################..",
        "...#####....########....#####...",
        "...####......######......####...",
        "...####......######......####...",
        "...####......######......####...",
        "...#####.....######.....#####...",
        "....########################....",
        "....########################....",
        ".....######################.....",
        ".......##################.......",
    ]

    crown_mask = set()
    for y, row in enumerate(crown_template):
        for x, ch in enumerate(row):
            if ch == "#":
                crown_mask.add((x, y))
    trunk_join = {(x, 24) for x in range(13, 19)}
    crown_full_mask = crown_mask | trunk_join

    for x, y in sorted(crown_mask):
        if is_border(crown_full_mask, x, y):
            put(img, x, y, oak[0])
            continue

        y_up = y
        while (x, y_up - 1) in crown_full_mask:
            y_up -= 1
        y_dn = y
        while (x, y_dn + 1) in crown_full_mask:
            y_dn += 1
        v_span = max(1, y_dn - y_up)
        v_pos = (y - y_up) / v_span

        x_lt = x
        while (x_lt - 1, y) in crown_full_mask:
            x_lt -= 1
        x_rt = x
        while (x_rt + 1, y) in crown_full_mask:
            x_rt += 1
        h_span = max(1, x_rt - x_lt)
        h_pos = (x - x_lt) / h_span

        is_left_side = x < 16
        if v_span <= 5:
            if v_pos <= 0.48:
                idx = 7 if (is_left_side and v_pos <= 0.35) else (6 if is_left_side else 5)
                if not is_left_side and x < 23 and v_pos <= 0.35:
                    idx = 6
            else:
                idx = 4 if is_left_side else 3
                if v_pos > 0.72:
                    idx = max(2, idx - 1)
        else:
            if h_pos <= 0.42:
                idx = 6 if is_left_side else 5
                if is_left_side and y < 11:
                    idx = 7
            elif h_pos <= 0.68:
                idx = 4
            else:
                idx = 3 if is_left_side else 2

        put(img, x, y, oak[idx])

    # Central pretzel X-twist details
    over_strand = [
        (13, 7, 6), (14, 7, 7), (15, 7, 5),
        (13, 8, 5), (14, 8, 7), (15, 8, 6),
        (14, 9, 6), (15, 9, 7), (16, 9, 5),
        (14, 10, 5), (15, 10, 7), (16, 10, 6),
        (15, 11, 6), (16, 11, 7), (17, 11, 5),
        (15, 12, 4), (16, 12, 6), (17, 12, 5),
        (16, 13, 4), (17, 13, 6), (18, 13, 4),
    ]
    twist_creases = [
        (16, 8, 1), (17, 9, 1), (17, 10, 1), (18, 11, 1), (18, 12, 1),
        (13, 9, 2), (13, 10, 1), (14, 11, 1), (14, 12, 1), (15, 13, 1),
        (17, 7, 4), (17, 8, 3), (18, 8, 2),
        (13, 12, 4), (13, 13, 5), (14, 13, 3),
    ]
    for px, py, s in twist_creases:
        if (px, py) in crown_mask and not is_border(crown_full_mask, px, py):
            put(img, px, py, oak[s])
    for px, py, s in over_strand:
        if (px, py) in crown_mask and not is_border(crown_full_mask, px, py):
            put(img, px, py, oak[s])

    # Carved pretzel end-tabs overlapping outer bows at y=11..13
    end_tab_details = [
        (2, 12, 7), (3, 12, 6), (4, 12, 5), (5, 12, 1),
        (2, 13, 4), (3, 13, 3), (4, 13, 2), (5, 13, 1),
        (4, 11, 2),
        (26, 12, 1), (27, 12, 5), (28, 12, 6), (29, 12, 4),
        (26, 13, 1), (27, 13, 3), (28, 13, 3), (29, 13, 2),
        (27, 11, 2),
    ]
    for px, py, s in end_tab_details:
        if (px, py) in crown_mask and not is_border(crown_full_mask, px, py):
            put(img, px, py, oak[s])

    # 5. Two pewter tankards hooked into the lower loops above the square foot
    def paint_tankard(body_x0, is_left):
        hook_bar_x = 10 if is_left else 21
        for hy in (21, 22):
            put(img, hook_bar_x - (1 if is_left else -1), hy, oak[2])

        if is_left:
            hook_pixels = [
                (8, 17, 0), (9, 17, 0), (10, 17, 0),
                (7, 18, 0), (8, 18, 5), (9, 18, 6), (10, 18, 5), (11, 18, 0),
                (7, 19, 0), (8, 19, 3), (9, 19, 0), (10, 19, 5), (11, 19, 0),
                (9, 20, 0), (10, 20, 6), (11, 20, 0),
                (9, 21, 0), (10, 21, 6), (11, 21, 0),
                (9, 22, 0), (10, 22, 5), (11, 22, 0),
                (9, 23, 0), (10, 23, 5), (11, 23, 0),
                (8, 24, 5), (9, 24, 5), (10, 24, 4), (11, 24, 0),
                (8, 25, 0), (9, 25, 0), (10, 25, 5), (11, 25, 0),
                (10, 26, 4), (11, 26, 0),
                (10, 27, 4), (11, 27, 0),
                (8, 28, 0), (9, 28, 0), (10, 28, 3), (11, 28, 0),
                (8, 29, 3), (9, 29, 3), (10, 29, 2), (11, 29, 0),
                (9, 30, 0), (10, 30, 0),
            ]
        else:
            hook_pixels = [
                (21, 17, 0), (22, 17, 0), (23, 17, 0),
                (20, 18, 0), (21, 18, 6), (22, 18, 5), (23, 18, 4), (24, 18, 0),
                (20, 19, 0), (21, 19, 5), (22, 19, 0), (23, 19, 2), (24, 19, 0),
                (20, 20, 0), (21, 20, 6), (22, 20, 0),
                (20, 21, 0), (21, 21, 5), (22, 21, 0),
                (20, 22, 0), (21, 22, 5), (22, 22, 0),
                (20, 23, 0), (21, 23, 4), (22, 23, 0),
                (20, 24, 0), (21, 24, 5), (22, 24, 5), (23, 24, 4),
                (20, 25, 0), (21, 25, 5), (22, 25, 0), (23, 25, 0),
                (20, 26, 0), (21, 26, 4),
                (20, 27, 0), (21, 27, 4),
                (20, 28, 0), (21, 28, 3), (22, 28, 0), (23, 28, 0),
                (20, 29, 0), (21, 29, 3), (22, 29, 3), (23, 29, 4),
                (21, 30, 0), (22, 30, 0),
            ]

        b = body_x0
        body_rows = [
            (22, [(2, 0), (3, 0), (4, 0), (5, 0)]),
            (23, [(1, 0), (2, 5), (3, 6), (4, 5), (5, 4), (6, 0)]),
            (24, [(0, 0), (1, 6), (2, 0), (3, 1), (4, 1), (5, 2), (6, 4), (7, 0)]),
            (25, [(0, 0), (1, 5), (2, 6), (3, 6), (4, 5), (5, 4), (6, 3), (7, 0)]),
            (26, [(0, 0), (1, 4), (2, 6), (3, 4), (4, 3), (5, 2), (6, 1), (7, 0)]),
            (27, [(0, 0), (1, 4), (2, 6), (3, 5), (4, 4), (5, 3), (6, 2), (7, 0)]),
            (28, [(0, 0), (1, 5), (2, 6), (3, 6), (4, 5), (5, 4), (6, 2), (7, 0)]),
            (29, [(0, 0), (1, 3), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1), (7, 0)]),
            (30, [(0, 0), (1, 4), (2, 6), (3, 5), (4, 4), (5, 3), (6, 1), (7, 0)]),
            (31, [(0, 0), (1, 4), (2, 5), (3, 4), (4, 3), (5, 2), (6, 1), (7, 0)]),
            (32, [(0, 0), (1, 5), (2, 6), (3, 6), (4, 5), (5, 3), (6, 2), (7, 0)]),
            (33, [(1, 0), (2, 4), (3, 5), (4, 4), (5, 2), (6, 0)]),
            (34, [(2, 0), (3, 0), (4, 0), (5, 0)]),
        ]

        for y, cols in body_rows:
            for dx, shade in cols:
                put(img, b + dx, y, pewter[shade])

        for hx, hy, shade in hook_pixels:
            put(img, hx, hy, pewter[shade])

    paint_tankard(body_x0=1, is_left=True)
    paint_tankard(body_x0=23, is_left=False)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-onion-braid-doorstop", 32, 16, draw_onion_braid_doorstop),
        ("fa-sausage-link-draft-stop", 48, 16, draw_sausage_link_draft_stop),
        ("fa-pretzel-back-mug-tree", 32, 48, draw_pretzel_back_mug_tree),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()