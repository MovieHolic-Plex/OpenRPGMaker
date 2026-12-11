import math
import os
from pathlib import Path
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


def c(ramp, idx):
    return hex_to_rgba(PALETTE[ramp][idx], 255)


ALLOWED_RGB = {
    (int(h.lstrip("#")[0:2], 16), int(h.lstrip("#")[2:4], 16), int(h.lstrip("#")[4:6], 16))
    for shades in PALETTE.values()
    for h in shades
}


def put_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def fill_span(img, y, x0, x1, color):
    for x in range(x0, x1 + 1):
        put_px(img, x, y, color)


def is_edge(mask, x, y, w, h):
    if not mask[y][x]:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: invalid alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at pixel {idx}")


def draw_crocus_thread_hamper():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    P0 = c("ink", 0)       # #1a1226 outline
    P1 = c("ink", 1)       # #2b203f deep purple cavity / shadow
    P2 = c("rooftile", 1)  # #562945 rich plum dark shade
    P3 = c("ink", 2)       # #3d2f52 dark violet
    P4 = c("concrete", 1)  # #544c68 mid-dark violet
    P5 = c("navy", 4)      # #5a68a8 vibrant crocus violet
    P6 = c("navy", 5)      # #8690c4 bright crocus lavender
    P7 = c("white", 2)     # #b4b0be light lilac rim
    P8 = c("white", 3)     # #d0ccd4 specular petal highlight

    C0 = c("cream", 0)     # #5e4f5c yarn dark outline
    C1 = c("cream", 1)     # #857466 deep yarn groove
    C2 = c("cream", 2)     # #ab9a78 yarn shadow
    C3 = c("cream", 3)     # #cdbd92 yarn mid
    C4 = c("cream", 4)     # #e4d6a8 yarn lit
    C5 = c("cream", 5)     # #f2e8c4 yarn bright
    C6 = c("cream", 6)     # #faf3dc yarn highlight

    S0 = c("asphalt", 0)   # #1c1a2c core shadow
    S1 = c("pavement", 0)  # #2a2640 soft outer shadow

    # 1. Opaque contact shadow at base
    for y in range(27, 31):
        for x in range(5, 27):
            dx = (x - 15.5) / 10.8
            dy = (y - 28.6) / 2.1
            d = dx * dx + dy * dy
            if d <= 1.0:
                put_px(img, x, y, S0 if d < 0.55 else S1)

    # 2. Rear/side flaring crocus petals (Petal 1 = top-left, Petal 2 = top-right)
    left_spans = {
        3: (5, 10),
        4: (4, 12),
        5: (3, 14),
        6: (2, 15),
        7: (2, 15),
        8: (2, 15),
        9: (2, 15),
        10: (2, 15),
        11: (2, 15),
        12: (2, 15),
        13: (3, 15),
        14: (3, 15),
        15: (3, 15),
        16: (4, 15),
        17: (4, 15),
        18: (4, 15),
        19: (5, 15),
        20: (5, 15),
        21: (5, 15),
        22: (6, 15),
        23: (6, 15),
        24: (7, 15),
        25: (7, 15),
        26: (8, 15),
    }
    right_spans = {y: (31 - x1, 31 - x0) for y, (x0, x1) in left_spans.items()}

    back_mask = [[False] * w for _ in range(h)]
    for y, (x0, x1) in left_spans.items():
        for x in range(x0, x1 + 1):
            back_mask[y][x] = True
    for y, (x0, x1) in right_spans.items():
        for x in range(x0, x1 + 1):
            back_mask[y][x] = True

    # Fill rear cavity & shade left and right petals
    for y in range(3, 27):
        for x in range(2, 30):
            if not back_mask[y][x]:
                continue
            if is_edge(back_mask, x, y, w, h):
                put_px(img, x, y, P0)
                continue

            if x <= 15:
                x0, _ = left_spans[y]
                edge_dist = x - x0
                # Rolled outer-left lit margin vs concave inner purple throat
                if y <= 5:
                    col = P7 if x <= 8 else P5
                elif edge_dist == 1:
                    col = P7 if y <= 12 else (P6 if y <= 18 else P5)
                elif edge_dist == 2:
                    col = P6 if y <= 14 else (P5 if y <= 21 else P4)
                elif edge_dist == 3:
                    col = P5 if y <= 11 else P4
                else:
                    # Deep inner crocus cup behind yarn
                    col = P3 if y <= 7 else (P2 if (x + y) % 3 == 0 else P1)
                put_px(img, x, y, col)
            else:
                _, x1 = right_spans[y]
                edge_dist = x1 - x
                # Right petal: inner top-right catches top-left light, outer-right turns into shadow
                if y <= 5:
                    col = P6 if x <= 24 else P5
                elif edge_dist == 1:
                    col = P3 if y <= 11 else (P2 if y <= 19 else P1)
                elif edge_dist == 2:
                    col = P5 if y <= 10 else (P4 if y <= 16 else P2)
                elif edge_dist <= 5 and y <= 11:
                    col = P6 if (y <= 8 and x >= 22) else P5
                else:
                    col = P3 if y <= 8 else P1
                put_px(img, x, y, col)

    # Central seam between Left and Right rear petals at top cleft
    for y in range(6, 10):
        put_px(img, 15, y, P0 if y == 6 else P1)
        put_px(img, 16, y, P1)

    # Specular gleam on top-left crocus petal tip
    put_px(img, 5, 4, P8)
    put_px(img, 6, 4, P8)
    put_px(img, 4, 5, P8)

    # 3. Two large cream yarn balls nestled at the top
    def draw_yarn_ball(cx, cy, r, phase, is_left):
        bmask = [[False] * w for _ in range(h)]
        for y in range(h):
            for x in range(w):
                dx = x - cx
                dy = y - cy
                if dx * dx + dy * dy <= r * r:
                    bmask[y][x] = True

        yarn_ramp = [C1, C2, C3, C4, C5, C6]
        for y in range(h):
            for x in range(w):
                if not bmask[y][x]:
                    continue
                if is_edge(bmask, x, y, w, h):
                    # Soft dark cream outline on outer top, deeper crease against neighbor
                    if y <= 6:
                        put_px(img, x, y, C0)
                    elif not is_left and x <= cx - r + 2:
                        put_px(img, x, y, C0)
                    else:
                        put_px(img, x, y, C1 if (x < cx and y < cy) else C0)
                    continue

                nx = (x - cx) / r
                ny = (y - cy) / r
                nz = math.sqrt(max(0.0, 1.0 - nx * nx - ny * ny))
                # Top-left light
                light = -0.58 * nx - 0.62 * ny + 0.53 * nz
                idx = int((light + 0.65) / 1.55 * 5.4)
                idx = max(0, min(5, idx))

                # Crossing wound-yarn wrap grooves
                if (nx - ny * 0.45) > 0.15:
                    wrap = (x * 0.85 + y * 0.95 + phase) % 2.8
                else:
                    wrap = (x * 0.9 - y * 0.85 + phase) % 2.7
                if wrap < 0.78:
                    idx = max(0, idx - 1)
                elif wrap > 2.15 and idx < 5 and light > 0.1:
                    idx = min(5, idx + 1)

                put_px(img, x, y, yarn_ramp[idx])

    # Right ball drawn first, left ball overlapping 1px cleanly
    draw_yarn_ball(20.2, 11.0, 5.3, 1.1, False)
    draw_yarn_ball(11.0, 10.6, 5.6, 0.3, True)

    # Reinforce center crevice shadow between the two yarn balls
    for y in range(8, 15):
        if img.getpixel((16, y))[3] == 255:
            put_px(img, 16, y, C0 if y >= 11 else C1)

    # 4. Front-center crocus petal (Petal 3) & squat hamper base
    # Squat lower hamper sides connecting rear petals into base
    base_spans = {
        21: (5, 26),
        22: (6, 25),
        23: (6, 25),
        24: (7, 24),
        25: (7, 24),
        26: (8, 23),
        27: (9, 22),
        28: (11, 20),
    }
    for y, (x0, x1) in base_spans.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                put_px(img, x, y, P0)
            elif x <= 11:
                put_px(img, x, y, P4 if x <= x0 + 2 else P3)
            elif x >= 20:
                put_px(img, x, y, P1 if x >= x1 - 2 else P2)
            else:
                put_px(img, x, y, P2)

    # Front crocus petal overlapping the two side petals across the front face
    front_spans = {
        13: (12, 19),
        14: (9, 22),
        15: (7, 24),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (7, 24),
        22: (7, 24),
        23: (8, 23),
        24: (8, 23),
        25: (9, 22),
        26: (10, 21),
        27: (11, 20),
    }
    fmask = [[False] * w for _ in range(h)]
    for y, (x0, x1) in front_spans.items():
        for x in range(x0, x1 + 1):
            fmask[y][x] = True

    # Cast shadow from front lip onto yarn just behind lip
    for x in range(9, 23):
        top_y = 13 if 12 <= x <= 19 else 14
        if img.getpixel((x, top_y - 1))[3] == 255 and x not in (18, 19):
            prev = img.getpixel((x, top_y - 1))
            if prev in (C4, C5, C6):
                put_px(img, x, top_y - 1, C3)

    for y in range(13, 28):
        x0, x1 = front_spans[y]
        for x in range(x0, x1 + 1):
            if is_edge(fmask, x, y, w, h):
                # Crisp dark purple seam separating front petal from yarn & side petals
                put_px(img, x, y, P0)
                continue

            # Rolled upper petal lip highlight
            is_lip = not fmask[y - 1][x] or not fmask[y - 2][x]
            nx = (x - 15.5) / 10.0
            ny = (y - 19.5) / 8.0
            light = -0.55 * nx - 0.55 * ny + 0.45

            if not fmask[y - 1][x]:
                col = P8 if x <= 14 else (P7 if x <= 18 else P6)
            elif is_lip and y <= 16:
                col = P7 if x <= 13 else (P6 if x <= 18 else P5)
            else:
                if light > 0.58:
                    col = P6
                elif light > 0.34:
                    col = P5
                elif light > 0.12:
                    col = P4
                elif light > -0.10:
                    col = P3
                elif light > -0.28:
                    col = P2
                else:
                    col = P1

                # Curved botanical petal ribs converging toward base
                t = (27.0 - y) / 14.0
                rib_left = 15.5 - (3.2 + 2.2 * t)
                rib_mid = 15.5
                rib_right = 15.5 + (3.2 + 2.2 * t)
                if y >= 16 and y <= 25:
                    if abs(x - rib_left) < 0.48:
                        col = P6 if y <= 20 else P5
                    elif abs(x - rib_mid) < 0.45:
                        col = P4 if y <= 21 else P3
                    elif abs(x - rib_right) < 0.48:
                        col = P3 if y <= 20 else P2

                # Squat woven/gathered base band
                if y == 26:
                    col = P2 if x <= 17 else P1

            put_px(img, x, y, col)

    # Re-apply bright lip bevel right below the top dark outline of front petal
    for x in range(8, 24):
        for y in range(13, 17):
            if fmask[y][x] and not fmask[y - 1][x]:
                put_px(img, x, y, P0)
                if fmask[y + 1][x]:
                    put_px(img, x, y + 1, P7 if x <= 15 else (P6 if x <= 20 else P5))
                break

    # 5. Cream yarn strand crossing over the front lip
    strand_shadow = [
        (20, 14), (19, 15), (18, 16), (17, 17), (16, 18),
        (15, 19), (14, 20), (13, 21), (12, 22), (11, 23), (12, 23),
    ]
    for sx, sy in strand_shadow:
        if fmask[sy][sx]:
            put_px(img, sx, sy, P0 if sy <= 16 else P1)

    strand_thickness = [
        (19, 12, C3), (19, 13, C4), (19, 14, C3), (18, 15, C3),
        (17, 16, C3), (16, 17, C3), (15, 18, C3), (14, 19, C2),
        (13, 20, C2), (12, 21, C2), (11, 22, C3), (12, 22, C2),
    ]
    for sx, sy, scol in strand_thickness:
        put_px(img, sx, sy, scol)

    strand_core = [
        (18, 11, C5), (18, 12, C6), (18, 13, C6), (18, 14, C6),
        (17, 14, C6), (17, 15, C5), (16, 16, C5), (15, 17, C5),
        (14, 18, C5), (13, 19, C4), (12, 20, C5), (11, 20, C5),
        (10, 21, C5), (10, 22, C4),
    ]
    for sx, sy, scol in strand_core:
        put_px(img, sx, sy, scol)

    # Small dark yarn outline flanking the strand where it crosses the lip edge
    put_px(img, 17, 13, P0)
    put_px(img, 20, 13, P0)

    draw.point([], fill=None)
    return img


