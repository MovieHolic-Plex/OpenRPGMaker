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
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {
    (c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def get_px(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def fill_ellipse(img, cx, cy, rx, ry, color):
    w, h = img.size
    for y in range(max(0, int(math.floor(cy - ry - 1))), min(h, int(math.ceil(cy + ry + 2)))):
        for x in range(max(0, int(math.floor(cx - rx - 1))), min(w, int(math.ceil(cx + rx + 2)))):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                img.putpixel((x, y), color)


def dist_point_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(px - ax, py - ay), ax, ay, 0.0
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - bx, py - by), bx, by, 1.0
    t = c1 / c2
    qx, qy = ax + t * vx, ay + t * vy
    return math.hypot(px - qx, py - qy), qx, qy, t


def dist_to_polyline(px, py, pts):
    best_d = 1e9
    best_q = (pts[0][0], pts[0][1])
    for i in range(len(pts) - 1):
        d, qx, qy, _ = dist_point_to_segment(
            px, py, pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1]
        )
        if d < best_d:
            best_d = d
            best_q = (qx, qy)
    return best_d, best_q[0], best_q[1]


def draw_eclipse_tailors_dummy():
    """32x48 px: Headless tailor's form on a black tripod in a circular gold cape,
    with a dark crescent cut from one shoulder and a pointed hem at the front."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    kuro = PAL["kuro"]
    asph = PAL["asphalt"]
    pave = PAL["pavement"]
    ink = PAL["ink"]
    dwood = PAL["darkwood"]
    gold = PAL["yellow"]
    orng = PAL["orange"]

    # 1. Soft opaque contact shadow on floor under tripod feet
    fill_ellipse(img, 15.5, 44.0, 10.6, 2.4, pave[0])
    fill_ellipse(img, 15.5, 44.0, 7.6, 1.6, asph[0])
    fill_ellipse(img, 6.0, 44.2, 2.5, 1.2, pave[0])
    fill_ellipse(img, 25.0, 44.2, 2.5, 1.2, pave[0])
    fill_ellipse(img, 15.5, 45.6, 2.6, 1.2, asph[0])

    # 2. Black tripod stand (kuro ramp, outlined with kuro[0])
    # Central shaft (y=36..41)
    for y in range(36, 42):
        put(img, 14, y, kuro[0])
        put(img, 15, y, kuro[4] if y % 2 == 0 else kuro[3])
        put(img, 16, y, kuro[2])
        put(img, 17, y, kuro[0])
    # Decorative hub ring at y=39..40
    for x in range(13, 19):
        put(img, x, 39, kuro[0])
        put(img, x, 41, kuro[0])
    put(img, 13, 40, kuro[0])
    put(img, 14, 40, kuro[4])
    put(img, 15, 40, kuro[5])
    put(img, 16, 40, kuro[3])
    put(img, 17, 40, kuro[2])
    put(img, 18, 40, kuro[0])

    # Left splayed tripod leg curving out to (5..7, 43..44)
    left_leg_pts = [(13.5, 40.2), (10.0, 40.8), (7.5, 42.6), (5.6, 43.8)]
    right_leg_pts = [(17.5, 40.2), (21.0, 40.8), (23.5, 42.6), (25.4, 43.8)]
    for y in range(39, 46):
        for x in range(4, 28):
            dl, qlx, qly = dist_to_polyline(x, y, left_leg_pts)
            if dl <= 1.55:
                if dl >= 0.88:
                    put(img, x, y, kuro[0])
                else:
                    put(img, x, y, kuro[4] if y <= qly else kuro[2])
            dr, qrx, qry = dist_to_polyline(x, y, right_leg_pts)
            if dr <= 1.55:
                if dr >= 0.88:
                    put(img, x, y, kuro[0])
                else:
                    put(img, x, y, kuro[3] if y <= qry else kuro[1])

    # Front central tripod leg coming forward to (14..17, 45..46)
    for y in range(41, 46):
        put(img, 14, y, kuro[0])
        put(img, 15, y, kuro[4])
        put(img, 16, y, kuro[2])
        put(img, 17, y, kuro[0])
    # Front foot pad (y=45..46)
    for x in range(14, 18):
        put(img, x, 46, kuro[0])
    put(img, 13, 45, kuro[0])
    put(img, 14, 45, kuro[3])
    put(img, 15, 45, kuro[4])
    put(img, 16, 45, kuro[2])
    put(img, 17, 45, kuro[1])
    put(img, 18, 45, kuro[0])

    # 3. Lower headless tailor's form hip/waist (visible under & beside the pointed front cape hem)
    for y in range(25, 36):
        t = (y - 25) / 10.0
        half_w = 6.5 - 1.2 * (t * t)
        x_min = int(round(15.5 - half_w))
        x_max = int(round(15.5 + half_w))
        for x in range(x_min, x_max + 1):
            if x == x_min or x == x_max:
                put(img, x, y, asph[0])
            else:
                u = (x - 15.5) / max(1.0, half_w)
                if u < -0.45:
                    col = asph[4]
                elif u < 0.05:
                    col = asph[3]
                elif u < 0.5:
                    col = asph[2]
                else:
                    col = asph[1]
                # Classic dressmaker vertical princess-seam stitching
                if x in (11, 20) and y % 2 == 0:
                    col = pave[4] if x == 11 else pave[3]
                put(img, x, y, col)

    # Turned darkwood base cap at bottom of tailor's torso (y=35..36)
    for x in range(11, 21):
        if x in (11, 20):
            put(img, x, 35, dwood[0])
        else:
            u = (x - 15.5) / 4.5
            put(img, x, 35, dwood[4] if u < -0.2 else (dwood[3] if u < 0.3 else dwood[1]))
        put(img, x, 36, dwood[0])

    # 4. Back inside collar of the circular gold cape (behind neck stump)
    for y in range(6, 10):
        for x in range(10, 22):
            nx = (x - 15.5) / 5.5
            ny = (y - 8.0) / 2.2
            if nx * nx + ny * ny <= 1.0:
                if ny < -0.45:
                    put(img, x, y, gold[0])
                else:
                    put(img, x, y, gold[1] if x < 16 else orng[1])

    # 5. Headless tailor's form neck stump & turned wooden neck finial (3/4 top plane visible)
    for y in range(4, 10):
        for x in range(12, 20):
            if x in (12, 19):
                put(img, x, y, asph[0])
            else:
                u = (x - 15.5) / 3.5
                col = asph[4] if u < -0.3 else (asph[3] if u < 0.25 else asph[1])
                if x == 15 and y >= 6:
                    col = pave[4]
                put(img, x, y, col)

    # Turned wooden neck plate top plane (y=2..5) + finial knob (y=1..3)
    for y in range(2, 6):
        for x in range(12, 20):
            nx = (x - 15.5) / 3.8
            ny = (y - 3.6) / 1.6
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                if d2 >= 0.62:
                    put(img, x, y, dwood[0])
                elif nx + ny < -0.15:
                    put(img, x, y, dwood[5])
                elif nx < 0.25:
                    put(img, x, y, dwood[4])
                else:
                    put(img, x, y, dwood[2])
    # Small top finial button (y=1..3, x=14..17)
    draw.rectangle([14, 1, 17, 2], fill=dwood[0])
    put(img, 15, 1, dwood[5])
    put(img, 16, 1, dwood[3])
    put(img, 15, 2, dwood[4])
    put(img, 16, 2, dwood[2])

    # 6. Circular gold cape with broad 3/4 top shoulder plane & pointed front hem
    def cape_bounds(x):
        dx = abs(x - 15.5)
        if dx > 12.5:
            return None
        # Smooth circular shoulder top contour
        if dx <= 4.5:
            y_top = 8
        else:
            t_sh = (dx - 4.5) / 8.0
            y_top = int(round(7.2 + 7.8 * (t_sh ** 1.75)))
        # Pointed front hem at (15..16, 34), sweeping up smoothly to circular sides
        if dx <= 1.0:
            y_bot = 34
        elif dx <= 8.5:
            y_bot = int(round(34.3 - 1.02 * dx))
        else:
            t_side = (dx - 8.5) / 4.0
            y_bot = int(round(25.6 - 7.8 * (t_side ** 1.35)))
        if y_top > y_bot:
            return None
        return y_top, y_bot

    col_bounds = {x: cape_bounds(x) for x in range(32)}

    for x in range(3, 29):
        b = col_bounds[x]
        if b is None:
            continue
        y_top, y_bot = b
        b_left = col_bounds.get(x - 1)
        b_right = col_bounds.get(x + 1)

        for y in range(y_top, y_bot + 1):
            # Collar cutout opening at top center so headless neck emerges cleanly
            nx_c = (x - 15.5) / 4.6
            ny_c = (y - 7.7) / 2.2
            if nx_c * nx_c + ny_c * ny_c < 1.0:
                continue

            is_edge = (
                y == y_top
                or y == y_bot
                or b_left is None
                or y < b_left[0]
                or y > b_left[1]
                or b_right is None
                or y < b_right[0]
                or y > b_right[1]
            )
            is_collar_rim = 1.0 <= (nx_c * nx_c + ny_c * ny_c) < 1.55 and y >= 8

            if is_edge:
                put(img, x, y, gold[0])
                continue

            if is_collar_rim:
                put(img, x, y, gold[5] if x < 15 else (gold[4] if x < 18 else gold[3]))
                continue

            # Decorative bright gold trim 1px above the pointed lower hem
            if y == y_bot - 1 and y >= 20:
                put(img, x, y, gold[5] if x <= 15 else gold[4])
                continue

            # 3/4 top-down lighting: upper circular shoulder plane (y=7..19) vs draped front face (y=19..34)
            dx = x - 15.5
            dy = y - 9.0
            angle = math.atan2(max(1.0, dy), dx)
            # Radial drapery folds fanning from collar to hem
            fold = math.sin(angle * 7.0 - 0.4) * (0.28 if y > 16 else 0.12)

            # Top-left directional light + bright upper shoulder top plane
            top_plane_boost = max(0.0, (19.5 - y) / 11.5) * 0.48
            horiz_light = -dx / 13.0 * 0.46
            vert_falloff = -max(0.0, (y - 18.0) / 16.0) * 0.28
            lum = 0.52 + top_plane_boost + horiz_light + vert_falloff + fold

            if lum > 0.96:
                col = gold[5]
            elif lum > 0.72:
                col = gold[4]
            elif lum > 0.48:
                col = gold[3]
            elif lum > 0.28:
                col = gold[2]
            elif lum > 0.14:
                col = gold[1]
            else:
                col = orng[1]
            put(img, x, y, col)

    # Collar underside shadow & front golden clasp
    for x in range(12, 20):
        if get_px(img, x, 11)[3] == 255:
            put(img, x, 11, gold[1] if x >= 16 else gold[2])
    put(img, 15, 10, gold[5])
    put(img, 16, 10, gold[4])
    put(img, 15, 11, gold[3])
    put(img, 16, 11, gold[0])

    # 7. Dark crescent cut from the right shoulder (revealing dark tailor's form underneath)
    # Sharp-horned eclipse crescent (☾) on the broad right shoulder (x=17..24, y=9..18)
    def in_crescent(px, py):
        ox = (px - 21.3) / 4.6
        oy = (py - 13.8) / 5.0
        ix = (px - 24.0) / 3.7
        iy = (py - 13.8) / 4.2
        return (ox * ox + oy * oy <= 1.0) and (ix * ix + iy * iy > 1.0)

    crescent_pts = {
        (x, y)
        for y in range(8, 20)
        for x in range(16, 26)
        if in_crescent(x, y) and get_px(img, x, y)[3] == 255
    }

    # Outline the cut edge in the gold cape with gold[0] fabric thickness bevel
    for cx, cy in crescent_pts:
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if (nx, ny) not in crescent_pts and get_px(img, nx, ny)[3] == 255:
                put(img, nx, ny, gold[0])

    # Fill the crescent cutout with the dark tailor's form shoulder & cast lip shadow
    for cx, cy in sorted(crescent_pts):
        cast_shadow = ((cx - 1, cy) not in crescent_pts) or ((cx, cy - 1) not in crescent_pts)
        if cast_shadow:
            put(img, cx, cy, ink[0])
        elif cx >= 21 or cy >= 16:
            put(img, cx, cy, ink[1])
        else:
            # Subtle dark form midtone + dressmaker seam dot inside cutout
            if cx == 19 and cy in (12, 14):
                put(img, cx, cy, asph[3])
            else:
                put(img, cx, cy, ink[2])

    return img


def draw_wishbone_rocking_bell():
    """32x32 px: A wide purple bell sits mouth-up between two forked branches
    on a rocker base, with its large golden clapper visible inside the near rim."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    stone = PAL["stone"]
    conc = PAL["concrete"]
    pink = PAL["pink"]
    roof = PAL["rooftile"]
    white = PAL["white"]
    gold = PAL["yellow"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the curved rocker runners
    fill_ellipse(img, 15.5, 28.2, 12.2, 2.2, pave[0])
    fill_ellipse(img, 15.5, 28.4, 8.5, 1.5, asph[0])

    # 2. Back curved rocker rail & cross-stretchers (3/4 top-down rocker base)
    def draw_rocker_rail(y_center_mid, curvature, x_start, x_end, is_front):
        pts = []
        for i in range(25):
            xf = x_start + (x_end - x_start) * (i / 24.0)
            yf = y_center_mid - curvature * ((xf - 15.5) ** 2)
            pts.append((xf, yf))
        rad = 1.85 if is_front else 1.55
        for y in range(16, 31):
            for x in range(1, 31):
                d, qx, qy = dist_to_polyline(x, y, pts)
                if d <= rad:
                    if d >= rad - 0.85:
                        put(img, x, y, wood[0])
                    else:
                        dy = y - qy
                        horiz = (15.5 - x) / 14.0
                        if dy < -0.25:
                            col = cedar[5] if (is_front and horiz > -0.2) else wood[6]
                        elif dy < 0.35:
                            col = wood[5] if horiz > -0.1 else wood[4]
                        else:
                            col = wood[3] if is_front else wood[2]
                        put(img, x, y, col)

    # Back rocker rail
    draw_rocker_rail(24.6, 0.032, 3.2, 27.8, is_front=False)

    # Cross-stretchers joining back rail to front rail (left, center, right)
    stretchers = [
        [(5.8, 21.6), (4.6, 24.4)],
        [(15.5, 24.6), (15.5, 27.5)],
        [(25.2, 21.6), (26.4, 24.4)],
    ]
    for st in stretchers:
        for y in range(19, 29):
            for x in range(2, 30):
                d, qx, qy = dist_to_polyline(x, y, st)
                if d <= 1.65:
                    if d >= 0.9:
                        if get_px(img, x, y) not in wood[1:]:
                            put(img, x, y, wood[0])
                    else:
                        put(img, x, y, wood[5] if x <= qx else wood[3])

    # 3. Back prongs & lower stems of the two wishbone forked branches
    def draw_branch_stroke(pts, rad, is_right_side):
        interior_set = set(wood[1:]) | set(cedar[1:])
        for y in range(2, 28):
            for x in range(1, 31):
                d, qx, qy = dist_to_polyline(x, y, pts)
                if d <= rad:
                    existing = get_px(img, x, y)
                    if d >= rad - 0.88:
                        if existing not in interior_set:
                            put(img, x, y, wood[0])
                    else:
                        nx = (x - qx) / max(0.5, rad)
                        ny = (y - qy) / max(0.5, rad)
                        lit = -0.65 * nx - 0.55 * ny - (0.12 if is_right_side else 0.0)
                        if lit > 0.35:
                            col = cedar[5]
                        elif lit > 0.08:
                            col = wood[6]
                        elif lit > -0.2:
                            col = wood[4]
                        else:
                            col = wood[2]
                        put(img, x, y, col)

    # Left branch stem + back wishbone prong
    draw_branch_stroke([(5.2, 23.0), (5.0, 15.2)], 1.75, is_right_side=False)
    draw_branch_stroke([(5.0, 15.2), (5.2, 10.5), (5.6, 5.8)], 1.55, is_right_side=False)

    # Right branch stem + back wishbone prong
    draw_branch_stroke([(25.8, 23.0), (26.0, 15.2)], 1.75, is_right_side=True)
    draw_branch_stroke([(26.0, 15.2), (25.8, 10.5), (25.4, 5.8)], 1.55, is_right_side=True)

    # 4. Wide purple bell sitting mouth-up (y=3..23, x=6..25)
    # Exterior profile half-widths by y
    bell_rx = {
        8: 9.6,
        9: 9.5,
        10: 9.1,
        11: 8.6,
        12: 8.1,
        13: 7.8,
        14: 7.6,
        15: 7.7,
        16: 8.1,  # Raised decorative waist molding band
        17: 7.8,
        18: 7.2,
        19: 6.5,
        20: 5.5,
        21: 4.2,
        22: 2.6,
        23: 1.2,  # Bottom crown button hovering above center rocker stretcher
    }

    for y in range(8, 24):
        rx = bell_rx[y]
        x0 = int(round(15.5 - rx))
        x1 = int(round(15.5 + rx))
        rx_above = bell_rx.get(y - 1, rx)
        rx_below = bell_rx.get(y + 1, 0.0)
        x0_b = int(round(15.5 - rx_below)) if rx_below > 0 else 16
        x1_b = int(round(15.5 + rx_below)) if rx_below > 0 else 15

        for x in range(x0, x1 + 1):
            is_outline = (
                x == x0
                or x == x1
                or y == 23
                or (y == 22 and (x < x0_b or x > x1_b))
                or (rx_below > 0 and (x < x0_b - 1 or x > x1_b + 1))
                or (x < int(round(15.5 - rx_above)) or x > int(round(15.5 + rx_above)))
            )
            if is_outline and y >= 11:
                put(img, x, y, ink[0])
                continue

            u = (x - 15.5) / max(1.0, rx)
            is_band = y == 16

            # Rich purple cylindrical shading (top-left light, warm plum core, deep violet right)
            if u < -0.78:
                col = conc[1]
            elif u < -0.42:
                col = white[2] if is_band else white[1]
            elif u < -0.10:
                col = white[1] if is_band else white[0]
            elif u < 0.22:
                col = pink[2] if is_band else conc[1]
            elif u < 0.50:
                col = pink[1] if (y % 2 == 0 or is_band) else stone[1]
            elif u < 0.76:
                col = roof[1] if y < 18 else ink[2]
            else:
                col = ink[1]

            if y == 17 and abs(u) < 0.82:
                # Subtle shadow crease directly under the raised waist band
                col = ink[2] if u < 0.2 else ink[1]

            put(img, x, y, col)

    # Clean continuous bottom outline on bell dome
    for y in range(18, 24):
        rx = bell_rx[y]
        x0 = int(round(15.5 - rx))
        x1 = int(round(15.5 + rx))
        put(img, x0, y, ink[0])
        put(img, x1, y, ink[0])
        if y >= 21:
            for x in range(x0, x1 + 1):
                if get_px(img, x, y + 1) not in (
                    ink[0], ink[1], ink[2], roof[1], stone[1], pink[1], pink[2], conc[1], white[0], white[1], white[2]
                ):
                    put(img, x, y, ink[0])

    # 5. Wide open top mouth plane of the upturned purple bell (y=3..13, ~40% of bell height)
    cx_m, cy_m = 15.5, 8.0
    rx_out, ry_out = 9.7, 5.1
    rx_in, ry_in = 7.5, 3.5

    for y in range(2, 15):
        for x in range(5, 27):
            nx_o = (x - cx_m) / rx_out
            ny_o = (y - cy_m) / ry_out
            do2 = nx_o * nx_o + ny_o * ny_o
            if do2 > 1.0:
                continue

            nx_i = (x - cx_m) / rx_in
            ny_i = (y - (cy_m + 0.15)) / ry_in
            di2 = nx_i * nx_i + ny_i * ny_i

            if do2 >= 0.81:
                # Outer contour of flared bell rim
                put(img, x, y, ink[0])
            elif di2 >= 1.0:
                # Thick beveled top rim of the purple bell
                if di2 < 1.24:
                    # Inner rim lip edge
                    put(img, x, y, ink[1] if ny_o < 0.1 else white[1])
                else:
                    rim_lit = -0.6 * nx_o - 0.6 * ny_o
                    if rim_lit > 0.35:
                        put(img, x, y, white[2])
                    elif rim_lit > 0.0:
                        put(img, x, y, white[1])
                    elif rim_lit > -0.35:
                        put(img, x, y, white[0])
                    else:
                        put(img, x, y, conc[1])
            else:
                # Concave purple interior bowl (shadowed on upper-left overhang, lit on far bottom-right wall)
                bowl_lit = 0.55 * nx_i + 0.45 * ny_i
                if bowl_lit < -0.32:
                    put(img, x, y, ink[0])
                elif bowl_lit < -0.02:
                    put(img, x, y, ink[1])
                elif bowl_lit < 0.28:
                    put(img, x, y, roof[1])
                elif bowl_lit < 0.55:
                    put(img, x, y, pink[1])
                else:
                    put(img, x, y, conc[1])

    # 6. Large golden clapper visible inside the near rim (clipped cleanly inside the mouth cavity)
    def inside_mouth(px, py):
        nx_i = (px - cx_m) / (rx_in - 0.2)
        ny_i = (py - (cy_m + 0.15)) / (ry_in - 0.15)
        return (nx_i * nx_i + ny_i * ny_i) < 1.0

    # Clapper stem emerging from deeper center toward near rim
    for sx, sy, scol in [
        (14, 6, gold[0]), (15, 6, gold[2]),
        (14, 7, gold[1]), (15, 7, gold[3]), (16, 7, gold[0]),
        (15, 8, gold[3]),
    ]:
        if inside_mouth(sx, sy):
            put(img, sx, sy, scol)

    # Large golden clapper ball (cx=16.0, cy=9.4, rx=3.1, ry=2.5) nestled against the near inner rim
    cx_c, cy_c = 16.0, 9.3
    rx_c, ry_c = 3.15, 2.45
    for y in range(6, 13):
        for x in range(12, 21):
            if not inside_mouth(x, y):
                continue
            nx = (x - cx_c) / rx_c
            ny = (y - cy_c) / ry_c
            dc2 = nx * nx + ny * ny
            if dc2 <= 1.0:
                if dc2 >= 0.64:
                    put(img, x, y, gold[0])
                else:
                    lit = -0.65 * nx - 0.65 * ny
                    if lit > 0.42:
                        put(img, x, y, gold[5])
                    elif lit > 0.12:
                        put(img, x, y, gold[4])
                    elif lit > -0.22:
                        put(img, x, y, gold[3])
                    else:
                        put(img, x, y, gold[2])

    # Re-enforce the near front purple rim lip overlapping the bottom of the clapper at y=11..12
    for x in range(11, 21):
        for y in (11, 12):
            nx_i = (x - cx_m) / rx_in
            ny_i = (y - (cy_m + 0.15)) / ry_in
            di2 = nx_i * nx_i + ny_i * ny_i
            nx_o = (x - cx_m) / rx_out
            ny_o = (y - cy_m) / ry_out
            do2 = nx_o * nx_o + ny_o * ny_o
            if 0.96 <= di2 and do2 < 0.81:
                put(img, x, y, white[1] if x < 16 else white[0])

    # 7. Brass side trunnion pivots resting in the Y-crotches of the wishbone branches
    for px_list, is_left in [((5, 6, 7), True), ((24, 25, 26), False)]:
        for tx in px_list:
            put(img, tx, 11, gold[0])
            put(img, tx, 12, gold[4] if is_left else gold[3])
            put(img, tx, 13, gold[2] if is_left else gold[1])
            put(img, tx, 14, gold[0])

    # 8. Front prongs of the two forked branches + front curved rocker rail
    draw_branch_stroke([(5.0, 15.5), (3.6, 12.2), (2.8, 8.6)], 1.55, is_right_side=False)
    draw_branch_stroke([(26.0, 15.5), (27.4, 12.2), (28.2, 8.6)], 1.55, is_right_side=True)

    # Front curved rocker rail (prominent 3/4 top bevel & upturned ends)
    draw_rocker_rail(27.3, 0.033, 2.2, 28.8, is_front=True)

    return img


def draw_rainbow_braid_hassock():
    """32x16 px: Three thick padded strands of red, gold and blue form a low
    braided footstool, with one chunky tassel splayed on the floor at each end."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    red = PAL["red"]
    gold = PAL["yellow"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]
    ink = PAL["ink"]

    # 1. Grounded opaque contact shadow under the braided hassock & both splayed tassels
    for x in range(1, 31):
        if 6 <= x <= 25:
            put(img, x, 13, asph[0])
            put(img, x, 14, asph[0])
            if 8 <= x <= 23:
                put(img, x, 15, pave[0])
        elif 2 <= x <= 5 or 26 <= x <= 29:
            put(img, x, 13, pave[0])
            put(img, x, 14, pave[0])

    # 2. Chunky tassels splayed on the floor at left (x=1..6) and right (x=25..30)
    def draw_tassel_finger(pts, rad, is_right):
        for y in range(6, 15):
            for x in range(0, 32):
                d, qx, qy = dist_to_polyline(x, y, pts)
                if d <= rad:
                    if d >= rad - 0.82:
                        put(img, x, y, cream[0])
                    else:
                        dy = y - qy
                        shade_bias = -0.18 if is_right else 0.08
                        lit = -0.65 * dy + shade_bias
                        if lit > 0.25:
                            col = cream[6] if not is_right else cream[5]
                        elif lit > -0.05:
                            col = cream[5] if not is_right else cream[4]
                        elif lit > -0.3:
                            col = cream[3]
                        else:
                            col = cream[2]
                        put(img, x, y, col)

    # Left splayed tassel fingers (3 chunky cord lobes fanning onto the floor)
    draw_tassel_finger([(5.5, 8.2), (3.2, 8.4), (1.6, 9.0)], 1.55, is_right=False)
    draw_tassel_finger([(5.5, 9.6), (3.0, 10.6), (1.5, 11.4)], 1.65, is_right=False)
    draw_tassel_finger([(5.8, 10.8), (3.8, 12.2), (2.4, 13.0)], 1.60, is_right=False)

    # Right splayed tassel fingers
    draw_tassel_finger([(25.5, 8.2), (27.8, 8.4), (29.4, 9.0)], 1.55, is_right=True)
    draw_tassel_finger([(25.5, 9.6), (28.0, 10.6), (29.5, 11.4)], 1.65, is_right=True)
    draw_tassel_finger([(25.2, 10.8), (27.2, 12.2), (28.6, 13.0)], 1.60, is_right=True)

    # Solid dark interior core behind braid so no transparent pinholes appear in crevices
    for y in range(3, 13):
        for x in range(6, 26):
            put(img, x, y, ink[0])

    # 3. Three thick padded braided strands (Red, Gold, Blue) in 3/4 top-down view
    # Top braided plane: y=1..7 (~46% height); Front rounded vertical bolsters: y=7..13
    def draw_braid_strand(pts, rad, ramp):
        same_interior = set(ramp[1:])
        for y in range(1, 15):
            for x in range(5, 27):
                d, qx, qy = dist_to_polyline(x, y, pts)
                if d <= rad:
                    existing = get_px(img, x, y)
                    if d >= rad - 0.88:
                        # Seamless self-weld where the same strand bends from top plane to front bolster
                        if existing not in same_interior:
                            put(img, x, y, ramp[0])
                    else:
                        nx = (x - qx) / max(0.5, rad)
                        ny = (y - qy) / max(0.5, rad)
                        tube_lit = -0.52 * nx - 0.72 * ny
                        # 3/4 perspective plane lighting: bright top plane (y<=7), shaded vertical front face (y>=8)
                        if y <= 6:
                            plane_lit = 0.28 - 0.02 * max(0, x - 14)
                        elif y <= 8:
                            plane_lit = 0.10 - 0.02 * max(0, x - 14)
                        elif y <= 10:
                            plane_lit = -0.14 - 0.015 * max(0, x - 14)
                        else:
                            plane_lit = -0.38 - 0.015 * max(0, x - 14)

                        lum = 0.50 + 0.42 * tube_lit + plane_lit
                        if lum > 0.82:
                            col = ramp[5]
                        elif lum > 0.58:
                            col = ramp[4]
                        elif lum > 0.36:
                            col = ramp[3]
                        elif lum > 0.18:
                            col = ramp[2]
                        else:
                            col = ramp[1]
                        put(img, x, y, col)

    r_tube = 2.75
    # Exact 3-strand topological weave (Back-over-Mid, Front-over-Mid alternating):
    # 1) Gold back-left peek
    draw_braid_strand([(7.6, 4.4), (11.2, 3.2)], 2.45, gold)
    # 2) Red descending (\) from top-left toward front-center-left
    draw_braid_strand([(7.2, 3.5), (10.2, 5.6), (12.6, 8.4)], r_tube, red)
    # 3) Blue front-left bolster (y=7..13) climbing (/) OVER Red
    draw_braid_strand([(7.6, 11.0), (7.8, 8.2), (10.8, 5.6), (13.8, 3.3)], r_tube, blue)
    # 4) Gold descending (\) from top-center OVER Blue's upper tip toward front-center-right
    draw_braid_strand([(11.6, 3.2), (15.0, 5.6), (17.6, 8.4)], r_tube, gold)
    # 5) Red front-center-left bolster (welding to Red_desc) climbing (/) OVER Gold
    draw_braid_strand([(12.7, 11.1), (13.0, 8.2), (16.0, 5.6), (19.0, 3.3)], r_tube, red)
    # 6) Red back-right peek emerging into right collar
    draw_braid_strand([(21.5, 3.4), (24.2, 5.2)], 2.45, red)
    # 7) Blue descending (\) OVER Red's upper tip & forming front-right Blue bolster
    draw_braid_strand([(17.2, 3.2), (20.4, 5.6), (22.8, 8.2), (22.9, 10.9)], r_tube, blue)
    # 8) Gold front-center-right bolster (welding to Gold_desc) climbing (/) OVER Blue
    draw_braid_strand([(17.8, 11.1), (18.2, 8.2), (21.2, 5.8), (24.0, 4.0)], r_tube, gold)

    # 4. Gathered cord binding collars pinching both ends of the braided hassock (x=5..6 and x=25..26)
    for bx_start, is_right in [(5, False), (25, True)]:
        for y in range(5, 13):
            for dx in range(2):
                x = bx_start + dx
                if y in (5, 12):
                    put(img, x, y, gold[0])
                else:
                    if y <= 7:
                        col = gold[5] if (not is_right and dx == 0) else gold[4]
                    elif y <= 9:
                        col = gold[3] if not is_right else gold[2]
                    else:
                        col = gold[2] if not is_right else gold[1]
                    put(img, x, y, col)
        # Vertical dark crease separating collar from tassel & braid
        for y in range(6, 12):
            if not is_right:
                put(img, 4, y, cream[0] if get_px(img, 4, y)[3] == 255 else (0, 0, 0, 0))
                put(img, 7, y, blue[0] if y >= 7 else red[0])
            else:
                put(img, 27, y, cream[0] if get_px(img, 27, y)[3] == 255 else (0, 0, 0, 0))
                put(img, 24, y, blue[0] if y >= 8 else gold[0])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-eclipse-tailors-dummy", (32, 48), draw_eclipse_tailors_dummy()),
        ("fa-wishbone-rocking-bell", (32, 32), draw_wishbone_rocking_bell()),
        ("fa-rainbow-braid-hassock", (32, 16), draw_rainbow_braid_hassock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()