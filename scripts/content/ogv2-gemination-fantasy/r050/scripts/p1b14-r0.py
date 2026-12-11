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


def hex_to_rgb(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def hex_to_rgba(h):
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGB = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


class SpriteCanvas:
    def __init__(self, width, height):
        self.width = width
        self.height = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color_hex):
        if 0 <= x < self.width and 0 <= y < self.height:
            self.img.putpixel((x, y), hex_to_rgba(color_hex))

    def hline(self, x0, x1, y, color_hex):
        if x0 > x1:
            x0, x1 = x1, x0
        self.draw.line([(x0, y), (x1, y)], fill=hex_to_rgba(color_hex))

    def vline(self, x, y0, y1, color_hex):
        if y0 > y1:
            y0, y1 = y1, y0
        self.draw.line([(x, y0), (x, y1)], fill=hex_to_rgba(color_hex))

    def rect(self, x0, y0, x1, y1, fill_hex, outline_hex=None):
        out = hex_to_rgba(outline_hex) if outline_hex else None
        self.draw.rectangle([x0, y0, x1, y1], fill=hex_to_rgba(fill_hex), outline=out)

    def poly(self, pts, fill_hex, outline_hex=None):
        out = hex_to_rgba(outline_hex) if outline_hex else None
        self.draw.polygon(pts, fill=hex_to_rgba(fill_hex), outline=out)


