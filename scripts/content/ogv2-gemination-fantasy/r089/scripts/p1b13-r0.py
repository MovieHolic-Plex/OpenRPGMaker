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


def hex_to_rgb(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE = {
    ramp: [hex_to_rgb(h) + (255,) for h in shades]
    for ramp, shades in PALETTE_HEX.items()
}

VALID_RGB = {
    hex_to_rgb(h)
    for shades in PALETTE_HEX.values()
    for h in shades
}

TRANSPARENT = (0, 0, 0, 0)


def c(ramp, idx):
    return PALETTE[ramp][idx]


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def hline(self, x1, x2, y, color):
        if 0 <= y < self.h:
            xa = max(0, min(x1, x2))
            xb = min(self.w - 1, max(x1, x2))
            for x in range(xa, xb + 1):
                self.img.putpixel((x, y), color)

    def vline(self, x, y1, y2, color):
        if 0 <= x < self.w:
            ya = max(0, min(y1, y2))
            yb = min(self.h - 1, max(y1, y2))
            for y in range(ya, yb + 1):
                self.img.putpixel((x, y), color)

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        self.draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_image(img, expected_w, expected_h):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"Expected size {(expected_w, expected_h)}, got {img.size}")
    pixels = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"Off-palette RGB {(r, g, b)} (#{r:02x}{g:02x}{b:02x}) at ({x}, {y})"
                )


