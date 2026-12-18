import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE_RAMPS = {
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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(hex_str):
    r, g, b = hex_to_rgb(hex_str)
    return (r, g, b, 255)


RAMPS_RGBA = {
    name: [hex_to_rgba(c) for c in cols]
    for name, cols in PALETTE_RAMPS.items()
}

ALLOWED_RGBS = {
    hex_to_rgb(c)
    for cols in PALETTE_RAMPS.values()
    for c in cols
}


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGBS:
                    raise ValueError(
                        f"Color {(r, g, b)} at ({x}, {y}) is not in the locked palette"
                    )
    if opaque_count == 0:
        raise ValueError("Sprite has no opaque pixels")


def draw_giants_horseshoe():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    kuro = RAMPS_RGBA["kuro"]
    steel = RAMPS_RGBA["steel"]
    ink = RAMPS_RGBA["ink"]

    # Row-wise (outer_half_width, inner_half_width) around cx = 15.5 for the flat U-body top plane
    row_spans = {
        2: (5.5, 0.0),
        3: (8.5, 0.0),
        4: (10.5, 0.0),
        5: (11.5, 0.0),
        6: (12.5, 0.0),
        7: (13.0, 2.5),
        8: (13.5, 4.5),
        9: (13.5, 5.5),
        10: (13.5, 5.5),
        11: (13.5, 5.5),
        12: (13.5, 5.5),
        13: (13.5, 5.5),
        14: (13.5, 5.5),
        15: (13.0, 5.5),
        16: (13.0, 5.0),
        17: (12.5, 4.5),
        18: (12.0, 4.5),
        19: (11.5, 4.5),
    }

    top_u = [[False] * w for _ in range(h)]
    for y, (ohw, ihw) in row_spans.items():
        for x in range(w):
            dx = abs(x - 15.5)
            if ihw <= dx <= ohw:
                top_u[y][x] = True

    # Vertical 4px side & inner-arch front wall thickness
    side_wall = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            if not top_u[y][x]:
                for dy in range(1, 5):
                    if y - dy >= 0 and top_u[y - dy][x]:
                        side_wall[y][x] = True
                        break

    # Upturned thick front heels (left: x=4..11, right: x=20..27)
    heel_top = [[False] * w for _ in range(h)]
    heel_front = [[False] * w for _ in range(h)]
    for y in range(18, 21):
        for x in range(4, 12):
            if not (y == 18 and x == 4):
                heel_top[y][x] = True
        for x in range(20, 28):
            if not (y == 18 and x == 27):
                heel_top[y][x] = True

    for y in range(21, 28):
        for x in range(4, 12):
            if y == 27 and x in (4, 11):
                continue
            heel_front[y][x] = True
        for x in range(20, 28):
            if y == 27 and x in (20, 27):
                continue
            heel_front[y][x] = True

    def in_any_body(x, y):
        if not (0 <= x < w and 0 <= y < h):
            return False
        return top_u[y][x] or side_wall[y][x] or heel_top[y][x] or heel_front[y][x]

    def is_silver_shoulder(x, y):
        if not top_u[y][x]:
            return False
        if y < 5 or y > 16:
            return False
        dx = abs(x - 15.5)
        if y == 5 and dx < 8.0:
            return False
        if y == 6 and dx < 6.0:
            return False
        if y == 16 and dx < 6.0:
            return False
        # Leave 1px black-iron inner rim along the U opening
        _, ihw = row_spans[y]
        if ihw > 0 and dx < ihw + 1.0:
            return False
        return True

    # Ground contact shadow (opaque dark pixels underneath arch front wall, heels, and right side)
    for x in range(12, 21):
        for y in range(11, 15):
            if not in_any_body(x, y) and in_any_body(x, y - 1):
                put_px(img, x, y, ink[0])
    for x in range(5, 12):
        put_px(img, x, 28, ink[0])
    for x in range(21, 28):
        put_px(img, x, 28, ink[0])
    put_px(img, 11, 27, ink[0])
    put_px(img, 27, 27, ink[0])
    for y in range(18, 25):
        for x in range(27, 31):
            if not in_any_body(x, y) and (in_any_body(x - 1, y) or in_any_body(x, y - 1)):
                put_px(img, x, y, ink[0])

    # Render vertical side walls and inner-arch front thickness (black iron)
    for y in range(h):
        for x in range(w):
            if not side_wall[y][x] or heel_top[y][x] or heel_front[y][x]:
                continue
            is_border = any(
                not in_any_body(x + nx, y + ny)
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_border:
                put_px(img, x, y, kuro[0])
            else:
                # Inner arch wall vs outer branch side wall
                if 10 <= x <= 21 and y <= 13:
                    col = kuro[2] if x < 15 else kuro[1]
                elif x < 16:
                    col = kuro[3] if y < 20 else kuro[2]
                else:
                    col = kuro[2] if y < 20 else kuro[1]
                put_px(img, x, y, col)

    # Render flat U-body top plane (black iron toe + broad silver shoulders)
    for y in range(h):
        for x in range(w):
            if not top_u[y][x] or heel_top[y][x] or heel_front[y][x]:
                continue
            silver = is_silver_shoulder(x, y)
            # Check outer/top/inner top-plane edges
            edge_out = any(
                not in_any_body(x + nx, y + ny)
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            edge_top_drop = (y + 1 < h and not top_u[y + 1][x] and not heel_top[y + 1][x])

            if edge_out:
                put_px(img, x, y, steel[0] if silver else kuro[0])
                continue

            if silver:
                if x < 16:
                    # Left broad silver shoulder (strongly lit from top-left)
                    if x <= 4 and 6 <= y <= 13:
                        col = steel[6]
                    elif x <= 6 and y <= 14:
                        col = steel[5]
                    elif x <= 8:
                        col = steel[4]
                    else:
                        col = steel[3]
                else:
                    # Right broad silver shoulder (lit top/inner bevel, shaded right edge)
                    if x in (21, 22) and 6 <= y <= 10:
                        col = steel[6] if (x == 22 and y <= 7) else steel[5]
                    elif x <= 25 and y <= 14:
                        col = steel[4]
                    elif x <= 27:
                        col = steel[3]
                    else:
                        col = steel[2]
                put_px(img, x, y, col)
            else:
                if edge_top_drop and 11 <= x <= 20 and y <= 9:
                    # Crisp upper rim of inner toe arch
                    put_px(img, x, y, kuro[3] if x < 16 else kuro[2])
                elif y == 17 and ((4 <= x <= 11) or (20 <= x <= 27)):
                    # Concave crease right behind the upturned front heels
                    put_px(img, x, y, kuro[1])
                else:
                    # Forged black iron toe arch & inner rim
                    if y <= 4 and 9 <= x <= 15:
                        col = kuro[5] if y == 3 else kuro[4]
                    elif x < 16 and y <= 7:
                        col = kuro[4]
                    elif x < 19 and y <= 7:
                        col = kuro[3]
                    else:
                        col = kuro[2]
                    put_px(img, x, y, col)

    # Render thick upturned heels at the front (top facets + tall front block faces)
    for y in range(18, 28):
        for x in range(w):
            if not (heel_top[y][x] or heel_front[y][x]):
                continue
            left_heel = x < 16
            x0, x1 = (4, 11) if left_heel else (20, 27)
            is_outer = (
                x == x0
                or x == x1
                or (y == 27)
                or (y == 26 and x in (x0, x1))
                or not in_any_body(x, y + 1)
            )
            if is_outer:
                put_px(img, x, y, kuro[0])
                continue

            if heel_top[y][x]:
                if y == 18:
                    # Back step edge where heel turns upward above the flat branch
                    col = kuro[5] if (left_heel and x <= 8) else (kuro[4] if left_heel else kuro[3])
                elif y == 19:
                    col = kuro[4] if left_heel else kuro[3]
                else:
                    # Front top bevel ridge of upturned heel catching top light
                    col = kuro[5] if (left_heel and x <= 9) else kuro[4]
                put_px(img, x, y, col)
            else:
                # Tall vertical front face of the upturned thick heel (y=21..26)
                if y == 21:
                    col = kuro[4] if (left_heel and x <= 8) else kuro[3]
                elif y <= 23:
                    if left_heel:
                        col = kuro[3] if x <= 8 else kuro[2]
                    else:
                        col = kuro[2] if x <= 24 else kuro[1]
                elif y <= 25:
                    col = kuro[2] if (left_heel and x <= 8) else kuro[1]
                else:
                    col = kuro[1]
                put_px(img, x, y, col)

    # Subtle fuller groove shadow between the 3 square nail holes on each shoulder
    for gx, gy in ((6, 8), (6, 9), (5, 12), (5, 13)):
        put_px(img, gx, gy, steel[3])
        put_px(img, 31 - gx, gy, steel[2])

    # Punch 6 crisp 2x2 square nail holes on top (3 on left shoulder, 3 on right shoulder)
    left_holes = [(7, 6), (5, 10), (6, 14)]
    for hx, hy in left_holes:
        # Left branch hole
        put_px(img, hx, hy, kuro[0])
        put_px(img, hx + 1, hy, kuro[0])
        put_px(img, hx, hy + 1, kuro[0])
        put_px(img, hx + 1, hy + 1, kuro[1])
        put_px(img, hx + 2, hy + 1, steel[6])

        # Symmetric right branch hole
        rx = 30 - hx
        put_px(img, rx, hy, kuro[0])
        put_px(img, rx + 1, hy, kuro[0])
        put_px(img, rx, hy + 1, kuro[0])
        put_px(img, rx + 1, hy + 1, kuro[1])
        put_px(img, rx + 2, hy + 1, steel[5])

    return img


def draw_copper_bath_boiler_lid():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    orange = RAMPS_RGBA["orange"]
    aka = RAMPS_RGBA["aka"]

    # Precompute oval rim / rolled front lip vertical bounds across x=1..30
    y_bot = {}
    y_back = {}
    for x in range(1, 31):
        nx = (x - 15.5) / 14.6
        s = math.sqrt(max(0.0, 1.0 - nx * nx))
        yb = int(round(8.6 + 4.4 * s))
        yt = int(round(7.8 - 3.8 * s))
        y_bot[x] = min(13, yb)
        y_back[x] = max(4, yt)

    # 1. Soft opaque ground contact shadow under the rolled front lip
    for x in range(3, 30):
        sy = y_bot[x] + 1
        if sy <= 14:
            put_px(img, x, sy, aka[0])

    # 2. Oval base & rolled rim perimeter (before dome & front lip detailing)
    for x in range(1, 31):
        yt, yb = y_back[x], y_bot[x]
        for y in range(yt, yb + 1):
            if x in (1, 30) or y == yt or y == yb:
                put_px(img, x, y, orange[0])
            else:
                if x < 10:
                    put_px(img, x, y, orange[4] if y < yt + 2 else orange[3])
                elif x < 22:
                    put_px(img, x, y, orange[3])
                else:
                    put_px(img, x, y, orange[2] if y < yt + 2 else orange[1])

    # 3. Rising oval copper dome (x=3..28, y=3..10)
    for x in range(3, 29):
        dnx = (x - 15.5) / 12.7
        if abs(dnx) > 1.0:
            continue
        ds = math.sqrt(max(0.0, 1.0 - dnx * dnx))
        d_top = int(round(6.6 - 3.6 * ds))
        d_bot = int(round(6.8 + 3.4 * ds))
        for y in range(d_top, d_bot + 1):
            if y == d_top or x in (3, 28):
                put_px(img, x, y, orange[0])
                continue
            # Elliptical coordinates on the dome for top-left specular sheen & stepped crown
            lx = (x - 15.5) / 12.5
            ly = (y - 6.6) / 3.6
            r_ell = math.hypot(lx, ly)
            light = -0.58 * lx - 0.55 * ly + 0.60 * math.sqrt(max(0.0, 1.0 - min(1.0, r_ell * r_ell)))

            # Subtle concentric stamped washboiler dome ridge around r_ell ~ 0.72
            if 0.66 <= r_ell <= 0.78 and lx < 0.25 and ly < 0.35:
                light += 0.14

            if light > 0.78:
                col = orange[5]
            elif light > 0.58:
                col = orange[4]
            elif light > 0.36:
                col = orange[3]
            elif light > 0.16:
                col = orange[2]
            else:
                col = orange[1]
            put_px(img, x, y, col)

    # 4. Crisp rolled front lip wrapping across the front of the lid
    for x in range(2, 30):
        yb = y_bot[x]
        # Bottom copper outline of the rolled lip
        put_px(img, x, yb, orange[0])

        # Lower front curve of the rolled lip
        if yb - 1 >= y_back[x] + 1:
            if x < 10:
                col_low = orange[3]
            elif x < 20:
                col_low = orange[2]
            else:
                col_low = orange[1]
            put_px(img, x, yb - 1, col_low)

        # Bright specular upper bead of the rolled front lip
        if yb - 2 >= y_back[x] + 1:
            if 4 <= x <= 13:
                col_hi = orange[5]
            elif 14 <= x <= 21:
                col_hi = orange[4]
            elif x < 4:
                col_hi = orange[4]
            else:
                col_hi = orange[3] if x <= 26 else orange[2]
            put_px(img, x, yb - 2, col_hi)

        # Recessed crease between dome wall and rolled front lip
        if 4 <= x <= 27 and yb - 3 >= y_back[x] + 2:
            put_px(img, x, yb - 3, orange[1] if x <= 18 else orange[0])

    # Ensure outer left/right tip pixels stay cleanly outlined
    for x in (1, 30):
        for y in range(y_back[x], y_bot[x] + 1):
            put_px(img, x, y, orange[0])

    # 5. Chunky arched copper bridge handle on top of the oval dome (x=9..22, y=1..5)
    # Cast shadow on dome & open dark gap under the bridge arch
    for x in range(13, 19):
        put_px(img, x, 4, orange[0])
        put_px(img, x, 5, orange[1] if x >= 14 else orange[2])

    # Riveted mounting pads/feet on the dome (left x=9..12, right x=19..22)
    put_px(img, 9, 5, orange[0])
    put_px(img, 10, 5, orange[5])  # bright left copper rivet
    put_px(img, 11, 5, orange[3])
    put_px(img, 12, 5, orange[2])
    put_px(img, 9, 6, orange[1])
    put_px(img, 10, 6, orange[1])

    put_px(img, 19, 5, orange[1])
    put_px(img, 20, 5, orange[2])
    put_px(img, 21, 5, orange[4])  # right copper rivet
    put_px(img, 22, 5, orange[0])
    put_px(img, 20, 6, orange[1])
    put_px(img, 21, 6, orange[0])

    # Handle vertical posts at y=4
    put_px(img, 10, 4, orange[0])
    put_px(img, 11, 4, orange[4])
    put_px(img, 12, 4, orange[3])
    put_px(img, 19, 4, orange[2])
    put_px(img, 20, 4, orange[1])
    put_px(img, 21, 4, orange[0])

    # Handle chunky horizontal bridge front face at y=3
    put_px(img, 10, 3, orange[0])
    put_px(img, 11, 3, orange[4])
    for x in range(12, 16):
        put_px(img, x, 3, orange[3])
    for x in range(16, 20):
        put_px(img, x, 3, orange[2])
    put_px(img, 20, 3, orange[1])
    put_px(img, 21, 3, orange[0])

    # Handle chunky top plane at y=2
    put_px(img, 11, 2, orange[0])
    for x in range(12, 16):
        put_px(img, x, 2, orange[5])
    for x in range(16, 19):
        put_px(img, x, 2, orange[4])
    put_px(img, 19, 2, orange[3])
    put_px(img, 20, 2, orange[0])

    # Handle top outline at y=1
    for x in range(12, 20):
        put_px(img, x, 1, orange[0])

    return img


def build_elbow_samples(cx, cy, rx, ry, deg_start, deg_end, n_arc, ext_len, ext_dx, ext_dy):
    pts = []
    # Arc points from deg_start to deg_end
    for i in range(n_arc):
        t = i / (n_arc - 1)
        ang = math.radians(deg_start + t * (deg_end - deg_start))
        px = cx + rx * math.cos(ang)
        py = cy + ry * math.sin(ang)
        pts.append((px, py))
    # Straight collar extension at the end of the arc
    ex0, ey0 = pts[-1]
    n_ext = 18
    for j in range(1, n_ext + 1):
        f = (j / n_ext) * ext_len
        pts.append((ex0 + ext_dx * f, ey0 + ext_dy * f))

    # Compute cumulative normalized arc length s in [0, 1] and local unit tangents
    dists = [0.0]
    for i in range(1, len(pts)):
        d = math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1])
        dists.append(dists[-1] + d)
    total = dists[-1] if dists[-1] > 0 else 1.0

    samples = []
    for i, (px, py) in enumerate(pts):
        i0 = max(0, i - 1)
        i1 = min(len(pts) - 1, i + 1)
        tx = pts[i1][0] - pts[i0][0]
        ty = pts[i1][1] - pts[i0][1]
        tl = math.hypot(tx, ty) or 1.0
        samples.append((px, py, tx / tl, ty / tl, dists[i] / total))
    return samples


def evaluate_pipe_grid(w, h, samples, base_r, collar_s, collar_extra):
    mask = [[False] * w for _ in range(h)]
    info = [[None] * w for _ in range(h)]
    end_x, end_y, end_tx, end_ty, _ = samples[-1]
    end_vx, end_vy = -end_ty, end_tx
    r_end = base_r + collar_extra

    for y in range(h):
        for x in range(w):
            # Clip past the foreshortened away-facing right collar end plane
            along_end = (x - end_x) * end_tx + (y - end_y) * end_ty
            perp_end = (x - end_x) * end_vx + (y - end_y) * end_vy
            if along_end > 0:
                if abs(perp_end) > r_end:
                    continue
                max_bulge = 0.36 * math.sqrt(max(0.0, r_end * r_end - perp_end * perp_end))
                if along_end > max_bulge:
                    continue

            best_d = 999.0
            best_sample = None
            best_r = base_r
            for sx, sy, tx, ty, s in samples:
                loc_r = base_r + (collar_extra if s >= collar_s else 0.0)
                d = math.hypot(x - sx, y - sy)
                if d - loc_r < best_d - best_r:
                    best_d = d
                    best_sample = (sx, sy, tx, ty, s)
                    best_r = loc_r

            if best_sample is not None and best_d <= best_r:
                mask[y][x] = True
                info[y][x] = (best_d, best_r, best_sample)
    return mask, info


def shade_pipe_pixel(x, y, cell_info, seam_positions):
    d, loc_r, (sx, sy, _, _, s) = cell_info
    ox = (x - sx) / max(loc_r, 0.01)
    oy = (y - sy) / max(loc_r, 0.01)
    oz = math.sqrt(max(0.0, 1.0 - min(1.0, ox * ox + oy * oy)))

    # Top-left directional lighting
    dot = -0.46 * ox - 0.66 * oy + 0.59 * oz

    if dot > 0.84:
        idx = 6
    elif dot > 0.64:
        idx = 5
    elif dot > 0.40:
        idx = 4
    elif dot > 0.16:
        idx = 3
    elif dot > -0.08:
        idx = 2
    else:
        idx = 1

    # Flanged right-hand collar step highlight & groove
    if 0.82 <= s < 0.855:
        idx = max(1, idx - 1)
    elif s >= 0.855 and dot > 0.72:
        idx = min(7, idx + 1)

    # Segmented elbow gore seams wrapping around the curved back
    for sp in seam_positions:
        if abs(s - sp) < 0.020:
            idx = max(1, idx - 1)
        elif 0.020 <= (s - sp) < 0.042 and idx >= 3:
            idx = min(7, idx + 1)

    return idx


def draw_nested_iron_elbows():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    kuro = RAMPS_RGBA["kuro"]
    ink = RAMPS_RGBA["ink"]

    # Rear elbow pipe: broad curved back sweeping across top (y=2..12), right collar angled ENE,
    # lower-left end tucked behind the front elbow pipe
    rear_samples = build_elbow_samples(
        cx=18.0,
        cy=14.2,
        rx=8.2,
        ry=6.4,
        deg_start=-172.0,
        deg_end=-85.0,
        n_arc=65,
        ext_len=5.8,
        ext_dx=0.97,
        ext_dy=-0.18,
    )
    rear_mask, rear_info = evaluate_pipe_grid(
        w, h, rear_samples, base_r=3.95, collar_s=0.84, collar_extra=0.65
    )

    # Front nested elbow pipe: loosely nested in front, broad curved back on top-left/center,
    # right collar angled away-right, and front arm turning straight forward
    front_samples = build_elbow_samples(
        cx=16.5,
        cy=20.6,
        rx=8.4,
        ry=6.8,
        deg_start=-188.0,
        deg_end=-84.0,
        n_arc=70,
        ext_len=7.2,
        ext_dx=0.98,
        ext_dy=-0.10,
    )
    front_mask, front_info = evaluate_pipe_grid(
        w, h, front_samples, base_r=4.35, collar_s=0.84, collar_extra=0.65
    )

    # Forward-facing circular collar & dark circular mouth on the front elbow's forward end
    mouth_cx, mouth_cy = 11.2, 23.2
    mouth_rx, mouth_ry = 5.6, 5.2
    mouth_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            mr = math.hypot((x - mouth_cx) / mouth_rx, (y - mouth_cy) / mouth_ry)
            if mr <= 1.0:
                mouth_mask[y][x] = True

    def in_front_total(x, y):
        if not (0 <= x < w and 0 <= y < h):
            return False
        return front_mask[y][x] or mouth_mask[y][x]

    def in_any_pipe(x, y):
        if not (0 <= x < w and 0 <= y < h):
            return False
        return rear_mask[y][x] or front_mask[y][x] or mouth_mask[y][x]

    # 1. Ground contact shadow under front mouth, curved base, and resting right collar
    for y in range(1, h):
        for x in range(w):
            if not in_any_pipe(x, y):
                if (y >= 17 and in_front_total(x, y - 1)) or (
                    y >= 18 and x >= 10 and in_front_total(x - 1, y - 1)
                ):
                    if y <= 30:
                        put_px(img, x, y, ink[0])

    # 2. Draw rear elbow pipe
    for y in range(h):
        for x in range(w):
            if not rear_mask[y][x]:
                continue
            is_outline = any(
                not (0 <= x + nx < w and 0 <= y + ny < h and rear_mask[y + ny][x + nx])
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outline:
                put_px(img, x, y, kuro[0])
            else:
                idx = shade_pipe_pixel(x, y, rear_info[y][x], seam_positions=(0.30, 0.54))
                # Crevice ambient occlusion right behind the overlapping front elbow
                near_front = any(
                    in_front_total(x + nx, y + ny)
                    for nx in (-1, 0, 1)
                    for ny in (1, 2)
                )
                if near_front:
                    idx = max(1, idx - 2)
                put_px(img, x, y, kuro[idx])

    # 3. Draw front nested elbow pipe body
    for y in range(h):
        for x in range(w):
            if not front_mask[y][x]:
                continue
            is_outline = any(
                not in_front_total(x + nx, y + ny)
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outline:
                put_px(img, x, y, kuro[0])
            else:
                idx = shade_pipe_pixel(x, y, front_info[y][x], seam_positions=(0.28, 0.50, 0.70))
                put_px(img, x, y, kuro[idx])

    # 4. Stamp the single dark circular mouth facing forward & its thick flared iron collar
    for y in range(h):
        for x in range(w):
            if not mouth_mask[y][x]:
                continue
            mdx = (x - mouth_cx) / mouth_rx
            mdy = (y - mouth_cy) / mouth_ry
            mr = math.hypot(mdx, mdy)

            touches_outside = any(
                not in_front_total(x + nx, y + ny)
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            touches_mouth_edge = any(
                not (0 <= x + nx < w and 0 <= y + ny < h and mouth_mask[y + ny][x + nx])
                for nx, ny in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )

            if touches_outside:
                put_px(img, x, y, kuro[0])
            elif touches_mouth_edge:
                # Inner step seam where the flared front collar joins the front pipe cylinder
                put_px(img, x, y, kuro[2] if (mdx + mdy < 0.0) else kuro[1])
            elif mr <= 0.52:
                # Deep dark circular hollow mouth interior
                if mdx > 0.12 and mdy > 0.12 and mr > 0.34:
                    put_px(img, x, y, kuro[2])  # subtle lower-right inner cylinder bounce
                elif mdx + mdy > 0.10:
                    put_px(img, x, y, kuro[1])
                else:
                    put_px(img, x, y, kuro[0])
            elif mr <= 0.64:
                # Sharp inner circular bevel rim around the dark opening
                put_px(img, x, y, kuro[0] if (mdx + mdy < 0.15) else kuro[2])
            else:
                # Thick metallic front collar face around the circular mouth
                rim_light = -0.60 * mdx - 0.65 * mdy
                if rim_light > 0.52:
                    col = kuro[7]
                elif rim_light > 0.22:
                    col = kuro[6]
                elif rim_light > -0.10:
                    col = kuro[5]
                elif rim_light > -0.42:
                    col = kuro[4]
                else:
                    col = kuro[3]
                put_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-horseshoe", (32, 32), draw_giants_horseshoe),
        ("fa-copper-bath-boiler-lid", (32, 16), draw_copper_bath_boiler_lid),
        ("fa-nested-iron-elbows", (32, 32), draw_nested_iron_elbows),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()