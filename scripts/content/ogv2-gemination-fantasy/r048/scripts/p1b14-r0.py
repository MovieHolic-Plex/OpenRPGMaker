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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put_px(img, x, y, color):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def get_alpha(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        return img.getpixel((x, y))[3]
    return 0


def draw_breadfruit(img, cx, cy, rx, ry, phase):
    foliage = PAL["foliage"]
    w, h = img.size
    mask = set()
    for y in range(h):
        for x in range(w):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            theta = math.atan2(dy, dx)
            r_lim = 1.0 + 0.055 * math.cos(7.0 * theta + phase)
            if math.hypot(dx, dy) <= r_lim:
                mask.add((x, y))

    lx, ly, lz = -0.58, -0.62, 0.53
    for (x, y) in mask:
        is_edge = any(
            (x + ox, y + oy) not in mask
            for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, foliage[0])
            continue

        nx = (x - cx) / rx
        ny = (y - cy) / ry
        nz_sq = max(0.05, 1.0 - nx * nx - ny * ny)
        nz = math.sqrt(nz_sq)
        dot = max(0.0, nx * lx + ny * ly + nz * lz)
        val = 1.15 + 4.35 * dot

        p_int = int(round(phase * 3))
        row = (y + p_int) // 2
        sub_y = (y + p_int) % 2
        col = (x + (row % 2) + p_int) % 3
        if sub_y == 0 and col == 1:
            val += 1.05
        elif sub_y == 1 and col == 2:
            val -= 0.95

        idx = max(1, min(6, int(round(val))))
        put_px(img, x, y, foliage[idx])


def draw_breadfruit_sling():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    straw = PAL["straw"]
    wood = PAL["wood"]
    foliage = PAL["foliage"]
    pavement = PAL["pavement"]

    # 1. Soft contact shadow beneath the main sling belly
    for y in range(23, 30):
        for x in range(5, 27):
            d = math.hypot((x - 15.5) / 9.8, (y - 26.5) / 2.5)
            if d <= 0.80:
                put_px(img, x, y, pavement[0])
            elif d <= 1.0:
                put_px(img, x, y, pavement[1])

    # 2. Thick lifting loops laid outward on the quay (left & right)
    loop_specs = [
        (4.4, 21.5, True),
        (26.6, 21.5, False),
    ]
    all_loop_pixels = set()
    for lcx, lcy, is_left in loop_specs:
        lmask = set()
        for y in range(16, 28):
            for x in range(0, 32):
                d_out = math.hypot((x - lcx) / 3.8, (y - lcy) / 4.0)
                d_in = math.hypot((x - lcx) / 1.35, (y - lcy) / 1.55)
                if d_out <= 1.0 and d_in >= 1.0:
                    lmask.add((x, y))
        # Connect loop smoothly into sling corner
        if is_left:
            for y in range(17, 24):
                for x in range(6, 9):
                    lmask.add((x, y))
        else:
            for y in range(17, 24):
                for x in range(23, 26):
                    lmask.add((x, y))

        all_loop_pixels |= lmask

        # Contact shadow right under the rope loop on the quay
        for (x, y) in lmask:
            if (x, y + 1) not in lmask and get_alpha(img, x, y + 1) == 0:
                put_px(img, x, y + 1, pavement[0])

        for (x, y) in lmask:
            is_edge = any(
                (x + ox, y + oy) not in lmask
                for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                put_px(img, x, y, straw[0])
            else:
                twist = (x + y) % 3
                if is_left:
                    if y <= 20:
                        c = straw[5] if twist == 0 else straw[4]
                    else:
                        c = straw[4] if twist == 0 else straw[3]
                else:
                    if y <= 20:
                        c = straw[4] if twist == 0 else straw[3]
                    else:
                        c = straw[3] if twist == 0 else straw[2]
                put_px(img, x, y, c)

    # 3. Back rim & dark hollow of the shallow tan cargo sling
    for y in range(11, 20):
        for x in range(6, 26):
            d = math.hypot((x - 15.5) / 9.8, (y - 16.2) / 4.4)
            if d <= 1.0:
                d_inner = math.hypot((x - 15.5) / 8.6, (y - 16.8) / 3.4)
                if d > 0.90:
                    put_px(img, x, y, straw[0])
                elif d_inner > 1.0:
                    put_px(img, x, y, straw[4] if x < 16 else straw[3])
                else:
                    put_px(img, x, y, straw[1])

    # 4. Three large knobbly green breadfruits bulging above the sling
    # Back-right fruit
    draw_breadfruit(img, 20.5, 10.6, 5.8, 5.5, 1.1)
    # Back-left fruit
    draw_breadfruit(img, 10.5, 10.6, 5.8, 5.5, 0.3)
    # Woody stems for back fruits
    for (sx, sy, sc) in [
        (9, 6, foliage[1]), (8, 5, wood[0]), (9, 5, wood[0]),
        (8, 4, wood[4]), (7, 4, wood[0]), (9, 4, wood[0]),
        (7, 3, wood[5]), (6, 3, wood[0]), (8, 3, wood[0]), (7, 2, wood[0]),
        (22, 6, foliage[1]), (22, 5, wood[0]), (23, 5, wood[0]),
        (23, 4, wood[3]), (22, 4, wood[0]), (24, 4, wood[0]),
        (24, 3, wood[4]), (23, 3, wood[0]), (25, 3, wood[0]), (24, 2, wood[0]),
    ]:
        put_px(img, sx, sy, sc)

    # Front-center fruit bulging prominently forward
    draw_breadfruit(img, 15.5, 14.8, 6.3, 5.8, 2.2)
    for (sx, sy, sc) in [
        (13, 11, foliage[1]),
        (12, 10, wood[0]), (13, 10, wood[4]), (14, 10, wood[0]),
        (11, 9, wood[0]), (12, 9, wood[5]), (13, 9, wood[0]),
        (12, 8, wood[0]),
    ]:
        put_px(img, sx, sy, sc)

    # 5. Front bowl & rolled rope hem of the shallow tan cargo sling
    for x in range(6, 26):
        t = (x - 15.5) / 9.5
        y_top = int(round(19.0 - 3.2 * (t * t)))
        y_bot = int(round(26.2 - 3.8 * (t * t)))
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x in (6, 25):
                put_px(img, x, y, straw[0])
            elif y == y_top + 1:
                twist = (x + y) % 3 == 0
                if x < 14:
                    put_px(img, x, y, straw[5] if not twist else straw[4])
                elif x < 20:
                    put_px(img, x, y, straw[4] if not twist else straw[3])
                else:
                    put_px(img, x, y, straw[3] if not twist else straw[2])
            else:
                checker = (x + y) % 2 == 0
                if y == y_bot - 1:
                    put_px(img, x, y, straw[2] if (x < 15 and checker) else straw[1])
                elif x < 13:
                    put_px(img, x, y, straw[4] if checker else straw[3])
                elif x < 20:
                    put_px(img, x, y, straw[3] if checker else straw[2])
                else:
                    put_px(img, x, y, straw[2] if checker else straw[1])

    # Whipped corner grommet bindings tying the sling into the thick loops
    for gx in (7, 8, 23, 24):
        is_left_g = gx < 16
        for gy in range(17, 22):
            if gy in (17, 21):
                put_px(img, gx, gy, straw[0])
            else:
                if is_left_g:
                    put_px(img, gx, gy, straw[4] if gx == 7 else straw[2])
                else:
                    put_px(img, gx, gy, straw[3] if gx == 23 else straw[1])

    return img


def draw_dory_rocker():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    navy = PAL["navy"]
    white = PAL["white"]
    wood = PAL["wood"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadows under the two rockers & hull
    for x in range(8, 39):
        if 10 <= x <= 16 or 30 <= x <= 36:
            put_px(img, x, 29, pavement[0])
            put_px(img, x, 30, pavement[1])
        elif 8 <= x <= 18 or 28 <= x <= 38:
            put_px(img, x, 29, pavement[1])
        else:
            put_px(img, x, 29, pavement[1])

    # 2. Two broad curved wooden rockers visible beneath the hull
    for rcx in (13.0, 33.0):
        rmask = set()
        top_map = {}
        bot_map = {}
        for x in range(int(rcx - 8), int(rcx + 8) + 1):
            dx = x - rcx
            curve = 4.6 * ((dx / 8.0) ** 2)
            yb = int(round(29.0 - curve))
            yt = yb - (3 if abs(dx) >= 7 else 4)
            top_map[x] = yt
            bot_map[x] = yb
            y_start = 20 if abs(dx) <= 3 else yt
            for y in range(y_start, yb + 1):
                rmask.add((x, y))

        for (x, y) in rmask:
            dx = x - rcx
            is_edge = any(
                (x + ox, y + oy) not in rmask
                for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                put_px(img, x, y, wood[0])
            elif abs(dx) > 3 and y == top_map[x] + 1:
                put_px(img, x, y, wood[6] if dx < 0 else wood[5])
            elif y == bot_map[x] - 1:
                put_px(img, x, y, wood[2] if dx <= 0 else wood[1])
            else:
                if dx < -1:
                    put_px(img, x, y, wood[4])
                elif dx <= 2:
                    put_px(img, x, y, wood[3])
                else:
                    put_px(img, x, y, wood[2])

    # Curve definitions for the 3/4 clinker dory hull (stern left, pointed bow right)
    def y_back_fn(x):
        if x <= 22:
            t = max(0.0, (22.0 - x) / 18.0)
            return 6.0 - 1.5 * (t ** 1.5)
        t = (x - 22.0) / 23.0
        return 6.0 - 2.0 * (t ** 1.45)

    def y_front_fn(x):
        if x <= 23:
            t = max(0.0, (23.0 - x) / 16.0)
            return 14.0 - 3.0 * (t ** 1.5)
        t = (x - 23.0) / 22.0
        return 14.0 - 9.0 * (t ** 1.4)

    def y_keel_fn(x):
        if x <= 23:
            t = max(0.0, (23.0 - x) / 13.0)
            return 23.0 - 2.0 * (t ** 1.5)
        if x <= 37:
            t = (x - 23.0) / 14.0
            return 23.0 - 1.5 * (t ** 1.5)
        t = (x - 37.0) / 8.0
        return 21.5 - 16.5 * (t ** 1.15)

    # 3. Cradle interior (far inner wall, ribs, and dark mattress base)
    for x in range(5, 44):
        yb = int(round(y_back_fn(x)))
        yf = int(round(y_front_fn(x)))
        if x < 7:
            yf = int(round(5.0 + 6.0 * ((x - 4.0) / 3.0)))
        for y in range(yb + 1, yf + 1):
            if y == yb + 1:
                put_px(img, x, y, blue[0])
            elif y >= yf - 2 and x < 38:
                put_px(img, x, y, navy[2] if (x + y) % 3 != 0 else navy[1])
            else:
                if x % 5 == 0:
                    put_px(img, x, y, blue[0])
                else:
                    put_px(img, x, y, blue[1] if x > 26 else blue[2])

    # 4. Back raised blue rim
    for x in range(4, 46):
        yb = int(round(y_back_fn(x)))
        put_px(img, x, yb - 1, blue[0])
        put_px(img, x, yb, blue[5] if x < 24 else blue[4])
        if x < 43:
            put_px(img, x, yb + 1, blue[0])

    # 5. White pillow nestled inside the raised rim at the stern/head end
    pmask = set()
    for y in range(5, 14):
        for x in range(8, 20):
            px_c = 13.5
            py_c = 9.2 + 0.12 * (x - 13.5)
            dx = (x - px_c) / 5.7
            dy = (y - py_c) / 3.2
            if (dx * dx + dy * dy) <= 1.0:
                pmask.add((x, y))

    for (x, y) in pmask:
        is_edge = any(
            (x + ox, y + oy) not in pmask
            for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            put_px(img, x, y, white[0])
        else:
            if x <= 14 and y <= 8:
                put_px(img, x, y, white[6])
            elif x <= 16 and y <= 9:
                if 13 <= x <= 15 and y == 9:
                    put_px(img, x, y, white[3])
                else:
                    put_px(img, x, y, white[5])
            elif x >= 17 or y >= 11:
                put_px(img, x, y, white[2])
            else:
                put_px(img, x, y, white[4])

    # 6. Angled left transom stern face (x=4..10)
    tmask = set()
    for x in range(4, 11):
        # Top edge from (4, 5) to (7, 11), then chine from (7, 11) to (10, 21)
        if x <= 7:
            yt = int(round(5.0 + 6.0 * ((x - 4.0) / 3.0)))
        else:
            yt = int(round(11.0 + 10.0 * ((x - 7.0) / 3.0)))
        # Bottom-left outer stern edge from (4, 5) -> (6, 15) -> (10, 21)
        if x <= 6:
            yb = int(round(5.0 + 10.0 * ((x - 4.0) / 2.0)))
        else:
            yb = int(round(15.0 + 6.0 * ((x - 6.0) / 4.0)))
        lo, hi = min(yt, yb), max(yt, yb)
        for y in range(lo, hi + 1):
            tmask.add((x, y))

    for (x, y) in tmask:
        is_left_outer = (x - 1, y) not in tmask or (x, y + 1) not in tmask
        is_top_outer = (x, y - 1) not in tmask and x <= 7
        if is_left_outer or is_top_outer:
            put_px(img, x, y, blue[0])
        else:
            if y in (10, 14, 18):
                put_px(img, x, y, blue[2])
            elif y < 14:
                put_px(img, x, y, blue[4])
            else:
                put_px(img, x, y, blue[3])

    # 7. Front clinker-built blue hull side (3 overlapping lapstrake planks)
    for x in range(7, 46):
        yf = int(round(y_front_fn(x)))
        yk = int(round(y_keel_fn(x)))
        if x < 10:
            y_chine = int(round(11.0 + 10.0 * ((x - 7.0) / 3.0)))
            yk = min(yk, y_chine)

        top_y = yf + 1
        bot_y = yk
        span = bot_y - top_y
        if span >= 0:
            p1 = int(round(top_y + 0.34 * span))
            p2 = int(round(top_y + 0.68 * span))
            for y in range(top_y, bot_y + 1):
                if y == bot_y or x == 45:
                    put_px(img, x, y, blue[0])
                elif x <= 10 and y == yk:
                    put_px(img, x, y, blue[5])
                elif span >= 5:
                    if y == top_y:
                        put_px(img, x, y, blue[1] if x < 32 else blue[0])
                    elif y == p1 - 1:
                        c = blue[5] if x < 22 else (blue[4] if x < 34 else blue[3])
                        put_px(img, x, y, c)
                    elif y == p1:
                        put_px(img, x, y, blue[1] if x < 26 else blue[0])
                    elif y == p2 - 1:
                        put_px(img, x, y, blue[4] if x < 26 else blue[3])
                    elif y == p2:
                        put_px(img, x, y, blue[0])
                    elif y < p1 - 1:
                        if x % 5 == 2 and y == p1 - 2:
                            put_px(img, x, y, blue[5] if x < 28 else blue[4])
                        else:
                            c = blue[4] if x < 20 else (blue[3] if x < 33 else blue[2])
                            put_px(img, x, y, c)
                    elif y < p2 - 1:
                        if x % 5 == 4 and y == p2 - 2:
                            put_px(img, x, y, blue[4] if x < 28 else blue[3])
                        else:
                            put_px(img, x, y, blue[3] if x < 24 else blue[2])
                    else:
                        put_px(img, x, y, blue[2] if x < 22 else blue[1])
                else:
                    if y == top_y:
                        put_px(img, x, y, blue[1])
                    else:
                        put_px(img, x, y, blue[3] if x < 41 else blue[2])

    # Crisp chine highlight separating left transom from front hull
    for x in range(7, 10):
        yc = int(round(11.0 + 10.0 * ((x - 7.0) / 3.0)))
        put_px(img, x, yc - 1, blue[5])

    # 8. Front raised rim & pointed bow stem cap (overlaps bottom of pillow cleanly)
    for x in range(7, 46):
        yf = int(round(y_front_fn(x)))
        put_px(img, x, yf - 1, blue[0])
        put_px(img, x, yf, blue[5] if x < 25 else blue[4])
        if x < 44:
            put_px(img, x, yf + 1, blue[0] if x > 36 else blue[2])

    # Pointed bow tip reinforcement so the bow point is razor-crisp
    put_px(img, 44, 4, blue[0])
    put_px(img, 44, 5, blue[4])
    put_px(img, 44, 6, blue[0])
    put_px(img, 45, 4, blue[0])
    put_px(img, 45, 5, blue[0])

    return img


def draw_diver_seat():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    pavement = PAL["pavement"]

    # 1. Soft contact shadow under the two splayed lead weights
    for x in range(2, 11):
        put_px(img, x, 28, pavement[0] if 3 <= x <= 9 else pavement[1])
        if 3 <= x <= 9:
            put_px(img, x, 29, pavement[1])
    for x in range(21, 30):
        put_px(img, x, 28, pavement[0] if 22 <= x <= 28 else pavement[1])
        if 22 <= x <= 28:
            put_px(img, x, 29, pavement[1])
    for x in range(11, 21):
        put_px(img, x, 28, pavement[1])

    # 2. Two heavy splayed lead weights (left & right)
    left_spans = {
        17: (5, 10),
        18: (5, 10),
        19: (4, 10),
        20: (4, 10),
        21: (3, 9),
        22: (3, 9),
        23: (2, 9),
        24: (2, 9),
        25: (2, 8),
        26: (2, 8),
        27: (2, 8),
    }

    for side in ("left", "right"):
        wmask = set()
        for y, (xl, xr) in left_spans.items():
            for x in range(xl, xr + 1):
                wx = x if side == "left" else (31 - x)
                wmask.add((wx, y))

        for (x, y) in wmask:
            is_edge = any(
                (x + ox, y + oy) not in wmask
                for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                put_px(img, x, y, steel[0])
                continue

            if side == "left":
                if y in (22, 23):
                    put_px(img, x, y, steel[5] if x <= 4 else steel[4])
                elif y < 22:
                    if x == 6 and y == 21:
                        put_px(img, x, y, steel[5])
                    elif x <= 5:
                        put_px(img, x, y, steel[4])
                    elif x <= 7:
                        put_px(img, x, y, steel[3])
                    else:
                        put_px(img, x, y, steel[2])
                else:
                    if y == 25 and x in (4, 5):
                        put_px(img, x, y, steel[1])
                    elif x == 7 or y == 26:
                        put_px(img, x, y, steel[2])
                    else:
                        put_px(img, x, y, steel[3] if x <= 5 else steel[2])
            else:
                if y in (22, 23):
                    put_px(img, x, y, steel[4] if x <= 26 else steel[3])
                elif y < 22:
                    if x == 25 and y == 21:
                        put_px(img, x, y, steel[4])
                    elif x <= 23:
                        put_px(img, x, y, steel[3])
                    elif x <= 25:
                        put_px(img, x, y, steel[2])
                    else:
                        put_px(img, x, y, steel[1])
                else:
                    if y == 25 and x in (26, 27):
                        put_px(img, x, y, steel[1])
                    elif x >= 27 or y == 26:
                        put_px(img, x, y, steel[1])
                    else:
                        put_px(img, x, y, steel[2])

    # 3. Square mustard-yellow seat top plane (y=2..11, ~35% of stool height)
    for y in range(2, 12):
        if y == 2:
            xl, xr = 7, 24
        elif y <= 5:
            xl, xr = 6, 25
        else:
            xl, xr = 5, 26

        for x in range(xl, xr + 1):
            if y == 2 or x == xl or x == xr:
                put_px(img, x, y, yellow[0])
            elif y == 3:
                put_px(img, x, y, yellow[5] if x < 19 else yellow[4])
            elif y == 10:
                put_px(img, x, y, yellow[5] if x < 18 else yellow[4])
            elif y == 11:
                c = yellow[5] if x < 14 else (yellow[4] if x < 21 else yellow[3])
                put_px(img, x, y, c)
            else:
                # Top plane hardware details: two drainage slots + 4 corner rivets
                if y in (5, 8) and 9 <= x <= 22:
                    put_px(img, x, y, yellow[1] if x == 9 else yellow[2])
                elif (x, y) in ((8, 4), (23, 4), (7, 9), (24, 9)):
                    put_px(img, x, y, yellow[2])
                elif x == xl + 1 and y <= 8:
                    put_px(img, x, y, yellow[5])
                elif x >= 19 and y >= 7:
                    put_px(img, x, y, yellow[3])
                else:
                    put_px(img, x, y, yellow[4])

    # Seat slab bottom outline overhang ticks at x=5 and x=26
    put_px(img, 5, 12, yellow[0])
    put_px(img, 26, 12, yellow[0])

    # 4. Mustard-yellow front apron with wide semicircular carrying notch
    amask = set()
    for y in range(12, 21):
        for x in range(6, 26):
            dist = math.hypot(x - 15.5, y - 20.5)
            if dist > 4.8:
                amask.add((x, y))

    for (x, y) in amask:
        is_side_or_bot = (x in (6, 25)) or (y == 20)
        adj_notch = any(
            (x + ox, y + oy) not in amask and 6 <= x + ox <= 25 and 12 <= y + oy <= 20
            for (ox, oy) in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_side_or_bot or adj_notch:
            put_px(img, x, y, yellow[0])
        elif y == 12:
            put_px(img, x, y, yellow[1] if x >= 15 else yellow[2])
        else:
            dist = math.hypot(x - 15.5, y - 20.5)
            if (x, y) in ((8, 18), (23, 18)):
                put_px(img, x, y, yellow[4] if x < 16 else yellow[1])
            elif 4.8 < dist <= 6.6 and x <= 16 and y >= 14:
                put_px(img, x, y, yellow[4])
            elif x <= 11 and y <= 15:
                put_px(img, x, y, yellow[4])
            elif x == 24:
                put_px(img, x, y, yellow[1])
            elif x >= 21 or (x >= 18 and y >= 17):
                put_px(img, x, y, yellow[2])
            else:
                put_px(img, x, y, yellow[3])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    opaque_count = 0
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-harbor-breadfruit-sling", (32, 32), draw_breadfruit_sling),
        ("fa-harbor-dory-rocker", (48, 32), draw_dory_rocker),
        ("fa-harbor-diver-seat", (32, 32), draw_diver_seat),
    ]

    for sprite_id, expected_size, builder in sprites:
        img = builder()
        validate_sprite(img, sprite_id, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()