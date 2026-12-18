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


def hex_to_rgba(h):
    if h[0] == "#":
        h = h[1:]
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


def put(img, x, y, col):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, col)


def validate_image(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: unexpected size {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a}")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: color not in palette")


def draw_apricot_leather_roll():
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    wood = PAL["wood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # Contact shadow under reed mat
    hline(img, 3, 29, 14, asphalt[0])
    put(img, 2, 14, pavement[0])
    put(img, 30, 14, pavement[0])
    vline(img, 30, 6, 13, pavement[0])

    # Reed mat base and outline
    draw.rectangle([2, 3, 28, 13], fill=straw[2], outline=straw[0])
    vline(img, 1, 5, 12, straw[0])
    vline(img, 29, 4, 12, straw[0])

    # Horizontal reed stalks across mat top surface
    for y in range(4, 12):
        for x in range(2, 29):
            if y % 2 == 0:
                if x < 10 and y <= 8:
                    col = straw[5] if (x + y) % 5 == 0 else straw[4]
                elif x < 23:
                    col = straw[4]
                else:
                    col = straw[3]
                if (x + (y // 2) * 3) % 7 == 0:
                    col = straw[3]
            else:
                col = straw[2] if x < 24 else straw[1]
            put(img, x, y, col)

    # Frayed reed tips at left and right ends
    for y in range(4, 13):
        if y % 2 == 0:
            put(img, 2, y, straw[3])
            put(img, 29, y, straw[1])
            if y in (6, 10):
                put(img, 30, y, straw[0])
        else:
            put(img, 1, y, straw[0])

    # Front thickness of reed mat
    for x in range(2, 29):
        put(img, x, 12, straw[1] if x % 2 == 0 else straw[2])
        put(img, x, 13, straw[0])
    put(img, 29, 13, straw[0])

    # Woven twine bindings near mat borders
    for bx in (3, 27):
        for y in range(4, 13):
            put(img, bx, y, wood[3] if y % 2 == 0 else wood[1])
        put(img, bx, 3, wood[0])
        put(img, bx, 13, wood[0])

    # Soft cast shadow of apricot roll and flap on mat
    hline(img, 5, 14, 13, wood[0])
    for x in range(13, 27):
        put(img, x, 12, straw[1])
    put(img, 26, 9, straw[1])
    put(img, 26, 10, straw[1])
    put(img, 27, 8, straw[1])

    # Wavy unrolled apricot flap spreading right
    top_wave = {
        11: 4, 12: 4, 13: 4, 14: 4,
        15: 5, 16: 5, 17: 5,
        18: 4, 19: 4, 20: 4, 21: 4,
        22: 5, 23: 5, 24: 5, 25: 6,
    }
    bot_wave = {
        11: 11, 12: 11, 13: 11,
        14: 12, 15: 12, 16: 12,
        17: 11, 18: 11, 19: 11,
        20: 12, 21: 12, 22: 12, 23: 12,
        24: 11, 25: 10,
    }

    for x in range(11, 26):
        ty = top_wave[x]
        by = bot_wave[x]
        put(img, x, ty, orange[0])
        put(img, x, by, orange[0])
        for y in range(ty + 1, by):
            if y == by - 1:
                col = orange[2] if x in (17, 18, 19, 24) else orange[1]
            else:
                wave_phase = (x + (y // 2)) % 6
                if wave_phase in (0, 1):
                    col = orange[4]
                elif wave_phase == 2:
                    col = orange[5] if y <= ty + 2 and x < 22 else orange[4]
                elif wave_phase in (3, 4):
                    col = orange[3]
                else:
                    col = orange[2]
            put(img, x, y, col)

    # Rounded wavy right border of apricot sheet
    vline(img, 25, 6, 10, orange[3])
    put(img, 25, 6, orange[0])
    put(img, 25, 7, orange[4])
    put(img, 25, 10, orange[1])
    put(img, 25, 11, orange[0])
    vline(img, 26, 7, 10, orange[0])

    # Dried apricot highlights and fruit speckles
    put(img, 16, 7, orange[5])
    put(img, 20, 6, yellow[4])
    put(img, 15, 9, orange[2])
    put(img, 22, 8, orange[2])

    # Rolled apricot cylinder receding toward back
    hline(img, 6, 11, 1, orange[0])
    put(img, 5, 2, orange[0])
    put(img, 12, 2, orange[0])
    hline(img, 6, 8, 2, orange[5])
    hline(img, 9, 10, 2, orange[4])
    put(img, 11, 2, orange[3])

    for y in (3, 4):
        put(img, 4, y, orange[0])
        put(img, 13, y, orange[0])
        put(img, 5, y, orange[4])
        hline(img, 6, 8, y, orange[5] if y == 3 else orange[4])
        hline(img, 9, 10, y, orange[4] if y == 3 else orange[3])
        put(img, 11, y, orange[3])
        put(img, 12, y, orange[2])
    put(img, 7, 3, yellow[4])

    # Crease shadow where unrolled sheet meets cylinder
    vline(img, 14, 5, 9, orange[1])
    put(img, 14, 10, orange[2])

    # Thick coiled spiral end facing forward
    spiral_rows = {
        5:  [0, 4, 5, 5, 5, 4, 4, 3, 2, 0],
        6:  [0, 4, 5, 1, 0, 0, 0, 1, 3, 0],
        7:  [0, 4, 0, 4, 5, 5, 4, 0, 3, 0],
        8:  [0, 4, 0, 5, 0, 0, 4, 0, 2, 0],
        9:  [0, 3, 0, 4, 3, 4, 3, 0, 2, 0],
        10: [0, 3, 1, 0, 0, 0, 1, 2, 3, 3],
        11: [-1, 0, 3, 3, 2, 2, 2, 2, 2, 2],
        12: [-1, -1, 0, 0, 0, 0, 0, 0, 0, 0],
    }
    for y, row in spiral_rows.items():
        for dx, idx in enumerate(row):
            if idx >= 0:
                put(img, 4 + dx, y, orange[idx])

    return img


def draw_palm_fan_blade(img, hx, hy, theta0, radius, spread, shade_bias, henna_dots):
    navy = PAL["navy"]
    cream = PAL["cream"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]

    w, h = img.size
    mask = [[False] * w for _ in range(h)]
    pleat_map = [[0] * w for _ in range(h)]
    u_map = [[0.0] * w for _ in range(h)]
    r_map = [[0.0] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            dx = x - hx
            dy = y - hy
            r = math.hypot(dx, dy)
            if r < 1.2:
                mask[y][x] = True
                r_map[y][x] = r
                continue
            ang = math.atan2(dy, dx)
            da = (ang - theta0 + math.pi) % (2 * math.pi) - math.pi
            if abs(da) <= spread:
                u = da / spread
                scallop = 1.65 * abs(math.cos(u * 2.5 * math.pi))
                shoulder = 1.0 - 0.16 * (u * u)
                r_max = radius * shoulder + scallop
                if r <= r_max:
                    mask[y][x] = True
                    u_map[y][x] = u
                    r_map[y][x] = r
                    rib_phase = math.sin(u * 5.0 * math.pi)
                    if rib_phase > 0.25:
                        pleat_map[y][x] = 1
                    elif rib_phase < -0.35:
                        pleat_map[y][x] = -1
                    else:
                        pleat_map[y][x] = 0

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if not (0 <= nx < w and 0 <= ny < h) or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, navy[0])
            else:
                u = u_map[y][x]
                r = r_map[y][x]
                base = 3 + shade_bias
                if u < -0.15:
                    base += 1
                elif u > 0.35:
                    base -= 1
                if r > radius * 0.78 and u < 0.25:
                    base += 1
                idx = max(1, min(5, base + pleat_map[y][x]))
                put(img, x, y, navy[idx])

                if henna_dots:
                    if abs(r - radius * 0.62) < 0.55 and abs(math.cos(u * 2.5 * math.pi)) > 0.85:
                        put(img, x, y, cream[4])
                    elif abs(r - radius * 0.40) < 0.5 and abs(u) < 0.08:
                        put(img, x, y, cream[4])

    ix = int(round(hx))
    iy = int(round(hy))
    for dy in range(-1, 2):
        for dx in range(-2, 3):
            if abs(dx) + abs(dy) <= 2:
                if abs(dx) == 2 or dy == 1:
                    col = wood[0]
                elif dx <= 0:
                    col = cedar[5] if dy <= 0 else cedar[4]
                else:
                    col = cedar[3]
                put(img, ix + dx, iy + dy, col)


def draw_oasis_henna_hand_fan():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)

    brick = PAL["brick"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # Contact shadow under terracotta stand
    hline(img, 7, 25, 29, asphalt[0])
    hline(img, 8, 24, 30, pavement[0])
    put(img, 6, 29, pavement[0])
    put(img, 26, 29, pavement[0])
    put(img, 26, 28, pavement[0])

    # Left angled indigo palm fan
    draw_palm_fan_blade(img, 10.5, 18.5, -math.pi / 2 - 0.55, 11.3, 0.58, 0, True)

    # Right angled indigo palm fan
    draw_palm_fan_blade(img, 20.8, 19.0, -math.pi / 2 + 0.55, 10.8, 0.58, -1, True)

    # Low terracotta block top surface
    hline(img, 8, 23, 21, brick[0])
    for x in range(7, 25):
        if x in (7, 24):
            col = brick[0]
        elif x < 15:
            col = brick[6]
        else:
            col = brick[5]
        put(img, x, 22, col)
    for x in range(6, 26):
        if x in (6, 25):
            col = brick[0]
        elif x < 19:
            col = brick[5]
        else:
            col = brick[4]
        put(img, x, 23, col)
    for x in range(6, 26):
        if x in (6, 25):
            col = brick[0]
        elif x < 18:
            col = brick[6]
        else:
            col = brick[5]
        put(img, x, 24, col)

    # Terracotta block front face and right shaded bevel
    for y in range(25, 29):
        for x in range(6, 26):
            if x in (6, 25):
                col = brick[0]
            elif y == 28 and x in (7, 24):
                col = brick[0]
            elif x >= 22:
                col = brick[2] if x < 24 else brick[1]
            elif y == 28:
                col = brick[2]
            else:
                col = brick[4] if x < 18 else brick[3]
            put(img, x, y, col)
    hline(img, 8, 23, 29, brick[0])

    # Henna relief pattern along front terracotta face
    for mx in (9, 13, 17, 21):
        put(img, mx, 26, cream[4] if mx < 19 else brick[5])
        put(img, mx + 1, 26, brick[2])
        put(img, mx - 1, 27, brick[5] if mx < 19 else brick[4])
        put(img, mx, 27, brick[1])

    # Side fan stems anchored in top holes of terracotta block
    for sx, sy in ((10, 22), (11, 22), (20, 22), (21, 22)):
        put(img, sx, sy, brick[0])
    for y in range(19, 23):
        put(img, 9, y, wood[0])
        put(img, 10, y, cedar[4])
        put(img, 11, y, wood[2])
        put(img, 20, y, cedar[3])
        put(img, 21, y, wood[2])
        put(img, 22, y, wood[0])

    # Tall center indigo palm fan
    draw_palm_fan_blade(img, 15.5, 16.8, -math.pi / 2, 13.6, 0.58, 0, True)

    # Center fan stem entering forward hole in terracotta block
    put(img, 14, 23, brick[1])
    put(img, 17, 23, brick[1])
    for y in range(18, 24):
        put(img, 14, y, wood[0])
        put(img, 15, y, cedar[5] if y < 21 else cedar[4])
        put(img, 16, y, wood[3])
        put(img, 17, y, wood[0])
    hline(img, 15, 16, 23, brick[0])

    return img


def draw_sandal_runner(img, cx):
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]

    rows = [
        (21, 4, 4, -1),
        (22, 4, 4, 0),
        (23, 4, 4, 0),
        (24, 5, 5, 1),
        (25, 6, 5, 1),
        (26, 6, 5, 1),
        (27, 5, 4, 1),
        (28, 3, 2, 1),
    ]
    spans = {}
    for y, hl, hr, sh in rows:
        spans[y] = (cx - hl + sh, cx + hr + sh)

    for y, span in spans.items():
        x1, x2 = span
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2:
                put(img, x, y, wood[0])
            elif y == 28:
                put(img, x, y, wood[0])
            elif y == 27:
                prev_x1, prev_x2 = spans[28]
                if x < prev_x1 or x > prev_x2:
                    put(img, x, y, wood[0])
                else:
                    put(img, x, y, wood[3] if x <= cx else wood[2])
            elif y == 26:
                next_x1, next_x2 = spans[27]
                if x < next_x1 or x > next_x2:
                    put(img, x, y, wood[0])
                elif x == x1 + 1:
                    put(img, x, y, cedar[5])
                elif x == x2 - 1:
                    put(img, x, y, wood[3])
                else:
                    put(img, x, y, cedar[4] if x <= cx + 1 else cedar[3])
            else:
                if x == x1 + 1:
                    col = cedar[5]
                elif x == x2 - 1:
                    col = cedar[3]
                else:
                    col = cedar[4] if (x + y) % 2 == 0 else cedar[3]
                put(img, x, y, col)

    hline(img, cx - 2, cx + 3, 24, straw[3])
    hline(img, cx - 1, cx + 2, 24, straw[4])
    put(img, cx - 3, 25, straw[2])
    put(img, cx + 4, 25, straw[1])


def bassinet_top_y(x):
    if x <= 4:
        return 9
    if x <= 6:
        return 7
    if x <= 11:
        return 6
    if x <= 14:
        return 7
    if x <= 34:
        return 8
    if x <= 37:
        return 9
    if x <= 39:
        return 10
    return 11


def bassinet_front_rim_y(x):
    if x <= 3:
        return 12
    if x <= 5:
        return 14
    if x <= 9:
        return 15
    if x <= 33:
        return 16
    if x <= 37:
        return 15
    if x <= 39:
        return 14
    return 12


def bassinet_bottom_y(x):
    if x <= 3:
        return 14
    if x == 4:
        return 17
    if x == 5:
        return 19
    if x == 6:
        return 20
    if x <= 8:
        return 21
    if x <= 11:
        return 22
    if x <= 32:
        return 23
    if x <= 35:
        return 22
    if x <= 37:
        return 21
    if x == 38:
        return 20
    if x == 39:
        return 19
    if x == 40:
        return 16
    return 14


def render_loop_handle_part(img, loop_pixels, loop_set, draw_back_leg):
    straw = PAL["straw"]
    wood = PAL["wood"]
    for x, y, dx, dy in loop_pixels:
        is_back_leg = x <= 39 and y >= 7
        if draw_back_leg and not is_back_leg:
            continue
        if not draw_back_leg and is_back_leg:
            continue
        is_edge = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in loop_set:
                is_edge = True
                break
        if is_edge:
            put(img, x, y, straw[0] if y < 11 else wood[0])
        else:
            braid = (x + y) % 2
            if dy < -0.2 or dx < 0:
                col = straw[5] if braid == 0 else straw[4]
            else:
                col = straw[3] if braid == 0 else straw[2]
            put(img, x, y, col)


def draw_palm_fibre_travel_bassinet():
    img = Image.new("RGBA", (48, 32), TRANSPARENT)

    straw = PAL["straw"]
    wood = PAL["wood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    pavement = PAL["pavement"]
    asphalt = PAL["asphalt"]

    # Contact shadow under sandal runners and basket base
    hline(img, 8, 19, 29, asphalt[0])
    hline(img, 9, 18, 30, pavement[0])
    hline(img, 25, 36, 29, asphalt[0])
    hline(img, 26, 35, 30, pavement[0])
    hline(img, 18, 26, 25, pavement[0])
    hline(img, 19, 25, 26, asphalt[0])

    # Back heel tip of left runner visible behind head end
    hline(img, 5, 8, 19, wood[0])
    hline(img, 6, 8, 20, wood[3])
    hline(img, 6, 8, 21, wood[0])

    # Broad sandal-shaped runners
    draw_sandal_runner(img, 13)
    draw_sandal_runner(img, 30)

    # Precompute high loop handle geometry at foot end
    loop_pixels = []
    for y in range(2, 16):
        for x in range(34, 46):
            shift = (8.8 - y) * 0.25
            dx = (x - (39.8 + shift)) / 4.6
            dy = (y - 8.8) / 6.5
            dist = math.hypot(dx, dy)
            if 0.50 <= dist <= 1.02:
                loop_pixels.append((x, y, dx, dy))
    loop_set = {(x, y) for (x, y, _, _) in loop_pixels}

    # Back post of high loop handle tucked behind rim
    render_loop_handle_part(img, loop_pixels, loop_set, True)

    # Woven bassinet body, braided rims, and saffron blanket interior
    for x in range(3, 42):
        yt = bassinet_top_y(x)
        yf = bassinet_front_rim_y(x)
        yb = bassinet_bottom_y(x)

        put(img, x, yt, straw[0])
        if x in (3, 41):
            vline(img, x, yt, yb, straw[0] if x == 3 else wood[0])
            continue

        if yt + 1 < yf:
            put(img, x, yt + 1, straw[5] if (x % 2 == 0 and x < 30) else straw[4])
        if yt + 2 < yf:
            put(img, x, yt + 2, straw[2] if x > 28 else straw[3])

        inner_top = yt + 3
        inner_bot = yf - 2
        for y in range(inner_top, inner_bot + 1):
            if y == inner_top:
                col = orange[1] if x > 13 else straw[1]
            elif x <= 13:
                if x == 13:
                    col = orange[2]
                elif y <= inner_top + 2 and x <= 11:
                    col = yellow[5] if (x + y) % 3 == 0 else yellow[4]
                else:
                    col = orange[4]
            else:
                fold = (x + y) % 7
                if x >= 35:
                    col = orange[2] if y >= inner_bot - 1 else orange[3]
                elif fold == 0:
                    col = orange[2]
                elif fold in (1, 2):
                    col = orange[3]
                elif fold in (3, 4):
                    col = orange[4]
                else:
                    col = yellow[4] if y <= inner_top + 2 else orange[4]
            put(img, x, y, col)

        if yf - 1 > yt:
            braid_hi = straw[5] if (x % 2 == 0 and x < 28) else straw[4]
            if x > 34:
                braid_hi = straw[3]
            put(img, x, yf - 1, braid_hi)
        put(img, x, yf, straw[3] if (x % 2 == 1 and x < 30) else straw[2])

        for y in range(yf + 1, yb):
            if y == yf + 1:
                col = straw[1] if x > 26 else straw[2]
            else:
                weave = ((x // 2) + y) % 2
                light = 3
                if x < 24 and y <= yf + 4:
                    light = 4
                if x >= 31 or y >= yb - 2:
                    light = 2
                if x >= 36 and y >= yb - 3:
                    light = 1
                delta = 0
                if weave == 0 and light < 4:
                    delta = 1
                elif weave == 1 and light > 1:
                    delta = -1
                idx = max(1, min(5, light + delta))
                if x in (9, 11, 13) and y == yf + 2:
                    idx = 5
                col = straw[idx]
            put(img, x, y, col)

        put(img, x, yb, straw[0] if x < 20 else wood[0])

    # Close stepped side contours cleanly
    for x in range(3, 41):
        yt1 = bassinet_top_y(x)
        yt2 = bassinet_top_y(x + 1)
        if abs(yt2 - yt1) > 1:
            vline(img, x if yt1 < yt2 else x + 1, min(yt1, yt2), max(yt1, yt2), straw[0])
        yb1 = bassinet_bottom_y(x)
        yb2 = bassinet_bottom_y(x + 1)
        if abs(yb2 - yb1) > 1:
            vline(img, x if yb1 > yb2 else x + 1, min(yb1, yb2), max(yb1, yb2), wood[0])

    # Top arch and front post of high loop handle
    render_loop_handle_part(img, loop_pixels, loop_set, False)

    # Woven binding collar where loop handle meets foot rim
    hline(img, 39, 41, 13, wood[2])
    hline(img, 39, 41, 14, straw[4])
    put(img, 38, 14, wood[0])
    put(img, 42, 14, wood[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output directory argument")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-desert-apricot-leather-roll", (32, 16), draw_apricot_leather_roll()),
        ("fa-oasis-henna-hand-fan", (32, 32), draw_oasis_henna_hand_fan()),
        ("fa-palm-fibre-travel-bassinet", (48, 32), draw_palm_fibre_travel_bassinet()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path)


if __name__ == "__main__":
    main()