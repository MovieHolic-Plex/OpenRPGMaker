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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PALETTE = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for ramp in PALETTE.values() for rgba in ramp}


def col(ramp, idx):
    return PALETTE[ramp][idx]


def put_px(img, x, y, rgba):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def cubic_bezier(p0, p1, p2, p3, t):
    u = 1.0 - t
    x = (u**3) * p0[0] + 3 * (u**2) * t * p1[0] + 3 * u * (t**2) * p2[0] + (t**3) * p3[0]
    y = (u**3) * p0[1] + 3 * (u**2) * t * p1[1] + 3 * u * (t**2) * p2[1] + (t**3) * p3[1]
    return (x, y)


def draw_swan_neck_elixir_flask():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Soft opaque contact shadow beneath the flat heel
    for x in range(6, 23):
        put_px(img, x, 29, col("ink", 0) if 8 <= x <= 20 else col("ink", 1))
    for x in range(8, 21):
        put_px(img, x, 30, col("ink", 0) if 11 <= x <= 17 else col("ink", 1))

    # Squat flask horizontal spans by row (y -> (x_left, x_right)), centered around x=14
    # Includes broad 3/4 shoulder dome, squat bulbous belly, and distinct flat glass heel (y=26..28)
    row_spans = {
        13: (10, 18),
        14: (7, 21),
        15: (5, 23),
        16: (4, 24),
        17: (3, 25),
        18: (3, 25),
        19: (3, 25),
        20: (3, 25),
        21: (3, 25),
        22: (3, 25),
        23: (4, 24),
        24: (4, 24),
        25: (5, 23),
        26: (6, 22),  # flat heel upper glass ledge
        27: (6, 22),  # flat heel vertical side
        28: (7, 21),  # flat heel bottom resting plane
    }

    cx_body = 14.0
    for y, (xl, xr) in row_spans.items():
        for x in range(xl, xr + 1):
            is_left_edge = x == xl
            is_right_edge = x == xr
            is_top_edge = (y == 13) or (y - 1 in row_spans and (x < row_spans[y - 1][0] or x > row_spans[y - 1][1]))
            is_bot_edge = (y == 28) or (y + 1 in row_spans and (x < row_spans[y + 1][0] or x > row_spans[y + 1][1]))
            is_outline = is_left_edge or is_right_edge or is_top_edge or is_bot_edge

            # Normalized horizontal position (-1 left .. +1 right)
            nx = (x - cx_body) / 11.0

            if y >= 26:
                # Flat amber glass heel
                if is_bot_edge or is_right_edge:
                    c = col("orange", 0)
                elif is_left_edge:
                    c = col("orange", 1)
                elif y == 26:
                    # Top bevel of the flat heel ring
                    if nx < -0.35:
                        c = col("orange", 4)
                    elif nx < 0.25:
                        c = col("orange", 2)
                    else:
                        c = col("floorwood", 1)
                else:
                    # Thick glass base wall at y == 27
                    if nx < -0.45:
                        c = col("orange", 4)
                    elif nx < 0.05:
                        c = col("orange", 3)
                    elif nx < 0.5:
                        c = col("orange", 2)
                    else:
                        c = col("orange", 1)
                put_px(img, x, y, c)
                continue

            # 3/4 elliptical liquid surface across the squat belly
            # Meniscus ellipse centered at (14.0, 19.2), rx=10.2, ry=2.2
            lx = (x - cx_body) / 10.2
            ly_span = 2.2 * math.sqrt(max(0.0, 1.0 - lx * lx))
            y_liq_back = 19.2 - ly_span
            y_liq_front = 19.2 + ly_span

            if is_outline:
                if y >= 19:
                    c = col("floorwood", 0) if nx > -0.6 else col("orange", 0)
                elif nx < -0.35 and y <= 17:
                    c = col("orange", 1)
                else:
                    c = col("orange", 0)
                put_px(img, x, y, c)
                continue

            if y < y_liq_back:
                # Empty translucent amber glass upper shoulder dome (3/4 top plane)
                dist_hl = math.hypot((x - 9.0) / 5.5, (y - 15.5) / 2.6)
                if dist_hl < 0.55:
                    c = col("orange", 5)
                elif dist_hl < 1.05:
                    c = col("orange", 4)
                elif nx < 0.35:
                    c = col("orange", 3)
                elif x == xr - 1:
                    c = col("orange", 3)  # glass rim refraction
                elif nx < 0.7:
                    c = col("orange", 2)
                else:
                    c = col("orange", 1)
            elif y <= y_liq_front:
                # 3/4 top surface of the dark honey elixir + front meniscus line
                if y >= y_liq_front - 1.05:
                    # Distinct dark honey-colored liquid line across the front belly
                    c = col("floorwood", 0) if nx > 0.25 else col("floorwood", 1)
                elif y >= y_liq_front - 1.95:
                    # Golden meniscus rim highlight right above the dark honey line
                    c = col("yellow", 4) if nx < -0.15 else (col("orange", 4) if nx < 0.45 else col("orange", 3))
                else:
                    # Glowing 3/4 honey liquid top plane seen through upper glass
                    if nx < -0.25:
                        c = col("floorwood", 4)
                    elif nx < 0.35:
                        c = col("floorwood", 3)
                    else:
                        c = col("floorwood", 2)
            else:
                # Deep dark honey liquid filling the lower squat belly
                if y == 25:
                    # Glass bottom cushion above heel
                    c = col("floorwood", 1) if nx < 0.2 else col("floorwood", 0)
                else:
                    # Subsurface warm honey glow at bottom-left, deep rich honey on right
                    glow = math.hypot((x - 10.5) / 5.0, (y - 23.3) / 1.9)
                    if glow < 0.75:
                        c = col("orange", 3)
                    elif glow < 1.25:
                        c = col("floorwood", 3)
                    elif nx < -0.1:
                        c = col("floorwood", 2)
                    elif nx < 0.45:
                        c = col("floorwood", 1)
                    elif x == xr - 1 and y <= 23:
                        c = col("floorwood", 2)  # faint internal bounce
                    else:
                        c = col("brick", 1) if y == 22 else col("floorwood", 0)

            put_px(img, x, y, c)

    # Specular glass window highlight on top-left shoulder and faint vertical reflection down belly
    for hx, hy in [(7, 15), (8, 15), (6, 16), (7, 16), (6, 17)]:
        put_px(img, hx, hy, col("orange", 5))
    put_px(img, 7, 15, col("cream", 6))
    put_px(img, 7, 16, col("cream", 6))
    for hy in (18, 20, 21, 22):
        put_px(img, 5, hy, col("orange", 4))

    # Reinforced 3/4 glass collar ring on top of shoulder crown where the neck emerges
    for y in range(12, 16):
        for x in range(10, 19):
            dx = (x - 14.0) / 4.2
            dy = (y - 13.7) / 1.8
            d = dx * dx + dy * dy
            if d <= 1.0:
                if d > 0.68 and y >= 14:
                    put_px(img, x, y, col("orange", 0))
                elif dx < -0.25:
                    put_px(img, x, y, col("orange", 5))
                elif dx < 0.35:
                    put_px(img, x, y, col("orange", 3))
                else:
                    put_px(img, x, y, col("orange", 1))

    # Thick S-shaped swan neck curling gracefully over the right shoulder
    samples = []
    p0, p1, p2, p3 = (13.8, 13.4), (9.0, 9.0), (11.6, 2.2), (17.8, 4.4)
    q0, q1, q2, q3 = (17.8, 4.4), (21.6, 5.7), (22.8, 12.6), (27.2, 8.0)
    steps = 120
    for i in range(steps + 1):
        t = i / steps
        pt = cubic_bezier(p0, p1, p2, p3, t)
        rad = 2.45 - 0.30 * math.sin(math.pi * t)
        samples.append((pt[0], pt[1], rad, t * 0.5))
    for i in range(1, steps + 1):
        t = i / steps
        pt = cubic_bezier(q0, q1, q2, q3, t)
        rad = 2.15 + 0.35 * (t**1.6)
        samples.append((pt[0], pt[1], rad, 0.5 + t * 0.5))

    for y in range(1, 16):
        for x in range(8, 31):
            px, py = x + 0.5, y + 0.5
            best_ratio = 999.0
            best_sample = None
            for sx, sy, sr, prog in samples:
                dist = math.hypot(px - sx, py - sy)
                ratio = dist / sr
                if ratio < best_ratio:
                    best_ratio = ratio
                    best_sample = (sx, sy, sr, prog, dist)

            if best_sample is not None and best_ratio <= 1.0:
                sx, sy, sr, prog, dist = best_sample
                is_neck_edge = (sr - dist) <= 0.98
                # Seamless join into the collar throat at base of neck
                if prog < 0.08 and y >= 13 and 12 <= x <= 16:
                    is_neck_edge = False

                if is_neck_edge:
                    put_px(img, x, y, col("orange", 0))
                else:
                    # Top-left directional light across the curved glass tube
                    vx = (px - sx) / sr
                    vy = (py - sy) / sr
                    lit = (-0.72 * vx) + (-0.69 * vy)
                    if lit > 0.38:
                        c = col("cream", 6) if (0.28 < prog < 0.42 and lit > 0.55) else col("orange", 5)
                    elif lit > 0.05:
                        c = col("orange", 4)
                    elif lit > -0.32:
                        c = col("orange", 3)
                    else:
                        c = col("orange", 2) if prog < 0.5 else col("orange", 1)
                    put_px(img, x, y, c)

    # Flared 3/4 open mouth rim at the tip of the curling swan neck (around x=27..29, y=6..9)
    ang = -0.55
    ca, sa = math.cos(ang), math.sin(ang)
    for y in range(5, 11):
        for x in range(25, 31):
            dx = x + 0.5 - 27.6
            dy = y + 0.5 - 7.7
            rx = (dx * ca + dy * sa) / 2.4
            ry = (-dx * sa + dy * ca) / 1.75
            d = rx * rx + ry * ry
            if d <= 1.0:
                if d < 0.24:
                    # Dark open bore of the spout
                    put_px(img, x, y, col("floorwood", 0))
                elif d > 0.62:
                    put_px(img, x, y, col("orange", 0))
                else:
                    put_px(img, x, y, col("orange", 5) if (dx + dy) < 0 else col("orange", 3))

    return img


