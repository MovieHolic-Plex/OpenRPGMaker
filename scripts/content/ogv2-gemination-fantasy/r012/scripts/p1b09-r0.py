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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for ramp in PAL.values()
    for c in ramp
}


def put_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h and col is not None:
        img.putpixel((x, y), col)


def commit_layer(img, mask, color_grid, outline_col):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                img.putpixel((x, y), outline_col)
            else:
                img.putpixel((x, y), color_grid[y][x])


def draw_shadow_ellipse(img, cx, cy, rx, ry):
    w, h = img.size
    c_core = PAL["asphalt"][0]
    c_soft = PAL["asphalt"][1]
    for y in range(h):
        for x in range(w):
            dx = (x + 0.5 - cx) / rx
            dy = (y + 0.5 - cy) / ry
            d2 = dx * dx + dy * dy
            if d2 <= 0.62:
                img.putpixel((x, y), c_core)
            elif d2 <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    img.putpixel((x, y), c_soft)


def dist_to_segment(px, py, x0, y0, x1, y1, y_scale=1.0):
    vx = x1 - x0
    vy = (y1 - y0) * y_scale
    wx = px - x0
    wy = (py - y0) * y_scale
    l2 = vx * vx + vy * vy
    if l2 <= 1e-9:
        return math.hypot(wx, wy), 0.0
    t = max(0.0, min(1.0, (wx * vx + wy * vy) / l2))
    proj_x = vx * t
    proj_y = vy * t
    return math.hypot(wx - proj_x, wy - proj_y), t


