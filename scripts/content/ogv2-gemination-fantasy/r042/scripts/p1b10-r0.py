import math
import os
import pathlib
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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, color):
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), color)


def draw_line_px(img, x0, y0, x1, y1, color):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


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
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


# ==============================================================================
# SPRITE 1: fa-market-pitcher-nest (32x32)
# Three blue enamel measuring pitchers nested inside one another,
# stepped spouts pointing left, broad square handles jutting right.
# ==============================================================================
def build_pitcher_nest():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    B = PAL["blue"]
    N = PAL["navy"]
    CW = PAL["coolwhite"]
    W = PAL["white"]
    SH = PAL["asphalt"]

    # Soft opaque contact shadow under pitcher base & lower handle overhang
    for y in range(26, 31):
        for x in range(6, 28):
            nx = (x - 15.0) / 9.2
            ny = (y - 28.2) / 2.3
            d = nx * nx + ny * ny
            if d <= 1.0:
                put(img, x, y, SH[0] if d < 0.55 else SH[1])
    for x in range(23, 28):
        put(img, x, 28, SH[1])

    def shade_blue_cylinder(x, x_left, x_right, is_border=False):
        if is_border:
            return B[0]
        t = (x - x_left) / max(1.0, (x_right - x_left))
        if t < 0.14:
            return B[2]
        elif t < 0.34:
            return B[5]
        elif t < 0.52:
            return B[4]
        elif t < 0.76:
            return B[3]
        elif t < 0.90:
            return B[2]
        else:
            return B[1]

    def draw_pitcher_back(cx, cy_rim, rx, ry, spout_tip_x, spout_tip_y):
        # Back rim and white enamel interior bowl
        for y in range(int(cy_rim - ry - 2), int(cy_rim + ry + 2)):
            for x in range(int(cx - rx - 2), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy_rim) / ry
                d = dx * dx + dy * dy
                if d <= 1.05:
                    if d > 0.76:
                        # Dark navy/blue rolled enamel rim
                        put(img, x, y, N[0] if y <= cy_rim else B[0])
                    else:
                        # Hollow enamel interior: left wall shaded, right-back wall lit by top-left light
                        if dx < -0.35:
                            col = CW[2]
                        elif dx < 0.05:
                            col = CW[3]
                        elif dx < 0.45:
                            col = CW[4]
                        else:
                            col = W[6] if dy < 0.1 else CW[5]
                        if dy > 0.35:
                            col = CW[4]
                        put(img, x, y, col)

        # Stepped V-spout pointing left (back rim + bright enamel trough)
        attach_x = int(round(cx - rx + 1))
        poly_trough = [
            (spout_tip_x, spout_tip_y),
            (attach_x + 1, cy_rim - ry * 0.65),
            (attach_x + 2, cy_rim + ry * 0.45),
            (spout_tip_x + 1, spout_tip_y + 1.4),
        ]
        for y in range(int(spout_tip_y - 3), int(cy_rim + ry + 3)):
            for x in range(spout_tip_x, attach_x + 3):
                if point_in_poly(x + 0.2, y + 0.2, poly_trough):
                    put(img, x, y, CW[4] if y <= spout_tip_y else W[6])
        draw_line_px(img, spout_tip_x, spout_tip_y, attach_x, cy_rim - ry * 0.65, N[0])

    def draw_square_handle(x_attach, x_out, y_top, y_bot, strap_w=2):
        # Broad square strap handle jutting right with clean inner cutout
        for y in range(y_top, y_bot + 1):
            for x in range(x_attach, x_out + 1):
                in_top = (y < y_top + strap_w + 1)
                in_bot = (y > y_bot - strap_w - 1)
                in_right = (x > x_out - strap_w - 1)
                if in_top or in_bot or in_right:
                    # Determine border vs fill of the square handle
                    is_outer_edge = (
                        y == y_top
                        or y == y_bot
                        or x == x_out
                        or (not in_right and in_top and y == y_top + strap_w and x < x_out - strap_w)
                        or (not in_right and in_bot and y == y_bot - strap_w and x < x_out - strap_w)
                        or (not in_top and not in_bot and in_right and x == x_out - strap_w)
                    )
                    if is_outer_edge:
                        put(img, x, y, B[0])
                    else:
                        if y == y_top + 1:
                            # Top plane of broad square handle catches top-left light
                            put(img, x, y, B[5] if x < x_out - 2 else B[4])
                        elif x >= x_out - strap_w:
                            put(img, x, y, B[3] if y < (y_top + y_bot) // 2 else B[2])
                        else:
                            put(img, x, y, B[1] if y >= y_bot - 1 else B[2])

    def draw_pitcher_front(cx, cy_rim, rx, ry, cy_bot, ry_bot, spout_tip_x, spout_tip_y, h_box, add_ticks=False, is_base=False):
        x_left = int(round(cx - rx))
        x_right = int(round(cx + rx))

        # Cylindrical enamel front body below the front rim curve
        for x in range(x_left, x_right + 1):
            dx = max(-0.99, min(0.99, (x - cx) / rx))
            y_rim_front = int(round(cy_rim + ry * math.sqrt(max(0.0, 1.0 - dx * dx))))
            dx_b = max(-0.99, min(0.99, (x - cx) / rx))
            y_bot_curve = int(round(cy_bot + ry_bot * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))))

            is_side_outline = (x == x_left or x == x_right)
            for y in range(y_rim_front, y_bot_curve + 1):
                if y == y_bot_curve:
                    put(img, x, y, B[0])
                elif is_base and y == y_bot_curve - 1 and not is_side_outline:
                    # Rolled base bead highlight/shade
                    put(img, x, y, B[4] if x < cx else B[1])
                else:
                    col = shade_blue_cylinder(x, x_left, x_right, is_border=is_side_outline)
                    put(img, x, y, col)

            # Rolled enamel front rim band (navy outer lip + crisp inner coolwhite gleam)
            put(img, x, y_rim_front, N[1] if not is_side_outline else N[0])
            if not is_side_outline and abs(dx) < 0.78:
                put(img, x, y_rim_front - 1, CW[5] if dx < 0.2 else CW[3])
            if not is_side_outline and dx < 0.15 and y_rim_front + 1 < y_bot_curve:
                put(img, x, y_rim_front + 1, B[5] if dx < -0.15 else B[4])

        # Stepped spout front cheek & lower bevel pointing left
        poly_spout_cheek = [
            (spout_tip_x, spout_tip_y),
            (x_left + 2, cy_rim + ry * 0.45),
            (x_left + 1, cy_rim + ry * 1.45),
            (spout_tip_x + 1, spout_tip_y + 2.0),
        ]
        for y in range(int(spout_tip_y), int(cy_rim + ry * 1.7) + 2):
            for x in range(spout_tip_x, x_left + 3):
                if point_in_poly(x + 0.2, y + 0.2, poly_spout_cheek):
                    put(img, x, y, B[4] if y <= spout_tip_y + 1 else B[3])
        draw_line_px(img, spout_tip_x, spout_tip_y, spout_tip_x + 1, spout_tip_y + 2, B[0])
        draw_line_px(img, spout_tip_x + 1, spout_tip_y + 2, x_left, int(round(cy_rim + ry * 1.25)), B[0])
        put(img, spout_tip_x + 1, spout_tip_y + 1, B[5])
        put(img, spout_tip_x, spout_tip_y, N[0])

        # Enamel measuring graduation ticks on front face
        if add_ticks:
            tick_x = int(round(cx))
            for idx, ty in enumerate(range(int(cy_rim + ry + 3), int(cy_bot + 1), 2)):
                put(img, tick_x, ty, CW[4])
                if idx % 2 == 0:
                    put(img, tick_x + 1, ty, CW[3])
                    put(img, tick_x - 1, ty, CW[5])

        # Broad square handle jutting right
        hx0, hx1, hy0, hy1, hw = h_box
        draw_square_handle(hx0, hx1, hy0, hy1, strap_w=hw)

    cx = 14.5
    # 1. Outer largest pitcher back
    draw_pitcher_back(cx, cy_rim=16.0, rx=7.5, ry=2.8, spout_tip_x=2, spout_tip_y=15)
    # 2. Middle pitcher back
    draw_pitcher_back(cx, cy_rim=10.0, rx=5.5, ry=2.2, spout_tip_x=4, spout_tip_y=9)
    # 3. Inner smallest pitcher back + front (sinks into middle pitcher)
    draw_pitcher_back(cx, cy_rim=4.2, rx=3.8, ry=1.7, spout_tip_x=6, spout_tip_y=4)
    draw_pitcher_front(
        cx, cy_rim=4.2, rx=3.8, ry=1.7, cy_bot=10.5, ry_bot=1.5,
        spout_tip_x=6, spout_tip_y=4, h_box=(18, 25, 4, 9, 1), add_ticks=False
    )
    # 4. Middle pitcher front (occludes smallest pitcher base)
    draw_pitcher_front(
        cx, cy_rim=10.0, rx=5.5, ry=2.2, cy_bot=17.0, ry_bot=2.0,
        spout_tip_x=4, spout_tip_y=9, h_box=(20, 27, 10, 16, 1), add_ticks=True
    )
    # 5. Outer largest pitcher front (occludes middle pitcher base)
    draw_pitcher_front(
        cx, cy_rim=16.0, rx=7.5, ry=2.8, cy_bot=26.5, ry_bot=2.3,
        spout_tip_x=2, spout_tip_y=15, h_box=(22, 29, 16, 26, 2), add_ticks=True, is_base=True
    )

    return img


