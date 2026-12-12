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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def apply_outlined_shape(img, coords_to_color, outline_rgba):
    shape = set(coords_to_color.keys())
    for (x, y), col in coords_to_color.items():
        if (
            (x - 1, y) not in shape
            or (x + 1, y) not in shape
            or (x, y - 1) not in shape
            or (x, y + 1) not in shape
        ):
            put_px(img, x, y, outline_rgba)
        else:
            put_px(img, x, y, col)


def rotated_ellipse_dist(x, y, cx, cy, rx, ry, angle_deg):
    rad = math.radians(angle_deg)
    ca, sa = math.cos(rad), math.sin(rad)
    dx, dy = x - cx, y - cy
    ux = dx * ca + dy * sa
    uy = -dx * sa + dy * ca
    return math.hypot(ux / rx, uy / ry), ux, uy


def draw_pink_grapefruit_half_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(101)

    yel = PAL["yellow"]
    pnk = PAL["pink"]
    crm = PAL["cream"]
    sol = PAL["soil"]
    fol = PAL["foliage"]
    asp = PAL["asphalt"]

    # 1. Ground contact shadow
    for y in range(23, 31):
        for x in range(4, 28):
            d = math.hypot((x - 15.5) / 11.2, (y - 26.8) / 3.4)
            if d <= 1.0:
                put_px(img, x, y, asp[0] if d < 0.74 else asp[1])

    # 2. Ceramic grapefruit bowl silhouette (top ellipse + rounded lower rind)
    cx, cy = 15.5, 13.0
    rx, ry = 13.2, 7.2
    bowl_mask = set()
    top_mask = set()

    for y in range(5, 30):
        for x in range(2, 30):
            dx = (x - cx) / rx
            dy_top = (y - cy) / ry
            r_top = math.hypot(dx, dy_top)
            if r_top <= 1.0:
                bowl_mask.add((x, y))
                top_mask.add((x, y))
            elif abs(dx) <= 1.0 and y >= cy:
                span = math.sqrt(max(0.0, 1.0 - dx * dx))
                y_bot = cy + 15.3 * (span ** 0.56)
                if y <= y_bot:
                    bowl_mask.add((x, y))

    # Render front ceramic rind
    for (x, y) in bowl_mask:
        is_outer = (
            (x - 1, y) not in bowl_mask
            or (x + 1, y) not in bowl_mask
            or (x, y - 1) not in bowl_mask
            or (x, y + 1) not in bowl_mask
        )
        if is_outer:
            put_px(img, x, y, yel[0])
            continue
        if (x, y) in top_mask:
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / 15.5
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        light = -0.58 * nx - 0.45 * ny + 0.68 * nz

        if light > 0.56:
            c = yel[4]
        elif light > 0.25:
            c = yel[3]
        elif light > -0.06:
            c = yel[2]
        else:
            c = yel[1]

        # Subtle citrus ceramic dimple texture
        if (x * 3 + y * 5) % 11 == 0 and y < 26:
            if c == yel[4]:
                c = yel[3]
            elif c == yel[3]:
                c = yel[2]
            elif c == yel[2] and light > 0.0:
                c = yel[3]

        put_px(img, x, y, c)

    # Glossy ceramic rind specular highlight on front-left belly
    for gx, gy in [(5, 17), (6, 18), (7, 19), (8, 19), (9, 20), (6, 19), (7, 20)]:
        if (gx, gy) in bowl_mask and (gx, gy) not in top_mask:
            put_px(img, gx, gy, yel[5])

    # 3. Cut top face: yellow peel lip, cream pith, broad pink segmented rim, dark soil
    num_segments = 10
    seg_step = (2.0 * math.pi) / num_segments

    for (x, y) in top_mask:
        is_outer = (
            (x - 1, y) not in bowl_mask
            or (x + 1, y) not in bowl_mask
            or (x, y - 1) not in bowl_mask
            or (x, y + 1) not in bowl_mask
        )
        if is_outer:
            put_px(img, x, y, yel[0])
            continue

        dx = (x - cx) / rx
        dy = (y - cy) / ry
        r = math.hypot(dx, dy)

        # Front lip separation from lower yellow bowl
        is_front_edge = (x, y + 1) not in top_mask and y > cy

        if r >= 0.89 or is_front_edge:
            if dx + dy < -0.25:
                c = yel[5] if dx < -0.35 else yel[4]
            elif dx < 0.25:
                c = yel[4]
            else:
                c = yel[3]
            put_px(img, x, y, c)
        elif r >= 0.81:
            # Pale ceramic pith ring
            c = crm[5] if (dx + dy < 0.1) else (crm[4] if dx < 0.45 else crm[3])
            put_px(img, x, y, c)
        elif r >= 0.43:
            # Broad pink segmented rim
            ang = math.atan2(dy, dx) + math.pi + 0.14
            seg_pos = (ang % seg_step) / seg_step
            spoke_dist = min(seg_pos, 1.0 - seg_pos) * r

            # Scalloped pith corners between grapefruit segments
            if r > 0.75 and spoke_dist < 0.065:
                put_px(img, x, y, crm[4] if dx + dy < 0.2 else crm[3])
            elif spoke_dist < 0.036:
                # Segment membrane divider
                put_px(img, x, y, crm[4] if r > 0.62 else pnk[4])
            elif r < 0.48:
                # Inner rim outline bordering the dark soil cavity
                put_px(img, x, y, pnk[0] if (dx + dy < 0.1) else pnk[1])
            else:
                # Plump pink citrus segment flesh
                if spoke_dist < 0.075 or r > 0.77:
                    c = pnk[2] if (dx + dy > 0.2) else pnk[3]
                else:
                    c = pnk[4] if (dx * 0.4 + dy * 0.6 > -0.15) else pnk[3]
                    if (x + y * 2) % 5 == 0 and 0.54 < r < 0.73:
                        c = pnk[5]
                    elif (x * 2 + y) % 6 == 0:
                        c = pnk[2]
                put_px(img, x, y, c)
        else:
            # Recessed dark soil center
            if dx * 0.45 + dy * 0.75 < -0.14 or r > 0.38:
                c = sol[0]
            else:
                v = rng.random()
                if v < 0.28:
                    c = sol[0]
                elif v < 0.72:
                    c = sol[1]
                elif v < 0.92:
                    c = sol[2]
                else:
                    c = sol[3]
            put_px(img, x, y, c)

    # Soil shadow directly beneath sprout
    for sx in range(12, 20):
        for sy in range(12, 15):
            if math.hypot((sx - 15.5) / 3.8, (sy - 13.2) / 1.4) <= 1.0:
                put_px(img, sx, sy, sol[0])

    # 4. Short sprout stem & two thick green seed leaves (cotyledons)
    stem_pixels = {
        (14, 11): fol[0], (14, 12): fol[0], (14, 13): fol[0],
        (15, 10): fol[4], (15, 11): fol[5], (15, 12): fol[4], (15, 13): fol[3],
        (16, 10): fol[3], (16, 11): fol[3], (16, 12): fol[2], (16, 13): fol[1],
        (17, 11): fol[0], (17, 12): fol[0], (17, 13): fol[0],
    }
    for (sx, sy), col in stem_pixels.items():
        put_px(img, sx, sy, col)

    # Left thick seed leaf (angling up-left)
    left_leaf = {}
    for y in range(2, 12):
        for x in range(5, 16):
            d_top, ux, uy = rotated_ellipse_dist(x, y, 10.3, 6.2, 4.9, 3.1, 28.0)
            d_bot, _, _ = rotated_ellipse_dist(x, y - 0.9, 10.3, 6.2, 4.9, 3.1, 28.0)
            if d_top <= 1.0:
                if abs(uy) < 0.48 and ux > -3.2:
                    c = fol[3]  # central midrib groove
                elif uy < -0.4 and ux < 1.2:
                    c = fol[6] if (d_top < 0.68 and ux < 0.2) else fol[5]
                elif uy < 0.6:
                    c = fol[5] if ux < -0.5 else fol[4]
                else:
                    c = fol[3]
                left_leaf[(x, y)] = c
            elif d_bot <= 1.0:
                # Fleshy cotyledon lower rim thickness
                left_leaf[(x, y)] = fol[2] if x < 11 else fol[1]

    apply_outlined_shape(img, left_leaf, fol[0])

    # Right thick seed leaf (angling up-right)
    right_leaf = {}
    for y in range(3, 13):
        for x in range(15, 27):
            d_top, ux, uy = rotated_ellipse_dist(x, y, 20.6, 7.0, 4.9, 3.1, -24.0)
            d_bot, _, _ = rotated_ellipse_dist(x, y - 0.9, 20.6, 7.0, 4.9, 3.1, -24.0)
            if d_top <= 1.0:
                if abs(uy) < 0.48 and ux < 3.2:
                    c = fol[2]  # central midrib groove
                elif uy < -0.35 and ux < 1.5:
                    c = fol[6] if (d_top < 0.62 and ux < 0.2) else fol[5]
                elif uy < 0.55:
                    c = fol[4]
                else:
                    c = fol[3]
                right_leaf[(x, y)] = c
            elif d_bot <= 1.0:
                right_leaf[(x, y)] = fol[1] if x > 20 else fol[2]

    apply_outlined_shape(img, right_leaf, fol[0])

    return img


