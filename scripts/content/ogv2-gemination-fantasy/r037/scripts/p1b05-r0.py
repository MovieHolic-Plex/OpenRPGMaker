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
VALID_RGB = {(c[0], c[1], c[2]) for cols in PAL.values() for c in cols}


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.pix = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def set_px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def get_px(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.pix[x, y]
        return (0, 0, 0, 0)

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        for x in range(min(x0, x1), max(x0, x1) + 1):
            self.set_px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        for y in range(min(y0, y1), max(y0, y1) + 1):
            self.set_px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x0, y0, x1, y1], fill=col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def build_spiral_folio() -> Image.Image:
    """32x16 px: Broad field guide lying open on floor, 3 oversized bronze binding loops, green oak leaf across cream spread."""
    c = Canvas(32, 16)
    wood = PAL["wood"]
    cream = PAL["cream"]
    foliage = PAL["foliage"]
    yellow = PAL["yellow"]
    asphalt = PAL["asphalt"]

    # Opaque floor contact shadow (bottom and right)
    c.hline(3, 29, 15, asphalt[0])
    c.set_px(2, 15, asphalt[1])
    c.set_px(30, 15, asphalt[1])
    c.vline(30, 3, 14, asphalt[0])
    c.set_px(30, 2, asphalt[1])

    # Hardcover boards surrounding the open pages
    c.hline(2, 13, 1, wood[3])
    c.set_px(14, 1, wood[1])
    c.set_px(17, 1, wood[1])
    c.hline(18, 28, 1, wood[2])

    c.vline(1, 2, 13, wood[0])
    c.vline(2, 2, 9, wood[4])
    c.vline(2, 10, 12, wood[3])

    c.vline(28, 2, 11, wood[2])
    c.vline(29, 2, 13, wood[0])

    # Front cover edge thickness (y=13..14)
    c.hline(2, 10, 13, wood[3])
    c.hline(11, 14, 13, wood[2])
    c.hline(15, 16, 13, wood[1])
    c.hline(17, 23, 13, wood[2])
    c.hline(24, 28, 13, wood[1])
    c.hline(2, 28, 14, wood[0])

    # Brass corner fittings on front cover board
    c.set_px(2, 12, yellow[4])
    c.set_px(2, 13, yellow[3])
    c.set_px(3, 13, yellow[2])
    c.set_px(28, 12, yellow[3])
    c.set_px(28, 13, yellow[2])
    c.set_px(27, 13, yellow[1])

    # Open cream spread top plane (y=2..10): left page x=3..14, gutter x=15..16, right page x=17..27
    c.rect(3, 2, 14, 10, cream[5])
    c.rect(4, 2, 11, 5, cream[6])  # Top-left arched page highlight
    c.vline(3, 8, 10, cream[4])
    c.vline(13, 2, 10, cream[4])
    c.vline(14, 2, 10, cream[3])

    # Center spine gutter
    c.vline(15, 2, 10, cream[1])
    c.vline(16, 2, 10, cream[2])

    # Right page
    c.rect(17, 2, 27, 10, cream[5])
    c.vline(17, 2, 10, cream[3])
    c.rect(18, 2, 20, 6, cream[6])  # Arch crest highlight on right page
    c.vline(27, 2, 10, cream[4])

    # Front thick riffled page-block face (y=11..12) showing depth
    c.hline(3, 13, 11, cream[3])
    c.hline(5, 10, 11, cream[4])
    c.set_px(14, 11, cream[2])
    c.hline(15, 16, 11, cream[0])
    c.set_px(17, 11, cream[2])
    c.hline(18, 25, 11, cream[3])
    c.hline(20, 23, 11, cream[4])
    c.hline(26, 27, 11, cream[2])

    c.hline(3, 12, 12, cream[2])
    c.hline(13, 14, 12, cream[1])
    c.hline(15, 16, 12, wood[0])
    c.hline(17, 23, 12, cream[1])
    c.hline(24, 27, 12, cream[0])

    # Faint field-guide margin notes on corners of the cream spread
    c.hline(4, 7, 3, cream[3])
    c.hline(4, 6, 4, cream[3])
    c.hline(22, 26, 9, cream[3])
    c.hline(23, 25, 10, cream[3])

    # Single green oak leaf painted across the facing cream spread (x=5..26, y=3..9)
    leaf_pixels = [
        # Petiole / stem on left page
        (5, 7, wood[4]),
        (6, 7, foliage[1]),
        (7, 6, foliage[2]),
        (8, 6, foliage[3]),
        # Basal lobe pair (x=9..10)
        (9, 5, foliage[4]), (9, 6, foliage[5]), (9, 7, foliage[2]),
        (10, 4, foliage[5]), (10, 5, foliage[4]), (10, 6, foliage[6]), (10, 7, foliage[3]), (10, 8, foliage[1]),
        # Sinus 1 (x=11)
        (11, 5, foliage[4]), (11, 6, foliage[6]), (11, 7, foliage[3]),
        # Broad left-medial lobe pair (x=12..14)
        (12, 4, foliage[5]), (12, 5, foliage[5]), (12, 6, foliage[6]), (12, 7, foliage[3]), (12, 8, foliage[2]),
        (13, 3, foliage[4]), (13, 4, foliage[5]), (13, 5, foliage[4]), (13, 6, foliage[6]),
        (13, 7, foliage[4]), (13, 8, foliage[3]), (13, 9, foliage[1]),
        (14, 4, foliage[4]), (14, 5, foliage[3]), (14, 6, foliage[5]), (14, 7, foliage[2]), (14, 8, foliage[1]),
        # Pigment crossing the gutter (x=15..16)
        (15, 5, foliage[2]), (15, 6, foliage[3]), (15, 7, foliage[1]),
        (16, 5, foliage[2]), (16, 6, foliage[4]), (16, 7, foliage[1]),
        # Sinus 2 on right page (x=17)
        (17, 5, foliage[3]), (17, 6, foliage[5]), (17, 7, foliage[2]),
        # Broad right-medial lobe pair (x=18..20)
        (18, 4, foliage[5]), (18, 5, foliage[4]), (18, 6, foliage[6]), (18, 7, foliage[3]), (18, 8, foliage[2]),
        (19, 3, foliage[4]), (19, 4, foliage[5]), (19, 5, foliage[4]), (19, 6, foliage[6]),
        (19, 7, foliage[4]), (19, 8, foliage[3]), (19, 9, foliage[1]),
        (20, 4, foliage[4]), (20, 5, foliage[4]), (20, 6, foliage[5]), (20, 7, foliage[3]), (20, 8, foliage[1]),
        # Sinus 3 (x=21)
        (21, 5, foliage[4]), (21, 6, foliage[6]), (21, 7, foliage[2]),
        # Distal lobe pair (x=22..23)
        (22, 4, foliage[5]), (22, 5, foliage[4]), (22, 6, foliage[5]), (22, 7, foliage[3]), (22, 8, foliage[1]),
        (23, 4, foliage[3]), (23, 5, foliage[4]), (23, 6, foliage[5]), (23, 7, foliage[2]),
        # Sinus 4 (x=24)
        (24, 5, foliage[4]), (24, 6, foliage[5]), (24, 7, foliage[2]),
        # Rounded oak leaf apex (x=25..26)
        (25, 5, foliage[4]), (25, 6, foliage[6]), (25, 7, foliage[2]),
        (26, 6, foliage[3]),
    ]
    for lx, ly, lcol in leaf_pixels:
        c.set_px(lx, ly, lcol)

    # Three oversized bronze binding loops arching across the center spine (x=13..18)
    for y_top in (0, 4, 8):
        # Upper bronze outline
        c.hline(14, 17, y_top, yellow[0])
        # Thick gleaming bronze arch body
        c.set_px(13, y_top + 1, yellow[0])
        c.set_px(14, y_top + 1, yellow[4])
        c.set_px(15, y_top + 1, yellow[5])
        c.set_px(16, y_top + 1, yellow[3])
        c.set_px(17, y_top + 1, yellow[2])
        c.set_px(18, y_top + 1, yellow[0])
        # Ring legs plunging into dark punched binding holes at x=13 and x=18
        c.set_px(13, y_top + 2, wood[0])
        c.set_px(14, y_top + 2, yellow[2])
        c.set_px(15, y_top + 2, yellow[0])
        c.set_px(16, y_top + 2, yellow[0])
        c.set_px(17, y_top + 2, yellow[1])
        c.set_px(18, y_top + 2, wood[0])

    return c.img


