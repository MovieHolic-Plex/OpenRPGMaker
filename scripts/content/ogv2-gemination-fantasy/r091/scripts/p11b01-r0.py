import math
import os
import random
import sys
from PIL import Image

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


PAL = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def verify_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_court_fan_case():
    """
    32x16 px, 3/4 top-down closed fan-shaped case covered in blue silk
    with scalloped gold trim on the wide curved left edge, narrowing to
    a point on the right with a small gold clasp.
    """
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    blue = PAL["blue"]
    gold = PAL["yellow"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]

    # Geometry of the 3/4 foreshortened closed fan-sector lid:
    # Wide curved edge on left (x=2..7, y=1..9), narrowing to point on right (x=28, y=4..6).
    piv_x, piv_y = 28.0, 5.2
    fy = 0.30

    def y_upper_bound(x):
        return 4.2 - (3.15 / 22.0) * (28.0 - x)

    def y_lower_bound(x):
        return 6.2 + (3.25 / 21.0) * (28.0 - x)

    ang_min = -32.0
    ang_max = 36.0

    top_mask = [[False] * w for _ in range(h)]
    polar_info = {}

    for y in range(h):
        for x in range(2, 29):
            yu = y_upper_bound(x)
            yl = y_lower_bound(x)
            if yu - 0.15 <= y <= yl + 0.15:
                dx = piv_x - x
                dy = (y - piv_y) / fy
                r = math.hypot(dx, dy)
                ang = math.degrees(math.atan2(dy, dx))
                t_ang = max(0.0, min(1.0, (ang - ang_min) / (ang_max - ang_min)))
                # 5 crisp scallops along the wide curved left edge
                scallop = 0.85 * abs(math.sin(5.0 * math.pi * t_ang))
                r_lim = 25.05 + scallop
                if r <= r_lim:
                    top_mask[y][x] = True
                    polar_info[(x, y)] = (r, r_lim, ang, t_ang, yu, yl)

    # Compute column top/bottom bounds of the top lid
    col_top = {}
    col_bot = {}
    for x in range(w):
        ys = [y for y in range(h) if top_mask[y][x]]
        if ys:
            col_top[x] = min(ys)
            col_bot[x] = max(ys)

    # 1. Soft opaque contact shadow on the floor underneath the 3D front wall
    wall_h = 3  # 3px vertical front face + bottom outline
    for x, yb in col_bot.items():
        sy = yb + wall_h + 1
        if x >= 4:
            put(img, x, sy, asphalt[0] if x < 24 else asphalt[1])
            if 6 <= x <= 14 and sy + 1 < h:
                put(img, x, sy + 1, asphalt[1])
    # Shadow under right clasp tip
    put(img, 28, 10, asphalt[0])
    put(img, 29, 9, asphalt[1])
    put(img, 29, 10, asphalt[1])

    # 2. 3D Front vertical face (depth of closed silk case + shut lid seam)
    for x, yb in col_bot.items():
        is_left_curve = x <= 7
        is_corner_post = x == 7
        for dy_step in range(1, wall_h + 1):
            yy = yb + dy_step
            if dy_step == wall_h:
                # Bottom outline of the material ramp
                if is_left_curve or is_corner_post or x >= 26:
                    put(img, x, yy, gold[0])
                else:
                    put(img, x, yy, blue[0])
            elif is_corner_post:
                # Gold corner trim post where curved edge meets tapered front face
                put(img, x, yy, gold[3] if dy_step == 1 else gold[2])
            elif is_left_curve:
                # Front-left curved wall facing toward top-left light
                if dy_step == 1:
                    put(img, x, yy, gold[2] if x >= 5 else gold[3])
                else:
                    put(img, x, yy, blue[2] if x <= 4 else blue[1])
            else:
                # Long tapered front-right face showing closed seam and silk box side
                if dy_step == 1:
                    # Shut seam directly beneath gold upper lid rim
                    put(img, x, yy, blue[1])
                else:
                    put(img, x, yy, blue[2] if x < 19 else blue[1])

    # Leftmost vertical outline of the curved front wall
    min_x = min(col_bot.keys())
    for yy in range(col_bot[min_x] + 1, col_bot[min_x] + wall_h + 1):
        put(img, min_x, yy, gold[0])

    # 3. Top plane of the fan-shaped case (blue silk + scalloped gold trim)
    rib_angles = (-14.0, 2.0, 18.0)
    for (x, y), (r, r_lim, ang, t_ang, yu, yl) in polar_info.items():
        # Check if pixel is on outer boundary of top plane
        is_top_edge = (y == col_top[x])
        is_bot_edge = (y == col_bot[x])
        is_left_outer = not top_mask[y][x - 1]
        is_up_outer = (y == 0) or (not top_mask[y - 1][x])

        dist_from_curve = r_lim - r

        # Outer dark outline along back/left perimeter (gold ramp darkest shade)
        if is_left_outer or (is_up_outer and x <= 27):
            put(img, x, y, gold[0])
            continue

        # Scalloped gold trim along wide curved left edge (2px band)
        if dist_from_curve <= 2.35:
            if y <= 4:
                c = gold[5] if dist_from_curve <= 1.25 and y <= 3 else gold[4]
            elif y <= 7:
                c = gold[4] if dist_from_curve <= 1.3 else gold[3]
            else:
                c = gold[3]
            put(img, x, y, c)
            continue

        # Gold trim border along straight converging back edge and front-top ridge
        if is_bot_edge:
            put(img, x, y, gold[4] if x < 14 else (gold[3] if x < 23 else gold[2]))
            continue
        if y == col_top[x] + 1 and x < 26:
            put(img, x, y, gold[4] if x < 18 else gold[3])
            continue

        # Interior blue silk lid with top-left light volume and subtle fan-fold sheen
        light = (24.0 - x) * 0.045 + (6.5 - y) * 0.09
        # Subtle silk fan-rib embossing converging toward pivot
        rib_delta = 0.0
        for ra in rib_angles:
            d_ra = ang - ra
            if -3.2 <= d_ra < 0.0:
                rib_delta = 0.14
            elif 0.0 <= d_ra <= 3.0:
                rib_delta = -0.13

        val = light + rib_delta
        if val > 0.92:
            c = blue[5]
        elif val > 0.52:
            c = blue[4]
        elif val > 0.18:
            c = blue[3]
        elif val > -0.15:
            c = blue[2]
        else:
            c = blue[1]
        put(img, x, y, c)

    # 4. Narrow hinge tip & small gold clasp on the right point (x=26..29, y=4..9)
    clasp_pixels = {
        # Outline of clasp & hinge cap
        (26, 4): gold[0], (27, 4): gold[0], (28, 4): gold[0],
        (29, 5): gold[0], (29, 6): gold[0], (29, 7): gold[0], (29, 8): gold[0],
        (27, 9): gold[0], (28, 9): gold[0],
        # Top hinge cap & bright gold glint
        (26, 5): gold[4], (27, 5): gold[5], (28, 5): gold[4],
        (26, 6): gold[3], (27, 6): gold[4], (28, 6): gold[3],
        # Small front snap-clasp buckle over the shut seam
        (27, 7): gold[4], (28, 7): gold[3],
        (27, 8): gold[2], (28, 8): gold[2],
        (26, 8): ink[0] if False else blue[0],
    }
    for (cx, cy), col in clasp_pixels.items():
        put(img, cx, cy, col)

    return img