def draw_v_block_back(img, x0, wod):
    # Back horn of low V-shaped wooden block rising behind the daikon
    pixels = {
        (4, 1): wod[0], (5, 1): wod[0], (6, 1): wod[0],
        (3, 2): wod[0], (4, 2): wod[6], (5, 2): wod[6], (6, 2): wod[5], (7, 2): wod[0],
        (3, 3): wod[0], (4, 3): wod[5], (5, 3): wod[4], (6, 3): wod[3], (7, 3): wod[0],
        (2, 4): wod[0], (3, 4): wod[4], (4, 4): wod[3], (5, 4): wod[3], (6, 4): wod[2], (7, 4): wod[0],
        (2, 5): wod[0], (3, 5): wod[3], (4, 5): wod[2], (5, 5): wod[2], (6, 5): wod[1], (7, 5): wod[0],
    }
    for (dx, y), col in pixels.items():
        put_px(img, x0 + dx, y, col)


def draw_v_block_front(img, x0, wod):
    # Front V-horn & 3D wooden base overlapping the daikon's lower edge
    pixels = {
        # Top lip of front V-horn
        (0, 8): wod[0], (1, 8): wod[0], (2, 8): wod[0], (3, 8): wod[0],
        (0, 9): wod[0], (1, 9): wod[6], (2, 9): wod[6], (3, 9): wod[5], (4, 9): wod[0],
        # Sloping V-notch inner cheek & upper front face
        (0, 10): wod[0], (1, 10): wod[5], (2, 10): wod[4], (3, 10): wod[4], (4, 10): wod[5], (5, 10): wod[0],
        # Front face (dx=1..4) + shaded right side face (dx=5..6)
        (0, 11): wod[0], (1, 11): wod[4], (2, 11): wod[4], (3, 11): wod[3], (4, 11): wod[3], (5, 11): wod[2], (6, 11): wod[2], (7, 11): wod[0],
        (0, 12): wod[0], (1, 12): wod[4], (2, 12): wod[3], (3, 12): wod[3], (4, 12): wod[2], (5, 12): wod[2], (6, 12): wod[1], (7, 12): wod[0],
        (0, 13): wod[0], (1, 13): wod[3], (2, 13): wod[2], (3, 13): wod[2], (4, 13): wod[1], (5, 13): wod[1], (6, 13): wod[0],
        (0, 14): wod[0], (1, 14): wod[0], (2, 14): wod[0], (3, 14): wod[0], (4, 14): wod[0], (5, 14): wod[0],
    }
    for (dx, y), col in pixels.items():
        put_px(img, x0 + dx, y, col)


