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


ALLOWED_RGB = {
    (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16))
    for shades in PALETTE.values()
    for h in shades
}


class Canvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), hex_to_rgba(color))

    def hline(self, x1, x2, y, color):
        if x1 > x2:
            x1, x2 = x2, x1
        rgba = hex_to_rgba(color)
        for x in range(max(0, x1), min(self.w - 1, x2) + 1):
            if 0 <= y < self.h:
                self.img.putpixel((x, y), rgba)

    def vline(self, x, y1, y2, color):
        if y1 > y2:
            y1, y2 = y2, y1
        rgba = hex_to_rgba(color)
        for y in range(max(0, y1), min(self.h - 1, y2) + 1):
            if 0 <= x < self.w:
                self.img.putpixel((x, y), rgba)

    def rect(self, x1, y1, x2, y2, color):
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        self.draw.rectangle([x1, y1, x2, y2], fill=hex_to_rgba(color))

    def box(self, x1, y1, x2, y2, fill_color, outline_color):
        self.draw.rectangle(
            [x1, y1, x2, y2],
            fill=hex_to_rgba(fill_color),
            outline=hex_to_rgba(outline_color),
        )


def draw_mineral_splitter():
    c = Canvas(32, 32)

    # Ramps: ink shadow, ochre boulder (floorwood + yellow ochre accents), black iron wedge (kuro)
    S0, S1 = PALETTE["ink"][0], PALETTE["ink"][1]
    O0, O1, O2, O3, O4, O5 = PALETTE["floorwood"]
    Y1, Y2, Y3, Y4 = (
        PALETTE["yellow"][1],
        PALETTE["yellow"][2],
        PALETTE["yellow"][3],
        PALETTE["yellow"][4],
    )
    K0, K1, K2, K3, K4, K5, K6, _ = PALETTE["kuro"]

    # 1. Contact shadow under broad boulder
    c.hline(6, 25, 30, S0)
    c.hline(4, 27, 29, S0)
    c.hline(3, 28, 28, S1)

    # 2. Broad ochre boulder silhouette (x=2..29, y=9..28) with cleft crown and split base
    row_spans = {
        9: [(6, 12), (19, 24)],
        10: [(4, 13), (18, 27)],
        11: [(3, 28)],
        12: [(3, 28)],
        13: [(2, 29)],
        14: [(2, 29)],
        15: [(2, 29)],
        16: [(2, 29)],
        17: [(2, 29)],
        18: [(2, 29)],
        19: [(2, 29)],
        20: [(2, 29)],
        21: [(2, 29)],
        22: [(2, 29)],
        23: [(2, 29)],
        24: [(2, 29)],
        25: [(2, 29)],
        26: [(3, 28)],
        27: [(3, 13), (16, 28)],
        28: [(5, 13), (16, 26)],
    }

    # Fill outline first
    for y, spans in row_spans.items():
        for x1, x2 in spans:
            c.hline(x1, x2, y, O0)

    # Fill interior of boulder (respecting 1px material outline O0)
    # Top 3/4 crown plane (y=10..16, ~35% of boulder height)
    # Left crown plateau (lit from top-left)
    c.rect(5, 10, 12, 11, Y3)
    c.hline(6, 11, 10, O5)
    c.rect(4, 11, 12, 15, Y3)
    c.rect(4, 11, 9, 13, O5)
    c.px(5, 11, Y4)
    c.px(6, 11, Y4)
    c.hline(4, 11, 14, O4)
    # Bright 3/4 crown front lip on left lobe
    c.hline(3, 12, 15, O5)
    c.hline(4, 10, 15, Y4)
    c.hline(4, 11, 16, O4)

    # Right crown plateau (mid ochre + cast shadow from tall black wedge)
    c.rect(19, 10, 24, 11, O4)
    c.rect(19, 11, 27, 15, Y2)
    c.rect(21, 11, 25, 13, Y3)
    c.rect(25, 12, 27, 15, O2)
    # Wedge cast shadow falling across right-back crown
    c.rect(18, 11, 21, 14, O1)
    c.px(22, 13, O2)
    c.px(22, 14, O2)
    # 3/4 crown front lip on right lobe
    c.hline(18, 25, 15, Y3)
    c.hline(25, 27, 15, O3)
    c.hline(18, 24, 16, O4)
    c.hline(25, 28, 16, O2)

    # Central socket depression gripping the wedge
    c.rect(11, 12, 20, 15, O0)

    # Front face of boulder (y=16..27)
    # Left front mass: warm ochre planes stepping down
    c.rect(3, 17, 14, 21, O3)
    c.rect(4, 17, 11, 19, Y3)
    c.hline(4, 9, 17, O4)
    c.rect(3, 21, 13, 25, Y2)
    c.rect(4, 20, 10, 22, O3)
    # Mineral stratum shelf on left face
    c.hline(4, 10, 22, O1)
    c.hline(5, 10, 23, Y3)
    c.hline(4, 12, 25, O2)
    c.hline(4, 12, 26, O1)
    c.hline(5, 12, 27, O1)

    # Right front mass: shaded ochre planes
    c.rect(16, 17, 28, 21, O2)
    c.rect(17, 17, 23, 19, Y2)
    c.hline(18, 22, 17, O3)
    c.rect(25, 17, 28, 25, O1)
    c.rect(16, 21, 27, 26, O1)
    # Mineral facet on right face
    c.hline(18, 24, 21, O0)
    c.hline(18, 24, 22, O3)
    c.hline(18, 23, 23, O2)
    c.hline(17, 25, 27, O0)
    c.hline(17, 26, 26, O1)

    # Restore clean 1px boulder outer outline
    c.px(3, 15, O0)
    c.vline(2, 13, 25, O0)
    c.vline(29, 13, 25, O0)
    c.px(3, 26, O0)
    c.px(28, 26, O0)
    c.hline(5, 13, 28, O0)
    c.hline(16, 26, 28, O0)

    # 3. Deep zigzag fissure splitting down the front face (y=15..28)
    # Format: (y, core_x1, core_x2, right_highlight_color)
    fissure = [
        (15, 14, 16, Y4),
        (16, 14, 16, Y4),
        (17, 13, 15, Y4),
        (18, 12, 13, O5),
        (19, 13, 15, O5),
        (20, 15, 17, Y4),
        (21, 16, 17, O5),
        (22, 14, 16, O5),
        (23, 12, 14, O4),
        (24, 12, 13, Y3),
        (25, 13, 15, O4),
        (26, 14, 16, O3),
        (27, 14, 15, O3),
    ]
    for y, cx1, cx2, hl in fissure:
        c.px(cx1 - 1, y, O0)
        if cx1 - 2 >= 3:
            c.px(cx1 - 2, y, O1)
        c.hline(cx1, cx2, y, S0)
        c.px(cx2 + 1, y, hl)
        if y in (17, 20, 23):
            c.px(cx2 + 2, y, O4)

    # Micro stress-cracks branching off zigzag elbows
    c.px(10, 18, O0)
    c.px(9, 19, O1)
    c.px(19, 21, O0)
    c.px(20, 22, Y1)
    c.px(10, 24, O0)

    # 4. Oversized black splitting wedge (y=1..15) driven into crown
    # Battered square head above the crown (x=9..22, y=1..6)
    # Top outline with battered hammer dent at x=16
    c.hline(11, 15, 1, K0)
    c.hline(17, 20, 1, K0)
    c.px(16, 2, K0)

    # 3/4 square top plane of wedge head (y=2..4, x=10..21)
    c.vline(10, 2, 4, K0)
    c.vline(21, 2, 4, K0)
    c.rect(11, 2, 20, 4, K3)
    c.rect(16, 2, 20, 4, K2)
    # Hammer strike dents and bright battered steel burrs on top square face
    c.px(16, 2, K0)
    c.hline(14, 17, 3, K1)
    c.hline(11, 13, 2, K4)
    c.px(11, 3, K5)
    c.hline(11, 14, 4, K6)
    c.hline(15, 17, 4, K4)
    c.hline(18, 19, 4, K5)
    c.px(20, 4, K2)

    # Mushroomed / battered overhanging square head rim (y=4..6, x=9..22)
    c.px(9, 4, K0)
    c.px(9, 5, K0)
    c.px(10, 5, K5)
    c.px(9, 6, K0)
    c.px(22, 4, K0)
    c.px(22, 5, K0)
    c.px(21, 5, K1)

    c.rect(11, 5, 17, 6, K2)
    c.hline(11, 13, 5, K4)
    # Battered vertical hammer chip on front rim
    c.px(14, 5, K0)
    c.px(15, 5, K5)
    c.rect(18, 5, 20, 6, K1)
    c.px(10, 6, K0)
    c.px(21, 6, K0)
    # Under-head shadow line
    c.hline(10, 21, 7, K0)

    # Thick tapering black iron wedge shank driven deep into boulder cleft (y=7..15)
    # Rows y=7..9 (x=11..20)
    for y in range(7, 10):
        c.px(11, y, K0)
        c.px(12, y, K4 if y > 7 else K2)
        c.hline(13, 16, y, K2 if y > 7 else K1)
        c.px(17, y, K1)
        c.hline(18, 19, y, K1)
        c.px(20, y, K0)
    c.px(12, 8, K5)
    c.hline(13, 15, 9, K3)

    # Rows y=10..12 (x=12..19)
    for y in range(10, 13):
        c.px(12, y, K0)
        c.px(13, y, K4)
        c.hline(14, 16, y, K2)
        c.hline(17, 18, y, K1)
        c.px(19, y, K0)
    c.px(14, 10, K3)
    c.px(14, 11, K3)

    # Rows y=13..14 (x=13..18)
    for y in range(13, 15):
        c.px(13, y, K0)
        c.px(14, y, K3)
        c.hline(15, 16, y, K2)
        c.px(17, y, K1)
        c.px(18, y, K0)

    # Driven wedge bite at y=15
    c.px(14, 15, K0)
    c.px(15, 15, K2)
    c.px(16, 15, K1)
    c.px(17, 15, K0)

    # 5. Pinched ochre boulder jaws gripping the front sides of the wedge (overlapping lower wedge corners)
    # Left gripping stone lip
    c.px(11, 13, O5)
    c.px(12, 13, O0)
    c.px(11, 14, Y4)
    c.px(12, 14, O5)
    c.px(13, 14, O0)
    c.px(12, 15, O4)
    c.px(13, 15, O0)

    # Right gripping stone lip
    c.px(19, 13, O0)
    c.px(20, 13, O3)
    c.px(18, 14, O0)
    c.px(19, 14, Y3)
    c.px(20, 14, O3)
    c.px(18, 15, O0)
    c.px(19, 15, O4)

    return c.img


