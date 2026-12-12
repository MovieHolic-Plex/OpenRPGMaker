import math
import os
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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, col):
    if 0 <= x < 32 and 0 <= y < 32:
        img.putpixel((x, y), col)


def hline(draw, x0, x1, y, col):
    if 0 <= y < 32 and x1 >= 0 and x0 < 32:
        cx0 = max(0, x0)
        cx1 = min(31, x1)
        if cx0 <= cx1:
            draw.rectangle([cx0, y, cx1, y], fill=col)


def sample_oval_points(cx, cy_top, cy_bot, rx, n):
    pts = []
    cy_mid = 0.5 * (cy_top + cy_bot)
    ry_up = cy_mid - cy_top
    ry_dn = cy_bot - cy_mid
    for i in range(n):
        th = (2.0 * math.pi * i) / n
        ct = math.cos(th)
        st = math.sin(th)
        x = cx + rx * ct
        if st < 0.0:
            y = cy_mid + ry_up * st
        else:
            y = cy_mid + ry_dn * st
        pts.append((x, y, ct, st))
    return pts


def paint_hoop_two_pass(img, pts, fw, is_front, y_min, y_max):
    core_pixels = {}
    outline_pixels = set()
    for y in range(y_min, y_max + 1):
        for x in range(32):
            best_d = 999.0
            best_pt = None
            for ex, ey, ct, st in pts:
                d = math.hypot(x - ex, y - ey)
                if d < best_d:
                    best_d = d
                    best_pt = (ex, ey, ct, st)
            if best_d <= 1.06 and best_pt is not None:
                ex, ey, ct, st = best_pt
                nx = x - ex
                ny = y - ey
                light = (-0.6 * ct - 0.75 * st) - 0.32 * (nx + ny)
                if not is_front:
                    light -= 0.38
                if light > 0.42:
                    col = fw[5]
                elif light > -0.02:
                    col = fw[4]
                elif light > -0.48:
                    col = fw[3]
                else:
                    col = fw[2] if is_front else fw[1]
                core_pixels[(x, y)] = col
            elif best_d <= 2.02:
                outline_pixels.add((x, y))

    for x, y in outline_pixels:
        put(img, x, y, fw[0])
    for (x, y), col in core_pixels.items():
        put(img, x, y, col)


