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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def clamp(val, lo, hi):
    return lo if val < lo else (hi if val > hi else val)


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def apply_mask_layer(img, mask_colors, outline_color):
    """Paints a dictionary of {(x, y): rgba} onto img, outlining its 4-neighbor perimeter."""
    coords = set(mask_colors.keys())
    for (x, y), col in mask_colors.items():
        is_border = (
            (x - 1, y) not in coords
            or (x + 1, y) not in coords
            or (x, y - 1) not in coords
            or (x, y + 1) not in coords
        )
        put_px(img, x, y, outline_color if is_border else col)


def draw_shadow_ellipse(img, cx, cy, rx, ry):
    w, h = img.size
    for y in range(h):
        for x in range(w):
            d = math.hypot((x - cx) / rx, (y - cy) / ry)
            if d <= 0.72:
                put_px(img, x, y, PAL["asphalt"][0])
            elif d <= 1.0:
                if img.getpixel((x, y))[3] == 0:
                    put_px(img, x, y, PAL["asphalt"][1])


def draw_melon_rind_cistern():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Soft opaque contact shadow under the clay base
    draw_shadow_ellipse(img, 15.5, 28.4, 11.4, 2.2)

    # 2. Glazed terracotta clay foot ring at bottom
    foot_layer = {}
    for y in range(24, 30):
        for x in range(5, 27):
            d = math.hypot((x - 15.5) / 9.8, (y - 26.3) / 2.9)
            if d <= 1.0:
                u = (x - 15.5) / 9.8
                if u < -0.55:
                    col = PAL["brick"][3]
                elif u < -0.15:
                    col = PAL["brick"][5]
                elif u < 0.25:
                    col = PAL["brick"][4]
                elif u < 0.65:
                    col = PAL["brick"][2]
                else:
                    col = PAL["brick"][1]
                foot_layer[(x, y)] = col
    apply_mask_layer(img, foot_layer, PAL["brick"][0])

    # 3. Round green-striped melon-rind clay cistern body
    cx, cy_top = 15.5, 9.0
    rx_top, ry_top = 11.6, 5.1

    def wedge_half_gap(y):
        if y < 11 or y > 17:
            return -1.0
        # Front V-wedge notch narrowing from top rim down to y=17
        return 3.6 - (y - 11) * 0.36

    body_layer = {}
    for y in range(4, 28):
        t = clamp((y - cy_top) / 18.0, 0.0, 1.0)
        half_w = 11.6 + 1.6 * math.sin(math.pi * t * 0.85) - 2.1 * (t ** 2.3)
        for x in range(2, 30):
            dx = x - cx
            in_top = math.hypot(dx / rx_top, (y - cy_top) / ry_top) <= 1.0
            y_bot = 24.8 + 2.8 * math.sqrt(max(0.0, 1.0 - (dx / 10.3) ** 2))
            in_lower = (y >= cy_top) and (abs(dx) <= half_w) and (y <= y_bot)
            if not (in_top or in_lower):
                continue

            # Carve out the open V-wedge notch at the front-center rim
            g = wedge_half_gap(y)
            if g > 0 and y >= 12 and abs(dx) <= g:
                continue

            u = clamp(dx / max(1.0, half_w), -1.0, 1.0)
            v = (y - 16.5) / 11.5
            nz = math.sqrt(max(0.05, 1.0 - 0.85 * u * u - 0.55 * v * v))
            light = -0.58 * u - 0.42 * v + 0.68 * nz

            lon = math.asin(u)
            wave = math.cos(lon * 5.8 + 0.38 * math.sin((y - 9.0) * 0.7))
            is_dark_stripe = wave > 0.18

            if is_dark_stripe:
                if light > 0.72:
                    shade = 3
                elif light > 0.32:
                    shade = 2
                else:
                    shade = 1
            else:
                if light > 0.88:
                    shade = 5
                elif light > 0.58:
                    shade = 4
                elif light > 0.25:
                    shade = 3
                else:
                    shade = 2

            # Ceramic glaze specular highlight on upper-left swell
            if not is_dark_stripe and (x, y) in {(7, 15), (7, 16), (8, 15), (8, 16), (6, 16)}:
                shade = 6

            body_layer[(x, y)] = PAL["foliage"][shade]

    apply_mask_layer(img, body_layer, PAL["foliage"][0])

    # 4. Top plane: green rind lip, pale inner rind, broad pink-rimmed mouth, and blue water
    for y in range(4, 15):
        for x in range(3, 29):
            dx = x - cx
            dy = y - cy_top
            d = math.hypot(dx / rx_top, dy / ry_top)
            if d > 1.0:
                continue

            g = wedge_half_gap(y)
            in_front_wedge = (dy > 0.5) and (g > 0) and (abs(dx) <= g + 2.4)
            if in_front_wedge:
                continue

            lit_rim = (-0.6 * (dx / rx_top) - 0.5 * (dy / ry_top)) > -0.05

            if d >= 0.90:
                if (
                    math.hypot((dx - 1) / rx_top, dy / ry_top) > 1.0
                    or math.hypot((dx + 1) / rx_top, dy / ry_top) > 1.0
                    or math.hypot(dx / rx_top, (dy - 1) / ry_top) > 1.0
                    or (dy > 0 and math.hypot(dx / rx_top, (dy + 1) / ry_top) > 1.0)
                ):
                    col = PAL["foliage"][0] if dy < 0 else PAL["foliage"][2]
                else:
                    col = PAL["foliage"][5] if lit_rim else PAL["foliage"][3]
                put_px(img, x, y, col)
            elif d >= 0.80:
                put_px(img, x, y, PAL["moss"][5] if lit_rim else PAL["moss"][3])
            elif d >= 0.52:
                if lit_rim:
                    col = PAL["pink"][5] if d < 0.70 and dx < 0 else PAL["pink"][4]
                else:
                    col = PAL["pink"][3]
                put_px(img, x, y, col)
            else:
                # Inner mouth: back pink inner wall above blue water surface
                d_water = math.hypot(dx / (rx_top * 0.53), (y - (cy_top + 1.1)) / (ry_top * 0.48))
                if y <= 7 and d_water > 0.92:
                    # Inner vertical pink wall shaded on left, lit on right
                    put_px(img, x, y, PAL["pink"][1] if dx < -1 else PAL["pink"][2])
                else:
                    # Exposing blue water inside cistern
                    if dx < -3.0 or y == 7:
                        wcol = PAL["blue"][2]
                    elif dx > 2.2:
                        wcol = PAL["blue"][4]
                    else:
                        wcol = PAL["blue"][3]
                    put_px(img, x, y, wcol)

    # Tiny dark melon seeds embedded in the pink-rimmed mouth
    for sx, sy in [(8, 8), (11, 6), (16, 6), (21, 7), (23, 9), (8, 11), (22, 11)]:
        put_px(img, sx, sy, PAL["pink"][0])

    # 5. Wedge cut at the front of the pink-rimmed mouth exposing blue water
    for y in range(11, 19):
        g = max(1.1, 3.6 - (y - 11) * 0.36)
        left_inner = int(math.ceil(cx - g))
        right_inner = int(math.floor(cx + g))

        if y <= 17:
            # Left angled pink flesh cheek (facing away from top-left light)
            put_px(img, left_inner - 3, y, PAL["foliage"][0] if y >= 14 else PAL["moss"][4])
            put_px(img, left_inner - 2, y, PAL["moss"][3] if y >= 14 else PAL["pink"][3])
            put_px(img, left_inner - 1, y, PAL["pink"][2] if y <= 15 else PAL["pink"][1])

            # Right angled pink flesh cheek (catching top-left light)
            put_px(img, right_inner + 1, y, PAL["pink"][5] if y <= 15 else PAL["pink"][4])
            put_px(img, right_inner + 2, y, PAL["moss"][5] if y >= 14 else PAL["pink"][4])
            put_px(img, right_inner + 3, y, PAL["foliage"][0] if y >= 14 else PAL["moss"][4])

            # Blue water filling the exposed wedge cut down to the lower weir lip
            for wx in range(left_inner, right_inner + 1):
                if y == 17:
                    # Lower pink cut sill holding the water line
                    put_px(img, wx, y, PAL["pink"][3] if wx >= 15 else PAL["pink"][2])
                elif y == 16:
                    # Bright water meniscus right at the wedge edge
                    put_px(img, wx, y, PAL["blue"][5] if wx >= 14 else PAL["blue"][4])
                else:
                    put_px(img, wx, y, PAL["blue"][4] if wx >= 15 else PAL["blue"][3])
        else:
            # Bottom vertex outline of the cut wedge (y == 18)
            for wx in range(left_inner - 1, right_inner + 2):
                put_px(img, wx, y, PAL["pink"][0])

    # Crisp water surface ripples inside basin & exposed wedge
    for rx_p, ry_p in [(13, 9), (14, 9), (15, 9), (16, 11), (17, 11), (18, 11), (15, 14), (16, 14)]:
        put_px(img, rx_p, ry_p, PAL["blue"][5])

    # 6. Short brass tap mounted on front wall below the exposed water wedge
    # Brass mounting flange + tap body + T-handle + downward spout
    draw.rectangle([13, 20, 18, 25], fill=PAL["yellow"][0])
    # T-handle crossbar at y=19..20
    for tx in range(13, 19):
        put_px(img, tx, 19, PAL["yellow"][0])
    put_px(img, 12, 20, PAL["yellow"][0])
    put_px(img, 19, 20, PAL["yellow"][0])
    put_px(img, 13, 20, PAL["yellow"][5])
    put_px(img, 14, 20, PAL["yellow"][5])
    put_px(img, 15, 20, PAL["yellow"][4])
    put_px(img, 16, 20, PAL["yellow"][4])
    put_px(img, 17, 20, PAL["yellow"][3])
    put_px(img, 18, 20, PAL["yellow"][2])

    # Valve stem & collar (y=21..23)
    put_px(img, 12, 21, PAL["yellow"][0])
    put_px(img, 19, 21, PAL["yellow"][0])
    put_px(img, 13, 21, PAL["yellow"][0])
    put_px(img, 14, 21, PAL["yellow"][3])
    put_px(img, 15, 21, PAL["yellow"][4])
    put_px(img, 16, 21, PAL["yellow"][3])
    put_px(img, 17, 21, PAL["yellow"][1])
    put_px(img, 18, 21, PAL["yellow"][0])

    # Brass barrel & downward spigot nozzle (y=22..25)
    put_px(img, 14, 22, PAL["yellow"][5])
    put_px(img, 15, 22, PAL["yellow"][4])
    put_px(img, 16, 22, PAL["yellow"][3])
    put_px(img, 17, 22, PAL["yellow"][2])

    put_px(img, 14, 23, PAL["yellow"][4])
    put_px(img, 15, 23, PAL["yellow"][4])
    put_px(img, 16, 23, PAL["yellow"][3])
    put_px(img, 17, 23, PAL["yellow"][1])

    put_px(img, 13, 24, (0, 0, 0, 0))
    put_px(img, 18, 24, (0, 0, 0, 0))
    # Restore green body pixels clipped at tap corners
    put_px(img, 13, 24, body_layer.get((13, 24), PAL["foliage"][3]))
    put_px(img, 18, 24, body_layer.get((18, 24), PAL["foliage"][2]))
    put_px(img, 13, 25, body_layer.get((13, 25), PAL["foliage"][3]))
    put_px(img, 18, 25, body_layer.get((18, 25), PAL["foliage"][2]))

    put_px(img, 14, 24, PAL["yellow"][0])
    put_px(img, 15, 24, PAL["yellow"][4])
    put_px(img, 16, 24, PAL["yellow"][2])
    put_px(img, 17, 24, PAL["yellow"][0])

    put_px(img, 14, 25, PAL["yellow"][0])
    put_px(img, 15, 25, PAL["yellow"][3])
    put_px(img, 16, 25, PAL["yellow"][1])
    put_px(img, 17, 25, PAL["yellow"][0])

    # Single gleaming blue water drop hanging below the brass tap
    put_px(img, 15, 26, PAL["blue"][5])
    put_px(img, 16, 26, PAL["blue"][3])
    put_px(img, 15, 27, PAL["blue"][4])
    put_px(img, 16, 27, PAL["blue"][1])

    return img


