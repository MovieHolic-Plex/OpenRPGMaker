import math
import os
import random
import sys
from PIL import Image

PALETTE = {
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


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError("Sprite is completely transparent")


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    b0 = u * u * u
    b1 = 3.0 * u * u * t
    b2 = 3.0 * u * t * t
    b3 = t * t * t
    return (
        b0 * p0[0] + b1 * p1[0] + b2 * p2[0] + b3 * p3[0],
        b0 * p0[1] + b1 * p1[1] + b2 * p2[1] + b3 * p3[1],
    )


def draw_swan_neck_elixir_flask():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    glass = RAMPS["glass"]
    cwhite = RAMPS["coolwhite"]
    orange = RAMPS["orange"]
    yellow = RAMPS["yellow"]
    cedar = RAMPS["cedar"]
    flag = RAMPS["flagstone"]
    ink = RAMPS["ink"]

    # Pass 1: Contact shadow under the flat glass heel
    for y in range(28, 31):
        for x in range(5, 22):
            d = math.hypot((x - 13.3) / 7.2, (y - 29.3) / 1.55)
            if d <= 0.72:
                px[x, y] = ink[0]
            elif d <= 1.0:
                px[x, y] = ink[1]

    # Pre-sample smooth single-arch retort neck centerline (bends over once, points straight down)
    p0 = (13.0, 12.2)
    p1 = (13.0, 1.0)
    p2 = (25.5, 1.0)
    p3 = (25.5, 15.0)
    samples = []
    steps = 260
    for i in range(steps + 1):
        t = i / steps
        cx_t, cy_t = cubic_bezier(p0, p1, p2, p3, t)
        rad_t = 2.85 - 0.33 * t
        samples.append((t, cx_t, cy_t, rad_t))

    # Masks and geometric fields for unified blown-glass vessel
    in_bulb = [[False] * w for _ in range(h)]
    in_heel = [[False] * w for _ in range(h)]
    in_neck = [[False] * w for _ in range(h)]
    in_rim = [[False] * w for _ in range(h)]
    in_glass = [[False] * w for _ in range(h)]
    neck_info = [[None] * w for _ in range(h)]

    bx, by = 13.0, 19.6
    brx, bry = 9.0, 8.0

    for y in range(h):
        for x in range(w):
            # Round flask body
            db = math.hypot((x - bx) / brx, (y - by) / bry)
            if db <= 1.0:
                in_bulb[y][x] = True

            # Flat 3/4 glass heel / base foot
            if 25 <= y <= 29 and abs(x - 13.0) <= 5.7:
                y_heel_bot = 27.3 + 1.65 * math.sqrt(max(0.0, 1.0 - ((x - 13.0) / 5.7) ** 2))
                if y <= y_heel_bot:
                    in_heel[y][x] = True

            # Smooth single-arch glass neck
            best_norm = 999.0
            best_data = None
            for t, cx_t, cy_t, rad_t in samples:
                dist = math.hypot(x - cx_t, y - cy_t)
                norm_d = dist / rad_t
                if norm_d < best_norm:
                    best_norm = norm_d
                    nx = (x - cx_t) / rad_t
                    ny = (y - cy_t) / rad_t
                    best_data = (norm_d, t, nx, ny)
            if best_norm <= 1.0:
                in_neck[y][x] = True
                neck_info[y][x] = best_data

            # Flared laboratory nozzle lip pointing straight down at right end
            dr = math.hypot((x - 25.5) / 3.55, (y - 15.4) / 1.25)
            if dr <= 1.0:
                in_rim[y][x] = True

            if in_bulb[y][x] or in_heel[y][x] or in_neck[y][x] or in_rim[y][x]:
                in_glass[y][x] = True

    is_outline = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not in_glass[y][x]:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not in_glass[ny][nx]:
                    is_outline[y][x] = True
                    break

    # Pass 2: Render glass vessel, clear walls, hollow arched bore, and 3/4 amber liquid
    for y in range(h):
        for x in range(w):
            if not in_glass[y][x]:
                continue

            if is_outline[y][x]:
                # Top-left light outline shading using glass dark shades
                top_left_lit = False
                if in_neck[y][x] and neck_info[y][x] is not None:
                    _, _, nx_n, ny_n = neck_info[y][x]
                    if (-0.7 * nx_n - 0.7 * ny_n) > 0.25:
                        top_left_lit = True
                elif (x - bx) < -2.0 and (y - by) < 2.0:
                    top_left_lit = True
                px[x, y] = glass[1] if top_left_lit else glass[0]
                continue

            # Flared nozzle rim interior
            if in_rim[y][x]:
                if x <= 23:
                    px[x, y] = cwhite[5]
                elif x == 24:
                    px[x, y] = glass[6]
                elif x == 25:
                    px[x, y] = glass[5]
                elif x == 26:
                    px[x, y] = glass[4]
                else:
                    px[x, y] = glass[2]
                continue

            # Arched glass neck interior (outside bulb)
            if in_neck[y][x] and not in_bulb[y][x]:
                rn, t_val, nx_n, ny_n = neck_info[y][x]
                ndotl = -0.707 * nx_n - 0.707 * ny_n
                # Upper part of cork faintly visible inside clear glass nozzle
                if t_val > 0.84 and y >= 13 and abs(x - 25.5) <= 1.6:
                    px[x, y] = flag[4] if x < 25.5 else flag[2]
                elif rn >= 0.36 and ndotl > 0.18 and y <= 13:
                    if ndotl > 0.55 and t_val < 0.72:
                        px[x, y] = cwhite[5]
                    else:
                        px[x, y] = glass[6]
                elif rn >= 0.45 and ndotl < -0.22:
                    px[x, y] = glass[4]
                else:
                    px[x, y] = glass[3] if ndotl > 0.0 else glass[2]
                continue

            # Flat glass heel interior below bulb
            if in_heel[y][x] and not in_bulb[y][x]:
                if x <= 10:
                    px[x, y] = glass[5]
                elif x <= 13:
                    px[x, y] = glass[4]
                elif x <= 15:
                    px[x, y] = glass[3]
                else:
                    px[x, y] = glass[2]
                continue

            # Round flask bulb interior
            nx_b = (x - bx) / brx
            ny_b = (y - by) / bry
            rb = math.hypot(nx_b, ny_b)

            # Visible clear glass wall thickness enclosing the liquid
            if rb >= 0.82 and y >= 15:
                if nx_b < -0.25:
                    px[x, y] = glass[5]
                elif nx_b < 0.15:
                    px[x, y] = glass[4]
                else:
                    px[x, y] = glass[2]
                continue

            # 3/4 top-down elliptical amber liquid surface & volume
            lx, ly = 13.0, 18.2
            lrx, lry = 7.3, 2.35
            d_liq_top = math.hypot((x - lx) / lrx, (y - ly) / lry)
            dx_norm = (x - lx) / lrx
            if abs(dx_norm) <= 1.0:
                y_meniscus_front = ly + lry * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
            else:
                y_meniscus_front = ly

            if d_liq_top <= 1.0:
                # 3/4 visible top plane of the honey-amber elixir
                if d_liq_top >= 0.76:
                    if y >= ly:
                        # Front meniscus rim highlight right above dark honey line
                        px[x, y] = yellow[5] if x <= 13 else orange[5]
                    else:
                        # Back liquid rim seen through upper glass dome
                        px[x, y] = orange[3] if x <= 13 else orange[2]
                else:
                    if x <= 10:
                        px[x, y] = yellow[4]
                    elif x <= 15:
                        px[x, y] = orange[4]
                    else:
                        px[x, y] = orange[3]
            elif y > ly:
                # Dark honey-colored liquid line across the flask belly
                if y <= y_meniscus_front + 1.15:
                    px[x, y] = orange[1] if x <= 17 else orange[0]
                else:
                    # Deep glowing amber liquid belly
                    if -0.58 <= nx_b <= 0.08 and 0.42 <= ny_b <= 0.74:
                        # Warm internal subsurface caustic glow at lower-left
                        px[x, y] = yellow[4] if nx_b < -0.2 else orange[4]
                    elif nx_b < -0.15 and ny_b < 0.42:
                        px[x, y] = orange[4]
                    elif nx_b < 0.22 and ny_b < 0.55:
                        px[x, y] = orange[3]
                    elif nx_b < 0.48 and ny_b < 0.70:
                        px[x, y] = orange[2]
                    elif nx_b > 0.55 and ny_b > 0.35:
                        px[x, y] = orange[0]
                    else:
                        px[x, y] = orange[1]
            else:
                # Clear empty upper glass dome above liquid
                if y in (12, 13) and abs(x - 13.0) <= 3.1:
                    # Subtle 3/4 neck-to-shoulder blown glass collar highlight
                    px[x, y] = glass[5] if x <= 12 else (glass[4] if x <= 14 else glass[2])
                elif nx_b < -0.2:
                    px[x, y] = glass[4]
                elif nx_b < 0.25:
                    px[x, y] = glass[3]
                else:
                    px[x, y] = glass[2]

    # Pass 3: Crisp curved glass window highlights on round bulb & base rim
    primary_glint = [
        (8, 13), (7, 14), (8, 14), (6, 15), (7, 15),
        (6, 16), (7, 16), (6, 17), (6, 20), (6, 21),
    ]
    soft_glint = [(9, 13), (7, 17), (6, 18), (7, 21), (19, 23), (18, 25)]
    for gx, gy in soft_glint:
        if in_glass[gy][gx] and not is_outline[gy][gx]:
            px[gx, gy] = glass[6] if gx < 13 else glass[5]
    for gx, gy in primary_glint:
        if in_glass[gy][gx] and not is_outline[gy][gx]:
            px[gx, gy] = cwhite[5]

    # Heel highlight ridge so the flat heel reads clearly
    for hx in range(9, 14):
        if in_heel[28][hx] and not is_outline[28][hx]:
            px[hx, 28] = glass[5] if hx <= 11 else glass[4]

    # Pass 4: Tapered cork stopper plugged straight into the downward glass nozzle
    # Clean dark glass underside of nozzle lip at y=16
    for cx in range(23, 29):
        if in_glass[16][cx]:
            px[cx, 16] = glass[1] if cx <= 24 else glass[0]

    for cy in range(17, 20):
        px[23, cy] = cedar[0]
        px[24, cy] = cedar[6] if cy == 18 else cedar[5]
        px[25, cy] = cedar[3] if cy == 19 else cedar[4]
        px[26, cy] = cedar[3]
        px[27, cy] = cedar[1]
        px[28, cy] = cedar[0]
    # Curved 3/4 bottom edge of cylindrical cork
    for cx in range(24, 28):
        px[cx, 20] = cedar[0]

    return img


def draw_copper_tin(px, w, h, cx, cy, rx, ry, wall_h, angle_deg, is_open=False):
    aka = RAMPS["aka"]
    cha = RAMPS["cha"]
    yellow = RAMPS["yellow"]

    ang = math.radians(angle_deg)
    ca, sa = math.cos(ang), math.sin(ang)

    in_copper = [[False] * w for _ in range(h)]
    in_salve = [[False] * w for _ in range(h)]
    in_total = [[False] * w for _ in range(h)]
    coords = [[None] * w for _ in range(h)]

    rx_s = rx * 0.77
    ry_s = ry * 0.88
    v_salve_center = -0.38

    for y in range(h):
        for x in range(w):
            u = (x - cx) * ca + (y - cy) * sa
            v = -(x - cx) * sa + (y - cy) * ca
            d_top = math.hypot(u / rx, v / ry)
            if abs(u) <= rx:
                v_front = ry * math.sqrt(max(0.0, 1.0 - (u / rx) ** 2))
            else:
                v_front = 0.0

            in_wall = (abs(u) <= rx) and (0.0 <= v <= wall_h + v_front)
            if d_top <= 1.0 or in_wall:
                in_copper[y][x] = True

            d_salve = 999.0
            if is_open:
                du_s = u / rx_s
                dv_s = (v - v_salve_center) / ry_s
                d_salve = math.hypot(du_s, dv_s)
                if d_salve <= 1.0 and v <= v_front - 0.35:
                    in_salve[y][x] = True

            if in_copper[y][x] or in_salve[y][x]:
                in_total[y][x] = True
                coords[y][x] = (u, v, d_top, v_front, d_salve)

    # 1px ambient occlusion cast shadow onto underlying tin surfaces
    for y in range(h):
        for x in range(w):
            if in_total[y][x]:
                continue
            r, g, b, a = px[x, y]
            if a == 255 and (y - 1 >= 0) and (
                in_total[y - 1][x] or (x + 1 < w and in_total[y - 1][x + 1])
            ):
                # Only darken existing copper pixels, not the ground ink shadow
                if (r, g, b, 255) in aka:
                    px[x, y] = cha[0]

    # Compute 1px outer contour of this tin
    is_outline = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not in_total[y][x]:
                continue
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not in_total[ny][nx]:
                    is_outline[y][x] = True
                    break

    for y in range(h):
        for x in range(w):
            if not in_total[y][x]:
                continue
            u, v, d_top, v_front, d_salve = coords[y][x]
            un = u / rx

            if is_outline[y][x]:
                if in_salve[y][x] and not in_copper[y][x]:
                    px[x, y] = yellow[0]
                elif v < 0.0 and un < 0.25:
                    px[x, y] = aka[1]
                else:
                    px[x, y] = aka[0]
                continue

            # Front cylindrical copper wall and dark rolled front rim undercut
            if v > v_front:
                dv = v - v_front
                if dv <= 1.08:
                    # Dark rolled front rim undercut / lid seam
                    px[x, y] = aka[2] if un < -0.35 else aka[1]
                else:
                    # Metallic copper cylindrical front face
                    if un < -0.58:
                        px[x, y] = aka[3]
                    elif un < -0.08:
                        px[x, y] = aka[5]
                    elif un < 0.35:
                        px[x, y] = aka[4]
                    elif un < 0.70:
                        px[x, y] = aka[2]
                    else:
                        px[x, y] = aka[1]
                continue

            # Top plane: closed lid + rolled rim OR open salve mound + rolled rim
            if not is_open:
                on_rolled_rim = (d_top >= 0.68) or (v >= v_front - 0.95)
                if on_rolled_rim:
                    if v <= 0.3 and -0.60 <= un <= -0.20:
                        px[x, y] = aka[7]
                    elif un < 0.15:
                        px[x, y] = aka[6]
                    elif un < 0.50:
                        px[x, y] = aka[5]
                    else:
                        px[x, y] = aka[3]
                else:
                    # Inner stamped lid step + flat lit copper lid plane
                    if d_top >= 0.45 and (un + v / ry) < -0.15:
                        px[x, y] = aka[2]
                    elif un < -0.10:
                        px[x, y] = aka[5]
                    elif un < 0.38:
                        px[x, y] = aka[4]
                    else:
                        px[x, y] = aka[3]
            else:
                # Front rolled copper rim sits cleanly in front of the yellow salve base
                if v >= v_front - 0.75:
                    if un < -0.20:
                        px[x, y] = aka[5]
                    elif un < 0.25:
                        px[x, y] = aka[4]
                    else:
                        px[x, y] = aka[2]
                elif in_salve[y][x]:
                    # Smooth 3D golden-yellow salve mound rising above the dark rolled front rim
                    du_s = u / rx_s
                    dv_s = (v - v_salve_center) / ry_s
                    dome_h = math.sqrt(max(0.0, 1.0 - min(1.0, d_salve * d_salve)))
                    light_val = -0.58 * du_s - 0.72 * dv_s + 0.45 * dome_h
                    if d_salve >= 0.86:
                        px[x, y] = yellow[1] if (du_s > 0.2 or dv_s < -0.3) else yellow[2]
                    elif -0.55 <= du_s <= 0.05 and -0.68 <= dv_s <= -0.10 and d_salve < 0.72:
                        px[x, y] = yellow[5]
                    elif light_val > 0.52:
                        px[x, y] = yellow[4]
                    elif light_val > 0.14:
                        px[x, y] = yellow[3]
                    elif light_val > -0.20:
                        px[x, y] = yellow[2]
                    else:
                        px[x, y] = yellow[1]
                else:
                    # Back/side inner copper rim around the open salve
                    if un < -0.35:
                        px[x, y] = aka[5]
                    elif un < 0.15:
                        px[x, y] = aka[2]
                    else:
                        px[x, y] = aka[1]


def draw_tilted_salve_tins():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    ink = RAMPS["ink"]

    # Ground contact shadow beneath the leaning stack of 3 copper tins
    for x in range(3, 26):
        px[x, 15] = ink[0] if 5 <= x <= 22 else ink[1]
    for x in range(4, 24):
        px[x, 14] = ink[0] if 6 <= x <= 21 else ink[1]

    # Tin 1: Bottom-left flat closed copper tin resting on ground
    draw_copper_tin(
        px, w, h,
        cx=9.0, cy=9.3, rx=7.2, ry=2.3, wall_h=2.9,
        angle_deg=0.0, is_open=False,
    )

    # Tin 2: Middle closed copper tin leaning across Tin 1 onto the ground
    draw_copper_tin(
        px, w, h,
        cx=16.0, cy=7.6, rx=7.4, ry=2.3, wall_h=2.9,
        angle_deg=10.0, is_open=False,
    )

    # Tin 3: Top copper tin stacked on the leaning pile, tipped open showing yellow salve mound
    draw_copper_tin(
        px, w, h,
        cx=20.8, cy=4.4, rx=7.4, ry=2.45, wall_h=2.8,
        angle_deg=8.0, is_open=True,
    )

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-swan-neck-elixir-flask", (32, 32), draw_swan_neck_elixir_flask()),
        ("fa-tilted-salve-tins", (32, 16), draw_tilted_salve_tins()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()