import math
import os
import pathlib
import random
import sys
from PIL import Image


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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {}
VALID_RGBS = {}
for _ramp_name in PALETTE_HEX:
    _rgba_list = []
    for _hex_code in PALETTE_HEX[_ramp_name]:
        _rgba = hex_to_rgba(_hex_code)
        _rgba_list.append(_rgba)
        VALID_RGBS[(_rgba[0], _rgba[1], _rgba[2])] = True
    PAL[_ramp_name] = _rgba_list


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def validate_sprite(img, expected_size, label):
    if img.mode != "RGBA":
        raise ValueError(f"{label}: expected RGBA mode")
    if img.size != expected_size:
        raise ValueError(f"{label}: unexpected dimensions")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{label}: non-binary alpha {a}")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{label}: off-palette pixel")


def build_basalt_block():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    ink = PAL["ink"]

    # Contact shadow at base
    hline(img, 3, 29, 29, ink[0])
    hline(img, 5, 28, 30, ink[0])
    vline(img, 29, 25, 28, ink[0])
    px(img, 29, 24, kuro[0])

    # Top basalt surface
    hline(img, 4, 26, 2, kuro[0])
    px(img, 3, 3, kuro[0])
    px(img, 27, 3, kuro[0])
    for x in range(4, 27):
        px(img, x, 3, kuro[6] if x <= 15 else (kuro[5] if x <= 23 else kuro[4]))

    for y in range(4, 13):
        px(img, 2, y, kuro[0])
        px(img, 28, y, kuro[0])
        px(img, 3, y, kuro[6] if y <= 8 else kuro[5])
        px(img, 27, y, kuro[2])
        for x in range(4, 27):
            d = x + y
            if d < 18:
                c = kuro[5]
            elif d < 31:
                c = kuro[4]
            else:
                c = kuro[3]
            px(img, x, y, c)

    # Basalt surface chips on top corners
    px(img, 5, 5, kuro[4])
    px(img, 6, 5, kuro[3])
    px(img, 6, 6, kuro[5])
    px(img, 24, 5, kuro[3])
    px(img, 25, 10, kuro[2])
    px(img, 24, 11, kuro[4])

    # Chiseled front top bevel
    px(img, 2, 13, kuro[0])
    px(img, 28, 13, kuro[0])
    for x in range(3, 28):
        if x <= 11:
            c = kuro[6]
        elif x in (12, 13):
            c = kuro[4]
        elif x <= 20:
            c = kuro[6]
        elif x <= 25:
            c = kuro[5]
        else:
            c = kuro[3]
        px(img, x, 13, c)
    px(img, 5, 13, kuro[7])
    px(img, 6, 13, kuro[7])
    px(img, 15, 13, kuro[7])

    # Five-pointed star recess on top plane
    star_spans = {
        4: [(15, 15)],
        5: [(14, 16)],
        6: [(8, 22)],
        7: [(10, 20)],
        8: [(12, 18)],
        9: [(11, 14), (16, 19)],
        10: [(10, 12), (18, 20)],
        11: [(9, 10), (20, 21)],
    }
    star_mask = {}
    for sy in range(4, 12):
        for sx0, sx1 in star_spans[sy]:
            for sx in range(sx0, sx1 + 1):
                star_mask[(sx, sy)] = True

    # Rim highlights around carved star
    for y in range(3, 13):
        for x in range(4, 27):
            if (x, y) in star_mask:
                continue
            north_in = (x, y - 1) in star_mask
            west_in = (x - 1, y) in star_mask
            south_in = (x, y + 1) in star_mask
            if north_in or west_in:
                px(img, x, y, kuro[6])
            elif south_in:
                px(img, x, y, kuro[3])

    px(img, 15, 9, kuro[7])
    px(img, 10, 8, kuro[7])
    px(img, 11, 8, kuro[7])
    px(img, 20, 12, kuro[6])
    px(img, 21, 12, kuro[6])

    # Deep star recess inner walls and floor
    for sy in range(4, 12):
        for sx in range(8, 23):
            if (sx, sy) not in star_mask:
                continue
            top1 = (sx, sy - 1) not in star_mask
            top2 = (sx, sy - 2) not in star_mask
            left_wall = (sx - 1, sy) not in star_mask
            right_wall = (sx + 1, sy) not in star_mask
            if top1:
                if left_wall and not right_wall:
                    c = kuro[1]
                elif right_wall:
                    c = kuro[3]
                else:
                    c = kuro[2]
            elif top2:
                if right_wall and not left_wall:
                    c = kuro[2]
                else:
                    c = kuro[1]
            else:
                c = kuro[0]
            px(img, sx, sy, c)

    # Front basalt face
    for y in range(14, 28):
        px(img, 2, y, kuro[0])
        px(img, 28, y, kuro[0])
        px(img, 3, y, kuro[4] if y <= 20 else kuro[3])
        px(img, 27, y, kuro[1])
        for x in range(4, 27):
            if y == 14:
                c = kuro[3] if x <= 19 else kuro[2]
                if x in (12, 13):
                    c = kuro[1]
            elif y <= 18:
                c = kuro[3] if x <= 18 else kuro[2]
            elif y <= 26:
                c = kuro[2] if x <= 16 else kuro[1]
            else:
                c = kuro[2] if x <= 11 else kuro[1]
            px(img, x, y, c)

    hline(img, 3, 27, 28, kuro[0])

    # Basalt cracks on upper front face
    px(img, 5, 16, kuro[1])
    px(img, 6, 16, kuro[1])
    px(img, 7, 17, kuro[1])
    px(img, 5, 17, kuro[4])
    px(img, 6, 17, kuro[4])

    px(img, 15, 17, kuro[1])
    px(img, 15, 18, kuro[1])
    px(img, 16, 19, kuro[1])
    px(img, 16, 18, kuro[3])
    px(img, 14, 23, kuro[3])
    px(img, 15, 24, kuro[1])

    px(img, 23, 16, kuro[1])
    px(img, 24, 16, kuro[1])
    px(img, 23, 17, kuro[3])

    # Two broad skid grooves worn into lower front edge
    for gx in (6, 19):
        is_right = gx == 19
        hline(img, gx + 1, gx + 4, 19, kuro[1])
        px(img, gx + 1, 20, kuro[0])
        px(img, gx + 2, 20, kuro[0])
        px(img, gx + 3, 20, kuro[1])
        px(img, gx + 4, 20, kuro[2] if is_right else kuro[3])

        for y in range(21, 27):
            px(img, gx, y, kuro[0])
            px(img, gx + 1, y, kuro[1])
            px(img, gx + 2, y, kuro[2])
            px(img, gx + 3, y, kuro[3] if not is_right else kuro[2])
            px(img, gx + 4, y, kuro[4] if not is_right else kuro[3])
            px(img, gx + 5, y, kuro[5] if not is_right else kuro[4])

            if y in (23, 25, 26):
                px(img, gx + 2, y, kuro[4] if not is_right else kuro[3])
            if y in (22, 24, 26):
                px(img, gx + 3, y, kuro[5] if not is_right else kuro[4])
            if y in (25, 26):
                px(img, gx + 4, y, kuro[5] if not is_right else kuro[4])

        px(img, gx, 27, kuro[0])
        px(img, gx + 5, 27, kuro[0])
        hline(img, gx + 1, gx + 4, 27, kuro[0])
        hline(img, gx + 1, gx + 4, 28, ink[0])

    return img


