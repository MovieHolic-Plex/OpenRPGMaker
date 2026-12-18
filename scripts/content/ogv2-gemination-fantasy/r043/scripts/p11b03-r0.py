import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

RAW_PALETTE = {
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in RAW_PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in RAW_PALETTE.values()
    for c in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put_px(img, x, y, color)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x},{y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x},{y})")


def draw_spoked_wheel(img, cx, cy, is_near=True):
    """Draw a crisp 13x15 3/4-perspective silver-rimmed spoked wheelchair wheel."""
    steel = PAL["steel"]
    wood = PAL["wood"]
    max_dx = {0: 6, 1: 6, 2: 6, 3: 6, 4: 5, 5: 5, 6: 4, 7: 2}

    def in_oval(dx, dy):
        return abs(dy) <= 7 and abs(dx) <= max_dx[abs(dy)]

    def is_outer(dx, dy):
        if not in_oval(dx, dy):
            return False
        return not (
            in_oval(dx - 1, dy)
            and in_oval(dx + 1, dy)
            and in_oval(dx, dy - 1)
            and in_oval(dx, dy + 1)
        )

    def is_inner_rim(dx, dy):
        if not in_oval(dx, dy) or is_outer(dx, dy):
            return False
        for nx in (-1, 0, 1):
            for ny in (-1, 0, 1):
                if (nx or ny) and is_outer(dx + nx, dy + ny):
                    return True
        return False

    # 8 thin silver spokes leaving clear open spaces between octants
    spoke_light = steel[5] if is_near else steel[4]
    spoke_mid = steel[4] if is_near else steel[3]
    spokes = [
        (0, -5, spoke_light), (0, -4, spoke_light), (0, -3, spoke_light), (0, -2, spoke_light),
        (0, 2, spoke_mid), (0, 3, spoke_mid), (0, 4, spoke_mid), (0, 5, spoke_mid),
        (-4, 0, spoke_light), (-3, 0, spoke_light), (-2, 0, spoke_light),
        (2, 0, spoke_mid), (3, 0, spoke_mid), (4, 0, spoke_mid),
        (-3, -3, spoke_light), (-2, -2, spoke_light),
        (3, -3, spoke_mid), (2, -2, spoke_mid),
        (-3, 3, spoke_mid), (-2, 2, spoke_mid),
        (3, 3, spoke_mid), (2, 2, spoke_mid),
    ]
    for dx, dy, col in spokes:
        put_px(img, cx + dx, cy + dy, col)

    # Outer dark steel tire outline and inner bright silver rim
    for dy in range(-7, 8):
        for dx in range(-6, 7):
            if is_outer(dx, dy):
                put_px(img, cx + dx, cy + dy, steel[0])
            elif is_inner_rim(dx, dy):
                s = dx + dy
                if s <= -3:
                    col = steel[6] if is_near else steel[5]
                elif s <= 1:
                    col = steel[5] if is_near else steel[4]
                else:
                    col = steel[4] if is_near else steel[3]
                put_px(img, cx + dx, cy + dy, col)

    # Central wooden/silver wheel hub
    put_px(img, cx - 1, cy, wood[5] if is_near else wood[4])
    put_px(img, cx, cy - 1, steel[5])
    put_px(img, cx + 1, cy, steel[1])
    put_px(img, cx, cy + 1, steel[1])
    put_px(img, cx, cy, steel[6] if is_near else steel[5])


def draw_small_caster(img, cx, cy, is_near=True):
    """Draw a 5x5 front caster wheel with silver rim and dark steel tire."""
    steel = PAL["steel"]
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            if abs(dx) == 2 or abs(dy) == 2:
                put_px(img, cx + dx, cy + dy, steel[0])
            else:
                if dx + dy < 0:
                    col = steel[6] if is_near else steel[5]
                elif dx == 0 and dy == 0:
                    col = steel[1]
                else:
                    col = steel[4] if is_near else steel[3]
                put_px(img, cx + dx, cy + dy, col)


