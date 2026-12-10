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

TRANSPARENT = (0, 0, 0, 0)


def hex_to_rgba(h):
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {
    (rgba[0], rgba[1], rgba[2])
    for cols in PAL.values()
    for rgba in cols
}


class PixelCanvas:
    def __init__(self, width, height):
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), TRANSPARENT)
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), color)

    def hline(self, x1, x2, y, color):
        if 0 <= y < self.h:
            xa, xb = (x1, x2) if x1 <= x2 else (x2, x1)
            for x in range(max(0, xa), min(self.w - 1, xb) + 1):
                self.img.putpixel((x, y), color)

    def vline(self, x, y1, y2, color):
        if 0 <= x < self.w:
            ya, yb = (y1, y2) if y1 <= y2 else (y2, y1)
            for y in range(max(0, ya), min(self.h - 1, yb) + 1):
                self.img.putpixel((x, y), color)

    def rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], fill=color)

    def outline_rect(self, x1, y1, x2, y2, color):
        self.draw.rectangle([x1, y1, x2, y2], outline=color)

    def poly(self, pts, fill=None, outline=None):
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_sprite(img, expected_size):
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"Non-binary alpha {a} at pixel index {idx}")
        if a == 255 and (r, g, b) not in VALID_RGBS:
            raise ValueError(f"Invalid RGB {(r, g, b)} at pixel index {idx}")


