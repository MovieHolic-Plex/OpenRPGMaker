import math
import os
import random
import sys
from PIL import Image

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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(h) for h in shades] for ramp, shades in PALETTE.items()}
ALLOWED_RGB = {rgba[:3] for shades in C.values() for rgba in shades}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def fill_rect(img, x0, y0, x1, y1, col):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(img, x, y, col)


def fill_ellipse(img, cx, cy, rx, ry, col):
    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            if dx * dx + dy * dy <= 1.0:
                put(img, x, y, col)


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


def draw_sunburst_pastry_wheel():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    wood = C["wood"]
    cedar = C["cedar"]
    darkwood = C["darkwood"]
    steel = C["steel"]
    cream = C["cream"]
    yellow = C["yellow"]
    orange = C["orange"]
    soil = C["soil"]
    ink = C["ink"]

    # 1. Soft opaque contact shadows under front prop leg, cart & wheels
    fill_ellipse(img, 11.5, 28.0, 3.2, 1.5, soil[0])
    fill_ellipse(img, 11.5, 28.0, 1.8, 0.9, ink[0])
    fill_ellipse(img, 28.0, 28.5, 13.5, 2.2, soil[0])
    fill_ellipse(img, 28.5, 29.2, 7.2, 1.4, ink[0])

    # 2. Far wheel (peeking above the top edge of the cart bed, showing 2-wheeled axle)
    wcx, wcy, wrx, wry = 28.5, 5.8, 5.6, 4.8
    for y in range(1, 8):
        for x in range(22, 36):
            dx = (x - wcx) / wrx
            dy = (y - wcy) / wry
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.02:
                if d > 0.84:
                    put(img, x, y, steel[0] if (x > wcx + 2 or d > 0.94) else steel[2])
                elif d > 0.60:
                    put(img, x, y, wood[3] if x < wcx else wood[2])
                else:
                    ang = math.degrees(math.atan2(y - wcy, x - wcx)) % 180
                    if any(abs(ang - sa) < 16 for sa in (30, 90, 150)) or d < 0.28:
                        put(img, x, y, wood[2] if d >= 0.28 else steel[2])

    # 3. Two wooden push/pull handles extending left + crossbar brace
    # Far handle (y=9..12, x=3..11)
    fill_rect(img, 4, 9, 11, 9, wood[0])
    fill_rect(img, 4, 10, 11, 10, wood[4])
    fill_rect(img, 5, 10, 8, 10, wood[5])
    fill_rect(img, 4, 11, 11, 11, wood[2])
    fill_rect(img, 4, 12, 11, 12, wood[0])
    put(img, 3, 10, wood[0])
    put(img, 3, 11, wood[0])

    # Handle crossbar brace (x=5..7, y=12..17)
    for y in range(12, 18):
        put(img, 5, y, wood[0])
        put(img, 6, y, wood[4] if y < 15 else wood[3])
        put(img, 7, y, wood[0])

    # Near handle (y=17..20, x=1..11)
    fill_rect(img, 2, 17, 11, 17, wood[0])
    fill_rect(img, 2, 18, 11, 18, wood[5])
    fill_rect(img, 8, 18, 11, 18, wood[4])
    fill_rect(img, 2, 19, 11, 19, wood[3])
    fill_rect(img, 2, 20, 11, 20, wood[0])
    put(img, 1, 18, wood[0])
    put(img, 1, 19, wood[0])

    # 4. Front support leg under left side of cart (x=10..13, y=22..28)
    for y in range(22, 28):
        put(img, 10, y, wood[0])
        put(img, 11, y, wood[4] if y < 26 else wood[3])
        put(img, 12, y, wood[2])
        put(img, 13, y, wood[0])
    fill_rect(img, 10, 28, 13, 28, wood[0])
    put(img, 11, 23, steel[3])
    put(img, 12, 23, steel[1])

    # 5. Low handcart bed: 3/4 top plane (y=6..18) + front face thickness (y=19..22)
    fill_rect(img, 10, 6, 45, 22, wood[0])
    # Chamfer outer corners
    for cx_c, cy_c in ((10, 6), (45, 6), (10, 22), (45, 22)):
        put(img, cx_c, cy_c, TRANSPARENT)
    for cx_c, cy_c in ((11, 6), (44, 6), (10, 7), (45, 7), (11, 22), (44, 22), (10, 21), (45, 21)):
        put(img, cx_c, cy_c, wood[0])

    # Top wooden plank deck (x=11..44, y=7..18)
    for y in range(7, 19):
        for x in range(11, 45):
            if y == 7:
                col = wood[5] if x < 30 else wood[4]
            elif x == 11:
                col = wood[5]
            elif x == 44:
                col = wood[2]
            else:
                if y in (10, 14):
                    col = cedar[1]
                else:
                    col = cedar[4] if x < 24 else (cedar[3] if x < 37 else cedar[2])
            put(img, x, y, col)

    # Front rail face (y=19..21, bottom outline at y=22)
    for x in range(11, 45):
        put(img, x, 19, wood[5] if x < 26 else (wood[4] if x < 38 else wood[3]))
        put(img, x, 20, wood[3] if x < 30 else wood[2])
        put(img, x, 21, wood[2] if x < 28 else wood[1])
        if x in (18, 26, 34, 40):
            put(img, x, 20, wood[1])
            put(img, x, 21, wood[0])

    # Iron corner brackets on front rail
    for bx in (11, 42):
        fill_rect(img, bx, 19, bx + 2, 21, steel[2])
        put(img, bx, 19, steel[4])
        put(img, bx + 2, 21, steel[1])

    # Parchment baking cloth peeking out at deck corners beneath pastry
    cloth_pts = [(12, 8), (43, 8), (43, 17), (12, 17)]
    for y in range(8, 18):
        for x in range(12, 44):
            if (x < 17 or x > 38) and (y < 11 or y > 15):
                if x in (12, 43) or y in (8, 17):
                    put(img, x, y, cream[2])
                else:
                    put(img, x, y, cream[5] if (x + y) < 42 else cream[4])

    # 6. Broad golden sunburst loaf with 12 triangular rays & raised domed center
    pcx, pcy = 28.0, 12.0
    rx_out, ry_out = 15.2, 7.4
    rx_in, ry_in = 9.0, 4.4
    n_rays = 12

    wedges = []
    for i in range(n_rays):
        a0 = math.radians(i * 30.0)
        am = math.radians(i * 30.0 + 15.0)
        a1 = math.radians((i + 1) * 30.0)
        v0 = (pcx, pcy)
        v1 = (pcx + rx_in * math.cos(a0), pcy + ry_in * math.sin(a0))
        vt = (pcx + rx_out * math.cos(am), pcy + ry_out * math.sin(am))
        v2 = (pcx + rx_in * math.cos(a1), pcy + ry_in * math.sin(a1))
        wedges.append((i, am, [v0, v1, vt, v2]))

    top_pixels = {}
    for y in range(3, 22):
        for x in range(11, 45):
            for idx, am, poly in wedges:
                if point_in_poly(x + 0.5, y + 0.5, poly):
                    top_pixels[(x, y)] = (idx, am)
                    break

    # Build 2px vertical baked crust wall shifted down (+1, +2 in y)
    crust_pixels = set()
    for (x, y) in top_pixels:
        crust_pixels.add((x, y + 1))
        crust_pixels.add((x, y + 2))
    all_pastry = set(top_pixels.keys()) | crust_pixels

    # Outer dark pastry outline (material-matched: yellow[0] top-left, orange[0] bottom-right)
    outline_pixels = set()
    for (x, y) in all_pastry:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in all_pastry:
                outline_pixels.add((x, y))
                break

    # Fill vertical front/side crust wall first
    for (x, y) in crust_pixels:
        if (x, y) in outline_pixels:
            put(img, x, y, orange[0])
        elif (x, y) not in top_pixels:
            if x < 21:
                put(img, x, y, orange[3])
            elif x < 33:
                put(img, x, y, orange[2])
            else:
                put(img, x, y, orange[1])

    # Fill top plane of the 12 triangular rays
    for (x, y), (idx, am) in top_pixels.items():
        if (x, y) in outline_pixels and (x, y + 1) not in crust_pixels:
            put(img, x, y, yellow[0] if (x + y < 40) else orange[0])
            continue
        # Check if on outer outline where there is no crust below (upper perimeter)
        is_top_border = any((nx, ny) not in all_pastry for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1)))
        if is_top_border:
            put(img, x, y, yellow[0] if x < 32 else orange[0])
            continue

        nx_n = (x + 0.5 - pcx) / rx_out
        ny_n = (y + 0.5 - pcy) / ry_out
        r_norm = math.sqrt(nx_n * nx_n + ny_n * ny_n)
        ang_deg = (math.degrees(math.atan2(ny_n, nx_n)) + 360.0) % 360.0
        rem = ang_deg % 30.0
        ang_dist = min(rem, 30.0 - rem)

        # Crisp radial valley creases separating adjacent triangular rays
        if 0.44 < r_norm < 0.72 and ang_dist < 4.5:
            put(img, x, y, orange[2] if (x < 28 and y < 12) else orange[1])
            continue

        # Directional lighting from top-left across each ray
        lx, ly = math.cos(am), math.sin(am)
        light = -(0.65 * lx + 0.75 * ly)
        # Crispy toasted tip accent
        if r_norm > 0.84:
            col = yellow[4] if light > 0.25 else (orange[4] if light > -0.2 else orange[3])
        else:
            if light > 0.45:
                col = yellow[5]
            elif light > 0.05:
                col = yellow[4]
            elif light > -0.35:
                col = yellow[3] if (x + y) % 2 == 0 else orange[4]
            else:
                col = orange[3]
        put(img, x, y, col)

    # Toasted ring crease around the base of the raised central dome
    dcx, dcy = 28.0, 11.8
    for y in range(6, 18):
        for x in range(18, 39):
            dx = (x + 0.5 - dcx) / 8.2
            dy = (y + 0.5 - dcy) / 4.3
            d = math.sqrt(dx * dx + dy * dy)
            if 0.86 <= d <= 1.03:
                put(img, x, y, orange[1] if (x > 27 or y > 11) else orange[2])

    # Raised domed center (shifted up by 1px for 3D height + spherical top-left highlight)
    mcx, mcy = 28.0, 11.0
    mrx, mry = 7.4, 4.2
    for y in range(6, 17):
        for x in range(19, 38):
            dx = (x + 0.5 - mcx) / mrx
            dy = (y + 0.5 - mcy) / mry
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                # Top-left dome contour if peeking near upper rays
                hx = dx + 0.35
                hy = dy + 0.38
                hd = math.sqrt(hx * hx + hy * hy)
                if d2 > 0.84 and (dx > 0.2 or dy > 0.25):
                    col = orange[2]
                elif hd < 0.32:
                    col = cream[6] if hd < 0.16 else yellow[5]
                elif hd < 0.62:
                    col = yellow[5] if (x + y) % 2 == 0 else yellow[4]
                elif hd < 0.92:
                    col = yellow[4] if dy < 0.1 else yellow[3]
                elif hd < 1.18:
                    col = orange[4]
                else:
                    col = orange[3]
                put(img, x, y, col)

    # Baked decorative sun-stamp & sesame flecks on the golden dome
    for sx, sy in ((28, 10), (27, 10), (28, 11), (26, 11), (30, 11), (28, 9), (28, 12)):
        put(img, sx, sy, orange[3] if sy >= 11 else yellow[3])
    for fx, fy in ((25, 9), (30, 9), (24, 11), (32, 10), (27, 13)):
        put(img, fx, fy, cream[5])

    # 7. Near spoked wheel mounted on front axle (x=23..34, y=20..30)
    ncx, ncy, nrx, nry = 28.5, 25.0, 5.5, 4.8
    # 1px dark wheel thickness on right side for 3/4 depth
    for y in range(21, 30):
        for x in range(23, 36):
            dx = (x - (ncx + 1.0)) / nrx
            dy = (y - ncy) / nry
            if 0.75 <= dx * dx + dy * dy <= 1.04 and x > ncx + 2:
                put(img, x, y, steel[0] if y > 25 else wood[0])

    for y in range(20, 31):
        for x in range(22, 35):
            dx = (x - ncx) / nrx
            dy = (y - ncy) / nry
            d = math.sqrt(dx * dx + dy * dy)
            if d <= 1.02:
                if d > 0.83:
                    # Iron tire band
                    if d > 0.94 or x > ncx + 2 or y > ncy + 2:
                        col = steel[0]
                    elif x < ncx and y < ncy:
                        col = steel[4]
                    else:
                        col = steel[2]
                    put(img, x, y, col)
                elif d > 0.58:
                    # Wooden felloe ring
                    if x < ncx and y < ncy:
                        col = wood[5]
                    elif x < ncx + 2 and y < ncy + 2:
                        col = wood[4]
                    else:
                        col = wood[2]
                    put(img, x, y, col)
                elif d <= 0.28:
                    # Central iron/wood hub
                    put(img, x, y, steel[4] if (x <= 28 and y <= 25) else steel[1])
                else:
                    # Spokes with dark gaps between them
                    ang = (math.degrees(math.atan2(y - ncy, x - ncx)) + 360.0) % 180.0
                    if any(abs(ang - sa) < 15.0 for sa in (22.0, 82.0, 142.0)):
                        put(img, x, y, wood[4] if y <= ncy else wood[2])
                    else:
                        put(img, x, y, darkwood[0] if y < 23 else ink[0])

    return img


