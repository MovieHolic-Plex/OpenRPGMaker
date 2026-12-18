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


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {
    (int(c.lstrip("#")[0:2], 16), int(c.lstrip("#")[2:4], 16), int(c.lstrip("#")[4:6], 16))
    for cols in PALETTE.values()
    for c in cols
}


class PixelCanvas:
    def __init__(self, width=32, height=32):
        self.width = width
        self.height = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def put(self, x, y, color):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.px[x, y] = color

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.put(x, y, color)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.put(x, y, color)

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def row_run(self, x_start, y, ramp, indices):
        for offset, idx in enumerate(indices):
            if idx is not None:
                self.put(x_start + offset, y, ramp[idx])


def draw_shoulder_yoke_seat():
    c = PixelCanvas(32, 32)
    fw = RAMPS["floorwood"]
    gr = RAMPS["green"]
    st = RAMPS["steel"]
    sh = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under legs and sagging cloth
    c.hline(6, 25, 26, sh[1])
    c.hline(5, 26, 27, sh[1])
    c.hline(5, 26, 28, sh[1])
    c.hline(5, 11, 29, sh[1])
    c.hline(20, 26, 29, sh[1])
    c.hline(6, 10, 30, sh[1])
    c.hline(21, 25, 30, sh[1])

    c.hline(7, 24, 27, sh[0])
    c.hline(6, 25, 28, sh[0])
    c.hline(6, 10, 29, sh[0])
    c.hline(21, 25, 29, sh[0])

    # 2. Squared wooden front legs beneath the sagging cloth (x=6..10 and x=21..25)
    for y in range(17, 28):
        # Left squared leg: 3/4 front face (x=7..8) + shaded right plane (x=9)
        c.put(6, y, fw[0])
        c.put(7, y, fw[3] if y <= 21 else fw[4])
        c.put(8, y, fw[2] if y <= 21 else fw[3])
        c.put(9, y, fw[1])
        c.put(10, y, fw[0])

        # Right squared leg: front face (x=22..23) + darker right plane (x=24)
        c.put(21, y, fw[0])
        c.put(22, y, fw[2] if y <= 21 else fw[3])
        c.put(23, y, fw[1] if y <= 21 else fw[2])
        c.put(24, y, fw[1])
        c.put(25, y, fw[0])

    # Wood grain highlights & bottom squared bevels on front legs
    c.put(7, 23, fw[5])
    c.put(7, 24, fw[5])
    c.put(8, 25, fw[4])
    c.put(22, 23, fw[4])
    c.put(22, 24, fw[4])
    c.hline(7, 8, 27, fw[2])
    c.hline(22, 23, 27, fw[1])
    c.hline(6, 10, 28, fw[0])
    c.hline(21, 25, 28, fw[0])

    # 3. Contoured honey-wood carrying yoke across the back (y=3..8)
    c.hline(8, 12, 3, fw[0])
    c.hline(19, 23, 3, fw[0])
    c.row_run(7, 4, fw, [0, 5, 5, 4, 4, 4, 0, 0, 0, 0, 0, 0, 4, 4, 4, 3, 3, 0])
    c.row_run(6, 5, fw, [0, 5, 5, 4, 4, 4, 3, 4, 4, 4, 3, 3, 3, 4, 3, 3, 3, 2, 2, 0])
    c.row_run(6, 6, fw, [0, 5, 4, 4, 3, 3, 2, 2, 2, 2, 2, 2, 2, 2, 3, 3, 3, 2, 1, 0])
    c.row_run(6, 7, fw, [0, 4, 3, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 3, 2, 0])
    c.row_run(6, 8, fw, [0, 4, 3])
    c.row_run(23, 8, fw, [3, 2, 0])

    # 4. Broad green canvas seat (3/4 top plane y=8..18 + sagging front skirt y=16..24)
    c.hline(9, 22, 8, gr[0])
    for y in range(9, 17):
        for x in range(8, 24):
            # Concave hammock/sling shading with top-left light
            dx = (x - 15.5) / 8.0
            dy = (y - 12.5) / 4.5
            bowl = 1.0 - min(1.0, math.hypot(dx * 0.9, (y - 14.2) / 3.5))
            light = -dx * 0.55 - dy * 0.35 - bowl * 0.65
            if light > 0.25:
                shade = 4
            elif light > -0.18:
                shade = 3
            elif light > -0.52:
                shade = 2
            else:
                shade = 1
            c.put(x, y, gr[shade])

    # Top-plane diagonal canvas tension creases & highlights
    c.hline(9, 14, 9, gr[4])
    c.hline(15, 22, 9, gr[3])
    for step in range(4):
        c.put(9 + step, 10 + step, gr[5] if step < 2 else gr[4])
        c.put(22 - step, 10 + step, gr[2])
    c.hline(14, 18, 15, gr[1])
    c.hline(13, 17, 14, gr[2])

    # Back canvas rivets attaching cloth to yoke
    for rx in (10, 15, 21):
        c.put(rx, 8, st[0])
        c.put(rx, 9, st[5])

    # Rolled front lip & sagging catenary cloth hanging down between the squared front legs
    sag_top = {
        8: 16, 9: 17, 10: 17, 11: 18, 12: 18, 13: 19, 14: 19, 15: 19,
        16: 19, 17: 19, 18: 19, 19: 18, 20: 18, 21: 17, 22: 17, 23: 16,
    }
    sag_bot = {
        8: 20, 9: 21, 10: 21, 11: 22, 12: 23, 13: 24, 14: 24, 15: 24,
        16: 24, 17: 24, 18: 24, 19: 23, 20: 22, 21: 21, 22: 21, 23: 20,
    }
    for x in range(8, 24):
        yt = sag_top[x]
        yb = sag_bot[x]
        # Lit rounded front fold of the sagging seat
        if x <= 12:
            lip = gr[5] if x in (10, 11) else gr[4]
        elif x <= 17:
            lip = gr[4]
        else:
            lip = gr[3]
        c.put(x, yt, lip)

        # Draped vertical front cloth with soft sagging folds
        for y in range(yt + 1, yb):
            if y == yb - 1:
                c.put(x, y, gr[1])
            elif x <= 13:
                c.put(x, y, gr[3] if y == yt + 1 else gr[2])
            elif x <= 18:
                c.put(x, y, gr[2] if y == yt + 1 else gr[1])
            else:
                c.put(x, y, gr[2] if (y == yt + 1 and x <= 20) else gr[1])
        c.put(x, yb, gr[0])

    # Crisp diagonal fold shadow & highlight on front cloth belly
    c.put(11, 19, gr[3])
    c.put(12, 20, gr[3])
    c.put(13, 21, gr[3])
    c.put(14, 21, gr[2])
    c.put(18, 20, gr[1])
    c.put(17, 21, gr[1])
    c.put(8, 17, gr[0])
    c.put(8, 18, gr[0])
    c.put(8, 19, gr[0])
    c.put(23, 17, gr[0])
    c.put(23, 18, gr[0])
    c.put(23, 19, gr[0])

    # 5. Yoke side arms curving forward & sweeping UPWARD into two upswept armrests
    # Side rails coming forward from back yoke
    for y in range(9, 13):
        c.row_run(6, y, fw, [0, 4, 3 if y < 11 else 2, 0])
        c.row_run(22, y, fw, [0, 3, 2 if y < 11 else 1, 0])

    # Green canvas side loops wrapping the yoke side rails
    c.row_run(7, 11, gr, [4, 3, 0])
    c.row_run(7, 12, gr, [3, 2, 0])
    c.row_run(22, 11, gr, [0, 3, 2])
    c.row_run(22, 12, gr, [0, 2, 1])

    # Left upswept armrest horn (x=1..9, curling upward at x=1..4, y=9..12)
    c.row_run(2, 9, fw, [0, 0])
    c.row_run(1, 10, fw, [0, 5, 5, 0])
    c.row_run(1, 11, fw, [0, 5, 4, 0])
    c.row_run(1, 12, fw, [0, 5, 3, 0])
    c.row_run(1, 13, fw, [0, 5, 4, 3, 0, 4, 3, 2, 0])
    c.row_run(1, 14, fw, [0, 4, 5, 4, 4, 4, 3, 2, 0])
    c.row_run(2, 15, fw, [0, 3, 4, 4, 3, 3, 2, 0])
    c.row_run(3, 16, fw, [0, 2, 2, 2, 2, 1, 0])
    c.row_run(4, 17, fw, [0, 0, 0, 3, 2, 1, 0])

    # Right upswept armrest horn (x=22..30, curling upward at x=27..30, y=9..12)
    c.row_run(28, 9, fw, [0, 0])
    c.row_run(27, 10, fw, [0, 4, 3, 0])
    c.row_run(27, 11, fw, [0, 4, 2, 0])
    c.row_run(27, 12, fw, [0, 3, 2, 0])
    c.row_run(22, 13, fw, [0, 3, 3, 2, 0, 4, 3, 2, 0])
    c.row_run(22, 14, fw, [0, 3, 3, 3, 4, 4, 3, 1, 0])
    c.row_run(22, 15, fw, [0, 3, 3, 3, 2, 2, 1, 0])
    c.row_run(22, 16, fw, [0, 2, 2, 1, 1, 1, 0])
    c.row_run(21, 17, fw, [0, 2, 2, 1, 0, 0, 0])

    # Metal pins at front armrest joints
    c.put(7, 14, st[5])
    c.put(24, 14, st[4])

    return c.img