def draw_loaf_end_bookends():
    c = SpriteCanvas(32, 16)
    ink = PALETTE["ink"]
    wood = PALETTE["wood"]
    fw = PALETTE["floorwood"]
    cream = PALETTE["cream"]
    maple = PALETTE["maple"]
    cha = PALETTE["cha"]
    aka = PALETTE["aka"]
    yel = PALETTE["yellow"]

    # Ground contact shadow
    c.hline(3, 28, 15, ink[0])
    c.px(2, 15, ink[1])
    c.px(29, 15, ink[1])
    c.px(1, 14, ink[1])
    c.px(30, 14, ink[1])

    # --- Three upright broad leather menu covers (x=9..22, y=1..14) ---
    # Menu 1: Left oxblood leather menu (x=9..13, y=2..14)
    c.rect(9, 2, 13, 14, maple[3], maple[0])
    c.hline(10, 12, 2, maple[0])
    # 3/4 top plane showing leather boards wrapping cream menu pages
    c.px(10, 3, maple[4])
    c.px(11, 3, cream[5])
    c.px(12, 3, cream[4])
    c.px(10, 4, maple[5])
    c.px(11, 4, cream[6])
    c.px(12, 4, cream[4])
    # Front leather cover lip & volume
    c.hline(10, 12, 5, maple[4])
    c.vline(10, 6, 10, maple[4])
    c.vline(10, 11, 13, maple[3])
    c.vline(12, 6, 11, maple[2])
    c.vline(12, 12, 13, maple[1])
    c.px(11, 13, maple[2])
    # Embossed gold menu header detail
    c.px(11, 7, yel[4])
    c.px(12, 7, yel[3])
    c.px(11, 9, yel[2])

    # Menu 2: Center dark walnut/cordovan leather menu (x=13..17, y=1..14)
    c.rect(13, 1, 17, 14, cha[4], cha[0])
    # 3/4 top plane with cream pages
    c.px(14, 2, cha[5])
    c.px(15, 2, cream[5])
    c.px(16, 2, cream[4])
    c.px(14, 3, cha[6])
    c.px(15, 3, cream[6])
    c.px(16, 3, cream[4])
    # Front leather cover lip & shading
    c.hline(14, 16, 4, cha[6])
    c.px(16, 4, cha[5])
    c.vline(14, 5, 9, cha[5])
    c.vline(14, 10, 13, cha[4])
    c.vline(16, 5, 10, cha[3])
    c.vline(16, 11, 13, cha[2])
    c.px(15, 12, cha[3])
    c.px(15, 13, cha[2])
    # Embossed gold menu detail
    c.px(15, 6, yel[4])
    c.px(16, 6, yel[3])
    c.px(15, 8, yel[2])

    # Menu 3: Right broad russet-crimson leather menu cover (x=17..22, y=2..14)
    c.rect(17, 2, 22, 14, aka[3], aka[0])
    # 3/4 top plane with broad cream pages
    c.px(18, 3, aka[5])
    c.px(19, 3, cream[6])
    c.px(20, 3, cream[5])
    c.px(21, 3, cream[4])
    c.px(18, 4, aka[6])
    c.px(19, 4, cream[6])
    c.px(20, 4, cream[5])
    c.px(21, 4, cream[3])
    # Broad leather cover front face & gold menu crest
    c.hline(18, 20, 5, aka[5])
    c.px(21, 5, aka[4])
    c.vline(18, 6, 10, aka[4])
    c.vline(18, 11, 13, aka[3])
    c.vline(21, 6, 10, aka[2])
    c.vline(21, 11, 13, aka[1])
    c.hline(19, 20, 12, aka[2])
    c.hline(19, 20, 13, aka[1])
    # Gold embossed menu border/crest on broad cover
    c.px(19, 7, yel[5])
    c.px(20, 7, yel[4])
    c.px(19, 8, yel[3])
    c.px(20, 8, yel[2])
    c.hline(19, 20, 10, yel[3])

    # --- Left thick loaf-shaped oak bookend (x=1..8, y=4..14) ---
    # Rounded crust-brown 3/4 top dome (y=4..8) with overhanging muffin-top ear at x=1
    c.hline(3, 6, 4, fw[0])
    c.px(2, 5, fw[0])
    c.hline(3, 4, 5, fw[5])
    c.hline(5, 6, 5, fw[4])
    c.px(7, 5, fw[0])

    c.px(1, 6, fw[0])
    c.hline(2, 4, 6, fw[5])
    c.hline(5, 6, 6, fw[4])
    c.px(7, 6, fw[3])
    c.px(8, 6, wood[0])

    c.px(1, 7, fw[0])
    c.px(2, 7, fw[4])
    c.hline(3, 5, 7, fw[3])
    c.hline(6, 7, 7, fw[2])
    c.px(8, 7, wood[0])

    # Crust overhang & top arch of cream cut face (y=8)
    c.px(1, 8, wood[0])
    c.hline(2, 3, 8, fw[2])
    c.px(4, 8, cream[6])
    c.px(5, 8, cream[5])
    c.px(6, 8, cream[4])
    c.px(7, 8, fw[2])
    c.px(8, 8, wood[0])

    # Lower loaf body with cream cut face framed by oak crust (x=2..8, y=9..14)
    c.rect(2, 9, 8, 14, cream[5], wood[0])
    c.px(3, 9, cream[6])
    c.px(4, 9, cream[6])
    c.px(6, 9, cream[4])
    c.px(7, 9, cream[4])
    # Subtle carved crumb/wood-grain texture on cut face
    c.px(4, 10, cream[3])
    c.px(7, 10, cream[3])
    c.px(5, 11, cream[4])
    c.px(6, 11, cream[2])
    c.px(7, 11, cream[4])
    c.px(3, 12, cream[4])
    c.px(4, 12, cream[3])
    c.px(5, 12, cream[4])
    c.px(6, 12, cream[4])
    c.px(7, 12, cream[3])
    # Rounded bottom crust corners
    c.px(3, 13, fw[2])
    c.px(4, 13, cream[3])
    c.px(5, 13, cream[3])
    c.px(6, 13, cream[2])
    c.px(7, 13, fw[1])

    # --- Right thick loaf-shaped oak bookend (x=23..30, y=4..14) ---
    # Rounded crust-brown 3/4 top dome (y=4..8) with overhanging muffin-top ear at x=30
    c.hline(25, 28, 4, fw[0])
    c.px(24, 5, fw[0])
    c.hline(25, 26, 5, fw[5])
    c.hline(27, 28, 5, fw[4])
    c.px(29, 5, fw[0])

    c.px(23, 6, wood[0])
    c.hline(24, 25, 6, fw[5])
    c.hline(26, 27, 6, fw[4])
    c.hline(28, 29, 6, fw[3])
    c.px(30, 6, wood[0])

    c.px(23, 7, wood[0])
    c.px(24, 7, fw[4])
    c.hline(25, 27, 7, fw[3])
    c.hline(28, 29, 7, fw[2])
    c.px(30, 7, wood[0])

    # Crust overhang & top arch of cream cut face (y=8)
    c.px(23, 8, wood[0])
    c.px(24, 8, fw[2])
    c.px(25, 8, cream[5])
    c.px(26, 8, cream[5])
    c.px(27, 8, cream[4])
    c.px(28, 8, fw[2])
    c.px(29, 8, fw[1])
    c.px(30, 8, wood[0])

    # Lower loaf body with cream cut face framed by oak crust (x=23..29, y=9..14)
    c.rect(23, 9, 29, 14, cream[4], wood[0])
    c.px(24, 9, cream[6])
    c.px(25, 9, cream[5])
    c.px(28, 9, cream[3])
    c.px(24, 10, cream[5])
    c.px(25, 10, cream[3])
    c.px(28, 10, cream[3])
    c.px(26, 11, cream[4])
    c.px(27, 11, cream[2])
    c.px(28, 11, cream[3])
    c.px(24, 12, cream[4])
    c.px(25, 12, cream[3])
    c.px(26, 12, cream[3])
    c.px(27, 12, cream[3])
    c.px(28, 12, cream[2])
    c.px(24, 13, fw[2])
    c.px(25, 13, cream[3])
    c.px(26, 13, cream[2])
    c.px(27, 13, cream[2])
    c.px(28, 13, fw[1])

    return c.img