def draw_radish_wash_cradle():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))

    wht = PAL["white"]
    wod = PAL["wood"]
    fol = PAL["foliage"]
    mid = PAL["midori"]
    asp = PAL["asphalt"]

    # 1. Contact shadows under V-blocks, suspended daikon, and spilling greens
    for x in range(9, 18):
        put_px(img, x, 14, asp[1] if x in (9, 17) else asp[0])
        if 10 <= x <= 16:
            put_px(img, x, 15, asp[1] if x in (10, 16) else asp[0])
    for x in range(22, 31):
        put_px(img, x, 14, asp[1] if x in (22, 30) else asp[0])
        if 23 <= x <= 29:
            put_px(img, x, 15, asp[1] if x in (23, 29) else asp[0])
    for x in range(18, 22):
        put_px(img, x, 13, asp[1])
    for x in range(4, 9):
        put_px(img, x, 12, asp[1])
    for y in range(12, 16):
        for x in range(33, 46):
            d = math.hypot((x - 39.0) / 6.2, (y - 13.6) / 1.8)
            if d <= 1.0:
                put_px(img, x, y, asp[0] if d < 0.68 else asp[1])

    # 2. Back wings of the two V-shaped wooden blocks
    draw_v_block_back(img, 10, wod)
    draw_v_block_back(img, 23, wod)

    # 3. Long white daikon body tapering left (x=1..33), green neck on right (x=30..33)
    # Define vertical bounds (y_top, y_bot) inclusive per column
    bounds = {}
    bounds[1] = (8, 8)
    bounds[2] = (7, 9)
    bounds[3] = (7, 9)
    bounds[4] = (7, 10)
    bounds[5] = (6, 10)
    bounds[6] = (6, 10)
    bounds[7] = (6, 10)
    bounds[8] = (5, 10)
    bounds[9] = (5, 10)
    bounds[10] = (5, 10)
    bounds[11] = (5, 10)
    bounds[12] = (4, 10)
    for x in range(13, 31):
        bounds[x] = (4, 11)
    bounds[31] = (4, 11)
    bounds[32] = (4, 10)
    bounds[33] = (5, 10)

    for x, (yt, yb) in bounds.items():
        is_neck = x >= 30
        out_col = mid[0] if x >= 31 else wht[0]
        if yt == yb:
            put_px(img, x, yt, out_col)
            continue

        for y in range(yt, yb + 1):
            if y == yt or y == yb:
                put_px(img, x, y, out_col)
                continue

            # Normalized vertical position inside cylinder [0.0 .. 1.0]
            t = (y - (yt + 1)) / max(1.0, float((yb - 1) - (yt + 1)))

            if not is_neck:
                if t <= 0.18:
                    c = wht[5] if x < 10 else wht[6]
                elif t <= 0.42:
                    c = wht[6]
                elif t <= 0.65:
                    c = wht[5]
                elif t <= 0.85:
                    c = wht[4]
                else:
                    # Ambient occlusion near the wooden V-notches
                    in_cradle = (10 <= x <= 16) or (23 <= x <= 29)
                    c = wht[1] if in_cradle else wht[2]

                # Subtle root lenticel texture scars
                if (x, y) in [(9, 8), (15, 7), (19, 6), (21, 9), (26, 7), (28, 9)]:
                    c = wht[4] if c in (wht[6], wht[5]) else wht[3]
            else:
                # Pale green aokubi daikon neck transition (x=30..33)
                if x == 30:
                    if t <= 0.35:
                        c = mid[7]
                    elif t <= 0.72:
                        c = wht[4] if (y % 2 == 0) else mid[6]
                    else:
                        c = mid[5]
                else:
                    if t <= 0.35:
                        c = mid[7]
                    elif t <= 0.72:
                        c = mid[6]
                    else:
                        c = mid[4]

            put_px(img, x, y, c)

    # 4. Front V-horns & wooden block bases cradling the daikon
    draw_v_block_front(img, 10, wod)
    draw_v_block_front(img, 23, wod)

    # 5. Fan of crisp green daikon tops spilling right (x=32..46, y=1..14)
    # Frond A: upper-back leaf (x=33..42, y=1..5)
    frond_a = {}
    for y in range(1, 7):
        for x in range(32, 43):
            d, ux, uy = rotated_ellipse_dist(x, y, 37.5, 3.5, 5.0, 2.2, -16.0)
            scallop = 0.08 * math.sin(ux * 1.8)
            if d <= 1.0 + scallop:
                frond_a[(x, y)] = fol[5] if uy < -0.2 else (fol[4] if uy < 0.5 else fol[3])
    apply_outlined_shape(img, frond_a, fol[0])

    # Frond B: lower spilling leaf resting low (x=33..43, y=9..14)
    frond_b = {}
    for y in range(8, 15):
        for x in range(32, 44):
            d, ux, uy = rotated_ellipse_dist(x, y, 37.8, 11.4, 5.4, 2.3, 18.0)
            scallop = 0.08 * math.cos(ux * 1.7)
            if d <= 1.0 + scallop:
                if abs(uy) < 0.45 and ux < 1.5:
                    c = fol[5]
                elif uy < 0.0:
                    c = fol[4]
                else:
                    c = fol[2] if y >= 12 else fol[3]
                frond_b[(x, y)] = c
    apply_outlined_shape(img, frond_b, fol[0])

    # Frond C: mid-lower broad notched frond reaching x=46 (x=33..46, y=6..12)
    frond_c = {}
    for y in range(6, 13):
        for x in range(33, 47):
            d, ux, uy = rotated_ellipse_dist(x, y, 39.8, 9.0, 6.8, 2.5, 9.0)
            scallop = 0.09 * math.sin(ux * 1.6)
            if d <= 1.0 + scallop:
                if abs(uy) < 0.45 and ux < 3.5:
                    c = fol[6] if ux < 0.5 else fol[5]
                elif uy < 0.0:
                    c = fol[4]
                else:
                    c = fol[3]
                frond_c[(x, y)] = c
    apply_outlined_shape(img, frond_c, fol[0])

    # Frond D: hero upper-mid frond with crunchy pale stalk (x=32..45, y=3..8)
    frond_d = {}
    for y in range(2, 9):
        for x in range(32, 46):
            d, ux, uy = rotated_ellipse_dist(x, y, 39.0, 5.5, 6.4, 2.5, -7.0)
            scallop = 0.09 * math.cos(ux * 1.6)
            if d <= 1.0 + scallop:
                if abs(uy) < 0.48 and ux < 3.2:
                    c = mid[7] if ux < 0.0 else fol[6]
                elif uy < -0.25:
                    c = fol[6] if (ux > -1.0 and ux < 2.5) else fol[5]
                elif uy < 0.45:
                    c = fol[4]
                else:
                    c = fol[3]
                frond_d[(x, y)] = c
    apply_outlined_shape(img, frond_d, fol[0])

    # Clean petiole stem attachment at the daikon crown (x=32..34, y=6..9)
    put_px(img, 32, 7, mid[7])
    put_px(img, 33, 6, fol[5])
    put_px(img, 33, 7, mid[7])
    put_px(img, 33, 8, fol[5])
    put_px(img, 34, 8, fol[6])

    return img


