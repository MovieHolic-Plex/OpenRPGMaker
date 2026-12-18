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


def hex_to_rgb(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))


PAL = {name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for cols in PAL.values() for rgb in cols}


def put(img, x, y, rgb):
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), (rgb[0], rgb[1], rgb[2], 255))


def hline(img, x1, x2, y, rgb):
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        put(img, x, y, rgb)


def vline(img, x, y1, y2, rgb):
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        put(img, x, y, rgb)


def fill_rect(img, x1, y1, x2, y2, rgb):
    if x1 > x2:
        x1, x2 = x2, x1
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            put(img, x, y, rgb)


def fill_ellipse(img, cx, cy, rx, ry, rgb):
    w, h = img.size
    x0 = max(0, int(math.floor(cx - rx - 1)))
    x1 = min(w - 1, int(math.ceil(cx + rx + 1)))
    y0 = max(0, int(math.floor(cy - ry - 1)))
    y1 = min(h - 1, int(math.ceil(cy + ry + 1)))
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                put(img, x, y, rgb)


def draw_line(img, x0, y0, x1, y1, rgb):
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        put(img, x0, y0, rgb)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def is_boundary(mask, x, y):
    if (x, y) not in mask:
        return False
    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
        if (nx, ny) not in mask:
            return True
    return False


def draw_solid_wheel(img, cx, cy):
    brass = PAL["yellow"]
    wood = PAL["darkwood"]
    for y in range(cy - 5, cy + 6):
        for x in range(cx - 5, cx + 7):
            d_back = math.hypot((x - (cx + 1)) / 4.6, (y - (cy + 0.4)) / 4.4)
            if d_back <= 1.0:
                if d_back > 0.78:
                    put(img, x, y, brass[0])
                else:
                    put(img, x, y, brass[1])

    wheel_mask = set()
    for y in range(cy - 5, cy + 6):
        for x in range(cx - 5, cx + 6):
            if math.hypot((x - cx) / 4.5, (y - cy) / 4.4) <= 1.0:
                wheel_mask.add((x, y))

    for (x, y) in wheel_mask:
        if is_boundary(wheel_mask, x, y):
            put(img, x, y, brass[0])
            continue
        dx = x - cx
        dy = y - cy
        r = math.hypot(dx / 4.5, dy / 4.4)
        if r > 0.68:
            if dx + dy <= -2:
                put(img, x, y, brass[4])
            elif dx + dy <= 1:
                put(img, x, y, brass[3])
            else:
                put(img, x, y, brass[2])
        elif r > 0.34:
            if dx + dy <= -1:
                put(img, x, y, brass[2])
            elif dx + dy <= 1:
                put(img, x, y, brass[1])
            else:
                put(img, x, y, wood[3])
        else:
            if dx <= 0 and dy <= 0:
                put(img, x, y, brass[5])
            elif dx + dy <= 1:
                put(img, x, y, brass[3])
            else:
                put(img, x, y, brass[1])

    put(img, cx - 2, cy, brass[4])
    put(img, cx + 2, cy, brass[1])
    put(img, cx, cy - 2, brass[4])
    put(img, cx, cy + 2, brass[0])


