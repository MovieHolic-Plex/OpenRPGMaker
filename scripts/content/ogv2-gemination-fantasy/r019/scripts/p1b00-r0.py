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


def rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def put_px(img, x, y, hex_color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba(hex_color))


def hspan(img, x0, x1, y, hex_color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, hex_color)


def quad_bezier(p0, p1, p2, steps=48):
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def outline_mask(mask, w=32, h=32):
    border = set()
    for (x, y) in mask:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in mask or not (0 <= nx < w and 0 <= ny < h):
                border.add((x, y))
                break
    return border


def composite_over(dst, src):
    for y in range(dst.height):
        for x in range(dst.width):
            px = src.getpixel((x, y))
            if px[3] == 255:
                dst.putpixel((x, y), px)


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 RGBA, got {img.size} {img.mode}")
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def draw_pack_saddle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    yel = PALETTE["yellow"]
    wood = PALETTE["wood"]
    red = PALETTE["red"]
    crm = PALETTE["cream"]
    stl = PALETTE["steel"]
    soil = PALETTE["soil"]
    ink = PALETTE["ink"]

    # Soft opaque contact shadow under panniers
    draw.rectangle([5, 28, 26, 29], fill=rgba(soil[0]))
    hspan(img, 7, 24, 28, ink[0])
    hspan(img, 8, 23, 29, ink[0])
    hspan(img, 9, 22, 30, soil[0])
    for sx, sy in [(3, 26), (4, 27), (27, 27), (28, 26), (3, 15), (28, 15)]:
        put_px(img, sx, sy, soil[0])

    # 1. Back bulging ocher pannier (y=6..16, x=3..28)
    back_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    back_mask = set()
    for y in range(6, 17):
        for x in range(3, 29):
            dl = ((x - 9.0) / 6.2) ** 2 + ((y - 11.0) / 4.9) ** 2
            dr = ((x - 22.0) / 6.2) ** 2 + ((y - 11.0) / 4.9) ** 2
            mid = (8 <= x <= 23) and (7 <= y <= 15)
            if dl <= 1.0 or dr <= 1.0 or mid:
                back_mask.add((x, y))
    back_border = outline_mask(back_mask)
    for (x, y) in back_mask:
        if (x, y) in back_border:
            put_px(back_layer, x, y, yel[0])
        else:
            if y <= 8:
                c = yel[4] if x < 14 else yel[3]
            elif y <= 10:
                c = yel[4] if x < 10 else (yel[3] if x < 22 else yel[2])
            elif y <= 12:
                c = yel[2] if (x < 9 or x > 23) else yel[1]
            else:
                c = yel[1]
            put_px(back_layer, x, y, c)
    for hx, hy in [(6, 7), (7, 7), (8, 7), (5, 8), (6, 8), (21, 7), (22, 7)]:
        if (hx, hy) in back_mask and (hx, hy) not in back_border:
            put_px(back_layer, hx, hy, yel[5] if hx < 15 else yel[4])
    # End cinch folds on back pannier
    for fx, fy in [(4, 10), (5, 11), (27, 10), (26, 11)]:
        put_px(back_layer, fx, fy, yel[1])
    composite_over(img, back_layer)

    # 2. Front bulging ocher pannier (y=14..28, x=2..29)
    front_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    front_mask = set()
    for y in range(14, 29):
        for x in range(2, 30):
            dl = ((x - 8.2) / 6.5) ** 2 + ((y - 21.0) / 6.9) ** 2
            dr = ((x - 22.8) / 6.5) ** 2 + ((y - 21.0) / 6.9) ** 2
            dc = ((x - 15.5) / 11.5) ** 2 + ((y - 21.6) / 6.7) ** 2
            if dl <= 1.0 or dr <= 1.0 or dc <= 1.0:
                # Slight saddle depression along top-center (x=10..21, y=14)
                if y == 14 and 10 <= x <= 21:
                    continue
                front_mask.add((x, y))
    front_border = outline_mask(front_mask)
    for (x, y) in front_mask:
        if (x, y) in front_border:
            put_px(front_layer, x, y, yel[0])
        else:
            # 3/4 top plane (y=15..19) vs bulging front face (y=20..27)
            if y <= 17:
                c = yel[4] if x <= 19 else yel[3]
            elif y <= 19:
                c = yel[4] if x <= 14 else (yel[3] if x <= 24 else yel[2])
            elif y <= 23:
                c = yel[3] if x <= 15 else (yel[2] if x <= 24 else yel[1])
            elif y <= 25:
                c = yel[2] if x <= 17 else yel[1]
            else:
                c = yel[1]
            put_px(front_layer, x, y, c)
    # Specular highlights on top-left bulge & cast shadow under saddle seat
    for hx, hy in [(5, 16), (6, 16), (7, 16), (5, 17), (6, 17), (8, 17)]:
        put_px(front_layer, hx, hy, yel[5])
    for sx in range(8, 24):
        if (sx, 16) in front_mask and (sx, 16) not in front_border:
            put_px(front_layer, sx, 16, yel[1])
        if (sx, 17) in front_mask and (sx, 17) not in front_border and 9 <= sx <= 22:
            put_px(front_layer, sx, 17, yel[2])
    # Side gusset seam details on front pannier
    for gy in range(18, 25):
        put_px(front_layer, 4, gy, yel[1] if gy > 20 else yel[2])
        put_px(front_layer, 27, gy, yel[1])
    composite_over(img, front_layer)

    # 3. High wooden saddle forks (crossed X-horns at top + lower fork legs straddling panniers)
    fork_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fork_draw = ImageDraw.Draw(fork_layer)

    # Wooden side-bars peeking under saddlecloth edges
    fork_draw.rectangle([5, 11, 8, 13], fill=rgba(wood[0]))
    put_px(fork_layer, 6, 12, wood[4])
    put_px(fork_layer, 7, 12, wood[3])
    fork_draw.rectangle([23, 11, 26, 13], fill=rgba(wood[0]))
    put_px(fork_layer, 24, 12, wood[3])
    put_px(fork_layer, 25, 12, wood[2])

    # Left & right lower wooden fork struts gripping astride the front pannier
    fork_mask = set()
    for y in range(12, 19):
        for x in range(7, 11):
            if not (y == 18 and x in (7, 10)):
                fork_mask.add((x, y))
        for x in range(21, 25):
            if not (y == 18 and x in (21, 24)):
                fork_mask.add((x, y))

    # Crossed high wooden X-horns jutting above left fork (x=6..13, y=1..5) and right fork (x=18..25, y=1..5)
    left_horns = [
        (6, 2), (7, 2), (8, 2), (6, 3), (7, 3), (8, 3), (9, 3), (7, 4), (8, 4), (9, 4),
        (11, 1), (12, 1), (10, 2), (11, 2), (12, 2), (13, 2), (10, 3), (11, 3), (12, 3), (10, 4), (11, 4),
        (8, 5), (9, 5), (10, 5), (11, 5),
    ]
    right_horns = [
        (19, 1), (20, 1), (18, 2), (19, 2), (20, 2), (21, 2), (19, 3), (20, 3), (21, 3), (20, 4), (21, 4),
        (23, 2), (24, 2), (25, 2), (22, 3), (23, 3), (24, 3), (25, 3), (22, 4), (23, 4), (24, 4),
        (20, 5), (21, 5), (22, 5), (23, 5),
    ]
    for pt in left_horns + right_horns:
        fork_mask.add(pt)

    fork_border = outline_mask(fork_mask)
    for (x, y) in fork_mask:
        if (x, y) in fork_border:
            put_px(fork_layer, x, y, wood[0])
        else:
            if y <= 4:
                c = wood[5] if x < 16 else wood[4]
            elif x < 16:
                c = wood[5] if x <= 8 else wood[3]
            else:
                c = wood[4] if x <= 22 else wood[2]
            put_px(fork_layer, x, y, c)
    # Bright wood tips on crossed finials
    for wx, wy, wc in [
        (7, 2, wood[6]), (7, 3, wood[5]), (11, 2, wood[6]), (11, 3, wood[4]),
        (19, 2, wood[5]), (20, 3, wood[4]), (24, 3, wood[5]), (8, 15, wood[5]), (8, 16, wood[4]),
        (22, 15, wood[4]), (22, 16, wood[3]),
    ]:
        put_px(fork_layer, wx, wy, wc)
    composite_over(img, fork_layer)

    # 4. Red saddlecloth draped over the high wooden forks and concave seat
    cloth_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cloth_mask = set()
    for x in range(8, 24):
        # Twin peaks over left fork (x=9..10) and right fork (x=21..22), concave seat in center
        if x <= 11:
            y_top = 4 if x in (9, 10) else 5
        elif x >= 20:
            y_top = 4 if x in (21, 22) else 5
        elif x in (12, 19):
            y_top = 6
        else:
            y_top = 7

        if x in (8, 23):
            y_bot = 12
        elif x in (9, 22):
            y_bot = 13
        elif x in (10, 21):
            y_bot = 15
        else:
            y_bot = 16

        for y in range(y_top, y_bot + 1):
            cloth_mask.add((x, y))

    cloth_border = outline_mask(cloth_mask)
    for (x, y) in cloth_mask:
        if (x, y) in cloth_border:
            put_px(cloth_layer, x, y, red[0])
        else:
            # 3/4 top seat plane (y <= 11) vs draped front skirt (y >= 12)
            if y <= 6:
                c = red[5] if x < 14 else red[4]
            elif y <= 10:
                if x <= 11:
                    c = red[4]
                elif x <= 17:
                    c = red[4] if y <= 8 else red[3]
                else:
                    c = red[3]
            elif y == 11:
                c = red[4] if 12 <= x <= 18 else red[2]
            elif y <= 13:
                c = red[3] if (x in (12, 15, 18)) else red[2]
            else:
                c = red[2] if (x in (12, 15, 18)) else red[1]
            put_px(cloth_layer, x, y, c)
    # Highlights on fork-crest folds & ocher border trim along lower hem
    for rx, ry in [(9, 5), (10, 5), (13, 8), (14, 8), (21, 5)]:
        put_px(cloth_layer, rx, ry, red[5] if rx < 18 else red[4])
    for tx in range(11, 21, 2):
        put_px(cloth_layer, tx, 15, yel[4])
    composite_over(img, cloth_layer)

    # 5. Wide cream strap across the bulging front bag (x=2..29, curved 5px tall band)
    strap_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    for x in range(2, 30):
        if x <= 4 or x >= 27:
            y0 = 19
        elif x <= 8 or x >= 23:
            y0 = 20
        else:
            y0 = 21

        for dy in range(5):
            y = y0 + dy
            if (x, y) not in front_mask:
                continue
            if dy in (0, 4) or x in (2, 29):
                c = crm[0]
            elif dy == 1:
                c = crm[6] if x <= 11 else (crm[5] if x <= 21 else crm[4])
            elif dy == 2:
                # Subtle woven herringbone texture
                if (x + dy) % 3 == 0:
                    c = crm[4] if x <= 15 else crm[2]
                else:
                    c = crm[5] if x <= 14 else (crm[4] if x <= 22 else crm[3])
            else:
                c = crm[3] if x <= 14 else (crm[2] if x <= 22 else crm[1])
            put_px(strap_layer, x, y, c)

    # Central steel cinch buckle on the wide cream strap (x=16..19, y=21..25)
    for bx in range(16, 20):
        for by in range(21, 26):
            if bx in (16, 19) or by in (21, 25):
                c = stl[1] if (bx == 19 or by == 25) else stl[4]
                put_px(strap_layer, bx, by, c)
    put_px(strap_layer, 16, 21, stl[6])
    put_px(strap_layer, 17, 23, stl[5])
    put_px(strap_layer, 18, 23, crm[3])
    composite_over(img, strap_layer)

    return img


