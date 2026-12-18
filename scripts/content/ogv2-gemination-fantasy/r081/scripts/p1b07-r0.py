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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def put(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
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


def apply_mask_outline(img, mask, outline_col):
    h = len(mask)
    w = len(mask[0])
    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                put(img, x, y, outline_col)


def draw_packboard_table():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    draw = ImageDraw.Draw(img)

    cedar = PAL["cedar"]
    wood = PAL["wood"]
    leather = PAL["floorwood"]
    brass = PAL["yellow"]
    steel = PAL["steel"]
    asph = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor
    hline(img, 3, 28, 28, asph[1])
    hline(img, 2, 29, 29, asph[1])
    hline(img, 3, 7, 30, asph[1])
    hline(img, 24, 28, 30, asph[1])
    draw.rectangle([3, 28, 7, 29], fill=asph[0])
    draw.rectangle([24, 28, 28, 29], fill=asph[0])
    hline(img, 8, 23, 29, asph[0])

    # 2. Rear trestle stretcher and rear legs
    hline(img, 6, 25, 21, wood[0])
    hline(img, 6, 25, 22, wood[2])
    hline(img, 6, 25, 23, wood[0])

    # Rear left leg (x=5..7) and rear right leg (x=24..26)
    for y in range(18, 27):
        put(img, 5, y, wood[0])
        put(img, 6, y, wood[2] if y > 19 else wood[1])
        put(img, 7, y, wood[0])

        put(img, 24, y, wood[0])
        put(img, 25, y, wood[1])
        put(img, 26, y, wood[0])
    put(img, 6, 26, wood[0])
    put(img, 25, 26, wood[0])

    # 3. Front trestle A-frame legs
    for y in range(18, 29):
        lx = 3 if y < 24 else 2
        rx = 25 if y < 24 else 26

        if y == 28:
            hline(img, lx, lx + 3, y, wood[0])
            hline(img, rx, rx + 3, y, wood[0])
        else:
            put(img, lx, y, wood[0])
            put(img, lx + 1, y, wood[1] if y == 18 else wood[4])
            put(img, lx + 2, y, wood[1] if y == 18 else wood[3])
            put(img, lx + 3, y, wood[0])

            put(img, rx, y, wood[0])
            put(img, rx + 1, y, wood[1] if y == 18 else wood[3])
            put(img, rx + 2, y, wood[1] if y == 18 else wood[2])
            put(img, rx + 3, y, wood[0])

    # Under-table shadow rail
    hline(img, 5, 26, 18, wood[0])

    # 4. Two thick leather shoulder loops visible below front edge
    # Left loop: x=7..14, Right loop: x=17..24 (open interior hole at x=11 and x=20)
    for x0, is_right in ((7, False), (17, True)):
        # Vertical front and rear arms of the hanging U-loop (y=18..22)
        for y in range(18, 23):
            # Front strap (x0..x0+3)
            put(img, x0, y, leather[0])
            if y == 18:
                put(img, x0 + 1, y, leather[2])
                put(img, x0 + 2, y, leather[1])
            else:
                put(img, x0 + 1, y, leather[3] if is_right else leather[4])
                put(img, x0 + 2, y, leather[2] if is_right else leather[3])
            put(img, x0 + 3, y, leather[0])

            # x0 + 4 is the open loop gap showing air / rear stretcher behind

            # Rear return strap (x0+5..x0+7)
            put(img, x0 + 5, y, leather[0])
            put(img, x0 + 6, y, leather[1] if (y == 18 or is_right) else leather[2])
            put(img, x0 + 7, y, leather[0])

        # Brass buckle on front leather strap
        put(img, x0 + 1, 20, brass[4])
        put(img, x0 + 2, 20, brass[3])
        put(img, x0 + 1, 21, brass[2])

        # Thick rounded U-bend at bottom of shoulder loop (y=23..25)
        put(img, x0, 23, leather[0])
        put(img, x0 + 1, 23, leather[3] if is_right else leather[4])
        put(img, x0 + 2, 23, leather[3])
        put(img, x0 + 3, 23, leather[2])
        put(img, x0 + 4, 23, leather[0])
        put(img, x0 + 5, 23, leather[2])
        put(img, x0 + 6, 23, leather[1])
        put(img, x0 + 7, 23, leather[0])

        put(img, x0 + 1, 24, leather[0])
        put(img, x0 + 2, 24, leather[3])
        put(img, x0 + 3, 24, leather[2])
        put(img, x0 + 4, 24, leather[2])
        put(img, x0 + 5, 24, leather[1])
        put(img, x0 + 6, 24, leather[0])

        hline(img, x0 + 2, x0 + 5, 25, leather[0])

    # 5. Broad ash packboard tabletop (y=6..17, x=4..27)
    hline(img, 6, 25, 6, cedar[0])

    # Back ash frame rail
    hline(img, 6, 18, 7, cedar[6])
    hline(img, 19, 25, 7, cedar[5])

    # Upper lashing groove & packboard tie slots
    hline(img, 6, 25, 8, cedar[3])
    for sx in (8, 9, 15, 16, 22, 23):
        put(img, sx, 8, cedar[0])

    # Broad ash slats across top plane
    hline(img, 5, 15, 9, cedar[6])
    hline(img, 16, 24, 9, cedar[5])
    hline(img, 25, 26, 9, cedar[4])
    put(img, 11, 9, cedar[5])
    put(img, 20, 9, cedar[4])

    hline(img, 5, 26, 10, cedar[4])
    for gx in (7, 8, 12, 13, 18, 19, 23, 24):
        put(img, gx, 10, cedar[3])

    hline(img, 5, 13, 11, cedar[6])
    hline(img, 14, 22, 11, cedar[5])
    hline(img, 23, 26, 11, cedar[4])
    put(img, 9, 11, cedar[5])
    put(img, 17, 11, cedar[4])

    # Lower lashing groove & packboard tie slots
    hline(img, 5, 26, 12, cedar[3])
    for sx in (8, 9, 15, 16, 22, 23):
        put(img, sx, 12, cedar[0])

    # Front frame rail and top-left lit front bevel
    hline(img, 5, 19, 13, cedar[5])
    hline(img, 20, 26, 13, cedar[4])
    hline(img, 4, 20, 14, cedar[6])
    hline(img, 21, 27, 14, cedar[5])

    # Thick front face of packboard tabletop (y=15..17)
    hline(img, 3, 19, 15, cedar[3])
    hline(img, 20, 28, 15, cedar[2])
    hline(img, 3, 18, 16, cedar[2])
    hline(img, 19, 28, 16, cedar[1])
    hline(img, 2, 29, 17, cedar[0])

    # Corner iron rivets on front edge
    put(img, 5, 15, steel[5])
    put(img, 5, 16, steel[2])
    put(img, 26, 15, steel[4])
    put(img, 26, 16, steel[1])

    # 6. Raised handles at both ends (left x=1..5, right x=26..30, rising to y=3)
    # Left handle
    hline(img, 3, 5, 3, cedar[0])
    put(img, 2, 4, cedar[0])
    put(img, 3, 4, cedar[6])
    put(img, 4, 4, cedar[6])
    put(img, 5, 4, cedar[5])
    put(img, 6, 4, cedar[0])

    put(img, 1, 5, cedar[0])
    put(img, 2, 5, cedar[6])
    put(img, 3, 5, cedar[5])
    put(img, 4, 5, cedar[0])
    put(img, 5, 5, cedar[4])
    put(img, 6, 5, cedar[0])

    for y in (6, 7):
        put(img, 1, y, cedar[0])
        put(img, 2, y, cedar[6])
        put(img, 3, y, cedar[0])
        put(img, 4, y, TRANSPARENT)
        put(img, 5, y, cedar[0])

    put(img, 1, 8, cedar[0])
    put(img, 2, 8, cedar[6])
    put(img, 3, 8, cedar[0])
    put(img, 4, 8, cedar[0])
    put(img, 5, 8, cedar[4])

    for y in range(9, 15):
        put(img, 1, y, cedar[0])
        put(img, 2, y, cedar[6])
        put(img, 3, y, cedar[5])
        put(img, 4, y, cedar[2])

    put(img, 1, 15, cedar[0])
    put(img, 2, 15, cedar[4])
    put(img, 3, 15, cedar[3])
    put(img, 1, 16, cedar[0])
    put(img, 2, 16, cedar[3])

    # Right handle
    hline(img, 26, 28, 3, cedar[0])
    put(img, 25, 4, cedar[0])
    put(img, 26, 4, cedar[5])
    put(img, 27, 4, cedar[5])
    put(img, 28, 4, cedar[4])
    put(img, 29, 4, cedar[0])

    put(img, 25, 5, cedar[0])
    put(img, 26, 5, cedar[4])
    put(img, 27, 5, cedar[0])
    put(img, 28, 5, cedar[5])
    put(img, 29, 5, cedar[4])
    put(img, 30, 5, cedar[0])

    for y in (6, 7):
        put(img, 26, y, cedar[0])
        put(img, 27, y, TRANSPARENT)
        put(img, 28, y, cedar[0])
        put(img, 29, y, cedar[4])
        put(img, 30, y, cedar[0])

    put(img, 26, 8, cedar[3])
    put(img, 27, 8, cedar[0])
    put(img, 28, 8, cedar[0])
    put(img, 29, 8, cedar[3])
    put(img, 30, 8, cedar[0])

    for y in range(9, 15):
        put(img, 27, y, cedar[2])
        put(img, 28, y, cedar[5])
        put(img, 29, y, cedar[3])
        put(img, 30, y, cedar[0])

    put(img, 28, 15, cedar[2])
    put(img, 29, 15, cedar[2])
    put(img, 30, 15, cedar[0])
    put(img, 29, 16, cedar[1])
    put(img, 30, 16, cedar[0])

    return img


def draw_hound_step_basket():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    straw = PAL["straw"]
    red = PAL["red"]
    asph = PAL["asphalt"]

    y_top_half = {
        2: 10, 3: 8, 4: 7, 5: 6, 6: 6, 7: 5, 8: 5,
        9: 4, 10: 4, 11: 4, 12: 3, 13: 3, 14: 3, 15: 3,
    }
    y_bot_half = {
        2: 21, 3: 23, 4: 25, 5: 26, 6: 26, 7: 27, 8: 27,
        9: 27, 10: 27, 11: 28, 12: 28, 13: 28, 14: 28, 15: 28,
    }
    y_front_half = {
        2: 10, 3: 12, 4: 13, 5: 14, 6: 15, 7: 15, 8: 15,
        9: 16, 10: 18, 11: 21, 12: 23, 13: 24, 14: 24, 15: 24,
    }

    y_top = {}
    y_bot = {}
    y_front = {}
    for x in range(2, 16):
        y_top[x] = y_top_half[x]
        y_top[31 - x] = y_top_half[x]
        y_bot[x] = y_bot_half[x]
        y_bot[31 - x] = y_bot_half[x]
        y_front[x] = y_front_half[x]
        y_front[31 - x] = y_front_half[x]

    # 1. Ground contact shadow
    for x in range(4, 28):
        yb = y_bot[x]
        put(img, x, yb + 1, asph[0] if 7 <= x <= 24 else asph[1])
        if 6 <= x <= 25:
            put(img, x, yb + 2, asph[1])

    # 2. Tall-backed willow basket shell (back and inner concave wall)
    back_mask = [[False] * 32 for _ in range(32)]
    for x in range(2, 30):
        for y in range(y_top[x], y_bot[x] + 1):
            back_mask[y][x] = True

    for x in range(2, 30):
        yt = y_top[x]
        for y in range(yt, y_bot[x] + 1):
            dy = y - yt
            if dy in (1, 2):
                # Braided top arch rim
                braid = (x + y) % 2 == 0
                if x < 21:
                    col = straw[5] if braid else straw[4]
                else:
                    col = straw[4] if braid else straw[3]
            elif dy == 3:
                col = straw[1]
            else:
                # Concave inner back wall: shaded on inner left, catching top-left light on inner right
                weave = ((x + (y % 2) * 2) % 4 == 0)
                if x < 10:
                    col = straw[1] if weave else straw[2]
                elif x < 18:
                    col = straw[2] if weave else straw[3]
                else:
                    col = straw[3] if weave else straw[4]
                if y >= 11:
                    col = straw[1]
            put(img, x, y, col)

    apply_mask_outline(img, back_mask, straw[0])

    # 3. Plump rust-red cushion nestled inside the curved basket
    cush_mask = [[False] * 32 for _ in range(32)]
    for x in range(5, 27):
        dx = (x - 15.5) / 10.5
        yc_top = int(round(10.6 + 2.6 * dx * dx))
        yc_bot = min(y_bot[x] - 1, 25)
        for y in range(yc_top, yc_bot + 1):
            cush_mask[y][x] = True

    for y in range(10, 26):
        for x in range(5, 27):
            if not cush_mask[y][x]:
                continue
            if y <= 18:
                # Cushion top sleeping plane with soft bolster & center depression
                dist_hl = math.hypot((x - 10.0) / 5.5, (y - 12.8) / 2.6)
                dist_pit = math.hypot((x - 15.5) / 5.5, (y - 15.4) / 2.3)
                if dist_hl < 0.65:
                    col = red[5]
                elif dist_hl < 1.25:
                    col = red[4]
                elif dist_pit < 0.85:
                    col = red[2] if (x + y < 31) else red[3]
                else:
                    col = red[3] if x < 22 else red[2]
            elif y == 19:
                # Piped front cushion seam visible inside U-opening
                col = red[4] if x < 17 else red[3]
            else:
                # Plump front thickness of cushion exposed in step-through cutout
                if x < 15:
                    col = red[3] if y == 20 else red[2]
                elif x < 19:
                    col = red[2]
                else:
                    col = red[1]
            put(img, x, y, col)

    # Tufted pillow dimples
    for tx in (12, 19):
        put(img, tx, 15, red[1])
        put(img, tx + 1, 15, red[2])
        put(img, tx, 16, red[4])

    apply_mask_outline(img, cush_mask, red[0])

    # 4. Front curved willow wall with deep U-shaped step-through opening
    front_mask = [[False] * 32 for _ in range(32)]
    for x in range(2, 30):
        for y in range(y_front[x], y_bot[x] + 1):
            front_mask[y][x] = True

    for x in range(2, 30):
        yf = y_front[x]
        yb = y_bot[x]
        for y in range(yf, yb + 1):
            # Distance from the upper/U-opening rim for continuous rolled braided border
            near_rim = False
            for rx in range(max(2, x - 2), min(29, x + 2) + 1):
                if abs(x - rx) + abs(y - y_front[rx]) <= 2:
                    near_rim = True
                    break

            if near_rim:
                braid = (x + y) % 2 == 0
                if x < 12:
                    col = straw[5] if braid else straw[4]
                elif x <= 20:
                    col = straw[4] if braid else straw[3]
                else:
                    col = straw[3] if braid else straw[2]
            elif y == yb - 1:
                # Braided bottom base ring
                col = straw[3] if x < 16 else straw[2]
            else:
                # Woven horizontal willow ribs and vertical stakes
                rib_dark = (y % 2 == 1)
                stake = ((x + (y // 2) * 2) % 4 == 0)
                if x < 9:
                    base_idx = 4 if not rib_dark else 3
                elif x < 16:
                    base_idx = 3 if not rib_dark else 2
                elif x < 23:
                    base_idx = 3 if not rib_dark else 2
                else:
                    base_idx = 2 if not rib_dark else 1
                if stake and base_idx > 1:
                    base_idx -= 1
                elif not stake and x < 7 and not rib_dark:
                    base_idx = 5
                col = straw[base_idx]
            put(img, x, y, col)

    apply_mask_outline(img, front_mask, straw[0])

    return img


def draw_mushroom_seat():
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    birch = PAL["concrete"]
    cap = PAL["cha"]
    asph = PAL["asphalt"]

    # 1. Three-lobed soft contact shadow under the three flared root feet
    shadow_pts = [
        (4, 10, 28, asph[1]), (5, 9, 29, asph[1]),
        (21, 27, 28, asph[1]), (22, 26, 29, asph[1]),
        (11, 20, 28, asph[1]), (12, 19, 29, asph[1]), (13, 18, 30, asph[1]),
        (5, 9, 28, asph[0]), (22, 26, 28, asph[0]),
        (13, 18, 29, asph[0]), (12, 19, 27, asph[0]),
    ]
    for x1, x2, sy, scol in shadow_pts:
        hline(img, x1, x2, sy, scol)

    # 2. Pale birch pedestal flaring into three distinct root feet
    birch_mask = [[False] * 32 for _ in range(32)]

    # Central trunk (x=11..20, y=16..24)
    for y in range(16, 25):
        w_extra = 1 if y >= 22 else 0
        for x in range(11 - w_extra, 21 + w_extra):
            birch_mask[y][x] = True

    # Left root foot flaring to (x=4..10, y=23..28)
    left_foot_spans = {
        22: (9, 12),
        23: (8, 12),
        24: (6, 11),
        25: (5, 11),
        26: (4, 10),
        27: (4, 10),
        28: (5, 9),
    }
    for y, (x1, x2) in left_foot_spans.items():
        for x in range(x1, x2 + 1):
            birch_mask[y][x] = True

    # Right root foot flaring to (x=21..27, y=23..28)
    for y, (x1, x2) in left_foot_spans.items():
        rx1, rx2 = 31 - x2, 31 - x1
        for x in range(rx1, rx2 + 1):
            birch_mask[y][x] = True

    # Center-front root foot flaring forward to (x=13..18, y=23..29)
    center_foot_spans = {
        23: (13, 18),
        24: (13, 18),
        25: (13, 18),
        26: (13, 18),
        27: (13, 18),
        28: (13, 18),
        29: (14, 17),
    }
    for y, (x1, x2) in center_foot_spans.items():
        for x in range(x1, x2 + 1):
            birch_mask[y][x] = True

    # Cut clean 2px valleys at y=26..29 between left, center, and right root feet
    for y in range(26, 30):
        birch_mask[y][11] = False
        birch_mask[y][12] = False
        birch_mask[y][19] = False
        birch_mask[y][20] = False
    birch_mask[25][11] = False
    birch_mask[25][20] = False

    # Shade birch trunk and three root feet
    for y in range(16, 30):
        for x in range(4, 28):
            if not birch_mask[y][x]:
                continue
            if y <= 23 and 10 <= x <= 21:
                # Cylindrical birch trunk shading (light from top-left)
                if x <= 12:
                    idx = 5
                elif x <= 14:
                    idx = 6
                elif x <= 16:
                    idx = 5
                elif x <= 18:
                    idx = 4
                else:
                    idx = 2
                # Deep cast shadow directly under overhanging mushroom cap
                if y <= 18 or (y == 19 and x >= 15):
                    idx = max(1, idx - 4)
                elif y == 19 or (y == 20 and x >= 18):
                    idx = max(2, idx - 2)
                col = birch[idx]
            elif x <= 11:
                # Left flared root foot: bright upper-left crest, shaded underside
                ridge_y = 22 + (11 - x) * 0.6
                if y <= ridge_y + 1.0:
                    col = birch[6] if x >= 6 else birch[5]
                elif y <= ridge_y + 2.2:
                    col = birch[5]
                else:
                    col = birch[3]
            elif x >= 20:
                # Right flared root foot: catches top light on upper ridge, shaded right/bottom
                ridge_y = 22 + (x - 20) * 0.6
                if y <= ridge_y + 1.0:
                    col = birch[5] if x <= 24 else birch[4]
                elif y <= ridge_y + 2.0:
                    col = birch[3]
                else:
                    col = birch[2]
            else:
                # Center-front flared root foot
                if x <= 15:
                    col = birch[6] if y <= 27 else birch[5]
                elif x == 16:
                    col = birch[5] if y <= 27 else birch[4]
                else:
                    col = birch[3] if y <= 26 else birch[2]
            put(img, x, y, col)

    # Signature dark birch bark horizontal lenticel notches
    hline(img, 12, 14, 20, birch[2])
    put(img, 13, 20, birch[1])
    hline(img, 16, 18, 21, birch[1])
    hline(img, 13, 14, 22, birch[3])
    hline(img, 15, 16, 26, birch[3])
    put(img, 7, 26, birch[3])
    put(img, 23, 26, birch[2])

    apply_mask_outline(img, birch_mask, birch[0])

    # Crotch crease accents where center-front root steps forward
    put(img, 12, 24, birch[2])
    put(img, 12, 25, birch[0])
    put(img, 19, 24, birch[1])
    put(img, 19, 25, birch[0])

    # 3. Thick chestnut-colored mushroom cap seat overhanging the pedestal (x=2..29, y=3..17)
    cap_top_half = {
        2: 10, 3: 8, 4: 7, 5: 6, 6: 5, 7: 5,
        8: 4, 9: 4, 10: 4, 11: 3, 12: 3, 13: 3, 14: 3, 15: 3,
    }
    cap_bot_half = {
        2: 13, 3: 14, 4: 15, 5: 15, 6: 16, 7: 16,
        8: 16, 9: 16, 10: 17, 11: 17, 12: 17, 13: 17, 14: 17, 15: 17,
    }
    cap_top = {}
    cap_bot = {}
    for x in range(2, 16):
        cap_top[x] = cap_top_half[x]
        cap_top[31 - x] = cap_top_half[x]
        cap_bot[x] = cap_bot_half[x]
        cap_bot[31 - x] = cap_bot_half[x]

    cap_mask = [[False] * 32 for _ in range(32)]
    for x in range(2, 30):
        for y in range(cap_top[x], cap_bot[x] + 1):
            cap_mask[y][x] = True

    for x in range(2, 30):
        yb = cap_bot[x]
        for y in range(cap_top[x], yb + 1):
            rim_offset = yb - y
            if rim_offset == 1:
                # Tucked lower underside of thick mushroom rim
                col = cap[2] if x < 11 else cap[1]
            elif rim_offset == 2:
                # Thick front overhanging face
                if x < 10:
                    col = cap[3]
                elif x < 20:
                    col = cap[2]
                else:
                    col = cap[1]
            elif rim_offset == 3 and 4 <= x <= 27:
                # Upper curve of front rim face
                if x < 13:
                    col = cap[4]
                elif x < 22:
                    col = cap[3]
                else:
                    col = cap[2]
            elif rim_offset == 4 and 5 <= x <= 26:
                # Subtle rim bevel catchlight separating top seat plane from front thickness
                if x < 15:
                    col = cap[5]
                elif x < 22:
                    col = cap[4]
                else:
                    col = cap[3]
            else:
                # Domed chestnut top plane lit from top-left
                d = math.hypot((x - 10.2) / 13.0, (y - 6.6) / 6.2)
                if d < 0.19:
                    idx = 7
                elif d < 0.42:
                    idx = 6
                elif d < 0.68:
                    idx = 5
                elif d < 0.96:
                    idx = 4
                elif d < 1.24:
                    idx = 3
                else:
                    idx = 2

                # Subtle turned chestnut wood-ring grain arc
                ring_d = math.hypot((x - 15.5) / 10.5, (y - 8.5) / 4.5)
                if 0.66 <= ring_d <= 0.73 and (x + y) % 2 == 0 and idx >= 3:
                    idx -= 1

                col = cap[idx]
            put(img, x, y, col)

    apply_mask_outline(img, cap_mask, cap[0])

    return img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 RGBA, got {img.size} {img.mode}")
    pixels = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-lodge-packboard-table": draw_packboard_table(),
        "fa-lodge-hound-step-basket": draw_hound_step_basket(),
        "fa-lodge-mushroom-seat": draw_mushroom_seat(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()