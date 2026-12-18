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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


class PixelCanvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.pix = self.img.load()

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.pix[x, y] = col

    def hline(self, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, col)

    def rect(
        self,
        x1: int,
        y1: int,
        x2: int,
        y2: int,
        fill=None,
        outline=None,
    ) -> None:
        self.draw.rectangle([x1, y1, x2, y2], fill=fill, outline=outline)

    def poly(self, pts: list[tuple[int, int]], fill=None, outline=None) -> None:
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                )


def draw_ladle_coal_sled() -> Image.Image:
    # 48x16: Deep copper scoop filled with angular coal on two iron runners,
    # broad handle curving upward at the towing end (right side).
    c = PixelCanvas(48, 16)
    INK = PAL["ink"]
    COPPER = PAL["orange"]
    IRON = PAL["steel"]
    COAL = PAL["kuro"]

    # 1. Soft opaque contact shadows under front and rear runners
    c.hline(3, 40, 15, INK[0])
    c.px(2, 15, INK[1])
    c.px(41, 15, INK[1])
    c.hline(6, 36, 14, INK[1])
    c.hline(30, 41, 11, INK[0])

    # 2. Rear iron runner (offset up-right in 3/4 view, visible behind rear & under handle)
    c.hline(1, 3, 8, IRON[0])
    c.px(2, 8, IRON[3])
    c.hline(1, 3, 9, IRON[2])
    c.px(1, 9, IRON[0])
    c.hline(1, 3, 10, IRON[0])

    c.hline(29, 40, 8, IRON[0])
    c.hline(29, 40, 9, IRON[3])
    c.hline(35, 40, 9, IRON[2])
    c.hline(29, 40, 10, IRON[0])
    # Rear runner upturned towing tip
    c.px(41, 7, IRON[0])
    c.px(41, 8, IRON[3])
    c.px(41, 9, IRON[0])
    c.px(42, 6, IRON[0])
    c.px(42, 7, IRON[4])
    c.px(42, 8, IRON[0])
    c.px(43, 6, IRON[0])
    c.px(43, 7, IRON[0])
    # Rear brace connecting handle neck to rear runner
    c.px(35, 8, IRON[2])
    c.px(36, 8, IRON[0])

    # 3. Deep copper scoop body (x=3..30, y=2..12)
    scoop_spans = {
        2: (8, 25),
        3: (5, 27),
        4: (4, 29),
        5: (3, 30),
        6: (3, 30),
        7: (3, 29),
        8: (3, 29),
        9: (4, 28),
        10: (5, 27),
        11: (6, 25),
        12: (8, 23),
    }
    for y, (xl, xr) in scoop_spans.items():
        c.hline(xl, xr, y, COPPER[0])

    # Back copper rim & interior wall before placing coal
    c.hline(8, 25, 3, COPPER[4])
    c.hline(9, 17, 3, COPPER[5])
    c.hline(5, 8, 4, COPPER[5])
    c.hline(25, 28, 4, COPPER[3])
    c.px(4, 5, COPPER[5])
    c.px(5, 5, COPPER[4])
    c.px(28, 5, COPPER[3])
    c.px(29, 5, COPPER[2])
    # Dark interior hollow of scoop
    for y in range(4, 7):
        c.hline(6, 27, y, COPPER[1])

    # Exterior deep belly of copper scoop (y=7..11)
    for x in range(4, 29):
        # Row 7
        if 4 <= x <= 28:
            col = COPPER[4] if x < 12 else (COPPER[3] if x < 21 else COPPER[2])
            c.px(x, 7, col)
        # Row 8
        if 4 <= x <= 28:
            col = COPPER[4] if x < 11 else (COPPER[3] if x < 19 else (COPPER[2] if x < 25 else COPPER[1]))
            c.px(x, 8, col)
        # Row 9
        if 5 <= x <= 27:
            col = COPPER[3] if x < 11 else (COPPER[2] if x < 20 else COPPER[1])
            c.px(x, 9, col)
        # Row 10
        if 6 <= x <= 26:
            col = COPPER[3] if x < 9 else (COPPER[2] if x < 17 else COPPER[1])
            c.px(x, 10, col)
        # Row 11
        if 7 <= x <= 24:
            col = COPPER[2] if x < 12 else COPPER[1]
            c.px(x, 11, col)

    # Hammered rivets along copper belly
    for rx in (8, 13, 18, 23):
        c.px(rx, 9, COPPER[5])
        c.px(rx + 1, 10, COPPER[1])

    # 4. Angular coal chunks heaped inside the scoop (y=1..6, x=6..27)
    # Chunk A (left angular block)
    c.poly([(6, 5), (7, 2), (10, 2), (11, 4), (10, 6), (6, 6)], fill=COAL[2], outline=COAL[0])
    c.hline(8, 9, 3, COAL[4])
    c.px(7, 4, COAL[3])
    c.px(10, 4, COAL[1])

    # Chunk B (tallest left-center shard cresting at y=1)
    c.poly([(10, 6), (11, 2), (13, 1), (16, 2), (16, 6)], fill=COAL[2], outline=COAL[0])
    c.hline(12, 13, 2, COAL[4])
    c.px(12, 3, COAL[3])
    c.px(13, 3, COAL[3])
    c.vline(15, 3, 5, COAL[1])

    # Chunk C (right-center sharp block cresting at y=1)
    c.poly([(16, 6), (17, 1), (20, 1), (22, 3), (21, 6)], fill=COAL[1], outline=COAL[0])
    c.hline(18, 19, 2, COAL[4])
    c.hline(17, 19, 3, COAL[3])
    c.px(18, 4, COAL[2])

    # Chunk D (right angular wedge)
    c.poly([(21, 6), (22, 2), (25, 2), (27, 4), (26, 6)], fill=COAL[1], outline=COAL[0])
    c.hline(23, 24, 3, COAL[3])
    c.px(23, 4, COAL[2])

    # Chunk E (foreground faceted lump overlapping center)
    c.poly([(12, 6), (13, 4), (17, 3), (19, 5), (18, 6)], fill=COAL[2], outline=COAL[0])
    c.hline(14, 16, 4, COAL[4])
    c.hline(14, 16, 5, COAL[3])
    c.px(17, 5, COAL[1])

    # Redraw front copper rim lip overlapping bottom of coal heap for 3/4 depth
    c.px(4, 5, COPPER[5])
    c.hline(5, 7, 6, COPPER[5])
    c.hline(6, 7, 5, COPPER[0])
    c.hline(8, 24, 6, COPPER[0])  # inner rim crease against coal
    c.hline(8, 16, 7, COPPER[5])  # bright front lip highlight
    c.hline(17, 22, 7, COPPER[4])
    c.hline(23, 24, 7, COPPER[3])
    c.hline(25, 27, 6, COPPER[4])
    c.hline(25, 26, 5, COPPER[0])

    # 5. Broad copper handle curving upward at the towing end (x=28..46)
    # Riveted collar joint at scoop neck (x=28..29, y=4..9)
    c.vline(28, 5, 8, COPPER[3])
    c.px(28, 5, COPPER[5])
    c.px(28, 8, COPPER[1])

    # Segment 1: sturdy broad neck (x=29..34, top plane y=5..7, front face y=8)
    for x in range(29, 35):
        c.px(x, 4, COPPER[0])
        c.px(x, 5, COPPER[5] if x < 32 else COPPER[4])
        c.px(x, 6, COPPER[4] if x < 33 else COPPER[3])
        c.px(x, 7, COPPER[4])
        c.px(x, 8, COPPER[2] if x < 32 else COPPER[1])
        c.px(x, 9, COPPER[0])

    # Segment 2: upward curve middle (x=35..38)
    for x in (35, 36):
        c.px(x, 3, COPPER[0])
        c.px(x, 4, COPPER[4])
        c.px(x, 5, COPPER[3])
        c.px(x, 6, COPPER[4])
        c.px(x, 7, COPPER[1])
        c.px(x, 8, COPPER[0])
    for x in (37, 38):
        c.px(x, 2, COPPER[0])
        c.px(x, 3, COPPER[5])
        c.px(x, 4, COPPER[4])
        c.px(x, 5, COPPER[4])
        c.px(x, 6, COPPER[2])
        c.px(x, 7, COPPER[0])

    # Segment 3: steeper upward sweep into flared towing end (x=39..46, rising to y=0..5)
    for x in (39, 40):
        c.px(x, 1, COPPER[0])
        c.px(x, 2, COPPER[5])
        c.px(x, 3, COPPER[4])
        c.px(x, 4, COPPER[4])
        c.px(x, 5, COPPER[2])
        c.px(x, 6, COPPER[0])
    for x in (41, 42):
        c.px(x, 1, COPPER[0])
        c.px(x, 2, COPPER[5])
        c.px(x, 3, COPPER[4])
        c.px(x, 4, COPPER[3])
        c.px(x, 5, COPPER[1])
        c.px(x, 6, COPPER[0])
    for x in (43, 44, 45):
        c.px(x, 0, COPPER[0])
        c.px(x, 1, COPPER[5])
        c.px(x, 2, COPPER[4])
        c.px(x, 3, COPPER[3])
        c.px(x, 4, COPPER[1])
        c.px(x, 5, COPPER[0])
    # Towing eyelet punched through broad upturned handle head
    c.px(44, 2, COPPER[0])
    c.px(44, 3, INK[0])
    c.px(45, 2, COPPER[5])
    # Rounded outer tip of upturned handle at x=46
    c.vline(46, 1, 4, COPPER[0])

    # 6. Front iron runner & vertical mounting struts (y=9..14)
    # Front runner main rail
    c.hline(3, 38, 13, IRON[3])
    c.hline(4, 22, 13, IRON[4])
    c.hline(3, 38, 14, IRON[0])
    # Rear tail curl of front runner
    c.px(1, 12, IRON[0])
    c.px(2, 11, IRON[0])
    c.px(2, 12, IRON[4])
    c.px(2, 13, IRON[0])
    c.px(3, 12, IRON[0])
    # Front sled curl of front runner (x=39..43)
    c.px(39, 12, IRON[4])
    c.px(39, 13, IRON[2])
    c.px(39, 14, IRON[0])
    c.px(40, 12, IRON[4])
    c.px(40, 13, IRON[0])
    c.px(41, 11, IRON[4])
    c.px(41, 12, IRON[2])
    c.px(41, 13, IRON[0])
    c.px(42, 10, IRON[5])
    c.px(42, 11, IRON[2])
    c.px(42, 12, IRON[0])
    c.px(43, 10, IRON[0])
    c.px(43, 11, IRON[0])

    # Three iron saddle struts bolting scoop & neck to front runner
    for sx in (8, 21):
        c.vline(sx, 10, 13, IRON[0])
        c.vline(sx + 1, 10, 13, IRON[3])
        c.px(sx + 1, 10, IRON[4])
        c.px(sx + 1, 11, IRON[5])  # bright rivet
        c.vline(sx + 2, 10, 13, IRON[0])
    # Neck support strut at x=31..33
    c.vline(31, 9, 12, IRON[0])
    c.vline(32, 9, 13, IRON[3])
    c.px(32, 10, IRON[5])
    c.vline(33, 9, 12, IRON[0])

    return c.img