def draw_stout_hourglass(c: Canvas, x0: int) -> None:
    """Draws one 8px-wide stout amber hourglass with square oak caps at x0..x0+7, y=6..24."""
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]

    # Top square oak cap (y=6..11)
    c.hline(x0, x0 + 7, 6, wood[0])
    for y in (7, 8):
        c.set_px(x0, y, wood[0])
        c.hline(x0 + 1, x0 + 5, y, cedar[5])
        c.set_px(x0 + 6, y, cedar[4])
        c.set_px(x0 + 7, y, wood[0])
    c.set_px(x0 + 1, 7, cedar[6])

    c.set_px(x0, 9, wood[0])
    c.hline(x0 + 1, x0 + 4, 9, cedar[6])
    c.hline(x0 + 5, x0 + 6, 9, cedar[5])
    c.set_px(x0 + 7, 9, wood[0])

    c.set_px(x0, 10, wood[0])
    c.hline(x0 + 1, x0 + 3, 10, wood[4])
    c.hline(x0 + 4, x0 + 6, 10, wood[3])
    c.set_px(x0 + 7, 10, wood[0])

    c.hline(x0, x0 + 7, 11, wood[0])
    c.hline(x0 + 2, x0 + 5, 11, wood[1])

    # Stout upper amber glass bulb (y=12..15)
    row_12 = [orange[0], orange[4], orange[5], orange[3], orange[2], orange[0]]
    for i, col in enumerate(row_12):
        c.set_px(x0 + 1 + i, 12, col)

    row_13 = [orange[0], orange[5], yellow[5], orange[4], orange[3], orange[2], orange[1], orange[0]]
    for i, col in enumerate(row_13):
        c.set_px(x0 + i, 13, col)

    row_14 = [orange[0], orange[4], yellow[5], yellow[4], yellow[3], orange[3], orange[1], orange[0]]
    for i, col in enumerate(row_14):
        c.set_px(x0 + i, 14, col)

    row_15 = [orange[0], yellow[4], yellow[5], yellow[3], orange[2], orange[0]]
    for i, col in enumerate(row_15):
        c.set_px(x0 + 1 + i, 15, col)

    # Pinched hourglass waist (y=16..17, 4px wide)
    for i, col in enumerate([orange[0], yellow[4], orange[3], orange[0]]):
        c.set_px(x0 + 2 + i, 16, col)
    for i, col in enumerate([orange[0], orange[4], yellow[5], orange[0]]):
        c.set_px(x0 + 2 + i, 17, col)

    # Stout lower amber glass bulb with mounded sand (y=18..21)
    row_18 = [orange[0], orange[5], orange[4], yellow[4], orange[2], orange[0]]
    for i, col in enumerate(row_18):
        c.set_px(x0 + 1 + i, 18, col)

    row_19 = [orange[0], yellow[5], orange[4], yellow[5], yellow[4], orange[3], orange[1], orange[0]]
    for i, col in enumerate(row_19):
        c.set_px(x0 + i, 19, col)

    row_20 = [orange[0], orange[4], yellow[5], yellow[4], yellow[3], yellow[2], orange[2], orange[0]]
    for i, col in enumerate(row_20):
        c.set_px(x0 + i, 20, col)

    row_21 = [orange[0], yellow[4], yellow[3], yellow[2], orange[1], orange[0]]
    for i, col in enumerate(row_21):
        c.set_px(x0 + 1 + i, 21, col)

    # Bottom square oak cap (y=22..24)
    c.set_px(x0, 22, wood[0])
    c.set_px(x0 + 1, 22, cedar[6])
    c.hline(x0 + 2, x0 + 5, 22, cedar[5])
    c.set_px(x0 + 6, 22, cedar[4])
    c.set_px(x0 + 7, 22, wood[0])

    c.set_px(x0, 23, wood[0])
    c.hline(x0 + 1, x0 + 3, 23, wood[4])
    c.hline(x0 + 4, x0 + 6, 23, wood[3])
    c.set_px(x0 + 7, 23, wood[0])

    c.hline(x0, x0 + 7, 24, wood[0])


