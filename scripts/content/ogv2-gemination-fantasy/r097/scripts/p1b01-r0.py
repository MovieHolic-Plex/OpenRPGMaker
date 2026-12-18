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
TRANSPARENT = (0, 0, 0, 0)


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


def draw_line(img, x0, y0, x1, y1, color):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(img, x0, y0, color)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def point_in_poly(x, y, pts):
    inside = False
    n = len(pts)
    j = n - 1
    for i in range(n):
        xi, yi = pts[i]
        xj, yj = pts[j]
        if ((yi > y) != (yj > y)) and (x < (xj - xi) * (y - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def is_border_in_mask(mask, x, y, w=32, h=32):
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_watermelon_canteen():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Soft opaque contact shadow under flattened side and drooping strap loop
    hline(img, 8, 23, 27, PAL["asphalt"][1])
    hline(img, 7, 27, 26, PAL["asphalt"][1])
    hline(img, 9, 22, 26, PAL["asphalt"][0])
    hline(img, 8, 25, 25, PAL["asphalt"][0])
    hline(img, 24, 28, 25, PAL["asphalt"][1])

    # 2. Broad leather carrying loop on the right end (drawn before right chime overlap)
    loop_mask = set()
    for y in range(11, 25):
        for x in range(22, 31):
            dx = (x - 25.8) / 4.4
            dy = (y - 17.5) / 6.6
            if dx * dx + dy * dy <= 1.0:
                if not (25 <= x <= 26 and 16 <= y <= 19):
                    loop_mask.add((x, y))

    for (x, y) in loop_mask:
        if is_border_in_mask(loop_mask, x, y):
            px(img, x, y, PAL["wood"][0])
        else:
            if y <= 13:
                col = PAL["floorwood"][5] if x <= 26 else PAL["floorwood"][4]
            elif y <= 15:
                col = PAL["floorwood"][4] if x <= 27 else PAL["floorwood"][3]
            elif y <= 19:
                col = PAL["floorwood"][3] if x <= 28 else PAL["floorwood"][2]
            elif y <= 21:
                col = PAL["floorwood"][2]
            else:
                col = PAL["floorwood"][1]
            px(img, x, y, col)

    # 3. Squat green wooden canteen resting on a flattened bottom side (x=9..21 flat at y=25)
    contour = {
        6: (12, 21),
        7: (10, 23),
        8: (9, 24),
        9: (8, 25),
        10: (7, 25),
        11: (7, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (7, 25),
        20: (7, 25),
        21: (8, 25),
        22: (9, 24),
        23: (10, 23),
        24: (12, 21),
    }
    body_mask = set()
    for x, (yt, yb) in contour.items():
        for y in range(yt, yb + 1):
            body_mask.add((x, y))

    for (x, y) in body_mask:
        if is_border_in_mask(body_mask, x, y):
            px(img, x, y, PAL["foliage"][0])
            continue

        # Left 3/4 wooden end-head & chime groove
        end_dx = (x - 7.6) / 1.9
        end_dy = (y - 16.2) / 6.2
        end_d2 = end_dx * end_dx + end_dy * end_dy
        if end_d2 <= 1.0:
            if end_d2 >= 0.68 and x >= 8:
                px(img, x, y, PAL["foliage"][0])
            elif y <= 13:
                px(img, x, y, PAL["midori"][3])
            elif y <= 18:
                px(img, x, y, PAL["midori"][2])
            else:
                px(img, x, y, PAL["midori"][1])
            continue

        # Right curved wooden chime band
        bulge = math.sin(math.pi * max(0.0, min(1.0, (x - 7.0) / 17.0)))
        right_chime_x = 21.6 + 1.1 * math.sin(math.pi * max(0.0, min(1.0, (y - 8.0) / 16.0)))
        if abs(x - right_chime_x) < 0.55:
            px(img, x, y, PAL["foliage"][1] if y < 17 else PAL["foliage"][0])
            continue

        # Curved longitudinal staves (alternating bright green wood & dark curved staves)
        c1 = 9.1 - 1.5 * bulge
        w1 = 0.85 + 0.35 * bulge
        c2 = 14.3 - 0.5 * bulge
        w2 = 0.95 + 0.40 * bulge
        c3 = 19.3 + 1.2 * bulge
        w3 = 0.95 + 0.40 * bulge

        in_dark1 = abs(y - c1) <= w1
        in_dark2 = abs(y - c2) <= w2
        in_dark3 = abs(y - c3) <= w3
        in_dark4 = y >= 23.5

        light_left = x <= 17
        very_bright = 10 <= x <= 16

        if in_dark1:
            # Dark curved stave on top plane
            if abs(y - (c1 + w1)) < 0.55:
                col = PAL["foliage"][1]
            else:
                col = PAL["green"][2] if light_left else PAL["foliage"][2]
        elif in_dark2:
            # Dark curved stave along 3/4 crown separating top plane & front face
            if abs(y - (c2 + w2)) < 0.55:
                col = PAL["foliage"][0]
            else:
                col = PAL["green"][1] if light_left else PAL["foliage"][1]
        elif in_dark3:
            # Dark curved stave bowing downward across front face
            if y > c3 + 0.3 or not light_left:
                col = PAL["foliage"][0] if x >= 20 else PAL["foliage"][1]
            else:
                col = PAL["green"][1]
        elif in_dark4:
            # Flattened resting underside shadow
            col = PAL["foliage"][1] if x <= 14 else PAL["foliage"][0]
        else:
            # Lighter green wooden staves shaded from top-left
            if y < c1:
                col = PAL["foliage"][5] if light_left else PAL["foliage"][4]
            elif y < c2:
                # Broad top-plane lit green stave
                if very_bright and y <= c1 + w1 + 2.0:
                    col = PAL["foliage"][6]
                elif x <= 19:
                    col = PAL["foliage"][5]
                else:
                    col = PAL["foliage"][4]
            elif y < c3:
                # Front-belly mid green stave
                if very_bright and y <= c2 + w2 + 1.4:
                    col = PAL["foliage"][5]
                elif x <= 18:
                    col = PAL["foliage"][4]
                elif x <= 21:
                    col = PAL["foliage"][3]
                else:
                    col = PAL["foliage"][2]
            else:
                # Lower-front green stave above flattened base
                col = PAL["foliage"][3] if x <= 14 else PAL["foliage"][2]

        px(img, x, y, col)

    # Top-left crisp specular wood-sheen pixel on main top stave
    px(img, 12, 11, PAL["moss"][5])
    px(img, 13, 11, PAL["moss"][5])

    # Leather strap mounting tab & steel rivet anchored onto right upper end of canteen
    for ty in range(12, 16):
        for tx in range(22, 25):
            if ty in (12, 15) or tx == 22:
                px(img, tx, ty, PAL["wood"][0])
            else:
                px(img, tx, ty, PAL["floorwood"][4] if ty == 13 else PAL["floorwood"][3])
    px(img, 23, 13, PAL["steel"][5])
    px(img, 24, 14, PAL["steel"][2])

    # 4. Wooden bung collar & tapered cork stopper protruding at the left end
    for by in range(13, 20):
        for bx in range(6, 9):
            if by in (13, 19) or bx == 8:
                px(img, bx, by, PAL["wood"][0])
            elif by <= 15:
                px(img, bx, by, PAL["wood"][5])
            elif by <= 17:
                px(img, bx, by, PAL["wood"][4])
            else:
                px(img, bx, by, PAL["wood"][2])

    cork_mask = set()
    for x in range(2, 7):
        yt = 13 if x <= 4 else 14
        yb = 18
        for y in range(yt, yb + 1):
            cork_mask.add((x, y))

    for (x, y) in cork_mask:
        if is_border_in_mask(cork_mask, x, y):
            px(img, x, y, PAL["straw"][0])
        else:
            if y == 14:
                col = PAL["cream"][5]
            elif y == 15:
                col = PAL["straw"][5] if x <= 4 else PAL["straw"][4]
            elif y == 16:
                col = PAL["straw"][4] if x <= 3 else PAL["straw"][3]
            else:
                col = PAL["straw"][2]
            px(img, x, y, col)
    # Cork porous grain dot
    px(img, 4, 16, PAL["straw"][1])

    return img


def darken_barrel_pixel(img, x, y):
    if not (0 <= x < img.width and 0 <= y < img.height):
        return
    cur = img.getpixel((x, y))
    if cur[3] == 0:
        return
    if cur in PAL["steel"]:
        idx = PAL["steel"].index(cur)
        px(img, x, y, PAL["steel"][max(0, idx - 2)])
    elif cur in PAL["cedar"]:
        idx = PAL["cedar"].index(cur)
        if idx >= 3:
            px(img, x, y, PAL["cedar"][idx - 2])
        else:
            px(img, x, y, PAL["wood"][2])
    elif cur in PAL["wood"]:
        idx = PAL["wood"].index(cur)
        if idx > 0:
            px(img, x, y, PAL["wood"][max(1, idx - 2)])


def draw_biscuit_barrel_pack():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Soft opaque contact shadow on ground beneath oval barrel & bowed front straps
    for y in range(25, 30):
        for x in range(4, 27):
            dx = (x - 14.5) / 11.2
            dy = (y - 26.8) / 2.6
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                px(img, x, y, PAL["asphalt"][0] if d2 <= 0.62 else PAL["asphalt"][1])

    # 2. Short oval wooden biscuit barrel standing on end (x=4..24, y=6..27)
    cx, rx = 14.0, 10.0
    cy_top, ry_top = 10.0, 4.0
    cy_bot, ry_bot = 23.0, 4.0

    barrel_mask = set()
    for y in range(6, 28):
        for x in range(4, 25):
            in_top = ((x - cx) / rx) ** 2 + ((y - cy_top) / ry_top) ** 2 <= 1.0
            in_bot = ((x - cx) / rx) ** 2 + ((y - cy_bot) / ry_bot) ** 2 <= 1.0
            in_mid = (4 <= x <= 24) and (10 <= y <= 23)
            if in_top or in_bot or in_mid:
                barrel_mask.add((x, y))

    stave_seams = {7, 10, 14, 18, 21}
    for (x, y) in barrel_mask:
        if is_border_in_mask(barrel_mask, x, y):
            px(img, x, y, PAL["wood"][0])
            continue

        # Front vertical staves shaded left-to-right from top-left light
        if x in stave_seams:
            col = PAL["cedar"][1] if x <= 14 else PAL["cedar"][0]
        elif x <= 6:
            col = PAL["cedar"][4]
        elif x <= 9:
            col = PAL["cedar"][5]
        elif x <= 13:
            col = PAL["cedar"][4]
        elif x <= 17:
            col = PAL["cedar"][3]
        elif x <= 20:
            col = PAL["cedar"][2]
        else:
            col = PAL["cedar"][1]

        # Slight darkening near base curve
        if y >= 25 and col in PAL["cedar"]:
            idx = PAL["cedar"].index(col)
            col = PAL["cedar"][max(0, idx - 1)]
        px(img, x, y, col)

    # Two curved horizontal iron hoops around the oval front face
    for x in range(4, 25):
        u = max(-1.0, min(1.0, (x - cx) / rx))
        curve = math.sqrt(max(0.0, 1.0 - u * u))
        for base_y in (11.6, 19.4):
            hy = int(round(base_y + 3.6 * curve))
            for dy in (0, 1):
                yy = hy + dy
                if (x, yy) not in barrel_mask:
                    continue
                if x in (4, 24):
                    px(img, x, yy, PAL["steel"][0])
                elif dy == 1 and x >= 17:
                    px(img, x, yy, PAL["steel"][1])
                elif x <= 6:
                    px(img, x, yy, PAL["steel"][3])
                elif x <= 10:
                    px(img, x, yy, PAL["steel"][5] if dy == 0 else PAL["steel"][4])
                elif x <= 15:
                    px(img, x, yy, PAL["steel"][4] if dy == 0 else PAL["steel"][3])
                elif x <= 19:
                    px(img, x, yy, PAL["steel"][2])
                else:
                    px(img, x, yy, PAL["steel"][1])

    # Top oval wooden chime rim & dark open barrel mouth
    for y in range(6, 15):
        for x in range(4, 25):
            d_out = ((x - cx) / rx) ** 2 + ((y - cy_top) / ry_top) ** 2
            if d_out <= 1.0:
                d_in = ((x - cx) / 8.0) ** 2 + ((y - (cy_top + 0.1)) / 2.6) ** 2
                if d_in <= 1.0:
                    # Open dark barrel cavity + glimpse of packed biscuit inside
                    if 12 <= x <= 16 and 10 <= y <= 11:
                        px(img, x, y, PAL["straw"][2])
                    elif y <= 9:
                        px(img, x, y, PAL["darkwood"][0])
                    else:
                        px(img, x, y, PAL["darkwood"][1])
                else:
                    if is_border_in_mask(barrel_mask, x, y):
                        px(img, x, y, PAL["wood"][0])
                    elif y >= 13 and 7 <= x <= 21:
                        # Crisp bottom edge separating top rim from front staves
                        px(img, x, y, PAL["wood"][1])
                    elif x <= 13 and y <= 10:
                        px(img, x, y, PAL["cedar"][6])
                    elif x <= 17:
                        px(img, x, y, PAL["cedar"][5])
                    else:
                        px(img, x, y, PAL["cedar"][4])

    # 3. One crisp square ship's biscuit protruding out of the left side of the open mouth
    # Exact 90-degree square corners: TL=(7,2), TR=(15,3), BR=(14,11), BL=(6,10)
    biscuit_pts = [(7, 2), (15, 3), (14, 11), (6, 10)]
    biscuit_mask = set()
    for y in range(2, 12):
        for x in range(6, 16):
            if point_in_poly(x + 0.5001, y + 0.5001, biscuit_pts):
                # Clip bottom edge cleanly inside the front barrel rim
                front_rim_y = cy_top + 2.5 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 8.0) ** 2))
                if y <= int(round(front_rim_y)):
                    biscuit_mask.add((x, y))

    for (x, y) in biscuit_mask:
        front_rim_y = int(round(cy_top + 2.5 * math.sqrt(max(0.0, 1.0 - ((x - cx) / 8.0) ** 2))))
        if y == front_rim_y:
            # Tucked base shadow inside mouth
            px(img, x, y, PAL["yellow"][1])
        elif is_border_in_mask(biscuit_mask, x, y):
            px(img, x, y, PAL["yellow"][0])
        else:
            # Baked crispy biscuit bevel & golden face
            if y <= 3 or x <= 7:
                col = PAL["yellow"][5]
            elif x + y <= 16:
                col = PAL["yellow"][4]
            elif x >= 13 or y >= 9:
                col = PAL["orange"][4]
            else:
                col = PAL["yellow"][3]
            px(img, x, y, col)

    # Classic 2x2 hardtack docking pinholes on the square biscuit face
    for hx, hy in ((9, 5), (12, 5), (9, 8), (12, 8)):
        px(img, hx, hy, PAL["yellow"][1])
        if (hx, hy + 1) in biscuit_mask and not is_border_in_mask(biscuit_mask, hx, hy + 1):
            px(img, hx, hy + 1, PAL["yellow"][5])

    # 4. Pale wooden oval lid pushed aside onto the right rim (x=16..29, y=6..14)
    lid_cx, lid_cy = 22.4, 9.8
    lid_rx, lid_ry = 6.7, 3.3
    ang = math.radians(14.0)
    ca, sa = math.cos(ang), math.sin(ang)

    def lid_dist2(px_x, px_y, y_off=0.0):
        dx = px_x - lid_cx
        dy = (px_y - (lid_cy + y_off))
        rx_p = (dx * ca + dy * sa) / lid_rx
        ry_p = (-dx * sa + dy * ca) / lid_ry
        return rx_p * rx_p + ry_p * ry_p

    # Cast shadow from overhanging pale lid onto right barrel rim & upper right staves
    for y in range(11, 17):
        for x in range(16, 25):
            if lid_dist2(x - 0.5, y - 1.8) <= 1.05:
                darken_barrel_pixel(img, x, y)

    lid_mask = set()
    lid_top_mask = set()
    for y in range(5, 16):
        for x in range(15, 30):
            d_top = lid_dist2(x, y, 0.0)
            d_bot = lid_dist2(x, y, 1.4)
            if d_top <= 1.0 or (d_bot <= 1.0 and y >= 9):
                lid_mask.add((x, y))
            if d_top <= 1.0:
                lid_top_mask.add((x, y))

    for (x, y) in lid_mask:
        if is_border_in_mask(lid_mask, x, y):
            px(img, x, y, PAL["cream"][0])
        elif (x, y) not in lid_top_mask:
            # Front thickness of pale wooden lid
            px(img, x, y, PAL["cream"][2] if x <= 22 else PAL["cream"][1])
        else:
            # Pale top surface with subtle plank grain lines
            if (x + y) % 4 == 0:
                col = PAL["cream"][3]
            elif x <= 20 and y <= 9:
                col = PAL["cream"][6]
            elif x <= 24:
                col = PAL["cream"][5]
            else:
                col = PAL["cream"][4]
            px(img, x, y, col)

    # Small pale wooden cleat handle on top of the pushed-aside lid
    draw_line(img, 20, 8, 24, 9, PAL["cream"][6])
    draw_line(img, 20, 9, 24, 10, PAL["cream"][2])

    # 5. Two stout shoulder straps bowed out along the front of the barrel
    # Cast shadows behind the bowed-out arches onto the barrel staves
    for y in range(16, 25):
        darken_barrel_pixel(img, 10, y)
        darken_barrel_pixel(img, 11, y)
        darken_barrel_pixel(img, 17, y)
        darken_barrel_pixel(img, 22, y)
        if 18 <= y <= 23:
            darken_barrel_pixel(img, 23, y)

    # Left strap bows out to x=5..9; right strap bows out to x=18..22
    left_rows = {
        14: (8, 11),
        15: (7, 11),
        16: (6, 10),
        17: (5, 9),
        18: (5, 9),
        19: (5, 9),
        20: (5, 9),
        21: (5, 9),
        22: (5, 9),
        23: (6, 10),
        24: (6, 10),
        25: (7, 11),
        26: (8, 11),
    }
    right_rows = {
        14: (16, 19),
        15: (16, 20),
        16: (17, 21),
        17: (18, 22),
        18: (18, 22),
        19: (18, 22),
        20: (18, 22),
        21: (18, 22),
        22: (18, 22),
        23: (17, 21),
        24: (17, 21),
        25: (16, 20),
        26: (16, 19),
    }

    for strap_rows, is_left in ((left_rows, True), (right_rows, False)):
        s_mask = set()
        for sy, (x1, x2) in strap_rows.items():
            for sx in range(x1, x2 + 1):
                s_mask.add((sx, sy))

        for (sx, sy) in s_mask:
            x1, x2 = strap_rows[sy]
            if is_border_in_mask(s_mask, sx, sy):
                px(img, sx, sy, PAL["brick"][0])
            else:
                # Bowed vertical leather lighting: brightest along upper-outer crest
                if sy <= 16:
                    col = PAL["rooftile"][4]
                elif sy <= 21:
                    if sx == x1 + 1:
                        col = PAL["rooftile"][5] if is_left else PAL["rooftile"][4]
                    elif sx == x2 - 1 and not is_left:
                        col = PAL["brick"][3]
                    else:
                        col = PAL["rooftile"][4]
                elif sy <= 23:
                    col = PAL["rooftile"][3] if sx <= x1 + 2 else PAL["brick"][2]
                else:
                    col = PAL["brick"][2]
                px(img, sx, sy, col)

        # Steel anchor rivets at top & bottom hoop mounts + brass adjustment buckle mid-strap
        riv_x = 9 if is_left else 17
        px(img, riv_x, 15, PAL["steel"][5])
        px(img, riv_x, 25, PAL["steel"][4])

        bx1 = 6 if is_left else 19
        px(img, bx1, 20, PAL["yellow"][5])
        px(img, bx1 + 1, 20, PAL["yellow"][4])
        px(img, bx1 + 2, 20, PAL["yellow"][3])
        px(img, bx1, 21, PAL["yellow"][4])
        px(img, bx1 + 1, 21, PAL["brick"][1])
        px(img, bx1 + 2, 21, PAL["yellow"][2])

    return img


