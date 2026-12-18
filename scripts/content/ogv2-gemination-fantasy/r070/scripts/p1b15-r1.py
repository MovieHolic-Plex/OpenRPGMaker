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
VALID_RGBS = {
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}
CLEAR = (0, 0, 0, 0)


def put(img, x, y, color):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img, x0, x1, y, color):
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img, x, y0, y1, color):
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def rect(img, x0, y0, x1, y1, color):
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"{sprite_id}: invalid RGB {(r, g, b)} at ({x}, {y})")


def draw_pancake_footstool():
    """
    fa-tavern-pancake-footstool (32x16):
    Three thick golden cushions form an uneven pancake stack on a dark oak footstool,
    with a square yellow patch raised on the upper cushion.
    """
    img = Image.new("RGBA", (32, 16), CLEAR)
    dw = PAL["darkwood"]
    or_ = PAL["orange"]
    yl = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft floor contact shadow (opaque dark ramp shades)
    hline(img, 3, 28, 15, pav[0])
    hline(img, 5, 9, 15, ink[0])
    hline(img, 22, 26, 15, ink[0])
    hline(img, 9, 22, 14, ink[0])
    put(img, 2, 14, pav[0])
    put(img, 29, 14, pav[0])

    # 2. Dark oak footstool base (3/4 platform rim, scalloped apron, 2 front & 2 recessed back legs)
    rect(img, 9, 12, 11, 13, dw[1])
    vline(img, 11, 12, 13, dw[0])
    hline(img, 9, 11, 14, dw[0])
    rect(img, 20, 12, 22, 13, dw[1])
    vline(img, 20, 12, 13, dw[0])
    hline(img, 20, 22, 14, dw[0])

    # Oak stool top rim corners visible around the bottom cushion (3/4 plane)
    hline(img, 3, 5, 9, dw[0])
    hline(img, 26, 28, 9, dw[0])
    hline(img, 2, 29, 10, dw[0])
    hline(img, 3, 6, 10, dw[5])
    hline(img, 25, 28, 10, dw[3])

    # Front oak apron rail (y=11..12)
    hline(img, 2, 29, 11, dw[0])
    hline(img, 3, 11, 11, dw[4])
    hline(img, 12, 21, 11, dw[3])
    hline(img, 22, 28, 11, dw[2])
    put(img, 5, 11, dw[5])
    put(img, 26, 11, dw[4])

    hline(img, 2, 29, 12, dw[0])
    hline(img, 3, 8, 12, dw[3])
    hline(img, 9, 22, 12, dw[0])
    hline(img, 23, 28, 12, dw[2])

    # Front-left thick oak leg (x=3..8, y=12..14)
    for y in (12, 13):
        put(img, 3, y, dw[0])
        put(img, 4, y, dw[5] if y == 12 else dw[4])
        put(img, 5, y, dw[4])
        put(img, 6, y, dw[3])
        put(img, 7, y, dw[2])
        put(img, 8, y, dw[0])
    hline(img, 3, 8, 14, dw[0])
    hline(img, 4, 6, 14, dw[2])
    put(img, 7, 14, dw[1])

    # Front-right thick oak leg (x=23..28, y=12..14)
    for y in (12, 13):
        put(img, 23, y, dw[0])
        put(img, 24, y, dw[3])
        put(img, 25, y, dw[2])
        put(img, 26, y, dw[2])
        put(img, 27, y, dw[1])
        put(img, 28, y, dw[0])
    hline(img, 23, 28, 14, dw[0])
    hline(img, 24, 26, 14, dw[1])

    # 3. Bottom golden pancake cushion (Cushion 1: shifted LEFT, x=4..26, y=7..11)
    hline(img, 5, 7, 7, or_[0])
    put(img, 4, 8, or_[0])
    hline(img, 5, 7, 8, or_[5])
    for y, (xl, xr) in ((9, (4, 26)), (10, (4, 26))):
        put(img, xl, y, or_[0])
        put(img, xr, y, or_[0])
        for x in range(xl + 1, xr):
            if y == 9:
                if x <= 7:
                    c = or_[5]
                elif x <= 14:
                    c = or_[3]
                elif x <= 21:
                    c = or_[2]
                else:
                    c = or_[1]
            else:
                if x <= 9:
                    c = or_[4]
                elif x <= 18:
                    c = or_[3]
                elif x <= 23:
                    c = or_[2]
                else:
                    c = or_[1]
            put(img, x, y, c)
    put(img, 11, 10, or_[4])
    put(img, 16, 10, or_[2])
    put(img, 25, 9, or_[2])
    hline(img, 5, 25, 11, or_[0])

    # 4. Middle golden pancake cushion (Cushion 2: shifted RIGHT, x=7..28, y=5..8)
    hline(img, 25, 27, 5, or_[0])
    put(img, 28, 6, or_[0])
    hline(img, 25, 27, 6, or_[4])
    put(img, 7, 6, or_[0])
    for x in range(8, 25):
        put(img, x, 6, or_[3] if x < 17 else or_[2])
    put(img, 7, 7, or_[0])
    put(img, 28, 7, or_[0])
    for x in range(8, 28):
        if x <= 12:
            c = or_[5]
        elif x <= 19:
            c = or_[4]
        elif x <= 24:
            c = or_[3]
        else:
            c = or_[2]
        put(img, x, y=7, color=c) if False else put(img, x, 7, c)
    put(img, 14, 7, or_[5])
    put(img, 21, 7, or_[2])
    hline(img, 8, 27, 8, or_[0])
    put(img, 7, 8, or_[0])

    # 5. Upper golden pancake cushion (Cushion 3: shifted LEFT-CENTER, x=5..25, y=1..6)
    c3_spans = {
        1: (9, 21),
        2: (7, 23),
        3: (5, 25),
        4: (5, 25),
        5: (5, 25),
        6: (7, 23),
    }
    for y, (xl, xr) in c3_spans.items():
        if y in (1, 6):
            hline(img, xl, xr, y, or_[0])
            continue
        put(img, xl, y, or_[0])
        put(img, xr, y, or_[0])
        for x in range(xl + 1, xr):
            if y == 2:
                if x in (xl + 1, xr - 1):
                    c = or_[0]
                elif x <= 14:
                    c = or_[4]
                else:
                    c = or_[3]
            elif y == 3:
                if x <= 10:
                    c = or_[5]
                elif x <= 18:
                    c = or_[4]
                else:
                    c = or_[3]
            elif y == 4:
                if x <= 14:
                    c = or_[5]
                elif x <= 21:
                    c = or_[4]
                else:
                    c = or_[3]
            else:
                if x == 6 or x == 24:
                    c = or_[0]
                elif x <= 11:
                    c = or_[4]
                elif x <= 18:
                    c = or_[3]
                elif x <= 22:
                    c = or_[2]
                else:
                    c = or_[1]
            put(img, x, y, c)

    put(img, 9, 3, or_[4])
    put(img, 21, 3, or_[2])
    put(img, 10, 5, or_[3])

    # 6. Raised square yellow patch on upper cushion top plane (x=12..18, y=0..4)
    vline(img, 19, 2, 3, or_[2])
    hline(img, 14, 18, 4, or_[3])

    hline(img, 13, 17, 0, yl[0])
    for y in (1, 2, 3):
        put(img, 12, y, yl[0])
        put(img, 18, y, yl[0])
    hline(img, 13, 15, 1, yl[5])
    hline(img, 16, 17, 1, yl[4])
    hline(img, 13, 14, 2, yl[5])
    hline(img, 15, 17, 2, yl[4])
    hline(img, 13, 15, 3, yl[3])
    hline(img, 16, 17, 3, yl[2])
    hline(img, 13, 17, 4, yl[0])

    return img