def draw_winter_mitten_teapot():
    cv = PixelCanvas(32, 32)

    # 1. Soft opaque contact shadow beneath cuff base
    cv.hline(10, 21, 29, c("asphalt", 0))
    cv.px(9, 29, c("asphalt", 1))
    cv.px(22, 29, c("asphalt", 1))
    cv.hline(12, 19, 30, c("asphalt", 0))
    cv.px(11, 30, c("asphalt", 1))
    cv.px(20, 30, c("asphalt", 1))

    # 2. Thick white enamel loop handle on the right (x=23..30, y=9..23)
    # Upper handle arc (visible bright top plane in 3/4 view)
    cv.hline(25, 28, 9, c("white", 0))
    cv.px(23, 10, c("white", 0))
    cv.px(24, 10, c("white", 0))
    cv.hline(25, 28, 10, c("white", 6))
    cv.px(29, 10, c("white", 4))
    cv.px(30, 10, c("white", 0))

    cv.px(23, 11, c("white", 5))
    cv.hline(24, 28, 11, c("white", 5))
    cv.px(29, 11, c("white", 3))
    cv.px(30, 11, c("white", 0))

    cv.px(23, 12, c("white", 3))
    cv.px(24, 12, c("white", 2))
    cv.hline(25, 26, 12, c("white", 0))
    cv.px(27, 12, c("white", 4))
    cv.px(28, 12, c("white", 5))
    cv.px(29, 12, c("white", 3))
    cv.px(30, 12, c("white", 0))

    # Vertical handle shaft with open transparent loop hole at x=24..26, y=13..18
    cv.px(24, 13, c("white", 0))
    cv.px(27, 13, c("white", 0))
    cv.px(28, 13, c("white", 5))
    cv.px(29, 13, c("white", 3))
    cv.px(30, 13, c("white", 0))

    for y in range(14, 18):
        cv.px(27, y, c("white", 0))
        cv.px(28, y, c("white", 5) if y <= 15 else c("white", 4))
        cv.px(29, y, c("white", 3) if y <= 15 else c("white", 2))
        cv.px(30, y, c("white", 0))

    cv.px(24, 18, c("white", 0))
    cv.px(27, 18, c("white", 0))
    cv.px(28, 18, c("white", 4))
    cv.px(29, 18, c("white", 2))
    cv.px(30, 18, c("white", 0))

    # Lower handle return arc
    cv.px(23, 19, c("white", 3))
    cv.px(24, 19, c("white", 4))
    cv.hline(25, 26, 19, c("white", 0))
    cv.px(27, 19, c("white", 3))
    cv.px(28, 19, c("white", 3))
    cv.px(29, 19, c("white", 1))
    cv.px(30, 19, c("white", 0))

    cv.px(23, 20, c("white", 3))
    cv.hline(24, 27, 20, c("white", 4))
    cv.px(28, 20, c("white", 2))
    cv.px(29, 20, c("white", 1))
    cv.px(30, 20, c("white", 0))

    cv.px(23, 21, c("white", 2))
    cv.hline(24, 27, 21, c("white", 2))
    cv.px(28, 21, c("white", 1))
    cv.px(29, 21, c("white", 0))

    cv.px(23, 22, c("white", 0))
    cv.hline(24, 27, 22, c("white", 1))
    cv.px(28, 22, c("white", 0))
    cv.hline(24, 27, 23, c("white", 0))

    # 3. Upright red enamel mitten body (dome top + plump palm + wrist cinch + ribbed cuff)
    body_spans = {
        3: (13, 18),
        4: (11, 20),
        5: (10, 21),
        6: (9, 22),
        7: (9, 22),
        8: (8, 23),
        9: (8, 23),
        10: (8, 23),
        11: (8, 23),
        12: (8, 23),
        13: (8, 23),
        14: (8, 23),
        15: (8, 23),
        16: (8, 23),
        17: (8, 23),
        18: (8, 23),
        19: (8, 23),
        20: (8, 23),
        21: (9, 22),
        22: (9, 22),
        23: (9, 22),
        24: (8, 23),
        25: (8, 23),
        26: (8, 23),
        27: (9, 22),
        28: (11, 20),
    }

    # Base cylindrical red enamel fill across front palm & top shoulder
    for y, (xl, xr) in body_spans.items():
        for x in range(xl, xr + 1):
            if y in (3, 28) or x in (xl, xr):
                cv.px(x, y, c("red", 0))
            else:
                # Smooth horizontal top-left lit cylinder ramp
                if x <= 10:
                    shade = 4
                elif x <= 13:
                    shade = 5 if y <= 15 else 4
                elif x <= 16:
                    shade = 4 if y <= 12 else 3
                elif x <= 19:
                    shade = 3 if y <= 10 else 2
                else:
                    shade = 2 if y <= 9 else 1
                cv.px(x, y, c("red", shade))

    # Smooth inner outline steps at rounded dome & cuff corners
    for ox, oy in [(11, 4), (12, 4), (19, 4), (20, 4), (10, 27), (21, 27)]:
        cv.px(ox, oy, c("red", 0))

    # 3/4 Top plane shoulder rim highlight (y=11 separates top plane y=2..11 from front face y=12..28)
    cv.hline(10, 14, 11, c("red", 5))
    cv.hline(15, 18, 11, c("red", 4))
    cv.hline(19, 21, 11, c("red", 3))

    # Inset 3/4 oval teapot lid on top plane (x=11..20, y=4..10)
    # Recessed lid seam
    cv.hline(13, 18, 4, c("red", 1))
    for y in range(5, 9):
        cv.px(10, y, c("red", 1))
        cv.px(21, y, c("red", 0))
    cv.px(11, 9, c("red", 1))
    cv.px(20, 9, c("red", 0))
    cv.hline(12, 19, 10, c("red", 0))

    # White enamel lid rim ring
    cv.hline(12, 15, 5, c("white", 5))
    cv.hline(16, 17, 5, c("white", 4))
    cv.hline(18, 19, 5, c("white", 3))
    for y in range(6, 9):
        cv.px(11, y, c("white", 5))
        cv.px(20, y, c("white", 2))
    cv.hline(12, 14, 9, c("white", 4))
    cv.hline(15, 17, 9, c("white", 3))
    cv.hline(18, 19, 9, c("white", 2))

    # Domed red enamel lid interior
    cv.hline(12, 15, 6, c("red", 5))
    cv.hline(16, 19, 6, c("red", 4))
    cv.hline(12, 14, 7, c("red", 5))
    cv.hline(15, 17, 7, c("red", 4))
    cv.hline(18, 19, 7, c("red", 3))
    cv.hline(12, 14, 8, c("red", 4))
    cv.hline(15, 17, 8, c("red", 3))
    cv.hline(18, 19, 8, c("red", 2))

    # Round white enamel lid knob at top center (x=14..17, y=2..5)
    cv.hline(15, 16, 2, c("white", 0))
    cv.px(14, 3, c("white", 0))
    cv.px(15, 3, c("white", 6))
    cv.px(16, 3, c("white", 4))
    cv.px(17, 3, c("white", 0))
    cv.px(14, 4, c("white", 0))
    cv.px(15, 4, c("white", 5))
    cv.px(16, 4, c("white", 2))
    cv.px(17, 4, c("white", 0))
    cv.hline(15, 16, 5, c("white", 0))
    cv.px(17, 5, c("red", 1))
    cv.px(18, 5, c("red", 2))

    # Glossy enamel specular highlight on upper-left front curve
    cv.px(10, 13, c("cream", 6))
    cv.px(10, 14, c("cream", 6))
    cv.px(10, 15, c("red", 5))
    cv.px(10, 17, c("cream", 6))

    # Petite winter snowflake / folk stitch emblem on red mitten palm (centered at x=16, y=17)
    cv.px(16, 17, c("white", 6))
    cv.px(16, 15, c("white", 5))
    cv.px(16, 16, c("white", 5))
    cv.px(14, 17, c("white", 5))
    cv.px(15, 17, c("white", 5))
    cv.px(17, 17, c("white", 4))
    cv.px(18, 17, c("white", 3))
    cv.px(16, 18, c("white", 4))
    cv.px(16, 19, c("white", 3))
    cv.px(15, 16, c("white", 4))
    cv.px(17, 16, c("white", 3))
    cv.px(15, 18, c("white", 3))
    cv.px(17, 18, c("white", 2))

    # Wrist seam & crisp white enamel cuff trim band (y=22..23)
    cv.hline(10, 13, 22, c("red", 2))
    cv.hline(14, 18, 22, c("red", 1))
    cv.hline(19, 21, 22, c("red", 0))

    cv.px(9, 23, c("white", 0))
    cv.hline(10, 13, 23, c("white", 5))
    cv.hline(14, 16, 23, c("white", 4))
    cv.hline(17, 19, 23, c("white", 2))
    cv.hline(20, 21, 23, c("white", 1))
    cv.px(22, 23, c("white", 0))

    # Flared ribbed red enamel mitten cuff base (y=24..27)
    for x in range(9, 23):
        is_rib = (x % 2 == 0)
        if x <= 12:
            top_s, mid_s, bot_s = (5, 4, 3) if is_rib else (4, 3, 2)
        elif x <= 17:
            top_s, mid_s, bot_s = (4, 3, 2) if is_rib else (3, 2, 1)
        else:
            top_s, mid_s, bot_s = (3, 2, 1) if is_rib else (2, 1, 1)
        cv.px(x, 24, c("red", top_s))
        cv.px(x, 25, c("red", mid_s))
        cv.px(x, 26, c("red", bot_s))
        if 10 <= x <= 21:
            cv.px(x, 27, c("red", max(0, bot_s - 1)))
    cv.px(9, 27, c("red", 0))
    cv.px(10, 27, c("red", 0))
    cv.px(21, 27, c("red", 0))
    cv.px(22, 27, c("red", 0))

    # 4. Mitten thumb forming stubby angled spout on left (x=2..10, y=10..20)
    # 3/4 oval white-rimmed spout mouth at top of thumb
    cv.hline(3, 6, 10, c("white", 0))
    cv.px(2, 11, c("white", 0))
    cv.px(3, 11, c("white", 6))
    cv.px(4, 11, c("white", 5))
    cv.px(5, 11, c("white", 4))
    cv.px(6, 11, c("white", 3))
    cv.px(7, 11, c("white", 0))

    cv.px(2, 12, c("white", 0))
    cv.px(3, 12, c("white", 5))
    cv.px(4, 12, c("ink", 0))
    cv.px(5, 12, c("ink", 0))
    cv.px(6, 12, c("white", 3))
    cv.px(7, 12, c("white", 0))

    cv.px(2, 13, c("red", 0))
    cv.px(3, 13, c("white", 4))
    cv.px(4, 13, c("white", 5))
    cv.px(5, 13, c("white", 4))
    cv.px(6, 13, c("white", 2))
    cv.px(7, 13, c("red", 0))

    # Stubby red enamel thumb shaft + anatomical thumb-to-palm crease
    cv.px(2, 14, c("red", 0))
    cv.px(3, 14, c("red", 5))
    cv.px(4, 14, c("cream", 6))
    cv.px(5, 14, c("red", 4))
    cv.px(6, 14, c("red", 3))
    cv.px(7, 14, c("red", 1))
    cv.px(8, 14, c("red", 0))

    cv.px(2, 15, c("red", 0))
    cv.px(3, 15, c("red", 5))
    cv.px(4, 15, c("red", 5))
    cv.px(5, 15, c("red", 4))
    cv.px(6, 15, c("red", 3))
    cv.px(7, 15, c("red", 2))
    cv.px(8, 15, c("red", 0))

    cv.px(3, 16, c("red", 0))
    cv.px(4, 16, c("red", 4))
    cv.px(5, 16, c("red", 4))
    cv.px(6, 16, c("red", 3))
    cv.px(7, 16, c("red", 3))
    cv.px(8, 16, c("red", 2))
    cv.px(9, 16, c("red", 1))

    cv.px(3, 17, c("red", 0))
    cv.px(4, 17, c("red", 3))
    cv.px(5, 17, c("red", 4))
    cv.px(6, 17, c("red", 3))
    cv.px(7, 17, c("red", 3))
    cv.px(8, 17, c("red", 2))
    cv.px(9, 17, c("red", 1))

    cv.px(4, 18, c("red", 0))
    cv.px(5, 18, c("red", 2))
    cv.px(6, 18, c("red", 3))
    cv.px(7, 18, c("red", 3))
    cv.px(8, 18, c("red", 2))
    cv.px(9, 18, c("red", 2))
    cv.px(10, 18, c("red", 1))

    cv.px(5, 19, c("red", 0))
    cv.px(6, 19, c("red", 1))
    cv.px(7, 19, c("red", 2))
    cv.px(8, 19, c("red", 2))
    cv.px(9, 19, c("red", 1))

    cv.px(6, 20, c("red", 0))
    cv.px(7, 20, c("red", 0))
    cv.px(8, 20, c("red", 1))

    return cv.img