def build_quill_sail_land_cart():
    img = Image.new("RGBA", (48, 48), (0, 0, 0, 0))
    ink = PAL["ink"]
    violet_mid = PAL["concrete"][1]
    violet_plum = PAL["rooftile"][1]
    violet_lit = PAL["white"][0]
    violet_hi = PAL["white"][1]
    violet_spec = PAL["white"][2]
    cream = PAL["cream"]
    brass = PAL["yellow"]
    wood = PAL["wood"]
    asphalt = PAL["asphalt"]

    # Ground contact shadow
    fill_ellipse(img, 24.0, 43.0, 18.0, 2.8, asphalt[1])
    fill_ellipse(img, 24.0, 42.8, 15.2, 1.9, asphalt[0])
    fill_ellipse(img, 14.0, 45.0, 6.0, 1.8, asphalt[1])
    fill_ellipse(img, 14.0, 44.7, 4.5, 1.2, asphalt[0])
    fill_ellipse(img, 33.0, 45.0, 6.0, 1.8, asphalt[1])
    fill_ellipse(img, 33.0, 44.7, 4.5, 1.2, asphalt[0])

    # Far-side brass rail and posts
    fill_rect(img, 10, 26, 12, 28, brass[0])
    put(img, 11, 27, brass[4])
    fill_rect(img, 38, 26, 40, 28, brass[0])
    put(img, 39, 27, brass[3])
    hline(img, 12, 38, 27, brass[0])
    hline(img, 12, 38, 28, brass[3])

    # Low brass cart top deck in 3/4 view
    deck_top = set()
    for y in range(28, 36):
        if y in (28, 35):
            x0, x1 = 9, 40
        elif y in (29, 34):
            x0, x1 = 7, 41
        elif y in (30, 33):
            x0, x1 = 6, 41
        else:
            x0, x1 = 5, 41
        for x in range(x0, x1 + 1):
            deck_top.add((x, y))

    for (x, y) in deck_top:
        if is_boundary(deck_top, x, y):
            put(img, x, y, brass[0])
        elif y == 29 or (x <= 9 and y <= 32):
            put(img, x, y, brass[5] if x < 24 else brass[4])
        elif y == 34 or x >= 39:
            put(img, x, y, brass[3] if x < 28 else brass[2])
        else:
            if 10 <= x <= 38 and 30 <= y <= 33:
                if y == 31:
                    put(img, x, y, wood[1])
                elif (x + y) % 7 == 0:
                    put(img, x, y, wood[4])
                else:
                    put(img, x, y, wood[3] if x < 26 else wood[2])
            else:
                put(img, x, y, brass[4] if x < 20 else brass[3])

    # Left prow brass ring
    put(img, 4, 31, brass[0])
    put(img, 4, 32, brass[4])
    put(img, 4, 33, brass[0])
    put(img, 3, 32, brass[0])

    # Cart front chassis vertical face
    for y in range(35, 41):
        x0 = 6 if y <= 37 else (7 if y == 38 else 8)
        x1 = 41 if y <= 39 else 40
        for x in range(x0, x1 + 1):
            if y == 40 or x == x0 or x == x1:
                put(img, x, y, brass[0])
            elif y == 35:
                put(img, x, y, brass[4] if x < 24 else brass[3])
            elif y == 36:
                put(img, x, y, brass[1])
            elif y in (37, 38):
                if 19 <= x <= 28:
                    put(img, x, y, brass[2] if y == 37 else brass[1])
                else:
                    put(img, x, y, brass[3] if x < 24 else brass[2])
            else:
                put(img, x, y, brass[1])

    for rx in (10, 20, 23, 27, 38):
        put(img, rx, 37, brass[4] if rx < 25 else brass[3])

    # Two solid wheels along near side
    draw_solid_wheel(img, 14, 40)
    draw_solid_wheel(img, 33, 40)

    # Brass mast collar and diagonal stays
    fill_ellipse(img, 24.0, 32.0, 4.2, 2.0, brass[0])
    fill_ellipse(img, 24.0, 31.8, 3.3, 1.3, brass[2])
    fill_rect(img, 22, 28, 26, 31, brass[0])
    vline(img, 23, 28, 31, brass[4])
    vline(img, 24, 28, 31, brass[3])
    vline(img, 25, 28, 31, brass[1])
    draw_line(img, 16, 32, 22, 27, brass[0])
    draw_line(img, 16, 31, 22, 26, brass[4])
    draw_line(img, 32, 32, 26, 27, brass[0])
    draw_line(img, 32, 31, 26, 26, brass[2])

    # Lower cream quill barrel
    for y in range(25, 30):
        put(img, 22, y, cream[0])
        put(img, 23, y, cream[6])
        put(img, 24, y, cream[4])
        put(img, 25, y, cream[2])
        put(img, 26, y, cream[0])

    # Broad violet quill sail with cream feather notch near tip
    vane_rows = {
        2: (27, 29, 28.0),
        3: (23, 31, 27.0),
        4: (19, 33, 25.8),
        5: (16, 34, 24.8),
        6: (14, 35, 23.8),
        7: (12, 31, 23.0),
        8: (11, 27, 22.3),
        9: (10, 32, 21.8),
        10: (9, 36, 21.3),
        11: (9, 37, 21.0),
        12: (8, 38, 20.8),
        13: (8, 38, 20.6),
        14: (8, 39, 20.5),
        15: (8, 39, 20.6),
        16: (8, 38, 20.8),
        17: (9, 38, 21.0),
        18: (9, 37, 21.3),
        19: (10, 37, 21.7),
        20: (11, 36, 22.1),
        21: (12, 35, 22.5),
        22: (14, 34, 22.9),
        23: (16, 32, 23.3),
        24: (18, 30, 23.6),
        25: (20, 28, 23.9),
    }

    vane_mask = set()
    for y, (xl, xr, _) in vane_rows.items():
        for x in range(xl, xr + 1):
            vane_mask.add((x, y))

    def in_cream_notch(x, y, xs):
        if x < xs:
            return False
        barb_y = y + 0.32 * (x - 27.0)
        return 5.4 <= barb_y <= 11.3

    for (x, y) in vane_mask:
        xl, xr, xs = vane_rows[y]
        cream_zone = in_cream_notch(x, y, xs)
        if is_boundary(vane_mask, x, y):
            put(img, x, y, cream[0] if cream_zone else ink[0])
            continue

        if cream_zone:
            barb_y = y + 0.32 * (x - 27.0)
            if barb_y < 7.6:
                put(img, x, y, cream[6] if (x + y) % 4 != 0 else cream[5])
            elif barb_y < 9.4:
                put(img, x, y, cream[5])
            else:
                put(img, x, y, cream[4] if x < 32 else cream[3])
            continue

        if x < xs:
            norm_x = (x - xl) / max(1.0, (xs - xl))
            barb = int(round(y - 0.45 * (xs - x)))
            is_groove = (barb % 4 == 0)
            if y <= 16 and 0.18 <= norm_x <= 0.82:
                if y <= 12 and 0.28 <= norm_x <= 0.62 and not is_groove:
                    put(img, x, y, violet_spec)
                else:
                    put(img, x, y, violet_lit if is_groove else violet_hi)
            elif y <= 20:
                put(img, x, y, violet_mid if is_groove else violet_lit)
            else:
                put(img, x, y, ink[2] if is_groove else violet_mid)
        else:
            norm_x = (x - xs) / max(1.0, (xr - xs))
            barb = int(round(y - 0.35 * (x - xs)))
            is_groove = (barb % 4 == 0)
            if y <= 6:
                put(img, x, y, violet_mid if is_groove else violet_lit)
            elif norm_x < 0.35 and y <= 18:
                put(img, x, y, violet_plum if is_groove else violet_mid)
            elif y <= 19 and norm_x < 0.72:
                put(img, x, y, ink[2] if is_groove else violet_plum)
            else:
                put(img, x, y, ink[1] if (is_groove or y >= 22) else ink[2])

    # Curved central cream spine
    for y in range(3, 26):
        xs = int(round(vane_rows[y][2]))
        if y >= 17:
            put(img, xs - 1, y, cream[6])
            put(img, xs, y, cream[4])
            put(img, xs + 1, y, ink[1])
        elif y >= 8:
            put(img, xs, y, cream[6])
            put(img, xs + 1, y, cream[3])
            if (xs + 2, y) in vane_mask and not in_cream_notch(xs + 2, y, xs):
                put(img, xs + 2, y, ink[1])
        else:
            put(img, xs, y, cream[6])

    return img