def draw_sandstone_ring(img, x0, x1, top_y, wall_h):
    cedar = PAL["cedar"]
    cx = (x0 + x1) / 2.0
    rx = (x1 - x0) / 2.0
    ry = 2.0 if rx >= 8.0 else 1.7
    cy = top_y + ry

    for x in range(x0, x1 + 1):
        nx = (x - cx) / rx
        inner = 1.0 - nx * nx
        span = math.sqrt(inner if inner > 0.0 else 0.0)
        y_back = int(cy - ry * span + 0.5)
        y_front = int(cy + ry * span + 0.5)
        y_bot = y_front + wall_h

        if x == x0 or x == x1:
            vline(img, x, y_back, y_bot - 1, cedar[0])
            continue

        px(img, x, y_back, cedar[0])

        for y in range(y_back + 1, y_front + 1):
            if nx < -0.25:
                tc = cedar[6]
            elif nx < 0.35:
                tc = cedar[5]
            else:
                tc = cedar[4]
            px(img, x, y, tc)

        for y in range(y_front + 1, y_bot):
            is_lip = y == y_front + 1
            if nx < -0.45:
                wc = cedar[6] if is_lip else cedar[5]
            elif nx < 0.0:
                wc = cedar[5] if is_lip else cedar[4]
            elif nx < 0.4:
                wc = cedar[4] if is_lip else cedar[3]
            elif nx < 0.72:
                wc = cedar[3] if is_lip else cedar[2]
            else:
                wc = cedar[2] if is_lip else cedar[1]
            px(img, x, y, wc)

        px(img, x, y_bot, cedar[0])


