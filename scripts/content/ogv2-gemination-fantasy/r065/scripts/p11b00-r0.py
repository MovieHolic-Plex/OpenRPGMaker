import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def col(ramp, idx):
    return PALETTE[ramp][idx]


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: non-palette color {(r, g, b)} at ({x}, {y})")


def draw_poppy_seed_bin():
    rng = random.Random(4201)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Opaque soft contact shadow at y=15
    for x in range(2, 27):
        shade = 1 if x in (2, 3, 24, 25, 26) else 0
        put(img, x, 15, col("asphalt", shade))

    # 2. Left wooden stern / end wall (x=1..3)
    for y in range(5, 13):
        put(img, 1, y, col("wood", 0))
    put(img, 2, 4, col("wood", 0))
    for y in range(5, 9):
        put(img, 2, y, col("cedar", 5))
    put(img, 2, 9, col("cedar", 6))
    for y in range(10, 13):
        put(img, 2, y, col("wood", 3))
    put(img, 2, 13, col("wood", 0))

    put(img, 3, 3, col("cedar", 5))
    put(img, 3, 4, col("wood", 2))
    for y in range(5, 9):
        put(img, 3, y, col("wood", 3))
    put(img, 3, 9, col("cedar", 6))
    put(img, 3, 10, col("cedar", 4))
    put(img, 3, 11, col("wood", 2))
    put(img, 3, 12, col("cedar", 3))
    put(img, 3, 13, col("wood", 2))
    put(img, 3, 14, col("wood", 0))

    # 3. Main wooden trough body (x=4..21)
    for x in range(4, 22):
        # Back rim
        put(img, x, 3, col("cedar", 4 if x < 14 else 3))
        # Front top-lit rim
        rim_idx = 6 if x < 12 else (5 if x < 19 else 4)
        put(img, x, 9, col("cedar", rim_idx))
        # Upper front plank (y=10)
        if x == 11:
            put(img, x, 10, col("wood", 2))
        else:
            put(img, x, 10, col("cedar", 4 if x < 13 else 3))
        # Horizontal lap-strake plank seam (y=11)
        put(img, x, 11, col("wood", 2 if x < 17 else 1))
        # Lower front plank (y=12)
        if x == 15:
            put(img, x, 12, col("wood", 1))
        elif x < 12:
            put(img, x, 12, col("cedar", 3))
        elif x < 19:
            put(img, x, 12, col("wood", 4))
        else:
            put(img, x, 12, col("wood", 3))
        # Hull bottom bevel & dark wood outline (y=13..14)
        put(img, x, 13, col("wood", 2 if x < 15 else 1))
        put(img, x, 14, col("wood", 0))

    # Corner brass rivets on front face
    put(img, 4, 10, col("yellow", 3))
    put(img, 20, 10, col("yellow", 3))

    # 4. Tapered boat-shaped bow on right (x=22..30)
    bow_specs = [
        # (x, back_out, back_rim, front_rim, hull_shades, bot_y)
        (22, 2, 3, 8, [("cedar", 3), ("wood", 2), ("wood", 3), ("wood", 2), ("wood", 1)], 14),
        (23, 3, 4, 8, [("cedar", 3), ("wood", 2), ("wood", 3), ("wood", 1)], 13),
        (24, 3, 4, 8, [("wood", 4), ("wood", 2), ("wood", 2), ("wood", 1)], 13),
        (25, 4, 5, 7, [("wood", 4), ("wood", 2), ("wood", 2), ("wood", 1)], 12),
        (26, 4, 5, 7, [("wood", 4), ("wood", 2), ("wood", 1), ("wood", 1)], 12),
        (27, 4, 5, 7, [("wood", 3), ("wood", 2), ("wood", 1)], 11),
        (28, 5, 6, 7, [("wood", 2), ("wood", 1)], 10),
        (29, 5, 6, 7, [("wood", 1)], 9),
    ]
    for x, b_out, b_rim, f_rim, hull_list, bot_y in bow_specs:
        put(img, x, b_out, col("wood", 0))
        put(img, x, b_rim, col("cedar", 3 if x < 28 else 4))
        put(img, x, f_rim, col("cedar", 5 if x == 22 else (4 if x < 28 else 3)))
        for idx, (r_name, r_idx) in enumerate(hull_list):
            put(img, x, f_rim + 1 + idx, col(r_name, r_idx))
        put(img, x, bot_y, col("wood", 0))

    # Pointed prow tip at x=30
    for y in range(6, 9):
        put(img, 30, y, col("wood", 0))

    # 5. Sloped wooden lid propped open along back (x=3..21, y=0..3)
    put(img, 3, 1, col("wood", 0))
    put(img, 3, 2, col("wood", 0))
    for x in range(4, 15):
        put(img, x, 0, col("wood", 0))
        put(img, x, 1, col("cedar", 6 if x < 10 else 5))
        put(img, x, 2, col("wood", 1 if x in (8, 13) else 3))
    for x in range(15, 21):
        put(img, x, 1, col("wood", 0))
        put(img, x, 2, col("cedar", 4))
        put(img, x, 3, col("wood", 2))
    put(img, 21, 2, col("wood", 0))

    # Brass hinges & left wooden prop stick
    put(img, 7, 3, col("yellow", 4))
    put(img, 17, 3, col("yellow", 4))
    put(img, 5, 2, col("cedar", 4))
    put(img, 4, 3, col("cedar", 5))
    put(img, 4, 4, col("cedar", 3))

    # 6. Mound of dark blue-grey / blue-black poppy seeds inside trough
    seed_cols = [
        col("kawara", 0),
        col("kawara", 1),
        col("kawara", 2),
        col("tile", 2),
        col("kawara", 3),
        col("kawara", 4),
        col("tile", 4),
        col("kawara", 5),
    ]
    for x in range(4, 28):
        if x <= 21:
            y_min = 3 if 7 <= x <= 14 else 4
            y_max = 8
        elif x == 22:
            y_min, y_max = 4, 7
        elif x <= 24:
            y_min, y_max = 5, 7
        elif x <= 26:
            y_min, y_max = 6, 6
        else:
            put(img, 27, 6, col("wood", 2))
            continue

        for y in range(y_min, y_max + 1):
            if (x, y) in ((4, 4), (7, 3)):
                continue
            # Mound highlight centered on upper-left heap around (10, 4.5)
            dist = math.hypot((x - 10.0) / 7.5, (y - 4.5) / 2.8)
            grain = ((x * 11 + y * 17 + rng.randint(0, 1)) % 4)
            if y == y_max or x == 4:
                # Deep crevice contrast against wooden walls/front rim
                c_idx = 0 if (x + y) % 2 == 0 else 1
            elif dist < 0.55:
                c_idx = [3, 5, 4, 7][grain]
            elif dist < 0.95:
                c_idx = [2, 4, 3, 5][grain]
            else:
                c_idx = [0, 2, 1, 3][grain]
            put(img, x, y, seed_cols[c_idx])

    # 7. Dry crowned poppy seed pods lying on top & resting across pointed bow
    # Small dry pod lying on top of the left-center seed mound (x=9..14, y=4..6)
    put(img, 9, 5, col("straw", 2))
    put(img, 10, 4, col("straw", 0))
    put(img, 11, 4, col("straw", 4))
    put(img, 12, 4, col("straw", 0))
    put(img, 10, 5, col("straw", 4))
    put(img, 11, 5, col("straw", 5))
    put(img, 12, 5, col("straw", 3))
    put(img, 10, 6, col("straw", 0))
    put(img, 11, 6, col("straw", 1))
    put(img, 12, 6, col("straw", 0))
    put(img, 13, 5, col("straw", 2))
    put(img, 14, 4, col("straw", 4))
    put(img, 14, 5, col("straw", 0))
    put(img, 14, 6, col("straw", 3))
    for sx in range(10, 14):
        put(img, sx, 7, col("kawara", 0))

    def draw_broad_pod(sx, sy):
        # Stem (2px)
        put(img, sx, sy + 2, col("straw", 1))
        put(img, sx + 1, sy + 2, col("straw", 3))
        # Swollen round capsule (5x4)
        for dx in range(3, 6):
            put(img, sx + dx, sy, col("straw", 0))
        put(img, sx + 2, sy + 1, col("straw", 0))
        put(img, sx + 3, sy + 1, col("straw", 5))
        put(img, sx + 4, sy + 1, col("cream", 5))
        put(img, sx + 5, sy + 1, col("straw", 4))
        put(img, sx + 6, sy + 1, col("straw", 2))

        put(img, sx + 2, sy + 2, col("straw", 3))
        put(img, sx + 3, sy + 2, col("straw", 4))
        put(img, sx + 4, sy + 2, col("straw", 3))
        put(img, sx + 5, sy + 2, col("straw", 2))
        put(img, sx + 6, sy + 2, col("straw", 1))

        put(img, sx + 2, sy + 3, col("straw", 0))
        put(img, sx + 3, sy + 3, col("straw", 0))
        put(img, sx + 4, sy + 3, col("straw", 1))
        put(img, sx + 5, sy + 3, col("straw", 0))
        # Constricted neck + broad notched crown (x+7..x+9)
        put(img, sx + 7, sy + 1, col("straw", 2))
        put(img, sx + 7, sy + 2, col("straw", 1))
        put(img, sx + 8, sy, col("straw", 0))
        put(img, sx + 8, sy + 1, col("straw", 5))
        put(img, sx + 8, sy + 2, col("straw", 3))
        put(img, sx + 8, sy + 3, col("straw", 0))
        put(img, sx + 9, sy, col("straw", 4))
        put(img, sx + 9, sy + 1, col("straw", 0))
        put(img, sx + 9, sy + 2, col("straw", 4))
        put(img, sx + 9, sy + 3, col("straw", 0))

    # Broad pod 1 (upper bow) & Broad pod 2 (lower pointed bow)
    draw_broad_pod(16, 2)
    draw_broad_pod(18, 6)
    put(img, 22, 10, col("wood", 1))
    put(img, 23, 10, col("wood", 1))

    return img