def stamp_giant_ravioli(c, x0, y0):
    yel = PALETTE["yellow"]
    org = PALETTE["orange"]
    crm = PALETTE["cream"]

    # 11x9 foreshortened 3/4 square dumpling with deeply scalloped golden edges
    # and a plump 3D domed center
    legend = {
        "T": yel[1],   # top-left dark golden outline
        "B": yel[0],   # bottom-right deep golden-brown outline
        "G": yel[4],   # bright golden top/left scallop tooth
        "g": yel[3],   # mid-golden right/corner scallop tooth
        "D": org[4],   # warm toasted golden bottom scallop tooth
        "F": yel[4],   # golden inner flange highlight
        "C": org[3],   # toasted golden fork-crimp groove
        "d": org[2],   # deeper toasted golden shadow crease
        "P": crm[6],   # plump dome specular peak
        "S": yel[5],   # upper-left butter-gold dome highlight
        "H": crm[5],   # smooth creamy-gold mid dome
        "m": yel[3],   # warm mid-lower dome slope
        "s": yel[2],   # shaded lower-right dome belly
    }
    rows = [
        ".T.T.T.T.T.",
        "TGTGTGTGTgB",
        ".TFCFCFCdB.",
        "TGCHSSHmCgB",
        ".TFSPHHdCB.",
        "TGCHHmdsCgB",
        ".TFCdssCdB.",
        "TgBDBDDBdB",
        ".B.B.B.B.B.",
    ]
    # Fix row 7 length to exact 11 chars: T g B D B D B D B d B
    rows[7] = "TgBDBDBDBdB"

    for dy, row in enumerate(rows):
        for dx, ch in enumerate(row):
            if ch != ".":
                c.px(x0 + dx, y0 + dy, legend[ch])