def draw_stout_peg(img, x0, y_top, y_bot):
    stone = PAL["stone"]
    hline(img, x0 + 1, x0 + 4, y_top, stone[0])

    px(img, x0, y_top + 1, stone[0])
    px(img, x0 + 1, y_top + 1, stone[6])
    px(img, x0 + 2, y_top + 1, stone[6])
    px(img, x0 + 3, y_top + 1, stone[5])
    px(img, x0 + 4, y_top + 1, stone[4])
    px(img, x0 + 5, y_top + 1, stone[0])

    px(img, x0, y_top + 2, stone[0])
    px(img, x0 + 1, y_top + 2, stone[6])
    px(img, x0 + 2, y_top + 2, stone[5])
    px(img, x0 + 3, y_top + 2, stone[5])
    px(img, x0 + 4, y_top + 2, stone[3])
    px(img, x0 + 5, y_top + 2, stone[0])

    for y in range(y_top + 3, y_bot):
        px(img, x0, y, stone[0])
        px(img, x0 + 1, y, stone[4])
        px(img, x0 + 2, y, stone[3])
        px(img, x0 + 3, y, stone[2])
        px(img, x0 + 4, y, stone[1])
        px(img, x0 + 5, y, stone[0])

    hline(img, x0 + 1, x0 + 4, y_bot, stone[0])


def build_ring_puzzle():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    cedar = PAL["cedar"]

    # Contact shadow under base
    hline(img, 3, 29, 30, ink[0])
    px(img, 2, 29, ink[0])
    px(img, 30, 29, ink[0])

    # Dark stone base top plane
    hline(img, 4, 27, 16, kuro[0])
    for y in range(17, 25):
        lx = 3 if y == 17 else (2 if y == 18 else 1)
        rx = 31 - lx
        px(img, lx, y, kuro[0])
        px(img, rx, y, kuro[0])
        for x in range(lx + 1, rx):
            if y == 17:
                c = kuro[4] if x <= 18 else kuro[3]
            elif x == lx + 1:
                c = kuro[4]
            elif x + y < 38:
                c = kuro[3]
            else:
                c = kuro[2]
            px(img, x, y, c)

    # Front bevel ridge of dark stone base
    for x in range(2, 30):
        c = kuro[5] if x <= 19 else (kuro[4] if x <= 26 else kuro[3])
        if x in (11, 21):
            c = kuro[2]
        px(img, x, 24, c)

    # Dark stone base front plinth face
    for y in range(25, 29):
        px(img, 1, y, kuro[0])
        px(img, 30, y, kuro[0])
        px(img, 2, y, kuro[3])
        px(img, 29, y, kuro[1])
        for x in range(3, 29):
            if y == 25:
                c = kuro[3] if x <= 17 else kuro[2]
            elif y == 27:
                c = kuro[1]
            else:
                c = kuro[2] if x <= 17 else kuro[1]
            if x in (11, 21) and y in (25, 26):
                c = kuro[1]
            px(img, x, y, c)
    hline(img, 2, 29, 29, kuro[0])

    # Shadow under bottom sandstone ring
    hline(img, 8, 24, 21, kuro[1])
    hline(img, 10, 22, 22, kuro[1])

    # Three decreasing thick sandstone rings on rear peg
    draw_sandstone_ring(img, 6, 25, 13, 3)
    px(img, 12, 18, cedar[3])
    px(img, 14, 19, cedar[5])

    hline(img, 9, 22, 16, cedar[2])
    draw_sandstone_ring(img, 8, 23, 9, 3)
    px(img, 17, 14, cedar[2])
    px(img, 13, 13, cedar[6])

    hline(img, 11, 20, 12, cedar[2])
    draw_sandstone_ring(img, 10, 21, 5, 3)

    # Rear stout peg emerging from top ring bore
    px(img, 12, 6, cedar[2])
    px(img, 19, 6, cedar[3])
    draw_stout_peg(img, 13, 2, 7)

    # Shadows around front peg bases
    hline(img, 2, 8, 23, kuro[1])
    hline(img, 7, 9, 22, kuro[1])
    hline(img, 24, 29, 23, kuro[1])
    px(img, 29, 22, kuro[1])

    # Two bare stout pegs across front of dark stone base
    draw_stout_peg(img, 2, 12, 23)
    draw_stout_peg(img, 24, 12, 23)

    return img


