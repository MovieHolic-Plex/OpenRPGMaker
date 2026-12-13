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
VALID_RGBS = {c[:3] for cols in PAL.values() for c in cols}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def dist_to_segment(px_x, px_y, ax, ay, bx, by):
    vx = bx - ax
    vy = by - ay
    wx = px_x - ax
    wy = px_y - ay
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(px_x - ax, px_y - ay), ax, ay
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    cx = ax + t * vx
    cy = ay + t * vy
    return math.hypot(px_x - cx, px_y - cy), cx, cy


def dist_to_polyline(px_x, px_y, pts):
    best_d = 1e9
    best_cx = pts[0][0]
    best_cy = pts[0][1]
    for i in range(len(pts) - 1):
        d, cx, cy = dist_to_segment(
            px_x, px_y, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]
        )
        if d < best_d:
            best_d = d
            best_cx = cx
            best_cy = cy
    return best_d, best_cx, best_cy


def draw_bentwood_tube(img, pts, radius=1.18, outline_w=0.95):
    fw = PAL["floorwood"]
    outline_col = PAL["wood"][0]
    w, h = img.size

    # Pass 1: dark material outline
    for y in range(h):
        for x in range(w):
            d, _, _ = dist_to_polyline(x, y, pts)
            if radius < d <= radius + outline_w:
                px(img, x, y, outline_col)

    # Pass 2: 3/4 top-down shaded wooden core
    for y in range(h):
        for x in range(w):
            d, cx, cy = dist_to_polyline(x, y, pts)
            if d <= radius:
                nx = (x - cx) / max(radius, 0.01)
                ny = (y - cy) / max(radius, 0.01)
                global_right = (x - 15.5) / 16.0
                light = -0.45 * nx - 0.75 * ny - 0.22 * global_right
                if light > 0.28:
                    col = fw[5]
                elif light > -0.02:
                    col = fw[4]
                elif light > -0.32:
                    col = fw[3]
                elif light > -0.58:
                    col = fw[2]
                else:
                    col = fw[1]
                px(img, x, y, col)


def fill_bentwood_core_only(img, pts, radius=1.18):
    fw = PAL["floorwood"]
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d, cx, cy = dist_to_polyline(x, y, pts)
            if d <= radius:
                nx = (x - cx) / max(radius, 0.01)
                ny = (y - cy) / max(radius, 0.01)
                global_right = (x - 15.5) / 16.0
                light = -0.45 * nx - 0.75 * ny - 0.22 * global_right
                if light > 0.28:
                    col = fw[5]
                elif light > -0.02:
                    col = fw[4]
                elif light > -0.32:
                    col = fw[3]
                else:
                    col = fw[2]
                px(img, x, y, col)


