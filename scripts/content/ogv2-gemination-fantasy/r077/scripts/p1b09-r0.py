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
VALID_RGBS = {rgba[:3] for ramp in PAL.values() for rgba in ramp}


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

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)

    def ellipse_px(self, cx, cy, rx, ry, color):
        x0 = int(math.floor(cx - rx - 1))
        x1 = int(math.ceil(cx + rx + 1))
        y0 = int(math.floor(cy - ry - 1))
        y1 = int(math.ceil(cy + ry + 1))
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                dx = (x - cx) / max(rx, 0.001)
                dy = (y - cy) / max(ry, 0.001)
                if dx * dx + dy * dy <= 1.0:
                    self.px(x, y, color)


def draw_bell_cap(c, cx, top_y, felt, band, bow_side=-1):
    """Draw a 17x13 bell-shaped felt cap in 3/4 top-down view with wide downturned brim."""
    f0 = felt[0]
    f1 = felt[1]
    f2 = felt[2]
    f3 = felt[3]
    f4 = felt[4]
    f5 = felt[5]
    f6 = felt[6] if len(felt) > 6 else felt[5]

    b1 = band[1]
    b2 = band[2]
    b3 = band[3]
    b4 = band[4]
    b5 = band[5] if len(band) > 5 else band[4]

    # dy = 0: rounded bell crown apex
    c.hline(cx - 2, cx + 2, top_y + 0, f0)

    # dy = 1: upper bell dome (3/4 top plane lit from top-left)
    y = top_y + 1
    c.px(cx - 4, y, f0)
    c.hline(cx - 3, cx - 1, y, f5)
    c.hline(cx + 0, cx + 1, y, f4)
    c.hline(cx + 2, cx + 3, y, f3)
    c.px(cx + 4, y, f0)

    # dy = 2: crown top plane highlight
    y = top_y + 2
    c.px(cx - 5, y, f0)
    c.px(cx - 4, y, f5)
    c.hline(cx - 3, cx - 1, y, f6)
    c.hline(cx + 0, cx + 1, y, f4)
    c.hline(cx + 2, cx + 3, y, f3)
    c.px(cx + 4, y, f2)
    c.px(cx + 5, y, f0)

    # dy = 3: mid bell crown
    y = top_y + 3
    c.px(cx - 5, y, f0)
    c.hline(cx - 4, cx - 2, y, f5)
    c.hline(cx - 1, cx + 1, y, f4)
    c.hline(cx + 2, cx + 3, y, f3)
    c.px(cx + 4, y, f2)
    c.px(cx + 5, y, f0)
    # Soft felt wool nap pixel
    c.px(cx - 1, y, f5)

    # dy = 4: lower bell crown before hatband
    y = top_y + 4
    c.px(cx - 5, y, f0)
    c.hline(cx - 4, cx - 2, y, f4)
    c.hline(cx - 1, cx + 1, y, f3)
    c.hline(cx + 2, cx + 3, y, f2)
    c.px(cx + 4, y, f1)
    c.px(cx + 5, y, f0)

    # dy = 5: curved 3/4 hatband at sides, crown dipping in front
    y = top_y + 5
    c.px(cx - 6, y, f0)
    c.px(cx - 5, y, b4)
    c.px(cx - 4, y, b5)
    c.px(cx - 3, y, b4)
    c.hline(cx - 2, cx - 1, y, f4)
    c.hline(cx + 0, cx + 1, y, f3)
    c.px(cx + 2, y, f2)
    c.px(cx + 3, y, b3)
    c.px(cx + 4, y, b2)
    c.px(cx + 5, y, b1)
    c.px(cx + 6, y, f0)

    # dy = 6: brim shoulders flare out + front curve of hatband
    y = top_y + 6
    c.px(cx - 7, y, f0)
    c.hline(cx - 6, cx - 4, y, f5)
    c.px(cx - 3, y, b4)
    c.px(cx - 2, y, b4)
    c.px(cx - 1, y, b3)
    c.px(cx + 0, y, b3)
    c.px(cx + 1, y, b2)
    c.px(cx + 2, y, b2)
    c.px(cx + 3, y, b1)
    c.hline(cx + 4, cx + 5, y, f2)
    c.px(cx + 6, y, f1)
    c.px(cx + 7, y, f0)

    # Ribbon bow / fold accent on hatband
    if bow_side < 0:
        c.px(cx - 4, top_y + 5, b5)
        c.px(cx - 3, top_y + 5, b2)
        c.px(cx - 4, top_y + 6, b4)
    else:
        c.px(cx + 3, top_y + 5, b4)
        c.px(cx + 4, top_y + 5, b3)
        c.px(cx + 3, top_y + 6, b3)

    # dy = 7: wide downturned bell brim upper slope (17px wide)
    y = top_y + 7
    c.px(cx - 8, y, f0)
    c.hline(cx - 7, cx - 4, y, f5)
    c.hline(cx - 3, cx - 1, y, f4)
    c.hline(cx + 0, cx + 2, y, f3)
    c.hline(cx + 3, cx + 5, y, f2)
    c.hline(cx + 6, cx + 7, y, f1)
    c.px(cx + 8, y, f0)

    # dy = 8: wide downturned bell brim mid slope
    y = top_y + 8
    c.px(cx - 8, y, f0)
    c.px(cx - 7, y, f4)
    c.hline(cx - 6, cx - 4, y, f5)
    c.hline(cx - 3, cx - 1, y, f4)
    c.hline(cx + 0, cx + 2, y, f3)
    c.hline(cx + 3, cx + 5, y, f2)
    c.hline(cx + 6, cx + 7, y, f1)
    c.px(cx + 8, y, f0)
    c.px(cx + 1, y, f4)  # subtle felt nap highlight

    # dy = 9: lower drooping bell skirt of brim
    y = top_y + 9
    c.px(cx - 8, y, f0)
    c.px(cx - 7, y, f3)
    c.hline(cx - 6, cx - 4, y, f4)
    c.hline(cx - 3, cx + 0, y, f3)
    c.hline(cx + 1, cx + 4, y, f2)
    c.hline(cx + 5, cx + 7, y, f1)
    c.px(cx + 8, y, f0)

    # dy = 10: downturned outer rim edge curving forward-down
    y = top_y + 10
    c.px(cx - 7, y, f0)
    c.hline(cx - 6, cx - 5, y, f2)
    c.hline(cx - 4, cx - 1, y, f3)
    c.hline(cx + 0, cx + 3, y, f2)
    c.hline(cx + 4, cx + 6, y, f1)
    c.px(cx + 7, y, f0)

    # dy = 11: thick rolled felt front lip & side outline
    y = top_y + 11
    c.hline(cx - 6, cx - 4, y, f0)
    c.hline(cx - 3, cx + 0, y, f2)
    c.hline(cx + 1, cx + 3, y, f1)
    c.hline(cx + 4, cx + 6, y, f0)

    # dy = 12: bottom front contour of downturned bell brim
    c.hline(cx - 3, cx + 3, top_y + 12, f0)


