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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {rgb for cols in PALETTE.values() for rgb in cols}


def col(ramp, idx):
    r, g, b = PALETTE[ramp][idx]
    return (r, g, b, 255)


def set_px(px, w, h, x, y, rgba):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def draw_wheat_font():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    cx = 15.5

    # 1. Soft opaque contact shadow under the flared foot
    for y in range(26, 32):
        for x in range(4, 29):
            dx = (x - 16.3) / 10.6
            dy = (y - 28.6) / 2.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(px, w, h, x, y, col("ink", 0 if d2 < 0.72 else 1))

    # 2. Pedestal carved as a wheat sheaf (upper heads + bronze waist + flared foot)
    def sheaf_hw(y):
        if y <= 14:
            return 7.6
        elif y <= 19:
            t = (y - 14) / 5.0
            return 7.6 * (1.0 - t) + 4.6 * t
        elif y <= 21:
            return 4.5
        else:
            t = min(1.0, (y - 21) / 6.0)
            return 4.5 + 5.1 * (t ** 0.85)

    grooves = [-0.68, -0.40, -0.13, 0.14, 0.42, 0.70]

    # Draw lower flared sheaf foot (y = 21..29) and upper wheat sheaf (y = 14..20)
    for x in range(5, 27):
        dx_foot = (x - cx) / 9.6
        if abs(dx_foot) <= 1.0:
            y_bot = int(round(27.0 + 2.2 * math.sqrt(max(0.0, 1.0 - dx_foot * dx_foot))))
        else:
            y_bot = 26

        for y in range(14, y_bot + 1):
            hw = sheaf_hw(y)
            x_left = int(math.ceil(cx - hw))
            x_right = int(math.floor(cx + hw))
            if x < x_left or x > x_right:
                continue

            # Outer silhouette outline of the wheat sheaf
            if x == x_left or x == x_right or y == y_bot:
                set_px(px, w, h, x, y, col("straw", 0))
                continue

            u = (x - cx) / max(1.0, hw)
            min_g = min(abs(u - g) for g in grooves)
            stalk_idx = sum(1 for g in grooves if u > g)

            # Base cylindrical top-left lighting across the pedestal
            base_light = 0.58 - 0.48 * u
            if y <= 15:
                # Overhang shadow directly beneath the stone basin
                base_light -= 0.34 if y == 14 else 0.16

            # Carved stone/straw plinth lip at bottom of flared foot
            if y == y_bot - 1:
                if u < -0.35:
                    c_out = col("straw", 4)
                elif u < 0.15:
                    c_out = col("straw", 3)
                elif u < 0.55:
                    c_out = col("straw", 2)
                else:
                    c_out = col("straw", 1)
                set_px(px, w, h, x, y, c_out)
                continue

            # Groove carving vs plump stalk / wheat-ear grain detail
            if min_g < 0.085:
                shade = 1 if base_light < 0.55 else 2
                set_px(px, w, h, x, y, col("straw", shade))
            else:
                if y <= 19:
                    # Upper sheaf carved as overlapping wheat ears/grains
                    grain_phase = (y + stalk_idx) % 2
                    if grain_phase == 0:
                        base_light += 0.14
                    else:
                        base_light -= 0.08
                else:
                    # Flared foot stalks radiating cleanly downward
                    base_light += 0.06

                if base_light > 0.86:
                    c_out = col("cream", 5)
                elif base_light > 0.70:
                    c_out = col("straw", 5)
                elif base_light > 0.52:
                    c_out = col("straw", 4)
                elif base_light > 0.34:
                    c_out = col("straw", 3)
                elif base_light > 0.18:
                    c_out = col("straw", 2)
                else:
                    c_out = col("straw", 1)
                set_px(px, w, h, x, y, c_out)

    # 3. Narrow bronze waist band around y = 20..22 (curved for 3/4 cylinder depth)
    band_left, band_right = 11, 20
    for x in range(band_left, band_right + 1):
        u = (x - cx) / 4.8
        curve = int(round(1.0 * max(0.0, 1.0 - u * u)))
        y0 = 19 + curve
        y1 = 21 + curve
        for y in range(y0, y1 + 1):
            if x == band_left or x == band_right:
                set_px(px, w, h, x, y, col("yellow", 0))
            elif y == y0 or y == y1:
                # Top/bottom metallic rim seams of the bronze band
                if u < -0.25:
                    set_px(px, w, h, x, y, col("yellow", 2))
                elif u < 0.35:
                    set_px(px, w, h, x, y, col("yellow", 1))
                else:
                    set_px(px, w, h, x, y, col("yellow", 0))
            else:
                # Center row of bronze band with specular shine and decorative studs
                if x == 13:
                    set_px(px, w, h, x, y, col("yellow", 5))
                elif x in (12, 14):
                    set_px(px, w, h, x, y, col("yellow", 4))
                elif x == 16:
                    set_px(px, w, h, x, y, col("yellow", 4))
                elif x in (15, 17):
                    set_px(px, w, h, x, y, col("orange", 3))
                elif x == 18:
                    set_px(px, w, h, x, y, col("yellow", 2))
                else:
                    set_px(px, w, h, x, y, col("yellow", 1))

    # 4. Pale oval stone basin exterior front belly (y = 6..15)
    rx_out, ry_out = 13.4, 5.1
    cy_top = 6.3
    for x in range(2, 30):
        ux = (x - cx) / rx_out
        if abs(ux) > 1.0:
            continue
        y_rim_front = int(round(cy_top + ry_out * math.sqrt(max(0.0, 1.0 - ux * ux))))
        y_bowl_bot = int(round(cy_top + 8.8 * math.sqrt(max(0.0, 1.0 - (ux * 1.02) ** 2))))
        y_start = int(round(cy_top))
        for y in range(y_start, y_bowl_bot + 1):
            is_side_edge = abs(ux) > 0.93
            if y == y_bowl_bot or is_side_edge:
                set_px(px, w, h, x, y, col("stone", 0))
                continue

            # Vertical depth below front rim lip
            depth_from_rim = y - y_rim_front
            light = 0.64 - 0.46 * ux - 0.08 * max(0, depth_from_rim)

            if depth_from_rim == 1:
                # Bright carved outer lip molding
                light += 0.18
            elif depth_from_rim == 2:
                # Recessed shadow groove beneath rim molding
                light -= 0.22

            if y == y_bowl_bot - 1:
                light -= 0.18

            if light > 0.88:
                c_out = col("cream", 6)
            elif light > 0.72:
                c_out = col("cream", 5)
            elif light > 0.56:
                c_out = col("stone", 6)
            elif light > 0.40:
                c_out = col("stone", 5)
            elif light > 0.25:
                c_out = col("stone", 4)
            elif light > 0.10:
                c_out = col("stone", 3)
            elif light > -0.05:
                c_out = col("stone", 2)
            else:
                c_out = col("stone", 1)
            set_px(px, w, h, x, y, c_out)

    # 5. Top oval plane of the pale stone basin + inner cavity & blue water
    rx_in, ry_in = 10.4, 3.4
    for y in range(1, 13):
        for x in range(2, 30):
            ux = (x - cx) / rx_out
            uy = (y - cy_top) / ry_out
            d_out = math.hypot(ux, uy)
            if d_out > 1.0:
                continue

            # Outer outline along top/back half of the oval rim
            nx = (x - cx + 1.0) / rx_out
            px_l = (x - cx - 1.0) / rx_out
            ny_u = (y - 1.0 - cy_top) / ry_out
            ny_d = (y + 1.0 - cy_top) / ry_out
            on_outer_border = (
                math.hypot(nx, uy) > 1.0
                or math.hypot(px_l, uy) > 1.0
                or math.hypot(ux, ny_u) > 1.0
                or (y >= cy_top and math.hypot(ux, ny_d) > 1.0 and y >= 11)
            )
            if on_outer_border and y <= cy_top + 1:
                set_px(px, w, h, x, y, col("stone", 0))
                continue
            if math.hypot(nx, uy) > 1.0 or math.hypot(px_l, uy) > 1.0:
                set_px(px, w, h, x, y, col("stone", 0))
                continue

            ix = (x - cx) / rx_in
            iy = (y - cy_top) / ry_in
            d_in = math.hypot(ix, iy)

            if d_in >= 1.0:
                # Flat top surface of the pale stone rim
                rim_light = 0.72 - 0.28 * ux - 0.14 * uy
                if d_in < 1.16:
                    # Inner bevel around water cavity
                    if uy < -0.15 or ux < -0.25:
                        rim_light -= 0.18
                    else:
                        rim_light += 0.14
                if rim_light > 0.84:
                    c_out = col("cream", 6)
                elif rim_light > 0.68:
                    c_out = col("cream", 5)
                elif rim_light > 0.52:
                    c_out = col("stone", 6)
                elif rim_light > 0.36:
                    c_out = col("stone", 5)
                else:
                    c_out = col("stone", 4)
                set_px(px, w, h, x, y, c_out)
            else:
                # Inside basin cavity: upper 1px shows inner stone back wall, below is blue water
                iy_up = (y - 1.0 - cy_top) / ry_in
                if y <= 4 and math.hypot(ix, iy_up) >= 1.0:
                    # Inner stone wall visible above water level in 3/4 view
                    wall_c = col("stone", 2 if ux < 0.1 else 3)
                    set_px(px, w, h, x, y, wall_c)
                else:
                    # Shimmering blue water
                    wx = (x - cx) / rx_in
                    wy = (y - (cy_top + 0.4)) / (ry_in * 0.9)
                    wd = math.hypot(wx, wy)
                    if wd > 0.86 or y == 4:
                        c_water = col("blue", 1 if (wy < -0.2 or wx < -0.3) else 2)
                    elif wy < -0.15 and wx < 0.2:
                        c_water = col("blue", 3)
                    elif wx > 0.15 and wy > 0.05:
                        c_water = col("glass", 5)
                    else:
                        c_water = col("blue", 4)
                    set_px(px, w, h, x, y, c_water)

    # Crisp specular water ripples inside the basin
    for rx_p in range(10, 16):
        set_px(px, w, h, rx_p, 6, col("glass", 6) if rx_p in (11, 12, 13) else col("blue", 5))
    for rx_p in range(16, 21):
        set_px(px, w, h, rx_p, 7, col("blue", 5) if rx_p in (16, 20) else col("glass", 6))
    set_px(px, w, h, 13, 8, col("blue", 5))
    set_px(px, w, h, 14, 8, col("blue", 5))

    return img


