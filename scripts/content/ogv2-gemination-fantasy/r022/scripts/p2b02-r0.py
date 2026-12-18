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
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        pset(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        pset(img, x, y, color)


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


def draw_melon_wedge(img, apex, bl, br, back_apex, back_corner, side_on_left=True, seeds=()):
    red = PAL["red"]
    cream = PAL["cream"]
    fol = PAL["foliage"]
    w, h = img.size

    front_poly = [apex, bl, br]
    if side_on_left:
        side_poly = [back_apex, apex, bl, back_corner]
    else:
        side_poly = [apex, back_apex, back_corner, br]

    layer_map = {}

    for y in range(h):
        for x in range(w):
            px, py = x + 0.5, y + 0.5

            # Check curved bottom below front red triangle
            dx_span = br[0] - bl[0]
            t = (px - bl[0]) / dx_span if abs(dx_span) > 1e-6 else 0.5
            y_line = bl[1] + t * (br[1] - bl[1])
            sag = 2.1 * max(0.0, 4.0 * t * (1.0 - t)) if 0.0 <= t <= 1.0 else 0.0
            y_flesh_bot = y_line + sag

            in_front_tri = point_in_poly(px, py, front_poly)
            in_front_sag = (0.04 <= t <= 0.96) and (y_line - 0.5 <= py <= y_flesh_bot)
            in_side = point_in_poly(px, py, side_poly)

            if in_front_tri or in_front_sag:
                layer_map[(x, y)] = "front_flesh"
                continue
            if in_side:
                layer_map[(x, y)] = "side_flesh"
                continue

            # Rind and cream pith under front crescent
            if -0.04 <= t <= 1.04:
                t_clamped = max(0.0, min(1.0, t))
                yl_c = bl[1] + t_clamped * (br[1] - bl[1])
                yb_c = yl_c + 2.1 * (4.0 * t_clamped * (1.0 - t_clamped))
                depth = py - yb_c
                # Taper rind thickness slightly at tips
                max_rind = 3.0 - 0.8 * abs(t_clamped - 0.5)
                if 0.0 < depth <= 1.05:
                    layer_map[(x, y)] = "pith"
                    continue
                elif 1.05 < depth <= max_rind:
                    layer_map[(x, y)] = "rind_front"
                    continue

            # Rind wrapping under the 3D thickness bevel side
            if side_on_left:
                sx0, sy0 = back_corner
                sx1, sy1 = bl
            else:
                sx0, sy0 = br
                sx1, sy1 = back_corner
            if sx0 > sx1:
                sx0, sx1 = sx1, sx0
                sy0, sy1 = sy1, sy0
            if sx0 - 0.3 <= px <= sx1 + 0.3 and abs(sx1 - sx0) > 0.2:
                st = max(0.0, min(1.0, (px - sx0) / (sx1 - sx0)))
                sy_base = sy0 + st * (sy1 - sy0)
                s_depth = py - sy_base
                if 0.0 <= s_depth <= 0.95:
                    layer_map[(x, y)] = "pith"
                elif 0.95 < s_depth <= 2.6:
                    layer_map[(x, y)] = "rind_side"

    # Paint interior shading and material outlines
    for (x, y), kind in layer_map.items():
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in layer_map:
                is_edge = True
                break

        if is_edge:
            if kind in ("rind_front", "rind_side", "pith"):
                pset(img, x, y, fol[0])
            else:
                pset(img, x, y, red[0])
            continue

        if kind == "pith":
            col = cream[5] if x < (bl[0] + br[0]) * 0.52 else cream[4]
            pset(img, x, y, col)
        elif kind == "rind_front":
            mid_x = (bl[0] + br[0]) * 0.5
            stripe = ((x + y // 2) % 3 == 0)
            if x < mid_x:
                col = fol[2] if stripe else fol[4]
            else:
                col = fol[1] if stripe else fol[3]
            pset(img, x, y, col)
        elif kind == "rind_side":
            col = fol[4] if side_on_left else fol[1]
            pset(img, x, y, col)
        elif kind == "side_flesh":
            if side_on_left:
                col = red[5] if y < apex[1] + 5 else red[4]
            else:
                col = red[2] if y < apex[1] + 5 else red[1]
            pset(img, x, y, col)
        elif kind == "front_flesh":
            # Ridge highlight where front cut meets side bevel
            if side_on_left and (x - 1, y) in layer_map and layer_map[(x - 1, y)] == "side_flesh":
                col = red[5]
            elif (not side_on_left) and (x + 1, y) in layer_map and layer_map[(x + 1, y)] == "side_flesh":
                col = red[4]
            else:
                rel_x = (x - bl[0]) / max(1.0, (br[0] - bl[0]))
                rel_y = (y - apex[1]) / max(1.0, (bl[1] - apex[1]))
                score = rel_x * 0.65 + rel_y * 0.45
                if score < 0.36:
                    col = red[4]
                elif score < 0.72:
                    col = red[3]
                else:
                    col = red[2]
            pset(img, x, y, col)

    # Crisp watermelon seeds on front red cut face
    for sx, sy in seeds:
        if layer_map.get((sx, sy)) == "front_flesh":
            pset(img, sx, sy, red[0])
            if layer_map.get((sx + 1, sy)) == "front_flesh":
                pset(img, sx + 1, sy, red[4])


def make_melon_wedge_tray():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    wood = PAL["wood"]
    fol = PAL["foliage"]
    asp = PAL["asphalt"]
    straw = PAL["straw"]

    # 1. Soft opaque contact shadow under round wooden tray
    for y in range(18, 31):
        for x in range(2, 31):
            dx = (x - 16.0) / 13.8
            dy = (y - 24.4) / 6.2
            d2 = dx * dx + dy * dy
            if d2 <= 0.78:
                pset(img, x, y, asp[0])
            elif d2 <= 1.0:
                pset(img, x, y, asp[1])

    # 2. Low round wooden tray in 3/4 top-down view
    cx, cy_top, cy_bot = 15.5, 20.2, 22.8
    rx_out, ry_out = 13.8, 6.8
    rx_bot, ry_bot = 13.0, 6.3
    rx_in, ry_in = 11.7, 5.1

    tray_mask = {}
    for y in range(12, 30):
        for x in range(1, 31):
            px, py = x + 0.5, y + 0.5
            d_top = ((px - cx) / rx_out) ** 2 + ((py - cy_top) / ry_out) ** 2
            d_bot = ((px - cx) / rx_bot) ** 2 + ((py - cy_bot) / ry_bot) ** 2
            in_mid = (cy_top <= py <= cy_bot) and (abs(px - cx) <= rx_bot)
            if d_top <= 1.0 or d_bot <= 1.0 or in_mid:
                d_in = ((px - cx) / rx_in) ** 2 + ((py - (cy_top + 0.4)) / ry_in) ** 2
                if d_in <= 1.0:
                    tray_mask[(x, y)] = "well"
                elif d_top <= 1.0:
                    tray_mask[(x, y)] = "rim"
                else:
                    tray_mask[(x, y)] = "wall"

    for (x, y), part in tray_mask.items():
        is_edge = any((nx, ny) not in tray_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            pset(img, x, y, wood[0])
            continue

        if part == "wall":
            if x < 8:
                col = wood[4]
            elif x < 14:
                col = wood[5] if y < 27 else wood[4]
            elif x < 21:
                col = wood[3] if (x + y) % 5 != 0 else wood[4]
            elif x < 26:
                col = wood[2]
            else:
                col = wood[1]
            pset(img, x, y, col)
        elif part == "rim":
            if x < 13 and y < 20:
                col = wood[6]
            elif x < 17 and y >= 24:
                col = wood[5]
            elif x < 22:
                col = wood[4]
            else:
                col = wood[3] if y < 23 else wood[2]
            pset(img, x, y, col)
        else:  # interior tray floor
            # Inner rim drop shadow on top-left wall
            d_in_shift = ((x + 0.5 - (cx + 0.8)) / rx_in) ** 2 + ((y + 0.5 - (cy_top + 1.4)) / ry_in) ** 2
            if d_in_shift > 1.0 and (x < 18 or y < 18):
                col = wood[1]
            else:
                grain = ((y * 3 + x // 4) % 4 == 0)
                if x < 15:
                    col = wood[2] if grain else wood[3]
                else:
                    col = wood[3] if grain else wood[4]
            pset(img, x, y, col)

    # Interior cast shadow under melon and wedges on tray floor
    for y in range(16, 27):
        for x in range(4, 28):
            if tray_mask.get((x, y)) == "well":
                dx = (x - 15.8) / 10.8
                dy = (y - 21.5) / 4.3
                if dx * dx + dy * dy <= 1.0:
                    pset(img, x, y, wood[1] if (x + y) % 3 else wood[2])

    # 3. Whole striped melon sitting in the back of the wooden tray
    mcx, mcy = 15.0, 10.3
    mrx, mry = 9.4, 7.1
    melon_pixels = set()
    for y in range(2, 19):
        for x in range(4, 26):
            dx = (x + 0.5 - mcx) / mrx
            dy = (y + 0.5 - mcy) / mry
            if dx * dx + dy * dy <= 1.0:
                melon_pixels.add((x, y))

    lx, ly, lz = -0.52, -0.58, 0.63
    for (x, y) in melon_pixels:
        is_edge = any((nx, ny) not in melon_pixels for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            pset(img, x, y, fol[0])
            continue

        nx = (x + 0.5 - mcx) / mrx
        ny = (y + 0.5 - mcy) / mry
        nz = math.sqrt(max(0.02, 1.0 - nx * nx - ny * ny))

        # Slight tilt for natural pole-to-pole longitudinal watermelon stripes
        ux = nx * 0.98 + ny * 0.20
        uy = -nx * 0.20 + ny * 0.98
        phi = math.atan2(uy, nz)
        wiggle = 0.28 * math.sin(ux * 10.5 + uy * 3.0)
        stripe_val = math.cos(phi * 5.2 + wiggle)
        is_dark_stripe = stripe_val > 0.22

        ndotl = max(0.0, nx * lx + ny * ly + nz * lz)
        if ndotl > 0.86:
            shade = 5
        elif ndotl > 0.66:
            shade = 4
        elif ndotl > 0.42:
            shade = 3
        elif ndotl > 0.20:
            shade = 2
        else:
            shade = 1

        if is_dark_stripe:
            shade = max(1, shade - 2)
        elif ndotl > 0.91 and not is_dark_stripe:
            shade = 6

        pset(img, x, y, fol[shade])

    # Small curly stem nub at left pole of whole melon
    pset(img, 5, 10, wood[0])
    pset(img, 6, 10, straw[2])
    pset(img, 5, 9, straw[3])

    # 4. Two thick triangular wedges in front with red cut faces pointing toward viewer
    # Left thick wedge (lit left bevel + broad front red triangle)
    draw_melon_wedge(
        img,
        apex=(9.8, 12.6),
        bl=(4.6, 20.4),
        br=(14.8, 19.8),
        back_apex=(7.6, 13.5),
        back_corner=(2.8, 19.3),
        side_on_left=True,
        seeds=((9, 16), (7, 19), (11, 19)),
    )

    # Right thick wedge (broad front red triangle + shaded right bevel)
    draw_melon_wedge(
        img,
        apex=(20.4, 13.0),
        bl=(15.2, 20.8),
        br=(25.4, 20.1),
        back_apex=(22.6, 13.9),
        back_corner=(27.4, 19.0),
        side_on_left=False,
        seeds=((20, 17), (18, 20), (22, 20)),
    )

    return img


def draw_soap_brick(img, x0, y0, w, top_h, front_h, has_thumbprint=False, right_step_shadow=False):
    cr = PAL["cream"]
    total_h = top_h + front_h
    x1 = x0 + w - 1
    y1 = y0 + total_h - 1

    # Rounded silhouette mask (cut 4 outer corners + soften side shoulders)
    corners_cut = {
        (x0, y0),
        (x1, y0),
        (x0, y1),
        (x1, y1),
    }
    mask = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if (x, y) not in corners_cut:
                mask.add((x, y))

    for (x, y) in mask:
        is_edge = any((nx, ny) not in mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            # Slightly softer inner seam on top-left interior, dark cream[0] outer outline
            pset(img, x, y, cr[0])
            continue

        dy = y - y0
        dx = x - x0
        if dy < top_h:
            # Top plane of cream soap brick
            if dy == 1 and dx < w - 2:
                col = cr[6]
            elif dx == 1 and dy < top_h - 1:
                col = cr[6]
            elif dy == top_h - 1:
                # Soft rounded front-top bevel ridge
                col = cr[6] if dx < (w * 2) // 3 else cr[5]
            else:
                col = cr[5] if dx < w - 3 else cr[4]

            if right_step_shadow and dx <= 2:
                col = cr[3] if dx == 1 else cr[4]
            pset(img, x, y, col)
        else:
            # Front face of cream soap brick
            f_dy = dy - top_h
            if right_step_shadow and dx <= 2:
                col = cr[2]
            elif f_dy == front_h - 2:
                # Bottom rounded under-bevel
                col = cr[3] if dx < w // 2 else cr[2]
            else:
                if dx <= 2:
                    col = cr[5] if f_dy == 0 else cr[4]
                elif dx < (w * 2) // 3:
                    col = cr[4]
                elif dx < w - 3:
                    col = cr[3]
                else:
                    col = cr[2]
            pset(img, x, y, col)

    # Extra rounded corner pixels inside top-front transitions
    pset(img, x0 + 1, y0 + 1, cr[5])
    pset(img, x1 - 1, y0 + 1, cr[3])
    pset(img, x0 + 1, y1 - 1, cr[2])
    pset(img, x1 - 1, y1 - 1, cr[1])

    # Deep oval thumbprint pressed into the exposed top bar (concave top-left lighting)
    if has_thumbprint:
        tcx = x0 + w * 0.50
        tcy = y0 + top_h * 0.52
        trx = 3.6
        try_ = 2.0
        for y in range(y0 + 1, y0 + top_h):
            for x in range(x0 + 2, x1 - 1):
                nx = (x + 0.5 - tcx) / trx
                ny = (y + 0.5 - tcy) / try_
                r2 = nx * nx + ny * ny
                if r2 <= 1.0:
                    # Concave basin: top-left inner wall in deep shadow, bottom-right inner slope brightly lit
                    slope_light = nx * 0.62 + ny * 0.78
                    if r2 > 0.52 and slope_light < -0.22:
                        pset(img, x, y, cr[1])
                    elif slope_light < -0.05:
                        pset(img, x, y, cr[2])
                    elif slope_light < 0.30:
                        pset(img, x, y, cr[3])
                    elif slope_light < 0.62:
                        pset(img, x, y, cr[5])
                    else:
                        pset(img, x, y, cr[6])
                elif 1.0 < r2 <= 1.38:
                    # Soft outer pillow rim displaced around the thumbprint
                    if nx < 0 and ny < 0:
                        pset(img, x, y, cr[6])
                    elif nx > 0.2 and ny > 0.2:
                        pset(img, x, y, cr[4])


def make_soap_brick_stack():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    dw = PAL["darkwood"]
    asp = PAL["asphalt"]

    # 1. Opaque contact shadow under dark slatted skid
    for y in range(26, 31):
        for x in range(1, 31):
            if (x in (1, 30) and y in (26, 30)):
                continue
            if y == 30 or x == 30 or x == 1:
                pset(img, x, y, asp[1])
            else:
                pset(img, x, y, asp[0])

    # 2. Dark slatted wooden skid (y=14..29, x=1..30)
    # Three heavy runner blocks underneath (y=27..29)
    runners = [(2, 6), (13, 18), (25, 29)]
    # Transverse stringer bar at y=26..27
    hline(img, 2, 29, 26, dw[0])
    hline(img, 3, 28, 27, dw[1])
    for rx0, rx1 in runners:
        for y in range(26, 30):
            for x in range(rx0, rx1 + 1):
                if x in (rx0, rx1) or y == 29:
                    pset(img, x, y, dw[0])
                elif x == rx0 + 1:
                    pset(img, x, y, dw[3] if rx0 < 15 else dw[2])
                else:
                    pset(img, x, y, dw[2] if x < rx1 - 1 else dw[1])

    # 5 front-to-back wooden slats across skid deck (y=15..26) with 1px dark slat gaps
    slats = [(1, 6), (8, 12), (14, 18), (20, 24), (26, 30)]
    # Cross-board connecting slats underneath so gaps look dark & recessed
    for y in range(17, 26):
        hline(img, 2, 29, y, dw[0])

    for idx, (sx0, sx1) in enumerate(slats):
        # Top surface of each slat (y=15..23)
        for y in range(15, 24):
            for x in range(sx0, sx1 + 1):
                if y == 15 or (idx == 0 and x == sx0) or (idx == 4 and x == sx1):
                    pset(img, x, y, dw[0])
                elif x == sx0:
                    pset(img, x, y, dw[4] if idx < 3 else dw[3])
                elif x == sx1:
                    pset(img, x, y, dw[1])
                else:
                    base = dw[3] if (x + y) % 4 != 0 else dw[4]
                    if idx >= 3 and y < 21:
                        base = dw[2]
                    pset(img, x, y, base)

        # Front end-grain thickness of each slat (y=24..26)
        hline(img, sx0, sx1, 24, dw[4] if idx < 3 else dw[3])
        hline(img, sx0, sx1, 25, dw[2] if idx < 3 else dw[1])
        hline(img, sx0, sx1, 26, dw[0])
        pset(img, sx0, 24, dw[0] if idx == 0 else dw[4])
        pset(img, sx0, 25, dw[0] if idx == 0 else dw[2])
        pset(img, sx1, 24, dw[0] if idx == 4 else dw[1])
        pset(img, sx1, 25, dw[0] if idx == 4 else dw[1])

    # Shadow cast by soap bricks onto exposed skid edges
    for y in range(16, 25):
        for x in range(3, 29):
            if img.getpixel((x, y)) in (dw[3], dw[4]):
                if 3 <= x <= 28 and 16 <= y <= 24:
                    pset(img, x, y, dw[1])

    # 3. Stepped 3D stack of large cream soap bricks (strict 3/4 back-to-front, bottom-to-top)
    # Uniform brick dimensions: w=13, top_h=7, front_h=4 (height 11px; vertical tier step = 4px; row depth step = 6px)
    bw, b_top, b_front = 13, 7, 4
    col_l, col_r = 3, 16

    # Back Row (resting on back half of skid, base y_bot = 20):
    # Back-Left column: 3 bricks high (Tier 1, Tier 2, and Tier 3 = exposed top bar with thumbprint)
    draw_soap_brick(img, col_l, 10, bw, b_top, b_front)
    draw_soap_brick(img, col_l, 6, bw, b_top, b_front)
    # Back-Right column: 2 bricks high (steps down from Tier 3 on left!)
    draw_soap_brick(img, col_r, 10, bw, b_top, b_front, right_step_shadow=True)
    draw_soap_brick(img, col_r, 6, bw, b_top, b_front, right_step_shadow=True)

    # Topmost Tier-3 bar on Back-Left (drawn after Back-Right Tier-2 so its right outline stays crisp)
    draw_soap_brick(img, col_l, 2, bw, b_top, b_front, has_thumbprint=True)

    # Front Row (resting on front half of skid, base y_bot = 24):
    # Front-Right column: 1 brick high (lowest front-right step!)
    draw_soap_brick(img, col_r, 14, bw, b_top, b_front, right_step_shadow=True)
    # Front-Left column: 2 bricks high (steps down in front of Tier-3 top bar, and steps down to Front-Right!)
    draw_soap_brick(img, col_l, 14, bw, b_top, b_front)
    draw_soap_brick(img, col_l, 10, bw, b_top, b_front)

    return img


def make_measuring_scale():
    img = Image.new("RGBA", (32, 48), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    st = PAL["steel"]
    gr = PAL["green"]
    cr = PAL["cream"]
    rd = PAL["red"]
    asp = PAL["asphalt"]
    straw = PAL["straw"]

    # 1. Soft opaque contact shadow on ground (y=42..46)
    for y in range(42, 47):
        for x in range(2, 31):
            if (x in (2, 30) and y in (42, 46)):
                continue
            if y == 46 or x in (2, 30):
                pset(img, x, y, asp[1])
            else:
                pset(img, x, y, asp[0])

    # 2. Under-platform green chassis & sturdy iron corner feet (y=41..45)
    # Recessed green lower frame between feet
    draw.rectangle([8, 41, 23, 43], fill=gr[1], outline=gr[0])
    hline(img, 9, 15, 42, gr[2])

    # Left and right front iron feet
    for fx0, fx1, is_left in ((4, 8, True), (23, 27, False)):
        for y in range(41, 46):
            for x in range(fx0, fx1 + 1):
                if x in (fx0, fx1) or y == 45:
                    pset(img, x, y, st[0])
                elif x == fx0 + 1:
                    pset(img, x, y, st[3] if is_left else st[2])
                else:
                    pset(img, x, y, st[2] if x < fx1 - 1 else st[1])

    # 3. Squat green upright behind the projecting platform (x=6..25, y=19..31)
    # Flared top collar under dial housing (3/4 visible top ledge at y=20..22)
    for y in range(19, 32):
        half_w = 8 if y < 27 else 9
        x0, x1 = 16 - half_w, 15 + half_w
        for x in range(x0, x1 + 1):
            if x in (x0, x1) or y == 19:
                pset(img, x, y, gr[0])
            elif y in (20, 21):
                # 3/4 top plane of upright shoulder collar
                if x < 13:
                    pset(img, x, y, gr[5] if y == 20 else gr[4])
                elif x < 20:
                    pset(img, x, y, gr[4] if y == 20 else gr[3])
                else:
                    pset(img, x, y, gr[2])
            elif y == 22:
                pset(img, x, y, gr[4] if x < 16 else gr[2])
            else:
                # Squat front body with rounded cast-iron pillars
                if x <= x0 + 2:
                    pset(img, x, y, gr[5] if x == x0 + 1 and y < 28 else gr[4])
                elif x >= x1 - 2:
                    pset(img, x, y, gr[1] if x == x1 - 1 else gr[2])
                else:
                    pset(img, x, y, gr[3] if x < 17 else gr[2])

    # Recessed center panel and small brass badge on squat green upright
    draw.rectangle([11, 24, 20, 29], outline=gr[1], fill=gr[2])
    hline(img, 12, 19, 24, gr[1])
    vline(img, 11, 24, 28, gr[1])
    hline(img, 12, 19, 28, gr[4])
    draw.rectangle([14, 25, 17, 26], fill=straw[4])
    pset(img, 14, 25, straw[5])

    # 4. Broad iron weighing platform projecting in front of the upright (y=28..42, x=2..29)
    # Back neck tab coupling platform to upright
    draw.rectangle([11, 28, 20, 30], fill=st[2], outline=st[0])

    # Slight 3/4 trapezoidal platform top plane (y=29..39) + thick front apron (y=40..42)
    plat_mask = {}
    for y in range(29, 43):
        if y <= 39:
            t = (y - 29) / 10.0
            inset = int(round(1.6 * (1.0 - t)))
            x0, x1 = 2 + inset, 29 - inset
            if (x0, y) and y == 29:
                x0 += 1
                x1 -= 1
            for x in range(x0, x1 + 1):
                plat_mask[(x, y)] = "top"
        else:
            x0, x1 = 2, 29
            if y == 42:
                x0, x1 = 3, 28
            for x in range(x0, x1 + 1):
                plat_mask[(x, y)] = "front"

    for (x, y), face in plat_mask.items():
        is_edge = any((nx, ny) not in plat_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            pset(img, x, y, st[0])
            continue

        if face == "top":
            # Front top bevel ridge separating top plane from front apron
            if y == 39:
                if x < 14:
                    col = st[5]
                elif x < 23:
                    col = st[4]
                else:
                    col = st[3]
                pset(img, x, y, col)
                continue

            # Outer raised iron platform rim
            is_left_rim = (x - 1, y) in plat_mask and (x - 2, y) not in plat_mask
            is_right_rim = (x + 1, y) in plat_mask and (x + 2, y) not in plat_mask
            if y == 30:
                if 9 <= x <= 22:
                    # Cast shadow from squat green upright onto back of platform
                    col = st[1]
                elif x < 9:
                    col = st[5]
                else:
                    col = st[3]
            elif is_left_rim:
                col = st[6] if y <= 32 else st[5]
            elif is_right_rim:
                col = st[2]
            else:
                # Recessed inner iron weighing plate with cast shadow & diamond tread pattern
                if y == 31 and 9 <= x <= 22:
                    col = st[1] if x >= 14 else st[2]
                elif y == 32 and 11 <= x <= 22:
                    col = st[2]
                else:
                    base_idx = 4 if (x < 12 and y < 35) else (3 if x < 21 else 2)
                    # Raised non-slip iron tread nubs
                    if y in (33, 35, 37) and (x + (y // 2) * 2) % 4 == 1 and 6 <= x <= 25:
                        col = st[min(5, base_idx + 1)]
                    elif y in (33, 35, 37) and (x + (y // 2) * 2) % 4 == 2 and 6 <= x <= 25:
                        col = st[max(1, base_idx - 1)]
                    else:
                        col = st[base_idx]
            pset(img, x, y, col)
        else:
            # Thick vertical iron front apron (y=40..41)
            if x < 9:
                col = st[4] if y == 40 else st[3]
            elif x < 19:
                col = st[3] if y == 40 else st[2]
            elif x < 25:
                col = st[2] if y == 40 else st[1]
            else:
                col = st[1]
            # Recessed front molding groove
            if y == 41 and 6 <= x <= 25 and x % 6 != 0:
                col = st[1] if x >= 14 else st[2]
            pset(img, x, y, col)

    # Corner bolt rivets on top weighing plate
    for bx, by in ((6, 32), (25, 32), (5, 37), (26, 37)):
        pset(img, bx, by, st[1])
        pset(img, bx, by - 1, st[5])

    # 5. Large cream dial head with 3/4 green drum hood, steel bezel & single red pointer (y=1..21)
    dcx, dcy = 15.5, 12.2
    # Back 3/4 green cast-iron drum hood visible above/around the bezel (centered higher at y=10.3)
    for y in range(1, 19):
        for x in range(6, 26):
            dx = (x + 0.5 - dcx) / 9.3
            dy = (y + 0.5 - 10.3) / 8.8
            if dx * dx + dy * dy <= 1.0:
                pset(img, x, y, gr[3])

    # Outline and shade the exposed 3/4 green drum hood
    hood_pixels = {(x, y) for y in range(1, 20) for x in range(5, 27) if img.getpixel((x, y)) == gr[3]}
    for (x, y) in hood_pixels:
        is_edge = any((nx, ny) not in hood_pixels for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            pset(img, x, y, gr[0])
        else:
            if x < 13 and y <= 4:
                pset(img, x, y, gr[5])
            elif x < 17:
                pset(img, x, y, gr[4])
            elif x < 21:
                pset(img, x, y, gr[3])
            else:
                pset(img, x, y, gr[2] if y < 8 else gr[1])

    # Front circular steel bezel + large cream dial face
    r_bezel = 9.1
    r_dial = 7.3
    bezel_pixels = set()
    dial_pixels = set()
    for y in range(3, 22):
        for x in range(6, 26):
            dx = x + 0.5 - dcx
            dy = y + 0.5 - dcy
            dist = math.sqrt(dx * dx + dy * dy)
            if dist <= r_dial:
                dial_pixels.add((x, y))
                bezel_pixels.add((x, y))
            elif dist <= r_bezel:
                bezel_pixels.add((x, y))

    for (x, y) in bezel_pixels:
        if (x, y) in dial_pixels:
            # Cream dial interior with subtle top-left recessed bezel shadow
            in_top_left_rim = ((x - 1, y) not in dial_pixels) or ((x, y - 1) not in dial_pixels)
            in_bot_right_rim = ((x + 1, y) not in dial_pixels) or ((x, y + 1) not in dial_pixels)
            if in_top_left_rim:
                col = cr[2] if (x < 15 and y < 12) else cr[3]
            elif in_bot_right_rim:
                col = cr[6] if (x > 15 and y > 12) else cr[4]
            else:
                col = cr[5] if (x + y < 31) else cr[4]
                if 13 <= x <= 18 and 13 <= y <= 17:
                    col = cr[6]
            pset(img, x, y, col)
        else:
            # Steel bezel ring around cream dial
            is_outer = any((nx, ny) not in bezel_pixels for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
            if is_outer:
                pset(img, x, y, st[0])
            else:
                if x < 14 and y < 11:
                    col = st[6] if (x < 12 and y < 9) else st[5]
                elif x < 18 and y < 15:
                    col = st[4]
                elif x > 19 and y > 14:
                    col = st[1]
                else:
                    col = st[3] if x < 16 else st[2]
                pset(img, x, y, col)

    # Dial calibration tick marks around perimeter (keeping upper-right clear for the single red pointer)
    tick_angles_deg = [180, 150, 120, 90, 25, 0, -30, 210]
    for deg in tick_angles_deg:
        rad = math.radians(deg)
        tx = int(round(dcx - 0.5 + 5.7 * math.cos(rad)))
        ty = int(round(dcy - 0.5 - 5.7 * math.sin(rad)))
        if (tx, ty) in dial_pixels:
            pset(img, tx, ty, cr[0])

    # Single red pointer needle pointing up-right from center pivot
    needle_main = [(16, 12), (17, 11), (18, 10), (19, 9), (20, 8)]
    needle_hi = [(16, 11), (17, 10), (18, 9), (19, 8)]
    for nx, ny in needle_hi:
        if (nx, ny) in dial_pixels:
            pset(img, nx, ny, rd[4])
    for i, (nx, ny) in enumerate(needle_main):
        if (nx, ny) in dial_pixels:
            pset(img, nx, ny, rd[3] if i < 4 else rd[2])
    # Counterweight tail stub & center pivot cap
    pset(img, 14, 13, rd[2])
    for px, py in ((15, 12), (16, 12), (15, 13), (16, 13)):
        pset(img, px, py, rd[0] if (px == 16 and py == 13) else st[1])
    pset(img, 15, 12, rd[3])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, _ = expected_size
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = idx % w, idx // w
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x, y = idx % w, idx // w
            raise ValueError(f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main():
    random.seed(16034)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-melon-wedge-tray", (32, 32), make_melon_wedge_tray()),
        ("fa-soap-brick-stack", (32, 32), make_soap_brick_stack()),
        ("fa-measuring-scale", (32, 48), make_measuring_scale()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()