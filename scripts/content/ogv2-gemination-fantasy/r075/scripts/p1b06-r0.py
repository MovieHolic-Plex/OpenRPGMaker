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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMPS = {k: [hex_to_rgb(c) for c in v] for k, v in PALETTE_HEX.items()}
ALLOWED_RGB = {rgb for shades in RAMPS.values() for rgb in shades}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.pix = self.img.load()

    def c(self, ramp, idx):
        r, g, b = RAMPS[ramp][idx]
        return (r, g, b, 255)

    def px(self, x, y, ramp, idx):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = self.c(ramp, idx)

    def hline(self, x0, x1, y, ramp, idx):
        if 0 <= y < self.h:
            xa = max(0, min(x0, x1))
            xb = min(self.w - 1, max(x0, x1))
            col = self.c(ramp, idx)
            for x in range(xa, xb + 1):
                self.pix[x, y] = col

    def vline(self, x, y0, y1, ramp, idx):
        if 0 <= x < self.w:
            ya = max(0, min(y0, y1))
            yb = min(self.h - 1, max(y0, y1))
            col = self.c(ramp, idx)
            for y in range(ya, yb + 1):
                self.pix[x, y] = col

    def rect(self, x0, y0, x1, y1, ramp, idx):
        self.draw.rectangle([x0, y0, x1, y1], fill=self.c(ramp, idx))

    def poly(self, pts, ramp, idx):
        self.draw.polygon(pts, fill=self.c(ramp, idx))