def draw_counterweight_bucket():
    c = PixelCanvas(32, 32)
    steel = PAL["steel"]
    stone = PAL["stone"]
    shadow = PAL["asphalt"]

    # Opaque contact shadow beneath the flat heel
    c.hline(7, 25, 29, shadow[0])
    c.hline(8, 25, 30, shadow[1])
    c.hline(10, 23, 30, shadow[0])
    c.px(26, 28, shadow[1])
    c.px(26, 29, shadow[1])

    # Base fill for upper iron scoop & mouth (3/4 top plane + upper wall)
    c.rect(5, 8, 26, 20, steel[3])
    c.hline(7, 24, 7, steel[0])
    c.px(6, 8, steel[0])
    c.px(25, 8, steel[0])
    c.vline(5, 9, 20, steel[0])
    c.vline(26, 9, 20, steel[0])

    # Back rim and thick side rolled rims (3/4 top plane)
    c.hline(7, 10, 8, steel[5])
    c.hline(21, 24, 8, steel[4])
    c.rect(6, 9, 7, 14, steel[5])
    c.vline(6, 9, 12, steel[6])
    c.rect(24, 9, 25, 14, steel[3])
    c.vline(24, 9, 12, steel[4])

    # Deep scoop interior hollow surrounding the counterweight
    c.rect(8, 9, 23, 14, steel[0])
    c.rect(8, 9, 9, 14, steel[1])
    c.vline(8, 9, 13, steel[0])
    # Right inner scoop wall catches top-left light
    c.rect(22, 9, 23, 13, steel[2])
    c.vline(22, 9, 11, steel[3])
    c.hline(22, 23, 14, steel[1])

    # Squared stone counterweight protruding well above the back rim
    c.rect(10, 2, 21, 13, stone[3])
    c.hline(11, 20, 1, stone[0])
    c.vline(10, 2, 13, stone[0])
    c.vline(21, 2, 13, stone[0])
    c.hline(10, 21, 14, steel[0])

    # Stone top plane (y=2..6)
    c.rect(11, 2, 20, 6, stone[4])
    c.rect(11, 2, 16, 5, stone[5])
    c.hline(11, 16, 2, stone[6])
    c.vline(11, 2, 5, stone[6])
    c.hline(11, 15, 6, stone[6])
    c.hline(16, 19, 6, stone[5])
    c.vline(20, 3, 6, stone[3])
    # Chiseled stone top marks
    c.px(17, 3, stone[3])
    c.px(18, 3, stone[3])
    c.px(18, 4, stone[5])
    c.px(13, 4, stone[4])

    # Stone front face descending into the scoop (y=7..13)
    c.hline(11, 20, 7, stone[2])
    c.hline(11, 15, 7, stone[4])
    c.rect(11, 8, 13, 12, stone[4])
    c.rect(14, 8, 17, 12, stone[3])
    c.rect(18, 8, 20, 12, stone[2])
    c.vline(20, 9, 13, stone[1])
    c.hline(11, 20, 13, stone[1])
    c.hline(11, 14, 12, stone[3])
    # Stone cracks and weight groove
    c.px(13, 9, stone[2])
    c.px(14, 9, stone[2])
    c.px(13, 10, stone[5])
    c.px(18, 9, stone[1])
    c.px(19, 10, stone[1])

    # Inner side iron wedging clamps holding stone inside scoop
    c.vline(9, 10, 11, steel[3])
    c.vline(22, 10, 11, steel[2])

    # Thick beveled front scoop lip (y=14..16)
    c.hline(8, 23, 14, steel[0])
    c.px(6, 14, steel[5])
    c.px(7, 14, steel[6])
    c.px(24, 14, steel[4])
    c.px(25, 14, steel[3])
    c.hline(6, 13, 15, steel[6])
    c.hline(14, 20, 15, steel[5])
    c.hline(21, 25, 15, steel[4])
    c.hline(6, 12, 16, steel[2])
    c.hline(13, 25, 16, steel[1])

    # Upper scoop front face cylindrical shading (y=17..20)
    for y in range(17, 21):
        c.hline(6, 7, y, steel[3])
        c.hline(8, 10, y, steel[5])
        c.hline(11, 15, y, steel[4])
        c.hline(16, 19, y, steel[3])
        c.hline(20, 22, y, steel[2])
        c.hline(23, 25, y, steel[1])
    c.vline(9, 17, 19, steel[6])

    # Lower tapered scoop body (y=21..25)
    c.rect(6, 21, 25, 25, steel[3])
    c.vline(6, 21, 25, steel[0])
    c.vline(25, 21, 25, steel[0])
    # Mid-belly reinforcement strap
    c.hline(7, 11, 21, steel[5])
    c.hline(12, 17, 21, steel[4])
    c.hline(18, 21, 21, steel[3])
    c.hline(22, 24, 21, steel[2])
    c.hline(7, 14, 22, steel[2])
    c.hline(15, 24, 22, steel[1])

    for y in range(23, 26):
        c.px(7, y, steel[3])
        c.hline(8, 10, y, steel[5])
        c.hline(11, 14, y, steel[4])
        c.hline(15, 18, y, steel[3])
        c.hline(19, 21, y, steel[2])
        c.hline(22, 24, y, steel[1])

    # Heavy flat heel base plate (y=26..29) so scoop stands upright solidly
    c.rect(6, 26, 25, 29, steel[0])
    c.hline(7, 12, 26, steel[5])
    c.hline(13, 18, 26, steel[4])
    c.hline(19, 24, 26, steel[3])
    c.rect(7, 27, 10, 28, steel[4])
    c.rect(11, 27, 15, 28, steel[3])
    c.rect(16, 27, 20, 28, steel[2])
    c.rect(21, 27, 24, 28, steel[1])
    c.hline(6, 25, 29, steel[0])

    # Rivets along scoop belly and flat heel flange
    for rx in (8, 13, 18, 23):
        c.px(rx, 18, steel[6] if rx < 16 else steel[4])
        c.px(rx, 19, steel[1])
    for rx in (9, 15, 21):
        c.px(rx, 27, steel[5] if rx < 18 else steel[3])
        c.px(rx, 28, steel[1])

    # Thick forged lifting eye on left side (x=1..5, y=10..17)
    c.rect(2, 11, 5, 16, steel[4])
    c.hline(2, 5, 10, steel[0])
    c.vline(1, 11, 16, steel[0])
    c.hline(2, 5, 17, steel[0])
    c.hline(2, 4, 11, steel[6])
    c.vline(2, 12, 14, steel[5])
    c.px(2, 15, steel[4])
    c.hline(2, 4, 16, steel[3])
    c.vline(5, 11, 16, steel[2])
    # Left lifting eye bore & transparent hole
    c.px(3, 12, steel[0])
    c.px(4, 12, steel[1])
    c.px(3, 13, TRANSPARENT)
    c.px(3, 14, TRANSPARENT)
    c.px(4, 13, steel[0])
    c.px(4, 14, steel[0])
    c.px(3, 15, steel[0])
    c.px(4, 15, steel[4])

    # Thick forged lifting eye on right side (x=26..30, y=10..17)
    c.rect(26, 11, 29, 16, steel[2])
    c.hline(26, 29, 10, steel[0])
    c.vline(30, 11, 16, steel[0])
    c.hline(26, 29, 17, steel[0])
    c.hline(27, 29, 11, steel[4])
    c.vline(29, 12, 14, steel[3])
    c.px(29, 15, steel[2])
    c.hline(27, 29, 16, steel[1])
    c.vline(26, 11, 16, steel[0])
    # Right lifting eye bore & transparent hole
    c.px(28, 12, steel[0])
    c.px(27, 12, steel[1])
    c.px(28, 13, TRANSPARENT)
    c.px(28, 14, TRANSPARENT)
    c.px(27, 13, steel[0])
    c.px(27, 14, steel[0])
    c.px(28, 15, steel[0])
    c.px(27, 15, steel[3])

    return c.img


