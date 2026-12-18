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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def dist_to_seg(px, py, x0, y0, x1, y1):
    dx = x1 - x0
    dy = y1 - y0
    l2 = dx * dx + dy * dy
    if l2 == 0.0:
        return math.hypot(px - x0, py - y0), 0.0, x0, y0
    t = max(0.0, min(1.0, ((px - x0) * dx + (py - y0) * dy) / l2))
    cx = x0 + t * dx
    cy = y0 + t * dy
    return math.hypot(px - cx, py - cy), t, cx, cy


def dist_to_polyline(px, py, pts):
    best_d = 1e9
    best_cx = pts[0][0]
    best_cy = pts[0][1]
    best_idx = 0.0
    for i in range(len(pts) - 1):
        d, t, cx, cy = dist_to_seg(px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1])
        if d < best_d:
            best_d = d
            best_cx = cx
            best_cy = cy
            best_idx = i + t
    return best_d, best_cx, best_cy, best_idx


def draw_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    c_inner = PAL["asphalt"][0]
    c_outer = PAL["asphalt"][1]
    for y in range(max(0, int(cy - ry - 1)), min(h, int(cy + ry + 2))):
        for x in range(max(0, int(cx - rx - 1)), min(w, int(cx + rx + 2))):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 0.58:
                put(img, x, y, c_inner)
            elif d2 <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put(img, x, y, c_outer)


def stamp_layer_outlined(img, layer, outline_col, skip_outline_fn=None):
    w, h = img.size
    for (x, y), col in layer.items():
        if not (0 <= x < w and 0 <= y < h):
            continue
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in layer:
                is_border = True
                break
        if is_border and (skip_outline_fn is None or not skip_outline_fn(x, y)):
            put(img, x, y, outline_col)
        else:
            put(img, x, y, col)


def draw_outlined_tube(img, pts, r_start, r_end, outline_col, hi_col, mid_col, sh_col):
    w, h = img.size
    n_seg = max(1.0, float(len(pts) - 1))
    xs = [p[0] for p in pts]
    ys = [p[1] for p in pts]
    pad = int(max(r_start, r_end) + 3)
    x_min = max(0, int(min(xs)) - pad)
    x_max = min(w, int(max(xs)) + pad + 1)
    y_min = max(0, int(min(ys)) - pad)
    y_max = min(h, int(max(ys)) + pad + 1)

    outer_px = set()
    inner_px = {}
    for y in range(y_min, y_max):
        for x in range(x_min, x_max):
            d, cx, cy, idx = dist_to_polyline(x, y, pts)
            frac = idx / n_seg
            r_in = r_start + (r_end - r_start) * frac
            if d <= r_in + 0.98:
                outer_px.add((x, y))
            if d <= r_in and 0.04 <= frac <= 0.96:
                lit = (x - cx) * (-0.65) + (y - cy) * (-0.75)
                if lit > 0.22:
                    inner_px[(x, y)] = hi_col
                elif lit < -0.28:
                    inner_px[(x, y)] = sh_col
                else:
                    inner_px[(x, y)] = mid_col

    for x, y in outer_px:
        put(img, x, y, outline_col)
    for (x, y), col in inner_px.items():
        if (x - 1, y) in outer_px and (x + 1, y) in outer_px and (x, y - 1) in outer_px and (x, y + 1) in outer_px:
            put(img, x, y, col)


