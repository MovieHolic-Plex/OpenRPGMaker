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


C = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for shades in C.values() for (r, g, b, _) in shades}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = idx % expected_size[0], idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def closest_spine_point(px_x, px_y, spine):
    best_dist2 = 1e9
    best_cx, best_cy, best_r, best_norm = 0.0, 0.0, 1.0, 1.0
    for i in range(len(spine) - 1):
        x0, y0, r0 = spine[i]
        x1, y1, r1 = spine[i + 1]
        vx, vy = x1 - x0, y1 - y0
        seg_len2 = vx * vx + vy * vy
        if seg_len2 <= 1e-6:
            t = 0.0
        else:
            t = max(0.0, min(1.0, ((px_x - x0) * vx + (px_y - y0) * vy) / seg_len2))
        cx = x0 + t * vx
        cy = y0 + t * vy
        cr = r0 + t * (r1 - r0)
        dx, dy = px_x - cx, px_y - cy
        d2 = dx * dx + dy * dy
        norm = math.sqrt(d2) / max(cr, 0.5)
        if norm < best_norm or (abs(norm - best_norm) < 1e-5 and d2 < best_dist2):
            best_dist2 = d2
            best_cx, best_cy, best_r, best_norm = cx, cy, cr, norm
    return best_cx, best_cy, best_r, best_norm


def draw_amaranth_tassel(img, spine, bumps):
    w, h = img.size
    mask = [[False] * w for _ in range(h)]
    info = [[(0.0, 0.0, 1.0)] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            cx, cy, cr, norm = closest_spine_point(x, y, spine)
            inside = norm <= 1.0
            if not inside:
                for bx, by, br in bumps:
                    if (x - bx) ** 2 + (y - by) ** 2 <= br * br:
                        inside = True
                        break
            if inside:
                mask[y][x] = True
                info[y][x] = (cx, cy, cr)

    maple = C["maple"]
    red = C["red"]
    pink = C["pink"]

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, maple[0])
            else:
                cx, cy, cr = info[y][x]
                dx = (x - cx) / max(cr, 1.0)
                dy = (y - cy) / max(cr, 1.0)
                dome = 0.25 * max(0.0, 1.0 - min(1.0, dx * dx + dy * dy))
                crown_boost = 0.16 if y < 10 else -0.012 * (y - 10)
                light = -0.65 * dx - 0.65 * dy + dome + crown_boost
                tex = (x * 5 + y * 3) % 5
                mod = 0.14 if tex == 0 else (-0.11 if tex == 3 else 0.0)
                score = light + mod

                if score > 0.56:
                    col = pink[3] if (x + y) % 2 == 0 else maple[4]
                elif score > 0.26:
                    col = maple[3]
                elif score > 0.0:
                    col = red[2] if tex % 2 == 0 else pink[2]
                elif score > -0.26:
                    col = maple[2]
                else:
                    col = maple[1]
                put(img, x, y, col)


