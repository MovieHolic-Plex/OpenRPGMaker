import sys
import os
import pathlib
import math
import random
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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for ramp in PAL.values() for rgb in ramp}


def c_rgba(ramp, idx):
    r, g, b = PAL[ramp][idx]
    return (r, g, b, 255)


def put(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def quad_bezier(p0, p1, p2, steps=50):
    pts = []
    for i in range(steps):
        t = i / float(steps)
        mt = 1.0 - t
        x = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        y = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        pts.append((x, y))
    return pts


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def dist_to_poly_edges(px, py, poly):
    best = 1e9
    n = len(poly)
    for i in range(n):
        ax, ay = poly[i]
        bx, by = poly[(i + 1) % n]
        vx, vy = bx - ax, by - ay
        wx, wy = px - ax, py - ay
        l2 = vx * vx + vy * vy
        if l2 < 1e-12:
            d = math.hypot(wx, wy)
        else:
            t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
            d = math.hypot(px - (ax + t * vx), py - (ay + t * vy))
        if d < best:
            best = d
    return best


def dist_to_seg(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    l2 = vx * vx + vy * vy
    if l2 < 1e-12:
        return math.hypot(wx, wy), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    return math.hypot(px - (ax + t * vx), py - (ay + t * vy)), t


def draw_hip_bath():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Tricorn top rim closed curve: back peak + left curled wing + right curled wing + low curved front
    v_top = (15.5, 2.0)
    v_left = (2.0, 15.0)
    v_right = (29.0, 15.0)

    top_poly = (
        quad_bezier(v_top, (7.0, 7.0), v_left, 45)
        + quad_bezier(v_left, (15.5, 24.6), v_right, 55)
        + quad_bezier(v_right, (24.0, 7.0), v_top, 45)
    )

    # Inner basin outline (inset to leave thicker curled tricorn flaps on flanks/corners and low lip at front)
    vi_top = (15.5, 5.2)
    vi_left = (5.4, 14.8)
    vi_right = (25.6, 14.8)
    inner_poly = (
        quad_bezier(vi_top, (9.4, 9.2), vi_left, 40)
        + quad_bezier(vi_left, (15.5, 21.8), vi_right, 45)
        + quad_bezier(vi_right, (21.6, 9.2), vi_top, 40)
    )

    # Shifted down inner curve for 3/4 visible interior wall above water surface
    water_top_poly = (
        quad_bezier((15.5, 7.4), (9.6, 11.0), (5.8, 15.2), 40)
        + quad_bezier((5.8, 15.2), (15.5, 21.6), (25.2, 15.2), 45)
        + quad_bezier((25.2, 15.2), (21.4, 11.0), (15.5, 7.4), 40)
    )

    # Front y of outer top rim for each x in 3..28
    front_arc = quad_bezier(v_left, (15.5, 24.6), v_right, 120)

    def front_rim_y(px):
        best_y = 15.0
        best_dx = 1e9
        for fx, fy in front_arc:
            dx = abs(fx - px)
            if dx < best_dx:
                best_dx = dx
                best_y = fy
        return best_y

    # 1. Soft opaque contact shadow on deck beneath base
    for y in range(25, 31):
        for x in range(6, 27):
            nx = (x + 0.5 - 16.0) / 9.8
            ny = (y + 0.5 - 26.8) / 3.1
            if nx * nx + ny * ny <= 1.0:
                if nx * nx + ny * ny > 0.72:
                    put(img, x, y, c_rgba("asphalt", 0))
                else:
                    put(img, x, y, c_rgba("ink", 0))

    # Build mask of exterior tub wall below the top plane
    body_mask = [[False] * w for _ in range(h)]
    top_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            if point_in_poly(px, py, top_poly):
                top_mask[y][x] = True

            # Exterior lower body from y=15..28 tapering from wings to base
            if 14.5 <= py <= 28.4:
                t = max(0.0, min(1.0, (py - 15.0) / 10.5))
                half_w = 13.0 - 4.0 * (t ** 0.78)
                # Slight flare for rolled foot ring near bottom
                if py >= 25.5:
                    half_w += 0.45
                dx = abs(px - 15.5)
                if dx <= half_w:
                    # Curved bottom ellipse cap
                    bot_y = 24.6 + 3.6 * math.sqrt(max(0.0, 1.0 - (dx / 9.5) ** 2))
                    rim_y = front_rim_y(px)
                    if py >= rim_y - 0.5 and py <= bot_y:
                        body_mask[y][x] = True

    full_tub = [[top_mask[y][x] or body_mask[y][x] for x in range(w)] for y in range(h)]

    # 2. Draw blackened-copper exterior tub body
    for y in range(h):
        for x in range(w):
            if not body_mask[y][x] or top_mask[y][x]:
                continue
            px, py = x + 0.5, y + 0.5
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + ox, y + oy
                if not (0 <= nx < w and 0 <= ny < h) or not full_tub[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, c_rgba("kuro", 0))
                continue

            dx = px - 15.5
            bot_y = 24.6 + 3.6 * math.sqrt(max(0.0, 1.0 - (abs(dx) / 9.5) ** 2))
            rim_y = front_rim_y(px)

            # Rolled base moulding
            if bot_y - py <= 1.6:
                if dx < -3.0:
                    col = c_rgba("cha", 3)
                elif dx < 2.0:
                    col = c_rgba("kuro", 3)
                elif dx < 6.0:
                    col = c_rgba("kuro", 2)
                else:
                    col = c_rgba("kuro", 1)
                put(img, x, y, col)
                continue

            # Shadow directly beneath rolled rim / front brass lip
            if py - rim_y < 1.35:
                put(img, x, y, c_rgba("kuro", 1) if dx < 3 else c_rgba("kuro", 0))
                continue

            # Cylindrical top-left lighting across blackened copper belly (kuro + warm cha copper sheen)
            if -9.5 <= dx < -5.5:
                col = c_rgba("kuro", 4) if (x + y) % 3 != 0 else c_rgba("cha", 3)
            elif -5.5 <= dx < -1.5:
                col = c_rgba("cha", 2) if y % 2 == 0 else c_rgba("kuro", 3)
            elif -1.5 <= dx < 3.5:
                col = c_rgba("kuro", 2) if (x + y) % 2 == 0 else c_rgba("cha", 1)
            elif 3.5 <= dx < 7.5:
                col = c_rgba("kuro", 1)
            else:
                # Subtle rim bounce on far right
                col = c_rgba("kuro", 2) if dx > 8.5 and y < 22 else c_rgba("kuro", 1)
            put(img, x, y, col)

    # Copper seam rivets along exterior belly
    for rx, ry, shade in ((6, 19, 4), (9, 22, 5), (13, 23, 4), (18, 23, 3), (22, 22, 2), (25, 19, 2)):
        if body_mask[ry][rx]:
            put(img, rx, ry, c_rgba("cha", shade))

    # 3. Draw top plane: rolled tricorn rim, inner copper wall, broad blue water, and low front brass lip
    for y in range(h):
        for x in range(w):
            if not top_mask[y][x]:
                continue
            px, py = x + 0.5, y + 0.5
            in_inner = point_in_poly(px, py, inner_poly)
            in_water = in_inner and point_in_poly(px, py, water_top_poly)

            if in_water:
                d_edge = dist_to_poly_edges(px, py, water_top_poly)
                # Water shading: deep blue near top-left wall shadow, broad bright blue center + crisp ripples
                if py < 8.6 or (px < 10.5 and d_edge < 1.3):
                    col = c_rgba("blue", 2)
                elif d_edge < 1.2:
                    col = c_rgba("blue", 3) if px > 16 else c_rgba("glass", 4)
                else:
                    col = c_rgba("blue", 4)
                    if (y in (10, 13, 16) and (x + y * 2) % 5 in (0, 1)) or (10 <= x <= 15 and y == 11):
                        col = c_rgba("blue", 5)
                    if (x in (11, 12) and y == 11) or (x in (16, 17, 18) and y == 14) or (x == 10 and y == 15):
                        col = c_rgba("glass", 6)
                    if px > 21.0 and py > 13.0:
                        col = c_rgba("blue", 3)
                put(img, x, y, col)
            elif in_inner:
                # Visible inner copper wall above waterline at back of bath
                if py < 6.2:
                    col = c_rgba("kuro", 1) if px < 15.5 else c_rgba("cha", 2)
                else:
                    if px < 12.5:
                        col = c_rgba("cha", 1)
                    elif px < 16.5:
                        col = c_rgba("cha", 2)
                    elif px < 21.0:
                        col = c_rgba("cha", 3)
                    else:
                        col = c_rgba("cha", 4)
                put(img, x, y, col)
            else:
                # Rim zone: check if part of the low front brass lip (x in 8..23 along front arc)
                is_front_brass = (7.8 <= px <= 23.2) and (py >= 17.2)
                is_outer_sil = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + ox, y + oy
                    if not (0 <= nx < w and 0 <= ny < h) or not full_tub[ny][nx]:
                        is_outer_sil = True
                        break
                touches_basin = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + ox, y + oy
                    if 0 <= nx < w and 0 <= ny < h and point_in_poly(nx + 0.5, ny + 0.5, inner_poly):
                        touches_basin = True
                        break
                touches_front_body = (y + 1 < h) and body_mask[y + 1][x] and not top_mask[y + 1][x]

                if is_front_brass:
                    # Low brass lip at front
                    if is_outer_sil or touches_front_body or abs(px - 8.3) < 0.6 or abs(px - 22.7) < 0.6:
                        col = c_rgba("yellow", 0)
                    elif touches_basin and px > 18.0:
                        col = c_rgba("yellow", 1)
                    else:
                        if px < 12.0:
                            col = c_rgba("yellow", 5) if touches_basin else c_rgba("yellow", 4)
                        elif px < 16.5:
                            col = c_rgba("yellow", 4)
                        elif px < 20.0:
                            col = c_rgba("yellow", 3)
                        else:
                            col = c_rgba("yellow", 2)
                    put(img, x, y, col)
                else:
                    # Blackened-copper curled tricorn rim
                    if is_outer_sil:
                        col = c_rgba("kuro", 0)
                    elif touches_front_body:
                        col = c_rgba("kuro", 0)
                    elif touches_basin:
                        col = c_rgba("kuro", 1) if px < 16 else c_rgba("cha", 2)
                    else:
                        # Left flank catches strong top-left light, right flank slightly deeper
                        if px < 15.5:
                            col = c_rgba("kuro", 4) if py < 11 else c_rgba("cha", 3)
                        else:
                            col = c_rgba("cha", 2) if py < 10 else c_rgba("kuro", 2)
                    put(img, x, y, col)

    # 4. Crisp hand-crafted scroll details on the three curled tricorn corners
    # Top-center curled corner pinch (x=13..18, y=2..6)
    put(img, 14, 3, c_rgba("kuro", 5))
    put(img, 13, 4, c_rgba("cha", 4))
    put(img, 14, 4, c_rgba("cha", 3))
    put(img, 15, 3, c_rgba("kuro", 3))
    put(img, 16, 3, c_rgba("cha", 2))
    put(img, 15, 4, c_rgba("kuro", 0))
    put(img, 16, 4, c_rgba("kuro", 0))
    put(img, 17, 3, c_rgba("kuro", 3))
    put(img, 17, 4, c_rgba("cha", 3))
    put(img, 18, 4, c_rgba("kuro", 3))

    # Left curled corner scroll (x=2..6, y=13..17)
    put(img, 3, 14, c_rgba("kuro", 5))
    put(img, 4, 13, c_rgba("kuro", 5))
    put(img, 4, 14, c_rgba("cha", 4))
    put(img, 5, 14, c_rgba("cha", 3))
    put(img, 4, 15, c_rgba("kuro", 0))
    put(img, 5, 15, c_rgba("kuro", 1))
    put(img, 3, 15, c_rgba("cha", 3))
    put(img, 4, 16, c_rgba("cha", 2))
    put(img, 5, 16, c_rgba("kuro", 3))

    # Right curled corner scroll (x=25..29, y=13..17)
    put(img, 27, 13, c_rgba("kuro", 3))
    put(img, 28, 14, c_rgba("kuro", 4))
    put(img, 27, 14, c_rgba("cha", 3))
    put(img, 26, 14, c_rgba("cha", 2))
    put(img, 27, 15, c_rgba("kuro", 0))
    put(img, 26, 15, c_rgba("kuro", 1))
    put(img, 28, 15, c_rgba("kuro", 2))
    put(img, 27, 16, c_rgba("cha", 2))
    put(img, 26, 16, c_rgba("kuro", 2))

    # Small brass rivets anchoring ends of the low front brass lip
    put(img, 9, 19, c_rgba("yellow", 5))
    put(img, 22, 19, c_rgba("yellow", 4))

    return img


def draw_deck_quilt():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cx, cy = 23.5, 25.2
    rx, ry = 21.5, 20.2
    ang_min, ang_max = -163.0, -17.0
    seam1, seam2 = -114.3, -65.7
    bind_r = 0.835

    # Diagonal fold line cutting off the right corner and folding it back inward
    ax, ay = 38.8, 10.2
    bx, by = 34.2, 22.2
    abx, aby = bx - ax, by - ay
    ab_len = math.hypot(abx, aby)
    # Outward normal pointing toward the cut-off right corner
    fnx, fny = aby / ab_len, -abx / ab_len

    def in_unfolded_fan(px, py):
        nx = (px - cx) / rx
        ny = (py - cy) / ry
        r = math.hypot(nx, ny)
        if r > 1.0:
            return False, r, 0.0
        if r < 0.055:
            return (py <= cy + 0.4), r, -90.0
        ang = math.degrees(math.atan2(ny, nx))
        return (ang_min <= ang <= ang_max), r, ang

    def sector_material(r, ang):
        if r >= bind_r:
            return "binding"
        if ang < seam1:
            return "rust_left"
        elif ang <= seam2:
            return "cream_mid"
        else:
            return "rust_right"

    top_mat = [[None] * w for _ in range(h)]
    flap_mat = [[None] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            d_fold = (px - ax) * fnx + (py - ay) * fny
            ok, r, ang = in_unfolded_fan(px, py)
            if ok and d_fold <= 0.0:
                top_mat[y][x] = sector_material(r, ang)

            # Check if folded-back right corner flap covers this pixel
            if d_fold <= 0.0:
                rx_p = px - 2.0 * d_fold * fnx
                ry_p = py - 2.0 * d_fold * fny
                ok_f, r_f, ang_f = in_unfolded_fan(rx_p, ry_p)
                if ok_f and ang_f > seam2:
                    flap_mat[y][x] = "flap_binding" if r_f >= bind_r else "flap_cream"

    # 3/4 front quilted thickness (2px below visible lower edges of the rug)
    edge_mat = [[None] * w for _ in range(h)]
    for y in range(1, h):
        for x in range(w):
            if top_mat[y][x] is not None:
                continue
            if top_mat[y - 1][x] is not None:
                edge_mat[y][x] = (top_mat[y - 1][x], 1)
            elif y >= 2 and top_mat[y - 2][x] is not None:
                edge_mat[y][x] = (top_mat[y - 2][x], 2)

    rug_mask = [[(top_mat[y][x] is not None) or (edge_mat[y][x] is not None) or (flap_mat[y][x] is not None)
                 for x in range(w)] for y in range(h)]

    # 1. Soft opaque contact shadow along the bottom deck edges
    for y in range(1, h):
        for x in range(1, w):
            if rug_mask[y][x]:
                continue
            if rug_mask[y - 1][x] or rug_mask[y - 1][x - 1]:
                if y >= 11:
                    put(img, x, y, c_rgba("ink", 0))

    # 2. Draw 3/4 front quilted thickness
    for y in range(h):
        for x in range(w):
            if edge_mat[y][x] is None:
                continue
            mat, depth = edge_mat[y][x]
            is_bottom = (y + 1 >= h) or not rug_mask[y + 1][x]
            if mat == "binding":
                col = c_rgba("kuro", 0) if (is_bottom or depth == 2) else c_rgba("kuro", 2)
            elif mat == "cream_mid":
                col = c_rgba("cream", 0) if (is_bottom or depth == 2) else c_rgba("cream", 2)
            elif mat == "rust_left":
                col = c_rgba("brick", 0) if (is_bottom or depth == 2) else c_rgba("brick", 2)
            else:
                col = c_rgba("brick", 0) if (is_bottom or depth == 2) else c_rgba("brick", 1)
            put(img, x, y, col)

    # 3. Draw flat fan quilt top surface (3 triangular sailcloth pieces + dark outer binding)
    for y in range(h):
        for x in range(w):
            mat = top_mat[y][x]
            if mat is None:
                continue
            px, py = x + 0.5, y + 0.5
            nx = (px - cx) / rx
            ny = (py - cy) / ry
            r = math.hypot(nx, ny)
            ang = math.degrees(math.atan2(ny, nx)) if r >= 0.055 else -90.0

            is_top_sil = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                qx, qy = x + ox, y + oy
                if not (0 <= qx < w and 0 <= qy < h) or not rug_mask[qy][qx]:
                    is_top_sil = True
                    break

            # Shadow cast onto top surface by the raised folded corner flap
            under_flap_shadow = False
            if flap_mat[y][x] is None:
                for ox, oy in ((1, -1), (1, 0), (2, -1), (0, -1)):
                    qx, qy = x + ox, y + oy
                    if 0 <= qx < w and 0 <= qy < h and flap_mat[qy][qx] is not None:
                        under_flap_shadow = True
                        break

            if mat == "binding":
                touches_cloth = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    qx, qy = x + ox, y + oy
                    if 0 <= qx < w and 0 <= qy < h and top_mat[qy][qx] not in (None, "binding"):
                        touches_cloth = True
                        break
                if is_top_sil or touches_cloth:
                    if touches_cloth and not is_top_sil and (x + y) % 4 == 0:
                        # Subtle sailmaker stitch tick along binding seam
                        col = c_rgba("cream", 3)
                    else:
                        col = c_rgba("kuro", 0)
                else:
                    if ang < -105:
                        col = c_rgba("kuro", 3) if r < 0.92 else c_rgba("kuro", 2)
                    elif ang < -65:
                        col = c_rgba("kuro", 2) if (x + y) % 3 != 0 else c_rgba("kuro", 3)
                    else:
                        col = c_rgba("kuro", 1) if under_flap_shadow else c_rgba("kuro", 2)
                put(img, x, y, col)
                continue

            # Seam distance to the two radial triangle seams
            d_seam1 = abs(math.radians(ang - seam1)) * r * 21.0
            d_seam2 = abs(math.radians(ang - seam2)) * r * 21.0
            on_seam = (d_seam1 < 0.62 or d_seam2 < 0.62) and r > 0.08
            near_front_edge = (y + 1 < h) and (top_mat[y + 1][x] is None)

            # Quilted concentric arc channels at r=0.38 and r=0.63
            q_trough = abs(r - 0.38) < 0.028 or abs(r - 0.63) < 0.028
            q_crest = (0.028 <= (r - 0.38) < 0.065) or (0.028 <= (r - 0.63) < 0.065)

            if mat == "cream_mid":
                if is_top_sil:
                    col = c_rgba("cream", 0)
                elif on_seam:
                    col = c_rgba("cream", 5) if y % 3 == 0 else c_rgba("cream", 1)
                elif under_flap_shadow:
                    col = c_rgba("cream", 2)
                elif near_front_edge:
                    col = c_rgba("cream", 3)
                elif q_trough:
                    col = c_rgba("cream", 3)
                elif q_crest and px < 25.0:
                    col = c_rgba("cream", 6)
                else:
                    if px < 21.5 and py < 16.0:
                        col = c_rgba("cream", 6) if (x + y) % 3 == 0 else c_rgba("cream", 5)
                    elif px < 26.5:
                        col = c_rgba("cream", 5) if (x * 3 + y) % 4 != 0 else c_rgba("cream", 4)
                    else:
                        col = c_rgba("cream", 4)
                put(img, x, y, col)
            elif mat == "rust_left":
                if is_top_sil:
                    col = c_rgba("brick", 0)
                elif on_seam:
                    col = c_rgba("cream", 4) if y % 3 == 0 else c_rgba("brick", 1)
                elif near_front_edge:
                    col = c_rgba("brick", 3)
                elif q_trough:
                    col = c_rgba("brick", 3)
                elif q_crest:
                    col = c_rgba("brick", 6) if py < 15.0 else c_rgba("brick", 5)
                else:
                    if py < 14.5:
                        col = c_rgba("brick", 5) if (x + y) % 3 != 0 else c_rgba("brick", 6)
                    else:
                        col = c_rgba("brick", 4) if (x + y * 2) % 4 != 0 else c_rgba("brick", 5)
                put(img, x, y, col)
            else:  # rust_right
                if is_top_sil:
                    col = c_rgba("brick", 0)
                elif on_seam:
                    col = c_rgba("cream", 4) if y % 3 == 0 else c_rgba("brick", 1)
                elif under_flap_shadow:
                    col = c_rgba("brick", 1) if (x + y) % 2 == 0 else c_rgba("brick", 2)
                elif near_front_edge:
                    col = c_rgba("brick", 2)
                elif q_trough:
                    col = c_rgba("brick", 2)
                elif q_crest:
                    col = c_rgba("brick", 5)
                else:
                    col = c_rgba("brick", 4) if py < 13.5 else c_rgba("brick", 3)
                put(img, x, y, col)

    # Small reinforced dark canvas hub patch at the fan apex where the 3 seams meet
    for y in range(23, 26):
        for x in range(22, 26):
            if top_mat[y][x] is not None:
                d = math.hypot(x + 0.5 - cx, y + 0.5 - 24.7)
                if d <= 1.8:
                    put(img, x, y, c_rgba("kuro", 2) if x < 24 else c_rgba("kuro", 1))

    # 4. Draw the folded-back right corner flap (cream canvas underside + dark outer binding)
    for y in range(h):
        for x in range(w):
            fmat = flap_mat[y][x]
            if fmat is None:
                continue
            is_flap_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                qx, qy = x + ox, y + oy
                if not (0 <= qx < w and 0 <= qy < h) or flap_mat[qy][qx] is None:
                    is_flap_edge = True
                    break

            px, py = x + 0.5, y + 0.5
            d_fold = abs((px - ax) * fnx + (py - ay) * fny)

            if fmat == "flap_binding":
                touches_underside = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    qx, qy = x + ox, y + oy
                    if 0 <= qx < w and 0 <= qy < h and flap_mat[qy][qx] == "flap_cream":
                        touches_underside = True
                        break
                if is_flap_edge or touches_underside:
                    col = c_rgba("kuro", 0)
                else:
                    col = c_rgba("kuro", 3) if d_fold < 2.2 else c_rgba("kuro", 2)
                put(img, x, y, col)
            else:
                if is_flap_edge:
                    col = c_rgba("cream", 0) if d_fold > 1.0 else c_rgba("cream", 2)
                elif d_fold < 1.6:
                    # Bright highlight along the raised fold ridge
                    col = c_rgba("cream", 6)
                elif py < 15.5:
                    col = c_rgba("cream", 5)
                else:
                    col = c_rgba("cream", 4) if (x + y) % 2 == 0 else c_rgba("cream", 3)
                put(img, x, y, col)

    return img


def draw_tilted_bottle(img, bx0, by0, bx1, by1):
    dx, dy = bx1 - bx0, by1 - by0
    length = math.hypot(dx, dy)
    ux, uy = dx / length, dy / length
    # Perpendicular normal pointing toward upper-left (if uy < 0, (-uy, ux) has positive x? check!)
    # We want px_norm pointing toward top-left light (-x, -y) vs bottom-right (+x, +y).
    # Let left_n point toward negative-x / upper-left side of the bottle:
    nx, ny = uy, -ux
    if nx > 0:
        nx, ny = -nx, -ny

    w, h = img.width, img.height
    b_type = [[None] * w for _ in range(h)]
    u_coord = [[0.0] * w for _ in range(h)]
    t_coord = [[0.0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5
            vx, vy = px - bx0, py - by0
            s = vx * ux + vy * uy
            t = s / length
            if t < -0.04 or t > 1.03:
                continue
            d_perp = vx * nx + vy * ny  # positive = lit left/top-left side, negative = shaded right side

            if t <= 0.43:
                # Plump rum bottle body
                rad = 3.05 if t >= 0.04 else 2.5
                mat = "glass"
            elif t <= 0.55:
                # Smooth rounded bottle shoulder
                k = (t - 0.43) / 0.12
                rad = 3.05 * (1.0 - k) + 1.45 * k + 0.25 * math.sin(k * math.pi)
                mat = "glass"
            elif t <= 0.77:
                # Narrow bottle neck
                rad = 1.42
                mat = "glass"
            elif t <= 0.86:
                # Flared glass pouring collar/lip
                rad = 1.95
                mat = "glass"
            else:
                # Cork stopper
                rad = 1.25
                mat = "cork"

            if abs(d_perp) <= rad:
                b_type[y][x] = mat
                u_coord[y][x] = d_perp / max(0.1, rad)
                t_coord[y][x] = t

    for y in range(h):
        for x in range(w):
            mat = b_type[y][x]
            if mat is None:
                continue
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                qx, qy = x + ox, y + oy
                if not (0 <= qx < w and 0 <= qy < h) or b_type[qy][qx] is None:
                    is_edge = True
                    break

            u = u_coord[y][x]
            t = t_coord[y][x]

            if mat == "cork":
                if is_edge:
                    col = c_rgba("cedar", 0)
                elif u > 0.2:
                    col = c_rgba("cedar", 5)
                elif u > -0.3:
                    col = c_rgba("cedar", 4)
                else:
                    col = c_rgba("cedar", 2)
                put(img, x, y, col)
            else:
                touches_cork = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    qx, qy = x + ox, y + oy
                    if 0 <= qx < w and 0 <= qy < h and b_type[qy][qx] == "cork":
                        touches_cork = True
                        break
                if is_edge:
                    col = c_rgba("green", 0)
                elif touches_cork:
                    col = c_rgba("green", 1)
                elif 0.77 < t <= 0.86:
                    # Flared glass lip highlight
                    col = c_rgba("green", 5) if u > 0.15 else (c_rgba("green", 3) if u > -0.3 else c_rgba("green", 1))
                elif 0.22 <= u <= 0.68:
                    # Bright diagonal glass specular streak
                    col = c_rgba("green", 5) if (0.36 <= t <= 0.72) else c_rgba("green", 4)
                elif u > 0.0:
                    col = c_rgba("green", 3)
                elif u > -0.45:
                    # Dark rum level visible inside lower bottle body
                    col = c_rgba("green", 1) if t < 0.35 else c_rgba("green", 2)
                else:
                    col = c_rgba("green", 2) if u < -0.75 else c_rgba("green", 1)
                put(img, x, y, col)


def draw_ice_chunk(img, x0, y0, cw, ch, bright=True):
    for dy in range(ch):
        for dx in range(cw):
            px, py = x0 + dx, y0 + dy
            if dx == 0 and dy == 0 and cw >= 4 and ch >= 4:
                continue
            if dx == cw - 1 and dy == ch - 1 and cw >= 4:
                continue
            is_border = (dx == 0 or dy == 0 or dx == cw - 1 or dy == ch - 1)
            if is_border:
                if dx == 0 or dy == 0:
                    col = c_rgba("glass", 2) if bright else c_rgba("blue", 2)
                else:
                    col = c_rgba("glass", 1)
            else:
                if dx <= cw // 2 and dy <= ch // 2:
                    col = c_rgba("glass", 6) if bright else c_rgba("blue", 5)
                elif dx + dy < (cw + ch) // 2 + 1:
                    col = c_rgba("glass", 5) if bright else c_rgba("blue", 4)
                else:
                    col = c_rgba("blue", 3) if bright else c_rgba("glass", 3)
            put(img, px, py, col)


def draw_bottle_ice_tub():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cx, rim_cy = 15.5, 15.8
    rim_rx, rim_ry = 10.5, 4.7
    in_rx, in_ry = 8.9, 3.3

    # 1. Opaque contact shadow beneath the low oval brass tub
    for y in range(23, 30):
        for x in range(6, 27):
            nx = (x + 0.5 - 16.0) / 9.8
            ny = (y + 0.5 - 25.4) / 3.5
            if nx * nx + ny * ny <= 1.0:
                put(img, x, y, c_rgba("ink", 0) if nx * nx + ny * ny < 0.75 else c_rgba("asphalt", 0))

    # 2. Back half of oval brass rim & dark interior tub basin
    for y in range(10, 21):
        for x in range(4, 28):
            px, py = x + 0.5, y + 0.5
            nr = ((px - cx) / rim_rx) ** 2 + ((py - rim_cy) / rim_ry) ** 2
            ir = ((px - cx) / in_rx) ** 2 + ((py - rim_cy) / in_ry) ** 2
            if nr <= 1.0:
                if ir <= 1.0:
                    put(img, x, y, c_rgba("glass", 1) if py > 14.5 else c_rgba("yellow", 1))
                elif py <= rim_cy + 0.5:
                    # Back rolled brass rim
                    n_out = ((px - cx) / (rim_rx - 0.95)) ** 2 + ((py - rim_cy) / (rim_ry - 0.95)) ** 2
                    if n_out > 1.0:
                        col = c_rgba("yellow", 0)
                    elif px < 14.0:
                        col = c_rgba("yellow", 3)
                    elif px < 20.0:
                        col = c_rgba("yellow", 4)
                    else:
                        col = c_rgba("yellow", 2)
                    put(img, x, y, col)

    # 3. Back layer of chunky blue ice mounded across the back of the tub
    back_chunks = [
        (7, 12, 4, 4, False),
        (10, 11, 4, 4, True),
        (14, 10, 4, 5, True),
        (17, 11, 4, 4, False),
        (20, 12, 4, 4, False),
    ]
    for x0, y0, cw, ch, br in back_chunks:
        draw_ice_chunk(img, x0, y0, cw, ch, br)

    # 4. Two tilted green rum bottles nestled into the ice
    draw_tilted_bottle(img, 12.2, 17.0, 6.4, 2.4)
    draw_tilted_bottle(img, 19.2, 17.0, 25.0, 3.0)

    # 5. Foreground chunky blue ice wedged between and over the lower bottle bases
    front_chunks = [
        (6, 14, 4, 4, True),
        (9, 15, 4, 4, True),
        (13, 12, 5, 5, True),
        (12, 15, 4, 5, False),
        (16, 15, 4, 5, True),
        (19, 15, 4, 4, False),
        (21, 14, 4, 4, True),
    ]
    for x0, y0, cw, ch, br in front_chunks:
        draw_ice_chunk(img, x0, y0, cw, ch, br)

    # Extra crisp specular ice highlights on prominent chunks
    for ix, iy in ((15, 13), (14, 14), (8, 15), (17, 16), (22, 15)):
        put(img, ix, iy, c_rgba("coolwhite", 5))

    # 6. Front brass tub wall & front rolled brass rim overlapping the lower ice edge
    tub_front = [[False] * w for _ in range(h)]
    rim_front = [[False] * w for _ in range(h)]

    for y in range(14, 29):
        for x in range(4, 28):
            px, py = x + 0.5, y + 0.5
            dx = px - cx

            # Front rolled rim arc (lower half of outer rim minus inner basin)
            nr = (dx / rim_rx) ** 2 + ((py - rim_cy) / rim_ry) ** 2
            ir = (dx / in_rx) ** 2 + ((py - rim_cy) / in_ry) ** 2
            if nr <= 1.0 and ir > 1.0 and py >= rim_cy - 0.5:
                rim_front[y][x] = True

            # Tapered low oval brass tub front wall below rim
            t = max(0.0, min(1.0, (py - 16.0) / 8.0))
            wall_rx = 10.2 - 1.0 * t
            if abs(dx) <= wall_rx:
                top_y = rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - (dx / rim_rx) ** 2))
                bot_y = 23.4 + 3.8 * math.sqrt(max(0.0, 1.0 - (dx / 9.3) ** 2))
                if py >= top_y - 0.4 and py <= bot_y:
                    tub_front[y][x] = True

    combined_front = [[tub_front[y][x] or rim_front[y][x] for x in range(w)] for y in range(h)]

    for y in range(14, 29):
        for x in range(4, 28):
            if not combined_front[y][x]:
                continue
            px, py = x + 0.5, y + 0.5
            dx = px - cx

            if rim_front[y][x]:
                is_rim_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    qx, qy = x + ox, y + oy
                    if not (0 <= qx < w and 0 <= qy < h):
                        is_rim_edge = True
                        break
                    qpx, qpy = qx + 0.5, qy + 0.5
                    q_ir = ((qpx - cx) / in_rx) ** 2 + ((qpy - rim_cy) / in_ry) ** 2
                    if q_ir <= 1.0 or (not combined_front[qy][qx] and qpy > rim_cy):
                        is_rim_edge = True
                        break
                if is_rim_edge and ((py > rim_cy + 3.6) or abs(dx) > 9.6):
                    col = c_rgba("yellow", 0)
                elif is_rim_edge and py < rim_cy + 2.8:
                    col = c_rgba("yellow", 1) if dx > 3 else c_rgba("yellow", 2)
                else:
                    if dx < -3.0:
                        col = c_rgba("yellow", 5)
                    elif dx < 2.5:
                        col = c_rgba("yellow", 4)
                    elif dx < 7.0:
                        col = c_rgba("yellow", 3)
                    else:
                        col = c_rgba("yellow", 2)
                put(img, x, y, col)
            else:
                # Tub front wall
                bot_y = 23.4 + 3.8 * math.sqrt(max(0.0, 1.0 - (dx / 9.3) ** 2))
                top_y = rim_cy + rim_ry * math.sqrt(max(0.0, 1.0 - (dx / rim_rx) ** 2))
                is_wall_outline = False
                for ox, oy in ((-1, 0), (1, 0), (0, 1)):
                    qx, qy = x + ox, y + oy
                    if not (0 <= qx < w and 0 <= qy < h) or not combined_front[qy][qx]:
                        is_wall_outline = True
                        break

                if is_wall_outline or (bot_y - py < 0.9):
                    col = c_rgba("yellow", 0)
                elif py - top_y < 1.0:
                    # Cast shadow directly beneath rolled brass rim
                    col = c_rgba("yellow", 1) if dx < 4.0 else c_rgba("yellow", 0)
                else:
                    # Raised mid-wall horizontal brass hoop band
                    hoop_y = 20.6 + 3.4 * math.sqrt(max(0.0, 1.0 - (dx / 9.6) ** 2))
                    on_hoop_hi = abs(py - hoop_y) < 0.55
                    on_hoop_sh = 0.55 <= (py - hoop_y) < 1.25

                    if -7.5 <= dx < -3.5:
                        col = c_rgba("yellow", 5) if on_hoop_hi or (-6.2 <= dx <= -4.5) else c_rgba("yellow", 4)
                    elif -3.5 <= dx < 1.5:
                        col = c_rgba("yellow", 5) if on_hoop_hi else (c_rgba("yellow", 2) if on_hoop_sh else c_rgba("yellow", 3))
                    elif 1.5 <= dx < 6.0:
                        col = c_rgba("yellow", 3) if on_hoop_hi else (c_rgba("yellow", 1) if on_hoop_sh else c_rgba("yellow", 2))
                    else:
                        col = c_rgba("yellow", 2) if on_hoop_hi else c_rgba("yellow", 1)
                put(img, x, y, col)

    # 7. Projecting twisted rope handles on BOTH left and right ends
    # Left brass mounting lug + projecting rope loop (x=1..5, y=15..22)
    put(img, 5, 16, c_rgba("yellow", 0))
    put(img, 5, 17, c_rgba("yellow", 4))
    put(img, 5, 18, c_rgba("yellow", 2))

    left_rope_core = [
        (4, 16, 4), (3, 16, 5), (2, 17, 5), (2, 18, 3),
        (2, 19, 4), (2, 20, 3), (3, 21, 4), (4, 21, 2), (5, 20, 3),
    ]
    left_core_xy = {(rx, ry) for rx, ry, _ in left_rope_core}
    for rx, ry, _ in left_rope_core:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            qx, qy = rx + ox, ry + oy
            if (qx, qy) not in left_core_xy and qx <= 4:
                if img.getpixel((qx, qy))[3] == 0:
                    put(img, qx, qy, c_rgba("straw", 0))
    for rx, ry, sh in left_rope_core:
        put(img, rx, ry, c_rgba("straw", sh))
    # Ensure crisp open loop notch inside left handle at (4, 18..19)
    put(img, 4, 18, (0, 0, 0, 0))
    put(img, 4, 19, (0, 0, 0, 0))

    # Right brass mounting lug + projecting rope loop (x=26..30, y=15..22)
    put(img, 26, 16, c_rgba("yellow", 0))
    put(img, 26, 17, c_rgba("yellow", 3))
    put(img, 26, 18, c_rgba("yellow", 1))

    right_rope_core = [
        (27, 16, 3), (28, 16, 4), (29, 17, 3), (29, 18, 2),
        (29, 19, 3), (29, 20, 2), (28, 21, 3), (27, 21, 1), (26, 20, 2),
    ]
    right_core_xy = {(rx, ry) for rx, ry, _ in right_rope_core}
    for rx, ry, _ in right_rope_core:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            qx, qy = rx + ox, ry + oy
            if (qx, qy) not in right_core_xy and qx >= 27:
                if img.getpixel((qx, qy))[3] == 0:
                    put(img, qx, qy, c_rgba("straw", 0))
    for rx, ry, sh in right_rope_core:
        put(img, rx, ry, c_rgba("straw", sh))
    # Ensure crisp open loop notch inside right handle at (27, 18..19)
    put(img, 27, 18, (0, 0, 0, 0))
    put(img, 27, 19, (0, 0, 0, 0))

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-captains-hip-bath", (32, 32), draw_hip_bath()),
        ("fa-pirate-deck-quilt", (48, 32), draw_deck_quilt()),
        ("fa-pirate-bottle-ice-tub", (32, 32), draw_bottle_ice_tub()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()