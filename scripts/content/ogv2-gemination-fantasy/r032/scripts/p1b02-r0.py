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


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[int(x), int(y)] = color

    def get_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[int(x), int(y)]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(int(x1), int(x2) + 1):
            self.set_px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(int(y1), int(y2) + 1):
            self.set_px(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([int(x1), int(y1), int(x2), int(y2)], fill=color)

    def poly(self, pts, color):
        self.draw.polygon([(int(x), int(y)) for x, y in pts], fill=color)

    def line(self, x0, y0, x1, y1, color):
        x0, y0, x1, y1 = int(x0), int(y0), int(x1), int(y1)
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set_px(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def tilted_ellipse_dist(x, y, cx, cy, rx, ry, angle_rad):
    dx = x - cx
    dy = y - cy
    ca = math.cos(angle_rad)
    sa = math.sin(angle_rad)
    ux = dx * ca + dy * sa
    uy = -dx * sa + dy * ca
    return (ux / rx) ** 2 + (uy / ry) ** 2


def draw_collapsed_bucket():
    """fa-camp-collapsed-bucket: 32x16 px.
    A mustard canvas bucket sags into three broad folds beneath a tilted oval rim,
    with its leather handle lying forward on the ground.
    """
    c = PixelCanvas(32, 16)
    Y = PAL["yellow"]
    W = PAL["wood"]
    S = PAL["steel"]
    INK = PAL["ink"]
    SOIL = PAL["soil"]

    # 1. Soft opaque contact shadow under the wide base fold and forward leather handle
    c.hline(5, 26, 12, INK[0])
    c.hline(4, 27, 13, INK[0])
    c.set_px(3, 13, INK[1])
    c.set_px(28, 13, INK[1])
    c.hline(6, 25, 14, INK[0])
    c.set_px(4, 14, INK[1])
    c.set_px(5, 14, INK[1])
    c.set_px(26, 14, INK[1])
    c.set_px(27, 14, INK[1])
    c.hline(10, 21, 15, INK[0])
    c.set_px(8, 15, INK[1])
    c.set_px(9, 15, INK[1])
    c.set_px(22, 15, INK[1])
    c.set_px(23, 15, INK[1])

    # 2. Three broad sagging folds of mustard canvas
    # Bottom fold (Fold 3 - widest base fold resting on ground, x=4..27, y=9..12/13)
    for x in range(4, 28):
        sag = 1 if 8 <= x <= 23 else 0
        y_top = 9 if x < 17 else 10
        y_bot = 12 + sag
        if x in (4, 27):
            y_top = 10
            y_bot = 11
            for yy in range(y_top, y_bot + 1):
                c.set_px(x, yy, Y[0])
            continue
        c.set_px(x, y_bot, Y[0])
        for yy in range(y_top, y_bot):
            is_upper = (yy == y_top)
            if x <= 11:
                col = Y[4] if is_upper else Y[3]
            elif x <= 17:
                col = Y[3] if is_upper else Y[2]
            elif x <= 22:
                col = Y[2] if is_upper else Y[1]
            else:
                col = Y[1]
            c.set_px(x, yy, col)
    # Soft specular crest on left-front of Fold 3
    c.set_px(8, 10, Y[4])
    c.set_px(9, 10, Y[4])
    c.set_px(10, 10, Y[4])

    # Deep crease line separating Fold 2 and Fold 3
    for x in range(5, 27):
        yc = 9 + (1 if 11 <= x <= 21 else 0)
        if x <= 13:
            c.set_px(x, yc, Y[1])
        else:
            c.set_px(x, yc, Y[0])
    c.set_px(10, 8, Y[1])
    c.set_px(20, 9, Y[1])

    # Middle fold (Fold 2 - broad accordion swell, x=5..26, y=6..9)
    for x in range(5, 27):
        yc = 9 + (1 if 11 <= x <= 21 else 0)
        y_top = 6 if x < 15 else 7
        if x in (5, 26):
            c.set_px(x, 7, Y[0])
            c.set_px(x, 8, Y[0])
            continue
        for yy in range(y_top, yc):
            is_upper = (yy == y_top)
            if x <= 11:
                col = Y[4] if is_upper else Y[3]
            elif x <= 17:
                col = Y[3] if is_upper else Y[2]
            elif x <= 22:
                col = Y[2] if is_upper else Y[1]
            else:
                col = Y[1]
            c.set_px(x, yy, col)
    # Bright sun highlight on Fold 2 left swell
    c.set_px(8, 7, Y[5])
    c.set_px(9, 7, Y[5])
    c.set_px(10, 7, Y[4])

    # Crease line separating Fold 1 and Fold 2
    for x in range(6, 26):
        yc1 = 6 + (1 if 12 <= x <= 23 else 0)
        if x <= 14:
            c.set_px(x, yc1, Y[1])
        else:
            c.set_px(x, yc1, Y[0])
    c.set_px(12, 5, Y[1])

    # Upper fold (Fold 1 - tucked directly beneath the tilted rim, x=6..25, y=4..6/7)
    for x in range(6, 26):
        yc1 = 6 + (1 if 12 <= x <= 23 else 0)
        y_top = 4 if x < 15 else 5
        if x in (6, 25):
            for yy in range(y_top, yc1 + 1):
                c.set_px(x, yy, Y[0])
            continue
        for yy in range(y_top, yc1):
            if x <= 12:
                col = Y[4] if yy == y_top + 1 else Y[3]
            elif x <= 18:
                col = Y[3] if yy == y_top else Y[2]
            else:
                col = Y[1]
            c.set_px(x, yy, col)

    # 3. Tilted oval rim at the top (tilted slightly down-right in 3/4 view)
    cx, cy = 15.2, 3.2
    rx_out, ry_out = 9.0, 2.35
    rx_in, ry_in = 6.9, 1.3
    tilt = 0.12

    for y in range(0, 8):
        for x in range(5, 26):
            d_out = tilted_ellipse_dist(x, y, cx, cy, rx_out, ry_out, tilt)
            d_in = tilted_ellipse_dist(x, y, cx, cy, rx_in, ry_in, tilt)
            if d_in <= 1.0:
                # Open hollow interior of collapsed canvas bucket
                if x < 15 or y <= 2:
                    c.set_px(x, y, SOIL[0] if x < 11 else Y[0])
                elif x < 20:
                    c.set_px(x, y, Y[1])
                else:
                    c.set_px(x, y, Y[2] if y == 4 else Y[1])
            elif d_out <= 1.0:
                # Rolled mustard canvas rim collar
                # Check if outer boundary pixel
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if tilted_ellipse_dist(nx, ny, cx, cy, rx_out, ry_out, tilt) > 1.0:
                        is_edge = True
                        break
                # Local y relative to tilted centerline
                y_mid = cy + math.tan(tilt) * (x - cx)
                if is_edge and y < y_mid + 0.6:
                    c.set_px(x, y, Y[0])
                elif is_edge and y >= y_mid + 0.6:
                    # Underside crease of rolled front lip overhanging Fold 1
                    c.set_px(x, y, Y[1] if x <= 13 else Y[0])
                else:
                    # Lit rolled rim body
                    if y >= y_mid:
                        if x <= 11:
                            c.set_px(x, y, Y[5])
                        elif x <= 16:
                            c.set_px(x, y, Y[4])
                        elif x <= 20:
                            c.set_px(x, y, Y[3])
                        else:
                            c.set_px(x, y, Y[2])
                    else:
                        if x <= 13:
                            c.set_px(x, y, Y[3])
                        elif x <= 19:
                            c.set_px(x, y, Y[2])
                        else:
                            c.set_px(x, y, Y[1])

    # Crisp rim highlights so the tilted oval reads cleanly at 1x
    c.set_px(9, 4, Y[5])
    c.set_px(10, 4, Y[5])
    c.set_px(11, 4, Y[5])
    c.set_px(12, 4, Y[4])
    c.set_px(13, 5, Y[4])
    c.set_px(14, 5, Y[4])
    c.set_px(15, 5, Y[3])

    # 4. Metal side grommet lugs & Leather handle lying forward on the ground
    # Left steel lug
    c.set_px(5, 3, S[0])
    c.set_px(6, 3, S[5])
    c.set_px(5, 4, S[0])
    c.set_px(6, 4, S[3])
    # Right steel lug
    c.set_px(24, 4, S[4])
    c.set_px(25, 4, S[0])
    c.set_px(24, 5, S[2])
    c.set_px(25, 5, S[0])

    # Leather strap sweeping out from lugs and lying flat forward across the ground
    strap_left = [(5, 5), (4, 6), (3, 7), (3, 8), (2, 9), (2, 10), (3, 11), (4, 12)]
    strap_right = [(25, 6), (26, 7), (27, 8), (28, 9), (29, 10), (29, 11), (28, 12), (27, 12)]

    for sx, sy in strap_left:
        c.set_px(sx - 1 if sx > 2 else sx, sy, W[0])
        c.set_px(sx, sy, W[5] if sy <= 9 else W[6])
        c.set_px(sx + 1, sy, W[3] if sy <= 9 else W[4])
        if sx == 2:
            c.set_px(1, sy, W[0])

    for sx, sy in strap_right:
        c.set_px(sx - 1, sy, W[2])
        c.set_px(sx, sy, W[3] if sy <= 9 else W[2])
        if sx < 30:
            c.set_px(sx + 1, sy, W[0])

    # Front ground span of leather strap (x=4..27, lying across y=12..14)
    for x in range(4, 28):
        if x in (4, 5):
            yf = 12
        elif x in (6, 7, 8):
            yf = 13
        elif x <= 22:
            yf = 13
        elif x in (23, 24, 25):
            yf = 13
        else:
            yf = 12

        # Dark leather outline separating strap from bucket base and ground
        if 8 <= x <= 23:
            c.set_px(x, yf - 1, W[0])
            c.set_px(x, yf + 2, W[0])
            top_col = W[6] if x <= 13 else (W[5] if x <= 18 else W[4])
            bot_col = W[4] if x <= 14 else (W[3] if x <= 19 else W[2])
            c.set_px(x, yf, top_col)
            c.set_px(x, yf + 1, bot_col)
        else:
            c.set_px(x, yf - 1, W[1])
            c.set_px(x, yf, W[5] if x < 16 else W[3])
            c.set_px(x, yf + 1, W[0])

    return c.img


def draw_oval_endgrain(c, cx, cy, rx, ry, wood_ramp, cedar_ramp):
    for y in range(int(cy - ry - 1), int(cy + ry + 2)):
        for x in range(int(cx - rx - 1), int(cx + rx + 2)):
            d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
            if d <= 1.0:
                edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - cx) / rx) ** 2 + ((ny - cy) / ry) ** 2 > 1.0:
                        edge = True
                        break
                if edge:
                    c.set_px(x, y, wood_ramp[0])
                elif d < 0.25:
                    c.set_px(x, y, cedar_ramp[3])
                elif x <= cx:
                    c.set_px(x, y, cedar_ramp[5])
                else:
                    c.set_px(x, y, cedar_ramp[4])


