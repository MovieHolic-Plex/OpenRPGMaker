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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def bresenham(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    x, y = x0, y0
    while True:
        pts.append((x, y))
        if x == x1 and y == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x += sx
        if e2 <= dx:
            err += dx
            y += sy
    return pts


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


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def add_4neighbor_outline(img, coords, outline_col, overwrite_pred=None):
    coord_set = set(coords)
    to_draw = []
    for cx, cy in coord_set:
        for nx, ny in ((cx - 1, cy), (cx + 1, cy), (cx, cy - 1), (cx, cy + 1)):
            if 0 <= nx < img.width and 0 <= ny < img.height and (nx, ny) not in coord_set:
                cur = img.getpixel((nx, ny))
                if overwrite_pred is None:
                    if cur[3] == 0:
                        to_draw.append((nx, ny))
                else:
                    if overwrite_pred(nx, ny, cur):
                        to_draw.append((nx, ny))
    for nx, ny in to_draw:
        img.putpixel((nx, ny), outline_col)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_horseshoe_bread_oven():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    stone = PAL["stone"]
    cha = PAL["cha"]
    brick = PAL["brick"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    white = PAL["white"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Stone hearth plinth top plane + 2px front thickness + contact shadow
    apron_poly = [(6, 15), (17, 15), (27, 20), (19, 26), (6, 24), (2, 21)]
    hearth_top = set()
    for y in range(13, 28):
        for x in range(1, 29):
            # Rounded back-left under the clay dome + angled Southeast hearth apron
            in_back = ((x - 9.5) / 7.8) ** 2 + ((y - 19.3) / 4.8) ** 2 <= 1.0
            in_apron = point_in_poly(x + 0.5, y + 0.5, apron_poly)
            if in_back or in_apron:
                hearth_top.add((x, y))

    hearth_wall = set()
    for x, y in hearth_top:
        for dy in (1, 2):
            if (x, y + dy) not in hearth_top:
                hearth_wall.add((x, y + dy))

    hearth_all = hearth_top | hearth_wall

    # Soft opaque ground contact shadow under stone plinth
    for x, y in hearth_all:
        if (x, y + 1) not in hearth_all:
            put_px(img, x, y + 2, ink[0])
            put_px(img, x + 1, y + 2, pavement[0])
            if x >= 16:
                put_px(img, x, y + 3, pavement[0])

    # Render stone top surface with flagstone joints and top-left lighting
    for x, y in hearth_top:
        d_light = (x - 6) * 0.5 + (y - 16) * 0.7
        col = stone[5] if d_light < 10.5 else stone[4]
        # Front-left bevel highlight
        if (x - 1, y) not in hearth_top or (x, y + 1) not in hearth_top and x < 18:
            col = stone[6]
        # Flagstone mortar lines on apron
        if (x + y) % 6 == 0 or (x - 2 * y) % 7 == 0:
            col = stone[3]
        # Subtle ash/soot darkening right outside oven mouth
        if 15 <= x <= 20 and 20 <= y <= 23:
            col = stone[3] if (x + y) % 2 == 0 else stone[2]
        put_px(img, x, y, col)

    # Render 2px stone vertical thickness wall
    for x, y in hearth_wall:
        is_upper = (x, y - 1) in hearth_top
        if x < 19:
            col = stone[3] if is_upper else stone[2]
            if x in (6, 11, 16):
                col = stone[1]
        else:
            col = stone[2] if is_upper else stone[1]
            if x in (22, 25):
                col = stone[0]
        put_px(img, x, y, col)

    add_4neighbor_outline(
        img,
        hearth_all,
        stone[0],
        overwrite_pred=lambda nx, ny, cur: cur[3] == 0 or cur in (ink[0], pavement[0]),
    )

    # 2. Low clay bread oven shaped like a horseshoe arch seen from the side at an angle
    # Extruded horseshoe-arch vault from front-right facade (t=0) to rounded back-left apse (t=1)
    fx, fy = 17.4, 22.1
    bx, by = 7.4, 19.2
    oven_pixels = {}

    for y in range(7, 26):
        for x in range(2, 24):
            best = None
            # Sample along vault axis t in [0.0, 1.0]
            for ti in range(0, 45):
                t = ti / 44.0
                cx = fx + (bx - fx) * t
                cy = fy + (by - fy) * t
                # Smooth dome taper at the back end (horseshoe footprint rounded back)
                scale = math.sqrt(max(0.0, 1.0 - (max(0.0, (t - 0.55) / 0.45)) ** 2)) * 0.35 + 0.65
                if t > 0.85:
                    scale *= math.sqrt(max(0.0, 1.0 - ((t - 0.85) / 0.15) ** 2)) * 0.7 + 0.3

                # Local front-face coordinates (s across width, h vertical height above hearth)
                # s_axis = (+0.90, -0.44)
                dx = x - cx
                s = dx / 0.90
                y_base = cy - 0.44 * s
                h = y_base - y

                if h < -0.2:
                    continue

                # Horseshoe arch cross-section: widest around h = 3.8 * scale, pinches inward below
                hc = 3.6 * scale
                if h >= hc:
                    # Upper arch ellipse
                    ry = 7.7 * scale
                    rx = 4.9 * scale
                    if ry < 0.5 or rx < 0.5:
                        continue
                    dh = (h - hc) / ry
                    if dh > 1.0:
                        continue
                    half_w = rx * math.sqrt(max(0.0, 1.0 - dh * dh))
                else:
                    # Horseshoe inward pinch toward base piers
                    rx_mid = 4.9 * scale
                    rx_foot = 3.85 * scale
                    frac = max(0.0, h / max(0.01, hc))
                    half_w = rx_foot + (rx_mid - rx_foot) * math.sin(frac * math.pi * 0.5)

                if abs(s) <= half_w:
                    # Prefer frontmost surface (smallest t, or front facade t == 0)
                    if best is None or t < best[0]:
                        best = (t, s, h, half_w, hc, scale)

            if best is not None:
                oven_pixels[(x, y)] = best

    # Shade clay oven pixels with clear 3/4 top plane, horseshoe arch ring, and small arched opening
    clay_body_coords = set(oven_pixels.keys())
    for (x, y), (t, s, h, half_w, hc, scale) in oven_pixels.items():
        # Front horseshoe-arch facade (t near 0)
        dx_f = x - fx
        s_f = dx_f / 0.90
        y_base_f = fy - 0.44 * s_f
        h_f = y_base_f - y

        # Check if on the Southeast horseshoe-arch front wall
        in_front_arch = False
        if h_f >= -0.2:
            if h_f >= 3.6:
                dh_f = (h_f - 3.6) / 7.5
                hw_f = 4.85 * math.sqrt(max(0.0, 1.0 - dh_f * dh_f)) if dh_f <= 1.0 else -1.0
            else:
                frac_f = max(0.0, h_f / 3.6)
                hw_f = 3.8 + 1.05 * math.sin(frac_f * math.pi * 0.5)
            if hw_f > 0 and abs(s_f) <= hw_f:
                in_front_arch = True

        if in_front_arch:
            # Small horseshoe-arched opening inside the front wall
            if h_f >= 2.6:
                dh_o = (h_f - 2.6) / 3.2
                hw_o = 2.05 * math.sqrt(max(0.0, 1.0 - dh_o * dh_o)) if dh_o <= 1.0 else -1.0
            else:
                frac_o = max(0.0, h_f / 2.6)
                hw_o = 1.45 + 0.60 * math.sin(frac_o * math.pi * 0.5)

            if hw_o > 0 and abs(s_f) <= hw_o and h_f >= 0.0:
                # Deep dark oven interior (no bright mask mouth; tiny warm coal hint low inside)
                if x == 16 and y == 20:
                    col = brick[3]
                elif x == 17 and y == 20:
                    col = brick[1]
                elif y >= 21:
                    col = cha[1]
                else:
                    col = kuro[0]
            else:
                # Horseshoe arch ring (wedge voussoir bricks)
                ang = math.atan2(h_f - 2.8, s_f)
                sector = int((ang + math.pi) / (math.pi / 5.5))
                is_mortar = abs(((ang + math.pi) / (math.pi / 5.5)) - sector) < 0.13

                # Crease separating front horseshoe arch collar from side clay dome
                outer_dist = hw_f - abs(s_f)
                if is_mortar:
                    col = cha[1] if s_f > 0 else cha[2]
                elif outer_dist < 0.85 and s_f < -1.0:
                    col = cha[2]
                else:
                    # Lit from top-left: upper-left arch stones lighter, right pier darker
                    light = -0.45 * (s_f / 4.8) + 0.65 * ((h_f - 4.0) / 7.5)
                    if h_f > 5.8 and abs(s_f) < 1.8:
                        # Slight wood-smoke soot kiss right over top of small arch opening
                        col = cha[3] if y < 15 else cha[2]
                    elif light > 0.35:
                        col = cha[6]
                    elif light > 0.08:
                        col = cha[5]
                    elif light > -0.20:
                        col = cha[4]
                    elif light > -0.45:
                        col = cha[3]
                    else:
                        col = cha[2]
        else:
            # Curved clay dome / horseshoe vault body (top plane clearly visible above side wall)
            norm_s = s / max(0.5, half_w)
            norm_h = h / max(1.0, 11.2 * scale)
            # Top-left directional light on 3D vault normal
            light = 0.68 * norm_h - 0.38 * norm_s + 0.18 * (t - 0.4)
            if norm_h > 0.78 and norm_s < 0.15 and 0.25 <= t <= 0.82:
                col = cha[7] if (norm_h > 0.88 and t > 0.42) else cha[6]
            elif light > 0.48:
                col = cha[6]
            elif light > 0.30:
                col = cha[5]
            elif light > 0.12:
                col = cha[4]
            elif light > -0.05:
                col = cha[3]
            else:
                col = cha[2]

            # Subtle artisanal clay plaster texture & exposed red clay bricks on lower side wall
            if (x in (6, 7) and y == 17) or (x in (9, 10) and y == 20):
                col = brick[4] if (x % 2 == 0) else brick[3]
            elif (x == 8 and y == 17) or (x == 11 and y == 20):
                col = cha[1]
            elif y >= 22 and col == cha[3]:
                col = cha[2]

        put_px(img, x, y, col)

    # Dark clay base seam where oven meets stone hearth, plus full cha[0] silhouette outline
    add_4neighbor_outline(
        img,
        clay_body_coords,
        cha[0],
        overwrite_pred=lambda nx, ny, cur: cur[3] == 0 or (nx, ny) in hearth_all,
    )

    # 3. Top clay vent collar & curling smoke wisps
    vent_body = [(9, 8), (10, 8), (11, 8), (9, 9), (10, 9), (11, 9)]
    put_px(img, 9, 8, cha[6])
    put_px(img, 10, 8, kuro[0])
    put_px(img, 11, 8, kuro[0])
    put_px(img, 9, 9, cha[5])
    put_px(img, 10, 9, cha[4])
    put_px(img, 11, 9, cha[2])
    put_px(img, 8, 8, cha[0])
    put_px(img, 8, 9, cha[0])
    put_px(img, 12, 8, cha[0])
    put_px(img, 12, 9, cha[0])
    put_px(img, 9, 10, cha[3])
    put_px(img, 10, 10, cha[2])
    put_px(img, 11, 10, cha[1])

    smoke_px = {
        (10, 7): white[3],
        (11, 7): white[2],
        (10, 6): white[5],
        (11, 6): white[4],
        (11, 5): white[6],
        (12, 5): white[4],
        (13, 5): white[2],
        (11, 4): white[6],
        (12, 4): white[5],
        (13, 4): white[3],
        (12, 3): white[6],
        (13, 3): white[5],
        (14, 3): white[3],
        (15, 3): white[2],
        (14, 2): white[6],
        (15, 2): white[5],
        (16, 2): white[4],
        (17, 2): white[2],
    }
    for (sx, sy), scol in smoke_px.items():
        put_px(img, sx, sy, scol)

    add_4neighbor_outline(
        img,
        smoke_px.keys(),
        white[0],
        overwrite_pred=lambda nx, ny, cur: cur[3] == 0 and ny <= 7,
    )

    # 4. Wooden baker's peel at the small arched opening + plump golden round loaf
    peel_paddle_poly = [(17, 21), (21, 19), (25, 22), (21, 25)]
    peel_coords = set()
    for y in range(19, 27):
        for x in range(17, 27):
            if point_in_poly(x + 0.5, y + 0.5, peel_paddle_poly):
                peel_coords.add((x, y))
                col = cedar[5] if (x + y) < 42 else cedar[4]
                if y >= 24 or x >= 24:
                    col = wood[5]
                put_px(img, x, y, col)

    # Long peel handle extending down-right
    for hx, hy in bresenham(23, 23, 29, 28):
        peel_coords.add((hx, hy))
        put_px(img, hx, hy, cedar[5])
        if hx < 29:
            peel_coords.add((hx, hy + 1))
            put_px(img, hx, hy + 1, wood[4])

    # Small ground contact shadow under peel handle tip
    put_px(img, 28, 30, pavement[0])
    put_px(img, 29, 30, ink[0])

    add_4neighbor_outline(
        img,
        peel_coords,
        wood[0],
        overwrite_pred=lambda nx, ny, cur: not (16 <= nx <= 18 and 18 <= ny <= 21),
    )

    # Round crusty golden loaf sitting right on the wooden peel blade at the arched opening
    loaf_interior = {
        (20, 19): yellow[4],
        (21, 19): cream[5],
        (22, 19): orange[4],
        (19, 20): yellow[4],
        (20, 20): orange[4],
        (21, 20): cream[5],
        (22, 20): cream[4],
        (23, 20): orange[3],
        (19, 21): orange[4],
        (20, 21): orange[3],
        (21, 21): orange[3],
        (22, 21): orange[2],
        (23, 21): orange[2],
        (20, 22): orange[2],
        (21, 22): orange[2],
        (22, 22): orange[1],
    }
    for (lx, ly), lcol in loaf_interior.items():
        put_px(img, lx, ly, lcol)

    # Cast shadow of loaf onto peel blade
    put_px(img, 23, 23, wood[2])
    put_px(img, 24, 22, wood[2])

    add_4neighbor_outline(
        img,
        loaf_interior.keys(),
        orange[0],
        overwrite_pred=lambda nx, ny, cur: True,
    )

    return img


def draw_wood_beam(img, x0, y0, x1, y1, col_hi, col_lo, col_out, offset=(0, 1), overwrite_pred=None):
    core = set()
    ox, oy = offset
    for px, py in bresenham(x0, y0, x1, y1):
        put_px(img, px, py, col_hi)
        core.add((px, py))
        put_px(img, px + ox, py + oy, col_lo)
        core.add((px + ox, py + oy))
    add_4neighbor_outline(
        img,
        core,
        col_out,
        overwrite_pred=(lambda nx, ny, cur: True) if overwrite_pred is None else overwrite_pred,
    )
    return core


def draw_rush_backrest():
    random.seed(42)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    wood = PAL["wood"]
    cedar = PAL["cedar"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque contact shadows on the ground under the 4 A-frame feet & front ground rail
    # Front rail ground contact from far-left foot (2, 18) to near-left foot (10, 27)
    for px, py in bresenham(2, 20, 10, 29):
        put_px(img, px, py, ink[0])
        put_px(img, px + 1, py, pavement[0])
        put_px(img, px - 1, py, pavement[0])
    # Far rear prop foot ground shadow around (21, 18)
    for sx, sy, sc in (
        (20, 19, pavement[0]),
        (21, 19, ink[0]),
        (22, 19, ink[0]),
        (23, 19, pavement[0]),
        (21, 20, pavement[0]),
        (22, 20, pavement[0]),
    ):
        put_px(img, sx, sy, sc)
    # Near rear prop foot ground shadow around (29, 27)
    for sx, sy, sc in (
        (27, 28, pavement[0]),
        (28, 28, ink[0]),
        (29, 28, ink[0]),
        (30, 28, pavement[0]),
        (28, 29, ink[0]),
        (29, 29, ink[0]),
        (30, 29, pavement[0]),
    ):
        put_px(img, sx, sy, sc)

    # 2. Background / far wooden A-frame members (shaded slightly darker for clear depth separation)
    # Far horizontal folding brace peeking inside the hollow frame
    draw_wood_beam(img, 11, 13, 19, 13, wood[3], wood[2], wood[0], offset=(0, 1))
    # Far rear prop leg: crossed apex tip (12, 4) -> hinge (14, 6) -> ground foot (21, 18)
    draw_wood_beam(img, 12, 4, 21, 18, wood[4], wood[2], wood[0], offset=(1, 0))
    # Rear cross-brace connecting far rear leg to near rear leg in 3/4 depth
    draw_wood_beam(img, 18, 12, 26, 21, wood[4], wood[2], wood[0], offset=(0, 1))

    # 3. Stretched woven green rush mat (3/4 top-facing sloped plane on the A-frame)
    # Frame corners: Far-bottom (3, 17), Far-top (14, 6), Near-top (22, 15), Near-bottom (11, 26)
    mat_poly = [(2, 18), (14, 6), (22, 15), (10, 27)]
    mat_coords = set()
    for y in range(5, 28):
        for x in range(2, 23):
            if point_in_poly(x + 0.5, y + 0.5, mat_poly):
                mat_coords.add((x, y))
                # Local woven rush coordinates:
                # v_diag across width: x + y ranges from 20 (far-left rail) to 37 (near-right rail)
                # u_diag up slope: (16 - (y - x)) ranges from 0 (bottom crossbar) to 23 (top crossbar)
                v_idx = (x + y) - 20
                u_idx = 16 - (y - x)
                v_norm = max(0.0, min(1.0, v_idx / 17.0))
                u_norm = max(0.0, min(1.0, u_idx / 23.0))

                # Top-left directional illumination across the sloped rush mat
                light = (1.0 - v_norm) * 0.52 + u_norm * 0.48

                # Woven reed pattern: reeds run across width, crossed by 3 vertical warp twine seams
                reed_alt = (u_idx + (v_idx // 2)) % 2 == 0
                is_warp_twine = v_idx in (5, 9, 13) and (u_idx % 2 == 0)

                if u_idx <= 1 or u_idx >= 22:
                    # Stretched selvedge trim wrapped at top & bottom crossbars
                    col = straw[3] if light > 0.5 else straw[2]
                elif is_warp_twine:
                    col = straw[3] if light > 0.58 else (moss[2] if light > 0.35 else moss[1])
                else:
                    if light > 0.72:
                        col = moss[5] if reed_alt else moss[4]
                    elif light > 0.56:
                        col = moss[4] if reed_alt else foliage[5]
                    elif light > 0.40:
                        col = moss[3] if reed_alt else foliage[4]
                    elif light > 0.25:
                        col = moss[2] if reed_alt else foliage[3]
                    else:
                        col = moss[1] if reed_alt else moss[2]

                # Crisp shaded tuck right along the wooden side rails
                if v_idx <= 1 or v_idx >= 16:
                    col = moss[1]

                put_px(img, x, y, col)

    add_4neighbor_outline(img, mat_coords, moss[0])

    # 4. Wooden A-frame poles surrounding & stretching the rush mat
    # Far-left main wooden pole: ground foot (2, 18) -> hinge (14, 6) -> crossed tip (16, 4)
    draw_wood_beam(img, 2, 18, 16, 4, cedar[5], wood[4], wood[0], offset=(0, 1))

    # Bottom wooden crossbar (inset 1px from ground feet so feet clearly stand on ground)
    draw_wood_beam(img, 4, 17, 11, 25, wood[6], wood[3], wood[0], offset=(-1, 0))

    # Top wooden ridge crossbar stretching top of rush mat: (14, 6) -> (22, 15)
    draw_wood_beam(img, 14, 6, 22, 15, cedar[5], wood[4], wood[0], offset=(-1, 0))

    # Visible straw/hemp binding loops stretching the rush mat around top and bottom crossbars
    for bx, by in ((16, 8), (18, 10), (20, 13)):
        put_px(img, bx, by, straw[5])
        put_px(img, bx - 1, by + 1, straw[3])
    for bx, by in ((5, 19), (7, 21), (9, 23)):
        put_px(img, bx, by, straw[4])
        put_px(img, bx + 1, by - 1, straw[2])

    # 5. Foreground near wooden A-frame (unmistakable side-view 'A' triangle)
    # Near horizontal folding A-frame brace bar (with open air underneath!)
    draw_wood_beam(img, 15, 22, 26, 22, wood[5], wood[3], wood[0], offset=(0, 1))

    # Near rear prop wooden leg: crossed apex tip (20, 13) -> hinge (22, 15) -> ground foot (29, 27)
    draw_wood_beam(img, 20, 13, 29, 27, wood[5], wood[3], wood[0], offset=(-1, 0))

    # Near front leaning wooden pole: ground foot (10, 27) -> hinge (22, 15) -> crossed tip (24, 13)
    draw_wood_beam(img, 10, 27, 24, 13, cedar[5], wood[4], wood[0], offset=(0, 1))

    # Wooden peg pins on the near A-frame crossbar joints
    put_px(img, 15, 22, straw[4])
    put_px(img, 25, 22, straw[3])

    # Rope lashings at both crossed A-frame peaks
    for lx, ly, lcol in (
        (14, 6, straw[5]),
        (15, 6, straw[4]),
        (14, 7, straw[3]),
        (22, 15, straw[5]),
        (23, 15, straw[4]),
        (22, 16, straw[3]),
        (23, 16, straw[2]),
    ):
        put_px(img, lx, ly, lcol)

    return img


def main():
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-horseshoe-bread-oven": draw_horseshoe_bread_oven(),
        "fa-camp-rush-backrest": draw_rush_backrest(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()