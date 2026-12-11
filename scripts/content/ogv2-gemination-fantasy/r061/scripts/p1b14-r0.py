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


PAL = {name: [hex_to_rgba(h) for h in shades] for name, shades in PALETTE_HEX.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for shades in PAL.values() for c in shades}


class SpriteCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if not (0 <= x < self.w and 0 <= y < self.h):
            raise ValueError(f"Pixel ({x}, {y}) out of bounds for {self.w}x{self.h}")
        self.draw.point((x, y), fill=color)

    def pts(self, coords, color):
        for x, y in coords:
            self.px(x, y, color)

    def hline(self, x0, x1, y, color):
        if x0 > x1:
            x0, x1 = x1, x0
        if not (0 <= x0 < self.w and 0 <= x1 < self.w and 0 <= y < self.h):
            raise ValueError(f"hline ({x0}..{x1}, {y}) out of bounds")
        self.draw.rectangle([x0, y, x1, y], fill=color)

    def vline(self, x, y0, y1, color):
        if y0 > y1:
            y0, y1 = y1, y0
        if not (0 <= x < self.w and 0 <= y0 < self.h and 0 <= y1 < self.h):
            raise ValueError(f"vline ({x}, {y0}..{y1}) out of bounds")
        self.draw.rectangle([x, y0, x, y1], fill=color)

    def rect(self, x0, y0, x1, y1, color):
        if not (0 <= x0 <= x1 < self.w and 0 <= y0 <= y1 < self.h):
            raise ValueError(f"rect ({x0},{y0})-({x1},{y1}) out of bounds")
        self.draw.rectangle([x0, y0, x1, y1], fill=color)

    def poly(self, points, color):
        for x, y in points:
            if not (0 <= x < self.w and 0 <= y < self.h):
                raise ValueError(f"poly vertex ({x}, {y}) out of bounds")
        self.draw.polygon(points, fill=color)

    def row_spans(self, y, spans):
        for x0, x1, color in spans:
            self.hline(x0, x1, y, color)


def validate_sprite(img, expected_size, sprite_id):
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})"
                )


