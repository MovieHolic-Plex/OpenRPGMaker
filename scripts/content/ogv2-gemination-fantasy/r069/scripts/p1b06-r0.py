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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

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

    def rect(self, x1, y1, x2, y2, fill=None, outline=None):
        if fill is not None:
            for y in range(y1, y2 + 1):
                self.hline(x1, x2, y, fill)
        if outline is not None:
            self.hline(x1, x2, y1, outline)
            self.hline(x1, x2, y2, outline)
            self.vline(x1, y1, y2, outline)
            self.vline(x2, y1, y2, outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_tulip_crank_phonograph():
    c = SpriteCanvas(32, 32)
    blue = RAMPS["blue"]
    kuro = RAMPS["kuro"]
    red = RAMPS["red"]
    steel = RAMPS["steel"]
    fol = RAMPS["foliage"]
    yel = RAMPS["yellow"]
    org = RAMPS["orange"]
    pav = RAMPS["pavement"]

    # Soft ground contact shadow under music box and side crank
    c.hline(5, 22, 28, pav[1])
    c.hline(3, 24, 29, pav[1])
    c.hline(5, 22, 29, pav[0])
    c.hline(5, 22, 30, pav[1])
    c.hline(8, 19, 30, pav[0])
    c.hline(26, 29, 29, pav[1])
    c.hline(27, 29, 30, pav[1])

    # Square blue music box - 3/4 top-down (top plane y=15..21, front face y=22..29)
    # Top plane
    c.hline(5, 22, 15, blue[0])
    for y in range(16, 21):
        c.px(4, y, blue[0])
        c.px(23, y, blue[0])
        c.hline(5, 22, y, blue[4])
        c.hline(19, 22, y, blue[3])
    c.hline(5, 19, 16, blue[5])
    c.vline(5, 16, 20, blue[5])
    c.px(22, 19, blue[2])
    c.px(22, 20, blue[2])

    # Front top bevel lip at y=21
    c.px(4, 21, blue[0])
    c.hline(5, 16, 21, blue[5])
    c.hline(17, 21, 21, blue[4])
    c.px(22, 21, blue[3])
    c.px(23, 21, blue[0])

    # Front face of music box y=22..29
    for y in range(22, 29):
        c.px(4, y, blue[0])
        c.px(23, y, blue[0])
        c.px(5, y, blue[4])
        c.px(6, y, blue[3])
        c.hline(7, 20, y, blue[2])
        c.px(21, y, blue[2])
        c.px(22, y, blue[1])

    # Overhang shadow under lid lip
    c.hline(5, 22, 22, blue[1])
    c.px(5, 22, blue[3])

    # Recessed front panel with carved sound slats
    c.hline(7, 20, 23, blue[1])
    c.vline(7, 23, 26, blue[1])
    c.hline(7, 20, 27, blue[3])
    c.vline(20, 24, 27, blue[3])
    for sx in (9, 11, 16, 18):
        c.vline(sx, 24, 26, blue[1])
    # Center decorative escutcheon emblem
    c.rect(13, 24, 14, 26, fill=blue[4])
    c.px(13, 24, blue[5])
    c.px(14, 26, blue[1])

    # Bottom contour with furniture feet
    c.hline(5, 8, 29, blue[0])
    c.hline(9, 18, 28, blue[0])
    c.hline(19, 22, 29, blue[0])
    c.px(4, 28, blue[0])
    c.px(23, 28, blue[0])
    c.hline(5, 7, 28, blue[2])
    c.hline(20, 22, 28, blue[1])
    c.px(8, 28, blue[0])
    c.px(19, 28, blue[0])

    # Dark vinyl record exposed on top plane (foreshortened ellipse x=6..19, y=15..20)
    rec_spans = {
        15: (9, 16),
        16: (7, 18),
        17: (6, 19),
        18: (6, 19),
        19: (7, 18),
        20: (9, 16),
    }
    for y, (x1, x2) in rec_spans.items():
        c.hline(x1, x2, y, kuro[0])
    for y in range(16, 20):
        x1, x2 = rec_spans[y]
        c.hline(x1 + 1, x2 - 1, y, kuro[1])

    # Vinyl groove rings & diagonal sheen highlights
    c.hline(10, 15, 16, kuro[2])
    c.hline(10, 15, 19, kuro[2])
    c.px(8, 17, kuro[4])
    c.px(9, 16, kuro[5])
    c.px(10, 16, kuro[4])
    c.px(9, 17, kuro[5])
    c.px(10, 17, kuro[3])
    c.px(15, 18, kuro[3])
    c.px(16, 18, kuro[4])
    c.px(17, 18, kuro[3])
    c.px(15, 19, kuro[4])
    c.px(16, 19, kuro[3])

    # Red record center label & silver spindle
    c.px(12, 17, red[4])
    c.px(13, 17, steel[6])
    c.px(12, 18, red[3])
    c.px(13, 18, red[2])
    c.px(11, 17, red[3])
    c.px(14, 18, red[1])

    # Stubby silver crank on the right side (x=23..30, y=19..26)
    # Side bushing plate
    c.vline(23, 23, 26, steel[0])
    c.px(24, 23, steel[0])
    c.px(24, 24, steel[4])
    c.px(24, 25, steel[2])
    c.px(24, 26, steel[0])
    # Horizontal axle
    c.hline(25, 27, 23, steel[0])
    c.px(25, 24, steel[5])
    c.px(26, 24, steel[4])
    c.px(27, 24, steel[3])
    c.hline(25, 28, 25, steel[0])
    # Vertical crank arm rising up
    c.vline(26, 20, 23, steel[0])
    c.px(27, 20, steel[6])
    c.px(27, 21, steel[5])
    c.px(27, 22, steel[4])
    c.px(27, 23, steel[3])
    c.vline(28, 22, 24, steel[0])
    # Stubby grip handle pointing right
    c.hline(27, 29, 19, steel[0])
    c.px(28, 20, steel[6])
    c.px(29, 20, steel[5])
    c.px(30, 20, steel[0])
    c.px(28, 21, steel[3])
    c.px(29, 21, steel[2])
    c.px(30, 21, steel[0])
    c.hline(28, 29, 22, steel[0])

    # Silver tonearm on top-right of deck leading to horn mount
    c.px(16, 18, steel[6])
    c.px(17, 18, steel[5])
    c.px(17, 19, steel[0])
    c.px(18, 17, steel[5])
    c.px(18, 18, steel[0])
    c.px(19, 16, steel[4])
    c.px(19, 17, steel[0])
    c.rect(19, 14, 21, 16, fill=steel[3], outline=steel[0])
    c.px(20, 15, steel[5])

    # Green stem elbow & sepal calyx turning upward from back of music box
    c.rect(16, 12, 20, 15, fill=fol[3], outline=fol[0])
    c.px(17, 13, fol[4])
    c.px(18, 13, fol[4])
    c.px(19, 14, fol[2])
    # Calyx hugging tulip base (x=11..19, y=10..13)
    calyx_spans = {
        11: (11, 19),
        12: (12, 19),
        13: (14, 19),
    }
    for y, (x1, x2) in calyx_spans.items():
        c.hline(x1, x2, y, fol[0])
        c.hline(x1 + 1, x2 - 1, y, fol[3])
    c.px(12, 11, fol[5])
    c.px(13, 11, fol[5])
    c.px(14, 12, fol[4])
    c.px(17, 12, fol[2])
    c.px(18, 12, fol[1])

    # Wide yellow tulip horn turning upward (x=4..23, y=1..12)
    tulip_spans = {
        2: (6, 20),
        3: (5, 22),
        4: (4, 23),
        5: (4, 23),
        6: (4, 23),
        7: (4, 23),
        8: (5, 22),
        9: (6, 21),
        10: (7, 20),
        11: (9, 18),
    }
    for y, (x1, x2) in tulip_spans.items():
        c.hline(x1, x2, y, yel[0])
        c.hline(x1 + 1, x2 - 1, y, yel[4])

    # Scalloped back petal tips along y=1..2
    c.hline(8, 11, 1, yel[0])
    c.hline(15, 18, 1, yel[0])
    c.hline(8, 11, 2, yel[3])
    c.hline(15, 18, 2, yel[2])
    c.px(13, 2, yel[0])

    # Open horn mouth / warm golden-amber interior throat (y=3..6, x=7..20)
    c.hline(7, 19, 3, yel[2])
    c.hline(8, 12, 3, org[3])
    c.hline(14, 18, 3, org[2])
    c.hline(7, 20, 4, org[2])
    c.hline(9, 17, 4, org[1])
    c.hline(8, 19, 5, org[1])
    # Deep acoustic horn aperture inside throat
    c.hline(11, 16, 5, yel[0])
    c.hline(12, 15, 5, org[0])
    c.hline(12, 15, 6, org[0])

    # Rim separating open mouth from outer overlapping front petals
    # Left front petal (x=4..11, y=3..10)
    c.px(4, 3, yel[0])
    c.px(5, 3, yel[0])
    c.px(5, 4, yel[5])
    c.px(6, 4, yel[5])
    c.px(7, 4, yel[3])
    for y in range(5, 10):
        x_left = tulip_spans[y][0] + 1
        c.hline(x_left, 9, y, yel[4])
        c.hline(x_left, min(x_left + 2, 8), y, yel[5])
    c.px(8, 5, yel[2])
    c.px(9, 6, yel[2])
    c.px(9, 7, yel[2])
    c.px(10, 8, yel[2])
    c.px(10, 9, yel[2])

    # Right front petal (x=17..23, y=3..10)
    c.px(22, 3, yel[0])
    c.px(23, 3, yel[0])
    c.px(21, 4, yel[3])
    c.px(22, 4, yel[2])
    for y in range(5, 10):
        x_right = tulip_spans[y][1] - 1
        c.hline(18, x_right, y, yel[3])
        c.hline(max(19, x_right - 2), x_right, y, yel[2])
        c.px(x_right, y, yel[1])
    c.px(18, 5, yel[1])
    c.px(18, 6, yel[1])
    c.px(17, 7, yel[1])
    c.px(17, 8, yel[1])
    c.px(17, 9, yel[1])

    # Center overlapping front tulip petal with pointed peak at y=5..6
    c.hline(13, 14, 5, yel[0])
    c.hline(12, 15, 6, yel[4])
    c.px(11, 6, yel[2])
    c.px(16, 6, yel[1])
    c.hline(13, 14, 6, yel[5])
    for y in range(7, 11):
        c.hline(11, 16, y, yel[4])
        c.hline(11, 13, y, yel[5] if y <= 8 else yel[4])
        c.px(15, y, yel[3])
        c.px(16, y, yel[2])
        c.px(10, y, yel[2])
        c.px(17, y, yel[1])

    # Lower tulip bowl shading & bottom outline into green sepal tips
    c.hline(8, 19, 10, yel[3])
    c.hline(9, 13, 10, yel[4])
    c.hline(17, 19, 10, yel[2])
    c.hline(10, 17, 11, yel[2])
    c.hline(10, 13, 11, yel[3])
    c.hline(10, 17, 12, yel[0])
    # Pointed green sepal fingers clasping bottom of yellow bowl
    c.px(11, 11, fol[4])
    c.px(14, 11, fol[5])
    c.px(17, 11, fol[3])

    return c.img


def draw_button_wheel(c, cx, cy, radius, red_ramp):
    if radius == 3:
        # 6x6 wheel: cx, cy is top-left of 6x6 box
        spans = [
            (1, 4),
            (0, 5),
            (0, 5),
            (0, 5),
            (0, 5),
            (1, 4),
        ]
        for dy, (x1, x2) in enumerate(spans):
            c.hline(cx + x1, cx + x2, cy + dy, red_ramp[0])
            if 0 < dy < 5:
                c.hline(cx + x1 + 1, cx + x2 - 1, cy + dy, red_ramp[3])
        # Rim highlights & shading
        c.px(cx + 1, cy + 1, red_ramp[5])
        c.px(cx + 2, cy + 1, red_ramp[5])
        c.px(cx + 1, cy + 2, red_ramp[4])
        c.px(cx + 4, cy + 3, red_ramp[1])
        c.px(cx + 3, cy + 4, red_ramp[1])
        c.px(cx + 4, cy + 4, red_ramp[1])
        # Two buttonholes
        c.px(cx + 2, cy + 2, red_ramp[0])
        c.px(cx + 3, cy + 3, red_ramp[0])
    else:
        # 7x7 wheel: cx, cy is top-left of 7x7 box
        spans = [
            (2, 4),
            (1, 5),
            (0, 6),
            (0, 6),
            (0, 6),
            (1, 5),
            (2, 4),
        ]
        for dy, (x1, x2) in enumerate(spans):
            c.hline(cx + x1, cx + x2, cy + dy, red_ramp[0])
            if 0 < dy < 6:
                c.hline(cx + x1 + 1, cx + x2 - 1, cy + dy, red_ramp[3])
        # Raised button rim highlight (top-left) and shadow (bottom-right)
        c.hline(cx + 2, cx + 4, cy + 1, red_ramp[5])
        c.px(cx + 1, cy + 2, red_ramp[5])
        c.px(cx + 1, cy + 3, red_ramp[4])
        c.px(cx + 1, cy + 4, red_ramp[4])
        c.px(cx + 5, cy + 2, red_ramp[2])
        c.px(cx + 5, cy + 3, red_ramp[1])
        c.px(cx + 5, cy + 4, red_ramp[1])
        c.hline(cx + 2, cx + 4, cy + 5, red_ramp[1])
        c.px(cx + 2, cy + 5, red_ramp[2])
        # Recessed center dish & 2 distinct buttonholes with thread bridge
        c.rect(cx + 2, cy + 2, cx + 4, cy + 4, fill=red_ramp[2])
        c.px(cx + 3, cy + 2, red_ramp[3])
        c.px(cx + 3, cy + 3, red_ramp[4])
        c.px(cx + 2, cy + 3, red_ramp[0])
        c.px(cx + 4, cy + 3, red_ramp[0])


def draw_thimble_garden_roller_skate():
    c = SpriteCanvas(32, 32)
    steel = RAMPS["steel"]
    red = RAMPS["red"]
    white = RAMPS["white"]
    yel = RAMPS["yellow"]
    org = RAMPS["orange"]
    fol = RAMPS["foliage"]
    pav = RAMPS["pavement"]

    # Ground contact shadow linking the 4 button wheels under the thimble carriage
    c.hline(3, 8, 22, pav[1])
    c.hline(23, 28, 22, pav[1])
    c.hline(3, 28, 23, pav[1])
    c.hline(8, 23, 26, pav[1])
    c.hline(5, 26, 27, pav[0])
    c.hline(4, 27, 28, pav[1])
    c.hline(6, 25, 28, pav[0])
    c.hline(4, 11, 29, pav[0])
    c.hline(12, 19, 29, pav[1])
    c.hline(20, 27, 29, pav[0])
    c.hline(5, 10, 30, pav[1])
    c.hline(21, 26, 30, pav[1])

    # Back skate axle bar & back pair of red button wheels
    c.rect(6, 19, 25, 21, fill=steel[2], outline=steel[0])
    c.hline(7, 24, 19, steel[4])
    draw_button_wheel(c, 2, 17, 3, red)
    draw_button_wheel(c, 24, 17, 3, red)

    # Silver thimble sitting open-side up (tapered body y=14..26, rolled top rim y=10..15)
    body_spans = {
        14: (7, 24),
        15: (8, 23),
        16: (8, 23),
        17: (8, 23),
        18: (8, 23),
        19: (9, 22),
        20: (9, 22),
        21: (9, 22),
        22: (10, 21),
        23: (10, 21),
        24: (10, 21),
        25: (11, 20),
        26: (12, 19),
    }
    for y, (x1, x2) in body_spans.items():
        c.hline(x1, x2, y, steel[0])
        if y < 26:
            for x in range(x1 + 1, x2):
                # Cylindrical silver shading with left specular band
                rel = (x - x1) / float(max(1, x2 - x1))
                if rel < 0.16:
                    col = steel[4]
                elif rel < 0.36:
                    col = steel[6]
                elif rel < 0.54:
                    col = steel[5]
                elif rel < 0.72:
                    col = steel[4]
                elif rel < 0.86:
                    col = steel[2]
                else:
                    col = steel[1]
                c.px(x, y, col)

    # Thimble knurled dimple grid on body (y=17..24)
    for y in range(17, 25):
        x1, x2 = body_spans[y]
        for x in range(x1 + 2, x2 - 1):
            if (x + y) % 2 == 0 and (y % 2 == 1 or x % 2 == 0):
                if (x * 3 + y) % 2 == 0:
                    rel = (x - x1) / float(max(1, x2 - x1))
                    if rel < 0.42:
                        c.px(x, y, steel[3])
                    elif rel < 0.75:
                        c.px(x, y, steel[2])
                    else:
                        c.px(x, y, steel[0])

    # Smooth decorative collar groove at y=16 & bottom base ring at y=25
    c.hline(9, 22, 16, steel[2])
    c.hline(10, 14, 16, steel[4])

    # Rolled open top rim of thimble (ellipse x=6..25, y=10..15)
    rim_spans = {
        10: (10, 21),
        11: (8, 23),
        12: (6, 25),
        13: (6, 25),
        14: (8, 23),
        15: (10, 21),
    }
    for y, (x1, x2) in rim_spans.items():
        c.hline(x1, x2, y, steel[0])
    # Rolled silver lip torus & dark hollow thimble interior
    c.hline(10, 21, 11, steel[4])
    c.hline(8, 23, 12, steel[1])
    c.hline(8, 23, 13, steel[1])
    # Left & right exposed curves of the rolled silver lip
    c.px(7, 12, steel[6])
    c.px(8, 12, steel[5])
    c.px(7, 13, steel[5])
    c.px(8, 13, steel[6])
    c.px(9, 13, steel[5])
    c.px(24, 12, steel[3])
    c.px(23, 12, steel[2])
    c.px(24, 13, steel[2])
    c.px(23, 13, steel[3])
    # Front rolled lip across y=14
    c.hline(9, 15, 14, steel[6])
    c.hline(16, 19, 14, steel[5])
    c.hline(20, 22, 14, steel[3])

    # Green daisy leaves tucked inside the open thimble rim
    c.poly([(7, 11), (10, 9), (11, 12), (8, 12)], fill=fol[4], outline=fol[0])
    c.px(8, 11, fol[5])
    c.poly([(24, 11), (21, 9), (20, 12), (23, 12)], fill=fol[3], outline=fol[0])
    c.px(22, 11, fol[4])

    # Front axle tabs & front pair of red button wheels (7x7)
    c.rect(9, 25, 22, 26, fill=steel[2], outline=steel[0])
    draw_button_wheel(c, 4, 23, 3.5, red)
    draw_button_wheel(c, 21, 23, 3.5, red)

    # Large daisy carried in the thimble, with front petals spilling over the front rim
    # Back & upper daisy petals (y=1..9)
    def draw_petal(pts, lit_pts, mid_pts, shade_pts):
        c.poly(pts, fill=white[5], outline=white[0])
        for px_x, px_y in shade_pts:
            c.px(px_x, px_y, white[3])
        for px_x, px_y in mid_pts:
            c.px(px_x, px_y, white[4])
        for px_x, px_y in lit_pts:
            c.px(px_x, px_y, white[6])

    # Top-left-center back petal
    draw_petal(
        [(11, 6), (11, 2), (13, 1), (15, 2), (15, 6)],
        [(12, 2), (13, 2), (12, 3), (13, 3), (12, 4)],
        [(14, 3), (14, 4)],
        [(13, 5), (14, 5)],
    )
    # Top-right-center back petal
    draw_petal(
        [(16, 6), (16, 2), (18, 1), (20, 2), (20, 6)],
        [(17, 2), (18, 2), (17, 3)],
        [(18, 3), (19, 3), (18, 4)],
        [(17, 5), (18, 5), (19, 4)],
    )
    # Upper-left diagonal petal
    draw_petal(
        [(11, 7), (7, 4), (7, 2), (9, 2), (13, 5)],
        [(8, 3), (9, 3), (9, 4), (10, 4)],
        [(10, 5), (11, 5)],
        [(11, 6)],
    )
    # Upper-right diagonal petal
    draw_petal(
        [(20, 7), (24, 4), (24, 2), (22, 2), (18, 5)],
        [(22, 3), (21, 4)],
        [(23, 3), (22, 4), (21, 5)],
        [(20, 5), (20, 6)],
    )
    # Left horizontal petal
    draw_petal(
        [(12, 8), (5, 8), (4, 6), (6, 5), (12, 6)],
        [(5, 6), (6, 6), (7, 6), (8, 6), (6, 7), (7, 7)],
        [(8, 7), (9, 7)],
        [(10, 7), (11, 7)],
    )
    # Right horizontal petal
    draw_petal(
        [(19, 8), (26, 8), (27, 6), (25, 5), (19, 6)],
        [(24, 6), (25, 6)],
        [(22, 6), (23, 6), (24, 7), (25, 7)],
        [(20, 7), (21, 7), (22, 7), (23, 7)],
    )
    # Lower-left side petal resting near left rim while leaving silver rim (7..9, 12..14) visible
    draw_petal(
        [(12, 9), (6, 11), (5, 10), (6, 8), (12, 8)],
        [(6, 9), (7, 9), (8, 9)],
        [(7, 10), (8, 10), (9, 9)],
        [(10, 9), (11, 9)],
    )
    # Lower-right side petal leaving right silver rim (22..24, 12..14) visible
    draw_petal(
        [(19, 9), (25, 11), (26, 10), (25, 8), (19, 8)],
        [(23, 9), (24, 9)],
        [(22, 9), (23, 10), (24, 10)],
        [(20, 9), (21, 9), (22, 10)],
    )

    # Three lush front petals spilling DOWN over the front silver rim (y=10..19)
    # Cast shadow on silver thimble wall directly under drooping petal tips
    c.hline(10, 13, 18, steel[1])
    c.hline(14, 17, 19, steel[1])
    c.hline(18, 21, 18, steel[0])

    # Front-left spilling petal (x=9..13, y=10..17)
    c.poly([(11, 10), (9, 14), (10, 17), (12, 17), (13, 14), (13, 10)], fill=white[5], outline=white[0])
    c.vline(11, 11, 15, white[6])
    c.vline(10, 13, 15, white[6])
    c.vline(12, 12, 16, white[4])
    c.px(11, 16, white[4])

    # Front-right spilling petal (x=18..22, y=10..17)
    c.poly([(18, 10), (18, 14), (19, 17), (21, 17), (22, 14), (20, 10)], fill=white[4], outline=white[0])
    c.vline(19, 11, 14, white[5])
    c.vline(20, 12, 16, white[4])
    c.vline(21, 13, 15, white[3])
    c.px(20, 16, white[3])

    # Front-center main spilling petal (x=13..18, y=10..18) overlapping front rim
    c.poly([(14, 10), (13, 14), (14, 18), (17, 18), (18, 14), (17, 10)], fill=white[5], outline=white[0])
    c.vline(14, 11, 16, white[6])
    c.vline(15, 11, 16, white[6])
    c.vline(16, 11, 16, white[5])
    c.vline(17, 13, 16, white[3])
    c.hline(15, 16, 17, white[4])

    # Domed yellow daisy center (x=12..19, y=6..10)
    center_spans = {
        6: (13, 18),
        7: (12, 19),
        8: (12, 19),
        9: (12, 19),
        10: (13, 18),
    }
    for y, (x1, x2) in center_spans.items():
        c.hline(x1, x2, y, yel[0])
    c.hline(13, 18, 7, yel[4])
    c.hline(13, 18, 8, yel[4])
    c.hline(13, 18, 9, yel[3])
    # Top-left highlight & textured pollen stipple
    c.px(14, 6, yel[2])
    c.px(15, 6, yel[2])
    c.px(13, 7, yel[5])
    c.px(14, 7, yel[5])
    c.px(15, 7, yel[5])
    c.px(13, 8, yel[5])
    c.px(15, 8, org[3])
    c.px(17, 8, org[3])
    c.px(18, 8, yel[2])
    c.px(14, 9, org[3])
    c.px(16, 9, org[3])
    c.px(17, 9, yel[2])
    c.px(18, 9, yel[1])

    return c.img


def draw_maple_key_tongs_lounger():
    c = SpriteCanvas(48, 32)
    cedar = RAMPS["cedar"]
    cha = RAMPS["cha"]
    wood = RAMPS["wood"]
    pav = RAMPS["pavement"]

    # Ground contact shadow under hinge clasp, daybed belly, and two twig feet
    c.hline(10, 17, 25, pav[1])
    c.hline(11, 25, 26, pav[1])
    c.hline(34, 42, 26, pav[1])
    c.hline(16, 43, 27, pav[1])
    c.hline(18, 25, 27, pav[0])
    c.hline(35, 41, 27, pav[0])
    c.hline(17, 43, 28, pav[1])
    c.hline(19, 25, 28, pav[0])
    c.hline(35, 41, 28, pav[0])
    c.hline(18, 26, 29, pav[0])
    c.hline(34, 42, 29, pav[0])
    c.hline(19, 25, 30, pav[1])
    c.hline(35, 41, 30, pav[1])

    # Far/back ends of the two transverse twig feet peeking behind the horizontal wing
    # Left twig back end
    c.poly([(17, 13), (19, 12), (21, 15), (18, 16)], fill=wood[3], outline=wood[0])
    c.px(18, 13, wood[5])
    c.px(19, 14, wood[4])
    # Right twig back end with tiny fork tip
    c.poly([(32, 11), (34, 10), (37, 13), (34, 14)], fill=wood[3], outline=wood[0])
    c.px(33, 11, wood[5])
    c.px(34, 12, wood[4])
    c.px(35, 10, wood[0])
    c.px(36, 9, wood[0])
    c.px(35, 11, wood[4])

    # Horizontal daybed maple wing (x=18..45, y=12..23) lying across the two twig feet
    # Scanlines indexed by x for smooth asymmetrical samara paddle contour
    horiz_x_spans = {}
    for x in range(18, 46):
        if x <= 20:
            y1, y2 = 16, 22
        elif x <= 22:
            y1, y2 = 15, 22
        elif x <= 25:
            y1, y2 = 14, 23
        elif x <= 28:
            y1, y2 = 13, 23
        elif x <= 38:
            y1, y2 = 12, 23
        elif x <= 41:
            y1, y2 = 13, 22
        elif x <= 43:
            y1, y2 = 14, 21
        elif x == 44:
            y1, y2 = 15, 20
        else:
            y1, y2 = 16, 19
        horiz_x_spans[x] = (y1, y2)

    for x, (y1, y2) in horiz_x_spans.items():
        c.vline(x, y1, y2, cedar[0])
        if y2 - y1 >= 2:
            c.vline(x, y1 + 1, y2 - 1, cedar[5])

    # Shading on horizontal wing top plane & thick front woody leading rib
    for x in range(19, 45):
        y1, y2 = horiz_x_spans[x]
        # Luminous top-left papery blade highlight
        if 25 <= x <= 40:
            c.px(x, y1 + 1, cedar[6])
            c.px(x, y1 + 2, cedar[6])
        elif 21 <= x <= 24:
            c.px(x, y1 + 1, cedar[4])
        # Slight dip shading near hinge neck
        if x <= 23:
            for yy in range(y1 + 1, y2):
                c.px(x, yy, cedar[4] if yy < y2 - 1 else cedar[2])
        # Thick rigid leading-edge maple rib along front edge (y2-2 .. y2-1)
        if x <= 43 and y2 - y1 >= 4:
            c.px(x, y2 - 2, cedar[4] if x < 38 else cedar[3])
            c.px(x, y2 - 1, cedar[2] if x < 34 else cedar[1])
            c.px(x, y2, wood[0])

    # Branching curved samara venation sweeping across horizontal wing blade
    vein_paths = [
        [(22, 20), (23, 19), (24, 18), (25, 17), (26, 16), (27, 15)],
        [(26, 20), (27, 19), (28, 18), (29, 17), (30, 16), (31, 14), (32, 13)],
        [(29, 17), (31, 17), (32, 16)],
        [(31, 20), (32, 19), (33, 18), (34, 17), (35, 15), (36, 14), (37, 13)],
        [(34, 17), (36, 17), (37, 16), (38, 15)],
        [(36, 20), (37, 19), (38, 18), (39, 17), (40, 16), (41, 15), (42, 15)],
        [(39, 18), (41, 18), (42, 17), (43, 17)],
    ]
    for path in vein_paths:
        for i, (vx, vy) in enumerate(path):
            c.px(vx, vy, cedar[3] if i < len(path) - 1 else cedar[4])
            if i == 0:
                c.px(vx, vy, cedar[2])

    # Raised backrest maple wing (x=2..16, y=2..18) reclining upward-left in 3/4 view
    back_y_spans = {
        2: (6, 10),
        3: (4, 12),
        4: (3, 13),
        5: (2, 14),
        6: (2, 15),
        7: (2, 15),
        8: (2, 15),
        9: (3, 16),
        10: (3, 16),
        11: (4, 16),
        12: (5, 16),
        13: (6, 16),
        14: (7, 16),
        15: (8, 15),
        16: (10, 15),
    }
    for y, (x1, x2) in back_y_spans.items():
        c.hline(x1, x2, y, cedar[0])
        if x2 - x1 >= 2:
            c.hline(x1 + 1, x2 - 1, y, cedar[5])

    # Backrest top-left highlights, thick outer-left spine rib, and lower-right hinge curve shade
    for y in range(3, 16):
        x1, x2 = back_y_spans[y]
        # Outer-left thick dorsal rib of the raised maple wing
        c.px(x1, y, wood[0])
        c.px(x1 + 1, y, cedar[6] if y <= 10 else cedar[5])
        if x1 + 2 < x2:
            c.px(x1 + 2, y, cedar[3] if y <= 11 else cedar[2])
        # Broad lit upper blade
        if 3 <= y <= 9:
            for xx in range(x1 + 3, min(x2, x1 + 8)):
                c.px(xx, y, cedar[6])
        # Lower reclining crease near hinge
        if y >= 12:
            for xx in range(x1 + 3, x2):
                c.px(xx, y, cedar[4] if y < 14 else cedar[3])

    # Fanning samara veins on the raised backrest wing
    back_veins = [
        [(5, 6), (7, 5), (9, 4), (10, 4)],
        [(5, 8), (7, 7), (9, 7), (11, 6), (13, 6)],
        [(9, 7), (10, 5)],
        [(6, 10), (8, 9), (10, 9), (12, 8), (14, 8)],
        [(10, 9), (12, 10), (14, 10)],
        [(8, 12), (10, 12), (12, 11), (14, 12)],
        [(9, 14), (11, 13), (13, 14)],
    ]
    for path in back_veins:
        for i, (vx, vy) in enumerate(path):
            c.px(vx, vy, cedar[3] if i > 0 else cedar[2])

    # Two plump round maple seed ends meeting at the hinge joint (x=10..20, y=15..22)
    # Left seed nutlet (base of backrest wing: x=10..15, y=15..20)
    left_nut = {
        15: (11, 14),
        16: (10, 15),
        17: (10, 15),
        18: (10, 15),
        19: (10, 15),
        20: (11, 14),
    }
    for y, (x1, x2) in left_nut.items():
        c.hline(x1, x2, y, cha[0])
        if 15 < y < 20:
            c.hline(x1 + 1, x2 - 1, y, cha[5])
    c.px(11, 16, cha[6])
    c.px(12, 16, cha[6])
    c.px(11, 17, cha[6])
    c.px(12, 17, cha[3])
    c.px(13, 18, cha[2])
    c.px(14, 18, cha[3])
    c.px(12, 19, cha[3])
    c.px(13, 19, cha[2])
    c.px(14, 19, cha[1])

    # Right seed nutlet (base of horizontal wing: x=15..20, y=16..22, meeting left nutlet at x=15)
    right_nut = {
        16: (16, 19),
        17: (15, 20),
        18: (15, 20),
        19: (15, 20),
        20: (15, 20),
        21: (15, 20),
        22: (16, 19),
    }
    for y, (x1, x2) in right_nut.items():
        c.hline(x1, x2, y, cha[0])
        if 16 < y < 22:
            c.hline(x1 + 1, x2 - 1, y, cha[5])
    c.px(16, 17, cha[6])
    c.px(17, 17, cha[6])
    c.px(16, 18, cha[6])
    c.px(17, 19, cha[3])
    c.px(18, 19, cha[2])
    c.px(17, 20, cha[2])
    c.px(18, 20, cha[3])
    c.px(19, 20, cha[2])
    c.px(17, 21, cha[2])
    c.px(18, 21, cha[1])
    c.px(19, 21, cha[1])

    # Tongs-like curved V-pedicel stem clasp joining the two round seed ends (x=8..16, y=19..24)
    c.px(10, 19, wood[0])
    c.px(9, 20, wood[0])
    c.px(10, 20, wood[5])
    c.px(11, 20, wood[0])
    c.px(8, 21, wood[0])
    c.px(9, 21, wood[6])
    c.px(10, 21, wood[3])
    c.px(8, 22, wood[0])
    c.px(9, 22, wood[5])
    c.px(10, 22, wood[4])
    c.px(11, 22, wood[0])
    c.px(12, 22, wood[0])
    c.px(13, 22, wood[4])
    c.px(14, 22, wood[3])
    c.px(15, 22, wood[0])
    c.hline(9, 14, 23, wood[0])
    c.hline(10, 12, 23, wood[3])
    c.hline(10, 13, 24, wood[0])

    # Front legs of the two rustic forked twig feet emerging under the horizontal wing
    # Twig foot 1 (left support: x=18..25, y=23..29)
    c.poly([(20, 23), (23, 23), (25, 28), (22, 29)], fill=wood[3], outline=wood[0])
    c.px(21, 24, wood[5])
    c.px(22, 25, wood[5])
    c.px(22, 26, wood[4])
    c.px(23, 27, wood[4])
    c.px(23, 28, wood[6])  # Cut twig end grain highlight
    c.px(24, 27, wood[1])
    # Small side twig fork on left foot
    c.px(19, 25, wood[0])
    c.px(20, 25, wood[5])
    c.px(18, 26, wood[0])
    c.px(19, 26, wood[4])
    c.px(20, 26, wood[2])
    c.px(18, 27, wood[0])
    c.px(19, 27, wood[0])
    c.px(20, 27, wood[0])

    # Twig foot 2 (right support: x=35..42, y=23..29)
    c.poly([(35, 23), (38, 23), (40, 28), (37, 29)], fill=wood[3], outline=wood[0])
    c.px(36, 24, wood[5])
    c.px(37, 25, wood[5])
    c.px(37, 26, wood[4])
    c.px(38, 27, wood[4])
    c.px(38, 28, wood[6])  # Cut twig end grain highlight
    c.px(39, 27, wood[1])
    # Small side twig fork on right foot
    c.px(39, 25, wood[4])
    c.px(40, 25, wood[0])
    c.px(40, 26, wood[5])
    c.px(41, 26, wood[0])
    c.px(40, 27, wood[0])
    c.px(41, 27, wood[3])
    c.px(42, 27, wood[0])
    c.px(41, 28, wood[0])

    return c.img


def main():
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tulip-crank-phonograph", 32, 32, draw_tulip_crank_phonograph()),
        ("fa-thimble-garden-roller-skate", 32, 32, draw_thimble_garden_roller_skate()),
        ("fa-maple-key-tongs-lounger", 48, 32, draw_maple_key_tongs_lounger()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()