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


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.set(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.set(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.set(x, y, color)

    def ellipse_fill(self, cx, cy, rx, ry, color):
        x_min = max(0, int(math.floor(cx - rx - 1)))
        x_max = min(self.w - 1, int(math.ceil(cx + rx + 1)))
        y_min = max(0, int(math.floor(cy - ry - 1)))
        y_max = min(self.h - 1, int(math.ceil(cy + ry + 1)))
        for y in range(y_min, y_max + 1):
            dy = (y - cy) / ry
            for x in range(x_min, x_max + 1):
                dx = (x - cx) / rx
                if dx * dx + dy * dy <= 1.0:
                    self.set(x, y, color)

    def line(self, x0, y0, x1, y1, color):
        dx = abs(x1 - x0)
        sx = 1 if x0 < x1 else -1
        dy = -abs(y1 - y0)
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        while True:
            self.set(x0, y0, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy


def draw_sedan_footbath():
    """fa-court-sedan-footbath: 48x32 px."""
    c = PixelCanvas(48, 32)
    blue = PAL["blue"]
    cream = PAL["cream"]
    gold = PAL["yellow"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Contact shadow on ground (opaque dark ramp shades)
    c.ellipse_fill(23.5, 28.0, 16.5, 2.3, pave[0])
    c.ellipse_fill(23.5, 28.0, 12.5, 1.4, ink[0])
    # Shadow pads under four feet
    c.rect(7, 24, 11, 25, pave[0])
    c.hline(8, 10, 24, ink[0])
    c.rect(36, 24, 40, 25, pave[0])
    c.hline(37, 39, 24, ink[0])
    c.rect(11, 29, 16, 30, pave[0])
    c.hline(12, 15, 29, ink[0])
    c.rect(31, 29, 36, 30, pave[0])
    c.hline(32, 35, 29, ink[0])

    # 2. Rear short carrying pole (projecting past left and right ends behind tub)
    c.hline(3, 44, 6, wood[0])
    c.hline(3, 44, 9, wood[0])
    for x in range(3, 45):
        if x < 24:
            c.set(x, 7, wood[5] if x % 5 != 0 else wood[4])
            c.set(x, 8, wood[3])
        else:
            c.set(x, 7, wood[4])
            c.set(x, 8, wood[2])
    # Turned wooden end caps on rear pole
    c.vline(2, 7, 8, wood[0])
    c.set(3, 7, wood[6])
    c.set(3, 8, wood[3])
    c.vline(45, 7, 8, wood[0])
    c.set(44, 7, wood[4])
    c.set(44, 8, wood[1])
    # Rear gold pole mounting brackets at tub shoulders
    for bx, hi, mid, lo in ((8, gold[4], gold[3], gold[2]), (38, gold[3], gold[2], gold[1])):
        c.hline(bx, bx + 1, 5, gold[0])
        c.hline(bx, bx + 1, 6, hi)
        c.hline(bx, bx + 1, 7, mid)
        c.hline(bx, bx + 1, 8, lo)
        c.hline(bx, bx + 1, 9, gold[0])

    # 3. Rear gold feet (left and right rear)
    # Rear-left foot (x=7..10, y=20..24)
    c.hline(8, 10, 20, gold[0])
    c.set(8, 21, gold[0])
    c.set(9, 21, gold[4])
    c.set(10, 21, gold[3])
    c.set(7, 22, gold[0])
    c.set(8, 22, gold[4])
    c.set(9, 22, gold[3])
    c.set(10, 22, gold[0])
    c.set(7, 23, gold[0])
    c.set(8, 23, gold[3])
    c.set(9, 23, gold[2])
    c.set(10, 23, gold[0])
    c.hline(7, 9, 24, gold[0])

    # Rear-right foot (x=37..40, y=20..24)
    c.hline(37, 39, 20, gold[0])
    c.set(37, 21, gold[3])
    c.set(38, 21, gold[2])
    c.set(39, 21, gold[0])
    c.set(37, 22, gold[0])
    c.set(38, 22, gold[3])
    c.set(39, 22, gold[1])
    c.set(40, 22, gold[0])
    c.set(37, 23, gold[0])
    c.set(38, 23, gold[2])
    c.set(39, 23, gold[1])
    c.set(40, 23, gold[0])
    c.hline(38, 40, 24, gold[0])

    # 4. Deep oval blue enamel tub body
    cx = 23.5
    body_mask = set()
    for y in range(8, 26):
        if y <= 14:
            hw = 14.8
        else:
            dy_b = (y - 14.0) / 11.6
            if dy_b >= 1.0:
                continue
            hw = 14.8 * math.sqrt(max(0.0, 1.0 - dy_b * dy_b))
        for x in range(8, 40):
            if abs(x - cx) <= hw:
                body_mask.add((x, y))

    for (x, y) in body_mask:
        is_edge = (
            (x - 1, y) not in body_mask
            or (x + 1, y) not in body_mask
            or (x, y + 1) not in body_mask
        )
        if is_edge:
            c.set(x, y, blue[0])
        else:
            nx = (x - cx) / 14.8
            ny = max(0.0, (y - 13.0) / 12.5)
            dot = -0.78 * nx - 0.48 * ny + 0.34
            if dot > 0.66:
                col = blue[4]
            elif dot > 0.30:
                col = blue[3]
            elif dot > -0.06:
                col = blue[2]
            else:
                col = blue[1]
            c.set(x, y, col)

    # Enamel specular reflection highlights on front-left curved wall
    for sx, sy in ((13, 14), (14, 14), (13, 15), (14, 20), (14, 21), (15, 21), (15, 22)):
        if (sx, sy) in body_mask:
            c.set(sx, sy, blue[5])

    # 5. Rolled blue enamel rim & deep cream interior visible above front rim
    cy_rim = 8.2
    rx_out, ry_out = 15.8, 5.6
    cy_in = 8.4
    rx_in, ry_in = 13.5, 4.0

    rim_mask = set()
    in_mask = set()
    for y in range(2, 16):
        for x in range(7, 41):
            d_out = ((x - cx) / rx_out) ** 2 + ((y - cy_rim) / ry_out) ** 2
            d_in = ((x - cx) / rx_in) ** 2 + ((y - cy_in) / ry_in) ** 2
            if d_out <= 1.0:
                if d_in <= 1.0:
                    in_mask.add((x, y))
                else:
                    rim_mask.add((x, y))

    # Cast shadow immediately under front rolled rim overhang
    for (x, y) in body_mask:
        if (x, y) not in rim_mask and (x, y) not in in_mask and (x, y - 1) in rim_mask and y >= 12:
            if (x - 1, y) in body_mask and (x + 1, y) in body_mask and (x, y + 1) in body_mask:
                c.set(x, y, blue[2] if x < 18 else blue[1])

    # Render rolled blue rim
    top_union = rim_mask | in_mask
    for (x, y) in rim_mask:
        outer_border = (
            (x - 1, y) not in top_union
            or (x + 1, y) not in top_union
            or (x, y - 1) not in top_union
        )
        front_under = (x, y + 1) not in top_union and y >= 12
        if outer_border:
            c.set(x, y, blue[0])
        elif front_under:
            c.set(x, y, blue[1] if x < 26 else blue[0])
        else:
            nx = (x - cx) / rx_out
            ny = (y - cy_rim) / ry_out
            if nx < -0.15 and ny < 0.85:
                col = blue[5] if (-0.65 < nx < -0.25 and abs(ny) > 0.55) else blue[4]
            elif nx < 0.45:
                col = blue[4] if ny > 0.4 else blue[3]
            else:
                col = blue[2]
            c.set(x, y, col)

    # Render concave cream enamel interior (shadowed under top-left rim, lit on inner right-front slope)
    for (x, y) in in_mask:
        nx = (x - cx) / rx_in
        ny = (y - cy_in) / ry_in
        top_inner_edge = (x, y - 1) in rim_mask
        bot_inner_edge = (x, y + 1) in rim_mask
        left_inner_edge = (x - 1, y) in rim_mask
        right_inner_edge = (x + 1, y) in rim_mask

        if top_inner_edge or (left_inner_edge and ny < 0.0):
            c.set(x, y, cream[0])
        elif bot_inner_edge or right_inner_edge:
            c.set(x, y, cream[2] if nx < 0.2 else cream[3])
        else:
            illum = 0.55 * nx + 0.68 * ny
            if illum < -0.42:
                col = cream[1]
            elif illum < -0.14:
                col = cream[2]
            elif illum < 0.14:
                col = cream[3]
            elif illum < 0.42:
                col = cream[4]
            elif illum < 0.66:
                col = cream[5]
            else:
                col = cream[6]
            c.set(x, y, col)

    # 6. Front short carrying pole (projecting past left and right ends) & gold ring brackets
    # 1px cast shadow from front pole onto tub belly at y=20
    for x in range(10, 38):
        if (x, 20) in body_mask and (x - 1, 20) in body_mask and (x + 1, 20) in body_mask:
            c.set(x, 20, blue[1] if x < 24 else blue[0])

    c.hline(2, 45, 16, wood[0])
    c.hline(2, 45, 19, wood[0])
    for x in range(2, 46):
        if x < 18:
            c.set(x, 17, wood[6] if x % 4 != 0 else wood[5])
            c.set(x, 18, wood[3])
        elif x < 33:
            c.set(x, 17, wood[5] if x % 5 != 0 else wood[6])
            c.set(x, 18, wood[3] if x < 26 else wood[2])
        else:
            c.set(x, 17, wood[4])
            c.set(x, 18, wood[2] if x < 41 else wood[1])

    # Turned wooden end caps on front pole (x=1 and x=46)
    c.vline(1, 17, 18, wood[0])
    c.set(2, 17, wood[6])
    c.set(2, 18, wood[4])
    c.vline(46, 17, 18, wood[0])
    c.set(45, 17, wood[4])
    c.set(45, 18, wood[1])

    # Two gilded mounting straps holding front pole to tub
    for bx, c_hi, c_mid, c_lo in (
        (14, gold[5], gold[4], gold[2]),
        (32, gold[4], gold[3], gold[1]),
    ):
        c.hline(bx, bx + 1, 15, gold[0])
        c.set(bx - 1, 16, gold[0])
        c.set(bx, 16, c_hi)
        c.set(bx + 1, 16, c_mid)
        c.set(bx + 2, 16, gold[0])

        c.set(bx - 1, 17, gold[0])
        c.set(bx, 17, c_hi)
        c.set(bx + 1, 17, c_mid)
        c.set(bx + 2, 17, gold[0])

        c.set(bx - 1, 18, gold[0])
        c.set(bx, 18, c_mid)
        c.set(bx + 1, 18, c_lo)
        c.set(bx + 2, 18, gold[0])

        c.set(bx - 1, 19, gold[0])
        c.set(bx, 19, c_lo)
        c.set(bx + 1, 19, gold[1])
        c.set(bx + 2, 19, gold[0])
        c.hline(bx, bx + 1, 20, gold[0])

    # 7. Front gold feet (ornate scrolled lion-paw feet)
    # Front-left foot (x=11..16, y=23..29)
    fl_pixels = [
        (14, 23, gold[0]), (15, 23, gold[0]),
        (13, 24, gold[0]), (14, 24, gold[5]), (15, 24, gold[4]), (16, 24, gold[0]),
        (13, 25, gold[0]), (14, 25, gold[4]), (15, 25, gold[3]), (16, 25, gold[0]),
        (12, 26, gold[0]), (13, 26, gold[5]), (14, 26, gold[3]), (15, 26, gold[0]),
        (11, 27, gold[0]), (12, 27, gold[5]), (13, 27, gold[4]), (14, 27, gold[2]), (15, 27, gold[0]),
        (11, 28, gold[0]), (12, 28, gold[4]), (13, 28, gold[3]), (14, 28, gold[2]), (15, 28, gold[0]),
        (11, 29, gold[0]), (12, 29, gold[0]), (13, 29, gold[0]), (14, 29, gold[0]),
    ]
    for px, py, col in fl_pixels:
        c.set(px, py, col)

    # Front-right foot (x=31..36, y=23..29)
    fr_pixels = [
        (32, 23, gold[0]), (33, 23, gold[0]),
        (31, 24, gold[0]), (32, 24, gold[4]), (33, 24, gold[3]), (34, 24, gold[0]),
        (31, 25, gold[0]), (32, 25, gold[3]), (33, 25, gold[2]), (34, 25, gold[0]),
        (32, 26, gold[0]), (33, 26, gold[3]), (34, 26, gold[2]), (35, 26, gold[0]),
        (32, 27, gold[0]), (33, 27, gold[4]), (34, 27, gold[3]), (35, 27, gold[1]), (36, 27, gold[0]),
        (32, 28, gold[0]), (33, 28, gold[3]), (34, 28, gold[2]), (35, 28, gold[1]), (36, 28, gold[0]),
        (33, 29, gold[0]), (34, 29, gold[0]), (35, 29, gold[0]), (36, 29, gold[0]),
    ]
    for px, py, col in fr_pixels:
        c.set(px, py, col)

    return c.img


def draw_folded_fan_seat():
    """fa-court-folded-fan-seat: 32x32 px."""
    c = PixelCanvas(32, 32)
    gold = PAL["yellow"]
    plum = PAL["pink"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow
    c.ellipse_fill(15.5, 28.0, 11.8, 2.0, pave[0])
    c.ellipse_fill(15.5, 28.0, 8.2, 1.2, ink[0])
    c.rect(1, 29, 5, 30, pave[0])
    c.hline(2, 4, 29, ink[0])
    c.rect(26, 29, 30, 30, pave[0])
    c.hline(27, 29, 29, ink[0])

    # 2. Five broad gilded slats opening into a scalloped fan
    px_piv, py_piv = 15.5, 18.5
    fan_info = {}
    r_bases = [13.2, 13.9, 14.3, 13.9, 13.2]

    for y in range(1, 19):
        for x in range(1, 31):
            dx = (x - px_piv) / 1.04
            dy = py_piv - y
            if dy < 0.0:
                continue
            r = math.hypot(dx, dy)
            if r < 2.5:
                continue
            ang = math.degrees(math.atan2(dx, dy))
            if ang < -77.5 or ang > 77.5:
                continue
            idx = int((ang + 77.5) // 31.0)
            if idx < 0:
                idx = 0
            elif idx > 4:
                idx = 4
            c_ang = -62.0 + idx * 31.0
            u = (ang - c_ang) / 15.5
            r_max = r_bases[idx] + 2.35 * max(0.0, 1.0 - u * u)
            if r <= r_max:
                fan_info[(x, y)] = (idx, u, r, r_max)

    fan_mask = set(fan_info.keys())
    for (x, y), (idx, u, r, r_max) in fan_info.items():
        is_outline = (
            (x - 1, y) not in fan_mask
            or (x + 1, y) not in fan_mask
            or (x, y - 1) not in fan_mask
            or (y < 16 and (x, y + 1) not in fan_mask)
        )
        if is_outline:
            c.set(x, y, gold[0])
            continue

        # 3/4 top-plane scalloped thickness bevel just inside upper arch
        top_bevel = (x, y - 2) not in fan_mask and r > r_max - 2.1
        if top_bevel:
            if idx <= 2:
                c.set(x, y, gold[5])
            elif idx == 3:
                c.set(x, y, gold[4])
            else:
                c.set(x, y, gold[3])
            continue

        # Pleated directional shading per slat + top-left global lighting
        score = -0.36 * u - 0.34 * (idx - 2) + 0.14 * ((r - 8.0) / 8.0)
        # Decorative concentric court rib across fan slats
        if 7.3 <= r <= 8.1:
            score -= 0.42
        elif 8.1 < r <= 8.9:
            score += 0.35

        if score > 0.56:
            col = gold[5]
        elif score > 0.14:
            col = gold[4]
        elif score > -0.28:
            col = gold[3]
        elif score > -0.68:
            col = gold[2]
        else:
            col = gold[1]
        c.set(x, y, col)

    # Crisp radial seam creases dividing all 5 broad slats
    for seam_ang in (-46.5, -15.5, 15.5, 46.5):
        rad = math.radians(seam_ang)
        r_notch = 13.6
        nx_end = int(round(px_piv + r_notch * math.sin(rad) * 1.04))
        ny_end = int(round(py_piv - r_notch * math.cos(rad)))
        nx_start = int(round(px_piv + 4.0 * math.sin(rad) * 1.04))
        ny_start = int(round(py_piv - 4.0 * math.cos(rad)))
        # Trace integer line and recolor interior fan pixels cleanly
        dx_l = abs(nx_end - nx_start)
        sx_l = 1 if nx_start < nx_end else -1
        dy_l = -abs(ny_end - ny_start)
        sy_l = 1 if ny_start < ny_end else -1
        err = dx_l + dy_l
        cx_l, cy_l = nx_start, ny_start
        while True:
            if (cx_l, cy_l) in fan_mask:
                dist_piv = math.hypot(cx_l - px_piv, py_piv - cy_l)
                c.set(cx_l, cy_l, gold[0] if dist_piv > 10.5 else gold[1])
            if cx_l == nx_end and cy_l == ny_end:
                break
            e2 = 2 * err
            if e2 >= dy_l:
                err += dy_l
                cx_l += sx_l
            if e2 <= dx_l:
                err += dx_l
                cy_l += sy_l

    # 3. Subtle rear wooden leg supports
    c.rect(8, 23, 10, 26, wood[0])
    c.vline(9, 24, 25, wood[2])
    c.rect(21, 23, 23, 26, wood[0])
    c.vline(22, 24, 25, wood[1])

    # 4. Plum velvet seat (3/4 top plane y=14..19 + plush front bolster y=20..22 + wood apron y=23..24)
    # Back crease tucked against gilded fan
    c.hline(9, 22, 14, plum[0])

    # y=15: rear top plane with fan shadow
    c.set(8, 15, plum[0])
    for x in range(9, 23):
        c.set(x, 15, plum[2] if x < 15 else plum[1])
    c.set(23, 15, plum[0])

    # y=16..18: main top plane of velvet cushion
    for y in range(16, 19):
        c.set(7, y, plum[0])
        for x in range(8, 24):
            if x < 17:
                col = plum[4] if (y == 18 and 10 <= x <= 15) else plum[3]
            elif x < 21:
                col = plum[3] if y == 18 else plum[2]
            else:
                col = plum[2] if y < 18 else plum[1]
            c.set(x, y, col)
        c.set(24, y, plum[0])

    # Velvet button-tuft dimples on top plane
    c.set(12, 17, plum[1])
    c.set(13, 17, plum[4])
    c.set(19, 17, plum[1])
    c.set(20, 17, plum[3])

    # y=19: plush rolled front crest of velvet cushion
    c.set(7, 19, plum[0])
    for x in range(8, 24):
        if x <= 16:
            c.set(x, 19, plum[4])
        elif x <= 20:
            c.set(x, 19, plum[3])
        else:
            c.set(x, 19, plum[2])
    c.set(24, 19, plum[0])

    # y=20..22: vertical front face of plum velvet cushion
    for x in range(8, 24):
        c.set(x, 20, plum[3] if x <= 12 else (plum[2] if x <= 19 else plum[1]))
        c.set(x, 21, plum[2] if x <= 14 else (plum[1] if x <= 21 else plum[0]))
        c.set(x, 22, plum[1] if x <= 16 else plum[0])
    c.vline(7, 20, 22, plum[0])
    c.vline(24, 20, 22, plum[0])

    # Carved wood seat rail / apron under cushion (y=23..24)
    c.hline(7, 24, 23, wood[0])
    for x in range(8, 24):
        if 15 <= x <= 16:
            c.set(x, 23, gold[4] if x == 15 else gold[3])
        elif x < 15:
            c.set(x, 23, wood[4])
        elif x < 20:
            c.set(x, 23, wood[3])
        else:
            c.set(x, 23, wood[2])
    c.hline(7, 24, 24, wood[0])

    # 5. Two outward-curving front legs framing the cushion (y=17..29)
    left_leg = [
        (5, 17, wood[0]), (6, 17, wood[0]),
        (4, 18, wood[0]), (5, 18, gold[5]), (6, 18, gold[3]), (7, 18, wood[0]),
        (5, 19, wood[0]), (6, 19, wood[5]), (7, 19, wood[3]), (8, 19, wood[0]),
        (5, 20, wood[0]), (6, 20, wood[5]), (7, 20, wood[3]), (8, 20, wood[0]),
        (5, 21, wood[0]), (6, 21, wood[5]), (7, 21, wood[2]), (8, 21, wood[0]),
        (4, 22, wood[0]), (5, 22, wood[5]), (6, 22, wood[3]), (7, 22, wood[0]),
        (4, 23, wood[0]), (5, 23, wood[5]), (6, 23, wood[2]), (7, 23, wood[0]),
        (3, 24, wood[0]), (4, 24, wood[5]), (5, 24, wood[3]), (6, 24, wood[0]),
        (3, 25, wood[0]), (4, 25, wood[4]), (5, 25, wood[2]), (6, 25, wood[0]),
        (2, 26, wood[0]), (3, 26, wood[5]), (4, 26, wood[3]), (5, 26, wood[0]),
        (1, 27, gold[0]), (2, 27, gold[5]), (3, 27, wood[4]), (4, 27, wood[2]), (5, 27, wood[0]),
        (1, 28, gold[0]), (2, 28, gold[4]), (3, 28, gold[3]), (4, 28, gold[0]),
        (1, 29, gold[0]), (2, 29, gold[0]), (3, 29, gold[0]),
    ]
    for lx, ly, col in left_leg:
        c.set(lx, ly, col)

    right_leg = [
        (25, 17, wood[0]), (26, 17, wood[0]),
        (24, 18, wood[0]), (25, 18, gold[4]), (26, 18, gold[2]), (27, 18, wood[0]),
        (23, 19, wood[0]), (24, 19, wood[4]), (25, 19, wood[2]), (26, 19, wood[0]),
        (23, 20, wood[0]), (24, 20, wood[4]), (25, 20, wood[2]), (26, 20, wood[0]),
        (23, 21, wood[0]), (24, 21, wood[3]), (25, 21, wood[1]), (26, 21, wood[0]),
        (24, 22, wood[0]), (25, 22, wood[4]), (26, 22, wood[2]), (27, 22, wood[0]),
        (24, 23, wood[0]), (25, 23, wood[3]), (26, 23, wood[1]), (27, 23, wood[0]),
        (25, 24, wood[0]), (26, 24, wood[4]), (27, 24, wood[2]), (28, 24, wood[0]),
        (25, 25, wood[0]), (26, 25, wood[3]), (27, 25, wood[1]), (28, 25, wood[0]),
        (26, 26, wood[0]), (27, 26, wood[4]), (28, 26, wood[2]), (29, 26, wood[0]),
        (26, 27, wood[0]), (27, 27, wood[3]), (28, 27, wood[1]), (29, 27, gold[3]), (30, 27, gold[0]),
        (27, 28, gold[0]), (28, 28, gold[3]), (29, 28, gold[2]), (30, 28, gold[0]),
        (28, 29, gold[0]), (29, 29, gold[0]), (30, 29, gold[0]),
    ]
    for rx, ry, col in right_leg:
        c.set(rx, ry, col)

    return c.img


def draw_tassel_hassock():
    """fa-court-tassel-hassock: 32x16 px."""
    c = PixelCanvas(32, 16)
    red = PAL["red"]
    gold = PAL["yellow"]
    wood = PAL["wood"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Ground contact shadow (y=14..15)
    c.hline(3, 29, 14, pave[0])
    c.hline(5, 27, 14, ink[0])
    c.hline(5, 27, 15, pave[0])
    c.hline(9, 23, 15, ink[0])

    # 2. Flat low wooden plinth base (x=4..28, y=12..14)
    c.set(4, 12, wood[0])
    for x in range(5, 28):
        c.set(x, 12, wood[5] if x < 16 else (wood[4] if x < 24 else wood[3]))
    c.set(28, 12, wood[0])

    c.set(4, 13, wood[0])
    for x in range(5, 28):
        c.set(x, 13, wood[4] if x < 13 else (wood[3] if x < 21 else wood[2]))
    c.set(28, 13, wood[0])

    c.hline(5, 27, 14, wood[0])

    # 3. Six plump crimson panels (pomegranate-shaped cushion in 3/4 view)
    # Ordered back-to-front:
    # 0: Back-Left, 1: Back-Right, 2: Side-Left, 3: Side-Right, 4: Front-Left, 5: Front-Right
    lobes = [
        (11.6, 5.1, 4.6, 2.5, 0.16),   # 0: Back-Left
        (20.4, 5.1, 4.6, 2.5, -0.06),  # 1: Back-Right
        (6.8, 7.6, 4.1, 3.7, 0.22),    # 2: Side-Left
        (25.2, 7.6, 4.1, 3.7, -0.22),  # 3: Side-Right
        (12.2, 8.3, 4.3, 4.0, 0.26),   # 4: Front-Left
        (19.8, 8.3, 4.3, 4.0, -0.04),  # 5: Front-Right
    ]

    # Build per-lobe masks and composite front-most lobe ID per pixel
    lobe_owner = {}
    lobe_masks = []
    for idx, (lcx, lcy, lrx, lry, _bias) in enumerate(lobes):
        m = set()
        for y in range(2, 13):
            for x in range(2, 30):
                d = ((x - lcx) / lrx) ** 2 + ((y - lcy) / lry) ** 2
                if d <= 1.0:
                    m.add((x, y))
                    # Front-Left and Front-Right meet cleanly along center seam x=16
                    if idx == 5 and x < 16:
                        continue
                    lobe_owner[(x, y)] = idx
        lobe_masks.append(m)

    union_mask = set(lobe_owner.keys())

    # Shade each of the 6 plump crimson lobes with radial seam creases and individual highlights
    for (x, y), idx in lobe_owner.items():
        is_outer = (
            (x - 1, y) not in union_mask
            or (x + 1, y) not in union_mask
            or (x, y - 1) not in union_mask
            or (x, y + 1) not in union_mask
        )
        if is_outer:
            c.set(x, y, red[0])
            continue

        # Detect interior seam where front-most lobe overlaps an adjacent lobe
        lcx, lcy, lrx, lry, bias = lobes[idx]
        m_cur = lobe_masks[idx]
        is_seam = False
        if idx in (2, 3):
            if (x, y - 1) not in m_cur:
                is_seam = True
        elif idx == 4:
            if (x - 1, y) not in m_cur or (x, y - 1) not in m_cur or x == 16:
                is_seam = True
        elif idx == 5:
            if (x + 1, y) not in m_cur or (x, y - 1) not in m_cur or x == 16:
                is_seam = True
        elif idx == 1 and x == 16:
            is_seam = True

        if is_seam:
            c.set(x, y, red[1])
            continue

        # Plump 3D lobe normal + global top-left light
        lx = (x - lcx) / lrx
        ly = (y - lcy) / lry
        light = -0.52 * lx - 0.62 * ly + bias + 0.18
        if light > 0.72:
            col = red[5]
        elif light > 0.42:
            col = red[4]
        elif light > 0.08:
            col = red[3]
        elif light > -0.26:
            col = red[2]
        else:
            col = red[1]
        c.set(x, y, col)

    # Reinforce crisp radial seam grooves and plump specular catchlights across all 6 panels
    c.set(10, 4, red[4])
    c.set(11, 4, red[4])
    c.set(20, 4, red[4])
    c.set(5, 6, red[5])
    c.set(6, 6, red[4])
    c.set(6, 7, red[4])
    c.set(11, 6, red[5])
    c.set(12, 6, red[4])
    c.set(11, 7, red[4])
    c.set(18, 6, red[4])
    c.set(19, 6, red[4])
    c.set(25, 6, red[3])
    c.set(26, 6, red[3])

    # 4. Short crown-shaped tuft (3-pronged pomegranate calyx rising at top center x=13..19, y=1..5)
    # Clear 2 notch pixels at (15,2) and (17,2) so the 3-pronged crown reads unmistakably
    c.img.putpixel((15, 2), (0, 0, 0, 0))
    c.img.putpixel((17, 2), (0, 0, 0, 0))
    crown_pixels = [
        (16, 1, red[0]),
        (14, 2, red[0]), (16, 2, red[5]), (18, 2, red[0]),
        (13, 3, red[0]), (14, 3, red[4]), (15, 3, red[0]), (16, 3, red[4]), (17, 3, red[0]), (18, 3, red[2]), (19, 3, red[0]),
        (14, 4, red[0]), (15, 4, red[4]), (16, 4, red[3]), (17, 4, red[2]), (18, 4, red[0]),
        (14, 5, red[1]), (15, 5, gold[4]), (16, 5, gold[5]), (17, 5, gold[2]), (18, 5, red[1]),
    ]
    for cx_p, cy_p, col in crown_pixels:
        c.set(cx_p, cy_p, col)

    # 5. Gold tassel lying across the front (draping from crown base down across center-front)
    tassel_pixels = [
        # Draping gold cord
        (15, 6, red[1]), (16, 6, gold[4]), (17, 6, red[1]),
        (15, 7, red[1]), (16, 7, gold[5]), (17, 7, gold[3]),
        # Cinched gold tassel head
        (15, 8, gold[0]), (16, 8, gold[5]), (17, 8, gold[3]), (18, 8, gold[0]),
        # Flared gold fringe skirt lying across the front
        (14, 9, gold[0]), (15, 9, gold[5]), (16, 9, gold[4]), (17, 9, gold[3]), (18, 9, gold[0]),
        (14, 10, gold[0]), (15, 10, gold[4]), (16, 10, gold[5]), (17, 10, gold[2]), (18, 10, gold[4]), (19, 10, gold[0]),
        (14, 11, gold[0]), (15, 11, gold[3]), (16, 11, gold[2]), (17, 11, gold[5]), (18, 11, gold[3]), (19, 11, gold[0]),
        (15, 12, gold[0]), (16, 12, gold[3]), (17, 12, gold[2]), (18, 12, gold[0]),
        (16, 13, gold[0]), (17, 13, gold[0]),
    ]
    for tx, ty, col in tassel_pixels:
        c.set(tx, ty, col)

    return c.img


def validate_sprite(img, sprite_id, expected_size):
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
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-court-sedan-footbath", (48, 32), draw_sedan_footbath()),
        ("fa-court-folded-fan-seat", (32, 32), draw_folded_fan_seat()),
        ("fa-court-tassel-hassock", (32, 16), draw_tassel_hassock()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = pathlib.Path(os.path.join(out_dir, f"{sprite_id}.png"))
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()