def draw_bread_sunburst():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    cx, cy_board = 15.5, 13.4
    rx_b, ry_b = 13.8, 10.8
    board_thick = 3

    # 1. Contact shadow beneath the round black offering board
    for y in range(4, 31):
        for x in range(2, 31):
            dx = (x - 16.4) / 14.0
            dy = (y - 17.2) / 11.4
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                set_px(px, w, h, x, y, col("ink", 0 if d2 < 0.84 else 1))

    # 2. Round black offering board: vertical 3/4 front face (depth)
    for y in range(2, 29):
        for x in range(1, 31):
            # Check if (x, y) belongs to extruded cylinder wall below top plane
            ux = (x - cx) / rx_b
            if abs(ux) > 1.0:
                continue
            y_front_top = cy_board + ry_b * math.sqrt(max(0.0, 1.0 - ux * ux))
            y_front_bot = y_front_top + board_thick
            if y > int(round(y_front_top)) and y <= int(round(y_front_bot)):
                is_bot = y == int(round(y_front_bot))
                is_side = abs(ux) > 0.94
                if is_bot or is_side:
                    set_px(px, w, h, x, y, col("kuro", 0))
                else:
                    # Turned dark stone/lacquered front board edge
                    if ux < -0.35:
                        shade = 4 if y == int(round(y_front_top)) + 1 else 3
                    elif ux < 0.20:
                        shade = 3 if y == int(round(y_front_top)) + 1 else 2
                    else:
                        shade = 1
                    set_px(px, w, h, x, y, col("kuro", shade))

    # 3. Round black offering board: top foreshortened circular plane
    for y in range(1, 27):
        for x in range(1, 31):
            ux = (x - cx) / rx_b
            uy = (y - cy_board) / ry_b
            d = math.hypot(ux, uy)
            if d > 1.0:
                continue

            # Outer silhouette outline
            is_border = (
                math.hypot((x - 1 - cx) / rx_b, uy) > 1.0
                or math.hypot((x + 1 - cx) / rx_b, uy) > 1.0
                or math.hypot(ux, (y - 1 - cy_board) / ry_b) > 1.0
                or math.hypot(ux, (y + 1 - cy_board) / ry_b) > 1.0
            )
            if is_border:
                if uy > 0.15:
                    # Crisp front bevel between top tray surface and vertical board edge
                    bevel = 4 if ux < -0.2 else (3 if ux < 0.35 else 2)
                    set_px(px, w, h, x, y, col("kuro", bevel))
                else:
                    set_px(px, w, h, x, y, col("kuro", 0))
                continue

            if d > 0.87:
                # Raised outer rim of the black offering board
                rim_l = -0.55 * ux - 0.55 * uy
                if rim_l > 0.35:
                    shade = 5
                elif rim_l > -0.05:
                    shade = 4
                elif rim_l > -0.45:
                    shade = 3
                else:
                    shade = 2
                set_px(px, w, h, x, y, col("kuro", shade))
            elif d > 0.81:
                # Inner step shadow of the tray rim
                shade = 0 if (ux < 0.2 and uy < 0.2) else 2
                set_px(px, w, h, x, y, col("kuro", shade))
            else:
                # Smooth dark offering board surface
                tray_l = -0.35 * ux - 0.35 * uy
                shade = 2 if tray_l > 0.05 else 1
                set_px(px, w, h, x, y, col("kuro", shade))

    # 4. Five wedge-shaped loaves fanning out with scalloped golden rim
    cy_bread = 12.4
    aspect = 0.79
    wedge_angles = [-math.pi / 2.0 + k * (2.0 * math.pi / 5.0) for k in range(5)]

    def eval_wedge(x_pt, y_pt):
        ux = x_pt - cx
        uy = (y_pt - cy_bread) / aspect
        r = math.hypot(ux, uy)
        if r < 3.6 or r > 13.0:
            return None
        ang = math.atan2(uy, ux)
        best_k = 0
        best_da = 999.0
        for k, wa in enumerate(wedge_angles):
            da = (ang - wa + math.pi) % (2.0 * math.pi) - math.pi
            if abs(da) < abs(best_da):
                best_da = da
                best_k = k

        half_span = math.pi / 5.0
        # Constant-width radial channels between adjacent wedges
        d_gap = r * math.sin(max(0.0, half_span - abs(best_da)))
        if d_gap < 0.82:
            return None

        # Scalloped outer crust radius peaking at each wedge center
        t_ang = min(1.0, abs(best_da) / (half_span - 0.06))
        lobe = math.cos(t_ang * math.pi * 0.5)
        r_out = 9.3 + 2.75 * (max(0.0, lobe) ** 0.72)
        r_in = 4.0 + 0.35 * (1.0 - max(0.0, lobe))

        if r < r_in or r > r_out:
            return None

        edge_dist = min(d_gap - 0.82, r - r_in, r_out - r)
        return (best_k, best_da, r, r_in, r_out, d_gap, edge_dist, ux, uy)

    # Pass 4a: 3/4 vertical side/front crust thickness (2px extruded loaf base)
    for dy_off in (2, 1):
        for y in range(3, 27):
            for x in range(2, 30):
                info = eval_wedge(x, y - dy_off)
                if info is None:
                    continue
                best_k, best_da, r, r_in, r_out, d_gap, edge_dist, ux, uy = info
                if dy_off == 2:
                    # Dark crust contact outline on the black offering board
                    set_px(px, w, h, x, y, col("floorwood", 0))
                else:
                    # Vertical toasted crust side wall
                    if ux < -1.5:
                        c_side = col("orange", 3)
                    elif ux < 3.0:
                        c_side = col("orange", 2)
                    else:
                        c_side = col("floorwood", 1)
                    set_px(px, w, h, x, y, c_side)

    # Pass 4b: Domed top surface of the 5 golden wedge loaves
    for y in range(2, 26):
        for x in range(2, 30):
            info = eval_wedge(x, y)
            if info is None:
                continue
            best_k, best_da, r, r_in, r_out, d_gap, edge_dist, ux, uy = info

            # Check if pixel is on the outer top boundary of this wedge
            is_top_outline = (
                eval_wedge(x - 1, y) is None
                or eval_wedge(x + 1, y) is None
                or eval_wedge(x, y - 1) is None
                or eval_wedge(x, y + 1) is None
            )

            if is_top_outline:
                # Outline upper/back and gap edges in darkest bread shade; front-top crust edge gets toasted rim
                if eval_wedge(x, y + 1) is None and uy > 1.5:
                    c_edge = col("orange", 2 if ux > 1.0 else 3)
                else:
                    c_edge = col("floorwood", 0)
                set_px(px, w, h, x, y, c_edge)
                continue

            # Local cushion dome normal for each individual wedge loaf + global top-left light
            wa = wedge_angles[best_k]
            mid_r = 0.5 * (r_in + r_out)
            mid_x = mid_r * math.cos(wa)
            mid_y = mid_r * math.sin(wa)
            lx = (ux - mid_x) / 3.6
            ly = (uy - mid_y) / 3.6

            dome = min(1.0, edge_dist / 2.2)
            light = 0.52 + 0.34 * dome - 0.24 * lx - 0.26 * ly - 0.015 * ux - 0.018 * uy

            # Radial baker's score slash down the center of each wedge
            if abs(best_da) < 0.115 and (r_in + 1.8) <= r <= (r_out - 1.7):
                if abs(best_da) < 0.06:
                    c_loaf = col("cream", 5 if light > 0.55 else 4)
                else:
                    c_loaf = col("yellow", 4)
            else:
                if light > 0.88:
                    c_loaf = col("yellow", 5)
                elif light > 0.73:
                    c_loaf = col("yellow", 4)
                elif light > 0.58:
                    c_loaf = col("orange", 4)
                elif light > 0.42:
                    c_loaf = col("orange", 3)
                elif light > 0.26:
                    c_loaf = col("floorwood", 3)
                else:
                    c_loaf = col("orange", 2)

            set_px(px, w, h, x, y, c_loaf)

    # 5. Plump red apple at the center of the sunburst
    ax_c, ay_c = 15.5, 11.8
    arx, ary = 3.9, 3.6
    # Dark contact pocket around base of apple
    for y in range(10, 17):
        for x in range(11, 21):
            dx = (x - ax_c) / (arx + 0.4)
            dy = (y - (ay_c + 0.9)) / (ary * 0.85)
            if dx * dx + dy * dy <= 1.0 and y >= 14:
                set_px(px, w, h, x, y, col("floorwood", 0))

    for y in range(7, 17):
        for x in range(11, 21):
            ux = (x - ax_c) / arx
            uy = (y - ay_c) / ary
            # Slight heart/apple pinch at top and bottom center
            apple_r = math.hypot(ux, uy + 0.12 * abs(ux))
            if apple_r > 1.0:
                continue

            # Check outline
            out_l = math.hypot((x - 1 - ax_c) / arx, uy + 0.12 * abs((x - 1 - ax_c) / arx)) > 1.0
            out_r = math.hypot((x + 1 - ax_c) / arx, uy + 0.12 * abs((x + 1 - ax_c) / arx)) > 1.0
            out_u = math.hypot(ux, (y - 1 - ay_c) / ary + 0.12 * abs(ux)) > 1.0
            out_d = math.hypot(ux, (y + 1 - ay_c) / ary + 0.12 * abs(ux)) > 1.0
            if out_l or out_r or out_u or out_d:
                set_px(px, w, h, x, y, col("red", 0))
                continue

            nz = math.sqrt(max(0.0, 1.0 - min(1.0, ux * ux + uy * uy)))
            light = -0.52 * ux - 0.55 * uy + 0.62 * nz
            if light > 0.82:
                c_ap = col("red", 5)
            elif light > 0.62:
                c_ap = col("red", 4)
            elif light > 0.34:
                c_ap = col("red", 3)
            elif light > 0.10:
                c_ap = col("red", 2)
            else:
                c_ap = col("red", 1)
            set_px(px, w, h, x, y, c_ap)

    # Specular shine, top dimple, stem, and small green leaf on the apple
    set_px(px, 32, 32, 13, 10, col("pink", 5))
    set_px(px, 32, 32, 14, 10, col("red", 5))
    set_px(px, 32, 32, 15, 9, col("red", 1))
    set_px(px, 32, 32, 16, 9, col("red", 1))
    # Stem
    set_px(px, 32, 32, 15, 8, col("wood", 2))
    set_px(px, 32, 32, 15, 7, col("wood", 0))
    # Leaf arching to upper-right
    set_px(px, 32, 32, 16, 8, col("foliage", 3))
    set_px(px, 32, 32, 17, 8, col("foliage", 4))
    set_px(px, 32, 32, 16, 7, col("foliage", 5))
    set_px(px, 32, 32, 17, 7, col("foliage", 4))
    set_px(px, 32, 32, 18, 7, col("foliage", 1))

    return img