def draw_kettle_windshield():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    # 1. Soft opaque contact shadow following the flared 3-plate base footprint
    shadow_poly = [(2, 20), (10, 18), (21, 18), (29, 20), (24, 29), (7, 29)]
    inner_shadow_poly = [(4, 21), (10, 19), (21, 19), (27, 21), (22, 28), (9, 28)]
    for y in range(19, 30):
        for x in range(2, 30):
            if point_in_poly(x + 0.5001, y + 0.5001, inner_shadow_poly):
                px(img, x, y, PAL["asphalt"][0])
            elif point_in_poly(x + 0.5001, y + 0.5001, shadow_poly):
                px(img, x, y, PAL["asphalt"][1])

    # Dark hearth pocket & glowing coals underneath the kettle (visible through front draft notch)
    for y in range(22, 27):
        for x in range(10, 22):
            px(img, x, y, PAL["darkwood"][0])
    hline(img, 13, 18, 26, PAL["red"][2])
    hline(img, 14, 17, 26, PAL["orange"][3])
    px(img, 15, 25, PAL["orange"][4])
    px(img, 16, 26, PAL["orange"][5])

    # 2. Wide copper soup kettle sitting inside the wind plates (x=7..24, y=6..23)
    # Copper side loop handles peeking inside the flared left & right plates
    for hx, hy in ((5, 10), (5, 11), (6, 9), (6, 12), (7, 9), (7, 12)):
        px(img, hx, hy, PAL["orange"][0])
    px(img, 6, 10, PAL["orange"][4])
    px(img, 6, 11, PAL["orange"][3])

    for hx, hy in ((26, 10), (26, 11), (25, 9), (25, 12), (24, 9), (24, 12)):
        px(img, hx, hy, PAL["orange"][0])
    px(img, 25, 10, PAL["orange"][3])
    px(img, 25, 11, PAL["orange"][1])

    # Wide copper kettle belly
    k_cx = 15.5
    belly_mask = set()
    for y in range(10, 24):
        if y <= 14:
            rx = 7.6 + (y - 10) * 0.3
        elif y <= 18:
            rx = 8.8
        else:
            rx = 8.8 - (y - 18) * 1.1
        for x in range(6, 26):
            if abs(x - k_cx) <= rx:
                belly_mask.add((x, y))

    for (x, y) in belly_mask:
        if is_border_in_mask(belly_mask, x, y):
            px(img, x, y, PAL["orange"][0])
            continue
        # Hammered copper horizontal seam band around y=15
        if y == 15:
            col = PAL["orange"][4] if x <= 13 else (PAL["orange"][2] if x <= 19 else PAL["orange"][1])
        elif x <= 11 and y <= 16:
            col = PAL["orange"][5] if (9 <= x <= 10 and 13 <= y <= 14) else PAL["orange"][4]
        elif x <= 16:
            col = PAL["orange"][3]
        elif x <= 20:
            col = PAL["orange"][2]
        else:
            col = PAL["orange"][1] if x <= 22 else PAL["brick"][2]
        px(img, x, y, col)

    # Bright oval mouth of the wide copper kettle (completely visible above low front plate y=18)
    m_cx, m_cy = 15.5, 10.0
    m_rx, m_ry = 8.2, 4.1
    in_rx, in_ry = 6.3, 2.6

    mouth_mask = set()
    for y in range(6, 15):
        for x in range(7, 25):
            if ((x - m_cx) / m_rx) ** 2 + ((y - m_cy) / m_ry) ** 2 <= 1.0:
                mouth_mask.add((x, y))

    for (x, y) in mouth_mask:
        d_in = ((x - m_cx) / in_rx) ** 2 + ((y - (m_cy + 0.1)) / in_ry) ** 2
        if is_border_in_mask(mouth_mask, x, y):
            px(img, x, y, PAL["orange"][0])
        elif d_in <= 1.0:
            # Bright tinned inner rim wall above simmering soup surface
            d_soup = ((x - m_cx) / 5.9) ** 2 + ((y - (m_cy + 1.15)) / 2.2) ** 2
            if d_soup <= 1.0 and y >= 9:
                if (x, y) in ((13, 10), (14, 10)):
                    px(img, x, y, PAL["yellow"][5])
                elif (x, y) in ((17, 10), (12, 11)):
                    px(img, x, y, PAL["foliage"][4])
                elif x <= 16:
                    px(img, x, y, PAL["yellow"][4])
                else:
                    px(img, x, y, PAL["orange"][4])
            else:
                # Gleaming tinned interior wall
                if x <= 14:
                    px(img, x, y, PAL["coolwhite"][5])
                elif x <= 19:
                    px(img, x, y, PAL["coolwhite"][4])
                else:
                    px(img, x, y, PAL["coolwhite"][3])
        else:
            # Bright rolled copper lip
            if x <= 14 and y <= 11:
                col = PAL["yellow"][5]
            elif x <= 18 and y >= 12:
                col = PAL["orange"][5]
            elif x <= 19:
                col = PAL["orange"][4]
            else:
                col = PAL["orange"][3]
            px(img, x, y, col)

    # 3. Three hinged iron wind plates (taller flared left & right sides + low front plate)
    # Left taller side plate flared outward: top (1,6)->(8,12), hinge (8,12)->(9,27), base (9,27)->(3,20)
    left_plate_pts = [(1, 6), (8, 12), (9, 27), (3, 20)]
    left_mask = set()
    for y in range(6, 28):
        for x in range(1, 10):
            if point_in_poly(x + 0.5001, y + 0.5001, left_plate_pts):
                left_mask.add((x, y))

    for (x, y) in left_mask:
        if is_border_in_mask(left_mask, x, y):
            px(img, x, y, PAL["kuro"][0])
        else:
            top_edge_y = 6.0 + (x - 1.0) * (6.0 / 7.0)
            if y <= top_edge_y + 1.4:
                # 3/4 top bevel of flared left iron plate
                col = PAL["steel"][6] if x <= 4 else PAL["steel"][5]
            elif x == 3 and 11 <= y <= 18:
                # Stamped vertical stiffening rib highlight
                col = PAL["steel"][5]
            elif y <= 16:
                col = PAL["steel"][4]
            elif y <= 22:
                col = PAL["steel"][3]
            else:
                col = PAL["steel"][2]
            px(img, x, y, col)

    # Right taller side plate flared outward: top (23,12)->(30,6), base (28,20)->(22,27)
    right_plate_pts = [(23, 12), (30, 6), (28, 20), (22, 27)]
    right_mask = set()
    for y in range(6, 28):
        for x in range(22, 31):
            if point_in_poly(x + 0.5001, y + 0.5001, right_plate_pts):
                right_mask.add((x, y))

    for (x, y) in right_mask:
        if is_border_in_mask(right_mask, x, y):
            px(img, x, y, PAL["kuro"][0])
        else:
            top_edge_y = 12.0 - (x - 23.0) * (6.0 / 7.0)
            if y <= top_edge_y + 1.4:
                # 3/4 top bevel catching top light
                col = PAL["steel"][5] if x <= 26 else PAL["steel"][4]
            elif x == 27 and 11 <= y <= 18:
                col = PAL["steel"][1]
            elif y <= 16:
                col = PAL["steel"][2]
            elif y <= 22:
                col = PAL["steel"][1]
            else:
                col = PAL["kuro"][1]
            px(img, x, y, col)

    # Low front iron wind plate (y=18..27, x=8..23) with small bottom arched draft cutout
    front_plate_pts = [(8, 18), (23, 18), (22, 27), (9, 27)]
    front_mask = set()
    for y in range(18, 28):
        for x in range(8, 24):
            if point_in_poly(x + 0.5001, y + 0.5001, front_plate_pts):
                # Arched bottom draft cutout at x=14..17, y=25..27
                if (14 <= x <= 17 and y >= 26) or (15 <= x <= 16 and y == 25):
                    continue
                front_mask.add((x, y))

    for (x, y) in front_mask:
        if is_border_in_mask(front_mask, x, y):
            px(img, x, y, PAL["kuro"][0])
        else:
            if y == 19:
                # Bright top horizontal thickness edge of the low front plate
                col = PAL["steel"][5] if x <= 16 else PAL["steel"][4]
            elif y == 20:
                col = PAL["steel"][2]
            elif x <= 14:
                col = PAL["steel"][3] if y <= 24 else PAL["steel"][2]
            elif x <= 19:
                col = PAL["steel"][2]
            else:
                col = PAL["steel"][1]
            px(img, x, y, col)

    # Crisp cylindrical vertical hinge knuckles joining the low front plate to the taller side plates
    for hy in range(18, 27):
        lx = 8 if hy <= 22 else 9
        rx_h = 23 if hy <= 22 else 22
        if hy in (19, 20, 23, 24):
            px(img, lx, hy, PAL["steel"][5])
            px(img, lx + 1, hy, PAL["steel"][3])
            px(img, rx_h - 1, hy, PAL["steel"][4])
            px(img, rx_h, hy, PAL["steel"][2])
        else:
            px(img, lx, hy, PAL["kuro"][0])
            px(img, rx_h, hy, PAL["kuro"][0])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")
    pixels = img.load()
    for y in range(32):
        for x in range(32):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in locked palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Output directory required as sys.argv[1]")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-camp-watermelon-canteen": draw_watermelon_canteen(),
        "fa-camp-biscuit-barrel-pack": draw_biscuit_barrel_pack(),
        "fa-camp-kettle-windshield": draw_kettle_windshield(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()