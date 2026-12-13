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
    return (
        int(hex_str[1:3], 16),
        int(hex_str[3:5], 16),
        int(hex_str[5:7], 16),
        255,
    )


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(px, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = color


def polyline_query(px_x, px_y, pts):
    seg_lens = []
    total_len = 0.0
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        d = math.hypot(bx - ax, by - ay)
        seg_lens.append(d)
        total_len += d

    best_dist = 1e9
    best_u = 0.0
    best_ox = 0.0
    best_oy = 0.0
    acc = 0.0
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        vx, vy = bx - ax, by - ay
        l2 = vx * vx + vy * vy
        t = 0.0 if l2 == 0.0 else max(0.0, min(1.0, ((px_x - ax) * vx + (px_y - ay) * vy) / l2))
        cx = ax + t * vx
        cy = ay + t * vy
        ox = px_x - cx
        oy = px_y - cy
        dist = math.hypot(ox, oy)
        if dist < best_dist:
            best_dist = dist
            best_u = (acc + t * seg_lens[i]) / max(1e-6, total_len)
            best_ox = ox
            best_oy = oy
        acc += seg_lens[i]
    return best_dist, best_u, best_ox, best_oy


def is_border_4(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def dilate_4(mask, w, h):
    ring = set()
    for x, y in mask:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + dx, y + dy
            if 0 <= nx < w and 0 <= ny < h and (nx, ny) not in mask:
                ring.add((nx, ny))
    return ring


def draw_oak_leaf(px, w, h, bx, by, tx, ty, max_hw, arch_amt, brightness_bias):
    fol = PAL["foliage"]
    vx, vy = tx - bx, ty - by
    length = math.hypot(vx, vy)
    ux, uy = vx / length, vy / length
    nx, ny = -uy, ux

    leaf_mask = set()
    coords_info = {}
    for y in range(h):
        for x in range(w):
            rx, ry = x - bx, y - by
            along = rx * ux + ry * uy
            t = along / length
            if -0.02 <= t <= 1.03:
                tc = max(0.0, min(1.0, t))
                perp = rx * nx + ry * ny - arch_amt * math.sin(math.pi * tc)
                env = math.sin(math.pi * (tc ** 0.72))
                lobes = 0.76 + 0.27 * math.cos(2.0 * math.pi * (2.65 * tc - 0.32))
                hw = max(0.75 if 0.0 <= t <= 0.12 else 0.0, max_hw * env * lobes)
                if abs(perp) <= hw and 0.0 <= t <= 1.0:
                    leaf_mask.add((x, y))
                    coords_info[(x, y)] = (tc, perp, hw)

    for x, y in leaf_mask:
        if is_border_4(leaf_mask, x, y):
            px[x, y] = fol[0]
        else:
            tc, perp, hw = coords_info[(x, y)]
            # World-space top-left directional light + folded leaf normal
            fold_x = (1.0 if perp > 0 else -1.0) * nx * 0.35
            fold_y = (1.0 if perp > 0 else -1.0) * ny * 0.35
            dome_x = (x - (bx + 0.5 * vx)) / max(1.0, max_hw * 1.8)
            dome_y = (y - (by + 0.5 * vy)) / max(1.0, max_hw * 1.8)
            light = (
                -0.55 * (dome_x + fold_x)
                - 0.65 * (dome_y + fold_y)
                + 0.38
                + brightness_bias
            )
            if abs(perp) <= 0.58 and 0.10 <= tc <= 0.84:
                # Central midrib vein
                idx = 6 if (light > 0.35 and tc < 0.62) else 5
            else:
                if light > 0.68:
                    idx = 6
                elif light > 0.42:
                    idx = 5
                elif light > 0.16:
                    idx = 4
                elif light > -0.10:
                    idx = 3
                elif light > -0.34:
                    idx = 2
                else:
                    idx = 1
            px[x, y] = fol[idx]


def build_oak_root_balloon():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asphalt = PAL["asphalt"]
    brick = PAL["brick"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    # 1. Ground contact shadow
    for y in range(27, 31):
        for x in range(5, 27):
            d2 = ((x - 15.5) / 10.2) ** 2 + ((y - 28.8) / 1.85) ** 2
            if d2 <= 0.55:
                px[x, y] = asphalt[0]
            elif d2 <= 1.0:
                px[x, y] = asphalt[1]

    # 2. Smooth rust-red boulder (3/4 top-down: top plane y=14..20, front face y=20..28)
    boulder_mask = set()
    for y in range(14, 29):
        for x in range(5, 27):
            yc = 21.5
            if y < yc:
                dy = (y - yc) / 7.9
                rx = 10.3
            else:
                dy = (y - yc) / 7.0
                rx = 10.7
            dx = (x - 15.5) / rx
            if (abs(dx) ** 2.15 + abs(dy) ** 2.15) <= 1.0:
                boulder_mask.add((x, y))

    boulder_interior = {p for p in boulder_mask if not is_border_4(boulder_mask, p[0], p[1])}

    for x, y in boulder_mask:
        if (x, y) not in boulder_interior:
            px[x, y] = brick[0]
        else:
            nx = (x - 15.5) / 10.6
            ny = (y - 21.3) / 7.6
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            dot = -0.50 * nx - 0.62 * ny + 0.60 * nz
            # Slight crown overhang dimming right under central stem saddle
            if y <= 17 and 12 <= x <= 19:
                dot -= 0.22
            if dot > 0.78:
                idx = 6
            elif dot > 0.50:
                idx = 5
            elif dot > 0.20:
                idx = 4
            elif dot > -0.10:
                idx = 3
            elif dot > -0.38:
                idx = 2
            else:
                idx = 1
            px[x, y] = brick[idx]

    # Crisp smooth specular gleam on upper-left boulder shoulder
    for sx, sy in ((9, 17), (10, 16), (10, 17), (11, 17)):
        if (sx, sy) in boulder_interior:
            px[sx, sy] = brick[6]
    for sx, sy in ((8, 17), (9, 16), (11, 16), (12, 17), (9, 18), (10, 18)):
        if (sx, sy) in boulder_interior and px[sx, sy] != brick[6]:
            px[sx, sy] = brick[5]

    # 3. Squat sapling stem straddling boulder + two pale roots clasping its near face
    left_root_pts = [
        (14.5, 14.2),
        (12.2, 16.5),
        (10.3, 19.5),
        (9.9, 23.0),
        (10.8, 26.2),
        (12.0, 28.2),
    ]
    right_root_pts = [
        (16.5, 14.2),
        (18.8, 16.5),
        (20.7, 19.5),
        (21.1, 23.0),
        (20.2, 26.2),
        (19.0, 28.2),
    ]
    stem_pts = [(15.5, 11.2), (15.5, 14.8)]

    root_core = {}
    for y in range(11, 30):
        for x in range(7, 25):
            ds, us, oxs, oys = polyline_query(x, y, stem_pts)
            dl, ul, oxl, oyl = polyline_query(x, y, left_root_pts)
            dr, ur, oxr, oyr = polyline_query(x, y, right_root_pts)

            rad_s = 1.65
            rad_l = 1.25 - 0.32 * ul
            rad_r = 1.25 - 0.32 * ur

            hit = None
            best_margin = -1.0
            if ds <= rad_s and (rad_s - ds) > best_margin:
                best_margin = rad_s - ds
                hit = ("stem", oxs, oys, rad_s)
            if dl <= rad_l and (rad_l - dl) > best_margin:
                best_margin = rad_l - dl
                hit = ("left", oxl, oyl, rad_l)
            if dr <= rad_r and (rad_r - dr) > best_margin:
                best_margin = rad_r - dr
                hit = ("right", oxr, oyr, rad_r)

            if hit is not None:
                root_core[(x, y)] = hit

    root_outline = dilate_4(set(root_core.keys()), w, h)

    # Tight contact/occlusion shadow on boulder next to the clasping roots
    for x, y in root_outline:
        for dx, dy in ((1, 0), (0, 1), (1, 1)):
            cx, cy = x + dx, y + dy
            if (cx, cy) in boulder_interior and cy >= 16:
                px[cx, cy] = brick[1]

    for x, y in root_outline:
        px[x, y] = cedar[0] if y <= 13 else cream[0]

    for (x, y), (kind, ox, oy, rad) in root_core.items():
        cyl_light = (-0.68 * ox - 0.55 * oy) / max(0.6, rad)
        if kind == "right":
            cyl_light -= 0.18
        if y <= 13:
            # Squat woody sapling collar
            if cyl_light > 0.35:
                px[x, y] = cedar[5]
            elif cyl_light > -0.05:
                px[x, y] = cedar[4]
            elif cyl_light > -0.40:
                px[x, y] = cedar[3]
            else:
                px[x, y] = cedar[2]
        else:
            # Pale roots clasping near face
            if cyl_light > 0.38:
                px[x, y] = cream[5]
            elif cyl_light > 0.05:
                px[x, y] = cream[4]
            elif cyl_light > -0.32:
                px[x, y] = cream[3]
            elif cyl_light > -0.65:
                px[x, y] = cream[2]
            else:
                px[x, y] = cream[1]

    # 4. Crown of three broad lobed oak leaves
    draw_oak_leaf(px, w, h, 15.5, 11.2, 15.5, 1.2, max_hw=5.0, arch_amt=0.0, brightness_bias=0.06)
    draw_oak_leaf(px, w, h, 14.3, 11.6, 1.8, 8.2, max_hw=4.5, arch_amt=-0.7, brightness_bias=0.14)
    draw_oak_leaf(px, w, h, 16.7, 11.6, 29.2, 8.2, max_hw=4.5, arch_amt=0.7, brightness_bias=-0.10)

    return img


def build_snow_cup_tulip():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    asphalt = PAL["asphalt"]
    green = PAL["green"]
    red = PAL["red"]
    coolwhite = PAL["coolwhite"]

    # 1. Ground contact shadow under stem & curling leaves
    shadow_ellipses = [
        (15.5, 29.0, 6.2, 1.6),
        (7.5, 28.0, 5.2, 1.35),
        (23.5, 28.0, 5.2, 1.35),
    ]
    for y in range(26, 31):
        for x in range(2, 30):
            min_d2 = min(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 for cx, cy, rx, ry in shadow_ellipses)
            if min_d2 <= 0.52:
                px[x, y] = asphalt[0]
            elif min_d2 <= 1.0:
                px[x, y] = asphalt[1]

    # 2. Stout central stem & two stout leaves curling away at ground level
    left_leaf_pts = [
        (14.3, 27.2),
        (11.4, 24.2),
        (7.8, 22.2),
        (4.6, 22.9),
        (2.8, 25.2),
    ]
    right_leaf_pts = [
        (16.7, 27.2),
        (19.6, 24.2),
        (23.2, 22.2),
        (26.4, 22.9),
        (28.2, 25.2),
    ]

    foliage_core = {}
    # Stem core
    for y in range(18, 29):
        for x in (15, 16):
            foliage_core[(x, y)] = ("stem", x - 15.5, y)

    # Stout curling leaves core
    for y in range(20, 29):
        for x in range(2, 30):
            dl, ul, oxl, oyl = polyline_query(x, y, left_leaf_pts)
            dr, ur, oxr, oyr = polyline_query(x, y, right_leaf_pts)
            rad_l = 0.75 + 1.15 * math.sin(math.pi * min(1.0, 0.12 + 0.82 * ul))
            rad_r = 0.75 + 1.15 * math.sin(math.pi * min(1.0, 0.12 + 0.82 * ur))
            if dl <= rad_l:
                foliage_core[(x, y)] = ("left_leaf", oxl, oyl, ul, rad_l)
            elif dr <= rad_r:
                foliage_core[(x, y)] = ("right_leaf", oxr, oyr, ur, rad_r)

    foliage_outline = dilate_4(set(foliage_core.keys()), w, h)
    for x, y in foliage_outline:
        px[x, y] = green[0]

    for (x, y), info in foliage_core.items():
        kind = info[0]
        if kind == "stem":
            sx, sy = info[1], info[2]
            if sy <= 20:
                px[x, y] = green[2] if sx < 0 else green[1]
            else:
                px[x, y] = green[4] if sx < 0 else green[2]
        else:
            ox, oy, u, rad = info[1], info[2], info[3], info[4]
            # 3/4 top blade plane (upper half, oy <= 0) vs thick curled front edge (oy > 0)
            light = (-0.35 * ox - 0.85 * oy) / max(0.6, rad)
            if kind == "right_leaf":
                light -= 0.18
            if abs(oy) <= 0.45 and 0.20 <= u <= 0.72:
                # Subtle hollow leaf trough fold
                px[x, y] = green[3] if kind == "left_leaf" else green[2]
            elif light > 0.55:
                px[x, y] = green[5]
            elif light > 0.15:
                px[x, y] = green[4]
            elif light > -0.25:
                px[x, y] = green[3]
            elif light > -0.60:
                px[x, y] = green[2]
            else:
                px[x, y] = green[1]

    # Distinct dark crease where curling leaves separate from stem base
    for y in (24, 25):
        px[14, y] = green[1]
        px[17, y] = green[1]

    # 3. Back pointed red tulip petals (framing back-left and back-right of snow cap)
    back_petals = set()
    for y in range(2, 11):
        dy = y - 2
        # Back-left pointed petal peaking at (9, 2)
        xl0 = 9 - int(dy * 0.55)
        xl1 = 9 + int(dy * 0.70)
        for x in range(xl0, xl1 + 1):
            back_petals.add((x, y))
        # Back-right pointed petal peaking at (22, 2)
        xr0 = 22 - int(dy * 0.70)
        xr1 = 22 + int(dy * 0.55)
        for x in range(xr0, xr1 + 1):
            back_petals.add((x, y))

    for x, y in back_petals:
        if is_border_4(back_petals, x, y):
            px[x, y] = red[0]
        else:
            if x < 16:
                px[x, y] = red[4] if (y <= 4 and x <= 9) else (red[3] if y <= 6 else red[2])
            else:
                px[x, y] = red[3] if (y <= 4 and x <= 22) else (red[2] if y <= 6 else red[1])

    # 4. White cap of snow cupped between the pointed petals
    snow_top = {
        7: 6, 8: 5, 9: 5, 10: 4, 11: 4,
        12: 3, 13: 3, 14: 3, 15: 3, 16: 3, 17: 3, 18: 3, 19: 3,
        20: 4, 21: 4, 22: 5, 23: 5, 24: 6,
    }
    snow_mask = set()
    for x, yt in snow_top.items():
        for y in range(yt, 13):
            snow_mask.add((x, y))

    for x, y in snow_mask:
        # Outline exposed top/side boundary of snow with coolwhite[0]
        exposed_sky = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1)):
            nx, ny = x + dx, y + dy
            if (nx, ny) not in snow_mask and (nx, ny) not in back_petals:
                exposed_sky = True
                break
        if exposed_sky:
            px[x, y] = coolwhite[0]
        else:
            snx = (x - 15.0) / 8.5
            sny = (y - 7.5) / 4.5
            snz = math.sqrt(max(0.0, 1.0 - min(1.0, snx * snx + sny * sny)))
            sdot = -0.52 * snx - 0.58 * sny + 0.62 * snz
            if sdot > 0.62:
                px[x, y] = coolwhite[5]
            elif sdot > 0.34:
                px[x, y] = coolwhite[4]
            elif sdot > 0.06:
                px[x, y] = coolwhite[3]
            elif sdot > -0.22:
                px[x, y] = coolwhite[2]
            else:
                px[x, y] = coolwhite[1]

    # 5. Wide front/side pointed red tulip petals cupping the snow
    cup_bounds = {
        5: (5, 26),
        6: (5, 26),
        7: (5, 26),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (5, 26),
        12: (5, 26),
        13: (6, 25),
        14: (6, 25),
        15: (7, 24),
        16: (8, 23),
        17: (9, 22),
        18: (11, 20),
        19: (13, 18),
    }

    rim_left = {5: 5, 6: 6, 7: 7, 8: 8, 9: 9, 10: 10, 11: 11}
    rim_right = {26: 5, 25: 6, 24: 7, 23: 8, 22: 9, 21: 10, 20: 11}
    rim_center = {
        10: 10, 11: 9, 12: 9, 13: 8, 14: 7,
        15: 6, 16: 6,
        17: 7, 18: 8, 19: 9, 20: 9, 21: 10,
    }

    # Soft snow contact shadow directly tucked behind the front petal rims
    for x in range(7, 25):
        r_y = 99
        if x in rim_left:
            r_y = min(r_y, rim_left[x])
        if x in rim_right:
            r_y = min(r_y, rim_right[x])
        if x in rim_center:
            r_y = min(r_y, rim_center[x])
        if (x, r_y - 1) in snow_mask and px[x, r_y - 1] != coolwhite[0]:
            px[x, r_y - 1] = coolwhite[2] if x <= 14 else coolwhite[1]

    # Left & Right side pointed petals
    side_petals = set()
    for y, (xl, xr) in cup_bounds.items():
        for x in range(xl, xr + 1):
            if x <= 11 and y >= rim_left.get(x, 11):
                side_petals.add((x, y))
            elif x >= 20 and y >= rim_right.get(x, 11):
                side_petals.add((x, y))
            elif 11 < x < 20 and y >= 12:
                side_petals.add((x, y))

    for x, y in side_petals:
        if is_border_4(side_petals, x, y):
            px[x, y] = red[0]
        else:
            nx = (x - 15.5) / 11.0
            ny = (y - 11.5) / 8.0
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            dot = -0.60 * nx - 0.50 * ny + 0.62 * nz
            if dot > 0.65:
                px[x, y] = red[5]
            elif dot > 0.35:
                px[x, y] = red[4]
            elif dot > 0.0:
                px[x, y] = red[3]
            elif dot > -0.32:
                px[x, y] = red[2]
            else:
                px[x, y] = red[1]

    # Overlapping Front-Center pointed petal
    center_seam_span = {
        6: (15, 16),
        7: (14, 17),
        8: (13, 18),
        9: (11, 20),
        10: (10, 21),
        11: (10, 21),
        12: (10, 21),
        13: (10, 21),
        14: (10, 21),
        15: (11, 20),
        16: (11, 20),
        17: (12, 19),
        18: (13, 18),
        19: (14, 17),
    }
    center_petal = set()
    for y, (cl, cr) in center_seam_span.items():
        xl, xr = cup_bounds[y]
        for x in range(max(cl, xl), min(cr, xr) + 1):
            if y >= rim_center.get(x, 10):
                center_petal.add((x, y))

    for x, y in center_petal:
        if is_border_4(center_petal, x, y):
            # Outer bottom/top rim against snow or air uses red[0]; internal petal overlap seam uses red[1]/red[0]
            outside_cup = any(
                (x + dx, y + dy) not in side_petals and (x + dx, y + dy) not in center_petal
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            px[x, y] = red[0] if (outside_cup or y <= 11) else red[1]
        else:
            pnx = (x - 15.5) / 6.2
            pny = (y - 12.0) / 7.2
            pnz = math.sqrt(max(0.0, 1.0 - min(1.0, 0.7 * pnx * pnx + pny * pny)))
            dot = -0.52 * pnx - 0.52 * pny + 0.66 * pnz
            if dot > 0.72:
                px[x, y] = red[5]
            elif dot > 0.42:
                px[x, y] = red[4]
            elif dot > 0.08:
                px[x, y] = red[3]
            elif dot > -0.25:
                px[x, y] = red[2]
            else:
                px[x, y] = red[1]

    # Ensure crisp red interior highlight on left & center petal ridges
    draw.point([(6, 7), (6, 8), (7, 8), (14, 8), (15, 7)], fill=red[5])

    return img


def build_double_coconut_husk():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    darkwood = PAL["darkwood"]

    # 1. Soft contact shadow underneath the 3 splayed wedges and joined base
    shadow_zones = [
        (7.5, 13.3, 4.8, 1.25),
        (23.5, 13.3, 4.8, 1.25),
        (15.5, 14.3, 7.2, 1.35),
    ]
    for y in range(12, 16):
        for x in range(2, 30):
            min_d2 = min(((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 for cx, cy, rx, ry in shadow_zones)
            if min_d2 <= 0.55:
                px[x, y] = asphalt[0]
            elif min_d2 <= 1.0:
                px[x, y] = asphalt[1]

    # 2. Back-Top husk wedge (y=1..6, x=8..23): outer bark rim + pale fibrous inner face
    back_wedge_spans = {
        1: (13, 18),
        2: (11, 20),
        3: (9, 22),
        4: (8, 23),
        5: (8, 23),
        6: (9, 22),
    }
    back_mask = set()
    for y, (xl, xr) in back_wedge_spans.items():
        for x in range(xl, xr + 1):
            back_mask.add((x, y))

    for x, y in back_mask:
        if y == 1 or x == back_wedge_spans[y][0] or x == back_wedge_spans[y][1]:
            px[x, y] = wood[0]
        elif y == 2 and (x <= 12 or x >= 19):
            px[x, y] = wood[5] if x <= 12 else wood[3]
        else:
            # Pale fibrous inner face of back wedge
            if x in (12, 16, 19) and y >= 3:
                px[x, y] = cream[2]
            elif x < 15:
                px[x, y] = cream[5] if y <= 3 else cream[4]
            elif x <= 18:
                px[x, y] = cream[4]
            else:
                px[x, y] = cream[3]

    # 3. Left thick wedge + Right thick wedge + Joined woody base at bottom-center
    # Column map: x -> (y_top_pale, y_split_bark, y_bot_bark)
    husk_cols = {
        1: (6, 6, 7),
        2: (5, 8, 8),
        3: (5, 8, 10),
        4: (4, 8, 11),
        5: (4, 8, 11),
        6: (4, 9, 12),
        7: (4, 9, 12),
        8: (4, 10, 13),
        9: (4, 10, 13),
        10: (5, 11, 13),
        11: (5, 12, 14),
        12: (6, 12, 14),
        13: (6, 12, 14),
        14: (6, 12, 14),
        15: (6, 12, 14),
        16: (6, 12, 14),
        17: (6, 12, 14),
        18: (6, 12, 14),
        19: (6, 12, 14),
        20: (5, 12, 14),
        21: (5, 11, 13),
        22: (4, 10, 13),
        23: (4, 10, 13),
        24: (4, 9, 12),
        25: (4, 9, 12),
        26: (4, 8, 11),
        27: (4, 8, 11),
        28: (5, 8, 10),
        29: (5, 8, 8),
        30: (6, 6, 7),
    }

    pale_mask = set()
    bark_mask = set()
    for x, (yt, ys, yb) in husk_cols.items():
        if x in (1, 30):
            for y in range(yt, yb + 1):
                bark_mask.add((x, y))
        else:
            for y in range(yt, ys):
                pale_mask.add((x, y))
            for y in range(ys, yb + 1):
                bark_mask.add((x, y))

    full_front_husk = pale_mask | bark_mask

    # Render pale fibrous top planes (3/4 top plane of left wedge, right wedge, and front cradle)
    for x, y in pale_mask:
        yt, ys, _ = husk_cols[x]
        # Outline exposed top/outer edges of pale fibrous faces with cream[0]
        if y == yt and (x, y - 1) not in back_mask:
            px[x, y] = cream[0]
        elif (x - 1, y) not in full_front_husk and (x - 1, y) not in back_mask:
            px[x, y] = cream[0]
        elif (x + 1, y) not in full_front_husk and (x + 1, y) not in back_mask:
            px[x, y] = cream[0]
        else:
            # Lengthwise fibrous streaks + top-left lighting across the wedges
            streak = ((x + 2 * y) % 4 == 0)
            if x <= 10:
                if y == yt + 1 and x <= 7:
                    px[x, y] = cream[6] if not streak else cream[4]
                elif streak:
                    px[x, y] = cream[2]
                else:
                    px[x, y] = cream[5] if y <= yt + 2 else cream[4]
            elif x <= 20:
                # Joined central fibrous cradle lip visible at y=10..11 under the nut
                px[x, y] = cream[3] if x <= 15 else (cream[2] if x <= 18 else cream[1])
            else:
                if streak:
                    px[x, y] = cream[1] if x >= 26 else cream[2]
                else:
                    px[x, y] = cream[4] if (y == yt + 1 and x <= 25) else cream[3]

    # Render thick woody outer husk front faces & joined central base
    for x, y in bark_mask:
        _, ys, yb = husk_cols[x]
        is_ext_border = any(
            (x + dx, y + dy) not in full_front_husk and (x + dx, y + dy) not in back_mask
            for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        if y == yb or x in (1, 30) or is_ext_border:
            px[x, y] = wood[0]
        else:
            # V-split seam creases where left & right wedges peel from the joined central base
            if (x == 12 and y == 12) or (x == 13 and y == 13) or (x == 19 and y == 12) or (x == 18 and y == 13):
                px[x, y] = wood[1]
            else:
                rel_y = (y - ys) / max(1.0, (yb - ys))
                horiz = (x - 15.5) / 14.5
                light = -0.48 * horiz - 0.62 * rel_y + 0.42
                if light > 0.45:
                    px[x, y] = wood[5]
                elif light > 0.20:
                    px[x, y] = wood[4]
                elif light > -0.06:
                    px[x, y] = wood[3]
                elif light > -0.32:
                    px[x, y] = wood[2]
                else:
                    px[x, y] = wood[1]

    # 4. Smooth dark nut nestled in the cradle between the pale fibrous faces (x=10..21, y=4..10)
    nut_mask = set()
    for y in range(4, 11):
        for x in range(10, 22):
            # Plump smooth bilobed double-coconut nut profile
            d1 = ((x - 13.4) / 3.7) ** 2 + ((y - 7.1) / 3.35) ** 2
            d2 = ((x - 17.6) / 3.7) ** 2 + ((y - 7.1) / 3.35) ** 2
            if min(d1, d2) <= 1.0:
                nut_mask.add((x, y))

    for x, y in nut_mask:
        if is_border_4(nut_mask, x, y):
            px[x, y] = darkwood[0]
        else:
            # Smooth glossy surface shading on the two joined lobes
            if x <= 15:
                lnx = (x - 13.3) / 3.4
            else:
                lnx = (x - 17.7) / 3.4
            gnx = (x - 15.5) / 5.5
            ny = (y - 7.0) / 3.2
            nx = 0.55 * gnx + 0.45 * lnx
            nz = math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx + ny * ny)))
            dot = -0.55 * nx - 0.60 * ny + 0.58 * nz
            if x == 16 and 6 <= y <= 8:
                # Smooth central contour groove of the double-coconut nut
                px[x, y] = darkwood[2] if y <= 7 else darkwood[1]
            elif dot > 0.58:
                px[x, y] = darkwood[5]
            elif dot > 0.30:
                px[x, y] = darkwood[4]
            elif dot > 0.02:
                px[x, y] = darkwood[3]
            elif dot > -0.26:
                px[x, y] = darkwood[2]
            else:
                px[x, y] = darkwood[1]

    # Sleek smooth specular highlight on the dark nut shell
    set_px(px, w, h, 12, 5, wood[5])
    set_px(px, w, h, 13, 5, wood[5])
    set_px(px, w, h, 12, 6, darkwood[5])
    set_px(px, w, h, 17, 5, darkwood[5])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-wild-oak-root-balloon", (32, 32), build_oak_root_balloon()),
        ("fa-wild-snow-cup-tulip", (32, 32), build_snow_cup_tulip()),
        ("fa-wild-double-coconut-husk", (32, 16), build_double_coconut_husk()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()