def draw_split_cattail_head():
    c = SpriteCanvas(32, 32)
    W = PAL["wood"]
    C = PAL["cream"]
    F = PAL["foliage"]
    ST = PAL["straw"]
    AS = PAL["asphalt"]

    # 1. Soft opaque contact shadow on the ground plane
    c.hline(8, 23, 28, AS[1])
    c.hline(6, 25, 29, AS[1])
    c.hline(8, 23, 29, AS[0])
    c.hline(9, 22, 30, AS[1])
    c.hline(11, 19, 30, AS[0])

    # 2. Back leaves of the tight fan (arching up and bending downward)
    # Back-left bent leaf
    c.poly([(11, 23), (8, 17), (5, 16), (2, 21), (4, 22), (8, 19), (10, 24)], F[0])
    c.row_spans(17, [(5, 7, F[5]), (8, 8, F[4])])
    c.row_spans(18, [(4, 6, F[5]), (7, 9, F[3])])
    c.row_spans(19, [(3, 4, F[4]), (5, 5, F[3]), (8, 9, F[2])])
    c.row_spans(20, [(3, 4, F[3]), (9, 10, F[2])])
    c.px(3, 21, F[2])
    c.row_spans(21, [(9, 10, F[1])])
    c.px(10, 22, F[1])

    # Back-right bent leaf (tucked beneath the cream plume)
    c.poly([(15, 23), (20, 19), (25, 19), (29, 24), (27, 25), (23, 21), (16, 25)], F[0])
    c.row_spans(20, [(19, 21, F[2]), (22, 25, F[4])])
    c.row_spans(21, [(17, 19, F[1]), (20, 22, F[3]), (24, 26, F[3])])
    c.row_spans(22, [(16, 18, F[1]), (25, 27, F[2])])
    c.row_spans(23, [(16, 17, F[1]), (27, 28, F[2])])
    c.px(28, 24, F[1])

    # Central reed stalk emerging below the cattail head
    c.rect(10, 20, 15, 26, F[0])
    c.vline(11, 21, 25, F[4])
    c.vline(12, 21, 25, F[3])
    c.vline(13, 21, 25, F[2])
    c.vline(14, 21, 25, F[1])

    # 3. Thick brown cattail head in 3/4 top-down perspective (x=6..17, y=4..21)
    # Elliptical 3/4 top plane (y=4..8)
    c.hline(9, 14, 4, W[0])
    c.row_spans(5, [(7, 8, W[0]), (9, 10, W[5]), (11, 13, W[4]), (14, 14, W[3]), (15, 16, W[0])])
    c.row_spans(6, [(6, 6, W[0]), (7, 7, W[5]), (8, 9, W[6]), (10, 12, W[5]), (13, 14, W[4]), (15, 16, W[3]), (17, 17, W[0])])
    c.row_spans(7, [(6, 6, W[0]), (7, 8, W[5]), (9, 11, W[6]), (12, 13, W[5]), (14, 15, W[4]), (16, 16, W[3]), (17, 17, W[0])])
    c.row_spans(8, [(6, 6, W[0]), (7, 8, W[5]), (9, 10, W[6]), (11, 12, W[5]), (13, 14, W[4]), (15, 16, W[2]), (17, 17, W[0])])

    # Top dry woody spike seated in the center of the elliptical top cap
    c.px(12, 1, W[0])
    c.row_spans(2, [(11, 11, W[0]), (12, 12, ST[3]), (13, 13, W[0])])
    c.row_spans(3, [(11, 11, W[0]), (12, 12, ST[3]), (13, 13, W[1])])
    c.row_spans(4, [(11, 11, W[0]), (12, 12, W[6]), (13, 13, W[1])])
    c.row_spans(5, [(11, 11, W[2]), (12, 12, W[5]), (13, 13, W[1])])
    c.pts([(12, 6), (13, 6)], W[2])

    # Cylindrical front body of cattail head (y=9..21)
    for y in range(9, 20):
        c.px(6, y, W[0])
        c.px(7, y, W[3] if y < 17 else W[2])
        c.px(8, y, W[5] if y < 15 else W[4])
        c.px(9, y, W[5] if y < 13 else W[4])
        c.px(10, y, W[4] if y < 15 else W[3])
        c.px(11, y, W[4] if y < 12 else W[3])
        c.px(12, y, W[3] if y < 16 else W[2])
        c.px(13, y, W[2])
        c.px(14, y, W[2] if y < 16 else W[1])
        c.px(15, y, W[1])
        c.px(16, y, W[1])
        c.px(17, y, W[0])

    # Rounded bottom curve of cattail cylinder
    c.row_spans(19, [(6, 6, W[0]), (7, 8, W[2]), (9, 11, W[3]), (12, 14, W[2]), (15, 16, W[1]), (17, 17, W[0])])
    c.row_spans(20, [(7, 7, W[0]), (8, 10, W[2]), (11, 14, W[1]), (15, 16, W[0])])
    c.hline(8, 14, 21, W[0])

    # Velvet highlight & texture stipple on brown cattail
    c.pts([(8, 10), (9, 11), (8, 13)], W[6])
    c.pts([(10, 10), (9, 15), (8, 17)], W[4])
    c.pts([(11, 14), (10, 17), (12, 18)], W[2])

    # Peeled brown husk lip along the vertical burst seam
    c.pts([(14, 7), (13, 8), (13, 9), (12, 10), (12, 11), (12, 12), (12, 13), (13, 14), (13, 15)], W[6])
    c.pts([(13, 16), (14, 17), (15, 18)], W[5])

    # 4. Fluffy cream plume bursting from the side seam (x=13..29, y=4..20)
    c.hline(18, 23, 4, C[0])
    c.row_spans(5, [(16, 17, C[0]), (18, 21, C[6]), (22, 23, C[5]), (24, 25, C[0])])
    c.row_spans(6, [(15, 15, C[0]), (16, 20, C[6]), (21, 23, C[5]), (24, 24, C[4]), (25, 26, C[0])])
    c.row_spans(7, [(15, 15, C[2]), (16, 19, C[6]), (20, 23, C[5]), (24, 25, C[4]), (26, 27, C[0])])
    c.row_spans(8, [(14, 14, C[2]), (15, 18, C[5]), (19, 20, C[4]), (21, 24, C[6]), (25, 26, C[5]), (27, 28, C[0])])
    c.row_spans(9, [(14, 14, C[4]), (15, 18, C[6]), (19, 20, C[5]), (21, 25, C[6]), (26, 27, C[5]), (28, 28, C[4]), (29, 29, C[0])])
    c.row_spans(10, [(13, 13, C[4]), (14, 18, C[6]), (19, 20, C[4]), (21, 25, C[6]), (26, 27, C[5]), (28, 28, C[4]), (29, 29, C[0])])
    c.row_spans(11, [(13, 13, C[5]), (14, 17, C[6]), (18, 19, C[5]), (20, 21, C[3]), (22, 25, C[5]), (26, 27, C[4]), (28, 28, C[3]), (29, 29, C[0])])
    c.row_spans(12, [(13, 13, C[4]), (14, 16, C[6]), (17, 19, C[5]), (20, 24, C[4]), (25, 27, C[4]), (28, 28, C[3]), (29, 29, C[0])])
    c.row_spans(13, [(13, 13, C[3]), (14, 16, C[5]), (17, 20, C[4]), (21, 25, C[4]), (26, 27, C[3]), (28, 28, C[2]), (29, 29, C[0])])
    c.row_spans(14, [(14, 14, C[3]), (15, 18, C[5]), (19, 22, C[4]), (23, 26, C[3]), (27, 28, C[2]), (29, 29, C[0])])
    c.row_spans(15, [(14, 14, C[2]), (15, 17, C[4]), (18, 21, C[3]), (22, 24, C[2]), (25, 27, C[2]), (28, 28, C[0])])
    c.row_spans(16, [(14, 14, C[1]), (15, 18, C[3]), (19, 21, C[2]), (22, 26, C[1]), (27, 27, C[0])])
    c.row_spans(17, [(15, 15, C[1]), (16, 19, C[2]), (20, 21, C[1]), (22, 26, C[0])])
    c.row_spans(18, [(15, 15, W[1]), (16, 17, C[2]), (18, 20, C[1]), (21, 21, C[0])])
    c.row_spans(19, [(16, 16, C[0]), (17, 19, C[1]), (20, 20, C[0])])
    c.hline(17, 19, 20, C[0])

    # Soft cottony puff dimples inside the plume for 3D billowing texture
    c.pts([(20, 7), (21, 7)], C[4])
    c.pts([(17, 13), (18, 13), (24, 12), (25, 12)], C[3])
    c.pts([(16, 10), (22, 9), (23, 9)], C[6])

    # 5. Foreground bent leaves completing the tight 3/4 rosette fan
    # Mid-left front-bent leaf
    c.poly([(11, 25), (9, 21), (6, 21), (3, 26), (5, 28), (8, 24), (11, 27)], F[0])
    c.row_spans(22, [(6, 8, F[6]), (9, 10, F[5])])
    c.row_spans(23, [(5, 7, F[5]), (8, 10, F[4])])
    c.row_spans(24, [(5, 6, F[4]), (9, 10, F[3])])
    c.row_spans(25, [(4, 6, F[3]), (9, 10, F[2])])
    c.row_spans(26, [(4, 5, F[2])])
    c.px(5, 27, F[1])

    # Mid-right front-bent leaf
    c.poly([(15, 25), (18, 21), (21, 22), (25, 27), (23, 28), (19, 24), (15, 27)], F[0])
    c.row_spans(22, [(17, 19, F[4]), (20, 20, F[5])])
    c.row_spans(23, [(16, 18, F[3]), (19, 21, F[5])])
    c.row_spans(24, [(16, 17, F[2]), (20, 22, F[4])])
    c.row_spans(25, [(16, 16, F[1]), (21, 23, F[3])])
    c.row_spans(26, [(22, 24, F[2])])
    c.px(23, 27, F[1])

    # Center-front overhanging bent leaf (broad lit top plane bending toward viewer)
    c.poly([(11, 22), (15, 22), (17, 25), (15, 29), (13, 30), (11, 29), (9, 25)], F[0])
    c.row_spans(23, [(11, 13, F[5]), (14, 15, F[4])])
    c.row_spans(24, [(10, 12, F[6]), (13, 14, F[5]), (15, 15, F[4])])
    c.row_spans(25, [(10, 13, F[5]), (14, 16, F[4])])
    c.row_spans(26, [(10, 11, F[4]), (12, 14, F[5]), (15, 15, F[3])])
    c.row_spans(27, [(11, 12, F[3]), (13, 14, F[2]), (15, 15, F[1])])
    c.row_spans(28, [(12, 13, F[2]), (14, 14, F[1])])
    c.px(13, 29, F[1])

    return c.img


