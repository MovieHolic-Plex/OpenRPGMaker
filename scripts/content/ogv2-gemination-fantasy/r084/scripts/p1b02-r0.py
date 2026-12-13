import math
import os
import pathlib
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


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE.items()}
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for ramp in PALETTE.values()
    for c in ramp
}


def set_px(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def is_border_4(mask, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        if (x + dx, y + dy) not in mask:
            return True
    return False


def dist_point_to_seg(px, py, x0, y0, x1, y1):
    vx, vy = x1 - x0, y1 - y0
    wx, wy = px - x0, py - y0
    c1 = vx * wx + vy * wy
    if c1 <= 0:
        return math.hypot(px - x0, py - y0)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - x1, py - y1)
    b = c1 / c2
    bx, by = x0 + b * vx, y0 + b * vy
    return math.hypot(px - bx, py - by)


def bresenham_points(x0, y0, x1, y1):
    pts = []
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        pts.append((x0, y0))
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy
    return pts


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel {idx}")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at pixel {idx}")


def draw_orange_reamer_stool():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    copper = RAMP["rooftile"]
    orange = RAMP["orange"]
    yellow = RAMP["yellow"]
    cream = RAMP["cream"]
    asphalt = RAMP["asphalt"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque contact shadow on ground
    for y in range(25, 31):
        for x in range(2, 30):
            d_main = ((x - 15.5) / 12.2) ** 2 + ((y - 28.0) / 2.5) ** 2
            d_fl = ((x - 4.2) / 2.4) ** 2 + ((y - 29.0) / 1.3) ** 2
            d_fr = ((x - 26.8) / 2.4) ** 2 + ((y - 29.0) / 1.3) ** 2
            d_bk = ((x - 15.5) / 2.5) ** 2 + ((y - 26.5) / 1.3) ** 2
            if d_main <= 1.0 or d_fl <= 1.0 or d_fr <= 1.0 or d_bk <= 1.0:
                set_px(img, x, y, pavement[0])
            if d_main <= 0.52 or d_fl <= 0.55 or d_fr <= 0.55 or d_bk <= 0.55:
                set_px(img, x, y, asphalt[0])

    # 2. Third (back-center) splayed datewood leg visible behind/below shelf
    back_leg = set()
    for y in range(15, 28):
        for x in range(14, 18):
            if y == 27 and x in (14, 17):
                continue
            back_leg.add((x, y))
    for (x, y) in back_leg:
        if is_border_4(back_leg, x, y):
            set_px(img, x, y, wood[0])
        else:
            if y >= 25:
                set_px(img, x, y, wood[3] if x == 15 else wood[2])
            else:
                set_px(img, x, y, wood[2] if x == 15 else wood[1])

    # 3. Lower datewood shelf holding the copper bowl
    shelf_mask = set()
    for y in range(20, 26):
        for x in range(5, 27):
            for step in range(4):
                cy = 22.0 + step * 0.45
                if ((x - 15.5) / 9.8) ** 2 + ((y - cy) / 2.0) ** 2 <= 1.0:
                    shelf_mask.add((x, y))
                    break
    for (x, y) in shelf_mask:
        if is_border_4(shelf_mask, x, y):
            set_px(img, x, y, wood[0])
        else:
            if x < 10:
                set_px(img, x, y, wood[6] if y <= 22 else wood[5])
            elif x < 15:
                set_px(img, x, y, wood[5] if y <= 21 else wood[4])
            elif x < 20:
                set_px(img, x, y, wood[3])
            else:
                set_px(img, x, y, wood[2])

    # 4. Wide copper juice bowl tucked into the shelf below the seat
    bowl_mask = set()
    for y in range(16, 24):
        for x in range(7, 25):
            in_rim = ((x - 15.5) / 7.7) ** 2 + ((y - 19.0) / 2.0) ** 2 <= 1.0
            in_belly = y >= 19 and (((x - 15.5) / 7.7) ** 2 + ((y - 19.0) / 4.3) ** 2 <= 1.0)
            if in_rim or in_belly:
                bowl_mask.add((x, y))

    for (x, y) in bowl_mask:
        if is_border_4(bowl_mask, x, y):
            set_px(img, x, y, copper[0])
            continue
        inner_d = ((x - 15.5) / 6.4) ** 2 + ((y - 19.0) / 1.35) ** 2
        if inner_d <= 1.0:
            # Inside bowl: back inner copper shadow + squeezed orange juice pool
            if y <= 18:
                set_px(img, x, y, copper[1] if x < 16 else copper[3])
            else:
                if x in (11, 12):
                    set_px(img, x, y, orange[5])
                elif x < 17:
                    set_px(img, x, y, orange[4])
                else:
                    set_px(img, x, y, orange[3])
        elif ((x - 15.5) / 7.7) ** 2 + ((y - 19.0) / 2.0) ** 2 <= 1.0 and y <= 19:
            # Copper bowl rim lip
            if x < 13:
                set_px(img, x, y, copper[5])
            elif x < 19:
                set_px(img, x, y, copper[4])
            else:
                set_px(img, x, y, copper[3])
        else:
            # Rounded front metallic copper belly
            if x <= 10:
                set_px(img, x, y, copper[4])
            elif x in (11, 12):
                set_px(img, x, y, copper[6] if (x == 11 and y == 20) or (x == 12 and y == 21) else copper[5])
            elif x <= 16:
                set_px(img, x, y, copper[4])
            elif x <= 19:
                set_px(img, x, y, copper[3])
            elif x <= 21:
                set_px(img, x, y, copper[2])
            else:
                set_px(img, x, y, copper[1])

    # 5. Front-left & front-right splayed datewood legs
    fl_mask = set()
    fr_mask = set()
    for y in range(14, 30):
        for x in range(2, 30):
            if dist_point_to_seg(x, y, 7.6, 14.8, 4.1, 28.6) <= 1.72:
                fl_mask.add((x, y))
            if dist_point_to_seg(x, y, 23.4, 14.8, 26.9, 28.6) <= 1.72:
                fr_mask.add((x, y))

    for (x, y) in fl_mask:
        if is_border_4(fl_mask, x, y):
            set_px(img, x, y, wood[0])
        else:
            t = (y - 14.8) / (28.6 - 14.8)
            cx_leg = 7.6 + t * (4.1 - 7.6)
            off = x - cx_leg
            if off < -0.15:
                set_px(img, x, y, cedar[5] if y < 22 else wood[6])
            elif off <= 0.45:
                set_px(img, x, y, wood[3] if y in (19, 24) else wood[5])
            else:
                set_px(img, x, y, wood[3])

    for (x, y) in fr_mask:
        if is_border_4(fr_mask, x, y):
            set_px(img, x, y, wood[0])
        else:
            t = (y - 14.8) / (28.6 - 14.8)
            cx_leg = 23.4 + t * (26.9 - 23.4)
            off = x - cx_leg
            if off < -0.15:
                set_px(img, x, y, wood[5])
            elif off <= 0.45:
                set_px(img, x, y, wood[2] if y in (19, 24) else wood[4])
            else:
                set_px(img, x, y, wood[2])

    # 6. Datewood round seat base apron under the cushion
    seat_wood = set()
    for y in range(10, 18):
        for x in range(4, 28):
            for step in range(4):
                cy = 10.6 + step * 0.45
                if ((x - 15.5) / 10.9) ** 2 + ((y - cy) / 4.8) ** 2 <= 1.0:
                    seat_wood.add((x, y))
                    break
    for (x, y) in seat_wood:
        if is_border_4(seat_wood, x, y):
            set_px(img, x, y, wood[0])
        else:
            if x <= 8:
                set_px(img, x, y, wood[6])
            elif x <= 13:
                set_px(img, x, y, wood[5])
            elif x <= 18:
                set_px(img, x, y, wood[4])
            elif x <= 22:
                set_px(img, x, y, wood[3])
            else:
                set_px(img, x, y, wood[2])

    # 7. Plump orange-wedge cushion (3/4 top plane + juicy front rind thickness)
    cush_mask = set()
    for y in range(1, 17):
        for x in range(3, 29):
            for step in range(7):
                cy = 7.4 + step * 0.42
                if ((x - 15.5) / 11.6) ** 2 + ((y - cy) / 5.2) ** 2 <= 1.0:
                    cush_mask.add((x, y))
                    break

    pulp_zone = set()
    for (x, y) in cush_mask:
        if is_border_4(cush_mask, x, y):
            set_px(img, x, y, orange[0])
            continue

        nx = (x - 15.5) / 10.3
        ny = (y - 7.3) / 4.4
        r = math.hypot(nx, ny)
        top_limit = 7.3 + 4.4 * math.sqrt(max(0.0, 1.0 - min(1.0, nx * nx)))

        if r > 0.94 or y > top_limit + 0.25:
            # Outer orange peel / plump front rind face
            light = -(x - 15.5) / 11.5 - (y - 8.2) / 7.2
            if light > 0.42:
                set_px(img, x, y, orange[5] if y <= 8 else orange[4])
            elif light > 0.02:
                pore = ((x * 3 + y * 5) % 6 == 0) and y >= 10
                set_px(img, x, y, orange[4] if pore else orange[3])
            elif light > -0.45:
                pore = ((x * 5 + y * 3) % 7 == 0) and y >= 11
                set_px(img, x, y, orange[3] if pore else orange[2])
            else:
                set_px(img, x, y, orange[1])
        elif r >= 0.78:
            # Cream citrus pith ring around top plane
            bias = nx + ny
            if bias < -0.25:
                set_px(img, x, y, cream[5])
            elif bias <= 0.35:
                set_px(img, x, y, cream[4])
            else:
                set_px(img, x, y, cream[3])
        else:
            # Juicy citrus wedge pulp interior
            pulp_zone.add((x, y))
            bias = nx * 0.75 + ny * 0.85
            if bias < -0.22:
                sparkle = (x + y) % 5 == 0
                set_px(img, x, y, yellow[4] if sparkle else orange[4])
            elif bias <= 0.26:
                sparkle = (x * 2 + y) % 5 == 0
                set_px(img, x, y, orange[4] if sparkle else orange[3])
            else:
                sparkle = (x + y * 2) % 6 == 0
                set_px(img, x, y, orange[3] if sparkle else orange[2])

    # Crisp 1px radial pith spokes dividing cushion into 6 citrus wedges
    for deg in (18, 78, 138, 198, 258, 318):
        rad = math.radians(deg)
        tx = int(round(15.5 + 8.6 * math.cos(rad)))
        ty = int(round(7.3 + 3.7 * math.sin(rad)))
        for px, py in bresenham_points(15, 7, tx, ty):
            if (px, py) in pulp_zone:
                shade = cream[5] if (px + py) <= 23 else cream[4]
                set_px(img, px, py, shade)

    # Raised central reamer pith nub
    set_px(img, 15, 7, cream[6])
    set_px(img, 16, 7, cream[5])
    set_px(img, 15, 8, cream[5])
    set_px(img, 16, 8, cream[3])

    return img


def draw_single_bat(img, bx, by, sx, sy, gx, gy, blade_hw, grip_hw, light_shift):
    cedar = RAMP["cedar"]
    navy = RAMP["navy"]
    blue = RAMP["blue"]

    dx_b, dy_b = bx - sx, by - sy
    blade_len = math.hypot(dx_b, dy_b)
    ux, uy = dx_b / blade_len, dy_b / blade_len
    px_n, py_n = -uy, ux
    if px_n < 0:
        px_n, py_n = -px_n, -py_n

    grip_len = math.hypot(gx - sx, gy - sy)

    wood_mask = set()
    grip_mask = set()
    meta = {}

    w, h = img.size
    for y in range(1, min(h - 1, 34)):
        for x in range(1, w - 1):
            rx, ry = x - sx, y - sy
            along = rx * ux + ry * uy
            across = rx * px_n + ry * py_n

            if -0.2 <= along <= blade_len:
                if along < 2.8:
                    t = max(0.0, along / 2.8)
                    hw = grip_hw + t * (blade_hw - grip_hw)
                else:
                    hw = blade_hw
                if abs(across) <= hw:
                    wood_mask.add((x, y))
                    meta[(x, y)] = (along, across, hw)
            elif -grip_len - 0.8 <= along < -0.2:
                pommel_c = -grip_len + 0.6
                in_pommel = ((across / (grip_hw + 0.55)) ** 2 + ((along - pommel_c) / 1.25) ** 2) <= 1.0
                in_shaft = along >= pommel_c and abs(across) <= grip_hw
                if in_pommel or in_shaft:
                    grip_mask.add((x, y))
                    meta[(x, y)] = (along, across, grip_hw)

    combined = wood_mask | grip_mask

    for (x, y) in wood_mask:
        along, across, hw = meta[(x, y)]
        if is_border_4(combined, x, y):
            set_px(img, x, y, cedar[0])
            continue
        # Collar shadow right under indigo grip
        if along < 0.7:
            set_px(img, x, y, cedar[0])
            continue

        if across < -hw + 1.85:
            # Sunlit left edge bevel of flat paddle
            set_px(img, x, y, cedar[6] if light_shift >= 0 else cedar[5])
        elif across > hw - 1.95:
            # 3D side-thickness plane of the broad paddle
            set_px(img, x, y, cedar[1] if along > 12 else cedar[2])
        else:
            # Broad flat paddle face with datewood / palm-frond grain streaks
            grain = (int(round(across * 2.0)) % 2 == 0) and (int(round(along)) % 5 in (1, 2))
            if along < 9.5 and across < 0.8:
                base = cedar[5] if light_shift >= 0 else cedar[4]
                set_px(img, x, y, cedar[6] if (abs(across) < 0.5 and not grain and light_shift > 0) else (cedar[4] if grain else base))
            elif along < 15.5:
                set_px(img, x, y, cedar[3] if grain else cedar[4])
            else:
                set_px(img, x, y, cedar[2] if grain else cedar[3])

    pommel_c = -grip_len + 0.6
    for (x, y) in grip_mask:
        along, across, ghw = meta[(x, y)]
        if is_border_4(grip_mask, x, y):
            set_px(img, x, y, navy[0])
            continue
        if along < pommel_c + 0.55:
            # 3/4 top cap plane of the grip pommel
            set_px(img, x, y, blue[4] if across <= 0.3 else navy[4])
        else:
            # Diagonal indigo cloth grip-tape bands
            band = int(math.floor((along * 0.95 + across * 0.65))) % 2
            if across <= 0.15:
                set_px(img, x, y, blue[4] if band == 0 else navy[4])
            else:
                set_px(img, x, y, navy[3] if band == 0 else navy[1])


def draw_cricket_bat_bin():
    w, h = 32, 48
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    brick = RAMP["brick"]
    red = RAMP["red"]
    wood = RAMP["wood"]
    leather = RAMP["floorwood"]
    cream = RAMP["cream"]
    asphalt = RAMP["asphalt"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque ground contact shadow
    for y in range(40, 47):
        for x in range(2, 30):
            d = ((x - 15.5) / 12.2) ** 2 + ((y - 43.5) / 2.6) ** 2
            if d <= 1.0:
                set_px(img, x, y, pavement[0])
            if d <= 0.55:
                set_px(img, x, y, asphalt[0])

    # Build full low red clay holder silhouette & hollow geometry
    pot_mask = set()
    for y in range(25, 46):
        for x in range(3, 29):
            in_lip = ((x - 15.5) / 12.1) ** 2 + ((y - 30.0) / 4.8) ** 2 <= 1.0 or (
                ((x - 15.5) / 12.1) ** 2 + ((y - 31.1) / 4.8) ** 2 <= 1.0
            )
            in_body = False
            for step in range(24):
                t = step / 23.0
                cy = 30.5 + t * 10.7
                rx = 11.4 - t * 1.5
                ry = 4.4 - t * 1.1
                if ((x - 15.5) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                    in_body = True
                    break
            if in_lip or in_body:
                pot_mask.add((x, y))

    # 2. Back rim and hollow dark clay interior
    for (x, y) in pot_mask:
        if y <= 34:
            if is_border_4(pot_mask, x, y):
                set_px(img, x, y, brick[0])
            else:
                in_hollow = ((x - 15.5) / 9.6) ** 2 + ((y - 30.2) / 3.3) ** 2 <= 1.0
                if in_hollow:
                    if x < 13 or y >= 31:
                        set_px(img, x, y, brick[0])
                    elif x < 18:
                        set_px(img, x, y, brick[1])
                    else:
                        set_px(img, x, y, brick[2] if y <= 29 else brick[1])
                else:
                    # Top rim plane of clay holder (back half)
                    if x < 11:
                        set_px(img, x, y, brick[6])
                    elif x < 19:
                        set_px(img, x, y, brick[5])
                    else:
                        set_px(img, x, y, brick[4])

    # 3. Three broad datewood bats fanning out from the low holder
    draw_single_bat(img, 11.0, 31.8, 6.6, 13.0, 4.1, 4.2, 4.0, 1.65, 0)
    draw_single_bat(img, 20.0, 31.8, 24.4, 13.0, 26.9, 4.2, 4.0, 1.65, -1)
    draw_single_bat(img, 15.5, 32.5, 15.5, 11.8, 15.5, 2.5, 4.45, 1.7, 1)

    # Dark pocket shadow directly behind the front notch so no gap appears
    for y in range(32, 41):
        for x in range(10, 22):
            if (x, y) in pot_mask and y >= 32:
                if ((x - 15.5) / 5.5) ** 2 + ((max(0.0, y - 33.0)) / 6.8) ** 2 <= 1.0:
                    set_px(img, x, y, brick[0] if x < 16 else brick[1])

    # 4. Front wall of low red clay holder with U-shaped front notch
    front_wall = set()
    for (x, y) in pot_mask:
        front_hollow_y = 30.2 + 3.3 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 9.6) ** 2)))
        if y < front_hollow_y - 0.15:
            continue
        in_notch = abs(x - 15.5) <= 5.1 and (
            ((x - 15.5) / 5.2) ** 2 + ((max(0.0, y - 33.2)) / 6.6) ** 2 <= 1.0
        )
        if not in_notch:
            front_wall.add((x, y))

    for (x, y) in front_wall:
        if is_border_4(front_wall, x, y):
            # Keep bottom/side/notch borders crisp in dark clay outline
            set_px(img, x, y, brick[0])
            continue

        front_rim_y = 30.0 + 4.8 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 12.1) ** 2)))
        if y <= front_rim_y + 0.5:
            # Thick front top lip of red clay bin flanking the notch
            if x < 11:
                set_px(img, x, y, brick[6] if x <= 8 else brick[5])
            else:
                set_px(img, x, y, brick[4] if x <= 24 else brick[3])
        else:
            # Decorative incised desert band around lower pot belly
            band_y = int(round(39.8 + 1.4 * math.sqrt(max(0.0, 1.0 - min(1.0, ((x - 15.5) / 11.0) ** 2)))))
            if y == band_y:
                set_px(img, x, y, brick[2] if x < 18 else brick[1])
            elif x <= 7:
                set_px(img, x, y, brick[5])
            elif x <= 11:
                set_px(img, x, y, red[4] if y < band_y else brick[4])
            elif x <= 18:
                set_px(img, x, y, red[3])
            elif x <= 22:
                set_px(img, x, y, red[2])
            elif x <= 25:
                set_px(img, x, y, brick[2])
            else:
                set_px(img, x, y, brick[1])

    # 5. Large stitched leather ball resting snugly in the front notch
    ball_mask = set()
    for y in range(31, 42):
        for x in range(10, 22):
            if (x - 15.5) ** 2 + (y - 36.4) ** 2 <= 4.55 ** 2:
                ball_mask.add((x, y))

    ball_inner = set()
    for (x, y) in ball_mask:
        if is_border_4(ball_mask, x, y):
            set_px(img, x, y, wood[0])
        else:
            ball_inner.add((x, y))
            d_lit = math.hypot(x - 13.7, y - 34.4)
            if d_lit < 1.35:
                set_px(img, x, y, leather[5])
            elif d_lit < 2.65:
                set_px(img, x, y, leather[4])
            elif d_lit < 4.25:
                set_px(img, x, y, leather[3])
            elif d_lit < 5.65:
                set_px(img, x, y, leather[2])
            else:
                set_px(img, x, y, leather[1])

    # Diagonal stitched cricket-ball seam across interior leather pixels
    for x in range(12, 20):
        ys = int(round(38.4 - 0.52 * (x - 12)))
        if (x, ys) in ball_inner:
            set_px(img, x, ys, leather[0])
        if x % 2 == 0:
            stitch_c = cream[5] if x <= 15 else cream[3]
            if (x, ys - 1) in ball_inner:
                set_px(img, x, ys - 1, stitch_c)
            elif (x, ys + 1) in ball_inner:
                set_px(img, x, ys + 1, stitch_c)

    return img


