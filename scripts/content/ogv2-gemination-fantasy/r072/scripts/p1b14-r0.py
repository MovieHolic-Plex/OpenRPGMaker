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
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_dove_pair_statue():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    stone = PAL["stone"]
    white = PAL["white"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under oval plinth
    for y in range(26, 31):
        for x in range(2, 30):
            dx = (x - 15.5) / 13.5
            dy = (y - 28.4) / 2.2
            d = dx * dx + dy * dy
            if d <= 1.0:
                put_px(img, x, y, asphalt[0] if d < 0.58 else asphalt[1])

    # 2. Oval stone plinth: stepped bottom flange + fluted cylindrical front + oval top plane
    for x in range(3, 29):
        nx = (x - 15.5) / 12.6
        if abs(nx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_bot = int(round(26.6 + 2.5 * arc))
            y_top = y_bot - 2
            for y in range(y_top, y_bot + 1):
                if x in (3, 28) or y == y_bot:
                    col = stone[0]
                elif y == y_top:
                    col = stone[5] if nx < -0.2 else (stone[4] if nx < 0.35 else stone[2])
                else:
                    col = stone[3] if nx < -0.15 else (stone[2] if nx < 0.4 else stone[1])
                put_px(img, x, y, col)

    # Fluted front face of oval plinth
    for x in range(4, 28):
        nx = (x - 15.5) / 11.6
        if abs(nx) <= 1.0:
            arc = math.sqrt(max(0.0, 1.0 - nx * nx))
            y_front_top = int(round(21.4 + 3.2 * arc))
            y_wall_bot = int(round(25.0 + 2.5 * arc))
            for y in range(y_front_top, y_wall_bot + 1):
                if x in (4, 27) or y == y_wall_bot:
                    col = stone[0]
                else:
                    if nx < -0.45:
                        idx = 4
                    elif nx < 0.05:
                        idx = 3
                    elif nx < 0.52:
                        idx = 2
                    else:
                        idx = 1
                    # Subtle carved fluting along vertical front face
                    if y < y_wall_bot and (x - 6) % 3 == 0:
                        idx = max(1, idx - 1)
                    elif y < y_wall_bot and (x - 5) % 3 == 0 and nx < 0.25:
                        idx = min(5, idx + 1)
                    col = stone[idx]
                put_px(img, x, y, col)

    # Oval top plane of plinth (clearly visible 3/4 top surface)
    top_mask = [[False] * 32 for _ in range(32)]
    for y in range(18, 26):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.6
            dy = (y - 21.4) / 3.25
            if dx * dx + dy * dy <= 1.0:
                top_mask[y][x] = True

    for y in range(18, 26):
        for x in range(4, 28):
            if not top_mask[y][x]:
                continue
            dx = (x - 15.5) / 11.6
            dy = (y - 21.4) / 3.25
            is_upper_edge = (
                not top_mask[y - 1][x]
                or not top_mask[y][x - 1]
                or not top_mask[y][x + 1]
            ) and y <= 21
            is_front_bevel = not top_mask[y + 1][x] and y >= 21
            if is_upper_edge:
                col = stone[0]
            elif is_front_bevel:
                col = stone[6] if dx < -0.15 else (stone[5] if dx < 0.35 else stone[3])
            else:
                light_val = -0.65 * dx - 0.35 * dy
                if light_val > 0.35:
                    col = stone[6]
                elif light_val > -0.18:
                    col = stone[5]
                else:
                    col = stone[4]
            put_px(img, x, y, col)

    # Cast shadow of doves on plinth top surface
    for y in range(20, 24):
        for x in range(8, 26):
            if not top_mask[y][x]:
                continue
            if not top_mask[y + 1][x] or not top_mask[y - 1][x]:
                continue
            sdx = (x - 16.5) / 7.8
            sdy = (y - 21.6) / 1.7
            if sdx * sdx + sdy * sdy <= 1.0:
                put_px(img, x, y, stone[3] if x < 16 else stone[2])

    # 3. Two white marble dove statues touching beaks, heart-shaped breast gap, broad spread tails
    # Left half row spans (mirrored across x = 31 - x for exact symmetry of silhouette)
    left_spans = {
        5: [(11, 13)],
        6: [(10, 14)],
        7: [(9, 15)],
        8: [(9, 15)],
        9: [(8, 12), (15, 15)],   # Beaks dip to cusp at (15..16, 9); heart lobes open at 13..14 & 17..18
        10: [(7, 11)],            # Heart gap width 8: x = 12..19
        11: [(6, 11)],            # Heart gap width 8: x = 12..19
        12: [(5, 11)],            # Heart gap width 8: x = 12..19
        13: [(3, 12)],            # Tail begins spreading; heart gap width 6: x = 13..18
        14: [(2, 13)],            # Broad tail spreads; heart gap width 4: x = 14..17
        15: [(1, 14)],            # Broad tail spreads to x=1; heart gap width 2: x = 15..16
        16: [(1, 15)],            # Lower breasts meet below the heart gap
        17: [(1, 15)],
        18: [(1, 15)],
        19: [(2, 7), (9, 15)],    # Notch at x=8 separates broad fanned tail from perched body
        20: [(3, 6), (10, 15)],
        21: [(11, 15)],
    }

    dove_mask = [[0] * 32 for _ in range(32)]
    for y, spans in left_spans.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                dove_mask[y][x] = 1
                dove_mask[y][31 - x] = 2

    for y in range(4, 23):
        for x in range(0, 32):
            side = dove_mask[y][x]
            if side == 0:
                continue
            is_outline = (
                dove_mask[y - 1][x] == 0
                or dove_mask[y + 1][x] == 0
                or dove_mask[y][x - 1] == 0
                or dove_mask[y][x + 1] == 0
            )
            if is_outline:
                put_px(img, x, y, white[0])
                continue

            if side == 1:
                # Left dove: lit brightly from top-left
                if y <= 9:
                    # Head and beak
                    if (x, y) == (12, 7):
                        col = white[1]  # Carved marble eye
                    elif y <= 7 and x <= 12:
                        col = white[6]
                    elif y == 7 and x >= 13:
                        col = white[5]
                    elif x == 15 and y == 8:
                        col = white[4]  # Touching beak seam left
                    else:
                        col = white[5] if x <= 11 else white[4]
                elif x <= 7 and y >= 13:
                    # Broad spread left fan-tail with radiating carved feather ridges
                    dy_t = y - 15.5
                    dx_t = 7.5 - x
                    angle_band = int(round((dy_t * 1.4 + dx_t * 0.35))) % 2
                    if y <= 15:
                        col = white[6] if angle_band == 0 else white[4]
                    elif y <= 17:
                        col = white[5] if angle_band == 0 else white[2]
                    else:
                        col = white[4] if angle_band == 0 else white[2]
                elif 7 <= x <= 11 and 11 <= y <= 17:
                    # Sculpted folded wing on left dove's upper back/side
                    if y <= 12 and x <= 9:
                        col = white[6]
                    elif x == 11 and 13 <= y <= 17:
                        col = white[2]  # Wing-to-breast sculpted contour
                    elif (x + y) % 3 == 0 and y >= 13:
                        col = white[3]  # Feather groove
                    else:
                        col = white[5]
                else:
                    # Left dove throat, breast, and perched base
                    if y >= 19:
                        col = white[2] if y == 20 else white[3]
                    elif x == 15 and y >= 17:
                        col = white[3]
                    elif y <= 15:
                        col = white[5]
                    else:
                        col = white[4]
            else:
                # Right dove: consistent top-left global lighting (left faces lit, right wings/tail shaded)
                if y <= 9:
                    if (x, y) == (19, 7):
                        col = white[1]  # Carved marble eye
                    elif x == 16 and y == 8:
                        col = white[2]  # Touching beak seam right
                    elif y <= 7 and x <= 19:
                        col = white[6] if (x == 18 and y == 6) else white[5]
                    elif x >= 21:
                        col = white[2]
                    else:
                        col = white[4]
                elif x >= 24 and y >= 13:
                    # Broad spread right fan-tail (shaded slightly deeper toward bottom-right)
                    dy_t = y - 15.5
                    dx_t = x - 23.5
                    angle_band = int(round((dy_t * 1.4 + dx_t * 0.35))) % 2
                    if y <= 15 and x <= 27:
                        col = white[5] if angle_band == 0 else white[3]
                    elif y <= 17:
                        col = white[4] if angle_band == 0 else white[2]
                    else:
                        col = white[3] if angle_band == 0 else white[1]
                elif 20 <= x <= 24 and 11 <= y <= 17:
                    # Sculpted folded wing on right dove
                    if x == 20 and 13 <= y <= 17:
                        col = white[3]  # Inner wing contour facing top-left light
                    elif y <= 12 and x <= 22:
                        col = white[5]
                    elif (31 - x + y) % 3 == 0 and y >= 13:
                        col = white[1] if x >= 23 else white[2]
                    else:
                        col = white[3] if x >= 23 else white[4]
                else:
                    # Right dove inner breast (catches top-left light across heart gap) & base
                    if x == 16 and y >= 17:
                        col = white[1]  # Center separation crease between statues
                    elif y >= 19:
                        col = white[1] if (y == 20 or x >= 20) else white[2]
                    elif x <= 19 and y <= 16:
                        col = white[5]
                    else:
                        col = white[3]

            put_px(img, x, y, col)

    # Extra crisp separation pixel at bottom center seam of the two perched doves
    put_px(img, 15, 20, white[2])
    put_px(img, 16, 20, white[0])

    return img


def draw_single_bronze_bell(
    img,
    cx,
    y_mouth,
    skirt_x0,
    skirt_x1,
    body_x0,
    body_x1,
    y_shoulder,
    collar_x0,
    collar_x1,
    y_collar,
    loop_x0,
    loop_x1,
    y_loop_top,
    hole_x0,
    hole_x1,
    hole_y0,
    hole_y1,
):
    yellow = PAL["yellow"]
    w, h = img.size
    zone = [[0] * w for _ in range(h)]

    # 1. Thick loop handle (4px mask wall -> 1px outer outline + 2px solid bronze + 1px inner hole outline)
    for y in range(y_loop_top, y_collar + 1):
        for x in range(loop_x0, loop_x1 + 1):
            # Round outer upper corners cleanly while preserving full 2px interior bronze wall
            dx_l = x - loop_x0
            dx_r = loop_x1 - x
            dy_t = y - y_loop_top
            if dx_l + dy_t <= 1 or dx_r + dy_t <= 1:
                continue
            if hole_x0 <= x <= hole_x1 and hole_y0 <= y <= hole_y1:
                continue
            zone[y][x] = 1

    # 2. Collar ring resting on bell crown
    for y in range(y_collar, y_shoulder + 1):
        for x in range(collar_x0, collar_x1 + 1):
            zone[y][x] = 2

    # 3. 3/4 dome shoulder, cylindrical waist, and flared bottom skirt
    y_flare_start = y_mouth - 3
    for y in range(y_shoulder, y_mouth + 1):
        if y == y_shoulder:
            rx_cur_0 = body_x0 + 2
            rx_cur_1 = body_x1 - 2
        elif y == y_shoulder + 1:
            rx_cur_0 = body_x0 + 1
            rx_cur_1 = body_x1 - 1
        elif y < y_flare_start:
            rx_cur_0 = body_x0
            rx_cur_1 = body_x1
        else:
            t = (y - y_flare_start + 1) / 3.0
            flare = int(round(t * (body_x0 - skirt_x0)))
            rx_cur_0 = body_x0 - flare
            rx_cur_1 = body_x1 + flare

        half_w = max(1.0, (skirt_x1 - skirt_x0) / 2.0)
        for x in range(rx_cur_0, rx_cur_1 + 1):
            nx = (x - cx) / half_w
            # Curved 3/4 mouth rim: sides curve up by 1-2px relative to front center
            rim_lift = int(round(1.6 * (1.0 - math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx))))))
            if y <= y_mouth - rim_lift:
                zone[y][x] = 3

    # Render bell with watertight dark-bronze material outline
    body_half = max(1.0, (body_x1 - body_x0) / 2.0)
    skirt_half = max(1.0, (skirt_x1 - skirt_x0) / 2.0)
    y_band = (y_shoulder + y_flare_start) // 2 + 1

    for y in range(h):
        for x in range(w):
            z = zone[y][x]
            if z == 0:
                continue
            is_outline = (
                x == 0
                or x == w - 1
                or y == 0
                or y == h - 1
                or zone[y - 1][x] == 0
                or zone[y + 1][x] == 0
                or zone[y][x - 1] == 0
                or zone[y][x + 1] == 0
            )
            if is_outline:
                put_px(img, x, y, yellow[0])
                continue

            if z == 1:
                # Thick cast-bronze loop handle shading (lit from top-left)
                lnx = (x - cx) / max(1.0, (loop_x1 - loop_x0) / 2.0)
                lny = (y - (y_loop_top + y_collar) / 2.0) / max(1.0, (y_collar - y_loop_top) / 2.0)
                if lny < -0.25 and lnx < 0.25:
                    col = yellow[5] if lnx < -0.15 else yellow[4]
                elif lnx < -0.2:
                    col = yellow[4] if lny < 0.35 else yellow[3]
                elif lnx < 0.3:
                    col = yellow[3]
                else:
                    col = yellow[2] if lny < 0.0 else yellow[1]
                put_px(img, x, y, col)

            elif z == 2:
                # Elliptical bronze collar ring
                cnx = (x - cx) / max(1.0, (collar_x1 - collar_x0) / 2.0)
                if y == y_collar and zone[y - 1][x] == 1:
                    col = yellow[1]  # Neck seam under loop
                elif cnx < -0.25:
                    col = yellow[5]
                elif cnx < 0.25:
                    col = yellow[4]
                else:
                    col = yellow[2]
                put_px(img, x, y, col)

            else:
                # Dome shoulder, engraved waist ring, and flared skirt
                cur_half = skirt_half if y >= y_flare_start else body_half
                nx = (x - cx) / cur_half

                # 3/4 curved horizontal decorative band around mid-body
                band_curve = int(round(0.9 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))))
                is_groove = (y == y_band + band_curve - 1) and (y > y_shoulder + 2)
                is_bead = (y == y_band + band_curve) and (y > y_shoulder + 2)

                # Base metallic cylinder shading with specular highlight + right rim bounce light
                if nx < -0.62:
                    idx = 3
                elif nx < -0.32:
                    idx = 5
                elif nx < -0.05:
                    idx = 4
                elif nx < 0.32:
                    idx = 3
                elif nx < 0.68:
                    idx = 2
                elif nx < 0.86:
                    idx = 1
                else:
                    idx = 2  # Subtle metallic bounce light next to right dark outline

                # Top 3/4 dome shoulder catches extra top-left overhead light
                if y <= y_shoulder + 2:
                    if nx < 0.15:
                        idx = min(5, idx + 1)
                    if y == y_shoulder + 1 and -0.55 <= nx <= -0.1:
                        idx = 5

                # Decorative engraved waist band
                if is_groove:
                    idx = max(1, idx - 2)
                elif is_bead:
                    idx = min(5, idx + 1)

                # Flared skirt lip highlight just above mouth outline
                if zone[y + 1][x] == 0 or (y + 2 < h and zone[y + 2][x] == 0 and y >= y_flare_start):
                    if -0.65 <= nx <= 0.05 and zone[y + 1][x] != 0:
                        idx = min(5, idx + 1)

                put_px(img, x, y, yellow[idx])