def make_cantaloupe_hammock_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asp = RAMPS["asphalt"]
    wd = RAMPS["wood"]
    fw = RAMPS["floorwood"]
    st = RAMPS["straw"]
    cr = RAMPS["cream"]
    ms = RAMPS["moss"]

    # 1. Soft opaque contact shadow under the flat wooden foot
    hline(draw, 6, 8, 30, asp[1])
    hline(draw, 9, 22, 30, asp[0])
    hline(draw, 23, 25, 30, asp[1])
    put(img, 5, 29, asp[1])
    put(img, 26, 29, asp[1])

    # 2. Rear broad willow hoop offset up-left in 3/4 view
    rear_pts = sample_oval_points(14.8, 2.5, 23.5, 10.2, 360)
    paint_hoop_two_pass(img, rear_pts, fw, False, 1, 25)

    # 3. Flat wooden foot steadying the frame (top plane y=25..27, front face y=28..29)
    hline(draw, 7, 24, 24, wd[0])
    put(img, 6, 25, wd[0])
    hline(draw, 7, 10, 25, wd[5])
    hline(draw, 11, 20, 25, wd[2])
    hline(draw, 21, 24, 25, wd[4])
    put(img, 25, 25, wd[0])

    put(img, 5, 26, wd[0])
    hline(draw, 6, 8, 26, wd[6])
    hline(draw, 9, 11, 26, wd[5])
    hline(draw, 12, 19, 26, wd[2])
    hline(draw, 20, 23, 26, wd[4])
    hline(draw, 24, 25, 26, wd[3])
    put(img, 26, 26, wd[0])

    put(img, 5, 27, wd[0])
    hline(draw, 6, 10, 27, wd[5])
    hline(draw, 11, 17, 27, wd[4])
    hline(draw, 18, 22, 27, wd[3])
    hline(draw, 23, 25, 27, wd[2])
    put(img, 26, 27, wd[0])
    put(img, 8, 27, wd[4])
    put(img, 15, 27, wd[3])
    put(img, 21, 26, wd[3])

    put(img, 5, 28, wd[0])
    hline(draw, 6, 11, 28, wd[3])
    hline(draw, 12, 19, 28, wd[2])
    hline(draw, 20, 25, 28, wd[1])
    put(img, 26, 28, wd[0])

    hline(draw, 6, 25, 29, wd[0])

    # Rear hoop lower clasp socketed into rear of wooden foot
    put(img, 7, 24, fw[0])
    put(img, 8, 24, fw[2])
    put(img, 9, 24, fw[1])
    put(img, 8, 25, wd[1])

    # 4. Single tan cantaloupe nestled inside the willow cradle
    mcx, mcy = 15.5, 17.5
    mrx, mry = 8.4, 6.6
    melon_inside = set()
    for y in range(10, 26):
        for x in range(6, 26):
            nx = (x - mcx) / mrx
            ny = (y - mcy) / mry
            if nx * nx + ny * ny <= 1.0:
                melon_inside.add((x, y))

    for x, y in list(melon_inside):
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in melon_inside:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, st[0])
        else:
            nx = (x - mcx) / mrx
            ny = (y - mcy) / mry
            illum = -0.55 * nx - 0.72 * ny + 0.12
            angle = math.atan2(y - 13.0, x - 15.3)
            rib = math.sin(angle * 5.0)
            net_cell = ((x + y) % 3 == 0) or ((x - y * 2) % 4 == 0)

            if illum > 0.42:
                col = cr[4] if net_cell else st[4]
                if illum > 0.62 and net_cell:
                    col = st[5]
            elif illum > 0.10:
                col = st[4] if net_cell else st[3]
                if rib < -0.75:
                    col = st[2]
            elif illum > -0.22:
                col = st[3] if net_cell else st[2]
            else:
                col = st[2] if (net_cell and illum > -0.42) else st[1]
            put(img, x, y, col)

    # Top-plane stem scar button on the melon
    put(img, 14, 13, st[2])
    put(img, 15, 12, ms[2])
    put(img, 16, 12, st[1])
    put(img, 15, 13, cr[4])
    put(img, 16, 13, ms[1])
    put(img, 17, 13, st[2])

    # 5. Front broad willow hoop clasping lower belly and rising into front handle
    front_pts = sample_oval_points(16.0, 7.5, 22.5, 9.6, 360)
    paint_hoop_two_pass(img, front_pts, fw, True, 5, 25)

    # Clear 1px handle windows between paired handles and above fruit
    for x in range(12, 20):
        put(img, x, 5, (0, 0, 0, 0))
    for x in range(12, 20):
        if (x, 10) not in melon_inside:
            put(img, x, 10, (0, 0, 0, 0))

    # Wooden cleats gripping the front hoop base on the flat foot
    put(img, 10, 25, wd[0])
    put(img, 10, 26, wd[4])
    put(img, 11, 25, wd[5])
    put(img, 21, 25, wd[3])
    put(img, 22, 25, wd[0])
    put(img, 22, 26, wd[2])

    return img