def draw_cave_supply_pannier():
    cv = SpriteCanvas(32, 32)

    # 1. Soft opaque contact shadows under bags and central slate wedge
    cv.hline(3, 12, 26, "ink", 0)
    cv.hline(4, 11, 27, "ink", 1)
    cv.hline(11, 20, 27, "ink", 0)
    cv.hline(12, 19, 28, "ink", 0)
    cv.px(11, 28, "ink", 1)
    cv.px(20, 28, "ink", 1)
    cv.hline(19, 28, 26, "ink", 0)
    cv.hline(20, 28, 27, "ink", 1)
    cv.px(29, 25, "ink", 1)

    # 2. Central low wedge of slate (kawara ramp) running y=4..27
    slate_spans = {
        4: (14, 17),
        5: (13, 18),
        6: (12, 19),
        7: (12, 19),
        8: (12, 19),
        9: (12, 19),
        10: (11, 20),
        11: (11, 20),
        12: (11, 20),
        13: (11, 20),
        14: (11, 20),
        15: (11, 20),
        16: (11, 20),
        17: (11, 20),
        18: (11, 20),
        19: (11, 20),
        20: (10, 21),
        21: (10, 21),
        22: (10, 21),
        23: (10, 21),
        24: (10, 21),
        25: (11, 20),
        26: (12, 19),
        27: (13, 18),
    }
    for y, (x0, x1) in slate_spans.items():
        for x in range(x0, x1 + 1):
            if y == 4 or y == 27 or x == x0 or x == x1:
                cv.px(x, y, "kawara", 0)
            else:
                # Pitched slate ridge centered around x=15
                if x < 15:
                    shade = 5 if y < 20 else 4
                    if x == 14 and y < 22:
                        shade = 6
                elif x == 15:
                    shade = 6 if y < 21 else 5
                    if y in (5, 6, 11, 12, 20):
                        shade = 7
                else:
                    shade = 3 if x <= 17 else 2
                    if y >= 22:
                        shade = max(1, shade - 1)
                cv.px(x, y, "kawara", shade)

    # Layered slate cleavage steps and cracks
    cv.hline(13, 15, 7, "kawara", 4)
    cv.hline(16, 18, 7, "kawara", 1)
    cv.hline(13, 15, 13, "kawara", 3)
    cv.hline(16, 18, 13, "kawara", 1)
    cv.hline(12, 15, 20, "kawara", 6)
    cv.hline(16, 19, 20, "kawara", 3)
    cv.hline(12, 19, 21, "kawara", 1)
    cv.hline(12, 15, 23, "kawara", 5)
    cv.hline(16, 19, 23, "kawara", 2)
    cv.hline(12, 19, 24, "kawara", 1)
    cv.px(11, 26, "kawara", 0)
    cv.px(20, 26, "kawara", 0)
    cv.px(12, 27, "kawara", 0)
    cv.px(19, 27, "kawara", 0)

    # 3. Leather harness straps bridging over the slate wedge (y=8..10 and y=15..17)
    for sy in (9, 16):
        # Drop shadow on slate under strap
        cv.hline(12, 19, sy + 2, "kawara", 1)
        for x in range(11, 21):
            arch = -1 if 14 <= x <= 17 else 0
            cv.px(x, sy - 1 + arch, "wood", 0)
            strap_shade = 5 if x in (14, 15) else (4 if x < 16 else 2)
            cv.px(x, sy + arch, "wood", strap_shade)
            cv.px(x, sy + 1 + arch, "wood", 0)
        # Steel D-ring connectors at strap ends
        cv.px(12, sy, "steel", 5)
        cv.px(19, sy, "steel", 4)

    # Contact shadow of bags against slate slopes
    cv.vline(13, 10, 24, "kawara", 1)
    cv.vline(18, 10, 24, "kawara", 1)

    # 4. Left Square Ochre Pannier (Closed Flap, x=2..12, y=8..25)
    cv.hline(3, 11, 8, "yellow", 0)
    cv.hline(3, 11, 25, "yellow", 0)
    cv.vline(2, 9, 24, "yellow", 0)
    cv.vline(12, 9, 24, "yellow", 0)

    # Top plane of closed flap (y=9..13, ~30% of pannier height)
    for y in range(9, 14):
        for x in range(3, 12):
            if y == 9 and x <= 8:
                s = 5 if x <= 5 else 4
            elif x >= 10:
                s = 3
            else:
                s = 4
            cv.px(x, y, "yellow", s)
    # Front fold crest of flap (y=14)
    cv.hline(3, 9, 14, "yellow", 5)
    cv.hline(10, 11, 14, "yellow", 4)

    # Flap front vertical overhang (y=15..17) + flap bottom outline (y=18)
    for y in range(15, 18):
        for x in range(3, 12):
            s = 4 if (x == 3 and y == 15) else (3 if x <= 9 else 2)
            cv.px(x, y, "yellow", s)
    cv.px(5, 16, "yellow", 2)  # subtle canvas weave detail
    cv.hline(3, 11, 18, "yellow", 0)
    cv.px(3, 17, "yellow", 2)
    cv.px(11, 17, "yellow", 1)

    # Lower square pannier body below flap (y=19..24)
    cv.hline(3, 11, 19, "yellow", 1)  # cast shadow under flap
    for y in range(20, 25):
        for x in range(3, 12):
            if y == 24 or x >= 10:
                s = 1
            elif x <= 4:
                s = 3
            else:
                s = 2 if (x + y) % 5 == 0 else 3
            cv.px(x, y, "yellow", s)
    # Side gusset seam on right edge of left bag
    cv.vline(10, 19, 24, "yellow", 1)

    # Vertical leather buckle strap on left pannier (x=6..8, y=11..22)
    cv.vline(6, 11, 22, "wood", 0)
    cv.vline(8, 11, 22, "wood", 0)
    cv.hline(6, 8, 11, "wood", 0)
    cv.hline(6, 8, 22, "wood", 0)
    for y in range(12, 22):
        cv.px(7, y, "wood", 4 if y <= 15 else 3)
    # Steel buckle at y=17..19
    cv.rect(6, 17, 8, 19, "steel", 1)
    cv.px(6, 17, "steel", 6)
    cv.px(7, 17, "steel", 5)
    cv.px(8, 17, "steel", 4)
    cv.px(6, 18, "steel", 5)
    cv.px(7, 18, "wood", 2)
    cv.px(8, 18, "steel", 3)
    cv.hline(6, 8, 19, "steel", 4)

    # 5. Right Square Ochre Pannier (Flap thrown back + Rolled blue blanket)
    # Thrown-back flap behind the open top (x=19..28, y=4..9)
    cv.hline(21, 27, 4, "yellow", 0)
    cv.px(20, 5, "yellow", 0)
    cv.px(28, 5, "yellow", 0)
    cv.vline(19, 6, 9, "yellow", 0)
    cv.vline(29, 6, 9, "yellow", 0)
    cv.hline(21, 27, 5, "yellow", 4)
    cv.px(21, 5, "yellow", 5)
    for y in range(6, 9):
        for x in range(20, 29):
            s = 3 if x <= 25 else 2
            if y == 6 and x <= 24:
                s = 4
            cv.px(x, y, "yellow", s)
    # Flipped-up leather strap tip on the thrown-back flap (x=24..25, y=2..6)
    cv.rect(24, 3, 25, 6, "wood", 0)
    cv.px(24, 3, "steel", 6)
    cv.px(25, 3, "steel", 4)
    cv.px(24, 4, "wood", 4)
    cv.px(25, 4, "wood", 2)
    cv.px(24, 5, "wood", 3)
    cv.px(25, 5, "wood", 1)

    # Tightly rolled blue blanket nestled in open mouth (x=19..29, y=8..15)
    cv.hline(20, 28, 8, "blue", 0)
    cv.vline(19, 9, 14, "blue", 0)
    cv.vline(29, 9, 14, "blue", 0)
    cv.hline(20, 28, 15, "blue", 0)

    # Horizontal blue wool roll barrel (x=20..24, y=9..14)
    for x in range(20, 25):
        cv.px(x, 9, "blue", 5 if x <= 22 else 4)
        cv.px(x, 10, "blue", 4)
        cv.px(x, 11, "blue", 3)
        cv.px(x, 12, "blue", 3 if x <= 21 else 2)
        cv.px(x, 13, "blue", 2)
        cv.px(x, 14, "blue", 1)

    # Spiral end face of the tightly rolled blue blanket (x=25..28, y=9..14)
    cv.vline(25, 9, 14, "blue", 1)
    spiral_rows = [
        # x = 25, 26, 27, 28
        [2, 4, 4, 3],  # y=9
        [3, 1, 1, 4],  # y=10
        [4, 1, 4, 3],  # y=11
        [3, 1, 0, 3],  # y=12
        [2, 2, 1, 2],  # y=13
        [1, 2, 2, 1],  # y=14
    ]
    for dy, row in enumerate(spiral_rows):
        for dx, s in enumerate(row):
            cv.px(25 + dx, 9 + dy, "blue", s)

    # Leather cinch cord tying the rolled blanket at x=22
    cv.px(22, 8, "wood", 0)
    cv.px(22, 9, "wood", 5)
    cv.px(22, 10, "wood", 4)
    cv.px(22, 11, "wood", 3)
    cv.px(22, 12, "wood", 3)
    cv.px(22, 13, "wood", 2)
    cv.px(22, 14, "wood", 1)

    # Open right square pannier front body (x=19..29, y=15..25)
    cv.vline(19, 15, 24, "yellow", 0)
    cv.vline(29, 15, 24, "yellow", 0)
    cv.hline(20, 28, 25, "yellow", 0)
    # Lit upper front rim lip of open bag mouth (y=15)
    cv.hline(20, 26, 15, "yellow", 4)
    cv.px(20, 15, "yellow", 5)
    cv.hline(27, 28, 15, "yellow", 3)

    for y in range(16, 25):
        for x in range(20, 29):
            if y == 24 or x >= 27:
                s = 1
            elif x == 20:
                s = 4 if y <= 19 else 3
            elif x <= 25:
                s = 3 if (x + y) % 6 != 0 else 2
            else:
                s = 2
            cv.px(x, y, "yellow", s)

    # Unfastened lower leather latch receiver on front face (x=23..25, y=18..22)
    cv.rect(23, 18, 25, 22, "wood", 0)
    cv.px(24, 18, "steel", 5)
    cv.px(23, 19, "steel", 6)
    cv.px(24, 19, "wood", 1)
    cv.px(25, 19, "steel", 3)
    cv.px(24, 20, "wood", 3)
    cv.px(24, 21, "wood", 2)

    return cv.img


