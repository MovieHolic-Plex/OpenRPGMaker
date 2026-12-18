import math
import os
import pathlib
import random
import sys
from PIL import Image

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
    (int(c[1:3], 16), int(c[3:5], 16), int(c[5:7], 16))
    for cols in PALETTE_HEX.values()
    for c in cols
}


class Canvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.pix = self.img.load()

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

    def clear_px(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = (0, 0, 0, 0)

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
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, color)


def draw_bookbinder_apron_screen():
    c = Canvas(32, 48)

    INK0 = PAL["ink"][0]
    PAV0 = PAL["pavement"][0]

    # Oak wood ramp
    W0, W1, W2, W3, W4, W5, W6 = PAL["wood"]
    C5 = PAL["cedar"][5]

    # Ochre leather ramp
    L0, L1, L2, L3, L4, L5 = PAL["yellow"]
    LT = PAL["orange"][3]  # Warm tan stitch / leather grain accent

    # Red book & cream pages
    R0, R1, R2, R3, R4, R5 = PAL["red"]
    P0, P1, P2, P3, P4, P5, P6 = PAL["cream"]
    ST5 = PAL["steel"][5]

    # 1. Soft opaque contact shadow under trestle sled feet and stretcher
    c.rect(2, 41, 8, 46, PAV0)
    c.px(1, 42, PAV0)
    c.px(1, 43, PAV0)
    c.px(1, 44, PAV0)
    c.px(9, 42, PAV0)
    c.px(9, 43, PAV0)
    c.px(9, 44, PAV0)
    c.rect(2, 44, 8, 46, INK0)
    c.px(2, 46, PAV0)
    c.px(8, 46, PAV0)

    c.rect(23, 41, 29, 46, PAV0)
    c.px(22, 42, PAV0)
    c.px(22, 43, PAV0)
    c.px(22, 44, PAV0)
    c.px(30, 42, PAV0)
    c.px(30, 43, PAV0)
    c.px(30, 44, PAV0)
    c.rect(23, 44, 29, 46, INK0)
    c.px(23, 46, PAV0)
    c.px(29, 46, PAV0)

    c.rect(9, 41, 22, 44, PAV0)
    c.rect(10, 42, 21, 43, INK0)

    # 2. Lower oak stretcher beam (3/4 top plane + front face)
    c.hline(8, 23, 38, W0)
    c.hline(8, 23, 39, W4)
    c.hline(10, 21, 39, W3)  # Shadow directly below apron hem
    c.px(8, 39, W5)
    c.hline(8, 23, 40, W3)
    c.px(9, 40, W4)
    c.px(14, 40, W4)
    c.hline(19, 23, 40, W2)
    c.hline(8, 23, 41, W2)
    c.hline(20, 23, 41, W1)
    c.hline(8, 23, 42, W0)

    # 3. Freestanding oak trestle sled feet (deep front-to-back 3/4 footprint)
    # Left sled foot (x=2..8, y=34..45)
    c.hline(3, 7, 34, W0)
    c.vline(2, 35, 44, W0)
    c.vline(8, 35, 44, W0)
    c.hline(3, 7, 45, W0)
    # Back top plane behind upright
    for y in range(35, 39):
        c.px(3, y, W5)
        c.px(4, y, W4)
        c.px(5, y, W4)
        c.px(6, y, W3)
        c.px(7, y, W2)
    # Front top plane projecting forward
    for y in range(40, 43):
        c.px(3, y, W6 if y < 42 else C5)
        c.px(4, y, W5)
        c.px(5, y, W5 if y == 42 else W4)
        c.px(6, y, W4)
        c.px(7, y, W3)
    # Front vertical end-grain face
    c.px(3, 43, W4)
    c.px(4, 43, W3)
    c.px(5, 43, W4)
    c.px(6, 43, W3)
    c.px(7, 43, W2)
    c.hline(3, 5, 44, W2)
    c.hline(6, 7, 44, W1)

    # Right sled foot (x=23..29, y=34..45)
    c.hline(24, 28, 34, W0)
    c.vline(23, 35, 44, W0)
    c.vline(29, 35, 44, W0)
    c.hline(24, 28, 45, W0)
    # Back top plane
    for y in range(35, 39):
        c.px(24, y, W4)
        c.px(25, y, W4)
        c.px(26, y, W3)
        c.px(27, y, W3)
        c.px(28, y, W2)
    # Front top plane projecting forward
    for y in range(40, 43):
        c.px(24, y, W5)
        c.px(25, y, W5 if y == 42 else W4)
        c.px(26, y, W4)
        c.px(27, y, W3)
        c.px(28, y, W2)
    # Front vertical end-grain face
    c.px(24, 43, W3)
    c.px(25, 43, W3)
    c.px(26, 43, W4)
    c.px(27, 43, W2)
    c.px(28, 43, W2)
    c.hline(24, 25, 44, W2)
    c.hline(26, 28, 44, W1)

    # 4. Top oak cross-rail (3/4 top plane + front face)
    c.hline(7, 24, 9, W0)
    c.hline(7, 17, 10, W6)
    c.hline(18, 24, 10, W5)
    c.hline(7, 13, 11, C5)
    c.hline(14, 19, 11, W5)
    c.hline(20, 24, 11, W4)
    c.hline(7, 18, 12, W4)
    c.hline(19, 24, 12, W3)
    c.hline(7, 18, 13, W3)
    c.hline(19, 24, 13, W2)
    c.hline(7, 24, 14, W0)

    # 5. Two freestanding oak uprights with 3/4 top planes
    # Left upright (x=3..7, y=7..40)
    c.hline(3, 7, 7, W0)
    for y in (8, 9):
        c.px(3, y, W0)
        c.px(4, y, C5)
        c.px(5, y, W6)
        c.px(6, y, W5)
        c.px(7, y, W0)
    c.px(3, 10, W0)
    c.px(4, 10, W5)
    c.px(5, 10, W4)
    c.px(6, 10, W3)
    c.px(7, 10, W2)
    c.px(3, 11, W0)
    c.px(4, 11, W3)
    c.px(5, 11, W2)
    c.px(6, 11, W2)
    c.px(7, 11, W3)
    for y in range(12, 40):
        c.px(3, y, W0)
        c.px(4, y, W6 if y in (13, 14, 24, 25) else W5)
        c.px(5, y, W3 if y in (20, 21, 33) else W4)
        c.px(6, y, W3 if y < 18 else W2)
        if 15 <= y <= 37:
            c.px(7, y, W0)
    c.px(4, 21, W4)
    c.px(4, 34, W4)
    c.px(5, 12, C5)  # Mortise peg
    c.px(5, 38, C5)  # Lower mortise peg

    # Right upright (x=24..28, y=7..40)
    c.hline(24, 28, 7, W0)
    for y in (8, 9):
        c.px(24, y, W0)
        c.px(25, y, W6)
        c.px(26, y, W5)
        c.px(27, y, W4)
        c.px(28, y, W0)
    c.px(24, 10, W4)
    c.px(25, 10, W4)
    c.px(26, 10, W3)
    c.px(27, 10, W2)
    c.px(28, 10, W0)
    c.px(24, 11, W3)
    c.px(25, 11, W2)
    c.px(26, 11, W2)
    c.px(27, 11, W1)
    c.px(28, 11, W0)
    for y in range(12, 40):
        if 15 <= y <= 37:
            c.px(24, y, W0)
        c.px(25, y, W5 if y < 19 else W4)
        c.px(26, y, W2 if y in (22, 23, 35) else W3)
        c.px(27, y, W2 if y < 25 else W1)
        c.px(28, y, W0)
    c.px(25, 24, W3)
    c.px(26, 12, W5)  # Mortise peg
    c.px(26, 38, W5)  # Lower mortise peg

    # 6. Broad ochre leather apron stretched between the uprights
    # Top corner mounting tabs wrapping over the oak rail
    for x in (8, 9):
        c.px(x, 9, L0)
        c.px(x, 10, L5)
        c.px(x, 11, L4)
        c.px(x, 12, L3)
    for x in (22, 23):
        c.px(x, 9, L0)
        c.px(x, 10, L4)
        c.px(x, 11, L3)
        c.px(x, 12, L2)

    # Leather side tie-straps wrapping around left and right oak posts
    for ty in (16, 30):
        c.px(3, ty, L0)
        c.px(3, ty + 1, L0)
        c.hline(4, 6, ty, L4)
        c.hline(4, 6, ty + 1, L2)
        c.px(7, ty, L3)
        c.px(7, ty + 1, L1)

        c.px(28, ty, L0)
        c.px(28, ty + 1, L0)
        c.hline(25, 27, ty, L3)
        c.hline(25, 27, ty + 1, L1)
        c.px(24, ty, L3)
        c.px(24, ty + 1, L1)

    # Main apron body (x=8..23, y=13..37)
    # Top hem dips 1px at center (x=13..18) so the oak rail remains clearly visible behind the neck loop
    c.hline(8, 12, 12, L0)
    c.hline(19, 23, 12, L0)
    c.hline(13, 18, 13, L0)

    for y in range(13, 38):
        for x in range(8, 24):
            if y == 13 and 13 <= x <= 18:
                continue
            if y == 37 and (x <= 9 or x >= 22):
                continue
            # Top-left lighting and drape volume across ochre leather
            d = (x - 8) + (y - 13) * 0.55
            if d < 7.5:
                col = L4
            elif d < 17.5:
                col = L3
            elif d < 23.0:
                col = L2
            else:
                col = L1
            c.px(x, y, col)

    # Top rolled hem highlight of apron
    c.hline(8, 12, 13, L5)
    c.hline(13, 17, 14, L5)
    c.px(18, 14, L4)
    c.hline(19, 22, 13, L4)
    c.px(23, 13, L3)

    # Diagonal tension folds radiating from upper corners
    c.px(10, 15, L5)
    c.px(11, 16, L5)
    c.px(12, 17, L4)
    c.px(21, 15, L2)
    c.px(20, 16, L2)

    # Saddle-stitch border lines along apron sides and bottom
    for y in range(15, 36, 2):
        c.px(9, y, LT)
        c.px(22, y, L1 if y > 26 else LT)
    for x in range(11, 21, 2):
        c.px(x, 36, L2)

    # Bottom catenary hem outline
    c.px(8, 37, L0)
    c.px(9, 37, L0)
    c.hline(10, 21, 38, L0)
    c.px(22, 37, L0)
    c.px(23, 37, L0)

    # 7. Ochre leather neck loop arching above the rail (x=10..21, y=1..12)
    # Outer and inner outlines with clear hollow gap (x=14..17, y=5..8) above the oak rail (y=9)
    c.hline(13, 18, 1, L0)
    c.px(12, 2, L0)
    c.hline(13, 16, 2, L5)
    c.hline(17, 18, 2, L4)
    c.px(19, 2, L0)

    c.px(11, 3, L0)
    c.hline(12, 13, 3, L5)
    c.hline(14, 17, 3, L4)
    c.hline(18, 19, 3, L3)
    c.px(20, 3, L0)

    c.px(11, 4, L0)
    c.px(12, 4, L4)
    c.px(13, 4, L3)
    c.hline(14, 17, 4, L0)  # Inner top arch outline
    c.px(18, 4, L2)
    c.px(19, 4, L3)
    c.px(20, 4, L0)

    for y in range(5, 9):
        c.px(10, y, L0)
        c.px(11, y, L4)
        c.px(12, y, L3)
        c.px(13, y, L0)

        c.px(18, y, L0)
        c.px(19, y, L3)
        c.px(20, y, L2)
        c.px(21, y, L0)

    # Straps crossing down in front of the rail to join the apron bib with brass rivets
    for y in range(9, 13):
        c.px(10, y, L0)
        c.px(11, y, L5 if y <= 10 else L4)
        c.px(12, y, L4 if y <= 10 else L3)
        c.px(13, y, L0)

        c.px(18, y, L0)
        c.px(19, y, L4 if y <= 10 else L3)
        c.px(20, y, L3 if y <= 10 else L2)
        c.px(21, y, L0)

    # Brass grommets/rivets at strap junctions
    c.px(11, 13, ST5)
    c.px(20, 13, ST5)
    c.px(9, 14, ST5)
    c.px(22, 14, ST5)

    # 8. Thick red book protruding from the front pocket in 3/4 top-down view
    # Cast shadow of book onto apron to its right
    c.vline(21, 19, 25, L2)
    c.vline(20, 18, 25, L1)

    # Book outlines
    c.hline(12, 19, 17, R0)
    c.vline(11, 18, 26, R0)
    c.vline(20, 18, 26, R0)

    # Back red cover board top edge
    c.hline(12, 16, 18, R4)
    c.hline(17, 19, 18, R3)

    # Thick rounded red spine on left (x=12)
    c.px(12, 19, R5)
    c.px(12, 20, R4)
    c.px(12, 21, R4)
    c.px(12, 22, L4)  # Gold tooling rib
    c.px(12, 23, R3)
    c.px(12, 24, R3)
    c.px(12, 25, L3)  # Gold tooling rib
    c.px(12, 26, R2)

    # Thick cream page-block top plane (x=13..19, y=19..20)
    c.hline(13, 16, 19, P6)
    c.hline(17, 18, 19, P5)
    c.px(19, 19, P4)
    c.px(16, 19, L4)  # Gold bookmark tab at top of pages
    c.hline(13, 15, 20, P5)
    c.hline(16, 18, 20, P4)
    c.px(19, 20, P3)

    # Right vertical fore-edge of thick page block (x=19, y=21..26)
    for y in range(21, 27):
        c.px(19, y, P4 if y % 2 == 1 else P3)
    c.vline(20, 19, 26, P0)

    # Front red cover board (x=13..18, y=21..26)
    c.hline(13, 17, 21, R5)  # Top bevel of front cover board
    c.px(18, 21, R4)
    for y in range(22, 27):
        for x in range(13, 19):
            c.px(x, y, R3 if x <= 15 else (R2 if x <= 17 else R1))
    # Embossed gold emblem on front cover
    c.px(15, 23, L5)
    c.px(16, 23, L4)
    c.px(15, 24, L4)
    c.px(16, 24, L3)

    # 9. Bulging front ochre pocket overlapping bottom of book (x=10..21, y=25..35)
    c.px(10, 25, L0)
    c.px(11, 25, W0)
    c.px(20, 25, W0)
    c.px(21, 25, L0)

    # Curved gaping pocket mouth rim bowing forward around book
    c.vline(10, 26, 34, L0)
    c.vline(21, 26, 34, L0)
    c.px(11, 26, L4)
    c.px(20, 26, L3)
    c.hline(12, 19, 26, L0)  # Pocket rim outline overlapping red book
    c.hline(12, 15, 27, L5)  # Bright upward-facing top lip of bulging pocket
    c.hline(16, 18, 27, L4)
    c.px(19, 27, L3)
    c.px(11, 27, ST5)  # Left pocket corner rivet
    c.px(20, 27, ST5)  # Right pocket corner rivet

    # Volumetric pocket bulge fill (x=11..20, y=28..34)
    for y in range(28, 35):
        for x in range(11, 21):
            if 12 <= x <= 15 and 28 <= y <= 30:
                col = L4
            elif x <= 18 and y <= 32:
                col = L3
            elif x <= 19 and y <= 33:
                col = L2
            else:
                col = L1
            c.px(x, y, col)
    c.px(13, 28, L5)  # Peak highlight on bulging pocket
    c.px(14, 28, L5)
    # Pocket stitching
    for y in (29, 31, 33):
        c.px(11, y, LT)
        c.px(20, y, L1)
    for x in (13, 15, 17):
        c.px(x, 33, LT)

    c.hline(11, 20, 35, L0)  # Bottom pocket outline
    c.hline(12, 20, 36, L1)  # Cast shadow under bulging pocket

    return c.img


