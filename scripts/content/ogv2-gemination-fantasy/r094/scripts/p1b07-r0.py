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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def C(ramp, idx):
    r, g, b = hex_to_rgb(PALETTE[ramp][idx])
    return (r, g, b, 255)


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def ellipse_set(self, cx, cy, rx, ry):
        pts = set()
        if rx <= 0 or ry <= 0:
            return pts
        for y in range(max(0, int(math.floor(cy - ry - 1))), min(self.h, int(math.ceil(cy + ry + 2)))):
            for x in range(max(0, int(math.floor(cx - rx - 1))), min(self.w, int(math.ceil(cx + rx + 2)))):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                if dx * dx + dy * dy <= 1.0:
                    pts.add((x, y))
        return pts

    def poly_set(self, vertices):
        m = Image.new("1", (self.w, self.h), 0)
        d = ImageDraw.Draw(m)
        d.polygon(vertices, fill=1, outline=1)
        mp = m.load()
        pts = set()
        for y in range(self.h):
            for x in range(self.w):
                if mp[x, y]:
                    pts.add((x, y))
        return pts

    def fill_set(self, coords, color_fn):
        for x, y in coords:
            if 0 <= x < self.w and 0 <= y < self.h:
                c = color_fn(x, y) if callable(color_fn) else color_fn
                if c is not None:
                    self.pix[x, y] = c

    def outline_set(self, coords, outline_color):
        for x, y in coords:
            if (
                (x - 1, y) not in coords
                or (x + 1, y) not in coords
                or (x, y - 1) not in coords
                or (x, y + 1) not in coords
            ):
                self.px(x, y, outline_color)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    pix = img.load()
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"Off-palette RGB {(r, g, b)} at ({x}, {y})")


