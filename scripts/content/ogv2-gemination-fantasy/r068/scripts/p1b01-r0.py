import math
import os
import random
import sys
from PIL import Image, ImageDraw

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


ALLOWED_RGB = {
    hex_to_rgba(color)[:3]
    for ramp in PALETTE.values()
    for color in ramp
}


def px(img, x, y, color_hex):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def erase_px(img, x, y):
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), (0, 0, 0, 0))


def hline(img, x1, x2, y, color_hex):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color_hex)


def vline(img, x, y1, y2, color_hex):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color_hex)


def fill_rect(img, x1, y1, x2, y2, color_hex):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=hex_to_rgba(color_hex))


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_copper_basin_bass():
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    cop = PALETTE["orange"]
    stl = PALETTE["steel"]
    dw = PALETTE["darkwood"]
    wd = PALETTE["wood"]
    ced = PALETTE["cedar"]
    crm = PALETTE["cream"]
    shd = PALETTE["asphalt"]

    # 1. Ground contact shadows (opaque dark ramp pixels)
    hline(img, 4, 12, 45, shd[1])
    hline(img, 5, 11, 46, shd[1])
    hline(img, 5, 11, 45, shd[0])
    hline(img, 19, 27, 45, shd[1])
    hline(img, 20, 26, 46, shd[1])
    hline(img, 20, 26, 45, shd[0])
    hline(img, 12, 19, 44, shd[1])
    hline(img, 13, 18, 45, shd[1])
    hline(img, 14, 17, 45, shd[0])

    # 2. Broad copper washbasin body - receding 3/4 top tub barrel (y=11..25)
    top_spans = {
        11: (10, 21),
        12: (7, 24),
        13: (5, 26),
        14: (4, 27),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (3, 28),
        24: (3, 28),
    }
    for y, (x1, x2) in top_spans.items():
        for x in range(x1, x2 + 1):
            if y == 11 or x == x1 or x == x2:
                px(img, x, y, cop[0])
            elif y == 12 and (x <= 9 or x >= 22):
                px(img, x, y, cop[0])
            elif y == 13 and (x == 6 or x == 25):
                px(img, x, y, cop[0])
            else:
                if x <= 12:
                    c = cop[4] if y >= 13 else cop[3]
                elif x <= 19:
                    c = cop[3]
                elif x <= 24:
                    c = cop[2]
                else:
                    c = cop[1]
                px(img, x, y, c)

    # Top-left bright specular shine & hammered copper facets on 3/4 top plane
    hline(img, 7, 12, 13, cop[5])
    hline(img, 6, 13, 14, cop[5])
    hline(img, 5, 11, 16, cop[5])
    px(img, 9, 17, cop[5])
    px(img, 14, 15, cop[4])
    px(img, 17, 14, cop[4])
    px(img, 21, 16, cop[3])

    # Curved riveted copper hoop seam across the 3/4 top wall
    for x in range(4, 28):
        hy = 15 if (8 <= x <= 23) else 16
        if 4 < x < 27:
            px(img, x, hy, cop[2] if x < 21 else cop[1])
    for rx in (6, 10, 21, 25):
        ry = 14 if (8 <= rx <= 23) else 15
        px(img, rx, ry, cop[5] if rx < 16 else cop[4])

    # 3. Forged iron washbasin side handles (left x=1..3, right x=28..30)
    # Left handle
    fill_rect(img, 1, 24, 2, 29, stl[0])
    vline(img, 1, 25, 28, stl[3])
    px(img, 1, 24, stl[4])
    px(img, 2, 24, stl[5])
    px(img, 2, 28, stl[2])
    erase_px(img, 2, 26)
    erase_px(img, 2, 27)
    vline(img, 2, 25, 25, stl[0])
    # Right handle
    fill_rect(img, 29, 24, 30, 29, stl[0])
    vline(img, 30, 25, 28, stl[2])
    px(img, 29, 24, stl[3])
    px(img, 30, 24, stl[3])
    px(img, 29, 28, stl[1])
    erase_px(img, 29, 26)
    erase_px(img, 29, 27)
    vline(img, 29, 25, 25, stl[0])

    # 4. Washbasin rolled front copper rim & bright hammered front face (y=19..41)
    front_spans = {
        19: (9, 22),
        20: (6, 25),
        21: (5, 26),
        22: (4, 27),
        23: (4, 27),
        24: (3, 28),
        25: (3, 28),
        26: (3, 28),
        27: (3, 28),
        28: (3, 28),
        29: (3, 28),
        30: (3, 28),
        31: (3, 28),
        32: (3, 28),
        33: (3, 28),
        34: (3, 28),
        35: (4, 27),
        36: (4, 27),
        37: (5, 26),
        38: (6, 25),
        39: (8, 23),
        40: (10, 21),
        41: (12, 19),
    }

    # Crease line just behind the rolled front lip on the top wall
    hline(img, 9, 22, 18, cop[1])
    hline(img, 6, 8, 19, cop[1])
    hline(img, 23, 25, 19, cop[1])
    px(img, 5, 20, cop[1])
    px(img, 26, 20, cop[1])

    cx, cy = 15.5, 30.0
    for y, (x1, x2) in front_spans.items():
        for x in range(x1, x2 + 1):
            is_outer = (
                x == x1
                or x == x2
                or y in (19, 41)
                or (y - 1 in front_spans and (x < front_spans[y - 1][0] or x > front_spans[y - 1][1]))
                or (y + 1 in front_spans and (x < front_spans[y + 1][0] or x > front_spans[y + 1][1]))
            )
            dx = (x - cx) / 12.5
            dy = (y - cy) / 11.0
            dist = math.sqrt(dx * dx + dy * dy)

            if is_outer:
                # Upper lip joins copper top plane; outer sides/bottom get dark copper outline
                if y <= 21 and 5 <= x <= 26:
                    px(img, x, y, cop[5] if x <= 17 else cop[3])
                else:
                    px(img, x, y, cop[0])
            elif dist >= 0.84:
                # Rolled copper rim molding
                light = -dx * 0.7 - dy * 0.7
                if light > 0.25:
                    px(img, x, y, cop[5])
                elif light > -0.15:
                    px(img, x, y, cop[4])
                elif light > -0.5:
                    px(img, x, y, cop[2])
                else:
                    px(img, x, y, cop[1])
            elif dist >= 0.73:
                # Recessed inner dish rim step (undercut top-left, lit bottom-right)
                light = -dx * 0.7 - dy * 0.7
                if light > 0.1:
                    px(img, x, y, cop[2])
                elif light < -0.25:
                    px(img, x, y, cop[4])
                else:
                    px(img, x, y, cop[3])
            else:
                # Bright hammered copper soundboard face
                val = -dx * 0.65 - dy * 0.55
                if val > 0.32:
                    px(img, x, y, cop[5])
                elif val > -0.22:
                    px(img, x, y, cop[4])
                elif val > -0.62:
                    px(img, x, y, cop[3])
                else:
                    px(img, x, y, cop[2])

    # Subtle hammered copper dimples on the bright face
    for hx, hy, hc in [
        (8, 25, cop[5]), (10, 24, cop[5]), (7, 29, cop[5]), (11, 32, cop[4]),
        (20, 25, cop[4]), (23, 29, cop[3]), (19, 35, cop[2]), (9, 35, cop[3]),
    ]:
        px(img, hx, hy, hc)

    # Side iron handle mounting brackets on outer rim
    vline(img, 3, 24, 28, stl[0])
    vline(img, 4, 25, 27, stl[3])
    vline(img, 28, 24, 28, stl[0])
    vline(img, 27, 25, 27, stl[2])

    # Two dwarven soundhole slots flanking center on bright copper face
    for sx in (9, 21):
        vline(img, sx, 27, 32, cop[0])
        vline(img, sx + 1, 28, 33, cop[0])
        px(img, sx - 1, 27, cop[1])
        px(img, sx + 2, 33, cop[5] if sx == 9 else cop[4])
        vline(img, sx + 2, 29, 32, cop[5] if sx == 9 else cop[4])

    # 5. Two square iron feet below (3/4 top-down block feet: left x=5..11, right x=20..26)
    for fx, is_left in [(5, True), (20, False)]:
        # Iron bracket gripping basin bottom
        fill_rect(img, fx + 1, 38, fx + 5, 39, stl[0])
        hline(img, fx + 2, fx + 4, 38, stl[3] if is_left else stl[2])
        # Square block foot (y=39..44)
        fill_rect(img, fx, 39, fx + 6, 44, stl[0])
        # Visible square 3/4 top plane (y=40..41)
        for ty in (40, 41):
            for tx in range(fx + 1, fx + 6):
                c = stl[5] if (is_left and tx <= fx + 2 and ty == 40) else (stl[4] if tx <= fx + 3 else stl[3])
                px(img, tx, ty, c)
        # Front square vertical face (y=42..43)
        for fy in (42, 43):
            for tx in range(fx + 1, fx + 6):
                if is_left:
                    c = stl[3] if tx <= fx + 2 else (stl[2] if tx <= fx + 4 else stl[1])
                else:
                    c = stl[2] if tx <= fx + 3 else stl[1]
                px(img, tx, fy, c)

    # 6. Tuning pegs, pegbox, neck & dark fingerboard crossing the bright face
    # Four copper tuning pegs
    for py in (3, 6):
        # Left peg
        hline(img, 10, 12, py, cop[4])
        px(img, 10, py, cop[5])
        hline(img, 10, 12, py + 1, cop[0])
        px(img, 11, py + 1, cop[2])
        # Right peg
        hline(img, 19, 21, py, cop[3])
        px(img, 21, py, cop[4])
        hline(img, 19, 21, py + 1, cop[0])
        px(img, 20, py + 1, cop[1])

    # Pegbox / dwarven block scroll (x=13..18, y=1..8)
    fill_rect(img, 13, 1, 18, 8, dw[0])
    # 3/4 top plane of peghead (y=2..3)
    hline(img, 14, 17, 2, dw[5])
    hline(img, 14, 17, 3, dw[4])
    # Front pegbox chamber (y=4..8)
    for y in range(4, 9):
        px(img, 14, y, dw[3])
        px(img, 15, y, dw[1])
        px(img, 16, y, dw[1])
        px(img, 17, y, dw[2])

    # Bone/cream nut (y=9)
    px(img, 13, 9, dw[0])
    hline(img, 14, 17, 9, crm[4])
    px(img, 14, 9, crm[5])
    px(img, 18, 9, dw[0])

    # Drop shadow of fingerboard onto bright copper face
    vline(img, 20, 21, 31, cop[2])
    hline(img, 13, 19, 31, cop[1])

    # Dark fingerboard crossing top rim and bright face (y=10..30)
    for y in range(10, 31):
        x1, x2 = (13, 18) if y < 19 else (12, 19)
        px(img, x1, y, dw[0])
        px(img, x2, y, dw[0])
        if y == 30:
            hline(img, x1, x2, y, dw[0])
            continue
        for x in range(x1 + 1, x2):
            if x == x1 + 1:
                px(img, x, y, dw[3] if y < 25 else dw[2])
            elif x == x2 - 1:
                px(img, x, y, dw[1])
            else:
                px(img, x, y, dw[2] if (x + y) % 5 != 0 else dw[1])

    # Step highlight on fingerboard where it crosses forward over the basin lip
    hline(img, 14, 17, 11, dw[3])
    px(img, 14, 11, dw[4])
    px(img, 13, 19, dw[4])

    # 7. Carved wood bridge (x=12..19, y=34..35)
    hline(img, 12, 19, 36, cop[1])
    fill_rect(img, 12, 34, 19, 35, wd[0])
    hline(img, 13, 18, 34, ced[5])
    px(img, 17, 34, ced[4])
    px(img, 18, 34, ced[3])
    hline(img, 13, 18, 35, wd[4])
    px(img, 15, 35, cop[2])
    px(img, 16, 35, cop[2])

    # 8. Forged iron tailpiece & endpin (x=14..17, y=37..44)
    fill_rect(img, 14, 37, 17, 41, stl[0])
    hline(img, 15, 16, 37, stl[4])
    px(img, 15, 38, stl[3])
    px(img, 16, 38, stl[2])
    px(img, 15, 39, stl[3])
    px(img, 16, 39, stl[1])
    px(img, 15, 40, stl[2])
    px(img, 16, 40, stl[1])
    fill_rect(img, 15, 42, 16, 44, stl[0])
    px(img, 15, 42, stl[3])
    px(img, 15, 43, stl[2])

    # 9. Upright bass strings (two crisp outer-lane strings preserving dark fingerboard read)
    for y in range(10, 30):
        c_left = dw[5] if y % 2 == 0 else crm[2]
        c_right = dw[4] if y % 2 == 0 else crm[1]
        px(img, 14, y, c_left)
        px(img, 17, y, c_right)
    for y in range(30, 37):
        if y == 30:
            px(img, 14, y, crm[3])
            px(img, 17, y, crm[2])
        elif y != 34:
            px(img, 14, y, crm[5])
            px(img, 17, y, crm[4])

    return img


