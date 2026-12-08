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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for ramp in PAL.values() for rgba in ramp
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, col)

    def ellipse_mask(self, cx: float, cy: float, rx: float, ry: float) -> set[tuple[int, int]]:
        pts: set[tuple[int, int]] = set()
        for y in range(self.h):
            dy = (y - cy) / ry
            if abs(dy) > 1.0:
                continue
            for x in range(self.w):
                dx = (x - cx) / rx
                if dx * dx + dy * dy <= 1.0:
                    pts.add((x, y))
        return pts


def outline_mask_4(mask: set[tuple[int, int]]) -> set[tuple[int, int]]:
    border: set[tuple[int, int]] = set()
    for x, y in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            border.add((x, y))
    return border


def draw_pouring_ladle() -> Image.Image:
    """fa-dwarven-pouring-ladle: 48x32 px."""
    c = Canvas(48, 32)
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    stone = PAL["stone"]
    cha = PAL["cha"]
    rooftile = PAL["rooftile"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the low stone saddle
    c.hline(8, 39, 28, ink[0])
    c.hline(8, 39, 29, ink[0])
    c.hline(10, 37, 29, kuro[0])
    c.hline(11, 36, 30, ink[0])
    c.hline(14, 33, 30, kuro[0])

    # 2. Low stone saddle (3/4 top-down U-shaped cradle with side piers)
    saddle_mask: set[tuple[int, int]] = set()
    for y in range(17, 29):
        for x in range(9, 39):
            in_left_pier = (9 <= x <= 15) and (17 <= y <= 28)
            in_right_pier = (32 <= x <= 38) and (17 <= y <= 28)
            in_bed = (15 <= x <= 32) and (21 <= y <= 28)
            if in_left_pier or in_right_pier or in_bed:
                # Chamfer outer top and bottom corners slightly
                if y == 17 and x in (9, 38):
                    continue
                if y == 28 and x in (9, 38):
                    continue
                saddle_mask.add((x, y))

    for x, y in saddle_mask:
        # Shade top planes (y=17..19 on piers) and front carved blocks (y=20..27)
        if y <= 19 and x <= 15:
            col = stone[5] if x <= 12 else stone[4]
        elif y <= 19 and x >= 32:
            col = stone[4] if x <= 34 else stone[3]
        else:
            if x <= 15:
                col = stone[4] if x <= 11 else stone[3]
            elif x <= 23:
                col = stone[3]
            elif x <= 31:
                col = stone[2]
            else:
                col = stone[2] if x <= 34 else stone[1]
            if y == 27:
                col = stone[1]
        c.put(x, y, col)

    # Stone masonry bevels, mortar joints, and handle shadow on pier tops
    c.hline(10, 14, 19, stone[5])
    c.hline(33, 37, 19, stone[4])
    # Cast shadows from horizontal handles onto top of stone piers
    c.hline(10, 12, 17, stone[2])
    c.hline(35, 37, 17, stone[2])
    # Mortar joints
    c.hline(10, 14, 23, stone[1])
    c.hline(10, 13, 24, stone[4])
    c.hline(33, 37, 23, stone[1])
    c.vline(15, 22, 27, stone[1])
    c.vline(16, 23, 26, stone[4])
    c.vline(23, 23, 27, stone[1])
    c.vline(24, 24, 26, stone[3])
    c.vline(32, 22, 27, stone[1])
    # Dwarven carved bosses on saddle front
    c.put(19, 25, stone[4])
    c.put(20, 25, stone[1])
    c.put(28, 25, stone[3])
    c.put(29, 25, stone[1])

    for x, y in outline_mask_4(saddle_mask):
        c.put(x, y, stone[0])
    # Re-open top-front bevel inside 1px outline for crisp 3/4 stone edge
    c.hline(10, 14, 18, stone[5])
    c.hline(33, 37, 18, stone[4])

    # Contact shadow of iron bowl resting deep in the stone cradle
    for x in range(15, 33):
        c.put(x, 22, stone[0])
        if 17 <= x <= 30:
            c.put(x, 23, stone[1])
            c.put(x, 24, stone[1])

    # 3. Two thick horizontal handles extending to either side
    # Left handle: x=1..12, y=10..15 (bar) + end pommel x=1..3, y=9..16 + trunnion collar x=10..12, y=9..16
    for x in range(1, 13):
        is_cap = x <= 3
        is_collar = x >= 10
        y_top = 9 if (is_cap or is_collar) else 10
        y_bot = 16 if (is_cap or is_collar) else 15
        for y in range(y_top, y_bot + 1):
            if y in (y_top, y_bot) or x == 1:
                col = kuro[0]
            else:
                rel = (y - y_top) / float(y_bot - y_top)
                if rel < 0.28:
                    col = steel[6] if is_cap else kuro[6]
                elif rel < 0.48:
                    col = kuro[5]
                elif rel < 0.70:
                    col = kuro[3]
                else:
                    col = kuro[1]
                if x in (4, 9) and y_top < y < y_bot:
                    col = kuro[2] if rel >= 0.45 else kuro[4]
            c.put(x, y, col)
    c.vline(3, 10, 15, kuro[2])
    c.put(2, 10, steel[6])
    c.put(2, 11, kuro[6])

    # Right handle: x=35..46
    for x in range(35, 47):
        is_cap = x >= 44
        is_collar = x <= 37
        y_top = 9 if (is_cap or is_collar) else 10
        y_bot = 16 if (is_cap or is_collar) else 15
        for y in range(y_top, y_bot + 1):
            if y in (y_top, y_bot) or x == 46:
                col = kuro[0]
            else:
                rel = (y - y_top) / float(y_bot - y_top)
                if rel < 0.28:
                    col = kuro[5] if not is_cap else kuro[4]
                elif rel < 0.48:
                    col = kuro[4] if not is_cap else kuro[3]
                elif rel < 0.70:
                    col = kuro[2]
                else:
                    col = kuro[1]
                if x in (38, 43) and y_top < y < y_bot:
                    col = kuro[1] if rel >= 0.45 else kuro[3]
            c.put(x, y, col)
    c.vline(44, 10, 15, kuro[1])
    c.vline(45, 11, 14, kuro[2])
    c.put(45, 10, kuro[4])

    # 4. Broad iron foundry ladle bowl (x=11..36, y=2..24)
    cx = 23.5
    rim_cy = 7.5
    rim_rx = 12.8
    rim_ry = 5.6
    bowl_mask = set(c.ellipse_mask(cx, rim_cy, rim_rx, rim_ry))

    for y in range(8, 25):
        t = (y - 7.5) / 17.2
        hw = rim_rx * math.sqrt(max(0.0, 1.0 - 0.76 * t * t))
        for x in range(11, 37):
            if abs(x - cx) <= hw:
                bowl_mask.add((x, y))

    for x, y in bowl_mask:
        nx = (x - cx) / 13.0
        ny = (y - 11.5) / 13.0
        light = -0.65 * nx - 0.50 * ny
        if light > 0.36:
            col = kuro[6]
        elif light > 0.14:
            col = kuro[5]
        elif light > -0.10:
            col = kuro[4]
        elif light > -0.34:
            col = kuro[3]
        elif light > -0.56:
            col = kuro[2]
        else:
            col = kuro[1]
        c.put(x, y, col)

    # Forged iron trunnion girdle band wrapping around the bowl waist
    for x in range(12, 36):
        nx = (x - cx) / 12.8
        arc = math.sqrt(max(0.0, 1.0 - nx * nx))
        gy = int(round(12.8 + 4.0 * arc))
        if (x, gy) in bowl_mask:
            c.put(x, gy - 1, kuro[1] if x > 24 else kuro[2])
            band_col = kuro[5] if x < 19 else (kuro[4] if x < 26 else (kuro[3] if x < 31 else kuro[2]))
            c.put(x, gy, band_col)
            c.put(x, gy + 1, kuro[3] if x < 22 else (kuro[2] if x < 29 else kuro[1]))
            if (x - 14) % 4 == 0 and 14 <= x <= 33:
                c.put(x, gy, steel[6] if x < 21 else kuro[5])

    for x, y in outline_mask_4(bowl_mask):
        c.put(x, y, kuro[0])

    # 5. Open top rim (3/4 ellipse) and dark scorched foundry interior
    outer_rim = c.ellipse_mask(cx, rim_cy, rim_rx, rim_ry)
    inner_cav = c.ellipse_mask(cx, rim_cy + 0.2, 9.8, 3.6)

    for x, y in outer_rim:
        if (x, y) in outline_mask_4(outer_rim):
            c.put(x, y, kuro[0])
        elif (x, y) not in inner_cav:
            # Flat forged top rim surface
            if x < 20 and y < 9:
                col = steel[6] if (14 <= x <= 18 and y <= 5) else kuro[6]
            elif x < 25:
                col = kuro[5]
            elif x < 31:
                col = kuro[4]
            else:
                col = kuro[3]
            c.put(x, y, col)

    # Inner cavity walls & residual foundry slag patina
    cav_border = outline_mask_4(inner_cav)
    for x, y in inner_cav:
        if (x, y) in cav_border:
            if y >= 10:
                c.put(x, y, kuro[5] if x < 25 else kuro[4])
            else:
                c.put(x, y, kuro[0])
        else:
            # Top-left light puts left inner wall in shadow, right-back inner wall in warm reflected light
            if x <= 18:
                col = kuro[0] if x <= 16 else kuro[1]
            elif x <= 23:
                col = cha[1] if y >= 8 else kuro[1]
            elif x <= 28:
                col = cha[2] if y >= 7 else kuro[2]
            else:
                col = cha[3] if y == 7 else kuro[3]
            if y >= 9 and 19 <= x <= 28:
                col = rooftile[1] if (x + y) % 2 == 0 else cha[1]
            c.put(x, y, col)
    # Subtle glowing/cooled slag flecks deep in bowl bottom
    c.put(22, 9, rooftile[3])
    c.put(25, 9, cha[3])

    # 6. Triangular pouring lip on the front-center of the open rim
    # Projects forward/downward from y=10..11 to a sharp V-beak at x=23..24, y=16
    # Cast shadow on bowl front beneath the triangular lip
    c.hline(21, 26, 15, kuro[0])
    c.hline(22, 25, 16, kuro[0])
    c.hline(22, 25, 17, kuro[1])
    c.hline(23, 24, 18, kuro[1])

    spout_rows = [
        # (y, x_left_out, x_left_rim, x_trough_l, x_trough_r, x_right_rim, x_right_out)
        (10, 19, 20, 21, 26, 27, 28),
        (11, 19, 20, 21, 26, 27, 28),
        (12, 20, 21, 22, 25, 26, 27),
        (13, 21, 22, 23, 24, 25, 26),
    ]
    for y, xlo, xlr, xtl, xtr, xrr, xro in spout_rows:
        if y >= 12:
            c.put(xlo, y, kuro[0])
            c.put(xro, y, kuro[0])
        else:
            c.put(xlo, y, kuro[5])
            c.put(xro, y, kuro[4])
        c.put(xlr, y, steel[6] if y <= 12 else kuro[6])
        c.put(xrr, y, kuro[5] if y <= 11 else kuro[4])
        for tx in range(xtl, xtr + 1):
            c.put(tx, y, kuro[1] if tx <= 23 else kuro[2])

    # Converging tip of the triangular pouring lip (y=14..16)
    c.put(21, 14, kuro[0])
    c.put(22, 14, steel[6])
    c.put(23, 14, kuro[1])
    c.put(24, 14, kuro[2])
    c.put(25, 14, kuro[4])
    c.put(26, 14, kuro[0])

    c.put(22, 15, kuro[0])
    c.put(23, 15, steel[6])
    c.put(24, 15, kuro[5])
    c.put(25, 15, kuro[0])

    c.put(23, 16, kuro[2])
    c.put(24, 16, kuro[1])
    c.put(23, 17, kuro[0])
    c.put(24, 17, kuro[0])

    return c.img


def draw_ventilation_fan() -> Image.Image:
    """fa-dwarven-ventilation-fan: 32x32 px."""
    c = Canvas(32, 32)
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]

    # 1. Soft opaque contact shadow under the two splayed feet and housing
    c.hline(2, 10, 29, ink[0])
    c.hline(3, 9, 30, kuro[0])
    c.put(2, 30, ink[0])
    c.put(10, 30, ink[0])

    c.hline(21, 29, 29, ink[0])
    c.hline(22, 28, 30, kuro[0])
    c.put(21, 30, ink[0])
    c.put(29, 30, ink[0])

    c.hline(10, 21, 29, ink[0])

    # 2. Two splayed iron feet (left x=2..9, right x=22..29, y=23..29)
    left_foot: set[tuple[int, int]] = set()
    right_foot: set[tuple[int, int]] = set()
    for y in range(23, 30):
        if y == 23:
            lx1, lx2 = 5, 9
        elif y == 24:
            lx1, lx2 = 4, 9
        elif y == 25:
            lx1, lx2 = 3, 9
        elif y in (26, 27, 28):
            lx1, lx2 = 2, 9
        else:
            lx1, lx2 = 2, 8
        for x in range(lx1, lx2 + 1):
            left_foot.add((x, y))
            right_foot.add((31 - x, y))

    for x, y in left_foot:
        if y <= 25:
            col = kuro[4] if x <= 6 else kuro[3]
        elif y in (26, 27):
            col = kuro[6] if (y == 26 and x <= 5) else kuro[5]
        else:
            col = kuro[3] if x <= 5 else kuro[2]
        c.put(x, y, col)
    for x, y in outline_mask_4(left_foot):
        c.put(x, y, kuro[0])
    c.put(4, 27, steel[6])  # Anchor bolt on left foot top pad

    for x, y in right_foot:
        if y <= 25:
            col = kuro[3] if x <= 25 else kuro[2]
        elif y in (26, 27):
            col = kuro[4] if x <= 26 else kuro[3]
        else:
            col = kuro[1]
        c.put(x, y, col)
    for x, y in outline_mask_4(right_foot):
        c.put(x, y, kuro[0])
    c.put(27, 27, kuro[5])  # Anchor bolt on right foot top pad

    # 3. Squat octagonal iron fan housing: 3/4 top plane (y=1..8) + octagonal front (y=8..27)
    # Front octagon spans x=3..28, y=8..27 with 5px 45-degree corner cuts
    front_oct: set[tuple[int, int]] = set()
    for y in range(8, 28):
        if y < 13:
            cut = 13 - y
        elif y > 22:
            cut = y - 22
        else:
            cut = 0
        for x in range(3 + cut, 28 - cut + 1):
            front_oct.add((x, y))

    # 3/4 top plane recedes 7px upward from the upper 3 edges of the front octagon
    top_plane: set[tuple[int, int]] = set()
    for y in range(1, 14):
        for x in range(3, 29):
            if (x, y) in front_oct:
                continue
            # Back octagon ceiling starts at y=1 (x=9..22) with diagonal corners down to (4,6) and (27,6)
            if y < 1:
                continue
            if y < 6:
                back_cut = 6 - y
                bx1, bx2 = 4 + back_cut, 27 - back_cut
            else:
                bx1, bx2 = 3, 28
            if bx1 <= x <= bx2 and y <= 13:
                # Must lie above the front octagon's upper ridge
                front_ridge_y = 8 if (8 <= x <= 23) else (13 - (x - 3) if x < 8 else 13 - (28 - x))
                if y < front_ridge_y:
                    top_plane.add((x, y))

    housing_all = front_oct | top_plane

    # Shade 3 distinct top-plane facets (upper-left angled, center flat, upper-right angled)
    for x, y in top_plane:
        if x < 9:
            # Upper-left angled facet faces directly into top-left light
            col = steel[5] if x >= 6 else kuro[6]
        elif x <= 22:
            # Flat horizontal top facet
            col = kuro[5] if (x + y < 24) else kuro[4]
        else:
            # Upper-right angled facet slopes away from light
            col = kuro[3] if x <= 25 else kuro[2]
        c.put(x, y, col)

    # Top inspection hatch & flanged facet ribs on top plane
    c.rect(12, 3, 19, 5, kuro[4])
    c.hline(12, 19, 3, kuro[6])
    c.put(13, 4, steel[6])
    c.put(18, 4, kuro[5])
    for ry in range(2, 8):
        c.put(8, ry, steel[6])
        c.put(9, ry, kuro[3])
        c.put(22, ry, kuro[5])
        c.put(23, ry, kuro[2])

    # Shade front octagonal iron bezel
    for x, y in front_oct:
        nx = (x - 15.5) / 13.0
        ny = (y - 17.5) / 10.0
        val = -0.55 * nx - 0.45 * ny
        if val > 0.25:
            col = kuro[5]
        elif val > -0.10:
            col = kuro[4]
        elif val > -0.40:
            col = kuro[3]
        else:
            col = kuro[2]
        c.put(x, y, col)

    # Outer outline of the entire octagonal housing
    for x, y in outline_mask_4(housing_all):
        c.put(x, y, kuro[0])

    # Crisp top-front octagonal ridge highlight separating top plane from front face
    c.hline(8, 22, 8, steel[6])
    c.put(23, 8, kuro[5])
    for i in range(1, 5):
        c.put(8 - i, 8 + i, steel[6])
        c.put(23 + i, 8 + i, kuro[4])

    # Bezel rivets on front octagonal corners
    for rx, ry in [(8, 9), (23, 9), (4, 13), (27, 13), (4, 22), (27, 22), (8, 26), (23, 26)]:
        c.put(rx, ry, steel[6] if rx < 20 and ry < 20 else kuro[5])

    # 4. Recessed inner octagonal duct opening (x=6..25, y=11..24)
    duct_mask: set[tuple[int, int]] = set()
    for y in range(10, 26):
        if y < 13:
            cut = 13 - y
        elif y > 22:
            cut = y - 22
        else:
            cut = 0
        for x in range(5 + cut, 26 - cut + 1):
            duct_mask.add((x, y))

    duct_border = outline_mask_4(duct_mask)
    inner_chamber = duct_mask - duct_border

    for x, y in duct_border:
        # Bottom-right inner bezel lip catches subtle top-left light; top-left drops into shadow
        if y == 25 and 10 <= x <= 21:
            c.put(x, y, kuro[3])
        else:
            c.put(x, y, kuro[0])

    for x, y in inner_chamber:
        # Deep dark ventilation tunnel with curved right/bottom inner wall depth
        if x >= 23 or (y >= 23 and x >= 18):
            c.put(x, y, kuro[2])
        elif x >= 21 or y >= 23:
            c.put(x, y, kuro[1])
        else:
            c.put(x, y, ink[0])

    # 5. Three broad copper blades (at ~10:30, ~1:30, and ~6:00) behind the crossbar
    hub_cx, hub_cy = 15.5, 17.8
    blade_specs = [
        (-142.0, 29.0, 8.6, 1),  # Upper-left broad copper paddle
        (-38.0, 29.0, 8.6, 2),   # Upper-right broad copper paddle
        (90.0, 31.0, 7.6, 3),    # Lower-center broad copper paddle
    ]

    for center_deg, half_span, max_r, b_id in blade_specs:
        b_mask: set[tuple[int, int]] = set()
        for x, y in inner_chamber:
            dx = x - hub_cx
            dy = y - hub_cy
            r = math.hypot(dx, dy)
            if 1.2 <= r <= max_r:
                ang = math.degrees(math.atan2(dy, dx))
                diff = (ang - center_deg + 180.0) % 360.0 - 180.0
                # Broaden paddle width even further near the base so it looks sturdy
                eff_span = half_span + (10.0 if r < 3.5 else 0.0)
                if abs(diff) <= eff_span:
                    b_mask.add((x, y))

        b_outline = outline_mask_4(b_mask)
        for x, y in b_mask:
            if (x, y) in b_outline:
                c.put(x, y, orange[0])
            else:
                dx = x - hub_cx
                dy = y - hub_cy
                ang = math.degrees(math.atan2(dy, dx))
                diff = (ang - center_deg + 180.0) % 360.0 - 180.0
                if b_id == 1:
                    # Upper-left blade: top-right edge faces top-left light
                    if diff > 8.0 or y <= 12:
                        col = orange[5] if x <= 12 else orange[4]
                    elif diff > -8.0:
                        col = orange[3]
                    else:
                        col = orange[2]
                elif b_id == 2:
                    # Upper-right blade: upper-left edge faces top-left light
                    if diff < -8.0 or y <= 12:
                        col = orange[5] if x <= 20 else orange[4]
                    elif diff < 8.0:
                        col = orange[3]
                    else:
                        col = orange[2] if x <= 22 else orange[1]
                else:
                    # Bottom blade: left edge faces top-left light, y=20 gets crossbar shadow
                    if y <= 20:
                        col = orange[1]
                    elif x <= 14:
                        col = orange[4]
                    elif x <= 16:
                        col = orange[3]
                    else:
                        col = orange[2] if x == 17 else orange[1]
                c.put(x, y, col)

    # Copper rotor hub behind crossbar
    for x, y in c.ellipse_mask(hub_cx, hub_cy, 2.6, 2.6):
        c.put(x, y, orange[3] if x < 16 else orange[1])

    # 6. Heavy iron crossbar across the front opening (x=4..27, y=16..19) + central bearing boss
    c.hline(4, 27, 16, kuro[0])
    c.hline(4, 27, 17, steel[5])
    c.hline(5, 13, 17, steel[6])
    c.hline(4, 27, 18, kuro[4])
    c.hline(19, 26, 18, kuro[3])
    c.hline(4, 27, 19, kuro[0])
    c.vline(4, 16, 19, kuro[0])
    c.vline(27, 16, 19, kuro[0])

    # End mounting brackets & bolts on crossbar
    c.put(5, 17, steel[6])
    c.put(5, 18, kuro[2])
    c.put(26, 17, kuro[5])
    c.put(26, 18, kuro[1])

    # Heavy central bearing boss on crossbar (x=13..18, y=15..20)
    c.rect(13, 15, 18, 20, kuro[0])
    c.rect(14, 16, 17, 19, kuro[4])
    c.hline(14, 17, 16, steel[6])
    c.vline(14, 16, 18, kuro[5])
    c.hline(14, 17, 19, kuro[2])
    # Brass/steel center axle cap
    c.put(15, 17, yellow[5])
    c.put(16, 17, yellow[4])
    c.put(15, 18, yellow[3])
    c.put(16, 18, yellow[2])

    return c.img