def build_ball_cradle():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    kawara = PAL["kawara"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # Centerline points along U-shaped slate trough
    arc_pts = []
    for i in range(17):
        ty = 6.2 + (8.0 - 6.2) * (i / 16.0)
        arc_pts.append((7.0, ty))
    for i in range(121):
        theta = math.pi * (1.0 - i / 120.0)
        ax = 15.5 + 8.5 * math.cos(theta)
        ay = 8.0 - 3.5 * math.sin(theta)
        arc_pts.append((ax, ay))
    for i in range(25):
        ty = 8.0 + (13.2 - 8.0) * (i / 24.0)
        arc_pts.append((24.0, ty))

    # Contact shadows under arms and center arch
    hline(img, 2, 12, 15, ink[0])
    hline(img, 14, 17, 12, ink[0])
    hline(img, 19, 29, 15, ink[0])

    hx_outer = 6.15
    hy_outer = 3.65
    hx_chan = 3.15
    hy_chan = 2.05

    top_mask = {}
    chan_info = {}

    for y in range(1, 11):
        for x in range(1, 31):
            in_left_front = (1 <= x <= 13) and (7 <= y <= 10)
            in_right_front = (18 <= x <= 30) and (7 <= y <= 10)

            best_d_out = 999.0
            best_d_chan = 999.0
            best_vx = 0.0
            best_vy = 0.0

            for cx, cy in arc_pts:
                dx_o = (x - cx) / hx_outer
                dy_o = (y - cy) / hy_outer
                do = math.sqrt(dx_o * dx_o + dy_o * dy_o)
                if do < best_d_out:
                    best_d_out = do
                if cx < 11.0 and y >= 9:
                    continue
                dx_c = (x - cx) / hx_chan
                dy_c = (y - cy) / hy_chan
                dc = math.sqrt(dx_c * dx_c + dy_c * dy_c)
                if dc < best_d_chan:
                    best_d_chan = dc
                    best_vx = dx_c
                    best_vy = dy_c

            if best_d_out <= 1.0 or in_left_front or in_right_front:
                top_mask[(x, y)] = True
                if best_d_chan <= 1.0:
                    chan_info[(x, y)] = (best_d_chan, best_vx, best_vy)

    # Top plane of U-shaped slate trough
    for pos in top_mask:
        x, y = pos
        is_edge = (
            (x - 1, y) not in top_mask
            or (x + 1, y) not in top_mask
            or (x, y - 1) not in top_mask
        )
        if is_edge:
            px(img, x, y, kawara[0])
        else:
            if x + y < 18:
                px(img, x, y, kawara[5])
            else:
                px(img, x, y, kawara[4])

    # Bevel highlights along slate rim
    for pos in top_mask:
        if pos in chan_info:
            continue
        x, y = pos
        if (x, y - 1) in top_mask and (x, y - 2) not in top_mask and y <= 3:
            px(img, x, y, kawara[6] if x <= 18 else kawara[5])
        if (x, y - 1) in chan_info or (x - 1, y) in chan_info:
            if (x - 1, y) in top_mask and (x + 1, y) in top_mask:
                px(img, x, y, kawara[6])

    # Concave curved slate channel
    for pos in chan_info:
        _, nx, ny = chan_info[pos]
        x, y = pos
        lit = 0.68 * nx + 0.73 * ny
        if lit < -0.42:
            c = kawara[1]
        elif lit < -0.08:
            c = kawara[2]
        elif lit < 0.30:
            c = kawara[3]
        elif lit < 0.68:
            c = kawara[4]
        else:
            c = kawara[5]
        px(img, x, y, c)

    # Closed left cradle front face
    px(img, 1, 9, kawara[0])
    px(img, 1, 10, kawara[0])
    px(img, 13, 9, kawara[0])
    px(img, 13, 10, kawara[0])
    for x in range(2, 13):
        px(img, x, 9, kawara[5] if x <= 9 else kawara[4])
        px(img, x, 10, kawara[6] if x <= 8 else kawara[5])

    for y in range(11, 14):
        px(img, 1, y, kawara[0])
        px(img, 13, y, kawara[0])
        for x in range(2, 13):
            if x <= 4:
                c = kawara[4] if y == 11 else kawara[3]
            elif x <= 9:
                c = kawara[3] if y != 12 else kawara[2]
            else:
                c = kawara[2] if y == 11 else kawara[1]
            px(img, x, y, c)
    hline(img, 2, 12, 14, kawara[0])

    # Recessed center U-arch bridge
    for x in range(14, 18):
        px(img, x, 8, kawara[5])
        px(img, x, 9, kawara[2])
        px(img, x, 10, kawara[1])
        px(img, x, 11, kawara[0])

    # Right arm side piers flanking front trough mouth
    vline(img, 18, 9, 13, kawara[0])
    px(img, 19, 10, kawara[6])
    px(img, 20, 10, kawara[6])
    for y in range(11, 14):
        px(img, 19, y, kawara[3] if y < 13 else kawara[2])
        px(img, 20, y, kawara[1])
    hline(img, 19, 20, 14, kawara[0])

    vline(img, 30, 8, 13, kawara[0])
    px(img, 28, 10, kawara[5])
    px(img, 29, 10, kawara[4])
    for y in range(11, 14):
        px(img, 28, y, kawara[2])
        px(img, 29, y, kawara[2] if y == 11 else kawara[1])
    hline(img, 28, 29, 14, kawara[0])

    # Front U-profile channel mouth at end of right arm
    u_lip_y = {21: 11, 22: 12, 23: 13, 24: 13, 25: 13, 26: 12, 27: 11}
    chan_col = {
        21: kawara[1],
        22: kawara[2],
        23: kawara[2],
        24: kawara[3],
        25: kawara[4],
        26: kawara[5],
        27: kawara[5],
    }
    for x in range(21, 28):
        ly = u_lip_y[x]
        for y in range(8, ly):
            px(img, x, y, chan_col[x])
        px(img, x, ly, kawara[5] if x <= 22 else kawara[6])
        for y in range(ly + 1, 14):
            px(img, x, y, kawara[2] if x <= 24 else kawara[3])
        px(img, x, 14, kawara[0])

    # Cast shadow from brass ball into channel start
    for sx, sy in ((10, 5), (11, 5), (10, 6), (11, 6), (10, 7), (11, 7), (9, 8), (10, 8)):
        px(img, sx, sy, kawara[1])
    px(img, 10, 6, kawara[0])
    px(img, 10, 7, kawara[0])

    # Polished brass ball resting in left cradle end
    hline(img, 6, 8, 2, yellow[0])

    px(img, 5, 3, yellow[0])
    px(img, 6, 3, yellow[4])
    px(img, 7, 3, yellow[4])
    px(img, 8, 3, yellow[3])
    px(img, 9, 3, yellow[0])

    px(img, 4, 4, yellow[0])
    px(img, 5, 4, yellow[4])
    px(img, 6, 4, yellow[5])
    px(img, 7, 4, yellow[4])
    px(img, 8, 4, yellow[3])
    px(img, 9, 4, yellow[2])
    px(img, 10, 4, yellow[0])

    px(img, 4, 5, yellow[0])
    px(img, 5, 5, yellow[4])
    px(img, 6, 5, yellow[4])
    px(img, 7, 5, yellow[3])
    px(img, 8, 5, yellow[2])
    px(img, 9, 5, yellow[1])
    px(img, 10, 5, yellow[0])

    px(img, 4, 6, yellow[0])
    px(img, 5, 6, yellow[3])
    px(img, 6, 6, yellow[2])
    px(img, 7, 6, yellow[1])
    px(img, 8, 6, yellow[1])
    px(img, 9, 6, yellow[2])
    px(img, 10, 6, yellow[0])

    px(img, 5, 7, yellow[0])
    px(img, 6, 7, yellow[1])
    px(img, 7, 7, yellow[1])
    px(img, 8, 7, yellow[2])
    px(img, 9, 7, yellow[0])

    hline(img, 6, 8, 8, yellow[0])

    return img


def main():
    random.seed(0)
    if len(sys.argv) < 2:
        raise ValueError("Missing output path argument")
    dest = sys.argv[1]
    os.makedirs(dest, exist_ok=True)
    dest_path = pathlib.Path(dest)

    sprites = [
        ("fa-socket-puzzle-block", (32, 32), build_basalt_block()),
        ("fa-stone-ring-puzzle", (32, 32), build_ring_puzzle()),
        ("fa-labyrinth-ball-cradle", (32, 16), build_ball_cradle()),
    ]

    for label, expected_size, img in sprites:
        validate_sprite(img, expected_size, label)
        img.save(dest_path / f"{label}.png")


if __name__ == "__main__":
    main()