def draw_giant_ravioli_board():
    c = SpriteCanvas(32, 16)
    ink = PALETTE["ink"]
    dw = PALETTE["darkwood"]
    yel = PALETTE["yellow"]
    org = PALETTE["orange"]

    # Opaque contact shadow beneath board and short stub handle
    c.hline(3, 25, 15, ink[0])
    c.px(2, 15, ink[1])
    c.px(26, 15, ink[1])
    c.hline(27, 29, 12, ink[0])
    c.px(30, 11, ink[1])

    # --- Short dark serving board in 3/4 top-down view (x=1..30, y=5..14) ---
    # Main board top plane (x=1..26, y=5..12) with clipped 1px corners
    c.hline(2, 25, 5, dw[0])
    c.rect(1, 6, 26, 12, dw[3], dw[0])
    # Top-left lit bevel and subtle horizontal darkwood grain
    c.hline(2, 18, 6, dw[5])
    c.hline(19, 25, 6, dw[4])
    c.vline(2, 6, 11, dw[5])
    c.hline(4, 11, 8, dw[4])
    c.hline(14, 23, 9, dw[2])
    c.hline(3, 16, 10, dw[2])
    c.hline(18, 24, 11, dw[4])
    # Front top lip highlight (y=12)
    c.hline(2, 14, 12, dw[5])
    c.hline(15, 25, 12, dw[4])
    # Chunky front thickness of the dark wooden board (y=13..14)
    c.px(1, 13, dw[0])
    c.hline(2, 13, 13, dw[2])
    c.hline(14, 25, 13, dw[1])
    c.px(26, 13, dw[0])
    c.hline(2, 25, 14, dw[0])

    # Short stub paddle handle on right end (x=26..30, y=7..11)
    c.hline(26, 29, 7, dw[0])
    c.hline(26, 29, 8, dw[4])
    c.px(30, 8, dw[0])
    c.hline(26, 29, 9, dw[3])
    c.px(30, 9, dw[0])
    # Hanging hole in handle
    c.px(28, 8, dw[0])
    c.px(28, 9, dw[1])
    # Handle front thickness
    c.hline(26, 29, 10, dw[1])
    c.px(30, 10, dw[0])
    c.hline(26, 29, 11, dw[0])

    # --- Three overlapping palm-sized square dumplings ---
    # 1. Left ravioli (x=1..11, y=1..9)
    for sx in (2, 4, 6, 8, 10):
        c.px(sx, 10, dw[1])
    stamp_giant_ravioli(c, 1, 1)

    # Overlap shadow cast by Middle ravioli onto Left ravioli
    for sy in (3, 5, 7):
        c.px(7, sy, org[2])
        c.px(8, sy, yel[1])

    # 2. Middle ravioli (x=8..18, y=2..10)
    for sx in (9, 11, 13, 15, 17):
        c.px(sx, 11, dw[1])
    stamp_giant_ravioli(c, 8, 2)

    # Overlap shadow cast by Right ravioli onto Middle ravioli
    for sy in (3, 5, 7):
        c.px(14, sy, org[2])
        c.px(15, sy, yel[1])

    # 3. Right ravioli (x=15..25, y=2..10)
    for sx in (16, 18, 20, 22, 24):
        c.px(sx, 11, dw[1])
    stamp_giant_ravioli(c, 15, 2)

    return c.img