def draw_tipped_apple_kettle():
    c = PixelCanvas(32, 32)
    cu = RAMPS["orange"]
    rd = RAMPS["red"]
    dw = RAMPS["darkwood"]
    fl = RAMPS["foliage"]
    sh = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the flat kettle base
    c.hline(7, 23, 27, sh[1])
    c.hline(6, 24, 28, sh[1])
    c.hline(6, 24, 29, sh[1])
    c.hline(8, 22, 30, sh[1])
    c.hline(8, 22, 28, sh[0])
    c.hline(8, 22, 29, sh[0])

    # 2. Broad copper loop handle to the right (x=22..30, y=12..24, clear inner hole x=25..26, y=15..21)
    c.hline(23, 27, 12, cu[0])
    c.row_run(22, 13, cu, [0, 5, 5, 4, 4, 3, 0, 0])
    c.row_run(22, 14, cu, [4, 3, 0, 0, 0, 4, 3, 2, 0])
    for y in range(15, 22):
        c.put(27, y, cu[0])
        if y <= 16:
            c.put(28, y, cu[4])
            c.put(29, y, cu[2])
        elif y <= 19:
            c.put(28, y, cu[3])
            c.put(29, y, cu[2])
        else:
            c.put(28, y, cu[2])
            c.put(29, y, cu[1])
        c.put(30, y, cu[0])
    c.row_run(23, 22, cu, [2, 0, 0, 0, 2, 2, 1, 0])
    c.row_run(22, 23, cu, [2, 2, 2, 2, 1, 1, 1, 0])
    c.hline(22, 28, 24, cu[0])

    # 3. Copper kettle body & stepped flat base (centered at x=15)
    body_spans = {
        9: (11, 19),
        10: (9, 21),
        11: (8, 22),
        12: (8, 22),
        13: (7, 23),
        14: (7, 23),
        15: (6, 24),
        16: (6, 24),
        17: (6, 24),
        18: (6, 24),
        19: (6, 24),
        20: (6, 24),
        21: (6, 24),
        22: (6, 24),
        23: (7, 23),
        24: (7, 23),
        25: (8, 22),
        26: (7, 23),
        27: (7, 23),
        28: (8, 22),
    }

    for y, (xl, xr) in body_spans.items():
        if y == 9 or y == 28:
            c.hline(xl, xr, y, cu[0])
            continue
        c.put(xl, y, cu[0])
        c.put(xr, y, cu[0])
        for x in range(xl + 1, xr):
            if y <= 15:
                # Upper 3/4 shoulder dome around mouth
                if x <= 12:
                    shade = 4
                elif x <= 17:
                    shade = 3
                elif x <= 20:
                    shade = 2
                else:
                    shade = 1
            elif y <= 24:
                # Rounded copper belly with cylindrical falloff + top-left light
                if x == xl + 1:
                    shade = 3 if y <= 21 else 2
                elif x <= 11:
                    shade = 4 if y <= 21 else 3
                elif x <= 16:
                    shade = 3 if y <= 22 else 2
                elif x <= 20:
                    shade = 2
                else:
                    shade = 1
            elif y == 25:
                # Recessed crease above flat base ring
                shade = 2 if x <= 11 else 1
            elif y == 26:
                # Stepped top ledge of flat base ring
                if x <= 12:
                    shade = 4
                elif x <= 17:
                    shade = 3
                elif x <= 21:
                    shade = 2
                else:
                    shade = 1
            else:
                # y == 27: flat base vertical rim
                if x <= 11:
                    shade = 3
                elif x <= 16:
                    shade = 2
                else:
                    shade = 1
            c.put(x, y, cu[shade])

    # Rolled shoulder band & hammered copper specular glints
    for x in range(7, 24):
        sy = 16 if (x <= 9 or x >= 21) else 17
        c.put(x, sy - 1, cu[2] if x <= 14 else cu[1])
        if x <= 13:
            c.put(x, sy, cu[5] if 9 <= x <= 11 else cu[4])
        elif x <= 19:
            c.put(x, sy, cu[3])
        else:
            c.put(x, sy, cu[2])

    # Specular copper gleam on upper-left cheek
    c.put(9, 14, cu[5])
    c.put(8, 15, cu[5])
    for gy in range(18, 22):
        c.put(9, gy, cu[5])
        c.put(10, gy, cu[5] if gy <= 19 else cu[4])
    c.put(11, 22, cu[4])

    # Handle rivet accents on right wall
    c.put(23, 14, cu[5])
    c.put(23, 23, cu[3])

    # 4. Blunt copper spout to the left (x=1..7, y=11..18)
    c.row_run(2, 11, cu, [0, 0, 0])
    c.row_run(1, 12, cu, [0, 5, 4, 3, 0])
    c.row_run(1, 13, cu, [0, 0, 5, 4, 4, 0])
    c.row_run(1, 14, cu, [0, 1, 4, 5, 4, 3, 4])
    c.row_run(2, 15, cu, [0, 3, 3, 4, 3, 3])
    c.row_run(3, 16, cu, [0, 2, 2, 3, 3])
    c.row_run(4, 17, cu, [0, 1, 2, 2])
    c.row_run(5, 18, cu, [0, 1])

    # 5. Lidless open mouth interior + two red apples poking out
    # Back rim & dark kettle mouth interior
    c.hline(10, 20, 10, cu[3])
    c.hline(11, 15, 10, cu[4])
    for y in range(11, 14):
        c.hline(10, 20, y, cu[0])
    c.hline(10, 12, 11, cu[1])

    # Apple 1 (left-back crimson apple, x=8..15, y=5..12)
    c.row_run(10, 5, rd, [0, 0, None, 0, 0])
    c.row_run(9, 6, rd, [0, 4, 3, 1, 3, 2, 0])
    c.row_run(8, 7, rd, [0, 4, 5, 4, 3, 3, 2, 0])
    c.row_run(8, 8, rd, [0, 3, 4, 4, 3, 2, 1, 0])
    c.row_run(8, 9, rd, [0, 3, 3, 3, 2, 2, 1, 0])
    c.row_run(9, 10, rd, [0, 2, 3, 2, 2, 1, 0])
    c.row_run(9, 11, rd, [2, 2, 2, 1, 1, 1])
    c.row_run(10, 12, rd, [2, 2, 1, 1, 1])

    # Apple 1 woody stem & tiny green leaf
    c.put(12, 5, dw[2])
    c.put(12, 4, dw[4])
    c.put(13, 3, dw[0])
    c.put(10, 3, fl[0])
    c.put(11, 3, fl[0])
    c.put(9, 4, fl[0])
    c.put(10, 4, fl[5])
    c.put(11, 4, fl[3])

    # Apple 2 (right-front crimson apple, x=14..21, y=6..13, distinct outline)
    c.row_run(15, 6, rd, [0, 0, None, None, 0, 0])
    c.row_run(14, 7, rd, [0, 4, 3, 1, 1, 3, 2, 0])
    c.row_run(14, 8, rd, [0, 4, 5, 4, 3, 3, 2, 0])
    c.row_run(14, 9, rd, [0, 3, 4, 4, 3, 2, 1, 0])
    c.row_run(14, 10, rd, [0, 3, 3, 3, 2, 2, 1, 0])
    c.row_run(14, 11, rd, [0, 2, 3, 2, 2, 1, 1, 0])
    c.row_run(15, 12, rd, [2, 2, 2, 1, 1, 1])
    c.row_run(15, 13, rd, [1, 1, 1, 1, 1])

    # Apple 2 woody stem angled right
    c.put(18, 7, dw[0])
    c.put(18, 6, dw[4])
    c.put(19, 5, dw[2])
    c.put(19, 4, dw[0])

    # Front rolled copper mouth lip overlapping the lower apples
    c.put(9, 11, cu[0])
    c.put(21, 11, cu[0])
    c.put(9, 12, cu[4])
    c.put(10, 12, cu[0])
    c.put(20, 12, cu[0])
    c.put(21, 12, cu[2])

    c.put(10, 13, cu[5])
    c.put(11, 13, cu[4])
    c.hline(12, 18, 13, cu[0])
    c.put(19, 13, cu[3])
    c.put(20, 13, cu[2])

    c.row_run(11, 14, cu, [4, 5, 5, 4, 4, 3, 3, 3, 2])
    c.row_run(12, 15, cu, [1, 1, 1, 1, 1, 1, 1])

    return c.img


