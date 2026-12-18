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


PAL = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def set_px(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def get_px(img, x, y):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        return img.getpixel((x, y))
    return (0, 0, 0, 0)


def draw_line_px(img, x0, y0, x1, y1, col):
    x0, y0, x1, y1 = int(round(x0)), int(round(y0)), int(round(x1)), int(round(y1))
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        set_px(img, x0, y0, col)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_court_ruff_mirror():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cr = PAL["cream"]
    wh = PAL["white"]
    cw = PAL["coolwhite"]
    st = PAL["steel"]
    gl = PAL["glass"]
    yw = PAL["yellow"]
    asp = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor under legs and dressing table
    for y in range(41, 47):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.5
            ny = (y - 43.8) / 2.6
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                set_px(img, x, y, asp[0] if d2 < 0.58 else asp[1])
    for lx in (6, 25):
        for y in range(44, 47):
            for x in range(lx - 2, lx + 3):
                if abs(x - lx) + abs(y - 45) <= 2:
                    set_px(img, x, y, asp[0])

    # 2. Rear walnut legs (glimpsed in 3/4 view behind front legs)
    for y in range(34, 42):
        # Back-left leg
        set_px(img, 7, y, dw[0])
        set_px(img, 8, y, dw[3] if y < 39 else dw[2])
        set_px(img, 9, y, dw[0])
        # Back-right leg
        set_px(img, 22, y, dw[0])
        set_px(img, 23, y, dw[2] if y < 39 else dw[1])
        set_px(img, 24, y, dw[0])

    # 3. Side apron wings (x=5..8 and x=23..26)
    for y in range(29, 36):
        for x in range(5, 9):
            if x == 5 or y == 35:
                set_px(img, x, y, dw[0])
            elif y == 30:
                set_px(img, x, y, dw[2])
            else:
                set_px(img, x, y, wd[3] if x < 7 else wd[2])
        for x in range(23, 27):
            if x == 26 or y == 35:
                set_px(img, x, y, dw[0])
            elif y == 30:
                set_px(img, x, y, dw[1])
            else:
                set_px(img, x, y, dw[3] if x == 23 else dw[2])

    # 4. Front slender walnut legs
    for y in range(35, 46):
        # Front-left leg
        if y < 42:
            set_px(img, 5, y, dw[0])
            set_px(img, 6, y, wd[4] if y < 39 else wd[3])
            set_px(img, 7, y, dw[0])
        elif y < 45:
            set_px(img, 5, y, dw[0])
            set_px(img, 6, y, wd[3])
            set_px(img, 7, y, dw[0])
        else:
            set_px(img, 5, y, dw[0])
            set_px(img, 6, y, yw[2])
        # Front-right leg
        if y < 42:
            set_px(img, 24, y, dw[0])
            set_px(img, 25, y, wd[2] if y < 39 else dw[3])
            set_px(img, 26, y, dw[0])
        elif y < 45:
            set_px(img, 24, y, dw[0])
            set_px(img, 25, y, dw[2])
            set_px(img, 26, y, dw[0])
        else:
            set_px(img, 25, y, yw[1])
            set_px(img, 26, y, dw[0])

    # Helper for forward-bowed center curve across x=8..23
    def bow_offset(x):
        if 12 <= x <= 19:
            return 2
        if 9 <= x <= 22:
            return 1
        return 0

    # 5. Bowed front drawer facing forward (x=9..22)
    for x in range(9, 23):
        b = bow_offset(x)
        y_top = 30 + b
        y_bot = 36 + b
        for y in range(y_top, y_bot + 1):
            if x in (9, 22) or y == y_bot or y == y_top:
                set_px(img, x, y, dw[0])
            else:
                # Cylindrical top-left lighting across the bowed walnut drawer front
                if x <= 12:
                    base = wd[5] if y == y_top + 1 else wd[4]
                elif x <= 16:
                    base = wd[5] if (y == y_top + 1 and x <= 14) else wd[4]
                elif x <= 19:
                    base = wd[3]
                else:
                    base = wd[2] if x == 20 else dw[2]
                # Recessed drawer panel groove
                if y == y_top + 1 and 11 <= x <= 15:
                    base = wd[6] if x <= 13 else wd[5]
                elif y == y_bot - 1:
                    base = dw[2] if x >= 17 else wd[2]
                set_px(img, x, y, base)

    # Bowed drawer pull knob (silver/brass)
    set_px(img, 15, 35, st[6])
    set_px(img, 16, 35, st[4])
    set_px(img, 15, 36, dw[0])
    set_px(img, 16, 36, dw[0])

    # 6. Narrow walnut dressing table 3/4 top plane (y=23..29+bow)
    for y in range(23, 33):
        # Perspective trapezoid width from y=23 (x=6..25) to y=28+ (x=4..27)
        if y == 23:
            xl, xr = 6, 25
        elif y <= 25:
            xl, xr = 5, 26
        else:
            xl, xr = 4, 27
        for x in range(xl, xr + 1):
            y_front = 28 + bow_offset(x)
            if y > y_front + 1:
                continue
            if y == 23 or x == xl or x == xr:
                set_px(img, x, y, dw[0])
            elif y == y_front + 1:
                # Front thickness bevel of tabletop
                if x <= 13:
                    set_px(img, x, y, wd[5] if x >= 9 else wd[4])
                elif x <= 19:
                    set_px(img, x, y, wd[4])
                else:
                    set_px(img, x, y, wd[2] if x <= 23 else dw[2])
            elif y == y_front:
                # Crisp front highlight rim of walnut tabletop
                if x <= 15:
                    set_px(img, x, y, wd[6] if 9 <= x <= 14 else wd[5])
                elif x <= 21:
                    set_px(img, x, y, wd[5])
                else:
                    set_px(img, x, y, wd[3])
            else:
                # Top plane walnut wood grain + cast shadow under ruff & mirror
                in_shadow = (8 <= x <= 24) and (25 <= y <= 28)
                if in_shadow:
                    col = dw[1] if (11 <= x <= 21 and y >= 26) else dw[2]
                else:
                    t = (x - xl) / max(1, xr - xl)
                    if t < 0.35:
                        col = wd[5] if (x + y * 3) % 5 != 0 else wd[4]
                    elif t < 0.72:
                        col = wd[4] if (x + y * 2) % 4 != 0 else wd[3]
                    else:
                        col = wd[3] if (x + y) % 3 != 0 else wd[2]
                set_px(img, x, y, col)

    # 7. Carved walnut mirror cradle / bracket stand on tabletop
    draw.rectangle([9, 26, 22, 27], fill=dw[2])
    for x in (8, 9):
        for y in range(23, 28):
            set_px(img, x, y, dw[0] if x == 8 or y == 27 else wd[4])
    for x in (22, 23):
        for y in range(23, 28):
            set_px(img, x, y, dw[0] if x == 23 or y == 27 else dw[3])

    # 8. Broad pleated ivory ruff framing the mirror and rising high above tabletop
    cx, cy = 15.5, 14.0
    n_pleats = 16
    ruff_mask = {}
    for y in range(1, 28):
        for x in range(2, 30):
            dx = x - cx
            dy = (y - cy) * 1.03
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            if ang < 0:
                ang += 2.0 * math.pi
            phase = (ang / (2.0 * math.pi)) * n_pleats
            f = phase - math.floor(phase)  # 0..1 within single pleat lobe
            lobe_wave = math.sin(f * math.pi)
            r_outer = 11.25 + 1.45 * lobe_wave
            # Slight 3/4 depth cushion along top arch
            if dy < -3.0:
                r_outer += 0.35
            if 6.8 <= r <= r_outer:
                ruff_mask[(x, y)] = (r, r_outer, f, dx, dy, lobe_wave)

    for (x, y), (r, r_outer, f, dx, dy, lobe_wave) in ruff_mask.items():
        # Check if outer perimeter pixel of the ruff
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in ruff_mask:
                nr = math.hypot(nx - cx, (ny - cy) * 1.03)
                if nr > 7.2:
                    is_edge = True
                    break
        if is_edge:
            set_px(img, x, y, cr[0])
            continue

        # Directional light from top-left (-0.7, -0.7) + radial pleat ridge volume
        rnorm = max(1.0, r)
        global_light = (-0.72 * (dx / rnorm) - 0.69 * (dy / rnorm))  # -1..1
        is_cleft = (f < 0.19) or (f > 0.81)
        # Figure-8 folded ruff loop hollow near outer rim of each lobe
        is_loop_hollow = (r_outer - 2.3 <= r <= r_outer - 1.1) and (0.38 <= f <= 0.62)

        if is_cleft:
            col = cr[2] if global_light > 0.25 else (cr[1] if global_light > -0.35 else cr[0])
        elif is_loop_hollow:
            col = cr[3] if global_light > 0.3 else (cr[2] if global_light > -0.2 else cr[1])
        else:
            score = global_light * 0.55 + lobe_wave * 0.62
            if score > 0.88:
                col = wh[6]
            elif score > 0.62:
                col = cr[6]
            elif score > 0.32:
                col = cr[5]
            elif score > 0.02:
                col = cr[4]
            elif score > -0.28:
                col = cr[3]
            else:
                col = cr[2]
        set_px(img, x, y, col)

    # 9. Round silver mirror sitting inside the ivory ruff
    mcx, mcy = 15.5, 14.2
    for y in range(6, 23):
        for x in range(7, 25):
            dx = x - mcx
            dy = y - mcy
            r = math.hypot(dx, dy)
            if r <= 7.25:
                if r > 6.35:
                    # Outer dark silver outline
                    set_px(img, x, y, st[0])
                elif r > 4.95:
                    # Moulded silver frame bezel
                    light = (-0.7 * dx - 0.7 * dy) / max(1.0, r)
                    if light > 0.68:
                        col = wh[6] if (x == 11 and y == 10) else st[6]
                    elif light > 0.25:
                        col = st[5]
                    elif light > -0.2:
                        col = st[4]
                    elif light > -0.6:
                        col = st[3]
                    else:
                        col = st[2]
                    set_px(img, x, y, col)
                elif r > 4.25:
                    # Inner silver bezel rim
                    set_px(img, x, y, st[1] if (dx + dy < 0) else st[0])
                else:
                    # Reflective mirror glass with top-left recessed shadow & diagonal sheen
                    if dx < -1.8 and dy < -1.8 and r > 3.1:
                        col = gl[1]
                    else:
                        diag = dx + dy * 0.85
                        if -2.2 <= diag <= -0.7:
                            col = wh[6] if dy < 0.5 else cw[5]
                        elif -0.7 < diag <= 0.6:
                            col = gl[6]
                        elif 1.8 <= diag <= 2.7:
                            col = cw[4]
                        else:
                            if dx + dy < -1.5:
                                col = gl[5]
                            elif dx + dy < 1.5:
                                col = gl[4]
                            elif dx + dy < 3.5:
                                col = gl[3]
                            else:
                                col = gl[2]
                    set_px(img, x, y, col)

    # Tiny courtly silver bead rivets on frame cardinal points
    set_px(img, 15, 8, st[6])
    set_px(img, 9, 14, st[6])
    set_px(img, 22, 14, st[4])
    set_px(img, 16, 20, st[3])

    return img


def draw_royal_drum_canopy_bed():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    rd = PAL["red"]
    mp = PAL["maple"]
    yw = PAL["yellow"]
    cr = PAL["cream"]
    wh = PAL["white"]
    bl = PAL["blue"]
    nv = PAL["navy"]
    asp = PAL["asphalt"]
    fw = PAL["floorwood"]

    cx = 24.0
    rx = 20.5
    cy_top = 10.6
    ry_top = 6.2
    cy_bot = 21.6
    ry_bot = 6.4

    # 1. Soft opaque contact shadow under the oval drum shell
    for y in range(22, 31):
        for x in range(4, 44):
            nx = (x - cx) / 19.8
            ny = (y - 25.8) / 4.8
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                set_px(img, x, y, asp[0] if d2 < 0.68 else asp[1])

    # Small royal brass bun-feet under bottom gold hoop
    for fx in (10, 24, 38):
        for dy in (0, 1):
            y_foot = (28 if fx == 24 else 26) + dy
            set_px(img, fx - 1, y_foot, yw[0])
            set_px(img, fx, y_foot, yw[3] if fx <= 24 else yw[2])
            set_px(img, fx + 1, y_foot, yw[1] if fx < 38 else yw[0])

    # Front ellipse boundary helpers for the drum cylinder
    def y_front_top(x):
        u = max(-1.0, min(1.0, (x - cx) / rx))
        return cy_top + ry_top * math.sqrt(max(0.0, 1.0 - u * u))

    def y_front_bot(x):
        u = max(-1.0, min(1.0, (x - cx) / rx))
        return cy_bot + ry_bot * math.sqrt(max(0.0, 1.0 - u * u))

    def y_back_top(x):
        u = max(-1.0, min(1.0, (x - cx) / rx))
        return cy_top - ry_top * math.sqrt(max(0.0, 1.0 - u * u))

    # 2. Curved red oval drum shell front wall & lower gold hoop
    side_wall_pixels = set()
    for x in range(3, 45):
        yt = int(round(y_front_top(x)))
        yb = int(round(y_front_bot(x)))
        u = (x - cx) / rx  # -1..1 across width

        for y in range(int(round(cy_top)), yb + 1):
            # Only fill pixels at or below the top ellipse midline / front wall
            if y < yt - 1 and 6 <= x <= 41:
                continue
            is_side_outline = (x in (3, 44)) or (x in (4, 43) and (y <= cy_top + 1 or y >= yb - 1))
            # Lower gold drum hoop band (bottom 2-3 px of cylinder)
            if y >= yb - 2:
                if y == yb or is_side_outline:
                    col = yw[0]
                else:
                    if u < -0.65:
                        col = yw[3]
                    elif u < -0.15:
                        col = yw[5] if y == yb - 2 else yw[4]
                    elif u < 0.35:
                        col = yw[4] if y == yb - 2 else yw[3]
                    elif u < 0.72:
                        col = yw[2]
                    else:
                        col = yw[1]
                set_px(img, x, y, col)
            else:
                # Curved red drum shell wall
                if is_side_outline:
                    col = mp[0] if u > 0 else rd[0]
                elif y == yt + 1:
                    # Overhang cast shadow right beneath upper gold hoop
                    col = rd[1] if u < 0.25 else mp[1]
                else:
                    if u < -0.72:
                        col = rd[2]
                    elif u < -0.45:
                        col = rd[3]
                    elif u < -0.05:
                        col = rd[5] if y <= yt + 4 else rd[4]
                    elif u < 0.32:
                        col = rd[3]
                    elif u < 0.65:
                        col = rd[2]
                    elif u < 0.85:
                        col = rd[1]
                    else:
                        col = mp[1]
                set_px(img, x, y, col)
                if not is_side_outline:
                    side_wall_pixels.add((x, y))

    # 3. Broad gold cords zigzagging down the curved side of the drum
    n_verts = 11
    verts = []
    for k in range(n_verts):
        # Angle along front half of oval (from left ~0.93*pi to right ~0.07*pi)
        theta = math.pi * (0.93 - 0.86 * (k / (n_verts - 1)))
        vx = cx + rx * math.cos(theta)
        if k % 2 == 0:
            vy = cy_top + ry_top * math.sin(theta) + 1.0
        else:
            vy = cy_bot + ry_bot * math.sin(theta) - 2.0
        verts.append((vx, vy))

    # First pass: 1px cast shadow of cords onto red drum shell
    for k in range(n_verts - 1):
        x0, y0 = verts[k]
        x1, y1 = verts[k + 1]
        steps = max(abs(int(round(x1 - x0))), abs(int(round(y1 - y0))), 1) * 2
        for s in range(steps + 1):
            t = s / steps
            px = int(round(x0 + (x1 - x0) * t)) + 1
            py = int(round(y0 + (y1 - y0) * t)) + 1
            if (px, py) in side_wall_pixels:
                set_px(img, px, py, mp[0] if px > 28 else rd[0])

    # Second pass: broad 2px-wide gold cords shaded across cylinder curvature
    for k in range(n_verts - 1):
        x0, y0 = verts[k]
        x1, y1 = verts[k + 1]
        steps = max(abs(int(round(x1 - x0))), abs(int(round(y1 - y0))), 1) * 3
        for s in range(steps + 1):
            t = s / steps
            px = int(round(x0 + (x1 - x0) * t))
            py = int(round(y0 + (y1 - y0) * t))
            u = (px - cx) / rx
            if u < -0.55:
                c_hi, c_lo = yw[4], yw[2]
            elif u < 0.15:
                c_hi, c_lo = yw[5], yw[4]
            elif u < 0.58:
                c_hi, c_lo = yw[4], yw[3]
            else:
                c_hi, c_lo = yw[3], yw[1]

            yt_lim = int(round(y_front_top(px)))
            yb_lim = int(round(y_front_bot(px))) - 2
            if yt_lim <= py <= yb_lim:
                set_px(img, px, py, c_hi)
            if px + 1 <= 43 and int(round(y_front_top(px + 1))) <= py <= int(round(y_front_bot(px + 1))) - 2:
                set_px(img, px + 1, py, c_lo)

    # 4. Raised royal half-canopy crest at back-left head end (x=3..17, y=1..9)
    # Cradles the head of the drum without obscuring the cream pillow inside
    for x in range(3, 18):
        yb_back = int(round(y_back_top(x)))
        arch = int(round(3.2 * math.sin(max(0.0, min(1.0, (x - 3) / 14.0)) * math.pi)))
        y_crest = max(1, yb_back - arch)
        for y in range(y_crest, yb_back + 3):
            if y == y_crest:
                set_px(img, x, y, yw[0] if x in (3, 17) else (yw[5] if x < 11 else yw[4]))
            elif y == y_crest + 1:
                set_px(img, x, y, yw[3] if x < 13 else yw[2])
            elif x in (3, 17):
                set_px(img, x, y, rd[0])
            else:
                set_px(img, x, y, rd[4] if x < 10 else rd[3])
    # Tiny royal gold finial knob on head canopy crest
    set_px(img, 9, 1, yw[5])
    set_px(img, 10, 1, yw[3])

    # 5. Back arc of upper gold drum hoop & recessed inner drum wall
    for y in range(3, 18):
        for x in range(3, 45):
            nx = (x - cx) / rx
            ny = (y - cy_top) / ry_top
            d = math.hypot(nx, ny)
            if d <= 1.02 and y <= y_front_top(x):
                if d >= 0.86:
                    # Back half of upper gold drum hoop
                    if d >= 0.96:
                        set_px(img, x, y, yw[0])
                    else:
                        set_px(img, x, y, yw[4] if x < 24 else (yw[3] if x < 36 else yw[2]))
                else:
                    # Recessed crimson interior lining of the drum shell
                    set_px(img, x, y, mp[1] if y < cy_top - 1.5 else rd[1])

    # 6. Child-sized bed tucked inside the oval drum opening
    for y in range(6, 17):
        for x in range(6, 42):
            nx = (x - 24.2) / 17.8
            ny = (y - 11.1) / 4.7
            if nx * nx + ny * ny <= 1.0:
                if x < 16:
                    # Under-sheet beneath pillow at head
                    set_px(img, x, y, wh[4] if y < 11 else wh[3])
                elif x <= 19:
                    # Crisp turned-down ivory/white top sheet border
                    if x == 16:
                        col = wh[2]
                    elif x == 19:
                        col = bl[0]
                    else:
                        col = wh[6] if y < 10 else (wh[5] if y < 13 else wh[4])
                    set_px(img, x, y, col)
                else:
                    # Puffy royal-blue quilted coverlet with gold stitch pips
                    dome = 1.0 - (ny * ny * 0.7 + ((x - 28.0) / 16.0) ** 2 * 0.3)
                    if (x + y) % 6 == 0 and (x - y) % 6 == 0 and y < 14 and x < 39:
                        col = yw[4]
                    elif (x + y) % 6 == 0 or (x - y) % 6 == 0:
                        col = bl[2] if dome > 0.55 else bl[1]
                    else:
                        if dome > 0.78 and y <= 11:
                            col = bl[5]
                        elif dome > 0.55:
                            col = bl[4]
                        elif dome > 0.30:
                            col = bl[3]
                        else:
                            col = bl[2] if x < 37 else nv[1]
                    set_px(img, x, y, col)

    # 7. Plump cream pillow clearly visible at the head (left side, x=7..16, y=6..14)
    pcx, pcy = 11.6, 10.0
    pillow_pts = set()
    for y in range(6, 15):
        for x in range(6, 17):
            # Slightly tilted rounded rectangle/cushion shape with puffed corners
            dx = (x - pcx) * 0.94 + (y - pcy) * 0.22
            dy = -(x - pcx) * 0.22 + (y - pcy) * 0.94
            un = abs(dx) / 4.4
            vn = abs(dy) / 3.4
            superell = (un ** 2.6) + (vn ** 2.6)
            if superell <= 1.0:
                pillow_pts.add((x, y))

    # Soft pillow shadow onto turned-down sheet on the right
    for (x, y) in pillow_pts:
        if (x + 1, y + 1) not in pillow_pts and 15 <= x + 1 <= 18 and 7 <= y + 1 <= 15:
            set_px(img, x + 1, y + 1, wh[1])

    for (x, y) in pillow_pts:
        is_outline = any(
            (nx, ny) not in pillow_pts for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_outline:
            set_px(img, x, y, cr[0])
        else:
            dx = x - pcx
            dy = y - pcy
            # Gentle cosy head dimple in middle + bright top-left puff
            if -0.8 <= dx <= 1.0 and -0.6 <= dy <= 0.8:
                col = cr[4]
            else:
                lval = -0.65 * (dx / 4.2) - 0.75 * (dy / 3.2)
                if lval > 0.38:
                    col = cr[6]
                elif lval > 0.08:
                    col = cr[5]
                elif lval > -0.22:
                    col = cr[4]
                elif lval > -0.52:
                    col = cr[3]
                else:
                    col = cr[2]
            set_px(img, x, y, col)

    # 8. Front arc of upper gold drum hoop (overlaps bottom edge of bed so bed sits inside!)
    for x in range(3, 45):
        yf = int(round(y_front_top(x)))
        u = (x - cx) / rx
        set_px(img, x, yf - 1, yw[0] if x in (3, 44) else (yw[5] if u < 0.05 else (yw[4] if u < 0.55 else yw[2])))
        set_px(img, x, yf, yw[4] if u < -0.1 else (yw[3] if u < 0.45 else (yw[2] if u < 0.78 else yw[1])))
        set_px(img, x, yf + 1, yw[0])

    # Gold rope-ear lugs along upper & lower hoops at every zigzag vertex
    for k, (vx, vy) in enumerate(verts):
        ix, iy = int(round(vx)), int(round(vy))
        u = (ix - cx) / rx
        lug_hi = yw[5] if u < 0.2 else yw[3]
        lug_lo = fw[3] if u < 0.4 else yw[1]
        if k % 2 == 0:
            set_px(img, ix, iy - 1, lug_hi)
            set_px(img, ix + 1, iy - 1, lug_lo)
        else:
            set_px(img, ix, iy + 1, lug_hi)
            set_px(img, ix + 1, iy + 1, lug_lo)

    return img


def draw_court_feather_duster_stand():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    yw = PAL["yellow"]
    fw = PAL["floorwood"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    cr = PAL["cream"]
    wh = PAL["white"]
    br = PAL["brick"]
    rt = PAL["rooftile"]
    og = PAL["orange"]
    asp = PAL["asphalt"]

    cx = 15.5

    # 1. Soft opaque floor contact shadow under squat brass pot
    for y in range(42, 47):
        for x in range(6, 26):
            nx = (x - cx) / 9.8
            ny = (y - 44.3) / 2.4
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                set_px(img, x, y, asp[0] if d2 < 0.62 else asp[1])

    # 2. Squat brass floor pot with pinched neck (y=26..45)
    pot_profile = {
        29: 6.4,
        30: 5.2,
        31: 4.7,  # Pinched neck
        32: 5.1,
        33: 6.8,  # Flaring shoulder
        34: 8.2,
        35: 9.1,
        36: 9.6,
        37: 9.8,  # Squat bulbous belly
        38: 9.8,
        39: 9.6,
        40: 9.2,
        41: 8.5,
        42: 7.5,
        43: 6.8,  # Foot ring waist
        44: 7.4,  # Moulded brass base
        45: 5.8,
    }

    for y, rad in pot_profile.items():
        xl = int(math.ceil(cx - rad))
        xr = int(math.floor(cx + rad))
        for x in range(xl, xr + 1):
            u = (x - cx) / max(1.0, rad)  # -1..1
            # Curved 3/4 equator band dipping +1 px in center
            band_y = 37 + (1 if abs(x - cx) < 5.5 else 0)
            foot_y = 43 + (1 if abs(x - cx) < 4.5 else 0)

            if x == xl or x == xr or y == 45 or (y == 44 and abs(x - cx) >= 5.8):
                col = yw[0]
            elif 30 <= y <= 32:
                # Shaded pinched neck under overhanging mouth rim
                if y == 30:
                    col = yw[1] if u > -0.2 else yw[2]
                else:
                    if u < -0.35:
                        col = yw[4]
                    elif u < 0.15:
                        col = yw[3]
                    elif u < 0.6:
                        col = yw[2]
                    else:
                        col = yw[1]
            elif y == band_y:
                # Embossed decorative brass belly ring
                col = yw[5] if u < -0.15 else (yw[4] if u < 0.35 else yw[2])
            elif y == band_y + 1:
                col = fw[2] if u > 0.2 else yw[1]
            elif y == foot_y:
                col = yw[1]
            else:
                # Polished squat brass belly with crisp top-left specular gleam
                if 33 <= y <= 36 and -0.68 <= u <= -0.22:
                    col = yw[5]
                elif u < -0.68:
                    col = yw[3]
                elif u < -0.18:
                    col = yw[4] if y <= 40 else yw[3]
                elif u < 0.28:
                    col = yw[3]
                elif u < 0.68:
                    col = yw[2]
                elif u < 0.86:
                    col = yw[1]
                else:
                    col = yw[2]  # Subtle metallic rim bounce light
            set_px(img, x, y, col)

    # 3/4 top mouth ellipse of the brass pot (y=26..30, x=8..23)
    for y in range(26, 31):
        for x in range(8, 24):
            nx = (x - cx) / 7.2
            ny = (y - 28.0) / 2.1
            d = math.hypot(nx, ny)
            if d <= 1.0:
                if d >= 0.72:
                    if y == 26 or x in (8, 23) or (y == 30 and d >= 0.85):
                        set_px(img, x, y, yw[0])
                    else:
                        set_px(img, x, y, yw[5] if x < 15 else (yw[4] if x < 19 else yw[3]))
                else:
                    # Dark hollow pot interior
                    set_px(img, x, y, dw[0] if y < 28 else yw[0])

    # 3. Three turned walnut handles & brass collars flaring out of the pot opening
    stems = [
        (13.5, 28.0, 9.8, 21.5),   # Left duster stem
        (15.5, 27.5, 15.5, 19.5),  # Center duster stem
        (17.5, 28.0, 21.2, 21.5),  # Right duster stem
    ]
    for sx0, sy0, sx1, sy1 in stems:
        draw_line_px(img, sx0 - 1, sy0, sx1 - 1, sy1, dw[0])
        draw_line_px(img, sx0, sy0, sx1, sy1, wd[4])
        draw_line_px(img, sx0 + 1, sy0, sx1 + 1, sy1, dw[1])
        # Brass ferrule collar at base of feather plume
        cx_f, cy_f = int(round(sx1)), int(round(sy1))
        set_px(img, cx_f - 1, cy_f, yw[4])
        set_px(img, cx_f, cy_f, yw[5])
        set_px(img, cx_f + 1, cy_f, yw[2])

    # Re-draw front brass lip of pot mouth in front of stem bases so stems sit inside
    for x in range(9, 23):
        nx = (x - cx) / 7.2
        if abs(nx) <= 1.0:
            yf = int(round(28.0 + 2.0 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            set_px(img, x, yf - 1, yw[5] if x < 16 else (yw[4] if x < 20 else yw[2]))
            set_px(img, x, yf, yw[0])

    # 4. Helper to render a lush multi-plume ostrich feather duster lobe
    def render_plume_lobe(plumes, lobe_cx, lobe_cy):
        # plumes: list of (x0, y0, ctrl_x, ctrl_y, x1, y1, r_base, r_tip, tone)
        # tone: "cream" or "russet"
        lobe_pixels = {}
        rib_pixels = set()

        for (x0, y0, qx, qy, x1, y1, rb, rt_rad, tone) in plumes:
            steps = 28
            for s in range(steps + 1):
                t = s / steps
                mt = 1.0 - t
                px = mt * mt * x0 + 2 * mt * t * qx + t * t * x1
                py = mt * mt * y0 + 2 * mt * t * qy + t * t * y1
                rad = rb * (1.0 - t) + rt_rad * math.sin(min(1.0, t * 1.15) * math.pi * 0.82)
                if 0.15 <= t <= 0.85:
                    rib_pixels.add((int(round(px)), int(round(py))))

                ir = int(math.ceil(rad)) + 1
                ipx, ipy = int(round(px)), int(round(py))
                for yy in range(ipy - ir, ipy + ir + 1):
                    for xx in range(ipx - ir, ipx + ir + 1):
                        dist = math.hypot(xx - px, yy - py)
                        # Wispy serrated ostrich-barb edge modulation
                        barb_mod = 0.28 * math.sin(xx * 1.9 + yy * 1.3)
                        if dist <= rad + barb_mod:
                            lobe_pixels[(xx, yy)] = tone

        # Outline & 3/4 volume shading per material ramp
        for (x, y), tone in lobe_pixels.items():
            is_edge = any(
                (nx, ny) not in lobe_pixels for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
            )
            if is_edge:
                set_px(img, x, y, cr[0] if tone == "cream" else br[0])
                continue

            dx = (x - lobe_cx) / 6.5
            dy = (y - lobe_cy) / 8.0
            # Strong 3/4 top-plane highlight on upper-left crown of lobe
            light = -0.58 * dx - 0.82 * dy
            is_rib = (x, y) in rib_pixels
            tex = ((x * 3 + y * 5) % 5 == 0)

            if tone == "cream":
                if is_rib and light > -0.15:
                    col = wh[6] if light > 0.35 else cr[6]
                elif light > 0.52:
                    col = wh[6] if not tex else cr[6]
                elif light > 0.22:
                    col = cr[6] if not tex else cr[5]
                elif light > -0.08:
                    col = cr[5] if not tex else cr[4]
                elif light > -0.38:
                    col = cr[4] if not tex else cr[3]
                elif light > -0.65:
                    col = cr[3] if not tex else cr[2]
                else:
                    col = cr[1]
            else:
                # Rich russet ostrich plume ramp
                if is_rib and light > -0.1:
                    col = og[5] if light > 0.4 else og[4]
                elif light > 0.48:
                    col = og[4] if not tex else rt[4]
                elif light > 0.18:
                    col = rt[4] if not tex else br[5]
                elif light > -0.12:
                    col = br[4] if not tex else rt[3]
                elif light > -0.42:
                    col = br[3] if not tex else rt[2]
                else:
                    col = br[2]
            set_px(img, x, y, col)

    # Lobe 1 (drawn first: tall center-back duster lobe, y=1..20, x=9..22, russet with cream crown)
    center_plumes = [
        (15.5, 20.0, 12.0, 10.0, 10.5, 5.5, 1.8, 3.0, "russet"),
        (15.5, 20.0, 19.0, 10.0, 20.5, 6.0, 1.8, 3.0, "russet"),
        (15.5, 19.5, 15.5, 8.0, 15.5, 2.2, 2.0, 3.6, "russet"),
        (15.5, 18.5, 13.5, 7.0, 13.0, 3.0, 1.5, 2.6, "cream"),
        (15.5, 18.5, 17.2, 7.5, 17.5, 3.5, 1.4, 2.4, "cream"),
    ]
    render_plume_lobe(center_plumes, 15.5, 9.5)

    # Lobe 2 (front-left flaring lobe, y=7..25, x=1..12, lush cream over russet base fronds)
    left_plumes = [
        (10.2, 22.0, 6.5, 18.0, 2.5, 22.5, 1.5, 2.3, "russet"),
        (10.2, 21.5, 8.0, 15.5, 5.0, 18.5, 1.6, 2.6, "russet"),
        (10.0, 21.5, 4.5, 13.0, 2.0, 17.0, 1.7, 2.9, "cream"),
        (10.2, 21.0, 6.2, 10.0, 3.5, 12.0, 1.8, 3.1, "cream"),
        (10.5, 21.0, 8.5, 9.5, 7.2, 8.2, 1.6, 2.7, "cream"),
    ]
    render_plume_lobe(left_plumes, 6.8, 14.5)

    # Lobe 3 (front-right flaring lobe, y=8..25, x=19..30, russet drooping plumes with cream 3/4 top crown)
    right_plumes = [
        (20.8, 22.0, 24.5, 18.0, 28.8, 23.0, 1.5, 2.4, "russet"),
        (21.0, 21.5, 26.8, 13.5, 29.2, 17.8, 1.7, 3.0, "russet"),
        (20.8, 21.0, 25.0, 10.5, 27.5, 12.8, 1.8, 3.0, "russet"),
        (20.5, 21.0, 22.8, 10.2, 24.2, 9.0, 1.6, 2.7, "cream"),
        (20.5, 20.5, 21.5, 12.0, 25.5, 13.5, 1.4, 2.3, "cream"),
    ]
    render_plume_lobe(right_plumes, 24.2, 15.0)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-ruff-mirror", (32, 48), draw_court_ruff_mirror),
        ("fa-royal-drum-canopy-bed", (48, 32), draw_royal_drum_canopy_bed),
        ("fa-court-feather-duster-stand", (32, 48), draw_court_feather_duster_stand),
    ]

    for sprite_id, size, builder in sprites:
        img = builder()
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()