def draw_handbell_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    red = PAL["red"]
    asphalt = PAL["asphalt"]

    # 1. Floor contact shadow under bench legs and low bench span
    draw.rectangle([3, 28, 11, 30], fill=asphalt[1])
    draw.rectangle([4, 29, 10, 29], fill=asphalt[0])
    draw.rectangle([37, 28, 45, 30], fill=asphalt[1])
    draw.rectangle([38, 29, 43, 29], fill=asphalt[0])
    draw.rectangle([10, 29, 38, 30], fill=asphalt[1])
    draw.rectangle([12, 29, 36, 29], fill=asphalt[0])

    # 2. Low red lacquered bench in strict 3/4 top-down view
    # Peeking back legs
    draw.rectangle([3, 24, 6, 28], fill=red[0])
    draw.rectangle([4, 25, 5, 27], fill=red[1])
    draw.rectangle([41, 24, 44, 28], fill=red[0])
    draw.rectangle([42, 25, 43, 27], fill=red[1])

    # Recessed low horizontal stretcher rail under the bench apron (y=26..27, leaving air gap at y=28)
    draw.rectangle([9, 26, 38, 26], fill=red[1])
    draw.rectangle([9, 27, 38, 27], fill=red[0])

    # Stout front-left and front-right legs
    draw.rectangle([5, 25, 9, 29], fill=red[0])
    for y in range(26, 29):
        put_px(img, 6, y, red[4])
        put_px(img, 7, y, red[3])
        put_px(img, 8, y, red[2])
    for x in range(6, 9):
        put_px(img, x, 25, red[1])  # Overhang shadow under bench apron

    draw.rectangle([38, 25, 42, 29], fill=red[0])
    for y in range(26, 29):
        put_px(img, 39, y, red[3])
        put_px(img, 40, y, red[2])
        put_px(img, 41, y, red[1])
    for x in range(39, 42):
        put_px(img, x, 25, red[1])

    # Bench top plane (y=16..22, widening slightly toward viewer for true 3/4 perspective)
    row_spans = {
        16: (4, 43),
        17: (4, 43),
        18: (4, 43),
        19: (3, 44),
        20: (3, 44),
        21: (2, 45),
        22: (2, 45),
    }
    for y, (x0, x1) in row_spans.items():
        put_px(img, x0, y, red[0])
        put_px(img, x1, y, red[0])
        if y == 16:
            for x in range(x0, x1 + 1):
                put_px(img, x, y, red[0])
        elif y == 22:
            # Bright front top-edge bevel highlight
            for x in range(x0 + 1, x1):
                col = red[5] if x < 24 else (red[4] if x < 37 else red[3])
                put_px(img, x, y, col)
        else:
            for x in range(x0 + 1, x1):
                if x < 18:
                    col = red[4]
                elif x < 34:
                    col = red[4] if (y in (18, 20) and (x + y) % 5 != 0) else red[3]
                elif x < 41:
                    col = red[3]
                else:
                    col = red[2]
                # Subtle horizontal lacquer woodgrain lines
                if y == 18 and 9 <= x <= 20:
                    col = red[5]
                elif y == 19 and 28 <= x <= 39:
                    col = red[2]
                put_px(img, x, y, col)

    # Bench front apron face (y=23..25)
    for y in range(23, 26):
        put_px(img, 2, y, red[0])
        put_px(img, 45, y, red[0])
        for x in range(3, 45):
            if y == 25:
                put_px(img, x, y, red[0])
            else:
                if x < 16:
                    col = red[3] if y == 23 else red[2]
                elif x < 33:
                    col = red[2]
                else:
                    col = red[2] if y == 23 else red[1]
                # Carved recessed panel accents along front apron
                if y == 24 and (8 <= x <= 14 or 20 <= x <= 27 or 33 <= x <= 39):
                    col = red[1]
                elif y == 23 and x in (8, 20, 33):
                    col = red[4] if x < 25 else red[3]
                put_px(img, x, y, col)

    # Cast shadows of the three standing bronze handbells onto the red bench top
    bell_shadows = [
        (14.0, 20.2, 6.8, 1.5),
        (24.5, 21.0, 7.2, 1.5),
        (36.0, 21.0, 7.6, 1.5),
    ]
    for scx, scy, srx, sry in bell_shadows:
        for y in range(17, 23):
            x0, x1 = row_spans[y]
            for x in range(x0 + 1, x1):
                dx = (x - scx) / srx
                dy = (y - scy) / sry
                if dx * dx + dy * dy <= 1.0:
                    put_px(img, x, y, red[2] if y == 22 else red[1])

    # 3. Three bronze handbells standing mouth-down, flared skirts overlapping, handles stepping up
    # Bell 1 (Left, shortest: handle top y=7, flared mouth x=6..19 at y=20)
    draw_single_bronze_bell(
        img,
        cx=12.5,
        y_mouth=20,
        skirt_x0=6,
        skirt_x1=19,
        body_x0=8,
        body_x1=17,
        y_shoulder=14,
        collar_x0=10,
        collar_x1=15,
        y_collar=13,
        loop_x0=8,
        loop_x1=17,
        y_loop_top=7,
        hole_x0=12,
        hole_x1=13,
        hole_y0=11,
        hole_y1=12,
    )

    # Bell 2 (Center, medium: handle top y=4, flared mouth x=16..30 at y=21, overlaps Bell 1 at x=16..19)
    draw_single_bronze_bell(
        img,
        cx=23.0,
        y_mouth=21,
        skirt_x0=16,
        skirt_x1=30,
        body_x0=18,
        body_x1=28,
        y_shoulder=12,
        collar_x0=20,
        collar_x1=26,
        y_collar=11,
        loop_x0=18,
        loop_x1=28,
        y_loop_top=4,
        hole_x0=22,
        hole_x1=24,
        hole_y0=8,
        hole_y1=10,
    )

    # Bell 3 (Right, tallest: handle top y=1, flared mouth x=27..42 at y=21, overlaps Bell 2 at x=27..30)
    draw_single_bronze_bell(
        img,
        cx=34.5,
        y_mouth=21,
        skirt_x0=27,
        skirt_x1=42,
        body_x0=29,
        body_x1=40,
        y_shoulder=10,
        collar_x0=31,
        collar_x1=38,
        y_collar=9,
        loop_x0=29,
        loop_x1=40,
        y_loop_top=1,
        hole_x0=33,
        hole_x1=36,
        hole_y0=5,
        hole_y1=8,
    )

    return img


