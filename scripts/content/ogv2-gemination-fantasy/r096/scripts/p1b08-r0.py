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
    "blue": ["#101a40", "#1c3068", "#2c4c90", "#4470b0", "#6c98cc", "#a0c0e8"],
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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), TRANSPARENT)
        self.draw = ImageDraw.Draw(self.img)
        self.pix = self.img.load()

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, color)

    def rect(self, x0, y0, x1, y1, fill=None, outline=None):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        if fill is not None:
            for y in range(y0, y1 + 1):
                for x in range(x0, x1 + 1):
                    self.px(x, y, fill)
        if outline is not None:
            self.hline(x0, x1, y0, outline)
            self.hline(x0, x1, y1, outline)
            self.vline(x0, y0, y1, outline)
            self.vline(x1, y0, y1, outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def draw_hound_scent_boxes():
    c = PixelCanvas(48, 32)
    cd = PAL["cedar"]
    dw = PAL["darkwood"]
    gr = PAL["green"]
    yl = PAL["yellow"]
    sh = PAL["asphalt"]

    # Ground contact shadow under chest and open center drawer
    c.hline(4, 43, 26, sh[1])
    c.hline(5, 42, 27, sh[1])
    c.hline(7, 40, 26, sh[0])
    c.hline(17, 31, 30, sh[1])
    c.hline(18, 30, 30, sh[0])
    c.vline(32, 26, 29, sh[1])
    c.px(44, 25, sh[1])

    # Short corner feet
    c.rect(4, 24, 9, 26, fill=cd[3], outline=cd[0])
    c.vline(5, 24, 25, cd[4])
    c.vline(8, 24, 25, cd[2])

    c.rect(38, 24, 43, 26, fill=cd[2], outline=cd[0])
    c.vline(39, 24, 25, cd[3])
    c.vline(42, 24, 25, cd[1])

    # Lower chest apron between feet
    c.hline(9, 38, 24, cd[0])
    c.hline(10, 37, 25, sh[0])

    # Main chest front body (y=14..24, x=4..43)
    c.rect(4, 14, 43, 24, fill=cd[3], outline=cd[0])
    # Overhang shadow directly beneath sloping lid lip
    c.hline(5, 30, 15, cd[1])
    c.hline(31, 42, 15, cd[0])

    # Corner posts & compartment stiles
    c.vline(5, 16, 23, cd[4])
    c.vline(6, 16, 23, cd[3])
    c.vline(16, 16, 23, cd[3])
    c.vline(17, 16, 23, cd[2])
    c.vline(30, 16, 23, cd[3])
    c.vline(31, 16, 23, cd[2])
    c.vline(41, 16, 23, cd[2])
    c.vline(42, 16, 23, cd[1])

    # Left closed drawer (x=7..15, y=16..23)
    c.rect(7, 16, 15, 23, fill=cd[4], outline=cd[0])
    c.hline(8, 14, 16, cd[1])
    c.vline(7, 16, 22, cd[1])
    c.hline(8, 13, 17, cd[5])
    c.px(14, 17, cd[4])
    c.rect(8, 18, 14, 21, fill=cd[4])
    c.vline(13, 18, 21, cd[3])
    c.vline(14, 18, 21, cd[3])
    c.hline(8, 10, 19, cd[5])
    c.hline(11, 13, 20, cd[3])
    c.hline(8, 14, 22, cd[2])
    # Brass pull knob (left)
    c.px(10, 19, yl[5])
    c.px(11, 19, yl[3])
    c.px(10, 20, yl[2])
    c.px(11, 20, yl[0])
    c.px(12, 20, cd[1])

    # Right closed drawer (x=32..40, y=16..23) - shaded right side
    c.rect(32, 16, 40, 23, fill=cd[3], outline=cd[0])
    c.hline(33, 39, 16, cd[1])
    c.vline(32, 16, 22, cd[1])
    c.hline(33, 37, 17, cd[4])
    c.hline(38, 39, 17, cd[3])
    c.rect(33, 18, 39, 21, fill=cd[3])
    c.vline(37, 18, 21, cd[2])
    c.vline(38, 18, 21, cd[2])
    c.vline(39, 18, 21, cd[2])
    c.hline(34, 36, 20, cd[2])
    c.hline(33, 39, 22, cd[1])
    # Brass pull knob (right)
    c.px(35, 19, yl[4])
    c.px(36, 19, yl[2])
    c.px(35, 20, yl[1])
    c.px(36, 20, yl[0])
    c.px(37, 20, cd[1])

    # Center open drawer cavity in chest front
    c.rect(18, 16, 29, 22, fill=dw[0], outline=cd[0])
    c.hline(18, 29, 17, dw[1])

    # Sloping cedar lid (y=2..14, x=3..44)
    # Raised back crest rail (y=2..3)
    c.hline(4, 43, 2, cd[0])
    c.hline(5, 28, 3, cd[6])
    c.hline(29, 42, 3, cd[5])
    c.px(4, 3, cd[0])
    c.px(43, 3, cd[0])

    # Main sloping lid plane (y=4..12)
    c.rect(4, 4, 43, 12, fill=cd[4])
    c.vline(3, 4, 13, cd[0])
    c.vline(44, 4, 13, cd[0])

    # Top-left to bottom-right illumination gradient across sloping lid
    c.rect(5, 4, 28, 6, fill=cd[5])
    c.hline(6, 22, 4, cd[6])
    c.hline(6, 16, 5, cd[6])
    c.rect(29, 4, 42, 6, fill=cd[4])
    c.rect(5, 7, 22, 10, fill=cd[5])
    c.rect(23, 7, 34, 10, fill=cd[4])
    c.rect(35, 7, 42, 11, fill=cd[3])
    c.hline(5, 24, 11, cd[4])
    c.hline(25, 35, 11, cd[3])

    # Subtle cedar plank grain & 3-box lid seams
    c.vline(17, 4, 11, cd[3])
    c.vline(30, 4, 11, cd[2])
    c.hline(6, 15, 8, cd[4])
    c.hline(19, 28, 9, cd[3])
    c.hline(32, 41, 8, cd[2])

    # Sloping side cheek trims on left and right edges of lid
    c.vline(4, 4, 12, cd[6])
    c.vline(5, 4, 12, cd[2])
    c.px(4, 4, cd[5])
    c.vline(42, 4, 12, cd[2])
    c.vline(43, 4, 12, cd[3])
    c.vline(43, 9, 12, cd[2])

    # Front overhanging lid lip (y=12..14)
    c.hline(4, 24, 12, cd[6])
    c.hline(25, 37, 12, cd[5])
    c.hline(38, 43, 12, cd[4])
    c.hline(4, 22, 13, cd[4])
    c.hline(23, 36, 13, cd[3])
    c.hline(37, 43, 13, cd[2])
    c.hline(3, 44, 14, cd[0])

    # Three round nose holes across the sloping lid
    hole_centers = [(11, False), (23, True), (36, False)]
    for cx, has_mint_glimpse in hole_centers:
        # Outer bevel highlight on lower-right, subtle shade on upper-left
        c.hline(cx - 2, cx + 2, 4, cd[3])
        c.hline(cx - 2, cx + 2, 10, cd[6] if cx < 30 else cd[5])
        c.px(cx + 3, 8, cd[6] if cx < 30 else cd[5])
        c.px(cx + 3, 9, cd[5])

        # 6x5 round hole opening (x: cx-2..cx+3, y: 5..9)
        c.hline(cx - 1, cx + 2, 5, cd[0])
        c.Rect_y = [6, 7, 8]
        for yy in (6, 7, 8):
            c.hline(cx - 2, cx + 3, yy, dw[0])
        c.hline(cx - 1, cx + 2, 9, dw[0])

        # Lid board thickness visible inside top edge of each round hole
        c.hline(cx - 1, cx + 2, 6, cd[1])
        c.px(cx - 2, 6, cd[0])
        c.px(cx + 3, 6, cd[0])
        c.px(cx - 2, 7, cd[1])
        c.px(cx + 3, 7, cd[0])
        c.px(cx - 2, 8, dw[1])

        if has_mint_glimpse:
            # Subtle deep-green mint leaves glimpsed at bottom of center scent hole
            c.px(cx - 1, 8, gr[1])
            c.px(cx, 8, gr[2])
            c.px(cx + 1, 8, gr[1])
            c.px(cx, 9, gr[1])
            c.px(cx + 1, 9, gr[0])
        else:
            c.px(cx, 8, dw[1])
            c.px(cx + 1, 8, dw[1])

    # Open center front drawer extending forward (x=16..31, y=17..29)
    # Side walls of open drawer
    c.vline(16, 18, 24, cd[0])
    c.vline(17, 17, 23, cd[4])
    c.vline(30, 17, 23, cd[2])
    c.vline(31, 18, 24, cd[0])

    # Drawer bed packed with broad green mint leaves (x=16..31, y=15..24)
    c.rect(17, 17, 30, 23, fill=gr[1])

    # Broad Mint Leaf 1 (back-left ovate leaf, x=17..22, y=15..20)
    c.hline(18, 20, 15, gr[0])
    c.hline(17, 21, 16, gr[4])
    c.px(17, 16, gr[0])
    c.px(19, 16, gr[5])
    c.hline(17, 22, 17, gr[4])
    c.px(18, 17, gr[5])
    c.px(20, 17, gr[2])  # midrib vein
    c.hline(17, 21, 18, gr[3])
    c.px(19, 18, gr[4])
    c.hline(18, 21, 19, gr[2])

    # Broad Mint Leaf 2 (back-right ovate leaf, x=24..30, y=15..20)
    c.hline(26, 28, 15, gr[0])
    c.hline(25, 29, 16, gr[3])
    c.px(29, 16, gr[0])
    c.px(26, 16, gr[5])
    c.hline(24, 30, 17, gr[4])
    c.px(30, 17, gr[0])
    c.px(26, 17, gr[5])
    c.px(27, 17, gr[2])  # vein
    c.hline(25, 29, 18, gr[3])
    c.px(28, 18, gr[2])
    c.hline(25, 28, 19, gr[1])

    # Broad Mint Leaf 3 (plump center crown leaf, x=21..26, y=15..20)
    c.hline(22, 24, 15, gr[0])
    c.hline(21, 25, 16, gr[4])
    c.px(22, 16, gr[5])
    c.px(23, 16, gr[5])
    c.hline(21, 26, 17, gr[4])
    c.px(23, 17, gr[2])  # central vein
    c.px(25, 17, gr[3])
    c.hline(21, 25, 18, gr[3])
    c.px(22, 18, gr[4])
    c.px(24, 18, gr[2])
    c.hline(22, 25, 19, gr[1])

    # Broad Mint Leaf 4 (front-right broad leaf, x=24..30, y=19..23)
    c.hline(25, 28, 19, gr[0])
    c.hline(24, 29, 20, gr[4])
    c.px(25, 20, gr[5])
    c.px(26, 20, gr[5])
    c.hline(24, 30, 21, gr[3])
    c.px(30, 21, gr[0])
    c.px(25, 21, gr[4])
    c.px(27, 21, gr[2])  # vein
    c.hline(24, 29, 22, gr[2])
    c.px(28, 22, gr[1])
    c.hline(25, 29, 23, gr[1])

    # Broad Mint Leaf 5 (front-left hero leaf spilling slightly over rim, x=17..23, y=18..24)
    c.hline(19, 21, 18, gr[0])
    c.hline(18, 22, 19, gr[4])
    c.px(19, 19, gr[5])
    c.px(20, 19, gr[5])
    c.hline(17, 23, 20, gr[4])
    c.px(17, 20, gr[0])
    c.px(23, 20, gr[1])
    c.px(19, 20, gr[5])
    c.px(20, 20, gr[2])  # vein
    c.hline(18, 23, 21, gr[3])
    c.px(19, 21, gr[4])
    c.px(21, 21, gr[2])
    c.hline(18, 22, 22, gr[3])
    c.px(22, 22, gr[1])
    c.hline(19, 21, 23, gr[2])

    # Open drawer front face (x=16..31, y=24..29)
    c.rect(16, 24, 31, 29, fill=cd[3], outline=cd[0])
    c.hline(17, 23, 24, cd[5])
    c.hline(24, 30, 24, cd[4])
    # Leaf 5 tip overlapping top bevel of open drawer front
    c.hline(19, 21, 24, gr[0])
    c.px(20, 23, gr[3])
    c.px(19, 23, gr[4])

    c.hline(17, 24, 25, cd[4])
    c.hline(25, 30, 25, cd[3])
    c.rect(24, 26, 30, 28, fill=cd[2])
    c.hline(17, 22, 28, cd[2])
    c.hline(23, 30, 28, cd[1])

    # Open drawer brass handle (x=22..25, y=26..27)
    c.px(22, 26, yl[5])
    c.px(23, 26, yl[4])
    c.px(24, 26, yl[4])
    c.px(25, 26, yl[3])
    c.hline(22, 25, 27, yl[0])

    return c.img


def draw_canoe_paddle_food_caddy():
    c = PixelCanvas(32, 32)
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    dw = PAL["darkwood"]
    st = PAL["stone"]
    br = PAL["brick"]
    tl = PAL["tile"]
    sh = PAL["asphalt"]

    # Ground contact shadow
    c.hline(4, 27, 29, sh[1])
    c.hline(6, 25, 29, sh[0])
    c.hline(6, 25, 30, sh[1])
    c.px(28, 28, sh[1])

    # Back wall & open rear compartment of the low cedar carrier (visible behind paddle throat/tip)
    c.rect(4, 9, 27, 14, fill=dw[0], outline=cd[0])
    c.hline(5, 26, 10, cd[4])
    c.hline(19, 26, 10, cd[3])
    c.hline(5, 26, 11, cd[1])

    # Carrier side walls sloping forward in 3/4 view (y=10..19)
    # Left side rim
    c.vline(3, 11, 27, cd[0])
    c.vline(4, 10, 18, cd[5])
    c.vline(4, 14, 18, cd[6])
    c.vline(5, 11, 18, cd[1])
    # Right side rim
    c.vline(26, 11, 18, cd[1])
    c.vline(27, 10, 18, cd[3])
    c.vline(28, 11, 27, cd[0])

    # Broad canoe paddle blade dividing the low cedar carrier (x=1..29, y=2..15)
    # Drawn in warm golden floorwood so the paddle silhouette stands out against the cedar tray
    blade_spans = {
        1: (9, 12),   # Grip collar end of paddle throat outside left wall
        2: (9, 12),
        3: (9, 12),
        4: (9, 12),   # Passing through left cedar wall notch
        5: (8, 13),   # Throat flaring into shoulders
        6: (7, 13),
        7: (5, 14),
        8: (4, 14),
        9: (3, 14),
        10: (3, 14),
        11: (2, 14),  # Broad canoe paddle blade section
        12: (2, 14),
        13: (2, 14),
        14: (2, 14),
        15: (2, 14),
        16: (2, 14),
        17: (2, 14),
        18: (2, 14),
        19: (2, 14),
        20: (2, 14),
        21: (2, 14),
        22: (2, 14),
        23: (3, 14),
        24: (3, 14),
        25: (3, 13),  # Rounded beavertail paddle tip slotting through right cedar wall
        26: (4, 13),
        27: (5, 12),
        28: (6, 11),
        29: (7, 10),
    }

    for x, (y0, y1) in blade_spans.items():
        for y in range(y0, y1 + 1):
            if y == y0 or y == y1 or x == 1 or x == 29:
                c.px(x, y, fw[0])
            else:
                # Top-left to bottom-right shading on broad paddle blade
                if y == y0 + 1 and x < 24:
                    c.px(x, y, fw[5])
                elif x < 14 and y < 10:
                    c.px(x, y, fw[4])
                elif x < 22 and y < 11:
                    c.px(x, y, fw[3])
                else:
                    c.px(x, y, fw[2])

    # Outline stepped shoulder transitions of the paddle blade cleanly with floorwood[0]
    for x in range(2, 29):
        y0, y1 = blade_spans[x]
        py0, py1 = blade_spans[x - 1]
        ny0, ny1 = blade_spans[x + 1]
        for y in range(y0, y1 + 1):
            if y < py0 or y > py1 or y < ny0 or y > ny1:
                c.px(x, y, fw[0])

    # Carved throat ring detail & central longitudinal canoe-paddle spine ridge
    c.vline(2, 10, 11, fw[5])
    c.vline(4, 10, 11, fw[2])
    c.hline(6, 25, 9, fw[4])
    c.hline(7, 19, 9, fw[5])
    c.hline(6, 26, 10, fw[2])

    # Oval handhole punched cleanly near the top of the broad paddle blade (x=13..20, y=4..8)
    # Outer bevel & wood thickness
    c.hline(14, 19, 4, fw[0])
    c.px(13, 5, fw[0])
    c.px(13, 6, fw[0])
    c.px(20, 5, fw[0])
    c.px(20, 6, fw[0])
    c.hline(14, 19, 7, fw[0])
    c.hline(14, 19, 8, fw[5])  # Lit lower bevel catching top-left light

    # 3D inner top thickness of handhole (y=5) + binary-alpha transparent hole (y=6)
    c.hline(14, 19, 5, fw[1])
    c.px(14, 6, fw[1])
    for x in range(15, 20):
        c.px(x, 6, TRANSPARENT)

    # Dark interior of front carrier bay behind the two spice pots
    c.rect(5, 14, 26, 22, fill=dw[0])
    c.hline(5, 26, 14, fw[0])

    # Squat Stoneware Spice Pot 1 (Left, x=6..14, y=12..22)
    # Terracotta/cork stopper lid
    c.hline(9, 11, 12, br[0])
    c.hline(8, 12, 13, br[5])
    c.px(8, 13, br[0])
    c.px(9, 13, br[6])
    c.px(12, 13, br[0])
    # Wide stoneware rim lip
    c.hline(7, 13, 14, st[0])
    c.hline(8, 10, 14, st[6])
    c.hline(11, 12, 14, st[4])
    c.hline(7, 13, 15, st[3])
    c.px(7, 15, st[0])
    c.px(8, 15, st[5])
    c.px(13, 15, st[0])
    # Squat bulbous stoneware belly (full 9px wide, x=6..14, y=16..22)
    c.rect(6, 16, 14, 21, fill=st[4], outline=st[0])
    c.rect(7, 16, 10, 18, fill=st[5])
    c.px(8, 16, st[6])
    c.px(8, 17, st[6])
    c.px(9, 17, st[6])
    c.vline(12, 16, 21, st[3])
    c.vline(13, 16, 21, st[2])
    c.hline(7, 13, 21, st[2])
    # Cobalt blue glazed stoneware band across belly
    c.hline(7, 10, 19, tl[4])
    c.px(8, 19, tl[5])
    c.hline(11, 12, 19, tl[3])
    c.px(13, 19, tl[2])

    # Squat Stoneware Spice Pot 2 (Right, x=17..25, y=12..22)
    # Domed stoneware lid knob
    c.hline(20, 22, 12, st[0])
    c.hline(19, 23, 13, st[4])
    c.px(19, 13, st[0])
    c.px(20, 13, st[6])
    c.px(23, 13, st[0])
    # Stoneware rim lip
    c.hline(18, 24, 14, st[0])
    c.hline(19, 21, 14, st[5])
    c.hline(22, 23, 14, st[3])
    c.hline(18, 24, 15, st[2])
    c.px(18, 15, st[0])
    c.px(19, 15, st[4])
    c.px(24, 15, st[0])
    # Squat bulbous stoneware belly (x=17..25, y=16..22)
    c.rect(17, 16, 25, 21, fill=st[3], outline=st[0])
    c.rect(18, 16, 21, 18, fill=st[5])
    c.px(19, 16, st[6])
    c.px(19, 17, st[6])
    c.vline(22, 16, 21, st[3])
    c.vline(23, 16, 21, st[2])
    c.vline(24, 16, 21, st[1])
    c.hline(18, 24, 21, st[1])
    # Rust-red iron-glaze band across belly
    c.hline(18, 21, 19, br[4])
    c.px(19, 19, br[5])
    c.hline(22, 23, 19, br[3])
    c.px(24, 19, br[2])

    # Low cedar carrier cutaway front wall (y=18..28, dipping to y=22 in center x=8..23)
    # Left high front cheek (x=3..7, y=18..28)
    c.rect(3, 18, 6, 28, fill=cd[4], outline=cd[0])
    c.hline(4, 5, 18, cd[0])
    c.hline(4, 5, 19, cd[6])
    c.vline(6, 19, 21, cd[0])
    c.px(7, 21, cd[0])

    # Right high front cheek (x=25..28, y=18..28)
    c.rect(25, 18, 28, 28, fill=cd[2], outline=cd[0])
    c.hline(26, 27, 18, cd[0])
    c.hline(26, 27, 19, cd[4])
    c.vline(25, 19, 21, cd[0])
    c.px(24, 21, cd[0])

    # Center cutaway front rail (x=7..24, y=22..28) leaving both squat pots clearly exposed above
    c.hline(7, 24, 22, cd[0])
    # Top bevel of cutaway edge
    c.hline(7, 15, 23, cd[6])
    c.hline(16, 21, 23, cd[5])
    c.hline(22, 24, 23, cd[4])

    # Unified cedar front face below the cutaway (x=4..27, y=24..27)
    for y in range(24, 28):
        c.hline(4, 11, y, cd[4])
        c.hline(12, 20, y, cd[3])
        c.hline(21, 25, y, cd[2])
        c.hline(26, 27, y, cd[1])

    # Subtle wood grain & box-joint pins on front face
    c.hline(8, 14, 25, cd[5])
    c.hline(17, 22, 26, cd[2])
    c.hline(4, 27, 27, cd[1])
    c.hline(4, 10, 27, cd[2])
    c.hline(4, 27, 28, cd[0])
    c.px(3, 28, TRANSPARENT)
    c.px(28, 28, TRANSPARENT)
    c.px(5, 21, cd[2])
    c.px(5, 25, cd[2])
    c.px(26, 21, cd[1])
    c.px(26, 25, cd[0])

    return c.img


def draw_lodge_apple_drying_drum():
    c = PixelCanvas(32, 32)
    cd = PAL["cedar"]
    fw = PAL["floorwood"]
    wd = PAL["wood"]
    dw = PAL["darkwood"]
    cr = PAL["cream"]
    sh = PAL["asphalt"]

    # Ground contact shadow beneath splayed cradle feet
    c.hline(4, 27, 29, sh[1])
    c.hline(5, 10, 29, sh[0])
    c.hline(21, 26, 29, sh[0])
    c.hline(5, 10, 30, sh[1])
    c.hline(21, 26, 30, sh[1])

    # Rear forked cradle horns & 3/4 side cradle rails (x=3..6 and x=25..28)
    # Left rear fork horn & side rail
    c.rect(3, 5, 5, 16, fill=wd[3], outline=wd[0])
    c.px(4, 6, wd[5])
    c.vline(4, 7, 15, wd[4])
    # Right rear fork horn & side rail
    c.rect(26, 5, 28, 16, fill=wd[2], outline=wd[0])
    c.px(27, 6, wd[3])
    c.vline(27, 7, 15, wd[1])

    # Slatted wooden drying drum cylinder top/side plane in 3/4 perspective (x=7..24)
    # Cylinder projects from rear arch (cy=10.0) forward to open circular end (cy=18.2)
    slat_gaps = {10, 13, 16, 19, 22}
    for x in range(7, 25):
        dx = (x - 15.5) / 9.0
        arc = math.sqrt(max(0.0, 1.0 - dx * dx))
        y_rear = int(round(10.0 - 8.0 * arc))
        y_front = int(round(18.2 - 8.2 * arc))
        y_mid = (y_rear + y_front) // 2

        for y in range(y_rear, y_front + 2):
            if x == 7 or x == 24 or y == y_rear:
                c.px(x, y, fw[0] if y <= y_rear + 1 else cd[0])
            elif y == y_rear + 1:
                # Curved rear bentwood hoop
                c.px(x, y, fw[5] if x < 15 else (fw[4] if x < 20 else fw[2]))
            elif y == y_mid:
                # Curved middle hoop band binding slats
                c.px(x, y, fw[4] if x < 15 else (fw[3] if x < 20 else fw[2]))
            elif x in slat_gaps:
                # Open air-drying gap between wooden slats, with glimpses of pale apples inside
                if (x in (13, 16) and y == y_mid - 1) or (x == 10 and y == y_mid + 1):
                    c.px(x, y, cr[3])
                else:
                    c.px(x, y, dw[0])
            else:
                # Individual curved wooden slats lit from top-left
                if x <= 9:
                    col = cd[4]
                elif x <= 12:
                    col = cd[6] if y < y_mid else cd[5]
                elif x <= 15:
                    col = cd[5]
                elif x <= 18:
                    col = cd[4]
                elif x <= 21:
                    col = cd[3]
                else:
                    col = cd[2]
                c.px(x, y, col)

    # Open circular front end of the drum (centered at cx=15.5, cy=18.2, outer Rx=8.9, Ry=8.4)
    cx, cy = 15.5, 18.2
    for y in range(9, 28):
        for x in range(6, 26):
            nx = (x - cx) / 8.9
            ny = (y - cy) / 8.4
            d = math.sqrt(nx * nx + ny * ny)
            if d <= 1.0:
                if d >= 0.87:
                    # Outer hoop outline
                    c.px(x, y, fw[0])
                elif d >= 0.72:
                    # Wooden circular rim thickness shaded from top-left
                    if (x - cx) + (y - cy) < -3.0:
                        c.px(x, y, fw[5])
                    elif (x - cx) + (y - cy) < 2.0:
                        c.px(x, y, fw[4])
                    elif (x - cx) + (y - cy) < 6.0:
                        c.px(x, y, fw[3])
                    else:
                        c.px(x, y, fw[2])
                elif d >= 0.63:
                    # Inner bevel of circular rim
                    c.px(x, y, fw[1] if (x + y) < 33 else fw[0])
                else:
                    # Deep interior of open drum
                    c.px(x, y, dw[0])

    # Subtle interior bottom/side slats receding inside the dark drum cavity
    for sx in (11, 14, 17, 20):
        c.vline(sx, 13, 16, dw[2])
    c.hline(11, 20, 23, dw[1])

    # Helper to draw a broad pale apple ring with a dark hollow core hole inside the drum
    def draw_apple_ring(rcx, rcy, r_out, r_in, bright=True):
        for yy in range(int(rcy - r_out - 1), int(rcy + r_out + 2)):
            for xx in range(int(rcx - r_out - 1), int(rcx + r_out + 2)):
                dist = math.sqrt((xx - rcx) ** 2 + (yy - rcy) ** 2)
                if dist <= r_out:
                    if dist < r_in:
                        c.px(xx, yy, dw[0])
                    elif dist < r_in + 0.65:
                        c.px(xx, yy, cr[2] if bright else cr[1])
                    elif dist > r_out - 0.55:
                        c.px(xx, yy, cr[1] if (xx > rcx or yy > rcy) else cr[3])
                    else:
                        lit = (xx - rcx) + (yy - rcy)
                        if bright:
                            if lit < -1.2:
                                c.px(xx, yy, cr[6])
                            elif lit < 0.8:
                                c.px(xx, yy, cr[5])
                            elif lit < 2.4:
                                c.px(xx, yy, cr[4])
                            else:
                                c.px(xx, yy, cr[3])
                        else:
                            if lit < -0.5:
                                c.px(xx, yy, cr[4])
                            elif lit < 1.5:
                                c.px(xx, yy, cr[3])
                            else:
                                c.px(xx, yy, cr[2])

    # Three overlapping broad pale apple rings visible inside the open circular end
    # 1. Back-right apple ring
    draw_apple_ring(17.5, 15.5, 3.1, 1.1, bright=False)
    # 2. Lower-right apple ring
    draw_apple_ring(18.5, 20.3, 3.1, 1.1, bright=False)
    c.hline(17, 20, 17, cr[1])  # Overlap crease between back-right and lower-right rings
    # 3. Hero front-left broad pale apple ring (8x8 donut with crisp 2x2 core hole)
    draw_apple_ring(12.5, 18.5, 3.8, 1.25, bright=True)

    # Front Y/X-forked wooden cradle hugging the lower sides and bottom of the drum
    # Left front fork arm (x=2..9, y=14..27)
    left_fork = [
        (2, 14, 4, wd[5]),
        (2, 15, 5, wd[4]),
        (3, 16, 5, wd[4]),
        (3, 17, 6, wd[4]),
        (4, 18, 6, wd[4]),
        (4, 19, 6, wd[3]),
        (4, 20, 6, wd[3]),
        (5, 21, 7, wd[3]),
        (5, 22, 7, wd[3]),
        (6, 23, 8, wd[3]),
        (6, 24, 9, wd[3]),
        (7, 25, 11, wd[3]),
    ]
    for x0, y, x1, col in left_fork:
        c.hline(x0, x1, y, col)
        c.px(x0, y, wd[0])
        c.px(x1, y, wd[0])
        if x1 - x0 >= 2:
            c.px(x0 + 1, y, wd[5] if y < 19 else wd[4])
    c.hline(2, 4, 14, wd[0])

    # Right front fork arm (x=22..29, y=14..27)
    right_fork = [
        (27, 14, 29, wd[3]),
        (26, 15, 29, wd[3]),
        (26, 16, 28, wd[2]),
        (25, 17, 28, wd[2]),
        (25, 18, 27, wd[2]),
        (25, 19, 27, wd[2]),
        (25, 20, 27, wd[2]),
        (24, 21, 26, wd[2]),
        (24, 22, 26, wd[2]),
        (23, 23, 25, wd[1]),
        (22, 24, 25, wd[1]),
        (20, 25, 24, wd[1]),
    ]
    for x0, y, x1, col in right_fork:
        c.hline(x0, x1, y, col)
        c.px(x0, y, wd[0])
        c.px(x1, y, wd[0])
        if x1 - x0 >= 2:
            c.px(x0 + 1, y, wd[3] if y < 19 else wd[2])
    c.hline(27, 29, 14, wd[0])

    # Lower forked cradle saddle & splayed trestle feet (y=26..28)
    c.hline(6, 25, 26, wd[2])
    c.hline(7, 14, 26, wd[3])
    c.px(6, 26, wd[0])
    c.px(25, 26, wd[0])

    c.hline(5, 26, 27, wd[2])
    c.hline(6, 12, 27, wd[4])
    c.hline(13, 19, 27, wd[0])  # Bottom outline of center cradle arch
    c.px(5, 27, wd[0])
    c.px(26, 27, wd[0])

    # Left & right splayed cradle feet at y=28
    c.hline(4, 11, 28, wd[0])
    c.hline(5, 10, 27, wd[3])
    c.px(6, 27, wd[4])
    c.hline(20, 27, 28, wd[0])
    c.hline(21, 26, 27, wd[1])

    # Wooden treenail pegs on cradle joints
    c.px(10, 26, fw[4])
    c.px(21, 26, fw[3])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: pixel ({r}, {g}, {b}) at ({x}, {y}) not in locked palette"
            )


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hound-scent-boxes", (48, 32), draw_hound_scent_boxes()),
        ("fa-canoe-paddle-food-caddy", (32, 32), draw_canoe_paddle_food_caddy()),
        ("fa-lodge-apple-drying-drum", (32, 32), draw_lodge_apple_drying_drum()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()