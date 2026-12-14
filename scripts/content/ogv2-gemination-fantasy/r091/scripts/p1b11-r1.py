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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


def pset(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x0, x1, y, col):
    for x in range(min(x0, x1), max(x0, x1) + 1):
        pset(img, x, y, col)


def vline(img, x, y0, y1, col):
    for y in range(min(y0, y1), max(y0, y1) + 1):
        pset(img, x, y, col)


def fill_rect(img, x0, y0, x1, y1, col):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_pinecone_quilt_hamper():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    straw = PAL["straw"]
    green = PAL["green"]
    midori = PAL["midori"]
    cream = PAL["cream"]

    # 1. Soft opaque contact shadow beneath hamper
    hline(img, 5, 26, 29, ink[0])
    pset(img, 4, 29, ink[1])
    pset(img, 27, 29, ink[1])
    hline(img, 7, 24, 30, ink[1])

    # 2. Steeply angled pinecone-shaped lid at top/back
    lid_spans = {
        1: (15, 16),
        2: (13, 18),
        3: (11, 20),
        4: (9, 22),
        5: (7, 24),
        6: (8, 23),
        7: (5, 26),
        8: (6, 25),
        9: (5, 26),
        10: (6, 25),
        11: (6, 25),
        12: (7, 24),
    }
    for y, span in lid_spans.items():
        x0, x1 = span
        prev_span = lid_spans.get(y - 1)
        next_span = lid_spans.get(y + 1)
        for x in range(x0, x1 + 1):
            is_edge = (
                x == x0
                or x == x1
                or prev_span is None
                or x < prev_span[0]
                or x > prev_span[1]
                or next_span is None
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_edge:
                pset(img, x, y, wood[0])
                continue

            tier = (y - 1) // 2
            row_in_tier = (y - 1) % 2
            offset = (tier % 2) * 2
            sx = (x + offset) % 4

            if x <= 12:
                base_idx = 5
            elif x <= 18:
                base_idx = 4
            else:
                base_idx = 3

            if row_in_tier == 1 and (sx == 1 or sx == 2):
                idx = min(6, base_idx) if sx == 1 else max(2, base_idx - 1)
            elif row_in_tier == 1 and (sx == 0 or sx == 3):
                idx = 1 if x <= 19 else 0
            else:
                if sx == 1:
                    idx = min(6, base_idx + 1)
                elif sx == 2:
                    idx = base_idx
                elif sx == 0:
                    idx = max(1, base_idx - 2)
                else:
                    idx = max(2, base_idx - 1)
            pset(img, x, y, wood[idx])

    pset(img, 14, 2, wood[6])
    pset(img, 15, 2, wood[5])

    # Tilted wooden underside rim resting on the quilt mound
    for x in range(6, 26):
        arch = int(round(1.8 * (((x - 15.5) / 9.5) ** 2)))
        y_rim = 10 + arch
        pset(img, x, y_rim, wood[2] if x < 16 else wood[1])
        pset(img, x, y_rim + 1, wood[0])

    # 3. Broad wicker hamper interior & woven body
    fill_rect(img, 5, 13, 26, 16, straw[0])

    body_spans = {}
    for y in range(16, 26):
        body_spans[y] = (4, 27)
    body_spans[26] = (5, 26)
    body_spans[27] = (5, 26)
    body_spans[28] = (6, 25)

    for y, span in body_spans.items():
        x0, x1 = span
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 28:
                pset(img, x, y, straw[0])
                continue
            if x <= 9:
                b_idx = 4
            elif x <= 16:
                b_idx = 3
            elif x <= 21:
                b_idx = 2
            else:
                b_idx = 1

            if y == 27:
                braid = (x + y) % 2
                idx = min(5, b_idx + 1) if braid == 0 else max(1, b_idx - 1)
                pset(img, x, y, straw[idx])
            else:
                phase = (x + (y % 2) * 2) % 4
                if phase in (0, 1):
                    idx = min(5, b_idx + (1 if phase == 0 else 0))
                elif phase == 2:
                    idx = b_idx
                else:
                    idx = max(0, b_idx - 1)
                pset(img, x, y, straw[idx])

    # Braided wicker side handles
    for y in range(18, 22):
        pset(img, 2, y, straw[0])
        pset(img, 29, y, straw[0])
    pset(img, 3, 18, straw[0])
    pset(img, 3, 19, straw[5])
    pset(img, 3, 20, straw[3])
    pset(img, 3, 21, straw[0])
    pset(img, 28, 18, straw[0])
    pset(img, 28, 19, straw[2])
    pset(img, 28, 20, straw[1])
    pset(img, 28, 21, straw[0])

    # Rolled braided wicker rim around top of hamper
    rim_rows = ((13, (4, 6)), (14, (3, 5)), (15, (3, 28)), (16, (3, 28)), (17, (4, 27)))
    for y, xr in rim_rows:
        if y in (13, 14):
            lx0, lx1 = xr
            rx0, rx1 = 31 - lx1, 31 - lx0
            segs = [(lx0, lx1), (rx0, rx1)]
        else:
            segs = [xr]
        for sx0, sx1 in segs:
            for x in range(sx0, sx1 + 1):
                if x == sx0 or x == sx1 or y == 17 or y == 13:
                    pset(img, x, y, straw[0])
                else:
                    b_idx = 4 if x < 12 else (3 if x < 20 else 2)
                    twist = (x + y) % 3
                    idx = min(5, b_idx + 1) if twist == 0 else (b_idx if twist == 1 else max(1, b_idx - 1))
                    pset(img, x, y, straw[idx])

    # 4. Cast shadow of spilling quilt onto front wicker face
    for y in range(17, 25):
        pset(img, 22, y, straw[0] if y < 23 else straw[1])
    hline(img, 9, 12, 25, straw[0])
    hline(img, 13, 17, 26, straw[0])
    hline(img, 18, 21, 24, straw[0])

    # 5. Green patchwork quilt mound inside hamper & spilling down front
    quilt_mask = {}
    for x in range(6, 25):
        arch = int(round(1.8 * (((x - 15.5) / 9.5) ** 2)))
        y_top = 11 + arch
        if x in (6, 24):
            y_top = max(y_top, 13)
        y_bot = 15 if (x < 8 or x > 21) else 16
        for y in range(y_top, y_bot + 1):
            quilt_mask[(x, y)] = True

    for x in range(8, 22):
        if x <= 12:
            y_hem = 24
        elif x <= 17:
            y_hem = 25
        else:
            y_hem = 23
        if x in (8, 21):
            y_hem -= 1
        for y in range(15, y_hem + 1):
            quilt_mask[(x, y)] = True

    for coord in quilt_mask:
        x, y = coord
        is_border = (
            ((x - 1, y) not in quilt_mask)
            or ((x + 1, y) not in quilt_mask)
            or ((x, y - 1) not in quilt_mask)
            or ((x, y + 1) not in quilt_mask)
        )
        touching_lid = ((x, y - 1) not in quilt_mask) and y <= 13
        if is_border and not touching_lid:
            pset(img, x, y, green[0])
            continue

        near_hem = y >= 16 and (
            ((x - 2, y) not in quilt_mask)
            or ((x + 2, y) not in quilt_mask)
            or ((x, y + 2) not in quilt_mask)
        )
        if near_hem:
            if (x + y) % 3 == 0 and x < 18:
                pset(img, x, y, cream[4])
            else:
                pset(img, x, y, midori[5] if x < 16 else midori[3])
            continue

        gx = (x - 7) % 4
        gy = (y - 10) % 4
        patch_parity = (((x - 7) // 4) + ((y - 10) // 4)) % 2

        light = 0
        if y <= 15 and x <= 16:
            light += 1
        if x in (10, 11, 14, 15) and y >= 15:
            light += 1
        if x in (12, 13, 18, 19, 20):
            light -= 1

        if gx == 0 or gy == 0:
            if gx == 0 and gy == 0:
                pset(img, x, y, cream[3] if x < 17 else midori[4])
            else:
                pset(img, x, y, green[1] if light >= 0 else green[0])
        else:
            local_puff = 1 if (gx == 1 and gy == 1) else (0 if (gx <= 2 and gy <= 2) else -1)
            if patch_parity == 0:
                idx = max(1, min(5, 3 + light + local_puff))
                pset(img, x, y, green[idx])
            else:
                idx = max(2, min(7, 4 + light + local_puff))
                pset(img, x, y, midori[idx])

    return img


def draw_trail_biscuit_wheel():
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    ink = PAL["ink"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    soil = PAL["soil"]
    cedar = PAL["cedar"]
    straw = PAL["straw"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]

    # 1. Opaque ground contact shadow
    hline(img, 3, 28, 14, ink[0])
    pset(img, 2, 14, ink[1])
    pset(img, 29, 14, ink[1])
    vline(img, 30, 8, 13, ink[1])
    vline(img, 29, 2, 5, ink[1])

    # 2. Broad leather lid folded flat behind the slotted case
    for y in range(1, 6):
        for x in range(2, 29):
            if x in (2, 28) and y == 1:
                continue
            if y == 1 or x == 2 or x == 28:
                pset(img, x, y, wood[0])
            elif y == 5:
                pset(img, x, y, wood[1] if x < 20 else wood[0])
            elif y == 2 or x == 3 or x == 27:
                if y == 2 and x % 3 == 1 and 5 <= x <= 25:
                    pset(img, x, y, cream[3])
                else:
                    pset(img, x, y, floorwood[2] if x < 18 else floorwood[1])
            else:
                if x < 12:
                    pset(img, x, y, soil[5] if y == 3 else soil[4])
                elif x < 21:
                    pset(img, x, y, soil[4])
                else:
                    pset(img, x, y, soil[3])

    # Top strap tab with brass snap stud on folded-flat lid
    hline(img, 14, 16, 0, wood[0])
    pset(img, 13, 1, wood[0])
    pset(img, 17, 1, wood[0])
    pset(img, 14, 1, floorwood[3])
    pset(img, 15, 1, yellow[4])
    pset(img, 16, 1, floorwood[2])
    pset(img, 15, 2, yellow[2])

    # 3. Slotted leather carrying case trough
    for y in range(6, 13):
        pset(img, 1, y, wood[0])
        pset(img, 2, y, floorwood[4] if y < 10 else floorwood[3])
        pset(img, 28, y, floorwood[2] if y < 10 else floorwood[1])
        pset(img, 29, y, wood[0])

    # Side brass strap D-ring
    pset(img, 30, 9, yellow[3])
    pset(img, 30, 10, yellow[2])
    pset(img, 30, 11, yellow[1])

    # Back leather lip & three dark recessed slots
    hline(img, 3, 27, 6, floorwood[2])
    for sx0, sx1 in ((3, 9), (12, 18), (21, 27)):
        for y in range(7, 11):
            for x in range(sx0, sx1 + 1):
                pset(img, x, y, darkwood[0] if (x == sx0 or y == 7) else darkwood[1])

    # Two raised leather slot dividers
    for dx in (10, 19):
        top_hi = floorwood[4] if dx == 10 else floorwood[3]
        for y in range(6, 11):
            pset(img, dx, y, top_hi if y < 10 else floorwood[3])
            pset(img, dx + 1, y, wood[1] if y < 9 else wood[0])

    # 4. Three upright round oatcakes standing in separate slots
    oatcake_widths = {
        3: 1,
        4: 2,
        5: 3,
        6: 3,
        7: 3,
        8: 3,
        9: 2,
    }
    cakes = ((0, 6), (1, 15), (2, 24))
    for idx_cake, cx in cakes:
        for y, hw in oatcake_widths.items():
            prev_hw = oatcake_widths.get(y - 1, -1)
            for dx in range(-hw, hw + 1):
                x = cx + dx
                is_top_or_side = (abs(dx) == hw) or (abs(dx) > prev_hw)

                if is_top_or_side:
                    if y <= 4 and dx <= 0:
                        pset(img, x, y, cedar[2])
                    elif dx == hw and y >= 5:
                        pset(img, x, y, straw[0])
                    else:
                        pset(img, x, y, cedar[1])
                else:
                    if dx == 0 and y == 6:
                        pset(img, x, y, cedar[2])
                    elif (dx == -1 and y == 4) or (dx == -2 and y == 5):
                        pset(img, x, y, cream[6])
                    elif dx <= 0 and y <= 6:
                        if (dx + y + idx_cake) % 3 == 0:
                            pset(img, x, y, straw[5])
                        else:
                            pset(img, x, y, cream[5])
                    elif (dx == 1 and y == 5) or (dx == -1 and y == 7):
                        pset(img, x, y, cedar[3])
                    elif y >= 8 or dx >= 1:
                        pset(img, x, y, cream[3] if y < 9 else cream[2])
                    else:
                        pset(img, x, y, cream[4])

    # 5. Front face of long leather carrying case overlapping biscuit bases
    for x in range(2, 29):
        if x < 14:
            pset(img, x, 10, floorwood[4])
        elif x > 16:
            pset(img, x, 10, floorwood[3])
        if x in (10, 19):
            pset(img, x, 10, floorwood[5] if x == 10 else floorwood[4])

        if x < 13:
            c11, c12 = floorwood[3], floorwood[2]
        elif x < 22:
            c11, c12 = floorwood[2], floorwood[1]
        else:
            c11, c12 = floorwood[1], wood[2]

        if x % 3 == 0 and (x < 13 or x > 17):
            c11 = cream[3] if x < 18 else cream[2]
        pset(img, x, 11, c11)
        pset(img, x, 12, c12)
        pset(img, x, 13, wood[0])

    pset(img, 1, 13, (0, 0, 0, 0))
    pset(img, 29, 13, (0, 0, 0, 0))
    pset(img, 2, 12, wood[1])
    pset(img, 28, 12, wood[0])

    # Front center brass snap latch socket
    fill_rect(img, 14, 10, 16, 12, wood[1])
    pset(img, 13, 11, wood[0])
    pset(img, 17, 11, wood[0])
    pset(img, 15, 10, yellow[3])
    pset(img, 15, 11, yellow[5])
    pset(img, 14, 11, yellow[2])
    pset(img, 16, 11, yellow[2])
    pset(img, 15, 12, yellow[1])

    return img


def draw_lodge_tub_chair():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    cedar = PAL["cedar"]
    red = PAL["red"]
    steel = PAL["steel"]

    # 1. Soft opaque contact shadow under round tub base
    for y, span in ((28, (6, 25)), (29, (6, 25)), (30, (9, 22))):
        x0, x1 = span
        for x in range(x0, x1 + 1):
            col = ink[1] if (y == 30 or x in (x0, x1)) else ink[0]
            pset(img, x, y, col)

    # 2. High curved back wall & concave cedar stave interior
    cx = 15.5
    stave_seams_inner = (9, 12, 16, 20, 23)
    for y in range(2, 18):
        for x in range(4, 28):
            dx = x - cx
            dy_out = y - 8.0
            d_out = (dx / 11.8) ** 2 + (dy_out / 6.0) ** 2
            if y <= 8 and d_out > 1.0:
                continue

            dy_in = y - 8.5
            d_in = (dx / 9.6) ** 2 + (dy_in / 4.3) ** 2
            d_out_up = (dx / 11.8) ** 2 + ((y - 1 - 8.0) / 6.0) ** 2

            if (y <= 8 and d_out_up > 1.0) or x in (4, 27):
                pset(img, x, y, cedar[0])
            elif y <= 10 and d_in >= 1.0:
                d_in_down = (dx / 9.6) ** 2 + ((y + 1 - 8.5) / 4.3) ** 2
                if 4 <= y <= 8 and d_in_down < 1.0:
                    pset(img, x, y, cedar[1] if x > 13 else cedar[0])
                else:
                    if x < 12:
                        pset(img, x, y, cedar[6] if y <= 5 else cedar[5])
                    elif x < 20:
                        pset(img, x, y, cedar[5])
                    else:
                        pset(img, x, y, cedar[4])
            else:
                if x in stave_seams_inner:
                    pset(img, x, y, cedar[0] if x < 14 else cedar[1])
                elif x <= 9:
                    pset(img, x, y, cedar[1])
                elif x <= 13:
                    pset(img, x, y, cedar[2])
                elif x <= 17:
                    pset(img, x, y, cedar[3])
                elif x <= 22:
                    pset(img, x, y, cedar[4] if y < 11 else cedar[3])
                else:
                    pset(img, x, y, cedar[2])

    # 3. Square red wool seat fitted snugly inside the tub
    for y in range(13, 22):
        for x in range(9, 23):
            if y == 13 or x in (9, 22) or y == 21:
                pset(img, x, y, red[0])
            elif y == 18:
                if x <= 14:
                    pset(img, x, y, red[5])
                elif x <= 19:
                    pset(img, x, y, red[4])
                else:
                    pset(img, x, y, red[3])
            elif y in (19, 20):
                if x <= 14:
                    pset(img, x, y, red[3] if y == 19 else red[2])
                elif x <= 19:
                    pset(img, x, y, red[2])
                else:
                    pset(img, x, y, red[1])
            else:
                # Woven wool twill texture across square top seat plane
                if y == 14 and x >= 17:
                    base_r = 2
                elif x <= 14 and y >= 15:
                    base_r = 4
                elif x >= 20 or y == 14:
                    base_r = 2
                else:
                    base_r = 3

                weave = (x + y * 2) % 3
                if weave == 0 and base_r >= 3 and x <= 16:
                    idx = min(5, base_r + 1)
                elif weave == 2 and x >= 15:
                    idx = max(1, base_r - 1)
                else:
                    idx = base_r
                pset(img, x, y, red[idx])

    # 4. Front exterior cedar staves & high curved sides cut low in front
    y_cut_map = {
        4: 7,
        5: 9,
        6: 11,
        7: 13,
        8: 16,
        9: 19,
        10: 20,
        21: 20,
        22: 19,
        23: 16,
        24: 13,
        25: 11,
        26: 9,
        27: 7,
    }
    for x in range(11, 21):
        y_cut_map[x] = 21

    stave_seams_outer = (7, 10, 14, 18, 21, 24)

    for x in range(4, 28):
        y_top = y_cut_map[x]
        dx_norm = (x - cx) / 11.2
        if abs(dx_norm) > 1.0:
            y_bot = 18
        else:
            y_bot = int(round(25.2 + 2.8 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))

        for y in range(y_top, y_bot + 1):
            if (x in (4, 27) and y > 18) or (x in (5, 26) and y > 25):
                continue

            is_outer_side = (
                (x == 4 and y <= 18)
                or (x == 27 and y <= 18)
                or (x == 5 and 18 < y <= 25)
                or (x == 26 and 18 < y <= 25)
                or (x == 6 and y > 25)
                or (x == 25 and y > 25)
            )
            is_bottom = (y == y_bot) or (x in (4, 27) and y == 18) or (x in (5, 26) and y == 25)

            if is_outer_side or is_bottom or y == y_top:
                pset(img, x, y, cedar[0])
            elif y == y_top + 1 or (y == y_top + 2 and x in (7, 8, 9, 22, 23, 24)):
                if x <= 11:
                    pset(img, x, y, cedar[6])
                elif x <= 19:
                    pset(img, x, y, cedar[5])
                else:
                    pset(img, x, y, cedar[4] if x <= 23 else cedar[3])
            else:
                if x in stave_seams_outer:
                    pset(img, x, y, cedar[1] if x <= 15 else cedar[0])
                else:
                    if x <= 6:
                        s_idx = 3
                    elif x <= 11:
                        s_idx = 5 if (x - 1 in stave_seams_outer and y < 23) else 4
                    elif x <= 16:
                        s_idx = 4 if (x - 1 in stave_seams_outer) else 3
                    elif x <= 21:
                        s_idx = 2
                    else:
                        s_idx = 1
                    pset(img, x, y, cedar[s_idx])

    # 5. Iron barrel hoops & side washtub handles
    for x in range(5, 27):
        dx_norm = (x - cx) / 11.2
        y_hoop = int(round(22.6 + 2.0 * math.sqrt(max(0.0, 1.0 - dx_norm * dx_norm))))
        if x in (5, 26):
            pset(img, x, y_hoop, steel[0])
            pset(img, x, y_hoop + 1, steel[0])
        else:
            if x <= 11:
                band_col = steel[5] if x == 9 else steel[4]
            elif x <= 18:
                band_col = steel[5] if x == 15 else steel[3]
            elif x <= 22:
                band_col = steel[2]
            else:
                band_col = steel[1]
            pset(img, x, y_hoop, band_col)
            pset(img, x, y_hoop + 1, steel[0])

    for x in range(4, 8):
        col = steel[0] if x in (4, 7) else (steel[5] if x == 6 else steel[4])
        pset(img, x, 13, col)
        pset(img, x, 14, steel[0])
    for x in range(24, 28):
        col = steel[0] if x in (24, 27) else (steel[3] if x == 25 else steel[1])
        pset(img, x, 13, col)
        pset(img, x, 14, steel[0])

    for y in range(12, 16):
        pset(img, 2, y, steel[0])
        pset(img, 29, y, steel[0])
    pset(img, 3, 12, steel[0])
    pset(img, 3, 13, steel[5])
    pset(img, 3, 14, steel[3])
    pset(img, 3, 15, steel[0])
    pset(img, 28, 12, steel[0])
    pset(img, 28, 13, steel[2])
    pset(img, 28, 14, steel[1])
    pset(img, 28, 15, steel[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing output path argument")
    out_folder = sys.argv[1]
    os.makedirs(out_folder, exist_ok=True)

    sprites = [
        ("fa-pinecone-quilt-hamper", (32, 32), draw_pinecone_quilt_hamper()),
        ("fa-trail-biscuit-wheel", (32, 16), draw_trail_biscuit_wheel()),
        ("fa-lodge-tub-chair", (32, 32), draw_lodge_tub_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_folder, f"{sprite_id}.png"))


if __name__ == "__main__":
    main()