def draw_rocker(img, cx):
    wood = RAMP["wood"]
    cedar = RAMP["cedar"]
    rocker_mask = set()

    for y in range(18, 30):
        for x in range(int(cx - 7), int(cx + 8)):
            dx = x - cx
            # Sturdy cradle strut descending from olive hull
            in_strut = abs(dx) <= 1.6 and 18 <= y <= 26
            # Curved crescent wooden runner in 3/4 view with upturned scroll tips
            in_runner = False
            if abs(dx) <= 5.4:
                y_mid = 27.6 - 0.115 * (dx * dx) + 0.12 * dx
                if abs(y - y_mid) <= 1.35:
                    in_runner = True
                # Rounded scroll tips at front & back ends of runner
                if (dx + 4.9) ** 2 + (y - 23.8) ** 2 <= 1.25 ** 2:
                    in_runner = True
                if (dx - 4.9) ** 2 + (y - 25.0) ** 2 <= 1.25 ** 2:
                    in_runner = True
            if in_strut or in_runner:
                rocker_mask.add((x, y))

    for (x, y) in rocker_mask:
        if is_border_4(rocker_mask, x, y):
            set_px(img, x, y, wood[0])
        else:
            dx = x - cx
            y_mid = 27.6 - 0.115 * (dx * dx) + 0.12 * dx
            if y < 23 and abs(dx) <= 1.6:
                set_px(img, x, y, wood[2])
            elif y <= y_mid - 0.15:
                set_px(img, x, y, cedar[5] if dx <= 0.5 else wood[5])
            else:
                set_px(img, x, y, wood[4] if dx < 0 else (wood[3] if dx < 3 else wood[2]))