def draw_pretzel_bass_drum():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = PAL["ink"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    aka = PAL["aka"]
    steel = PAL["steel"]

    # 1. Opaque ground contact shadows under both oak feet and suspended drum
    for x in range(3, 9):
        px(img, x, 31, ink[0] if 4 <= x <= 7 else ink[1])
    for x in range(2, 10):
        px(img, x, 30, ink[0] if 3 <= x <= 8 else ink[1])

    for x in range(23, 29):
        px(img, x, 31, ink[0] if 24 <= x <= 27 else ink[1])
    for x in range(22, 30):
        px(img, x, 30, ink[0] if 23 <= x <= 28 else ink[1])

    for x in range(11, 21):
        px(img, x, 30, ink[0] if 13 <= x <= 18 else ink[1])
    for x in range(12, 20):
        px(img, x, 29, ink[1])

    # 2. Low horizontal oak stretcher bar connecting the two oak feet behind drum base
    draw.rectangle([8, 27, 23, 29], fill=wood[0])
    for x in range(9, 23):
        px(img, x, 27, wood[4] if x < 16 else wood[3])
        px(img, x, 28, wood[2] if x < 16 else wood[1])

    # 3. Lower bentwood cradle arms rising from the oak feet around the drum sides
    left_pillar = [(4.8, 26.2), (3.8, 22.0), (3.5, 16.0), (3.5, 10.2)]
    right_pillar = [(26.2, 26.2), (27.2, 22.0), (27.5, 16.0), (27.5, 10.2)]
    draw_bentwood_tube(img, left_pillar, radius=1.18, outline_w=0.95)
    draw_bentwood_tube(img, right_pillar, radius=1.18, outline_w=0.95)

    # 4. Two 3/4 top-down oak trestle feet (top plane at y=27, front face at y=28..29)
    # Left oak foot (x=2..9, y=26..30)
    for x in range(3, 9):
        px(img, x, 26, wood[0])
        px(img, x, 30, wood[0])
    for y in range(27, 30):
        px(img, 2, y, wood[0])
        px(img, 9, y, wood[0])
    for x in range(3, 9):
        px(img, x, 27, wood[6] if x <= 5 else wood[5])
        px(img, x, 28, wood[5] if x <= 5 else (wood[4] if x <= 7 else wood[3]))
        px(img, x, 29, wood[4] if x <= 4 else (wood[3] if x <= 7 else wood[2]))
    # Blend pillar joint onto top of left oak foot
    px(img, 4, 26, PAL["floorwood"][3])
    px(img, 5, 26, PAL["floorwood"][2])

    # Right oak foot (x=22..29, y=26..30)
    for x in range(23, 29):
        px(img, x, 26, wood[0])
        px(img, x, 30, wood[0])
    for y in range(27, 30):
        px(img, 22, y, wood[0])
        px(img, 29, y, wood[0])
    for x in range(23, 29):
        px(img, x, 27, wood[5] if x <= 25 else wood[4])
        px(img, x, 28, wood[4] if x <= 25 else (wood[3] if x <= 27 else wood[2]))
        px(img, x, 29, wood[3] if x <= 24 else (wood[2] if x <= 27 else wood[1]))
    # Blend pillar joint onto top of right oak foot
    px(img, 26, 26, PAL["floorwood"][3])
    px(img, 27, 26, PAL["floorwood"][2])

    # 5. Upright 3/4 Top-Down Bass Drum (y=12..28, x=8..23)
    # 5a. Top cylindrical barrel & rear cedar hoop (receding 4px above front face)
    cx = 15.5
    cy_back = 18.0
    rx_b, ry_b = 7.4, 5.8
    cy_front = 22.0
    rx_f, ry_f = 7.6, 6.3

    for y in range(12, 23):
        for x in range(8, 24):
            # Inside top barrel projection between rear ellipse and front ellipse
            dx_b = (x - cx) / rx_b
            if abs(dx_b) > 1.0:
                continue
            y_rear_edge = cy_back - ry_b * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))
            if y < int(round(y_rear_edge)):
                continue

            # Outer boundary of barrel
            is_top_outline = y == int(round(y_rear_edge))
            is_side_outline = abs(dx_b) > 0.90
            if is_top_outline or is_side_outline:
                px(img, x, y, wood[0])
            elif y == int(round(y_rear_edge)) + 1:
                # Rear cedar wooden hoop visible along the back of the top plane
                if dx_b < -0.35:
                    px(img, x, y, cedar[5])
                elif dx_b < 0.25:
                    px(img, x, y, cedar[4])
                elif dx_b < 0.65:
                    px(img, x, y, cedar[3])
                else:
                    px(img, x, y, cedar[2])
            else:
                # Curved mahogany wooden drum shell top plane
                if y == int(round(y_rear_edge)) + 2 and abs(dx_b) < 0.78:
                    # Subtle crease beside rear hoop
                    base_idx = 3 if dx_b < 0.1 else 2
                else:
                    if dx_b < -0.55:
                        base_idx = 4
                    elif dx_b < -0.10:
                        base_idx = 5
                    elif dx_b < 0.30:
                        base_idx = 4
                    elif dx_b < 0.65:
                        base_idx = 3
                    else:
                        base_idx = 2
                if y == 14 and -0.45 <= dx_b <= -0.15:
                    base_idx = 6
                px(img, x, y, aka[base_idx])

    # 5b. Steel tension rods running front-to-back across the top cylindrical shell
    for rod_x, hi_col, lo_col in [
        (11, steel[6], steel[3]),
        (14, steel[6], steel[4]),
        (17, steel[5], steel[3]),
        (20, steel[4], steel[2]),
    ]:
        dx_b = (rod_x - cx) / rx_b
        y_start = int(round(cy_back - ry_b * math.sqrt(max(0.0, 1.0 - dx_b * dx_b)))) + 1
        y_end = int(round(cy_front - ry_f * math.sqrt(max(0.0, 1.0 - ((rod_x - cx) / rx_f) ** 2))))
        px(img, rod_x, y_start, lo_col)
        for ry_pos in range(y_start + 1, y_end + 1):
            px(img, rod_x, ry_pos, hi_col)

    # 5c. Front cedar hoop & 100% PLAIN cream drumhead (nothing drawn on drumhead)
    for y in range(15, 29):
        for x in range(8, 24):
            lx = (x - cx) / rx_f
            ly = (y - cy_front) / ry_f
            d = math.hypot(lx, ly)
            if d > 1.0:
                continue

            if d > 0.87:
                # Outer edge of front hoop: dark seam on bottom/sides, cedar seam against top barrel
                if ly < -0.25 and abs(lx) < 0.86:
                    px(img, x, y, cedar[1])
                else:
                    px(img, x, y, wood[0])
            elif d > 0.71:
                # Front wooden hoop (cedar)
                light = -0.60 * lx - 0.75 * ly
                if light > 0.42:
                    col = cedar[6]
                elif light > 0.12:
                    col = cedar[5]
                elif light > -0.20:
                    col = cedar[4]
                elif light > -0.50:
                    col = cedar[3]
                else:
                    col = cedar[2]
                px(img, x, y, col)
            else:
                # Plain cream vellum drumhead: pure smooth planar lighting, zero markings
                if d > 0.59 and (lx < 0.20 and ly < 0.20):
                    col = cream[3]
                else:
                    v_light = -0.48 * lx - 0.58 * ly
                    if v_light > 0.10:
                        col = cream[6]
                    elif v_light > -0.24:
                        col = cream[5]
                    else:
                        col = cream[4]
                px(img, x, y, col)

    # Tiny steel claw hooks on the outer edge of the front wooden hoop
    for hx, hy, c_main in [
        (11, 16, steel[5]),
        (14, 16, steel[6]),
        (17, 16, steel[5]),
        (20, 16, steel[4]),
        (9, 25, steel[4]),
        (22, 25, steel[3]),
    ]:
        px(img, hx, hy, c_main)

    # 6. Steel side mounting trunnions clamping drum shell to the wooden pretzel frame
    for tx in range(5, 9):
        px(img, tx, 20, steel[1])
        px(img, tx, 21, steel[6] if tx in (6, 7) else steel[4])
        px(img, tx, 22, steel[0])
    for tx in range(23, 27):
        px(img, tx, 20, steel[1])
        px(img, tx, 21, steel[5] if tx in (24, 25) else steel[3])
        px(img, tx, 22, steel[0])

    # 7. Thick Pretzel-Shaped Wooden Frame Knot rising clear above the drumhead (y=1..11)
    # Strand B (Right upper loop -> Under-strand through center X-twist -> Left pretzel end-nub)
    strand_under = [
        (27.5, 10.4),
        (27.5, 5.2),
        (25.6, 2.5),
        (21.6, 2.1),
        (18.2, 2.8),
        (15.5, 5.9),
        (12.2, 9.1),
        (7.5, 9.5),
        (2.8, 9.3),
    ]
    draw_bentwood_tube(img, strand_under, radius=1.18, outline_w=0.95)
    # Seamless wood interior join between right cradle pillar and right loop
    fill_bentwood_core_only(img, [(27.5, 11.5), (27.5, 9.0)], radius=1.12)

    # Strand A (Left upper loop -> Over-strand through center X-twist -> Right pretzel end-nub)
    strand_over = [
        (3.5, 10.4),
        (3.5, 5.2),
        (5.4, 2.5),
        (9.4, 2.1),
        (12.8, 2.8),
        (15.5, 5.9),
        (18.8, 9.1),
        (23.5, 9.5),
        (28.2, 9.3),
    ]
    draw_bentwood_tube(img, strand_over, radius=1.18, outline_w=0.95)
    # Seamless wood interior join between left cradle pillar and left loop
    fill_bentwood_core_only(img, [(3.5, 11.5), (3.5, 9.0)], radius=1.12)

    # Re-stamp the tucked left pretzel end-nub overlapping the left shoulder
    draw_bentwood_tube(img, [(6.6, 9.5), (2.8, 9.3)], radius=1.10, outline_w=0.92)

    return img


