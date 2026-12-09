import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE.values()
    for c in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGBS:
                x = idx % expected_w
                y = idx // expected_w
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) not in palette")
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_scallop_lamp():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wh = RAMP["white"]
    cr = RAMP["cream"]
    bl = RAMP["blue"]
    or_r = RAMP["orange"]
    yl = RAMP["yellow"]
    wd = RAMP["wood"]
    pv = RAMP["pavement"]

    # 1. Contact shadow beneath shell & three feet
    for y in range(25, 31):
        for x in range(4, 28):
            d_main = ((x - 15.5) / 11.2) ** 2 + ((y - 27.6) / 2.4) ** 2
            d_fl = ((x - 6.5) / 2.6) ** 2 + ((y - 27.5) / 1.6) ** 2
            d_fc = ((x - 15.5) / 2.8) ** 2 + ((y - 29.4) / 1.5) ** 2
            d_fr = ((x - 24.5) / 2.6) ** 2 + ((y - 27.5) / 1.6) ** 2
            d = min(d_main, d_fl, d_fc, d_fr)
            if d <= 0.55:
                put(img, x, y, pv[0])
            elif d <= 1.0:
                put(img, x, y, pv[1])

    # 2. Upright ribbed back half of white ceramic scallop
    cx, cy = 15.5, 16.5
    max_ang = 1.17
    up_mask = set()
    up_meta = {}

    for y in range(2, 17):
        for x in range(3, 29):
            dx = x - cx
            dy = cy - y
            dist = math.hypot(dx, dy)
            ang = math.atan2(dx, max(0.01, dy))
            u = ang / max_ang
            in_fan = False
            rib_phase = u * 3.5 * math.pi
            if abs(u) <= 1.0:
                r_outer = 14.35 - 1.15 * (u * u) + 0.68 * math.cos(rib_phase)
                if 1.2 <= dist <= r_outer:
                    in_fan = True
                    up_meta[(x, y)] = (u, dist, r_outer, rib_phase)
            # Scallop hinge auricles ("ears")
            if y in (15, 16) and (7 <= x <= 24):
                in_fan = True
                if (x, y) not in up_meta:
                    up_meta[(x, y)] = (dx / 10.0, dist, 12.0, rib_phase)
            if in_fan:
                up_mask.add((x, y))

    for (x, y) in up_mask:
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if ny <= 16 and (nx, ny) not in up_mask:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, wh[0])
        else:
            u, dist, r_outer, rib_phase = up_meta[(x, y)]
            rib_val = math.cos(rib_phase)
            rib_slope = -math.sin(rib_phase)
            val = 4.35 - 1.05 * u + 0.85 * rib_val + 0.42 * rib_slope
            if dist > r_outer - 2.1 and u < 0.35:
                val += 0.55
            if y >= 15:
                val -= 0.7
            idx = max(1, min(6, int(round(val))))
            col = wh[idx]

            # Warm reflection from the two bright wicks on nearby ceramic ribs
            d_wl = math.hypot(x - 7.5, y - 15.8)
            d_wr = math.hypot(x - 23.5, y - 15.8)
            d_w = min(d_wl, d_wr)
            if d_w < 4.8 and rib_val > -0.35:
                if idx >= 5:
                    col = cr[6] if d_w < 3.0 else cr[5]
                elif idx >= 3:
                    col = cr[4]
            put(img, x, y, col)

    # 3. Lower horizontal open scallop shell (3/4 top basin + thick ribbed front wall)
    low_rim = {}
    low_bot = {}
    for x in range(3, 29):
        dx = (x - 15.5) / 12.6
        semi = math.sqrt(max(0.0, 1.0 - dx * dx))
        rib_p = dx * 3.5 * math.pi
        y_rim = 17.8 + 4.5 * semi + 0.38 * math.cos(rib_p)
        y_bot = y_rim + 1.15 + 2.15 * semi
        low_rim[x] = y_rim
        low_bot[x] = y_bot

    low_mask = set()
    for x in range(3, 29):
        dx = abs(x - 15.5) / 12.6
        y_back = 16 if dx < 0.76 else 17
        yb = int(round(low_bot[x]))
        for y in range(y_back, yb + 1):
            low_mask.add((x, y))

    for (x, y) in sorted(low_mask, key=lambda p: p[1]):
        dx = (x - 15.5) / 12.6
        rib_p = dx * 3.5 * math.pi
        rib_val = math.cos(rib_p)
        rib_slope = -math.sin(rib_p)
        yr = int(round(low_rim[x]))
        yb = int(round(low_bot[x]))

        is_side_out = (x - 1, y) not in low_mask or (x + 1, y) not in low_mask
        if y == yb or is_side_out:
            put(img, x, y, wh[0])
        elif y == 16 and 8 <= x <= 23:
            # Recessed hinge crease between upright and lower shell halves
            put(img, x, y, wh[1] if x < 16 else wh[0])
        elif y == yr:
            # Bright scalloped top-front lip separating top plane from front wall
            lip_idx = 6 if dx < 0.25 else (5 if dx < 0.7 else 4)
            if rib_val < -0.5:
                lip_idx -= 1
            put(img, x, y, wh[max(3, lip_idx)])
        elif y > yr:
            # Front 3/4 vertical ceramic face with scallop rib undulations
            f_val = 4.2 - 1.35 * dx + 0.75 * rib_val + 0.35 * rib_slope
            if y == yb - 1:
                f_val -= 0.65
            idx = max(1, min(5, int(round(f_val))))
            put(img, x, y, wh[idx])
        else:
            # Concave top interior basin + warm lamp oil pool
            d_oil = ((x - 15.5) / 9.6) ** 2 + ((y - 19.3) / 2.2) ** 2
            if d_oil <= 1.0 and y >= 18:
                d_wl = math.hypot(x - 7.5, y - 19.0)
                d_wr = math.hypot(x - 23.5, y - 19.0)
                if min(d_wl, d_wr) < 3.2:
                    put(img, x, y, yl[4] if rib_val > 0 else cr[5])
                elif d_oil < 0.55:
                    put(img, x, y, cr[4] if dx < 0.2 else cr[3])
                else:
                    put(img, x, y, cr[5] if dx < 0.0 else cr[3])
            else:
                b_val = 3.9 - 0.8 * dx + 0.55 * rib_val - 0.3 * (19.0 - y)
                idx = max(2, min(5, int(round(b_val))))
                put(img, x, y, wh[idx])

    # 4. Three blue ceramic feet resting underneath the lower shell
    def draw_blue_foot(x0, y0, shade_bias=0):
        # 4px wide x 4px tall cabriole ball foot
        rows = [
            [bl[0], bl[max(1, 3 + shade_bias)], bl[max(1, 2 + shade_bias)], bl[0]],
            [bl[0], bl[max(2, 5 + shade_bias)], bl[max(1, 3 + shade_bias)], bl[0]],
            [bl[0], bl[max(1, 4 + shade_bias)], bl[max(1, 2 + shade_bias)], bl[0]],
            [None, bl[0], bl[0], None],
        ]
        for dy, row in enumerate(rows):
            for dx_f, col in enumerate(row):
                if col is not None:
                    put(img, x0 + dx_f, y0 + dy, col)

    draw_blue_foot(5, 24, shade_bias=0)    # Left blue foot
    draw_blue_foot(14, 26, shade_bias=0)   # Center-front blue foot
    draw_blue_foot(23, 24, shade_bias=-1)  # Right blue foot (slightly shaded)

    # 5. Two bright burning wicks set at opposite ends of the lower shell
    left_flame = [
        (7, 13, or_r[3]),
        (7, 14, or_r[4]), (8, 14, or_r[2]),
        (6, 15, or_r[3]), (7, 15, yl[4]), (8, 15, or_r[4]),
        (6, 16, or_r[3]), (7, 16, yl[5]), (8, 16, yl[4]), (9, 16, or_r[2]),
        (6, 17, or_r[2]), (7, 17, wh[6]), (8, 17, yl[5]), (9, 17, or_r[3]),
        (6, 18, or_r[2]), (7, 18, yl[5]), (8, 18, wh[6]), (9, 18, or_r[2]),
        (7, 19, wd[0]), (8, 19, or_r[3]), (7, 20, wd[0]),
    ]
    right_flame = [
        (24, 13, or_r[3]),
        (23, 14, or_r[3]), (24, 14, or_r[4]),
        (23, 15, or_r[4]), (24, 15, yl[4]), (25, 15, or_r[2]),
        (22, 16, or_r[3]), (23, 16, yl[5]), (24, 16, yl[4]), (25, 16, or_r[2]),
        (22, 17, or_r[2]), (23, 17, wh[6]), (24, 17, yl[5]), (25, 17, or_r[3]),
        (22, 18, or_r[2]), (23, 18, wh[6]), (24, 18, yl[5]), (25, 18, or_r[2]),
        (23, 19, or_r[3]), (24, 19, wd[0]), (24, 20, wd[0]),
    ]
    for fx, fy, fcol in left_flame + right_flame:
        put(img, fx, fy, fcol)

    return img


