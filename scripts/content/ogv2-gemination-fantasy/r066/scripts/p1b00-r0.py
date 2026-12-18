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
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_rect(img, x0, y0, x1, y1, color):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, color)


def draw_shoot(img, bx, by, cx, cy, tx, ty, base_w, ramp, lit_bias=0):
    w, h = img.size
    mask = {}
    steps = 60
    pts = []
    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        px = mt * mt * bx + 2 * mt * t * cx + t * t * tx
        py = mt * mt * by + 2 * mt * t * cy + t * t * ty
        rad = base_w * (1.0 - t ** 1.15)
        pts.append((px, py, rad, t))

    for y in range(h):
        for x in range(w):
            best_d = 999.0
            best_info = None
            for px, py, rad, t in pts:
                dx = x - px
                dy = y - py
                d = math.hypot(dx, dy) - rad
                if d < best_d:
                    best_d = d
                    best_info = (dx, dy, rad, t)
            if best_d <= 0.42 and best_info is not None:
                mask[(x, y)] = best_info

    itx, ity = int(round(tx)), int(round(ty))
    mask[(itx, ity)] = (0.0, 0.0, 0.2, 1.0)

    for (x, y), (dx, dy, rad, t) in mask.items():
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in mask:
                is_edge = True
                break
        if (x, y) == (itx, ity) or is_edge:
            put_px(img, x, y, ramp[0])
        else:
            side = -dx * 0.7 - dy * 0.45
            idx = 3 + lit_bias
            if side > 0.35:
                idx += 1
            if abs(dx) < 0.55 and t < 0.82:
                idx += 1
            if side < -0.35 or t < 0.18:
                idx -= 1
            idx = max(1, min(len(ramp) - 1, idx))
            put_px(img, x, y, ramp[idx])


