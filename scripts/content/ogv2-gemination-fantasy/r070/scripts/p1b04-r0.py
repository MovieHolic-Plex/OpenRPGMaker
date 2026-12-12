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


PAL = {
    ramp: [hex_to_rgba(c) for c in cols]
    for ramp, cols in PALETTE_HEX.items()
}

ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"Invalid non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x = idx % expected_w
            y = idx // expected_w
            raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_stone_wheel(img, cx_face, cy, tread_side):
    """Draw a squat cylindrical stone wheel in 3/4 view."""
    st = PAL["stone"]
    sl = PAL["steel"]

    # Wheel tread extrusion (2 px wide on outer side)
    tx_range = range(cx_face - 4, cx_face - 1) if tread_side == "left" else range(cx_face + 2, cx_face + 5)
    for x in tx_range:
        for y in range(cy - 4, cy + 5):
            dy = abs(y - cy)
            if dy == 4 and (x == cx_face - 4 or x == cx_face + 4):
                continue
            if dy == 4 or x == cx_face - 4 or x == cx_face + 4:
                put(img, x, y, st[0])
            else:
                if tread_side == "left":
                    c = st[5] if y < cy - 1 else (st[4] if y <= cy + 1 else st[2])
                else:
                    c = st[3] if y < cy - 1 else (st[2] if y <= cy + 1 else st[1])
                put(img, x, y, c)

    # Chisel groove across outer stone tread
    if tread_side == "left":
        hline(img, cx_face - 3, cx_face - 2, cy, st[2])
        put(img, cx_face - 3, cy - 1, st[6])
    else:
        hline(img, cx_face + 2, cx_face + 3, cy, st[1])

    # Circular/oval stone wheel front face (7x9 px)
    for dx in range(-3, 4):
        for dy in range(-4, 5):
            dist = (dx * dx) / 10.5 + (dy * dy) / 17.5
            if dist <= 1.0:
                x = cx_face + dx
                y = cy + dy
                if dist >= 0.72:
                    put(img, x, y, st[0])
                else:
                    # Top-left directional stone shading
                    light = -dx * 0.6 - dy * 0.8
                    if light > 1.3:
                        c = st[6] if tread_side == "left" else st[5]
                    elif light > 0.3:
                        c = st[4]
                    elif light > -0.8:
                        c = st[3]
                    else:
                        c = st[2] if tread_side == "left" else st[1]
                    put(img, x, y, c)

    # Stone chip/crack detail on wheel face
    put(img, cx_face - 1, cy + 2, st[1])
    put(img, cx_face + 1, cy - 2, st[2])

    # Recessed central axle socket and iron axle pin
    put(img, cx_face, cy - 1, st[1])
    put(img, cx_face - 1, cy, st[0])
    put(img, cx_face + 1, cy, st[1])
    put(img, cx_face, cy + 1, st[0])
    put(img, cx_face, cy, sl[4] if tread_side == "left" else sl[3])