def draw_gear_rim_oval_mirror() -> Image.Image:
    # 32x48: Tall oval mirror in a blunt-toothed brass frame above a narrow
    # slate dresser, with one broad copper drawer pulled halfway out.
    c = PixelCanvas(32, 48)
    INK = PAL["ink"]
    BRASS = PAL["yellow"]
    GLASS = PAL["glass"]
    SLATE = PAL["kawara"]
    COPPER = PAL["orange"]
    IRON = PAL["steel"]

    # 1. Ground contact shadow under narrow slate dresser
    c.hline(5, 26, 46, INK[0])
    c.hline(4, 27, 45, INK[1])
    c.hline(7, 24, 45, INK[0])

    # 2. Rear dark iron vanity mounting posts behind mirror bottom & dresser top
    c.rect(8, 23, 11, 27, fill=IRON[2], outline=IRON[0])
    c.px(9, 25, IRON[3])
    c.rect(20, 23, 23, 27, fill=IRON[1], outline=IRON[0])

    # 3. Narrow slate dresser (x=5..26, y=27..45)
    # 3/4 Top slate slab (y=27..33: 5px top surface + 1px front lip + 1px bottom edge)
    c.rect(5, 27, 26, 33, fill=SLATE[4], outline=SLATE[0])
    # Subtle chamfer on back slate corners
    c.px(5, 27, (0, 0, 0, 0))
    c.px(26, 27, (0, 0, 0, 0))
    c.px(6, 27, SLATE[0])
    c.px(5, 28, SLATE[0])
    c.px(25, 27, SLATE[0])
    c.px(26, 28, SLATE[0])

    # Top plane lighting & natural slate strata marks
    c.hline(7, 23, 28, SLATE[5])
    c.vline(6, 29, 31, SLATE[5])
    c.hline(10, 13, 29, SLATE[3])
    c.hline(18, 21, 30, SLATE[3])
    c.px(19, 29, SLATE[5])
    # Front bevel ridge of top plane (y=31) and front slab thickness (y=32)
    c.hline(6, 19, 31, SLATE[5])
    c.hline(20, 25, 31, SLATE[4])
    c.hline(6, 18, 32, SLATE[3])
    c.hline(19, 25, 32, SLATE[2])

    # Slate cabinet front body (x=6..25, y=33..45)
    c.rect(6, 33, 25, 44, fill=SLATE[2], outline=SLATE[0])
    c.hline(7, 24, 34, SLATE[1])  # overhang shadow

    # Left & right slate pilasters and notched block feet
    c.vline(7, 34, 44, SLATE[4])
    c.vline(8, 34, 43, SLATE[3])
    c.rect(6, 43, 9, 45, fill=SLATE[3], outline=SLATE[0])
    c.px(7, 44, SLATE[4])

    c.vline(23, 34, 43, SLATE[2])
    c.vline(24, 34, 44, SLATE[1])
    c.rect(22, 43, 25, 45, fill=SLATE[2], outline=SLATE[0])
    c.px(24, 44, SLATE[1])

    # Recessed kickspace between dresser feet
    c.hline(10, 21, 44, SLATE[0])
    c.hline(10, 21, 45, INK[0])

    # 4. Broad copper drawer pulled halfway out (x=8..23, y=34..42)
    c.hline(8, 23, 34, SLATE[0])
    # 3/4 Pulled-out copper drawer side rails & visible dark hollow interior (y=35..37)
    c.vline(8, 35, 37, COPPER[0])
    c.vline(9, 35, 37, COPPER[4])
    c.px(9, 35, COPPER[5])

    c.vline(22, 35, 37, COPPER[3])
    c.vline(23, 35, 37, COPPER[0])

    c.hline(10, 21, 35, INK[0])
    c.hline(10, 21, 36, COPPER[0])
    c.hline(10, 15, 37, COPPER[2])
    c.hline(16, 21, 37, COPPER[1])

    # Protruding broad copper drawer front face (x=8..23, y=38..42)
    c.rect(8, 38, 23, 42, fill=COPPER[3], outline=COPPER[0])
    # Top lip thickness of copper drawer front (y=38)
    c.hline(9, 17, 38, COPPER[5])
    c.hline(18, 22, 38, COPPER[4])
    # Front plate directional shading
    c.hline(9, 15, 39, COPPER[4])
    c.vline(9, 39, 41, COPPER[4])
    c.hline(10, 22, 41, COPPER[2])
    c.vline(21, 39, 41, COPPER[2])
    c.vline(22, 39, 41, COPPER[1])
    # Corner copper rivets on drawer face
    c.px(10, 39, COPPER[5])
    c.px(21, 39, COPPER[4])
    # Iron drawer pull handle centered on drawer front
    c.px(13, 40, IRON[0])
    c.hline(14, 17, 40, IRON[4])
    c.px(15, 40, IRON[5])
    c.px(18, 40, IRON[0])
    c.hline(14, 17, 41, COPPER[1])

    # Cast drop shadows from pulled-out drawer onto slate dresser front
    c.hline(9, 23, 43, SLATE[0])
    c.vline(24, 36, 42, SLATE[1])

    # 5. Tall oval mirror in blunt-toothed brass frame (x=5..26, y=1..25)
    cx, cy = 15.5, 13.0
    teeth_boxes = [
        (14, 1, 17, 3),    # 12 o'clock
        (14, 23, 17, 25),  # 6 o'clock
        (5, 12, 7, 14),    # 9 o'clock
        (24, 12, 26, 14),  # 3 o'clock
        (9, 2, 11, 4),     # 11 o'clock
        (20, 2, 22, 4),    # 1 o'clock
        (6, 7, 8, 9),      # 10 o'clock
        (23, 7, 25, 9),    # 2 o'clock
        (6, 17, 8, 19),    # 8 o'clock
        (23, 17, 25, 19),  # 4 o'clock
        (9, 22, 11, 24),   # 7 o'clock
        (20, 22, 22, 24),  # 5 o'clock
    ]

    def in_gear_frame(px_x: int, px_y: int) -> bool:
        if ((px_x - cx) / 7.8) ** 2 + ((px_y - cy) / 9.8) ** 2 <= 1.0:
            return True
        for x1, y1, x2, y2 in teeth_boxes:
            if x1 <= px_x <= x2 and y1 <= px_y <= y2:
                return True
        return False

    def in_glass(px_x: int, px_y: int) -> bool:
        return ((px_x - cx) / 5.3) ** 2 + ((px_y - cy) / 7.3) ** 2 <= 1.0

    def in_inner_bezel(px_x: int, px_y: int) -> bool:
        return ((px_x - cx) / 6.2) ** 2 + ((px_y - cy) / 8.2) ** 2 <= 1.0

    # Render brass gear-rim frame with material outline and 3/4 top-left lighting
    for y in range(1, 26):
        for x in range(5, 27):
            if not in_gear_frame(x, y) or in_glass(x, y):
                continue
            # Check if on outer perimeter of gear frame
            is_outer_edge = not (
                in_gear_frame(x - 1, y)
                and in_gear_frame(x + 1, y)
                and in_gear_frame(x, y - 1)
                and in_gear_frame(x, y + 1)
            )
            if is_outer_edge:
                c.px(x, y, BRASS[0])
                continue

            # Inner bezel ring immediately bordering the glass
            if in_inner_bezel(x, y):
                if x + y < 28:
                    c.px(x, y, BRASS[1])  # recessed inner top-left bevel
                else:
                    c.px(x, y, BRASS[4])  # bottom-right inner catchlight
                continue

            # Directional bevel shading across brass ring & blunt gear teeth
            top_or_left_lit = (not in_gear_frame(x - 2, y)) or (not in_gear_frame(x, y - 2))
            bot_or_right_shade = (not in_gear_frame(x + 2, y)) or (not in_gear_frame(x, y + 2))
            diag = (x - cx) + (y - cy)
            if top_or_left_lit and diag < 3:
                c.px(x, y, BRASS[5] if diag < -4 else BRASS[4])
            elif bot_or_right_shade and diag > -2:
                c.px(x, y, BRASS[1] if diag > 5 else BRASS[2])
            else:
                c.px(x, y, BRASS[4] if diag < -3 else (BRASS[3] if diag < 4 else BRASS[2]))

    # Brass rivets on the frame corners
    for rx, ry in ((11, 6), (20, 6), (11, 20), (20, 20)):
        c.px(rx, ry, BRASS[5])

    # Render tall oval mirror glass surface with recessed shadow & diagonal reflections
    for y in range(5, 22):
        for x in range(10, 22):
            if not in_glass(x, y):
                continue
            # 1px recessed shadow along top and left inner rim
            if not in_glass(x - 1, y) or not in_glass(x, y - 1):
                c.px(x, y, GLASS[0] if (x + y < 26) else GLASS[1])
                continue
            if not in_glass(x + 1, y) or not in_glass(x, y + 1):
                c.px(x, y, GLASS[2])
                continue

            s = x + y
            if s == 24:
                c.px(x, y, GLASS[6])
            elif s in (23, 25):
                c.px(x, y, GLASS[5])
            elif s == 28:
                c.px(x, y, GLASS[5])
            elif y < 12:
                c.px(x, y, GLASS[2])
            elif y < 16:
                c.px(x, y, GLASS[3])
            else:
                c.px(x, y, GLASS[4])

    return c.img