# ---------------------------------------------------------------------------
# SPRITE 1: fa-market-clay-bells (32x32)
# ---------------------------------------------------------------------------
def build_clay_bells():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(101)
    aka = PAL["aka"]

    # Soft contact shadows beneath the upright stack and lying pot
    draw_shadow_ellipse(img, 10.4, 28.0, 6.4, 2.5)
    draw_shadow_ellipse(img, 23.4, 28.0, 6.6, 2.5)

    def render_upright_pot(cx, top_y, bot_y, rim_rx, rim_ry, waist_rx, base_rx, base_ry):
        mask = [[False] * w for _ in range(h)]
        grid = [[aka[4]] * w for _ in range(h)]
        collar_h = 2.0

        # Sample cross-sections along vertical pot axis for bell-flared silhouette
        slices = []
        steps = 120
        for i in range(steps + 1):
            t = i / steps
            cy_s = top_y + t * (bot_y - top_y)
            dy_top = cy_s - top_y
            if dy_top <= collar_h:
                u = dy_top / collar_h
                rx_s = rim_rx - 0.35 * (u * u)
                ry_s = rim_ry - 0.25 * u
                in_collar = True
            else:
                v = (cy_s - (top_y + collar_h)) / max(0.1, (bot_y - (top_y + collar_h)))
                # Subtle bell curve tapering toward foot
                curve = (1.0 - v) ** 0.82
                rx_s = base_rx + (waist_rx - base_rx) * curve
                ry_s = base_ry + (rim_ry * 0.78 - base_ry) * curve
                in_collar = False
            slices.append((t, cy_s, rx_s, ry_s, in_collar, dy_top))

        for y in range(h):
            py = y + 0.5
            for x in range(w):
                px = x + 0.5
                best = None
                for t, cy_s, rx_s, ry_s, in_collar, dy_top in slices:
                    dx = (px - cx) / rx_s
                    dy = (py - cy_s) / ry_s
                    if dx * dx + dy * dy <= 1.0:
                        # Keep front-most / lowest matching slice for body surface
                        if best is None or t > best[0]:
                            best = (t, cy_s, rx_s, ry_s, in_collar, dy_top, dx, dy)
                if best is None:
                    continue

                mask[y][x] = True
                t, cy_s, rx_s, ry_s, in_collar, dy_top, nx, ny = best

                # Cylindrical top-left lighting
                if nx < -0.68:
                    idx = 4
                elif nx < -0.22:
                    idx = 6 if in_collar else 5
                elif nx < 0.20:
                    idx = 5 if in_collar else 4
                elif nx < 0.56:
                    idx = 3
                else:
                    idx = 2

                # Undercut shadow right beneath the flared bell collar
                front_rim_y = top_y + collar_h + (rim_ry - 0.25) * math.sqrt(max(0.0, 1.0 - min(1.0, (px - cx) / rim_rx) ** 2))
                if not in_collar and py <= front_rim_y + 1.35:
                    idx = max(1, idx - 2)
                elif in_collar and py >= front_rim_y - 0.75 and ny > 0.1:
                    idx = min(6, idx + 1)

                # Subtle wheel-thrown clay texture
                if rng.random() < 0.14 and not in_collar and 2 <= idx <= 5:
                    idx += -1 if ((x + y) % 2 == 0) else 0
                grid[y][x] = aka[max(1, min(7, idx))]

        # Top plane (rim + dark opening)
        inner_rx = rim_rx - 2.0
        inner_ry = rim_ry - 1.15
        for y in range(h):
            py = y + 0.5
            for x in range(w):
                px = x + 0.5
                odx = (px - cx) / rim_rx
                ody = (py - top_y) / rim_ry
                if odx * odx + ody * ody <= 1.0:
                    mask[y][x] = True
                    idx_in_dx = (px - cx) / inner_rx
                    idx_in_dy = (py - (top_y + 0.15)) / inner_ry
                    r_in2 = idx_in_dx * idx_in_dx + idx_in_dy * idx_in_dy
                    if r_in2 <= 1.0:
                        # Wide dark terracotta opening shaded inside from top-left overhang
                        light_dot = idx_in_dx * 0.65 + idx_in_dy * 0.75
                        if r_in2 < 0.22:
                            c_in = aka[0]
                        elif light_dot < -0.15:
                            c_in = aka[0]
                        elif light_dot < 0.28:
                            c_in = aka[1]
                        elif light_dot < 0.62:
                            c_in = aka[2]
                        else:
                            c_in = aka[3]
                        grid[y][x] = c_in
                    else:
                        # Flat/rolled flared terracotta rim
                        rim_light = -odx * 0.7 - ody * 0.7
                        if rim_light > 0.55:
                            c_rim = aka[7]
                        elif rim_light > 0.15:
                            c_rim = aka[6]
                        elif rim_light > -0.30:
                            c_rim = aka[5]
                        else:
                            c_rim = aka[4]
                        grid[y][x] = c_rim

        commit_layer(img, mask, grid, aka[0])

    def redraw_front_rim_overlap(cx, top_y, rim_rx, rim_ry):
        # Wraps the front lip of a lower pot around the nested pot above it
        inner_rx = rim_rx - 2.0
        inner_ry = rim_ry - 1.15
        for y in range(h):
            py = y + 0.5
            if py < top_y + 0.5:
                continue
            for x in range(w):
                px = x + 0.5
                odx = (px - cx) / rim_rx
                ody = (py - top_y) / rim_ry
                r_out2 = odx * odx + ody * ody
                idx_dx = (px - cx) / inner_rx
                idx_dy = (py - (top_y + 0.15)) / inner_ry
                r_in2 = idx_dx * idx_dx + idx_dy * idx_dy
                if r_in2 >= 0.78 and r_out2 <= 1.12 and ody > 0.28:
                    if r_in2 < 1.0:
                        put_px(img, x, y, aka[1] if odx < 0.2 else aka[0])
                    elif r_out2 > 0.92:
                        put_px(img, x, y, aka[1] if odx > 0.35 else aka[2])
                    else:
                        if odx < -0.25:
                            put_px(img, x, y, aka[6])
                        elif odx < 0.25:
                            put_px(img, x, y, aka[5])
                        else:
                            put_px(img, x, y, aka[4])

    # Upright stepped stack of 3 flared terracotta pots (cx = 9.8)
    cx_stack = 9.8
    # Pot 1 (Bottom)
    render_upright_pot(cx_stack, top_y=19.2, bot_y=27.2, rim_rx=7.6, rim_ry=3.3, waist_rx=6.1, base_rx=4.5, base_ry=2.1)
    # Pot 2 (Middle, nested into Pot 1)
    render_upright_pot(cx_stack, top_y=12.8, bot_y=20.8, rim_rx=7.6, rim_ry=3.3, waist_rx=6.0, base_rx=5.0, base_ry=2.2)
    redraw_front_rim_overlap(cx_stack, top_y=19.2, rim_rx=7.6, rim_ry=3.3)
    # Pot 3 (Top, nested into Pot 2, showing wide dark opening on top)
    render_upright_pot(cx_stack, top_y=6.2, bot_y=14.4, rim_rx=7.6, rim_ry=3.8, waist_rx=6.0, base_rx=5.0, base_ry=2.2)
    redraw_front_rim_overlap(cx_stack, top_y=12.8, rim_rx=7.6, rim_ry=3.3)

    # Matching flared pot lying mouth-forward beside the base
    bx, by = 21.6, 17.5
    fx, fy = 23.3, 23.6
    mask_l = [[False] * w for _ in range(h)]
    grid_l = [[aka[4]] * w for _ in range(h)]

    steps_l = 120
    slices_l = []
    for i in range(steps_l + 1):
        s = i / steps_l
        cx_s = bx + s * (fx - bx)
        cy_s = by + s * (fy - by)
        if s < 0.74:
            u = s / 0.74
            flare = u ** 1.15
            rx_s = 3.7 + 1.5 * flare
            ry_s = 2.8 + 1.2 * flare
            is_lip = False
        else:
            u = (s - 0.74) / 0.26
            rx_s = 5.2 + 1.15 * math.sin(u * math.pi * 0.5)
            ry_s = 4.0 + 0.95 * math.sin(u * math.pi * 0.5)
            is_lip = True
        slices_l.append((s, cx_s, cy_s, rx_s, ry_s, is_lip))

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            best = None
            for s, cx_s, cy_s, rx_s, ry_s, is_lip in slices_l:
                dx = (px - cx_s) / rx_s
                dy = (py - cy_s) / ry_s
                if dx * dx + dy * dy <= 1.0:
                    if best is None or s > best[0]:
                        best = (s, cx_s, cy_s, rx_s, ry_s, is_lip, dx, dy)
            if best is None:
                continue
            mask_l[y][x] = True
            s, cx_s, cy_s, rx_s, ry_s, is_lip, nx, ny = best

            # Top-left lighting across the curved top & side of lying pot
            n_light = -nx * 0.62 - ny * 0.78
            if n_light > 0.52:
                idx = 6
            elif n_light > 0.15:
                idx = 5
            elif n_light > -0.25:
                idx = 4
            elif n_light > -0.60:
                idx = 3
            else:
                idx = 2

            # Crease behind flared collar & bright collar highlight
            if 0.62 <= s < 0.74:
                idx = max(1, idx - 1)
            elif is_lip and n_light > 0.35:
                idx = min(7, idx + 1)
            elif s < 0.12 and n_light > 0.1:
                idx = min(6, idx + 1)

            grid_l[y][x] = aka[idx]

    # Forward-facing flared rim & hollow dark mouth opening
    m_rx, m_ry = 6.35, 4.95
    in_rx, in_ry = 4.55, 3.55
    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            odx = (px - fx) / m_rx
            ody = (py - fy) / m_ry
            if odx * odx + ody * ody <= 1.0:
                mask_l[y][x] = True
                idx_dx = (px - fx) / in_rx
                idx_dy = (py - (fy + 0.15)) / in_ry
                r_in2 = idx_dx * idx_dx + idx_dy * idx_dy
                if r_in2 <= 1.0:
                    # Deep hollow interior receding toward back-top-left
                    pit_dx = (px - (fx - 0.75)) / (in_rx * 0.52)
                    pit_dy = (py - (fy - 0.65)) / (in_ry * 0.52)
                    if pit_dx * pit_dx + pit_dy * pit_dy <= 0.55:
                        grid_l[y][x] = aka[0]
                    else:
                        wall_light = idx_dx * 0.65 + idx_dy * 0.75
                        if wall_light < -0.10:
                            grid_l[y][x] = aka[0]
                        elif wall_light < 0.25:
                            grid_l[y][x] = aka[1]
                        elif wall_light < 0.58:
                            grid_l[y][x] = aka[2]
                        else:
                            grid_l[y][x] = aka[3]
                else:
                    rim_light = -odx * 0.68 - ody * 0.72
                    if rim_light > 0.58:
                        grid_l[y][x] = aka[7]
                    elif rim_light > 0.18:
                        grid_l[y][x] = aka[6]
                    elif rim_light > -0.25:
                        grid_l[y][x] = aka[5]
                    elif rim_light > -0.62:
                        grid_l[y][x] = aka[4]
                    else:
                        grid_l[y][x] = aka[3]

    commit_layer(img, mask_l, grid_l, aka[0])
    return img