def draw_cable_drum() -> Image.Image:
    """fa-dwarven-cable-drum: 32x32 px."""
    c = Canvas(32, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    kuro = PAL["kuro"]
    steel = PAL["steel"]
    coolwhite = PAL["coolwhite"]
    ink = PAL["ink"]

    cx = 15.5
    flange_rx = 13.8
    flange_ry = 5.7

    # 1. Soft opaque contact shadow under the bottom wooden flange
    shadow_outer = c.ellipse_mask(cx, 25.4, 14.1, 5.3)
    shadow_inner = c.ellipse_mask(cx, 25.2, 12.6, 4.5)
    for x, y in shadow_outer:
        if y >= 26:
            c.put(x, y, ink[0])
    for x, y in shadow_inner:
        if y >= 27:
            c.put(x, y, kuro[0])

    # 2. Lower wooden flange (the broad reel lies flat on this lower wooden flange)
    # Dark outer rim vertical thickness extruded from cy=22.2 down to cy=24.2 (reaches y=29)
    low_rim_mask: set[tuple[int, int]] = set()
    for dy_off in (0.0, 1.0, 2.0):
        low_rim_mask |= c.ellipse_mask(cx, 22.2 + dy_off, flange_rx, flange_ry)

    for x, y in low_rim_mask:
        nx = (x - cx) / flange_rx
        if nx < -0.35:
            col = darkwood[3]
        elif nx < 0.20:
            col = darkwood[2]
        else:
            col = darkwood[1]
        c.put(x, y, col)

    for x, y in outline_mask_4(low_rim_mask):
        c.put(x, y, darkwood[0])

    # Top face of lower wooden flange (visible wooden crescents & dark outer rim ring)
    low_top = c.ellipse_mask(cx, 22.2, flange_rx, flange_ry)
    low_wood_inner = c.ellipse_mask(cx, 22.2, flange_rx - 1.6, flange_ry - 0.8)
    low_top_border = outline_mask_4(low_top)

    for x, y in low_top:
        if (x, y) in low_top_border:
            c.put(x, y, darkwood[0])
        elif (x, y) not in low_wood_inner:
            c.put(x, y, kuro[3] if x < 14 else (kuro[2] if x < 22 else kuro[1]))
        else:
            # Wooden flange shelf visible peeking out beneath the steel cable coils
            if x < 10:
                col = wood[5] if y < 23 else wood[4]
            elif x < 21:
                col = wood[3] if y >= 25 else wood[2]
            else:
                col = wood[2] if y < 23 else wood[1]
            c.put(x, y, col)

    # Rivets along front dark rim of lower flange
    for rx in (7, 12, 19, 24):
        ry = int(round(23.6 + 4.8 * math.sqrt(max(0.0, 1.0 - ((rx - cx) / flange_rx) ** 2))))
        if 0 <= ry < 30:
            c.put(rx, ry, kuro[4] if rx < 16 else kuro[3])

    # 3. Thick silver steel cable coils wound tightly between the dark rims (x=5..26)
    coil_rx = 10.8
    for x in range(5, 27):
        dx = (x - cx) / coil_rx
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        drop = 3.8 * arc
        y_top = int(round(11.6 + drop))
        y_bot = int(round(21.6 + drop))

        for y in range(y_top, y_bot + 1):
            rel = y - (11.6 + drop)  # 0.0 .. 10.0 across 3 thick coils
            coil_idx = 0 if rel < 3.4 else (1 if rel < 6.8 else 2)
            in_groove = (3.0 <= rel <= 3.7) or (6.4 <= rel <= 7.1)

            # Scalloped outer contour on left/right sides so each thick coil bulges distinctly
            if x in (5, 26):
                if in_groove:
                    continue
                c.put(x, y, steel[0])
                continue
            if x in (6, 25) and in_groove:
                c.put(x, y, steel[0])
                continue

            if y == y_bot:
                c.put(x, y, steel[0])
                continue

            if in_groove:
                g_col = steel[2] if (9 <= x <= 13) else (steel[1] if x < 20 else steel[0])
                c.put(x, y, g_col)
                continue

            # Base cylindrical silver shading with strong top-left specular gleam
            if x <= 7:
                shade = 3 if x == 6 else 4
            elif x <= 13:
                shade = 6  # Bright silver highlight zone
            elif x <= 17:
                shade = 5
            elif x <= 21:
                shade = 4 if x <= 19 else 3
            else:
                shade = 2 if x <= 23 else 1

            # Local roundness across each thick 3px cable coil + diagonal wire strand twist
            coil_center = 1.7 if coil_idx == 0 else (5.1 if coil_idx == 1 else 8.5)
            local_pos = rel - coil_center
            twist = (x + y + coil_idx) % 3

            if local_pos < -0.5 and shade >= 4:
                shade = min(6, shade + 1)
            elif local_pos > 0.7:
                shade = max(1, shade - 1)

            if twist == 0:
                shade = max(1, shade - 1)

            # Overhang cast shadow directly beneath the upper disc's dark rim
            if rel < 1.3:
                shade = max(1, shade - 2)

            if shade >= 6 and 9 <= x <= 12 and local_pos <= 0.2 and twist != 0 and rel >= 1.3:
                col = coolwhite[5]
            else:
                col = steel[min(6, max(1, shade))]
            c.put(x, y, col)

    # Small bolted iron cable clamp securing the coil end on front-left
    c.rect(9, 22, 11, 24, kuro[1])
    c.put(9, 22, kuro[4])
    c.put(10, 23, steel[6])

    # 4. Upper wooden disc with dark iron-bound rim (y=2..15) and square axle hole
    up_cy = 8.0
    up_rim_mask: set[tuple[int, int]] = set()
    for dy_off in (0.0, 1.0, 2.0):
        up_rim_mask |= c.ellipse_mask(cx, up_cy + dy_off, flange_rx, flange_ry)

    for x, y in up_rim_mask:
        nx = (x - cx) / flange_rx
        if nx < -0.35:
            col = darkwood[3] if (x + y) % 4 != 0 else kuro[3]
        elif nx < 0.20:
            col = darkwood[2]
        else:
            col = darkwood[1]
        c.put(x, y, col)

    for x, y in outline_mask_4(up_rim_mask):
        c.put(x, y, darkwood[0])

    # Rivets along front dark rim of upper disc
    for rx in (6, 11, 16, 21, 25):
        ry = int(round(up_cy + 1.2 + 5.0 * math.sqrt(max(0.0, 1.0 - ((rx - cx) / flange_rx) ** 2))))
        if 0 <= ry < 17:
            c.put(rx, ry, kuro[5] if rx < 15 else kuro[3])

    # Upper disc top plane
    up_top = c.ellipse_mask(cx, up_cy, flange_rx, flange_ry)
    up_wood = c.ellipse_mask(cx, up_cy, flange_rx - 1.8, flange_ry - 0.9)
    up_top_border = outline_mask_4(up_top)
    up_wood_border = outline_mask_4(up_wood)

    for x, y in up_top:
        if (x, y) in up_top_border:
            c.put(x, y, darkwood[0])
        elif (x, y) not in up_wood:
            # Dark outer rim framing the upper wooden disc
            if x < 15 and y < 9:
                c.put(x, y, kuro[3])
            elif x < 22:
                c.put(x, y, darkwood[2])
            else:
                c.put(x, y, darkwood[1])
        else:
            # Warm wooden planks lit from top-left
            diag = (x - 4) + (y - 3) * 1.6
            if diag < 11.0:
                col = cedar[5] if (x + y) % 5 == 0 else wood[6]
            elif diag < 20.0:
                col = wood[5]
            elif diag < 27.0:
                col = wood[4]
            else:
                col = wood[3]

            # Horizontal plank seams & subtle wood grain
            if y in (5, 8, 11):
                col = wood[3] if x < 16 else wood[2]
            elif y in (6, 9) and x < 18 and (x % 4 != 0):
                col = cedar[5] if y == 6 else wood[6]
            elif (x * 3 + y * 5) % 11 == 0 and diag >= 11.0:
                col = wood[4] if col == wood[5] else wood[3]

            if (x, y) in up_wood_border:
                col = wood[2] if x >= 16 or y >= 9 else wood[4]
            c.put(x, y, col)

    # Four recessed tie-bolt heads on the wooden flange
    for bx, by in [(8, 6), (23, 6), (8, 10), (23, 10)]:
        c.put(bx, by, kuro[4] if bx < 16 else kuro[3])
        c.put(bx + 1, by, kuro[1])

    # 5. Square axle hole in the center of the upper wooden disc (x=12..19, y=5..10)
    # Iron reinforcing square plate framing the square cutout
    c.rect(11, 5, 20, 11, kuro[2])
    c.hline(11, 19, 5, kuro[5])
    c.vline(11, 5, 10, kuro[4])
    c.hline(11, 20, 11, kuro[1])
    c.vline(20, 6, 11, kuro[1])

    # Crisp 6x4 square axle hole (x=13..18, y=6..9) with 3D inner shaft wall depth
    c.rect(12, 6, 19, 10, kuro[0])
    for hy in range(7, 10):
        for hx in range(13, 19):
            if hx == 18:
                # Right inner wall of square shaft catches angled top-left light
                c.put(hx, hy, wood[3] if hy == 8 else darkwood[3])
            elif hx == 17 and hy >= 8:
                c.put(hx, hy, darkwood[2])
            else:
                # Deep square shaft shadow
                c.put(hx, hy, ink[0] if (hx + hy) % 2 == 0 else darkwood[0])
    # Bright catchlight on the bottom-front inner lip of the square hole
    c.hline(12, 19, 10, kuro[5])
    c.put(19, 10, kuro[4])

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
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
                        f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite is completely transparent")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(16034)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-dwarven-pouring-ladle", (48, 32), draw_pouring_ladle()),
        ("fa-dwarven-ventilation-fan", (32, 32), draw_ventilation_fan()),
        ("fa-dwarven-cable-drum", (32, 32), draw_cable_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()