def draw_potion_flask(img, cx, ty, ramp):
    # Row 0: cork stopper top (3px)
    put(img, cx - 1, ty, col("cedar", 4))
    put(img, cx, ty, col("cedar", 5))
    put(img, cx + 1, ty, col("cedar", 1))

    # Row 1: flared glass lip around cork (5px)
    put(img, cx - 2, ty + 1, col("glass", 1))
    put(img, cx - 1, ty + 1, col("glass", 5))
    put(img, cx, ty + 1, col("cedar", 3))
    put(img, cx + 1, ty + 1, col("glass", 4))
    put(img, cx + 2, ty + 1, col("glass", 0))

    # Row 2: constricted glass neck (3px)
    put(img, cx - 1, ty + 2, col("glass", 1))
    put(img, cx, ty + 2, col("glass", 4))
    put(img, cx + 1, ty + 2, col("glass", 0))

    # Row 3: upper shoulder & liquid meniscus (5px)
    put(img, cx - 2, ty + 3, col(ramp, 0))
    put(img, cx - 1, ty + 3, col("coolwhite", 5))
    put(img, cx, ty + 3, col(ramp, 5))
    put(img, cx + 1, ty + 3, col(ramp, 4))
    put(img, cx + 2, ty + 3, col(ramp, 0))

    # Row 4: wide squat shoulder with bright specular reflection (7px)
    put(img, cx - 3, ty + 4, col(ramp, 0))
    put(img, cx - 2, ty + 4, col("coolwhite", 5))
    put(img, cx - 1, ty + 4, col(ramp, 5))
    put(img, cx, ty + 4, col(ramp, 4))
    put(img, cx + 1, ty + 4, col(ramp, 3))
    put(img, cx + 2, ty + 4, col(ramp, 2))
    put(img, cx + 3, ty + 4, col(ramp, 0))

    # Row 5: squat belly middle (7px)
    put(img, cx - 3, ty + 5, col(ramp, 0))
    put(img, cx - 2, ty + 5, col(ramp, 4))
    put(img, cx - 1, ty + 5, col(ramp, 4))
    put(img, cx, ty + 5, col(ramp, 3))
    put(img, cx + 1, ty + 5, col(ramp, 2))
    put(img, cx + 2, ty + 5, col(ramp, 1))
    put(img, cx + 3, ty + 5, col(ramp, 0))

    # Row 6: squat belly lower (7px)
    put(img, cx - 3, ty + 6, col(ramp, 0))
    put(img, cx - 2, ty + 6, col(ramp, 3))
    put(img, cx - 1, ty + 6, col(ramp, 2))
    put(img, cx, ty + 6, col(ramp, 2))
    put(img, cx + 1, ty + 6, col(ramp, 1))
    put(img, cx + 2, ty + 6, col(ramp, 1))
    put(img, cx + 3, ty + 6, col(ramp, 0))

    # Row 7: rounded bottom inside notch (5px)
    put(img, cx - 2, ty + 7, col(ramp, 0))
    put(img, cx - 1, ty + 7, col(ramp, 2))
    put(img, cx, ty + 7, col(ramp, 1))
    put(img, cx + 1, ty + 7, col(ramp, 1))
    put(img, cx + 2, ty + 7, col(ramp, 0))

    # Row 8: bottom outline seated in notch (3px)
    for dx in (-1, 0, 1):
        put(img, cx + dx, ty + 8, col(ramp, 0))