def draw_cushion_of_violets():
    c = SpriteCanvas(32, 16)
    W = PAL["wood"]
    DW = PAL["darkwood"]
    CD = PAL["cedar"]
    CR = PAL["cream"]
    F = PAL["foliage"]
    IK = PAL["ink"]
    NV = PAL["navy"]
    PK = PAL["pink"]
    RT = PAL["rooftile"]
    YL = PAL["yellow"]
    AS = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the fallen wooden knob
    c.hline(4, 27, 14, AS[1])
    c.hline(6, 25, 14, AS[0])
    c.hline(7, 24, 15, AS[1])
    c.hline(10, 21, 15, AS[0])

    # 2. Fallen knob of wood (gnarled bark walls + recessed hollow top)
    c.poly([(4, 4), (27, 4), (29, 7), (29, 11), (27, 13), (24, 14), (7, 14), (4, 13), (2, 11), (2, 7)], W[0])

    # Recessed hollow interior fill
    c.rect(5, 4, 26, 9, DW[0])
    c.rect(6, 5, 25, 8, DW[1])

    # Left gnarled bark shoulder (lit from top-left)
    c.row_spans(5, [(4, 5, W[5]), (6, 6, W[4])])
    c.row_spans(6, [(3, 4, W[5]), (5, 6, W[4])])
    c.row_spans(7, [(3, 4, W[5]), (5, 5, W[3])])
    c.row_spans(8, [(3, 4, W[4]), (5, 6, W[3])])
    c.row_spans(9, [(3, 3, W[4]), (4, 4, W[2]), (5, 6, W[3])])
    c.row_spans(10, [(3, 4, W[3]), (5, 5, W[2]), (6, 7, W[3])])
    c.row_spans(11, [(3, 4, W[2]), (5, 7, W[3])])
    c.row_spans(12, [(4, 5, W[2]), (6, 8, W[3])])

    # Right gnarled bark shoulder (shaded side)
    c.row_spans(5, [(25, 26, W[4]), (27, 27, W[3])])
    c.row_spans(6, [(25, 26, W[3]), (27, 28, W[2])])
    c.row_spans(7, [(26, 27, W[3]), (28, 28, W[2])])
    c.row_spans(8, [(25, 26, W[3]), (27, 28, W[2])])
    c.row_spans(9, [(25, 26, W[2]), (27, 28, W[1])])
    c.row_spans(10, [(24, 26, W[2]), (27, 28, W[1])])
    c.row_spans(11, [(24, 25, W[2]), (26, 28, W[1])])
    c.row_spans(12, [(23, 25, W[2]), (26, 27, W[1])])

    # Lower rough bark front face beneath the curved pale lip
    c.row_spans(11, [(8, 12, W[3]), (19, 23, W[2])])
    c.row_spans(12, [(9, 13, W[3]), (14, 15, W[2]), (16, 18, W[2]), (19, 22, W[1])])
    c.row_spans(13, [(5, 7, W[1]), (8, 11, W[2]), (12, 13, W[1]), (14, 17, W[2]), (18, 26, W[1])])

    # 3. Curved lip of pale exposed wood grain arcing across the upper front face
    # Left curve (x=6..12) & right curve (x=19..25) dipping to center (x=13..18, y=9..11)
    c.row_spans(7, [(6, 7, CD[6]), (24, 25, CD[5])])
    c.row_spans(8, [
        (6, 7, CD[4]), (8, 10, CR[5]), (11, 11, CD[6]),
        (20, 21, CD[5]), (22, 23, CD[6]), (24, 25, CD[3]),
    ])
    c.row_spans(9, [
        (6, 7, CD[1]), (8, 9, CD[5]), (10, 11, CD[3]), (12, 15, CR[5]), (16, 18, CD[6]), (19, 19, CD[5]),
        (20, 21, CD[3]), (22, 23, CD[4]), (24, 25, CD[0]),
    ])
    c.row_spans(10, [
        (8, 10, CD[0]), (11, 12, CD[5]), (13, 14, CD[4]), (15, 17, CD[3]), (18, 19, CD[5]),
        (20, 21, CD[4]), (22, 23, CD[0]),
    ])
    c.row_spans(11, [
        (11, 12, CD[0]), (13, 15, CD[5]), (16, 18, CD[4]), (19, 20, CD[0]),
    ])
    c.hline(13, 18, 12, CD[0])

    # 4. Green leaf cushion filling the hollow top around the violets
    # Back leaf tips
    c.pts([(10, 2), (11, 1), (20, 1), (21, 2)], F[0])
    c.pts([(10, 3), (11, 2)], F[4])
    c.pts([(20, 2), (20, 3)], F[3])

    # Left & right outer hollow leaves
    c.pts([(3, 6), (4, 7)], F[0])
    c.pts([(4, 6), (5, 6)], F[4])
    c.px(5, 7, F[3])

    c.pts([(28, 6), (27, 7)], F[0])
    c.pts([(26, 6), (27, 6)], F[3])
    c.px(26, 7, F[2])

    # Front cushion leaves tucked between violets and the pale exposed grain lip
    c.row_spans(5, [(10, 11, F[4]), (19, 20, F[3])])
    c.row_spans(6, [(10, 11, F[5]), (12, 12, F[3]), (19, 20, F[4]), (21, 21, F[2])])
    c.row_spans(7, [(8, 9, F[3]), (10, 11, F[4]), (12, 13, F[2]), (17, 18, F[2]), (19, 20, F[4]), (21, 22, F[3])])
    c.row_spans(8, [(12, 14, F[3]), (15, 16, F[2]), (17, 19, F[3])])
    c.pts([(9, 7), (12, 8), (19, 8), (22, 7)], F[1])

    # 5. Three broad purple violets in 3/4 top-down perspective
    # Violet 1 (Left, x=3..10, y=2..7)
    c.pts([(5, 2), (6, 2), (8, 2), (9, 2)], IK[0])
    c.row_spans(3, [(4, 4, IK[0]), (5, 5, NV[5]), (6, 6, NV[4]), (7, 7, IK[1]), (8, 8, NV[5]), (9, 9, NV[4]), (10, 10, IK[0])])
    c.row_spans(4, [(3, 3, IK[0]), (4, 4, NV[5]), (5, 5, NV[4]), (6, 6, PK[1]), (7, 7, IK[2]), (8, 8, NV[4]), (9, 9, NV[3]), (10, 10, IK[0])])
    c.row_spans(5, [(3, 3, IK[0]), (4, 5, NV[4]), (6, 6, YL[5]), (7, 7, RT[1]), (8, 9, NV[3]), (10, 10, IK[0])])
    c.row_spans(6, [(4, 4, IK[0]), (5, 7, NV[4]), (8, 8, NV[3]), (9, 9, IK[0])])
    c.row_spans(7, [(5, 5, IK[0]), (6, 7, NV[3]), (8, 8, IK[0])])

    # Violet 2 (Center, x=11..19, y=0..6)
    c.pts([(12, 0), (13, 0), (14, 0), (16, 0), (17, 0), (18, 0)], IK[0])
    c.row_spans(1, [(11, 11, IK[0]), (12, 13, NV[5]), (14, 14, NV[4]), (15, 15, IK[1]), (16, 16, NV[5]), (17, 17, NV[4]), (18, 18, NV[3]), (19, 19, IK[0])])
    c.row_spans(2, [(11, 11, IK[0]), (12, 12, NV[5]), (13, 13, NV[4]), (14, 14, PK[1]), (15, 15, RT[1]), (16, 17, NV[4]), (18, 18, NV[3]), (19, 19, IK[0])])
    c.row_spans(3, [(11, 11, IK[0]), (12, 13, NV[4]), (14, 14, RT[1]), (15, 15, YL[5]), (16, 16, RT[1]), (17, 18, NV[3]), (19, 19, IK[0])])
    c.row_spans(4, [(12, 12, IK[0]), (13, 13, NV[3]), (14, 14, NV[4]), (15, 15, NV[5]), (16, 16, NV[4]), (17, 17, NV[3]), (18, 18, IK[0])])
    c.row_spans(5, [(13, 13, IK[0]), (14, 15, NV[4]), (16, 16, NV[3]), (17, 17, IK[0])])
    c.hline(14, 16, 6, IK[0])

    # Violet 3 (Right, x=21..28, y=2..7)
    c.pts([(22, 2), (23, 2), (25, 2), (26, 2)], IK[0])
    c.row_spans(3, [(21, 21, IK[0]), (22, 22, NV[5]), (23, 23, NV[4]), (24, 24, IK[1]), (25, 25, NV[4]), (26, 26, NV[3]), (27, 27, IK[0])])
    c.row_spans(4, [(21, 21, IK[0]), (22, 22, NV[5]), (23, 23, NV[4]), (24, 24, PK[1]), (25, 25, RT[1]), (26, 26, NV[3]), (27, 27, NV[2]), (28, 28, IK[0])])
    c.row_spans(5, [(21, 21, IK[0]), (22, 22, NV[4]), (23, 23, RT[1]), (24, 24, YL[5]), (25, 26, NV[3]), (27, 27, NV[2]), (28, 28, IK[0])])
    c.row_spans(6, [(22, 22, IK[0]), (23, 24, NV[4]), (25, 25, NV[3]), (26, 26, NV[2]), (27, 27, IK[0])])
    c.hline(23, 25, 7, IK[0])

    return c.img