def draw_cookpot_swing():
    """fa-camp-cookpot-swing: 48x48 px.
    A forked oak stake supports one crooked horizontal arm, with a squat copper pot
    suspended at the far tip and clear space beneath it.
    """
    c = PixelCanvas(48, 48)
    W = PAL["wood"]
    CD = PAL["cedar"]
    ST = PAL["stone"]
    SL = PAL["soil"]
    SR = PAL["straw"]
    S = PAL["steel"]
    OR = PAL["orange"]
    BR = PAL["brick"]
    INK = PAL["ink"]

    # 1. Ground contact shadows (under stake base on left, and subtle drop shadow on ground plane
    # far below the suspended pot while preserving 9+ px of clear space beneath the pot)
    for y in range(41, 46):
        for x in range(4, 21):
            d = ((x - 12.0) / 8.0) ** 2 + ((y - 43.2) / 2.3) ** 2
            if d <= 1.0:
                c.set_px(x, y, INK[0] if d < 0.72 else SL[0])

    # Small ground-plane reference shadow directly beneath the suspended pot (pot ends at y=34;
    # y=35..43 is completely clear transparent space beneath it)
    c.hline(30, 37, 44, INK[0])
    c.hline(31, 36, 45, INK[1])
    c.set_px(29, 44, INK[1])
    c.set_px(38, 44, INK[1])

    # Packed soil collar and wedging stones at stake base (3/4 ground anchor)
    for y in range(39, 44):
        for x in range(6, 19):
            d = ((x - 12.0) / 6.2) ** 2 + ((y - 41.5) / 2.1) ** 2
            if d <= 1.0:
                if y == 43 or x in (6, 18):
                    c.set_px(x, y, SL[0])
                elif x < 12:
                    c.set_px(x, y, SL[3] if y <= 40 else SL[2])
                else:
                    c.set_px(x, y, SL[2] if y <= 40 else SL[1])

    # Left wedging stone (x=6..10, y=40..43)
    stone_l = [(7, 40), (8, 40), (9, 40), (6, 41), (7, 41), (8, 41), (9, 41), (10, 41),
               (6, 42), (7, 42), (8, 42), (9, 42), (10, 42), (7, 43), (8, 43), (9, 43)]
    for sx, sy in stone_l:
        if sy == 43 or sx == 6 or (sy == 40) or sx == 10:
            c.set_px(sx, sy, ST[0] if sy >= 42 or sx == 10 else ST[1])
        elif sy == 41 and sx <= 8:
            c.set_px(sx, sy, ST[5])
        else:
            c.set_px(sx, sy, ST[3] if sx <= 8 else ST[2])

    # 2. Forked Oak Stake: sturdy vertical shaft + back-left fork prong
    for y in range(16, 42):
        # Slight organic curve in the oak stake
        shift = 0 if y < 28 else (1 if y > 35 else 0)
        x0 = 9 - (1 if y >= 39 else 0) + (0 if y < 32 else 0)
        x1 = 14 + (1 if y >= 38 else 0) + shift
        for x in range(x0, x1 + 1):
            if x == x0 or x == x1 or y == 41:
                c.set_px(x, y, W[0])
            elif x == x0 + 1:
                c.set_px(x, y, W[6] if (y % 7 in (1, 2)) else W[5])
            elif x == x0 + 2:
                c.set_px(x, y, W[4] if (y % 5 != 0) else W[3])
            elif x == x0 + 3:
                c.set_px(x, y, W[3] if (y % 6 != 2) else W[2])
            else:
                c.set_px(x, y, W[1])

    # Fork crotch flare (y=14..17)
    for y in range(14, 18):
        x0 = 7 + (y - 14) // 2
        x1 = 16 - (y - 14) // 2
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c.set_px(x, y, W[0])
            elif x <= 10:
                c.set_px(x, y, W[5])
            elif x <= 13:
                c.set_px(x, y, W[3])
            else:
                c.set_px(x, y, W[2])

    # Back-left prong rising behind the horizontal arm (y=5..14)
    for y in range(5, 15):
        t = (14 - y) / 9.0
        cx_p = 9.5 - 2.0 * t
        x0 = int(round(cx_p - 2))
        x1 = int(round(cx_p + 2))
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c.set_px(x, y, W[0])
            elif x == x0 + 1:
                c.set_px(x, y, W[5])
            elif x == x0 + 2:
                c.set_px(x, y, W[4])
            else:
                c.set_px(x, y, W[2])
    # Top 3/4 oval cut wood plane of back-left prong
    draw_oval_endgrain(c, 7.5, 5.2, 2.3, 1.4, W, CD)

    # 3. Crooked Horizontal Oak Arm resting inside the Y-fork (x=3..40)
    def arm_center_y(x):
        if x <= 8:
            return 12.6 - 0.15 * (x - 3)
        elif x <= 15:
            return 11.8 + 0.05 * (x - 8)
        elif x <= 24:
            # Crooked upward bow
            t = (x - 15) / 9.0
            return 12.1 - 2.8 * math.sin(t * math.pi * 0.55)
        elif x <= 33:
            # Crooked downward bend
            t = (x - 24) / 9.0
            return 9.4 + 3.4 * t
        else:
            # Notched far tip curling slightly up
            t = (x - 33) / 7.0
            return 12.8 - 1.1 * t

    for x in range(3, 41):
        cy_a = arm_center_y(x)
        half_h = 2.4 if x < 35 else 2.0
        # Notch carved at x=34..35 for the pot hook
        notch = 1 if x in (34, 35) else 0
        y_top = int(round(cy_a - half_h)) + notch
        y_bot = int(round(cy_a + half_h))
        for y in range(y_top, y_bot + 1):
            if y == y_top or y == y_bot:
                c.set_px(x, y, W[0])
            elif y == y_top + 1:
                # Clearly visible sunlit top plane of the horizontal oak arm
                if 26 <= x <= 33:
                    c.set_px(x, y, W[5])
                else:
                    c.set_px(x, y, W[6] if x % 6 != 0 else W[5])
            elif y == y_top + 2:
                c.set_px(x, y, W[4] if (x + y) % 5 != 0 else W[3])
            elif y == y_bot - 1:
                c.set_px(x, y, W[1] if x > 14 else W[2])
            else:
                c.set_px(x, y, W[3])

    # Small gnarly branch knot on the crooked elbow (x=22..24, y=6..8)
    c.set_px(22, 7, W[0])
    c.set_px(23, 6, W[0])
    c.set_px(24, 7, W[0])
    c.set_px(23, 7, CD[4])
    c.set_px(23, 8, W[5])

    # 3/4 oval cut end-grain on butt end (left) and far tip (right)
    draw_oval_endgrain(c, 3.3, 12.5, 1.6, 2.2, W, CD)
    draw_oval_endgrain(c, 40.0, 11.7, 1.3, 1.8, W, CD)

    # 4. Front-right fork prong overlapping IN FRONT of the arm + rope lashing
    for y in range(8, 17):
        t = (16 - y) / 8.0
        cx_p = 13.0 + 2.0 * t
        x0 = int(round(cx_p - 2))
        x1 = int(round(cx_p + 2))
        for x in range(x0, x1 + 1):
            if x in (x0, x1):
                c.set_px(x, y, W[0])
            elif x == x0 + 1:
                c.set_px(x, y, W[6] if y <= 11 else W[5])
            elif x == x0 + 2:
                c.set_px(x, y, W[4])
            else:
                c.set_px(x, y, W[2])
    draw_oval_endgrain(c, 15.0, 8.0, 2.3, 1.4, W, CD)

    # Diagonal cord lashing binding the arm into the oak fork (x=9..14, y=11..16)
    lash_pixels = [
        (9, 11, SR[0]), (10, 11, SR[4]), (11, 12, SR[4]), (12, 13, SR[3]), (13, 14, SR[2]),
        (9, 12, SR[4]), (10, 12, SR[3]), (11, 13, SR[3]), (12, 14, SR[2]), (13, 15, SR[1]),
        (10, 13, SR[1]), (11, 14, SR[1]), (12, 15, SR[0]),
    ]
    for lx, ly, lcol in lash_pixels:
        c.set_px(lx, ly, lcol)

    # Right wedging stone at base (drawn slightly in front of stake right edge)
    stone_r = [(14, 41), (15, 41), (16, 41), (13, 42), (14, 42), (15, 42), (16, 42), (17, 42),
               (13, 43), (14, 43), (15, 43), (16, 43), (17, 43), (14, 44), (15, 44), (16, 44)]
    for sx, sy in stone_r:
        if sy == 44 or sx in (13, 17) or sy == 41:
            c.set_px(sx, sy, ST[0] if sy >= 43 or sx == 17 else ST[1])
        elif sy == 42 and sx <= 15:
            c.set_px(sx, sy, ST[4])
        else:
            c.set_px(sx, sy, ST[2] if sx <= 15 else ST[1])

    # 5. Wrought-iron suspension ring, S-hook, and arched bail handle at far tip (cx ~ 33.5)
    # Iron strap/ring wrapped around the notched arm at x=34..35, y=10..15
    c.set_px(34, 10, S[0])
    c.set_px(35, 10, S[0])
    c.set_px(34, 11, S[5])
    c.set_px(35, 11, S[3])
    c.set_px(34, 12, S[4])
    c.set_px(35, 12, S[2])
    c.set_px(34, 13, S[3])
    c.set_px(35, 13, S[1])
    c.set_px(34, 14, S[2])
    c.set_px(35, 14, S[0])

    # Short vertical hook descending to y=17
    for hy in range(14, 18):
        c.set_px(33, hy, S[0])
        c.set_px(34, hy, S[5] if hy <= 15 else S[4])
        c.set_px(35, hy, S[0])

    # Arched iron bail handle spanning from left lug (x=23, y=23) to peak (x=34, y=16) to right lug (x=44, y=23)
    for x in range(23, 45):
        t = (x - 33.5) / 10.5
        by = int(round(16.5 + 6.5 * (t * t)))
        c.set_px(x, by - 1, S[0])
        c.set_px(x, by, S[5] if x <= 33 else (S[4] if x <= 38 else S[3]))
        if abs(t) > 0.65:
            c.set_px(x, by + 1, S[0])

    # 6. Squat Copper Pot suspended at the far tip (x=22..45, y=19..34; clear space y=35..43 below!)
    belly_spans = {
        23: (24, 43),
        24: (23, 44),
        25: (22, 45),
        26: (22, 45),
        27: (22, 45),
        28: (22, 45),
        29: (22, 45),
        30: (22, 45),
        31: (23, 44),
        32: (24, 43),
        33: (26, 41),
        34: (29, 38),
    }

    for y, (x0, x1) in belly_spans.items():
        prev_span = belly_spans.get(y - 1, (x0, x1))
        next_span = belly_spans.get(y + 1, (100, -100))
        for x in range(x0, x1 + 1):
            is_outline = (
                x == x0
                or x == x1
                or y == 34
                or x < next_span[0]
                or x > next_span[1]
                or (y > 23 and (x < prev_span[0] or x > prev_span[1]))
            )
            if is_outline:
                c.set_px(x, y, OR[0])
                continue

            # Cylindrical + spherical top-left copper lighting
            dx = (x - 28.5) / 11.0
            dy = (y - 27.5) / 5.5
            dist = math.sqrt(dx * dx + dy * dy)
            if dist < 0.24:
                col = OR[5]
            elif dist < 0.52:
                col = OR[4]
            elif dist < 0.88 and x <= 38 and y <= 31:
                col = OR[3]
            elif x <= 40 and y <= 32:
                col = OR[2]
            else:
                col = OR[1]

            # Subtle hammered copper seam & rivets at y=25..26
            if y == 25 and col in (OR[3], OR[4]):
                col = OR[2] if col == OR[3] else OR[3]
            if y == 26 and x in (26, 31, 36, 41):
                col = OR[5] if x <= 31 else OR[4]

            c.set_px(x, y, col)

    # 3/4 Top-down oval flared copper rim & recessed pot interior (y=19..25, ~43% of pot height)
    pcx, pcy = 33.5, 22.0
    prx_out, pry_out = 9.8, 3.1
    prx_in, pry_in = 7.6, 1.9

    for y in range(19, 26):
        for x in range(23, 45):
            d_out = ((x - pcx) / prx_out) ** 2 + ((y - pcy) / pry_out) ** 2
            d_in = ((x - pcx) / prx_in) ** 2 + ((y - pcy) / pry_in) ** 2
            if d_in <= 1.0:
                # Dark hollow pot interior + simmering dark broth surface
                if y >= 23:
                    c.set_px(x, y, BR[2] if 30 <= x <= 35 else BR[1])
                elif x < 33:
                    c.set_px(x, y, W[0] if x < 29 else OR[0])
                elif x < 38:
                    c.set_px(x, y, OR[1])
                else:
                    c.set_px(x, y, OR[2])
            elif d_out <= 1.0:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - pcx) / prx_out) ** 2 + ((ny - pcy) / pry_out) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge and y <= 22:
                    c.set_px(x, y, OR[0])
                elif is_edge and y >= 23:
                    # Overhanging front rim shadow line
                    c.set_px(x, y, OR[1] if x <= 32 else OR[0])
                else:
                    if y >= 23:
                        if x <= 32:
                            c.set_px(x, y, OR[5])
                        elif x <= 37:
                            c.set_px(x, y, OR[4])
                        else:
                            c.set_px(x, y, OR[3])
                    else:
                        if x <= 32:
                            c.set_px(x, y, OR[4])
                        elif x <= 38:
                            c.set_px(x, y, OR[3])
                        else:
                            c.set_px(x, y, OR[2])

    # Tiny specular broth glint inside pot
    c.set_px(32, 23, OR[3])
    c.set_px(33, 23, OR[2])

    # Riveted wrought-iron side lug ears clasping left and right pot rim
    # Left lug
    c.rect(22, 22, 24, 24, S[0])
    c.set_px(23, 22, S[5])
    c.set_px(23, 23, S[4])
    c.set_px(24, 23, S[3])
    # Right lug
    c.rect(43, 22, 45, 24, S[0])
    c.set_px(44, 22, S[4])
    c.set_px(44, 23, S[2])
    c.set_px(43, 23, S[3])

    return c.img