def draw_potion_sample_carousel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under turntable pedestal
    for y in range(27, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.2) ** 2 + ((y - 29.0) / 1.8) ** 2
            if d <= 0.65:
                put(img, x, y, col("asphalt", 0))
            elif d <= 1.0:
                put(img, x, y, col("asphalt", 1))

    # 2. Turned wooden swivel pedestal base
    for y in range(25, 29):
        for x in range(10, 22):
            d = ((x - 15.5) / 5.5) ** 2 + ((y - 27.0) / 1.9) ** 2
            if d <= 1.0:
                if d > 0.72 or y == 28:
                    put(img, x, y, col("wood", 0))
                elif x <= 13:
                    put(img, x, y, col("wood", 3))
                elif x <= 16:
                    put(img, x, y, col("wood", 2))
                else:
                    put(img, x, y, col("wood", 1))

    # 3. Thick 3/4 wooden turntable disk + gleaming brass outer rim
    cx_t, cy_t = 15.5, 16.0
    rx_t, ry_t = 13.0, 7.2
    thickness = 4

    def top_dist(px, py):
        return ((px - cx_t) / rx_t) ** 2 + ((py - cy_t) / ry_t) ** 2

    in_slab = set()
    in_top = set()
    for y in range(7, 29):
        for x in range(2, 30):
            if top_dist(x, y) <= 1.0:
                in_top.add((x, y))
                in_slab.add((x, y))
            else:
                for dy in range(1, thickness + 1):
                    if top_dist(x, y - dy) <= 1.0:
                        in_slab.add((x, y))
                        break

    for (x, y) in sorted(in_slab):
        is_edge = any((x + dx, y + dy) not in in_slab for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if (x, y) in in_top:
            td = top_dist(x, y)
            if is_edge and y <= 16:
                put(img, x, y, col("straw", 0))
            elif td > 0.83:
                # Top bevel of outer brass retaining rim
                if x <= 10 and y >= 15:
                    put(img, x, y, col("cream", 5))
                elif x <= 15:
                    put(img, x, y, col("straw", 4))
                elif x <= 21:
                    put(img, x, y, col("yellow", 3))
                else:
                    put(img, x, y, col("straw", 2))
            else:
                # Polished wooden turntable top plane with planks & lathe ring
                ring = 0.20 <= td <= 0.27
                seam = (y in (12, 15, 18, 21))
                light = (15.5 - x) * 0.6 + (16.0 - y) * 1.1
                if seam or ring:
                    c_val = col("cedar", 2) if light > 0 else col("wood", 2)
                elif light > 5.0:
                    c_val = col("cedar", 5)
                elif light > 0.5:
                    c_val = col("cedar", 4)
                elif light > -4.5:
                    c_val = col("cedar", 3)
                else:
                    c_val = col("wood", 4)
                put(img, x, y, c_val)
        else:
            # Front 3D cylinder thickness wall (brass band upper, thick hardwood lower)
            t_norm = min(1.0, ((x - cx_t) / rx_t) ** 2)
            y_front = cy_t + ry_t * math.sqrt(max(0.0, 1.0 - t_norm))
            depth = y - y_front
            if (x, y + 1) not in in_slab:
                put(img, x, y, col("wood", 0))
            elif depth <= 2.05:
                # Gleaming metallic brass rim band
                if (x - 1, y) not in in_slab or (x + 1, y) not in in_slab:
                    put(img, x, y, col("straw", 0))
                elif x <= 6:
                    put(img, x, y, col("yellow", 3))
                elif x <= 11:
                    put(img, x, y, col("cream", 5) if depth <= 1.1 else col("straw", 4))
                elif x <= 16:
                    put(img, x, y, col("straw", 4) if depth <= 1.1 else col("yellow", 3))
                elif x <= 21:
                    put(img, x, y, col("yellow", 3) if depth <= 1.1 else col("straw", 2))
                elif x <= 25:
                    put(img, x, y, col("straw", 2))
                else:
                    put(img, x, y, col("straw", 1))
            else:
                # Thick wooden slab edge with subtle vertical wood grain
                if (x - 1, y) not in in_slab or (x + 1, y) not in in_slab:
                    put(img, x, y, col("wood", 0))
                elif x <= 10:
                    put(img, x, y, col("wood", 3 if x == 7 else 4))
                elif x <= 17:
                    put(img, x, y, col("wood", 2 if x == 14 else 3))
                elif x <= 23:
                    put(img, x, y, col("wood", 1 if x == 21 else 2))
                else:
                    put(img, x, y, col("wood", 1))

    # 4. Carve 6 deep semicircular bottle notches around the turntable edge
    notches = [
        (10.0, 10.5),
        (21.0, 10.5),
        (4.5, 15.5),
        (26.5, 15.5),
        (10.0, 21.5),
        (21.0, 21.5),
    ]
    for nx, ny in notches:
        for y in range(int(ny) - 3, int(ny) + 4):
            for x in range(int(nx) - 4, int(nx) + 5):
                if (x, y) in in_slab:
                    nd = ((x - nx) / 3.8) ** 2 + ((y - ny) / 2.2) ** 2
                    if nd <= 0.62:
                        put(img, x, y, col("wood", 1))
                    elif nd <= 1.0:
                        put(img, x, y, col("wood", 0))
        # Cast shadow from bottle onto turntable top
        sx, sy = int(round(nx + 3.5)), int(round(ny + 0.5))
        if (sx, sy) in in_top:
            put(img, sx, sy, col("wood", 2))

    # 5. Back row potion flasks (Back-Left: Pink/Violet, Back-Right: Orange/Amber)
    draw_potion_flask(img, 10, 3, "pink")
    draw_potion_flask(img, 21, 3, "orange")

    # 6. Short central turned handle / spindle in the middle of the turntable (x=13..18, y=10..16)
    put(img, 18, 15, col("wood", 2))
    put(img, 18, 16, col("wood", 1))
    put(img, 17, 17, col("wood", 2))
    # Brass base mounting flange
    put(img, 14, 15, col("straw", 0))
    put(img, 15, 15, col("straw", 4))
    put(img, 16, 15, col("yellow", 3))
    put(img, 17, 15, col("straw", 0))
    put(img, 14, 16, col("straw", 0))
    put(img, 15, 16, col("yellow", 3))
    put(img, 16, 16, col("straw", 2))
    put(img, 17, 16, col("straw", 0))
    # Short vertical wood spindle
    for y in range(12, 15):
        put(img, 14, y, col("darkwood", 0))
        put(img, 15, y, col("wood", 5))
        put(img, 16, y, col("wood", 2))
        put(img, 17, y, col("darkwood", 0))
    # Brass T-knob grip at top
    put(img, 14, 10, col("straw", 0))
    put(img, 15, 10, col("cream", 5))
    put(img, 16, 10, col("straw", 4))
    put(img, 17, 10, col("straw", 0))
    put(img, 13, 11, col("straw", 0))
    put(img, 14, 11, col("cream", 5))
    put(img, 15, 11, col("straw", 4))
    put(img, 16, 11, col("yellow", 3))
    put(img, 17, 11, col("straw", 2))
    put(img, 18, 11, col("straw", 0))
    put(img, 13, 12, col("straw", 0))
    put(img, 18, 12, col("straw", 0))

    # 7. Side row potion flasks (Mid-Left: Yellow, Mid-Right: Green, shoulders projecting past rim)
    draw_potion_flask(img, 4, 8, "yellow")
    draw_potion_flask(img, 27, 8, "green")

    # 8. Foreground potion flasks (Front-Left: Red, Front-Right: Blue, nestled in front notches)
    draw_potion_flask(img, 10, 14, "red")
    draw_potion_flask(img, 21, 14, "blue")

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-poppy-seed-bin", (32, 16), draw_poppy_seed_bin()),
        ("fa-potion-sample-carousel", (32, 32), draw_potion_sample_carousel()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size, sprite_id)
        image.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()