def make_clipped_crown_topiary():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    asp = RAMPS["asphalt"]
    yl = RAMPS["yellow"]
    sl = RAMPS["soil"]
    fl = RAMPS["foliage"]

    # 1. Soft opaque contact shadow
    hline(draw, 9, 11, 30, asp[1])
    hline(draw, 12, 19, 30, asp[0])
    hline(draw, 20, 22, 30, asp[1])
    put(img, 8, 29, asp[1])
    put(img, 23, 29, asp[1])

    # 2. Low ochre pot rear rim and dark soil visible in 3/4 view
    for y in range(18, 24):
        for x in range(5, 27):
            nx = (x - 15.5) / 10.5
            ny = (y - 20.5) / 2.6
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                if r2 >= 0.72:
                    put(img, x, y, yl[0])
                else:
                    scol = sl[2] if x < 12 else (sl[1] if x < 20 else sl[0])
                    put(img, x, y, scol)

    put(img, 6, 19, yl[3])
    put(img, 7, 19, yl[3])
    put(img, 24, 19, yl[2])
    put(img, 25, 19, yl[1])

    # 3. Dark-green boxwood with 3 broad crown points and 2 deep V-shaped gaps
    spans_by_y = {
        2: [(14, 17)],
        3: [(4, 8), (13, 18), (23, 27)],
        4: [(3, 8), (13, 18), (23, 28)],
        5: [(3, 9), (13, 18), (22, 28)],
        6: [(3, 9), (12, 19), (22, 28)],
        7: [(3, 9), (12, 19), (22, 28)],
        8: [(3, 10), (12, 19), (21, 28)],
        9: [(3, 10), (12, 19), (21, 28)],
        10: [(3, 10), (12, 19), (21, 28)],
        11: [(3, 28)],
        12: [(3, 28)],
        13: [(4, 27)],
        14: [(4, 27)],
        15: [(5, 26)],
        16: [(5, 26)],
        17: [(6, 25)],
        18: [(7, 24)],
        19: [(8, 23)],
        20: [(10, 21)],
    }

    bush = set()
    for y, segs in spans_by_y.items():
        for x0, x1 in segs:
            for x in range(x0, x1 + 1):
                bush.add((x, y))

    for x, y in bush:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in bush:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, fl[0])
            continue

        in_left_top = (4 <= x <= 8 and 4 <= y <= 7)
        in_mid_top = (13 <= x <= 18 and 3 <= y <= 7)
        in_right_top = (23 <= x <= 27 and 4 <= y <= 7)

        d_v1 = abs(x - 11.0)
        v1_front_y = 14.5 - 2.1 * d_v1
        d_v2 = abs(x - 20.0)
        v2_front_y = 14.5 - 2.1 * d_v2

        if y <= v1_front_y and d_v1 <= 2.2:
            if x <= 11:
                col = fl[0] if (x == 11 and y >= 13) else fl[1]
            else:
                col = fl[3] if y <= 11 else fl[2]
        elif y <= v2_front_y and d_v2 <= 2.2:
            if x <= 20:
                col = fl[0] if (x == 20 and y >= 13) else fl[1]
            else:
                col = fl[3] if y <= 11 else fl[2]
        elif in_left_top:
            col = fl[4] if (x + y <= 12 or y == 7) else fl[3]
            if y == 7 and x in (5, 6):
                col = fl[5]
        elif in_mid_top:
            col = fl[4] if (x <= 15 or y == 7) else fl[3]
            if y == 7 and x in (14, 15):
                col = fl[5]
        elif in_right_top:
            col = fl[3] if x <= 25 else fl[2]
            if y == 7 and x in (23, 24):
                col = fl[4]
        else:
            nx = (x - 15.5) / 12.5
            ny = (y - 12.0) / 9.0
            illum = -0.58 * nx - 0.48 * ny
            leaf_pip = ((x * 3 + y * 5) % 7 == 0) or ((x - y * 2) % 6 == 0)
            if illum > 0.25:
                col = fl[4] if (leaf_pip and y <= 13) else fl[3]
            elif illum > -0.15:
                col = fl[3] if leaf_pip else fl[2]
            elif illum > -0.45:
                col = fl[2] if leaf_pip else fl[1]
            else:
                col = fl[1]
        put(img, x, y, col)

    # Sharp V-cut trough creases extending down the front face
    for vx in (11, 20):
        put(img, vx, 11, fl[0])
        put(img, vx, 12, fl[1])
        put(img, vx, 13, fl[1])
        put(img, vx, 14, fl[0])
        put(img, vx - 1, 12, fl[0])
        put(img, vx - 1, 13, fl[1])
        put(img, vx + 1, 12, fl[3] if vx == 11 else fl[2])
        put(img, vx + 1, 13, fl[3] if vx == 11 else fl[2])

    # 4. Low ochre pot front rolled rim and curved body
    for x in range(5, 27):
        nx = (x - 15.5) / 10.5
        rim_y = int(round(20.3 + 2.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        put(img, x, rim_y - 1, yl[0])
        if x <= 12:
            c_top = yl[4] if 7 <= x <= 11 else yl[3]
            c_bot = yl[3]
        elif x <= 19:
            c_top = yl[3]
            c_bot = yl[2]
        else:
            c_top = yl[2]
            c_bot = yl[1]
        put(img, x, rim_y, c_top)
        put(img, x, rim_y + 1, c_bot)
        if x in (5, 26):
            put(img, x, rim_y, yl[0])
            put(img, x, rim_y + 1, yl[0])

    body_bounds = {
        23: (6, 25),
        24: (7, 24),
        25: (7, 24),
        26: (8, 23),
        27: (8, 23),
        28: (9, 22),
        29: (10, 21),
    }
    for y, (x0, x1) in body_bounds.items():
        for x in range(x0, x1 + 1):
            nx = (x - 15.5) / 10.5
            rim_bot = int(round(20.3 + 2.0 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx))))) + 1
            if y <= rim_bot:
                continue
            if y == 29 or x == x0 or x == x1:
                put(img, x, y, yl[0])
            elif y == rim_bot + 1:
                put(img, x, y, yl[2] if x <= 12 else yl[1])
            else:
                if x <= 10:
                    col = yl[4] if (x in (9, 10) and y in (25, 26)) else yl[3]
                elif x <= 14:
                    col = yl[3]
                elif x <= 18:
                    col = yl[2]
                else:
                    col = yl[1]
                put(img, x, y, col)

    put(img, 5, 20, yl[0])
    put(img, 26, 20, yl[0])
    put(img, 6, 22, yl[0])
    put(img, 25, 22, yl[0])

    return img