def draw_caravan_sandal_rocker():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Ground contact shadows beneath both rockers
    draw_shadow_ellipse(img, 23.0, 26.2, 13.5, 1.6)
    draw_shadow_ellipse(img, 24.5, 29.2, 15.5, 1.8)

    # 2. Far (back) curved wooden rocker & back struts
    back_rocker = {}
    for x in range(2, 43):
        dx = (x - 22.5) / 19.5
        yc = 24.4 - 5.2 * (dx * dx)
        y0 = int(round(yc))
        for dy in range(3):
            y = y0 + dy
            if dy == 0:
                col = PAL["wood"][4] if (x < 9 or x > 36) else PAL["wood"][2]
            else:
                col = PAL["wood"][2] if x < 24 else PAL["wood"][1]
            back_rocker[(x, y)] = col

    # Rolled scroll tips on far rocker
    for px, py, sh in [
        (2, 18, 4), (3, 18, 5), (4, 18, 3), (2, 19, 3), (3, 19, 4),
        (41, 18, 3), (42, 18, 4), (43, 18, 2), (42, 19, 3), (43, 19, 2),
    ]:
        back_rocker[(px, py)] = PAL["wood"][sh]

    # Far struts connecting back rocker to sole
    for sx in (11, 12, 13, 31, 32, 33):
        for sy in range(19, 24):
            back_rocker[(sx, sy)] = PAL["wood"][2] if sx % 3 != 0 else PAL["wood"][1]

    apply_mask_layer(img, back_rocker, PAL["wood"][0])

    # 3. Giant ochre sandal sole (3/4 top footbed + upturned toe + layered sole front)
    def sole_bounds(x):
        # Upturned caravan sandal toe on the left (x=4..10)
        toe_lift = 0.0
        if x < 11:
            toe_lift = ((11 - x) / 7.0) ** 1.6 * 2.8

        # Classic sandal silhouette: wide forefoot, hourglass arch waist, wide rounded heel
        if x < 9:
            t = (x - 4.0) / 5.0
            half_d = 1.6 + 2.8 * math.sqrt(max(0.0, t))
            cy = 14.8 - toe_lift
        elif x <= 20:
            half_d = 4.4
            cy = 15.0 - toe_lift
        elif x <= 30:
            w_t = math.sin(math.pi * (x - 20.0) / 10.0)
            half_d = 4.4 - 0.8 * w_t
            cy = 15.2
        elif x <= 39:
            half_d = 4.5
            cy = 15.0
        else:
            t = clamp((42.5 - x) / 3.5, 0.0, 1.0)
            half_d = 1.5 + 3.0 * math.sqrt(t)
            cy = 15.0

        y_back = int(round(cy - half_d))
        y_front = int(round(cy + half_d))
        return y_back, y_front

    sole_layer = {}
    top_plane_coords = set()
    for x in range(4, 43):
        yb, yf = sole_bounds(x)
        # Top footbed plane
        for y in range(yb, yf + 1):
            top_plane_coords.add((x, y))
            if y == yb + 1 or y == yf:
                # Raised ochre welt edge
                col = PAL["yellow"][5] if x < 26 else PAL["yellow"][4]
            else:
                # Contoured ochre footbed seat hollow
                in_seat_hollow = (20 <= x <= 35) and (yb + 2 <= y <= yf - 2)
                if in_seat_hollow:
                    col = PAL["yellow"][3] if (x + y) % 7 != 0 else PAL["yellow"][2]
                else:
                    col = PAL["yellow"][4] if x < 28 else PAL["yellow"][3]
            sole_layer[(x, y)] = col

        # Front vertical thickness of the giant sandal sole (4px layered leather/ochre cushion)
        sole_thick = 3 if x <= 6 else 4
        for dy in range(1, sole_thick + 1):
            y = yf + dy
            if dy == 1:
                col = PAL["yellow"][4] if x < 26 else PAL["yellow"][3]
            elif dy == 2:
                # Dark laminated sandal midsole stripe
                col = PAL["yellow"][1]
            else:
                col = PAL["yellow"][2] if x < 24 else PAL["yellow"][1]
            sole_layer[(x, y)] = col

    apply_mask_layer(img, sole_layer, PAL["yellow"][0])

    # Crisp front lip highlight & welt stitching dots along the ochre sandal footbed
    for x in range(6, 41):
        yb, yf = sole_bounds(x)
        if x < 34:
            put_px(img, x, yf, PAL["yellow"][5] if x < 24 else PAL["yellow"][4])
        if x % 2 == 0 and 7 <= x <= 39:
            if (x, yb + 1) in top_plane_coords:
                put_px(img, x, yb + 1, PAL["yellow"][2])
            if (x, yf - 1) in top_plane_coords and x < 33:
                put_px(img, x, yf - 1, PAL["yellow"][2])

    # 4. Broad leather toe strap forming a footrest tunnel on the left forefoot
    # First shade the hollow footrest opening on the footbed just inside the left arch
    for x in range(8, 13):
        yb, yf = sole_bounds(x)
        for y in range(yb + 2, yf):
            put_px(img, x, y, PAL["yellow"][1] if x >= 10 else PAL["yellow"][2])
    for y in range(11, 17):
        put_px(img, 10, y, PAL["cha"][0])
        put_px(img, 11, y, PAL["cha"][1])

    # Broad arched saddle-leather strap spanning over forefoot (x=9..20)
    strap_layer = {}
    for x in range(9, 21):
        # Arch profile across x and y: rises 4px above the footbed and anchors into front sole
        u = (x - 14.5) / 5.5
        y_top_arch = int(round(7.8 + 1.4 * (u * u)))
        y_bot_anchor = int(round(20.6 - 1.1 * (u * u)))
        for y in range(y_top_arch, y_bot_anchor + 1):
            # Carve slight inward tunnel curve on the left edge so the hollow arch reads in 3/4 view
            if x == 9 and (y < 10 or y > 15):
                continue
            if x == 10 and y > 18:
                continue

            v = (y - y_top_arch) / max(1.0, (y_bot_anchor - y_top_arch))
            if v < 0.22:
                col = PAL["cha"][6] if x <= 15 else PAL["cha"][5]
            elif v < 0.48:
                col = PAL["cha"][5] if x <= 16 else PAL["cha"][4]
            elif v < 0.72:
                col = PAL["cha"][4] if x <= 16 else PAL["cha"][3]
            else:
                col = PAL["cha"][2] if x <= 16 else PAL["cha"][1]
            strap_layer[(x, y)] = col

    apply_mask_layer(img, strap_layer, PAL["cha"][0])

    # Saddle-stitching & brass anchor rivets on the broad leather toe strap
    for y in range(10, 19, 2):
        put_px(img, 11, y, PAL["cha"][6])
        put_px(img, 18, y, PAL["cha"][5])
    put_px(img, 12, 19, PAL["yellow"][4])
    put_px(img, 17, 19, PAL["yellow"][4])

    # 5. High indigo seat back rising opposite the toe strap around the heel cup (x=30..44, y=2..20)
    backrest_layer = {}
    for y in range(2, 21):
        for x in range(30, 45):
            # Curved C-wingback throne silhouette wrapping the right heel of the sandal
            # Back-left wing starts around x=30..31 at y=5..13; front-right cheek swoops down to (33, 19)
            in_shape = False
            # Top curved crest (y=2..5)
            if 2 <= y <= 5:
                d_top = math.hypot((x - 36.8) / 6.2, (y - 5.2) / 3.4)
                if d_top <= 1.0:
                    in_shape = True
            # Main curved backrest body (y=5..19)
            if 5 <= y <= 19:
                x_left = 30.2 + max(0.0, (y - 12.0) * 0.45)
                x_right = 43.6 - max(0.0, (y - 11.0) * 0.18) - max(0.0, (6.0 - y) * 0.35)
                if x_left <= x <= x_right:
                    in_shape = True

            if not in_shape:
                continue

            # Determine 3/4 planes of the curved indigo backrest:
            # 1) Top rim thickness plane (lit from top-left)
            is_top_rim = (y <= 4) or (y == 5 and x <= 39)
            # 2) Outer convex right/front wraparound cheek (x >= 39 or near front wing swoop)
            front_cheek_x = 39.5 - max(0.0, (y - 7.0) * 0.45)
            is_outer_cheek = x >= front_cheek_x

            if is_top_rim:
                col = PAL["navy"][5] if x <= 37 else PAL["navy"][4]
            elif is_outer_cheek:
                # Shaded outer side of the curved heel-backrest
                if x >= 42 or y >= 16:
                    col = PAL["navy"][1]
                else:
                    col = PAL["navy"][2]
            else:
                # Concave cushioned inner backrest facing the footrest
                # Vertical upholstered channels
                channel = (x - 31) % 3
                if channel == 0:
                    col = PAL["navy"][2]
                elif y <= 9 and x <= 36:
                    col = PAL["navy"][5]
                else:
                    col = PAL["navy"][4] if y <= 13 else PAL["navy"][3]

            backrest_layer[(x, y)] = col

    apply_mask_layer(img, backrest_layer, PAL["navy"][0])

    # Crisp inner rim highlight & small woven ochre caravan diamond motif on indigo backrest
    for px, py in [(33, 3), (34, 3), (35, 3), (36, 3), (37, 3), (38, 4)]:
        put_px(img, px, py, PAL["navy"][5])
    # Woven ochre diamond accent on inner backrest cushion
    put_px(img, 35, 8, PAL["yellow"][5])
    put_px(img, 34, 9, PAL["yellow"][4])
    put_px(img, 35, 9, PAL["cream"][5])
    put_px(img, 36, 9, PAL["yellow"][3])
    put_px(img, 35, 10, PAL["yellow"][4])

    # Cast subtle shadow from backrest base onto right end of ochre footbed
    for px, py in [(30, 13), (30, 14), (31, 15), (31, 16), (32, 17)]:
        put_px(img, px, py, PAL["yellow"][2])

    # 6. Near (front) curved wooden rocker & sturdy wooden struts in foreground
    front_rocker = {}
    # Two turned wooden struts connecting underside of ochre sole to front rocker
    for base_x in (14, 33):
        for dx_s in range(4):
            sx = base_x + dx_s
            for sy in range(22, 27):
                if dx_s == 1:
                    col = PAL["wood"][5]
                elif dx_s == 2:
                    col = PAL["wood"][3]
                else:
                    col = PAL["wood"][2]
                front_rocker[(sx, sy)] = col

    # Sweeping foreground curved wooden rocker runner (x=4..45)
    for x in range(5, 45):
        dx = (x - 24.5) / 19.5
        yc = 26.6 - 5.2 * (dx * dx)
        y0 = int(round(yc))
        for dy in range(4):
            y = y0 + dy
            if dy == 1:
                col = PAL["wood"][6] if 10 <= x <= 28 else PAL["wood"][5]
            elif dy == 2:
                col = PAL["wood"][4] if x < 30 else PAL["wood"][3]
            else:
                col = PAL["wood"][2]
            front_rocker[(x, y)] = col

    # Carved round scroll tips at both ends of front rocker
    for px, py, sh in [
        (4, 20, 5), (5, 20, 6), (6, 20, 5), (4, 21, 4), (5, 21, 5), (6, 21, 4), (4, 22, 3),
        (43, 20, 4), (44, 20, 5), (45, 20, 3), (43, 21, 4), (44, 21, 4), (45, 21, 2), (45, 22, 2),
    ]:
        front_rocker[(px, py)] = PAL["wood"][sh]

    apply_mask_layer(img, front_rocker, PAL["wood"][0])

    # Ensure crisp continuous top bevel highlight along foreground wooden rocker
    for x in range(7, 43):
        dx = (x - 24.5) / 19.5
        y_bevel = int(round(26.6 - 5.2 * (dx * dx))) + 1
        put_px(img, x, y_bevel, PAL["wood"][6] if x < 26 else PAL["wood"][5])

    return img


