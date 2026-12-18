import math
import os
import random
import sys
from PIL import Image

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
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def put_px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def draw_contact_shadow(img, cx, cy, rx, ry, inner_col, outer_col):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 0.62:
                put_px(img, x, y, inner_col)
            elif d <= 1.0:
                put_px(img, x, y, outer_col)


def draw_acorn_mantel_clock():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    kuro = PAL["kuro"]

    # Soft opaque contact shadow under the flat-bottomed scale cup
    draw_contact_shadow(img, 15.5, 28.4, 9.8, 2.1, kuro[0], kuro[1])

    # Rear lip of the carved scale cup wrapping behind the acorn body in 3/4 view
    for y in range(15, 21):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.6) ** 2 + ((y - 18.2) / 3.0) ** 2
            if d <= 1.0:
                if d >= 0.78:
                    put_px(img, x, y, darkwood[0])
                else:
                    put_px(img, x, y, darkwood[3] if x < 16 else darkwood[1])

    # Squat walnut acorn body with visible 3/4 top dome above front face
    acorn_spans = {
        6: (12, 19),
        7: (9, 22),
        8: (8, 23),
        9: (7, 24),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (7, 24),
        18: (7, 24),
        19: (8, 23),
        20: (8, 23),
        21: (9, 22),
        22: (10, 21),
    }

    lx, ly, lz = -0.52, -0.64, 0.56
    for y, (x0, x1) in acorn_spans.items():
        for x in range(x0, x1 + 1):
            is_border = (
                x == x0
                or x == x1
                or y == 6
                or (y - 1 in acorn_spans and (x < acorn_spans[y - 1][0] or x > acorn_spans[y - 1][1]))
            )
            if is_border:
                put_px(img, x, y, wood[0])
                continue

            nx = (x - 15.5) / 10.0
            ny = (y - 13.5) / 8.5
            nz_sq = max(0.05, 1.0 - nx * nx - ny * ny)
            nz = math.sqrt(nz_sq)
            dot = nx * lx + ny * ly + nz * lz

            grain = 0.07 * math.sin(x * 1.25 + y * 0.22)
            val = dot + grain

            if y <= 11:
                val += 0.08

            if val > 0.66:
                col = wood[6]
            elif val > 0.48:
                col = wood[5]
            elif val > 0.28:
                col = wood[4]
            elif val > 0.08:
                col = wood[3]
            elif val > -0.14:
                col = wood[2]
            else:
                col = wood[1]
            put_px(img, x, y, col)

    # Stem socket on the 3/4 top dome and crooked wooden stem
    for sx in range(14, 18):
        put_px(img, sx, 8, wood[2] if sx < 16 else wood[1])
    put_px(img, 13, 7, wood[3])
    put_px(img, 18, 7, wood[2])

    stem_pixels = [
        (14, 7, darkwood[1]), (15, 7, darkwood[4]), (16, 7, darkwood[2]), (17, 7, darkwood[0]),
        (13, 6, darkwood[0]), (14, 6, wood[5]), (15, 6, darkwood[4]), (16, 6, darkwood[1]),
        (13, 5, darkwood[0]), (14, 5, wood[5]), (15, 5, darkwood[3]), (16, 5, darkwood[0]),
        (13, 4, darkwood[0]), (14, 4, wood[6]), (15, 4, wood[4]), (16, 4, darkwood[3]), (17, 4, darkwood[1]), (18, 4, darkwood[0]),
        (14, 3, darkwood[0]), (15, 3, darkwood[0]), (16, 3, wood[5]), (17, 3, wood[4]), (18, 3, cedar[4]), (19, 3, darkwood[0]),
        (16, 2, darkwood[0]), (17, 2, darkwood[0]), (18, 2, darkwood[0]),
    ]
    for sx, sy, scol in stem_pixels:
        put_px(img, sx, sy, scol)

    # Flat-bottomed cup of carved overlapping scales cradling the walnut body
    cup_half_w = {
        17: 11.0,
        18: 11.6,
        19: 11.6,
        20: 11.5,
        21: 11.4,
        22: 11.1,
        23: 10.6,
        24: 10.0,
        25: 9.3,
        26: 8.6,
        27: 7.9,
        28: 7.5,
    }

    for y in range(17, 29):
        hw = cup_half_w[y]
        x0 = int(math.ceil(15.5 - hw))
        x1 = int(math.floor(15.5 + hw))
        for x in range(x0, x1 + 1):
            dx_norm = (x - 15.5) / 11.6
            y_front_rim = 17.4 + 3.7 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))
            y_rim_int = int(math.ceil(y_front_rim))
            if y < y_rim_int:
                continue

            if x == x0 or x == x1 or y == 28:
                put_px(img, x, y, darkwood[0])
                continue

            if y == 27:
                if dx_norm < -0.35:
                    put_px(img, x, y, cedar[3])
                elif dx_norm < 0.15:
                    put_px(img, x, y, darkwood[4])
                elif dx_norm < 0.55:
                    put_px(img, x, y, darkwood[2])
                else:
                    put_px(img, x, y, darkwood[1])
                continue

            if y == y_rim_int:
                if dx_norm < -0.25:
                    put_px(img, x, y, cedar[4])
                elif dx_norm < 0.25:
                    put_px(img, x, y, cedar[3])
                else:
                    put_px(img, x, y, darkwood[3])
                continue

            row = (y - 19) // 3
            ly_s = (y - 19) % 3
            sx = x + (2 if (row % 2 != 0) else 0)
            lx_s = sx % 4

            is_groove = (ly_s == 2 and lx_s in (1, 2)) or (ly_s == 1 and lx_s == 0)
            is_crown = ly_s == 0 and lx_s in (1, 2)

            if is_groove:
                put_px(img, x, y, darkwood[0] if dx_norm > 0.1 else darkwood[1])
            elif is_crown:
                if dx_norm < -0.2:
                    put_px(img, x, y, cedar[4])
                elif dx_norm < 0.28:
                    put_px(img, x, y, cedar[3])
                else:
                    put_px(img, x, y, darkwood[4])
            else:
                if dx_norm < -0.25:
                    put_px(img, x, y, cedar[2])
                elif dx_norm < 0.2:
                    put_px(img, x, y, darkwood[4])
                elif dx_norm < 0.55:
                    put_px(img, x, y, darkwood[3])
                else:
                    put_px(img, x, y, darkwood[2])

    # Plain cream dial framed by gold bezel plus two gold hands
    dcx, dcy = 15.5, 15.5
    drx, dry = 5.6, 4.6
    for y in range(10, 21):
        for x in range(9, 23):
            d = ((x - dcx) / drx) ** 2 + ((y - dcy) / dry) ** 2
            if d <= 0.64:
                d_shift = ((x - (dcx + 0.55)) / drx) ** 2 + ((y - (dcy + 0.55)) / dry) ** 2
                if d_shift > 0.64:
                    put_px(img, x, y, cream[3])
                elif x + y < 30:
                    put_px(img, x, y, cream[5])
                elif x > 18 or y > 18:
                    put_px(img, x, y, cream[4])
                else:
                    put_px(img, x, y, cream[6])
            elif d <= 1.04:
                ang = math.atan2(y - dcy, x - dcx)
                if -2.7 <= ang <= -0.8:
                    put_px(img, x, y, yellow[5] if -2.3 <= ang <= -1.9 else yellow[4])
                elif -0.8 < ang <= 0.5 or ang < -2.7:
                    put_px(img, x, y, yellow[3])
                elif 0.5 < ang <= 2.0:
                    put_px(img, x, y, yellow[1] if d > 0.85 else yellow[3])
                else:
                    put_px(img, x, y, yellow[2])
            elif d <= 1.24 and x >= 15 and y >= 15:
                put_px(img, x, y, wood[1])

    # Hour hand and minute hand in warm gold tones
    put_px(img, 14, 15, yellow[1])
    put_px(img, 13, 14, yellow[1])
    put_px(img, 14, 14, yellow[2])

    put_px(img, 16, 15, yellow[1])
    put_px(img, 17, 14, yellow[2])
    put_px(img, 18, 14, yellow[1])
    put_px(img, 18, 13, yellow[1])

    put_px(img, 15, 15, yellow[4])
    put_px(img, 15, 16, yellow[1])

    return img


