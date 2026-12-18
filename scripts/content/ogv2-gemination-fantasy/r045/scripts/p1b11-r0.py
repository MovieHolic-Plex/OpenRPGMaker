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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


class PixelCanvas:
    def __init__(self, width: int = 32, height: int = 32):
        self.width = width
        self.height = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.width and 0 <= y < self.height:
            self.img.putpixel((x, y), color)

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.height:
            xa, xb = max(0, min(x1, x2)), min(self.width - 1, max(x1, x2))
            for x in range(xa, xb + 1):
                self.img.putpixel((x, y), color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.width:
            ya, yb = max(0, min(y1, y2)), min(self.height - 1, max(y1, y2))
            for y in range(ya, yb + 1):
                self.img.putpixel((x, y), color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int] = (32, 32)) -> None:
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
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) is not in palette")


def draw_silk_rabbit_ears_statue() -> Image.Image:
    c = PixelCanvas(32, 32)
    a0, a1 = RAMPS["asphalt"][0], RAMPS["asphalt"][1]
    y0, y1, y2, y3, y4, y5 = RAMPS["yellow"]
    k0, k1, k2, k3, k4, k5 = RAMPS["kuro"][:6]
    s0, s1, s2, s3, s4, s5, s6 = RAMPS["steel"]

    # 1. Soft opaque contact shadow under the square plinth
    c.hline(6, 26, 30, a1)
    c.hline(8, 24, 30, a0)
    c.hline(26, 27, 29, a1)
    c.px(27, 28, a1)

    # 2. Square brass plinth in 3/4 top-down perspective
    # Top horizontal plane (y=19..24)
    c.hline(7, 23, 19, y0)
    c.px(6, 20, y0)
    c.hline(7, 15, 20, y4)
    c.hline(16, 22, 20, y3)
    c.px(23, 20, y2)
    c.px(24, 20, y0)

    c.px(6, 21, y0)
    c.px(7, 21, y5)
    c.hline(8, 14, 21, y4)
    c.hline(15, 21, 21, y3)
    c.hline(22, 23, 21, y2)
    c.px(24, 21, y0)

    c.px(5, 22, y0)
    c.px(6, 22, y5)
    c.hline(7, 8, 22, y4)
    c.hline(9, 21, 22, y2)
    c.hline(22, 24, 22, y2)
    c.px(25, 22, y0)

    c.px(5, 23, y0)
    c.px(6, 23, y4)
    c.hline(7, 8, 23, y3)
    c.hline(9, 22, 23, y1)
    c.hline(23, 24, 23, y2)
    c.px(25, 23, y0)

    # Front bevel lip of the brass plinth top plane
    c.px(5, 24, y0)
    c.hline(6, 13, 24, y5)
    c.hline(14, 20, 24, y4)
    c.hline(21, 24, 24, y3)
    c.px(25, 24, y0)

    # Molded front face of the square brass plinth (y=25..29)
    c.px(5, 25, y0)
    c.hline(6, 13, 25, y2)
    c.hline(14, 24, 25, y1)
    c.px(25, 25, y0)

    c.px(5, 26, y0)
    c.hline(6, 7, 26, y3)
    c.hline(8, 14, 26, y4)
    c.hline(15, 20, 26, y3)
    c.hline(21, 22, 26, y2)
    c.hline(23, 24, 26, y1)
    c.px(25, 26, y0)

    c.px(5, 27, y0)
    c.hline(6, 7, 27, y2)
    c.hline(8, 13, 27, y3)
    c.hline(14, 20, 27, y2)
    c.hline(21, 24, 27, y1)
    c.px(25, 27, y0)

    c.px(4, 28, y0)
    c.hline(5, 12, 28, y4)
    c.hline(13, 19, 28, y3)
    c.hline(20, 23, 28, y2)
    c.hline(24, 25, 28, y1)
    c.px(26, 28, y0)

    c.hline(4, 26, 29, y0)

    # 3. Carved ebony rabbit sitting upright on the plinth
    # Torso, chest, and seated haunches (y=12..23)
    for ry in range(13, 17):
        c.px(9, ry, k0)
        c.px(10, ry, k4)
        c.hline(11, 14, ry, k3)
        c.hline(15, 18, ry, k2)
        c.px(19, ry, k2 if ry < 15 else k1)
        c.px(20, ry, k1)
        c.px(21, ry, k0)
    c.px(10, 14, k5)  # Silky top-left shoulder polish

    # Broad seated haunches & hind knees (y=17..21)
    c.px(8, 17, k0)
    c.px(9, 17, k4)
    c.px(10, 17, k5)
    c.hline(11, 14, 17, k3)
    c.hline(15, 19, 17, k2)
    c.px(20, 17, k3)
    c.px(21, 17, k1)
    c.px(22, 17, k0)

    for ry in range(18, 22):
        c.px(8, ry, k0)
        c.px(9, ry, k4 if ry < 20 else k3)
        c.px(10, ry, k3 if ry < 21 else k2)
        c.px(11, ry, k1 if ry >= 19 else k2)
        c.hline(12, 15, ry, k2)
        c.hline(16, 18, ry, k1)
        c.px(19, ry, k0 if ry >= 19 else k1)
        c.px(20, ry, k2 if ry < 20 else k1)
        c.px(21, ry, k1)
        c.px(22, ry, k0)

    # Carved front paws & hind feet resting on plinth (y=22..23)
    c.px(9, 22, k0)
    c.px(10, 22, k3)
    c.px(11, 22, k2)
    c.px(12, 22, k0)
    c.px(13, 22, k4)
    c.px(14, 22, k3)
    c.px(15, 22, k0)
    c.px(16, 22, k3)
    c.px(17, 22, k2)
    c.px(18, 22, k0)
    c.px(19, 22, k2)
    c.px(20, 22, k1)
    c.px(21, 22, k0)
    c.hline(9, 21, 23, k0)

    # Rabbit head in 3/4 top-down view (y=6..12)
    c.hline(12, 17, 6, k0)
    c.px(11, 7, k0)
    c.hline(12, 14, 7, k5)  # Top-facing cranium crown highlight
    c.hline(15, 17, 7, k4)
    c.px(18, 7, k3)
    c.px(19, 7, k0)

    c.px(10, 8, k0)
    c.hline(11, 15, 8, k4)
    c.hline(16, 17, 8, k3)
    c.hline(18, 19, 8, k2)
    c.px(20, 8, k0)

    c.px(10, 9, k0)
    c.hline(11, 12, 9, k4)
    c.hline(13, 16, 9, k3)
    c.hline(17, 18, 9, k2)
    c.px(19, 9, k1)
    c.px(20, 9, k0)

    # Carved almond eyes and muzzle bridge
    c.px(10, 10, k0)
    c.px(11, 10, k3)
    c.px(12, 10, k0)  # Left eye
    c.px(13, 10, k3)
    c.hline(14, 15, 10, k4)
    c.px(16, 10, k2)
    c.px(17, 10, k0)  # Right eye
    c.px(18, 10, k2)
    c.px(19, 10, k1)
    c.px(20, 10, k0)

    c.px(10, 11, k0)
    c.hline(11, 12, 11, k4)
    c.px(13, 11, k3)
    c.hline(14, 15, 11, k1)  # Carved nose tip
    c.hline(16, 18, 11, k2)
    c.px(19, 11, k1)
    c.px(20, 11, k0)

    c.px(10, 12, k0)
    c.px(11, 12, k2)
    c.hline(12, 13, 12, k1)
    c.hline(14, 16, 12, k0)
    c.hline(17, 19, 12, k1)
    c.px(20, 12, k0)

    # Long upright left ear (y=1..6, x=10..14)
    c.hline(11, 13, 1, k0)
    c.px(10, 2, k0)
    c.px(11, 2, k5)
    c.px(12, 2, k4)
    c.px(13, 2, k3)
    c.px(14, 2, k0)
    for ey in range(3, 7):
        c.px(10, ey, k0)
        c.px(11, ey, k5 if ey == 3 else k4)
        c.px(12, ey, k1 if ey < 6 else k2)  # Carved inner ear groove
        c.px(13, ey, k3 if ey < 5 else k2)
        c.px(14, ey, k0)

    # Long right ear folded sideways (x=16..29, y=4..10)
    c.hline(18, 25, 4, k0)
    c.px(17, 5, k0)
    c.hline(18, 21, 5, k5)  # Bright upward-facing top plane of folded ear
    c.hline(22, 25, 5, k4)
    c.hline(26, 27, 5, k0)

    c.px(16, 6, k0)
    c.px(17, 6, k4)
    c.px(18, 6, k3)
    c.hline(19, 23, 6, k4)
    c.hline(24, 26, 6, k3)
    c.px(27, 6, k2)
    c.px(28, 6, k0)

    c.px(19, 7, k0)
    c.px(20, 7, k2)
    c.hline(21, 25, 7, k1)  # Folded inner hollow
    c.hline(26, 27, 7, k3)
    c.px(28, 7, k2)
    c.px(29, 7, k0)

    c.px(20, 8, k0)
    c.hline(21, 27, 8, k2)
    c.px(28, 8, k1)
    c.px(29, 8, k0)

    c.hline(21, 24, 9, k0)
    c.hline(25, 27, 9, k1)
    c.px(28, 9, k0)
    c.hline(25, 27, 10, k0)

    # 4. Five-pointed silver star set into chest (x=12..18, y=13..19 + s0 bezel)
    star_pixels = {
        (15, 13): s6,
        (15, 14): s6,
        (12, 15): s6,
        (13, 15): s6,
        (14, 15): s6,
        (15, 15): s6,
        (16, 15): s5,
        (17, 15): s4,
        (18, 15): s3,
        (13, 16): s5,
        (14, 16): s6,
        (15, 16): s5,
        (16, 16): s4,
        (17, 16): s3,
        (14, 17): s5,
        (15, 17): s4,
        (16, 17): s3,
        (13, 18): s5,
        (14, 18): s4,
        (16, 18): s3,
        (17, 18): s2,
        (13, 19): s4,
        (17, 19): s2,
    }
    for sx, sy in star_pixels:
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1):
                if (sx + dx, sy + dy) not in star_pixels:
                    c.px(sx + dx, sy + dy, s0)
    for (sx, sy), col in star_pixels.items():
        c.px(sx, sy, col)

    return c.img