def draw_sandstone_oil_cruet():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    straw = C["straw"]
    yellow = C["yellow"]
    rooftile = C["rooftile"]
    orange = C["orange"]
    soil = C["soil"]
    ink = C["ink"]

    # Ochre stone ramp from dark outline to sun-lit sandstone highlight:
    # outline: straw[0] (#3c3020), deep: yellow[1] (#7a5420), warm shadow: rooftile[4] (#c67832),
    # mid: yellow[2] (#aa8024), warm mid-lit: rooftile[5] (#e0a04c), lit: yellow[3] (#d4ac38),
    # bright: yellow[4] (#ecd060), highlight: rooftile[6] (#ecdb95)

    # 1. Soft opaque contact shadow beneath broad flat base
    fill_ellipse(img, 15.5, 28.8, 13.5, 2.0, soil[0])
    fill_ellipse(img, 15.5, 29.2, 10.0, 1.2, ink[0])

    # 2. Broad flat shared sandstone base in 3/4 top-down (top plane y=21..24, front face y=25..28)
    for y in range(21, 29):
        x0, x1 = (3, 28) if y in (21, 28) else (2, 29)
        for x in range(x0, x1 + 1):
            is_edge = (x == x0 or x == x1 or y == 21 or y == 28)
            if y == 22 and x in (2, 29):
                is_edge = True
            if y == 27 and x in (2, 29):
                is_edge = True
            if is_edge:
                put(img, x, y, straw[0])
            elif y <= 24:
                # Visible 3/4 top plane of flat base
                if x < 11 and y <= 23:
                    col = rooftile[6]
                elif x < 19:
                    col = yellow[4]
                elif x < 25:
                    col = yellow[3]
                else:
                    col = yellow[2]
                put(img, x, y, col)
            elif y == 25:
                # Top bevel edge of vertical slab
                col = rooftile[6] if x < 10 else (yellow[4] if x < 21 else yellow[3])
                put(img, x, y, col)
            else:
                # Sturdy carved vertical front face (y=26..27)
                if x < 9:
                    col = yellow[3]
                elif x < 18:
                    col = rooftile[5] if y == 26 else yellow[2]
                elif x < 24:
                    col = yellow[2]
                else:
                    col = yellow[1]
                put(img, x, y, col)

    # Carved sandstone grain & center motif on flat base front
    for sx, sy, sc in ((6, 26, yellow[4]), (12, 27, yellow[1]), (15, 26, yellow[1]), (16, 26, yellow[1]), (22, 26, rooftile[4]), (26, 27, straw[0])):
        put(img, sx, sy, sc)

    # 3. Two ochre stone oil flasks rising from the shared base
    # Left flask body (cx=8.5, cy=17.8) and Right flask body (cx=22.5, cy=17.8)
    flask_mask = set()
    for y in range(12, 24):
        for x in range(3, 29):
            dl = ((x - 8.5) / 5.4) ** 2 + ((y - 17.8) / 5.4) ** 2
            dr = ((x - 22.5) / 5.4) ** 2 + ((y - 17.8) / 5.4) ** 2
            # Shared lower stone bridge connecting the twin flasks at y=15..22, x=13..18
            in_bridge = (13 <= x <= 18 and 15 <= y <= 22)
            if dl <= 1.0 or dr <= 1.0 or in_bridge:
                flask_mask.add((x, y))

    for (x, y) in flask_mask:
        # Check outer silhouette outline (except bottom where seated into stone base)
        is_out = any((nx, ny) not in flask_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1)))
        if y == 23:
            # Seated crease into flat base top plane
            put(img, x, y, straw[0] if x in (5, 6, 15, 16, 25, 26) or x > 22 else yellow[1])
            continue
        if is_out and y < 22:
            put(img, x, y, straw[0])
            continue
        if is_out and (x <= 4 or x >= 27):
            put(img, x, y, straw[0])
            continue

        # Central cleft between the two ochre flasks (x=15..16)
        if x in (15, 16) and y >= 15:
            put(img, x, y, straw[0] if x == 16 and y > 17 else yellow[1])
            continue

        # Spherical shading per flask (left cx=8.5, right cx=22.5)
        fcx = 8.5 if x <= 15 else 22.5
        dx = (x - fcx) / 5.4
        dy = (y - 17.8) / 5.4
        hd = math.sqrt((dx + 0.38) ** 2 + (dy + 0.42) ** 2)
        if hd < 0.36:
            col = rooftile[6]
        elif hd < 0.68:
            col = yellow[4]
        elif hd < 0.98:
            col = yellow[3] if (x + y) % 2 == 0 else rooftile[5]
        elif hd < 1.25:
            col = rooftile[4] if dy < 0.2 else yellow[2]
        else:
            col = yellow[1]

        # Incised decorative ochre band around both flask bellies at y=18..19
        if y == 18 and not is_out:
            col = yellow[2] if dx < 0 else yellow[1]
        elif y == 19 and not is_out and dx < 0.35:
            col = yellow[4] if dx < -0.1 else yellow[3]

        put(img, x, y, col)

    # 4. Left flask SHORT NECK and wide rimmed opening (cx=8.5, y=8..13)
    for y in range(10, 14):
        for x in range(6, 12):
            if x in (6, 11):
                put(img, x, y, straw[0])
            elif x == 7:
                put(img, x, y, yellow[4])
            elif x in (8, 9):
                put(img, x, y, yellow[3])
            else:
                put(img, x, y, yellow[1])

    # Short neck 3/4 elliptical stone rim (x=5..12, y=8..11)
    for y in range(8, 12):
        for x in range(5, 13):
            dx = (x - 8.5) / 3.8
            dy = (y - 9.5) / 1.7
            d = dx * dx + dy * dy
            if d <= 1.05:
                if d > 0.62:
                    if y == 8 or x in (5, 12) or (y == 11 and x in (7, 8, 9, 10)):
                        put(img, x, y, straw[0])
                    else:
                        put(img, x, y, rooftile[6] if x < 9 else yellow[3])
                else:
                    # Dark oil opening inside short neck
                    put(img, x, y, orange[1] if x == 9 else straw[0])
    put(img, 7, 9, rooftile[6])
    put(img, 8, 9, yellow[4])  # Golden oil gleam inside opening

    # 5. Right flask TALL SPOUT rising high above (cx=23.0, y=1..13)
    for y in range(4, 14):
        x_left = 20 if y >= 10 else 21
        x_right = 26 if y >= 10 else 25
        # Carved sandstone collar ring at y=8
        if y == 8:
            x_left, x_right = 20, 26
        for x in range(x_left, x_right + 1):
            if x == x_left or x == x_right:
                put(img, x, y, straw[0])
            elif x == x_left + 1:
                put(img, x, y, rooftile[6] if y == 8 else yellow[4])
            elif x == x_left + 2:
                put(img, x, y, yellow[3] if y != 9 else yellow[2])
            elif x == x_right - 1:
                put(img, x, y, yellow[1])
            else:
                put(img, x, y, rooftile[5])

    # Flared tall pouring spout mouth in 3/4 view at top (x=19..27, y=1..5)
    for y in range(1, 6):
        for x in range(19, 28):
            # Pouring beak extends slightly right at x=26..27, y=2..3
            dx = (x - 23.2) / 3.9
            dy = (y - 2.8) / 1.9
            d = dx * dx + dy * dy
            if d <= 1.05:
                if y == 1 or y == 5 or x == 19 or x == 27 or d > 0.72:
                    if y == 1 or x in (19, 27) or (y == 5 and 21 <= x <= 25) or (y == 4 and x in (20, 26)):
                        put(img, x, y, straw[0])
                    else:
                        put(img, x, y, rooftile[6] if (x <= 23 and y <= 3) else yellow[3])
                else:
                    # Open spout hole
                    put(img, x, y, straw[0] if x < 24 else orange[1])
    put(img, 22, 2, straw[0])
    put(img, 23, 2, straw[0])
    put(img, 24, 3, yellow[3])  # Tiny oil sheen at pouring lip

    # 6. SINGLE LOOP HANDLE bridging between the two flasks (x=11..21, y=5..15)
    # Top arch outer outline & stone strap
    for x in range(13, 19):
        put(img, x, 5, straw[0])
    put(img, 12, 6, straw[0])
    for x in range(13, 19):
        put(img, x, 6, rooftile[6] if x <= 15 else yellow[4])
    put(img, 19, 6, straw[0])
    put(img, 20, 6, straw[0])

    put(img, 11, 7, straw[0])
    put(img, 12, 7, yellow[4])
    for x in range(13, 19):
        put(img, x, 7, yellow[3] if x <= 16 else rooftile[5])
    put(img, 19, 7, yellow[2])
    put(img, 20, 7, yellow[2])

    # Left & right vertical handle legs + crisp inner outline around open loop cutout
    for x in range(14, 18):
        put(img, x, 8, straw[0])
        put(img, x, 13, straw[0])

    for y in range(8, 14):
        # Left leg joining left flask shoulder/neck
        if y <= 9:
            put(img, 11, y, straw[0])
        put(img, 12, y, yellow[4] if y <= 10 else yellow[3])
        put(img, 13, y, straw[0] if 9 <= y <= 12 else yellow[3])

        # Right leg joining tall spout & right flask shoulder
        put(img, 18, y, straw[0] if 9 <= y <= 12 else yellow[2])
        put(img, 19, y, rooftile[5] if y <= 10 else yellow[3])
        put(img, 20, y, yellow[2] if y <= 11 else yellow[3])

    # Ensure crisp binary-alpha transparent hole through the single loop handle (x=14..17, y=9..12)
    for y in range(9, 13):
        for x in range(14, 18):
            put(img, x, y, TRANSPARENT)

    # Smooth stone bridge top under loop hole at y=14
    for x in range(13, 19):
        put(img, x, 14, yellow[3] if x <= 16 else yellow[2])

    # Subtle ochre sandstone texture speckles on both flasks
    for sx, sy, sc in ((6, 15, rooftile[6]), (10, 21, yellow[1]), (7, 20, rooftile[4]), (20, 15, rooftile[6]), (24, 20, yellow[1]), (21, 21, rooftile[4])):
        put(img, sx, sy, sc)

    return img


