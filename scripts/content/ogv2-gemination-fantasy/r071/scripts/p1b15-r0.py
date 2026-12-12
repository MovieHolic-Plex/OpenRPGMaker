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


PALETTE = {k: [hex_to_rgba(x) for x in v] for k, v in PALETTE_HEX.items()}
VALID_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PALETTE.values()
    for rgba in ramp
}


def col(ramp, idx):
    return PALETTE[ramp][idx]


def new_layer(w=32, h=32):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def put_px(img, x, y, rgba):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), rgba)


def get_px(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def paste_layer(dst, src):
    w, h = dst.size
    sp = src.load()
    dp = dst.load()
    for y in range(h):
        for x in range(w):
            px = sp[x, y]
            if px[3] == 255:
                dp[x, y] = px


def outline_4conn(layer, outline_rgba):
    w, h = layer.size
    out = new_layer(w, h)
    sp = layer.load()
    op = out.load()
    for y in range(h):
        for x in range(w):
            if sp[x, y][3] == 255:
                op[x, y] = sp[x, y]
            else:
                if (
                    (x > 0 and sp[x - 1, y][3] == 255)
                    or (x + 1 < w and sp[x + 1, y][3] == 255)
                    or (y > 0 and sp[x, y - 1][3] == 255)
                    or (y + 1 < h and sp[x, y + 1][3] == 255)
                ):
                    op[x, y] = outline_rgba
    return out


def sample_quad_bezier(p0, p1, p2, steps=140):
    pts = []
    dx_avg = p2[0] - p0[0]
    dy_avg = p2[1] - p0[1]
    len_avg = math.hypot(dx_avg, dy_avg) or 1.0
    tx_avg, ty_avg = dx_avg / len_avg, dy_avg / len_avg
    n1 = (-ty_avg, tx_avg)
    n2 = (ty_avg, -tx_avg)
    dot1 = n1[0] * (-0.65) + n1[1] * (-0.76)
    dot2 = n2[0] * (-0.65) + n2[1] * (-0.76)
    sign = 1.0 if dot1 >= dot2 else -1.0

    for i in range(steps + 1):
        t = i / steps
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        tx = 2.0 * mt * (p1[0] - p0[0]) + 2.0 * t * (p2[0] - p1[0])
        ty = 2.0 * mt * (p1[1] - p0[1]) + 2.0 * t * (p2[1] - p1[1])
        tl = math.hypot(tx, ty) or 1.0
        tx /= tl
        ty /= tl
        nx = sign * (-ty)
        ny = sign * tx
        pts.append((t, bx, by, nx, ny))
    return pts


def draw_yucca_blade(p0, p1, p2, r_base, r_mid, lower_shade=False):
    layer = new_layer()
    pts = sample_quad_bezier(p0, p1, p2, steps=150)

    def half_width(t):
        if t < 0.32:
            k = t / 0.32
            return r_base + (r_mid - r_base) * math.sin(k * math.pi * 0.5)
        k = (t - 0.32) / 0.68
        return max(0.42, r_mid * ((1.0 - k) ** 0.85))

    for y in range(1, 31):
        for x in range(1, 31):
            best_d2 = 1e9
            best = None
            for item in pts:
                dx = x - item[1]
                dy = y - item[2]
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best = item
            dist = math.sqrt(best_d2)
            t, bx, by, nx, ny = best
            w = half_width(t)
            if dist <= w:
                signed = (x - bx) * nx + (y - by) * ny
                u = signed / max(w, 0.5)
                if t > 0.90:
                    c_px = col("midori", 6 if not lower_shade else 5)
                elif lower_shade:
                    if u > 0.38:
                        c_px = col("midori", 5)
                    elif u > -0.15:
                        c_px = col("midori", 3)
                    elif u > -0.60:
                        c_px = col("midori", 2)
                    else:
                        c_px = col("midori", 1)
                else:
                    if u > 0.45:
                        c_px = col("midori", 6)
                    elif u > 0.12:
                        c_px = col("midori", 5)
                    elif u > -0.25:
                        c_px = col("midori", 4)
                    elif u > -0.65:
                        c_px = col("midori", 3)
                    else:
                        c_px = col("midori", 2)
                put_px(layer, x, y, c_px)

    # Ensure continuous spine all the way to the sharp terminal point
    prev_ix, prev_iy = None, None
    for t, bx, by, _, _ in pts:
        ix, iy = int(round(bx)), int(round(by))
        if 1 <= ix <= 30 and 1 <= iy <= 30:
            if get_px(layer, ix, iy)[3] == 0:
                shade = 6 if t > 0.85 and not lower_shade else (4 if not lower_shade else 3)
                put_px(layer, ix, iy, col("midori", shade))
            if prev_ix is not None and abs(ix - prev_ix) == 1 and abs(iy - prev_iy) == 1:
                if get_px(layer, ix, prev_iy)[3] == 0 and get_px(layer, prev_ix, iy)[3] == 0:
                    put_px(layer, prev_ix, iy, col("midori", 4 if not lower_shade else 3))
            prev_ix, prev_iy = ix, iy

    tip_x, tip_y = int(round(p2[0])), int(round(p2[1]))
    put_px(layer, tip_x, tip_y, col("midori", 7 if not lower_shade else 6))
    return outline_4conn(layer, col("midori", 0))


def build_fallen_sunbleached_yucca():
    canvas = new_layer()

    # 1. Soft opaque contact shadow on the ground beneath trunk and lower fan
    sh_draw = ImageDraw.Draw(canvas)
    sh_draw.ellipse([2, 23, 17, 27], fill=col("soil", 1))
    sh_draw.ellipse([13, 24, 26, 28], fill=col("soil", 1))
    sh_draw.ellipse([4, 23, 16, 26], fill=col("soil", 0))
    sh_draw.ellipse([14, 24, 23, 27], fill=col("soil", 0))

    # 2. Short scaly sunbleached yucca trunk lying on the sand (3/4 top-down)
    trunk = new_layer()
    for x in range(3, 15):
        y_mid = 19.6 - (x - 3) * 0.13
        ry = 4.35 if x > 4 else 3.8
        for y in range(13, 26):
            v = (y - y_mid) / ry
            if -1.0 <= v <= 1.0:
                # Base sunbleached top plane vs shaded front cylinder face
                if v <= -0.35:
                    idx = 6 if (x + y) % 3 != 0 else 5
                elif v <= 0.0:
                    idx = 5
                elif v <= 0.38:
                    idx = 4 if x % 2 == 0 else 3
                elif v <= 0.72:
                    idx = 2
                else:
                    idx = 1

                # Imbricated yucca bark scale pattern
                row = int(round((v + 1.0) * 2.3))
                sc_x = (x + (row % 2) * 2) % 3
                if sc_x == 0:
                    idx = max(1, idx - 1)
                elif sc_x == 1 and v < 0.25:
                    idx = min(6, idx + 1)

                put_px(trunk, x, y, col("cedar", idx))

    # Broken/weathered left base cross-section & fibrous woody stub
    for y in range(17, 24):
        put_px(trunk, 3, y, col("cedar", 4 if y < 20 else 2))
        if 18 <= y <= 22:
            put_px(trunk, 2, y, col("cedar", 5 if y == 18 else (3 if y != 20 else 2)))
    put_px(trunk, 4, 19, col("cedar", 3))
    put_px(trunk, 4, 20, col("cedar", 2))
    put_px(trunk, 2, 23, col("cedar", 2))

    paste_layer(canvas, outline_4conn(trunk, col("cedar", 0)))

    # 3. Sunbleached dry reflexed skirt collar at the sideways crown transition
    skirt = new_layer()
    skirt_pixels = [
        (13, 14, 5), (14, 14, 5), (12, 15, 5), (13, 15, 4), (14, 15, 4),
        (13, 16, 5), (14, 16, 4), (15, 16, 3), (12, 17, 4), (13, 17, 3),
        (14, 17, 4), (15, 17, 3), (13, 18, 3), (14, 18, 3), (15, 18, 2),
        (12, 19, 3), (13, 19, 2), (14, 19, 2), (15, 19, 2), (13, 20, 2),
        (14, 20, 2), (15, 20, 1), (12, 21, 2), (13, 21, 1), (14, 21, 1),
        (13, 22, 1), (14, 22, 1),
    ]
    for sx, sy, s_idx in skirt_pixels:
        put_px(skirt, sx, sy, col("straw", s_idx))
    paste_layer(canvas, outline_4conn(skirt, col("straw", 0)))

    # 4. Thick blue-green living yucca blades spreading in a single pointed fan
    blades_spec = [
        # Back outer fan blades
        ((15.0, 20.0), (17.5, 24.0), (19.0, 27.0), 1.3, 1.6, True),
        ((15.0, 15.5), (16.5, 9.0), (18.0, 3.0), 1.3, 1.6, False),
        ((15.2, 19.5), (20.5, 23.5), (25.0, 26.0), 1.4, 1.8, True),
        ((15.2, 16.0), (19.5, 9.8), (24.0, 5.0), 1.4, 1.8, False),
        # Mid primary long fan blades
        ((15.5, 18.6), (22.0, 20.2), (28.0, 21.0), 1.5, 1.95, True),
        ((15.5, 16.8), (22.0, 12.8), (28.0, 10.0), 1.5, 1.95, False),
        ((15.5, 17.6), (22.5, 16.6), (29.0, 16.0), 1.6, 2.05, False),
        # Shorter 3/4 top-plane central crown blades
        ((15.0, 18.5), (18.8, 19.2), (22.0, 19.0), 1.3, 1.6, False),
        ((15.0, 16.8), (18.5, 14.6), (22.0, 13.0), 1.3, 1.6, False),
    ]
    for p0, p1, p2, rb, rm, low in blades_spec:
        paste_layer(canvas, draw_yucca_blade(p0, p1, p2, rb, rm, lower_shade=low))

    # Vivid blue-green glaucous sheen accents on the top-lit blades (teal ramp inside midori outline)
    teal_accents = [
        (17, 7, 3), (17, 8, 3), (20, 8, 4), (21, 7, 4), (19, 9, 3),
        (22, 12, 4), (23, 11, 4), (24, 11, 3), (20, 13, 3),
        (23, 15, 4), (24, 15, 4), (25, 15, 3), (21, 16, 3), (22, 16, 3),
        (18, 14, 4), (19, 14, 3), (18, 18, 3), (19, 18, 2),
        (21, 19, 2), (23, 20, 2), (20, 22, 2),
    ]
    for ax, ay, tidx in teal_accents:
        if get_px(canvas, ax, ay)[3] == 255 and get_px(canvas, ax, ay) != col("midori", 0):
            put_px(canvas, ax, ay, col("teal", tidx))

    return canvas


def build_streambed_slate_fin():
    canvas = new_layer()

    # 1. Ground contact shadow beneath the common buried streambed base
    sh_draw = ImageDraw.Draw(canvas)
    sh_draw.ellipse([4, 25, 27, 29], fill=col("asphalt", 1))
    sh_draw.ellipse([6, 26, 25, 28], fill=col("kuro", 0))

    # 2. Two dark slate blades leaning apart from a common base
    slate = new_layer()
    sd = ImageDraw.Draw(slate)

    # Left leaning slate fin + common base mass
    sd.polygon(
        [(4, 6), (7, 4), (10, 6), (13, 11), (15, 20), (15, 25), (8, 25), (4, 20), (3, 11)],
        fill=col("kuro", 2),
    )
    # Right leaning slate fin + common base mass
    sd.polygon(
        [(21, 6), (25, 5), (28, 8), (28, 13), (26, 20), (23, 25), (16, 25), (16, 20), (18, 12)],
        fill=col("kuro", 2),
    )
    # Fused common base saddle at y=20..25 (leaving V-notch open above y=20)
    sd.rectangle([10, 21, 21, 25], fill=col("kuro", 2))
    sd.rectangle([13, 20, 18, 24], fill=col("kuro", 1))

    # Left Fin — Front face (shaded stepped slate)
    sd.polygon(
        [(3, 11), (5, 13), (12, 12), (14, 24), (8, 25), (4, 20)],
        fill=col("kuro", 3),
    )
    sd.polygon(
        [(5, 18), (12, 17), (14, 25), (8, 25), (4, 20)],
        fill=col("kuro", 2),
    )
    sd.polygon(
        [(8, 21), (14, 20), (15, 25), (8, 25)],
        fill=col("kuro", 1),
    )

    # Left Fin — Inner right V-cleft wall (turned away from top-left light)
    sd.polygon(
        [(10, 6), (13, 11), (15, 20), (13, 21), (12, 12)],
        fill=col("kuro", 1),
    )

    # Left Fin — 3/4 Slanted Top Plane (about 38% of height, catching top-left light)
    sd.polygon(
        [(4, 6), (7, 4), (10, 6), (12, 12), (5, 13), (3, 10)],
        fill=col("kuro", 4),
    )
    sd.polygon(
        [(4, 6), (7, 4), (9, 6), (9, 10), (5, 11), (3, 10)],
        fill=col("kuro", 5),
    )
    # Cleavage step ridges & highlights on Left Fin
    sd.line([(4, 6), (7, 4), (10, 6)], fill=col("kuro", 6))
    sd.line([(3, 10), (5, 13), (11, 12)], fill=col("kuro", 6))
    sd.line([(4, 15), (11, 14)], fill=col("kuro", 1))
    sd.line([(4, 16), (11, 15)], fill=col("kuro", 4))
    sd.line([(5, 19), (12, 18)], fill=col("kuro", 1))
    sd.line([(6, 20), (12, 19)], fill=col("kuro", 3))

    # Right Fin — Broad Front-Right Face (shaded darker on right/bottom)
    sd.polygon(
        [(19, 12), (25, 14), (28, 12), (26, 20), (23, 25), (16, 25), (16, 20)],
        fill=col("kuro", 2),
    )
    sd.polygon(
        [(20, 17), (27, 16), (26, 20), (23, 25), (16, 25), (17, 20)],
        fill=col("kuro", 1),
    )

    # Right Fin — Inner-Left V-cleft wall (upper part lit by top-left, lower under pebble shaded)
    sd.polygon(
        [(21, 6), (19, 12), (18, 14), (17, 11)],
        fill=col("kuro", 4),
    )
    sd.polygon(
        [(18, 13), (19, 14), (17, 21), (16, 20)],
        fill=col("kuro", 1),
    )

    # Right Fin — 3/4 Slanted Top Plane (35-40% of fin height)
    sd.polygon(
        [(21, 6), (25, 5), (28, 8), (28, 12), (25, 14), (19, 12)],
        fill=col("kuro", 4),
    )
    sd.polygon(
        [(21, 6), (25, 5), (26, 8), (23, 11), (19, 12)],
        fill=col("kuro", 5),
    )
    # Cleavage step ridges & highlights on Right Fin
    sd.line([(21, 6), (25, 5), (27, 7)], fill=col("kuro", 6))
    sd.line([(19, 12), (25, 14), (28, 12)], fill=col("kuro", 5))
    put_px(slate, 20, 12, col("kuro", 6))
    put_px(slate, 21, 13, col("kuro", 6))
    put_px(slate, 24, 14, col("kuro", 6))
    sd.line([(19, 16), (26, 17)], fill=col("kuro", 1))
    sd.line([(19, 17), (26, 18)], fill=col("kuro", 3))
    sd.line([(18, 20), (25, 21)], fill=col("kuro", 0))
    sd.line([(18, 21), (24, 22)], fill=col("kuro", 2))

    # Carve clean V-cleft opening down to y=19 so the pebble sits high in the V
    for y in range(0, 20):
        left_lim = 10 + (y - 6) * 0.36
        right_lim = 21 - (y - 6) * 0.36
        for x in range(0, 32):
            if left_lim < x < right_lim:
                slate.putpixel((x, y), (0, 0, 0, 0))

    outlined_slate = outline_4conn(slate, col("kuro", 0))
    paste_layer(canvas, outlined_slate)

    # 3. Single pale round river pebble cradled high in the V between the slate blades
    pebble = new_layer()
    cx, cy = 15.5, 11.2
    rx, ry = 4.1, 3.45
    for y in range(7, 16):
        for x in range(11, 21):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            r2 = nx * nx + ny * ny
            if r2 <= 1.0:
                nz = math.sqrt(max(0.0, 1.0 - r2))
                # Top-left 3/4 directional illumination
                lum = nx * (-0.48) + ny * (-0.58) + nz * 0.66
                if lum > 0.78:
                    c_idx = 6
                elif lum > 0.56:
                    c_idx = 5
                elif lum > 0.34:
                    c_idx = 4
                elif lum > 0.12:
                    c_idx = 3
                elif lum > -0.10:
                    c_idx = 2
                else:
                    c_idx = 1
                put_px(pebble, x, y, col("concrete", c_idx))

    # Extra crisp top-left river-worn specular glint
    put_px(pebble, 14, 9, col("concrete", 6))
    put_px(pebble, 15, 9, col("concrete", 6))
    put_px(pebble, 13, 10, col("concrete", 6))

    paste_layer(canvas, outline_4conn(pebble, col("concrete", 0)))

    # Subtle front-ridge overlap from both slate blades pinching/cradling the pebble
    pinch_pixels = [
        (11, 11, col("kuro", 6)), (11, 12, col("kuro", 5)), (12, 12, col("kuro", 0)),
        (12, 13, col("kuro", 3)), (12, 14, col("kuro", 0)),
        (20, 11, col("kuro", 5)), (20, 12, col("kuro", 5)), (19, 12, col("kuro", 0)),
        (19, 13, col("kuro", 2)), (19, 14, col("kuro", 0)),
    ]
    for px_x, px_y, p_col in pinch_pixels:
        put_px(canvas, px_x, px_y, p_col)

    # 4. Damp streambed silt & tiny gravel collar hugging the common buried base
    collar = new_layer()
    collar_pts = [
        (6, 25, 3), (7, 25, 4), (8, 25, 3), (7, 26, 2), (8, 26, 3), (9, 26, 4),
        (10, 25, 3), (10, 26, 2), (11, 26, 3), (12, 26, 4), (13, 25, 3), (13, 26, 2),
        (14, 26, 2), (15, 26, 3), (16, 26, 2), (17, 26, 1), (18, 25, 2), (18, 26, 2),
        (19, 26, 3), (20, 26, 2), (21, 25, 2), (21, 26, 1), (22, 25, 3), (22, 26, 2),
        (23, 25, 2), (24, 25, 1), (23, 26, 1),
    ]
    for gx, gy, g_idx in collar_pts:
        put_px(collar, gx, gy, col("flagstone", g_idx))
    paste_layer(canvas, outline_4conn(collar, col("flagstone", 0)))

    return canvas


def draw_pleated_leaf(p0, p1, p2, w_max):
    layer = new_layer()
    pts = sample_quad_bezier(p0, p1, p2, steps=150)

    for y in range(1, 31):
        for x in range(1, 31):
            best_d2 = 1e9
            best = None
            for item in pts:
                dx = x - item[1]
                dy = y - item[2]
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best = item
            dist = math.sqrt(best_d2)
            t, bx, by, nx, ny = best
            w = max(0.45, 0.9 * (1.0 - t) + w_max * math.sin(math.pi * (t ** 0.68)))
            if dist <= w:
                signed = (x - bx) * nx + (y - by) * ny
                u = signed / max(w, 0.6)
                # Parallel longitudinal pleat folds + 3/4 top-left lighting
                pleat = math.cos(u * 2.85 * math.pi)
                light = 0.35 * u + 0.55 * pleat
                if u < -0.72:
                    idx = 1
                elif light > 0.52:
                    idx = 6 if (u > 0.15 and t < 0.75) else 5
                elif light > 0.16:
                    idx = 4
                elif light > -0.22:
                    idx = 3
                else:
                    idx = 2
                put_px(layer, x, y, col("foliage", idx))

    tip_x, tip_y = int(round(p2[0])), int(round(p2[1]))
    put_px(layer, tip_x, tip_y, col("foliage", 5))
    return outline_4conn(layer, col("foliage", 0))


def draw_curling_burgundy_petal(p0, p1, p2, r_mid):
    layer = new_layer()
    pts = sample_quad_bezier(p0, p1, p2, steps=130)

    for y in range(1, 31):
        for x in range(1, 31):
            best_d2 = 1e9
            best = None
            for item in pts:
                dx = x - item[1]
                dy = y - item[2]
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best = item
            dist = math.sqrt(best_d2)
            t, bx, by, nx, ny = best
            w = max(0.45, r_mid * math.sin(math.pi * (0.15 + 0.78 * t)))
            if dist <= w:
                signed = (x - bx) * nx + (y - by) * ny
                u = signed / max(w, 0.5)
                if u > 0.35 and 0.18 < t < 0.78:
                    idx = 4
                elif u > -0.10:
                    idx = 3
                elif u > -0.55:
                    idx = 2
                else:
                    idx = 1
                put_px(layer, x, y, col("maple", idx))

    prev_ix, prev_iy = None, None
    for t, bx, by, _, _ in pts:
        ix, iy = int(round(bx)), int(round(by))
        if 1 <= ix <= 30 and 1 <= iy <= 30:
            if get_px(layer, ix, iy)[3] == 0:
                put_px(layer, ix, iy, col("maple", 3 if t < 0.7 else 2))
            if prev_ix is not None and abs(ix - prev_ix) == 1 and abs(iy - prev_iy) == 1:
                if get_px(layer, ix, prev_iy)[3] == 0 and get_px(layer, prev_ix, iy)[3] == 0:
                    put_px(layer, prev_ix, iy, col("maple", 2))
            prev_ix, prev_iy = ix, iy

    return outline_4conn(layer, col("maple", 0))


def build_wild_ladys_slipper():
    canvas = new_layer()

    # 1. Ground contact shadow under rooted base, lower leaf, and overhanging yellow bloom
    sh_draw = ImageDraw.Draw(canvas)
    sh_draw.ellipse([4, 25, 22, 29], fill=col("soil", 1))
    sh_draw.ellipse([5, 26, 20, 28], fill=col("soil", 0))
    sh_draw.ellipse([21, 24, 29, 28], fill=col("soil", 1))
    sh_draw.ellipse([23, 25, 27, 27], fill=col("soil", 0))

    # 2. Two broad pleated green leaves spreading from the lower stem
    leaf_left = draw_pleated_leaf((8.0, 22.5), (4.0, 18.0), (2.0, 11.0), 3.85)
    paste_layer(canvas, leaf_left)

    leaf_low = draw_pleated_leaf((8.5, 23.0), (15.0, 22.8), (22.0, 25.0), 4.0)
    paste_layer(canvas, leaf_low)

    # 3. Far-side burgundy sepal tip curling back behind the floral collar
    back_petal = draw_curling_burgundy_petal((17.5, 8.5), (21.5, 5.5), (19.0, 3.0), 1.35)
    paste_layer(canvas, back_petal)

    # 4. Arching green stem rising from rooted base up to nodding bloom
    stem = new_layer()
    stem_pts = sample_quad_bezier((7.5, 25.5), (9.5, 11.5), (16.2, 8.8), steps=120)
    for y in range(6, 28):
        for x in range(5, 19):
            best_d2 = 1e9
            best = None
            for item in stem_pts:
                dx = x - item[1]
                dy = y - item[2]
                d2 = dx * dx + dy * dy
                if d2 < best_d2:
                    best_d2 = d2
                    best = item
            dist = math.sqrt(best_d2)
            t, bx, by, nx, ny = best
            if dist <= 1.12:
                signed = (x - bx) * nx + (y - by) * ny
                put_px(stem, x, y, col("foliage", 5 if signed >= 0.0 else 2))
    paste_layer(canvas, outline_4conn(stem, col("foliage", 0)))

    # 5. Rooted soil crown & small spreading root tendrils at stem base
    roots = new_layer()
    root_pixels = [
        (6, 25, 3), (7, 25, 4), (8, 25, 3), (9, 25, 2),
        (5, 26, 3), (6, 26, 4), (7, 26, 3), (8, 26, 2), (9, 26, 2), (10, 26, 1),
        (5, 27, 2), (7, 27, 2), (8, 27, 1), (10, 27, 1), (7, 28, 1),
    ]
    for rx_i, ry_i, r_idx in root_pixels:
        put_px(roots, rx_i, ry_i, col("soil", r_idx))
    paste_layer(canvas, outline_4conn(roots, col("soil", 0)))

    # 6. Three burgundy petals curling back toward the rooted stem
    petal_lower = draw_curling_burgundy_petal((16.5, 11.8), (13.8, 16.5), (11.0, 16.0), 1.45)
    paste_layer(canvas, petal_lower)

    petal_dorsal = draw_curling_burgundy_petal((17.0, 8.5), (15.0, 2.6), (10.2, 5.2), 1.85)
    paste_layer(canvas, petal_dorsal)

    petal_lateral = draw_curling_burgundy_petal((15.8, 9.6), (9.8, 7.6), (7.5, 11.5), 1.65)
    paste_layer(canvas, petal_lateral)

    # 7. One large yellow slipper-shaped bloom projecting beyond the two pleated leaves
    slipper = new_layer()
    for x in range(15, 30):
        s = (x - 15.0) / 14.0
        # Sculpted slipper profile: heel at x=15..18, instep opening at x=18..21, bulbous toe at x=22..29
        if s < 0.15:
            k = s / 0.15
            y_top = 11.2 - 2.0 * math.sqrt(max(0.0, k))
            y_bot = 14.5 + 2.8 * math.sqrt(max(0.0, k))
        elif s < 0.45:
            k = (s - 0.15) / 0.30
            y_top = 9.2 + 0.8 * math.sin(k * math.pi)
            y_bot = 17.3 + 2.3 * k
        elif s < 0.85:
            k = (s - 0.45) / 0.40
            y_top = 9.8 + 1.2 * k
            y_bot = 19.6 + 0.5 * math.sin(k * math.pi)
        else:
            k = (s - 0.85) / 0.15
            mid_toe = 15.3
            span = 4.3 * math.sqrt(max(0.0, 1.0 - k * k))
            y_top = mid_toe - span
            y_bot = mid_toe + span

        y_min = int(math.ceil(y_top))
        y_max = int(math.floor(y_bot))
        height = max(1.0, y_bot - y_top)
        for y in range(y_min, y_max + 1):
            v = (y - y_top) / height  # 0.0 at top plane -> 1.0 at sole
            # 3/4 top plane (~38% of height) vs plump curved front/lower wall
            if v < 0.22:
                idx = 5 if (0.48 <= s <= 0.82) else 4
            elif v < 0.42:
                idx = 5 if (0.52 <= s <= 0.78 and y <= 13) else 4
            elif v < 0.68:
                idx = 3
            elif v < 0.86:
                idx = 2
            else:
                idx = 1

            # Subtle inflated pouch contour veins along the mid-belly
            if 0.45 <= v <= 0.78 and (x + y) % 4 == 0 and 18 <= x <= 27:
                idx = max(1, idx - 1)

            put_px(slipper, x, y, col("yellow", idx))

    # Carve & shade the 3/4 oval slipper orifice (pouch opening) on the upper-back top plane
    orifice_dark = [(19, 11), (20, 11)]
    orifice_wall = [(18, 11), (21, 11), (19, 10), (20, 10), (19, 12), (20, 12)]
    orifice_rim = [(17, 10), (18, 9), (19, 9), (20, 9), (21, 10), (17, 11), (18, 10)]
    for ox, oy in orifice_rim:
        put_px(slipper, ox, oy, col("yellow", 5))
    for ox, oy in orifice_wall:
        put_px(slipper, ox, oy, col("yellow", 1))
    for ox, oy in orifice_dark:
        put_px(slipper, ox, oy, col("yellow", 0))
    # Authentic burgundy nectar-guide speckles on the inner slipper lip
    put_px(slipper, 18, 12, col("maple", 2))
    put_px(slipper, 21, 12, col("maple", 2))

    # Glossy top-left highlight on the bulbous projecting slipper toe
    for hx, hy in [(23, 11), (24, 11), (25, 11), (24, 12), (25, 12), (26, 12)]:
        put_px(slipper, hx, hy, col("yellow", 5))

    paste_layer(canvas, outline_4conn(slipper, col("yellow", 0)))

    return canvas


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected size (32, 32), got {img.size}")

    px = img.load()
    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = {
        "fa-fallen-sunbleached-yucca": build_fallen_sunbleached_yucca(),
        "fa-streambed-slate-fin": build_streambed_slate_fin(),
        "fa-wild-ladys-slipper": build_wild_ladys_slipper(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()