def draw_snowshoe_serving_tray():
    cv = PixelCanvas(48, 16)

    # 1. Broad oval snowshoe frame & webbed deck (x=1..33) + exposed tapered wooden tail (x=34..46)
    # Slightly upturned thick bentwood left toe (x=1..4)
    cv.px(1, 5, c("cedar", 0))
    cv.px(1, 6, c("cedar", 6))
    cv.px(1, 7, c("cedar", 5))
    cv.px(1, 8, c("cedar", 2))
    cv.px(1, 9, c("cedar", 1))
    cv.px(1, 10, c("cedar", 0))
    cv.px(1, 11, c("asphalt", 1))

    cv.px(2, 4, c("cedar", 0))
    cv.px(2, 5, c("cedar", 6))
    cv.px(2, 6, c("cedar", 5))
    cv.px(2, 7, c("cedar", 5))
    cv.px(2, 8, c("cedar", 4))
    cv.px(2, 9, c("cedar", 2))
    cv.px(2, 10, c("cedar", 1))
    cv.px(2, 11, c("cedar", 0))
    cv.px(2, 12, c("asphalt", 0))

    cv.px(3, 3, c("cedar", 0))
    cv.px(3, 4, c("cedar", 6))
    cv.px(3, 5, c("cedar", 5))
    cv.px(3, 6, c("straw", 4))
    cv.px(3, 7, c("straw", 1))
    cv.px(3, 8, c("straw", 5))
    cv.px(3, 9, c("cedar", 5))
    cv.px(3, 10, c("cedar", 2))
    cv.px(3, 11, c("cedar", 1))
    cv.px(3, 12, c("cedar", 0))
    cv.px(3, 13, c("asphalt", 0))

    # Oval frame profile (x=4..32): (back_outline_y, web_y1, web_y2, front_top_y, front_bot_outline_y)
    oval_cols = {}
    oval_cols[4] = (3, 5, 9, 10, 13)
    for x in range(5, 8):
        oval_cols[x] = (2, 5, 10, 11, 14)
    for x in range(8, 27):
        oval_cols[x] = (2, 4, 10, 11, 14)
    for x in range(27, 29):
        oval_cols[x] = (2, 5, 10, 11, 13)
    for x in range(29, 31):
        oval_cols[x] = (3, 6, 9, 10, 13)
    for x in range(31, 33):
        oval_cols[x] = (4, 7, 8, 9, 12)

    for x, (by0, wy1, wy2, fy1, fy2) in oval_cols.items():
        # Back wooden rail (top plane + inner front edge)
        cv.px(x, by0, c("cedar", 0))
        cv.px(x, by0 + 1, c("cedar", 6) if x < 20 else c("cedar", 5))
        if by0 + 2 < wy1:
            cv.px(x, by0 + 2, c("cedar", 3))

        # Woven rawhide lattice webbing across interior
        for y in range(wy1, wy2 + 1):
            if (x + y) % 2 == 0:
                strand = c("straw", 5) if (x < 22 and y < 8) else c("straw", 4)
                cv.px(x, y, strand)
            else:
                hole = c("straw", 1) if y > wy1 else c("straw", 0)
                cv.px(x, y, hole)

        # Front wooden rail (visible 3/4 top rim + 2px front wood face + bottom outline + contact shadow)
        cv.px(x, fy1, c("cedar", 5) if x < 22 else c("cedar", 4))
        if fy1 + 1 < fy2:
            cv.px(x, fy1 + 1, c("cedar", 2))
        if fy1 + 2 < fy2:
            cv.px(x, fy1 + 2, c("cedar", 1))
        cv.px(x, fy2, c("cedar", 0))
        if fy2 + 1 < 16:
            cv.px(x, fy2 + 1, c("asphalt", 0))

    # Internal wooden crossbars (toe bar at x=7, heel bar at x=28) with rawhide lashing knots
    for bx, top_c, mid_c in [(7, 5, 4), (28, 4, 3)]:
        cv.px(bx, 4, c("cream", 5))
        for y in range(5, 10):
            cv.px(bx, y, c("cedar", top_c if y <= 7 else mid_c))
        cv.px(bx, 10, c("straw", 4))

    # Heel convergence at x=33
    cv.px(33, 5, c("cedar", 0))
    cv.px(33, 6, c("cedar", 5))
    cv.px(33, 7, c("cedar", 2))
    cv.px(33, 8, c("cedar", 4))
    cv.px(33, 9, c("cedar", 2))
    cv.px(33, 10, c("cedar", 1))
    cv.px(33, 11, c("cedar", 0))
    cv.px(33, 12, c("asphalt", 0))

    # Rawhide tail binding wrap 1 (x=34..35)
    for x in (34, 35):
        cv.px(x, 5, c("straw", 0))
        cv.px(x, 6, c("cream", 5))
        cv.px(x, 7, c("straw", 5))
        cv.px(x, 8, c("straw", 4))
        cv.px(x, 9, c("straw", 2))
        cv.px(x, 10, c("straw", 1))
        cv.px(x, 11, c("straw", 0))
        cv.px(x, 12, c("asphalt", 0))

    # Exposed tapered wooden tail (x=36..46) — double pressed wooden rails tapering to a point
    for x in range(36, 40):
        cv.px(x, 5, c("cedar", 0))
        cv.px(x, 6, c("cedar", 5))
        cv.px(x, 7, c("cedar", 2))  # Center tail join seam
        cv.px(x, 8, c("cedar", 4))
        cv.px(x, 9, c("cedar", 2))
        cv.px(x, 10, c("cedar", 1))
        cv.px(x, 11, c("cedar", 0))
        cv.px(x, 12, c("asphalt", 0))

    # Rawhide tail binding wrap 2 (x=40..41)
    for x in (40, 41):
        cv.px(x, 6, c("straw", 0))
        cv.px(x, 7, c("cream", 5))
        cv.px(x, 8, c("straw", 4))
        cv.px(x, 9, c("straw", 2))
        cv.px(x, 10, c("straw", 0))
        cv.px(x, 11, c("asphalt", 0))

    # Tapered wooden tail end (x=42..46)
    for x in range(42, 45):
        cv.px(x, 6, c("cedar", 0))
        cv.px(x, 7, c("cedar", 5))
        cv.px(x, 8, c("cedar", 3))
        cv.px(x, 9, c("cedar", 1))
        cv.px(x, 10, c("cedar", 0))
        cv.px(x, 11, c("asphalt", 0))

    cv.px(45, 7, c("cedar", 0))
    cv.px(45, 8, c("cedar", 4))
    cv.px(45, 9, c("cedar", 1))
    cv.px(45, 10, c("cedar", 0))
    cv.px(45, 11, c("asphalt", 1))

    cv.px(46, 7, c("cedar", 0))
    cv.px(46, 8, c("cedar", 2))
    cv.px(46, 9, c("cedar", 0))
    cv.px(46, 10, c("asphalt", 1))

    # 2. Plump dark rye loaf filling the webbed center (x=10..25, y=1..10)
    # Cast shadow from loaf onto surrounding right/front rawhide webbing
    for sy in range(5, 10):
        cv.px(26, sy, c("wood", 0))
    cv.px(11, 10, c("wood", 0))
    cv.px(24, 10, c("wood", 0))
    cv.px(25, 10, c("wood", 0))

    loaf_spans = {
        1: (13, 22),
        2: (11, 24),
        3: (10, 25),
        4: (10, 25),
        5: (10, 25),
        6: (10, 25),
        7: (10, 25),
        8: (10, 25),
        9: (11, 24),
        10: (12, 23),
    }

    for y, (xl, xr) in loaf_spans.items():
        for x in range(xl, xr + 1):
            if y in (1, 10) or x in (xl, xr):
                cv.px(x, y, c("darkwood", 0))
            elif y <= 6:
                # 3/4 Top plane of domed dark rye crust (y=2..6)
                if x <= 14 and y <= 4:
                    cv.px(x, y, c("wood", 4))
                elif x <= 17 and y <= 5:
                    cv.px(x, y, c("darkwood", 5))
                elif x <= 21:
                    cv.px(x, y, c("darkwood", 4))
                else:
                    cv.px(x, y, c("darkwood", 3))
            else:
                # Front vertical baked crust wall of the dark rye loaf (y=7..9)
                if y == 7:
                    shade = 4 if x <= 14 else (3 if x <= 20 else 2)
                elif y == 8:
                    shade = 3 if x <= 13 else (2 if x <= 19 else 1)
                else:
                    shade = 2 if x <= 14 else 1
                cv.px(x, y, c("darkwood", shade))

    # Rounded loaf corner outline pixels
    for lx, ly in [(11, 2), (12, 2), (23, 2), (24, 2), (11, 9), (24, 9)]:
        cv.px(lx, ly, c("darkwood", 0))

    # Artisanal diagonal score slashes + subtle rye flour dusting on top crust plane
    slashes = [
        [(13, 5), (14, 4), (15, 3)],
        [(17, 5), (18, 4), (19, 3)],
        [(21, 5), (22, 4), (23, 3)],
    ]
    for idx, pts in enumerate(slashes):
        crumb_col = c("wood", 5) if idx < 2 else c("wood", 4)
        flour_col = c("earth", 4) if idx < 2 else c("earth", 3)
        for sx, sy in pts:
            cv.px(sx, sy, crumb_col)
            if sy > 2:
                cv.px(sx - 1, sy, c("darkwood", 2))
            if sy < 6:
                cv.px(sx + 1, sy, flour_col)

    return cv.img


