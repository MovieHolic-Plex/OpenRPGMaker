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


C = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE.items()}
ALLOWED_RGB = {(r, g, b) for ramp in C.values() for (r, g, b, _) in ramp}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def fill_rect(draw, x0, y0, x1, y1, col):
    draw.rectangle([x0, y0, x1, y1], fill=col)


def draw_sun_cooker():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    wood = C["wood"]
    yel = C["yellow"]
    ora = C["orange"]
    crm = C["cream"]
    stl = C["steel"]
    kur = C["kuro"]
    ink = C["ink"]
    soil = C["soil"]

    # 1. Soft opaque contact shadow under the wooden stand
    for y in range(27, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.8
            dy = (y - 28.6) / 2.0
            d = dx * dx + dy * dy
            if d <= 1.0:
                px(img, x, y, ink[0] if d < 0.58 else soil[0])

    # 2. Wooden stand in 3/4 top-down perspective
    fill_rect(draw, 7, 25, 24, 28, wood[0])
    fill_rect(draw, 7, 26, 24, 26, wood[5])
    px(img, 9, 26, wood[6])
    px(img, 10, 26, wood[6])
    px(img, 18, 26, wood[4])
    fill_rect(draw, 7, 27, 18, 27, wood[3])
    fill_rect(draw, 19, 27, 24, 27, wood[2])

    # Diagonal wooden corner braces under reflector bowl
    for step in range(4):
        px(img, 6 + step, 22 + step, wood[0])
        px(img, 7 + step, 22 + step, wood[4])
        px(img, 8 + step, 22 + step, wood[0])
        px(img, 25 - step, 22 + step, wood[0])
        px(img, 24 - step, 22 + step, wood[2])
        px(img, 23 - step, 22 + step, wood[0])

    # Left 3/4 wooden skid foot
    fill_rect(draw, 2, 24, 7, 29, wood[0])
    fill_rect(draw, 3, 25, 6, 26, wood[5])
    fill_rect(draw, 3, 25, 4, 25, wood[6])
    fill_rect(draw, 3, 27, 5, 28, wood[3])
    fill_rect(draw, 6, 27, 6, 28, wood[2])

    # Right 3/4 wooden skid foot
    fill_rect(draw, 24, 24, 29, 29, wood[0])
    fill_rect(draw, 25, 25, 28, 26, wood[4])
    px(img, 25, 25, wood[5])
    fill_rect(draw, 25, 27, 27, 28, wood[2])
    fill_rect(draw, 28, 27, 28, 28, wood[1])

    # Left & right vertical wooden support posts
    fill_rect(draw, 3, 14, 6, 25, wood[0])
    fill_rect(draw, 4, 15, 5, 15, wood[6])
    fill_rect(draw, 4, 16, 4, 25, wood[5])
    fill_rect(draw, 5, 16, 5, 25, wood[3])

    fill_rect(draw, 25, 14, 28, 25, wood[0])
    fill_rect(draw, 26, 15, 27, 15, wood[5])
    fill_rect(draw, 26, 16, 26, 25, wood[3])
    fill_rect(draw, 27, 16, 27, 25, wood[1])

    # 3. Shallow bowl-shaped polished brass reflector dish
    cx, cy_ext = 15.5, 16.0
    rx_ext, ry_ext = 10.2, 8.3
    for y in range(16, 25):
        for x in range(5, 27):
            nx = (x - cx) / rx_ext
            ny = (y - cy_ext) / ry_ext
            if nx * nx + ny * ny <= 1.0:
                is_edge = any(
                    ((x + ox - cx) / rx_ext) ** 2 + ((y + oy - cy_ext) / ry_ext) ** 2 > 1.0
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_edge:
                    px(img, x, y, yel[0])
                else:
                    sv = nx * 0.7 + ny * 0.45
                    if sv < -0.28:
                        col = yel[4]
                    elif sv < -0.04:
                        col = yel[3]
                    elif sv < 0.20:
                        col = ora[3] if y >= 21 else yel[2]
                    elif sv < 0.45:
                        col = yel[2] if y < 22 else ora[2]
                    else:
                        col = yel[1]
                    px(img, x, y, col)

    # Steel pivot pins holding dish to wooden posts
    px(img, 4, 16, stl[2])
    px(img, 5, 16, stl[5])
    px(img, 26, 16, stl[4])
    px(img, 27, 16, stl[1])

    # Tilted open concave dish interior: bright and plain, no dark circle in middle
    cy_top = 15.6
    rx_top, ry_top = 10.2, 4.7
    rx_in, ry_in = 9.0, 3.6
    for y in range(10, 22):
        for x in range(5, 27):
            nx = (x - cx) / rx_top
            ny = (y - cy_top) / ry_top
            if nx * nx + ny * ny <= 1.0:
                inx = (x - cx) / rx_in
                iny = (y - cy_top) / ry_in
                di = inx * inx + iny * iny
                if di > 1.0:
                    is_outer = any(
                        ((x + ox - cx) / rx_top) ** 2 + ((y + oy - cy_top) / ry_top) ** 2 > 1.0
                        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                    )
                    if is_outer:
                        px(img, x, y, yel[0] if (y <= 16 or x >= 23 or x <= 6) else yel[1])
                    else:
                        px(img, x, y, crm[6] if (nx + ny > 0.1) else yel[5])
                else:
                    wall = (inx < -0.35 or iny < -0.45) and di > 0.58
                    band = x * 0.65 + y
                    if wall:
                        col = yel[3]
                    elif 21.0 <= band <= 23.4 or 26.0 <= band <= 27.4:
                        col = crm[6]
                    elif 19.3 <= band < 21.0 or 23.4 < band <= 25.0:
                        col = crm[5]
                    elif inx + iny > 0.15:
                        col = yel[5]
                    else:
                        col = yel[4]
                    px(img, x, y, col)

    # 4. Steel support arm rising from right post to hold pot over the dish
    fill_rect(draw, 25, 12, 28, 15, stl[0])
    fill_rect(draw, 26, 13, 27, 14, stl[3])
    px(img, 26, 13, stl[5])
    fill_rect(draw, 25, 5, 27, 12, stl[0])
    fill_rect(draw, 26, 6, 26, 12, stl[4])
    px(img, 26, 6, stl[5])
    px(img, 26, 7, stl[5])
    fill_rect(draw, 18, 5, 26, 7, stl[0])
    fill_rect(draw, 18, 6, 25, 6, stl[5])
    px(img, 20, 6, stl[6])
    px(img, 21, 6, stl[6])

    # 5. Small black cooking pot held on the overhead arm
    px(img, 9, 5, kur[0])
    px(img, 10, 5, kur[3])
    px(img, 9, 6, kur[3])
    px(img, 9, 7, kur[0])
    px(img, 10, 7, kur[0])
    px(img, 19, 5, stl[0])
    px(img, 19, 6, stl[4])
    px(img, 19, 7, stl[0])

    fill_rect(draw, 11, 5, 18, 9, kur[0])
    fill_rect(draw, 12, 10, 17, 10, kur[0])
    for y in range(6, 10):
        px(img, 12, y, kur[4] if y < 9 else kur[3])
        px(img, 13, y, kur[3] if y < 9 else kur[2])
        px(img, 14, y, kur[2])
        px(img, 15, y, kur[2] if y < 8 else kur[1])
        px(img, 16, y, kur[1])
        px(img, 17, y, kur[1] if y < 8 else kur[0])

    for x_i, c_i in ((11, 2), (12, 6), (13, 5), (14, 4), (15, 4), (16, 3), (17, 2), (18, 1)):
        px(img, x_i, 6, stl[c_i])

    # 3/4 top-down pot lid and knob
    fill_rect(draw, 12, 3, 17, 3, kur[0])
    px(img, 11, 4, kur[0])
    px(img, 18, 4, kur[0])
    for x_i, c_i in ((12, 5), (13, 5), (14, 4), (15, 3), (16, 3), (17, 2)):
        px(img, x_i, 4, kur[c_i])
    px(img, 11, 5, kur[0])
    px(img, 18, 5, kur[0])
    for x_i, c_i in ((12, 3), (13, 2), (14, 1), (15, 1), (16, 1), (17, 0)):
        px(img, x_i, 5, kur[c_i])
    px(img, 14, 2, kur[0])
    px(img, 15, 2, kur[0])
    px(img, 14, 3, kur[5])
    px(img, 15, 3, kur[2])

    return img


def draw_oud():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    tile = C["tile"]
    teal = C["teal"]
    brk = C["brick"]
    stw = C["straw"]
    crm = C["cream"]
    wood = C["wood"]
    ced = C["cedar"]
    dwd = C["darkwood"]
    fwd = C["floorwood"]
    ora = C["orange"]
    ink = C["ink"]
    soil = C["soil"]

    random.seed(42)

    # 1. Woven desert rug in 3/4 top-down perspective
    fill_rect(draw, 3, 45, 29, 45, ink[0])
    fill_rect(draw, 29, 6, 30, 44, soil[0])
    px(img, 30, 44, ink[0])
    px(img, 29, 45, ink[0])

    # Knotted woven fringes at top and bottom ends
    for x in range(4, 28):
        if x % 2 == 0:
            px(img, x, 2, stw[2])
            px(img, x, 3, crm[5])
            px(img, x, 44, stw[2])
            px(img, x, 45, stw[0])
        else:
            px(img, x, 3, stw[3])
            px(img, x, 44, stw[1])

    # Rug main body & 1px front woven fabric thickness
    fill_rect(draw, 2, 4, 29, 43, brk[0])
    for x in range(3, 29):
        px(img, x, 43, brk[1] if x < 22 else brk[0])

    # Terracotta outer border
    for y in range(5, 43):
        for x in range(3, 29):
            lit = x < 16 and y < 24
            col = brk[4] if (x <= 4 or y <= 6) else (brk[3] if lit else brk[2])
            if x >= 27 or y >= 41:
                col = brk[2] if (x + y < 66) else brk[1]
            px(img, x, y, col)

    for y in range(6, 42, 4):
        px(img, 3, y, stw[3])
        px(img, 28, y, stw[2])
    for x in range(6, 27, 4):
        px(img, x, 5, stw[4])
        px(img, x, 41, stw[2])

    # Straw inner guard trim
    fill_rect(draw, 4, 7, 27, 40, stw[2])
    for x in range(4, 27):
        px(img, x, 7, stw[4] if x < 20 else stw[3])
    for y in range(7, 40):
        px(img, 4, y, stw[4] if y < 28 else stw[3])

    # Cool slate-blue woven rug field contrasting with warm amber oud
    for y in range(8, 40):
        for x in range(5, 27):
            base = tile[4] if (x + y < 44) else tile[3]
            dx = abs(x - 15.5)
            dy = abs(y - 23.5)
            md = dx + dy * 0.65
            if abs(md - 9.0) < 0.55 or abs(md - 4.8) < 0.5:
                col = teal[2] if (x + y > 42) else teal[3]
            elif (x + y) % 4 == 0:
                col = tile[3] if base == tile[4] else tile[2]
            else:
                col = base
            px(img, x, y, col)

    # 2. Oud lying on its side diagonally on the rug
    tx, ty = 7.5, 36.5
    ux, uy = 1.0 / math.sqrt(5.0), -2.0 / math.sqrt(5.0)
    nx, ny = 2.0 / math.sqrt(5.0), 1.0 / math.sqrt(5.0)
    body_len = 17.89

    def pear_profile(t):
        if t < 0.0 or t > 1.0:
            return 0.0
        return (t ** 0.42) * ((1.0 - t) ** 0.88) * 2.26 + 0.18 * (t ** 1.8)

    # Opaque contact shadow on rug beneath bowl & sharply bent pegbox
    for y in range(10, 42):
        for x in range(5, 27):
            rx_p, ry_p = x - tx, y - ty
            s = rx_p * ux + ry_p * uy
            v = rx_p * nx + ry_p * ny
            t = (s + 1.2) / (body_len + 1.2)
            if 0.0 <= t <= 1.02:
                p = pear_profile(min(1.0, t))
                v_bowl = 9.8 * p + 0.6
                if v_bowl - 0.3 <= v <= v_bowl + 2.4 and 5 <= x <= 26 and 8 <= y <= 39:
                    px(img, x, y, tile[0] if v < v_bowl + 1.4 else tile[1])

    for sx, sy in ((22, 16), (23, 16), (24, 16), (23, 17), (24, 17), (25, 17), (24, 18), (25, 18)):
        if 5 <= sx <= 26 and 8 <= sy <= 39:
            px(img, sx, sy, tile[0])

    # 3. Pear-shaped wooden bowl body + tilted top-left soundboard
    body_mask = {}
    for y in range(15, 41):
        for x in range(4, 25):
            rx_p, ry_p = x - tx, y - ty
            s = rx_p * ux + ry_p * uy
            v = rx_p * nx + ry_p * ny
            t = (s + 0.9) / (body_len + 0.9)
            if 0.0 <= t <= 1.0:
                p = pear_profile(t)
                v_top = -5.6 * p - 0.35
                v_rim = 2.0 * p + 0.15
                v_bowl = 9.8 * p + 0.55
                if v_top <= v <= v_bowl:
                    part = "soundboard" if v <= v_rim else "bowl"
                    body_mask[(x, y)] = (part, t, v, v_top, v_rim, v_bowl)

    for (x, y), (part, t, v, v_top, v_rim, v_bowl) in body_mask.items():
        is_outer = any((x + ox, y + oy) not in body_mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_outer:
            if part == "soundboard":
                px(img, x, y, ced[0])
            else:
                px(img, x, y, wood[0] if v > (v_rim + v_bowl) * 0.45 else fwd[0])
            continue

        if part == "soundboard":
            if v > v_rim - 0.95:
                px(img, x, y, fwd[1])
            else:
                sb_pos = (v - v_top) / max(0.1, (v_rim - 0.95 - v_top))
                if sb_pos < 0.32:
                    col = crm[5] if t < 0.65 else ced[6]
                elif sb_pos < 0.72:
                    col = ced[6]
                else:
                    col = ced[5]
                px(img, x, y, col)
        else:
            b = (v - v_rim) / max(0.1, (v_bowl - v_rim))
            if b < 0.22:
                col = fwd[5]
            elif b < 0.46:
                col = ora[4] if 0.22 < t < 0.62 else fwd[4]
            elif b < 0.70:
                col = fwd[3]
            elif b < 0.88:
                col = fwd[2]
            else:
                col = fwd[1]
            if abs(b - 0.27) < 0.065 or abs(b - 0.54) < 0.065 or abs(b - 0.79) < 0.065:
                if col in (fwd[5], ora[4]):
                    col = fwd[3]
                elif col in (fwd[4], fwd[3]):
                    col = fwd[2]
                else:
                    col = fwd[1]
            if t < 0.11 and col in (fwd[5], ora[4], fwd[4]):
                col = fwd[3]
            px(img, x, y, col)

    # 4. Short fretless neck
    jx, jy = 15.5, 20.5
    neck_mask = {}
    for y in range(10, 22):
        for x in range(13, 23):
            rx_p, ry_p = x - jx, y - jy
            s = rx_p * ux + ry_p * uy
            v = rx_p * nx + ry_p * ny
            if -0.6 <= s <= 9.0 and -2.1 <= v <= 2.2:
                neck_mask[(x, y)] = (s, v)

    for (x, y), (s, v) in neck_mask.items():
        is_edge = any(
            (x + ox, y + oy) not in neck_mask and (x + ox, y + oy) not in body_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, dwd[0] if v <= 0.2 else wood[0])
        else:
            if v <= 0.3:
                px(img, x, y, dwd[3] if v < -0.7 else dwd[2])
            else:
                px(img, x, y, fwd[4] if v < 1.2 else fwd[2])

    # 5. Sharply bent-back pegbox angling back/down-right toward the rug
    p0x, p0y = 19.5, 12.2
    p1x, p1y = 25.2, 17.5
    pdx, pdy = p1x - p0x, p1y - p0y
    plen = math.hypot(pdx, pdy)
    pux, puy = pdx / plen, pdy / plen
    pnx, pny = -puy, pux

    pegbox_mask = {}
    for y in range(10, 20):
        for x in range(18, 27):
            rx_p, ry_p = x - p0x, y - p0y
            ps = rx_p * pux + ry_p * puy
            pv = rx_p * pnx + ry_p * pny
            half_t = 1.65 - 0.50 * (ps / plen)
            if -0.4 <= ps <= plen and abs(pv) <= half_t:
                pegbox_mask[(x, y)] = (ps, pv)

    for (x, y), (ps, pv) in pegbox_mask.items():
        is_edge = any(
            (x + ox, y + oy) not in pegbox_mask and (x + ox, y + oy) not in neck_mask
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, wood[0])
        else:
            if abs(pv) < 0.45:
                px(img, x, y, dwd[1])
            elif pv > 0:
                px(img, x, y, fwd[5])
            else:
                px(img, x, y, fwd[3])

    for px_i, py_i, col in (
        (22, 11, crm[5]),
        (24, 13, crm[5]),
        (25, 15, ced[5]),
        (20, 15, ced[5]),
        (22, 17, ced[4]),
    ):
        px(img, px_i, py_i, col)

    px(img, 18, 11, crm[6])
    px(img, 19, 11, crm[6])
    px(img, 19, 12, crm[4])

    # 6. Small off-center rosette sound hole (warm carved filigree, clear of strings & rim)
    rcx = tx + (0.46 * body_len) * ux + (-0.35) * nx
    rcy = ty + (0.46 * body_len) * uy + (-0.35) * ny
    rx0, ry0 = int(round(rcx)), int(round(rcy))
    for oy in (-1, 0, 1):
        for ox in (-1, 0, 1):
            if abs(ox) + abs(oy) <= 1:
                px(img, rx0 + ox, ry0 + oy, ced[1] if (ox == 0 and oy == 0) else ced[2])
            elif ox == -1 and oy == 0:
                px(img, rx0 + ox, ry0 + oy, ced[3])

    # 7. Strings running cleanly along the top plane + oblique darkwood bridge
    s_start, s_end = 4.2, 26.2
    for step in range(int(s_start * 2), int(s_end * 2) + 1):
        s_val = step * 0.5
        frac = (s_val - s_start) / (s_end - s_start)
        v1 = -3.2 + 1.45 * frac
        v2 = -2.1 + 1.30 * frac
        sx1 = int(round(tx + s_val * ux + v1 * nx))
        sy1 = int(round(ty + s_val * uy + v1 * ny))
        px(img, sx1, sy1, crm[6] if step % 3 != 0 else crm[5])

        sx2 = int(round(tx + s_val * ux + v2 * nx))
        sy2 = int(round(ty + s_val * uy + v2 * ny))
        if (sx2, sy2) != (sx1, sy1):
            px(img, sx2, sy2, crm[5] if step % 2 == 0 else stw[4])

    for k in range(-5, 0):
        bx = int(round(tx + 3.6 * ux + (k * 0.65) * nx))
        by = int(round(ty + 3.6 * uy + (k * 0.65) * ny))
        px(img, bx, by, dwd[1])
        px(img, bx + 1, by, dwd[2] if k < -2 else dwd[0])

    return img


def verify_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument in sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-desert-sun-cooker", (32, 32), draw_sun_cooker()),
        ("fa-desert-oud", (32, 48), draw_oud()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()