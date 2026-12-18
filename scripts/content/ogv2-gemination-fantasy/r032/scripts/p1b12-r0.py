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


def hex_to_rgba(h):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class PixelCanvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x1, x2, y, color):
        if 0 <= y < self.h:
            xa = max(0, min(x1, x2))
            xb = min(self.w - 1, max(x1, x2))
            for x in range(xa, xb + 1):
                self.px[x, y] = color

    def vline(self, x, y1, y2, color):
        if 0 <= x < self.w:
            ya = max(0, min(y1, y2))
            yb = min(self.h - 1, max(y1, y2))
            for y in range(ya, yb + 1):
                self.px[x, y] = color

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def poly(self, pts, color):
        self.draw.polygon(pts, fill=color)


def outline_mask(mask, w, h):
    border = set()
    for (x, y) in mask:
        if (
            (x - 1, y) not in mask
            or (x + 1, y) not in mask
            or (x, y - 1) not in mask
            or (x, y + 1) not in mask
        ):
            border.add((x, y))
    return border


def spans_to_mask(row_spans):
    mask = set()
    for y, spans in row_spans.items():
        for x1, x2 in spans:
            for x in range(x1, x2 + 1):
                mask.add((x, y))
    return mask


def draw_hare_statue():
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    cw = PAL["coolwhite"]
    wh = PAL["white"]
    md = PAL["midori"]

    # Contact shadow around base/right of square plinth
    c.hline(6, 28, 31, ink[0])
    c.set_px(5, 31, ink[1])
    c.set_px(29, 31, ink[1])
    c.vline(29, 28, 30, ink[0])
    c.set_px(29, 27, ink[1])

    # Dark square plinth in strict 3/4 top-down view (top plane y=18..24, front face y=25..30)
    plinth_spans = {
        18: [(5, 26)],
        19: [(4, 27)],
        20: [(4, 27)],
        21: [(4, 27)],
        22: [(4, 27)],
        23: [(4, 27)],
        24: [(4, 27)],
        25: [(4, 27)],
        26: [(4, 27)],
        27: [(4, 27)],
        28: [(4, 27)],
        29: [(3, 28)],
        30: [(3, 28)],
    }
    plinth_mask = spans_to_mask(plinth_spans)
    plinth_border = outline_mask(plinth_mask, 32, 32)

    # Top plane shading of dark square plinth
    for y in range(19, 25):
        for x in range(5, 27):
            if x <= 18:
                c.set_px(x, y, kuro[4])
            elif x <= 24:
                c.set_px(x, y, kuro[3])
            else:
                c.set_px(x, y, kuro[2])
    c.hline(5, 20, 19, kuro[5])
    c.vline(5, 19, 24, kuro[5])
    c.hline(5, 18, 24, kuro[5])
    c.hline(19, 24, 24, kuro[4])
    c.hline(25, 26, 24, kuro[3])

    # Cast shadow of hare onto plinth top plane
    c.hline(19, 25, 21, kuro[2])
    c.hline(18, 26, 22, kuro[1])
    c.hline(8, 25, 23, kuro[1])
    c.set_px(7, 23, kuro[2])
    c.set_px(26, 23, kuro[2])

    # Plinth front face detailing (cornice, shadow groove, carved frieze, stepped base foot)
    c.hline(5, 15, 25, kuro[3])
    c.hline(16, 23, 25, kuro[2])
    c.hline(24, 26, 25, kuro[1])

    c.hline(5, 6, 26, kuro[3])
    c.hline(7, 26, 26, kuro[1])

    for y in (27, 28):
        c.hline(5, 6, y, kuro[3])
        c.hline(7, 16, y, kuro[2])
        c.hline(17, 26, y, kuro[1])

    # Carved relief tablets on plinth front frieze
    c.hline(8, 11, 27, kuro[4])
    c.hline(14, 17, 27, kuro[3])
    c.hline(20, 23, 27, kuro[2])
    c.set_px(8, 28, kuro[3])
    c.set_px(14, 28, kuro[2])

    # Stepped plinth foot (y=29)
    c.hline(4, 14, 29, kuro[4])
    c.hline(15, 22, 29, kuro[3])
    c.hline(23, 27, 29, kuro[2])

    for (x, y) in plinth_border:
        c.set_px(x, y, kuro[0])

    # White jade hare statue sitting in profile (facing left), two tall upright ears + deep notch
    hare_spans = {
        1: [(11, 12)],
        2: [(10, 13), (17, 18)],
        3: [(10, 13), (16, 19)],
        4: [(10, 13), (16, 19)],
        5: [(10, 13), (16, 19)],
        6: [(10, 13), (16, 19)],
        7: [(10, 13), (16, 19)],
        8: [(10, 13), (15, 18)],
        9: [(9, 17)],
        10: [(8, 17)],
        11: [(7, 17)],
        12: [(7, 18)],
        13: [(8, 20)],
        14: [(9, 22)],
        15: [(8, 23)],
        16: [(8, 24)],
        17: [(8, 24)],
        18: [(8, 26)],
        19: [(8, 26)],
        20: [(7, 26)],
        21: [(7, 25)],
        22: [(7, 24)],
    }
    hare_mask = spans_to_mask(hare_spans)
    hare_border = outline_mask(hare_mask, 32, 32)

    # Base volume shading of white jade hare (top-left light + subtle celadon-white nephrite sheen)
    for (x, y) in hare_mask:
        if (x, y) in hare_border:
            continue
        if x <= 11:
            c.set_px(x, y, cw[5])
        elif x <= 16:
            c.set_px(x, y, cw[4])
        elif x <= 20:
            c.set_px(x, y, cw[3])
        else:
            c.set_px(x, y, cw[2])

    # Ears interior polish & hollows (left ear x=10..13, deep notch x=14..15, right ear x=16..19)
    for y in range(2, 8):
        c.set_px(11, y, wh[6] if y <= 4 else cw[5])
        c.set_px(12, y, cw[4] if y in (2, 3, 7) else cw[2])
    c.set_px(11, 8, cw[5])
    c.set_px(12, 8, cw[3])

    for y in range(3, 8):
        c.set_px(17, y, cw[4] if y <= 5 else cw[3])
        c.set_px(18, y, cw[2] if y in (4, 5, 6) else cw[3])
    c.set_px(16, 8, cw[3])
    c.set_px(17, 8, cw[2])

    # Head crown, snout highlight, carved jade almond eye, and cheek sheen
    c.hline(10, 13, 9, wh[6])
    c.set_px(14, 9, cw[1])  # crease at base of ear notch
    c.hline(15, 16, 9, cw[3])

    c.hline(9, 12, 10, wh[6])
    c.hline(13, 15, 10, cw[5])
    c.set_px(16, 10, cw[3])

    c.set_px(8, 11, wh[6])
    c.hline(9, 10, 11, cw[5])
    c.set_px(11, 11, cw[0])  # carved profile eye
    c.set_px(12, 11, wh[6])  # bright jade rim behind eye
    c.hline(13, 14, 11, cw[4])
    c.set_px(15, 11, md[7])
    c.set_px(16, 11, cw[3])

    c.hline(8, 9, 12, cw[5])
    c.hline(10, 12, 12, cw[4])
    c.hline(13, 14, 12, md[7])
    c.set_px(15, 12, cw[3])
    c.hline(16, 17, 12, cw[5])

    # Neck tuck & broad 3/4 dorsal back plane
    c.hline(10, 11, 13, cw[3])
    c.set_px(12, 13, cw[2])
    c.hline(13, 17, 13, wh[6])
    c.hline(18, 19, 13, cw[5])

    c.hline(10, 11, 14, cw[5])
    c.hline(12, 13, 14, cw[4])
    c.hline(14, 19, 14, wh[6])
    c.hline(20, 21, 14, cw[4])

    c.hline(9, 10, 15, wh[6])
    c.hline(11, 13, 15, cw[4])
    c.hline(14, 18, 15, cw[5])
    c.hline(19, 20, 15, md[7])
    c.hline(21, 22, 15, cw[3])

    # Upright forelegs, coiled sitting haunch crease, and puffy upturned jade tail
    c.hline(9, 10, 16, cw[5])
    c.set_px(11, 16, cw[3])
    c.hline(12, 14, 16, cw[4])
    c.set_px(15, 16, cw[2])  # upper thigh curve crease
    c.hline(16, 19, 16, cw[5])
    c.set_px(20, 16, md[7])
    c.hline(21, 23, 16, cw[3])

    c.hline(9, 10, 17, cw[4])
    c.set_px(11, 17, cw[1])  # foreleg shadow seam
    c.hline(12, 13, 17, cw[3])
    c.set_px(14, 17, cw[1])  # deep coiled haunch crease
    c.hline(15, 18, 17, cw[4])
    c.set_px(19, 17, md[7])
    c.hline(20, 22, 17, cw[3])
    c.set_px(23, 17, cw[2])

    c.hline(9, 10, 18, cw[4])
    c.set_px(11, 18, cw[1])
    c.hline(12, 13, 18, cw[2])
    c.set_px(14, 18, cw[1])
    c.hline(15, 18, 18, cw[4])
    c.hline(19, 21, 18, cw[3])
    c.set_px(22, 18, cw[2])
    c.set_px(23, 18, cw[1])  # tail cleft
    c.hline(24, 25, 18, wh[6])  # lit top of upturned tail

    c.hline(9, 10, 19, cw[4])
    c.set_px(11, 19, cw[1])
    c.hline(12, 13, 19, cw[2])
    c.hline(14, 17, 19, cw[3])
    c.hline(18, 21, 19, cw[2])
    c.set_px(22, 19, cw[1])
    c.set_px(23, 19, cw[1])
    c.set_px(24, 19, cw[5])
    c.set_px(25, 19, cw[3])

    # Forepaws & long resting hind foot
    c.hline(8, 10, 20, wh[6])
    c.set_px(11, 20, cw[1])
    c.hline(12, 14, 20, cw[4])
    c.hline(15, 18, 20, cw[3])
    c.hline(19, 22, 20, cw[2])
    c.set_px(23, 20, cw[1])
    c.set_px(24, 20, cw[3])
    c.set_px(25, 20, cw[2])

    c.hline(8, 10, 21, cw[3])
    c.set_px(11, 21, cw[1])
    c.hline(12, 17, 21, cw[3])
    c.hline(18, 22, 21, cw[1])
    c.hline(23, 24, 21, cw[2])

    for (x, y) in hare_border:
        c.set_px(x, y, cw[0])

    return c.img


