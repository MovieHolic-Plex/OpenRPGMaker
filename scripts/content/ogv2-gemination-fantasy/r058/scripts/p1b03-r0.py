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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


def put(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(draw, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    draw.line([(x0, y), (x1, y)], fill=color)


def vline(draw, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    draw.line([(x, y0), (x, y1)], fill=color)


def rect(draw, x0, y0, x1, y1, color):
    draw.rectangle([x0, y0, x1, y1], fill=color)


def make_mask(w, h, pred):
    return [[bool(pred(x, y)) for x in range(w)] for y in range(h)]


def apply_masked_layer(img, mask, shade_fn, outline_color, skip_outline_fn=None):
    w, h = img.width, img.height
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                outside = (nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx])
                if outside:
                    if skip_outline_fn is not None and skip_outline_fn(x, y, nx, ny):
                        continue
                    is_edge = True
                    break
            if is_edge:
                img.putpixel((x, y), outline_color)
            else:
                img.putpixel((x, y), shade_fn(x, y))


def draw_contact_shadow(img, cx, cy, rx, ry):
    asphalt = PAL["asphalt"]
    for y in range(img.height):
        for x in range(img.width):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.52:
                put(img, x, y, asphalt[0])
            elif d <= 1.0:
                put(img, x, y, asphalt[1])


def catmull_rom_spline(pts, samples_per_seg=50):
    ext = [pts[0]] + list(pts) + [pts[-1]]
    out = []
    n_segs = len(pts) - 1
    for i in range(n_segs):
        p0, p1, p2, p3 = ext[i], ext[i + 1], ext[i + 2], ext[i + 3]
        steps = samples_per_seg if i < n_segs - 1 else samples_per_seg + 1
        for s in range(steps):
            u = s / float(samples_per_seg)
            u2 = u * u
            u3 = u2 * u
            vals = []
            for k in range(3):
                v = 0.5 * (
                    (2.0 * p1[k])
                    + (-p0[k] + p2[k]) * u
                    + (2.0 * p0[k] - 5.0 * p1[k] + 4.0 * p2[k] - p3[k]) * u2
                    + (-p0[k] + 3.0 * p1[k] - 3.0 * p2[k] + p3[k]) * u3
                )
                vals.append(v)
            t_global = (i + u) / float(n_segs)
            out.append((vals[0], vals[1], vals[2], t_global))
    return out


def draw_anvil_hat_block_rack():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = PAL["steel"]
    kuro = PAL["kuro"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cha = PAL["cha"]
    ibushi = PAL["ibushi"]
    navy = PAL["navy"]
    yellow = PAL["yellow"]

    # 1. Soft stepped opaque contact shadow
    draw_contact_shadow(img, 15.5, 44.3, 11.6, 2.3)

    # 2. Squat dwarven anvil foot (y=33..45)
    def anvil_pred(x, y):
        if y == 33:
            return 9 <= x <= 22
        if y == 34:
            return 6 <= x <= 26
        if y == 35:
            return 4 <= x <= 27
        if y == 36:
            return 3 <= x <= 27
        if y == 37:
            return 6 <= x <= 26
        if 38 <= y <= 40:
            return 10 <= x <= 21
        if y == 41:
            return 8 <= x <= 23
        if y in (42, 43):
            return 6 <= x <= 25
        if y in (44, 45):
            return (6 <= x <= 12) or (19 <= x <= 25)
        return False

    anvil_mask = make_mask(w, h, anvil_pred)

    def anvil_shade(x, y):
        # 3/4 Top plane of anvil table, left horn, and right hardy step
        if y == 34:
            if x < 10:
                return steel[4]
            if x <= 16:
                return steel[5]
            if x <= 22:
                return steel[4]
            return steel[3]
        if y == 35:
            if x <= 8:
                return steel[5] if x <= 6 else steel[4]
            if x <= 15:
                return steel[5]
            if x <= 22:
                return steel[4]
            if x == 25:
                return steel[0]  # hardy hole
            return steel[3]
        if y == 36:
            # Bright front bevel edge of top working plane
            if x <= 8:
                return steel[4] if x <= 5 else steel[3]
            if x <= 14:
                return steel[6]
            if x <= 19:
                return steel[5]
            if x <= 22:
                return steel[4]
            return steel[2]
        if y == 37:
            return steel[2] if x <= 15 else steel[1]
        if y == 38:
            return steel[1]
        if y in (39, 40):
            if x <= 13:
                return steel[3]
            if x <= 17:
                return steel[2]
            return steel[1]
        if y == 41:
            if x <= 12:
                return steel[4]
            if x <= 18:
                return steel[3]
            return steel[2]
        if y == 42:
            if x <= 10:
                return steel[5]
            if x <= 15:
                return steel[3]
            if x <= 20:
                return steel[2]
            return steel[3]
        # Front face of splayed feet
        if x <= 9:
            return steel[3]
        if x <= 12:
            return steel[2]
        if x <= 21:
            return steel[2]
        return steel[1]

    apply_masked_layer(img, anvil_mask, anvil_shade, steel[0])
    # Forged rivets & bevel details on anvil waist/feet
    put(img, 12, 39, steel[5])
    put(img, 19, 39, steel[4])
    put(img, 8, 43, steel[4])
    put(img, 23, 43, steel[3])

    # 3. Central iron post and two staggered arms + wooden hat blocks
    # Base socket collar on anvil top face
    rect(draw, 12, 33, 17, 35, kuro[0])
    put(img, 13, 34, kuro[5])
    put(img, 14, 34, yellow[4])
    put(img, 15, 34, kuro[3])
    put(img, 16, 34, kuro[2])

    # Main vertical iron post (x=13..16, y=17..33)
    rect(draw, 13, 17, 16, 33, kuro[0])
    vline(draw, 14, 18, 32, kuro[4])
    vline(draw, 15, 18, 32, kuro[2])

    # Mid forged collar ring on post
    rect(draw, 12, 26, 17, 28, kuro[0])
    put(img, 13, 27, kuro[5])
    put(img, 14, 27, kuro[4])
    put(img, 15, 27, kuro[3])
    put(img, 16, 27, kuro[1])

    # Upper-left staggered iron arm curving to x=10..12, y=17..22
    arm_l_pts = [
        (13, 20), (12, 20), (11, 19), (10, 18),
        (13, 21), (12, 21), (11, 20), (10, 19), (11, 18), (12, 19),
        (13, 22), (12, 22), (11, 21),
    ]
    for ax, ay in arm_l_pts:
        for nx, ny in ((ax - 1, ay), (ax + 1, ay), (ax, ay - 1), (ax, ay + 1)):
            if (nx, ny) not in arm_l_pts and nx < 13:
                put(img, nx, ny, kuro[0])
    for ax, ay in arm_l_pts:
        put(img, ax, ay, kuro[4] if ay <= 20 else kuro[2])

    # Turned oak hat-block neck under upper copper-brown hat
    rect(draw, 9, 16, 13, 18, wood[0])
    put(img, 10, 17, wood[5])
    put(img, 11, 17, wood[4])
    put(img, 12, 17, wood[2])

    # Lower-right staggered iron arm curving to x=16..22, y=28..32
    arm_r_mask = make_mask(
        w,
        h,
        lambda x, y: (
            (16 <= x <= 20 and 30 <= y <= 32)
            or (19 <= x <= 21 and 28 <= y <= 31)
            or (x == 22 and 30 <= y <= 31)
        ),
    )
    apply_masked_layer(
        img,
        arm_r_mask,
        lambda x, y: kuro[4] if y <= 30 and x <= 20 else kuro[2],
        kuro[0],
        skip_outline_fn=lambda x, y, nx, ny: nx <= 15,
    )
    # Turned oak hat-block base peeking under lower gray hat
    rect(draw, 18, 27, 22, 29, wood[0])
    put(img, 19, 28, wood[5])
    put(img, 20, 28, wood[4])
    put(img, 21, 28, wood[2])

    # 4. Lower flat-brimmed gray felt hat (staggered right & lower: cx=19.5, y=18..28)
    def gray_brim_pred(x, y):
        d_top = ((x - 19.5) / 10.6) ** 2 + ((y - 24.1) / 3.5) ** 2
        d_bot = ((x - 19.5) / 10.6) ** 2 + ((y - 24.9) / 3.5) ** 2
        return d_top <= 1.0 or (y >= 24 and d_bot <= 1.0)

    gray_brim_mask = make_mask(w, h, gray_brim_pred)

    def gray_brim_shade(x, y):
        # Front 1px stiff brim lip
        if not (((x - 19.5) / 10.6) ** 2 + ((y - 24.1) / 3.5) ** 2 <= 0.82) and y >= 26:
            return ibushi[2] if x <= 19 else ibushi[1]
        # Cast shadow from crown onto right side of flat brim
        if x >= 24 and 22 <= y <= 25:
            return ibushi[2]
        if x <= 14 and y <= 24:
            return ibushi[6] if ((x - 19.5) / 10.6) ** 2 + ((y - 24.1) / 3.5) ** 2 > 0.58 else ibushi[5]
        if x <= 19:
            return ibushi[5] if y <= 24 else ibushi[4]
        if x <= 24:
            return ibushi[4]
        return ibushi[3]

    apply_masked_layer(img, gray_brim_mask, gray_brim_shade, ibushi[0])

    # Low flat-topped crown of gray hat (x=14..25, y=18..25)
    def gray_crown_pred(x, y):
        d_top = ((x - 19.5) / 5.6) ** 2 + ((y - 19.8) / 2.0) ** 2
        if d_top <= 1.0:
            return True
        if 20 <= y <= 24 and 14 <= x <= 25:
            if y <= 23:
                return True
            d_base = ((x - 19.5) / 5.6) ** 2 + ((y - 23.4) / 1.8) ** 2
            return d_base <= 1.0
        return False

    gray_crown_mask = make_mask(w, h, gray_crown_pred)

    def gray_crown_shade(x, y):
        d_top = ((x - 19.5) / 4.7) ** 2 + ((y - 19.8) / 1.45) ** 2
        if y <= 20 or (y == 21 and d_top <= 1.0):
            # Flat 3/4 top plane of crown
            if 0.35 <= d_top <= 0.78 and y == 19:
                return ibushi[4]
            return ibushi[6] if x <= 18 else ibushi[5]
        # Dark ribbon band around crown base
        if y >= 23:
            if x in (17, 18):
                return steel[5] if x == 17 else steel[3]
            if x <= 17:
                return navy[3]
            if x <= 21:
                return navy[2]
            return navy[1]
        # Cylindrical felt sides
        if x <= 16:
            return ibushi[5]
        if x <= 20:
            return ibushi[4]
        if x <= 23:
            return ibushi[3]
        return ibushi[2]

    apply_masked_layer(
        img,
        gray_crown_mask,
        gray_crown_shade,
        ibushi[0],
        skip_outline_fn=lambda x, y, nx, ny: ny > y and y >= 24,
    )
    # Crisp dark ribbon crease where gray crown meets flat brim
    for x in range(15, 25):
        y_crease = 25 if 16 <= x <= 23 else 24
        put(img, x, y_crease, navy[0])

    # 5. Upper tall copper-brown broad felt hat (cx=11.5, x=1..22, y=1..17)
    def brown_brim_pred(x, y):
        # Slight upward dwarven curl at outer left/right brim wings
        curl = 0.65 * (((x - 11.5) / 10.5) ** 2)
        cy = 13.3 - curl
        d_top = ((x - 11.5) / 10.6) ** 2 + ((y - cy) / 3.9) ** 2
        d_bot = ((x - 11.5) / 10.6) ** 2 + ((y - (cy + 0.7)) / 3.9) ** 2
        return d_top <= 1.0 or (y >= 13 and d_bot <= 1.0)

    brown_brim_mask = make_mask(w, h, brown_brim_pred)

    def brown_brim_shade(x, y):
        curl = 0.65 * (((x - 11.5) / 10.5) ** 2)
        cy = 13.3 - curl
        d = ((x - 11.5) / 10.6) ** 2 + ((y - cy) / 3.9) ** 2
        if y >= 15 and d > 0.74:
            return cha[2] if x <= 11 else cha[1]
        if x >= 16 and 11 <= y <= 14:
            return cha[2]
        if x <= 7 and y <= 13:
            return cha[6] if d > 0.55 else cha[5]
        if x <= 12:
            return cha[5] if y <= 14 else cha[4]
        if x <= 16:
            return cha[4]
        return cha[3]

    apply_masked_layer(img, brown_brim_mask, brown_brim_shade, cha[0])

    # Tall tapered copper-brown crown (y=1..13, x=6..17)
    def brown_crown_pred(x, y):
        d_top = ((x - 11.5) / 4.7) ** 2 + ((y - 3.1) / 2.0) ** 2
        if d_top <= 1.0:
            return True
        if 3 <= y <= 13:
            t = max(0.0, min(1.0, (y - 3.0) / 9.5))
            rx = 4.7 + 1.0 * t
            if y <= 11:
                return abs(x - 11.5) <= rx
            d_base = ((x - 11.5) / rx) ** 2 + ((y - 11.8) / 1.9) ** 2
            return d_base <= 1.0
        return False

    brown_crown_mask = make_mask(w, h, brown_crown_pred)

    def brown_crown_shade(x, y):
        d_top = ((x - 11.5) / 3.8) ** 2 + ((y - 3.1) / 1.35) ** 2
        if y <= 3 or (y == 4 and d_top <= 1.0):
            # 3/4 Top plane of tall hat crown with subtle blocked crease
            if d_top <= 0.36 and y == 3:
                return cha[4]
            if x <= 11:
                return cha[6]
            return cha[5]
        # Leather hatband near base of tall crown
        if y >= 11:
            if x <= 10:
                return darkwood[3]
            if x <= 13:
                return darkwood[2]
            return darkwood[1]
        # Tall cylindrical felt body shaded from top-left
        if x == 8:
            return cha[6]
        if x <= 10:
            return cha[5]
        if x <= 13:
            return cha[4]
        if x <= 15:
            return cha[3]
        return cha[2]

    apply_masked_layer(
        img,
        brown_crown_mask,
        brown_crown_shade,
        cha[0],
        skip_outline_fn=lambda x, y, nx, ny: ny > y and y >= 12,
    )
    # Dark leather crease & gleaming brass buckle on tall copper-brown hat
    for x in range(7, 17):
        y_c = 13 if 8 <= x <= 15 else 12
        put(img, x, y_c, darkwood[0])
    # Brass buckle (x=9..11, y=11..13)
    put(img, 9, 11, yellow[5])
    put(img, 10, 11, yellow[4])
    put(img, 11, 11, yellow[3])
    put(img, 9, 12, yellow[4])
    put(img, 10, 12, darkwood[2])
    put(img, 11, 12, yellow[3])
    put(img, 9, 13, yellow[3])
    put(img, 10, 13, yellow[3])
    put(img, 11, 13, yellow[2])

    return img


def draw_cask_end_washstand():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    wood = PAL["wood"]
    steel = PAL["steel"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    glass = PAL["glass"]
    cream = PAL["cream"]
    brick = PAL["brick"]

    # 1. Soft stepped opaque contact shadow
    draw_contact_shadow(img, 15.5, 44.2, 12.6, 2.3)

    # 2. Washstand stout oak legs & lower stretcher shelf
    # Lower shelf (x=7..24, y=38..42)
    rect(draw, 7, 38, 24, 42, wood[0])
    for x in range(8, 24):
        top_c = wood[4] if x <= 11 else (wood[2] if x <= 19 else wood[3])
        put(img, x, 39, top_c)
        put(img, x, 40, wood[3] if x <= 11 else wood[2])
        put(img, x, 41, wood[2] if x <= 13 else wood[1])

    # Left oak leg (x=4..8, y=24..44) with iron foot cap
    rect(draw, 4, 24, 8, 44, wood[0])
    for y in range(25, 42):
        put(img, 5, y, wood[5])
        put(img, 6, y, wood[4])
        put(img, 7, y, wood[2])
    rect(draw, 4, 42, 8, 44, steel[0])
    put(img, 5, 42, steel[5])
    put(img, 6, 42, steel[3])
    put(img, 7, 42, steel[2])
    put(img, 5, 43, steel[4])
    put(img, 6, 43, steel[3])
    put(img, 7, 43, steel[1])

    # Right oak leg (x=23..27, y=24..44) with iron foot cap
    rect(draw, 23, 24, 27, 44, wood[0])
    for y in range(25, 42):
        put(img, 24, y, wood[4])
        put(img, 25, y, wood[3])
        put(img, 26, y, wood[1])
    rect(draw, 23, 42, 27, 44, steel[0])
    put(img, 24, 42, steel[4])
    put(img, 25, 42, steel[2])
    put(img, 26, 42, steel[1])
    put(img, 24, 43, steel[3])
    put(img, 25, 43, steel[2])
    put(img, 26, 43, steel[1])

    # 3. Upright round oak cask end with 3/4 top stave depth (x=3..28, y=1..24)
    def cask_back_pred(x, y):
        d_back = ((x - 15.5) / 12.4) ** 2 + ((y - 10.8) / 9.8) ** 2
        d_front = ((x - 15.5) / 12.4) ** 2 + ((y - 14.3) / 9.8) ** 2
        if d_back <= 1.0 or d_front <= 1.0:
            return True
        if 11 <= y <= 14 and abs(x - 15.5) <= 12.4:
            return True
        return False

    cask_mask = make_mask(w, h, cask_back_pred)

    def cask_shade(x, y):
        d_front = math.sqrt(((x - 15.5) / 12.4) ** 2 + ((y - 14.3) / 9.8) ** 2)
        # 3/4 Top stave depth behind the front circular rim
        if d_front > 0.96 and y < 14:
            d_back = math.sqrt(((x - 15.5) / 12.4) ** 2 + ((y - 10.8) / 9.8) ** 2)
            if d_back > 0.84:
                # Rear iron hoop
                return steel[5] if x <= 12 else (steel[4] if x <= 18 else steel[2])
            # Oak stave tops with radial stave seams
            if x in (8, 12, 16, 20, 23):
                return wood[2]
            return wood[6] if x <= 11 else (wood[5] if x <= 18 else wood[3])

        # Front iron hoop around cask perimeter
        if d_front > 0.86:
            return steel[4] if (x + y) < 28 else (steel[3] if x <= 19 else steel[1])

        # Raised wooden chime bevel
        if d_front > 0.73:
            if (x - 15.5) + (y - 14.3) < 0:
                return wood[6] if d_front > 0.80 else wood[2]
            return wood[5] if d_front <= 0.80 else wood[3]

        # Horizontal oak cross-batten across middle of cask head (y=11..15)
        if 11 <= y <= 15:
            if y == 11:
                return wood[5] if x <= 18 else wood[4]
            if y == 15:
                return wood[1]
            if x in (7, 24):
                return steel[4]
            return wood[4] if x <= 15 else wood[3]

        # Recessed vertical oak cask planks
        if x in (8, 12, 16, 20, 23):
            return wood[1]
        if x in (9, 13, 17, 21) and y <= 16:
            return wood[5]
        if x <= 12 and y <= 14:
            return wood[5] if (x + y) % 5 != 0 else wood[4]
        if x <= 19:
            return wood[4] if y <= 16 else wood[3]
        return wood[3] if y <= 14 else wood[2]

    # Outline iron outer rim in steel[0] and oak staves appropriately
    apply_masked_layer(img, cask_mask, cask_shade, steel[0])
    # Bright iron rivets around front cask hoop
    for rx, ry in ((7, 8), (11, 6), (20, 6), (24, 8), (5, 14), (26, 14)):
        put(img, rx, ry, steel[6] if rx < 18 else steel[4])

    # 4. Half-round copper basin projecting forward (x=3..28, y=16..31)
    def basin_pred(x, y):
        if y < 16 or y > 31:
            return False
        if 16 <= y <= 18:
            return 3 <= x <= 28
        # Top half-ellipse rim reaches y=26; curved copper bowl belly reaches y=31
        d_rim = ((x - 15.5) / 12.6) ** 2 + ((y - 17.5) / 8.6) ** 2
        if y <= 26 and d_rim <= 1.0:
            return True
        d_bowl = ((x - 15.5) / 11.8) ** 2 + ((y - 20.0) / 11.2) ** 2
        return y >= 20 and d_bowl <= 1.0

    basin_mask = make_mask(w, h, basin_pred)

    def basin_shade(x, y):
        # Back straight copper flange against cask (y=17)
        if y == 17:
            return orange[5] if x <= 13 else (orange[4] if x <= 20 else orange[3])

        # Water interior (half-ellipse y=18..24)
        d_water = ((x - 15.5) / 10.3) ** 2 + ((y - 17.8) / 6.6) ** 2
        if 18 <= y <= 24 and d_water <= 1.0:
            if y == 18:
                return glass[1] if x >= 15 else glass[2]
            # Concentric water ripple around (15.5, 20.8)
            d_rip = math.sqrt(((x - 15.5) / 5.6) ** 2 + ((y - 20.8) / 2.3) ** 2)
            if 0.82 <= d_rip <= 1.08:
                return glass[5]
            if 0.32 <= d_rip <= 0.56:
                return glass[6]
            if d_rip < 0.32:
                return glass[5]
            return glass[4] if x <= 15 else glass[3]

        # Rolled semicircular copper rim around water (y=18..26)
        d_rim = ((x - 15.5) / 12.6) ** 2 + ((y - 17.5) / 8.6) ** 2
        if y <= 26 and d_rim <= 1.0:
            if d_water <= 1.24 and y <= 20:
                return orange[1]
            if x <= 11:
                return orange[5]
            if x <= 18:
                return orange[4]
            if x <= 23:
                return orange[3]
            return orange[2]

        # Curved hammered copper bowl belly (y=25..30)
        if y == 28:
            # Riveted copper decorative band on bowl
            if x in (8, 12, 16, 20, 23):
                return orange[5] if x <= 16 else orange[4]
            return orange[1]
        if y >= 30:
            return orange[1]
        if x <= 9:
            return orange[5] if y <= 26 else orange[4]
        if x <= 14:
            return orange[4]
        if x <= 19:
            return orange[3]
        if x <= 23:
            return orange[2]
        return orange[1]

    apply_masked_layer(img, basin_mask, basin_shade, orange[0])

    # 5. Stout brass spout mounted on cask over the water (x=13..18, y=8..21)
    # Brass T-handle valve at top (x=13..18, y=8..10)
    rect(draw, 13, 8, 18, 10, yellow[0])
    put(img, 14, 9, yellow[5])
    put(img, 15, 9, yellow[5])
    put(img, 16, 9, yellow[4])
    put(img, 17, 9, yellow[3])

    # Escutcheon & stout forward-curving brass spout barrel (x=13..18, y=11..18)
    rect(draw, 13, 11, 18, 18, yellow[0])
    for y in range(11, 18):
        if y in (11, 12):
            # Wall plate + valve neck
            put(img, 14, y, yellow[4])
            put(img, 15, y, yellow[5])
            put(img, 16, y, yellow[3])
            put(img, 17, y, yellow[2])
        elif y in (13, 14, 15):
            # Stout 3/4 top plane of brass spout jutting forward
            put(img, 14, y, yellow[5])
            put(img, 15, y, yellow[5] if y == 13 else yellow[4])
            put(img, 16, y, yellow[4] if y == 13 else yellow[3])
            put(img, 17, y, yellow[2])
        elif y == 16:
            # Down-turned brass nozzle collar
            put(img, 14, y, yellow[4])
            put(img, 15, y, yellow[3])
            put(img, 16, y, yellow[3])
            put(img, 17, y, yellow[1])
        elif y == 17:
            # Flared nozzle lip
            put(img, 14, y, yellow[5])
            put(img, 15, y, yellow[4])
            put(img, 16, y, yellow[3])
            put(img, 17, y, yellow[2])

    # Sparkling water stream pouring from brass spout into basin ripple center
    for y in range(18, 21):
        put(img, 15, y, glass[6])
        put(img, 16, y, glass[5])
    put(img, 14, 21, glass[6])
    put(img, 17, 21, glass[6])

    # 6. Front towel rail & square folded linen towel across it (y=30..41)
    # Iron rail bar & side brackets spanning between oak legs
    rect(draw, 6, 31, 25, 33, steel[0])
    for x in range(7, 25):
        put(img, x, 32, steel[5] if x <= 11 else (steel[4] if x <= 18 else steel[2]))
    put(img, 7, 31, steel[4])
    put(img, 24, 31, steel[3])

    # Square towel folded cleanly over front rail (x=10..21, y=30..41)
    # Back layer peeking 1px below & right (x=11..21, y=39..41)
    rect(draw, 11, 39, 21, 41, cream[0])
    for x in range(12, 21):
        put(img, x, 40, cream[3] if x <= 16 else cream[2])

    # Front hanging square towel + 3/4 top fold wrapping over rail (x=10..21, y=30..39)
    rect(draw, 10, 31, 21, 39, cream[0])
    hline(draw, 11, 20, 30, cream[0])
    for x in range(11, 21):
        # Top fold plane (y=31..32)
        put(img, x, 31, cream[6] if x <= 16 else cream[5])
        put(img, x, 32, cream[5] if x <= 15 else (cream[4] if x <= 18 else cream[3]))
        # Hanging square drape with subtle vertical cloth folds (y=33..38)
        for y in range(33, 39):
            if y == 37:
                # Woven dwarven red border stripe
                if x <= 18:
                    put(img, x, y, brick[4] if x % 2 == 1 else brick[3])
                else:
                    put(img, x, y, brick[2])
            else:
                if x in (11, 12, 15, 16):
                    c = cream[5]
                elif x in (13, 14, 17, 18):
                    c = cream[4]
                else:
                    c = cream[3]
                if y == 36 and x % 2 == 0 and x <= 18:
                    c = cream[6]
                put(img, x, y, c)

    return img


def draw_riveted_bass_horn():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    steel = PAL["steel"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cha = PAL["cha"]
    ink = PAL["ink"]

    # 1. Soft stepped opaque contact shadow
    draw_contact_shadow(img, 15.5, 44.3, 12.6, 2.3)

    # 2. Low iron stand — splayed base feet, crossbar, and inner cradle post
    def stand_base_pred(x, y):
        # Left splayed iron foot
        if 40 <= y <= 41 and 6 <= x <= 11:
            return True
        if 42 <= y <= 45 and 4 <= x <= 11:
            return True
        # Right splayed iron foot
        if 40 <= y <= 41 and 20 <= x <= 25:
            return True
        if 42 <= y <= 45 and 20 <= x <= 27:
            return True
        # Heavy lower stretcher bar connecting feet
        if 40 <= y <= 43 and 10 <= x <= 21:
            return True
        # Central upright cradle column & saddle cross-arm visible inside loop hole
        if 25 <= y <= 34 and 14 <= x <= 17:
            return True
        if 28 <= y <= 30 and 12 <= x <= 19:
            return True
        return False

    stand_mask = make_mask(w, h, stand_base_pred)

    def stand_shade(x, y):
        if y == 29 and 12 <= x <= 19:
            if x == 15:
                return steel[6]
            return steel[4] if x <= 15 else steel[2]
        if 25 <= y <= 34:
            return steel[4] if x == 15 else steel[2]
        if y == 41:
            if x <= 10:
                return steel[5]
            if x <= 20:
                return steel[3]
            return steel[4]
        if y == 42:
            if x <= 9:
                return steel[5]
            if x <= 15:
                return steel[3]
            if x <= 20:
                return steel[2]
            if x <= 24:
                return steel[4]
            return steel[3]
        # Front faces of feet
        if x <= 8:
            return steel[3]
        if x <= 11:
            return steel[2]
        if x <= 23:
            return steel[2]
        return steel[1]

    apply_masked_layer(img, stand_mask, stand_shade, steel[0])
    put(img, 6, 43, steel[6])
    put(img, 25, 43, steel[5])

    # 3. Broad riveted copper bass horn
    # 3A: Unified main loop from right curve -> bottom sweep -> left rise -> under-bell throat
    main_pts = [
        (25.2, 24.5, 3.0),
        (26.0, 29.5, 3.3),
        (23.0, 34.8, 3.6),
        (15.5, 37.0, 3.9),
        (8.2, 34.6, 4.2),
        (5.5, 28.5, 4.6),
        (6.8, 22.0, 5.4),
        (11.5, 17.2, 7.8),
        (15.5, 12.8, 10.8),
    ]
    main_samples = catmull_rom_spline(main_pts, samples_per_seg=45)

    main_info = [[None for _ in range(w)] for _ in range(h)]
    main_mask = [[False for _ in range(w)] for _ in range(h)]

    for y in range(h):
        for x in range(w):
            best_dn = 999.0
            best = None
            for cx, cy, r, t in main_samples:
                dx = x - cx
                dy = y - cy
                if abs(dx) > r + 0.5 or abs(dy) > r + 0.5:
                    continue
                dn = math.hypot(dx, dy) / r
                if dn < best_dn:
                    best_dn = dn
                    best = (dx / r, dy / r, t)
            if best_dn <= 1.0 and best is not None:
                main_mask[y][x] = True
                main_info[y][x] = best

    def shade_copper_tube(rx_v, ry_v, t, seam_ts):
        nz = math.sqrt(max(0.0, 1.0 - rx_v * rx_v - ry_v * ry_v))
        lit = rx_v * (-0.54) + ry_v * (-0.62) + nz * 0.57
        # 3D-curved riveted copper segment rings
        t_curved = t + 0.018 * nz
        for st in seam_ts:
            dt = abs(t_curved - st)
            if dt < 0.011:
                return orange[1]
            if 0.011 <= dt < 0.024:
                # Spaced copper/brass rivets along ring seam
                ang = math.atan2(ry_v, rx_v)
                slot = int(round((ang + math.pi) / 0.95))
                if abs((ang + math.pi) - slot * 0.95) < 0.19 and lit > -0.05:
                    return yellow[4] if lit > 0.45 else orange[4]
        if lit > 0.84:
            return orange[5]
        if lit > 0.46:
            return orange[4]
        if lit > 0.08:
            return orange[3]
        if lit > -0.24:
            return orange[2]
        return orange[1]

    main_seams = (0.14, 0.36, 0.58, 0.77, 0.90)
    apply_masked_layer(
        img,
        main_mask,
        lambda x, y: shade_copper_tube(*main_info[y][x], main_seams),
        orange[0],
    )

    # 3B: Upward-tilted flared copper bell & large dark opening occupying most of top (x=2..29, y=1..19)
    def bell_pred(x, y):
        return ((x - 15.5) / 13.6) ** 2 + ((y - 10.2) / 9.2) ** 2 <= 1.0

    bell_mask = make_mask(w, h, bell_pred)

    for y in range(h):
        for x in range(w):
            if not bell_mask[y][x]:
                continue
            # Check outer boundary vs under-bell copper join
            touch_outside = False
            touch_copper = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not bell_mask[ny][nx]:
                    if 0 <= nx < w and 0 <= ny < h and main_mask[ny][nx]:
                        touch_copper = True
                    else:
                        touch_outside = True
            if touch_outside:
                put(img, x, y, orange[0])
                continue
            if touch_copper:
                # Rolled rim overhang crease shadow on copper throat
                put(img, x, y, orange[1] if x >= 15 else orange[2])
                continue

            # Dark upward-tilted opening inside flared rim
            d_mouth = ((x - 15.5) / 10.9) ** 2 + ((y - 10.0) / 6.7) ** 2
            if d_mouth <= 1.0:
                if d_mouth > 0.82:
                    # Inner lip bevel: shadow under top-left overhang, warm copper gleam on bottom-right
                    if (x - 15.5) * 0.5 + (y - 10.0) * 0.8 < 0:
                        put(img, x, y, orange[0])
                    else:
                        put(img, x, y, orange[2] if d_mouth > 0.91 else orange[1])
                else:
                    # Deep conical bore offset slightly down-left toward throat
                    d_deep = ((x - 14.0) / 6.4) ** 2 + ((y - 11.0) / 3.7) ** 2
                    d_mid = ((x - 14.6) / 8.7) ** 2 + ((y - 10.6) / 5.1) ** 2
                    if d_deep <= 1.0:
                        put(img, x, y, ink[0])
                    elif d_mid <= 1.0:
                        # Subtle inner specular reflection arc on right copper funnel wall
                        if 19 <= x <= 23 and 9 <= y <= 13 and 0.68 <= d_mid <= 0.94:
                            put(img, x, y, orange[1])
                        else:
                            put(img, x, y, cha[0] if x <= 18 else ink[1])
                    else:
                        put(img, x, y, cha[1] if y <= 10 else orange[1])
            else:
                # Wide rolled copper bell rim flange
                ang = math.atan2(y - 10.2, x - 15.5)
                if (x - 15.5) * (-0.6) + (y - 10.2) * (-0.8) > 2.2:
                    c = orange[5]
                elif x <= 16:
                    c = orange[4]
                elif x <= 22:
                    c = orange[3]
                else:
                    c = orange[2]
                # Spaced copper rivets around flared bell rim
                for r_ang in (-2.5, -1.6, -0.7, 0.2, 1.1, 2.0, 2.8):
                    if abs(ang - r_ang) < 0.11 and 1.15 <= d_mouth <= 1.52:
                        c = yellow[4] if x <= 20 else orange[4]
                put(img, x, y, c)

    # 3C: Front crossing copper leadpipe & turned brass mouthpiece
    lead_pts = [
        (26.0, 28.5, 3.2),
        (25.2, 24.5, 3.0),
        (22.0, 22.4, 2.5),
        (16.0, 22.2, 2.2),
        (10.2, 22.6, 1.9),
    ]
    lead_samples = catmull_rom_spline(lead_pts, samples_per_seg=40)
    lead_info = [[None for _ in range(w)] for _ in range(h)]
    lead_mask = [[False for _ in range(w)] for _ in range(h)]

    for y in range(h):
        for x in range(w):
            best_dn = 999.0
            best = None
            for cx, cy, r, t in lead_samples:
                dx = x - cx
                dy = y - cy
                if abs(dx) > r + 0.5 or abs(dy) > r + 0.5:
                    continue
                dn = math.hypot(dx, dy) / r
                if dn < best_dn:
                    best_dn = dn
                    best = (dx / r, dy / r, t)
            if best_dn <= 1.0 and best is not None:
                lead_mask[y][x] = True
                lead_info[y][x] = best

    # Seamless continuation on right curve (x >= 22), crisp overlap outline across front (x < 22)
    apply_masked_layer(
        img,
        lead_mask,
        lambda x, y: shade_copper_tube(*lead_info[y][x], (0.48, 0.78)),
        orange[0],
        skip_outline_fn=lambda x, y, nx, ny: (
            x >= 22 and 0 <= nx < w and 0 <= ny < h and main_mask[ny][nx]
        ),
    )

    # Turned brass mouthpiece at left end of leadpipe (x=5..9, y=20..25)
    # Brass receiver ferrule (x=9, y=21..24)
    put(img, 9, 21, yellow[0])
    put(img, 9, 22, yellow[5])
    put(img, 9, 23, yellow[3])
    put(img, 9, 24, yellow[0])
    # Flared mouthpiece cup (x=5..8, y=20..25)
    put(img, 8, 21, yellow[0])
    put(img, 8, 22, yellow[4])
    put(img, 8, 23, yellow[2])
    put(img, 8, 24, yellow[0])
    for x in (6, 7):
        put(img, x, 20, yellow[0])
        put(img, x, 21, yellow[5] if x == 7 else yellow[4])
        put(img, x, 22, yellow[4] if x == 7 else ink[0])
        put(img, x, 23, yellow[3] if x == 7 else ink[0])
        put(img, x, 24, yellow[2])
        put(img, x, 25, yellow[0])
    vline(draw, 5, 21, 24, yellow[0])

    # 4. Low iron stand — front clamping straps gripping over bottom copper loop into feet
    # Left iron saddle clamp (x=8..11, y=33..41)
    rect(draw, 8, 33, 11, 41, steel[0])
    for y in range(34, 41):
        put(img, 9, y, steel[5] if y <= 36 else steel[4])
        put(img, 10, y, steel[3] if y <= 36 else steel[2])
    put(img, 9, 35, steel[6])

    # Right iron saddle clamp (x=20..23, y=33..41)
    rect(draw, 20, 33, 23, 41, steel[0])
    for y in range(34, 41):
        put(img, 21, y, steel[4] if y <= 36 else steel[3])
        put(img, 22, y, steel[2] if y <= 36 else steel[1])
    put(img, 21, 35, steel[5])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-anvil-hat-block-rack", (32, 48), draw_anvil_hat_block_rack()),
        ("fa-dwarven-cask-end-washstand", (32, 48), draw_cask_end_washstand()),
        ("fa-dwarven-riveted-bass-horn", (32, 48), draw_riveted_bass_horn()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()