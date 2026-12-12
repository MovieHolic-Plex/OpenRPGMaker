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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class PixelCanvas:
    def __init__(self, width: int, height: int):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.px = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def pset(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = col

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.pset(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.pset(x, y, col)

    def rect(self, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        self.draw.rectangle([x1, y1, x2, y2], fill=col)


def validate_image(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    px = img.load()
    w, h = img.size
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Invalid alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(f"Non-palette RGB {(r, g, b)} at ({x}, {y})")
    if opaque_count == 0:
        raise ValueError("Sprite contains no opaque pixels")


def draw_grooming_step() -> Image.Image:
    """fa-dwarven-mine-pony-grooming-step (32x32)"""
    c = PixelCanvas(32, 32)
    iron = PAL["kuro"]
    leather = PAL["wood"]
    copper = PAL["orange"]
    bristle = PAL["straw"]
    brushwood = PAL["darkwood"]
    shd = PAL["pavement"]

    # 1. Soft opaque contact shadow under splayed feet, frame, and side pocket
    c.hline(3, 25, 25, shd[1])
    c.hline(2, 28, 26, shd[1])
    c.hline(4, 24, 26, shd[0])
    c.hline(2, 27, 27, shd[1])
    c.hline(3, 23, 27, shd[0])
    c.hline(1, 8, 28, shd[1])
    c.hline(2, 7, 28, shd[0])
    c.hline(17, 25, 28, shd[1])
    c.hline(18, 24, 28, shd[0])
    c.hline(1, 7, 29, shd[1])
    c.hline(2, 6, 29, shd[0])
    c.hline(18, 25, 29, shd[1])
    c.hline(19, 24, 29, shd[0])
    c.hline(2, 6, 30, shd[1])
    c.hline(19, 23, 30, shd[1])

    # 2. Back splayed iron feet & forged horizontal stretcher bar
    # Back-left leg
    c.rect(5, 18, 7, 21, iron[1])
    c.rect(4, 21, 6, 24, iron[1])
    c.vline(4, 20, 24, iron[0])
    c.vline(7, 18, 23, iron[0])
    c.hline(4, 6, 24, iron[0])
    c.pset(5, 20, iron[2])
    c.pset(5, 22, iron[2])

    # Back-right leg
    c.rect(17, 18, 19, 21, iron[1])
    c.rect(18, 21, 20, 24, iron[1])
    c.vline(17, 18, 23, iron[0])
    c.vline(20, 20, 24, iron[0])
    c.hline(18, 20, 24, iron[0])

    # Horizontal iron stretcher bar connecting splayed legs
    c.hline(5, 19, 21, iron[0])
    c.hline(5, 13, 22, iron[4])
    c.hline(14, 19, 22, iron[2])
    c.hline(5, 19, 23, iron[0])
    for rx in (8, 12, 16):
        c.pset(rx, 22, iron[6])

    # 3. Iron under-seat apron frame
    c.rect(3, 16, 21, 18, iron[2])
    c.vline(3, 16, 18, iron[0])
    c.vline(21, 16, 18, iron[0])
    c.hline(4, 11, 17, iron[3])
    c.hline(12, 20, 17, iron[2])
    c.hline(8, 16, 18, iron[0])
    # Dwarven decorative arch cutout under center apron
    c.hline(9, 15, 18, iron[0])
    for rx in (7, 12, 17):
        c.pset(rx, 17, iron[5])

    # 4. Front splayed iron feet (flaring outward with heavy hoof pads)
    # Front-left leg
    fl_spans = [
        (18, 3, 6),
        (19, 3, 6),
        (20, 2, 5),
        (21, 2, 5),
        (22, 2, 5),
        (23, 2, 5),
        (24, 1, 5),
        (25, 1, 5),
        (26, 1, 6),
        (27, 1, 6),
        (28, 1, 6),
    ]
    for y, x1, x2 in fl_spans:
        c.pset(x1, y, iron[0])
        c.pset(x2, y, iron[0])
        for x in range(x1 + 1, x2):
            if x == x1 + 1:
                c.pset(x, y, iron[5] if y < 26 else iron[6])
            elif x == x1 + 2:
                c.pset(x, y, iron[3])
            else:
                c.pset(x, y, iron[2])
    c.hline(1, 6, 28, iron[0])
    c.pset(5, 26, iron[4])

    # Front-right leg
    fr_spans = [
        (18, 18, 21),
        (19, 18, 21),
        (20, 19, 22),
        (21, 19, 22),
        (22, 19, 22),
        (23, 19, 22),
        (24, 19, 23),
        (25, 19, 23),
        (26, 18, 23),
        (27, 18, 24),
        (28, 18, 24),
    ]
    for y, x1, x2 in fr_spans:
        c.pset(x1, y, iron[0])
        c.pset(x2, y, iron[0])
        for x in range(x1 + 1, x2):
            if x == x1 + 1:
                c.pset(x, y, iron[4])
            elif x == x2 - 1:
                c.pset(x, y, iron[1])
            else:
                c.pset(x, y, iron[2])
    c.hline(18, 24, 28, iron[0])
    c.pset(23, 26, iron[0])

    # 5. Wide leather-topped stool cushion (3/4 top plane y=4..12 + front bolster y=13..16)
    c.hline(4, 20, 4, leather[0])
    c.pset(3, 5, leather[0])
    c.pset(21, 5, leather[0])
    c.hline(4, 14, 5, leather[6])
    c.hline(15, 20, 5, leather[5])

    for y in range(6, 12):
        c.pset(2, y, leather[0])
        c.pset(22, y, leather[0])
        for x in range(3, 22):
            if x == 3:
                c.pset(x, y, leather[6] if y < 10 else leather[5])
            elif x + y <= 18:
                c.pset(x, y, leather[5])
            elif x < 18:
                c.pset(x, y, leather[4])
            else:
                c.pset(x, y, leather[3])

    # Saddle-leather top stitching & three tufted dimples
    for sx in range(5, 20, 2):
        c.pset(sx, 6, leather[6])
        c.pset(sx, 11, leather[3])
    for tx in (7, 12, 17):
        c.pset(tx, 8, leather[1])
        c.pset(tx + 1, 8, leather[2])
        c.pset(tx, 9, leather[2])
        c.pset(tx - 1, 8, leather[6])
        c.pset(tx, 7, leather[6])

    # Front bullnose roll between top plane and front vertical skirt
    c.pset(2, 12, leather[0])
    c.pset(22, 12, leather[0])
    c.hline(3, 14, 12, leather[6])
    c.hline(15, 19, 12, leather[5])
    c.hline(20, 21, 12, leather[3])

    # Front vertical skirt of padded leather + copper tacks
    for y, shades in ((13, (leather[4], leather[3], leather[2])),
                      (14, (leather[3], leather[2], leather[1])),
                      (15, (leather[2], leather[1], leather[1]))):
        c.pset(2, y, leather[0])
        c.pset(22, y, leather[0])
        c.hline(3, 10, y, shades[0])
        c.hline(11, 17, y, shades[1])
        c.hline(18, 21, y, shades[2])

    for tack_x in (4, 7, 10, 13, 16, 19):
        c.pset(tack_x, 14, copper[4])

    c.hline(3, 21, 16, leather[0])

    # 6. Large oval brush seated bristles-up + copper side pocket (x=20..30, y=6..24)
    # Back lip of copper pocket behind brush
    c.hline(22, 29, 13, copper[0])

    # Upright bristles top plane (oval footprint, y=6..10)
    c.hline(23, 28, 6, bristle[0])
    brush_top_rows = [
        (7, 22, 29),
        (8, 21, 30),
        (9, 21, 30),
        (10, 21, 30),
    ]
    for y, x1, x2 in brush_top_rows:
        c.pset(x1, y, bristle[0])
        c.pset(x2, y, bristle[0])
        for x in range(x1 + 1, x2):
            # Bristle tuft stipple lit from top-left
            if (x + y) % 2 == 0:
                col = bristle[5] if x <= 25 else bristle[4]
            else:
                col = bristle[4] if x <= 26 else bristle[3]
            if y == 10 and x <= 27:
                col = bristle[5] if x % 2 == 0 else bristle[4]
            c.pset(x, y, col)

    # Upright bristle front strands (y=11..13)
    for y in range(11, 14):
        x1, x2 = (21, 30) if y < 13 else (22, 29)
        c.pset(x1, y, bristle[0])
        c.pset(x2, y, bristle[0])
        for x in range(x1 + 1, x2):
            if x % 2 == 0:
                col = bristle[4] if x <= 25 else bristle[2]
            else:
                col = bristle[3] if x <= 25 else bristle[1]
            c.pset(x, y, col)

    # Oval wooden brush block base peeking above pocket lip (y=13..15)
    c.pset(21, 13, brushwood[0])
    c.pset(30, 13, brushwood[0])
    c.pset(21, 14, brushwood[0])
    c.pset(30, 14, brushwood[0])
    c.hline(22, 25, 14, brushwood[5])
    c.hline(26, 27, 14, brushwood[4])
    c.hline(28, 29, 14, brushwood[2])

    # Copper mounting strap bolted to stool side
    c.rect(20, 14, 21, 20, copper[0])
    c.vline(20, 15, 19, copper[3])
    c.pset(20, 15, copper[5])
    c.pset(20, 19, copper[5])

    # Rolled front rim & hammered body of copper side pocket (y=15..24)
    c.pset(21, 15, copper[0])
    c.pset(30, 15, copper[0])
    c.hline(22, 24, 15, copper[5])
    c.hline(25, 27, 15, copper[4])
    c.hline(28, 29, 15, copper[3])

    pocket_rows = [
        (16, 21, 30),
        (17, 21, 30),
        (18, 21, 30),
        (19, 21, 30),
        (20, 21, 30),
        (21, 21, 30),
        (22, 22, 29),
        (23, 22, 29),
    ]
    for y, x1, x2 in pocket_rows:
        c.pset(x1, y, copper[0])
        c.pset(x2, y, copper[0])
        for x in range(x1 + 1, x2):
            if y == 16:
                c.pset(x, y, copper[1])
            elif x <= 23:
                c.pset(x, y, copper[5] if (x == 23 and 17 <= y <= 20) else copper[4])
            elif x <= 26:
                c.pset(x, y, copper[3])
            elif x <= 28:
                c.pset(x, y, copper[2])
            else:
                c.pset(x, y, copper[1])

    # Copper pocket bottom rivets & lower outline
    for rx in (23, 26, 28):
        c.pset(rx, 22, copper[4])
    c.hline(23, 28, 24, copper[0])

    return c.img


def draw_chess_clock() -> Image.Image:
    """fa-dwarven-chess-clock (32x16)"""
    c = PixelCanvas(32, 16)
    iron = PAL["kuro"]
    copper = PAL["orange"]
    ivory = PAL["cream"]
    hand_dark = PAL["kuro"][0]
    hand_mid = PAL["ink"][0]
    shd = PAL["pavement"]

    # 1. Soft opaque contact shadow at base (y=14..15)
    c.hline(2, 29, 15, shd[1])
    c.hline(4, 27, 15, shd[0])
    c.pset(1, 14, shd[1])
    c.pset(30, 14, shd[1])

    # 2. Dark iron wedge top plane (y=1..5, widening forward in 3/4 view)
    c.hline(4, 27, 1, iron[0])

    top_rows = [
        (2, 3, 28),
        (3, 3, 28),
        (4, 2, 29),
    ]
    for y, x1, x2 in top_rows:
        c.pset(x1, y, iron[0])
        c.pset(x2, y, iron[0])
        for x in range(x1 + 1, x2):
            if x <= 14:
                c.pset(x, y, iron[4])
            elif x <= 23:
                c.pset(x, y, iron[3])
            else:
                c.pset(x, y, iron[2])

    # Front bevel edge of wedge top plane (y=5)
    c.pset(2, 5, iron[0])
    c.pset(29, 5, iron[0])
    c.hline(3, 13, 5, iron[6])
    c.hline(14, 23, 5, iron[5])
    c.hline(24, 28, 5, iron[4])

    # 3. Two chunky copper push-buttons on top plane
    # Left push-button (raised active position: x=6..11, y=0..4)
    c.hline(7, 10, 0, copper[0])
    c.pset(6, 1, copper[0])
    c.pset(7, 1, copper[5])
    c.pset(8, 1, copper[5])
    c.pset(9, 1, copper[4])
    c.pset(10, 1, copper[4])
    c.pset(11, 1, copper[0])

    c.pset(6, 2, copper[0])
    c.pset(7, 2, copper[4])
    c.pset(8, 2, copper[3])
    c.pset(9, 2, copper[3])
    c.pset(10, 2, copper[2])
    c.pset(11, 2, copper[0])

    c.pset(6, 3, copper[0])
    c.pset(7, 3, copper[3])
    c.pset(8, 3, copper[2])
    c.pset(9, 3, copper[2])
    c.pset(10, 3, copper[1])
    c.pset(11, 3, copper[0])

    c.hline(6, 11, 4, copper[0])
    c.pset(7, 4, copper[2])
    c.pset(8, 4, copper[1])
    c.pset(12, 3, iron[1])
    c.pset(12, 4, iron[1])

    # Right push-button (depressed resting position: x=20..25, y=1..4)
    c.hline(21, 24, 1, copper[0])
    c.pset(20, 2, copper[0])
    c.pset(21, 2, copper[5])
    c.pset(22, 2, copper[5])
    c.pset(23, 2, copper[4])
    c.pset(24, 2, copper[3])
    c.pset(25, 2, copper[0])

    c.pset(20, 3, copper[0])
    c.pset(21, 3, copper[4])
    c.pset(22, 3, copper[3])
    c.pset(23, 3, copper[2])
    c.pset(24, 3, copper[1])
    c.pset(25, 3, copper[0])

    c.hline(20, 25, 4, copper[0])
    c.pset(21, 4, copper[2])
    c.pset(22, 4, copper[1])
    c.pset(26, 3, iron[1])
    c.pset(26, 4, iron[1])

    # 4. Dark iron wedge front face & flared base feet (y=6..14)
    for y in range(6, 13):
        c.pset(2, y, iron[0])
        c.pset(29, y, iron[0])
        for x in range(3, 29):
            if x == 3:
                c.pset(x, y, iron[4] if y < 10 else iron[3])
            elif x <= 15:
                c.pset(x, y, iron[2])
            else:
                c.pset(x, y, iron[1])

    # Flared heavy iron base lip (y=13..14)
    c.pset(1, 13, iron[0])
    c.pset(30, 13, iron[0])
    c.hline(2, 4, 13, iron[4])
    c.hline(5, 26, 13, iron[2])
    c.hline(27, 29, 13, iron[2])
    c.hline(1, 30, 14, iron[0])

    # Center iron pillar detail between dials (x=15..16)
    c.vline(15, 6, 13, iron[3])
    c.vline(16, 6, 13, iron[1])
    c.pset(15, 7, iron[5])
    c.pset(15, 12, iron[5])

    # 5. Two round 8x8 ivory dials side by side (y=6..13)
    # Left dial at x0=5 (x=5..12), Right dial at x0=19 (x=19..26)
    circle_offsets = [
        (0, 2, 5),  # width 4
        (1, 1, 6),  # width 6
        (2, 0, 7),  # width 8
        (3, 0, 7),  # width 8
        (4, 0, 7),  # width 8
        (5, 0, 7),  # width 8
        (6, 1, 6),  # width 6
        (7, 2, 5),  # width 4
    ]

    for x0 in (5, 19):
        for dy, dx1, dx2 in circle_offsets:
            y = 6 + dy
            # Dark iron socket rim flanking the round ivory dial
            c.pset(x0 + dx1 - 1, y, iron[0])
            c.pset(x0 + dx2 + 1, y, iron[0])
            for dx in range(dx1, dx2 + 1):
                x = x0 + dx
                if dy == 0:
                    col = ivory[0] if dx == dx1 else ivory[2]
                elif dx == dx1 and dy <= 4:
                    col = ivory[2]
                elif dy == 7 or (dx == dx2 and dy >= 5):
                    col = ivory[4]
                elif dx + dy >= 10:
                    col = ivory[6]
                else:
                    col = ivory[5]
                c.pset(x, y, col)

        # Subtle dial cardinal hour ticks
        c.pset(x0 + 3, 6, ivory[1])
        c.pset(x0 + 7, 9, ivory[2])
        c.pset(x0 + 4, 13, ivory[2])
        c.pset(x0 + 0, 9, ivory[1])

    # 6. Broad black hands on each ivory dial
    # Left dial hands (12 o'clock and ~8 o'clock, 2px broad)
    left_hands = [
        (8, 7, hand_dark), (9, 7, hand_dark),
        (8, 8, hand_dark), (9, 8, hand_dark),
        (8, 9, hand_dark), (9, 9, hand_dark),
        (7, 9, hand_mid),
        (6, 10, hand_dark), (7, 10, hand_dark), (8, 10, hand_dark),
        (7, 11, hand_dark),
    ]
    for hx, hy, hcol in left_hands:
        c.pset(hx, hy, hcol)

    # Right dial hands (12 o'clock and ~4 o'clock, 2px broad)
    right_hands = [
        (22, 7, hand_dark), (23, 7, hand_dark),
        (22, 8, hand_dark), (23, 8, hand_dark),
        (22, 9, hand_dark), (23, 9, hand_dark),
        (24, 9, hand_mid),
        (23, 10, hand_dark), (24, 10, hand_dark), (25, 10, hand_dark),
        (24, 11, hand_dark),
    ]
    for hx, hy, hcol in right_hands:
        c.pset(hx, hy, hcol)

    return c.img


def draw_twin_loaf_carrier() -> Image.Image:
    """fa-dwarven-twin-loaf-carrier (32x32)"""
    c = PixelCanvas(32, 32)
    iron = PAL["kuro"]
    copper = PAL["orange"]
    rye = PAL["soil"]
    slash_light = PAL["cream"]
    slash_mid = PAL["cedar"]
    shd = PAL["pavement"]

    # 1. Soft opaque contact shadow under the twin compartments (y=27..30)
    c.hline(3, 14, 28, shd[0])
    c.hline(17, 28, 28, shd[0])
    c.hline(2, 29, 29, shd[1])
    c.hline(3, 14, 29, shd[0])
    c.hline(17, 28, 29, shd[0])
    c.hline(3, 13, 30, shd[1])
    c.hline(18, 28, 30, shd[1])

    # 2. Central forged iron bridge connecting the two separate compartments (x=15..16, y=16..25)
    c.hline(15, 16, 16, iron[0])
    for y in range(17, 25):
        c.pset(15, y, iron[3])
        c.pset(16, y, iron[1])
    c.pset(15, 18, iron[5])
    c.pset(15, 23, iron[5])
    c.hline(15, 16, 25, iron[0])

    # 3. Back & side 3/4 rims of the two separate square copper compartments
    # Left square compartment: x=3..14, Right square compartment: x=17..28
    for bx in (3, 17):
        # Back rim peeking behind loaf corners (y=13)
        c.hline(bx + 1, bx + 10, 13, copper[0])
        # Side copper rims sloping forward in 3/4 perspective (y=14..17)
        for y in range(14, 18):
            c.pset(bx, y, copper[0])
            c.pset(bx + 1, y, copper[4] if y < 16 else copper[5])
            c.pset(bx + 10, y, copper[3] if y < 16 else copper[2])
            c.pset(bx + 11, y, copper[0])

    # 4. Two domed rye loaves rising from the separate compartments (y=8..17)
    # Left loaf: x=4..13 (10px wide), Right loaf: x=18..27 (10px wide)
    loaf_rows = [
        (8, 2, 7),   # width 6 (top outline)
        (9, 1, 8),   # width 8
        (10, 0, 9),  # width 10
        (11, 0, 9),
        (12, 0, 9),
        (13, 0, 9),
        (14, 0, 9),
        (15, 0, 9),
        (16, 0, 9),
        (17, 0, 9),
    ]

    for lx in (4, 18):
        for y, dx1, dx2 in loaf_rows:
            if y == 8:
                c.hline(lx + dx1, lx + dx2, y, rye[0])
                continue
            c.pset(lx + dx1, y, rye[0])
            c.pset(lx + dx2, y, rye[0])
            for dx in range(dx1 + 1, dx2):
                x = lx + dx
                # 3D domed rye crust shading (top-left light source)
                dist = (dx - 2.5) ** 2 + ((y - 10.5) * 1.15) ** 2
                if y == 17:
                    col = rye[1]
                elif dist <= 3.2:
                    col = rye[5]
                elif dist <= 8.5:
                    col = rye[4]
                elif dist <= 18.0:
                    col = rye[3]
                elif dist <= 29.0:
                    col = rye[2]
                else:
                    col = rye[1]
                c.pset(x, y, col)

        # Diagonal baked rye crust score slashes & flour dusting on each dome
        # Upper-left slash
        c.pset(lx + 2, 12, slash_mid[5])
        c.pset(lx + 3, 11, slash_light[4])
        c.pset(lx + 4, 10, slash_light[4])
        c.pset(lx + 2, 11, rye[1])
        c.pset(lx + 3, 10, rye[1])

        # Lower-right slash
        c.pset(lx + 4, 14, slash_mid[4])
        c.pset(lx + 5, 13, slash_light[3])
        c.pset(lx + 6, 12, slash_mid[5])
        c.pset(lx + 4, 13, rye[1])
        c.pset(lx + 5, 12, rye[1])

        # Subtle rye flour speckles
        c.pset(lx + 6, 10, rye[4])
        c.pset(lx + 2, 14, rye[4])

    # 5. Front rolled rims & square copper compartment walls (y=18..28)
    for bx in (3, 17):
        # Rolled front copper rim (y=18)
        c.pset(bx, 18, copper[0])
        c.pset(bx + 11, 18, copper[0])
        c.hline(bx + 1, bx + 5, 18, copper[5])
        c.hline(bx + 6, bx + 8, 18, copper[4])
        c.hline(bx + 9, bx + 10, 18, copper[3])

        # Under-rim shadow groove (y=19)
        c.pset(bx, 19, copper[0])
        c.pset(bx + 11, 19, copper[0])
        c.hline(bx + 1, bx + 10, 19, copper[1])

        # Square copper front face (y=20..26)
        for y in range(20, 27):
            c.pset(bx, y, copper[0])
            c.pset(bx + 11, y, copper[0])
            for dx in range(1, 11):
                if dx <= 2:
                    col = copper[4] if y <= 24 else copper[3]
                elif dx <= 6:
                    col = copper[3]
                elif dx <= 8:
                    col = copper[2]
                else:
                    col = copper[1]
                c.pset(bx + dx, y, col)

        # Stamped recessed square panel on each copper compartment front (dx=2..9, y=21..25)
        c.hline(bx + 2, bx + 8, 21, copper[1])
        c.vline(bx + 2, 21, 24, copper[1])
        c.hline(bx + 3, bx + 9, 25, copper[4])
        c.vline(bx + 9, 22, 25, copper[3])
        # Corner copper rivets
        c.pset(bx + 1, 20, copper[5])
        c.pset(bx + 10, 20, copper[4])
        c.pset(bx + 1, 26, copper[4])
        c.pset(bx + 10, 26, copper[2])

        # Bottom copper box outline (y=27) & iron corner feet (y=27..28)
        c.hline(bx, bx + 11, 27, copper[0])
        c.rect(bx, 27, bx + 2, 28, iron[0])
        c.pset(bx + 1, 27, iron[3])
        c.rect(bx + 9, 27, bx + 11, 28, iron[0])
        c.pset(bx + 10, 27, iron[2])

    # 6. Single upright forged iron carrying arch & central grip (y=1..22)
    # Side mounting brackets clamped onto outer compartment walls (y=18..22)
    for side_x, inner_x, shade in ((1, 3, iron[4]), (30, 28, iron[3])):
        mid_x = 2 if side_x == 1 else 29
        for y in range(7, 23):
            c.pset(side_x, y, iron[0])
            c.pset(mid_x, y, shade if y < 21 else iron[2])
            c.pset(inner_x, y, iron[0])
        c.hline(min(side_x, inner_x), max(side_x, inner_x), 22, iron[0])
        c.pset(mid_x, 20, iron[6])

    # Curved upper-left iron arch shoulder (y=2..6, x=1..9)
    c.pset(1, 6, iron[0]); c.pset(2, 6, iron[4]); c.pset(3, 6, iron[3]); c.pset(4, 6, iron[0])
    c.pset(2, 5, iron[0]); c.pset(3, 5, iron[5]); c.pset(4, 5, iron[3]); c.pset(5, 5, iron[0])
    c.pset(2, 4, iron[0]); c.pset(3, 4, iron[5]); c.pset(4, 4, iron[4]); c.hline(5, 9, 4, iron[0])
    c.pset(3, 3, iron[0]); c.hline(4, 7, 3, iron[5]); c.hline(8, 9, 3, iron[4])
    c.hline(4, 9, 2, iron[0])

    # Curved upper-right iron arch shoulder (y=2..6, x=22..30)
    c.pset(27, 6, iron[0]); c.pset(28, 6, iron[2]); c.pset(29, 6, iron[3]); c.pset(30, 6, iron[0])
    c.pset(26, 5, iron[0]); c.pset(27, 5, iron[2]); c.pset(28, 5, iron[4]); c.pset(29, 5, iron[0])
    c.hline(22, 26, 4, iron[0]); c.pset(27, 4, iron[3]); c.pset(28, 4, iron[4]); c.pset(29, 4, iron[0])
    c.hline(22, 27, 3, iron[3]); c.pset(28, 3, iron[0])
    c.hline(22, 27, 2, iron[0])

    # Thick central upright carrying grip cylinder (x=10..21, y=1..5)
    c.hline(10, 21, 1, iron[0])
    c.hline(10, 21, 5, iron[0])
    # Grip end collars (x=10 and x=21)
    c.pset(10, 2, iron[6]); c.pset(10, 3, iron[4]); c.pset(10, 4, iron[2])
    c.pset(21, 2, iron[5]); c.pset(21, 3, iron[3]); c.pset(21, 4, iron[1])
    # Knurled iron carrying grip body (x=11..20)
    c.hline(11, 18, 2, iron[6])
    c.hline(19, 20, 2, iron[5])
    for x in range(11, 21):
        c.pset(x, 3, iron[4] if x % 2 == 0 else iron[3])
        c.pset(x, 4, iron[2] if x < 18 else iron[1])

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-mine-pony-grooming-step", (32, 32), draw_grooming_step()),
        ("fa-dwarven-chess-clock", (32, 16), draw_chess_clock()),
        ("fa-dwarven-twin-loaf-carrier", (32, 32), draw_twin_loaf_carrier()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()