def draw_pea_pod_croquet_hoop():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    fol = PAL["foliage"]
    lwn = PAL["lawn"]
    mos = PAL["moss"]
    sol = PAL["soil"]
    yel = PAL["yellow"]

    # 1. Contact shadows on ground plane
    draw_contact_shadow(img, 6.5, 25.5, 5.2, 2.5)
    draw_contact_shadow(img, 24.5, 25.5, 5.2, 2.5)
    draw_contact_shadow(img, 15.6, 27.2, 5.4, 2.3)

    # 2. Back half of planted turf mounds (3/4 top-down soil & grass pads)
    for mcx in (6.5, 24.5):
        turf_back = {}
        for y in range(20, 27):
            for x in range(int(mcx - 5), int(mcx + 6)):
                nx = (x - mcx) / 4.8
                ny = (y - 23.8) / 2.6
                if nx * nx + ny * ny <= 1.0:
                    if y >= 25:
                        turf_back[(x, y)] = sol[2] if x < mcx else sol[1]
                    elif y == 24:
                        turf_back[(x, y)] = lwn[1] if x > mcx else lwn[2]
                    else:
                        turf_back[(x, y)] = lwn[3] if x <= mcx else lwn[2]
        stamp_layer_outlined(img, turf_back, lwn[0])

    # 3. Thick green pea pod bent into a 3/4 croquet hoop arch
    arch_pts = [(6.7, 23.4), (6.4, 19.0), (6.3, 14.5)]
    for i in range(17):
        th = math.pi * (1.0 - i / 16.0)
        ax = 15.5 + 9.2 * math.cos(th)
        ay = 14.3 - 7.5 * math.sin(th)
        arch_pts.append((ax, ay))
    arch_pts.extend([(24.7, 14.5), (24.6, 19.0), (24.3, 23.4)])

    peas = [
        (6.4, 18.4, 3.45),
        (6.5, 14.0, 3.75),
        (9.3, 9.2, 4.05),
        (15.5, 6.8, 4.30),
        (21.7, 9.2, 4.05),
        (24.5, 14.0, 3.75),
        (24.6, 18.4, 3.45),
    ]

    pod_layer = {}
    n_arch = float(len(arch_pts) - 1)
    for y in range(1, 26):
        for x in range(1, 31):
            d_c, cx, cy, idx = dist_to_polyline(x, y, arch_pts)
            frac = idx / n_arch
            end_taper = min(frac / 0.14, (1.0 - frac) / 0.14, 1.0)
            r_sheath = 2.15 + 1.25 * end_taper

            best_pea_h = -1.0
            second_pea_h = -1.0
            near_px, near_py, near_pr = cx, cy, 3.5
            for px_c, py_c, pr in peas:
                dp = math.hypot(x - px_c, y - py_c)
                if dp <= pr:
                    h_val = math.sqrt(max(0.0, 1.0 - (dp / pr) ** 2))
                    if h_val > best_pea_h:
                        second_pea_h = best_pea_h
                        best_pea_h = h_val
                        near_px, near_py, near_pr = px_c, py_c, pr
                    elif h_val > second_pea_h:
                        second_pea_h = h_val

            in_pod = (d_c <= r_sheath) or (best_pea_h >= 0.0)
            if not in_pod:
                continue

            # 3/4 top-down plane separation + plump pea spherical shading
            dy_c = y - cy
            dx_c = x - cx

            # Dorsal pod suture line dividing top plane from front face
            suture_y = cy - 1.15 - 0.35 * abs(frac - 0.5)
            is_top_plane = y <= suture_y
            is_suture = abs(y - suture_y) <= 0.52 and 0.10 <= frac <= 0.90

            # Underside ceiling & inner right-shadowed wall
            is_underside = (y > cy + 2.1 and 0.22 <= frac <= 0.78) or (frac < 0.32 and dx_c > 2.1)

            if is_underside:
                col = fol[1]
            elif is_suture:
                col = mos[5] if x < 19 else fol[5]
            elif is_top_plane:
                top_lit = (-0.45 * ((x - 15.5) / 12.0)) + (-0.55 * (dy_c / 3.8))
                if top_lit > 0.22:
                    col = fol[6]
                elif top_lit > -0.05:
                    col = fol[5]
                else:
                    col = fol[4]
            else:
                # Front face showing swollen pea segments
                crease = best_pea_h > 0.0 and second_pea_h > 0.0 and (best_pea_h - second_pea_h) < 0.14
                if best_pea_h > 0.0:
                    snx = (x - near_px) / near_pr
                    sny = (y - near_py) / near_pr
                    snz = best_pea_h
                    light = snx * (-0.52) + sny * (-0.58) + snz * 0.62
                    if crease:
                        col = fol[2] if light < 0.45 else fol[3]
                    elif light > 0.72 and x < 22:
                        col = fol[6]
                    elif light > 0.46:
                        col = fol[5]
                    elif light > 0.18:
                        col = fol[4]
                    elif light > -0.10:
                        col = fol[3]
                    else:
                        col = fol[2]
                else:
                    # Tapered calyx tips entering the turf
                    col = fol[3] if dx_c < 0 else fol[2]

            pod_layer[(x, y)] = col

    stamp_layer_outlined(img, pod_layer, fol[0], skip_outline_fn=lambda px, py: py >= 23)

    # Subtle dark crease pixel right under top apex suture for crisp 3/4 read
    for sx in range(11, 21):
        for sy in range(4, 8):
            if img.getpixel((sx, sy)) in (mos[5], fol[6]) and (sx, sy + 1) in pod_layer:
                if sy >= 5 and abs(sx - 15.5) < 5.0 and img.getpixel((sx, sy + 1)) == fol[5]:
                    put(img, sx, sy, mos[5] if sx <= 17 else fol[5])

    # 4. Foreground turf tufts overlapping planted pod tips
    fg_blades = [
        # Left turf clump blades
        (3, 24, lwn[0]), (3, 23, lwn[2]), (2, 24, lwn[0]),
        (4, 25, sol[0]), (4, 24, lwn[2]), (4, 23, lwn[4]), (4, 22, lwn[5]),
        (5, 25, sol[1]), (5, 24, lwn[2]), (5, 23, lwn[3]),
        (6, 25, sol[2]), (6, 24, lwn[3]), (6, 23, lwn[5]), (6, 22, fol[6]),
        (7, 25, sol[1]), (7, 24, lwn[2]), (7, 23, lwn[4]),
        (8, 25, sol[1]), (8, 24, lwn[3]), (8, 23, lwn[5]), (8, 22, lwn[5]),
        (9, 25, sol[0]), (9, 24, lwn[1]), (9, 23, lwn[3]),
        (10, 24, lwn[0]), (5, 26, lwn[0]), (6, 26, sol[0]), (7, 26, sol[0]), (8, 26, lwn[0]),
        # Right turf clump blades
        (21, 24, lwn[0]), (22, 25, sol[1]), (22, 24, lwn[2]), (22, 23, lwn[4]),
        (23, 25, sol[2]), (23, 24, lwn[3]), (23, 23, lwn[5]), (23, 22, fol[6]),
        (24, 25, sol[1]), (24, 24, lwn[2]), (24, 23, lwn[3]),
        (25, 25, sol[1]), (25, 24, lwn[3]), (25, 23, lwn[5]), (25, 22, lwn[5]),
        (26, 25, sol[0]), (26, 24, lwn[1]), (26, 23, lwn[3]),
        (27, 25, sol[0]), (27, 24, lwn[2]), (27, 23, lwn[4]),
        (28, 24, lwn[0]), (23, 26, lwn[0]), (24, 26, sol[0]), (25, 26, sol[0]), (26, 26, lwn[0]),
    ]
    for bx, by, bcol in fg_blades:
        put(img, bx, by, bcol)

    # 5. Single golden croquet ball resting at the mouth of the hoop (cx=15, cy=23, 9x9)
    bcx, bcy, br = 15.0, 23.0, 4.35
    ball_layer = {}
    for y in range(18, 29):
        for x in range(10, 21):
            dx = (x - bcx) / br
            dy = (y - bcy) / br
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                dz = math.sqrt(max(0.0, 1.0 - d2))
                light = dx * (-0.55) + dy * (-0.60) + dz * 0.58
                if light > 0.72:
                    col = yel[5]
                elif light > 0.42:
                    col = yel[4]
                elif light > 0.12:
                    col = yel[3]
                elif light > -0.18:
                    col = yel[2]
                else:
                    col = yel[1]
                ball_layer[(x, y)] = col

    stamp_layer_outlined(img, ball_layer, yel[0])
    # Crisp 2x2 specular glint & subtle croquet ridge detail on golden ball
    put(img, 13, 21, yel[5])
    put(img, 14, 21, yel[5])
    put(img, 13, 22, yel[5])
    put(img, 17, 25, yel[2])

    return img


