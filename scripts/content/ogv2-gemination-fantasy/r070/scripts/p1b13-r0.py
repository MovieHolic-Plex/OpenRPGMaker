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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PAL = {name: [hex_to_rgb(c) + (255,) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgb(c) for cols in PALETTE_HEX.values() for c in cols}


def px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img, x1, x2, y, color):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img, x, y1, y2, color):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img, x1, y1, x2, y2, color):
    for y in range(min(y1, y2), max(y1, y2) + 1):
        hline(img, x1, x2, y, color)


def draw_singing_bass_drum():
    """48x32: Horizontal red marching drum in two oak wedges, broad foot pedal beside its cream circular head."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    red = PAL["red"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    yellow = PAL["yellow"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadows on floor
    hline(img, 2, 30, 30, shd[1])
    hline(img, 1, 31, 29, shd[0])
    hline(img, 2, 30, 28, shd[0])
    px(img, 1, 30, shd[1])
    px(img, 31, 30, shd[1])

    hline(img, 34, 45, 30, shd[1])
    hline(img, 33, 46, 29, shd[0])
    hline(img, 33, 46, 28, shd[0])
    px(img, 33, 30, shd[1])
    px(img, 46, 29, shd[1])

    # 2. Back/outer portions of the two oak cradle wedges (3/4 top plane visible)
    # Left oak wedge (x=1..10, y=18..29)
    for x in range(1, 11):
        # Sloped top plane & front face height
        top_back = 18 if x <= 4 else 18 + (x - 4)
        top_front = 21 if x <= 3 else 21 + int((x - 3) * 0.85)
        for y in range(top_back, 29):
            if x == 1 or y == 28 or y == top_back:
                px(img, x, y, wood[0])
            elif y < top_front:
                # 3/4 sloped top plane of left oak wedge (brightly lit from top-left)
                c = wood[6] if (x <= 4 and y == top_back + 1) else wood[5]
                px(img, x, y, c)
            elif y == top_front:
                px(img, x, y, wood[6] if x <= 4 else wood[5])
            else:
                # Front oak block face with subtle horizontal grain
                c = wood[4] if (y + x) % 3 != 0 else wood[3]
                if x >= 8:
                    c = wood[3]
                px(img, x, y, c)
    vline(img, 10, 26, 28, wood[0])

    # Right oak wedge (x=22..31, y=18..29)
    for x in range(22, 32):
        rx_mir = 32 - x
        top_back = 18 if rx_mir <= 4 else 18 + (rx_mir - 4)
        top_front = 21 if rx_mir <= 3 else 21 + int((rx_mir - 3) * 0.85)
        for y in range(top_back, 29):
            if x == 31 or y == 28 or y == top_back:
                px(img, x, y, wood[0])
            elif y < top_front:
                # Inward/top plane of right oak wedge
                c = wood[5] if y == top_back + 1 else wood[4]
                px(img, x, y, c)
            elif y == top_front:
                px(img, x, y, wood[4] if x < 29 else wood[3])
            else:
                # Front face shaded slightly darker on the right side
                c = wood[3] if (y + x) % 3 != 0 else wood[2]
                if x >= 29:
                    c = wood[2]
                px(img, x, y, c)
    vline(img, 22, 26, 28, wood[0])

    # 3. Horizontal red marching drum top plane (receding cylinder barrel between front and rear hoops)
    cx = 16.0
    cy_back = 10.2
    rx_drum = 11.2
    ry_back = 8.4
    cy_front = 18.8
    ry_front = 9.4

    for x in range(5, 28):
        nx = (x - cx) / rx_drum
        if abs(nx) > 1.0:
            continue
        arc_b = math.sqrt(max(0.0, 1.0 - nx * nx))
        yb = int(round(cy_back - ry_back * arc_b))
        yf = int(round(cy_front - ry_front * arc_b))

        # Radial shading across top of horizontal red cylinder (light from top-left)
        if x <= 5 or x >= 27:
            shell_c = red[0]
            hoop_c = red[0]
        elif x <= 7:
            shell_c = red[3]
            hoop_c = red[4]
        elif x <= 12:
            shell_c = red[4]
            hoop_c = red[5]
        elif x <= 17:
            shell_c = red[3]
            hoop_c = red[4]
        elif x <= 21:
            shell_c = red[2]
            hoop_c = red[3]
        elif x <= 24:
            shell_c = red[1]
            hoop_c = red[2]
        else:
            shell_c = red[1]
            hoop_c = red[1]

        for y in range(yb, max(yf + 2, 19)):
            if x == 5 or x == 27 or y == yb:
                px(img, x, y, red[0])
            elif y <= yb + 2:
                # Rear hoop band
                px(img, x, y, hoop_c if y == yb + 1 else red[max(1, red.index(hoop_c) - 1)])
            elif y == yb + 3:
                # Seam behind rear hoop
                px(img, x, y, red[1] if x < 21 else red[0])
            else:
                # Gloss streak near top-left of red shell
                c = red[5] if (9 <= x <= 12 and y == yb + 5) else shell_c
                px(img, x, y, c)

    # Zigzag marching tension cords + golden leather ears across the exposed top plane
    rope_anchors_back = [7, 11, 15, 19, 23, 25]
    rope_anchors_front = [9, 13, 17, 21, 24]
    draw = ImageDraw.Draw(img)

    def back_y(xv):
        nx = max(-0.98, min(0.98, (xv - cx) / rx_drum))
        return int(round(cy_back - ry_back * math.sqrt(1.0 - nx * nx))) + 3

    def front_y(xv):
        nx = max(-0.98, min(0.98, (xv - cx) / rx_drum))
        return int(round(cy_front - ry_front * math.sqrt(1.0 - nx * nx))) - 1

    for i, xf in enumerate(rope_anchors_front):
        xb1 = rope_anchors_back[i]
        xb2 = rope_anchors_back[i + 1]
        rc1 = cream[5] if xf <= 15 else cream[3]
        rc2 = cream[4] if xf <= 17 else cream[2]
        draw.line([(xb1, back_y(xb1)), (xf, front_y(xf))], fill=rc1)
        draw.line([(xf, front_y(xf)), (xb2, back_y(xb2))], fill=rc2)
        # Golden-tan leather tension tug mid-cord
        mx, my = (xb1 + xf) // 2, (back_y(xb1) + front_y(xf)) // 2
        px(img, mx, my, yellow[4] if mx <= 16 else yellow[2])

    # 4. Front circular red hoop & cream-colored circular head
    rx_in = 8.6
    ry_in = 7.3
    for y in range(9, 29):
        for x in range(5, 28):
            dx = (x - cx) / rx_drum
            dy = (y - cy_front) / ry_front
            d_out = dx * dx + dy * dy
            if d_out > 1.04:
                continue

            dxi = (x - cx) / rx_in
            dyi = (y - cy_front) / ry_in
            d_in = dxi * dxi + dyi * dyi

            if d_out >= 0.84:
                # Outer dark red outline of front circular hoop
                px(img, x, y, red[0])
            elif d_in >= 1.0:
                # Front circular red hoop thickness, shaded with top-left light
                light = -dx * 0.7 - dy * 0.7
                if light > 0.45:
                    hc = red[5]
                elif light > 0.12:
                    hc = red[4]
                elif light > -0.25:
                    hc = red[3]
                elif light > -0.58:
                    hc = red[2]
                else:
                    hc = red[1]
                px(img, x, y, hc)
            elif d_in >= 0.82:
                # Inner hoop bevel / recessed rim shadow onto cream skin
                if dx < 0.15 and dy < 0.15:
                    px(img, x, y, cream[1])
                else:
                    px(img, x, y, cream[2])
            else:
                # Cream-colored circular drumhead
                light = -dx * 0.55 - dy * 0.55
                ring = math.sqrt(d_in)
                if 0.36 <= ring <= 0.44:
                    # Subtle pub bass drum resonant center ring
                    cc = cream[4] if light >= 0 else cream[3]
                elif light > 0.32:
                    cc = cream[6]
                elif light > -0.15:
                    cc = cream[5]
                elif light > -0.52:
                    cc = cream[4]
                else:
                    cc = cream[3]
                px(img, x, y, cc)

    # Brass/rope claw hooks spaced around the front circular hoop
    claw_pts = [(9, 11), (13, 10), (18, 10), (23, 12), (7, 16), (25, 16), (7, 22), (25, 22), (16, 27)]
    for hx, hy in claw_pts:
        px(img, hx, hy, yellow[4] if (hx + hy) < 33 else yellow[2])

    # Subtle striker beat mark on right-center of cream head
    px(img, 19, 18, cream[3])
    px(img, 20, 18, cream[4])
    px(img, 19, 19, cream[4])

    # 5. Broad foot pedal on the floor beside the cream circular head (x=33..46, y=13..29)
    # Dark steel floor baseplate (x=33..45, y=20..29)
    rect(img, 33, 21, 45, 28, steel[0])
    rect(img, 34, 22, 44, 27, steel[1])
    hline(img, 34, 43, 22, steel[2])

    # Twin upright frame posts & crossbar axle
    rect(img, 34, 13, 35, 21, steel[0])
    vline(img, 35, 14, 20, steel[4])
    px(img, 35, 13, steel[5])

    rect(img, 43, 13, 44, 21, steel[0])
    vline(img, 43, 14, 20, steel[3])

    # Coiled tension spring on right side of pedal frame
    vline(img, 45, 15, 21, steel[0])
    for sy in range(15, 21):
        px(img, 45, sy, steel[4] if sy % 2 == 1 else steel[1])
        px(img, 46, sy, steel[0])

    # Horizontal axle & central drive cam
    hline(img, 36, 42, 14, steel[5])
    hline(img, 36, 42, 15, steel[2])
    hline(img, 36, 42, 13, steel[0])
    rect(img, 38, 13, 40, 16, steel[0])
    rect(img, 38, 14, 39, 15, steel[6])
    px(img, 39, 16, steel[3])

    # Broad footboard (x=35..43, y=17..28) showing clear 3/4 top surface + front heel thickness
    rect(img, 35, 17, 43, 28, steel[0])
    for fy in range(18, 27):
        for fx in range(36, 43):
            if fx == 36:
                fc = steel[5] if fy < 24 else steel[4]
            elif fx == 42:
                fc = steel[2]
            elif fy < 22:
                fc = steel[4]
            else:
                fc = steel[3]
            px(img, fx, fy, fc)
    px(img, 36, 18, steel[6])
    px(img, 37, 18, steel[5])

    # Textured horizontal grip grooves & heel block on broad footboard
    for gy in (19, 21, 23):
        hline(img, 37, 41, gy, steel[1])
    hline(img, 36, 42, 25, steel[1])
    hline(img, 36, 41, 26, steel[5])
    # Front thickness of heel plate
    hline(img, 36, 42, 27, steel[2])

    # Beater rod & plump cream felt striker poised right beside the drumhead
    shaft_pts = [(38, 13), (37, 13), (36, 12), (35, 12), (34, 11), (33, 11)]
    for sx, sy in shaft_pts:
        px(img, sx, sy - 1, steel[0])
        px(img, sx, sy + 1, steel[0])
    for sx, sy in shaft_pts:
        px(img, sx, sy, steel[6] if sx <= 36 else steel[4])

    # Round felt mallet head at (29..33, 8..12)
    for my in range(8, 13):
        for mx in range(29, 34):
            dist = (mx - 31.0) ** 2 + (my - 10.0) ** 2
            if dist <= 5.2:
                if dist >= 3.1:
                    px(img, mx, my, cream[0])
                elif mx <= 30 and my <= 9:
                    px(img, mx, my, cream[6])
                elif mx + my <= 41:
                    px(img, mx, my, cream[5])
                else:
                    px(img, mx, my, cream[3])

    return img


def draw_pie_slice_cabinet():
    """32x48: Wedge-shaped golden cupboard point-forward, thick crimped top, two open red shelves in broad side."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    yel = PAL["yellow"]
    org = PAL["orange"]
    red = PAL["red"]
    shd = PAL["asphalt"]

    def s_off(x):
        # Gentle upward slope from forward point x=8 to right corner x=27
        return int(round((x - 8) * 5.0 / 19.0))

    # 1. Soft opaque contact shadow under the wedge footprint
    for x in range(3, 29):
        if x <= 8:
            yb = 37 + (x - 4) * 2
        else:
            yb = 45 - s_off(x)
        px(img, x, yb + 1, shd[0])
        if 5 <= x <= 27:
            px(img, x, yb + 2, shd[1])
    px(img, 29, 41, shd[1])
    px(img, 28, 42, shd[1])

    # 2. Golden wedge cupboard body (point-forward at x=8)
    # Left narrow radial side (x=4..8, brightly lit from top-left)
    for x in range(4, 9):
        y_bot = 37 + (x - 4) * 2
        y_top = 8 + (x - 4) * 2
        for y in range(y_top, y_bot + 1):
            if x == 4 or y == y_bot:
                px(img, x, y, yel[0])
            elif x == 8:
                # Crisp forward-pointing vertical corner highlight ridge
                px(img, x, y, yel[5] if y < 34 else yel[4])
            elif x == 6 and (y_top + 6) <= y <= (y_bot - 4):
                # Inset carpenter panel groove on left side
                px(img, x, y, yel[2])
            elif x == 7 and (y_top + 6) <= y <= (y_bot - 4):
                px(img, x, y, yel[5])
            else:
                px(img, x, y, yel[4] if y < 30 else yel[3])

    # Broad right-front side (x=9..27, 19px wide)
    for x in range(9, 28):
        off = s_off(x)
        y_bot = 45 - off
        y_top = 12
        # Decorative foot cutout under center of bottom skirt
        is_arch_cutout = (14 <= x <= 21)
        eff_bot = (y_bot - 1) if is_arch_cutout else y_bot

        if is_arch_cutout:
            px(img, x, y_bot, shd[0])

        for y in range(y_top, eff_bot + 1):
            if x == 27 or y == eff_bot:
                px(img, x, y, yel[0])
            elif x == 26:
                px(img, x, y, yel[1])
            else:
                # Smooth top-left to bottom-right golden shading on broad cabinet frame
                c = yel[3] if (x + y * 0.4) < 28 else yel[2]
                if y == eff_bot - 1:
                    c = yel[2] if x < 18 else yel[1]
                px(img, x, y, c)

    # Plinth molding highlight line above cabinet feet
    for x in range(9, 26):
        y_plinth = 42 - s_off(x)
        px(img, x, y_plinth, yel[4] if x < 18 else yel[3])

    # Middle horizontal divider rail accent between the two shelves
    for x in range(10, 26):
        off = s_off(x)
        px(img, x, 31 - off, yel[4] if x < 19 else yel[3])
        px(img, x, 32 - off, yel[2] if x < 19 else yel[1])

    # 3. Two open red shelves cut deep into the broad side (x=11..25)
    for shelf_top_base in (21, 33):
        for x in range(11, 26):
            off = s_off(x)
            y1 = shelf_top_base - off
            for dy in range(9):
                y = y1 + dy
                if dy == 0 or x == 11 or x == 25:
                    # Cutout inner frame outline & top overhang cast shadow
                    px(img, x, y, red[0])
                elif x == 12:
                    # Shadowed left interior cheek wall of recessed shelf
                    px(img, x, y, red[4] if dy == 7 else (red[1] if dy < 8 else red[0]))
                elif x == 13:
                    if dy <= 6:
                        px(img, x, y, red[1])
                    elif dy == 7:
                        px(img, x, y, red[5])
                    else:
                        px(img, x, y, red[2])
                elif x == 14 and dy <= 5:
                    # Inner vertical corner crease where left cheek meets back wall
                    px(img, x, y, red[0])
                else:
                    # Recessed crimson back wall (dy=1..5) + horizontal red shelf floor (dy=6..8)
                    if dy == 1:
                        px(img, x, y, red[1])
                    elif dy <= 5:
                        # Subtle vertical tongue-and-groove plank lines on red back wall
                        c = red[1] if (x in (18, 22)) else red[2]
                        px(img, x, y, c)
                    elif dy == 6:
                        # Inner half of flat red shelf floor
                        px(img, x, y, red[3] if x < 21 else red[2])
                    elif dy == 7:
                        # Lit front surface of flat red shelf floor
                        if x <= 16:
                            c = red[5]
                        elif x <= 22:
                            c = red[4]
                        else:
                            c = red[3]
                        px(img, x, y, c)
                    else:
                        # Front edge bevel of red shelf board
                        px(img, x, y, red[1] if x < 20 else red[0])

    # Cast shadow directly beneath the overhanging crimped pie-crust top
    for x in range(4, 28):
        if x <= 8:
            y_sh = 10 + int(round((x - 2) * 9.0 / 6.0))
        else:
            y_sh = 19 - int(round((x - 8) * 5.0 / 21.0))
        if x == 4 or x == 27:
            px(img, x, y_sh, yel[0])
        elif x <= 8:
            px(img, x, y_sh, yel[2])
        else:
            px(img, x, y_sh, yel[1] if x < 20 else yel[0])

    # 4. Wedge-shaped golden pie top & thick crimped crust rim (y=2..19)
    def back_arc_y(x):
        t = max(0.0, min(1.0, (x - 2.0) / 27.0))
        chord = 7.0 + 4.0 * t
        arch = 6.8 * math.sin(math.pi * t)
        return chord - arch

    def front_edge_y(x):
        if x <= 8:
            return 7.0 + (x - 2.0) * (9.0 / 6.0)
        return 16.0 - (x - 8.0) * (5.0 / 21.0)

    # Fill inner golden pie-slice top plane first
    for x in range(2, 30):
        yb = int(round(back_arc_y(x)))
        yf = int(round(front_edge_y(x)))
        for y in range(yb, yf + 1):
            # Golden top plane with gentle top-left to right warm baked gradient
            if x + y < 22:
                c = yel[4]
            elif x < 22:
                c = yel[3]
            else:
                c = org[4]
            px(img, x, y, c)

    # Subtle decorative baker's vent slits on the golden pie top plane
    for vx, vy in [(11, 9), (12, 9), (15, 7), (16, 7), (16, 11), (17, 11)]:
        px(img, vx, vy, org[2])
        px(img, vx, vy + 1, yel[5])

    # Thick scalloped/crimped crust ridge arching across the broad back curve
    for x in range(2, 30):
        crimp_phase = (x - 2) % 4
        bump = -1 if crimp_phase in (1, 2) and 4 <= x <= 27 else 0
        yb = int(round(back_arc_y(x))) + bump
        yf = int(round(front_edge_y(x)))
        crimp_bot = min(yf, yb + 3)

        for y in range(yb, crimp_bot + 1):
            if y == yb or x == 2 or x == 29:
                px(img, x, y, yel[0])
            elif crimp_phase == 0:
                # Pinched crimp valley between puffy dough scallops
                px(img, x, y, org[2] if y == yb + 1 else yel[2])
            elif y == yb + 1:
                px(img, x, y, yel[5] if x < 21 else yel[4])
            elif y == yb + 2:
                px(img, x, y, yel[4] if x < 18 else org[4])
            else:
                px(img, x, y, org[3] if crimp_phase == 3 else yel[2])

    # Thick crimped/fluted overhanging front apron (3px vertical thickness around front edges)
    for x in range(2, 30):
        yf = int(round(front_edge_y(x)))
        # Top inner lip highlight along front edges
        if 3 <= x <= 28:
            px(img, x, yf, yel[5] if x <= 14 else yel[4])

        flute = (x % 3 == 0)
        for dy in (1, 2, 3):
            y = yf + dy
            if x == 2 or x == 29 or dy == 3:
                px(img, x, y, yel[0])
            elif x < 8:
                # Lit left overhang apron with fluted crimp texture
                if flute:
                    c = yel[2] if dy == 2 else yel[3]
                else:
                    c = yel[5] if dy == 1 else yel[4]
                px(img, x, y, c)
            elif x == 8:
                # Forward-pointing thick pie-tip nose
                px(img, x, y, yel[5] if dy == 1 else yel[4])
            else:
                # Broad front-right overhang apron with crimped flutes
                if flute:
                    c = org[2] if dy == 2 else yel[2]
                else:
                    c = yel[4] if (dy == 1 and x < 22) else (yel[3] if x < 24 else org[3])
                px(img, x, y, c)

    return img


