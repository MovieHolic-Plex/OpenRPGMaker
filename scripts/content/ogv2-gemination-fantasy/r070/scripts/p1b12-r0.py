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
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    c_core = PAL["asphalt"][0]
    c_mid = PAL["asphalt"][1]
    c_edge = PAL["pavement"][0]
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.0:
                if d < 0.55:
                    put_px(img, x, y, c_core)
                elif d < 0.82:
                    put_px(img, x, y, c_mid)
                else:
                    put_px(img, x, y, c_edge)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: illegal RGB {(r, g, b)} at ({x}, {y})")


def build_pasty_crimp_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    # Soft contact shadow on the floor
    draw_contact_shadow(img, 15.5, 27.3, 11.8, 2.8)

    # Back-center oak leg (recessed higher in 3/4 view and shaded darker)
    draw.rectangle([14, 20, 17, 24], fill=wood[0])
    for y in range(20, 25):
        put_px(img, 15, y, wood[2] if y > 21 else wood[1])
        put_px(img, 16, y, wood[1])
    put_px(img, 15, 25, wood[0])
    put_px(img, 16, 25, wood[0])

    # Front-left oak leg (slightly splayed with turned wood ring)
    fl_rows = {
        20: (5, [wood[0], wood[2], wood[1], wood[1], wood[0]]),
        21: (5, [wood[0], wood[3], wood[2], wood[1], wood[0]]),
        22: (5, [wood[0], wood[5], wood[4], wood[2], wood[0]]),
        23: (5, [wood[0], wood[5], wood[4], wood[2], wood[0]]),
        24: (4, [wood[0], wood[6], wood[5], wood[3], wood[0]]),
        25: (4, [wood[0], wood[5], wood[4], wood[2], wood[0]]),
        26: (4, [wood[0], wood[5], wood[3], wood[2], wood[0]]),
        27: (4, [wood[0], wood[4], wood[2], wood[0]]),
        28: (5, [wood[0], wood[0]]),
    }
    for y, (x0, cols) in fl_rows.items():
        for i, c in enumerate(cols):
            put_px(img, x0 + i, y, c)

    # Front-right oak leg (shaded darker on right side)
    fr_rows = {
        20: (22, [wood[0], wood[2], wood[1], wood[1], wood[0]]),
        21: (22, [wood[0], wood[2], wood[2], wood[1], wood[0]]),
        22: (22, [wood[0], wood[4], wood[3], wood[1], wood[0]]),
        23: (22, [wood[0], wood[4], wood[3], wood[1], wood[0]]),
        24: (23, [wood[0], wood[5], wood[4], wood[2], wood[0]]),
        25: (23, [wood[0], wood[4], wood[3], wood[1], wood[0]]),
        26: (23, [wood[0], wood[4], wood[2], wood[1], wood[0]]),
        27: (24, [wood[0], wood[3], wood[1], wood[0]]),
        28: (25, [wood[0], wood[0]]),
    }
    for y, (x0, cols) in fr_rows.items():
        for i, c in enumerate(cols):
            put_px(img, x0 + i, y, c)

    # Plump tan leather pasty cushion mask (D-crescent/bolster pasty silhouette)
    mask = set()
    bounds = {}
    for x in range(2, 30):
        dx = (x - 15.5) / 14.0
        y_top = int(round(4.0 + 7.8 * (dx * dx)))
        y_bot = int(round(22.0 - 6.0 * (dx * dx)))
        bounds[x] = (y_top, y_bot)
        for y in range(y_top, y_bot + 1):
            mask.add((x, y))

    # Shade plump leather volume with top-left light (3/4 top plane + front belly)
    lx, ly, lz = -0.52, -0.62, 0.59
    for (x, y) in mask:
        is_outline = (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        )
        if is_outline:
            put_px(img, x, y, cedar[0])
            continue

        y_top, y_bot = bounds[x]
        ux = (x - 15.5) / 14.2
        ymid = 0.5 * (y_top + y_bot) - 1.2
        half_h = max(2.5, 0.5 * (y_bot - y_top) + 1.4)
        uy = (y - ymid) / half_h

        nx = ux * 0.78
        ny = uy * 0.88
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        dot = nx * lx + ny * ly + nz * lz

        # Slight upward plane boost across top half
        if y <= y_top + (y_bot - y_top) * 0.52:
            dot += 0.08

        if dot > 0.74:
            col = cedar[6]
        elif dot > 0.57:
            col = cedar[5]
        elif dot > 0.36:
            col = cedar[4]
        elif dot > 0.14:
            col = cedar[3]
        elif dot > -0.08:
            col = cedar[2]
        else:
            col = cedar[1]

        # Subtle bottom-left leather bounce light & lower piping crease
        if y == y_bot - 1 and x < 17 and col == cedar[1]:
            col = cedar[2]
        put_px(img, x, y, col)

    # Leather tension creases near pinched corners & stitched lower welt detail
    for px_x, px_y, c in [
        (4, 14, cedar[2]), (5, 15, cedar[3]), (5, 13, cedar[5]),
        (27, 14, cedar[1]), (26, 15, cedar[1]), (26, 13, cedar[2]),
        (9, 13, cedar[6]), (10, 13, cedar[6]), (11, 13, cedar[6]),
        (8, 14, cedar[6]), (9, 14, cedar[6]),
    ]:
        if (px_x, px_y) in mask:
            put_px(img, px_x, px_y, c)

    # Subtle stitched leather seam accents along lower belly
    for sx in range(8, 24, 3):
        _, yb = bounds[sx]
        if (sx, yb - 2) in mask:
            put_px(img, sx, yb - 2, cedar[1] if sx > 15 else cedar[2])

    # Raised scalloped crimp seam arching across the top plane of the pasty
    for x in range(3, 29):
        dx = (x - 15.5) / 14.0
        y_top, y_bot = bounds[x]
        ys = int(round(7.6 + 5.0 * (dx * dx)))
        phase = (x - 3) % 3
        lit_side = x < 19

        if x in (3, 28):
            # Pinched crimp endpoints
            if (x, ys) in mask and ys > y_top:
                put_px(img, x, ys, cedar[5] if x == 3 else cedar[3])
            if (x, ys + 1) in mask and ys + 1 < y_bot:
                put_px(img, x, ys + 1, cedar[2] if x == 3 else cedar[1])
            continue

        if phase == 0:
            # Left puffed crest of each scallop pleat
            pts = [
                (ys - 1, cedar[2] if lit_side else cedar[1]),
                (ys, cream[5] if x < 16 else (cedar[6] if x < 22 else cedar[5])),
                (ys + 1, cedar[6] if lit_side else cedar[4]),
                (ys + 2, cedar[4] if lit_side else cedar[3]),
                (ys + 3, cedar[1]),
            ]
        elif phase == 1:
            # Rounded middle of each scallop pleat
            pts = [
                (ys - 1, cedar[2] if lit_side else cedar[1]),
                (ys, cedar[6] if lit_side else cedar[4]),
                (ys + 1, cedar[5] if lit_side else cedar[3]),
                (ys + 2, cedar[3] if lit_side else cedar[2]),
                (ys + 3, cedar[1]),
            ]
        else:
            # Diagonal tucked pinch between scallop lobes (creates scalloped wave)
            pts = [
                (ys - 1, cedar[3] if lit_side else cedar[2]),
                (ys, cedar[1]),
                (ys + 1, cedar[3] if lit_side else cedar[2]),
                (ys + 2, cedar[1]),
            ]

        for py, col in pts:
            if y_top < py < y_bot and (x, py) in mask:
                put_px(img, x, py, col)

    return img


