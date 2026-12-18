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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for ramp in PAL.values()
    for rgba in ramp
}


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = color

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            xa, xb = max(0, min(x0, x1)), min(self.w - 1, max(x0, x1))
            for x in range(xa, xb + 1):
                self.px_access[x, y] = color

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            ya, yb = max(0, min(y0, y1)), min(self.h - 1, max(y0, y1))
            for y in range(ya, yb + 1):
                self.px_access[x, y] = color

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        xa, xb = min(x0, x1), max(x0, x1)
        ya, yb = min(y0, y1), max(y0, y1)
        for y in range(ya, yb + 1):
            self.hline(xa, xb, y, color)

    def poly(self, points: list[tuple[int, int]], color: tuple[int, int, int, int]) -> None:
        self.draw.polygon(points, fill=color)

    def ellipse_fill(
        self, cx: float, cy: float, rx: float, ry: float, color: tuple[int, int, int, int]
    ) -> None:
        x0 = max(0, int(math.floor(cx - rx - 1)))
        x1 = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y0 = max(0, int(math.floor(cy - ry - 1)))
        y1 = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    self.px_access[x, y] = color


def draw_flattened_potion_flask() -> Image.Image:
    c = PixelCanvas(32, 32)
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    glass = PAL["glass"]
    straw = PAL["straw"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # Soft opaque ground contact shadow under the flattened resting edge
    c.hline(5, 20, 29, pavement[0])
    c.hline(3, 22, 28, pavement[0])
    c.hline(4, 21, 28, asphalt[0])
    c.hline(6, 19, 28, ink[0])

    # Flask body row bounds: circular dome on top/sides, squashed dead-flat at bottom y=27
    body_rows = {
        4: (9, 15),
        5: (7, 17),
        6: (5, 19),
        7: (4, 20),
        8: (4, 20),
        9: (3, 21),
        10: (3, 21),
        11: (2, 22),
        12: (2, 22),
        13: (2, 22),
        14: (2, 22),
        15: (2, 22),
        16: (2, 22),
        17: (2, 22),
        18: (2, 22),
        19: (2, 22),
        20: (2, 22),
        21: (2, 22),
        22: (2, 22),
        23: (2, 22),
        24: (2, 22),
        25: (3, 21),
        26: (3, 21),
        27: (4, 20),
    }

    # 1. Fill base amber glass silhouette
    for y, (xl, xr) in body_rows.items():
        c.hline(xl, xr, y, orange[2])

    # 2. Shade 3/4 top dome plane (y=5..10) vs broad front face (y=11..26)
    def front_shoulder_y(x: int) -> int:
        return 10 + int(((x - 12.0) / 8.2) ** 2 * 3.6)

    for y in range(5, 27):
        xl, xr = body_rows[y]
        for x in range(xl + 1, xr):
            sy = front_shoulder_y(x)
            if y < sy:
                # 3/4 Top plane of the thick amber flask
                if x <= 11:
                    c.px(x, y, orange[4])
                elif x <= 16:
                    c.px(x, y, orange[3])
                else:
                    c.px(x, y, orange[2])
            elif y == sy:
                # Front-top shoulder bevel separating top plane from broad front face
                if x <= 12:
                    c.px(x, y, orange[5])
                elif x <= 16:
                    c.px(x, y, orange[4])
                else:
                    c.px(x, y, orange[3])
            else:
                # Broad front face: outer amber glass walls + hollow chamber
                if x <= xl + 1:
                    c.px(x, y, orange[4] if y < 22 else orange[3])
                elif x >= xr - 1:
                    c.px(x, y, orange[1])
                elif y == 25:
                    # Internal golden refraction along flattened bottom glass floor
                    c.px(x, y, orange[4] if x <= 13 else orange[3])
                elif y == 26:
                    # Thick flattened amber glass base wall
                    c.px(x, y, orange[2] if x <= 13 else orange[1])
                else:
                    # Upper hollow amber chamber (above liquid)
                    if x <= 10:
                        c.px(x, y, orange[2])
                    elif x <= 16:
                        c.px(x, y, orange[3])
                    else:
                        c.px(x, y, orange[1])

    # Top-left specular gleam on the 3/4 amber top dome
    c.hline(8, 12, 5, orange[5])
    c.hline(7, 11, 6, orange[5])
    c.hline(6, 9, 7, orange[5])
    c.px(8, 6, yellow[5])
    c.px(9, 6, yellow[5])
    c.px(7, 7, yellow[5])

    # Front glass vertical reflection streak in upper empty chamber
    c.vline(5, 12, 14, orange[5])
    c.px(6, 12, orange[4])

    # 3. Level band of blue liquid across the broad front (y=15..24, x=4..19)
    # 3/4 elliptical liquid top surface / meniscus (y=15..17)
    c.hline(5, 18, 15, glass[4])
    c.hline(14, 18, 15, blue[3])

    for x in range(4, 20):
        if 6 <= x <= 11:
            c.px(x, 16, glass[5])
        elif x <= 16:
            c.px(x, 16, blue[4])
        else:
            c.px(x, 16, blue[3])

    # Crisp horizontal front meniscus line touching front glass pane (y=17)
    for x in range(4, 20):
        if 5 <= x <= 10:
            c.px(x, 17, glass[6])
        elif x <= 16:
            c.px(x, 17, blue[5])
        else:
            c.px(x, 17, blue[4])

    # Broad front band of deep blue liquid (y=18..24)
    for y in range(18, 25):
        for x in range(4, 20):
            if y == 24:
                c.px(x, y, blue[1] if x <= 13 else blue[0])
            elif x == 4:
                c.px(x, y, blue[2])
            elif x == 5:
                c.px(x, y, blue[5] if y <= 22 else blue[4])
            elif x <= 10:
                c.px(x, y, blue[3])
            elif x <= 15:
                c.px(x, y, blue[2])
            elif x <= 18:
                c.px(x, y, blue[1])
            else:
                c.px(x, y, blue[0])

    # Subtle potion bubbles inside the blue band
    c.px(9, 19, blue[5])
    c.px(11, 20, blue[4])
    c.px(14, 22, blue[4])
    c.px(12, 22, blue[3])

    # 4. Crisp material-matched amber glass outline around flask body
    for y, (xl, xr) in body_rows.items():
        if y == 4:
            for x in range(xl, xr + 1):
                c.px(x, y, orange[1] if x <= 12 else orange[0])
        elif y == 27:
            c.hline(xl, xr, y, orange[0])
        else:
            prev_xl, prev_xr = body_rows[y - 1]
            next_xl, next_xr = body_rows[y + 1]
            left_span = max(xl, min(prev_xl, next_xl) - 1)
            right_span = min(xr, max(prev_xr, next_xr) + 1)
            for x in range(xl, left_span + 1):
                c.px(x, y, orange[1] if y <= 10 else orange[0])
            for x in range(right_span, xr + 1):
                c.px(x, y, orange[0])

    # 5. Sideways neck, flared glass lip, and sideways cork on the right (x=21..30)
    # Neck cylinder joining right side of flask (x=21..24, y=13..20)
    c.hline(22, 24, 13, orange[0])
    c.hline(21, 24, 14, orange[4])
    c.px(22, 14, orange[5])
    c.px(23, 14, orange[5])
    c.hline(21, 24, 15, orange[3])
    # Level blue potion reaching partway into the corked neck bore
    c.hline(20, 24, 16, glass[4])
    c.hline(20, 24, 17, blue[3])
    c.hline(20, 24, 18, blue[2])
    c.hline(21, 24, 19, orange[1])
    c.hline(22, 24, 20, orange[0])

    # Flared amber glass lip / collar ring (x=25..26, y=12..21)
    c.rect(25, 12, 26, 21, orange[0])
    c.px(25, 13, orange[5])
    c.px(26, 13, orange[4])
    c.px(25, 14, yellow[4])
    c.px(26, 14, orange[5])
    c.rect(25, 15, 26, 16, orange[4])
    c.rect(25, 17, 26, 18, orange[3])
    c.rect(25, 19, 26, 20, orange[1])

    # Sideways cork stopper pointing right (x=27..30, y=13..20)
    c.hline(27, 29, 13, straw[0])
    c.hline(27, 29, 20, straw[0])
    c.vline(30, 14, 19, straw[0])
    # Cork 3/4 top lit plane
    c.hline(27, 29, 14, straw[5])
    c.hline(27, 28, 15, straw[4])
    c.px(29, 15, straw[3])
    # Cork front curved face + pores + end bevel
    c.hline(27, 28, 16, straw[3])
    c.px(29, 16, straw[2])
    c.hline(27, 28, 17, straw[2])
    c.px(29, 17, straw[2])
    c.hline(27, 28, 18, straw[2])
    c.px(29, 18, straw[1])
    c.hline(27, 29, 19, straw[1])
    # Cork texture specks
    c.px(28, 16, straw[1])
    c.px(27, 18, straw[1])

    return c.img


def draw_ladle_lipped_copper_vat() -> Image.Image:
    c = PixelCanvas(48, 32)
    orange = PAL["orange"]
    brick = PAL["brick"]
    aka = PAL["aka"]
    green = PAL["green"]
    foliage = PAL["foliage"]
    kuro = PAL["kuro"]
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    pavement = PAL["pavement"]

    # 1. Ground contact shadow under vat & black feet (leaving air open under overhanging lip)
    c.ellipse_fill(18.0, 29.0, 14.5, 1.8, pavement[0])
    c.ellipse_fill(18.0, 28.8, 11.5, 1.1, asphalt[0])
    c.hline(6, 11, 29, ink[0])
    c.hline(25, 30, 29, ink[0])

    # 2. Low copper vat main front belly (x=2..34, y=10..26)
    for x in range(2, 35):
        y_bot = int(round(26.2 - 4.4 * ((x - 18.0) / 16.0) ** 2))
        for y in range(10, y_bot + 1):
            if x == 2 or x == 34 or y == y_bot:
                c.px(x, y, brick[0])
            elif y == y_bot - 1:
                c.px(x, y, orange[1] if x < 18 else brick[1])
            else:
                if x <= 5:
                    col = orange[2]
                elif x <= 8:
                    col = orange[3]
                elif x <= 12:
                    col = orange[5] if x in (10, 11) and 17 <= y <= 22 else orange[4]
                elif x <= 18:
                    col = orange[3]
                elif x <= 23:
                    col = aka[5]
                elif x <= 28:
                    col = orange[2]
                else:
                    col = orange[1] if x <= 31 else brick[2]
                c.px(x, y, col)

        # Horizontal riveted copper lap-seam across belly
        y_seam = y_bot - 4
        if 3 < x < 33 and y_seam >= 18:
            c.px(x, y_seam, orange[1] if x <= 20 else brick[1])
            if x in (6, 12, 18, 24, 30):
                c.px(x, y_seam - 1, orange[5] if x <= 18 else orange[3])
                c.px(x, y_seam, brick[0])

    # 3. Drawn-out deep pouring lip / ladle trough projecting right to x=45
    # Geometry helpers for the projecting spout (x=30..45)
    def lip_back_y(x: int) -> int:
        if x <= 31:
            return 7
        if x <= 35:
            return 8
        if x <= 39:
            return 9
        if x <= 43:
            return 10
        return 11

    def lip_front_y(x: int) -> int:
        if x <= 35:
            return 15
        if x <= 41:
            return 14
        if x <= 44:
            return 13
        return 12

    def lip_trough_bot_y(x: int) -> int:
        table = {
            30: 22, 31: 22, 32: 22, 33: 21, 34: 21,
            35: 20, 36: 20, 37: 19, 38: 19, 39: 18,
            40: 18, 41: 17, 42: 17, 43: 16, 44: 15, 45: 13,
        }
        return table[x]

    # Draw deep copper trough exterior belly beneath the projecting pouring lip
    for x in range(30, 46):
        yf = lip_front_y(x)
        yb = lip_trough_bot_y(x)
        for y in range(yf, yb + 1):
            if x == 45 or y == yb:
                c.px(x, y, brick[0])
            elif y == yf + 1:
                c.px(x, y, orange[3] if x <= 40 else orange[4])
            elif y == yb - 1:
                c.px(x, y, brick[1])
            elif y >= yb - 2:
                c.px(x, y, brick[2])
            else:
                c.px(x, y, orange[2] if x <= 38 else aka[4])

    # 4. Sculpted black iron front feet (left foot x=6..11, front-right foot x=25..30)
    # Note: pouring lip extends out to x=45, 15px past the black front foot at x=25..30
    def draw_black_foot(fx: int) -> None:
        # Upper mounting bracket bolted to lower vat belly
        c.rect(fx + 1, 23, fx + 4, 25, kuro[0])
        c.rect(fx + 2, 24, fx + 3, 25, kuro[2])
        c.px(fx + 2, 24, kuro[4])
        # Sturdy flared black paw/foot pad
        c.rect(fx, 26, fx + 5, 29, kuro[0])
        c.rect(fx + 1, 26, fx + 4, 28, kuro[1])
        c.vline(fx + 1, 26, 28, kuro[3])
        c.px(fx + 1, 26, kuro[4])
        c.vline(fx + 2, 26, 28, kuro[2])

    draw_black_foot(6)
    draw_black_foot(25)

    # 5. Top rolled copper rim oval of vat + extended pouring lip rim
    for y in range(3, 18):
        for x in range(2, 35):
            dx = (x - 18.0) / 16.2
            dy = (y - 10.0) / 6.9
            d2 = dx * dx + dy * dy
            if d2 <= 1.0:
                if d2 >= 0.84:
                    c.px(x, y, orange[1] if (x <= 18 and y <= 6) else brick[0])
                elif y <= 7 and x <= 20:
                    c.px(x, y, orange[5] if d2 >= 0.62 and x <= 16 else orange[4])
                elif x <= 8:
                    c.px(x, y, orange[4])
                else:
                    c.px(x, y, orange[3])

    # Merge top plane & back rim of drawn-out pouring lip (x=30..45)
    for x in range(30, 46):
        ybk = lip_back_y(x)
        yfr = lip_front_y(x)
        c.px(x, ybk, brick[0])
        if x < 45:
            c.px(x, ybk + 1, orange[4] if x >= 38 else orange[3])
        # Pouring tip highlight
        if x >= 44:
            for yy in range(ybk + 1, yfr):
                c.px(x, yy, orange[3] if x == 44 else brick[0])

    # 6. Inner recessed copper wall + wide oval of green brew + spout brew channel
    for y in range(5, 16):
        for x in range(5, 33):
            dx = (x - 18.0) / 13.6
            dy = (y - 10.2) / 4.9
            if dx * dx + dy * dy <= 1.0:
                # Inner copper wall visible above brew level along back arc
                if x <= 14:
                    c.px(x, y, brick[1])
                elif x <= 21:
                    c.px(x, y, brick[2])
                elif x <= 27:
                    c.px(x, y, orange[2])
                else:
                    c.px(x, y, orange[3])

    # Inner recessed trough wall inside pouring lip
    for x in range(30, 44):
        ybk = lip_back_y(x)
        yfr = lip_front_y(x)
        for y in range(ybk + 1, yfr):
            if y == ybk + 1:
                c.px(x, y, orange[2] if x <= 38 else orange[3])
            else:
                c.px(x, y, brick[1])

    # Wide oval of green brew inside main vat (recessed 2px below back copper rim)
    for y in range(7, 16):
        for x in range(5, 33):
            dx_in = (x - 18.0) / 13.4
            dy_in = (y - 10.2) / 4.8
            dx_br = (x - 18.0) / 13.2
            dy_br = (y - 11.2) / 4.1
            if dx_in * dx_in + dy_in * dy_in <= 0.96 and dx_br * dx_br + dy_br * dy_br <= 1.0:
                r2 = dx_br * dx_br + dy_br * dy_br
                if r2 >= 0.80:
                    c.px(x, y, green[0] if (y <= 9 or x <= 8) else green[1])
                elif r2 >= 0.48:
                    c.px(x, y, green[2])
                else:
                    c.px(x, y, green[3])

    # Green brew extending into the deep pouring lip throat (x=30..41)
    for x in range(30, 42):
        ybk = lip_back_y(x)
        yfr = lip_front_y(x)
        y_brew_top = ybk + 2
        y_brew_bot = yfr - 1
        for y in range(y_brew_top, y_brew_bot + 1):
            if x >= 40:
                c.px(x, y, green[1])
            elif y == y_brew_top:
                c.px(x, y, green[2])
            else:
                c.px(x, y, green[3])

    # Alchemical brew surface ripples and bubbles
    for x in range(10, 16):
        c.px(x, 10, green[4])
    for x in range(19, 26):
        c.px(x, 12, green[4])
    for x in range(13, 20):
        c.px(x, 13, green[4])
    for x in range(32, 38):
        c.px(x, 12, green[4])

    # Simmering brew bubbles
    c.px(11, 11, green[5])
    c.px(12, 11, foliage[6])
    c.px(16, 10, green[5])
    c.px(23, 11, green[5])
    c.px(27, 11, foliage[6])
    c.px(35, 12, green[5])

    # 7. Redraw front rolled copper rim bead overhanging brew & casting shadow onto belly
    for x in range(4, 32):
        y_rim = int(round(10.0 + 6.4 * math.sqrt(max(0.0, 1.0 - ((x - 18.0) / 15.6) ** 2))))
        if x >= 30:
            y_rim = min(y_rim, 15)
        c.px(x, y_rim - 1, brick[0])
        c.px(x, y_rim, orange[5] if 9 <= x <= 19 else (orange[4] if x <= 25 else orange[3]))
        c.px(x, y_rim + 1, orange[2] if x <= 22 else brick[2])
        if y_rim + 2 <= 24:
            c.px(x, y_rim + 2, brick[1] if x >= 20 else orange[1])

    # Crisp rolled front lip edge along the drawn-out pouring spout (x=31..44)
    for x in range(31, 45):
        yfr = lip_front_y(x)
        c.px(x, yfr - 1, brick[0] if x >= 42 else green[1])
        c.px(x, yfr, orange[4] if x <= 40 else orange[5])

    return c.img


def draw_nesting_powder_scoops() -> Image.Image:
    c = PixelCanvas(32, 32)
    orange = PAL["orange"]
    brick = PAL["brick"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    darkwood = PAL["darkwood"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pavement = PAL["pavement"]

    # 1. Soft opaque floor contact shadow under wooden bin
    c.hline(6, 25, 30, pavement[0])
    c.hline(3, 28, 29, pavement[0])
    c.hline(4, 27, 29, ink[0])

    # 2. Floor bin back wall, 3/4 slanted side rims, and open dark interior (y=15..21)
    c.hline(5, 26, 15, darkwood[0])
    c.hline(6, 25, 16, wood[3])

    # Slanted 3/4 side walls of the open floor bin
    side_spans = {
        16: (4, 6, 25, 27),
        17: (4, 6, 25, 27),
        18: (3, 5, 26, 28),
        19: (3, 5, 26, 28),
        20: (3, 5, 26, 28),
    }
    for y, (lx0, lx1, rx0, rx1) in side_spans.items():
        # Dark interior cavity between side rims
        c.hline(lx1 + 1, rx0 - 1, y, darkwood[1] if y <= 18 else darkwood[2])
        # Left top rim plane (lit from top-left)
        c.px(lx0, y, darkwood[0])
        for x in range(lx0 + 1, lx1 + 1):
            c.px(x, y, wood[5] if y >= 18 else wood[4])
        # Right top rim plane
        for x in range(rx0, rx1):
            c.px(x, y, wood[3] if x == rx0 else wood[4])
        c.px(rx1, y, darkwood[0])

    # Drifts of pale alchemical powder settled inside left & right corners of the bin
    c.px(6, 19, cream[3])
    c.px(6, 20, cream[4])
    c.px(7, 20, cream[5])
    c.px(24, 19, cream[3])
    c.px(24, 20, cream[4])
    c.px(25, 20, cream[3])

    # 3. Helper to draw one upright deep copper scoop with forward-facing mouth & paddle handle
    def draw_upright_scoop(
        bowl_xl: int,
        bowl_xr: int,
        arch_top_y: int,
        bowl_bot_y: int,
        handle_xl: int,
        handle_xr: int,
        handle_top_y: int,
        with_powder: bool,
    ) -> None:
        # A. Broad paddle handle stepping upward behind the scoop hood
        neck_y0 = handle_top_y + 4
        neck_y1 = arch_top_y
        # Flared paddle blade
        c.rect(handle_xl, handle_top_y, handle_xr, neck_y0, brick[0])
        for y in range(handle_top_y + 1, neck_y0 + 1):
            for x in range(handle_xl + 1, handle_xr):
                if y == handle_top_y + 1:
                    c.px(x, y, orange[5] if x < handle_xr - 1 else orange[4])
                elif x == handle_xl + 1:
                    c.px(x, y, orange[4])
                elif x == handle_xr - 1:
                    c.px(x, y, orange[2])
                else:
                    c.px(x, y, orange[3])
        # Paddle neck joining scoop back spine
        c.rect(handle_xl + 1, neck_y0, handle_xr - 1, neck_y1, brick[0])
        for y in range(neck_y0, neck_y1 + 1):
            for x in range(handle_xl + 2, handle_xr - 1):
                c.px(x, y, orange[4] if x == handle_xl + 2 else orange[3])
        # Small dark hanging hole in center of paddle blade
        hole_x = (handle_xl + handle_xr) // 2
        c.px(hole_x, handle_top_y + 2, brick[0])

        # B. Deep hooded copper bowl with broad forward-facing open mouth
        for y in range(arch_top_y, bowl_bot_y + 1):
            dy = y - arch_top_y
            if dy == 0:
                xl, xr = bowl_xl + 3, bowl_xr - 3
            elif dy == 1:
                xl, xr = bowl_xl + 1, bowl_xr - 1
            elif y == bowl_bot_y and with_powder:
                xl, xr = bowl_xl + 1, bowl_xr - 1
            else:
                xl, xr = bowl_xl, bowl_xr

            mid_x = (bowl_xl + bowl_xr) // 2
            for x in range(xl, xr + 1):
                # Outer dark copper outline
                if x == xl or x == xr or y == arch_top_y or (y == bowl_bot_y and with_powder):
                    if y == arch_top_y and x <= mid_x:
                        c.px(x, y, brick[0])
                    else:
                        c.px(x, y, brick[0])
                # 3/4 Top copper hood plane (2px thick arch) & rolled side/bottom mouth rims
                elif dy <= 2 or x <= xl + 1 or x >= xr - 1 or (with_powder and y == bowl_bot_y - 1):
                    if dy == 1 and x <= mid_x + 1:
                        c.px(x, y, orange[5])
                    elif x <= mid_x:
                        c.px(x, y, orange[4])
                    elif x < xr - 1:
                        c.px(x, y, orange[3])
                    else:
                        c.px(x, y, orange[2])
                # Deep hollow concave copper mouth facing straight forward
                else:
                    if dy == 3 or x == xl + 2:
                        # Overhang cast shadow inside upper-left of deep scoop bowl
                        c.px(x, y, brick[0])
                    elif x <= mid_x - 1:
                        c.px(x, y, brick[1] if dy <= 5 else brick[2])
                    elif x <= mid_x + 1:
                        c.px(x, y, brick[2] if dy <= 4 else orange[1])
                    else:
                        # Top-left light illuminating inner right concave copper wall
                        c.px(x, y, orange[3] if (x == xr - 2 and dy >= 5) else orange[2])

        # Optional scoopful of fine pale powder resting inside the front scoop's mouth
        if with_powder:
            py = bowl_bot_y - 2
            c.hline(bowl_xl + 4, bowl_xr - 4, py, cream[5])
            c.px((bowl_xl + bowl_xr) // 2 - 1, py, cream[6])
            c.px((bowl_xl + bowl_xr) // 2, py, cream[6])
            c.px(bowl_xl + 3, py, cream[3])
            c.px(bowl_xr - 3, py, cream[4])

    # Draw back-to-front so each smaller scoop nests deeply inside the scoop behind it,
    # while the three paddle handles step cleanly upward behind them (y=7 -> y=4 -> y=1)
    # Scoop 3 (Back / Largest)
    draw_upright_scoop(
        bowl_xl=5, bowl_xr=25, arch_top_y=7, bowl_bot_y=20,
        handle_xl=15, handle_xr=21, handle_top_y=1, with_powder=False
    )
    # Scoop 2 (Middle)
    draw_upright_scoop(
        bowl_xl=6, bowl_xr=23, arch_top_y=10, bowl_bot_y=20,
        handle_xl=13, handle_xr=19, handle_top_y=4, with_powder=False
    )
    # Scoop 1 (Front / Nested foremost with powder visible inside mouth)
    draw_upright_scoop(
        bowl_xl=7, bowl_xr=21, arch_top_y=13, bowl_bot_y=21,
        handle_xl=11, handle_xr=17, handle_top_y=7, with_powder=True
    )

    # 4. Front wooden rim & planked front face of the floor bin (x=3..28, y=21..28)
    # Continuous front rim encloses the bases of all 3 scoops inside the floor bin
    c.px(3, 21, darkwood[0])
    c.hline(4, 18, 21, wood[5])
    c.hline(19, 27, 21, wood[4])
    c.px(28, 21, darkwood[0])

    # Planked wooden front face (y=22..28)
    for y in range(22, 28):
        c.px(3, y, darkwood[0])
        c.px(28, y, darkwood[0])
        for x in range(4, 28):
            if y == 22:
                c.px(x, y, darkwood[2] if x >= 19 else wood[2])
            elif y == 25:
                # Horizontal plank seam
                c.px(x, y, darkwood[1])
            else:
                if x <= 11:
                    col = wood[3] if y <= 24 else wood[2]
                elif x <= 20:
                    col = wood[2] if y <= 24 else darkwood[3]
                else:
                    col = darkwood[3] if y <= 24 else darkwood[2]
                c.px(x, y, col)

    # Subtle wood grain streaks on bin planks
    c.hline(8, 12, 23, wood[4])
    c.hline(15, 18, 24, wood[3])
    c.hline(9, 14, 26, wood[3])
    c.hline(19, 23, 27, darkwood[1])

    # Bottom outline of floor bin
    c.hline(3, 28, 28, darkwood[0])

    # Dark steel corner straps with rivets on front corners of floor bin
    for sx in (4, 26):
        c.rect(sx, 22, sx + 1, 27, steel[0])
        c.vline(sx, 22, 27, steel[2] if sx == 4 else steel[1])
        c.px(sx, 23, steel[4] if sx == 4 else steel[3])
        c.px(sx, 26, steel[4] if sx == 4 else steel[3])

    return c.img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    opaque_count = 0
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid non-binary alpha {a} at ({x}, {y})")
        if a == 255:
            opaque_count += 1
            if (r, g, b) not in ALLOWED_RGBS:
                x = idx % expected_size[0]
                y = idx // expected_size[0]
                raise ValueError(
                    f"{sprite_id}: pixel RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) "
                    f"at ({x}, {y}) is not in the locked palette"
                )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-flattened-potion-flask", (32, 32), draw_flattened_potion_flask()),
        ("fa-ladle-lipped-copper-vat", (48, 32), draw_ladle_lipped_copper_vat()),
        ("fa-nesting-powder-scoops", (32, 32), draw_nesting_powder_scoops()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()