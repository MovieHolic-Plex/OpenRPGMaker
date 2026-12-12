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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}
TRANSPARENT = (0, 0, 0, 0)


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.draw = ImageDraw.Draw(self.img)
        self.pix = self.img.load()

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = color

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

    def box(self, x1, y1, x2, y2, outline_color, fill_color=None):
        self.draw.rectangle([x1, y1, x2, y2], fill=fill_color, outline=outline_color)


def draw_foldout_map_chair():
    c = SpriteCanvas(48, 32)
    W = PAL["wood"]
    DW = PAL["darkwood"]
    BL = PAL["blue"]
    CR = PAL["cream"]
    YL = PAL["yellow"]
    MS = PAL["moss"]
    RD = PAL["red"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow under chair and unfolded right tray
    c.hline(4, 38, 30, SH[1])
    c.hline(2, 40, 29, SH[1])
    c.hline(3, 25, 29, SH[0])
    c.hline(26, 36, 29, SH[0])
    c.rect(3, 27, 24, 28, SH[0])
    c.px(2, 28, SH[1])
    c.px(25, 28, SH[1])

    # 2. Rear chair legs peeking in 3/4 depth
    c.rect(5, 24, 7, 27, DW[1])
    c.vline(5, 24, 27, DW[0])
    c.vline(7, 24, 27, DW[0])
    c.rect(17, 24, 19, 27, DW[1])
    c.vline(17, 24, 27, DW[0])
    c.vline(19, 24, 27, DW[0])

    # 3. Square walnut backrest (x=3..23, y=1..13)
    # Left & right square finial posts and top rail plane
    c.box(3, 1, 6, 12, W[0], W[3])
    c.hline(4, 5, 2, W[5])
    c.hline(4, 5, 3, W[4])
    c.px(4, 2, W[6])
    c.vline(4, 4, 11, W[4])
    c.vline(5, 4, 11, W[3])

    c.box(20, 1, 23, 11, W[0], W[2])
    c.vline(23, 1, 11, DW[0])
    c.hline(21, 22, 2, W[5])
    c.hline(21, 22, 3, W[4])
    c.vline(21, 4, 10, W[3])
    c.vline(22, 4, 10, W[2])

    # Top plane of horizontal backrest rail (y=2..4)
    c.hline(6, 20, 2, W[0])
    c.hline(6, 15, 3, W[5])
    c.hline(16, 20, 3, W[4])
    c.hline(6, 17, 4, W[4])
    c.hline(18, 20, 4, W[3])
    c.hline(6, 20, 5, W[2])

    # Recessed walnut backrest panel (x=6..20, y=6..12)
    c.rect(6, 6, 20, 12, W[3])
    c.hline(6, 20, 6, W[1])
    c.vline(6, 6, 12, W[1])
    c.vline(20, 7, 11, W[4])
    # Subtle vertical walnut wood grain
    for gx in (8, 12, 16):
        c.vline(gx, 7, 10, W[4])
    for gx in (10, 14, 18):
        c.vline(gx, 8, 11, W[2])

    # 4. Blue padded seat visible on the left (x=6..20, y=12..21)
    # 3/4 top cushion plane (y=12..18)
    c.hline(6, 20, 12, BL[0])
    c.hline(6, 19, 13, BL[2])
    c.hline(17, 19, 13, BL[1])
    c.rect(6, 14, 19, 18, BL[3])
    c.rect(7, 14, 16, 17, BL[4])
    c.rect(8, 15, 14, 16, BL[5])
    # Cushion piping highlight & tuft dimples
    c.hline(7, 15, 18, BL[4])
    c.px(10, 15, BL[2])
    c.px(11, 16, BL[5])
    c.px(15, 15, BL[2])
    c.px(18, 14, BL[2])
    c.vline(19, 13, 19, BL[1])  # Cast shadow from right tray overhang

    # Cushion front face thickness (y=19..21)
    c.hline(6, 14, 19, BL[3])
    c.hline(15, 19, 19, BL[2])
    c.hline(6, 12, 20, BL[2])
    c.hline(13, 19, 20, BL[1])
    c.hline(6, 19, 21, BL[0])

    # 5. Walnut front seat apron & front legs
    c.hline(6, 14, 22, W[3])
    c.hline(15, 20, 22, W[2])
    c.hline(6, 13, 23, W[2])
    c.hline(14, 20, 23, W[1])
    c.hline(6, 20, 24, DW[0])

    # Left armrest (3/4 top plane y=9..17, front block y=18..20)
    c.box(2, 9, 6, 20, W[0], W[4])
    c.vline(3, 10, 16, W[5])
    c.hline(3, 5, 17, W[6])
    c.px(5, 17, W[5])
    c.hline(3, 5, 18, W[3])
    c.hline(3, 5, 19, W[2])
    c.hline(2, 6, 20, DW[0])

    # Front-left walnut leg (x=3..6, y=21..29)
    c.box(3, 21, 6, 29, W[0], W[2])
    c.vline(6, 21, 29, DW[0])
    c.hline(3, 6, 29, DW[0])
    c.vline(4, 21, 28, W[4])
    c.vline(5, 21, 28, W[2])
    c.px(4, 28, W[3])

    # Front-right walnut leg under unfolded tray (x=20..23, y=22..29)
    c.box(20, 22, 23, 29, W[0], W[1])
    c.vline(23, 22, 29, DW[0])
    c.hline(20, 23, 29, DW[0])
    c.vline(21, 24, 28, W[3])
    c.vline(22, 24, 28, W[1])
    c.hline(21, 22, 23, DW[1])  # Shadow directly under tray

    # 6. Foldout diagonal walnut support brace under the cantilevered tray
    brace_pts = [
        (24, 27), (25, 27), (26, 26), (27, 26), (28, 26),
        (29, 25), (30, 25), (31, 25), (32, 24), (33, 24), (34, 24), (35, 23)
    ]
    for bx, by in brace_pts:
        c.px(bx, by - 1, W[0])
        c.px(bx, by, W[3])
        c.px(bx, by + 1, DW[0])
    c.rect(35, 23, 39, 24, W[2])
    c.hline(35, 39, 25, DW[0])
    c.vline(40, 23, 24, DW[0])
    c.px(24, 27, YL[3])  # Brass pivot pin

    # 7. Broad unfolded walnut side tray over right arm (x=19..45, y=8..23)
    # Tray top plane (y=8..20)
    c.hline(20, 44, 8, W[0])
    c.vline(19, 9, 22, W[0])
    c.vline(45, 9, 22, DW[0])
    c.rect(20, 9, 44, 20, W[4])
    c.hline(20, 34, 9, W[5])
    c.vline(20, 9, 19, W[5])
    c.hline(20, 44, 20, W[5])
    c.hline(38, 44, 20, W[4])
    c.vline(44, 10, 19, W[3])

    # Tray front edge thickness (y=21..23)
    c.hline(20, 33, 21, W[3])
    c.hline(34, 44, 21, W[2])
    c.hline(20, 30, 22, W[2])
    c.hline(31, 44, 22, W[1])
    c.hline(20, 44, 23, DW[0])

    # Right backrest corner joint & foldout seam + brass hinges over right arm
    c.hline(20, 23, 8, W[2])
    c.vline(21, 9, 20, W[1])  # Fold seam over right arm
    for hy in (11, 17):
        c.px(20, hy, YL[4])
        c.px(21, hy, YL[2])
        c.px(22, hy, YL[5])
        c.px(20, hy + 1, YL[1])
        c.px(22, hy + 1, YL[3])

    # 8. Cream map spread across the tray (x=23..42, y=10..22)
    # Subtle drop shadow of map on walnut tray
    c.vline(43, 11, 20, W[2])
    c.hline(25, 41, 23, DW[0])

    # Main flat map sheet on tray top (x=23..42, y=10..20)
    c.box(23, 10, 42, 20, CR[1], CR[5])
    c.hline(24, 33, 10, CR[2])
    c.vline(23, 10, 19, CR[2])
    c.vline(42, 11, 20, CR[0])
    c.rect(24, 11, 31, 15, CR[6])
    c.rect(36, 15, 41, 19, CR[4])

    # Front draped map edge overhanging the tray lip by 2px (x=25..40, y=20..22)
    c.hline(26, 39, 20, CR[6])
    c.hline(26, 35, 21, CR[4])
    c.hline(36, 39, 21, CR[3])
    c.hline(25, 40, 22, CR[0])
    c.px(25, 21, CR[1])
    c.px(40, 21, CR[0])

    # Fold crease lines on the map
    c.vline(30, 11, 19, CR[4])
    c.px(30, 21, CR[3])
    c.vline(36, 11, 19, CR[3])
    c.px(36, 21, CR[2])

    # Cartography details: winding blue river, moss islands, dotted route, red mark
    river = [(27, 11), (28, 12), (28, 13), (29, 14), (31, 15), (32, 16), (32, 17), (31, 18), (31, 19)]
    for rx, ry in river:
        c.px(rx, ry, BL[4] if ry < 15 else BL[3])
    c.px(29, 13, BL[5])

    # Green terrain patches
    c.rect(25, 13, 26, 15, MS[4])
    c.px(26, 15, MS[3])
    c.rect(34, 12, 37, 13, MS[4])
    c.hline(35, 38, 14, MS[3])

    # Dotted trail & red X destination
    for tx, ty in [(33, 16), (35, 17), (37, 17)]:
        c.px(tx, ty, CR[1])
    c.px(39, 16, RD[3])
    c.px(38, 15, RD[2])
    c.px(40, 17, RD[2])
    c.px(38, 17, RD[3])
    c.px(40, 15, RD[3])
    # Tiny compass cross in lower-left of map
    c.px(26, 18, CR[1])
    c.px(25, 18, CR[2])
    c.px(27, 18, CR[2])
    c.px(26, 17, CR[2])
    c.px(26, 19, CR[2])

    return c.img


def draw_ring_handled_folio():
    c = SpriteCanvas(32, 32)
    OAK = PAL["cedar"]
    RD = PAL["red"]
    CR = PAL["cream"]
    YL = PAL["yellow"]
    SH = PAL["asphalt"]

    # 1. Soft opaque contact shadow under low oak block and leaning folio
    c.rect(2, 24, 9, 25, SH[0])
    c.px(1, 24, SH[1])
    c.hline(2, 9, 26, SH[1])

    c.hline(9, 28, 30, SH[1])
    c.rect(8, 28, 29, 29, SH[0])
    c.px(7, 28, SH[1])
    c.px(7, 29, SH[1])
    c.px(30, 27, SH[1])
    c.px(30, 28, SH[1])

    # 2. Low oak block behind and extending to the left (x=1..16, y=11..24)
    # 3/4 top plane of oak block (y=11..16)
    c.hline(2, 14, 11, OAK[0])
    c.vline(1, 12, 23, OAK[0])
    c.rect(2, 12, 12, 16, OAK[5])
    c.hline(2, 7, 12, OAK[6])
    c.vline(2, 12, 16, OAK[6])
    c.hline(2, 7, 16, OAK[6])
    c.hline(3, 7, 14, OAK[4])  # Oak top grain line
    # Cast shadow on oak top plane next to leaning folio
    c.vline(7, 12, 16, OAK[3])
    c.vline(8, 12, 16, OAK[2])

    # Front face of low oak block (y=17..24)
    c.rect(2, 17, 10, 23, OAK[3])
    c.hline(2, 6, 17, OAK[4])
    c.hline(2, 5, 19, OAK[4])
    c.hline(3, 6, 21, OAK[2])
    c.hline(2, 7, 23, OAK[2])
    c.vline(7, 17, 23, OAK[2])
    c.vline(8, 17, 23, OAK[1])
    c.hline(2, 9, 24, OAK[0])

    # 3. Large square red folio leaning back against the oak block (x=8..30, y=7..28)
    # Back red cover board edge visible behind cream pages on the right (x=30, y=8..25)
    c.vline(29, 8, 9, RD[0])
    c.vline(30, 9, 25, RD[0])
    c.vline(29, 10, 25, RD[1])
    c.px(30, 26, SH[0])

    # Band of cream pages visible on the right (x=27..29, y=9..27)
    # Top edge of cream page sheaf (3/4 top plane peek)
    c.hline(26, 28, 8, CR[0])
    c.hline(26, 28, 9, CR[6])
    c.hline(27, 29, 10, CR[5])
    # Right side vertical band of cream pages (3px wide!)
    c.vline(27, 10, 27, CR[5])
    c.vline(28, 10, 26, CR[4])
    c.vline(29, 10, 25, CR[3])
    # Fine horizontal page-layer striations
    for py in (12, 15, 18, 21, 24):
        c.px(27, py, CR[4])
        c.px(28, py, CR[2])
        c.px(29, py, CR[1])
    # Bottom outline of stepped page block (showing backward lean angle)
    c.px(27, 28, CR[0])
    c.px(28, 27, CR[0])
    c.px(29, 26, CR[0])

    # Rounded thick top spine of the red folio (x=8..27, y=7..10)
    c.hline(9, 26, 7, RD[0])
    c.hline(9, 19, 8, RD[5])
    c.hline(20, 26, 8, RD[4])
    c.hline(9, 21, 9, RD[4])
    c.hline(22, 26, 9, RD[3])
    c.hline(9, 22, 10, RD[5])  # Specular shoulder highlight between spine & front cover
    c.hline(23, 25, 10, RD[4])
    # Raised bookbinding spine ribs across top spine
    for rx in (11, 18, 24):
        c.vline(rx, 8, 9, RD[5])
        c.vline(rx + 1, 8, 9, RD[2])

    # Large square front red cover (x=8..26, y=10..28 -> 19x19 square)
    c.vline(8, 8, 27, RD[0])
    c.vline(26, 9, 27, RD[0])
    c.hline(9, 26, 28, RD[0])

    c.rect(9, 11, 25, 27, RD[3])
    # Top-left directional lighting across leaning cover plane
    c.rect(9, 11, 18, 13, RD[4])
    c.vline(9, 11, 21, RD[4])
    c.px(9, 11, RD[5])
    c.px(10, 11, RD[5])
    # Lower-right shading
    c.rect(18, 20, 25, 27, RD[2])
    c.hline(12, 25, 26, RD[2])
    c.hline(9, 25, 27, RD[1])
    c.vline(25, 15, 27, RD[1])
    c.vline(24, 21, 26, RD[2])

    # Inset tooled square leather frame & center diamond medallion
    c.hline(11, 23, 13, RD[1])
    c.vline(11, 13, 25, RD[1])
    c.hline(11, 23, 25, RD[2])
    c.vline(23, 13, 25, RD[2])
    c.hline(12, 22, 14, RD[4])
    c.vline(12, 14, 24, RD[4])
    c.hline(12, 17, 14, RD[5])

    # Embossed center medallion on red leather
    c.px(17, 17, RD[1])
    c.hline(16, 18, 18, RD[1])
    c.hline(15, 19, 19, RD[2])
    c.hline(16, 18, 20, RD[4])
    c.px(17, 18, RD[5])
    c.px(17, 19, RD[4])
    c.px(17, 21, RD[4])

    # 4. Thick brass carrying loop above its spine (x=13..23, y=1..8)
    # Brass mounting collars riveted to the spine
    c.box(13, 7, 15, 8, YL[0], YL[4])
    c.px(14, 8, YL[5])
    c.px(15, 8, YL[2])
    c.box(21, 7, 23, 8, YL[0], YL[3])
    c.px(22, 8, YL[4])
    c.px(23, 8, YL[1])

    # Outer & inner silhouette of thick arched brass loop
    c.hline(15, 21, 1, YL[0])
    c.px(14, 2, YL[0])
    c.px(22, 2, YL[0])
    c.vline(13, 3, 7, YL[0])
    c.vline(23, 3, 7, YL[0])

    # Top thick brass arch bar (2px thick: y=2..3)
    c.hline(15, 18, 2, YL[5])
    c.hline(19, 21, 2, YL[4])
    c.hline(14, 17, 3, YL[4])
    c.hline(18, 20, 3, YL[3])
    c.hline(21, 22, 3, YL[2])

    # Left thick brass vertical limb (x=14..15) & inner outline (x=16)
    c.vline(14, 4, 7, YL[5])
    c.px(14, 7, YL[4])
    c.vline(15, 4, 7, YL[3])
    c.vline(16, 4, 6, YL[0])

    # Right thick brass vertical limb (x=21..22) & inner outline (x=20)
    c.vline(20, 4, 6, YL[0])
    c.vline(21, 4, 7, YL[3])
    c.px(21, 4, YL[4])
    c.vline(22, 4, 7, YL[2])
    c.px(22, 7, YL[1])

    # Inner arch outline & guaranteed transparent hole inside loop
    c.hline(16, 20, 4, YL[0])
    c.hline(16, 20, 7, RD[0])
    for hx in range(17, 20):
        for hy in range(5, 7):
            c.px(hx, hy, TRANSPARENT)

    return c.img


def draw_scroll_end_bookends():
    c = SpriteCanvas(48, 32)
    WH = PAL["white"]
    CN = PAL["concrete"]
    GR = PAL["green"]
    FL = PAL["foliage"]
    MD = PAL["midori"]
    CR = PAL["cream"]
    YL = PAL["yellow"]
    SH = PAL["asphalt"]

    # 1. Grounded contact shadow across base of bookends & volumes
    c.hline(4, 43, 30, SH[1])
    c.hline(3, 44, 29, SH[0])
    c.px(2, 29, SH[1])
    c.px(45, 29, SH[1])
    c.px(14, 30, TRANSPARENT)
    c.px(33, 30, TRANSPARENT)

    # 2. Three upright green volumes in center (x=15..32)
    def draw_green_volume(x1, x2, y_top, ramp, bands, has_plaque=False):
        # 3/4 top plane showing cover board rims and recessed cream page block
        c.hline(x1, x2, y_top, ramp[0])
        top_h = 5
        y_spine_lip = y_top + top_h
        for ty in range(y_top + 1, y_spine_lip):
            c.px(x1, ty, ramp[0])
            c.px(x2, ty, ramp[0])
            c.px(x1 + 1, ty, CR[5] if ty > y_top + 1 else CR[3])
            c.px(x1 + 2, ty, CR[6] if ty > y_top + 1 else CR[4])
            c.px(x1 + 3, ty, CR[4] if ty > y_top + 1 else CR[3])
            c.px(x1 + 4, ty, CR[3] if ty > y_top + 1 else CR[2])

        # Rounded spine upper rim
        c.px(x1, y_spine_lip, ramp[0])
        c.px(x1 + 1, y_spine_lip, ramp[5])
        c.px(x1 + 2, y_spine_lip, ramp[5])
        c.px(x1 + 3, y_spine_lip, ramp[4])
        c.px(x1 + 4, y_spine_lip, ramp[3])
        c.px(x2, y_spine_lip, ramp[0])

        # Upright rounded spine front face (y_spine_lip+1 .. 28)
        for sy in range(y_spine_lip + 1, 28):
            c.px(x1, sy, ramp[0])
            c.px(x1 + 1, sy, ramp[4] if sy < 19 else ramp[3])
            c.px(x1 + 2, sy, ramp[3] if sy < 15 else ramp[3])
            c.px(x1 + 3, sy, ramp[2])
            c.px(x1 + 4, sy, ramp[1])
            c.px(x2, sy, ramp[0])
        c.hline(x1 + 1, x1 + 2, y_spine_lip + 1, ramp[4])

        # Brass horizontal spine bands
        for by in bands:
            c.px(x1 + 1, by, YL[5])
            c.px(x1 + 2, by, YL[4])
            c.px(x1 + 3, by, YL[3])
            c.px(x1 + 4, by, YL[2])
            c.hline(x1 + 1, x1 + 4, by + 1, ramp[1])

        if has_plaque:
            py = y_spine_lip + 6
            c.px(x1 + 2, py, CR[5])
            c.px(x1 + 3, py, CR[4])
            c.px(x1 + 2, py + 1, CR[4])
            c.px(x1 + 3, py + 1, CR[3])

        c.hline(x1, x2, 28, ramp[0])

    # Volume 1 (Left, emerald green, x=15..20, y=4..28)
    draw_green_volume(15, 20, 4, GR, [13, 23], has_plaque=False)
    # Volume 2 (Middle, slightly taller forest foliage green, x=21..26, y=2..28)
    draw_green_volume(21, 26, 2, FL, [11, 18, 24], has_plaque=True)
    # Volume 3 (Right, sage midori green, x=27..32, y=4..28)
    draw_green_volume(27, 32, 4, MD, [14, 22], has_plaque=False)

    # 3. Two chunky white stone bookends curling inward like rolled parchment
    # Spiral front-face template for Left Bookend (x=2..14, y=13..28):
    # 'O' = outer outline, 'G' = dark carved spiral groove, 'S' = white stone ribbon
    # Continuous 2px-thick stone ribbon rolls up outer edge, curls inward over top
    # toward the green volumes, and spirals cleanly into the center eye!
    left_spiral_rows = [
        "OWSSSSSSSSSSO",  # y=13: outer top arch
        "OSSSSSSSSSSSO",  # y=14: outer top arch (2px thick)
        "OSSGGGGGGGSSO",  # y=15: top spiral groove
        "OSSGSSSSSGSSO",  # y=16: inner top arch
        "OSSGSSSSSGSSO",  # y=17: inner top arch (2px thick)
        "OSSGSSSSSGSSO",  # y=18: core transition
        "OSSGSSGSSSSSO",  # y=19: wait -> keep x=11 as right groove!
    ]
    # Exact verified 13-col x 16-row inward-curling spiral map (cols 0..12 -> x=2..14)
    left_front_map = [
        "OSSSSSSSSSSSO",  # y=13
        "OSSSSSSSSSSSO",  # y=14
        "OSSGGGGGGGSSO",  # y=15 (G at rel x=3..9 -> abs x=5..11)
        "OSSGSSSSSGSSO",  # y=16 (G at rel x=3, 9)
        "OSSGSSSSSGSSO",  # y=17 (G at rel x=3, 9)
        "OSSGSSSSSGSSO",  # y=18 (G at rel x=3, 9)
        "OSSGSSGSSGSSO",  # y=19 (G at rel x=3, 6, 9; central core at rel x=7..8!)
        "OSSGSSGSSGSSO",  # y=20 (G at rel x=3, 6, 9)
        "OSSGSSSGGGSSO",  # y=21 (G at rel x=3, and 7..9 connecting eye to right groove!)
        "OSSGSSSSSSSSO",  # y=22 (G at rel x=3; 2px stone turns from right wall to inner left)
        "OSSGSSSSSSSSO",  # y=23 (G at rel x=3)
        "OSSSGGGGGGGGO",  # y=24 (G at rel x=4..11 separating scroll belly from flat base)
        "OSSSSSSSSSSSO",  # y=25 (top lip of stone plinth base)
        "OSSSSSSSSSSSO",  # y=26 (stone plinth body)
        "OSSSSSSSSSSSO",  # y=27 (stone plinth lower)
        "OOOOOOOOOOOOO",  # y=28 (bottom outline)
    ]

    def render_stone_bookend(x_start, mirror=False):
        # A. 3/4 Top Plane of rolled white stone cylinder (y=6..12)
        # Cylinder back curve narrows slightly at y=6..8
        top_spans = {
            6: (3, 10),
            7: (2, 11),
            8: (1, 11),
            9: (1, 12),
            10: (0, 12),
            11: (0, 12),
            12: (0, 12),
        }
        for y in range(6, 13):
            ra, rb = top_spans[y]
            if mirror:
                xa, xb = 12 - rb, 12 - ra
            else:
                xa, xb = ra, rb
            for rx in range(xa, xb + 1):
                ax = x_start + rx
                if y == 6 or rx == xa or rx == xb:
                    # Top-left lit outline uses white[0], right/shadowed uses concrete[0]
                    col = WH[0] if (y == 6 or rx == xa) else CN[0]
                    c.px(ax, y, col)
                else:
                    # Curved cylinder top shading with top-left light
                    if y in (8, 9) and rx <= xa + 7:
                        col = WH[6]
                    elif y in (7, 8, 9, 10):
                        col = WH[5] if rx <= xa + 8 else WH[4]
                    elif y == 11:
                        col = WH[4] if rx <= xa + 8 else WH[3]
                    else:  # y == 12 bevel crease above front spiral rim
                        col = WH[3] if rx <= xa + 7 else WH[2]
                    c.px(ax, y, col)

        # Subtle carved stone texture / receding roll seam on top cylinder
        if not mirror:
            c.px(x_start + 5, 10, WH[4])
            c.px(x_start + 9, 9, WH[4])
            c.vline(x_start + 10, 8, 11, WH[3])
        else:
            c.px(x_start + 4, 10, WH[4])
            c.px(x_start + 8, 9, WH[4])
            c.vline(x_start + 2, 8, 11, WH[5])

        # B. Front Spiral Face (y=13..28) with consistent top-left directional lighting
        grid = []
        for row in left_front_map:
            grid.append(row[::-1] if mirror else row)

        def cell_at(cx, cy):
            if 0 <= cy < len(grid) and 0 <= cx < 13:
                return grid[cy][cx]
            return "O"

        for ry, row in enumerate(grid):
            ay = 13 + ry
            for rx, ch in enumerate(row):
                ax = x_start + rx
                if ch == "O":
                    # Dark stone outline: lighter slate white[0] on top-left, deep concrete[0] on right/bottom
                    if ry == 15 or rx == 12:
                        c.px(ax, ay, CN[0])
                    elif rx == 0 and ry < 10:
                        c.px(ax, ay, WH[0])
                    else:
                        c.px(ax, ay, CN[1])
                elif ch == "G":
                    # Deep carved spiral groove
                    above = cell_at(rx, ry - 1)
                    if above == "S":
                        c.px(ax, ay, CN[0])  # Cast shadow under overhanging upper stone coil
                    else:
                        c.px(ax, ay, CN[1])
                else:
                    # 'S' = chunky white stone surface shaded by local normal + top-left light
                    above = cell_at(rx, ry - 1)
                    left = cell_at(rx - 1, ry)
                    below = cell_at(rx, ry + 1)
                    right = cell_at(rx + 1, ry)

                    if ry == 0:
                        # Top front arch catching direct top-left light
                        col = WH[6] if rx <= 8 else (WH[5] if rx <= 10 else WH[3])
                    elif ry == 12:
                        # Top ledge of flat plinth base (y=25)
                        col = WH[6] if rx <= 8 else WH[5]
                    elif ry == 13:
                        col = WH[4] if rx <= 9 else WH[3]
                    elif ry == 14:
                        col = WH[3] if rx <= 7 else WH[2]
                    else:
                        top_lit = above in ("G", "O")
                        left_lit = left in ("G", "O")
                        bot_shd = below in ("G", "O")
                        rgt_shd = right in ("G", "O")

                        if top_lit and not rgt_shd:
                            col = WH[6]
                        elif left_lit and ry < 9:
                            col = WH[6] if rx < 7 else WH[5]
                        elif top_lit or left_lit:
                            col = WH[5]
                        elif bot_shd and rgt_shd:
                            col = WH[2]
                        elif bot_shd or rgt_shd or rx >= 10:
                            col = WH[3]
                        else:
                            col = WH[4]
                    c.px(ax, ay, col)

        # Smooth corner shading & stone chisel highlights on spiral core
        if not mirror:
            c.px(x_start + 3, 15, WH[3])   # Soft curve turn top-left
            c.px(x_start + 9, 15, WH[3])   # Soft curve turn top-right
            c.px(x_start + 3, 24, WH[3])   # Outer bottom-left curve transition
            c.px(x_start + 6, 21, WH[3])   # Inner spiral eye turn
            c.px(x_start + 7, 19, WH[6])   # Gleaming highlight on spiral eye core
            c.px(x_start + 13, 12, TRANSPARENT) if False else None
            # Cast shadow on bookend right edge where it presses against Volume 1
            c.vline(x_start + 11, 14, 23, WH[2])
        else:
            c.px(x_start + 9, 15, WH[3])
            c.px(x_start + 3, 15, WH[3])
            c.px(x_start + 9, 24, WH[2])
            c.px(x_start + 6, 21, WH[3])
            c.px(x_start + 4, 19, WH[6])   # Gleaming highlight on right spiral eye core
            # Bright catchlight on inner left edge facing top-left light next to Volume 3
            c.vline(x_start + 1, 14, 22, WH[5])

    # Left bookend (x=2..14) curls clockwise inward; Right bookend (x=33..45) curls counter-clockwise inward
    render_stone_bookend(2, mirror=False)
    render_stone_bookend(33, mirror=True)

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
        if a == 255 and (r, g, b) not in VALID_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(
                f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
            )


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-foldout-map-chair", (48, 32), draw_foldout_map_chair()),
        ("fa-ring-handled-folio", (32, 32), draw_ring_handled_folio()),
        ("fa-scroll-end-bookends", (48, 32), draw_scroll_end_bookends()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()