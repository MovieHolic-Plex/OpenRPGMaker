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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class SpriteCanvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.pix = self.img.load()

    def px(self, x: int, y: int, c: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = c

    def hline(self, x1: int, x2: int, y: int, c: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, c)

    def vline(self, x: int, y1: int, y2: int, c: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, c)

    def rect(self, x1: int, y1: int, x2: int, y2: int, c: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=c)

    def ellipse(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.draw.ellipse([x1, y1, x2, y2], fill=fill, outline=outline)

    def poly(
        self,
        pts: list[tuple[int, int]],
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.draw.polygon(pts, fill=fill, outline=outline)


def dist_to_segment(
    px: float, py: float, ax: float, ay: float, bx: float, by: float
) -> tuple[float, float, float]:
    dx = bx - ax
    dy = by - ay
    seg_len_sq = dx * dx + dy * dy
    if seg_len_sq == 0.0:
        d = math.hypot(px - ax, py - ay)
        return d, 0.0, 0.0
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / seg_len_sq))
    cx = ax + t * dx
    cy = ay + t * dy
    d = math.hypot(px - cx, py - cy)
    seg_len = math.sqrt(seg_len_sq)
    nx = -dy / seg_len
    ny = dx / seg_len
    # Signed normal offset (negative = top-left lit side, positive = bottom-right shaded side)
    if nx + ny < 0:
        nx, ny = -nx, -ny
    signed_n = (px - cx) * nx + (py - cy) * ny
    return d, signed_n, t


def draw_split_dye_log() -> Image.Image:
    c = SpriteCanvas(32, 16)
    ink = PAL["ink"]
    dw = PAL["darkwood"]
    wd = PAL["wood"]
    mp = PAL["maple"]
    rd = PAL["red"]
    cr = PAL["cream"]

    # 1. Soft opaque contact shadow under the rounded bark underside and fork
    c.hline(4, 22, 14, ink[0])
    c.px(3, 14, ink[1])
    c.px(23, 14, ink[1])
    c.hline(25, 28, 14, ink[0])
    c.px(24, 14, ink[1])
    c.px(29, 14, ink[1])
    c.hline(3, 28, 13, ink[0])
    c.px(2, 12, ink[1])

    # 2. Bark-side-down rounded underside / front flank (y=8..13)
    bark_spans = {
        1: (6, 9),
        2: (7, 11),
        3: (8, 12),
        4: (8, 12),
        5: (8, 13),
        6: (9, 13),
        7: (9, 13),
        8: (9, 13),
        9: (9, 13),
        10: (9, 13),
        11: (9, 13),
        12: (9, 13),
        13: (9, 13),
        14: (9, 13),
        15: (9, 13),
        16: (9, 13),
        17: (9, 13),
        18: (9, 13),
        19: (9, 13),
        20: (10, 13),
        21: (10, 13),
        22: (10, 13),
        23: (10, 13),
        24: (10, 13),
        25: (10, 13),
        26: (10, 13),
        27: (10, 13),
    }
    for x, (y_top, y_bot) in bark_spans.items():
        for y in range(y_top, y_bot + 1):
            if x == 1 or y == y_bot:
                col = dw[0]
            elif y == y_bot - 1:
                col = dw[1] if (x % 4 != 1) else dw[2]
            elif y == y_top:
                col = dw[4] if (x % 3 != 0) else dw[3]
                if 4 <= x <= 14 and x % 4 == 1:
                    col = wd[4]
            else:
                col = dw[3] if ((x + y) % 3 != 0) else dw[2]
            c.px(x, y, col)

    # Bark furrow cracks for rugged bark texture
    for fx, fy in [(5, 10), (6, 11), (9, 10), (10, 10), (13, 11), (14, 10), (17, 11), (18, 10), (22, 11), (24, 11)]:
        c.px(fx, fy, dw[1])
    for fx, fy in [(7, 10), (11, 10), (15, 10), (19, 10)]:
        c.px(fx, fy, dw[5])

    # Bark underside under the upper/back fork prong (y=5)
    c.px(23, 5, dw[1])
    c.px(24, 5, dw[0])
    c.px(25, 5, dw[0])
    c.px(26, 5, dw[0])

    # 3. Broad flat garnet split top plane with forked right end
    # Main trunk top spans (x=2..20)
    trunk_top = {
        2: (5, 7),
        3: (4, 7),
        4: (3, 8),
        5: (3, 8),
        6: (3, 8),
        7: (3, 8),
        8: (3, 8),
        9: (3, 8),
        10: (3, 8),
        11: (3, 8),
        12: (3, 8),
        13: (3, 8),
        14: (3, 8),
        15: (3, 8),
        16: (3, 8),
        17: (3, 8),
        18: (2, 8),
        19: (2, 8),
        20: (2, 9),
    }
    for x, (yt, yb) in trunk_top.items():
        for y in range(yt, yb + 1):
            if y == yt or x == 2:
                col = mp[0]
            elif x == 3 and (y == yt or y == yb):
                col = mp[0]
            elif y == yt + 1:
                col = mp[4] if (x < 16) else mp[3]
            elif y == yb:
                # Front split rim catches crisp highlight above bark
                col = mp[4] if (5 <= x <= 17) else mp[3]
            else:
                col = mp[3] if ((x + y) % 5 != 0) else rd[2]
            c.px(x, y, col)

    # Upper/back fork prong top plane (x=21..27, y=1..4)
    upper_fork = {
        21: (1, 5),
        22: (1, 5),
        23: (1, 4),
        24: (1, 4),
        25: (1, 4),
        26: (1, 4),
        27: (2, 4),
    }
    for x, (yt, yb) in upper_fork.items():
        for y in range(yt, yb + 1):
            if y == yt:
                col = mp[0]
            elif y == yt + 1:
                col = mp[4]
            else:
                col = mp[3]
            c.px(x, y, col)

    # Lower/front fork prong top plane (x=21..27, y=6..9)
    lower_fork = {
        21: (6, 9),
        22: (6, 9),
        23: (6, 9),
        24: (6, 9),
        25: (6, 9),
        26: (7, 9),
        27: (7, 9),
    }
    for x, (yt, yb) in lower_fork.items():
        for y in range(yt, yb + 1):
            if (x >= 23 and y == yt):
                col = mp[0]
            elif y == yb:
                col = mp[4] if x <= 24 else mp[3]
            else:
                col = mp[3]
            c.px(x, y, col)

    # Garnet heartwood grain highlights & deep wood streaks
    for gx, gy in [(6, 4), (7, 4), (8, 4), (11, 4), (12, 4), (13, 4), (22, 2), (23, 2), (24, 2)]:
        c.px(gx, gy, mp[5])
    for gx, gy in [(5, 7), (8, 7), (9, 7), (14, 7), (15, 7), (16, 7), (9, 6), (10, 6)]:
        c.px(gx, gy, rd[3])
    for gx, gy in [(5, 5), (10, 7), (11, 7), (16, 6), (17, 6), (19, 6), (20, 6), (22, 7), (23, 8)]:
        c.px(gx, gy, mp[2])
    # Dark heartwood crotch knot right before the V-fork
    c.px(21, 5, mp[1])
    c.px(22, 5, mp[1])
    c.px(22, 6, mp[2])

    # 4. Angled D-shaped cut end faces on both fork prongs (shaded darker on right)
    # Upper fork prong cut end (x=27..29, y=2..5)
    c.px(27, 2, mp[0])
    c.px(28, 2, mp[0])
    c.px(27, 3, mp[2])
    c.px(28, 3, mp[1])
    c.px(29, 3, dw[0])
    c.px(28, 4, dw[1])
    c.px(29, 4, dw[0])
    c.px(27, 5, dw[0])

    # Lower fork prong cut end (x=26..30, y=7..12)
    c.px(27, 7, mp[0])
    c.px(28, 7, mp[0])
    c.px(29, 7, mp[0])
    c.px(27, 8, mp[2])
    c.px(28, 8, mp[2])
    c.px(29, 8, mp[1])
    c.px(30, 8, dw[0])
    c.px(26, 9, mp[2])
    c.px(27, 9, mp[2])
    c.px(28, 9, mp[1])
    c.px(29, 9, mp[1])
    c.px(30, 9, dw[0])
    c.px(26, 10, mp[1])
    c.px(27, 10, mp[1])
    c.px(28, 10, mp[1])
    c.px(29, 10, dw[2])
    c.px(30, 10, dw[0])
    c.px(27, 11, dw[2])
    c.px(28, 11, dw[1])
    c.px(29, 11, dw[1])
    c.px(30, 11, dw[0])
    c.px(27, 12, dw[0])
    c.px(28, 12, dw[0])
    c.px(29, 12, dw[0])

    # 5. Cream streak running along garnet top and bending around the fork in its cut end
    # Soft transition grain edge (cream[3] & cream[4])
    streak_soft = [
        (4, 6), (5, 5), (8, 6), (12, 5), (15, 6), (17, 4), (19, 5),
        (20, 5), (21, 7), (23, 7), (25, 7), (26, 8), (27, 10),
        (20, 3), (24, 4), (26, 4),
    ]
    for sx, sy in streak_soft:
        c.px(sx, sy, cr[3])

    # Main bright cream streak bending smoothly around the fork crotch into the cut ends
    streak_mid = [
        (5, 6), (6, 6), (7, 5), (11, 5), (12, 6), (13, 6), (14, 5),
        (18, 4), (19, 4), (20, 4), (20, 6), (21, 6), (22, 7), (24, 7),
        (25, 8), (26, 9), (27, 9), (28, 9),
        (21, 3), (22, 3), (23, 3), (25, 3), (26, 3), (27, 4),
    ]
    for sx, sy in streak_mid:
        c.px(sx, sy, cr[5])

    streak_bright = [
        (6, 5), (8, 5), (9, 5), (10, 5), (15, 5), (16, 5), (17, 5),
        (19, 4), (23, 3), (24, 3), (23, 8), (24, 8), (27, 8),
    ]
    for sx, sy in streak_bright:
        c.px(sx, sy, cr[6])

    # Shade cut-end portion of cream streak slightly deeper so the 3D corner plane break holds
    c.px(27, 4, cr[4])
    c.px(27, 8, cr[4])
    c.px(28, 9, cr[4])
    c.px(28, 10, cr[3])

    return c.img


def draw_blueing_paddle_tub() -> Image.Image:
    c = SpriteCanvas(32, 32)
    ink = PAL["ink"]
    wd = PAL["wood"]
    cd = PAL["cedar"]
    st = PAL["steel"]
    bl = PAL["blue"]
    nv = PAL["navy"]

    # 1. Soft opaque contact shadow under the oval tub
    c.ellipse(3, 25, 28, 30, fill=ink[1])
    c.ellipse(5, 25, 26, 29, fill=ink[0])

    # 2. Coopered wooden tub body (tapered cylinder with curved oval base)
    # For each x in 2..29, compute top rim mid-y and curved bottom base y
    for x in range(2, 30):
        nx = (x - 15.5) / 13.8
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_top = int(round(15.5 + 1.0 * arc))
        # Slightly tapered near bottom: narrowest outermost x=2,29 end higher
        nx_bot = (x - 15.5) / 13.2
        if abs(nx_bot) > 1.0:
            y_bot = int(round(19.5 + 2.0 * arc))
        else:
            arc_b = math.sqrt(max(0.0, 1.0 - nx_bot * nx_bot))
            y_bot = int(round(23.5 + 5.2 * arc_b))

        # Stave index and cylindrical shading (light from top-left)
        stave_seams = {5, 9, 13, 17, 21, 25}
        is_seam = x in stave_seams

        if x <= 3:
            base_col = wd[3]
        elif x <= 8:
            base_col = wd[6] if x in (6, 7) else wd[5]
        elif x <= 13:
            base_col = wd[5] if x <= 11 else wd[4]
        elif x <= 18:
            base_col = wd[4]
        elif x <= 22:
            base_col = wd[3]
        elif x <= 26:
            base_col = wd[2]
        else:
            base_col = wd[1]

        for y in range(y_top, y_bot + 1):
            if x in (2, 29) or y == y_bot:
                col = wd[0]
            elif y == y_bot - 1:
                col = wd[1] if x < 22 else wd[0]
            elif is_seam:
                col = wd[2] if x <= 13 else wd[1]
            else:
                col = base_col
                # Subtle vertical wood grain variation
                if (x + y) % 7 == 0 and 6 <= x <= 20:
                    col = wd[4] if base_col == wd[5] else wd[3]
            c.px(x, y, col)

        # Two curved iron barrel hoops wrapping around the front stave wall
        if 3 <= x <= 28:
            y_hoop1 = int(round(18.8 + 2.6 * arc))
            y_hoop2 = int(round(22.8 + 3.6 * arc))
            for yh in (y_hoop1, y_hoop2):
                if y_top + 1 <= yh <= y_bot - 1:
                    if x in (3, 28):
                        h_top, h_bot = st[0], st[0]
                    elif x <= 9:
                        h_top, h_bot = st[5], st[2]
                    elif x <= 17:
                        h_top, h_bot = st[4], st[1]
                    elif x <= 23:
                        h_top, h_bot = st[2], st[0]
                    else:
                        h_top, h_bot = st[1], st[0]
                    c.px(x, yh, h_top)
                    if yh + 1 <= y_bot:
                        c.px(x, yh + 1, h_bot)
            # Small bright hoop rivets
            if x in (8, 20) and y_hoop1 <= y_bot - 1:
                c.px(x, y_hoop1, st[6] if x == 8 else st[4])
            if x in (11, 23) and y_hoop2 <= y_bot - 1:
                c.px(x, y_hoop2, st[5] if x == 11 else st[3])

    # 3. Tub oval top rim & inner pool of blue dye (y=11..20)
    c.ellipse(2, 11, 29, 20, fill=wd[4], outline=wd[0])
    # Top-left lit wooden rim arc
    for x in range(3, 28):
        for y in range(11, 16):
            if c.pix[x, y] == wd[4]:
                c.px(x, y, cd[5] if x < 17 else wd[4])
    # Inner stave shadow overhang before dye liquid
    c.ellipse(4, 12, 27, 19, fill=wd[1], outline=wd[0])

    # Blue dye liquid pool
    c.ellipse(4, 13, 27, 19, fill=bl[3])
    # Shade deep back edge under back rim and right side of dye pool
    for x in range(4, 28):
        for y in range(13, 20):
            cur = c.pix[x, y]
            if cur == bl[3]:
                if y == 13:
                    c.px(x, y, bl[0] if x > 18 else bl[1])
                elif y == 14:
                    c.px(x, y, bl[1] if x > 20 else bl[2])
                elif x >= 22:
                    c.px(x, y, bl[2])
                elif x <= 12 and y >= 15:
                    c.px(x, y, bl[4] if (x + y) % 3 == 0 else bl[3])

    # Center dye surface swirl highlight
    c.hline(14, 17, 15, bl[4])
    c.px(15, 16, bl[5])
    c.px(16, 16, bl[4])

    # 4. Two broad wooden paddles leaning apart in the dye tub, lower blades stained indigo
    # Left Paddle (leaning up-left, broad blade dipping into left side of dye)
    left_rows = {
        1: [(3, cd[0]), (4, cd[0]), (5, cd[0]), (6, cd[0])],
        2: [(2, cd[0]), (3, cd[6]), (4, cd[6]), (5, cd[5]), (6, cd[4]), (7, cd[0])],
        3: [(2, cd[0]), (3, cd[4]), (4, cd[5]), (5, cd[5]), (6, cd[3]), (7, cd[0])],
        4: [(4, cd[0]), (5, cd[6]), (6, cd[4]), (7, cd[0])],
        5: [(4, cd[0]), (5, cd[6]), (6, cd[5]), (7, cd[3]), (8, cd[0])],
        6: [(5, cd[0]), (6, cd[6]), (7, cd[4]), (8, cd[0])],
        7: [(5, cd[0]), (6, cd[6]), (7, cd[5]), (8, cd[3]), (9, cd[0])],
        # Broad paddle shoulders and dry upper blade
        8: [(4, cd[0]), (5, cd[0]), (6, cd[6]), (7, cd[6]), (8, cd[5]), (9, cd[4]), (10, cd[0]), (11, cd[0])],
        9: [(4, cd[0]), (5, cd[6]), (6, cd[6]), (7, cd[5]), (8, cd[5]), (9, cd[4]), (10, cd[3]), (11, cd[0])],
        10: [(5, cd[0]), (6, cd[6]), (7, cd[6]), (8, cd[5]), (9, cd[5]), (10, cd[4]), (11, cd[3]), (12, cd[0])],
        11: [(5, cd[0]), (6, cd[6]), (7, cd[5]), (8, cd[5]), (9, cd[4]), (10, cd[4]), (11, cd[3]), (12, cd[0])],
        # Wicking transition line into deep indigo-stained lower blade
        12: [(6, nv[0]), (7, cd[5]), (8, nv[4]), (9, nv[3]), (10, cd[4]), (11, nv[2]), (12, nv[1]), (13, cd[0])],
        13: [(6, nv[0]), (7, nv[4]), (8, nv[4]), (9, nv[3]), (10, nv[3]), (11, nv[2]), (12, nv[1]), (13, nv[0])],
        14: [(7, nv[0]), (8, nv[4]), (9, nv[3]), (10, nv[3]), (11, nv[2]), (12, nv[2]), (13, nv[1]), (14, nv[0])],
        15: [(7, nv[0]), (8, nv[3]), (9, nv[3]), (10, nv[2]), (11, nv[2]), (12, nv[1]), (13, nv[1]), (14, nv[0])],
        16: [(8, nv[0]), (9, nv[3]), (10, nv[2]), (11, nv[2]), (12, nv[1]), (13, nv[1]), (14, nv[0])],
        17: [(8, bl[5]), (9, bl[4]), (10, nv[2]), (11, nv[1]), (12, bl[4]), (13, bl[5]), (14, bl[4])],
    }
    for y, row_pts in left_rows.items():
        for x, col in row_pts:
            c.px(x, y, col)

    # Right Paddle (leaning up-right, broad blade dipping into right side of dye)
    right_rows = {
        1: [(25, cd[0]), (26, cd[0]), (27, cd[0]), (28, cd[0])],
        2: [(24, cd[0]), (25, cd[6]), (26, cd[6]), (27, cd[5]), (28, cd[4]), (29, cd[0])],
        3: [(24, cd[0]), (25, cd[5]), (26, cd[5]), (27, cd[4]), (28, cd[3]), (29, cd[0])],
        4: [(24, cd[0]), (25, cd[6]), (26, cd[4]), (27, cd[0])],
        5: [(23, cd[0]), (24, cd[6]), (25, cd[5]), (26, cd[3]), (27, cd[0])],
        6: [(23, cd[0]), (24, cd[6]), (25, cd[4]), (26, cd[0])],
        7: [(22, cd[0]), (23, cd[6]), (24, cd[5]), (25, cd[3]), (26, cd[0])],
        # Broad paddle shoulders and dry upper blade
        8: [(20, cd[0]), (21, cd[0]), (22, cd[6]), (23, cd[5]), (24, cd[5]), (25, cd[4]), (26, cd[0]), (27, cd[0])],
        9: [(20, cd[0]), (21, cd[6]), (22, cd[5]), (23, cd[5]), (24, cd[4]), (25, cd[4]), (26, cd[3]), (27, cd[0])],
        10: [(19, cd[0]), (20, cd[6]), (21, cd[5]), (22, cd[5]), (23, cd[4]), (24, cd[4]), (25, cd[3]), (26, cd[0])],
        11: [(19, cd[0]), (20, cd[6]), (21, cd[5]), (22, cd[4]), (23, cd[4]), (24, cd[3]), (25, cd[3]), (26, cd[0])],
        # Wicking transition line into deep indigo-stained lower blade
        12: [(18, cd[0]), (19, nv[4]), (20, nv[3]), (21, cd[4]), (22, nv[3]), (23, nv[2]), (24, cd[3]), (25, nv[0])],
        13: [(18, nv[0]), (19, nv[4]), (20, nv[3]), (21, nv[3]), (22, nv[2]), (23, nv[2]), (24, nv[1]), (25, nv[0])],
        14: [(17, nv[0]), (18, nv[4]), (19, nv[3]), (20, nv[3]), (21, nv[2]), (22, nv[2]), (23, nv[1]), (24, nv[0])],
        15: [(17, nv[0]), (18, nv[3]), (19, nv[3]), (20, nv[2]), (21, nv[2]), (22, nv[1]), (23, nv[1]), (24, nv[0])],
        16: [(17, nv[0]), (18, nv[3]), (19, nv[2]), (20, nv[2]), (21, nv[1]), (22, nv[1]), (23, nv[0])],
        17: [(17, bl[4]), (18, bl[5]), (19, nv[2]), (20, nv[1]), (21, bl[4]), (22, bl[4]), (23, bl[3])],
    }
    for y, row_pts in right_rows.items():
        for x, col in row_pts:
            c.px(x, y, col)

    # Extra liquid ripple highlights around submerged blades
    c.px(7, 16, bl[4])
    c.px(15, 17, bl[4])
    c.px(16, 17, bl[5])
    c.px(24, 16, bl[4])

    # 5. Re-draw front wooden tub rim (y=18..20) overlapping in front of submerged blades
    for x in range(3, 29):
        nx = (x - 15.5) / 13.5
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        y_rim = int(round(16.0 + 3.2 * arc))
        if y_rim >= 17:
            rim_top = cd[6] if x <= 10 else (cd[5] if x <= 17 else (wd[5] if x <= 22 else wd[3]))
            c.px(x, y_rim, rim_top)
            c.px(x, y_rim + 1, wd[0])

    # 6. Dark indigo splash sloshing over the front rim and dripping down the front stave
    splash_pixels = [
        # Wet crest spilling over front rim
        (13, 18, bl[2]), (14, 18, bl[3]), (15, 18, bl[2]), (16, 18, nv[2]), (17, 18, nv[2]),
        (12, 19, nv[1]), (13, 19, nv[2]), (14, 19, bl[4]), (15, 19, bl[4]), (16, 19, nv[2]), (17, 19, nv[1]), (18, 19, nv[1]),
        # Broad dark splash body over the front staves & upper hoop
        (12, 20, nv[0]), (13, 20, nv[2]), (14, 20, nv[2]), (15, 20, nv[1]), (16, 20, nv[1]), (17, 20, nv[0]), (18, 20, nv[0]),
        (12, 21, nv[1]), (13, 21, nv[1]), (14, 21, nv[2]), (15, 21, nv[1]), (16, 21, nv[0]), (17, 21, nv[1]), (18, 21, nv[0]),
        (12, 22, nv[0]), (14, 22, nv[1]), (15, 22, nv[1]), (16, 22, nv[0]), (18, 22, nv[1]),
        # Three distinct drips & splash bead down the front stave
        (12, 23, nv[1]), (12, 24, nv[0]),
        (14, 23, nv[0]), (15, 23, nv[2]), (16, 23, nv[0]),
        (15, 24, nv[3]), (16, 24, nv[0]),
        (15, 25, nv[1]), (16, 25, nv[0]),
        (15, 26, nv[0]),
        (18, 23, nv[0]),
        (19, 25, nv[0]),
    ]
    for sx, sy, scol in splash_pixels:
        c.px(sx, sy, scol)

    return c.img


def draw_cork_packing_trough() -> Image.Image:
    c = SpriteCanvas(48, 32)
    random.seed(42)
    ink = PAL["ink"]
    cd = PAL["cedar"]
    ch = PAL["cha"]
    cr = PAL["cream"]
    sw = PAL["straw"]
    og = PAL["orange"]
    yl = PAL["yellow"]
    gn = PAL["green"]

    # 1. Soft opaque contact shadow under the four splayed legs and low trough
    c.hline(1, 5, 26, ink[1])
    c.hline(2, 4, 25, ink[0])
    c.hline(42, 46, 26, ink[1])
    c.hline(43, 45, 25, ink[0])

    c.ellipse(7, 26, 40, 28, fill=ink[1])
    c.hline(11, 36, 27, ink[0])

    c.hline(1, 7, 30, ink[1])
    c.hline(2, 6, 29, ink[0])
    c.hline(2, 5, 30, ink[0])

    c.hline(40, 46, 30, ink[1])
    c.hline(41, 45, 29, ink[0])
    c.hline(42, 45, 30, ink[0])

    # 2. Back splayed legs (peeking out on far left and far right in 3/4 view)
    c.poly([(5, 17), (7, 17), (4, 25), (1, 25)], fill=cd[2], outline=cd[0])
    c.px(3, 21, cd[3])
    c.px(2, 23, cd[3])

    c.poly([(40, 17), (42, 17), (46, 25), (43, 25)], fill=cd[1], outline=cd[0])
    c.px(43, 21, cd[2])

    # 3. Low pine trough upper frame & interior back/side walls (y=4..16)
    # Outer trapezoid of top opening: back (6,4)..(41,4) -> front (3,16)..(44,16)
    c.poly([(6, 4), (41, 4), (44, 16), (3, 16)], fill=cd[3], outline=cd[0])

    # Back pine rim top edge (y=4..5) and inner back wall visible above cork (y=6..7)
    c.hline(6, 41, 4, cd[0])
    c.hline(7, 32, 5, cd[6])
    c.hline(33, 40, 5, cd[5])
    c.hline(7, 40, 6, cd[3])
    c.hline(7, 40, 7, cd[2])

    # Left slanted pine rim & outer side cheek
    c.poly([(3, 15), (6, 4), (8, 5), (5, 15)], fill=cd[6], outline=cd[0])
    for y in range(5, 15):
        xl = 6 - (y - 4) * 3 // 11
        c.px(xl, y, cd[0])
        c.px(xl + 1, y, cd[6])
        c.px(xl + 2, y, cd[4])

    # Right slanted pine rim (catching top-left light on its inner face)
    for y in range(5, 15):
        xr = 41 + (y - 4) * 3 // 11
        c.px(xr, y, cd[0])
        c.px(xr - 1, y, cd[4])
        c.px(xr - 2, y, cd[5])

    # 4. Bed of pale curls of cork filling the trough interior (x=6..41, y=7..15)
    for y in range(7, 16):
        xl = 8 - (y - 7) * 2 // 8
        xr = 39 + (y - 7) * 2 // 8
        for x in range(xl, xr + 1):
            base = cr[3] if (x + y) % 2 == 0 else sw[3]
            if y == 7:
                base = cr[2]
            c.px(x, y, base)

    # Helper to stamp distinct curled shavings of pale cork (C-curls & S-ribbons)
    def draw_cork_curl(cx: int, cy: int, flip: bool = False) -> None:
        if not flip:
            pts = [
                (0, -1, cr[6]), (1, -1, cr[5]),
                (-1, 0, cr[6]), (0, 0, cr[1]), (1, 0, sw[4]),
                (0, 1, cr[5]), (1, 1, cr[4]),
            ]
        else:
            pts = [
                (-1, -1, cr[5]), (0, -1, cr[6]),
                (-1, 0, cr[5]), (0, 0, sw[2]), (1, 0, cr[4]),
                (-1, 1, cr[4]), (0, 1, cr[5]),
            ]
        for dx, dy, col in pts:
            c.px(cx + dx, cy + dy, col)

    bg_curls = [
        (8, 8, False), (12, 8, True), (17, 8, False), (22, 8, True),
        (27, 8, False), (32, 8, True), (36, 8, False), (39, 9, True),
        (30, 11, False), (34, 11, True), (38, 11, False), (40, 13, True),
        (32, 13, True), (36, 14, False), (39, 14, True),
        (7, 11, False), (7, 13, True), (28, 13, False),
    ]
    for cx, cy, fl in bg_curls:
        draw_cork_curl(cx, cy, fl)

    # 5. One long amber flask cradled horizontally in the pale cork curls
    # Flask main body axis from (10.5, 9.8) to (24.5, 12.6), tapering shoulder to (27.5, 13.8)
    for y in range(5, 18):
        for x in range(6, 30):
            d1, n1, t1 = dist_to_segment(x, y, 10.5, 9.8, 23.8, 12.4)
            # Smooth bulbous horizontal flask radius profile
            r1 = 3.9 + 0.35 * math.sin(t1 * math.pi)
            d2, n2, t2 = dist_to_segment(x, y, 23.8, 12.4, 27.6, 13.8)
            r2 = (3.9 - 1.3 * t2)

            use_body = (d1 <= r1)
            use_shoulder = (d2 <= r2 and x >= 23)
            if not (use_body or use_shoulder):
                continue

            if use_body and (not use_shoulder or (r1 - d1) >= (r2 - d2)):
                d, n, r = d1, n1, r1
            else:
                d, n, r = d2, n2, r2

            if d >= r - 1.05:
                col = og[0]
            else:
                rel = n / max(1.0, r - 1.0)
                if -0.72 <= rel <= -0.32:
                    col = yl[5] if (-0.56 <= rel <= -0.40 and 11 <= x <= 22) else og[5]
                elif rel < -0.72:
                    col = og[3]
                elif rel <= 0.12:
                    col = og[4] if (x + y) % 5 != 0 else yl[4]
                elif rel <= 0.52:
                    col = og[3] if rel <= 0.32 else og[2]
                elif rel <= 0.78:
                    col = og[1]
                else:
                    # Subtle warm bounce light from pale cork underneath
                    col = og[3]
            c.px(x, y, col)

    # Foreground pale cork curls tucking up around the lower edge of the amber flask
    fg_curls = [
        (8, 13, False), (12, 14, True), (16, 14, False),
        (20, 14, True), (24, 15, False), (37, 14, False),
    ]
    for cx, cy, fl in fg_curls:
        draw_cork_curl(cx, cy, fl)
    # Extra crisp pale cork curl wisps overlapping flask belly
    for px_x, px_y, pcol in [
        (10, 13, cr[6]), (11, 13, cr[5]), (14, 13, cr[6]), (15, 14, cr[5]),
        (18, 14, cr[6]), (19, 14, cr[4]), (22, 14, cr[6]), (23, 15, cr[5]),
    ]:
        c.px(px_x, px_y, pcol)

    # 6. Front splayed legs and low pine front wall with U-shaped front notch
    # Under-trough shadow rail
    c.hline(7, 40, 23, cd[0])

    # Front-left splayed leg
    c.poly([(5, 22), (9, 22), (6, 29), (2, 29)], fill=cd[4], outline=cd[0])
    c.px(5, 23, cd[6])
    c.px(4, 24, cd[6])
    c.px(4, 25, cd[5])
    c.px(3, 26, cd[6])
    c.px(3, 27, cd[5])
    c.px(7, 24, cd[2])
    c.px(6, 26, cd[2])
    c.px(5, 28, cd[2])

    # Front-right splayed leg
    c.poly([(38, 22), (42, 22), (45, 29), (41, 29)], fill=cd[3], outline=cd[0])
    c.px(39, 23, cd[5])
    c.px(40, 25, cd[5])
    c.px(41, 27, cd[4])
    c.px(43, 25, cd[2])
    c.px(44, 27, cd[1])

    # Front pine board (x=3..44, y=15..22), notched at x=27..34 down to y=19
    for x in range(3, 45):
        in_notch = 27 <= x <= 34
        y_start = 20 if in_notch else 15
        for y in range(y_start, 23):
            if x in (3, 44) or y == 22:
                col = cd[0]
            elif not in_notch and y == 15:
                col = cd[6] if x <= 25 else cd[5]
            elif not in_notch and y == 16:
                col = cd[0] if x in (26, 35) else cd[2]
            elif in_notch and y == 20:
                col = cd[0]
            elif y == 21:
                col = cd[2] if x < 34 else cd[1]
            else:
                # Warm pine plank face shaded top-left to bottom-right
                if x <= 16:
                    col = cd[5] if y in (17, 18) else cd[4]
                elif x <= 32:
                    col = cd[4] if y != 19 else cd[3]
                else:
                    col = cd[3] if y != 20 else cd[2]
                # Horizontal pine plank seam & warm grain streaks
                if y == 19 and x % 5 != 0:
                    col = cd[3] if x <= 22 else cd[2]
                elif y == 17 and x in (8, 9, 10, 18, 19, 38, 39):
                    col = ch[6] if x < 25 else cd[4]
            c.px(x, y, col)

    # 3D thickness walls inside the carved front U-notch (x=26..35, y=16..19)
    # Left notch cheek
    for ny in range(16, 20):
        c.px(26, ny, cd[2])
        c.px(27, ny, cd[0])
    # Right notch cheek (facing left toward light)
    for ny in range(16, 20):
        c.px(34, ny, cd[5])
        c.px(35, ny, cd[0])

    # Corner joinery dowels on front pine wall
    for dx, dy in [(5, 18), (5, 20), (42, 18), (42, 20)]:
        c.px(dx, dy, cd[1])

    # Tiny pale cork wisps cushioning the notch saddle
    c.px(28, 19, cr[5])
    c.px(33, 19, cr[4])

    # Drop shadow cast onto the front pine wall by the overhanging green neck
    for sx, sy in [
        (29, 20), (30, 21), (31, 21), (32, 21), (33, 21), (34, 21), (35, 21), (36, 21),
        (32, 22), (33, 22), (34, 22), (35, 22),
    ]:
        c.px(sx, sy, cd[0] if sy == 22 or sx >= 33 else cd[1])

    # 7. Thick green glass neck projecting forward-right through the front notch
    # Neck cylinder from amber shoulder (26.6, 13.6) out through notch to (34.8, 18.2)
    for y in range(11, 22):
        for x in range(25, 38):
            d, n, t = dist_to_segment(x, y, 26.6, 13.6, 34.8, 18.2)
            r = 2.65
            if d <= r:
                if d >= r - 0.95:
                    col = gn[0]
                else:
                    rel = n / max(1.0, r - 0.9)
                    if -0.70 <= rel <= -0.20:
                        col = gn[5] if t > 0.2 else gn[4]
                    elif rel < -0.70:
                        col = gn[3]
                    elif rel <= 0.30:
                        col = gn[3]
                    else:
                        col = gn[2] if rel <= 0.65 else gn[1]
                c.px(x, y, col)

    # Amber-to-green fused glass collar highlight at shoulder (x=26..27)
    c.px(26, 12, gn[4])
    c.px(26, 13, gn[3])
    c.px(25, 13, og[4])
    c.px(25, 14, og[3])

    # Thick rolled green glass rim / lip at projecting front end (centered around 35.5, 18.6)
    lip_pixels = [
        # Outer rolled lip outline
        (35, 15, gn[0]), (36, 15, gn[0]), (37, 15, gn[0]),
        (34, 16, gn[0]), (38, 16, gn[0]),
        (33, 17, gn[0]), (38, 17, gn[0]),
        (33, 18, gn[0]), (38, 18, gn[0]),
        (33, 19, gn[0]), (38, 19, gn[0]),
        (33, 20, gn[0]), (37, 20, gn[0]),
        (34, 21, gn[0]), (35, 21, gn[0]), (36, 21, gn[0]),
        # Thick green rolled collar shading & specular highlight
        (35, 16, gn[5]), (36, 16, gn[4]), (37, 16, gn[3]),
        (34, 17, gn[5]), (35, 17, gn[4]), (37, 17, gn[2]),
        (34, 18, gn[4]), (37, 18, gn[2]),
        (34, 19, gn[3]), (37, 19, gn[1]),
        (34, 20, gn[2]), (35, 20, gn[2]), (36, 20, gn[1]),
        # Dark hollow bore opening inside the thick green mouth
        (36, 17, ink[0]),
        (35, 18, gn[0]), (36, 18, ink[0]),
        (35, 19, gn[0]), (36, 19, gn[1]),
    ]
    for lx, ly, lcol in lip_pixels:
        c.px(lx, ly, lcol)

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely empty")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-dye-log", (32, 16), draw_split_dye_log()),
        ("fa-blueing-paddle-tub", (32, 32), draw_blueing_paddle_tub()),
        ("fa-cork-packing-trough", (48, 32), draw_cork_packing_trough()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()