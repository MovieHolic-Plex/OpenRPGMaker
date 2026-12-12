import math
import os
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


ALLOWED_RGB = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


def c(ramp_name, idx):
    return hex_to_rgba(PALETTE[ramp_name][idx], 255)


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def point_in_poly(px, py, poly):
    inside = False
    n = len(poly)
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / (yj - yi) + xi):
            inside = not inside
        j = i
    return inside


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-snowshoe-pie-server (48x32)
# ---------------------------------------------------------------------------
def draw_snowshoe_pie_server():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadows under the four short legs and low table span
    leg_shadows = [
        (4, 22, 8, 24),    # back-left leg shadow
        (33, 21, 37, 23),  # back-right leg shadow
        (10, 27, 15, 29),  # front-left leg shadow
        (27, 26, 32, 28),  # front-right leg shadow
    ]
    for x0, y0, x1, y1 in leg_shadows:
        draw.rectangle([x0, y0, x1, y1], fill=c("pavement", 0))
    for x in range(11, 31):
        put(img, x, 28 if x < 21 else 27, c("pavement", 1))
    put(img, 12, 28, c("ink", 0))
    put(img, 13, 28, c("ink", 0))
    put(img, 29, 27, c("ink", 0))
    put(img, 30, 27, c("ink", 0))

    # 2. Back legs (drawn behind the snowshoe frame)
    def draw_leg(x0, y0, leg_w, leg_h, is_back=False):
        for dy in range(leg_h):
            y = y0 + dy
            for dx in range(leg_w):
                x = x0 + dx
                is_edge = (dx == 0 or dx == leg_w - 1 or dy == leg_h - 1)
                if is_edge:
                    put(img, x, y, c("wood", 0))
                elif is_back:
                    put(img, x, y, c("wood", 2 if dx == 1 else 1))
                else:
                    if dy == 0:
                        put(img, x, y, c("wood", 2))
                    elif dx == 1:
                        put(img, x, y, c("cedar", 4 if dy < leg_h - 2 else 3))
                    else:
                        put(img, x, y, c("wood", 3 if dy < leg_h - 2 else 2))

    # Back-left and back-right short legs
    draw_leg(5, 17, 3, 7, is_back=True)
    draw_leg(34, 16, 3, 7, is_back=True)

    # 3. Snowshoe table top plane & 3/4 steam-bent ash frame
    cy = 12.0

    def snowshoe_half_h(x):
        if x < 2 or x > 45:
            return -1.0
        if x <= 16:
            t = (16.0 - x) / 14.4
            return 6.4 * math.sqrt(max(0.0, 1.0 - t * t))
        if x <= 42:
            u = (x - 16.0) / 26.5
            return 6.4 * (1.0 - (u ** 1.45)) + 0.5
        return 0.55  # bound tail tip x=43..45

    y_top_map = {}
    y_bot_map = {}
    for x in range(2, 46):
        hh = snowshoe_half_h(x)
        if hh >= 0:
            y_top_map[x] = int(round(cy - hh))
            y_bot_map[x] = int(round(cy + hh))

    # Fill interior lattice and inner back-rail drop first
    for x in range(3, 43):
        yt = y_top_map[x]
        yb = y_bot_map[x]
        if yb - yt >= 3:
            # Inner vertical thickness of far wooden rail
            put(img, x, yt + 1, c("wood", 2 if x < 28 else 1))
            if yb - yt >= 5:
                put(img, x, yt + 2, c("wood", 0))
            # Woven rawhide snowshoe lattice
            for y in range(yt + 2, yb):
                if x in (7, 8, 27, 28):
                    # Mortised wooden crossbars
                    if y == yt + 2:
                        put(img, x, y, c("cedar", 4 if x in (7, 27) else 3))
                    elif y == yb - 1:
                        put(img, x, y, c("wood", 1))
                    else:
                        put(img, x, y, c("cedar", 3 if x in (7, 27) else 2))
                else:
                    d1 = (x + y) % 3 == 0
                    d2 = (x - y) % 3 == 0
                    if d1 and d2:
                        put(img, x, y, c("cream", 5))
                    elif d1:
                        put(img, x, y, c("straw", 4 if y < cy + 2 else 3))
                    elif d2:
                        put(img, x, y, c("straw", 3 if x < 32 else 2))
                    else:
                        put(img, x, y, c("straw", 0))

    # Draw outer bent-wood snowshoe rails and 3px front 3/4 thickness
    front_depth = 3
    for x in range(2, 46):
        yt = y_top_map[x]
        yb = y_bot_map[x]
        prev_yt = y_top_map.get(x - 1, yt)
        next_yt = y_top_map.get(x + 1, yt)
        prev_yb = y_bot_map.get(x - 1, yb)
        next_yb = y_bot_map.get(x + 1, yb)

        # Left nose and bound right tail solid wood fill
        if x <= 3 or x >= 41:
            for y in range(yt, yb + 1):
                if y == yt or x == 2:
                    put(img, x, y, c("wood", 0))
                elif x >= 44 and (y == yt or x == 45):
                    put(img, x, y, c("wood", 0))
                else:
                    put(img, x, y, c("cedar", 4 if x < 10 else 3))

        # Far/top wooden rim (2px wide: outer dark outline + lit top wood)
        top_span = max(yt + 1, prev_yt, next_yt)
        for y in range(yt, top_span + 1):
            put(img, x, y, c("wood", 0) if y == yt else c("cedar", 5 if x < 24 else 4))
        if yb - yt >= 3:
            is_wrap = (x in (10, 11, 22, 23, 31, 32, 37, 38))
            rim_col = c("straw", 5) if is_wrap else c("cedar", 5 if x < 22 else 4)
            put(img, x, yt + 1, rim_col)

        # Near/bottom wooden rim top face
        bot_start = min(yb - 1, prev_yb, next_yb)
        for y in range(max(yt + 1, bot_start), yb + 1):
            is_wrap = (x in (6, 12, 19, 26, 31, 36, 40))
            if is_wrap:
                put(img, x, y, c("straw", 4 if y < yb else 3))
            else:
                put(img, x, y, c("cedar", 4 if x < 26 else 3))

        # 3/4 vertical front face of the bent-ash frame
        d_here = 2 if x >= 43 else front_depth
        for d in range(1, d_here + 1):
            yf = yb + d
            is_wrap = (x in (6, 12, 19, 26, 31, 36, 40))
            if d == d_here or x == 2 or x == 45:
                put(img, x, yf, c("wood", 0))
            elif is_wrap:
                put(img, x, yf, c("straw", 2 if d == 1 else 1))
            else:
                if x < 18:
                    put(img, x, yf, c("cedar", 3 if d == 1 else 2))
                elif x < 34:
                    put(img, x, yf, c("wood", 4 if d == 1 else 3))
                else:
                    put(img, x, yf, c("wood", 3 if d == 1 else 2))

    # 4. Front short legs (attached cleanly under the front rail)
    draw_leg(11, 21, 4, 7, is_back=False)
    draw_leg(28, 19, 4, 8, is_back=False)

    # 5. Round cranberry pie with one wedge missing (on the wide left-center deck)
    pcx, pcy = 16.0, 10.0
    prx, pry = 8.2, 5.4

    # Soft shadow of pie dish on the snowshoe deck
    for y in range(8, 19):
        for x in range(8, 26):
            nx = (x - (pcx + 0.8)) / (prx + 0.4)
            ny = (y - (pcy + 1.8)) / (pry + 0.5)
            if nx * nx + ny * ny <= 1.0:
                r, g, b, a = img.getpixel((x, y))
                if a == 255 and (r, g, b) != c("wood", 0)[:3]:
                    put(img, x, y, c("wood", 1))

    def in_missing_wedge(x, y):
        dx = x - pcx
        dy = y - pcy
        if dx <= 0.2 or dy < -0.2:
            return False
        ang = math.degrees(math.atan2(dy / pry, dx / prx))
        return 4.0 <= ang <= 68.0

    # Silver pie dish front rim & base (including exposed pan floor inside the missing wedge)
    pan_depth = 2
    for y in range(4, 19):
        for x in range(7, 26):
            # Pan floor at y_pan = y - pan_depth
            nx_b = (x - pcx) / (prx - 0.3)
            ny_b = ((y - pan_depth) - pcy) / (pry - 0.3)
            dist_b = nx_b * nx_b + ny_b * ny_b

            # Outer pie top footprint at (x, y)
            nx_t = (x - pcx) / prx
            ny_t = (y - pcy) / pry
            dist_t = nx_t * nx_t + ny_t * ny_t

            # Check front vertical wall of silver pie pan outside missing wedge
            in_upper = False
            for d in range(1, pan_depth + 1):
                nx_u = (x - pcx) / (prx - 0.2)
                ny_u = ((y - d) - pcy) / (pry - 0.2)
                if nx_u * nx_u + ny_u * ny_u <= 1.0 and not in_missing_wedge(x, y - d):
                    in_upper = True
                    break

            if dist_t > 1.0 and in_upper:
                # Exterior front wall of the pie tin
                nx_n = (x - pcx) / (prx - 0.2)
                ny_n = ((y - pan_depth) - pcy) / (pry - 0.2)
                is_bot_outline = (nx_n * nx_n + ((y + 1 - pan_depth - pcy) / (pry - 0.2)) ** 2 > 1.0)
                if is_bot_outline:
                    put(img, x, y, c("steel", 0))
                elif x < pcx - 2:
                    put(img, x, y, c("steel", 5))
                elif x < pcx + 2:
                    put(img, x, y, c("steel", 4))
                else:
                    put(img, x, y, c("steel", 2))
            elif dist_b <= 1.0 and in_missing_wedge(x, y - pan_depth):
                # Exposed interior floor of pie tin in the missing wedge
                is_rim = (nx_b * nx_b + (((y + 1 - pan_depth) - pcy) / (pry - 0.3)) ** 2 > 1.0) or (
                    (((x + 1) - pcx) / (prx - 0.3)) ** 2 + ny_b * ny_b > 1.0
                )
                if is_rim:
                    put(img, x, y, c("steel", 0))
                elif (x + y) % 5 == 0 and x < 21:
                    # Tiny smear of cranberry juice on empty tin slice
                    put(img, x, y, c("maple", 2))
                else:
                    put(img, x, y, c("steel", 4 if (x - y) < 8 else 3))

    # Exposed vertical 3D cut wall of cranberry filling & pastry crust along the cut edge
    cut_height = 2
    for y in range(4, 18):
        for x in range(8, 25):
            nx = (x - pcx) / prx
            ny = (y - pcy) / pry
            if nx * nx + ny * ny <= 1.0 and not in_missing_wedge(x, y):
                continue
            # Check if (x, y - d) was intact pie right above this cut face
            for d in range(1, cut_height + 1):
                yu = y - d
                nxu = (x - pcx) / prx
                nyu = (yu - pcy) / pry
                du = nxu * nxu + nyu * nyu
                if du <= 1.0 and not in_missing_wedge(x, yu):
                    if du >= 0.62:
                        # Cut cross-section of golden baked crust
                        put(img, x, y, c("cedar", 4 if d == 1 else 3))
                    else:
                        # Juicy ruby cranberry filling cross-section
                        put(img, x, y, c("maple", 2 if (x + d) % 2 == 0 else 1))
                    break

    # Intact top surface of the cranberry pie (crimped crust + glossy cranberry filling)
    berry_highlights = {(12, 8), (15, 7), (14, 10), (18, 8), (11, 11), (15, 12)}
    berry_bumps = {
        (12, 9), (13, 8), (15, 8), (16, 7), (14, 11), (13, 10),
        (18, 9), (19, 8), (11, 12), (12, 11), (15, 13), (16, 12), (20, 9),
    }
    for y in range(4, 17):
        for x in range(7, 26):
            nx = (x - pcx) / prx
            ny = (y - pcy) / pry
            dist = nx * nx + ny * ny
            if dist <= 1.0 and not in_missing_wedge(x, y):
                # Check outer boundary for crust dark outline
                is_outer = False
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                    nnx = (x + ox - pcx) / prx
                    nny = (y + oy - pcy) / pry
                    if nnx * nnx + nny * nny > 1.0:
                        is_outer = True
                        break
                # Check cut-edge boundary
                is_cut_rim = in_missing_wedge(x + 1, y) or in_missing_wedge(x, y + 1) or in_missing_wedge(x - 1, y + 1)

                if is_outer:
                    put(img, x, y, c("floorwood", 0))
                elif dist >= 0.60:
                    # Crimped golden pastry crust ring
                    scallop = ((x + y) % 2 == 0)
                    if nx + ny < -0.45:
                        put(img, x, y, c("cream", 5 if scallop else 4))
                    elif nx + ny < 0.35:
                        put(img, x, y, c("cedar", 5 if scallop else 4))
                    else:
                        put(img, x, y, c("floorwood", 4 if scallop else 3))
                else:
                    # Glossy deep cranberry filling
                    if is_cut_rim:
                        put(img, x, y, c("maple", 3))
                    elif (x, y) in berry_highlights:
                        put(img, x, y, c("pink", 4))
                    elif (x, y) in berry_bumps:
                        put(img, x, y, c("red", 3 if (x + y) % 2 == 0 else 4))
                    elif (x * 3 + y * 5) % 4 == 0:
                        put(img, x, y, c("maple", 1))
                    elif nx + ny < 0.0:
                        put(img, x, y, c("maple", 4))
                    else:
                        put(img, x, y, c("maple", 2))

    return img


