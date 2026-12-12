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


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def put(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        if rgb is None:
            img.putpixel((x, y), (0, 0, 0, 0))
        else:
            img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def fill_rect(img, x0, y0, x1, y1, rgb):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, rgb)


def quad_bezier(p0, p1, p2, t):
    u = 1.0 - t
    return (
        u * u * p0[0] + 2.0 * u * t * p1[0] + t * t * p2[0],
        u * u * p0[1] + 2.0 * u * t * p1[1] + t * t * p2[1],
    )


def bezier_tube_mask(w, h, p0, p1, p2, radius_fn, steps=80):
    mask = set()
    samples = []
    for i in range(steps + 1):
        t = i / float(steps)
        bx, by = quad_bezier(p0, p1, p2, t)
        r = radius_fn(t)
        samples.append((bx, by, r, t))
    for y in range(h):
        for x in range(w):
            for bx, by, r, _ in samples:
                if (x - bx) ** 2 + (y - by) ** 2 <= r * r:
                    mask.add((x, y))
                    break
    return mask, samples


def split_border_interior(mask):
    border = set()
    interior = set()
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            border.add((x, y))
        else:
            interior.add((x, y))
    return border, interior


def ellipse_mask(w, h, cx, cy, rx, ry):
    mask = set()
    for y in range(h):
        for x in range(w):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                mask.add((x, y))
    return mask


def draw_leaf(img, p0, p1, p2, is_right=False, is_front=False):
    w, h = img.size
    fol = PAL["foliage"]
    moss = PAL["moss"]

    def r_fn(t):
        return 1.9 + 1.85 * math.sin(math.pi * (0.14 + 0.78 * t))

    mask, samples = bezier_tube_mask(w, h, p0, p1, p2, r_fn, steps=72)
    border, interior = split_border_interior(mask)

    for x, y in border:
        put(img, x, y, fol[0])

    cx_leaf = sum(x for x, _ in mask) / max(1, len(mask))
    cy_leaf = sum(y for _, y in mask) / max(1, len(mask))

    for x, y in interior:
        best_t = 0.5
        best_d2 = 1e9
        best_pt = (x, y)
        for bx, by, _, t in samples:
            d2 = (x - bx) ** 2 + (y - by) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best_t = t
                best_pt = (bx, by)

        dx_l = (x - cx_leaf) * (-0.45) + (y - cy_leaf) * (-0.55)
        cross = (y - best_pt[1]) * (-0.35) + (x - best_pt[0]) * (-0.25)
        val = 3.6 + 0.45 * dx_l + 0.55 * cross
        if is_right:
            val -= 0.75
        if is_front and best_t > 0.65:
            val -= 0.6
        if best_t < 0.22:
            val -= 0.7

        idx = max(1, min(6, int(round(val))))
        put(img, x, y, fol[idx])

    # Midrib vein and small lateral vein ticks
    vein_pts = []
    for i in range(8, 62):
        t = i / 72.0
        bx, by = quad_bezier(p0, p1, p2, t)
        vx, vy = int(round(bx)), int(round(by))
        if (vx, vy) in interior and (vx, vy) not in vein_pts:
            vein_pts.append((vx, vy))

    for idx_v, (vx, vy) in enumerate(vein_pts):
        if not is_right and idx_v < len(vein_pts) * 0.65:
            put(img, vx, vy, moss[5])
        else:
            put(img, vx, vy, moss[4])

        if idx_v in (2, 4):
            ny = vy - 1
            if (vx, ny) in interior:
                put(img, vx, ny, fol[6] if not is_right else fol[5])


