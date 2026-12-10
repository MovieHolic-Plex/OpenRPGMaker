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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [hex_to_rgba(c) for c in colors] for ramp, colors in PALETTE_HEX.items()
}

VALID_RGBS: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for colors in PAL.values() for c in colors
}


class SpriteCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        self.draw = ImageDraw.Draw(self.img)
        self.px = self.img.load()

    def put(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px[x, y] = color

    def hline(self, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= y < self.h:
            for x in range(max(0, x0), min(self.w - 1, x1) + 1):
                self.px[x, y] = color

    def vline(self, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w:
            for y in range(max(0, y0), min(self.h - 1, y1) + 1):
                self.px[x, y] = color

    def rect(
        self,
        x0: int,
        y0: int,
        x1: int,
        y1: int,
        fill: tuple[int, int, int, int],
        outline: tuple[int, int, int, int] | None = None,
    ) -> None:
        self.draw.rectangle([x0, y0, x1, y1], fill=fill, outline=outline)

    def render_mask(
        self,
        mask: set[tuple[int, int]],
        shade_fn,
        outline_color: tuple[int, int, int, int],
    ) -> None:
        for x, y in mask:
            if not (0 <= x < self.w and 0 <= y < self.h):
                continue
            is_edge = (
                (x - 1, y) not in mask
                or (x + 1, y) not in mask
                or (x, y - 1) not in mask
                or (x, y + 1) not in mask
            )
            if is_edge:
                self.px[x, y] = outline_color
            else:
                self.px[x, y] = shade_fn(x, y)

    def contact_shadow(self, cx: float, cy: float, rx: float, ry: float) -> None:
        pav = PAL["pavement"]
        for y in range(int(cy - ry - 1), int(cy + ry + 2)):
            for x in range(int(cx - rx - 1), int(cx + rx + 2)):
                dx = (x - cx) / rx
                dy = (y - cy) / ry
                d2 = dx * dx + dy * dy
                if d2 <= 0.52:
                    self.put(x, y, pav[0])
                elif d2 <= 1.0:
                    self.put(x, y, pav[1])


# ---------------------------------------------------------------------------
# Sprite 1: fa-petal-ballet-barre (48x32)
# ---------------------------------------------------------------------------
def draw_petal_ballet_barre() -> Image.Image:
    c = SpriteCanvas(48, 32)
    pink = PAL["pink"]
    fol = PAL["foliage"]
    yel = PAL["yellow"]

    supports = [12, 35]

    # 1. Soft opaque contact shadows under both flower-cup feet (biased slightly bottom-right)
    for cx in supports:
        c.contact_shadow(cx + 0.5, 27.6, 7.3, 2.5)

    # 2. Flower-cup feet: back petals and concave 3/4 cup bowl (y = 18..23)
    for cx in supports:
        # Back-top two petal lobes
        for dx in (-4, -3, -2, 2, 3, 4):
            c.put(cx + dx, 18, pink[0])
        for dx in range(-5, 6):
            if dx == 0:
                c.put(cx + dx, 19, pink[0])
            elif dx in (-5, -1, 1, 5):
                c.put(cx + dx, 19, pink[0])
            elif dx < 0:
                c.put(cx + dx, 19, pink[4])
            else:
                c.put(cx + dx, 19, pink[3])

        # Wide 3/4 open cup interior + side petals (y = 20..22)
        for y in (20, 21, 22):
            c.put(cx - 6, y, pink[0])
            c.put(cx + 6, y, pink[0])
            # Left side petal top plane (lit)
            c.put(cx - 5, y, pink[5] if y < 22 else pink[4])
            c.put(cx - 4, y, pink[4] if y < 22 else pink[3])
            # Concave inner cup throat where stem roots in
            c.put(cx - 3, y, pink[2] if y == 20 else pink[1])
            c.put(cx - 2, y, pink[1])
            c.put(cx - 1, y, pink[1])
            c.put(cx, y, pink[1])
            c.put(cx + 1, y, pink[1] if y > 20 else pink[2])
            c.put(cx + 2, y, pink[2])
            c.put(cx + 3, y, pink[2])
            # Right side petal top plane (shaded)
            c.put(cx + 4, y, pink[3])
            c.put(cx + 5, y, pink[3] if y == 20 else pink[2])

    # 3. Two stout green stems rooted inside the flower cups (y = 10..22)
    for idx, cx in enumerate(supports):
        for y in range(10, 23):
            c.put(cx - 2, y, fol[0])
            c.put(cx + 2, y, fol[0])
            if y >= 21:
                # Rooted base nestled inside cup shadow
                c.put(cx - 1, y, fol[4] if y == 21 else fol[3])
                c.put(cx, y, fol[3] if y == 21 else fol[2])
                c.put(cx + 1, y, fol[1])
            elif y <= 11:
                # Shaded just beneath the golden twig
                c.put(cx - 1, y, fol[4])
                c.put(cx, y, fol[3])
                c.put(cx + 1, y, fol[1])
            else:
                c.put(cx - 1, y, fol[6] if y in (13, 14, 15) else fol[5])
                c.put(cx, y, fol[4])
                c.put(cx + 1, y, fol[2])

        # Small stout botanical bract/node on each stem
        if idx == 0:
            c.put(cx - 3, 15, fol[0])
            c.put(cx - 3, 16, fol[5])
            c.put(cx - 2, 16, fol[5])
            c.put(cx - 3, 17, fol[0])
        else:
            c.put(cx + 3, 15, fol[0])
            c.put(cx + 3, 16, fol[3])
            c.put(cx + 2, 16, fol[2])
            c.put(cx + 3, 17, fol[0])

    # 4. Flower-cup feet: plump scalloped front petals wrapping in front of stem roots (y = 23..28)
    for cx in supports:
        # y = 23: bright top rim of the three scalloped front petals
        row23 = {
            -6: pink[0], -5: pink[5], -4: pink[5], -3: pink[4],
            -2: pink[2], -1: pink[5],  0: pink[5],  1: pink[4],
             2: pink[2],  3: pink[4],  4: pink[3],  5: pink[3],  6: pink[0],
        }
        for dx, col in row23.items():
            c.put(cx + dx, 23, col)

        # y = 24..26: curved front petal walls with vertical petal creases at dx = -2, +2
        row24 = {
            -6: pink[0], -5: pink[4], -4: pink[5], -3: pink[4],
            -2: pink[2], -1: pink[4],  0: pink[4],  1: pink[3],
             2: pink[1],  3: pink[3],  4: pink[3],  5: pink[2],  6: pink[0],
        }
        row25 = {
            -6: pink[0], -5: pink[3], -4: pink[4], -3: pink[3],
            -2: pink[1], -1: pink[4],  0: pink[3],  1: pink[3],
             2: pink[1],  3: pink[3],  4: pink[2],  5: pink[1],  6: pink[0],
        }
        row26 = {
            -6: pink[0], -5: pink[2], -4: pink[3], -3: pink[2],
            -2: pink[0], -1: pink[3],  0: pink[3],  1: pink[2],
             2: pink[0],  3: pink[2],  4: pink[1],  5: pink[1],  6: pink[0],
        }
        for y, rmap in ((24, row24), (25, row25), (26, row26)):
            for dx, col in rmap.items():
                c.put(cx + dx, y, col)

        # y = 27..28: scalloped lower petal outlines
        for dx in (-5, -4, -3, 3, 4, 5):
            c.put(cx + dx, 27, pink[0])
        c.put(cx - 2, 27, pink[0])
        c.put(cx - 1, 27, pink[2])
        c.put(cx, 27, pink[2])
        c.put(cx + 1, 27, pink[1])
        c.put(cx + 2, 27, pink[0])
        for dx in (-1, 0, 1):
            c.put(cx + dx, 28, pink[0])

    # 5. Smooth golden twig spanning both stems (x = 7..40, y = 5..10)
    c.hline(7, 40, 5, yel[0])
    c.hline(7, 40, 10, yel[0])
    for x in range(7, 41):
        # Subtle natural woody twig node rings at x=20 and x=29
        is_node = x in (20, 29)
        # Top plane (y = 6..7)
        if is_node:
            c.put(x, 6, yel[3])
            c.put(x, 7, yel[4])
        else:
            c.put(x, 6, yel[5] if 9 <= x <= 34 else yel[4])
            c.put(x, 7, yel[5] if x < 37 else yel[4])
        # Front/lower cylinder face (y = 8..9)
        c.put(x, 8, yel[2] if is_node else (yel[4] if 14 <= x <= 26 else yel[3]))
        near_clasp = any(abs(x - cx) <= 2 for cx in supports)
        c.put(x, 9, yel[1] if (near_clasp or x >= 38 or is_node) else yel[2])

    # 6. Green stem leaf-clasps cradling the golden twig from below (leaves top plane continuous)
    for cx in supports:
        c.hline(cx - 3, cx + 3, 10, fol[0])
        c.put(cx - 3, 9, fol[0])
        c.put(cx + 3, 9, fol[0])
        # Pointed left & right clasp leaves hugging front of twig
        c.put(cx - 2, 8, fol[5])
        c.put(cx - 2, 9, fol[5])
        c.put(cx - 1, 9, fol[4])
        c.put(cx, 9, fol[3])
        c.put(cx + 1, 9, fol[2])
        c.put(cx + 2, 8, fol[3])
        c.put(cx + 2, 9, fol[2])
        # Smooth bridge into stem below
        c.put(cx - 2, 10, fol[0])
        c.put(cx - 1, 10, fol[5])
        c.put(cx, 10, fol[4])
        c.put(cx + 1, 10, fol[2])
        c.put(cx + 2, 10, fol[0])

    # 7. Closed pink flower buds + green calyx caps at each end
    # Left bud (x = 1..8, y = 4..11)
    left_bud = {
        4:  [(3, pink[0]), (4, pink[0]), (5, pink[0]), (6, fol[0]), (7, fol[0])],
        5:  [(2, pink[0]), (3, pink[4]), (4, pink[5]), (5, pink[5]), (6, fol[5]), (7, fol[5]), (8, fol[0])],
        6:  [(1, pink[0]), (2, pink[5]), (3, pink[5]), (4, pink[4]), (5, fol[5]), (6, fol[4]), (7, fol[4])],
        7:  [(1, pink[0]), (2, pink[4]), (3, pink[3]), (4, pink[2]), (5, pink[4]), (6, fol[4]), (7, fol[3])],
        8:  [(1, pink[0]), (2, pink[3]), (3, pink[2]), (4, pink[3]), (5, fol[3]), (6, fol[3]), (7, fol[2])],
        9:  [(2, pink[0]), (3, pink[2]), (4, pink[2]), (5, pink[1]), (6, fol[2]), (7, fol[1]), (8, fol[0])],
        10: [(3, pink[0]), (4, pink[1]), (5, pink[0]), (6, fol[0]), (7, fol[0])],
        11: [(4, pink[0])],
    }
    for y, cols in left_bud.items():
        for x, col in cols:
            c.put(x, y, col)

    # Right bud (x = 39..46, y = 4..11) - shaded with top-left light
    right_bud = {
        4:  [(40, fol[0]), (41, fol[0]), (42, pink[0]), (43, pink[0]), (44, pink[0])],
        5:  [(39, fol[0]), (40, fol[5]), (41, fol[4]), (42, pink[5]), (43, pink[5]), (44, pink[4]), (45, pink[0])],
        6:  [(40, fol[4]), (41, fol[4]), (42, fol[3]), (43, pink[4]), (44, pink[4]), (45, pink[3]), (46, pink[0])],
        7:  [(40, fol[3]), (41, fol[3]), (42, pink[3]), (43, pink[2]), (44, pink[3]), (45, pink[3]), (46, pink[0])],
        8:  [(40, fol[2]), (41, fol[2]), (42, fol[1]), (43, pink[3]), (44, pink[2]), (45, pink[2]), (46, pink[0])],
        9:  [(39, fol[0]), (40, fol[1]), (41, fol[1]), (42, pink[2]), (43, pink[2]), (44, pink[1]), (45, pink[0])],
        10: [(40, fol[0]), (41, fol[0]), (42, pink[0]), (43, pink[1]), (44, pink[0])],
        11: [(43, pink[0])],
    }
    for y, cols in right_bud.items():
        for x, col in cols:
            c.put(x, y, col)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-walnut-cashbox (32x32)
# ---------------------------------------------------------------------------
def draw_walnut_cashbox() -> Image.Image:
    c = SpriteCanvas(32, 32)
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    yel = PAL["yellow"]

    # 1. Soft opaque contact shadow on ground
    c.contact_shadow(16.0, 28.0, 12.2, 2.3)

    # 2. Hints of rear stubby feet for 3/4 depth
    for fx, is_left in ((3, True), (26, False)):
        c.rect(fx, 23, fx + 2, 25, fill=wood[3] if is_left else wood[1], outline=wood[0])

    # 3. Upright hinged walnut shell lid (x = 3..28, y = 2..12)
    lid_spans = {
        2: (8, 23),
        3: (5, 26),
        4: (4, 27),
        5: (3, 28),
        6: (3, 28),
        7: (3, 28),
        8: (3, 28),
        9: (3, 28),
        10: (3, 28),
        11: (4, 27),
        12: (5, 26),
    }
    lid_mask = {
        (x, y)
        for y, (x0, x1) in lid_spans.items()
        for x in range(x0, x1 + 1)
    }

    def lid_shader(x: int, y: int) -> tuple[int, int, int, int]:
        x0, x1 = lid_spans[y]
        # Outer upper arch bevel of walnut lid catching top-left light
        if y == 3 and (x <= 7 or x >= 24):
            return wood[5] if x < 16 else wood[3]
        if y == 3:
            return cedar[5] if x < 16 else cedar[4]
        # Pale inner walnut shell rim
        if x == x0 + 1:
            return cedar[5]
        if x == x1 - 1:
            return cedar[3]
        if y == 11:
            return cedar[4] if x < 16 else cedar[3]
        # Central vertical walnut septum/heart divider (x = 15..16)
        if x == 15 or (y in (7, 8) and x == 14):
            return cedar[4]
        if x == 16 or (y in (7, 8) and x == 17):
            return wood[2]
        # Two concave inner walnut shell chambers (shaded under top-left rim & septum)
        if x < 15:
            if y <= 5 or x <= 7:
                return wood[1] if (y == 4 and x <= 8) else wood[2]
            return wood[4] if (x >= 11 and y >= 8) else wood[3]
        else:
            if y <= 5 or x <= 18:
                return wood[1] if (y == 4 or x == 17) else wood[2]
            return wood[4] if (x >= 22 and y >= 7) else wood[3]

    c.render_mask(lid_mask, lid_shader, wood[0])
    # Top-left outer highlight along upright shell crest
    for x in range(9, 15):
        c.put(x, 2, wood[0])
        c.put(x, 3, wood[6] if x < 13 else wood[5])
    for x in range(9, 23):
        c.put(x, 4, cedar[5] if x < 16 else cedar[4])
    # Subtle walnut inner shell vein details inside upright lid
    for px_x, px_y, col in (
        (9, 7, wood[2]), (10, 8, wood[2]), (11, 6, wood[4]),
        (21, 7, wood[2]), (22, 8, wood[2]), (23, 6, wood[4]),
    ):
        c.put(px_x, px_y, col)

    # Small upper brass latch catch at top center of upright lid (x = 14..17, y = 1..3)
    c.hline(14, 17, 1, yel[0])
    c.put(14, 2, yel[0])
    c.put(15, 2, yel[5])
    c.put(16, 2, yel[3])
    c.put(17, 2, yel[0])
    c.put(15, 3, yel[4])
    c.put(16, 3, yel[2])

    # 4. Bottom walnut half exterior hull (x = 2..29, y = 13..27)
    hull_spans = {
        13: (4, 27),
        14: (3, 28),
        15: (3, 28),
        16: (2, 29),
        17: (2, 29),
        18: (2, 29),
        19: (3, 28),
        20: (3, 28),
        21: (3, 28),
        22: (3, 28),
        23: (4, 27),
        24: (5, 26),
        25: (6, 25),
        26: (8, 23),
        27: (11, 20),
    }
    hull_mask = {
        (x, y)
        for y, (x0, x1) in hull_spans.items()
        for x in range(x0, x1 + 1)
    }

    def hull_shader(x: int, y: int) -> tuple[int, int, int, int]:
        # Lit from top-left, shaded toward right and bottom curve
        nx = (x - 15.5) / 13.5
        ny = (y - 19.0) / 8.0
        light = -0.65 * nx - 0.50 * ny
        if light > 0.32:
            return wood[5]
        if light > 0.08:
            return wood[4]
        if light > -0.18:
            return wood[3]
        if light > -0.42:
            return wood[2]
        return wood[1]

    c.render_mask(hull_mask, hull_shader, wood[0])

    # Sculpted walnut shell ridges & pits on the front face (y = 20..25)
    walnut_ridges = [
        # Left lit shell wrinkles
        (5, 21, wood[6]), (6, 21, wood[6]), (7, 22, wood[5]),
        (6, 22, wood[2]), (7, 23, wood[2]), (8, 23, wood[5]),
        (9, 21, wood[6]), (10, 22, wood[5]), (11, 22, wood[2]),
        (9, 24, wood[3]), (10, 24, wood[5]), (11, 25, wood[2]),
        (3, 17, wood[6]), (4, 18, wood[5]),
        # Right shaded shell wrinkles
        (20, 22, wood[1]), (21, 22, wood[4]), (22, 21, wood[4]),
        (23, 22, wood[1]), (24, 22, wood[3]), (25, 21, wood[1]),
        (19, 24, wood[1]), (20, 24, wood[3]), (22, 24, wood[1]),
        (27, 17, wood[3]), (28, 17, wood[1]),
    ]
    for wx, wy, wcol in walnut_ridges:
        c.put(wx, wy, wcol)

    # 5. Front stubby carved wooden feet (y = 26..29)
    # Left front foot (x = 5..8)
    c.vline(5, 26, 28, wood[0])
    c.vline(8, 26, 28, wood[0])
    c.hline(5, 8, 29, wood[0])
    c.put(6, 26, wood[5])
    c.put(6, 27, wood[5])
    c.put(6, 28, wood[4])
    c.put(7, 26, wood[3])
    c.put(7, 27, wood[3])
    c.put(7, 28, wood[2])

    # Right front foot (x = 23..26)
    c.vline(23, 26, 28, wood[0])
    c.vline(26, 26, 28, wood[0])
    c.hline(23, 26, 29, wood[0])
    c.put(24, 26, wood[3])
    c.put(24, 27, wood[3])
    c.put(24, 28, wood[2])
    c.put(25, 26, wood[2])
    c.put(25, 27, wood[1])
    c.put(25, 28, wood[1])

    # 6. Top plane: wooden cash tray with three shallow wooden compartments (x = 4..27, y = 12..20)
    c.hline(5, 26, 12, cedar[0])
    c.hline(5, 26, 20, cedar[0])
    c.vline(4, 13, 19, cedar[0])
    c.vline(27, 13, 19, cedar[0])

    # Flat top wooden tray rim
    for x in range(5, 27):
        c.put(x, 13, cedar[5] if x < 17 else cedar[4])
        c.put(x, 19, cedar[6] if x < 15 else (cedar[5] if x < 23 else cedar[4]))
    for y in range(14, 19):
        c.put(5, y, cedar[6] if y > 15 else cedar[5])
        c.put(26, y, cedar[4] if y > 15 else cedar[3])

    # Three shallow wooden compartments: x = 6..11, 13..18, 20..25 (y = 14..18)
    for cx0 in (6, 13, 20):
        for dy, y in enumerate(range(14, 19)):
            for dx, x in enumerate(range(cx0, cx0 + 6)):
                if dy == 0:
                    # Back inner wall cast shadow
                    c.put(x, y, cedar[0] if dx == 0 else cedar[1])
                elif dx == 0:
                    # Left inner wall cast shadow
                    c.put(x, y, cedar[2] if dy < 4 else cedar[3])
                else:
                    # Shallow wooden floor warming toward bottom-right
                    if dy == 1 and dx == 1:
                        c.put(x, y, cedar[2])
                    elif dy + dx >= 7:
                        c.put(x, y, cedar[5] if (dy == 4 and dx >= 4) else cedar[4])
                    elif dy >= 2 and dx >= 2:
                        c.put(x, y, cedar[4])
                    else:
                        c.put(x, y, cedar[3])

    # Two shallow wooden compartment dividers at x = 12 and x = 19
    for y in range(14, 19):
        c.put(12, y, cedar[6] if y >= 16 else cedar[5])
        c.put(19, y, cedar[5] if y >= 16 else cedar[4])

    # 7. Two brass hinges joining upright shell lid and compartment tray
    for hx, lit in ((8, True), (22, False)):
        c.put(hx, 11, yel[0])
        c.put(hx + 1, 11, yel[0])
        c.put(hx, 12, yel[5] if lit else yel[4])
        c.put(hx + 1, 12, yel[3] if lit else yel[2])
        c.put(hx, 13, yel[0])
        c.put(hx + 1, 13, yel[0])

    # 8. Brass front clasp centered on front edge (x = 13..18, y = 19..24)
    clasp_pixels = {
        19: [(14, yel[0]), (15, yel[5]), (16, yel[4]), (17, yel[0])],
        20: [(13, yel[0]), (14, yel[5]), (15, yel[4]), (16, yel[4]), (17, yel[3]), (18, yel[0])],
        21: [(13, yel[0]), (14, yel[4]), (15, yel[0]), (16, yel[0]), (17, yel[2]), (18, yel[0])],
        22: [(13, yel[0]), (14, yel[3]), (15, yel[1]), (16, yel[3]), (17, yel[2]), (18, yel[0])],
        23: [(14, yel[0]), (15, yel[3]), (16, yel[2]), (17, yel[0])],
        24: [(15, yel[0]), (16, yel[0])],
    }
    for y, cols in clasp_pixels.items():
        for x, col in cols:
            c.put(x, y, col)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-rosehip-kettle-stove (32x32)
# ---------------------------------------------------------------------------
def draw_rosehip_kettle_stove() -> Image.Image:
    c = SpriteCanvas(32, 32)
    red = PAL["red"]
    fol = PAL["foliage"]
    ora = PAL["orange"]
    yel = PAL["yellow"]
    ibu = PAL["ibushi"]

    # 1. Soft opaque contact shadow under the three sepals
    c.contact_shadow(14.8, 28.0, 11.5, 2.4)

    # 2. Short crooked flue emerging from back-right shoulder (x = 20..28, y = 1..9)
    flue_rows = {
        1:  [(22, ibu[0]), (23, ibu[0]), (24, ibu[0]), (25, ibu[0]), (26, ibu[0])],
        2:  [(21, ibu[0]), (22, ibu[6]), (23, ibu[0]), (24, ibu[0]), (25, ibu[1]), (26, ibu[4]), (27, ibu[0])],
        3:  [(21, ibu[0]), (22, ibu[6]), (23, ibu[5]), (24, ibu[5]), (25, ibu[4]), (26, ibu[2]), (27, ibu[0])],
        4:  [(22, ibu[0]), (23, ibu[5]), (24, ibu[4]), (25, ibu[3]), (26, ibu[2]), (27, ibu[0])],
        # Crooked elbow bend jogging right at y = 5..6, then back-left into stove at y = 7..9
        5:  [(22, ibu[0]), (23, ibu[6]), (24, ibu[5]), (25, ibu[4]), (26, ibu[3]), (27, ibu[1]), (28, ibu[0])],
        6:  [(21, ibu[0]), (22, ibu[5]), (23, ibu[4]), (24, ibu[3]), (25, ibu[2]), (26, ibu[1]), (27, ibu[0])],
        7:  [(20, ibu[0]), (21, ibu[5]), (22, ibu[4]), (23, ibu[3]), (24, ibu[2]), (25, ibu[1]), (26, ibu[0])],
        8:  [(20, ibu[0]), (21, ibu[4]), (22, ibu[3]), (23, ibu[2]), (24, ibu[1]), (25, ibu[0])],
        9:  [(20, ibu[0]), (21, ibu[3]), (22, ibu[2]), (23, ibu[1]), (24, ibu[0])],
    }
    for y, cols in flue_rows.items():
        for x, col in cols:
            c.put(x, y, col)

    # 3. Plump scarlet rosehip stove body (centered at cx = 14, x = 3..25, y = 8..25)
    body_spans = {
        8:  (8, 20),
        9:  (6, 22),
        10: (5, 23),
        11: (4, 24),
        12: (4, 24),
        13: (3, 25),
        14: (3, 25),
        15: (3, 25),
        16: (3, 25),
        17: (3, 25),
        18: (3, 25),
        19: (3, 25),
        20: (4, 24),
        21: (4, 24),
        22: (5, 23),
        23: (6, 22),
        24: (8, 20),
        25: (10, 18),
    }
    body_mask = {
        (x, y)
        for y, (x0, x1) in body_spans.items()
        for x in range(x0, x1 + 1)
    }

    def rosehip_shader(x: int, y: int) -> tuple[int, int, int, int]:
        # Cast shadow right under the leaf-green hob overhang
        if y == 13 and 9 <= x <= 19:
            return red[1] if x >= 15 else red[2]
        if y == 14 and 10 <= x <= 18:
            return red[2] if x >= 15 else red[3]

        # Glossy plump berry sphere lighting from top-left
        dx_hl = x - 8.2
        dy_hl = y - 14.2
        d_hl = math.hypot(dx_hl, dy_hl)
        if d_hl <= 2.2:
            return red[5]
        if d_hl <= 4.3:
            return red[4]

        nx = (x - 14.0) / 11.0
        ny = (y - 16.5) / 8.5
        light = -0.62 * nx - 0.52 * ny
        # Subtle reflected light along far-right contour
        if x == body_spans[y][1] - 1 and 14 <= y <= 19:
            return red[2]
        if light > 0.16:
            return red[4]
        if light > -0.16:
            return red[3]
        if light > -0.44:
            return red[2]
        return red[1]

    c.render_mask(body_mask, rosehip_shader, red[0])
    # Secondary small berry gloss catchlight on left cheek
    c.put(6, 17, red[5])
    c.put(6, 18, red[4])

    # Clean flue mounting collar on upper-right rosehip shoulder
    c.put(21, 9, ibu[0])
    c.put(22, 9, ibu[3])
    c.put(23, 9, ibu[2])
    c.put(24, 9, ibu[0])
    c.put(22, 10, ibu[0])
    c.put(23, 10, ibu[0])

    # 4. Leaf-green hob (3/4 scalloped leaf-crown cooking plate on top: x = 5..23, y = 6..13)
    hob_spans = {
        6:  (9, 19),
        7:  (7, 21),
        8:  (6, 22),
        9:  (5, 23),
        10: (5, 23),
        11: (6, 22),
        12: (7, 21),
        13: (9, 19),
    }
    hob_mask = {
        (x, y)
        for y, (x0, x1) in hob_spans.items()
        for x in range(x0, x1 + 1)
    }
    # Carve slight botanical leaf notches along front/back rim so it reads as a leaf rosette
    for notch in ((12, 6), (16, 6), (12, 13), (16, 13)):
        hob_mask.discard(notch)

    def hob_shader(x: int, y: int) -> tuple[int, int, int, int]:
        # Recessed oval kettle-burner ring (centered at 14, 9.5)
        rx = (x - 14.0) / 5.2
        ry = (y - 9.5) / 2.0
        r2 = rx * rx + ry * ry
        if 0.36 <= r2 <= 1.05:
            # Radial pot-rest grate ribs at N, S, E, W
            if x == 14 or y in (9, 10) and x in (9, 10, 18, 19):
                return fol[5] if (x <= 14 and y <= 9) else fol[4]
            return fol[1] if (x < 15 or y == 8) else fol[2]
        if r2 < 0.36:
            # Center burner disc
            return fol[5] if x <= 14 else fol[4]
        # Outer leaf-plate surface shaded top-left to bottom-right
        if x + y <= 21:
            return fol[6]
        if x + y <= 26:
            return fol[5]
        if x + y <= 30:
            return fol[4]
        return fol[3]

    c.render_mask(hob_mask, hob_shader, fol[0])

    # 5. Three green sepals acting as curved pointed legs
    # Left sepal leg (x = 2..9, y = 21..29)
    left_sepal = {
        21: [(6, fol[0]), (7, fol[0])],
        22: [(5, fol[0]), (6, fol[5]), (7, fol[5]), (8, fol[0])],
        23: [(4, fol[0]), (5, fol[6]), (6, fol[5]), (7, fol[4]), (8, fol[2]), (9, fol[0])],
        24: [(4, fol[0]), (5, fol[6]), (6, fol[5]), (7, fol[4]), (8, fol[2]), (9, fol[0])],
        25: [(3, fol[0]), (4, fol[5]), (5, fol[5]), (6, fol[4]), (7, fol[3]), (8, fol[0])],
        26: [(3, fol[0]), (4, fol[5]), (5, fol[4]), (6, fol[3]), (7, fol[0])],
        27: [(2, fol[0]), (3, fol[5]), (4, fol[4]), (5, fol[2]), (6, fol[0])],
        28: [(3, fol[0]), (4, fol[3]), (5, fol[0])],
        29: [(4, fol[0])],
    }
    for y, cols in left_sepal.items():
        for x, col in cols:
            c.put(x, y, col)

    # Right sepal leg (x = 19..26, y = 21..29)
    right_sepal = {
        21: [(21, fol[0]), (22, fol[0])],
        22: [(20, fol[0]), (21, fol[4]), (22, fol[3]), (23, fol[0])],
        23: [(19, fol[0]), (20, fol[4]), (21, fol[4]), (22, fol[3]), (23, fol[2]), (24, fol[0])],
        24: [(19, fol[0]), (20, fol[3]), (21, fol[4]), (22, fol[3]), (23, fol[1]), (24, fol[0])],
        25: [(20, fol[0]), (21, fol[3]), (22, fol[3]), (23, fol[2]), (24, fol[1]), (25, fol[0])],
        26: [(21, fol[0]), (22, fol[3]), (23, fol[2]), (24, fol[1]), (25, fol[0])],
        27: [(22, fol[0]), (23, fol[2]), (24, fol[2]), (25, fol[1]), (26, fol[0])],
        28: [(23, fol[0]), (24, fol[2]), (25, fol[0])],
        29: [(24, fol[0])],
    }
    for y, cols in right_sepal.items():
        for x, col in cols:
            c.put(x, y, col)

    # Front-center sepal leg (x = 11..17, y = 24..30)
    center_sepal = {
        24: [(12, fol[0]), (13, fol[5]), (14, fol[4]), (15, fol[3]), (16, fol[0])],
        25: [(11, fol[0]), (12, fol[5]), (13, fol[5]), (14, fol[6]), (15, fol[3]), (16, fol[2]), (17, fol[0])],
        26: [(11, fol[0]), (12, fol[5]), (13, fol[4]), (14, fol[5]), (15, fol[3]), (16, fol[2]), (17, fol[0])],
        27: [(12, fol[0]), (13, fol[4]), (14, fol[5]), (15, fol[2]), (16, fol[0])],
        28: [(12, fol[0]), (13, fol[4]), (14, fol[3]), (15, fol[1]), (16, fol[0])],
        29: [(13, fol[0]), (14, fol[3]), (15, fol[0])],
        30: [(14, fol[0])],
    }
    for y, cols in center_sepal.items():
        for x, col in cols:
            c.put(x, y, col)

    # 6. Amber opening in front (arched glowing hearth centered at cx = 14, y = 15..22)
    # Moulded rosehip lip & warm fire-lit bottom sill
    for x in range(11, 18):
        c.put(x, 15, ora[0])
    for y in range(16, 22):
        c.put(10, y, ora[0])
        c.put(18, y, ora[0])
        # Right outer lip catches internal amber glow in 3/4 perspective
        c.put(19, y, red[4] if 18 <= y <= 20 else red[3])
    c.put(11, 16, ora[0])
    c.put(17, 16, ora[0])
    for x in range(10, 19):
        c.put(x, 22, red[5] if 12 <= x <= 16 else red[4])

    # Glowing amber firebox interior (x = 11..17, y = 16..21)
    hearth_rows = {
        16: [(12, ora[1]), (13, ora[2]), (14, ora[3]), (15, ora[2]), (16, ora[1])],
        17: [(11, ora[1]), (12, ora[2]), (13, ora[3]), (14, ora[4]), (15, ora[4]), (16, ora[3]), (17, ora[2])],
        18: [(11, ora[2]), (12, ora[3]), (13, ora[4]), (14, ora[5]), (15, ora[5]), (16, ora[4]), (17, ora[3])],
        19: [(11, ora[2]), (12, ora[4]), (13, ora[5]), (14, yel[5]), (15, yel[5]), (16, ora[5]), (17, ora[4])],
        20: [(11, ora[3]), (12, ora[4]), (13, ora[5]), (14, yel[5]), (15, ora[5]), (16, ora[4]), (17, ora[3])],
        21: [(11, ora[2]), (12, ora[3]), (13, ora[4]), (14, ora[5]), (15, ora[4]), (16, ora[3]), (17, ora[2])],
    }
    for y, cols in hearth_rows.items():
        for x, col in cols:
            c.put(x, y, col)

    return c.img


def validate_sprite(
    img: Image.Image,
    expected_size: tuple[int, int],
    sprite_id: str,
) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    px = img.load()
    opaque_pixels = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y}); must be 0 or 255")
            if a == 255:
                opaque_pixels += 1
                if (r, g, b) not in VALID_RGBS:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) is not in locked palette"
                    )
    if opaque_pixels == 0:
        raise ValueError(f"{sprite_id}: sprite contains no opaque pixels")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(str(out_dir), exist_ok=True)

    sprites = [
        ("fa-petal-ballet-barre", (48, 32), draw_petal_ballet_barre()),
        ("fa-walnut-cashbox", (32, 32), draw_walnut_cashbox()),
        ("fa-rosehip-kettle-stove", (32, 32), draw_rosehip_kettle_stove()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()