def make_felt_bell_cap_tree():
    """32x48 px: Three bell-shaped felt caps on blunt arms of a freestanding wood rack."""
    c = SpriteCanvas(32, 48)
    wood = PAL["wood"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under splayed wooden cross-base
    c.ellipse_px(15.0, 43.5, 9.5, 2.5, pav[1])
    c.ellipse_px(15.0, 43.5, 7.5, 1.8, pav[0])
    c.hline(6, 12, 45, pav[1])
    c.hline(7, 11, 45, pav[0])
    c.hline(19, 25, 45, pav[1])
    c.hline(20, 24, 45, pav[0])
    c.hline(8, 11, 46, pav[1])
    c.hline(20, 23, 46, pav[1])

    # 2. Freestanding wood rack: back splayed feet (3/4 top planes visible)
    # Back-left foot
    c.hline(8, 12, 38, wood[0])
    c.px(7, 39, wood[0])
    c.hline(8, 11, 39, wood[5])
    c.px(12, 39, wood[4])
    c.px(7, 40, wood[0])
    c.hline(8, 12, 40, wood[3])
    c.hline(8, 12, 41, wood[0])

    # Back-right foot
    c.hline(18, 22, 38, wood[0])
    c.px(18, 39, wood[3])
    c.hline(19, 22, 39, wood[4])
    c.px(23, 39, wood[0])
    c.hline(18, 22, 40, wood[2])
    c.px(23, 40, wood[0])
    c.hline(18, 22, 41, wood[0])

    # 3. Central turned wooden post (x = 13..17, y = 14..42)
    for y in range(15, 42):
        c.px(13, y, wood[0])
        c.px(14, y, wood[5])
        c.px(15, y, wood[4])
        c.px(16, y, wood[2])
        c.px(17, y, wood[0])

    # Turned wooden finial at top of main post (peeking beside top arm at x = 14..17, y = 13..16)
    c.hline(15, 16, 13, wood[0])
    c.px(14, 14, wood[0])
    c.px(15, 14, wood[6])
    c.px(16, 14, wood[4])
    c.px(17, 14, wood[0])
    c.px(15, 15, wood[5])
    c.px(16, 15, wood[3])

    # Turned decorative ring collars on post
    for ry in (19, 29, 38):
        c.px(12, ry, wood[0])
        c.px(13, ry, wood[5])
        c.px(14, ry, wood[6])
        c.px(15, ry, wood[4])
        c.px(16, ry, wood[3])
        c.px(17, ry, wood[1])
        c.px(18, ry, wood[0])

    # Lower hub block & front splayed feet (3/4 perspective with top bevel + front face)
    c.rect(13, 39, 17, 42, wood[3])
    c.vline(13, 39, 42, wood[0])
    c.vline(14, 39, 42, wood[5])
    c.vline(16, 39, 42, wood[2])
    c.vline(17, 39, 42, wood[0])
    c.hline(14, 16, 43, wood[0])

    # Front-left splayed foot (x = 6..13, y = 40..45)
    c.poly([(13, 40), (7, 42), (7, 44), (13, 42)], fill=wood[4])
    c.hline(11, 13, 40, wood[0])
    c.hline(9, 10, 41, wood[0])
    c.hline(7, 8, 42, wood[0])
    # Bright top plane of front-left leg
    c.hline(11, 13, 41, wood[6])
    c.hline(9, 10, 42, wood[6])
    c.hline(7, 8, 43, wood[5])
    # Front face of front-left leg
    c.hline(11, 13, 42, wood[3])
    c.hline(9, 10, 43, wood[3])
    c.hline(7, 8, 44, wood[3])
    # Outline front-left leg
    c.px(6, 43, wood[0])
    c.px(6, 44, wood[0])
    c.hline(7, 9, 45, wood[0])
    c.hline(10, 11, 44, wood[0])
    c.hline(12, 13, 43, wood[0])

    # Front-right splayed foot (x = 17..24, y = 40..45)
    c.hline(17, 19, 40, wood[0])
    c.hline(20, 21, 41, wood[0])
    c.hline(22, 23, 42, wood[0])
    # Top bevel plane of front-right leg
    c.hline(17, 19, 41, wood[4])
    c.hline(20, 21, 42, wood[4])
    c.hline(22, 23, 43, wood[4])
    # Shaded front face of front-right leg
    c.hline(17, 19, 42, wood[2])
    c.hline(20, 21, 43, wood[2])
    c.hline(22, 23, 44, wood[1])
    # Outline front-right leg
    c.px(24, 43, wood[0])
    c.px(24, 44, wood[0])
    c.hline(21, 23, 45, wood[0])
    c.hline(19, 20, 44, wood[0])
    c.hline(17, 18, 43, wood[0])

    # 4. Blunt wooden arms branching to three heights
    # Top blunt arm (angling up-left from post y=16..18 into top cap underside at cx=12, y=14)
    c.px(11, 14, wood[0])
    c.px(12, 14, wood[5])
    c.px(13, 14, wood[3])
    c.px(11, 15, wood[0])
    c.px(12, 15, wood[5])
    c.px(13, 15, wood[4])
    c.px(14, 15, wood[2])
    c.px(12, 16, wood[0])
    c.px(13, 16, wood[5])
    c.px(14, 16, wood[3])
    c.px(13, 17, wood[0])

    # Mid-right blunt arm (angling out-up-right from post y=27..30 to mid-right cap at cx=22, y=26)
    arm_r = [
        (17, 27, 20, wood[0]),
        (17, 28, 19, wood[4]),
        (17, 29, 19, wood[2]),
        (17, 30, 19, wood[0]),
    ]
    for x0, y, x1, col in arm_r:
        c.hline(x0, x1, y, col)
    # Diagonal extension up to blunt tip under cap 2 (x = 19..23, y = 25..29)
    c.hline(19, 21, 26, wood[0])
    c.hline(19, 22, 27, wood[4])
    c.hline(19, 22, 28, wood[2])
    c.hline(19, 21, 29, wood[0])
    # Blunt upturned peg tip entering underside of mid-right cap
    c.px(21, 25, wood[0])
    c.px(22, 25, wood[5])
    c.px(23, 25, wood[3])
    c.px(24, 25, wood[0])
    c.px(22, 26, wood[4])
    c.px(23, 26, wood[2])
    c.px(24, 26, wood[0])
    c.px(23, 27, wood[1])
    c.px(24, 27, wood[0])
    c.hline(22, 23, 28, wood[0])

    # Low-left blunt arm (angling out-up-left from post y=35..38 to low-left cap at cx=9, y=34)
    c.hline(11, 13, 35, wood[0])
    c.hline(10, 13, 36, wood[5])
    c.hline(10, 13, 37, wood[3])
    c.hline(11, 13, 38, wood[0])
    # Blunt upturned peg tip entering underside of low-left cap
    c.px(7, 34, wood[0])
    c.px(8, 34, wood[5])
    c.px(9, 34, wood[4])
    c.px(10, 34, wood[0])
    c.px(7, 35, wood[0])
    c.px(8, 35, wood[6])
    c.px(9, 35, wood[4])
    c.px(10, 35, wood[3])
    c.px(8, 36, wood[0])
    c.px(9, 36, wood[3])
    c.hline(9, 10, 37, wood[0])

    # 5. Three bell-shaped felt caps with wide downturned brims at three distinct heights
    # Height 1 (Top): Burgundy/russet felt cap with woven straw band (y = 2..14)
    draw_bell_cap(c, cx=12, top_y=2, felt=PAL["aka"], band=PAL["straw"], bow_side=-1)

    # Height 2 (Middle-Right): Indigo/navy felt cap with warm cedar band (y = 14..26)
    draw_bell_cap(c, cx=22, top_y=14, felt=PAL["navy"], band=PAL["cedar"], bow_side=1)

    # Height 3 (Lower-Left): Olive/moss felt cap with dark russet-brown band (y = 22..34)
    draw_bell_cap(c, cx=9, top_y=22, felt=PAL["moss"], band=PAL["cha"], bow_side=-1)

    # Re-emphasize blunt wooden peg necks tucking cleanly right under each downturned brim lip
    c.px(12, 14, wood[4])
    c.px(13, 14, wood[2])
    c.px(22, 26, wood[4])
    c.px(23, 26, wood[2])
    c.px(8, 34, wood[5])
    c.px(9, 34, wood[3])

    return c.img


def draw_leaf_lobe(c, cx, cy, rx, ry, fol, highlight_top=True):
    """Draw a broad rounded radish leaf paddle with dark outline and sunlit green volume."""
    c.ellipse_px(cx, cy, rx + 0.8, ry + 0.8, fol[0])
    c.ellipse_px(cx, cy, rx, ry, fol[3])
    c.ellipse_px(cx - 0.5, cy - 0.5, rx * 0.78, ry * 0.78, fol[4])
    if highlight_top:
        c.ellipse_px(cx - 0.8, cy - 0.8, rx * 0.48, ry * 0.48, fol[5])


def make_radish_wash_crate():
    """32x32 px: Three long white radishes leaning root-down in slatted wash crate, broad green tops spilling over high back."""
    c = SpriteCanvas(32, 32)
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    white = PAL["white"]
    fol = PAL["foliage"]
    mid = PAL["midori"]
    pav = PAL["pavement"]
    tile = PAL["tile"]

    # 1. Ground contact shadow + subtle wash water dampness
    c.rect(3, 28, 28, 29, pav[1])
    c.rect(4, 28, 27, 29, pav[0])
    c.hline(5, 26, 30, pav[1])
    c.hline(8, 23, 30, pav[0])
    c.px(2, 28, pav[1])
    c.px(29, 28, pav[1])
    # Tiny wet wash glints on ground shadow
    c.px(7, 29, tile[2])
    c.px(23, 29, tile[3])
    c.px(24, 29, tile[1])

    # 2. Slatted wash crate: high back wall & dark damp interior bed (y = 8..24)
    # Back corner posts (high back rises to y = 8)
    # Left back post (x = 4..6, y = 8..18)
    c.rect(4, 8, 6, 18, cedar[0])
    c.px(5, 9, cedar[6])
    c.vline(5, 10, 17, cedar[4])
    # Right back post (x = 25..27, y = 8..18)
    c.rect(25, 8, 27, 18, cedar[0])
    c.px(26, 9, cedar[5])
    c.vline(26, 10, 17, cedar[3])

    # High back horizontal slats (x = 6..25)
    c.hline(6, 25, 8, cedar[0])
    c.hline(6, 25, 9, cedar[4])
    c.hline(6, 25, 10, cedar[3])
    c.hline(6, 25, 11, wood[1])  # slat gap
    c.hline(6, 25, 12, wood[3])
    c.hline(6, 25, 13, wood[2])
    c.hline(6, 25, 14, wood[0])  # slat gap
    c.hline(6, 25, 15, wood[2])

    # Damp slatted crate interior bed (y = 16..24, x = 5..26)
    c.rect(5, 16, 26, 24, wood[1])
    for sy in (17, 20, 23):
        c.hline(5, 26, sy, wood[2])
    for sy in (18, 21):
        c.hline(5, 26, sy, wood[0])

    # 3. Broad green radish tops spilling abundantly over the high back (y = 1..12)
    # Outer overhanging lobes draping backward and sideways over the high back rail
    draw_leaf_lobe(c, 5.0, 6.5, 2.8, 2.2, fol, highlight_top=True)   # spills over back-left
    draw_leaf_lobe(c, 26.2, 7.0, 2.8, 2.2, fol, highlight_top=False) # spills over back-right
    c.px(25, 6, fol[4])
    c.px(26, 6, fol[4])

    # Main lush broad green leaf clusters behind/above the three radishes
    draw_leaf_lobe(c, 9.0, 4.8, 3.3, 2.8, fol, highlight_top=True)
    draw_leaf_lobe(c, 19.5, 4.5, 3.4, 2.8, fol, highlight_top=True)
    draw_leaf_lobe(c, 14.5, 3.8, 3.8, 2.8, fol, highlight_top=True)

    # Secondary overlapping broad front-top leaf paddles
    draw_leaf_lobe(c, 11.2, 6.8, 2.6, 2.2, fol, highlight_top=True)
    draw_leaf_lobe(c, 22.0, 6.8, 2.7, 2.2, fol, highlight_top=True)
    draw_leaf_lobe(c, 16.2, 6.2, 2.9, 2.3, fol, highlight_top=True)

    # Leave visible peek of high back corner posts (y=10..15) & small shaded glimpse of top back slat
    # Under-leaf cast shadow on top back wooden rail where greens spill over
    c.px(5, 9, cedar[3])
    c.px(5, 10, cedar[5])
    c.px(26, 10, cedar[4])
    c.px(12, 9, wood[1])
    c.px(19, 9, wood[1])

    # Crisp bright midribs & leaf-edge notches so broad leaves read sharply at 1x
    # Left cluster veins
    c.px(9, 9, fol[6])
    c.px(8, 8, fol[6])
    c.px(8, 6, fol[6])
    c.px(7, 5, fol[6])
    c.px(5, 6, fol[5])
    c.px(4, 6, fol[6])
    # Center cluster veins
    c.px(15, 9, fol[6])
    c.px(15, 7, fol[6])
    c.px(15, 5, fol[6])
    c.px(14, 3, fol[6])
    c.px(17, 6, fol[5])
    c.px(13, 6, fol[2])  # cleft between lobes
    c.px(12, 4, fol[1])
    # Right cluster veins
    c.px(21, 9, fol[6])
    c.px(21, 7, fol[6])
    c.px(20, 5, fol[6])
    c.px(22, 6, fol[5])
    c.px(25, 7, fol[5])
    c.px(27, 7, fol[4])
    c.px(18, 5, fol[2])  # cleft between lobes
    c.px(23, 8, fol[2])

    # 4. Angled slatted side walls stepping from high back (y = 10) down to low front (y = 19)
    # Left side wall (x = 3..6)
    for i, y in enumerate(range(11, 20)):
        x_out = 4 if i < 4 else 3
        c.px(x_out, y, cedar[0])
        c.px(x_out + 1, y, cedar[5] if i in (0, 1, 4, 5) else cedar[4])
        c.px(x_out + 2, y, cedar[0] if i in (3, 7) else wood[2])
    # Slatted side slot on left side wall
    c.px(4, 16, wood[0])
    c.px(4, 22, wood[0])

    # Right side wall (x = 25..28)
    for i, y in enumerate(range(11, 20)):
        x_out = 27 if i < 4 else 28
        c.px(x_out, y, cedar[0])
        c.px(x_out - 1, y, cedar[4] if i in (0, 1, 4, 5) else cedar[2])
        c.px(x_out - 2, y, cedar[0] if i in (3, 7) else wood[1])
    c.px(27, 16, wood[0])

    # 5. Three long white radishes leaning root-down toward the low front slats
    def draw_radish(crown_x, crown_y, lean_dx):
        # Leaf stalks emerging from crown into greens above
        c.px(crown_x - 1, crown_y - 2, fol[5])
        c.px(crown_x, crown_y - 2, fol[6])
        c.px(crown_x + 1, crown_y - 2, fol[3])
        c.px(crown_x - 1, crown_y - 1, fol[6])
        c.px(crown_x, crown_y - 1, fol[5])
        c.px(crown_x + 1, crown_y - 1, fol[4])
        c.px(crown_x + 2, crown_y - 1, fol[2])

        # Crown shoulder (pale green daikon neck transitioning to crisp white)
        y0 = crown_y
        c.px(crown_x - 2, y0, white[0])
        c.px(crown_x - 1, y0, mid[6])
        c.px(crown_x + 0, y0, mid[6])
        c.px(crown_x + 1, y0, mid[5])
        c.px(crown_x + 2, y0, mid[3])
        c.px(crown_x + 3, y0, white[0])

        # Long plump cylindrical white body leaning down-forward toward low front
        total_len = 14
        for dy in range(1, total_len + 1):
            y = crown_y + dy
            shift = int(round((dy / total_len) * lean_dx))
            cx = crown_x + shift

            if dy <= 6:
                # Plump upper-mid radish body (6px wide including outline)
                c.px(cx - 2, y, white[0])
                c.px(cx - 1, y, white[6])
                c.px(cx + 0, y, white[6] if dy <= 3 else white[5])
                c.px(cx + 1, y, white[4])
                c.px(cx + 2, y, white[2])
                c.px(cx + 3, y, white[0])
                if dy == 1:
                    c.px(cx - 1, y, mid[7])
                    c.px(cx + 2, y, mid[5])
                if dy == 4:
                    c.px(cx + 1, y, white[3])  # subtle rootlet dimple
            elif dy <= 10:
                # Tapering lower cylinder (5px wide)
                c.px(cx - 2, y, white[0])
                c.px(cx - 1, y, white[6] if dy <= 8 else white[5])
                c.px(cx + 0, y, white[4])
                c.px(cx + 1, y, white[2])
                c.px(cx + 2, y, white[0])
                if dy == 8:
                    c.px(cx + 0, y, white[3])
            elif dy <= 12:
                # Narrower root cone resting against inner front slats (4px wide)
                c.px(cx - 1, y, white[0])
                c.px(cx + 0, y, white[5])
                c.px(cx + 1, y, white[3])
                c.px(cx + 2, y, white[0])
            else:
                # Tapered root tip peeking down behind/between low front slats
                c.px(cx + 0, y, white[4])
                c.px(cx + 1, y, white[2])

    # Draw left, right, then prominent center radish
    draw_radish(crown_x=9, crown_y=11, lean_dx=1.0)
    draw_radish(crown_x=21, crown_y=11, lean_dx=-0.6)
    draw_radish(crown_x=15, crown_y=10, lean_dx=0.5)

    # 6. Low front slatted wall (drawn over lower roots y = 21..28, leaving y = 24 slat gap open!)
    # Front-left corner post (x = 3..5, y = 19..28)
    c.rect(3, 19, 5, 28, cedar[0])
    c.px(4, 19, cedar[6])
    c.px(4, 20, cedar[5])
    c.vline(4, 21, 25, cedar[4])
    c.vline(4, 26, 27, wood[4])  # damp lower wood

    # Front-right corner post (x = 26..28, y = 19..28)
    c.rect(26, 19, 28, 28, cedar[0])
    c.px(27, 19, cedar[5])
    c.px(27, 20, cedar[4])
    c.vline(27, 21, 25, cedar[2])
    c.vline(27, 26, 27, wood[2])

    # Upper low-front horizontal slat (x = 6..25, y = 21..23)
    for x in range(6, 26):
        # Top bevel of front slat (lit on left, slightly contact-shaded right against leaning radishes)
        against_radish = x in (9, 10, 11, 15, 16, 17, 20, 21, 22)
        if against_radish:
            c.px(x, 21, cedar[4] if x < 18 else cedar[3])
        else:
            c.px(x, 20, cedar[0])
            c.px(x, 21, cedar[6] if x < 14 else cedar[5])
        # Front face of upper slat
        c.px(x, 22, cedar[4] if x < 16 else cedar[3])
        # Bottom edge of upper slat above open slot
        c.px(x, 23, wood[1] if x > 16 else cedar[1])

    # Subtle wood grain & wash water droplets on upper front slat
    c.px(8, 22, cedar[3])
    c.px(19, 22, cedar[2])
    c.px(12, 22, tile[5])
    c.px(12, 23, tile[3])

    # y = 24 is the open slatted wash slot: white root tips peek through at x=10..11, 15..16, 20..21!
    for x in range(6, 26):
        if x in (10, 15, 20):
            c.px(x, 24, white[4])
        elif x in (11, 16, 21):
            c.px(x, 24, white[2])
        else:
            c.px(x, 24, wood[0])

    # Lower low-front horizontal slat (x = 6..25, y = 25..28)
    for x in range(6, 26):
        c.px(x, 25, cedar[4] if x < 15 else cedar[3])
        c.px(x, 26, wood[4] if x < 16 else wood[3])
        c.px(x, 27, wood[3] if x < 14 else wood[2])
        c.px(x, 28, wood[0])
    # Damp wash sheen on lower slat
    c.px(16, 26, tile[4])
    c.px(21, 26, wood[2])

    return c.img


def draw_striped_melon(c, cx, cy, rx, ry, stem_dir=-1):
    """Draw a plump striped yellow melon in 3/4 view with golden volume, curved stripes, and stem."""
    yel = PAL["yellow"]
    moss = PAL["moss"]
    crm = PAL["cream"]
    fol = PAL["foliage"]

    x0 = int(math.floor(cx - rx - 1))
    x1 = int(math.ceil(cx + rx + 1))
    y0 = int(math.floor(cy - ry - 1))
    y1 = int(math.ceil(cy + ry + 1))

    # 1. Fill base 3D yellow ovoid + outline in yellow[0]
    inside = set()
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 1.0:
                inside.add((x, y))

    for (x, y) in inside:
        is_edge = any((x + dx, y + dy) not in inside for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
        if is_edge:
            c.px(x, y, yel[0])
        else:
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            # Top-left lighting scalar
            light = -0.65 * nx - 0.75 * ny
            if light > 0.45:
                col = yel[5]
            elif light > 0.10:
                col = yel[4]
            elif light > -0.32:
                col = yel[3]
            else:
                col = yel[2]
            c.px(x, y, col)

    # 2. Curved longitudinal stripes arcing across the melon body (avoiding outer 1px outline)
    interior = {
        (x, y)
        for (x, y) in inside
        if all((x + dx, y + dy) in inside for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1)))
    }
    for (x, y) in interior:
        nx = (x - cx) / rx
        ny = (y - cy) / ry
        # Meridian coordinate curving from pole to pole
        u = nx + 0.32 * stem_dir * (ny * ny - 0.3)
        # Place 3 distinct longitudinal dark olive-amber stripes separated by bright golden ribs
        if abs(u + 0.46) < 0.13 or abs(u - 0.04) < 0.12 or abs(u - 0.52) < 0.13:
            light = -0.65 * nx - 0.75 * ny
            c.px(x, y, moss[2] if light > 0.1 else (moss[1] if ny < 0.35 else yel[1]))
        elif abs(u + 0.22) < 0.13 and ny < 0.25:
            # Bright pale-cream / yellow longitudinal rib highlight
            c.px(x, y, crm[6] if ny < -0.15 else yel[5])

    # 3. Tiny green stem nub at one upper pole
    sx = int(round(cx + stem_dir * (rx - 1.2)))
    sy = int(round(cy - ry + 1.2))
    c.px(sx, sy, fol[4])
    c.px(sx + stem_dir, sy, fol[1])