def build_crescent_paperweight_press():
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    ebony = PAL["darkwood"]
    cream = PAL["cream"]
    brass = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # Contact shadow
    hline(img, 4, 27, 29, asphalt[1])
    hline(img, 3, 28, 28, asphalt[0])
    put(img, 3, 29, asphalt[1])
    put(img, 28, 29, asphalt[1])

    # Ebony cradle back wall
    fill_rect(img, 6, 11, 25, 14, ebony[0])
    hline(img, 7, 24, 12, ebony[4])
    hline(img, 7, 24, 13, ebony[1])

    # Front ebony lip and carved corner feet
    for y in range(23, 29):
        for x in range(2, 30):
            if y == 28 and 8 <= x <= 23:
                continue
            if y == 28 or (y == 27 and 8 <= x <= 23) or x in (2, 29):
                put(img, x, y, ebony[0])
            elif y == 23:
                put(img, x, y, ebony[4] if x < 16 else ebony[3])
            elif y == 24:
                put(img, x, y, ebony[3] if x < 16 else ebony[2])
            else:
                put(img, x, y, ebony[2] if x < 18 else ebony[1])

    # Left and right ebony cradle arms
    for side, (x0, x1) in (("left", (2, 6)), ("right", (25, 29))):
        for y in range(12, 28):
            for x in range(x0, x1 + 1):
                if y in (12, 27) or x in (x0, x1):
                    put(img, x, y, ebony[0])
                elif y < 18:
                    if side == "left" and (y == 13 or x == x0 + 1):
                        put(img, x, y, ebony[5])
                    else:
                        put(img, x, y, ebony[4] if side == "left" else ebony[3])
                elif y == 18:
                    put(img, x, y, ebony[5] if side == "left" else ebony[4])
                elif y == 19:
                    put(img, x, y, ebony[1])
                else:
                    if side == "left":
                        put(img, x, y, ebony[3] if x <= x0 + 2 else ebony[2])
                    else:
                        put(img, x, y, ebony[2] if x <= x0 + 2 else ebony[1])

    # Stack of ivory parchment top surface
    for y in range(13, 20):
        for x in range(7, 25):
            if y == 13:
                put(img, x, y, cream[1])
            elif x == 7:
                put(img, x, y, cream[3])
            elif x == 24:
                put(img, x, y, cream[2])
            else:
                put(img, x, y, cream[6] if (x + y < 33) else cream[5])

    hline(img, 9, 12, 15, cream[3])
    hline(img, 19, 22, 18, cream[3])

    # Uneven parchment page edges projecting over front lip
    page_layers = (
        (20, ((6, 20, 6), (21, 24, 4))),
        (21, ((6, 14, 3), (15, 24, 5))),
        (22, ((7, 16, 6), (17, 18, 2), (19, 25, 5))),
        (23, ((6, 15, 5), (16, 17, 1), (18, 24, 4))),
        (24, ((8, 14, 6), (19, 23, 5))),
    )
    page_mask = set()
    for y, segs in page_layers:
        for x1, x2, col_idx in segs:
            for x in range(x1, x2 + 1):
                put(img, x, y, cream[col_idx])
                page_mask.add((x, y))

    for (x, y) in page_mask:
        if (x, y + 1) not in page_mask and y >= 22:
            put(img, x, y + 1, cream[0])
            if y + 2 <= 26:
                put(img, x, y + 2, ebony[0])
        if x in (6, 25) and (x - 1 if x == 6 else x + 1, y) not in page_mask:
            put(img, x, y, cream[0])

    # Cast shadow under brass crescent on top parchment
    for x in range(9, 23):
        put(img, x, 17, cream[2] if x >= 14 else cream[3])
    for x in range(12, 21):
        put(img, x, 18, cream[3])

    # Thick 3D brass crescent resting tips-up across parchment stack
    top_crescent = set()
    for y in range(2, 14):
        for x in range(7, 25):
            dx = x - 15.5
            d_out = (dx / 8.3) ** 2 + ((y - 4.0) / 9.2) ** 2
            d_in = (dx / 4.9) ** 2 + ((y - 2.6) / 6.6) ** 2
            if y == 2:
                if x in (8, 9, 22, 23):
                    top_crescent.add((x, y))
            elif y == 3:
                if x in (7, 8, 9, 10, 21, 22, 23, 24):
                    top_crescent.add((x, y))
            else:
                if d_out <= 1.0 and d_in > 1.0:
                    top_crescent.add((x, y))

    full_crescent = set(top_crescent)
    for (x, y) in top_crescent:
        for dz in (1, 2, 3, 4):
            full_crescent.add((x, y + dz))

    for (x, y) in full_crescent:
        if is_boundary(full_crescent, x, y):
            put(img, x, y, brass[0])
            continue

        if (x, y) in top_crescent:
            if (x, y - 1) not in top_crescent and y >= 8 and 11 <= x <= 20:
                put(img, x, y, brass[0])
            elif (x, y + 1) not in top_crescent:
                put(img, x, y, brass[5] if x <= 17 else brass[4])
            else:
                if x <= 13 and y <= 10:
                    put(img, x, y, brass[5])
                elif x <= 19:
                    put(img, x, y, brass[4])
                else:
                    put(img, x, y, brass[3])
        else:
            if 11 <= x <= 13:
                put(img, x, y, brass[4] if (x == 12 and y <= 15) else brass[3])
            elif x < 11:
                if x >= 10 and y <= 9:
                    put(img, x, y, brass[1])
                else:
                    put(img, x, y, brass[3] if x <= 9 else brass[2])
            elif x <= 18:
                put(img, x, y, brass[2] if y <= 15 else brass[1])
            else:
                if x <= 20 and y <= 9:
                    put(img, x, y, brass[3])
                else:
                    put(img, x, y, brass[1])

    return img


