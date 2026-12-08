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
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def bezier_point_and_tangent(p0, p1, p2, p3, t):
    u = 1.0 - t
    bx = (u ** 3) * p0[0] + 3 * (u ** 2) * t * p1[0] + 3 * u * (t ** 2) * p2[0] + (t ** 3) * p3[0]
    by = (u ** 3) * p0[1] + 3 * (u ** 2) * t * p1[1] + 3 * u * (t ** 2) * p2[1] + (t ** 3) * p3[1]
    tx = 3 * (u ** 2) * (p1[0] - p0[0]) + 6 * u * t * (p2[0] - p1[0]) + 3 * (t ** 2) * (p3[0] - p2[0])
    ty = 3 * (u ** 2) * (p1[1] - p0[1]) + 6 * u * t * (p2[1] - p1[1]) + 3 * (t ** 2) * (p3[1] - p2[1])
    mag = math.hypot(tx, ty) or 1.0
    return bx, by, tx / mag, ty / mag


def draw_spiral_shell_retort():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    px = img.load()

    pavement = PAL["pavement"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    glass = PAL["glass"]
    wood = PAL["wood"]
    brass = PAL["floorwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # 1. Opaque soft contact shadows on floor under tripod, burner, and spout tip
    for y in range(27, 31):
        for x in range(1, 22):
            dx = (x - 10.5) / 9.8
            dy = (y - 28.8) / 1.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(px, w, h, x, y, pavement[0] if d2 < 0.48 else pavement[1])

    for y in range(29, 31):
        for x in range(26, 30):
            dx = (x - 28.0) / 2.1
            dy = (y - 29.4) / 1.1
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                put_px(px, w, h, x, y, pavement[0] if d2 < 0.4 else pavement[1])

    # 2. Back tripod ring arc and rear-right iron leg (higher termination for 3/4 depth)
    for x in range(3, 19):
        dx = (x - 10.5) / 7.6
        if abs(dx) <= 1.0:
            y_back = int(round(18.2 - 1.8 * math.sqrt(1.0 - dx * dx)))
            put_px(px, w, h, x, y_back - 1, steel[0])
            put_px(px, w, h, x, y_back, steel[2])

    for y in range(19, 27):
        put_px(px, w, h, 14, y, steel[0])
        put_px(px, w, h, 15, y, steel[1] if y > 22 else steel[2])
        put_px(px, w, h, 16, y, steel[0])
    put_px(px, w, h, 15, 26, steel[0])
    put_px(px, w, h, 16, 26, steel[0])

    # 3. Tiny copper/brass spirit burner centered under the tripod ring
    # Reservoir body (3/4 squat cylinder)
    draw.rectangle([9, 27, 13, 30], fill=brass[0])
    for y in range(28, 30):
        put_px(px, w, h, 8, y, brass[0])
        put_px(px, w, h, 9, y, brass[4])
        put_px(px, w, h, 10, y, brass[3])
        put_px(px, w, h, 11, y, brass[3])
        put_px(px, w, h, 12, y, brass[2])
        put_px(px, w, h, 13, y, brass[1])
        put_px(px, w, h, 14, y, brass[0])
    put_px(px, w, h, 9, 28, brass[5])
    # Top 3/4 plane of burner reservoir
    put_px(px, w, h, 8, 27, brass[0])
    put_px(px, w, h, 9, 27, brass[5])
    put_px(px, w, h, 10, 27, brass[4])
    put_px(px, w, h, 11, 27, brass[3])
    put_px(px, w, h, 12, 27, brass[3])
    put_px(px, w, h, 13, 27, brass[2])
    put_px(px, w, h, 14, 27, brass[0])
    # Steel wick collar
    put_px(px, w, h, 10, 26, steel[0])
    put_px(px, w, h, 11, 26, steel[4])
    put_px(px, w, h, 12, 26, steel[0])

    # 4. Tiny burner flame licking upward beneath the iron ring & shell bulb
    flame_pixels = [
        (10, 25, orange[3]), (11, 25, yellow[5]), (12, 25, orange[2]),
        (9, 24, orange[2]), (10, 24, orange[4]), (11, 24, yellow[5]), (12, 24, yellow[4]), (13, 24, orange[1]),
        (9, 23, orange[2]), (10, 23, yellow[4]), (11, 23, yellow[5]), (12, 23, orange[4]), (13, 23, orange[2]),
        (10, 22, orange[3]), (11, 22, yellow[4]), (12, 22, orange[2]),
    ]
    for fx, fy, fcol in flame_pixels:
        put_px(px, w, h, fx, fy, fcol)

    # 5. Long curved glass alchemy retort neck bending smoothly down to the right
    p0 = (16.2, 11.2)
    p1 = (22.5, 8.6)
    p2 = (26.4, 13.4)
    p3 = (28.1, 24.5)
    samples = []
    steps = 220
    for i in range(steps + 1):
        t = i / steps
        bx, by, tx, ty = bezier_point_and_tangent(p0, p1, p2, p3, t)
        rad = 1.25 + 1.85 * ((1.0 - t) ** 1.1)
        samples.append((t, bx, by, tx, ty, rad))

    neck_info = {}
    for y in range(6, 27):
        for x in range(15, 31):
            if y > 25:
                continue
            best_d = 999.0
            best_item = None
            for item in samples:
                t, bx, by, tx, ty, rad = item
                d = math.hypot(x - bx, y - by)
                if d - rad < best_d:
                    best_d = d - rad
                    best_item = (d, item)
            if best_item is not None:
                d, (t, bx, by, tx, ty, rad) = best_item
                if d <= rad:
                    neck_info[(x, y)] = (d, t, bx, by, tx, ty, rad)

    for (x, y), (d, t, bx, by, tx, ty, rad) in neck_info.items():
        is_border = False
        for nx_n, ny_n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_n, ny_n) not in neck_info:
                is_border = True
                break
        if is_border:
            # Open bore pixel at the very spout tip
            if y == 25 and x == 28:
                put_px(px, w, h, x, y, glass[1])
            else:
                put_px(px, w, h, x, y, glass[0])
        else:
            d_signed = (x - bx) * ty - (y - by) * tx
            s = max(-1.0, min(1.0, d_signed / max(0.5, rad)))
            nx3 = s * ty
            ny3 = -s * tx
            nz3 = math.sqrt(max(0.0, 1.0 - s * s))
            lit = nx3 * (-0.45) + ny3 * (-0.65) + nz3 * 0.61
            if lit > 0.72:
                col = glass[6]
            elif lit > 0.58:
                col = glass[5]
            elif lit > 0.42:
                col = glass[4]
            elif lit > 0.25:
                col = glass[3]
            elif abs(s) > 0.65:
                col = glass[4]
            else:
                col = glass[2]
            put_px(px, w, h, x, y, col)

    # Tiny gleaming distillate droplet poised at the spout opening
    put_px(px, w, h, 28, 24, glass[5])
    put_px(px, w, h, 28, 26, glass[5])
    put_px(px, w, h, 28, 27, glass[6])
    put_px(px, w, h, 27, 26, glass[0])
    put_px(px, w, h, 29, 26, glass[0])
    put_px(px, w, h, 27, 27, glass[0])
    put_px(px, w, h, 29, 27, glass[0])
    put_px(px, w, h, 28, 28, glass[0])

    # 6. Pale spiral shell bulb (smooth calcareous shell coiled into upper-right neck)
    cx, cy = 10.5, 12.8
    shell_mask = set()
    for y in range(5, 21):
        for x in range(3, 19):
            dx = x - cx
            dy = y - cy
            rx = 7.2 + (0.65 if dx > 0 else 0.0)
            ry = 6.9
            if (dx / rx) ** 2 + (dy / ry) ** 2 <= 1.0:
                shell_mask.add((x, y))

    # Flared right shell aperture collar gripping the glass neck base
    collar_pixels = set()
    for y in range(8, 15):
        for x in (16, 17):
            shell_mask.add((x, y))
            collar_pixels.add((x, y))

    sx, sy = 10.2, 13.7
    for (x, y) in shell_mask:
        is_edge = False
        for nx_n, ny_n in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx_n, ny_n) not in shell_mask:
                is_edge = True
                break

        if (x, y) in collar_pixels:
            if y in (8, 14) or x == 17 and y in (8, 14):
                put_px(px, w, h, x, y, cream[0])
            elif x == 17:
                put_px(px, w, h, x, y, cream[0] if y > 12 else cream[2])
            else:
                if y == 9:
                    put_px(px, w, h, x, y, cream[6])
                elif y <= 11:
                    put_px(px, w, h, x, y, cream[5])
                elif y == 12:
                    put_px(px, w, h, x, y, cream[3])
                else:
                    put_px(px, w, h, x, y, cream[2])
            continue

        if is_edge:
            put_px(px, w, h, x, y, cream[0])
            continue

        dx = (x - cx) / 7.4
        dy = (y - cy) / 6.9
        nz = math.sqrt(max(0.05, 1.0 - min(0.95, dx * dx + dy * dy)))
        lit = dx * (-0.52) + dy * (-0.62) + nz * 0.59
        if dy < -0.22:
            lit += 0.10  # emphasize visible 3/4 upper dorsal plane

        ux = x - sx
        uy = (y - sy) * 1.08
        r = math.hypot(ux, uy)
        ang = math.atan2(uy, ux)
        ang_cw = ang if ang >= 0.0 else ang + 2.0 * math.pi
        spiral_pos = (r - 0.55) / 3.35 - ang_cw / (2.0 * math.pi)
        frac = spiral_pos - math.floor(spiral_pos)

        is_suture = (r < 1.05) or (r < 5.65 and (frac < 0.15 or frac > 0.88))
        whorl_bulge = math.sin(max(0.0, min(1.0, (frac - 0.15) / 0.73)) * math.pi) if not is_suture else -0.3
        rib = 0.05 * math.sin(ang_cw * 7.0) if r >= 3.0 else 0.0
        val = lit + 0.13 * whorl_bulge + rib

        if is_suture:
            if r < 1.05 or val < 0.35:
                col = cream[0]
            elif val < 0.65:
                col = cream[1]
            else:
                col = cream[2]
        else:
            if val > 0.84:
                col = cream[6]
            elif val > 0.66:
                col = cream[5]
            elif val > 0.48:
                col = cream[4]
            elif val > 0.30:
                col = cream[3]
            elif val > 0.14:
                col = cream[2]
            else:
                col = cream[1]

        # Subtle warm bounce light on bottom of shell above flame
        if y == 18 and 9 <= x <= 12 and not is_suture:
            col = cream[4]

        put_px(px, w, h, x, y, col)

    # 7. Upper shell lip tubulure & snug cork stopper (showing 3/4 oval top plane)
    # Shell lip collar around cork base (y = 5..6)
    put_px(px, w, h, 8, 6, cream[0])
    put_px(px, w, h, 9, 6, cream[5])
    put_px(px, w, h, 10, 6, cream[4])
    put_px(px, w, h, 11, 6, cream[3])
    put_px(px, w, h, 12, 6, cream[2])
    put_px(px, w, h, 13, 6, cream[0])

    # Cork stopper (y = 2..5)
    for x in range(10, 13):
        put_px(px, w, h, x, 2, wood[0])
    # Cork 3/4 lit top oval plane (y = 3)
    put_px(px, w, h, 9, 3, wood[0])
    put_px(px, w, h, 10, 3, wood[6])
    put_px(px, w, h, 11, 3, wood[6])
    put_px(px, w, h, 12, 3, wood[5])
    put_px(px, w, h, 13, 3, wood[0])
    # Cork tapered cylinder front (y = 4..5)
    for y in (4, 5):
        put_px(px, w, h, 9, y, wood[0])
        put_px(px, w, h, 10, y, wood[5])
        put_px(px, w, h, 11, y, wood[4])
        put_px(px, w, h, 12, y, wood[2])
        put_px(px, w, h, 13, y, wood[0])

    # 8. Front iron tripod ring wrapping across lower shell bulb + two front splayed iron legs
    # Front-left leg
    for y in range(19, 29):
        t = (y - 19) / 9.0
        lx = int(round(4.2 - 1.5 * t))
        put_px(px, w, h, lx - 1, y, steel[0])
        put_px(px, w, h, lx, y, steel[4] if y < 24 else steel[3])
        put_px(px, w, h, lx + 1, y, steel[0])
    put_px(px, w, h, 1, 28, steel[0])
    put_px(px, w, h, 2, 28, steel[3])
    for x in range(1, 4):
        put_px(px, w, h, x, 29, steel[0])

    # Front-right leg
    for y in range(19, 29):
        t = (y - 19) / 9.0
        rx_l = int(round(16.8 + 1.5 * t))
        put_px(px, w, h, rx_l - 1, y, steel[0])
        put_px(px, w, h, rx_l, y, steel[3] if y < 24 else steel[2])
        put_px(px, w, h, rx_l + 1, y, steel[0])
    put_px(px, w, h, 19, 28, steel[2])
    put_px(px, w, h, 20, 28, steel[0])
    for x in range(18, 21):
        put_px(px, w, h, x, 29, steel[0])

    # Front iron ring arc wrapping visibly over the shell waist
    for x in range(3, 19):
        dx = (x - 10.5) / 7.6
        if abs(dx) <= 1.0:
            y_mid = int(round(18.2 + 2.0 * math.sqrt(1.0 - dx * dx)))
            put_px(px, w, h, x, y_mid - 1, steel[0])
            if x <= 5:
                bar_col = steel[3]
            elif x <= 8:
                bar_col = steel[5] if x in (6, 7) else steel[4]
            elif x <= 13:
                bar_col = steel[3]
            else:
                bar_col = steel[2] if x <= 16 else steel[1]
            put_px(px, w, h, x, y_mid, bar_col)
            put_px(px, w, h, x, y_mid + 1, steel[0])

    put_px(px, w, h, 2, 18, steel[0])
    put_px(px, w, h, 2, 19, steel[0])
    put_px(px, w, h, 19, 18, steel[0])
    put_px(px, w, h, 19, 19, steel[0])

    return img


