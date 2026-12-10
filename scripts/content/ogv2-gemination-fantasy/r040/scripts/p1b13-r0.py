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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return TRANSPARENT

    def is_opaque(self, x, y):
        return self.get_px(x, y)[3] == 255

    def hline(self, x0, x1, y, color):
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set_px(x, y, color)

    def vline(self, x, y0, y1, color):
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set_px(x, y, color)

    def fill_ellipse(self, cx, cy, rx, ry, color):
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.set_px(x, y, color)


def in_ellipse(x, y, cx, cy, rx, ry):
    dx = (x - cx) / rx
    dy = (y - cy) / ry
    return (dx * dx + dy * dy) <= 1.0


def draw_fireside_crumpet_griddle():
    c = PixelCanvas(32, 16)
    K = PAL["kuro"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    A = PAL["asphalt"]

    # 1. Soft opaque contact shadow on floor under tripod feet and iron slab
    c.fill_ellipse(13.0, 13.4, 9.8, 1.8, A[2])
    c.fill_ellipse(13.0, 13.4, 7.6, 1.1, A[1])
    c.hline(12, 15, 15, A[2])
    c.hline(13, 14, 15, A[1])

    # 2. Three stubby cast-iron tripod feet (front-left, front-center, right)
    # Foot 1: Front-left (x=4..7, y=10..13)
    for y in range(10, 13):
        c.set_px(4, y, K[0])
        c.set_px(5, y, K[3] if y < 12 else K[2])
        c.set_px(6, y, K[2] if y < 12 else K[1])
        c.set_px(7, y, K[0])
    c.hline(5, 6, 13, K[0])

    # Foot 2: Right-side stubby foot (x=19..22, y=10..13)
    for y in range(10, 13):
        c.set_px(19, y, K[0])
        c.set_px(20, y, K[2] if y == 10 else K[1])
        c.set_px(21, y, K[1])
        c.set_px(22, y, K[0])
    c.hline(20, 21, 13, K[0])

    # Foot 3: Front-center stubby foot (x=12..15, y=11..14)
    for y in range(11, 14):
        c.set_px(12, y, K[0])
        c.set_px(13, y, K[3] if y == 11 else K[2])
        c.set_px(14, y, K[2] if y == 11 else K[1])
        c.set_px(15, y, K[0])
    c.hline(13, 14, 14, K[0])

    # 3. Short loop handle projecting sideways on the right (x=24..30, y=4..9)
    c.hline(25, 28, 4, K[0])
    c.set_px(24, 5, K[0])
    c.set_px(25, 5, K[4])
    c.set_px(26, 5, K[4])
    c.set_px(27, 5, K[3])
    c.set_px(28, 5, K[2])
    c.set_px(29, 5, K[0])

    c.set_px(24, 6, K[3])
    c.set_px(25, 6, K[1])
    c.set_px(26, 6, TRANSPARENT)
    c.set_px(27, 6, TRANSPARENT)
    c.set_px(28, 6, K[3])
    c.set_px(29, 6, K[2])
    c.set_px(30, 6, K[0])

    c.set_px(24, 7, K[2])
    c.set_px(25, 7, K[0])
    c.set_px(26, 7, TRANSPARENT)
    c.set_px(27, 7, TRANSPARENT)
    c.set_px(28, 7, K[2])
    c.set_px(29, 7, K[1])
    c.set_px(30, 7, K[0])

    c.set_px(24, 8, K[1])
    c.set_px(25, 8, K[2])
    c.set_px(26, 8, K[2])
    c.set_px(27, 8, K[1])
    c.set_px(28, 8, K[1])
    c.set_px(29, 8, K[0])
    c.hline(25, 28, 9, K[0])

    # 4. Flat black cast-iron griddle body (top plane y=2..9, front rim slab y=8..11)
    cx, cy_top, cy_bot = 13.0, 5.6, 7.6
    rx, ry = 11.0, 3.6

    def in_griddle_union(x, y):
        return in_ellipse(x, y, cx, cy_top, rx, ry) or in_ellipse(x, y, cx, cy_bot, rx, ry) or (
            2.0 <= x <= 24.0 and cy_top <= y <= cy_bot and abs(x - cx) <= rx
        )

    # Lower slab / front skirt thickness
    for y in range(2, 13):
        for x in range(1, 26):
            if not in_griddle_union(x, y):
                continue
            is_border = any(
                not in_griddle_union(x + dx, y + dy)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_border and not (x >= 23 and 5 <= y <= 8):
                c.set_px(x, y, K[0])
            else:
                if x <= 6:
                    c.set_px(x, y, K[3])
                elif x <= 13:
                    c.set_px(x, y, K[2])
                elif x <= 19:
                    c.set_px(x, y, K[1])
                else:
                    c.set_px(x, y, K[1])

    # Top plane & raised cast-iron rim bevel
    for y in range(1, 11):
        for x in range(1, 26):
            if not in_ellipse(x, y, cx, cy_top, rx, ry):
                continue
            top_border = any(
                not in_ellipse(x + dx, y + dy, cx, cy_top, rx, ry)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            outer_silhouette = any(
                not in_griddle_union(x + dx, y + dy)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if outer_silhouette and not (x >= 23 and 5 <= y <= 8):
                c.set_px(x, y, K[0])
            elif top_border:
                # Front raised rim bevel catching top-left light
                if x <= 10:
                    c.set_px(x, y, K[4])
                elif x <= 17:
                    c.set_px(x, y, K[3])
                else:
                    c.set_px(x, y, K[2])
            elif not in_ellipse(x, y, cx, cy_top + 0.15, 9.4, 2.45):
                # Rim top thickness
                if y <= 4 and x <= 11:
                    c.set_px(x, y, K[5] if 5 <= x <= 8 else K[4])
                elif x <= 15:
                    c.set_px(x, y, K[3])
                else:
                    c.set_px(x, y, K[2])
            else:
                # Flat seasoned black griddle cooking bed
                if y <= 4 and x <= 15:
                    c.set_px(x, y, K[1])
                elif 9 <= x <= 14 and 6 <= y <= 7:
                    c.set_px(x, y, K[3])
                elif x >= 19:
                    c.set_px(x, y, K[1])
                else:
                    c.set_px(x, y, K[2])

    # Clean handle-to-rim weld & open loop hole
    c.set_px(24, 5, K[4])
    c.set_px(24, 6, K[3])
    c.set_px(24, 7, K[2])
    c.set_px(24, 8, K[1])
    for hx in (26, 27):
        for hy in (6, 7):
            c.set_px(hx, hy, TRANSPARENT)

    # 5. Three thick golden barley cakes around its rim
    def draw_barley_cake(x0, y0, pore_variant=0):
        # Sear contact shadow on griddle bed
        for sx in range(x0 + 1, x0 + 6):
            if in_ellipse(sx, y0 + 5, cx, cy_top, rx - 0.5, ry - 0.3):
                c.set_px(sx, y0 + 5, K[0])

        # Top outline
        c.hline(x0 + 1, x0 + 4, y0, Y[0])

        # Upper top plane (porous golden barley surface)
        c.set_px(x0, y0 + 1, Y[0])
        c.set_px(x0 + 1, y0 + 1, Y[5])
        c.set_px(x0 + 2, y0 + 1, Y[4] if pore_variant == 0 else Y[2])
        c.set_px(x0 + 3, y0 + 1, Y[2] if pore_variant == 0 else Y[4])
        c.set_px(x0 + 4, y0 + 1, Y[3])
        c.set_px(x0 + 5, y0 + 1, Y[0])

        # Lower top plane
        c.set_px(x0, y0 + 2, Y[0])
        c.set_px(x0 + 1, y0 + 2, Y[4])
        c.set_px(x0 + 2, y0 + 2, O[2] if pore_variant != 2 else Y[4])
        c.set_px(x0 + 3, y0 + 2, Y[4] if pore_variant != 2 else O[2])
        c.set_px(x0 + 4, y0 + 2, Y[3])
        c.set_px(x0 + 5, y0 + 2, Y[0])

        # Thick toasted golden-brown front side
        c.set_px(x0, y0 + 3, Y[0])
        c.set_px(x0 + 1, y0 + 3, Y[2])
        c.set_px(x0 + 2, y0 + 3, O[2])
        c.set_px(x0 + 3, y0 + 3, Y[1])
        c.set_px(x0 + 4, y0 + 3, O[1])
        c.set_px(x0 + 5, y0 + 3, Y[0])

        # Bottom seared outline
        c.hline(x0 + 1, x0 + 4, y0 + 4, Y[0])

    draw_barley_cake(10, 1, pore_variant=0)  # Back-rim barley cake
    draw_barley_cake(4, 4, pore_variant=1)   # Front-left rim barley cake
    draw_barley_cake(17, 3, pore_variant=2)  # Right-rim barley cake

    return c.img


def draw_tilted_pie_cooling_stool():
    c = PixelCanvas(32, 32)
    DW = PAL["darkwood"]
    W = PAL["wood"]
    CD = PAL["cedar"]
    Y = PAL["yellow"]
    O = PAL["orange"]
    CR = PAL["cream"]
    R = PAL["red"]
    ST = PAL["steel"]
    P = PAL["pavement"]
    A = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the X-legged stand
    c.fill_ellipse(15.5, 28.8, 10.6, 1.9, P[1])
    c.fill_ellipse(15.5, 28.8, 8.2, 1.2, P[0])
    for fx in (7, 8, 23, 24):
        c.set_px(fx, 29, A[0])
        c.set_px(fx, 30, P[1])
    for bfx in (9, 10, 21, 22):
        c.set_px(bfx, 27, A[0])

    # 2. Low X-legged stand (rear X-frame for depth + crisp foreground X-legs)
    # Rear X-legs (darker wood shades behind)
    for y in range(18, 28):
        t = (y - 18) / 9.0
        bx1 = int(round(9 + 12 * t))
        bx2 = int(round(22 - 12 * t))
        for bx in (bx1, bx2):
            c.set_px(bx - 1, y, DW[0])
            c.set_px(bx, y, DW[2])
            c.set_px(bx + 1, y, DW[1])
            c.set_px(bx + 2, y, DW[0])

    # Central horizontal stretcher bar between rear X and front X
    c.hline(14, 17, 22, DW[1])
    c.hline(14, 17, 23, DW[2])

    # Front X-leg 1 (top-right to bottom-left)
    for y in range(18, 30):
        t = (y - 18) / 11.0
        cx_leg = 23.0 - 16.0 * t
        x_left = int(math.floor(cx_leg - 1.2))
        x_right = x_left + 3
        c.set_px(x_left, y, W[0])
        c.set_px(x_left + 1, y, W[4] if y > 19 else W[2])
        c.set_px(x_left + 2, y, W[2])
        c.set_px(x_right, y, W[0])
    c.hline(6, 9, 29, W[0])

    # Front X-leg 2 (top-left to bottom-right, crossing cleanly over Leg 1)
    for y in range(18, 30):
        t = (y - 18) / 11.0
        cx_leg = 8.0 + 16.0 * t
        x_left = int(math.floor(cx_leg - 1.2))
        x_right = x_left + 3
        c.set_px(x_left, y, W[0])
        c.set_px(x_left + 1, y, W[5] if y > 19 else W[3])
        c.set_px(x_left + 2, y, W[3])
        c.set_px(x_right, y, W[0])
    c.hline(22, 25, 29, W[0])

    # Pivot dowel pin at the center of the X-joint
    c.set_px(15, 23, CD[5])
    c.set_px(16, 23, W[4])
    c.set_px(15, 24, W[3])
    c.set_px(16, 24, W[1])

    # 3. Dark square wooden cooling top (slightly tilted forward in 3/4 view)
    # Trapezoid top plane from y=7..16, front slab thickness y=16..18 (x=5..26)
    for y in range(7, 17):
        t = (y - 7) / 9.0
        xl = int(round(7.0 - 2.0 * t))
        xr = int(round(24.0 + 2.0 * t))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 7:
                c.set_px(x, y, DW[0])
            else:
                # Dark wood grain and plank joints so the square corners read sharply
                if x in (10, 21):
                    c.set_px(x, y, DW[2])
                elif x < 16:
                    c.set_px(x, y, DW[4] if (x + y) % 4 != 0 else DW[3])
                else:
                    c.set_px(x, y, DW[3] if (x + y) % 4 != 0 else DW[2])

    # Crisp square front bevel and front slab edge (y=16..18, x=5..26)
    c.set_px(5, 16, DW[0])
    c.set_px(26, 16, DW[0])
    for x in range(6, 26):
        if x <= 11:
            c.set_px(x, 16, DW[5])
        elif x <= 20:
            c.set_px(x, 16, DW[4])
        else:
            c.set_px(x, 16, DW[3])

    c.set_px(5, 17, DW[0])
    c.set_px(26, 17, DW[0])
    for x in range(6, 26):
        if x <= 10:
            c.set_px(x, 17, DW[3])
        elif x <= 20:
            c.set_px(x, 17, DW[2])
        else:
            c.set_px(x, 17, DW[1])

    c.hline(5, 26, 18, DW[0])

    # Cast shadow from overhanging pie onto the dark square top
    for y in range(12, 18):
        for x in range(6, 26):
            if in_ellipse(x, y, 15.5, 10.4, 12.2, 7.3) and c.get_px(x, y) != DW[0]:
                c.set_px(x, y, DW[1] if y < 17 else DW[0])

    # Dark tin pie dish lip glimpsed right beneath the overhanging front crust
    for x in range(10, 22):
        if in_ellipse(x, 16, 15.5, 10.0, 11.0, 7.2):
            c.set_px(x, 16, ST[2] if x < 15 else ST[1])
            if 12 <= x <= 19:
                c.set_px(x, 17, ST[0])

    # 4. Broad single lattice pie with scalloped crust projecting beyond the square top
    # Pie spans x=2..29 (projects 3-4 px past square top's x=6..25 sides and overhangs front center y=16..17)
    cx, cy = 15.5, 8.9
    rx, ry = 13.0, 7.3

    def pie_scallop_radius(ang):
        return 1.0 + 0.055 * math.cos(16.0 * ang)

    def inside_scallop(px_x, px_y, center_y):
        dx = (px_x - cx) / rx
        dy = (px_y - center_y) / ry
        r = math.hypot(dx, dy)
        ang = math.atan2(dy, dx)
        return r <= pie_scallop_radius(ang)

    # Lower baked thickness of overhanging scalloped crust (shifted 1.1px down)
    cy_low = cy + 1.15
    for y in range(1, 19):
        for x in range(1, 31):
            if not inside_scallop(x, y, cy_low):
                continue
            is_edge = any(
                not (inside_scallop(x + dx, y + dy, cy_low) or inside_scallop(x + dx, y + dy, cy))
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_edge:
                c.set_px(x, y, Y[0])
            else:
                if x < 11:
                    c.set_px(x, y, Y[2])
                elif x < 20:
                    c.set_px(x, y, O[2])
                else:
                    c.set_px(x, y, O[1])

    # Upper scalloped pastry crust & woven lattice dome
    for y in range(1, 18):
        for x in range(1, 31):
            if not inside_scallop(x, y, cy):
                continue
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            r_lim = pie_scallop_radius(ang)

            outer_sil = any(
                not (inside_scallop(x + ox, y + oy, cy) or inside_scallop(x + ox, y + oy, cy_low))
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if outer_sil:
                c.set_px(x, y, Y[0])
                continue

            if r >= 0.73:
                # Scalloped fluted crust rim
                flute = math.cos(16.0 * ang)
                light = -0.55 * dx - 0.75 * dy + 0.32 * flute
                if r < 0.78:
                    c.set_px(x, y, O[2] if light < 0.1 else Y[2])
                elif light > 0.42:
                    c.set_px(x, y, Y[5])
                elif light > 0.15:
                    c.set_px(x, y, Y[4])
                elif light > -0.15:
                    c.set_px(x, y, Y[3])
                elif light > -0.42:
                    c.set_px(x, y, O[3])
                else:
                    c.set_px(x, y, Y[2])
            else:
                # Woven golden lattice strips over bubbling berry filling
                u = (x - cx) + 1.55 * (y - cy)
                v = (x - cx) - 1.55 * (y - cy)
                period = 4.8
                strip_w = 1.85
                mu = u % period
                mv = v % period
                on_u = mu < strip_w
                on_v = mv < strip_w
                iu = int(math.floor(u / period))
                iv = int(math.floor(v / period))
                u_over = ((iu + iv) % 2) == 0
                dome_light = -0.55 * dx - 0.75 * dy

                if on_u or on_v:
                    # Over-under weave shadow tuck right next to crossing strip
                    tuck_shadow = False
                    if on_u and not on_v and not u_over and (mv < strip_w + 1.0 or mv > period - 1.0):
                        tuck_shadow = True
                    if on_v and not on_u and u_over and (mu < strip_w + 1.0 or mu > period - 1.0):
                        tuck_shadow = True

                    if tuck_shadow:
                        c.set_px(x, y, O[2] if dome_light < 0.1 else Y[2])
                    elif dome_light > 0.32:
                        c.set_px(x, y, CR[5] if (on_u and on_v) else Y[5])
                    elif dome_light > 0.05:
                        c.set_px(x, y, Y[4])
                    elif dome_light > -0.22:
                        c.set_px(x, y, Y[3])
                    else:
                        c.set_px(x, y, O[3])
                else:
                    # Jammy ruby filling recessed beneath lattice weave
                    near_strip_tl = (mu < strip_w + 0.95) or (mv < strip_w + 0.95)
                    if near_strip_tl or r > 0.67:
                        c.set_px(x, y, R[0])
                    elif dome_light > 0.18 and mu > strip_w + 1.4 and mv > strip_w + 1.4:
                        c.set_px(x, y, R[4])
                    elif dome_light > -0.1:
                        c.set_px(x, y, R[2])
                    else:
                        c.set_px(x, y, R[1])

    return c.img


def draw_candle_end_bucket():
    c = PixelCanvas(32, 32)
    BR = PAL["brick"]
    RT = PAL["rooftile"]
    O = PAL["orange"]
    CR = PAL["cream"]
    DW = PAL["darkwood"]
    W = PAL["wood"]
    K = PAL["kuro"]
    P = PAL["pavement"]

    CU0 = BR[0]  # Darkest copper outline
    CU1 = BR[2]  # Deep copper shadow
    CU2 = RT[3]  # Mid-dark copper
    CU3 = O[2]   # Rich copper
    CU4 = RT[4]  # Warm lit copper
    CU5 = O[3]   # Bright copper
    CU6 = O[4]   # Specular highlight band
    CU7 = O[5]   # Metallic rim glint

    # 1. Soft opaque contact shadow on floor under squat bucket
    c.fill_ellipse(15.5, 28.7, 10.0, 2.0, P[1])
    c.fill_ellipse(15.5, 28.7, 7.8, 1.3, P[0])

    # 2. Squat copper bucket back rim & dark hollow interior (y=8..16, x=5..26)
    cx_rim, cy_rim = 15.5, 12.0
    for y in range(8, 17):
        for x in range(4, 28):
            if not in_ellipse(x, y, cx_rim, cy_rim, 10.8, 4.0):
                continue
            is_outer = any(
                not in_ellipse(x + dx, y + dy, cx_rim, cy_rim, 10.8, 4.0)
                for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if is_outer:
                c.set_px(x, y, CU0)
            elif not in_ellipse(x, y, cx_rim, cy_rim + 0.2, 9.3, 2.8):
                c.set_px(x, y, CU5 if x < 14 else (CU4 if x < 20 else CU2))
            else:
                # Dark interior hollow of bucket
                c.set_px(x, y, W[1] if (y <= 10 and x < 16) else DW[0])

    # 3. Five thick ivory candle stubs protruding unevenly (back row first, front row second)
    def draw_candle_stub(x_base, y_top, y_bot, lean_dx=0, drip_offset=None):
        height = max(1, y_bot - y_top)
        for y in range(y_top, y_bot + 1):
            # Subtle lean near top if lean_dx != 0
            shift = int(round(lean_dx * (1.0 - (y - y_top) / float(height))))
            x0 = x_base + shift
            if y == y_top:
                c.hline(x0 + 1, x0 + 4, y, CR[0])
            elif y == y_top + 1:
                c.set_px(x0, y, CR[0])
                c.set_px(x0 + 1, y, CR[6])
                c.set_px(x0 + 2, y, DW[0])  # Charred wick in concave pool
                c.set_px(x0 + 3, y, CR[3])
                c.set_px(x0 + 4, y, CR[5])
                c.set_px(x0 + 5, y, CR[0])
                # 1px wick tip poking up cleanly
                c.set_px(x0 + 2, y - 1, DW[0])
            elif y == y_top + 2:
                c.set_px(x0, y, CR[0])
                c.set_px(x0 + 1, y, CR[6])
                c.set_px(x0 + 2, y, CR[5])
                c.set_px(x0 + 3, y, CR[4])
                c.set_px(x0 + 4, y, CR[3])
                c.set_px(x0 + 5, y, CR[0])
            else:
                c.set_px(x0, y, CR[0])
                c.set_px(x0 + 1, y, CR[5])
                c.set_px(x0 + 2, y, CR[4])
                c.set_px(x0 + 3, y, CR[3])
                c.set_px(x0 + 4, y, CR[2] if y < y_top + 6 else CR[1])
                c.set_px(x0 + 5, y, CR[0])

        if drip_offset is not None:
            dx_col, drip_len = drip_offset
            shift_top = int(round(lean_dx))
            xd = x_base + shift_top + dx_col
            for dy in range(2, 2 + drip_len):
                c.set_px(xd, y_top + dy, CR[6] if dy == 1 + drip_len else CR[5])
            c.set_px(xd, y_top + 2 + drip_len, CR[2])

    # Back 3 uneven thick stubs
    draw_candle_stub(6, 3, 14, lean_dx=-1, drip_offset=(2, 3))    # Stub 1: Back-left (top y=3, leans left)
    draw_candle_stub(12, 1, 14, lean_dx=0, drip_offset=(1, 4))    # Stub 2: Back-center (tallest, top y=1)
    draw_candle_stub(19, 4, 14, lean_dx=1, drip_offset=(3, 2))    # Stub 3: Back-right (top y=4, leans right)

    # Front 2 uneven thick stubs nestled inside the bucket opening
    draw_candle_stub(16, 6, 16, lean_dx=0, drip_offset=(2, 3))    # Stub 4: Front-right (medium-short, top y=6)
    draw_candle_stub(9, 8, 16, lean_dx=0, drip_offset=(1, 3))     # Stub 5: Front-left (shortest thick stub, top y=8)

    # 4. Squat copper bucket front wall & rolled front rim (drawn over lower candle bases so stubs emerge from inside)
    def bucket_half_width(y):
        t = max(0.0, min(1.0, (y - 12.0) / 14.0))
        return 10.6 - 1.9 * t

    def in_bucket_front(x, y):
        if y < 12 or y > 29:
            return False
        hw = bucket_half_width(min(y, 26))
        if abs(x - 15.5) > hw:
            return False
        # Must be at or below the front inner opening arc
        dx_rim = (x - cx_rim) / 10.6
        if abs(dx_rim) <= 1.0:
            y_front_inner = cy_rim + 2.7 * math.sqrt(max(0.0, 1.0 - dx_rim * dx_rim))
        else:
            y_front_inner = cy_rim
        if y < y_front_inner:
            return False
        # Curved squat bottom below y=25.5
        if y > 25.5:
            dx_bot = (x - 15.5) / 8.7
            dy_bot = (y - 25.5) / 3.4
            return (dx_bot * dx_bot + dy_bot * dy_bot) <= 1.0
        return True

    for y in range(12, 30):
        hw = bucket_half_width(min(y, 26))
        for x in range(4, 28):
            if not in_bucket_front(x, y):
                continue
            dx_rim = (x - cx_rim) / 10.6
            y_front_inner = cy_rim + (
                2.7 * math.sqrt(max(0.0, 1.0 - dx_rim * dx_rim)) if abs(dx_rim) <= 1.0 else 0.0
            )
            dy_from_rim = y - y_front_inner

            # Check outer left/right/bottom border of bucket body
            outer_edge = any(
                not in_bucket_front(x + ox, y + oy) and (y + oy > y_front_inner + 0.8 or abs(x + ox - 15.5) > hw)
                for ox, oy in ((-1, 0), (1, 0), (0, 1))
            )
            if outer_edge:
                c.set_px(x, y, CU0)
                continue

            nx = (x - 15.5) / hw
            if dy_from_rim < 0.85:
                # Crisp dark inner seam where copper lip meets ivory candles
                c.set_px(x, y, CU0)
            elif dy_from_rim < 2.25:
                # Thick rolled front copper rim catching top-left light
                if nx < -0.65:
                    c.set_px(x, y, CU5)
                elif nx < -0.10:
                    c.set_px(x, y, CU7)
                elif nx < 0.35:
                    c.set_px(x, y, CU6)
                elif nx < 0.70:
                    c.set_px(x, y, CU4)
                else:
                    c.set_px(x, y, CU2)
            elif dy_from_rim < 3.2:
                # Cast shadow directly beneath rolled rim
                c.set_px(x, y, CU1 if nx < 0.5 else CU0)
            else:
                # Squat hammered copper belly + lower riveted copper band
                dx_bot = (x - 15.5) / 8.7
                y_bot_curve = 25.5 + 3.4 * math.sqrt(max(0.0, 1.0 - min(1.0, dx_bot * dx_bot)))
                dist_bot = y_bot_curve - y

                # Base cylindrical metallic shading
                if nx < -0.78:
                    shade_idx = 3
                elif nx < -0.32:
                    shade_idx = 6
                elif nx < -0.05:
                    shade_idx = 5
                elif nx < 0.32:
                    shade_idx = 4
                elif nx < 0.68:
                    shade_idx = 2
                else:
                    shade_idx = 1

                # Subtle hammered copper facet texture
                if 3.5 < dist_bot < 9.5 and ((x * 3 + y * 5) % 11 == 0):
                    shade_idx = max(1, min(6, shade_idx + (1 if nx < 0 else -1)))

                # Lower riveted copper band near base
                if 2.2 <= dist_bot < 3.2:
                    shade_idx = min(7, shade_idx + 1)
                elif 1.3 <= dist_bot < 2.2:
                    shade_idx = max(1, shade_idx - 1)

                copper_ramp = [CU0, CU1, CU2, CU3, CU4, CU5, CU6, CU7]
                c.set_px(x, y, copper_ramp[shade_idx])

    # Small copper rivets along lower band
    for rx_riv, ry_riv in ((10, 26), (15, 27), (21, 26)):
        c.set_px(rx_riv, ry_riv, CU6 if rx_riv < 18 else CU4)
        c.set_px(rx_riv + 1, ry_riv, CU1)

    # Small ivory wax drip spilling over the front rolled copper rim from front-left stub
    c.set_px(11, 14, CR[5])
    c.set_px(11, 15, CR[5])
    c.set_px(11, 16, CR[6])
    c.set_px(11, 17, CU1)

    # 5. Side handle lugs (ears) & heavy iron bail handle resting against the front
    # Left lug (x=3..5, y=12..15)
    c.hline(3, 4, 12, K[0])
    c.set_px(3, 13, K[0])
    c.set_px(4, 13, K[5])
    c.set_px(3, 14, K[0])
    c.set_px(4, 14, K[3])
    c.hline(3, 4, 15, K[0])

    # Right lug (x=27..28, y=12..15)
    c.hline(27, 28, 12, K[0])
    c.set_px(27, 13, K[3])
    c.set_px(28, 13, K[0])
    c.set_px(27, 14, K[2])
    c.set_px(28, 14, K[0])
    c.hline(27, 28, 15, K[0])

    # Contact shadow cast onto the copper belly by the heavy handle resting against the front
    handle_pts = []
    for x in range(4, 28):
        s = math.sin(math.pi * (x - 4) / 23.0)
        yh = int(round(14.0 + 8.6 * (s ** 0.72)))
        handle_pts.append((x, yh))
        if in_bucket_front(x, yh + 2) and c.get_px(x, yh + 2) != CU0:
            c.set_px(x, yh + 2, CU0 if 11 <= x <= 20 else CU1)

    # Forged heavy bail handle arc
    prev_y = None
    for x, yh in handle_pts:
        if prev_y is not None and abs(yh - prev_y) > 1:
            step = 1 if yh > prev_y else -1
            for yy in range(prev_y + step, yh, step):
                c.set_px(x if step > 0 else x - 1, yy, K[4] if x < 16 else K[2])
                c.set_px(x if step > 0 else x - 1, yy + 1, K[0])
        top_col = K[6] if 6 <= x <= 11 else (K[5] if x < 19 else K[3])
        bot_col = K[2] if x < 16 else K[1]
        if x in (4, 27):
            c.set_px(x, yh, K[0])
            c.set_px(x, yh + 1, K[0])
        else:
            c.set_px(x, yh, top_col)
            c.set_px(x, yh + 1, bot_col)
            if in_bucket_front(x, yh + 2):
                c.set_px(x, yh + 2, K[0])
        prev_y = yh

    # Heavy central handle grip collar resting snugly against the copper front (x=12..19, y=21..24)
    c.hline(12, 19, 21, K[0])
    c.set_px(12, 22, K[0])
    c.set_px(19, 22, K[0])
    c.set_px(12, 23, K[0])
    c.set_px(19, 23, K[0])
    for x in range(13, 19):
        c.set_px(x, 22, K[6] if x <= 15 else K[5])
        c.set_px(x, 23, K[3] if x <= 15 else K[2])
    c.hline(12, 19, 24, K[0])
    for x in range(13, 20):
        if in_bucket_front(x, 25):
            c.set_px(x, 25, CU0)

    return c.img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-fireside-crumpet-griddle", (32, 16), draw_fireside_crumpet_griddle()),
        ("fa-tilted-pie-cooling-stool", (32, 32), draw_tilted_pie_cooling_stool()),
        ("fa-candle-end-bucket", (32, 32), draw_candle_end_bucket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()