def draw_scroll_arm_lamp():
    c = Canvas(32, 48)

    INK0 = PAL["ink"][0]
    PAV0 = PAL["pavement"][0]

    # Brass / antique bronze ramp
    B0, B1, B2, B3, B4, B5 = PAL["yellow"]
    ST1 = PAL["straw"][1]

    # Amber glass globe ramp
    G0, G1, G2, G3, G4, G5 = PAL["orange"]
    G6 = PAL["cream"][6]

    # 1. Soft opaque contact shadow under square brass foot
    c.rect(4, 43, 24, 46, PAV0)
    c.px(3, 44, PAV0)
    c.px(3, 45, PAV0)
    c.px(25, 44, PAV0)
    c.px(25, 45, PAV0)
    c.px(4, 46, (0, 0, 0, 0))
    c.px(24, 46, (0, 0, 0, 0))
    c.hline(5, 23, 45, INK0)
    c.hline(6, 22, 46, INK0)

    # 2. Square brass foot in 3/4 top-down perspective (x=3..24, y=36..45)
    c.hline(4, 23, 36, B0)
    c.vline(3, 37, 44, B0)
    c.vline(24, 37, 44, B0)
    c.hline(4, 23, 45, B0)

    # Broad horizontal top plane of the square brass foot (y=37..42)
    c.hline(4, 14, 37, B5)
    c.hline(15, 20, 37, B4)
    c.hline(21, 23, 37, B3)
    for y in range(38, 42):
        for x in range(4, 24):
            if x == 4:
                col = B4
            elif x == 23:
                col = B2
            else:
                col = B3
            c.px(x, y, col)

    # Engraved inset square border on top surface of foot
    c.hline(6, 21, 38, B2)
    c.vline(21, 38, 41, B2)
    c.hline(6, 20, 41, B4)

    # Warm amber bounce-light pool on the polished brass foot under the globe
    c.hline(15, 19, 39, B4)
    c.hline(16, 18, 39, G4)
    c.hline(15, 19, 40, G4)
    c.px(17, 40, G5)

    # Front top-edge catchlight bevel
    c.hline(4, 15, 42, B5)
    c.hline(16, 21, 42, B4)
    c.hline(22, 23, 42, B3)

    # Stepped front vertical face of square brass foot (y=43..44)
    c.hline(4, 6, 43, B3)
    c.hline(7, 20, 43, B2)
    c.hline(21, 23, 43, B2)
    c.hline(4, 6, 44, B2)
    c.hline(7, 20, 44, B1)
    c.hline(21, 23, 44, ST1)

    # Upper stepped square plinth anchoring the scroll shaft (x=4..12, y=34..39)
    c.hline(5, 11, 34, B0)
    c.vline(4, 35, 38, B0)
    c.vline(12, 35, 38, B1)
    c.hline(5, 11, 39, B1)
    c.hline(5, 9, 35, B5)
    c.hline(10, 11, 35, B4)
    c.hline(5, 11, 36, B4)
    c.hline(5, 8, 37, B3)
    c.hline(9, 11, 37, B2)
    c.hline(5, 8, 38, B2)
    c.hline(9, 11, 38, B1)

    # 3. Half-open scroll arm (wide 3/4 brass ribbon sheet + lower & upper scroll rolls)
    # Lower tight decorative scroll roll at base of vertical sheet (x=3..9, y=31..35)
    c.hline(4, 8, 31, B0)
    c.px(3, 32, B0)
    c.px(3, 33, B0)
    c.px(3, 34, B0)
    c.px(4, 32, B5)
    c.px(5, 32, B5)
    c.px(6, 32, B4)
    c.px(7, 32, B4)
    c.px(8, 32, B3)
    c.px(4, 33, B4)
    c.px(5, 33, B2)
    c.px(6, 33, B0)  # Lower scroll spiral eye
    c.px(7, 33, B3)
    c.px(8, 33, B2)
    c.hline(4, 7, 34, B3)
    c.px(8, 34, B1)

    # Rising vertical scroll sheet (x=4..10, y=7..31) showing lit outer face AND concave inner back
    for y in range(11, 32):
        c.px(4, y, B0)                         # Back-left outline
        c.px(5, y, B5 if y < 19 else B4)       # Top-left lit outer curvature
        c.px(6, y, B4 if y < 23 else B3)       # Mid outer face
        c.px(7, y, B5 if y < 20 else B4)       # Front cut-edge highlight of brass sheet
        c.px(8, y, B1)                         # Inner shadow crease
        # Concave inner surface of scroll sheet catching amber glow near globe
        c.px(9, y, G3 if 14 <= y <= 20 else (B2 if 12 <= y <= 23 else ST1))
        c.px(10, y, B0)                        # Back-right outline of vertical sheet
    c.vline(10, 32, 34, B0)
    c.vline(9, 32, 34, ST1)

    # Broad overarching 3/4 top plane of the scroll curl (x=5..28, y=2..11)
    # Smooth pixel-art curve profiles for back arch and front arch (6px 3/4 ribbon width)
    back_top = {
        5: 8, 6: 6, 7: 5, 8: 4, 9: 3, 10: 3,
        11: 2, 12: 2, 13: 2, 14: 2, 15: 2, 16: 2, 17: 2, 18: 2, 19: 2, 20: 2,
        21: 3, 22: 3, 23: 4, 24: 4, 25: 5, 26: 6, 27: 8, 28: 10
    }
    front_bot = {
        5: 12, 6: 11, 7: 10, 8: 10, 9: 9, 10: 8,
        11: 8, 12: 8, 13: 8, 14: 8, 15: 8, 16: 8, 17: 8, 18: 8, 19: 8, 20: 8,
        21: 9, 22: 9, 23: 10, 24: 10, 25: 11, 26: 12, 27: 13, 28: 15
    }

    for x in range(5, 29):
        yt = back_top[x]
        yb = front_bot[x]
        c.px(x, yt, B0)
        if x > 5 and back_top[x - 1] > yt + 1:
            c.vline(x - 1, yt + 1, back_top[x - 1], B0)
        if x > 5 and back_top[x] > back_top[x - 1] + 1:
            c.vline(x, back_top[x - 1] + 1, yt, B0)

        for y in range(yt + 1, yb):
            if x <= 16:
                col = B5 if y <= yt + 2 else B4
            elif x <= 22:
                col = B4 if y <= yt + 2 else B3
            elif x <= 25:
                col = B3
            else:
                col = B2
            # Subtle engraved decorative scroll line along middle of brass sheet
            if y == yt + 3 and 9 <= x <= 23:
                col = B3 if x <= 17 else B2
            c.px(x, y, col)

        # Crisp front-edge catchlight and dark front-lip outline
        if x >= 8:
            c.px(x, yb - 1, B5 if x <= 16 else (B4 if x <= 22 else B3))
            c.px(x, yb, B0)

    # Concave warm-lit underside sliver under top arch
    c.hline(10, 21, 9, B1)
    c.hline(13, 19, 9, G2)

    # Outward & inward-curled scroll cylinder (volute) on the right (x=22..29, y=12..23)
    # Recessed 3/4 cylindrical barrel of the rolled scroll end (x=22..27, y=13..17)
    c.vline(29, 11, 19, B0)
    c.px(28, 11, B2)
    c.px(28, 12, B2)
    for y in range(14, 18):
        c.px(28, y, B2 if y < 17 else B1)
    c.px(22, 15, B0)
    c.px(23, 14, B0)
    c.px(24, 14, B0)
    c.px(25, 14, B1)
    c.px(26, 15, B1)
    c.px(27, 15, B1)

    # Lit cylindrical barrel receding in 3/4 view
    c.px(23, 15, B5)
    c.px(24, 15, B5)
    c.px(25, 15, B4)
    c.px(22, 16, B0)
    c.px(23, 16, B4)
    c.px(24, 16, B4)
    c.px(25, 16, B3)
    c.px(26, 16, B2)
    c.px(27, 16, B2)

    # Front spiral coil cross-section of the rolled scroll end (x=22..29, y=17..23)
    c.vline(22, 17, 20, B0)
    c.px(23, 21, B0)
    c.px(24, 22, B0)
    c.hline(25, 27, 23, B0)
    c.px(28, 22, B0)
    c.px(28, 21, B0)
    c.px(29, 20, B0)

    # Spiral brass ribbon coil fill + dark hollow scroll eye
    c.px(23, 17, G4)  # Amber glow reflection on inner side of scroll roll
    c.px(23, 18, G4)
    c.px(23, 19, B4)
    c.px(23, 20, B3)
    c.px(24, 17, B5)
    c.px(25, 17, B5)
    c.px(26, 17, B4)
    c.px(27, 17, B3)
    c.px(28, 17, B2)

    c.px(24, 18, B4)
    c.px(25, 18, B0)  # Inner spiral crease
    c.px(26, 18, B0)
    c.px(27, 18, B3)
    c.px(28, 18, B2)

    c.px(24, 19, B0)
    c.px(25, 19, B4)  # Inner curled tip inside eye
    c.px(26, 19, B3)
    c.px(27, 19, B0)
    c.px(28, 19, B2)

    c.px(24, 20, B3)
    c.px(25, 20, B0)
    c.px(26, 20, B0)
    c.px(27, 20, B2)
    c.px(28, 20, B1)

    c.px(24, 21, B3)
    c.px(25, 21, B3)
    c.px(26, 21, B2)
    c.px(27, 21, B2)
    c.px(25, 22, B2)
    c.px(26, 22, B2)
    c.px(27, 22, B1)

    # 4. Brass fitter socket & single glowing amber glass globe nested inside the curl
    # Brass fitter collar (x=14..19, y=9..11)
    c.hline(15, 18, 9, B2)
    c.px(14, 10, B0)
    c.px(15, 10, B5)
    c.px(16, 10, B4)
    c.px(17, 10, B3)
    c.px(18, 10, B2)
    c.px(19, 10, B0)
    c.px(14, 11, B0)
    c.px(15, 11, B3)
    c.px(16, 11, B2)
    c.px(17, 11, B2)
    c.px(18, 11, B1)
    c.px(19, 11, B0)

    # 10x10 round amber glass globe (x=12..21, y=12..21) using [4,6,8,10,10,10,10,8,6,4] span
    globe_spans = {
        12: (15, 18),
        13: (14, 19),
        14: (13, 20),
        15: (12, 21),
        16: (12, 21),
        17: (12, 21),
        18: (12, 21),
        19: (13, 20),
        20: (14, 19),
        21: (15, 18),
    }

    for y, (x1, x2) in globe_spans.items():
        for x in range(x1, x2 + 1):
            if y in (12, 21) or x in (x1, x2):
                col = G0
            else:
                # Distance from glowing filament center at (16.2, 16.0)
                dist = math.hypot(x - 16.2, y - 16.0)
                if dist < 1.1:
                    col = G6
                elif dist < 2.2:
                    col = G5
                elif dist < 3.3:
                    col = G4
                elif x + y <= 34:
                    col = G3
                elif x + y <= 36:
                    col = G2
                else:
                    col = G1
            c.px(x, y, col)

    # Crisp blown-glass top-left specular highlight and bottom-right rim refraction
    c.px(14, 14, G6)
    c.px(15, 14, G5)
    c.px(14, 15, G5)
    c.px(18, 20, G3)  # Reflected bounce light inside bottom-right glass rim

    return c.img


