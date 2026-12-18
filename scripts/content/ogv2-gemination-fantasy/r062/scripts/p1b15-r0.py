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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def new_grid(w, h):
    return [[None for _ in range(w)] for _ in range(h)]


def set_px(grid, x, y, col):
    h = len(grid)
    w = len(grid[0])
    if 0 <= x < w and 0 <= y < h:
        grid[y][x] = col


def outline_part(part, outline_col):
    h = len(part)
    w = len(part[0])
    out = [row[:] for row in part]
    for y in range(h):
        for x in range(w):
            if part[y][x] is None:
                continue
            is_edge = (x == 0 or x == w - 1 or y == 0 or y == h - 1)
            if not is_edge:
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    if part[y + dy][x + dx] is None:
                        is_edge = True
                        break
            if is_edge:
                out[y][x] = outline_col
    return out


def merge_grid(dst, src):
    h = len(dst)
    w = len(dst[0])
    for y in range(h):
        for x in range(w):
            if src[y][x] is not None:
                dst[y][x] = src[y][x]


def grid_to_image(grid):
    h = len(grid)
    w = len(grid[0])
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    for y in range(h):
        for x in range(w):
            if grid[y][x] is not None:
                px[x, y] = grid[y][x]
    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            raise ValueError(f"RGB {(r, g, b)} at pixel index {idx} is not in locked palette")


