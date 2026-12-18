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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def capsule_eval(px, py, pz, ax, ay, az, bx, by, bz, r0, r1):
    abx = bx - ax
    aby = by - ay
    abz = bz - az
    apx = px - ax
    apy = py - ay
    apz = pz - az
    ab2 = abx * abx + aby * aby + abz * abz
    if ab2 <= 1e-8:
        t = 0.0
    else:
        t = (apx * abx + apy * aby + apz * abz) / ab2
        if t < 0.0:
            t = 0.0
        elif t > 1.0:
            t = 1.0
    cx = ax + t * abx
    cy = ay + t * aby
    cz = az + t * abz
    dx = px - cx
    dy = py - cy
    dz = pz - cz
    r = r0 + t * (r1 - r0)
    return 1.0 - math.sqrt(dx * dx + dy * dy + dz * dz) / r


def build_wreath_boughs(cx, cy_floor, rx, ry):
    capsules = []
    num_boughs = 16
    for k in range(num_boughs):
        jitter = 0.035 * math.sin(k * 2.1 + 0.4)
        a = 2.0 * math.pi * (k / num_boughs) + 0.16 + jitter
        sx = cx + rx * math.cos(a)
        sy = cy_floor + ry * math.sin(a)

        tx = -rx * math.sin(a)
        ty = ry * math.cos(a)
        tlen = math.hypot(tx, ty)
        tx /= tlen
        ty /= tlen

        nx = math.cos(a)
        ny = math.sin(a)

        # Shingled main crown sprig wrapping clockwise around the wreath
        capsules.append((
            sx - 0.7 * tx,
            sy - 0.7 * ty,
            1.45,
            sx + 4.3 * tx + 0.95 * nx,
            sy + 3.9 * ty + 0.80 * ny,
            3.15,
            2.10,
            1.15,
            k,
            0,
        ))
        # Outer feathery pine needle tip protruding organically
        out_len = 3.55 + 0.35 * math.cos(k * 1.7)
        capsules.append((
            sx + 0.5 * nx,
            sy + 0.4 * ny,
            1.35,
            sx + 3.2 * tx + out_len * nx,
            sy + 2.9 * ty + (out_len * 0.80) * ny,
            2.15,
            1.60,
            0.62,
            k,
            1,
        ))
        # Inner pine needle sprig framing the central snow hole
        capsules.append((
            sx - 0.4 * nx,
            sy - 0.35 * ny,
            1.45,
            sx + 2.9 * tx - 2.15 * nx,
            sy + 2.6 * ty - 1.65 * ny,
            2.35,
            1.50,
            0.65,
            k,
            2,
        ))
    return capsules