def draw_roll(img, cx, cy, rx, ry, under_dome=False):
    """Draw a plump golden baked bread roll with top-left light and baker's score."""
    orange = PAL["orange"]
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))

    inside = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            if nx * nx + ny * ny <= 1.0:
                inside.add((x, y))

    for (x, y) in inside:
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        d2 = nx * nx + ny * ny
        is_border = any(
            (x + dx, y + dy) not in inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            # Outline with darkest shades of bread ramp
            if nx + ny < -0.25 and not (under_dome and nx > 0.1):
                put(img, x, y, orange[1])
            else:
                put(img, x, y, orange[0])
        else:
            illum = (-0.62 * nx - 0.78 * ny) + 0.36 * (1.0 - d2)
            if under_dome and nx > -0.1:
                illum -= 0.22 * (nx + 0.2)
            if illum > 0.72:
                c = orange[5]
            elif illum > 0.32:
                c = orange[4]
            elif illum > -0.08:
                c = orange[3]
            else:
                c = orange[2]
            put(img, x, y, c)

    # Small warm baker's score / glaze cleft near top-left crown
    sx = int(round(cx - 0.5))
    sy = int(round(cy - 0.8))
    if (sx, sy) in inside and (sx + 1, sy) in inside:
        put(img, sx, sy, orange[5])
        put(img, sx + 1, sy, orange[2] if under_dome else orange[3])


def draw_ball_foot(img, cx, cy, r, bright=True):
    """Draw a small spherical silver foot under the platter."""
    steel = PAL["steel"]
    inside = set()
    for y in range(int(cy - r - 1), int(cy + r + 2)):
        for x in range(int(cx - r - 1), int(cx + r + 2)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= r * r:
                inside.add((x, y))
    for (x, y) in inside:
        is_border = any(
            (x + dx, y + dy) not in inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, steel[0])
        else:
            nx = (x - cx) / r
            ny = (y - cy) / r
            if nx + ny < -0.2:
                put(img, x, y, steel[6] if bright else steel[5])
            elif nx + ny < 0.35:
                put(img, x, y, steel[4] if bright else steel[3])
            else:
                put(img, x, y, steel[2])


def draw_banquet_roll_cover():
    """
    32x32 px, 3/4 top-down silver dome dish cover with a knob on top,
    tilted up on the left side over a silver plate on small ball feet,
    showing an asymmetric pile of four golden bread rolls underneath.
    """
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    steel = PAL["steel"]
    cool = PAL["coolwhite"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow on the table beneath platter & feet
    for y in range(24, 31):
        for x in range(3, 29):
            nx = (x - 15.5) / 12.6
            ny = (y - 27.3) / 2.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                put(img, x, y, asphalt[0] if d2 < 0.68 else asphalt[1])
    for fx in (7, 24):
        put(img, fx - 1, 30, asphalt[1])
        put(img, fx, 30, asphalt[0])
        put(img, fx + 1, 30, asphalt[1])

    # 2. Rear/side ball feet peeking under platter sides
    draw_ball_foot(img, 3.8, 25.5, 1.45, bright=True)
    draw_ball_foot(img, 27.2, 25.5, 1.45, bright=False)

    # 3. Silver serving platter (3/4 oval rim + lower thickness + recessed well)
    plat_cx, plat_cy = 15.5, 23.4
    plat_rx, plat_ry = 13.5, 4.7

    # Lower rim thickness (vertical depth of plate)
    low_inside = set()
    for y in range(19, 30):
        for x in range(2, 30):
            nx = (x - plat_cx) / 13.3
            ny = (y - (plat_cy + 1.1)) / 4.65
            if nx * nx + ny * ny <= 1.0:
                low_inside.add((x, y))
    for (x, y) in low_inside:
        is_border = any(
            (x + dx, y + dy) not in low_inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, steel[0])
        else:
            put(img, x, y, steel[3] if x < 12 else (steel[2] if x < 21 else steel[1]))

    # Top plate surface
    top_inside = set()
    for y in range(18, 29):
        for x in range(2, 30):
            nx = (x - plat_cx) / plat_rx
            ny = (y - plat_cy) / plat_ry
            if nx * nx + ny * ny <= 1.0:
                top_inside.add((x, y))

    for (x, y) in top_inside:
        is_border = any(
            (x + dx, y + dy) not in top_inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, steel[0])
            continue

        # Check inner recessed well vs outer raised silver rim
        wnx = (x - plat_cx) / 10.2
        wny = (y - (plat_cy - 0.1)) / 3.25
        wd2 = wnx * wnx + wny * wny

        if wd2 <= 1.0:
            # Recessed inner plate well
            wnx_up = (x - plat_cx) / 10.2
            wny_up = ((y - 1) - (plat_cy - 0.1)) / 3.25
            if wnx_up * wnx_up + wny_up * wny_up > 1.0:
                # 1px inner rim step shadow
                put(img, x, y, steel[2])
            else:
                # Plate floor with shadow cast under bread rolls & dome
                if 7 <= x <= 21 and 20 <= y <= 25:
                    put(img, x, y, steel[1] if x > 11 else steel[2])
                elif x > 21:
                    put(img, x, y, steel[2])
                else:
                    put(img, x, y, steel[4] if x < 11 else steel[3])
        else:
            # Gleaming outer silver rim
            nx = (x - plat_cx) / plat_rx
            ny = (y - plat_cy) / plat_ry
            ang_val = -0.65 * nx - 0.75 * ny
            if ang_val > 0.68:
                put(img, x, y, cool[5])
            elif ang_val > 0.30:
                put(img, x, y, steel[6])
            elif ang_val > -0.15:
                put(img, x, y, steel[5])
            elif ang_val > -0.55:
                put(img, x, y, steel[4])
            else:
                put(img, x, y, steel[3])

    # Front silver ball feet supporting the platter
    draw_ball_foot(img, 7.0, 28.0, 1.75, bright=True)
    draw_ball_foot(img, 24.0, 28.0, 1.75, bright=False)

    # 4. Tilted Silver Dome Cover Geometry
    # Tilted up high on the left (6.0, 12.0), resting on right of plate (27.5, 22.8)
    lx, ly = 6.0, 12.0
    rx_pt, ry_pt = 27.5, 22.8
    mx, my = 0.5 * (lx + rx_pt), 0.5 * (ly + ry_pt)
    vx, vy = rx_pt - lx, ry_pt - ly
    mouth_len = math.hypot(vx, vy)
    a_mouth = 0.5 * mouth_len
    tx, ty = vx / mouth_len, vy / mouth_len
    # Upward normal pointing toward dome apex / knob
    nx_vec, ny_vec = ty, -tx

    b_mouth = 2.65
    h_dome = 11.1

    # 4a. Concave dark interior & back rim of the lifted dome (behind rolls)
    mouth_inside = set()
    for y in range(9, 26):
        for x in range(4, 30):
            u_px = (x - mx) * tx + (y - my) * ty
            v_px = (x - mx) * nx_vec + (y - my) * ny_vec
            if abs(u_px) <= a_mouth:
                u_norm = u_px / a_mouth
                half_b = b_mouth * math.sqrt(max(0.0, 1.0 - u_norm * u_norm))
                if -half_b <= v_px <= half_b + 0.5:
                    mouth_inside.add((x, y))

    for (x, y) in mouth_inside:
        u_px = (x - mx) * tx + (y - my) * ty
        v_px = (x - mx) * nx_vec + (y - my) * ny_vec
        u_norm = u_px / a_mouth
        half_b = b_mouth * math.sqrt(max(0.0, 1.0 - u_norm * u_norm))
        if v_px <= -half_b + 0.95:
            put(img, x, y, steel[0])
        else:
            # Hollow dark metallic ceiling inside the lifted cloche
            put(img, x, y, steel[2] if u_norm > 0.35 else steel[1])

    # 5. Asymmetric pile of FOUR golden bread rolls on the plate underneath the dome
    # Drawn back-to-front so overlapping buns stack naturally
    draw_roll(img, 8.2, 21.3, 3.6, 2.45, under_dome=False)   # Roll 1: back-left
    draw_roll(img, 18.1, 21.5, 3.6, 2.45, under_dome=True)   # Roll 2: back-right under dome
    draw_roll(img, 13.5, 18.4, 3.65, 2.45, under_dome=True)  # Roll 3: perched on top of pile
    draw_roll(img, 12.1, 24.0, 3.8, 2.5, under_dome=False)   # Roll 4: front-center on plate

    # 6. Silver Dome Exterior, Rolled Front Rim, and Top Knob
    dome_inside = set()
    dome_coords = {}
    for y in range(1, 25):
        for x in range(4, 31):
            u_px = (x - mx) * tx + (y - my) * ty
            v_px = (x - mx) * nx_vec + (y - my) * ny_vec
            u = u_px / a_mouth
            v = v_px / h_dome
            if abs(u) <= 1.0 and (u * u + v * v) <= 1.0:
                v_front = b_mouth * math.sqrt(max(0.0, 1.0 - u * u)) - 0.65
                if v_px >= v_front:
                    dome_inside.add((x, y))
                    dome_coords[(x, y)] = (u, v, u_px, v_px, v_front)

    for (x, y) in dome_inside:
        u, v, u_px, v_px, v_front = dome_coords[(x, y)]
        is_border = any(
            (x + dx, y + dy) not in dome_inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, steel[0])
            continue

        # Gleaming rolled silver lip along the lifted front rim
        if v_px <= v_front + 1.9:
            if u < -0.05:
                put(img, x, y, cool[5])
            elif u < 0.45:
                put(img, x, y, steel[6])
            else:
                put(img, x, y, steel[4])
            continue

        # Smooth spherical metallic shading on dome exterior (light from top-left)
        w_z = math.sqrt(max(0.0, 1.0 - u * u - v * v))
        illum = -0.82 * u + 0.34 * v + 0.46 * w_z

        # Subtle metallic bounce reflection right inside the lower-right dark edge
        near_right_edge = (u > 0.72 and (u * u + v * v) > 0.76)

        if illum > 0.86:
            c = cool[5]
        elif illum > 0.66:
            c = steel[6]
        elif illum > 0.42:
            c = steel[5]
        elif illum > 0.16:
            c = steel[4]
        elif illum > -0.10 or near_right_edge:
            c = steel[3]
        else:
            c = steel[2]
        put(img, x, y, c)

    # 7. Round silver knob on top of the tilted dome apex
    knob_cx = mx + (h_dome + 2.55) * nx_vec
    knob_cy = my + (h_dome + 2.55) * ny_vec
    stem_cx = mx + (h_dome + 0.45) * nx_vec
    stem_cy = my + (h_dome + 0.45) * ny_vec

    # Small collar/stem joining knob to dome crown
    for y in range(int(stem_cy - 2), int(stem_cy + 3)):
        for x in range(int(stem_cx - 3), int(stem_cx + 4)):
            su = (x - stem_cx) * tx + (y - stem_cy) * ty
            sv = (x - stem_cx) * nx_vec + (y - stem_cy) * ny_vec
            if abs(su) <= 1.85 and -0.8 <= sv <= 1.1:
                if abs(su) >= 1.25:
                    put(img, x, y, steel[0])
                elif sv < -0.15:
                    put(img, x, y, steel[1])
                else:
                    put(img, x, y, steel[5] if su < 0 else steel[3])

    # Spherical silver knob finial
    r_knob = 2.35
    knob_inside = set()
    for y in range(int(knob_cy - 4), int(knob_cy + 5)):
        for x in range(int(knob_cx - 4), int(knob_cx + 5)):
            if (x - knob_cx) ** 2 + (y - knob_cy) ** 2 <= r_knob * r_knob:
                knob_inside.add((x, y))

    for (x, y) in knob_inside:
        is_border = any(
            (x + dx, y + dy) not in knob_inside
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_border:
            put(img, x, y, steel[0])
        else:
            knx = (x - knob_cx) / r_knob
            kny = (y - knob_cy) / r_knob
            kl = -0.65 * knx - 0.75 * kny
            if kl > 0.42:
                put(img, x, y, cool[5])
            elif kl > 0.08:
                put(img, x, y, steel[6])
            elif kl > -0.25:
                put(img, x, y, steel[4])
            else:
                put(img, x, y, steel[2])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-fan-case", (32, 16), draw_court_fan_case()),
        ("fa-banquet-roll-cover", (32, 32), draw_banquet_roll_cover()),
    ]

    for sprite_id, expected_size, img in sprites:
        verify_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()