def draw_rammed_cork_jug() -> Image.Image:
    # 32x32: Square-bodied copper jug stands on chamfered corners, with a broad
    # cork above its short neck and one angular iron handle.
    c = PixelCanvas(32, 32)
    INK = PAL["ink"]
    COPPER = PAL["orange"]
    CORK = PAL["cedar"]
    IRON = PAL["steel"]

    # 1. Soft opaque contact shadow under chamfered corner feet
    c.hline(5, 23, 30, INK[0])
    c.hline(4, 24, 29, INK[0])
    c.px(3, 29, INK[1])
    c.px(25, 29, INK[1])

    # 2. Square-bodied copper jug with chamfered corners (x=4..23, y=9..29)
    # 3/4 Top octagonal-chamfered shoulder plane (y=9..15)
    c.hline(7, 20, 9, COPPER[0])

    c.px(6, 10, COPPER[0])
    c.hline(7, 14, 10, COPPER[5])
    c.hline(15, 20, 10, COPPER[4])
    c.px(21, 10, COPPER[0])

    c.px(5, 11, COPPER[0])
    c.hline(6, 15, 11, COPPER[5])
    c.hline(16, 21, 11, COPPER[4])
    c.px(22, 11, COPPER[0])

    c.px(4, 12, COPPER[0])
    c.hline(5, 14, 12, COPPER[5])
    c.hline(15, 22, 12, COPPER[4])
    c.px(23, 12, COPPER[0])

    # Front diagonal chamfer bevels of top plane (y=13..15)
    c.px(4, 13, COPPER[0])
    c.px(5, 13, COPPER[5])  # front-left chamfer ridge
    c.hline(6, 15, 13, COPPER[4])
    c.hline(16, 21, 13, COPPER[3])
    c.px(22, 13, COPPER[3])  # front-right chamfer ridge
    c.px(23, 13, COPPER[0])

    c.px(4, 14, COPPER[0])
    c.px(5, 14, COPPER[4])  # left vertical chamfer facet begins
    c.px(6, 14, COPPER[5])  # front-left chamfer ridge
    c.hline(7, 15, 14, COPPER[4])
    c.hline(16, 20, 14, COPPER[3])
    c.px(21, 14, COPPER[3])  # front-right chamfer ridge
    c.px(22, 14, COPPER[2])  # right vertical chamfer facet begins
    c.px(23, 14, COPPER[0])

    c.px(4, 15, COPPER[0])
    c.hline(5, 6, 15, COPPER[4])
    c.hline(7, 16, 15, COPPER[5])  # bright horizontal front shoulder ridge
    c.hline(17, 20, 15, COPPER[4])
    c.hline(21, 22, 15, COPPER[2])
    c.px(23, 15, COPPER[0])

    # Vertical square body & vertical chamfered corners (y=16..25)
    for y in range(16, 26):
        c.px(4, y, COPPER[0])
        # Left chamfered vertical corner (facing top-left light)
        c.px(5, y, COPPER[5] if y < 19 else (COPPER[4] if y < 23 else COPPER[3]))
        c.px(6, y, COPPER[4] if y < 22 else COPPER[3])
        # Bevel edge between left chamfer and flat front face
        c.px(7, y, COPPER[5] if y < 20 else COPPER[4])
        # Broad flat square front face (x=8..19)
        for x in range(8, 20):
            c.px(x, y, COPPER[3] if (x + y <= 32) else COPPER[2])
        # Bevel crease between flat front face and right chamfer
        c.px(20, y, COPPER[2] if y < 19 else COPPER[1])
        # Right chamfered vertical corner (shaded)
        c.px(21, y, COPPER[2] if y < 18 else COPPER[1])
        c.px(22, y, COPPER[1])
        c.px(23, y, COPPER[0])

    # Stamped dwarven square inset panel & rivets on flat front face (x=9..18, y=18..24)
    c.hline(9, 18, 18, COPPER[1])
    c.vline(9, 18, 24, COPPER[1])
    c.hline(10, 18, 24, COPPER[4])
    c.vline(18, 19, 24, COPPER[3])
    c.rect(12, 20, 15, 22, outline=COPPER[4])
    c.hline(13, 15, 22, COPPER[1])
    c.px(10, 19, COPPER[5])
    c.px(17, 19, COPPER[4])

    # Chamfered lower corners & chamfered corner feet (y=26..29)
    # Row 26 steps inward by 1px on both outer corners (45-deg lower chamfer)
    c.px(5, 26, COPPER[0])
    c.hline(6, 8, 26, COPPER[3])
    c.hline(9, 18, 26, COPPER[2])
    c.hline(19, 21, 26, COPPER[1])
    c.px(22, 26, COPPER[0])

    # Central raised belly bottom outline at y=27 (x=11..16)
    c.hline(11, 16, 27, COPPER[0])

    # Left chamfered corner foot (x=5..10, y=27..29)
    c.px(5, 27, COPPER[0])
    c.hline(6, 9, 27, COPPER[4])
    c.px(10, 27, COPPER[2])

    c.px(6, 28, COPPER[0])
    c.hline(7, 9, 28, COPPER[3])
    c.px(7, 28, COPPER[4])
    c.px(10, 28, COPPER[0])

    c.hline(7, 9, 29, COPPER[0])

    # Right chamfered corner foot (x=17..22, y=27..29)
    c.px(17, 27, COPPER[1])
    c.hline(18, 21, 27, COPPER[2])
    c.px(22, 27, COPPER[0])

    c.px(17, 28, COPPER[0])
    c.hline(18, 20, 28, COPPER[1])
    c.px(21, 28, COPPER[0])

    c.hline(18, 20, 29, COPPER[0])

    # 3. Short copper neck seated on center of top shoulder (x=8..19, y=7..11)
    c.hline(11, 19, 12, COPPER[3])  # subtle neck shadow on right-front shoulder
    c.hline(10, 17, 11, COPPER[0])  # neck base seam

    c.px(9, 10, COPPER[0])
    c.hline(10, 12, 10, COPPER[4])
    c.hline(13, 15, 10, COPPER[3])
    c.hline(16, 17, 10, COPPER[1])
    c.px(18, 10, COPPER[0])

    c.px(8, 9, COPPER[0])
    c.hline(9, 12, 9, COPPER[4])
    c.hline(13, 16, 9, COPPER[3])
    c.hline(17, 18, 9, COPPER[2])
    c.px(19, 9, COPPER[0])

    # Rolled copper neck rim lip (y=7..8)
    c.px(8, 8, COPPER[0])
    c.hline(9, 14, 8, COPPER[5])
    c.hline(15, 17, 8, COPPER[4])
    c.px(18, 8, COPPER[2])
    c.px(19, 8, COPPER[0])
    c.px(8, 7, COPPER[0])
    c.px(19, 7, COPPER[0])

    # 4. Broad rammed cork bulging slightly over the short neck (x=8..19, y=1..7)
    # 3/4 Top plane of broad cork (y=1..4)
    c.hline(10, 17, 1, CORK[0])

    c.px(9, 2, CORK[0])
    c.hline(10, 14, 2, CORK[6])
    c.hline(15, 17, 2, CORK[5])
    c.px(18, 2, CORK[0])

    c.px(8, 3, CORK[0])
    c.hline(9, 13, 3, CORK[6])
    c.hline(14, 18, 3, CORK[5])
    c.px(19, 3, CORK[0])

    c.px(8, 4, CORK[0])
    c.px(9, 4, CORK[5])
    c.hline(10, 15, 4, CORK[6])
    c.hline(16, 18, 4, CORK[4])
    c.px(19, 4, CORK[0])
    # Cork top pores
    c.px(12, 3, CORK[4])
    c.px(16, 3, CORK[3])

    # Front compressed cylinder of broad cork (y=5..7)
    c.px(8, 5, CORK[0])
    c.hline(9, 11, 5, CORK[5])
    c.hline(12, 15, 5, CORK[4])
    c.hline(16, 17, 5, CORK[3])
    c.px(18, 5, CORK[2])
    c.px(19, 5, CORK[0])

    c.px(8, 6, CORK[0])
    c.hline(9, 11, 6, CORK[4])
    c.hline(12, 15, 6, CORK[3])
    c.hline(16, 17, 6, CORK[2])
    c.px(18, 6, CORK[1])
    c.px(19, 6, CORK[0])

    # Rammed tight base inside copper lip at y=7
    c.px(9, 7, CORK[0])
    c.hline(10, 12, 7, CORK[3])
    c.hline(13, 15, 7, CORK[2])
    c.hline(16, 17, 7, CORK[1])
    c.px(18, 7, CORK[0])

    # Porous cork speckles on front face
    c.px(11, 5, CORK[3])
    c.px(10, 6, CORK[2])
    c.px(14, 6, CORK[1])
    c.px(16, 5, CORK[2])

    # 5. One angular iron handle on the right side (x=21..29, y=9..23)
    # Upper horizontal bar & mounting plate (y=9..12)
    c.hline(21, 27, 9, IRON[0])
    c.px(20, 10, IRON[0])
    c.hline(21, 24, 10, IRON[5])
    c.hline(25, 27, 10, IRON[4])
    c.px(28, 10, IRON[0])

    c.px(21, 11, IRON[0])
    c.hline(22, 27, 11, IRON[3])
    c.px(22, 11, IRON[5])  # upper iron rivet
    c.px(28, 11, IRON[2])
    c.px(29, 11, IRON[0])

    c.hline(22, 26, 12, IRON[0])

    # Straight vertical outer grip bar (x=26..29, y=12..20) leaving crisp 2px hole x=24..25
    for y in range(12, 21):
        c.px(26, y, IRON[0])
        c.px(27, y, IRON[4] if y < 17 else IRON[3])
        c.px(28, y, IRON[2])
        c.px(29, y, IRON[0])

    # Lower angular return bar & riveted mounting tab (y=20..23)
    c.hline(22, 25, 20, IRON[0])

    c.px(21, 21, IRON[0])
    c.hline(22, 27, 21, IRON[3])
    c.px(22, 21, IRON[5])  # lower iron rivet
    c.px(28, 21, IRON[2])
    c.px(29, 21, IRON[0])

    c.px(21, 22, IRON[0])
    c.hline(22, 27, 22, IRON[1])
    c.px(28, 22, IRON[0])

    c.hline(22, 27, 23, IRON[0])

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarven-ladle-coal-sled", (48, 16), draw_ladle_coal_sled()),
        ("fa-dwarven-gear-rim-oval-mirror", (32, 48), draw_gear_rim_oval_mirror()),
        ("fa-dwarven-rammed-cork-jug", (32, 32), draw_rammed_cork_jug()),
    ]

    for sprite_id, expected_size, img in sprites:
        _ = math.hypot(*expected_size)
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()