def draw_desert_fig_split_stool():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Ground contact shadow under the three feet and squat body
    draw_shadow_ellipse(img, 15.5, 27.6, 11.2, 2.3)
    draw_shadow_ellipse(img, 7.0, 27.2, 3.2, 1.3)
    draw_shadow_ellipse(img, 24.0, 27.2, 3.2, 1.3)
    draw_shadow_ellipse(img, 15.5, 29.2, 3.6, 1.3)

    # Helper to build a stout dark wooden bun-foot
    def make_foot(cx_top, cx_bot, y_top, y_bot, half_w):
        layer = {}
        for y in range(y_top, y_bot + 1):
            t = (y - y_top) / max(1.0, (y_bot - y_top))
            cx_y = cx_top + (cx_bot - cx_top) * t
            hw = half_w * (1.0 - 0.18 * (t ** 2))
            if y == y_bot:
                hw *= 0.72
            for x in range(int(math.floor(cx_y - hw - 1)), int(math.ceil(cx_y + hw + 1)) + 1):
                if abs(x - cx_y) <= hw:
                    u = (x - cx_y) / max(0.8, hw)
                    if u < -0.35:
                        col = PAL["darkwood"][5] if t < 0.6 else PAL["darkwood"][4]
                    elif u < 0.15:
                        col = PAL["darkwood"][3]
                    elif u < 0.55:
                        col = PAL["darkwood"][2]
                    else:
                        col = PAL["darkwood"][1]
                    layer[(x, y)] = col
        return layer

    # 2. Left and right dark feet (slightly further back in 3/4 tripod stance)
    left_foot = make_foot(8.2, 6.8, 21, 27, 2.4)
    right_foot = make_foot(22.8, 24.2, 21, 27, 2.4)
    apply_mask_layer(img, left_foot, PAL["darkwood"][0])
    apply_mask_layer(img, right_foot, PAL["darkwood"][0])

    # 3. Purple stem curling up at the back (top-center/right behind the seat)
    stem_pts = [
        (15.5, 8.2, 2.5),
        (15.2, 6.8, 2.2),
        (15.0, 5.2, 2.0),
        (15.3, 3.7, 1.85),
        (16.4, 2.5, 1.75),
        (18.0, 2.1, 1.65),
        (19.7, 2.6, 1.6),
        (20.6, 3.9, 1.55),
        (20.1, 5.3, 1.5),
        (18.8, 5.6, 1.35),
    ]
    stem_layer = {}
    for y in range(1, 11):
        for x in range(12, 24):
            best_n = 99.0
            best_idx = 0
            best_dx, best_dy = 0.0, 0.0
            for idx, (sx, sy, sr) in enumerate(stem_pts):
                d = math.hypot(x - sx, y - sy) / sr
                if d < best_n:
                    best_n = d
                    best_idx = idx
                    best_dx = (x - sx) / sr
                    best_dy = (y - sy) / sr
            if best_n <= 1.0:
                light = -0.6 * best_dx - 0.6 * best_dy
                if light > 0.35 and best_idx <= 6:
                    col = PAL["white"][1]
                elif light > 0.05:
                    col = PAL["white"][0]
                elif light > -0.25:
                    col = PAL["concrete"][1]
                elif best_idx >= 7:
                    col = PAL["ink"][2]
                else:
                    col = PAL["rooftile"][1]
                stem_layer[(x, y)] = col

    apply_mask_layer(img, stem_layer, PAL["ink"][0])
    # Ensure curled stem highlight & inner spiral hole read crisply at 1x
    for hx, hy in [(14, 4), (14, 5), (15, 3), (16, 2), (17, 2), (19, 4)]:
        put_px(img, hx, hy, PAL["white"][1] if hy <= 3 else PAL["white"][0])
    put_px(img, 17, 4, (0, 0, 0, 0))
    put_px(img, 18, 4, PAL["ink"][0])

    # 4. Front-center third dark foot (closest to viewer in 3/4 view, drawn before lower belly overhang)
    front_foot = make_foot(15.5, 15.5, 22, 29, 2.5)
    apply_mask_layer(img, front_foot, PAL["darkwood"][0])

    # 5. Squat ribbed purple fig-shaped stool body
    cx, cy_seat = 15.5, 12.6
    rx_seat, ry_seat = 11.4, 5.2

    def in_seat_shape(x, y):
        dx = x - cx
        dy = y - cy_seat
        # Slight upward fig-neck taper at the back-center meeting the purple stem
        neck_pull = 0.0
        if dy < 0 and abs(dx) < 4.5:
            neck_pull = 1.1 * math.cos((dx / 4.5) * (math.pi / 2.0))
        d = math.hypot(dx / rx_seat, (dy + neck_pull * 0.45) / (ry_seat + neck_pull * 0.45))
        return d, neck_pull

    fig_body = {}
    for y in range(6, 26):
        t = clamp((y - cy_seat) / 12.0, 0.0, 1.0)
        half_w = 11.4 + 1.8 * math.sin(math.pi * t * 0.78) - 1.5 * (t ** 2.4)
        for x in range(2, 30):
            dx = x - cx
            d_seat, _ = in_seat_shape(x, y)
            in_top = d_seat <= 1.0

            u_raw = clamp(dx / max(1.0, half_w), -1.0, 1.0)
            lon = math.asin(u_raw)
            rib_wave = math.cos(lon * 5.0)

            # Scalloped plump fig bottom curve sitting over the three dark feet
            y_bot = 23.6 + 1.6 * math.sqrt(max(0.0, 1.0 - (dx / 10.8) ** 2)) + 0.38 * rib_wave
            in_lower = (y >= cy_seat) and (abs(dx) <= half_w) and (y <= y_bot)

            if not (in_top or in_lower):
                continue

            v = (y - 17.0) / 8.5
            nz = math.sqrt(max(0.05, 1.0 - 0.82 * u_raw * u_raw - 0.5 * v * v))
            light = -0.60 * u_raw - 0.38 * v + 0.65 * nz + 0.14 * rib_wave

            if light > 0.88:
                col = PAL["white"][1]
            elif light > 0.64:
                col = PAL["white"][0]
            elif light > 0.40:
                col = PAL["concrete"][1]
            elif light > 0.18:
                col = PAL["rooftile"][1]
            elif light > -0.05:
                col = PAL["ink"][2]
            else:
                col = PAL["ink"][1]

            fig_body[(x, y)] = col

    apply_mask_layer(img, fig_body, PAL["ink"][0])

    # 6. Broad pink cut surface for the seat (top plane with cream pith, radial pink flesh & fig seeds)
    for y in range(6, 19):
        for x in range(3, 29):
            d, _ = in_seat_shape(x, y)
            if d > 1.0:
                continue

            dx = x - cx
            dy = y - cy_seat
            lit = (-0.6 * (dx / rx_seat) - 0.5 * (dy / ry_seat)) > -0.08
            angle = math.atan2(dy * 2.1, dx)
            spoke = math.cos(angle * 10.0)

            if d >= 0.90:
                # Outer purple fig skin rim
                d_up, _ = in_seat_shape(x, y - 1)
                d_left, _ = in_seat_shape(x - 1, y)
                d_right, _ = in_seat_shape(x + 1, y)
                if dy < 0 and (d_up > 1.0 or d_left > 1.0 or d_right > 1.0):
                    # Keep seamless attachment where stem meets back of rim
                    if (x, y - 1) in stem_layer:
                        col = PAL["rooftile"][1]
                    else:
                        col = PAL["ink"][0]
                else:
                    col = PAL["white"][0] if lit else PAL["ink"][2]
                put_px(img, x, y, col)
            elif d >= 0.78:
                # Crisp pale cream pith border inside the purple skin
                if lit:
                    col = PAL["cream"][6] if dx < -2 else PAL["cream"][5]
                else:
                    col = PAL["cream"][4] if dy < 2.5 else PAL["cream"][3]
                put_px(img, x, y, col)
            elif d >= 0.56:
                # Broad outer pink cut fig flesh
                if lit:
                    col = PAL["pink"][5] if spoke > 0.25 else PAL["pink"][4]
                else:
                    col = PAL["pink"][4] if spoke > 0.25 else PAL["pink"][3]
                put_px(img, x, y, col)
            elif d >= 0.22:
                # Juicy berry-pink radial seed pulp zone
                if spoke > 0.2:
                    col = PAL["pink"][4] if lit else PAL["pink"][3]
                else:
                    col = PAL["pink"][3] if lit else PAL["pink"][2]
                put_px(img, x, y, col)
            else:
                # Soft central fig core dimple
                col = PAL["pink"][2] if (lit and d > 0.12) else PAL["pink"][1]
                put_px(img, x, y, col)

    # Ring of tiny pale golden fig seeds across the pink cut seat
    seed_coords = [
        (10, 11), (12, 10), (15, 10), (18, 10), (21, 11),
        (9, 13), (22, 13),
        (11, 14), (14, 15), (17, 15), (20, 14),
    ]
    for sx, sy in seed_coords:
        put_px(img, sx, sy, PAL["straw"][5])

    return img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) is not in the locked palette"
                )


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-melon-rind-cistern", (32, 32), draw_melon_rind_cistern()),
        ("fa-caravan-sandal-rocker", (48, 32), draw_caravan_sandal_rocker()),
        ("fa-desert-fig-split-stool", (32, 32), draw_desert_fig_split_stool()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()