def draw_poppy_capsule_umbrella_caddy():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ced = PAL["cedar"]
    crm = PAL["cream"]
    wod = PAL["wood"]
    flw = PAL["floorwood"]
    fol = PAL["foliage"]
    grn = PAL["green"]
    mos = PAL["moss"]
    stw = PAL["straw"]
    yel = PAL["yellow"]

    # 1. Ground contact shadow under tripod root feet & plump body
    draw_contact_shadow(img, 15.5, 42.5, 10.2, 2.8)
    draw_contact_shadow(img, 6.8, 42.2, 3.0, 1.5)
    draw_contact_shadow(img, 24.2, 42.2, 3.0, 1.5)
    draw_contact_shadow(img, 15.5, 44.5, 3.2, 1.6)

    # 2. Left and Right woody root feet
    left_root = [(12.0, 38.0), (8.5, 38.8), (6.5, 40.8), (5.5, 42.2)]
    right_root = [(19.0, 38.0), (22.5, 38.8), (24.5, 40.8), (25.5, 42.2)]
    draw_outlined_tube(img, left_root, 1.45, 0.95, wod[0], wod[6], wod[4], wod[2])
    draw_outlined_tube(img, right_root, 1.45, 0.95, wod[0], wod[4], wod[3], wod[1])
    # Root knuckle toes
    put(img, 5, 42, wod[4])
    put(img, 4, 42, wod[0])
    put(img, 5, 43, wod[0])
    put(img, 7, 42, wod[3])
    put(img, 26, 42, wod[3])
    put(img, 27, 42, wod[0])
    put(img, 26, 43, wod[0])

    # 3. Plump tan poppy capsule body (y=21..39)
    cap_layer = {}
    for y in range(21, 40):
        if y >= 38:
            # Swollen basal pedicel torus ring
            rx = 4.6 if y == 38 else 3.8
        elif y == 37:
            rx = 5.8
        elif y <= 22:
            # Pinched neck right below overhanging crown
            rx = 6.6
        else:
            # Plump urn-globose poppy capsule profile
            t = (y - 23.0) / 14.0
            rx = 6.8 + 3.7 * math.sin(t * math.pi * 0.92 + 0.12)

        for x in range(4, 28):
            dx = x - 15.5
            if abs(dx) > rx:
                continue
            nx = dx / rx
            # Longitudinal carpellary poppy ribs
            angle = math.asin(max(-1.0, min(1.0, nx)))
            rib_wave = math.cos(angle * 6.0)
            ny = (y - 29.8) / 8.5
            nz = math.sqrt(max(0.05, 1.0 - nx * nx * 0.85 - ny * ny * 0.45))

            if y >= 38:
                # Basal torus collar
                col = ced[4] if dx < -1.0 else (ced[3] if dx < 2.0 else ced[2])
            elif y <= 23:
                # Shaded neck under overhanging crown rim
                col = ced[2] if dx < 0 else ced[1]
            else:
                light = nx * (-0.56) + ny * (-0.42) + nz * 0.71 + 0.09 * rib_wave
                is_groove = rib_wave < -0.72 and 25 <= y <= 36
                if is_groove:
                    if light > 0.48:
                        col = ced[4]
                    elif light > 0.15:
                        col = ced[3]
                    else:
                        col = ced[2]
                else:
                    if light > 0.74:
                        col = ced[6]
                    elif light > 0.50:
                        col = ced[5]
                    elif light > 0.24:
                        col = ced[4]
                    elif light > -0.02:
                        col = ced[3]
                    elif light > -0.26:
                        col = ced[2]
                    else:
                        col = ced[1]
            cap_layer[(x, y)] = col

    stamp_layer_outlined(img, cap_layer, ced[0])

    # Iconic dark poppy dehiscence pores tucked under the crown overhang
    for px_pore in (10, 13, 16, 19, 21):
        put(img, px_pore, 23, ced[0])

    # 4. Front-center root foot stepping forward in 3/4 perspective
    front_root = [(15.5, 38.2), (15.2, 40.8), (15.5, 43.5), (15.8, 44.5)]
    draw_outlined_tube(img, front_root, 1.45, 1.05, wod[0], wod[6], wod[4], wod[2])
    put(img, 15, 38, wod[3])
    put(img, 16, 38, wod[2])
    put(img, 14, 44, wod[4])
    put(img, 13, 44, wod[0])
    put(img, 15, 45, wod[0])
    put(img, 16, 45, wod[0])

    # 5. Back half & dark hollow mouth of the crown-shaped stigmatic rim (y=15..20)
    crown_back = {}
    for y in range(15, 21):
        for x in range(6, 26):
            nx = (x - 15.5) / 9.4
            ny = (y - 18.4) / 3.2
            th = math.atan2(ny, nx)
            lobe = 1.0 + 0.09 * math.cos(th * 9.0)
            d = math.hypot(nx, ny)
            if d <= lobe and y <= 19:
                in_hole = ((x - 15.5) / 6.7) ** 2 + ((y - 18.6) / 2.0) ** 2 <= 1.0
                if in_hole:
                    crown_back[(x, y)] = wod[0] if y >= 18 else ced[0]
                else:
                    crown_back[(x, y)] = crm[4] if x < 16 else ced[4]
    stamp_layer_outlined(img, crown_back, ced[0])

    # 6. Right furled leaf umbrella (emerald `green` ramp + crooked wood J-handle)
    r_handle = [
        (21.2, 10.0),
        (21.8, 6.2),
        (22.6, 4.4),
        (24.5, 4.0),
        (26.0, 5.0),
        (26.0, 6.8),
    ]
    draw_outlined_tube(img, r_handle, 0.95, 0.85, wod[0], flw[5], flw[3], wod[2])

    r_umb = {}
    for y in range(9, 21):
        t = (20.0 - y) / 11.0  # 0 at bottom inside rim, 1 at top furled collar
        cx = 18.4 + 2.7 * t
        hw = 1.8 + 1.8 * t
        for x in range(int(cx - hw - 1), int(cx + hw + 2)):
            dx = x - cx
            if abs(dx) <= hw:
                u = dx / max(0.8, hw)
                # Scalloped furled leaf top plane (y=9..10) vs pleated folds
                if y <= 10:
                    if abs(u) > 0.65 and y == 9:
                        continue
                    col = grn[5] if u < 0.1 else grn[4]
                else:
                    pleat = math.cos(u * math.pi * 2.2)
                    if 14 <= y <= 15:
                        # Furled umbrella tie-strap
                        col = stw[4] if u < -0.1 else (stw[3] if u < 0.4 else stw[1])
                    elif pleat < -0.55:
                        col = grn[2] if u < 0 else grn[1]
                    elif u < -0.25:
                        col = grn[5] if pleat > 0.3 else grn[4]
                    elif u < 0.35:
                        col = grn[4] if pleat > 0.2 else grn[3]
                    else:
                        col = grn[2]
                r_umb[(x, y)] = col
    stamp_layer_outlined(img, r_umb, grn[0])

    # 7. Left furled leaf umbrella (taller, warm `foliage` ramp + crooked wood J-handle)
    l_handle = [
        (9.6, 8.2),
        (8.9, 4.4),
        (8.0, 2.5),
        (6.0, 2.2),
        (4.5, 3.3),
        (4.5, 5.2),
    ]
    draw_outlined_tube(img, l_handle, 0.95, 0.85, wod[0], flw[5], flw[4], wod[2])

    l_umb = {}
    for y in range(7, 21):
        t = (20.0 - y) / 13.0
        cx = 12.6 - 3.0 * t
        hw = 1.9 + 2.0 * t
        for x in range(int(cx - hw - 1), int(cx + hw + 2)):
            dx = x - cx
            if abs(dx) <= hw:
                u = dx / max(0.8, hw)
                if y <= 8:
                    if abs(u) > 0.65 and y == 7:
                        continue
                    col = fol[6] if u < 0.15 else fol[5]
                else:
                    pleat = math.cos(u * math.pi * 2.4)
                    if 13 <= y <= 14:
                        # Golden straw wrap strap with knot
                        col = yel[4] if u < -0.1 else (yel[3] if u < 0.45 else yel[1])
                    elif pleat < -0.55:
                        col = fol[2]
                    elif u < -0.20:
                        col = fol[6] if pleat > 0.35 else fol[5]
                    elif u < 0.35:
                        col = fol[5] if pleat > 0.2 else fol[4]
                    else:
                        col = fol[3] if pleat > 0.1 else fol[2]
                l_umb[(x, y)] = col
    stamp_layer_outlined(img, l_umb, fol[0])
    # Crisp midrib highlights on top leaf pleats
    put(img, 9, 9, mos[5])
    put(img, 9, 10, fol[6])
    put(img, 10, 11, fol[6])
    put(img, 20, 11, grn[5])
    put(img, 20, 12, grn[5])

    # 8. Front lip of crown-shaped rim overlapping umbrella bases (y=18..22)
    crown_front = {}
    crown_peaks = (7, 11, 15, 16, 20, 24)
    for x in range(6, 26):
        nx = (x - 15.5) / 9.5
        if abs(nx) > 1.0:
            continue
        y_arc = 19.6 + 1.6 * math.sqrt(max(0.0, 1.0 - nx * nx))
        is_peak = any(abs(x - pk) == 0 for pk in crown_peaks)
        y_top = int(round(y_arc)) - (2 if is_peak else 1)
        y_bot = int(round(y_arc)) + 1
        for y in range(y_top, y_bot + 1):
            if y == y_top:
                col = crm[5] if x < 17 else ced[5]
            elif y == y_bot:
                col = ced[2] if x > 16 else ced[3]
            else:
                col = ced[5] if x < 13 else (ced[4] if x < 19 else ced[3])
            crown_front[(x, y)] = col

    for (x, y), col in crown_front.items():
        if (x - 1, y) not in crown_front or (x + 1, y) not in crown_front or (x, y + 1) not in crown_front:
            if (x, y + 1) not in crown_front or x in (6, 25):
                put(img, x, y, ced[0])
            else:
                put(img, x, y, col)
        else:
            put(img, x, y, col)
    # Restore crisp crown tooth highlights on top edge of front rim
    for pk in (8, 11, 15, 20, 23):
        for py in range(18, 21):
            if (pk, py) in crown_front and (pk, py - 1) not in crown_front:
                put(img, pk, py, crm[5] if pk <= 16 else ced[5])
                break

    return img