def draw_presscake_disc(img, cx, cy_top, rx, ry, h, is_top_cake=False):
    straw = PAL["straw"]
    cha = PAL["cha"]

    x_min = int(math.ceil(cx - rx))
    x_max = int(math.floor(cx + rx))

    for x in range(x_min, x_max + 1):
        dx = (x - cx) / rx
        dy = ry * math.sqrt(max(0.0, 1.0 - dx * dx))
        y_back = int(math.floor(cy_top - dy + 0.35))
        y_front_lip = int(round(cy_top + dy))
        y_bot = y_front_lip + h

        # Leftmost & rightmost silhouette edge of this round cake
        if x == x_min or x == x_max:
            for y in range(y_back, y_bot + 1):
                px(img, x, y, straw[0])
            continue

        # Back/top outline and bottom separation crease outline
        px(img, x, y_back, straw[0])
        px(img, x, y_bot, cha[0] if abs(dx) < 0.55 else straw[0])

        # 2px thick extruded cylindrical front face (brown cake wrapped in golden straw mat)
        rel_x = int(round(x - cx))
        for step in range(h):
            yf = y_front_lip + step
            if step == h - 1:
                # Lower rim: continuous woven golden straw mat cradle
                if dx < -0.38:
                    idx = 5
                elif dx < 0.12:
                    idx = 4
                elif dx < 0.58:
                    idx = 3
                else:
                    idx = 2
                if (x + int(round(cy_top))) % 4 == 0 and idx > 2:
                    idx -= 1
                px(img, x, yf, straw[idx])
            else:
                # Upper rim: rich brown pressed fruit cake clasped by folded straw sides & pleats
                is_straw_strap = abs(dx) > 0.62 or rel_x in (-3, 3)
                if is_straw_strap:
                    if dx < -0.30:
                        col = straw[5]
                    elif dx < 0.25:
                        col = straw[4]
                    else:
                        col = straw[3]
                else:
                    if dx < -0.35:
                        col = cha[6]
                    elif dx < 0.15:
                        col = cha[5]
                    elif dx < 0.55:
                        col = cha[4]
                    else:
                        col = cha[3]
                px(img, x, yf, col)

        # 3/4 Top Elliptical Plane
        for y in range(y_back + 1, y_front_lip):
            ny = (y - cy_top) / ry
            r_ell = math.hypot(dx, ny)
            light = -0.58 * dx - 0.72 * ny
            is_top_straw_fold = r_ell > 0.66 or (rel_x in (-3, 3) and r_ell > 0.53)
            if is_top_straw_fold:
                if light > 0.24:
                    s_idx = 5
                elif light > -0.22:
                    s_idx = 4
                else:
                    s_idx = 3
                if (x + y) % 4 == 0 and s_idx > 2:
                    s_idx -= 1
                px(img, x, y, straw[s_idx])
            else:
                if r_ell > 0.53:
                    col = cha[3]
                elif light > 0.20:
                    col = cha[6]
                elif light > -0.18:
                    col = cha[5]
                else:
                    col = cha[4]
                px(img, x, y, col)

    if is_top_cake:
        # Subtle pressed pear pomace texture flecks on the exposed brown top face
        px(img, int(round(cx)) - 2, int(round(cy_top)), cha[4])
        px(img, int(round(cx)) + 2, int(round(cy_top)) - 1, cha[4])
        px(img, int(round(cx)) + 1, int(round(cy_top)) + 1, cha[3])


