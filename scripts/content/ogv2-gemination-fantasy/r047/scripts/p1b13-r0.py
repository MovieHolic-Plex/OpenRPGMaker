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


def col(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(h) for shades in PALETTE.values() for h in shades}


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def add_contact_shadow(img, min_y):
    w, h = img.size
    px = img.load()
    to_shadow_core = []
    to_shadow_soft = []
    for y in range(min_y, h):
        for x in range(w):
            if px[x, y][3] == 255:
                if y + 1 < h and px[x, y + 1][3] == 0:
                    to_shadow_core.append((x, y + 1))
                if x + 1 < w and y + 1 < h and px[x + 1, y + 1][3] == 0:
                    to_shadow_soft.append((x + 1, y + 1))
    s_soft = col("pavement", 0)
    s_core = col("ink", 0)
    for x, y in to_shadow_soft:
        if px[x, y][3] == 0:
            px[x, y] = s_soft
    for x, y in to_shadow_core:
        if px[x, y][3] == 0 or px[x, y] == s_soft:
            px[x, y] = s_core


def draw_prayer_mat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Three thick golden reed braid lobes in 3/4 top-down perspective
    lobes = {
        1: (15.5, 8.2, 7.5, 5.1),   # Top braid lobe
        2: (9.2, 15.5, 7.2, 5.3),   # Left braid lobe
        3: (21.8, 15.5, 7.2, 5.3),  # Right braid lobe
    }

    def in_ellipse(x, y, cx, cy, rx, ry):
        return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0

    def in_top_notch(x, y):
        if y == 10 and 15 <= x <= 16:
            return True
        if y == 11 and 14 <= x <= 17:
            return True
        if y in (12, 13) and 13 <= x <= 18:
            return True
        if y in (14, 15) and 12 <= x <= 19:
            return True
        return False

    def in_tri_hole(x, y):
        if y == 13 and 15 <= x <= 16:
            return True
        if y == 14 and 14 <= x <= 17:
            return True
        if y == 15 and 13 <= x <= 18:
            return True
        return False

    top_mask = set()
    lobe_owner = {}

    for y in range(32):
        for x in range(32):
            if in_top_notch(x, y):
                continue
            in1 = in_ellipse(x, y, *lobes[1])
            in2 = in_ellipse(x, y, *lobes[2])
            in3 = in_ellipse(x, y, *lobes[3])
            in_bridge = in_ellipse(x, y, 15.5, 18.2, 5.5, 3.2)
            if not (in1 or in2 or in3 or in_bridge):
                continue
            top_mask.add((x, y))
            # Trefoil rotational over-under priority
            if in2 and (not in3 or x < 15) and (not in1 or y >= 10):
                lobe_owner[(x, y)] = 2
            elif in1 and (not in3 or y <= 12):
                lobe_owner[(x, y)] = 1
            elif in3 or in_bridge:
                lobe_owner[(x, y)] = 3
            else:
                lobe_owner[(x, y)] = 1

    # Extrude 3px downward for 3D front face thickness
    front_mask = set()
    for (x, y) in top_mask:
        for dz in (1, 2, 3):
            ny = y + dz
            if ny < 32 and (x, ny) not in top_mask and not in_tri_hole(x, ny):
                front_mask.add((x, ny))

    mat_mask = top_mask | front_mask

    # Paint 3D vertical front face of the golden reed braids
    for (x, y) in front_mask:
        twist = (x + y) % 3 == 0
        if y <= 13:
            # Inner front face of top braid seen above the central triangle opening
            c_idx = 1 if (twist or x >= 16) else 2
        else:
            if x < 11:
                c_idx = 2 if twist else 3
            elif x < 20:
                c_idx = 1 if twist else 2
            else:
                c_idx = 1
        put(img, x, y, col("yellow", c_idx))

    # Paint braided top surface with 3-strand herringbone plait texture
    for (x, y) in top_mask:
        lid = lobe_owner[(x, y)]
        cx, cy, rx, ry = lobes[lid]
        dx = (x - cx) / rx
        dy = (y - cy) / ry
        r = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)

        phase = ang * 6.0
        wave = math.sin(phase) if r >= 0.48 else math.sin(phase + math.pi)
        furrow = (0.38 <= r <= 0.58 and abs(wave) < 0.42) or (wave < -0.68)

        g_light = -0.50 * ((x - 15.5) / 13.0) - 0.60 * ((y - 12.0) / 10.0)
        l_light = -0.35 * dx - 0.45 * dy + 0.22 * max(0.0, wave)
        lit = g_light + l_light

        # Check trefoil overlap tuck seam
        seam_shadow = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) in lobe_owner and lobe_owner[(nx, ny)] != lid:
                other = lobe_owner[(nx, ny)]
                # Lower strand gets tucked shadow next to upper overlapping strand
                if (lid == 1 and other == 2) or (lid == 3 and other == 1) or (lid == 2 and other == 3):
                    seam_shadow = True

        if seam_shadow:
            c_idx = 1
        elif furrow:
            c_idx = 2 if lit > -0.15 else 1
        else:
            if lit > 0.58:
                c_idx = 5
            elif lit > 0.22:
                c_idx = 4
            elif lit > -0.22:
                c_idx = 3
            else:
                c_idx = 2

        # Crisp front-top edge highlight before dropping into front wall
        if (x, y + 1) in front_mask and not seam_shadow and x < 21 and y >= 17:
            c_idx = max(c_idx, 4 if x < 14 else 3)

        put(img, x, y, col("yellow", c_idx))

    # Material-specific dark outline around outer perimeter and central triangular hole
    for (x, y) in mat_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mat_mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, col("yellow", 0))

    # Bound green reed tips along the front (left-front, center-front, right-front bundles)
    def draw_bound_green_bundle(x0, y0, lean=0):
        # Tight cord binding band (2px tall, 6px wide including outline)
        draw.rectangle([x0, y0, x0 + 5, y0 + 1], fill=col("wood", 0))
        put(img, x0 + 1, y0, col("wood", 5))
        put(img, x0 + 2, y0, col("wood", 4))
        put(img, x0 + 3, y0, col("wood", 3))
        put(img, x0 + 4, y0, col("wood", 2))
        put(img, x0 + 1, y0 + 1, col("wood", 4))
        put(img, x0 + 2, y0 + 1, col("wood", 3))
        put(img, x0 + 3, y0 + 1, col("wood", 2))
        put(img, x0 + 4, y0 + 1, col("wood", 1))

        # Bound green reed tips projecting forward (4px tall striated stalks)
        stalk_shades = [
            [6, 4, 5, 3],
            [5, 3, 4, 2],
            [4, 2, 4, 2],
        ]
        for row_i, shades in enumerate(stalk_shades):
            ry = y0 + 2 + row_i
            sx = x0 + (lean if row_i >= 1 else 0)
            put(img, sx, ry, col("foliage", 0))
            put(img, sx + 5, ry, col("foliage", 0))
            for ci, s_idx in enumerate(shades):
                if lean > 0 and ci >= 2:
                    s_idx = max(1, s_idx - 1)
                put(img, sx + 1 + ci, ry, col("foliage", s_idx))

        # Tapered cut reed tip ends with foliage[0] outline
        by = y0 + 5
        bx = x0 + lean
        put(img, bx, by, col("foliage", 0))
        put(img, bx + 1, by, col("foliage", 4 if lean <= 0 else 3))
        put(img, bx + 2, by, col("foliage", 0))
        put(img, bx + 3, by, col("foliage", 3 if lean <= 0 else 2))
        put(img, bx + 4, by, col("foliage", 0))
        put(img, bx + 1, by + 1, col("foliage", 0))
        put(img, bx + 3, by + 1, col("foliage", 0))

    draw_bound_green_bundle(5, 21, lean=-1)
    draw_bound_green_bundle(13, 23, lean=0)
    draw_bound_green_bundle(21, 21, lean=1)

    add_contact_shadow(img, min_y=21)
    return img