def draw_closed_copper_tin(img, cx, cy, rx, ry, wall_h):
    x_min = int(math.floor(cx - rx - 1))
    x_max = int(math.ceil(cx + rx + 1))
    y_min = int(math.floor(cy - ry - 1))
    y_max = int(math.ceil(cy + ry + wall_h + 1))

    # Lower cylindrical wall and dark rolled front rim first, then top lid plane
    for x in range(x_min, x_max + 1):
        nx = (x - cx) / rx
        if abs(nx) > 1.04:
            continue
        clamped_nx = max(-1.0, min(1.0, nx))
        y_front_arc = cy + ry * math.sqrt(max(0.0, 1.0 - clamped_nx * clamped_nx))
        y_top_arc = cy - ry * math.sqrt(max(0.0, 1.0 - clamped_nx * clamped_nx))

        y_rim_start = int(round(y_front_arc))
        y_wall_end = int(round(y_front_arc + wall_h))

        for y in range(int(round(y_top_arc)), y_wall_end + 1):
            # Slight 0.5px outward flare on the rolled rim rows
            on_roll_band = y_rim_start <= y <= y_rim_start + 1
            eff_rx = rx + (0.45 if on_roll_band else 0.0)
            if abs(x - cx) > eff_rx:
                continue

            is_side_outline = abs(x - cx) >= eff_rx - 0.85

            if y < y_rim_start:
                # 3/4 circular copper lid top plane
                ex = (x - cx) / rx
                ey = (y - cy) / ry
                ed = math.hypot(ex, ey)
                if ed > 1.02:
                    continue
                if ed >= 0.88:
                    c = col("aka", 0)
                elif 0.66 <= ed < 0.78:
                    # Stamped concentric lid ring bevel
                    c = col("aka", 2) if (ex + ey) < 0 else col("aka", 6)
                else:
                    sheen = -0.65 * ex - 0.75 * ey
                    if sheen > 0.42:
                        c = col("aka", 7)
                    elif sheen > 0.14:
                        c = col("aka", 6)
                    elif sheen > -0.18:
                        c = col("aka", 5)
                    elif sheen > -0.48:
                        c = col("aka", 4)
                    else:
                        c = col("aka", 3)
                put_px(img, x, y, c)
            else:
                # Front cylindrical face featuring the dark rolled front rim
                dy = y - y_rim_start
                if y == y_wall_end or is_side_outline:
                    c = col("aka", 0)
                elif dy == 0:
                    # Upper bead of rolled copper rim
                    if nx < -0.25:
                        c = col("aka", 6)
                    elif nx < 0.25:
                        c = col("aka", 5)
                    elif nx < 0.65:
                        c = col("aka", 3)
                    else:
                        c = col("aka", 1)
                elif dy == 1:
                    # Dark rolled under-rim crease
                    c = col("aka", 1) if (-0.45 < nx < 0.05) else col("aka", 0)
                else:
                    # Lower copper wall skirt
                    if nx < -0.2:
                        c = col("aka", 4)
                    elif nx < 0.35:
                        c = col("aka", 3)
                    else:
                        c = col("aka", 1)
                put_px(img, x, y, c)


