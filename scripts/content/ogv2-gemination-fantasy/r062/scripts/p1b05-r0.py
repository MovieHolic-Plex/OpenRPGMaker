import math
import os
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
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class PixelCanvas:
    def __init__(self, w=32, h=32):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def get(self, x, y):
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0, x1, y, col):
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.set(x, y, col)

    def vline(self, x, y0, y1, col):
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.set(x, y, col)

    def rect(self, x0, y0, x1, y1, col):
        if x0 > x1:
            x0, x1 = x1, x0
        if y0 > y1:
            y0, y1 = y1, y0
        self.draw.rectangle([x0, y0, x1, y1], fill=col)

    def poly(self, pts, col):
        self.draw.polygon(pts, fill=col)


def validate_sprite(img, expected_size=(32, 32)):
    if img.mode != "RGBA":
        raise ValueError(f"Invalid image mode {img.mode}; expected RGBA")
    if img.size != expected_size:
        raise ValueError(f"Invalid image size {img.size}; expected {expected_size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Out-of-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_walrus_bookend():
    c = PixelCanvas(32, 32)
    stone = PAL["stone"]
    blue = PAL["blue"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]
    ibushi = PAL["ibushi"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the common stone base
    c.hline(5, 27, 30, pave[0])
    c.hline(3, 28, 29, ink[0])
    c.set(2, 28, pave[0])
    c.set(29, 29, pave[0])
    c.vline(29, 24, 28, pave[0])
    c.vline(29, 27, 28, ink[0])

    # 2. Common stone base (3/4 top-down slab: top plane y=20..23, front face y=24..28)
    # Outlines
    c.hline(3, 27, 20, stone[0])
    c.vline(2, 21, 27, stone[0])
    c.vline(28, 21, 27, stone[0])
    c.hline(3, 27, 28, stone[0])

    # Top plane of base (y=21..23)
    c.rect(3, 21, 27, 23, stone[4])
    c.rect(3, 21, 16, 22, stone[5])
    c.hline(3, 13, 21, stone[6])
    c.vline(3, 21, 23, stone[6])
    c.rect(22, 21, 27, 23, stone[3])
    # Front bevel arris line (y=23)
    c.hline(3, 15, 23, stone[6])
    c.hline(16, 23, 23, stone[5])
    c.hline(24, 27, 23, stone[4])

    # Front face of base (y=24..27)
    c.rect(3, 24, 15, 25, stone[3])
    c.rect(16, 24, 27, 25, stone[2])
    c.rect(3, 26, 12, 27, stone[2])
    c.rect(13, 26, 27, 27, stone[1])
    c.vline(3, 24, 26, stone[4])
    # Chiseled stone masonry details
    c.set(9, 25, stone[1])
    c.set(10, 25, stone[4])
    c.set(10, 26, stone[1])
    c.set(24, 25, stone[1])
    c.set(25, 25, stone[3])

    # Grounding ambient shadow on stone top under book and statue
    c.hline(4, 27, 22, stone[2])

    # 3. Thick upright blue book on the left half of the base (x=4..13, y=3..22)
    # Top plane of upright book (y=3..8): covers + recessed cream page block
    c.hline(5, 12, 3, blue[0])
    c.vline(4, 4, 21, blue[0])
    c.vline(13, 4, 21, blue[0])
    c.hline(5, 12, 22, blue[0])

    # Left & right thick cover boards on top plane
    c.vline(5, 4, 7, blue[5])
    c.vline(12, 4, 7, blue[3])
    c.hline(6, 11, 4, cream[2])
    # Cream page block visible from 3/4 top-down
    c.rect(6, 5, 11, 7, cream[5])
    c.hline(6, 9, 5, cream[6])
    c.vline(7, 5, 7, cream[4])
    c.vline(9, 5, 7, cream[3])
    c.vline(11, 5, 7, cream[4])
    # Curved front spine lip at y=8
    c.hline(5, 8, 8, blue[5])
    c.hline(9, 10, 8, blue[4])
    c.hline(11, 12, 8, blue[3])

    # Front upright spine face (y=9..21, x=5..12)
    c.vline(5, 9, 21, blue[4])
    c.vline(6, 9, 15, blue[5])
    c.vline(6, 16, 21, blue[4])
    c.vline(7, 9, 14, blue[5])
    c.vline(7, 15, 21, blue[4])
    c.rect(8, 9, 9, 21, blue[3])
    c.vline(10, 9, 21, blue[2])
    c.rect(11, 9, 12, 21, blue[1])

    # Gold spine ribs & library emblem
    for rib_y in (11, 19):
        c.set(5, rib_y, yellow[2])
        c.hline(6, 7, rib_y, yellow[5])
        c.hline(8, 9, rib_y, yellow[4])
        c.set(10, rib_y, yellow[3])
        c.set(11, rib_y, yellow[2])
        c.set(12, rib_y, yellow[1])
        c.hline(6, 11, rib_y + 1, blue[1])

    c.rect(7, 14, 9, 16, yellow[4])
    c.set(7, 14, yellow[5])
    c.set(9, 16, yellow[2])
    c.set(8, 15, blue[2])

    # 4. Squat grey walrus statue leaning its shoulder against the blue book (x=14..28, y=6..22)
    # Scanline body construction for smooth sculpted stone volume
    # Head crown & upper arched back (top plane: y=6..13)
    c.hline(17, 21, 6, ibushi[0])
    c.set(16, 7, ibushi[0])
    c.hline(17, 19, 7, ibushi[7])
    c.hline(20, 21, 7, ibushi[6])
    c.set(22, 7, ibushi[0])

    c.set(15, 8, ibushi[0])
    c.hline(16, 19, 8, ibushi[6])
    c.hline(20, 22, 8, ibushi[5])
    c.hline(23, 24, 8, ibushi[0])

    # Leaning left shoulder meets book cleanly at x=14
    c.set(14, 9, ibushi[0])
    c.hline(15, 16, 9, ibushi[6])
    c.set(17, 9, ibushi[7])  # left brow highlight
    c.hline(18, 20, 9, ibushi[5])
    c.hline(21, 22, 9, ibushi[6])  # right brow highlight
    c.hline(23, 24, 9, ibushi[4])
    c.set(25, 9, ibushi[0])

    # Row 10: eyes + broad upper back
    c.hline(14, 16, 10, ibushi[6])
    c.set(17, 10, ibushi[0])  # left carved eye
    c.hline(18, 21, 10, ibushi[5])
    c.set(22, 10, ibushi[0])  # right carved eye
    c.set(23, 10, ibushi[3])
    c.hline(24, 25, 10, ibushi[4])
    c.set(26, 10, ibushi[0])

    # Row 11: snout bridge, nostrils, leaning shoulder & rounded haunch
    c.hline(14, 15, 11, ibushi[5])
    c.hline(16, 17, 11, ibushi[6])
    c.set(18, 11, ibushi[1])  # left nostril
    c.hline(19, 20, 11, ibushi[5])
    c.set(21, 11, ibushi[1])  # right nostril
    c.set(22, 11, ibushi[4])
    c.set(23, 11, ibushi[2])  # neck fold crease
    c.hline(24, 25, 11, ibushi[4])
    c.set(26, 11, ibushi[3])
    c.set(27, 11, ibushi[0])

    # Rows 12..21: solid squat torso, shoulder flush against x=13 book, right flank & flippers
    for y in range(12, 22):
        c.rect(14, y, 26, y, ibushi[3])
        c.set(27, y, ibushi[0])

    # Refine right body contour & shading (x=23..28)
    c.vline(14, 12, 15, ibushi[5])  # lit upper leaning shoulder
    c.vline(14, 16, 19, ibushi[3])  # lower leaning shoulder pressed into book
    c.vline(15, 12, 15, ibushi[4])
    c.vline(23, 12, 15, ibushi[2])  # carved neck/shoulder fold
    c.rect(24, 12, 25, 15, ibushi[4])
    c.vline(26, 12, 16, ibushi[2])
    c.rect(24, 16, 25, 18, ibushi[3])
    c.vline(26, 17, 18, ibushi[1])

    # Broad splayed right stone flipper on base (x=23..28, y=19..22)
    c.set(28, 20, ibushi[0])
    c.set(28, 21, ibushi[0])
    c.hline(24, 27, 19, ibushi[4])
    c.set(28, 19, ibushi[0])
    c.hline(24, 27, 20, ibushi[3])
    c.hline(23, 27, 21, ibushi[2])
    c.set(25, 21, ibushi[1])  # flipper toe groove
    c.set(27, 21, ibushi[1])
    c.hline(23, 27, 22, ibushi[0])

    # Left front flipper tucked beside book on stone base (x=14..16, y=19..22)
    c.hline(14, 16, 19, ibushi[4])
    c.hline(14, 16, 20, ibushi[3])
    c.hline(14, 16, 21, ibushi[2])
    c.set(15, 21, ibushi[1])
    c.hline(14, 16, 22, ibushi[0])

    # Chest folds between flippers/tusks (x=17..23, y=16..22)
    c.rect(17, 17, 22, 21, ibushi[2])
    c.hline(18, 21, 18, ibushi[1])
    c.hline(18, 21, 19, ibushi[3])
    c.hline(18, 21, 20, ibushi[1])
    c.hline(17, 22, 22, ibushi[0])

    # Plump bilobed whiskered muzzle (x=16..23, y=12..15)
    # Left whisker pad
    c.rect(16, 12, 19, 15, ibushi[5])
    c.hline(16, 18, 12, ibushi[6])
    c.set(16, 13, ibushi[6])
    # Right whisker pad
    c.rect(20, 12, 23, 15, ibushi[4])
    c.set(20, 12, ibushi[5])
    c.vline(23, 13, 15, ibushi[3])
    # Central philtrum cleft & whisker follicle dots
    c.vline(19, 13, 15, ibushi[3])
    c.set(19, 15, ibushi[2])
    c.set(17, 13, ibushi[2])
    c.set(18, 14, ibushi[2])
    c.set(16, 14, ibushi[3])
    c.set(21, 13, ibushi[2])
    c.set(22, 14, ibushi[1])
    c.set(20, 14, ibushi[2])
    # Under-muzzle lip shadow (y=16)
    c.hline(16, 23, 16, ibushi[1])
    c.hline(19, 20, 16, ibushi[0])

    # 5. Two pale ivory tusks projecting down over the common stone base (y=16..25)
    # Cast shadow on stone base front face right beside projecting tusk tips
    c.vline(18, 23, 25, stone[1])
    c.vline(23, 23, 25, stone[1])

    # Left tusk (x=16..18, tapering to tip at x=17, y=25)
    c.vline(16, 16, 24, cream[0])
    c.vline(18, 16, 20, cream[4])
    c.vline(19, 16, 20, cream[0])
    c.vline(17, 16, 22, cream[6])
    c.set(17, 23, cream[5])
    c.set(17, 24, cream[4])
    c.vline(18, 21, 24, cream[0])
    c.set(17, 25, cream[0])

    # Right tusk (x=21..23, tapering to tip at x=22, y=25)
    c.vline(21, 16, 24, cream[0])
    c.vline(23, 16, 20, cream[3])
    c.vline(24, 16, 20, cream[0])
    c.vline(22, 16, 21, cream[6])
    c.set(22, 22, cream[5])
    c.set(22, 23, cream[4])
    c.set(22, 24, cream[3])
    c.vline(23, 21, 24, cream[0])
    c.set(22, 25, cream[0])

    return c.img


def draw_oak_x_beam(c, x_top, x_bot, y_top, y_bot, cedar, is_front=True, right_side=False):
    dy = float(y_bot - y_top)
    for y in range(y_top, y_bot + 1):
        t = (y - y_top) / dy
        cx = x_top + t * (x_bot - x_top)
        xl = int(math.floor(cx - 1.0))
        if is_front:
            c1 = cedar[4] if right_side else cedar[5]
            c2 = cedar[2] if right_side else cedar[3]
        else:
            c1 = cedar[2] if right_side else cedar[3]
            c2 = cedar[1] if right_side else cedar[2]
        c.set(xl, y, cedar[0])
        c.set(xl + 1, y, c1)
        c.set(xl + 2, y, c2)
        c.set(xl + 3, y, cedar[0])
    # Cap foot cleanly on bottom
    xl_bot = int(math.floor(x_bot - 1.0))
    c.hline(xl_bot, xl_bot + 3, y_bot + 1, cedar[0])


def draw_satchel_desk():
    c = PixelCanvas(32, 32)
    aka = PAL["aka"]
    cha = PAL["cha"]
    cedar = PAL["cedar"]
    darkwood = PAL["darkwood"]
    yellow = PAL["yellow"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the crossed oak trestle feet
    c.hline(3, 28, 30, pave[0])
    c.hline(4, 27, 29, pave[0])
    c.hline(3, 13, 29, ink[0])
    c.hline(18, 28, 29, ink[0])

    # 2. Crossed oak legs underneath (y=16..29) + top stretcher ends (y=8..12)
    # Left & right oak support bar ends peeking out under the opened satchel sides
    c.rect(2, 8, 3, 12, cedar[0])
    c.set(2, 9, cedar[5])
    c.set(2, 10, cedar[4])
    c.set(2, 11, cedar[2])

    c.rect(28, 8, 29, 12, cedar[0])
    c.set(29, 9, cedar[4])
    c.set(29, 10, cedar[3])
    c.set(29, 11, cedar[1])

    # Back diagonal oak legs first
    draw_oak_x_beam(c, 10.5, 4.5, 16, 28, cedar, is_front=False, right_side=False)
    draw_oak_x_beam(c, 25.5, 19.5, 16, 28, cedar, is_front=False, right_side=True)

    # Central horizontal oak stretcher bar joining left and right X-frames (y=22..24)
    c.hline(7, 24, 22, cedar[0])
    c.hline(7, 17, 23, cedar[4])
    c.hline(18, 24, 23, cedar[3])
    c.hline(7, 24, 24, cedar[2])
    c.hline(7, 24, 25, cedar[0])

    # Front diagonal oak legs crossing over
    draw_oak_x_beam(c, 4.5, 10.5, 16, 28, cedar, is_front=True, right_side=False)
    draw_oak_x_beam(c, 19.5, 25.5, 16, 28, cedar, is_front=True, right_side=True)

    # Pivot pins at the X-intersections
    c.set(7, 22, steel[5])
    c.set(8, 23, steel[2])
    c.set(22, 22, steel[4])
    c.set(23, 23, steel[1])

    # Under-desk & under-flap shadow cast across upper oak legs
    for y in (16, 17):
        for x in range(3, 29):
            cur = c.get(x, y)
            if cur in (cedar[5], cedar[4], cedar[3]):
                c.set(x, y, cedar[1])
    for x in range(6, 26):
        if c.get(x, 23) in (cedar[5], cedar[4], cedar[3]):
            c.set(x, 23, cedar[2])

    # 3. Broad leather satchel opened flat across the top (y=5..15, x=3..28)
    # Topplane height: 11px out of 25px total height (~44%)
    # Back outline & rear strap loops
    c.hline(4, 27, 5, aka[0])
    c.rect(8, 4, 10, 5, darkwood[0])
    c.set(9, 4, darkwood[4])
    c.rect(21, 4, 23, 5, darkwood[0])
    c.set(22, 4, darkwood[3])

    # Left and right thick leather satchel side walls / gussets
    c.vline(3, 6, 16, aka[0])
    c.vline(28, 6, 16, aka[0])
    c.set(4, 17, aka[0])
    c.set(27, 17, aka[0])

    # Fill outer leather satchel shell on top plane
    c.rect(4, 6, 27, 15, aka[4])
    c.vline(4, 6, 14, aka[6])  # bright top-left rolled leather edge
    c.vline(5, 6, 14, aka[5])
    c.vline(26, 6, 14, aka[3])
    c.vline(27, 6, 14, aka[2])  # shaded right rolled leather edge

    # Exposed front-left & front-right satchel base corners beside the draped flap
    c.rect(4, 15, 5, 16, aka[2])
    c.set(4, 15, aka[4])
    c.rect(26, 15, 27, 16, aka[1])

    # Stitched top-back leather collar & flattened satchel pocket divider (y=6..7)
    c.hline(5, 18, 6, aka[5])
    c.hline(19, 26, 6, aka[4])
    for sx in range(6, 26, 2):
        c.set(sx, 6, aka[7] if sx < 16 else aka[6])
    c.hline(5, 26, 7, aka[2])
    c.set(15, 6, aka[1])
    c.set(16, 6, aka[5])

    # Flat inner burnished leather writing surface (x=6..25, y=8..14)
    c.rect(6, 8, 25, 14, cha[5])
    c.rect(7, 8, 16, 11, cha[6])  # top-left light across flat writing surface
    c.rect(19, 10, 25, 14, cha[4])
    c.rect(22, 12, 25, 14, cha[3])

    # Tooled leather writing blotter inset border
    c.hline(6, 25, 8, cha[2])
    c.vline(6, 8, 13, cha[2])
    c.vline(25, 8, 13, cha[3])
    c.hline(7, 24, 14, cha[3])
    c.hline(8, 18, 9, cha[7])  # subtle specular edge inside tooled groove
    c.vline(7, 9, 12, cha[6])

    # 4. Buckled leather flap draped smoothly over the near edge (y=15..22, x=5..26)
    # Near-edge cylinder fold highlight at y=15
    c.hline(5, 16, 15, aka[6])
    c.hline(17, 23, 15, aka[5])
    c.hline(24, 26, 15, aka[4])

    # Hanging flap body (y=16..22)
    c.vline(5, 16, 20, aka[0])
    c.vline(26, 16, 20, aka[0])
    c.set(6, 21, aka[0])
    c.set(25, 21, aka[0])
    c.hline(7, 24, 22, aka[0])

    c.rect(6, 16, 16, 17, aka[4])
    c.rect(17, 16, 25, 17, aka[3])
    c.rect(6, 18, 15, 20, aka[3])
    c.rect(16, 18, 25, 20, aka[2])
    c.hline(7, 14, 21, aka[2])
    c.hline(15, 24, 21, aka[1])

    # Saddle-stitching trim along the draped flap perimeter
    for sx in (7, 13, 15, 17, 19, 24):
        c.set(sx, 20, aka[5] if sx < 16 else aka[4])
    c.set(6, 17, aka[5])
    c.set(6, 19, aka[5])
    c.set(25, 17, aka[4])
    c.set(25, 19, aka[3])

    # Two vertical dark leather buckle straps (x=9..10 and x=21..22, y=15..23)
    for bx in (9, 21):
        # Strap bend at near edge (y=15) & vertical drop (y=16..23)
        c.set(bx, 14, darkwood[2])
        c.set(bx + 1, 14, darkwood[1])
        c.set(bx, 15, darkwood[5])
        c.set(bx + 1, 15, darkwood[4])
        c.vline(bx - 1, 16, 22, darkwood[0])
        c.vline(bx + 2, 16, 22, darkwood[0])
        c.vline(bx, 16, 22, darkwood[4])
        c.vline(bx + 1, 16, 22, darkwood[2])
        # Dangling strap tongue tip extending 1px past flap bottom
        c.hline(bx, bx + 1, 23, darkwood[0])
        c.set(bx, 22, darkwood[3])
        c.set(bx + 1, 22, darkwood[1])

        # Brass buckle (4x3 frame at x=bx-1..bx+2, y=18..20)
        c.rect(bx - 1, 18, bx + 2, 20, yellow[3])
        c.set(bx - 1, 18, yellow[5])
        c.set(bx, 18, yellow[5])
        c.set(bx + 1, 18, yellow[4])
        c.set(bx + 2, 18, yellow[2])
        c.set(bx - 1, 19, yellow[4])
        c.set(bx + 2, 19, yellow[1])
        c.set(bx, 19, darkwood[1])      # buckle inner opening
        c.set(bx + 1, 19, yellow[5])    # brass buckle prong
        c.set(bx - 1, 20, yellow[2])
        c.hline(bx, bx + 1, 20, yellow[3])
        c.set(bx + 2, 20, yellow[0])

    return c.img


def draw_petal_book_bin():
    c = PixelCanvas(32, 32)
    red = PAL["red"]
    maple = PAL["maple"]
    wood = PAL["wood"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    cream = PAL["cream"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the tulip floor bin
    c.hline(8, 23, 30, pave[0])
    c.hline(6, 25, 29, pave[0])
    c.hline(8, 23, 29, ink[0])
    c.set(7, 28, pave[0])
    c.set(24, 28, pave[0])

    # 2. Turned wooden floor plinth ring under the tulip petals (y=26..28, x=9..22)
    c.hline(9, 22, 28, wood[0])
    c.vline(8, 26, 27, wood[0])
    c.vline(23, 26, 27, wood[0])
    c.hline(9, 13, 26, wood[5])
    c.hline(14, 18, 26, wood[4])
    c.hline(19, 22, 26, wood[2])
    c.hline(9, 12, 27, wood[4])
    c.hline(13, 18, 27, wood[3])
    c.hline(19, 22, 27, wood[1])

    # 3. Back thick red wooden petal (Petal 1 of 4: tip at x=15..16, y=2)
    c.hline(15, 16, 2, red[0])
    c.set(14, 3, red[0])
    c.set(15, 3, red[5])
    c.set(16, 3, red[4])
    c.set(17, 3, red[0])

    c.set(13, 4, red[0])
    c.hline(14, 15, 4, red[5])
    c.hline(16, 17, 4, red[4])
    c.set(18, 4, red[0])

    c.set(12, 5, red[0])
    c.hline(13, 14, 5, red[5])
    c.hline(15, 16, 5, maple[2])
    c.hline(17, 18, 5, red[4])
    c.set(19, 5, red[0])

    for y in range(6, 12):
        c.set(11, y, red[0])
        c.set(12, y, red[4])
        c.hline(13, 15, y, maple[2])
        c.hline(16, 18, y, maple[1])
        c.set(19, y, red[3])
        c.set(20, y, red[0])

    # Interior dark bin cavity fill so no background gaps appear between books and petals
    c.rect(6, 9, 25, 18, maple[1])
    c.rect(12, 10, 19, 18, maple[0])

    # 4. Four broad yellow and blue book covers projecting between the 4 petal tips
    # Book A (Back-Left notch between Back & Left tips): Broad YELLOW book (x=5..14, y=3..12)
    c.hline(7, 13, 3, yellow[0])
    c.vline(5, 5, 11, yellow[0])
    c.set(6, 4, yellow[0])
    c.vline(14, 4, 11, yellow[0])
    # Top thickness: yellow back board + cream page block
    c.hline(7, 13, 4, cream[6])
    c.set(7, 4, yellow[5])
    c.hline(6, 13, 5, cream[5])
    c.set(6, 5, yellow[5])
    c.set(10, 5, cream[3])
    c.set(12, 5, cream[3])
    # Broad front yellow cover
    c.rect(6, 6, 13, 12, yellow[4])
    c.hline(6, 10, 6, yellow[5])
    c.vline(6, 6, 10, yellow[5])
    c.vline(13, 6, 12, yellow[3])
    c.vline(7, 6, 11, yellow[2])  # spine groove
    c.rect(9, 7, 11, 8, yellow[5])

    # Book B (Back-Right notch between Back & Right tips): Broad BLUE book (x=17..26, y=3..12)
    c.hline(18, 24, 3, blue[0])
    c.set(25, 4, blue[0])
    c.vline(26, 5, 11, blue[0])
    c.vline(17, 4, 11, blue[0])
    # Top thickness: blue back board + cream page block
    c.hline(18, 24, 4, cream[5])
    c.set(24, 4, blue[4])
    c.hline(18, 25, 5, cream[4])
    c.set(25, 5, blue[3])
    c.set(20, 5, cream[2])
    c.set(22, 5, cream[2])
    # Broad front blue cover
    c.rect(18, 6, 25, 12, blue[3])
    c.rect(18, 6, 21, 9, blue[4])
    c.hline(18, 21, 6, blue[5])
    c.vline(25, 6, 12, blue[2])
    c.vline(24, 6, 11, blue[1])  # right spine/cover groove
    c.rect(20, 7, 22, 8, blue[5])

    # Book C (Front-Left notch between Left & Front tips): Broad BLUE book (x=6..14, y=8..17)
    c.hline(7, 13, 8, blue[0])
    c.vline(6, 9, 16, blue[0])
    c.vline(14, 9, 16, blue[0])
    # Visible top pages + cover rim
    c.hline(7, 13, 9, cream[6])
    c.set(7, 9, blue[5])
    c.hline(7, 13, 10, blue[5])
    c.hline(8, 12, 10, cream[4])
    # Broad blue cover face projecting forward-left
    c.rect(7, 11, 13, 17, blue[4])
    c.vline(7, 11, 15, blue[5])
    c.vline(13, 11, 17, blue[2])
    c.rect(9, 12, 11, 14, blue[5])
    c.set(10, 13, yellow[4])

    # Book D (Front-Right notch between Front & Right tips): Broad YELLOW book (x=17..25, y=8..17)
    c.hline(18, 24, 8, yellow[0])
    c.vline(17, 9, 16, yellow[0])
    c.vline(25, 9, 16, yellow[0])
    # Visible top pages + cover rim
    c.hline(18, 24, 9, cream[5])
    c.set(24, 9, yellow[4])
    c.hline(18, 24, 10, yellow[4])
    c.hline(19, 23, 10, cream[3])
    # Broad yellow cover face projecting forward-right
    c.rect(18, 11, 24, 17, yellow[3])
    c.rect(18, 11, 21, 15, yellow[4])
    c.hline(18, 20, 11, yellow[5])
    c.vline(24, 11, 17, yellow[2])
    c.rect(20, 12, 22, 14, yellow[5])
    c.set(21, 13, yellow[2])

    # 5. Left & Right thick red wooden petals (Petals 2 & 3) cupping the sides
    left_outer = {
        8: 3, 9: 2, 10: 2, 11: 2, 12: 2, 13: 2, 14: 2, 15: 2,
        16: 3, 17: 3, 18: 3, 19: 4, 20: 4, 21: 5, 22: 5, 23: 6, 24: 7, 25: 8, 26: 9
    }
    # Left Petal: pointed tip at (3,8), thick 2px top wooden bevel sloping down-right
    for x in range(2, 12):
        y_top = 8 if x <= 3 else 8 + (x - 3)
        for y in range(y_top, 27):
            if x < left_outer.get(y, 32):
                continue
            if x == left_outer.get(y, 32) or y == y_top or y == 26:
                c.set(x, y, red[0])
            elif y <= y_top + 2:
                # 2px thick lit wooden petal rim
                c.set(x, y, red[5] if x <= 8 else red[4])
            else:
                # Curved tulip exterior shaded from bright top-left to deeper bottom
                if x <= left_outer[y] + 2 and y <= 19:
                    c.set(x, y, red[5])
                elif y <= 20 and x <= 8:
                    c.set(x, y, red[4])
                elif y <= 23:
                    c.set(x, y, red[3])
                else:
                    c.set(x, y, red[2])
    # Subtle wood grain streak on left petal
    c.vline(5, 14, 19, red[3])
    c.vline(6, 15, 20, red[4])

    # Right Petal: symmetric tulip silhouette on x=20..29, shaded darker on right
    for x in range(20, 30):
        mx = 31 - x
        y_top = 8 if mx <= 3 else 8 + (mx - 3)
        for y in range(y_top, 27):
            r_outer = 31 - left_outer.get(y, 32)
            if x > r_outer:
                continue
            if x == r_outer or y == y_top or y == 26:
                c.set(x, y, red[0])
            elif y <= y_top + 2:
                # 2px thick upward-facing wooden bevel
                c.set(x, y, red[4] if x <= 25 else red[3])
            else:
                if x >= r_outer - 2 and y >= 15:
                    c.set(x, y, red[1])
                elif y <= 18 and x <= 25:
                    c.set(x, y, red[3])
                elif y <= 22 and x <= 26:
                    c.set(x, y, red[2])
                else:
                    c.set(x, y, red[1])
    # Wood grain detail on right petal
    c.vline(26, 13, 18, red[2])
    c.vline(25, 15, 20, red[1])

    # 6. Front center thick red wooden petal (Petal 4 of 4: tip at x=15..16, y=11)
    front_half_w = {
        11: 1, 12: 2, 13: 3, 14: 4, 15: 5, 16: 6,
        17: 7, 18: 7, 19: 7, 20: 7, 21: 6, 22: 6, 23: 5, 24: 5, 25: 4, 26: 3
    }
    for y in range(11, 27):
        hw = front_half_w[y]
        xl = 16 - hw
        xr = 15 + hw
        for x in range(xl, xr + 1):
            y_slope = 11 + (15 - x) if x <= 15 else 11 + (x - 16)
            if x == xl or x == xr or y == y_slope or y == 26:
                c.set(x, y, red[0])
            elif y <= y_slope + 2:
                # 2px thick carved wooden top bevel on the front tulip petal
                c.set(x, y, red[5] if x <= 15 else red[4])
            else:
                # Sculpted 3D tulip belly with top-left wood sheen and right/bottom shade
                if 11 <= x <= 13 and 15 <= y <= 20:
                    c.set(x, y, red[5])
                elif x <= 15 and y <= 22:
                    c.set(x, y, red[4])
                elif x <= 18 and y <= 23:
                    c.set(x, y, red[3])
                elif x <= 19 and y <= 24:
                    c.set(x, y, red[2])
                else:
                    c.set(x, y, red[1])

    # Subtle carved wood grain & overlap contact shadow along front petal seams
    c.vline(15, 17, 22, red[3])
    c.vline(17, 18, 23, red[2])
    for y in range(18, 25):
        xl = 16 - front_half_w[y]
        xr = 15 + front_half_w[y]
        if c.get(xl - 1, y) in (red[4], red[3], red[2]):
            c.set(xl - 1, y, red[1])
        if c.get(xr + 1, y) in (red[3], red[2]):
            c.set(xr + 1, y, red[1])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-library-walrus-bookend": draw_walrus_bookend(),
        "fa-library-satchel-desk": draw_satchel_desk(),
        "fa-library-petal-book-bin": draw_petal_book_bin(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, expected_size=(32, 32))
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()