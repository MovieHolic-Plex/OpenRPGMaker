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
    s = h.lstrip("#")
    return (int(s[0:2], 16), int(s[2:4], 16), int(s[4:6], 16), 255)


P = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGB = {c[:3] for ramp in P.values() for c in ramp}


def px(img, x, y, col):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), col)


def hline(img, x1, x2, y, col):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, col)


def vline(img, x, y1, y2, col):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, col)


def rect(img, x1, y1, x2, y2, col):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, col)


def validate_image(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{name}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_reed_pipe(img, tx, ty, bx, by, right_fan=False):
    st = P["straw"]
    yl = P["yellow"]
    dw = P["darkwood"]

    span_y = max(1, by - ty)
    for y in range(ty, by + 1):
        t = (y - ty) / span_y
        cx = tx + (bx - tx) * t
        x0_left = int(math.floor(cx - 1.5))
        x0 = (43 - x0_left) if right_fan else x0_left

        c1 = st[5] if not right_fan else st[4]
        c2 = st[4] if y < (ty + by) // 2 else st[3]
        c3 = st[2] if not right_fan else st[1]

        # Bamboo / reed node joint rings
        if y == ty + 6:
            c1, c2, c3 = st[2], st[1], st[1]
        elif y == ty + 7:
            c1, c2, c3 = st[5], st[5], st[3]

        # Brass clasp band across the reed fan
        if y == 16:
            px(img, x0, y, yl[0])
            px(img, x0 + 1, y, yl[5])
            px(img, x0 + 2, y, yl[4])
            px(img, x0 + 3, y, yl[2])
            px(img, x0 + 4, y, yl[0])
            continue
        elif y == 17:
            px(img, x0, y, yl[0])
            px(img, x0 + 1, y, yl[3])
            px(img, x0 + 2, y, yl[2])
            px(img, x0 + 3, y, yl[1])
            px(img, x0 + 4, y, yl[0])
            continue

        px(img, x0, y, st[0])
        px(img, x0 + 1, y, c1)
        px(img, x0 + 2, y, c2)
        px(img, x0 + 3, y, c3)
        px(img, x0 + 4, y, st[0])

        # Voicing slot near pipe base
        if y in (by - 3, by - 2):
            px(img, x0 + 2, y, dw[0])

    # 3/4 top-down elliptical open mouth at pipe top
    top_x0_left = int(math.floor(tx - 1.5))
    tx0 = (43 - top_x0_left) if right_fan else top_x0_left
    hline(img, tx0 + 1, tx0 + 3, ty - 1, st[0])
    px(img, tx0, ty, st[0])
    px(img, tx0 + 1, ty, st[5])
    px(img, tx0 + 2, ty, st[4])
    px(img, tx0 + 3, ty, st[3])
    px(img, tx0 + 4, ty, st[0])

    px(img, tx0, ty + 1, st[0])
    px(img, tx0 + 1, ty + 1, st[4])
    px(img, tx0 + 2, ty + 1, dw[0])
    px(img, tx0 + 3, ty + 1, st[2])
    px(img, tx0 + 4, ty + 1, st[0])

    px(img, tx0, ty + 2, st[0])
    px(img, tx0 + 1, ty + 2, st[5])
    px(img, tx0 + 2, ty + 2, st[4])
    px(img, tx0 + 3, ty + 2, st[3])
    px(img, tx0 + 4, ty + 2, st[0])


def build_twin_reed_organ():
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    ink = P["ink"]
    dw = P["darkwood"]
    wd = P["wood"]
    yl = P["yellow"]
    cr = P["cream"]

    # 1. Soft opaque contact shadow
    hline(img, 6, 41, 43, ink[1])
    hline(img, 5, 42, 44, ink[0])
    px(img, 5, 44, ink[1])
    px(img, 42, 44, ink[1])
    hline(img, 11, 36, 45, ink[0])
    px(img, 11, 45, ink[1])
    px(img, 36, 45, ink[1])
    hline(img, 13, 34, 46, ink[1])

    # 2. Dark wooden organ chest - top plane (3/4 top-down: y=18..28)
    hline(img, 7, 40, 18, dw[0])
    for y in range(19, 29):
        px(img, 6, y, dw[0])
        px(img, 41, y, dw[0])
        for x in range(7, 41):
            if y == 19 or x == 7:
                col = dw[5] if x < 34 else dw[4]
            elif x < 24:
                col = dw[4]
            else:
                col = dw[3]
            px(img, x, y, col)

    # Recessed top deck molding and brass-trimmed wind-boots for the twin reed fans
    hline(img, 8, 39, 20, dw[2])
    vline(img, 8, 20, 26, dw[2])
    hline(img, 8, 39, 27, dw[5])
    vline(img, 39, 21, 27, dw[4])

    # Left & right windchest sockets on top deck
    for bx1, bx2 in ((8, 20), (27, 39)):
        rect(img, bx1, 21, bx2, 25, dw[1])
        hline(img, bx1, bx2, 21, yl[0])
        hline(img, bx1, bx2, 25, yl[3])
        px(img, bx1, 22, yl[4])
        px(img, bx2, 22, yl[2])
        hline(img, bx1 + 1, bx2 - 1, 24, dw[2])

    # 3. Two flaring fans of thick reed pipes
    # Defined on left half (tx, ty, bx, by), mirrored cleanly for right fan
    left_fan_specs = [
        (3.5, 10, 8.5, 23),   # L1 outermost
        (7.0, 5, 11.0, 23),   # L2 mid-outer
        (11.0, 2, 13.5, 23),  # L3 tallest peak
        (15.0, 5, 16.0, 23),  # L4 mid-inner
        (18.5, 9, 18.0, 23),  # L5 innermost
    ]
    draw_order = [0, 4, 1, 3, 2]
    for idx in draw_order:
        tx, ty, bx, by = left_fan_specs[idx]
        draw_reed_pipe(img, tx, ty, bx, by, right_fan=False)
        draw_reed_pipe(img, tx, ty, bx, by, right_fan=True)

    # Front wind-boot collars wrapping the bases of both pipe fans on the top deck
    for bx1, bx2, lit in ((7, 20, True), (27, 40, False)):
        hline(img, bx1 + 1, bx2 - 1, 23, yl[0])
        hline(img, bx1, bx2, 24, yl[4] if lit else yl[3])
        px(img, bx1, 24, yl[0])
        px(img, bx2, 24, yl[0])
        hline(img, bx1 + 1, bx2 - 1, 25, dw[0])

    # 4. Chest overhanging upper molding & front face (y=28..43)
    hline(img, 6, 41, 28, dw[5])
    hline(img, 28, 41, 28, dw[4])
    px(img, 5, 28, dw[0])
    px(img, 42, 28, dw[0])

    hline(img, 6, 26, 29, dw[4])
    hline(img, 27, 41, 29, dw[3])
    px(img, 5, 29, dw[0])
    px(img, 42, 29, dw[0])

    hline(img, 6, 41, 30, dw[1])
    px(img, 6, 30, dw[0])
    px(img, 41, 30, dw[0])

    # Chest front body
    for y in range(31, 42):
        px(img, 6, y, dw[0])
        px(img, 7, y, dw[4])
        px(img, 8, y, dw[3])
        for x in range(9, 39):
            px(img, x, y, dw[2] if x < 24 else dw[1])
        px(img, 39, y, dw[2])
        px(img, 40, y, dw[1])
        px(img, 41, y, dw[0])

    # Left sunken wood panel (x=9..15, y=32..40)
    rect(img, 9, 32, 15, 40, dw[3])
    hline(img, 9, 15, 32, dw[1])
    vline(img, 9, 32, 40, dw[1])
    hline(img, 10, 15, 40, dw[4])
    vline(img, 15, 33, 40, dw[4])
    hline(img, 10, 13, 35, dw[2])
    hline(img, 11, 14, 38, dw[2])
    px(img, 12, 36, yl[4])
    px(img, 13, 36, yl[2])

    # Right sunken wood panel (x=32..38, y=32..40)
    rect(img, 32, 32, 38, 40, dw[2])
    hline(img, 32, 38, 32, dw[0])
    vline(img, 32, 32, 40, dw[0])
    hline(img, 33, 38, 40, dw[3])
    vline(img, 38, 33, 40, dw[3])
    hline(img, 33, 36, 35, dw[1])
    hline(img, 34, 37, 38, dw[1])
    px(img, 34, 36, yl[3])
    px(img, 35, 36, yl[1])

    # Center recessed bellows chamber behind treadle (x=17..30, y=34..40)
    rect(img, 17, 34, 30, 40, dw[1])
    vline(img, 16, 31, 40, dw[3])
    vline(img, 31, 31, 40, dw[2])
    for by in (36, 38):
        hline(img, 18, 29, by, dw[2])

    # Base plinth & corner block feet of the organ chest (y=41..43)
    hline(img, 6, 41, 41, dw[3])
    hline(img, 6, 15, 41, dw[4])
    hline(img, 32, 41, 41, dw[2])
    px(img, 5, 41, dw[0])
    px(img, 42, 41, dw[0])

    # Left & right chest base feet
    rect(img, 6, 42, 11, 42, dw[3])
    px(img, 5, 42, dw[0])
    px(img, 12, 42, dw[0])
    hline(img, 5, 12, 43, dw[0])

    rect(img, 36, 42, 41, 42, dw[1])
    px(img, 35, 42, dw[0])
    px(img, 42, 42, dw[0])
    hline(img, 35, 42, 43, dw[0])
    hline(img, 12, 35, 42, dw[0])

    # 5. Short ivory keyboard projecting between the fans (x=16..31, y=23..34)
    # Shadow cast under projecting keybed
    hline(img, 17, 31, 35, dw[0])

    # Wooden keybed cheeks and frame
    rect(img, 16, 23, 31, 34, wd[0])
    vline(img, 17, 24, 33, wd[5])
    vline(img, 30, 24, 33, wd[3])
    hline(img, 17, 30, 23, wd[4])
    hline(img, 17, 24, 34, wd[3])
    hline(img, 25, 30, 34, wd[2])

    # Ivory natural keys: top plane (y=24..31) & front lip (y=32..33) across x=18..29
    for x in range(18, 30):
        key_idx = (x - 18) // 2
        is_left_px = ((x - 18) % 2 == 0)
        for y in range(24, 32):
            if is_left_px:
                col = cr[6] if key_idx < 4 else cr[5]
            else:
                col = cr[5] if key_idx < 4 else cr[4]
            px(img, x, y, col)
        # Subtle key division notches on front half of key tops
        if not is_left_px and x < 29:
            px(img, x, 30, cr[3])
            px(img, x, 31, cr[2])
        # Key front vertical faces
        px(img, x, 32, cr[4] if is_left_px else cr[2])
        px(img, x, 33, cr[0])

    # Ebony sharp/flat keys on upper half of keyboard (y=24..28)
    for sx in (19, 21, 25, 27, 29):
        if sx < 29:
            px(img, sx, 24, dw[3])
            vline(img, sx, 25, 28, dw[0])
            px(img, sx, 28, dw[1])

    # 6. Broad treadle projecting at bottom center (x=12..35, y=38..44)
    hline(img, 13, 34, 38, wd[0])
    # Brass hinge brackets connecting treadle to chest
    rect(img, 15, 37, 16, 38, yl[3])
    px(img, 14, 37, yl[0])
    rect(img, 31, 37, 32, 38, yl[2])
    px(img, 33, 37, yl[0])

    # Slanted top surface of broad treadle (y=39..42)
    for y in range(39, 43):
        px(img, 12, y, wd[0])
        px(img, 35, y, wd[0])
        for x in range(13, 35):
            base = wd[5] if x < 20 else (wd[4] if x < 28 else wd[3])
            if y == 42:
                base = wd[6] if x < 22 else wd[5]
            # Ribbed foot-grip grooves across the broad treadle
            if y in (39, 40, 41) and (x - 14) % 3 == 0 and 14 <= x <= 33:
                base = wd[2] if x < 26 else wd[1]
            px(img, x, y, base)

    # Thick front edge of the broad treadle (y=43..44)
    px(img, 12, 43, wd[0])
    hline(img, 13, 24, 43, wd[3])
    hline(img, 25, 34, 43, wd[2])
    px(img, 35, 43, wd[0])
    hline(img, 12, 35, 44, wd[0])

    return img


def draw_alms_bowl(img, cx, cy):
    ku = P["kuro"]
    rd = P["red"]

    # Vermilion circular cutout bevel around the nested bowl (y=9..15)
    for y in range(8, 16):
        for x in range(cx - 6, cx + 7):
            dx = (x - cx) / 6.0
            dy = (y - 12.0) / 3.6
            d2 = dx * dx + dy * dy
            if 0.78 <= d2 <= 1.15:
                if dx + dy < 0:
                    px(img, x, y, rd[1])
                else:
                    px(img, x, y, rd[5])

    # Main deep black alms bowl body rising above the cutout (y=3..14)
    row_spans = {
        3: 4,
        4: 5,
        5: 5,
        6: 6,
        7: 6,
        8: 6,
        9: 6,
        10: 6,
        11: 6,
        12: 5,
        13: 5,
        14: 4,
    }
    for y, hw in row_spans.items():
        x_min = cx - hw
        x_max = cx + hw
        for x in range(x_min, x_max + 1):
            dx = x - cx
            if x == x_min or x == x_max or y == 3:
                px(img, x, y, ku[0])
            elif y == 14:
                # Snug seating seam inside the circular vermilion cutout
                px(img, x, y, ku[0])
            else:
                # Outer glossy black bowl belly shading (top-left light)
                if dx <= -3:
                    col = ku[6] if y in (8, 9, 10) and dx == -4 else ku[5]
                elif dx == -2:
                    col = ku[7] if y in (9, 10) else ku[5]
                elif dx in (-1, 0):
                    col = ku[3] if y < 12 else ku[2]
                elif dx in (1, 2):
                    col = ku[2] if y < 11 else ku[1]
                elif dx == hw - 1:
                    col = ku[2]  # subtle rim bounce light next to dark outline
                else:
                    col = ku[1]
                px(img, x, y, col)

    # 3/4 top-down open mouth & concave deep interior of the alms bowl (y=4..9)
    mouth_spans = {4: 4, 5: 4, 6: 4, 7: 4, 8: 3}
    for y, mhw in mouth_spans.items():
        for x in range(cx - mhw, cx + mhw + 1):
            dx = x - cx
            if y == 4:
                # Upper rim highlight
                px(img, x, y, ku[6] if dx < 1 else ku[4])
            elif y == 8:
                # Front inner lip highlight separating hollow mouth from outer belly
                px(img, x, y, ku[7] if dx <= 0 else ku[5])
            elif abs(dx) == mhw:
                px(img, x, y, ku[5] if dx < 0 else ku[3])
            else:
                # Concave interior: dark shadow on top-left inner wall, subtle bounce on bottom-right
                if dx <= -1 or y == 5:
                    px(img, x, y, ku[0] if (dx <= 0 and y == 5) else ku[1])
                elif dx >= 1 and y == 7:
                    px(img, x, y, ku[3])
                else:
                    px(img, x, y, ku[2])

    # Front lip of the vermilion circular cutout hugging the nested bowl base
    hline(img, cx - 3, cx + 3, 15, rd[5] if cx < 24 else rd[4])


def build_alms_bowl_carrier():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = P["ink"]
    rd = P["red"]
    ku = P["kuro"]

    # 1. Opaque contact shadows strictly under the four block feet (preserving open air between feet)
    # Back feet shadows
    hline(img, 12, 14, 25, ink[1])
    hline(img, 33, 35, 25, ink[1])
    # Front feet shadows
    hline(img, 7, 10, 29, ink[0])
    px(img, 6, 29, ink[1])
    px(img, 11, 29, ink[1])
    hline(img, 37, 40, 29, ink[0])
    px(img, 36, 29, ink[1])
    px(img, 41, 29, ink[1])

    # 2. Back pair of block feet (recessed in 3/4 view: x=12..14 and x=33..35, y=20..24)
    for fx1, fx2 in ((12, 14), (33, 35)):
        rect(img, fx1, 20, fx2, 24, rd[0])
        vline(img, fx1 + 1, 21, 23, rd[2])
        if fx2 - fx1 >= 2:
            vline(img, fx1, 20, 24, rd[0])
            vline(img, fx2, 20, 24, rd[0])
            px(img, fx1 + 1, 21, rd[1])

    # 3. Deep black alms bowl bottoms protruding beneath the carrier cutouts (y=20..22)
    for bcx in (17, 30):
        hline(img, bcx - 2, bcx + 2, 21, ku[0])
        px(img, bcx - 1, 21, ku[2])
        px(img, bcx, 21, ku[1])
        px(img, bcx + 1, 21, ku[1])
        hline(img, bcx - 1, bcx + 1, 22, ku[0])

    # 4. Long extending back handles (y=8..11, extending left x=2..8 and right x=39..45 past block feet)
    # Left back handle
    hline(img, 3, 9, 8, rd[0])
    px(img, 2, 9, rd[0])
    hline(img, 3, 8, 9, rd[5])
    px(img, 2, 10, rd[0])
    hline(img, 3, 8, 10, rd[3])
    hline(img, 3, 8, 11, rd[0])

    # Right back handle
    hline(img, 38, 44, 8, rd[0])
    hline(img, 39, 44, 9, rd[4])
    px(img, 45, 9, rd[0])
    hline(img, 39, 44, 10, rd[2])
    px(img, 45, 10, rd[0])
    hline(img, 39, 44, 11, rd[0])

    # 5. Vermilion carrier top plane (3/4 top-down: y=8..16, subtle perspective x=9..38 -> x=7..40)
    hline(img, 9, 38, 8, rd[0])
    for y in range(9, 17):
        x1 = 8 if y <= 11 else 7
        x2 = 39 if y <= 11 else 40
        px(img, x1, y, rd[0])
        px(img, x2, y, rd[0])
        for x in range(x1 + 1, x2):
            if y == 9 or x == x1 + 1:
                col = rd[5] if x < 30 else rd[4]
            elif x < 28:
                col = rd[4]
            else:
                col = rd[3]
            px(img, x, y, col)

    # Recessed tray border groove on carrier top deck
    hline(img, 10, 37, 10, rd[2])
    hline(img, 9, 38, 15, rd[5])

    # 6. Long extending front handles (y=16..20, extending left x=1..7 and right x=40..46 past block feet)
    # Left front handle
    hline(img, 2, 7, 16, rd[0])
    px(img, 1, 17, rd[0])
    hline(img, 2, 7, 17, rd[5])
    px(img, 1, 18, rd[0])
    hline(img, 2, 7, 18, rd[3])
    px(img, 1, 19, rd[0])
    hline(img, 2, 7, 19, rd[2])
    hline(img, 2, 7, 20, rd[0])

    # Right front handle
    hline(img, 40, 45, 16, rd[0])
    hline(img, 40, 45, 17, rd[4])
    px(img, 46, 17, rd[0])
    hline(img, 40, 45, 18, rd[2])
    px(img, 46, 18, rd[0])
    hline(img, 40, 45, 19, rd[1])
    px(img, 46, 19, rd[0])
    hline(img, 40, 45, 20, rd[0])

    # 7. Carrier front apron face (y=17..20, x=7..40)
    px(img, 7, 17, rd[0])
    hline(img, 8, 28, 17, rd[5])
    hline(img, 29, 39, 17, rd[4])
    px(img, 40, 17, rd[0])

    for y in (18, 19):
        px(img, 7, y, rd[0])
        px(img, 40, y, rd[0])
        for x in range(8, 40):
            col = rd[3] if x < 26 else rd[2]
            if y == 19 and x >= 30:
                col = rd[1]
            px(img, x, y, col)
    # Decorative recessed waist groove along front apron
    hline(img, 11, 22, 18, rd[2])
    hline(img, 25, 36, 18, rd[1])
    hline(img, 7, 40, 20, rd[0])

    # 8. Front pair of sturdy block feet (x=7..10 and x=37..40, y=20..28)
    # Front-left block foot
    for y in range(21, 28):
        px(img, 7, y, rd[0])
        px(img, 8, y, rd[4] if y < 27 else rd[5])
        px(img, 9, y, rd[3])
        px(img, 10, y, rd[0])
    hline(img, 7, 10, 28, rd[0])

    # Front-right block foot
    for y in range(21, 28):
        px(img, 37, y, rd[0])
        px(img, 38, y, rd[3] if y < 27 else rd[4])
        px(img, 39, y, rd[1])
        px(img, 40, y, rd[0])
    hline(img, 37, 40, 28, rd[0])

    # 9. Two deep black alms bowls nested in the circular vermilion cutouts
    draw_alms_bowl(img, 17, 12)
    draw_alms_bowl(img, 30, 12)

    return img


def build_robed_flute_player():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    ink = P["ink"]
    cn = P["concrete"]
    br = P["cha"]
    st = P["straw"]

    # 1. Soft opaque contact shadow under pale stone base
    hline(img, 3, 28, 45, ink[0])
    px(img, 2, 45, ink[1])
    px(img, 29, 45, ink[1])
    hline(img, 5, 26, 46, ink[1])

    # 2. Pale stone base - top plane (3/4 top-down: y=28..34, x=3..28) & front carved plinth (y=35..44)
    hline(img, 4, 27, 28, cn[0])
    for y in range(29, 35):
        px(img, 3, y, cn[0])
        px(img, 28, y, cn[0])
        for x in range(4, 28):
            if y == 29 or x == 4:
                col = cn[6] if x < 22 else cn[5]
            elif x < 18:
                col = cn[5]
            else:
                col = cn[4]
            px(img, x, y, col)
    # Subtle stone top-plane inner border & shadow around monk seat
    hline(img, 5, 26, 30, cn[4])
    rect(img, 6, 30, 25, 34, cn[3])

    # Overhanging upper cornice of pale stone base (y=35..36, x=2..29)
    px(img, 2, 35, cn[0])
    hline(img, 3, 18, 35, cn[6])
    hline(img, 19, 28, 35, cn[5])
    px(img, 29, 35, cn[0])

    px(img, 2, 36, cn[0])
    hline(img, 3, 16, 36, cn[4])
    hline(img, 17, 28, 36, cn[3])
    px(img, 29, 36, cn[0])

    # Recessed front carved face of pale stone base (y=37..41, x=3..28)
    for y in range(37, 42):
        px(img, 3, y, cn[0])
        px(img, 4, y, cn[5] if y > 37 else cn[3])
        for x in range(5, 27):
            if y == 37:
                col = cn[2]
            elif x < 16:
                col = cn[4]
            else:
                col = cn[3] if x < 24 else cn[2]
            px(img, x, y, col)
        px(img, 27, y, cn[1])
        px(img, 28, y, cn[0])

    # Carved lotus-petal vertical reliefs on left & right flanks of stone front
    vline(img, 6, 38, 40, cn[2])
    vline(img, 7, 38, 40, cn[5])
    vline(img, 24, 38, 40, cn[1])
    vline(img, 25, 38, 40, cn[3])

    # Stepped bottom plinth ledge of pale stone base (y=42..44, x=2..29)
    px(img, 2, 42, cn[0])
    hline(img, 3, 17, 42, cn[6])
    hline(img, 18, 28, 42, cn[4])
    px(img, 29, 42, cn[0])

    px(img, 2, 43, cn[0])
    hline(img, 3, 14, 43, cn[4])
    hline(img, 15, 23, 43, cn[3])
    hline(img, 24, 28, 43, cn[2])
    px(img, 29, 43, cn[0])

    hline(img, 3, 28, 44, cn[0])

    # 3. Seated bronze monk's crossed knees on the stone top plane (y=27..33)
    # Left knee (x=5..12, y=27..33)
    hline(img, 7, 12, 27, br[0])
    for y in range(28, 34):
        x1 = 5 if 29 <= y <= 32 else 6
        px(img, x1, y, br[0])
        for x in range(x1 + 1, 13):
            if y <= 29:
                col = br[6] if x <= 9 else br[5]
            elif y <= 31:
                col = br[5] if x <= 8 else br[4]
            else:
                col = br[3]
            px(img, x, y, col)
    hline(img, 6, 11, 33, br[0])

    # Right knee (x=19..26, y=27..33)
    hline(img, 19, 24, 27, br[0])
    for y in range(28, 34):
        x2 = 26 if 29 <= y <= 32 else 25
        px(img, x2, y, br[0])
        for x in range(19, x2):
            if y <= 29:
                col = br[5] if x <= 22 else br[4]
            elif y <= 31:
                col = br[4] if x <= 22 else br[2]
            else:
                col = br[1]
            px(img, x, y, col)
    hline(img, 20, 25, 33, br[0])

    # 4. Triangular bronze robe pooling over the front of the pale stone base (y=26..42)
    for y in range(26, 42):
        grow = (y - 26) // 2
        x1 = 14 - grow
        x2 = 17 + grow

        # Drop shadow cast by the triangular bronze robe onto the pale stone front
        if y >= 35 and x2 + 1 <= 26:
            px(img, x2 + 1, y, cn[1])
            if y >= 38 and x2 + 2 <= 26:
                px(img, x2 + 2, y, cn[2])

        px(img, x1, y, br[0])
        px(img, x2, y, br[0])

        width = max(1, x2 - x1 - 1)
        for x in range(x1 + 1, x2):
            rel = (x - (x1 + 1)) / max(1, width - 1)
            # Radial fanning drapery folds inside the triangle
            if rel < 0.28:
                col = br[6] if y < 36 else br[5]
            elif rel < 0.45:
                col = br[3] if y > 29 else br[4]
            elif rel < 0.65:
                col = br[5] if y < 38 else br[4]
            elif rel < 0.82:
                col = br[2]
            else:
                col = br[3] if y < 35 else br[1]

            # Highlight ridge where the robe bends over the sharp front edge of the stone base
            if y == 34 and 0.15 <= rel <= 0.75:
                col = br[6] if rel < 0.5 else br[5]
            elif y == 35 and 0.25 <= rel <= 0.85:
                col = br[3] if rel < 0.55 else br[2]

            # Pooled rolled hem lobes at the wide bottom of the triangle (y=40..41)
            if y == 40:
                col = br[6] if rel < 0.45 else (br[5] if rel < 0.75 else br[3])
            elif y == 41:
                col = br[3] if rel < 0.5 else br[1]

            px(img, x, y, col)

    # Scalloped bottom outline of the pooled triangular robe resting on the y=42 stone step
    hline(img, 7, 24, 41, br[0])
    # Raised pooled fold lobes above the bottom hem so the pooling reads richly
    for lx in range(8, 15):
        px(img, lx, 41, br[4] if lx < 12 else br[2])
    for lx in range(17, 23):
        px(img, lx, 41, br[3] if lx < 20 else br[1])
    hline(img, 8, 14, 42, br[0])
    hline(img, 17, 23, 42, br[0])
    px(img, 15, 41, br[0])
    px(img, 16, 41, br[0])

    # 5. Torso, crossed monk robe collar, and wide draping sleeves (y=13..28)
    # Central chest & crossed kesa collar (x=8..23, y=13..26)
    for y in range(13, 27):
        x1 = 8 if y < 16 else 11
        x2 = 23 if y < 16 else 20
        px(img, x1, y, br[0])
        px(img, x2, y, br[0])
        for x in range(x1 + 1, x2):
            col = br[5] if x < 16 else br[3]
            if y >= 19:
                col = br[3] if x < 16 else br[2]
            px(img, x, y, col)
    # V-collar fold lines below neck
    px(img, 14, 14, br[2])
    px(img, 15, 15, br[2])
    px(img, 17, 14, br[2])
    px(img, 16, 15, br[5])

    # Left wide hanging sleeve (x=4..12, y=15..28)
    sleeve_left = {
        15: (6, 11),
        16: (5, 12),
        17: (4, 12),
        18: (4, 12),
        19: (4, 12),
        20: (4, 12),
        21: (4, 12),
        22: (4, 12),
        23: (4, 12),
        24: (4, 11),
        25: (4, 11),
        26: (5, 11),
        27: (5, 10),
        28: (6, 9),
    }
    for y, (sx1, sx2) in sleeve_left.items():
        for x in range(sx1, sx2 + 1):
            if x == sx1 or x == sx2 or y in (15, 28) or (y == 27 and x in (5, 10)):
                px(img, x, y, br[0])
            else:
                if x <= sx1 + 2 and y < 25:
                    col = br[6] if (x == sx1 + 1 and y < 22) else br[5]
                elif x == 8 and 19 <= y <= 26:
                    col = br[2]  # deep vertical wide-sleeve fold
                elif x == 9 and 19 <= y <= 25:
                    col = br[5]
                else:
                    col = br[4] if y < 24 else br[3]
                px(img, x, y, col)

    # Right wide hanging sleeve (x=19..27, y=15..28)
    for y, (lx1, lx2) in sleeve_left.items():
        sx1 = 31 - lx2
        sx2 = 31 - lx1
        for x in range(sx1, sx2 + 1):
            if x == sx1 or x == sx2 or y in (15, 28) or (y == 27 and x in (21, 26)):
                px(img, x, y, br[0])
            else:
                if x <= sx1 + 2 and y < 23:
                    col = br[5] if x == sx1 + 1 else br[4]
                elif x == 23 and 19 <= y <= 26:
                    col = br[1]  # deep shadow fold in right wide sleeve
                elif x == 24 and 19 <= y <= 25:
                    col = br[3]
                elif x >= sx2 - 1:
                    col = br[1]
                else:
                    col = br[3] if y < 24 else br[2]
                px(img, x, y, col)

    # Shadow cast across wide sleeves & chest right beneath the thick horizontal flute
    hline(img, 5, 26, 19, br[1])
    px(img, 4, 19, br[0])
    px(img, 27, 19, br[0])

    # 6. Monk's shaved bronze head in 3/4 top-down view (x=10..21, y=2..13)
    head_spans = {
        2: (13, 18),
        3: (11, 20),
        4: (10, 21),
        5: (10, 21),
        6: (10, 21),
        7: (10, 21),
        8: (10, 21),
        9: (10, 21),
        10: (10, 21),
        11: (11, 20),
        12: (12, 19),
        13: (13, 18),
    }
    for y, (hx1, hx2) in head_spans.items():
        for x in range(hx1, hx2 + 1):
            if x == hx1 or x == hx2 or y == 2 or (y == 3 and x in (11, 20)) or y == 13:
                px(img, x, y, br[0])
            else:
                # 3D spherical cranium & face lit from top-left
                dx = (x - 13.5) / 5.0
                dy = (y - 5.5) / 5.0
                dist = math.sqrt(dx * dx + dy * dy)
                if dist < 0.38:
                    col = br[7]
                elif dist < 0.75:
                    col = br[6]
                elif dist < 1.15:
                    col = br[5]
                elif dist < 1.55:
                    col = br[4]
                elif dist < 1.85:
                    col = br[3]
                else:
                    col = br[2]
                px(img, x, y, col)

    # Elongated monk ears (left x=9, right x=22, y=7..11)
    vline(img, 9, 7, 11, br[0])
    vline(img, 10, 8, 10, br[5])
    px(img, 10, 11, br[0])

    vline(img, 22, 7, 11, br[0])
    vline(img, 21, 8, 10, br[3])
    px(img, 21, 11, br[0])

    # Meditative serene facial features (downward gaze toward flute)
    hline(img, 12, 13, 9, br[1])   # left closed eye
    hline(img, 18, 19, 9, br[1])   # right closed eye
    vline(img, 15, 9, 11, br[6])   # nose bridge highlight
    px(img, 16, 11, br[2])         # nose shadow
    hline(img, 15, 16, 12, br[1])  # embouchure lips poised above flute

    # 7. Thick flute held sideways across wide sleeves (x=3..29, y=14..18)
    hline(img, 4, 28, 14, st[0])
    hline(img, 4, 28, 18, st[0])
    vline(img, 3, 15, 17, st[0])
    vline(img, 29, 15, 17, st[0])

    for x in range(4, 29):
        px(img, x, 15, st[5] if x < 23 else st[4])
        px(img, x, 16, st[4] if x < 21 else st[3])
        px(img, x, 17, st[2] if x < 20 else st[1])

    # Decorative bindings, embouchure blow-hole under lips, finger holes, and end bore
    for bx in (7, 12, 26):
        px(img, bx, 15, st[2])
        px(img, bx, 16, st[1])
        px(img, bx, 17, st[0])

    # Embouchure hole aligned under monk's lips
    px(img, 15, 15, st[0])
    px(img, 15, 16, st[1])

    # Tone / finger holes along right half of thick flute
    for hx in (18, 21, 24):
        px(img, hx, 16, st[0])

    # Dark hollow bore at right end of flute
    px(img, 28, 16, br[0])

    # 8. Bronze monk hands cradling and fingering the thick flute
    # Left hand supporting from below (x=9..11, y=16..19)
    hline(img, 9, 11, 19, br[0])
    px(img, 8, 18, br[0])
    px(img, 12, 18, br[0])
    hline(img, 9, 11, 18, br[5])
    px(img, 9, 17, br[6])
    px(img, 10, 17, br[5])
    px(img, 11, 17, br[3])

    # Right hand arching fingers over top/front of flute (x=19..22, y=13..16)
    hline(img, 19, 22, 13, br[0])
    px(img, 18, 14, br[0])
    px(img, 23, 14, br[0])
    hline(img, 19, 22, 14, br[5])
    px(img, 22, 14, br[4])
    px(img, 19, 15, br[5])
    px(img, 20, 15, br[3])
    px(img, 22, 15, br[4])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-temple-twin-reed-organ", (48, 48), build_twin_reed_organ()),
        ("fa-temple-alms-bowl-carrier", (48, 32), build_alms_bowl_carrier()),
        ("fa-temple-robed-flute-player", (32, 48), build_robed_flute_player()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()