def draw_moon_sickle_metronome() -> Image.Image:
    c = PixelCanvas(32, 32)
    a0, a1 = RAMPS["asphalt"][0], RAMPS["asphalt"][1]
    y0, y1, y2, y3, y4, y5 = RAMPS["yellow"]
    w0, w1, w2, w3, w4, w5, w6 = RAMPS["wood"]
    c0, _, _, c3, c4, _, _ = RAMPS["cream"]
    s0, _, _, s3, s4, _, s6 = RAMPS["steel"]

    # 1. Contact shadow under the wide brass foot
    c.hline(7, 29, 30, a1)
    c.hline(9, 13, 30, a0)
    c.hline(23, 28, 30, a0)
    c.hline(13, 23, 29, a0)
    c.px(30, 29, a1)

    # 2. Wide brass foot in 3/4 top-down view (x=6..30, y=20..29)
    # Top horizontal deck (y=20..25)
    c.hline(8, 28, 20, y0)

    c.px(7, 21, y0)
    c.hline(8, 12, 21, y4)
    c.hline(13, 24, 21, y3)
    c.hline(25, 28, 21, y2)
    c.px(29, 21, y0)

    c.px(7, 22, y0)
    c.px(8, 22, y5)
    c.hline(9, 11, 22, y4)
    c.hline(12, 25, 22, y3)
    c.px(26, 22, y1)
    c.hline(27, 28, 22, y2)
    c.px(29, 22, y0)

    c.px(6, 23, y0)
    c.px(7, 23, y5)
    c.hline(8, 10, 23, y4)
    c.px(27, 23, y1)
    c.px(28, 23, y2)
    c.px(29, 23, y1)
    c.px(30, 23, y0)

    c.px(6, 24, y0)
    c.hline(7, 9, 24, y4)
    c.hline(10, 18, 24, y3)
    c.hline(19, 26, 24, y2)
    c.px(27, 24, y1)
    c.hline(28, 29, 24, y2)
    c.px(30, 24, y0)

    # Bright front bevel lip of the wide brass foot
    c.px(6, 25, y0)
    c.hline(7, 17, 25, y5)
    c.hline(18, 25, 25, y4)
    c.hline(26, 29, 25, y3)
    c.px(30, 25, y0)

    # Front face and wide bracket feet (y=26..29)
    c.px(6, 26, y0)
    c.hline(7, 14, 26, y3)
    c.hline(15, 16, 26, y2)
    c.hline(17, 19, 26, y4)
    c.hline(20, 24, 26, y2)
    c.hline(25, 29, 26, y1)
    c.px(30, 26, y0)

    c.px(6, 27, y0)
    c.hline(7, 12, 27, y2)
    c.hline(13, 29, 27, y1)
    c.px(30, 27, y0)

    c.px(6, 28, y0)
    c.hline(7, 10, 28, y3)
    c.px(11, 28, y2)
    c.px(12, 28, y0)
    c.hline(13, 23, 28, y0)
    c.px(24, 28, y0)
    c.hline(25, 27, 28, y2)
    c.hline(28, 29, 28, y1)
    c.px(30, 28, y0)

    c.hline(6, 12, 29, y0)
    c.hline(24, 30, 29, y0)

    # 3. Triangular walnut metronome body (centered at x=18)
    # 3/4 Top plane (truncated pyramid cap, y=2..7)
    c.hline(15, 21, 2, w0)

    c.px(15, 3, w0)
    c.hline(16, 18, 3, w6)
    c.hline(19, 20, 3, w5)
    c.px(21, 3, w0)

    c.px(14, 4, w0)
    c.px(15, 4, w6)
    c.hline(16, 19, 4, w4)
    c.px(20, 4, w3)
    c.px(21, 4, w5)
    c.px(22, 4, w0)

    c.px(14, 5, w0)
    c.hline(15, 18, 5, w5)
    c.hline(19, 21, 5, w4)
    c.px(22, 5, w0)

    c.px(14, 6, w0)
    c.hline(15, 18, 6, w6)
    c.hline(19, 21, 6, w5)
    c.px(22, 6, w0)

    c.px(14, 7, w0)
    c.hline(15, 18, 7, w3)
    c.hline(19, 21, 7, w2)
    c.px(22, 7, w0)

    # Sloping triangular front face & recessed pendulum alcove (y=8..23)
    for ry in range(8, 24):
        dy = ry - 7
        hw = 4 + (dy * 4) // 16
        xl = 18 - hw
        xr = 18 + hw
        if ry == 23:
            c.hline(xl, xr, 23, w0)
            continue
        c.px(xl, ry, w0)
        c.px(xr, ry, w0)
        # Sloping walnut side cheeks
        c.px(xl + 1, ry, w6 if ry <= 14 else w5)
        c.px(xl + 2, ry, w5 if (ry % 4 != 0) else w4)
        c.px(xr - 2, ry, w3 if ry <= 13 else w2)
        c.px(xr - 1, ry, w2 if ry <= 12 else w1)

        # Recessed alcove & 3/4 bottom sill
        if ry == 21:
            c.hline(xl + 3, 18, 21, w5)
            c.hline(19, xr - 3, 21, w4)
        elif ry == 22:
            c.hline(xl + 3, 17, 22, w4)
            c.hline(18, xr - 3, 22, w2)
        elif ry == 8:
            c.hline(xl + 3, xr - 3, 8, w0)
        elif ry == 9:
            c.hline(xl + 3, xr - 3, 9, w1)
            c.px(xl + 3, 9, w0)
        else:
            c.hline(xl + 3, xr - 3, ry, w1)
            c.px(xl + 3, ry, w0)

    # Recessed tempo scale plate (x=17..19, y=10..20)
    c.hline(17, 19, 10, c0)
    c.hline(17, 19, 20, c0)
    for ry in range(11, 20):
        c.px(18, ry, c4 if ry < 16 else c3)
        c.px(17, ry, c0 if (ry % 2 == 1) else c4)
        c.px(19, ry, c0 if (ry % 2 == 1) else c3)

    # 4. Angled steel pendulum rod (pivoting from bottom center up-left)
    c.px(17, 20, s0)
    c.px(18, 20, s4)
    c.px(19, 20, s0)
    c.px(17, 19, s0)
    c.px(18, 19, s6)
    c.px(19, 19, s0)

    rod_rows = {
        18: (16, s6, s3),
        17: (15, s6, s4),
        16: (14, s6, s4),
        15: (13, s6, s3),
        14: (12, s6, s4),
        13: (11, s6, s4),
        12: (10, s6, s3),
        11: (10, s6, s4),
        10: (9, s6, s3),
        9: (9, s6, s4),
        8: (8, s6, s3),
    }
    for ry, (rx, col_l, col_r) in rod_rows.items():
        c.px(rx, ry, s0)
        c.px(rx + 1, ry, col_l)
        c.px(rx + 2, ry, col_r)
        c.px(rx + 3, ry, s0)

    # Upper rod tip peeking above the crescent horn
    c.hline(7, 8, 5, s0)
    c.px(7, 6, s0)
    c.px(8, 6, s6)
    c.px(9, 6, s0)

    # 5. Chunky brass crescent weight jutting beyond the sloping left edge (x=2..12, y=6..17)
    crescent_rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        6: [(6, y0), (7, y0), (8, y0), (9, y0)],
        7: [(4, y0), (5, y0), (6, y5), (7, y5), (8, y4), (9, y3), (10, y0)],
        8: [(3, y0), (4, y5), (5, y5), (6, y4), (7, y3), (8, y2), (9, y0), (10, y0)],
        9: [(2, y0), (3, y5), (4, y5), (5, y4), (6, y2), (7, y0)],
        10: [(2, y0), (3, y5), (4, y4), (5, y4), (6, y0)],
        11: [(2, y0), (3, y5), (4, y4), (5, y3), (6, y0)],
        12: [(2, y0), (3, y4), (4, y4), (5, y3), (6, y0)],
        13: [(2, y0), (3, y4), (4, y4), (5, y3), (6, y2), (7, y0)],
        14: [(3, y0), (4, y4), (5, y4), (6, y3), (7, y3), (8, y0), (9, y0), (10, y0), (11, y4), (12, y0)],
        15: [(3, y0), (4, y3), (5, y4), (6, y4), (7, y4), (8, y4), (9, y4), (10, y3), (11, y2), (12, y0)],
        16: [(4, y0), (5, y2), (6, y2), (7, y2), (8, y1), (9, y1), (10, y1), (11, y0)],
        17: [(5, y0), (6, y0), (7, y0), (8, y0), (9, y0), (10, y0)],
    }
    for ry, pts in crescent_rows.items():
        for rx, col in pts:
            c.px(rx, ry, col)

    return c.img


