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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        self.draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_tilted_book(c, x0, y0, ramp, emblem_style=0):
    cream = PAL["cream"]
    gold = PAL["yellow"]
    g_hi = gold[5]
    g_mid = gold[3]

    # 13x10 pixel template for a thick hardcover book tilted down-right onto the floor
    # Codes: '.': skip, '0'..'5': ramp shade, 'A'..'D': cream[5]..cream[2], 'G'/'g': gold
    rows = [
        "...000.......",
        "..054400.....",
        ".054334400...",
        "054333334400.",
        "0204333333320",
        "0AA04333320C0",
        ".0BAA04320BC0",
        "..02BAA00ABD0",
        "....022BAB210",
        "......000000.",
    ]
    code_map = {
        "0": ramp[0],
        "1": ramp[1],
        "2": ramp[2],
        "3": ramp[3],
        "4": ramp[4],
        "5": ramp[5],
        "A": cream[5],
        "B": cream[4],
        "C": cream[3],
        "D": cream[2],
    }

    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                c.px(x0 + dx, y0 + dy, code_map[ch])

    # Distinct gold spine bands and cover accents per book
    if emblem_style == 0:
        c.px(x0 + 3, y0 + 2, g_hi)
        c.px(x0 + 2, y0 + 3, g_mid)
        c.px(x0 + 6, y0 + 4, g_hi)
        c.px(x0 + 7, y0 + 4, g_mid)
    elif emblem_style == 1:
        c.px(x0 + 4, y0 + 2, g_hi)
        c.px(x0 + 2, y0 + 3, g_hi)
        c.px(x0 + 6, y0 + 3, g_hi)
        c.px(x0 + 5, y0 + 4, g_mid)
        c.px(x0 + 7, y0 + 4, g_mid)
        c.px(x0 + 6, y0 + 5, g_mid)
    else:
        c.px(x0 + 3, y0 + 2, g_hi)
        c.px(x0 + 5, y0 + 3, g_hi)
        c.px(x0 + 6, y0 + 4, g_hi)
        c.px(x0 + 7, y0 + 5, g_mid)
        c.px(x0 + 9, y0 + 4, g_mid)


