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
ALLOWED_RGB = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


class SpriteCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), col)

    def erase(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), (0, 0, 0, 0))

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, col):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x, y1, y2, col):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def line(self, x0, y0, x1, y1, col):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.px(x0, y0, col)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_ellipse(self, cx, cy, rx, ry, col):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.px(x, y, col)

    def stamp_grid(self, ox, oy, rows, mapping):
        for dy, row in enumerate(rows):
            for dx, ch in enumerate(row):
                if ch in mapping and mapping[ch] is not None:
                    self.px(ox + dx, oy + dy, mapping[ch])


def draw_elven_floor_harp():
    c = SpriteCanvas(32, 48)

    fol = PAL["foliage"]
    ibu = PAL["ibushi"]
    cw = PAL["coolwhite"]
    fw = PAL["floorwood"]
    org = PAL["orange"]
    yel = PAL["yellow"]
    crm = PAL["cream"]
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow beneath the broad leaf-shaped foot
    c.fill_ellipse(16.0, 42.5, 12.2, 3.8, sh1)
    c.fill_ellipse(15.5, 42.2, 10.5, 2.9, sh0)

    # 2. Broad leaf-shaped foot in 3/4 top-down view (y=33..45, x=3..28)
    # Visible lush top plane (y=33..42) + 2-3px carved front thickness (y=42..45)
    leaf_bounds = {}
    for x in range(3, 29):
        t = (x - 3) / 25.0
        cy = 38.0 + 1.1 * math.sin(t * math.pi * 1.15) + 0.8 * t
        hw = 4.9 * math.sin((t ** 0.68) * math.pi)
        if x == 3:
            y_top, y_bot = 38, 39
        elif x == 28:
            y_top, y_bot = 40, 40
        else:
            y_top = int(round(cy - hw))
            y_bot = int(round(cy + hw))
        leaf_bounds[x] = (y_top, y_bot, cy)

        # Front thickness of leaf foot
        thick = 2 if 6 <= x <= 25 else 1
        for ty in range(y_bot + 1, y_bot + thick + 1):
            if ty == y_bot + thick:
                c.px(x, ty, fol[0])
            else:
                c.px(x, ty, fol[2] if x < 16 else fol[1])

        # Top plane of leaf foot
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x in (3, 28):
                c.px(x, y, fol[0])
            else:
                if y < cy - 1.2 and x < 20:
                    c.px(x, y, fol[5] if (7 <= x <= 14 and y <= y_top + 2) else fol[4])
                elif y < cy + 0.5:
                    c.px(x, y, fol[4] if x < 21 else fol[3])
                else:
                    c.px(x, y, fol[3] if x < 18 else fol[2])

    # Leaf foot midrib and branching veins on top plane
    for x in range(5, 27):
        _, _, cy = leaf_bounds[x]
        my = int(round(cy))
        c.px(x, my, fol[6] if x < 14 else fol[5])
    for vx in (8, 13, 18, 22):
        _, _, cy = leaf_bounds[vx]
        my = int(round(cy))
        c.line(vx, my, vx + 2, my - 2, fol[5])
        if vx < 22:
            c.line(vx + 1, my + 1, vx + 3, my + 2, fol[4])

    # Contact AO on leaf top plane where pillar and soundbox rest
    c.hline(6, 10, 38, fol[1])
    c.hline(11, 18, 38, fol[1])
    c.hline(12, 17, 39, fol[1])

    # 3. Deep amber soundbox along the front slope (3/4 view: wide upward-facing soundboard + darker side wall)
    sb_left_at_y = {}
    for y in range(10, 39):
        s = (38 - y) / 28.0
        xl = int(round(11.0 + s * 10.2))
        w_top = 4 if y > 20 else 3
        w_side = 3 if y > 24 else 2
        xr = xl + w_top + w_side + 1
        sb_left_at_y[y] = xl

        for x in range(xl, xr + 1):
            dx = x - xl
            if x == xl or x == xr or y == 38:
                c.px(x, y, fw[0])
            elif dx == 1:
                # String ridge / top-left bevel of upward-facing soundboard
                c.px(x, y, org[5] if y < 32 else org[4])
            elif dx <= w_top:
                # Upward-facing amber soundboard plane
                c.px(x, y, org[4] if (dx == 2 and y < 34) else org[3])
            elif dx == w_top + 1:
                # Corner ridge between soundboard and right side wall
                c.px(x, y, org[2])
            else:
                # Shaded right/bottom front-side face of amber soundbox
                c.px(x, y, org[1] if y < 30 else fw[1])

    # Resonant soundholes on the upward-facing amber soundboard
    c.px(16, 29, fw[0])
    c.px(16, 28, fw[0])
    c.px(19, 20, fw[0])
    c.px(19, 19, fw[0])

    # 4. Silverwood forepillar (left vertical curved column, y=6..38)
    pillar_right_at_y = {}
    for y in range(6, 38):
        u = (y - 6) / 31.0
        xc = 6.8 - 1.5 * math.sin(u * math.pi) + 0.7 * u
        x0 = int(round(xc - 2.0))
        x1 = x0 + 4
        pillar_right_at_y[y] = x1

        is_ring = y in (17, 31)
        for x in range(x0, x1 + 1):
            dx = x - x0
            if dx == 0 or dx == 4 or y == 37:
                c.px(x, y, ibu[0])
            elif is_ring:
                c.px(x, y, cw[5] if dx == 1 else (cw[4] if dx == 2 else ibu[3]))
            elif y in (18, 32):
                c.px(x, y, ibu[3] if dx == 1 else ibu[2])
            else:
                if dx == 1:
                    c.px(x, y, cw[5] if y < 24 else cw[4])
                elif dx == 2:
                    c.px(x, y, cw[3])
                else:
                    c.px(x, y, ibu[4] if y < 28 else ibu[3])

    # 5. Harp strings spanning the transparent triangular opening (x=11..19)
    # Drawn before neck final polish so strings tuck cleanly under the bent neck
    neck_bot_at_x = {}
    for x in range(5, 28):
        if x <= 9:
            ny = 3.0 + (9 - x) * 0.35
        elif x <= 17:
            t = (x - 9) / 8.0
            ny = 3.0 + 2.6 * math.sin(t * math.pi * 0.65)
        else:
            t = (x - 17) / 10.0
            ny = 5.3 - 0.8 * math.sin(t * math.pi) + 1.8 * (t ** 1.6)
        y_top = int(round(ny))
        neck_bot_at_x[x] = y_top + 5

    # Clear triangular opening strictly to alpha=0 before stringing
    for y in range(9, 37):
        xl_bound = pillar_right_at_y.get(y, 8) + 1
        xr_bound = sb_left_at_y.get(y, 22) - 1
        for x in range(xl_bound, xr_bound + 1):
            if y > neck_bot_at_x.get(x, 9):
                c.erase(x, y)

    for idx, sx in enumerate((11, 13, 15, 17, 19)):
        y_start = neck_bot_at_x[sx] + 1
        # Find where string meets the amber soundboard
        y_hit = None
        for y in range(y_start, 38):
            if sb_left_at_y.get(y, 99) <= sx:
                y_hit = y
                break
        if y_hit is not None:
            str_col = crm[5] if idx % 2 == 0 else crm[3]
            for y in range(y_start, y_hit + 1):
                c.px(sx, y, str_col)
            # Anchor string 1px onto the upward-facing soundboard with a golden bridge pin
            c.px(sx + 1, y_hit, yel[4])
            c.px(sx + 1, y_hit + 1, fw[0])

    # 6. Bent silverwood neck above the triangular opening (with clear 3/4 top plane + front face)
    for x in range(5, 27):
        y_bot = neck_bot_at_x[x]
        y_top = y_bot - 5
        for y in range(y_top, y_bot + 1):
            dy = y - y_top
            if dy == 0 or dy == 5 or (x == 5 and dy in (0, 5)):
                c.px(x, y, ibu[0])
            elif dy == 1:
                # Bright top-left lit upper plane of bent neck
                c.px(x, y, cw[5])
            elif dy == 2:
                # Top plane body of bent neck
                c.px(x, y, cw[4] if x < 21 else cw[3])
            elif dy == 3:
                # Front face upper half
                c.px(x, y, ibu[5])
            else:
                # Front face lower half
                c.px(x, y, ibu[3])

        # Golden tuning pins along the front face of the bent neck
        if x in (11, 13, 15, 17, 19):
            c.px(x, y_top + 3, yel[4])
            c.px(x, y_top + 4, yel[2])

    # Seamless sculpted pillar crown (left joint x=4..8, y=2..8) and right scroll tip (x=25..29, y=6..12)
    crown_grid = [
        ".OOOO.",
        "O5543O",
        "O5432O",
        "O5342O",
        ".O534.",
    ]
    c.stamp_grid(
        4,
        2,
        crown_grid,
        {"O": ibu[0], "5": cw[5], "4": cw[4], "3": cw[3], "2": ibu[4]},
    )

    scroll_grid = [
        ".OOOO.",
        "O5432O",
        "342O1O",
        "23O1OO",
        ".OOOO.",
    ]
    c.stamp_grid(
        24,
        6,
        scroll_grid,
        {"O": ibu[0], "5": cw[5], "4": cw[4], "3": cw[3], "2": ibu[4], "1": ibu[2]},
    )

    return c.img