def draw_sunflower_prayer_rug():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    cx, cy = 15.5, 13.4
    fx, fy = 1.0, 0.78

    # 1. Build mask for the 7 flat foreshortened broad ochre petals + center
    flat_mask = [[False] * 32 for _ in range(32)]
    petal_idx_map = [[-1] * 32 for _ in range(32)]
    notch_dist_map = [[1.0] * 32 for _ in range(32)]
    rad_ratio_map = [[0.0] * 32 for _ in range(32)]

    for y in range(1, 30):
        for x in range(1, 31):
            dx = (x - cx) / fx
            dy = (y - cy) / fy
            r = math.hypot(dx, dy)
            theta = math.atan2(dy, dx)  # -pi..pi; +pi/2 is South (nearest petal)

            # Map angle into 8 petals centered at multiples of pi/4 (0=E, 1=SE, 2=S, 3=SW, 4=W, 5=NW, 6=N, 7=NE)
            sector_pos = (theta / (math.pi / 4.0)) % 8.0
            p_idx = int(math.floor(sector_pos + 0.5)) % 8
            # d goes from 0.0 at petal centerline to 1.0 at the notch between adjacent petals
            d = abs(((theta / (math.pi / 4.0) + 0.5) % 1.0) - 0.5) * 2.0

            # Broad, full rounded cloth petal profile with crisp V-notches
            profile = 1.0 - (d ** 1.85)
            r_max = 10.7 + 4.15 * profile

            petal_idx_map[y][x] = p_idx
            notch_dist_map[y][x] = 1.0 - d
            rad_ratio_map[y][x] = r / max(0.01, r_max)

            # South petal (p_idx == 2) is sculpted separately with upward 3D lift
            if p_idx != 2 and r <= r_max:
                flat_mask[y][x] = True
            elif p_idx == 2 and r <= 8.5:
                flat_mask[y][x] = True

    # 2. Ground contact shadow under flat petals
    for y in range(1, 30):
        for x in range(1, 31):
            if flat_mask[y][x] and y + 1 < 32 and not flat_mask[y + 1][x]:
                if y >= 13:
                    put_px(img, x, y + 1, asphalt[1])

    # 3. Deep shadow cavern & floor cast shadow underneath the lifted nearest (South) petal
    # Floor shadow follows the flat floor ellipse down to y=29, while the lifted braid arches up to y=25!
    south_braid_top = {
        10: 21, 11: 22, 12: 23, 13: 23,
        14: 22, 15: 22, 16: 22, 17: 22,
        18: 23, 19: 23, 20: 22, 21: 21,
    }
    south_braid_bot = {
        10: 23, 11: 25, 12: 26, 13: 26,
        14: 25, 15: 25, 16: 25, 17: 25,
        18: 26, 19: 26, 20: 25, 21: 23,
    }
    south_shadow_bot = {
        10: 24, 11: 27, 12: 28, 13: 28,
        14: 29, 15: 29, 16: 29, 17: 29,
        18: 28, 19: 28, 20: 27, 21: 24,
    }
    for x in range(10, 22):
        yb = south_braid_bot[x]
        ys = south_shadow_bot[x]
        for y in range(yb + 1, ys + 1):
            # Deep dark shadow gap right under the lifted braided edge, softer edge on floor
            put_px(img, x, y, asphalt[1] if y == ys else asphalt[0])

    # 4. Render the 7 flat broad ochre cloth petals with braided perimeter trim & radial notch seams
    for y in range(1, 30):
        for x in range(1, 31):
            if not flat_mask[y][x]:
                continue
            is_outline = (
                not flat_mask[y - 1][x]
                or not flat_mask[y + 1][x]
                or not flat_mask[y][x - 1]
                or not flat_mask[y][x + 1]
            )
            if is_outline:
                put_px(img, x, y, yellow[0])
                continue

            p_idx = petal_idx_map[y][x]
            nd = notch_dist_map[y][x]
            rr = rad_ratio_map[y][x]

            # Check if within outer braided trim band (1px on upper petals, 2px on lower-side petals)
            near_outer_1 = (
                not flat_mask[y - 2][x] if y >= 2 else True
            ) or (
                not flat_mask[y + 2][x] if y <= 29 else True
            ) or (
                not flat_mask[y][x - 2] if x >= 2 else True
            ) or (
                not flat_mask[y][x + 2] if x <= 29 else True
            )

            # Base directional lighting by petal orientation (top-left lit, bottom-right shaded)
            if p_idx in (4, 5, 6):      # W, NW, N (facing top-left light)
                base_idx = 4
            elif p_idx in (3, 7):       # SW, NE (cross-lit)
                base_idx = 3
            else:                       # E, SE (shaded side)
                base_idx = 3 if rr < 0.72 else 2

            if nd < 0.13 and rr > 0.48:
                # Crisp dark crease separating adjacent petals right down to the brown center mat
                idx = 1 if rr > 0.72 else 2
            elif near_outer_1 and rr > 0.78:
                # Braided trim border around outer edge of petals
                twist = (x + y) % 2
                if p_idx in (4, 5, 6):
                    idx = 5 if twist == 0 else 3
                elif p_idx in (3, 7):
                    idx = 4 if twist == 0 else 2
                else:
                    idx = 3 if twist == 0 else 1
            else:
                # Quilted broad cloth shading with subtle central petal highlight ridge
                idx = base_idx
                if nd > 0.72 and 0.58 < rr < 0.84:
                    idx = min(5, idx + 1)
                elif nd < 0.28 and rr > 0.55:
                    idx = max(1, idx - 1)

            put_px(img, x, y, yellow[idx])

    # 5. Render the nearest (South) ochre petal arching up into its thick 3D braided edge
    for x in range(10, 22):
        y_top_cloth = 17
        y_btop = south_braid_top[x]
        y_bbot = south_braid_bot[x]

        for y in range(y_top_cloth, y_bbot + 1):
            # Side outlines of the South petal where it meets SW and SE notches
            if (x == 10 or x == 21) and y >= 21:
                if y == y_bbot or (x == 10 and y >= 22) or (x == 21 and y >= 22):
                    put_px(img, x, y, yellow[0])
                    continue

            if y == y_bbot:
                # Crisp dark outline along the bottom of the lifted braided edge
                put_px(img, x, y, yellow[0])
            elif y >= y_btop:
                # Thick 3-row diagonal plaited rope braid lifting the petal!
                dy_b = y - y_btop
                phase = (x + dy_b) % 3
                on_right = x >= 18
                if phase == 0:
                    # Diagonal braid twist furrow
                    idx = 1 if (on_right or dy_b >= 2) else 2
                elif phase == 1:
                    # Rounded golden cord body
                    idx = 3 if (on_right or dy_b >= 2) else 4
                else:
                    # Upper-left sunlit crest of each braided twist
                    if dy_b == 0 and x <= 18:
                        idx = 5
                    elif dy_b == 1 and not on_right:
                        idx = 4
                    else:
                        idx = 3
                put_px(img, x, y, yellow[idx])
            elif y == y_btop - 1:
                # Stitched tuck seam right behind the thick raised braided lip
                put_px(img, x, y, yellow[2] if 12 <= x <= 18 else yellow[1])
            else:
                # Ochre petal cloth rising up from beneath the flat brown mat toward the lifted braid
                if x in (10, 21) and y >= 19:
                    idx = 1  # Notch crease separating South petal from SW and SE petals
                elif y == y_btop - 2 and 12 <= x <= 18:
                    idx = 5 if 13 <= x <= 16 else 4  # Upward-facing cloth swell catching light
                elif y == 18:
                    idx = 2  # Subtle contact shade right around the brown mat edge
                else:
                    idx = 4 if x <= 16 else 3
                put_px(img, x, y, yellow[idx])

    # Clean 1px outer outline connection on the lifted petal's left/right cheeks (x=11, 20 at y=25)
    put_px(img, 10, 22, yellow[0])
    put_px(img, 21, 22, yellow[0])
    put_px(img, 11, 25, yellow[0])
    put_px(img, 20, 25, yellow[0])

    # 6. Round brown prayer mat resting flat inside the eight ochre petals (foreshortened 3/4 ellipse)
    mat_cx, mat_cy = 15.5, 13.0
    mat_rx, mat_ry = 7.3, 5.2
    mat_mask = [[False] * 32 for _ in range(32)]
    for y in range(7, 20):
        for x in range(7, 25):
            dx = (x - mat_cx) / mat_rx
            dy = (y - mat_cy) / mat_ry
            if dx * dx + dy * dy <= 1.0:
                mat_mask[y][x] = True

    for y in range(7, 20):
        for x in range(7, 25):
            if not mat_mask[y][x]:
                continue
            is_outline = (
                not mat_mask[y - 1][x]
                or not mat_mask[y + 1][x]
                or not mat_mask[y][x - 1]
                or not mat_mask[y][x + 1]
            )
            if is_outline:
                put_px(img, x, y, wood[0])
                continue

            dx = (x - mat_cx) / mat_rx
            dy = (y - mat_cy) / mat_ry
            nr = math.hypot(dx, dy)
            light = -0.6 * dx - 0.5 * dy

            # Front 1px plush mat rim thickness along bottom arc
            if not mat_mask[y + 2][x] and dy > 0.45:
                col = wood[2] if dx < 0.0 else wood[1]
            # Decorative concentric stitched prayer-mat ring
            elif 0.62 <= nr <= 0.77:
                if light > 0.22:
                    col = wood[6] if (x + y) % 2 == 0 else wood[5]
                elif light > -0.2:
                    col = wood[5] if (x + y) % 2 == 0 else wood[4]
                else:
                    col = wood[3] if (x + y) % 2 == 0 else wood[2]
            # Subtle central woven medallion motif
            elif nr < 0.22:
                col = wood[5] if (x + y) % 2 == 0 else wood[4]
            else:
                # Tactile cross-woven brown mat field shaded from top-left to bottom-right
                weave = (x + y) % 2
                if light > 0.3:
                    col = wood[5] if weave == 0 else wood[4]
                elif light > -0.15:
                    col = wood[4] if weave == 0 else wood[3]
                else:
                    col = wood[3] if weave == 0 else wood[2]

            put_px(img, x, y, col)

    return img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-dove-pair-statue", (32, 32), draw_dove_pair_statue()),
        ("fa-temple-handbell-bench", (48, 32), draw_handbell_bench()),
        ("fa-temple-sunflower-prayer-rug", (32, 32), draw_sunflower_prayer_rug()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()