def draw_incense_coil():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    yl = RAMP["yellow"]
    br = RAMP["brick"]
    rd = RAMP["red"]
    or_r = RAMP["orange"]
    cn = RAMP["concrete"]
    pv = RAMP["pavement"]

    tray_cx = 14.0
    tray_cy = 38.6
    tray_rx = 10.4
    tray_ry = 4.0

    # 1. Contact shadow beneath round brass ash tray
    for y in range(41, 47):
        for x in range(3, 27):
            d = ((x - 14.3) / 11.0) ** 2 + ((y - 43.8) / 2.6) ** 2
            if d <= 0.58:
                put(img, x, y, pv[0])
            elif d <= 1.0:
                put(img, x, y, pv[1])

    # 2. Matching round brass ash tray (3/4 top ellipse + curved front wall/foot)
    tray_mask = set()
    for y in range(34, 46):
        for x in range(3, 26):
            dx = (x - tray_cx) / tray_rx
            if abs(dx) <= 1.0:
                semi = math.sqrt(max(0.0, 1.0 - dx * dx))
                y_top = tray_cy - tray_ry * semi
                y_bot = tray_cy + tray_ry * semi + 2.4 + 0.5 * semi
                if y_top <= y <= y_bot:
                    tray_mask.add((x, y))

    for (x, y) in tray_mask:
        is_out = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in tray_mask:
                is_out = True
                break
        if is_out:
            put(img, x, y, yl[0])
            continue

        dx = (x - tray_cx) / tray_rx
        dy_top = (y - tray_cy) / tray_ry
        r_top = math.hypot(dx, dy_top)

        if r_top <= 0.96:
            # Top plane of round brass ash tray
            if r_top >= 0.72:
                # Raised brass rim ring
                ang_l = -0.7 * dx - 0.7 * dy_top
                if ang_l > 0.35:
                    put(img, x, y, yl[5])
                elif ang_l > -0.15:
                    put(img, x, y, yl[4])
                elif ang_l > -0.55:
                    put(img, x, y, yl[3])
                else:
                    put(img, x, y, yl[2])
            else:
                # Recessed interior ash bowl
                r_in = math.hypot(dx / 0.72, (dy_top - 0.16) / 0.62)
                if r_in > 0.88:
                    # Inner drop wall of tray (top-left inner wall shaded, bottom-right lit)
                    if dy_top < 0.0 and dx < 0.3:
                        put(img, x, y, yl[1])
                    elif dy_top > 0.1 and dx > -0.2:
                        put(img, x, y, yl[4])
                    else:
                        put(img, x, y, yl[2])
                else:
                    # Flat recessed brass bowl floor
                    put(img, x, y, yl[3] if dx < -0.1 else yl[2])
        else:
            # Curved front exterior wall & base moulding of brass tray
            if dx < -0.45:
                col = yl[4]
            elif dx < -0.12:
                col = yl[5]
            elif dx < 0.25:
                col = yl[3]
            elif dx < 0.62:
                col = yl[2]
            else:
                col = yl[1]
            # Subtle horizontal moulding shadow just under rim
            semi = math.sqrt(max(0.0, 1.0 - dx * dx))
            y_front_rim = tray_cy + tray_ry * semi
            if 0.4 < (y - y_front_rim) < 1.35 and dx > -0.1:
                col = yl[1] if dx > 0.35 else yl[2]
            put(img, x, y, col)

    # Fallen grey incense ash pile inside tray directly beneath glowing tip (x ~ 12)
    ash_pixels = [
        (11, 38, cn[5]), (12, 38, cn[6]), (13, 38, cn[4]),
        (9, 39, cn[3]), (10, 39, cn[5]), (11, 39, cn[6]), (12, 39, cn[5]), (13, 39, cn[4]), (14, 39, cn[3]),
        (10, 40, cn[2]), (11, 40, cn[4]), (12, 40, cn[3]), (13, 40, cn[2]), (14, 40, cn[1]),
    ]
    for ax, ay, acol in ash_pixels:
        put(img, ax, ay, acol)

    # 3. Freestanding brass hook rising from right-back base and arching over center
    hook_pts = []
    # Base socket curve from tray rim (23.8, 36.8) out to vertical post (26.8, 33.5)
    for i in range(41):
        s = i / 40.0
        px = (1 - s) ** 2 * 23.8 + 2 * (1 - s) * s * 26.6 + s ** 2 * 26.8
        py = (1 - s) ** 2 * 36.8 + 2 * (1 - s) * s * 36.2 + s ** 2 * 33.0
        hook_pts.append((px, py))
    # Upright shaft
    for i in range(81):
        s = i / 80.0
        hook_pts.append((26.8, 33.0 - s * 22.5))
    # Smooth top arch curving from (26.8, 10.5) over (20.4, 2.7) down to center hook (14.0, 6.4)
    for i in range(101):
        s = i / 100.0
        ang = math.pi * s
        px = 20.4 + 6.4 * math.cos(ang)
        py = 9.5 - 6.8 * math.sin(ang) - 1.0 * (1.0 - s)
        if s > 0.7:
            py -= (s - 0.7) * 8.5
        hook_pts.append((px, py))
    # Small decorative hook curl tip at center (14.0, 6.4) -> (12.6, 5.6)
    for i in range(21):
        s = i / 20.0
        px = 14.0 - 1.3 * s
        py = 6.4 + 0.5 * math.sin(s * math.pi) - 0.7 * s
        hook_pts.append((px, py))

    hook_core = {}
    for y in range(1, 39):
        for x in range(11, 30):
            best_d = 99.0
            best_pt = None
            for px, py in hook_pts:
                d = math.hypot(x - px, y - py)
                if d < best_d:
                    best_d = d
                    best_pt = (px, py)
            # Small decorative mounting collar at base (24..27, 35..37) & mid band (26..28, 22)
            r_thresh = 0.92
            if 35 <= y <= 37 and 23 <= x <= 27:
                r_thresh = 1.25
            elif y == 22 and 25 <= x <= 28:
                r_thresh = 1.25
            if best_d <= r_thresh:
                hook_core[(x, y)] = (x - best_pt[0], y - best_pt[1])

    hook_outline = set()
    for (x, y) in hook_core:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in hook_core:
                hook_outline.add((nx, ny))

    for (x, y) in hook_outline:
        # Blend cleanly into tray rim where socket attaches
        if (x, y) in tray_mask and y >= 37 and x <= 24:
            continue
        put(img, x, y, yl[0])

    for (x, y), (ox, oy) in hook_core.items():
        dot = -0.65 * ox - 0.75 * oy
        if y == 22 and 26 <= x <= 27:
            put(img, x, y, yl[5] if x == 26 else yl[3])
        elif dot > 0.25:
            put(img, x, y, yl[5] if y < 14 or x == 26 else yl[4])
        elif dot > -0.2:
            put(img, x, y, yl[3])
        else:
            put(img, x, y, yl[2] if y < 20 else yl[1])

    # Brass suspension ring & crimson silk cord at top of coil
    put(img, 13, 7, yl[0])
    put(img, 14, 7, yl[4])
    put(img, 15, 7, yl[0])
    for sy in (8, 9, 10):
        put(img, 13, sy, rd[0])
        put(img, 14, sy, rd[3] if sy > 8 else rd[4])
        put(img, 15, sy, rd[0])
    put(img, 12, 10, rd[1])
    put(img, 16, 10, rd[1])

    # 4. Thick terracotta incense coil hanging in three widening turns
    def coil_point(t):
        theta = 2.0 * math.pi * t - 0.5 * math.pi
        rx = 2.35 + 2.75 * t
        ry = 0.40 * rx
        y_ax = 11.4 + 6.95 * t
        px = tray_cx + rx * math.cos(theta)
        py = y_ax + ry * math.sin(theta)
        return px, py, theta

    t_max = 2.53
    n_steps = 760
    all_samples = []
    for i in range(n_steps + 1):
        t = t_max * i / n_steps
        px, py, th = coil_point(t)
        all_samples.append((t, px, py, th))

    # Precompute full-curve core membership so continuous turn joints have no seam lines
    segments = [
        ("B0", 0.00, 0.25, False),
        ("B1", 0.75, 1.25, False),
        ("B2", 1.75, 2.25, False),
        ("F1", 0.25, 0.75, True),
        ("F2", 1.25, 1.75, True),
        ("F3", 2.25, t_max, True),
    ]
    # Order back-to-front: back half-turns first, then front half-turns top to bottom
    draw_order = ["B0", "B1", "B2", "F1", "F2", "F3"]

    seg_cores = {}
    all_core_t = {}
    r_tube = 1.12

    for name, t0, t1, is_front in segments:
        sub = [s for s in all_samples if t0 - 0.01 <= s[0] <= t1 + 0.01]
        core = {}
        for y in range(8, 36):
            for x in range(2, 27):
                best_d = 99.0
                best_s = None
                for s in sub:
                    d = math.hypot(x - s[1], y - s[2])
                    if d < best_d:
                        best_d = d
                        best_s = s
                if best_d <= r_tube:
                    core[(x, y)] = (best_s[0], x - best_s[1], y - best_s[2], is_front)
                    all_core_t.setdefault((x, y), []).append(best_s[0])
        seg_cores[name] = core

    for name in draw_order:
        core = seg_cores[name]
        # 4-neighbor pixel-art outline around this segment
        for (x, y), (t_val, _, _, _) in core.items():
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if (nx, ny) in core:
                    continue
                # Suppress internal cap seam where segment joins smoothly to adjacent t
                other_ts = all_core_t.get((nx, ny), [])
                if any(abs(ot - t_val) < 0.22 for ot in other_ts):
                    continue
                # At the very glowing tip, keep outer tip un-outlined on left/front so it glows
                if t_val > 2.48 and nx <= x:
                    continue
                put(img, nx, ny, br[0])

        # Shade thick terracotta cord interior
        for (x, y), (t_val, ox, oy, is_front) in core.items():
            if t_val >= 2.505:
                # Glowing hot ember tip & ash speck directly above tray ash pile
                put(img, x, y, cn[5] if x <= 11 else yl[5])
            elif t_val >= 2.47:
                put(img, x, y, or_r[4] if oy < 0 else rd[3])
            elif t_val >= 2.435:
                put(img, x, y, br[1] if oy >= 0 else br[2])
            else:
                dot = -0.58 * ox - 0.82 * oy
                grain = 0.22 * math.sin(t_val * 34.0)
                if is_front:
                    val = 4.15 + 1.55 * dot - 0.05 * (x - tray_cx) + grain
                    idx = max(1, min(6, int(round(val))))
                else:
                    val = 2.85 + 1.15 * dot - 0.04 * (x - tray_cx) + grain
                    idx = max(1, min(4, int(round(val))))
                put(img, x, y, br[idx])

    return img