def draw_wishing_well_thimble() -> Image.Image:
    c = PixelCanvas(32, 32)
    a0, a1 = RAMPS["asphalt"][0], RAMPS["asphalt"][1]
    b0, b1, b2, b3, b4, b5 = RAMPS["blue"]
    y0, y1, y2, y3, y4, y5 = RAMPS["yellow"]
    g0, g1, g2, g3, g4, g5, g6 = RAMPS["glass"]

    # 1. Soft opaque contact shadow under the blue saucer
    c.hline(8, 25, 30, a1)
    c.hline(10, 23, 30, a0)
    c.hline(6, 8, 29, a1)
    c.hline(23, 26, 29, a1)

    # 2. Blue ceramic saucer in 3/4 top-down view (x=2..29, y=16..29)
    saucer_spans = {
        16: (9, 22),
        17: (6, 25),
        18: (4, 27),
        19: (3, 28),
        20: (2, 29),
        21: (2, 29),
        22: (2, 29),
        23: (2, 29),
        24: (3, 28),
        25: (4, 27),
        26: (5, 26),
        27: (6, 25),
        28: (8, 23),
        29: (9, 22),
    }
    for ry, (xl, xr) in saucer_spans.items():
        if ry in (16, 29):
            c.hline(xl, xr, ry, b0)
            continue
        c.px(xl, ry, b0)
        c.px(xr, ry, b0)
        for rx in range(xl + 1, xr):
            if ry == 17:
                col = b5 if rx < 13 else (b4 if rx < 19 else b3)
            elif ry == 18:
                col = b5 if rx < 11 else (b4 if rx < 18 else b3)
            elif ry in (19, 20, 21, 22, 23):
                # Rim band vs concave inner saucer wall
                if rx <= xl + 2:
                    col = b5 if ry <= 21 else b4
                elif rx >= xr - 2:
                    col = b3 if ry <= 20 else b2
                else:
                    col = b2 if rx < 16 else b3
            elif ry == 24:
                if rx <= xl + 2 or rx >= xr - 2:
                    col = b4 if rx < 17 else b3
                else:
                    col = b3 if rx < 18 else b2
            elif ry == 25:
                # Front gleaming ceramic rim lip
                col = b5 if rx < 16 else (b4 if rx < 23 else b3)
            elif ry == 26:
                col = b3 if rx < 14 else (b2 if rx < 21 else b1)
            elif ry == 27:
                col = b2 if rx < 14 else b1
            else:  # ry == 28 (ceramic foot ring)
                col = b2 if rx < 14 else b1
            c.px(rx, ry, col)
    # Clean outline continuity on steep upper/lower saucer curves
    c.hline(6, 8, 17, b0)
    c.hline(23, 25, 17, b0)
    c.hline(4, 5, 18, b0)
    c.hline(26, 27, 18, b0)
    c.px(6, 27, b0)
    c.px(7, 27, b0)
    c.px(24, 27, b0)
    c.px(25, 27, b0)
    c.px(8, 28, b0)
    c.px(23, 28, b0)

    # Spilled water pool resting inside the blue saucer well (y=19..24, x=6..25)
    pool_spans = {
        19: (8, 23),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (7, 24),
        24: (9, 22),
    }
    for ry, (px1, px2) in pool_spans.items():
        if ry in (19, 24):
            c.hline(px1, px2, ry, g0)
            continue
        c.px(px1, ry, g0)
        c.px(px2, ry, g0)
        for rx in range(px1 + 1, px2):
            if ry == 20:
                col = g2 if rx < 12 else (g3 if rx < 19 else g4)
            elif ry == 21:
                col = g3 if rx < 11 else (g4 if rx < 19 else g5)
            elif ry == 22:
                col = g4 if rx < 12 else g5
            else:  # ry == 23
                col = g4 if rx < 16 else g5
            c.px(rx, ry, col)
    c.hline(6, 7, 20, g0)
    c.hline(24, 25, 20, g0)
    c.hline(7, 8, 23, g0)
    c.hline(23, 24, 23, g0)
    # Concentric splash ripples in saucer water
    c.hline(12, 16, 23, g6)
    c.px(8, 22, g6)
    c.hline(20, 23, 22, g6)

    # 3. Giant dimpled brass thimble standing open end up (cx=15, y=3..23)
    # Tapered exterior body (wider at top, narrower at submerged base)
    body_spans = {
        11: (8, 22),
        12: (8, 22),
        13: (8, 22),
        14: (8, 22),
        15: (8, 22),
        16: (8, 22),
        17: (9, 21),
        18: (9, 21),
        19: (9, 21),
        20: (9, 21),
        21: (9, 21),
        22: (10, 20),
        23: (11, 19),
    }
    for ry, (xl, xr) in body_spans.items():
        if ry == 23:
            c.hline(xl, xr, 23, y0)
            continue
        c.px(xl, ry, y0)
        c.px(xr, ry, y0)
        if ry == 22:
            c.px(10, 22, y0)
            c.px(20, 22, y0)
        for rx in range(xl + 1, xr):
            if ry == 11:
                # Shadow directly beneath the rolled open top lip
                col = y4 if rx == xl + 1 else (y2 if rx < 16 else y1)
            elif ry == 12:
                # Smooth upper brass collar band
                col = y5 if rx == xl + 2 else (y4 if rx < 14 else (y3 if rx < 18 else (y2 if rx < xr - 1 else y1)))
            elif ry == 13:
                # Decorative horizontal collar groove above dimpled zone
                col = y3 if rx < 13 else (y2 if rx < 17 else y1)
            else:
                if rx == xl + 1:
                    col = y4
                elif rx == xl + 2:
                    col = y5
                elif rx <= 13:
                    col = y4
                elif rx <= 16:
                    col = y3
                elif rx <= xr - 2:
                    col = y2
                else:
                    col = y1
            c.px(rx, ry, col)

    # Honeycomb lattice of recessed thimble dimples (2x2 concave pockets)
    dimples = [
        (10, 14), (13, 14), (16, 14), (19, 14),
        (12, 17), (15, 17), (18, 17),
        (11, 20), (14, 20), (17, 20),
    ]
    for dx, dy in dimples:
        c.px(dx, dy, y1 if dx <= 13 else y0)
        c.px(dx + 1, dy, y2 if dx <= 14 else y1)
        c.px(dx, dy + 1, y3 if dx <= 14 else y2)
        c.px(dx + 1, dy + 1, y5 if dx <= 13 else (y4 if dx <= 16 else y3))

    # Open top rim ellipse & brimming interior (y=3..10, x=7..23 -> 3/4 top plane)
    c.hline(11, 19, 3, y0)

    c.hline(9, 10, 4, y0)
    c.hline(11, 15, 4, y5)
    c.hline(16, 19, 4, y4)
    c.hline(20, 21, 4, y0)

    c.px(8, 5, y0)
    c.hline(9, 10, 5, y5)
    c.hline(11, 15, 5, y1)  # Inner brass wall visible above water
    c.hline(16, 19, 5, y2)
    c.hline(20, 21, 5, y3)
    c.px(22, 5, y0)

    c.px(7, 6, y0)
    c.px(8, 6, y5)
    c.px(9, 6, y1)
    c.px(10, 6, g0)
    c.hline(11, 14, 6, g2)
    c.hline(15, 17, 6, g3)
    c.hline(18, 20, 6, g4)
    c.hline(21, 22, 6, y3)
    c.px(23, 6, y0)

    c.px(7, 7, y0)
    c.px(8, 7, y4)
    c.px(9, 7, g0)
    c.hline(10, 12, 7, g2)
    c.hline(13, 15, 7, g5)
    c.hline(16, 18, 7, g4)
    c.hline(19, 21, 7, g5)
    c.px(22, 7, y3)
    c.px(23, 7, y0)

    c.px(7, 8, y0)
    c.px(8, 8, y4)
    c.px(9, 8, g0)
    c.hline(10, 13, 8, g3)
    c.hline(14, 17, 8, g4)
    c.hline(18, 21, 8, g5)
    c.px(22, 8, y2)
    c.px(23, 8, y0)

    c.px(7, 9, y0)
    c.px(8, 9, y5)
    c.px(9, 9, y4)
    c.px(10, 9, g0)
    c.hline(11, 14, 9, g4)
    c.hline(15, 18, 9, g5)
    c.hline(19, 20, 9, g0)
    c.px(21, 9, y3)
    c.px(22, 9, y2)
    c.px(23, 9, y0)

    # Rolled front lip of the open brass rim
    c.px(8, 10, y0)
    c.hline(9, 16, 10, y5)
    c.hline(17, 19, 10, y4)
    c.hline(20, 21, 10, y3)
    c.px(22, 10, y0)

    # 4. Single thick curl of water spilling over the right rim (x=18..28, y=5..20)
    curl_rows: dict[int, list[tuple[int, tuple[int, int, int, int]]]] = {
        5: [(19, g0), (20, g0), (21, g0), (22, g0), (23, g0), (24, g0)],
        6: [(18, g5), (19, g6), (20, g6), (21, g6), (22, g6), (23, g5), (24, g5), (25, g0)],
        7: [(18, g5), (19, g6), (20, g6), (21, g6), (22, g5), (23, g5), (24, g5), (25, g6), (26, g0)],
        8: [(19, g4), (20, g5), (21, g3), (22, g3), (23, g4), (24, g4), (25, g5), (26, g6), (27, g0)],
        9: [(20, g0), (21, g0), (22, g0), (23, g2), (24, g4), (25, g5), (26, g6), (27, g5), (28, g0)],
        10: [(23, g0), (24, g2), (25, g4), (26, g5), (27, g6), (28, g0)],
        11: [(23, g0), (24, g2), (25, g4), (26, g5), (27, g6), (28, g0)],
        12: [(22, g0), (23, g3), (24, g4), (25, g5), (26, g5), (27, g4), (28, g0)],
        13: [(21, g0), (22, g5), (23, g6), (24, g5), (25, g4), (26, g3), (27, g2), (28, g0)],
        14: [(19, g0), (20, g0), (21, g6), (22, g5), (23, g4), (24, g3), (25, g2), (26, g1), (27, g0)],
        15: [(18, g0), (19, g6), (20, g5), (21, g0), (22, g5), (23, g4), (24, g3), (25, g2), (26, g0)],
        16: [(18, g0), (19, g5), (20, g6), (21, g5), (22, g6), (23, g5), (24, g3), (25, g2), (26, g0)],
        17: [(19, g0), (20, g4), (21, g5), (22, g5), (23, g4), (24, g3), (25, g0)],
        18: [(20, g0), (21, g5), (22, g6), (23, g4), (24, g0)],
        19: [(19, g0), (20, g6), (21, g5), (22, g6), (23, g5), (24, g0)],
        20: [(20, g5), (21, g6), (22, g5), (23, g6)],
    }
    for ry, pts in curl_rows.items():
        for rx, col in pts:
            c.px(rx, ry, col)

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-silk-rabbit-ears-statue": draw_silk_rabbit_ears_statue(),
        "fa-moon-sickle-metronome": draw_moon_sickle_metronome(),
        "fa-wishing-well-thimble": draw_wishing_well_thimble(),
    }

    for sprite_id, img in sprites.items():
        validate_sprite(img, sprite_id, expected_size=(32, 32))
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()