def draw_cavern_drip_shield():
    """
    fa-cavern-drip-shield (32x32):
    An upturned iron shield forms a shallow water basin on two squat stone wheels,
    with a dented rim and a bright pool around the central hollow.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    sl = PAL["steel"]
    kr = PAL["kuro"]
    gl = PAL["glass"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]

    # 1. Ground contact shadow under wheels and low shield belly
    hline(img, 4, 11, 29, ink[0])
    hline(img, 5, 10, 30, asp[0])
    hline(img, 20, 27, 29, ink[0])
    hline(img, 21, 26, 30, asp[0])
    hline(img, 11, 20, 28, asp[0])
    hline(img, 9, 22, 27, ink[0])

    # 2. Under-shield iron axle bar connecting the two wheels
    rect(img, 10, 23, 21, 25, kr[0])
    hline(img, 11, 20, 24, kr[2])
    hline(img, 11, 15, 23, kr[3])

    # Angular dent helper for the upturned shield rim
    cx, cy = 15.5, 9.5
    rx, ry = 13.8, 5.4

    def rim_dent_factor(theta):
        # Three distinct battle dents around the rim:
        # 1) Big front-left dent (~2.15 rad)
        # 2) Front-right dent (~0.52 rad)
        # 3) Back-right dent (~-0.88 rad)
        d = 0.0
        for center, width, depth in ((2.15, 0.24, 0.17), (0.52, 0.20, 0.13), (-0.88, 0.22, 0.14)):
            diff = (theta - center + math.pi) % (2.0 * math.pi) - math.pi
            if abs(diff) < width:
                d = max(d, depth * (1.0 - abs(diff) / width))
        return 1.0 - d

    # Precompute front rim y for each x to join underbelly cleanly
    y_rim_front = {}
    for x in range(2, 30):
        best_y = 9
        for y in range(9, 17):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            if r <= rim_dent_factor(theta):
                best_y = max(best_y, y)
        y_rim_front[x] = best_y

    # 3. Upturned convex iron shield underbelly (front face)
    for x in range(2, 30):
        u = (x - cx) / rx
        if abs(u) > 1.0:
            continue
        y_top = y_rim_front[x]
        y_bot = int(round(10.2 + 12.8 * math.sqrt(max(0.0, 1.0 - u * u))))
        # Slight upward buckle under the front-left dent (x=8..10)
        if x in (8, 9, 10):
            y_bot -= 1
        for y in range(y_top, y_bot + 1):
            if y == y_bot or x == 2 or x == 29:
                put(img, x, y, sl[0])
            elif y == y_top + 1:
                put(img, x, y, kr[1])
            else:
                # Curved iron hull shading (light from top-left)
                if u < -0.55:
                    c = sl[3]
                elif u < -0.15:
                    c = sl[4] if y < y_bot - 2 else sl[3]
                elif u < 0.22:
                    c = sl[3] if y < y_bot - 2 else sl[2]
                elif u < 0.65:
                    c = sl[2] if y < y_bot - 2 else sl[1]
                else:
                    c = sl[1] if x < 28 else sl[2]
                put(img, x, y, c)

    # Shield underbelly radial iron straps, rivets, and dent crease
    # Left & center shield ribs converging toward inverted bottom boss
    for step in range(5):
        put(img, 6 + step, 15 + step, sl[5])
        put(img, 7 + step, 15 + step, sl[2])
        put(img, 15, 17 + step, sl[4])
        put(img, 16, 17 + step, sl[1])
        put(img, 24 - step, 15 + step, sl[1])
        put(img, 23 - step, 15 + step, sl[2])

    # Vertical buckle crease below the big front-left rim dent (x=8..9)
    vline(img, 8, 14, 18, sl[1])
    vline(img, 9, 14, 18, sl[5])

    # Hull rivets along lower shield curve
    for rx_pos, ry_pos in ((5, 14), (12, 20), (19, 20), (26, 14)):
        put(img, rx_pos, ry_pos, sl[5] if rx_pos < 16 else sl[3])
        put(img, rx_pos, ry_pos + 1, sl[0])

    # 4. Two squat stone wheels + iron mounting brackets on left and right
    # Iron cradle brackets clamping shield hull to wheels
    rect(img, 6, 18, 9, 20, kr[0])
    hline(img, 7, 8, 19, sl[3])
    rect(img, 22, 18, 25, 20, kr[0])
    hline(img, 23, 24, 19, sl[2])

    draw_stone_wheel(img, cx_face=8, cy=24, tread_side="left")
    draw_stone_wheel(img, cx_face=23, cy=24, tread_side="right")

    # 5. Upturned shield top plane: dented rim, concave inner wall, and bright pool around central hollow
    for y in range(3, 17):
        for x in range(1, 31):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)
            r_lim = rim_dent_factor(theta)
            if r > r_lim:
                continue

            # Normalized radius relative to local dented edge
            rn = r / r_lim

            if rn >= 0.90:
                # Outer dark iron rim outline
                put(img, x, y, sl[0])
            elif rn >= 0.75:
                # Thick rolled iron rim with top-left specular gleam
                light = -dx * 0.7 - dy * 0.9
                if light > 0.45:
                    c = sl[6] if light > 0.85 else sl[5]
                elif light > -0.25:
                    c = sl[4]
                elif light > -0.7:
                    c = sl[3]
                else:
                    c = sl[2]
                put(img, x, y, c)
            elif rn >= 0.65:
                # Exposed sloping concave inner iron wall above waterline
                # Inside a concave basin, top-left rim casts shadow on top-left wall, light hits bottom-right wall
                inner_light = dx * 0.6 + dy * 0.8
                if inner_light < -0.2:
                    c = sl[1]
                elif inner_light < 0.3:
                    c = sl[2]
                else:
                    c = sl[4]
                put(img, x, y, c)
            else:
                # Water basin surface: central hollow ringed by a bright pool
                rw = rn / 0.65
                if rw < 0.27:
                    # Deep central hollow (inverted shield boss pit)
                    c = gl[0] if rw < 0.15 else gl[1]
                elif rw < 0.68:
                    # Bright glowing pool immediately surrounding the central hollow
                    c = gl[6] if rw < 0.48 else gl[5]
                elif rw < 0.86:
                    c = gl[4]
                else:
                    # Wet shoreline edge
                    c = gl[3] if (dx + dy) > 0 else gl[2]
                put(img, x, y, c)

    # Crisp drip-ripple highlights encircling the central hollow
    for px, py in ((12, 9), (13, 8), (14, 8), (17, 8), (18, 9), (13, 11), (14, 11), (17, 11)):
        put(img, px, py, cw[5])
    put(img, 12, 10, wh[6])
    put(img, 18, 10, gl[6])
    # Single bright drip catchlight at edge of central hollow
    put(img, 15, 9, gl[2])
    put(img, 14, 9, wh[6])

    # Crisp hand-tuned battle dent highlights and dark notches on the 3 rim dents
    # Front-left dent (around x=8..10, y=13..14)
    put(img, 8, 13, sl[0])
    put(img, 9, 13, sl[1])
    put(img, 10, 13, sl[6])
    put(img, 7, 13, sl[5])
    # Front-right dent (around x=26..27, y=11..12)
    put(img, 26, 12, sl[0])
    put(img, 25, 12, sl[1])
    put(img, 26, 11, sl[5])
    # Back-right dent (around x=22..24, y=5..6)
    put(img, 23, 5, sl[0])
    put(img, 23, 6, sl[1])
    put(img, 24, 6, sl[5])

    # Rim rivets on undamaged sections
    for rvx, rvy in ((5, 9), (15, 4), (15, 14), (21, 13), (9, 5)):
        put(img, rvx, rvy, sl[6])

    return img


def draw_dungeon_giant_lunch_pail():
    """
    fa-dungeon-giant-lunch-pail (32x32):
    A crescent-shaped iron lunch pail stands flat on its base, with a thick
    upright hoop over the lid and a broad brass clasp at the front.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    asp = PAL["asphalt"]
    sl = PAL["steel"]
    kr = PAL["kuro"]
    yl = PAL["yellow"]
    og = PAL["orange"]

    cx = 15.5
    half_w = 13.6
    body_h = 11

    # Precompute crescent lid back (concave) and front (convex) y curves
    y_back = {}
    y_front = {}
    for x in range(2, 30):
        u = (x - cx) / half_w
        if abs(u) >= 1.0:
            continue
        # Midline sweeps upward toward horns (x=2, 29) and forward/downward in middle
        mid_y = 13.7 - 5.4 * (u * u)
        half_t = 3.6 * math.sqrt(max(0.0, 1.0 - 0.85 * (u * u)))
        yb = int(round(mid_y - half_t))
        yf = int(round(mid_y + half_t))
        if yf <= yb:
            yf = yb + 1
        y_back[x] = yb
        y_front[x] = yf

    # 1. Soft opaque ground contact shadow following the flat crescent base
    for x in range(3, 31):
        src_x = min(29, max(2, x - 1))
        if src_x in y_front:
            yb_base = y_front[src_x] + body_h
            put(img, x, yb_base + 1, ink[0])
            if 6 <= x <= 26:
                put(img, x, yb_base + 2, asp[0])

    # 2. Vertical iron lunch pail body standing flat on its crescent base
    for x in range(2, 30):
        if x not in y_front:
            continue
        u = (x - cx) / half_w
        yf = y_front[x]
        y_base = yf + body_h

        for y in range(yf, y_base + 1):
            if x in (2, 29) or y == y_base:
                put(img, x, y, sl[0])
            elif y == yf + 1:
                # Overhanging lid drop shadow
                put(img, x, y, kr[0] if u > 0.2 else sl[0])
            elif y == y_base - 1:
                # Heavy flat bottom base flange groove
                put(img, x, y, sl[1] if u < 0.3 else kr[1])
            elif y == y_base - 2:
                # Lit upper ridge of flat base rim
                c = sl[5] if -0.6 < u < -0.15 else (sl[4] if u < 0.2 else sl[2])
                put(img, x, y, c)
            else:
                # Cylindrical crescent directional shading (top-left light)
                if u < -0.72:
                    c = sl[3]
                elif u < -0.32:
                    c = sl[5] if (-0.56 < u < -0.40 and y < y_base - 3) else sl[4]
                elif u < 0.12:
                    c = sl[3]
                elif u < 0.52:
                    c = sl[2]
                elif u < 0.84:
                    c = sl[1]
                else:
                    # Subtle reflected edge light inside right outline
                    c = sl[2] if x == 28 else kr[2]
                put(img, x, y, c)

    # Forged vertical iron seam bands and giant rivets on pail body
    for sx, shade_hi, shade_lo in ((6, sl[5], sl[2]), (25, sl[2], kr[1])):
        yf = y_front[sx]
        vline(img, sx, yf + 2, yf + body_h - 3, shade_lo)
        vline(img, sx + 1, yf + 2, yf + body_h - 3, shade_hi)
    for rx_pos in (5, 9, 22, 26):
        yb = y_front[rx_pos] + body_h - 2
        put(img, rx_pos, yb - 2, sl[5] if rx_pos < 16 else sl[3])
        put(img, rx_pos, yb - 1, sl[1])

    # 3. Crescent-shaped iron lid top plane
    for x in range(2, 30):
        if x not in y_back:
            continue
        u = (x - cx) / half_w
        yb = y_back[x]
        yf = y_front[x]
        for y in range(yb, yf + 1):
            if y == yb or y == yf or x in (2, 29):
                put(img, x, y, sl[0])
            elif y == yb + 1:
                # Beveled top-back rim catchlight
                c = sl[6] if u < -0.1 else (sl[5] if u < 0.35 else sl[3])
                put(img, x, y, c)
            elif y == yf - 1:
                # Beveled front lid lip highlight
                c = sl[5] if u < 0.15 else (sl[4] if u < 0.55 else sl[2])
                put(img, x, y, c)
            else:
                # Recessed flat crescent lid surface
                if u < -0.35:
                    c = sl[4]
                elif u < 0.25:
                    c = sl[3]
                else:
                    c = sl[2]
                put(img, x, y, c)

    # Hammered iron texture & rivets on crescent horns
    put(img, 4, 9, sl[5])
    put(img, 27, 9, sl[3])
    put(img, 7, 11, sl[5])
    put(img, 14, 13, sl[4])
    put(img, 18, 14, sl[2])

    # 4. Broad brass clasp at the front center (x=11..20, y=15..24)
    # Cast shadow of broad clasp onto iron body
    hline(img, 12, 20, 25, sl[0])
    vline(img, 21, 18, 24, kr[0])

    # Upper brass hinge plate overlapping front rim of lid (x=12..19, y=15..17)
    rect(img, 12, 15, 19, 17, yl[0])
    hline(img, 13, 18, 16, yl[4])
    put(img, 13, 16, yl[5])
    put(img, 14, 16, yl[5])
    # Hinge knuckle seam at y=17
    hline(img, 12, 19, 17, yl[1])
    hline(img, 13, 17, 17, og[3])

    # Broad lower brass hasp plate (x=11..20, y=18..24)
    rect(img, 11, 18, 20, 24, yl[0])
    rect(img, 12, 18, 19, 23, yl[3])
    # Top-left bright brass bevels
    hline(img, 12, 18, 18, yl[4])
    put(img, 12, 18, yl[5])
    put(img, 13, 18, yl[5])
    vline(img, 12, 19, 22, yl[4])
    # Right/bottom deeper warm brass shading
    vline(img, 19, 19, 23, yl[2])
    hline(img, 13, 19, 23, og[3])
    put(img, 18, 22, yl[2])
    put(img, 19, 23, yl[1])

    # Central brass turn-catch / staple lock (x=14..17, y=20..22)
    rect(img, 14, 20, 17, 22, yl[0])
    hline(img, 14, 17, 20, yl[5])
    hline(img, 15, 16, 21, yl[4])
    # Corner brass rivets on clasp
    put(img, 13, 22, yl[5])
    put(img, 18, 22, yl[4])

    # 5. Thick upright iron hoop arching over the lid (x=8..23, y=1..12)
    # Hoop cast shadows across lid surface
    hline(img, 10, 12, 12, sl[2])
    hline(img, 22, 25, 12, sl[1])
    put(img, 24, 13, sl[1])

    # Bolted iron mounting lugs on left and right sides of lid
    rect(img, 8, 10, 10, 12, sl[0])
    put(img, 9, 11, sl[5])
    rect(img, 21, 10, 23, 12, sl[0])
    put(img, 22, 11, sl[4])

    # Upright thick arched iron hoop with clear open space underneath (y=5..9)
    hoop_cx, hoop_cy = 15.5, 10.5
    rx_out, ry_out = 7.6, 9.2
    rx_in, ry_in = 4.3, 5.4

    for y in range(1, 11):
        for x in range(8, 24):
            d_out = math.hypot((x - hoop_cx) / rx_out, (y - hoop_cy) / ry_out)
            d_in = math.hypot((x - hoop_cx) / rx_in, (y - hoop_cy) / ry_in)
            if d_out <= 1.0 and d_in >= 1.0:
                if d_out >= 0.85 or d_in <= 1.20:
                    put(img, x, y, sl[0])
                else:
                    # Metallic highlight along top-left arc of thick hoop
                    ux = (x - hoop_cx) / rx_out
                    uy = (y - hoop_cy) / ry_out
                    light = -ux * 0.65 - uy * 0.85
                    if light > 0.65:
                        c = sl[6]
                    elif light > 0.25:
                        c = sl[5]
                    elif light > -0.2:
                        c = sl[4]
                    else:
                        c = sl[2]
                    put(img, x, y, c)

    return img