# ---------------------------------------------------------------------------
# SPRITE 2: fa-market-butter-churn (32x32)
# ---------------------------------------------------------------------------
def build_butter_churn():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(202)
    cream = PAL["cream"]
    wood = PAL["wood"]
    steel = PAL["steel"]

    cx = 15.5
    # Ground contact shadow
    draw_shadow_ellipse(img, 16.0, 27.6, 11.2, 3.2)

    # 1. Broad moulded cream foot (y ~ 22..29)
    foot_mask = [[False] * w for _ in range(h)]
    foot_grid = [[cream[3]] * w for _ in range(h)]
    f_top_y, f_bot_y = 24.8, 26.4
    f_top_rx, f_top_ry = 10.3, 3.1
    f_bot_rx, f_bot_ry = 10.7, 3.3

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            # Check vertical skirt between f_top_y and f_bot_y
            in_skirt = False
            best_nx = 0.0
            for i in range(25):
                u = i / 24.0
                cy_s = f_top_y + u * (f_bot_y - f_top_y)
                rx_s = f_top_rx + u * (f_bot_rx - f_top_rx)
                ry_s = f_top_ry + u * (f_bot_ry - f_top_ry)
                dx = (px - cx) / rx_s
                dy = (py - cy_s) / ry_s
                if dx * dx + dy * dy <= 1.0:
                    in_skirt = True
                    best_nx = dx
            if not in_skirt:
                continue

            foot_mask[y][x] = True
            tdx = (px - cx) / f_top_rx
            tdy = (py - f_top_y) / f_top_ry
            if tdx * tdx + tdy * tdy <= 1.0:
                # Visible 3/4 top ledge of the broad foot
                l_val = -tdx * 0.72 - tdy * 0.55
                if l_val > 0.42:
                    foot_grid[y][x] = cream[6]
                elif l_val > 0.05:
                    foot_grid[y][x] = cream[5]
                elif l_val > -0.35:
                    foot_grid[y][x] = cream[4]
                else:
                    foot_grid[y][x] = cream[2]
            else:
                # Front skirt face of the broad foot
                if best_nx < -0.35:
                    foot_grid[y][x] = cream[4]
                elif best_nx < 0.15:
                    foot_grid[y][x] = cream[3]
                elif best_nx < 0.55:
                    foot_grid[y][x] = cream[2]
                else:
                    foot_grid[y][x] = cream[1]

    commit_layer(img, foot_mask, foot_grid, cream[0])

    # 2. Tapered cream-colored stave barrel (rx=8.4 at bottom -> rx=6.4 at top)
    b_top_y, b_bot_y = 11.2, 24.6
    b_top_rx, b_top_ry = 6.4, 2.3
    b_bot_rx, b_bot_ry = 8.4, 2.7

    barrel_mask = [[False] * w for _ in range(h)]
    barrel_grid = [[cream[4]] * w for _ in range(h)]
    pixel_meta = {}

    stave_angles = (-1.02, -0.44, 0.16, 0.76)
    steps_b = 140
    slices_b = []
    for i in range(steps_b + 1):
        t = i / steps_b
        cy_s = b_top_y + t * (b_bot_y - b_top_y)
        rx_s = b_top_rx + t * (b_bot_rx - b_top_rx)
        ry_s = b_top_ry + t * (b_bot_ry - b_top_ry)
        slices_b.append((t, cy_s, rx_s, ry_s))

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            best = None
            for t, cy_s, rx_s, ry_s in slices_b:
                dx = (px - cx) / rx_s
                dy = (py - cy_s) / ry_s
                if dx * dx + dy * dy <= 1.0 and dy >= -0.15:
                    if best is None or t > best[0]:
                        best = (t, cy_s, rx_s, ry_s, dx, dy)
            if best is None:
                continue

            barrel_mask[y][x] = True
            t, cy_s, rx_s, ry_s, nx, ny = best
            theta = math.asin(max(-1.0, min(1.0, nx)))
            pixel_meta[(x, y)] = (t, nx, ny, theta, rx_s)

            # Base stave illumination (light from top-left)
            if nx < -0.74:
                idx = 4
            elif nx < -0.24:
                idx = 5
            elif nx < 0.18:
                idx = 4
            elif nx < 0.54:
                idx = 3
            else:
                idx = 2

            # Subtle highlight near upper-left staves
            if -0.60 <= nx <= -0.28 and 0.14 <= t <= 0.60 and rng.random() < 0.45:
                idx = 6

            # Vertical tapered stave seams
            on_seam = False
            just_right_of_seam = False
            for sa in stave_angles:
                arc_dist = (theta - sa) * rx_s
                if abs(arc_dist) < 0.44:
                    on_seam = True
                elif 0.44 <= arc_dist < 1.05:
                    just_right_of_seam = True

            if on_seam:
                idx = max(1, idx - 1)
            elif just_right_of_seam and nx < 0.15:
                idx = min(6, idx + 1)

            # Overhang shadow directly beneath round lid
            if t < 0.11:
                idx = max(1, idx - 2)

            barrel_grid[y][x] = cream[idx]

    commit_layer(img, barrel_mask, barrel_grid, cream[0])

    # Crisp dark seating crease where barrel bottom meets the broad foot ledge
    for x in range(w):
        px = x + 0.5
        dx = (px - cx) / (b_bot_rx + 0.25)
        if abs(dx) <= 1.0:
            y_crease = int(round(b_bot_y + b_bot_ry * math.sqrt(1.0 - dx * dx)))
            if 0 <= y_crease < h:
                put_px(img, x, y_crease, cream[0] if dx > 0.25 else cream[1])

    # 3. Two dark wrought-iron hoops across the front
    def draw_iron_hoop(t_mid, t_half, rivet_nx):
        t0 = t_mid - t_half
        t1 = t_mid + t_half
        for y in range(h):
            py = y + 0.5
            for x in range(w):
                px = x + 0.5
                best = None
                for i in range(28):
                    t = t0 + (i / 27.0) * (t1 - t0)
                    cy_s = b_top_y + t * (b_bot_y - b_top_y)
                    rx_s = (b_top_rx + t * (b_bot_rx - b_top_rx)) + 0.45
                    ry_s = (b_top_ry + t * (b_bot_ry - b_top_ry)) + 0.15
                    dx = (px - cx) / rx_s
                    if abs(dx) > 1.0:
                        continue
                    y_front = cy_s + ry_s * math.sqrt(max(0.0, 1.0 - dx * dx))
                    if abs(py - y_front) <= 0.65:
                        u_band = (t - t0) / (t1 - t0)
                        best = (u_band, dx)
                if best is None:
                    continue
                u_band, nx = best
                if abs(nx) > 0.86 or u_band > 0.78:
                    col = steel[0]
                elif abs(nx - rivet_nx) < 0.09 and 0.20 <= u_band <= 0.65:
                    col = steel[4]
                elif nx < -0.58:
                    col = steel[2]
                elif nx < -0.18:
                    col = steel[3] if u_band < 0.42 else steel[2]
                elif nx < 0.32:
                    col = steel[2] if u_band < 0.36 else steel[1]
                else:
                    col = steel[1] if u_band < 0.45 else steel[0]
                put_px(img, x, y, col)

    draw_iron_hoop(t_mid=0.31, t_half=0.075, rivet_nx=-0.34)
    draw_iron_hoop(t_mid=0.73, t_half=0.075, rivet_nx=-0.28)

    # 4. Round cream lid (3/4 top plane clearly visible, y ~ 7..15)
    lid_cy = 11.0
    lid_rx, lid_ry = 7.3, 3.8
    lid_mask = [[False] * w for _ in range(h)]
    lid_grid = [[cream[5]] * w for _ in range(h)]

    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            # Front 1px lip thickness + top ellipse
            tdx = (px - cx) / lid_rx
            tdy = (py - lid_cy) / lid_ry
            in_top = (tdx * tdx + tdy * tdy <= 1.0)
            ldy = (py - (lid_cy + 1.0)) / lid_ry
            in_lip = (tdx * tdx + ldy * ldy <= 1.0 and py > lid_cy)
            if not (in_top or in_lip):
                continue

            lid_mask[y][x] = True
            if not in_top:
                # Front edge thickness of lid
                if tdx < -0.25:
                    lid_grid[y][x] = cream[4]
                elif tdx < 0.30:
                    lid_grid[y][x] = cream[3]
                else:
                    lid_grid[y][x] = cream[1]
            else:
                r2 = tdx * tdx + tdy * tdy
                if r2 >= 0.46:
                    # Raised outer rim of round lid
                    rim_l = -tdx * 0.7 - tdy * 0.7
                    if rim_l > 0.48:
                        c = cream[6]
                    elif rim_l > -0.10:
                        c = cream[5]
                    elif rim_l > -0.55:
                        c = cream[4]
                    else:
                        c = cream[3]
                else:
                    # Sunken splash-dish recess (concave shading)
                    dish_l = tdx * 0.65 + tdy * 0.65
                    if dish_l < -0.18:
                        c = cream[2]
                    elif dish_l < 0.16:
                        c = cream[3]
                    elif dish_l < 0.42:
                        c = cream[4]
                    else:
                        c = cream[5]

                # Cast shadow from the upright dasher toward bottom-right of lid
                if px >= cx + 0.5 and 0.0 <= (py - lid_cy) <= 2.4 and (px - cx) <= 4.8:
                    c = cream[2] if (px - cx) > 2.8 else cream[1]
                lid_grid[y][x] = c

    commit_layer(img, lid_mask, lid_grid, cream[0])

    # 5. Wooden guide boss on lid center + thick upright dasher (y = 1..12)
    boss_rx, boss_ry = 2.7, 1.55
    for y in range(h):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            bdx = (px - cx) / boss_rx
            bdy = (py - lid_cy) / boss_ry
            r2 = bdx * bdx + bdy * bdy
            if r2 <= 1.0:
                if r2 > 0.62:
                    put_px(img, x, y, wood[0])
                elif r2 < 0.24:
                    put_px(img, x, y, wood[0])
                else:
                    put_px(img, x, y, wood[5] if bdx < -0.1 else (wood[4] if bdx < 0.35 else wood[2]))

    # Thick upright wooden dasher pole (4px wide x=14..17, capped at y=1..3)
    for y in range(3, 12):
        if y == 11:
            put_px(img, 14, y, wood[0])
            put_px(img, 15, y, wood[4])
            put_px(img, 16, y, wood[2])
            put_px(img, 17, y, wood[0])
        else:
            put_px(img, 14, y, wood[0])
            put_px(img, 15, y, wood[6] if y in (4, 5) else wood[5])
            put_px(img, 16, y, wood[3] if y < 9 else wood[2])
            put_px(img, 17, y, wood[0])

    # Turned 3/4 top grip cap of upright dasher (y=1..3)
    for x in (14, 15, 16, 17):
        put_px(img, x, 1, wood[0])
    put_px(img, 13, 2, wood[0])
    put_px(img, 14, 2, wood[6])
    put_px(img, 15, 2, wood[6])
    put_px(img, 16, 2, wood[5])
    put_px(img, 17, 2, wood[3])
    put_px(img, 18, 2, wood[0])

    put_px(img, 13, 3, wood[0])
    put_px(img, 14, 3, wood[4])
    put_px(img, 15, 3, wood[5])
    put_px(img, 16, 3, wood[3])
    put_px(img, 17, 3, wood[2])
    put_px(img, 18, 3, wood[0])

    return img


