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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for cols in RAMP.values() for rgba in cols}


def put_px(draw, w, h, x, y, color):
    if 0 <= x < w and 0 <= y < h:
        draw.point((x, y), fill=color)


def dist_to_segment(px, py, ax, ay, bx, by):
    vx, vy = bx - ax, by - ay
    wx, wy = px - ax, py - ay
    c1 = vx * wx + vy * wy
    if c1 <= 0.0:
        return math.hypot(px - ax, py - ay)
    c2 = vx * vx + vy * vy
    if c2 <= c1:
        return math.hypot(px - bx, py - by)
    t = c1 / c2
    proj_x = ax + t * vx
    proj_y = ay + t * vy
    return math.hypot(px - proj_x, py - proj_y)


def is_mask_boundary(mask, w, h, x, y):
    for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nx, ny = x + dx, y + dy
        if nx < 0 or nx >= w or ny < 0 or ny >= h or not mask[ny][nx]:
            return True
    return False


def draw_spoonbill_statue():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    stone = RAMP["stone"]
    cha = RAMP["cha"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque contact shadow shifted down-right under the oval stone plinth
    for y in range(h):
        for x in range(w):
            d_sh = ((x + 0.5 - 13.2) / 10.2) ** 2 + ((y + 0.5 - 26.8) / 3.4) ** 2
            if d_sh <= 1.0:
                put_px(draw, w, h, x, y, pavement[0] if d_sh > 0.72 else ink[0])

    # 2. Oval stone base in 3/4 top-down perspective
    stone_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            cx, cy = x + 0.5, y + 0.5
            d_top = ((cx - 12.0) / 9.8) ** 2 + ((cy - 22.2) / 3.2) ** 2
            d_bot = ((cx - 12.0) / 9.8) ** 2 + ((cy - 25.8) / 3.2) ** 2
            in_cyl = (2.2 <= cx <= 21.8) and (22.2 <= cy <= 25.8)
            if d_top <= 1.0 or d_bot <= 1.0 or in_cyl:
                stone_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not stone_mask[y][x]:
                continue
            if is_mask_boundary(stone_mask, w, h, x, y):
                put_px(draw, w, h, x, y, stone[0])
                continue

            cx, cy = x + 0.5, y + 0.5
            d_top = ((cx - 12.0) / 9.8) ** 2 + ((cy - 22.2) / 3.2) ** 2
            if d_top <= 1.0:
                # Visible 3/4 top stone plane
                d_cast = ((cx - 12.4) / 6.3) ** 2 + ((cy - 22.3) / 2.0) ** 2
                d_bill_cast = ((cx - 19.3) / 2.2) ** 2 + ((cy - 22.0) / 1.3) ** 2
                if cy > 22.2 and d_top > 0.70:
                    # Front top rim bevel
                    if x < 8:
                        col = stone[6]
                    elif x < 14:
                        col = stone[5]
                    elif x < 18:
                        col = stone[4]
                    else:
                        col = stone[3]
                elif cy <= 21.5 and d_top > 0.68 and x < 15:
                    col = stone[6] if x < 11 else stone[5]
                elif d_cast <= 0.62:
                    col = stone[1]
                elif d_cast <= 1.0 or d_bill_cast <= 1.0:
                    col = stone[2]
                else:
                    lit = -0.6 * ((cx - 12.0) / 9.8) - 0.5 * ((cy - 22.2) / 3.2)
                    if lit > 0.22:
                        col = stone[5]
                    elif lit > -0.18:
                        col = stone[4]
                    else:
                        col = stone[3]
                put_px(draw, w, h, x, y, col)
            else:
                # Carved front vertical stone face
                nx = (cx - 12.0) / 9.8
                if d_top <= 1.38:
                    col = stone[2] if nx < 0.0 else stone[1]
                elif x in (6, 10, 14, 18):
                    col = stone[2] if nx < -0.2 else stone[1]
                else:
                    if nx < -0.35:
                        col = stone[5] if y <= 25 else stone[4]
                    elif nx < 0.15:
                        col = stone[4] if y <= 25 else stone[3]
                    elif nx < 0.55:
                        col = stone[2]
                    else:
                        col = stone[1]
                put_px(draw, w, h, x, y, col)

    # 3. Crouched bronze legs and splayed toes gripping the stone top plane
    leg_pixels = {
        (9, 21): 0, (10, 21): 2, (11, 21): 3, (12, 21): 3, (13, 21): 1, (14, 21): 0,
        (9, 22): 0, (10, 22): 4, (11, 22): 5, (12, 22): 4, (13, 22): 4, (14, 22): 5, (15, 22): 4, (16, 22): 0,
        (10, 23): 0, (11, 23): 0, (12, 23): 3, (13, 23): 4, (14, 23): 4, (15, 23): 3, (16, 23): 0,
        (12, 24): 0, (13, 24): 0, (14, 24): 0, (15, 24): 0,
    }
    for (lx, ly), idx in leg_pixels.items():
        put_px(draw, w, h, lx, ly, cha[idx])

    # 4. Crouching bronze spoonbill body, S-curved neck, and head
    bird_mask = [[False] * w for _ in range(h)]
    ang = math.radians(-8.0)
    ca, sa = math.cos(ang), math.sin(ang)
    for y in range(h):
        for x in range(w):
            cx, cy = x + 0.5, y + 0.5
            # Tilted crouching body ellipsoid
            bx = (cx - 11.5) * ca - (cy - 16.2) * sa
            by = (cx - 11.5) * sa + (cy - 16.2) * ca
            in_body = (bx / 7.4) ** 2 + (by / 4.9) ** 2 <= 1.0
            # Tucked S-curved neck
            d_n1 = dist_to_segment(cx, cy, 15.3, 14.6, 16.7, 11.2)
            d_n2 = dist_to_segment(cx, cy, 16.7, 11.2, 16.3, 7.2)
            in_neck = min(d_n1, d_n2) <= 2.35
            # Rounded head
            in_head = ((cx - 16.2) / 3.3) ** 2 + ((cy - 6.2) / 2.9) ** 2 <= 1.0
            if in_body or in_neck or in_head:
                bird_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not bird_mask[y][x]:
                continue
            if is_mask_boundary(bird_mask, w, h, x, y):
                put_px(draw, w, h, x, y, cha[0])
                continue

            cx, cy = x + 0.5, y + 0.5
            in_head = ((cx - 16.2) / 3.3) ** 2 + ((cy - 6.2) / 2.9) ** 2 <= 1.15
            if in_head and y <= 9:
                nx = (cx - 16.2) / 3.3
                ny = (cy - 6.2) / 2.9
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                dot = -0.60 * nx - 0.65 * ny + 0.46 * nz
                if dot > 0.68:
                    idx = 7
                elif dot > 0.42:
                    idx = 6
                elif dot > 0.12:
                    idx = 5
                elif dot > -0.18:
                    idx = 4
                else:
                    idx = 2
            elif y <= 14 and x >= 14:
                # Neck shading with collar tuck crease
                if (x, y) in ((14, 11), (14, 12), (15, 13)):
                    idx = 1
                elif x <= 15:
                    idx = 6 if y <= 11 else 5
                elif x == 16:
                    idx = 5 if y <= 11 else 4
                elif x == 17:
                    idx = 4 if y <= 11 else 3
                else:
                    idx = 2
            else:
                # Crouching body volume (broad 3/4 back top plane + shaded lower breast)
                nx = (cx - 11.5) / 7.4
                ny = (cy - 16.2) / 4.9
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
                dot = -0.55 * nx - 0.68 * ny + 0.48 * nz
                if dot > 0.72:
                    idx = 7
                elif dot > 0.46:
                    idx = 6
                elif dot > 0.20:
                    idx = 5
                elif dot > -0.06:
                    idx = 4
                elif dot > -0.32:
                    idx = 3
                elif dot > -0.55:
                    idx = 2
                else:
                    idx = 1
            put_px(draw, w, h, x, y, cha[idx])

    # 5. Sculpted folded wing relief on the side/top of the body
    wang = math.radians(-6.0)
    wca, wsa = math.cos(wang), math.sin(wang)
    for y in range(13, 20):
        for x in range(5, 16):
            if not bird_mask[y][x] or is_mask_boundary(bird_mask, w, h, x, y):
                continue
            wx = (x + 0.5 - 10.4) * wca - (y + 0.5 - 16.2) * wsa
            wy = (x + 0.5 - 10.4) * wsa + (y + 0.5 - 16.2) * wca
            dw = (wx / 5.3) ** 2 + (wy / 2.8) ** 2
            if dw <= 1.0:
                if wy > 1.7 and dw > 0.62:
                    idx = 1
                elif wy < -1.2:
                    idx = 7 if 8 <= x <= 10 else 6
                elif (x + y) in (22, 25, 28) and x <= 12 and wy > -0.3:
                    idx = 2
                elif wy < 0.3:
                    idx = 5
                else:
                    idx = 4 if x < 12 else 3
                put_px(draw, w, h, x, y, cha[idx])

    # 6. Pointed bronze tail feathers at left
    tail_pixels = {
        (3, 12): 0, (4, 12): 0, (5, 12): 0,
        (2, 13): 0, (3, 13): 6, (4, 13): 6, (5, 13): 5,
        (1, 14): 0, (2, 14): 5, (3, 14): 4, (4, 14): 5,
        (2, 15): 0, (3, 15): 2, (4, 15): 3,
        (3, 16): 0, (4, 16): 0,
    }
    for (tx, ty), idx in tail_pixels.items():
        put_px(draw, w, h, tx, ty, cha[idx])

    # 7. Sweeping nape crest plumes and sculpted eye
    crest_and_eye = {
        (11, 3): 0, (12, 3): 0, (13, 3): 0,
        (10, 4): 0, (11, 4): 6, (12, 4): 7, (13, 4): 6,
        (9, 5): 0, (10, 5): 5, (11, 5): 4, (12, 5): 3, (13, 5): 5,
        (10, 6): 0, (11, 6): 0, (12, 6): 5, (13, 6): 4,
        (11, 7): 0, (12, 7): 0, (13, 7): 2,
        # Eye & metallic brow glint
        (16, 5): 7, (17, 6): 0, (17, 7): 2,
    }
    for (cx_p, cy_p), idx in crest_and_eye.items():
        put_px(draw, w, h, cx_p, cy_p, cha[idx])

    # 8. Broad paddle-tipped spatulate bill extended sideways beyond body and base
    bill_columns = {
        19: {6: 0, 7: 5, 8: 2, 9: 3, 10: 0},
        20: {6: 0, 7: 6, 8: 4, 9: 0},
        21: {6: 0, 7: 6, 8: 4, 9: 0},
        22: {6: 0, 7: 5, 8: 4, 9: 2, 10: 0},
        23: {6: 0, 7: 6, 8: 5, 9: 3, 10: 0},
        24: {5: 0, 6: 6, 7: 5, 8: 4, 9: 4, 10: 2, 11: 0},
        25: {5: 0, 6: 7, 7: 6, 8: 4, 9: 5, 10: 3, 11: 1, 12: 0},
        26: {5: 0, 6: 7, 7: 5, 8: 4, 9: 4, 10: 5, 11: 2, 12: 0},
        27: {5: 0, 6: 6, 7: 5, 8: 4, 9: 4, 10: 5, 11: 2, 12: 0},
        28: {5: 0, 6: 6, 7: 6, 8: 5, 9: 5, 10: 4, 11: 1, 12: 0},
        29: {6: 0, 7: 6, 8: 6, 9: 5, 10: 3, 11: 1, 12: 0},
        30: {7: 0, 8: 0, 9: 0, 10: 0, 11: 0},
    }
    for bx, col_map in bill_columns.items():
        for by, idx in col_map.items():
            put_px(draw, w, h, bx, by, cha[idx])

    return img


def draw_plum_blossom_candle():
    w, h = 16, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    pink = RAMP["pink"]
    orange = RAMP["orange"]
    yellow = RAMP["yellow"]
    wood = RAMP["wood"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    palette_key = {
        "s": pavement[0],
        "S": ink[0],
        "0": pink[0],
        "1": pink[1],
        "2": pink[2],
        "3": pink[3],
        "4": pink[4],
        "5": pink[5],
        "w": wood[0],
        "r": orange[2],
        "o": orange[3],
        "O": orange[4],
        "y": yellow[4],
        "Y": yellow[5],
    }

    # Explicit 16x16 pixel map: 5 thick petal lobes around recessed flame + squat wall + flat pooled base
    rows = [
        "................",
        "......0000......",
        ".....055440.....",
        "..000044r30000..",
        ".055413Oo213320.",
        ".054431Yy233220.",
        "..01311wO32210..",
        ".04544312333210.",
        ".04443311232210.",
        "..033321122110..",
        "..033221121110..",
        ".04322111111120.",
        ".05443322221110.",
        "..043332221110S.",
        "...0000000000Ss.",
        "....sSSSSSSSs...",
    ]

    for y, row in enumerate(rows):
        for x, ch in enumerate(row):
            if ch != ".":
                put_px(draw, w, h, x, y, palette_key[ch])

    return img


def draw_pear_incense_box():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    fw = RAMP["floorwood"]
    dw = RAMP["darkwood"]
    wd = RAMP["wood"]
    ink = RAMP["ink"]
    pavement = RAMP["pavement"]

    # 1. Soft opaque contact shadow under the broad pear base
    for y in range(h):
        for x in range(w):
            d_sh = ((x + 0.5 - 12.4) / 8.2) ** 2 + ((y + 0.5 - 27.6) / 2.5) ** 2
            if d_sh <= 1.0:
                put_px(draw, w, h, x, y, pavement[0] if d_sh > 0.70 else ink[0])

    # 2. Broad pear-shaped lower honeywood base + exposed dark inner cup
    base_mask = [[False] * w for _ in range(h)]
    cup_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            cx, cy = x + 0.5, y + 0.5
            d_top = ((cx - 11.5) / 7.6) ** 2 + ((cy - 14.5) / 3.5) ** 2
            in_belly = False
            if 14.5 <= cy <= 29.0:
                t = (cy - 14.5) / 14.5
                hw = (7.6 + 2.2 * math.sin(math.pi * t * 0.85)) * ((1.0 - (t ** 4.2)) ** 0.38)
                in_belly = abs(cx - 11.5) <= hw
            if d_top <= 1.0 or in_belly:
                base_mask[y][x] = True
            d_cup = ((cx - 11.5) / 5.2) ** 2 + ((cy - 14.5) / 2.35) ** 2
            if d_cup <= 1.0:
                cup_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not base_mask[y][x]:
                continue
            if is_mask_boundary(base_mask, w, h, x, y):
                put_px(draw, w, h, x, y, fw[0])
                continue

            cx, cy = x + 0.5, y + 0.5
            d_top = ((cx - 11.5) / 7.6) ** 2 + ((cy - 14.5) / 3.5) ** 2
            if d_top <= 1.0:
                if cup_mask[y][x]:
                    d_cup = ((cx - 11.5) / 5.2) ** 2 + ((cy - 14.5) / 2.35) ** 2
                    if is_mask_boundary(cup_mask, w, h, x, y) or (cx < 12.5 and cy < 14.8 and d_cup > 0.35):
                        col = dw[0]
                    elif cx >= 11.5 and cy >= 14.8:
                        col = dw[3] if (cx >= 12.5 and d_cup > 0.35) else dw[2]
                    else:
                        col = dw[1]
                    put_px(draw, w, h, x, y, col)
                else:
                    # Flat turned honeywood rim around the dark inner cup
                    if x >= 16 and y >= 11:
                        col = fw[2] if x == 16 else fw[1]
                    elif x + y < 25:
                        col = fw[5]
                    elif x + y < 29:
                        col = fw[4]
                    else:
                        col = fw[3]
                    put_px(draw, w, h, x, y, col)
            else:
                # Plump rounded honeywood pear belly front face
                t = min(1.0, max(0.0, (cy - 14.5) / 14.5))
                hw = max(1.0, (7.6 + 2.2 * math.sin(math.pi * t * 0.85)) * ((1.0 - (t ** 4.2)) ** 0.38))
                nx = (cx - 11.5) / hw
                ny = (t - 0.38) * 1.15
                nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + 0.5 * ny * ny)))
                dot = -0.62 * nx - 0.55 * ny + 0.56 * nz
                y_curve = cy - 1.6 * (1.0 - nx * nx)
                grain = -0.10 if int(round(y_curve)) in (20, 24) else 0.0
                cast = -0.45 if (x >= 17 and y <= 20) else 0.0
                val = dot + grain + cast
                if val > 0.68:
                    idx = 5
                elif val > 0.42:
                    idx = 4
                elif val > 0.14:
                    idx = 3
                elif val > -0.15:
                    idx = 2
                else:
                    idx = 1
                put_px(draw, w, h, x, y, fw[idx])

    # 3. Tilted-aside conical upper pear half resting on the right rim
    ux, uy = 0.616, -0.788
    px_v, py_v = 0.788, 0.616
    cx0, cy0 = 20.8, 13.8

    lid_mask = [[False] * w for _ in range(h)]
    rabbet_mask = [[False] * w for _ in range(h)]
    for y in range(h):
        for x in range(w):
            dx, dy = x + 0.5 - cx0, y + 0.5 - cy0
            s = dx * ux + dy * uy
            q = dx * px_v + dy * py_v
            s_min = -0.9 * math.sqrt(max(0.0, 1.0 - min(1.0, (q / 7.0) ** 2)))
            in_cone = False
            if s_min <= s <= 10.2:
                tau = max(0.0, s) / 10.2
                r_cone = (7.0 * (1.0 - 0.52 * tau) - 0.85 * math.sin(math.pi * min(1.0, tau * 1.15))) * (
                    (1.0 - (tau ** 3.5)) ** 0.42
                )
                if abs(q) <= r_cone:
                    in_cone = True
            in_rabbet = (-1.65 <= s < s_min) and (abs(q) <= 4.7)
            if in_cone or in_rabbet:
                lid_mask[y][x] = True
                if in_rabbet and not in_cone:
                    rabbet_mask[y][x] = True

    for y in range(h):
        for x in range(w):
            if not lid_mask[y][x]:
                continue
            if is_mask_boundary(lid_mask, w, h, x, y):
                put_px(draw, w, h, x, y, fw[0])
                continue
            dx, dy = x + 0.5 - cx0, y + 0.5 - cy0
            s = dx * ux + dy * uy
            q = dx * px_v + dy * py_v
            if rabbet_mask[y][x]:
                put_px(draw, w, h, x, y, fw[2] if q < -1.5 else fw[1])
                continue

            tau = min(0.99, max(0.0, s) / 10.2)
            r_cone = max(
                1.0,
                (7.0 * (1.0 - 0.52 * tau) - 0.85 * math.sin(math.pi * min(1.0, tau * 1.15)))
                * ((1.0 - (tau ** 3.5)) ** 0.42),
            )
            qn = q / r_cone
            if s < 0.7 and qn < 0.30:
                idx = 5 if qn < -0.2 else 4
            else:
                grain = -0.18 if int(round(s)) in (3, 6) else 0.0
                shade = -qn + 0.15 * (1.0 - tau) + grain
                if shade > 0.52:
                    idx = 5
                elif shade > 0.15:
                    idx = 4
                elif shade > -0.22:
                    idx = 3
                elif shade > -0.58:
                    idx = 2
                else:
                    idx = 1
            put_px(draw, w, h, x, y, fw[idx])

    # 4. Carved dark-wood stem protruding from the tilted pear apex
    stem_pixels = {
        (28, 2): 0, (29, 2): 0,
        (27, 3): 0, (28, 3): 4, (29, 3): 3, (30, 3): 0,
        (26, 4): 0, (27, 4): 4, (28, 4): 2, (29, 4): 1, (30, 4): 0,
        (26, 5): 0, (27, 5): 3, (28, 5): 1, (29, 5): 0,
        (25, 6): 0, (26, 6): 2, (27, 6): 0,
    }
    for (sx, sy), idx in stem_pixels.items():
        put_px(draw, w, h, sx, sy, wd[idx])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: RGB {(r, g, b)} at ({x}, {y}) is outside locked palette")


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-spoonbill-statue", (32, 32), draw_spoonbill_statue()),
        ("fa-temple-plum-blossom-candle", (16, 16), draw_plum_blossom_candle()),
        ("fa-temple-pear-incense-box", (32, 32), draw_pear_incense_box()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()