def make_royal_pineapple_topiary():
    random.seed(101)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    concrete = PAL["concrete"]
    white = PAL["white"]
    soil = PAL["soil"]
    wood = PAL["wood"]
    foliage = PAL["foliage"]
    green = PAL["green"]

    # 1. Soft opaque contact shadow under the square stone planter
    for y in range(43, 48):
        for x in range(4, 28):
            d = ((x - 16.0) / 11.8) ** 2 + ((y - 45.0) / 2.2) ** 2
            if d <= 1.0:
                put_px(img, x, y, asphalt[0] if d < 0.58 else asphalt[1])

    # 2. Square white stone planter: back rim and soil pit (3/4 top plane)
    fill_rect(img, 6, 31, 25, 35, concrete[0])
    for x in range(7, 25):
        put_px(img, x, 32, white[6] if x < 19 else white[5])
    for y in range(32, 36):
        put_px(img, 7, y, white[6])
        put_px(img, 8, y, white[5])
        put_px(img, 23, y, concrete[6])
        put_px(img, 24, y, concrete[5])

    # Inner soil pit
    for y in range(33, 36):
        for x in range(9, 23):
            if y == 33 or x == 9:
                c = soil[0]
            else:
                c = soil[1 + ((x * 3 + y * 5) % 3)]
            put_px(img, x, y, c)

    # Short woody stem anchored in soil
    for y in range(32, 35):
        put_px(img, 14, y, wood[0])
        put_px(img, 15, y, wood[4])
        put_px(img, 16, y, wood[2])
        put_px(img, 17, y, wood[0])

    # 3. Clipped oval shrub with diamond-shaped cuts across its front
    oval_mask = set()
    cx_o, cy_o = 15.5, 22.8
    rx_o, ry_o = 10.6, 11.6
    for y in range(11, 35):
        for x in range(4, 28):
            val = ((x - cx_o) / rx_o) ** 2 + ((y - cy_o) / ry_o) ** 2
            if val <= 1.0:
                oval_mask.add((x, y))

    for (x, y) in oval_mask:
        is_outline = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in oval_mask:
                is_outline = True
                break
        if is_outline:
            put_px(img, x, y, foliage[0])
            continue

        nx = (x - cx_o) / rx_o
        ny = (y - cy_o) / ry_o
        nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
        dot = -0.52 * nx - 0.58 * ny + 0.62 * nz

        if dot > 0.66:
            base = 5
        elif dot > 0.36:
            base = 4
        elif dot > 0.04:
            base = 3
        elif dot > -0.26:
            base = 2
        else:
            base = 1

        # Top plane dome of oval shrub (visible 3/4 top surface)
        if y <= 15:
            shade = min(6, base + 1) if (x + y) % 3 != 0 else base
            if 11 <= x <= 20 and y >= 13:
                shade = max(1, shade - 2)
            put_px(img, x, y, foliage[shade])
        else:
            # Crisscross diagonal diamond-shaped topiary cuts across front face
            dx = x - 16
            dy = y - 24
            u = dx + dy + 3
            v = dx - dy + 3
            um = u % 6
            vm = v % 6
            if um == 0 or vm == 0:
                # Deep clipped diagonal channel
                groove_shade = 1 if dot > 0.25 else 0
                if dot > 0.62 and y < 22:
                    groove_shade = 2
                put_px(img, x, y, foliage[groove_shade])
            else:
                # Raised diamond cushion facet
                shade = base
                if um <= 2:
                    shade = min(6, shade + 1)
                    if um == 1 and vm == 3 and dot > 0.30:
                        shade = 6
                elif um >= 4:
                    shade = max(1, shade - 1)
                if y >= 32:
                    shade = max(1, shade - 1)
                put_px(img, x, y, foliage[shade])

    # 4. Planter front rim & front square carved stone body (occludes bottom of shrub)
    for x in range(7, 25):
        if x < 16:
            c = white[6]
        elif x < 21:
            c = white[5]
        else:
            c = concrete[6]
        put_px(img, x, 35, c)
    put_px(img, 6, 35, concrete[0])
    put_px(img, 25, 35, concrete[0])
    # Subtle 1px dark rim crease separating inner pit from front ledge
    for x in range(9, 23):
        put_px(img, x, 34, concrete[2] if x < 16 else concrete[1])

    # Overhanging front lip (y=36..37)
    put_px(img, 6, 36, concrete[0])
    put_px(img, 25, 36, concrete[0])
    for x in range(7, 25):
        if x < 14:
            put_px(img, x, 36, white[5])
        elif x < 20:
            put_px(img, x, 36, concrete[6])
        else:
            put_px(img, x, 36, concrete[4])
    put_px(img, 6, 37, concrete[0])
    put_px(img, 25, 37, concrete[0])
    for x in range(7, 25):
        put_px(img, x, 37, concrete[2] if x < 18 else concrete[1])

    # Square stone body with recessed molded square panel (y=38..42)
    for y in range(38, 43):
        put_px(img, 7, y, concrete[0])
        put_px(img, 8, y, white[5])
        put_px(img, 9, y, concrete[6])
        put_px(img, 22, y, concrete[4])
        put_px(img, 23, y, concrete[2])
        put_px(img, 24, y, concrete[0])

    for x in range(10, 22):
        put_px(img, x, 38, concrete[6] if x < 16 else concrete[5])
        put_px(img, x, 39, concrete[3])  # Recessed top shadow bevel
        put_px(img, x, 42, white[6] if x < 18 else white[5])  # Recessed bottom lit bevel

    for y in range(39, 43):
        put_px(img, 10, y, concrete[3])  # Recessed left shadow bevel
        if y >= 40:
            put_px(img, 21, y, white[5])  # Recessed right lit bevel
    put_px(img, 10, 39, concrete[2])

    for y in range(40, 42):
        for x in range(11, 21):
            if x < 15:
                put_px(img, x, y, white[5])
            elif x < 18:
                put_px(img, x, y, concrete[6])
            else:
                put_px(img, x, y, concrete[5])

    # Flared stone foot plinth (y=43..45)
    put_px(img, 6, 43, concrete[0])
    put_px(img, 25, 43, concrete[0])
    for x in range(7, 25):
        if x < 15:
            put_px(img, x, 43, white[6])
        elif x < 20:
            put_px(img, x, 43, white[5])
        else:
            put_px(img, x, 43, concrete[5])

    put_px(img, 6, 44, concrete[0])
    put_px(img, 25, 44, concrete[0])
    for x in range(7, 25):
        if x < 14:
            put_px(img, x, 44, concrete[5])
        elif x < 19:
            put_px(img, x, 44, concrete[4])
        else:
            put_px(img, x, 44, concrete[2])

    draw.line([(6, 45), (25, 45)], fill=concrete[0])

    # 5. Crown of five pointed green shoots at top of shrub (3/4 rosette arrangement)
    for x in range(11, 21):
        put_px(img, x, 14, foliage[0])
        put_px(img, x, 15, foliage[1])

    # Back-left (shoot 2) and back-right (shoot 4)
    draw_shoot(img, 13.5, 13.5, 10.5, 7.0, 8.0, 2.0, 2.15, green, lit_bias=0)
    draw_shoot(img, 17.5, 13.5, 20.5, 7.0, 23.0, 2.0, 2.15, green, lit_bias=-1)
    # Center tallest royal shoot (shoot 3)
    draw_shoot(img, 15.5, 13.8, 15.3, 6.8, 15.5, 1.0, 2.35, green, lit_bias=1)
    # Front-left (shoot 1) and front-right (shoot 5) arching shoots
    draw_shoot(img, 12.8, 14.2, 7.5, 10.2, 3.0, 8.0, 2.15, green, lit_bias=1)
    draw_shoot(img, 18.2, 14.2, 23.5, 10.2, 28.0, 8.0, 2.15, green, lit_bias=-1)

    # Clean rosette base tuck so the 5 shoots nest convincingly into top plane
    for x in range(12, 20):
        put_px(img, x, 15, green[0])
    put_px(img, 14, 14, green[3])
    put_px(img, 15, 14, green[4])
    put_px(img, 16, 14, green[3])
    put_px(img, 17, 14, green[2])

    return img