# ---------------------------------------------------------------------------
# SPRITE 3: fa-market-hat-tree (32x48)
# ---------------------------------------------------------------------------
def build_hat_tree():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    rng = random.Random(303)
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    aka = PAL["aka"]

    hub_x, hub_y = 15.5, 39.6
    arms = [
        (hub_x, hub_y - 0.3, 5.8, 36.2),   # Back-left arm
        (hub_x, hub_y - 0.3, 25.2, 36.2),  # Back-right arm
        (hub_x, hub_y + 0.3, 4.8, 43.2),   # Front-left arm
        (hub_x, hub_y + 0.3, 26.2, 43.2),  # Front-right arm
    ]

    # 1. Contact shadow under cross-shaped foot
    for y in range(35, 48):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            min_d = 99.0
            for ax0, ay0, ax1, ay1 in arms:
                d, _ = dist_to_segment(px, py - 2.2, ax0, ay0, ax1, ay1, y_scale=1.35)
                if d < min_d:
                    min_d = d
            if min_d <= 1.75:
                put_px(img, x, y, PAL["asphalt"][0])
            elif min_d <= 2.55:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, PAL["asphalt"][1])

    # 2. Cross-shaped wooden foot (3/4 perspective top planes + 2px extruded vertical sides)
    top_foot = [[False] * w for _ in range(h)]
    arm_owner = [[-1] * w for _ in range(h)]

    for y in range(33, 47):
        py = y + 0.5
        for x in range(w):
            px = x + 0.5
            hdx = (px - hub_x) / 3.0
            hdy = (py - hub_y) / 2.0
            if hdx * hdx + hdy * hdy <= 1.0:
                top_foot[y][x] = True
                arm_owner[y][x] = 4
            best_d = 99.0
            best_idx = -1
            for idx_a, (ax0, ay0, ax1, ay1) in enumerate(arms):
                d, _ = dist_to_segment(px, py, ax0, ay0, ax1, ay1, y_scale=1.35)
                if d <= 1.72 and d < best_d:
                    best_d = d
                    best_idx = idx_a
            if best_idx >= 0:
                top_foot[y][x] = True
                arm_owner[y][x] = best_idx

    foot_mask = [[False] * w for _ in range(h)]
    foot_grid = [[wood[3]] * w for _ in range(h)]

    for y in range(33, 47):
        for x in range(w):
            in_top = top_foot[y][x]
            in_ext1 = (y - 1 >= 0 and top_foot[y - 1][x])
            in_ext2 = (y - 2 >= 0 and top_foot[y - 2][x])
            if not (in_top or in_ext1 or in_ext2):
                continue
            foot_mask[y][x] = True
            if in_top:
                owner = arm_owner[y][x]
                if owner in (0, 2):
                    # Left-side arms catch bright top-left light
                    c = wood[6] if (y - 1 >= 0 and not top_foot[y - 1][x]) else wood[5]
                elif owner == 4:
                    c = wood[5] if x < hub_x else wood[4]
                else:
                    # Right-side arms shaded slightly + post shadow near hub
                    c = wood[3] if (x - hub_x) < 4.0 else wood[4]
                # Crisp step highlight/edge where top plane drops to front vertical side
                if y + 1 < h and not top_foot[y + 1][x]:
                    c = wood[5] if x < hub_x else wood[4]
                foot_grid[y][x] = c
            else:
                # Extruded vertical block sides of the 4 cross legs
                foot_grid[y][x] = wood[3] if x < hub_x - 1.0 else (wood[2] if x < hub_x + 3.0 else wood[1])

    commit_layer(img, foot_mask, foot_grid, wood[0])

    # Tenon collar block joining central upright post to cross-foot
    for y in range(37, 41):
        for x in range(13, 19):
            if x in (13, 18) or y in (37, 40):
                put_px(img, x, y, wood[0])
            elif x == 14:
                put_px(img, x, y, wood[5])
            elif x == 15:
                put_px(img, x, y, wood[4])
            elif x == 16:
                put_px(img, x, y, wood[3])
            else:
                put_px(img, x, y, wood[2])

    # 3. Central freestanding wooden post (x=14..17, y=4..38) + turned finial top (y=1..4)
    def draw_post_segment(y_start, y_end):
        for y in range(y_start, y_end + 1):
            put_px(img, 14, y, wood[0])
            put_px(img, 15, y, wood[5] if (y % 5 != 0) else wood[4])
            put_px(img, 16, y, wood[3] if (y % 6 != 2) else wood[2])
            put_px(img, 17, y, wood[0])

    draw_post_segment(4, 38)

    # Turned wooden finial at top of rack (y=1..4)
    for x in (14, 15, 16, 17):
        put_px(img, x, 1, wood[0])
    put_px(img, 13, 2, wood[0])
    put_px(img, 14, 2, wood[6])
    put_px(img, 15, 2, wood[6])
    put_px(img, 16, 2, wood[5])
    put_px(img, 17, 2, wood[3])
    put_px(img, 18, 2, wood[0])

    put_px(img, 13, 3, wood[0])
    put_px(img, 14, 3, wood[5])
    put_px(img, 15, 3, wood[4])
    put_px(img, 16, 3, wood[3])
    put_px(img, 17, 3, wood[2])
    put_px(img, 18, 3, wood[0])

    def draw_wooden_peg(x0, y0, x1, y1):
        p_mask = [[False] * w for _ in range(h)]
        p_grid = [[wood[4]] * w for _ in range(h)]
        ymin = max(0, int(min(y0, y1)) - 3)
        ymax = min(h - 1, int(max(y0, y1)) + 3)
        xmin = max(0, int(min(x0, x1)) - 3)
        xmax = min(w - 1, int(max(x0, x1)) + 3)

        for y in range(ymin, ymax + 1):
            py = y + 0.5
            for x in range(xmin, xmax + 1):
                px = x + 0.5
                d, t = dist_to_segment(px, py, x0, y0, x1, y1, y_scale=1.0)
                knob_d = math.hypot(px - x1, py - y1)
                if d <= 1.65 or knob_d <= 1.95:
                    p_mask[y][x] = True
                    # Shade upper side bright wood, lower side shaded wood
                    line_y = y0 + t * (y1 - y0)
                    if knob_d <= 1.35 and py <= y1 + 0.2:
                        p_grid[y][x] = wood[6]
                    elif py < line_y - 0.1:
                        p_grid[y][x] = wood[5]
                    elif py < line_y + 0.55:
                        p_grid[y][x] = wood[4]
                    else:
                        p_grid[y][x] = wood[2]

        commit_layer(img, p_mask, p_grid, wood[0])

    def draw_straw_hat(cx, cy):
        brim_rx, brim_ry = 8.2, 3.6
        crown_rx, crown_ry = 4.1, 1.85
        crown_top_cy = cy - 3.3
        top_rx, top_ry = 3.55, 1.6

        h_mask = [[False] * w for _ in range(h)]
        h_grid = [[yellow[3]] * w for _ in range(h)]

        ymin = max(0, int(cy - 7))
        ymax = min(h - 1, int(cy + 6))
        xmin = max(0, int(cx - 10))
        xmax = min(w - 1, int(cx + 10))

        # Pass A: Flat golden projecting brim + 1px front rim thickness
        for y in range(ymin, ymax + 1):
            py = y + 0.5
            for x in range(xmin, xmax + 1):
                px = x + 0.5
                bdx = (px - cx) / brim_rx
                bdy = (py - cy) / brim_ry
                in_brim_top = (bdx * bdx + bdy * bdy <= 1.0)

                bdy_lip = (py - (cy + 1.0)) / brim_ry
                in_brim_lip = (bdx * bdx + bdy_lip * bdy_lip <= 1.0 and py > cy)

                if not (in_brim_top or in_brim_lip):
                    continue

                h_mask[y][x] = True
                if not in_brim_top:
                    # 1px front brim thickness edge
                    h_grid[y][x] = yellow[3] if bdx < -0.25 else (yellow[2] if bdx < 0.30 else yellow[1])
                else:
                    # Top plane of flat golden straw brim
                    l_brim = -bdx * 0.65 - bdy * 0.72
                    r_brim = math.sqrt(bdx * bdx + bdy * bdy)
                    if l_brim > 0.45:
                        idx = 5 if r_brim > 0.68 else 4
                    elif l_brim > 0.02:
                        idx = 4
                    elif l_brim > -0.42:
                        idx = 3
                    else:
                        idx = 2

                    # Woven golden straw cross-dither texture
                    if ((x + y) % 2 == 0) and rng.random() < 0.32 and 2 <= idx <= 4:
                        idx = min(5, idx + 1) if l_brim > 0.1 else max(2, idx - 1)

                    # Cast shadow from crown onto right/bottom-right of flat brim
                    sdx = (px - (cx + 1.45)) / (crown_rx + 0.65)
                    sdy = (py - (cy + 0.65)) / (crown_ry + 0.55)
                    if sdx * sdx + sdy * sdy <= 1.0:
                        idx = 1 if (sdx * sdx + sdy * sdy < 0.72) else 2

                    h_grid[y][x] = yellow[idx]

        # Pass B: Rounded straw crown + terracotta ribbon hatband rising in center
        for y in range(ymin, ymax + 1):
            py = y + 0.5
            for x in range(xmin, xmax + 1):
                px = x + 0.5
                # Check crown top oval
                tdx = (px - cx) / top_rx
                tdy = (py - crown_top_cy) / top_ry
                in_crown_top = (tdx * tdx + tdy * tdy <= 1.0)

                # Check tapered crown side frustum between crown_top_cy and (cy - 0.15)
                in_crown_side = False
                best_u = 0.0
                best_cnx = 0.0
                for i in range(20):
                    u = i / 19.0
                    cy_c = crown_top_cy + u * ((cy - 0.15) - crown_top_cy)
                    rx_c = top_rx + u * (crown_rx - top_rx)
                    ry_c = top_ry + u * (crown_ry - top_ry)
                    cdx = (px - cx) / rx_c
                    cdy = (py - cy_c) / ry_c
                    if cdx * cdx + cdy * cdy <= 1.0:
                        in_crown_side = True
                        if u >= best_u:
                            best_u = u
                            best_cnx = cdx

                if not (in_crown_top or in_crown_side):
                    continue

                was_already_brim = h_mask[y][x]
                h_mask[y][x] = True

                if in_crown_top:
                    tl = -tdx * 0.65 - tdy * 0.72
                    # Slight woven crown center pinch + lit top ridge
                    if tdx * tdx + tdy * tdy < 0.18:
                        c = yellow[3]
                    elif tl > 0.22:
                        c = yellow[5]
                    elif tl > -0.35:
                        c = yellow[4]
                    else:
                        c = yellow[3]
                    h_grid[y][x] = c
                else:
                    # Ribbon hatband around the bottom of the crown (best_u > 0.68)
                    y_band_front = (cy - 0.15) + crown_ry * math.sqrt(max(0.0, 1.0 - min(1.0, best_cnx) ** 2))
                    if py >= y_band_front - 1.35:
                        if abs(best_cnx) > 0.84:
                            c = aka[1]
                        elif best_cnx < -0.25:
                            c = aka[5]
                        elif best_cnx < 0.25:
                            c = aka[4]
                        elif best_cnx < 0.62:
                            c = aka[2]
                        else:
                            c = aka[1]
                    else:
                        # Crown vertical side wall + crisp internal contour against brim
                        if was_already_brim and abs(best_cnx) > 0.82:
                            c = yellow[1]
                        elif best_cnx < -0.68:
                            c = yellow[3]
                        elif best_cnx < -0.18:
                            c = yellow[4]
                        elif best_cnx < 0.28:
                            c = yellow[3]
                        elif best_cnx < 0.65:
                            c = yellow[2]
                        else:
                            c = yellow[1]
                    h_grid[y][x] = c

        commit_layer(img, h_mask, h_grid, yellow[0])

    # 4. Staggered pegs & three broad golden straw hats at three distinct heights
    # Bare upper-right peg (shows exact peg construction near top-right)
    draw_wooden_peg(16.5, 9.2, 21.4, 5.8)

    # Peg 1 (upper-left) + Hat 1 (highest flat golden brim, y ~ 5..14)
    draw_wooden_peg(14.5, 15.8, 9.8, 12.2)
    draw_straw_hat(9.5, 9.2)

    # Peg 2 (middle-right) + Hat 2 (middle flat golden brim, y ~ 15..24)
    draw_wooden_peg(16.5, 25.4, 21.2, 21.8)
    draw_straw_hat(21.5, 18.8)

    # Bare lower-right peg stub for rack balance
    draw_wooden_peg(16.5, 32.5, 20.6, 29.6)

    # Peg 3 (lower-left) + Hat 3 (lowest flat golden brim, y ~ 25..34)
    draw_wooden_peg(14.5, 35.0, 10.2, 31.6)
    draw_straw_hat(10.2, 28.5)

    return img


def validate_and_save(img, expected_size, out_path):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y}) in {out_path}")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"Out-of-palette RGB {(r, g, b)} at ({x}, {y}) in {out_path}"
                    )
            else:
                if (r, g, b) != (0, 0, 0):
                    img.putpixel((x, y), (0, 0, 0, 0))

    if opaque_count == 0:
        raise ValueError(f"Sprite {out_path} has no opaque pixels")

    img.save(out_path, format="PNG")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-clay-bells", (32, 32), build_clay_bells()),
        ("fa-market-butter-churn", (32, 32), build_butter_churn()),
        ("fa-market-hat-tree", (32, 48), build_hat_tree()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        validate_and_save(sprite_img, expected_size, out_path)


if __name__ == "__main__":
    main()