def build_sorcerers_pocket_bed():
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    ink = PAL["ink"]
    v_mid = PAL["concrete"][1]
    v_plum = PAL["rooftile"][1]
    v_lit = PAL["white"][0]
    v_hi = PAL["white"][1]
    v_spec = PAL["white"][2]
    flap_dark = PAL["pink"][0]
    flap_mid = PAL["pink"][1]
    flap_lit = PAL["pink"][2]
    cream = PAL["cream"]
    gold = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # Contact shadow
    hline(img, 5, 43, 29, asphalt[1])
    hline(img, 3, 44, 28, asphalt[0])
    put(img, 4, 29, asphalt[1])
    put(img, 44, 29, asphalt[1])
    vline(img, 2, 25, 27, asphalt[1])
    vline(img, 45, 25, 27, asphalt[1])

    # Lower violet robe base beneath pillow head
    base_mask = set()
    for y in range(9, 28):
        x0 = 4 if y in (9, 27) else 3
        for x in range(x0, 18):
            base_mask.add((x, y))
    for (x, y) in base_mask:
        if is_boundary(base_mask, x, y):
            put(img, x, y, ink[0])
        elif y == 26:
            put(img, x, y, gold[2] if x % 2 == 0 else gold[1])
        elif y >= 21:
            put(img, x, y, ink[2] if x < 10 else ink[1])
        else:
            put(img, x, y, ink[1])

    # Plump cream pillow tucked at left head
    pillow_mask = set()
    for y in range(6, 22):
        if y in (6, 21):
            x0, x1 = 5, 17
        elif y in (7, 20):
            x0, x1 = 4, 18
        else:
            x0, x1 = 3, 18
        for x in range(x0, x1 + 1):
            pillow_mask.add((x, y))

    for (x, y) in pillow_mask:
        if is_boundary(pillow_mask, x, y):
            put(img, x, y, cream[0])
            continue
        if y <= 13:
            if 8 <= x <= 12 and 9 <= y <= 12:
                put(img, x, y, cream[4] if (x + y) < 21 else cream[3])
            elif x <= 10 and y <= 10:
                put(img, x, y, cream[6])
            elif x <= 13:
                put(img, x, y, cream[5])
            else:
                put(img, x, y, cream[4])
        else:
            if y == 14:
                put(img, x, y, cream[5] if x <= 11 else cream[4])
            elif y <= 17:
                put(img, x, y, cream[4] if x <= 10 else cream[3])
            else:
                put(img, x, y, cream[2] if x <= 11 else cream[1])

    # Curved pocket mouth arching over pillow (top plane y=5..14, front gusset y=15..27)
    mouth_curve = {
        5: 12,
        6: 14,
        7: 16,
        8: 17,
        9: 18,
        10: 18,
        11: 17,
        12: 16,
        13: 15,
        14: 13,
        15: 13,
        16: 13,
        17: 13,
        18: 13,
        19: 13,
        20: 13,
        21: 13,
        22: 13,
        23: 13,
        24: 13,
        25: 13,
        26: 14,
        27: 15,
    }

    for y in range(6, 21):
        xo = mouth_curve[y]
        if (xo - 1, y) in pillow_mask:
            put(img, xo - 1, y, ink[0])
        if (xo - 2, y) in pillow_mask:
            put(img, xo - 2, y, cream[1])
        if (xo - 3, y) in pillow_mask and 8 <= y <= 16:
            put(img, xo - 3, y, cream[2])

    pocket_mask = set()
    for y in range(5, 28):
        xl = mouth_curve[y]
        xr = 43 if y in (5, 27) else 44
        for x in range(xl, xr + 1):
            pocket_mask.add((x, y))

    for (x, y) in pocket_mask:
        xl = mouth_curve[y]
        if is_boundary(pocket_mask, x, y):
            put(img, x, y, ink[0])
            continue

        if y <= 14:
            if x <= xl + 2:
                put(img, x, y, v_spec if y <= 10 else v_hi)
            elif y == 7 and 18 <= x <= 34:
                put(img, x, y, v_hi if x % 3 != 0 else ink[2])
            elif y == 13 and 16 <= x <= 34:
                put(img, x, y, v_hi if x % 3 != 0 else ink[2])
            elif y == 14:
                put(img, x, y, v_lit if x < 33 else v_mid)
            else:
                fold = x + 2 * y
                if fold in (39, 47) and 19 <= x <= 31 and 8 <= y <= 12:
                    put(img, x, y, v_spec)
                elif fold in (40, 48) and 19 <= x <= 31 and 8 <= y <= 12:
                    put(img, x, y, v_mid)
                elif y <= 10 and x <= 30:
                    put(img, x, y, v_hi)
                elif y <= 12 and x <= 34:
                    put(img, x, y, v_lit)
                else:
                    put(img, x, y, v_mid)
        else:
            if y == 15:
                put(img, x, y, ink[1])
            elif y == 25 and 16 <= x <= 35:
                put(img, x, y, v_mid if x % 3 != 0 else ink[1])
            elif x in (20, 27) and 17 <= y <= 24:
                put(img, x, y, ink[1])
            elif x in (19, 26) and 17 <= y <= 23:
                put(img, x, y, v_mid)
            elif y <= 20:
                put(img, x, y, v_plum if x < 30 else ink[2])
            elif y <= 24:
                put(img, x, y, ink[2] if x < 28 else ink[1])
            else:
                put(img, x, y, ink[1])

    # Gold-edged flap turned down over the foot end
    flap_mask = set()
    flap_left = {}
    for y in range(5, 25):
        if y <= 14:
            xl = 31 + abs(y - 10)
        elif y <= 23:
            xl = 35
        else:
            xl = 36
        xr = 43 if y in (5, 24) else 44
        flap_left[y] = xl
        for x in range(xl, xr + 1):
            flap_mask.add((x, y))

    for y in range(6, 25):
        xl = flap_left[y]
        if (xl - 1, y) in pocket_mask:
            put(img, xl - 1, y, ink[0])
        if (xl - 2, y) in pocket_mask and y <= 23:
            put(img, xl - 2, y, ink[1] if y <= 14 else ink[0])
    for x in range(36, 44):
        if (x, 25) in pocket_mask:
            put(img, x, 25, ink[0])

    for (x, y) in flap_mask:
        xl = flap_left[y]
        xr = 43 if y in (5, 24) else 44
        if is_boundary(flap_mask, x, y):
            put(img, x, y, gold[0])
            continue

        is_gold_trim = (
            x <= xl + 2
            or x >= xr - 1
            or y == 6
            or y == 23
        )
        if is_gold_trim:
            if y <= 10 and x <= xl + 2:
                put(img, x, y, gold[5] if x == xl + 1 else gold[4])
            elif y <= 14:
                put(img, x, y, gold[4] if (y == 6 or x <= xl + 1) else gold[3])
            elif y == 15:
                put(img, x, y, gold[4] if x < 41 else gold[3])
            elif y <= 22:
                put(img, x, y, gold[3] if x <= 38 else gold[2])
            else:
                put(img, x, y, gold[2] if x <= 39 else gold[1])
        else:
            if y <= 13:
                if x + y <= 48:
                    put(img, x, y, flap_lit)
                else:
                    put(img, x, y, flap_mid)
            elif y == 14:
                put(img, x, y, v_lit)
            elif y == 15:
                put(img, x, y, flap_dark)
            else:
                put(img, x, y, v_plum if y <= 19 else flap_dark)

    # Gold clasp button near flap chevron point
    put(img, 35, 9, gold[0])
    put(img, 36, 9, gold[0])
    put(img, 35, 10, gold[5])
    put(img, 36, 10, gold[3])
    put(img, 35, 11, gold[3])
    put(img, 36, 11, gold[1])

    return img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: unexpected image mode")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: unexpected size")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: invalid color at ({x}, {y})")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Missing target directory argument")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = (
        ("fa-quill-sail-land-cart", (48, 48), build_quill_sail_land_cart()),
        ("fa-crescent-paperweight-press", (32, 32), build_crescent_paperweight_press()),
        ("fa-sorcerers-pocket-bed", (48, 32), build_sorcerers_pocket_bed()),
    )

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), "PNG")


main()