def draw_plum_bell():
    w, h = 32, 32
    canvas = new_grid(w, h)
    ink = PAL["ink"]
    red = PAL["red"]
    yel = PAL["yellow"]
    cha = PAL["cha"]

    # 1. Soft contact shadow under crimson pad
    for y in range(24, 31):
        for x in range(2, 31):
            dx = (x + 0.5 - 16.3) / 14.0
            dy = (y + 0.5 - 27.2) / 3.5
            d = dx * dx + dy * dy
            if d <= 1.0:
                set_px(canvas, x, y, ink[0] if d <= 0.72 else ink[1])

    # 2. Plush crimson pad (3/4 top surface + thick front bolster)
    pad = new_grid(w, h)
    cx_p, cy_p = 15.5, 22.0
    rx_p, ry_p = 13.5, 5.5
    for y in range(15, 30):
        for x in range(1, 31):
            px_c, py_c = x + 0.5, y + 0.5
            in_top = ((px_c - cx_p) / rx_p) ** 2 + ((py_c - cy_p) / ry_p) ** 2 <= 1.0
            in_body = False
            for shift in (1.0, 2.0, 3.0):
                if ((px_c - cx_p) / rx_p) ** 2 + ((py_c - (cy_p + shift)) / ry_p) ** 2 <= 1.0:
                    in_body = True
                    break
            if in_top:
                nx = (px_c - cx_p) / rx_p
                ny = (py_c - cy_p) / ry_p
                r_top = math.hypot(nx, ny)
                # Sunken depression shadow around the 5-lobed bell mouth
                bell_dx = (px_c - 15.5) / 11.4
                bell_dy = (py_c - 20.0) / 5.7
                if bell_dx * bell_dx + bell_dy * bell_dy <= 1.0:
                    col = red[1]
                else:
                    light = -0.65 * nx - 0.55 * ny
                    if r_top > 0.80 and ny > 0.15 and nx < 0.35:
                        col = red[4]  # Rolled plush front-left bolster highlight
                    elif light > 0.32:
                        col = red[4]
                    elif light > -0.10:
                        col = red[3]
                    else:
                        col = red[2]
                set_px(pad, x, y, col)
            elif in_body:
                nx = (px_c - cx_p) / rx_p
                tuft = (x in (8, 13, 18, 23))
                if tuft:
                    col = red[1]
                elif nx < -0.25:
                    col = red[3]
                elif nx < 0.25:
                    col = red[2]
                else:
                    col = red[1]
                set_px(pad, x, y, col)

    pad = outline_part(pad, red[0])
    # Gold brocade stitch dots along inner bolster rim
    for bx, by in ((5, 24), (9, 26), (13, 27), (18, 27), (22, 26), (26, 24)):
        if pad[by][bx] is not None and pad[by][bx] != red[0]:
            pad[by][bx] = yel[3]
    merge_grid(canvas, pad)

    # 3. Plum-blossom bronze bell with 5 flared lobes around mouth
    bell = new_grid(w, h)
    t_hit = [[-1.0 for _ in range(w)] for _ in range(h)]
    th_hit = [[0.0 for _ in range(w)] for _ in range(h)]

    steps = 60
    for s in range(steps + 1):
        t = s / float(steps)
        cy = 10.2 + 9.4 * (t ** 1.05)
        waist = 1.0 + 0.10 * math.sin(min(1.0, t / 0.6) * math.pi)
        flare = max(0.0, (t - 0.48) / 0.52) ** 1.45
        rx = 6.1 * waist + 4.5 * flare
        ry = 3.5 * waist + 1.8 * flare

        for y in range(5, 27):
            for x in range(3, 29):
                dx = (x + 0.5 - 15.5) / rx
                dy = (y + 0.5 - cy) / ry
                r = math.hypot(dx, dy)
                theta = math.atan2(dy, dx)
                lobe = abs(math.cos(2.5 * (theta - math.pi * 0.5))) ** 0.72
                lobe_amp = 0.13 + 0.34 * (t ** 1.35)
                base_amp = 0.90 - 0.15 * (t ** 1.2)
                max_r = base_amp + lobe_amp * lobe
                if r <= max_r:
                    # Later t (closer/lower mouth sections) overwrites where front wall descends
                    if t_hit[y][x] < 0.0 or (y + 0.5 >= cy - 0.3):
                        t_hit[y][x] = t
                        th_hit[y][x] = theta

    # Explicitly stamp the 3/4 top crown plane (t = 0) so the 40% visible top plane is crisp
    top_mask = [[False for _ in range(w)] for _ in range(h)]
    for y in range(5, 16):
        for x in range(6, 26):
            dx = (x + 0.5 - 15.5) / 6.3
            dy = (y + 0.5 - 10.0) / 3.6
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            lobe = abs(math.cos(2.5 * (theta - math.pi * 0.5))) ** 0.75
            if r <= 0.88 + 0.15 * lobe:
                top_mask[y][x] = True
                if bell[y][x] is None:
                    t_hit[y][x] = 0.0
                    th_hit[y][x] = theta

    for y in range(5, 27):
        for x in range(3, 29):
            t = t_hit[y][x]
            if t < 0.0 and not top_mask[y][x]:
                continue
            if top_mask[y][x]:
                dx = (x + 0.5 - 15.5) / 6.3
                dy = (y + 0.5 - 10.0) / 3.6
                r = math.hypot(dx, dy)
                theta = math.atan2(dy, dx)
                lobe = abs(math.cos(2.5 * (theta - math.pi * 0.5))) ** 0.75
                max_r = 0.88 + 0.15 * lobe
                light = -0.55 * dx - 0.55 * dy
                # Raised 5-petal plum-blossom shoulder molding on top plane
                if max_r - 0.24 <= r <= max_r - 0.04:
                    col = cha[7] if light > 0.05 else (cha[6] if light > -0.3 else cha[5])
                elif r < 0.45:
                    col = cha[3]  # Shallow shadow around square loop collar
                else:
                    col = cha[6] if light > 0.15 else (cha[5] if light > -0.25 else cha[4])
                set_px(bell, x, y, col)
            else:
                theta = th_hit[y][x]
                lobe_val = math.cos(2.5 * (theta - math.pi * 0.5))
                valley = abs(lobe_val) < 0.20
                # Normal combines cylinder azimuth with local 5-lobe petal curvature
                petal_slope = -math.sin(5.0 * (theta - math.pi * 0.5)) * 0.32
                nx = math.cos(theta) + petal_slope * (-math.sin(theta))
                ny = math.sin(theta) * 0.45
                light = -0.78 * nx - 0.35 * ny

                if valley and t > 0.18:
                    col = cha[1] if light < 0.0 else cha[2]
                elif 0.40 <= t <= 0.47:
                    # Cast horizontal temple-bell band
                    col = cha[6] if light > 0.25 else (cha[4] if light > -0.2 else cha[2])
                elif t > 0.87:
                    # Flared plum-blossom mouth lip catches upward light
                    col = cha[7] if light > 0.30 else (cha[6] if light > -0.10 else (cha[4] if light > -0.45 else cha[3]))
                else:
                    if light > 0.52:
                        col = cha[7]
                    elif light > 0.22:
                        col = cha[6]
                    elif light > -0.08:
                        col = cha[5]
                    elif light > -0.36:
                        col = cha[4]
                    elif light > -0.62:
                        col = cha[3]
                    else:
                        col = cha[2]
                set_px(bell, x, y, col)

    # Crown rim highlight separating 3/4 top plane from front bell wall
    for x in range(9, 23):
        for y in range(11, 15):
            if top_mask[y][x] and y + 1 < h and not top_mask[y + 1][x] and bell[y + 1][x] is not None:
                bell[y][x] = cha[7] if x < 16 else cha[5]

    bell = outline_part(bell, cha[0])
    merge_grid(canvas, bell)

    # 4. Square carrying loop on top (3/4 chunky bronze arch + clear rectangular hole)
    # Mounting collar boss on top plane
    for x in range(10, 22):
        set_px(canvas, x, 8, cha[0] if x in (10, 21) else (cha[6] if x < 16 else cha[4]))
        set_px(canvas, x, 9, cha[1] if x not in (10, 21) else cha[0])

    # Outer square loop: x=10..21 (12px wide), y=1..8 (8px tall), inner hole x=14..17, y=4..6
    for y in range(1, 8):
        for x in range(10, 22):
            in_hole = (14 <= x <= 17 and 4 <= y <= 6)
            if in_hole:
                if y <= 5:
                    canvas[y][x] = None  # Genuine see-through square opening above bell horizon
                else:
                    canvas[y][x] = cha[3] if x < 16 else cha[2]  # Bell crown visible through lower hole
                continue

            # Outlines on outer perimeter and inner hole edges
            if y == 1 or x == 10 or x == 21:
                set_px(canvas, x, y, cha[0])
            elif y == 3 and 14 <= x <= 17:
                set_px(canvas, x, y, cha[0])
            elif 4 <= y <= 6 and x in (13, 18):
                set_px(canvas, x, y, cha[0])
            elif y == 7 and 14 <= x <= 17:
                set_px(canvas, x, y, cha[1])
            elif y == 2:
                # Bright 3/4 top plane of square carrying loop
                set_px(canvas, x, y, cha[7] if x <= 16 else cha[6])
            elif y == 3:
                set_px(canvas, x, y, cha[5] if x <= 15 else cha[4])
            else:
                # Vertical square posts
                if x == 11:
                    set_px(canvas, x, y, cha[6])
                elif x == 12:
                    set_px(canvas, x, y, cha[4])
                elif x == 19:
                    set_px(canvas, x, y, cha[5])  # Catches top-left light inside square arch
                elif x == 20:
                    set_px(canvas, x, y, cha[3])

    return grid_to_image(canvas)


