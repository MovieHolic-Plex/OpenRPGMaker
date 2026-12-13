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
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def draw_line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    sx = 1 if x0 < x1 else -1
    dy = -abs(y1 - y0)
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def draw_contact_shadow(img, cx, cy, rx, ry):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.72:
                set_px(img, x, y, PAL["asphalt"][0])
            elif d <= 1.0:
                set_px(img, x, y, PAL["asphalt"][1])


def draw_leaf_blade(img, bx, by, tx, ty, half_w, shade_bias=0):
    w, h = img.size
    vx = tx - bx
    vy = ty - by
    length = math.hypot(vx, vy)
    if length < 0.5:
        return
    ux, uy = vx / length, vy / length
    px_n, py_n = -uy, ux

    inside = set()
    x_min = max(0, int(min(bx, tx) - half_w - 2))
    x_max = min(w - 1, int(max(bx, tx) + half_w + 2))
    y_min = max(0, int(min(by, ty) - half_w - 2))
    y_max = min(h - 1, int(max(by, ty) + half_w + 2))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            rx = x - bx
            ry = y - by
            u = rx * ux + ry * uy
            v = rx * px_n + ry * py_n
            t = u / length
            if 0.0 <= t <= 1.0:
                mw = half_w * math.sin(math.pi * (t ** 0.75))
                if abs(v) <= mw:
                    inside.add((x, y, t, v))

    pts = {(x, y) for (x, y, _, _) in inside}
    fol = PAL["foliage"]
    for x, y, t, v in inside:
        is_edge = any(
            (x + dx, y + dy) not in pts for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            set_px(img, x, y, fol[0])
        else:
            lit = (-0.7 * (x - bx) - 0.7 * (y - by)) / max(1.0, length)
            idx = 3 + shade_bias + (1 if v < 0 else 0) + (1 if lit > 0.1 else 0)
            idx = max(1, min(6, idx))
            set_px(img, x, y, fol[idx])


def draw_daisy(img, cx, cy, r_outer, r_inner, squash, angle_offset):
    w, h = img.size
    wh = PAL["white"]
    yl = PAL["yellow"]
    og = PAL["orange"]

    petal_pixels = {}
    for y in range(h):
        for x in range(w):
            dx = x - cx
            dy = (y - cy) / squash
            dist = math.hypot(dx, dy)
            if dist <= r_outer + 1.0:
                ang = math.atan2(dy, dx)
                wave = 0.5 + 0.5 * math.cos(8.0 * (ang - angle_offset))
                rmax = r_inner + (r_outer - r_inner) * (wave ** 0.52)
                if dist <= rmax:
                    petal_pixels[(x, y)] = (dx, dy, dist, wave, ang)

    for (x, y), (dx, dy, dist, wave, ang) in petal_pixels.items():
        is_outline = any(
            (x + ox, y + oy) not in petal_pixels
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            if dx + dy > 0.5:
                set_px(img, x, y, wh[0])
            else:
                set_px(img, x, y, wh[1])
        else:
            if wave < 0.18 and dist > 2.0:
                set_px(img, x, y, wh[2])
            else:
                light = -(dx * 0.7 + dy * 0.7) / max(1.0, r_outer)
                if dist < 2.7:
                    col = wh[3] if light < 0 else wh[4]
                elif light > 0.28:
                    col = wh[6]
                elif light > -0.12:
                    col = wh[5]
                elif light > -0.45:
                    col = wh[4]
                else:
                    col = wh[3]
                set_px(img, x, y, col)

    # Ochre button center
    rc = 2.15
    for y in range(int(cy - 4), int(cy + 5)):
        for x in range(int(cx - 4), int(cx + 5)):
            dx = x - cx
            dy = (y - cy) / max(0.82, squash)
            dist = math.hypot(dx, dy)
            if dist <= rc:
                if dist > rc - 0.75 and (dx + dy > 0.2):
                    set_px(img, x, y, yl[0] if dx + dy > 1.6 else yl[1])
                elif dx + dy < -1.0:
                    set_px(img, x, y, yl[4])
                elif (x + y) % 2 == 0:
                    set_px(img, x, y, yl[3] if dx + dy < 0.4 else yl[2])
                else:
                    set_px(img, x, y, og[3] if dx + dy < 0.5 else yl[2])


def build_daisy_drum_planter():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    rng = random.Random(101)

    red = PAL["red"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    fol = PAL["foliage"]

    # Soft ground contact shadow
    draw_contact_shadow(img, 15.5, 28.5, 11.2, 2.6)

    # Marching drum geometry
    cx = 15.5
    rx = 10.5
    cy_top = 14.8
    ry_top = 3.5
    cy_bot = 26.8
    ry_bot = 3.0

    # Drum red cylindrical shell + bottom wooden hoop
    for x in range(5, 27):
        nx = (x - cx) / rx
        arc_top = math.sqrt(max(0.0, 1.0 - nx * nx)) * ry_top
        arc_bot = math.sqrt(max(0.0, 1.0 - nx * nx)) * ry_bot
        y_start = int(round(cy_top))
        y_end = int(round(cy_bot + arc_bot))

        for y in range(y_start, y_end + 1):
            if x == 5 or x == 26 or y == y_end:
                if y >= y_end - 2:
                    set_px(img, x, y, wood[0])
                else:
                    set_px(img, x, y, red[0])
            elif y >= y_end - 2:
                # Bottom hoop (2px band)
                if y == y_end - 2 and -0.6 < nx < 0.3:
                    set_px(img, x, y, wood[1])
                elif nx < -0.45:
                    set_px(img, x, y, cedar[4])
                elif nx < 0.0:
                    set_px(img, x, y, cedar[5])
                elif nx < 0.45:
                    set_px(img, x, y, cedar[3])
                else:
                    set_px(img, x, y, wood[3])
            else:
                # Red shell cylinder shading (top-left light)
                if nx < -0.62:
                    col = red[2]
                elif nx < -0.22:
                    col = red[4] if y < y_start + 7 else red[3]
                elif nx < 0.15:
                    col = red[3]
                elif nx < 0.55:
                    col = red[2]
                else:
                    col = red[1]
                if -0.50 < nx < -0.30 and y < y_start + 5:
                    col = red[5]
                set_px(img, x, y, col)

    # Cream tension cords making broad V shapes down the front
    v_segments = [
        (6, 17, 11, 27),
        (11, 27, 15, 18),
        (16, 18, 20, 27),
        (20, 27, 25, 17),
    ]
    # Subtle relief shadow under cords
    for x0, y0, x1, y1 in v_segments:
        draw_line(img, x0 + 1, y0, x1 + 1, y1, red[1])

    for idx, (x0, y0, x1, y1) in enumerate(v_segments):
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        cx_p, cy_p = x0, y0
        while True:
            if 6 <= cx_p <= 25:
                if cx_p <= 11:
                    cc = cream[6]
                elif cx_p <= 16:
                    cc = cream[5]
                elif cx_p <= 21:
                    cc = cream[4]
                else:
                    cc = cream[3]
                set_px(img, cx_p, cy_p, cc)
            if cx_p == x1 and cy_p == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                cx_p += sx
            if e2 <= dx:
                err += dx
                cy_p += sy

    # Tension leather ears at V vertices on top and bottom hoops
    for lx, ly, shade in ((11, 27, 5), (20, 27, 3), (6, 17, 5), (15, 18, 5), (16, 18, 4), (25, 17, 2)):
        set_px(img, lx, ly, cream[shade])
        set_px(img, lx, ly - 1, cream[max(1, shade - 1)])

    # Top drum hoop & open top filled with dark soil
    for y in range(10, 20):
        for x in range(5, 27):
            d_outer = math.hypot((x - cx) / 10.6, (y - cy_top) / 3.7)
            d_inner = math.hypot((x - cx) / 8.8, (y - cy_top) / 2.5)
            if d_inner <= 1.0:
                # Open top potting soil
                if y < cy_top - 1.0:
                    set_px(img, x, y, soil[0])
                else:
                    s_idx = 1 + ((x * 7 + y * 3 + rng.randint(0, 1)) % 2)
                    if x < 14 and y > cy_top:
                        s_idx = min(3, s_idx + 1)
                    set_px(img, x, y, soil[s_idx])
            elif d_outer <= 1.0:
                # Wooden top hoop
                nx = (x - cx) / 10.6
                is_rim_edge = (
                    math.hypot((x - cx) / 10.6, (y + 1 - cy_top) / 3.7) > 1.0 and y > cy_top
                ) or x in (5, 26)
                if is_rim_edge:
                    set_px(img, x, y, wood[0])
                elif y < cy_top and math.hypot((x - cx) / 10.6, (y - 1 - cy_top) / 3.7) > 1.0:
                    set_px(img, x, y, wood[0])
                else:
                    if nx < -0.25:
                        set_px(img, x, y, cedar[5])
                    elif nx < 0.25:
                        set_px(img, x, y, cedar[4])
                    else:
                        set_px(img, x, y, cedar[2] if nx < 0.65 else wood[3])

    # Sprouting green foliage & stems from the open top
    leaf_specs = [
        (10, 14, 4, 12, 2.0, 0),
        (21, 14, 27, 12, 2.0, -1),
        (9, 15, 6, 17, 1.8, 0),
        (22, 15, 25, 17, 1.8, -1),
        (15, 13, 15, 4, 2.2, 0),
        (13, 15, 10, 17, 1.8, 1),
        (18, 15, 21, 17, 1.8, 0),
    ]
    for bx, by, tx, ty, hw, sb in leaf_specs:
        draw_leaf_blade(img, bx, by, tx, ty, hw, sb)

    # Stems anchoring the three daisies into the open drum top
    draw_line(img, 10, 14, 9, 8, fol[2])
    draw_line(img, 21, 14, 22, 8, fol[1])
    draw_line(img, 15, 15, 15, 11, fol[3])

    # Three large white daisies with ochre centers
    draw_daisy(img, 9.0, 6.4, 5.2, 2.5, 0.88, 0.20)
    draw_daisy(img, 22.0, 6.8, 5.1, 2.5, 0.88, 0.55)
    draw_daisy(img, 15.5, 10.6, 5.4, 2.6, 0.88, 0.05)

    return img


def build_lilypad_wheelbarrow():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    fol = PAL["foliage"]
    grn = PAL["green"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    yl = PAL["yellow"]
    og = PAL["orange"]

    # Ground contact shadows under front wheel and tray/rear legs
    draw_contact_shadow(img, 9.0, 24.5, 5.8, 2.0)
    draw_contact_shadow(img, 25.5, 27.5, 13.0, 2.5)

    # Far (north) rear wooden support leg
    for dx_off, col in ((-1, wood[0]), (0, wood[2]), (1, wood[0])):
        draw_line(img, 27 + dx_off, 15, 31 + dx_off, 25, col)
        draw_line(img, 31 + dx_off, 25, 34 + dx_off, 12, col)

    # Far (north) wooden handle resting behind tray
    for x in range(26, 45):
        y0 = 9 if x < 37 else 10
        set_px(img, x, y0 - 1, wood[0])
        set_px(img, x, y0, cedar[6] if x >= 39 else cedar[5])
        set_px(img, x, y0 + 1, cedar[4] if x >= 39 else wood[4])
        set_px(img, x, y0 + 2, wood[0])
    set_px(img, 45, 10, wood[0])
    set_px(img, 45, 11, wood[0])

    # Rear wooden cross-brace between twin handles
    for y in range(11, 19):
        set_px(img, 35, y, wood[0])
        set_px(img, 36, y, wood[3])
        set_px(img, 37, y, wood[0])

    # Round green lily-pad barrow tray helper
    tcx, tcy = 23.5, 13.0
    trx, try_ = 13.8, 7.6

    def notch_bounds(x):
        y_n = 13.0 - 0.48 * (20.5 - x)
        y_s = 13.5 + 0.52 * (20.5 - x)
        return y_n, y_s

    def in_tray_top(x, y):
        nx = (x - tcx) / trx
        ny = (y - tcy) / try_
        if math.hypot(nx, ny) > 1.0:
            return False
        if x < 20.5:
            yn, ys = notch_bounds(x)
            if yn < y < ys:
                return False
        return True

    top_pts = {(x, y) for y in range(32) for x in range(48) if in_tray_top(x, y)}

    # Radiating lily-pad veins from notch apex (20.5, 13.2)
    vein_angles = [-1.15, -0.55, 0.0, 0.55, 1.15]

    def is_vein(x, y):
        dx = x - 20.5
        dy = (y - 13.2) * 1.55
        r = math.hypot(dx, dy)
        if r < 2.0 or r > 13.2:
            return False
        ang = math.atan2(dy, dx)
        return any(abs(ang - va) < (0.11 - 0.004 * r) for va in vein_angles)

    # Pass A: Draw north lobe, main round tray interior, and main south wall (deferring front-south curled overlap)
    deferred_south_lobe = lambda x, y: (x <= 17 and y >= 15)

    # Exterior 3D basin side wall below the top plane
    for x in range(10, 38):
        col_ys = [y for (px_x, y) in top_pts if px_x == x]
        if not col_ys:
            continue
        # North lobe inner wall facing into the notch
        if x < 20:
            north_ys = [y for y in col_ys if y <= 13]
            if north_ys:
                yn_max = max(north_ys)
                set_px(img, x, yn_max + 1, fol[1])
                set_px(img, x, yn_max + 2, fol[0])

        # South exterior curved wall of barrow tray
        south_ys = [y for y in col_ys if y >= 13] if x < 20 else col_ys
        if south_ys:
            ys_max = max(south_ys)
            wall_h = int(round(5.2 * math.sqrt(max(0.0, 1.0 - ((x - tcx) / 14.3) ** 2))))
            for wy in range(ys_max + 1, ys_max + wall_h + 1):
                if deferred_south_lobe(x, wy):
                    continue
                if wy == ys_max + wall_h or x in (10, 37):
                    set_px(img, x, wy, fol[0])
                else:
                    nx = (x - tcx) / trx
                    dy_w = wy - ys_max
                    if nx < -0.15 and dy_w <= 2:
                        set_px(img, x, wy, grn[3])
                    elif nx < 0.25 and dy_w <= 3:
                        set_px(img, x, wy, grn[2])
                    elif nx < 0.55:
                        set_px(img, x, wy, fol[2])
                    else:
                        set_px(img, x, wy, fol[1])

    def render_tray_top_pixel(x, y):
        is_rim = any(
            (x + ox, y + oy) not in top_pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_inner_rim = any(
            (x + ox, y + oy) not in top_pts
            for ox, oy in ((-2, 0), (2, 0), (0, -2), (0, 2), (-1, -1), (1, 1))
        )
        nx = (x - tcx) / trx
        ny = (y - tcy) / try_
        if is_rim:
            # Outer boundary outline on top/back/sides, bright rim lip on front-south edge
            if (x, y + 1) not in top_pts and y >= 13 and x > 11:
                set_px(img, x, y, grn[4] if nx < 0.35 else grn[3])
            else:
                set_px(img, x, y, fol[0])
        elif is_inner_rim:
            set_px(img, x, y, fol[6] if (nx + ny) < 0.1 else grn[4])
        else:
            # Concave tray basin shading + lily-pad veins
            if ny < -0.48:
                set_px(img, x, y, grn[1] if nx > -0.2 else grn[2])
            elif is_vein(x, y):
                set_px(img, x, y, fol[5] if nx < 0.4 else grn[3])
            else:
                if nx + ny < -0.25:
                    set_px(img, x, y, grn[2])
                elif nx + ny < 0.35:
                    set_px(img, x, y, grn[3])
                else:
                    set_px(img, x, y, fol[4] if nx < 0.5 else fol[3])

    for x, y in top_pts:
        if not deferred_south_lobe(x, y):
            render_tray_top_pixel(x, y)

    # Sculpt upturned curled edge on North lily-pad lobe (x=10..19)
    for x in range(10, 19):
        yn = int(round(13.0 - 0.48 * (20.5 - x)))
        set_px(img, x, yn - 2, fol[0])
        set_px(img, x, yn - 1, grn[5] if x <= 15 else fol[6])
        set_px(img, x, yn, fol[5] if x <= 14 else grn[4])
    # Plump north curl scroll tip
    set_px(img, 10, 6, fol[0])
    set_px(img, 11, 6, fol[0])
    set_px(img, 9, 7, fol[0])
    set_px(img, 10, 7, grn[5])
    set_px(img, 11, 7, grn[5])
    set_px(img, 12, 8, fol[1])
    set_px(img, 9, 8, fol[0])
    set_px(img, 10, 8, fol[6])
    set_px(img, 10, 9, fol[0])

    # Pass B: Wooden inner axle fork + One Ochre Wheel exposed inside the front notch
    draw_line(img, 17, 14, 9, 16, wood[0])
    draw_line(img, 17, 15, 9, 17, wood[3])

    wcx, wcy = 8.6, 17.2
    wrx, wry = 5.3, 5.1

    # 3D top-back tire tread thickness (3/4 top-down wheel depth)
    for y in range(10, 23):
        for x in range(3, 16):
            d_back = math.hypot((x - (wcx + 0.9)) / wrx, (y - (wcy - 1.3)) / wry)
            if d_back <= 1.0:
                if d_back > 0.80:
                    set_px(img, x, y, yl[0])
                else:
                    if x + y < 23:
                        set_px(img, x, y, yl[5] if y <= 12 else yl[4])
                    elif x + y < 27:
                        set_px(img, x, y, yl[3])
                    else:
                        set_px(img, x, y, yl[1])

    # Front/south circular ochre wheel face, spokes, and hub
    for y in range(11, 24):
        for x in range(3, 15):
            dx = x - wcx
            dy = y - wcy
            r = math.hypot(dx / wrx, dy / wry)
            if r <= 1.0:
                if r > 0.82:
                    set_px(img, x, y, yl[0])
                elif r >= 0.56:
                    # Ochre wheel rim
                    if dx + dy < -1.8:
                        set_px(img, x, y, yl[4])
                    elif dx + dy < 0.8:
                        set_px(img, x, y, yl[3] if (x + y) % 2 == 0 else og[3])
                    else:
                        set_px(img, x, y, yl[2] if dx + dy < 3.0 else yl[1])
                elif r > 0.30:
                    # Recessed wheel dish + 4 spokes
                    if abs(dx) <= 0.72 or abs(dy) <= 0.72:
                        set_px(img, x, y, yl[3] if dx + dy < 0 else yl[2])
                    else:
                        set_px(img, x, y, yl[0])
                else:
                    # Central ochre hub
                    if abs(dx) < 0.55 and abs(dy) < 0.55:
                        set_px(img, x, y, wood[0])
                    elif dx + dy <= 0:
                        set_px(img, x, y, yl[5])
                    else:
                        set_px(img, x, y, yl[3])

    # Pass C: Deferred South lily-pad lobe + South curled edge wrapping in front of rear wheel edge
    for x, y in top_pts:
        if deferred_south_lobe(x, y):
            render_tray_top_pixel(x, y)

    for x in range(11, 18):
        col_ys = [y for (px_x, y) in top_pts if px_x == x and y >= 15]
        if col_ys:
            ys_max = max(col_ys)
            wall_h = int(round(5.2 * math.sqrt(max(0.0, 1.0 - ((x - tcx) / 14.3) ** 2))))
            for wy in range(ys_max + 1, ys_max + wall_h + 1):
                if wy == ys_max + wall_h or x == 11:
                    set_px(img, x, wy, fol[0])
                else:
                    set_px(img, x, wy, grn[3] if wy <= ys_max + 2 else fol[2])

    # Sculpt upturned curled edge on South lily-pad lobe (x=11..19)
    for x in range(11, 20):
        ys = int(round(13.5 + 0.52 * (20.5 - x)))
        set_px(img, x, ys - 1, fol[0])
        set_px(img, x, ys, grn[5] if x <= 16 else fol[6])
        set_px(img, x, ys + 1, fol[6] if x <= 14 else grn[4])
        if x <= 16:
            set_px(img, x, ys + 2, fol[1])
    # Plump south curl scroll tip
    set_px(img, 10, 19, fol[0])
    set_px(img, 10, 20, fol[0])
    set_px(img, 11, 18, fol[0])
    set_px(img, 11, 19, grn[5])
    set_px(img, 11, 20, fol[6])
    set_px(img, 12, 19, grn[5])
    set_px(img, 12, 20, fol[1])
    set_px(img, 11, 21, fol[0])

    # Pass D: Near (south) wooden undercarriage leg & second wooden handle behind
    for dx_off, col in ((-1, wood[0]), (0, cedar[4]), (1, wood[3]), (2, wood[0])):
        draw_line(img, 23 + dx_off, 24, 28 + dx_off, 28, col)
        draw_line(img, 28 + dx_off, 28, 33 + dx_off, 20, col)
    for lx in range(27, 31):
        set_px(img, lx, 29, wood[0])

    # Under-tray wooden frame beam rising into the near rear handle
    for x in range(16, 35):
        yb = int(round(24.0 - max(0, x - 24) * 0.45))
        set_px(img, x, yb - 1, wood[0])
        set_px(img, x, yb, cedar[4] if x > 26 else wood[4])
        set_px(img, x, yb + 1, wood[2])
        set_px(img, x, yb + 2, wood[0])

    # Near (south) wooden handle resting behind tray
    for x in range(34, 46):
        y0 = 18 if x < 39 else 19
        set_px(img, x, y0 - 1, wood[0])
        set_px(img, x, y0, cedar[6] if x >= 40 else cedar[5])
        set_px(img, x, y0 + 1, cedar[4] if x >= 40 else wood[4])
        set_px(img, x, y0 + 2, wood[0])
    set_px(img, 46, 19, wood[0])
    set_px(img, 46, 20, wood[0])

    return img


def draw_rosette_leaf_to_buf(buf, mask, bx, by, tx, ty, half_w, center_x, center_y):
    vx = tx - bx
    vy = ty - by
    length = math.hypot(vx, vy)
    if length < 0.5:
        return
    ux, uy = vx / length, vy / length
    px_n, py_n = -uy, ux

    fol = PAL["foliage"]
    grn = PAL["green"]

    inside = []
    x_min = max(0, int(min(bx, tx) - half_w - 2))
    x_max = min(31, int(max(bx, tx) + half_w + 2))
    y_min = max(0, int(min(by, ty) - half_w - 2))
    y_max = min(31, int(max(by, ty) + half_w + 2))

    for y in range(y_min, y_max + 1):
        for x in range(x_min, x_max + 1):
            rx = x - bx
            ry = y - by
            u = rx * ux + ry * uy
            v = rx * px_n + ry * py_n
            t = u / length
            if 0.0 <= t <= 1.0:
                if t < 0.64:
                    mw = half_w * (0.42 + 0.58 * math.sin((t / 0.64) * (math.pi / 2.0)))
                else:
                    mw = half_w * max(0.0, 1.0 - ((t - 0.64) / 0.36) ** 1.25)
                if abs(v) <= mw:
                    inside.append((x, y, t, v))

    pts = {(x, y) for (x, y, _, _) in inside}
    for x, y, t, v in inside:
        mask.add((x, y))
        is_edge = any(
            (x + ox, y + oy) not in pts for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        g_light = -0.7 * (x - center_x) - 0.7 * (y - center_y)
        l_light = -(v * (px_n * 0.7 + py_n * 0.7))

        if is_edge and t > 0.38:
            buf[(x, y)] = grn[1] if g_light > 0 else fol[1]
        elif t < 0.32:
            buf[(x, y)] = fol[1] if g_light < -1.5 else grn[1]
        else:
            score = g_light * 0.16 + l_light * 0.45 + (t - 0.5) * 0.6
            if score > 0.75:
                col = grn[5]
            elif score > 0.28:
                col = fol[5] if (x + y) % 2 == 0 else grn[4]
            elif score > -0.22:
                col = grn[3]
            elif score > -0.65:
                col = fol[3]
            else:
                col = grn[2]
            buf[(x, y)] = col


def stamp_rosette(img, cx, cy, rings, bud_r=1.5):
    fol = PAL["foliage"]
    grn = PAL["green"]
    buf = {}
    mask = set()

    for count, r_base, rx, ry, half_w, ang_off in rings:
        order = sorted(
            range(count),
            key=lambda i: (i % 2, math.sin(ang_off + 2.0 * math.pi * i / count)),
        )
        for i in order:
            ang = ang_off + 2.0 * math.pi * i / count
            ca, sa = math.cos(ang), math.sin(ang)
            bx = cx + ca * r_base
            by = cy + sa * r_base * 0.8
            tx = cx + ca * rx
            ty = cy + sa * ry
            draw_rosette_leaf_to_buf(buf, mask, bx, by, tx, ty, half_w, cx, cy)

    # Tight central rosette whorl bud
    for y in range(max(0, int(cy - 3)), min(32, int(cy + 4))):
        for x in range(max(0, int(cx - 3)), min(32, int(cx + 4))):
            dx = x - cx
            dy = y - cy
            d = math.hypot(dx, dy)
            if d <= bud_r:
                mask.add((x, y))
                if d < 0.65:
                    buf[(x, y)] = fol[2]
                elif dx + dy < -0.3:
                    buf[(x, y)] = grn[5]
                elif dx + dy < 0.7:
                    buf[(x, y)] = grn[4]
                else:
                    buf[(x, y)] = grn[2]

    # Write rosette pixels with dark green material outline on outer silhouette
    for x, y in mask:
        is_silhouette = any(
            (x + ox, y + oy) not in mask for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_silhouette:
            if (x - cx) + (y - cy) > 0:
                set_px(img, x, y, fol[0])
            else:
                set_px(img, x, y, grn[0])
        else:
            set_px(img, x, y, buf[(x, y)])

    return mask


def build_hen_and_chicks_bowl():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(303)

    brick = PAL["brick"]
    soil = PAL["soil"]
    fol = PAL["foliage"]
    grn = PAL["green"]

    # Ground contact shadow
    draw_contact_shadow(img, 15.5, 28.0, 11.8, 2.8)

    # Shallow red clay bowl parameters
    bcx = 15.5
    rim_cy = 15.8
    rim_rx = 13.5
    rim_ry = 5.8

    # Bowl exterior rounded belly + foot ring (y=15..28)
    for y in range(15, 29):
        if y <= 16:
            row_rx = rim_rx
        elif y <= 26:
            t = (y - 16.0) / 10.5
            row_rx = rim_rx * math.sqrt(max(0.18, 1.0 - 0.68 * (t ** 1.65)))
        else:
            # Subtle shallow clay foot base at y=27..28
            row_rx = 7.6 if y == 27 else 6.8

        x_left = int(round(bcx - row_rx))
        x_right = int(round(bcx + row_rx))
        for x in range(x_left, x_right + 1):
            nx = (x - bcx) / max(1.0, row_rx)
            is_side_edge = x == x_left or x == x_right or y == 28
            if y == 27 and (x <= int(round(bcx - 6.8)) or x >= int(round(bcx + 6.8))):
                is_side_edge = True
            if is_side_edge:
                set_px(img, x, y, brick[0])
            elif y == 27:
                set_px(img, x, y, brick[2] if nx < 0 else brick[1])
            else:
                if nx < -0.45:
                    col = brick[5] if y < 23 else brick[4]
                elif nx < -0.08:
                    col = brick[5] if y < 20 else brick[4]
                elif nx < 0.32:
                    col = brick[3]
                elif nx < 0.68:
                    col = brick[2]
                else:
                    col = brick[1]
                if -0.68 < nx < -0.35 and 18 <= y <= 21:
                    col = brick[6]
                set_px(img, x, y, col)

    # Shallow clay bowl top rim + dark soil interior
    for y in range(9, 23):
        for x in range(2, 30):
            d_out = math.hypot((x - bcx) / rim_rx, (y - rim_cy) / rim_ry)
            d_in = math.hypot((x - bcx) / 11.4, (y - rim_cy) / 4.4)
            if d_in <= 1.0:
                s_idx = 0 if y < rim_cy - 1.0 else (1 + ((x + y + rng.randint(0, 1)) % 2))
                set_px(img, x, y, soil[s_idx])
            elif d_out <= 1.0:
                nx = (x - bcx) / rim_rx
                ny = (y - rim_cy) / rim_ry
                is_outer = any(
                    math.hypot((x + ox - bcx) / rim_rx, (y + oy - rim_cy) / rim_ry) > 1.0
                    for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
                )
                if is_outer and (y < rim_cy or x in (2, 29)):
                    set_px(img, x, y, brick[0])
                elif is_outer and y >= rim_cy:
                    # Subtle dark bevel under front rim lip
                    set_px(img, x, y, brick[2] if nx < 0.2 else brick[1])
                else:
                    if nx + ny < -0.35:
                        set_px(img, x, y, brick[6])
                    elif nx < 0.25:
                        set_px(img, x, y, brick[5])
                    elif nx < 0.65:
                        set_px(img, x, y, brick[4])
                    else:
                        set_px(img, x, y, brick[3])

    # Carve a distinct low chip in the front rim (x=8..23, dipping down to y=23..24)
    for x in range(8, 24):
        if x in (8, 9):
            # Left stepped fracture face (facing away from top-left light)
            set_px(img, x, 20, soil[1])
            set_px(img, x, 21, brick[2])
            set_px(img, x, 22, brick[3] if x == 8 else brick[2])
        elif x in (22, 23):
            # Right stepped fracture face (catching bright top-left light)
            set_px(img, x, 20, soil[2])
            set_px(img, x, 21, brick[6])
            set_px(img, x, 22, brick[6] if x == 22 else brick[5])
        else:
            # Chipped breach floor exposing soil and raw broken clay edge
            for sy in range(19, 23):
                set_px(img, x, sy, soil[1 if (x + sy) % 2 == 0 else 2])
            chip_y = 23 if x in (10, 11, 20, 21) else 24
            set_px(img, x, chip_y - 1, brick[6] if x >= 15 else brick[5])
            set_px(img, x, chip_y, brick[3] if x < 16 else brick[2])

    # Single large green succulent rosette ("hen") filling the shallow clay bowl
    hen_rings = [
        (12, 1.8, 10.6, 8.2, 2.55, 0.12),
        (9, 1.4, 7.6, 5.9, 2.25, 0.48),
        (7, 1.0, 4.7, 3.7, 1.80, 0.85),
    ]
    stamp_rosette(img, 15.5, 11.8, hen_rings, bud_r=1.6)

    # Small runner stems & cast shadows on clay bowl below the two spilling chicks
    draw_line(img, 14, 18, 12, 21, fol[1])
    draw_line(img, 17, 18, 19, 21, fol[1])

    for y in range(23, 28):
        for x in range(9, 23):
            d1 = math.hypot((x - 12.6) / 3.9, (y - 23.6) / 2.8)
            d2 = math.hypot((x - 18.8) / 3.6, (y - 24.0) / 2.7)
            if d1 <= 1.0 or d2 <= 1.0:
                cur = img.getpixel((x, y))
                if cur[3] == 255 and cur != brick[0]:
                    set_px(img, x, y, brick[1] if x < 16 else brick[0])

    # Two smaller rosettes ("chicks") spilling over the low chip in the front rim
    chick1_rings = [
        (7, 0.7, 4.1, 3.6, 1.55, 0.25),
        (5, 0.4, 2.4, 2.1, 1.25, 0.85),
    ]
    stamp_rosette(img, 12.4, 21.8, chick1_rings, bud_r=1.1)

    chick2_rings = [
        (7, 0.7, 3.8, 3.4, 1.45, 0.55),
        (5, 0.4, 2.2, 1.9, 1.18, 1.15),
    ]
    stamp_rosette(img, 18.8, 22.3, chick2_rings, bud_r=1.05)

    # Touch up crisp centers on the two small chicks for 1x clarity
    set_px(img, 12, 21, grn[5])
    set_px(img, 13, 22, fol[2])
    set_px(img, 18, 22, grn[5])
    set_px(img, 19, 22, grn[4])
    set_px(img, 19, 23, fol[2])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: out-of-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-garden-daisy-drum-planter", (32, 32), build_daisy_drum_planter()),
        ("fa-garden-lilypad-wheelbarrow", (48, 32), build_lilypad_wheelbarrow()),
        ("fa-garden-hen-and-chicks-bowl", (32, 32), build_hen_and_chicks_bowl()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()