def draw_dark_leaf(img, cx, cy, rx, ry, angle_deg, grn, fol):
    leaf = {}
    x_min = max(0, int(cx - max(rx, ry) - 2))
    x_max = min(img.width - 1, int(cx + max(rx, ry) + 2))
    y_min = max(0, int(cy - max(rx, ry) - 2))
    y_max = min(img.height - 1, int(cy + max(rx, ry) + 2))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            d, ux, uy = rotated_ellipse_dist(x, y, cx, cy, rx, ry, angle_deg)
            if d <= 1.0:
                if abs(uy) < 0.36 and abs(ux) < rx * 0.7:
                    c = grn[1]
                elif uy < -0.25 and ux < rx * 0.35:
                    c = grn[3] if d < 0.65 else grn[2]
                elif uy < 0.35:
                    c = grn[2]
                else:
                    c = grn[1]
                leaf[(x, y)] = c
    apply_outlined_shape(img, leaf, grn[0])


def draw_cane_stake(img, x_left, y_top, y_bot, stw, sol):
    for y in range(y_top, y_bot + 1):
        if y == y_top or y == y_bot:
            for dx in range(4):
                put_px(img, x_left + dx, y, stw[0])
        else:
            put_px(img, x_left, y, stw[0])
            put_px(img, x_left + 1, y, stw[5] if y < y_top + 6 else stw[4])
            put_px(img, x_left + 2, y, stw[4] if y < y_top + 4 else stw[3])
            put_px(img, x_left + 3, y, stw[0])
    # Soil insertion pocket around stake base
    for dx in range(4):
        put_px(img, x_left + dx, y_bot + 1, sol[0])