def build_bagel_basket_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    bread = PAL["floorwood"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]

    # Soft contact shadow under wicker tub base
    draw_contact_shadow(img, 15.5, 28.5, 11.2, 2.3)

    # 1. Unified wicker tub shell (high curved back + wrap-around arms + low base)
    chair_mask = set()
    chair_bounds = {}
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        y_top = int(round(2.0 + 11.0 * (dx * dx)))
        if x in (2, 29):
            y_bot = 21
        elif x in (3, 28):
            y_bot = 24
        else:
            dx_b = (x - 15.5) / 12.6
            y_bot = int(round(28.2 - 4.2 * (dx_b * dx_b)))
        chair_bounds[x] = (y_top, y_bot)
        for y in range(y_top, y_bot + 1):
            chair_mask.add((x, y))

    # Draw concave inner backrest & rolled braided backrest rim
    for (x, y) in chair_mask:
        is_outline = (
            (x - 1, y) not in chair_mask
            or (x + 1, y) not in chair_mask
            or (x, y - 1) not in chair_mask
            or (x, y + 1) not in chair_mask
        )
        if is_outline:
            put_px(img, x, y, straw[0])
            continue

        y_top, _ = chair_bounds[x]
        # Rolled braided upper rim along the high curved back
        if y <= y_top + 2:
            if y == y_top + 2 and 5 <= x <= 26:
                put_px(img, x, y, straw[1])
            else:
                braid = (x + y) % 3
                if x < 18:
                    col = straw[5] if braid == 0 else (straw[4] if braid == 1 else straw[3])
                else:
                    col = straw[4] if braid == 0 else (straw[3] if braid == 1 else straw[2])
                put_px(img, x, y, col)
        else:
            # Concave interior wicker lattice (left inner curve is shaded, right catches top-left light)
            ux = (x - 15.5) / 13.0
            weave = ((x // 2) + y) % 2
            if ux < -0.25:
                base_idx = 1 + weave
            elif ux < 0.25:
                base_idx = 2 + weave
            else:
                base_idx = 3 + weave
            if (x + y * 2) % 4 == 0:
                base_idx = max(1, base_idx - 1)
            put_px(img, x, y, straw[min(4, base_idx)])

    # 2. Thick golden bread-ring (bagel) cushion nested inside the tub
    cx, cy = 15.5, 15.1
    rx_out, ry_out = 11.4, 6.4
    bagel_mask = set()
    hole_mask = set()

    for y in range(8, 23):
        for x in range(4, 28):
            ux = (x - cx) / rx_out
            uy = (y - cy) / ry_out
            r = math.sqrt(ux * ux + uy * uy)
            if r <= 1.0:
                # Central hollow hole of the bagel
                hx = (x - 15.5) / 3.4
                hy = (y - 15.0) / 1.85
                hr = math.sqrt(hx * hx + hy * hy)
                if hr < 0.92:
                    hole_mask.add((x, y))
                else:
                    bagel_mask.add((x, y))

    # Dark central hollow (deep shadow inside the bagel hole)
    for (x, y) in hole_mask:
        hx = (x - 15.5) / 3.4
        hy = (y - 15.0) / 1.85
        hr = math.sqrt(hx * hx + hy * hy)
        if hr < 0.58:
            put_px(img, x, y, darkwood[0])
        elif hy < 0.0:
            put_px(img, x, y, darkwood[1])
        else:
            put_px(img, x, y, bread[0])

    # Shade toroidal golden bread-ring volume
    lx, ly, lz = -0.48, -0.58, 0.66
    r_mid = 0.62
    r_tube = 0.38
    for (x, y) in bagel_mask:
        on_edge = (
            (x - 1, y) not in bagel_mask
            or (x + 1, y) not in bagel_mask
            or (x, y - 1) not in bagel_mask
            or (x, y + 1) not in bagel_mask
        )
        if on_edge:
            put_px(img, x, y, bread[0])
            continue

        ux = (x - cx) / rx_out
        uy = (y - cy) / ry_out
        r = max(0.01, math.sqrt(ux * ux + uy * uy))
        dr = max(-0.98, min(0.98, (r - r_mid) / r_tube))
        tz = math.sqrt(max(0.04, 1.0 - dr * dr))

        nx = dr * (ux / r)
        ny = dr * (uy / r) * 1.12
        norm_len = math.sqrt(nx * nx + ny * ny + tz * tz)
        dot = (nx * lx + ny * ly + tz * lz) / norm_len

        if dot > 0.80:
            col = orange[5]
        elif dot > 0.66:
            col = bread[5]
        elif dot > 0.46:
            col = bread[4]
        elif dot > 0.22:
            col = bread[3]
        elif dot > -0.02:
            col = bread[2]
        else:
            col = bread[1]

        put_px(img, x, y, col)

    # Sesame seed highlights & baked crust texture dots on the golden bagel
    sesame_coords = [
        (9, 11), (13, 10), (17, 10), (21, 11),
        (7, 14), (10, 16), (23, 13), (15, 18), (20, 17), (11, 13),
    ]
    for sx, sy in sesame_coords:
        if (sx, sy) in bagel_mask:
            put_px(img, sx, sy, cream[5] if sx < 19 else bread[5])

    # 3. Low wicker tub front basket & braided rim wrapping in front of the bagel's lower edge
    front_mask = set()
    front_top = {}
    for x in range(2, 30):
        dx = (x - 15.5) / 13.5
        y_rim = int(round(20.6 - 7.6 * (dx * dx)))
        _, y_bot = chair_bounds[x]
        y_rim = max(y_rim, chair_bounds[x][0])
        front_top[x] = y_rim
        for y in range(y_rim, y_bot + 1):
            if (x, y) in chair_mask:
                front_mask.add((x, y))

    for (x, y) in front_mask:
        _, y_bot = chair_bounds[x]
        y_rim = front_top[x]
        outer_border = (
            (x - 1, y) not in chair_mask
            or (x + 1, y) not in chair_mask
            or (x, y + 1) not in chair_mask
        )
        if outer_border:
            put_px(img, x, y, straw[0])
            continue

        ux = (x - 15.5) / 13.5
        # Top inner lip crease where bagel tucks into basket
        if y == y_rim and 5 <= x <= 26:
            put_px(img, x, y, straw[0])
            continue

        # Rolled braided front rim right below lip crease
        if y == y_rim + 1:
            braid = (x + y) % 3
            if ux < -0.1:
                col = straw[5] if braid == 0 else straw[4]
            elif ux < 0.35:
                col = straw[4] if braid != 2 else straw[3]
            else:
                col = straw[3] if braid == 0 else straw[2]
            put_px(img, x, y, col)
            continue

        # Bottom braided base skirt ring
        if y == y_bot - 1:
            braid = x % 2
            if ux < 0.0:
                col = straw[4] if braid == 0 else straw[2]
            elif ux < 0.4:
                col = straw[3] if braid == 0 else straw[1]
            else:
                col = straw[2] if braid == 0 else straw[1]
            put_px(img, x, y, col)
            continue

        # Crisscross woven wicker reeds across convex front cylinder
        row_idx = y - (y_rim + 2)
        reed_phase = (x + (row_idx % 2) * 2) % 4
        is_knot = reed_phase == 0

        if ux < -0.35:
            hi, lo = straw[4], straw[2]
        elif ux < 0.05:
            hi, lo = straw[5] if (row_idx % 2 == 0 and reed_phase == 1) else straw[4], straw[2]
        elif ux < 0.45:
            hi, lo = straw[3], straw[1]
        else:
            hi, lo = straw[2], straw[1]

        put_px(img, x, y, lo if is_knot else hi)

    return img


def pear_half_width(y):
    if y < 9:
        return 0.0
    if y <= 17:
        t = (y - 9.0) / 8.0
        return 6.0 + 1.9 * (t ** 1.25)
    if y <= 32:
        s = (y - 17.0) / 15.0
        return 7.9 + 4.6 * (0.5 - 0.5 * math.cos(math.pi * s))
    dy = (y - 32.0) / 11.2
    if dy > 1.0:
        return 0.0
    return 12.5 * math.sqrt(max(0.0, 1.0 - dy * dy))


def build_cider_pear_spigot():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cha = PAL["cha"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    steel = PAL["steel"]
    foliage = PAL["foliage"]
    yellow = PAL["yellow"]

    # 1. Contact shadow under wide pear base
    draw_contact_shadow(img, 15.5, 43.8, 11.8, 2.8)

    # 2. Sturdy dark-oak barrel cradle feet peeking under lower belly
    for fx0, is_left in [(6, True), (21, False)]:
        for fy in range(41, 45):
            for fx in range(fx0, fx0 + 5):
                if fy == 44 and fx in (fx0, fx0 + 4):
                    continue
                border = (
                    fx in (fx0, fx0 + 4)
                    or fy == 44
                    or (fy == 43 and fx in (fx0, fx0 + 4))
                )
                if border:
                    put_px(img, fx, fy, darkwood[0])
                else:
                    if is_left:
                        c = darkwood[4] if fx == fx0 + 1 else (darkwood[3] if fx == fx0 + 2 else darkwood[2])
                    else:
                        c = darkwood[3] if fx == fx0 + 1 else (darkwood[2] if fx == fx0 + 2 else darkwood[1])
                    put_px(img, fx, fy, c)

    # 3. Pear-shaped oak barrel body mask (widens toward its base)
    barrel_mask = set()
    row_hw = {}
    for y in range(8, 44):
        if y <= 11:
            # Elliptical narrow top rim at y=8..11
            ey = (y - 9.8) / 2.2
            if abs(ey) <= 1.0:
                hw = 6.1 * math.sqrt(max(0.0, 1.0 - ey * ey))
            else:
                hw = 0.0
            if y >= 10:
                hw = max(hw, pear_half_width(y))
        else:
            hw = pear_half_width(y)
        row_hw[y] = hw
        if hw > 0.5:
            x_min = int(math.ceil(15.5 - hw))
            x_max = int(math.floor(15.5 + hw))
            for x in range(x_min, x_max + 1):
                barrel_mask.add((x, y))

    # Shade oak staves following pear curvature & top-left 3/4 lighting
    stave_seams = [-0.70, -0.36, 0.0, 0.36, 0.70]
    lx, ly, lz = -0.54, -0.52, 0.66

    for (x, y) in barrel_mask:
        is_outline = (
            (x - 1, y) not in barrel_mask
            or (x + 1, y) not in barrel_mask
            or (x, y - 1) not in barrel_mask
            or (x, y + 1) not in barrel_mask
        )
        if is_outline:
            put_px(img, x, y, cha[0])
            continue

        hw = max(1.0, row_hw[y])
        u = max(-0.98, min(0.98, (x - 15.5) / hw))

        # Slope of pear wall gives upward-facing normal component on the swelling belly
        hw_prev = row_hw.get(y - 1, hw)
        hw_next = row_hw.get(y + 1, hw)
        slope = 0.5 * (hw_next - hw_prev)
        ny = -slope * 0.75
        if y > 34:
            ny += ((y - 34.0) / 9.0) * 0.65

        nx = u * 0.88
        nz = math.sqrt(max(0.08, 1.0 - min(0.92, u * u)))
        nlen = math.sqrt(nx * nx + ny * ny + nz * nz)
        dot = (nx * lx + ny * ly + nz * lz) / nlen

        # Map dot product to cha oak ramp [1..7]
        if dot > 0.78:
            idx = 7
        elif dot > 0.62:
            idx = 6
        elif dot > 0.44:
            idx = 5
        elif dot > 0.24:
            idx = 4
        elif dot > 0.04:
            idx = 3
        elif dot > -0.16:
            idx = 2
        else:
            idx = 1

        # Curved vertical stave seam grooves converging toward narrow top
        min_seam_dist = min(abs(u - s) for s in stave_seams)
        seam_thresh = 0.55 / hw
        if min_seam_dist < seam_thresh and y > 11:
            idx = max(1, idx - 2)
        elif ((x * 3 + y) % 11 == 0) and 13 < y < 40 and idx in (3, 4, 5):
            # Subtle vertical woodgrain fleck
            idx = max(2, idx - 1)

        put_px(img, x, y, cha[idx])

    # Recessed top wooden chime rim around narrow barrel mouth (before leaf lid)
    for y in range(7, 13):
        for x in range(9, 23):
            ux = (x - 15.5) / 6.1
            uy = (y - 9.6) / 2.3
            r = math.sqrt(ux * ux + uy * uy)
            if r <= 1.0:
                if r > 0.80:
                    put_px(img, x, y, cha[0])
                elif r > 0.56:
                    put_px(img, x, y, cha[6] if (ux + uy < 0) else cha[4])
                else:
                    put_px(img, x, y, cha[1] if ux < 0.2 else cha[2])

    # 4. Three wrought-iron hoops curving downward across the 3/4 pear contour
    hoops = [
        (12.2, 2.3, 2.1, [-0.45, 0.45]),
        (21.0, 3.6, 2.3, [-0.55, 0.0, 0.55]),
        (36.2, 3.7, 2.3, [-0.62, 0.62]),
    ]
    for y0, drop, thick, rivet_us in hoops:
        for y in range(11, 43):
            hw = row_hw.get(y, 0.0)
            if hw < 1.0:
                continue
            x_min = int(math.ceil(15.5 - hw))
            x_max = int(math.floor(15.5 + hw))
            for x in range(x_min, x_max + 1):
                if (x, y) not in barrel_mask:
                    continue
                u = max(-1.0, min(1.0, (x - 15.5) / hw))
                y_curve = y0 + drop * math.sqrt(max(0.0, 1.0 - u * u))

                # 1px cast shadow directly beneath hoop onto oak staves
                if y_curve + thick <= y < y_curve + thick + 1.0:
                    if x not in (x_min, x_max):
                        put_px(img, x, y, cha[1] if u < 0.35 else cha[0])
                    continue

                if y_curve <= y < y_curve + thick:
                    if x in (x_min, x_max):
                        put_px(img, x, y, steel[0])
                        continue
                    is_bot_edge = (y + 1.0 >= y_curve + thick)
                    if is_bot_edge and u > 0.25:
                        col = steel[0]
                    elif u < -0.55:
                        col = steel[3]
                    elif u < -0.18:
                        col = steel[5] if not is_bot_edge else steel[4]
                    elif u < 0.22:
                        col = steel[4] if not is_bot_edge else steel[3]
                    elif u < 0.58:
                        col = steel[2]
                    else:
                        col = steel[1]

                    # Metallic rivets along hoop
                    for ru in rivet_us:
                        rx = int(round(15.5 + ru * hw))
                        ry = int(round(y_curve + 0.6))
                        if x == rx and y == ry:
                            col = steel[6] if ru < 0.3 else steel[4]
                        elif x == rx + 1 and y == ry:
                            col = steel[0]
                    put_px(img, x, y, col)

    # 5. Leaf-shaped lid covering the narrow top + curved wooden stem handle
    ax, ay = 9.0, 7.6
    bx, by = 23.8, 10.0
    vx, vy = bx - ax, by - ay
    vlen = math.sqrt(vx * vx + vy * vy)
    ux_dir, uy_dir = vx / vlen, vy / vlen
    px_dir, py_dir = -uy_dir, ux_dir

    leaf_blade = set()
    leaf_coords = {}
    for y in range(3, 14):
        for x in range(7, 25):
            dx, dy = x - ax, y - ay
            t = (dx * ux_dir + dy * uy_dir) / vlen
            perp = dx * px_dir + dy * py_dir
            if 0.0 <= t <= 1.0:
                half_w = 4.35 * math.sin(math.pi * (t ** 0.70)) * (1.0 - 0.16 * t)
                # Slightly asymmetric plump leaf belly in 3/4 view
                upper_w = half_w * 0.92
                lower_w = half_w * 1.05
                if -upper_w <= perp <= lower_w:
                    leaf_blade.add((x, y))
                    leaf_coords[(x, y)] = (t, perp, upper_w, lower_w)

    # Drop shadow from overhanging leaf lid onto upper barrel neck
    for (x, y) in leaf_blade:
        if (x, y + 2) in barrel_mask and (x, y + 2) not in leaf_blade:
            if x > 10 and y + 2 <= 13:
                put_px(img, x, y + 2, cha[1] if x < 19 else cha[0])

    # Solid 1px lower-front lid rim thickness so the leaf reads as a fitted lid
    lid_full = set(leaf_blade)
    for (x, y) in list(leaf_blade):
        if y >= 8 and (x, y + 1) not in leaf_blade:
            lid_full.add((x, y + 1))

    for (x, y) in lid_full:
        is_outline = (
            (x - 1, y) not in lid_full
            or (x + 1, y) not in lid_full
            or (x, y - 1) not in lid_full
            or (x, y + 1) not in lid_full
        )
        if is_outline:
            put_px(img, x, y, foliage[0])
            continue

        if (x, y) not in leaf_blade:
            put_px(img, x, y, foliage[1])
            continue

        t, perp, upper_w, lower_w = leaf_coords[(x, y)]
        # Central midrib vein and two diagonal lateral leaf veins
        is_midrib = abs(perp - 0.15) < 0.55 and 0.10 < t < 0.86
        is_lat_vein_1 = abs((t - 0.30) * 8.0 - abs(perp) * 0.85) < 0.52 and 0.30 < t < 0.56 and abs(perp) > 0.8
        is_lat_vein_2 = abs((t - 0.54) * 8.0 - abs(perp) * 0.85) < 0.52 and 0.54 < t < 0.76 and abs(perp) > 0.7

        if is_midrib:
            put_px(img, x, y, foliage[6] if t < 0.70 else foliage[5])
        elif abs(perp - 0.85) < 0.48 and 0.14 < t < 0.80:
            # Subtle shadow groove directly below raised midrib
            put_px(img, x, y, foliage[2])
        elif is_lat_vein_1 or is_lat_vein_2:
            put_px(img, x, y, foliage[6] if perp < 0 else foliage[5])
        else:
            # Leaf blade top-left to bottom-right shading
            shade_val = -perp * 0.22 - t * 0.45
            if shade_val > 0.05:
                col = foliage[5]
            elif shade_val > -0.25:
                col = foliage[4]
            elif shade_val > -0.52:
                col = foliage[3]
            else:
                col = foliage[2]
            put_px(img, x, y, col)

    # Ensure crisp pointed leaf tip pixel on right end
    put_px(img, 23, 10, foliage[0])
    put_px(img, 22, 10, foliage[4])

    # Small curved wooden petiole/stem knob at left base of the leaf lid
    stem_pixels = [
        (9, 7, wood[0]), (10, 7, wood[3]),
        (8, 6, wood[0]), (9, 6, wood[5]), (10, 6, wood[0]),
        (8, 5, wood[0]), (9, 5, wood[6]), (10, 5, wood[0]),
        (8, 4, wood[0]), (9, 4, wood[5]), (10, 4, wood[2]), (11, 4, wood[0]),
        (9, 3, wood[0]), (10, 3, wood[0]),
    ]
    for sx, sy, sc in stem_pixels:
        put_px(img, sx, sy, sc)

    # 6. Blunt brass tap (spigot) mounted low on the front belly
    # Cast shadow from protruding spigot onto lower-right oak staves & hoop
    shadow_pts = [
        (18, 31), (19, 32), (20, 33), (20, 34), (20, 35),
        (20, 36), (20, 37), (20, 38), (19, 39), (18, 39), (17, 39),
    ]
    for sx, sy in shadow_pts:
        if (sx, sy) in barrel_mask:
            cur = img.getpixel((sx, sy))
            if cur in steel:
                put_px(img, sx, sy, steel[0])
            else:
                put_px(img, sx, sy, cha[0] if sx <= 19 else cha[1])

    # Round brass mounting flange / escutcheon plate against barrel front (x=12..17, y=30..36)
    for fy in range(30, 37):
        for fx in range(12, 18):
            if (fx in (12, 17)) and (fy in (30, 36)):
                continue
            border = (
                fx in (12, 17)
                or fy in (30, 36)
                or (fx in (13, 16) and fy in (30, 36))
            )
            if border:
                put_px(img, fx, fy, yellow[0])
            else:
                if fx + fy <= 46:
                    put_px(img, fx, fy, yellow[4])
                elif fx + fy <= 48:
                    put_px(img, fx, fy, yellow[3])
                else:
                    put_px(img, fx, fy, yellow[1])

    # Stubby T-bar turn-valve handle on top of the tap (x=13..18, y=27..30)
    t_handle = {
        27: (13, [yellow[0], yellow[0], yellow[0], yellow[0], yellow[0], yellow[0]]),
        28: (13, [yellow[0], yellow[5], yellow[5], yellow[4], yellow[3], yellow[0]]),
        29: (13, [yellow[0], yellow[0], yellow[4], yellow[2], yellow[0], yellow[0]]),
        30: (14, [yellow[0], yellow[4], yellow[2], yellow[0]]),
    }
    for ty, (tx0, cols) in t_handle.items():
        for i, c in enumerate(cols):
            put_px(img, tx0 + i, ty, c)

    # Chunky blunt brass tap body & stout flat-bottomed nozzle (x=13..19, y=31..38)
    spout_rows = {
        31: (13, [yellow[0], yellow[0], yellow[0], yellow[0], yellow[0], yellow[0]]),
        32: (13, [yellow[4], yellow[5], yellow[5], yellow[4], yellow[3], yellow[0]]),
        33: (13, [yellow[3], yellow[4], yellow[4], yellow[3], yellow[2], yellow[0]]),
        34: (13, [yellow[2], yellow[2], yellow[3], yellow[3], yellow[1], yellow[0]]),
        35: (14, [yellow[0], yellow[0], yellow[3], yellow[2], yellow[1], yellow[0]]),
        36: (15, [yellow[0], yellow[4], yellow[3], yellow[1], yellow[0]]),
        37: (15, [yellow[0], yellow[3], yellow[2], yellow[1], yellow[0]]),
        38: (15, [yellow[0], yellow[0], yellow[0], yellow[0], yellow[0]]),
    }
    for sy, (sx0, cols) in spout_rows.items():
        for i, c in enumerate(cols):
            put_px(img, sx0 + i, sy, c)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pasty-crimp-seat", (32, 32), build_pasty_crimp_seat()),
        ("fa-bagel-basket-chair", (32, 32), build_bagel_basket_chair()),
        ("fa-cider-pear-spigot", (32, 48), build_cider_pear_spigot()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()