def draw_tavern_pipe_chair():
    c = SpriteCanvas(32, 32)
    ink = PALETTE["ink"]
    wood = PALETTE["wood"]
    fw = PALETTE["floorwood"]
    red = PALETTE["red"]
    yel = PALETTE["yellow"]
    kuro = PALETTE["kuro"]

    # --- 1. Opaque ground contact shadow (y=29..31) ---
    c.hline(6, 22, 29, ink[0])
    c.px(5, 29, ink[1])
    c.px(23, 29, ink[1])
    c.hline(5, 23, 30, ink[0])
    c.px(4, 30, ink[1])
    c.px(24, 30, ink[1])
    c.hline(8, 20, 31, ink[0])
    c.px(7, 31, ink[1])
    c.px(21, 31, ink[1])

    # --- 2. Curved stem rising behind the bowl as the backrest (y=1..17, x=6..28) ---
    # Upper arched backrest rail: flared dark pipe-mouthpiece bit (x=6..14),
    # brass ferrule collar (x=15..16), and curved briar-wood shank (x=17..28)
    # Row y=1
    c.hline(7, 8, 1, kuro[0])
    c.hline(11, 14, 1, kuro[0])
    c.hline(15, 16, 1, yel[0])
    c.hline(17, 21, 1, wood[0])

    # Row y=2
    c.px(6, 2, kuro[0])
    c.px(7, 2, kuro[5])
    c.px(8, 2, kuro[4])
    c.hline(9, 10, 2, kuro[0])
    c.hline(11, 13, 2, kuro[5])
    c.px(14, 2, kuro[4])
    c.px(15, 2, yel[5])
    c.px(16, 2, yel[4])
    c.hline(17, 20, 2, fw[5])
    c.px(21, 2, fw[4])
    c.hline(22, 23, 2, wood[0])

    # Row y=3
    c.px(6, 3, kuro[0])
    c.px(7, 3, kuro[4])
    c.hline(8, 10, 3, kuro[4])
    c.hline(11, 14, 3, kuro[3])
    c.px(15, 3, yel[4])
    c.px(16, 3, yel[3])
    c.hline(17, 21, 3, fw[4])
    c.hline(22, 23, 3, wood[5])
    c.px(24, 3, wood[4])
    c.px(25, 3, wood[0])

    # Row y=4
    c.px(6, 4, kuro[0])
    c.px(7, 4, kuro[2])
    c.hline(8, 11, 4, kuro[3])
    c.hline(12, 14, 4, kuro[2])
    c.px(15, 4, yel[3])
    c.px(16, 4, yel[2])
    c.hline(17, 22, 4, wood[5])
    c.hline(23, 24, 4, wood[4])
    c.px(25, 4, wood[3])
    c.px(26, 4, wood[0])

    # Row y=5
    c.px(6, 5, kuro[0])
    c.px(7, 5, kuro[1])
    c.hline(8, 10, 5, kuro[2])
    c.hline(11, 14, 5, kuro[1])
    c.px(15, 5, yel[2])
    c.px(16, 5, yel[1])
    c.hline(17, 20, 5, wood[2])
    c.hline(21, 23, 5, wood[4])
    c.hline(24, 25, 5, wood[3])
    c.px(26, 5, wood[2])
    c.px(27, 5, wood[0])

    # Row y=6
    c.hline(7, 8, 6, kuro[0])
    c.hline(9, 10, 6, kuro[1])
    c.hline(11, 14, 6, kuro[0])
    c.hline(15, 16, 6, yel[0])
    c.hline(17, 20, 6, wood[0])
    c.px(21, 6, wood[2])
    c.hline(22, 24, 6, wood[4])
    c.px(25, 6, wood[3])
    c.px(26, 6, wood[2])
    c.px(27, 6, wood[0])

    # Row y=7 (mouthpiece lower tip + rising outer right bend)
    c.hline(9, 10, 7, kuro[0])
    c.px(21, 7, wood[0])
    c.px(22, 7, fw[4])
    c.hline(23, 24, 7, wood[4])
    c.px(25, 7, wood[3])
    c.hline(26, 27, 7, wood[2])
    c.px(28, 7, wood[0])

    # Rows y=8..11 (sweeping outer-right stem bend)
    for sy in range(8, 12):
        c.px(22, sy, wood[0])
        c.px(23, sy, fw[4] if sy < 10 else wood[5])
        c.px(24, sy, wood[4])
        c.px(25, sy, wood[3])
        c.px(26, sy, wood[2])
        c.px(27, sy, wood[1])
        c.px(28, sy, wood[0])

    # Rows y=12..17 (lower shank curving inward behind the pipe bowl)
    c.px(21, 12, wood[0])
    c.px(22, 12, wood[5])
    c.hline(23, 24, 12, wood[4])
    c.px(25, 12, wood[3])
    c.px(26, 12, wood[2])
    c.px(27, 12, wood[1])
    c.px(28, 12, wood[0])

    c.px(20, 13, wood[0])
    c.hline(21, 23, 13, wood[4])
    c.px(24, 13, wood[3])
    c.px(25, 13, wood[2])
    c.px(26, 13, wood[1])
    c.px(27, 13, wood[0])

    c.hline(20, 23, 14, wood[3])
    c.px(24, 14, wood[2])
    c.px(25, 14, wood[1])
    c.px(26, 14, wood[0])
    c.px(27, 14, wood[0])

    c.hline(20, 23, 15, wood[2])
    c.hline(24, 25, 15, wood[1])
    c.px(26, 15, wood[0])

    c.hline(20, 24, 16, wood[1])
    c.px(25, 16, wood[0])

    # --- 3. Two short carved wooden feet beneath the bowl (y=26..30) ---
    # Left short foot (x=6..11, y=26..30)
    c.rect(6, 26, 11, 29, wood[3], wood[0])
    c.vline(7, 27, 28, fw[4])
    c.px(7, 29, wood[4])
    c.vline(8, 27, 29, wood[4])
    c.vline(9, 27, 29, wood[3])
    c.vline(10, 27, 29, wood[2])
    c.px(6, 29, wood[0])
    c.px(11, 29, wood[0])
    c.hline(7, 10, 30, wood[0])

    # Right short foot (x=17..22, y=26..30)
    c.rect(17, 26, 22, 29, wood[2], wood[0])
    c.vline(18, 27, 28, wood[4])
    c.px(18, 29, wood[3])
    c.vline(19, 27, 29, wood[3])
    c.vline(20, 27, 29, wood[2])
    c.vline(21, 27, 29, wood[1])
    c.hline(18, 21, 30, wood[0])

    # --- 4. Broad hollow pipe bowl & red-cushioned seat (x=3..25, y=12..28) ---
    bowl_spans = {
        12: (8, 20),
        13: (5, 23),
        14: (4, 24),
        15: (3, 25),
        16: (3, 25),
        17: (3, 25),
        18: (3, 25),
        19: (3, 25),
        20: (3, 25),
        21: (3, 25),
        22: (4, 24),
        23: (4, 24),
        24: (5, 23),
        25: (5, 23),
        26: (6, 22),
        27: (8, 20),
        28: (10, 18),
    }

    # Base wooden bowl silhouette & outline
    for y, (x0, x1) in bowl_spans.items():
        c.hline(x0, x1, y, wood[0])
        if y not in (12, 28):
            c.hline(x0 + 1, x1 - 1, y, wood[3])

    # Clean continuous outline along stepped curves of the bowl
    c.hline(5, 7, 13, wood[0])
    c.hline(21, 23, 13, wood[0])
    c.px(4, 14, wood[0])
    c.px(24, 14, wood[0])
    c.px(4, 23, wood[0])
    c.px(24, 23, wood[0])
    c.px(5, 25, wood[0])
    c.px(23, 25, wood[0])
    c.hline(6, 7, 26, wood[0])
    c.hline(21, 22, 26, wood[0])
    c.hline(8, 9, 27, wood[0])
    c.hline(19, 20, 27, wood[0])

    # 3/4 Top wooden bowl rim shading (y=13..20)
    c.hline(8, 13, 13, fw[5])
    c.hline(14, 17, 13, fw[4])
    c.hline(18, 20, 13, wood[5])

    # Left & right thick carved wooden bowl rim walls
    c.hline(5, 6, 14, fw[5])
    c.hline(22, 23, 14, wood[4])
    for ry in range(15, 19):
        c.px(4, ry, fw[5] if ry < 17 else fw[4])
        c.px(5, ry, fw[4] if ry < 18 else wood[5])
        c.px(23, ry, wood[4] if ry < 17 else wood[3])
        c.px(24, ry, wood[3] if ry < 17 else wood[2])

    # Front lip of the hollow wooden bowl rim (y=19..20)
    c.hline(4, 7, 19, fw[4])
    c.hline(21, 23, 19, wood[3])
    c.px(24, 19, wood[2])

    c.px(4, 20, wood[5])
    c.hline(5, 12, 20, fw[5])
    c.hline(13, 17, 20, fw[4])
    c.hline(18, 21, 20, wood[5])
    c.hline(22, 23, 20, wood[3])
    c.px(24, 20, wood[2])

    # Dark hollow inner pipe-bowl recess visible behind/around the red cushion (y=14..15)
    c.hline(7, 21, 14, wood[0])
    c.hline(8, 11, 14, wood[1])
    c.px(6, 15, wood[0])
    c.px(22, 15, wood[0])
    c.px(6, 16, wood[1])
    c.px(22, 16, wood[0])

    # Plump red-cushioned seat nestled inside the hollow bowl (x=6..22, y=14..19)
    c.hline(10, 18, 14, red[0])
    # y=15
    c.px(7, 15, red[0])
    c.hline(8, 10, 15, red[4])
    c.hline(11, 14, 15, red[5])
    c.hline(15, 18, 15, red[4])
    c.hline(19, 20, 15, red[3])
    c.px(21, 15, red[0])
    # y=16 (with two upholstery button tufts)
    c.px(6, 16, red[0])
    c.px(7, 16, red[3])
    c.hline(8, 9, 16, red[5])
    c.px(10, 16, red[5])
    c.px(11, 16, red[1])  # left button tuft dimple
    c.hline(12, 15, 16, red[4])
    c.px(16, 16, red[4])
    c.px(17, 16, red[0])  # right button tuft dimple
    c.hline(18, 19, 16, red[3])
    c.hline(20, 21, 16, red[2])
    c.px(22, 16, red[0])
    # y=17
    c.px(6, 17, red[0])
    c.hline(7, 10, 17, red[4])
    c.px(11, 17, red[2])  # subtle tuft fold
    c.hline(12, 16, 17, red[3])
    c.px(17, 17, red[1])  # subtle tuft fold
    c.hline(18, 20, 17, red[2])
    c.px(21, 17, red[1])
    c.px(22, 17, red[0])
    # y=18
    c.px(7, 18, red[0])
    c.hline(8, 12, 18, red[3])
    c.hline(13, 17, 18, red[2])
    c.hline(18, 20, 18, red[1])
    c.px(21, 18, red[0])
    # y=19 (cushion tucking cleanly behind the front wooden rim)
    c.hline(8, 20, 19, red[0])

    # Bulbous wooden pipe bowl front face / belly volume & briar wood grain (y=21..27)
    # y=21
    c.hline(4, 5, 21, wood[5])
    c.hline(6, 9, 21, fw[5])
    c.hline(10, 13, 21, fw[4])
    c.hline(14, 17, 21, wood[5])
    c.hline(18, 20, 21, wood[3])
    c.hline(21, 22, 21, wood[2])
    c.px(23, 21, wood[1])
    c.px(24, 21, wood[2])  # subtle cylindrical rim bounce

    # y=22
    c.px(5, 22, wood[5])
    c.hline(6, 8, 22, fw[5])
    c.hline(9, 12, 22, fw[4])
    c.hline(13, 16, 22, wood[5])
    c.hline(17, 19, 22, wood[3])
    c.hline(20, 21, 22, wood[2])
    c.px(22, 22, wood[1])
    c.px(23, 22, wood[2])
    # Curved briar grain accent
    c.hline(11, 12, 22, fw[3])

    # y=23
    c.px(5, 23, wood[4])
    c.hline(6, 10, 23, fw[4])
    c.hline(11, 15, 23, wood[5])
    c.hline(16, 18, 23, wood[3])
    c.hline(19, 21, 23, wood[2])
    c.hline(22, 23, 23, wood[1])
    c.hline(13, 15, 23, wood[4])

    # y=24
    c.hline(6, 10, 24, wood[5])
    c.hline(11, 14, 24, wood[4])
    c.hline(15, 18, 24, wood[3])
    c.hline(19, 20, 24, wood[2])
    c.hline(21, 22, 24, wood[1])
    c.hline(8, 10, 24, fw[3])

    # y=25
    c.hline(6, 9, 25, wood[4])
    c.hline(10, 14, 25, wood[3])
    c.hline(15, 18, 25, wood[2])
    c.hline(19, 22, 25, wood[1])

    # y=26
    c.hline(8, 11, 26, wood[3])
    c.hline(12, 16, 26, wood[2])
    c.hline(17, 20, 26, wood[1])

    # y=27
    c.hline(10, 13, 27, wood[2])
    c.hline(14, 18, 27, wood[1])

    return c.img


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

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
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-loaf-end-bookends", (32, 16), draw_loaf_end_bookends()),
        ("fa-giant-ravioli-board", (32, 16), draw_giant_ravioli_board()),
        ("fa-tavern-pipe-chair", (32, 32), draw_tavern_pipe_chair()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()