def draw_leather_knee_cup(c, x0, leather, oak_shadow):
    # Rounded 10x8 deep brown leather knee cup sitting on the oak board (y=1..8)
    c.rect(x0 + 1, 2, x0 + 8, 7, leather[3])
    c.hline(x0 + 2, x0 + 7, 1, leather[0])
    c.px(x0 + 1, 2, leather[0])
    c.px(x0 + 8, 2, leather[0])
    c.vline(x0, 3, 6, leather[0])
    c.vline(x0 + 9, 3, 6, leather[0])
    c.px(x0 + 1, 7, leather[0])
    c.px(x0 + 8, 7, leather[0])
    c.hline(x0 + 2, x0 + 7, 8, leather[0])

    # Thick padded leather rim (top-left lit)
    c.hline(x0 + 2, x0 + 5, 2, leather[5])
    c.hline(x0 + 6, x0 + 7, 2, leather[4])
    c.vline(x0 + 1, 3, 4, leather[5])
    c.px(x0 + 1, 5, leather[4])
    c.px(x0 + 8, 3, leather[4])
    c.px(x0 + 8, 4, leather[3])
    c.px(x0 + 8, 5, leather[2])

    # Deep concave interior bowl (shadowed under top-left rim, lit on inner bottom-right)
    c.hline(x0 + 2, x0 + 4, 3, leather[0])
    c.hline(x0 + 5, x0 + 6, 3, leather[1])
    c.px(x0 + 7, 3, leather[2])

    c.hline(x0 + 2, x0 + 3, 4, leather[1])
    c.hline(x0 + 4, x0 + 5, 4, leather[2])
    c.hline(x0 + 6, x0 + 7, 4, leather[3])

    c.px(x0 + 2, 5, leather[2])
    c.hline(x0 + 3, x0 + 4, 5, leather[3])
    c.hline(x0 + 5, x0 + 7, 5, leather[4])

    # Ergonomic rolled front lip of the knee cup (y=6)
    c.hline(x0 + 1, x0 + 3, 6, leather[5])
    c.hline(x0 + 4, x0 + 6, 6, leather[4])
    c.hline(x0 + 7, x0 + 8, 6, leather[3])

    # Exterior front leather wall & saddle stitching (y=7)
    c.hline(x0 + 2, x0 + 3, 7, leather[4])
    c.hline(x0 + 4, x0 + 5, 7, leather[3])
    c.hline(x0 + 6, x0 + 7, 7, leather[2])
    c.px(x0 + 3, 7, leather[5])
    c.px(x0 + 6, 7, leather[1])

    # Cast shadow on the oak board immediately bottom-right of the cup
    c.px(x0 + 9, 7, oak_shadow)
    c.px(x0 + 8, 8, oak_shadow)
    c.px(x0 + 9, 8, oak_shadow)


