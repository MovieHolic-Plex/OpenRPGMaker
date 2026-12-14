import math
import os
import pathlib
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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def pset(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def pget(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.pset(x, y, color)

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.pset(x, y, color)

    def rect(self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.pset(x, y, color)

    def poly(self, pts: list[tuple[int, int]], fill: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=fill)

    def line(
        self, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]
    ) -> None:
        self.draw.line([(x0, y0), (x1, y1)], fill=color, width=1)


def draw_court_fan_back_settee() -> Image.Image:
    c = PixelCanvas(48, 32)
    G = RAMPS["yellow"]
    B = RAMPS["blue"]
    SH = RAMPS["ink"]

    # 1. Soft opaque contact shadow under legs and frame
    c.hline(6, 41, 28, SH[1])
    c.hline(4, 43, 29, SH[1])
    c.hline(5, 11, 29, SH[0])
    c.hline(36, 42, 29, SH[0])
    c.hline(4, 9, 30, SH[0])
    c.hline(38, 43, 30, SH[0])
    c.hline(10, 37, 30, SH[1])

    # 2. Two gilded fan-shaped backs with a deep central notch (x=23..24 plunges to y=13)
    def paint_fan(cx: float, cy: float, is_right_fan: bool) -> None:
        rx = 9.6
        ry = 12.1
        mask: dict[tuple[int, int], tuple[float, float, float]] = {}

        for y in range(1, 16):
            for x in range(1, 47):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dy > 0.08:
                    continue
                r = math.hypot(dx, dy)
                ang = math.atan2(dy, dx)
                if ang > 0.05 or ang < -math.pi - 0.05:
                    continue
                t = max(0.0, min(math.pi, -(ang)))
                scallop = 0.085 * abs(math.sin(7.0 * t))
                r_max = 1.0 + scallop
                if r <= r_max:
                    mask[(x, y)] = (r, r_max, ang)

        # Base velvet & 3/4 top-rimmed gilded frame
        for (x, y), (r, r_max, ang) in mask.items():
            # Top-left light bias; right fan slightly more shaded
            bias = -0.35 if is_right_fan else 0.0
            rim_depth = r_max - r

            if rim_depth <= 0.23:
                # Gilded outer carved scalloped rim & 3/4 top edge thickness
                if ang < -1.35:
                    col = G[5] if (rim_depth < 0.12 and not is_right_fan) else G[4]
                elif ang < -0.65:
                    col = G[4] if not is_right_fan else G[3]
                else:
                    col = G[3] if rim_depth < 0.11 else G[2]
                c.pset(x, y, col)
            elif rim_depth <= 0.31:
                # Inner molding shadow under gilded overhang
                c.pset(x, y, G[1] if ang < -0.8 else G[2])
            elif r <= 0.28:
                # Gilded sunburst demi-rosette hub at base of fan
                c.pset(x, y, G[4] if (x <= cx) else G[3])
            else:
                # Plush blue velvet fan segments
                light = -math.cos(ang - 0.65) + bias
                if light > 0.45:
                    c.pset(x, y, B[4])
                elif light > -0.05:
                    c.pset(x, y, B[3])
                elif light > -0.55:
                    c.pset(x, y, B[2])
                else:
                    c.pset(x, y, B[1])

        # Radiating gilded fan ribs along scallop cusps + velvet pleat shadows
        icx = int(round(cx))
        icy = int(round(cy))
        for k in range(1, 7):
            rib_ang = -math.pi + k * (math.pi / 7.0)
            for step in range(3, 12):
                px = int(round(cx + math.cos(rib_ang) * rx * (step / 12.0)))
                py = int(round(cy + math.sin(rib_ang) * ry * (step / 12.0)))
                if (px, py) in mask:
                    r_val, r_max_val, _ = mask[(px, py)]
                    if 0.24 < r_val < r_max_val - 0.20:
                        rib_col = G[4] if (k <= 3 and not is_right_fan) else G[3]
                        if k >= 6:
                            rib_col = G[2]
                        c.pset(px, py, rib_col)
                        if (px + 1, py) in mask:
                            r2, rm2, _ = mask[(px + 1, py)]
                            if 0.28 < r2 < rm2 - 0.31:
                                c.pset(px + 1, py, B[1])

        # Gilded hub border & highlight
        c.pset(icx - 1, icy - 1, G[5] if not is_right_fan else G[4])
        c.pset(icx, icy - 1, G[4])
        c.pset(icx + 1, icy - 1, G[2])

        # Crisp material-locked dark gold outline around upper scalloped silhouette
        for (x, y) in list(mask.keys()):
            if y >= 14:
                continue
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny <= 13 and (nx, ny) not in mask:
                    c.pset(x, y, G[0])
                    break

    paint_fan(13.0, 14.0, is_right_fan=False)
    paint_fan(34.0, 14.0, is_right_fan=True)

    # Small gilded clasp at the base of the deep notch (y=13, x=22..25) leaving y=1..12 open
    c.pset(22, 13, G[2])
    c.pset(23, 13, G[0])
    c.pset(24, 13, G[0])
    c.pset(25, 13, G[1])
    c.hline(22, 25, 14, G[3])

    # 3. Single continuous blue velvet seat (top plane y=14..20, front roll y=21..24)
    # Back contact crease where fans meet continuous seat
    c.hline(7, 40, 14, B[0])
    c.hline(7, 25, 15, B[2])
    c.hline(26, 40, 15, B[1])

    # Continuous seat 3/4 top plane (y=16..20)
    for y in range(16, 21):
        for x in range(7, 41):
            if x < 19:
                col = B[4] if y >= 17 else B[3]
            elif x < 32:
                col = B[3]
            else:
                col = B[2] if x > 36 else B[3]
            c.pset(x, y, col)

    # Diamond button-tufting across the continuous cushion
    for bx in (11, 17, 23, 29, 35):
        c.pset(bx, 16, B[1])
        c.pset(bx - 1, 16, B[5] if bx < 26 else B[4])
        c.pset(bx, 17, B[4] if bx < 30 else B[3])
        if bx < 35:
            c.pset(bx + 1, 17, B[2])
            c.pset(bx + 2, 18, B[2])

    for bx in (14, 20, 26, 32):
        c.pset(bx, 19, B[1])
        c.pset(bx - 1, 18, B[5] if bx < 24 else B[4])
        c.pset(bx - 1, 19, B[4])
        c.pset(bx + 1, 19, B[2])

    # Plump front edge roll of the single continuous seat (y=21..24)
    for x in range(7, 41):
        c.pset(x, 21, B[5] if x < 16 else (B[4] if x < 31 else B[3]))
        c.pset(x, 22, B[3] if x < 20 else (B[2] if x < 34 else B[1]))
        c.pset(x, 23, B[1])
        c.pset(x, 24, B[0])

    # Vertical front-pleat indentations matching tufting
    for px in (14, 20, 26, 32):
        c.pset(px, 21, B[2])
        c.pset(px, 22, B[1])

    # 4. Rolled blue velvet side bolsters/armrests (3/4 top planes + gilded front scrolls)
    # Left armrest (x=2..7, y=12..23)
    c.hline(3, 6, 11, B[0])
    for y in range(12, 20):
        c.pset(2, y, B[0])
        c.pset(3, y, B[5] if y < 17 else B[4])
        c.pset(4, y, B[4])
        c.pset(5, y, B[3])
        c.pset(6, y, B[2])
        c.pset(7, y, B[0] if y >= 14 else B[1])

    # Left armrest gilded front scroll (x=2..7, y=19..23)
    c.rect(2, 19, 7, 23, G[0])
    c.rect(3, 20, 6, 22, G[3])
    c.pset(3, 19, G[4])
    c.pset(4, 19, G[5])
    c.pset(5, 19, G[4])
    c.pset(3, 20, G[5])
    c.pset(4, 20, G[4])
    c.pset(4, 21, B[2])
    c.pset(5, 21, G[4])
    c.pset(3, 22, G[4])

    # Right armrest (x=40..45, y=12..23)
    c.hline(41, 44, 11, B[0])
    for y in range(12, 20):
        c.pset(40, y, B[0] if y >= 14 else B[1])
        c.pset(41, y, B[4] if y < 17 else B[3])
        c.pset(42, y, B[3])
        c.pset(43, y, B[2])
        c.pset(44, y, B[1])
        c.pset(45, y, B[0])

    # Right armrest gilded front scroll (x=40..45, y=19..23)
    c.rect(40, 19, 45, 23, G[0])
    c.rect(41, 20, 44, 22, G[2])
    c.pset(41, 19, G[3])
    c.pset(42, 19, G[4])
    c.pset(43, 19, G[3])
    c.pset(41, 20, G[4])
    c.pset(42, 20, G[3])
    c.pset(43, 21, B[1])
    c.pset(42, 21, G[3])

    # 5. Carved gilded apron & cabriole legs (y=24..30)
    c.hline(4, 43, 24, G[0])
    for x in range(5, 43):
        c.pset(x, 24, G[4] if x < 24 else G[3])
        c.pset(x, 25, G[3] if x < 22 else (G[2] if x < 36 else G[1]))
        c.pset(x, 26, G[0])
        if x % 4 == 1 and 8 <= x <= 38:
            c.pset(x, 25, G[5] if x < 24 else G[4])

    # Central carved gilded court medallion on apron (x=21..26, y=24..27)
    c.rect(21, 24, 26, 26, G[3])
    c.hline(22, 25, 27, G[0])
    c.pset(21, 26, G[0])
    c.pset(26, 26, G[0])
    c.pset(22, 24, G[5])
    c.pset(23, 24, G[5])
    c.pset(23, 25, G[4])
    c.pset(24, 25, G[4])
    c.pset(23, 26, G[3])
    c.pset(24, 26, G[2])

    # Recessed back gilded legs
    c.rect(10, 27, 12, 28, G[0])
    c.pset(11, 27, G[2])
    c.rect(35, 27, 37, 28, G[0])
    c.pset(36, 27, G[1])

    # Front-left gilded cabriole leg (x=4..7, y=24..30)
    c.rect(4, 24, 7, 27, G[0])
    c.pset(5, 24, G[5])
    c.pset(6, 24, G[4])
    c.pset(5, 25, G[5])
    c.pset(6, 25, G[3])
    c.pset(5, 26, G[4])
    c.pset(6, 26, G[3])
    c.rect(5, 27, 7, 29, G[0])
    c.pset(6, 27, G[4])
    c.pset(6, 28, G[3])
    c.rect(4, 29, 7, 30, G[0])
    c.pset(5, 29, G[4])
    c.pset(6, 29, G[3])

    # Front-right gilded cabriole leg (x=40..43, y=24..30)
    c.rect(40, 24, 43, 27, G[0])
    c.pset(41, 24, G[3])
    c.pset(42, 24, G[2])
    c.pset(41, 25, G[4])
    c.pset(42, 25, G[2])
    c.pset(41, 26, G[3])
    c.pset(42, 26, G[2])
    c.rect(40, 27, 42, 29, G[0])
    c.pset(41, 27, G[3])
    c.pset(41, 28, G[2])
    c.rect(40, 29, 43, 30, G[0])
    c.pset(41, 29, G[3])
    c.pset(42, 29, G[2])

    return c.img


def draw_royal_glove_cabinet() -> Image.Image:
    c = PixelCanvas(32, 32)
    W = RAMPS["wood"]
    DW = RAMPS["darkwood"]
    Y = RAMPS["yellow"]
    R = RAMPS["maple"]
    WH = RAMPS["white"]
    SH = RAMPS["ink"]

    # Precompute kidney-shaped top bounds [yb, yf] across x=2..29
    kidney_bounds: dict[int, tuple[int, int]] = {}
    for x in range(2, 30):
        u = (x - 15.5) / 13.5
        hc = math.sqrt(max(0.0, 1.0 - u * u))
        yb = int(round(8.2 - 6.2 * hc))
        yf = int(round(8.6 + 7.2 * hc - 5.8 * math.exp(-((u / 0.44) ** 2))))
        kidney_bounds[x] = (yb, yf)

    # 1. Opaque contact shadow under legs
    c.hline(5, 26, 28, SH[1])
    c.hline(3, 28, 29, SH[1])
    c.hline(3, 7, 29, SH[0])
    c.hline(24, 28, 29, SH[0])
    c.hline(3, 6, 30, SH[0])
    c.hline(25, 28, 30, SH[0])
    c.hline(7, 24, 30, SH[1])

    # 2. Recessed back walnut legs & curved lower stretcher rail
    c.rect(8, 20, 10, 27, W[0])
    c.vline(9, 21, 26, DW[4])
    c.rect(21, 20, 23, 27, W[0])
    c.vline(22, 21, 26, DW[3])

    # Curved lower stretcher shelf/rail connecting legs (y=25..27)
    for x in range(5, 27):
        sy = 25 if (9 <= x <= 22) else 26
        c.pset(x, sy - 1, W[0])
        c.pset(x, sy, W[4] if x < 16 else W[3])
        c.pset(x, sy + 1, W[0])

    # 3. Curved walnut cabinet body / side cheeks under the kidney lobes
    for x in range(3, 29):
        _, yf = kidney_bounds[x]
        body_top = yf + 1
        body_bot = yf + 7
        for y in range(body_top, body_bot + 1):
            if x == 3 or x == 28 or y == body_bot:
                c.pset(x, y, W[0])
            else:
                if x < 9:
                    col = W[4] if x in (5, 6) else W[3]
                elif x < 16:
                    col = DW[3]
                elif x < 23:
                    col = DW[2]
                else:
                    col = W[2] if x < 26 else W[1]
                # Recessed shadow directly under tabletop lip
                if y == body_top + 1:
                    col = DW[2] if x < 16 else DW[1]
                c.pset(x, y, col)

    # Decorative carved panel inset on left & right curved cheeks
    c.vline(5, 16, 19, W[5])
    c.vline(7, 16, 19, W[2])
    c.vline(24, 16, 19, W[3])
    c.vline(26, 16, 19, W[1])

    # 4. Front slender walnut cabriole legs with brass sabots
    # Front-left leg (x=3..6, y=20..29)
    c.rect(3, 20, 6, 23, W[0])
    c.pset(4, 20, W[5])
    c.pset(5, 20, W[4])
    c.pset(4, 21, W[5])
    c.pset(5, 21, W[3])
    c.pset(4, 22, W[4])
    c.pset(5, 22, W[3])
    c.rect(3, 23, 5, 29, W[0])
    c.vline(4, 23, 27, W[4])
    c.pset(4, 28, Y[4])
    c.pset(4, 29, Y[0])

    # Front-right leg (x=25..28, y=20..29)
    c.rect(25, 20, 28, 23, W[0])
    c.pset(26, 20, W[3])
    c.pset(27, 20, W[2])
    c.pset(26, 21, W[3])
    c.pset(27, 21, W[2])
    c.pset(26, 22, W[2])
    c.pset(27, 22, W[1])
    c.rect(26, 23, 28, 29, W[0])
    c.vline(27, 23, 27, W[2])
    c.pset(27, 28, Y[3])
    c.pset(27, 29, Y[0])

    # 5. Wide shallow drawer pulled forward (x=7..24, y=11..22)
    # Drawn before the tabletop overhang so its rear corners tuck naturally under the kidney waist
    # Drawer wooden side walls (x=7..8 and x=23..24, y=12..19)
    for y in range(12, 20):
        c.pset(7, y, W[0])
        c.pset(8, y, W[5] if y < 17 else W[4])
        c.pset(23, y, W[3] if y < 17 else W[2])
        c.pset(24, y, W[0])

    # Crimson velvet-lined drawer interior (x=9..22, y=12..19)
    for y in range(12, 20):
        for x in range(9, 23):
            if y <= 13:
                c.pset(x, y, R[0])
            elif x == 9:
                c.pset(x, y, R[1])
            else:
                c.pset(x, y, R[2] if (x + y) % 3 != 0 else R[1])

    # Wide shallow walnut drawer front face (x=7..24, y=20..22 — 3px tall shallow front)
    c.rect(7, 20, 24, 22, W[0])
    for x in range(8, 24):
        c.pset(x, 20, W[5] if x < 17 else W[4])
        c.pset(x, 21, W[3] if x < 17 else W[2])
    # Two small gilded brass drawer pulls
    c.pset(10, 21, Y[5])
    c.pset(11, 21, Y[2])
    c.pset(21, 21, Y[4])
    c.pset(20, 21, Y[2])

    # 6. Kidney-shaped walnut tabletop (3/4 top plane + beveled front thickness)
    top_mask: set[tuple[int, int]] = set()
    for x, (yb, yf) in kidney_bounds.items():
        for y in range(yb, yf + 1):
            top_mask.add((x, y))

    for (x, y) in top_mask:
        yb, yf = kidney_bounds[x]
        # Top-left lit walnut wood surface with horizontal wood grain
        if x < 13:
            base = W[5] if y < yb + 4 else W[4]
        elif x < 22:
            base = W[4]
        else:
            base = W[3] if x < 26 else W[2]

        # Subtle wood grain streaks
        if (y == 4 and 8 <= x <= 17) or (y == 6 and 5 <= x <= 13) or (y == 8 and 4 <= x <= 10):
            base = W[6] if x < 12 else W[5]
        elif (y == 5 and 16 <= x <= 24) or (y == 9 and 22 <= x <= 27):
            base = W[3] if x < 22 else W[2]

        # Delicate inset marquetry highlight following back & lobe curves
        if y == yb + 2 and 6 <= x <= 25:
            base = W[6] if x < 15 else W[5]

        # Front kidney bevel highlight along yf
        if y == yf:
            base = W[6] if x < 14 else (W[5] if x < 23 else W[4])

        c.pset(x, y, base)

    # Crisp dark walnut perimeter outline + 1px front slab edge (yf + 1)
    for (x, y) in top_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1)):
            if (nx, ny) not in top_mask:
                c.pset(x, y, W[0])
                break
    for x, (yb, yf) in kidney_bounds.items():
        c.pset(x, yf + 1, W[0])

    # 7. Pair of long white opera gloves laid across the open drawer (x=8..23, y=14..24)
    glove_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}

    # Glove 1 (back/upper long glove lying across open drawer: cuff at left x=9..11, fingers at right x=20..23)
    # Flared cuff opening
    glove_pixels[(9, 15)] = WH[2]
    glove_pixels[(9, 16)] = WH[1]
    glove_pixels[(10, 15)] = WH[6]
    glove_pixels[(10, 16)] = WH[4]
    glove_pixels[(11, 15)] = WH[6]
    glove_pixels[(11, 16)] = WH[5]
    # Long satin forearm sleeve
    for gx in range(12, 19):
        gy = 15 if gx < 16 else 14
        glove_pixels[(gx, gy)] = WH[6]
        glove_pixels[(gx, gy + 1)] = WH[4] if gx % 3 != 0 else WH[5]
    # Palm, thumb & splayed white fingers on right
    glove_pixels[(19, 13)] = WH[5]  # thumb
    glove_pixels[(20, 13)] = WH[6]  # thumb tip
    glove_pixels[(19, 14)] = WH[6]
    glove_pixels[(19, 15)] = WH[5]
    glove_pixels[(20, 14)] = WH[6]
    glove_pixels[(20, 15)] = WH[4]
    glove_pixels[(21, 14)] = WH[6]  # index/middle finger
    glove_pixels[(22, 14)] = WH[5]
    glove_pixels[(21, 15)] = WH[3]  # finger crease
    glove_pixels[(21, 16)] = WH[5]  # ring/pinky finger
    glove_pixels[(22, 16)] = WH[4]

    # Auto-outline Glove 1 in white[0]
    for (gx, gy) in list(glove_pixels.keys()):
        for nx, ny in ((gx - 1, gy), (gx + 1, gy), (gx, gy - 1), (gx, gy + 1)):
            if (nx, ny) not in glove_pixels:
                # Avoid encroaching onto tabletop edge (yf+1)
                _, yf = kidney_bounds.get(nx, (0, 0))
                if ny > yf + 1:
                    c.pset(nx, ny, WH[0])
    for (gx, gy), col in glove_pixels.items():
        c.pset(gx, gy, col)

    # Glove 2 (front/lower long glove angled forward & draping over the shallow drawer front lip)
    glove2_pixels: dict[tuple[int, int], tuple[int, int, int, int]] = {}
    # Flared cuff at left (x=8..10, y=18..19)
    glove2_pixels[(8, 18)] = WH[2]
    glove2_pixels[(8, 19)] = WH[1]
    glove2_pixels[(9, 18)] = WH[6]
    glove2_pixels[(9, 19)] = WH[4]
    glove2_pixels[(10, 18)] = WH[6]
    glove2_pixels[(10, 19)] = WH[5]
    # Long forearm angling across drawer lip (x=11..17)
    for gx in range(11, 17):
        gy = 18 if gx < 15 else 19
        glove2_pixels[(gx, gy)] = WH[6]
        glove2_pixels[(gx, gy + 1)] = WH[4]
    # Wrist & hand draping down over walnut drawer front (x=17..20, y=20..23)
    glove2_pixels[(17, 19)] = WH[6]
    glove2_pixels[(17, 20)] = WH[5]
    glove2_pixels[(18, 20)] = WH[6]
    glove2_pixels[(18, 21)] = WH[5]
    glove2_pixels[(19, 20)] = WH[5]  # thumb draping right
    glove2_pixels[(20, 21)] = WH[6]
    glove2_pixels[(18, 22)] = WH[5]  # draped fingers
    glove2_pixels[(18, 23)] = WH[4]
    glove2_pixels[(19, 22)] = WH[6]
    glove2_pixels[(20, 23)] = WH[5]

    # Outline Glove 2 cleanly in white[0] so both gloves stay distinctly separated
    for (gx, gy) in list(glove2_pixels.keys()):
        for nx, ny in ((gx - 1, gy), (gx + 1, gy), (gx, gy - 1), (gx, gy + 1)):
            if (nx, ny) not in glove2_pixels:
                c.pset(nx, ny, WH[0])
    for (gx, gy), col in glove2_pixels.items():
        c.pset(gx, gy, col)

    return c.img