def draw_elven_leaf_chaise():
    c = SpriteCanvas(48, 32)

    mos = PAL["moss"]
    fol = PAL["foliage"]
    crm = PAL["cream"]
    strw = PAL["straw"]
    wd = PAL["wood"]
    ced = PAL["cedar"]
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadows under the two curled wooden runners
    c.hline(10, 43, 24, sh1)
    c.hline(7, 42, 29, sh0)
    c.hline(6, 43, 30, sh1)
    c.hline(9, 40, 28, sh1)

    # 2. Rear curled wooden runner (offset up-right in 3/4 depth, drawn behind leaf seat)
    # Rear runner beam & struts
    c.hline(12, 41, 22, wd[0])
    c.hline(12, 41, 23, ced[1])
    c.hline(12, 41, 24, wd[0])
    for sx in (18, 35):
        c.vline(sx, 20, 22, wd[0])
        c.vline(sx + 1, 20, 22, ced[1])
        c.vline(sx + 2, 20, 22, wd[0])

    # Rear-left scroll curl peeking behind backrest base
    rear_left_curl = [
        ".OOO.",
        "O321O",
        "O2O1O",
        "O12OO",
        ".OOO.",
    ]
    c.stamp_grid(7, 19, rear_left_curl, {"O": wd[0], "3": ced[3], "2": ced[2], "1": ced[1]})

    # Rear-right scroll curl clearly visible behind/right of the leaf footrest
    rear_right_curl = [
        ".OOOO.",
        "O4432O",
        "O3OO2O",
        "O2O12O",
        "O1221O",
        ".OOOO.",
    ]
    c.stamp_grid(
        40,
        18,
        rear_right_curl,
        {"O": wd[0], "4": ced[4], "3": ced[3], "2": ced[2], "1": ced[1]},
    )

    # 3. Single willow-green leaf reclining seat with upturned backrest tip (x=2..44, y=2..23)
    mid_y_map = {}
    bounds_map = {}

    for x in range(2, 45):
        # Smooth reclining curve: steeply upturned tip on left (x=2..14), cozy seat pan (x=15..27),
        # gentle knee contour (x=28..36), tapering leaf petiole end on right (x=37..44)
        if x <= 16:
            t = (x - 2) / 14.0
            my = 2.8 + 12.6 * (t ** 0.82)
        elif x <= 32:
            t = (x - 16) / 16.0
            my = 15.4 + 0.7 * math.sin(t * math.pi) - 0.8 * t
        else:
            t = (x - 32) / 12.0
            my = 14.6 + 2.4 * (t ** 1.1)

        # Projected 3/4 top-plane half-widths above and below midrib
        if x <= 5:
            u = (x - 2) / 3.0
            hw_up = 0.6 + 2.4 * u
            hw_dn = 0.8 + 2.8 * u
        elif x <= 38:
            u = (x - 5) / 33.0
            swell = math.sin((u ** 0.65) * math.pi * 0.88 + 0.22)
            hw_up = 2.8 + 3.2 * swell
            hw_dn = 3.0 + 2.6 * swell
        else:
            u = (44 - x) / 6.0
            hw_up = max(0.5, 3.6 * (u ** 0.85))
            hw_dn = max(0.5, 3.2 * (u ** 0.85))

        if x == 2:
            y_top, y_bot = 2, 3
        elif x == 44:
            y_top, y_bot = 16, 18
        else:
            y_top = int(round(my - hw_up))
            y_bot = int(round(my + hw_dn))

        mid_y_map[x] = my
        bounds_map[x] = (y_top, y_bot)

        # Front / outer leaf thickness beneath y_bot (shows sculpted cushion roll & backrest thickness)
        if 3 <= x <= 13:
            thick = 3
        elif 14 <= x <= 40:
            thick = 3 if x <= 35 else 2
        else:
            thick = 1

        for ty in range(y_bot + 1, y_bot + thick + 1):
            if ty == y_bot + thick:
                c.px(x, ty, mos[0])
            elif ty == y_bot + 1:
                c.px(x, ty, mos[2] if 10 <= x <= 36 else mos[1])
            else:
                c.px(x, ty, mos[1] if x >= 12 else fol[1])

        # Broad 3/4 top surface of the willow-green leaf cushion & upturned backrest
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot or x in (2, 44):
                c.px(x, y, mos[0])
            else:
                in_seat_dip = 14 <= x <= 25
                if y == y_top + 1 and (4 <= x <= 14 or 26 <= x <= 38):
                    c.px(x, y, mos[5])
                elif y < my - 0.6:
                    if in_seat_dip and y > y_top + 2:
                        c.px(x, y, mos[3])
                    else:
                        c.px(x, y, mos[4])
                elif y <= my + 1.4:
                    c.px(x, y, mos[2] if (in_seat_dip and y > my + 0.4) else mos[3])
                else:
                    c.px(x, y, mos[2])

    # Crisp curled backrest tip accent at top-left (x=2..6, y=2..5)
    c.px(3, 2, mos[0])
    c.px(4, 2, mos[0])
    c.px(3, 3, mos[5])
    c.px(4, 3, mos[5])
    c.px(5, 3, mos[0])

    # Lateral willow-leaf veins across the backrest and cushion top plane
    for vx in (8, 13, 19, 25, 31, 36):
        my = int(round(mid_y_map[vx]))
        y_top, y_bot = bounds_map[vx]
        # Upper vein branching toward margin
        for step in range(1, 4):
            px_x = vx + step
            px_y = my - step
            if px_x < 42 and px_y > bounds_map[px_x][0] + 1:
                c.px(px_x, px_y, mos[5] if vx not in (19, 25) else mos[4])
        # Lower vein branching forward-right
        for step in range(1, 4):
            px_x = vx + step
            px_y = my + 1 + (step // 2)
            if px_x < 41 and px_y < bounds_map[px_x][1] - 1:
                c.px(px_x, px_y, mos[4])

    # Prominent pale midrib sweeping from upturned backrest tip across the entire cushion
    for x in range(4, 44):
        my = int(round(mid_y_map[x]))
        lit = (x <= 13) or (27 <= x <= 38)
        c.px(x, my, crm[5] if lit else crm[4])
        if 7 <= x <= 41:
            c.px(x, my + 1, strw[4] if lit else mos[5])

    # Short woody petiole stem at far right tip of leaf (x=43..45, y=16..18)
    c.px(43, 17, crm[4])
    c.px(44, 17, strw[3])
    c.px(45, 17, mos[0])
    c.px(44, 16, mos[0])
    c.px(44, 18, mos[0])

    # 4. Front curled wooden runner in foreground (struts + curved rocker rail + spiral end scrolls)
    # Clear 1px breathing air gap at y=25 between seat and foreground runner rail (x=17..30)
    for x in range(17, 31):
        c.erase(x, 25)

    # Foreground wooden support struts beneath leaf seat
    for sx, top_y in ((13, 22), (31, 21)):
        for y in range(top_y, 27):
            c.px(sx, y, wd[0])
            c.px(sx + 1, y, ced[3] if y > top_y else ced[2])
            c.px(sx + 2, y, ced[1])
            c.px(sx + 3, y, wd[0])

    # Main foreground runner beam (x=10..37, y=26..29)
    for x in range(10, 38):
        if not (14 <= x <= 15 or 32 <= x <= 33):
            c.px(x, 26, wd[0])
        c.px(x, 27, ced[5] if 16 <= x <= 29 else ced[4])
        c.px(x, 28, ced[2] if x < 32 else ced[1])
        c.px(x, 29, wd[0])

    # Foreground left curled wooden scroll (x=5..10, y=21..29)
    front_left_curl = [
        ".OOOO.",
        "O5543O",
        "O4OO3O",
        "O4O2OO",
        "O322O.",
        "O3234O",
        "O22222",
        ".OOOOO",
    ]
    c.stamp_grid(
        5,
        22,
        front_left_curl,
        {"O": wd[0], "5": ced[5], "4": ced[4], "3": ced[3], "2": ced[2]},
    )

    # Foreground right curled wooden scroll (x=37..42, y=22..29)
    front_right_curl = [
        ".OOOO.",
        "O4543O",
        "O3OO3O",
        "OO1O2O",
        ".O122O",
        "O3221O",
        "22112O",
        "OOOOO.",
    ]
    c.stamp_grid(
        37,
        22,
        front_right_curl,
        {"O": wd[0], "5": ced[5], "4": ced[4], "3": ced[3], "2": ced[2], "1": ced[1]},
    )

    return c.img


def draw_elven_seedpod_cabinet():
    c = SpriteCanvas(32, 48)

    aka = PAL["aka"]
    pnk = PAL["pink"]
    rt = PAL["rooftile"]
    kin = PAL["kinari"]
    cha = PAL["cha"]
    yel = PAL["yellow"]
    org = PAL["orange"]
    sh0 = PAL["asphalt"][0]
    sh1 = PAL["pavement"][0]

    # 1. Soft opaque contact shadow under cabinet pod feet and folded-aside shell door
    c.fill_ellipse(13.0, 44.5, 9.2, 2.2, sh1)
    c.fill_ellipse(12.5, 44.5, 7.5, 1.5, sh0)
    c.fill_ellipse(25.0, 43.2, 4.2, 1.8, sh1)
    c.hline(23, 27, 43, sh0)

    # 2. Pod-root feet at base of plumwood cabinet (y=42..45)
    left_foot = [
        "O221O",
        "O321O",
        ".OOO.",
    ]
    right_foot = [
        "O210O",
        "O110O",
        ".OOO.",
    ]
    c.stamp_grid(5, 43, left_foot, {"O": aka[0], "3": pnk[3], "2": pnk[2], "1": pnk[1], "0": rt[1]})
    c.stamp_grid(16, 43, right_foot, {"O": aka[0], "2": pnk[2], "1": pnk[1], "0": rt[1]})

    # 3. Folded-aside right shell half (x=21..30, y=12..43)
    # Drawn cleanly on the right flank showing 3/4 upper shell thickness + concave pale inner lining
    for y in range(12, 43):
        t = (y - 12) / 30.0
        swell = math.sin(t * math.pi)
        xr = int(round(25.5 + 4.4 * (swell ** 0.65)))
        xl = 21 if 14 <= y <= 40 else (22 if 13 <= y <= 41 else 24)
        if y in (12, 42):
            xl, xr = 24, 27

        # 3/4 top rim curve of the folded-open shell half (y=12..16)
        top_rim_bot = 15 + int(round(1.5 * math.sin(((min(29, max(22, xr)) - 22) / 7.0) * math.pi)))

        for x in range(xl, xr + 1):
            if y in (12, 42) or x == xr or (x == xl and y not in range(15, 40)):
                c.px(x, y, aka[0])
            elif y <= top_rim_bot and y <= 16:
                # Visible 3/4 upper thickness plane of the open shell door
                if y == 13 or (x <= 25 and y == 14):
                    c.px(x, y, pnk[3])
                else:
                    c.px(x, y, pnk[2] if x < xr - 1 else pnk[1])
            elif y == top_rim_bot + 1 and x < xr - 1:
                # Crisp inner rim lip separating top plane from concave interior
                c.px(x, y, aka[0] if x == 22 else rt[1])
            elif x == xr - 1:
                # Outer plumwood husk wall on far right edge
                c.px(x, y, pnk[1] if y < 28 else rt[1])
            elif x == 21:
                # Hinge seam crease
                c.px(x, y, aka[0])
            elif x == 22:
                c.px(x, y, rt[1])
            else:
                # Concave pale inner pith of folded-aside pod shell (with subtle shelf-rib grooves)
                if y in (22, 30, 38):
                    c.px(x, y, kin[0] if x < 26 else rt[1])
                elif x <= 25 and y < 34:
                    c.px(x, y, kin[2])
                else:
                    c.px(x, y, kin[1])

    # 4. Main tall plumwood seedpod body (x=2..22, y=5..43)
    for y in range(5, 44):
        if y <= 15:
            # Upper 3/4 seedpod dome tapering smoothly upward toward y=5
            t = (15 - y) / 10.0
            hw = 9.5 * math.cos(t * math.pi * 0.44)
            xc = 12.2
        elif y <= 36:
            # Plump organic pod midsection
            t = (y - 15) / 21.0
            hw = 9.6 + 0.5 * math.sin(t * math.pi)
            xc = 12.2
        else:
            # Tapered pod calyx base
            t = (y - 36) / 7.0
            hw = 9.5 * (1.0 - 0.36 * (t ** 1.25))
            xc = 12.5

        xl = int(round(xc - hw))
        xr = min(21, int(round(xc + hw)))

        for x in range(xl, xr + 1):
            if x == xl or x == xr or y in (5, 43):
                c.px(x, y, aka[0])
            else:
                # Botanical meridian shading (top-left light)
                nx = (x - xc) / max(1.0, hw)
                if nx < -0.55:
                    c.px(x, y, pnk[2])
                elif nx < -0.15:
                    c.px(x, y, pnk[3] if y < 26 else pnk[2])
                elif nx < 0.30:
                    c.px(x, y, pnk[2] if y < 14 else pnk[1])
                elif nx < 0.68:
                    c.px(x, y, pnk[1] if y < 13 else rt[1])
                else:
                    c.px(x, y, pnk[0])

    # Sculpt the 3/4 top-down upper dome (y=5..16) with botanical ribs, specular highlight & downward-curving front lip
    for x in range(4, 21):
        u = (x - 4) / 16.0
        y_cap_lip = int(round(13.8 + 2.2 * math.sin(u * math.pi)))
        # Highlight above the 3/4 cap collar and shadow below it
        c.px(x, y_cap_lip - 1, pnk[3] if x < 13 else (pnk[2] if x < 17 else pnk[1]))
        c.px(x, y_cap_lip, rt[1] if x < 14 else pnk[0])

    # Curved meridian rib lines & top-left specular gleam on the upper dome
    c.line(10, 7, 6, 13, pnk[3])
    c.line(12, 7, 11, 15, rt[1])
    c.line(14, 7, 17, 14, rt[1])
    c.px(7, 9, pnk[4])
    c.px(8, 8, pnk[4])
    c.px(7, 10, pnk[4])

    # 5. Hooked seedpod tip rooted inside the 3/4 top dome (x=9..20, y=1..8)
    # Rooted at y=7..8 with dome visible behind y=5..6, hooking cleanly over transparent air on the right
    hook_grid = [
        "...OOOOO...",
        "..O43321O..",
        ".O332OOO1O.",
        ".O32O..O10O",
        ".O31O...OO.",
        ".O210O.....",
        "O32210O....",
        ".OOOOO.....",
    ]
    c.stamp_grid(
        9,
        1,
        hook_grid,
        {
            "O": aka[0],
            "4": pnk[4],
            "3": pnk[3],
            "2": pnk[2],
            "1": pnk[1],
            "0": rt[1],
        },
    )

    # 6. Open front pod cavity (x=8..21, y=16..41) keeping left shell husk closed around x=2..8
    for y in range(16, 42):
        if y == 16:
            xl_cav, xr_cav = 10, 19
        elif y in (17, 41):
            xl_cav, xr_cav = 9, 20
        else:
            xl_cav, xr_cav = 8, 20

        # Crisp left inner husk rim
        c.px(xl_cav - 2, y, pnk[3] if y < 32 else pnk[2])
        c.px(xl_cav - 1, y, aka[0])

        # Deep recessed plumwood interior wall
        for x in range(xl_cav, xr_cav + 1):
            if y == 16 or x == xl_cav:
                c.px(x, y, aka[0])
            elif x in (12, 16):
                c.px(x, y, aka[0])
            else:
                c.px(x, y, pnk[0] if x < 17 else cha[1])

    # Lower plumwood pod sill below bottom shelf (y=41..42)
    c.hline(9, 19, 41, pnk[2])
    c.hline(8, 19, 42, rt[1])

    # 7. Three rounded golden shelves across the front opening (3/4 top plane + convex rounded front rim)
    for yb in (19, 27, 35):
        for x in range(8, 21):
            dx = abs(x - 14.0)
            # Convex rounded front protrusion: center protrudes +2px further forward than corners
            if dx <= 3.2:
                protrude = 2
            elif dx <= 5.2:
                protrude = 1
            else:
                protrude = 0

            y_lip = yb + 1 + protrude

            # Golden 3/4 top surface of the rounded shelf
            for y in range(yb, y_lip + 1):
                if y == yb:
                    # Back edge tucked inside pod shadow
                    c.px(x, y, yel[3] if x < 16 else yel[2])
                elif y == y_lip:
                    # Brightest curved front bevel highlight of shelf top plane
                    if 10 <= x <= 15:
                        c.px(x, y, yel[5])
                    elif 9 <= x <= 18:
                        c.px(x, y, yel[4])
                    else:
                        c.px(x, y, yel[3])
                else:
                    # Rich golden shelf top plane
                    c.px(x, y, yel[4] if x < 17 else yel[3])

            # Rounded golden front thickness face
            if x == 8 or x == 20:
                c.px(x, y_lip + 1, yel[1])
            elif x <= 15:
                c.px(x, y_lip + 1, yel[2])
            else:
                c.px(x, y_lip + 1, org[2] if x == 17 else yel[1])

            # Darkest gold outline along bottom edge of each rounded shelf
            c.px(x, y_lip + 2, yel[0])

    return c.img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-elven-floor-harp", 32, 48, draw_elven_floor_harp),
        ("fa-elven-leaf-chaise", 48, 32, draw_elven_leaf_chaise),
        ("fa-elven-seedpod-cabinet", 32, 48, draw_elven_seedpod_cabinet),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()