def draw_survey_level():
    c = Canvas(32, 32)

    # Ramps: ink shadow, yellow brass, blue+glass lens, green bubble level, aka red oak tripod, steel shoes
    S0 = PALETTE["ink"][0]
    B0, B1, B2, B3, B4, B5 = PALETTE["yellow"]
    L0, L1, L2, L3, L4, L5 = PALETTE["blue"]
    L6 = PALETTE["glass"][6]
    G0, _, G2, _, G4, G5 = PALETTE["green"]
    W0, W1, W2, W3, W4, W5, W6, _ = PALETTE["aka"]
    M0, M1, M2, M3, M4, M5, _ = PALETTE["steel"]

    # 1. Contact shadows under the three wide-planted tripod feet
    c.hline(2, 6, 30, S0)
    c.hline(1, 7, 29, S0)
    c.hline(25, 29, 30, S0)
    c.hline(24, 30, 29, S0)
    c.hline(14, 17, 28, S0)
    c.hline(13, 18, 27, S0)

    # 2. Three stout red oak legs planted wide below (y=17..29)
    # Center-back stout leg (x=13..18, y=17..27) - recessed in 3/4 depth
    for y in range(17, 25):
        c.px(13, y, W0)
        if y <= 19:
            c.hline(14, 17, y, W1)
        elif y == 22:
            # Brass clamp band
            c.px(13, y, B0)
            c.px(14, y, B3)
            c.hline(15, 16, y, B2)
            c.px(17, y, B1)
            c.px(18, y, B0)
            continue
        else:
            c.px(14, y, W3)
            c.hline(15, 16, y, W2)
            c.px(17, y, W1)
        c.px(18, y, W0)
    # Center leg stout iron-shod foot (y=25..27)
    c.hline(13, 18, 25, M0)
    c.px(14, 25, M4)
    c.hline(15, 16, 25, M2)
    c.px(17, 25, M1)
    c.px(13, 26, M0)
    c.px(14, 26, M3)
    c.hline(15, 16, 26, M2)
    c.px(17, 26, M1)
    c.px(18, 26, M0)
    c.hline(14, 17, 27, M0)

    # Front-left stout leg splaying wide (6px wide beam stepping outward)
    for y in range(17, 27):
        x0 = 7 - (y - 17) // 2
        if y in (22, 23):
            c.px(x0, y, B0)
            c.px(x0 + 1, y, B4)
            c.px(x0 + 2, y, B3)
            c.px(x0 + 3, y, B2)
            c.px(x0 + 4, y, B1)
            c.px(x0 + 5, y, B0)
        else:
            c.px(x0, y, W0)
            c.px(x0 + 1, y, W5 if y > 18 else W3)
            c.px(x0 + 2, y, W4 if y > 18 else W2)
            c.px(x0 + 3, y, W3 if y > 18 else W2)
            c.px(x0 + 4, y, W2 if y > 18 else W1)
            c.px(x0 + 5, y, W0)
    # Left leg planted steel shoe (x=2..7, y=27..29)
    c.px(2, 27, M0)
    c.px(3, 27, M5)
    c.px(4, 27, M3)
    c.px(5, 27, M2)
    c.px(6, 27, M1)
    c.px(7, 27, M0)
    c.px(2, 28, M0)
    c.px(3, 28, M4)
    c.px(4, 28, M3)
    c.px(5, 28, M2)
    c.px(6, 28, M1)
    c.px(7, 28, M0)
    c.hline(2, 6, 29, M0)

    # Front-right stout leg splaying wide (6px wide beam stepping outward)
    for y in range(17, 27):
        x0 = 19 + (y - 17) // 2
        if y in (22, 23):
            c.px(x0, y, B0)
            c.px(x0 + 1, y, B3)
            c.px(x0 + 2, y, B2)
            c.px(x0 + 3, y, B2)
            c.px(x0 + 4, y, B1)
            c.px(x0 + 5, y, B0)
        else:
            c.px(x0, y, W0)
            c.px(x0 + 1, y, W4 if y > 18 else W2)
            c.px(x0 + 2, y, W3 if y > 18 else W2)
            c.px(x0 + 3, y, W2 if y > 18 else W1)
            c.px(x0 + 4, y, W1)
            c.px(x0 + 5, y, W0)
    # Right leg planted steel shoe (x=24..29, y=27..29)
    c.px(24, 27, M0)
    c.px(25, 27, M4)
    c.px(26, 27, M2)
    c.px(27, 27, M2)
    c.px(28, 27, M1)
    c.px(29, 27, M0)
    c.px(24, 28, M0)
    c.px(25, 28, M3)
    c.px(26, 28, M2)
    c.px(27, 28, M1)
    c.px(28, 28, M1)
    c.px(29, 28, M0)
    c.hline(25, 29, 29, M0)

    # 3. Flat head of the red oak tripod (x=6..25, y=12..17) in strict 3/4 view
    # Top outline
    c.hline(8, 23, 12, W0)
    # Flat 3/4 top deck surface (y=13..14)
    c.px(7, 13, W0)
    c.hline(8, 12, 13, W5)
    c.hline(13, 19, 13, W2)  # shadow under brass mount
    c.hline(20, 23, 13, W4)
    c.px(24, 13, W0)

    c.px(6, 14, W0)
    c.hline(7, 11, 14, W5)
    c.hline(12, 19, 14, W4)
    c.hline(20, 24, 14, W3)
    c.px(25, 14, W0)

    # Crisp lit front bevel edge of flat oak tripod head (y=15)
    c.px(6, 15, W0)
    c.hline(7, 13, 15, W6)
    c.hline(14, 20, 15, W5)
    c.hline(21, 24, 15, W4)
    c.px(25, 15, W0)

    # Thick front vertical face of tripod head + brass leg-hinge brackets (y=16..17)
    c.px(6, 16, W0)
    c.hline(7, 12, 16, W3)
    c.hline(13, 18, 16, W2)
    c.hline(19, 24, 16, W1)
    c.px(25, 16, W0)
    c.hline(7, 24, 17, W0)

    # Brass corner/center hinge lugs on head rim
    for hx in (8, 15, 21):
        c.px(hx, 16, B4)
        c.px(hx + 1, 16, B2)
        c.px(hx, 17, B0)
        c.px(hx + 1, 17, B0)

    # 4. Brass leveling turntable & cradle mount sitting on flat oak head (x=11..20, y=10..14)
    c.hline(11, 20, 14, B0)
    c.px(11, 13, B0)
    c.hline(12, 14, 13, B4)
    c.hline(15, 17, 13, B3)
    c.hline(18, 19, 13, B1)
    c.px(20, 13, B0)
    # Leveling thumbscrews & center yoke
    c.px(12, 12, M4)
    c.px(19, 12, M3)
    c.rect(14, 10, 17, 12, B2)
    c.vline(13, 10, 12, B0)
    c.vline(18, 10, 12, B0)
    c.vline(14, 10, 12, B4)
    c.vline(17, 10, 12, B1)

    # 5. Stubby brass sighting tube spanning the flat tripod head (x=3..27, y=2..11)
    # Main stubby cylindrical brass barrel (x=11..25, y=3..9)
    c.hline(11, 24, 3, B0)
    c.hline(11, 24, 4, B4)
    c.hline(12, 21, 4, B5)  # top-left specular gleam along barrel top plane
    c.hline(11, 24, 5, B4)
    c.hline(18, 24, 5, B3)
    c.hline(11, 24, 6, B3)
    c.hline(11, 24, 7, B2)
    c.hline(11, 24, 8, B1)
    c.hline(11, 24, 9, B0)

    # Barrel reinforcement band & side focus wheel
    c.px(16, 4, B5)
    c.px(16, 5, B5)
    c.px(16, 6, B4)
    c.px(16, 7, B3)
    c.px(16, 8, B2)

    # Focus knob on front-right side of barrel
    c.rect(19, 6, 21, 8, B0)
    c.px(20, 6, B5)
    c.px(19, 7, B4)
    c.px(20, 7, B3)

    # Top spirit-level green bubble vial (x=13..19, y=1..3) confirming 3/4 top plane & survey function
    c.hline(14, 18, 1, B0)
    c.px(13, 2, B0)
    c.px(14, 2, B4)
    c.px(15, 2, G4)
    c.px(16, 2, G5)
    c.px(17, 2, G2)
    c.px(18, 2, B2)
    c.px(19, 2, B0)
    c.hline(14, 18, 3, G0)
    c.px(14, 3, B3)
    c.px(18, 3, B1)

    # Right eyepiece collar & sighting cup (x=24..27, y=3..9)
    c.hline(24, 25, 3, B0)
    c.hline(24, 25, 4, B5)
    c.hline(24, 25, 5, B4)
    c.hline(24, 25, 6, B3)
    c.hline(24, 25, 7, B2)
    c.hline(24, 25, 8, B1)
    c.hline(24, 25, 9, B0)

    c.px(26, 4, M0)
    c.hline(26, 27, 5, M0)
    c.px(26, 5, M4)
    c.px(26, 6, M2)
    c.px(27, 6, M0)
    c.px(26, 7, M1)
    c.px(27, 7, M0)
    c.hline(26, 27, 8, M0)

    # Left-front flared brass objective bell framing a broad blue lens (x=3..11, y=2..11)
    c.hline(5, 9, 2, B0)
    c.px(4, 3, B0)
    c.hline(5, 8, 3, B5)
    c.px(9, 3, B4)
    c.px(10, 3, B0)

    for y in range(4, 10):
        c.px(3, y, B0)
        c.px(4, y, B4 if y <= 6 else B2)
        c.px(10, y, B3 if y <= 5 else B1)
        c.px(11, y, B1 if y <= 6 else B0)

    c.px(4, 10, B0)
    c.hline(5, 8, 10, B2)
    c.px(9, 10, B1)
    c.px(10, 10, B0)
    c.hline(5, 9, 11, B0)

    # Broad blue glass objective lens (x=4..9, y=4..9 - 6x6 wide rounded lens face)
    c.hline(5, 8, 4, L3)
    c.px(5, 4, L4)
    c.px(6, 4, L5)

    c.px(4, 5, L2)
    c.px(5, 5, L6)
    c.px(6, 5, L6)
    c.px(7, 5, L4)
    c.px(8, 5, L3)
    c.px(9, 5, L1)

    c.px(4, 6, L2)
    c.px(5, 6, L6)
    c.px(6, 6, L5)
    c.px(7, 6, L3)
    c.px(8, 6, L2)
    c.px(9, 6, L0)

    c.px(4, 7, L1)
    c.px(5, 7, L3)
    c.px(6, 7, L3)
    c.px(7, 7, L2)
    c.px(8, 7, L2)
    c.px(9, 7, L0)

    c.px(4, 8, L1)
    c.px(5, 8, L2)
    c.px(6, 8, L3)
    c.px(7, 8, L4)
    c.px(8, 8, L1)
    c.px(9, 8, L0)

    c.px(5, 9, L0)
    c.px(6, 9, L1)
    c.px(7, 9, L2)
    c.px(8, 9, L0)

    return c.img