def draw_cauliflower_wrapping_cradle():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    fol = PAL["foliage"]
    cream = PAL["cream"]
    asp = PAL["asphalt"]

    # 1. Grounded contact shadow beneath the wooden cradle
    for x in range(5, 27):
        put(img, x, 29, asp[0] if 6 <= x <= 25 else asp[1])
    for x in range(6, 26):
        put(img, x, 30, asp[0] if 8 <= x <= 23 else asp[1])
    for x in range(8, 24):
        put(img, x, 28, asp[0])

    # 2. Wooden cradle back rail and side top rails (3/4 view)
    for x in range(6, 26):
        put(img, x, 10, wood[0])
        put(img, x, 11, wood[5] if x < 16 else wood[4])
    fill_rect(img, 6, 12, 25, 17, wood[1])
    for x in range(7, 25):
        put(img, x, 12, wood[2])

    # Sloping left & right side rims of cradle
    for y in range(11, 20):
        lx = 5 if y < 15 else 4
        rx = 26 if y < 15 else 27
        put(img, lx, y, wood[0])
        put(img, lx + 1, y, wood[6] if y < 16 else wood[5])
        put(img, lx + 2, y, wood[2])

        put(img, rx, y, wood[0])
        put(img, rx - 1, y, wood[4] if y < 16 else wood[3])
        put(img, rx - 2, y, wood[1])

    # 3. Back two broad green wrapping leaves folded outward over back corners
    draw_leaf(img, (11.5, 13.0), (6.5, 7.0), (3.2, 9.2), is_right=False, is_front=False)
    draw_leaf(img, (19.5, 13.0), (24.5, 7.0), (27.8, 9.2), is_right=True, is_front=False)

    # Inner leaf collar cupping cauliflower head
    collar = ellipse_mask(w, h, 15.5, 14.5, 9.6, 5.8)
    c_border, c_int = split_border_interior(collar)
    for x, y in c_border:
        put(img, x, y, fol[0])
    for x, y in c_int:
        put(img, x, y, fol[3] if x < 15 and y < 14 else (fol[2] if x < 20 else fol[1]))

    # 4. Large ivory cauliflower head built from overlapping bumpy floret domes
    # Ordered back-to-front / bottom-to-top priority for crisp floret overlap crevices
    florets = [
        (11.2, 17.0, 3.0),
        (19.8, 17.0, 3.0),
        (15.5, 17.4, 3.2),
        (9.5, 13.8, 3.3),
        (21.5, 13.8, 3.2),
        (13.0, 6.8, 3.6),
        (18.0, 6.8, 3.5),
        (9.8, 9.8, 3.3),
        (21.2, 10.0, 3.2),
        (13.0, 13.5, 3.7),
        (18.0, 13.5, 3.6),
        (15.3, 9.5, 4.0),
    ]

    cauli_mask = set()
    owner = {}
    for idx_f, (fx, fy, fr) in enumerate(florets):
        for y in range(h):
            for x in range(w):
                if (x - fx) ** 2 + (y - fy) ** 2 <= fr * fr:
                    cauli_mask.add((x, y))
                    owner[(x, y)] = idx_f

    cauli_border, cauli_int = split_border_interior(cauli_mask)
    for x, y in cauli_border:
        put(img, x, y, cream[0])

    for x, y in cauli_int:
        idx_f = owner[(x, y)]
        fx, fy, fr = florets[idx_f]
        nx = (x - fx) / fr
        ny = (y - fy) / fr
        local_l = (-0.65 * nx) + (-0.75 * ny)

        gx = (x - 15.5) / 9.0
        gy = (y - 11.5) / 8.5
        global_l = (-0.55 * gx) + (-0.65 * gy)

        # Detect floret boundary crevices between overlapping domes
        is_crevice = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb in owner and owner[nb] > idx_f:
                is_crevice = True
                break

        val = 3.8 + 1.35 * local_l + 1.25 * global_l
        # Subtle cauliflower curd bumpy texture
        tex = ((x * 5 + y * 11 + idx_f * 3) % 7)
        if tex == 0:
            val += 0.55
        elif tex == 3:
            val -= 0.45

        if is_crevice:
            val = min(val - 1.3, 2.3)

        shade = max(1, min(6, int(round(val))))
        put(img, x, y, cream[shade])

    # Crisp curd highlights on top-left florets & Y-crevice accents
    for hx, hy in ((12, 5), (13, 5), (14, 8), (15, 8), (9, 9), (12, 12)):
        if (hx, hy) in cauli_int:
            put(img, hx, hy, cream[6])
    for cx_p, cy_p in ((15, 6), (11, 11), (16, 13), (19, 11), (15, 15)):
        if (cx_p, cy_p) in cauli_int:
            put(img, cx_p, cy_p, cream[1])

    # 5. Shallow wooden cradle front rail, slatted front face, and corner rocker feet
    # Top edge of front rail
    for x in range(5, 27):
        put(img, x, 19, wood[0])
        if x < 13:
            put(img, x, 20, wood[6])
        elif x < 21:
            put(img, x, 20, wood[5])
        else:
            put(img, x, 20, wood[4])

    # Outer vertical outlines of cradle front
    for y in range(19, 28):
        put(img, 4, y, wood[0])
        put(img, 27, y, wood[0])

    # Left & right corner posts + cradle rocker feet
    for y in range(20, 28):
        put(img, 5, y, wood[5] if y < 26 else wood[4])
        put(img, 6, y, wood[4] if y < 26 else wood[3])
        put(img, 7, y, wood[2])

        put(img, 24, y, wood[1])
        put(img, 25, y, wood[3] if y < 26 else wood[2])
        put(img, 26, y, wood[2] if y < 26 else wood[1])

    for x in range(5, 9):
        put(img, x, 28, wood[0])
    put(img, 8, 27, wood[3])

    for x in range(23, 27):
        put(img, x, 28, wood[0])
    put(img, 23, 27, wood[2])

    # Two horizontal front planks between corner posts (x=8..23, y=21..27)
    for x in range(8, 24):
        # Upper plank (y=21..23)
        put(img, x, 21, wood[5] if x < 16 else wood[4])
        put(img, x, 22, wood[4] if x < 18 else wood[3])
        put(img, x, 23, wood[3] if x < 14 else wood[2])
        # Horizontal slat gap (y=24)
        put(img, x, 24, wood[1] if x < 15 else wood[0])
        # Lower plank (y=25..26)
        put(img, x, 25, wood[4] if x < 15 else wood[3])
        put(img, x, 26, wood[3] if x < 13 else wood[2])
        # Bottom cradle arch outline (y=27)
        if 9 <= x <= 22:
            put(img, x, 27, wood[0])

    # Subtle wood grain details on front planks
    put(img, 12, 22, wood[5])
    put(img, 13, 22, wood[5])
    put(img, 19, 22, wood[2])
    put(img, 15, 25, wood[2])
    put(img, 16, 25, wood[2])

    # Cast shadow on front cradle corners before front leaves drape over them
    for sx, sy in ((8, 21), (9, 21), (8, 22), (22, 21), (23, 21), (23, 22)):
        put(img, sx, sy, wood[1])

    # 6. Front two broad green wrapping leaves folded outward over front corners
    draw_leaf(img, (11.0, 17.6), (6.0, 18.8), (3.2, 23.2), is_right=False, is_front=True)
    draw_leaf(img, (20.0, 17.6), (25.0, 18.8), (27.8, 23.2), is_right=True, is_front=True)

    return img