def draw_prayer_slippers():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    cd = RAMP["cedar"]
    or_r = RAMP["orange"]
    yl = RAMP["yellow"]
    rd = RAMP["red"]
    pv = RAMP["pavement"]

    # 1. Ground contact shadow beneath shallow cedar case
    for x in range(3, 29):
        put(img, x, 15, pv[1] if x in (3, 4, 27, 28) else pv[0])
    put(img, 2, 14, pv[1])
    put(img, 29, 14, pv[1])

    # 2. Shallow open cedar case (3/4 top-down view with cutaway front lip)
    # Outer cedar outline
    for x in range(3, 29):
        put(img, x, 1, cd[0])
        put(img, x, 14, cd[0])
    for y in range(2, 14):
        put(img, 2, y, cd[0])
        put(img, 29, y, cd[0])

    # Top plane of back cedar rim (y=2) & inner back wall face (y=3)
    for x in range(3, 29):
        if x < 15:
            top_c = cd[5] if x in (8, 13) else cd[6]
        elif x < 23:
            top_c = cd[4] if x == 19 else cd[5]
        else:
            top_c = cd[4]
        put(img, x, 2, top_c)
        if 4 <= x <= 27:
            put(img, x, 3, cd[2] if x < 18 else cd[3])

    # Left & right side walls (top rims & inner 3/4 wall thicknesses)
    for y in range(2, 11):
        put(img, 3, y, cd[6] if y < 7 else cd[5])
        put(img, 28, y, cd[5] if y < 6 else cd[4])
        if 3 <= y <= 9:
            put(img, 4, y, cd[1] if y < 6 else cd[2])    # Left inner wall in shadow
            put(img, 27, y, cd[4] if y < 7 else cd[3])   # Right inner wall catches top-left light

    # Recessed dark cedar interior floor (x=5..26, y=4..11)
    for y in range(4, 12):
        for x in range(5, 27):
            if y == 4 or x in (5, 15):
                put(img, x, y, cd[1])
            elif (x + y) % 7 == 0:
                put(img, x, y, cd[3])
            else:
                put(img, x, y, cd[2])

    # Front wall high corner shoulders (x=3..4 and x=27..28, y=10..13) + stepped cutaway bevels (x=5, x=26)
    for x in (3, 4):
        put(img, x, 10, cd[6])
        put(img, x, 11, cd[4])
        put(img, x, 12, cd[4] if x == 3 else cd[3])
        put(img, x, 13, cd[3])
    for x in (27, 28):
        put(img, x, 10, cd[5])
        put(img, x, 11, cd[3])
        put(img, x, 12, cd[3] if x == 27 else cd[2])
        put(img, x, 13, cd[2])

    # Cutaway notch inner bevel edges at x=5 and x=26
    put(img, 5, 10, cd[0])
    put(img, 5, 11, cd[1])
    put(img, 26, 10, cd[0])
    put(img, 26, 11, cd[4])

    # Cutaway low front lip across x=5..26 (top edge at y=12, shallow front face at y=13)
    for x in range(5, 27):
        put(img, x, 12, cd[5] if x < 19 else cd[4])
        if x < 14:
            put(img, x, 13, cd[4] if x % 5 != 0 else cd[3])
        else:
            put(img, x, 13, cd[3] if x < 22 else cd[2])

    # 3. Two broad saffron felt slippers side by side with upturned red toes rising above cutaway lip
    def draw_slipper(x0, is_right=False):
        hi_top = or_r[5] if is_right else yl[4]
        rows = {
            3: [None, None, or_r[0], or_r[0], or_r[0], or_r[0], or_r[0], None, None],
            4: [None, or_r[0], or_r[5], or_r[0], or_r[0], or_r[0], or_r[3], or_r[0], None],
            5: [or_r[0], or_r[5], or_r[4], or_r[1], or_r[1], or_r[0], or_r[3], or_r[2], or_r[0]],
            6: [or_r[0], hi_top, or_r[5], or_r[5], or_r[4], or_r[4], or_r[3], or_r[2], or_r[0]],
            7: [or_r[0], or_r[5], or_r[5], or_r[4], or_r[4], or_r[3], or_r[3], or_r[2], or_r[0]],
            8: [or_r[0], or_r[4], or_r[4], rd[0], rd[0], rd[0], or_r[3], or_r[1], or_r[0]],
            9: [or_r[0], or_r[3], rd[0], rd[5], rd[5], rd[4], rd[0], or_r[1], or_r[0]],
            10: [None, rd[0], rd[4], rd[5], rd[4], rd[3], rd[2], rd[0], None],
            11: [None, rd[0], rd[3], rd[4], rd[3], rd[2], rd[1], rd[0], None],
            12: [None, None, rd[0], rd[2], rd[2], rd[1], rd[0], None, None],
        }
        for y, cols in rows.items():
            for dx, col in enumerate(cols):
                if col is not None:
                    put(img, x0 + dx, y, col)

        # Subtle cast shadow from projecting upturned red toe onto cutaway cedar lip
        put(img, x0 + 7, 12, cd[2])
        for sx in range(x0 + 3, x0 + 7):
            put(img, sx, 13, cd[2] if not is_right else cd[1])

    draw_slipper(6, is_right=False)   # Left broad saffron slipper
    draw_slipper(17, is_right=True)   # Right broad saffron slipper

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-scallop-lamp", 32, 32, draw_scallop_lamp),
        ("fa-temple-incense-coil", 32, 48, draw_incense_coil),
        ("fa-temple-prayer-slippers", 32, 16, draw_prayer_slippers),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()