def draw_barrel_chair():
    """fa-camp-barrel-chair: 32x32 px.
    The back half of an oak barrel rises around a round red seat,
    with a deep scoop cut from the front staves for the sitter's legs.
    """
    c = PixelCanvas(32, 32)
    W = PAL["wood"]
    CD = PAL["cedar"]
    R = PAL["red"]
    S = PAL["steel"]
    INK = PAL["ink"]

    # 1. Soft opaque contact shadow under the barrel base
    for y in range(26, 31):
        for x in range(4, 29):
            d = ((x - 16.0) / 11.8) ** 2 + ((y - 28.2) / 2.5) ** 2
            if d <= 1.0:
                c.set_px(x, y, INK[0] if d < 0.76 else INK[1])

    # Helper functions defining the bulging oak barrel silhouette
    def barrel_half_width(y):
        if y <= 5:
            return 10.6 + 0.25 * (y - 2)
        elif y <= 16:
            t = (y - 5) / 11.0
            return 11.35 + 1.45 * math.sin(t * math.pi * 0.65)
        else:
            t = (y - 16) / 12.0
            return 12.6 - 1.9 * (t * t)

    def barrel_bottom_y(x):
        dx = abs(x - 15.5)
        if dx > 11.5:
            return 25
        return int(round(26.2 + 2.8 * math.sqrt(max(0.0, 1.0 - (dx / 11.5) ** 2))))

    # 2. Rising Back Half of the Oak Barrel (top crescent rim + concave interior backrest staves)
    stave_seams_back = {8, 11, 15, 19, 22}
    for x in range(5, 27):
        dx = (x - 15.5) / 10.8
        if abs(dx) > 1.0:
            continue
        y_top = int(round(6.2 - 4.2 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        y_rim_in = y_top + 2

        # Outer dark oak outline along top arc
        c.set_px(x, y_top, W[0])
        # Visible cut top-plane of the back oak staves (cedar end-grain)
        c.set_px(x, y_top + 1, CD[5] if x <= 14 else (CD[4] if x <= 20 else CD[3]))
        c.set_px(x, y_rim_in, W[2] if x <= 16 else W[3])

        # Concave interior oak wall descending behind the round red seat (down to y=16)
        for y in range(y_rim_in + 1, 17):
            if x in (5, 26):
                c.set_px(x, y, W[0])
                continue
            if x in stave_seams_back:
                c.set_px(x, y, W[1] if x < 16 else W[2])
            else:
                # Concave lighting: top-left light shades inner-left wall and illuminates inner-right wall
                if x <= 9:
                    col = W[1] if y >= 12 else W[2]
                elif x <= 14:
                    col = W[2] if y >= 13 else W[3]
                elif x <= 20:
                    col = W[4] if y <= 11 else W[3]
                else:
                    col = W[5] if (y <= 10 and x <= 23) else W[4]
                c.set_px(x, y, col)

    # 3. Round Red Seat Cushion nestled inside the barrel at mid-height (x=6..25, y=11..21)
    scx, scy = 15.5, 15.4
    srx, sry = 9.3, 4.5

    # Plump front cushion bolster / thickness (y=18..21 across front scoop x=8..23)
    for x in range(8, 24):
        dx = (x - scx) / srx
        if abs(dx) <= 1.0:
            y_front_top = int(round(scy + sry * math.sqrt(max(0.0, 1.0 - dx * dx))))
            y_bolster_bot = y_front_top + 2
            for y in range(y_front_top - 1, y_bolster_bot + 1):
                if y == y_bolster_bot:
                    c.set_px(x, y, R[0])
                else:
                    c.set_px(x, y, R[2] if x <= 15 else R[1])

    # Top plane of the round red seat (clearly visible 3/4 oval cushion)
    for y in range(11, 21):
        for x in range(6, 26):
            d = ((x - scx) / srx) ** 2 + ((y - scy) / sry) ** 2
            if d <= 1.0:
                is_edge = False
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if ((nx - scx) / srx) ** 2 + ((ny - scy) / sry) ** 2 > 1.0:
                        is_edge = True
                        break
                if is_edge and y <= 15:
                    # Crease where red seat tucks tightly against the oak barrel staves
                    c.set_px(x, y, R[0] if x >= 17 else R[1])
                elif is_edge and y > 15:
                    # Front cushion piping highlight/midtone above front bolster
                    c.set_px(x, y, R[3] if x <= 15 else R[2])
                else:
                    # Velvety top-left cushion lighting
                    ld = math.sqrt(((x - 12.2) / 7.5) ** 2 + ((y - 13.8) / 3.8) ** 2)
                    if ld < 0.36:
                        c.set_px(x, y, R[5])
                    elif ld < 0.78:
                        c.set_px(x, y, R[4])
                    elif x <= 19 and y <= 18:
                        c.set_px(x, y, R[3])
                    else:
                        c.set_px(x, y, R[2])

    # Plush upholstery button tufts on the round red seat
    tufts = [(12, 14, R[5]), (18, 14, R[4]), (13, 17, R[4]), (18, 17, R[3])]
    for tx, ty, th in tufts:
        c.set_px(tx, ty, R[1])
        c.set_px(tx - 1, ty + 1, th)

    # Dark recessed under-seat shadow visible right below the red cushion inside the deep front scoop
    c.hline(10, 21, 22, W[0])

    # 4. Exterior Oak Staves with Deep Front U-Scoop Cutaway for the sitter's legs
    def front_scoop_y(x):
        dx = abs(x - 15.5)
        if dx >= 11.5:
            return 7
        elif dx >= 10.5:
            return 8
        elif dx >= 9.5:
            return 10
        elif dx >= 8.5:
            return 13
        elif dx >= 7.5:
            return 16
        elif dx >= 6.5:
            return 19
        elif dx >= 5.5:
            return 21
        elif dx >= 3.5:
            return 22
        else:
            return 23

    stave_seams_front = {6, 9, 13, 16, 19, 22, 25}

    for y in range(6, 30):
        hw = barrel_half_width(y)
        x_left = int(round(15.5 - hw))
        x_right = int(round(15.5 + hw))
        for x in range(x_left, x_right + 1):
            y_cut = front_scoop_y(x)
            y_bot = barrel_bottom_y(x)
            if y < y_cut or y > y_bot:
                continue

            # Outer boundary of the barrel body
            if x == x_left or x == x_right or y == y_bot:
                c.set_px(x, y, W[0])
                continue

            # Check if this pixel belongs to the sawed cut wood rim of the deep front scoop
            if y == y_cut:
                if 9 <= x <= 22:
                    # Crisp dark inner edge + bright sawed wood sill
                    c.set_px(x, y, CD[5] if x <= 14 else (CD[4] if x <= 19 else CD[3]))
                else:
                    c.set_px(x, y, W[0] if x in (x_left + 1, x_right - 1) else CD[4])
                continue

            if y == y_cut + 1 and (5 <= x <= 11 or 20 <= x <= 26):
                # 2px thick bevel of pale sawed oak end-grain sweeping down the cutaway wings
                c.set_px(x, y, CD[5] if x < 16 else CD[3])
                continue

            if y == y_cut + 2 and (6 <= x <= 10 or 21 <= x <= 25):
                # Dark wood lip separating the sawed bevel from the exterior bark/stave face
                c.set_px(x, y, W[1])
                continue

            # Exterior curved oak staves (lit from top-left, shaded right/bottom)
            if x in stave_seams_front:
                c.set_px(x, y, W[1] if x <= 19 else W[0])
            else:
                if x <= 5:
                    col = W[4]
                elif x <= 8:
                    col = W[6] if (x in (6, 7) and y <= 21) else W[5]
                elif x <= 13:
                    col = W[5] if y <= 25 else W[4]
                elif x <= 18:
                    col = W[3]
                elif x <= 23:
                    col = W[2]
                else:
                    col = W[1]
                c.set_px(x, y, col)

    # Inner dark border along the steep inner edge of the scoop wings so they pop against the red seat
    for x, yy in ((6, 11), (6, 12), (7, 14), (7, 15), (8, 17), (8, 18), (9, 19),
                  (25, 11), (25, 12), (24, 14), (24, 15), (23, 17), (23, 18), (22, 19)):
        c.set_px(x, yy, W[1] if x < 16 else W[0])

    # 5. Riveted Iron Barrel Hoops
    # Lower iron hoop wrapping continuously around the lower barrel below the front leg scoop
    for x in range(4, 28):
        dx = (x - 15.5) / 12.0
        if abs(dx) > 1.0:
            continue
        yh = int(round(23.3 + 2.1 * math.sqrt(max(0.0, 1.0 - dx * dx))))
        y_bot = barrel_bottom_y(x)
        if yh + 1 >= y_bot:
            yh = y_bot - 2
        if x in (4, 27):
            c.set_px(x, yh, S[0])
            c.set_px(x, yh + 1, S[0])
        else:
            top_s = S[5] if x <= 10 else (S[4] if x <= 16 else (S[3] if x <= 21 else S[2]))
            bot_s = S[3] if x <= 10 else (S[2] if x <= 17 else S[1])
            c.set_px(x, yh, top_s)
            c.set_px(x, yh + 1, bot_s)

    # Bright iron rivets along the lower hoop
    c.set_px(8, 24, S[6])
    c.set_px(14, 25, S[5])
    c.set_px(20, 25, S[4])
    c.set_px(24, 24, S[3])

    # Upper iron hoop on the outer left and right sides, terminating with rivets beside the scoop cut
    for x in range(3, 7):
        yh = 11 + (1 if x >= 5 else 0)
        if x == 3:
            c.set_px(x, yh, S[0])
            c.set_px(x, yh + 1, S[0])
        else:
            c.set_px(x, yh, S[5] if x < 6 else S[6])
            c.set_px(x, yh + 1, S[3] if x < 6 else S[0])

    for x in range(25, 29):
        yh = 11 + (1 if x <= 26 else 0)
        if x == 28:
            c.set_px(x, yh, S[0])
            c.set_px(x, yh + 1, S[0])
        else:
            c.set_px(x, yh, S[3] if x == 25 else S[2])
            c.set_px(x, yh + 1, S[0] if x == 25 else S[1])

    return c.img


def validate_sprite(img, sprite_id, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    px = img.load()
    opaque_count = 0
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: image has no opaque pixels")


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-camp-collapsed-bucket", 32, 16, draw_collapsed_bucket),
        ("fa-camp-cookpot-swing", 48, 48, draw_cookpot_swing),
        ("fa-camp-barrel-chair", 32, 32, draw_barrel_chair),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_sprite(img, sprite_id, w, h)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()