def draw_stepped_beard_bench():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    grn = PALETTE["ibushi"]
    oak = PALETTE["wood"]
    cop = PALETTE["orange"]
    shd = PALETTE["asphalt"]
    rng = random.Random(101)

    # 1. Ground contact shadows (opaque dark ramp shades)
    hline(img, 3, 15, 29, shd[0])
    hline(img, 4, 14, 30, shd[1])
    px(img, 3, 29, shd[1])
    px(img, 15, 29, shd[1])

    hline(img, 32, 44, 29, shd[0])
    hline(img, 33, 43, 30, shd[1])
    px(img, 32, 29, shd[1])
    px(img, 44, 29, shd[1])

    hline(img, 16, 31, 29, shd[1])

    # 2. Low granite bench - stepped pedestal legs & recessed under-arch (y=25..28)
    # Center recessed arch
    fill_rect(img, 15, 25, 32, 26, grn[0])
    hline(img, 16, 31, 25, grn[1])

    # Left stepped granite leg
    fill_rect(img, 3, 25, 15, 26, grn[0])
    fill_rect(img, 4, 27, 14, 28, grn[0])
    for x in range(4, 15):
        px(img, x, 25, grn[4] if x < 10 else (grn[3] if x < 13 else grn[2]))
    for x in range(5, 14):
        px(img, x, 26, grn[3] if x < 10 else grn[2])
        px(img, x, 27, grn[4] if x < 9 else (grn[3] if x < 12 else grn[2]))

    # Right stepped granite leg
    fill_rect(img, 32, 25, 44, 26, grn[0])
    fill_rect(img, 33, 27, 43, 28, grn[0])
    for x in range(33, 44):
        px(img, x, 25, grn[3] if x < 38 else (grn[2] if x < 42 else grn[1]))
    for x in range(34, 43):
        px(img, x, 26, grn[2] if x < 39 else grn[1])
        px(img, x, 27, grn[3] if x < 38 else (grn[2] if x < 41 else grn[1]))

    # 3. Broad granite seat - 3/4 top plane (y=13..21) & chiseled front slab face (y=22..24)
    # Stepped back corners at y=13..14, full 44px broad width x=2..45 at y=15..24
    fill_rect(img, 4, 13, 43, 14, grn[0])
    fill_rect(img, 2, 15, 45, 24, grn[0])

    # Fill 3/4 top surface of granite seat (y=14..21)
    for y in range(14, 22):
        x1, x2 = (5, 42) if y == 14 else (3, 44)
        for x in range(x1, x2 + 1):
            base = grn[6] if (x + y < 44) else grn[5]
            r = rng.randint(0, 9)
            if r == 0:
                c = grn[7] if x < 34 else grn[6]
            elif r == 1:
                c = grn[4]
            else:
                c = base
            px(img, x, y, c)

    # Inset stone border groove & masonry slab joints on seat top
    hline(img, 5, 42, 20, grn[5])
    vline(img, 17, 14, 21, grn[4])
    vline(img, 30, 14, 21, grn[4])

    # Chiseled front bevel highlight (y=22) & front granite thickness (y=23..24)
    for x in range(3, 45):
        if x in (17, 30):
            px(img, x, 22, grn[3])
            px(img, x, 23, grn[1])
            px(img, x, 24, grn[1])
        else:
            px(img, x, 22, grn[7] if x < 24 else (grn[6] if x < 38 else grn[5]))
            c23 = grn[4] if x < 22 else (grn[3] if x < 37 else grn[2])
            c24 = grn[3] if x < 20 else (grn[2] if x < 36 else grn[1])
            if (x * 7) % 11 == 0:
                c23 = grn[5] if x < 28 else grn[4]
            px(img, x, 23, c23)
            px(img, x, 24, c24)
    hline(img, 2, 45, 25, grn[0])
    for x in range(4, 15):
        px(img, x, 25, grn[3] if x < 10 else grn[2])
    for x in range(33, 44):
        px(img, x, 25, grn[2] if x < 39 else grn[1])

    # 4. Stepped granite backrest end-pillars flanking the three braids (left x=3..6, right x=41..44)
    # Left outer step (x=3..4, y=7..15) & inner higher step (x=5..6, y=5..15)
    fill_rect(img, 3, 7, 4, 15, grn[0])
    px(img, 4, 8, grn[7])
    vline(img, 4, 9, 14, grn[5])
    fill_rect(img, 5, 5, 6, 15, grn[0])
    px(img, 5, 6, grn[7])
    px(img, 6, 6, grn[6])
    vline(img, 5, 7, 14, grn[5])
    vline(img, 6, 7, 14, grn[4])
    hline(img, 4, 6, 15, grn[3])

    # Right inner higher step (x=41..42, y=5..15) & outer step (x=43..44, y=7..15)
    fill_rect(img, 41, 5, 42, 15, grn[0])
    px(img, 41, 6, grn[6])
    px(img, 42, 6, grn[5])
    vline(img, 41, 7, 14, grn[4])
    vline(img, 42, 7, 14, grn[3])
    fill_rect(img, 43, 7, 44, 15, grn[0])
    px(img, 43, 8, grn[5])
    vline(img, 43, 9, 14, grn[3])
    hline(img, 41, 43, 15, grn[2])

    # 5. Stepped carved oak backrest crest & three thick 10px-wide oak braids
    # Stepped top oak yoke connecting the three braids at the top (3/4 top planes clearly lit)
    # Left crest step (x=7..17, y=3..6)
    fill_rect(img, 7, 3, 17, 6, oak[0])
    hline(img, 8, 16, 4, oak[6])
    hline(img, 8, 16, 5, oak[5])
    px(img, 16, 5, oak[4])

    # Right crest step (x=30..40, y=3..6)
    fill_rect(img, 30, 3, 40, 6, oak[0])
    hline(img, 31, 39, 4, oak[5])
    px(img, 31, 4, oak[6])
    hline(img, 31, 39, 5, oak[4])
    px(img, 39, 5, oak[3])

    # Center higher crest step (x=18..29, y=1..5)
    fill_rect(img, 18, 1, 29, 5, oak[0])
    hline(img, 19, 28, 2, oak[6])
    hline(img, 19, 28, 3, oak[5])
    px(img, 28, 3, oak[4])
    hline(img, 19, 28, 4, oak[3])

    # Helper to draw one thick 10px-wide carved oak braid with copper-bound blunt end
    braid_rows = [
        # Row 0: plump left-over-right lobe (10px)
        [0, 6, 6, 5, 3, 0, 4, 5, 3, 0],
        # Row 1: diagonal sweep right (10px)
        [0, 4, 5, 5, 4, 2, 0, 3, 2, 0],
        # Row 2: pinched braid waist crossover (8px indented!)
        [None, 0, 1, 0, 5, 6, 5, 3, 0, None],
        # Row 3: plump right-over-left lobe (10px)
        [0, 5, 4, 2, 0, 5, 5, 4, 2, 0],
        # Row 4: diagonal sweep left (10px)
        [0, 3, 2, 0, 4, 5, 4, 3, 1, 0],
        # Row 5: pinched braid waist crossover (8px indented!)
        [None, 0, 5, 6, 5, 3, 0, 1, 0, None],
    ]

    braid_specs = [
        (7, 6, 0),    # Left thick braid: x=7..16, starts y=6
        (19, 4, 3),   # Center thick braid: x=19..28, starts y=4
        (31, 6, 0),   # Right thick braid: x=31..40, starts y=6
    ]

    for bx, y_start, phase in braid_specs:
        is_right = (bx >= 31)
        # Carved interlocking oak plait down to y=13
        for y in range(y_start, 14):
            pattern = braid_rows[(y - y_start + phase) % len(braid_rows)]
            for dx, shade_idx in enumerate(pattern):
                if shade_idx is None:
                    continue
                idx = shade_idx
                if is_right and idx >= 3:
                    idx -= 1
                px(img, bx + dx, y, oak[idx])

        # Copper-bound ferrule cuff (y=14..16, 10px wide)
        for dx in range(10):
            if dx in (0, 9):
                px(img, bx + dx, 14, cop[0])
                px(img, bx + dx, 15, cop[0])
                px(img, bx + dx, 16, cop[0])
            else:
                # Top bevel of copper binding
                c14 = cop[5] if dx <= 3 else (cop[4] if dx <= 6 else cop[3])
                # Mid copper band with central rivet
                if dx in (4, 5):
                    c15 = cop[5] if dx == 4 else cop[2]
                else:
                    c15 = cop[4] if dx <= 3 else (cop[3] if dx <= 6 else cop[2])
                # Lower shaded copper rim
                c16 = cop[2] if dx <= 4 else cop[1]
                if is_right and c14 == cop[5] and dx > 2:
                    c14 = cop[4]
                px(img, bx + dx, 14, c14)
                px(img, bx + dx, 15, c15)
                px(img, bx + dx, 16, c16)

        # Blunt squared oak braid tip (y=17..18, resting 1px above broad granite seat)
        px(img, bx + 1, 17, oak[0])
        px(img, bx + 8, 17, oak[0])
        tip_shades = [5, 3, 5, 2, 4, 2] if not is_right else [4, 2, 4, 2, 3, 1]
        for i, s in enumerate(tip_shades):
            px(img, bx + 2 + i, 17, oak[s])
        hline(img, bx + 1, bx + 8, 18, oak[0])

        # Hover contact shadow on the broad granite seat directly below the blunt braid end (y=19)
        hline(img, bx + 1, bx + 8, 19, grn[1])
        px(img, bx, 19, grn[3])
        px(img, bx + 9, 19, grn[3])

    return img


