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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put_px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put_px(img, x, y, color)


def is_mask_boundary(mask, x, y):
    if (x, y) not in mask:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi + 1e-9) + xi):
            inside = not inside
        j = i
    return inside


def poly_mask(poly, w, h):
    m = set()
    for y in range(h):
        for x in range(w):
            if point_in_poly(x + 0.5, y + 0.5, poly):
                m.add((x, y))
    return m


def draw_shell_horn_stand():
    """fa-pirate-shell-horn-stand (32x32):
    A wide pink scallop shell cradles a brass speaking trumpet on two teak feet,
    with the flared bell tilted toward the viewer.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    pink = PAL["pink"]
    kinari = PAL["kinari"]
    yellow = PAL["yellow"]

    # 1. Soft opaque contact shadow under teak feet and low shell hinge
    hline(img, 5, 26, 27, asphalt[1])
    hline(img, 4, 27, 28, asphalt[1])
    hline(img, 5, 26, 29, asphalt[1])
    hline(img, 5, 12, 30, asphalt[1])
    hline(img, 19, 26, 30, asphalt[1])

    hline(img, 6, 25, 28, ink[0])
    hline(img, 6, 12, 29, ink[0])
    hline(img, 14, 17, 29, ink[0])
    hline(img, 19, 25, 29, ink[0])

    # 2. Teak cross-stretcher and two carved teak feet (3/4 top plane + front face)
    hline(img, 11, 20, 25, wood[0])
    hline(img, 11, 15, 26, wood[5])
    hline(img, 16, 20, 26, wood[4])
    hline(img, 11, 15, 27, wood[3])
    hline(img, 16, 20, 27, wood[2])
    hline(img, 11, 20, 28, wood[0])

    # Left teak paw foot (x=5..12, y=23..29)
    hline(img, 7, 12, 23, wood[0])
    put_px(img, 6, 24, wood[0])
    hline(img, 7, 9, 24, wood[5])
    hline(img, 10, 11, 24, wood[4])
    put_px(img, 12, 24, wood[0])

    for y in (25, 26):
        put_px(img, 5, y, wood[0])
        put_px(img, 12, y, wood[0])
    hline(img, 6, 9, 25, cedar[5])
    hline(img, 10, 11, 25, wood[5])
    hline(img, 6, 8, 26, wood[6])
    hline(img, 9, 10, 26, wood[5])
    put_px(img, 11, 26, wood[3])

    for y in (27, 28):
        put_px(img, 5, y, wood[0])
        put_px(img, 12, y, wood[0])
    hline(img, 6, 7, 27, wood[5])
    hline(img, 8, 9, 27, wood[4])
    put_px(img, 10, 27, wood[3])
    put_px(img, 11, 27, wood[2])

    hline(img, 6, 7, 28, wood[4])
    hline(img, 8, 9, 28, wood[3])
    hline(img, 10, 11, 28, wood[2])
    hline(img, 5, 11, 29, wood[0])

    # Right teak paw foot (x=19..26, y=23..29)
    hline(img, 19, 24, 23, wood[0])
    put_px(img, 19, 24, wood[0])
    hline(img, 20, 22, 24, wood[4])
    hline(img, 23, 24, 24, wood[3])
    put_px(img, 25, 24, wood[0])

    for y in (25, 26):
        put_px(img, 19, y, wood[0])
        put_px(img, 26, y, wood[0])
    hline(img, 20, 23, 25, wood[5])
    hline(img, 24, 25, 25, wood[4])
    hline(img, 20, 22, 26, wood[5])
    hline(img, 23, 24, 26, wood[4])
    put_px(img, 25, 26, wood[3])

    for y in (27, 28):
        put_px(img, 19, y, wood[0])
        put_px(img, 26, y, wood[0])
    hline(img, 20, 21, 27, wood[4])
    hline(img, 22, 23, 27, wood[3])
    hline(img, 24, 25, 27, wood[2])

    hline(img, 20, 21, 28, wood[3])
    hline(img, 22, 23, 28, wood[2])
    hline(img, 24, 25, 28, wood[1])
    hline(img, 20, 26, 29, wood[0])

    # 3. Wide Pink Scallop Shell (x=2..29, y=6..25)
    # 7-lobed cupped scallop fan in 3/4 view: wide concave inner bowl + fluted front exterior belly
    shell_mask = set()
    for y in range(5, 26):
        for x in range(1, 31):
            if y <= 15:
                dx = (x - 15.5) / 13.6
                dy = (y - 15.6) / 8.8
                ang = math.atan2(-dy, dx)
                lobe = 0.085 * math.cos(14.0 * (ang - math.pi / 2.0))
                r = math.hypot(dx, dy)
                if r <= 1.0 + lobe:
                    shell_mask.add((x, y))
            elif y <= 23:
                t = (23.6 - y) / 8.6
                rib_ang = math.atan2(25.5 - y, x - 15.5)
                lobe = 0.35 * math.cos(14.0 * (rib_ang - math.pi / 2.0))
                hw = 4.6 + 9.1 * (max(0.0, t) ** 0.70) + lobe
                if abs(x - 15.5) <= hw:
                    shell_mask.add((x, y))
            elif y == 24:
                # Scallop hinge auricles ("ears")
                if 11 <= x <= 20:
                    shell_mask.add((x, y))
            elif y == 25:
                if 13 <= x <= 18:
                    shell_mask.add((x, y))

    def y_front_lip(x_val):
        nx = max(-1.0, min(1.0, (x_val - 15.5) / 13.0))
        wave = 0.42 * math.cos(7.0 * nx * math.pi / 2.0)
        return 14.8 + 3.4 * (1.0 - nx * nx) - wave

    for x, y in shell_mask:
        if is_mask_boundary(shell_mask, x, y):
            put_px(img, x, y, pink[0])
            continue

        lip_y = y_front_lip(x)
        rib_ang = math.atan2(25.0 - y, x - 15.5)
        rib_wave = math.cos(14.0 * (rib_ang - math.pi / 2.0))

        if y < lip_y - 0.55:
            # Concave interior bowl (top plane ~45% height)
            # Top-back inner rim catches top-left light; inner right wall catches direct top-left light
            is_top_inner = (x, y - 1) not in shell_mask or is_mask_boundary(shell_mask, x, y - 1)
            if is_top_inner:
                put_px(img, x, y, pink[5] if x <= 21 else pink[4])
            else:
                bowl_light = 2.65 + 1.15 * ((x - 3.0) / 24.0) - 0.55 * ((y - 7.0) / 10.0)
                val = bowl_light + 0.72 * rib_wave
                if val >= 4.45:
                    put_px(img, x, y, kinari[5] if rib_wave > 0.65 else pink[5])
                elif val >= 3.65:
                    put_px(img, x, y, pink[4])
                elif val >= 2.85:
                    put_px(img, x, y, pink[3])
                else:
                    put_px(img, x, y, pink[2])
        elif abs(y - lip_y) <= 0.55:
            # Crisp front rim ridge of cupped scallop bowl
            if x <= 14:
                put_px(img, x, y, kinari[5] if rib_wave > 0.2 else pink[5])
            elif x <= 21:
                put_px(img, x, y, pink[4])
            else:
                put_px(img, x, y, pink[3])
        else:
            # Convex fluted front face / exterior belly & hinge
            if y >= 24:
                # Hinge ears
                put_px(img, x, y, pink[3] if x <= 14 else (pink[2] if x <= 17 else pink[1]))
            else:
                left_bias = (26.0 - x) / 22.0
                rib_slope = math.sin(14.0 * (rib_ang - math.pi / 2.0))
                val = 1.65 + 2.05 * left_bias + 0.85 * rib_wave + 0.45 * rib_slope - 0.45 * ((y - lip_y) / 7.0)
                if val >= 4.35:
                    put_px(img, x, y, pink[5])
                elif val >= 3.45:
                    put_px(img, x, y, pink[4])
                elif val >= 2.55:
                    put_px(img, x, y, pink[3])
                elif val >= 1.75:
                    put_px(img, x, y, pink[2])
                else:
                    put_px(img, x, y, pink[1])

    # 4. Brass Speaking Trumpet cradled diagonally with flared bell tilted toward viewer
    # Axis runs from mouthpiece (5.5, 5.5) down-right to bell mouth center (21.2, 20.2)
    x0, y0 = 5.5, 5.5
    x1, y1 = 21.2, 20.2
    dx_ax, dy_ax = x1 - x0, y1 - y0
    len_ax = math.hypot(dx_ax, dy_ax)
    ux, uy = dx_ax / len_ax, dy_ax / len_ax
    nx, ny = -uy, ux  # points toward top-right (upper edge of diagonal tube)

    horn_mask = set()
    bell_mask = set()

    for y in range(2, 29):
        for x in range(2, 30):
            px_c, py_c = x + 0.5, y + 0.5
            # Tilted flared bell facing viewer-right (3/4 ellipse)
            bx = px_c - 21.3
            by = py_c - 20.3
            bu = (bx * ux + by * uy) / 4.45
            bv = (bx * nx + by * ny) / 5.85
            if bu * bu + bv * bv <= 1.0:
                horn_mask.add((x, y))
                bell_mask.add((x, y))
                continue

            # Mouthpiece, collar, conical speaking tube, and flare skirt
            s_along = (px_c - x0) * ux + (py_c - y0) * uy
            s_perp = (px_c - x0) * nx + (py_c - y0) * ny
            if -1.4 <= s_along <= len_ax - 1.2:
                t = s_along / len_ax
                if s_along < 1.3:
                    # Flared mouthpiece speaking cup
                    rad = 2.25 - 0.45 * ((s_along + 1.4) / 2.7)
                elif 3.6 <= s_along <= 5.2:
                    # Raised brass collar ring
                    rad = 2.35
                else:
                    # Conical brass tube flaring smoothly into bell skirt
                    flare = 2.55 * (max(0.0, (t - 0.58) / 0.42) ** 2.0)
                    rad = 1.55 + 1.95 * max(0.0, t) + flare
                if abs(s_perp) <= rad:
                    horn_mask.add((x, y))

    # Cast shadow of speaking trumpet onto the pink shell bowl below/left of the tube
    for x, y in horn_mask:
        for sx, sy in ((x - 1, y + 2), (x, y + 2), (x - 1, y + 1)):
            if (sx, sy) in shell_mask and (sx, sy) not in horn_mask and not is_mask_boundary(shell_mask, sx, sy):
                if sy < y_front_lip(sx) + 1.5:
                    put_px(img, sx, sy, pink[1])

    # Shade brass speaking trumpet
    for x, y in horn_mask:
        if is_mask_boundary(horn_mask, x, y):
            put_px(img, x, y, yellow[0])
            continue

        px_c, py_c = x + 0.5, y + 0.5
        if (x, y) in bell_mask:
            bx = px_c - 21.3
            by = py_c - 20.3
            bu = (bx * ux + by * uy) / 4.45
            bv = (bx * nx + by * ny) / 5.85
            d_bell = math.hypot(bu, bv)

            if d_bell >= 0.66:
                # Thick rolled brass bell rim
                rim_light = -bu * 0.55 + bv * 0.65
                if rim_light > 0.20:
                    put_px(img, x, y, yellow[5])
                elif rim_light > -0.18:
                    put_px(img, x, y, yellow[4])
                elif rim_light > -0.50:
                    put_px(img, x, y, yellow[3])
                else:
                    put_px(img, x, y, yellow[2])
            else:
                # Deep hollow bell throat tilted toward viewer with inner lower-right brass reflection
                tx = px_c - 20.5
                ty = py_c - 19.6
                tu = (tx * ux + ty * uy) / 2.85
                tv = (tx * nx + ty * ny) / 3.90
                d_th = math.hypot(tu, tv)
                if d_th < 0.46:
                    put_px(img, x, y, wood[1] if (tu < 0 and tv > 0) else yellow[0])
                elif d_th < 0.78:
                    # Top-left inner bell wall is in self-shadow; bottom-right catches top-left light
                    put_px(img, x, y, yellow[1] if (bv > 0.1 or bu < -0.15) else yellow[2])
                else:
                    put_px(img, x, y, yellow[1] if bv > 0.15 else yellow[3])
        else:
            s_along = (px_c - x0) * ux + (py_c - y0) * uy
            s_perp = (px_c - x0) * nx + (py_c - y0) * ny
            t = max(0.0, s_along / len_ax)
            if s_along < 1.3:
                rad = 2.25 - 0.45 * ((s_along + 1.4) / 2.7)
            elif 3.6 <= s_along <= 5.2:
                rad = 2.35
            else:
                flare = 2.55 * (max(0.0, (t - 0.58) / 0.42) ** 2.0)
                rad = 1.55 + 1.95 * t + flare

            norm_p = s_perp / max(1.0, rad)
            is_band = (3.6 <= s_along <= 5.1) or (9.6 <= s_along <= 11.0)
            if 0.22 <= norm_p <= 0.78:
                put_px(img, x, y, yellow[5] if (is_band or norm_p >= 0.42) else yellow[4])
            elif norm_p > 0.78:
                put_px(img, x, y, yellow[4])
            elif norm_p >= -0.18:
                put_px(img, x, y, yellow[4] if is_band else yellow[3])
            elif norm_p >= -0.58:
                put_px(img, x, y, yellow[2])
            else:
                put_px(img, x, y, yellow[1])

    # Tiny hollow mouthpiece cup aperture at top-left
    put_px(img, 5, 6, yellow[0])

    return img


def make_crescent_mask(cx, y_base, horn_y, half_w, inner_hw, saddle_y):
    m = set()
    for y in range(int(horn_y), int(y_base) + 2):
        for x in range(0, 32):
            px_c = x + 0.5
            py_c = y + 0.5
            dx = abs(px_c - cx)
            if dx > half_w:
                continue
            y_outer = y_base - (y_base - (horn_y + 3.2)) * ((dx / half_w) ** 2.25)
            if py_c > y_outer:
                continue
            if dx < inner_hw:
                y_inner = saddle_y - (saddle_y - horn_y) * ((dx / inner_hw) ** 2.05)
                if py_c < y_inner:
                    continue
            m.add((x, y))
    return m


def draw_rum_jug_cradle():
    """fa-pirate-rum-jug-cradle (32x32):
    A square amber rum jug tilts between two crescent-shaped oak cheeks,
    with its corked neck projecting left and a brass pivot on the near cheek.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    cream = PAL["cream"]

    # 1. Opaque contact shadow underneath oak cradle base
    hline(img, 8, 26, 27, asphalt[1])
    hline(img, 7, 27, 28, asphalt[1])
    hline(img, 7, 27, 29, asphalt[1])
    hline(img, 9, 13, 30, asphalt[1])
    hline(img, 21, 25, 30, asphalt[1])

    hline(img, 9, 25, 28, ink[0])
    hline(img, 9, 25, 29, ink[0])

    # 2. Oak cradle base platform & side sled skids (3/4 view)
    base_mask = set()
    for y in range(24, 29):
        for x in range(8, 27):
            base_mask.add((x, y))
    for x in range(8, 14):
        base_mask.add((x, 29))
        base_mask.add((x + 1, 23))
    for x in range(21, 27):
        base_mask.add((x, 29))
        base_mask.add((x - 1, 23))

    for x, y in base_mask:
        if is_mask_boundary(base_mask, x, y):
            put_px(img, x, y, wood[0])
        elif y <= 25:
            # Top plane of base rails and stretcher
            if 13 <= x <= 21:
                put_px(img, x, y, wood[2] if y == 25 else wood[3])
            elif x < 13:
                put_px(img, x, y, cedar[5] if y == 24 else wood[6])
            else:
                put_px(img, x, y, wood[5] if y == 24 else wood[4])
        elif y == 26:
            put_px(img, x, y, wood[5] if x <= 16 else wood[4])
        else:
            # Front skirt with joinery seams at skid edges
            if x in (13, 21):
                put_px(img, x, y, wood[1])
            elif x < 13:
                put_px(img, x, y, wood[4] if y == 27 else wood[3])
            elif x > 21:
                put_px(img, x, y, wood[3] if y == 27 else wood[2])
            else:
                put_px(img, x, y, wood[3] if y == 27 else wood[2])

    # 3. Far crescent-shaped oak cheek (behind the jug, both crescent horns visible at top-left & top-right)
    far_cheek = make_crescent_mask(cx=17.8, y_base=14.8, horn_y=3.0, half_w=8.5, inner_hw=5.7, saddle_y=10.6)
    for x, y in far_cheek:
        if is_mask_boundary(far_cheek, x, y):
            put_px(img, x, y, wood[0])
        else:
            is_top_bevel = (x, y - 1) not in far_cheek or is_mask_boundary(far_cheek, x, y - 1)
            if is_top_bevel:
                put_px(img, x, y, cedar[5] if x < 18 else wood[5])
            else:
                put_px(img, x, y, wood[4] if x < 18 else wood[3])

    # 4. Square Amber Rum Jug tilted left (~18 deg pouring tilt) with corked neck projecting left
    # Top rectangular plane, front rectangular plane, right square end plane, tapered square shoulder
    top_poly = [(8.2, 9.0), (21.4, 4.8), (21.4, 10.2), (8.2, 14.4)]
    front_poly = [(8.2, 14.4), (21.4, 10.2), (23.4, 17.6), (10.2, 21.8)]
    right_poly = [(21.4, 4.8), (23.4, 12.2), (23.4, 17.6), (21.4, 10.2)]
    sh_top_poly = [(5.5, 11.8), (8.2, 9.0), (8.2, 14.4), (5.5, 14.4)]
    sh_front_poly = [(5.5, 14.4), (8.2, 14.4), (10.2, 21.8), (5.5, 16.5)]

    m_top = poly_mask(top_poly, 32, 32)
    m_front = poly_mask(front_poly, 32, 32)
    m_right = poly_mask(right_poly, 32, 32)
    m_sh_top = poly_mask(sh_top_poly, 32, 32)
    m_sh_front = poly_mask(sh_front_poly, 32, 32)

    # Collared amber glass neck lip (x=4..6, y=11..17)
    m_lip = set()
    for y in range(11, 18):
        for x in range(4, 7):
            if (x == 4 and y in (11, 17)):
                continue
            m_lip.add((x, y))

    # Small glass finger-loop handle on top-left shoulder
    handle_pts = {(7, 7), (8, 6), (9, 6), (10, 7), (7, 8), (10, 8), (7, 9), (9, 8)}
    for hx, hy in handle_pts:
        put_px(img, hx, hy, orange[0])
    put_px(img, 8, 7, orange[5])
    put_px(img, 9, 7, orange[4])

    jug_mask = m_top | m_front | m_right | m_sh_top | m_sh_front | m_lip

    for x, y in jug_mask:
        if is_mask_boundary(jug_mask, x, y):
            put_px(img, x, y, orange[0])
            continue

        if (x, y) in m_lip:
            if y <= 12:
                put_px(img, x, y, orange[5])
            elif y <= 14:
                put_px(img, x, y, orange[4])
            elif y == 15:
                put_px(img, x, y, orange[3])
            else:
                put_px(img, x, y, orange[1])
        elif (x, y) in m_top:
            # Crisp specular ridge right along the front-top square edge
            if (x, y + 1) in m_front:
                put_px(img, x, y, yellow[5] if x <= 16 else orange[5])
            elif (x + 1, y) in m_right:
                put_px(img, x, y, orange[3])
            else:
                put_px(img, x, y, orange[5] if (x + y <= 23) else orange[4])
        elif (x, y) in m_sh_top:
            if (x, y + 1) in m_sh_front:
                put_px(img, x, y, yellow[5])
            else:
                put_px(img, x, y, orange[5] if y <= 12 else orange[4])
        elif (x, y) in m_right:
            # Square end face shaded away from top-left light
            if (x - 1, y) in m_front:
                put_px(img, x, y, orange[3] if y <= 13 else orange[2])
            else:
                put_px(img, x, y, orange[2] if y <= 12 else orange[1])
        else:
            # Front square face & lower shoulder: thick amber glass with glowing rum level inside
            if (x, y - 1) in m_top:
                put_px(img, x, y, orange[4])
            elif y <= 13:
                # Upper air space & meniscus inside tilted amber bottle
                put_px(img, x, y, orange[4] if (x - y >= 4) else orange[3])
            elif y == 14:
                # Bright horizontal amber rum meniscus line
                put_px(img, x, y, orange[5] if 11 <= x <= 17 else orange[3])
            else:
                # Deep rich dark amber rum body with diagonal glass reflection glint
                if (x - y) in (-3, -2) and 11 <= x <= 15:
                    put_px(img, x, y, orange[4])
                elif x >= 19 or y >= 18:
                    put_px(img, x, y, orange[1])
                else:
                    put_px(img, x, y, orange[2])

    # Cork stopper projecting left out of the collared glass neck (x=1..4, y=13..16)
    cork_mask = set()
    for y in range(12, 17):
        for x in range(1, 5):
            if x == 1 and y in (12, 16):
                continue
            if y == 12 and x >= 3:
                cork_mask.add((x, y))
            elif 13 <= y <= 16:
                if y == 16 and x == 1:
                    continue
                cork_mask.add((x, y))

    for x, y in cork_mask:
        if is_mask_boundary(cork_mask, x, y) and x < 4:
            put_px(img, x, y, straw[0])
        elif y == 12 or (y == 13 and x >= 3):
            put_px(img, x, y, straw[0])
        elif y == 13:
            put_px(img, x, y, straw[5])
        elif y == 14:
            put_px(img, x, y, straw[4] if x <= 2 else straw[3])
        elif y == 15:
            put_px(img, x, y, straw[2])
        else:
            put_px(img, x, y, straw[0])
    # Clean top-left highlight pixel inside cork
    put_px(img, 2, 13, straw[5])
    put_px(img, 3, 13, straw[4])
    put_px(img, 2, 14, straw[4])
    put_px(img, 3, 14, straw[3])
    put_px(img, 4, 14, straw[3])
    put_px(img, 2, 15, straw[2])
    put_px(img, 3, 15, straw[2])
    put_px(img, 4, 15, straw[1])

    # 5. Near crescent-shaped oak cheek (in front of jug, sweeping horns left & right)
    near_cheek = make_crescent_mask(cx=17.5, y_base=26.2, horn_y=13.5, half_w=8.8, inner_hw=5.8, saddle_y=19.2)
    # Central upright post connection down to base
    for y in range(24, 27):
        for x in range(14, 22):
            near_cheek.add((x, y))

    for x, y in near_cheek:
        if is_mask_boundary(near_cheek, x, y):
            put_px(img, x, y, wood[0])
            continue

        # 3/4 top plane bevel along the curved upper crescent margin (2px thick)
        top_dist = 0
        if (x, y - 1) not in near_cheek or is_mask_boundary(near_cheek, x, y - 1):
            top_dist = 1
        elif (x, y - 2) not in near_cheek or is_mask_boundary(near_cheek, x, y - 2):
            top_dist = 2

        if top_dist == 1:
            put_px(img, x, y, cedar[6] if x <= 14 else (cedar[5] if x <= 21 else wood[6]))
        elif top_dist == 2:
            put_px(img, x, y, cedar[5] if x <= 15 else wood[5])
        else:
            # Front oak cheek face with curved wood-grain shading
            grain = ((x + y * 2) % 5 == 0)
            if x <= 13:
                put_px(img, x, y, wood[5] if not grain else wood[4])
            elif x <= 19:
                put_px(img, x, y, wood[4] if (y <= 22 and not grain) else wood[3])
            else:
                put_px(img, x, y, wood[3] if (y <= 21 and not grain) else wood[2])

    # 6. Gleaming Brass Pivot mounted centrally on the near crescent cheek (x=15..19, y=19..23)
    piv_cx, piv_cy = 17, 21
    for dy in range(-2, 3):
        for dx in range(-2, 3):
            if abs(dx) == 2 and abs(dy) == 2:
                continue
            px_x, px_y = piv_cx + dx, piv_cy + dy
            if abs(dx) == 2 or abs(dy) == 2 or (abs(dx) == 1 and abs(dy) == 1 and (dx + dy >= 2)):
                # Outer brass trunnion plate outline (with drop shadow below)
                put_px(img, px_x, px_y, yellow[0])
            else:
                if dx <= 0 and dy <= 0:
                    put_px(img, px_x, px_y, yellow[4])
                else:
                    put_px(img, px_x, px_y, yellow[2])

    # Raised central brass axle pin & specular highlight
    put_px(img, piv_cx - 1, piv_cy - 1, yellow[5])
    put_px(img, piv_cx, piv_cy - 1, yellow[4])
    put_px(img, piv_cx - 1, piv_cy, yellow[4])
    put_px(img, piv_cx, piv_cy, cream[6])
    put_px(img, piv_cx + 1, piv_cy, yellow[2])
    put_px(img, piv_cx, piv_cy + 1, yellow[1])
    # Cast shadow under brass pivot onto oak cheek
    hline(img, piv_cx - 1, piv_cx + 1, piv_cy + 3, wood[1])

    return img