def make_silver_leaf_wheelchair():
    """32x32 3/4 top-down wooden wheelchair with silver-green leaf seat/backrest,
    two big silver-rimmed spoked wheels, small front casters, and curled footrest."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    pav = PAL["pavement"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    mid = PAL["midori"]

    # 1. Opaque contact shadows under all four wheels
    hline(img, 6, 12, 28, pav[1])
    hline(img, 7, 11, 28, pav[0])
    put_px(img, 5, 27, pav[1])
    put_px(img, 13, 27, pav[1])

    hline(img, 16, 20, 30, pav[1])
    hline(img, 17, 19, 30, pav[0])

    hline(img, 19, 23, 22, pav[1])
    hline(img, 20, 22, 22, pav[0])

    hline(img, 25, 29, 26, pav[1])
    hline(img, 26, 28, 26, pav[0])

    # 2. Far big spoked wheel (partially behind right side of chair, clearly visible)
    draw_spoked_wheel(img, 21, 14, is_near=False)

    # 3. Far small front caster wheel & fork (bottom-right)
    draw_small_caster(img, 27, 23, is_near=False)
    # Far caster fork
    put_px(img, 25, 20, wood[0])
    put_px(img, 26, 20, wood[4])
    put_px(img, 26, 21, steel[4])
    put_px(img, 27, 21, steel[0])

    # 4. Far wooden backrest stile, push handle, and far wooden armrest
    # Far push handle sticking out up-left behind top-right of backrest
    hline(img, 13, 15, 1, wood[0])
    hline(img, 13, 16, 2, wood[5])
    put_px(img, 12, 2, wood[0])
    put_px(img, 17, 2, wood[0])
    hline(img, 13, 16, 3, wood[3])
    put_px(img, 12, 3, wood[0])
    # Far wooden stile along right side of backrest
    for y in range(4, 13):
        put_px(img, 17, y, wood[4])
        put_px(img, 18, y, wood[0])

    # Far wooden armrest extending forward (down-right)
    arm_far = [
        (17, 8), (18, 8), (19, 9), (20, 9), (21, 10), (22, 10), (23, 11),
    ]
    for x, y in arm_far:
        put_px(img, x, y - 1, wood[0])
        put_px(img, x, y, wood[5])
        put_px(img, x, y + 1, wood[3])
        put_px(img, x, y + 2, wood[0])
    put_px(img, 24, 11, wood[0])
    put_px(img, 24, 12, wood[0])
    # Far armrest support post down to seat frame (keeps far wheel hub (21,14) clear)
    for y in range(11, 16):
        put_px(img, 19, y, wood[3])
        put_px(img, 20, y, wood[0])

    # 5. Wooden seat frame & front caster struts
    for idx, x in enumerate(range(12, 22)):
        y_rail = 20 - (idx // 3)
        put_px(img, x, y_rail, wood[5] if idx < 5 else wood[4])
        put_px(img, x, y_rail + 1, wood[3] if idx < 5 else wood[2])
        put_px(img, x, y_rail + 2, wood[0])

    # Far wooden front strut from seat frame to far caster/footrest
    far_strut = [(21, 18), (22, 19), (23, 19), (24, 20), (25, 21)]
    for x, y in far_strut:
        put_px(img, x, y - 1, wood[0])
        put_px(img, x, y, wood[4])
        put_px(img, x, y + 1, wood[0])

    # Near wooden front strut from seat frame down-right to near caster
    near_strut = [(14, 21), (15, 22), (16, 23), (17, 24), (17, 25)]
    for x, y in near_strut:
        put_px(img, x - 1, y, wood[0])
        put_px(img, x, y, wood[5])
        put_px(img, x + 1, y, wood[3])
        put_px(img, x + 2, y, wood[0])

    # 6. Silver-green leaf seat (3/4 top plane clearly visible between armrests)
    seat_rows = {
        14: (10, 18),
        15: (10, 20),
        16: (11, 21),
        17: (12, 22),
        18: (13, 22),
        19: (14, 21),
        20: (15, 19),
    }
    for y, (x1, x2) in seat_rows.items():
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2 or y == 20:
                col = mid[0]
            elif y == 19:
                col = mid[2] if x > 17 else mid[3]
            elif y == 14:
                col = mid[2]
            else:
                if x - x1 <= 2:
                    col = mid[6]
                elif x < (x1 + x2) // 2 + 1:
                    col = mid[5]
                else:
                    col = mid[4] if y < 18 else mid[3]
            put_px(img, x, y, col)

    # Seat central leaf vein & lateral ribs on the 3/4 top plane
    for x, y in [(13, 15), (15, 16), (17, 17), (19, 18)]:
        put_px(img, x, y, mid[7])
    put_px(img, 14, 15, mid[6])
    put_px(img, 16, 16, mid[6])
    put_px(img, 18, 17, mid[6])
    put_px(img, 16, 15, mid[6])
    put_px(img, 18, 16, mid[5])
    put_px(img, 14, 17, mid[6])
    put_px(img, 16, 18, mid[5])

    # 7. Pointed silver-green leaf backrest curving up to a sharp apex
    back_rows = {
        1: (11, 11),
        2: (10, 12),
        3: (9, 14),
        4: (8, 15),
        5: (8, 16),
        6: (7, 16),
        7: (8, 17),
        8: (7, 17),
        9: (7, 17),
        10: (8, 17),
        11: (7, 17),
        12: (8, 17),
        13: (8, 17),
        14: (9, 16),
    }
    vein_x_by_y = {
        2: 11, 3: 11, 4: 12, 5: 12, 6: 12, 7: 12,
        8: 13, 9: 13, 10: 13, 11: 13, 12: 14, 13: 14,
    }
    for y, (x1, x2) in back_rows.items():
        for x in range(x1, x2 + 1):
            is_edge = (
                x == x1
                or x == x2
                or y == 1
                or (y == 2 and x in (10, 12))
                or (y == 3 and x == 14)
            )
            if is_edge:
                put_px(img, x, y, mid[0])
            elif y == 14:
                put_px(img, x, y, mid[2] if x < 14 else mid[1])
            else:
                vx = vein_x_by_y.get(y, 12)
                if x == vx:
                    put_px(img, x, y, mid[7] if y <= 9 else mid[6])
                elif x == x1 + 1 and y <= 11:
                    put_px(img, x, y, mid[6] if y > 4 else mid[7])
                elif x < vx:
                    put_px(img, x, y, mid[5])
                else:
                    put_px(img, x, y, mid[4] if x < x2 - 1 else mid[3])

    # Backrest diagonal lateral leaf veins
    for x, y in [(10, 5), (11, 6), (9, 8), (10, 9), (11, 9), (10, 11), (11, 12)]:
        put_px(img, x, y, mid[6])
    for x, y in [(13, 5), (14, 5), (14, 8), (15, 7), (15, 11), (16, 10)]:
        put_px(img, x, y, mid[5])

    # 8. Near wooden push handle & backrest post (top-left behind backrest)
    hline(img, 2, 5, 5, wood[0])
    put_px(img, 1, 6, wood[0])
    hline(img, 2, 6, 6, wood[6])
    put_px(img, 7, 6, wood[0])
    put_px(img, 1, 7, wood[0])
    hline(img, 2, 6, 7, wood[4])
    hline(img, 2, 6, 8, wood[0])
    for y in range(8, 13):
        put_px(img, 6, y, wood[0])
        put_px(img, 7, y, wood[5])

    # 9. Near wooden armrest & front support post
    arm_near = [
        (7, 11), (8, 11), (9, 12), (10, 12), (11, 13), (12, 13), (13, 14), (14, 14), (15, 14),
    ]
    for x, y in arm_near:
        put_px(img, x, y - 1, wood[0])
        put_px(img, x, y, wood[6] if x < 12 else wood[5])
        put_px(img, x, y + 1, wood[4])
        put_px(img, x, y + 2, wood[0])
    put_px(img, 6, 11, wood[0])
    put_px(img, 6, 12, wood[0])
    put_px(img, 16, 14, wood[0])
    put_px(img, 16, 15, wood[0])
    for y in range(15, 19):
        put_px(img, 14, y, wood[0])
        put_px(img, 15, y, wood[5])
        put_px(img, 16, y, wood[0])

    # 10. Broad curled silver-green leaf footrest at the front-right
    foot_rows = {
        19: (27, 29),
        20: (20, 30),
        21: (18, 30),
        22: (18, 29),
        23: (19, 28),
        24: (20, 26),
    }
    for y, (x1, x2) in foot_rows.items():
        for x in range(x1, x2 + 1):
            is_border = (
                x == x1
                or x == x2
                or y == 19
                or y == 24
                or (y == 20 and x < 26)
                or (y == 23 and x >= 26)
            )
            if is_border:
                put_px(img, x, y, mid[0])
            elif x >= 27 and y <= 21:
                # Upturned curled front leaf tip catching top-left light
                put_px(img, x, y, mid[7] if y == 20 else mid[6])
            elif y == 23:
                put_px(img, x, y, mid[2])
            else:
                put_px(img, x, y, mid[5] if x < 24 else mid[4])

    # Highlight curl lip and central leaf vein on footrest top plane
    put_px(img, 28, 20, mid[7])
    put_px(img, 29, 20, mid[6])
    put_px(img, 27, 20, mid[6])
    for x, y in [(20, 21), (22, 22), (24, 22), (26, 21)]:
        put_px(img, x, y, mid[6])

    # 11. Near small front caster wheel & steel fork
    put_px(img, 17, 24, steel[4])
    put_px(img, 18, 24, steel[0])
    draw_small_caster(img, 18, 27, is_near=True)

    # 12. Near big spoked wheel in foreground
    draw_spoked_wheel(img, 9, 20, is_near=True)

    return img


def make_maple_wing_rocking_footrest():
    """32x16 3/4 top-down padded rocking footstool on two curved wooden rocking runners,
    with a plump cushion covered in orange maple-leaf patterned fabric."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    pav = PAL["pavement"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    org = PAL["orange"]
    mpl = PAL["maple"]
    red = PAL["red"]

    # 1. Opaque ground contact shadows under the two curved rocking runners
    hline(img, 8, 19, 15, pav[1])
    hline(img, 10, 17, 15, pav[0])
    hline(img, 16, 25, 12, pav[1])
    hline(img, 18, 23, 12, pav[0])

    # 2. Far curved wooden rocking runner (shifted (+6, -3) in 3/4 depth)
    # Curve spans x = 8..30, dipping to belly at x = 16..23 (y = 9..11) and curling up at ends
    far_runner_y = {
        8: 7, 9: 7, 10: 8, 11: 8, 12: 9, 13: 9, 14: 9,
        15: 10, 16: 10, 17: 10, 18: 10, 19: 10, 20: 10, 21: 10, 22: 10,
        23: 9, 24: 9, 25: 9, 26: 8, 27: 8, 28: 7, 29: 7, 30: 6,
    }
    for x, yc in far_runner_y.items():
        put_px(img, x, yc - 1, wood[0])
        put_px(img, x, yc, wood[4] if x >= 26 else wood[3])
        put_px(img, x, yc + 1, wood[0])
    # Rounded upturned scroll tip on far right runner end
    put_px(img, 29, 6, wood[4])
    put_px(img, 29, 5, wood[0])
    put_px(img, 30, 5, wood[0])
    put_px(img, 31, 6, wood[0])

    # Wooden cross-stretchers joining near and far rocking runners
    for dx in range(5):
        put_px(img, 7 + dx, 12 - (dx // 2), wood[2])
        put_px(img, 19 + dx, 12 - (dx // 2), wood[2])
        put_px(img, 19 + dx, 11 - (dx // 2), wood[0])

    # 3. Four short wooden stool legs (leaving open transparent gap between legs)
    # Back-left leg (peeking behind front-left)
    vline(img, 11, 8, 9, wood[0])
    vline(img, 12, 8, 9, wood[2])
    vline(img, 13, 8, 9, wood[0])

    # Back-right leg landing on far runner at x=24..26
    vline(img, 23, 5, 8, wood[0])
    vline(img, 24, 5, 8, wood[4])
    vline(img, 25, 5, 8, wood[3])
    vline(img, 26, 5, 8, wood[0])

    # Front-left leg landing on near runner at x=6..8
    vline(img, 5, 8, 11, wood[0])
    vline(img, 6, 8, 11, cedar[5])
    vline(img, 7, 8, 11, wood[4])
    vline(img, 8, 8, 11, wood[0])

    # Front-right leg landing on near runner at x=18..20
    vline(img, 17, 9, 12, wood[0])
    vline(img, 18, 9, 12, wood[5])
    vline(img, 19, 9, 12, wood[3])
    vline(img, 20, 9, 12, wood[0])

    # 4. Near curved wooden rocking runner (x = 1..24, sweeping rocker arc)
    near_runner_y = {
        1: 9, 2: 10, 3: 10, 4: 11, 5: 11, 6: 12, 7: 12, 8: 12,
        9: 13, 10: 13, 11: 13, 12: 13, 13: 13, 14: 13, 15: 13, 16: 13,
        17: 12, 18: 12, 19: 12, 20: 11, 21: 11, 22: 10, 23: 10, 24: 9,
    }
    for x, yc in near_runner_y.items():
        put_px(img, x, yc - 1, wood[0])
        if x <= 5:
            col = cedar[6]
        elif x <= 16:
            col = cedar[5]
        else:
            col = wood[5]
        put_px(img, x, yc, col)
        put_px(img, x, yc + 1, wood[0])

    # Rounded upturned scroll finials at both ends of near runner
    put_px(img, 0, 9, wood[0])
    put_px(img, 1, 8, wood[0])
    put_px(img, 2, 9, cedar[6])
    put_px(img, 2, 8, wood[0])
    put_px(img, 23, 9, wood[5])
    put_px(img, 23, 8, wood[0])
    put_px(img, 24, 8, wood[0])
    put_px(img, 25, 9, wood[0])

    # 5. Wooden stool apron directly under the upholstered cushion
    # Front wooden rail (x = 5..20, y = 8..9)
    put_px(img, 4, 8, wood[0])
    for x in range(5, 20):
        put_px(img, x, 8, cedar[4] if x < 14 else wood[5])
        put_px(img, x, 9, wood[0])
    put_px(img, 20, 8, wood[3])
    put_px(img, 20, 9, wood[0])
    # Shaded right wooden side rail receding up-right (x = 21..26)
    right_apron = [
        (21, 7), (22, 7), (23, 6), (24, 5), (25, 4),
    ]
    for x, y in right_apron:
        put_px(img, x, y, wood[3])
        put_px(img, x, y + 1, wood[0])
    put_px(img, 26, 4, wood[0])

    # 6. Plump 3/4 upholstered cushion covered in orange maple-leaf fabric
    # Top plane spans y = 0..5, front corded piping y = 6, plump front face y = 7
    top_spans = {
        0: (10, 23),
        1: (9, 25),
        2: (8, 26),
        3: (7, 26),
        4: (6, 25),
        5: (5, 23),
        6: (4, 21),
        7: (4, 20),
    }

    # Fill cushion body (top plane, front face, shaded right side face, and dark outline)
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            if y == 0:
                put_px(img, x, y, org[0])
                continue
            if x == x1:
                put_px(img, x, y, org[0])
                continue
            if x == x2:
                put_px(img, x, y, org[0])
                continue

            # Right side face threshold stepping up-right from (20,6) to (25,1)
            right_seam_x = 26 - y
            if y <= 5:
                if x < right_seam_x:
                    # 3/4 Cushion top plane in warm golden-orange fabric
                    if x == x1 + 1 or y == 1:
                        col = org[5] if x < 16 else org[4]
                    elif x + y < 18:
                        col = org[4]
                    else:
                        col = org[3]
                    put_px(img, x, y, col)
                elif x == right_seam_x:
                    # Right corded piping seam
                    put_px(img, x, y, org[4] if y <= 2 else org[3])
                else:
                    # Shaded right side cushion bolster
                    put_px(img, x, y, org[1] if y >= 4 else org[2])
            elif y == 6:
                if x < 20:
                    # Front corded piping seam between top plane and front face
                    put_px(img, x, y, org[5] if x < 14 else org[4])
                else:
                    put_px(img, x, y, org[2])
            elif y == 7:
                # Plump rounded front cushion face
                put_px(img, x, y, org[3] if x < 13 else org[2])

    # Extra shaded right bolster pixels so right cushion face meets right wooden apron cleanly
    put_px(img, 21, 6, org[1])
    put_px(img, 22, 6, org[0])
    put_px(img, 22, 5, org[1])
    put_px(img, 23, 5, org[0])
    put_px(img, 24, 4, org[1])
    put_px(img, 25, 3, org[1])

    # 7. Crisp maple-leaf fabric pattern across the orange cushion top & wrapping front skirt
    # Center prominent 5-lobed autumn crimson maple leaf on the 3/4 top plane (x = 11..19, y = 1..5)
    maple_leaf_dark = [
        (15, 1), (13, 1), (17, 1),
        (11, 2), (19, 2),
        (14, 5),
    ]
    maple_leaf_mid = [
        (13, 2), (14, 2), (16, 2), (17, 2),
        (12, 3), (13, 3), (14, 3), (16, 3), (17, 3), (18, 3),
        (13, 4), (14, 4), (16, 4),
    ]
    maple_leaf_vein = [
        (15, 2), (15, 3), (15, 4),
    ]
    for x, y in maple_leaf_mid:
        put_px(img, x, y, red[3])
    for x, y in maple_leaf_dark:
        put_px(img, x, y, mpl[2])
    for x, y in maple_leaf_vein:
        put_px(img, x, y, org[5])

    # Secondary smaller repeating maple-leaf fabric print motifs near corners & wrapping front edge
    for x, y in [(8, 4), (9, 4), (8, 5), (21, 2), (22, 2), (21, 3)]:
        put_px(img, x, y, red[3])
    for x, y in [(7, 4), (9, 3), (22, 1), (23, 2)]:
        put_px(img, x, y, mpl[3])
    # Fabric pattern wrapping onto front cushion face (y = 7)
    for x in (7, 8, 12, 13, 17, 18):
        put_px(img, x, 7, red[2] if x >= 17 else mpl[3])
    put_px(img, 8, 6, red[3])
    put_px(img, 17, 6, red[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-silver-leaf-wheelchair", (32, 32), make_silver_leaf_wheelchair()),
        ("fa-maple-wing-rocking-footrest", (32, 16), make_maple_wing_rocking_footrest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()