# ==============================================================================
# SPRITE 2: fa-market-saffron-cloth-fan (32x16)
# A bolt of saffron-and-cream striped cloth lies folded into a low fan,
# with five blunt pleats spreading from a narrow indigo binding.
# ==============================================================================
def build_saffron_cloth_fan():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    OR = PAL["orange"]
    YL = PAL["yellow"]
    CR = PAL["cream"]
    NV = PAL["navy"]
    SH = PAL["asphalt"]

    def stripe_is_cream(dist_val, pleat_idx):
        # Concentric stripe bands with slight accordion pleat phase shift
        shifted = dist_val + (0.65 if (pleat_idx % 2 == 1) else 0.0)
        m = shifted % 5.2
        return 3.2 <= m < 5.2

    def saffron_shade(level):
        # 0: outline, 1: deep shadow, 2: mid-dark, 3: mid-lit, 4: bright top, 5: ridge glint
        if level <= 0:
            return OR[0]
        elif level == 1:
            return OR[1]
        elif level == 2:
            return OR[2]
        elif level == 3:
            return OR[3]
        elif level == 4:
            return OR[4]
        else:
            return YL[4]

    def cream_shade(level):
        if level <= 0:
            return CR[0]
        elif level == 1:
            return CR[2]
        elif level == 2:
            return CR[3]
        elif level == 3:
            return CR[4]
        elif level == 4:
            return CR[5]
        else:
            return CR[6]

    def cloth_col(is_cr, level):
        return cream_shade(level) if is_cr else saffron_shade(level)

    # Five blunt pleats defined from back (idx 4) to front (idx 0)
    # Each tuple: (pleat_idx, top_poly, front_lip_pts, thickness)
    pleats = [
        (
            4,
            [(7.5, 3.0), (25.5, 1.0), (29.2, 3.2), (7.5, 4.2)],
            [(25.5, 1.0), (29.2, 3.2)],
            3,
        ),
        (
            3,
            [(7.5, 3.8), (29.5, 3.8), (27.2, 6.8), (7.5, 5.0)],
            [(29.5, 3.8), (27.2, 6.8)],
            4,
        ),
        (
            2,
            [(7.5, 4.8), (26.5, 6.8), (22.2, 9.0), (7.5, 6.0)],
            [(26.5, 6.8), (22.2, 9.0)],
            4,
        ),
        (
            1,
            [(7.5, 5.8), (21.5, 9.0), (15.2, 10.0), (7.5, 7.0)],
            [(21.5, 9.0), (15.2, 10.0)],
            4,
        ),
        (
            0,
            [(7.5, 6.8), (14.5, 10.0), (9.0, 10.0), (7.5, 8.2)],
            [(14.5, 10.0), (9.0, 10.0), (7.5, 8.2)],
            4,
        ),
    ]

    # Soft opaque contact shadow underneath the folded bolt fan
    for x in range(2, 30):
        if x < 9:
            y_sh = 11 if x < 5 else 11
            put(img, x, y_sh, SH[0])
            put(img, x, y_sh + 1, SH[1])
        elif x <= 15:
            put(img, x, 14, SH[0])
            put(img, x, 15, SH[1])
        elif x <= 21:
            put(img, x, 14, SH[1])
        elif x <= 26:
            put(img, x, 12 if x > 23 else 13, SH[1])
        else:
            put(img, x, 8 if x > 28 else 10, SH[1])

    # 1. Gathered butt end of the cloth bolt on the left of the indigo binding (x=1..4)
    for x in range(1, 5):
        d_tail = math.hypot(6.0 - x, 1.0) + 1.2
        is_cr = stripe_is_cream(d_tail, 0)
        y_top = 4 if x >= 2 else 5
        y_mid = 6
        y_bot = 10 if x >= 2 else 9
        for y in range(y_top, y_bot + 1):
            is_edge = (x == 1) or (y == y_top) or (y == y_bot)
            if is_edge:
                put(img, x, y, cloth_col(is_cr, 0))
            elif y <= y_mid:
                # Visible top plane of gathered bolt end
                put(img, x, y, cloth_col(is_cr, 4 if y == y_top + 1 else 3))
            else:
                # Front folded thickness of gathered bolt end
                lvl = 1 if y == y_mid + 2 else 2
                put(img, x, y, cloth_col(is_cr, lvl))

    # 2. Five spreading blunt pleats (drawn back-to-front so overlaps & front faces step cleanly)
    ox, oy = 6.5, 5.5
    for p_idx, top_poly, lip_pts, thick in pleats:
        # Collect top-plane mask for this pleat
        top_pixels = set()
        for y in range(1, 15):
            for x in range(8, 31):
                if point_in_poly(x + 0.3, y + 0.3, top_poly):
                    top_pixels.add((x, y))

        # Build blunt vertical front/end face dropping down from the outer blunt lip
        front_cols = {}
        for seg_i in range(len(lip_pts) - 1):
            x0, y0 = lip_pts[seg_i]
            x1, y1 = lip_pts[seg_i + 1]
            steps = max(1, int(max(abs(x1 - x0), abs(y1 - y0)) * 4))
            for s in range(steps + 1):
                t = s / steps
                lx = int(round(x0 + (x1 - x0) * t))
                ly = int(round(y0 + (y1 - y0) * t))
                if 8 <= lx <= 30:
                    if lx not in front_cols or ly > front_cols[lx]:
                        front_cols[lx] = ly

        # Also find min_y per x on top_pixels so outlines stay watertight
        col_top_min = {}
        col_top_max = {}
        for (tx, ty) in top_pixels:
            col_top_min[tx] = min(ty, col_top_min.get(tx, ty))
            col_top_max[tx] = max(ty, col_top_max.get(tx, ty))

        # Paint top plane of pleat
        for (x, y) in sorted(top_pixels):
            d = math.hypot(x - ox, (y - oy) * 1.65)
            is_cr = stripe_is_cream(d, p_idx)
            ymin = col_top_min[x]
            ymax = col_top_max[x]
            if (p_idx == 4 and y == ymin) or x == 30:
                put(img, x, y, cloth_col(is_cr, 0))
            elif y == ymin and p_idx < 4:
                # Deep accordion valley crease separating this pleat from the one behind it
                put(img, x, y, cloth_col(is_cr, 1 if x < 13 else 0))
            elif y == ymin + 1:
                # Raised pleat ridge catching top-left sun
                put(img, x, y, cloth_col(is_cr, 5 if x < 22 else 4))
            elif y == ymax:
                # Crisp blunt fold lip before turning down into the front face
                put(img, x, y, cloth_col(is_cr, 4))
            else:
                put(img, x, y, cloth_col(is_cr, 4 if p_idx >= 2 else 3))

        # Paint blunt vertical front/outer face showing thick folded cloth bolt layers
        x_min_f = min(front_cols.keys()) if front_cols else 99
        x_max_f = max(front_cols.keys()) if front_cols else -1
        for fx, y_lip in front_cols.items():
            d_lip = math.hypot(fx - ox, (y_lip - oy) * 1.65)
            is_cr = stripe_is_cream(d_lip, p_idx)
            # Re-affirm bright blunt top lip pixel
            if y_lip > 1:
                put(img, fx, y_lip, cloth_col(is_cr, 5 if fx < 20 else 4))
            for dy in range(1, thick + 1):
                fy = y_lip + dy
                if fy >= 15:
                    break
                is_bottom_edge = (dy == thick)
                is_side_step = (fx == x_max_f) or (p_idx == 0 and fx == x_min_f)
                if is_bottom_edge or is_side_step:
                    put(img, fx, fy, cloth_col(is_cr, 0))
                elif dy == 2:
                    # Horizontal inner fold crease of the doubled cloth bolt
                    put(img, fx, fy, cloth_col(is_cr, 1))
                elif dy == 1:
                    put(img, fx, fy, cloth_col(is_cr, 3 if fx < 20 else 2))
                else:
                    put(img, fx, fy, cloth_col(is_cr, 2 if fx < 20 else 1))

    # Crisp radiating accordion crease lines from indigo binding so all 5 pleats read sharply
    creases = [
        (8, 4, 27, 4),
        (8, 5, 25, 7),
        (8, 6, 20, 9),
        (8, 7, 14, 10),
    ]
    for cx0, cy0, cx1, cy1 in creases:
        steps = max(abs(cx1 - cx0), abs(cy1 - cy0))
        for s in range(1, steps):
            t = s / steps
            px = int(round(cx0 + (cx1 - cx0) * t))
            py = int(round(cy0 + (cy1 - cy0) * t))
            d = math.hypot(px - ox, (py - oy) * 1.65)
            is_cr = stripe_is_cream(d, 0)
            put(img, px, py, CR[0] if is_cr else OR[0])

    # 3. Narrow indigo binding cinching the gathered waist at x=5..8 (3/4 top + front wrap)
    for x in range(5, 9):
        y_top = 3
        y_front_start = 6
        y_bot = 11
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x == 5 or x == 8:
                if y in (4, 5) and x in (6, 7):
                    pass
                elif x in (5, 8) and 4 <= y <= 10:
                    put(img, x, y, NV[0] if y >= 9 or x == 8 else NV[1])
                    continue
                else:
                    put(img, x, y, NV[0])
                    continue

            if y < y_front_start:
                # Top plane of indigo cloth binding
                put(img, x, y, NV[5] if (y == 4 and x == 6) else NV[4])
            elif y == y_front_start:
                # Wrapped knot/fold highlight at the 3/4 turn
                put(img, x, y, NV[4] if x == 6 else NV[3])
            elif y <= 8:
                put(img, x, y, NV[3] if x == 6 else NV[2])
            else:
                put(img, x, y, NV[1])

    return img


