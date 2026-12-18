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
VALID_RGBS = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def pset(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        pset(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        pset(img, x, y, color)


def rect_fill(img, x1, y1, x2, y2, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


def wheel_plane_sdf(u, v):
    sy = 0.86
    wx = u
    wy = v / sy
    r = math.hypot(wx, wy)

    # Rim core band and center hub core
    d_rim = max(6.55 - r, r - 8.70)
    d_hub = r - 2.65
    d_best = min(d_rim, d_hub)

    # Six spokes and six blunt grips at 60-degree spacing
    for deg in (-90, -30, 30, 90, 150, -150):
        rad = math.radians(deg)
        ca = math.cos(rad)
        sa = math.sin(rad)
        t = wx * ca + wy * sa
        p = abs(-wx * sa + wy * ca)

        # Inner spoke shaft
        d_spoke = max(2.2 - t, t - 6.9, p - 0.56)
        if d_spoke < d_best:
            d_best = d_spoke

        # Grip neck
        d_neck = max(8.4 - t, t - 9.3, p - 0.65)
        if d_neck < d_best:
            d_best = d_neck

        # Blunt turned handle barrel
        d_grip = max(9.2 - t, t - 11.95, p - 1.08)
        if d_grip < d_best:
            d_best = d_grip

    return d_best


def build_helm_wheel():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    brass = PAL["yellow"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under chocks and wheel base
    hline(img, 5, 26, 29, pave[0])
    hline(img, 4, 13, 30, pave[0])
    hline(img, 18, 27, 30, pave[0])
    hline(img, 13, 18, 30, pave[0])
    hline(img, 5, 12, 29, ink[0])
    hline(img, 19, 26, 29, ink[0])
    hline(img, 6, 11, 30, ink[0])
    hline(img, 20, 25, 30, ink[0])

    # 2. Back cradle shoulders of the two tar-black chocks (behind wheel rim)
    for x in range(6, 12):
        vline(img, x, 21, 24, kuro[1])
        pset(img, x, 20 if x in (9, 10) else 21, kuro[0])
    for x in range(20, 26):
        vline(img, x, 21, 24, kuro[1])
        pset(img, x, 20 if x in (21, 22) else 21, kuro[0])

    # 3. 3/4 top-down extruded oak ship's wheel (top plane cy=12.6 to front face cy=16.4)
    cx = 16.0
    cy_back = 12.6
    cy_front = 16.4
    slices = 16

    for y in range(32):
        py = y + 0.5
        for x in range(32):
            px = x + 0.5
            d_front = wheel_plane_sdf(px - cx, py - cy_front)

            d_min = d_front
            best_s = 1.0
            for i in range(slices):
                s = i / float(slices - 1)
                cy_s = cy_back + s * (cy_front - cy_back)
                d_s = wheel_plane_sdf(px - cx, py - cy_s)
                if d_s < d_min:
                    d_min = d_s
                    best_s = s

            if d_min <= 0.0:
                if d_front > 0.0:
                    # Clearly visible 3/4 top plane of rim, spokes, and blunt grips
                    if px < 15.5:
                        col = wood[6] if d_front < 1.35 else wood[5]
                    elif px < 21.5:
                        col = wood[5]
                    else:
                        col = wood[4]
                    # Subtle oak wood grain texture on top plane
                    if (x * 3 + y * 5) % 11 == 0 and col == wood[5]:
                        col = wood[6] if x < 18 else wood[4]
                    if py > 16.5 and d_front > 1.7:
                        # Back inner crease on lower arch top ledge
                        col = wood[3]
                    pset(img, x, y, col)
                else:
                    # Front vertical face of oak wheel, grips, and spokes
                    d_above = wheel_plane_sdf(px - cx, (py - 1.0) - cy_front)
                    light = -0.62 * ((px - cx) / 12.0) - 0.78 * ((py - cy_front) / 11.0)
                    if d_above > 0.0 and py < 22.0 and px < 22.0:
                        # Crisp highlight bevel between top plane and front face
                        col = wood[6] if px < 14.5 else wood[5]
                    elif light > 0.36:
                        col = wood[4]
                    elif light > -0.10:
                        col = wood[3]
                    elif light > -0.48:
                        col = wood[2]
                    else:
                        col = wood[1]
                    # Oak grain variation on front rim face
                    if (x + y * 2) % 9 == 0 and col == wood[3]:
                        col = wood[4] if x < 16 else wood[2]
                    pset(img, x, y, col)
            elif d_min <= 0.92:
                # Material-locked darkest oak outline
                pset(img, x, y, wood[0])

    # 4. Two tar-black wedge chocks flanking & cradling the lower rim in 3/4 view
    # Left chock (x = 5..12, y = 21..29): sloped top plane (y = 22..25) + front face (y = 26..29)
    left_top = {5: 23, 6: 23, 7: 22, 8: 22, 9: 21, 10: 22, 11: 23, 12: 23}
    left_ridge = {5: 25, 6: 25, 7: 25, 8: 25, 9: 24, 10: 25, 11: 25, 12: 25}
    for x in range(5, 13):
        yt = left_top[x]
        yr = left_ridge[x]
        yb = 29
        for y in range(yt, yb + 1):
            if x in (5, 12) or y in (yt, yb):
                pset(img, x, y, kuro[0])
            elif y <= yr:
                # 3/4 top plane of left tar-black chock facing top-left light
                if y == yr and x in (6, 7, 8, 9):
                    pset(img, x, y, kuro[4])
                elif x <= 8:
                    pset(img, x, y, kuro[3])
                else:
                    pset(img, x, y, kuro[2])
            else:
                # Front face of left chock
                if y == yr + 1 and x <= 8:
                    pset(img, x, y, kuro[2])
                elif x >= 10 or y == yb - 1:
                    pset(img, x, y, kuro[1])
                else:
                    pset(img, x, y, kuro[2])
    pset(img, 6, 24, kuro[5])

    # Right chock (x = 19..26, y = 21..29): sloped top plane + shaded front face
    right_top = {19: 23, 20: 23, 21: 22, 22: 21, 23: 22, 24: 22, 25: 23, 26: 23}
    right_ridge = {19: 25, 20: 25, 21: 25, 22: 24, 23: 25, 24: 25, 25: 25, 26: 25}
    for x in range(19, 27):
        yt = right_top[x]
        yr = right_ridge[x]
        yb = 29
        for y in range(yt, yb + 1):
            if x in (19, 26) or y in (yt, yb):
                pset(img, x, y, kuro[0])
            elif y <= yr:
                # 3/4 top plane of right tar-black chock
                if x in (20, 21, 22) and y == yr:
                    pset(img, x, y, kuro[3])
                elif x <= 23:
                    pset(img, x, y, kuro[3])
                else:
                    pset(img, x, y, kuro[2])
            else:
                # Shaded front face of right chock
                if y == yr + 1 and x in (20, 21):
                    pset(img, x, y, kuro[2])
                else:
                    pset(img, x, y, kuro[1])
    pset(img, 22, 22, kuro[4])

    # 5. Forward-facing 3D brass hub (top barrel plane y=11..13 + circular front cap y=14..19)
    # Brass outline box/octagon
    hline(img, 14, 17, 11, brass[0])
    for y in range(12, 19):
        pset(img, 13, y, brass[0])
        pset(img, 18, y, brass[0])
    hline(img, 14, 17, 19, brass[0])

    # Cylindrical top plane of brass hub barrel (y = 12..13)
    pset(img, 14, 12, brass[4])
    pset(img, 15, 12, brass[5])
    pset(img, 16, 12, brass[4])
    pset(img, 17, 12, brass[3])
    pset(img, 14, 13, brass[4])
    pset(img, 15, 13, brass[4])
    pset(img, 16, 13, brass[3])
    pset(img, 17, 13, brass[2])

    # Forward-facing circular brass hub cap (y = 14..18)
    hline(img, 14, 17, 14, brass[4])
    pset(img, 14, 14, brass[5])
    pset(img, 17, 14, brass[2])

    for y in range(15, 19):
        for x in range(14, 18):
            if x + y <= 30:
                col = brass[4]
            elif x + y <= 32:
                col = brass[3]
            elif x + y <= 33:
                col = brass[2]
            else:
                col = brass[1]
            pset(img, x, y, col)

    # Central protruding brass axle pin
    pset(img, 15, 16, brass[5])
    pset(img, 16, 16, brass[3])
    pset(img, 15, 17, brass[2])
    pset(img, 16, 17, brass[1])

    # Corner rounding on brass cap
    pset(img, 13, 11, wood[2])
    pset(img, 18, 11, wood[2])
    pset(img, 13, 19, wood[1])
    pset(img, 18, 19, wood[1])
    pset(img, 14, 18, brass[0])
    pset(img, 17, 18, brass[0])

    return img


def draw_support_block_back(img, x1, x2, cedar):
    # Visible 3/4 top plane shoulders of low wooden support block behind/flanking float
    hline(img, x1 + 1, x2 - 1, 9, cedar[0])
    pset(img, x1, 10, cedar[0])
    pset(img, x2, 10, cedar[0])
    hline(img, x1 + 1, x2 - 1, 10, cedar[5])
    pset(img, x2 - 1, 10, cedar[4])
    pset(img, x1, 11, cedar[0])
    pset(img, x2, 11, cedar[0])
    hline(img, x1 + 1, x2 - 1, 11, cedar[4])
    pset(img, x1 + 1, 11, cedar[5])


def draw_support_block_front(img, x1, x2, cedar):
    # Front face of low block below the resting timber (y = 12..14)
    for y in range(12, 15):
        pset(img, x1, y, cedar[0])
        pset(img, x2, y, cedar[0])
    hline(img, x1 + 1, x2 - 1, 14, cedar[0])

    for x in range(x1 + 1, x2):
        # Cast shadow right under the timber middle, lit bevel on exposed side shoulders
        if x in (x1 + 1,):
            pset(img, x, 12, cedar[4])
            pset(img, x, 13, cedar[3])
        elif x in (x2 - 1,):
            pset(img, x, 12, cedar[2])
            pset(img, x, 13, cedar[1])
        else:
            pset(img, x, 12, cedar[1])
            pset(img, x, 13, cedar[3] if x < (x1 + x2) // 2 else cedar[2])


def build_outrigger_float():
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    dwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    cedar = PAL["cedar"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the two blocks and curved mid-belly
    hline(img, 10, 38, 14, pave[0])
    hline(img, 11, 20, 15, pave[0])
    hline(img, 28, 37, 15, pave[0])
    hline(img, 12, 19, 15, ink[0])
    hline(img, 29, 36, 15, ink[0])
    hline(img, 21, 27, 13, pave[0])

    # 2. Top plane shoulders of the two low blocks (left x=12..19, right x=29..36)
    draw_support_block_back(img, 12, 19, cedar)
    draw_support_block_back(img, 29, 36, cedar)

    # 3. Banana-shaped outrigger float curve profile (x = 2..45)
    # Left end (x = 2..11) curves sharply up into an upturned yellow tip;
    # center dips gently over and between the blocks; right stern curves up gracefully.
    profile = {
        2: (2, 4),
        3: (1, 5),
        4: (1, 6),
        5: (2, 7),
        6: (2, 8),
        7: (3, 9),
        8: (3, 9),
        9: (4, 10),
        10: (4, 10),
        11: (4, 11),
        12: (5, 11),
        13: (5, 11),
        14: (5, 11),
        15: (5, 11),
        16: (5, 11),
        17: (5, 11),
        18: (5, 11),
        19: (5, 11),
        20: (6, 12),
        21: (6, 12),
        22: (6, 12),
        23: (6, 12),
        24: (6, 12),
        25: (6, 12),
        26: (6, 12),
        27: (6, 12),
        28: (6, 12),
        29: (5, 11),
        30: (5, 11),
        31: (5, 11),
        32: (5, 11),
        33: (5, 11),
        34: (5, 11),
        35: (5, 11),
        36: (5, 11),
        37: (5, 11),
        38: (4, 10),
        39: (4, 10),
        40: (4, 10),
        41: (4, 9),
        42: (3, 9),
        43: (3, 8),
        44: (3, 7),
        45: (3, 6),
    }

    for x, (yt, yb) in profile.items():
        h = yb - yt + 1
        # Top plane spans ~40-45% of height above the front face
        top_h = max(1, int(round((h - 2) * 0.55)))
        y_ridge = yt + top_h

        for y in range(yt, yb + 1):
            # Curved 3D paint collar between upturned yellow bow tip and dark timber
            is_yellow = (x <= 9) or (x == 10 and y <= yt + 4) or (x == 11 and y <= yt + 2)

            if is_yellow:
                if x == 2 or y == yt or y == yb:
                    col = yellow[0]
                elif x == 11 and y == yt + 2:
                    col = yellow[0]
                elif x == 10 and y == yt + 4:
                    col = yellow[0]
                elif y <= y_ridge:
                    # 3/4 top plane of upturned yellow tip
                    if y == y_ridge and x <= 8:
                        col = yellow[5]
                    elif x <= 6 and y == yt + 1:
                        col = yellow[5]
                    else:
                        col = yellow[4]
                else:
                    # Shaded front/lower curve of yellow tip
                    if y == y_ridge + 1:
                        col = yellow[3]
                    elif y == yb - 1:
                        col = yellow[1]
                    else:
                        col = yellow[2]
                pset(img, x, y, col)
            else:
                if x == 45 or y == yt or y == yb:
                    col = dwood[0]
                elif y <= y_ridge:
                    # 3/4 dark upper curve (top plane of hardwood timber)
                    if y == yt + 1 and top_h >= 3:
                        col = dwood[3]
                    elif y == y_ridge:
                        col = dwood[5] if x < 39 else dwood[4]
                    else:
                        col = dwood[4]
                    # Subtle longitudinal wood-grain texture
                    if (x + y * 3) % 7 == 0 and col == dwood[4]:
                        col = dwood[5] if x < 34 else dwood[3]
                else:
                    # Shaded front hull face
                    if y == y_ridge + 1 and x < 38:
                        col = dwood[2]
                    else:
                        col = dwood[1]
                    if (x * 2 + y) % 8 == 0 and col == dwood[2]:
                        col = dwood[3]
                pset(img, x, y, col)

        # Clean outline continuity where contour steps vertically
        if x > 2:
            pyt, pyb = profile[x - 1]
            is_yel_top = x <= 11
            is_yel_bot = x <= 9
            top_out = yellow[0] if is_yel_top else dwood[0]
            bot_out = yellow[0] if is_yel_bot else dwood[0]
            if yt > pyt:
                for yy in range(pyt, yt + 1):
                    pset(img, x - 1, yy, yellow[0] if (x - 1) <= 11 else dwood[0])
            elif yt < pyt:
                for yy in range(yt, pyt + 1):
                    pset(img, x, yy, top_out)
            if yb < pyb:
                for yy in range(yb, pyb + 1):
                    pset(img, x - 1, yy, yellow[0] if (x - 1) <= 9 else dwood[0])
            elif yb > pyb:
                for yy in range(pyb, yb + 1):
                    pset(img, x, yy, bot_out)

    # 4. Front faces of the two low blocks underneath the timber
    draw_support_block_front(img, 12, 19, cedar)
    draw_support_block_front(img, 29, 36, cedar)

    # 5. Two braided blue lashings wrapping across the dark upper curve & down front face
    for lx in (14, 31):
        # Proud 4px-wide twin-coil lashing at x = lx..lx+3
        for dx in range(4):
            x = lx + dx
            yt, yb = profile[x]
            # Slightly proud rope top outline at y = yt - 1 on inner two strands
            top_o = yt - 1 if dx in (1, 2) else yt
            pset(img, x, top_o, blue[0])
            pset(img, x, yb, blue[0])

            # Upper curve (top plane of lashing, y = top_o + 1 .. yt + 3)
            for y in range(top_o + 1, yt + 4):
                if dx == 0:
                    col = blue[4] if y == yt + 2 else blue[3]
                elif dx == 1:
                    col = blue[5] if y in (yt + 1, yt + 2) else blue[4]
                elif dx == 2:
                    # Groove between twin rope wraps
                    col = blue[3] if y == yt + 2 else blue[2]
                else:
                    col = blue[4] if y == yt + 2 else blue[3]
                pset(img, x, y, col)

            # Front face of lashing (shaded side wrapping down toward support block)
            for y in range(yt + 4, yb):
                if dx in (0, 1):
                    col = blue[2]
                elif dx == 2:
                    col = blue[1]
                else:
                    col = blue[2] if y == yt + 4 else blue[1]
                pset(img, x, y, col)

    return img


def draw_single_fin(img, x0, shade_bias):
    kuro = PAL["kuro"]
    ochre = PAL["yellow"]
    wood = PAL["wood"]
    soil = PAL["soil"]
    straw = PAL["straw"]

    # 1. Open ochre foot pocket at the back (y = 1..7, local u = 3..10)
    # Row y=1: upper collar outline
    for u in range(4, 10):
        pset(img, x0 + u, 1, ochre[0])

    # Rows y=2..3: open foot cavity rimmed by ochre rubber lip
    for y in (2, 3):
        pset(img, x0 + 3, y, ochre[0])
        pset(img, x0 + 4, y, ochre[4 - shade_bias])
        # Dark interior opening into the hollow pocket
        pset(img, x0 + 5, y, wood[0])
        pset(img, x0 + 6, y, wood[0])
        pset(img, x0 + 7, y, ochre[0])
        pset(img, x0 + 8, y, ochre[1])
        pset(img, x0 + 9, y, ochre[2])
        pset(img, x0 + 10, y, ochre[0])

    # Row y=4: front arch lip closing over the instep + black side rail roots
    pset(img, x0 + 2, 4, kuro[0])
    pset(img, x0 + 3, 4, ochre[0])
    pset(img, x0 + 4, 4, ochre[5 if shade_bias == 0 else 4])
    pset(img, x0 + 5, 4, ochre[4])
    pset(img, x0 + 6, 4, ochre[4 - shade_bias])
    pset(img, x0 + 7, 4, ochre[3])
    pset(img, x0 + 8, 4, ochre[2])
    pset(img, x0 + 9, 4, ochre[1])
    pset(img, x0 + 10, 4, ochre[0])
    pset(img, x0 + 11, 4, kuro[0])

    # Row y=5: convex ochre instep dome flanked by black blade side rails
    pset(img, x0 + 2, 5, kuro[0])
    pset(img, x0 + 3, 5, kuro[3])
    pset(img, x0 + 4, 5, ochre[4])
    pset(img, x0 + 5, 5, ochre[4 - shade_bias])
    pset(img, x0 + 6, 5, ochre[3])
    pset(img, x0 + 7, 5, ochre[3])
    pset(img, x0 + 8, 5, ochre[2])
    pset(img, x0 + 9, 5, ochre[1])
    pset(img, x0 + 10, 5, kuro[1])
    pset(img, x0 + 11, 5, kuro[0])

    # Row y=6: tapered ochre toe merging into flaring black blade
    pset(img, x0 + 1, 6, kuro[0])
    pset(img, x0 + 2, 6, kuro[4])
    pset(img, x0 + 3, 6, kuro[2])
    pset(img, x0 + 4, 6, ochre[0])
    pset(img, x0 + 5, 6, ochre[3])
    pset(img, x0 + 6, 6, ochre[3 - shade_bias])
    pset(img, x0 + 7, 6, ochre[2])
    pset(img, x0 + 8, 6, ochre[1])
    pset(img, x0 + 9, 6, ochre[0])
    pset(img, x0 + 10, 6, kuro[2])
    pset(img, x0 + 11, 6, kuro[2])
    pset(img, x0 + 12, 6, kuro[0])

    # Row y=7: rounded toe border of ochre pocket + widening black blade
    pset(img, x0 + 1, 7, kuro[0])
    pset(img, x0 + 2, 7, kuro[4])
    pset(img, x0 + 3, 7, kuro[3])
    pset(img, x0 + 4, 7, kuro[2])
    pset(img, x0 + 5, 7, ochre[0])
    pset(img, x0 + 6, 7, ochre[2])
    pset(img, x0 + 7, 7, ochre[1])
    pset(img, x0 + 8, 7, ochre[0])
    pset(img, x0 + 9, 7, kuro[1])
    pset(img, x0 + 10, 7, kuro[2])
    pset(img, x0 + 11, 7, kuro[3])
    pset(img, x0 + 12, 7, kuro[0])

    # 2. Broad black diving blade flaring forward to double-scalloped tips (u = 0..13)
    # Three forward rib points (u=2, u=6..7, u=11) with two 2px-deep scallop arches (u=3..5, u=8..10)
    y_tip = [11, 12, 13, 12, 11, 12, 13, 13, 12, 11, 12, 13, 12, 11]

    for u in range(14):
        yt_end = y_tip[u]
        for y in range(8, yt_end + 1):
            if u in (0, 13):
                col = kuro[0]
            elif y == yt_end:
                # Crisp front bevel along the scalloped blade edge facing viewer
                col = kuro[4] if u <= 7 else kuro[3]
            elif u == 1:
                # Raised left rubber rail catching top-left light
                col = kuro[5] if (y in (9, 10) and shade_bias == 0) else kuro[4]
            elif u == 2:
                col = kuro[3] if y >= 11 else kuro[2]
            elif u in (3, 4, 5):
                # Left broad blade channel
                col = kuro[3] if (u <= 4 and y >= 9) else kuro[2]
            elif u == 6:
                # Central thrust spine (lit left slope)
                col = kuro[4]
            elif u == 7:
                # Central thrust spine (shaded right slope)
                col = kuro[1]
            elif u in (8, 9, 10):
                # Right broad blade channel
                col = kuro[2] if (u <= 9 and y >= 10) else kuro[1]
            elif u == 11:
                # Raised right rubber rail inner ridge
                col = kuro[3]
            else:
                # Shaded outer slope of right rail
                col = kuro[1]
            pset(img, x0 + u, y, col)

        # Front vertical thickness edge (material-locked darkest rubber shade)
        pset(img, x0 + u, yt_end + 1, kuro[0])

        # Warm sandy contact shadow hugging the scalloped contour
        if yt_end + 2 < 16:
            pset(img, x0 + u, yt_end + 2, soil[0] if u in (2, 4, 6, 7, 9, 11) else soil[1])
        if yt_end == 11 and yt_end + 3 < 16:
            pset(img, x0 + u, yt_end + 3, straw[0] if u in (4, 9) else soil[1])


def build_diving_fins():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    soil = PAL["soil"]
    straw = PAL["straw"]

    # Warm sand contact shadow seam between and around the two resting fins
    for y in range(6, 15):
        pset(img, 15, y, soil[0] if y >= 8 else soil[1])
        pset(img, 16, y, soil[1] if y < 12 else straw[0])
    pset(img, 15, 14, straw[1])
    pset(img, 3, 5, soil[1])
    pset(img, 12, 5, soil[0])
    pset(img, 19, 5, soil[1])
    pset(img, 28, 5, soil[0])

    # Left and right broad black fins side by side
    draw_single_fin(img, 1, 0)
    draw_single_fin(img, 17, 1)

    # Subtle displaced sand grains right against the outer resting edges
    pset(img, 0, 11, straw[1])
    pset(img, 0, 12, soil[1])
    pset(img, 31, 11, soil[1])
    pset(img, 31, 12, soil[0])

    return img


def main():
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    random.seed(1632)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-helm-wheel", (32, 32), build_helm_wheel()),
        ("fa-harbor-outrigger-float", (48, 16), build_outrigger_float()),
        ("fa-harbor-diving-fins", (32, 16), build_diving_fins()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()