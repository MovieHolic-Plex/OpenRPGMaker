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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {rgba[:3] for cols in PAL.values() for rgba in cols}


def put(img, x, y, rgba):
    w, h = img.size
    ix, iy = int(x), int(y)
    if 0 <= ix < w and 0 <= iy < h:
        img.putpixel((ix, iy), rgba)


def make_mask(w, h, pred):
    m = set()
    for y in range(h):
        for x in range(w):
            if pred(x, y):
                m.add((x, y))
    return m


def quad_curve_mask(w, h, p0, p1, p2, r0, r1, steps=48):
    m = set()
    for i in range(steps + 1):
        t = i / float(steps)
        mt = 1.0 - t
        bx = mt * mt * p0[0] + 2.0 * mt * t * p1[0] + t * t * p2[0]
        by = mt * mt * p0[1] + 2.0 * mt * t * p1[1] + t * t * p2[1]
        r = r0 + (r1 - r0) * t
        r2 = r * r
        x0 = max(0, int(math.floor(bx - r - 1)))
        x1 = min(w - 1, int(math.ceil(bx + r + 1)))
        y0 = max(0, int(math.floor(by - r - 1)))
        y1 = min(h - 1, int(math.ceil(by + r + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (x - bx) ** 2 + (y - by) ** 2 <= r2:
                    m.add((x, y))
    return m


def is_border4(mask, x, y):
    return (
        (x - 1, y) not in mask
        or (x + 1, y) not in mask
        or (x, y - 1) not in mask
        or (x, y + 1) not in mask
    )


def render_mask(img, mask, outline_color, shader_fn):
    for (x, y) in mask:
        if is_border4(mask, x, y):
            put(img, x, y, outline_color)
        else:
            put(img, x, y, shader_fn(x, y))


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_rose_petal_slipper_chair():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    pink = PAL["pink"]
    maple = PAL["maple"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    foliage = PAL["foliage"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow on ground
    for y in range(26, 31):
        for x in range(5, 27):
            d = ((x - 15.5) / 10.5) ** 2 + ((y - 28.3) / 2.1) ** 2
            if d <= 0.55:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, ink[1])

    # 2. Green calyx receptacle & short spreading sepal feet underneath
    calyx_mask = set()
    calyx_mask |= make_mask(
        w, h, lambda x, y: ((x - 15.5) / 6.6) ** 2 + ((y - 23.8) / 2.6) ** 2 <= 1.0
    )
    calyx_mask |= quad_curve_mask(w, h, (11.5, 23.5), (7.5, 23.5), (4.5, 22.8), 1.8, 0.9)
    calyx_mask |= quad_curve_mask(w, h, (19.5, 23.5), (23.5, 23.5), (26.5, 22.8), 1.8, 0.9)
    calyx_mask |= quad_curve_mask(w, h, (12.5, 24.2), (8.5, 26.5), (5.8, 28.5), 2.2, 1.2)
    calyx_mask |= quad_curve_mask(w, h, (18.5, 24.2), (22.5, 26.5), (25.2, 28.5), 2.2, 1.2)
    calyx_mask |= make_mask(w, h, lambda x, y: 14 <= x <= 17 and 24 <= y <= 27)

    def shade_calyx(x, y):
        if x < 12:
            if y <= 25:
                return foliage[4]
            if y == 26 and x <= 9:
                return foliage[5]
            return foliage[3] if y <= 27 else foliage[2]
        if x > 19:
            if y <= 25:
                return foliage[3]
            return foliage[2] if y <= 27 else foliage[1]
        if y >= 26:
            return foliage[3] if x in (15, 16) else foliage[2]
        return foliage[1]

    render_mask(img, calyx_mask, foliage[0], shade_calyx)
    put(img, 5, 28, foliage[4])
    put(img, 7, 27, foliage[5])
    put(img, 25, 28, foliage[2])

    # 3. Broad back rose petal with curled top lip and concave 3/4 interior
    def back_petal_pred(x, y):
        if y < 2 or y > 18:
            return False
        lobe_l = ((x - 11.8) / 5.8) ** 2 + ((y - 9.8) / 7.8) ** 2 <= 1.0
        lobe_r = ((x - 19.2) / 5.8) ** 2 + ((y - 9.8) / 7.8) ** 2 <= 1.0
        bridge = 9 <= x <= 22 and 3 <= y <= 17
        cleft = (x in (15, 16)) and y == 2
        return (lobe_l or lobe_r or bridge) and not cleft

    back_mask = make_mask(w, h, back_petal_pred)

    def shade_back_petal(x, y):
        # Curled-over top rim (visible 3/4 top lip)
        if y <= 4:
            if x <= 15:
                return pink[5] if y == 3 or x <= 12 else pink[4]
            return pink[4] if y == 3 else pink[3]
        if y == 5:
            return pink[2]
        # Concave inner backrest (left curve shaded, right-center lit by top-left light)
        if y >= 13:
            return maple[1] if x <= 15 else pink[1]
        vein = x in (11, 15, 19) and 7 <= y <= 11
        if x <= 10:
            return pink[1]
        if x <= 14:
            return pink[1] if vein else pink[2]
        if x <= 19:
            return pink[2] if vein else pink[3]
        return pink[3] if (vein or y >= 11) else pink[4]

    render_mask(img, back_mask, pink[0], shade_back_petal)
    for x in range(10, 14):
        put(img, x, 3, pink[5])

    # 4. Plush yellow pollen seat (wide 3/4 top cushion + rounded front apron)
    def seat_pred(x, y):
        top_oval = ((x - 15.5) / 7.6) ** 2 + ((y - 16.5) / 4.4) ** 2 <= 1.0
        front_apron = (
            y >= 17
            and ((x - 15.5) / 7.1) ** 2 + ((y - 18.8) / 5.4) ** 2 <= 1.0
        )
        return top_oval or front_apron

    seat_mask = make_mask(w, h, seat_pred)

    def shade_seat(x, y):
        # Front vertical apron thickness
        if y >= 21:
            if y >= 23 or x >= 19:
                return yellow[1]
            return yellow[2]
        if y == 20:
            return yellow[3] if x <= 17 else yellow[2]
        # 3/4 top plane of pollen cushion
        dist_tl = ((x - 13.5) / 5.5) ** 2 + ((y - 15.5) / 3.0) ** 2
        if y <= 13:
            return yellow[2]
        if dist_tl <= 0.45:
            return yellow[5]
        if dist_tl <= 1.05:
            return yellow[4]
        return yellow[3] if x <= 19 else yellow[2]

    render_mask(img, seat_mask, yellow[0], shade_seat)

    # Pollen granules & tufted cushion dimples on top plane
    pollen_highlights = [(12, 15), (14, 14), (17, 15), (13, 17), (16, 17), (19, 16), (15, 19)]
    pollen_granules = [(13, 15), (15, 15), (18, 15), (14, 18), (17, 17), (12, 18), (18, 18)]
    for px, py in pollen_highlights:
        put(img, px, py, yellow[5])
    for px, py in pollen_granules:
        put(img, px, py, orange[3])
    put(img, 15, 16, yellow[2])
    put(img, 16, 16, orange[3])

    # 5. Left & right broad rose petals curling around the seat flanks
    left_petal = set()
    left_petal |= quad_curve_mask(w, h, (8.0, 8.2), (3.5, 11.5), (5.5, 18.5), 2.8, 3.3)
    left_petal |= quad_curve_mask(w, h, (5.5, 17.5), (7.5, 21.0), (10.2, 22.0), 3.1, 1.8)
    left_petal |= make_mask(
        w, h, lambda x, y: ((x - 6.8) / 4.2) ** 2 + ((y - 10.0) / 2.8) ** 2 <= 1.0
    )

    def shade_left_petal(x, y):
        # Curled top armrest plane
        if y <= 9:
            return pink[5] if x <= 8 else pink[4]
        if y == 10:
            return pink[4] if x <= 7 else pink[3]
        if y == 11 and x >= 5:
            return pink[2]
        # Convex outer-left petal belly lit from top-left
        if y >= 20:
            return pink[1] if y >= 21 else pink[2]
        if x <= 5 and y <= 16:
            return pink[4]
        if x <= 8 and y <= 18:
            return pink[3]
        return pink[2]

    render_mask(img, left_petal, pink[0], shade_left_petal)
    put(img, 5, 8, pink[5])
    put(img, 6, 8, pink[5])

    right_petal = set()
    right_petal |= quad_curve_mask(w, h, (23.0, 8.2), (27.5, 11.5), (25.5, 18.5), 2.8, 3.3)
    right_petal |= quad_curve_mask(w, h, (25.5, 17.5), (23.5, 21.0), (20.8, 22.0), 3.1, 1.8)
    right_petal |= make_mask(
        w, h, lambda x, y: ((x - 24.2) / 4.2) ** 2 + ((y - 10.0) / 2.8) ** 2 <= 1.0
    )

    def shade_right_petal(x, y):
        # Curled top armrest plane
        if y <= 9:
            return pink[5] if x <= 23 else pink[4]
        if y == 10:
            return pink[3]
        if y == 11 and x <= 26:
            return pink[1]
        # Shaded right/bottom convex belly
        if y >= 20:
            return maple[1] if y >= 21 else pink[1]
        if x <= 23 and y <= 17:
            return pink[3]
        if x <= 26 and y <= 18:
            return pink[2]
        return pink[1]

    render_mask(img, right_petal, pink[0], shade_right_petal)

    return img


def draw_teacup_lily_pond():
    w, h = 32, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    blue = PAL["blue"]
    coolwhite = PAL["coolwhite"]
    cream = PAL["cream"]
    glass = PAL["glass"]
    teal = PAL["teal"]
    green = PAL["green"]
    foliage = PAL["foliage"]
    moss = PAL["moss"]
    ink = PAL["ink"]

    # 1. Ground contact shadow under moss bed
    for y in range(28, 31):
        for x in range(2, 30):
            d = ((x - 15.5) / 13.8) ** 2 + ((y - 29.0) / 1.8) ** 2
            if d <= 0.6:
                put(img, x, y, ink[0])
            elif d <= 1.0:
                put(img, x, y, ink[1])

    # 2. Back moss fringe behind left/right cup shoulders
    back_moss = set()
    back_moss |= make_mask(
        w, h, lambda x, y: ((x - 3.5) / 2.8) ** 2 + ((y - 19.5) / 3.5) ** 2 <= 1.0
    )
    back_moss |= make_mask(
        w, h, lambda x, y: ((x - 26.5) / 3.6) ** 2 + ((y - 21.0) / 3.2) ** 2 <= 1.0
    )
    render_mask(
        img,
        back_moss,
        moss[0],
        lambda x, y: (moss[4] if y <= 18 else moss[3]) if x < 12 else (moss[2] if y <= 20 else moss[1]),
    )

    # 3. Exposed blue porcelain handle on right side (above moss)
    handle_core = {
        (23, 9), (24, 9), (25, 9), (26, 9), (27, 9),
        (24, 10), (25, 10), (26, 10), (27, 10), (28, 10),
        (28, 11), (29, 11),
        (28, 12), (29, 12),
        (28, 13), (29, 13),
        (28, 14), (29, 14),
        (27, 15), (28, 15),
        (26, 16), (27, 16),
        (23, 17), (24, 17), (25, 17), (26, 17),
        (22, 18), (23, 18),
    }
    handle_mask = set(handle_core)
    for (hx, hy) in list(handle_core):
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            handle_mask.add((hx + dx, hy + dy))

    for (x, y) in handle_mask:
        if (x, y) not in handle_core:
            put(img, x, y, blue[0])
        else:
            if y <= 9:
                put(img, x, y, blue[5] if x <= 26 else blue[4])
            elif y <= 11:
                put(img, x, y, blue[4] if x <= 28 else blue[3])
            elif y <= 14:
                put(img, x, y, blue[3] if x == 28 else blue[2])
            elif y <= 16:
                put(img, x, y, blue[2])
            else:
                put(img, x, y, blue[1])

    # 4. Wide blue teacup bowl & 3/4 elliptical opening
    def cup_pred(x, y):
        if (x, y) in {(18, 3), (19, 3), (18, 4)}:
            return False  # Top-right rim chip notch
        top_rim = ((x - 13.5) / 10.6) ** 2 + ((y - 9.5) / 6.0) ** 2 <= 1.0
        bowl = (
            9 <= y <= 23
            and ((x - 13.5) / 10.6) ** 2 + ((y - 9.5) / 13.5) ** 2 <= 1.0
        )
        return top_rim or bowl

    cup_mask = make_mask(w, h, cup_pred)

    def shade_cup_exterior(x, y):
        # Rim lip thickness vs lower bowl
        front_rim_y = 9.5 + 6.0 * math.sqrt(max(0.0, 1.0 - ((x - 13.5) / 10.6) ** 2))
        if y <= front_rim_y + 0.4:
            return coolwhite[5] if x <= 13 else coolwhite[3]
        # Decorative porcelain band 2px below rim
        if abs(y - (front_rim_y + 2.0)) <= 0.6:
            if x <= 11:
                return coolwhite[4]
            if x <= 18:
                return coolwhite[3]
            return coolwhite[2]
        # Curved blue porcelain bowl lit from top-left
        if x <= 6:
            return blue[3]
        if x <= 10:
            return blue[5] if (x in (7, 8) and 15 <= y <= 18) else blue[4]
        if x <= 16:
            return blue[3]
        if x <= 20:
            return blue[2]
        return blue[1]

    render_mask(img, cup_mask, blue[0], shade_cup_exterior)
    put(img, 7, 16, coolwhite[5])

    # Back-right silhouette chip exposed biscuit ceramic
    put(img, 17, 4, blue[0])
    put(img, 18, 5, cream[5])
    put(img, 19, 4, cream[4])
    put(img, 17, 5, cream[3])

    # Inner porcelain wall & water pond inside teacup
    for y in range(4, 15):
        for x in range(4, 24):
            in_open = ((x - 13.5) / 9.0) ** 2 + ((y - 9.7) / 4.6) ** 2
            if in_open <= 1.0:
                if in_open >= 0.80 and y <= 9:
                    put(img, x, y, blue[1] if x <= 13 else blue[2])
                    continue
                in_water = ((x - 13.5) / 8.8) ** 2 + ((y - 10.6) / 3.9) ** 2
                if in_water <= 1.0 and y >= 7:
                    # Pond water inside teacup
                    if y == 7 or (y == 8 and x <= 11) or x <= 6:
                        put(img, x, y, glass[1] if x <= 9 else glass[2])
                    elif x <= 13 and y <= 11:
                        put(img, x, y, teal[2])
                    elif x >= 17 and y >= 10:
                        put(img, x, y, glass[4])
                    else:
                        put(img, x, y, glass[3])
                else:
                    # Inner back porcelain wall above water line (hollow shadow on left, light on right)
                    if x <= 10:
                        put(img, x, y, blue[1])
                    elif x <= 16:
                        put(img, x, y, blue[2])
                    else:
                        put(img, x, y, blue[3] if y >= 6 else blue[4])

    # Subtle water surface ripples & glints
    for wx, wy, wc in [
        (7, 10, glass[5]), (8, 10, glass[6]), (9, 10, glass[5]),
        (7, 12, glass[4]), (8, 12, glass[5]),
        (19, 9, glass[5]), (20, 9, glass[6]),
        (12, 13, glass[4]), (13, 13, glass[5]),
    ]:
        put(img, wx, wy, wc)

    # 5. Single notched lily pad floating on the water inside
    lily_rows = {
        8: range(12, 18),
        9: range(11, 19),
        10: range(10, 17),  # V-notch cuts in from right
        11: range(10, 16),  # V-notch vertex at x=15
        12: range(11, 19),  # Lower lobe returns below V-notch
        13: range(12, 18),
    }
    lily_mask = {(x, y) for y, xs in lily_rows.items() for x in xs}
    for (x, y) in lily_mask:
        if is_border4(lily_mask, x, y):
            if y == 8 and 13 <= x <= 16:
                put(img, x, y, foliage[2])
            else:
                put(img, x, y, green[0])
        else:
            if x <= 14 and y <= 10:
                put(img, x, y, green[4])
            elif (x, y) == (14, 11):
                put(img, x, y, foliage[5])
            elif y >= 12 or x >= 16:
                put(img, x, y, green[2])
            else:
                put(img, x, y, green[3])
    put(img, 13, 9, green[5])
    put(img, 16, 11, glass[1])
    put(img, 17, 10, glass[2])

    # 6. Prominent front-left rim chip exposing raw unglazed ceramic biscuit
    chip_pixels = [
        (8, 13, blue[0]), (9, 13, glass[2]),
        (6, 14, blue[0]), (7, 14, cream[4]), (8, 14, cream[3]), (9, 14, cream[4]), (10, 14, blue[0]),
        (7, 15, blue[0]), (8, 15, cream[5]), (9, 15, cream[4]), (10, 15, blue[0]),
        (8, 16, blue[0]), (9, 16, blue[0]),
    ]
    for cx, cy, cc in chip_pixels:
        put(img, cx, cy, cc)

    # 7. Foreground clumpy moss bank half-sinking the teacup
    moss_clumps = [
        (4.0, 22.5, 3.6, 5.2),
        (7.5, 24.5, 4.5, 4.6),
        (12.8, 24.0, 4.8, 5.0),
        (18.0, 24.8, 4.5, 4.4),
        (23.2, 24.2, 4.6, 4.8),
        (27.0, 24.8, 3.6, 4.2),
    ]

    def front_moss_pred(x, y):
        for cx, cy, rx, ry in moss_clumps:
            if ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0:
                return True
        return 3 <= x <= 28 and 23 <= y <= 28

    front_moss = make_mask(w, h, front_moss_pred)

    def shade_front_moss(x, y):
        # Create pillowy moss clump shading with top-left light
        clump_crest = (
            (3 <= x <= 6 and y <= 20)
            or (11 <= x <= 14 and y <= 21)
            or (21 <= x <= 24 and y <= 21)
        )
        crevice = (x == 8 and 21 <= y <= 24) or (x == 16 and 22 <= y <= 25) or (x == 25 and 23 <= y <= 26)
        if crevice:
            return moss[1]
        if y >= 27:
            return moss[1] if x >= 12 else moss[2]
        if y >= 25:
            return moss[2] if x >= 15 else moss[3]
        if clump_crest:
            return moss[5] if (x + y) % 3 == 0 else moss[4]
        if x <= 15 and y <= 23:
            return moss[4] if (x * 3 + y) % 4 != 0 else moss[3]
        return moss[3] if x <= 22 else moss[2]

    render_mask(img, front_moss, moss[0], shade_front_moss)
    for mx, my, mc in [
        (4, 19, moss[5]), (5, 20, moss[5]), (12, 20, moss[5]),
        (13, 21, moss[4]), (9, 22, moss[4]), (22, 21, moss[4]),
        (7, 25, foliage[2]), (15, 26, foliage[2]), (20, 26, moss[1]),
    ]:
        put(img, mx, my, mc)

    return img


def draw_solid_wheel(img, cx, cy, rx, ry, is_near):
    w, h = img.size
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    mask = make_mask(
        w, h, lambda x, y: ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0
    )

    def shade_wheel(x, y):
        dx = x - cx
        dy = y - cy
        r = math.sqrt(dx * dx + dy * dy)
        if not is_near:
            if dx + dy <= -2.2:
                return wood[4]
            if dx + dy <= 0.5:
                return wood[3]
            return wood[2] if dx + dy <= 2.5 else wood[1]
        # Near foreground wheel: 3/4 bevel highlight, concentric grain ring, shaded rim
        if r >= rx - 1.5 and (dx + dy) <= -1.5:
            return cedar[5] if (dx + dy) <= -3.2 else cedar[4]
        if 2.3 <= r <= 3.1:
            return cedar[4] if (dx + dy) <= 0 else wood[2]
        if dx + dy <= -1.0:
            return cedar[3]
        if dx + dy <= 1.5:
            return wood[4]
        return wood[3] if dx + dy <= 3.2 else wood[2]

    render_mask(img, mask, wood[0], shade_wheel)

    # Solid wooden center axle hub peg
    ix, iy = int(round(cx)), int(round(cy))
    if is_near:
        put(img, ix - 1, iy - 1, cedar[6])
        put(img, ix, iy - 1, cedar[4])
        put(img, ix - 1, iy, wood[4])
        put(img, ix, iy, wood[1])
        put(img, ix + 1, iy, wood[1])
        put(img, ix, iy + 1, wood[1])
    else:
        put(img, ix, iy - 1, cedar[4])
        put(img, ix - 1, iy, wood[4])
        put(img, ix, iy, wood[1])


def draw_twig_shaft_with_curl(img, shaft_pts, lower_pts, curl_pts, lit_ramp, dark_ramp):
    core = set(shaft_pts) | set(lower_pts) | set(curl_pts)
    outline = set()
    for (x, y) in core:
        for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if (x + dx, y + dy) not in core:
                outline.add((x + dx, y + dy))
    for (x, y) in outline:
        put(img, x, y, dark_ramp[0])
    for (x, y) in lower_pts:
        put(img, x, y, dark_ramp[2])
    for (x, y) in shaft_pts:
        put(img, x, y, lit_ramp[5] if x % 3 == 0 else lit_ramp[4])
    for i, (x, y) in enumerate(curl_pts):
        put(img, x, y, lit_ramp[5] if i < len(curl_pts) // 2 else lit_ramp[3])


def draw_hazelnut_carriage():
    w, h = 48, 32
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    floorwood = PAL["floorwood"]
    cream = PAL["cream"]
    moss = PAL["moss"]
    foliage = PAL["foliage"]
    ink = PAL["ink"]

    # 1. Ground contact shadow beneath all 4 wheels and hull
    for y in range(27, 31):
        for x in range(4, 37):
            in_bar = 7 <= x <= 33 and 28 <= y <= 30
            w1 = ((x - 13.0) / 6.2) ** 2 + ((y - 29.2) / 1.8) ** 2 <= 1.0
            w2 = ((x - 27.0) / 6.2) ** 2 + ((y - 29.2) / 1.8) ** 2 <= 1.0
            w3 = ((x - 6.5) / 4.0) ** 2 + ((y - 24.0) / 1.4) ** 2 <= 1.0
            if w1 or w2:
                put(img, x, y, ink[0] if y >= 29 else ink[1])
            elif in_bar or w3:
                put(img, x, y, ink[1])

    # 2. Far-side solid wooden wheels (back plane in 3/4 view)
    draw_solid_wheel(img, 6.0, 19.5, 4.2, 4.2, is_near=False)
    draw_solid_wheel(img, 33.5, 19.0, 4.2, 4.2, is_near=False)

    # 3. Far curled twig shaft (upper-right parallel shaft)
    far_shaft = [
        (31, 15), (32, 15), (33, 15), (34, 14), (35, 14), (36, 14),
        (37, 13), (38, 13), (39, 13), (40, 12), (41, 12), (42, 12), (43, 12),
    ]
    far_lower = [
        (31, 16), (32, 16), (33, 16), (34, 15), (35, 15), (36, 15),
        (37, 14), (38, 14), (39, 14), (40, 13),
    ]
    far_curl = [
        (44, 11), (45, 10), (45, 9), (45, 8),
        (44, 7), (43, 7), (42, 7),
        (41, 8), (41, 9), (42, 10), (43, 9),
    ]
    draw_twig_shaft_with_curl(img, far_shaft, far_lower, far_curl, cedar, wood)
    # Tiny sprout leaf on far twig shaft
    put(img, 37, 11, foliage[0])
    put(img, 38, 10, foliage[0])
    put(img, 38, 11, foliage[4])
    put(img, 39, 11, foliage[5])

    # 4. Dark wooden undercarriage chassis & axle beams
    chassis_mask = make_mask(
        w, h, lambda x, y: (8 <= x <= 32 and 20 <= y <= 23) or (6 <= x <= 10 and 19 <= y <= 21)
    )
    render_mask(
        img,
        chassis_mask,
        darkwood[0],
        lambda x, y: darkwood[3] if y == 21 else darkwood[2],
    )

    # 5. Hollow Hazelnut Shell Body (plump rear + tapered apex nose at front right)
    def nut_pred(x, y):
        if y < 2 or y > 22 or x < 5 or x > 33:
            return False
        # Parameterize horizontal hazelnut profile so rear is plump and front tapers to apex (33, 12)
        if x <= 18:
            t = (x - 5.0) / 13.0
            half_h = 9.6 * math.sqrt(max(0.0, 1.0 - ((1.0 - t) * 0.88) ** 2.2))
            cy = 11.8 - 0.5 * (1.0 - t)
            # Tuck lower-rear slightly so far-rear wheel + hub remain clearly visible
            if x <= 10 and y >= 15:
                cy -= (10.5 - x) * 0.45
        else:
            t = (x - 18.0) / 15.0
            half_h = 9.6 * (1.0 - t ** 1.55)
            cy = 11.8 + 0.3 * t
        return abs(y - cy) <= half_h

    nut_mask = make_mask(w, h, nut_pred)
    # Add tiny pointed hazelnut apex nib at front tip
    nut_mask.add((33, 12))
    nut_mask.add((34, 12))

    def shade_nut_shell(x, y):
        # Pale hazelnut apex point at front tip
        if x >= 31 and 10 <= y <= 14:
            return cedar[5] if y <= 12 else cedar[3]
        # Visible 3/4 top dome of hazelnut carriage (top ~35% of hull)
        if y <= 5:
            return cedar[6] if 13 <= x <= 22 else floorwood[5]
        if y <= 8:
            return floorwood[5] if (x + y) % 4 != 0 else floorwood[4]
        # Longitudinal hazelnut grain striations along front/side curved shell
        grain = (y * 2 + (x // 4)) % 3 == 0
        if y <= 12:
            return floorwood[3] if grain else floorwood[4]
        if y <= 17:
            return floorwood[2] if grain else floorwood[3]
        if y <= 19:
            return floorwood[2]
        return floorwood[1]

    render_mask(img, nut_mask, floorwood[0], shade_nut_shell)

    # Scalloped woody hazelnut husk cap (cupule) wrapping rear-left end of nut
    def husk_pred(x, y):
        if (x, y) not in nut_mask:
            return False
        bract_reach = 12.2 + 2.1 * math.sin(y * 1.35)
        return x <= bract_reach

    husk_mask = make_mask(w, h, husk_pred)

    def shade_husk(x, y):
        scale = (x * 3 + y * 5) % 4
        if y <= 6:
            return cedar[4] if scale < 2 else wood[4]
        if y <= 12:
            return wood[4] if scale == 0 else (darkwood[4] if scale < 3 else darkwood[2])
        if y <= 16:
            return darkwood[3] if scale < 2 else darkwood[2]
        return darkwood[1]

    render_mask(img, husk_mask, darkwood[0], shade_husk)

    # 6. Scooped 3/4 side-and-top opening revealing hollow interior & moss seat
    def scoop_pred(x, y):
        if x < 15 or x > 27 or y < 6 or y > 16:
            return False
        d_top = ((x - 21.0) / 6.2) ** 2 + ((y - 10.5) / 5.0) ** 2 <= 1.0
        d_door = 15 <= x <= 27 and 9 <= y <= 15 and ((x - 21.0) / 6.3) ** 2 + ((y - 11.5) / 5.2) ** 2 <= 1.05
        return (d_top or d_door) and (x, y) in nut_mask

    scoop_mask = make_mask(w, h, scoop_pred)

    # Hollow dark-wood inner shell wall
    for (x, y) in scoop_mask:
        if y <= 8:
            put(img, x, y, darkwood[1])
        elif y <= 11:
            put(img, x, y, darkwood[2] if x >= 20 else darkwood[1])
        else:
            put(img, x, y, darkwood[3] if x >= 22 else darkwood[2])

    # Plush green moss bench seat tucked inside hollow opening
    moss_seat = make_mask(
        w,
        h,
        lambda x, y: (x, y) in scoop_mask
        and (
            (16 <= x <= 18 and 9 <= y <= 14)  # Moss backrest
            or (16 <= x <= 23 and 12 <= y <= 15)  # 3/4 horizontal moss seat cushion
        ),
    )
    for (x, y) in moss_seat:
        if x == 23 or y == 15:
            put(img, x, y, moss[1] if y == 14 else moss[0])
        elif y == 9 or (y == 12 and 18 <= x <= 22):
            put(img, x, y, moss[5] if (x + y) % 2 == 0 else moss[4])
        elif y <= 13 and x <= 21:
            put(img, x, y, moss[4])
        else:
            put(img, x, y, moss[3] if x <= 21 else moss[2])

    # Cut nut-shell wall thickness & dark doorway rim framing the scooped opening
    for (x, y) in scoop_mask:
        if (x - 1, y) not in scoop_mask:
            put(img, x - 1, y, floorwood[0])
            if y >= 9:
                put(img, x, y, cedar[4])
        if (x + 1, y) not in scoop_mask:
            put(img, x + 1, y, floorwood[0])
            if y >= 10:
                put(img, x, y, cedar[3])
        if (x, y - 1) not in scoop_mask:
            put(img, x, y - 1, floorwood[0])
        if (x, y + 1) not in scoop_mask:
            put(img, x, y, cream[4] if x <= 23 else cedar[5])
            put(img, x, y + 1, floorwood[0])

    # 7. Near curled twig shaft (foreground parallel shaft, cleanly below far shaft)
    near_shaft = [
        (30, 22), (31, 22), (32, 22), (33, 22), (34, 21), (35, 21),
        (36, 21), (37, 21), (38, 21), (39, 21), (40, 21), (41, 21), (42, 21),
    ]
    near_lower = [
        (30, 23), (31, 23), (32, 23), (33, 23), (34, 22), (35, 22),
        (36, 22), (37, 22), (38, 22), (39, 22),
    ]
    near_curl = [
        (43, 20), (44, 19), (44, 18), (44, 17),
        (43, 16), (42, 16), (41, 16),
        (40, 17), (40, 18), (41, 19), (42, 18),
    ]
    draw_twig_shaft_with_curl(img, near_shaft, near_lower, near_curl, cedar, wood)

    # 8. Near-side solid wooden wheels (foreground)
    draw_solid_wheel(img, 13.0, 25.0, 5.0, 5.0, is_near=True)
    draw_solid_wheel(img, 27.0, 25.0, 5.0, 5.0, is_near=True)

    return img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Expected output directory path in sys.argv[1]")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-rose-petal-slipper-chair", (32, 32), draw_rose_petal_slipper_chair()),
        ("fa-teacup-lily-pond", (32, 32), draw_teacup_lily_pond()),
        ("fa-hazelnut-carriage", (48, 32), draw_hazelnut_carriage()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(str(out_path), format="PNG")


if __name__ == "__main__":
    main()