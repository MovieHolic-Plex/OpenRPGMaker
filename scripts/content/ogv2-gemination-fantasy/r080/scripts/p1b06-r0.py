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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMP = {k: [hex_to_rgba(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for v in PALETTE_HEX.values() for c in v}
TRANSPARENT = (0, 0, 0, 0)


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.pix = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return TRANSPARENT

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0, y0, x1, y1, fill=None, outline=None):
        self.draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_tortoise_statue():
    c = SpriteCanvas(32, 32)
    rng = random.Random(101)

    ink = RAMP["ink"]
    pave = RAMP["pavement"]
    stone = RAMP["stone"]
    ib = RAMP["ibushi"]
    conc = RAMP["concrete"]
    cop = RAMP["orange"]

    # 1. Soft opaque contact shadow under the square plinth
    c.hline(4, 28, 29, ink[0])
    c.hline(5, 27, 30, pave[0])
    c.vline(29, 19, 28, pave[0])
    c.px(28, 29, pave[0])
    c.px(3, 28, ink[0])
    c.px(28, 28, ink[0])

    # 2. Square stone plinth (top plane y=16..23, front face y=24..28)
    c.rect(4, 17, 27, 23, fill=stone[3])
    c.rect(4, 17, 16, 22, fill=stone[4])
    c.hline(4, 13, 17, stone[5])
    c.rect(22, 17, 27, 22, fill=stone[2])

    # Plinth top front lip highlight
    c.hline(4, 15, 23, stone[6])
    c.hline(16, 22, 23, stone[5])
    c.hline(23, 27, 23, stone[4])

    # Plinth top outline
    c.hline(4, 27, 16, stone[0])
    c.vline(3, 17, 23, stone[0])
    c.vline(28, 17, 23, stone[0])

    # Plinth front vertical masonry face (y=24..28)
    c.rect(4, 24, 27, 27, fill=stone[2])
    c.hline(4, 14, 24, stone[4])
    c.hline(15, 22, 24, stone[3])
    c.hline(23, 27, 24, stone[2])

    # Carved ashlar blocks & vertical seams on front plinth face
    c.rect(4, 25, 10, 26, fill=stone[3])
    c.hline(4, 7, 25, stone[4])
    c.vline(11, 24, 27, stone[1])
    c.rect(12, 25, 19, 26, fill=stone[2])
    c.vline(12, 25, 26, stone[3])
    c.vline(20, 24, 27, stone[1])
    c.rect(21, 25, 27, 26, fill=stone[1])
    c.hline(21, 23, 25, stone[2])

    # Base molding shadow & plinth bottom outline
    c.hline(4, 11, 27, stone[2])
    c.hline(12, 27, 27, stone[1])
    c.vline(3, 24, 27, stone[0])
    c.vline(28, 24, 27, stone[0])
    c.hline(4, 27, 28, stone[0])

    # 3. Granite tortoise rear crouched haunches / hind feet on plinth corners
    c.rect(4, 14, 6, 17, fill=ib[4], outline=ib[0])
    c.px(5, 14, ib[5])
    c.hline(4, 6, 18, stone[2])

    c.rect(25, 14, 27, 17, fill=ib[2], outline=ib[0])
    c.px(26, 16, ib[1])
    c.hline(25, 27, 18, stone[1])

    # 4. Granite tortoise domed shell (x=5..26, y=4..19)
    shell_mask = set()
    for y in range(4, 20):
        rx = 10.6 if y < 15 else 11.0
        for x in range(5, 27):
            nx = (x - 15.5) / rx
            ny = (y - 12.3) / 8.0
            if nx * nx + ny * ny <= 1.0:
                shell_mask.add((x, y))

    for (x, y) in shell_mask:
        is_edge = any(
            (x + dx, y + dy) not in shell_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            c.px(x, y, ib[0])
        else:
            light = -(x - 15.5) * 0.08 - (y - 12.0) * 0.11
            if light > 0.65:
                col = ib[6]
            elif light > 0.25:
                col = ib[5]
            elif light > -0.15:
                col = ib[4]
            elif light > -0.55:
                col = ib[3]
            else:
                col = ib[2]
            # Subtle granite mineral speckles
            if rng.random() < 0.16:
                col = conc[5] if light > 0.2 else ib[2]
            c.px(x, y, col)

    # Carved marginal shell rim groove & scute seams around lower carapace
    for x in range(7, 25):
        rim_y = 16 if 10 <= x <= 21 else 15
        c.px(x, rim_y, ib[2] if x < 16 else ib[1])
        if rim_y + 1 < 19 and (x, rim_y + 1) in shell_mask:
            c.px(x, rim_y + 1, ib[5] if x < 14 else (ib[4] if x < 19 else ib[3]))
    for sx in (8, 11, 20, 23):
        c.vline(sx, 16, 17, ib[1])

    # 5. Tilted copper panning dish set into the shell dorsal socket
    # Rotated ~16 deg clockwise so top-left rim rises proud at y=2..4 and bottom-right sinks at y=14
    cx, cy = 15.3, 8.7
    ang = 0.28
    ca, sa = math.cos(ang), math.sin(ang)
    rx_p, ry_p = 8.2, 5.4

    # Raised exterior copper flank under the elevated left/front-left side of the tilted dish
    for y in range(5, 13):
        for x in range(7, 13):
            dx, dy = x - cx, y - 1.3 - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            r = math.hypot(u / rx_p, v / ry_p)
            if 0.85 <= r <= 1.04 and u < 0.5 and v > 0.8:
                c.px(x, y, cop[2] if x < 10 else cop[1])
                c.px(x, y + 1, cop[0])

    pan_mask = {}
    for y in range(2, 16):
        for x in range(6, 25):
            dx, dy = x - cx, y - cy
            u = dx * ca + dy * sa
            v = -dx * sa + dy * ca
            r = math.hypot(u / rx_p, v / ry_p)
            if r <= 1.0:
                pan_mask[(x, y)] = (u, v, r)

    # Granite socket crease & cradle lip along the sunken bottom-right side of the dish
    for (x, y), (u, v, r) in pan_mask.items():
        if r > 0.86 and (u > 1.5 or v > 2.0):
            if (x + 1, y + 1) not in pan_mask and (x + 1, y + 1) in shell_mask:
                c.px(x + 1, y + 1, ib[1])
            if (x, y + 1) not in pan_mask and (x, y + 1) in shell_mask:
                c.px(x, y + 1, ib[1])

    for (x, y), (u, v, r) in pan_mask.items():
        is_edge = any(
            (x + dx, y + dy) not in pan_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            c.px(x, y, cop[0])
            continue

        # Offset flat bottom center down-right to emphasize tilt depth
        bu = (u - 0.8) / (rx_p * 0.44)
        bv = (v - 0.5) / (ry_p * 0.44)
        br = math.hypot(bu, bv)

        if r >= 0.80:
            # Flared copper rim
            rim_light = -u * 0.12 - v * 0.15
            if rim_light > 0.45:
                c.px(x, y, cop[5])
            elif rim_light > -0.1:
                c.px(x, y, cop[4])
            elif rim_light > -0.6:
                c.px(x, y, cop[3])
            else:
                c.px(x, y, cop[2])
        elif br <= 1.0:
            # Flat recessed circular pan floor
            if br > 0.82:
                c.px(x, y, cop[1] if (u + v < 0.8) else cop[3])
            else:
                c.px(x, y, cop[2] if (u + v < 0.9) else cop[3])
        else:
            # Sloped interior panning wall (concave: top-left shaded, bottom-right lit)
            wall_light = u * 0.14 + v * 0.16
            # Concentric ore-trapping riffle ridges along the upper-left wall
            is_riffle_groove = (0.61 <= r <= 0.66 or 0.47 <= r <= 0.51) and (u + v < 1.8)
            if is_riffle_groove:
                c.px(x, y, cop[0] if wall_light < -0.2 else cop[1])
            elif wall_light < -0.45:
                c.px(x, y, cop[1])
            elif wall_light < 0.05:
                c.px(x, y, cop[2])
            elif wall_light < 0.60:
                c.px(x, y, cop[3])
            elif wall_light < 1.05:
                c.px(x, y, cop[4])
            else:
                c.px(x, y, cop[5])

    # Specular glint on raised top-left copper rim & lower-right interior bowl
    c.px(10, 4, cop[5])
    c.px(11, 4, cop[5])
    c.px(19, 10, cop[5])
    c.px(20, 10, cop[5])

    # 6. Blocky carved feet at the front-left and front-right plinth corners
    # Front-left blocky foot (x=3..9, y=18..24)
    c.hline(4, 9, 25, stone[1])
    c.rect(3, 18, 9, 24, fill=ib[4], outline=ib[0])
    c.hline(4, 8, 17, ib[1])
    # Top plane of left foot
    c.rect(4, 18, 8, 20, fill=ib[5])
    c.hline(4, 6, 18, ib[6])
    c.hline(4, 7, 20, ib[6])
    # Front plane with 3 blocky carved toes
    for tx, shade_top, shade_mid, shade_bot in (
        (4, ib[5], ib[4], ib[3]),
        (6, ib[5], ib[4], ib[3]),
        (8, ib[4], ib[3], ib[2]),
    ):
        c.px(tx, 21, shade_top)
        c.px(tx, 22, shade_mid)
        c.px(tx, 23, shade_bot)
    for gx in (5, 7):
        c.px(gx, 21, ib[2])
        c.px(gx, 22, ib[1])
        c.px(gx, 23, ib[0])

    # Front-right blocky foot (x=22..28, y=18..24)
    c.hline(22, 27, 25, stone[1])
    c.rect(22, 18, 28, 24, fill=ib[2], outline=ib[0])
    c.hline(23, 27, 17, ib[1])
    # Top plane of right foot
    c.rect(23, 18, 25, 20, fill=ib[4])
    c.rect(26, 18, 27, 20, fill=ib[3])
    c.hline(23, 25, 20, ib[5])
    c.hline(26, 27, 20, ib[4])
    # Front plane with 3 blocky carved toes
    for tx, shade_top, shade_mid, shade_bot in (
        (23, ib[4], ib[3], ib[2]),
        (25, ib[3], ib[2], ib[2]),
        (27, ib[3], ib[2], ib[1]),
    ):
        c.px(tx, 21, shade_top)
        c.px(tx, 22, shade_mid)
        c.px(tx, 23, shade_bot)
    for gx in (24, 26):
        c.px(gx, 21, ib[1])
        c.px(gx, 22, ib[1])
        c.px(gx, 23, ib[0])

    # 7. Crouching granite tortoise head emerging front-center (x=12..19, y=16..23)
    c.hline(12, 15, 15, ib[5])
    c.hline(16, 19, 15, ib[3])
    c.hline(12, 19, 16, ib[0])
    c.hline(13, 19, 24, stone[2])

    c.vline(12, 17, 21, ib[0])
    c.vline(19, 17, 21, ib[0])
    c.px(13, 22, ib[0])
    c.px(18, 22, ib[0])
    c.hline(14, 17, 23, ib[0])

    # Skull top & heavy carved brow
    c.hline(13, 15, 17, ib[5])
    c.hline(16, 18, 17, ib[4])
    c.hline(13, 15, 18, ib[6])
    c.hline(16, 18, 18, ib[4])
    c.hline(13, 15, 19, ib[6])
    c.px(16, 19, ib[5])
    c.hline(17, 18, 19, ib[4])

    # Carved eye sockets & hooked stone beak
    c.px(13, 20, ib[0])
    c.hline(14, 15, 20, ib[5])
    c.px(16, 20, ib[4])
    c.px(17, 20, ib[3])
    c.px(18, 20, ib[0])

    c.px(13, 21, ib[3])
    c.px(14, 21, ib[5])
    c.px(15, 21, ib[4])
    c.px(16, 21, ib[3])
    c.hline(17, 18, 21, ib[2])

    c.hline(14, 15, 22, ib[2])
    c.hline(16, 17, 22, ib[1])

    return c.img


def draw_kneeling_board():
    c = SpriteCanvas(32, 16)
    rng = random.Random(202)

    ink = RAMP["ink"]
    asph = RAMP["asphalt"]
    cedar = RAMP["cedar"]
    cha = RAMP["cha"]
    wood = RAMP["wood"]
    steel = RAMP["steel"]

    # Kidney-shaped cork board vertical profile per column x in 1..30
    # Lobes swell at x=4..12 and x=19..27; center waist indents at x=13..18
    y_top = {}
    y_lip = {}
    y_bot = {}
    for x in range(1, 31):
        if x in (1, 30):
            y_top[x], y_lip[x], y_bot[x] = 5, 7, 10
        elif x in (2, 29):
            y_top[x], y_lip[x], y_bot[x] = 4, 8, 11
        elif x in (3, 28):
            y_top[x], y_lip[x], y_bot[x] = 3, 8, 12
        elif 4 <= x <= 11 or 20 <= x <= 27:
            y_top[x], y_lip[x], y_bot[x] = 2, 9, 13
        elif x in (12, 19):
            y_top[x], y_lip[x], y_bot[x] = 2, 8, 12
        elif x in (13, 14, 17, 18):
            y_top[x], y_lip[x], y_bot[x] = 3, 8, 12
        else:  # x in (15, 16): center kidney waist
            y_top[x], y_lip[x], y_bot[x] = 3, 7, 11

    # Bite a jagged gouge into the thick front edge at x=10..12
    y_lip[10], y_bot[10] = 8, 12
    y_lip[11], y_bot[11] = 7, 11
    y_lip[12], y_bot[12] = 8, 12

    # 1. Opaque contact shadow beneath the kidney board
    for x in range(2, 30):
        sy = y_bot[x] + 1
        if x == 11:
            # Shadow visible right inside the gouged silhouette notch
            c.px(11, 12, ink[0])
            c.px(11, 13, asph[0])
        elif sy < 15:
            c.px(x, sy, asph[0] if x in (2, 29) else ink[0])
    c.px(30, 11, asph[0])

    # 2. Cork board top plane & thick front vertical face
    for x in range(1, 31):
        yt, yl, yb = y_top[x], y_lip[x], y_bot[x]
        # Top plane fill
        for y in range(yt + 1, yl):
            base = cedar[5] if x < 12 else (cedar[4] if x < 23 else cedar[3])
            if rng.random() < 0.22:
                base = cedar[6] if rng.random() < 0.45 else cedar[3]
            c.px(x, y, base)

        # Front bevel highlight lip separating top plane from thick front face
        lip_col = cedar[6] if x < 14 else (cedar[5] if x < 24 else cedar[4])
        c.px(x, yl, lip_col)

        # Thick front cork face
        for y in range(yl + 1, yb):
            if x < 10:
                fcol = cedar[4] if y == yl + 1 else cedar[3]
            elif x < 21:
                fcol = cedar[3] if y == yl + 1 else cedar[2]
            else:
                fcol = cedar[2] if y == yl + 1 else cedar[1]
            if rng.random() < 0.25:
                fcol = cedar[1] if fcol in (cedar[2], cedar[3]) else cedar[4]
            c.px(x, y, fcol)

        # Top & bottom self-colored outlines
        c.px(x, yt, cedar[0])
        c.px(x, yb, cedar[0])

    # Left & right outer side outlines
    c.vline(1, 5, 10, cedar[0])
    c.px(2, 4, cedar[0])
    c.px(2, 11, cedar[0])
    c.px(3, 3, cedar[0])
    c.vline(30, 5, 10, cedar[0])
    c.px(29, 4, cedar[0])
    c.px(29, 11, cedar[0])
    c.px(28, 3, cedar[0])

    # 3. Distinct 3D gouge carved out of the thick front edge (x=10..12, y=7..12)
    # Left wall of gouge faces away from top-left light (dark raw cork tear)
    c.px(11, 7, cedar[0])
    c.px(10, 8, cedar[0])
    c.px(10, 9, cedar[1])
    c.px(10, 10, cedar[1])
    c.px(10, 11, cedar[1])
    c.px(10, 12, cedar[0])
    c.px(11, 8, cedar[1])
    c.px(11, 9, cedar[2])
    c.px(11, 10, cedar[5])
    c.px(11, 11, cedar[0])
    # Right slanted wall of gouge catches top-left light (bright torn cork)
    c.px(12, 8, cedar[6])
    c.px(12, 9, cedar[6])
    c.px(12, 10, cedar[5])
    c.px(12, 11, cedar[4])
    c.px(12, 12, cedar[0])

    # 4. Two chunky knee cups sitting in left (x=2..9) and right (x=22..29) lobes
    for x0 in (2, 22):
        # Cast shadow to the right of each raised chunky cup bolster
        if x0 == 2:
            c.vline(10, 4, 6, cedar[3])
        else:
            c.px(29, 8, cedar[1])

        # Raised top bolster rim (y=3)
        c.hline(x0 + 1, x0 + 3, 3, cha[7] if x0 == 2 else cha[6])
        c.hline(x0 + 4, x0 + 6, 3, cha[5])

        # Row y=4: thick outer bolster & deep upper-left concave shadow
        c.px(x0, 4, cha[6] if x0 == 2 else cha[5])
        c.px(x0 + 1, 4, cha[2])
        c.hline(x0 + 2, x0 + 5, 4, cha[0])
        c.px(x0 + 6, 4, cha[2])
        c.px(x0 + 7, 4, cha[3])

        # Row y=5: concave interior bowl curving from dark top-left to lit bottom-right
        c.px(x0, 5, cha[6] if x0 == 2 else cha[5])
        c.px(x0 + 1, 5, cha[1])
        c.px(x0 + 2, 5, cha[1])
        c.px(x0 + 3, 5, cha[2])
        c.px(x0 + 4, 5, cha[3])
        c.px(x0 + 5, 5, cha[4])
        c.px(x0 + 6, 5, cha[5])
        c.px(x0 + 7, 5, cha[2])

        # Row y=6: lit lower-right interior curve of the knee cup
        c.px(x0, 6, cha[5] if x0 == 2 else cha[4])
        c.px(x0 + 1, 6, cha[2])
        c.px(x0 + 2, 6, cha[3])
        c.px(x0 + 3, 6, cha[4])
        c.px(x0 + 4, 6, cha[5])
        c.px(x0 + 5, 6, cha[6])
        c.px(x0 + 6, 6, cha[4])
        c.px(x0 + 7, 6, cha[1])

        # Row y=7: chunky front bolster top rim
        c.px(x0, 7, cha[3])
        c.hline(x0 + 1, x0 + 3, 7, cha[6])
        c.hline(x0 + 4, x0 + 5, 7, cha[5])
        c.px(x0 + 6, 7, cha[3])
        c.px(x0 + 7, 7, cha[0])

        # Row y=8: front vertical thickness of chunky cup collar sitting in board
        c.hline(x0 + 1, x0 + 2, 8, cha[3])
        c.hline(x0 + 3, x0 + 4, 8, cha[2])
        c.hline(x0 + 5, x0 + 6, 8, cha[0])

    # 5. Raised leather loop at the rear center (x=12..19, y=0..4)
    # Arches up to y=0 with a genuine 2px open through-hole at (15..16, 2)
    c.hline(14, 17, 0, wood[0])

    c.px(13, 1, wood[0])
    c.hline(14, 15, 1, wood[6])
    c.hline(16, 17, 1, wood[4])
    c.px(18, 1, wood[0])

    c.px(12, 2, wood[0])
    c.px(13, 2, wood[5])
    c.px(14, 2, wood[0])
    c.px(15, 2, TRANSPARENT)
    c.px(16, 2, TRANSPARENT)
    c.px(17, 2, wood[0])
    c.px(18, 2, wood[3])
    c.px(19, 2, wood[0])

    # Strap feet anchored onto the rear cork deck with rivets
    c.px(12, 3, wood[0])
    c.px(13, 3, wood[4])
    c.px(14, 3, wood[1])
    c.px(17, 3, wood[1])
    c.px(18, 3, wood[2])
    c.px(19, 3, wood[0])

    c.px(12, 4, wood[0])
    c.px(13, 4, steel[5])
    c.px(14, 4, wood[0])
    c.px(17, 4, wood[0])
    c.px(18, 4, steel[4])
    c.px(19, 4, wood[0])
    c.px(20, 4, cedar[2])

    return c.img


def draw_dented_shield_basin():
    c = SpriteCanvas(32, 32)

    ink = RAMP["ink"]
    asph = RAMP["asphalt"]
    kuro = RAMP["kuro"]
    steel = RAMP["steel"]
    kaw = RAMP["kawara"]
    glass = RAMP["glass"]
    bronze = RAMP["yellow"]

    # Broad kite shield top rim horizontal spans per row y=4..23
    # Includes an inward battle dent on the left rim (y=11..13) and right rim (y=17..18)
    rim_span = {
        4: (8, 23),
        5: (5, 26),
        6: (4, 27),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (5, 27),
        12: (6, 27),
        13: (6, 26),
        14: (6, 25),
        15: (7, 24),
        16: (8, 23),
        17: (9, 21),
        18: (10, 20),
        19: (11, 20),
        20: (12, 19),
        21: (13, 18),
        22: (14, 17),
        23: (15, 16),
    }

    # 1. Soft opaque contact shadows under the three short legs & front keel
    c.hline(4, 8, 20, ink[0])
    c.px(3, 19, asph[0])
    c.px(8, 19, asph[0])

    c.hline(24, 28, 20, ink[0])
    c.px(28, 19, asph[0])

    c.hline(13, 18, 30, ink[0])
    c.px(13, 29, asph[0])
    c.px(18, 29, asph[0])

    # 2. Three short wrought-iron legs supporting the upturned kite shield
    # Rear-left short leg (x=4..7, y=14..19)
    c.rect(4, 14, 7, 19, fill=kuro[3], outline=kuro[0])
    c.vline(5, 15, 18, kuro[5])
    c.px(5, 14, kuro[2])
    c.px(6, 14, kuro[1])
    c.px(5, 18, kuro[6])

    # Rear-right short leg (x=24..27, y=14..19)
    c.rect(24, 14, 27, 19, fill=kuro[2], outline=kuro[0])
    c.vline(25, 15, 18, kuro[3])
    c.vline(26, 14, 18, kuro[1])

    # Front-tip short leg right under the pointed tip (x=14..17, y=25..29)
    c.rect(14, 25, 17, 29, fill=kuro[2], outline=kuro[0])
    c.vline(15, 27, 28, kuro[5])
    c.hline(15, 16, 26, kuro[1])

    # 3. Exterior upturned shield hull cheeks visible below the tapered rim (3/4 front depth)
    hull_bottom = {}
    for x in range(3, 29):
        max_rim_y = -1
        for y, (xl, xr) in rim_span.items():
            if xl <= x <= xr and y > max_rim_y:
                max_rim_y = y
        if max_rim_y >= 10:
            depth = 3 if x in (3, 4, 27, 28) else 4
            if x in (15, 16):
                depth = 3  # reaches y=26 keel
            hull_bottom[x] = (max_rim_y, max_rim_y + depth)

    for x, (y_start, y_end) in hull_bottom.items():
        for y in range(y_start + 1, y_end):
            if x < 15:
                # Front-left exterior hull faces top-left light
                col = steel[5] if y == y_start + 2 else (steel[4] if y == y_start + 1 else steel[2])
            elif x in (15, 16):
                # Central front keel ridge below pointed tip
                col = steel[4] if x == 15 else steel[2]
                if y == y_end - 1:
                    col = steel[3] if x == 15 else steel[1]
            else:
                # Front-right exterior hull shaded darker
                col = steel[2] if y == y_start + 1 else (steel[3] if y == y_start + 2 else steel[1])
            c.px(x, y, col)
        c.px(x, y_end, steel[0])

    # Clean outer hull side outlines connecting rim to hull bottom
    c.vline(3, 10, hull_bottom[3][1], steel[0])
    c.vline(28, 10, hull_bottom[28][1], steel[0])

    # Hammered battle dent crater on the front-left exterior hull cheek
    c.px(10, 20, steel[1])
    c.px(11, 20, steel[2])
    c.px(10, 21, steel[6])
    c.px(11, 21, steel[5])

    # 4. Upturned kite shield rolled steel rim & concave hollow interior
    for y in range(4, 24):
        xl, xr = rim_span[y]
        for x in range(xl, xr + 1):
            # Outer perimeter outline of the shield top face
            is_outer = (
                y == 4
                or y == 23
                or x == xl
                or x == xr
                or (y - 1 in rim_span and (x < rim_span[y - 1][0] or x > rim_span[y - 1][1]))
                or (y + 1 in rim_span and (x < rim_span[y + 1][0] or x > rim_span[y + 1][1]))
            )
            if is_outer:
                c.px(x, y, steel[0])
                continue

            # 1px rolled metal rim bead just inside the outer outline
            is_rim_bead = (
                y == 5
                or y == 22
                or x == xl + 1
                or x == xr - 1
                or (y + 1 in rim_span and (x <= rim_span[y + 1][0] + 1 or x >= rim_span[y + 1][1] - 1))
            )
            if is_rim_bead:
                if x < 16 or y == 5:
                    c.px(x, y, steel[6] if (x < 12 and y < 17) else steel[5])
                else:
                    c.px(x, y, steel[4] if y < 15 else steel[3])
                continue

            # Concave hollow interior (y=6..21)
            if y <= 12:
                # Dry upper hollow metal basin (concave: left wall shaded, right wall lit)
                if x == xl + 2:
                    col = kaw[1]
                elif x < 12:
                    col = kaw[2]
                elif x < 15:
                    col = kaw[3]
                elif x in (15, 16):
                    # Subtle central interior spine crease of the kite shield
                    col = kaw[2] if x == 15 else kaw[5]
                elif x < 21:
                    col = kaw[4]
                elif x < 25:
                    col = kaw[5]
                else:
                    col = kaw[6]
                c.px(x, y, col)
            else:
                # Pooled water filling the lower tapered hollow & pointed tip (y=13..21)
                if y == 13:
                    # Curved water meniscus line
                    if x <= xl + 3:
                        col = glass[3]
                    elif x >= xr - 3:
                        col = glass[6]
                    else:
                        col = glass[5]
                else:
                    rel = (x - (xl + 2)) / max(1.0, (xr - xl - 4))
                    if rel < 0.25:
                        col = glass[1] if y < 18 else glass[2]
                    elif rel < 0.55:
                        col = glass[2] if y < 16 else glass[3]
                    elif rel < 0.82:
                        col = glass[4]
                    else:
                        col = glass[5]
                c.px(x, y, col)

    # Accentuate the inward rim dents & dry-basin battle dents
    # Left rim dent kink (x=5..7, y=11..13)
    c.px(5, 11, steel[0])
    c.px(6, 11, steel[1])
    c.px(7, 12, steel[6])
    c.px(7, 13, steel[6])
    # Right rim dent kink (x=19..21, y=17..18)
    c.px(20, 17, steel[1])
    c.px(19, 18, steel[5])

    # Dry interior hollow dents & wet waterline shadow
    c.px(10, 9, kaw[1])
    c.px(11, 9, kaw[1])
    c.px(10, 10, kaw[4])
    c.px(11, 10, kaw[5])

    c.px(20, 9, kaw[3])
    c.px(21, 10, kaw[7])

    c.hline(8, 13, 12, kaw[1])
    c.hline(14, 23, 12, kaw[2])

    # Crisp specular water surface ripples near the pointed tip
    c.hline(16, 18, 16, glass[6])
    c.px(15, 16, glass[5])
    c.px(15, 19, glass[6])
    c.px(16, 19, glass[5])
    c.px(15, 21, glass[5])
    c.px(16, 21, glass[6])

    # 5. Bronze grip spanning the high rear edge (x=6..25, y=2..7)
    # Cast shadow of the overarching bronze grip onto the dry upper shield hollow
    c.hline(9, 22, 7, kaw[1])
    c.hline(10, 21, 6, steel[2])

    # Left riveted bronze mounting bracket (x=6..9, y=4..7)
    c.rect(6, 4, 9, 7, fill=bronze[3], outline=bronze[0])
    c.px(7, 5, bronze[5])
    c.px(8, 6, bronze[2])

    # Right riveted bronze mounting bracket (x=22..25, y=4..7)
    c.rect(22, 4, 25, 7, fill=bronze[2], outline=bronze[0])
    c.px(23, 5, bronze[4])
    c.px(24, 6, bronze[1])

    # Arched bronze handle bar spanning across the high rear edge (x=8..23, y=2..5)
    c.hline(10, 21, 2, bronze[0])
    c.px(8, 3, bronze[0])
    c.px(9, 3, bronze[0])
    c.hline(10, 16, 3, bronze[5])
    c.hline(17, 21, 3, bronze[4])
    c.px(22, 3, bronze[0])
    c.px(23, 3, bronze[0])

    c.px(8, 4, bronze[4])
    c.px(9, 4, bronze[4])
    c.hline(10, 15, 4, bronze[3])
    c.hline(16, 21, 4, bronze[2])
    c.px(22, 4, bronze[3])
    c.px(23, 4, bronze[2])

    # Molded grip collar bands along the bronze bar
    c.px(13, 3, bronze[3])
    c.px(13, 4, bronze[1])
    c.px(18, 3, bronze[2])
    c.px(18, 4, bronze[1])

    c.px(9, 5, bronze[1])
    c.hline(10, 21, 5, bronze[0])
    c.px(22, 5, bronze[1])

    return c.img


def validate_sprite(img, sprite_id, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    pix = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) == (0, 0, 0):
                    raise ValueError(f"{sprite_id}: forbidden #000000 at ({x}, {y})")
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ore-pan-tortoise-statue", (32, 32), draw_tortoise_statue()),
        ("fa-cave-cork-kneeling-board", (32, 16), draw_kneeling_board()),
        ("fa-dented-shield-basin", (32, 32), draw_dented_shield_basin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()