# ---------------------------------------------------------------------------
# Sprite 1: fa-rosehip-punch-clock (32x48)
# Two hollow red rose hips meet neck to neck around a clear sandglass,
# with pointed green sepals spread into a crown above and a broad foot below.
# ---------------------------------------------------------------------------
def build_rosehip_punch_clock():
    cv = SpriteCanvas(32, 48)
    cx = 15.5

    # 1. Ground contact shadow (opaque dark ramp shades)
    cv.fill_set(cv.ellipse_set(cx, 44.6, 12.6, 2.2), C("pavement", 1))
    cv.fill_set(cv.ellipse_set(cx, 44.5, 10.2, 1.5), C("pavement", 0))
    cv.fill_set(cv.ellipse_set(cx, 44.3, 7.2, 1.0), C("ink", 0))

    # 2. Broad green sepal foot below (3/4 top-down splayed lobes)
    def shade_foot_lobe(x, y, mid_x, mid_y, bright_bias=0):
        nx = (x - cx) / 12.0
        ny = (y - 41.0) / 5.0
        light = -nx * 0.8 - ny * 0.45 + bright_bias * 0.18
        if abs(x - mid_x) <= 0.7 and y <= mid_y + 1:
            light += 0.25
        if light > 0.38:
            return C("foliage", 6)
        if light > 0.14:
            return C("foliage", 5)
        if light > -0.12:
            return C("foliage", 4)
        if light > -0.35:
            return C("foliage", 3)
        return C("foliage", 2)

    foot_back_l = cv.poly_set([(13, 38), (5, 38), (3, 40), (7, 42), (13, 41)])
    foot_back_r = cv.poly_set([(18, 38), (26, 38), (28, 40), (24, 42), (18, 41)])
    foot_cup = cv.ellipse_set(cx, 39.8, 7.5, 2.5)
    foot_front_l = cv.poly_set([(13, 39), (6, 40), (3, 43), (8, 45), (14, 42)])
    foot_front_r = cv.poly_set([(18, 39), (25, 40), (28, 43), (23, 45), (17, 42)])
    foot_front_c = cv.poly_set([(13, 40), (10, 44), (14, 45), (17, 45), (21, 44), (18, 40)])

    for lobe, mx, my, bias in [
        (foot_back_l, 6.5, 39.5, 1),
        (foot_back_r, 24.5, 39.5, -1),
        (foot_cup, 14.0, 39.5, 0),
        (foot_front_l, 7.5, 42.0, 1),
        (foot_front_r, 23.5, 42.0, -1),
        (foot_front_c, 15.5, 42.5, 0),
    ]:
        cv.fill_set(lobe, lambda x, y, mx=mx, my=my, b=bias: shade_foot_lobe(x, y, mx, my, b))
        cv.outline_set(lobe, C("foliage", 0))

    # Leaf midrib highlights on splayed foot lobes
    for px_x, px_y, col in [
        (6, 42, C("foliage", 6)), (7, 42, C("foliage", 6)), (9, 41, C("foliage", 5)),
        (15, 42, C("foliage", 5)), (15, 43, C("foliage", 6)), (16, 43, C("foliage", 4)),
        (24, 42, C("foliage", 4)), (23, 41, C("foliage", 4)),
        (5, 39, C("foliage", 5)), (6, 39, C("foliage", 6)),
    ]:
        cv.px(px_x, px_y, col)

    # 3. Two hollow red rose hips meeting neck-to-neck
    upper_rx = {
        7: 7.0, 8: 8.3, 9: 9.1, 10: 9.6, 11: 9.8, 12: 9.8, 13: 9.7,
        14: 9.4, 15: 8.9, 16: 8.3, 17: 7.5, 18: 6.7, 19: 5.9, 20: 5.2,
        21: 4.8, 22: 5.0, 23: 4.4,
    }
    lower_rx = {
        24: 4.4, 25: 5.0, 26: 5.3, 27: 5.9, 28: 6.8, 29: 7.7, 30: 8.6,
        31: 9.3, 32: 9.7, 33: 9.8, 34: 9.7, 35: 9.4, 36: 8.9, 37: 8.2,
        38: 7.3, 39: 6.2, 40: 4.8,
    }

    upper_hip = set()
    for y, rx in upper_rx.items():
        for x in range(32):
            if abs(x - cx) <= rx:
                upper_hip.add((x, y))

    lower_hip = set()
    for y, rx in lower_rx.items():
        for x in range(32):
            if abs(x - cx) <= rx:
                lower_hip.add((x, y))

    def shade_rosehip_outer(x, y, rx_map, y_top, y_bot):
        rx = max(3.5, rx_map.get(y, 6.0))
        nx = (x - cx) / rx
        ny = ((y - y_top) / max(1.0, (y_bot - y_top))) * 2.0 - 1.0
        # Top-left sphere-like glossy berry shading
        light = -nx * 0.78 - ny * 0.36
        if -0.78 <= nx <= -0.45 and ny < 0.25:
            return C("red", 5)
        if light > 0.36:
            return C("red", 4)
        if light > 0.04:
            return C("red", 3)
        if light > -0.32:
            return C("red", 2)
        return C("red", 1)

    cv.fill_set(upper_hip, lambda x, y: shade_rosehip_outer(x, y, upper_rx, 7, 23))
    cv.outline_set(upper_hip, C("red", 0))

    cv.fill_set(lower_hip, lambda x, y: shade_rosehip_outer(x, y, lower_rx, 24, 40))
    cv.outline_set(lower_hip, C("red", 0))

    # 3/4 neck-to-neck puckered collar rings at y=22..25
    for x in range(11, 21):
        nx = (x - cx) / 5.0
        c_up = C("red", 4) if nx < -0.2 else (C("red", 3) if nx < 0.3 else C("red", 1))
        c_lo = C("red", 5) if nx < -0.2 else (C("red", 3) if nx < 0.3 else C("red", 2))
        cv.px(x, 22, c_up)
        cv.px(x, 25, c_lo)
        # Curved 3/4 meeting seam between upper neck (y=23) and lower neck (y=24)
        seam_y = 24 if 13 <= x <= 18 else 23
        cv.px(x, seam_y, C("red", 0))

    # Carve hollow front windows in upper and lower rose hips + center waist view
    hollow_wx = {
        11: 3.4, 12: 4.6, 13: 5.2, 14: 5.3, 15: 5.1, 16: 4.8,
        17: 4.4, 18: 3.9, 19: 3.4, 20: 2.9, 21: 2.5, 22: 2.2,
        23: 1.9, 24: 1.9, 25: 2.2, 26: 2.6, 27: 3.2, 28: 3.9,
        29: 4.5, 30: 5.0, 31: 5.3, 32: 5.4, 33: 5.3, 34: 5.0,
        35: 4.5, 36: 3.6,
    }

    hollow_cavity = set()
    for y, wx in hollow_wx.items():
        for x in range(32):
            if abs(x - cx) <= wx:
                hollow_cavity.add((x, y))

    # Dark hollow rosehip interior wall behind the glass
    def shade_cavity(x, y):
        if x > cx + 1.5:
            return C("maple", 2)
        if x > cx - 0.5:
            return C("maple", 1)
        return C("maple", 0)

    cv.fill_set(hollow_cavity, shade_cavity)

    # Cut fleshy wall thickness along the carved hollow arches
    for y, wx in hollow_wx.items():
        xl = int(math.floor(cx - wx))
        xr = int(math.ceil(cx + wx))
        # Left cut wall faces right (in shadow)
        if 11 <= y <= 21 or 26 <= y <= 36:
            cv.px(xl, y, C("red", 0) if y in (11, 26) else C("red", 1))
        # Right cut wall faces top-left light (bright fleshy bevel!)
        if 12 <= y <= 21 or 26 <= y <= 35:
            cv.px(xr, y, C("red", 5) if y < 18 or (28 <= y <= 33) else C("red", 4))
            if y in (14, 15, 30, 31):
                cv.px(xr, y, C("cream", 4))

    # Bottom inner 3/4 cut lip of lower hollow window catches upward light
    for x in range(12, 20):
        cv.px(x, 37, C("red", 5) if x <= 16 else C("red", 4))
    for x in range(13, 19):
        cv.px(x, 11, C("red", 1))

    # 4. Clear sandglass inside the hollow rose hips (y=10..36)
    glass_rx = {
        11: 3.2, 12: 3.9, 13: 4.3, 14: 4.3, 15: 4.1, 16: 3.9,
        17: 3.5, 18: 3.0, 19: 2.6, 20: 2.1, 21: 1.7, 22: 1.4,
        23: 1.1, 24: 1.1, 25: 1.4, 26: 1.8, 27: 2.3, 28: 2.9,
        29: 3.5, 30: 4.0, 31: 4.3, 32: 4.4, 33: 4.3, 34: 4.1,
        35: 3.6, 36: 2.6,
    }

    for y, grx in glass_rx.items():
        x_min = int(math.ceil(cx - grx))
        x_max = int(math.floor(cx + grx))
        for x in range(x_min, x_max + 1):
            if x == x_min:
                cv.px(x, y, C("glass", 2) if y not in (23, 24) else C("glass", 4))
            elif x == x_max:
                cv.px(x, y, C("glass", 1) if y not in (23, 24) else C("glass", 2))
            else:
                nx = (x - cx) / max(1.2, grx)
                if nx < -0.35:
                    cv.px(x, y, C("glass", 5))
                elif nx > 0.45:
                    cv.px(x, y, C("glass", 4))
                else:
                    cv.px(x, y, C("glass", 3) if (x + y) % 3 != 0 else C("glass", 2))

    # Golden sand in upper bulb (3/4 flat oval top surface at y=16..17 funneling to y=22)
    for y in range(16, 23):
        srx = max(0.6, glass_rx[y] - 0.9)
        x_min = int(math.ceil(cx - srx))
        x_max = int(math.floor(cx + srx))
        for x in range(x_min, x_max + 1):
            if y == 16:
                cv.px(x, y, C("yellow", 5) if x <= 15 else C("yellow", 4))
            elif y == 17:
                cv.px(x, y, C("yellow", 4) if x <= 15 else C("yellow", 3))
            else:
                cv.px(x, y, C("yellow", 4) if x < cx - 0.5 else (C("yellow", 3) if x <= cx + 0.8 else C("yellow", 2)))
    # Tiny funnel dimple on top of upper sand
    cv.px(15, 16, C("yellow", 3))
    cv.px(16, 16, C("yellow", 2))

    # Falling golden sand stream through glass waist down to lower sand mound
    for y in range(23, 33):
        cv.px(15, y, C("yellow", 5) if y % 2 == 0 else C("yellow", 4))
        if y in (23, 24, 31, 32):
            cv.px(16, y, C("yellow", 3))

    # Lower bulb conical sand mound (y=32..36)
    sand_mound = {
        32: (14, 17),
        33: (13, 18),
        34: (12, 19),
        35: (12, 19),
        36: (13, 18),
    }
    for y, (sx1, sx2) in sand_mound.items():
        for x in range(sx1, sx2 + 1):
            if x <= 14:
                cv.px(x, y, C("yellow", 5) if y <= 34 else C("yellow", 4))
            elif x <= 16:
                cv.px(x, y, C("yellow", 4) if y <= 34 else C("yellow", 3))
            elif x == 17:
                cv.px(x, y, C("yellow", 3) if y <= 34 else C("yellow", 2))
            else:
                cv.px(x, y, C("yellow", 2) if y <= 34 else C("yellow", 1))

    # Crisp glass specular highlights and subtle time-tick marks over the sandglass
    for y in (13, 14, 15, 16, 17):
        cv.px(13, y, C("white", 6) if y <= 15 else C("glass", 6))
    cv.px(14, 12, C("white", 6))
    for y in (28, 29, 30, 31, 32, 33):
        cv.px(13, y, C("white", 6) if y <= 30 else C("glass", 6))
    cv.px(14, 27, C("glass", 6))
    # Subtle sandglass punch-clock tick marks on right glass curvature
    for ty in (14, 17, 29, 32):
        cv.px(18, ty, C("glass", 6))

    # 5. Pointed green sepals spread into a crown above (strict 3/4 top plane y=1..12)
    sepal_bc = cv.poly_set([(13, 5), (15, 1), (16, 1), (18, 5)])
    sepal_bl = cv.poly_set([(9, 7), (6, 2), (10, 3), (13, 6)])
    sepal_br = cv.poly_set([(22, 7), (25, 2), (21, 3), (18, 6)])
    sepal_fl = cv.poly_set([(9, 6), (5, 7), (3, 10), (7, 10), (11, 8)])
    sepal_fr = cv.poly_set([(22, 6), (26, 7), (28, 10), (24, 10), (20, 8)])
    crown_ring = cv.ellipse_set(cx, 7.2, 7.6, 3.0)
    sepal_fc_l = cv.poly_set([(9, 8), (11, 11), (13, 9)])
    sepal_fc_r = cv.poly_set([(22, 8), (20, 11), (18, 9)])
    sepal_fc_m = cv.poly_set([(14, 9), (15, 11), (16, 11), (17, 9)])

    def shade_crown(x, y, bias=0):
        nx = (x - cx) / 11.0
        ny = (y - 6.0) / 6.0
        light = -nx * 0.75 - ny * 0.45 + bias * 0.2
        if light > 0.42:
            return C("foliage", 6)
        if light > 0.14:
            return C("foliage", 5)
        if light > -0.15:
            return C("foliage", 4)
        if light > -0.4:
            return C("foliage", 3)
        return C("foliage", 2)

    for s_mask, b in [
        (sepal_bc, 1),
        (sepal_bl, 1),
        (sepal_br, -1),
        (crown_ring, 0),
        (sepal_fl, 1),
        (sepal_fr, -1),
        (sepal_fc_l, 1),
        (sepal_fc_r, -1),
        (sepal_fc_m, 0),
    ]:
        cv.fill_set(s_mask, lambda x, y, b=b: shade_crown(x, y, b))
        cv.outline_set(s_mask, C("foliage", 0))

    # 3/4 top open basin inside the crown showing the top dome of the clear sandglass
    top_basin = cv.ellipse_set(cx, 7.0, 5.2, 2.0)
    cv.fill_set(top_basin, lambda x, y: C("maple", 0) if x < cx else C("maple", 1))
    top_glass_dome = cv.ellipse_set(cx, 7.1, 4.0, 1.5)
    for x, y in top_glass_dome:
        if x <= 14 and y <= 7:
            cv.px(x, y, C("white", 6) if x == 13 else C("glass", 6))
        elif x <= 16:
            cv.px(x, y, C("glass", 5))
        else:
            cv.px(x, y, C("glass", 3))
    cv.outline_set(top_basin, C("foliage", 0))
    # Re-expose glass dome cleanly inside basin
    for x in range(13, 19):
        cv.px(x, 7, C("white", 6) if x == 13 else (C("glass", 6) if x <= 15 else (C("glass", 5) if x == 16 else C("glass", 3))))
    for x in range(14, 18):
        cv.px(x, 6, C("glass", 6) if x <= 15 else C("glass", 4))

    # Crisp sepal tip highlights
    cv.px(15, 2, C("foliage", 6))
    cv.px(15, 3, C("foliage", 6))
    cv.px(7, 3, C("foliage", 6))
    cv.px(8, 4, C("foliage", 6))
    cv.px(5, 8, C("foliage", 6))
    cv.px(6, 8, C("foliage", 6))
    cv.px(24, 3, C("foliage", 5))

    return cv.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-tulip-pedal-bin (32x32)