def draw_forked_boot_bag():
    c = PixelCanvas(32, 32)
    oc = RAMPS["yellow"]
    lt = RAMPS["wood"]
    st = RAMPS["steel"]
    sh = RAMPS["asphalt"]

    # 1. Soft opaque contact shadow under the flat leather sole
    c.hline(5, 26, 27, sh[1])
    c.hline(4, 27, 28, sh[1])
    c.hline(4, 27, 29, sh[1])
    c.hline(6, 25, 30, sh[1])
    c.hline(6, 25, 28, sh[0])
    c.hline(6, 25, 29, sh[0])

    # 2. Projecting flat leather sole (x=4..27, y=25..28)
    c.put(4, 25, lt[0])
    c.put(5, 25, lt[5])
    c.put(26, 25, lt[3])
    c.put(27, 25, lt[0])

    c.put(4, 26, lt[0])
    c.put(27, 26, lt[0])
    for x in range(5, 27):
        if x % 2 == 0 and 6 <= x <= 24:
            c.put(x, 26, lt[6] if x <= 16 else lt[5])  # Welt stitching
        else:
            c.put(x, 26, lt[4] if x <= 12 else (lt[3] if x <= 19 else lt[2]))

    c.put(4, 27, lt[0])
    c.put(27, 27, lt[0])
    for x in range(5, 27):
        c.put(x, 27, lt[3] if x <= 10 else (lt[2] if x <= 19 else lt[1]))
    c.hline(5, 26, 28, lt[0])

    # 3. Stout ochre canvas carrier body & forked twin-opening top plane (x=5..26, y=10..25)
    c.hline(7, 14, 10, oc[0])
    c.hline(17, 24, 10, oc[0])
    c.row_run(6, 11, oc, [0, 4, 4, 4, 4, 4, 4, 4, 3, 0, 0, 3, 3, 3, 3, 3, 3, 3, 2, 0])

    for y in range(12, 26):
        c.put(5, y, oc[0])
        c.put(26, y, oc[0])
        for x in range(6, 26):
            if x == 6:
                shade = 4 if y <= 19 else 3
            elif x == 25:
                shade = 2 if y <= 15 else 1
            elif y <= 14:
                shade = 4 if x <= 14 else 3
            elif y <= 21:
                shade = 3 if x <= 15 else 2
            elif y == 22:
                # Cast shadow directly beneath the wide front flap
                shade = 1
            elif y <= 24:
                if x in (15, 16):
                    shade = 1  # Subtle center compartment seam on lower bag
                elif x <= 14:
                    shade = 3
                else:
                    shade = 2
            else:
                # y == 25: lower canvas tuck into leather sole
                shade = 2 if x <= 11 else 1
            c.put(x, y, oc[shade])

    # 4. Two tall leather boot shafts emerging from separate openings (y=2..12)
    # Left tall boot shaft (x=7..14) + outer pull-loop (x=5..6)
    c.hline(8, 13, 2, lt[0])
    c.row_run(6, 3, lt, [0, 0, 6, 0, 0, 0, 1, 4, 0])
    c.row_run(5, 4, lt, [0, 5, 0, 5, 0, 1, 1, 2, 3, 0])
    c.row_run(6, 5, lt, [0, 0, 5, 6, 5, 5, 4, 3, 0])
    for y in range(6, 13):
        if y == 10:
            # Supple leather ankle crease shadow
            c.row_run(7, y, lt, [0, 3, 5, 4, 3, 2, 1, 0])
        elif y == 11:
            # Crease highlight ridge
            c.row_run(7, y, lt, [0, 4, 6, 5, 4, 3, 1, 0])
        elif y == 12:
            c.row_run(7, y, lt, [0, 3, 4, 4, 3, 2, 1, 0])
        else:
            c.row_run(7, y, lt, [0, 4, 6, 5, 4, 3, 2 if y <= 7 else 1, 0])

    # Right tall boot shaft (x=17..24) + outer pull-loop (x=25..26)
    c.hline(18, 23, 2, lt[0])
    c.row_run(17, 3, lt, [0, 5, 0, 0, 0, 1, 3, 0, 0])
    c.row_run(17, 4, lt, [0, 5, 0, 1, 1, 2, 3, 0, 3, 0])
    c.row_run(17, 5, lt, [0, 5, 6, 5, 4, 3, 2, 0, 0])
    for y in range(6, 13):
        if y == 10:
            c.row_run(17, y, lt, [0, 3, 4, 3, 2, 1, 1, 0])
        elif y == 11:
            c.row_run(17, y, lt, [0, 4, 5, 4, 3, 2, 1, 0])
        elif y == 12:
            c.row_run(17, y, lt, [0, 3, 4, 3, 2, 1, 1, 0])
        else:
            c.row_run(17, y, lt, [0, 4, 5, 4, 3, 2, 1, 0])

    # 5. Piped ochre canvas collar rims framing the two separate openings (y=13..14)
    # Left collar front rim + central forked bridge valley + right collar front rim
    c.row_run(7, 13, oc, [4, 5, 5, 4, 4, 4, 3, 0, 2, 1, 0, 4, 4, 4, 3, 3, 2, 2])
    c.row_run(7, 14, oc, [2, 2, 2, 2, 2, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1, 1])

    # 6. One wide ochre canvas flap folded over the front (x=7..24, y=15..21)
    # Top rounded fold of the wide flap catching top-left light
    c.row_run(7, 15, oc, [0, 5, 5, 5, 5, 5, 4, 4, 4, 4, 4, 4, 4, 3, 3, 3, 3, 0])
    for y in range(16, 20):
        c.put(7, y, oc[0])
        c.put(24, y, oc[0])
        for x in range(8, 24):
            if y == 16:
                shade = 4 if x <= 16 else 3
            else:
                shade = 4 if x == 8 else (3 if x <= 16 else 2)
            c.put(x, y, oc[shade])

    # Subtle stitched hem accents near the bottom of the wide single flap
    for sx in (10, 12, 19, 21):
        c.put(sx, 19, oc[4] if sx < 15 else oc[3])

    # Rounded bottom corners & crisp lower outline of the wide front flap
    c.put(7, 20, oc[1])
    c.put(8, 20, oc[0])
    for x in range(9, 23):
        c.put(x, 20, oc[3] if x <= 15 else oc[2])
    c.put(23, 20, oc[0])
    c.put(24, 20, oc[1])
    c.hline(9, 22, 21, oc[0])

    # Central leather strap & steel buckle fastening the wide front flap
    c.row_run(15, 19, lt, [3, 2])
    c.row_run(15, 20, lt, [4, 3])
    c.put(14, 21, st[5])
    c.put(15, 21, st[6])
    c.put(16, 21, st[4])
    c.put(17, 21, st[2])
    c.put(14, 22, st[4])
    c.put(15, 22, lt[2])
    c.put(16, 22, st[0])
    c.put(17, 22, st[1])
    c.row_run(15, 23, lt, [3, 2])
    c.row_run(15, 24, lt, [0, 0])

    return c.img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA" or img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected 32x32 RGBA, got {img.size} {img.mode}")
    px = img.load()
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-shoulder-yoke-seat": draw_shoulder_yoke_seat(),
        "fa-tipped-apple-kettle": draw_tipped_apple_kettle(),
        "fa-forked-boot-bag": draw_forked_boot_bag(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()