def draw_flame_sculpture():
    c = PixelCanvas(32, 48)
    ink = PAL["ink"]
    yl = PAL["yellow"]
    rd = PAL["red"]

    # Contact shadow under ochre base
    c.hline(5, 28, 46, ink[0])
    c.set_px(4, 46, ink[1])
    c.set_px(29, 46, ink[1])
    c.vline(29, 43, 45, ink[0])
    c.set_px(29, 42, ink[1])

    # One ochre base in 3/4 top-down view (top plane y=32..38, front face y=39..45)
    base_spans = {
        32: [(6, 25)],
        33: [(5, 26)],
        34: [(4, 27)],
        35: [(4, 27)],
        36: [(4, 27)],
        37: [(4, 27)],
        38: [(4, 27)],
        39: [(4, 27)],
        40: [(4, 27)],
        41: [(4, 27)],
        42: [(4, 27)],
        43: [(4, 27)],
        44: [(3, 28)],
        45: [(3, 28)],
    }
    base_mask = spans_to_mask(base_spans)
    base_border = outline_mask(base_mask, 32, 48)

    # Ochre base top plane
    for y in range(33, 39):
        for x in range(5, 27):
            if x <= 17:
                c.set_px(x, y, yl[4])
            elif x <= 23:
                c.set_px(x, y, yl[3])
            else:
                c.set_px(x, y, yl[2])
    c.hline(6, 18, 33, yl[5])
    c.vline(5, 34, 38, yl[5])
    c.hline(5, 16, 38, yl[5])
    c.hline(17, 23, 38, yl[4])
    c.hline(24, 26, 38, yl[3])

    # Carved socket collar & cast shadow of red sandstone trunk on ochre top plane
    c.hline(18, 25, 35, yl[2])
    c.hline(18, 25, 36, yl[1])
    c.hline(7, 24, 37, yl[1])
    c.set_px(6, 36, yl[5])
    c.set_px(6, 37, yl[4])

    # Ochre base front face (cornice, stepped shadow, weathered ochre masonry, plinth foot)
    c.hline(5, 15, 39, yl[3])
    c.hline(16, 23, 39, yl[2])
    c.hline(24, 26, 39, yl[1])

    c.hline(5, 6, 40, yl[3])
    c.hline(7, 26, 40, yl[1])

    for y in (41, 42, 43):
        c.hline(5, 13, y, yl[3])
        c.hline(14, 20, y, yl[2])
        c.hline(21, 26, y, yl[1])

    # Sandstone masonry block seams and weathered ochre highlights
    c.vline(15, 41, 43, yl[1])
    c.vline(16, 41, 42, yl[3])
    c.hline(7, 9, 41, yl[4])
    c.set_px(11, 42, yl[4])
    c.set_px(8, 43, yl[2])
    c.set_px(19, 42, yl[1])
    c.set_px(23, 41, yl[2])

    # Wider ochre foot (y=44)
    c.hline(4, 14, 44, yl[4])
    c.hline(15, 21, 44, yl[3])
    c.hline(22, 27, 44, yl[2])

    for (x, y) in base_border:
        c.set_px(x, y, yl[0])

    # Three solid tongues of red sandstone curling upward from one root,
    # with the tallest central tip leaning right over a deep open notch (x=18..22, y=7..25).
    flame_spans = {
        2: [(15, 20)],
        3: [(13, 22)],
        4: [(12, 24)],
        5: [(11, 25)],
        6: [(11, 25)],
        7: [(11, 17), (20, 25)],
        8: [(11, 17), (21, 25)],
        9: [(11, 17), (22, 25)],
        10: [(11, 17), (23, 24)],
        11: [(11, 17)],
        12: [(6, 8), (11, 16)],
        13: [(5, 9), (11, 16)],
        14: [(4, 9), (11, 16)],
        15: [(4, 9), (11, 16)],
        16: [(3, 9), (11, 16), (24, 26)],
        17: [(3, 8), (11, 16), (23, 27)],
        18: [(3, 8), (11, 17), (23, 28)],
        19: [(3, 9), (12, 17), (23, 28)],
        20: [(3, 9), (12, 17), (23, 28)],
        21: [(3, 9), (12, 17), (22, 28)],
        22: [(3, 9), (12, 17), (22, 28)],
        23: [(4, 9), (12, 17), (22, 28)],
        24: [(4, 9), (12, 17), (22, 28)],
        25: [(4, 17), (22, 28)],
        26: [(4, 27)],
        27: [(5, 27)],
        28: [(5, 27)],
        29: [(6, 26)],
        30: [(6, 26)],
        31: [(6, 25)],
        32: [(7, 24)],
        33: [(7, 24)],
        34: [(7, 23)],
        35: [(7, 23)],
        36: [(8, 22)],
    }
    flame_mask = spans_to_mask(flame_spans)
    flame_border = outline_mask(flame_mask, 32, 48)

    # Base directional shading on red sandstone mass
    for (x, y) in flame_mask:
        if (x, y) in flame_border:
            continue
        # Left tongue (x <= 9)
        if x <= 9 and y <= 25:
            c.set_px(x, y, rd[4] if x <= 6 else rd[3])
        # Right tongue (x >= 22 and y >= 16)
        elif x >= 22 and y >= 16:
            if x <= 24:
                c.set_px(x, y, rd[3])
            elif x <= 26:
                c.set_px(x, y, rd[2])
            else:
                c.set_px(x, y, rd[1])
        # Center tallest tongue & overhanging tip
        elif y <= 10 and x >= 18:
            c.set_px(x, y, rd[4] if y <= 5 else rd[2])
        elif x <= 14:
            c.set_px(x, y, rd[4])
        elif x <= 18:
            c.set_px(x, y, rd[3])
        elif x <= 22:
            c.set_px(x, y, rd[2])
        else:
            c.set_px(x, y, rd[1])

    # Sculpted 3/4 top bevel planes (thick upward-facing surfaces on curls, arch, and saddles)
    # 1. Tallest tongue top arch & leaning tip upper plane (y=3..6)
    c.hline(14, 21, 3, rd[5])
    c.hline(13, 21, 4, rd[5])
    c.hline(22, 23, 4, rd[4])
    c.hline(12, 16, 5, rd[5])
    c.hline(17, 22, 5, rd[4])
    c.hline(23, 24, 5, rd[3])
    # Underside shadow of overhanging leaning tip (y=6..9)
    c.hline(18, 20, 6, rd[2])
    c.hline(21, 23, 7, rd[3])
    c.set_px(24, 7, rd[2])
    c.set_px(22, 8, rd[3])
    c.hline(23, 24, 8, rd[1])
    c.hline(23, 24, 9, rd[1])

    # Left bevel highlight along tallest stem
    for y in range(6, 25):
        c.set_px(12 if y <= 18 else 13, y, rd[5] if y <= 16 else rd[4])
        if y >= 10:
            c.set_px(16 if y >= 19 else 15, y, rd[2])

    # 2. Left tongue 3/4 upper curl bevel (y=13..22)
    c.hline(6, 8, 13, rd[5])
    c.hline(5, 7, 14, rd[5])
    c.set_px(8, 14, rd[4])
    c.hline(5, 6, 15, rd[5])
    c.hline(7, 8, 15, rd[3])
    for y in range(16, 23):
        c.set_px(4, y, rd[5])
        c.set_px(5, y, rd[4])
        c.set_px(7, y, rd[3])
        if (8, y) not in flame_border and (8, y) in flame_mask:
            c.set_px(8, y, rd[2])

    # 3. Left saddle 3/4 top surface (y=25..27, x=9..12)
    c.hline(9, 11, 25, rd[5])
    c.hline(9, 12, 26, rd[4])
    c.hline(9, 12, 27, rd[3])

    # 4. Deep notch saddle floor 3/4 top surface (y=26..28, x=18..22)
    c.hline(18, 21, 26, rd[5])
    c.hline(18, 22, 27, rd[4])
    c.hline(18, 22, 28, rd[3])

    # 5. Right tongue 3/4 upper curl bevel (y=17..22)
    c.hline(24, 26, 17, rd[5])
    c.hline(24, 26, 18, rd[4])
    c.set_px(27, 18, rd[3])
    for y in range(19, 25):
        c.set_px(24 if y <= 20 else 23, y, rd[4])
        c.set_px(25 if y <= 20 else 24, y, rd[3])
        c.set_px(27, y, rd[1])

    # 6. Unified lower red sandstone trunk volume & carved flutes (y=27..35)
    for y in range(28, 36):
        for x in range(7, 24):
            if (x, y) in flame_mask and (x, y) not in flame_border:
                if x <= 11:
                    c.set_px(x, y, rd[4])
                elif x <= 16:
                    c.set_px(x, y, rd[3])
                elif x <= 20:
                    c.set_px(x, y, rd[2])
                else:
                    c.set_px(x, y, rd[1])
    # Carved vertical convergence creases where the three tongues fuse into the trunk
    c.vline(11, 28, 33, rd[2])
    c.vline(12, 28, 32, rd[4])
    c.vline(18, 29, 34, rd[1])
    c.vline(17, 29, 33, rd[3])

    # Sedimentary red sandstone strata flecks
    strata_light = [(13, 11), (14, 11), (13, 17), (14, 17), (6, 19), (13, 23), (9, 30), (10, 30), (14, 32)]
    strata_dark = [(15, 13), (7, 21), (15, 21), (25, 22), (26, 22), (15, 29), (16, 29), (13, 34), (20, 31)]
    for (x, y) in strata_light:
        if (x, y) in flame_mask and (x, y) not in flame_border:
            c.set_px(x, y, rd[5])
    for (x, y) in strata_dark:
        if (x, y) in flame_mask and (x, y) not in flame_border:
            c.set_px(x, y, rd[1])

    for (x, y) in flame_border:
        c.set_px(x, y, rd[0])

    return c.img