def draw_pear_half(img, x0, y0, tilt=0, right_shaded=False):
    yel = PAL["yellow"]
    wood = PAL["wood"]

    # Classic pear silhouette (6x7 px): narrow neck at top, plump rounded base below
    # tilt: -1 tilts neck slightly left, +1 tilts neck slightly right, 0 upright
    rows = [
        (2, 3),  # y0+0: top neck / stem outline
        (1, 4),  # y0+1: narrow neck
        (0, 5),  # y0+2: widening shoulder
        (0, 5),  # y0+3: wide belly (upper seed hollow)
        (0, 5),  # y0+4: wide belly (lower seed hollow)
        (0, 5),  # y0+5: plump lower base + 3/4 fleshy bevel
        (1, 4),  # y0+6: rounded bottom outline
    ]

    mask = set()
    for dy, (c0, c1) in enumerate(rows):
        shift = 0
        if dy <= 1 and tilt == -1:
            shift = 0
        elif dy <= 1 and tilt == 1:
            shift = 0
        for dx in range(c0 + shift, c1 + 1 + shift):
            mask.add((x0 + dx, y0 + dy))

    border, interior = split_border_interior(mask)
    for px, py in border:
        put(img, px, py, yel[0])

    for px, py in interior:
        dx = px - x0
        dy = py - y0
        if dy <= 2:
            shade = 5 if dx <= 2 else (4 if dx == 3 else 3)
        elif dy <= 4:
            shade = 5 if dx <= 1 else (4 if dx <= 3 else 3)
        else:
            # 3/4 depth bevel along lower rounded edge of cut pear half
            shade = 3 if dx == 1 else (4 if dx == 2 else (3 if dx == 3 else 2))

        if right_shaded and shade >= 4 and dx >= 3:
            shade -= 1

        put(img, px, py, yel[shade])

    # Tiny dark stem tick at top of neck
    stem_x = x0 + (2 if tilt <= 0 else 3)
    put(img, stem_x, y0, wood[0])

    # Dark concave seed hollow centered in the plump cut belly (2x2 at dx=2..3, dy=3..4)
    # Concave lighting: top-left inner wall is deepest shadow, bottom-right catches warm bounce
    put(img, x0 + 2, y0 + 3, wood[0])
    put(img, x0 + 3, y0 + 3, yel[0])
    put(img, x0 + 2, y0 + 4, yel[0])
    put(img, x0 + 3, y0 + 4, yel[1])

    # Faint core thread above seed hollow
    put(img, x0 + 2, y0 + 2, yel[3])