def draw_bismuth_boulder():
    c = Canvas(32, 32)

    # Ramps:
    # Shadow: ink[0]
    S0 = PALETTE["ink"][0]
    # Charcoal stone foot: asphalt
    C0, C1, C2, C3, C4, C5 = PALETTE["asphalt"]
    # Teal bismuth ledges: teal
    T0, T1, T2, T3, T4, T5 = PALETTE["teal"]
    # Copper bismuth ledges: orange
    P0, P1, P2, P3, P4, P5 = PALETTE["orange"]
    # Violet bismuth ledges: ink[1] outline, rooftile[1] deep plum, navy[3..5] + pink[2] iridescent violet
    V0 = PALETTE["ink"][1]
    V1 = PALETTE["rooftile"][1]
    V2 = PALETTE["navy"][3]
    V3 = PALETTE["pink"][2]
    V4 = PALETTE["navy"][4]
    V5 = PALETTE["navy"][5]

    # 1. Contact shadow under charcoal stone foot
    c.hline(5, 26, 30, S0)
    c.hline(3, 28, 29, S0)

    # 2. Charcoal stone foot (x=2..29, y=21..29) gripping the base of the bismuth mass
    stone_rows = {
        21: (3, 6),
        22: (2, 7),
        23: (2, 29),
        24: (2, 29),
        25: (2, 29),
        26: (2, 29),
        27: (3, 28),
        28: (4, 27),
        29: (6, 25),
    }
    for y, (x1, x2) in stone_rows.items():
        c.hline(x1, x2, y, C0)

    # Left charcoal shelf & crags (top-left lit)
    c.hline(3, 5, 22, C4)
    c.px(3, 22, C5)
    c.rect(3, 23, 6, 26, C3)
    c.hline(3, 5, 23, C4)

    # Right charcoal shelf & crags (shaded)
    c.hline(26, 28, 23, C0)
    c.hline(25, 28, 24, C3)
    c.rect(24, 25, 28, 26, C1)
    c.px(25, 25, C2)

    # Front charcoal stone foot facets across base (y=24..28)
    c.rect(4, 25, 13, 27, C2)
    c.hline(5, 11, 25, C3)
    c.px(6, 26, C3)
    c.px(12, 26, C1)
    c.vline(13, 26, 28, C0)  # rock crag seam
    c.rect(14, 25, 21, 27, C2)
    c.hline(15, 19, 25, C3)
    c.rect(19, 26, 26, 27, C1)
    c.vline(21, 26, 28, C0)  # rock crag seam
    c.hline(6, 12, 28, C1)
    c.hline(14, 20, 28, C1)
    # Restore outer charcoal outline
    c.vline(2, 22, 26, C0)
    c.vline(29, 23, 26, C0)
    c.px(3, 27, C0)
    c.px(28, 27, C0)
    c.px(4, 28, C0)
    c.px(5, 28, C0)
    c.hline(22, 27, 28, C0)
    c.hline(6, 25, 29, C0)

    # 3. Single blocky bismuth mass rising from the charcoal foot (x=4..27, y=2..25)
    # --- TOP PLANE (y=2..13, ~41% of crystal height): Nested Square Hollows ---

    # A) Primary Crown Block (x=4..19, y=2..12) - 3 concentric nested square hopper steps
    # Outer square rim (Teal)
    c.box(4, 2, 19, 12, T4, T0)
    c.hline(5, 17, 11, T5)
    c.vline(5, 3, 11, T5)
    c.vline(18, 3, 10, T3)

    # 1st nested square hollow (x=6..17, y=4..10 - sunken Copper square terrace)
    c.rect(6, 4, 17, 10, P4)
    c.hline(6, 17, 4, P0)   # inner top drop-shadow wall
    c.vline(6, 4, 10, P0)   # inner left drop-shadow wall
    c.hline(7, 16, 5, P2)   # recessed upper step shadow
    c.vline(7, 5, 9, P2)
    c.hline(7, 17, 10, P5)  # lit bottom-front inner rim
    c.vline(17, 5, 10, P4)

    # 2nd nested square hollow (x=8..15, y=6..9 - deep sunken Violet square core)
    c.rect(8, 6, 15, 9, V2)
    c.hline(8, 15, 6, V0)   # deepest inner top wall
    c.vline(8, 6, 9, V0)    # deepest inner left wall
    c.hline(9, 14, 7, V1)   # deep hopper pit shadow
    c.px(9, 8, V1)
    c.hline(10, 14, 8, V4)  # lit bottom-right pit bounce
    c.hline(9, 15, 9, V5)
    c.vline(15, 7, 9, V4)

    # B) Fused Right Shoulder Crown Block (x=19..27, y=4..13) - 2 concentric nested square steps
    c.box(19, 4, 27, 13, V4, V0)
    c.hline(20, 26, 12, V5)
    c.vline(26, 5, 11, V2)
    # Seamless fusion joint on top between primary & right crown blocks
    c.vline(19, 4, 12, V0)

    # Nested square hollow inside right block (x=21..25, y=6..11)
    c.rect(21, 6, 25, 11, P3)
    c.hline(21, 25, 6, P0)
    c.vline(21, 6, 11, P0)
    c.hline(22, 24, 10, P5)
    c.vline(25, 7, 10, P4)
    # Innermost square core pit (x=22..24, y=7..9)
    c.rect(22, 7, 24, 9, T0)
    c.px(24, 9, T3)
    c.px(23, 9, T2)

    # --- FRONT FACE (y=12..25): Broad Copper, Violet and Teal Ledges ---

    # Ledge 1: Broad Teal Upper-Left Blocky Ledge (x=4..15, y=12..18)
    c.hline(5, 14, 12, T5)
    c.px(4, 12, T0)
    c.px(15, 12, T0)
    c.rect(5, 13, 14, 17, T3)
    c.vline(4, 12, 18, T0)
    c.vline(5, 13, 17, T4)  # lit left vertical edge
    c.vline(14, 13, 17, T1)
    c.vline(15, 12, 17, T0)
    # Geometric 90-degree bismuth hopper step inset on teal face
    c.hline(8, 12, 14, T1)
    c.vline(8, 14, 16, T1)
    c.rect(9, 15, 12, 16, T2)
    c.hline(9, 12, 16, T4)

    # Ledge 2: Broad Violet Center-Right Jutting Ledge (x=14..27, y=13..19)
    # Overhanging 3/4 horizontal top shelf at y=13..14
    c.hline(14, 27, 13, V0)
    c.hline(15, 25, 13, V4)
    c.px(14, 14, V0)
    c.hline(15, 24, 14, V5)  # gleaming violet horizontal ledge lip
    c.hline(25, 26, 14, V4)
    c.px(27, 14, V0)
    # Broad vertical violet hopper wall (y=15..19)
    c.rect(15, 15, 26, 19, V2)
    c.vline(14, 14, 18, V0)
    c.vline(15, 15, 18, V4)  # lit left step corner
    c.rect(16, 15, 21, 18, V3)
    c.hline(16, 20, 15, V4)
    # Rectilinear hopper groove on violet wall
    c.hline(18, 24, 16, V0)
    c.vline(18, 16, 18, V0)
    c.rect(19, 17, 24, 18, V1)
    c.hline(19, 23, 18, V4)
    c.vline(25, 15, 19, V1)
    c.vline(26, 15, 19, V1)
    c.vline(27, 13, 19, V0)

    # Ledge 3: Broad Teal Lower-Right Step Ledge (x=18..26, y=19..25)
    c.hline(19, 26, 19, T0)
    # 3/4 horizontal top terrace of lower-right teal ledge
    c.px(19, 20, T5)
    c.hline(20, 23, 20, T5)
    c.hline(24, 25, 20, T4)
    c.px(26, 20, T0)
    # Vertical blocky teal front face
    c.rect(19, 21, 25, 24, T2)
    c.vline(20, 21, 24, T3)
    c.vline(24, 21, 24, T1)
    c.vline(25, 21, 24, T1)
    c.vline(26, 19, 24, T0)
    c.hline(19, 25, 25, T0)

    # Ledge 4: Broad Copper Front-Jutting Lower-Left/Center Ledge (x=5..19, y=17..25)
    c.hline(5, 19, 17, P0)
    # 2px-deep 3/4 horizontal copper top shelf (y=18..19)
    c.px(5, 18, P0)
    c.hline(6, 16, 18, P4)
    c.hline(17, 18, 18, P3)
    c.px(19, 18, P0)

    c.px(5, 19, P0)
    c.hline(6, 15, 19, P5)  # gleaming front-top copper lip
    c.hline(16, 18, 19, P4)
    c.px(19, 19, P0)

    # Broad vertical copper front wall (y=20..24, x=5..19)
    c.rect(6, 20, 18, 24, P3)
    c.vline(5, 18, 24, P0)
    c.vline(6, 20, 24, P4)  # left highlight bevel
    c.vline(17, 20, 24, P2)
    c.vline(18, 20, 24, P1)
    c.vline(19, 18, 24, P0)
    # Classic nested L-step hopper cutout on broad copper front face
    c.hline(9, 15, 21, P0)
    c.vline(9, 21, 23, P0)
    c.rect(10, 22, 15, 23, P2)
    c.px(10, 22, P1)
    c.hline(10, 15, 23, P4)
    c.vline(15, 22, 23, P4)

    # Bottom copper seam seated into the charcoal stone foot
    c.hline(6, 18, 25, P0)

    return c.img


def validate_sprite(img, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != (32, 32):
        raise ValueError(f"{sprite_id}: expected (32, 32), got {img.size}")

    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-dwarven-mineral-splitter": draw_mineral_splitter(),
        "fa-dwarven-survey-level": draw_survey_level(),
        "fa-dwarven-bismuth-boulder": draw_bismuth_boulder(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()