def make_stacked_melon_sieves():
    """32x16 px: Two broad bamboo sieves nested at a slant on ground, 3 striped yellow melons, woven rim projecting forward."""
    c = SpriteCanvas(32, 16)
    straw = PAL["straw"]
    cedar = PAL["cedar"]
    pav = PAL["pavement"]

    # 1. Ground contact shadow (y = 13..15) under resting bottom sieve and overhanging upper rim
    c.hline(3, 28, 14, pav[1])
    c.hline(5, 26, 14, pav[0])
    c.hline(6, 26, 15, pav[1])
    c.hline(9, 23, 15, pav[0])

    # 2. Lower broad bamboo sieve resting flat on the ground (x = 1..29, y = 7..14)
    # Shifted 1px left/down so its broad curved left wing, right wing, and bottom rim cradle the slanted upper tray
    c.ellipse_px(15.0, 10.5, 14.0, 3.8, straw[0])
    c.ellipse_px(15.0, 10.2, 13.0, 3.0, straw[2])
    # Woven bamboo interior lattice visible on left & right wings of lower sieve
    for y in range(8, 13):
        for x in range(3, 28):
            dx = (x - 15.0) / 11.8
            dy = (y - 10.0) / 2.3
            if dx * dx + dy * dy <= 1.0:
                c.px(x, y, straw[2] if (x + y) % 2 == 0 else straw[1])

    # Lit left bamboo hoop & corded rim of lower sieve (x = 2..6, y = 7..12)
    c.px(2, 9, straw[4])
    c.px(2, 10, cedar[3])
    c.px(2, 11, straw[2])
    c.px(3, 8, straw[5])
    c.px(3, 9, straw[4])
    c.px(3, 11, straw[3])
    c.px(3, 12, straw[2])
    c.px(4, 7, straw[5])
    c.px(5, 7, straw[4])
    c.px(4, 12, cedar[3])
    c.px(5, 13, straw[2])
    c.px(6, 13, straw[2])

    # Shaded right bamboo hoop of lower sieve (x = 26..29, y = 8..13)
    c.px(27, 8, straw[3])
    c.px(28, 9, straw[3])
    c.px(28, 10, cedar[2])
    c.px(28, 11, straw[1])
    c.px(27, 12, straw[1])
    c.px(25, 13, straw[1])
    c.px(26, 13, straw[1])

    # Bottom rim of lower sieve peeking underneath across y = 13..14 (in cast shadow under upper projecting rim)
    c.hline(7, 10, 13, straw[2])
    c.hline(11, 22, 13, straw[1])
    c.hline(23, 25, 13, straw[1])
    c.hline(6, 25, 14, straw[0])

    # 3. Upper broad bamboo sieve nested at a forward slant (x = 4..30, y = 3..12)
    # Propped higher in back (y = 3..5) and tilting forward so its front woven rim projects to y = 10..12
    c.ellipse_px(17.0, 7.6, 13.0, 4.6, straw[0])
    # Raised back/side bamboo rim of upper sieve
    c.ellipse_px(17.0, 7.4, 12.0, 3.8, straw[4])
    # Tilted woven bamboo mesh tray bed of upper sieve
    for y in range(4, 11):
        for x in range(6, 29):
            dx = (x - 17.0) / 11.0
            dy = (y - 7.5) / 3.1
            if dx * dx + dy * dy <= 1.0:
                # Crisp diagonal woven bamboo lattice
                if (x + y) % 2 == 0:
                    c.px(x, y, straw[3] if x < 18 else straw[2])
                else:
                    c.px(x, y, straw[2] if x < 16 else straw[1])

    # Left & right upper rim shoulders of slanted upper sieve
    c.px(5, 6, straw[5])
    c.px(5, 7, straw[5])
    c.px(5, 8, cedar[4])
    c.px(6, 5, straw[5])
    c.px(7, 4, straw[5])
    c.px(27, 5, straw[3])
    c.px(28, 6, straw[4])
    c.px(29, 7, straw[3])
    c.px(29, 8, cedar[2])

    # 4. Three plump striped yellow melons filling the upper bamboo tray
    # Left striped melon
    draw_striped_melon(c, cx=10.0, cy=5.5, rx=4.2, ry=3.8, stem_dir=-1)
    # Right striped melon
    draw_striped_melon(c, cx=23.5, cy=5.5, rx=4.2, ry=3.8, stem_dir=1)
    # Center foreground striped melon nestled slightly forward/taller
    draw_striped_melon(c, cx=16.8, cy=5.3, rx=4.5, ry=4.3, stem_dir=-1)

    # 5. Upper sieve's woven bamboo rim projecting prominently forward in front of the melons
    # Trace curved forward-projecting hoop from left (x=5, y=8) down-forward across (x=10..24, y=10..12) to right (x=29, y=8)
    for x in range(5, 30):
        t = (x - 17.0) / 12.2
        # Elliptical front arc projecting down-forward to y=10..12 at center
        arc_y = int(round(10.3 - 2.3 * (t * t)))

        # Bright top lip of projecting bamboo hoop
        if x <= 18:
            top_col = straw[5]
        elif x <= 24:
            top_col = straw[4]
        else:
            top_col = straw[3]
        c.px(x, arc_y, top_col)

        # Thick braided/lashed woven front face of projecting rim (1px below top lip)
        if x % 3 == 0:
            weave_col = cedar[3] if x < 21 else cedar[2]
        elif x % 3 == 1:
            weave_col = straw[4] if x < 19 else straw[3]
        else:
            weave_col = straw[3] if x < 20 else straw[2]
        c.px(x, arc_y + 1, weave_col)

        # Dark bottom outline of forward-projecting upper rim overhanging the lower sieve
        c.px(x, arc_y + 2, straw[0])

    # Clean outer end caps of upper sieve rim
    c.px(4, 7, straw[0])
    c.px(4, 8, straw[0])
    c.px(4, 9, straw[0])
    c.px(30, 7, straw[0])
    c.px(30, 8, straw[0])
    c.px(30, 9, straw[0])

    return c.img


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected size {(expected_w, expected_h)}, got {img.size}")

    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-felt-bell-cap-tree", 32, 48, make_felt_bell_cap_tree()),
        ("fa-radish-wash-crate", 32, 32, make_radish_wash_crate()),
        ("fa-stacked-melon-sieves", 32, 16, make_stacked_melon_sieves()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()