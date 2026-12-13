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
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, col)


def vline(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        hline(img, x0, x1, y, col)


def is_boundary(mask, x, y):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_single_paddle(img, cx, cy, angle_deg, mirror_x=False):
    cha = PAL["cha"]
    red = PAL["red"]
    cream = PAL["cream"]

    theta = math.radians(angle_deg)
    cos_t = math.cos(theta)
    sin_t = math.sin(theta)

    def half_w(u):
        if u < -19.2 or u > 12.6:
            return -1.0
        if u < -17.0:
            t = (u - (-19.2)) / 2.2
            return 1.3 + 1.85 * math.sqrt(max(0.0, t))
        if u < -5.2:
            t = (u - (-17.0)) / 11.8
            return 3.15 - 0.35 * (t * t)
        if u < -2.0:
            t = (u - (-5.2)) / 3.2
            return 2.8 * (1.0 - t) + 1.45 * t
        if u <= 10.6:
            return 1.45
        return 2.45

    coords = {}
    w, h = img.size
    for y in range(h):
        for x in range(w):
            px = (w - 1 - x) if mirror_x else x
            dx = px - cx
            dy = y - cy
            u = dx * cos_t + dy * sin_t
            v = -dx * sin_t + dy * cos_t
            hw = half_w(u)
            if hw > 0.0 and abs(v) <= hw:
                coords[(x, y)] = (u, v, hw)

    mask = set(coords.keys())
    for (x, y), (u, v, hw) in coords.items():
        # Adjust top-left lighting relative to actual screen vertical offset
        lit_v = v
        in_red_band = -14.8 <= u <= -11.6
        in_cream_pin = (-15.7 <= u < -14.8) or (-11.6 < u <= -10.7)

        if is_boundary(mask, x, y):
            if in_red_band:
                col = red[0]
            else:
                col = cha[0] if lit_v >= 0.0 else cha[1]
        else:
            if in_red_band:
                if lit_v < -0.7:
                    col = red[4]
                elif lit_v < 0.6:
                    col = red[3]
                else:
                    col = red[2]
            elif in_cream_pin:
                col = cream[5] if lit_v < 0.3 else cream[3]
            elif u > 10.6:
                # T-grip
                col = cha[6] if lit_v < -0.3 else (cha[5] if lit_v < 0.7 else cha[3])
            elif u < -4.5:
                # Broad beaver-tail paddle blade with subtle center spine ridge
                if abs(lit_v) < 0.55:
                    col = cha[7] if u < -11.0 else cha[6]
                elif lit_v < -0.55:
                    col = cha[6] if lit_v > -1.8 else cha[7]
                elif lit_v < 1.2:
                    col = cha[5]
                else:
                    col = cha[3]
            else:
                # Rounded paddle shaft
                col = cha[6] if lit_v < 0.0 else cha[4]
        put(img, x, y, col)


def draw_birch_post(img, x0, y0, y1):
    kin = PAL["kinari"]
    ced = PAL["cedar"]
    wd = PAL["wood"]

    # Post log end-grain cap (2px tall, 4px wide)
    hline(img, x0 + 1, x0 + 2, y0, wd[1])
    put(img, x0, y0 + 1, wd[1])
    put(img, x0 + 1, y0 + 1, ced[6])
    put(img, x0 + 2, y0 + 1, ced[4])
    put(img, x0 + 3, y0 + 1, wd[1])

    # White-birch bark shaft
    for y in range(y0 + 2, y1):
        put(img, x0, y, kin[0])
        put(img, x0 + 1, y, kin[5])
        put(img, x0 + 2, y, kin[3])
        put(img, x0 + 3, y, wd[1])

    # Dark horizontal birch lenticel bark marks
    if y1 - y0 >= 5:
        put(img, x0 + 1, y0 + 3, wd[1])
        put(img, x0 + 2, y0 + 3, wd[0])
    if y1 - y0 >= 7:
        put(img, x0 + 2, y1 - 2, wd[1])

    hline(img, x0, x0 + 3, y1, wd[0])


def draw_paddle_quilt_bed():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    kin = PAL["kinari"]
    wd = PAL["wood"]
    ced = PAL["cedar"]
    crm = PAL["cream"]
    wht = PAL["white"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]

    # Ground contact shadow under low birch bed
    hline(img, 7, 40, 30, kuro[0])
    hline(img, 6, 9, 30, ink[0])
    hline(img, 38, 41, 30, ink[0])
    hline(img, 10, 37, 29, ink[0])

    # Two broad-bladed lodge paddles crossing above the head of the bed
    draw_single_paddle(img, 23.5, 6.8, 15.0, mirror_x=True)
    draw_single_paddle(img, 23.5, 6.8, 15.0, mirror_x=False)

    # Small dark leather/iron wall mount block behind/at the paddle crossing
    put(img, 23, 8, wd[0])
    put(img, 24, 8, wd[0])

    # Low birch headboard rail (x=9..38, y=11..15)
    hline(img, 10, 37, 11, kin[0])
    hline(img, 10, 37, 12, kin[5])
    hline(img, 10, 37, 13, kin[3])
    hline(img, 10, 37, 14, kin[1])
    # Birch bark horizontal lenticels on headboard log
    for bx in (13, 19, 27, 33):
        put(img, bx, 12, wd[1])
        put(img, bx + 1, 13, wd[0])

    # Headboard corner birch posts
    draw_birch_post(img, 6, 10, 17)
    draw_birch_post(img, 38, 10, 17)

    # Side birch rails visible flanking mattress
    for y in range(15, 25):
        put(img, 7, y, kin[0])
        put(img, 8, y, kin[4])
        put(img, 39, y, kin[2])
        put(img, 40, y, wd[1])

    # Exposed pale mattress bottom sheet around pillow (x=9..38, y=14..18)
    fill_rect(img, 9, 14, 38, 18, wht[4])
    hline(img, 9, 38, 14, wht[2])
    vline(img, 9, 14, 18, wht[3])
    vline(img, 38, 14, 18, wht[2])

    # Plump cream pillow centered at head of bed (x=14..33, y=12..17)
    hline(img, 16, 31, 12, crm[1])
    put(img, 15, 13, crm[1])
    put(img, 32, 13, crm[0])
    hline(img, 16, 31, 13, crm[6])
    fill_rect(img, 15, 14, 32, 15, crm[5])
    vline(img, 14, 14, 16, crm[1])
    vline(img, 33, 14, 16, crm[0])
    # Soft top-left highlight & gentle pillow contour shading
    hline(img, 16, 27, 14, crm[6])
    hline(img, 28, 32, 15, crm[4])
    hline(img, 15, 32, 16, crm[3])
    hline(img, 16, 20, 16, crm[4])
    hline(img, 15, 32, 17, crm[0])
    put(img, 14, 17, wht[2])
    put(img, 33, 17, wht[2])
    # Subtle pillow dimple creases
    put(img, 16, 15, crm[4])
    put(img, 31, 14, crm[4])

    # Turned-down ochre quilt fold cuff (x=8..39, y=18..20)
    hline(img, 8, 39, 18, yel[1])
    put(img, 7, 19, yel[0])
    put(img, 40, 19, yel[0])
    hline(img, 8, 39, 19, yel[5])
    hline(img, 28, 39, 19, yel[4])
    put(img, 7, 20, yel[0])
    put(img, 40, 20, yel[0])
    hline(img, 8, 39, 20, yel[4])
    hline(img, 31, 39, 20, yel[3])
    # Fold shadow crease separating cuff from main quilt body
    hline(img, 8, 39, 21, org[1])

    # Main ochre quilt top plane + slight side drape (x=7..40, y=21..26)
    for y in range(21, 26):
        put(img, 7, y, yel[0])
        put(img, 40, y, org[0])
        if y > 21:
            for x in range(8, 40):
                base = yel[3] if x < 30 else org[3]
                put(img, x, y, base)

    # Stitched patchwork quilt squares & top-left puff highlights
    seam_xs = (13, 18, 24, 29, 34)
    for sx in seam_xs:
        vline(img, sx, 22, 25, org[2])
    hline(img, 8, 39, 23, org[2])
    for qx in (9, 14, 19, 25, 30, 35):
        put(img, qx, 22, yel[4])
        put(img, qx + 1, 22, yel[4])
        put(img, qx, 24, yel[4] if qx < 30 else yel[3])
    # Side drape shading
    vline(img, 8, 22, 25, yel[2])
    vline(img, 39, 22, 25, org[2])

    # Front tucked ochre quilt edge visible right above low birch footboard (y=25)
    hline(img, 10, 37, 25, org[2])
    hline(img, 11, 25, 25, yel[2])

    # Low birch footboard log rail (x=10..37, y=26..28)
    hline(img, 10, 37, 26, kin[0])
    hline(img, 10, 37, 27, kin[5])
    hline(img, 26, 37, 27, kin[4])
    hline(img, 10, 37, 28, kin[2])
    hline(img, 10, 37, 29, wd[0])
    for bx in (12, 18, 25, 32):
        put(img, bx, 27, wd[1])
        put(img, bx + 1, 28, wd[0])

    # Low birch footboard corner posts/legs (x=6..9 and x=38..41, y=23..29)
    draw_birch_post(img, 6, 23, 29)
    draw_birch_post(img, 38, 23, 29)

    # Connect inner post edges cleanly
    put(img, 9, 26, kin[1])
    put(img, 38, 26, kin[1])

    return img


def catmull_rom(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    return 0.5 * (
        (2.0 * p1)
        + (-p0 + p2) * t
        + (2.0 * p0 - 5.0 * p1 + 4.0 * p2 - p3) * t2
        + (-p0 + 3.0 * p1 - 3.0 * p2 + p3) * t3
    )


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def draw_trout_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wd = PAL["wood"]
    ced = PAL["cedar"]
    cha = PAL["cha"]
    aka = PAL["aka"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]

    # Contact shadow under broad rectangular plinth
    hline(img, 4, 27, 30, kuro[0])
    put(img, 3, 30, ink[0])
    put(img, 28, 30, ink[0])

    # Broad rectangular wooden base in 3/4 top-down view (x=3..28, y=22..29)
    # Top plane (y=22..24) with subtle 1px rear corner bevel
    hline(img, 4, 27, 22, wd[0])
    for y in (23, 24):
        put(img, 3, y, wd[0])
        put(img, 28, y, wd[0])
        for x in range(4, 28):
            put(img, x, y, wd[4] if x < 18 else wd[3])

    # Top-front chamfer highlight of plinth (y=25)
    put(img, 3, 25, wd[0])
    put(img, 28, 25, wd[0])
    for x in range(4, 28):
        col = ced[5] if x < 15 else (wd[6] if x < 22 else wd[5])
        put(img, x, 25, col)

    # Front vertical face of plinth (y=26..28) + bottom outline (y=29)
    for y in range(26, 29):
        put(img, 3, y, wd[0])
        put(img, 28, y, wd[0])
        for x in range(4, 28):
            if y == 28:
                col = wd[4] if x < 16 else wd[2]
            else:
                col = wd[3] if x < 17 else (wd[2] if x < 24 else wd[1])
            put(img, x, y, col)
    # Small carved lighter alder name-plaque inset on front face
    fill_rect(img, 12, 26, 19, 27, ced[4])
    hline(img, 12, 18, 26, ced[5])
    vline(img, 11, 26, 27, wd[1])
    vline(img, 20, 26, 27, wd[1])

    hline(img, 3, 28, 29, wd[0])

    # Cast shadow on plinth top plane beneath wave and tail
    hline(img, 6, 24, 23, wd[2])
    hline(img, 7, 23, 24, wd[2])

    # Rear carved wooden wave scroll (x=5..17, y=13..23)
    rear_wave_poly = [
        (5.2, 22.8),
        (4.6, 19.0),
        (5.4, 15.2),
        (7.8, 13.4),
        (10.0, 14.0),
        (9.2, 16.0),
        (11.5, 17.5),
        (16.8, 18.5),
        (17.5, 22.8),
    ]
    rear_wave_mask = set()
    for y in range(12, 24):
        for x in range(4, 19):
            if point_in_poly(x + 0.5, y + 0.5, rear_wave_poly):
                rear_wave_mask.add((x, y))

    for (x, y) in rear_wave_mask:
        if is_boundary(rear_wave_mask, x, y) and y < 23:
            put(img, x, y, ced[0])
        else:
            if y <= 15 or x <= 6:
                put(img, x, y, ced[5])
            elif (x + y) % 4 == 0:
                put(img, x, y, ced[2])
            else:
                put(img, x, y, ced[3])

    # Leaping polished alder trout spine (curved upward from wave, forked tail joined to base)
    ctrl = [
        (20.5, 18.5, 1.5),
        (18.5, 17.8, 1.75),
        (13.5, 18.0, 2.55),
        (9.4, 14.4, 3.15),
        (9.2, 9.6, 3.45),
        (12.6, 5.6, 3.05),
        (17.4, 3.8, 2.25),
        (21.4, 3.2, 1.15),
        (23.0, 3.0, 0.8),
    ]
    samples = []
    for seg in range(1, len(ctrl) - 2):
        p0, p1, p2, p3 = ctrl[seg - 1], ctrl[seg], ctrl[seg + 1], ctrl[seg + 2]
        steps = 24
        for i in range(steps + 1):
            t = i / float(steps)
            sx = catmull_rom(p0[0], p1[0], p2[0], p3[0], t)
            sy = catmull_rom(p0[1], p1[1], p2[1], p3[1], t)
            sr = catmull_rom(p0[2], p1[2], p2[2], p3[2], t)
            samples.append((sx, sy, sr))

    # Forked tail polygons: upper lobe sticks out clearly, deep V-notch, lower lobe joins rectangular base
    upper_tail_poly = [
        (17.5, 16.5),
        (22.0, 14.5),
        (26.8, 13.4),
        (26.6, 15.6),
        (21.4, 18.0),
        (18.0, 18.4),
    ]
    lower_tail_poly = [
        (17.5, 17.4),
        (21.4, 18.0),
        (24.8, 21.2),
        (25.2, 23.4),
        (18.2, 23.4),
        (17.2, 19.6),
    ]
    dorsal_fin_poly = [
        (8.0, 7.6),
        (4.3, 9.2),
        (4.8, 12.6),
        (7.8, 12.8),
    ]
    adipose_fin_poly = [
        (8.0, 14.8),
        (5.8, 15.6),
        (6.4, 17.2),
        (9.0, 16.8),
    ]

    # Build fin masks first (slightly darker recessed relief behind body contour)
    fin_mask = set()
    for y in range(6, 19):
        for x in range(3, 12):
            if point_in_poly(x + 0.5, y + 0.5, dorsal_fin_poly) or point_in_poly(x + 0.5, y + 0.5, adipose_fin_poly):
                fin_mask.add((x, y))

    for (x, y) in fin_mask:
        if is_boundary(fin_mask, x, y):
            put(img, x, y, cha[0])
        else:
            put(img, x, y, cha[5] if (x + y) % 2 == 0 else cha[3])

    # Build unified trout body + forked tail mask
    trout_info = {}
    for y in range(1, 25):
        for x in range(4, 29):
            px, py = x + 0.5, y + 0.5
            best_d = 999.0
            best_idx = 0
            for idx, (sx, sy, sr) in enumerate(samples):
                d = math.hypot(px - sx, py - sy) - sr
                if d < best_d:
                    best_d = d
                    best_idx = idx

            in_body = best_d <= 0.0
            in_utail = point_in_poly(px, py, upper_tail_poly)
            in_ltail = point_in_poly(px, py, lower_tail_poly)

            # Carve open mouth notch on snout tip
            if x >= 21 and y == 4:
                in_body = False

            if in_body or in_utail or in_ltail:
                trout_info[(x, y)] = (in_body, in_utail, in_ltail, best_idx)

    trout_mask = set(trout_info.keys())

    for (x, y), (in_body, in_utail, in_ltail, sidx) in trout_info.items():
        # Join cleanly into the base at y == 23
        if y == 23 and in_ltail:
            if x == 18 or x == 25:
                put(img, x, y, cha[0])
            else:
                put(img, x, y, cha[4] if x < 22 else cha[3])
            continue

        if is_boundary(trout_mask, x, y):
            # Soften top-left lit outline slightly where appropriate, keep dark wood ramp[0]
            put(img, x, y, cha[0])
            continue

        if in_body:
            sx, sy, sr = samples[sidx]
            # Top-left lighting vector (-0.707, -0.707)
            nx = (x + 0.5 - sx) / max(0.8, sr)
            ny = (y + 0.5 - sy) / max(0.8, sr)
            light = -(nx * 0.72 + ny * 0.69)

            if light > 0.48:
                col = cha[7]
            elif light > 0.18:
                col = cha[6]
            elif light > -0.14:
                # Warm polished reddish-alder lateral sheen
                col = aka[5] if (20 <= sidx <= 95 and abs(light) < 0.08) else cha[5]
            elif light > -0.48:
                col = cha[4]
            else:
                col = cha[2]
            put(img, x, y, col)
        else:
            # Forked tail fin rays carved in polished alder
            if in_utail:
                col = cha[6] if y <= 15 else (cha[5] if (x + y) % 2 == 0 else cha[3])
            else:
                col = cha[5] if (x - y) % 2 == 0 else cha[3]
            put(img, x, y, col)

    # Carved head, gill plate, eye, trout spots, and relief pectoral fin
    # Eye
    put(img, 17, 3, cha[7])
    put(img, 18, 4, cha[1])
    put(img, 17, 4, cha[0])
    # Gill cover curve (operculum)
    put(img, 15, 5, cha[2])
    put(img, 15, 6, cha[2])
    put(img, 14, 7, cha[2])
    put(img, 14, 5, cha[6])
    put(img, 14, 6, cha[6])
    # Pectoral fin carved in relief sweeping down-right from behind gill
    put(img, 13, 8, cha[7])
    put(img, 14, 8, cha[6])
    put(img, 15, 9, cha[5])
    put(img, 16, 9, cha[0])
    put(img, 13, 9, cha[4])
    put(img, 14, 9, cha[3])
    put(img, 14, 10, cha[0])
    put(img, 15, 10, cha[0])
    # Subtle carved alder trout spots along back/flank
    for sx, sy in ((11, 7), (9, 10), (10, 12), (9, 14), (11, 16)):
        if (sx, sy) in trout_mask and not is_boundary(trout_mask, sx, sy):
            put(img, sx, sy, cha[2])

    # Front carved wooden wave crest sweeping up in front of lower trout belly (x=6..19, y=17..23)
    front_wave_poly = [
        (6.0, 23.2),
        (6.8, 19.6),
        (10.5, 17.5),
        (14.5, 16.8),
        (16.2, 17.8),
        (14.8, 19.2),
        (18.2, 20.6),
        (18.8, 23.2),
    ]
    fwave_mask = set()
    for y in range(16, 24):
        for x in range(6, 20):
            if point_in_poly(x + 0.5, y + 0.5, front_wave_poly):
                fwave_mask.add((x, y))

    for (x, y) in fwave_mask:
        if y == 23:
            put(img, x, y, ced[1] if (x == 6 or x == 18) else ced[3])
        elif is_boundary(fwave_mask, x, y):
            put(img, x, y, ced[0])
        else:
            # Polished chisel-carved wave ribs
            rib = (x + y * 2) % 5
            if y <= 18:
                col = ced[6]
            elif rib == 0:
                col = ced[5]
            elif rib == 3:
                col = ced[2]
            else:
                col = ced[4]
            put(img, x, y, col)

    # Extra crisp scroll highlight on left wave curl and front wave crest
    put(img, 7, 14, ced[6])
    put(img, 8, 14, ced[6])
    put(img, 6, 15, ced[6])
    put(img, 11, 18, ced[6])
    put(img, 12, 18, ced[6])
    put(img, 13, 17, ced[6])

    return img


def draw_swept_runner_curve(img, pts, thickness, wood_cols, iron_col):
    mask = set()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            for i in range(len(pts) - 1):
                ax, ay = pts[i]
                bx, by = pts[i + 1]
                vx, vy = bx - ax, by - ay
                denom = vx * vx + vy * vy
                t = 0.0 if denom == 0 else max(0.0, min(1.0, ((px - ax) * vx + (py - ay) * vy) / denom))
                cx, cy = ax + t * vx, ay + t * vy
                if math.hypot(px - cx, py - cy) <= thickness:
                    mask.add((x, y))
                    break

    for (x, y) in mask:
        if (x, y + 1) not in mask:
            put(img, x, y, iron_col)
        elif is_boundary(mask, x, y):
            put(img, x, y, wood_cols[0])
        else:
            put(img, x, y, wood_cols[2] if (x, y - 1) not in mask else wood_cols[1])


def draw_lidded_berry_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    ced = PAL["cedar"]
    wd = PAL["wood"]
    dwd = PAL["darkwood"]
    stl = PAL["steel"]
    nav = PAL["navy"]
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    roof = PAL["rooftile"]
    blu = PAL["blue"]
    kaw = PAL["kawara"]
    fol = PAL["foliage"]
    brk = PAL["brick"]

    # Ground contact shadow strictly beneath runner skids
    hline(img, 6, 42, 30, kuro[0])
    put(img, 5, 30, ink[0])
    put(img, 43, 30, ink[0])

    # Far (rear) swept runner tips visible behind box corners for 3/4 depth
    far_left_pts = [(8.5, 19.0), (5.5, 17.5), (4.2, 14.5), (5.2, 12.2)]
    draw_swept_runner_curve(img, far_left_pts, 1.15, [dwd[0], dwd[3], dwd[4]], stl[1])
    far_right_pts = [(39.5, 20.0), (42.5, 18.5), (43.8, 16.0)]
    draw_swept_runner_curve(img, far_right_pts, 1.1, [dwd[0], dwd[2], dwd[3]], stl[1])

    # Near (front) swept runners: curved front bow on left, horizontal skid, kicked-up tail on right
    # Horizontal runner skid (x=7..41, y=28..29)
    hline(img, 7, 41, 28, wd[4])
    hline(img, 26, 41, 28, wd[3])
    hline(img, 7, 41, 29, stl[1])
    hline(img, 9, 25, 29, stl[2])
    put(img, 6, 29, stl[0])
    put(img, 42, 29, stl[0])

    # Left swept runner bow curving up into a scroll + horizontal brace into box corner
    left_bow_pts = [(8.0, 28.5), (4.8, 27.2), (2.6, 24.0), (2.2, 19.8), (3.6, 16.8), (5.2, 17.2)]
    draw_swept_runner_curve(img, left_bow_pts, 1.25, [wd[0], wd[4], wd[6]], stl[0])
    # Runner brace strut connecting curved bow to front-left of box
    hline(img, 3, 8, 21, wd[5])
    hline(img, 3, 8, 22, wd[1])

    # Right swept runner tail curving up cleanly at rear of sled
    right_tail_pts = [(40.0, 28.5), (43.2, 27.0), (45.2, 23.5), (44.5, 21.2)]
    draw_swept_runner_curve(img, right_tail_pts, 1.2, [wd[0], wd[3], wd[5]], stl[0])
    hline(img, 40, 44, 23, wd[3])
    hline(img, 40, 44, 24, wd[0])

    # Three sturdy wooden runner knees/stanchions under box (leaving clear open gaps between them!)
    for sx in (10, 23, 36):
        for y in (26, 27):
            put(img, sx, y, wd[0])
            put(img, sx + 1, y, wd[4] if sx < 30 else wd[3])
            put(img, sx + 2, y, wd[0])

    # Low cedar box body (x=8..40, y=7..25)
    # Sliding cedar lid pushed halfway back (northward: x=10..38, y=2..10, overhanging rear wall y=7!)
    hline(img, 10, 38, 2, ced[0])
    for y in range(3, 10):
        put(img, 10, y, ced[0])
        put(img, 38, y, ced[0])
        for x in range(11, 38):
            if y == 3:
                col = ced[6] if x < 28 else ced[5]
            elif y in (5, 7):
                # Plank seam lines across lid
                col = ced[3] if x < 30 else ced[2]
            else:
                col = ced[5] if x < 26 else ced[4]
            put(img, x, y, col)

    # Subtle cedar wood grain & cross-cleats on sliding lid
    for cx in (14, 34):
        vline(img, cx, 3, 9, ced[3])
        vline(img, cx + 1, 3, 9, ced[6] if cx < 20 else ced[5])
    # Raised finger-pull handle cleat on front edge of lid (x=21..27, y=8..9)
    hline(img, 21, 27, 8, ced[6])
    hline(img, 21, 27, 9, ced[2])
    put(img, 20, 8, ced[1])
    put(img, 28, 8, ced[1])
    # Front lip thickness of sliding lid (y=10)
    hline(img, 10, 38, 10, ced[1])
    hline(img, 11, 30, 10, ced[2])

    # Box left and right side rim rails with visible inner sliding grooves (x=8..10 and x=38..40, y=7..17)
    hline(img, 8, 10, 7, ced[0])
    hline(img, 38, 40, 7, ced[0])
    for y in range(8, 18):
        # Left rail
        put(img, 8, y, ced[0])
        put(img, 9, y, ced[6] if y < 14 else ced[5])
        put(img, 10, y, ced[0] if y >= 10 else ced[2])
        # Right rail
        put(img, 38, y, ced[1] if y >= 10 else ced[2])
        put(img, 39, y, ced[4] if y < 14 else ced[3])
        put(img, 40, y, ced[0])

    # Broad exposed patch of dark berries filling open front half of box (x=11..37, y=11..17)
    fill_rect(img, 11, 11, 37, 17, nav[0])
    hline(img, 11, 37, 11, ink[0])

    # Rich cluster of individual plump dark berries (huckleberries / blackberries)
    rng = random.Random(2026)
    berry_centers = []
    for row_idx, by in enumerate((12, 14, 16)):
        offset = 0 if row_idx % 2 == 0 else 1
        for bx in range(12 + offset, 37, 3):
            jx = bx + rng.choice((-1, 0, 0))
            jy = by + (0 if row_idx == 0 else rng.choice((0, 0, 1)))
            berry_centers.append((max(12, min(36, jx)), max(12, min(16, jy))))

    for i, (bx, by) in enumerate(berry_centers):
        use_purple = (i % 3 == 1)
        mid = roof[1] if use_purple else nav[2]
        dark = ink[1] if use_purple else nav[1]
        hi = kaw[4] if use_purple else nav[3]
        # 2x2 / 3x3 plump round berry body with dark separation outline
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if abs(dx) + abs(dy) <= 1:
                    put(img, bx + dx, by + dy, dark)
        put(img, bx, by, mid)
        put(img, bx - 1, by, mid)
        put(img, bx, by - 1, hi)
        if i % 2 == 0 and by >= 13:
            put(img, bx - 1, by - 1, blu[4] if not use_purple else kaw[5])
        put(img, bx + 1, by + 1, nav[0])

    # Small tucked green berry leaves at corners for unmistakable berry harvest look
    put(img, 12, 15, fol[2])
    put(img, 13, 15, fol[4])
    put(img, 12, 16, fol[3])
    put(img, 35, 12, fol[3])
    put(img, 36, 12, fol[2])
    put(img, 36, 13, fol[4])

    # Front top rim of cedar box (x=8..40, y=17..18)
    hline(img, 9, 39, 17, ced[5])
    hline(img, 10, 26, 17, ced[6])
    put(img, 8, 17, ced[0])
    put(img, 40, 17, ced[0])
    # A couple of berries mounding slightly onto the inner rim edge at y=17
    for mx in (16, 22, 30):
        put(img, mx, 17, nav[1])
        put(img, mx - 1, 16, blu[4])

    hline(img, 9, 39, 18, ced[2])
    put(img, 8, 18, ced[0])
    put(img, 40, 18, ced[0])

    # Slatted front face of low cedar box (x=8..40, y=19..25)
    # Upper horizontal cedar slat (y=19..20)
    hline(img, 10, 38, 19, ced[5])
    hline(img, 26, 38, 19, ced[4])
    hline(img, 10, 38, 20, ced[3])
    hline(img, 28, 38, 20, brk[4])

    # Open slat gap at y=21 showing dark berries & deep interior shadow peeking through!
    hline(img, 10, 38, 21, ced[0])
    for gx in range(12, 37, 2):
        put(img, gx, 21, nav[0] if gx % 4 == 0 else nav[1])

    # Lower horizontal cedar slat (y=22..23)
    hline(img, 10, 38, 22, ced[4])
    hline(img, 27, 38, 22, ced[3])
    hline(img, 10, 38, 23, ced[2])

    # Bottom recessed slot & bottom sill (y=24..25)
    hline(img, 10, 38, 24, ced[1])
    hline(img, 11, 37, 24, ced[0])
    hline(img, 8, 40, 25, ced[0])

    # Vertical cedar corner posts and center batten across the slatted front
    for y in range(18, 25):
        # Left post (x=8..10)
        put(img, 8, y, ced[0])
        put(img, 9, y, ced[5] if y < 22 else ced[4])
        put(img, 10, y, ced[2])
        # Center batten (x=23..25)
        put(img, 23, y, ced[1])
        put(img, 24, y, ced[4] if y < 22 else ced[3])
        put(img, 25, y, ced[2])
        # Right post (x=38..40)
        put(img, 38, y, ced[2])
        put(img, 39, y, ced[3] if y < 22 else ced[2])
        put(img, 40, y, ced[0])

    # Tiny iron brad nails on slats/posts
    for nx in (9, 24, 39):
        put(img, nx, 19, stl[3])
        put(img, nx, 23, stl[2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(2026)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-paddle-quilt-bed", (48, 32), draw_paddle_quilt_bed()),
        ("fa-lodge-trout-statue", (32, 32), draw_trout_statue()),
        ("fa-lodge-lidded-berry-sled", (48, 32), draw_lidded_berry_sled()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()