# ---------------------------------------------------------------------------
# Sprite 2: fa-frozen-bubble-cluster (32x16)
# ---------------------------------------------------------------------------
def draw_frozen_bubble_cluster():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Soft icy contact shadow on the snow ground plane
    for x in range(3, 29):
        put(img, x, 14, c("tile", 1 if 6 <= x <= 25 else 2))
    for x in range(5, 19):
        put(img, x, 15, c("tile", 0 if 7 <= x <= 16 else 1))

    # Helper to draw one 3/4 transparent frozen soap dome with frost along its elliptical base
    def render_bubble(cx, cy_center, rx, ry_top, ry_base, frost_band_h, is_main=False):
        # Collect pixels belonging to this dome (arch top + 3/4 elliptical snow base)
        dome_pixels = set()
        for x in range(int(math.floor(cx - rx - 1)), int(math.ceil(cx + rx + 2))):
            dx = (x - cx) / rx
            if abs(dx) <= 1.0:
                span = math.sqrt(max(0.0, 1.0 - dx * dx))
                y_top = int(round(cy_center - ry_top * span))
                y_bot = int(round(cy_center + ry_base * span))
                for y in range(y_top, y_bot + 1):
                    dome_pixels.add((x, y))

        for (x, y) in sorted(dome_pixels):
            dx = (x - cx) / rx
            span = math.sqrt(max(0.0, 1.0 - min(1.0, dx * dx)))
            y_top = int(round(cy_center - ry_top * span))
            y_bot = int(round(cy_center + ry_base * span))

            is_edge = any(
                (x + ox, y + oy) not in dome_pixels
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )

            # Feathery frost spikes rising irregularly from the opaque white base
            spike = 0
            ix = int(round(x - cx))
            if ix % 3 == 0:
                spike = 2 if (ix % 2 == 0) else 1
            elif abs(dx) > 0.72:
                spike = 1

            in_frost_base = (y >= y_bot - frost_band_h)
            in_frost_spike = (y >= y_bot - frost_band_h - spike) and not is_edge

            if is_edge:
                if y >= y_bot - frost_band_h:
                    # Opaque frost base outline uses dark coolwhite ramp[0]
                    put(img, x, y, c("coolwhite", 0))
                else:
                    # Transparent glass dome outline uses dark glass ramp[0]
                    put(img, x, y, c("glass", 0))
                continue

            if in_frost_base:
                # Opaque white crystalline frost collar curving in 3/4 along the base
                depth_from_bot = y_bot - y
                if dx < -0.25 and depth_from_bot >= 1:
                    put(img, x, y, c("white", 6))
                elif dx < 0.25 and depth_from_bot >= 2:
                    put(img, x, y, c("white", 5))
                elif dx < 0.35 and depth_from_bot >= 1:
                    put(img, x, y, c("coolwhite", 5))
                elif dx < 0.65:
                    put(img, x, y, c("coolwhite", 4 if depth_from_bot >= 2 else 3))
                else:
                    put(img, x, y, c("coolwhite", 2))
            elif in_frost_spike:
                # Delicate ice crystal feathers creeping onto the transparent dome
                put(img, x, y, c("white", 6) if dx < 0.1 else c("coolwhite", 4))
            else:
                # Transparent frozen bubble interior (Fresnel rim + dark deep core + back rim refraction)
                ny = (y - cy_center) / max(1.0, ry_top)
                r2 = dx * dx + ny * ny

                # Faint back snow rim visible THROUGH the transparent dome in 3/4 view
                y_back_rim = int(round(cy_center - 0.32 * ry_top * span + 0.5))
                if is_main and y == y_back_rim and abs(dx) < 0.72:
                    put(img, x, y, c("tile", 4) if dx < 0 else c("glass", 3))
                elif r2 > 0.68:
                    # Bright icy Fresnel inner rim glow
                    if dx + ny < -0.35:
                        put(img, x, y, c("glass", 6))
                    elif dx < 0.35:
                        put(img, x, y, c("glass", 5))
                    else:
                        put(img, x, y, c("glass", 4))
                elif r2 > 0.40:
                    # Mid glass transition with a subtle hint of frozen soap-film sheen
                    if is_main and (int(x), int(y)) in ((19, 5), (20, 6)):
                        put(img, x, y, c("teal", 4))
                    elif is_main and (int(x), int(y)) == (11, 7):
                        put(img, x, y, c("blue", 4))
                    else:
                        put(img, x, y, c("glass", 3 if dx < 0.2 else 2))
                else:
                    # Deep dark translucent core
                    put(img, x, y, c("glass", 1 if ny < -0.1 else 2))

    # Render back-right lobe, large central dome, then front-left lobe for 3/4 depth
    render_bubble(cx=24.2, cy_center=9.5, rx=5.2, ry_top=4.6, ry_base=2.5, frost_band_h=2, is_main=False)
    render_bubble(cx=15.5, cy_center=8.4, rx=7.8, ry_top=7.4, ry_base=4.2, frost_band_h=2, is_main=True)
    render_bubble(cx=6.8, cy_center=10.0, rx=5.2, ry_top=4.8, ry_base=3.0, frost_band_h=2, is_main=False)

    # Soften internal lobe-to-lobe membrane seams so they read as fused glassy soap bubbles
    # Right membrane seam (between main dome and right lobe)
    for y in range(6, 11):
        put(img, 22, y, c("glass", 4 if y < 9 else 5))
    put(img, 22, 11, c("coolwhite", 4))
    put(img, 23, 11, c("white", 5))

    # Left membrane seam (front-left lobe nested against main dome)
    for y in range(6, 11):
        put(img, 11, y, c("glass", 3 if y < 9 else 4))
        if y in (7, 8, 9):
            put(img, 10, y, c("glass", 5))
    put(img, 11, 11, c("coolwhite", 4))
    put(img, 11, 12, c("white", 5))
    put(img, 12, 12, c("coolwhite", 3))

    # Sharp top-left curved specular window reflections & crystalline sparkles
    # Main large transparent dome specular
    for px, py in ((11, 3), (12, 2), (13, 2), (10, 4)):
        put(img, px, py, c("white", 6))
    for px, py in ((14, 2), (11, 4), (10, 5), (12, 3)):
        put(img, px, py, c("glass", 6))
    # Main dome frost fern detail rising from base
    put(img, 14, 9, c("white", 5))
    put(img, 13, 8, c("glass", 6))
    put(img, 17, 9, c("coolwhite", 4))
    put(img, 18, 8, c("glass", 5))

    # Left smaller lobe specular
    put(img, 4, 7, c("white", 6))
    put(img, 5, 6, c("white", 6))
    put(img, 4, 8, c("glass", 6))

    # Right smaller lobe specular
    put(img, 23, 6, c("white", 6))
    put(img, 24, 6, c("glass", 6))

    # Snowdrift mound accents bridging the three frosted bases seamlessly
    snow_bridge = [
        (10, 13, c("white", 5)), (11, 13, c("coolwhite", 4)), (12, 13, c("coolwhite", 3)),
        (21, 12, c("coolwhite", 4)), (22, 12, c("coolwhite", 3)), (23, 12, c("coolwhite", 3)),
        (9, 14, c("coolwhite", 0)), (10, 14, c("coolwhite", 0)), (11, 14, c("coolwhite", 0)),
        (21, 13, c("coolwhite", 0)), (22, 13, c("coolwhite", 0)),
    ]
    for sx, sy, scol in snow_bridge:
        put(img, sx, sy, scol)

    return img