def draw_ice_festival_curling_wave():
    cv = PixelCanvas(32, 32)

    # 1. Soft opaque contact shadow under the rectangular ice plinth
    cv.hline(4, 27, 30, c("navy", 0))
    cv.px(3, 30, c("asphalt", 1))
    cv.px(28, 30, c("asphalt", 1))
    cv.px(2, 29, c("asphalt", 1))
    cv.px(29, 29, c("asphalt", 1))

    # 2. Thick rectangular ice plinth in strict 3/4 top-down view (x=3..28, y=21..29)
    cv.hline(12, 27, 21, c("glass", 0))
    cv.vline(3, 22, 28, c("glass", 0))
    cv.vline(28, 22, 28, c("glass", 0))
    cv.hline(4, 27, 29, c("glass", 0))

    # Plinth top plane (y=22..24) + chiseled front-top horizontal bevel (y=25)
    for y in range(22, 25):
        for x in range(4, 28):
            if y == 22 and x <= 16:
                cv.px(x, y, c("glass", 6))
            elif x >= 26:
                cv.px(x, y, c("glass", 4))
            else:
                cv.px(x, y, c("glass", 5))

    # Cast shadow on exposed right half of plinth top plane beneath overhanging white crest
    cv.hline(19, 24, 22, c("glass", 4))
    cv.hline(17, 25, 23, c("glass", 3))
    cv.hline(18, 25, 24, c("glass", 4))

    # Gleaming front-top bevel edge of plinth (y=25)
    cv.hline(4, 17, 25, c("coolwhite", 5))
    cv.hline(18, 24, 25, c("glass", 6))
    cv.hline(25, 27, 25, c("glass", 5))

    # Plinth vertical front face (y=26..28) with translucent refraction facets
    cv.rect(4, 26, 27, 28, fill=c("blue", 2))
    cv.vline(4, 26, 28, c("glass", 5))
    cv.vline(5, 26, 27, c("blue", 4))
    cv.hline(15, 27, 28, c("glass", 2))
    cv.hline(23, 27, 28, c("glass", 1))
    cv.vline(27, 26, 28, c("glass", 1))

    for rx, ry, col in [
        (8, 26, c("glass", 4)), (9, 26, c("blue", 4)), (9, 27, c("glass", 4)), (10, 27, c("blue", 3)), (10, 28, c("blue", 3)),
        (15, 26, c("blue", 4)), (16, 26, c("blue", 3)), (16, 27, c("blue", 3)), (17, 27, c("blue", 3)), (17, 28, c("blue", 2)),
        (21, 26, c("blue", 3)), (22, 27, c("blue", 3)),
    ]:
        cv.px(rx, ry, col)

    # 3. Single blue ice wave curling sideways from left of plinth + white crest overhanging deep open crescent
    # Build material & interior color buffers so outlines match each material's own ramp[0] cleanly
    mat = [[None for _ in range(32)] for _ in range(32)]
    col_buf = [[TRANSPARENT for _ in range(32)] for _ in range(32)]

    # Left rising wave trunk (y=11..24) anchored seamlessly into plinth top at x=4..12
    left_trunk = {
        24: (4, 7, 12),
        23: (4, 7, 11),
        22: (3, 7, 11),
        21: (3, 6, 11),
        20: (3, 6, 11),
        19: (2, 6, 10),
        18: (2, 6, 10),
        17: (2, 6, 10),
        16: (2, 6, 10),
        15: (2, 6, 11),
        14: (2, 6, 11),
        13: (2, 6, 12),
        12: (3, 7, 12),
        11: (3, 7, 13),
    }

    for y, (xl, x_ridge, xr) in left_trunk.items():
        for x in range(xl, xr + 1):
            mat[y][x] = "blue"
            if x < x_ridge:
                # 3/4 Top-left sloping outer plane of the rising wave
                if x <= xl + 2:
                    col_buf[y][x] = c("glass", 6)
                else:
                    col_buf[y][x] = c("blue", 5) if (x + y) % 3 != 0 else c("glass", 5)
            elif x == x_ridge:
                # Crisp sweeping front ridge separating top plane from front carved face
                col_buf[y][x] = c("coolwhite", 5) if y <= 21 else c("glass", 6)
            else:
                # Front carved vertical face curving into shaded concave inner barrel
                if x >= xr - 1 and y <= 22:
                    col_buf[y][x] = c("blue", 1)
                elif x == x_ridge + 1:
                    col_buf[y][x] = c("blue", 4)
                elif x <= xr - 2:
                    col_buf[y][x] = c("blue", 3) if y % 2 == 0 else c("glass", 4)
                else:
                    col_buf[y][x] = c("blue", 2)

    # Arching upper crown (3/4 broad top plane + front sculpted face) & curling white crest (x=4..29)
    # (y_back, y_ridge, y_front_bot)
    arch_cols = {
        4: (8, 13, 14),
        5: (6, 11, 13),
        6: (5, 10, 13),
        7: (4, 9, 12),
        8: (3, 8, 12),
        9: (3, 7, 12),
        10: (2, 7, 11),
        11: (2, 6, 11),
        12: (2, 6, 11),
        13: (1, 6, 11),
        14: (1, 6, 10),
        15: (1, 5, 10),
        16: (1, 5, 9),
        17: (1, 5, 9),
        18: (1, 5, 9),
        19: (2, 6, 9),
        20: (2, 6, 9),
        21: (2, 6, 10),  # First icy white crest scallop overhanging crescent
        22: (3, 7, 9),
        23: (3, 7, 10),  # Second icy white crest scallop
        24: (4, 8, 10),
        25: (4, 8, 11),
        26: (5, 9, 17),  # Thick curling white crest tip curving down & hooking inward
        27: (6, 10, 16),
        28: (7, 11, 15),
        29: (9, 11, 13),
    }

    for x, (yb, yr, yf) in arch_cols.items():
        for y in range(yb, yf + 1):
            # Feathered crystalline frost transition from blue ice wave to white crest at x=18..20
            is_white = (
                x >= 21
                or (x == 20 and y != 7)
                or (x == 19 and (y <= 5 or y == 8))
                or (x == 18 and y in (3, 5))
            )
            mat[y][x] = "white" if is_white else "blue"

            if not is_white:
                if y < yr:
                    # Broad 3/4 top plane of blue ice wave crown
                    if y == yb + 2 and 9 <= x <= 16:
                        col_buf[y][x] = c("coolwhite", 5)
                    elif y <= yb + 2:
                        col_buf[y][x] = c("glass", 6)
                    else:
                        col_buf[y][x] = c("blue", 5) if x <= 14 else c("glass", 5)
                elif y == yr:
                    col_buf[y][x] = c("coolwhite", 5)
                else:
                    # Front carved face above the open crescent ceiling
                    if y == yf - 1:
                        col_buf[y][x] = c("blue", 1) if x <= 14 else c("blue", 2)
                    elif y == yr + 1:
                        col_buf[y][x] = c("blue", 4) if x <= 15 else c("glass", 5)
                    else:
                        col_buf[y][x] = c("blue", 3)
            else:
                if y < yr:
                    # Broad 3/4 top plane of frosted white crest
                    if x <= 24 and y <= yb + 2:
                        col_buf[y][x] = c("white", 6)
                    elif x <= 26:
                        col_buf[y][x] = c("coolwhite", 5)
                    else:
                        col_buf[y][x] = c("coolwhite", 4)
                elif y == yr:
                    col_buf[y][x] = c("white", 6) if x <= 26 else c("coolwhite", 5)
                else:
                    # Sculpted front & curling underside of white crest
                    if y <= 11:
                        col_buf[y][x] = c("coolwhite", 3) if y <= yr + 2 else c("coolwhite", 2)
                    elif y == 13 and x == 26:
                        col_buf[y][x] = c("coolwhite", 1)
                    elif y <= 14:
                        col_buf[y][x] = c("coolwhite", 3) if x == 26 else c("coolwhite", 2)
                    else:
                        col_buf[y][x] = c("coolwhite", 1)

    # Inward-hooking tip of the curling white crest at x=24..25, y=14..17 (frames the deep crescent!)
    for hx, hy, hcol in [
        (25, 14, c("coolwhite", 0)),
        (25, 15, c("coolwhite", 4)),
        (25, 16, c("coolwhite", 2)),
        (25, 17, c("coolwhite", 0)),
        (24, 15, c("coolwhite", 0)),
        (24, 16, c("coolwhite", 0)),
    ]:
        mat[hy][hx] = "white"
        col_buf[hy][hx] = hcol

    # Render wave & apply material-specific outlines (glass[0] for blue ice, coolwhite[0] for white crest)
    # Note: bottom seam y=24 (x=4..12) merges seamlessly into the plinth ice block without a cut line
    for y in range(1, 25):
        for x in range(1, 31):
            m = mat[y][x]
            if m is None:
                continue
            is_edge = False
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nx, ny = x + dx, y + dy
                if ny >= 22 and 4 <= nx <= 27:
                    # Connected directly to plinth top ice mass
                    continue
                if not (0 <= nx < 32 and 0 <= ny < 32) or mat[ny][nx] is None:
                    is_edge = True
                    break
            if is_edge:
                cv.px(x, y, c("coolwhite", 0) if m == "white" else c("glass", 0))
            else:
                cv.px(x, y, col_buf[y][x])

    # Crisp chiseled ice blend fillet where left wave trunk meets plinth top plane (x=4..12, y=23..24)
    cv.px(4, 23, c("glass", 6))
    cv.px(5, 23, c("glass", 6))
    cv.px(6, 24, c("coolwhite", 5))
    cv.px(11, 23, c("glass", 4))
    cv.px(11, 24, c("glass", 5))
    cv.px(12, 24, c("glass", 5))

    return cv.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)
    out_base = pathlib.Path(out_dir)

    sprites = [
        ("fa-winter-mitten-teapot", 32, 32, draw_winter_mitten_teapot),
        ("fa-snowshoe-serving-tray", 48, 16, draw_snowshoe_serving_tray),
        ("fa-ice-festival-curling-wave", 32, 32, draw_ice_festival_curling_wave),
    ]

    for sprite_id, w, h, builder in sprites:
        img = builder()
        validate_image(img, w, h)
        save_path = os.path.join(str(out_base), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()