def draw_hammerhead_towel_roller():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cop = PALETTE["orange"]
    stl = PALETTE["steel"]
    crm = PALETTE["cream"]
    shd = PALETTE["asphalt"]

    # 1. Ground contact shadow under broad copper foot (opaque dark ramp pixels)
    hline(img, 3, 28, 29, shd[0])
    px(img, 3, 29, shd[1])
    px(img, 28, 29, shd[1])
    hline(img, 5, 26, 30, shd[1])

    # 2. Broad copper foot (x=3..28, y=20..28)
    # 3/4 top plane of copper plinth (y=20..24)
    hline(img, 4, 27, 20, cop[0])
    fill_rect(img, 3, 21, 28, 28, cop[0])
    for y in range(21, 25):
        for x in range(4, 28):
            if x <= 10:
                c = cop[5] if (y == 21 or (y == 24 and x <= 8)) else cop[4]
            elif x <= 21:
                c = cop[4] if y <= 22 else cop[3]
            elif x <= 25:
                c = cop[3]
            else:
                c = cop[2]
            px(img, x, y, c)

    # Copper corner rivets on foot top plane
    px(img, 5, 22, cop[5])
    px(img, 6, 22, cop[2])
    px(img, 26, 22, cop[4])
    px(img, 26, 23, cop[1])

    # Front beveled face of broad copper foot (y=25..27, bottom outline y=28)
    for x in range(4, 28):
        px(img, x, 25, cop[5] if x <= 9 else (cop[4] if x <= 21 else cop[3]))
        px(img, x, 26, cop[3] if x <= 9 else (cop[2] if x <= 22 else cop[1]))
        px(img, x, 27, cop[2] if x <= 8 else cop[1])
    # Stepped plinth corner lugs
    vline(img, 3, 25, 28, cop[0])
    vline(img, 28, 25, 28, cop[0])
    hline(img, 3, 28, 28, cop[0])

    # 3. Two hammer-shaped iron cheeks (left x=1..8, right x=23..30)
    def draw_hammer_cheek(hx, sx, is_left):
        # Vertical iron shaft/handle anchored onto broad copper foot (y=12..23)
        # Base mounting collar on copper foot (y=22..23)
        fx1 = sx if is_left else sx - 1
        fx2 = sx + 4 if is_left else sx + 3
        fill_rect(img, fx1, 22, fx2, 23, stl[0])
        hline(img, fx1 + 1, fx2 - 1, 22, stl[4] if is_left else stl[3])

        # Vertical iron handle column (width 4: sx..sx+3, y=12..22)
        fill_rect(img, sx, 12, sx + 3, 22, stl[0])
        for y in range(12, 23):
            px(img, sx + 1, y, stl[4] if is_left else stl[3])
            px(img, sx + 2, y, stl[2] if is_left else stl[1])

        # Heavy forged dwarven warhammer head atop handle (width 8: hx..hx+7, y=3..12)
        # Flared outer striking block (dx=0..2) & flared inner block (dx=5..7), pinched waist (dx=3..4)
        for dx in range(8):
            is_waist = dx in (3, 4)
            y_top = 4 if is_waist else 3
            y_bot = 11 if is_waist else 12
            vline(img, hx + dx, y_top, y_bot, stl[0])

        # 3/4 Top plane of hammerhead (y=4..7 on polls, y=5..7 on waist)
        for dx in range(1, 7):
            is_waist = dx in (3, 4)
            for y in range(5 if is_waist else 4, 8):
                if is_left:
                    c = stl[6] if (dx <= 2 and y in (4, 7)) else (stl[5] if dx <= 4 else stl[4])
                else:
                    c = stl[5] if (dx <= 2 and y in (4, 7)) else (stl[4] if dx <= 4 else stl[3])
                px(img, hx + dx, y, c)

        # Forged copper/iron hammer-eye rivet centered on top plane
        px(img, hx + 3, 5, cop[4] if is_left else cop[3])
        px(img, hx + 4, 5, stl[1])

        # Front vertical striking & side faces of hammerhead (y=8..11 on polls, y=8..10 on waist)
        for dx in range(1, 7):
            is_waist = dx in (3, 4)
            y_max = 10 if is_waist else 11
            for y in range(8, y_max + 1):
                if is_waist:
                    c = stl[2] if (dx == 3 and is_left) else stl[1]
                elif dx <= 2:
                    c = stl[4] if (is_left and y == 8) else (stl[3] if is_left else stl[2])
                else:
                    c = stl[3] if y == 8 else (stl[2] if is_left else stl[1])
                px(img, hx + dx, y, c)

        # Outer chamfer highlight on outer poll
        if is_left:
            vline(img, hx + 1, 4, 7, stl[5])
            px(img, hx + 1, 7, stl[6])
        else:
            vline(img, hx + 6, 8, 11, stl[1])

    draw_hammer_cheek(hx=1, sx=3, is_left=True)
    draw_hammer_cheek(hx=23, sx=25, is_left=False)

    # 4. Loose square end of cream towel falling vertically & draping over broad copper foot
    # Drawn before the upper roll overhang so the roll casts a crisp cylinder crease over it
    # Width 12px: x=10..21 (leaves 7px of gleaming copper foot visible on both left and right!)
    fill_rect(img, 10, 12, 21, 26, crm[0])

    # Vertical hanging section (y=13..19)
    for y in range(13, 20):
        for x in range(11, 21):
            if y == 13:
                c = crm[2] if x < 18 else crm[1]
            else:
                if x in (12, 13):
                    c = crm[5]
                elif x in (11, 14, 17):
                    c = crm[4]
                elif x in (15, 16, 18):
                    c = crm[3]
                else:
                    c = crm[2]
            px(img, x, y, c)

    # Forward bend onto the 3/4 top plane of the broad copper foot (y=20..23, catches top light!)
    hline(img, 11, 20, 20, crm[3])
    px(img, 12, 20, crm[4])
    px(img, 13, 20, crm[4])
    for y in range(21, 24):
        for x in range(11, 21):
            if x <= 15:
                c = crm[6] if (y == 22 and x in (12, 13, 14)) else crm[5]
            elif x <= 18:
                c = crm[5] if y == 21 else crm[4]
            else:
                c = crm[3]
            px(img, x, y, c)

    # Dwarven woven decorative border stripe near the square hem (y=24) & square bottom edge (y=25..26)
    for x in range(11, 21):
        px(img, x, 24, cop[3] if x % 2 == 1 else crm[2])
        px(img, x, 25, crm[5] if x <= 16 else crm[4])
    hline(img, 10, 21, 26, crm[0])

    # Cast shadow of square towel hem onto front face of broad copper foot (y=27)
    hline(img, 10, 21, 27, cop[0])
    hline(img, 11, 20, 27, cop[1])

    # 5. Thick horizontal cream towel roll sitting between the two hammerheads (x=9..22, y=3..12)
    fill_rect(img, 9, 3, 22, 12, crm[0])
    row_shades = {
        4: (4, 4, 3),
        5: (6, 6, 5),
        6: (6, 6, 5),
        7: (5, 5, 4),
        8: (5, 4, 4),
        9: (4, 4, 3),
        10: (3, 3, 2),
        11: (2, 2, 1),
    }
    for y, (s_left, s_mid, s_right) in row_shades.items():
        for x in range(10, 22):
            if x == 10:
                s = max(1, s_left - 1)
            elif x <= 16:
                s = s_left
            elif x <= 19:
                s = s_mid
            elif x == 20:
                s = s_right
            else:
                s = max(1, s_right - 1)
            px(img, x, y, crm[s])

    # Subtle woven terry-cloth texture dots on the thick towel cylinder
    for tx, ty, tc in [
        (12, 5, crm[5]), (15, 6, crm[5]), (18, 5, crm[5]),
        (11, 7, crm[6]), (14, 8, crm[4]), (17, 7, crm[4]), (19, 9, crm[2]),
    ]:
        px(img, tx, ty, tc)

    # Rolled end-crease details where towel roll meets the iron hammerheads (x=9 and x=22)
    vline(img, 9, 5, 10, crm[1])
    px(img, 9, 6, crm[2])
    px(img, 9, 7, crm[2])
    vline(img, 22, 5, 10, crm[0])
    px(img, 21, 11, crm[1])

    # Soft overhang crease under the plump roll (y=12)
    hline(img, 9, 22, 12, crm[0])
    hline(img, 11, 19, 12, crm[1])

    return img


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-copper-basin-bass", 32, 48, draw_copper_basin_bass),
        ("fa-dwarf-stepped-beard-bench", 48, 32, draw_stepped_beard_bench),
        ("fa-dwarf-hammerhead-towel-roller", 32, 32, draw_hammerhead_towel_roller),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()