def draw_chive_blossom(img, cx, cy):
    ink = RAMPS["ink"]
    con = RAMPS["concrete"]
    nav = RAMPS["navy"]
    wh = RAMPS["white"]
    pk = RAMPS["pink"]

    mask = set()
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            adx, ady = abs(dx), abs(dy)
            if adx + ady <= 4 and not (adx == 3 and ady == 1 and (dx + dy) % 2 != 0):
                mask.add((dx, dy))
    extra_tips = [
        (0, -3), (-2, -2), (2, -2), (-3, 0), (3, 0),
        (-2, 2), (2, 2), (0, 3), (-1, -3), (1, -3), (-3, -1), (3, 1),
    ]
    for pt in extra_tips:
        mask.add(pt)

    for dx, dy in mask:
        x, y = cx + dx, cy + dy
        is_edge = False
        for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (dx + ndx, dy + ndy) not in mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, ink[0] if (dx + dy > 1) else ink[1])
        else:
            light = -0.6 * dx - 0.65 * dy
            floret_spark = ((dx + dy) % 2 == 0)
            if light > 0.9:
                col = wh[3] if floret_spark else nav[5]
            elif light > 0.15:
                col = wh[2] if (dx == -1 and dy == -1) else (nav[5] if floret_spark else pk[4])
            elif light > -0.65:
                col = nav[5] if floret_spark else nav[4]
            else:
                col = con[1] if floret_spark else ink[2]
            put(img, x, y, col)


def in_central_earth_hole(x, y, cx, cy):
    dx = (x - cx) / 5.7
    dy = (y - (cy + 0.2)) / 3.1
    return (dx * dx + dy * dy) <= 1.0


def draw_outlined_blade(img, pts, lit_idx, gr, cx, cy):
    for bx, by in pts:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            ox, oy = bx + dx, by + dy
            if not in_central_earth_hole(ox, oy, cx, cy):
                put(img, ox, oy, gr[0])
    for i, (bx, by) in enumerate(pts):
        if not in_central_earth_hole(bx, by, cx, cy):
            c = gr[min(4, lit_idx + 1)] if i == len(pts) - 1 else gr[lit_idx]
            put(img, bx, by, c)