def draw_olive_gondola():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    moss = RAMP["moss"]
    cha = RAMP["cha"]
    asphalt = RAMP["asphalt"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque contact shadows under cradle and two rockers
    for y in range(25, 31):
        for x in range(6, 42):
            d_body = ((x - 23.5) / 17.5) ** 2 + ((y - 27.6) / 2.0) ** 2
            d_r1 = ((x - 14.5) / 5.8) ** 2 + ((y - 28.4) / 1.7) ** 2
            d_r2 = ((x - 32.5) / 5.8) ** 2 + ((y - 28.4) / 1.7) ** 2
            if d_body <= 1.0 or d_r1 <= 1.0 or d_r2 <= 1.0:
                set_px(img, x, y, pavement[0])
            if d_r1 <= 0.58 or d_r2 <= 0.58 or d_body <= 0.35:
                set_px(img, x, y, asphalt[0])

    # 2. Two curved wooden cradle rockers
    draw_rocker(img, 14.5)
    draw_rocker(img, 32.5)

    # 3. Long gondola cradle carved like a split olive
    hull_mask = set()
    top_bounds = {}

    for x in range(2, 46):
        u = (x - 23.5) / 21.3
        if abs(u) <= 1.0:
            lift = -2.4 * (u * u)
            yc = 9.4 + lift
            rad_sq = max(0.0, 1.0 - u * u)
            ry_top = 5.3 * math.sqrt(rad_sq) * (1.0 - 0.06 * u * u)
            ry_hull = 14.4 * math.sqrt(max(0.0, 1.0 - (u * 0.99) ** 2))
            ymin_top = yc - ry_top
            ymax_top = yc + ry_top
            y_bot = yc + ry_hull
            top_bounds[x] = (yc, ymin_top, ymax_top, y_bot)
            for y in range(2, 26):
                if ymin_top <= y <= y_bot:
                    hull_mask.add((x, y))

    # Small carved olive-stem gondola finial tips at prow & stern
    for px, py in ((2, 7), (2, 8), (45, 7), (45, 8)):
        hull_mask.add((px, py))
        if px not in top_bounds:
            top_bounds[px] = (7.5, 6.8, 8.2, 8.5)

    # Inner hollow cavity (leaving a thick fleshy green olive rim)
    cavity_mask = set()
    cavity_center = {}
    for x in range(8, 40):
        u_in = (x - 23.5) / 15.6
        if abs(u_in) <= 1.0:
            yc_in = 9.5 - 1.35 * (u_in * u_in)
            ry_in = 3.45 * math.sqrt(max(0.0, 1.0 - u_in * u_in))
            cavity_center[x] = (yc_in, ry_in)
            for y in range(5, 15):
                if yc_in - ry_in <= y <= yc_in + ry_in:
                    cavity_mask.add((x, y))

    # Shade outer hull & thick green cut-olive rim
    speckles = {(11, 17), (16, 19), (22, 18), (28, 20), (35, 17), (8, 13)}
    for (x, y) in hull_mask:
        if is_border_4(hull_mask, x, y):
            set_px(img, x, y, moss[0])
            continue
        if (x, y) in cavity_mask:
            continue

        yc, ymin_top, ymax_top, y_bot = top_bounds[x]
        hb = (x - 23.5) / 21.5

        if y <= ymax_top + 0.35:
            # Thick cut-olive top rim plane
            adj_cav = any((x + dx, y + dy) in cavity_mask for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
            if adj_cav:
                set_px(img, x, y, moss[2] if (x > 26 and y > yc) else moss[1])
            else:
                if x < 16 and y <= yc + 1.5:
                    set_px(img, x, y, moss[5])
                elif y < yc - 0.5 and x < 33:
                    set_px(img, x, y, moss[5] if x < 25 else moss[4])
                elif x < 34:
                    set_px(img, x, y, moss[4] if y < ymax_top - 0.6 else moss[3])
                elif x < 41:
                    set_px(img, x, y, moss[3])
                else:
                    set_px(img, x, y, moss[2])
        else:
            # Rounded front green olive hull face
            vf = (y - ymax_top) / max(1.0, y_bot - ymax_top)
            if (x, y) in speckles:
                set_px(img, x, y, moss[5] if x < 24 else moss[4])
            elif vf < 0.14:
                # Crisp bevel just below thick outer rim
                set_px(img, x, y, moss[2] if hb < 0.35 else moss[1])
            elif 0.44 <= vf <= 0.52 and 6 <= x <= 41:
                # Subtle carved caravan gondola rib line
                set_px(img, x, y, moss[4] if hb < 0.2 else moss[3])
            elif 0.52 < vf <= 0.60 and 6 <= x <= 41:
                set_px(img, x, y, moss[2] if hb < -0.1 else moss[1])
            elif vf < 0.44:
                if hb < -0.15:
                    set_px(img, x, y, moss[4])
                elif hb < 0.45:
                    set_px(img, x, y, moss[3])
                else:
                    set_px(img, x, y, moss[2])
            elif vf < 0.76:
                set_px(img, x, y, moss[3] if hb < -0.25 else (moss[2] if hb < 0.38 else moss[1]))
            else:
                set_px(img, x, y, moss[1])

    # Recessed inner wall of the carved olive hollow
    for (x, y) in cavity_mask:
        yc_in, _ = cavity_center[x]
        if x < 24:
            set_px(img, x, y, moss[0])
        elif x < 32:
            set_px(img, x, y, moss[1] if y < yc_in else moss[0])
        else:
            set_px(img, x, y, moss[2] if y < yc_in else moss[1])

    # 4. Dark oval baby cushion nested inside the thick green rim
    cush_mask = set()
    cush_meta = {}
    for x in range(10, 38):
        uc = (x - 23.5) / 14.0
        if abs(uc) <= 1.0:
            yc_c = 10.25 - 1.1 * (uc * uc)
            ry_c = 2.75 * math.sqrt(max(0.0, 1.0 - uc * uc))
            cush_meta[x] = (yc_c, ry_c)
            for y in range(6, 15):
                if yc_c - ry_c <= y <= yc_c + ry_c and (x, y) in cavity_mask:
                    cush_mask.add((x, y))

    for (x, y) in cush_mask:
        if is_border_4(cush_mask, x, y):
            set_px(img, x, y, cha[0])
            continue
        yc_c, _ = cush_meta[x]
        # Raised baby head-pillow on left end of dark cushion
        d_pillow = ((x - 14.5) / 3.1) ** 2 + ((y - 9.6) / 1.65) ** 2
        if d_pillow <= 1.0:
            if y <= 9 and x <= 16:
                set_px(img, x, y, cha[3])
            else:
                set_px(img, x, y, cha[2])
        elif x == 18 and y in (9, 10):
            # Soft crease next to head-pillow
            set_px(img, x, y, cha[0])
        else:
            if y <= yc_c - 0.35 and x < 32:
                set_px(img, x, y, cha[3] if x < 26 else cha[2])
            elif y <= yc_c + 0.55 and x < 34:
                set_px(img, x, y, cha[2])
            else:
                set_px(img, x, y, cha[1])

    # Quilted mattress tuft dimples on the dark oval cushion
    for tx, ty in ((23, 10), (30, 10)):
        if (tx, ty) in cush_mask and not is_border_4(cush_mask, tx, ty):
            set_px(img, tx, ty, cha[0])
        if (tx + 1, ty) in cush_mask and not is_border_4(cush_mask, tx + 1, ty):
            set_px(img, tx + 1, ty, cha[3])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-oasis-orange-reamer-stool", (32, 32), draw_orange_reamer_stool),
        ("fa-desert-palm-frond-cricket-bat-bin", (32, 48), draw_cricket_bat_bin),
        ("fa-caravan-olive-gondola", (48, 32), draw_olive_gondola),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()