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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in PAL.values() for c in cols
}


class Canvas:
    def __init__(self, w: int, h: int) -> None:
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.img.putpixel((x, y), col)

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.img.getpixel((x, y))
        return (0, 0, 0, 0)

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
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        if fill is not None:
            for y in range(y1, y2 + 1):
                for x in range(x1, x2 + 1):
                    self.px(x, y, fill)
        if outline is not None:
            self.hline(x1, x2, y1, outline)
            self.hline(x1, x2, y2, outline)
            self.vline(x1, y1, y2, outline)
            self.vline(x2, y1, y2, outline)

    def poly(
        self,
        pts: list[tuple[int, int]],
        fill: tuple[int, int, int, int] | None = None,
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.draw.polygon(pts, fill=fill, outline=outline)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected mode RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_tunnel_tortoise_lamp() -> Image.Image:
    """32x32: Squat granite mole statue on a cut square plinth, broad forepaws bracing an amber lantern beneath its pointed snout."""
    c = Canvas(32, 32)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    stone = PAL["stone"]
    conc = PAL["concrete"]
    steel = PAL["steel"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    cream = PAL["cream"]

    # 1. Grounded opaque contact shadow (shifted slightly down-right from top-left light)
    c.hline(4, 29, 30, pave[0])
    c.hline(5, 28, 30, ink[0])
    c.hline(2, 29, 29, pave[0])
    c.hline(3, 28, 29, ink[0])
    c.vline(29, 24, 29, pave[0])
    c.vline(30, 26, 28, pave[0])
    c.px(2, 28, pave[0])

    # 2. Cut square plinth (x=3..28, y=17..29): 3/4 top deck y=17..23, chiseled front face y=24..29
    c.rect(3, 17, 28, 23, fill=stone[4], outline=stone[0])
    c.rect(4, 18, 12, 22, fill=stone[5])
    c.rect(13, 18, 20, 22, fill=stone[4])
    c.rect(21, 18, 27, 22, fill=stone[3])
    # Top-left chiseled deck rim highlights
    c.hline(4, 17, 18, stone[6])
    c.hline(18, 25, 18, stone[5])
    c.vline(4, 18, 22, stone[6])
    # Front top bevel at y=23 separating top plane from vertical front face
    c.hline(4, 12, 23, stone[6])
    c.hline(13, 21, 23, stone[5])
    c.hline(22, 27, 23, stone[4])
    # Ashlar cut stone lines on plinth top plane
    c.vline(7, 18, 22, stone[3])
    c.vline(24, 18, 22, stone[2])
    # Ambient shadow under statue base & right cast shadow on plinth deck
    c.rect(7, 18, 25, 21, fill=stone[2])
    c.rect(22, 19, 26, 22, fill=stone[2])

    # Plinth front face (y=24..29)
    c.rect(3, 24, 28, 29, fill=stone[3], outline=stone[0])
    c.rect(4, 24, 14, 26, fill=stone[4])
    c.hline(4, 11, 24, stone[5])
    c.vline(4, 24, 28, stone[5])
    c.rect(16, 24, 22, 26, fill=stone[3])
    c.rect(23, 24, 26, 26, fill=stone[2])
    c.vline(27, 24, 28, stone[1])
    # Dressed block joint & lower base molding groove
    c.vline(15, 24, 26, stone[1])
    c.vline(16, 24, 25, stone[4])
    c.hline(4, 15, 27, stone[2])
    c.hline(16, 27, 27, stone[1])
    c.hline(4, 12, 28, stone[4])
    c.hline(13, 21, 28, stone[3])
    c.hline(22, 26, 28, stone[2])
    # Subtle stone pitting
    c.px(8, 25, stone[3])
    c.px(10, 26, stone[5])
    c.px(20, 25, stone[2])
    # Warm lantern bounce light on top front edge of plinth directly beneath lantern
    c.hline(13, 18, 23, cream[5])
    c.hline(12, 19, 22, cream[3])
    c.hline(14, 17, 24, cream[4])

    # 3. Squat granite mole statue dome & haunches (x=6..25, y=2..21)
    mole_spans = {
        2: (12, 19),
        3: (10, 21),
        4: (8, 23),
        5: (7, 24),
        6: (6, 25),
        7: (6, 25),
        8: (6, 25),
        9: (6, 25),
        10: (6, 25),
        11: (6, 25),
        12: (6, 25),
        13: (6, 25),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (7, 24),
        20: (7, 24),
    }
    for y, (x1, x2) in mole_spans.items():
        c.hline(x1, x2, y, conc[0])

    for y in range(3, 20):
        x1, x2 = mole_spans[y]
        for x in range(x1 + 1, x2):
            # 3/4 top-left spherical granite shading
            dx = (x - 13.0) / 8.5
            dy = (y - 7.5) / 8.5
            dist = math.hypot(dx, dy)
            if y <= 5 and x <= 18:
                col = conc[5]
            elif dist < 0.42:
                col = conc[5]
            elif dist < 0.78:
                col = conc[4]
            elif dist < 1.08:
                col = conc[3]
            elif dist < 1.35:
                col = conc[2]
            else:
                col = conc[1]
            if x >= x2 - 1 and y >= 7:
                col = conc[1]
            c.px(x, y, col)

    # Peak top-left granite specular highlights & mineral speckles on the broad hunched back
    for gx, gy in [(11, 3), (12, 3), (13, 3), (10, 4), (12, 4), (14, 4), (9, 5), (11, 5), (8, 7)]:
        c.px(gx, gy, conc[6])
    for sx, sy, sc in [
        (15, 4, conc[3]), (17, 4, conc[5]), (19, 5, conc[2]), (9, 6, conc[4]),
        (14, 5, conc[4]), (18, 6, conc[4]), (21, 7, conc[3]), (8, 9, conc[5]),
        (7, 11, conc[3]), (22, 9, conc[1]), (23, 11, conc[2]), (9, 13, conc[3]),
        (22, 13, conc[1]), (16, 3, conc[4]), (20, 6, conc[2]),
    ]:
        c.px(sx, sy, sc)

    # Carved shoulder-to-head crease & low granite ear ridges so head projects in 3/4 view
    c.hline(11, 15, 6, conc[3])
    c.hline(16, 20, 6, conc[2])
    c.px(10, 7, conc[5])
    c.px(10, 8, conc[3])
    c.px(21, 7, conc[3])
    c.px(21, 8, conc[1])

    # Carved mole brow & squinting stone eyes
    c.hline(11, 16, 7, conc[5])
    c.hline(17, 20, 7, conc[4])
    c.hline(11, 16, 8, conc[5])
    c.hline(17, 19, 8, conc[3])
    # Left squinting eye
    c.px(11, 9, conc[6])
    c.px(12, 9, conc[5])
    c.px(11, 10, conc[0])
    c.px(12, 10, conc[0])
    c.px(11, 11, conc[3])
    # Right squinting eye
    c.px(19, 9, conc[4])
    c.px(20, 9, conc[3])
    c.px(19, 10, conc[0])
    c.px(20, 10, conc[0])
    c.px(20, 11, conc[2])

    # Deep chest cavity under snout to frame the snout & lantern cleanly
    c.rect(11, 12, 20, 16, fill=conc[1])
    c.rect(12, 13, 19, 16, fill=conc[0])

    # Pointed granite snout jutting forward over the lantern (x=13..18, y=9..14)
    c.hline(13, 16, 9, conc[5])
    c.hline(17, 18, 9, conc[4])
    c.px(14, 9, conc[6])
    c.px(15, 9, conc[6])

    c.px(13, 10, conc[4])
    c.hline(14, 16, 10, conc[6])
    c.px(17, 10, conc[4])
    c.px(18, 10, conc[3])

    c.px(13, 11, conc[2])
    c.px(14, 11, conc[6])
    c.px(15, 11, conc[6])
    c.px(16, 11, conc[5])
    c.px(17, 11, conc[3])
    c.px(18, 11, conc[1])

    c.px(13, 12, conc[0])
    c.px(14, 12, conc[5])
    c.px(15, 12, conc[6])
    c.px(16, 12, conc[4])
    c.px(17, 12, conc[2])
    c.px(18, 12, conc[0])

    # Pointed nose tip & warm underside glow from lantern right beneath it
    c.px(14, 13, cream[4])
    c.px(15, 13, conc[6])
    c.px(16, 13, conc[4])
    c.px(17, 13, cream[3])
    c.px(15, 14, conc[0])
    c.px(16, 14, conc[0])

    # 4. Single amber lantern braced directly beneath pointed snout (x=12..19, y=15..22)
    # Iron lantern cap/hood
    c.hline(14, 17, 15, steel[2])
    c.px(14, 15, steel[4])
    c.px(15, 15, steel[5])
    c.hline(12, 19, 16, steel[0])
    c.px(13, 16, steel[4])
    c.px(14, 16, steel[5])
    c.px(15, 16, steel[4])
    c.px(16, 16, steel[3])
    c.px(17, 16, steel[2])
    c.px(18, 16, steel[1])

    # Glowing amber glass body (y=17..21, x=13..18, dark iron bars at x=12, 19)
    for ly in range(17, 22):
        c.px(12, ly, steel[0])
        c.px(19, ly, steel[0])
    c.rect(13, 17, 18, 21, fill=orange[3])
    c.vline(13, 17, 21, orange[2])
    c.vline(18, 17, 21, orange[2])
    c.px(13, 17, orange[1])
    c.px(18, 17, orange[1])
    c.rect(14, 17, 17, 21, fill=orange[4])
    c.rect(14, 18, 17, 20, fill=orange[5])
    c.px(15, 18, yellow[5])
    c.px(15, 19, yellow[5])
    c.px(16, 19, yellow[5])
    c.px(15, 20, yellow[4])
    c.px(16, 18, yellow[4])
    c.px(14, 19, yellow[4])

    # Iron lantern foot resting on plinth top
    c.hline(12, 19, 22, steel[0])
    c.px(13, 22, steel[3])
    c.px(14, 22, steel[4])
    c.px(15, 22, orange[3])
    c.px(16, 22, steel[3])
    c.px(17, 22, steel[2])
    c.px(18, 22, steel[1])

    # 5. Broad shovel-like granite forepaws bracing left & right sides of the lantern
    # Left forelimb & broad 3-clawed digging paw (x=6..12, y=13..22)
    c.rect(7, 14, 10, 21, fill=conc[4])
    c.vline(6, 14, 21, conc[0])
    c.hline(7, 11, 22, conc[0])
    c.px(6, 21, conc[0])
    c.hline(7, 10, 15, conc[5])
    c.hline(7, 11, 16, conc[5])
    c.px(8, 16, conc[6])
    c.px(7, 17, conc[5])
    c.vline(11, 14, 16, conc[1])
    # Three thick carved claws gripping left lantern edge (y=17, 19, 21) with warm amber bounce
    for cy in (17, 19, 21):
        c.px(9, cy, conc[4])
        c.px(10, cy, conc[5])
        c.px(11, cy, cream[4])
        c.px(12, cy, cream[5])
    for gy in (18, 20):
        c.px(9, gy, conc[2])
        c.px(10, gy, conc[1])
        c.px(11, gy, conc[0])
    c.px(7, 21, conc[2])
    c.px(8, 21, conc[3])

    # Right forelimb & broad 3-clawed digging paw (x=19..25, y=13..22)
    c.rect(21, 14, 24, 21, fill=conc[2])
    c.vline(25, 14, 21, conc[0])
    c.hline(20, 24, 22, conc[0])
    c.px(25, 21, conc[0])
    c.hline(21, 23, 15, conc[3])
    c.hline(20, 23, 16, conc[4])
    c.vline(24, 16, 21, conc[1])
    c.vline(20, 14, 16, conc[1])
    # Three thick carved claws gripping right lantern edge (y=17, 19, 21) catching warm glow
    for cy in (17, 19, 21):
        c.px(22, cy, conc[3])
        c.px(21, cy, conc[4])
        c.px(20, cy, cream[3])
        c.px(19, cy, cream[4])
    for gy in (18, 20):
        c.px(22, gy, conc[1])
        c.px(21, gy, conc[0])
        c.px(20, gy, conc[0])

    return c.img


def draw_giants_thimble_helmet() -> Image.Image:
    """48x32: Enormous iron helmet lying on its side with red crest against the ground and straw mattress pulled halfway out through the wide neck opening."""
    c = Canvas(48, 32)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    steel = PAL["steel"]
    kuro = PAL["kuro"]
    red = PAL["red"]
    straw = PAL["straw"]
    cha = PAL["cha"]

    # 1. Grounded opaque contact shadow beneath splayed crest, helmet bowl, and straw mattress
    for y, x1, x2 in [
        (25, 4, 32),
        (26, 3, 45),
        (27, 4, 46),
        (28, 7, 45),
        (29, 24, 44),
    ]:
        c.hline(x1, x2, y, pave[0])
    c.hline(5, 31, 25, ink[0])
    c.hline(5, 44, 26, ink[0])
    c.hline(9, 44, 27, ink[0])
    c.hline(25, 43, 28, ink[0])

    # 2. Red horsehair crest splayed flat against the ground on lower-left (x=2..22, y=15..27)
    crest_spans = {
        15: (4, 8),
        16: (3, 10),
        17: (2, 12),
        18: (2, 14),
        19: (2, 16),
        20: (3, 18),
        21: (2, 20),
        22: (3, 21),
        23: (4, 22),
        24: (5, 22),
        25: (6, 21),
        26: (8, 20),
    }
    for y, (x1, x2) in crest_spans.items():
        c.hline(x1, x2, y, red[0])
    for y in range(16, 26):
        x1, x2 = crest_spans[y]
        for x in range(x1 + 1, x2):
            # Top-facing splayed plume locks lit from top-left, ribbed with bristle striations
            stripe = (x + y * 2) % 5
            if y <= 20 and x <= 10:
                col = red[5] if stripe in (0, 1) else red[4]
            elif y <= 23:
                if stripe == 0:
                    col = red[4]
                elif stripe == 3:
                    col = red[2]
                else:
                    col = red[3]
            else:
                col = red[2] if stripe != 3 else red[1]
            c.px(x, y, col)

    # Scalloped tuft tips & hair grooves pressed onto the ground
    for gx, gy in [(3, 20), (5, 24), (9, 25), (12, 26), (17, 26)]:
        c.px(gx, gy, red[0])
    c.hline(14, 16, 27, red[0])
    c.px(15, 26, red[2])
    c.hline(18, 19, 27, red[0])
    for hx, hy in [(4, 16), (5, 17), (4, 18), (6, 18), (7, 19), (9, 20), (11, 21), (13, 22)]:
        c.px(hx, hy, red[5])
    # Cast compression shadow right under the iron helmet's crown ridge
    for cx, cy in [(7, 16), (8, 17), (9, 18), (10, 19), (12, 20), (14, 21), (16, 22), (18, 23), (20, 24)]:
        c.px(cx, cy, red[1])
        c.px(cx + 1, cy, red[0])

    # 3. Enormous iron helmet lying on its side (x=6..33, y=2..25)
    helm_spans = {
        2: (14, 23),
        3: (11, 27),
        4: (9, 29),
        5: (8, 31),
        6: (7, 32),
        7: (7, 32),
        8: (6, 33),
        9: (6, 33),
        10: (6, 33),
        11: (6, 33),
        12: (6, 33),
        13: (6, 33),
        14: (7, 33),
        15: (7, 33),
        16: (8, 33),
        17: (9, 32),
        18: (10, 32),
        19: (12, 32),
        20: (14, 31),
        21: (16, 31),
        22: (18, 30),
        23: (20, 29),
        24: (22, 28),
    }
    for y, (x1, x2) in helm_spans.items():
        c.hline(x1, x2, y, steel[0])

    for y in range(3, 24):
        x1, x2 = helm_spans[y]
        for x in range(x1 + 1, x2):
            # Broad upward-facing 3/4 top plane (y=3..13) curving into lower front flank (y=14..23)
            dx = (x - 14.0) / 10.0
            dy = (y - 7.0) / 7.5
            d = math.hypot(dx, dy)
            if d < 0.36:
                col = steel[6]
            elif d < 0.72:
                col = steel[5]
            elif y <= 13 and d < 1.18:
                col = steel[4]
            elif y <= 17:
                col = steel[3]
            elif y <= 20:
                col = steel[2]
            else:
                col = steel[1]
            c.px(x, y, col)

    # Riveted iron crest-holder track clamping the red crest along lower-left crown curve
    crest_rail = [
        (7, 14), (8, 15), (9, 16), (10, 17), (11, 18), (13, 19),
        (15, 20), (17, 21), (19, 22), (21, 23),
    ]
    for i, (rx, ry) in enumerate(crest_rail):
        c.px(rx, ry + 1, steel[0])
        c.px(rx, ry, kuro[3])
        c.px(rx + 1, ry, kuro[4] if i % 2 == 0 else kuro[2])
        if i % 3 == 1:
            c.px(rx + 1, ry - 1, steel[5])

    # Arched riveted reinforcing brow-band separating skull-cap dome from visor & cheek-plate
    for y in range(3, 22):
        bx = 18 - int(2.0 * math.sin((y - 3) / 18.0 * math.pi))
        c.px(bx - 1, y, steel[2] if y > 12 else steel[3])
        c.px(bx, y, steel[5] if y <= 12 else steel[3])
        c.px(bx + 1, y, steel[4] if y <= 10 else steel[2])
        if y in (5, 9, 13, 17, 20):
            c.px(bx, y, steel[6] if y <= 13 else steel[4])

    # Sideways visor eye-slit cutout at upper-front flank (x=19..25, y=4..9)
    c.poly([(19, 5), (24, 5), (25, 8), (19, 9)], fill=ink[0], outline=steel[0])
    c.hline(19, 24, 4, steel[5])
    c.hline(19, 24, 10, steel[5])
    c.px(20, 10, steel[6])
    c.px(21, 10, steel[6])

    # Iron cheek-guard plate below visor with 3 dark ventilation holes & battle scratch
    for vx, vy in [(20, 13), (22, 14), (20, 16)]:
        c.px(vx, vy, steel[0])
        c.px(vx + 1, vy + 1, steel[4])
    c.px(11, 9, steel[3])
    c.px(12, 10, steel[3])
    c.px(12, 9, steel[6])
    c.px(13, 10, steel[6])

    # 4. Wide flared neck opening (far rim & cavernous dark interior drawn BEFORE straw mattress)
    for y in range(6, 24):
        dy = (y - 15.0) / 9.0
        span = max(1, int(round(4.5 * math.sqrt(max(0.0, 1.0 - dy * dy)))))
        cx = 28
        c.hline(cx - span, cx + span, y, ink[0] if y <= 14 else kuro[1])
        # Far/right rolled steel neck flange
        rx = cx + span
        c.px(rx, y, steel[4] if y <= 12 else steel[2])
        c.px(rx + 1, y, steel[5] if y <= 10 else steel[3])
        c.px(rx + 2, y, steel[0])
    c.hline(25, 30, 5, steel[0])
    c.hline(26, 29, 6, steel[5])

    # 5. Straw mattress pulled halfway out through the wide neck opening (x=24..45, y=13..27)
    # Orthogonal 3/4 top-down mattress: wide top plane y=13..21, plump front/right thickness y=22..27
    c.rect(24, 13, 44, 27, fill=straw[3])
    c.hline(29, 43, 13, straw[0])
    c.hline(25, 44, 27, straw[0])
    c.vline(45, 14, 26, straw[0])
    c.px(44, 13, straw[0])
    c.px(44, 27, straw[0])

    # Top plane of mattress (y=14..21): shaded inside helmet mouth, sunlit golden straw outside
    for y in range(14, 22):
        for x in range(24, 44):
            if x <= 25:
                col = straw[0]
            elif x <= 27:
                col = straw[1]
            elif x <= 29 or y == 14:
                col = straw[2]
            else:
                fiber = (x * 3 + y * 5) % 7
                if fiber in (0, 1) and y <= 19 and x <= 41:
                    col = straw[5]
                elif fiber == 3:
                    col = straw[2]
                else:
                    col = straw[4]
            c.px(x, y, col)

    # Rounded front-top bolster highlight along y=21
    c.hline(29, 42, 21, straw[5])
    c.hline(27, 28, 21, straw[3])

    # Plump front face (y=22..26) & shaded right end face (x=43..44)
    for x in range(25, 43):
        c.px(x, 22, straw[3] if x >= 28 else straw[2])
        c.px(x, 23, straw[3] if (x % 3 != 0 and x >= 28) else straw[2])
        c.px(x, 24, straw[2] if x >= 27 else straw[1])
        c.px(x, 25, straw[2] if (x % 4 == 1 and x >= 29) else straw[1])
        c.px(x, 26, straw[1])
    c.vline(43, 14, 26, straw[2])
    c.vline(44, 14, 26, straw[1])

    # Two rustic twine/strap bindings cinching the straw mattress (x=32 and x=39)
    for sx in (32, 39):
        c.px(sx, 13, cha[1])
        for y in range(14, 22):
            c.px(sx, y, cha[5] if y <= 19 else cha[4])
            c.px(sx - 1, y, straw[2])
            if sx + 1 < 43:
                c.px(sx + 1, y, straw[5] if y <= 20 else straw[4])
        for y in range(22, 27):
            c.px(sx, y, cha[3] if y <= 24 else cha[2])
            c.px(sx - 1, y, straw[1])
        c.px(sx, 27, cha[1])

    # Loose golden wisps of straw poking out around the mattress edges
    for wx, wy, wc in [
        (45, 16, straw[3]), (46, 16, straw[4]), (45, 19, straw[4]), (46, 20, straw[2]),
        (45, 24, straw[2]), (30, 28, straw[3]), (35, 28, straw[4]), (36, 28, straw[2]),
        (41, 28, straw[3]),
    ]:
        c.px(wx, wy, wc)

    # 6. Near/left rolled steel neck flange drawn OVER inner edge of mattress for crisp 3D occlusion
    for y in range(6, 25):
        dy = (y - 15.0) / 9.5
        nx = 26 - int(round(3.5 * math.sqrt(max(0.0, 1.0 - dy * dy))))
        c.px(nx - 1, y, steel[3] if y > 15 else steel[4])
        c.px(nx, y, steel[6] if y <= 13 else steel[5] if y <= 18 else steel[3])
        c.px(nx + 1, y, steel[0])
    c.px(25, 24, steel[2])
    c.px(26, 25, steel[0])
    c.px(27, 25, steel[0])

    return c.img


def draw_mine_ration_locker() -> Image.Image:
    """32x48: Three wedge-front iron bins tipping outward from a narrow oak cupboard, round loaf in open upper bin, thick bar handles across lower two."""
    c = Canvas(32, 48)
    ink = PAL["ink"]
    pave = PAL["pavement"]
    asph = PAL["asphalt"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    fwood = PAL["floorwood"]
    cream = PAL["cream"]
    steel = PAL["steel"]

    # 1. Grounded opaque contact shadow beneath narrow oak cupboard feet & base
    c.rect(3, 44, 29, 46, fill=pave[0])
    c.px(3, 46, (0, 0, 0, 0))
    c.px(29, 44, (0, 0, 0, 0))
    c.rect(5, 44, 27, 45, fill=ink[0])
    c.hline(5, 28, 46, asph[0])

    # 2. Narrow oak cupboard 3/4 top plane (x=3..28, y=2..13: 12px deep horizontal oak lid)
    c.rect(3, 2, 28, 13, fill=wood[4], outline=wood[0])
    c.rect(4, 3, 13, 11, fill=wood[5])
    c.rect(14, 3, 21, 11, fill=wood[4])
    c.rect(22, 3, 27, 11, fill=wood[3])
    # Top-left oak lid rim highlight
    c.hline(4, 19, 3, cedar[5])
    c.hline(20, 26, 3, wood[5])
    c.vline(4, 3, 11, cedar[5])
    # Plank seams & subtle oak grain on top plane
    c.hline(5, 20, 6, wood[3])
    c.hline(21, 27, 6, wood[2])
    c.hline(5, 16, 7, wood[6])
    c.hline(5, 20, 9, wood[3])
    c.hline(21, 27, 9, wood[2])
    c.hline(5, 14, 10, wood[6])
    for gx, gy, gc in [(9, 4, wood[6]), (10, 4, wood[6]), (17, 5, wood[3]), (13, 8, wood[5]), (23, 8, wood[2])]:
        c.px(gx, gy, gc)

    # Riveted iron corner brackets on oak top lid
    for bx, by, hi in [(4, 3, steel[5]), (25, 3, steel[4]), (4, 10, steel[5]), (25, 10, steel[4])]:
        c.rect(bx, by, bx + 2, by + 1, fill=steel[2])
        c.px(bx + 1, by, hi)

    # Overhanging front oak cornice bevel at y=12..13
    c.hline(4, 15, 12, cedar[5])
    c.hline(16, 23, 12, wood[6])
    c.hline(24, 27, 12, wood[4])
    c.hline(4, 16, 13, wood[3])
    c.hline(17, 27, 13, wood[2])

    # 3. Narrow oak cupboard vertical stiles, divider rails & sturdy block feet (x=4..27, y=14..45)
    c.rect(4, 14, 27, 43, fill=wood[1], outline=wood[0])
    # Left lit oak frame post
    c.vline(4, 14, 45, wood[0])
    c.vline(5, 14, 28, wood[6])
    c.vline(5, 29, 44, wood[5])
    c.vline(6, 14, 43, wood[4])
    # Right shaded oak frame post
    c.vline(25, 14, 43, wood[2])
    c.vline(26, 14, 30, wood[3])
    c.vline(26, 31, 44, wood[2])
    c.vline(27, 14, 45, wood[0])
    # Under-cornice shadow & horizontal oak cross-rails between the three bins
    c.hline(5, 26, 14, wood[1])
    c.hline(6, 16, 24, wood[4])
    c.hline(17, 25, 24, wood[2])
    c.hline(6, 16, 33, wood[4])
    c.hline(17, 25, 33, wood[2])
    # Bottom oak apron & left/right block feet
    c.hline(5, 16, 42, wood[4])
    c.hline(17, 26, 42, wood[2])
    c.hline(9, 22, 43, wood[0])
    # Left foot (x=4..8, y=43..45)
    c.rect(4, 43, 8, 45, fill=wood[4], outline=wood[0])
    c.vline(5, 43, 44, wood[5])
    c.vline(7, 43, 44, wood[3])
    # Right foot (x=23..27, y=43..45)
    c.rect(23, 43, 27, 45, fill=wood[2], outline=wood[0])
    c.vline(24, 43, 44, wood[3])

    # 4. UPPER WEDGE-FRONT IRON BIN — tipped open outward with round loaf visible inside (y=15..23)
    # Dark recessed hopper opening
    c.rect(7, 15, 24, 19, fill=ink[0])
    # Triangular iron side gussets angling outward beyond the oak frame
    c.poly([(7, 15), (5, 19), (8, 19)], fill=steel[3], outline=steel[0])
    c.px(6, 18, steel[4])
    c.poly([(24, 15), (26, 19), (23, 19)], fill=steel[2], outline=steel[0])

    # Plump round crusty loaf nestled inside the open upper bin (x=10..21, y=14..19)
    loaf_spans = {
        14: (13, 18),
        15: (11, 20),
        16: (10, 21),
        17: (10, 21),
        18: (10, 21),
    }
    for ly, (lx1, lx2) in loaf_spans.items():
        c.hline(lx1, lx2, ly, fwood[0])
    for ly in range(15, 19):
        lx1, lx2 = loaf_spans[ly]
        for lx in range(lx1 + 1, lx2):
            if lx <= 14 and ly <= 16:
                col = fwood[5]
            elif lx <= 17 and ly <= 17:
                col = fwood[4]
            elif lx <= 19:
                col = fwood[3]
            else:
                col = fwood[2]
            c.px(lx, ly, col)
    # Pale flour-dusted baker's score slash across the golden boule dome
    for sx, sy, sc in [
        (13, 15, cream[5]), (14, 15, cream[4]), (14, 16, cream[5]),
        (15, 16, cream[5]), (16, 16, cream[4]), (16, 17, cream[4]), (17, 17, cream[3]),
    ]:
        c.px(sx, sy, sc)

    # Tipped-outward iron wedge front plate of upper bin (x=5..26 tapering inward to bottom hinge y=23)
    c.hline(5, 26, 19, steel[0])
    c.hline(6, 17, 19, steel[6])
    c.hline(18, 25, 19, steel[4])

    c.hline(5, 26, 20, steel[0])
    c.hline(6, 16, 20, steel[4])
    c.hline(17, 25, 20, steel[3])
    c.px(7, 20, steel[5])
    c.px(24, 20, steel[4])

    c.hline(6, 25, 21, steel[0])
    c.hline(7, 15, 21, steel[3])
    c.hline(16, 24, 21, steel[2])

    c.hline(6, 25, 22, steel[0])
    c.hline(7, 15, 22, steel[2])
    c.hline(16, 24, 22, steel[1])

    c.hline(6, 25, 23, steel[0])

    # 5. LOWER TWO WEDGE-FRONT IRON BINS — tipping outward with thick bar handles (y=25..32 & y=34..41)
    for idx, y0 in enumerate((25, 34)):
        top_hi = steel[6] if idx == 0 else steel[5]
        hood_l = steel[5] if idx == 0 else steel[4]
        hood_r = steel[4] if idx == 0 else steel[3]

        # Sloped outward-projecting iron wedge top hood (y0..y0+1) widening to x=5..26
        c.hline(6, 25, y0, steel[0])
        c.hline(7, 17, y0, steel[4] if idx == 0 else steel[3])
        c.hline(18, 24, y0, steel[3] if idx == 0 else steel[2])

        c.hline(5, 26, y0 + 1, steel[0])
        c.hline(6, 17, y0 + 1, hood_l)
        c.hline(18, 25, y0 + 1, hood_r)

        # Crisp forward-jutting wedge knuckle highlight (y0+2)
        c.hline(5, 26, y0 + 2, steel[0])
        c.hline(6, 16, y0 + 2, top_hi)
        c.hline(17, 25, y0 + 2, steel[4])

        # Downward/inward-tapering wedge front face (y0+3..y0+6) & bottom hinge (y0+7)
        c.hline(5, 26, y0 + 3, steel[0])
        c.hline(6, 15, y0 + 3, steel[3])
        c.hline(16, 25, y0 + 3, steel[2])

        c.hline(5, 26, y0 + 4, steel[0])
        c.hline(6, 15, y0 + 4, steel[3] if idx == 0 else steel[2])
        c.hline(16, 25, y0 + 4, steel[2] if idx == 0 else steel[1])

        c.hline(6, 25, y0 + 5, steel[0])
        c.hline(7, 15, y0 + 5, steel[2])
        c.hline(16, 24, y0 + 5, steel[1])

        c.hline(6, 25, y0 + 6, steel[0])
        c.hline(7, 24, y0 + 6, steel[1])

        c.hline(6, 25, y0 + 7, steel[0])

        # Corner rivets on iron wedge plate
        c.px(7, y0 + 3, steel[4])
        c.px(24, y0 + 3, steel[3])

        # Thick horizontal iron bar handle (x=8..23, y=y0+3..y0+5) with brackets & drop shadow
        hy = y0 + 3
        c.px(8, hy, steel[0])
        c.px(8, hy + 1, steel[0])
        c.px(23, hy, steel[0])
        c.px(23, hy + 1, steel[0])
        # Chunky 2px-thick steel bar across bin front
        c.hline(9, 18, hy, steel[6])
        c.hline(19, 22, hy, steel[5])
        c.hline(9, 17, hy + 1, steel[4])
        c.hline(18, 22, hy + 1, steel[3])
        # Mounting bracket posts & dark cast shadow underneath bar
        c.px(9, hy + 1, steel[2])
        c.px(22, hy + 1, steel[2])
        c.hline(8, 23, hy + 2, steel[0])

    return c.img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-tunnel-tortoise-lamp", (32, 32), draw_tunnel_tortoise_lamp()),
        ("fa-giants-thimble-helmet", (48, 32), draw_giants_thimble_helmet()),
        ("fa-mine-ration-locker", (32, 48), draw_mine_ration_locker()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()