def draw_wax_disc(px, w, h, cx, cy, variant):
    red = PAL["red"]
    x0 = int(cx - 8.5)
    y0 = int(cy - 2.5)

    # Clean 18x6 pixel-art 3/4 oval (row widths: 8, 14, 18, 18, 14, 8) + 2px vertical cylinder wall
    r_top = {}
    r_bot = {}
    for col in range(18):
        if col in (0, 1, 16, 17):
            r_top[col], r_bot[col] = 2, 3
        elif col in (2, 3, 4, 13, 14, 15):
            r_top[col], r_bot[col] = 1, 4
        else:
            r_top[col], r_bot[col] = 0, 5

    mask = set()
    for col in range(18):
        for r in range(r_top[col], r_bot[col] + 3):
            mask.add((col, r))

    for (col, r) in mask:
        gx, gy = x0 + col, y0 + r
        # 4-neighbor outer silhouette & bottom contact outline
        is_outline = False
        for nc, nr in ((col - 1, r), (col + 1, r), (col, r - 1), (col, r + 1)):
            if (nc, nr) not in mask:
                is_outline = True
                break
        if is_outline:
            put_px(px, w, h, gx, gy, red[0])
            continue

        # 1px vertical cylinder side wall above the bottom dark outline
        if r == r_bot[col] + 1:
            if col <= 2:
                c = red[2]
            elif col <= 6:
                c = red[3]
            elif col <= 11:
                c = red[2]
            else:
                c = red[1]
            put_px(px, w, h, gx, gy, c)
            continue

        # Front bevel rim separating flat lit top face from vertical cylinder wall
        if r == r_bot[col]:
            if col <= 7:
                c = red[5] if col == (5 + (variant % 2)) else red[4]
            elif col <= 12:
                c = red[3]
            else:
                c = red[2]
            put_px(px, w, h, gx, gy, c)
            continue

        # Flat lit top face pressed with a round circular seal mark + raised center crest
        if r == 1:
            # Back smooth raised wax collar
            if col == 6:
                c = red[5]
            elif col <= 8:
                c = red[4]
            elif col <= 11:
                c = red[3]
            else:
                c = red[2]
        elif r == 2:
            # Smooth side collar + top arc of recessed round seal ring
            if col <= 3:
                c = red[5] if (col == 2 and variant == 3) else red[4]
            elif col == 4:
                c = red[2]
            elif col <= 12:
                c = red[1]
            elif col == 13:
                c = red[2]
            elif col == 14:
                c = red[3]
            else:
                c = red[2]
        elif r == 3:
            # Left/right recessed seal arcs + raised stamped central emblem
            if col <= 3:
                c = red[4]
            elif col == 4:
                c = red[1]
            elif col == 5:
                c = red[2]
            elif col == 6:
                c = red[1]
            elif col == 7:
                c = red[5]
            elif col in (8, 9):
                c = red[4]
            elif col == 10:
                c = red[3]
            elif col == 11:
                c = red[1]
            elif col == 12:
                c = red[2]
            elif col == 13:
                c = red[4]  # inner right wall catching top-left light
            elif col == 14:
                c = red[3]
            else:
                c = red[2]
        else:
            # r == 4: bottom arc of recessed round seal ring
            if col == 5:
                c = red[2]
            elif col in (6, 7):
                c = red[1]
            elif col in (8, 9):
                c = red[2]
            elif col in (10, 11):
                c = red[1]
            else:
                c = red[4]  # bottom-right groove catch-light

        put_px(px, w, h, gx, gy, c)


def draw_red_wax_cake_stack():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    pavement = PAL["pavement"]

    # Soft opaque contact shadow under the bottom wax disc and slight right overhang
    for x in range(5, 22):
        put_px(px, w, h, x, 15, pavement[0] if 8 <= x <= 18 else pavement[1])
    for x in (3, 4, 21, 22, 23, 24):
        put_px(px, w, h, x, 14, pavement[1])
    put_px(px, w, h, 3, 13, pavement[1])
    put_px(px, w, h, 22, 13, pavement[1])

    # 4 flat round red wax discs stacked neatly with small horizontal offsets
    discs = [
        (12.5, 9.5, 0),
        (16.5, 7.5, 1),
        (13.5, 5.5, 2),
        (17.5, 3.5, 3),
    ]
    for cx, cy, idx in discs:
        draw_wax_disc(px, w, h, cx, cy, idx)

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for r, g, b, a in img.getdata():
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} found")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} not in locked palette")
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-spiral-shell-retort", (32, 32), draw_spiral_shell_retort()),
        ("fa-red-wax-cake-stack", (32, 16), draw_red_wax_cake_stack()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()