# ==============================================================================
# SPRITE 3: fa-market-crooked-cucumber-tub (32x32)
# Four thick crooked cucumbers stand in a shallow whitewashed tub,
# their hooked green ends curling over the rim in different directions.
# ==============================================================================
def catmull_rom_point(p0, p1, p2, p3, t):
    t2 = t * t
    t3 = t2 * t
    x = 0.5 * (
        (2.0 * p1[0])
        + (-p0[0] + p2[0]) * t
        + (2.0 * p0[0] - 5.0 * p1[0] + 4.0 * p2[0] - p3[0]) * t2
        + (-p0[0] + 3.0 * p1[0] - 3.0 * p2[0] + p3[0]) * t3
    )
    y = 0.5 * (
        (2.0 * p1[1])
        + (-p0[1] + p2[1]) * t
        + (2.0 * p0[1] - 5.0 * p1[1] + 4.0 * p2[1] - p3[1]) * t2
        + (-p0[1] + 3.0 * p1[1] - 3.0 * p2[1] + p3[1]) * t3
    )
    return (x, y)


def rasterize_cucumber(ctrl_pts, radii, wart_phase=0):
    FO = PAL["foliage"]
    GR = PAL["green"]
    ST = PAL["straw"]

    ext_pts = [ctrl_pts[0]] + list(ctrl_pts) + [ctrl_pts[-1]]
    ext_rad = [radii[0]] + list(radii) + [radii[-1]]
    n_seg = len(ctrl_pts) - 1
    samples = []
    steps_per_seg = 24
    total_steps = n_seg * steps_per_seg

    for seg in range(n_seg):
        for s in range(steps_per_seg + (1 if seg == n_seg - 1 else 0)):
            lt = s / steps_per_seg
            gx, gy = catmull_rom_point(ext_pts[seg], ext_pts[seg + 1], ext_pts[seg + 2], ext_pts[seg + 3], lt)
            r = ext_rad[seg + 1] * (1.0 - lt) + ext_rad[seg + 2] * lt
            t_norm = (seg * steps_per_seg + s) / max(1, total_steps)
            samples.append([gx, gy, r, 0.0, 0.0, t_norm])

    for i in range(len(samples)):
        i0 = max(0, i - 1)
        i1 = min(len(samples) - 1, i + 1)
        tx = samples[i1][0] - samples[i0][0]
        ty = samples[i1][1] - samples[i0][1]
        tl = math.hypot(tx, ty) + 1e-9
        samples[i][3] = tx / tl
        samples[i][4] = ty / tl

    fill_info = {}
    for y in range(32):
        for x in range(32):
            px, py = x + 0.5, y + 0.5
            best_ratio = 999.0
            best_s = None
            for smp in samples:
                d = math.hypot(px - smp[0], py - smp[1])
                ratio = d / smp[2]
                if ratio < best_ratio:
                    best_ratio = ratio
                    best_s = smp
            if best_ratio <= 1.0 and best_s is not None:
                fill_info[(x, y)] = (best_ratio, best_s)

    pixels = {}
    # 1. Shade thick bumpy cucumber interior
    for (x, y), (ratio, smp) in fill_info.items():
        cx, cy, r, tx, ty, t_norm = smp
        dx = (x + 0.5 - cx) / max(0.5, r)
        dy = (y + 0.5 - cy) / max(0.5, r)
        dz = math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx + dy * dy)))

        # Top-left directional light + subtle longitudinal cucumber rib fluting
        nx_perp = -ty
        ny_perp = tx
        across = dx * nx_perp + dy * ny_perp
        rib = 0.12 * math.cos(across * 4.5)
        light = (-0.58 * dx - 0.62 * dy + 0.52 * dz) + rib

        # Dry pale blossom nub right at the hooked cucumber tip
        if t_norm > 0.94 and ratio < 0.65:
            col = ST[4] if light > 0.1 else FO[5]
        else:
            if light > 0.50:
                col = FO[5]
            elif light > 0.22:
                col = FO[4] if ((x + y + wart_phase) % 4 != 0) else GR[3]
            elif light > -0.08:
                col = FO[3]
            elif light > -0.35:
                col = FO[2]
            else:
                col = FO[1]

            # Characteristic prickly cucumber wart highlights on the lit side
            if 0.12 < t_norm < 0.90 and light > 0.34:
                if (x * 3 + y * 5 + wart_phase) % 7 == 0:
                    col = FO[6]
                elif (x * 5 + y * 3 + wart_phase) % 9 == 0:
                    col = GR[4]

        pixels[(x, y)] = (col, t_norm)

    # 2. Clean 1px 4-neighbor outer outline in darkest foliage shade (FO[0])
    for (x, y), (_, smp) in list(fill_info.items()):
        t_norm = smp[5]
        for ox, oy in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if 0 <= ox < 32 and 0 <= oy < 32 and (ox, oy) not in fill_info:
                if (ox, oy) not in pixels or t_norm > pixels[(ox, oy)][1]:
                    pixels[(ox, oy)] = (FO[0], t_norm)

    return pixels