def draw_maple_wing_rocking_footrest():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    A0 = c("floorwood", 0)  # #3c1e24 amber dark outline
    A1 = c("floorwood", 1)  # #5c3020 deep amber shadow
    A2 = c("orange", 1)     # #783420 dark warm amber
    A3 = c("orange", 2)     # #a85420 mid rich amber
    A4 = c("orange", 3)     # #d07a2c bright amber
    A5 = c("orange", 4)     # #e8a448 golden amber top plane
    A6 = c("orange", 5)     # #f6cc7c glowing amber vein / curled rim
    A7 = c("yellow", 5)     # #f8eca0 top-left glint

    W0 = c("wood", 0)       # #1e1420 wood rocker outline
    W1 = c("wood", 1)       # #33202a deep rocker shadow
    W2 = c("wood", 2)       # #4a2e2c dark walnut rocker
    W3 = c("wood", 3)       # #633f2e mid walnut rocker
    W4 = c("wood", 4)       # #7e5536 lit wood rocker
    W5 = c("wood", 5)       # #9b6f44 rocker top bevel

    S0 = c("asphalt", 0)    # #1c1a2c contact shadow core
    S1 = c("pavement", 0)   # #2a2640 contact shadow edge

    # 1. Contact shadow beneath the single curved rocker
    fill_span(img, 14, 7, 24, S1)
    fill_span(img, 14, 10, 21, S0)
    fill_span(img, 15, 9, 22, S1)
    fill_span(img, 15, 12, 19, S0)

    # 2. Single curved wooden rocker spanning x=4..27 underneath, plus center cradle
    rocker_cols = {
        4: (8, 10),
        5: (9, 11),
        6: (9, 11),
        7: (10, 12),
        8: (10, 12),
        9: (11, 13),
        10: (11, 13),
        11: (12, 14),
        12: (12, 14),
        13: (12, 14),
        14: (12, 14),
        15: (12, 14),
    }
    for x in range(4, 16):
        rx = 31 - x
        rocker_cols[rx] = rocker_cols[x]

    rmask = [[False] * w for _ in range(h)]
    for x, (y0, y1) in rocker_cols.items():
        for y in range(y0, y1 + 1):
            rmask[y][x] = True
    # Central cradle post under the joined round seed ends (x=13..18, y=10..12)
    for x in range(13, 19):
        for y in range(10, 13):
            rmask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not rmask[y][x]:
                continue
            if y == 14 or not rmask[y + 1][x] or x in (4, 27):
                put_px(img, x, y, W0)
            elif x in (13, 18) and y <= 11:
                put_px(img, x, y, W0)
            elif not rmask[y - 1][x]:
                # Lit top edge of the single curved rocker visible in the arch gaps
                put_px(img, x, y, W5 if x <= 12 else (W4 if x <= 22 else W3))
            else:
                if 13 <= x <= 18 and y <= 11:
                    put_px(img, x, y, W2 if x <= 15 else W1)
                else:
                    put_px(img, x, y, W3 if x <= 14 else (W2 if x <= 21 else W1))

    # 3. Two maple-seed wings curling up at broad outer tips + joined round seed ends
    # Column vertical spans (y0..y1) for left half x=1..15, mirrored to x=16..30
    wing_half = {
        1: (2, 5),   # Rolled curling broad wing tip edge
        2: (1, 7),   # High curled outer wing tip
        3: (1, 7),
        4: (1, 8),
        5: (1, 8),
        6: (2, 8),   # Broad spatulate samara blade
        7: (2, 8),
        8: (3, 8),
        9: (3, 9),
        10: (4, 9),  # Narrowing neck entering round seed pod
        11: (5, 9),
        12: (5, 10), # Left round seed end (x=12..15)
        13: (5, 10),
        14: (5, 10),
        15: (5, 10), # Center join with right round seed end (x=16..19)
    }
    wing_cols = {}
    for x, span in wing_half.items():
        wing_cols[x] = span
        wing_cols[31 - x] = span

    wmask = [[False] * w for _ in range(h)]
    for x, (y0, y1) in wing_cols.items():
        for y in range(y0, y1 + 1):
            wmask[y][x] = True

    # Slight V-notch at top & bottom of central seed seam (x=15..16) so twin round ends read clearly
    wmask[5][15] = True
    wmask[5][16] = True

    for y in range(h):
        for x in range(w):
            if not wmask[y][x]:
                continue
            y0, y1 = wing_cols[x]
            if is_edge(wmask, x, y, w, h):
                # Top-left curled wing tip catches warm dark/mid outline; bottom/right uses A0
                if y == y0 and 2 <= x <= 5:
                    put_px(img, x, y, A1)
                else:
                    put_px(img, x, y, A0)
                continue

            # Region A: Two joined round seed ends (x=12..15 and x=16..19)
            if 12 <= x <= 19:
                cx = 13.6 if x <= 15 else 17.8
                cy = 7.3
                dx = (x - cx) / 2.3
                dy = (y - cy) / 2.6
                if x in (15, 16) and y >= 6:
                    # Distinct center join seam between the two round seed pods
                    col = A1 if x == 15 else A2
                else:
                    lval = -0.55 * dx - 0.65 * dy + 0.45
                    if lval > 0.72:
                        col = A6
                    elif lval > 0.42:
                        col = A5
                    elif lval > 0.12:
                        col = A4
                    elif lval > -0.18:
                        col = A3
                    else:
                        col = A2 if x <= 15 else A1
                put_px(img, x, y, col)
                continue

            # Region B: Left Maple-Seed Wing (x=2..11)
            if x <= 11:
                if y == y1 - 1:
                    # Thick structural front rib of maple samara
                    col = A3 if x <= 7 else A2
                elif x <= 4:
                    # Upward-curling broad wing tip
                    col = A6 if y <= 3 else (A5 if y <= 5 else A4)
                else:
                    # Concave amber wing top plane
                    col = A5 if y <= 6 else A4
                put_px(img, x, y, col)
            # Region C: Right Maple-Seed Wing (x=20..29)
            else:
                if y == y1 - 1:
                    # Shaded front thickness rib
                    col = A2 if x <= 26 else A1
                elif x >= 27:
                    # Upward-curling tip facing top-left light on inner curl, dark on outer right
                    col = A6 if (x == 27 and y <= 4) else (A5 if y <= 4 else A3)
                else:
                    col = A5 if (x >= 24 and y <= 5) else (A4 if y <= 6 else A3)
                put_px(img, x, y, col)

    # Specular glints and branching samara veins across both wings
    put_px(img, 2, 2, A7)
    put_px(img, 3, 2, A7)
    put_px(img, 13, 6, A7)
    put_px(img, 17, 6, A6)

    # Left wing branching veins fanning from left seed pod (11,7) toward curled broad tip
    left_veins = [
        (10, 6, A6), (9, 5, A6), (8, 4, A6), (7, 3, A6), (6, 3, A6), (5, 2, A6),
        (9, 6, A3), (8, 5, A3), (7, 4, A3),
        (10, 7, A5), (8, 6, A6), (7, 6, A6), (6, 5, A6), (5, 4, A6), (4, 4, A6),
    ]
    for vx, vy, vcol in left_veins:
        put_px(img, vx, vy, vcol)

    # Right wing branching veins fanning from right seed pod (20,7) toward curled broad tip
    right_veins = [
        (21, 6, A5), (22, 5, A5), (23, 4, A6), (24, 3, A6), (25, 3, A6), (26, 2, A6),
        (22, 6, A3), (23, 5, A3), (24, 4, A3),
        (21, 7, A4), (23, 6, A5), (24, 6, A5), (25, 5, A6), (26, 4, A6), (27, 4, A5),
    ]
    for vx, vy, vcol in right_veins:
        put_px(img, vx, vy, vcol)

    # Crisp dark center notch at top & bottom of joined seed pods
    put_px(img, 15, 5, A0)
    put_px(img, 16, 10, A0)

    return img


