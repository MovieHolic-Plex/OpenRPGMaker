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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL = {}
VALID_RGBS = set()
for _ramp_name, _hex_list in PALETTE_HEX.items():
    _rgb_list = [hex_to_rgb(_c) for _c in _hex_list]
    PAL[_ramp_name] = _rgb_list
    for _rgb in _rgb_list:
        VALID_RGBS.add(_rgb)


def put_px(img, x, y, rgb):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def is_n4_boundary(mask, x, y, w, h):
    if x < 0 or x >= w or y < 0 or y >= h or not mask[y][x]:
        return False
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def in_ellipse(x, y, cx, cy, rx, ry):
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def in_rot_ellipse(x, y, cx, cy, rx, ry, angle_rad):
    dx = x - cx
    dy = y - cy
    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)
    u = dx * ca + dy * sa
    v = -dx * sa + dy * ca
    return (u / rx) ** 2 + (v / ry) ** 2 <= 1.0


def draw_iron_umbrella_foot():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    iron = PAL["kuro"]
    brass = PAL["yellow"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["pavement"][0]

    # Contact shadow under the four broad lobes and central arch
    draw.rectangle([3, 14, 12, 14], fill=(sh_dark[0], sh_dark[1], sh_dark[2], 255))
    draw.rectangle([19, 14, 28, 14], fill=(sh_dark[0], sh_dark[1], sh_dark[2], 255))
    draw.rectangle([5, 15, 11, 15], fill=(sh_soft[0], sh_soft[1], sh_soft[2], 255))
    draw.rectangle([20, 15, 26, 15], fill=(sh_soft[0], sh_soft[1], sh_soft[2], 255))
    draw.rectangle([12, 13, 19, 13], fill=(sh_dark[0], sh_dark[1], sh_dark[2], 255))
    draw.rectangle([13, 14, 18, 14], fill=(sh_soft[0], sh_soft[1], sh_soft[2], 255))
    put_px(img, 29, 13, sh_soft)
    put_px(img, 28, 8, sh_soft)

    # Four-lobed cast-iron base masks
    bl_top = [[False] * w for _ in range(h)]
    br_top = [[False] * w for _ in range(h)]
    fl_top = [[False] * w for _ in range(h)]
    fr_top = [[False] * w for _ in range(h)]
    hub_top = [[False] * w for _ in range(h)]
    base_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            if in_ellipse(x, y, 8.2, 5.8, 4.3, 1.9):
                bl_top[y][x] = True
            if in_ellipse(x, y, 22.8, 5.8, 4.3, 1.9):
                br_top[y][x] = True
            if in_rot_ellipse(x, y, 7.2, 10.3, 5.2, 2.0, math.radians(-14)):
                fl_top[y][x] = True
            if in_rot_ellipse(x, y, 23.8, 10.3, 5.2, 2.0, math.radians(14)):
                fr_top[y][x] = True
            if in_ellipse(x, y, 15.5, 8.3, 5.2, 2.3):
                hub_top[y][x] = True

    # Extrude vertical cast-iron front thickness
    for y in range(h):
        for x in range(w):
            if bl_top[y][x] or (y >= 1 and bl_top[y - 1][x]):
                base_mask[y][x] = True
            if br_top[y][x] or (y >= 1 and br_top[y - 1][x]):
                base_mask[y][x] = True
            if hub_top[y][x] or (y >= 1 and hub_top[y - 1][x]) or (y >= 2 and hub_top[y - 2][x]):
                base_mask[y][x] = True
            if fl_top[y][x] or (y >= 1 and fl_top[y - 1][x]) or (y >= 2 and fl_top[y - 2][x]):
                base_mask[y][x] = True
            if fr_top[y][x] or (y >= 1 and fr_top[y - 1][x]) or (y >= 2 and fr_top[y - 2][x]):
                base_mask[y][x] = True

    # Waist notches separating front and rear lobes
    for x in (2, 3, 4, 5):
        base_mask[8][x] = False
        fl_top[8][x] = False
    for x in (26, 27, 28, 29):
        base_mask[8][x] = False
        fr_top[8][x] = False
    for x in range(13, 19):
        base_mask[13][x] = False
        base_mask[14][x] = False

    # Shade cast-iron lobes with top-left lighting
    for y in range(h):
        for x in range(w):
            if not base_mask[y][x]:
                continue
            if is_n4_boundary(base_mask, x, y, w, h):
                put_px(img, x, y, iron[0])
                continue

            is_top = bl_top[y][x] or br_top[y][x] or fl_top[y][x] or fr_top[y][x] or hub_top[y][x]
            if is_top:
                if x < 14:
                    col = iron[4] if (x + y) % 4 != 0 else iron[5]
                elif x <= 18:
                    col = iron[4] if y <= 8 else iron[3]
                else:
                    col = iron[3] if (x + y) % 5 != 0 else iron[4]
                put_px(img, x, y, col)
            else:
                if x < 12:
                    col = iron[3] if x < 7 else iron[2]
                elif x <= 19:
                    col = iron[2]
                else:
                    col = iron[2] if x < 24 else iron[1]
                put_px(img, x, y, col)

    # Lobe creases and radial stiffening ribs
    for x in range(6, 12):
        put_px(img, x, 8, iron[1])
    for x in range(20, 26):
        put_px(img, x, 8, iron[1])

    for rx, ry in ((7, 5), (8, 5), (9, 6), (10, 6)):
        put_px(img, rx, ry, iron[5])
    put_px(img, 6, 5, iron[6])

    for rx, ry in ((24, 5), (23, 5), (22, 6), (21, 6)):
        put_px(img, rx, ry, iron[4])

    for rx, ry in ((11, 9), (9, 10), (8, 10), (6, 11), (5, 11)):
        put_px(img, rx, ry, iron[5])
    put_px(img, 4, 11, iron[6])
    put_px(img, 7, 10, iron[6])
    for rx in range(4, 11):
        if base_mask[12][rx] and not is_n4_boundary(base_mask, rx, 12, w, h):
            put_px(img, rx, 11, iron[5] if rx < 8 else iron[4])

    for rx, ry in ((20, 9), (22, 10), (23, 10), (25, 11), (26, 11)):
        put_px(img, rx, ry, iron[4])
    put_px(img, 24, 10, iron[5])

    # Raised central iron sleeve tube
    col_shades = [iron[0], iron[4], iron[5], iron[4], iron[3], iron[2], iron[1], iron[0]]
    for y in range(7, 10):
        for i, x in enumerate(range(12, 20)):
            put_px(img, x, y, col_shades[i])
    put_px(img, 12, 10, iron[1])
    for x in range(13, 19):
        put_px(img, x, 10, iron[0] if x >= 16 else iron[1])
    put_px(img, 19, 10, iron[0])

    # Brass thumb-screw on right side of iron sleeve
    put_px(img, 20, 6, brass[0])
    put_px(img, 20, 7, brass[4])
    put_px(img, 21, 7, brass[0])
    put_px(img, 20, 8, brass[2])
    put_px(img, 21, 8, brass[0])
    put_px(img, 20, 9, brass[0])

    # Brass collar around raised hollow bore
    for x in range(13, 19):
        put_px(img, x, 1, brass[0])

    put_px(img, 12, 2, brass[0])
    put_px(img, 13, 2, brass[4])
    for x in range(14, 18):
        put_px(img, x, 2, iron[0])
    put_px(img, 18, 2, brass[2])
    put_px(img, 19, 2, brass[0])

    put_px(img, 12, 3, brass[0])
    put_px(img, 13, 3, brass[5])
    put_px(img, 14, 3, iron[0])
    put_px(img, 15, 3, iron[1])
    put_px(img, 16, 3, iron[1])
    put_px(img, 17, 3, iron[0])
    put_px(img, 18, 3, brass[3])
    put_px(img, 19, 3, brass[0])

    row4 = [brass[0], brass[5], brass[5], brass[4], brass[3], brass[3], brass[2], brass[0]]
    for i, x in enumerate(range(12, 20)):
        put_px(img, x, 4, row4[i])

    row5 = [brass[0], brass[4], brass[5], brass[3], brass[3], brass[2], brass[1], brass[0]]
    for i, x in enumerate(range(12, 20)):
        put_px(img, x, 5, row5[i])

    for x in range(13, 19):
        put_px(img, x, 6, brass[0])
    put_px(img, 12, 6, iron[0])
    put_px(img, 19, 6, iron[0])

    return img


def draw_hammer_head_stool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    iron = PAL["kuro"]
    oak = PAL["wood"]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["pavement"][0]

    # Contact shadow under splayed oak legs
    for y in range(27, 31):
        for x in range(4, 28):
            in_l = in_ellipse(x, y, 8.2, 28.8, 4.4, 1.6)
            in_r = in_ellipse(x, y, 23.2, 28.8, 4.4, 1.6)
            in_mid = (10 <= x <= 21) and (28 <= y <= 29)
            if in_l or in_r or in_mid:
                put_px(img, x, y, sh_soft)
            if in_ellipse(x, y, 8.2, 28.8, 3.0, 1.0) or in_ellipse(x, y, 23.2, 28.8, 3.0, 1.0):
                put_px(img, x, y, sh_dark)

    # Two stout splayed oak legs with grain and seat overhang shadow
    for y in range(17, 29):
        t = (y - 17) / 11.0
        xl = int(round(8.0 - 3.0 * t))
        under_shadow = y <= 19
        if y == 28:
            for dx in range(1, 5):
                put_px(img, xl + dx, y, oak[0])
            put_px(img, xl + 5, y - 1, oak[0])
        else:
            put_px(img, xl, y, oak[0])
            put_px(img, xl + 1, y, oak[2] if under_shadow else oak[5])
            g1 = oak[5] if (y in (22, 23, 24)) else oak[4]
            put_px(img, xl + 2, y, oak[1] if under_shadow else g1)
            g2 = oak[3] if (y in (24, 25, 26)) else oak[4]
            put_px(img, xl + 3, y, oak[1] if under_shadow else g2)
            put_px(img, xl + 4, y, oak[1] if y <= 20 else oak[2])
            put_px(img, xl + 5, y, oak[1])
            put_px(img, xl + 6, y, oak[0])
            if y == 27:
                put_px(img, xl + 5, y, oak[0])

        xr = int(round(17.0 + 3.0 * t))
        if y == 28:
            for dx in range(2, 6):
                put_px(img, xr + dx, y, oak[0])
            put_px(img, xr + 1, y - 1, oak[0])
        else:
            put_px(img, xr, y, oak[0])
            put_px(img, xr + 1, y, oak[1] if y <= 20 else oak[2])
            put_px(img, xr + 2, y, oak[2] if under_shadow else oak[5])
            g3 = oak[3] if (y in (21, 22, 23)) else oak[4]
            put_px(img, xr + 3, y, oak[1] if under_shadow else g3)
            put_px(img, xr + 4, y, oak[1] if under_shadow else oak[3])
            put_px(img, xr + 5, y, oak[1] if under_shadow else oak[2])
            put_px(img, xr + 6, y, oak[0])
            if y == 27:
                put_px(img, xr + 1, y, oak[0])

    # Forged iron hammerhead seat silhouette: square left end, broad middle, rounded right peen
    col_bounds = {
        1: (6, 16),
        2: (5, 17),
        3: (5, 17),
        4: (5, 17),
        5: (5, 17),
        6: (5, 17),
        7: (5, 17),
        8: (6, 16),
        9: (6, 16),
        10: (5, 17),
        11: (5, 17),
        12: (4, 18),
        13: (4, 18),
        14: (4, 18),
        15: (4, 18),
        16: (4, 18),
        17: (4, 18),
        18: (4, 18),
        19: (4, 18),
        20: (5, 17),
        21: (5, 17),
        22: (6, 16),
        23: (6, 16),
        24: (5, 16),
        25: (5, 16),
        26: (5, 15),
        27: (6, 15),
        28: (6, 14),
        29: (7, 13),
        30: (9, 12),
    }

    head_mask = [[False] * w for _ in range(h)]
    for x, bounds in col_bounds.items():
        yt, yb = bounds[0], bounds[1]
        for y in range(yt, yb + 1):
            head_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not head_mask[y][x]:
                continue
            if is_n4_boundary(head_mask, x, y, w, h):
                put_px(img, x, y, iron[0])
                continue

            # Square striking end on left
            if x == 2:
                if y <= 10:
                    col = iron[5]
                elif y == 11:
                    col = iron[6]
                else:
                    col = iron[4] if y <= 15 else iron[3]
            elif 3 <= x <= 7:
                if y == 6:
                    col = iron[5]
                elif y <= 9:
                    col = iron[5] if (x <= 4 and y <= 8) else iron[4]
                elif y == 10:
                    col = iron[6] if x <= 6 else iron[5]
                elif y <= 15:
                    col = iron[3] if x <= 5 else iron[2]
                else:
                    col = iron[1]

            # Left forged waist pinch
            elif x == 8:
                col = iron[2] if y <= 10 else iron[1]
            elif x == 9:
                if y <= 9:
                    col = iron[4]
                elif y == 10:
                    col = iron[5]
                else:
                    col = iron[2] if y <= 14 else iron[1]

            # Central hammerhead seat top plane and front cheek
            elif 10 <= x <= 21:
                y_hor = 11 if (12 <= x <= 19) else 10
                if y < y_hor:
                    if x == 10:
                        col = iron[5]
                    elif x <= 16 and y <= 7:
                        col = iron[5]
                    elif x >= 19 and y >= 8:
                        col = iron[3] if (x + y) % 3 == 0 else iron[4]
                    else:
                        col = iron[4]
                elif y == y_hor:
                    col = iron[6] if x <= 16 else iron[5]
                else:
                    yb = col_bounds[x][1]
                    if y >= yb - 2:
                        col = iron[2] if x <= 13 else iron[1]
                    else:
                        col = iron[3] if x <= 15 else iron[2]

            # Right neck pinch
            elif x == 22:
                col = iron[3] if y <= 10 else iron[1]

            # Rounded peen dome projecting sideways on right
            else:
                dx = (x - 24.6) / 5.0
                dy = (y - 8.2) / 6.5
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 0.28:
                    col = iron[6]
                elif dist < 0.52:
                    col = iron[5]
                elif dist < 0.78:
                    col = iron[4]
                elif dist < 1.02:
                    col = iron[3]
                elif dist < 1.25:
                    col = iron[2]
                else:
                    col = iron[1]

            put_px(img, x, y, col)

    # Forged hammer marks on iron seat
    for fx, fy in ((14, 7), (15, 7), (16, 7), (15, 8)):
        put_px(img, fx, fy, iron[3])
    for fx, fy in ((16, 8), (17, 8)):
        put_px(img, fx, fy, iron[5])
    put_px(img, 5, 8, iron[3])
    put_px(img, 13, 13, iron[4])
    put_px(img, 14, 13, iron[2])
    put_px(img, 18, 14, iron[1])

    return img


def draw_stacked_copper_kettledrums():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))

    cop = PAL["orange"]
    cav = PAL["cha"][0]
    sh_dark = PAL["ink"][0]
    sh_soft = PAL["pavement"][0]

    # Contact shadow beneath rounded bottom copper bowl
    for y in range(27, 31):
        for x in range(5, 27):
            if in_ellipse(x, y, 15.0, 29.0, 9.2, 1.7):
                put_px(img, x, y, sh_soft)
            if in_ellipse(x, y, 15.0, 29.0, 6.5, 1.1):
                put_px(img, x, y, sh_dark)

    # Lower copper kettledrum bowl belly and rolled rim
    lower_belly = [[False] * w for _ in range(h)]
    for y in range(16, 30):
        t = (y - 16.0) / 13.0
        hw = 11.5 * math.sqrt(max(0.0, 1.0 - 0.84 * (t ** 1.85)))
        for x in range(w):
            if abs(x - 15.0) <= hw:
                lower_belly[y][x] = True

    lower_rim_outer = [[False] * w for _ in range(h)]
    lower_rim_inner = [[False] * w for _ in range(h)]
    for y in range(11, 21):
        for x in range(w):
            if in_ellipse(x, y, 15.0, 15.6, 12.4, 4.1):
                lower_rim_outer[y][x] = True
            if in_ellipse(x, y, 15.0, 15.5, 10.4, 2.5):
                lower_rim_inner[y][x] = True

    lower_total = [[lower_belly[y][x] or lower_rim_outer[y][x] for x in range(w)] for y in range(h)]

    # Shade lower copper bowl with hammered facets
    lx, ly, lz = -0.52, -0.45, 0.72
    for y in range(h):
        for x in range(w):
            if not lower_total[y][x]:
                continue
            if is_n4_boundary(lower_total, x, y, w, h):
                put_px(img, x, y, cop[0])
                continue

            if lower_rim_inner[y][x]:
                put_px(img, x, y, cav if x < 16 else cop[0])
                continue

            if lower_rim_outer[y][x] and y <= 16:
                put_px(img, x, y, cop[4] if x < 12 else cop[2])
                continue

            nx = (x - 15.0) / 12.2
            ny = (y - 17.5) / 12.5
            nz_sq = max(0.05, 1.0 - nx * nx - ny * ny)
            nz = math.sqrt(nz_sq)
            dot = nx * lx + ny * ly + nz * lz
            facet = (((x // 2) * 7 + (y // 2) * 13) % 5 - 2) * 0.045
            val = dot + facet

            if val > 0.66:
                col = cop[5]
            elif val > 0.44:
                col = cop[4]
            elif val > 0.20:
                col = cop[3]
            elif val > -0.05:
                col = cop[2]
            else:
                col = cop[1]

            if col == cop[1] and x >= 21 and y >= 23 and not is_n4_boundary(lower_total, x + 1, y + 1, w, h):
                col = cop[2]

            put_px(img, x, y, col)

    # Upper unfinished copper bowl nested at a tilt inside lower bowl
    ang = math.radians(-16.0)
    ca, sa = math.cos(ang), math.sin(ang)
    cx2, cy2 = 16.8, 8.8

    def lower_front_inner_y(px):
        dx = (px - 15.0) / 10.5
        if abs(dx) >= 1.0:
            return 15.5
        return 15.5 + 2.5 * math.sqrt(1.0 - dx * dx)

    upper_body = [[False] * w for _ in range(h)]
    upper_rim_out = [[False] * w for _ in range(h)]
    upper_rim_in = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            dx = x - cx2
            dy = y - cy2
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca

            if (u / 11.6) ** 2 + (v / 5.0) ** 2 <= 1.0:
                upper_rim_out[y][x] = True

            v_in = v + 0.35
            if (u / 9.7) ** 2 + (v_in / 3.35) ** 2 <= 1.0:
                upper_rim_in[y][x] = True

            if 0.0 <= v <= 10.5 and y <= int(round(lower_front_inner_y(x))):
                t_u = v / 10.5
                hw_u = 10.6 * math.sqrt(max(0.0, 1.0 - 0.58 * (t_u ** 1.75)))
                if abs(u) <= hw_u:
                    upper_body[y][x] = True

    upper_total = [[upper_body[y][x] or upper_rim_out[y][x] for x in range(w)] for y in range(h)]

    # Shade upper bowl exterior wall descending into lower bowl
    for y in range(h):
        for x in range(w):
            if not upper_total[y][x] or upper_rim_out[y][x]:
                continue
            if is_n4_boundary(upper_total, x, y, w, h):
                put_px(img, x, y, cop[0])
                continue

            y_clip = int(round(lower_front_inner_y(x)))
            if y >= y_clip:
                put_px(img, x, y, cop[0])
                continue
            if y == y_clip - 1:
                put_px(img, x, y, cop[1])
                continue

            dx = x - cx2
            dy = y - cy2
            u = dx * ca + dy * sa
            facet = (((x // 2) * 11 + (y // 2) * 5) % 3 - 1) * 0.08
            s = -u / 10.6 + facet
            if s > 0.45:
                col = cop[4]
            elif s > 0.05:
                col = cop[3]
            elif s > -0.35:
                col = cop[2]
            else:
                col = cop[1]
            put_px(img, x, y, col)

    # Lower bowl front rolled lip overlapping upper bowl wall
    front_lip1 = [[False] * w for _ in range(h)]
    for y in range(15, 22):
        for x in range(w):
            if lower_rim_outer[y][x] and not lower_rim_inner[y][x] and y >= 15:
                if y >= 16 or x <= 5 or x >= 25:
                    front_lip1[y][x] = True

    for y in range(15, 22):
        for x in range(w):
            if not front_lip1[y][x]:
                continue
            top_edge = not front_lip1[y - 1][x]
            bot_edge = not front_lip1[y + 1][x]
            left_edge = x == 0 or not front_lip1[y][x - 1]
            right_edge = x == w - 1 or not front_lip1[y][x + 1]

            if left_edge or right_edge or bot_edge:
                put_px(img, x, y, cop[0])
            elif top_edge and 6 <= x <= 24:
                put_px(img, x, y, cop[0])
            else:
                if x < 9:
                    col = cop[5] if not front_lip1[y - 1][x] or y <= 18 else cop[4]
                elif x < 16:
                    col = cop[5] if (y <= 18 and x <= 13) else cop[4]
                elif x < 22:
                    col = cop[3]
                else:
                    col = cop[2]
                put_px(img, x, y, col)

    # Shadow under lower lip onto rounded copper front
    for y in range(18, 22):
        for x in range(5, 26):
            if front_lip1[y - 1][x] and not front_lip1[y][x] and lower_belly[y][x]:
                if not is_n4_boundary(lower_total, x, y, w, h):
                    put_px(img, x, y, cop[1] if x < 18 else cop[0])

    # Upper bowl dark concave interior and tilted offset lip
    for y in range(h):
        for x in range(w):
            if not upper_rim_out[y][x]:
                continue

            if upper_rim_in[y][x]:
                dx = x - (cx2 - 0.1)
                dy = y - (cy2 - 0.3)
                u = (dx * ca + dy * sa) / 9.7
                v = (-dx * sa + dy * ca) / 3.35
                illum = 0.62 * u + 0.55 * v + (((x + y) % 3 - 1) * 0.05)
                if illum < -0.22:
                    col = cav
                elif illum < 0.12:
                    col = cop[0]
                elif illum < 0.48:
                    col = cop[1]
                else:
                    col = cop[3] if (x % 3 == 0 and y % 2 == 1) else cop[2]
                put_px(img, x, y, col)
            else:
                out_b = is_n4_boundary(upper_rim_out, x, y, w, h)
                dx = x - cx2
                dy = y - cy2
                u = dx * ca + dy * sa
                v = -dx * sa + dy * ca

                if out_b:
                    put_px(img, x, y, cop[0])
                elif v > 0.3 and upper_rim_in[y - 1][x]:
                    put_px(img, x, y, cop[0])
                else:
                    if v <= 0.0:
                        col = cop[4] if u < -1.0 else (cop[5] if u < 5.0 else cop[3])
                    else:
                        if u < -2.0:
                            col = cop[5]
                        elif u < 4.5:
                            col = cop[4]
                        else:
                            col = cop[3] if u < 8.5 else cop[2]
                    put_px(img, x, y, col)

    # Specular highlights on both offset lips and rounded front belly
    put_px(img, 11, 13, cop[5])
    put_px(img, 12, 13, cop[5])
    put_px(img, 13, 13, cop[5])
    put_px(img, 9, 18, cop[5])
    put_px(img, 10, 18, cop[5])
    put_px(img, 11, 18, cop[5])
    put_px(img, 9, 22, cop[5])
    put_px(img, 10, 22, cop[5])
    put_px(img, 9, 23, cop[5])

    return img


def check_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(sprite_id + ": invalid mode")
    if img.size != expected_size:
        raise ValueError(sprite_id + ": invalid size")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(sprite_id + ": non-binary alpha")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(sprite_id + ": RGB outside locked palette")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output argument")
    out_folder = sys.argv[1]
    os.makedirs(out_folder, exist_ok=True)

    sprites = [
        ("fa-forge-iron-umbrella-foot", (32, 16), draw_iron_umbrella_foot()),
        ("fa-forge-hammer-head-stool", (32, 32), draw_hammer_head_stool()),
        ("fa-forge-stacked-copper-kettledrums", (32, 32), draw_stacked_copper_kettledrums()),
    ]

    for sprite_id, expected_size, img in sprites:
        check_sprite(img, expected_size, sprite_id)
        dest = os.path.join(out_folder, sprite_id + ".png")
        img.save(dest)


if __name__ == "__main__":
    main()