def draw_lamp_bearer():
    w, h = 32, 48
    canvas = new_grid(w, h)
    ink = PAL["ink"]
    pav = PAL["pavement"]
    con = PAL["concrete"]
    aka = PAL["aka"]
    ora = PAL["orange"]
    yel = PAL["yellow"]

    # 1. Soft contact shadow under round plinth
    for y in range(41, 47):
        for x in range(3, 30):
            dx = (x + 0.5 - 16.8) / 12.6
            dy = (y + 0.5 - 43.8) / 2.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                set_px(canvas, x, y, ink[0] if d <= 0.74 else ink[1])

    # 2. Round carved stone plinth (stepped base + broad 3/4 circular top plane)
    plinth = new_grid(w, h)
    cx_b, cy_top = 16.0, 38.0
    rx_top, ry_top = 10.5, 3.8
    for y in range(33, 46):
        for x in range(4, 29):
            px_c, py_c = x + 0.5, y + 0.5
            d_top = ((px_c - cx_b) / rx_top) ** 2 + ((py_c - cy_top) / ry_top) ** 2
            in_drum = False
            for s in (1.0, 2.0, 3.0):
                if ((px_c - cx_b) / rx_top) ** 2 + ((py_c - (cy_top + s)) / ry_top) ** 2 <= 1.0:
                    in_drum = True
                    break
            in_foot = False
            for s in (3.2, 4.2, 5.0):
                if ((px_c - cx_b) / 11.4) ** 2 + ((py_c - (cy_top + s)) / 3.9) ** 2 <= 1.0:
                    in_foot = True
                    break

            if d_top <= 1.0:
                nx = (px_c - cx_b) / rx_top
                ny = (py_c - cy_top) / ry_top
                r = math.hypot(nx, ny)
                # Engraved circular ring on plinth top plane
                if 0.72 <= r <= 0.83:
                    col = pav[3] if nx < 0 else pav[2]
                elif r > 0.84 and ny > 0.1:
                    col = pav[6] if nx < -0.1 else (pav[5] if nx < 0.35 else pav[4])
                else:
                    light = -0.6 * nx - 0.4 * ny
                    col = pav[5] if light > 0.18 else (pav[4] if light > -0.22 else pav[3])
                # Contact shadow directly beneath the child's bare feet & robe
                if ((px_c - 12.2) / 3.0) ** 2 + ((py_c - 38.4) / 1.6) ** 2 <= 1.0:
                    col = pav[1]
                elif ((px_c - 20.5) / 3.0) ** 2 + ((py_c - 38.4) / 1.6) ** 2 <= 1.0:
                    col = pav[1]
                elif ((px_c - 16.8) / 4.8) ** 2 + ((py_c - 37.2) / 1.8) ** 2 <= 1.0:
                    col = pav[2]
                set_px(plinth, x, y, col)
            elif in_drum:
                nx = (px_c - cx_b) / rx_top
                flute = (x in (8, 12, 16, 20, 24))
                if flute:
                    col = pav[2] if nx < 0.1 else pav[1]
                elif nx < -0.35:
                    col = pav[4]
                elif nx < 0.10:
                    col = pav[3]
                elif nx < 0.55:
                    col = pav[2]
                else:
                    col = pav[1]
                set_px(plinth, x, y, col)
            elif in_foot:
                nx = (px_c - cx_b) / 11.4
                if nx < -0.30:
                    col = pav[5]
                elif nx < 0.15:
                    col = pav[3]
                elif nx < 0.55:
                    col = pav[2]
                else:
                    col = pav[1]
                set_px(plinth, x, y, col)

    plinth = outline_part(plinth, pav[0])
    merge_grid(canvas, plinth)

    # 3. Pale stone child (barefoot on plinth, lifting wide copper bowl above left shoulder)
    child = new_grid(w, h)

    # Bare ankles & bare feet with distinct pale toes resting on plinth top plane
    # Left bare foot (x=10..14, y=35..39)
    for y in range(35, 40):
        for x in range(9, 15):
            if y == 35 and 11 <= x <= 14:
                set_px(child, x, y, con[3] if x == 14 else con[4])
            elif y == 36 and 11 <= x <= 14:
                set_px(child, x, y, con[5] if x <= 12 else con[4])
            elif y == 37 and 10 <= x <= 14:
                set_px(child, x, y, con[6] if x <= 12 else con[4])
            elif y == 38 and 9 <= x <= 14:
                set_px(child, x, y, con[6] if x in (10, 11, 12) else con[4])
            elif y == 39 and 9 <= x <= 13:
                set_px(child, x, y, con[0])

    # Right bare foot (x=18..23, y=35..39)
    for y in range(35, 40):
        for x in range(18, 24):
            if y == 35 and 18 <= x <= 21:
                set_px(child, x, y, con[3] if x >= 20 else con[4])
            elif y == 36 and 18 <= x <= 21:
                set_px(child, x, y, con[5] if x == 19 else con[3])
            elif y == 37 and 18 <= x <= 22:
                set_px(child, x, y, con[5] if x <= 20 else con[3])
            elif y == 38 and 18 <= x <= 23:
                set_px(child, x, y, con[6] if x == 19 else (con[5] if x in (20, 21) else con[3]))
            elif y == 39 and 19 <= x <= 23:
                set_px(child, x, y, con[0])

    # Carved temple acolyte robe & torso (y=20..35)
    for y in range(20, 36):
        t = (y - 20) / 15.0
        half_w = 4.6 + 2.1 * t
        cx_r = 16.8
        for x in range(9, 26):
            dx = (x + 0.5 - cx_r) / half_w
            if abs(dx) <= 1.0:
                if y == 35:
                    col = con[1]  # Recessed robe hem shadow above bare ankles
                elif y in (26, 27):
                    # Carved waist sash
                    col = con[6] if dx < -0.2 else (con[5] if dx < 0.35 else con[3])
                else:
                    # Draped vertical robe folds
                    pleat = (x in (14, 18, 21)) and y >= 28
                    if pleat:
                        col = con[3] if dx < 0.1 else con[2]
                    elif dx < -0.40:
                        col = con[6]
                    elif dx < 0.12:
                        col = con[5]
                    elif dx < 0.58:
                        col = con[4]
                    else:
                        col = con[2]
                # Slight cast shadow under the uplifted copper bowl on left shoulder
                if y <= 22 and x <= 14:
                    col = con[3]
                set_px(child, x, y, col)

    # Outer left arm rising beside shoulder up to Left Hand (x=4..12, y=11..22)
    left_arm_pts = [
        (11, 21), (10, 20), (8, 19), (7, 18), (6, 17), (6, 15), (6, 13), (6, 12)
    ]
    for ax, ay in left_arm_pts:
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                px_x, px_y = ax + dx, ay + dy
                col = con[6] if dx <= 0 else (con[5] if dy <= 0 else con[3])
                set_px(child, px_x, px_y, col)

    # Round pale stone child head in 3/4 view (x=16..26, y=11..22)
    hx, hy = 20.8, 17.6
    for y in range(12, 23):
        for x in range(16, 27):
            dx = (x + 0.5 - hx) / 4.7
            dy = (y + 0.5 - hy) / 4.7
            if dx * dx + dy * dy <= 1.0:
                light = -0.65 * dx - 0.65 * dy
                if light > 0.25:
                    col = con[6]
                elif light > -0.20:
                    col = con[5]
                elif light > -0.55:
                    col = con[4]
                else:
                    col = con[3]
                set_px(child, x, y, col)

    # Carved acolyte stone topknot bun on top plane of cranium
    for y in range(11, 14):
        for x in range(19, 23):
            set_px(child, x, y, con[6] if x <= 20 else con[4])

    # Small right stone ear
    set_px(child, 25, 17, con[4])
    set_px(child, 25, 18, con[3])

    child = outline_part(child, con[0])

    # Calm carved temple-statue face details & chin separation crease
    set_px(child, 18, 18, con[1])  # Left closed eye
    set_px(child, 19, 18, con[2])
    set_px(child, 22, 18, con[1])  # Right closed eye
    set_px(child, 23, 18, con[2])
    set_px(child, 20, 18, con[6])  # Nose bridge highlight
    set_px(child, 20, 19, con[6])
    set_px(child, 20, 20, con[3])  # Tiny serene mouth shadow
    for x in range(18, 24):
        if child[22][x] is not None and child[22][x] != con[0]:
            child[22][x] = con[2]  # Chin shadow over chest

    # Right arm reaching diagonally across chest (below chin) and rising to Right Hand!
    right_arm = new_grid(w, h)
    right_arm_pts = [
        (23, 23), (21, 23), (19, 23), (17, 23), (15, 22), (14, 20), (14, 18), (14, 16), (14, 14), (14, 12)
    ]
    for ax, ay in right_arm_pts:
        for dy in range(-1, 2):
            for dx in range(-1, 2):
                if ay >= 22 and dy == -1 and ax >= 18:
                    continue
                col = con[6] if (dy <= 0 and dx <= 0) else (con[5] if dy <= 0 else con[3])
                set_px(right_arm, ax + dx, ay + dy, col)

    # Soft stone crease along lower edge of crossing arm, dark outline on exterior
    for y in range(10, 26):
        for x in range(12, 26):
            if right_arm[y][x] is None:
                continue
            ext_edge = False
            int_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if right_arm[ny][nx] is None:
                    if child[ny][nx] is None:
                        ext_edge = True
                    elif dy == 1 or (dx == 1 and y < 21):
                        int_edge = True
            if ext_edge:
                right_arm[y][x] = con[0]
            elif int_edge:
                right_arm[y][x] = con[1]

    merge_grid(child, right_arm)
    # Toe separator accents on bare feet
    set_px(child, 10, 38, con[6])
    set_px(child, 11, 37, con[3])
    set_px(child, 12, 38, con[6])
    set_px(child, 19, 38, con[6])
    set_px(child, 20, 37, con[3])
    set_px(child, 21, 38, con[5])

    merge_grid(canvas, child)

    # 4. Wide copper lamp bowl lifted above left shoulder (x=1..19, y=2..13)
    bowl = new_grid(w, h)
    bx_c, by_c = 10.0, 6.2
    rx_b, ry_b = 9.0, 3.6

    # Curved copper bowl belly & pedestal foot ring (y=6..13)
    for y in range(6, 14):
        t = (y - 6.0) / 7.0
        cur_rx = 8.8 * ((1.0 - t) ** 0.58) + 3.4 * t
        if y == 13:
            cur_rx = 4.0  # Molded copper base ring
        for x in range(1, 20):
            dx = (x + 0.5 - bx_c) / max(1.0, cur_rx)
            if abs(dx) <= 1.0:
                if dx < -0.52:
                    col = aka[6]
                elif dx < -0.22:
                    col = aka[7]  # Hammered copper specular gleam
                elif dx < 0.12:
                    col = aka[5]
                elif dx < 0.45:
                    col = aka[4]
                elif dx < 0.75:
                    col = aka[2]
                else:
                    col = aka[1]
                if y == 12:
                    col = aka[2]  # Neck crease above foot ring
                set_px(bowl, x, y, col)

    # Wide 3/4 elliptical top plane & open copper basin (y=2..10)
    for y in range(2, 11):
        for x in range(1, 20):
            nx = (x + 0.5 - bx_c) / rx_b
            ny = (y + 0.5 - by_c) / ry_b
            r = math.hypot(nx, ny)
            if r <= 1.0:
                in_nx = (x + 0.5 - bx_c) / 7.1
                in_ny = (y + 0.5 - (by_c + 0.15)) / 2.4
                r_in = math.hypot(in_nx, in_ny)
                if r_in > 1.0:
                    # Thick rolled copper rim
                    light = -0.6 * nx - 0.5 * ny
                    if ny > 0.2 and nx < 0.3:
                        col = aka[7]
                    elif light > 0.2:
                        col = aka[7]
                    elif light > -0.25:
                        col = aka[6]
                    else:
                        col = aka[4]
                else:
                    # Concave copper interior + warm lamp oil & central copper wick nozzle
                    oil_r = math.hypot((x + 0.5 - bx_c) / 4.6, (y + 0.5 - (by_c + 0.45)) / 1.35)
                    if oil_r <= 1.0:
                        col = ora[4] if in_nx < 0.1 else ora[3]
                    else:
                        # Concave wall catches top-left light on opposite (bottom-right) side
                        wall_light = 0.65 * in_nx + 0.50 * in_ny
                        col = aka[6] if wall_light > 0.30 else (aka[4] if wall_light > -0.15 else aka[2])
                set_px(bowl, x, y, col)

    bowl = outline_part(bowl, aka[0])
    # Tiny glowing wick nozzle at center of oil pool
    set_px(bowl, 10, 6, yel[5])
    set_px(bowl, 9, 6, yel[4])
    set_px(bowl, 10, 7, aka[6])
    merge_grid(canvas, bowl)

    # Overdraw both pale stone hands' fingers gripping the front lower edge of the copper bowl
    for hx_start in (4, 13):
        for dx in range(4):
            fx = hx_start + dx
            if dx in (0, 3):
                set_px(canvas, fx, 12, con[0])
                set_px(canvas, fx, 13, con[0])
            else:
                set_px(canvas, fx, 11, con[0])
                set_px(canvas, fx, 12, con[6] if dx == 1 else con[5])
                set_px(canvas, fx, 13, con[5] if dx == 1 else con[4])

    return grid_to_image(canvas)


