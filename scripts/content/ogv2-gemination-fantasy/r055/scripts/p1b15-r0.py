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
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return TRANSPARENT

    def rect(self, x0, y0, x1, y1, color):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.img.putpixel((x, y), color)

    def hspan(self, x0, x1, y, color):
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.img.putpixel((x, y), color)


def in_ellipse(x, y, cx, cy, rx, ry):
    dx = (x - cx) / rx
    dy = (y - cy) / ry
    return (dx * dx + dy * dy) <= 1.0


def draw_x_bar(c, x_top, x_bot, y_top, y_bot, outline, hi, lo):
    span = float(y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / span
        xc = int(round(x_top + (x_bot - x_top) * t))
        if y == y_bot:
            c.hspan(xc - 1, xc + 2, y, outline)
        else:
            c.px(xc - 1, y, outline)
            c.px(xc, y, hi)
            c.px(xc + 1, y, lo)
            c.px(xc + 2, y, outline)


def build_supper_tray_stand():
    # 48x32: Broad oval serving tray across two folding X-shaped legs,
    # tall cutout handles at each end, checked cloth folded over front lip.
    c = SpriteCanvas(48, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    cream = PAL["cream"]
    red = PAL["red"]
    aka = PAL["aka"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadows under the two X-frames and center
    c.hspan(9, 38, 29, asphalt[0])
    c.hspan(18, 29, 30, asphalt[0])
    for fx in (8, 18, 29, 39):
        c.hspan(fx - 2, fx + 2, 29, kuro[0])
        c.hspan(fx - 1, fx + 1, 30, kuro[0])
        c.px(fx - 2, 30, asphalt[0])
        c.px(fx + 2, 30, asphalt[0])

    # 2. Rear lower trestle stretcher connecting the two folding X-legs
    c.hspan(10, 32, 25, dwood[0])
    c.hspan(10, 32, 26, dwood[2])
    c.hspan(10, 32, 27, dwood[0])

    # Back diagonal bars of Left X-leg (x=7..20) and Right X-leg (x=28..41)
    draw_x_bar(c, 18, 8, 15, 29, dwood[0], dwood[4], dwood[2])
    draw_x_bar(c, 39, 29, 15, 29, dwood[0], dwood[3], dwood[1])

    # Center pivot rod connecting left and right X hinges
    c.hspan(13, 34, 21, dwood[0])
    c.hspan(13, 34, 22, dwood[3])
    c.hspan(13, 34, 23, dwood[0])

    # Under-tray support rails
    c.hspan(9, 38, 16, dwood[1])
    c.hspan(9, 38, 17, dwood[0])

    # Front diagonal bars of Left X-leg and Right X-leg
    draw_x_bar(c, 8, 18, 15, 29, wood[0], wood[5], wood[3])
    draw_x_bar(c, 29, 39, 15, 29, wood[0], wood[4], wood[2])

    # Metal folding pivot pins at X intersections
    c.px(13, 22, steel[6])
    c.px(14, 22, steel[4])
    c.px(34, 22, steel[5])
    c.px(35, 22, steel[3])

    # 3. Broad oval serving tray (x=2..45, y=3..17)
    cx = 23.5
    top_cy, top_rx, top_ry = 9.0, 21.6, 5.9
    bot_cy, bot_rx, bot_ry = 11.2, 21.6, 6.1
    in_cy, in_rx, in_ry = 9.6, 18.8, 4.4

    def in_tray_vol(x, y):
        if in_ellipse(x, y, cx, top_cy, top_rx, top_ry):
            return True
        if in_ellipse(x, y, cx, bot_cy, bot_rx, bot_ry):
            return True
        if abs(x - cx) <= top_rx and top_cy <= y <= bot_cy:
            return True
        return False

    # Cast 1px under-tray shadow onto the top of the X-legs
    for x in range(2, 46):
        for y in range(14, 20):
            if not in_tray_vol(x, y) and in_tray_vol(x, y - 1):
                if c.get(x, y)[3] == 255:
                    c.px(x, y, dwood[0])

    # Fill outer tray shell & vertical front rim
    for y in range(2, 19):
        for x in range(1, 47):
            if in_tray_vol(x, y):
                is_edge = (
                    not in_tray_vol(x - 1, y)
                    or not in_tray_vol(x + 1, y)
                    or not in_tray_vol(x, y - 1)
                    or not in_tray_vol(x, y + 1)
                )
                if is_edge:
                    c.px(x, y, wood[0])
                else:
                    if x < 14:
                        c.px(x, y, wood[4])
                    elif x < 27:
                        c.px(x, y, wood[3])
                    elif x < 37:
                        c.px(x, y, wood[2])
                    else:
                        c.px(x, y, wood[1])

    # Top plane of rim
    for y in range(2, 17):
        for x in range(2, 46):
            if in_ellipse(x, y, cx, top_cy, top_rx, top_ry):
                is_top_outer = (
                    y <= 9
                    and (
                        not in_ellipse(x, y - 1, cx, top_cy, top_rx, top_ry)
                        or not in_ellipse(x - 1, y, cx, top_cy, top_rx, top_ry)
                        or not in_ellipse(x + 1, y, cx, top_cy, top_rx, top_ry)
                    )
                )
                if is_top_outer:
                    c.px(x, y, wood[0])
                else:
                    if x < 15:
                        c.px(x, y, cedar[5])
                    elif x < 31:
                        c.px(x, y, cedar[4])
                    else:
                        c.px(x, y, cedar[3])

    # Recessed oval tray bed (top plane clearly visible)
    for y in range(4, 15):
        for x in range(4, 44):
            if in_ellipse(x, y, cx, in_cy, in_rx, in_ry):
                top_edge = not in_ellipse(x, y - 1, cx, in_cy, in_rx, in_ry)
                top_wall = not in_ellipse(x, y - 2, cx, in_cy, in_rx, in_ry)
                bot_edge = not in_ellipse(x, y + 1, cx, in_cy, in_rx, in_ry)
                left_edge = not in_ellipse(x - 1, y, cx, in_cy, in_rx, in_ry)
                if top_edge:
                    # Inner crease below back rim
                    c.px(x, y, wood[1] if x < 24 else wood[2])
                elif top_wall:
                    # Back inner wall of tray rim (shadowed on left, lit on right)
                    if x < 16:
                        c.px(x, y, wood[2])
                    elif x < 30:
                        c.px(x, y, wood[3])
                    else:
                        c.px(x, y, wood[4])
                elif bot_edge:
                    c.px(x, y, wood[2])
                elif left_edge:
                    c.px(x, y, wood[2])
                else:
                    # Flat wooden tray floor with subtle plank grain
                    base = cedar[4] if (14 <= x <= 34 and y >= 9) else cedar[3]
                    if (y in (8, 11)) and ((x + y * 3) % 7 in (0, 1)):
                        base = cedar[2] if base == cedar[3] else cedar[3]
                    elif (y == 10) and ((x + 2) % 9 in (0, 1)):
                        base = cedar[5]
                    c.px(x, y, base)

    # Highlight along front rim crest
    for x in range(8, 39):
        for y in range(11, 16):
            if not in_ellipse(x, y, cx, in_cy, in_rx, in_ry) and in_ellipse(x, y - 1, cx, in_cy, in_rx, in_ry):
                c.px(x, y, cedar[6] if x < 22 else cedar[5])

    # 4. Tall arched cutout handles at both ends of the oval tray
    # Left handle (x=2..8)
    l_top = {2: 5, 3: 2, 4: 1, 5: 1, 6: 2, 7: 3, 8: 4}
    l_bot = {2: 12, 3: 13, 4: 14, 5: 14, 6: 15, 7: 15, 8: 14}
    for x in range(2, 9):
        ty, by = l_top[x], l_bot[x]
        for y in range(ty, by + 1):
            if x == 2 or y == ty or (x <= 5 and y == by):
                c.px(x, y, wood[0])
            elif y == ty + 1:
                c.px(x, y, cedar[6] if x in (4, 5) else cedar[5])
            elif x == 3:
                c.px(x, y, wood[4] if y < 9 else wood[3])
            else:
                if y < 10:
                    c.px(x, y, wood[4] if x < 7 else cedar[4])

    # Left handle cutout opening (angled 3/4 oval slot)
    l_hole = [(4, 5), (4, 6), (5, 4), (5, 5)]
    l_rim = [(3, 5), (3, 6), (4, 4), (4, 7), (5, 3), (5, 6), (6, 4), (6, 5)]
    for hx, hy in l_rim:
        c.px(hx, hy, wood[0])
    for hx, hy in l_hole:
        c.px(hx, hy, TRANSPARENT)

    # Right handle (x=39..45)
    r_top = {45: 5, 44: 2, 43: 1, 42: 1, 41: 2, 40: 3, 39: 4}
    r_bot = {45: 12, 44: 13, 43: 14, 42: 14, 41: 15, 40: 15, 39: 14}
    for x in range(39, 46):
        ty, by = r_top[x], r_bot[x]
        for y in range(ty, by + 1):
            if x == 45 or y == ty or (x >= 42 and y == by):
                c.px(x, y, wood[0])
            elif y == ty + 1:
                c.px(x, y, cedar[5] if x in (42, 43) else cedar[4])
            elif x == 44:
                c.px(x, y, wood[2] if y < 9 else wood[1])
            else:
                if y < 10:
                    c.px(x, y, cedar[4] if x <= 42 else wood[4])

    # Right handle cutout opening
    r_hole = [(43, 5), (43, 6), (42, 4), (42, 5)]
    r_rim = [(44, 5), (44, 6), (43, 4), (43, 7), (42, 3), (42, 6), (41, 4), (41, 5)]
    for hx, hy in r_rim:
        c.px(hx, hy, wood[0])
    for hx, hy in r_hole:
        c.px(hx, hy, TRANSPARENT)

    # 5. Checked cloth folded over the front lip (x=18..29, y=9..22)
    # Cast shadow to the right of the cloth on tray bed & front lip
    for y in range(10, 18):
        if c.get(30, y)[3] == 255 and c.get(30, y) != wood[0]:
            c.px(30, y, wood[1] if y >= 14 else wood[2])
    for y in range(21, 24):
        if c.get(30, y)[3] == 255 and c.get(30, y) != dwood[0]:
            c.px(30, y, dwood[1])

    def cloth_bounds(y):
        if y == 9:
            return (19, 28)
        if 10 <= y <= 20:
            return (18, 29)
        if y == 21:
            return (18, 29)
        if y == 22:
            return (19, 28)
        return None

    def in_cloth(x, y):
        b = cloth_bounds(y)
        if b is None:
            return False
        if y == 22 and x in (23, 24):
            return False
        return b[0] <= x <= b[1]

    for y in range(9, 23):
        for x in range(18, 30):
            if not in_cloth(x, y):
                continue
            gx = (x - 19) // 2
            gy = (y - 10) // 2
            # Gingham pattern: 0 = white/cream, 1 = mid red/pink check, 2 = deep red intersection
            if (gx % 2 == 0) and (gy % 2 == 0):
                cell = 0
            elif (gx % 2 == 1) and (gy % 2 == 1):
                cell = 2
            else:
                cell = 1

            is_border = (
                not in_cloth(x - 1, y)
                or not in_cloth(x + 1, y)
                or not in_cloth(x, y - 1)
                or not in_cloth(x, y + 1)
            )
            if is_border:
                c.px(x, y, cream[0] if cell == 0 else aka[0])
                continue

            # Lighting zones: flat on tray (10..13), rolled over front lip (14..15), hanging flap (16..21)
            pleat_shade = 1 if x in (23, 24, 28) and y >= 16 else 0
            if 14 <= y <= 15:
                # Top-lit lip fold
                if cell == 0:
                    col = cream[6]
                elif cell == 1:
                    col = red[4]
                else:
                    col = red[2]
            elif y <= 13:
                # Flat inside tray
                if cell == 0:
                    col = cream[5]
                elif cell == 1:
                    col = red[3]
                else:
                    col = red[2]
            else:
                # Vertical front drape
                if cell == 0:
                    col = cream[3] if pleat_shade else cream[4]
                elif cell == 1:
                    col = red[2] if pleat_shade else red[3]
                else:
                    col = red[1] if pleat_shade else red[2]
            c.px(x, y, col)

    return c.img


def build_pickled_eggs():
    # 32x32: Large square glass jar with round red lid on a flat wooden foot,
    # three large ivory eggs visible through amber brine at the front.
    c = SpriteCanvas(32, 32)
    wood = PAL["wood"]
    glass = PAL["glass"]
    white = PAL["white"]
    cream = PAL["cream"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    red = PAL["red"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Contact shadow under flat wooden foot
    c.hspan(5, 26, 30, kuro[0])
    c.px(4, 30, asphalt[0])
    c.px(27, 30, asphalt[0])
    c.px(3, 29, asphalt[0])
    c.px(28, 29, asphalt[0])

    # 2. Flat wooden foot (square-cornered coaster plinth in 3/4 view, x=3..28, y=23..29)
    def foot_top_span(y):
        if y == 23:
            return (6, 25)
        if y == 24:
            return (4, 27)
        if 25 <= y <= 27:
            return (3, 28)
        return None

    # Front vertical edge of wooden foot (y=27..29)
    for y in range(26, 30):
        x0, x1 = (4, 27) if y == 29 else (3, 28)
        for x in range(x0, x1 + 1):
            if y == 29 or x == x0 or x == x1:
                c.px(x, y, wood[0])
            else:
                if x < 10:
                    c.px(x, y, wood[4])
                elif x < 21:
                    c.px(x, y, wood[3])
                else:
                    c.px(x, y, wood[2])

    # Top plane of wooden foot (y=23..27)
    for y in range(23, 28):
        sp = foot_top_span(y)
        if not sp:
            continue
        x0, x1 = sp
        for x in range(x0, x1 + 1):
            if y == 23 or x == x0 or x == x1:
                c.px(x, y, wood[0])
            elif y == 27 and 4 <= x <= 27:
                # Crisp front bevel edge of foot top plane
                c.px(x, y, wood[5] if x < 18 else wood[4])
            else:
                c.px(x, y, wood[5] if x < 14 else (wood[4] if x < 23 else wood[3]))

    # 3. Large square glass jar (x=5..26, y=6..26)
    # Square prism in 3/4 view: flat front face x=8..23, beveled left/right sides x=5..7 and x=24..26
    def jar_y_bounds(x):
        if x in (5, 26):
            return (9, 24)
        if x in (6, 25):
            return (8, 25)
        if x in (7, 24):
            return (7, 26)
        if 8 <= x <= 23:
            return (6, 26)
        return None

    def in_jar(x, y):
        b = jar_y_bounds(x)
        return b is not None and b[0] <= y <= b[1]

    # Shadow of jar base on wooden foot
    c.hspan(7, 24, 27, wood[2])
    c.px(25, 26, wood[1])
    c.px(26, 25, wood[1])

    # Fill glass body interior (clear upper shoulder + glass wall)
    for x in range(5, 27):
        ty, by = jar_y_bounds(x)
        for y in range(ty, by + 1):
            is_edge = (
                not in_jar(x - 1, y)
                or not in_jar(x + 1, y)
                or not in_jar(x, y - 1)
                or not in_jar(x, y + 1)
            )
            if is_edge:
                c.px(x, y, glass[0])
            elif y <= 10:
                # Upper square glass shoulder plane
                c.px(x, y, glass[5] if x < 15 else (glass[4] if x < 22 else glass[3]))
            else:
                c.px(x, y, glass[4] if x < 16 else glass[3])

    # 4. Amber brine volume inside the square jar (x=6..25, y=10..25)
    for x in range(6, 26):
        b_top = 10 if 8 <= x <= 23 else 11
        b_bot = 24 if x in (6, 25) else 25
        for y in range(b_top, b_bot + 1):
            if y == b_top:
                # Top surface meniscus of amber brine
                c.px(x, y, yellow[4] if x < 18 else orange[4])
            elif y == b_top + 1 and 8 <= x <= 23:
                c.px(x, y, orange[4] if x < 20 else orange[3])
            else:
                # Glowing amber brine gradient (top-left lit to bottom-right deep amber)
                depth = (x - 6) * 0.45 + (y - 11) * 0.65
                if depth < 6.0:
                    col = orange[4]
                elif depth < 11.5:
                    col = orange[3]
                elif depth < 16.5:
                    col = orange[2]
                else:
                    col = orange[1]
                c.px(x, y, col)

    # Subtle pickling peppercorns suspended in the amber brine
    for px_x, px_y in ((8, 14), (23, 14), (15, 23), (24, 22)):
        c.px(px_x, px_y, orange[0])

    # 5. Three large ivory eggs visible through the amber brine at the front
    def draw_pickled_egg(ecx, ecy, erx, ery):
        for y in range(int(ecy - ery - 1), int(ecy + ery + 2)):
            for x in range(int(ecx - erx - 1), int(ecx + erx + 2)):
                dx = (x - ecx) / erx
                dy = (y - ecy) / ery
                d2 = dx * dx + dy * dy
                if d2 <= 1.0:
                    # Check if on egg perimeter
                    is_rim = False
                    for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                        ndx = (nx - ecx) / erx
                        ndy = (ny - ecy) / ery
                        if (ndx * ndx + ndy * ndy) > 1.0:
                            is_rim = True
                            break
                    if is_rim:
                        # Warm amber-refracted outline around ivory egg
                        c.px(x, y, orange[2] if (dx + dy) < 0.2 else orange[1])
                    else:
                        # Top-left lit ivory shading
                        lit = dx * 0.65 + dy * 0.65
                        if lit < -0.38:
                            c.px(x, y, cream[6])
                        elif lit < 0.08:
                            c.px(x, y, cream[5])
                        elif lit < 0.45:
                            c.px(x, y, cream[4])
                        elif lit < 0.72:
                            c.px(x, y, cream[3])
                        else:
                            c.px(x, y, yellow[3])

    # Back/upper-middle egg drawn first, then front-left and front-right eggs
    draw_pickled_egg(15.5, 15.0, 3.6, 4.3)
    draw_pickled_egg(11.0, 20.3, 3.6, 4.3)
    draw_pickled_egg(20.0, 20.3, 3.6, 4.3)

    # 6. Square glass shoulder edges, thick glass base refraction & specular highlights
    # Thick glass bottom refraction bar
    c.hspan(8, 17, 25, glass[5])
    c.hspan(18, 23, 25, orange[3])
    c.px(6, 23, glass[4])
    c.px(7, 24, glass[5])
    c.px(24, 24, glass[3])
    c.px(25, 23, glass[2])

    # Square shoulder bevel ridges in 3/4 view (front horizontal ridge at y=10, side diagonals)
    c.px(6, 9, glass[6])
    c.px(7, 10, white[6])
    c.hspan(8, 15, 10, glass[6])
    c.hspan(16, 22, 10, glass[5])
    c.px(23, 10, glass[5])
    c.px(24, 9, glass[4])
    c.px(25, 8, glass[3])

    # Vertical corner ridge highlights proving square cross-section
    for y in range(11, 24):
        if y != 19:
            c.px(7, y, white[6] if y < 18 else glass[6])
        c.px(24, y, orange[4] if 12 <= y <= 21 else glass[4])

    # Small glass glint on front pane upper-left
    c.px(9, 12, white[6])
    c.px(9, 13, glass[6])

    # Glass neck ring below red lid (x=9..22, y=7..8)
    c.hspan(9, 22, 8, glass[3])
    c.hspan(10, 17, 8, glass[5])

    # 7. Round red lid on top (x=8..23, y=1..8)
    lid_cx = 15.5
    top_lcy, lrx, lry = 3.6, 7.3, 2.3
    bot_lcy = 5.8

    def in_lid(x, y):
        if in_ellipse(x, y, lid_cx, top_lcy, lrx, lry):
            return True
        if in_ellipse(x, y, lid_cx, bot_lcy, lrx, lry):
            return True
        if abs(x - lid_cx) <= lrx and top_lcy <= y <= bot_lcy:
            return True
        return False

    # Lid side skirt with vertical grip ribs
    for y in range(1, 9):
        for x in range(8, 24):
            if in_lid(x, y):
                is_edge = (
                    not in_lid(x - 1, y)
                    or not in_lid(x + 1, y)
                    or not in_lid(x, y - 1)
                    or not in_lid(x, y + 1)
                )
                if is_edge:
                    c.px(x, y, red[0])
                else:
                    if x < 12:
                        col = red[4] if (x % 2 == 0) else red[3]
                    elif x < 18:
                        col = red[3] if (x % 2 == 0) else red[2]
                    else:
                        col = red[2] if (x % 2 == 0) else red[1]
                    c.px(x, y, col)

    # Lid 3/4 top circular plane
    for y in range(1, 7):
        for x in range(8, 24):
            if in_ellipse(x, y, lid_cx, top_lcy, lrx, lry):
                is_outer = (
                    y <= 3
                    and (
                        not in_ellipse(x, y - 1, lid_cx, top_lcy, lrx, lry)
                        or not in_ellipse(x - 1, y, lid_cx, top_lcy, lrx, lry)
                        or not in_ellipse(x + 1, y, lid_cx, top_lcy, lrx, lry)
                    )
                )
                if is_outer:
                    c.px(x, y, red[0])
                elif in_ellipse(x, y, lid_cx, top_lcy, 5.0, 1.3):
                    # Slightly recessed center disc on lid top
                    c.px(x, y, red[4] if (x + y) < 19 else red[3])
                else:
                    if x < 15 and y <= 4:
                        c.px(x, y, red[5])
                    elif x < 20:
                        c.px(x, y, red[4])
                    else:
                        c.px(x, y, red[3])

    return c.img


def build_copper_pudding_dome():
    # 32x16: Broad fluted copper dome on a low oval board,
    # dark plum-shaped knob on top, one yellow wedge of pudding peeking from under tilted front rim.
    c = SpriteCanvas(32, 16)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    brick = PAL["brick"]
    orange = PAL["orange"]
    aka = PAL["aka"]
    yellow = PAL["yellow"]
    maple = PAL["maple"]
    rooftile = PAL["rooftile"]
    pink = PAL["pink"]
    kuro = PAL["kuro"]
    asphalt = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the low oval board
    c.hspan(6, 25, 15, kuro[0])
    c.hspan(4, 5, 15, asphalt[0])
    c.hspan(26, 27, 15, asphalt[0])
    c.hspan(2, 4, 14, asphalt[0])
    c.hspan(27, 29, 14, asphalt[0])

    # 2. Low oval wooden board (x=1..30, y=7..14)
    bcx = 15.5
    b_top_cy, brx, bry = 10.3, 14.3, 3.0
    b_bot_cy = 11.6

    def in_board(x, y):
        if in_ellipse(x, y, bcx, b_top_cy, brx, bry):
            return True
        if in_ellipse(x, y, bcx, b_bot_cy, brx, bry):
            return True
        if abs(x - bcx) <= brx and b_top_cy <= y <= b_bot_cy:
            return True
        return False

    # Outer volume & front thickness of low oval board
    for y in range(7, 15):
        for x in range(1, 31):
            if in_board(x, y):
                is_edge = (
                    not in_board(x - 1, y)
                    or not in_board(x + 1, y)
                    or not in_board(x, y - 1)
                    or not in_board(x, y + 1)
                )
                if is_edge:
                    c.px(x, y, wood[0])
                else:
                    c.px(x, y, wood[4] if x < 11 else (wood[3] if x < 22 else wood[2]))

    # Top plane of low oval board
    for y in range(7, 14):
        for x in range(1, 31):
            if in_ellipse(x, y, bcx, b_top_cy, brx, bry):
                is_outer = (
                    y <= 10
                    and (
                        not in_ellipse(x, y - 1, bcx, b_top_cy, brx, bry)
                        or not in_ellipse(x - 1, y, bcx, b_top_cy, brx, bry)
                        or not in_ellipse(x + 1, y, bcx, b_top_cy, brx, bry)
                    )
                )
                if is_outer:
                    c.px(x, y, wood[0])
                else:
                    if x < 9:
                        c.px(x, y, cedar[5])
                    elif x < 20:
                        c.px(x, y, cedar[4])
                    else:
                        c.px(x, y, cedar[3])

    # Cast shadow on board under dome & lifted cavity
    for x in range(5, 27):
        for y in range(9, 13):
            if in_ellipse(x, y, bcx, b_top_cy, brx - 1.5, bry - 0.8):
                c.px(x, y, wood[2] if x < 15 else wood[1])

    # Dark hollow interior visible under the tilted front-right dome rim
    for x in range(14, 26):
        c.hspan(x, x, 8, dwood[0])
        c.hspan(x, x, 9, dwood[0])
    c.hspan(14, 25, 10, dwood[0])
    c.hspan(13, 16, 11, wood[1])

    # 3. One yellow wedge of pudding peeking out from under the tilted front rim (x=15..24, y=9..12)
    # Top triangular cut wedge surface
    c.hspan(19, 20, 9, yellow[5])
    c.hspan(21, 22, 9, yellow[4])
    c.hspan(17, 19, 10, yellow[5])
    c.hspan(20, 22, 10, yellow[4])
    c.px(23, 10, yellow[3])
    c.hspan(19, 20, 11, yellow[4])

    # Left radial cut face of pudding wedge
    c.px(16, 10, yellow[3])
    c.hspan(16, 18, 11, yellow[3])

    # Curved outer right face of pudding wedge
    c.hspan(21, 23, 11, yellow[2])

    # Dark golden-brown pudding outline where wedge sits on the board
    c.px(15, 11, yellow[0])
    c.px(24, 10, yellow[0])
    c.px(24, 11, yellow[0])
    c.hspan(16, 23, 12, yellow[0])

    # 4. Broad fluted copper dome tilted up on the front-right (x=4..27, y=2..11)
    # Top arch silhouette & tilted bottom rim (left rests on board at y=11, front-right lifts to y=8)
    dome_top = {
        4: 8, 5: 6, 6: 5, 7: 4, 8: 3, 9: 3,
        10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 2, 19: 2, 20: 2,
        21: 3, 22: 3, 23: 3, 24: 4, 25: 4, 26: 5, 27: 6,
    }
    # Left resting rim has subtle scalloped flute notches at x=7 and x=11; right lifts to y=8
    dome_bot = {
        4: 9, 5: 10, 6: 11, 7: 10, 8: 11, 9: 11, 10: 11, 11: 10, 12: 11,
        13: 10, 14: 10, 15: 9, 16: 9, 17: 9,
        18: 8, 19: 8, 20: 8, 21: 8, 22: 8, 23: 8, 24: 8, 25: 8,
        26: 8, 27: 9,
    }

    def in_dome(x, y):
        if x not in dome_top:
            return False
        return dome_top[x] <= y <= dome_bot[x]

    # 6 radial groove rays fanning out from the 3/4 crown collar around (14.5, 3.0) into 7 flutes
    groove_rays = [
        (11.2, 3.0, 7.0, 10.5),
        (12.8, 3.0, 11.0, 10.5),
        (14.3, 3.0, 14.8, 10.0),
        (15.7, 3.0, 18.5, 8.0),
        (17.1, 3.0, 22.0, 8.0),
        (18.5, 3.0, 25.0, 8.0),
    ]

    for x in range(4, 28):
        ty, by = dome_top[x], dome_bot[x]
        for y in range(ty, by + 1):
            is_outer = (
                not in_dome(x - 1, y)
                or not in_dome(x + 1, y)
                or y == ty
                or y == by
            )
            if is_outer:
                c.px(x, y, brick[0])
                continue

            # Check distance to nearest radial flute groove
            min_gdist = 99.0
            flute_side = 0.0
            for gx0, gy0, gx1, gy1 in groove_rays:
                if gy1 > gy0:
                    t = max(0.0, min(1.0, (y - gy0) / (gy1 - gy0)))
                else:
                    t = 0.0
                gx = gx0 + (gx1 - gx0) * t
                dist = abs(x - gx)
                if dist < min_gdist:
                    min_gdist = dist
                    flute_side = x - gx

            # Global top-left copper dome lighting (0 = brightest upper-left, higher = deeper right)
            global_shade = (x - 8) * 0.16 + (y - 3) * 0.14

            # Top collar plane around knob (y=3..4, x=10..19)
            if y <= 4 and 10 <= x <= 19:
                c.px(x, y, aka[7] if x < 14 else (aka[6] if x < 17 else orange[3]))
                continue

            if min_gdist < 0.48 and y >= 4:
                # Radial flute crease
                col = brick[3] if x < 15 else brick[2]
            else:
                # Convex rib between grooves: left half of each rib catches top-left metallic sheen
                rib_boost = -0.55 if (0.48 <= flute_side <= 1.7) else 0.25
                s = global_shade + rib_boost
                if s < 0.15:
                    col = aka[7]
                elif s < 0.85:
                    col = aka[6]
                elif s < 1.55:
                    col = orange[4]
                elif s < 2.25:
                    col = orange[3]
                elif s < 2.95:
                    col = brick[4]
                else:
                    col = brick[3]

                # Crisp copper lip reflection 1px above the lifted front rim
                if y == by - 1 and 15 <= x <= 24 and min_gdist >= 0.55:
                    col = orange[4] if x < 21 else orange[3]

            c.px(x, y, col)

    # 5. Dark plum-shaped knob on top of the tilted dome (x=12..16, y=0..3)
    c.hspan(13, 15, 0, maple[0])
    c.px(12, 1, maple[0])
    c.px(13, 1, pink[2])
    c.px(14, 1, pink[1])
    c.px(15, 1, rooftile[1])
    c.px(16, 1, maple[0])

    c.px(12, 2, maple[0])
    c.px(13, 2, pink[1])
    c.px(14, 2, rooftile[1])
    c.px(15, 2, rooftile[0])
    c.px(16, 2, maple[0])

    c.px(13, 3, maple[0])
    c.px(14, 3, rooftile[1])
    c.px(15, 3, maple[0])

    return c.img


def validate_sprite(img, sprite_id, expected_size):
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
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    random.seed(1337)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tavern-supper-tray-stand", (48, 32), build_supper_tray_stand()),
        ("fa-tavern-pickled-eggs", (32, 32), build_pickled_eggs()),
        ("fa-tavern-copper-pudding-dome", (32, 16), build_copper_pudding_dome()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()