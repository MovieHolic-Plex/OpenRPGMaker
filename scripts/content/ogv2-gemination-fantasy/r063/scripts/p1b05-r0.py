import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

random.seed(42)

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


RAMP = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGB = {rgb for cols in RAMP.values() for rgb in cols}


def put(img, x, y, rgb):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img, x1, x2, y, rgb):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, rgb)


def bresenham_pts(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def draw_line(img, x0, y0, x1, y1, rgb):
    for x, y in bresenham_pts(x0, y0, x1, y1):
        put(img, x, y, rgb)


def poly_mask(w, h, points):
    m_img = Image.new("1", (w, h), 0)
    d = ImageDraw.Draw(m_img)
    d.polygon(points, fill=1, outline=1)
    return {(x, y) for y in range(h) for x in range(w) if m_img.getpixel((x, y)) != 0}


def ellipse_mask(w, h, cx, cy, rx, ry):
    pts = set()
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                pts.add((x, y))
    return pts


def is_border_4(mask, x, y):
    if (x, y) not in mask:
        return False
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def draw_maple_dressing_screen():
    w, h = 48, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    maple = RAMP["maple"]
    brick = RAMP["brick"]
    orange = RAMP["orange"]
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the forked wooden foot
    sh_outer = (
        ellipse_mask(w, h, 14.5, 43.2, 6.8, 2.2)
        | ellipse_mask(w, h, 23.5, 40.2, 6.2, 2.2)
        | ellipse_mask(w, h, 32.5, 43.2, 6.8, 2.2)
    )
    sh_inner = (
        ellipse_mask(w, h, 14.5, 43.2, 4.6, 1.3)
        | ellipse_mask(w, h, 23.5, 40.2, 4.2, 1.3)
        | ellipse_mask(w, h, 32.5, 43.2, 4.6, 1.3)
    )
    for x, y in sh_outer:
        put(img, x, y, pavement[0])
    for x, y in sh_inner:
        put(img, x, y, ink[0])

    # 2. Rear stabilizer roots on the forked wooden foot for 3/4 ground depth
    rear_left = poly_mask(w, h, [(22, 36), (14, 38), (13, 40), (22, 39)])
    rear_right = poly_mask(w, h, [(25, 36), (33, 38), (34, 40), (25, 39)])
    for x, y in rear_left:
        if is_border_4(rear_left, x, y):
            put(img, x, y, wood[0])
        elif (x, y - 1) not in rear_left or is_border_4(rear_left, x, y - 1):
            put(img, x, y, wood[3])
        else:
            put(img, x, y, wood[2])
    for x, y in rear_right:
        if is_border_4(rear_right, x, y):
            put(img, x, y, wood[0])
        elif (x, y - 1) not in rear_right or is_border_4(rear_right, x, y - 1):
            put(img, x, y, wood[2])
        else:
            put(img, x, y, wood[1])

    # 3. Broad five-pointed maple leaf silhouette (front face + 3/4 top thickness)
    front_pts = [
        (21, 35),
        (16, 35),
        (10, 33),
        (6, 30),
        (2, 27),   # Lobe 1: lower-left point
        (6, 23),
        (11, 22),  # Lower-left sinus
        (6, 19),
        (4, 16),
        (5, 14),
        (2, 10),   # Lobe 2: upper-left point
        (8, 8),
        (10, 6),
        (14, 10),
        (17, 14),  # Upper-left sinus
        (15, 9),
        (18, 7),
        (20, 8),
        (24, 4),   # Lobe 3: crown point
        (27, 8),
        (29, 7),
        (32, 9),
        (30, 14),  # Upper-right sinus
        (33, 10),
        (37, 6),
        (39, 8),
        (45, 10),  # Lobe 4: upper-right point
        (42, 14),
        (43, 16),
        (41, 19),
        (36, 22),  # Lower-right sinus
        (41, 23),
        (45, 27),  # Lobe 5: lower-right point
        (41, 30),
        (37, 33),
        (31, 35),
        (26, 35),
    ]
    m_front = poly_mask(w, h, front_pts)

    # Extrude upward and slightly back-right for thick 3/4 carved screen top edge
    m_extrude = set()
    for x, y in m_front:
        for dx, dy in ((0, -1), (0, -2), (1, -2), (1, -3), (1, -1)):
            if y < 29 or dx > 0:
                nx, ny = x + dx, y + dy
                if 0 <= nx < w and 0 <= ny < h:
                    m_extrude.add((nx, ny))

    m_leaf = m_front | m_extrude

    def arch_horizon(x):
        # Sweeping 3/4 upper canopy bend (~35% of sprite height sits on top plane)
        return 15 + int(0.015 * (x - 23.5) * (x - 23.5))

    # Fill 3D top/side rim thickness first
    for x, y in m_extrude - m_front:
        if y < 22:
            if x < 25:
                col = brick[6] if (x + y) % 3 != 0 else maple[5]
            else:
                col = maple[5] if y < 14 else maple[4]
        else:
            col = maple[1] if y > 26 else maple[2]
        put(img, x, y, col)

    # Fill main leaf screen with 3/4 top canopy plane + folded vertical front panels
    for x, y in m_front:
        hy = arch_horizon(x)
        if y < hy:
            # 3/4 Top-facing arching leaf canopy plane (bright top-left light)
            dist_top = hy - y
            if x < 17:
                col = brick[6] if dist_top > 4 else maple[5]
                if x < 11 and y < 13:
                    col = orange[4]
            elif x <= 30:
                if x <= 24:
                    col = brick[6] if y < 10 else maple[5]
                else:
                    col = maple[5] if y < 11 else maple[4]
            else:
                col = maple[5] if dist_top > 5 else maple[4]
        elif y == hy:
            # Catch-light ridge along the 3/4 plane transition
            if x < 26:
                col = brick[6] if x < 16 else maple[5]
            else:
                col = maple[4]
        else:
            # Vertical front face divided into subtle tri-fold screen facets
            depth = y - hy
            weave = ((x + y * 2) % 6 == 0)
            if x < 16:
                # Left angled screen wing (catches top-left light)
                if depth < 5:
                    col = maple[4]
                elif depth < 11:
                    col = maple[4] if weave else maple[3]
                else:
                    col = maple[3] if x < 10 else maple[2]
            elif x == 16:
                # Left screen fold crease
                col = maple[2]
            elif x <= 30:
                # Center screen panel
                if x < 24:
                    col = maple[4] if (depth < 4 and not weave) else maple[3]
                    if y > 31:
                        col = maple[2]
                else:
                    col = maple[3] if (depth < 4 and weave) else maple[2]
                    if y > 30:
                        col = maple[1]
            elif x == 31:
                # Right screen fold crease
                col = maple[1]
            else:
                # Right shaded screen wing
                if depth < 5:
                    col = maple[3] if x < 38 else maple[2]
                else:
                    col = maple[2] if (depth < 10 and weave) else maple[1]
        put(img, x, y, col)

    # Bevel line where extruded top rim meets front face
    for x, y in m_front:
        if is_border_4(m_front, x, y) and not is_border_4(m_leaf, x, y):
            if y < 20 and x < 29:
                put(img, x, y, brick[6] if x < 20 else maple[5])
            elif x >= 29:
                put(img, x, y, maple[2] if y < 22 else maple[1])

    # Material outline of russet maple leaf in maple[0]
    for x, y in m_leaf:
        if is_border_4(m_leaf, x, y):
            put(img, x, y, maple[0])

    # 4. Secondary raised russet/wood leaf ribs radiating into the 4 side lobes
    ribs = [
        ((22, 18), (6, 10), cedar[4], maple[2]),
        ((25, 18), (41, 10), maple[4], maple[1]),
        ((22, 26), (6, 26), wood[5], maple[1]),
        ((25, 26), (40, 26), wood[4], maple[1]),
    ]
    for (x0, y0), (x1, y1), hi_col, sh_col in ribs:
        for rx, ry in bresenham_pts(x0, y0, x1, y1):
            if (rx, ry) in m_front and not is_border_4(m_leaf, rx, ry):
                put(img, rx, ry, hi_col)
            if (rx, ry + 1) in m_front and not is_border_4(m_leaf, rx, ry + 1):
                put(img, rx, ry + 1, sh_col)

    # 5. Raised central wooden vein continuing down into the forked wooden foot
    # Upper crown midrib (y = 6..15, curving on top plane)
    for y in range(6, 16):
        put(img, 23, y, cedar[5] if y < 13 else cedar[4])
        put(img, 24, y, wood[5] if y < 13 else wood[4])
        if (25, y) in m_front and not is_border_4(m_leaf, 25, y):
            put(img, 25, y, maple[2] if y < 13 else maple[1])

    # Mid-to-lower raised central wooden vein on front face (y = 16..28)
    for y in range(16, 29):
        put(img, 21, y, maple[1] if y > 20 else maple[2])
        put(img, 22, y, cedar[4])
        put(img, 23, y, wood[6] if y % 4 != 0 else cedar[4])
        put(img, 24, y, wood[4])
        put(img, 25, y, wood[1])

    # Thick lower trunk + 3D forked wooden foot mask
    trunk_mask = poly_mask(w, h, [(21, 28), (26, 28), (27, 37), (20, 37)])
    left_fork = poly_mask(
        w, h,
        [(20, 36), (16, 38), (9, 41), (9, 43), (12, 44), (18, 42), (23, 39), (23, 36)]
    )
    right_fork = poly_mask(
        w, h,
        [(27, 36), (31, 38), (38, 41), (38, 43), (35, 44), (29, 42), (24, 39), (24, 36)]
    )
    foot_mask = trunk_mask | left_fork | right_fork

    for x, y in foot_mask:
        if is_border_4(foot_mask, x, y):
            # Keep top join into raised vein seamless without horizontal black bar
            if y == 28 and 22 <= x <= 25:
                put(img, x, y, wood[5] if x <= 23 else wood[3])
            else:
                put(img, x, y, wood[0])
        else:
            if y <= 36:
                # Vertical trunk shading with wood grain
                if x <= 21:
                    put(img, x, y, cedar[4])
                elif x == 22:
                    put(img, x, y, wood[6])
                elif x == 23:
                    put(img, x, y, wood[5] if y % 3 != 0 else wood[4])
                elif x == 24:
                    put(img, x, y, wood[4] if y % 3 != 1 else wood[3])
                elif x == 25:
                    put(img, x, y, wood[2])
                else:
                    put(img, x, y, wood[1])
            else:
                # 3/4 Forked wooden legs: top plane lit, lower vertical front face shaded
                is_top_plane = ((x, y - 1) not in foot_mask) or is_border_4(foot_mask, x, y - 1)
                if x < 24:
                    if is_top_plane:
                        put(img, x, y, cedar[5] if x < 18 else wood[6])
                    else:
                        put(img, x, y, wood[4] if (x + y) % 2 == 0 else wood[3])
                else:
                    if is_top_plane:
                        put(img, x, y, wood[5] if x < 31 else wood[4])
                    else:
                        put(img, x, y, wood[2] if x < 33 else wood[1])

    return img


def draw_birch_teapot_stove():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    white = RAMP["white"]
    stone = RAMP["stone"]
    asphalt = RAMP["asphalt"]
    orange = RAMP["orange"]
    yellow = RAMP["yellow"]
    cream = RAMP["cream"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Opaque contact shadow under ceramic base
    sh_out = ellipse_mask(w, h, 16.5, 28.6, 9.6, 2.1)
    sh_in = ellipse_mask(w, h, 16.5, 28.6, 7.2, 1.3)
    for x, y in sh_out:
        put(img, x, y, pavement[0])
    for x, y in sh_in:
        put(img, x, y, ink[0])

    # 2. Stout white ceramic teapot handle on right side (x: 24..30, y: 11..21)
    handle_outer = poly_mask(
        w, h, [(24, 11), (28, 11), (30, 13), (30, 18), (28, 21), (24, 21)]
    )
    handle_hole = poly_mask(w, h, [(26, 14), (28, 14), (28, 18), (26, 18)])
    handle_mask = handle_outer - handle_hole
    for x, y in handle_mask:
        if is_border_4(handle_mask, x, y):
            put(img, x, y, white[0])
        elif y <= 13:
            put(img, x, y, white[5])
        elif y <= 18:
            put(img, x, y, white[3] if x <= 28 else white[2])
        else:
            put(img, x, y, white[1])

    # 3. Main white ceramic teapot stove body (3/4 top shoulder + plump front belly)
    cx = 16.5
    body_mask = set()
    # Top 3/4 shoulder ellipse
    top_plane_mask = ellipse_mask(w, h, cx, 10.8, 8.8, 4.3)
    body_mask |= top_plane_mask
    # Rounded pot belly down to stove foot-ring (y = 10..28)
    for y in range(10, 29):
        if y <= 18:
            t = (y - 10) / 8.0
            rx = 8.8 + 1.0 * math.sin(t * math.pi * 0.5)
        elif y <= 25:
            t = (y - 18) / 7.0
            rx = 9.8 - 1.8 * (t * t)
        else:
            # Base ring curving cleanly at bottom
            t = (y - 25) / 3.2
            rx = 8.1 * math.sqrt(max(0.15, 1.0 - 0.55 * t * t))
        for x in range(w):
            if abs(x - cx) <= rx:
                body_mask.add((x, y))

    # Shade white ceramic stove body (top plane ~40% of object height + shaded front)
    shoulder_inner = ellipse_mask(w, h, cx, 10.5, 8.2, 3.7)
    for x, y in body_mask:
        if is_border_4(body_mask, x, y):
            put(img, x, y, white[0])
            continue

        if (x, y) in shoulder_inner and y <= 14:
            # Clearly visible 3/4 top ceramic shoulder plane
            lx = (x - 13.5) / 8.0
            ly = (y - 9.0) / 4.0
            d = math.sqrt(lx * lx + ly * ly)
            if d < 0.55:
                col = white[6]
            elif d < 1.05:
                col = white[5]
            else:
                col = white[4]
            put(img, x, y, col)
        else:
            # Front ceramic belly with top-left light and cylindrical volume
            nx = (x - cx) / 9.8
            ny = (y - 14.0) / 14.0
            # Shoulder rim transition highlight/bevel
            if y in (13, 14) and abs(x - cx) < 7.5:
                col = white[6] if x < 16 else (white[5] if x < 21 else white[3])
            elif y == 25 and abs(x - cx) > 4.5:
                # Subtle ceramic base ring groove
                col = white[2] if x < 19 else white[1]
            else:
                light = -0.65 * nx - 0.35 * ny + 0.45
                if nx < -0.35 and -0.1 <= ny <= 0.45 and nx > -0.72:
                    col = white[6]
                elif light > 0.62:
                    col = white[5]
                elif light > 0.38:
                    col = white[4]
                elif light > 0.14:
                    col = white[3]
                elif light > -0.08:
                    col = white[2]
                else:
                    col = white[1]
            put(img, x, y, col)

    # 4. Birch-bark horizontal lenticel stripes wrapped across the ceramic front
    birch_stripes = [
        # (y, x_start, x_end, shades_list)
        (15, 8, 12, [stone[0], stone[0], stone[1], stone[2], stone[3]]),
        (16, 8, 9, [stone[0], stone[1]]),
        (15, 16, 20, [stone[3], stone[2], stone[1], stone[1], stone[2]]),
        (14, 22, 25, [stone[3], stone[2], stone[1], stone[0]]),
        (15, 24, 25, [stone[2], stone[0]]),
        (20, 8, 11, [stone[0], stone[1], stone[2], stone[3]]),
        (24, 9, 11, [stone[1], stone[2], stone[3]]),
        (19, 22, 25, [stone[3], stone[2], stone[1], stone[0]]),
        (20, 24, 25, [stone[1], stone[0]]),
        (23, 22, 24, [stone[2], stone[1], stone[0]]),
    ]
    for sy, x0, x1, cols in birch_stripes:
        for idx, sx in enumerate(range(x0, x1 + 1)):
            if (sx, sy) in body_mask and not is_border_4(body_mask, sx, sy):
                put(img, sx, sy, cols[min(idx, len(cols) - 1)])

    # 5. Short upturned chimney spout on left (x: 1..8, y: 7..20)
    spout_pts = [
        (7, 15),
        (6, 14),
        (6, 9),
        (7, 8),
        (5, 7),
        (2, 7),
        (1, 8),
        (2, 10),
        (2, 16),
        (4, 19),
        (7, 20),
        (8, 18),
    ]
    spout_mask = poly_mask(w, h, spout_pts)
    for x, y in spout_mask:
        if x >= 7 and 15 <= y <= 19 and (x, y) in body_mask:
            # Seamless ceramic weld crease onto left stove wall
            put(img, x, y, white[3] if y < 18 else white[2])
        elif is_border_4(spout_mask, x, y):
            put(img, x, y, white[0])
        else:
            if y <= 9:
                put(img, x, y, white[6] if x <= 4 else white[4])
            elif x == 3:
                put(img, x, y, white[6] if y < 16 else white[5])
            elif x == 4:
                put(img, x, y, white[5] if y < 17 else white[4])
            else:
                put(img, x, y, white[3] if y < 17 else white[2])

    # Upturned 3/4 chimney mouth soot opening + small birch stripe on spout
    put(img, 3, 8, ink[0])
    put(img, 4, 8, ink[0])
    put(img, 5, 8, asphalt[1])
    put(img, 2, 8, white[6])
    put(img, 3, 7, white[5])
    put(img, 4, 7, white[5])
    put(img, 3, 13, stone[1])
    put(img, 4, 13, stone[2])

    # 6. Domed ceramic lid seated in the 3/4 top plane (x: 11..22, y: 2..12)
    lid_base = ellipse_mask(w, h, cx, 9.6, 5.6, 2.4)
    lid_dome = ellipse_mask(w, h, cx, 8.2, 5.2, 3.6) | ellipse_mask(w, h, cx, 6.8, 4.0, 2.8)
    lid_mask = lid_base | lid_dome

    for x, y in lid_mask:
        if is_border_4(lid_mask, x, y):
            # Dark lid seam around base and crisp white[0] contour over top
            put(img, x, y, white[0])
        else:
            nx = (x - 14.8) / 4.8
            ny = (y - 6.2) / 3.8
            d = math.sqrt(nx * nx + ny * ny)
            if d < 0.48:
                col = white[6]
            elif d < 0.92:
                col = white[5]
            elif x < 18:
                col = white[4]
            elif x < 20:
                col = white[3]
            else:
                col = white[2]
            put(img, x, y, col)

    # Subtle birch fleck on lid dome
    put(img, 18, 7, stone[1])
    put(img, 19, 7, stone[2])

    # Round ceramic finial knob on top of domed lid (x: 15..18, y: 2..4)
    knob_mask = {
        (15, 3), (16, 2), (17, 2), (18, 3),
        (16, 3), (17, 3), (15, 4), (16, 4), (17, 4), (18, 4),
    }
    for x, y in knob_mask:
        if (x, y) in ((16, 3),):
            put(img, x, y, white[6])
        elif (x, y) in ((17, 3),):
            put(img, x, y, white[4])
        elif (x, y) in ((16, 4), (17, 4)):
            put(img, x, y, white[2])
        else:
            put(img, x, y, white[0])

    # 7. Low arched amber fire opening on front (x: 12..21, y: 18..27)
    fire_frame = set()
    for y in range(18, 27):
        for x in range(12, 22):
            if y == 18 and x in (12, 13, 20, 21):
                continue
            if y == 19 and x in (12, 21):
                continue
            fire_frame.add((x, y))

    for x, y in fire_frame:
        if is_border_4(fire_frame, x, y):
            put(img, x, y, asphalt[0])
        elif x == 13 and 20 <= y <= 25:
            # 3/4 left inner firebox jamb showing wall thickness
            put(img, x, y, asphalt[2])
        else:
            put(img, x, y, orange[1])

    # Amber fire & dancing flame core inside the opening (x: 14..20, y: 19..25)
    fire_pixels = {
        # Back arch warm glow
        (15, 19): orange[2], (16, 19): orange[3], (17, 19): orange[2], (18, 19): orange[1],
        (14, 20): orange[2], (15, 20): orange[4], (16, 20): orange[3], (17, 20): orange[3], (18, 20): orange[2], (19, 20): orange[1],
        # Mid dancing amber flames
        (14, 21): orange[3], (15, 21): orange[5], (16, 21): orange[4], (17, 21): orange[4], (18, 21): orange[4], (19, 21): orange[2], (20, 21): orange[1],
        (14, 22): orange[3], (15, 22): orange[5], (16, 22): yellow[4], (17, 22): orange[5], (18, 22): orange[4], (19, 22): orange[3], (20, 22): orange[2],
        # Hot amber-yellow hearth core
        (14, 23): orange[4], (15, 23): yellow[4], (16, 23): yellow[5], (17, 23): yellow[4], (18, 23): orange[5], (19, 23): orange[3], (20, 23): orange[2],
        (14, 24): orange[3], (15, 24): orange[5], (16, 24): yellow[5], (17, 24): yellow[5], (18, 24): yellow[4], (19, 24): orange[4], (20, 24): orange[2],
        (14, 25): orange[1], (15, 25): orange[4], (16, 25): orange[5], (17, 25): yellow[4], (18, 25): orange[4], (19, 25): orange[2], (20, 25): orange[1],
    }
    for (fx, fy), fcol in fire_pixels.items():
        put(img, fx, fy, fcol)

    # Small protruding 3/4 ceramic hearth lip catching amber firelight (y: 26..27)
    hline(img, 11, 22, 26, cream[4])
    hline(img, 14, 19, 26, orange[5])
    put(img, 13, 26, cream[5])
    put(img, 20, 26, cream[4])
    put(img, 11, 26, white[0])
    put(img, 22, 26, white[0])
    hline(img, 12, 21, 27, white[0])

    return img


def draw_oakleaf_satchel():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cha = RAMP["cha"]
    floorwood = RAMP["floorwood"]
    orange = RAMP["orange"]
    yellow = RAMP["yellow"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque ground contact shadow under the flat gusset
    hline(img, 4, 28, 15, pavement[0])
    hline(img, 7, 25, 15, ink[0])
    put(img, 3, 14, pavement[0])
    put(img, 4, 14, pavement[0])
    put(img, 27, 14, pavement[0])
    put(img, 28, 14, pavement[0])

    # 2. Rolled side strap tabs anchored to gusset sides
    # Left strap loop (x: 2..4, y: 7..13)
    for y in range(7, 14):
        put(img, 2, y, cha[0])
        put(img, 3, y, cha[0] if y in (7, 13) else (cha[4] if y <= 9 else cha[3]))
    put(img, 3, 12, cha[2])
    # Right strap tab (x: 28..29, y: 8..12)
    for y in range(8, 13):
        put(img, 29, y, cha[0])
        put(img, 28, y, cha[0] if y in (8, 12) else cha[2])

    # 3. Upright chestnut leather satchel body + flat right & bottom gusset
    # Front leather face (x: 4..24, y: 5..14)
    for y in range(5, 15):
        for x in range(4, 25):
            if x == 4 or y == 14:
                put(img, x, y, cha[0])
            elif x == 24:
                # Vertical welt seam between front face and flat side gusset
                put(img, x, y, cha[1] if y < 14 else cha[0])
            elif y == 13:
                # Reinforced flat bottom gusset base welt
                if x < 12:
                    put(img, x, y, cha[4])
                elif x < 19:
                    put(img, x, y, cha[3])
                else:
                    put(img, x, y, cha[2])
            elif y == 12:
                # Subtle seam above flat bottom gusset base
                put(img, x, y, cha[2] if x < 18 else cha[1])
            else:
                if x < 11:
                    put(img, x, y, cha[4])
                elif x < 18:
                    put(img, x, y, cha[3])
                else:
                    put(img, x, y, cha[2])

    # Flat right side gusset (x: 25..28, y: 2..13) showing upright flat base depth
    gusset_pts = [(25, 2), (28, 5), (28, 12), (25, 14), (25, 2)]
    m_gusset = poly_mask(w, h, gusset_pts)
    for x, y in m_gusset:
        if x == 28 or (y == 14) or (x == 27 and y == 13) or (y <= 4 and x >= 25 + (y - 2)):
            put(img, x, y, cha[0])
        elif x == 26 and 5 <= y <= 11:
            # Central vertical gusset fold crease
            put(img, x, y, cha[1])
        elif x == 25:
            put(img, x, y, cha[3] if y < 9 else cha[2])
        else:
            put(img, x, y, cha[2] if y < 9 else cha[1])

    # 4. Lobed oak-leaf flap wrapping over 3/4 top plane (y: 1..5) and front (y: 5..10)
    # Row-exact oak-leaf spans with rounded oak lobes and deep sinuses
    flap_rows = {
        1: [(7, 24)],                        # Back hinge across top plane
        2: [(5, 25)],                        # Top plane: upper oak lobes swell wide
        3: [(5, 25)],                        # Top plane: upper oak lobes full width
        4: [(7, 23)],                        # Top plane: oak sinus before front fold
        5: [(4, 24)],                        # Front-top fold ridge & wide main lobes
        6: [(4, 24)],                        # Wide rounded main front oak lobes
        7: [(8, 20)],                        # Deep oak-leaf sinus cuts inward
        8: [(6, 22)],                        # Lower front rounded oak lobes flare out
        9: [(7, 8), (11, 17), (20, 21)],     # Side lobe rounded tips + central lobe
        10: [(12, 16)],                      # Rounded tip of central terminal oak lobe
    }
    m_flap = set()
    for fy, spans in flap_rows.items():
        for x0, x1 in spans:
            for fx in range(x0, x1 + 1):
                m_flap.add((fx, fy))

    # Crisp 1px dark leather contour & cast shadow directly around/beneath oak lobes
    for fx, fy in m_flap:
        for nx, ny in ((fx - 1, fy), (fx + 1, fy), (fx, fy + 1)):
            if (nx, ny) not in m_flap and 4 <= nx <= 24 and 5 <= ny <= 12:
                put(img, nx, ny, floorwood[0])
        if (fx, fy + 2) not in m_flap and (fx, fy + 1) not in m_flap and 5 <= fx <= 23 and 6 <= fy + 2 <= 12:
            put(img, fx, fy + 2, cha[1])

    # Paint the oak-leaf flap with 3/4 top-plane lighting, front bend highlight & rich chestnut shades
    for fx, fy in sorted(m_flap, key=lambda p: (p[1], p[0])):
        # Top back edge and outer extreme tips outlined in floorwood[0]
        is_outer_tip = (
            fy == 1
            or (fy in (2, 3) and fx in (5, 25))
            or (fy == 4 and fx in (7, 23))
            or (fy in (5, 6) and fx in (4, 24))
            or (fy == 7 and fx in (8, 20))
            or (fy == 8 and fx in (6, 22))
        )
        if is_outer_tip:
            put(img, fx, fy, floorwood[0])
            continue

        if fy <= 4:
            # 3/4 Top Plane of satchel covered by oak-leaf flap (~36% of object height)
            if fx < 13:
                col = cha[6] if fy == 2 else floorwood[5]
            elif fx < 19:
                col = floorwood[5] if fy <= 3 else floorwood[4]
            else:
                col = floorwood[4] if fy == 2 else floorwood[3]
        elif fy == 5:
            # Sunlit 3/4 front-top fold ridge across the oak leaf
            if fx < 14:
                col = cha[7] if 6 <= fx <= 11 else floorwood[5]
            elif fx < 20:
                col = floorwood[5]
            else:
                col = floorwood[4]
        else:
            # Draped front oak lobes
            if fx < 11:
                col = floorwood[4] if fy <= 7 else floorwood[3]
            elif fx < 17:
                col = floorwood[4] if (fy == 6 and fx < 14) else floorwood[3]
            else:
                col = floorwood[3] if fy == 6 else floorwood[2]
        put(img, fx, fy, col)

    # Raised central oak-leaf vein & branching lobe ribs
    for vy in range(2, 10):
        put(img, 14, vy, cha[7] if vy in (3, 5) else (floorwood[5] if vy < 8 else floorwood[4]))
        if vy >= 3:
            put(img, 15, vy, floorwood[3] if vy <= 5 else floorwood[2])

    # Diagonal secondary oak-leaf vein highlights into side lobes
    vein_accents = [
        (12, 3, cha[6]), (10, 3, cha[6]),
        (17, 3, floorwood[5]), (19, 3, floorwood[4]),
        (12, 6, floorwood[5]), (9, 6, floorwood[5]), (7, 6, floorwood[4]),
        (17, 6, floorwood[4]), (20, 6, floorwood[3]),
        (12, 8, floorwood[4]), (9, 8, floorwood[4]),
        (17, 8, floorwood[3]), (19, 8, floorwood[3]),
    ]
    for vx, vy, vcol in vein_accents:
        put(img, vx, vy, vcol)

    # 5. Single amber toggle at the front below the central oak-leaf tip (x: 11..17, y: 10..13)
    # Dark leather toggle loop clasping from flap tip
    put(img, 14, 10, cha[0])
    put(img, 14, 11, cha[0])

    # Carved glowing amber spindle toggle outlined in orange[0]
    toggle_pixels = {
        (12, 11): orange[0],
        (13, 11): yellow[5],
        (15, 11): orange[4],
        (16, 11): orange[0],
        (11, 12): orange[0],
        (12, 12): yellow[5],
        (13, 12): orange[5],
        (14, 12): orange[4],
        (15, 12): orange[3],
        (16, 12): orange[2],
        (17, 12): orange[0],
        (12, 13): orange[0],
        (13, 13): orange[2],
        (14, 13): orange[1],
        (15, 13): orange[0],
        (16, 13): orange[0],
    }
    for (tx, ty), tcol in toggle_pixels.items():
        put(img, tx, ty, tcol)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-maple-dressing-screen", (48, 48), draw_maple_dressing_screen()),
        ("fa-birch-teapot-stove", (32, 32), draw_birch_teapot_stove()),
        ("fa-oakleaf-satchel", (32, 16), draw_oakleaf_satchel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()