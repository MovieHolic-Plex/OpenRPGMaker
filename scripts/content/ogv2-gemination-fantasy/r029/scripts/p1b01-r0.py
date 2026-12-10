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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


ALLOWED_RGB: set[tuple[int, int, int]] = set()
for _ramp in PALETTE.values():
    for _hex in _ramp:
        _r, _g, _b, _ = hex_to_rgba(_hex)
        ALLOWED_RGB.add((_r, _g, _b))


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x: int, y: int, color_hex: str) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = hex_to_rgba(color_hex)

    def get_alpha(self, x: int, y: int) -> int:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y][3]
        return 0

    def hline(self, x1: int, x2: int, y: int, color_hex: str) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, color_hex)

    def vline(self, x: int, y1: int, y2: int, color_hex: str) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, color_hex)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color_hex: str) -> None:
        for y in range(min(y1, y2), max(y1, y2) + 1):
            self.hline(x1, x2, y, color_hex)

    def line(self, x0: int, y0: int, x1: int, y1: int, color_hex: str) -> None:
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.put(x0, y0, color_hex)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def poly(self, pts: list[tuple[int, int]], color_hex: str) -> None:
        self.draw.polygon(pts, fill=hex_to_rgba(color_hex))

    def ellipse_fill(self, cx: float, cy: float, rx: float, ry: float, color_hex: str) -> None:
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            for x in range(x_min, x_max + 1):
                nx = (x - cx) / rx
                ny = (y - cy) / ry
                if nx * nx + ny * ny <= 1.0:
                    self.put(x, y, color_hex)


def draw_triangular_loaf(
    c: PixelCanvas,
    peak_x: float,
    peak_y: int,
    base_y: int,
    half_w: float,
) -> None:
    fw = PALETTE["floorwood"]
    cr = PALETTE["cream"]
    height = max(1, base_y - peak_y)

    for y in range(peak_y, base_y + 1):
        t = (y - peak_y) / height
        cur_hw = half_w * (0.72 * t + 0.28 * (t ** 0.78))
        xl = int(round(peak_x - cur_hw))
        xr = int(round(peak_x + cur_hw))
        if y == peak_y:
            c.put(int(round(peak_x)), y, fw[0])
            continue
        for x in range(xl, xr + 1):
            if x == xl or x == xr:
                c.put(x, y, fw[0])
            elif y == peak_y + 1:
                c.put(x, y, fw[5] if x <= peak_x else fw[0])
            elif x == xl + 1:
                c.put(x, y, cr[4] if t < 0.55 else fw[5])
            elif x == xl + 2 and (xr - xl) >= 5:
                c.put(x, y, fw[5])
            elif x == xr - 1:
                c.put(x, y, fw[2] if t < 0.6 else fw[1])
            elif x == xr - 2 and (xr - xl) >= 6:
                c.put(x, y, fw[3])
            else:
                c.put(x, y, fw[4] if x <= peak_x + 0.5 else fw[3])

    # Crispy golden slash score marks across the front baked face
    px_i = int(round(peak_x))
    for dy, sx_off in ((4, -1), (7, -2), (10, -2)):
        sy = peak_y + dy
        if sy + 1 < base_y:
            c.put(px_i + sx_off, sy, cr[5])
            c.put(px_i + sx_off + 1, sy + 1, cr[4])
            c.put(px_i + sx_off, sy + 1, fw[2])