def draw_tilted_salve_tins():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Ground contact shadow under the fallen-coin tin cluster
    for x in range(2, 30):
        put_px(img, x, 14, col("ink", 0))
    for x in range(4, 28):
        if x < 15 or x > 17:
            put_px(img, x, 15, col("ink", 0) if 6 <= x <= 25 else col("ink", 1))
    put_px(img, 16, 15, col("ink", 0))

    # Tin 1: Broad lower-right closed copper tin
    draw_closed_copper_tin(img, cx=22.2, cy=9.3, rx=7.1, ry=2.2, wall_h=3.0)

    # Overlap shadow cast by Tin 2 onto Tin 1
    for y in range(8, 14):
        put_px(img, 17, y, col("aka", 0))
        if 9 <= y <= 12:
            put_px(img, 18, y, col("aka", 1))

    # Tin 2: Broad lower-left closed copper tin overlapping Tin 1 like fallen coins
    draw_closed_copper_tin(img, cx=9.5, cy=8.9, rx=7.2, ry=2.2, wall_h=3.1)

    # Tipped-off copper lid of the upper tin, leaning ajar behind the upper-right rim
    ang = 0.36
    ca, sa = math.cos(ang), math.sin(ang)
    for y in range(1, 8):
        for x in range(18, 31):
            dx = x - 24.0
            dy = y - 3.8
            u = (dx * ca + dy * sa) / 5.6
            v = (-dx * sa + dy * ca) / 2.1
            d = math.hypot(u, v)
            if d <= 1.05:
                if d >= 0.83:
                    c = col("aka", 0)
                elif v > 0.35:
                    # Dark underside of tipped copper lid rim
                    c = col("aka", 1) if u < 0 else col("aka", 0)
                else:
                    c = col("aka", 6) if u < -0.15 else (col("aka", 5) if u < 0.35 else col("aka", 3))
                put_px(img, x, y, c)

    # Shadow cast by Upper Tin 3 onto the two lower tins
    for x in range(8, 24):
        nx = (x - 15.5) / 7.4
        if abs(nx) <= 1.0:
            y_sh = int(round(6.0 + 2.6 * math.sqrt(max(0.0, 1.0 - nx * nx)) + 3.2))
            put_px(img, x, y_sh, col("aka", 0))

    # Tin 3: Upper copper tin overlapping both lower tins, tipped open toward viewer
    cx3, cy3, rx3, ry3, wall3 = 15.5, 5.7, 7.3, 2.6, 3.0
    for x in range(7, 25):
        nx = (x - cx3) / rx3
        if abs(nx) > 1.04:
            continue
        clamped_nx = max(-1.0, min(1.0, nx))
        y_back = int(round(cy3 - ry3 * math.sqrt(max(0.0, 1.0 - clamped_nx * clamped_nx))))
        y_front = cy3 + ry3 * math.sqrt(max(0.0, 1.0 - clamped_nx * clamped_nx))
        y_rim = int(round(y_front))
        y_end = int(round(y_front + wall3))

        # Back rim & copper pan interior before filling salve mound
        for y in range(y_back, y_rim):
            ex = (x - cx3) / rx3
            ey = (y - cy3) / ry3
            ed = math.hypot(ex, ey)
            if ed <= 1.03:
                if ed >= 0.86:
                    c = col("aka", 0) if y == y_back else col("aka", 5)
                else:
                    c = col("aka", 1) if ex < 0 else col("aka", 2)
                put_px(img, x, y, c)

    # Smooth plump mound of yellow salve rising inside and slightly above the open tin mouth
    scx, scy, srx, sry = 15.5, 5.2, 6.1, 3.1
    for y in range(2, 9):
        for x in range(9, 23):
            ex = (x - scx) / srx
            # Asymmetric dome: arched smoothly upward at top (y=2..5), tucked behind front rim at y=7..8
            ey = (y - scy) / (2.95 if y < scy else 2.55)
            ed = math.hypot(ex, ey)
            if ed <= 1.0:
                # Top air-facing outline of the smooth yellow salve mound
                if y <= 4 and ed >= 0.84:
                    c = col("yellow", 0) if ex > 0.2 else col("yellow", 1)
                elif ed >= 0.88:
                    c = col("yellow", 1)
                else:
                    # Smooth buttery dome lighting from top-left
                    hl = math.hypot((x - 13.3) / 3.2, (y - 3.7) / 1.6)
                    if hl < 0.68:
                        c = col("yellow", 5)
                    elif hl < 1.35 or (ex < 0.15 and ey < 0.25):
                        c = col("yellow", 4)
                    elif ex < 0.52 and ey < 0.62:
                        c = col("yellow", 3)
                    else:
                        c = col("yellow", 2)
                put_px(img, x, y, c)

    # Upper Tin 3's dark rolled front rim drawn cleanly in front of the salve mound base
    for x in range(7, 25):
        nx = (x - cx3) / rx3
        if abs(nx) > 1.04:
            continue
        clamped_nx = max(-1.0, min(1.0, nx))
        y_front = cy3 + ry3 * math.sqrt(max(0.0, 1.0 - clamped_nx * clamped_nx))
        y_rim = int(round(y_front))
        y_end = int(round(y_front + wall3))

        for y in range(y_rim, y_end + 1):
            on_roll = y <= y_rim + 1
            eff_rx = rx3 + (0.45 if on_roll else 0.0)
            if abs(x - cx3) > eff_rx:
                continue
            is_side = abs(x - cx3) >= eff_rx - 0.85
            dy = y - y_rim

            if y == y_end or is_side:
                c = col("aka", 0)
            elif dy == 0:
                # Bright inner/front lip of the rolled copper rim right below the yellow salve
                if nx < -0.2:
                    c = col("aka", 6)
                elif nx < 0.3:
                    c = col("aka", 5)
                elif nx < 0.68:
                    c = col("aka", 3)
                else:
                    c = col("aka", 1)
            elif dy == 1:
                # Dark rolled front rim under-crease
                c = col("aka", 1) if (-0.4 < nx < 0.05) else col("aka", 0)
            else:
                # Copper front wall above lower tins
                c = col("aka", 4) if nx < -0.15 else (col("aka", 3) if nx < 0.38 else col("aka", 1))
            put_px(img, x, y, c)

    return img