def draw_pear_half_preserve_pan():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    org = PAL["orange"]
    fw = PAL["floorwood"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow underneath pan
    for x in range(6, 26):
        put(img, x, 14, asp[0] if 8 <= x <= 23 else asp[1])
    for x in range(8, 24):
        put(img, x, 15, asp[0] if 10 <= x <= 21 else asp[1])

    # 2. Shallow copper preserving pan body in 3/4 top-down view (x=4..27, y=0..13)
    top_rim = ellipse_mask(w, h, 15.5, 5.0, 11.6, 4.9)
    bot_wall = ellipse_mask(w, h, 15.5, 8.8, 11.2, 4.6)
    pan_mask = set(top_rim) | set(bot_wall)
    for y in range(5, 9):
        for x in range(4, 28):
            if (x, 5) in top_rim or (x, 9) in bot_wall:
                pan_mask.add((x, y))

    pan_border, pan_int = split_border_interior(pan_mask)
    for x, y in pan_border:
        put(img, x, y, org[0])

    # Shade front copper wall and rolled rim
    for x, y in pan_int:
        # Front vertical copper wall shading (curved metallic specular reflection)
        if x <= 7:
            c = org[2]
        elif x <= 9:
            c = org[4]
        elif x <= 11:
            c = org[5] if y <= 11 else org[4]
        elif x <= 14:
            c = org[4] if y <= 10 else org[3]
        elif x <= 18:
            c = org[3]
        elif x <= 22:
            c = org[2]
        elif x == 24 and y <= 11:
            c = org[2]
        else:
            c = org[1]
        put(img, x, y, c)

    # Interior simmering dark preserve syrup basin (x=6..25, y=2..8)
    basin = ellipse_mask(w, h, 15.5, 5.3, 10.3, 3.6)
    for x, y in basin:
        if (x, y) in pan_int:
            if y == 2:
                put(img, x, y, fw[0])
            elif (x + y) % 5 == 0 and 8 <= x <= 22:
                put(img, x, y, fw[2])
            else:
                put(img, x, y, fw[1])

    # Gleaming back & front rolled copper rim highlights
    for x, y in pan_int:
        if (x, y) not in basin:
            if y <= 3:
                # Back copper rim
                put(img, x, y, org[5] if x < 15 else (org[4] if x < 21 else org[3]))
            elif y <= 8:
                # Side rims
                put(img, x, y, org[5] if x < 16 else org[3])
            elif (x, y - 1) in basin:
                # Front rolled copper rim directly bordering the basin
                if 8 <= x <= 15:
                    put(img, x, y, org[5])
                elif x <= 21:
                    put(img, x, y, org[4])
                else:
                    put(img, x, y, org[3])

    # Subtle glossy syrup glints between pears
    put(img, 12, 4, org[3])
    put(img, 19, 7, org[3])

    # 3. Two wide open loop handles completely clear of the rim (2x3 transparent cutouts)
    # Left wide loop handle (x=0..4, y=3..9; open transparent hole at x=2..3, y=5..7)
    for x in range(1, 4):
        put(img, x, 3, org[0])
        put(img, x, 9, org[0])
    put(img, 0, 4, org[0])
    for x in range(1, 4):
        put(img, x, 4, org[5])
    put(img, 4, 4, org[4])

    for y in range(5, 8):
        put(img, 0, y, org[0])
        put(img, 1, y, org[4] if y < 7 else org[3])
        put(img, 2, y, None)
        put(img, 3, y, None)
        put(img, 4, y, org[0])

    put(img, 0, 8, org[0])
    for x in range(1, 4):
        put(img, x, 8, org[3])
    put(img, 4, 8, org[2])

    # Right wide loop handle (x=27..31, y=3..9; open transparent hole at x=28..29, y=5..7)
    for x in range(28, 31):
        put(img, x, 3, org[0])
        put(img, x, 9, org[0])
    put(img, 27, 4, org[3])
    for x in range(28, 31):
        put(img, x, 4, org[4])
    put(img, 31, 4, org[0])

    for y in range(5, 8):
        put(img, 27, y, org[0])
        put(img, 28, y, None)
        put(img, 29, y, None)
        put(img, 30, y, org[3] if y < 7 else org[2])
        put(img, 31, y, org[0])

    put(img, 27, 8, org[1])
    for x in range(28, 31):
        put(img, x, 8, org[2])
    put(img, 31, 8, org[0])

    # 4. Three golden pear halves lying cut-side up with dark seed hollows
    draw_pear_half(img, 6, 2, tilt=-1, right_shaded=False)
    draw_pear_half(img, 13, 2, tilt=0, right_shaded=False)
    draw_pear_half(img, 20, 2, tilt=1, right_shaded=True)

    return img


def draw_baguette(img, p0, p1, p2, global_bias=0.0):
    w, h = img.size
    org = PAL["orange"]
    cream = PAL["cream"]

    def r_fn(t):
        if t < 0.18:
            return 1.35 + (t / 0.18) * 1.0
        if t < 0.65:
            return 2.35 - ((t - 0.18) / 0.47) * 0.3
        return 2.05 - ((t - 0.65) / 0.35) * 0.1

    mask, samples = bezier_tube_mask(w, h, p0, p1, p2, r_fn, steps=80)
    border, interior = split_border_interior(mask)

    for x, y in border:
        put(img, x, y, org[0])

    for x, y in interior:
        best_d2 = 1e9
        best_pt = (x, y)
        best_t = 0.5
        for bx, by, _, t in samples:
            d2 = (x - bx) ** 2 + (y - by) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best_pt = (bx, by)
                best_t = t

        # Cylindrical cross-lighting from top-left
        nx = (x - best_pt[0]) / 2.2
        val = 3.55 - 1.35 * nx - 0.45 * best_t + global_bias
        if best_t < 0.22:
            val += 0.35
        shade = max(1, min(5, int(round(val))))
        put(img, x, y, org[shade])

    # Two pale baked diagonal score slashes ("grignes") on the upper splayed tip
    for t_slash in (0.19, 0.36):
        sx, sy = quad_bezier(p0, p1, p2, t_slash)
        ix, iy = int(round(sx)), int(round(sy))
        slash_pixels = [(ix - 1, iy - 1), (ix, iy), (ix + 1, iy + 1)]
        for idx_s, (px, py) in enumerate(slash_pixels):
            if (px, py) in interior:
                put(img, px, py, cream[6] if idx_s == 0 else cream[5])
        # Caramelized toasted ear directly beneath the score cut
        for ex, ey in ((ix - 1, iy), (ix, iy + 1)):
            if (ex, ey) in interior:
                put(img, ex, ey, org[2])

    return interior


def draw_market_bread_sheaf():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    blue = PAL["blue"]
    org = PAL["orange"]
    asp = PAL["asphalt"]

    # 1. Grounded contact shadow beneath the round wooden board
    for x in range(6, 26):
        put(img, x, 29, asp[0] if 8 <= x <= 23 else asp[1])
    for x in range(8, 24):
        put(img, x, 30, asp[0] if 11 <= x <= 20 else asp[1])

    # 2. Round wooden board in 3/4 top-down perspective (top plane + front rim thickness)
    board_top = ellipse_mask(w, h, 15.5, 24.0, 11.6, 3.9)
    board_full = set(board_top)
    for x, y in list(board_top):
        board_full.add((x, y + 1))
        board_full.add((x, y + 2))

    b_border, b_int = split_border_interior(board_full)
    for x, y in b_border:
        put(img, x, y, wood[0])

    top_border, top_int = split_border_interior(board_top)
    for x, y in b_int:
        if (x, y) in top_int or ((x, y) in top_border and y <= 24):
            # Flat wooden top surface of round board
            if x < 12 and y < 24:
                c = wood[6]
            elif x < 19:
                c = wood[5]
            else:
                c = wood[4]
            # Subtle horizontal wood grain streaks
            if y in (22, 25) and (x + y) % 6 in (0, 1):
                c = wood[4] if c == wood[5] else wood[5]
            put(img, x, y, c)
        else:
            # 2px front thickness of the round wooden board
            if (x, y - 1) in top_int:
                put(img, x, y, wood[4] if x < 14 else (wood[3] if x < 21 else wood[2]))
            else:
                put(img, x, y, wood[3] if x < 13 else (wood[2] if x < 20 else wood[1]))

    # Grounding cast shadow on top of the wooden board around planted bread heels
    heel_shadow = ellipse_mask(w, h, 16.0, 24.4, 8.2, 2.3)
    for x, y in heel_shadow:
        if (x, y) in top_int:
            put(img, x, y, wood[2] if x >= 15 else wood[3])

    # 3. Five short golden baguettes standing upright in a splayed sheaf
    # Back-outer pair -> mid-flanking pair -> front-center hero loaf
    loaf_specs = [
        ((5.5, 5.2), (9.5, 15.5), (8.8, 23.2), 0.25),   # 1: Far-left splayed
        ((25.5, 5.2), (21.5, 15.5), (22.2, 23.2), -0.45),  # 5: Far-right splayed
        ((10.5, 2.8), (12.6, 15.5), (12.0, 24.4), 0.15),   # 2: Mid-left splayed
        ((20.5, 2.8), (18.4, 15.5), (19.0, 24.4), -0.25),  # 4: Mid-right splayed
        ((15.5, 1.8), (15.5, 15.5), (15.5, 25.0), 0.05),   # 3: Tall front-center
    ]

    all_bread_interiors = set()
    for p0, p1, p2, bias in loaf_specs:
        interior = draw_baguette(img, p0, p1, p2, global_bias=bias)
        all_bread_interiors |= interior

    # 4. Broad blue cloth band wrapping tightly around the sheaf waist (3/4 curved arc)
    band_mask = set()
    band_bounds = {}
    for x in range(7, 25):
        norm = (x - 15.5) / 8.5
        curve = int(round(2.0 * max(0.0, 1.0 - norm * norm)))
        y_top = 13 + curve
        y_bot = 18 + curve
        band_bounds[x] = (y_top, y_bot)
        for y in range(y_top, y_bot + 1):
            band_mask.add((x, y))

    band_border, band_int = split_border_interior(band_mask)
    for x, y in band_border:
        put(img, x, y, blue[0])

    for x, y in band_int:
        y_top, y_bot = band_bounds[x]
        rel_y = y - y_top  # 1..4 inside the 6px broad cloth band

        # Base cylindrical lighting left-to-right across the bundle
        if x <= 10:
            shade = 4
        elif x <= 16:
            shade = 3
        elif x <= 20:
            shade = 2
        else:
            shade = 1

        # Horizontal woven cloth fold highlights and center pleat crease
        if rel_y == 1:
            shade = min(5, shade + 1)
        elif rel_y == 3 and 10 <= x <= 21:
            shade = max(1, shade - 1)
        elif rel_y == 4 and x <= 16:
            shade = min(4, shade + 1)

        # Diagonal tucked cloth overlap seam on front-left (x=13..14)
        if x == 13 and rel_y in (2, 3, 4):
            shade = 1
        elif x == 14 and rel_y in (1, 2, 3):
            shade = 5 if rel_y == 1 else 4

        put(img, x, y, blue[shade])

    # Subtle 1px cast shadow from the cloth band onto the baguette heels below it
    for x, (_, y_bot) in band_bounds.items():
        sy = y_bot + 1
        if (x, sy) in all_bread_interiors:
            put(img, x, sy, org[2] if x < 15 else org[1])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cauliflower-wrapping-cradle", (32, 32), draw_cauliflower_wrapping_cradle()),
        ("fa-pear-half-preserve-pan", (32, 16), draw_pear_half_preserve_pan()),
        ("fa-market-bread-sheaf", (32, 32), draw_market_bread_sheaf()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()