import math
import os
from pathlib import Path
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


PAL = {name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {
    (r, g, b)
    for shades in PAL.values()
    for (r, g, b, _) in shades
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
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
        if fill is not None:
            self.draw.rectangle([x0, y0, x1, y1], fill=fill)
        if outline is not None:
            self.draw.rectangle([x0, y0, x1, y1], outline=outline)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_sprite(img, expected_w, expected_h, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != (expected_w, expected_h):
        raise ValueError(f"{sprite_id}: expected {(expected_w, expected_h)}, got {img.size}")
    pix = img.load()
    for y in range(expected_h):
        for x in range(expected_w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette color {(r, g, b)} at ({x}, {y})")


def draw_lamp_lighter_statue():
    c = PixelCanvas(32, 48)
    st = PAL["stone"]
    ch = PAL["cha"]
    orng = PAL["orange"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under square plinth
    c.hline(5, 24, 46, ink[0])
    c.px(4, 46, pav[0])
    c.px(25, 46, pav[0])
    c.hline(3, 26, 45, ink[0])
    c.px(2, 45, pav[0])
    c.px(27, 45, pav[0])
    c.px(2, 44, pav[0])
    c.px(27, 44, pav[0])

    # 2. Square limestone plinth in 3/4 top-down view (top plane y=30..36, front face y=37..44)
    # Top square plane
    c.rect(4, 30, 25, 36, fill=st[5], outline=st[0])
    c.hline(5, 22, 31, st[6])
    c.vline(5, 31, 35, st[6])
    c.rect(21, 32, 24, 36, fill=st[4])
    # Subtle inner engraved square border on top surface
    c.hline(6, 23, 32, st[4])
    c.vline(6, 32, 35, st[4])
    c.vline(23, 32, 35, st[3])
    c.px(7, 35, st[6])
    c.px(22, 33, st[3])

    # Upper cornice lip (y=37) and under-shadow (y=38)
    c.hline(4, 19, 37, st[6])
    c.hline(20, 25, 37, st[5])
    c.px(3, 37, st[0])
    c.px(26, 37, st[0])
    c.hline(4, 20, 38, st[2])
    c.hline(21, 25, 38, st[1])
    c.px(3, 38, st[0])
    c.px(26, 38, st[0])

    # Front carved vertical face of plinth (y=39..43)
    c.rect(4, 39, 25, 43, fill=st[3], outline=st[0])
    c.vline(5, 39, 42, st[5])
    c.vline(6, 39, 42, st[4])
    c.rect(22, 39, 24, 42, fill=st[2])
    c.vline(24, 39, 42, st[1])

    # Recessed front carved relief panel
    c.rect(7, 40, 21, 42, fill=st[2])
    c.hline(7, 21, 40, st[1])
    c.vline(7, 40, 42, st[1])
    c.hline(8, 21, 42, st[4])
    # Small carved stone flame/emblem & masonry cracks on plinth front
    c.px(14, 41, st[5])
    c.px(15, 41, st[4])
    c.px(11, 41, st[3])
    c.px(18, 41, st[1])
    c.px(19, 39, st[2])

    # Stepped plinth base molding (y=43..44)
    c.hline(4, 18, 43, st[5])
    c.hline(19, 25, 43, st[3])
    c.px(3, 43, st[0])
    c.px(26, 43, st[0])
    c.px(13, 43, st[2])
    c.hline(4, 17, 44, st[3])
    c.hline(18, 25, 44, st[2])
    c.px(13, 44, st[1])
    c.px(3, 44, st[0])
    c.px(26, 44, st[0])
    c.hline(4, 25, 45, st[0])

    # Cast shadow of priestess onto plinth top plane (bottom-right)
    c.hline(9, 22, 35, st[2])
    c.hline(17, 22, 34, st[2])
    c.px(21, 33, st[2])
    c.px(22, 34, st[1])
    c.hline(15, 21, 35, st[1])

    # 3. Limestone Priestess Statue (standing centered on plinth top plane, hem at y=34)
    # Flowing pleated skirt & robe (y=21..34, x=8..20)
    for y in range(21, 35):
        half_expand = 1 if y >= 28 else 0
        x0 = 9 - half_expand
        x1 = 19 + half_expand
        c.px(x0, y, st[0])
        c.px(x1, y, st[0])
        for x in range(x0 + 1, x1):
            c.px(x, y, st[4])

    # Bottom hem undulations
    c.hline(9, 19, 34, st[0])
    c.px(10, 34, st[5])
    c.px(11, 34, st[4])
    c.px(10, 35, st[0])
    c.px(11, 35, st[0])
    c.px(14, 34, st[4])
    c.px(15, 34, st[3])
    c.px(14, 35, st[0])
    c.px(15, 35, st[0])

    # Vertical drapery folds & top-left lighting on skirt
    c.vline(9, 28, 33, st[6])
    c.vline(10, 22, 33, st[6])
    c.vline(11, 22, 33, st[5])
    c.vline(12, 23, 33, st[2])  # left pleat crease
    c.vline(13, 22, 33, st[5])  # central stole left edge
    c.vline(14, 22, 33, st[5])
    c.vline(15, 22, 33, st[4])
    c.vline(16, 23, 33, st[2])  # right pleat crease
    c.vline(17, 22, 33, st[3])
    c.vline(18, 22, 33, st[2])
    c.vline(19, 28, 33, st[1])

    # Carved stole / sash detail down center
    c.hline(13, 15, 23, st[3])
    c.hline(13, 15, 31, st[3])
    c.px(14, 27, st[6])

    # Torso, mantle & folded left arm (viewer's left, x=7..19, y=16..22)
    c.rect(8, 16, 18, 21, fill=st[4])
    c.vline(7, 17, 21, st[0])
    c.px(8, 16, st[0])
    c.px(8, 22, st[0])
    # Top-left lit shoulder and folded sleeve across chest
    c.hline(9, 11, 16, st[6])
    c.hline(8, 11, 17, st[6])
    c.hline(8, 12, 18, st[5])
    c.hline(8, 14, 19, st[6])  # top of folded forearm
    c.hline(8, 14, 20, st[5])
    c.hline(9, 14, 21, st[2])  # shadow beneath folded forearm
    # Carved left hand resting over heart/stole
    c.px(14, 19, st[6])
    c.px(15, 19, st[4])
    c.px(15, 20, st[3])

    # Raised right arm (viewer's right, x=17..25, y=11..18) reaching high & right
    # Outline first
    arm_outline = [
        (18, 15), (19, 14), (20, 13), (21, 12), (22, 11),
        (26, 12), (25, 13), (24, 15), (23, 16), (22, 17), (21, 18), (20, 19), (19, 20),
        (18, 14), (19, 13), (20, 12), (21, 11),
        (25, 14), (24, 16), (23, 17), (22, 18), (21, 19),
    ]
    for ax, ay in arm_outline:
        c.px(ax, ay, st[0])
    # Seamless limestone fill along raised sleeve and upturned hand
    c.hline(17, 20, 18, st[3])
    c.hline(17, 21, 17, st[4])
    c.hline(18, 22, 16, st[4])
    c.hline(19, 23, 15, st[5])
    c.hline(20, 24, 14, st[5])
    c.hline(21, 24, 13, st[5])
    c.hline(22, 25, 12, st[6])  # upturned hand catching lantern light from above
    # Shade underside of raised sleeve
    c.px(19, 19, st[2])
    c.px(20, 18, st[2])
    c.px(21, 17, st[2])
    c.px(22, 16, st[2])
    c.px(23, 15, st[3])
    c.px(24, 14, st[3])
    # Highlight upper edge of raised sleeve
    c.px(19, 15, st[6])
    c.px(20, 14, st[6])
    c.px(21, 13, st[6])

    # Sloping Hood & Serene Carved Head (x=8..17, y=9..17)
    # Note: x=18..19 at y=1..13 stays completely transparent, keeping lantern high & clear!
    c.hline(10, 12, 9, st[0])   # sloping hood peak top-left
    c.px(9, 10, st[0])
    c.hline(13, 14, 10, st[0])
    c.px(8, 11, st[0])
    c.px(15, 11, st[0])
    c.px(8, 12, st[0])
    c.px(16, 12, st[0])
    c.vline(8, 13, 15, st[0])
    c.vline(17, 13, 16, st[0])

    # Hood top plane & sloping cowl folds (clearly visible in 3/4 top-down)
    c.hline(10, 12, 10, st[6])
    c.hline(9, 13, 11, st[6])
    c.px(14, 11, st[5])
    c.hline(9, 12, 12, st[6])
    c.hline(13, 15, 12, st[5])
    c.hline(9, 10, 13, st[6])
    c.hline(11, 15, 13, st[5])
    c.px(16, 13, st[4])
    # Sloping cowl crease line
    c.px(11, 11, st[5])
    c.px(13, 12, st[4])
    c.px(15, 13, st[3])

    # Hood side drapes (y=14..16)
    c.vline(9, 14, 16, st[5])
    c.vline(10, 14, 16, st[4])
    c.vline(16, 14, 16, st[3])

    # Shadowed hood interior & carved limestone face (x=11..15, y=14..16)
    c.hline(11, 15, 14, st[1])  # brow shadow under sloping hood
    c.px(11, 15, st[1])
    c.px(15, 15, st[1])
    c.px(11, 16, st[2])
    c.px(15, 16, st[1])
    # Face in gentle shadow
    c.px(12, 14, st[4])
    c.px(13, 14, st[3])
    c.px(14, 14, st[2])
    c.px(12, 15, st[5])
    c.px(13, 15, st[4])
    c.px(14, 15, st[3])
    c.px(12, 16, st[4])
    c.px(13, 16, st[4])
    c.px(14, 16, st[2])
    # Draped cowl collar under chin (y=17)
    c.hline(10, 13, 17, st[5])
    c.hline(14, 16, 17, st[3])
    c.hline(11, 15, 18, st[2])

    # 4. Blocky Bronze Lantern raised high & clear (x=20..29, y=1..11)
    # Top ring finial
    c.hline(24, 25, 1, ch[0])
    c.hline(22, 27, 2, ch[0])
    c.px(24, 2, ch[6])
    c.px(25, 2, ch[4])

    # 3/4 Top-down blocky pyramidal bronze roof cap (y=3..4)
    c.px(21, 3, ch[0])
    c.hline(22, 24, 3, ch[7])
    c.hline(25, 26, 3, ch[5])
    c.px(27, 3, ch[3])
    c.px(28, 3, ch[0])

    c.px(20, 4, ch[0])
    c.hline(21, 24, 4, ch[6])
    c.hline(25, 26, 4, ch[4])
    c.hline(27, 28, 4, ch[2])
    c.px(29, 4, ch[0])

    # Blocky lantern frame & glowing amber glass panes (y=5..9, x=21..28)
    # Front face x=22..25, corner post x=26, 3/4 right side face x=27
    c.hline(21, 28, 5, ch[1])
    c.px(21, 5, ch[0])
    c.px(28, 5, ch[0])
    c.px(22, 5, ch[4])

    for y in range(6, 10):
        c.px(21, y, ch[0])       # left bronze post outline
        c.px(26, y, ch[2])       # front-right 3D corner post
        c.px(28, y, ch[0])       # far-right bronze post outline

    c.px(21, 6, ch[3])
    c.px(26, 6, ch[4])

    # Glowing amber front glass window (x=22..25, y=6..9)
    c.rect(22, 6, 25, 9, fill=orng[4])
    c.hline(22, 25, 6, orng[3])
    c.px(22, 6, orng[4])
    c.rect(23, 7, 24, 8, fill=yel[5])
    c.px(22, 7, orng[5])
    c.px(25, 8, orng[5])
    c.hline(22, 25, 9, orng[5])
    c.px(25, 9, orng[3])

    # 3/4 right-side window pane (x=27, y=6..9)
    c.px(27, 6, orng[2])
    c.px(27, 7, orng[4])
    c.px(27, 8, orng[3])
    c.px(27, 9, orng[2])

    # Blocky bronze lantern base & stem held by raised stone hand (y=10..11)
    c.px(20, 10, ch[0])
    c.hline(21, 24, 10, ch[6])
    c.hline(25, 26, 10, ch[4])
    c.hline(27, 28, 10, ch[2])
    c.px(29, 10, ch[0])

    c.px(22, 11, ch[0])
    c.px(23, 11, ch[5])
    c.px(24, 11, ch[4])
    c.px(25, 11, ch[2])
    c.px(26, 11, ch[0])

    return c.img


def draw_scalloped_hymn_bench():
    c = PixelCanvas(48, 32)
    oak = PAL["cedar"]
    blu = PAL["blue"]
    crm = PAL["cream"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under legs and low front shelf (y=29..30)
    c.hline(3, 44, 30, ink[0])
    c.px(2, 30, pav[0])
    c.px(45, 30, pav[0])
    c.hline(7, 21, 30, pav[0])
    c.hline(26, 40, 30, pav[0])
    c.hline(3, 44, 29, ink[0])
    c.px(2, 29, pav[0])
    c.px(45, 29, pav[0])

    # 2. Horizontal oak lower backrest rail behind scalloped leaves (y=10..13, x=5..42)
    c.rect(5, 10, 42, 13, fill=oak[1], outline=oak[0])
    c.hline(6, 41, 12, oak[2])

    # 3. Three rounded leaf-shaped pale oak backboards (x=6..17, 18..29, 30..41; y=1..12)
    for idx in range(3):
        bx = 6 + idx * 12
        # Slight left-to-right global shading shift across the 3 panels
        hi = oak[6] if idx < 2 else oak[5]
        mid_hi = oak[5]
        base = oak[5] if idx == 0 else (oak[4] if idx == 1 else oak[4])
        shd = oak[3] if idx < 2 else oak[2]

        # Rounded leaf silhouette row-by-row (width 12: dx=0..11, y=1..12)
        leaf_spans = {
            1: (4, 7),
            2: (2, 9),
            3: (1, 10),
            4: (1, 10),
            5: (0, 11),
            6: (0, 11),
            7: (0, 11),
            8: (0, 11),
            9: (1, 10),
            10: (1, 10),
            11: (2, 9),
            12: (4, 7),
        }

        for y, (d0, d1) in leaf_spans.items():
            for dx in range(d0, d1 + 1):
                x = bx + dx
                # Outline boundary check
                is_edge = (dx == d0 or dx == d1 or y == 1 or y == 12)
                if not is_edge:
                    prev_span = leaf_spans.get(y - 1, (99, -1))
                    next_span = leaf_spans.get(y + 1, (99, -1))
                    if dx < prev_span[0] or dx > prev_span[1]:
                        is_edge = True
                    elif dx < next_span[0] or dx > next_span[1]:
                        is_edge = True

                if is_edge:
                    c.px(x, y, oak[0])
                else:
                    # 3/4 visible top thickness bevel of each rounded leaf (y=2..3)
                    if y == 2:
                        c.px(x, y, oak[6])
                    elif y == 3:
                        c.px(x, y, hi if dx <= 7 else mid_hi)
                    else:
                        if dx <= 3:
                            c.px(x, y, mid_hi if idx == 0 else base)
                        elif dx <= 7:
                            c.px(x, y, base)
                        else:
                            c.px(x, y, oak[3] if idx < 2 else oak[2])

        # Extra top-left rim gleam along curved leaf bevel
        c.px(bx + 3, 2, oak[0])
        c.px(bx + 8, 2, oak[0])
        c.hline(bx + 4, bx + 6, 2, oak[6])
        c.px(bx + 2, 3, oak[6])
        c.px(bx + 3, 3, oak[6])
        c.px(bx + 1, 5, hi)
        c.px(bx + 1, 6, hi)

        # Carved botanical leaf midrib & diagonal side veins on each backboard
        for vy in range(4, 11):
            c.px(bx + 5, vy, shd)
            if vy < 10:
                c.px(bx + 6, vy, hi)
        # Left & right branching leaf veins
        c.px(bx + 4, 6, shd)
        c.px(bx + 3, 5, shd)
        c.px(bx + 7, 6, shd)
        c.px(bx + 8, 5, shd)

        c.px(bx + 4, 9, shd)
        c.px(bx + 3, 8, shd)
        c.px(bx + 7, 9, shd)
        c.px(bx + 8, 8, shd)

    # 4. Deep blue cushioned seat in 3/4 top-down perspective (y=12..19, x=6..41)
    c.hline(6, 41, 12, blu[0])  # back crease against oak backrest
    c.hline(6, 41, 13, blu[1])  # back cast shadow on cushion
    c.rect(6, 14, 41, 17, fill=blu[2])
    # Top-left illumination across the deep blue seat plane
    c.rect(7, 14, 29, 16, fill=blu[3])
    c.hline(7, 18, 14, blu[2])  # soften back edge transition
    c.hline(7, 34, 17, blu[3])  # rounded front bolster highlight
    c.hline(9, 25, 17, blu[4])  # subtle top-left sheen on bolster crest
    # Right-side armrest shadow cast onto seat
    c.rect(38, 13, 41, 18, fill=blu[1])
    # Subtle 3-seat stitched divisions and button tufts
    for sx in (17, 29):
        c.vline(sx, 13, 17, blu[1])
        c.vline(sx + 1, 14, 17, blu[3] if sx == 17 else blu[2])
    for tx in (11, 23, 35):
        c.px(tx, 15, blu[1])
        c.px(tx + 1, 15, blu[4] if tx < 35 else blu[3])

    # Front vertical face of blue cushion (y=18) and dark blue bottom outline (y=19)
    c.hline(6, 35, 18, blu[2])
    c.hline(36, 41, 18, blu[1])
    c.hline(6, 41, 19, blu[0])

    # Pale oak seat rail directly beneath blue seat (y=20)
    c.hline(6, 30, 20, oak[4])
    c.hline(31, 41, 20, oak[3])

    # 5. Low front shelf in 3/4 perspective (y=21..28, x=5..42)
    # Shelf top plane (y=21..26) projecting forward to hold the two thick hymnals
    c.hline(6, 41, 21, oak[1])  # deep shadow directly under seat rail overhang
    c.rect(6, 22, 41, 26, fill=oak[4])
    c.hline(6, 41, 22, oak[2])
    c.hline(6, 33, 25, oak[5])
    c.hline(6, 29, 26, oak[5])
    c.rect(37, 22, 41, 26, fill=oak[3])
    # Subtle oak wood grain lines on shelf top
    c.hline(21, 25, 24, oak[3])
    c.hline(7, 8, 24, oak[5])

    # Front lip/apron of low front shelf (y=27..28)
    c.hline(6, 28, 27, oak[3])
    c.hline(29, 41, 27, oak[2])
    c.hline(6, 41, 28, oak[0])

    # Center oak support foot under low shelf (x=23..24, y=28..29)
    c.px(22, 29, oak[0])
    c.px(23, 29, oak[3])
    c.px(24, 29, oak[2])
    c.px(25, 29, oak[0])

    # 6. Two thick cream hymnals resting on the low front shelf
    for bx0, bx1 in ((9, 20), (26, 37)):
        # Contact shadow of thick hymnal on oak shelf (right & bottom-right)
        c.vline(bx1 + 1, 22, 26, oak[1])
        c.hline(bx0 + 1, bx1 + 1, 26, oak[1])

        # Hymnal outer outline (cream[0])
        c.hline(bx0 + 1, bx1 - 1, 20, crm[0])
        c.vline(bx0, 21, 25, crm[0])
        c.vline(bx1, 21, 25, crm[0])
        c.hline(bx0 + 1, bx1 - 1, 26, crm[0])

        # 3/4 Top cream cover plane (y=21..23)
        c.rect(bx0 + 1, 21, bx1 - 1, 23, fill=crm[5])
        c.hline(bx0 + 2, bx1 - 2, 21, crm[6])
        c.vline(bx0 + 1, 21, 23, crm[3])  # bound spine ridge on left
        c.px(bx0 + 1, 22, crm[4])         # raised spine band
        c.vline(bx1 - 1, 21, 23, crm[4])
        # Tiny embossed cover emblem in center of cream cover
        mid_x = (bx0 + bx1) // 2
        c.hline(mid_x - 1, mid_x + 1, 22, crm[2])
        c.px(mid_x, 21, crm[3])
        c.px(mid_x, 23, crm[3])

        # Thick front page block & lower board edge (y=24..25)
        c.px(bx0 + 1, 24, crm[2])  # rounded spine corner
        c.px(bx0 + 1, 25, crm[1])
        for px_x in range(bx0 + 2, bx1):
            # Crisp layered cream pages
            c.px(px_x, 24, crm[6] if (px_x % 2 == 0) else crm[4])
            c.px(px_x, 25, crm[5] if px_x < bx1 - 2 else crm[3])
        # Tiny page clasp / ribbon accent pixel
        c.px(mid_x + 1, 25, crm[2])

    # 7. Left & Right Pale Oak Choir Bench Armrests and Legs (x=2..5 and x=42..45)
    # Left back post (x=4..5, y=5..9)
    c.rect(4, 5, 5, 9, fill=oak[5], outline=oak[0])
    c.px(4, 6, oak[6])
    c.px(4, 7, oak[6])
    # Left 3/4 top armrest plane (x=2..5, y=10..16)
    c.rect(2, 10, 5, 16, fill=oak[5], outline=oak[0])
    c.vline(3, 11, 15, oak[6])
    c.px(4, 11, oak[6])
    c.hline(3, 4, 16, oak[6])  # bright front top bevel of armrest
    # Left front scrolled support & bench leg (x=3..5, y=17..29)
    c.px(2, 17, oak[0])
    c.px(3, 17, oak[4])
    c.px(4, 17, oak[3])
    c.px(5, 17, oak[0])
    c.rect(3, 18, 5, 29, fill=oak[4], outline=oak[0])
    c.vline(4, 18, 28, oak[4])
    c.px(4, 19, oak[5])
    c.px(4, 24, oak[3])
    c.px(4, 28, oak[2])

    # Right back post (x=42..43, y=5..9)
    c.rect(42, 5, 43, 9, fill=oak[3], outline=oak[0])
    # Right 3/4 top armrest plane (x=42..45, y=10..16)
    c.rect(42, 10, 45, 16, fill=oak[4], outline=oak[0])
    c.vline(43, 11, 15, oak[5])
    c.vline(44, 11, 15, oak[3])
    c.hline(43, 44, 16, oak[5])
    # Right front scrolled support & bench leg (x=42..44, y=17..29)
    c.px(42, 17, oak[0])
    c.px(43, 17, oak[3])
    c.px(44, 17, oak[2])
    c.px(45, 17, oak[0])
    c.rect(42, 18, 44, 29, fill=oak[2], outline=oak[0])
    c.vline(43, 18, 27, oak[3])
    c.px(43, 28, oak[1])

    return c.img


def draw_rainbow_wax_bowl():
    c = PixelCanvas(32, 16)
    ch = PAL["cha"]
    crm = PAL["cream"]
    pnk = PAL["pink"]
    orng = PAL["orange"]
    yel = PAL["yellow"]
    ink = PAL["ink"]
    pav = PAL["pavement"]

    # 1. Soft opaque contact shadow under bowl base and spilled wax (y=14..15)
    c.hline(8, 23, 15, ink[0])
    c.hline(6, 7, 15, pav[0])
    c.hline(24, 25, 15, pav[0])
    c.hline(5, 6, 14, pav[0])
    c.hline(25, 26, 14, pav[0])

    # 2. Shallow Bronze Bowl in 3/4 top-down view (x=2..29, y=4..13)
    # Back outer bronze rim outline (y=4..5)
    c.hline(8, 23, 4, ch[0])
    c.hline(5, 7, 5, ch[0])
    c.hline(24, 26, 5, ch[0])
    c.hline(8, 13, 5, ch[6])
    c.hline(18, 23, 5, ch[4])

    # Left & right elliptical top rim + small bronze side lug handles (y=6..9)
    c.px(4, 6, ch[0])
    c.hline(5, 7, 6, ch[7])
    c.px(8, 6, ch[3])
    c.px(23, 6, ch[2])
    c.hline(24, 26, 6, ch[4])
    c.px(27, 6, ch[0])

    # Side lug handles at x=2..3 and x=28..29 (y=7..9)
    c.hline(2, 3, 7, ch[0])
    c.px(2, 8, ch[0])
    c.px(3, 8, ch[6])
    c.hline(2, 3, 9, ch[0])

    c.hline(28, 29, 7, ch[0])
    c.px(28, 8, ch[4])
    c.px(29, 8, ch[0])
    c.hline(28, 29, 9, ch[0])

    # Bowl left & right curved rim walls (y=7..9)
    for y in (7, 8):
        c.px(4, y, ch[6])
        c.px(5, y, ch[7] if y == 7 else ch[6])
        c.px(6, y, ch[3])
        c.px(25, y, ch[1])
        c.px(26, y, ch[4] if y == 7 else ch[3])
        c.px(27, y, ch[0])

    # Front bronze lip visible on left (x=4..8) and right (x=23..27) of the wax spill (y=9..10)
    c.px(4, 9, ch[0])
    c.hline(5, 8, 9, ch[7])
    c.hline(23, 26, 9, ch[4])
    c.px(27, 9, ch[0])

    # Shallow curved bronze exterior belly & foot ring flanking the wax spill (y=10..13)
    c.px(4, 10, ch[0])
    c.hline(5, 6, 10, ch[5])
    c.hline(7, 8, 10, ch[3])
    c.hline(23, 24, 10, ch[2])
    c.hline(25, 26, 10, ch[3])
    c.px(27, 10, ch[0])

    c.px(4, 11, ch[0])
    c.hline(5, 6, 11, ch[4])
    c.px(7, 11, ch[2])
    c.px(24, 11, ch[1])
    c.hline(25, 26, 11, ch[2])
    c.px(27, 11, ch[0])

    c.px(5, 12, ch[0])
    c.hline(6, 7, 12, ch[3])
    c.hline(24, 25, 12, ch[1])
    c.px(26, 12, ch[0])

    c.hline(6, 8, 13, ch[0])
    c.hline(23, 25, 13, ch[0])

    # 3. Mound of Wax inside Bowl & Spilling Over Front Lip in Broad Cream and Rose Layers
    # Layer A (Bottom spilled base, y=12..14, x=8..23): Broad Rose Wax Layer
    c.hline(9, 22, 14, pnk[0])
    c.px(8, 13, pnk[0])
    c.px(23, 13, pnk[0])
    # Rounded rose drip lobes at bottom edge
    c.hline(9, 13, 13, pnk[4])
    c.hline(14, 18, 13, pnk[3])
    c.hline(19, 22, 13, pnk[2])
    c.px(10, 13, pnk[5])
    c.px(22, 13, pnk[1])
    c.hline(9, 14, 12, pnk[4])
    c.hline(15, 19, 12, pnk[3])
    c.hline(20, 22, 12, pnk[2])
    c.px(8, 12, pnk[0])
    c.px(23, 12, pnk[0])

    # Layer B (Broad middle spill apron draping over front wall, y=10..12, x=8..23): Broad Cream Wax Layer
    c.px(8, 10, crm[0])
    c.px(8, 11, crm[0])
    c.px(23, 10, crm[0])
    c.px(23, 11, crm[0])
    c.hline(9, 14, 10, crm[6])
    c.hline(15, 19, 10, crm[5])
    c.hline(20, 22, 10, crm[4])
    c.hline(9, 13, 11, crm[5])
    c.hline(14, 18, 11, crm[4])
    c.hline(19, 22, 11, crm[3])
    # Broad rounded cream drip waves overlapping onto the lower rose band at y=12
    c.hline(10, 12, 12, crm[5])
    c.hline(15, 18, 12, crm[4])
    c.px(11, 11, crm[6])
    c.px(16, 11, crm[5])

    # Layer C (Outer bowl pool & thick crest rolling over front lip, y=6..9, x=7..24): Broad Rose Wax Layer
    c.hline(7, 24, 7, pnk[3])
    c.hline(7, 11, 7, pnk[4])
    c.hline(21, 24, 7, pnk[2])

    c.hline(7, 24, 8, pnk[3])
    c.hline(8, 14, 8, pnk[5])
    c.hline(15, 19, 8, pnk[4])
    c.hline(20, 23, 8, pnk[2])
    c.px(7, 8, pnk[4])
    c.px(24, 8, pnk[1])

    # Thick rose roll spilling over front bronze rim at y=9 (x=8..23)
    c.px(8, 9, pnk[0])
    c.hline(9, 13, 9, pnk[5])
    c.hline(14, 18, 9, pnk[4])
    c.hline(19, 21, 9, pnk[3])
    c.px(22, 9, pnk[2])
    c.px(23, 9, pnk[0])
    # Undulating rose overlap lobes onto y=10
    c.hline(12, 14, 10, pnk[4])
    c.hline(19, 20, 10, pnk[3])

    # Layer D (Upper central wax mound inside bowl beneath flame, y=5..7, x=9..22): Broad Cream Wax Mound
    c.hline(11, 20, 5, crm[5])
    c.hline(12, 17, 5, crm[6])
    c.hline(9, 22, 6, crm[5])
    c.hline(10, 16, 6, crm[6])
    c.hline(19, 22, 6, crm[4])
    c.hline(10, 21, 7, crm[5])
    c.hline(11, 15, 7, crm[6])
    c.hline(18, 21, 7, crm[4])
    # Warm golden candle glow on top of cream mound right under flame
    c.hline(14, 17, 6, yel[5])
    c.px(13, 6, yel[4])
    c.px(18, 6, crm[6])

    # 4. Single Amber Flame & Wick above the wax mound (x=14..17, y=0..5)
    # Dark wick emerging from center of mound (y=5)
    c.px(15, 5, orng[0])
    c.px(16, 5, orng[1])

    # Teardrop amber flame outlined with darkest shade of orange ramp (orng[0]/orng[1])
    c.px(15, 0, orng[0])

    c.px(14, 1, orng[0])
    c.px(15, 1, orng[4])
    c.px(16, 1, orng[0])

    c.px(14, 2, orng[0])
    c.px(15, 2, orng[5])
    c.px(16, 2, orng[3])
    c.px(17, 2, orng[0])

    c.px(14, 3, orng[0])
    c.px(15, 3, yel[5])
    c.px(16, 3, orng[5])
    c.px(17, 3, orng[0])

    c.px(14, 4, orng[1])
    c.px(15, 4, yel[5])
    c.px(16, 4, orng[4])
    c.px(17, 4, orng[1])

    return c.img


def main():
    random.seed(1337)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lamp-lighter-statue", 32, 48, draw_lamp_lighter_statue()),
        ("fa-scalloped-hymn-bench", 48, 32, draw_scalloped_hymn_bench()),
        ("fa-rainbow-wax-bowl", 32, 16, draw_rainbow_wax_bowl()),
    ]

    for sprite_id, w, h, img in sprites:
        validate_sprite(img, w, h, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()