def draw_sawtooth_nettle_leaf(img, base, tip, half_w, teeth, bend):
    bx, by = base
    tx, ty = tip
    dx_axis = tx - bx
    dy_axis = ty - by
    length = math.hypot(dx_axis, dy_axis)
    ux, uy = dx_axis / length, dy_axis / length
    # Perpendicular vector pointing generally left-to-right
    vx, vy = -uy, ux
    if vx < 0:
        vx, vy = -vx, -vy

    mask = [[False] * 32 for _ in range(32)]
    coords_uv = {}

    for y in range(0, 32):
        for x in range(0, 32):
            px, py = x + 0.5 - bx, y + 0.5 - by
            u = px * ux + py * uy
            t = u / length
            if t < -0.02 or t > 1.03:
                continue
            tc = max(0.0, min(1.0, t))
            v = (px * vx + py * vy) - bend * 4.0 * tc * (1.0 - tc)

            # Broad nettle blade envelope + pronounced forward-pointing sawtooth serrations
            env = half_w * math.sin(math.pi * (tc**0.72))
            if 0.10 < tc < 0.93:
                phase = (tc * teeth) % 1.0
                saw = (phase / 0.78) if phase < 0.78 else (1.0 - phase) / 0.22
                tooth_offset = 1.45 * (saw - 0.32) * math.sin(math.pi * tc)
            else:
                tooth_offset = 0.0

            limit = max(0.45 if tc < 0.98 else 0.0, env + tooth_offset)
            if abs(v) <= limit:
                mask[y][x] = True
                coords_uv[(x, y)] = (tc, v, limit)

    # Render leaf pixels with crisp foliage[0] sawtooth outline, bright midrib, and 3D blade shading
    for y in range(0, 32):
        for x in range(0, 32):
            if not mask[y][x]:
                continue
            tc, v, limit = coords_uv[(x, y)]
            is_edge = False
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx_i, ny_i = x + ox, y + oy
                if not (0 <= nx_i < 32 and 0 <= ny_i < 32 and mask[ny_i][nx_i]):
                    is_edge = True
                    break

            if is_edge and y < 13:
                put_px(img, x, y, col("foliage", 0))
            elif abs(v) <= 0.55 and 0.06 < tc < 0.88:
                # Central midrib vein
                put_px(img, x, y, col("foliage", 6) if tc > 0.45 else col("foliage", 5))
            else:
                # Angled lateral veins running toward sawtooth points
                vein_phase = ((tc * teeth) - abs(v) * 0.18) % 1.0
                on_vein = abs(vein_phase - 0.58) < 0.11 and abs(v) < limit - 0.7
                if v < 0:
                    # Top-left sunlit half of the nettle leaf blade
                    if on_vein or (abs(v) > limit - 1.5 and tc > 0.35):
                        c = col("foliage", 6) if tc > 0.55 else col("foliage", 5)
                    else:
                        c = col("foliage", 5) if tc > 0.48 else col("foliage", 4)
                else:
                    # Shaded right/lower half of the nettle leaf blade
                    if on_vein:
                        c = col("foliage", 4)
                    elif tc > 0.65:
                        c = col("foliage", 4) if abs(v) < 1.6 else col("foliage", 3)
                    else:
                        c = col("foliage", 3) if abs(v) < 1.8 else col("foliage", 2)
                put_px(img, x, y, c)