def make_amaranth_seed_sheaf():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = C["straw"]
    moss = C["moss"]
    foliage = C["foliage"]
    wood = C["wood"]
    ink = C["ink"]
    asphalt = C["asphalt"]
    maple = C["maple"]

    # 1. Soft two-tone opaque contact shadow under splayed stalks & draping tassels
    hline(img, 6, 23, 27, asphalt[1])
    hline(img, 5, 24, 28, asphalt[1])
    hline(img, 6, 22, 29, asphalt[1])
    hline(img, 10, 17, 30, asphalt[1])
    hline(img, 7, 21, 28, ink[0])
    hline(img, 8, 19, 29, ink[0])

    # 2. Recessed back layer of bundled/splayed stalks behind front stalks
    for y in range(18, 27):
        span = (y - 18) * 0.45
        left = int(round(10.0 - span))
        right = int(round(17.0 + span))
        for x in range(left, right + 1):
            if x == left or x == right:
                put(img, x, y, straw[0])
            elif (x + y) % 3 == 0:
                put(img, x, y, moss[1])
            elif x < 13:
                put(img, x, y, straw[2])
            else:
                put(img, x, y, straw[1])
    hline(img, 7, 20, 26, straw[0])

    # 3. Five distinct foreground splayed cut stalks with 3/4 cut pith ends
    stalk_specs = [
        (10.0, 18, 5.0, 27, straw[4], straw[2], straw[5]),
        (11.5, 18, 8.5, 28, straw[4], straw[3], straw[5]),
        (15.0, 18, 16.0, 28, straw[3], straw[2], straw[4]),
        (16.5, 18, 21.0, 27, straw[3], straw[1], straw[4]),
        (13.2, 18, 12.2, 29, straw[5], straw[3], straw[5]),
    ]
    for x0, y0, x1, y1, c_lit, c_shd, c_tip in stalk_specs:
        steps = y1 - y0
        for s in range(steps):
            y = y0 + s
            cx = int(round(x0 + (x1 - x0) * (s / float(steps))))
            put(img, cx - 1, y, straw[0])
            put(img, cx, y, c_lit)
            put(img, cx + 1, y, c_shd)
            put(img, cx + 2, y, straw[0])
        tx = int(round(x1))
        put(img, tx - 1, y1, straw[0])
        put(img, tx, y1, c_tip)
        put(img, tx + 1, y1, c_lit)
        put(img, tx + 2, y1, straw[0])
        put(img, tx, y1 + 1, straw[0])
        put(img, tx + 1, y1 + 1, straw[0])

    # 4. Upper bound stalks & amaranth foliage collar above waist (y = 8..15)
    for y in range(10, 16):
        hline(img, 9, 17, y, straw[0])
        put(img, 10, y, straw[4])
        put(img, 11, y, moss[3])
        put(img, 12, y, straw[3])
        put(img, 13, y, moss[4])
        put(img, 14, y, straw[3])
        put(img, 15, y, moss[2])
        put(img, 16, y, straw[2])

    # Broad amaranth leaves jutting out on left and front-center
    draw = ImageDraw.Draw(img)
    # Upper-left leaf
    leaf1 = [(3, 9), (5, 8), (8, 8), (9, 10), (7, 11), (4, 10)]
    draw.polygon(leaf1, fill=foliage[3], outline=foliage[0])
    put(img, 5, 9, foliage[5])
    put(img, 6, 9, foliage[4])
    put(img, 7, 9, maple[2])

    # Mid-left leaf
    leaf2 = [(4, 14), (6, 12), (9, 12), (9, 14), (7, 15), (5, 15)]
    draw.polygon(leaf2, fill=foliage[2], outline=foliage[0])
    put(img, 6, 13, foliage[4])
    put(img, 7, 13, foliage[3])
    put(img, 8, 13, maple[2])

    # Front-center small leaf right above twine
    leaf3 = [(11, 13), (13, 12), (15, 13), (14, 15), (12, 15)]
    draw.polygon(leaf3, fill=foliage[3], outline=foliage[0])
    put(img, 12, 13, foliage[4])
    put(img, 13, 14, maple[2])

    # 5. Twine tie wrapping the sheaf waist in 3/4 perspective (y = 15..18)
    hline(img, 9, 17, 15, wood[0])
    hline(img, 9, 17, 18, wood[0])
    for y in (16, 17):
        put(img, 8, y, wood[0])
        put(img, 9, y, wood[6] if y == 16 else wood[5])
        put(img, 10, y, wood[5])
        put(img, 11, y, wood[6])
        put(img, 12, y, wood[4])
        put(img, 13, y, wood[5] if y == 16 else wood[4])
        put(img, 14, y, wood[4] if y == 16 else wood[3])
        put(img, 15, y, wood[3])
        put(img, 16, y, wood[2])
        put(img, 17, y, wood[1])
        put(img, 18, y, wood[0])
    # Twine knot & two loose ends on front-left
    put(img, 11, 16, wood[6])
    put(img, 12, 17, wood[3])
    put(img, 11, 17, wood[5])
    put(img, 10, 18, wood[5])
    put(img, 10, 19, wood[0])
    put(img, 12, 18, wood[4])
    put(img, 12, 19, wood[3])
    put(img, 12, 20, wood[0])

    # 6. Three thick burgundy tassels folding over top plane and down right side
    tassel_1_spine = [
        (12.0, 5.8, 2.2),
        (15.0, 3.6, 2.5),
        (19.5, 3.6, 2.6),
        (23.5, 5.4, 2.5),
        (26.0, 8.8, 2.5),
        (26.8, 13.0, 2.4),
        (26.5, 17.2, 2.1),
        (26.0, 19.2, 1.5),
    ]
    tassel_1_bumps = [
        (16.0, 2.2, 1.3),
        (21.0, 2.5, 1.3),
        (27.6, 10.5, 1.3),
        (27.6, 15.0, 1.3),
    ]

    tassel_2_spine = [
        (9.5, 7.6, 2.2),
        (12.8, 5.6, 2.5),
        (17.0, 5.6, 2.6),
        (20.8, 7.8, 2.6),
        (22.6, 11.8, 2.5),
        (23.0, 16.5, 2.4),
        (22.6, 20.5, 2.1),
        (22.2, 22.4, 1.5),
    ]
    tassel_2_bumps = [
        (14.5, 4.2, 1.3),
        (19.0, 4.8, 1.3),
        (24.0, 14.0, 1.3),
        (23.8, 18.8, 1.3),
    ]

    tassel_3_spine = [
        (8.8, 10.2, 2.2),
        (11.5, 8.2, 2.5),
        (15.2, 8.2, 2.6),
        (18.2, 10.5, 2.5),
        (19.2, 14.5, 2.5),
        (19.2, 19.0, 2.3),
        (18.8, 22.8, 2.0),
        (18.5, 24.4, 1.4),
    ]
    tassel_3_bumps = [
        (13.0, 6.8, 1.3),
        (17.0, 7.6, 1.3),
        (20.4, 16.5, 1.3),
        (20.0, 21.0, 1.3),
    ]

    draw_amaranth_tassel(img, tassel_1_spine, tassel_1_bumps)
    draw_amaranth_tassel(img, tassel_2_spine, tassel_2_bumps)
    draw_amaranth_tassel(img, tassel_3_spine, tassel_3_bumps)

    return img


