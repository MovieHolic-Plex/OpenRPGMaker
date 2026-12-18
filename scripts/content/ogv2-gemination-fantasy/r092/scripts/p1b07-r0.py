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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def is_border_4(mask, x, y, w, h):
    if (x, y) not in mask:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or (nx, ny) not in mask:
            return True
    return False


def draw_drum_desk():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Floor contact shadow under pedestal and splayed legs
    for y in range(26, 31):
        for x in range(5, 29):
            d = ((x - 17.0) / 11.2) ** 2 + ((y - 28.2) / 2.2) ** 2
            if d <= 1.0:
                put(img, x, y, asphalt[0] if d <= 0.48 else asphalt[1])
    for sx, sy in ((7, 29), (8, 29), (16, 30), (17, 30), (18, 30), (25, 29), (26, 29)):
        put(img, sx, sy, asphalt[0])

    # 2. Turned walnut pedestal column & splayed legs with brass toe caps
    # Subtle rear splay hints
    for rx, ry in ((11, 25), (12, 25), (22, 25), (23, 25)):
        put(img, rx, ry, wood[0])
    for rx, ry in ((12, 24), (22, 24)):
        put(img, rx, ry, wood[1])

    # Central turned column
    for y in range(20, 25):
        put(img, 15, y, wood[0])
        put(img, 16, y, wood[4])
        put(img, 17, y, wood[3])
        put(img, 18, y, wood[2])
        put(img, 19, y, wood[0])
    # Turned ring collar
    collar_23 = [(14, wood[0]), (15, wood[5]), (16, wood[5]), (17, wood[4]), (18, wood[2]), (19, wood[1]), (20, wood[0])]
    collar_24 = [(14, wood[0]), (15, wood[3]), (16, wood[3]), (17, wood[2]), (18, wood[1]), (19, wood[1]), (20, wood[0])]
    for cx, col in collar_23:
        put(img, cx, 23, col)
    for cx, col in collar_24:
        put(img, cx, 24, col)

    # Left splayed leg
    left_leg = [
        (12, 25, wood[0]), (13, 25, wood[5]), (14, 25, wood[4]), (15, 25, wood[2]),
        (10, 26, wood[0]), (11, 26, wood[5]), (12, 26, wood[4]), (13, 26, wood[2]), (14, 26, wood[0]),
        (8, 27, wood[0]), (9, 27, wood[5]), (10, 27, wood[3]), (11, 27, wood[1]), (12, 27, wood[0]),
        (6, 28, yellow[0]), (7, 28, yellow[4]), (8, 28, yellow[3]), (9, 28, wood[2]), (10, 28, wood[0]),
        (6, 29, yellow[0]), (7, 29, yellow[1]), (8, 29, yellow[0]),
    ]
    # Right splayed leg
    right_leg = [
        (19, 25, wood[3]), (20, 25, wood[3]), (21, 25, wood[2]), (22, 25, wood[0]),
        (20, 26, wood[0]), (21, 26, wood[4]), (22, 26, wood[2]), (23, 26, wood[1]), (24, 26, wood[0]),
        (22, 27, wood[0]), (23, 27, wood[3]), (24, 27, wood[2]), (25, 27, wood[1]), (26, 27, wood[0]),
        (24, 28, wood[0]), (25, 28, wood[1]), (26, 28, yellow[3]), (27, 28, yellow[1]), (28, 28, yellow[0]),
        (26, 29, yellow[0]), (27, 29, yellow[1]), (28, 29, yellow[0]),
    ]
    # Front-center splayed leg
    center_leg = [
        (15, 25, wood[0]), (16, 25, wood[5]), (17, 25, wood[4]), (18, 25, wood[2]), (19, 25, wood[0]),
        (15, 26, wood[0]), (16, 26, wood[5]), (17, 26, wood[3]), (18, 26, wood[2]), (19, 26, wood[0]),
        (15, 27, wood[0]), (16, 27, wood[4]), (17, 27, wood[3]), (18, 27, wood[1]), (19, 27, wood[0]),
        (15, 28, yellow[0]), (16, 28, yellow[4]), (17, 28, yellow[3]), (18, 28, yellow[1]), (19, 28, yellow[0]),
        (16, 29, yellow[0]), (17, 29, yellow[1]), (18, 29, yellow[0]),
    ]
    for lx, ly, col in left_leg + right_leg + center_leg:
        put(img, lx, ly, col)

    # 3. Round walnut drum apron (with closed left drawer panel & right open drawer bay)
    drum_mask = set()
    drum_y_curve = {}
    for x in range(3, 32):
        dx = (x - 17.0) / 14.0
        yf = 8.4 + 5.4 * math.sqrt(max(0.0, 1.0 - dx * dx))
        drum_y_curve[x] = yf
        y0 = int(round(yf)) - 1
        y1 = int(round(yf)) + 7
        for y in range(y0, y1 + 1):
            drum_mask.add((x, y))

    for x, y in drum_mask:
        if is_border_4(drum_mask, x, y, w, h):
            put(img, x, y, wood[0])
            continue
        yf = drum_y_curve[x]
        y_bot = int(round(yf)) + 7
        if x <= 5:
            base_idx = 3
        elif x <= 11:
            base_idx = 5
        elif x <= 16:
            base_idx = 4
        elif x <= 21:
            base_idx = 3
        elif x <= 26:
            base_idx = 2
        else:
            base_idx = 1

        # Shadow directly under tabletop overhang & lower apron trim
        if y <= int(round(yf)) + 1:
            col = wood[max(1, base_idx - 2)]
        elif y == y_bot - 1:
            col = wood[max(1, base_idx - 1)]
        else:
            col = wood[base_idx]

        # Left closed drawer panel seam
        p_top = int(round(yf)) + 2
        p_bot = y_bot - 2
        if 6 <= x <= 18 and p_top <= y <= p_bot:
            if x == 6 or y == p_top:
                col = wood[2]
            elif x == 18 or y == p_bot:
                col = wood[2] if x < 14 else wood[1]
            elif y == p_top + 1 and 7 <= x <= 12:
                col = wood[6]

        # Open recessed drawer bay on right side of drum
        if 21 <= x <= 30 and p_top <= y <= p_bot:
            if y == p_bot:
                col = wood[3] if x <= 25 else wood[2]
            elif y == p_top or x == 21:
                col = darkwood[0]
            elif y == p_top + 1:
                col = darkwood[1]
            else:
                col = darkwood[2]

        put(img, x, y, col)

    # Brass pull knob on left closed drum drawer
    put(img, 11, 17, yellow[5])
    put(img, 12, 17, yellow[3])
    put(img, 11, 18, yellow[1])
    put(img, 12, 18, wood[1])

    # 4. Swung-out half-circle drawer sideways to the right (x=27..46, y=8..22)
    nx, ny = 0.985, 0.174

    def drawer_uv(px, py):
        X = float(px)
        Y = (float(py) - 12.4) / 0.36
        u = (X - 29.0) * nx + Y * ny
        v = -(X - 29.0) * ny + Y * nx
        return u, v

    top_rim_mask = set()
    cavity_mask = set()
    for y in range(7, 20):
        for x in range(26, 47):
            u, v = drawer_uv(x, y)
            if u >= 0.0 and (u / 16.2) ** 2 + (v / 11.4) ** 2 <= 1.0:
                top_rim_mask.add((x, y))
                if u >= 2.0 and ((u - 0.3) / 13.7) ** 2 + (v / 9.2) ** 2 <= 1.0:
                    cavity_mask.add((x, y))

    drawer_height = 5
    full_drawer_mask = set(top_rim_mask)
    for x, y in list(top_rim_mask):
        for dy in range(1, drawer_height + 1):
            full_drawer_mask.add((x, y + dy))

    for x, y in full_drawer_mask:
        if is_border_4(full_drawer_mask, x, y, w, h):
            put(img, x, y, wood[0])
            continue

        if (x, y) in cavity_mask:
            # Determine vertical distance from upper curved inner edge
            wall_d = 0
            for k in range(1, 5):
                if (x, y - k) not in cavity_mask:
                    wall_d = k
                    break
            if 1 <= wall_d <= 3:
                # Visible concave curved inner wall of the half-circle drawer
                if wall_d == 3 and (x, y + 1) in cavity_mask:
                    col = wood[1]
                elif x >= 39:
                    col = cedar[4] if wall_d == 1 else cedar[3]
                elif x >= 34:
                    col = cedar[3] if wall_d == 1 else cedar[2]
                else:
                    col = wood[3] if wall_d == 1 else wood[2]
            else:
                # Flat cedar-lined drawer floor
                if (x, y + 1) not in cavity_mask:
                    col = cedar[2]
                elif (x + y) % 5 == 0:
                    col = cedar[5]
                else:
                    col = cedar[4]
            put(img, x, y, col)

        elif (x, y) in top_rim_mask:
            # Top 2px walnut rim of the half-circle drawer; highlight its curved inner edge
            adj_cavity = any((x + dx, y + dy) in cavity_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            u, v = drawer_uv(x, y)
            if adj_cavity and u >= 2.0:
                # Crisp exposed curved inner edge of the drawer
                col = wood[6] if (y <= 13 or x <= 38) else wood[5]
            elif y <= 11:
                col = wood[5]
            elif x >= 42:
                col = wood[4]
            else:
                col = wood[5] if x <= 37 else wood[4]
            put(img, x, y, col)

        else:
            # Curved vertical walnut exterior side/front wall of the drawer
            if (x, y - 1) in top_rim_mask:
                col = wood[2] if x >= 41 else wood[3]
            elif x <= 33:
                col = wood[4]
            elif x <= 39:
                col = wood[3]
            elif x <= 42:
                col = wood[2]
            else:
                col = wood[1]
            put(img, x, y, col)

    # Small brass knob on curved exterior face of swung-out drawer
    put(img, 39, 18, yellow[5])
    put(img, 40, 18, yellow[3])
    put(img, 39, 19, yellow[1])

    # Cast subtle shadow from overhanging tabletop onto emerged drawer corner
    for y in range(8, 16):
        for x in range(26, 35):
            if (x, y) in full_drawer_mask and not is_border_4(full_drawer_mask, x, y, w, h):
                dt = ((x - 17.0) / 16.4) ** 2 + ((y - 8.2) / 6.8) ** 2
                if dt <= 1.0:
                    cur = img.getpixel((x, y))
                    if cur in (wood[6], wood[5], wood[4]):
                        put(img, x, y, wood[2])
                    elif cur in (cedar[5], cedar[4], cedar[3]):
                        put(img, x, y, cedar[1])

    # 5. Round walnut tabletop & inset cream leather writing surface
    top_plane_mask = set()
    for y in range(2, 14):
        for x in range(2, 33):
            if ((x - 17.0) / 15.0) ** 2 + ((y - 7.5) / 5.5) ** 2 <= 1.0:
                top_plane_mask.add((x, y))

    full_top_mask = set(top_plane_mask)
    for x, y in list(top_plane_mask):
        full_top_mask.add((x, y + 1))
        full_top_mask.add((x, y + 2))

    for x, y in full_top_mask:
        if is_border_4(full_top_mask, x, y, w, h):
            put(img, x, y, wood[0])
            continue

        if (x, y) not in top_plane_mask:
            # 2px overhanging vertical tabletop edge
            if x <= 11:
                put(img, x, y, wood[4] if (x, y - 1) in top_plane_mask else wood[3])
            elif x <= 22:
                put(img, x, y, wood[3] if (x, y - 1) in top_plane_mask else wood[2])
            else:
                put(img, x, y, wood[2] if (x, y - 1) in top_plane_mask else wood[1])
            continue

        # Top surface: walnut rim vs cream leather inset
        dl = ((x - 17.0) / 11.6) ** 2 + ((y - 7.5) / 3.9) ** 2
        if dl > 1.0:
            # Walnut bezel rim
            light = (x - 17.0) / 15.0 + (y - 7.5) / 5.5
            if light < -0.75:
                col = wood[6]
            elif light < 0.15:
                col = wood[5]
            elif light < 0.85:
                col = wood[4]
            else:
                col = wood[3]
            put(img, x, y, col)
        else:
            # Cream leather writing surface
            light = (x - 17.0) / 11.6 + (y - 7.5) / 3.9
            if dl > 0.78:
                # Recessed leather seam groove inside walnut rim
                col = cream[1] if light < 0.0 else cream[2]
            elif 0.50 < dl <= 0.62 and (x + y) % 2 == 0:
                # Subtle tooled leather oval accent
                col = cream[3] if light < 0.2 else cream[2]
            else:
                if light < -0.55:
                    col = cream[6]
                elif light < 0.25:
                    col = cream[5]
                elif light < 0.95:
                    col = cream[4]
                else:
                    col = cream[3]
            put(img, x, y, col)

    return img


def draw_satchel_hammock():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    maple = PAL["maple"]
    red = PAL["red"]
    midori = PAL["midori"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Ground contact shadows strictly under left and right trestles (air gap under hammock)
    for y in range(25, 31):
        for x in range(1, 9):
            d = ((x - 4.5) / 4.2) ** 2 + ((y - 28.0) / 2.6) ** 2
            if d <= 1.0:
                put(img, x, y, asphalt[0] if d <= 0.45 else asphalt[1])
        for x in range(23, 31):
            d = ((x - 26.5) / 4.2) ** 2 + ((y - 28.0) / 2.6) ** 2
            if d <= 1.0:
                put(img, x, y, asphalt[0] if d <= 0.45 else asphalt[1])

    # 2. Rear trestle support legs (3/4 depth behind cloth sling)
    for y in range(12, 27):
        # Left rear leg
        put(img, 5, y, wood[0])
        put(img, 6, y, wood[2] if y < 20 else wood[1])
        put(img, 7, y, wood[0])
        # Right rear leg
        put(img, 24, y, wood[0])
        put(img, 25, y, wood[1])
        put(img, 26, y, wood[0])
    put(img, 6, 26, wood[0])
    put(img, 25, 26, wood[0])

    # 3. Low wooden trestle top rails running back-to-front in 3/4 view (y=6..15)
    for y in range(6, 15):
        lx0 = 4 if y <= 8 else (3 if y <= 11 else 2)
        rx0 = 24 if y <= 8 else (25 if y <= 11 else 26)
        if y == 6:
            for dx in range(4):
                put(img, lx0 + dx, y, wood[0])
                put(img, rx0 + dx, y, wood[0])
        else:
            put(img, lx0, y, wood[0])
            put(img, lx0 + 1, y, wood[6] if y <= 9 else wood[5])
            put(img, lx0 + 2, y, wood[4])
            put(img, lx0 + 3, y, wood[0])

            put(img, rx0, y, wood[0])
            put(img, rx0 + 1, y, wood[4])
            put(img, rx0 + 2, y, wood[3])
            put(img, rx0 + 3, y, wood[0])

    # 4. Deep red cloth sling stretched between trestle rails and sagging deeply in center
    cloth_mask = set()
    y_back_map = {}
    y_belly_map = {}

    for x in range(3, 29):
        if x <= 6:
            # Wrapped cloth sleeve over left trestle bar
            yb, yf = 8, 13
            for y in range(yb, yf + 1):
                lx0 = 4 if y <= 8 else (3 if y <= 11 else 2)
                if lx0 <= x <= lx0 + 3 or x == 6:
                    cloth_mask.add((x, y))
            y_back_map[x] = 8
            y_belly_map[x] = 14
        elif x >= 25:
            # Wrapped cloth sleeve over right trestle bar
            yb, yf = 8, 13
            for y in range(yb, yf + 1):
                rx0 = 24 if y <= 8 else (25 if y <= 11 else 26)
                if rx0 <= x <= rx0 + 3 or x == 25:
                    cloth_mask.add((x, y))
            y_back_map[x] = 8
            y_belly_map[x] = 14
        else:
            u = (x - 15.5) / 9.5
            sag = max(0.0, 1.0 - u * u)
            yb = int(round(8.0 + 2.5 * sag))
            yf = int(round(13.5 + 11.6 * (1.0 - abs(u) ** 1.65)))
            y_back_map[x] = yb
            y_belly_map[x] = yf
            for y in range(yb, yf + 1):
                cloth_mask.add((x, y))

    for x, y in cloth_mask:
        if is_border_4(cloth_mask, x, y, w, h):
            put(img, x, y, maple[0])
            continue

        # Left and right rail wrap sleeves
        if x <= 5:
            put(img, x, y, red[3] if x <= 4 and y <= 10 else maple[4])
            continue
        if x >= 26:
            put(img, x, y, maple[3] if x == 26 and y <= 10 else maple[2])
            continue

        yb = y_back_map[x]
        yf = y_belly_map[x]
        span = max(1, yf - yb)
        t = (y - yb) / float(span)

        # Diagonal tension pleats & top-left lighting across sagging cloth hammock
        pleat1 = abs(t - 0.36) < 0.09
        pleat2 = abs(t - 0.68) < 0.09
        crease1 = 0.36 <= t < 0.46
        crease2 = 0.68 <= t < 0.78

        if y >= yf - 1:
            col = maple[1]
        elif x <= 14:
            if pleat1 or (t < 0.25 and x <= 10):
                col = red[3]
            elif crease1 or crease2:
                col = maple[2]
            elif pleat2:
                col = maple[4]
            else:
                col = maple[3]
        else:
            if crease1 or crease2 or x >= 23:
                col = maple[1]
            elif pleat1:
                col = maple[3]
            else:
                col = maple[2]
        put(img, x, y, col)

    # Seam lines where cloth wraps grip the trestle rails
    for x in (3, 4, 5):
        if (x, 8) in cloth_mask:
            put(img, x, 8, maple[0])
    for x in (26, 27, 28):
        if (x, 8) in cloth_mask:
            put(img, x, 8, maple[0])

    # 5. Front end-grain blocks & splayed A-frame legs of both low wooden trestles
    # Left front rail block (x=2..5, y=14..16)
    for x in range(2, 6):
        for y in range(14, 17):
            if x in (2, 5) or y in (14, 16):
                put(img, x, y, wood[0])
            else:
                put(img, x, y, wood[4] if x == 3 else wood[3])
    # Right front rail block (x=26..29, y=14..16)
    for x in range(26, 30):
        for y in range(14, 17):
            if x in (26, 29) or y in (14, 16):
                put(img, x, y, wood[0])
            else:
                put(img, x, y, wood[3] if x == 27 else wood[2])

    # Front A-frame legs & horizontal crossbars (y=17..29)
    for y in range(17, 30):
        # Left outer leg (slants left) & left inner leg (slants right)
        lox = 2 if y <= 21 else 1
        lix = 4 if y <= 21 else 5
        if y == 29:
            put(img, lox, y, wood[0])
            put(img, lox + 1, y, wood[0])
            put(img, lix, y, wood[0])
            put(img, lix + 1, y, wood[0])
        else:
            put(img, lox, y, wood[0])
            put(img, lox + 1, y, wood[5] if y <= 23 else wood[4])
            put(img, lox + 2, y, wood[0])

            put(img, lix, y, wood[0])
            put(img, lix + 1, y, wood[4] if y <= 23 else wood[3])
            put(img, lix + 2, y, wood[0])

        # Right inner leg (slants left) & right outer leg (slants right)
        rix = 25 if y <= 21 else 24
        rox = 27 if y <= 21 else 28
        if y == 29:
            put(img, rix + 1, y, wood[0])
            put(img, rix + 2, y, wood[0])
            put(img, rox + 1, y, wood[0])
            put(img, rox + 2, y, wood[0])
        else:
            put(img, rix, y, wood[0])
            put(img, rix + 1, y, wood[3] if y <= 23 else wood[2])
            put(img, rix + 2, y, wood[0])

            put(img, rox, y, wood[0])
            put(img, rox + 1, y, wood[2] if y <= 23 else wood[1])
            put(img, rox + 2, y, wood[0])

    # Crossbar stretchers on front A-frames (y=22..24)
    for x in range(2, 6):
        put(img, x, 22, wood[0])
        put(img, x, 23, wood[4])
        put(img, x, 24, wood[0])
    for x in range(26, 30):
        put(img, x, 22, wood[0])
        put(img, x, 23, wood[3])
        put(img, x, 24, wood[0])

    # 6. Single wide book resting in the sag with cream page edges facing forward (x=8..23, y=10..20)
    # Subtle contact shadow from heavy book onto sagging red cloth directly below (y=21)
    for x in range(9, 23):
        if (x, 21) in cloth_mask and not is_border_4(cloth_mask, x, 21, w, h):
            put(img, x, 21, maple[1])

    # Back spine outline & rounded top cover plane (3/4 perspective foreshortening)
    for x in range(9, 23):
        put(img, x, 10, midori[0])
    put(img, 8, 11, midori[0])
    put(img, 23, 11, midori[0])
    for x in range(9, 23):
        if x in (11, 20):
            put(img, x, 11, yellow[3])
        else:
            put(img, x, 11, midori[5] if x <= 15 else midori[4])

    for y in range(12, 15):
        put(img, 8, y, midori[0])
        put(img, 23, y, midori[0])
        for x in range(9, 23):
            if x <= 13:
                col = midori[4]
            elif x <= 18:
                col = midori[3]
            else:
                col = midori[2]
            put(img, x, y, col)

    # Embossed gold center emblem & brass corner bindings on top cover
    put(img, 15, 12, yellow[4])
    put(img, 16, 12, yellow[3])
    put(img, 15, 13, yellow[3])
    put(img, 16, 13, yellow[2])
    put(img, 9, 14, yellow[4])
    put(img, 10, 14, yellow[3])
    put(img, 21, 14, yellow[3])
    put(img, 22, 14, yellow[2])

    # Top cover overhanging front edge (y=15)
    put(img, 8, 15, midori[0])
    put(img, 9, 15, yellow[2])
    for x in range(10, 22):
        put(img, x, 15, midori[2] if x <= 16 else midori[1])
    put(img, 22, 15, yellow[1])
    put(img, 23, 15, midori[0])

    # Thick block of cream page edges facing forward (x=8..23, y=16..19)
    for y in range(16, 20):
        put(img, 8, y, cream[0])
        put(img, 23, y, cream[0])
        for x in range(9, 23):
            if y == 16:
                col = cream[4] if x <= 14 else (cream[3] if x <= 19 else cream[2])
            elif y == 17:
                if x == 14 or x == 19:
                    col = cream[4]
                elif x <= 13:
                    col = cream[6]
                elif x <= 18:
                    col = cream[5]
                else:
                    col = cream[4]
            elif y == 18:
                if x <= 11:
                    col = cream[5]
                elif x <= 17:
                    col = cream[4]
                elif x <= 20:
                    col = cream[3]
                else:
                    col = cream[2]
            else:
                if x <= 13:
                    col = cream[6]
                elif x <= 18:
                    col = cream[5]
                else:
                    col = cream[3]
            put(img, x, y, col)

    # Bottom hardcover board resting inside the sagging sling (y=20)
    put(img, 8, 20, midori[0])
    for x in range(9, 23):
        put(img, x, 20, midori[2] if x <= 16 else midori[1])
    put(img, 23, 20, midori[0])

    return img


def draw_scalloped_folio():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    navy = PAL["navy"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    red = PAL["red"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Floor contact shadow under open folio boards and central spine
    for y in range(25, 28):
        for x in range(2, 30):
            if y == 27 and (x <= 3 or x >= 28):
                continue
            put(img, x, y, asphalt[0] if (y == 25 or 6 <= x <= 25) else asphalt[1])
    for x in range(12, 20):
        put(img, x, 28, asphalt[0] if 13 <= x <= 18 else asphalt[1])
    for x in range(14, 18):
        put(img, x, 29, asphalt[1])

    # 2. Sturdy dark blue hardcover boards & back dark blue spine head
    board_mask = set()
    for y in range(7, 26):
        for x in range(1, 31):
            if y == 7 and (x <= 2 or x >= 29):
                continue
            if y == 25 and (x <= 2 or x >= 29):
                continue
            board_mask.add((x, y))

    # Back dark blue spine head (x=13..18, y=2..7)
    for y in range(2, 8):
        for x in range(13, 19):
            if y == 2 and (x == 13 or x == 18):
                continue
            board_mask.add((x, y))

    for x, y in board_mask:
        if is_border_4(board_mask, x, y, w, h):
            put(img, x, y, navy[0])
            continue
        if y <= 6 and 13 <= x <= 18:
            # Spine head shading & gold headband
            if y == 4:
                put(img, x, y, yellow[4] if x <= 15 else yellow[2])
            else:
                put(img, x, y, navy[5] if x == 14 else (navy[4] if x == 15 else (navy[3] if x == 16 else navy[2])))
        elif y >= 22:
            # Front thickness of dark blue hardcover boards
            if x <= 12:
                put(img, x, y, navy[3] if y <= 23 else navy[2])
            else:
                put(img, x, y, navy[2] if y <= 23 else navy[1])
        else:
            put(img, x, y, navy[3] if x <= 15 else navy[2])

    # 3. Scalloped cream pages (top open spread + 5px fluted scalloped front page block)
    # Wave profiles for left page (x=3..15) and mirrored right page (x=16..28)
    y_top = {
        3: 6, 4: 4, 5: 4, 6: 5, 7: 6, 8: 4, 9: 4, 10: 5, 11: 6, 12: 4, 13: 4, 14: 5, 15: 6,
        16: 6, 17: 5, 18: 4, 19: 4, 20: 6, 21: 5, 22: 4, 23: 4, 24: 6, 25: 5, 26: 4, 27: 4, 28: 6,
    }
    y_front = {
        3: 16, 4: 18, 5: 18, 6: 17, 7: 16, 8: 18, 9: 18, 10: 17, 11: 16, 12: 18, 13: 18, 14: 17, 15: 16,
        16: 16, 17: 17, 18: 18, 19: 18, 20: 16, 21: 17, 22: 18, 23: 18, 24: 16, 25: 17, 26: 18, 27: 18, 28: 16,
    }
    side_bulge_ys = {7, 8, 10, 11, 12, 14, 15}

    spread_mask = set()
    for x in range(3, 29):
        for y in range(y_top[x], y_front[x] + 1):
            spread_mask.add((x, y))
    for y in side_bulge_ys:
        spread_mask.add((2, y))
        spread_mask.add((29, y))

    page_depth = 5
    full_page_mask = set(spread_mask)
    for x, y in list(spread_mask):
        for dy in range(1, page_depth + 1):
            full_page_mask.add((x, y + dy))

    for x, y in full_page_mask:
        if is_border_4(full_page_mask, x, y, w, h):
            put(img, x, y, cream[0])
            continue

        if (x, y) in spread_mask:
            # Open double-page cream spread with 3D arched book curvature
            if x in (15, 16):
                col = cream[2] if x == 15 else cream[1]
            elif x <= 14:
                if 5 <= x <= 10:
                    col = cream[6]
                elif x in (11, 12, 4):
                    col = cream[5]
                elif x == 13:
                    col = cream[4]
                else:
                    col = cream[3]
            else:
                if 19 <= x <= 22 and y <= 11:
                    col = cream[6]
                elif 18 <= x <= 24:
                    col = cream[5]
                elif x == 17:
                    col = cream[3]
                else:
                    col = cream[4]
            # Crisp bright lip along front scalloped edge peaks
            if x in y_front and y == y_front[x] and y == 18:
                col = cream[6] if x <= 14 else cream[5]
            put(img, x, y, col)
        else:
            # Vertical fluted scalloped front page block
            if x in (2, 29):
                col = cream[4] if x == 2 else cream[2]
            else:
                yf = y_front.get(x, 16)
                stripe = (y - yf) % 2
                if x in (7, 11, 20, 24, 3, 28):
                    # Deep scallop notch flute valleys
                    col = cream[2] if stripe == 0 else cream[1]
                elif x in (4, 8, 12, 18, 22, 26):
                    # Left-lit scallop lobe ridges
                    col = cream[5] if stripe == 0 else cream[4]
                elif x in (5, 9, 13, 19, 23, 27):
                    col = cream[4] if stripe == 0 else cream[3]
                else:
                    col = cream[3] if stripe == 0 else cream[2]
            put(img, x, y, col)

    # Dark blue stitched spine binding peek at top & bottom of inner gutter
    for gy in (6, 16, 17):
        put(img, 15, gy, navy[3])
        put(img, 16, gy, navy[2])

    # 4. Prominent front dark blue spine tail & binding (x=13..18, y=17..28)
    spine_mask = set()
    for y in range(17, 29):
        for x in range(13, 19):
            if y == 17 and x in (13, 18):
                continue
            if y == 28 and x in (13, 18):
                continue
            spine_mask.add((x, y))

    for x, y in spine_mask:
        if is_border_4(spine_mask, x, y, w, h):
            put(img, x, y, navy[0])
            continue
        if y in (20, 24):
            # Raised gold-trimmed binding ribs across dark blue spine
            if x == 14:
                col = yellow[4]
            elif x == 15:
                col = yellow[3]
            elif x == 16:
                col = yellow[2]
            else:
                col = navy[2]
        elif y in (21, 25):
            col = navy[2] if x <= 15 else navy[1]
        else:
            if x == 14:
                col = navy[5]
            elif x == 15:
                col = blue[3]
            elif x == 16:
                col = navy[3]
            else:
                col = navy[2]
        put(img, x, y, col)

    # 5. Broad coral shell illustration spanning across both pages of the cream spread (x=6..25, y=7..15)
    shell_mask = set()
    shell_meta = {}
    for y in range(7, 16):
        for x in range(6, 26):
            if (x, y) not in spread_mask or is_border_4(full_page_mask, x, y, w, h):
                continue
            dx = x - 15.5
            dy = 15.3 - y
            if dy <= 0.1:
                continue
            # Broad fan shell body with 5 bold radiating scallop ribs + center crease dip
            theta = math.atan2(dx * 0.70, dy)
            r = math.hypot(dx * 0.68, dy)
            rib_wave = math.cos(theta * 8.2)
            crease_dip = 0.75 if abs(dx) < 1.1 else 0.0
            r_max = 7.7 + 0.58 * rib_wave - crease_dip
            if abs(theta) <= 1.12 and r <= r_max:
                shell_mask.add((x, y))
                shell_meta[(x, y)] = (theta, r, r_max, rib_wave, math.sin(theta * 8.2))

    # Hinge umbo & auricle "shell ears" at bottom center (y=14..15, x=11..20)
    for x in range(11, 21):
        if (x, 14) in spread_mask:
            shell_mask.add((x, 14))
    for x in range(12, 20):
        if (x, 15) in spread_mask:
            shell_mask.add((x, 15))

    for x, y in shell_mask:
        in_gutter = x in (15, 16)
        # Illustration contour on outer shell boundary
        is_edge = any((x + dx, y + dy) not in shell_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))

        if y >= 14 and (x <= 12 or x >= 19 or y == 15):
            # Shell hinge ears & umbo base
            if is_edge and (y == 15 or x in (11, 20)):
                idx = 2
            elif x <= 15:
                idx = 4
            else:
                idx = 3
        elif is_edge:
            # Crisp warm dark-coral ink contour (slightly lighter on upper-left lit crests)
            idx = 3 if (y <= 9 and x <= 14 and not in_gutter) else 2
        else:
            theta, r, r_max, rib_wave, rib_slope = shell_meta.get((x, y), (0.0, 3.0, 7.5, 0.5, 0.0))
            if rib_wave < -0.52 and r > 2.0:
                # Radiating rib groove rays
                idx = 2
            else:
                # Broad raised coral shell ribs with top-left light & growth-ring sheen
                if rib_slope < 0.15 and x <= 21:
                    idx = 5 if (3.6 <= r <= 5.6 or x <= 14) else 4
                else:
                    idx = 4 if (x <= 18 and 3.8 <= r <= 5.4) else 3

        # Darken 1 step down the central book gutter so the illustration bends into the crease
        if in_gutter:
            idx = max(1, idx - 1)
        put(img, x, y, red[idx])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in VALID_RGB:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-drum-desk", (48, 32), draw_drum_desk()),
        ("fa-library-satchel-hammock", (32, 32), draw_satchel_hammock()),
        ("fa-library-scalloped-folio", (32, 32), draw_scalloped_folio()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()