def draw_birch_tub_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    white = PAL["white"]
    coolwhite = PAL["coolwhite"]
    steel = PAL["steel"]
    pavement = PAL["pavement"]
    cream = PAL["cream"]
    kinari = PAL["kinari"]
    moss = PAL["moss"]
    kuro = PAL["kuro"]

    # Ground contact shadow under cylindrical birch base
    draw_contact_shadow(img, 15.5, 26.8, 11.2, 3.6, kuro[0], kuro[1])

    cx = 15.5
    rx = 10.5

    rag_offsets = {
        5: 1, 6: 0, 7: -1, 8: 1, 9: 0, 10: -1, 11: 0, 12: 2,
        13: 0, 14: -1, 15: 0, 16: 1, 17: -1, 18: 0, 19: 2, 20: 1,
        21: -1, 22: 0, 23: 1, 24: 0, 25: -1, 26: 1,
    }

    # Tall curved back half of hollowed birch cylinder with ragged silver bark rim
    for x in range(5, 27):
        dx = max(-1.0, min(1.0, (x - cx) / rx))
        circ = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_top = int(round(6.8 - 3.8 * circ + rag_offsets[x]))
        y_top = max(2, y_top)

        for y in range(y_top, 24):
            if x == 5:
                put_px(img, x, y, white[0])
                continue
            if x == 26:
                put_px(img, x, y, steel[1])
                continue

            if y == y_top:
                put_px(img, x, y, white[0] if x < 17 else steel[1])
                continue

            rim_depth = 3 if (x in (8, 12, 16, 19, 23)) else 2
            if y <= y_top + rim_depth:
                if (x + y) % 5 == 0:
                    put_px(img, x, y, steel[2])
                elif x < 13:
                    put_px(img, x, y, steel[6] if y == y_top + 1 else steel[5])
                elif x < 20:
                    put_px(img, x, y, steel[5] if y == y_top + 1 else steel[4])
                else:
                    put_px(img, x, y, steel[4] if y == y_top + 1 else steel[3])
                continue

            if x == 6:
                put_px(img, x, y, white[5] if y < 12 else white[4])
                continue
            if x == 25:
                put_px(img, x, y, white[2] if y < 12 else white[1])
                continue

            if y == y_top + rim_depth + 1:
                put_px(img, x, y, kinari[1] if x < 14 else kinari[2])
                continue

            grain = ((x * 3 + y) % 7 == 0)
            if x <= 9:
                col = kinari[1] if not grain else kinari[0]
            elif x <= 13:
                col = kinari[2] if not grain else kinari[1]
            elif x <= 17:
                col = kinari[3] if not grain else kinari[2]
            elif x <= 22:
                col = cream[5] if (y < 13 and not grain) else kinari[4]
            else:
                col = kinari[3] if not grain else kinari[2]
            put_px(img, x, y, col)

    # Moss-green seat cushion revealed inside the low front scoop
    scx, scy = 15.5, 17.0
    srx, sry = 9.0, 4.1
    for y in range(12, 23):
        for x in range(7, 25):
            if y <= 17:
                d = ((x - scx) / srx) ** 2 + ((y - scy) / sry) ** 2
            else:
                d = ((x - scx) / srx) ** 2 + ((y - 17.0) / 5.0) ** 2

            if d > 1.0:
                continue

            if d > 0.80 and y <= 17:
                put_px(img, x, y, moss[0])
                continue

            nx = (x - scx) / srx
            ny = (y - 16.4) / 4.4
            nz = math.sqrt(max(0.05, 1.0 - min(0.95, nx * nx + ny * ny)))
            dot = nx * (-0.48) + ny * (-0.65) + nz * 0.58

            tuft = 0.08 if ((x * 5 + y * 9) % 6 == 0) else (-0.05 if ((x * 7 + y * 3) % 7 == 0) else 0.0)
            val = dot + tuft

            if val > 0.62:
                col = moss[5]
            elif val > 0.40:
                col = moss[4]
            elif val > 0.16:
                col = moss[3]
            elif val > -0.10:
                col = moss[2]
            else:
                col = moss[1]
            put_px(img, x, y, col)

    # Front half of white birch cylinder scooped low at the front
    front_top_map = {}
    front_bot_map = {}
    for x in range(5, 27):
        dx = max(-1.0, min(1.0, (x - cx) / rx))
        circ = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_front_top = int(round(7.4 + 13.6 * (circ ** 0.78)))
        y_front_bot = int(round(25.0 + 4.0 * circ))
        front_top_map[x] = y_front_top
        front_bot_map[x] = y_front_bot

        for y in range(y_front_top, y_front_bot + 1):
            if y == y_front_bot:
                put_px(img, x, y, white[0] if dx < -0.15 else pavement[1])
                continue
            if x == 5:
                put_px(img, x, y, white[0])
                continue
            if x == 26:
                put_px(img, x, y, steel[1])
                continue

            if y == y_front_top:
                if 8 <= x <= 23:
                    put_px(img, x, y, moss[0] if y <= 20 else kinari[0])
                else:
                    put_px(img, x, y, white[0] if x < 16 else steel[2])
                continue

            if y == y_front_top + 1:
                if dx < 0.2:
                    put_px(img, x, y, cream[6] if dx < -0.2 else cream[5])
                else:
                    put_px(img, x, y, kinari[3])
                continue

            if y <= 11 and (x <= 8 or x >= 23):
                put_px(img, x, y, steel[5] if x <= 8 else steel[3])
                continue

            if dx < -0.58:
                col = white[5]
            elif dx < -0.22:
                col = white[6]
            elif dx < 0.16:
                col = white[5] if y < 25 else white[4]
            elif dx < 0.48:
                col = white[3]
            elif dx < 0.76:
                col = white[2]
            else:
                col = white[1]

            if y == y_front_bot - 1:
                if col == white[6]:
                    col = white[4]
                elif col == white[5]:
                    col = white[3]
                elif col in (white[4], white[3]):
                    col = white[2]
                else:
                    col = white[1]

            put_px(img, x, y, col)

    # Horizontal dark birch lenticels and silver bark marks on exterior
    lenticels = [
        (6, 13, 3), (8, 16, 3), (6, 20, 4), (8, 24, 3),
        (12, 24, 4), (15, 27, 3), (18, 25, 3),
        (22, 19, 3), (21, 23, 4), (23, 14, 2),
    ]
    for lx0, ly0, length in lenticels:
        for i in range(length):
            px_x = lx0 + i
            if 6 <= px_x <= 25:
                py_y = ly0 + (1 if (11 <= px_x <= 20 and i >= length // 2) else 0)
                if front_top_map[px_x] + 2 <= py_y <= front_bot_map[px_x] - 2:
                    dark_bark = pavement[1] if i == length // 2 else steel[2]
                    put_px(img, px_x, py_y, dark_bark)
                    if py_y + 1 <= front_bot_map[px_x] - 2:
                        put_px(img, px_x, py_y + 1, coolwhite[3] if px_x < 17 else steel[3])

    return img


def draw_iris_leaf(img, x0, y0, x1, y1, mx, my, max_w, foliage, lit_left=True):
    steps = 40
    pts = []
    for i in range(steps + 1):
        t = i / steps
        omt = 1.0 - t
        bx = omt * omt * x0 + 2 * omt * t * mx + t * t * x1
        by = omt * omt * y0 + 2 * omt * t * my + t * t * y1
        tx = 2 * omt * (mx - x0) + 2 * t * (x1 - mx)
        ty = 2 * omt * (my - y0) + 2 * t * (y1 - my)
        tlen = max(1e-5, math.hypot(tx, ty))
        nx, ny = -ty / tlen, tx / tlen
        pts.append((t, bx, by, nx, ny))

    min_x = max(0, int(min(x0, x1, mx) - max_w - 2))
    max_x = min(31, int(max(x0, x1, mx) + max_w + 2))
    min_y = max(0, int(min(y0, y1, my) - max_w - 2))
    max_y = min(31, int(max(y0, y1, my) + max_w + 2))

    for y in range(min_y, max_y + 1):
        for x in range(min_x, max_x + 1):
            best_d = 999.0
            best_t = 0.0
            best_side = 0.0
            for t, bx, by, nx, ny in pts:
                dx, dy = x - bx, y - by
                d = math.hypot(dx, dy)
                if d < best_d:
                    best_d = d
                    best_t = t
                    best_side = dx * nx + dy * ny

            w = max_w * math.sin(math.pi * (best_t ** 0.72))
            if best_t < 0.08:
                w = max(w, max_w * 0.45)

            if best_d <= w:
                if best_d >= w - 0.88 or best_t > 0.93:
                    put_px(img, x, y, foliage[0])
                elif abs(best_side) < 0.52 and 0.16 < best_t < 0.84:
                    put_px(img, x, y, foliage[5] if lit_left else foliage[4])
                else:
                    is_upper = (y - (y0 * (1 - best_t) + y1 * best_t)) < 0
                    if is_upper:
                        if lit_left and 0.3 < best_t < 0.75:
                            col = foliage[5]
                        else:
                            col = foliage[4]
                    else:
                        col = foliage[3] if best_t > 0.35 else foliage[2]
                    if best_t < 0.2:
                        col = foliage[1] if not is_upper else foliage[2]
                    put_px(img, x, y, col)


def draw_iris_ribbon_stand():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    blue = PAL["blue"]
    navy = PAL["navy"]
    yellow = PAL["yellow"]
    foliage = PAL["foliage"]
    pink = PAL["pink"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]

    # Soft opaque contact shadow beneath the spreading leafy base
    draw_contact_shadow(img, 15.5, 26.8, 12.8, 3.2, kuro[0], kuro[1])

    # Radiating iris leaves forming the wide 3/4 leafy base
    leaves = [
        (13.5, 22.0, 3.0, 19.5, 8.0, 19.0, 2.4, True),
        (17.5, 22.0, 28.0, 19.5, 23.0, 19.0, 2.4, False),
        (13.5, 23.0, 2.0, 24.5, 7.0, 22.0, 2.8, True),
        (17.5, 23.0, 29.0, 24.8, 24.0, 22.2, 2.8, False),
        (14.5, 24.0, 6.0, 29.0, 9.5, 27.2, 2.9, True),
        (16.5, 24.0, 25.5, 29.0, 21.5, 27.2, 2.9, False),
    ]
    for x0, y0, x1, y1, mx, my, mw, lit in leaves:
        draw_iris_leaf(img, x0, y0, x1, y1, mx, my, mw, foliage, lit)

    # Central leafy calyx collar uniting the base
    for y in range(21, 26):
        for x in range(11, 21):
            d = ((x - 15.5) / 5.0) ** 2 + ((y - 23.5) / 2.3) ** 2
            if d <= 1.0:
                put_px(img, x, y, foliage[2] if x < 16 else foliage[1])

    # Back-left upright blue iris petal
    p1_spans = {
        3: (8, 11),
        4: (6, 13),
        5: (5, 14),
        6: (5, 15),
        7: (4, 15),
        8: (4, 15),
        9: (4, 15),
        10: (4, 15),
        11: (4, 15),
        12: (5, 15),
        13: (5, 15),
        14: (5, 15),
        15: (6, 15),
        16: (6, 15),
        17: (7, 15),
        18: (8, 15),
        19: (9, 15),
        20: (10, 15),
        21: (11, 15),
    }
    for y, (x0, x1) in p1_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or y == 3
                or (y - 1 in p1_spans and (x < p1_spans[y - 1][0] or x > p1_spans[y - 1][1]))
                or (y + 1 in p1_spans and x < p1_spans[y + 1][0])
            )
            if is_edge:
                put_px(img, x, y, blue[0])
            elif x == x1 and y <= 7:
                put_px(img, x, y, navy[1])
            else:
                rel = (x - x0) / max(1.0, (x1 - x0))
                if rel < 0.25 and y <= 14:
                    col = blue[5]
                elif rel < 0.50:
                    col = blue[4] if y <= 16 else blue[3]
                elif rel < 0.76:
                    col = blue[3] if y <= 15 else blue[2]
                else:
                    col = navy[2] if y >= 9 else blue[2]
                if x == x0 + 3 and 5 <= y <= 14:
                    col = blue[5]
                put_px(img, x, y, col)

    # Back-right upright blue iris petal
    p2_spans = {
        4: (20, 23),
        5: (18, 25),
        6: (16, 26),
        7: (16, 26),
        8: (16, 27),
        9: (16, 27),
        10: (16, 27),
        11: (16, 27),
        12: (16, 26),
        13: (16, 26),
        14: (16, 26),
        15: (16, 25),
        16: (16, 25),
        17: (16, 24),
        18: (16, 23),
        19: (16, 22),
        20: (16, 21),
        21: (16, 20),
    }
    for y, (x0, x1) in p2_spans.items():
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x1
                or y == 4
                or (y - 1 in p2_spans and (x < p2_spans[y - 1][0] or x > p2_spans[y - 1][1]))
                or (y + 1 in p2_spans and x > p2_spans[y + 1][1])
            )
            if is_edge:
                put_px(img, x, y, navy[0])
            elif x == x0 and y <= 8:
                put_px(img, x, y, navy[1])
            else:
                rel = (x - x0) / max(1.0, (x1 - x0))
                if 0.18 <= rel <= 0.48 and y <= 12:
                    col = blue[4]
                elif rel < 0.62:
                    col = blue[3] if y <= 15 else blue[2]
                elif rel < 0.84:
                    col = blue[2]
                else:
                    col = blue[1] if y <= 13 else navy[1]
                if x == x0 + 4 and 6 <= y <= 14:
                    col = blue[4]
                put_px(img, x, y, col)

    for y in range(8, 16):
        put_px(img, 15, y, navy[1])
        put_px(img, 16, y, navy[1])

    # Sewing caddy bowl cavity visible in 3/4 top view
    for y in range(9, 16):
        for x in range(8, 24):
            d = ((x - 15.5) / 7.5) ** 2 + ((y - 12.3) / 3.4) ** 2
            if d <= 1.0:
                put_px(img, x, y, navy[0] if d < 0.72 else navy[1])

    # Small sewing pincushion and pins tucked inside left side of caddy bowl
    for y in range(10, 14):
        for x in range(9, 13):
            if ((x - 10.7) / 2.1) ** 2 + ((y - 11.8) / 1.7) ** 2 <= 1.0:
                put_px(img, x, y, pink[4] if (x <= 10 and y <= 11) else (pink[3] if x <= 11 else pink[1]))
    put_px(img, 9, 9, steel[6])
    put_px(img, 10, 10, steel[4])
    put_px(img, 12, 9, steel[6])
    put_px(img, 11, 10, steel[4])

    # Coiled roll of wide gold ribbon seated inside the caddy bowl
    for y in range(9, 14):
        for x in range(13, 21):
            d = ((x - 16.5) / 3.8) ** 2 + ((y - 11.5) / 2.2) ** 2
            if d <= 1.0:
                ring = int(math.sqrt(d) * 4.2)
                if ring in (1, 3):
                    put_px(img, x, y, yellow[1] if x > 17 else yellow[2])
                else:
                    put_px(img, x, y, yellow[4] if y <= 11 else yellow[3])

    # Lowest upright blue iris petal forming the front caddy lip
    p3_top = {
        7: 15, 8: 14, 9: 13, 10: 13, 11: 13, 12: 13,
        13: 14, 14: 14, 15: 14, 16: 14, 17: 14, 18: 14,
        19: 13, 20: 13, 21: 13, 22: 13, 23: 14, 24: 15,
    }
    p3_bot = {
        7: 18, 8: 20, 9: 21, 10: 22, 11: 23, 12: 23,
        13: 23, 14: 23, 15: 23, 16: 23, 17: 23, 18: 23,
        19: 23, 20: 23, 21: 22, 22: 21, 23: 20, 24: 18,
    }
    for x in range(7, 25):
        yt = p3_top[x]
        yb = p3_bot[x]
        for y in range(yt, yb + 1):
            is_border = (x == 7 or x == 24 or y == yt or y == yb)
            if is_border:
                if y == yb and 11 <= x <= 20:
                    put_px(img, x, y, foliage[1])
                else:
                    put_px(img, x, y, blue[0] if x < 18 else navy[0])
                continue

            if y == yt + 1:
                put_px(img, x, y, blue[5] if x < 15 else blue[4])
                continue

            if y >= yb - 1 and x in (11, 12, 19, 20):
                put_px(img, x, y, foliage[3] if x < 16 else foliage[2])
                continue

            if x <= 11:
                col = blue[5] if y <= 16 else blue[4]
            elif x <= 15:
                col = blue[4] if y <= 17 else blue[3]
            elif x <= 19:
                col = blue[3] if y <= 17 else blue[2]
            else:
                col = blue[2] if y <= 17 else blue[1]
            put_px(img, x, y, col)

    # Lower broad pooled ribbon loop resting against the front leafy base
    lower_pool = {
        25: (12, 23),
        26: (10, 27),
        27: (10, 25),
        28: (11, 27),
        29: (13, 23),
    }
    for y, (x0, x1) in lower_pool.items():
        for x in range(x0, x1 + 1):
            if y == 27 and x >= 25:
                continue
            is_outline = (
                y == 29
                or x == x0
                or (y == 25 and (x <= 13 or x >= 22))
                or (x == x1)
                or (y in (26, 28) and x >= 25)
            )
            if is_outline:
                put_px(img, x, y, yellow[0])
            elif y == 25:
                put_px(img, x, y, yellow[1])
            elif x <= 14 and y in (26, 27):
                put_px(img, x, y, yellow[5] if x <= 12 else yellow[4])
            elif y == 26:
                put_px(img, x, y, yellow[4] if x < 21 else yellow[3])
            elif y == 27:
                put_px(img, x, y, yellow[4] if x < 18 else yellow[3])
            else:
                put_px(img, x, y, yellow[2] if x < 20 else yellow[1])

    # Upper folded ribbon pool loop resting over lower pool
    upper_pool = {
        22: (15, 21),
        23: (14, 23),
        24: (13, 23),
        25: (14, 22),
    }
    for y, (x0, x1) in upper_pool.items():
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 25:
                put_px(img, x, y, yellow[0] if y == 25 or x == x1 else yellow[1])
            elif y == 23:
                put_px(img, x, y, yellow[5] if x <= 17 else yellow[4])
            elif y == 24:
                put_px(img, x, y, yellow[4] if x <= 18 else yellow[3])
            else:
                put_px(img, x, y, yellow[3])

    # Wide gold ribbon spilling over the lowest petal down into the pooled folds
    ribbon_rows = [
        (12, 13, 18, 3),
        (13, 13, 18, 5),
        (14, 13, 18, 5),
        (15, 13, 18, 4),
        (16, 14, 19, 4),
        (17, 14, 19, 3),
        (18, 14, 19, 2),
        (19, 15, 20, 4),
        (20, 15, 20, 4),
        (21, 15, 20, 3),
        (22, 15, 20, 2),
    ]
    for y, rx0, rx1, tone in ribbon_rows:
        for x in range(rx0, rx1 + 1):
            if x == rx0:
                put_px(img, x, y, yellow[1] if tone >= 4 else yellow[0])
            elif x == rx1:
                put_px(img, x, y, yellow[0])
            else:
                c_idx = tone if x <= (rx0 + rx1) // 2 else max(2, tone - 1)
                put_px(img, x, y, yellow[c_idx])
        if 15 <= y <= 21 and rx1 + 1 <= 23:
            put_px(img, rx1 + 1, y, navy[0])

    return img


def validate_sprite(img, sprite_id, expected_size=(32, 32)):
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
                    f"{sprite_id}: RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y}) is not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing target output directory argument")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-elven-acorn-mantel-clock": draw_acorn_mantel_clock(),
        "fa-elven-silver-birch-tub-chair": draw_birch_tub_chair(),
        "fa-elven-iris-ribbon-stand": draw_iris_ribbon_stand(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, (32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()