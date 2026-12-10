import os
import random
import sys
from PIL import Image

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


def hex_to_rgba(hex_str):
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


C = {ramp: [hex_to_rgba(c) for c in cols] for ramp, cols in PALETTE.items()}
ALLOWED_RGB = {hex_to_rgba(c)[:3] for cols in PALETTE.values() for c in cols}


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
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

    def rect(self, x0, y0, x1, y1, color):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.px(x, y, color)


def validate_sprite(img, expected_size, name):
    if img.mode != "RGBA":
        raise ValueError(f"{name}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{name}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{name}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{name}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_sledgehead_bin():
    cv = Canvas(32, 32)
    wood = C["wood"]
    dwood = C["darkwood"]
    steel = C["steel"]
    ink = C["ink"]

    # Opaque contact shadow beneath and along bottom-right of crate
    cv.hline(2, 30, 30, ink[0])
    cv.px(2, 30, ink[1])
    cv.px(30, 30, ink[1])
    cv.vline(31, 18, 29, ink[0])
    cv.px(31, 17, ink[1])

    # Crate interior cavity (x=4..27, y=5..13)
    cv.rect(4, 5, 27, 13, dwood[1])
    cv.rect(14, 10, 27, 13, dwood[2])
    cv.hline(4, 27, 7, dwood[0])
    cv.hline(4, 27, 10, dwood[0])
    cv.hline(4, 27, 5, dwood[0])
    cv.vline(4, 5, 13, dwood[0])

    def draw_head_h(x0, y0):
        # 10x6 flat dark grey iron hammer head block with centered 2x2 square socket hole
        cv.rect(x0, y0, x0 + 9, y0 + 5, steel[0])
        # Row 1: top bevel highlight
        cv.hline(x0 + 1, x0 + 6, y0 + 1, steel[4])
        cv.hline(x0 + 7, x0 + 8, y0 + 1, steel[3])
        cv.px(x0 + 1, y0 + 1, steel[5])
        # Row 2: solid ends + upper half of 2x2 square hole
        cv.px(x0 + 1, y0 + 2, steel[4])
        cv.hline(x0 + 2, x0 + 3, y0 + 2, steel[3])
        cv.hline(x0 + 4, x0 + 5, y0 + 2, ink[0])
        cv.hline(x0 + 6, x0 + 7, y0 + 2, steel[3])
        cv.px(x0 + 8, y0 + 2, steel[2])
        # Row 3: solid ends + lower half of 2x2 square hole
        cv.hline(x0 + 1, x0 + 3, y0 + 3, steel[3])
        cv.px(x0 + 4, y0 + 3, ink[0])
        cv.px(x0 + 5, y0 + 3, steel[0])
        cv.px(x0 + 6, y0 + 3, steel[4])
        cv.hline(x0 + 7, x0 + 8, y0 + 3, steel[2])
        # Row 4: solid iron enclosing the square hole + slight front edge shading
        cv.hline(x0 + 1, x0 + 3, y0 + 4, steel[2])
        cv.hline(x0 + 4, x0 + 7, y0 + 4, steel[2])
        cv.px(x0 + 8, y0 + 4, steel[1])

    def draw_head_v(x0, y0):
        # 6x9 flat rotated dark grey iron hammer head block with centered 2x2 square socket hole
        cv.rect(x0, y0, x0 + 5, y0 + 8, steel[0])
        # Row 1
        cv.hline(x0 + 1, x0 + 3, y0 + 1, steel[4])
        cv.px(x0 + 4, y0 + 1, steel[3])
        cv.px(x0 + 1, y0 + 1, steel[5])
        # Row 2
        cv.px(x0 + 1, y0 + 2, steel[4])
        cv.hline(x0 + 2, x0 + 3, y0 + 2, steel[3])
        cv.px(x0 + 4, y0 + 2, steel[2])
        # Row 3: upper half of 2x2 square hole
        cv.px(x0 + 1, y0 + 3, steel[3])
        cv.hline(x0 + 2, x0 + 3, y0 + 3, ink[0])
        cv.px(x0 + 4, y0 + 3, steel[2])
        # Row 4: lower half of 2x2 square hole
        cv.px(x0 + 1, y0 + 4, steel[3])
        cv.px(x0 + 2, y0 + 4, ink[0])
        cv.px(x0 + 3, y0 + 4, steel[0])
        cv.px(x0 + 4, y0 + 4, steel[2])
        # Row 5: inner socket catchlight + solid iron
        cv.hline(x0 + 1, x0 + 2, y0 + 5, steel[3])
        cv.px(x0 + 3, y0 + 5, steel[4])
        cv.px(x0 + 4, y0 + 5, steel[2])
        # Row 6: solid lower striking end
        cv.hline(x0 + 1, x0 + 3, y0 + 6, steel[2])
        cv.px(x0 + 4, y0 + 6, steel[1])
        # Row 7: front vertical bevel of block
        cv.hline(x0 + 1, x0 + 4, y0 + 7, steel[1])

    # Place 3 staggered plain iron hammer heads lying flat inside the open crate
    draw_head_h(4, 5)
    draw_head_v(21, 5)
    draw_head_h(11, 8)

    # Crate top plane rim (y=2..14, ~46% of crate height)
    cv.hline(1, 30, 2, wood[0])
    cv.vline(1, 2, 14, wood[0])
    cv.vline(30, 2, 14, wood[0])

    # Back rim top & inner edge
    cv.hline(2, 15, 3, wood[6])
    cv.hline(16, 25, 3, wood[5])
    cv.hline(26, 29, 3, wood[4])
    cv.px(4, 3, wood[3])
    cv.px(27, 3, wood[3])
    cv.hline(3, 28, 4, wood[2])

    # Left & right side rims
    cv.vline(2, 3, 9, wood[6])
    cv.vline(2, 10, 14, wood[5])
    cv.vline(3, 4, 13, wood[2])

    cv.vline(28, 4, 13, wood[1])
    cv.vline(29, 3, 9, wood[4])
    cv.vline(29, 10, 14, wood[3])

    # Front rim top surface
    cv.hline(2, 16, 14, wood[6])
    cv.hline(17, 26, 14, wood[5])
    cv.hline(27, 29, 14, wood[4])
    cv.px(4, 14, wood[3])
    cv.px(27, 14, wood[3])

    # Crate front face (y=15..29)
    cv.vline(1, 15, 29, wood[0])
    cv.vline(30, 15, 29, wood[0])
    cv.hline(1, 30, 29, wood[0])

    # Left vertical corner stile
    cv.vline(2, 15, 22, wood[5])
    cv.vline(2, 23, 28, wood[4])
    cv.vline(3, 15, 23, wood[4])
    cv.vline(3, 24, 28, wood[3])
    cv.vline(4, 15, 28, wood[1])

    # Right vertical corner stile
    cv.vline(27, 15, 28, wood[1])
    cv.vline(28, 15, 21, wood[3])
    cv.vline(28, 22, 28, wood[2])
    cv.vline(29, 15, 28, wood[2])

    # Recessed horizontal oak planks
    cv.hline(5, 26, 15, wood[1])

    # Plank 1 (y=16..19)
    cv.hline(5, 17, 16, wood[5])
    cv.hline(18, 26, 16, wood[4])
    cv.rect(5, 17, 18, 18, wood[4])
    cv.rect(19, 17, 26, 18, wood[3])
    cv.hline(8, 13, 17, wood[3])
    cv.px(6, 17, wood[5])
    cv.hline(20, 24, 18, wood[2])
    cv.hline(5, 26, 19, wood[1])

    # Plank 2 (y=20..23)
    cv.hline(5, 18, 20, wood[4])
    cv.hline(19, 26, 20, wood[3])
    cv.rect(5, 21, 19, 22, wood[3])
    cv.rect(20, 21, 26, 22, wood[2])
    cv.hline(11, 16, 21, wood[4])
    cv.hline(6, 9, 22, wood[2])
    cv.hline(5, 26, 23, wood[1])

    # Plank 3 (y=24..28)
    cv.hline(5, 14, 24, wood[4])
    cv.hline(15, 26, 24, wood[3])
    cv.rect(5, 25, 16, 27, wood[3])
    cv.rect(17, 25, 26, 27, wood[2])
    cv.hline(6, 10, 25, wood[4])
    cv.hline(14, 19, 26, wood[2])
    cv.hline(5, 26, 28, wood[1])

    # Forged iron corner straps on crate front stiles
    for sy in (16, 26):
        cv.px(1, sy, steel[0])
        cv.px(1, sy + 1, steel[0])
        cv.px(2, sy, steel[3])
        cv.px(3, sy, steel[2])
        cv.px(2, sy + 1, steel[2])
        cv.px(3, sy + 1, steel[1])
        cv.px(4, sy, steel[0])
        cv.px(4, sy + 1, steel[0])

        cv.px(27, sy, steel[0])
        cv.px(27, sy + 1, steel[0])
        cv.px(28, sy, steel[2])
        cv.px(29, sy, steel[1])
        cv.px(28, sy + 1, steel[1])
        cv.px(29, sy + 1, steel[1])
        cv.px(30, sy, steel[0])
        cv.px(30, sy + 1, steel[0])

    return cv.img


def draw_kettle_repair_bench():
    cv = Canvas(48, 32)
    soil = C["soil"]
    dwood = C["darkwood"]
    cedar = C["cedar"]
    orange = C["orange"]
    steel = C["steel"]
    ink = C["ink"]

    # Ground contact shadow under low repair bench
    cv.rect(4, 29, 13, 30, ink[0])
    cv.px(4, 30, ink[1])
    cv.rect(35, 29, 44, 30, ink[0])
    cv.px(44, 30, ink[1])
    cv.hline(14, 34, 29, ink[0])
    cv.hline(12, 36, 30, ink[1])

    # Bench back legs (recessed for 3/4 depth)
    cv.rect(10, 23, 13, 27, soil[0])
    cv.rect(11, 24, 12, 26, soil[1])
    cv.rect(34, 23, 37, 27, soil[0])
    cv.rect(35, 24, 36, 26, soil[1])

    # Low wooden stretcher crossbar between legs
    cv.hline(9, 38, 24, soil[0])
    cv.hline(9, 22, 25, soil[3])
    cv.hline(23, 38, 25, soil[2])
    cv.hline(9, 38, 26, soil[1])
    cv.hline(9, 38, 27, soil[0])

    # Bench front-left leg (x=5..9, y=23..29)
    cv.rect(5, 23, 9, 29, soil[0])
    cv.vline(6, 24, 28, soil[4])
    cv.vline(7, 24, 28, soil[3])
    cv.vline(8, 24, 28, soil[2])
    cv.hline(6, 8, 24, soil[1])

    # Bench front-right leg (x=38..42, y=23..29)
    cv.rect(38, 23, 42, 29, soil[0])
    cv.vline(39, 24, 28, soil[3])
    cv.vline(40, 24, 28, soil[2])
    cv.vline(41, 24, 28, soil[1])
    cv.hline(39, 41, 24, soil[1])

    # Bench top plane (y=15..20, 40% of bench height)
    cv.hline(4, 43, 15, soil[0])

    cv.px(3, 16, soil[0])
    cv.hline(4, 22, 16, soil[5])
    cv.hline(23, 36, 16, soil[4])
    cv.hline(37, 43, 16, soil[3])
    cv.px(44, 16, soil[0])

    cv.px(3, 17, soil[0])
    cv.hline(4, 26, 17, soil[4])
    cv.hline(27, 43, 17, soil[3])
    cv.hline(18, 23, 17, soil[3])
    cv.hline(35, 39, 17, soil[4])
    cv.px(44, 17, soil[0])

    # Plank seam across bench top
    cv.px(2, 18, soil[0])
    cv.px(3, 18, soil[5])
    cv.hline(4, 43, 18, soil[2])
    cv.px(44, 18, soil[3])
    cv.px(45, 18, soil[0])

    cv.px(2, 19, soil[0])
    cv.hline(3, 19, 19, soil[5])
    cv.hline(20, 35, 19, soil[4])
    cv.hline(36, 44, 19, soil[3])
    cv.px(45, 19, soil[0])

    cv.px(2, 20, soil[0])
    cv.hline(3, 16, 20, soil[4])
    cv.hline(17, 36, 20, soil[3])
    cv.hline(37, 44, 20, soil[2])
    cv.hline(6, 9, 20, soil[3])
    cv.px(45, 20, soil[0])

    # Bench front slab apron (y=21..23)
    cv.px(2, 21, soil[0])
    cv.hline(3, 18, 21, soil[3])
    cv.hline(19, 36, 21, soil[2])
    cv.hline(37, 44, 21, soil[1])
    cv.px(7, 21, soil[0])
    cv.px(40, 21, soil[0])
    cv.px(45, 21, soil[0])

    cv.px(2, 22, soil[0])
    cv.hline(3, 22, 22, soil[2])
    cv.hline(23, 44, 22, soil[1])
    cv.px(45, 22, soil[0])

    cv.hline(2, 45, 23, soil[0])

    # Cast shadow of copper kettle onto wooden bench planks
    cv.hline(11, 23, 19, soil[1])
    cv.hline(13, 24, 20, soil[1])
    cv.hline(22, 24, 18, soil[1])

    # Kettle overhead arched bail handle (iron arms + dark wooden grip)
    # Left iron arm
    cv.px(11, 3, steel[0])
    cv.px(12, 3, steel[4])
    cv.px(11, 4, steel[0])
    cv.px(12, 4, steel[4])
    cv.px(13, 4, steel[0])
    cv.px(10, 5, steel[0])
    cv.px(11, 5, steel[3])
    cv.px(12, 5, steel[0])
    cv.px(10, 6, steel[0])
    cv.px(11, 6, steel[3])
    cv.px(12, 6, steel[0])
    cv.px(10, 7, steel[0])
    cv.px(11, 7, steel[3])
    cv.px(10, 8, steel[0])
    cv.px(11, 8, steel[2])

    # Right iron arm
    cv.px(20, 3, steel[2])
    cv.px(21, 3, steel[0])
    cv.px(19, 4, steel[0])
    cv.px(20, 4, steel[2])
    cv.px(21, 4, steel[0])
    cv.px(20, 5, steel[0])
    cv.px(21, 5, steel[2])
    cv.px(22, 5, steel[0])
    cv.px(20, 6, steel[0])
    cv.px(21, 6, steel[2])
    cv.px(22, 6, steel[0])
    cv.px(21, 7, steel[1])
    cv.px(22, 7, steel[0])
    cv.px(21, 8, steel[1])
    cv.px(22, 8, steel[0])

    # Top wooden grip on bail handle
    cv.hline(13, 19, 1, dwood[0])
    cv.px(12, 2, dwood[0])
    cv.hline(13, 15, 2, dwood[5])
    cv.hline(16, 18, 2, dwood[4])
    cv.px(19, 2, dwood[3])
    cv.px(20, 2, dwood[0])
    cv.hline(13, 19, 3, dwood[0])

    # Kettle 3/4 lid, knob, and copper body (x=9..23, y=6..18)
    # Lid & shoulder plane
    cv.hline(12, 20, 7, orange[0])
    cv.px(11, 8, orange[0])
    cv.px(12, 8, orange[4])
    cv.px(13, 8, orange[0])
    cv.hline(14, 16, 8, orange[4])
    cv.hline(17, 18, 8, orange[3])
    cv.px(19, 8, orange[0])
    cv.px(20, 8, orange[3])
    cv.px(21, 8, orange[0])

    # Lid knob
    cv.hline(15, 17, 6, orange[0])
    cv.px(15, 7, orange[0])
    cv.px(16, 7, orange[5])
    cv.px(17, 7, orange[0])
    cv.px(16, 8, orange[2])

    # Front rim of recessed 3/4 lid
    cv.px(10, 9, orange[0])
    cv.hline(11, 12, 9, orange[5])
    cv.px(13, 9, orange[3])
    cv.hline(14, 18, 9, orange[0])
    cv.hline(19, 20, 9, orange[3])
    cv.px(21, 9, orange[2])
    cv.px(22, 9, orange[0])

    # Upper copper shoulder
    cv.px(10, 10, orange[0])
    cv.hline(11, 13, 10, orange[5])
    cv.hline(14, 17, 10, orange[4])
    cv.hline(18, 20, 10, orange[3])
    cv.px(21, 10, orange[2])
    cv.px(22, 10, orange[0])

    # Mid-upper belly
    cv.px(9, 11, orange[0])
    cv.px(10, 11, orange[4])
    cv.hline(11, 13, 11, orange[5])
    cv.hline(14, 17, 11, orange[4])
    cv.hline(18, 20, 11, orange[3])
    cv.hline(21, 22, 11, orange[2])
    cv.px(23, 11, orange[0])

    # Belly row above dent
    cv.px(9, 12, orange[0])
    cv.px(10, 12, orange[4])
    cv.hline(11, 12, 12, orange[5])
    cv.hline(13, 16, 12, orange[3])
    cv.hline(17, 18, 12, orange[2])
    cv.hline(19, 20, 12, orange[1])
    cv.px(21, 12, orange[2])
    cv.px(22, 12, orange[1])
    cv.px(23, 12, orange[0])

    # Dent rows (y=13..15): right silhouette caves inward by 1px with concave crease & rim catchlight
    cv.hline(10, 11, 13, orange[4])
    cv.hline(12, 15, 13, orange[3])
    cv.px(16, 13, orange[2])
    cv.px(17, 13, orange[0])
    cv.hline(18, 20, 13, orange[1])
    cv.px(21, 13, orange[2])
    cv.px(22, 13, orange[0])

    cv.hline(10, 14, 14, orange[3])
    cv.hline(15, 16, 14, orange[2])
    cv.px(17, 14, orange[1])
    cv.hline(18, 19, 14, orange[4])
    cv.px(20, 14, orange[3])
    cv.px(21, 14, orange[1])
    cv.px(22, 14, orange[0])

    cv.px(10, 15, orange[2])
    cv.hline(11, 14, 15, orange[3])
    cv.hline(15, 17, 15, orange[2])
    cv.px(18, 15, orange[4])
    cv.hline(19, 20, 15, orange[3])
    cv.hline(21, 22, 15, orange[1])
    cv.px(23, 15, orange[0])

    # Lower copper belly & rounded base
    cv.px(9, 16, orange[0])
    cv.hline(10, 15, 16, orange[2])
    cv.hline(16, 22, 16, orange[1])
    cv.px(23, 16, orange[0])

    cv.px(10, 17, orange[0])
    cv.hline(11, 13, 17, orange[2])
    cv.hline(14, 21, 17, orange[1])
    cv.px(22, 17, orange[0])

    cv.hline(11, 21, 18, orange[0])

    # Curved gooseneck spout on left side of kettle (x=4..10, y=8..16)
    cv.px(5, 8, orange[0])
    cv.px(4, 9, orange[0])
    cv.px(5, 9, orange[5])
    cv.px(6, 9, orange[0])

    cv.px(4, 10, orange[0])
    cv.px(5, 10, orange[4])
    cv.px(6, 10, orange[3])
    cv.px(7, 10, orange[0])

    cv.px(5, 11, orange[0])
    cv.px(6, 11, orange[5])
    cv.px(7, 11, orange[3])
    cv.px(8, 11, orange[0])

    cv.px(6, 12, orange[0])
    cv.px(7, 12, orange[5])
    cv.px(8, 12, orange[3])

    cv.px(7, 13, orange[0])
    cv.px(8, 13, orange[4])
    cv.px(9, 13, orange[4])

    cv.px(7, 14, orange[0])
    cv.px(8, 14, orange[4])
    cv.px(9, 14, orange[3])

    cv.px(7, 15, orange[0])
    cv.px(8, 15, orange[2])
    cv.px(9, 15, orange[1])

    cv.px(8, 16, orange[0])

    # Loose rivets resting on bench beside the kettle (x=25..31, y=15..20)
    # Copper rivet 1
    cv.px(26, 15, orange[0])
    cv.px(27, 15, orange[0])
    cv.px(25, 16, orange[0])
    cv.px(26, 16, orange[5])
    cv.px(27, 16, orange[3])
    cv.px(28, 16, orange[0])
    cv.px(25, 17, orange[0])
    cv.px(26, 17, orange[2])
    cv.px(27, 17, orange[0])
    cv.px(26, 18, orange[0])

    # Copper rivet 2
    cv.px(29, 17, orange[0])
    cv.px(28, 18, orange[0])
    cv.px(29, 18, orange[4])
    cv.px(30, 18, orange[0])
    cv.px(27, 19, orange[0])
    cv.px(28, 19, orange[5])
    cv.px(29, 19, orange[3])
    cv.px(30, 19, orange[0])
    cv.px(28, 20, orange[0])
    cv.px(29, 20, orange[0])

    # Steel rivet 3
    cv.px(30, 15, steel[0])
    cv.px(29, 16, steel[0])
    cv.px(30, 16, steel[6])
    cv.px(31, 16, steel[0])
    cv.px(29, 17, steel[0])
    cv.px(30, 17, steel[3])
    cv.px(31, 17, steel[0])

    # Small tinsmith's hammer lying on right side of bench (x=33..43, y=14..20)
    cv.hline(34, 43, 19, soil[1])

    # Blonde cedar wooden hammer handle
    cv.hline(37, 42, 16, cedar[0])
    cv.hline(37, 39, 17, cedar[6])
    cv.hline(40, 42, 17, cedar[5])
    cv.px(43, 17, cedar[0])
    cv.hline(37, 41, 18, cedar[3])
    cv.px(42, 18, cedar[2])
    cv.px(43, 18, cedar[0])
    cv.hline(37, 42, 19, cedar[0])

    # Steel hammer head (cross-peen top + flat striking poll bottom)
    cv.hline(33, 36, 14, steel[0])
    cv.px(33, 15, steel[0])
    cv.px(34, 15, steel[6])
    cv.px(35, 15, steel[4])
    cv.px(36, 15, steel[0])

    cv.px(33, 16, steel[0])
    cv.px(34, 16, steel[5])
    cv.px(35, 16, steel[3])
    cv.px(36, 16, steel[0])

    cv.px(33, 17, steel[0])
    cv.px(34, 17, steel[5])
    cv.px(35, 17, steel[4])
    cv.px(36, 17, steel[2])

    cv.px(33, 18, steel[0])
    cv.px(34, 18, steel[4])
    cv.px(35, 18, steel[3])
    cv.px(36, 18, steel[1])

    cv.px(33, 19, steel[0])
    cv.px(34, 19, steel[4])
    cv.px(35, 19, steel[2])
    cv.px(36, 19, steel[0])

    cv.hline(33, 36, 20, steel[0])

    return cv.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-sledgehead-bin", (32, 32), draw_sledgehead_bin()),
        ("fa-kettle-repair-bench", (48, 32), draw_kettle_repair_bench()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()