def build_bread_basket() -> Image.Image:
    c = PixelCanvas(32, 32)
    ink = PALETTE["ink"]
    straw = PALETTE["straw"]
    navy = PALETTE["navy"]

    # 1. Soft stepped opaque contact shadow at base
    c.ellipse_fill(15.5, 29.0, 10.5, 2.0, ink[1])
    c.ellipse_fill(15.5, 28.8, 8.8, 1.5, ink[0])

    # 2. Back rim & dark interior opening of the deep 3/4 basket (top plane clearly open)
    cx, rim_cy = 15.5, 12.5
    c.ellipse_fill(cx, rim_cy, 12.2, 4.3, straw[0])
    c.ellipse_fill(cx, rim_cy, 11.2, 3.4, straw[3])
    # Braided back rim top lighting
    for x in range(4, 28):
        dx = (x - cx) / 11.5
        if abs(dx) <= 1.0:
            y_back = int(round(rim_cy - 3.6 * math.sqrt(1.0 - dx * dx)))
            c.put(x, y_back - 1, straw[0])
            coil_shade = straw[5] if (x % 3 == 0 and x < 18) else (straw[4] if x < 21 else straw[2])
            c.put(x, y_back, coil_shade)
            c.put(x, y_back + 1, straw[1])
    c.ellipse_fill(cx, rim_cy + 0.6, 10.2, 2.7, straw[0])
    c.ellipse_fill(cx, rim_cy + 0.9, 9.4, 2.1, straw[1])

    # 3. Four large triangular loaves standing point-up inside the basket
    # Back pair first, then front pair overlapping cleanly
    draw_triangular_loaf(c, peak_x=8.0, peak_y=2, base_y=14, half_w=4.1)
    draw_triangular_loaf(c, peak_x=23.0, peak_y=2, base_y=14, half_w=4.1)
    draw_triangular_loaf(c, peak_x=13.0, peak_y=4, base_y=16, half_w=4.6)
    draw_triangular_loaf(c, peak_x=18.5, peak_y=4, base_y=16, half_w=4.6)

    # 4. Deep palm-fiber basket front body (y=13..28)
    def front_rim_y(x: int) -> int:
        nx = max(-1.0, min(1.0, (x - cx) / 12.0))
        return int(round(12.6 + 3.6 * math.sqrt(max(0.0, 1.0 - nx * nx))))

    for y in range(13, 29):
        v = (y - 13) / 15.0
        half_w = 11.8 - 2.3 * (v ** 1.35)
        if y == 27:
            half_w = 8.4
        elif y == 28:
            half_w = 6.5
        xl = int(round(cx - half_w))
        xr = int(round(cx + half_w))
        for x in range(xl, xr + 1):
            ry = front_rim_y(x)
            if y < ry:
                continue
            if x == xl or x == xr or y == 28:
                c.put(x, y, straw[0])
                continue
            if y == 27 and (x <= xl + 2 or x >= xr - 2):
                c.put(x, y, straw[0])
                continue

            # Horizontal cylindrical lighting from top-left + woven plait texture
            u = (x - xl) / max(1, (xr - xl))
            weave_row = (y - 15) // 2
            weave_phase = ((x + weave_row * 2) % 4)
            is_groove = ((y - 15) % 2 == 0 and weave_phase == 0) or (weave_phase == 3 and (y % 2 == 1))

            if y == ry + 2:
                # Overhang shadow right beneath the thick front rim braid
                shade = straw[1] if u < 0.65 else straw[0]
            elif y >= 26:
                # Coiled bottom foot ring of the basket
                shade = straw[3] if u < 0.35 else (straw[2] if u < 0.7 else straw[1])
                if x % 2 == 0 and y == 26:
                    shade = straw[1] if u >= 0.55 else straw[2]
            else:
                if u < 0.25:
                    base_idx = 4 if y < 23 else 3
                elif u < 0.58:
                    base_idx = 3
                elif u < 0.82:
                    base_idx = 2
                else:
                    base_idx = 1

                if is_groove:
                    idx = max(0, base_idx - 1)
                elif weave_phase == 1 and u < 0.45 and y < 24:
                    idx = min(5, base_idx + 1)
                else:
                    idx = base_idx
                shade = straw[idx]
            c.put(x, y, shade)

    # 5. Thick braided palm-fiber front rim & side strap-loop ears
    for x in range(4, 28):
        ry = front_rim_y(x)
        u = (x - 4) / 23.0
        twist = (x + 1) % 3
        c.put(x, ry - 1, straw[0])
        if u < 0.38:
            top_c = straw[5] if twist != 0 else straw[4]
            mid_c = straw[4] if twist == 1 else straw[3]
        elif u < 0.72:
            top_c = straw[4] if twist != 0 else straw[3]
            mid_c = straw[3] if twist == 1 else straw[2]
        else:
            top_c = straw[3] if twist == 1 else straw[2]
            mid_c = straw[1]
        c.put(x, ry, top_c)
        c.put(x, ry + 1, mid_c)
        c.put(x, ry + 2, straw[0] if u > 0.75 else straw[1])

    # Braided side lug handles at x=3..4 and x=27..28
    for sy, col in ((12, straw[0]), (13, straw[4]), (14, straw[3]), (15, straw[0])):
        c.put(3, sy, straw[0])
        c.put(4, sy, col)
    for sy, col in ((12, straw[0]), (13, straw[2]), (14, straw[1]), (15, straw[0])):
        c.put(27, sy, col)
        c.put(28, sy, straw[0])

    # 6. Broad indigo carrying strap anchored to side lugs and folded neatly down the front
    # Cast shadow on basket behind strap
    for step in range(9):
        lx = 5 + step
        ly = 15 + int(round(step * 0.88))
        c.put(lx, ly + 3, straw[0])
        rx = 26 - step
        ry_s = 15 + int(round(step * 0.88))
        c.put(rx, ry_s + 3, straw[0])
    for y in range(21, 29):
        if c.get_alpha(20, y) == 255:
            c.put(20, y, straw[0])

    # Left & right broad diagonal strap arms sweeping down-front
    for step in range(10):
        # Left strap arm (top-left lit)
        lx = 4 + step
        ly = 14 + int(round(step * 0.82))
        c.put(lx, ly - 1, navy[0])
        c.put(lx, ly, navy[5] if step < 5 else navy[4])
        c.put(lx, ly + 1, navy[3])
        c.put(lx, ly + 2, navy[2])
        c.put(lx, ly + 3, navy[0])

        # Right strap arm (shaded)
        rx = 27 - step
        ry_s = 14 + int(round(step * 0.82))
        c.put(rx, ry_s - 1, navy[0])
        c.put(rx, ry_s, navy[4] if step < 3 else navy[3])
        c.put(rx, ry_s + 1, navy[2])
        c.put(rx, ry_s + 2, navy[1])
        c.put(rx, ry_s + 3, navy[0])

    # Broad folded front overlap hanging down the center front (x=12..19, y=20..29)
    # Upper folded turn/lap (y=20..23)
    c.hline(12, 19, 20, navy[0])
    for y in range(21, 30):
        c.put(12, y, navy[0])
        c.put(19, y, navy[0])
        if y == 21:
            # Bright top bevel of the fold
            for x in range(13, 19):
                c.put(x, y, navy[5] if x < 17 else navy[4])
        elif y == 22:
            for x in range(13, 19):
                c.put(x, y, navy[4] if x < 17 else navy[3])
        elif y == 23:
            # Fold lip overhang
            for x in range(13, 19):
                c.put(x, y, navy[3] if x < 16 else navy[2])
        elif y == 24:
            # Crease shadow directly beneath the upper fold flap
            for x in range(13, 19):
                c.put(x, y, navy[1] if x < 17 else navy[0])
        elif y in (25, 26, 28):
            for x in range(13, 19):
                if x == 13:
                    c.put(x, y, navy[4])
                elif x in (14, 15, 16):
                    c.put(x, y, navy[3])
                else:
                    c.put(x, y, navy[2])
        elif y == 27:
            # Woven light-indigo decorative stripe near strap end
            for x in range(13, 19):
                c.put(x, y, navy[5] if x < 17 else navy[4])
        elif y == 29:
            c.hline(12, 19, 29, navy[0])
    # Angled fold diagonal stitch detail on upper lap
    c.put(14, 22, navy[5])
    c.put(16, 23, navy[2])

    return c.img