# Three thick pink tulip petals cup an open wastebasket, with a fourth petal
# tipped back as the lid and a broad green leaf pedal at the base.
# ---------------------------------------------------------------------------
def build_tulip_pedal_bin():
    cv = SpriteCanvas(32, 32)

    # 1. Ground contact shadows under bin base and hovering front-left leaf pedal
    cv.fill_set(cv.ellipse_set(16.8, 28.0, 8.2, 2.2), C("pavement", 1))
    cv.fill_set(cv.ellipse_set(16.8, 27.9, 6.4, 1.4), C("pavement", 0))
    cv.fill_set(cv.ellipse_set(9.2, 29.0, 5.8, 1.6), C("pavement", 1))
    cv.fill_set(cv.ellipse_set(9.5, 29.0, 4.2, 1.0), C("ink", 0))

    # 2. Fourth pink tulip petal tipped back as the open lid (x=11..26, y=1..11)
    lid_petal = cv.poly_set([
        (12, 9), (11, 5), (14, 2), (20, 1), (22, 1),
        (25, 4), (26, 8), (24, 11), (15, 10),
    ])

    def shade_lid(x, y):
        # Thick outer rim on top/left, concave inner pink bowl inside
        dist_top = (y - 1) + abs(x - 19) * 0.25
        if x <= 13 or y <= 2 or (x >= 24 and y <= 5):
            return C("pink", 5) if x <= 21 else C("pink", 4)
        # Concave bowl shading: deeper near bottom-left hinge, brighter on upper-right inner curve
        concave = (x - 17) * 0.14 - (y - 6) * 0.18
        if abs((x - 18) + (y - 5) * 0.4) < 0.7 and 3 <= y <= 8:
            return C("pink", 5)
        if concave > 0.35:
            return C("pink", 4)
        if concave > -0.15:
            return C("pink", 3)
        return C("pink", 2)

    cv.fill_set(lid_petal, shade_lid)
    cv.outline_set(lid_petal, C("pink", 0))
    # Plump 2px top-left petal rim bevel on tipped-back lid
    for px_x, px_y in [(13, 3), (14, 3), (15, 2), (16, 2), (17, 2), (18, 2), (19, 2), (20, 2), (12, 5), (12, 6)]:
        cv.px(px_x, px_y, C("pink", 5))

    # 3. Open woven/wooden wastebasket body & 3/4 oval mouth (x=8..24, y=8..23)
    basket_body = cv.poly_set([
        (8, 11), (24, 11), (22, 24), (10, 24),
    ]) | cv.ellipse_set(16.2, 11.6, 8.2, 3.6)

    def shade_basket_outer(x, y):
        nx = (x - 16.2) / 8.2
        weave = ((x + y) % 2 == 0)
        if nx < -0.35:
            return C("cedar", 5) if weave else C("cedar", 4)
        if nx < 0.25:
            return C("cedar", 4) if weave else C("cedar", 3)
        return C("cedar", 2) if weave else C("cedar", 1)

    cv.fill_set(basket_body, shade_basket_outer)
    cv.outline_set(basket_body, C("cedar", 0))

    # Basket top wooden hoop rim
    rim_outer = cv.ellipse_set(16.2, 11.5, 8.0, 3.5)
    rim_inner = cv.ellipse_set(16.2, 11.5, 6.3, 2.4)
    for x, y in rim_outer - rim_inner:
        if y <= 10 and x <= 18:
            cv.px(x, y, C("cedar", 6) if x <= 14 else C("cedar", 5))
        elif x <= 15:
            cv.px(x, y, C("cedar", 5))
        elif x <= 20:
            cv.px(x, y, C("cedar", 4))
        else:
            cv.px(x, y, C("cedar", 3))
    cv.outline_set(rim_outer, C("cedar", 0))

    # Open dark hollow interior of the wastebasket (strict 3/4 top-down depth)
    for x, y in rim_inner:
        # Near-left interior wall is in deep shadow; far-right interior wall catches top-left light
        nx = (x - 16.2) / 6.3
        if nx < -0.25 or y >= 13:
            cv.px(x, y, C("wood", 0))
        elif nx < 0.25:
            cv.px(x, y, C("wood", 1))
        elif nx < 0.65:
            cv.px(x, y, C("wood", 2) if x % 2 == 0 else C("wood", 1))
        else:
            cv.px(x, y, C("wood", 3))

    # 4. Green calyx receptacle base anchoring the petals (x=10..23, y=23..28)
    calyx_base = cv.ellipse_set(16.5, 25.4, 6.2, 2.6)
    cv.fill_set(
        calyx_base,
        lambda x, y: C("foliage", 4) if x < 14 else (C("foliage", 3) if x < 18 else (C("foliage", 2) if x < 20 else C("foliage", 1))),
    )
    cv.outline_set(calyx_base, C("foliage", 0))

    # 5. Three thick pink tulip petals cupping the open wastebasket
    # Petal 1: Left cupping petal (x=5..15, y=8..25)
    petal_left = cv.poly_set([
        (6, 8), (8, 8), (11, 12), (14, 18), (14, 25),
        (10, 25), (6, 21), (5, 15), (5, 11),
    ])

    def shade_petal_left(x, y):
        if y <= 10 or x <= 7:
            return C("pink", 5) if y <= 16 else C("pink", 4)
        if x <= 10 and y <= 20:
            return C("pink", 4)
        if y <= 22:
            return C("pink", 3)
        return C("pink", 2)

    cv.fill_set(petal_left, shade_petal_left)
    cv.outline_set(petal_left, C("pink", 0))
    # Fleshy inner bevel along left petal's curved edge
    for px_x, px_y in [(7, 9), (8, 10), (9, 11), (10, 12), (6, 11), (6, 12), (6, 13)]:
        cv.px(px_x, px_y, C("pink", 5))

    # Petal 2: Right cupping petal (x=18..28, y=9..26)
    petal_right = cv.poly_set([
        (25, 9), (27, 10), (28, 15), (27, 21), (22, 26),
        (18, 25), (18, 18), (21, 13), (24, 10),
    ])

    def shade_petal_right(x, y):
        # Upper-left inner bevel catches top-left light; outer-right belly shaded dark
        if x - 21 <= (15 - y) * 0.8 + 1.2 and y <= 16:
            return C("pink", 5) if y <= 11 else C("pink", 4)
        if x <= 22 and y <= 21:
            return C("pink", 3)
        if x <= 25 and y <= 23:
            return C("pink", 2)
        return C("pink", 1)

    cv.fill_set(petal_right, shade_petal_right)
    cv.outline_set(petal_right, C("pink", 0))
    for px_x, px_y in [(25, 10), (24, 11), (23, 12), (22, 13)]:
        cv.px(px_x, px_y, C("pink", 4))

    # Petal 3: Front-center cupping petal overlapping left & right petals (x=9..23, y=14..26)
    petal_front = cv.poly_set([
        (16, 14), (19, 15), (22, 17), (22, 22), (19, 26),
        (13, 26), (10, 22), (10, 17), (13, 15),
    ])

    def shade_petal_front(x, y):
        nx = (x - 16.0) / 6.5
        ny = (y - 20.0) / 6.0
        # Thick fleshy top rim bevel
        if y <= 15 or (y == 16 and 11 <= x <= 20):
            return C("pink", 5) if x <= 17 else C("pink", 4)
        # Central tulip petal rib highlight
        if x in (15, 16) and 16 <= y <= 22:
            return C("pink", 5) if (x == 15 and y <= 19) else C("pink", 4)
        light = -nx * 0.7 - ny * 0.45
        if light > 0.25:
            return C("pink", 4)
        if light > -0.18:
            return C("pink", 3)
        if light > -0.52:
            return C("pink", 2)
        return C("pink", 1)

    cv.fill_set(petal_front, shade_petal_front)
    cv.outline_set(petal_front, C("pink", 0))

    # 6. Broad green leaf pedal at the base (x=3..16, y=23..28) + stem lever
    # Connecting green pedal lever emerging from under calyx base
    lever = cv.poly_set([(12, 25), (16, 25), (16, 27), (12, 27)])
    cv.fill_set(lever, lambda x, y: C("foliage", 3) if y == 25 else C("foliage", 1))
    cv.outline_set(lever, C("foliage", 0))

    # Broad ovate green tulip leaf pedal hovering above shadow
    leaf_pedal = cv.poly_set([
        (3, 25), (6, 23), (11, 23), (14, 25),
        (14, 27), (10, 28), (6, 28), (4, 27),
    ])

    def shade_leaf_pedal(x, y):
        # Central midrib vein from (13, 26) to (4, 25)
        vein_y = 25.0 + (x - 4) * 0.1
        if abs(y - vein_y) < 0.55 and 4 <= x <= 13:
            return C("foliage", 6)
        if y >= 27:
            return C("foliage", 2)
        if y <= 24 or x <= 8:
            return C("foliage", 5)
        return C("foliage", 4)

    cv.fill_set(leaf_pedal, shade_leaf_pedal)
    cv.outline_set(leaf_pedal, C("foliage", 0))
    # Extra crisp leaf highlight & thickness bevel on pedal
    cv.px(6, 24, C("foliage", 6))
    cv.px(7, 24, C("foliage", 6))
    cv.px(8, 25, C("foliage", 6))
    cv.px(10, 25, C("foliage", 6))
    cv.px(12, 26, C("foliage", 5))

    return cv.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-hazelnut-roller-skate (32x32)
