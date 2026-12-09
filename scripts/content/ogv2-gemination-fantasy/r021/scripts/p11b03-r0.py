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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def pset(self, x, y, hex_color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = hex_to_rgba(hex_color)

    def hline(self, x1, x2, y, hex_color):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            self.pset(x, y, hex_color)

    def vline(self, x, y1, y2, hex_color):
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.pset(x, y, hex_color)

    def rect(self, x1, y1, x2, y2, hex_color):
        rgba = hex_to_rgba(hex_color)
        for y in range(max(0, min(y1, y2)), min(self.h, max(y1, y2) + 1)):
            for x in range(max(0, min(x1, x2)), min(self.w, max(x1, x2) + 1)):
                self.px[x, y] = rgba


def draw_single_ski(c, x0, y0):
    w = PALETTE["wood"]
    cd = PALETTE["cedar"]
    dw = PALETTE["darkwood"]
    rd = PALETTE["red"]
    yl = PALETTE["yellow"]

    # Upturned curled ski tip (dy = 0..10): rounded blunt arch curling up off the snow
    tip_rows = [
        # dy=0: blunt rounded Nordic tip top outline (never a pointy carrot cone)
        (2, [w[0], w[0], w[0]]),
        # dy=1: sunlit top edge of upturned tip curl
        (1, [w[0], cd[6], cd[6], cd[5], w[0]]),
        # dy=2: curled scroll crest catching top-left light + right thickness bevel
        (0, [w[0], cd[6], cd[6], cd[5], w[6], w[2], w[0]]),
        # dy=3..5: upturned vertical shovel face with dark right side-wall
        (0, [w[0], cd[5], w[6], w[6], w[5], w[1], w[0]]),
        (0, [w[0], w[6], w[6], w[5], w[4], w[1], w[0]]),
        (0, [w[0], w[5], w[5], w[4], w[4], w[2], w[0]]),
        # dy=6..8: concave bend trough where flat ski curves upward
        (0, [w[0], w[4], w[4], w[3], w[3], w[2], w[0]]),
        (0, [w[0], w[3], w[3], w[2], w[3], w[1], w[0]]),
        (0, [w[0], w[4], w[4], w[3], w[4], w[2], w[0]]),
        # dy=9: transition onto flat horizontal ski plank
        (0, [w[0], w[5], w[5], w[4], w[5], w[2], w[0]]),
    ]
    for dy, (dx_start, cols) in enumerate(tip_rows):
        for i, col in enumerate(cols):
            c.pset(x0 + dx_start + i, y0 + dy, col)

    # Long straight parallel wooden plank body (dy = 10..39)
    for dy in range(10, 40):
        left_bevel = cd[4] if dy in (12, 13, 33, 34) else w[6]
        left_plank = w[6] if dy in (15, 16, 35) else w[5]
        groove = w[3]
        right_plank = w[4] if dy >= 36 else w[5]
        row = [w[0], left_bevel, left_plank, groove, right_plank, w[2], w[0]]
        for dx, col in enumerate(row):
            c.pset(x0 + dx, y0 + dy, col)

    # Squared 3D wooden tail in 3/4 view (dy = 40..42)
    tail_rows = [
        [w[0], cd[4], w[6], w[5], w[5], w[2], w[0]],
        [w[0], w[2], w[2], w[1], w[2], w[1], w[0]],
        [w[0], w[0], w[0], w[0], w[0], w[0], w[0]],
    ]
    for i, row in enumerate(tail_rows):
        for dx, col in enumerate(row):
            c.pset(x0 + dx, y0 + 40 + i, col)

    # Dark leather/iron binding footplate in the middle (dy = 18..28)
    for dy in range(18, 28):
        plate = [dw[4], dw[3], dw[2], dw[3], dw[1]]
        for i, col in enumerate(plate):
            c.pset(x0 + 1 + i, y0 + dy, col)
    # 1px contact shadow of binding assembly onto lower ski wood
    for i, col in enumerate([w[3], w[2], w[2], w[3], w[1]]):
        c.pset(x0 + 1 + i, y0 + 28, col)

    # Thick arched red leather toe strap (dy = 19..23, wrapping 1px proud of ski edges)
    c.hline(x0, x0 + 6, y0 + 19, rd[0])
    toe_top = [rd[0], rd[4], rd[5], rd[5], rd[4], rd[4], rd[3], rd[2], rd[0]]
    toe_mid = [rd[0], rd[3], rd[4], yl[5], yl[3], rd[3], rd[3], rd[1], rd[0]]
    toe_bot = [rd[0], rd[1], rd[2], yl[3], yl[1], rd[2], rd[1], rd[1], rd[0]]
    for i, col in enumerate(toe_top):
        c.pset(x0 - 1 + i, y0 + 20, col)
    for i, col in enumerate(toe_mid):
        c.pset(x0 - 1 + i, y0 + 21, col)
    for i, col in enumerate(toe_bot):
        c.pset(x0 - 1 + i, y0 + 22, col)
    c.hline(x0, x0 + 6, y0 + 23, rd[0])
    # Shadow cast under raised toe strap onto footplate
    c.hline(x0 + 1, x0 + 5, y0 + 24, dw[0])

    # Red leather heel/ankle strap (dy = 25..27)
    heel_top = [rd[0], rd[4], rd[4], rd[3], rd[3], rd[2], rd[0]]
    heel_mid = [rd[0], rd[2], rd[2], rd[2], rd[1], rd[1], rd[0]]
    for dx, col in enumerate(heel_top):
        c.pset(x0 + dx, y0 + 25, col)
    for dx, col in enumerate(heel_mid):
        c.pset(x0 + dx, y0 + 26, col)
    c.hline(x0, x0 + 6, y0 + 27, rd[0])


def build_crooked_ski_pair():
    c = SpriteCanvas(32, 48)
    cw = PALETTE["coolwhite"]
    wh = PALETTE["white"]
    asph = PALETTE["asphalt"]

    # Organic scalloped 3/4 snowbank mask under the two parallel skis
    snow_spans = {
        8: [(5, 13), (17, 25)],
        9: [(4, 27)],
        10: [(3, 27)],
        11: [(3, 28)],
        12: [(3, 28)],
        13: [(3, 28)],
        14: [(3, 28)],
        15: [(2, 28)],
        16: [(2, 28)],
        17: [(2, 28)],
        18: [(2, 28)],
        19: [(2, 28)],
        20: [(2, 28)],
        21: [(2, 28)],
        22: [(3, 29)],
        23: [(3, 29)],
        24: [(3, 29)],
        25: [(3, 29)],
        26: [(3, 29)],
        27: [(3, 29)],
        28: [(3, 29)],
        29: [(2, 29)],
        30: [(2, 29)],
        31: [(2, 29)],
        32: [(2, 29)],
        33: [(2, 29)],
        34: [(2, 29)],
        35: [(2, 29)],
        36: [(2, 29)],
        37: [(3, 28)],
        38: [(3, 28)],
        39: [(3, 28)],
        40: [(3, 28)],
        41: [(3, 28)],
        42: [(3, 28)],
        43: [(4, 28)],
        44: [(4, 27)],
        45: [(5, 14), (16, 26)],
    }

    in_snow = set()
    for y, spans in snow_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                in_snow.add((x, y))

    # Ground contact shadow beneath the snowbank (opaque dark ramp shade)
    for (x, y) in in_snow:
        if (x, y + 1) not in in_snow and y + 1 < 48:
            c.pset(x, y + 1, asph[2])

    # Identify outer snow outline vs interior snow
    snow_outline = set()
    for (x, y) in in_snow:
        if (
            (x - 1, y) not in in_snow
            or (x + 1, y) not in in_snow
            or (x, y - 1) not in in_snow
            or (x, y + 1) not in in_snow
        ):
            snow_outline.add((x, y))

    snow_interior = in_snow - snow_outline

    # Shade 3/4 snowbank top plane and front thickness lip
    for (x, y) in snow_interior:
        # Check distance to bottom edge of snow at column x
        dist_bot = 0
        while (x, y + dist_bot + 1) in in_snow:
            dist_bot += 1

        if dist_bot == 1:
            col = cw[2] if x < 16 else cw[1]
        elif dist_bot == 2:
            col = cw[3] if x < 20 else cw[2]
        else:
            # Top snow surface lit from top-left
            if (x + y < 28) or (3 <= x <= 5 and 11 <= y <= 34) or (14 <= x <= 16 and 13 <= y <= 24):
                col = wh[6] if (x + y < 21 or (x == 4 and 13 <= y <= 22)) else cw[5]
            elif x >= 25 or y >= 39:
                col = cw[3]
            else:
                col = cw[4]
        c.pset(x, y, col)

    def set_snow_shadow(sx, sy, shade):
        if (sx, sy) in snow_interior:
            c.pset(sx, sy, shade)

    # Cast shadows of the two skis onto the snow (especially detached shadow under curled tips)
    for x0, y0 in [(6, 2), (18, 3)]:
        # Detached shadow on snow underneath the upturned curled tip
        for sy in range(y0 + 6, y0 + 11):
            set_snow_shadow(x0 + 6, sy, cw[1])
            set_snow_shadow(x0 + 7, sy, cw[1])
            set_snow_shadow(x0 + 8, sy, cw[2])
        # Tight right-side contact shadow along the flat ski body
        for sy in range(y0 + 11, y0 + 43):
            set_snow_shadow(x0 + 7, sy, cw[1])
            if sy in range(y0 + 20, y0 + 25):
                set_snow_shadow(x0 + 8, sy, cw[1])
                set_snow_shadow(x0 + 9, sy, cw[2])
            else:
                set_snow_shadow(x0 + 8, sy, cw[2])
        # Shadow under squared tail
        for sx in range(x0 + 1, x0 + 8):
            set_snow_shadow(sx, y0 + 43, cw[1])

    for (x, y) in snow_outline:
        c.pset(x, y, cw[0])

    # Draw two long, thin parallel wooden skis side by side on the snow
    draw_single_ski(c, 6, 2)
    draw_single_ski(c, 18, 3)

    return c.img


def build_trail_water_keg():
    c = SpriteCanvas(32, 32)
    w = PALETTE["wood"]
    cd = PALETTE["cedar"]
    dw = PALETTE["darkwood"]
    st = PALETTE["steel"]
    yl = PALETTE["yellow"]
    sr = PALETTE["straw"]
    asph = PALETTE["asphalt"]

    # 1. Soft opaque contact shadow on the ground beneath stand & spigot
    c.hline(5, 23, 27, asph[1])
    c.hline(4, 24, 28, asph[0])
    c.hline(25, 28, 28, asph[2])
    c.hline(4, 10, 29, asph[0])
    c.hline(11, 16, 29, asph[1])
    c.hline(17, 23, 29, asph[0])
    c.hline(24, 27, 29, asph[2])
    c.hline(5, 8, 30, asph[2])
    c.hline(18, 22, 30, asph[2])

    # 2. Rear cradle feet peeking behind the barrel in 3/4 perspective
    for bx in (8, 20):
        c.rect(bx, 24, bx + 2, 26, dw[0])
        c.pset(bx + 1, 25, dw[1])

    # 3. Plump horizontal barrel silhouette (x = 2..25)
    col_bounds = {
        2: (11, 17),
        3: (8, 20),
        4: (7, 21),
        5: (6, 22),
        6: (6, 22),
        7: (6, 22),
        8: (5, 23),
        9: (5, 23),
        10: (5, 23),
        11: (5, 23),
        12: (5, 23),
        13: (5, 23),
        14: (5, 23),
        15: (5, 23),
        16: (5, 23),
        17: (5, 23),
        18: (6, 22),
        19: (6, 22),
        20: (6, 22),
        21: (6, 22),
        22: (6, 22),
        23: (7, 21),
        24: (8, 20),
        25: (9, 19),
    }

    in_barrel = set()
    for x, (yt, yb) in col_bounds.items():
        for y in range(yt, yb + 1):
            in_barrel.add((x, y))

    barrel_outline = set()
    for (x, y) in in_barrel:
        if (
            (x - 1, y) not in in_barrel
            or (x + 1, y) not in in_barrel
            or (x, y - 1) not in in_barrel
            or (x, y + 1) not in in_barrel
        ):
            barrel_outline.add((x, y))

    # Shade horizontal oak staves: clearly lit top plane (y=6..12) above shaded front face (y=13..22)
    for (x, y) in in_barrel - barrel_outline:
        if y == 6:
            col = w[5]
        elif y == 7:
            col = cd[4] if x <= 14 else w[6]
        elif y == 8:
            col = cd[6] if x <= 11 else (cd[5] if x <= 18 else cd[4])
        elif y == 9:
            col = cd[5] if x <= 14 else cd[4]
        elif y == 10:
            col = w[4]  # Stave seam 1
        elif y == 11:
            col = cd[4] if x <= 12 else w[6]
        elif y == 12:
            col = w[6] if x <= 15 else w[5]
        elif y == 13:
            col = w[5]
        elif y == 14:
            col = w[3]  # Stave seam 2
        elif y == 15:
            col = w[5] if x <= 12 else w[4]
        elif y == 16:
            col = w[4]
        elif y == 17:
            col = w[4] if x <= 10 else w[3]
        elif y == 18:
            col = w[2]  # Stave seam 3
        elif y == 19:
            col = w[3]
        elif y == 20:
            col = w[2]
        else:
            col = w[1]
        c.pset(x, y, col)

    # Subtle wood grain accents along individual staves
    for gx, gy, gcol in [(4, 9, cd[6]), (10, 11, cd[5]), (11, 11, cd[5]), (12, 15, w[5]), (9, 17, w[3])]:
        if (gx, gy) in in_barrel - barrel_outline:
            c.pset(gx, gy, gcol)

    # Watertight wood[0] outline around barrel
    for (x, y) in barrel_outline:
        c.pset(x, y, w[0])

    # 4. Recessed flat elliptical wooden end on the right (x = 19..25, y = 6..22)
    # Lit outer-left wooden chime rim (x = 19..20)
    for y in range(7, 22):
        if y in (7, 8):
            c.pset(20, y, cd[5])
        elif 9 <= y <= 11:
            c.pset(19, y, cd[5])
        elif 12 <= y <= 14:
            c.pset(19, y, cd[4])
        elif 15 <= y <= 17:
            c.pset(19, y, w[5])
        elif 18 <= y <= 19:
            c.pset(19, y, w[4])
        else:
            c.pset(20, y, w[3] if y == 20 else w[2])

    # Recessed inner flat barrel head (x = 20..24)
    for y in range(7, 22):
        yt, yb = col_bounds[21]
        if y == 7:
            c.pset(21, y, w[1])
            c.pset(22, y, w[1])
        elif 8 <= y <= 19:
            # Deep 1px chime overhang shadow along left edge of flat head
            c.pset(20, y, w[1])
            c.pset(21, y, w[3] if y <= 11 or y >= 18 else w[4])
            c.pset(22, y, w[2] if y <= 10 or y >= 17 else w[3])  # Vertical head-plank seam
            if (23, y) not in barrel_outline and (23, y) in in_barrel:
                c.pset(23, y, w[1] if y == 8 else (w[4] if y <= 15 else w[3]))
            if (24, y) not in barrel_outline and (24, y) in in_barrel:
                c.pset(24, y, w[2] if y == 9 or y >= 15 else w[3])
        elif y == 20:
            c.pset(21, y, w[1])
            c.pset(22, y, w[2])
            c.pset(23, y, w[2])
        elif y == 21:
            c.pset(21, y, w[1])
            c.pset(22, y, w[1])

    # 5. Two curved iron hoops wrapping around the barrel body (steel ramp)
    for base_x in (6, 16):
        for y in range(5, 24):
            # Bow 1px leftward across the bulging equator to wrap cylindrically
            hx = base_x - 1 if 10 <= y <= 18 else base_x
            for dx in range(3):
                px_x = hx + dx
                yt, yb = col_bounds[px_x]
                if y < yt or y > yb:
                    continue
                if y == yt or y == yb:
                    c.pset(px_x, y, st[0])
                elif dx == 0:
                    c.pset(px_x, y, st[2] if y <= 10 else (st[1] if y <= 16 else st[0]))
                elif dx == 2:
                    c.pset(px_x, y, st[1] if y <= 11 else st[0])
                else:
                    if y <= 7:
                        c.pset(px_x, y, st[5])
                    elif y <= 9:
                        c.pset(px_x, y, st[6])
                    elif y <= 12:
                        c.pset(px_x, y, st[5])
                    elif y == 14:
                        c.pset(px_x, y, st[6])  # Single rivet highlight
                    elif y == 15:
                        c.pset(px_x, y, st[2])  # Single rivet shadow
                    elif y <= 16:
                        c.pset(px_x, y, st[4])
                    elif y <= 18:
                        c.pset(px_x, y, st[3])
                    elif y <= 20:
                        c.pset(px_x, y, st[2])
                    else:
                        c.pset(px_x, y, st[1])

    # 6. Small cork bung stopper centered on top plane (x = 10..14, y = 3..6)
    c.hline(11, 13, 3, sr[0])
    for i, col in enumerate([sr[0], sr[5], sr[4], sr[3], sr[0]]):
        c.pset(10 + i, 4, col)
    for i, col in enumerate([sr[0], sr[4], sr[3], sr[2], sr[0]]):
        c.pset(10 + i, 5, col)
    c.hline(11, 13, 6, sr[0])
    c.hline(11, 13, 7, w[3])

    # 7. Short wooden cradle stand underneath the barrel (darkwood ramp)
    # Left front saddle horn & short leg (x = 4..8, y = 19..28)
    c.hline(4, 6, 19, dw[0])
    for i, col in enumerate([dw[0], dw[5], dw[5], dw[0]]):
        c.pset(4 + i, 20, col)
    for i, col in enumerate([dw[0], dw[4], dw[3], dw[4], dw[0]]):
        c.pset(4 + i, 21, col)
    for i, col in enumerate([dw[0], dw[4], dw[3], dw[3], dw[0]]):
        c.pset(4 + i, 22, col)
    for y in range(23, 28):
        for i, col in enumerate([dw[0], dw[4], dw[3], dw[2], dw[0]]):
            c.pset(4 + i, y, col)
    c.hline(4, 8, 28, dw[0])

    # Right front saddle horn & short leg (x = 18..22, y = 20..28)
    c.hline(20, 21, 20, dw[0])
    for i, col in enumerate([dw[0], dw[5], dw[5], dw[0]]):
        c.pset(19 + i, 21, col)
    for i, col in enumerate([dw[0], dw[5], dw[3], dw[2], dw[0]]):
        c.pset(18 + i, 22, col)
    for y in range(23, 28):
        for i, col in enumerate([dw[0], dw[4], dw[3], dw[2], dw[0]]):
            c.pset(18 + i, y, col)
    c.hline(18, 22, 28, dw[0])

    # Horizontal cross-beam stretcher with visible 3/4 top plane (x = 8..18, y = 23..26)
    c.hline(8, 18, 23, dw[0])
    for x in range(8, 19):
        c.pset(x, 24, dw[5] if x <= 13 else dw[4])  # Lit top plane of beam
        c.pset(x, 25, dw[3] if x <= 13 else dw[2])  # Front face of beam
    c.hline(8, 18, 26, dw[0])

    # 8. Brass spigot mounted on the lower flat end (yellow ramp, x = 22..29, y = 12..20)
    # Shadow of spigot collar on flat wooden head
    c.pset(22, 18, w[1])
    c.pset(22, 19, w[1])

    spigot_pixels = {
        12: [(25, yl[0]), (26, yl[0]), (27, yl[0])],
        13: [(24, yl[0]), (25, yl[5]), (26, yl[4]), (27, yl[3]), (28, yl[0])],
        14: [(23, yl[0]), (25, yl[0]), (26, yl[3]), (27, yl[0])],
        15: [(22, yl[0]), (23, yl[4]), (24, yl[0]), (25, yl[0]), (26, yl[4]), (27, yl[0]), (28, yl[0])],
        16: [(22, yl[3]), (23, yl[3]), (24, yl[4]), (25, yl[5]), (26, yl[4]), (27, yl[4]), (28, yl[3]), (29, yl[0])],
        17: [(22, yl[0]), (23, yl[1]), (24, yl[2]), (25, yl[2]), (26, yl[2]), (27, yl[3]), (28, yl[2]), (29, yl[0])],
        18: [(23, yl[0]), (24, yl[0]), (25, yl[0]), (26, yl[0]), (27, yl[3]), (28, yl[2]), (29, yl[0])],
        19: [(26, yl[0]), (27, yl[3]), (28, yl[1]), (29, yl[0])],
        20: [(27, yl[0]), (28, yl[0])],
    }
    for sy, row in spigot_pixels.items():
        for sx, col in row:
            c.pset(sx, sy, col)

    return c.img


def validate_and_save(img, expected_size, out_path):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(f"Color #{r:02x}{g:02x}{b:02x} not in locked palette at index {idx}")

    img.save(out_path, "PNG")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    skis_img = build_crooked_ski_pair()
    validate_and_save(skis_img, (32, 48), os.path.join(out_dir, "fa-crooked-ski-pair.png"))

    keg_img = build_trail_water_keg()
    validate_and_save(keg_img, (32, 32), os.path.join(out_dir, "fa-trail-water-keg.png"))


if __name__ == "__main__":
    main()