def make_tipped_book_barrow():
    random.seed(101)
    c = PixelCanvas(48, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    steel = PAL["steel"]
    asphalt = PAL["asphalt"]

    # 1. Opaque soft contact shadows on floor
    # Drop shadow beneath lifted rear legs (air gap above at y=25..26)
    c.hline(12, 16, 28, asphalt[1])
    c.hline(13, 15, 27, asphalt[1])
    c.hline(13, 15, 28, asphalt[0])

    # Wheel contact shadow
    c.hline(21, 30, 29, asphalt[1])
    c.hline(23, 28, 29, asphalt[0])
    c.hline(22, 29, 30, asphalt[1])

    # Tipped front nose & floor-touching book shadows
    c.hline(34, 41, 20, asphalt[1])
    c.hline(35, 40, 21, asphalt[0])
    c.hline(38, 45, 24, asphalt[1])
    c.hline(39, 44, 25, asphalt[0])
    c.hline(33, 44, 29, asphalt[1])
    c.hline(35, 42, 29, asphalt[0])
    c.hline(35, 43, 30, asphalt[1])

    def y_back(x):
        return int(round(3.0 + (x - 10) * 10.0 / 26.0))

    def y_front(x):
        return y_back(x) + 10

    # 2. Back handle (raised high on left)
    for x in range(2, 11):
        yh = int(round(1.0 + (x - 2) * 2.3 / 8.0))
        c.px(x, yh, wood[0])
        c.px(x, yh + 1, cedar[4] if x < 5 else cedar[5])
        c.px(x, yh + 2, wood[3])
        c.px(x, yh + 3, wood[0])
    c.vline(2, 2, 3, wood[0])

    # 3. Back rear leg (receding behind bed, lifted above ground)
    c.vline(14, 15, 19, wood[0])
    c.vline(15, 15, 18, wood[2])
    c.px(15, 19, wood[0])
    c.vline(16, 15, 19, wood[0])

    # 4. Back nose horn sloping down-right
    for dx in range(5):
        x = 36 + dx
        yn = 13 + dx
        c.px(x, yn, wood[0])
        c.px(x, yn + 1, cedar[4])
        c.px(x, yn + 2, wood[3])
        c.px(x, yn + 3, wood[0])
    c.vline(40, 17, 19, wood[0])

    # 5. Oak barrow bed (3/4 top-down interior planks, back rail, headboard)
    for x in range(10, 37):
        yb = y_back(x)
        yf = y_front(x)
        c.px(x, yb - 1, wood[0])
        c.px(x, yb, cedar[5] if x < 26 else cedar[4])
        c.px(x, yb + 1, wood[2])
        c.px(x, yb + 2, wood[3])

        for y in range(yb + 3, yf):
            dy = y - (yb + 3)
            if dy in (2, 5):
                col = wood[2]
            elif dy in (3, 6):
                col = cedar[5] if x < 21 else cedar[4]
            else:
                col = cedar[3] if x < 27 else wood[4]
            c.px(x, y, col)

        if x in (13, 24):
            c.px(x, yb + 4, wood[1])
            c.px(x, yb + 7, wood[1])

    # Slide-scuff highlights along planks leading toward sliding books
    for x in range(16, 28):
        yb = y_back(x)
        c.px(x, yb + 4, cedar[5])
        if x >= 19:
            c.px(x, yb + 8, cedar[5])

    # Raised left headboard
    c.vline(9, 3, 14, wood[0])
    c.px(10, 2, wood[0])
    c.vline(10, 3, 12, cedar[5])
    c.vline(10, 13, 15, wood[3])
    c.px(10, 16, wood[0])
    c.px(11, 3, wood[0])
    c.vline(11, 4, 12, cedar[3])
    c.vline(11, 13, 16, wood[4])

    # Front nose cross-sill closing the oak bed frame
    c.vline(36, 14, 24, wood[3])
    c.vline(37, 15, 24, wood[0])

    # 6. Single spoked oak wheel with iron tire (x=21..30, y=20..29)
    cx, cy = 25.5, 24.5
    for y in range(20, 30):
        for x in range(21, 31):
            d = math.hypot(x - cx, y - cy)
            if 3.85 <= d <= 4.75:
                if d >= 4.25 or (x > cx + 1.5 and y > cy + 1.5):
                    c.px(x, y, steel[0])
                elif x < cx and y < cy:
                    c.px(x, y, steel[5])
                else:
                    c.px(x, y, steel[3])
            elif 2.75 <= d < 3.85:
                if x < cx and y < cy:
                    c.px(x, y, cedar[4])
                elif y > cy + 0.5:
                    c.px(x, y, wood[2])
                else:
                    c.px(x, y, wood[4])

    # 4 cardinal wooden spokes leaving 4 open spoke windows
    c.hline(25, 26, 22, cedar[4])
    c.hline(25, 26, 23, wood[4])
    c.hline(25, 26, 26, wood[3])
    c.hline(25, 26, 27, wood[2])
    c.vline(23, 24, 25, cedar[4])
    c.vline(24, 24, 25, wood[4])
    c.vline(27, 24, 25, wood[4])
    c.vline(28, 24, 25, wood[3])

    # Central iron hub
    c.px(25, 24, steel[5])
    c.px(26, 24, steel[3])
    c.px(25, 25, steel[3])
    c.px(26, 25, steel[1])

    # 7. Front side board, iron corner straps, axle bracket, front handle, front leg, nose skid
    for x in range(10, 37):
        yf = y_front(x)
        c.px(x, yf - 1, wood[0])
        c.px(x, yf, cedar[5] if x < 24 else cedar[4])
        c.px(x, yf + 1, wood[4] if x < 26 else wood[3])
        c.px(x, yf + 2, wood[3] if x < 26 else wood[2])
        if 22 <= x <= 29:
            # Slight wheel-arch cutout so all 4 wheel spoke windows stay clear
            c.px(x, yf + 3, wood[0])
        else:
            c.px(x, yf + 3, wood[2])
            c.px(x, yf + 4, wood[0])

    # Iron corner straps on front side board
    for bx in (11, 34):
        yf = y_front(bx)
        c.px(bx, yf, steel[5])
        c.px(bx, yf + 1, steel[3])
        c.px(bx, yf + 2, steel[2])
        c.px(bx, yf + 3, steel[0])

    # Wheel axle bracket arms connecting frame to hub
    c.px(22, 21, steel[3])
    c.px(23, 22, steel[4])
    c.px(24, 23, steel[2])
    c.px(29, 23, steel[2])
    c.px(28, 24, steel[1])

    # Front handle (parallel in 3/4 view below back handle)
    for x in range(2, 11):
        yh = int(round(10.0 + (x - 2) * 3.0 / 8.0))
        c.px(x, yh, wood[0])
        c.px(x, yh + 1, cedar[5])
        c.px(x, yh + 2, wood[4])
        c.px(x, yh + 3, wood[2])
        c.px(x, yh + 4, wood[0])
    c.vline(2, 11, 13, wood[0])

    # Front rear leg (lifted in air, ending at y=24 above y=27..28 floor shadow)
    c.vline(11, 18, 24, wood[0])
    c.vline(12, 18, 23, cedar[4])
    c.px(12, 24, wood[0])
    c.vline(13, 18, 23, wood[3])
    c.px(13, 24, wood[0])
    c.vline(14, 18, 24, wood[0])
    # Diagonal leg brace
    for i in range(4):
        c.px(14 + i, 22 - (i // 2), wood[3])
        c.px(14 + i, 23 - (i // 2), wood[0])

    # Front nose skid tipped directly onto the floor at y=28
    for dx in range(5):
        x = 35 + dx
        yn = 23 + dx
        c.px(x, yn, wood[0])
        c.px(x, yn + 1, cedar[4])
        if yn + 2 <= 28:
            c.px(x, yn + 2, wood[3])
        if yn + 3 <= 28:
            c.px(x, yn + 3, wood[0])
    c.hline(36, 39, 28, wood[0])

    # 8. Three thick books sliding down the sloped bed until their covers touch the floor
    draw_tilted_book(c, 28, 11, PAL["blue"], emblem_style=0)
    draw_tilted_book(c, 33, 15, PAL["green"], emblem_style=1)
    draw_tilted_book(c, 31, 19, PAL["red"], emblem_style=2)

    return c.img


def make_scroll_shaped_footrest():
    random.seed(202)
    c = PixelCanvas(32, 16)
    cream = PAL["cream"]
    dwood = PAL["darkwood"]
    asphalt = PAL["asphalt"]

    # 1. Opaque soft contact shadow on floor
    c.hline(3, 28, 15, asphalt[1])
    c.hline(6, 25, 15, asphalt[0])
    c.px(3, 14, asphalt[1])
    c.hline(27, 29, 14, asphalt[1])

    # 2. Dark wooden wedge visible underneath (thick on left, tapering down to right)
    c.hline(4, 26, 14, dwood[0])
    # 3/4 left cheek of wooden wedge
    c.vline(4, 11, 13, dwood[0])
    c.px(5, 11, dwood[4])
    c.vline(5, 12, 13, dwood[3])
    c.vline(6, 10, 12, dwood[5])
    c.px(6, 13, dwood[4])

    # Tapering front face of dark wooden wedge
    for x in range(7, 27):
        if x <= 14:
            wtop = 9
        elif x <= 18:
            wtop = 10
        elif x <= 22:
            wtop = 11
        elif x <= 24:
            wtop = 12
        else:
            wtop = 13

        if x == 26:
            c.px(x, 13, dwood[0])
            continue

        for y in range(wtop, 14):
            if y == wtop:
                col = dwood[1]
            elif y == 12 and x <= 16:
                col = dwood[5]
            elif y == 13:
                col = dwood[2]
            elif x <= 15:
                col = dwood[4]
            else:
                col = dwood[3]
            c.px(x, y, col)

    # 3. Broad cream leather half-open scroll deck (x=10..30)
    for x in range(10, 28):
        yb = 2 if x == 10 else (4 if x == 27 else 3)
        if x <= 14:
            y_bot = 9
        elif x <= 19:
            y_bot = 10
        elif x <= 24:
            y_bot = 11
        else:
            y_bot = 12
        y_bevel = y_bot - 2

        c.px(x, yb, cream[0])
        for y in range(yb + 1, y_bevel + 1):
            if x == 10:
                col = cream[3]
            elif x == 11:
                col = cream[4]
            elif x <= 21:
                if y <= yb + 2:
                    col = cream[6]
                elif y == y_bevel:
                    col = cream[6] if x <= 18 else cream[5]
                else:
                    col = cream[5]
            else:
                col = cream[5] if y <= yb + 2 else cream[4]
            c.px(x, y, col)

        # Saddle stitching along back and front edges
        if 13 <= x <= 25 and x % 2 == 1:
            c.px(x, yb + 1, cream[3])
            c.px(x, y_bevel, cream[4] if x > 20 else cream[3])

        # Front cushioned edge thickness + dark cream outline above wooden wedge
        c.px(x, y_bot - 1, cream[3] if x <= 22 else cream[2])
        c.px(x, y_bot, cream[0])

    # Subtle upholstered leather dimples on top plane
    for tx in (16, 22):
        c.px(tx, 6, cream[2])
        c.px(tx + 1, 6, cream[6])

    # Gently downward-curled right scroll edge (x=27..30)
    c.px(27, 4, cream[0])
    c.vline(27, 5, 8, cream[4])
    c.vline(27, 9, 10, cream[3])
    c.px(27, 11, cream[2])
    c.px(27, 12, cream[0])

    c.px(28, 4, cream[0])
    c.vline(28, 5, 8, cream[4])
    c.vline(28, 9, 10, cream[3])
    c.px(28, 11, cream[2])
    c.px(28, 12, cream[1])
    c.px(28, 13, cream[0])

    c.px(29, 5, cream[0])
    c.vline(29, 6, 8, cream[3])
    c.vline(29, 9, 11, cream[2])
    c.px(29, 12, cream[1])
    c.px(29, 13, cream[0])

    c.vline(30, 6, 12, cream[0])

    # 4. One raised cylindrical leather scroll roll on the left (x=2..11, y=1..11)
    # Top rounded plane of the raised roll
    c.hline(4, 10, 1, cream[0])
    c.px(3, 2, cream[0])
    c.hline(4, 9, 2, cream[5])
    c.px(10, 2, cream[4])
    c.px(11, 2, cream[0])

    c.px(3, 3, cream[0])
    c.hline(4, 9, 3, cream[6])
    c.px(10, 3, cream[5])
    c.px(11, 3, cream[2])

    c.px(2, 4, cream[0])
    c.hline(3, 9, 4, cream[5])
    c.px(10, 4, cream[4])
    c.px(11, 4, cream[3])

    c.px(2, 5, cream[0])
    c.px(3, 5, cream[4])
    c.hline(4, 8, 5, cream[3])
    c.px(9, 5, cream[4])
    c.px(10, 5, cream[2])

    # Front coiled spiral end-face of the scroll roll (x=2..10, y=6..11)
    spiral_rows = [
        "045555431",
        "053100342",
        "040564032",
        "031023130",
        ".0334432.",
        "..000000.",
    ]
    for dy, row in enumerate(spiral_rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                c.px(2 + dx, 6 + dy, cream[int(ch)])

    return c.img


def make_open_clamshell_folio_case():
    random.seed(303)
    c = PixelCanvas(32, 32)
    blue = PAL["blue"]
    cream = PAL["cream"]
    brass = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # 1. Scalloped floor contact shadow
    c.hline(10, 21, 30, asphalt[1])
    c.hline(13, 18, 30, asphalt[0])
    c.hline(6, 25, 29, asphalt[1])
    c.hline(9, 22, 29, asphalt[0])
    c.hline(3, 6, 28, asphalt[1])
    c.hline(25, 28, 28, asphalt[1])

    # 2. Upper fan-ribbed blue cover opened like a scallop shell (y=2..14)
    upper_mask = [[False] * 32 for _ in range(32)]
    for y in range(2, 15):
        for x in range(2, 30):
            dx = x - 15.5
            dy = 16.2 - y
            theta = math.degrees(math.atan2(dx, dy))
            if abs(theta) > 76.0:
                continue
            rn = math.hypot(dx / 13.8, (14.5 - y) / 12.0)
            r_max = 1.0 + 0.065 * math.cos(math.radians(theta * 15.0))
            if rn <= r_max:
                upper_mask[y][x] = True

    upper_outline = [[False] * 32 for _ in range(32)]
    for y in range(2, 15):
        for x in range(2, 30):
            if not upper_mask[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny < 15 and not upper_mask[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                upper_outline[y][x] = True
                c.px(x, y, blue[0])

    for y in range(2, 15):
        for x in range(2, 30):
            if not upper_mask[y][x] or upper_outline[y][x]:
                continue
            dx = x - 15.5
            dy = 16.2 - y
            theta = math.degrees(math.atan2(dx, dy))
            rib_c = max(-72.0, min(72.0, round(theta / 24.0) * 24.0))
            offset = (theta - rib_c) / 12.0

            if upper_outline[y - 1][x]:
                col = blue[5] if x <= 18 else blue[4]
            elif y == 14:
                col = blue[1]
            elif abs(offset) > 0.76:
                col = blue[1]
            elif offset <= 0.12:
                if theta <= 4.0 and y <= 8 and offset > -0.45:
                    col = blue[5]
                elif theta <= 30.0:
                    col = blue[4]
                else:
                    col = blue[3]
            else:
                if theta < -22.0:
                    col = blue[3]
                elif theta > 55.0:
                    col = blue[1]
                else:
                    col = blue[2]
            c.px(x, y, col)

    # 3. Lower fan-ribbed blue cover on floor (top plane + fluted 3D front wall)
    lower_top = [[False] * 32 for _ in range(32)]
    for y in range(15, 27):
        for x in range(2, 30):
            dx = x - 15.5
            if abs(dx) > 7.5 + (y - 15) * 2.3:
                continue
            dy = max(0.2, (y - 15.0) * 1.25)
            theta = math.degrees(math.atan2(dx, dy))
            rn = math.hypot(dx / 13.8, (y - 15.0) / 10.3)
            r_max = 1.0 + 0.065 * math.cos(math.radians(theta * 15.0))
            if rn <= r_max:
                lower_top[y][x] = True

    lower_wall = [[False] * 32 for _ in range(32)]
    for y in range(19, 29):
        for x in range(2, 30):
            if lower_top[y][x]:
                continue
            for k in (1, 2, 3):
                if y - k >= 15 and lower_top[y - k][x]:
                    lower_wall[y][x] = True
                    break

    lower_all = [[lower_top[y][x] or lower_wall[y][x] for x in range(32)] for y in range(32)]
    lower_outline = [[False] * 32 for _ in range(32)]

    for y in range(15, 29):
        for x in range(2, 30):
            if not lower_all[y][x]:
                continue
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny == 14 and upper_mask[14][nx]:
                    continue
                if not (0 <= nx < 32 and 0 <= ny < 32) or not lower_all[ny][nx]:
                    is_edge = True
                    break
            if is_edge:
                lower_outline[y][x] = True
                c.px(x, y, blue[0])

    for y in range(15, 29):
        for x in range(2, 30):
            if not lower_all[y][x] or lower_outline[y][x]:
                continue
            dx = x - 15.5
            dy = max(0.2, (y - 15.0) * 1.25)
            theta = math.degrees(math.atan2(dx, dy))
            rib_c = max(-72.0, min(72.0, round(theta / 24.0) * 24.0))
            offset = (theta - rib_c) / 12.0

            if lower_top[y][x]:
                if lower_wall[y + 1][x]:
                    col = blue[5] if x <= 17 else blue[4]
                elif abs(offset) > 0.76:
                    col = blue[1]
                elif offset <= 0.12:
                    col = blue[4] if theta <= 24.0 else blue[3]
                else:
                    col = blue[3] if theta < -15.0 else blue[2]
            else:
                # Fluted 3D front face of lower scallop valve
                if abs(offset) > 0.72:
                    col = blue[1]
                elif offset <= 0.15:
                    col = blue[3] if x <= 19 else blue[2]
                else:
                    col = blue[2] if x <= 16 else blue[1]
            c.px(x, y, col)

    # Central hinge crease & brass hinge knuckles
    c.hline(7, 24, 15, blue[0])
    for hx in (7, 23):
        c.px(hx, 14, brass[5])
        c.px(hx + 1, 14, brass[3])
        c.px(hx, 15, brass[2])
        c.px(hx + 1, 15, brass[0])

    # Recessed shell cradle shadow around the seated square cream folios
    c.vline(8, 16, 23, blue[1])
    c.vline(23, 16, 23, blue[1])

    # 4. Square cream folios seated in the lower half (x=9..22, y=14..24)
    c.hline(9, 22, 14, cream[0])
    c.vline(9, 14, 24, cream[0])
    c.vline(22, 14, 24, cream[0])
    c.hline(9, 22, 24, cream[0])

    # Top square folio sheet (14x8 in 3/4 perspective)
    for y in range(15, 21):
        for x in range(10, 22):
            if (x <= 18 and y <= 17) or x == 10 or y == 15:
                col = cream[6]
            elif x >= 19 and y >= 19:
                col = cream[4]
            else:
                col = cream[5]
            c.px(x, y, col)

    # Delicate archival border & manuscript lines on top folio
    c.hline(12, 19, 16, cream[3])
    c.hline(12, 19, 19, cream[3])
    c.vline(12, 16, 19, cream[3])
    c.vline(19, 16, 19, cream[3])
    c.hline(14, 17, 17, cream[2])
    c.hline(14, 16, 18, cream[2])

    # Layered stack of cream folio sheets visible along the front face (y=21..23)
    for x in range(10, 22):
        c.px(x, 21, cream[4] if x <= 13 else cream[3])
        c.px(x, 22, cream[5] if x <= 16 else cream[4])
        c.px(x, 23, cream[4] if x in (10, 11, 19, 20) else cream[2])

    # 5. Brass latch catch on upper lid apex + prominent front brass clasp in front of folios
    c.hline(14, 17, 2, brass[0])
    c.px(14, 3, brass[0])
    c.px(15, 3, brass[5])
    c.px(16, 3, brass[3])
    c.px(17, 3, brass[0])
    c.hline(15, 16, 4, brass[0])

    # Front brass clasp (x=13..18, y=23..28) seated directly in front of the folios
    c.hline(13, 18, 23, brass[0])
    c.px(13, 24, brass[0])
    c.hline(14, 15, 24, brass[5])
    c.hline(16, 17, 24, brass[4])
    c.px(18, 24, brass[0])

    c.px(13, 25, brass[0])
    c.px(14, 25, brass[4])
    c.hline(15, 16, 25, brass[3])
    c.px(17, 25, brass[2])
    c.px(18, 25, brass[0])

    c.px(13, 26, brass[0])
    c.px(14, 26, brass[4])
    c.hline(15, 16, 26, brass[0])
    c.px(17, 26, brass[2])
    c.px(18, 26, brass[0])

    c.px(13, 27, brass[0])
    c.hline(14, 15, 27, brass[3])
    c.px(16, 27, brass[2])
    c.px(17, 27, brass[1])
    c.px(18, 27, brass[0])

    c.hline(14, 17, 28, brass[0])

    return c.img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tipped-book-barrow", (48, 32), make_tipped_book_barrow()),
        ("fa-scroll-shaped-footrest", (32, 16), make_scroll_shaped_footrest()),
        ("fa-open-clamshell-folio-case", (32, 32), make_open_clamshell_folio_case()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, sprite_id, size)
        img.save(os.path.join(str(out_dir), f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()