def make_blossoming_chive_ring():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    asp = RAMPS["asphalt"]
    br = RAMPS["brick"]
    sl = RAMPS["soil"]
    ea = RAMPS["earth"]
    gr = RAMPS["green"]

    cx, cy = 15.5, 19.2
    rx_out, ry_out = 13.5, 7.3
    rx_tr_out, ry_tr_out = 11.7, 6.0
    rx_tr_in, ry_tr_in = 7.7, 4.0
    rx_hole, ry_hole = 6.1, 3.2
    wall_drop = 2.8

    # 1. Soft opaque contact shadow beneath outer ring
    for y in range(21, 31):
        for x in range(2, 30):
            nx = (x - cx) / (rx_out - 0.4)
            ny = (y - (cy + wall_drop + 0.9)) / ry_out
            if nx * nx + ny * ny <= 1.0:
                put(img, x, y, asp[0] if 8 <= x <= 23 else asp[1])

    # 2. Outer front vertical terracotta wall of the doughnut planter
    wall_pixels = set()
    for y in range(18, 30):
        for x in range(2, 30):
            nx = (x - cx) / rx_out
            if abs(nx) <= 1.0:
                y_bot_arc = (cy + wall_drop) + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))
                if y >= cy and y <= y_bot_arc + 0.35:
                    wall_pixels.add((x, y))

    for x, y in wall_pixels:
        is_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, 1)):
            if (x + dx, y + dy) not in wall_pixels:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, br[0])
        else:
            nx = (x - cx) / rx_out
            if nx < -0.45:
                col = br[5]
            elif nx < 0.05:
                col = br[4]
            elif nx < 0.50:
                col = br[3]
            else:
                col = br[2] if nx < 0.78 else br[1]
            put(img, x, y, col)

    # 3. Doughnut top plane, planting channel, and central hole with bare earth
    top_ring = set()
    hole_set = set()
    for y in range(11, 28):
        for x in range(2, 30):
            d_out = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            d_hole = ((x - cx) / rx_hole) ** 2 + ((y - cy) / ry_hole) ** 2
            if d_out <= 1.0:
                if d_hole < 1.0:
                    hole_set.add((x, y))
                else:
                    top_ring.add((x, y))

    for x, y in hole_set:
        d_ground = ((x - cx) / rx_hole) ** 2 + ((y - (cy + 2.3)) / (ry_hole + 0.25)) ** 2
        if d_ground > 1.0:
            if x < 14:
                col = br[1]
            elif x < 18:
                col = br[2]
            else:
                col = br[3]
            put(img, x, y, col)
        else:
            d_shadow = ((x - cx) / rx_hole) ** 2 + ((y - (cy + 3.1)) / (ry_hole + 0.25)) ** 2
            if d_shadow > 1.0 or (x <= 11 and y <= 20):
                col = sl[1] if y <= 18 else ea[0]
            else:
                if (x, y) in ((15, 20), (18, 20), (14, 21)):
                    col = ea[5]
                elif (x + y) % 3 == 0:
                    col = ea[4]
                elif (x * 2 - y) % 4 == 0:
                    col = ea[2]
                else:
                    col = ea[3]
            put(img, x, y, col)

    for x, y in top_ring:
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb in hole_set or nb not in top_ring:
                is_border = True
                break

        if is_border:
            put(img, x, y, br[0])
            continue

        d_tr_out = ((x - cx) / rx_tr_out) ** 2 + ((y - cy) / ry_tr_out) ** 2
        d_tr_in = ((x - cx) / rx_tr_in) ** 2 + ((y - cy) / ry_tr_in) ** 2

        nx = (x - cx) / rx_out
        ny = (y - cy) / ry_out
        rim_light = -0.55 * nx - 0.55 * ny

        if d_tr_out > 1.0:
            if rim_light > 0.35:
                col = br[6]
            elif rim_light > -0.10:
                col = br[5]
            else:
                col = br[4]
            put(img, x, y, col)
        elif d_tr_in < 1.0:
            in_light = 0.45 * nx + 0.50 * ny
            if in_light > 0.12 or y >= 21:
                col = br[6] if x <= 17 else br[5]
            else:
                col = br[5] if x <= 14 else br[4]
            put(img, x, y, col)
        else:
            col = sl[0] if ((x + y) % 2 == 0) else sl[1]
            if x > 18 and y < 17:
                col = sl[2]
            put(img, x, y, col)

    # 4. Short spiky green chive tufts around the ring trough
    short_blades = [
        ([(5, 18), (4, 16), (3, 14)], 3),
        ([(6, 20), (4, 19), (3, 18)], 3),
        ([(8, 14), (9, 12), (10, 11)], 3),
        ([(13, 13), (12, 11), (11, 9)], 3),
        ([(17, 13), (18, 11), (19, 10)], 2),
        ([(22, 14), (21, 12), (20, 11)], 3),
        ([(26, 18), (27, 16), (28, 15)], 2),
        ([(25, 20), (27, 19), (28, 18)], 2),
        ([(8, 23), (7, 22), (6, 22)], 3),
        ([(11, 24), (10, 24), (9, 25)], 3),
        ([(14, 24), (14, 25)], 3),
        ([(17, 24), (17, 25)], 2),
        ([(20, 24), (21, 24), (22, 25)], 2),
        ([(23, 23), (24, 22), (25, 22)], 2),
    ]
    for b_pts, l_idx in short_blades:
        draw_outlined_blade(img, b_pts, l_idx, gr, cx, cy)

    # 5. Three upright green chive stems rising to the three lavender flower heads
    left_stem = [(7, 16), (7, 15), (7, 14), (6, 13), (6, 12), (6, 11), (6, 10), (6, 9)]
    mid_stem = [(15, 13), (15, 12), (15, 11), (15, 10), (15, 9), (15, 8), (15, 7)]
    right_stem = [(24, 16), (24, 15), (24, 14), (25, 13), (25, 12), (25, 11), (25, 10)]

    for stem, shade in ((left_stem, 3), (mid_stem, 3), (right_stem, 2)):
        for sx, sy in stem:
            put(img, sx - 1, sy, gr[0])
            put(img, sx + 1, sy, gr[0])
        put(img, stem[0][0], stem[0][1] + 1, gr[0])
        for i, (sx, sy) in enumerate(stem):
            put(img, sx, sy, gr[4] if (i >= len(stem) - 2 and shade == 3) else gr[shade])

    draw_outlined_blade(img, [(6, 16), (5, 14), (4, 12)], 3, gr, cx, cy)
    draw_outlined_blade(img, [(16, 13), (17, 11), (17, 9)], 2, gr, cx, cy)
    draw_outlined_blade(img, [(25, 16), (26, 14), (27, 13)], 2, gr, cx, cy)

    # 6. Three lavender chive flower heads
    draw_chive_blossom(img, 6, 6)
    draw_chive_blossom(img, 15, 4)
    draw_chive_blossom(img, 25, 7)

    for cx_h, cy_c in ((6, 9), (15, 7), (25, 10)):
        put(img, cx_h - 1, cy_c, gr[0])
        put(img, cx_h, cy_c, gr[4] if cx_h < 20 else gr[3])
        put(img, cx_h + 1, cy_c, gr[0])

    return img


def validate_sprite(sprite_id, img):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")
    opaque_count = 0
    for y in range(32):
        for x in range(32):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely empty")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-cantaloupe-hammock-stand": make_cantaloupe_hammock_stand(),
        "fa-clipped-crown-topiary": make_clipped_crown_topiary(),
        "fa-blossoming-chive-ring": make_blossoming_chive_ring(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(sprite_id, img)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()