def build_crooked_cucumber_tub():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["white"]
    CR = PAL["cream"]
    STN = PAL["stone"]
    IB = PAL["ibushi"]
    FO = PAL["foliage"]
    SL = PAL["soil"]
    SH = PAL["asphalt"]

    cx, cy_rim = 15.5, 18.0
    rx_out, ry_out = 11.0, 4.0
    rx_in, ry_in = 9.0, 2.7
    cy_bot, rx_bot, ry_bot = 25.0, 9.8, 3.2

    # 1. Soft opaque contact shadow under the shallow tub
    for y in range(25, 31):
        for x in range(4, 28):
            nx = (x - cx) / 11.2
            ny = (y - 27.6) / 2.6
            d = nx * nx + ny * ny
            if d <= 1.0:
                put(img, x, y, SH[0] if d < 0.58 else SH[1])

    # 2. Tub back rim & shallow whitewashed interior back wall + dark packed interior
    for y in range(int(cy_rim - ry_out - 1), int(cy_rim + ry_out + 1)):
        for x in range(int(cx - rx_out - 1), int(cx + rx_out + 2)):
            dx_o = (x - cx) / rx_out
            dy_o = (y - cy_rim) / ry_out
            d_out = dx_o * dx_o + dy_o * dy_o
            if d_out <= 1.05:
                dx_i = (x - cx) / rx_in
                dy_i = (y - cy_rim) / ry_in
                d_in = dx_i * dx_i + dy_i * dy_i
                if d_in > 1.0:
                    # 2px thick whitewashed wooden rim (back & sides)
                    if d_out > 0.86:
                        put(img, x, y, W[0])
                    else:
                        put(img, x, y, W[5] if dx_o < 0.1 else W[4])
                else:
                    # Inside shallow tub: upper back inner stave wall -> shaded bottom
                    if dy_i < -0.35:
                        put(img, x, y, W[2] if dx_i > 0 else W[1])
                    elif dy_i < 0.05:
                        put(img, x, y, SL[1])
                    else:
                        put(img, x, y, FO[0] if (x + y) % 2 == 0 else SL[0])

    # 3. Four thick crooked cucumbers curling over the rim in 4 different directions
    # C1 (Back-Left): rises tall and hooks LEFT / DOWN-LEFT over back-left rim
    c1 = rasterize_cucumber(
        [(12.2, 17.6), (11.4, 11.5), (9.5, 5.5), (5.6, 4.0), (3.4, 6.2), (3.6, 9.2)],
        [1.9, 2.1, 2.0, 1.7, 1.4, 1.1],
        wart_phase=1,
    )
    # C2 (Back-Right): leans across right-back rim and hooks RIGHT / UP-RIGHT
    c2 = rasterize_cucumber(
        [(18.6, 17.4), (20.8, 12.2), (24.4, 9.2), (27.6, 8.2), (28.2, 5.4), (26.4, 3.5)],
        [1.9, 2.1, 1.9, 1.7, 1.4, 1.1],
        wart_phase=4,
    )
    # C3 (Front-Left): rises from front-left interior, drapes OVER front-left rim & curls DOWN-LEFT
    c3 = rasterize_cucumber(
        [(9.6, 19.2), (8.2, 15.0), (4.8, 15.4), (3.2, 18.4), (3.8, 21.6), (6.0, 22.8)],
        [1.9, 2.0, 1.9, 1.7, 1.4, 1.1],
        wart_phase=2,
    )
    # C4 (Front-Right): rises from front-right interior, drapes FORWARD-RIGHT over front rim
    c4 = rasterize_cucumber(
        [(16.2, 19.4), (16.2, 14.8), (19.2, 15.6), (21.8, 19.2), (22.0, 22.8), (19.6, 24.4)],
        [1.9, 2.0, 1.9, 1.7, 1.4, 1.1],
        wart_phase=6,
    )

    def blit_cucumber(c_pixels, t_min=0.0, t_max=1.0):
        for (px, py), (col, tn) in c_pixels.items():
            if t_min <= tn <= t_max:
                put(img, px, py, col)

    # Draw back-row cucumbers completely, then front-row bases inside the tub
    blit_cucumber(c1)
    blit_cucumber(c2)
    blit_cucumber(c3, 0.0, 1.0)
    blit_cucumber(c4, 0.0, 1.0)

    # 4. Shallow whitewashed wooden tub front wall & front rim (occludes cucumber bases inside tub)
    stave_seams = {8, 12, 16, 20, 23}
    tub_front_mask = set()

    for x in range(int(cx - rx_out), int(cx + rx_out) + 1):
        dx_o = (x - cx) / rx_out
        if abs(dx_o) > 1.0:
            continue
        y_rim_outer = int(round(cy_rim + ry_out * math.sqrt(max(0.0, 1.0 - dx_o * dx_o))))

        if abs(x - cx) <= rx_in:
            dx_i = (x - cx) / rx_in
            y_rim_inner = int(round(cy_rim + ry_in * math.sqrt(max(0.0, 1.0 - dx_i * dx_i))))
        else:
            y_rim_inner = int(round(cy_rim))

        # Tapered bottom curve of shallow tub
        x_clamped = max(cx - rx_bot, min(cx + rx_bot, float(x)))
        dx_b = (x_clamped - cx) / rx_bot
        y_bot = int(round(cy_bot + ry_bot * math.sqrt(max(0.0, 1.0 - dx_b * dx_b))))

        # Slight upward curve at extreme left/right tapering walls
        if abs(x - cx) > rx_bot:
            y_bot = min(y_bot, y_rim_outer + 3)

        is_side_edge = (x <= int(cx - rx_out) + 1 and abs(dx_o) > 0.92) or (
            x >= int(cx + rx_out) - 1 and abs(dx_o) > 0.92
        )

        # Front 2px thick whitewashed wooden rim
        for y in range(y_rim_inner, y_rim_outer + 1):
            tub_front_mask.add((x, y))
            if y == y_rim_inner and abs(x - cx) < rx_in - 0.5:
                put(img, x, y, W[1] if dx_o > 0.3 else W[2])
            elif is_side_edge:
                put(img, x, y, W[0])
            elif y == y_rim_outer:
                put(img, x, y, W[3] if dx_o < 0.2 else W[2])
            else:
                put(img, x, y, W[6] if dx_o < 0.05 else (W[5] if dx_o < 0.55 else W[4]))

        # Shallow front whitewashed stave wall + weathered iron hoop band
        y_hoop = int(round((y_rim_outer + y_bot) * 0.54))
        for y in range(y_rim_outer + 1, y_bot + 1):
            tub_front_mask.add((x, y))
            if y == y_bot or abs(x - cx) >= rx_bot + 0.3:
                put(img, x, y, STN[1] if y == y_bot and dx_o > 0 else W[0])
            elif y == y_hoop:
                # Subtle dark iron/wood hoop around the shallow whitewashed tub
                if dx_o < -0.25:
                    put(img, x, y, IB[4])
                elif dx_o < 0.35:
                    put(img, x, y, IB[3])
                else:
                    put(img, x, y, IB[1])
            else:
                # Whitewashed vertical wooden staves (chalky white + warm cream wood undertone)
                if x in stave_seams:
                    col = W[1] if dx_o > 0.1 else W[2]
                elif (x - 1) in stave_seams and dx_o < 0.35:
                    col = W[6]
                else:
                    if dx_o < -0.35:
                        col = W[5] if (x + y) % 5 != 0 else CR[6]
                    elif dx_o < 0.15:
                        col = W[5] if y < y_hoop else CR[5]
                    elif dx_o < 0.55:
                        col = W[4] if (x + y) % 4 != 0 else W[3]
                    else:
                        col = W[2] if y < y_hoop else W[1]
                put(img, x, y, col)

    # 5. Cast shadows on the whitewashed tub wall under C3 & C4's overhanging hooked ends,
    #    followed by compositing the overhanging arches of C3 and C4 over the front rim!
    for c_over, split_t in ((c3, 0.22), (c4, 0.22)):
        for (px, py), (_, tn) in c_over.items():
            if tn >= split_t + 0.10:
                for sx, sy in ((px + 1, py + 1), (px + 1, py + 2)):
                    if (sx, sy) in tub_front_mask:
                        cur = img.getpixel((sx, sy))
                        if cur not in (W[0], STN[1], IB[1]):
                            put(img, sx, sy, W[1] if sx > 15 else W[2])

    blit_cucumber(c3, 0.22, 1.0)
    blit_cucumber(c4, 0.22, 1.0)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-pitcher-nest", (32, 32), build_pitcher_nest()),
        ("fa-market-saffron-cloth-fan", (32, 16), build_saffron_cloth_fan()),
        ("fa-market-crooked-cucumber-tub", (32, 32), build_crooked_cucumber_tub()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()