def draw_giants_upturned_buckle_bed():
    cv = SpriteCanvas(48, 32)

    # 1. Grounded opaque contact shadow beneath giant buckle and folded belt loop
    cv.hline(4, 44, 28, "ink", 0)
    cv.hline(7, 43, 29, "ink", 1)
    cv.hline(12, 40, 29, "ink", 0)
    cv.hline(3, 12, 26, "ink", 0)
    cv.hline(4, 13, 27, "ink", 0)
    cv.px(45, 27, "ink", 1)

    # 2. Giant Rectangular Brass Buckle Frame (x=6..45, y=6..27)
    # Outer brass frame footprint with chamfered heavy corners
    for y in range(6, 28):
        x0, x1 = 6, 45
        if y in (6, 27):
            x0, x1 = 8, 43
        elif y in (7, 26):
            x0, x1 = 7, 44
        for x in range(x0, x1 + 1):
            is_border = (
                y in (6, 27)
                or x in (x0, x1)
                or (y in (7, 26) and x in (7, 8, 43, 44))
            )
            if is_border:
                cv.px(x, y, "yellow", 0)
            else:
                # Top surface vs chunky 3D front face (y=23..26)
                if y <= 21:
                    # Top plane of giant forged brass bars
                    if y == 7 and x <= 38:
                        s = 5 if x <= 26 else 4
                    elif x >= 43:
                        s = 2
                    elif x >= 40:
                        s = 3 if y > 10 else 4
                    else:
                        s = 4 if x <= 32 else 3
                    cv.px(x, y, "yellow", s)
                elif y == 22:
                    # Front gleaming brass bevel crest
                    s = 5 if x <= 30 else (4 if x <= 41 else 3)
                    cv.px(x, y, "yellow", s)
                else:
                    # Thick 3D vertical front face of giant brass buckle (y=23..26)
                    if y == 26:
                        s = 1
                    elif x >= 41:
                        s = 1 if y >= 25 else 2
                    else:
                        # Diagonal metallic sheen reflections across front brass beam
                        diag = x + y * 2
                        if 66 <= diag <= 71 or 82 <= diag <= 85:
                            s = 4 if y <= 24 else 3
                        elif 72 <= diag <= 75:
                            s = 3
                        else:
                            s = 2 if y == 25 else 3
                    cv.px(x, y, "yellow", s)

    # Inner hollow cutout of buckle housing the rear inner brass drop wall & sleeping pad
    cv.hline(12, 39, 9, "yellow", 0)
    cv.vline(39, 10, 20, "yellow", 0)
    cv.hline(12, 39, 20, "yellow", 0)
    # Inner vertical wall of rear brass bar (y=10..11) for recessed depth
    cv.hline(12, 38, 10, "yellow", 2)
    cv.hline(30, 38, 10, "yellow", 1)

    # Brass hardware details: prong rest groove on right bar & giant corner rivets
    # Recessed roller/prong notch at x=40..44, y=13..15
    cv.hline(40, 44, 13, "yellow", 1)
    cv.hline(40, 44, 14, "yellow", 2)
    cv.hline(40, 43, 15, "yellow", 5)
    # Heavy forged brass rivets on right corners and front beam
    for rx, ry in ((42, 9), (42, 19), (9, 24), (26, 24), (41, 24)):
        cv.px(rx, ry, "yellow", 5)
        cv.px(rx + 1, ry, "yellow", 3)
        cv.px(rx, ry + 1, "yellow", 1)
        cv.px(rx + 1, ry + 1, "yellow", 0)

    # 3. Brown Leather Sleeping Pad inside the buckle frame (x=13..38, y=10..19)
    for y in range(10, 20):
        for x in range(13, 39):
            if y == 10:
                # Plump rounded upper edge of leather sleeping pad catching top-left light
                s = 6 if 18 <= x <= 28 else (5 if x <= 35 else 4)
            elif y == 19 or x == 38:
                # Tucked lower/right shadow edge against brass frame
                s = 1 if (y == 19 and x >= 32) else 2
            elif y == 18:
                s = 3 if x <= 30 else 2
            else:
                # Soft contoured saddle-brown leather pad surface
                if x <= 23 and y <= 14:
                    s = 5
                elif x <= 33 and y <= 16:
                    s = 4
                else:
                    s = 3
            cv.px(x, y, "cha", s)

    # Stitched leather perimeter & quilted bolster creases on the sleeping pad
    for x in range(18, 37, 2):
        cv.px(x, 11, "cha", 3)
        cv.px(x, 18, "cha", 1)
    for y in range(12, 18):
        # Two quilted tufting seams at x=25 and x=32
        cv.px(24, y, "cha", 5 if y <= 15 else 4)
        cv.px(25, y, "cha", 2)
        cv.px(31, y, "cha", 4 if y <= 15 else 3)
        cv.px(32, y, "cha", 2)
    # Subtle worn leather grain highlights
    cv.px(20, 13, "cha", 6)
    cv.px(21, 13, "cha", 6)
    cv.px(28, 13, "cha", 5)

    # Cast shadow from the raised folded belt pillow onto the sleeping pad & brass frame
    for y in range(10, 20):
        cv.px(18, y, "cha", 1)
        cv.px(19, y, "cha", 2)
    cv.px(17, 19, "cha", 1)
    cv.hline(12, 17, 21, "yellow", 2)
    cv.hline(12, 16, 22, "yellow", 2)

    # 4. Broad Folded Belt End Serving as a Raised Pillow (x=2..17, y=4..25)
    # Drawn with wood ramp (sturdy harness belt leather) wrapping the left brass bar
    # Top plane of raised folded belt pillow (y=4..16, x=2..17)
    pillow_top_spans = {
        4: (4, 13),
        5: (3, 15),
        6: (2, 16),
        7: (2, 17),
        8: (2, 17),
        9: (2, 17),
        10: (2, 17),
        11: (2, 17),
        12: (2, 17),
        13: (2, 17),
        14: (2, 17),
        15: (2, 16),
        16: (3, 15),
    }
    for y, (x0, x1) in pillow_top_spans.items():
        for x in range(x0, x1 + 1):
            if y == 4 or x == x0 or x == x1 or (y == 5 and x >= 14) or (y == 16 and x >= 14):
                cv.px(x, y, "wood", 0)
            else:
                # High rounded bolster fold on left (x=3..8) sloping down to belt tip (x=14..16)
                if 4 <= x <= 7 and 5 <= y <= 12:
                    s = 6 if (x in (4, 5) and y <= 10) else 5
                elif x <= 11:
                    s = 5 if y <= 12 else 4
                elif x <= 14:
                    s = 4 if y <= 13 else 3
                else:
                    s = 3
                cv.px(x, y, "wood", s)

    # Saddle-stitched belt borders along top & bottom edges of the broad folded belt
    for x in range(4, 15, 2):
        cv.px(x, 6, "wood", 6)
        cv.px(x + 1, 6, "wood", 3)
        cv.px(x, 15, "wood", 5)
        cv.px(x + 1, 15, "wood", 2)

    # Classic giant belt punch-holes along the folded belt pillow centerline (y=10..11)
    for hx in (9, 13):
        cv.px(hx, 10, "wood", 0)
        cv.px(hx + 1, 10, "wood", 1)
        cv.px(hx, 11, "wood", 1)
        cv.px(hx + 1, 11, "wood", 6)

    # Brass buckle prong collar peeking through the belt hinge slot at left (x=2..5, y=10..12)
    cv.rect(2, 10, 4, 12, "yellow", 0)
    cv.px(3, 10, "yellow", 5)
    cv.px(4, 10, "yellow", 4)
    cv.px(3, 11, "yellow", 4)
    cv.px(4, 11, "yellow", 3)
    cv.px(3, 12, "yellow", 2)

    # Thick U-folded leather cross-section on the front face of the pillow (y=17..25)
    # Upper folded strap front edge (y=17..19, x=2..16)
    cv.px(2, 17, "wood", 0)
    cv.px(2, 18, "wood", 0)
    cv.hline(3, 14, 17, "wood", 3)
    cv.px(15, 17, "wood", 2)
    cv.px(16, 17, "wood", 0)
    cv.hline(3, 13, 18, "wood", 2)
    cv.px(14, 18, "wood", 1)
    cv.px(15, 18, "wood", 0)
    cv.hline(4, 14, 19, "wood", 0)

    # Left rounded U-bend loop & lower belt strap passing under the brass bar (x=2..11, y=19..25)
    u_fold_rows = {
        19: [(2, 0), (3, 3)],
        20: [(2, 0), (3, 3), (4, 1), (5, 0), (6, 0), (7, 0), (8, 0), (9, 0), (10, 0), (11, 0)],
        21: [(2, 0), (3, 2), (4, 1), (5, 0), (6, 0), (7, 0), (8, 1), (9, 1), (10, 1), (11, 0)],
        22: [(2, 0), (3, 2), (4, 2), (5, 1), (6, 1), (7, 1), (8, 2), (9, 2), (10, 1), (11, 0)],
        23: [(3, 0), (4, 2), (5, 2), (6, 2), (7, 2), (8, 2), (9, 1), (10, 1), (11, 0)],
        24: [(4, 0), (5, 1), (6, 1), (7, 1), (8, 1), (9, 1), (10, 1), (11, 0)],
        25: [(5, 0), (6, 0), (7, 0), (8, 0), (9, 0), (10, 0)],
    }
    for y, cols in u_fold_rows.items():
        for x, s in cols:
            cv.px(x, y, "wood", s)

    return cv.img