# ---------------------------------------------------------------------------
# Sprite 3: fa-solstice-cracker-box (32x32)
# ---------------------------------------------------------------------------
def draw_solstice_cracker_box():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Exact symmetric 3/4 5-pointed star right-half polygons (tested with abs(dx))
    outer_star_right = [
        (-1.0, -6.3),
        (0.0, -6.3),
        (3.2, -2.2),
        (9.3, -2.0),
        (4.0, 0.9),
        (5.9, 5.6),
        (0.0, 2.6),
        (-1.0, 2.6),
    ]
    inner_star_right = [
        (-1.0, -4.3),
        (0.0, -4.3),
        (2.1, -1.2),
        (6.7, -1.1),
        (2.6, 0.8),
        (4.1, 3.6),
        (0.0, 1.3),
        (-1.0, 1.3),
    ]
    bevel_star_right = [
        (-1.0, -4.5),
        (0.0, -4.5),
        (2.2, -1.3),
        (6.9, -1.2),
        (2.8, 0.8),
        (4.2, 3.8),
        (0.0, 1.5),
        (-1.0, 1.5),
    ]

    def in_sym_star(dx, dy, right_poly):
        return point_in_poly(abs(dx) + 0.001, dy + 0.001, right_poly)

    box_cx, box_cy = 10, 9
    box_depth = 8

    lid_cx, lid_cy = 21, 21
    lid_depth = 3

    # 1. Soft opaque ground contact shadows beneath both star box and gold lid
    for y in range(13, 25):
        for x in range(1, 21):
            if in_sym_star(x - (box_cx + 1), y - (box_cy + box_depth + 1), outer_star_right):
                put(img, x, y, c("pavement", 0))
    for y in range(21, 32):
        for x in range(12, 32):
            if in_sym_star(x - (lid_cx + 1), y - (lid_cy + lid_depth + 1), outer_star_right):
                put(img, x, y, c("pavement", 0))

    # 2. Deep red star-shaped box: 3/4 vertical front walls
    box_top_set = {
        (x, y)
        for y in range(1, 20)
        for x in range(0, 22)
        if in_sym_star(x - box_cx, y - box_cy, outer_star_right)
    }
    box_inner_set = {
        (x, y)
        for (x, y) in box_top_set
        if in_sym_star(x - box_cx, y - box_cy, inner_star_right)
    }

    box_wall_map = {}  # (x, y) -> d_drop (1..box_depth)
    for y in range(3, 26):
        for x in range(0, 22):
            if (x, y) in box_top_set:
                continue
            for d in range(1, box_depth + 1):
                if (x, y - d) in box_top_set:
                    box_wall_map[(x, y)] = d
                    break

    for (x, y), d in box_wall_map.items():
        dx = x - box_cx
        is_wall_outline = (
            ((x - 1, y) not in box_wall_map and (x - 1, y) not in box_top_set)
            or ((x + 1, y) not in box_wall_map and (x + 1, y) not in box_top_set)
            or ((x, y + 1) not in box_wall_map)
        )
        if is_wall_outline:
            put(img, x, y, c("maple", 0))
            continue

        # Gold festive trim stripe 2px above the bottom edge of the red box
        is_trim_band = ((x, y + 2) not in box_wall_map) and ((x, y + 1) in box_wall_map)

        # Facet normal shading across the 3D star walls (top-left light source)
        if dx == -5:
            # Front-left star point vertical ridge highlight
            col = c("yellow", 4) if is_trim_band else c("red", 4 if d < 6 else 3)
        elif dx == 5:
            # Front-right star point vertical ridge
            col = c("yellow", 3) if is_trim_band else c("red", 3 if d < 5 else 2)
        elif dx == 0:
            # Central concave valley vertical crease
            col = c("yellow", 1) if is_trim_band else c("maple", 0)
        elif dx < -5:
            # Left arm & outer-left leg facets (well-lit)
            col = c("yellow", 3) if is_trim_band else c("maple", 4 if d <= 3 else 3)
        elif -5 < dx < 0:
            # Inner-right facet of lower-left star point (facing away from top-left light)
            col = c("yellow", 2) if is_trim_band else c("maple", 2 if d <= 4 else 1)
        elif 0 < dx < 5:
            # Inner-left facet of lower-right star point (catching top-left light)
            col = c("yellow", 3) if is_trim_band else c("maple", 3 if d <= 4 else 2)
        else:
            # Right arm underside (deep shadow)
            col = c("yellow", 1) if is_trim_band else c("maple", 1)
        put(img, x, y, col)

    # 3. Deep red star-shaped box: open hollow interior & top star rim
    for (x, y) in sorted(box_top_set):
        dx = x - box_cx
        dy = y - box_cy
        if (x, y) in box_inner_set:
            # Inside open hollow cavity: check visible inner back wall vs deep box floor
            wall_drop = None
            for d in range(1, 4):
                if (x, y - d) not in box_inner_set:
                    wall_drop = d
                    break
            if wall_drop is not None:
                # Visible interior back wall of the open box
                if dx > 0:
                    put(img, x, y, c("maple", 2 if wall_drop == 1 else 1))
                else:
                    put(img, x, y, c("maple", 1 if wall_drop == 1 else 0))
            else:
                # Deep recessed bottom of the open cracker box
                put(img, x, y, c("ink", 0) if (x + y) % 3 == 0 else c("maple", 0))
        else:
            # Flat top rim of the red star box
            is_outer_edge = any(
                (x + ox, y + oy) not in box_top_set
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            is_front_lip = ((x, y + 1) in box_wall_map)
            if is_outer_edge and not is_front_lip:
                put(img, x, y, c("maple", 0))
            elif is_front_lip:
                put(img, x, y, c("red", 4 if dx <= 0 else 3))
            elif dx + dy < -1:
                put(img, x, y, c("red", 4))
            elif dx + dy < 4:
                put(img, x, y, c("maple", 4))
            else:
                put(img, x, y, c("maple", 3))

    # 4. Three thick peppermint sticks laid diagonally across the open top
    # Each stick runs along u = x + y (bottom-left to top-right) with 3-band candy cylinder thickness
    sticks = [
        (14, -7, 5),   # upper-left stick across open top
        (20, -8, 10),  # center stick across widest span
        (26, -2, 10),  # lower-right stick across open top
    ]

    # Cast subtle 1px drop shadow onto box rim & cavity right below each peppermint stick
    for u_c, v_min, v_max in sticks:
        for y in range(1, 20):
            for x in range(1, 21):
                u = x + y
                v = x - y
                if u == u_c + 2 and (v_min <= v <= v_max):
                    if (x, y) in box_inner_set:
                        put(img, x, y, c("ink", 0))
                    elif (x, y) in box_top_set:
                        put(img, x, y, c("maple", 1))

    # Draw peppermint stick bodies and material-matched dark outlines
    stick_body = {}
    for idx, (u_c, v_min, v_max) in enumerate(sticks):
        for y in range(1, 20):
            for x in range(1, 21):
                u = x + y
                v = x - y
                band = u - u_c
                if -1 <= band <= 1 and v_min <= v <= v_max:
                    # Trim extreme corner pixels at ends for rounded cylinder tips
                    if (v == v_min and band == -1) or (v == v_max and band == 1):
                        continue
                    # Helical candy cane stripe phase wrapping around the cylinder
                    phase = (v + band + idx * 2) % 4
                    is_red_stripe = phase in (0, 1)
                    if is_red_stripe:
                        if band == -1:
                            col = c("red", 5)
                        elif band == 0:
                            col = c("red", 4)
                        else:
                            col = c("red", 2)
                    else:
                        if band == -1:
                            col = c("white", 6)
                        elif band == 0:
                            col = c("white", 5)
                        else:
                            col = c("white", 3)
                    stick_body[(x, y)] = (col, is_red_stripe)

    # Material-matched dark outline around each peppermint stick (red[0] for red, white[0] for white)
    for (bx, by), (_, is_red_stripe) in stick_body.items():
        out_col = c("red", 0) if is_red_stripe else c("white", 0)
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = bx + ox, by + oy
            if (nx, ny) not in stick_body:
                # prefers darker red[0] where red & white outlines meet
                cur = img.getpixel((nx, ny)) if (0 <= nx < w and 0 <= ny < h) else None
                if cur != c("red", 0):
                    put(img, nx, ny, out_col)

    for (bx, by), (col, _) in stick_body.items():
        put(img, bx, by, col)

    # 5. Matching gold star-shaped lid sitting beside the red box (front-right)
    lid_top_set = {
        (x, y)
        for y in range(13, 30)
        for x in range(10, 32)
        if in_sym_star(x - lid_cx, y - lid_cy, outer_star_right)
    }
    lid_bevel_set = {
        (x, y)
        for (x, y) in lid_top_set
        if in_sym_star(x - lid_cx, y - lid_cy, bevel_star_right)
    }

    lid_wall_map = {}
    for y in range(15, 32):
        for x in range(10, 32):
            if (x, y) in lid_top_set:
                continue
            for d in range(1, lid_depth + 1):
                if (x, y - d) in lid_top_set:
                    lid_wall_map[(x, y)] = d
                    break

    # Gold lid 3/4 vertical skirt
    for (x, y), d in lid_wall_map.items():
        dx = x - lid_cx
        is_outline = (
            ((x - 1, y) not in lid_wall_map and (x - 1, y) not in lid_top_set)
            or ((x + 1, y) not in lid_wall_map and (x + 1, y) not in lid_top_set)
            or ((x, y + 1) not in lid_wall_map)
        )
        if is_outline:
            put(img, x, y, c("yellow", 0))
        elif dx in (-5, 5):
            put(img, x, y, c("yellow", 4 if dx == -5 else 3))
        elif dx == 0:
            put(img, x, y, c("yellow", 1))
        elif dx < -5 or (0 < dx < 5):
            put(img, x, y, c("yellow", 3))
        else:
            put(img, x, y, c("yellow", 1 if dx > 5 else 2))

    # Gold lid top star plane with embossed inner star bevel and diagonal metallic sheen
    for (x, y) in sorted(lid_top_set):
        dx = x - lid_cx
        dy = y - lid_cy
        is_outer_edge = any(
            (x + ox, y + oy) not in lid_top_set
            for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        is_front_lip = ((x, y + 1) in lid_wall_map)

        if is_outer_edge and not is_front_lip:
            put(img, x, y, c("yellow", 0))
            continue

        if (x, y) in lid_bevel_set:
            is_bevel_edge = any(
                (x + ox, y + oy) not in lid_bevel_set
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_bevel_edge:
                # Embossed gold bevel highlight on top-left, warm gold shadow on bottom-right
                put(img, x, y, c("yellow", 5 if (dx + dy <= 0) else 2))
            else:
                # Metallic diagonal specular band across the raised star plateau
                sheen = dx + dy
                if -3 <= sheen <= -1:
                    put(img, x, y, c("yellow", 5))
                elif sheen < -3 or (0 <= sheen <= 2):
                    put(img, x, y, c("yellow", 4))
                else:
                    put(img, x, y, c("yellow", 3))
        else:
            # Outer flat rim of gold lid
            if is_front_lip:
                put(img, x, y, c("yellow", 4 if dx <= 0 else 3))
            elif dx + dy < 0:
                put(img, x, y, c("yellow", 4))
            else:
                put(img, x, y, c("yellow", 3 if dx < 4 else 2))

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-snowshoe-pie-server", (48, 32), draw_snowshoe_pie_server()),
        ("fa-frozen-bubble-cluster", (32, 16), draw_frozen_bubble_cluster()),
        ("fa-solstice-cracker-box", (32, 32), draw_solstice_cracker_box()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()