def draw_sunflower_screen():
    w, h = 32, 48
    canvas = new_grid(w, h)
    ink = PAL["ink"]
    wood = PAL["wood"]
    ora = PAL["orange"]

    # 1. Grounded contact shadow under two splayed walnut feet & cradle
    for y in range(40, 47):
        for x in range(1, 31):
            d_left = ((x + 0.5 - 6.8) / 5.6) ** 2 + ((y + 0.5 - 43.5) / 2.6) ** 2
            d_right = ((x + 0.5 - 25.2) / 5.6) ** 2 + ((y + 0.5 - 43.5) / 2.6) ** 2
            d_mid = ((x + 0.5 - 16.0) / 10.5) ** 2 + ((y + 0.5 - 42.2) / 2.0) ** 2
            d = min(d_left, d_right, d_mid)
            if d <= 1.0:
                set_px(canvas, x, y, ink[0] if d <= 0.70 else ink[1])

    # 2. Rear splayed walnut foot toes + horizontal cradle stretcher beam
    stand_back = new_grid(w, h)
    # Rear splayed walnut toes (y=32..37)
    for y in range(32, 38):
        for x in range(5, 11):
            set_px(stand_back, x, y, wood[5] if y <= 34 else wood[3])
        for x in range(21, 27):
            set_px(stand_back, x, y, wood[4] if y <= 34 else wood[2])

    # Horizontal walnut stretcher cradle bar between the two feet (x=7..24, y=35..40)
    for y in range(35, 41):
        for x in range(7, 25):
            if y <= 37:
                # 3px visible 3/4 horizontal top shelf of cradle beam
                in_shadow = (12 <= x <= 19)
                set_px(stand_back, x, y, wood[3] if in_shadow else (wood[6] if x < 12 else wood[5]))
            else:
                # Front vertical face of stretcher
                set_px(stand_back, x, y, wood[3] if x < 14 else wood[2])

    stand_back = outline_part(stand_back, wood[0])
    merge_grid(canvas, stand_back)

    # 3. Broad disk of amber silk + 12 chunky carved walnut petals with 4px 3/4 top thickness
    cx, cy = 15.5, 21.0
    rx_s, ry_s = 8.2, 7.5

    def petal_ring_hit(px_c, py_c, center_y):
        nx = (px_c - cx) / rx_s
        ny = (py_c - center_y) / ry_s
        r = math.hypot(nx, ny)
        theta = math.atan2(ny, nx)
        # 12 chunky carved petals around 360 degrees
        sector = ((theta + math.pi * 0.5) / (2.0 * math.pi) * 12.0) % 1.0
        u = abs(sector - 0.5) * 2.0  # 0 at petal center, 1 at notch between petals
        if u <= 0.76:
            profile = (1.0 - (u / 0.76) ** 2.2) ** 0.60
            r_outer = 1.18 + 0.52 * profile
        else:
            r_outer = 1.16
        return r, r_outer, theta, u

    # Amber silk disk recessed at mid-plane (cy - 1.5)
    silk = new_grid(w, h)
    silk_cy = cy - 1.5
    for y in range(10, 30):
        for x in range(6, 26):
            nx = (x + 0.5 - cx) / (rx_s + 0.3)
            ny = (y + 0.5 - silk_cy) / (ry_s + 0.3)
            r = math.hypot(nx, ny)
            if r <= 1.0:
                # Overhang shadow cast by the thick upper-left 3D walnut bezel
                nx_f = (x + 0.5 - cx) / rx_s
                ny_f = (y + 0.5 - cy) / ry_s
                if math.hypot(nx_f, ny_f) > 0.96 or (nx + ny < -0.82):
                    col = ora[1]
                else:
                    light = -0.55 * nx - 0.55 * ny
                    diag = (x + y) % 7
                    # Subtle woven amber brocade floral ring in center
                    r_med = math.hypot(nx, ny)
                    ang_med = math.atan2(ny, nx)
                    brocade = (0.28 <= r_med <= 0.56) and (math.cos(8.0 * ang_med) > 0.35)
                    if r_med < 0.16:
                        col = ora[5]
                    elif brocade:
                        col = ora[5] if light > -0.15 else ora[4]
                    elif diag in (0, 1) and light > -0.10:
                        col = ora[5]  # Diagonal taut silk sheen
                    elif light > 0.18:
                        col = ora[4]
                    elif light > -0.28:
                        col = ora[3]
                    else:
                        col = ora[2]
                set_px(silk, x, y, col)

    silk = outline_part(silk, ora[0])
    merge_grid(canvas, silk)

    # Walnut frame & 12 chunky carved petals extruded across dz = -4..-1 (top plane) and dz = 0 (front face)
    frame_top = new_grid(w, h)
    top_u = [[0.0 for _ in range(w)] for _ in range(h)]
    for dz in (-4.0, -3.0, -2.0, -1.0):
        for y in range(1, 36):
            for x in range(1, 31):
                r, r_outer, theta, u = petal_ring_hit(x + 0.5, y + 0.5, cy + dz)
                if 1.0 <= r <= r_outer:
                    nx = (x + 0.5 - cx) / 14.0
                    top_u[y][x] = u
                    if u > 0.80:
                        col = wood[2]  # Carved notch groove running across top thickness plane
                    elif nx < -0.15:
                        col = wood[6]
                    elif nx < 0.35:
                        col = wood[5]
                    else:
                        col = wood[4]
                    set_px(frame_top, x, y, col)

    frame_front = new_grid(w, h)
    for y in range(4, 36):
        for x in range(1, 31):
            r, r_outer, theta, u = petal_ring_hit(x + 0.5, y + 0.5, cy)
            if 1.0 <= r <= r_outer:
                nx = math.cos(theta)
                ny = math.sin(theta)
                # Chiseled bevel across each chunky petal
                sector = ((theta + math.pi * 0.5) / (2.0 * math.pi) * 12.0) % 1.0
                side = sector - 0.5  # <0 one facet, >0 opposite facet
                facet_light = -0.55 * nx - 0.50 * ny - 0.25 * (1.0 if side > 0 else -1.0)
                if r <= 1.17:
                    # Inner circular walnut molding around amber silk
                    col = wood[5] if facet_light > 0.2 else (wood[4] if facet_light > -0.2 else wood[2])
                elif u > 0.80:
                    col = wood[1]
                elif abs(side) < 0.08:
                    # Central carved ridge on chunky petal
                    col = wood[5] if facet_light > -0.1 else wood[4]
                else:
                    if facet_light > 0.32:
                        col = wood[5]
                    elif facet_light > -0.05:
                        col = wood[4]
                    elif facet_light > -0.40:
                        col = wood[3]
                    else:
                        col = wood[2]
                set_px(frame_front, x, y, col)

    # Combine 3/4 top extrusion and front carved face into unified walnut piece with lit top bevel
    walnut_ring = new_grid(w, h)
    for y in range(h):
        for x in range(w):
            if frame_front[y][x] is not None:
                # Top bevel catch-light where front carved petal face meets visible 3/4 top plane
                if y > 0 and frame_top[y - 1][x] is not None and frame_front[y - 1][x] is None and top_u[y - 1][x] <= 0.78:
                    walnut_ring[y][x] = wood[6] if x < 18 else wood[5]
                else:
                    walnut_ring[y][x] = frame_front[y][x]
            elif frame_top[y][x] is not None:
                walnut_ring[y][x] = frame_top[y][x]

    # Outline outer silhouette and inner silk bezel in wood[0]
    walnut_ring = outline_part(walnut_ring, wood[0])
    # Re-open lit 3/4 inner bottom wooden sill (y=26..28) so top plane of recessed lower bezel gleams
    for y in range(26, 29):
        for x in range(10, 22):
            if frame_top[y][x] is not None and frame_front[y][x] is None:
                if walnut_ring[y - 1][x] is None:
                    walnut_ring[y][x] = wood[0]
                else:
                    walnut_ring[y][x] = wood[6] if x < 16 else wood[5]

    merge_grid(canvas, walnut_ring)

    # 4. Two splayed walnut feet (chunky side cheek-posts + broad 3/4 forward-splaying feet)
    feet_front = new_grid(w, h)

    # Left splayed walnut foot & side cradle post (x=2..10, y=27..45)
    for y in range(27, 46):
        for x in range(2, 11):
            # Upright cheek-post clasping lower-left edge of disk
            in_post = (5 <= x <= 8 and 27 <= y <= 36)
            # Forward-left splaying runner foot with broad horizontal top plane (y=35..41) & front vertical face (y=41..45)
            splay_cx = 8.2 - (y - 34) * 0.42
            in_top_plane = (34 <= y <= 41 and abs(x + 0.5 - splay_cx) <= 2.9)
            in_front_face = (41 <= y <= 45 and abs(x + 0.5 - (8.2 - 7 * 0.42)) <= 2.9)
            if in_post:
                if y <= 29:
                    col = wood[6]  # 3/4 flat top cap of left walnut post
                else:
                    col = wood[5] if x <= 6 else wood[3]
                set_px(feet_front, x, y, col)
            elif in_top_plane:
                col = wood[6] if (x + 0.5 <= splay_cx + 0.6) else wood[5]
                set_px(feet_front, x, y, col)
            elif in_front_face:
                col = wood[3] if x <= 5 else wood[2]
                set_px(feet_front, x, y, col)

    # Right splayed walnut foot & side cradle post (x=21..29, y=27..45)
    for y in range(27, 46):
        for x in range(21, 30):
            in_post = (23 <= x <= 26 and 27 <= y <= 36)
            splay_cx = 23.8 + (y - 34) * 0.42
            in_top_plane = (34 <= y <= 41 and abs(x + 0.5 - splay_cx) <= 2.9)
            in_front_face = (41 <= y <= 45 and abs(x + 0.5 - (23.8 + 7 * 0.42)) <= 2.9)
            if in_post:
                if y <= 29:
                    col = wood[5]  # 3/4 flat top cap of right walnut post
                else:
                    col = wood[4] if x <= 24 else wood[2]
                set_px(feet_front, x, y, col)
            elif in_top_plane:
                col = wood[5] if (x + 0.5 <= splay_cx + 0.4) else wood[4]
                set_px(feet_front, x, y, col)
            elif in_front_face:
                col = wood[2] if x <= 26 else wood[1]
                set_px(feet_front, x, y, col)

    feet_front = outline_part(feet_front, wood[0])
    merge_grid(canvas, feet_front)

    return grid_to_image(canvas)


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-plum-bell", (32, 32), draw_plum_bell()),
        ("fa-temple-lamp-bearer", (32, 48), draw_lamp_bearer()),
        ("fa-temple-sunflower-screen", (32, 48), draw_sunflower_screen()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()