def draw_folded_guard_tabards():
    """
    fa-folded-guard-tabards (32x16):
    Three folded ochre guard tabards form a squat stack, with the upper garment's
    square neck opening visible and two long split panels draped down the front.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    wd = PAL["wood"]
    yl = PAL["yellow"]
    og = PAL["orange"]

    # 1. Soft opaque contact shadow at base (y=14..15)
    hline(img, 3, 28, 15, wd[0])
    hline(img, 8, 23, 15, ink[0])
    put(img, 3, 14, wd[0])
    put(img, 28, 14, wd[0])

    # 2. Three stacked folded ochre tabards (y=6..14, visible across flanks x=2..29)
    # Each layer is 3 px tall with a 1 px scalloped outer fold bulge at x=2 and x=29
    layers = [
        # (y_top, left_hi, left_mid, right_hi, right_mid)
        (6, yl[4], yl[3], yl[3], yl[2]),   # Layer 1 (upper tabard side fold)
        (9, yl[4], og[3], yl[3], og[2]),   # Layer 2 (middle tabard fold)
        (12, yl[3], yl[2], yl[2], yl[1]),  # Layer 3 (bottom tabard fold)
    ]

    for y0, l_hi, l_mid, r_hi, r_mid in layers:
        # Row 0 of layer: rounded top fold ridge (bulges to x=2..29)
        put(img, 2, y0, yl[0])
        hline(img, 3, 15, y0, l_hi)
        hline(img, 16, 28, y0, r_hi)
        put(img, 29, y0, yl[0])

        # Row 1 of layer: plump middle of folded cloth + U-fold inner loop crease on flanks
        put(img, 2, y0 + 1, yl[0])
        hline(img, 3, 15, y0 + 1, l_mid)
        hline(img, 16, 28, y0 + 1, r_mid)
        put(img, 29, y0 + 1, yl[0])
        # Horizontal fold-turn crease inside left & right folded loops
        hline(img, 4, 6, y0 + 1, yl[1])
        hline(img, 25, 27, y0 + 1, og[1])

        # Row 2 of layer: dark crease separating stacked tabards (indented 1px at x=3..28)
        hline(img, 3, 28, y0 + 2, yl[0])
        if y0 < 12:
            hline(img, 5, 7, y0 + 2, yl[1])
            hline(img, 24, 26, y0 + 2, og[0])

    # 3. Upper garment 3/4 top plane (y=0..5, trapezoidal perspective x=5..26 -> x=3..28)
    top_spans = [
        (0, 6, 25),
        (1, 5, 26),
        (2, 4, 27),
        (3, 4, 27),
        (4, 3, 28),
        (5, 3, 28),
    ]
    for y, x_left, x_right in top_spans:
        if y == 0:
            hline(img, x_left, x_right, y, yl[0])
        else:
            put(img, x_left, y, yl[0])
            put(img, x_right, y, yl[0])
            for x in range(x_left + 1, x_right):
                # Top-left directional cloth lighting across upper tabard plane
                if x < 11 and y <= 3:
                    c = yl[4]
                elif x < 21:
                    c = yl[3]
                else:
                    c = yl[2]
                put(img, x, y, c)

    # Subtle woven shoulder seams on upper tabard
    hline(img, 6, 11, 2, yl[2])
    hline(img, 20, 25, 2, yl[1])
    hline(img, 6, 11, 3, yl[4])

    # Square neck opening centered on the upper garment's top plane
    # Stitched ochre collar border (x=12..19, y=1..5)
    rect(img, 12, 1, 19, 5, yl[4])
    hline(img, 12, 17, 1, yl[5])
    vline(img, 12, 1, 4, yl[5])
    vline(img, 19, 2, 5, yl[3])
    # Crisp square neck cutout interior (x=13..18, y=2..4)
    rect(img, 13, 2, 18, 4, og[1])
    # Inner collar drop thickness along top and left edges of square hole
    hline(img, 13, 18, 2, yl[0])
    vline(img, 13, 2, 4, yl[0])
    # Shaded lower ochre fabric visible inside the square neck opening
    hline(img, 14, 17, 3, yl[1])
    hline(img, 14, 18, 4, og[1])
    put(img, 18, 3, og[0])

    # 4. Two long split panels draped down the front (x=8..14 and x=17..23, y=5..14)
    # Left draped panel (x=8..14)
    vline(img, 8, 6, 14, yl[0])
    vline(img, 14, 6, 14, yl[0])
    hline(img, 8, 14, 14, yl[0])
    for y in range(5, 14):
        for x in range(9, 14):
            if y == 5:
                c = yl[4]
            elif y == 6:
                # Soft rollover highlight where cloth bends down over front edge
                c = yl[5] if x in (10, 11, 12) else yl[4]
            elif y == 12:
                # Gold-ochre upper hem stitch line
                c = yl[4]
            elif y == 13:
                # Deep burnt-ochre guard border trim at bottom hem
                c = og[2] if x < 13 else og[1]
            else:
                # Vertical cloth pleat shading
                if x == 9:
                    c = yl[4]
                elif x in (10, 12):
                    c = yl[3]
                elif x == 11:
                    c = yl[4] if y < 10 else yl[3]
                else:
                    c = yl[2]
            put(img, x, y, c)

    # Right draped panel (x=17..23), shaded slightly deeper for top-left light
    vline(img, 17, 6, 14, yl[0])
    vline(img, 23, 6, 14, yl[0])
    hline(img, 17, 23, 14, yl[0])
    for y in range(5, 14):
        for x in range(18, 23):
            if y == 5:
                c = yl[3]
            elif y == 6:
                c = yl[4] if x in (18, 19, 20) else yl[3]
            elif y == 12:
                c = yl[4] if x < 21 else yl[3]
            elif y == 13:
                c = og[2] if x < 21 else og[1]
            else:
                if x == 18:
                    c = yl[3]
                elif x in (19, 21):
                    c = yl[2]
                elif x == 20:
                    c = yl[3] if y < 10 else yl[2]
                else:
                    c = og[2]
            put(img, x, y, c)

    # Cast shadow from right draped panel onto the right stacked layers
    for y in range(7, 14):
        if y not in (8, 11):
            put(img, 24, y, og[1])

    # Central 2 px split gap (x=15..16, y=6..14) showing recessed stacked creases behind
    put(img, 15, 5, yl[2])
    put(img, 16, 5, yl[2])
    put(img, 15, 6, yl[0])
    put(img, 16, 6, yl[0])
    for y in range(7, 15):
        put(img, 15, y, ink[0] if y in (8, 11, 14) else yl[0])
        put(img, 16, y, yl[0] if y in (8, 11, 14) else og[1])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cavern-drip-shield", (32, 32), draw_cavern_drip_shield()),
        ("fa-dungeon-giant-lunch-pail", (32, 32), draw_dungeon_giant_lunch_pail()),
        ("fa-folded-guard-tabards", (32, 16), draw_folded_guard_tabards()),
    ]

    for sprite_id, (w, h), img in sprites:
        validate_sprite(img, w, h)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()