def draw_offering_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Squat red lacquered offering box base (x = 5..26, y = 14..28)
    box_mask = set()
    y_bot_map = {}
    for x in range(5, 27):
        nx = (x - 15.5) / 11.0
        yb = int(round(25.8 + 2.2 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        y_bot_map[x] = yb
        for y in range(14, yb + 1):
            box_mask.add((x, y))

    for (x, y) in box_mask:
        yb = y_bot_map[x]
        if x in (5, 26) or y == yb:
            c_idx = 0
        elif y == yb - 1:
            # Stepped lacquer base foot groove
            c_idx = 2 if x < 14 else 1
        elif y == yb - 2:
            # Base molding highlight
            c_idx = 4 if x < 13 else (3 if x < 20 else 2)
        else:
            if x == 6:
                c_idx = 2
            elif x in (7, 8):
                c_idx = 5 if (x == 8 and 18 <= y <= 23) else 4
            elif x in (9, 10, 11):
                c_idx = 5 if (x == 9 and 18 <= y <= 21) else (4 if y < 22 else 3)
            elif x <= 15:
                c_idx = 3
            elif x <= 20:
                c_idx = 2
            elif x <= 24:
                c_idx = 1
            else:
                c_idx = 2
        put(img, x, y, col("red", c_idx))

    # 2. Broad green lid shaped like a tilted lotus seedpod overhanging the squat box
    ang = 0.12
    ca, sa = math.cos(ang), math.sin(ang)
    cx, cy = 15.5, 8.6

    def in_tilted_disk(px, py, a, b):
        dx = px - cx
        dy = py - cy
        rx_p = dx * ca + dy * sa
        ry_p = -dx * sa + dy * ca
        return (rx_p / a) ** 2 + (ry_p / b) ** 2 <= 1.0, rx_p, ry_p

    top_disk = set()
    disk_coords = {}
    for y in range(2, 18):
        for x in range(2, 30):
            inside, rx_p, ry_p = in_tilted_disk(x, y, 13.2, 5.0)
            if inside:
                top_disk.add((x, y))
                disk_coords[(x, y)] = (rx_p, ry_p)

    # Tapered conical lotus seedpod rim/skirt overhanging below the top disk
    pod_side = set()
    for y in range(3, 19):
        for x in range(2, 30):
            if (x, y) in top_disk:
                continue
            for s in (1, 2, 3):
                inside, _, _ = in_tilted_disk(x, y - s, 13.3 - 0.45 * s, 5.0 - 0.1 * s)
                if inside:
                    pod_side.add((x, y))
                    break

    lid_mask = top_disk | pod_side

    # Cast deep overhang shadow from broad green lid onto the squat red offering box
    lid_bot_by_x = {}
    for (x, y) in lid_mask:
        if x not in lid_bot_by_x or y > lid_bot_by_x[x]:
            lid_bot_by_x[x] = y

    for x in range(6, 26):
        if x in lid_bot_by_x:
            lb = lid_bot_by_x[x]
            if (x, lb + 1) in box_mask and lb + 1 < y_bot_map[x]:
                put(img, x, lb + 1, col("red", 0))
            if (x, lb + 2) in box_mask and lb + 2 < y_bot_map[x]:
                put(img, x, lb + 2, col("red", 1))
            if x >= 16 and (x, lb + 3) in box_mask and lb + 3 < y_bot_map[x]:
                put(img, x, lb + 3, col("red", 1))

    # Paint green lotus seedpod skirt (ribbed conical side)
    for (x, y) in pod_side:
        rib = (x + (1 if y >= 15 else 0)) % 3 == 0
        if x < 11:
            c_idx = 3 if rib else 4
        elif x < 20:
            c_idx = 2 if rib else 3
        else:
            c_idx = 1 if rib else 2
        put(img, x, y, col("foliage", c_idx))

    # Paint broad tilted lotus seedpod top plane
    for (x, y) in top_disk:
        rx_p, ry_p = disk_coords[(x, y)]
        d_val = rx_p + ry_p * 1.4
        if (x, y + 1) in pod_side:
            # Distinct front rim lip between top plane and overhanging conical side
            c_idx = 6 if x < 13 else (5 if x < 21 else 4)
        else:
            if d_val < -6.5:
                c_idx = 6
            elif d_val < -1.5:
                c_idx = 5
            elif d_val < 5.5:
                c_idx = 4
            else:
                c_idx = 3
        put(img, x, y, col("foliage", c_idx))

    # Lid outline in foliage[0]
    for (x, y) in lid_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in lid_mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, col("foliage", 0))

    # 3. Three deep dimples recessed into the lotus seedpod top plane
    def stamp_dimple(cx_d, cy_d, wide=False):
        w_extra = 1 if wide else 0
        # Top-left soft outer bevel
        put(img, cx_d - 1, cy_d - 1, col("foliage", 3))
        # Deep shadowed upper-left inner pit wall
        for dx in range(0, 2 + w_extra):
            put(img, cx_d + dx, cy_d - 1, col("foliage", 0))
        put(img, cx_d - 1, cy_d, col("foliage", 0))
        put(img, cx_d, cy_d, col("foliage", 0))
        put(img, cx_d + 1, cy_d, col("foliage", 1))
        if wide:
            put(img, cx_d + 2, cy_d, col("foliage", 1))
        put(img, cx_d + 2 + w_extra, cy_d, col("foliage", 2))
        # Lower pit floor catching bounced light
        put(img, cx_d, cy_d + 1, col("foliage", 1))
        put(img, cx_d + 1, cy_d + 1, col("foliage", 2))
        if wide:
            put(img, cx_d + 2, cy_d + 1, col("foliage", 3))
        # Sunlit bottom-right rim catchlight around the recessed cavity
        put(img, cx_d + 2 + w_extra, cy_d + 1, col("foliage", 6))
        for dx in range(0, 2 + w_extra):
            put(img, cx_d + dx, cy_d + 2, col("foliage", 6 if dx >= 1 else 5))

    stamp_dimple(10, 7, wide=False)
    stamp_dimple(19, 8, wide=False)
    stamp_dimple(14, 10, wide=True)

    # 4. Prominent brass latch centered in front (x = 13..18, y = 15..24)
    # Subtle drop shadow cast by raised brass plate onto red lacquer box
    for sy in range(17, 24):
        put(img, 19, sy, col("red", 0))
    put(img, 17, 24, col("red", 0))
    put(img, 18, 23, col("red", 0))

    latch_rows = {
        15: [(14, 0), (15, 4), (16, 3), (17, 0)],
        16: [(13, 0), (14, 5), (15, 4), (16, 3), (17, 2), (18, 0)],
        17: [(13, 0), (14, 4), (15, 5), (16, 4), (17, 2), (18, 0)],
        18: [(13, 0), (14, 3), (15, 4), (16, 3), (17, 1), (18, 0)],
        19: [(13, 0), (14, 3), (15, 0), (16, 2), (17, 1), (18, 0)],
        20: [(13, 0), (14, 2), (15, 0), (16, 3), (17, 1), (18, 0)],
        21: [(13, 0), (14, 1), (15, 2), (16, 1), (17, 1), (18, 0)],
        22: [(14, 0), (15, 2), (16, 1), (17, 0)],
        23: [(15, 0), (16, 0)],
    }
    for ly, entries in latch_rows.items():
        for lx, y_idx in entries:
            put(img, lx, ly, col("yellow", y_idx))

    add_contact_shadow(img, min_y=25)
    return img


def draw_purification_ewer():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. White glazed neck, plump belly, and foot ring (y = 11..28)
    profile_bounds = {
        11: (9, 22),
        12: (10, 21),
        13: (9, 22),
        14: (8, 23),
        15: (6, 25),
        16: (5, 26),
        17: (5, 26),
        18: (5, 26),
        19: (5, 26),
        20: (5, 26),
        21: (5, 26),
        22: (5, 26),
        23: (6, 25),
        24: (8, 23),
        25: (9, 22),
        26: (9, 22),
        27: (9, 22),
        28: (11, 20),
    }

    body_mask = set()
    for y, (xl, xr) in profile_bounds.items():
        for x in range(xl, xr + 1):
            body_mask.add((x, y))

    for (x, y) in body_mask:
        xl, xr = profile_bounds[y]
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if ny >= 12 and (nx, ny) not in body_mask:
                is_edge = True
                break
        if y == 28 or (y == 27 and x in (9, 10, 21, 22)) or x in (xl, xr):
            is_edge = True

        if is_edge:
            put(img, x, y, col("coolwhite", 0))
            continue

        if y in (12, 13):
            # Pinched neck shaded slightly under overhanging spouts/mouth
            c_idx = 3 if x < 14 else (2 if x < 18 else 1)
            put(img, x, y, col("coolwhite", c_idx))
        elif y == 25:
            # Foot collar crease
            c_idx = 2 if x < 15 else 1
            put(img, x, y, col("coolwhite", c_idx))
        elif y in (26, 27):
            # Glazed foot ring highlight & curve
            c_idx = 5 if x < 13 else (4 if x < 17 else (3 if x < 20 else 2))
            put(img, x, y, col("coolwhite", c_idx))
        else:
            # Spherical glazed white belly shading with top-left light & rim bounce
            dx = (x - 10.0) / 11.0
            dy = (y - 17.0) / 7.5
            d = math.hypot(dx, dy)
            if (x in (8, 9) and 16 <= y <= 18) or (x == 10 and y == 16) or (x == 8 and y == 20):
                put(img, x, y, col("white", 6))
            elif x == xr - 1 and 17 <= y <= 22:
                # Subtle ceramic reflected bounce light along right contour
                put(img, x, y, col("coolwhite", 2))
            elif d < 0.45:
                put(img, x, y, col("coolwhite", 5))
            elif d < 0.82:
                put(img, x, y, col("coolwhite", 4))
            elif d < 1.15:
                put(img, x, y, col("coolwhite", 3))
            elif d < 1.40:
                put(img, x, y, col("coolwhite", 2))
            else:
                put(img, x, y, col("coolwhite", 1))

    # 2. Top plane: open central mouth flanked by two broad pouring lips (x = 2..29, y = 3..12)
    cw = lambda i: col("coolwhite", i)
    w6 = col("white", 6)
    t1 = col("tile", 1)
    t2 = col("tile", 2)

    top_pixels = {
        3: [
            (12, cw(0)), (13, cw(0)), (14, cw(0)), (15, cw(0)),
            (16, cw(0)), (17, cw(0)), (18, cw(0)), (19, cw(0)),
        ],
        4: [
            (10, cw(0)), (11, cw(0)), (12, w6), (13, w6), (14, cw(5)), (15, cw(5)),
            (16, cw(5)), (17, cw(5)), (18, cw(4)), (19, cw(4)), (20, cw(0)), (21, cw(0)),
        ],
        5: [
            # Left lip top edge
            (4, cw(0)), (5, cw(0)), (6, cw(0)), (7, cw(0)), (8, cw(0)), (9, cw(0)), (10, cw(5)),
            # Open mouth upper inner wall
            (11, cw(0)), (12, cw(0)), (13, cw(1)), (14, cw(1)), (15, cw(1)),
            (16, cw(1)), (17, cw(2)), (18, cw(2)), (19, cw(3)), (20, cw(3)),
            # Right lip top edge
            (21, cw(4)), (22, cw(0)), (23, cw(0)), (24, cw(0)), (25, cw(0)), (26, cw(0)), (27, cw(0)),
        ],
        6: [
            # Left broad lip lit back rim
            (3, cw(0)), (4, w6), (5, w6), (6, cw(5)), (7, cw(5)), (8, cw(5)), (9, cw(4)), (10, cw(1)),
            # Deep open mouth cavity
            (11, cw(1)), (12, t2), (13, t1), (14, t1), (15, t1),
            (16, t1), (17, t1), (18, t2), (19, cw(2)), (20, cw(3)),
            # Right broad lip back rim
            (21, cw(3)), (22, cw(4)), (23, cw(5)), (24, cw(5)), (25, cw(4)), (26, cw(4)), (27, cw(4)), (28, cw(0)),
        ],
        7: [
            # Left broad pouring channel opening outward
            (2, cw(0)), (3, w6), (4, cw(3)), (5, cw(2)), (6, cw(2)), (7, cw(2)), (8, cw(1)), (9, cw(1)), (10, cw(2)),
            # Open mouth center continuous with both flanking channels
            (11, t2), (12, t2), (13, t1), (14, t1), (15, t1),
            (16, t1), (17, t1), (18, t2), (19, cw(2)), (20, cw(3)),
            # Right broad pouring channel catching top-left light
            (21, cw(3)), (22, cw(3)), (23, cw(4)), (24, cw(4)), (25, cw(4)), (26, cw(3)), (27, cw(3)), (28, cw(4)), (29, cw(0)),
        ],
        8: [
            # Left pouring channel concave floor
            (2, cw(0)), (3, cw(5)), (4, cw(4)), (5, cw(3)), (6, cw(3)), (7, cw(3)), (8, cw(2)), (9, cw(2)), (10, cw(2)),
            # Lower inner mouth throat
            (11, cw(2)), (12, t2), (13, t1), (14, t1), (15, t1),
            (16, t1), (17, t1), (18, t2), (19, cw(2)), (20, cw(2)),
            # Right pouring channel concave floor
            (21, cw(2)), (22, cw(3)), (23, cw(3)), (24, cw(3)), (25, cw(3)), (26, cw(2)), (27, cw(2)), (28, cw(3)), (29, cw(0)),
        ],
        9: [
            # Left broad lip front rim
            (3, cw(0)), (4, w6), (5, w6), (6, cw(5)), (7, cw(5)), (8, cw(5)), (9, cw(5)), (10, w6),
            # Central mouth front rim
            (11, w6), (12, w6), (13, cw(5)), (18, cw(5)), (19, cw(4)), (20, cw(4)),
            # Right broad lip front rim
            (21, cw(4)), (22, cw(4)), (23, cw(4)), (24, cw(4)), (25, cw(3)), (26, cw(3)), (27, cw(3)), (28, cw(0)),
        ],
        10: [
            # Left lip sculpted underside cheek
            (4, cw(0)), (5, cw(4)), (6, cw(4)), (7, cw(4)), (8, cw(5)), (9, cw(5)), (10, cw(4)),
            (11, cw(4)), (12, cw(4)), (13, cw(3)), (18, cw(3)), (19, cw(2)), (20, cw(2)),
            # Right lip sculpted underside cheek
            (21, cw(2)), (22, cw(2)), (23, cw(2)), (24, cw(2)), (25, cw(1)), (26, cw(1)), (27, cw(0)),
        ],
        11: [
            (6, cw(0)), (7, cw(0)), (8, cw(3)), (9, cw(4)), (10, cw(4)),
            (11, cw(3)), (12, cw(3)), (13, cw(2)), (18, cw(2)), (19, cw(2)), (20, cw(1)),
            (21, cw(1)), (22, cw(1)), (23, cw(1)), (24, cw(0)), (25, cw(0)),
        ],
        12: [
            (8, cw(0)), (9, cw(0)),
            (22, cw(0)), (23, cw(0)),
        ],
    }

    for ty, row_data in top_pixels.items():
        for tx, rgba in row_data:
            put(img, tx, ty, rgba)

    # 3. Parallax cast shadow of the arching front handle onto the white glazed belly
    handle_shadow = [
        (18, 12, 1),
        (18, 13, 1), (19, 13, 2),
        (19, 14, 2), (20, 14, 1),
        # 1px air-gap at x=19 across y=15..19 shows handle arching proud toward viewer
        (20, 15, 1), (21, 15, 2),
        (20, 16, 1), (21, 16, 2),
        (20, 17, 1), (21, 17, 2),
        (20, 18, 1), (21, 18, 2),
        (20, 19, 1), (21, 19, 2),
        (19, 20, 1), (20, 20, 2),
        (18, 21, 1), (19, 21, 1),
        (18, 22, 1), (19, 22, 2),
        (18, 23, 1),
        (17, 24, 1),
    ]
    for sx, sy, c_idx in handle_shadow:
        put(img, sx, sy, cw(c_idx))

    # 4. Single cobalt handle curving down the belly toward the viewer (foreshortened arch)
    bl = lambda i: col("blue", i)
    handle_rows = {
        9:  [(14, 0), (15, 3), (16, 2), (17, 0)],
        10: [(14, 0), (15, 5), (16, 4), (17, 0)],
        11: [(13, 0), (14, 5), (15, 5), (16, 4), (17, 3), (18, 0)],
        12: [(13, 0), (14, 5), (15, 4), (16, 4), (17, 3), (18, 0)],
        13: [(13, 0), (14, 4), (15, 5), (16, 4), (17, 2), (18, 0)],
        14: [(13, 0), (14, 4), (15, 4), (16, 3), (17, 2), (18, 0)],
        15: [(13, 0), (14, 4), (15, 3), (16, 3), (17, 2), (18, 0)],
        16: [(13, 0), (14, 3), (15, 4), (16, 3), (17, 2), (18, 0)],
        17: [(13, 0), (14, 3), (15, 3), (16, 2), (17, 1), (18, 0)],
        18: [(13, 0), (14, 3), (15, 2), (16, 2), (17, 1), (18, 0)],
        19: [(14, 0), (15, 2), (16, 1), (17, 0)],
        20: [(14, 0), (15, 2), (16, 1), (17, 0)],
        21: [(14, 0), (15, 1), (16, 1), (17, 0)],
        22: [(14, 0), (15, 3), (16, 2), (17, 0)],
        23: [(14, 0), (15, 1), (16, 1), (17, 0)],
        24: [(15, 0), (16, 0)],
    }
    for hy, entries in handle_rows.items():
        for hx, b_idx in entries:
            put(img, hx, hy, bl(b_idx))

    add_contact_shadow(img, min_y=26)
    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")
    px = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-braided-reed-prayer-mat": draw_prayer_mat(),
        "fa-lotus-seed-offering-box": draw_offering_box(),
        "fa-twin-spout-purification-ewer": draw_purification_ewer(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()