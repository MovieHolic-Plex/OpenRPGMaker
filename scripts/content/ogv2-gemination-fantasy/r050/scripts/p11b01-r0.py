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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def paint_row(img, x_start, y, colors):
    for i, c in enumerate(colors):
        if c is not None:
            put(img, x_start + i, y, c)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: illegal color {(r, g, b)} at ({x}, {y})")


def draw_tunnel_tortoise_lamp():
    """32x32 stone tortoise statue walking right in 3/4 top-down view with lit oil lamp on shell."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    st = PAL["stone"]
    pv = PAL["pavement"]
    asp = PAL["asphalt"]
    yl = PAL["yellow"]
    og = PAL["orange"]
    cr = PAL["cream"]

    # 1. Soft opaque contact shadow on ground plane beneath walking legs
    draw.ellipse([3, 27, 27, 30], fill=asp[1])
    draw.ellipse([5, 27, 25, 29], fill=asp[0])

    # 2. Far-side walking legs (darker stone, recessed in depth)
    # Far hind leg (stepping forward into mid gap)
    paint_row(img, 10, 23, [pv[0], pv[1], pv[1], pv[0]])
    paint_row(img, 10, 24, [pv[0], pv[2], pv[1], pv[0]])
    paint_row(img, 10, 25, [pv[0], pv[2], pv[1], pv[0]])
    paint_row(img, 10, 26, [pv[0], pv[2], pv[2], pv[0]])
    paint_row(img, 10, 27, [pv[0], pv[1], pv[3], pv[3], pv[0]])
    paint_row(img, 10, 28, [pv[0], pv[0], pv[0], pv[0]])

    # Far foreleg (stepping forward under neck)
    paint_row(img, 21, 22, [pv[0], pv[1], pv[1], pv[0]])
    paint_row(img, 21, 23, [pv[0], pv[2], pv[1], pv[0]])
    paint_row(img, 21, 24, [pv[0], pv[2], pv[2], pv[1], pv[0]])
    paint_row(img, 22, 25, [pv[0], pv[2], pv[1], pv[0]])
    paint_row(img, 22, 26, [pv[0], pv[2], pv[2], pv[0]])
    paint_row(img, 22, 27, [pv[0], pv[1], pv[3], pv[3], pv[0]])
    paint_row(img, 22, 28, [pv[0], pv[0], pv[0], pv[0]])

    # 3. Underbelly plastron strip beneath shell
    hline(img, 7, 21, 22, st[1])
    hline(img, 7, 21, 23, st[0])

    # 4. Stubby pointed stone tortoise tail on left
    paint_row(img, 3, 19, [pv[0], pv[0]])
    paint_row(img, 2, 20, [pv[0], pv[4], pv[4], pv[3]])
    paint_row(img, 1, 21, [pv[0], pv[3], pv[2], pv[2], pv[1]])
    paint_row(img, 2, 22, [pv[0], pv[0], pv[0], pv[0]])

    # 5. Tortoise neck & head extending right (side/3/4 profile, clear beak & single eye)
    paint_row(img, 25, 14, [pv[0], pv[0], pv[0], pv[0]])
    paint_row(img, 24, 15, [pv[0], pv[5], pv[6], pv[5], pv[4], pv[0]])
    paint_row(img, 23, 16, [pv[0], pv[4], pv[5], pv[5], pv[0], pv[4], pv[3], pv[0]])
    paint_row(img, 22, 17, [pv[3], pv[3], pv[4], pv[3], pv[3], pv[3], pv[3], pv[2], pv[0]])
    paint_row(img, 21, 18, [pv[2], pv[2], pv[3], pv[3], pv[2], pv[2], pv[1], pv[0], pv[0]])
    paint_row(img, 21, 19, [pv[1], pv[2], pv[2], pv[2], pv[1], pv[2], pv[1], pv[0]])
    paint_row(img, 21, 20, [pv[1], pv[1], pv[2], pv[1], pv[0], pv[0], pv[0]])
    paint_row(img, 21, 21, [pv[0], pv[0], pv[0], pv[0]])

    # 6. Domed patterned stone tortoise shell (3/4 top plane + bevelled scutes + flared rim)
    shell_spans = {
        9: (10, 17),
        10: (8, 19),
        11: (7, 20),
        12: (6, 21),
        13: (6, 21),
        14: (5, 22),
        15: (5, 22),
        16: (5, 22),
        17: (5, 23),
        18: (5, 22),
        19: (4, 22),
        20: (4, 21),
        21: (4, 20),
    }

    shell_mask = set()
    for y, (x1, x2) in shell_spans.items():
        for x in range(x1, x2 + 1):
            shell_mask.add((x, y))

    for (x, y) in shell_mask:
        is_edge = any((x + dx, y + dy) not in shell_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_edge:
            put(img, x, y, st[0])
            continue

        # Base 3/4 dome shading (top plane y=10..13 bright, front flank y=14..18 graded, rim y=19..20)
        if y <= 13:
            if x <= 14:
                c = st[5]
            elif x <= 17:
                c = st[4]
            else:
                c = st[3]
            if y in (10, 11) and 9 <= x <= 14:
                c = st[6]
        elif y <= 17:
            if x <= 9:
                c = st[4]
            elif x <= 15:
                c = st[3]
            elif x <= 19:
                c = st[2]
            else:
                c = st[1]
        elif y == 18:
            c = st[1]  # groove above marginal rim
        elif y == 19:
            if x <= 11:
                c = st[5]
            elif x <= 17:
                c = st[4]
            else:
                c = st[3]
        else:  # y == 20
            if x <= 10:
                c = st[4]
            elif x <= 16:
                c = st[3]
            else:
                c = st[2]
        put(img, x, y, c)

    # Carved hexagonal tortoise scute grooves & top-left plate bevel highlights
    zig_seam = [
        (7, 13), (8, 14), (9, 14), (10, 13), (11, 13), (12, 14), (13, 14),
        (14, 13), (15, 13), (16, 14), (17, 14), (18, 13), (19, 13), (20, 14),
    ]
    for sx, sy in zig_seam:
        put(img, sx, sy, st[1])

    # Top vertebral plate dividers
    for sy in range(10, 13):
        put(img, 10, sy, st[1])
        put(img, 15, sy, st[1])

    # Side costal plate dividers & bevel highlights
    for sy in range(14, 18):
        put(img, 10, sy, st[1])
        put(img, 14, sy, st[1])
        put(img, 18, sy, st[1])

    for bx, by, bc in [
        (7, 14, st[5]), (8, 15, st[5]),
        (11, 14, st[5]), (11, 15, st[4]), (12, 15, st[4]),
        (15, 14, st[4]), (15, 15, st[4]),
        (19, 14, st[3]), (16, 11, st[5]),
    ]:
        put(img, bx, by, bc)

    # Marginal rim block notches
    for rx in (7, 10, 13, 16, 19):
        put(img, rx, 19, st[1])
        put(img, rx, 20, st[1])

    # 7. Near-side walking legs (sturdy elephantine tortoise limbs with stone claws)
    # Near hind leg (left, pushing back in stride)
    paint_row(img, 6, 21, [pv[0], pv[4], pv[3], pv[0]])
    paint_row(img, 6, 22, [pv[0], pv[5], pv[4], pv[2], pv[0]])
    paint_row(img, 5, 23, [pv[0], pv[4], pv[4], pv[3], pv[1], pv[0]])
    paint_row(img, 5, 24, [pv[0], pv[4], pv[3], pv[2], pv[1], pv[0]])
    paint_row(img, 5, 25, [pv[0], pv[4], pv[3], pv[3], pv[2], pv[0]])
    paint_row(img, 5, 26, [pv[0], pv[3], pv[2], pv[2], pv[1], pv[0]])
    paint_row(img, 5, 27, [pv[0], pv[4], pv[3], pv[3], pv[2], pv[0]])
    paint_row(img, 5, 28, [pv[0], pv[3], pv[6], pv[2], pv[6], pv[0]])
    paint_row(img, 5, 29, [pv[0], pv[0], pv[0], pv[0], pv[0]])

    # Near foreleg (front-mid, planted forward in stride)
    paint_row(img, 15, 21, [pv[0], pv[4], pv[3], pv[0]])
    paint_row(img, 15, 22, [pv[0], pv[5], pv[4], pv[2], pv[0]])
    paint_row(img, 15, 23, [pv[0], pv[5], pv[4], pv[3], pv[1], pv[0]])
    paint_row(img, 15, 24, [pv[0], pv[4], pv[3], pv[2], pv[1], pv[0]])
    paint_row(img, 15, 25, [pv[0], pv[5], pv[4], pv[3], pv[2], pv[0]])
    paint_row(img, 15, 26, [pv[0], pv[4], pv[2], pv[2], pv[1], pv[0]])
    paint_row(img, 15, 27, [pv[0], pv[4], pv[3], pv[3], pv[2], pv[0]])
    paint_row(img, 15, 28, [pv[0], pv[3], pv[6], pv[2], pv[6], pv[0]])
    paint_row(img, 15, 29, [pv[0], pv[0], pv[0], pv[0], pv[0]])

    # 8. Small lit brass oil lamp sitting squarely on the shell's 3/4 top plane
    # Subtle contact shadow on top scute under lamp base
    hline(img, 11, 15, 11, st[2])

    # Brass lamp handle (left loop), reservoir bowl, 3/4 top lid & right spout
    paint_row(img, 11, 5, [yl[0], yl[0], yl[0], yl[0]])
    paint_row(img, 8, 6, [yl[0], yl[0], yl[0], yl[5], yl[4], yl[1], yl[3], yl[0]])
    paint_row(img, 7, 7, [yl[0], yl[4], yl[0], yl[5], yl[4], yl[4], yl[3], yl[2], yl[3], yl[4], yl[3], yl[5], yl[0]])
    paint_row(img, 7, 8, [yl[0], yl[2], yl[0], yl[4], yl[3], yl[3], yl[2], yl[1], yl[2], yl[2], yl[1], yl[0]])
    paint_row(img, 8, 9, [yl[0], yl[0], yl[0], yl[3], yl[3], yl[2], yl[1], yl[0], yl[0]])
    paint_row(img, 10, 10, [yl[0], yl[0], yl[0], yl[0], yl[0], yl[0]])

    # Bright lit flame rising from lamp spout tip (x=16..20, y=1..6)
    paint_row(img, 18, 1, [og[0]])
    paint_row(img, 17, 2, [og[0], og[4], og[0]])
    paint_row(img, 17, 3, [og[0], yl[5], og[4], og[0]])
    paint_row(img, 16, 4, [og[0], og[5], cr[6], og[4], og[0]])
    paint_row(img, 16, 5, [og[0], yl[5], cr[6], og[5], og[0]])
    paint_row(img, 16, 6, [og[0], og[4], yl[5], og[3], og[0]])

    return img


def draw_giants_thimble_helmet():
    """48x32 giant metal thimble lying on its side used as a bed with dimples, pillow & red blanket."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    sl = PAL["steel"]
    asp = PAL["asphalt"]
    cr = PAL["cream"]
    rd = PAL["red"]
    sw = PAL["straw"]

    # 1. Ground contact shadow under thimble body and bed entrance
    draw.ellipse([4, 24, 44, 30], fill=asp[1])
    draw.ellipse([6, 25, 42, 29], fill=asp[0])

    # 2. Construct giant thimble silhouette mask (closed left dome + tapered barrel + flared right collar)
    thimble_mask = set()
    for y in range(2, 30):
        for x in range(2, 41):
            in_cap = (((x - 7.2) / 5.3) ** 2 + ((y - 14.6) / 8.7) ** 2) <= 1.0 and x <= 7
            t_ax = max(0.0, min(1.3, (x - 7.0) / 23.0))
            yc_b = 14.6 + 1.4 * min(1.0, t_ax)
            ry_b = 8.7 + 2.6 * min(1.0, t_ax)
            dy_nb = (y - yc_b) / ry_b
            u_coord = x + 2.5 * math.sqrt(max(0.0, 1.0 - min(1.0, dy_nb * dy_nb)))
            in_barrel = (7 <= x <= 32) and (abs(y - yc_b) <= ry_b) and (u_coord <= 31.3)

            dy_nc = (y - 16.0) / 12.3
            in_collar_band = False
            if abs(dy_nc) <= 1.0:
                x_col_left = 31.3 - 2.6 * math.sqrt(max(0.0, 1.0 - dy_nc * dy_nc))
                x_col_right = 35.2 + 3.8 * math.sqrt(max(0.0, 1.0 - dy_nc * dy_nc))
                if x_col_left <= x <= x_col_right:
                    in_collar_band = True

            if in_cap or in_barrel or in_collar_band:
                thimble_mask.add((x, y))

    # Helper for cylindrical steel shading index (1..6) from normalized vertical position (-1..1)
    def cylinder_shade(dy_n, x_pos):
        if dy_n < -0.78:
            s = 4
        elif dy_n < -0.52:
            s = 5
        elif dy_n < -0.34:
            s = 6 if x_pos <= 25 else 5
        elif dy_n < -0.08:
            s = 5
        elif dy_n < 0.24:
            s = 4
        elif dy_n < 0.54:
            s = 3
        elif dy_n < 0.78:
            s = 2
        else:
            s = 1
        return s

    base_shade_map = {}

    # Paint thimble base metallic volume & hollow open end
    for (x, y) in thimble_mask:
        is_outer = any((x + dx, y + dy) not in thimble_mask for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)])
        if is_outer:
            put(img, x, y, sl[0])
            continue

        # Check hollow opening ellipse on the right end
        mouth_val = ((x - 35.6) / 2.7) ** 2 + ((y - 16.0) / 10.4) ** 2
        if mouth_val <= 1.0:
            # Inner rolled rim crease vs deep hollow metal interior
            if mouth_val >= 0.76 and y <= 16:
                put(img, x, y, sl[0])
            elif y <= 11 or x <= 35:
                put(img, x, y, sl[1])
            else:
                put(img, x, y, sl[2])
            continue

        # Exterior collar vs tapered barrel/cap
        dy_nc = (y - 16.0) / 12.3
        x_col_seam = 31.3 - 2.6 * math.sqrt(max(0.0, 1.0 - min(1.0, dy_nc * dy_nc)))
        if x >= x_col_seam:
            s = cylinder_shade(dy_nc, 20)
            # Double-banded thimble collar groove & specular ridge
            dist_seam = x - x_col_seam
            if dist_seam < 0.95:
                s = max(1, s - 2)
            elif dist_seam < 1.95:
                s = min(6, s + 1)
            elif 2.3 <= dist_seam < 3.1 and x < 34.5:
                s = max(1, s - 1)
            put(img, x, y, sl[s])
        else:
            t_ax = max(0.0, min(1.0, (x - 7.0) / 23.0))
            yc_b = 14.6 + 1.4 * t_ax
            ry_b = 8.7 + 2.6 * t_ax
            dy_nb = (y - yc_b) / ry_b
            s = cylinder_shade(dy_nb, x)
            # Extra top-left dome sheen on closed cap
            if x <= 7 and -0.65 <= dy_nb <= -0.20:
                s = min(6, s + 1)
            base_shade_map[(x, y)] = s
            put(img, x, y, sl[s])

    # 3. Stamp crisp staggered rows of recessed 3D thimble dimples across barrel & cap
    # Concave lighting (light from top-left -> pit top-left is dark, pit bottom-right catches highlight)
    def stamp_dimple(px, py, tall=True):
        if tall:
            coords = [(px, py, -2), (px + 1, py, -1), (px, py + 1, -1), (px + 1, py + 1, +1)]
        else:
            coords = [(px, py, -2), (px + 1, py, +1)]
        if not all((cx, cy) in base_shade_map for cx, cy, _ in coords):
            return
        for cx, cy, delta in coords:
            s0 = base_shade_map[(cx, cy)]
            s1 = max(1, min(6, s0 + delta))
            put(img, cx, cy, sl[s1])

    u_cols = [11.0, 15.0, 19.0, 23.0, 27.0]
    for idx, u_val in enumerate(u_cols):
        t_est = max(0.0, min(1.0, (u_val - 8.5) / 23.0))
        yc_c = 14.6 + 1.4 * t_est
        ry_c = 8.7 + 2.6 * t_est
        slots = [-0.68, -0.24, 0.22, 0.66] if (idx % 2 == 0) else [-0.80, -0.45, 0.0, 0.44, 0.78]
        for dy_s in slots:
            py = int(round(yc_c + dy_s * ry_c))
            px = int(round(u_val - 2.5 * math.sqrt(max(0.0, 1.0 - dy_s * dy_s)))) - 1
            is_tall = abs(dy_s) < 0.58
            if is_tall and dy_s > -0.3:
                py -= 1
            stamp_dimple(px, py, tall=is_tall)

    # Small dimples on closed rounded cap
    stamp_dimple(5, 10, tall=False)
    stamp_dimple(4, 14, tall=True)
    stamp_dimple(5, 19, tall=False)

    # Near inner steel lip boundary x_lip(y): bedding starts flush behind this curved front rim
    def inner_lip_x(y):
        dy = (y - 16.0) / 10.4
        if abs(dy) >= 1.0:
            return 35
        return int(round(35.6 - 2.7 * math.sqrt(max(0.0, 1.0 - dy * dy))))

    def paint_bed_row(x_start, y, colors, contact_shade, drape_over_rim=False):
        lip = inner_lip_x(y)
        for i, c in enumerate(colors):
            if c is None:
                continue
            x = x_start + i
            if not drape_over_rim and x < lip:
                continue
            if not drape_over_rim and x == lip and c not in (cr[0], rd[0], sw[0]):
                put(img, x, y, contact_shade)
            else:
                put(img, x, y, c)

    # 4. Woven straw mattress base tucked into bottom of opening (y=24..28)
    paint_bed_row(34, 25, [sw[2], sw[3], sw[3], sw[3], sw[3], sw[3], sw[3], sw[3], sw[3], sw[3], sw[0]], sw[1])
    paint_bed_row(34, 26, [sw[1], sw[2], sw[3], sw[2], sw[3], sw[3], sw[2], sw[3], sw[2], sw[2], sw[0]], sw[1], drape_over_rim=True)
    paint_bed_row(34, 27, [sw[0], sw[1], sw[1], sw[2], sw[2], sw[2], sw[2], sw[1], sw[1], sw[1], sw[0]], sw[0], drape_over_rim=True)
    paint_bed_row(35, 28, [sw[0], sw[0], sw[0], sw[0], sw[0], sw[0], sw[0], sw[0], sw[0]], sw[0], drape_over_rim=True)

    # 5. Small plump cream pillow tucked into upper half of thimble mouth (y=9..15)
    paint_bed_row(34, 9, [cr[0], cr[0], cr[0], cr[0], cr[0]], cr[0])
    paint_bed_row(33, 10, [cr[0], cr[5], cr[6], cr[6], cr[5], cr[5], cr[0], cr[0]], cr[2])
    paint_bed_row(32, 11, [cr[4], cr[5], cr[6], cr[6], cr[5], cr[5], cr[4], cr[4], cr[4], cr[0]], cr[2])
    paint_bed_row(32, 12, [cr[4], cr[4], cr[5], cr[5], cr[5], cr[4], cr[4], cr[4], cr[3], cr[0]], cr[2])
    paint_bed_row(32, 13, [cr[3], cr[3], cr[4], cr[4], cr[4], cr[3], cr[3], cr[3], cr[2], cr[0]], cr[1])
    paint_bed_row(32, 14, [cr[2], cr[2], cr[3], cr[3], cr[3], cr[2], cr[2], cr[1], cr[0]], cr[1])
    paint_bed_row(33, 15, [cr[0], cr[0], cr[0], cr[0], cr[0], cr[0]], cr[0])

    # 6. Folded red blanket tucked inside open end & draping neatly over mattress (y=14..26)
    # Turned-back top cuff against pillow
    paint_bed_row(33, 14, [rd[0], rd[0], rd[0], rd[0], rd[0], rd[0], rd[0], rd[0]], rd[0])
    paint_bed_row(32, 15, [rd[4], rd[4], rd[5], rd[5], rd[5], rd[4], rd[4], rd[4], rd[3], rd[0]], rd[2])
    paint_bed_row(32, 16, [rd[3], rd[3], rd[4], rd[4], rd[4], rd[4], rd[4], rd[3], rd[3], rd[2], rd[0]], rd[1])
    paint_bed_row(32, 17, [rd[2], rd[1], rd[2], rd[2], rd[2], rd[2], rd[1], rd[1], rd[2], rd[3], rd[3], rd[0]], rd[1])
    # 3/4 illuminated top plane of blanket
    paint_bed_row(32, 18, [rd[3], rd[4], rd[4], rd[5], rd[5], rd[4], rd[4], rd[3], rd[4], rd[4], rd[3], rd[3], rd[0]], rd[2])
    paint_bed_row(32, 19, [rd[3], rd[3], rd[4], rd[4], rd[4], rd[4], rd[3], rd[2], rd[3], rd[4], rd[3], rd[3], rd[2], rd[0]], rd[2])
    paint_bed_row(32, 20, [rd[3], rd[3], rd[3], rd[4], rd[3], rd[3], rd[2], rd[3], rd[3], rd[3], rd[3], rd[2], rd[2], rd[0]], rd[1])
    # Front/end vertical pleated drape over mattress
    paint_bed_row(32, 21, [rd[2], rd[2], rd[3], rd[3], rd[2], rd[1], rd[2], rd[3], rd[2], rd[2], rd[2], rd[1], rd[1], rd[0]], rd[1])
    paint_bed_row(33, 22, [rd[2], rd[2], rd[3], rd[2], rd[2], rd[1], rd[2], rd[3], rd[2], rd[2], rd[1], rd[1], rd[0]], rd[1])
    paint_bed_row(33, 23, [rd[2], rd[2], rd[2], rd[2], rd[1], rd[1], rd[2], rd[2], rd[1], rd[1], rd[1], rd[1], rd[0]], rd[1])
    paint_bed_row(34, 24, [rd[0], rd[1], rd[2], rd[1], rd[1], rd[0], rd[1], rd[2], rd[1], rd[1], rd[0]], rd[0], drape_over_rim=True)
    paint_bed_row(35, 25, [rd[0], rd[1], rd[1], rd[0], None, rd[0], rd[1], rd[0], rd[0]], rd[0], drape_over_rim=True)
    paint_bed_row(36, 26, [rd[0], rd[0], None, None, None, rd[0]], rd[0], drape_over_rim=True)

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tunnel-tortoise-lamp", (32, 32), draw_tunnel_tortoise_lamp),
        ("fa-giants-thimble-helmet", (48, 32), draw_giants_thimble_helmet),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()