def draw_cave_drip_umbrella():
    cv = SpriteCanvas(32, 32)

    # 1. Soft opaque contact shadow beneath squat stone tub
    cv.hline(7, 24, 28, "ink", 0)
    cv.px(6, 28, "ink", 1)
    cv.px(25, 28, "ink", 1)
    cv.hline(9, 22, 29, "ink", 0)
    cv.px(8, 29, "ink", 1)
    cv.px(23, 29, "ink", 1)

    # 2. Squat Stone Tub (ibushi ramp, x=4..27, y=15..28)
    tub_spans = {
        15: (5, 26),
        16: (4, 27),
        17: (4, 27),
        18: (4, 27),
        19: (4, 27),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (5, 26),
        24: (5, 26),
        25: (5, 26),
        26: (6, 25),
        27: (8, 23),
        28: (10, 21),
    }
    tub_mask = set()
    for y, (x0, x1) in tub_spans.items():
        for x in range(x0, x1 + 1):
            tub_mask.add((x, y))

    for x, y in tub_mask:
        is_edge = any(
            (x + dx, y + dy) not in tub_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            cv.px(x, y, "ibushi", 0)
        else:
            # Cylindrical top-left lit stone shading
            if x <= 8:
                s = 6 if y in (19, 20) else 5
            elif x <= 14:
                s = 5 if y == 20 else 4
            elif x <= 19:
                s = 4 if y == 20 else 3
            elif x <= 23:
                s = 2
            else:
                s = 1
            if y >= 26:
                s = max(1, s - 1)
            cv.px(x, y, "ibushi", s)

    # Carved stone tub collar groove at y=21..22 and masonry block seams
    for x in range(6, 26):
        cv.px(x, 21, "ibushi", 2 if x <= 16 else 1)
        if x <= 15:
            cv.px(x, 22, "ibushi", 5 if x <= 9 else 4)
    # Chiseled vertical masonry block seams
    cv.vline(10, 22, 26, "ibushi", 1)
    cv.vline(11, 22, 25, "ibushi", 5)
    cv.vline(18, 22, 27, "ibushi", 1)
    cv.vline(22, 19, 21, "ibushi", 1)
    cv.px(14, 25, "ibushi", 2)
    cv.px(15, 25, "ibushi", 5)

    # 3. Upturned Ochre Oilskin Umbrella nestled in the stone tub
    # 8-ribbed scalloped canopy opening centered at (15.5, 12.4)
    cx, cy = 15.5, 12.4
    rx, ry = 13.4, 6.4
    umb_mask = set()
    rib_angles = [math.pi / 8.0 + k * (math.pi / 4.0) for k in range(8)]

    for y in range(5, 22):
        for x in range(1, 31):
            dx = (x - cx) / rx
            dy = (y - cy) / ry
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            # 8 scallops peaking at rib_angles
            wave = abs(math.cos(4.0 * (ang - math.pi / 8.0)))
            r_limit = 0.85 + 0.16 * (wave ** 1.4)
            # Slight bowl depth along front-lower oilskin skirt tucking into tub
            dx_b = (x - cx) / 11.4
            dy_b = (y - 14.0) / 5.6
            in_skirt = y >= 13 and y <= 19 and math.hypot(dx_b, dy_b) <= 0.96
            if r <= r_limit or in_skirt:
                umb_mask.add((x, y))

    # Contact shadow on stone tub rim directly beneath overhanging scalloped points
    for x, y in list(umb_mask):
        if (x, y + 1) in tub_mask and (x, y + 1) not in umb_mask and y >= 17:
            cv.px(x, y + 1, "ibushi", 1)

    for x, y in umb_mask:
        is_edge = any(
            (x + dx, y + dy) not in umb_mask
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            cv.px(x, y, "yellow", 0)
        else:
            dx = x - cx
            dy = y - cy
            ang = math.atan2(dy / ry, dx / rx)
            # Check proximity to one of the 8 radial umbrella ribs
            min_da = min(abs((ang - ra + math.pi) % (2 * math.pi) - math.pi) for ra in rib_angles)
            on_rib = min_da < 0.11

            if y < 12:
                # Inner rear concave wall of upturned oilskin canopy
                s = 4 if x <= 14 else (3 if x <= 21 else 2)
                if on_rib:
                    s = max(1, s - 1)
            else:
                # Front exterior oilskin scallops catching top-left cave light
                if x <= 10:
                    s = 4
                elif x <= 19:
                    s = 3
                elif x <= 24:
                    s = 2
                else:
                    s = 1
                if on_rib:
                    s = min(5, s + 1)
                if y <= 16 and x <= 8:
                    s = min(5, s + 1)
            cv.px(x, y, "yellow", s)

    # Crisp steel rib-tip beads at the 8 outer scalloped points
    for ra in rib_angles:
        tx = int(round(cx + rx * 0.99 * math.cos(ra)))
        ty = int(round(cy + ry * 0.99 * math.sin(ra)))
        cv.px(tx, ty, "steel", 1)
        ix = int(round(cx + rx * 0.84 * math.cos(ra)))
        iy = int(round(cy + ry * 0.84 * math.sin(ra)))
        if (ix, iy) in umb_mask:
            cv.px(ix, iy, "yellow", 5 if ix < 20 else 4)

    # 4. Pooled Cave Drip Water cupped inside the scalloped rim (glass ramp)
    w_cx, w_cy = 15.5, 13.0
    w_rx, w_ry = 10.2, 4.3
    water_mask = set()
    for y in range(8, 19):
        for x in range(4, 28):
            dx = (x - w_cx) / w_rx
            dy = (y - w_cy) / w_ry
            r = math.hypot(dx, dy)
            ang = math.atan2(dy, dx)
            wave = abs(math.cos(4.0 * (ang - math.pi / 8.0)))
            if r <= 0.86 + 0.10 * wave and (x, y) in umb_mask:
                # Keep at least 1px of ochre rim in front
                if (x, y + 1) in umb_mask and (x - 1, y) in umb_mask and (x + 1, y) in umb_mask:
                    water_mask.add((x, y))

    for x, y in water_mask:
        dx = (x - w_cx) / w_rx
        dy = (y - w_cy) / w_ry
        r = math.hypot(dx, dy)
        is_w_edge = any(
            (x + ndx, y + ndy) not in water_mask
            for ndx, ndy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_w_edge:
            # Wet meniscus edge: bright front-left rim, dark back-right shadow
            s = 5 if (y >= 14 and x <= 18) else (3 if x <= 14 else 1)
        else:
            # Deep center cone water grading to lighter shallow edge
            if r < 0.36:
                s = 1 if x >= 15 else 2
            elif r < 0.68:
                s = 3 if x <= 17 else 2
            else:
                s = 4 if x <= 16 else 3
        cv.px(x, y, "glass", s)

    # Concentric cave-drip ripple ring around the central handle + water glints
    for y in range(10, 17):
        for x in range(9, 23):
            if (x, y) in water_mask:
                rr = math.hypot((x - 15.5) / 5.2, (y - 13.0) / 2.2)
                if 0.82 <= rr <= 1.06 and (x + y) % 2 == 0:
                    cv.px(x, y, "glass", 6 if x <= 16 else 5)
    cv.px(8, 12, "glass", 6)
    cv.px(9, 12, "glass", 6)
    cv.px(10, 11, "glass", 5)

    # 5. Thick Central Wooden Handle & Metal Stretcher Spokes rising from the water
    # Submerged dark shaft base shadow at water center (y=13..14)
    cv.hline(14, 17, 14, "glass", 0)
    cv.px(13, 13, "glass", 5)
    cv.px(18, 13, "glass", 5)

    # Short metal umbrella stretcher spokes emerging from water to runner collar (y=11..13)
    cv.px(12, 13, "steel", 3)
    cv.px(13, 12, "steel", 5)
    cv.px(19, 13, "steel", 2)
    cv.px(18, 12, "steel", 4)

    # Thick vertical wooden central shaft (x=14..17, y=2..13)
    cv.vline(14, 2, 13, "wood", 0)
    cv.vline(17, 3, 13, "wood", 0)
    for y in range(2, 14):
        cv.px(15, y, "wood", 5 if y >= 4 else 6)
        cv.px(16, y, "wood", 3 if y >= 5 else 4)

    # Steel runner collar around thick shaft at y=11
    cv.px(14, 11, "steel", 0)
    cv.px(15, 11, "steel", 6)
    cv.px(16, 11, "steel", 4)
    cv.px(17, 11, "steel", 0)

    # Chunky curved J-crook handle at top (x=14..21, y=1..6)
    crook_pixels = [
        # Top outline y=1
        (15, 1, 0), (16, 1, 0), (17, 1, 0), (18, 1, 0), (19, 1, 0),
        # Upper arch y=2
        (14, 2, 0), (15, 2, 6), (16, 2, 6), (17, 2, 5), (18, 2, 5), (19, 2, 4), (20, 2, 0),
        # Curved bend y=3
        (14, 3, 0), (15, 3, 6), (16, 3, 4), (17, 3, 3), (18, 3, 4), (19, 3, 4), (20, 3, 2), (21, 3, 0),
        # Inner arch opening & hook descent y=4
        (14, 4, 0), (15, 4, 5), (16, 4, 3), (17, 4, 0), (18, 4, 0), (19, 4, 4), (20, 4, 2), (21, 4, 0),
        # Blunt curved hook end y=5
        (19, 5, 0), (20, 5, 3), (21, 5, 0),
        # Hook bottom cap y=6
        (19, 6, 0), (20, 6, 0),
    ]
    for x, y, s in crook_pixels:
        cv.px(x, y, "wood", s)

    return cv.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    pix = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-cave-supply-pannier", (32, 32), draw_cave_supply_pannier()),
        ("fa-giants-upturned-buckle-bed", (48, 32), draw_giants_upturned_buckle_bed()),
        ("fa-cave-drip-umbrella", (32, 32), draw_cave_drip_umbrella()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()