def draw_oasis_ferry_reed_punt():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), TRANSPARENT)
    cream = C["cream"]
    cedar = C["cedar"]
    earth = C["earth"]
    soil = C["soil"]
    yellow = C["yellow"]
    orange = C["orange"]
    straw = C["straw"]
    wood = C["wood"]
    cha = C["cha"]
    teal = C["teal"]

    # 1. Dry desert sand patch underneath the grounded reed boat (x=1..46, y=18..30)
    sand_mask = set()
    for y in range(18, 31):
        for x in range(1, 47):
            nx = (x - 23.5) / 22.2
            wobble = 0.45 * math.sin(x * 0.35) + 0.25 * math.cos(x * 0.7)
            ny = (y - (24.6 + wobble * 0.5)) / 5.4
            if nx * nx + ny * ny <= 1.0:
                sand_mask.add((x, y))

    for (x, y) in sand_mask:
        is_edge = any((nx, ny) not in sand_mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))
        if is_edge:
            put(img, x, y, earth[0] if y < 25 else soil[1])
            continue
        # Wind-rippled dry sand shading (top-left lit)
        ripple = math.sin(x * 0.42 + y * 0.85)
        if y < 22 and x < 30:
            col = cream[5]
        elif ripple > 0.45:
            col = cream[5] if x < 28 else cream[4]
        elif ripple > -0.25:
            col = cream[4] if x < 34 else cream[3]
        else:
            col = cedar[5] if x < 25 else cream[2]
        put(img, x, y, col)

    # Small dry desert pebbles & sand grains
    for px_s, py_s, pc in ((5, 25, earth[2]), (6, 25, soil[2]), (12, 28, earth[1]), (37, 27, earth[2]), (41, 25, earth[1]), (31, 28, cedar[4])):
        if (px_s, py_s) in sand_mask:
            put(img, px_s, py_s, pc)

    # Opaque contact shadow on dry sand directly under the resting reed hull
    for y in range(21, 28):
        for x in range(6, 42):
            nx = (x - 23.5) / 17.5
            ny = (y - 24.0) / 2.6
            d = nx * nx + ny * ny
            if d <= 1.0 and (x, y) in sand_mask:
                if d < 0.58:
                    put(img, x, y, soil[0])
                elif d < 0.82:
                    put(img, x, y, soil[1])
                else:
                    put(img, x, y, earth[0])
    # Displaced bright sand ridge pushed up along front of keel
    for x in range(12, 36):
        if (x, 26) in sand_mask and x % 3 != 0:
            put(img, x, 26, cream[5] if x < 28 else cream[4])

    # 2. Shallow golden reed boat with both ends bound into high pointed tips
    # Precompute hull cross-sections per column x=2..45
    cx = 23.5
    binding_cols_horn = {4, 5, 7, 8, 10, 11, 36, 37, 39, 40, 42, 43}
    binding_cols_mid = {15, 32}

    for x in range(2, 46):
        u = abs(x - cx)
        if u <= 12.0:
            # Wide shallow hollow middle section (x=12..35)
            f = (u / 12.0) ** 2
            y_far_top = int(round(10.0 - 1.2 * f))
            y_far_bot = y_far_top + 3
            y_near_top = int(round(18.0 - 2.4 * f))
            y_hull_bot = int(round(24.0 - 3.0 * f))

            # Far golden reed gunwale roll
            for y in range(y_far_top, y_far_bot + 1):
                if y == y_far_top:
                    col = yellow[0]
                elif y == y_far_top + 1:
                    col = yellow[5] if x < 28 else yellow[4]
                elif y == y_far_top + 2:
                    col = yellow[3] if x < 30 else orange[3]
                else:
                    col = yellow[1]
                if x in binding_cols_mid and y > y_far_top:
                    col = wood[3] if y == y_far_top + 1 else wood[1]
                put(img, x, y, col)

            # Hollow concave interior floor (3/4 top-down visible reed matting)
            for y in range(y_far_bot + 1, y_near_top):
                if x in binding_cols_mid:
                    col = wood[2] if y % 2 == 0 else wood[1]
                elif y == y_far_bot + 1:
                    # Cast shadow from far gunwale lip
                    col = straw[0] if x > 28 else yellow[1]
                else:
                    # Longitudinal bundled golden reeds inside hollow floor
                    row_mod = (y - y_far_bot) % 2
                    if x < 20:
                        col = yellow[3] if row_mod == 0 else straw[2]
                    elif x < 30:
                        col = yellow[2] if row_mod == 0 else straw[1]
                    else:
                        col = yellow[1] if row_mod == 0 else straw[1]
                put(img, x, y, col)

            # Near gunwale roll + plump front stacked reed hull bundles
            span = max(1, y_hull_bot - y_near_top)
            for y in range(y_near_top, y_hull_bot + 1):
                rel = y - y_near_top
                if y == y_near_top:
                    col = yellow[0] if x > 31 else yellow[1]
                elif y == y_hull_bot:
                    col = straw[0]
                elif x in binding_cols_mid:
                    col = wood[4] if rel <= 2 else (wood[2] if rel <= 4 else wood[1])
                else:
                    if rel == 1:
                        col = yellow[5] if x < 26 else yellow[4]
                    elif rel == 2:
                        col = orange[4] if x < 30 else yellow[3]
                    elif rel == 3:
                        col = yellow[1]  # Bundle seam groove
                    elif rel == 4:
                        col = yellow[4] if x < 24 else yellow[3]
                    elif rel == 5:
                        col = orange[3] if x < 28 else yellow[2]
                    else:
                        col = yellow[1]
                put(img, x, y, col)

        else:
            # High upturned bound pointed tips (x=2..11 left bow, x=36..45 right stern)
            t = (u - 12.0) / 9.5  # 0.0 -> 1.0 at x=2 and x=45
            y_mid = 14.6 - 11.6 * (t ** 1.32)
            half_h = 5.6 * ((1.0 - t) ** 1.15) + 0.45
            if x in binding_cols_horn and t < 0.85:
                half_h = max(1.0, half_h - 0.45)  # Cinched inward by tight cord binding

            y0 = int(round(y_mid - half_h))
            y1 = int(round(y_mid + half_h))
            if y1 < y0:
                y1 = y0

            is_left = (x < cx)
            for y in range(y0, y1 + 1):
                if y == y0 or y == y1 or t > 0.92:
                    if t > 0.92 and y == y0:
                        put(img, x, y, yellow[4] if is_left else yellow[3])
                        put(img, x, y + 1, straw[0])
                    else:
                        put(img, x, y, yellow[0] if y == y0 else straw[0])
                elif x in binding_cols_horn:
                    # Tightly bound dark cordage lashings around upturned reed tips
                    frac = (y - y0) / max(1.0, (y1 - y0))
                    if frac < 0.35:
                        put(img, x, y, cha[5] if is_left else cha[4])
                    elif frac < 0.7:
                        put(img, x, y, wood[3])
                    else:
                        put(img, x, y, wood[1])
                else:
                    # Bundled golden reeds sweeping upward
                    frac = (y - y0) / max(1.0, (y1 - y0))
                    if frac < 0.28:
                        col = yellow[5] if is_left else yellow[4]
                    elif frac < 0.52:
                        col = yellow[4] if is_left else yellow[3]
                    elif abs(frac - 0.56) < 0.11 and (y1 - y0) >= 5:
                        col = yellow[1]  # Reed bundle crease line
                    elif frac < 0.8:
                        col = orange[4] if is_left else orange[3]
                    else:
                        col = yellow[2] if is_left else yellow[1]
                    put(img, x, y, col)

    # Sharpen the two high pointed tips at (2, 3) and (45, 3) with crisp outline & highlight
    put(img, 2, 2, yellow[0])
    put(img, 2, 3, yellow[5])
    put(img, 3, 2, yellow[0])
    put(img, 3, 3, yellow[5])
    put(img, 2, 4, straw[0])

    put(img, 45, 2, yellow[0])
    put(img, 45, 3, yellow[4])
    put(img, 44, 2, yellow[0])
    put(img, 44, 3, yellow[4])
    put(img, 45, 4, straw[0])

    # Outline left/right outer steep edges of upturned horns cleanly
    for x, y_check in ((3, 5), (4, 7), (5, 9), (6, 12), (7, 15), (44, 5), (43, 7), (42, 9), (41, 12), (40, 15)):
        if img.getpixel((x, y_check))[3] == 0 and img.getpixel((x, y_check - 1))[3] == 255:
            put(img, x, y_check - 1, straw[0])

    # 3. One vivid TURQUOISE SEAT spanning the hollow middle (x=21..26, y=9..19)
    # Cast shadow from the elevated seat onto the hollow reed floor to its right (x=27..28, y=13..17)
    for y in range(13, 18):
        put(img, 27, y, straw[0])
        put(img, 28, y, yellow[1])

    # Seat plank top plane (y=9..16) + front vertical edge resting on near gunwale (y=17..19)
    for y in range(9, 20):
        for x in range(21, 27):
            is_border = (x == 21 or x == 26 or y == 9 or y == 19)
            if is_border:
                put(img, x, y, teal[0])
            elif y <= 16:
                # 3/4 top plane of turquoise seat thwart
                if y == 10 or x == 22:
                    col = teal[5]
                elif y == 13:
                    # Subtle carved two-slat plank groove across the seat
                    col = teal[2]
                elif x <= 24 and y <= 14:
                    col = teal[4]
                else:
                    col = teal[3]
                put(img, x, y, col)
            elif y == 17:
                # Front bevel lip of turquoise seat
                put(img, x, y, teal[3] if x <= 23 else teal[2])
            else:
                # Shaded front vertical thickness of seat (y=18)
                put(img, x, y, teal[1])

    # Cordage lashings securing the turquoise seat onto far & near golden reed gunwales
    for lx in (21, 26):
        put(img, lx, 10, wood[2])
        put(img, lx, 11, wood[4] if lx == 21 else wood[1])
        put(img, lx, 17, wood[2])
        put(img, lx, 18, wood[4] if lx == 21 else wood[1])

    return img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: out-of-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-sunburst-pastry-wheel", 48, 32, draw_sunburst_pastry_wheel),
        ("fa-sandstone-oil-cruet", 32, 32, draw_sandstone_oil_cruet),
        ("fa-oasis-ferry-reed-punt", 48, 32, draw_oasis_ferry_reed_punt),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()