def draw_hazel_split_pedestal_table():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    # Cream tabletop ramp
    C2 = c("cream", 2)      # #ab9a78 warm inner nut-skin edge
    C3 = c("cream", 3)      # #cdbd92 warm cream accent
    C4 = c("cream", 4)      # #e4d6a8 mid-light cream tabletop
    C5 = c("cream", 5)      # #f2e8c4 bright cream tabletop
    C6 = c("cream", 6)      # #faf3dc top-left tabletop highlight

    # Brown hazelnut shell ramp
    B0 = c("wood", 0)       # #1e1420 darkest shell outline
    B1 = c("wood", 1)       # #33202a deep shell shadow
    B2 = c("wood", 2)       # #4a2e2c dark roasted brown
    B3 = c("wood", 3)       # #633f2e mid-dark shell brown
    B4 = c("cha", 4)        # #95593f rich hazelnut brown
    B5 = c("cha", 5)        # #b47a4c lit chestnut brown
    B6 = c("cha", 6)        # #d0a068 glossy cheek & cut rim bevel
    B7 = c("cha", 7)        # #e8c890 specular hazelnut gleam

    # Green husk feet ramp
    G0 = c("foliage", 0)    # #0e2024 darkest husk outline
    G1 = c("foliage", 1)    # #163428 deep husk shadow
    G2 = c("foliage", 2)    # #204c2c dark husk green
    G3 = c("foliage", 3)    # #2f6a36 mid husk green
    G4 = c("foliage", 4)    # #4b8c3c lit husk leaf green
    G5 = c("foliage", 5)    # #73b83e bright leaf rib & teeth
    G6 = c("foliage", 6)    # #a4d468 leaf tip highlight

    S0 = c("asphalt", 0)    # #1c1a2c contact shadow core
    S1 = c("pavement", 0)   # #2a2640 contact shadow edge

    # 1. Tripod floor contact shadow beneath the three green husk feet
    shadow_ellipses = [
        (8.0, 26.8, 5.2, 1.8),
        (23.0, 26.8, 5.2, 1.8),
        (15.5, 28.0, 6.8, 2.3),
    ]
    for y in range(24, 31):
        for x in range(2, 30):
            min_d = min(
                ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                for cx, cy, rx, ry in shadow_ellipses
            )
            if min_d <= 1.0:
                put_px(img, x, y, S0 if min_d < 0.52 else S1)

    # 2. Left and Right green husk feet + central calyx fork behind the pointed nut tip
    left_husk = {
        19: (9, 11),
        20: (8, 13),
        21: (6, 14),
        22: (5, 14),
        23: (4, 13),
        24: (3, 12),
        25: (3, 11),
        26: (4, 10),
        27: (5, 9),
    }
    right_husk = {y: (31 - x1, 31 - x0) for y, (x0, x1) in left_husk.items()}

    side_husk_mask = [[False] * w for _ in range(h)]
    for y, (x0, x1) in left_husk.items():
        for x in range(x0, x1 + 1):
            side_husk_mask[y][x] = True
    for y, (x0, x1) in right_husk.items():
        for x in range(x0, x1 + 1):
            side_husk_mask[y][x] = True
    # Serrated leaf-tooth cutouts on outer pads for authentic hazelnut involucre look
    side_husk_mask[27][7] = False
    side_husk_mask[27][24] = False

    # Central husk junction behind nut apex
    for y in range(21, 25):
        for x in range(13, 19):
            side_husk_mask[y][x] = True

    for y in range(19, 28):
        for x in range(2, 30):
            if not side_husk_mask[y][x]:
                continue
            if is_edge(side_husk_mask, x, y, w, h):
                put_px(img, x, y, G0)
                continue
            if x <= 15:
                # Lit left husk foot
                col = G5 if y <= 22 else (G4 if y <= 25 else G3)
                if y == 25 and x >= 8:
                    col = G2
            else:
                # Shaded right husk foot
                col = G4 if (y <= 22 and x <= 23) else (G3 if y <= 24 else G2)
                if x >= 25 and y >= 24:
                    col = G1
            put_px(img, x, y, col)

    # Leaf midribs & bright bract tips on left and right husk feet
    for rx, ry, rcol in [
        (10, 20, G6), (9, 21, G6), (8, 22, G5), (7, 23, G5), (6, 24, G5), (5, 25, G4),
        (4, 24, G6), (21, 20, G5), (22, 21, G4), (23, 22, G4), (24, 23, G4), (25, 24, G3),
    ]:
        put_px(img, rx, ry, rcol)

    # 3. Pointed brown hazelnut shell dropping into the 3-way green husk fork
    shell_spans = {
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (3, 28),
        12: (3, 28),
        13: (4, 27),
        14: (5, 26),
        15: (6, 25),
        16: (7, 24),
        17: (8, 23),
        18: (10, 21),
        19: (11, 20),
        20: (12, 19),
        21: (13, 18),
        22: (14, 17),
        23: (15, 16),
    }
    smask = [[False] * w for _ in range(h)]
    for y, (x0, x1) in shell_spans.items():
        for x in range(x0, x1 + 1):
            smask[y][x] = True

    for y in range(10, 24):
        x0, x1 = shell_spans[y]
        half_w = max(1.0, (x1 - x0) / 2.0)
        mid_x = (x0 + x1) / 2.0
        for x in range(x0, x1 + 1):
            if is_edge(smask, x, y, w, h):
                put_px(img, x, y, B0)
                continue

            nx = (x - mid_x) / half_w
            ny = (y - 13.0) / 10.0
            light = -0.68 * nx - 0.35 * ny + 0.35

            if light > 0.68:
                idx = 6
            elif light > 0.44:
                idx = 5
            elif light > 0.18:
                idx = 4
            elif light > -0.06:
                idx = 3
            elif light > -0.32:
                idx = 2
            else:
                idx = 1

            # Longitudinal hazelnut shell striations converging to the bottom point (15.5, 23.5)
            meridian = (nx * 4.5) % 1.0
            if 13 <= y <= 21 and meridian < 0.26:
                idx = max(1, idx - 1)
            elif 12 <= y <= 19 and meridian > 0.78 and idx >= 3:
                idx = min(6, idx + 1)

            shell_ramp = [B0, B1, B2, B3, B4, B5, B6]
            put_px(img, x, y, shell_ramp[idx])

    # Glossy roasted-hazelnut specular highlight on upper-left rounded cheek
    for gx, gy in [(6, 13), (7, 13), (7, 14), (8, 14), (8, 15)]:
        put_px(img, gx, gy, B7)

    # Re-clasp two small serrated green husk bract tips on outer flanks (leaving pointed brown tip clear!)
    for bx, by, bcol in [
        (10, 19, G0), (11, 19, G0), (10, 20, G5), (11, 20, G0), (11, 21, G4), (12, 21, G0),
        (20, 19, G0), (21, 19, G0), (20, 20, G0), (21, 20, G4), (19, 21, G0), (20, 21, G3),
    ]:
        put_px(img, bx, by, bcol)

    # 4. Front-center green husk foot cupping right below the pointed brown shell tip (y=23..29)
    front_husk = {
        23: [(12, 13), (18, 19)],  # Flanking calyx teeth cradling the brown point at x=15..16, y=23
        24: [(12, 19)],
        25: [(11, 20)],
        26: [(11, 20)],
        27: [(11, 20)],
        28: [(12, 13), (15, 16), (18, 19)],  # Three serrated leaf toes on front husk foot
        29: [(15, 16)],
    }
    fh_mask = [[False] * w for _ in range(h)]
    for y, spans in front_husk.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                fh_mask[y][x] = True

    for y in range(23, 30):
        for x in range(10, 22):
            if not fh_mask[y][x]:
                continue
            if is_edge(fh_mask, x, y, w, h):
                # Keep brown shell tip outline B0 where it drops into y=23
                if y == 24 and x in (15, 16):
                    put_px(img, x, y, G0)
                else:
                    put_px(img, x, y, G0)
                continue

            if x in (15, 16):
                # Raised central leaf rib of front husk foot
                put_px(img, x, y, G6 if (x == 15 and y <= 26) else G5)
            elif x < 15:
                put_px(img, x, y, G4 if y <= 26 else G3)
            else:
                put_px(img, x, y, G3 if y <= 25 else G2)

    # Highlight the two cradling calyx teeth and central rib so the 3-foot fork pops
    put_px(img, 12, 24, G5)
    put_px(img, 13, 24, G5)
    put_px(img, 18, 24, G3)
    put_px(img, 15, 28, G4)

    # Ensure the pointed brown shell tip at y=22..23 reads razor-sharp inside the fork
    put_px(img, 14, 22, B0)
    put_px(img, 15, 22, B5)
    put_px(img, 16, 22, B3)
    put_px(img, 17, 22, B0)
    put_px(img, 15, 23, B4)
    put_px(img, 16, 23, B1)
    put_px(img, 14, 23, B0)
    put_px(img, 17, 23, B0)

    # 5. Oval tabletop filling the cut face of the giant split hazelnut (x=2..29, y=2..13)
    cx, cy = 15.5, 7.5
    rx_out, ry_out = 13.6, 5.5
    rx_in, ry_in = 11.7, 4.3

    top_mask = [[False] * w for _ in range(h)]
    cream_mask = [[False] * w for _ in range(h)]
    for y in range(2, 14):
        for x in range(2, 30):
            dout = ((x - cx) / rx_out) ** 2 + ((y - cy) / ry_out) ** 2
            if dout <= 1.0:
                top_mask[y][x] = True
            din = ((x - cx) / rx_in) ** 2 + ((y - (cy - 0.15)) / ry_in) ** 2
            if din <= 1.0:
                cream_mask[y][x] = True

    # Under-rim shadow on brown shell right beneath front tabletop edge
    for x in range(4, 28):
        for y in range(10, 15):
            if top_mask[y][x] and not top_mask[y + 1][x]:
                if smask[y + 1][x] and not is_edge(smask, x, y + 1, w, h):
                    put_px(img, x, y + 1, B2 if x <= 14 else B1)

    for y in range(2, 14):
        for x in range(2, 30):
            if not top_mask[y][x]:
                continue
            if is_edge(top_mask, x, y, w, h):
                put_px(img, x, y, B0)
                continue

            if not cream_mask[y][x]:
                # Cut cross-section of the brown hazelnut shell wall rim
                if y <= 7 and x <= 19:
                    put_px(img, x, y, B6 if x <= 13 else B5)
                elif y >= 11:
                    put_px(img, x, y, B4 if x <= 15 else B3)
                else:
                    put_px(img, x, y, B5 if x < 15 else B3)
                continue

            # Cream oval cut-nutmeat tabletop surface
            if is_edge(cream_mask, x, y, w, h):
                put_px(img, x, y, C3 if (x + y) <= 24 else C2)
                continue

            nx = (x - cx) / rx_in
            ny = (y - 7.3) / ry_in
            d_center = nx * nx + ny * ny
            ltop = -0.45 * nx - 0.55 * ny

            if ltop > 0.22:
                col = C6
            elif ltop > -0.25:
                col = C5
            else:
                col = C4

            # Subtle flat split-hazelnut central cotyledon/pith oval contour
            pith_d = ((x - 15.5) / 3.2) ** 2 + ((y - 7.3) / 1.35) ** 2
            if 0.62 <= pith_d <= 1.18:
                col = C4 if y <= 7 else C3
            elif pith_d < 0.62:
                col = C6 if x <= 15 else C5
            elif d_center > 0.72 and ltop < -0.1:
                col = C3

            put_px(img, x, y, col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-crocus-thread-hamper", (32, 32), draw_crocus_thread_hamper()),
        ("fa-maple-wing-rocking-footrest", (32, 16), draw_maple_wing_rocking_footrest()),
        ("fa-hazel-split-pedestal-table", (32, 32), draw_hazel_split_pedestal_table()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()