def draw_leek_globe(img, cx, cy, r):
    w, h = img.size
    mask = [[False] * w for _ in range(h)]
    white = C["white"]
    cream = C["cream"]
    moss = C["moss"]

    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = y - cy
            dist = math.sqrt(dx * dx + dy * dy)
            angle = math.atan2(dy, dx)
            floret_bump = 0.28 * math.cos(7.0 * angle + 0.4)
            if dist <= r + floret_bump:
                mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, white[0])
            else:
                nx = (x - cx) / r
                ny = (y - cy) / r
                dome = 0.25 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
                light = -0.65 * nx - 0.65 * ny + dome
                stipple = (x * 7 + y * 13) % 6
                if light > 0.52:
                    col = white[6] if stipple != 0 else white[5]
                elif light > 0.20:
                    if stipple == 1:
                        col = white[6]
                    elif stipple == 4:
                        col = cream[4]
                    else:
                        col = white[5]
                elif light > -0.14:
                    if stipple == 0:
                        col = white[5]
                    elif stipple == 3:
                        col = moss[5]
                    elif stipple == 5:
                        col = white[3]
                    else:
                        col = white[4]
                elif light > -0.40:
                    col = white[3] if stipple != 2 else white[2]
                else:
                    col = white[2] if stipple % 2 == 0 else white[1]
                put(img, x, y, col)