def draw_cask_hoop_songstand():
    """
    fa-cask-hoop-songstand (32x48):
    A single broad iron barrel hoop stands upright in two oak feet,
    holding an open cream songbook in a wooden trough across its lower half.
    """
    img = Image.new("RGBA", (32, 48), CLEAR)
    st = PAL["steel"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    cr = PAL["cream"]
    rd = PAL["red"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft floor contact shadow under the two oak feet and elevated hoop belly
    for y in range(43, 47):
        for x in range(4, 28):
            in_left = ((x - 8.0) / 4.5) ** 2 + ((y - 44.5) / 2.0) ** 2 <= 1.0
            in_right = ((x - 23.0) / 4.5) ** 2 + ((y - 44.5) / 2.0) ** 2 <= 1.0
            in_mid = (10 <= x <= 21) and (43 <= y <= 45)
            if in_left or in_right or in_mid:
                core = (
                    ((x - 8.0) / 3.0) ** 2 + ((y - 44.3) / 1.3) ** 2 <= 1.0
                    or ((x - 23.0) / 3.0) ** 2 + ((y - 44.3) / 1.3) ** 2 <= 1.0
                    or (12 <= x <= 19 and y == 44)
                )
                put(img, x, y, ink[0] if core else pav[0])

    # 2. Back heels of the two notched oak feet (drawn behind the broad iron hoop)
    for fx0, fx1, is_left in ((5, 11, True), (20, 26, False)):
        hline(img, fx0 + 1, fx1 - 1, 33, wd[0])
        for y in (34, 35):
            put(img, fx0, y, wd[0])
            put(img, fx1, y, wd[0])
            for x in range(fx0 + 1, fx1):
                c = wd[5] if (is_left and x <= fx0 + 3) else (wd[4] if is_left else wd[3])
                put(img, x, y, c)
        for y in range(36, 39):
            put(img, fx0, y, wd[0])
            put(img, fx1, y, wd[0])
            for x in range(fx0 + 1, fx1):
                put(img, x, y, wd[3] if is_left else wd[2])

    # 3. Single broad iron barrel hoop in strict 3/4 top-down projection
    cx = 15.5
    cy_back = 17.5
    cy_front = 23.5
    rx_out, ry_out = 12.5, 15.0
    rx_in, ry_in = 10.0, 12.5
    steps = 48

    hoop_type = {}
    for y in range(0, 48):
        for x in range(0, 32):
            dx_o = ((x - cx) / rx_out) ** 2
            dx_i = ((x - cx) / rx_in) ** 2
            if dx_o > 1.0:
                continue
            t_max = -1.0
            for s in range(steps + 1):
                t = s / steps
                cy = cy_back + (cy_front - cy_back) * t
                do = dx_o + ((y - cy) / ry_out) ** 2
                di = dx_i + ((y - cy) / ry_in) ** 2
                if do <= 1.0 and di >= 1.0:
                    t_max = t
            if t_max >= 0.0:
                if t_max >= 0.999:
                    kind = "front"
                else:
                    cy_m = cy_back + (cy_front - cy_back) * t_max
                    kind = "outer" if y < cy_m else "inner"
                hoop_type[(x, y)] = (kind, t_max)

    for (x, y), (kind, t_max) in hoop_type.items():
        is_border = False
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in hoop_type:
                is_border = True
                break
        if is_border:
            put(img, x, y, st[0])
            continue

        if kind == "outer":
            if x <= 12 and y <= 10:
                c = st[6] if (8 <= x <= 11 and 4 <= y <= 6) else st[5]
            elif x <= 18 and y <= 11:
                c = st[4]
            elif x <= 7:
                c = st[4] if y < 18 else st[3]
            elif x <= 23 and y <= 12:
                c = st[3]
            else:
                c = st[2] if y < 18 else st[1]
            put(img, x, y, c)
        elif kind == "inner":
            if x >= 19 and y >= 28:
                c = st[3]
            elif x >= 14 and y >= 31:
                c = st[2]
            else:
                c = st[1]
            put(img, x, y, c)
        else:
            touches_outer = any(
                hoop_type.get((nx, ny), ("", 0))[0] == "outer"
                for nx, ny in ((x, y - 1), (x - 1, y))
            )
            if touches_outer and y <= 16:
                c = st[6] if x <= 15 else st[5]
            elif x <= 13 and y <= 24:
                c = st[4]
            elif x <= 18 and y <= 34:
                c = st[3]
            else:
                c = st[2] if y <= 36 else st[1]
            put(img, x, y, c)

    # Barrel hoop riveted lap-seam on the broad top strap & side rivets
    put(img, 19, 4, st[1])
    put(img, 19, 5, st[1])
    put(img, 19, 6, st[1])
    put(img, 19, 7, st[1])
    for rx, ry in ((17, 5), (17, 7), (10, 6), (23, 8), (5, 18), (26, 18)):
        if (rx, ry) in hoop_type:
            put(img, rx, ry, st[6])
            if (rx + 1, ry + 1) in hoop_type:
                put(img, rx + 1, ry + 1, st[1])

    # 4. Front toes of the two notched oak feet (locking the bottom of the hoop in place)
    for fx0, fx1, is_left in ((5, 11, True), (20, 26, False)):
        hline(img, fx0, fx1, 38, wd[0])
        for y in (39, 40):
            put(img, fx0, y, wd[0])
            put(img, fx1, y, wd[0])
            for x in range(fx0 + 1, fx1):
                if is_left:
                    c = wd[6] if (y == 39 and x <= fx0 + 2) else (wd[5] if x <= fx0 + 3 else wd[4])
                else:
                    c = wd[5] if (y == 39 and x <= fx0 + 2) else (wd[4] if x <= fx0 + 3 else wd[3])
                put(img, x, y, c)
        for y in range(41, 44):
            put(img, fx0, y, wd[0])
            put(img, fx1, y, wd[0])
            for x in range(fx0 + 1, fx1):
                if is_left:
                    c = wd[4] if x <= fx0 + 2 else (wd[3] if x <= fx0 + 4 else wd[2])
                else:
                    c = wd[3] if x <= fx0 + 2 else (wd[2] if x <= fx0 + 4 else wd[1])
                put(img, x, y, c)
        hline(img, fx0, fx1, 44, wd[0])

    # 5. Wooden trough clamped across the hoop's lower half (x=2..29, y=23..34)
    for sx0, sx1, is_left in ((2, 5, True), (26, 29, False)):
        hline(img, sx0, sx1, 23, wd[0])
        for y in range(24, 34):
            put(img, sx0, y, wd[0])
            put(img, sx1, y, wd[0])
            for x in range(sx0 + 1, sx1):
                if y <= 25:
                    c = cd[5] if is_left else cd[4]
                else:
                    c = wd[4] if is_left else wd[2]
                put(img, x, y, c)
        hline(img, sx0, sx1, 34, wd[0])

    rect(img, 4, 22, 27, 30, wd[2])
    hline(img, 4, 27, 22, wd[0])

    # 6. Open cream songbook resting in the wooden trough (3/4 top-facing spread, x=5..26, y=17..29)
    vline(img, 5, 18, 29, wd[0])
    vline(img, 26, 18, 29, wd[0])

    for x in range(6, 26):
        if x in (8, 9, 10, 11, 12, 13, 18, 19, 20, 21, 22, 23):
            y_top = 17
        else:
            y_top = 18
        put(img, x, y_top, cr[0])

        for y in range(y_top + 1, 30):
            if x in (15, 16):
                c = cr[2] if x == 15 else cr[1]
            elif x < 15:
                if x == 6:
                    c = cr[3]
                elif x <= 11 and y <= 23:
                    c = cr[6]
                elif x <= 13:
                    c = cr[5]
                else:
                    c = cr[4]
            else:
                if x == 25:
                    c = cr[2]
                elif x <= 20 and y <= 23:
                    c = cr[5]
                elif x <= 23:
                    c = cr[4]
                else:
                    c = cr[3]
            if y == 29:
                c = cr[2] if x < 16 else cr[1]
            put(img, x, y, c)

    # Musical staff lines & dark note-heads on both open cream pages
    for staff_y in (20, 23, 26):
        for x in range(8, 14):
            put(img, x, staff_y, cr[2])
        for x in range(18, 24):
            put(img, x, staff_y, cr[2])
    for nx, ny in (
        (9, 20), (11, 21), (13, 20),
        (8, 23), (10, 24), (12, 23),
        (9, 26), (12, 26),
        (19, 20), (21, 20), (22, 21),
        (18, 24), (20, 23), (23, 23),
        (19, 26), (22, 27),
    ):
        put(img, nx, ny, cr[0])

    # Wooden trough front lip / upturned ledge cradling the songbook (x=3..28, y=29..34)
    for x in range(7, 25):
        if (x, 35) in hoop_type:
            put(img, x, 35, st[0])

    hline(img, 3, 28, 29, wd[0])
    put(img, 3, 30, wd[0])
    put(img, 28, 30, wd[0])
    for x in range(4, 28):
        put(img, x, 30, cd[5] if x <= 14 else (cd[4] if x <= 21 else wd[5]))
    for y in range(31, 34):
        put(img, 3, y, wd[0])
        put(img, 28, y, wd[0])
        for x in range(4, 28):
            if x <= 11:
                c = wd[4]
            elif x <= 20:
                c = wd[3]
            else:
                c = wd[2]
            if y == 32 and x in (8, 9, 10, 18, 19, 20):
                c = wd[2] if x < 15 else wd[1]
            put(img, x, y, c)
    hline(img, 3, 28, 34, wd[0])

    # Iron mounting rivets clamping the wooden trough ends to the barrel hoop
    put(img, 4, 32, st[5])
    put(img, 5, 32, st[1])
    put(img, 26, 32, st[4])
    put(img, 27, 32, st[1])

    # Tavern red silk bookmark ribbon draping from the songbook spine over the trough lip
    put(img, 15, 28, rd[3])
    put(img, 16, 28, rd[1])
    put(img, 15, 29, rd[4])
    put(img, 16, 29, rd[2])
    put(img, 15, 30, rd[4])
    put(img, 16, 30, rd[2])
    put(img, 15, 31, rd[3])
    put(img, 16, 31, rd[1])
    put(img, 15, 32, rd[0])
    put(img, 16, 32, rd[0])

    return img


def draw_cider_apple_backrest():
    """
    fa-cider-apple-backrest (32x48):
    A carved apple core forms the tall back of a red tavern chair,
    with deep bites cut from both sides above a round seat and thick oak legs.
    """
    img = Image.new("RGBA", (32, 48), CLEAR)
    rd = PAL["red"]
    cr = PAL["cream"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft elliptical floor contact shadow beneath the chair and four legs (y=39..46)
    for y in range(39, 47):
        for x in range(4, 28):
            d = ((x - 15.5) / 11.8) ** 2 + ((y - 42.8) / 3.5) ** 2
            if d <= 1.0:
                put(img, x, y, ink[0] if d <= 0.58 else pav[0])

    # 2. Four thick oak legs & cross-stretchers (drawn beneath the round seat)
    for y in range(31, 40):
        put(img, 4, y, wd[0])
        put(img, 5, y, wd[3])
        put(img, 6, y, wd[2])
        put(img, 7, y, wd[0])
    hline(img, 4, 7, 40, wd[0])

    for y in range(31, 40):
        put(img, 24, y, wd[0])
        put(img, 25, y, wd[2])
        put(img, 26, y, wd[1])
        put(img, 27, y, wd[0])
    hline(img, 24, 27, 40, wd[0])

    # Side & center oak stretcher rungs connecting the four legs (y=37..41)
    for step, sx in enumerate((6, 7, 8)):
        sy = 37 + (1 if step >= 1 else 0)
        put(img, sx, sy, wd[0])
        put(img, sx, sy + 1, wd[4])
        put(img, sx, sy + 2, wd[0])
    for step, sx in enumerate((25, 24, 23)):
        sy = 37 + (1 if step >= 1 else 0)
        put(img, sx, sy, wd[0])
        put(img, sx, sy + 1, wd[2])
        put(img, sx, sy + 2, wd[0])

    hline(img, 12, 19, 39, wd[0])
    hline(img, 12, 15, 40, wd[5])
    hline(img, 16, 19, 40, wd[3])
    hline(img, 12, 19, 41, wd[0])

    # Foreground front-left thick oak leg (5px wide: x=8..12, y=34..45)
    for y in range(34, 45):
        put(img, 8, y, wd[0])
        put(img, 9, y, wd[6] if y <= 37 else wd[5])
        put(img, 10, y, wd[4])
        put(img, 11, y, wd[3] if y <= 40 else wd[2])
        put(img, 12, y, wd[0])
    put(img, 9, 38, wd[6])
    put(img, 10, 38, wd[5])
    put(img, 11, 38, wd[3])
    put(img, 10, 39, wd[2])
    hline(img, 8, 12, 45, wd[0])

    # Foreground front-right thick oak leg (5px wide: x=19..23, y=34..45)
    for y in range(34, 45):
        put(img, 19, y, wd[0])
        put(img, 20, y, wd[4])
        put(img, 21, y, wd[3])
        put(img, 22, y, wd[2] if y <= 39 else wd[1])
        put(img, 23, y, wd[0])
    put(img, 20, 38, wd[5])
    put(img, 21, 38, wd[4])
    put(img, 22, 38, wd[2])
    put(img, 21, 39, wd[1])
    hline(img, 19, 23, 45, wd[0])

    # 3. Round red tavern chair seat in strict 3/4 top-down view (x=4..27, y=22..35)
    seat_mask = {}
    for y in range(22, 36):
        for x in range(3, 29):
            d_top = ((x - 15.5) / 11.8) ** 2 + ((y - 27.3) / 5.2) ** 2
            if d_top <= 1.0:
                seat_mask[(x, y)] = ("top", d_top)
            else:
                for dy in (1, 2, 3):
                    d_up = ((x - 15.5) / 11.8) ** 2 + ((y - dy - 27.3) / 5.2) ** 2
                    if d_up <= 1.0:
                        seat_mask[(x, y)] = ("rim", d_up)
                        break

    for (x, y), (part, d_val) in seat_mask.items():
        is_edge = any(
            (nx, ny) not in seat_mask
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            put(img, x, y, rd[0])
            continue

        if part == "top":
            dish = ((x - 15.5) / 7.8) ** 2 + ((y - 27.5) / 3.1) ** 2
            if y == 32 or (y == 31 and (x <= 7 or x >= 24)):
                c = rd[5] if x <= 16 else rd[4]
            elif dish <= 0.85:
                c = rd[4] if (x <= 14 and y <= 28) else (rd[3] if x <= 20 else rd[2])
            else:
                if x <= 13 and y <= 28:
                    c = rd[5]
                elif x <= 20:
                    c = rd[4]
                else:
                    c = rd[3]
            put(img, x, y, c)
        else:
            if x <= 10:
                c = rd[3]
            elif x <= 19:
                c = rd[2]
            else:
                c = rd[1]
            put(img, x, y, c)

    # Contact shadow cast by the tall apple backrest base onto the round seat top
    for x in range(9, 24):
        if (x, 25) in seat_mask:
            put(img, x, 25, rd[1] if x <= 14 else rd[0])
        if (x, 26) in seat_mask and 10 <= x <= 22:
            put(img, x, 26, rd[2] if x <= 14 else rd[1])

    # 4. Tall carved apple-core backrest with deep bites cut from both sides (y=1..25)
    crown_rows = {
        3: [(8, 13), (18, 23)],
        4: [(6, 14), (17, 25)],
        5: [(5, 26)],
        6: [(5, 26)],
        7: [(5, 26)],
        8: [(5, 26)],
        9: [(5, 26)],
        10: [(6, 25)],
    }
    for y, segs in crown_rows.items():
        for xl, xr in segs:
            for x in range(xl, xr + 1):
                if y == 3 or x == xl or x == xr:
                    put(img, x, y, rd[0])
                    continue
                if y == 4 and x in (14, 17):
                    put(img, x, y, rd[0])
                    continue
                if y <= 6:
                    if 13 <= x <= 18 and y >= 5:
                        c = rd[2]
                    elif x <= 13:
                        c = rd[5] if y <= 5 else rd[4]
                    elif x <= 21:
                        c = rd[4]
                    else:
                        c = rd[3]
                else:
                    if y == 10 and (x <= 10 or x >= 21):
                        c = rd[0]
                    elif 7 <= x <= 9 and 7 <= y <= 8:
                        c = rd[5]
                    elif x <= 13:
                        c = rd[4]
                    elif x <= 20:
                        c = rd[3]
                    else:
                        c = rd[2]
                put(img, x, y, c)

    # Carved dark-oak apple stem emerging from the top cleft (x=14..18, y=1..6)
    hline(img, 16, 18, 1, wd[0])
    put(img, 15, 2, wd[0])
    put(img, 16, 2, wd[6])
    put(img, 17, 2, wd[5])
    put(img, 18, 2, wd[0])
    for y in (3, 4, 5):
        put(img, 14, y, wd[0])
        put(img, 15, y, wd[5] if y <= 4 else wd[4])
        put(img, 16, y, wd[3])
        put(img, 17, y, wd[0])
    hline(img, 15, 16, 6, wd[0])

    # Deep bites cut from both sides (y=11..19): narrow scalloped carved cream apple-core waist
    core_spans = {
        11: (9, 22),
        12: (11, 20),
        13: (12, 19),
        14: (12, 19),
        15: (11, 20),
        16: (12, 19),
        17: (12, 19),
        18: (9, 22),
        19: (7, 24),
    }
    for y, (xl, xr) in core_spans.items():
        for x in range(xl, xr + 1):
            is_side_edge = (x == xl or x == xr)
            prev_xl, prev_xr = core_spans.get(y - 1, (5, 26))
            next_xl, next_xr = core_spans.get(y + 1, (7, 24))
            if is_side_edge or x < min(prev_xl, next_xl) or x > max(prev_xr, next_xr):
                put(img, x, y, cr[0])
                continue

            if y in (18, 19) and (x <= 12 or x >= 19):
                c = cr[6] if x <= 12 else cr[4]
            elif y == 11:
                c = cr[4] if x <= 15 else cr[3]
            else:
                if x <= 14:
                    c = cr[6] if x == 13 else cr[5]
                elif x <= 17:
                    c = cr[4]
                else:
                    c = cr[3]
            put(img, x, y, c)

    # Two carved dark apple pips (seeds) in the center of the apple core
    put(img, 14, 14, dw[2])
    put(img, 14, 15, dw[0])
    put(img, 17, 14, dw[2])
    put(img, 17, 15, dw[0])
    vline(img, 15, 13, 17, cr[3])
    vline(img, 16, 13, 17, cr[2])

    # Lower red apple base below the bites, mortised into the round red seat (y=20..25)
    base_spans = {
        20: (7, 24),
        21: (7, 24),
        22: (7, 24),
        23: (8, 23),
        24: (9, 22),
    }
    for y, (xl, xr) in base_spans.items():
        put(img, xl, y, rd[0])
        put(img, xr, y, rd[0])
        for x in range(xl + 1, xr):
            if y == 20 and (x <= 11 or x >= 20):
                c = rd[4] if x <= 11 else rd[2]
            elif x <= 11:
                c = rd[4]
            elif x <= 17:
                c = rd[3]
            elif x <= 21:
                c = rd[2]
            else:
                c = rd[1]
            put(img, x, y, c)
    hline(img, 10, 21, 25, rd[0])

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-pancake-footstool", (32, 16), draw_pancake_footstool()),
        ("fa-cask-hoop-songstand", (32, 48), draw_cask_hoop_songstand()),
        ("fa-cider-apple-backrest", (32, 48), draw_cider_apple_backrest()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()