def draw_lamp_barge():
    w, h = 48, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow beneath the flat keel and prows
    for x in range(4, 44):
        shade = 0 if 7 <= x <= 40 else 1
        set_px(px, w, h, x, 15, col("ink", shade))
    for x in (5, 6, 41, 42):
        set_px(px, w, h, x, 14, col("ink", 1))

    # 2. Flat stone keel (y = 13..14, x = 7..40)
    for x in range(7, 41):
        set_px(px, w, h, x, 14, col("kuro", 0))
        if x in (7, 40):
            set_px(px, w, h, x, 13, col("kuro", 0))
        elif x < 18:
            set_px(px, w, h, x, 13, col("kuro", 4))
        elif x < 30:
            set_px(px, w, h, x, 13, col("kuro", 3))
        else:
            set_px(px, w, h, x, 13, col("kuro", 2))

    # 3. Long black stone mid-hull (x = 9..38, y = 3..12)
    cup_centers = [13.5, 23.5, 33.5]
    for x in range(9, 39):
        u = (x - 23.5) / 16.0
        min_cup_d = min(abs(x - cc) for cc in cup_centers)

        # Back rim outline (y = 3) & top plane of back rim (y = 4)
        set_px(px, w, h, x, 3, col("kuro", 0))
        if min_cup_d < 2.6:
            back_rim = col("kuro", 6 if u < 0.2 else 5)
        else:
            back_rim = col("kuro", 5 if u < -0.2 else (4 if u < 0.45 else 3))
        set_px(px, w, h, x, 4, back_rim)

        # Open top trough & dark lamp oil pool (y = 5..7)
        set_px(px, w, h, x, 5, col("ink", 0))
        if 1.8 <= min_cup_d <= 3.3:
            # Subtle warm golden reflection on oil adjacent to each lit wick cup
            set_px(px, w, h, x, 6, col("yellow", 0))
            set_px(px, w, h, x, 7, col("ink", 1))
        else:
            set_px(px, w, h, x, 6, col("ink", 1 if u < 0.2 else 0))
            set_px(px, w, h, x, 7, col("kuro", 1))

        # Front rim top bevel (y = 8) catching light from top-left and flames
        if min_cup_d < 2.3:
            front_rim = col("kuro", 6)
        else:
            front_rim = col("kuro", 5 if u < 0.0 else (4 if u < 0.55 else 3))
        set_px(px, w, h, x, 8, front_rim)

        # Carved front stone hull wall (y = 9..12)
        s_hi = 4 if u < -0.35 else (3 if u < 0.35 else 2)
        s_mid = 3 if u < -0.25 else (2 if u < 0.40 else 1)
        s_lo = 2 if u < 0.0 else 1
        set_px(px, w, h, x, 9, col("kuro", s_hi))
        set_px(px, w, h, x, 10, col("kuro", s_lo))   # Chiseled horizontal groove
        set_px(px, w, h, x, 11, col("kuro", s_mid))  # Lower stone hull molding
        set_px(px, w, h, x, 12, col("kuro", 1 if u < 0.2 else 0))  # Undercut over flat keel

    # 4. High blunt prow at LEFT end (x = 2..8, y = 1..13)
    left_bow_x = {1: 3, 2: 2, 3: 2, 4: 2, 5: 2, 6: 2, 7: 2, 8: 2, 9: 2, 10: 3, 11: 4, 12: 6}
    for y, x_min in left_bow_x.items():
        for x in range(x_min, 9):
            if y == 1:
                if x <= 7:
                    set_px(px, w, h, x, y, col("kuro", 0))
            elif y in (2, 3, 4):
                # 3/4 top rectangular cap of the high blunt left prow
                if x == x_min:
                    set_px(px, w, h, x, y, col("kuro", 0))
                elif x == 8:
                    # Inner step dropping down into the open trough
                    set_px(px, w, h, x, y, col("kuro", 0 if y == 2 else 2))
                else:
                    if y == 4:
                        shade = 6 if x <= 5 else 5
                    elif y == 2 and x <= 5:
                        shade = 6
                    else:
                        shade = 5 if x <= 6 else 4
                    set_px(px, w, h, x, y, col("kuro", shade))
            else:
                # Blunt front/side masonry face of left prow tapering to the keel
                is_bottom_curve = (y >= 10 and x == x_min) or (y == 12 and x <= 7)
                if x == x_min or is_bottom_curve:
                    set_px(px, w, h, x, y, col("kuro", 0))
                elif x == 8 and y <= 7:
                    # Vertical inner wall facing the oil trough (shaded from top-left light)
                    set_px(px, w, h, x, y, col("kuro", 1 if y == 5 else 2))
                else:
                    if y == 7:
                        # Carved horizontal prow band matching hull craft
                        shade = 2
                    elif x <= 4:
                        shade = 4 if y <= 9 else 3
                    else:
                        shade = 3 if y <= 10 else 2
                    set_px(px, w, h, x, y, col("kuro", shade))

    # 5. High blunt prow at RIGHT end (x = 39..45, y = 1..13)
    right_bow_x = {1: 44, 2: 45, 3: 45, 4: 45, 5: 45, 6: 45, 7: 45, 8: 45, 9: 45, 10: 44, 11: 43, 12: 41}
    for y, x_max in right_bow_x.items():
        for x in range(39, x_max + 1):
            if y == 1:
                if x >= 40:
                    set_px(px, w, h, x, y, col("kuro", 0))
            elif y in (2, 3, 4):
                # 3/4 top rectangular cap of the high blunt right prow
                if x == x_max:
                    set_px(px, w, h, x, y, col("kuro", 0))
                elif x == 39:
                    set_px(px, w, h, x, y, col("kuro", 0 if y == 2 else 4))
                else:
                    if y == 4:
                        shade = 5 if x <= 41 else 4
                    else:
                        shade = 4 if x <= 42 else 3
                    set_px(px, w, h, x, y, col("kuro", shade))
            else:
                is_bottom_curve = (y >= 10 and x == x_max) or (y == 12 and x >= 40)
                if x == x_max or is_bottom_curve:
                    set_px(px, w, h, x, y, col("kuro", 0))
                elif x == 39 and y <= 7:
                    # Inner left-facing wall of right prow catches top-left & lamp light!
                    set_px(px, w, h, x, y, col("kuro", 4 if y <= 6 else 3))
                else:
                    if y == 7:
                        shade = 1
                    elif x <= 41:
                        shade = 2
                    else:
                        shade = 1
                    set_px(px, w, h, x, y, col("kuro", shade))

    # 6. Three lit brass wick cups along the open top + glowing flames
    cup_starts = [12, 22, 32]
    for idx, xc in enumerate(cup_starts):
        # Brass wick cup sitting in the open oil trough (y = 5..7)
        # y = 7: rounded brass cup belly & dark bronze outline
        set_px(px, w, h, xc + 0, 7, col("yellow", 1))
        set_px(px, w, h, xc + 1, 7, col("yellow", 4))
        set_px(px, w, h, xc + 2, 7, col("yellow", 3))
        set_px(px, w, h, xc + 3, 7, col("yellow", 0))

        # y = 6: bright gleaming brass cup rim
        set_px(px, w, h, xc + 0, 6, col("yellow", 3))
        set_px(px, w, h, xc + 1, 6, col("yellow", 5))
        set_px(px, w, h, xc + 2, 6, col("yellow", 4))
        set_px(px, w, h, xc + 3, 6, col("yellow", 1))

        # y = 5: open brass cup back lip & burning wick
        set_px(px, w, h, xc + 0, 5, col("yellow", 2))
        set_px(px, w, h, xc + 1, 5, col("orange", 4))
        set_px(px, w, h, xc + 2, 5, col("yellow", 4))
        set_px(px, w, h, xc + 3, 5, col("yellow", 0))

        # Lit flame rising from each cup (y = 0..4), outlined in orange[0] against alpha 0
        # y = 4 (lower flame inside/over back rim)
        set_px(px, w, h, xc + 0, 4, col("orange", 1))
        set_px(px, w, h, xc + 1, 4, col("cream", 6))
        set_px(px, w, h, xc + 2, 4, col("yellow", 5))
        set_px(px, w, h, xc + 3, 4, col("orange", 2))

        # y = 3 (bright flame heart crossing above the back stone rim)
        set_px(px, w, h, xc + 0, 3, col("orange", 0))
        set_px(px, w, h, xc + 1, 3, col("cream", 6))
        set_px(px, w, h, xc + 2, 3, col("yellow", 4))
        set_px(px, w, h, xc + 3, 3, col("orange", 0))

        # y = 2 (mid flame)
        set_px(px, w, h, xc + 0, 2, col("orange", 0))
        set_px(px, w, h, xc + 1, 2, col("yellow", 5))
        set_px(px, w, h, xc + 2, 2, col("orange", 4))
        set_px(px, w, h, xc + 3, 2, col("orange", 0))

        # y = 1 & y = 0 (tapered flame tip; center flame leans 1px for lively rhythm)
        tip_shift = 1 if idx == 1 else 0
        set_px(px, w, h, xc + 0 + tip_shift, 1, col("orange", 0))
        set_px(px, w, h, xc + 1 + tip_shift, 1, col("orange", 4))
        set_px(px, w, h, xc + 2 + tip_shift, 1, col("orange", 0))
        set_px(px, w, h, xc + 1 + tip_shift, 0, col("orange", 0))

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-wheat-font", (32, 32), draw_wheat_font()),
        ("fa-temple-bread-sunburst", (32, 32), draw_bread_sunburst()),
        ("fa-temple-lamp-barge", (48, 16), draw_lamp_barge()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()