def draw_water_skin():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    aka = PALETTE["aka"]
    crm = PALETTE["cream"]
    wood = PALETTE["wood"]
    ced = PALETTE["cedar"]
    soil = PALETTE["soil"]

    # 1. Sculpted low sand cushion & contact shadow underneath the slumped waterskin
    sand_mask = set()
    for y in range(22, 31):
        for x in range(2, 30):
            d_main = ((x - 15.0) / 13.5) ** 2 + ((y - 26.5) / 3.9) ** 2
            d_left = ((x - 7.5) / 5.8) ** 2 + ((y - 25.8) / 3.0) ** 2
            if d_main <= 1.0 or d_left <= 1.0:
                sand_mask.add((x, y))
    sand_border = outline_mask(sand_mask)
    for (x, y) in sand_mask:
        if (x, y) in sand_border:
            put_px(img, x, y, soil[0] if y >= 29 else ced[0])
        else:
            if y <= 24:
                c = ced[6] if x < 12 else ced[5]
            elif y <= 26:
                c = ced[5] if x < 10 else (ced[4] if x < 21 else ced[3])
            elif y <= 28:
                c = ced[4] if x < 9 else (ced[3] if x < 19 else ced[2])
            else:
                c = ced[2] if x < 14 else ced[1]
            put_px(img, x, y, c)
    # Deep contact shadow directly beneath the heavy leather belly
    for sx in range(6, 25):
        put_px(img, sx, 26, soil[0])
        if 7 <= sx <= 23:
            put_px(img, sx, 27, ced[0])

    # 2. Full russet leather waterskin slumped into a broad pear shape leaning right
    skin_layer = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    circles = [
        (11.2, 18.2, 7.1),
        (15.8, 18.6, 7.3),
        (19.2, 17.8, 6.1),
        (13.8, 13.4, 6.1),
        (17.6, 10.8, 4.9),
        (21.2, 9.2, 3.4),
    ]
    skin_mask = set()
    for y in range(5, 27):
        for x in range(3, 27):
            for (cx, cy, r) in circles:
                # Flatten bottom slightly where heavy water weight meets the sand
                ey = y * 1.06 - 1.2 if y > 21 else y
                if (x - cx) ** 2 + (ey - cy) ** 2 <= r * r:
                    skin_mask.add((x, y))
                    break
    # Flared leather neck collar leaning sideways at x=23..25, y=6..11
    for y in range(6, 12):
        for x in range(22, 26):
            if not (x == 25 and y in (6, 11)):
                skin_mask.add((x, y))

    skin_border = outline_mask(skin_mask)
    for (x, y) in skin_mask:
        if (x, y) in skin_border:
            put_px(skin_layer, x, y, aka[0])
        else:
            # 3/4 top plane (upper-left bloated dome, ~40% height) vs front/lower belly
            dist_hi = math.hypot((x - 11.0) / 1.2, (y - 12.0) / 1.0)
            if y >= 23:
                c = aka[2] if x < 13 else aka[1]
            elif dist_hi < 2.3:
                c = aka[6]
            elif dist_hi < 5.0 and y <= 16:
                c = aka[5]
            elif y <= 16 and x <= 20:
                c = aka[4]
            elif y <= 19 and x <= 17:
                c = aka[4] if x <= 11 else aka[3]
            elif x >= 20 and y >= 15:
                c = aka[1] if y >= 20 else aka[2]
            else:
                c = aka[3] if y <= 20 else aka[2]
            put_px(skin_layer, x, y, c)

    # Taut water-filled leather specular sheen & gathered neck tension creases
    for hx, hy in [(10, 11), (11, 11), (9, 12), (10, 12)]:
        put_px(skin_layer, hx, hy, aka[7])
    for cx, cy in [(17, 9), (18, 9), (19, 8), (20, 8), (21, 8), (18, 12), (19, 11), (20, 11), (21, 10)]:
        if (cx, cy) in skin_mask and (cx, cy) not in skin_border:
            put_px(skin_layer, cx, cy, aka[2])
    composite_over(img, skin_layer)

    # 3. Thick cream seam curving around the front perimeter edge (x=4..24)
    seam_pts = (
        quad_bezier((4.5, 17.5), (10.5, 23.2), (17.5, 22.8), steps=32)
        + quad_bezier((17.5, 22.8), (23.2, 21.5), (23.5, 11.0), steps=28)
    )
    seam_core = set()
    for (fx, fy) in seam_pts:
        ix, iy = int(round(fx)), int(round(fy))
        seam_core.add((ix, iy))
        if iy >= 18:
            seam_core.add((ix, iy - 1))
        else:
            seam_core.add((ix - 1, iy))

    for (x, y) in sorted(seam_core):
        if (x, y) not in skin_mask:
            continue
        # Recessed leather crease right above seam
        if (x, y - 1) not in seam_core and (x, y - 1) in skin_mask and (x, y - 1) not in skin_border and y >= 19:
            put_px(img, x, y - 1, aka[2] if x < 14 else aka[1])
        # Dark bottom border of thick cream welt
        if (x, y + 1) not in seam_core and (x, y + 1) in skin_mask:
            put_px(img, x, y + 1, crm[0])

    for (x, y) in sorted(seam_core):
        if (x, y) not in skin_mask:
            continue
        is_stitch = ((x + y) % 3 == 0)
        is_top_welt = (x, y - 1) not in seam_core
        if x in (4, 24) and (x, y) in skin_border:
            c = crm[0]
        elif is_stitch and not is_top_welt:
            c = crm[1]
        elif x <= 14:
            c = crm[5] if is_top_welt else crm[4]
        elif x <= 20:
            c = crm[4] if is_top_welt else crm[3]
        else:
            c = crm[3] if is_top_welt else crm[2]
        put_px(img, x, y, c)

    # 4. Cream cord neck binding & sideways-leaning wooden stopper plug
    for ny in range(6, 12):
        for nx in (22, 23):
            if ny in (6, 11):
                put_px(img, nx, ny, crm[0])
            elif ny == 7:
                put_px(img, nx, ny, crm[5])
            elif ny <= 9:
                put_px(img, nx, ny, crm[4] if nx == 22 else crm[3])
            else:
                put_px(img, nx, ny, crm[2])

    # Tapered wooden plug jutting sideways out of the leaning neck (x=25..29, y=6..10)
    plug_mask = set()
    for py in range(6, 11):
        for px_x in range(25, 30):
            if px_x == 29 and py in (6, 10):
                continue
            if px_x == 25 and py == 10:
                continue
            plug_mask.add((px_x, py))
    plug_border = outline_mask(plug_mask)
    for (x, y) in plug_mask:
        if (x, y) in plug_border:
            put_px(img, x, y, wood[0])
        else:
            if y == 7:
                c = wood[6] if x <= 27 else wood[5]
            elif y == 8:
                c = wood[5] if x == 28 else wood[4]
            else:
                c = wood[2]
            put_px(img, x, y, c)

    return img