def draw_miners_knee_cart():
    c = PixelCanvas(32, 16)
    oak = PAL["cedar"]
    leather = PAL["darkwood"]
    steel = PAL["steel"]
    shadow = PAL["asphalt"]

    # Contact shadow under board and wheels
    c.hline(3, 28, 14, shadow[1])
    c.hline(3, 8, 15, shadow[0])
    c.hline(23, 28, 15, shadow[0])
    c.hline(9, 22, 15, shadow[1])
    c.px(2, 10, shadow[1])
    c.px(29, 10, shadow[1])

    # Rear-left squat iron wheel peeking out at back-left corner (x=1..3, y=6..9)
    c.hline(2, 3, 6, steel[0])
    c.vline(1, 7, 8, steel[0])
    c.px(2, 7, steel[5])
    c.px(3, 7, steel[4])
    c.px(2, 8, steel[3])
    c.px(3, 8, steel[2])
    c.hline(2, 3, 9, steel[0])

    # Rear-right squat iron wheel peeking out at back-right corner (x=28..30, y=6..9)
    c.hline(28, 29, 6, steel[0])
    c.vline(30, 7, 8, steel[0])
    c.px(28, 7, steel[3])
    c.px(29, 7, steel[4])
    c.px(28, 8, steel[1])
    c.px(29, 8, steel[2])
    c.hline(28, 29, 9, steel[0])

    # Low oak board (x=3..28, y=4..11)
    c.rect(4, 5, 27, 10, oak[4])
    c.hline(4, 27, 4, oak[0])
    c.vline(3, 5, 10, oak[0])
    c.vline(28, 5, 10, oak[0])
    c.hline(4, 27, 11, oak[0])

    # Oak board 3/4 top deck plane (y=5..9)
    c.hline(4, 16, 5, oak[6])
    c.hline(17, 27, 5, oak[5])
    c.rect(4, 6, 15, 8, oak[5])
    c.rect(16, 6, 27, 8, oak[4])
    # Subtle wood plank grain on deck
    c.hline(14, 17, 6, oak[3])
    c.px(4, 7, oak[6])
    c.hline(15, 16, 8, oak[3])
    c.px(27, 7, oak[3])
    # Continuous front bevel of oak top deck visible in front of both cups (y=9)
    c.hline(4, 14, 9, oak[6])
    c.hline(15, 22, 9, oak[5])
    c.hline(23, 27, 9, oak[4])

    # Front thickness of the low oak plank (y=10)
    c.hline(4, 12, 10, oak[3])
    c.hline(13, 21, 10, oak[2])
    c.hline(22, 27, 10, oak[1])
    c.px(9, 10, oak[4])
    c.px(16, 10, oak[1])
    c.px(21, 10, oak[3])

    # Front-left squat iron wheel peeking out below front-left corner (x=4..8, y=11..14)
    c.hline(5, 7, 11, steel[1])
    c.px(6, 11, steel[3])
    c.vline(4, 12, 13, steel[0])
    c.vline(8, 12, 13, steel[0])
    c.px(5, 12, steel[4])
    c.px(6, 12, steel[3])
    c.px(7, 12, steel[2])
    c.px(5, 13, steel[5])
    c.px(6, 13, steel[4])
    c.px(7, 13, steel[2])
    c.hline(5, 7, 14, steel[0])

    # Front-right squat iron wheel peeking out below front-right corner (x=23..27, y=11..14)
    c.hline(24, 26, 11, steel[1])
    c.px(25, 11, steel[2])
    c.vline(23, 12, 13, steel[0])
    c.vline(27, 12, 13, steel[0])
    c.px(24, 12, steel[3])
    c.px(25, 12, steel[2])
    c.px(26, 12, steel[1])
    c.px(24, 13, steel[4])
    c.px(25, 13, steel[3])
    c.px(26, 13, steel[1])
    c.hline(24, 26, 14, steel[0])

    # Two deep brown leather knee cups side by side on the oak board
    draw_leather_knee_cup(c, 5, leather, oak[2])
    draw_leather_knee_cup(c, 17, leather, oak[2])

    return c.img