def draw_wild_strawberry_runner():
    c = SpriteCanvas(32, 16)
    IB = PAL["ibushi"]
    F = PAL["foliage"]
    R = PAL["red"]
    YL = PAL["yellow"]
    AS = PAL["asphalt"]

    # 1. Soft opaque ground contact shadow under stone and straddling runners
    c.row_spans(14, [(1, 4, AS[1]), (5, 26, AS[0]), (27, 30, AS[1])])
    c.pts([(2, 14), (29, 14)], AS[0])
    c.hline(6, 25, 15, AS[1])
    c.hline(9, 22, 15, AS[0])

    # 2. Low gray stone in 3/4 top-down view (x=4..27, y=3..14)
    c.poly([(7, 3), (24, 3), (26, 5), (27, 8), (27, 12), (25, 14), (6, 14), (4, 12), (4, 8), (5, 5)], IB[0])

    # Top plane of the low stone (y=4..8)
    c.row_spans(4, [(7, 11, IB[6]), (12, 19, IB[5]), (20, 24, IB[4])])
    c.row_spans(5, [(6, 10, IB[6]), (11, 19, IB[5]), (20, 25, IB[4])])
    c.row_spans(6, [(5, 9, IB[6]), (10, 19, IB[5]), (20, 25, IB[4])])
    # Crisp sunlit front edge bevel separating top plane from near face
    c.row_spans(7, [(5, 8, IB[7]), (9, 16, IB[6]), (17, 23, IB[5]), (24, 26, IB[4])])

    # Near (front) rock face showing faceted gray stone depth (y=8..13)
    c.row_spans(8, [(5, 11, IB[3]), (12, 19, IB[3]), (20, 24, IB[2]), (25, 26, IB[2])])
    c.row_spans(9, [(5, 7, IB[4]), (8, 15, IB[3]), (16, 23, IB[2]), (24, 26, IB[1])])
    c.row_spans(10, [(5, 6, IB[3]), (7, 15, IB[3]), (16, 23, IB[2]), (24, 26, IB[1])])
    c.row_spans(11, [(5, 14, IB[2]), (15, 22, IB[2]), (23, 26, IB[1])])
    c.row_spans(12, [(5, 10, IB[2]), (11, 17, IB[2]), (18, 26, IB[1])])
    c.row_spans(13, [(6, 12, IB[1]), (13, 25, IB[1])])

    # Subtle mineral crack / facet detail on exposed left & center rock face
    c.pts([(6, 8), (7, 8)], IB[5])
    c.pts([(15, 9), (16, 10), (25, 8)], IB[3])
    c.pts([(6, 12), (7, 12), (15, 12), (16, 12)], IB[1])

    # 3. Straddling strawberry runners (stolons arching over left and right stone flanks)
    # Left runner stem + terminal daughter sprout
    c.pts([(7, 5), (6, 6), (5, 6), (4, 7), (3, 8), (3, 9), (2, 10)], F[4])
    c.px(6, 5, F[5])
    c.pts([(7, 6), (6, 7), (5, 7), (4, 8), (4, 9), (3, 10)], F[0])
    # Left sprout touching down at x=1..4, y=10..13
    c.poly([(1, 10), (3, 10), (4, 12), (3, 13), (1, 13), (0, 11)], F[0])
    c.pts([(1, 11), (2, 11)], F[5])
    c.pts([(2, 12), (3, 12)], F[3])
    c.px(1, 12, F[4])

    # Right runner stem + terminal daughter sprout
    c.pts([(24, 5), (25, 6), (26, 6), (27, 7), (28, 8), (28, 9), (29, 10)], F[3])
    c.px(25, 5, F[4])
    c.pts([(24, 6), (25, 7), (26, 7), (27, 8), (27, 9), (28, 10)], F[0])
    # Right sprout touching down at x=27..31, y=10..13
    c.poly([(28, 10), (30, 10), (31, 11), (30, 13), (28, 13), (27, 12)], F[0])
    c.pts([(29, 11), (30, 11)], F[4])
    c.pts([(28, 12), (29, 12)], F[3])
    c.px(30, 12, F[2])

    # 4. One broad trifoliate leaf crown seated on top of the gray stone (x=7..24, y=0..6)
    # Contact shadow of leaf crown on the stone top plane
    c.row_spans(6, [(8, 13, IB[3]), (18, 23, IB[3])])

    # Back-center broad serrated leaflet (x=12..19, y=0..4)
    c.pts([(13, 0), (14, 0), (16, 0), (17, 0)], F[0])
    c.row_spans(1, [(12, 12, F[0]), (13, 14, F[5]), (15, 15, F[3]), (16, 17, F[4]), (18, 18, F[0])])
    c.row_spans(2, [(12, 12, F[0]), (13, 13, F[6]), (14, 14, F[5]), (15, 15, F[2]), (16, 17, F[4]), (18, 18, F[3]), (19, 19, F[0])])
    c.row_spans(3, [(13, 14, F[5]), (15, 15, F[2]), (16, 17, F[4]), (18, 18, F[3])])

    # Left broad serrated leaflet (x=7..14, y=1..5)
    c.hline(9, 11, 1, F[0])
    c.row_spans(2, [(8, 8, F[0]), (9, 10, F[6]), (11, 12, F[5]), (13, 13, F[0])])
    c.row_spans(3, [(7, 7, F[0]), (8, 9, F[6]), (10, 10, F[5]), (11, 11, F[2]), (12, 13, F[4])])
    c.row_spans(4, [(7, 7, F[0]), (8, 8, F[4]), (9, 10, F[2]), (11, 12, F[4]), (13, 13, F[3])])
    c.row_spans(5, [(8, 8, F[0]), (9, 11, F[3]), (12, 12, F[0])])

    # Right broad serrated leaflet (x=17..24, y=1..5)
    c.hline(20, 22, 1, F[0])
    c.row_spans(2, [(18, 18, F[0]), (19, 20, F[5]), (21, 22, F[4]), (23, 23, F[0])])
    c.row_spans(3, [(18, 19, F[4]), (20, 20, F[2]), (21, 22, F[4]), (23, 23, F[3]), (24, 24, F[0])])
    c.row_spans(4, [(18, 18, F[3]), (19, 20, F[3]), (21, 22, F[2]), (23, 23, F[2]), (24, 24, F[0])])
    c.row_spans(5, [(19, 19, F[0]), (20, 21, F[2]), (22, 22, F[1]), (23, 23, F[0])])

    # Central crown rosette hub & short stems leading over the near edge to the two berries
    c.row_spans(4, [(14, 15, F[5]), (16, 17, F[4])])
    c.row_spans(5, [(13, 13, F[3]), (14, 15, F[4]), (16, 17, F[3]), (18, 18, F[0])])
    c.pts([(12, 5), (11, 5)], F[4])
    c.pts([(18, 6), (19, 6)], F[3])

    # 5. Two pointed red berries hanging against the near face of the stone
    # Cast shadows of the two berries on the gray stone near face
    c.pts([(15, 8), (15, 9), (14, 10), (14, 11), (13, 12), (12, 13)], IB[1])
    c.pts([(24, 9), (24, 10), (23, 11), (23, 12), (22, 13)], IB[0])

    # Berry 1 (Left pointed berry, centered at x=11, y=6..12)
    c.row_spans(6, [(9, 9, F[0]), (10, 10, F[5]), (11, 11, F[4]), (12, 12, F[3]), (13, 13, F[0])])
    c.row_spans(7, [(8, 8, R[0]), (9, 9, R[4]), (10, 10, R[5]), (11, 11, F[4]), (12, 12, R[3]), (13, 13, R[2]), (14, 14, R[0])])
    c.row_spans(8, [(8, 8, R[0]), (9, 9, R[4]), (10, 10, R[3]), (11, 11, YL[4]), (12, 12, R[3]), (13, 13, R[1]), (14, 14, R[0])])
    c.row_spans(9, [(9, 9, R[0]), (10, 10, R[4]), (11, 11, R[3]), (12, 12, R[2]), (13, 13, R[0])])
    c.row_spans(10, [(9, 9, R[0]), (10, 10, YL[4]), (11, 11, R[2]), (12, 12, R[1]), (13, 13, R[0])])
    c.row_spans(11, [(10, 10, R[0]), (11, 11, R[2]), (12, 12, R[0])])
    c.px(11, 12, R[0])

    # Berry 2 (Right pointed berry, centered at x=20, y=7..13)
    c.row_spans(7, [(18, 18, F[0]), (19, 19, F[5]), (20, 20, F[4]), (21, 21, F[3]), (22, 22, F[0])])
    c.row_spans(8, [(17, 17, R[0]), (18, 18, R[4]), (19, 19, R[5]), (20, 20, F[4]), (21, 21, R[3]), (22, 22, R[2]), (23, 23, R[0])])
    c.row_spans(9, [(17, 17, R[0]), (18, 18, R[4]), (19, 19, R[3]), (20, 20, YL[4]), (21, 21, R[3]), (22, 22, R[1]), (23, 23, R[0])])
    c.row_spans(10, [(18, 18, R[0]), (19, 19, R[4]), (20, 20, R[3]), (21, 21, R[2]), (22, 22, R[0])])
    c.row_spans(11, [(18, 18, R[0]), (19, 19, YL[4]), (20, 20, R[2]), (21, 21, R[1]), (22, 22, R[0])])
    c.row_spans(12, [(19, 19, R[0]), (20, 20, R[2]), (21, 21, R[0])])
    c.px(20, 13, R[0])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-cattail-head", (32, 32), draw_split_cattail_head()),
        ("fa-cushion-of-violets", (32, 16), draw_cushion_of_violets()),
        ("fa-wild-strawberry-runner", (32, 16), draw_wild_strawberry_runner()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()