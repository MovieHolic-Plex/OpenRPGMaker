import math
import os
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


def hex_to_rgba(hx):
    hx = hx.lstrip("#")
    return (int(hx[0:2], 16), int(hx[2:4], 16), int(hx[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def draw_grid_map(img, ox, oy, rows, mapping):
    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch in mapping:
                put(img, ox + dx, oy + dy, mapping[ch])


def fill_ellipse_shadow(img, cx, cy, rx, ry, outer_col, inner_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 0.55:
                put(img, x, y, inner_col)
            elif d2 <= 1.0:
                put(img, x, y, outer_col)


def draw_royal_tassel_footrest():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    B = PAL["blue"]
    Y = PAL["yellow"]
    INK = PAL["ink"]
    ASP = PAL["asphalt"]

    # 1. Soft opaque contact shadows under cushion and corner tassels
    fill_ellipse_shadow(img, 15.8, 12.6, 9.2, 2.3, ASP[1], INK[0])
    fill_ellipse_shadow(img, 4.0, 8.2, 3.2, 1.3, ASP[1], INK[0])
    fill_ellipse_shadow(img, 27.5, 8.2, 3.2, 1.3, ASP[1], INK[0])
    fill_ellipse_shadow(img, 4.8, 13.8, 4.2, 1.5, ASP[1], INK[0])
    fill_ellipse_shadow(img, 26.8, 13.8, 4.2, 1.5, ASP[1], INK[0])

    ymap = {str(i): Y[i] for i in range(6)}

    # 2. Back oversized gold tassels spreading from upper corners to floor
    back_left_tassel = [
        "....000",
        ".000543",
        "0454242",
        "0535420",
        "042430.",
        ".0000..",
    ]
    draw_grid_map(img, 1, 3, back_left_tassel, ymap)

    back_right_tassel = [
        "000....",
        "342000.",
        "2314320",
        "0232420",
        ".023130",
        "..0000.",
    ]
    draw_grid_map(img, 24, 3, back_right_tassel, ymap)

    # 3. Low gilt base trim beneath cushion
    for x in range(11, 21):
        put(img, x, 13, Y[0])
    put(img, 10, 12, Y[0])
    put(img, 21, 12, Y[0])
    for x in range(11, 21):
        if x < 14:
            put(img, x, 12, Y[4])
        elif x < 18:
            put(img, x, 12, Y[3])
        else:
            put(img, x, 12, Y[2])

    # 4. Plump oval sapphire velvet cushion (top plane + front bolster)
    row_spans = {
        1: (11, 20),
        2: (9, 22),
        3: (7, 24),
        4: (6, 25),
        5: (6, 25),
        6: (6, 25),
        7: (6, 25),
        8: (6, 25),
        9: (7, 24),
        10: (8, 23),
        11: (10, 21),
    }

    inside = set()
    for y, (x0, x1) in row_spans.items():
        for x in range(x0, x1 + 1):
            inside.add((x, y))

    for (x, y) in inside:
        is_border = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in inside:
                is_border = True
                break
        if is_border:
            put(img, x, y, B[0])
            continue

        # Top plane vs waist piping vs front bolster
        # Curve of front oval rim:
        dx_c = (x - 15.5) / 9.5
        rim_y = 7.8 - 1.6 * (dx_c * dx_c)
        if abs(y - rim_y) <= 0.48 and 8 <= x <= 23:
            # Braided gold piping around the plump oval seam
            if x < 13:
                col = Y[4] if (x % 2 == 0) else Y[3]
            elif x < 19:
                col = Y[3] if (x % 2 == 0) else Y[2]
            else:
                col = Y[2] if (x % 2 == 1) else Y[1]
            put(img, x, y, col)
        elif y < rim_y:
            # Clearly visible 3/4 plump oval top plane (lit from top-left)
            light = (16.5 - x) * 0.08 + (5.2 - y) * 0.16
            if light > 0.62:
                col = B[5]
            elif light > 0.15:
                col = B[4]
            elif light > -0.35:
                col = B[3]
            else:
                col = B[2]
            put(img, x, y, col)
        else:
            # Front curved velvet bolster showing depth
            if x < 12:
                col = B[3] if y <= 9 else B[2]
            elif x < 18:
                col = B[3] if (y == 9 and x < 15) else B[2]
            else:
                col = B[1]
            put(img, x, y, col)

    # Velvet button tufting on top plane for plush volume
    put(img, 12, 4, B[2])
    put(img, 13, 4, Y[4])
    put(img, 11, 3, B[5])
    put(img, 12, 3, B[5])
    put(img, 13, 5, B[3])

    put(img, 18, 4, B[1])
    put(img, 19, 4, Y[3])
    put(img, 17, 3, B[4])
    put(img, 18, 3, B[4])
    put(img, 19, 5, B[2])

    # 5. Front oversized gold tassels cascading from front corners to brush the floor
    front_left_tassel = [
        ".....000.",
        "....05430",
        "....04320",
        "...045230",
        "..0542420",
        ".05424320",
        "043204310",
        "0000.0000",
    ]
    draw_grid_map(img, 1, 7, front_left_tassel, ymap)

    front_right_tassel = [
        ".000.....",
        "04320....",
        "03210....",
        "032430...",
        "0231340..",
        "02321340.",
        "013201320",
        "0000.0000",
    ]
    draw_grid_map(img, 22, 7, front_right_tassel, ymap)

    return img


def draw_gilt_disc_tray(img, cx, cy, rx, ry, rim_h):
    Y = PAL["yellow"]
    w, h = img.size

    # Rim front wall + top ellipse combined silhouette
    body = set()
    top_face = set()
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny_top = (y - cy) / ry
            if nx * nx + ny_top * ny_top <= 1.0:
                body.add((x, y))
                top_face.add((x, y))
            else:
                # Vertical extruded front rim
                for dy in range(1, rim_h + 1):
                    ny_prev = (y - dy - cy) / ry
                    if nx * nx + ny_prev * ny_prev <= 1.0:
                        body.add((x, y))
                        break

    for (x, y) in body:
        is_edge = any((x + dx, y + dy) not in body for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            put(img, x, y, Y[0])
            continue

        nx = (x - cx) / rx
        if (x, y) in top_face:
            ny = (y - cy) / ry
            # Brushed gold recessed tray surface with bright top-left rim
            r2 = nx * nx + ny * ny
            light = -nx * 0.55 - ny * 0.45
            if r2 > 0.72:
                col = Y[4] if light > 0.1 else (Y[3] if light > -0.25 else Y[2])
            else:
                col = Y[3] if light > 0.2 else (Y[2] if light > -0.25 else Y[1])
            put(img, x, y, col)
        else:
            # Front vertical gallery rim of the tray
            if nx < -0.35:
                col = Y[4]
            elif nx < 0.15:
                col = Y[3]
            elif nx < 0.55:
                col = Y[2]
            else:
                col = Y[1]
            put(img, x, y, col)


def draw_court_slipper(img, hx, hy, tx, ty, half_w, ramp, global_light):
    Y = PAL["yellow"]
    vx = tx - hx
    vy = ty - hy
    length = math.hypot(vx, vy)
    if length < 1e-5:
        return
    ux = vx / length
    uy = vy / length
    px = -uy
    py = ux

    min_x = int(math.floor(min(hx, tx) - half_w - 3))
    max_x = int(math.ceil(max(hx, tx) + half_w + 3))
    min_y = int(math.floor(min(hy, ty) - half_w - 3))
    max_y = int(math.ceil(max(hy, ty) + half_w + 3))

    fill_pts = set()
    meta = {}

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            dx = x - hx
            dy = y - hy
            s = dx * ux + dy * uy
            t = dx * px + dy * py
            if -0.2 <= s <= length + 0.15:
                u_norm = max(0.0, min(1.0, s / length))
                if u_norm < 0.22:
                    w_here = half_w * (0.65 + 0.35 * (u_norm / 0.22))
                elif u_norm < 0.55:
                    w_here = half_w
                else:
                    k = (1.0 - u_norm) / 0.45
                    w_here = max(0.32, half_w * (k ** 0.85))
                if abs(t) <= w_here:
                    fill_pts.add((x, y))
                    meta[(x, y)] = (u_norm, t / max(0.35, w_here))

    # Guarantee sharp connected pointed toe tip
    tip_x, tip_y = int(round(tx)), int(round(ty))
    pre_x, pre_y = int(round(tx - ux * 0.9)), int(round(ty - uy * 0.9))
    for pt, un in (((tip_x, tip_y), 1.0), ((pre_x, pre_y), 0.88)):
        if pt not in fill_pts:
            fill_pts.add(pt)
            meta[pt] = (un, 0.0)

    # 4-connected material-ramp dark outline
    outline_pts = set()
    for (x, y) in fill_pts:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + ox, y + oy)
            if nb not in fill_pts:
                outline_pts.add(nb)

    # Projecting pointed petal tip outline extension
    ext_tip = (int(round(tx + ux * 0.85)), int(round(ty + uy * 0.85)))
    if ext_tip not in fill_pts:
        outline_pts.add(ext_tip)

    for (x, y) in outline_pts:
        put(img, x, y, ramp[0])

    # Shade slipper interior: dark foot opening, satin vamp, pointed toe
    buckle_pt = None
    best_buckle_d = 999.0

    for (x, y) in fill_pts:
        u_norm, t_norm = meta[(x, y)]
        if 0.14 <= u_norm <= 0.48 and abs(t_norm) <= 0.62:
            # Hollow dark slipper opening
            put(img, x, y, ramp[0] if u_norm < 0.36 else ramp[1])
            continue

        # Track throat center for tiny gold buckle
        bd = abs(u_norm - 0.56) + abs(t_norm) * 0.45
        if bd < best_buckle_d:
            best_buckle_d = bd
            buckle_pt = (x, y)

        # Surface normal light from top-left (-0.7, -0.7)
        nx_w = ux * (u_norm - 0.4) + px * t_norm * 0.7
        ny_w = uy * (u_norm - 0.4) + py * t_norm * 0.7
        local_l = (-nx_w * 0.7 - ny_w * 0.7) * 0.55 + global_light * 0.45

        if local_l > 0.32:
            col = ramp[5]
        elif local_l > 0.04:
            col = ramp[4]
        elif local_l > -0.25:
            col = ramp[3]
        else:
            col = ramp[2]
        put(img, x, y, col)

    if buckle_pt is not None and best_buckle_d < 0.35:
        put(img, buckle_pt[0], buckle_pt[1], Y[5] if global_light >= 0 else Y[4])


def draw_gilt_column(img, x0, x1, y_top, y_bot, rings=()):
    Y = PAL["yellow"]
    for y in range(y_top, y_bot + 1):
        w_extra = 1 if y in rings else 0
        lx = x0 - w_extra
        rx = x1 + w_extra
        for x in range(lx, rx + 1):
            if x == lx or x == rx:
                put(img, x, y, Y[0])
            else:
                frac = (x - lx) / max(1.0, float(rx - lx))
                if frac < 0.3:
                    col = Y[4]
                elif frac < 0.55:
                    col = Y[5] if y in rings else Y[4]
                elif frac < 0.78:
                    col = Y[3]
                else:
                    col = Y[1]
                put(img, x, y, col)


def draw_court_dance_shoe_wheel():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    Y = PAL["yellow"]
    P = PAL["pink"]
    B = PAL["blue"]
    INK = PAL["ink"]
    ASP = PAL["asphalt"]

    cx = 15.5

    # 1. Opaque contact shadow beneath gilt pedestal
    fill_ellipse_shadow(img, 16.0, 44.3, 9.6, 2.3, ASP[1], INK[0])

    # 2. Flared gilt pedestal base + lower stem
    draw_gilt_disc_tray(img, cx, 42.3, 7.8, 2.3, 2)
    draw_gilt_disc_tray(img, cx, 41.2, 5.0, 1.5, 1)
    draw_gilt_column(img, 13, 18, 37, 41, rings=(39,))

    # 3. Lower round tray + 10 radial court slippers with projecting pointed toes
    low_cy = 30.2
    draw_gilt_disc_tray(img, cx, low_cy, 10.2, 4.6, 2)

    lower_angles = [252, 288, 216, 324, 180, 0, 142, 38, 108, 72]
    # Sort back-to-front by toe y, painting central column between back and front slippers
    lower_specs = []
    for idx, deg in enumerate(lower_angles):
        rad = math.radians(deg)
        cs = math.cos(rad)
        sn = math.sin(rad)
        hx = cx + cs * 3.4
        hy = low_cy + sn * 1.7
        tx = cx + cs * 13.7
        ty = low_cy + sn * 7.8
        # Alternate rose satin and sapphire silk slippers systematically around rim
        ring_order = [0, 38, 72, 108, 142, 180, 216, 252, 288, 324].index(deg)
        ramp = P if (ring_order % 2 == 0) else B
        g_light = -cs * 0.55 - sn * 0.45
        lower_specs.append((ty, deg, hx, hy, tx, ty, ramp, g_light))

    lower_specs.sort(key=lambda item: item[0])

    for spec in lower_specs:
        _, deg, hx, hy, tx, ty, ramp, g_light = spec
        if ty <= low_cy + 0.5:
            draw_court_slipper(img, hx, hy, tx, ty, 1.38, ramp, g_light)

    # Central column rising from center of lower tray up to upper tray
    fill_ellipse_shadow(img, 16.0, 30.2, 3.8, 1.7, Y[1], Y[0])
    draw_gilt_column(img, 13, 18, 20, 29, rings=(24, 28))
    for x in range(14, 18):
        put(img, x, 29, Y[0])

    for spec in lower_specs:
        _, deg, hx, hy, tx, ty, ramp, g_light = spec
        if ty > low_cy + 0.5:
            draw_court_slipper(img, hx, hy, tx, ty, 1.42, ramp, g_light)

    # 4. Upper round tray + 8 radial court slippers with projecting pointed toes
    up_cy = 15.2
    draw_gilt_disc_tray(img, cx, up_cy, 8.4, 3.8, 2)

    upper_ring = [0, 42, 74, 106, 138, 180, 222, 318]
    upper_specs = []
    for idx, deg in enumerate(upper_ring):
        rad = math.radians(deg)
        cs = math.cos(rad)
        sn = math.sin(rad)
        hx = cx + cs * 3.1
        hy = up_cy + sn * 1.5
        tx = cx + cs * 11.6
        ty = up_cy + sn * 6.5
        ramp = B if (idx % 2 == 0) else P
        g_light = -cs * 0.55 - sn * 0.45
        upper_specs.append((ty, deg, hx, hy, tx, ty, ramp, g_light))

    upper_specs.sort(key=lambda item: item[0])

    for spec in upper_specs:
        _, deg, hx, hy, tx, ty, ramp, g_light = spec
        if ty <= up_cy + 0.5:
            draw_court_slipper(img, hx, hy, tx, ty, 1.32, ramp, g_light)

    # Central finial post anchoring the stout carrying loop
    fill_ellipse_shadow(img, 15.8, 15.2, 3.4, 1.5, Y[1], Y[0])
    draw_gilt_column(img, 13, 18, 9, 15, rings=(10, 14))
    for x in range(14, 18):
        put(img, x, 15, Y[0])

    for spec in upper_specs:
        _, deg, hx, hy, tx, ty, ramp, g_light = spec
        if ty > up_cy + 0.5:
            draw_court_slipper(img, hx, hy, tx, ty, 1.36, ramp, g_light)

    # 5. Stout central carrying loop at the top (binary alpha hole inside ring)
    ymap = {str(i): Y[i] for i in range(6)}
    loop_map = [
        "...000000...",
        ".0055443200.",
        "055400003210",
        "0540....0310",
        "0430....0210",
        "0430....0210",
        "032400002110",
        ".0034432100.",
        "...045320...",
    ]
    draw_grid_map(img, 10, 1, loop_map, ymap)

    return img


def draw_royal_scalloped_letter_box():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    B = PAL["blue"]
    N = PAL["navy"]
    Y = PAL["yellow"]
    W = PAL["white"]
    INK = PAL["ink"]
    ASP = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the low chest
    for y in range(28, 31):
        for x in range(2, 30):
            if (x in (2, 29)) and (y in (28, 30)):
                continue
            if 4 <= x <= 27 and y in (28, 29):
                put(img, x, y, INK[0])
            else:
                put(img, x, y, ASP[1])

    # 2. Low blue dispatch chest front body (x=3..28, y=19..29)
    for y in range(19, 30):
        for x in range(3, 29):
            if x == 3 or x == 28 or y == 29:
                put(img, x, y, B[0])
            elif x == 4:
                put(img, x, y, B[3])
            elif x == 5:
                put(img, x, y, B[2])
            elif x == 27:
                put(img, x, y, B[1])
            elif x == 26:
                put(img, x, y, B[1] if y > 23 else B[2])
            elif y == 28:
                put(img, x, y, B[1])
            else:
                # Recessed front blue panel shaded top-left to bottom-right
                if x < 13:
                    col = B[3] if (y == 24 and 7 <= x <= 10) else B[2]
                elif x < 19:
                    col = B[2] if y < 26 else B[1]
                else:
                    col = B[1]
                put(img, x, y, col)

    # Sturdy brass corner feet on left and right base
    ymap = {str(i): Y[i] for i in range(6)}
    left_foot = [
        "0000",
        "0430",
        "0320",
        "0000",
    ]
    right_foot = [
        "0000",
        "0320",
        "0210",
        "0000",
    ]
    draw_grid_map(img, 3, 27, left_foot, ymap)
    draw_grid_map(img, 25, 27, right_foot, ymap)

    # 3. Sloping scalloped lid (y=11..21, x=2..29)
    # 5 symmetric scallop lobes along x=2..29:
    scallop_bot = {
        2: 19,
        3: 20, 4: 21, 5: 21, 6: 20,
        7: 19,
        8: 20, 9: 21, 10: 21, 11: 20,
        12: 19,
        13: 20, 14: 21, 15: 21, 16: 21, 17: 21, 18: 20,
        19: 19,
        20: 20, 21: 21, 22: 21, 23: 20,
        24: 19,
        25: 20, 26: 21, 27: 21, 28: 20,
        29: 19,
    }

    # Back quill rail / flat rear deck (y=11..13, x=3..28)
    for x in range(3, 29):
        put(img, x, 11, B[0])
        if x == 3 or x == 28:
            put(img, x, 12, B[0])
            put(img, x, 13, B[0])
        else:
            put(img, x, 12, B[4] if x < 18 else B[3])
            put(img, x, 13, B[1] if x % 6 != 0 else Y[3])

    # Main sloping scalloped lid top plane (y=13..21, x=2..29)
    notches = (7, 12, 19, 24)
    for x in range(2, 30):
        yb = scallop_bot[x]
        # Scalloped drop shadow cast onto front chest face
        if 4 <= x <= 27:
            put(img, x, yb + 1, N[0])
            if yb == 21 and x not in (13, 14, 15, 16, 17, 18):
                put(img, x, yb + 2, B[1])

        for y in range(13, yb + 1):
            if x == 2 or x == 29 or y == 13 or y == yb:
                if y == 13 and 4 <= x <= 27:
                    put(img, x, y, B[1])
                else:
                    put(img, x, y, B[0])
                continue

            # Rounded front scallop lip highlight
            if y == yb - 1:
                if x < 13:
                    put(img, x, y, B[5])
                elif x < 23:
                    put(img, x, y, B[4])
                else:
                    put(img, x, y, B[3])
                continue

            # Vertical scallop flute creases leading into the notches
            if x in notches and y >= 15:
                put(img, x, y, B[2] if x < 15 else B[1])
                continue
            if (x - 1) in notches and y >= 15:
                put(img, x, y, B[5] if x < 16 else B[4])
                continue

            # Top-left to bottom-right sloping lid shading
            light = (16.0 - x) * 0.05 + (17.0 - y) * 0.18
            if light > 0.65:
                col = B[5]
            elif light > 0.12:
                col = B[4]
            elif light > -0.38:
                col = B[3]
            else:
                col = B[2]
            put(img, x, y, col)

    # Subtle inlaid gold pinstripe near upper lid edge
    for x in range(5, 27):
        put(img, x, 14, Y[4] if x < 14 else (Y[3] if x < 21 else Y[2]))

    # 4. Crescent brass catch centered on the front face (x=12..19, y=21..27)
    crescent_map = [
        "...00...",
        "00.43.00",
        "05000030",
        "04500320",
        "03543210",
        ".034310.",
        "..0000..",
    ]
    draw_grid_map(img, 12, 21, crescent_map, ymap)

    # 5. Three broad white quills planted in brass sockets along the back edge
    for sx in (7, 14, 21):
        put(img, sx, 11, Y[0])
        put(img, sx + 1, 11, Y[4] if sx < 20 else Y[3])
        put(img, sx + 2, 11, Y[2])
        put(img, sx + 3, 11, Y[0])
        put(img, sx, 12, Y[0])
        put(img, sx + 1, 12, Y[3] if sx < 20 else Y[2])
        put(img, sx + 2, 12, Y[1])
        put(img, sx + 3, 12, Y[0])

    wmap = {str(i): W[i] for i in range(7)}

    left_quill = [
        ".000...",
        "06640..",
        "065630.",
        "0546420",
        ".066430",
        "0554620",
        ".054630",
        "..04620",
        "...0630",
    ]
    draw_grid_map(img, 4, 2, left_quill, wmap)

    center_quill = [
        "..00..",
        ".0650.",
        "066530",
        "065640",
        "05640.",
        "065630",
        "056420",
        "046320",
        ".05630",
        ".0630.",
    ]
    draw_grid_map(img, 13, 1, center_quill, wmap)

    right_quill = [
        "...000.",
        "..06530",
        ".056420",
        "0546320",
        "056420.",
        "0464310",
        "045320.",
        "04520..",
        "0520...",
    ]
    draw_grid_map(img, 21, 2, right_quill, wmap)

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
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
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    random.seed(12345)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    # Touch ImageDraw to confirm PIL drawing availability per contract
    _ = ImageDraw

    sprites = [
        ("fa-royal-tassel-footrest", (32, 16), draw_royal_tassel_footrest()),
        ("fa-court-dance-shoe-wheel", (32, 48), draw_court_dance_shoe_wheel()),
        ("fa-royal-scalloped-letter-box", (32, 32), draw_royal_scalloped_letter_box()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()