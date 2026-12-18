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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {
    ramp: [hex_to_rgba(c) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}
ALLOWED_RGB = {
    (rgba[0], rgba[1], rgba[2])
    for colors in PAL.values()
    for rgba in colors
}


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        put(img, x, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette"
                )


def draw_dwarf_drum_footstove():
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = PAL["aka"]
    brs = PAL["orange"]
    irn = PAL["steel"]
    shd = PAL["asphalt"]
    ink = PAL["ink"]
    red = PAL["red"]

    # 1. Ground contact shadow (opaque dark ramp pixels)
    for y in range(27, 31):
        for x in range(3, 29):
            dx = (x - 15.5) / 13.0
            dy = (y - 28.4) / 2.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, shd[0] if d < 0.65 else shd[1])

    # 2. Squat cylindrical copper drum body & heavy flanged base
    def drum_bot_y(x):
        nx = max(-1.0, min(1.0, (x - 15.5) / 13.0))
        return int(round(26.3 + 2.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    for x in range(3, 29):
        yb = drum_bot_y(x)
        if x in (3, 28):
            col = cop[0]
        elif x == 4:
            col = cop[3]
        elif x in (5, 6):
            col = cop[5]
        elif x in (7, 8, 9):
            col = cop[6]
        elif x in (10, 11, 12, 13, 14):
            col = cop[5]
        elif x in (15, 16, 17, 18, 19):
            col = cop[4]
        elif x in (20, 21, 22, 23):
            col = cop[3]
        elif x in (24, 25):
            col = cop[2]
        else:
            col = cop[1]

        for y in range(9, yb + 1):
            if y == yb:
                put(img, x, y, cop[0])
            elif x in (3, 28):
                put(img, x, y, cop[0])
            elif y == yb - 1:
                # Heavy base molding ring
                if x < 10:
                    put(img, x, y, cop[5])
                elif x < 18:
                    put(img, x, y, cop[4])
                elif x < 24:
                    put(img, x, y, cop[2])
                else:
                    put(img, x, y, cop[1])
            elif y == yb - 2:
                # Base flange upper bevel highlight
                if x < 12:
                    put(img, x, y, cop[6])
                elif x < 20:
                    put(img, x, y, cop[5])
                elif x < 25:
                    put(img, x, y, cop[3])
                else:
                    put(img, x, y, cop[2])
            else:
                # Subtle lower vertical falloff on cylinder
                c = col
                if y >= yb - 4 and c == cop[6]:
                    c = cop[5]
                elif y >= yb - 4 and c == cop[5] and x > 11:
                    c = cop[4]
                put(img, x, y, c)

    # 3. Two broad slipper-shaped foot openings beneath the rolled front lip
    def draw_slipper_opening(x_left, is_left):
        # x spans x_left .. x_left + 9 (10px wide broad opening)
        for u in range(10):
            x = x_left + u
            # Symmetric arch height profile, slightly following drum front curve
            edge_dist = min(u, 9 - u)
            if edge_dist == 0:
                y_top = 19
            elif edge_dist == 1:
                y_top = 18
            else:
                y_top = 17
            if (is_left and u <= 1) or ((not is_left) and u >= 8):
                y_bot = 25
            else:
                y_bot = 26

            # Rolled copper arch frame / trim around opening
            put(img, x, y_top - 1, cop[2] if u > 5 else cop[3])
            put(img, x, y_top, cop[0])
            if edge_dist == 0:
                for yy in range(y_top, y_bot + 1):
                    put(img, x, yy, cop[0])
                continue

            # Recessed heated alcove cavity
            for yy in range(y_top + 1, y_bot - 2):
                if u == 1:
                    # Visible inner left wall thickness (3/4 top-left view)
                    put(img, x, yy, cop[2] if yy > y_top + 2 else cop[1])
                elif yy == y_top + 1:
                    put(img, x, yy, ink[0])
                elif yy == y_top + 2:
                    # Subtle coal-warmed interior glow deep inside
                    put(img, x, yy, red[1] if u in (4, 5, 6) else cop[0])
                else:
                    put(img, x, yy, red[2] if (yy == y_top + 3 and u in (4, 5)) else ink[0])

            # Broad slipper-contoured iron foot-rest sole bed extending slightly onto lower sill
            s_top = y_bot - 2
            put(img, x, s_top, irn[0])
            # Lit iron sole bed surface
            if u in (2, 3, 4):
                bed_c = irn[3]
            elif u in (5, 6, 7):
                bed_c = irn[2]
            else:
                bed_c = irn[1]
            put(img, x, s_top + 1, bed_c)
            # Slipper heel-lip projecting 1px onto the lower sill with grip tread
            put(img, x, y_bot, irn[4] if u in (3, 5, 7) else bed_c)
            put(img, x, y_bot + 1, irn[0])

    draw_slipper_opening(5, True)
    draw_slipper_opening(17, False)

    # Center pillar copper rivets & flank rivets
    put(img, 15, 18, cop[7])
    put(img, 16, 18, cop[2])
    put(img, 15, 23, cop[6])
    put(img, 16, 23, cop[2])
    put(img, 4, 17, cop[6])
    put(img, 4, 22, cop[6])
    put(img, 27, 17, cop[3])
    put(img, 27, 22, cop[3])

    # 4. Rolled front lip overhanging the drum front and foot openings
    for x in range(2, 30):
        nx = (x - 15.5) / 13.8
        if abs(nx) <= 1.0:
            y_rim = int(round(7.6 + 5.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            # Under-lip cast shadow on drum face
            if 4 <= x <= 27 and y_rim + 3 <= 16:
                put(img, x, y_rim + 3, cop[1] if x < 16 else cop[0])
            # Bottom outline of rolled front lip
            put(img, x, y_rim + 2, cop[0])
            # Mid curve of rolled lip
            if x in (2, 29):
                put(img, x, y_rim + 1, cop[0])
                put(img, x, y_rim, cop[0])
            else:
                if x < 8:
                    c_hi, c_mid = cop[6], cop[5]
                elif x < 15:
                    c_hi, c_mid = cop[7], cop[5]
                elif x < 22:
                    c_hi, c_mid = cop[6], cop[4]
                elif x < 26:
                    c_hi, c_mid = cop[5], cop[3]
                else:
                    c_hi, c_mid = cop[4], cop[2]
                put(img, x, y_rim, c_hi)
                put(img, x, y_rim + 1, c_mid)

    # 5. Top 3/4 elliptical copper rim
    for y in range(2, 14):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.6
            dy = (y - 7.6) / 5.6
            d = dx * dx + dy * dy
            if d <= 1.0:
                # Check if on outer 1px boundary
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - 15.5) / 13.6
                    ndy = (y + oy - 7.6) / 5.6
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge and y <= 9:
                    put(img, x, y, cop[0])
                elif not is_edge:
                    if x + y * 2 < 24:
                        put(img, x, y, cop[6])
                    elif x < 20:
                        put(img, x, y, cop[5])
                    else:
                        put(img, x, y, cop[4])

    # Top-left bright specular arc on rolled rim
    for x in range(6, 15):
        nx = (x - 15.5) / 12.6
        if abs(nx) <= 1.0:
            yy = int(round(7.6 - 4.7 * math.sqrt(max(0.0, 1.0 - nx * nx))))
            put(img, x, yy, cop[7])

    # 6. Recessed perforated copper/brass warming plate on top plane
    for y in range(4, 13):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.6
            dy = (y - 7.7) / 4.1
            d = dx * dx + dy * dy
            if d <= 1.0:
                is_inner_rim = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - 15.5) / 10.6
                    ndy = (y + oy - 7.7) / 4.1
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_inner_rim = True
                        break
                if is_inner_rim:
                    # Recessed bezel shadow on top-left, lit catch-edge on bottom-right
                    if dy < 0.15 or dx < -0.55:
                        put(img, x, y, cop[1])
                    else:
                        put(img, x, y, cop[6])
                else:
                    # Brushed warm brass-copper warming plate gradient
                    score = (x - 6) + (y - 4) * 2.2
                    if score < 8:
                        put(img, x, y, brs[4])
                    elif score < 18:
                        put(img, x, y, brs[3])
                    else:
                        put(img, x, y, brs[2])

    # Neat dwarf perforation pattern on warming plate with tiny stamped-edge glints
    perforations = [
        (11, 5), (14, 5), (17, 5), (20, 5),
        (8, 7), (11, 7), (14, 7), (17, 7), (20, 7), (23, 7),
        (9, 9), (12, 9), (15, 9), (18, 9), (21, 9),
        (13, 10), (16, 10), (19, 10),
    ]
    warm_holes = {(14, 7), (17, 7), (15, 9)}
    for hx, hy in perforations:
        put(img, hx, hy, red[1] if (hx, hy) in warm_holes else cop[0])
        # Tiny highlight on lower/right lip of punched hole
        dx = (hx + 1 - 15.5) / 9.8
        dy = (hy - 7.7) / 3.5
        if dx * dx + dy * dy < 1.0:
            put(img, hx + 1, hy, brs[5] if hx < 16 else brs[4])

    return img


def draw_mine_lunch_bellows_bag():
    random.seed(202)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    lth = PAL["wood"]
    dkw = PAL["darkwood"]
    cdr = PAL["cedar"]
    brd = PAL["floorwood"]
    crm = PAL["cream"]
    org = PAL["orange"]
    irn = PAL["steel"]
    brs = PAL["yellow"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the flat iron sole
    hline(img, 5, 26, 15, shd[1])
    hline(img, 8, 23, 15, shd[0])
    put(img, 4, 14, shd[1])
    put(img, 27, 14, shd[1])

    # 2. Flat iron sole (wide riveted base plate protruding stably around bag bottom)
    # Outline of flat iron sole
    hline(img, 5, 26, 14, irn[0])
    put(img, 3, 12, irn[0])
    put(img, 4, 11, irn[0])
    put(img, 5, 11, irn[0])
    put(img, 28, 12, irn[0])
    put(img, 27, 11, irn[0])
    put(img, 26, 11, irn[0])
    put(img, 3, 13, irn[0])
    put(img, 4, 13, irn[0])
    put(img, 27, 13, irn[0])
    put(img, 28, 13, irn[0])

    # Protruding top surface & front vertical thickness of flat iron sole
    for x in range(4, 28):
        if x < 9:
            put(img, x, 12, irn[4])
        elif x < 21:
            put(img, x, 12, irn[3])
        else:
            put(img, x, 12, irn[2])
    for x in range(5, 27):
        put(img, x, 13, irn[2] if x < 17 else irn[1])
    # Corner iron sole rivets
    put(img, 5, 12, irn[5])
    put(img, 26, 12, irn[4])

    # 3. Open leather bag back rim & dark interior cavity
    hline(img, 7, 24, 3, lth[0])
    for x in range(7, 25):
        put(img, x, 4, lth[5] if x < 16 else lth[4])
    for y in range(5, 9):
        for x in range(7, 25):
            put(img, x, y, dkw[0] if y < 7 else lth[1])

    # 4. Crusty round loaf nestled inside the open bag mouth (x=10..21, y=1..8)
    loaf_rows = {
        1: (13, 18),
        2: (11, 20),
        3: (10, 21),
        4: (10, 21),
        5: (10, 21),
        6: (10, 21),
        7: (11, 20),
    }
    for y, (x0, x1) in loaf_rows.items():
        for x in range(x0, x1 + 1):
            if y == 1 or x in (x0, x1) and y <= 4:
                put(img, x, y, brd[0])
            elif (x == x0 or x == x1) and y >= 5:
                put(img, x, y, brd[1])
            else:
                # 3D spherical golden-brown crust shading (top-left lit)
                lit = (x - 10) + (y - 1) * 1.8
                if lit < 5.0:
                    put(img, x, y, brd[5])
                elif lit < 8.5:
                    put(img, x, y, org[4])
                elif lit < 12.5:
                    put(img, x, y, brd[4])
                elif lit < 15.5:
                    put(img, x, y, brd[3])
                else:
                    put(img, x, y, brd[2])

    # Baker's diagonal score slashes revealing pale bread crumb on top of round loaf
    for sx, sy, c in [
        (13, 3, crm[5]), (14, 3, crm[5]), (15, 2, crm[4]), (16, 2, crm[3]),
        (15, 5, crm[4]), (16, 5, crm[5]), (17, 4, crm[4]), (18, 4, crm[3]),
    ]:
        put(img, sx, sy, c)
    put(img, 14, 4, brd[2])
    put(img, 17, 5, brd[2])

    # 5. Spread bellows-fold sides flaring outward on left (x=2..9) and right (x=22..29)
    # Left accordion gusset: 2 distinct spread pleats with zig-zag top edge & diagonal creases
    # Top zig-zag bellows mouth edge (3/4 top view)
    for px, py, c in [
        (3, 4, lth[0]), (4, 4, lth[0]), (6, 4, lth[0]), (7, 4, lth[0]),
        (2, 5, lth[0]), (3, 5, lth[6]), (4, 5, lth[5]), (5, 5, lth[1]),
        (6, 5, lth[6]), (7, 5, lth[5]), (8, 5, dkw[0]),
    ]:
        put(img, px, py, c)

    # Left angled bellows pleats flaring down-inward toward flat iron sole
    left_pleats = {
        6: [(2, lth[0]), (3, lth[6]), (4, lth[5]), (5, lth[1]), (6, lth[5]), (7, lth[4]), (8, lth[1])],
        7: [(2, lth[0]), (3, lth[5]), (4, lth[4]), (5, lth[1]), (6, lth[5]), (7, lth[4]), (8, lth[1]), (9, lth[0])],
        8: [(3, lth[0]), (4, lth[5]), (5, lth[4]), (6, lth[1]), (7, lth[4]), (8, lth[3]), (9, lth[1])],
        9: [(3, lth[0]), (4, lth[5]), (5, lth[3]), (6, lth[1]), (7, lth[4]), (8, lth[3]), (9, lth[1])],
        10: [(4, lth[0]), (5, lth[4]), (6, lth[3]), (7, lth[1]), (8, lth[3]), (9, lth[2])],
        11: [(5, lth[0]), (6, lth[3]), (7, lth[1]), (8, lth[2]), (9, lth[1])],
    }
    for y, cols in left_pleats.items():
        for x, c in cols:
            put(img, x, y, c)

    # Right accordion gusset: mirrored 2 spread pleats, shaded darker on right side
    for px, py, c in [
        (24, 4, lth[0]), (25, 4, lth[0]), (27, 4, lth[0]), (28, 4, lth[0]),
        (23, 5, dkw[0]), (24, 5, lth[5]), (25, 5, lth[4]), (26, 5, lth[1]),
        (27, 5, lth[5]), (28, 5, lth[4]), (29, 5, lth[0]),
    ]:
        put(img, px, py, c)

    right_pleats = {
        6: [(23, lth[1]), (24, lth[4]), (25, lth[3]), (26, lth[1]), (27, lth[4]), (28, lth[3]), (29, lth[0])],
        7: [(22, lth[0]), (23, lth[1]), (24, lth[4]), (25, lth[3]), (26, lth[1]), (27, lth[4]), (28, lth[2]), (29, lth[0])],
        8: [(22, lth[1]), (23, lth[3]), (24, lth[2]), (25, lth[0]), (26, lth[3]), (27, lth[2]), (28, lth[0])],
        9: [(22, lth[1]), (23, lth[3]), (24, lth[2]), (25, lth[0]), (26, lth[3]), (27, lth[1]), (28, lth[0])],
        10: [(22, lth[2]), (23, lth[2]), (24, lth[0]), (25, lth[2]), (26, lth[1]), (27, lth[0])],
        11: [(22, lth[1]), (23, lth[2]), (24, lth[0]), (25, lth[1]), (26, lth[0])],
    }
    for y, cols in right_pleats.items():
        for x, c in cols:
            put(img, x, y, c)

    # 6. Low front leather wall dipped under the loaf
    hline(img, 9, 22, 8, lth[0])
    for x in range(9, 23):
        put(img, x, 9, lth[5] if x < 16 else lth[4])
        put(img, x, 10, lth[3] if x < 16 else lth[2])
        put(img, x, 11, lth[2] if x < 16 else lth[1])

    # Small brass front clasp stud at rim center
    put(img, 15, 8, brs[4])
    put(img, 16, 8, brs[3])
    put(img, 15, 9, brs[3])
    put(img, 16, 9, brs[1])

    # 7. Thick leather handle laid forward across front wall and iron sole lip
    # Brass D-ring mounts on upper front corners
    put(img, 9, 9, brs[4])
    put(img, 9, 10, brs[2])
    put(img, 22, 9, brs[3])
    put(img, 22, 10, brs[1])

    # Dark shadow cast by forward-laid handle onto front wall & sole
    hline(img, 11, 20, 11, lth[0])
    put(img, 10, 12, lth[0])
    put(img, 21, 12, lth[0])

    # Left & right forward handle arms
    put(img, 9, 11, cdr[5])
    put(img, 10, 10, lth[0])
    put(img, 10, 11, lth[5])
    put(img, 9, 12, lth[0])
    put(img, 10, 13, lth[4])
    put(img, 10, 14, lth[0])

    put(img, 21, 10, lth[0])
    put(img, 21, 11, lth[4])
    put(img, 22, 11, lth[3])
    put(img, 22, 12, lth[0])
    put(img, 21, 13, lth[2])
    put(img, 21, 14, lth[0])

    # Thick rolled leather grip resting forward at y=12..14
    for x in range(11, 21):
        put(img, x, 12, cdr[5] if x < 17 else lth[6])
        put(img, x, 13, lth[5] if x < 16 else (lth[4] if x < 19 else lth[3]))
        put(img, x, 14, lth[0])

    return img


def draw_copper_pretzel_rack():
    random.seed(303)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cop = PAL["aka"]
    irn = PAL["kuro"]
    gld = PAL["yellow"]
    org = PAL["orange"]
    crm = PAL["cream"]
    shd = PAL["asphalt"]

    # 1. Opaque contact shadow beneath broad black iron foot
    for y in range(43, 47):
        for x in range(3, 29):
            dx = (x - 15.5) / 13.0
            dy = (y - 44.3) / 2.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                put(img, x, y, shd[0] if d < 0.7 else shd[1])

    # 2. Broad black iron foot in 3/4 top-down perspective (x=3..28, y=35..45)
    # Lower slab thickness (front vertical edge of heavy cast-iron base)
    for y in range(37, 46):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.6
            dy = (y - 41.0) / 4.3
            if dx * dx + dy * dy <= 1.0:
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - 15.5) / 12.6
                    ndy = (y + oy - 41.0) / 4.3
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    put(img, x, y, irn[0])
                else:
                    put(img, x, y, irn[2] if x < 15 else irn[1])

    # Upper 3/4 elliptical top plane of broad black iron foot
    for y in range(35, 44):
        for x in range(3, 29):
            dx = (x - 15.5) / 12.6
            dy = (y - 39.2) / 4.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                is_edge = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    ndx = (x + ox - 15.5) / 12.6
                    ndy = (y + oy - 39.2) / 4.2
                    if ndx * ndx + ndy * ndy > 1.0:
                        is_edge = True
                        break
                if is_edge:
                    if y <= 38:
                        put(img, x, y, irn[0])
                    else:
                        # Front bevel highlight separating top plane from front slab rim
                        if x < 13:
                            put(img, x, y, irn[5] if x in (7, 8, 9) else irn[4])
                        elif x < 21:
                            put(img, x, y, irn[3])
                        else:
                            put(img, x, y, irn[2])
                else:
                    # Stepped cast-iron inner ring and top-left directional sheen
                    if 0.22 <= d <= 0.36:
                        put(img, x, y, irn[3] if x < 16 else irn[1])
                    elif x + (y - 35) * 1.6 < 17:
                        put(img, x, y, irn[3])
                    elif x < 21:
                        put(img, x, y, irn[2])
                    else:
                        put(img, x, y, irn[1])

    # Four subtle radial stiffening ribs on black iron foot
    for rx, ry, rc in [
        (8, 39, irn[4]), (9, 39, irn[3]), (10, 39, irn[3]),
        (21, 39, irn[3]), (22, 39, irn[2]), (23, 39, irn[1]),
        (15, 41, irn[4]), (16, 41, irn[2]),
    ]:
        put(img, rx, ry, rc)

    # Bolted copper base flange socket centered on the iron foot
    for y in range(36, 41):
        for x in range(12, 20):
            dx = (x - 15.5) / 3.8
            dy = (y - 38.2) / 1.9
            if dx * dx + dy * dy <= 1.0:
                if y == 40 or x in (12, 19):
                    put(img, x, y, cop[0])
                elif x < 15:
                    put(img, x, y, cop[6])
                elif x < 17:
                    put(img, x, y, cop[4])
                else:
                    put(img, x, y, cop[2])

    # 3. Copper floor stand vertical column, finial, crossarms, and lower support cradles
    # Main vertical copper shaft (x=14..17, y=4..38)
    for y in range(4, 39):
        put(img, 14, y, cop[0])
        put(img, 15, y, cop[6])
        put(img, 16, y, cop[4])
        put(img, 17, y, cop[0])

    # Turned decorative copper collar rings (mid & lower)
    for cy in (20, 36):
        hline(img, 13, 18, cy, cop[0])
        put(img, 13, cy + 1, cop[0])
        put(img, 14, cy + 1, cop[7])
        put(img, 15, cy + 1, cop[6])
        put(img, 16, cy + 1, cop[4])
        put(img, 17, cy + 1, cop[2])
        put(img, 18, cy + 1, cop[0])

    # Turned copper top finial (y=1..5, x=13..18)
    hline(img, 14, 17, 1, cop[0])
    for x, c in [(13, cop[0]), (14, cop[7]), (15, cop[6]), (16, cop[4]), (17, cop[2]), (18, cop[0])]:
        put(img, x, 2, c)
        put(img, x, 3, cop[0] if x in (13, 18) else (cop[6] if x == 14 else (cop[5] if x == 15 else cop[3])))
    hline(img, 13, 18, 4, cop[0])
    put(img, 14, 4, cop[5])
    put(img, 15, 4, cop[4])
    put(img, 16, 4, cop[2])

    # Helper to draw a horizontal copper crossarm + turned end-knobs + lower cradle bar
    def draw_crossarm(y_bar, y_cradle):
        # Main horizontal crossarm (x=3..28)
        for x in range(3, 29):
            put(img, x, y_bar, cop[0])
            if x < 12:
                put(img, x, y_bar + 1, cop[6])
            elif x < 21:
                put(img, x, y_bar + 1, cop[5])
            else:
                put(img, x, y_bar + 1, cop[4])
            put(img, x, y_bar + 2, cop[2] if x < 16 else cop[1])
            put(img, x, y_bar + 3, cop[0])

        # Turned copper end-knobs on left (x=1..3) and right (x=28..30)
        for ex, hi, mid in [(1, cop[7], cop[5]), (28, cop[6], cop[3])]:
            put(img, ex + 1, y_bar - 1, cop[0])
            put(img, ex + 2, y_bar - 1, cop[0])
            put(img, ex, y_bar, cop[0])
            put(img, ex + 1, y_bar, hi)
            put(img, ex + 2, y_bar, mid)
            put(img, ex, y_bar + 1, cop[0])
            put(img, ex + 1, y_bar + 1, mid)
            put(img, ex + 2, y_bar + 1, cop[2])
            put(img, ex, y_bar + 2, cop[0])
            put(img, ex + 1, y_bar + 2, cop[1])
            put(img, ex + 2, y_bar + 2, cop[0])
            put(img, ex + 1, y_bar + 3, cop[0])
            put(img, ex + 2, y_bar + 3, cop[0])
        put(img, 30, y_bar, cop[0])
        put(img, 30, y_bar + 1, cop[0])
        put(img, 30, y_bar + 2, cop[0])

        # Lower copper support bracket bar holding the leaning pretzel base
        hline(img, 9, 22, y_cradle, cop[0])
        for x in range(9, 23):
            put(img, x, y_cradle + 1, cop[5] if x < 16 else cop[3])
        hline(img, 9, 22, y_cradle + 2, cop[0])

    draw_crossarm(9, 17)
    draw_crossarm(24, 32)

    # 4. Two large golden pretzels (22x14 each) leaning against the copper crossarms
    # Bitmap uses '.', 'o', '5', '4', '3', '2', '1', 's' for clear 3-open-loop geometry
    pretzel_template_top = [
        "..ooooooo....ooooooo..",
        ".o4544s43oooo444s332o.",
        "o443oooooo43oooooo332o",
        "o53o.....o42o.....o32o",
        "o43o.....o34o.....o31o",
        "o42o.....o42o.....o21o",
        "o3s2o...oo34oo...o321o",
        ".o332ooo43oo32ooo321o.",
        ".oo24s332o..o43s221oo.",
        "...o332oo....oo321o...",
        "...o342o......o321o...",
        "....o343oooooo432o....",
        ".....o2344s43321o.....",
        "......oooooooooo......",
    ]

    pretzel_template_bot = [
        "..ooooooo....ooooooo..",
        ".o45s4443oooo44s3332o.",
        "o443oooooo42oooooo332o",
        "o53o.....o34o.....o32o",
        "o43o.....o42o.....o21o",
        "o32o.....o34o.....o21o",
        "o332o...oo42oo...o3s1o",
        ".o3s2ooo43oo32ooo321o.",
        ".oo244332o..o433s21oo.",
        "...o332oo....oo321o...",
        "...o342o......o321o...",
        "....o343oooooo332o....",
        ".....o234s443221o.....",
        "......oooooooooo......",
    ]

    char_map = {
        "o": gld[0],
        "5": gld[5],
        "4": gld[4],
        "3": gld[3],
        "2": org[3],
        "1": org[2],
        "s": crm[6],
    }

    def stamp_leaning_pretzel(x0, y0, rows, y_bar, y_hook):
        # Cast subtle shadow onto the copper crossarm right where dough leans against it
        for dx in (4, 8, 13, 17):
            put(img, x0 + dx, y_bar + 1, cop[2])
            put(img, x0 + dx, y_bar + 2, cop[1])

        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch != ".":
                    put(img, x0 + dx, y0 + dy, char_map[ch])

        # Forward copper cradle hook tips curling 1px up in front of bottom pretzel arch
        for hx in (x0 + 4, x0 + 17):
            put(img, hx, y_hook - 1, cop[0])
            put(img, hx, y_hook, cop[7] if hx < 16 else cop[5])
            put(img, hx, y_hook + 1, cop[4] if hx < 16 else cop[3])
            put(img, hx, y_hook + 2, cop[0])

    stamp_leaning_pretzel(5, 6, pretzel_template_top, 9, 17)
    stamp_leaning_pretzel(5, 21, pretzel_template_bot, 24, 32)

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-drum-footstove", (32, 32), draw_dwarf_drum_footstove()),
        ("fa-mine-lunch-bellows-bag", (32, 16), draw_mine_lunch_bellows_bag()),
        ("fa-copper-pretzel-rack", (32, 48), draw_copper_pretzel_rack()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()