def draw_perry_pear_presscake():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    ink = PAL["ink"]
    wood = PAL["wood"]
    fol = PAL["foliage"]
    moss = PAL["moss"]
    straw = PAL["straw"]

    # 1. Ground contact shadows under the 3-cake stack and the whole green pear
    for x in range(4, 18):
        px(img, x, 15, ink[0] if 6 <= x <= 15 else ink[1])
    for x in range(2, 20):
        px(img, x, 14, ink[0] if 5 <= x <= 16 else ink[1])

    for x in range(23, 29):
        px(img, x, 14, ink[0] if 24 <= x <= 27 else ink[1])
    px(img, 22, 13, ink[1])
    px(img, 29, 13, ink[1])

    # Subtle woven dark straw base mat fringe peeking beneath the bottom cake
    for x in (2, 3, 18, 19):
        px(img, x, 13, straw[1])
        px(img, x, 14, straw[0])

    # 2. Stack of three round flat brown pressed fruit cakes wrapped in straw mats (bottom-to-top)
    draw_presscake_disc(img, cx=10.5, cy_top=9.4, rx=8.0, ry=2.5, h=2, is_top_cake=False)
    draw_presscake_disc(img, cx=9.5, cy_top=6.4, rx=8.0, ry=2.5, h=2, is_top_cake=False)
    draw_presscake_disc(img, cx=10.2, cy_top=3.2, rx=7.8, ry=2.7, h=2, is_top_cake=True)

    # 3. Whole green pear sitting upright beside the stack (x=21..30, y=0..13)
    # Woody brown stem & small green leaf at top
    px(img, 26, 0, wood[2])
    px(img, 25, 1, wood[4])
    px(img, 26, 1, wood[1])
    px(img, 27, 1, fol[5])
    px(img, 28, 1, fol[2])
    px(img, 27, 2, fol[3])
    px(img, 28, 2, fol[1])

    pear_rows = {
        2: [(24, fol[1]), (25, wood[1]), (26, fol[4]), (27, fol[1])],
        3: [(23, fol[1]), (24, fol[6]), (25, fol[6]), (26, fol[5]), (27, fol[3]), (28, fol[1])],
        4: [(23, fol[1]), (24, moss[5]), (25, fol[6]), (26, fol[5]), (27, fol[3]), (28, fol[1])],
        5: [(23, fol[1]), (24, fol[6]), (25, fol[5]), (26, fol[4]), (27, fol[3]), (28, fol[1])],
        6: [
            (22, fol[1]),
            (23, fol[6]),
            (24, fol[6]),
            (25, fol[5]),
            (26, fol[4]),
            (27, fol[3]),
            (28, fol[2]),
            (29, fol[1]),
        ],
        7: [
            (21, fol[1]),
            (22, fol[5]),
            (23, fol[6]),
            (24, moss[5]),
            (25, fol[6]),
            (26, fol[5]),
            (27, fol[4]),
            (28, fol[3]),
            (29, fol[2]),
            (30, fol[1]),
        ],
        8: [
            (21, fol[1]),
            (22, fol[5]),
            (23, fol[6]),
            (24, fol[6]),
            (25, fol[5]),
            (26, fol[4]),
            (27, fol[4]),
            (28, fol[3]),
            (29, fol[2]),
            (30, fol[1]),
        ],
        9: [
            (21, fol[1]),
            (22, fol[4]),
            (23, fol[5]),
            (24, fol[5]),
            (25, fol[5]),
            (26, fol[4]),
            (27, fol[3]),
            (28, fol[3]),
            (29, fol[2]),
            (30, fol[1]),
        ],
        10: [
            (21, fol[1]),
            (22, fol[4]),
            (23, fol[5]),
            (24, fol[4]),
            (25, fol[4]),
            (26, fol[3]),
            (27, fol[3]),
            (28, fol[2]),
            (29, fol[2]),
            (30, fol[1]),
        ],
        11: [
            (22, fol[1]),
            (23, fol[3]),
            (24, fol[4]),
            (25, fol[3]),
            (26, fol[3]),
            (27, fol[2]),
            (28, fol[2]),
            (29, fol[1]),
        ],
        12: [
            (23, fol[0]),
            (24, fol[2]),
            (25, fol[2]),
            (26, fol[2]),
            (27, fol[1]),
            (28, fol[0]),
        ],
        13: [(24, fol[0]), (25, fol[0]), (26, fol[0]), (27, fol[0])],
    }

    for y, row_pixels in pear_rows.items():
        for x, col in row_pixels:
            px(img, x, y, col)

    return img


def validate_sprite(img, sprite_id, expected_size):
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
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: out-of-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pretzel-bass-drum", (32, 32), draw_pretzel_bass_drum()),
        ("fa-perry-pear-presscake", (32, 16), draw_perry_pear_presscake()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()