def make_cut_leek_flower_head():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    green = C["green"]
    foliage = C["foliage"]
    moss = C["moss"]
    cream = C["cream"]
    ink = C["ink"]
    asphalt = C["asphalt"]

    # 1. Soft two-tone opaque contact shadow under box and protruding stems
    hline(img, 3, 29, 25, asphalt[1])
    hline(img, 4, 28, 25, ink[0])
    vline(img, 29, 21, 24, asphalt[1])
    put(img, 29, 24, ink[0])
    for y in range(26, 30):
        hline(img, 11, 20, y, asphalt[1])
        if y < 29:
            hline(img, 12, 19, y, ink[0])
    hline(img, 13, 18, 30, asphalt[1])

    # 2. Shallow green seed box: back rim, side rims, and recessed interior floor
    # Top/back rim (y = 4..5)
    hline(img, 3, 28, 4, green[0])
    hline(img, 4, 16, 5, green[4])
    hline(img, 17, 27, 5, green[3])
    put(img, 3, 5, green[0])
    put(img, 28, 5, green[0])
    put(img, 4, 5, green[5])

    # Visible inner back wall (y = 6..8)
    hline(img, 5, 26, 6, green[2])
    hline(img, 5, 26, 7, green[1])
    hline(img, 5, 26, 8, green[0])

    # Recessed box floor (y = 9..18)
    for y in range(9, 19):
        for x in range(5, 27):
            col = foliage[1] if (x + y) % 2 == 0 else green[1]
            if x in (5, 6) or y == 13:
                col = green[0]
            put(img, x, y, col)

    # Left & right side rims (y = 6..18)
    for y in range(6, 19):
        put(img, 3, y, green[0])
        put(img, 4, y, green[4])
        put(img, 26, y, green[2])
        put(img, 27, y, green[3])
        put(img, 28, y, green[0])
    put(img, 4, 18, green[5])

    # 3. Back-center white globe-shaped leek flower head
    draw_leek_globe(img, 15.5, 6.6, 4.6)

    # 4. Front wall of shallow green seed box with central front notch (x = 11..20)
    # Left front wall segment (x = 3..10, y = 18..24)
    hline(img, 4, 9, 18, green[4])
    put(img, 3, 18, green[0])
    put(img, 10, 18, green[0])
    hline(img, 4, 9, 19, green[3])
    hline(img, 4, 9, 20, green[2])
    hline(img, 4, 9, 21, green[2])
    hline(img, 4, 9, 22, green[1])
    hline(img, 4, 9, 23, green[2])
    hline(img, 3, 10, 24, green[0])
    vline(img, 3, 19, 23, green[0])
    vline(img, 10, 19, 23, green[0])
    vline(img, 4, 19, 23, green[3])

    # Right front wall segment (x = 21..28, y = 18..24)
    hline(img, 22, 27, 18, green[3])
    put(img, 21, 18, green[0])
    put(img, 28, 18, green[0])
    hline(img, 22, 27, 19, green[2])
    hline(img, 22, 27, 20, green[2])
    hline(img, 22, 27, 21, green[1])
    hline(img, 22, 27, 22, green[0])
    hline(img, 22, 27, 23, green[1])
    hline(img, 21, 28, 24, green[0])
    vline(img, 28, 19, 23, green[0])
    # Lit left-facing thickness of the right notch wall
    vline(img, 21, 19, 21, green[3])
    vline(img, 21, 22, 23, green[1])

    # Lower front board beneath the notch sill (x = 11..20, y = 22..24)
    hline(img, 11, 20, 22, green[3])
    hline(img, 11, 20, 23, green[1])
    hline(img, 11, 20, 24, green[0])

    # 5. Three thick cut leek stems converging and laid together through front notch
    # Center stem (from back-center globe straight through notch to y = 28)
    for y in range(11, 28):
        put(img, 14, y, moss[0])
        put(img, 17, y, moss[0])
        if y <= 13:
            put(img, 15, y, moss[2])
            put(img, 16, y, moss[1])
        elif y in (21, 25):
            put(img, 15, y, moss[5])
            put(img, 16, y, moss[4])
        elif y >= 23:
            put(img, 15, y, moss[4])
            put(img, 16, y, moss[2])
        else:
            put(img, 15, y, moss[5])
            put(img, 16, y, moss[3])
    # Center stem cut face (y = 28..29)
    put(img, 14, 28, moss[0])
    put(img, 15, 28, cream[6])
    put(img, 16, 28, cream[4])
    put(img, 17, 28, moss[0])
    put(img, 15, 29, moss[0])
    put(img, 16, 29, moss[0])

    # Left stem (angles from under left globe into x = 11..14 through notch)
    left_rows = [
        (15, 9, moss[3], moss[2]),
        (16, 10, moss[4], moss[2]),
        (17, 10, moss[4], moss[3]),
    ]
    for y, xl, c1, c2 in left_rows:
        put(img, xl, y, moss[0])
        put(img, xl + 1, y, c1)
        put(img, xl + 2, y, c2)
        put(img, xl + 3, y, moss[0])
    for y in range(18, 27):
        put(img, 11, y, moss[0])
        put(img, 14, y, moss[0])
        if y in (21, 25):
            put(img, 12, y, moss[5])
            put(img, 13, y, moss[4])
        elif y >= 23:
            put(img, 12, y, moss[4])
            put(img, 13, y, moss[2])
        else:
            put(img, 12, y, moss[5])
            put(img, 13, y, moss[3])
    # Left stem cut face (y = 27..28)
    put(img, 11, 27, moss[0])
    put(img, 12, 27, cream[6])
    put(img, 13, 27, cream[4])
    put(img, 14, 27, moss[0])
    put(img, 12, 28, moss[0])
    put(img, 13, 28, moss[0])

    # Right stem (angles from under right globe into x = 17..20 through notch)
    right_rows = [
        (15, 19, moss[3], moss[1]),
        (16, 18, moss[4], moss[2]),
        (17, 18, moss[4], moss[2]),
    ]
    for y, xl, c1, c2 in right_rows:
        put(img, xl, y, moss[0])
        put(img, xl + 1, y, c1)
        put(img, xl + 2, y, c2)
        put(img, xl + 3, y, moss[0])
    for y in range(18, 27):
        put(img, 17, y, moss[0])
        put(img, 20, y, moss[0])
        if y in (21, 25):
            put(img, 18, y, moss[5])
            put(img, 19, y, moss[3])
        elif y >= 23:
            put(img, 18, y, moss[3])
            put(img, 19, y, moss[2])
        else:
            put(img, 18, y, moss[4])
            put(img, 19, y, moss[2])
    # Right stem cut face (y = 27..28)
    put(img, 17, 27, moss[0])
    put(img, 18, 27, cream[5])
    put(img, 19, 27, cream[3])
    put(img, 20, 27, moss[0])
    put(img, 18, 28, moss[0])
    put(img, 19, 28, moss[0])

    # 6. Front-left & front-right white globe-shaped leek flower heads inside box
    draw_leek_globe(img, 9.0, 11.7, 4.2)
    draw_leek_globe(img, 22.0, 11.7, 4.2)

    return img


