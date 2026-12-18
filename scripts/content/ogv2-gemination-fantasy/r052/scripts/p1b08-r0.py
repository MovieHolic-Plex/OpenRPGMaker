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
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


def put(px, w, h, x, y, col):
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = col


def has_outside_neighbor(mask, w, h, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    px = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_papaya_half(px, w, h, x_start, x_end, yc_base, tip_left):
    orange = PAL["orange"]
    moss = PAL["moss"]
    ink = PAL["ink"]
    darkwood = PAL["darkwood"]
    pavement = PAL["pavement"]

    length = float(x_end - x_start)
    cut_mask = [[False] * w for _ in range(h)]
    rind_mask = [[False] * w for _ in range(h)]
    seed_mask = [[False] * w for _ in range(h)]
    t_map = [[0.0] * w for _ in range(h)]
    yc_map = [[0.0] * w for _ in range(h)]
    ry_map = [[1.0] * w for _ in range(h)]

    for x in range(x_start, x_end + 1):
        t = (x - x_start) / length if tip_left else (x_end - x) / length
        yc = yc_base + 0.35 * math.sin(t * math.pi)
        if t <= 0.70:
            ry = 0.65 + 2.35 * ((t / 0.70) ** 0.92)
        else:
            u = min(1.0, (t - 0.70) / 0.31)
            ry = 3.0 * math.sqrt(max(0.0, 1.0 - u * u))

        ry_rind = ry + (1.35 if t > 0.14 else 0.75)

        for y in range(h):
            dy = y - yc
            t_map[y][x] = t
            yc_map[y][x] = yc
            ry_map[y][x] = max(0.6, ry)
            if abs(dy) <= ry:
                cut_mask[y][x] = True
            elif 0 < dy <= ry_rind:
                rind_mask[y][x] = True

            if 0.38 <= t <= 0.84:
                st = (t - 0.38) / 0.46
                s_ry = 1.42 * math.sin(st * math.pi) * (0.75 + 0.35 * st)
                if abs(y - (yc + 0.15)) <= s_ry:
                    seed_mask[y][x] = True

    full_mask = [[cut_mask[y][x] or rind_mask[y][x] for x in range(w)] for y in range(h)]

    for y in range(h):
        for x in range(w):
            if not full_mask[y][x]:
                continue
            t = t_map[y][x]
            yc = yc_map[y][x]
            ry = ry_map[y][x]
            dy = y - yc
            is_outer = has_outside_neighbor(full_mask, w, h, x, y)

            if rind_mask[y][x]:
                if is_outer:
                    put(px, w, h, x, y, moss[0] if t > 0.18 else orange[0])
                else:
                    if x < 15:
                        put(px, w, h, x, y, moss[3] if (x + y) % 3 != 0 else moss[2])
                    elif x < 22:
                        put(px, w, h, x, y, moss[2] if (x + y) % 2 == 0 else orange[2])
                    else:
                        put(px, w, h, x, y, moss[1] if (x + y) % 2 == 0 else orange[1])
            elif cut_mask[y][x]:
                if is_outer:
                    put(px, w, h, x, y, orange[0])
                elif seed_mask[y][x]:
                    if y - 1 >= 0 and not seed_mask[y - 1][x]:
                        put(px, w, h, x, y, orange[1] if (x % 2 == 0) else ink[0])
                    else:
                        if (x * 5 + y * 3) % 7 == 0:
                            put(px, w, h, x, y, pavement[4])
                        elif (x + y) % 2 == 0:
                            put(px, w, h, x, y, ink[2])
                        else:
                            put(px, w, h, x, y, darkwood[0] if (x % 2 == 0) else ink[0])
                else:
                    near_seed = False
                    for sx, sy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                        nx, ny = x + sx, y + sy
                        if 0 <= nx < w and 0 <= ny < h and seed_mask[ny][nx]:
                            near_seed = True
                            break
                    if near_seed and dy <= 0.6:
                        put(px, w, h, x, y, orange[5])
                    elif dy < -0.35 * ry and x < 22:
                        put(px, w, h, x, y, orange[5] if x < 14 else orange[4])
                    elif dy > 0.45 * ry or x > 24:
                        put(px, w, h, x, y, orange[3] if x < 20 else orange[2])
                    else:
                        put(px, w, h, x, y, orange[4] if x < 21 else orange[3])


def make_split_papaya_tray():
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    straw = PAL["straw"]
    pavement = PAL["pavement"]

    # Ground contact shadow
    for y in range(11, 16):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.6) ** 2 + ((y - 12.1) / 3.3) ** 2
            if d <= 1.0:
                put(px, w, h, x, y, pavement[0] if d < 0.72 else pavement[1])

    # Shallow oval basket in 3/4 view
    basket_mask = [[False] * w for _ in range(h)]
    top_mask = [[False] * w for _ in range(h)]
    inner_mask = [[False] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            e_top = ((x - 15.5) / 11.6) ** 2 + ((y - 7.3) / 4.3) ** 2
            e_bot = ((x - 15.5) / 10.5) ** 2 + ((y - 9.7) / 4.5) ** 2
            e_in = ((x - 15.5) / 9.8) ** 2 + ((y - 7.5) / 3.0) ** 2
            if e_top <= 1.0:
                top_mask[y][x] = True
                basket_mask[y][x] = True
            elif y >= 7 and e_bot <= 1.0 and 4 <= x <= 27:
                basket_mask[y][x] = True
            if e_in <= 1.0:
                inner_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not basket_mask[y][x]:
                continue
            if has_outside_neighbor(basket_mask, w, h, x, y):
                put(px, w, h, x, y, straw[0])
            elif inner_mask[y][x]:
                put(px, w, h, x, y, straw[0] if y <= 5 else straw[1])
            elif top_mask[y][x]:
                score = x + y
                twist = (x + y) % 3 == 0
                if score < 22:
                    put(px, w, h, x, y, straw[4] if twist else straw[5])
                elif score < 29:
                    put(px, w, h, x, y, straw[3] if twist else straw[4])
                else:
                    put(px, w, h, x, y, straw[2] if twist else straw[3])
            else:
                if y - 1 >= 0 and top_mask[y - 1][x]:
                    put(px, w, h, x, y, straw[1])
                else:
                    weave = (x + y) % 2 == 0
                    if x < 13:
                        put(px, w, h, x, y, straw[4] if weave else straw[3])
                    elif x <= 19:
                        put(px, w, h, x, y, straw[3] if weave else straw[2])
                    else:
                        put(px, w, h, x, y, straw[2] if weave else straw[1])

    # Back papaya half (tapered tip projecting past left basket rim)
    draw_papaya_half(px, w, h, 1, 23, 3.9, tip_left=True)

    # Front papaya half (tapered tip projecting past right basket rim)
    draw_papaya_half(px, w, h, 8, 30, 7.7, tip_left=False)

    # Subtle front basket rim lip cradling the center of the front papaya while tip projects past right rim
    draw.point([(11, 11), (13, 11), (15, 11)], fill=straw[4])
    draw.point([(12, 11), (14, 11), (16, 11), (18, 11)], fill=straw[3])
    draw.point([(17, 11), (19, 11), (20, 11)], fill=straw[2])

    return img


def draw_cabbage_parcel(px, w, h, cx, flip_folds=False):
    midori = PAL["midori"]
    yellow = PAL["yellow"]

    x0 = int(round(cx - 9.5))
    x1 = int(round(cx + 9.5))
    mask = [[False] * w for _ in range(h)]

    for y in range(9, 29):
        rx = 9.7
        if y in (20, 21, 22):
            rx -= 0.55
        for x in range(x0, x1 + 1):
            ry = 9.5
            if abs(abs(x - cx) - 5.0) <= 1.1 and (y <= 11 or y >= 26):
                ry -= 0.45
            val = (abs(x - cx) / rx) ** 2.6 + (abs(y - 18.5) / ry) ** 2.6
            if val <= 1.0:
                mask[y][x] = True

    for y in range(9, 29):
        for x in range(x0, x1 + 1):
            if not mask[y][x]:
                continue
            if has_outside_neighbor(mask, w, h, x, y):
                put(px, w, h, x, y, midori[0])
                continue

            nx = (x - cx) / 9.5
            y_horizon = 16.0 + 1.5 * max(0.0, 1.0 - nx * nx)

            if y <= y_horizon:
                # 3/4 Top plane of cabbage parcel
                if nx < -0.25 and y < 14:
                    col = midori[7]
                elif nx < 0.35:
                    col = midori[6]
                else:
                    col = midori[5]

                dx = (cx - x) if flip_folds else (x - cx)
                s1 = round(12.2 + 0.32 * dx)
                s2 = round(15.0 - 0.25 * dx)
                if y == s1:
                    col = midori[3]
                elif y == s1 + 1:
                    col = midori[7]
                elif y == s2:
                    col = midori[4]
                elif y == s2 + 1:
                    col = midori[7] if nx < 0.4 else midori[6]

                put(px, w, h, x, y, col)
            else:
                # 3/4 Front face of bulky cabbage parcel with broad folded leaves & pale ribs
                ny = (y - 16.5) / 11.5
                light = 0.74 - 0.34 * nx - 0.34 * ny
                if light > 0.64:
                    col = midori[5]
                elif light > 0.42:
                    col = midori[4]
                elif light > 0.22:
                    col = midori[3]
                elif light > 0.04:
                    col = midori[2]
                else:
                    col = midori[1]

                dx = (cx - x) if flip_folds else (x - cx)
                fold_main = round(18.0 + 0.55 * (dx + 4.5))
                fold_sub = round(17.5 + 0.50 * (4.5 - dx))

                if -5.0 <= dx <= 3.5:
                    if y == fold_main:
                        col = midori[7] if nx < 0.2 else midori[6]
                    elif y == fold_main + 1:
                        col = midori[2] if nx < 0.2 else midori[1]
                    elif y in (fold_main - 2, fold_main - 4) and abs(dx + 0.5) <= 2.2:
                        # Broad pale leaf midrib veins
                        col = midori[6] if nx < 0.25 else midori[5]

                if dx > 0.5 and y < fold_main:
                    if y == fold_sub:
                        col = midori[6] if nx < 0.4 else midori[5]
                    elif y == fold_sub + 1:
                        col = midori[2]

                # Leaf tuck shadow adjacent to ochre straps
                if y == 23 or int(round(abs(x - cx))) in (3, 7):
                    if col in (midori[5], midori[6]):
                        col = midori[4]
                    elif col == midori[4]:
                        col = midori[3]

                put(px, w, h, x, y, col)

    # Ochre straps wrapping the parcel (horizontal waist strap + two vertical cinch straps)
    sx_left = int(round(cx - 5.0))
    sx_right = int(round(cx + 4.0))

    # Horizontal ochre strap at y = 20..22
    for y in (20, 21, 22):
        for x in range(x0, x1 + 1):
            if not mask[y][x]:
                continue
            is_end = (x - 1 < x0 or not mask[y][x - 1]) or (x + 1 > x1 or not mask[y][x + 1])
            if y in (20, 22) or is_end:
                put(px, w, h, x, y, yellow[0])
            else:
                nx = (x - cx) / 9.5
                if nx < -0.25:
                    put(px, w, h, x, y, yellow[4])
                elif nx < 0.35:
                    put(px, w, h, x, y, yellow[3])
                else:
                    put(px, w, h, x, y, yellow[2])

    # Two vertical ochre straps wrapping top-to-bottom
    for sx in (sx_left, sx_right):
        for y in range(9, 29):
            for ox in (0, 1, 2):
                x = sx + ox
                if not (0 <= x < w and mask[y][x]):
                    continue
                is_tip = (y - 1 < 0 or not mask[y - 1][x]) or (y + 1 >= h or not mask[y + 1][x])
                if ox in (0, 2):
                    if y == 21:
                        put(px, w, h, x, y, yellow[2] if ox == 2 else yellow[3])
                    else:
                        put(px, w, h, x, y, yellow[0])
                else:
                    if is_tip:
                        put(px, w, h, x, y, yellow[0])
                    elif y <= 16:
                        put(px, w, h, x, y, yellow[5] if y <= 12 else yellow[4])
                    elif y == 21:
                        put(px, w, h, x, y, yellow[5] if sx == sx_left else yellow[4])
                    elif y <= 24:
                        put(px, w, h, x, y, yellow[3])
                    else:
                        put(px, w, h, x, y, yellow[2] if sx == sx_left else yellow[1])

    # Taut diagonal ochre sling straps rising from top of parcel to meet carrying pole
    pole_cx = int(round(cx))
    for step in range(4):
        yy = 10 - step
        lx = sx_left + 1 + step
        rx_pos = sx_right + 1 - step
        put(px, w, h, lx - 1, yy, yellow[0])
        put(px, w, h, lx, yy, yellow[4])
        put(px, w, h, lx + 1, yy, yellow[0])
        put(px, w, h, rx_pos - 1, yy, yellow[0])
        put(px, w, h, rx_pos, yy, yellow[3])
        put(px, w, h, rx_pos + 1, yy, yellow[0])
    put(px, w, h, pole_cx, 8, yellow[4])


def make_cabbage_wrap_bundles():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    pavement = PAL["pavement"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    midori = PAL["midori"]

    # Ground contact shadows under both bundles
    for y in range(24, 31):
        for x in range(2, 46):
            d_left = ((x - 12.5) / 10.6) ** 2 + ((y - 27.3) / 3.1) ** 2
            d_right = ((x - 35.5) / 10.6) ** 2 + ((y - 27.3) / 3.1) ** 2
            d_mid = ((x - 24.0) / 4.5) ** 2 + ((y - 27.0) / 2.0) ** 2
            d = min(d_left, d_right, d_mid)
            if d <= 1.0:
                put(px, w, h, x, y, pavement[0] if d < 0.72 else pavement[1])

    # Left and right pale-green cabbage-leaf parcels
    draw_cabbage_parcel(px, w, h, 12.5, flip_folds=False)
    draw_cabbage_parcel(px, w, h, 35.5, flip_folds=True)

    # 1px contact shadow cast by bowed carrying pole onto top shoulders of parcels
    for x in range(4, 44):
        y_pole_bot = int(round(3.0 + 0.0135 * ((x - 23.5) ** 2))) + 4
        if 0 <= y_pole_bot < h and px[x, y_pole_bot][3] == 255:
            if px[x, y_pole_bot] in (midori[5], midori[6], midori[7]):
                put(px, w, h, x, y_pole_bot, midori[2])

    # Bowed wooden carrying pole spanning x = 1..46 across top of both parcels
    pole_mask = [[False] * w for _ in range(h)]
    pole_ytop = [0] * w
    for x in range(1, 47):
        yt = int(round(3.0 + 0.0135 * ((x - 23.5) ** 2)))
        pole_ytop[x] = yt
        thickness = 3 if x in (1, 2, 45, 46) else 4
        for y in range(yt, yt + thickness):
            if 0 <= y < h:
                pole_mask[y][x] = True

    for y in range(h):
        for x in range(1, 47):
            if not pole_mask[y][x]:
                continue
            if has_outside_neighbor(pole_mask, w, h, x, y):
                put(px, w, h, x, y, wood[0])
            else:
                rel_y = y - pole_ytop[x]
                is_notch = x in (4, 43)
                if rel_y == 1:
                    if is_notch:
                        put(px, w, h, x, y, wood[3])
                    elif x < 20:
                        put(px, w, h, x, y, wood[6])
                    elif x < 34:
                        put(px, w, h, x, y, wood[5])
                    else:
                        put(px, w, h, x, y, wood[4])
                else:
                    if is_notch:
                        put(px, w, h, x, y, wood[1])
                    elif x < 24:
                        put(px, w, h, x, y, wood[4] if x < 14 else wood[3])
                    else:
                        put(px, w, h, x, y, wood[2])

    # Ochre strap lashings tied tightly over the bowed carrying pole at each bundle center
    for knot_cx in (12, 35):
        for x in range(knot_cx - 1, knot_cx + 3):
            yt = pole_ytop[x]
            for y in range(yt, yt + 5):
                if x in (knot_cx - 1, knot_cx + 2) or y in (yt, yt + 4):
                    put(px, w, h, x, y, yellow[0])
                elif y == yt + 1:
                    put(px, w, h, x, y, yellow[5] if x == knot_cx else yellow[4])
                elif y == yt + 2:
                    put(px, w, h, x, y, yellow[4] if x == knot_cx else yellow[3])
                else:
                    put(px, w, h, x, y, yellow[2])

    return img


def dist_to_polyline(px_x, px_y, pts):
    best_d = 1e9
    best_cx, best_cy = pts[0]
    for i in range(len(pts) - 1):
        ax, ay = pts[i]
        bx, by = pts[i + 1]
        vx, vy = bx - ax, by - ay
        l2 = vx * vx + vy * vy
        if l2 == 0.0:
            t = 0.0
        else:
            t = max(0.0, min(1.0, ((px_x - ax) * vx + (px_y - ay) * vy) / l2))
        cx = ax + t * vx
        cy = ay + t * vy
        d = math.hypot(px_x - cx, px_y - cy)
        if d < best_d:
            best_d = d
            best_cx, best_cy = cx, cy
    return best_d, px_x - best_cx, px_y - best_cy


def draw_pretzel_tube(px, w, h, pts, radius, clip_box=None, cast_shadow_on_existing=False):
    brown = PAL["floorwood"]
    mask = [[False] * w for _ in range(h)]
    offsets = [[(0.0, 0.0)] * w for _ in range(h)]

    for y in range(h):
        for x in range(w):
            if clip_box is not None:
                x0, y0, x1, y1 = clip_box
                if not (x0 <= x <= x1 and y0 <= y <= y1):
                    continue
            d, dx, dy = dist_to_polyline(float(x), float(y), pts)
            if d <= radius:
                mask[y][x] = True
                offsets[y][x] = (dx, dy)

    if cast_shadow_on_existing:
        for y in range(h):
            for x in range(w):
                if mask[y][x]:
                    for sx, sy in ((1, 1), (0, 1), (1, 0)):
                        nx, ny = x + sx, y + sy
                        if 0 <= nx < w and 0 <= ny < h and not mask[ny][nx]:
                            if px[nx, ny] in (brown[2], brown[3], brown[4], brown[5]):
                                put(px, w, h, nx, ny, brown[1])

    for y in range(h):
        for x in range(w):
            if not mask[y][x]:
                continue
            if has_outside_neighbor(mask, w, h, x, y):
                put(px, w, h, x, y, brown[0])
            else:
                dx, dy = offsets[y][x]
                # 3/4 top-down plush cushion lighting (top plane bright, lower/right shaded)
                light = -0.42 * (dx / radius) - 0.78 * (dy / radius) - 0.14 * ((x - 15.5) / 12.0)
                if light > 0.50:
                    col = brown[5]
                elif light > 0.16:
                    col = brown[4]
                elif light > -0.18:
                    col = brown[3]
                elif light > -0.50:
                    col = brown[2]
                else:
                    col = brown[1]
                put(px, w, h, x, y, col)


def make_pretzel_pillow_bin():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    pavement = PAL["pavement"]
    cream = PAL["cream"]
    brown = PAL["floorwood"]

    # Ground contact shadow under wicker bin
    for y in range(25, 31):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.2) ** 2 + ((y - 28.0) / 2.6) ** 2
            if d <= 1.0:
                put(px, w, h, x, y, pavement[0] if d < 0.70 else pavement[1])

    # Back rim and dark open interior of low wicker bin (drawn behind pretzel cushion)
    back_mask = [[False] * w for _ in range(h)]
    in_mask = [[False] * w for _ in range(h)]
    for y in range(14, 23):
        for x in range(3, 29):
            e_out = ((x - 15.5) / 12.6) ** 2 + ((y - 17.6) / 3.8) ** 2
            e_in = ((x - 15.5) / 10.5) ** 2 + ((y - 17.9) / 2.5) ** 2
            if e_out <= 1.0:
                back_mask[y][x] = True
            if e_in <= 1.0:
                in_mask[y][x] = True

    for y in range(14, 23):
        for x in range(3, 29):
            if not back_mask[y][x]:
                continue
            if has_outside_neighbor(back_mask, w, h, x, y):
                put(px, w, h, x, y, cream[0])
            elif in_mask[y][x]:
                put(px, w, h, x, y, cream[0] if y <= 16 else cream[1])
            else:
                braid = (x + y) % 3 == 0
                if x < 16:
                    put(px, w, h, x, y, cream[4] if braid else cream[5])
                else:
                    put(px, w, h, x, y, cream[3] if braid else cream[4])

    # Oversized brown pretzel cushion rising out of the bin, leaving both holes clearly above rim
    base_loop = [
        (5.4, 9.2),
        (6.3, 13.6),
        (9.8, 16.6),
        (15.5, 17.6),
        (21.2, 16.6),
        (24.7, 13.6),
        (25.6, 9.2),
    ]
    left_crown_arm = [
        (5.4, 9.2),
        (6.1, 5.5),
        (9.5, 4.0),
        (13.0, 5.2),
        (15.5, 9.5),
        (18.3, 13.8),
        (21.2, 16.6),
    ]
    right_crown_arm = [
        (25.6, 9.2),
        (24.9, 5.5),
        (21.5, 4.0),
        (18.0, 5.2),
        (15.5, 9.5),
        (12.7, 13.8),
        (9.8, 16.6),
    ]

    # Fill lower center plush fold inside bin so only the two upper pretzel holes remain open
    for y in range(13, 20):
        for x in range(12, 20):
            put(px, w, h, x, y, brown[1] if x >= 16 else brown[2])

    # Draw continuous base + under-arm first, then overlap right-to-left crossing arm on top
    draw_pretzel_tube(px, w, h, base_loop, radius=2.22)
    draw_pretzel_tube(px, w, h, left_crown_arm, radius=2.22)

    # Merge clean outer junction where left arm meets left outer curve (prevent internal seam there)
    for y in range(6, 13):
        for x in range(4, 8):
            if px[x, y] == brown[0] and x > 4 and px[x - 1, y][3] == 255 and px[x + 1, y][3] == 255:
                put(px, w, h, x, y, brown[4] if y < 9 else brown[3])

    # Draw crossing front arm over the center twist for unmistakable 3D pretzel knot
    draw_pretzel_tube(px, w, h, right_crown_arm, radius=2.22, cast_shadow_on_existing=True)

    # Clean outer junction on right outer loop where right arm meets base loop
    for y in range(6, 13):
        for x in range(24, 28):
            if px[x, y] == brown[0] and x < 27 and px[x - 1, y][3] == 255 and px[x + 1, y][3] == 255:
                put(px, w, h, x, y, brown[3] if y < 9 else brown[2])

    # Plush embroidered coarse salt dots on the upper lit cushion curves
    salt_coords = [(8, 4), (11, 4), (6, 8), (20, 4), (23, 4), (16, 9), (25, 8)]
    for sx, sy in salt_coords:
        if px[sx, sy] in (brown[2], brown[3], brown[4], brown[5]):
            put(px, w, h, sx, sy, cream[6])

    # Front pale woven rim and low woven wicker front wall (overlapping lower base of pretzel)
    front_wall_mask = [[False] * w for _ in range(h)]
    rim_y = [0] * w
    for x in range(3, 29):
        u = (x - 15.5) / 12.6
        yr = int(round(17.6 + 3.5 * math.sqrt(max(0.0, 1.0 - u * u))))
        rim_y[x] = yr
        ub = (x - 15.5) / 11.2
        if abs(ub) <= 1.0:
            yb = int(round(24.6 + 3.6 * math.sqrt(max(0.0, 1.0 - ub * ub))))
            for y in range(yr + 1, yb + 1):
                if 0 <= y < h:
                    front_wall_mask[y][x] = True

    # Draw low wicker bin front wall with woven texture
    for y in range(18, 30):
        for x in range(3, 29):
            if not front_wall_mask[y][x]:
                continue
            is_left_out = x - 1 < 0 or not front_wall_mask[y][x - 1]
            is_right_out = x + 1 >= w or not front_wall_mask[y][x + 1]
            is_bot_out = y + 1 >= h or not front_wall_mask[y + 1][x]
            if is_left_out or is_right_out or is_bot_out:
                put(px, w, h, x, y, cream[0])
            elif y == rim_y[x] + 1:
                # Overhanging shadow under pale woven rim
                put(px, w, h, x, y, cream[1] if x < 23 else cream[0])
            else:
                row = y - 20
                rib = (x + (row % 2) * 2) % 4 == 0
                alt = (x + y) % 2 == 0
                if x < 12:
                    col = cream[2] if rib else (cream[4] if alt else cream[3])
                elif x <= 19:
                    col = cream[1] if rib else (cream[3] if alt else cream[2])
                else:
                    col = cream[1] if not rib and alt else (cream[2] if not rib else cream[0])
                put(px, w, h, x, y, col)

    # Draw thick braided pale woven front rim across x = 3..28
    for x in range(3, 29):
        yr = rim_y[x]
        if x in (3, 28):
            put(px, w, h, x, yr - 1, cream[0])
            put(px, w, h, x, yr, cream[0])
            continue

        # Dark rim outline separating pale wicker rim from pretzel cushion and side air
        put(px, w, h, x, yr - 2, cream[0])

        # Upper lit braided rim highlight
        twist = (x + yr) % 3 == 0
        if x < 14:
            top_col = cream[4] if twist else cream[6]
            mid_col = cream[3] if twist else cream[5]
        elif x <= 21:
            top_col = cream[4] if twist else cream[5]
            mid_col = cream[3] if twist else cream[4]
        else:
            top_col = cream[3] if twist else cream[4]
            mid_col = cream[2] if twist else cream[3]

        put(px, w, h, x, yr - 1, top_col)
        put(px, w, h, x, yr, mid_col)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-market-split-papaya-tray", (32, 16), make_split_papaya_tray()),
        ("fa-market-cabbage-wrap-bundles", (48, 32), make_cabbage_wrap_bundles()),
        ("fa-market-pretzel-pillow-bin", (32, 32), make_pretzel_pillow_bin()),
    ]

    for sprite_id, (ew, eh), img in sprites:
        validate_sprite(img, ew, eh, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()