def build_desert_oud() -> Image.Image:
    c = PixelCanvas(32, 48)
    ink = PALETTE["ink"]
    wood = PALETTE["wood"]
    dwood = PALETTE["darkwood"]
    fwood = PALETTE["floorwood"]
    amber = PALETTE["orange"]
    cream = PALETTE["cream"]
    straw = PALETTE["straw"]
    cedar = PALETTE["cedar"]

    # 1. Ground contact shadow under low forked stand & oud bowl
    c.ellipse_fill(15.5, 44.5, 11.5, 2.2, ink[1])
    c.ellipse_fill(15.5, 44.2, 9.2, 1.5, ink[0])

    # 2. Low Forked Stand - back crossbeam, 3/4 sled feet, and lower Y-stem (wood ramp)
    # Back cross-bar (3/4 top plane at y=37..38, front face at y=39..40)
    c.rect(7, 37, 24, 41, wood[0])
    c.hline(8, 23, 38, wood[5])
    c.hline(8, 23, 39, wood[4])
    c.hline(8, 23, 40, wood[2])

    # Left sled foot extending forward-left in 3/4 perspective (from (7..10, 36) to (5..8, 44))
    for step in range(9):
        y = 36 + step
        xl = 7 - (step // 3)
        xr = xl + 3
        c.put(xl - 1, y, wood[0])
        c.put(xr + 1, y, wood[0])
        if step == 0:
            c.hline(xl, xr, y, wood[0])
        elif step <= 5:
            # Visible 3/4 top plane of left sled foot
            c.put(xl, y, wood[6])
            c.put(xl + 1, y, wood[5])
            c.put(xl + 2, y, wood[4])
            c.put(xr, y, wood[2])
        elif step <= 7:
            # Front end bevel & vertical thickness
            c.hline(xl, xr, y, wood[3] if step == 6 else wood[2])
        else:
            c.hline(xl, xr, y, wood[0])

    # Right sled foot extending forward-right in 3/4 perspective (from (21..24, 36) to (23..26, 44))
    for step in range(9):
        y = 36 + step
        xl = 21 + (step // 3)
        xr = xl + 3
        c.put(xl - 1, y, wood[0])
        c.put(xr + 1, y, wood[0])
        if step == 0:
            c.hline(xl, xr, y, wood[0])
        elif step <= 5:
            c.put(xl, y, wood[5])
            c.put(xl + 1, y, wood[4])
            c.put(xl + 2, y, wood[3])
            c.put(xr, y, wood[1])
        elif step <= 7:
            c.hline(xl, xr, y, wood[2] if step == 6 else wood[1])
        else:
            c.hline(xl, xr, y, wood[0])

    # Fork Y-stem & wide diagonal fork arms rising behind the oud's waist
    # Central fork block at (13..18, 35..41)
    c.rect(13, 35, 18, 41, wood[0])
    c.rect(14, 36, 17, 40, wood[3])
    c.vline(14, 36, 40, wood[4])

    # Left fork branch sweeping out from (13, 36) to (4, 29)
    for step in range(10):
        fx = 13 - step
        fy = 36 - int(round(step * 0.75))
        c.rect(fx - 1, fy - 1, fx + 2, fy + 2, wood[0])
    for step in range(10):
        fx = 13 - step
        fy = 36 - int(round(step * 0.75))
        c.put(fx, fy, wood[5])
        c.put(fx + 1, fy, wood[4])
        c.put(fx, fy + 1, wood[3])
        c.put(fx + 1, fy + 1, wood[2])

    # Right fork branch sweeping out from (18, 36) to (27, 29)
    for step in range(10):
        fx = 18 + step
        fy = 36 - int(round(step * 0.75))
        c.rect(fx - 2, fy - 1, fx + 1, fy + 2, wood[0])
    for step in range(10):
        fx = 18 + step
        fy = 36 - int(round(step * 0.75))
        c.put(fx - 1, fy, wood[4])
        c.put(fx, fy, wood[3])
        c.put(fx - 1, fy + 1, wood[2])
        c.put(fx, fy + 1, wood[1])

    # Helper for pear-shaped oud contour (y=17..40)
    def oud_span(y: int) -> tuple[float, float]:
        t = (y - 17) / 23.0
        center_x = 13.5 + 1.0 * t
        if t <= 0.64:
            u = t / 0.64
            hw = 2.2 + 6.1 * (math.sin(u * math.pi / 2.0) ** 0.85)
        else:
            v = (t - 0.64) / 0.38
            hw = 8.3 * math.sqrt(max(0.0, 1.0 - v * v))
        return center_x, hw

    # 3. 3/4 Ribbed Bowl Back/Side Shell (visible on right and bottom-right for 3D depth)
    for y in range(18, 42):
        src_y = min(40, max(17, y - 1))
        cx_b, hw_b = oud_span(src_y)
        bowl_cx = cx_b + 2.3
        xl = int(round(bowl_cx - hw_b * 0.85))
        xr = int(round(bowl_cx + hw_b))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 41 or y == 18:
                c.put(x, y, amber[0])
            elif x == xr - 1:
                c.put(x, y, amber[1])
            else:
                # Staved bowl ribs alternating warm mahogany/amber stripes
                rib = (x + (y // 3)) % 3
                if rib == 0:
                    c.put(x, y, fwood[2])
                elif rib == 1:
                    c.put(x, y, amber[2])
                else:
                    c.put(x, y, amber[1])

    # 4. Pear-Shaped Amber Soundboard (tilted 3/4 front-top plane, y=17..40)
    for y in range(17, 41):
        cx_s, hw_s = oud_span(y)
        xl = int(round(cx_s - hw_s))
        xr = int(round(cx_s + hw_s))
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 40:
                c.put(x, y, amber[0])
                continue
            u = (x - xl) / max(1, (xr - xl))
            v = (y - 17) / 23.0
            if x == xl + 1 and v < 0.78:
                c.put(x, y, amber[5])
            elif u + v * 0.35 < 0.42:
                c.put(x, y, amber[5])
            elif u + v * 0.35 < 0.82:
                c.put(x, y, amber[4])
            elif x == xr - 1:
                c.put(x, y, amber[2])
            else:
                c.put(x, y, amber[3])

    # Subtle woodgrain accents on amber soundboard
    for gy in range(21, 38, 3):
        c.put(9, gy, amber[3])
        c.put(19, gy + 1, amber[2])

    # 5. Broad Round Sound Hole with Inlaid Rosette (centered at (14, 27), ~9px diameter)
    sh_cx, sh_cy = 14.0, 27.0
    for y in range(22, 33):
        for x in range(9, 20):
            dist = math.hypot(x - sh_cx, y - sh_cy)
            if dist <= 3.1:
                # Deep dark interior cavity with inner rim thickness hint on top-left
                if dist > 2.2 and (x < sh_cx or y < sh_cy):
                    c.put(x, y, dwood[2])
                else:
                    c.put(x, y, dwood[0])
            elif dist <= 4.15:
                # Ornate carved cream/gold rosette ring
                if (x + y) % 2 == 0:
                    c.put(x, y, cream[5] if (x <= sh_cx and y <= sh_cy) else cream[3])
                else:
                    c.put(x, y, cream[4] if x <= sh_cx else amber[2])
            elif dist <= 4.75:
                c.put(x, y, amber[1] if x > sh_cx else amber[2])

    # 6. Carved Darkwood Bridge on Lower Belly (y=35..36, x=10..18)
    c.hline(10, 18, 35, dwood[3])
    c.hline(9, 19, 36, dwood[0])
    c.put(9, 35, dwood[1])
    c.put(19, 35, dwood[1])
    c.hline(11, 17, 37, amber[2])

    # 7. Short Neck (y=9..17) & Bone Nut
    for y in range(9, 18):
        # Slight graceful 3/4 taper from x=11..15 at y=9 to x=11..16 at y=17
        xr_fb = 14 if y < 14 else 15
        c.put(10, y, dwood[0])
        c.put(11, y, dwood[3])
        for fx in range(12, xr_fb + 1):
            c.put(fx, y, dwood[2] if fx == 12 else dwood[1])
        # Visible 3/4 amber neck side thickness on the right
        c.put(xr_fb + 1, y, amber[3] if y < 14 else amber[2])
        c.put(xr_fb + 2, y, amber[0])

    # Bone nut at top of short neck (y=9)
    c.hline(11, 14, 9, cream[5])
    c.put(10, 9, dwood[0])
    c.put(15, 9, amber[3])
    c.put(16, 9, amber[0])

    # 8. Sharply Bent Pegbox angling ~80 degrees backward-right from (12..15, 8) to (23, 5)
    # First draw tuning pegs behind/above the bent pegbox shaft
    upper_pegs = [(15, 4), (18, 3), (21, 2)]
    for px_p, py_p in upper_pegs:
        c.put(px_p, py_p, cedar[0])
        c.put(px_p + 1, py_p, cedar[5])
        c.put(px_p, py_p + 1, cedar[4])
        c.put(px_p + 1, py_p + 1, cedar[0])

    # Bent pegbox body (showing top amber plane, central dark peg-slot groove, and lower side)
    for step in range(12):
        bx = 12 + step
        by = int(round(8.0 - step * 0.28))
        thickness = 3 if step < 8 else 2
        c.put(bx, by - 1, amber[0])
        # Top-lit amber bevel
        c.put(bx, by, amber[5] if step < 7 else amber[4])
        # Dark pegbox slot / side depth
        if thickness == 3:
            c.put(bx, by + 1, dwood[1] if (2 <= step <= 8) else amber[3])
            c.put(bx, by + 2, amber[2])
            c.put(bx, by + 3, amber[0])
        else:
            c.put(bx, by + 1, amber[3])
            c.put(bx, by + 2, amber[0])
    # Close left elbow corner & right tip of bent pegbox cleanly
    c.vline(11, 7, 9, amber[0])
    c.put(12, 7, amber[5])
    c.vline(24, 4, 6, amber[0])

    # Lower tuning pegs protruding from front-right side of pegbox
    lower_pegs = [(16, 10), (19, 9), (22, 8)]
    for px_p, py_p in lower_pegs:
        c.put(px_p, py_p, cedar[4])
        c.put(px_p + 1, py_p, cedar[0])
        c.put(px_p, py_p + 1, cedar[0])

    # 9. Strings running from bridge over broad sound hole up short neck to nut
    for sx_bot, sx_top, scol in ((12, 11, cream[5]), (14, 12, straw[4]), (16, 14, straw[4])):
        for y in range(10, 35):
            t = (y - 10) / 25.0
            sx = int(round(sx_top + (sx_bot - sx_top) * t))
            if (y + sx_bot) % 2 == 0 or (23 <= y <= 31):
                c.put(sx, y, scol)

    # 10. Front-wrapping Fork Prong Tips & Lower Cradle Stoppers embracing the leaning oud
    # Left fork upright prong tip at x=3..5, y=26..30 (with clear 3/4 top face at y=26..27)
    c.rect(3, 26, 6, 30, wood[0])
    c.hline(4, 5, 27, wood[6])
    c.hline(4, 5, 28, wood[4])
    c.hline(4, 5, 29, wood[3])

    # Right fork upright prong tip at x=25..28, y=26..30 (with clear 3/4 top face at y=26..27)
    c.rect(25, 26, 28, 30, wood[0])
    c.hline(26, 27, 27, wood[5])
    c.hline(26, 27, 28, wood[3])
    c.hline(26, 27, 29, wood[2])

    # Small lower front stopper pegs on sled feet keeping the oud bowl from sliding forward
    c.rect(8, 39, 10, 41, wood[0])
    c.put(9, 40, wood[5])
    c.rect(20, 39, 22, 41, wood[0])
    c.put(21, 40, wood[4])

    return c.img


def build_sandstone_camel_statue() -> Image.Image:
    c = PixelCanvas(48, 32)
    ink = PALETTE["ink"]
    yel = PALETTE["yellow"]
    cha = PALETTE["cha"]

    # Ochre sandstone material shades (darkest outline = yellow[0] #4a3020)
    s_out = yel[0]   # #4a3020
    s_sh2 = yel[1]   # #7a5420
    s_sh1 = yel[2]   # #aa8024
    s_mid = yel[3]   # #d4ac38
    s_tan = cha[6]   # #d0a068
    s_lt1 = yel[4]   # #ecd060
    s_lt2 = cha[7]   # #e8c890
    s_pk = yel[5]    # #f8eca0

    # 1. Soft stepped opaque contact shadow under rectangular plinth
    c.rect(4, 29, 44, 30, ink[1])
    c.hline(6, 43, 30, ink[1])
    c.hline(5, 43, 29, ink[0])
    c.vline(44, 27, 29, ink[1])
    c.put(3, 29, ink[1])

    # 2. Rectangular Sandstone Plinth in Strict 3/4 Top-Down View (x=4..43, y=19..28)
    # Top plane: y=19..23 (5px deep visible top plane), Front face: y=24..28 (5px tall front face)
    c.rect(4, 19, 43, 28, s_out)

    # Fill plinth top plane (y=20..23)
    for y in range(20, 24):
        for x in range(5, 43):
            if y == 20:
                c.put(x, y, s_lt1 if x < 28 else s_lt2)
            elif x == 5:
                c.put(x, y, s_lt1)
            elif x == 42:
                c.put(x, y, s_sh1)
            else:
                tex = ((x * 5 + y * 3) % 7 == 0)
                if x < 20:
                    c.put(x, y, s_lt2 if not tex else s_mid)
                elif x < 34:
                    c.put(x, y, s_tan if not tex else s_mid)
                else:
                    c.put(x, y, s_mid if not tex else s_sh1)

    # Top-front chiseled edge bevel at y=24
    for x in range(5, 43):
        if x < 18:
            c.put(x, 24, s_pk if x < 10 else s_lt1)
        elif x < 34:
            c.put(x, 24, s_lt2)
        else:
            c.put(x, 24, s_mid)
    # Chiseled chip breaks along the front stone edge
    c.put(16, 24, s_sh1)
    c.put(30, 24, s_sh1)

    # Plinth front vertical face (y=25..27) with carved recessed panels & block joints
    for y in range(25, 28):
        for x in range(5, 43):
            if x == 5:
                c.put(x, y, s_mid)
            elif x == 42:
                c.put(x, y, s_sh2)
            elif x in (17, 30):
                # Vertical block joints
                c.put(x, y, s_sh2)
            elif x in (18, 31):
                c.put(x, y, s_lt2 if y == 25 else s_mid)
            else:
                if y == 25:
                    c.put(x, y, s_mid if x < 30 else s_sh1)
                elif y == 26:
                    # Carved horizontal relief groove across blocks
                    if x in (8, 9, 10, 11, 12, 13, 14, 21, 22, 23, 24, 25, 26, 27, 34, 35, 36, 37, 38, 39):
                        c.put(x, y, s_sh2)
                    else:
                        c.put(x, y, s_sh1 if x < 30 else s_sh2)
                else:
                    c.put(x, y, s_sh1 if x < 24 else s_sh2)

    # Contact shadow of kneeling camel on the plinth top plane
    c.hline(10, 40, 22, s_sh2)
    c.hline(12, 39, 23, s_sh1)
    c.hline(25, 40, 23, s_sh2)

    # 3. Build Kneeling Camel Silhouette Mask (x=7..40, y=2..22)
    mask = [[False] * 48 for _ in range(32)]

    def mark_span(y: int, x1: int, x2: int) -> None:
        if 0 <= y < 32:
            for x in range(max(0, x1), min(47, x2 + 1)):
                mask[y][x] = True

    # Head & ears (facing left, proud raised muzzle)
    mark_span(2, 12, 12)  # far ear tip (3/4 depth)
    mark_span(2, 14, 15)  # near ear tip
    mark_span(3, 10, 15)  # crown & ears
    mark_span(4, 7, 15)   # snout bridge & brow
    mark_span(5, 7, 15)   # full camel muzzle & cheek
    mark_span(6, 8, 15)   # lower lip & jaw
    mark_span(7, 11, 15)  # throat junction

    # Long upright neck (y=8..16, rising high and separate from Hump 1)
    mark_span(8, 11, 15)
    mark_span(9, 10, 15)
    mark_span(10, 10, 15)
    mark_span(11, 10, 16)
    mark_span(12, 10, 16)
    mark_span(13, 10, 16)
    mark_span(14, 10, 17)
    mark_span(15, 11, 18)

    # Two clearly separate humps (Hump 1: x=19..26, deep gap x=27..28, Hump 2: x=29..36)
    # Hump 1
    mark_span(6, 21, 24)
    mark_span(7, 20, 25)
    mark_span(8, 19, 26)
    mark_span(9, 19, 26)
    mark_span(10, 19, 26)
    mark_span(11, 19, 26)
    mark_span(12, 19, 26)
    mark_span(13, 18, 26)

    # Hump 2
    mark_span(6, 31, 34)
    mark_span(7, 30, 35)
    mark_span(8, 29, 36)
    mark_span(9, 29, 36)
    mark_span(10, 29, 36)
    mark_span(11, 29, 36)
    mark_span(12, 29, 36)
    mark_span(13, 29, 37)

    # Camel torso barrel, chest, saddle spine, hindquarters & carved tail (y=14..20)
    mark_span(14, 10, 38)  # saddle gap bridges at y=14 (leaving 8px deep gap between humps!)
    mark_span(15, 11, 39)
    mark_span(16, 11, 40)
    mark_span(17, 11, 40)
    mark_span(18, 9, 40)   # far fore-knee peeks out at x=9..10 for 3/4 depth
    mark_span(19, 9, 40)
    mark_span(20, 10, 40)
    mark_span(21, 11, 38)  # tucked kneeling forelegs & hindlegs resting on plinth top plane
    mark_span(22, 12, 22)  # front folded shin base
    mark_span(22, 28, 37)  # hind folded shin base

    # 4. Render Camel Sandstone Volume & Watertight Material Outline
    def in_mask(x: int, y: int) -> bool:
        return 0 <= x < 48 and 0 <= y < 32 and mask[y][x]

    for y in range(2, 23):
        for x in range(6, 42):
            if not in_mask(x, y):
                continue
            # Exterior outline check (4-neighbor boundary, except bottom resting solidly on plinth with s_out/s_sh2)
            is_edge = (
                not in_mask(x - 1, y)
                or not in_mask(x + 1, y)
                or not in_mask(x, y - 1)
                or not in_mask(x, y + 1)
            )
            if is_edge:
                c.put(x, y, s_out)
                continue

            # Interior volumetric 3/4 top-left shading per anatomical zone
            # A. Head & Muzzle (y <= 7, x <= 15)
            if y <= 7 and x <= 15:
                if y <= 4:
                    c.put(x, y, s_pk if x <= 10 else s_lt1)
                elif y == 5:
                    c.put(x, y, s_lt1 if x <= 11 else s_mid)
                else:
                    c.put(x, y, s_mid if x <= 12 else s_sh1)

            # B. Long Upright Neck (8 <= y <= 15, x <= 17)
            elif 8 <= y <= 15 and x <= 17:
                if x <= 11:
                    c.put(x, y, s_pk if y <= 10 else s_lt1)
                elif x <= 13:
                    c.put(x, y, s_lt1 if y <= 12 else s_lt2)
                elif x == 14:
                    c.put(x, y, s_mid)
                else:
                    c.put(x, y, s_sh1)

            # C. Hump 1 (y <= 13, 18 <= x <= 26)
            elif y <= 13 and 18 <= x <= 26:
                if y <= 8 and x <= 23:
                    c.put(x, y, s_pk if (y == 7 and x <= 22) else s_lt1)
                elif x <= 21:
                    c.put(x, y, s_lt1)
                elif x <= 23:
                    c.put(x, y, s_mid)
                elif x == 24:
                    c.put(x, y, s_tan if y <= 10 else s_sh1)
                else:
                    c.put(x, y, s_sh2 if y >= 10 else s_sh1)

            # D. Hump 2 (y <= 13, 29 <= x <= 37)
            elif y <= 13 and 29 <= x <= 37:
                if y <= 8 and x <= 33:
                    c.put(x, y, s_pk if (y == 7 and x <= 32) else s_lt1)
                elif x <= 31:
                    c.put(x, y, s_lt1)
                elif x <= 33:
                    c.put(x, y, s_mid)
                elif x == 34:
                    c.put(x, y, s_tan if y <= 10 else s_sh1)
                else:
                    c.put(x, y, s_sh2 if y >= 10 else s_sh1)

            # E. Torso Barrel, 3/4 Back Spine, Chest & Kneeling Legs (y >= 14)
            else:
                if y in (14, 15) and 17 <= x <= 36:
                    # Broad 3/4 top plane of camel's back/saddle/rump catching top light
                    if x in (26, 27, 28) and y == 14:
                        c.put(x, y, s_lt1)
                    elif x < 34:
                        c.put(x, y, s_lt2 if y == 14 else s_mid)
                    else:
                        c.put(x, y, s_mid)
                elif x <= 14 and y <= 19:
                    # Front chest catching top-left light
                    c.put(x, y, s_lt1 if x <= 12 else s_mid)
                elif y <= 18:
                    # Mid ribcage & flank
                    c.put(x, y, s_mid if x < 32 else (s_sh1 if x < 37 else s_sh2))
                else:
                    # Lower belly & folded legs base
                    c.put(x, y, s_tan if x < 22 else s_sh1)

    # 5. Chiseled Anatomical & Sandstone Sculpture Details (ensuring crisp 1x readability)
    # Recessed carved eye, brow & nostril
    c.put(11, 4, s_out)
    c.put(11, 3, s_pk)
    c.put(12, 4, s_sh2)
    c.put(8, 5, s_sh2)
    # Near ear inner shadow & neck jaw separation
    c.put(14, 3, s_sh2)
    c.put(12, 6, s_sh1)
    c.put(13, 7, s_sh2)

    # Far-side kneeling fore-knee separation at x=10..11, y=18..19 (3/4 depth cue)
    c.put(10, 19, s_mid)
    c.put(11, 18, s_sh2)
    c.put(11, 19, s_out)

    # Near-side folded kneeling foreleg (tucked back from knee x=12 to elbow x=21 at y=19..21)
    c.hline(14, 20, 19, s_out)
    c.put(21, 20, s_out)
    c.hline(12, 18, 20, s_lt1)   # bright top plane of folded foreleg shin
    c.hline(13, 20, 21, s_mid)

    # Carved haunch & folded kneeling hindleg (x=29..38, y=16..21)
    # Rounded front contour of muscular hind thigh
    c.put(31, 17, s_sh2)
    c.put(30, 18, s_sh2)
    c.put(30, 19, s_out)
    c.hline(30, 36, 20, s_out)   # fold crease between thigh and tucked lower hindleg
    # Lit top bevel of thigh & tucked hind shin
    c.put(32, 16, s_lt2)
    c.put(32, 17, s_lt2)
    c.put(31, 18, s_mid)
    c.hline(29, 34, 21, s_mid)
    c.hline(35, 37, 21, s_sh2)

    # Carved tail groove separating tail (x=39..40) from hindquarters (x=38)
    c.vline(38, 16, 20, s_out)
    c.vline(39, 16, 19, s_sh1)
    c.put(39, 20, s_mid)

    # Subtle weathered sandstone chisel cracks across hump & flank
    c.put(23, 10, s_sh1)
    c.put(24, 11, s_sh2)
    c.put(25, 17, s_sh1)
    c.put(26, 17, s_sh2)
    c.put(26, 18, s_sh2)

    return c.img


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    px = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-caravan-bread-basket", (32, 32), build_bread_basket()),
        ("fa-desert-oud", (32, 48), build_desert_oud()),
        ("fa-sandstone-camel-statue", (48, 32), build_sandstone_camel_statue()),
    ]

    for sprite_id, size, image in sprites:
        validate_image(image, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()