def draw_dwarven_beard_statue():
    c = PixelCanvas(32, 48)
    granite = PAL["pavement"]
    plinth = PAL["ibushi"]
    shadow = PAL["asphalt"]

    # Ground contact shadow beneath square plinth
    c.hline(4, 28, 46, shadow[0])
    c.px(4, 46, shadow[1])
    c.px(28, 46, shadow[1])
    c.hline(6, 27, 47, shadow[1])
    c.vline(28, 42, 45, shadow[1])
    c.px(28, 45, shadow[0])

    # Square stone plinth (x=4..27, y=33..45) with stepped base footing (x=3..28, y=44..45)
    c.rect(4, 33, 27, 44, plinth[4])
    c.outline_rect(4, 33, 27, 44, plinth[0])

    # Plinth 3/4 top plane (y=34..39) surrounding the dwarf's boots
    c.rect(5, 34, 13, 38, plinth[6])
    c.rect(14, 34, 21, 38, plinth[5])
    c.rect(22, 34, 26, 38, plinth[4])
    # Statue cast shadow on right side of plinth top
    c.rect(22, 35, 25, 38, plinth[2])
    c.px(26, 36, plinth[3])
    c.px(6, 35, plinth[7])
    c.px(7, 37, plinth[5])
    # Front bevel edge of square plinth top plane (y=39)
    c.hline(5, 14, 39, plinth[7])
    c.hline(15, 21, 39, plinth[6])
    c.hline(22, 26, 39, plinth[5])

    # Plinth front architectural face (y=40..45)
    c.hline(5, 17, 40, plinth[2])
    c.hline(18, 26, 40, plinth[1])
    c.rect(5, 41, 8, 43, plinth[4])
    c.vline(5, 41, 43, plinth[5])
    c.rect(23, 41, 26, 43, plinth[2])
    c.vline(26, 41, 43, plinth[1])
    # Recessed carved front panel
    c.rect(9, 41, 22, 43, plinth[3])
    c.hline(9, 22, 41, plinth[1])
    c.vline(9, 41, 43, plinth[1])
    c.hline(10, 22, 43, plinth[4])
    c.px(15, 42, plinth[5])
    c.px(16, 42, plinth[4])
    # Stepped base molding (y=44..45)
    c.px(3, 44, plinth[0])
    c.px(28, 44, plinth[0])
    c.hline(4, 14, 44, plinth[5])
    c.hline(15, 22, 44, plinth[4])
    c.hline(23, 27, 44, plinth[2])
    c.hline(3, 28, 45, plinth[0])

    # Broad granite boots standing on the plinth top plane (y=33..38)
    # Left broad boot (x=8..14)
    c.rect(8, 33, 14, 38, granite[4])
    c.outline_rect(8, 33, 14, 38, granite[0])
    c.rect(9, 34, 12, 36, granite[5])
    c.hline(9, 11, 35, granite[6])
    c.vline(13, 34, 36, granite[4])
    c.hline(9, 11, 37, granite[3])
    c.hline(12, 13, 37, granite[2])

    # Right broad boot (x=17..23)
    c.rect(17, 33, 23, 38, granite[3])
    c.outline_rect(17, 33, 23, 38, granite[0])
    c.rect(18, 34, 21, 36, granite[4])
    c.hline(18, 20, 35, granite[5])
    c.vline(22, 34, 36, granite[2])
    c.hline(18, 20, 37, granite[2])
    c.hline(21, 22, 37, granite[1])

    # Lower carved tunic & center recess behind beard braids (x=7..24, y=22..35)
    c.rect(7, 22, 24, 34, granite[2])
    c.vline(7, 22, 34, granite[0])
    c.vline(24, 22, 34, granite[0])
    c.vline(8, 23, 33, granite[4])
    c.px(8, 23, granite[2])
    c.px(8, 34, granite[0])
    c.vline(23, 23, 33, granite[1])
    c.vline(23, 25, 29, granite[2])
    c.px(23, 34, granite[0])
    # Center recess & carved belt clasp between the two braids (x=15..16)
    c.rect(15, 22, 16, 34, granite[1])
    c.hline(15, 16, 23, granite[3])
    c.hline(15, 16, 24, granite[4])
    c.hline(15, 16, 25, granite[0])
    c.hline(15, 16, 35, granite[0])

    # Two thick carved beard braids (y=23..36) reaching down onto the broad boots
    c.vline(9, 22, 35, granite[0])
    c.vline(14, 22, 35, granite[0])
    c.vline(17, 22, 35, granite[0])
    c.vline(22, 22, 35, granite[0])

    left_braid_rows = [
        (23, [2, 2, 2, 1]),
        (24, [6, 5, 3, 4]),
        (25, [5, 4, 1, 5]),
        (26, [3, 2, 6, 4]),
        (27, [6, 5, 4, 2]),
        (28, [5, 4, 1, 5]),
        (29, [2, 3, 6, 4]),
        (30, [6, 5, 4, 2]),
        (31, [2, 1, 1, 2]),
        (32, [6, 6, 5, 4]),  # Carved beard ring top
        (33, [4, 4, 3, 2]),  # Carved beard ring base
        (34, [5, 3, 5, 3]),  # Braid tassel reaching boot
        (35, [4, 2, 4, 2]),
    ]
    for y, shades in left_braid_rows:
        for dx, s in enumerate(shades):
            c.px(10 + dx, y, granite[s])
    c.hline(10, 13, 36, granite[0])

    right_braid_rows = [
        (23, [1, 1, 1, 1]),
        (24, [5, 4, 2, 3]),
        (25, [4, 3, 1, 4]),
        (26, [2, 1, 5, 3]),
        (27, [5, 4, 3, 1]),
        (28, [4, 3, 1, 4]),
        (29, [1, 2, 5, 3]),
        (30, [5, 4, 3, 1]),
        (31, [1, 1, 1, 1]),
        (32, [5, 5, 4, 3]),  # Carved beard ring top
        (33, [3, 3, 2, 1]),  # Carved beard ring base
        (34, [4, 2, 4, 2]),  # Braid tassel reaching boot
        (35, [3, 1, 3, 1]),
    ]
    for y, shades in right_braid_rows:
        for dx, s in enumerate(shades):
            c.px(18 + dx, y, granite[s])
    c.hline(18, 21, 36, granite[0])

    # Broad shoulders, pauldrons & folded arms across chest (x=5..26, y=8..22)
    c.rect(6, 9, 25, 21, granite[3])
    c.hline(7, 10, 8, granite[0])
    c.hline(21, 24, 8, granite[0])
    c.px(6, 9, granite[0])
    c.px(25, 9, granite[0])
    c.vline(5, 10, 20, granite[0])
    c.vline(26, 10, 20, granite[0])

    # Left & right shoulder 3/4 top planes (y=9..14)
    c.rect(7, 9, 10, 12, granite[6])
    c.vline(6, 10, 13, granite[5])
    c.hline(6, 9, 13, granite[6])
    c.hline(6, 9, 14, granite[3])

    c.rect(21, 9, 24, 12, granite[4])
    c.hline(21, 23, 9, granite[5])
    c.vline(25, 10, 13, granite[3])
    c.hline(22, 25, 13, granite[4])
    c.hline(22, 25, 14, granite[1])
    c.vline(25, 15, 19, granite[2])

    # Folded arms across chest (y=15..22)
    # Upper crossed forearm (left arm crossing over to right, y=15..18)
    c.hline(9, 21, 15, granite[0])
    c.hline(6, 15, 16, granite[6])
    c.hline(16, 20, 16, granite[5])
    c.hline(6, 14, 17, granite[5])
    c.hline(15, 18, 17, granite[4])
    c.vline(18, 16, 17, granite[3])
    # Carved right-pointing hand gripping opposite upper arm
    c.rect(19, 16, 21, 18, granite[4])
    c.hline(19, 20, 16, granite[5])
    c.px(20, 17, granite[2])
    c.px(20, 18, granite[2])
    c.vline(22, 16, 18, granite[0])
    # Left elbow outer turn
    c.hline(6, 8, 18, granite[4])
    c.hline(6, 8, 19, granite[3])
    c.hline(6, 8, 20, granite[2])
    c.hline(6, 8, 21, granite[0])

    # Lower crossed forearm (right arm folding underneath/front to left, y=18..22)
    c.hline(9, 18, 18, granite[0])
    c.hline(19, 22, 19, granite[1])
    c.px(9, 19, granite[3])
    c.px(10, 19, granite[4])
    c.hline(11, 18, 19, granite[5])
    c.hline(19, 24, 19, granite[4])
    c.hline(9, 16, 20, granite[4])
    c.hline(17, 22, 20, granite[3])
    c.hline(23, 25, 20, granite[2])
    c.hline(9, 15, 21, granite[3])
    c.hline(16, 21, 21, granite[2])
    c.hline(22, 24, 21, granite[1])
    c.px(25, 21, granite[0])
    c.vline(13, 19, 21, granite[2])
    c.hline(7, 24, 22, granite[0])

    # Dwarf head, 3/4 cranial dome, brow circlet & sweeping mustache (x=10..21, y=1..14)
    c.rect(11, 2, 20, 14, granite[4])
    c.hline(12, 19, 1, granite[0])
    c.px(11, 2, granite[0])
    c.px(20, 2, granite[0])
    c.vline(10, 3, 14, granite[0])
    c.vline(21, 3, 14, granite[0])

    # Head 3/4 top dome (y=2..5)
    c.hline(12, 17, 2, granite[6])
    c.hline(18, 19, 2, granite[5])
    c.rect(11, 3, 17, 5, granite[6])
    c.rect(18, 3, 20, 5, granite[5])
    c.vline(20, 4, 7, granite[3])
    c.hline(16, 19, 5, granite[4])
    c.px(11, 5, granite[5])

    # Carved stone brow-band & crest (y=6..7)
    c.hline(11, 19, 6, granite[3])
    c.hline(11, 15, 7, granite[6])
    c.hline(16, 19, 7, granite[5])
    c.rect(15, 5, 16, 7, granite[6])
    c.px(16, 7, granite[4])

    # Deep-set carved granite eyes & broad dwarven nose (y=8..10)
    c.px(11, 8, granite[4])
    c.hline(12, 13, 8, granite[0])
    c.px(14, 8, granite[3])
    c.hline(15, 16, 8, granite[5])
    c.px(17, 8, granite[2])
    c.hline(18, 19, 8, granite[0])
    c.px(20, 8, granite[2])

    c.px(11, 9, granite[4])
    c.px(12, 9, granite[3])
    c.px(13, 9, granite[1])
    c.hline(14, 15, 9, granite[6])
    c.px(16, 9, granite[5])
    c.px(17, 9, granite[3])
    c.px(18, 9, granite[1])
    c.px(19, 9, granite[2])
    c.px(20, 9, granite[2])

    c.hline(11, 13, 10, granite[4])
    c.hline(14, 15, 10, granite[6])
    c.px(16, 10, granite[5])
    c.px(17, 10, granite[2])
    c.hline(18, 20, 10, granite[2])

    # Sweeping carved mustache & upper beard above folded arms (y=11..14)
    c.hline(11, 14, 11, granite[6])
    c.hline(15, 16, 11, granite[1])
    c.hline(17, 19, 11, granite[5])
    c.px(20, 11, granite[3])

    c.hline(11, 14, 12, granite[6])
    c.px(15, 12, granite[4])
    c.px(16, 12, granite[3])
    c.hline(17, 19, 12, granite[4])
    c.px(20, 12, granite[3])

    c.hline(11, 13, 13, granite[5])
    c.px(14, 13, granite[2])
    c.hline(15, 16, 13, granite[4])
    c.px(17, 13, granite[2])
    c.hline(18, 20, 13, granite[3])

    c.hline(11, 12, 14, granite[4])
    c.px(13, 14, granite[2])
    c.hline(14, 17, 14, granite[3])
    c.px(18, 14, granite[1])
    c.hline(19, 20, 14, granite[2])

    # Subtle granite mineral flecks & weathering cracks
    c.px(13, 3, granite[4])
    c.px(8, 10, granite[4])
    c.px(11, 20, granite[5])
    c.px(23, 16, granite[1])

    return c.img


def main():
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python generate_sprites.py <output_directory>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-counterweight-bucket", (32, 32), draw_counterweight_bucket()),
        ("fa-miners-knee-cart", (32, 16), draw_miners_knee_cart()),
        ("fa-dwarven-beard-statue", (32, 48), draw_dwarven_beard_statue()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()