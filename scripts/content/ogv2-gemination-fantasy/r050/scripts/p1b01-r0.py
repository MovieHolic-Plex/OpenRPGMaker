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


PALETTE: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in colors] for ramp, colors in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (rgba[0], rgba[1], rgba[2]) for colors in PALETTE.values() for rgba in colors
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = rgba

    def hline(self, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, rgba)

    def vline(self, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, rgba)

    def rect(self, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
        for y in range(y0, y1 + 1):
            self.hline(x0, x1, y, rgba)

    def poly(
        self,
        pts: list[tuple[int, int]],
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_broad_corked_bottle(
    c: Canvas, x0: int, x1: int, y_top: int, liquid_ramp: str
) -> None:
    w = x1 - x0 + 1
    cx0 = x0 + 1
    cx1 = x1 - 1

    # Cork stopper top plane (3/4 top ellipse) & cylinder
    c.hline(cx0 + 1, cx1 - 1, y_top, col("cedar", 0))
    c.set(cx0, y_top + 1, col("cedar", 0))
    c.set(cx1, y_top + 1, col("cedar", 0))
    for x in range(cx0 + 1, cx1):
        shade = 6 if x <= (cx0 + cx1) // 2 else 5
        c.set(x, y_top + 1, col("cedar", shade))

    for dy in (2, 3):
        y = y_top + dy
        c.set(cx0, y, col("cedar", 0))
        c.set(cx1, y, col("cedar", 0))
        inner_w = cx1 - cx0 - 1
        for i in range(inner_w):
            x = cx0 + 1 + i
            if i == 0:
                s = 5 if dy == 2 else 4
            elif i == inner_w - 1:
                s = 2
            else:
                s = 4 if dy == 2 else 3
            c.set(x, y, col("cedar", s))
    # Subtle cork pore texture
    c.set(cx0 + 2, y_top + 3, col("cedar", 2))

    # Broad thick glass mouth flange (3/4 rim wrapping cork base)
    y_rim = y_top + 3
    c.set(x0, y_rim + 1, col("glass", 0))
    c.set(x1, y_rim + 1, col("glass", 0))
    c.set(x0 + 1, y_rim + 1, col("glass", 6))
    c.hline(cx0 + 1, cx1 - 1, y_rim + 1, col("cedar", 0))
    c.set(x1 - 1, y_rim + 1, col("glass", 3))

    # Front lip thickness of broad bottle rim
    y_lip = y_top + 5
    c.set(x0, y_lip, col("glass", 0))
    c.set(x1, y_lip, col("glass", 0))
    for i, x in enumerate(range(x0 + 1, x1)):
        if i == 0:
            s = 6
        elif i == 1:
            s = 5
        elif i < w - 3:
            s = 4
        else:
            s = 2
        c.set(x, y_lip, col("glass", s))

    # Underside bevel of flange
    y_ulip = y_top + 6
    c.set(x0, y_ulip, col("glass", 0))
    c.set(x1, y_ulip, col("glass", 0))
    for i, x in enumerate(range(x0 + 1, x1)):
        s = 3 if i < 2 else (2 if i < w - 3 else 1)
        c.set(x, y_ulip, col("glass", s))

    # Broad cylindrical bottle neck
    for y in (y_top + 7, y_top + 8, y_top + 9):
        c.set(cx0, y, col("glass", 0))
        c.set(cx1, y, col("glass", 0))
        inner_w = cx1 - cx0 - 1
        for i in range(inner_w):
            x = cx0 + 1 + i
            if i == 0:
                s = 6  # Crisp top-left vertical glass specular streak
            elif i == 1:
                s = 4
            elif i < inner_w - 1:
                s = 3
            else:
                s = 2
            c.set(x, y, col("glass", s))

    # Flaring bottle shoulder descending into the satchel mouth
    for dy, y in enumerate(range(y_top + 10, y_top + 14)):
        c.set(x0, y, col("glass", 0))
        c.set(x1, y, col("glass", 0))
        for i, x in enumerate(range(x0 + 1, x1)):
            if dy == 0:
                s = 6 if i == 0 else (5 if i == 1 else (4 if i < w - 3 else 2))
                c.set(x, y, col("glass", s))
            else:
                if i == 0:
                    c.set(x, y, col("glass", 5))
                elif i == w - 2:
                    c.set(x, y, col("glass", 2))
                else:
                    # Potion liquid visible inside lower shoulder
                    ls = 4 if i == 1 else (3 if i == 2 else 2)
                    c.set(x, y, col(liquid_ramp, ls))


def build_potion_travel_satchel() -> Image.Image:
    random.seed(101)
    c = Canvas(32, 32)

    # 1. Soft opaque contact shadow beneath freestanding satchel and front flap
    c.hline(3, 28, 28, col("ink", 1))
    c.hline(5, 26, 28, col("ink", 0))
    c.hline(3, 28, 29, col("ink", 1))
    c.hline(5, 26, 29, col("ink", 0))
    c.hline(6, 25, 30, col("ink", 1))
    c.hline(9, 22, 30, col("ink", 0))

    # 2. Satchel open mouth back rim & dark interior cavity (3/4 top plane)
    c.hline(4, 27, 8, col("brick", 0))
    for x in range(4, 28):
        c.set(x, 9, col("brick", 4 if x < 18 else 3))
    c.poly([(4, 10), (27, 10), (28, 15), (3, 15)], fill=col("darkwood", 0))
    # Subtle leather interior dividers between the 3 bottle slots
    c.vline(11, 10, 14, col("darkwood", 2))
    c.vline(20, 10, 14, col("darkwood", 2))

    # Left & right satchel mouth gusset rims sloping forward
    for i, y in enumerate(range(9, 14)):
        lx = 3 - (1 if i >= 2 else 0)
        rx = 28 + (1 if i >= 2 else 0)
        c.set(lx, y, col("brick", 0))
        c.set(lx + 1, y, col("brick", 5))
        c.set(rx, y, col("brick", 0))
        c.set(rx - 1, y, col("brick", 3))

    # 3. Three broad corked bottle necks rising above the mouth
    draw_broad_corked_bottle(c, 4, 10, 3, "red")
    draw_broad_corked_bottle(c, 12, 19, 2, "green")
    draw_broad_corked_bottle(c, 21, 27, 3, "orange")

    # 4. Freestanding russet satchel side gussets & lower body
    for y in range(13, 28):
        bulge = 1 if 16 <= y <= 25 else 0
        lx = 3 - bulge
        rx = 28 + bulge
        c.hline(lx, rx, y, col("brick", 3))
        c.set(lx, y, col("brick", 0))
        c.set(rx, y, col("brick", 0))
        # Left lit gusset cheek
        c.set(lx + 1, y, col("brick", 5 if y < 21 else 4))
        c.set(lx + 2, y, col("brick", 4 if y < 23 else 3))
        # Right shaded gusset cheek
        c.set(rx - 1, y, col("brick", 1 if y > 20 else 2))
        c.set(rx - 2, y, col("brick", 2 if y > 18 else 3))
    c.hline(4, 27, 27, col("brick", 1))
    c.hline(4, 27, 28, col("brick", 0))

    # Small brass side strap rings on gussets
    c.set(2, 16, col("yellow", 0))
    c.set(3, 16, col("yellow", 5))
    c.set(3, 17, col("yellow", 3))
    c.set(29, 16, col("yellow", 0))
    c.set(28, 16, col("yellow", 3))
    c.set(28, 17, col("yellow", 2))

    # 5. Scalloped front mouth of the russet satchel cradling the 3 broad necks
    scallop_y = {
        3: 12,
        4: 13,
        5: 14,
        6: 15,
        7: 15,
        8: 15,
        9: 14,
        10: 13,
        11: 12,
        12: 13,
        13: 14,
        14: 15,
        15: 15,
        16: 15,
        17: 15,
        18: 14,
        19: 13,
        20: 12,
        21: 13,
        22: 14,
        23: 15,
        24: 15,
        25: 15,
        26: 14,
        27: 13,
        28: 12,
    }
    for x, sy in scallop_y.items():
        # Clear any bottle pixels below the front scalloped wall
        for y in range(sy + 2, 18):
            base_s = 4 if x < 12 else (3 if x < 21 else 2)
            c.set(x, y, col("brick", base_s))
        # Crisp dark russet contour on scalloped rim
        c.set(x, sy, col("brick", 0))
        # Rolled russet piping highlight immediately below contour
        prev_y = scallop_y.get(x - 1, sy)
        if sy > prev_y or x < 15:
            pipe_s = 6 if x < 20 else 5
        else:
            pipe_s = 5 if x < 16 else 4
        c.set(x, sy + 1, col("brick", pipe_s))

    # 6. Stiff leather flap folded down in front
    # Top fold crease & forward-angled top bevel ridge
    c.hline(5, 26, 17, col("brick", 1))
    c.set(5, 17, col("brick", 0))
    c.set(26, 17, col("brick", 0))

    c.set(5, 18, col("brick", 0))
    c.set(26, 18, col("brick", 0))
    for x in range(6, 26):
        c.set(x, 18, col("brick", 6 if x < 18 else 5))

    # Rigid planar flap slab angling slightly forward toward bottom
    for y in range(19, 27):
        fx0 = 4 if 20 <= y <= 25 else 5
        fx1 = 27 if 20 <= y <= 25 else 26
        c.set(fx0, y, col("brick", 0))
        c.set(fx1, y, col("brick", 0))
        # Drop shadow cast onto satchel gusset beside stiff flap
        if fx1 < 28:
            c.set(fx1 + 1, y, col("brick", 1))
        for x in range(fx0 + 1, fx1):
            diag = (x - 5) + (y - 19) * 2
            if diag < 12:
                s = 5
            elif diag < 23:
                s = 4
            elif diag < 30:
                s = 3
            else:
                s = 2
            c.set(x, y, col("brick", s))
        # Thick stiff cut-leather right bevel
        c.set(fx1 - 1, y, col("brick", 2))

    # Chamfered stiff lower edge of folded-down flap
    c.hline(6, 25, 26, col("brick", 2))
    c.set(5, 26, col("brick", 0))
    c.set(26, 26, col("brick", 0))
    c.hline(6, 25, 27, col("brick", 0))
    for x in range(7, 25):
        c.set(x, 26, col("brick", 3 if x < 16 else 2))

    # Saddle-stitching inset along the stiff folded flap perimeter
    for sy in (20, 22, 24):
        c.set(6, sy, col("brick", 6))
        c.set(25, sy, col("brick", 4))
    for sx in (8, 10, 12, 19, 21, 23):
        c.set(sx, 25, col("brick", 5 if sx < 16 else 4))

    # Brass closing clasp & strap tongue pointing downward at flap tip
    c.rect(14, 24, 17, 26, col("brick", 4))
    c.vline(13, 24, 26, col("brick", 1))
    c.vline(18, 24, 26, col("brick", 1))
    c.rect(13, 26, 18, 28, col("yellow", 0))
    c.set(14, 26, col("yellow", 5))
    c.set(15, 26, col("yellow", 4))
    c.set(16, 26, col("yellow", 4))
    c.set(17, 26, col("yellow", 3))
    c.set(14, 27, col("yellow", 4))
    c.set(15, 27, col("brick", 4))
    c.set(16, 27, col("brick", 3))
    c.set(17, 27, col("yellow", 2))
    c.hline(14, 17, 28, col("yellow", 0))

    return c.img


def draw_forked_root_tip(
    c: Canvas, x_left: int, x_notch: int, x_right: int, lit_boost: int
) -> None:
    # Left prong (y=0..1)
    c.set(x_left, 0, col("wood", 0))
    if x_notch - 1 > x_left:
        c.set(x_left + 1, 0, col("wood", min(6, 4 + lit_boost)))
    c.set(x_left, 1, col("wood", 0))
    for x in range(x_left + 1, x_notch):
        c.set(x, 1, col("wood", min(6, 4 + lit_boost)))
    c.set(x_notch, 1, col("wood", 0))

    # Right prong (y=0..1)
    if x_right - 1 > x_notch:
        c.set(x_right - 1, 0, col("wood", max(2, 3 + lit_boost)))
    c.set(x_right, 0, col("wood", 0))
    for x in range(x_notch + 1, x_right):
        c.set(x, 1, col("wood", max(2, 3 + lit_boost)))
    c.set(x_right, 1, col("wood", 0))

    # Y-junction stem merging into bundle back (y=2..3)
    sx0 = x_left + 1
    sx1 = x_right
    for y in (2, 3):
        c.set(sx0 - 1, y, col("wood", 0))
        c.set(sx1, y, col("wood", 0))
        for i, x in enumerate(range(sx0, sx1)):
            s = min(6, 5 + lit_boost) if i == 0 else max(2, 3 + lit_boost)
            c.set(x, y, col("wood", s))


def draw_blunt_cut_end(c: Canvas, x0: int, y0: int, w: int, h: int, shade_shift: int) -> None:
    x1 = x0 + w - 1
    y1 = y0 + h - 1
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            is_corner = (x in (x0, x1)) and (y in (y0, y1))
            if is_corner:
                continue
            is_border = x in (x0, x1) or y in (y0, y1)
            if is_border:
                # Bark rim on top/outer edge, dark yellow cortex on inner rim
                c.set(x, y, col("wood", 0) if y == y0 else col("yellow", 0))
            else:
                dx = x - (x0 + 1)
                dy = y - (y0 + 1)
                if dx == 0 and dy == 0:
                    s = max(3, 5 - shade_shift)
                elif dx + dy <= 1:
                    s = max(2, 4 - shade_shift)
                else:
                    s = max(2, 3 - shade_shift)
                c.set(x, y, col("yellow", s))


def build_licorice_root_stack() -> Image.Image:
    random.seed(202)
    c = Canvas(32, 16)

    # 1. Ground contact shadow under broad bundle
    c.hline(3, 28, 14, col("ink", 1))
    c.hline(5, 26, 14, col("ink", 0))
    c.hline(5, 26, 15, col("ink", 1))
    c.hline(8, 23, 15, col("ink", 0))

    # 2. Forked root tips projecting along the back (y=0..3)
    forks = [
        (1, 3, 5, 1),
        (6, 8, 10, 1),
        (11, 13, 15, 0),
        (16, 18, 20, 0),
        (21, 23, 25, -1),
        (26, 28, 30, -1),
    ]
    for xl, xn, xr, boost in forks:
        draw_forked_root_tip(c, xl, xn, xr, boost)

    # 3. Broad bundle of crooked brown licorice roots (3/4 top plane y=3..11)
    root_tracks = [3, 7, 11, 15, 19, 23, 27]
    for y in range(3, 12):
        left_bound = 2 if y >= 5 else 3
        right_bound = 29 if y >= 5 else 28
        c.hline(left_bound, right_bound, y, col("wood", 3))
        c.set(left_bound, y, col("wood", 0))
        c.set(right_bound, y, col("wood", 0))

        # Crooked front-to-back bark ridges and dark crevices
        wiggle = (1 if (y % 3 == 1) else (-1 if y % 3 == 2 else 0))
        for idx, rx in enumerate(root_tracks):
            cx = rx + (wiggle if idx % 2 == 0 else -wiggle)
            lit = 1 if idx < 3 else (0 if idx < 5 else -1)
            c.set(cx - 1, y, col("wood", min(6, 5 + lit)))
            c.set(cx, y, col("wood", max(2, 4 + lit)))
            if cx + 1 < right_bound:
                c.set(cx + 1, y, col("wood", max(1, 2 + lit)))
            if cx + 2 < right_bound:
                c.set(cx + 2, y, col("wood", 0 if y % 2 == 0 else 1))

    # 4. One ochre strap arching snugly across the middle of the broad bundle
    for x in range(3, 29):
        if 10 <= x <= 21:
            sy = 4
            th = 2
        elif 6 <= x <= 9 or 22 <= x <= 25:
            sy = 5
            th = 2
        elif x in (4, 5, 26, 27):
            sy = 6
            th = 3
        else:
            sy = 7
            th = 4

        # Pinch shadow in brown bark directly behind and in front of strap
        if sy - 1 >= 3:
            c.set(x, sy - 1, col("wood", 1))
        if sy + th + 2 <= 11:
            c.set(x, sy + th + 2, col("wood", 1))

        # Ochre strap dark outlines (orange[0]) & shaded ochre body (orange[1..5])
        c.set(x, sy, col("orange", 0))
        c.set(x, sy + th + 1, col("orange", 0))
        for dy in range(1, th + 1):
            if x in (3, 28):
                s = 3 if x == 3 else 1
            elif x < 11:
                s = 5 if dy == 1 else 4
            elif x < 20:
                s = 4 if dy == 1 else 3
            elif x < 26:
                s = 3 if dy == 1 else 2
            else:
                s = 2 if dy == 1 else 1
            c.set(x, sy + dy, col("orange", s))
        if x in (3, 28):
            c.vline(x, sy, sy + th + 1, col("orange", 0))

    # Cinched ochre keeper loop on top-left of strap
    c.vline(13, 4, 7, col("orange", 0))
    c.vline(16, 4, 7, col("orange", 0))
    c.hline(14, 15, 4, col("orange", 0))
    c.hline(14, 15, 5, col("orange", 5))
    c.hline(14, 15, 6, col("orange", 4))
    c.hline(14, 15, 7, col("orange", 0))

    # 5. Blunt yellow cut ends facing forward in a 2-tier crooked stack (y=8..14)
    upper_cuts = [
        (4, 8, 4, 4, 0),
        (8, 7, 5, 4, 0),
        (13, 8, 4, 4, 0),
        (17, 7, 5, 4, 1),
        (22, 8, 5, 4, 1),
    ]
    lower_cuts = [
        (2, 10, 5, 4, 0),
        (6, 11, 5, 4, 0),
        (11, 10, 5, 4, 0),
        (15, 11, 5, 4, 0),
        (20, 10, 5, 4, 1),
        (24, 11, 5, 4, 1),
    ]
    for x0, y0, w, h, sh in upper_cuts:
        draw_blunt_cut_end(c, x0, y0, w, h, sh)
    for x0, y0, w, h, sh in lower_cuts:
        draw_blunt_cut_end(c, x0, y0, w, h, sh)

    # Pith grain dots inside larger front cut faces for unmistakable cut-root detail
    for px_x, px_y in [(4, 12), (8, 13), (13, 12), (17, 13), (22, 12), (26, 13), (10, 9), (19, 9)]:
        c.set(px_x, px_y, col("yellow", 2))

    return c.img


def draw_petal_fan(c: Canvas, cx: int, cy: int, lit: int) -> None:
    # Small ruffled 4x3 overlapping poppy petal lobe
    top_s = min(5, max(2, 4 + lit))
    mid_s = min(4, max(2, 3 + lit))
    low_s = min(3, max(1, 1 + lit))
    c.hline(cx - 1, cx + 1, cy - 1, col("red", top_s))
    c.hline(cx - 2, cx + 1, cy, col("red", mid_s))
    c.set(cx - 2, cy, col("red", top_s))
    c.hline(cx - 1, cx + 1, cy + 1, col("red", low_s))


def build_poppy_petal_hopper() -> Image.Image:
    random.seed(303)
    c = Canvas(32, 32)

    # 1. Soft opaque contact shadows under two splayed feet and open chute
    # Left foot shadow
    c.hline(2, 7, 29, col("ink", 1))
    c.hline(3, 6, 29, col("ink", 0))
    c.hline(3, 6, 30, col("ink", 1))
    # Center shadow under suspended open chute
    c.hline(12, 19, 29, col("ink", 1))
    c.hline(14, 17, 29, col("ink", 0))
    c.hline(13, 18, 30, col("ink", 1))
    c.set(15, 29, col("red", 3))  # Fallen scarlet petal under chute
    # Right foot shadow
    c.hline(24, 29, 29, col("ink", 1))
    c.hline(25, 28, 29, col("ink", 0))
    c.hline(25, 28, 30, col("ink", 1))

    # 2. Back & side perspective bars of the square birch hopper mouth (y=6..12)
    c.hline(5, 26, 6, col("cream", 0))
    c.hline(5, 26, 7, col("cream", 4))
    for i, y in enumerate(range(7, 13)):
        lx = 5 - (i // 2)
        rx = 26 + (i // 2)
        # Left square mouth rim bar
        c.set(lx, y, col("cream", 0))
        c.set(lx + 1, y, col("cream", 6))
        c.set(lx + 2, y, col("cream", 5))
        c.set(lx + 3, y, col("cream", 0))
        # Right square mouth rim bar
        c.set(rx, y, col("cream", 0))
        c.set(rx - 1, y, col("cream", 3))
        c.set(rx - 2, y, col("cream", 4))
        c.set(rx - 3, y, col("cream", 0))

    # 3. Scarlet poppy petals heaped high above the square mouth (y=2..11)
    petal_top = {
        6: 7,
        7: 6,
        8: 4,
        9: 4,
        10: 4,
        11: 3,
        12: 2,
        13: 2,
        14: 2,
        15: 3,
        16: 3,
        17: 2,
        18: 3,
        19: 3,
        20: 4,
        21: 4,
        22: 5,
        23: 5,
        24: 6,
        25: 7,
    }
    for x, py in petal_top.items():
        for y in range(py + 1, 12):
            base = 4 if x < 13 else (3 if x < 20 else 2)
            c.set(x, y, col("red", base))

    # Layer ruffled overlapping poppy petals inside the mound
    fans = [
        (10, 5, 1),
        (14, 4, 1),
        (18, 4, 0),
        (22, 6, -1),
        (8, 7, 1),
        (12, 6, 1),
        (16, 6, 0),
        (20, 7, 0),
        (23, 8, -1),
        (9, 9, 1),
        (13, 8, 0),
        (17, 9, 0),
        (21, 9, -1),
        (11, 10, 0),
        (15, 10, 0),
        (19, 10, -1),
    ]
    for fx, fy, flit in fans:
        draw_petal_fan(c, fx, fy, flit)

    # Re-apply crisp dark crimson outline (red[0]) along upper silhouette of heap
    for x, py in petal_top.items():
        c.set(x, py, col("red", 0))
        if x == 6 or x == 25:
            c.vline(x, py, 9, col("red", 0))
        # Sunlit top-left ruffled glints right below upper outline
        if 8 <= x <= 18 and py + 1 <= 6:
            c.set(x, py + 1, col("red", 5 if x < 15 else 4))

    # 4. Front horizontal bar of the square birch mouth (y=11..14, x=3..28)
    c.hline(3, 28, 11, col("cream", 0))
    for x in range(4, 28):
        top_s = 6 if x < 15 else (5 if x < 23 else 4)
        front_s = 4 if x < 16 else (3 if x < 24 else 2)
        c.set(x, 12, col("cream", top_s))
        c.set(x, 13, col("cream", front_s))
    c.vline(3, 11, 14, col("cream", 0))
    c.vline(28, 11, 14, col("cream", 0))
    c.hline(3, 28, 14, col("cream", 0))
    # Corner mortise joinery lines & birch bark lenticel flecks on front rim
    c.vline(6, 12, 13, col("cream", 2))
    c.vline(25, 12, 13, col("cream", 2))
    c.hline(9, 10, 13, col("cream", 1))
    c.hline(20, 21, 13, col("cream", 1))
    # One stray scarlet petal spilling slightly onto the front inner birch lip
    c.hline(12, 14, 11, col("red", 4))
    c.set(13, 12, col("red", 3))

    # 5. Two sturdy splayed birch feet framing the narrowing funnel & open chute
    for i, y in enumerate(range(15, 29)):
        # Splay outward smoothly from x=4..7 / 24..27 at y=15 to x=2..6 / 25..29 at y=28
        shift = (i + 2) // 5
        lx0 = 4 - shift
        lx1 = lx0 + (4 if y >= 27 else 3)
        rx1 = 27 + shift
        rx0 = rx1 - (4 if y >= 27 else 3)

        # Left splayed foot (lit from top-left)
        c.set(lx0, y, col("cream", 0))
        c.set(lx1, y, col("cream", 0))
        for x in range(lx0 + 1, lx1):
            s = 6 if x == lx0 + 1 and y < 23 else (5 if x == lx0 + 1 else 4)
            c.set(x, y, col("cream", s))

        # Right splayed foot (shaded right)
        c.set(rx0, y, col("cream", 0))
        c.set(rx1, y, col("cream", 0))
        for x in range(rx0 + 1, rx1):
            s = 3 if x == rx0 + 1 else (2 if x < rx1 - 1 else 1)
            c.set(x, y, col("cream", s))

    # Planted bottom soles of the two splayed feet at y=28
    c.hline(2, 6, 28, col("cream", 0))
    c.hline(25, 29, 28, col("cream", 0))

    # Horizontal stretcher braces tying splayed legs to the lower hopper throat (y=21..22)
    c.hline(6, 11, 20, col("cream", 0))
    c.hline(6, 11, 21, col("cream", 4))
    c.hline(6, 11, 22, col("cream", 0))

    c.hline(20, 25, 20, col("cream", 0))
    c.hline(20, 25, 21, col("cream", 2))
    c.hline(20, 25, 22, col("cream", 0))

    # 6. Narrowing 3-plane birch hopper funnel (y=15..22)
    funnel_bounds = [
        (6, 25),
        (7, 24),
        (8, 23),
        (9, 22),
        (10, 21),
        (10, 21),
        (11, 20),
        (12, 19),
    ]
    for dy, (fx0, fx1) in enumerate(funnel_bounds):
        y = 15 + dy
        c.set(fx0, y, col("cream", 0))
        c.set(fx1, y, col("cream", 0))
        for x in range(fx0 + 1, fx1):
            if x <= fx0 + 2:
                # Lit left angled side cheek
                s = 5 if dy > 0 else 4
            elif x >= fx1 - 2:
                # Shaded right angled side cheek
                s = 1 if x == fx1 - 1 else 2
            else:
                # Front trapezoidal birch face with top lip cast shadow
                if dy == 0:
                    s = 2
                else:
                    s = 4 if (x + dy) < 22 else 3
            c.set(x, y, col("cream", s))

    # Characteristic birch horizontal bark/grain flecks on funnel face
    c.hline(12, 13, 17, col("cream", 1))
    c.hline(17, 18, 18, col("cream", 1))
    c.hline(14, 15, 20, col("cream", 1))

    # 7. Short open chute at bottom center (y=23..27, suspended between splayed feet)
    # Birch throat collar at y=23
    c.set(11, 23, col("cream", 0))
    c.set(20, 23, col("cream", 0))
    for x in range(12, 20):
        c.set(x, 23, col("cream", 5 if x < 15 else (4 if x < 18 else 2)))

    # Open-front birch spout cheeks & dark hollow discharge channel (y=24..27)
    for y in range(24, 28):
        c.set(12, y, col("cream", 0))
        c.set(19, y, col("cream", 0))
        if y < 27:
            c.set(13, y, col("cream", 5))
            c.set(18, y, col("cream", 2))
        else:
            c.set(13, y, col("cream", 0))
            c.set(18, y, col("cream", 0))

    # Deep hollow chute interior with scarlet petals emerging from the open spout
    c.hline(14, 17, 24, col("ink", 0))
    c.set(14, 25, col("ink", 0))
    c.set(15, 25, col("red", 4))
    c.set(16, 25, col("red", 2))
    c.set(17, 25, col("ink", 0))

    c.set(14, 26, col("red", 3))
    c.set(15, 26, col("red", 5))
    c.set(16, 26, col("red", 3))
    c.set(17, 26, col("cream", 1))

    c.set(14, 27, col("cream", 0))
    c.set(15, 27, col("red", 3))
    c.set(16, 27, col("red", 1))
    c.set(17, 27, col("cream", 0))

    return c.img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: pixel {idx} has non-binary alpha {a}")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            raise ValueError(
                f"{sprite_id}: pixel {idx} color #{r:02x}{g:02x}{b:02x} not in locked palette"
            )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-potion-travel-satchel", (32, 32), build_potion_travel_satchel()),
        ("fa-licorice-root-stack", (32, 16), build_licorice_root_stack()),
        ("fa-poppy-petal-hopper", (32, 32), build_poppy_petal_hopper()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()