def build_hourglass_bookends() -> Image.Image:
    """32x32 px: Two stout amber hourglasses at ends of low oak base with 3 upright blue volumes wedged between square caps."""
    c = Canvas(32, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    blue = PAL["blue"]
    navy = PAL["navy"]
    tile = PAL["tile"]
    asphalt = PAL["asphalt"]

    # Opaque floor contact shadow
    c.hline(2, 30, 30, asphalt[0])
    c.set_px(1, 30, asphalt[1])
    c.set_px(31, 30, asphalt[1])
    c.vline(31, 24, 29, asphalt[0])
    c.set_px(31, 23, asphalt[1])

    # Low oak base (x=1..30, y=22..29)
    # Top plane (y=22..25)
    c.hline(2, 29, 22, wood[0])
    for y in (23, 24):
        c.set_px(1, y, wood[0])
        c.hline(2, 15, y, cedar[4])
        c.hline(16, 29, y, cedar[3])
        c.set_px(30, y, wood[0])
    c.set_px(1, 25, wood[0])
    c.hline(2, 18, 25, cedar[5])
    c.hline(19, 29, 25, cedar[4])
    c.set_px(30, 25, wood[0])

    # Front vertical face of low oak base (y=26..29)
    c.set_px(1, 26, wood[0])
    c.hline(2, 18, 26, wood[5])
    c.hline(19, 29, 26, wood[4])
    c.set_px(30, 26, wood[0])

    c.set_px(1, 27, wood[0])
    c.hline(2, 20, 27, wood[4])
    c.hline(21, 29, 27, wood[3])
    # Wood grain accents
    c.hline(6, 9, 27, wood[3])
    c.hline(15, 18, 27, wood[3])
    c.hline(25, 28, 27, wood[2])
    c.set_px(30, 27, wood[0])

    c.set_px(1, 28, wood[0])
    c.hline(2, 7, 28, wood[3])
    c.hline(8, 23, 28, wood[0])  # Recessed center apron bottom edge
    c.hline(24, 29, 28, wood[2])
    c.set_px(30, 28, wood[0])

    # Bracket feet at ends (x=1..7 and x=24..30) + under-apron shadow
    c.hline(1, 7, 29, wood[0])
    c.hline(8, 23, 29, asphalt[0])
    c.hline(24, 30, 29, wood[0])

    # Three upright blue volumes wedged tightly between x=9 and x=22
    # Volume 1 (Left: x=9..13, royal blue)
    c.hline(9, 13, 6, blue[0])
    for y in range(7, 10):
        c.set_px(9, y, blue[4])
        c.hline(10, 12, y, cream[5] if y < 9 else cream[4])
        c.set_px(13, y, blue[2])
    c.set_px(11, 8, cream[3])
    c.set_px(9, 10, blue[1])
    c.hline(10, 12, 10, blue[5])
    c.set_px(13, 10, blue[0])

    for y in range(11, 24):
        c.set_px(9, y, blue[1])
        c.set_px(10, y, blue[4])
        c.set_px(11, y, blue[3])
        c.set_px(12, y, blue[2])
        c.set_px(13, y, blue[0])
    for by in (14, 21):
        c.set_px(10, by, yellow[4])
        c.set_px(11, by, yellow[3])
        c.set_px(12, by, yellow[2])
    c.set_px(11, 17, yellow[4])
    c.hline(9, 13, 24, blue[0])

    # Volume 2 (Center: x=14..17, tallest, deep navy blue)
    c.hline(14, 17, 3, navy[0])
    for y in range(4, 8):
        c.set_px(14, y, navy[4])
        c.hline(15, 16, y, cream[6] if y < 6 else cream[4])
        c.set_px(17, y, navy[2])
    c.set_px(14, 8, navy[2])
    c.hline(15, 16, 8, navy[5])
    c.set_px(17, 8, navy[0])

    for y in range(9, 24):
        c.set_px(14, y, navy[4])
        c.set_px(15, y, navy[3])
        c.set_px(16, y, navy[2])
        c.set_px(17, y, navy[0])
    for ly in (12, 13):
        c.set_px(14, ly, cream[5])
        c.set_px(15, ly, cream[4])
        c.set_px(16, ly, cream[2])
    for by in (10, 17, 21):
        c.set_px(14, by, yellow[4])
        c.set_px(15, by, yellow[3])
        c.set_px(16, by, yellow[1])
    c.hline(14, 17, 24, navy[0])

    # Volume 3 (Right: x=18..22, slate-cerulean blue)
    c.hline(18, 22, 5, tile[0])
    for y in range(6, 9):
        c.set_px(18, y, tile[5])
        c.hline(19, 21, y, cream[5] if y < 8 else cream[4])
        c.set_px(22, y, tile[3])
    c.set_px(20, 7, cream[3])
    c.set_px(18, 9, tile[2])
    c.hline(19, 21, 9, tile[6])
    c.set_px(22, 9, tile[0])

    for y in range(10, 24):
        c.set_px(18, y, tile[4])
        c.set_px(19, y, tile[4] if y < 16 else tile[3])
        c.set_px(20, y, tile[3])
        c.set_px(21, y, tile[2])
        c.set_px(22, y, tile[0])
    for by in (13, 18, 22):
        c.set_px(18, by, yellow[4])
        c.set_px(19, by, yellow[3])
        c.set_px(20, by, yellow[2])
        c.set_px(21, by, yellow[1])
    c.hline(18, 22, 24, tile[0])

    # Two stout amber hourglasses standing at left (x=1..8) and right (x=23..30) ends
    draw_stout_hourglass(c, 1)
    draw_stout_hourglass(c, 23)

    return c.img


def build_bookbinder_glue_pot() -> Image.Image:
    """32x32 px: Cream ceramic glue pot nesting inside squat copper water bath on 3 feet, wide flat brush leaning across open mouth toward viewer."""
    c = Canvas(32, 32)
    orange = PAL["orange"]
    cream = PAL["cream"]
    yellow = PAL["yellow"]
    straw = PAL["straw"]
    steel = PAL["steel"]
    darkwood = PAL["darkwood"]
    wood = PAL["wood"]
    glass = PAL["glass"]
    asphalt = PAL["asphalt"]

    cx = 15.5

    # 1. Soft opaque contact shadow on floor under tripod feet
    for y in range(26, 31):
        for x in range(4, 28):
            d = ((x - cx) / 11.5) ** 2 + ((y - 28.3) / 2.2) ** 2
            if d <= 0.72:
                c.set_px(x, y, asphalt[0])
            elif d <= 1.0:
                c.set_px(x, y, asphalt[1])

    # 2. Three tripod feet supporting the squat copper water bath
    # Left foot (x=5..8, y=23..28)
    c.rect(6, 23, 8, 27, orange[0])
    c.vline(6, 24, 27, orange[0])
    c.vline(7, 24, 27, orange[3])
    c.vline(8, 24, 27, orange[1])
    c.set_px(5, 27, orange[0])
    c.set_px(6, 27, orange[4])
    c.hline(5, 8, 28, orange[0])

    # Right foot (x=23..26, y=23..28)
    c.rect(23, 23, 25, 27, orange[0])
    c.vline(23, 24, 27, orange[2])
    c.vline(24, 24, 27, orange[1])
    c.vline(25, 24, 27, orange[0])
    c.set_px(25, 27, orange[2])
    c.set_px(26, 27, orange[0])
    c.hline(23, 26, 28, orange[0])

    # Center-front tripod foot stepping slightly closer in 3/4 view (x=14..17, y=24..29)
    c.rect(14, 24, 17, 29, orange[0])
    c.vline(15, 25, 28, orange[4])
    c.vline(16, 25, 28, orange[2])
    c.set_px(15, 28, orange[3])

    # 3. Squat copper water bath body (y=10..25)
    belly_spans = {
        11: (4, 27),
        12: (4, 27),
        13: (3, 28),
        14: (3, 28),
        15: (3, 28),
        16: (3, 28),
        17: (3, 28),
        18: (3, 28),
        19: (3, 28),
        20: (4, 27),
        21: (4, 27),
        22: (5, 26),
        23: (6, 25),
        24: (8, 23),
        25: (11, 20),
    }
    for y, (xl, xr) in belly_spans.items():
        for x in range(xl, xr + 1):
            is_border = (x == xl or x == xr or y == 25)
            if not is_border and y < 25:
                nxl, nxr = belly_spans[y + 1]
                if x < nxl or x > nxr:
                    is_border = True
            if is_border:
                c.set_px(x, y, orange[0])
            else:
                # Cylindrical + spherical copper shading from top-left
                nx = (x - cx) / 12.5
                ny = (y - 16.0) / 8.5
                if nx < -0.35 and -0.35 <= ny <= 0.25:
                    col = orange[5] if (-0.7 <= nx <= -0.45 and -0.2 <= ny <= 0.1) else orange[4]
                elif nx < 0.15 and ny < 0.45:
                    col = orange[3]
                elif nx < 0.55 and ny < 0.65:
                    col = orange[2]
                else:
                    col = orange[1]
                c.set_px(x, y, col)

    # Hammered waist seam band across copper belly (y=17..18)
    for x in range(4, 28):
        c.set_px(x, 17, orange[1] if x > 18 else orange[2])
    for x in range(5, 26):
        if x < 12:
            c.set_px(x, 18, orange[5] if 7 <= x <= 9 else orange[4])
        elif x < 20:
            c.set_px(x, 18, orange[3])

    # Squat copper side lug handles
    # Left handle (x=1..3, y=13..17)
    c.rect(1, 13, 3, 17, orange[0])
    c.hline(2, 3, 14, orange[4])
    c.set_px(1, 14, orange[0])
    c.set_px(2, 16, orange[2])
    # Right handle (x=28..30, y=13..17)
    c.rect(28, 13, 30, 17, orange[0])
    c.hline(28, 29, 14, orange[3])
    c.set_px(29, 16, orange[1])

    # 4. Copper water bath rolled top rim & simmering water annulus (center=(15.5, 10.5))
    for y in range(6, 16):
        for x in range(4, 28):
            d_out = ((x - cx) / 11.6) ** 2 + ((y - 10.5) / 4.4) ** 2
            d_in = ((x - cx) / 9.6) ** 2 + ((y - 10.5) / 3.1) ** 2
            if d_out <= 1.0:
                if d_out >= 0.80:
                    c.set_px(x, y, orange[0])
                elif d_in > 1.0:
                    # Rolled copper rim top surface
                    if x < 13 and y <= 11:
                        c.set_px(x, y, orange[5] if x < 10 else orange[4])
                    elif x < 20:
                        c.set_px(x, y, orange[3])
                    else:
                        c.set_px(x, y, orange[2])
                else:
                    # Simmering water bath inside copper rim
                    if d_in >= 0.72:
                        c.set_px(x, y, glass[1])
                    else:
                        c.set_px(x, y, glass[2])
    # Bright water ripples visible at left and right sides of the bath gap
    c.set_px(7, 10, glass[5])
    c.set_px(7, 11, glass[4])
    c.set_px(24, 10, glass[4])
    c.set_px(23, 11, glass[3])

    # 5. Cream ceramic glue pot nesting inside the copper water bath
    # Short vertical glazed ceramic collar emerging from the water bath (x=8..23, y=7..13)
    for x in range(8, 24):
        dx = abs(x - cx) / 7.8
        y_bot = int(round(12.8 - 1.5 * (dx ** 2)))
        for y in range(7, y_bot + 1):
            if x == 8 or x == 23 or y == y_bot:
                c.set_px(x, y, cream[0])
            else:
                if x <= 11:
                    c.set_px(x, y, cream[6] if x <= 10 else cream[5])
                elif x <= 17:
                    c.set_px(x, y, cream[4])
                elif x <= 20:
                    c.set_px(x, y, cream[3])
                else:
                    c.set_px(x, y, cream[2])

    # Rolled cream ceramic top rim & golden glue pool inside open mouth (center=(15.5, 6.5))
    for y in range(3, 11):
        for x in range(7, 25):
            d_out = ((x - cx) / 8.6) ** 2 + ((y - 6.5) / 3.5) ** 2
            d_in = ((x - cx) / 6.3) ** 2 + ((y - 6.6) / 2.2) ** 2
            if d_out <= 1.0:
                if d_out >= 0.78:
                    c.set_px(x, y, cream[0])
                elif d_in > 1.0:
                    # Glazed cream rim top plane
                    if x < 14 and y <= 7:
                        c.set_px(x, y, cream[6])
                    elif x < 19:
                        c.set_px(x, y, cream[5])
                    else:
                        c.set_px(x, y, cream[4] if y < 7 else cream[3])
                else:
                    # Inside open mouth: shaded back ceramic wall above golden hide glue pool
                    if y <= 5:
                        c.set_px(x, y, cream[1] if x > 14 else cream[2])
                    else:
                        if x <= 12:
                            c.set_px(x, y, yellow[4])
                        elif x <= 18:
                            c.set_px(x, y, yellow[3])
                        else:
                            c.set_px(x, y, yellow[2])
    # Specular highlight on molten amber glue pool
    c.set_px(10, 6, yellow[5])
    c.set_px(11, 7, yellow[5])

    # 6. Wide flat brush leaning across the open mouth toward the viewer
    # Cast shadow of the forward-jutting handle onto ceramic collar and copper belly
    for sy in range(11, 14):
        c.set_px(20, sy, cream[1])
    for sy in range(14, 21):
        c.set_px(20, sy, orange[1])
        c.set_px(21, sy, orange[1])
    c.hline(17, 20, 21, orange[1])

    # Wide flat bristle head (8px wide) resting across back rim and spanning open mouth (y=2..7)
    bristle_stripes = [straw[0], straw[5], straw[3], straw[4], straw[2], straw[4], straw[1], straw[0]]
    glue_tip_stripes = [yellow[0], yellow[5], yellow[4], straw[4], yellow[3], straw[3], yellow[2], straw[0]]
    for y in range(2, 8):
        bx0 = 11 if y <= 4 else 12
        row_cols = glue_tip_stripes if y <= 3 else bristle_stripes
        for i, col in enumerate(row_cols):
            c.set_px(bx0 + i, y, col)
    c.hline(12, 17, 2, yellow[0])

    # Wide flat riveted steel ferrule resting on front ceramic lip (y=8..10, 8px wide)
    ferrule_8 = [steel[0], steel[6], steel[5], steel[4], steel[4], steel[3], steel[2], steel[0]]
    for i, col in enumerate(ferrule_8):
        c.set_px(12 + i, 8, col)
        c.set_px(13 + i, 9, col)
    c.set_px(14, 9, steel[1])  # Left rivet
    c.set_px(18, 9, steel[1])  # Right rivet
    c.hline(13, 20, 10, steel[0])

    # Shaped flat dark-walnut wooden brush handle leaning forward toward viewer (y=11..20)
    # Tapered neck at y=11 (x=14..19)
    for i, col in enumerate([darkwood[0], wood[5], darkwood[5], darkwood[4], darkwood[2], darkwood[0]]):
        c.set_px(14 + i, 11, col)

    # Main flat paddle handle body (y=12..18, x=15..19)
    for y in range(12, 19):
        c.set_px(15, y, darkwood[0])
        c.set_px(16, y, wood[5] if y < 17 else darkwood[5])
        c.set_px(17, y, darkwood[4])
        c.set_px(18, y, darkwood[2])
        c.set_px(19, y, darkwood[0])

    # Hanging hole near tip of wooden handle
    c.set_px(17, 17, darkwood[0])
    c.set_px(17, 18, wood[5])

    # Rounded front thickness bevel of handle tip facing viewer (y=19..20)
    for i, col in enumerate([darkwood[0], darkwood[3], darkwood[2], darkwood[1], darkwood[0]]):
        c.set_px(15 + i, 19, col)
    c.hline(16, 18, 20, darkwood[0])

    return c.img


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-spiral-folio", (32, 16), build_spiral_folio()),
        ("fa-library-hourglass-bookends", (32, 32), build_hourglass_bookends()),
        ("fa-library-bookbinder-glue-pot", (32, 32), build_bookbinder_glue_pot()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()