def make_split_squash_seed_tray():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    wood = C["wood"]
    darkwood = C["darkwood"]
    asphalt = C["asphalt"]
    foliage = C["foliage"]
    orange = C["orange"]
    cream = C["cream"]

    # 1. Soft two-tone opaque contact shadow under the low wooden board
    hline(img, 2, 29, 15, asphalt[1])
    hline(img, 3, 28, 15, darkwood[0])
    vline(img, 30, 8, 14, asphalt[1])
    put(img, 30, 14, darkwood[0])
    put(img, 29, 14, darkwood[0])

    # 2. Low wooden board in 3/4 top-down perspective (x = 1..29, y = 5..14)
    hline(img, 2, 28, 5, wood[0])
    hline(img, 2, 28, 14, wood[0])
    vline(img, 1, 6, 13, wood[0])
    vline(img, 29, 6, 13, wood[0])

    # Top plane of wooden board (y = 6..11)
    for y in range(6, 12):
        for x in range(2, 29):
            if x == 2 or (y == 6 and x < 16):
                col = wood[6]
            elif y == 6:
                col = wood[5]
            elif (y == 8 and 4 <= x <= 25) or (y == 10 and 7 <= x <= 27):
                col = wood[3]
            elif x + y < 22:
                col = wood[5]
            elif x == 28:
                col = wood[3]
            else:
                col = wood[4]
            put(img, x, y, col)

    # Front bevel (y = 12) and front vertical thickness face (y = 13)
    for x in range(2, 29):
        bevel_col = wood[5] if x < 9 else (wood[3] if 9 <= x <= 25 else wood[4])
        put(img, x, 12, bevel_col)
        if x < 5:
            face_col = wood[4]
        elif x > 24:
            face_col = wood[1]
        elif x % 4 == 0:
            face_col = wood[3]
        else:
            face_col = wood[2]
        put(img, x, 13, face_col)

    # Cast shadow of split squash halves on the wooden board surface
    hline(img, 8, 27, 11, wood[2])
    hline(img, 10, 25, 12, wood[2])
    hline(img, 24, 27, 8, wood[2])
    hline(img, 25, 28, 9, wood[2])

    # 3. Far half of lengthwise-split dark-green acorn squash (x = 3..24, y = 0..7)
    put(img, 3, 3, foliage[0])
    put(img, 4, 2, foliage[0])
    put(img, 4, 3, orange[4])
    put(img, 4, 4, foliage[3])
    put(img, 4, 5, foliage[0])

    put(img, 5, 1, foliage[0])
    put(img, 5, 2, orange[5])
    put(img, 5, 3, orange[3])
    put(img, 5, 4, foliage[4])
    put(img, 5, 5, foliage[2])
    put(img, 5, 6, foliage[0])

    put(img, 6, 1, foliage[0])
    put(img, 6, 2, orange[5])
    put(img, 6, 3, orange[3])
    put(img, 6, 4, orange[2])
    put(img, 6, 5, foliage[3])
    put(img, 6, 6, foliage[1])

    far_crests = {7, 8, 11, 12, 15, 16, 19, 20}
    for x in range(7, 21):
        rim_hi = orange[5] if x <= 13 else orange[4]
        rim_mid = orange[4] if x <= 14 else orange[3]
        if x in far_crests:
            put(img, x, 0, foliage[0])
            put(img, x, 1, rim_hi)
            put(img, x, 2, rim_mid)
            put(img, x, 3, orange[1])
            put(img, x, 4, orange[1])
        else:
            put(img, x, 1, foliage[0])
            put(img, x, 2, rim_mid)
            put(img, x, 3, orange[1])
            put(img, x, 4, orange[1])
        if x in (7, 8):
            put(img, x, 5, foliage[2])
            put(img, x, 6, foliage[0])

    # Far half right pointed end
    put(img, 21, 1, foliage[0])
    put(img, 21, 2, orange[4])
    put(img, 21, 3, orange[2])
    put(img, 21, 4, orange[2])

    put(img, 22, 1, foliage[0])
    put(img, 22, 2, orange[3])
    put(img, 22, 3, orange[3])
    put(img, 22, 4, foliage[2])

    put(img, 23, 2, foliage[0])
    put(img, 23, 3, orange[3])
    put(img, 23, 4, foliage[1])
    put(img, 23, 5, foliage[0])

    put(img, 24, 3, foliage[0])

    # 4. Near half of lengthwise-split dark-green acorn squash (x = 6..28, y = 3..12)
    # Left pointed end (x = 6..9)
    put(img, 6, 7, foliage[0])

    put(img, 7, 6, foliage[0])
    put(img, 7, 7, orange[5])
    put(img, 7, 8, foliage[3])
    put(img, 7, 9, foliage[0])

    put(img, 8, 5, foliage[0])
    put(img, 8, 6, orange[5])
    put(img, 8, 7, orange[4])
    put(img, 8, 8, orange[4])
    put(img, 8, 9, foliage[3])
    put(img, 8, 10, foliage[0])

    put(img, 9, 4, foliage[0])
    put(img, 9, 5, orange[5])
    put(img, 9, 6, orange[3])
    put(img, 9, 7, orange[3])
    put(img, 9, 8, orange[4])
    put(img, 9, 9, foliage[3])
    put(img, 9, 10, foliage[2])
    put(img, 9, 11, foliage[0])

    # Scalloped middle body (x = 10..23): 4 scalloped crests & 3 rib-groove troughs
    near_crests = {10, 11, 14, 15, 18, 19, 22, 23}
    for x in range(10, 24):
        is_left = x <= 15
        if x in near_crests:
            put(img, x, 3, foliage[0])
            put(img, x, 4, orange[5] if is_left else orange[4])
            put(img, x, 5, orange[4] if is_left else orange[3])
            put(img, x, 6, orange[2] if x in (10, 23) else orange[1])
            put(img, x, 7, orange[2])
            put(img, x, 8, orange[5] if x in (10, 14) else orange[4])
            put(img, x, 9, orange[4] if is_left else orange[3])
            # 3/4 dark-green ribbed outer front face matching each scallop bulge
            if x in (10, 14):
                rind_top, rind_bot = foliage[4], foliage[2]
            elif x in (11, 15, 18, 22):
                rind_top, rind_bot = foliage[3], foliage[2]
            else:
                rind_top, rind_bot = foliage[2], foliage[1]
            put(img, x, 10, rind_top)
            put(img, x, 11, rind_bot)
            put(img, x, 12, foliage[0])
        else:
            put(img, x, 4, foliage[0])
            put(img, x, 5, orange[4] if x <= 17 else orange[3])
            put(img, x, 6, orange[1])
            put(img, x, 7, orange[1])
            put(img, x, 8, orange[4] if x <= 16 else orange[3])
            # Recessed dark-green rib groove between scallops
            put(img, x, 9, foliage[2] if x <= 17 else foliage[1])
            put(img, x, 10, foliage[1])
            put(img, x, 11, foliage[0])

    # Right taper & pointed acorn end (x = 24..28)
    put(img, 24, 4, foliage[0])
    put(img, 24, 5, orange[3])
    put(img, 24, 6, orange[2])
    put(img, 24, 7, orange[2])
    put(img, 24, 8, orange[3])
    put(img, 24, 9, foliage[2])
    put(img, 24, 10, foliage[1])
    put(img, 24, 11, foliage[0])

    put(img, 25, 4, foliage[0])
    put(img, 25, 5, orange[3])
    put(img, 25, 6, orange[3])
    put(img, 25, 7, orange[2])
    put(img, 25, 8, orange[3])
    put(img, 25, 9, foliage[1])
    put(img, 25, 10, foliage[0])

    put(img, 26, 5, foliage[0])
    put(img, 26, 6, orange[4])
    put(img, 26, 7, orange[3])
    put(img, 26, 8, orange[2])
    put(img, 26, 9, foliage[1])
    put(img, 26, 10, foliage[0])

    put(img, 27, 6, foliage[0])
    put(img, 27, 7, orange[3])
    put(img, 27, 8, foliage[2])
    put(img, 27, 9, foliage[0])

    put(img, 28, 7, foliage[0])

    # 5. Pale seeds clustered inside the near half's central cavity
    seeds = [
        (12, 6, cream[6]),
        (13, 6, cream[5]),
        (14, 7, cream[6]),
        (15, 7, cream[5]),
        (16, 6, cream[6]),
        (17, 6, cream[4]),
        (18, 7, cream[5]),
        (19, 7, cream[4]),
        (21, 6, cream[5]),
        (22, 7, cream[3]),
    ]
    for sx, sy, scol in seeds:
        put(img, sx, sy, scol)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-amaranth-seed-sheaf", (32, 32), make_amaranth_seed_sheaf()),
        ("fa-cut-leek-flower-head", (32, 32), make_cut_leek_flower_head()),
        ("fa-split-squash-seed-tray", (32, 16), make_split_squash_seed_tray()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()