def draw_malt_sprout_tray():
    """32x16: Shallow oval oak tray on two cleats, dense golden malt mat, three broad tufts of pale shoots at back rim."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rng = random.Random(2026)

    wood = PAL["wood"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    moss = PAL["moss"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor (y=13..15)
    hline(img, 5, 26, 14, shd[1])
    hline(img, 8, 23, 14, shd[0])
    hline(img, 6, 11, 15, shd[0])
    hline(img, 20, 25, 15, shd[0])
    px(img, 5, 15, shd[1])
    px(img, 12, 15, shd[1])
    px(img, 19, 15, shd[1])
    px(img, 26, 15, shd[1])

    # 2. Two oak cleats supporting the tray (left x=6..11, right x=20..25, y=11..14)
    # Left cleat (lit from top-left)
    rect(img, 6, 11, 11, 14, wood[0])
    px(img, 7, 12, wood[5])
    px(img, 8, 12, wood[4])
    px(img, 9, 12, wood[3])
    px(img, 10, 12, wood[2])
    px(img, 7, 13, wood[6])
    px(img, 8, 13, wood[5])
    px(img, 9, 13, wood[4])
    px(img, 10, 13, wood[3])

    # Right cleat (slightly darker on right side)
    rect(img, 20, 11, 25, 14, wood[0])
    px(img, 21, 12, wood[3])
    px(img, 22, 12, wood[3])
    px(img, 23, 12, wood[2])
    px(img, 24, 12, wood[1])
    px(img, 21, 13, wood[4])
    px(img, 22, 13, wood[3])
    px(img, 23, 13, wood[3])
    px(img, 24, 13, wood[2])

    # 3. Shallow oval oak tray (3/4 top-down ellipse + curved shallow front wall)
    cx = 15.5
    cy_top = 7.0
    rx_out = 14.4
    ry_out = 3.7

    cy_bot = 8.9
    rx_bot = 13.9
    ry_bot = 3.5

    # Draw shallow front wall & bottom curve first
    for y in range(3, 13):
        for x in range(1, 31):
            d_top = ((x - cx) / rx_out) ** 2 + ((y - cy_top) / ry_out) ** 2
            d_bot = ((x - cx) / rx_bot) ** 2 + ((y - cy_bot) / ry_bot) ** 2
            if d_top <= 1.0 or (y >= 7 and d_bot <= 1.0):
                # Check if outer silhouette boundary
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nx, ny = x + ox, y + oy
                    dt2 = ((nx - cx) / rx_out) ** 2 + ((ny - cy_top) / ry_out) ** 2
                    db2 = ((nx - cx) / rx_bot) ** 2 + ((ny - cy_bot) / ry_bot) ** 2
                    if not (dt2 <= 1.0 or (ny >= 7 and db2 <= 1.0)):
                        is_edge = True
                        break
                if is_edge:
                    px(img, x, y, wood[0])
                else:
                    # Oak side wall shading with subtle horizontal wood grain
                    if x <= 7:
                        wc = wood[5] if y % 2 == 0 else wood[4]
                    elif x <= 14:
                        wc = wood[4] if (x + y) % 3 != 0 else wood[5]
                    elif x <= 21:
                        wc = wood[3] if (x + y) % 3 != 0 else wood[4]
                    elif x <= 26:
                        wc = wood[2]
                    else:
                        wc = wood[1]
                    px(img, x, y, wc)

    # Top oval oak rim lip & dense golden malt bed inside
    rx_malt = 12.5
    ry_malt = 2.65
    for y in range(3, 11):
        for x in range(2, 30):
            d_top = ((x - cx) / rx_out) ** 2 + ((y - cy_top) / ry_out) ** 2
            if d_top > 0.96:
                continue
            d_malt = ((x - cx) / rx_malt) ** 2 + ((y - 7.1) / ry_malt) ** 2
            if d_malt > 1.0:
                # Top plane of oak tray rim
                if d_top > 0.78 and y <= 5:
                    px(img, x, y, wood[0])
                elif x <= 11:
                    px(img, x, y, wood[6] if y >= 7 else wood[5])
                elif x <= 21:
                    px(img, x, y, wood[5] if y >= 8 else wood[4])
                else:
                    px(img, x, y, wood[3] if y >= 8 else wood[2])
            else:
                # Dense mat of golden malted grain kernels
                r = rng.random()
                if y == 5 and x < 18 and d_malt > 0.72:
                    # Slight inner rim shadow along back-left oak wall
                    mc = yel[1]
                elif (x + y * 2) % 3 == 0:
                    mc = yel[5] if (x < 17 and r > 0.35) else yel[4]
                elif (x * 3 + y) % 4 == 0:
                    mc = org[3] if x > 18 else yel[2]
                else:
                    mc = yel[3] if x < 22 else yel[2]
                px(img, x, y, mc)

    # Hand-placed crisp golden barley kernel highlights so the malt mat reads sharply at 1x
    kernel_highlights = [
        (6, 7, yel[5]), (7, 7, yel[3]), (9, 6, yel[5]), (10, 6, yel[4]),
        (11, 8, yel[5]), (12, 8, org[3]), (13, 6, yel[4]), (14, 7, yel[5]),
        (15, 7, yel[2]), (16, 8, yel[4]), (17, 6, yel[5]), (18, 7, yel[3]),
        (20, 7, yel[4]), (21, 8, yel[3]), (23, 7, yel[4]), (25, 7, org[3]),
    ]
    for kx, ky, kc in kernel_highlights:
        px(img, kx, ky, kc)

    # Crisp dark oak separator line under front rim lip where front wall drops down
    for x in range(5, 27):
        nx = (x - cx) / rx_out
        y_lip = int(round(cy_top + ry_out * math.sqrt(max(0.0, 1.0 - nx * nx))))
        if 9 <= y_lip <= 10:
            px(img, x, y_lip - 1, wood[5] if x < 16 else (wood[4] if x < 22 else wood[3]))

    # 4. Three broad tufts of pale shoots rising along the back rim (y=0..5)
    # Character map legend:
    # '.' = transparent/skip, 'o' = straw[0] outline, 'H' = cream[6] pale tip highlight,
    # 'L' = straw[5] pale shoot, 'M' = straw[4] mid shoot, 'G' = moss[5] tender sprout,
    # 'D' = moss[3] inner sprout stem, 'S' = straw[2] stem shadow
    cmap = {
        "o": straw[0],
        "H": cream[6],
        "L": straw[5],
        "M": straw[4],
        "G": moss[5],
        "D": moss[3],
        "S": straw[2],
    }

    # Left broad tuft (x=4..10, y=1..5)
    tuft_left = [
        ".oo.oo.",
        "oHLoLMo",
        "oHLGLMo",
        "oLGDMSo",
        ".GDGSD.",
    ]
    for ry, row in enumerate(tuft_left):
        for rx, ch in enumerate(row):
            if ch != ".":
                px(img, 4 + rx, 1 + ry, cmap[ch])

    # Center broad tuft (x=12..19, y=0..5)
    tuft_mid = [
        "..oo.oo.",
        ".oHLoLMo",
        "oHLHoLMo",
        "oHLGLMGo",
        "oLGDMSDo",
        ".DGSDSD.",
    ]
    for ry, row in enumerate(tuft_mid):
        for rx, ch in enumerate(row):
            if ch != ".":
                px(img, 12 + rx, 0 + ry, cmap[ch])

    # Right broad tuft (x=21..27, y=1..5)
    tuft_right = [
        ".oo.oo.",
        "oLMoMMo",
        "oLMGMSo",
        "oMGDSDo",
        ".SDSDS.",
    ]
    for ry, row in enumerate(tuft_right):
        for rx, ch in enumerate(row):
            if ch != ".":
                px(img, 21 + rx, 1 + ry, cmap[ch])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB #{r:02x}{g:02x}{b:02x} not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    random.seed(1337)
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-pub-singing-bass-drum", (48, 32), draw_singing_bass_drum()),
        ("fa-tavern-pie-slice-cabinet", (32, 48), draw_pie_slice_cabinet()),
        ("fa-brewers-malt-sprout-tray", (32, 16), draw_malt_sprout_tray()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()