def draw_poppy_font():
    c = PixelCanvas(32, 32)
    ink = PAL["ink"]
    kuro = PAL["kuro"]
    rd = PAL["red"]
    bl = PAL["blue"]

    # Contact shadow under short black pedestal
    c.hline(8, 24, 30, ink[0])
    c.set_px(7, 30, ink[1])
    c.set_px(25, 30, ink[1])
    c.vline(25, 28, 29, ink[0])

    # Short black pedestal (y=21..29, x=7..24)
    ped_spans = {
        21: [(10, 21)],
        22: [(10, 21)],
        23: [(10, 21)],
        24: [(9, 22)],
        25: [(9, 22)],
        26: [(7, 24)],
        27: [(7, 24)],
        28: [(7, 24)],
        29: [(8, 23)],
    }
    ped_mask = spans_to_mask(ped_spans)
    ped_border = outline_mask(ped_mask, 32, 32)

    # Pedestal shading (cast shadow under red basin overhang + flared foot molding)
    c.hline(11, 20, 22, kuro[1])
    c.hline(11, 13, 23, kuro[3])
    c.hline(14, 17, 23, kuro[2])
    c.hline(18, 20, 23, kuro[1])

    c.hline(10, 13, 24, kuro[4])
    c.hline(14, 17, 24, kuro[3])
    c.hline(18, 21, 24, kuro[2])

    c.hline(10, 12, 25, kuro[3])
    c.hline(13, 17, 25, kuro[2])
    c.hline(18, 21, 25, kuro[1])

    # 3/4 top bevel of flared black pedestal foot (y=26)
    c.hline(8, 12, 26, kuro[5])
    c.hline(13, 16, 26, kuro[4])
    c.hline(17, 20, 26, kuro[3])
    c.hline(21, 23, 26, kuro[2])

    # Pedestal foot front face (y=27..28)
    for y in (27, 28):
        c.hline(8, 12, y, kuro[3])
        c.hline(13, 18, y, kuro[2])
        c.hline(19, 23, y, kuro[1])

    for (x, y) in ped_border:
        c.set_px(x, y, kuro[0])

    # Four-petaled red stone poppy basin with uneven rim (y=2..22, x=2..29)
    # Petal 1 (top-left, peaks y=2), Petal 2 (top-right, peaks y=3, wider right),
    # Petal 3 (front-left, swells x=2), Petal 4 (front-right, swells x=29),
    # separated by 4 clear notches (top x=15..16, left y=9..10, right y=10..11, bottom-front x=15..16).
    basin_spans = {
        2: [(8, 12)],
        3: [(6, 14), (18, 23)],
        4: [(4, 14), (17, 26)],
        5: [(3, 28)],
        6: [(3, 28)],
        7: [(3, 28)],
        8: [(3, 28)],
        9: [(4, 28)],
        10: [(4, 27)],
        11: [(2, 27)],
        12: [(2, 29)],
        13: [(2, 29)],
        14: [(2, 29)],
        15: [(2, 29)],
        16: [(2, 29)],
        17: [(3, 28)],
        18: [(4, 27)],
        19: [(5, 26)],
        20: [(6, 25)],
        21: [(8, 23)],
        22: [(9, 14), (17, 22)],
    }
    basin_mask = spans_to_mask(basin_spans)
    basin_border = outline_mask(basin_mask, 32, 32)

    # Base fill of red stone basin
    for (x, y) in basin_mask:
        if (x, y) in basin_border:
            continue
        if y <= 10:
            c.set_px(x, y, rd[4] if x <= 16 else rd[3])
        else:
            if x <= 11:
                c.set_px(x, y, rd[4] if y <= 17 else rd[3])
            elif x <= 15:
                c.set_px(x, y, rd[3])
            elif x <= 22:
                c.set_px(x, y, rd[3] if y <= 15 else rd[2])
            else:
                c.set_px(x, y, rd[2] if y <= 15 else rd[1])

    # Back rim top highlights on Petal 1 (top-left) and Petal 2 (top-right)
    c.hline(7, 13, 3, rd[5])
    c.hline(5, 13, 4, rd[5])
    c.hline(4, 7, 5, rd[5])
    c.hline(8, 14, 5, rd[4])
    c.hline(15, 16, 5, rd[1])  # carved top cleft seam between Petal 1 & Petal 2
    c.hline(18, 22, 4, rd[5])
    c.hline(23, 25, 4, rd[4])
    c.hline(17, 24, 5, rd[4])
    c.hline(25, 27, 5, rd[3])

    # Inner back wall of red stone basin visible above water (y=6..7)
    c.hline(6, 14, 6, rd[2])
    c.hline(15, 16, 6, rd[1])
    c.hline(17, 25, 6, rd[3])
    c.hline(15, 16, 7, rd[1])

    # Left & right broad petal rim shoulders (y=6..11)
    for y in range(6, 9):
        c.set_px(4, y, rd[5])
        c.set_px(5, y, rd[4])
        c.set_px(26, y, rd[4])
        c.set_px(27, y, rd[3])
    c.set_px(5, 9, rd[2])   # left cleft crease
    c.set_px(5, 10, rd[1])
    c.set_px(26, 10, rd[1])  # right cleft crease
    c.set_px(26, 11, rd[1])

    # Blue water filling the 4-lobed interior of the poppy basin (y=7..14, x=5..26)
    water_spans = {
        7: [(7, 14), (17, 24)],
        8: [(6, 25)],
        9: [(6, 25)],
        10: [(6, 25)],
        11: [(5, 26)],
        12: [(5, 26)],
        13: [(6, 14), (17, 25)],
        14: [(8, 13), (18, 22)],
    }
    water_mask = spans_to_mask(water_spans)

    for (x, y) in water_mask:
        if (x, y - 1) not in water_mask:
            c.set_px(x, y, bl[0] if x <= 16 else bl[1])
        elif (x - 1, y) not in water_mask or (x + 1, y) not in water_mask:
            c.set_px(x, y, bl[1] if x <= 14 else bl[2])
        elif y == 8:
            c.set_px(x, y, bl[2])
        else:
            c.set_px(x, y, bl[3])

    # Deeper water pocket shading & concentric blue water ripples + bright glints
    c.hline(7, 14, 8, bl[1])
    c.hline(15, 16, 8, bl[0])
    c.hline(9, 13, 9, bl[4])
    c.hline(18, 22, 9, bl[4])
    c.set_px(8, 10, bl[4])
    c.set_px(14, 10, bl[4])
    c.set_px(23, 10, bl[4])
    c.hline(8, 13, 12, bl[4])
    c.hline(18, 23, 12, bl[4])
    c.hline(9, 12, 13, bl[2])
    c.hline(19, 22, 13, bl[2])
    # Specular water surface highlights
    c.hline(10, 11, 9, bl[5])
    c.set_px(12, 10, bl[5])
    c.set_px(15, 10, bl[5])
    c.hline(19, 20, 11, bl[5])
    c.set_px(9, 11, bl[4])

    # Uneven undulating front top rim of Petal 3 (front-left) and Petal 4 (front-right)
    # Petal 3 front rim sweeps down unevenly to y=15..16 before rising to overlap at x=14..15
    c.hline(3, 4, 11, rd[5])
    c.hline(3, 4, 12, rd[5])
    c.hline(3, 5, 13, rd[5])
    c.hline(4, 7, 14, rd[5])
    c.hline(14, 15, 13, rd[4])
    c.hline(14, 15, 14, rd[5])
    c.hline(7, 14, 15, rd[5])
    c.hline(8, 13, 16, rd[4])

    # Petal 4 front rim sits unevenly 1px higher (y=14..15) and sweeps right to x=28
    c.hline(27, 28, 12, rd[4])
    c.hline(26, 28, 13, rd[4])
    c.hline(17, 18, 14, rd[4])
    c.hline(23, 27, 14, rd[4])
    c.hline(17, 24, 15, rd[4])
    c.hline(25, 28, 15, rd[3])

    # Sculpted exterior front faces of Petal 3 & Petal 4 (fluted ribs, overlap seam, lower curve)
    # Center overlapping petal cleft seam at x=15..16
    c.set_px(16, 13, rd[1])
    for y in range(14, 21):
        c.set_px(15, y, rd[3] if y <= 17 else rd[2])
        c.set_px(16, y, rd[0] if y in (14, 20) else rd[1])

    # Radial poppy-petal stone ribs & lower bowl underside shading
    for (rx, ry) in [(6, 16), (7, 17), (8, 18), (11, 17), (11, 18), (5, 15)]:
        c.set_px(rx, ry, rd[4])
    for (rx, ry) in [(9, 19), (10, 20), (13, 19), (13, 20), (6, 18), (7, 19)]:
        c.set_px(rx, ry, rd[2])
    c.hline(9, 14, 21, rd[1])

    for (rx, ry) in [(19, 16), (19, 17), (22, 16), (22, 17)]:
        c.set_px(rx, ry, rd[3])
    for (rx, ry) in [(18, 19), (18, 20), (21, 18), (21, 19), (24, 17), (25, 18), (26, 17)]:
        c.set_px(rx, ry, rd[1])
    c.hline(17, 22, 21, rd[1])

    for (x, y) in basin_border:
        c.set_px(x, y, rd[0])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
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
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in locked palette"
                )


def main():
    random.seed(1634)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-temple-hare-statue", (32, 32), draw_hare_statue()),
        ("fa-temple-flame-sculpture", (32, 48), draw_flame_sculpture()),
        ("fa-temple-poppy-font", (32, 32), draw_poppy_font()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()