def draw_shell_book_cradle():
    c = Canvas(32, 32)

    INK0 = PAL["ink"][0]
    PAV0 = PAL["pavement"][0]

    # Carved walnut ramp (darkwood + warm wood)
    NW0 = PAL["darkwood"][0]
    NW1 = PAL["darkwood"][2]
    NW2 = PAL["darkwood"][4]
    NW3 = PAL["wood"][4]
    NW4 = PAL["wood"][5]
    NW5 = PAL["wood"][6]

    # Folio cream pages, crimson binding, gilding & rubrication
    P0, P1, P2, P3, P4, P5, P6 = PAL["cream"]
    R0, R1, R2, R3, R4, _ = PAL["red"]
    Y3, Y4 = PAL["yellow"][3], PAL["yellow"][4]
    BL2, BL3 = PAL["blue"][2], PAL["blue"][3]

    # 1. Soft opaque contact shadow under the four short legs
    c.hline(6, 25, 28, PAV0)
    c.hline(4, 27, 29, PAV0)
    c.hline(5, 26, 30, PAV0)
    c.hline(6, 10, 29, INK0)
    c.hline(21, 25, 29, INK0)
    c.hline(13, 18, 29, INK0)
    c.hline(6, 9, 30, INK0)
    c.hline(22, 25, 30, INK0)

    # 2. Short carved walnut legs (rear side feet + scrolled front paw feet)
    # Rear-left foot
    c.vline(3, 23, 25, NW0)
    c.hline(4, 5, 26, NW0)
    c.px(4, 24, NW4)
    c.px(4, 25, NW3)
    c.px(5, 24, NW2)
    c.px(5, 25, NW1)

    # Rear-right foot
    c.vline(28, 23, 25, NW0)
    c.hline(26, 27, 26, NW0)
    c.px(26, 24, NW2)
    c.px(26, 25, NW1)
    c.px(27, 24, NW2)
    c.px(27, 25, NW1)

    # Front-left short carved leg (x=6..10, y=25..29)
    c.vline(6, 25, 28, NW0)
    c.vline(10, 25, 28, NW0)
    c.hline(6, 9, 29, NW0)
    c.px(7, 26, NW5)
    c.px(8, 26, NW4)
    c.px(9, 26, NW2)
    c.px(7, 27, NW4)
    c.px(8, 27, NW3)
    c.px(9, 27, NW1)
    c.px(7, 28, NW5)
    c.px(8, 28, NW3)
    c.px(9, 28, NW2)

    # Front-right short carved leg (x=21..25, y=25..29)
    c.vline(21, 25, 28, NW0)
    c.vline(25, 25, 28, NW0)
    c.hline(22, 25, 29, NW0)
    c.px(22, 26, NW4)
    c.px(23, 26, NW3)
    c.px(24, 26, NW1)
    c.px(22, 27, NW3)
    c.px(23, 27, NW2)
    c.px(24, 27, NW1)
    c.px(22, 28, NW3)
    c.px(23, 28, NW4)
    c.px(24, 28, NW2)

    # 3. Tall scalloped upper half of carved walnut shell fanning out (7 radial lobes, x=3..28, y=1..14)
    top_y = {
        3: 9, 4: 7, 5: 6, 6: 7,
        7: 4, 8: 3, 9: 4, 10: 5,
        11: 2, 12: 2, 13: 3,
        14: 1, 15: 1, 16: 1, 17: 1,
        18: 3, 19: 2, 20: 2,
        21: 5, 22: 4, 23: 3, 24: 4,
        25: 7, 26: 6, 27: 7, 28: 9,
    }

    # Lobe index per column for radial rib & groove shading
    def get_lobe(x, y):
        # Radial angle converging toward shell hinge at (15.5, 16.0)
        dx = (x - 15.5) * (15.0 / max(4.0, 16.5 - y))
        if dx < -8.8:
            return -3, dx + 10.5
        if dx < -4.8:
            return -2, dx + 6.8
        if dx < -1.7:
            return -1, dx + 3.2
        if dx <= 1.7:
            return 0, dx
        if dx <= 4.8:
            return 1, dx - 3.2
        if dx <= 8.8:
            return 2, dx - 6.8
        return 3, dx - 10.5

    for x in range(3, 29):
        yt = top_y[x]
        c.px(x, yt, NW0)
        if x in (3, 28):
            c.vline(x, yt, 13, NW0)
            continue

        # Watertight vertical step outlines between scallop lobes
        if x > 3 and top_y[x - 1] > yt + 1:
            c.vline(x - 1, yt + 1, top_y[x - 1], NW0)
        if x < 28 and top_y[x + 1] > yt + 1:
            c.vline(x + 1, yt + 1, top_y[x + 1], NW0)

        for y in range(yt + 1, 14):
            # 2px upward-facing 3/4 top rim bevel on every scallop lobe
            if y <= yt + 2:
                col = NW5 if x <= 17 else NW4
            else:
                lobe_id, offset = get_lobe(x, y)
                # Radial flute groove lines between scallop ribs
                if x in (6, 25) and y <= 9:
                    col = NW1
                elif abs(offset) > 1.45:
                    col = NW1
                elif y >= 11:
                    col = NW1 if offset > 0 else NW2
                else:
                    if x <= 17:
                        col = NW4 if offset <= 0 else NW3
                    else:
                        col = NW3 if offset <= 0 else NW2
            c.px(x, y, col)

    # Clean dark outline notches at the 6 scallop valleys
    for vx in (6, 10, 13, 18, 21, 25):
        c.px(vx, top_y[vx], NW0)

    # 4. Lower half of carved walnut shell cradling the folio (x=1..30, y=13..26)
    # Left & right cupped side wings outside the book
    left_wing = {1: (16, 20), 2: (14, 22), 3: (13, 23), 4: (13, 24), 5: (13, 24)}
    for x, (y1, y2) in left_wing.items():
        for y in range(y1, y2 + 1):
            if x == 1 or y in (y1, y2):
                c.px(x, y, NW0)
            elif x in (2, 3):
                c.px(x, y, NW5 if y <= 18 else NW4)  # Upward-facing cupped side rim
            else:
                c.px(x, y, NW1 if y < 22 else NW3)   # Concave inner bowl shadow

    right_wing = {30: (16, 20), 29: (14, 22), 28: (13, 23), 27: (13, 24), 26: (13, 24)}
    for x, (y1, y2) in right_wing.items():
        for y in range(y1, y2 + 1):
            if x == 30 or y in (y1, y2):
                c.px(x, y, NW0)
            elif x in (28, 29):
                c.px(x, y, NW4 if y <= 18 else NW3)
            else:
                c.px(x, y, NW1 if y < 22 else NW2)

    # Front scalloped rim (top lip y=22..23) and carved fluted front face (y=23..26)
    front_bot = {}
    for x in range(4, 28):
        if x in (4, 27):
            front_bot[x] = 24
        elif x in (5, 6, 7, 12, 19, 24, 25, 26):
            front_bot[x] = 25  # Scallop indentations along front lip
        else:
            front_bot[x] = 26  # Scallop lobes curving down in front

    for x in range(4, 28):
        yb = front_bot[x]
        c.px(x, yb, NW0)
        # Upward-facing scalloped front lip right in front of the folio
        lip_y = 22 if 6 <= x <= 25 else 21
        c.px(x, lip_y, NW5 if x <= 16 else NW4)
        if lip_y + 1 < yb:
            c.px(x, lip_y + 1, NW4 if x <= 15 else NW3)
        # Carved vertical fluted front face of lower shell
        for y in range(lip_y + 2, yb):
            if x in (8, 12, 19, 23):
                c.px(x, y, NW1)  # Radial carved flute groove on front face
            elif x <= 16:
                c.px(x, y, NW3 if y < yb - 1 else NW2)
            else:
                c.px(x, y, NW2 if y < yb - 1 else NW1)

    # 5. Open folio resting in the lower walnut shell (x=4..27, y=9..22)
    # Crimson leather folio boards & gilded corner bosses peeking under pages
    c.vline(4, 13, 20, R0)
    c.vline(5, 12, 20, R2)
    c.px(5, 20, Y4)  # Left brass corner boss

    c.vline(27, 13, 20, R0)
    c.vline(26, 12, 20, R1)
    c.px(26, 20, Y3)  # Right brass corner boss

    c.hline(5, 15, 22, R1)
    c.hline(16, 26, 22, R0)

    # Double-arched cream page spread in 3/4 top-down perspective (x=6..25, y=9..21)
    page_top = {
        6: 11, 7: 11,
        8: 10, 9: 10, 10: 10, 11: 10, 12: 10, 13: 10,
        14: 11, 15: 11, 16: 11, 17: 11,
        18: 10, 19: 10, 20: 10, 21: 10, 22: 10, 23: 10,
        24: 11, 25: 11,
    }
    page_front_crease = {
        6: 19, 7: 19,
        8: 18, 9: 18, 10: 18, 11: 18, 12: 18, 13: 18,
        14: 19, 15: 19, 16: 19, 17: 19,
        18: 18, 19: 18, 20: 18, 21: 18, 22: 18, 23: 18,
        24: 19, 25: 19,
    }

    for x in range(6, 26):
        yt = page_top[x]
        yf = page_front_crease[x]
        c.px(x, yt - 1, P0)  # Top outline of open cream pages against dark walnut

        # Top surface of left and right arched cream pages
        for y in range(yt, yf + 1):
            if x == 6:
                col = P4
            elif 7 <= x <= 11:
                col = P6 if y <= 14 else P5
            elif 12 <= x <= 13:
                col = P5
            elif x == 14:
                col = P4
            elif x == 15:
                col = P3 if y <= 15 else P2
            elif x == 16:
                col = P1 if y <= 15 else P2  # Central spine gutter shadow
            elif x == 17:
                col = P3
            elif 18 <= x <= 21:
                col = P6 if y <= 13 else P5
            elif 22 <= x <= 23:
                col = P5 if y <= 14 else P4
            else:
                col = P4 if y <= 15 else P3
            c.px(x, y, col)

        # Thick layered page-block front face (y = yf+1 .. 21)
        for y in range(yf + 1, 22):
            if x in (15, 16):
                col = P1
            elif x < 15:
                col = P3 if y == yf + 1 else (P4 if y == 20 else P2)
            else:
                col = P2 if y == yf + 1 else (P3 if y == 20 else P1)
            c.px(x, y, col)

    # Illuminated rubric drop-cap & crisp text lines on left page
    c.px(7, 12, R3)
    c.px(8, 12, Y4)
    c.px(7, 13, R2)
    c.px(8, 13, R3)

    c.px(10, 12, P2)
    c.px(11, 12, P1)
    c.px(13, 12, P2)

    c.px(10, 14, P1)
    c.px(11, 14, P2)
    c.px(12, 14, P1)
    c.px(13, 14, P2)

    c.px(7, 16, P2)
    c.px(8, 16, P1)
    c.px(10, 16, P2)
    c.px(11, 16, P1)
    c.px(13, 16, P2)

    c.px(8, 17, P2)
    c.px(12, 17, P2)

    # Crisp text lines & small blue/gold miniature diagram on right page
    c.px(18, 12, P2)
    c.px(19, 12, P1)
    c.px(21, 12, P2)
    c.px(22, 12, P1)
    c.px(23, 12, P2)

    c.px(18, 14, P1)
    c.px(19, 14, P2)
    c.px(20, 14, P2)
    c.px(22, 14, P1)
    c.px(23, 14, P2)

    c.px(19, 16, BL3)
    c.px(20, 16, Y4)
    c.px(21, 16, BL2)
    c.px(22, 16, P2)
    c.px(19, 17, BL2)
    c.px(20, 17, BL3)
    c.px(21, 17, R3)
    c.px(22, 17, P2)

    # Red silk bookmark ribbon draping from gutter over front walnut shell lip
    c.px(15, 20, R3)
    c.px(15, 21, R4)
    c.px(14, 22, R4)
    c.px(15, 22, R3)
    c.px(14, 23, R3)
    c.px(15, 23, R2)
    c.px(14, 24, R4)
    c.px(15, 24, R1)

    return c.img


def validate_sprite(sprite_id, img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in palette"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-bookbinder-apron-screen", (32, 48), draw_bookbinder_apron_screen()),
        ("fa-library-scroll-arm-lamp", (32, 48), draw_scroll_arm_lamp()),
        ("fa-library-shell-book-cradle", (32, 32), draw_shell_book_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(sprite_id, img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()