def draw_plundered_silver():
    """fa-pirate-plundered-silver (32x16):
    Three oval silver serving trays nest on a folded scarlet cloth,
    with one scalloped tray tipped upright to expose its bright rim.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    maple = PAL["maple"]
    red = PAL["red"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    white = PAL["white"]

    # 1. Opaque contact shadow on ground (y=13..15)
    hline(img, 2, 29, 14, asphalt[1])
    hline(img, 4, 27, 15, asphalt[1])
    hline(img, 4, 27, 14, ink[0])
    hline(img, 7, 24, 15, ink[0])

    # 2. Folded Scarlet Cloth (x=1..30, y=7..14) with visible top plane & stacked front folds
    cloth_mask = set()
    # Left folded cloth wing
    for x in range(3, 13):
        cloth_mask.add((x, 8))
    for x in range(2, 14):
        cloth_mask.add((x, 9))
    for y in range(10, 14):
        for x in range(1, 15):
            cloth_mask.add((x, y))
    for x in range(2, 15):
        cloth_mask.add((x, 14))

    # Center cloth bed under trays
    for y in range(10, 15):
        for x in range(11, 24):
            cloth_mask.add((x, y))

    # Right draped corner fold
    for x in range(24, 29):
        cloth_mask.add((x, 8))
    for x in range(23, 30):
        cloth_mask.add((x, 9))
    for y in range(10, 14):
        for x in range(22, 31):
            cloth_mask.add((x, y))
    for x in range(22, 30):
        cloth_mask.add((x, 14))

    for x, y in cloth_mask:
        if is_mask_boundary(cloth_mask, x, y):
            put_px(img, x, y, maple[0])
            continue

        if x <= 13:
            # Left folded scarlet wing: bright top plane + double stacked fold front
            if y == 9:
                put_px(img, x, y, red[5] if 4 <= x <= 7 else red[4])
            elif y == 10:
                put_px(img, x, y, red[4] if x <= 7 else red[3])
            elif y == 11:
                # Upper fold ridge
                put_px(img, x, y, red[4] if x <= 5 else red[3])
            elif y == 12:
                # Deep crease between stacked cloth folds
                put_px(img, x, y, red[0] if 3 <= x <= 8 else red[1])
            else:
                # Lower fold lip
                put_px(img, x, y, red[3] if x <= 7 else red[2])
        elif x >= 23:
            # Right folded scarlet wing with diagonal drape crease
            if y <= 10:
                put_px(img, x, y, red[4] if x >= 27 else red[2])
            elif (x + y) == 38:
                put_px(img, x, y, red[1])
            elif (x + y) < 38:
                put_px(img, x, y, red[3] if x >= 26 else red[1])
            else:
                put_px(img, x, y, red[2])
        else:
            # Center front scarlet cloth peeking out beneath trays
            put_px(img, x, y, red[1] if y <= 12 else red[2])

    # 3. Tray 1: Bottom Horizontal Oval Silver Serving Tray (x=4..20, y=6..13)
    tray1_top = set()
    tray1_all = set()
    for y in range(6, 14):
        for x in range(3, 22):
            dx = (x + 0.5 - 12.2) / 8.3
            dy_top = (y + 0.5 - 9.4) / 3.2
            dy_bot = (y + 0.5 - 10.3) / 3.3
            if dx * dx + dy_top * dy_top <= 1.0:
                tray1_top.add((x, y))
                tray1_all.add((x, y))
            elif y >= 10 and (dx * dx + dy_bot * dy_bot <= 1.0):
                tray1_all.add((x, y))

    # Cast shadow of Tray 1 onto scarlet cloth
    for x, y in tray1_all:
        if (x, y + 1) in cloth_mask and (x, y + 1) not in tray1_all and not is_mask_boundary(cloth_mask, x, y + 1):
            put_px(img, x, y + 1, red[0])

    for x, y in tray1_all:
        if is_mask_boundary(tray1_all, x, y):
            put_px(img, x, y, steel[0])
            continue
        if (x, y) not in tray1_top:
            # 3D front silver skirt of bottom platter
            put_px(img, x, y, steel[4] if x <= 11 else steel[2])
        else:
            dx = (x + 0.5 - 12.2) / 8.3
            dy = (y + 0.5 - 9.4) / 3.2
            d = math.hypot(dx, dy)
            if d >= 0.66:
                # Molded oval rim of Tray 1
                if x <= 10:
                    put_px(img, x, y, coolwhite[5] if y <= 10 else coolwhite[4])
                elif x <= 15:
                    put_px(img, x, y, coolwhite[4] if y >= 11 else steel[5])
                else:
                    put_px(img, x, y, steel[4])
            else:
                # Recessed inner well shaded beneath nested Tray 2
                put_px(img, x, y, steel[2] if x >= 11 else steel[3])

    # 4. Tray 2: Middle Nested Oval Silver Serving Tray (x=5..21, y=3..10)
    tray2_mask = set()
    for y in range(3, 11):
        for x in range(5, 22):
            dx = (x + 0.5 - 13.4) / 7.7
            dy = (y + 0.5 - 6.9) / 3.25
            if dx * dx + dy * dy <= 1.0:
                tray2_mask.add((x, y))

    for x, y in tray2_mask:
        if is_mask_boundary(tray2_mask, x, y):
            put_px(img, x, y, steel[0])
            continue
        dx = (x + 0.5 - 13.4) / 7.7
        dy = (y + 0.5 - 6.9) / 3.25
        d = math.hypot(dx, dy)
        if d >= 0.62:
            # Molded oval rim of Tray 2
            if x + y <= 18:
                put_px(img, x, y, white[6] if x <= 12 else coolwhite[5])
            elif x <= 14:
                put_px(img, x, y, coolwhite[4])
            else:
                put_px(img, x, y, steel[5])
        else:
            # Exposed polished concave well of Tray 2 with diagonal sheen & shadow from Tray 3
            if x >= 16:
                put_px(img, x, y, steel[2])
            elif (x - y) in (4, 5):
                put_px(img, x, y, coolwhite[5])
            elif dy < -0.15:
                put_px(img, x, y, coolwhite[1])
            else:
                put_px(img, x, y, coolwhite[3])

    # 5. Tray 3: Scalloped Oval Silver Serving Tray Tipped Upright (x=16..28, y=1..12)
    # Tilted steeply upright (~60 deg) facing top-left light to showcase scalloped silhouette & bright rim
    cx3, cy3 = 22.0, 6.6
    ang_tilt = -0.96  # major axis runs from bottom-left to top-right
    ca, sa = math.cos(ang_tilt), math.sin(ang_tilt)
    semi_a, semi_b = 5.65, 4.35

    tray3_face = set()
    for y in range(1, 14):
        for x in range(15, 30):
            dx = (x + 0.5) - cx3
            dy = (y + 0.5) - cy3
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            eu = u / semi_a
            ev = v / semi_b
            theta = math.atan2(ev, eu)
            # 10 pronounced scallop lobes around the oval rim
            r_lim = 1.0 + 0.115 * math.cos(10.0 * theta)
            if math.hypot(eu, ev) <= r_lim and y <= 12:
                tray3_face.add((x, y))

    # 1px back-right thickness edge for 3D depth of upright tray
    tray3_back = {(x + 1, y + 1) for (x, y) in tray3_face if y + 1 <= 13 and x + 1 <= 29}
    tray3_all = tray3_face | tray3_back

    # Shadow cast by upright Tray 3 onto Tray 2 well and right scarlet cloth
    for x, y in tray3_all:
        if (x - 1, y + 1) in tray2_mask and (x - 1, y + 1) not in tray3_all:
            if not is_mask_boundary(tray2_mask, x - 1, y + 1):
                put_px(img, x - 1, y + 1, steel[1])
        if (x + 1, y + 1) in cloth_mask and (x + 1, y + 1) not in tray3_all:
            if not is_mask_boundary(cloth_mask, x + 1, y + 1):
                put_px(img, x + 1, y + 1, red[0])

    for x, y in tray3_all:
        if is_mask_boundary(tray3_all, x, y):
            put_px(img, x, y, steel[0])
            continue

        if (x, y) not in tray3_face:
            # Visible 3D metallic underside rim on lower-right
            put_px(img, x, y, steel[3] if y <= 7 else steel[2])
            continue

        dx = (x + 0.5) - cx3
        dy = (y + 0.5) - cy3
        u = dx * ca + dy * sa
        v = -dx * sa + dy * ca
        eu = u / semi_a
        ev = v / semi_b
        theta = math.atan2(ev, eu)
        r_lim = 1.0 + 0.115 * math.cos(10.0 * theta)
        d_norm = math.hypot(eu, ev) / r_lim
        on_lobe = math.cos(10.0 * theta) > -0.1

        if d_norm >= 0.62:
            # Bright exposed scalloped rim catching top-left light
            if (x + y) <= 30:
                put_px(img, x, y, white[6] if on_lobe else coolwhite[5])
            elif (x + y) <= 34:
                put_px(img, x, y, coolwhite[5] if on_lobe else coolwhite[4])
            else:
                put_px(img, x, y, coolwhite[4] if on_lobe else steel[6])
        elif d_norm >= 0.46:
            # Inner concave dish step bevel
            if v < 0:
                # Upper-left inner dish wall (recessed shadow)
                put_px(img, x, y, coolwhite[0] if u > -1.0 else steel[4])
            else:
                # Lower-right inner dish wall catching top-left light
                put_px(img, x, y, coolwhite[5])
        else:
            # Polished oval serving mirror with crisp diagonal reflection band
            sheen = abs((x - y) - 15)
            if sheen == 0:
                put_px(img, x, y, white[6])
            elif sheen == 1:
                put_px(img, x, y, coolwhite[5])
            elif (x + y) <= 28:
                put_px(img, x, y, coolwhite[3])
            else:
                put_px(img, x, y, coolwhite[2])

    return img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pirate-shell-horn-stand", (32, 32), draw_shell_horn_stand()),
        ("fa-pirate-rum-jug-cradle", (32, 32), draw_rum_jug_cradle()),
        ("fa-pirate-plundered-silver", (32, 16), draw_plundered_silver()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()