def draw_page_statue_cushion() -> Image.Image:
    c = PixelCanvas(32, 48)
    L = RAMPS["concrete"]
    C = RAMPS["cream"]
    SH = RAMPS["ink"]

    # 1. Soft opaque contact shadow under statue pedestal
    c.hline(6, 25, 44, SH[1])
    c.hline(4, 27, 45, SH[0])
    c.hline(6, 25, 46, SH[1])

    # 2. Carved square limestone pedestal / plinth (3/4 top plane y=36..39, molded front y=40..45)
    # Plinth top plane
    c.hline(7, 24, 36, L[0])
    for y in range(37, 40):
        c.pset(6, y, L[0])
        c.pset(25, y, L[0])
        for x in range(7, 25):
            if x < 16:
                c.pset(x, y, L[5] if y == 37 else L[4])
            else:
                c.pset(x, y, L[4] if y == 37 else L[3])

    # Cast shadow of feet across plinth top
    c.hline(11, 21, 38, L[2])
    c.hline(10, 21, 39, L[2])

    # Molded front face of plinth
    c.pset(6, 40, L[0])
    c.pset(25, 40, L[0])
    c.hline(7, 16, 40, L[6])
    c.hline(17, 24, 40, L[4])

    for y in range(41, 43):
        c.pset(6, y, L[0])
        c.pset(25, y, L[0])
        for x in range(7, 25):
            c.pset(x, y, L[4] if x < 15 else (L[3] if x < 21 else L[2]))
    # Recessed carved panel on plinth front
    c.hline(9, 22, 41, L[2])
    c.hline(9, 16, 42, L[5])
    c.hline(17, 22, 42, L[3])

    # Stepped wider base molding (x=5..26, y=43..45)
    c.pset(5, 43, L[0])
    c.pset(26, 43, L[0])
    c.hline(6, 16, 43, L[5])
    c.hline(17, 25, 43, L[4])
    c.pset(5, 44, L[0])
    c.pset(26, 44, L[0])
    c.hline(6, 15, 44, L[4])
    c.hline(16, 22, 44, L[3])
    c.hline(23, 25, 44, L[2])
    c.hline(5, 26, 45, L[0])

    # 3. Limestone page's legs in fitted hose & carved shoes (y=30..39)
    # Left leg (x=11..14) & right leg (x=17..20) with 2px gap x=15..16 showing short tunic silhouette
    for y in range(30, 38):
        # Left leg
        c.pset(11, y, L[0])
        c.pset(12, y, L[2] if y == 31 else L[6])
        c.pset(13, y, L[2] if y == 31 else L[4])
        c.pset(14, y, L[0])
        # Right leg
        c.pset(17, y, L[0])
        c.pset(18, y, L[1] if y == 31 else L[4])
        c.pset(19, y, L[1] if y == 31 else L[2])
        c.pset(20, y, L[0])

    # Knee sculpting highlight
    c.pset(12, 33, L[6])
    c.pset(13, 33, L[5])
    c.pset(18, 33, L[5])

    # Carved shoes resting on plinth top plane (y=37..39)
    c.rect(10, 37, 14, 39, L[0])
    c.pset(11, 37, L[5])
    c.pset(12, 37, L[6])
    c.pset(13, 37, L[4])
    c.pset(11, 38, L[6])
    c.pset(12, 38, L[5])
    c.pset(13, 38, L[3])

    c.rect(17, 37, 21, 39, L[0])
    c.pset(18, 37, L[4])
    c.pset(19, 37, L[3])
    c.pset(18, 38, L[5])
    c.pset(19, 38, L[4])
    c.pset(20, 38, L[2])

    # 4. Short pleated court tunic skirt (y=24..30, x=9..22)
    for y in range(24, 31):
        xL = 10 if y < 26 else 9
        xR = 21 if y < 26 else 22
        c.pset(xL, y, L[0])
        c.pset(xR, y, L[0])
        for x in range(xL + 1, xR):
            if y == 30:
                c.pset(x, y, L[0])
            elif y <= 25:
                # Deep shadow cast underneath the large cushion
                c.pset(x, y, L[1] if x > 14 else L[2])
            elif y == 29:
                # Carved tunic border trim
                c.pset(x, y, L[5] if x < 16 else L[4])
            else:
                # Vertical carved stone tunic pleats
                if x in (11, 14):
                    c.pset(x, y, L[6] if x == 11 else L[5])
                elif x in (12, 15, 18):
                    c.pset(x, y, L[2])
                elif x in (17, 19):
                    c.pset(x, y, L[4] if x == 17 else L[3])
                else:
                    c.pset(x, y, L[3] if x < 17 else L[2])

    # 5. Page's head (3/4 crown + pageboy bob + serene carved face), shoulders & elbows (y=1..19)
    # Crown of head & pageboy bob hair (y=1..10, x=11..20)
    c.hline(13, 18, 1, L[0])
    c.pset(12, 2, L[0])
    c.pset(19, 2, L[0])
    c.hline(13, 16, 2, L[6])
    c.hline(17, 18, 2, L[4])

    for y in range(3, 6):
        c.pset(11, y, L[0])
        c.pset(20, y, L[0])
        for x in range(12, 20):
            if y == 3:
                c.pset(x, y, L[6] if x < 16 else (L[5] if x < 18 else L[4]))
            elif y == 4:
                c.pset(x, y, L[5] if x < 16 else (L[4] if x < 18 else L[3]))
            else:
                # Straight carved pageboy bangs at y=5
                c.pset(x, y, L[4] if x < 16 else L[3])
    # Subtle carved center hair part on crown
    c.pset(15, 2, L[4])
    c.pset(15, 3, L[4])

    # Side hair locks & carved limestone face (y=6..10)
    for y in range(6, 10):
        c.pset(11, y, L[0])
        c.pset(12, y, L[4] if y < 8 else L[3])  # left bob lock
        c.pset(19, y, L[2])  # right bob lock
        c.pset(20, y, L[0])
        for x in range(13, 19):
            c.pset(x, y, L[5] if x < 16 else L[4])

    # Serene carved facial relief (brow shadow, blind stone eye hollows, nose bridge, chin)
    c.hline(13, 18, 6, L[3])
    c.pset(14, 7, L[2])  # left carved eye socket
    c.pset(17, 7, L[2])  # right carved eye socket
    c.pset(15, 7, L[5])
    c.pset(15, 8, L[6])  # lit nose bridge
    c.pset(16, 8, L[3])  # nose shade
    c.pset(13, 8, L[6])  # lit left cheek
    c.pset(15, 9, L[3])  # subtle carved mouth line
    c.pset(16, 9, L[3])
    c.pset(12, 10, L[0])
    c.pset(19, 10, L[0])
    c.hline(13, 16, 10, L[4])
    c.hline(17, 18, 10, L[3])

    # Neck & round page collar / shoulders (y=11..13, x=8..23)
    c.hline(10, 21, 11, L[0])
    c.hline(13, 18, 11, L[2])  # chin cast shadow
    c.pset(8, 12, L[0])
    c.pset(9, 12, L[0])
    c.hline(10, 15, 12, L[6])  # lit left shoulder & collar top plane
    c.hline(16, 21, 12, L[4])  # right shoulder & collar top plane
    c.pset(22, 12, L[0])
    c.pset(23, 12, L[0])

    # Upper arms & bent elbows (outermost elbow bounds strictly at x=6 and x=25, y=14..19)
    # Left shoulder/elbow (x=6..8, y=13..19)
    c.pset(7, 13, L[0])
    c.pset(8, 13, L[5])
    c.pset(9, 13, L[5])
    for y in range(14, 19):
        c.pset(6, y, L[0])
        c.pset(7, y, L[6] if y < 17 else L[5])
        c.pset(8, y, L[4])
    c.pset(6, 19, L[0])
    c.pset(7, 19, L[0])

    # Right shoulder/elbow (x=23..25, y=13..19)
    c.pset(22, 13, L[3])
    c.pset(23, 13, L[3])
    c.pset(24, 13, L[0])
    for y in range(14, 19):
        c.pset(23, y, L[3])
        c.pset(24, y, L[3] if y < 17 else L[2])
        c.pset(25, y, L[0])
    c.pset(24, 19, L[0])
    c.pset(25, 19, L[0])

    # 6. Large square carved cushion at chest height (x=7..24, y=13..23) in warm limestone (cream ramp)
    # Subtle waist pinch at y=16..18 (x=8..23) so elbows (x=6..7 and x=24..25) visibly cradle the sides
    cushion_mask: set[tuple[int, int]] = set()
    for y in range(13, 24):
        if y in (13, 23):
            x0, x1 = 8, 23
        elif y in (16, 17, 18):
            x0, x1 = 8, 23
        else:
            x0, x1 = 7, 24
        for x in range(x0, x1 + 1):
            cushion_mask.add((x, y))

    for (x, y) in cushion_mask:
        if y <= 19:
            # 3/4 square top plane of cushion
            if x < 16 and y < 17:
                col = C[6] if (x + y < 28) else C[5]
            elif x < 19:
                col = C[5] if y < 18 else C[4]
            else:
                col = C[4] if y < 17 else C[3]
            c.pset(x, y, col)
        elif y == 20:
            # Carved corded seam piping along front edge of square cushion
            c.pset(x, y, C[6] if x < 17 else C[5])
        else:
            # Plump front face of cushion (y=21..22)
            c.pset(x, y, C[3] if x < 16 else C[2])

    # Central sunken pillow crease on top plane (x=13..18, y=16..17) for plump carved volume
    c.hline(13, 17, 16, C[3])
    c.pset(18, 16, C[4])
    c.hline(14, 18, 17, C[5])
    c.pset(15, 17, C[6])
    c.pset(16, 17, C[6])

    # Material-locked outline around cushion
    for (x, y) in cushion_mask:
        for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
            if (nx, ny) not in cushion_mask:
                c.pset(x, y, C[0])
                break

    # 7. Four carved tassels projecting horizontally BEYOND the figure's elbows (x=6 and x=25)
    # Back-left tassel projecting from (7, 14) out to x=2..6, y=11..14 (4px beyond left elbow at x=6)
    bl_tassel = {
        (6, 13): C[5], (6, 14): C[3],  # carved knot
        (5, 12): C[6], (5, 13): C[5], (5, 14): C[3],
        (4, 11): C[6], (4, 12): C[5], (4, 13): C[4], (4, 14): C[3],
        (3, 11): C[5], (3, 12): C[6], (3, 13): C[3], (3, 14): C[4],
        (2, 12): C[5], (2, 13): C[4],
    }

    # Back-right tassel projecting from (24, 14) out to x=25..29, y=11..14 (4px beyond right elbow at x=25)
    br_tassel = {
        (25, 13): C[4], (25, 14): C[2],  # carved knot
        (26, 12): C[5], (26, 13): C[4], (26, 14): C[2],
        (27, 11): C[5], (27, 12): C[4], (27, 13): C[3], (27, 14): C[2],
        (28, 11): C[4], (28, 12): C[5], (28, 13): C[2], (28, 14): C[3],
        (29, 12): C[4], (29, 13): C[3],
    }

    # Front-left tassel projecting from (7, 21) out to x=1..6, y=20..24 (5px beyond left elbow at x=6)
    fl_tassel = {
        (6, 20): C[6], (6, 21): C[4],  # carved knot
        (5, 20): C[6], (5, 21): C[5], (5, 22): C[3],
        (4, 20): C[5], (4, 21): C[6], (4, 22): C[4], (4, 23): C[3],
        (3, 21): C[6], (3, 22): C[4], (3, 23): C[5], (3, 24): C[3],
        (2, 21): C[5], (2, 22): C[6], (2, 23): C[3], (2, 24): C[4],
        (1, 22): C[5], (1, 23): C[3],
    }

    # Front-right tassel projecting from (24, 21) out to x=25..30, y=20..24 (5px beyond right elbow at x=25)
    fr_tassel = {
        (25, 20): C[5], (25, 21): C[3],  # carved knot
        (26, 20): C[5], (26, 21): C[4], (26, 22): C[2],
        (27, 20): C[4], (27, 21): C[5], (27, 22): C[3], (27, 23): C[2],
        (28, 21): C[5], (28, 22): C[3], (28, 23): C[4], (28, 24): C[2],
        (29, 21): C[4], (29, 22): C[5], (29, 23): C[2], (29, 24): C[3],
        (30, 22): C[4], (30, 23): C[2],
    }

    for tassel in (bl_tassel, br_tassel, fl_tassel, fr_tassel):
        for (tx, ty) in tassel:
            for nx, ny in ((tx - 1, ty), (tx + 1, ty), (tx, ty - 1), (tx, ty + 1)):
                if (nx, ny) not in tassel and (nx, ny) not in cushion_mask:
                    # Keep transparent separation notch at y=15..19 outside elbows!
                    if not (16 <= ny <= 18 and (nx <= 5 or nx >= 26)):
                        c.pset(nx, ny, C[0])
        for (tx, ty), col in tassel.items():
            c.pset(tx, ty, col)

    # Ensure the gap outside elbows (x=1..5 and x=26..30, y=16..18) stays clean and open
    # while closing each tassel's own top/bottom border cleanly
    for tx in range(2, 6):
        if c.pget(tx, 14)[3] == 255 and c.pget(tx, 15)[3] == 0:
            c.pset(tx, 15, C[0])
    for tx in range(26, 30):
        if c.pget(tx, 14)[3] == 255 and c.pget(tx, 15)[3] == 0:
            c.pset(tx, 15, C[0])
    for tx in range(1, 6):
        if c.pget(tx, 21)[3] == 255 and c.pget(tx, 20)[3] == 0:
            c.pset(tx, 20, C[0])
    for tx in range(26, 31):
        if c.pget(tx, 21)[3] == 255 and c.pget(tx, 20)[3] == 0:
            c.pset(tx, 20, C[0])

    # 8. Carved limestone hands curling under front of cushion to support it (y=22..24)
    # Left supporting hand (x=9..12, y=22..24)
    c.rect(9, 22, 12, 24, L[0])
    c.pset(10, 23, L[6])
    c.pset(11, 23, L[5])

    # Right supporting hand (x=19..22, y=22..24)
    c.rect(19, 22, 22, 24, L[0])
    c.pset(20, 23, L[4])
    c.pset(21, 23, L[3])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-fan-back-settee", (48, 32), draw_court_fan_back_settee()),
        ("fa-royal-glove-cabinet", (32, 32), draw_royal_glove_cabinet()),
        ("fa-page-statue-cushion", (32, 48), draw_page_statue_cushion()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()