def make_court_ribbon_chair():
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    gold = PAL["yellow"]
    velvet = PAL["blue"]

    # 1. Soft opaque contact shadow under the 4 chair legs and apron
    for y in range(26, 31):
        for x in range(4, 28):
            d_mid = ((x - 15.5) / 11.2) ** 2 + ((y - 28.2) / 2.2) ** 2
            d_lf = ((x - 6.0) / 3.2) ** 2 + ((y - 29.0) / 1.6) ** 2
            d_rf = ((x - 25.0) / 3.2) ** 2 + ((y - 29.0) / 1.6) ** 2
            if d_lf <= 1.0 or d_rf <= 1.0:
                put_px(img, x, y, asphalt[0] if (d_lf < 0.45 or d_rf < 0.45) else asphalt[1])
            elif d_mid <= 1.0 and y >= 27:
                put_px(img, x, y, asphalt[1])

    # 2. Back gilded legs (inset for 3/4 depth)
    for y in range(23, 27):
        put_px(img, 8, y, gold[0])
        put_px(img, 9, y, gold[2] if y < 26 else gold[1])
        put_px(img, 10, y, gold[0])

        put_px(img, 21, y, gold[0])
        put_px(img, 22, y, gold[1])
        put_px(img, 23, y, gold[0])
    put_px(img, 9, 27, gold[0])
    put_px(img, 22, 27, gold[0])

    # 3. Backrest gilded support posts & single broad carved ribbon bow
    # Lower side stiles behind seat cushion
    for y in range(10, 14):
        put_px(img, 8, y, gold[0])
        put_px(img, 9, y, gold[3])
        put_px(img, 10, y, gold[0])

        put_px(img, 21, y, gold[0])
        put_px(img, 22, y, gold[2])
        put_px(img, 23, y, gold[0])

    # Center carved splat beneath bow knot
    for y in range(10, 14):
        put_px(img, 13, y, gold[0])
        put_px(img, 14, y, gold[3])
        put_px(img, 15, y, gold[3])
        put_px(img, 16, y, gold[2])
        put_px(img, 17, y, gold[1])
        put_px(img, 18, y, gold[0])

    # Left and Right broad carved bow loops with TWO OPEN LOOPS (transparent interiors)
    left_loop_outer = set()
    right_loop_outer = set()
    left_hole = set()
    right_hole = set()

    row_spans = {
        2: (6, 11),
        3: (4, 12),
        4: (3, 13),
        5: (3, 13),
        6: (3, 13),
        7: (3, 13),
        8: (3, 13),
        9: (4, 13),
        10: (5, 12),
        11: (6, 11),
    }
    hole_spans = {
        5: (7, 10),
        6: (6, 11),
        7: (6, 11),
        8: (7, 10),
    }

    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            left_loop_outer.add((x, y))
            right_loop_outer.add((31 - x, y))

    for y, (hx0, hx1) in hole_spans.items():
        for x in range(hx0, hx1 + 1):
            left_hole.add((x, y))
            right_hole.add((31 - x, y))

    left_loop = left_loop_outer - left_hole
    right_loop = right_loop_outer - right_hole

    for (x, y) in left_loop:
        is_edge = any((nx, ny) not in left_loop for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, gold[0])
        else:
            if y == 3:
                c = gold[5] if x <= 9 else gold[4]  # Bright 3/4 top plane of broad ribbon loop
            elif x <= 5:
                c = gold[5] if y <= 6 else gold[4]
            elif y >= 9:
                c = gold[4] if x <= 8 else gold[3]
            else:
                c = gold[3]
            put_px(img, x, y, c)

    for (x, y) in right_loop:
        is_edge = any((nx, ny) not in right_loop for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, gold[0])
        else:
            if y == 3:
                c = gold[4] if x <= 23 else gold[3]  # 3/4 top plane of right ribbon loop
            elif x >= 26:
                c = gold[3] if y <= 6 else gold[2]
            elif y >= 9:
                c = gold[3] if x <= 22 else gold[2]
            else:
                c = gold[2]
            put_px(img, x, y, c)

    # Center broad carved ribbon knot (x=13..18, y=4..10)
    fill_rect(img, 13, 4, 18, 10, gold[0])
    # Top plane of knot
    put_px(img, 14, 5, gold[5])
    put_px(img, 15, 5, gold[5])
    put_px(img, 16, 5, gold[4])
    put_px(img, 17, 5, gold[4])
    # Front curved gather of knot
    for y in range(6, 10):
        put_px(img, 14, y, gold[4])
        put_px(img, 15, y, gold[3] if y != 7 else gold[2])
        put_px(img, 16, y, gold[3] if y != 7 else gold[1])
        put_px(img, 17, y, gold[2])

    # 4. Blue velvet seat (clearly visible 3/4 top cushion plane + plush front roll)
    fill_rect(img, 7, 13, 24, 22, velvet[0])
    # Top plane (y=14..19, x=8..23)
    for y in range(14, 20):
        for x in range(8, 24):
            if y == 14:
                c = velvet[3] if x < 16 else velvet[2]
            elif x <= 14 and y <= 17:
                c = velvet[4]
            elif x >= 20:
                c = velvet[2]
            else:
                c = velvet[3]
            put_px(img, x, y, c)

    # Plush velvet top-left sheen & two subtle tufted dimples
    for x in range(10, 14):
        put_px(img, x, 15, velvet[5])
    put_px(img, 9, 16, velvet[5])
    put_px(img, 10, 16, velvet[5])
    put_px(img, 12, 17, velvet[1])
    put_px(img, 13, 17, velvet[4])
    put_px(img, 19, 17, velvet[1])
    put_px(img, 20, 17, velvet[3])

    # Front rounded roll & shaded front cushion face (y=20..21)
    for x in range(8, 24):
        if x < 14:
            put_px(img, x, 20, velvet[4])
            put_px(img, x, 21, velvet[2])
        elif x < 19:
            put_px(img, x, 20, velvet[3])
            put_px(img, x, 21, velvet[1])
        else:
            put_px(img, x, 20, velvet[2])
            put_px(img, x, 21, velvet[1])

    # 5. Carved gilded seat apron & front cabriole legs
    fill_rect(img, 6, 22, 25, 24, gold[0])
    for x in range(7, 25):
        if 14 <= x <= 17:
            put_px(img, x, 23, gold[5] if x <= 15 else gold[4])
        elif x < 14:
            put_px(img, x, 23, gold[4])
        elif x < 20:
            put_px(img, x, 23, gold[3])
        else:
            put_px(img, x, 23, gold[2])
    # Center apron scalloped drop ornament
    fill_rect(img, 13, 24, 18, 25, gold[0])
    put_px(img, 14, 24, gold[4])
    put_px(img, 15, 24, gold[5])
    put_px(img, 16, 24, gold[3])
    put_px(img, 17, 24, gold[2])

    # Front-left cabriole leg (x=4..7, y=22..29)
    fl_leg = [
        (22, 5, 7, [gold[4]]),
        (23, 4, 7, [gold[5], gold[4]]),
        (24, 4, 7, [gold[5], gold[3]]),
        (25, 4, 7, [gold[4], gold[3]]),
        (26, 5, 7, [gold[4]]),
        (27, 5, 7, [gold[3]]),
        (28, 4, 7, [gold[5], gold[3]]),
    ]
    for y, x0, x1, inner in fl_leg:
        put_px(img, x0, y, gold[0])
        put_px(img, x1, y, gold[0])
        for idx, cx in enumerate(range(x0 + 1, x1)):
            put_px(img, cx, y, inner[min(idx, len(inner) - 1)])
    fill_rect(img, 4, 29, 7, 29, gold[0])

    # Front-right cabriole leg (x=24..27, y=22..29)
    fr_leg = [
        (22, 24, 26, [gold[2]]),
        (23, 24, 27, [gold[3], gold[2]]),
        (24, 24, 27, [gold[3], gold[2]]),
        (25, 24, 27, [gold[3], gold[1]]),
        (26, 24, 26, [gold[2]]),
        (27, 24, 26, [gold[2]]),
        (28, 24, 27, [gold[3], gold[2]]),
    ]
    for y, x0, x1, inner in fr_leg:
        put_px(img, x0, y, gold[0])
        put_px(img, x1, y, gold[0])
        for idx, cx in enumerate(range(x0 + 1, x1)):
            put_px(img, cx, y, inner[min(idx, len(inner) - 1)])
    fill_rect(img, 24, 29, 27, 29, gold[0])

    # Arm front vertical gilded supports (under ribbon tail scrolls)
    for y in range(19, 23):
        put_px(img, 5, y, gold[0])
        put_px(img, 6, y, gold[3])
        put_px(img, 7, y, gold[0])

        put_px(img, 24, y, gold[0])
        put_px(img, 25, y, gold[2])
        put_px(img, 26, y, gold[0])

    # 6. Two broad ribbon tails curving from bow knot down and forward into the arms
    # Left ribbon tail sweep: emerges from knot (11..13, 9..11) -> curves forward along x=3..7, y=12..18 -> V-notched ribbon end at x=2..6, y=18..21
    left_tail_rows = [
        (9, 10, 13, [gold[4], gold[3]]),
        (10, 8, 12, [gold[4], gold[4], gold[3]]),
        (11, 6, 11, [gold[5], gold[4], gold[4], gold[3]]),
        (12, 4, 9, [gold[5], gold[5], gold[4], gold[3]]),
        (13, 3, 7, [gold[5], gold[4], gold[4]]),
        (14, 3, 7, [gold[5], gold[5], gold[4]]),
        (15, 3, 7, [gold[4], gold[4], gold[3]]),
        (16, 3, 7, [gold[5], gold[4], gold[4]]),
        (17, 2, 7, [gold[5], gold[5], gold[4], gold[3]]),
        (18, 2, 6, [gold[5], gold[4], gold[3]]),
        (19, 2, 6, [gold[4], gold[3], gold[3]]),
    ]
    for y, x0, x1, inner in left_tail_rows:
        put_px(img, x0, y, gold[0])
        put_px(img, x1, y, gold[0])
        for idx, cx in enumerate(range(x0 + 1, x1)):
            put_px(img, cx, y, inner[min(idx, len(inner) - 1)])

    # Forked V-notched ribbon tail end on left arm front
    put_px(img, 2, 20, gold[0])
    put_px(img, 3, 20, gold[4])
    put_px(img, 4, 20, gold[0])
    put_px(img, 5, 20, gold[3])
    put_px(img, 6, 20, gold[0])
    put_px(img, 2, 21, gold[0])
    put_px(img, 3, 21, gold[0])
    put_px(img, 5, 21, gold[0])
    put_px(img, 6, 21, gold[0])

    # Right ribbon tail sweep: emerges from knot -> curves forward into right arm -> V-notched tail end
    for y, x0, x1, inner in left_tail_rows:
        rx0 = 31 - x1
        rx1 = 31 - x0
        put_px(img, rx0, y, gold[0])
        put_px(img, rx1, y, gold[0])
        r_inner = [gold[max(1, gold.index(c) - 1)] for c in reversed(inner)]
        for idx, cx in enumerate(range(rx0 + 1, rx1)):
            put_px(img, cx, y, r_inner[min(idx, len(r_inner) - 1)])

    put_px(img, 25, 20, gold[0])
    put_px(img, 26, 20, gold[3])
    put_px(img, 27, 20, gold[0])
    put_px(img, 28, 20, gold[2])
    put_px(img, 29, 20, gold[0])
    put_px(img, 25, 21, gold[0])
    put_px(img, 26, 21, gold[0])
    put_px(img, 28, 21, gold[0])
    put_px(img, 29, 21, gold[0])

    return img