def draw_split_cane_peony_ring():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(303)

    stw = PAL["straw"]
    pnk = PAL["pink"]
    yel = PAL["yellow"]
    grn = PAL["green"]
    fol = PAL["foliage"]
    sol = PAL["soil"]
    asp = PAL["asphalt"]

    # 1. Contact shadow & dark garden soil bed at the bottom
    for y in range(22, 31):
        for x in range(3, 29):
            d = math.hypot((x - 15.5) / 12.6, (y - 26.2) / 4.2)
            if d <= 1.0:
                put_px(img, x, y, asp[0] if d < 0.78 else asp[1])

    soil_bed = {}
    for y in range(20, 30):
        for x in range(3, 29):
            d = math.hypot((x - 15.5) / 12.2, (y - 25.0) / 4.3)
            if d <= 1.0:
                # Deep plant shadow under foliage core, lit soil clods around rim
                d_core = math.hypot((x - 15.0) / 8.0, (y - 23.6) / 2.6)
                if d_core < 0.85:
                    c = sol[0] if rng.random() < 0.55 else sol[1]
                else:
                    v = rng.random()
                    if v < 0.25:
                        c = sol[1]
                    elif v < 0.72:
                        c = sol[2]
                    elif v < 0.92:
                        c = sol[3]
                    else:
                        c = sol[4]
                soil_bed[(x, y)] = c
    apply_outlined_shape(img, soil_bed, sol[0])

    # 2. Central dark peony stems rising from soil
    for y in range(15, 25):
        for dx, col in [(-2, grn[0]), (-1, grn[2]), (0, grn[1]), (1, grn[0]), (2, grn[2]), (3, grn[0])]:
            put_px(img, 15 + dx, y, col)

    # 3. Back/upper broad dark leaves inside the ring
    draw_dark_leaf(img, 10.0, 9.5, 4.6, 2.8, 25.0, grn, fol)
    draw_dark_leaf(img, 21.0, 9.5, 4.6, 2.8, -25.0, grn, fol)
    draw_dark_leaf(img, 15.5, 7.2, 4.8, 2.9, 5.0, grn, fol)
    draw_dark_leaf(img, 15.5, 12.5, 5.5, 3.0, 0.0, grn, fol)

    # Precompute pale split-cane hoop points (cx=15.5, cy=14.0, rx=11.6, ry=5.5)
    hoop_cx, hoop_cy, hoop_rx, hoop_ry = 15.5, 14.0, 11.6, 5.5
    curve_pts = [
        (
            hoop_cx + hoop_rx * math.cos(2.0 * math.pi * i / 240.0),
            hoop_cy + hoop_ry * math.sin(2.0 * math.pi * i / 240.0),
        )
        for i in range(240)
    ]

    hoop_back = {}
    hoop_front = {}
    for y in range(6, 22):
        for x in range(2, 30):
            min_d = 99.0
            nearest_py = hoop_cy
            for px_c, py_c in curve_pts:
                d = math.hypot(x - px_c, y - py_c)
                if d < min_d:
                    min_d = d
                    nearest_py = py_c
            if min_d <= 1.58:
                col = stw[5] if (y <= nearest_py) else (stw[4] if x < 18 else stw[3])
                if y <= 14:
                    hoop_back[(x, y)] = col
                if y >= 13:
                    hoop_front[(x, y)] = col

    all_hoop = set(hoop_back.keys()) | set(hoop_front.keys())

    # 4. Draw back half of pale cane hoop
    for (x, y), col in hoop_back.items():
        is_out = (
            (x - 1, y) not in all_hoop
            or (x + 1, y) not in all_hoop
            or (x, y - 1) not in all_hoop
            or (x, y + 1) not in all_hoop
        )
        put_px(img, x, y, stw[0] if is_out else col)

    # Small upper leaf tip overlapping back-center cane arc for lush depth
    draw_dark_leaf(img, 15.5, 11.2, 3.8, 2.3, -8.0, grn, fol)

    # 5. Broad dark leaves underneath the near hoop and flower (staying clear of stakes)
    draw_dark_leaf(img, 10.5, 19.2, 3.8, 2.5, -18.0, grn, fol)
    draw_dark_leaf(img, 22.0, 16.5, 3.8, 2.5, 20.0, grn, fol)
    draw_dark_leaf(img, 14.5, 19.8, 3.6, 2.4, 8.0, grn, fol)

    # 6. Three short pale cane stakes reaching the soil
    draw_cane_stake(img, 3, 14, 25, stw, sol)
    draw_cane_stake(img, 18, 19, 28, stw, sol)
    draw_cane_stake(img, 25, 14, 24, stw, sol)

    # 7. Front half of pale cane hoop + twine lashings at stake joints
    for (x, y), col in hoop_front.items():
        if y < 14:
            continue
        is_out = (
            (x - 1, y) not in all_hoop
            or (x + 1, y) not in all_hoop
            or (x, y - 1) not in all_hoop
            or (x, y + 1) not in all_hoop
        )
        put_px(img, x, y, stw[0] if is_out else col)

    # Twine lashings binding hoop to the three stakes
    for lx, ly in [(4, 15), (5, 15), (4, 16), (19, 19), (20, 19), (19, 20), (26, 15), (27, 15), (26, 16)]:
        put_px(img, lx, ly, stw[1] if (lx + ly) % 2 == 0 else stw[2])

    # Cast shadow of leaning peony head onto near cane bar & leaves
    for sx, sy in [(7, 18), (7, 19), (18, 19), (18, 20)]:
        if (sx, sy) in all_hoop:
            put_px(img, sx, sy, stw[1])
    for sx in range(9, 17):
        put_px(img, sx, 22, grn[0])

    # Arching green flower neck inside ring connecting stem to leaning peony head
    for nx, ny, col in [
        (14, 11, fol[0]), (15, 11, fol[3]), (16, 11, fol[0]),
        (13, 12, fol[4]), (14, 12, fol[3]), (15, 12, fol[2]),
    ]:
        put_px(img, nx, ny, col)

    # 8. One heavy pink peony head leaning over the near side of the hoop (x=7..18, y=10..22)
    bcx, bcy = 12.6, 16.0
    peony = {}
    for y in range(9, 23):
        for x in range(6, 20):
            dx = (x - bcx) / 6.0
            dy = (y - bcy) / 5.7
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # 6-lobed ruffled outer guard petal contour drooping slightly downward
            droop = 0.08 if dy > 0.25 else 0.0
            lobe = 1.0 + 0.08 * math.cos(ang * 6.0 + 0.4) + droop
            if r <= lobe:
                # Concentric ruffled petal layers tilted forward-down
                ihx = (x - (bcx - 0.3)) / 5.0
                ihy = (y - (bcy - 0.2)) / 4.7
                ir = math.hypot(ihx, ihy)
                iang = math.atan2(ihy, ihx)

                # Tiny golden stamen center peek
                if math.hypot(x - 12.3, y - 15.8) <= 1.15:
                    c = yel[5] if (x <= 12 and y <= 15) else yel[4]
                elif ir < 0.48:
                    # Inner ruffled petal cup
                    fold = math.sin(iang * 5.0 + ir * 7.0)
                    if fold > 0.35:
                        c = pnk[5]
                    elif fold < -0.45:
                        c = pnk[2]
                    else:
                        c = pnk[4] if (ihx + ihy < 0.2) else pnk[3]
                elif ir < 0.80:
                    # Mid petal tiers with crisp petal-fold shadows
                    ring_wave = math.sin(ir * 9.5 + 0.6 * math.cos(iang * 5.0))
                    if ring_wave < -0.55:
                        c = pnk[1] if dy > 0.2 else pnk[2]
                    elif ihx * 0.55 + ihy * 0.65 < -0.15:
                        c = pnk[5] if ring_wave > 0.35 else pnk[4]
                    else:
                        c = pnk[4] if ring_wave > 0.45 else pnk[3]
                else:
                    # Heavy outer guard petals drooping over the cane bar
                    if dy > 0.45:
                        c = pnk[1] if (r > lobe - 0.18) else pnk[2]
                    elif dx + dy < -0.2:
                        c = pnk[5] if r < lobe - 0.22 else pnk[4]
                    else:
                        c = pnk[3] if dx < 0.3 else pnk[2]

                peony[(x, y)] = c

    apply_outlined_shape(img, peony, pnk[0])

    # Crisp hand-placed petal ruffle accents so the heavy peony bloom sparkles at 1x
    accents = [
        (10, 12, pnk[5]), (11, 11, pnk[5]), (13, 11, pnk[5]),
        (9, 14, pnk[5]), (10, 15, pnk[4]), (14, 13, pnk[5]),
        (11, 14, pnk[2]), (14, 15, pnk[2]), (12, 18, pnk[1]),
        (11, 19, pnk[3]), (13, 19, pnk[3]), (15, 17, pnk[4]),
        (12, 15, yel[5]), (13, 16, yel[4]),
    ]
    for ax, ay, col in accents:
        if (ax, ay) in peony:
            put_px(img, ax, ay, col)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to confirm PIL ImageDraw availability per contract
    _ = ImageDraw

    sprites = [
        ("fa-pink-grapefruit-half-planter", (32, 32), draw_pink_grapefruit_half_planter()),
        ("fa-radish-wash-cradle", (48, 16), draw_radish_wash_cradle()),
        ("fa-split-cane-peony-ring", (32, 32), draw_split_cane_peony_ring()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()