def draw_berry_wreath():
    random.seed(12092026)
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 3/4 top-down coordinates: screen (x, y) corresponds to 3D (X=x, Y=y+Z, Z)
    cx = 15.5
    cy_floor = 16.0
    rx = 8.6
    ry = 6.6
    capsules = build_wreath_boughs(cx, cy_floor, rx, ry)

    def eval_wreath(px, py, pz):
        if pz < -0.05 or pz > 4.2:
            return -1.0, -1, -1
        # Keep the center hole open so snow is unmistakably visible through the middle
        hole_norm = ((px - cx) / 4.85) ** 2 + ((py - cy_floor) / 3.75) ** 2
        if hole_norm < 0.78:
            return -1.0, -1, -1

        # Solid evergreen torus core giving continuous 3px vertical front thickness
        th = math.atan2((py - cy_floor) / ry, (px - cx) / rx)
        sx = cx + rx * math.cos(th)
        sy = cy_floor + ry * math.sin(th)
        core_d = math.sqrt(
            ((px - sx) / 2.65) ** 2
            + ((py - sy) / 2.15) ** 2
            + ((pz - 1.45) / 1.50) ** 2
        )
        best_val = 1.0 - core_d
        best_bough = int(((th % (2.0 * math.pi)) / (2.0 * math.pi)) * 16) % 16
        best_prong = 0

        for ax, ay, az, bx, by, bz, r0, r1, b_id, p_id in capsules:
            # Quick bounding box reject
            min_x = min(ax, bx) - 2.3
            max_x = max(ax, bx) + 2.3
            if px < min_x or px > max_x:
                continue
            min_y = min(ay, by) - 2.3
            max_y = max(ay, by) + 2.3
            if py < min_y or py > max_y:
                continue
            v = capsule_eval(px, py, pz, ax, ay, az, bx, by, bz, r0, r1)
            if v > best_val:
                best_val = v
                best_bough = b_id
                best_prong = p_id

        return best_val, best_bough, best_prong

    # Raymarch 3D wreath in strict 3/4 top-down orthographic projection
    hit_wreath = [[False] * w for _ in range(h)]
    z_map = [[0.0] * w for _ in range(h)]
    y3d_map = [[0.0] * w for _ in range(h)]
    bough_map = [[-1] * w for _ in range(h)]
    prong_map = [[-1] * w for _ in range(h)]
    norm_map = [[(0.0, 0.0, 1.0)] * w for _ in range(h)]

    for y in range(h):
        py_scr = y + 0.5
        for x in range(w):
            px = x + 0.5
            z = 3.7
            step = 0.1
            found = False
            hit_z = 0.0
            hit_b = -1
            hit_p = -1
            while z >= 0.0:
                val, b_id, p_id = eval_wreath(px, py_scr + z, z)
                if val >= 0.0:
                    lo = z
                    hi = min(3.8, z + step)
                    for _ in range(3):
                        mid = 0.5 * (lo + hi)
                        mv, mb, mp = eval_wreath(px, py_scr + mid, mid)
                        if mv >= 0.0:
                            lo = mid
                            b_id = mb
                            p_id = mp
                        else:
                            hi = mid
                    hit_z = lo
                    hit_b = b_id
                    hit_p = p_id
                    found = True
                    break
                z -= step

            if found:
                hit_wreath[y][x] = True
                z_map[y][x] = hit_z
                y3d = py_scr + hit_z
                y3d_map[y][x] = y3d
                bough_map[y][x] = hit_b
                prong_map[y][x] = hit_p

                eps = 0.24
                vx1, _, _ = eval_wreath(px + eps, y3d, hit_z)
                vx0, _, _ = eval_wreath(px - eps, y3d, hit_z)
                vy1, _, _ = eval_wreath(px, y3d + eps, hit_z)
                vy0, _, _ = eval_wreath(px, y3d - eps, hit_z)
                vz1, _, _ = eval_wreath(px, y3d, hit_z + eps)
                vz0, _, _ = eval_wreath(px, y3d, hit_z - eps)
                nx = -(vx1 - vx0)
                ny = -(vy1 - vy0)
                nz = -(vz1 - vz0)
                nlen = math.sqrt(nx * nx + ny * ny + nz * nz) + 1e-8
                norm_map[y][x] = (nx / nlen, ny / nlen, nz / nlen)

    # Track material ramp per pixel for accurate ramp[0] outlining
    mat_map = [[""] * w for _ in range(h)]
    pix_map = [[(0, 0, 0, 0)] * w for _ in range(h)]

    # Layer 1: Organic scalloped snow cushion underneath & snow visible inside the center hole
    snow_puffs = [
        (4.7, 20.4, 2.9, 2.4),   # lower-left flank snow puff
        (9.0, 24.5, 5.2, 3.3),   # bottom-left drift
        (15.6, 25.7, 6.6, 3.2),  # bottom-center drift
        (22.2, 24.4, 5.1, 3.3),  # bottom-right drift
        (26.5, 20.1, 2.9, 2.3),  # lower-right flank snow puff
    ]

    # Normalized top-left light vector
    lx, ly, lz = -0.50, -0.54, 0.68
    llen = math.sqrt(lx * lx + ly * ly + lz * lz)
    lx, ly, lz = lx / llen, ly / llen, lz / llen

    for y in range(h):
        py_scr = y + 0.5
        for x in range(w):
            if hit_wreath[y][x]:
                continue
            px = x + 0.5
            in_hole_snow = (((px - 15.5) / 6.2) ** 2 + ((py_scr - 15.0) / 4.8) ** 2) <= 1.0
            best_puff = -1.0
            puff_slope_lit = 0.0
            for cx_p, cy_p, rx_p, ry_p in snow_puffs:
                dx = (px - cx_p) / rx_p
                dy = (py_scr - cy_p) / ry_p
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    val = 1.0 - d2
                    if val > best_puff:
                        best_puff = val
                        puff_slope_lit = -0.35 * dx - 0.45 * dy

            if not in_hole_snow and best_puff < 0.0:
                continue

            mat_map[y][x] = "snow"

            # Trace 3D cast shadow from wreath along top-left light
            in_shadow = False
            for t in (0.8, 1.5, 2.2, 3.0, 3.8):
                sx_r = px + lx * t
                sy_r = py_scr + ly * t
                sz_r = 0.12 + lz * t
                sv, _, _ = eval_wreath(sx_r, sy_r, sz_r)
                if sv >= -0.02:
                    in_shadow = True
                    break

            is_center_hole = (9 <= x <= 22) and (10 <= y <= 19)
            if is_center_hole:
                # Snow floor inside the wreath's middle hole
                under_upper_wall = (y - 1 >= 0 and hit_wreath[y - 1][x])
                near_left_wall = (x - 1 >= 0 and hit_wreath[y][x - 1])
                if under_upper_wall and x <= 18:
                    col = PAL["coolwhite"][0]
                elif under_upper_wall or (near_left_wall and y <= 15):
                    col = PAL["coolwhite"][1]
                elif in_shadow:
                    if y <= 14 and x <= 14:
                        col = PAL["coolwhite"][1]
                    else:
                        col = PAL["coolwhite"][2]
                else:
                    if 15 <= x <= 18 and 15 <= y <= 16:
                        col = PAL["white"][6]
                    elif x >= 14 and y >= 15:
                        col = PAL["coolwhite"][5]
                    else:
                        col = PAL["coolwhite"][4]
            else:
                # Outer snow drifts cushioning the base of the wreath
                contact_1 = (y - 1 >= 0 and hit_wreath[y - 1][x]) or (
                    x + 1 < w and y - 1 >= 0 and hit_wreath[y - 1][x + 1] and x < 10
                )
                contact_2 = (y - 2 >= 0 and hit_wreath[y - 2][x])
                if contact_1:
                    col = PAL["coolwhite"][0] if x >= 11 else PAL["coolwhite"][1]
                elif contact_2 and x >= 12:
                    col = PAL["coolwhite"][1]
                elif contact_2 or (in_shadow and best_puff > 0.32):
                    col = PAL["coolwhite"][2]
                else:
                    lit_s = puff_slope_lit - 0.12 * ((px - 15.5) / 14.0)
                    if lit_s > 0.16 and x <= 15:
                        col = PAL["white"][6]
                    elif lit_s > 0.02:
                        col = PAL["coolwhite"][5]
                    elif lit_s > -0.14:
                        col = PAL["coolwhite"][4]
                    else:
                        col = PAL["coolwhite"][3]

            pix_map[y][x] = col

    # Layer 2: Shade 3D pine twigs, frosty rime patches, and lower-curve clear blue ice glaze
    for y in range(h):
        py_scr = y + 0.5
        for x in range(w):
            if not hit_wreath[y][x]:
                continue
            px = x + 0.5
            nx, ny, nz = norm_map[y][x]
            hz = z_map[y][x]
            hy3d = y3d_map[y][x]
            b_id = bough_map[y][x]
            p_id = prong_map[y][x]

            ndotl = nx * lx + ny * ly + nz * lz
            macro = -0.14 * ((px - 15.5) / 13.0) - 0.16 * ((py_scr - 14.0) / 12.0)
            lit = ndotl + macro

            # Front vertical face shading (outer bottom face & inner upper hole wall)
            is_front_face = (hz < 1.45 and ny > 0.30) or (y >= 24) or (10 <= y <= 12 and 11 <= x <= 20)
            if is_front_face:
                lit -= 0.28

            # Shingled bough overlap crevice shadow
            crevice = False
            for ox, oy in ((-1, 0), (0, -1), (-1, -1)):
                nx_i, ny_i = x + ox, y + oy
                if 0 <= nx_i < w and 0 <= ny_i < h and hit_wreath[ny_i][nx_i]:
                    if bough_map[ny_i][nx_i] != b_id and (z_map[ny_i][nx_i] - hz) > 0.38:
                        crevice = True
                        break
            if crevice:
                lit -= 0.26

            ang = math.atan2(hy3d - cy_floor, px - cx)

            # Clear-blue ice glaze frozen along a segment of the lower curve
            in_lower_ice = (
                0.28 * math.pi <= ang <= 0.56 * math.pi
                and 14 <= x <= 21
                and 19 <= y <= 25
                and not (x == 14 and y == 19)
                and not (x == 21 and y >= 24)
            )

            # Frosted rime patches dusting upper pine ridges
            frost_noise = math.sin(px * 0.95 + py_scr * 0.75) + 0.5 * math.cos(px * 1.7 - py_scr * 1.1)
            in_frost_patch = (
                not in_lower_ice
                and not is_front_face
                and hz > 2.48
                and frost_noise > 0.58
                and not crevice
            )

            if in_lower_ice:
                mat_map[y][x] = "glass"
                if y >= 25 or lit < -0.20:
                    col = PAL["glass"][2]
                elif y == 24 or lit < 0.05:
                    col = PAL["glass"][3]
                elif lit < 0.32:
                    col = PAL["glass"][4]
                elif lit < 0.58:
                    col = PAL["glass"][5]
                else:
                    col = PAL["glass"][6]
            elif in_frost_patch:
                if lit > 0.56:
                    mat_map[y][x] = "snow"
                    col = PAL["coolwhite"][5]
                elif lit > 0.34:
                    mat_map[y][x] = "glass"
                    col = PAL["glass"][6]
                else:
                    mat_map[y][x] = "midori"
                    col = PAL["midori"][6]
            else:
                # Rich botanical evergreen needles mixing deep foliage & cool frosted midori
                use_midori = ((x + y + b_id) % 3 == 0) or (p_id == 1 and lit > 0.25)
                if lit < -0.22:
                    mat_map[y][x] = "foliage"
                    col = PAL["foliage"][0]
                elif lit < 0.02:
                    if use_midori:
                        mat_map[y][x] = "midori"
                        col = PAL["midori"][1]
                    else:
                        mat_map[y][x] = "foliage"
                        col = PAL["foliage"][1]
                elif lit < 0.24:
                    if use_midori:
                        mat_map[y][x] = "midori"
                        col = PAL["midori"][2]
                    else:
                        mat_map[y][x] = "foliage"
                        col = PAL["foliage"][2]
                elif lit < 0.45:
                    if use_midori:
                        mat_map[y][x] = "midori"
                        col = PAL["midori"][3]
                    else:
                        mat_map[y][x] = "foliage"
                        col = PAL["foliage"][3]
                elif lit < 0.64:
                    mat_map[y][x] = "midori"
                    col = PAL["midori"][4]
                else:
                    mat_map[y][x] = "midori"
                    col = PAL["midori"][5]

            pix_map[y][x] = col

    def set_px(px_x, px_y, ramp_name, shade_idx, mat_tag=None):
        if 0 <= px_x < w and 0 <= px_y < h:
            pix_map[px_y][px_x] = PAL[ramp_name][shade_idx]
            mat_map[px_y][px_x] = mat_tag if mat_tag else ramp_name

    # Layer 3: Subtle woody pine-twig stems tucked between boughs
    twig_pixels = [
        (12, 4, 3), (13, 4, 4), (12, 5, 2),
        (26, 9, 3), (26, 10, 2),
        (6, 18, 4), (7, 18, 2),
    ]
    for tx, ty, si in twig_pixels:
        if hit_wreath[ty][tx]:
            set_px(tx, ty, "darkwood", si, "darkwood")

    # Layer 4: One distinct dark fir tip frozen inside the lower clear-blue ice curve
    # Framed by translucent pale-blue ice highlights above and deeper blue ice below
    ice_frame = [
        (15, 20, 6), (16, 20, 6), (17, 19, 6), (18, 19, 5),
        (14, 21, 5), (15, 21, 5), (19, 20, 5), (20, 20, 4),
        (15, 23, 4), (16, 23, 4), (17, 23, 3), (18, 22, 4), (19, 22, 3),
        (16, 24, 2), (17, 24, 2), (18, 24, 3), (19, 23, 2),
    ]
    for ix, iy, si in ice_frame:
        if hit_wreath[iy][ix]:
            set_px(ix, iy, "glass", si, "glass")

    # Crisp specular glint on the ice surface over the frozen fir tip
    if hit_wreath[20][17]:
        set_px(17, 20, "white", 6, "snow")

    frozen_fir_tip = [
        (15, 22, "foliage", 0),
        (16, 22, "foliage", 1),
        (16, 21, "foliage", 0),
        (17, 21, "foliage", 0),
        (17, 22, "midori", 1),
        (18, 21, "midori", 2),
        (18, 20, "foliage", 0),
        (19, 21, "foliage", 1),
    ]
    for fx, fy, r_name, s_idx in frozen_fir_tip:
        if hit_wreath[fy][fx]:
            set_px(fx, fy, r_name, s_idx, r_name)

    # Layer 5: Plump red berry clusters nestled in the frosted pine twigs
    def stamp_berry_2x2(bx, by, bright=True):
        # Soft dark berry-ramp tuck/crevice around shaded edges
        for ox, oy in ((0, 2), (1, 2), (2, 0), (2, 1), (-1, 1)):
            cx_b, cy_b = bx + ox, by + oy
            if 0 <= cx_b < w and 0 <= cy_b < h and hit_wreath[cy_b][cx_b]:
                if mat_map[cy_b][cx_b] != "red":
                    set_px(cx_b, cy_b, "red", 0, "red")
        # 2x2 spherical berry core with top-left specular highlight
        if hit_wreath[by][bx]:
            set_px(bx, by, "red", 5 if bright else 4, "red")
        if hit_wreath[by][bx + 1]:
            set_px(bx + 1, by, "red", 3, "red")
        if hit_wreath[by + 1][bx]:
            set_px(bx, by + 1, "red", 3 if bright else 2, "red")
        if hit_wreath[by + 1][bx + 1]:
            set_px(bx + 1, by + 1, "red", 1, "red")

    # 6 main 3-berry clusters + 2 smaller 2-berry accents distributed around the wreath
    berry_clusters = [
        # Top-left 3-berry cluster
        [(7, 5, True), (9, 6, True), (7, 7, True)],
        # Top-right 3-berry cluster
        [(20, 5, True), (22, 6, False), (20, 7, True)],
        # Mid-left 3-berry cluster
        [(4, 12, True), (6, 13, True), (4, 14, True)],
        # Mid-right 3-berry cluster
        [(25, 12, True), (27, 13, False), (24, 14, False)],
        # Lower-left 3-berry cluster
        [(7, 19, True), (9, 20, True), (8, 22, False)],
        # Lower-right 3-berry cluster (partially glazed beside the lower ice curve)
        [(21, 19, True), (23, 20, False), (21, 21, False)],
        # Top-crown 2-berry accent
        [(14, 4, True), (16, 5, True)],
        # Lower-front 2-berry accent tucked beside the ice glaze
        [(12, 21, True), (13, 22, False)],
    ]

    for cluster in berry_clusters:
        for bx, by, is_bright in cluster:
            stamp_berry_2x2(bx, by, is_bright)

    # Small frost flecks clinging next to a few berry clusters
    frost_accents = [(10, 5), (6, 12), (24, 12), (10, 19), (20, 19)]
    for ax_f, ay_f in frost_accents:
        if hit_wreath[ay_f][ax_f] and mat_map[ay_f][ax_f] != "red":
            set_px(ax_f, ay_f, "coolwhite", 5, "snow")

    # Cleanup pass: remove any isolated 1-pixel islands
    for y in range(h):
        for x in range(w):
            if pix_map[y][x][3] == 0:
                continue
            neighbors = 0
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + dx, y + dy
                if 0 <= nx_i < w and 0 <= ny_i < h and pix_map[ny_i][nx_i][3] == 255:
                    neighbors += 1
            if neighbors == 0:
                pix_map[y][x] = (0, 0, 0, 0)
                mat_map[y][x] = ""
                hit_wreath[y][x] = False

    # Layer 6: Material-locked outlines (darkest shade of each material's own ramp)
    outline_snapshot = [row[:] for row in pix_map]
    for y in range(h):
        for x in range(w):
            if outline_snapshot[y][x][3] == 0:
                continue
            touches_empty = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + dx, y + dy
                if not (0 <= nx_i < w and 0 <= ny_i < h) or outline_snapshot[ny_i][nx_i][3] == 0:
                    touches_empty = True
                    break
            if touches_empty:
                m = mat_map[y][x]
                if m == "snow":
                    pix_map[y][x] = PAL["coolwhite"][0]
                elif m == "glass":
                    pix_map[y][x] = PAL["glass"][0]
                elif m == "red":
                    pix_map[y][x] = PAL["red"][0]
                elif m == "darkwood":
                    pix_map[y][x] = PAL["darkwood"][0]
                elif m == "midori":
                    pix_map[y][x] = PAL["midori"][0]
                else:
                    pix_map[y][x] = PAL["foliage"][0]

    # Ensure crisp inner-rim separation around the central snow hole
    for y in range(9, 20):
        for x in range(9, 23):
            if not hit_wreath[y][x] or mat_map[y][x] == "red":
                continue
            borders_hole_snow = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + dx, y + dy
                if 0 <= nx_i < w and 0 <= ny_i < h:
                    if not hit_wreath[ny_i][nx_i] and mat_map[ny_i][nx_i] == "snow":
                        if 10 <= nx_i <= 21 and 11 <= ny_i <= 18:
                            borders_hole_snow = True
                            break
            if borders_hole_snow:
                m = mat_map[y][x]
                if m == "glass":
                    pix_map[y][x] = PAL["glass"][1]
                elif m == "midori":
                    pix_map[y][x] = PAL["midori"][0] if y <= 14 else PAL["midori"][1]
                else:
                    pix_map[y][x] = PAL["foliage"][0] if y <= 14 else PAL["foliage"][1]

    # Commit pixel buffer via explicit PIL draw/pixel operations
    for y in range(h):
        for x in range(w):
            rgba = pix_map[y][x]
            if rgba[3] == 255:
                draw.point((x, y), fill=rgba)

    return img


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"Color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in the locked palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprite = draw_berry_wreath()
    validate_sprite(sprite, (32, 32))
    out_path = os.path.join(out_dir, "fa-berry-ice-wreath.png")
    sprite.save(out_path, format="PNG")


if __name__ == "__main__":
    main()