def draw_nettle_harvest_hod():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow beneath the two wooden feet and basket base
    for x in range(7, 25):
        if 7 <= x <= 13 or 18 <= x <= 24:
            put_px(img, x, 30, col("ink", 0))
        else:
            put_px(img, x, 30, col("ink", 1))
    for x in range(8, 24):
        put_px(img, x, 29, col("ink", 1))
    for x in range(8, 13):
        put_px(img, x, 31, col("ink", 0) if 9 <= x <= 11 else col("ink", 1))
    for x in range(19, 24):
        put_px(img, x, 31, col("ink", 0) if 20 <= x <= 22 else col("ink", 1))

    # 2. Two sturdy carved wooden feet standing beneath the basket (left x=8..12, right x=19..23)
    # Left wooden foot (lit on front-left, 3/4 inward side bevel on x=11)
    for y in range(25, 31):
        for x in range(8, 13):
            if x in (8, 12) or y == 30:
                c = col("wood", 0)
            elif x == 9:
                c = col("wood", 5) if y < 29 else col("wood", 4)
            elif x == 10:
                c = col("wood", 4) if y != 28 else col("wood", 3)
            else:
                c = col("wood", 2)
            put_px(img, x, y, c)

    # Right wooden foot (shaded slightly darker from global top-left light)
    for y in range(25, 31):
        for x in range(19, 24):
            if x in (19, 23) or y == 30:
                c = col("wood", 0)
            elif x == 20:
                c = col("wood", 4) if y < 29 else col("wood", 3)
            elif x == 21:
                c = col("wood", 3) if y != 28 else col("wood", 2)
            else:
                c = col("wood", 1)
            put_px(img, x, y, c)

    # 3. High rear rim and dark shadowed interior of the sloping willow mouth (y=8..15)
    cx = 15.5
    for x in range(6, 26):
        nx = (x - cx) / 9.6
        if abs(nx) > 1.0:
            continue
        y_back = int(round(8.5 + 1.8 * (nx * nx)))
        y_front = int(round(10.2 + 4.8 * math.sqrt(max(0.0, 1.0 - nx * nx))))
        for y in range(y_back, y_front + 2):
            if y == y_back:
                put_px(img, x, y, col("cedar", 0))
            elif y == y_back + 1:
                put_px(img, x, y, col("cedar", 3) if nx < 0 else col("cedar", 1))
            else:
                # Deep harvested foliage mass tucked inside the open basket mouth
                put_px(img, x, y, col("foliage", 1) if (x + y) % 3 == 0 else col("foliage", 0))

    # 4. Three large sawtoothed nettle leaves rising well above the sloping mouth
    draw_sawtooth_nettle_leaf(img, base=(11.2, 13.8), tip=(3.2, 3.0), half_w=4.1, teeth=3.6, bend=-0.55)
    draw_sawtooth_nettle_leaf(img, base=(20.2, 13.8), tip=(28.2, 3.3), half_w=4.1, teeth=3.6, bend=0.55)
    draw_sawtooth_nettle_leaf(img, base=(15.5, 14.2), tip=(15.5, 1.0), half_w=4.5, teeth=4.1, bend=-0.15)

    # 5. Steep-sided woven willow basket front wall & thick braided sloping mouth rim
    for y in range(10, 28):
        taper = max(0.0, (y - 10.0) / 17.0)
        hw = 9.7 - 1.75 * taper
        xl = int(round(cx - hw))
        xr = int(round(cx + hw))

        for x in range(xl, xr + 1):
            nx = (x - cx) / max(1.0, hw)
            nx_mouth = max(-1.0, min(1.0, (x - cx) / 9.6))
            y_front_rim = 10.2 + 4.8 * math.sqrt(max(0.0, 1.0 - nx_mouth * nx_mouth))
            y_bot_curve = 25.4 + 1.6 * math.sqrt(max(0.0, 1.0 - min(1.0, abs(nx)) ** 2))

            if y < int(round(y_front_rim)) or y > int(round(y_bot_curve)):
                continue

            is_side_edge = (x == xl) or (x == xr)
            is_bot_edge = y == int(round(y_bot_curve))
            rim_dy = y - int(round(y_front_rim))
            bot_dy = int(round(y_bot_curve)) - y

            if is_side_edge or is_bot_edge:
                c = col("cedar", 0)
            elif rim_dy == 0:
                # Inner/top outline of the sloping braided mouth lip against the nettle stems
                c = col("cedar", 0) if abs(nx) > 0.85 else (col("straw", 4) if nx < -0.15 else col("cedar", 5))
            elif rim_dy == 1:
                # Thick braided willow rim twists sloping downward across the front
                twist = (x + y) % 2 == 0
                if nx < -0.25:
                    c = col("cedar", 6) if twist else col("cedar", 5)
                elif nx < 0.35:
                    c = col("cedar", 5) if twist else col("cedar", 4)
                else:
                    c = col("cedar", 4) if twist else col("cedar", 2)
            elif rim_dy == 2:
                # Overhanging dark shadow crease directly beneath the braided mouth rim
                c = col("cedar", 1) if nx > -0.2 else col("cedar", 2)
            elif bot_dy == 1:
                # Braided willow bottom skirt band sitting atop the two wooden feet
                twist = x % 2 == 0
                if nx < -0.2:
                    c = col("cedar", 5) if twist else col("cedar", 4)
                elif nx < 0.35:
                    c = col("cedar", 4) if twist else col("cedar", 3)
                else:
                    c = col("cedar", 2) if twist else col("cedar", 1)
            else:
                # Crisp 3/4 curved willow wicker weave (vertical stakes + alternating horizontal rods)
                stake = (x - 6) % 3 == 0
                rod_over = ((y + (x // 3)) % 2) == 0
                if nx < -0.35:
                    base_idx = 5
                elif nx < 0.15:
                    base_idx = 4
                elif nx < 0.55:
                    base_idx = 3
                else:
                    base_idx = 2

                if stake:
                    shade = max(1, base_idx - 1)
                elif rod_over:
                    shade = min(6, base_idx + 1)
                else:
                    shade = max(1, base_idx - 1)
                c = col("cedar", shade)

            put_px(img, x, y, c)

    # 6. Green carry strap crossing diagonally across the steep woven front face
    for x in range(6, 25):
        t_strap = (x - 6.0) / 18.0
        # Slight downward cylindrical curve across the 3/4 basket belly
        y_center = 16.4 + 6.6 * t_strap + 0.9 * math.sin(math.pi * t_strap)
        y_top = int(round(y_center - 1.6))
        y_bot = y_top + 3

        # 1px drop shadow cast by the strap onto the willow weave below it
        if 8 <= x <= 22:
            put_px(img, x, y_bot + 1, col("cedar", 1) if x < 16 else col("cedar", 0))

        for y in range(y_top, y_bot + 1):
            if x in (6, 24) or y == y_bot:
                c = col("green", 0)
            elif y == y_top:
                c = col("green", 0) if x > 18 else col("green", 1)
            elif y == y_top + 1:
                # Upper sunlit edge of green woven strap
                weave = (x + y) % 2 == 0
                if t_strap < 0.38:
                    c = col("green", 4) if weave else col("green", 3)
                elif t_strap < 0.72:
                    c = col("green", 3) if weave else col("green", 4)
                else:
                    c = col("green", 2)
            else:
                # Lower half of green strap body
                if t_strap < 0.38:
                    c = col("green", 3)
                elif t_strap < 0.72:
                    c = col("green", 2)
                else:
                    c = col("green", 1)
            put_px(img, x, y, c)

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(f"{sprite_id}: out-of-palette RGB {(r, g, b)} at ({x}, {y})")

    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image is completely transparent")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-swan-neck-elixir-flask", (32, 32), draw_swan_neck_elixir_flask()),
        ("fa-tilted-salve-tins", (32, 16), draw_tilted_salve_tins()),
        ("fa-nettle-harvest-hod", (32, 32), draw_nettle_harvest_hod()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()