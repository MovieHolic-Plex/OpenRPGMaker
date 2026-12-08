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


def hex_to_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {c[:3] for ramp in PAL.values() for c in ramp}


def pset(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def is_boundary(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def dist_to_segment(px, py, x1, y1, x2, y2):
    vx, vy = x2 - x1, y2 - y1
    wx, wy = px - x1, py - y1
    c1 = vx * wx + vy * wy
    if c1 <= 0:
        t = 0.0
    else:
        c2 = vx * vx + vy * vy
        t = 1.0 if c2 <= c1 else c1 / c2
    bx, by = x1 + t * vx, y1 + t * vy
    return math.hypot(px - bx, py - by), t, px - bx, py - by


def draw_ellipse_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    p0 = PAL["pavement"][0]
    p1 = PAL["pavement"][1]
    for y in range(h):
        for x in range(w):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                cur = img.getpixel((x, y))
                if d <= 0.52:
                    pset(img, x, y, p0)
                elif cur[3] == 0:
                    pset(img, x, y, p1)


def draw_copper_foot(img, x1, y1, x2, y2, toe_dx):
    org = PAL["orange"]
    mask = set()
    w, h = img.size
    tx, ty = x2 + toe_dx, y2 - 0.3
    for y in range(h):
        for x in range(w):
            d1, _, _, _ = dist_to_segment(x, y, x1, y1, x2, y2)
            d2, _, _, _ = dist_to_segment(x, y, x2, y2, tx, ty)
            if d1 <= 1.65 or d2 <= 1.45:
                mask.add((x, y))
    for (x, y) in mask:
        if is_boundary(mask, x, y):
            pset(img, x, y, org[0])
        else:
            _, t, ox, oy = dist_to_segment(x, y, x1, y1, x2, y2)
            lit = (-ox * 0.7 - oy * 0.7)
            if lit > 0.35:
                pset(img, x, y, org[5] if t < 0.65 else org[4])
            elif lit > -0.2:
                pset(img, x, y, org[3])
            else:
                pset(img, x, y, org[2] if y < y2 else org[1])


def make_spiral_shell_retort():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    crm = PAL["cream"]
    kin = PAL["kinari"]
    ced = PAL["cedar"]

    # 1. Soft opaque contact shadows
    draw_ellipse_shadow(img, 16.0, 27.8, 11.2, 2.3)
    draw_ellipse_shadow(img, 5.2, 26.2, 2.6, 1.2)
    draw_ellipse_shadow(img, 22.5, 28.5, 2.8, 1.2)
    draw_ellipse_shadow(img, 28.0, 24.5, 2.5, 1.1)

    # 2. Back-right copper foot (tucked under right spiral whorl)
    draw_copper_foot(img, 26.0, 19.5, 28.2, 24.0, 1.2)

    # 3. Main cream spiral shell body
    shell_mask = set()
    for y in range(32):
        for x in range(32):
            e_right = ((x - 18.8) / 9.6) ** 2 + ((y - 15.6) / 8.4) ** 2
            e_left = ((x - 11.6) / 7.2) ** 2 + ((y - 14.8) / 7.2) ** 2
            if e_right <= 1.0 or e_left <= 1.0:
                shell_mask.add((x, y))

    for (x, y) in shell_mask:
        if is_boundary(shell_mask, x, y):
            pset(img, x, y, crm[0])
            continue
        nx = (x - 16.2) / 11.5
        ny = (y - 15.2) / 8.5
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
        dot = -0.52 * nx - 0.65 * ny + 0.55 * nz
        if dot > 0.56:
            idx = 6
        elif dot > 0.34:
            idx = 5
        elif dot > 0.10:
            idx = 4
        elif dot > -0.15:
            idx = 3
        elif dot > -0.38:
            idx = 2
        else:
            idx = 1

        # Curved chamber ribs across dorsal top & left body
        if x <= 19:
            rib_val = math.sin((x * 0.62 + (y - 11) * 0.22))
            if rib_val > 0.72 and y < 19:
                idx = min(6, idx + 1)
            elif rib_val < -0.78 and y < 21:
                idx = max(1, idx - 1)

        pset(img, x, y, crm[idx])

    # Explicit continuous spiral whorl on the right-front shell face
    sx_c, sy_c = 20.6, 16.0
    spiral_pts = []
    t = 0.0
    while t <= 3.75 * math.pi:
        r = 0.45 + 0.56 * t
        px = int(round(sx_c + r * math.cos(t)))
        py = int(round(sy_c + 0.92 * r * math.sin(t)))
        if (px, py) in shell_mask and not is_boundary(shell_mask, px, py):
            spiral_pts.append((px, py, r, t))
        t += 0.05

    # Highlight convex ridges inside spiral turns first
    for (px, py, r, ang) in spiral_pts:
        hx = px + (1 if math.cos(ang) < 0 else 0)
        hy = py + (1 if math.sin(ang) < 0 else -1)
        if (hx, hy) in shell_mask and not is_boundary(shell_mask, hx, hy):
            if hy <= 16:
                pset(img, hx, hy, crm[6] if hy <= 13 else crm[5])
            else:
                pset(img, hx, hy, crm[4])

    # Draw crisp spiral suture groove
    for (px, py, r, _) in spiral_pts:
        if r < 2.6:
            pset(img, px, py, crm[0])
        elif r < 5.4:
            pset(img, px, py, crm[1])
        else:
            pset(img, px, py, crm[2] if py < 14 else crm[1])
    pset(img, 20, 15, crm[6])

    # 4. Flared upper lip & cork stopper
    # Back rim of shell upper lip
    for x in range(10, 18):
        pset(img, x, 6, crm[0])
        pset(img, x, 7, crm[5] if x < 14 else crm[3])
    pset(img, 9, 7, crm[0])
    pset(img, 18, 7, crm[0])

    # Cork plugged into upper lip (3/4 top oval + textured front cylinder)
    cork_mask = set()
    for y in range(2, 8):
        for x in range(11, 17):
            if y == 2 and (x == 11 or x == 16):
                continue
            cork_mask.add((x, y))

    for (x, y) in cork_mask:
        if y == 2 or x == 11 or x == 16:
            pset(img, x, y, ced[0])
        elif y == 3:
            # 3/4 oval top plane of cork
            pset(img, x, y, ced[6] if x <= 13 else ced[5])
        elif y == 4:
            pset(img, x, y, ced[5] if x <= 13 else ced[4])
        else:
            # Shaded front face of cork with pore texture
            shade = 4 if x == 12 else (3 if x <= 14 else 2)
            if (x, y) in ((13, 6), (14, 5), (15, 7)):
                shade = 1
            pset(img, x, y, ced[shade])

    # Front collar of upper lip overlapping base of cork
    lip_front = [
        (9, 8, crm[0]), (10, 8, crm[5]), (11, 8, crm[6]), (12, 8, crm[6]),
        (13, 8, crm[5]), (14, 8, crm[4]), (15, 8, crm[3]), (16, 8, crm[2]),
        (17, 8, crm[1]), (18, 8, crm[0]),
        (10, 9, crm[4]), (11, 9, crm[3]), (12, 9, crm[2]), (13, 9, crm[2]),
        (14, 9, crm[1]), (15, 9, crm[1]), (16, 9, crm[2]), (17, 9, crm[1]),
    ]
    for lx, ly, col in lip_front:
        pset(img, lx, ly, col)

    # 5. Two front copper feet (left foot & front-right foot)
    draw_copper_foot(img, 7.5, 20.5, 4.8, 25.5, -1.2)
    draw_copper_foot(img, 20.5, 22.8, 22.8, 28.0, 1.2)

    # 6. Broad pouring spout curling down the front
    # Arch ridge over shell aperture
    for x in range(10, 17):
        pset(img, x, 14, crm[6] if x <= 13 else crm[4])
        pset(img, x, 15, crm[2] if x <= 13 else crm[1])

    for y in range(16, 27):
        t = (y - 16) / 10.0
        cx_s = 13.2 - 0.8 * t
        half_w = 4.3 + 0.5 * math.sin(t * math.pi)
        x_min = int(round(cx_s - half_w))
        x_max = int(round(cx_s + half_w))
        for x in range(x_min, x_max + 1):
            if y == 26:
                # Bottom outline of curled lip
                if x_min < x < x_max:
                    pset(img, x, y, crm[0])
                continue
            if x == x_min or x == x_max:
                pset(img, x, y, crm[0])
            elif y == 25:
                # Underside of downward curling lip
                if x == x_min + 1 or x == x_max - 1:
                    pset(img, x, y, crm[0])
                else:
                    pset(img, x, y, crm[2] if x < cx_s else crm[1])
            elif y == 24:
                # Broad rounded front pouring lip highlight
                pset(img, x, y, crm[6] if x <= cx_s else crm[4])
            elif x <= x_min + 2:
                # Thick rolled left spout wall
                pset(img, x, y, crm[6] if x == x_min + 1 else crm[5])
            elif x >= x_max - 2:
                # Thick rolled right spout wall
                pset(img, x, y, crm[4] if x == x_max - 2 else crm[2])
            else:
                # Concave inner nacre pouring trough
                if y <= 17:
                    pset(img, x, y, kin[0] if x > cx_s - 1 else kin[1])
                elif y <= 19:
                    pset(img, x, y, kin[2] if x <= cx_s else kin[1])
                elif y <= 21:
                    pset(img, x, y, kin[3] if x <= cx_s else kin[2])
                else:
                    pset(img, x, y, kin[4] if x <= cx_s + 0.5 else kin[3])

    return img


def draw_wax_disk(img, cx, cy, rx, ry, h, cut_wedge=False):
    brk = PAL["brick"]
    org = PAL["orange"]
    w, ht = img.size

    top_mask = set()
    wall_mask = set()
    w_left = set()
    w_right = set()

    a1 = math.radians(20.0)
    a2 = math.radians(108.0)

    for y in range(ht):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            in_top = (nx * nx + ny * ny) <= 1.0
            ang_deg = math.degrees(math.atan2(ny, nx))

            if cut_wedge and (20.0 <= ang_deg <= 108.0) and (abs(x - cx) > 0.4 or abs(y - cy) > 0.4):
                in_top = False

            if in_top:
                top_mask.add((x, y))
            elif abs(nx) <= 1.0:
                y_rim = cy + ry * math.sqrt(max(0.0, 1.0 - nx * nx))
                if cy <= y <= y_rim + h:
                    if cut_wedge:
                        x_l = cx + rx * math.cos(a2)
                        x_r = cx + rx * math.cos(a1)
                        if x_l < x < x_r:
                            continue
                    wall_mask.add((x, y))

    if cut_wedge:
        rx_end = cx + rx * math.cos(a1)
        ry_end = cy + ry * math.sin(a1)
        lx_end = cx + rx * math.cos(a2)
        ly_end = cy + ry * math.sin(a2)

        for x in range(int(math.ceil(cx)), int(math.floor(rx_end)) + 1):
            t = (x - cx) / max(0.01, rx_end - cx)
            yt = cy + t * (ry_end - cy)
            yb = yt + h
            for y in range(int(math.ceil(yt)), int(math.floor(yb)) + 1):
                if (x, y) not in top_mask:
                    w_right.add((x, y))

        for x in range(int(math.ceil(lx_end)), int(math.floor(cx)) + 1):
            t = (x - lx_end) / max(0.01, cx - lx_end)
            yt = ly_end + t * (cy - ly_end)
            yb = yt + h
            for y in range(int(math.ceil(yt)), int(math.floor(yb)) + 1):
                if (x, y) not in top_mask:
                    w_left.add((x, y))

    wax_mask = top_mask | wall_mask
    full_mask = wax_mask | w_left | w_right

    # Draw brick-red wax exterior (oval top + curved side wall)
    for (x, y) in wax_mask:
        # Outline outer silhouette of brick-red material with brick[0]
        outer_edge = False
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nb = (x + dx, y + dy)
            if nb not in full_mask:
                outer_edge = True
                break
        if outer_edge:
            pset(img, x, y, brk[0])
            continue

        u = (x - cx) / rx
        v = (y - cy) / ry
        if (x, y) in top_mask:
            # Rim bevel separating smooth oval top from front wall or cut
            if (x, y + 1) not in top_mask:
                if u < -0.2:
                    pset(img, x, y, brk[6] if -0.6 < u < -0.25 else brk[5])
                elif u < 0.35:
                    pset(img, x, y, brk[4])
                else:
                    pset(img, x, y, brk[3])
            else:
                light = -0.55 * u - 0.65 * v
                if light > 0.42:
                    pset(img, x, y, brk[5])
                elif light > 0.05:
                    pset(img, x, y, brk[4])
                else:
                    pset(img, x, y, brk[3])
        else:
            if u < -0.45:
                pset(img, x, y, brk[3])
            elif u < 0.22:
                pset(img, x, y, brk[2])
            else:
                pset(img, x, y, brk[1])

    # Draw exposed orange core inside missing wedge
    for (x, y) in w_left:
        if (x, y + 1) not in full_mask or (x - 1, y) not in full_mask:
            pset(img, x, y, org[0])
        elif x >= int(cx):
            pset(img, x, y, org[1])
        else:
            pset(img, x, y, org[3] if (x, y - 1) in top_mask else org[2])

    for (x, y) in w_right:
        if (x, y + 1) not in full_mask or (x + 1, y) not in full_mask:
            pset(img, x, y, org[0])
        else:
            dist_c = x - cx
            is_upper = (x, y - 1) in top_mask or (x, y - 1) not in w_right
            if dist_c <= 3.5 and is_upper:
                pset(img, x, y, org[5])
            elif dist_c <= 5.5:
                pset(img, x, y, org[4])
            else:
                pset(img, x, y, org[3])


def make_red_wax_cake_stack():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    brk = PAL["brick"]
    pav = PAL["pavement"]

    # 1. Contact shadows under base disks (indented at missing front wedge)
    draw_ellipse_shadow(img, 9.0, 11.5, 7.6, 2.2)
    for y in range(11, 16):
        for x in range(11, 30):
            d = ((x - 20.5) / 9.0) ** 2 + ((y - 12.8) / 2.5) ** 2
            if d <= 1.0:
                ang = math.degrees(math.atan2((y - 11.4) / 3.1, (x - 20.5) / 8.5))
                if 24.0 <= ang <= 104.0 and ((x - 20.5) / 8.5) ** 2 + ((y - 11.4) / 3.1) ** 2 > 0.25:
                    continue
                pset(img, x, y, pav[0] if d <= 0.58 else pav[1])

    # 2. Disk 1: Back-left wax cake
    draw_wax_disk(img, 9.0, 6.8, 7.2, 2.8, 2.8, cut_wedge=False)

    # 3. Disk 2: Front-right wax cake with wedge missing to expose orange core
    draw_wax_disk(img, 20.5, 8.4, 8.5, 3.1, 3.0, cut_wedge=True)

    # Cast contact shadow from top stacked disk onto lower smooth oval tops
    for x in range(7, 20):
        for y in (8, 9):
            cur = img.getpixel((x, y))
            if cur in (brk[3], brk[4], brk[5]):
                pset(img, x, y, brk[1] if y == 8 else brk[2])

    # 4. Disk 3: Upper offset stacked wax cake
    draw_wax_disk(img, 13.5, 3.8, 7.0, 2.5, 2.4, cut_wedge=False)

    return img


def draw_oak_leg(img, x1, y1, x2, y2, radius, shade_bias=0):
    wd = PAL["wood"]
    w, h = img.size
    mask = set()
    for y in range(h):
        for x in range(w):
            d, _, _, _ = dist_to_segment(x, y, x1, y1, x2, y2)
            if d <= radius:
                mask.add((x, y))

    vx, vy = x2 - x1, y2 - y1
    vlen = max(0.01, math.hypot(vx, vy))
    # Normal pointing toward top-left light
    nx_l, ny_l = vy / vlen, -vx / vlen
    if nx_l * (-0.7) + ny_l * (-0.7) < 0:
        nx_l, ny_l = -nx_l, -ny_l

    for (x, y) in mask:
        if is_boundary(mask, x, y):
            pset(img, x, y, wd[0])
        else:
            _, t, ox, oy = dist_to_segment(x, y, x1, y1, x2, y2)
            proj = ox * nx_l + oy * ny_l
            if proj > 0.35:
                idx = 6 if t < 0.45 else 5
            elif proj > -0.25:
                idx = 4
            else:
                idx = 2
            idx = max(1, min(6, idx + shade_bias))
            pset(img, x, y, wd[idx])


def make_tripod_filter_cone():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wht = PAL["white"]
    wd = PAL["wood"]
    blu = PAL["blue"]
    kur = PAL["kuro"]

    # 1. Opaque floor contact shadows under crock and three splayed feet
    draw_ellipse_shadow(img, 16.0, 29.0, 6.2, 1.8)
    draw_ellipse_shadow(img, 3.4, 29.2, 2.4, 1.1)
    draw_ellipse_shadow(img, 28.6, 29.2, 2.4, 1.1)
    draw_ellipse_shadow(img, 8.8, 24.3, 2.1, 1.0)

    # 2. Back splayed oak leg (visible between left leg and blue crock)
    draw_oak_leg(img, 12.2, 12.0, 8.8, 24.0, 1.6, shade_bias=-1)

    # 3. Blue stoneware crock tucked beneath pointed tip
    crock_mask = set()
    lip_mask = set()
    mouth_mask = set()
    for y in range(19, 30):
        for x in range(10, 23):
            dlip = ((x - 16.0) / 5.4) ** 2 + ((y - 21.0) / 1.9) ** 2
            dmouth = ((x - 16.0) / 3.7) ** 2 + ((y - 20.9) / 1.0) ** 2
            if dlip <= 1.0:
                lip_mask.add((x, y))
                crock_mask.add((x, y))
                if dmouth <= 1.0:
                    mouth_mask.add((x, y))
            if 21 <= y <= 27:
                rx_b = 5.2 + 0.55 * math.sin(((y - 21) / 6.0) * math.pi)
                if abs(x - 16.0) <= rx_b:
                    crock_mask.add((x, y))
            dbot = ((x - 16.0) / 5.2) ** 2 + ((y - 27.3) / 1.9) ** 2
            if y >= 27 and dbot <= 1.0:
                crock_mask.add((x, y))

    for (x, y) in crock_mask:
        if is_boundary(crock_mask, x, y):
            pset(img, x, y, blu[0])
            continue
        u = (x - 16.0) / 5.5
        if (x, y) in mouth_mask:
            pset(img, x, y, blu[0] if x <= 16 else blu[1])
        elif (x, y) in lip_mask:
            if y >= 21 and u < -0.1:
                pset(img, x, y, blu[5])
            elif u < 0.25:
                pset(img, x, y, blu[4])
            elif u < 0.65:
                pset(img, x, y, blu[3])
            else:
                pset(img, x, y, blu[2])
        else:
            if u < -0.68:
                idx = 3
            elif u < -0.28:
                idx = 5 if (x == 13 and 24 <= y <= 27) else 4
            elif u < 0.18:
                idx = 3
            elif u < 0.58:
                idx = 2
            else:
                idx = 1
            if y == 24:
                idx = max(1, idx - 1)
            pset(img, x, y, blu[idx])

    # 4. Wide white ceramic funnel
    funnel_mask = set()
    top_oval = set()
    cavity_oval = set()
    row_rx = {}

    # Funnel cone made of stacked 3/4 ellipses tapering to pointed tip at (16, 20)
    yc = 5.5
    while yc <= 20.1:
        if yc <= 17.5:
            t = (yc - 5.5) / 12.0
            rx_c = 10.4 * (1.0 - t) + 1.6 * t
        else:
            t = (yc - 17.5) / 2.6
            rx_c = 1.6 * (1.0 - t) + 0.55 * t
        ry_c = max(0.55, 0.37 * rx_c)
        iy_center = int(round(yc))
        row_rx[iy_center] = max(row_rx.get(iy_center, 1.0), rx_c)
        for y in range(max(0, int(yc - ry_c - 1)), min(32, int(yc + ry_c + 2))):
            for x in range(max(0, int(16.0 - rx_c - 1)), min(32, int(16.0 + rx_c + 2))):
                if ((x - 16.0) / rx_c) ** 2 + ((y - yc) / ry_c) ** 2 <= 1.0:
                    funnel_mask.add((x, y))
        yc += 0.25

    for y in range(1, 11):
        for x in range(5, 28):
            if ((x - 16.0) / 10.4) ** 2 + ((y - 5.5) / 3.9) ** 2 <= 1.0:
                top_oval.add((x, y))
                funnel_mask.add((x, y))
            if ((x - 16.0) / 8.5) ** 2 + ((y - 5.6) / 2.7) ** 2 <= 1.0:
                cavity_oval.add((x, y))

    for (x, y) in funnel_mask:
        if is_boundary(funnel_mask, x, y):
            pset(img, x, y, wht[0])
            continue
        if (x, y) in cavity_oval:
            # Inner ceramic funnel wall behind charcoal
            pset(img, x, y, wht[2] if x < 14 else (wht[3] if x < 18 else wht[4]))
        elif (x, y) in top_oval:
            # Glazed white rolled rim of wide funnel mouth
            u = (x - 16.0) / 10.4
            if y >= 6 and u < 0.15:
                pset(img, x, y, wht[6])
            elif u < -0.1:
                pset(img, x, y, wht[6] if y <= 4 else wht[5])
            elif u < 0.45:
                pset(img, x, y, wht[5])
            else:
                pset(img, x, y, wht[4] if y >= 6 else wht[3])
        else:
            rx_here = row_rx.get(y, max(1.2, (21 - y) * 0.7))
            u = (x - 16.0) / rx_here
            if u < -0.68:
                idx = 4
            elif u < -0.25:
                idx = 6
            elif u < 0.15:
                idx = 5
            elif u < 0.50:
                idx = 3
            elif u < 0.80:
                idx = 2
            else:
                idx = 1
            pset(img, x, y, wht[idx])

    # Crisp pointed tip detail dipping over dark crock opening
    pset(img, 16, 19, wht[5])
    pset(img, 16, 20, wht[6])
    pset(img, 15, 20, wht[0])
    pset(img, 17, 20, wht[0])
    pset(img, 16, 21, wht[0])

    # 5. Charcoal lumps visible inside funnel mouth
    lumps = [
        (10.2, 5.6, 2.2, 1.5),
        (13.2, 4.9, 2.4, 1.6),
        (16.3, 4.6, 2.5, 1.6),
        (19.4, 5.0, 2.3, 1.6),
        (21.8, 5.7, 2.1, 1.4),
        (12.5, 6.5, 2.4, 1.4),
        (16.0, 6.6, 2.6, 1.5),
        (19.5, 6.5, 2.4, 1.4),
    ]
    # Keep front white ceramic rim intact in front of lumps
    front_rim = {(x, y) for (x, y) in (top_oval - cavity_oval) if y >= 6}

    for lx, ly, lrx, lry in lumps:
        lmask = set()
        for y in range(2, 9):
            for x in range(7, 25):
                if (x, y) in front_rim:
                    continue
                if ((x - 16.0) / 8.7) ** 2 + ((y - 5.3) / 2.9) ** 2 > 1.0:
                    continue
                if ((x - lx) / lrx) ** 2 + ((y - ly) / lry) ** 2 <= 1.0:
                    lmask.add((x, y))
        for (x, y) in lmask:
            if is_boundary(lmask, x, y):
                pset(img, x, y, kur[0])
            else:
                dx, dy = x - lx, y - ly
                if dx + dy < -0.4:
                    pset(img, x, y, kur[4])
                elif dx + dy < 0.35:
                    pset(img, x, y, kur[3])
                elif dx > 0.4:
                    pset(img, x, y, kur[1])
                else:
                    pset(img, x, y, kur[2])

    # Sharp dry charcoal facet highlights
    for hx, hy in ((12, 4), (16, 4), (15, 6), (19, 4)):
        if (hx, hy) not in front_rim:
            pset(img, hx, hy, kur[5])

    # Restore inner dark outline between front white rim and charcoal bed
    for (x, y) in front_rim:
        if (x, y - 1) in cavity_oval and img.getpixel((x, y - 1)) in kur:
            pset(img, x, y, wht[6] if x <= 17 else wht[4])

    # 6. Oak tripod support collar (front arc) & two front splayed oak legs
    collar_mask = set()
    for y in range(10, 15):
        for x in range(8, 25):
            nx = (x - 16.0) / 7.6
            if abs(nx) <= 1.0:
                yc_front = 10.8 + 2.1 * math.sqrt(max(0.0, 1.0 - nx * nx))
                if yc_front - 1.1 <= y <= yc_front + 1.2:
                    collar_mask.add((x, y))

    for (x, y) in collar_mask:
        if is_boundary(collar_mask, x, y):
            pset(img, x, y, wd[0])
        else:
            u = (x - 16.0) / 7.6
            if u < -0.25:
                pset(img, x, y, wd[6] if u > -0.65 else wd[5])
            elif u < 0.25:
                pset(img, x, y, wd[4])
            elif u < 0.65:
                pset(img, x, y, wd[3])
            else:
                pset(img, x, y, wd[2])

    # Front-left and front-right splayed oak legs
    draw_oak_leg(img, 8.6, 11.4, 3.4, 28.8, 1.75, shade_bias=0)
    draw_oak_leg(img, 23.4, 11.4, 28.6, 28.8, 1.75, shade_bias=-1)

    # Dummy ImageDraw touch to confirm standard Pillow draw compatibility
    _ = ImageDraw.Draw(img)
    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.size[1]):
        for x in range(img.size[0]):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-spiral-shell-retort", (32, 32), make_spiral_shell_retort()),
        ("fa-red-wax-cake-stack", (32, 16), make_red_wax_cake_stack()),
        ("fa-tripod-filter-cone", (32, 32), make_tripod_filter_cone()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()