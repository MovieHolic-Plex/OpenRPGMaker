import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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


def hex_to_rgba(hex_str, alpha=255):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), alpha)


def build_valid_rgb():
    valid = set()
    for shades in PALETTE.values():
        for h in shades:
            rgba = hex_to_rgba(h)
            valid.add((rgba[0], rgba[1], rgba[2]))
    return valid


def px(img, x, y, color_hex):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        if color_hex is None:
            img.putpixel((x, y), (0, 0, 0, 0))
        else:
            img.putpixel((x, y), hex_to_rgba(color_hex, 255))


def hline(img, x0, x1, y, color_hex):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        px(img, x, y, color_hex)


def vline(img, x, y0, y1, color_hex):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        px(img, x, y, color_hex)


def rect_fill(img, x0, y0, x1, y1, color_hex):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(color_hex, 255))


def validate_sprite(img, expected_w, expected_h, valid_rgb, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: image mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{name}: size must be {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in valid_rgb:
                    raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError(f"{name}: sprite is completely empty")


def draw_scallop_suitcase():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PALETTE["blue"]
    cream = PALETTE["cream"]
    straw = PALETTE["straw"]
    steel = PALETTE["steel"]
    ink = PALETTE["ink"]
    pave = PALETTE["pavement"]

    # Ground contact shadow (opaque dark shades)
    hline(img, 6, 25, 29, pave[0])
    hline(img, 8, 23, 29, ink[0])
    hline(img, 8, 23, 30, pave[0])

    # Scalloped top plane y-bounds for x in 3..28 (5 lobes matching the 5 ribs)
    left_yb = [10, 9, 8, 8, 8, 9, 7, 7, 7, 8, 7, 6, 6]
    yb_list = left_yb + left_yb[::-1]
    left_yf = [17, 16, 15, 15, 15, 16, 14, 14, 14, 15, 14, 13, 13]
    yf_list = left_yf + left_yf[::-1]

    yb = {3 + i: yb_list[i] for i in range(26)}
    yf = {3 + i: yf_list[i] for i in range(26)}

    def row_x_bounds(y):
        if y <= 18:
            return 3, 28
        if y <= 21:
            return 4, 27
        if y <= 24:
            return 5, 26
        return 6, 25

    # 1. Fill rigid blue suitcase front face (y from brow+1 down to flat bottom hinge y=28)
    for y in range(11, 29):
        xmin, xmax = row_x_bounds(y)
        for x in range(xmin, xmax + 1):
            if y < yb[x]:
                continue
            if x == xmin or x == xmax or y == 28:
                px(img, x, y, blue[0])
            elif y > yf[x]:
                if x <= 10:
                    c = blue[4] if y <= 19 else blue[3]
                elif x <= 18:
                    c = blue[3] if y <= 22 else blue[2]
                elif x <= 23:
                    c = blue[2]
                else:
                    c = blue[1]
                # Brow under-shadow
                if y == yf[x] + 1:
                    c = blue[2] if x <= 17 else blue[1]
                px(img, x, y, c)

    # 2. Fill scalloped 3/4 top plane (yb[x] .. yf[x])
    for x in range(3, 29):
        top_y = yb[x]
        brow_y = yf[x]
        for y in range(top_y, brow_y + 1):
            xmin, xmax = row_x_bounds(y)
            if x == xmin or x == xmax or y == top_y:
                px(img, x, y, blue[0])
                continue
            # Hinged lid split seam lengthwise across the middle of the top plane
            seam_y = top_y + 3
            if y == seam_y:
                px(img, x, y, blue[1])
            elif y == seam_y + 1:
                px(img, x, y, blue[5] if x <= 18 else blue[4])
            elif y == brow_y:
                # Front scalloped brow highlight
                if x <= 17:
                    px(img, x, y, blue[5])
                elif x <= 23:
                    px(img, x, y, blue[4])
                else:
                    px(img, x, y, blue[3])
            else:
                # Top surface shading + scallop valley flutes
                if x in (8, 12, 19, 23):
                    px(img, x, y, blue[3] if x < 16 else blue[2])
                elif x <= 11:
                    px(img, x, y, blue[5] if y == top_y + 1 else blue[4])
                elif x <= 19:
                    px(img, x, y, blue[4])
                elif x <= 24:
                    px(img, x, y, blue[3])
                else:
                    px(img, x, y, blue[2])

    # Ensure continuous 4-connected top back outline at 2px lobe steps
    px(img, 8, 8, blue[0])
    px(img, 23, 8, blue[0])

    # 3. Flat bottom hinge bar and three steel hinge knuckles along bottom edge
    hline(img, 7, 24, 26, blue[1])
    for x in range(7, 25):
        c = blue[3] if x <= 14 else (blue[2] if x <= 20 else blue[1])
        px(img, x, 27, c)
    hline(img, 6, 25, 28, blue[0])

    for hx in (8, 15, 22):
        px(img, hx, 26, steel[5])
        px(img, hx + 1, 26, steel[3])
        px(img, hx, 27, steel[3])
        px(img, hx + 1, 27, steel[1])
        px(img, hx, 28, steel[0])
        px(img, hx + 1, 28, steel[0])

    # 4. Five cream ribs spreading across the front from hinge bar up to the 5 scallop lobes
    # Rib definitions: list of dicts mapping y -> (x_left, x_right)
    rib0 = {
        15: (5, 6), 16: (5, 6), 17: (5, 6),
        18: (6, 7), 19: (6, 7), 20: (6, 7),
        21: (7, 8), 22: (7, 8), 23: (7, 8),
        24: (7, 8), 25: (8, 8),
    }
    rib1 = {
        14: (10, 11), 15: (10, 11), 16: (10, 11), 17: (10, 11), 18: (10, 11),
        19: (11, 12), 20: (11, 12), 21: (11, 12), 22: (11, 12), 23: (11, 12),
        24: (11, 12), 25: (11, 12),
    }
    rib2 = {y: (15, 16) for y in range(13, 26)}
    rib3 = {y: (31 - xr, 31 - xl) for y, (xl, xr) in rib1.items()}
    rib4 = {y: (31 - xr, 31 - xl) for y, (xl, xr) in rib0.items()}

    ribs = [rib0, rib1, rib2, rib3, rib4]
    for idx, rib in enumerate(ribs):
        ys = sorted(rib.keys())
        y_top, y_bot = ys[0], ys[-1]
        for y in ys:
            xl, xr = rib[y]
            if y == y_top:
                for x in range(xl, xr + 1):
                    px(img, x, y, cream[5] if idx <= 2 else cream[4])
                px(img, xl, y - 1, cream[0])
                if xr > xl:
                    px(img, xr, y - 1, cream[0])
            elif y == y_bot:
                for x in range(xl, xr + 1):
                    px(img, x, y, cream[0])
            else:
                if xl == xr:
                    px(img, xl, y, cream[4] if idx <= 2 else cream[3])
                else:
                    if idx == 0:
                        c_l, c_r = cream[6], cream[4]
                    elif idx == 1:
                        c_l, c_r = cream[6], cream[4]
                    elif idx == 2:
                        c_l, c_r = cream[5], cream[3]
                    elif idx == 3:
                        c_l, c_r = cream[4], cream[2]
                    else:
                        c_l, c_r = cream[3], cream[1]
                    if y >= 23:
                        c_l = cream[max(1, cream.index(c_l) - 1)]
                        c_r = cream[max(1, cream.index(c_r) - 1)]
                    px(img, xl, y, c_l)
                    px(img, xr, y, c_r)
                # Outline rib shadow edge in cream[0]
                if xr + 1 < row_x_bounds(y)[1]:
                    px(img, xr + 1, y, cream[0])
                if idx == 0 and xl - 1 > row_x_bounds(y)[0]:
                    px(img, xl - 1, y, cream[0])

    # 5. Steel top latches and grommets on the scalloped top plane
    for lx in (7, 23):
        px(img, lx, 10, steel[0])
        px(img, lx + 1, 10, steel[5])
        px(img, lx, 11, steel[4])
        px(img, lx + 1, 11, steel[2])
        px(img, lx, 12, steel[0])
        px(img, lx + 1, 12, steel[0])

    # Rope grommets on top surface at x=10..12 and x=19..21, y=8..9
    for gx in (10, 19):
        px(img, gx, 8, steel[0])
        px(img, gx + 1, 8, steel[5])
        px(img, gx + 2, 8, steel[0])
        px(img, gx, 9, steel[0])
        px(img, gx + 1, 9, steel[2])
        px(img, gx + 2, 9, steel[0])

    # 6. Braided rope handle arching above the scalloped top (leaving clear gap at y=5)
    hline(img, 13, 18, 1, straw[0])
    top_braid_hi = [straw[5], straw[4], straw[5], straw[3], straw[5], straw[4]]
    top_braid_lo = [straw[3], straw[2], straw[4], straw[1], straw[3], straw[2]]
    for i, x in enumerate(range(13, 19)):
        px(img, x, 2, top_braid_hi[i])
        px(img, x, 3, top_braid_lo[i])
    hline(img, 13, 18, 4, straw[0])

    # Left rope leg (x=10..12, y=2..8)
    px(img, 12, 2, straw[0])
    px(img, 11, 3, straw[0])
    px(img, 12, 3, straw[5])
    px(img, 10, 4, straw[0])
    px(img, 11, 4, straw[5])
    px(img, 12, 4, straw[3])
    for y, s_l, s_r in [(5, straw[4], straw[2]), (6, straw[5], straw[3]), (7, straw[4], straw[2])]:
        px(img, 10, y, straw[0])
        px(img, 11, y, s_l)
        px(img, 12, y, straw[0] if y == 7 else s_r)
        if y < 7:
            px(img, 13, y, straw[0])
    px(img, 11, 8, straw[3])

    # Right rope leg (x=19..21, y=2..8)
    px(img, 19, 2, straw[0])
    px(img, 19, 3, straw[4])
    px(img, 20, 3, straw[0])
    px(img, 19, 4, straw[2])
    px(img, 20, 4, straw[3])
    px(img, 21, 4, straw[0])
    for y, s_l, s_r in [(5, straw[3], straw[1]), (6, straw[2], straw[1]), (7, straw[2], straw[1])]:
        if y < 7:
            px(img, 18, y, straw[0])
        px(img, 19, y, straw[0] if y == 7 else s_l)
        px(img, 20, y, s_r)
        px(img, 21, y, straw[0])
    px(img, 20, 8, straw[2])

    # Guarantee clear air hole under rope handle arch
    for x in range(13, 19):
        px(img, x, 5, None)
    px(img, 13, 6, None)
    px(img, 18, 6, None)

    return img


def draw_cargo_sling():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PALETTE["blue"]
    white = PALETTE["white"]
    ochre = PALETTE["yellow"]
    steel = PALETTE["steel"]
    ink = PALETTE["ink"]
    pave = PALETTE["pavement"]

    # 1. Ground contact shadow
    hline(img, 8, 23, 28, pave[0])
    hline(img, 6, 25, 29, pave[0])
    hline(img, 9, 22, 29, ink[0])
    hline(img, 9, 22, 30, pave[0])

    # 2. Rear halves of the two broad ochre lifting straps (behind bowl's back rim)
    for step in range(14):
        t = step / 13.0
        # Left back strap segment
        lx = 13.5 - 4.5 * t
        ly = 6.5 + 4.0 * t
        for dx in (-1, 0, 1, 2):
            xi, yi = int(round(lx)) + dx, int(round(ly))
            c = ochre[0] if dx in (-1, 2) else (ochre[2] if dx == 0 else ochre[1])
            px(img, xi, yi, c)
        # Right back strap segment
        rx = 17.5 + 4.5 * t
        ry = 6.5 + 4.0 * t
        for dx in (-2, -1, 0, 1):
            xi, yi = int(round(rx)) + dx, int(round(ry))
            c = ochre[0] if dx in (-2, 1) else ochre[1]
            px(img, xi, yi, c)

    # 3. Round blue mixing bowl with plump white belly (x=4..27, y=9..28)
    cx, cy_rim = 15.5, 13.0
    rx_out, ry_out = 11.6, 4.2
    rx_in, ry_in = 9.4, 2.6

    bowl_bounds = {
        13: (4, 27), 14: (4, 27), 15: (4, 27), 16: (4, 27),
        17: (4, 27), 18: (4, 27),
        19: (5, 26), 20: (5, 26),
        21: (6, 25), 22: (6, 25),
        23: (7, 24), 24: (7, 24),
        25: (8, 23),
        26: (9, 22),
        27: (10, 21),
        28: (11, 20),
    }

    # Exterior body of bowl (blue glazed upper collar + white ceramic belly)
    for y in range(13, 29):
        xmin, xmax = bowl_bounds[y]
        for x in range(xmin, xmax + 1):
            nx = (x - cx) / 11.6
            curve = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_split = 16.8 + 2.3 * curve
            is_blue = y <= y_split

            is_border = (x == xmin or x == xmax or y == 28)
            if not is_border and y < 28:
                nmin, nmax = bowl_bounds[y + 1]
                if x < nmin or x > nmax:
                    is_border = True

            if is_blue:
                if is_border:
                    px(img, x, y, blue[0])
                elif abs(y - y_split) < 0.65:
                    # Crisp blue trim stripe above the white belly
                    px(img, x, y, blue[2] if x > 18 else blue[3])
                else:
                    if x <= 10:
                        c = blue[5] if (7 <= x <= 9 and 15 <= y <= 16) else blue[4]
                    elif x <= 18:
                        c = blue[3]
                    elif x <= 23:
                        c = blue[2]
                    else:
                        c = blue[1]
                    px(img, x, y, c)
            else:
                if is_border:
                    px(img, x, y, white[0])
                else:
                    # Spherical top-left shading on the white ceramic belly
                    if x <= 12 and y <= 23:
                        c = white[6] if (8 <= x <= 11 and 20 <= y <= 22) else white[5]
                    elif x <= 17 and y <= 25:
                        c = white[5] if x <= 14 else white[4]
                    elif x <= 20 and y <= 26:
                        c = white[3]
                    elif x <= 23:
                        c = white[2]
                    else:
                        c = white[1]
                    if y == 27:
                        c = white[2] if x <= 16 else white[1]
                    px(img, x, y, c)

    # Top plane of bowl: wide 3/4 elliptical rolled rim and concave blue interior (y=9..17)
    for y in range(9, 18):
        for x in range(4, 28):
            d_out = ((x - cx) / rx_out) ** 2 + ((y - cy_rim) / ry_out) ** 2
            if d_out <= 1.05:
                d_in = ((x - cx) / rx_in) ** 2 + ((y - cy_rim) / ry_in) ** 2
                # Outer rim outline along back half and front lip separation
                if d_out >= 0.84:
                    if y <= 13:
                        px(img, x, y, blue[0])
                    else:
                        # Front lip of rolled rim
                        if d_out >= 0.94:
                            px(img, x, y, blue[2] if x <= 19 else blue[1])
                        else:
                            px(img, x, y, blue[5] if x <= 18 else blue[4])
                elif d_in > 1.0:
                    # Thick rolled ceramic rim top surface
                    if x <= 17:
                        px(img, x, y, blue[5] if y >= 12 else blue[4])
                    elif x <= 23:
                        px(img, x, y, blue[4])
                    else:
                        px(img, x, y, blue[3])
                else:
                    # Hollow concave blue mixing bowl interior (cast shadow on left, lit on right)
                    d_lip = ((x - cx) / rx_in) ** 2 + ((y - (cy_rim + 0.5)) / ry_in) ** 2
                    if y <= 11 and d_in >= 0.72:
                        px(img, x, y, blue[1])
                    elif x <= 11:
                        px(img, x, y, blue[1])
                    elif x <= 16:
                        px(img, x, y, blue[2])
                    elif x <= 21:
                        px(img, x, y, blue[3])
                    else:
                        c = blue[5] if (22 <= x <= 23 and 12 <= y <= 13 and d_lip < 0.8) else blue[4]
                        px(img, x, y, c)

    # Clean outer vertical outlines at bowl widest tangent (x=4, 27)
    vline(img, 4, 12, 18, blue[0])
    vline(img, 27, 12, 18, blue[0])

    # 4. Two broad ochre lifting straps (above bowl, clasping left and right shoulders)
    # Left broad lifting strap: from ring bottom (13.5, 6.5) to left bowl shoulder (5.5, 14.0)
    for y in range(6, 15):
        t = (y - 6.0) / 8.0
        xc = 13.5 - 8.0 * t
        x0 = int(round(xc - 1.6))
        x1 = x0 + 3
        px(img, x0, y, ochre[0])
        px(img, x0 + 1, y, ochre[5] if y <= 11 else ochre[4])
        px(img, x0 + 2, y, ochre[3])
        px(img, x1, y, ochre[0])

    # Right broad lifting strap: from ring bottom (17.5, 6.5) to right bowl shoulder (25.5, 14.0)
    for y in range(6, 15):
        t = (y - 6.0) / 8.0
        xc = 17.5 + 8.0 * t
        x0 = int(round(xc - 1.4))
        x1 = x0 + 3
        px(img, x0, y, ochre[0])
        px(img, x0 + 1, y, ochre[4] if y <= 10 else ochre[3])
        px(img, x0 + 2, y, ochre[2])
        px(img, x1, y, ochre[0])

    # 5. Crossed ochre bands cradling the white belly down to the ground
    # Outer side cradle straps hugging left & right cheeks down to ground
    for y in range(15, 29):
        xmin, xmax = bowl_bounds[y]
        # Left side strap
        px(img, xmin, y, ochre[0])
        px(img, xmin + 1, y, ochre[4] if y <= 23 else ochre[3])
        if y <= 22:
            px(img, xmin + 2, y, ochre[0])
        # Right side strap
        px(img, xmax, y, ochre[0])
        px(img, xmax - 1, y, ochre[2] if y <= 23 else ochre[1])
        if y <= 22:
            px(img, xmax - 2, y, ochre[0])

    # Band B (under-band: top-right shoulder (25, 15) -> across white belly -> left ground base (11, 28))
    for step in range(28):
        t = step / 27.0
        bx = 24.8 - 13.8 * t
        by = 15.0 + 13.0 * t + 1.1 * math.sin(math.pi * t)
        x0 = int(round(bx - 1.0))
        yi = int(round(by))
        if 15 <= yi <= 28:
            xmin, xmax = bowl_bounds.get(yi, (11, 20))
            for dx, shade in [(-1, ochre[0]), (0, ochre[3]), (1, ochre[2]), (2, ochre[0])]:
                xi = x0 + dx
                if xmin <= xi <= xmax:
                    px(img, xi, yi, shade)

    # Band A (over-band: top-left shoulder (6, 15) -> across white belly -> right ground base (20, 28))
    for step in range(28):
        t = step / 27.0
        ax = 6.2 + 13.8 * t
        ay = 15.0 + 13.0 * t + 1.1 * math.sin(math.pi * t)
        x0 = int(round(ax - 1.0))
        yi = int(round(ay))
        if 15 <= yi <= 28:
            xmin, xmax = bowl_bounds.get(yi, (11, 20))
            hi = ochre[5] if t < 0.55 else ochre[4]
            lo = ochre[3] if t < 0.65 else ochre[2]
            for dx, shade in [(-1, ochre[0]), (0, hi), (1, lo), (2, ochre[0])]:
                xi = x0 + dx
                if xmin <= xi <= xmax:
                    px(img, xi, yi, shade)

    # Ground-contact bottom cradle tie at y=28
    hline(img, 10, 21, 28, ochre[0])
    for x in (11, 12, 19, 20):
        px(img, x, 27, ochre[3] if x < 16 else ochre[2])

    # 6. Thick forged iron ring at top center (x=11..20, y=1..8) with strap wrap
    ring_rows = {
        1: [(13, 18, steel[0])],
        2: [(12, 12, steel[0]), (13, 15, steel[6]), (16, 17, steel[5]), (18, 18, steel[3]), (19, 19, steel[0])],
        3: [(11, 11, steel[0]), (12, 12, steel[6]), (13, 13, steel[4]), (14, 17, steel[0]), (18, 18, steel[3]), (19, 19, steel[2]), (20, 20, steel[0])],
        4: [(11, 11, steel[0]), (12, 12, steel[5]), (13, 13, steel[0]), (18, 18, steel[0]), (19, 19, steel[2]), (20, 20, steel[0])],
        5: [(11, 11, steel[0]), (12, 12, steel[4]), (13, 13, steel[0]), (18, 18, steel[0]), (19, 19, steel[1]), (20, 20, steel[0])],
        6: [(11, 11, steel[0]), (12, 12, steel[3]), (13, 13, steel[2]), (14, 17, steel[0]), (18, 18, steel[2]), (19, 19, steel[1]), (20, 20, steel[0])],
        7: [(12, 12, steel[0]), (13, 13, steel[2]), (18, 18, steel[1]), (19, 19, steel[0])],
    }
    for ry, segs in ring_rows.items():
        for x0, x1, col in segs:
            hline(img, x0, x1, ry, col)

    # Clear transparent center hole of the iron ring (x=14..17, y=4..5)
    for ry in (4, 5):
        for rx in range(14, 18):
            px(img, rx, ry, None)

    # Ochre strap knot/loop wrapping cleanly around bottom bar of iron ring (x=13..18, y=6..8)
    px(img, 14, 6, ochre[5])
    px(img, 15, 6, ochre[4])
    px(img, 16, 6, ochre[4])
    px(img, 17, 6, ochre[3])
    px(img, 13, 7, ochre[0])
    px(img, 14, 7, ochre[5])
    px(img, 15, 7, ochre[3])
    px(img, 16, 7, ochre[4])
    px(img, 17, 7, ochre[2])
    px(img, 18, 7, ochre[0])
    hline(img, 14, 17, 8, ochre[0])

    return img


def draw_ferry_mail_sled():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    blue = PALETTE["blue"]
    cream = PALETTE["cream"]
    kuro = PALETTE["kuro"]
    dwood = PALETTE["darkwood"]
    steel = PALETTE["steel"]
    ink = PALETTE["ink"]
    pave = PALETTE["pavement"]

    # 1. Ground contact shadows under the two tarred runners and recessed under hamper
    hline(img, 5, 15, 29, pave[0])
    hline(img, 7, 13, 29, ink[0])
    hline(img, 7, 14, 30, pave[0])

    hline(img, 32, 42, 29, pave[0])
    hline(img, 34, 40, 29, ink[0])
    hline(img, 33, 40, 30, pave[0])

    hline(img, 15, 32, 28, pave[0])
    hline(img, 18, 29, 29, pave[0])

    # 2. Rear runner tails & bolster risers under left and right ends of hamper
    # Left rear runner tail & riser block
    rect_fill(img, 6, 21, 8, 26, kuro[1])
    vline(img, 6, 21, 26, kuro[0])
    px(img, 7, 21, kuro[0])
    px(img, 8, 21, kuro[0])
    px(img, 7, 22, kuro[3])
    rect_fill(img, 10, 25, 14, 27, kuro[1])
    vline(img, 14, 25, 27, kuro[0])

    # Right rear runner tail & riser block
    rect_fill(img, 39, 21, 41, 26, kuro[1])
    vline(img, 41, 21, 26, kuro[0])
    px(img, 39, 21, kuro[0])
    px(img, 40, 21, kuro[0])
    px(img, 40, 22, kuro[2])
    rect_fill(img, 33, 25, 37, 27, kuro[1])
    vline(img, 33, 25, 27, kuro[0])

    # 3. Squat blue mail hamper (x=9..38, y=5..25)
    # Top plane: y=5..12 (8px tall out of 21px hamper height = 38%)
    top_x_bounds = {
        5: (11, 36),
        6: (10, 37),
        7: (9, 38),
        8: (9, 38),
        9: (9, 38),
        10: (9, 38),
        11: (9, 38),
        12: (9, 38),
    }
    for y, (xmin, xmax) in top_x_bounds.items():
        for x in range(xmin, xmax + 1):
            if y == 5 or x == xmin or x == xmax:
                px(img, x, y, blue[0])
            elif y == 12:
                px(img, x, y, blue[5] if x <= 23 else blue[4])
            else:
                if x <= 14:
                    c = blue[5] if (y <= 8 and x <= 12) else blue[4]
                elif x <= 33:
                    c = blue[4]
                else:
                    c = blue[3] if y <= 9 else blue[2]
                px(img, x, y, c)

    # Front face of squat blue mail hamper (y=13..25, x=9..38) with woven hamper texture
    for y in range(13, 26):
        for x in range(9, 39):
            if x == 9 or x == 38 or y == 25:
                px(img, x, y, blue[0])
            elif x in (10, 11):
                # Left rigid corner post
                px(img, x, y, blue[4] if x == 10 and y <= 21 else blue[3])
            elif x in (36, 37):
                # Right rigid corner post
                px(img, x, y, blue[2] if x == 36 and y <= 20 else blue[1])
            elif x in (12, 35):
                # Vertical post seam
                px(img, x, y, blue[1])
            elif y == 24:
                # Bottom hamper rail
                px(img, x, y, blue[2] if x <= 23 else blue[1])
            else:
                # Basketweave hamper ribs
                weave = ((x + y) % 2 == 0)
                rib_row = (y % 3 == 1)
                if x <= 20:
                    c = blue[4] if (weave and not rib_row) else (blue[2] if rib_row else blue[3])
                elif x <= 28:
                    c = blue[3] if (weave and not rib_row) else blue[2]
                else:
                    c = blue[2] if (weave and not rib_row) else blue[1]
                px(img, x, y, c)

    # 4. Cream envelope flap folded over the top (y=5..12) and V-pointed down front (y=13..21)
    # Top-plane section of cream flap (x=12..35, y=5..12)
    for y in range(5, 13):
        xl, xr = (13, 34) if y == 5 else (12, 35)
        for x in range(xl, xr + 1):
            if y == 5 or x == xl or x == xr:
                px(img, x, y, cream[0])
            elif y == 12:
                # Bright fold crease over front edge of hamper
                px(img, x, y, cream[6] if x <= 27 else cream[5])
            else:
                if x <= 20 and y <= 9:
                    c = cream[6] if (14 <= x <= 19 and 7 <= y <= 8) else cream[5]
                elif x <= 28:
                    c = cream[5]
                elif x <= 32:
                    c = cream[4]
                else:
                    c = cream[3]
                # Subtle top-plane mail stitching 1px inside outline
                if (x in (14, 33) and y in (7, 9, 11)) or (y == 7 and 16 <= x <= 31 and x % 2 == 0):
                    c = cream[3] if x <= 26 else cream[2]
                px(img, x, y, c)

    # Front folded triangular envelope V-flap (y=13..21)
    v_bounds = {
        13: (12, 35),
        14: (13, 34),
        15: (14, 33),
        16: (16, 31),
        17: (17, 30),
        18: (19, 28),
        19: (20, 27),
        20: (22, 25),
        21: (23, 24),
    }

    # Cast shadow on the blue hamper 1px beneath the diagonal V-flap edges
    for y, (xl, xr) in v_bounds.items():
        if y + 1 <= 24:
            for x in range(xl, xr + 1):
                if 10 <= x <= 37:
                    px(img, x, y + 1, blue[1] if x <= 23 else blue[0])

    # Steel mail clasp / latch directly under the envelope tip (x=22..25, y=21..23)
    rect_fill(img, 22, 21, 25, 23, steel[0])
    px(img, 23, 22, steel[5])
    px(img, 24, 22, steel[3])
    px(img, 23, 23, steel[2])
    px(img, 24, 23, steel[1])

    # Fill & outline the cream envelope V-flap
    for y, (xl, xr) in v_bounds.items():
        next_xl, next_xr = v_bounds.get(y + 1, (24, 23))
        for x in range(xl, xr + 1):
            is_left_edge = (x == xl) or (x < next_xl)
            is_right_edge = (x == xr) or (x > next_xr)
            if y == 21 or is_left_edge or is_right_edge:
                px(img, x, y, cream[0])
            else:
                if y == 13:
                    c = cream[4] if x <= 25 else cream[3]
                elif x <= 23:
                    c = cream[5] if x <= 19 else cream[4]
                else:
                    c = cream[3] if x <= 29 else cream[2]
                # Envelope diagonal stitch detail
                if (x == xl + 2 or x == xr - 2) and y % 2 == 1 and y <= 19:
                    c = cream[2] if x <= 23 else cream[1]
                px(img, x, y, c)

    # 5. Two tarred runners with upturned scrolled runner tips framing the front
    # Left runner row spans: y -> (x0, x1)
    left_runner = {
        13: (5, 7),
        14: (4, 8),
        15: (3, 8),
        16: (3, 6),
        17: (2, 6),
        18: (2, 6),
        19: (2, 6),
        20: (2, 6),
        21: (2, 6),
        22: (2, 7),
        23: (3, 7),
        24: (3, 8),
        25: (4, 9),
        26: (4, 11),
        27: (5, 13),
        28: (6, 13),
    }

    # Draw left upturned tarred runner (lit from top-left)
    for y, (x0, x1) in left_runner.items():
        prev_span = left_runner.get(y - 1)
        next_span = left_runner.get(y + 1)
        for x in range(x0, x1 + 1):
            is_top = (prev_span is None) or (x < prev_span[0] or x > prev_span[1])
            is_bot = (next_span is None) or (x < next_span[0] or x > next_span[1])
            if x == x0 or x == x1 or is_top or is_bot:
                px(img, x, y, kuro[0])
            else:
                if x == x0 + 1 and y <= 24:
                    c = kuro[5] if y <= 19 else kuro[4]
                elif y == 14 and x in (5, 6):
                    c = kuro[5]
                elif x == x0 + 2:
                    c = dwood[3] if y in (19, 20, 23) else kuro[3]
                elif y >= 26:
                    c = kuro[3] if y == 26 and x <= 9 else kuro[2]
                else:
                    c = kuro[2] if x < x1 - 1 else kuro[1]
                px(img, x, y, c)
    # Scroll knob highlight on left upturned tip
    px(img, 7, 15, kuro[3])

    # Draw right upturned tarred runner (mirrored x -> 47 - x, shaded for top-left light)
    right_runner = {y: (47 - x1, 47 - x0) for y, (x0, x1) in left_runner.items()}
    for y, (x0, x1) in right_runner.items():
        prev_span = right_runner.get(y - 1)
        next_span = right_runner.get(y + 1)
        for x in range(x0, x1 + 1):
            is_top = (prev_span is None) or (x < prev_span[0] or x > prev_span[1])
            is_bot = (next_span is None) or (x < next_span[0] or x > next_span[1])
            if x == x0 or x == x1 or is_top or is_bot:
                px(img, x, y, kuro[0])
            else:
                # Top-left light catches inner-left edge (x0 + 1) of right runner horn
                if x == x0 + 1 and y <= 24:
                    c = kuro[4] if y <= 19 else kuro[3]
                elif y == 14 and x in (40, 41):
                    c = kuro[4]
                elif x == x0 + 2:
                    c = dwood[2] if y in (19, 20, 23) else kuro[2]
                elif y >= 26:
                    c = kuro[2] if y == 26 and x <= 39 else kuro[1]
                else:
                    c = kuro[1]
                px(img, x, y, c)
    px(img, 40, 15, kuro[4])

    # Steel mounting brackets bolting hamper front corners to the two tarred runners
    for bx, hi, lo in [(9, steel[5], steel[3]), (36, steel[4], steel[2])]:
        rect_fill(img, bx, 23, bx + 2, 25, steel[0])
        px(img, bx + 1, 24, hi)
        px(img, bx + 1, 25, lo)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    valid_rgb = build_valid_rgb()

    sprites = [
        ("fa-harbor-scallop-suitcase", 32, 32, draw_scallop_suitcase()),
        ("fa-harbor-cargo-sling", 32, 32, draw_cargo_sling()),
        ("fa-harbor-ferry-mail-sled", 48, 32, draw_ferry_mail_sled()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, valid_rgb, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()