def make_royal_sugar_swan_statue():
    random.seed(303)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asphalt = PAL["asphalt"]
    silver = PAL["steel"]
    sugar = PAL["white"]

    # 1. Soft opaque contact shadow on floor under low silver platter stand
    for y in range(26, 31):
        for x in range(3, 29):
            d_foot = ((x - 15.5) / 9.2) ** 2 + ((y - 29.0) / 1.9) ** 2
            d_tray = ((x - 15.5) / 13.0) ** 2 + ((y - 27.0) / 2.2) ** 2
            if d_foot <= 1.0:
                put_px(img, x, y, asphalt[0] if d_foot < 0.52 else asphalt[1])
            elif d_tray <= 1.0 and y >= 27:
                put_px(img, x, y, asphalt[1])

    # 2. Low silver platter stand (flared pedestal foot + wide 3/4 oval silver tray)
    # Flared pedestal foot (y=27..29, x=8..23)
    put_px(img, 9, 27, silver[0])
    put_px(img, 22, 27, silver[0])
    for x in range(10, 22):
        if x < 14:
            put_px(img, x, 27, silver[5])
        elif x < 18:
            put_px(img, x, 27, silver[3])
        else:
            put_px(img, x, 27, silver[1])

    put_px(img, 8, 28, silver[0])
    put_px(img, 23, 28, silver[0])
    for x in range(9, 23):
        if x < 13:
            put_px(img, x, 28, silver[6])
        elif x < 16:
            put_px(img, x, 28, silver[5])
        elif x < 19:
            put_px(img, x, 28, silver[3])
        else:
            put_px(img, x, 28, silver[2])
    fill_rect(img, 8, 29, 23, 29, silver[0])

    # Wide oval silver platter tray in 3/4 top-down view (x=2..29, y=19..27)
    tray_top = set()
    tray_full = set()
    cx_t, cy_t = 15.5, 22.8
    rx_t, ry_t = 13.6, 3.8
    for y in range(18, 28):
        for x in range(1, 31):
            d_top = ((x - cx_t) / rx_t) ** 2 + ((y - cy_t) / ry_t) ** 2
            d_low = ((x - cx_t) / rx_t) ** 2 + ((y - (cy_t + 1.25)) / ry_t) ** 2
            if d_top <= 1.0:
                tray_top.add((x, y))
                tray_full.add((x, y))
            elif y > cy_t and d_low <= 1.0:
                tray_full.add((x, y))

    for (x, y) in tray_full:
        is_outer = any((nx, ny) not in tray_full for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_outer:
            put_px(img, x, y, silver[0])
            continue
        if (x, y) not in tray_top:
            # Front beaded vertical silver lip
            if (x % 2 == 0) and x < 20:
                put_px(img, x, y, silver[6] if x < 14 else silver[5])
            else:
                put_px(img, x, y, silver[4] if x < 17 else silver[2])
        else:
            d_top = ((x - cx_t) / rx_t) ** 2 + ((y - cy_t) / ry_t) ** 2
            if d_top > 0.72:
                # Raised silver platter rim
                put_px(img, x, y, silver[6] if (x + y < 38) else silver[4])
            else:
                # Inner dish floor with cast shadow under sugar plinth & diagonal metallic sheen
                if 6 <= x <= 25 and 21 <= y <= 25:
                    put_px(img, x, y, silver[1] if x >= 14 else silver[2])
                else:
                    band = (x + y * 2) % 7
                    if x < 10 or band in (0, 1):
                        put_px(img, x, y, silver[5])
                    elif band == 2:
                        put_px(img, x, y, silver[6])
                    else:
                        put_px(img, x, y, silver[4] if x < 20 else silver[3])

    # 3. Stepped white sugar base visible at the front (2 distinct architectural sugar tiers)
    # Tier 1 (lower wider sugar step: x=6..25, y=20..24)
    fill_rect(img, 6, 21, 25, 23, sugar[0])
    fill_rect(img, 7, 20, 24, 24, sugar[0])
    # Tier 1 top horizontal tread (visible across front at y=21 and sides x=7..8, 23..24)
    for x in range(7, 25):
        put_px(img, x, 21, sugar[6] if x < 18 else sugar[5])
    # Tier 1 front vertical riser (y=22..23)
    for y in range(22, 24):
        for x in range(7, 25):
            if x < 14:
                put_px(img, x, y, sugar[4])
            elif x < 20:
                put_px(img, x, y, sugar[3])
            else:
                put_px(img, x, y, sugar[2])

    # Tier 2 (upper inset sugar step: x=8..23, y=17..20)
    fill_rect(img, 8, 18, 23, 20, sugar[0])
    # Tier 2 top horizontal tread (y=18)
    for x in range(9, 23):
        put_px(img, x, 18, sugar[6] if x < 17 else sugar[5])
    # Tier 2 front vertical riser (y=19)
    for x in range(9, 23):
        if x < 14:
            put_px(img, x, 19, sugar[4])
        elif x < 19:
            put_px(img, x, 19, sugar[3])
        else:
            put_px(img, x, 19, sugar[2])
    # Crisp step-corner crease at y=20 right above Tier 1's bright sugar[6] front tread
    for x in range(9, 23):
        put_px(img, x, 20, sugar[1] if x < 16 else sugar[0])

    # 4. White sugar swan statue: body, upswept tail, far wing, near ridged wing, and curled neck
    # Far (back) folded wing peeking in 3/4 view (x=18..25, y=7..10)
    far_wing = [
        (7, 19, 23),
        (8, 17, 25),
        (9, 16, 25),
        (10, 16, 24),
    ]
    fw_mask = set()
    for y, x0, x1 in far_wing:
        for x in range(x0, x1 + 1):
            fw_mask.add((x, y))
    for (x, y) in fw_mask:
        if any((nx, ny) not in fw_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))):
            put_px(img, x, y, sugar[0])
        else:
            put_px(img, x, y, sugar[5] if y == 8 else sugar[3])

    # Swan plump lower body, breast (left), and upswept sculpted tail (right)
    body_rows = {
        10: (25, 27),
        11: (23, 28),
        12: (8, 27),
        13: (7, 26),
        14: (7, 25),
        15: (8, 24),
        16: (8, 23),
        17: (9, 22),
    }
    body_mask = set()
    for y, (x0, x1) in body_rows.items():
        for x in range(x0, x1 + 1):
            body_mask.add((x, y))

    for (x, y) in body_mask:
        is_edge = any((nx, ny) not in body_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, sugar[0])
        else:
            if x <= 11:
                c = sugar[6] if y <= 14 else sugar[4]
            elif x >= 23:
                c = sugar[5] if y <= 12 else sugar[3]
            elif y >= 16:
                c = sugar[2]
            else:
                c = sugar[4]
            put_px(img, x, y, c)

    # Near (front) folded wing with THREE distinct sculpted feather ridges (x=11..26, y=9..16)
    wing_rows = {
        9: (14, 22),
        10: (12, 25),
        11: (11, 26),
        12: (11, 26),
        13: (11, 25),
        14: (11, 24),
        15: (12, 23),
        16: (13, 21),
    }
    wing_mask = set()
    for y, (x0, x1) in wing_rows.items():
        for x in range(x0, x1 + 1):
            wing_mask.add((x, y))

    for (x, y) in wing_mask:
        is_edge = any((nx, ny) not in wing_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            # Soften front-shoulder join slightly into breast while keeping crisp lower/upper wing outline
            if x == 11 and 12 <= y <= 14:
                put_px(img, x, y, sugar[2])
            else:
                put_px(img, x, y, sugar[0])
        else:
            # Three sculpted horizontal/arched sugar ridges across folded wing
            if y == 10:
                c = sugar[6]  # Ridge 1 bright crest
            elif y == 11:
                c = sugar[2] if x < 20 else sugar[1]  # Ridge 1 carved shadow groove
            elif y == 12:
                c = sugar[6] if x < 19 else sugar[5]  # Ridge 2 bright crest
            elif y == 13:
                c = sugar[2] if x < 18 else sugar[1]  # Ridge 2 carved shadow groove
            elif y == 14:
                c = sugar[5] if x < 18 else sugar[4]  # Ridge 3 bright crest
            else:
                c = sugar[2]  # Lower wing shadow above body
            put_px(img, x, y, c)

    # Long graceful sugar neck rising from left breast and curling back OVER the ridged folded wings
    neck_mask = set()
    neck_segments = [
        # Rising chest -> proud front neck curve
        (12, 7, 10),
        (11, 6, 9),
        (10, 5, 8),
        (9, 5, 8),
        (8, 4, 7),
        (7, 4, 7),
        (6, 4, 7),
        (5, 5, 8),
        (4, 5, 9),
        # High overarching curl across top
        (3, 6, 15),
        (2, 7, 15),
        (1, 8, 14),
        # Curled swan head poised right over the ridged folded wings (leaving x=8..12, y=5..10 open!)
        (4, 12, 16),
        (5, 12, 17),
        (6, 13, 18),
        (7, 15, 18),
    ]
    for y, x0, x1 in neck_segments:
        for x in range(x0, x1 + 1):
            neck_mask.add((x, y))

    # Trim exact corners for silky pixel-art curve & tapered swan bill over the wings
    for pt in [(8, 1), (14, 1), (4, 8), (12, 5), (13, 6), (15, 7), (18, 7)]:
        neck_mask.discard(pt)
    neck_mask.add((18, 6))  # Sharp tapered beak tip outline pixel

    for (x, y) in neck_mask:
        # Seamless join into breast at y=12, x=8..9
        if y == 12 and 8 <= x <= 9:
            put_px(img, x, y, sugar[6] if x == 8 else sugar[5])
            continue
        is_edge = any((nx, ny) not in neck_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put_px(img, x, y, sugar[0])
        else:
            if y <= 2:
                c = sugar[6]
            elif x <= 6:
                c = sugar[6]
            elif x >= 16:
                c = sugar[3]  # Sculpted sugar bill
            elif y == 3 and x >= 11:
                c = sugar[6]
            else:
                c = sugar[5] if x < 14 else sugar[4]
            put_px(img, x, y, c)

    # Sculpted sugar swan eye indentation & forehead highlight on head (poised over folded wings)
    put_px(img, 14, 3, sugar[6])
    put_px(img, 15, 4, sugar[0])  # Eye
    put_px(img, 16, 5, sugar[4])  # Upper bill bridge
    put_px(img, 17, 6, sugar[3])  # Tapered bill core

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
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
                    f"{sprite_id}: unauthorized color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-royal-pineapple-topiary", (32, 48), make_royal_pineapple_topiary()),
        ("fa-court-ribbon-chair", (32, 32), make_court_ribbon_chair()),
        ("fa-royal-sugar-swan-statue", (32, 32), make_royal_sugar_swan_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()