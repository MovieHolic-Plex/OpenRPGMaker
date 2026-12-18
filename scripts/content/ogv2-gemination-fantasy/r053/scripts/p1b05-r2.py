import sys
import os
import math
import random
import pathlib
from PIL import Image

PALETTE_RAW = {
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


def parse_rgba(code):
    s = code[1:]
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


P = {k: [parse_rgba(c) for c in v] for k, v in PALETTE_RAW.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def set_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((int(x), int(y)), col)


def draw_h(img, x0, x1, y, col):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(int(x0), int(x1) + 1):
        set_px(img, x, y, col)


def draw_v(img, x, y0, y1, col):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(int(y0), int(y1) + 1):
        set_px(img, x, y, col)


def check_sprite(img):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError("invalid alpha value")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError("invalid palette rgb")


def paint_bottle(img, x0):
    DW = P["darkwood"]
    OR = P["orange"]
    YL = P["yellow"]

    neck = [OR[0], OR[4], YL[4], OR[3], OR[2], OR[0]]
    for i, c in enumerate(neck):
        set_px(img, x0 + 2 + i, 13, c)

    sh1 = [OR[0], YL[4], YL[5], YL[4], OR[4], OR[3], OR[2], OR[0]]
    for i, c in enumerate(sh1):
        set_px(img, x0 + 1 + i, 14, c)

    sh2 = [OR[0], OR[4], YL[5], YL[5], YL[4], OR[4], OR[3], OR[2], OR[1], OR[0]]
    for i, c in enumerate(sh2):
        set_px(img, x0 + i, 15, c)

    r16 = [OR[0], OR[4], YL[5], YL[3], YL[4], YL[3], OR[4], OR[3], OR[1], OR[0]]
    r17 = [OR[0], OR[3], YL[4], OR[4], OR[4], OR[3], OR[3], OR[2], OR[1], OR[0]]
    for i, c in enumerate(r16):
        set_px(img, x0 + i, 16, c)
    for i, c in enumerate(r17):
        set_px(img, x0 + i, 17, c)

    r18 = [OR[0], OR[3], YL[4], OR[4], OR[3], OR[3], OR[4], OR[2], OR[1], OR[0]]
    r19 = [OR[0], OR[2], OR[4], OR[3], OR[3], OR[4], YL[3], OR[2], OR[1], OR[0]]
    r20 = [OR[0], OR[2], OR[3], OR[3], OR[4], YL[3], OR[3], OR[2], OR[1], OR[0]]
    r21 = [OR[0], OR[1], OR[2], OR[3], OR[4], OR[3], OR[2], OR[1], OR[1], OR[0]]
    for y, row in [(18, r18), (19, r19), (20, r20), (21, r21)]:
        for i, c in enumerate(row):
            set_px(img, x0 + i, y, c)

    r22 = [OR[0], OR[1], OR[2], OR[3], OR[2], OR[1], OR[1], OR[0]]
    for i, c in enumerate(r22):
        set_px(img, x0 + 1 + i, 22, c)

    set_px(img, x0 + 4, 6, DW[0])
    set_px(img, x0 + 5, 6, DW[0])
    set_px(img, x0 + 4, 7, DW[4])
    set_px(img, x0 + 5, 7, DW[2])

    c8 = [DW[0], DW[4], DW[5], DW[4], DW[2], DW[0]]
    for i, c in enumerate(c8):
        set_px(img, x0 + 2 + i, 8, c)

    c9 = [DW[0], DW[4], DW[5], DW[3], DW[4], DW[2], DW[1], DW[0]]
    c10 = [DW[0], DW[4], DW[2], DW[5], DW[3], DW[4], DW[1], DW[0]]
    c11 = [DW[0], DW[3], DW[5], DW[2], DW[4], DW[1], DW[2], DW[0]]
    for i, c in enumerate(c9):
        set_px(img, x0 + 1 + i, 9, c)
    for i, c in enumerate(c10):
        set_px(img, x0 + 1 + i, 10, c)
    for i, c in enumerate(c11):
        set_px(img, x0 + 1 + i, 11, c)

    c12 = [DW[0], DW[2], DW[3], DW[2], DW[1], DW[0]]
    for i, c in enumerate(c12):
        set_px(img, x0 + 2 + i, 12, c)


def make_cruet_carrier():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = P["wood"]
    DW = P["darkwood"]
    INK = P["ink"]

    draw_h(img, 5, 26, 30, INK[0])
    draw_h(img, 3, 28, 29, INK[0])
    draw_h(img, 6, 25, 29, INK[1])
    draw_h(img, 3, 28, 28, INK[1])

    for y in range(10, 23):
        set_px(img, 14, y, W[0])
        set_px(img, 15, y, W[4] if y < 18 else W[3])
        set_px(img, 16, y, W[2])
        set_px(img, 17, y, W[0])

    branch_rows = [
        (2, [(9, W[0]), (10, W[0]), (21, W[0]), (22, W[0])]),
        (3, [(8, W[0]), (9, W[5]), (10, W[6]), (11, W[0]), (20, W[0]), (21, W[5]), (22, W[4]), (23, W[0])]),
        (4, [(8, W[0]), (9, W[6]), (10, W[4]), (11, W[0]), (20, W[0]), (21, W[5]), (22, W[3]), (23, W[0])]),
        (5, [(9, W[0]), (10, W[5]), (11, W[4]), (12, W[0]), (19, W[0]), (20, W[4]), (21, W[3]), (22, W[0])]),
        (6, [(10, W[0]), (11, W[5]), (12, W[4]), (13, W[0]), (18, W[0]), (19, W[4]), (20, W[3]), (21, W[0])]),
        (7, [(11, W[0]), (12, W[5]), (13, W[4]), (14, W[0]), (17, W[0]), (18, W[4]), (19, W[2]), (20, W[0])]),
        (8, [(12, W[0]), (13, W[5]), (14, W[4]), (15, W[5]), (16, W[3]), (17, W[3]), (18, W[2]), (19, W[0])]),
        (9, [(13, W[0]), (14, W[5]), (15, W[6]), (16, W[4]), (17, W[2]), (18, W[0])]),
    ]
    for y, pts in branch_rows:
        for x, c in pts:
            set_px(img, x, y, c)

    draw_h(img, 4, 27, 17, W[0])
    draw_h(img, 3, 28, 18, W[5])
    set_px(img, 3, 18, W[0])
    set_px(img, 28, 18, W[0])
    draw_h(img, 3, 28, 19, W[4])
    set_px(img, 2, 19, W[0])
    set_px(img, 29, 19, W[0])

    for y in range(19, 24):
        draw_h(img, 4, 13, y, DW[1] if y < 21 else DW[2])
        draw_h(img, 18, 27, y, DW[1] if y < 21 else DW[2])
        draw_h(img, 14, 17, y, W[4] if y == 19 else W[3])

    paint_bottle(img, 4)
    paint_bottle(img, 18)

    for y in range(14, 24):
        set_px(img, 14, y, W[0])
        set_px(img, 15, y, W[5] if y < 21 else W[4])
        set_px(img, 16, y, W[3])
        set_px(img, 17, y, W[0])

    for y in range(20, 25):
        set_px(img, 2, y, W[0])
        set_px(img, 3, y, W[5] if y < 22 else W[4])
        set_px(img, 28, y, W[2])
        set_px(img, 29, y, W[0])

    draw_h(img, 3, 14, 23, W[6])
    draw_h(img, 17, 28, 23, W[5])
    set_px(img, 2, 23, W[0])
    set_px(img, 29, 23, W[0])
    set_px(img, 15, 23, W[6])
    set_px(img, 16, 23, W[5])

    for x in range(2, 30):
        if x in (2, 29):
            c24 = c25 = c26 = W[0]
        elif x < 8:
            c24, c25, c26 = W[5], W[4], W[3]
        elif x < 14:
            c24, c25, c26 = W[4], W[3], W[2]
        elif x in (14, 17):
            c24, c25, c26 = W[3], W[2], W[1]
        elif x in (15, 16):
            c24, c25, c26 = W[5], W[4], W[3]
        elif x < 24:
            c24, c25, c26 = W[4], W[3], W[2]
        else:
            c24, c25, c26 = W[3], W[2], W[1]
        set_px(img, x, 24, c24)
        set_px(img, x, 25, c25)
        set_px(img, x, 26, c26)

    draw_h(img, 5, 12, 25, W[2])
    draw_h(img, 19, 26, 25, W[1])
    draw_h(img, 5, 11, 24, W[6])

    draw_h(img, 3, 28, 27, W[0])
    for x in range(4, 9):
        set_px(img, x, 27, W[3] if x < 7 else W[2])
        set_px(img, x, 28, W[0])
    set_px(img, 3, 27, W[0])
    set_px(img, 9, 27, W[0])

    for x in range(23, 28):
        set_px(img, x, 27, W[2] if x < 26 else W[1])
        set_px(img, x, 28, W[0])
    set_px(img, 22, 27, W[0])
    set_px(img, 28, 27, W[0])

    return img


def paint_stem(img, x0, y_top, y_bot, curl_sign, shade_drop):
    FL = P["foliage"]
    s_out = FL[0]
    s_hi = FL[max(1, 5 - shade_drop)]
    s_mid = FL[max(1, 4 - shade_drop)]
    s_sh = FL[max(1, 2 - shade_drop)]

    for y in range(y_top, y_bot - 2):
        dx = 0
        if y > y_top + 3:
            dx = curl_sign * ((y - (y_top + 3)) // 2)
        cx = x0 + dx
        set_px(img, cx - 2, y, s_out)
        set_px(img, cx - 1, y, s_hi)
        set_px(img, cx, y, s_mid)
        set_px(img, cx + 1, y, s_sh)
        set_px(img, cx + 2, y, s_out)

    tip_x = x0 + curl_sign * 2
    by = y_bot - 2
    if curl_sign == -1:
        draw_h(img, tip_x - 4, tip_x + 2, by + 2, s_out)
        draw_h(img, tip_x - 4, tip_x + 2, by + 1, s_sh)
        draw_h(img, tip_x - 3, tip_x + 1, by, s_mid)
        set_px(img, tip_x - 5, by + 1, s_out)
        set_px(img, tip_x - 5, by, s_out)
        set_px(img, tip_x - 4, by - 1, s_out)
        set_px(img, tip_x - 3, by - 1, s_hi)
        set_px(img, tip_x - 2, by - 1, s_out)
        set_px(img, tip_x - 4, by, s_hi)
        set_px(img, tip_x + 3, by + 1, s_out)
    else:
        draw_h(img, tip_x - 2, tip_x + 4, by + 2, s_out)
        draw_h(img, tip_x - 2, tip_x + 4, by + 1, s_sh)
        draw_h(img, tip_x - 1, tip_x + 3, by, s_mid)
        set_px(img, tip_x + 5, by + 1, s_out)
        set_px(img, tip_x + 5, by, s_out)
        set_px(img, tip_x + 4, by - 1, s_out)
        set_px(img, tip_x + 3, by - 1, s_hi)
        set_px(img, tip_x + 2, by - 1, s_out)
        set_px(img, tip_x + 4, by, s_mid)
        set_px(img, tip_x - 3, by + 1, s_out)


def make_waterlily_piano():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    FL = P["foliage"]
    GR = P["green"]
    CR = P["cream"]
    YL = P["yellow"]
    DW = P["darkwood"]
    INK = P["ink"]
    PK = P["pink"]

    draw_h(img, 4, 14, 30, INK[0])
    draw_h(img, 5, 13, 29, INK[1])
    draw_h(img, 24, 34, 30, INK[0])
    draw_h(img, 25, 33, 29, INK[1])
    draw_h(img, 36, 45, 27, INK[0])
    draw_h(img, 37, 44, 26, INK[1])

    paint_stem(img, 39, 18, 25, 1, 1)
    paint_stem(img, 10, 21, 28, -1, 0)
    paint_stem(img, 28, 21, 28, 1, 0)

    for y in range(11, 18):
        x_left = 6
        x_right = 43 - max(0, y - 14)
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right or y == 11:
                set_px(img, x, y, GR[0])
            else:
                if (x + y) % 3 == 0 and x > 12:
                    set_px(img, x, y, YL[3])
                elif y < 14:
                    set_px(img, x, y, YL[1])
                else:
                    set_px(img, x, y, YL[2])

    for y in range(12, 21):
        xr = 44 - max(0, (y - 15) * 2)
        xl = 31
        for x in range(xl, xr + 1):
            if y == 12 or x == xr or y == 20:
                set_px(img, x, y, GR[0])
            elif y == 13:
                set_px(img, x, y, GR[4])
            elif y < 17:
                set_px(img, x, y, GR[2])
            else:
                set_px(img, x, y, GR[1])

    cx, cy = 23.5, 7.5
    rx, ry = 19.5, 6.2
    for y in range(1, 15):
        for x in range(3, 45):
            nx = (x - cx) / rx
            ny = (y - cy + (x - cx) * 0.08) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                in_notch = False
                if x >= 31:
                    vy = 7.8 + (x - 31) * 0.1
                    half_w = (x - 30.5) * 0.36
                    if abs(y - vy) < half_w:
                        in_notch = True
                if in_notch:
                    continue

                nx_r = (x + 1 - cx) / rx
                nx_l = (x - 1 - cx) / rx
                ny_u = (y - 1 - cy + (x - cx) * 0.08) / ry
                ny_d = (y + 1 - cy + (x - cx) * 0.08) / ry
                is_edge = (
                    (nx_r * nx_r + ny * ny > 1.0)
                    or (nx_l * nx_l + ny * ny > 1.0)
                    or (nx * nx + ny_u * ny_u > 1.0)
                    or (nx * nx + ny_d * ny_d > 1.0)
                )
                if not is_edge and x >= 30:
                    for ox, oy in ((1, 0), (0, 1), (0, -1)):
                        tx, ty = x + ox, y + oy
                        if tx >= 31:
                            vy2 = 7.8 + (tx - 31) * 0.1
                            if abs(ty - vy2) < (tx - 30.5) * 0.36:
                                is_edge = True
                                break

                if is_edge:
                    if y >= 11:
                        set_px(img, x, y, GR[0])
                    else:
                        set_px(img, x, y, FL[0])
                else:
                    vx = x - 29.0
                    vy_c = (y - 7.8) * 2.2
                    ang_val = math.atan2(vy_c, vx)
                    dist_hub = math.hypot(vx, vy_c)
                    is_vein = False
                    for vang in (-2.7, -2.1, -1.5, -0.8, 2.6, 2.0):
                        if abs(ang_val - vang) < 0.11 and 2.5 < dist_hub < 21.0:
                            is_vein = True
                            break

                    if is_vein:
                        set_px(img, x, y, GR[4] if x < 26 else GR[3])
                    elif nx < -0.35 and ny < 0.1:
                        set_px(img, x, y, FL[5] if (x + y) % 2 == 0 else GR[4])
                    elif ny < -0.2:
                        set_px(img, x, y, GR[3])
                    elif nx < 0.2 and ny < 0.45:
                        set_px(img, x, y, FL[4])
                    else:
                        set_px(img, x, y, GR[2])

    for x in range(6, 35):
        for y in range(9, 15):
            if img.getpixel((x, y)) == FL[0] and img.getpixel((x, y - 1))[3] == 255:
                if y + 1 < 16:
                    set_px(img, x, y, GR[4] if x < 22 else GR[3])
                    set_px(img, x, y + 1, GR[0])
                break

    set_px(img, 6, 12, PK[2])
    set_px(img, 6, 11, PK[4])
    set_px(img, 7, 11, PK[3])

    prop_pts = [(35, 10), (36, 11), (37, 12), (38, 13), (39, 14), (40, 15)]
    for px, py in prop_pts:
        set_px(img, px, py, YL[4])
        set_px(img, px + 1, py, YL[1])

    draw_h(img, 5, 33, 14, GR[0])
    draw_h(img, 5, 33, 15, GR[3])
    draw_h(img, 7, 25, 15, GR[4])
    draw_h(img, 16, 21, 14, CR[5])
    draw_h(img, 16, 21, 15, CR[4])
    set_px(img, 15, 14, CR[0])
    set_px(img, 22, 14, CR[0])

    for y in range(15, 22):
        set_px(img, 4, y, GR[0])
        set_px(img, 5, y, GR[4] if y < 18 else GR[3])
        set_px(img, 6, y, GR[3] if y < 18 else GR[2])
        set_px(img, 32, y, GR[3] if y == 16 else GR[2])
        set_px(img, 33, y, GR[1])
        set_px(img, 34, y, GR[0])

    for x in range(7, 32):
        rem = (x - 7) % 7
        is_ebony = rem in (1, 3, 5) and x < 31
        if is_ebony:
            set_px(img, x, 16, DW[0])
            set_px(img, x, 17, DW[2])
        else:
            set_px(img, x, 16, CR[5])
            set_px(img, x, 17, CR[6])

        if (x - 7) % 2 == 0:
            set_px(img, x, 18, CR[6])
            set_px(img, x, 19, CR[4])
        else:
            set_px(img, x, 18, CR[5])
            set_px(img, x, 19, CR[2])

    draw_h(img, 4, 34, 20, GR[3])
    draw_h(img, 5, 20, 20, GR[4])
    set_px(img, 4, 20, GR[0])
    set_px(img, 34, 20, GR[0])

    for x in range(4, 36):
        if x in (4, 35):
            set_px(img, x, 21, GR[0])
        elif x < 18:
            set_px(img, x, 21, GR[2])
        else:
            set_px(img, x, 21, GR[1])
    draw_h(img, 5, 34, 22, GR[0])

    return img


def make_pear_bellows():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    CH = P["cha"]
    FL = P["foliage"]
    MD = P["midori"]
    YL = P["yellow"]
    WD = P["wood"]
    INK = P["ink"]

    contour = {
        5: (3, 6),
        6: (2, 6),
        7: (2, 7),
        8: (1, 7),
        9: (1, 7),
        10: (1, 7),
        11: (1, 7),
        12: (1, 7),
        13: (1, 7),
        14: (2, 7),
        15: (2, 7),
        16: (2, 6),
        17: (2, 6),
        18: (2, 6),
        19: (3, 6),
        20: (3, 6),
        21: (3, 6),
        22: (4, 6),
        23: (4, 6),
        24: (4, 5),
    }

    draw_h(img, 6, 22, 14, INK[0])
    draw_h(img, 8, 17, 14, INK[1])
    draw_h(img, 23, 29, 10, INK[0])
    draw_h(img, 2, 5, 13, INK[0])

    draw_h(img, 2, 5, 10, CH[0])
    draw_h(img, 1, 5, 11, CH[4])
    set_px(img, 1, 11, CH[0])
    draw_h(img, 2, 5, 12, CH[0])

    for x in range(6, 25):
        _, yb = contour[x]
        if x < 15:
            b_low = min(13, yb + 6)
        elif x < 20:
            b_low = min(12, yb + 5)
        else:
            b_low = min(10, yb + 4)
        set_px(img, x, b_low, CH[0])
        if b_low - 1 > yb:
            set_px(img, x, b_low - 1, CH[5] if x < 14 else CH[3])

    for x in range(6, 24):
        _, yb = contour[x]
        if x < 15:
            b_low = min(13, yb + 6)
        elif x < 20:
            b_low = min(12, yb + 5)
        else:
            b_low = min(10, yb + 4)
        y_start = yb + 1
        y_end = b_low - 2
        for y in range(y_start, y_end + 1):
            if x == 6 or x == 23:
                set_px(img, x, y, FL[0])
            else:
                fold_row = (y - y_start) % 2
                if fold_row == 1:
                    col = FL[4] if x < 14 else FL[3]
                    if x in (9, 13, 17):
                        col = MD[4]
                else:
                    col = FL[1] if x < 16 else FL[0]
                set_px(img, x, y, col)

    draw_v(img, 24, 4, 8, WD[0])
    draw_v(img, 25, 4, 8, YL[3])
    set_px(img, 25, 4, WD[0])
    set_px(img, 25, 5, YL[5])
    set_px(img, 25, 8, WD[0])

    for x in (26, 27):
        set_px(img, x, 4, WD[0])
        set_px(img, x, 5, YL[4])
        set_px(img, x, 6, YL[2])
        set_px(img, x, 7, WD[0])

    for x in (28, 29):
        set_px(img, x, 3, WD[0])
        set_px(img, x, 4, YL[5] if x == 28 else YL[4])
        set_px(img, x, 5, YL[2])
        set_px(img, x, 6, WD[0])

    set_px(img, 30, 3, WD[0])
    set_px(img, 30, 4, YL[3])
    set_px(img, 30, 5, WD[1])
    set_px(img, 30, 6, WD[0])

    draw_h(img, 2, 5, 3, CH[0])
    draw_h(img, 1, 5, 4, CH[6])
    set_px(img, 1, 4, CH[0])
    draw_h(img, 1, 5, 5, CH[5])
    set_px(img, 1, 5, CH[0])
    draw_h(img, 2, 5, 6, CH[0])

    for x in range(5, 25):
        yt, yb = contour[x]
        for y in range(yt, yb + 1):
            is_top = y == yt
            is_bot = y == yb
            is_left = (x == 5) or (x > 5 and (y < contour[x - 1][0] or y > contour[x - 1][1]))
            is_right = (x == 24) or (x < 24 and (y < contour[x + 1][0] or y > contour[x + 1][1]))

            if is_top or is_left or is_right:
                set_px(img, x, y, CH[0])
            elif is_bot:
                set_px(img, x, y, CH[1])
            else:
                dist_tl = (x - 9) * 0.45 + (y - 2) * 1.1
                if dist_tl < 2.0:
                    col = CH[7]
                elif dist_tl < 4.5:
                    col = CH[6]
                elif dist_tl < 7.0:
                    col = CH[5]
                else:
                    col = CH[4]
                if (x + y * 2) % 5 == 0 and col != CH[7]:
                    col = CH[5] if col == CH[6] else CH[4]
                set_px(img, x, y, col)

    for x in range(7, 23):
        yt, yb = contour[x]
        set_px(img, x, yb, CH[1])
        if yb - 1 > yt:
            set_px(img, x, yb - 1, CH[6] if x < 15 else CH[5])

    set_px(img, 11, 4, CH[1])
    set_px(img, 10, 4, YL[4])
    set_px(img, 12, 4, YL[3])
    set_px(img, 11, 3, YL[5])
    set_px(img, 11, 5, YL[2])

    for rx, ry in [(8, 6), (12, 6), (16, 5), (20, 5), (9, 2), (14, 3)]:
        set_px(img, rx, ry, YL[4] if ry < 4 else YL[3])

    return img


def run_all():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("missing destination argument")
    dest = pathlib.Path(sys.argv[1])
    os.makedirs(dest, exist_ok=True)

    sprites = {
        "fa-elven-acorn-cruet-carrier": (make_cruet_carrier(), (32, 32)),
        "fa-elven-waterlily-piano": (make_waterlily_piano(), (48, 32)),
        "fa-elven-pear-bellows": (make_pear_bellows(), (32, 16)),
    }

    for sp_id, (img, expected_size) in sprites.items():
        if img.mode != "RGBA" or img.size != expected_size:
            raise ValueError("unexpected sprite dimensions")
        check_sprite(img)
        img.save(dest / (sp_id + ".png"), "PNG")


if __name__ == "__main__":
    run_all()