def draw_daisy_pedal_wheel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wht = PAL["white"]
    yel = PAL["yellow"]
    fol = PAL["foliage"]
    mos = PAL["moss"]
    wod = PAL["wood"]

    # 1. Contact shadows under parked daisy wheel and forked twig kickstand prongs
    draw_contact_shadow(img, 13.2, 28.5, 7.6, 2.0)
    draw_contact_shadow(img, 21.2, 28.6, 2.4, 1.3)
    draw_contact_shadow(img, 28.2, 25.8, 2.5, 1.3)

    # 2. Rear pedal & back fork arm behind the wheel
    rear_pedal = {}
    for y in range(15, 18):
        for x in range(21, 26):
            rear_pedal[(x, y)] = wod[3] if y == 15 else wod[2]
    stamp_layer_outlined(img, rear_pedal, wod[0])

    # 3. 3D back/top thickness rim of the broad daisy wheel (offset +1.5, -1.3)
    wcx, wcy = 13.0, 20.2
    wrx, wry = 9.6, 8.8
    rim_layer = {}
    for y in range(9, 29):
        for x in range(4, 26):
            nx = (x - (wcx + 1.5)) / wrx
            ny = (y - (wcy - 1.3)) / wry
            th = math.atan2(ny, nx)
            lobes = 0.5 * (1.0 + math.cos(10.0 * th))
            r_lim = 0.80 + 0.21 * (lobes ** 0.75)
            d = math.hypot(nx, ny)
            if d <= r_lim:
                rim_layer[(x, y)] = wht[3] if y < 16 else wht[1]
    stamp_layer_outlined(img, rim_layer, wht[0])

    # 4. Broad white 10-petal daisy wheel front face
    wheel_layer = {}
    for y in range(10, 30):
        for x in range(2, 25):
            nx = (x - wcx) / wrx
            ny = (y - wcy) / wry
            d = math.hypot(nx, ny)
            th = math.atan2(ny, nx)
            lobes = 0.5 * (1.0 + math.cos(10.0 * th))
            r_lim = 0.80 + 0.22 * (lobes ** 0.72)
            if d <= r_lim:
                is_crease = lobes < 0.16 and d > 0.36
                lit = nx * (-0.55) + ny * (-0.65) + 0.14 * lobes
                if is_crease:
                    col = wht[2] if lit > 0.0 else wht[1]
                else:
                    if lit > 0.42:
                        col = wht[6]
                    elif lit > 0.15:
                        col = wht[5]
                    elif lit > -0.12:
                        col = wht[4]
                    elif lit > -0.38:
                        col = wht[3]
                    else:
                        col = wht[2]
                wheel_layer[(x, y)] = col

    stamp_layer_outlined(img, wheel_layer, wht[0])

    # 5. Domed yellow daisy floret hub at wheel center (cx=13.0, cy=20.2)
    hub_layer = {}
    hrx, hry = 3.6, 3.4
    for y in range(16, 25):
        for x in range(9, 18):
            nx = (x - wcx) / hrx
            ny = (y - wcy) / hry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - d2))
                lit = nx * (-0.55) + ny * (-0.60) + nz * 0.58
                floret = ((x + y) % 2 == 0)
                if lit > 0.66:
                    col = yel[5]
                elif lit > 0.36:
                    col = yel[4] if floret else yel[3]
                elif lit > 0.08:
                    col = yel[3] if floret else yel[2]
                else:
                    col = yel[1]
                hub_layer[(x, y)] = col
    stamp_layer_outlined(img, hub_layer, yel[0])
    put(img, 12, 19, yel[5])

    # 6. Wooden seatpost & slender curved near fork leg
    fork_pts = [(13.5, 8.5), (14.2, 11.5), (16.0, 15.2), (15.8, 19.8)]
    draw_outlined_tube(img, fork_pts, 0.95, 0.85, wod[0], wod[5], wod[4], wod[2])

    # 7. Forked twig kickstand bracing out to the right ground
    twig_stem = [(15.8, 19.8), (19.0, 22.0), (22.2, 24.0)]
    twig_prong_front = [(22.2, 24.0), (21.5, 26.5), (21.0, 28.5)]
    twig_prong_back = [(22.2, 24.0), (25.6, 24.8), (28.6, 25.5)]
    draw_outlined_tube(img, twig_prong_back, 0.90, 0.80, wod[0], wod[5], wod[4], wod[2])
    draw_outlined_tube(img, twig_prong_front, 0.90, 0.80, wod[0], wod[5], wod[4], wod[2])
    draw_outlined_tube(img, twig_stem, 1.05, 0.95, wod[0], wod[6], wod[4], wod[2])
    # Smooth fork junction bark highlight so Y-split has no internal seam clutter
    put(img, 22, 24, wod[5])
    put(img, 21, 24, wod[4])
    put(img, 23, 24, wod[4])

    # 8. Front-left pedal crank & 3/4 flat pedal tread
    crank_pts = [(12.2, 20.4), (9.2, 22.0), (6.8, 23.0)]
    draw_outlined_tube(img, crank_pts, 0.85, 0.80, wod[0], wod[5], wod[4], wod[2])
    pedal_layer = {}
    for y in range(22, 26):
        for x in range(2, 8):
            if y == 22 and x in (2, 7):
                continue
            if y == 25 and x in (2, 7):
                continue
            if y <= 23:
                col = wod[6] if x <= 4 else wod[5]
            else:
                col = wod[3] if x <= 4 else wod[2]
            pedal_layer[(x, y)] = col
    stamp_layer_outlined(img, pedal_layer, wod[0])

    # 9. Broad green leaf saddle in strict 3/4 top-down view (y=2..9, x=5..21)
    saddle_layer = {}
    for x in range(5, 22):
        t = (x - 5.0) / 16.0  # 0 at pointed leaf tip on left, 1 at rounded base on right
        cy_s = 6.2 - 2.3 * math.sin(t * math.pi * 0.82) + 0.8 * ((t - 0.45) ** 2)
        if t < 0.15:
            hh = 0.8 + 1.4 * (t / 0.15)
        else:
            hh = 2.2 + 0.95 * math.sin(((t - 0.15) / 0.85) * math.pi * 0.88)

        y_top = int(round(cy_s - hh))
        y_bot = int(round(cy_s + hh + 0.7))
        vein_y = int(round(cy_s - 0.2))
        for y in range(y_top, y_bot + 1):
            if y >= y_bot - 1 and (y_bot - y_top) >= 3:
                # Rolled front/lower leaf thickness
                col = fol[2] if t > 0.6 else fol[3]
            elif y == vein_y and 6 <= x <= 19:
                # Bright central leaf midrib vein across top plane
                col = mos[5] if x <= 15 else fol[6]
            else:
                # Broad curved top surface of leaf saddle
                if y < vein_y:
                    col = fol[6] if x <= 14 else fol[5]
                else:
                    col = fol[5] if x <= 13 else fol[4]
            saddle_layer[(x, y)] = col

    stamp_layer_outlined(img, saddle_layer, fol[0])
    # Subtle lateral leaf veins on saddle top plane
    put(img, 10, 4, fol[6])
    put(img, 14, 3, fol[6])
    put(img, 12, 6, fol[5])
    put(img, 16, 6, fol[5])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pea-pod-croquet-hoop", (32, 32), draw_pea_pod_croquet_hoop()),
        ("fa-poppy-capsule-umbrella-caddy", (32, 48), draw_poppy_capsule_umbrella_caddy()),
        ("fa-daisy-pedal-wheel", (32, 32), draw_daisy_pedal_wheel()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()