def draw_dune_grass():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    teal = PALETTE["teal"]
    yel = PALETTE["yellow"]
    straw = PALETTE["straw"]
    ced = PALETTE["cedar"]
    soil = PALETTE["soil"]

    # 1. Low wind-sculpted sand hummock at the base (x=3..29, y=22..30)
    hum_mask = set()
    for y in range(22, 31):
        for x in range(3, 30):
            d1 = ((x - 15.2) / 13.2) ** 2 + ((y - 26.4) / 4.2) ** 2
            d2 = ((x - 13.5) / 8.5) ** 2 + ((y - 25.0) / 3.3) ** 2
            if (d1 <= 1.0 or d2 <= 1.0) and y <= 29:
                hum_mask.add((x, y))
    hum_border = outline_mask(hum_mask)
    for (x, y) in hum_mask:
        if (x, y) in hum_border:
            put_px(img, x, y, ced[0])
        else:
            if y <= 24:
                c = ced[6] if x <= 15 else ced[5]
            elif y <= 26:
                c = ced[5] if x <= 12 else (ced[4] if x <= 21 else ced[3])
            elif y == 27:
                c = ced[4] if x <= 10 else (ced[3] if x <= 19 else ced[2])
            else:
                c = ced[2] if x <= 14 else ced[1]
            put_px(img, x, y, c)
    # Soft opaque contact shadow along base of hummock
    hspan(img, 8, 24, 30, soil[0])
    put_px(img, 6, 29, soil[0])
    put_px(img, 26, 29, soil[0])

    # Dark root pocket where the dense tussock emerges from the hummock crown
    for rx in range(9, 21):
        for ry in range(22, 25):
            if (rx, ry) in hum_mask:
                put_px(img, rx, ry, ced[1] if ry == 24 else teal[0])

    # 2. Dense tussock core + back fan of blue-green blades leaning right
    for y in range(16, 24):
        x_left = 9 + (23 - y) // 3
        x_right = 20 + (23 - y) // 2
        for x in range(x_left, x_right + 1):
            c = teal[0] if (x in (x_left, x_right) or y == 16) else teal[1]
            put_px(img, x, y, c)

    def draw_blade(p0, p1, p2, shade_hi, shade_mid, thick=True):
        pts = quad_bezier(p0, p1, p2, steps=36)
        n = len(pts)
        # Pass 1: dark blade outline / underside
        for i, (fx, fy) in enumerate(pts):
            t = i / (n - 1)
            ix, iy = int(round(fx)), int(round(fy))
            put_px(img, ix, iy, teal[0])
            if t < 0.85:
                put_px(img, ix, iy + 1, teal[0])
                if thick and t < 0.65:
                    put_px(img, ix + 1, iy, teal[0])
                    put_px(img, ix - 1, iy, teal[0])
                    put_px(img, ix, iy - 1, teal[0])
        # Pass 2: lit blue-green blade spine
        for i, (fx, fy) in enumerate(pts):
            t = i / (n - 1)
            if t > 0.93 or t < 0.04:
                continue
            ix, iy = int(round(fx)), int(round(fy))
            c = shade_hi if (0.22 <= t <= 0.72) else (shade_mid if t > 0.12 else teal[1])
            put_px(img, ix, iy, c)
            if thick and t < 0.55:
                put_px(img, ix, iy + 1, teal[2] if c in (teal[4], teal[5]) else teal[1])

    back_blades = [
        ((10, 22), (6, 17), (3, 14), teal[4], teal[3], True),
        ((11, 22), (8, 15), (6, 11), teal[4], teal[3], True),
        ((13, 21), (13, 15), (15, 11), teal[3], teal[2], True),
        ((15, 21), (18, 15), (22, 12), teal[3], teal[2], True),
        ((17, 22), (23, 15), (29, 15), teal[4], teal[2], True),
        ((19, 22), (25, 18), (30, 19), teal[3], teal[2], True),
    ]
    for b in back_blades:
        draw_blade(*b)

    # 3. Three curved golden culms/stalks leaning right
    stalks = [
        ((11, 19), (9, 14), (9, 9)),
        ((14, 19), (15, 13), (16, 8)),
        ((17, 20), (20, 14), (23, 10)),
    ]
    for sp0, sp1, sp2 in stalks:
        spts = quad_bezier(sp0, sp1, sp2, steps=28)
        for (fx, fy) in spts:
            ix, iy = int(round(fx)), int(round(fy))
            put_px(img, ix + 1, iy, straw[0])
            put_px(img, ix, iy, yel[3])

    # 4. Mid & front 3/4 top-down fan of blue-green blades (overlapping stalks & sand front)
    front_blades = [
        ((10, 23), (5, 19), (2, 19), teal[5], teal[3], True),
        ((11, 22), (10, 16), (12, 12), teal[5], teal[4], True),
        ((14, 22), (16, 16), (20, 13), teal[5], teal[3], True),
        ((16, 22), (21, 17), (27, 17), teal[4], teal[3], True),
        ((18, 23), (24, 20), (29, 22), teal[3], teal[2], True),
        # 3/4 foreground blades arching forward over the sand hummock
        ((11, 23), (8, 24), (5, 26), teal[5], teal[3], False),
        ((14, 23), (14, 25), (15, 27), teal[4], teal[3], False),
        ((17, 23), (20, 25), (24, 26), teal[4], teal[2], False),
    ]
    for b in front_blades:
        draw_blade(*b)

    # Cast tiny shadows on the sand right under the 3/4 front overhanging blades
    for sx, sy in [(6, 27), (15, 28), (23, 27), (24, 27)]:
        if (sx, sy) in hum_mask and (sx, sy) not in hum_border:
            put_px(img, sx, sy, ced[1])

    # 5. Three fat golden seed heads leaning right above the blue-green fan
    seed_heads = [
        # (cx, cy, angle_deg, half_len, half_wid)
        (9.9, 6.2, -58.0, 3.85, 2.75),
        (18.0, 4.6, -54.0, 3.95, 2.75),
        (26.5, 8.6, -37.0, 3.90, 2.75),
    ]
    for (cx, cy, deg, hlen, hwid) in seed_heads:
        rad = math.radians(deg)
        ux, uy = math.cos(rad), math.sin(rad)
        vx, vy = -uy, ux

        head_mask = set()
        coords_uv = {}
        for y in range(0, 15):
            for x in range(4, 31):
                dx, dy = x - cx, y - cy
                u = (dx * ux + dy * uy) / hlen
                v = (dx * vx + dy * vy) / hwid
                if abs(u) <= 1.0:
                    # Plump spindle profile (slightly fuller in lower-middle)
                    profile = math.sqrt(max(0.0, 1.0 - u * u)) * (1.06 - 0.14 * u)
                    if abs(v) <= profile:
                        head_mask.add((x, y))
                        coords_uv[(x, y)] = (u, v)

        head_border = outline_mask(head_mask)
        for (x, y) in head_mask:
            if (x, y) in head_border:
                put_px(img, x, y, yel[0])
            else:
                u, v = coords_uv[(x, y)]
                grain_alt = ((x + y) % 2 == 0)
                if u < -0.58:
                    c = yel[2] if v < 0 else yel[1]
                elif v < -0.25:
                    c = yel[5] if grain_alt else yel[4]
                elif v <= 0.28:
                    c = yel[4] if grain_alt else yel[3]
                else:
                    c = yel[2] if grain_alt else yel[1]
                put_px(img, x, y, c)

        # Tiny 1px awn tip at the apex of each fat seed head
        tip_x = int(round(cx + ux * (hlen + 0.6)))
        tip_y = int(round(cy + uy * (hlen + 0.6)))
        put_px(img, tip_x, tip_y, yel[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-desert-pack-saddle": draw_pack_saddle(),
        "fa-desert-water-skin": draw_water_skin(),
        "fa-desert-dune-grass": draw_dune_grass(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()