# A single fairy-sized skate has a golden hazelnut-shell toe,
# a high green leaf cuff and four chunky black seed wheels beneath its sole.
# ---------------------------------------------------------------------------
def build_hazelnut_roller_skate():
    cv = SpriteCanvas(32, 32)

    # Helper to draw one chunky 3D black seed wheel (tread + glossy seed face + hilum hub)
    def draw_seed_wheel(cx, cy, rx, ry, show_hub=True):
        # 3D cylinder tread shifted 1.3px up-left + main seed wheel face
        tread = cv.ellipse_set(cx - 1.1, cy - 0.7, rx, ry)
        face = cv.ellipse_set(cx + 0.3, cy + 0.3, rx - 0.2, ry - 0.2)
        wheel_all = tread | face

        def shade_wheel(x, y):
            in_face = (x, y) in face
            nx = (x - cx) / max(1.0, rx)
            ny = (y - cy) / max(1.0, ry)
            if not in_face:
                # Visible 3/4 cylindrical tire tread on top-left
                if nx + ny < -0.7:
                    return C("kuro", 6)
                if nx + ny < -0.1:
                    return C("kuro", 4)
                return C("kuro", 3)
            # Glossy plump black seed face
            dist_hi = math.hypot(nx + 0.38, ny + 0.38)
            if dist_hi < 0.34:
                return C("kuro", 7)
            if dist_hi < 0.62:
                return C("kuro", 5)
            if nx + ny < 0.15:
                return C("kuro", 2)
            return C("kuro", 1)

        cv.fill_set(wheel_all, shade_wheel)
        cv.outline_set(wheel_all, C("kuro", 0))
        if show_hub:
            hx, hy = int(round(cx + 0.4)), int(round(cy + 0.4))
            cv.px(hx, hy, C("cream", 4))
            cv.px(hx + 1, hy, C("cream", 1))

    # 1. Ground contact shadow under all 4 wheels and chassis (opaque dark ramp shades)
    shadow_chassis = cv.poly_set([(4, 25), (11, 29), (26, 27), (18, 23)])
    cv.fill_set(shadow_chassis, C("pavement", 1))
    for scx, scy, srx, sry in [
        (5.2, 25.2, 3.4, 1.3),
        (11.6, 29.0, 4.4, 1.4),
        (17.6, 24.2, 3.3, 1.2),
        (24.6, 27.0, 4.4, 1.4),
    ]:
        cv.fill_set(cv.ellipse_set(scx, scy, srx, sry), C("pavement", 1))
        cv.fill_set(cv.ellipse_set(scx, scy, srx * 0.72, sry * 0.75), C("pavement", 0))
    cv.fill_set(cv.ellipse_set(11.6, 29.0, 2.2, 0.8), C("ink", 0))
    cv.fill_set(cv.ellipse_set(24.6, 27.0, 2.2, 0.8), C("ink", 0))

    # 2. Far-side chunky black seed wheels (Wheel 1: Far-Front, Wheel 3: Far-Rear)
    # Drawn before soleplate; both project clearly into view in 3/4 perspective!
    draw_seed_wheel(5.3, 21.8, 3.1, 3.1, show_hub=False)   # Wheel 1: x=2..8, y=18..25
    draw_seed_wheel(17.6, 20.8, 3.0, 3.1, show_hub=False)  # Wheel 3: x=14..20, y=17..24 (hangs below y=18 arch!)

    # 3. Sturdy bark/wood skate soleplate with raised arch step (x=5..28, y=16..22)
    sole_poly = cv.poly_set([
        (5, 19), (12, 17), (21, 15), (28, 17),
        (28, 19), (22, 20), (19, 18), (15, 19),
        (13, 22), (6, 21),
    ])

    def shade_sole(x, y):
        # Top plane rim bevel on front-left, darker bark edge below/right
        if y <= 18 and x <= 18:
            return C("wood", 6) if x <= 11 else C("wood", 5)
        if y <= 17 and x > 18:
            return C("wood", 5)
        if x <= 14:
            return C("wood", 4) if y <= 20 else C("wood", 3)
        return C("wood", 3) if y <= 18 else C("wood", 2)

    cv.fill_set(sole_poly, shade_sole)
    cv.outline_set(sole_poly, C("wood", 0))

    # 4. Near-side chunky black seed wheels (Wheel 2: Near-Front, Wheel 4: Near-Rear)
    draw_seed_wheel(11.6, 25.4, 3.5, 3.4, show_hub=True)   # Wheel 2: x=8..15, y=22..29
    draw_seed_wheel(24.5, 23.4, 3.5, 3.4, show_hub=True)   # Wheel 4: x=21..28, y=20..27

    # 5. Golden hazelnut-shell toe cap (3/4 top dome + pointed apex + basal hilum scar)
    hazelnut_toe = cv.poly_set([
        (5, 17), (6, 14), (9, 11), (14, 11), (18, 12),
        (19, 16), (17, 19), (12, 21), (7, 20), (5, 18),
    ])

    def shade_hazelnut(x, y):
        # Pale woody basal scar / hilum shield at rear of nut where it meets the green leaf cuff
        if x >= 15 + (15 - y) * 0.25:
            if y <= 14:
                return C("cream", 4)
            if y <= 17:
                return C("cream", 3)
            return C("cream", 2)

        # Tiny pale hazelnut mucro point at very tip (5..6, 17)
        if x <= 6 and y == 17:
            return C("cream", 5)

        # 3/4 broad rounded top dome (y=11..15) + longitudinal hazelnut shell striations
        ny = (y - 15.5) / 5.0
        nx = (x - 11.5) / 6.5
        stripe = ((y + int((x - 5) * 0.35)) % 2 == 0)
        light = -nx * 0.35 - ny * 0.85

        if light > 0.48:
            return C("yellow", 5) if x <= 11 else C("orange", 5)
        if light > 0.22:
            return C("yellow", 4) if stripe else C("orange", 4)
        if light > -0.08:
            return C("orange", 4) if stripe else C("floorwood", 4)
        if light > -0.38:
            return C("orange", 3) if stripe else C("floorwood", 3)
        return C("floorwood", 2) if stripe else C("floorwood", 1)

    cv.fill_set(hazelnut_toe, shade_hazelnut)
    cv.outline_set(hazelnut_toe, C("floorwood", 0))
    # Crisp specular golden gleam on top-left dome of hazelnut toe
    cv.px(9, 12, C("yellow", 5))
    cv.px(10, 12, C("yellow", 5))
    cv.px(11, 12, C("orange", 5))
    cv.px(8, 13, C("yellow", 5))
    cv.px(9, 13, C("orange", 5))

    # 6. High green leaf cuff (x=14..28, y=2..18) with clear 3/4 oval top boot opening
    leaf_cuff_main = cv.poly_set([
        (15, 4), (19, 2), (26, 2), (28, 5), (27, 12),
        (27, 17), (22, 18), (17, 18), (15, 15), (15, 10),
    ])
    # Ruffled green husk-leaf front tongue & collar hugging the hazelnut toe
    leaf_cuff_front = cv.poly_set([
        (14, 4), (17, 3), (19, 6), (19, 13), (18, 18),
        (15, 17), (16, 15), (14, 13), (16, 11), (14, 9),
    ])
    cuff_all = leaf_cuff_main | leaf_cuff_front

    def shade_cuff(x, y):
        nx = (x - 21.0) / 7.0
        ny = (y - 10.0) / 8.0
        # Diagonal leaf vein highlights
        if (x + y) in (25, 29, 33) and 16 <= x <= 24 and 7 <= y <= 16:
            return C("foliage", 6) if x <= 20 else C("foliage", 5)
        light = -nx * 0.78 - ny * 0.3
        if light > 0.42:
            return C("foliage", 6)
        if light > 0.12:
            return C("foliage", 5)
        if light > -0.2:
            return C("foliage", 4)
        if light > -0.52:
            return C("foliage", 3)
        return C("foliage", 2)

    cv.fill_set(cuff_all, shade_cuff)
    cv.outline_set(leaf_cuff_main, C("foliage", 0))
    # Subtle leaf overlap crease between front husk-collar and main heel leaf
    for y in range(8, 17):
        cv.px(19, y, C("foliage", 2) if y < 13 else C("foliage", 1))
    cv.outline_set(cuff_all, C("foliage", 0))

    # 3/4 top-down oval boot cuff opening (x=15..26, y=3..8)
    cuff_rim = cv.ellipse_set(20.8, 5.2, 5.2, 2.4)
    cuff_hole = cv.ellipse_set(20.8, 5.3, 3.8, 1.5)
    for x, y in cuff_rim - cuff_hole:
        if y <= 4 or x <= 18:
            cv.px(x, y, C("foliage", 6) if x <= 21 else C("foliage", 5))
        else:
            cv.px(x, y, C("foliage", 5) if x <= 20 else C("foliage", 4))
    for x, y in cuff_hole:
        # Hollow dark boot interior with slight light catching far-right inner leaf wall
        if x <= 19:
            cv.px(x, y, C("foliage", 0))
        elif x <= 22:
            cv.px(x, y, C("foliage", 1))
        else:
            cv.px(x, y, C("foliage", 2))

    # Re-sharpen flared leaf points at back-top (26, 2) and front tongue (14, 4)
    cv.px(26, 2, C("foliage", 0))
    cv.px(25, 3, C("foliage", 6))
    cv.px(15, 4, C("foliage", 6))

    # Tiny fairy twine lace stitches across the front instep split
    cv.px(15, 9, C("straw", 5))
    cv.px(16, 9, C("straw", 4))
    cv.px(15, 11, C("straw", 5))
    cv.px(16, 11, C("straw", 4))

    return cv.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-rosehip-punch-clock", (32, 48), build_rosehip_punch_clock()),
        ("fa-tulip-pedal-bin", (32, 32), build_tulip_pedal_bin()),
        ("fa-hazelnut-roller-skate", (32, 32), build_hazelnut_roller_skate()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()