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
    (rgba[0], rgba[1], rgba[2]) for ramp in PAL.values() for rgba in ramp
}

CLEAR = (0, 0, 0, 0)


class PixelCanvas:
    def __init__(self, width: int, height: int) -> None:
        self.w = width
        self.h = height
        self.img = Image.new("RGBA", (width, height), CLEAR)
        self.draw = ImageDraw.Draw(self.img)
        self.px_access = self.img.load()

    def px(self, x: int, y: int, color: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = color

    def get(self, x: int, y: int) -> tuple[int, int, int, int]:
        if 0 <= x < self.w and 0 <= y < self.h:
            return self.px_access[x, y]
        return CLEAR

    def hline(self, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        for x in range(x1, x2 + 1):
            self.px(x, y, color)

    def vline(self, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            self.px(x, y, color)

    def rect(self, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
        if x1 > x2:
            x1, x2 = x2, x1
        if y1 > y2:
            y1, y2 = y2, y1
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                self.px(x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pix = img.load()
    opaque_count = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pix[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque_count += 1
                if (r, g, b) not in ALLOWED_RGB:
                    raise ValueError(
                        f"{sprite_id}: color #{r:02x}{g:02x}{b:02x} at ({x}, {y}) not in palette"
                    )
    if opaque_count == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


# ---------------------------------------------------------------------------
# Sprite 1: fa-snowshoe-back-settle (48x32)
# ---------------------------------------------------------------------------
def _draw_snowshoe_oval(c: PixelCanvas, x0: int, y0: int, is_right: bool) -> None:
    wood = PAL["wood"]
    cha = PAL["cha"]
    red = PAL["red"]

    # Tall 14x17 oval snowshoe spans (dx in 0..13 for dy in 0..16)
    spans = [
        (5, 8),   # dy=0  (y=1)
        (3, 10),  # dy=1  (y=2)
        (2, 11),  # dy=2  (y=3)
        (1, 12),  # dy=3  (y=4)
        (0, 13),  # dy=4  (y=5)
        (0, 13),  # dy=5  (y=6)
        (0, 13),  # dy=6  (y=7)
        (0, 13),  # dy=7  (y=8)
        (0, 13),  # dy=8  (y=9)
        (0, 13),  # dy=9  (y=10)
        (0, 13),  # dy=10 (y=11)
        (0, 13),  # dy=11 (y=12)
        (1, 12),  # dy=12 (y=13)
        (2, 11),  # dy=13 (y=14)
        (3, 10),  # dy=14 (y=15)
        (3, 10),  # dy=15 (y=16)
        (4, 9),   # dy=16 (y=17)
    ]
    nrows = len(spans)

    def inside(dx: int, dy: int) -> bool:
        if 0 <= dy < nrows:
            lo, hi = spans[dy]
            return lo <= dx <= hi
        return False

    def is_outline(dx: int, dy: int) -> bool:
        if not inside(dx, dy):
            return False
        for nx, ny in ((dx - 1, dy), (dx + 1, dy), (dx, dy - 1), (dx, dy + 1)):
            if not inside(nx, ny):
                return True
        return False

    def is_rim(dx: int, dy: int) -> bool:
        if not inside(dx, dy) or is_outline(dx, dy):
            return False
        for ny in range(dy - 1, dy + 2):
            for nx in range(dx - 1, dx + 2):
                if is_outline(nx, ny):
                    return True
        return False

    light_bias = 1 if is_right else 0

    for dy in range(nrows):
        lo, hi = spans[dy]
        for dx in range(lo, hi + 1):
            px_x = x0 + dx
            px_y = y0 + dy
            if is_outline(dx, dy):
                c.px(px_x, px_y, wood[0])
            elif is_rim(dx, dy):
                # Bentwood oval frame shaded from top-left
                score = dx + dy + light_bias * 2
                if score <= 8:
                    col = wood[6]
                elif score <= 14:
                    col = wood[5]
                elif score <= 20:
                    col = wood[4]
                elif score <= 24:
                    col = wood[3]
                else:
                    col = wood[2]
                c.px(px_x, px_y, col)
            else:
                # Interior crossbars at dy=4 and dy=11
                if dy in (4, 11):
                    if dx in (lo + 2, hi - 2):
                        # Red rawhide binding wraps at crossbar joints
                        c.px(px_x, px_y, red[3] if dx < 7 else red[2])
                    else:
                        c.px(px_x, px_y, wood[5] if (dx < 8 and dy == 4) else wood[3])
                else:
                    # Broad 2px diagonal leather latticework
                    u = dx - 2
                    v = dy
                    slash = ((u + v) % 4) in (0, 1)
                    bslash = ((u - v + 16) % 4) in (0, 1)
                    if slash and bslash:
                        # Woven strap crossing with over-under relief
                        sub = ((u + v) % 2) + ((u - v + 16) % 2)
                        if sub == 0:
                            col = cha[7] if (not is_right and dy < 9) else cha[6]
                        elif sub == 1:
                            col = cha[5]
                        else:
                            col = cha[3]
                    elif slash:
                        col = cha[6] if ((u + v) % 4 == 0 and not is_right) else (
                            cha[5] if (u + v) % 4 == 0 else cha[3]
                        )
                    elif bslash:
                        col = cha[5] if (u - v + 16) % 4 == 1 else cha[4]
                    else:
                        # Crisp dark gap between broad leather straps
                        col = cha[0]
                    c.px(px_x, px_y, col)


def draw_snowshoe_back_settle() -> Image.Image:
    random.seed(101)
    c = PixelCanvas(48, 32)
    cedar = PAL["cedar"]
    red = PAL["red"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadow under the settle
    c.hline(5, 42, 30, pave[0])
    c.hline(4, 43, 29, pave[0])
    c.hline(6, 12, 29, ink[0])
    c.hline(35, 41, 29, ink[0])
    c.hline(13, 34, 28, pave[0])

    # 2. Recessed back legs peeking for 3/4 depth
    c.rect(8, 26, 10, 28, cedar[0])
    c.px(9, 27, cedar[1])
    c.rect(37, 26, 39, 28, cedar[0])
    c.px(38, 27, cedar[1])

    # 3. Pine backrest clamping rail & outer posts behind/flanking snowshoes
    c.rect(6, 10, 41, 15, cedar[0])
    c.hline(7, 40, 11, cedar[5])
    c.hline(7, 23, 12, cedar[4])
    c.hline(24, 40, 12, cedar[3])
    c.hline(7, 40, 13, cedar[2])
    c.hline(7, 40, 14, cedar[1])

    # Outer pine back stiles (left x=6..8, right x=39..41)
    c.rect(6, 8, 8, 15, cedar[0])
    c.px(7, 8, cedar[6])
    c.vline(7, 9, 14, cedar[5])
    c.rect(39, 8, 41, 15, cedar[0])
    c.px(40, 8, cedar[4])
    c.vline(40, 9, 14, cedar[3])

    # Center joiner block clamping between the two snowshoes (x=23..24)
    c.rect(22, 9, 25, 16, cedar[0])
    c.vline(23, 10, 14, cedar[4])
    c.vline(24, 10, 14, cedar[3])

    # 4. Two tall oval snowshoes forming the backrest (left x=9..22, right x=25..38)
    _draw_snowshoe_oval(c, 9, 1, is_right=False)
    _draw_snowshoe_oval(c, 25, 1, is_right=True)

    # 5. Low pine settle front apron (x=7..40, y=23..27) beneath seat
    c.rect(7, 23, 40, 26, cedar[0])
    c.hline(8, 39, 24, cedar[2])  # Cushion overhang shadow
    for x in range(8, 40):
        grain = cedar[5] if (x < 22 and x % 5 != 0) else (cedar[4] if x < 32 else cedar[3])
        c.px(x, 25, grain)
    # Rustic scalloped pine apron cutouts & corner brackets
    c.hline(8, 13, 26, cedar[3])
    c.hline(8, 12, 27, cedar[0])
    c.hline(22, 25, 26, cedar[3])
    c.hline(22, 25, 27, cedar[0])
    c.hline(34, 39, 26, cedar[2])
    c.hline(35, 39, 27, cedar[0])
    c.hline(14, 21, 26, cedar[0])
    c.hline(26, 33, 26, cedar[0])

    # 6. Continuous red wool seat (x=7..40, y=15..23)
    # Top plane (y=16..21, 6px deep 3/4 surface) + rolled front face (y=22..23)
    c.hline(7, 40, 15, red[0])
    c.hline(7, 40, 23, red[0])
    for y in range(16, 23):
        c.px(7, y, red[0])
        c.px(40, y, red[0])

    for y in range(16, 21):
        for x in range(8, 40):
            if y == 16:
                # Tucked crease shadow along the snowshoe backrest
                col = red[2] if x < 24 else red[1]
            else:
                # Woven red wool texture shaded from top-left
                weave = (x + y) % 3
                if x < 20:
                    col = red[4] if weave != 0 else red[3]
                    if y in (18, 19) and weave == 1 and x < 16:
                        col = red[5]
                elif x < 31:
                    col = red[3] if weave != 1 else red[4]
                else:
                    col = red[3] if weave == 1 else red[2]
            c.px(x, y, col)

    # Subtle wool cushion tuft dimples across the continuous seat
    for tx in (14, 23, 33):
        c.px(tx, 18, red[1])
        c.px(tx + 1, 18, red[2])
        c.px(tx, 19, red[5] if tx < 28 else red[4])

    # Front rounded roll of wool cushion (y=21 highlight lip, y=22 front thickness)
    for x in range(8, 40):
        if x < 26:
            c.px(x, 21, red[5] if x % 2 == 0 else red[4])
            c.px(x, 22, red[2])
        else:
            c.px(x, 21, red[4] if x < 34 else red[3])
            c.px(x, 22, red[2] if x < 34 else red[1])

    # 7. Left & right pine armrests and front legs in 3/4 perspective
    # Left armrest top plane (x=3..7, y=13..18) + front face (y=19..20) + leg (x=4..7, y=21..29)
    c.rect(4, 13, 7, 14, cedar[0])
    c.rect(3, 14, 7, 20, cedar[0])
    c.hline(5, 6, 13, cedar[5])
    for y in range(14, 19):
        c.px(4, y, cedar[6])
        c.px(5, y, cedar[6] if y < 17 else cedar[5])
        c.px(6, y, cedar[5])
    c.hline(4, 6, 18, cedar[6])  # Front-top bevel of left arm
    c.hline(4, 6, 19, cedar[4])  # Front end-grain thickness
    # Left front leg
    c.rect(4, 20, 7, 29, cedar[0])
    for y in range(21, 29):
        c.px(5, y, cedar[5] if y < 27 else cedar[4])
        c.px(6, y, cedar[3])
    c.hline(5, 6, 21, cedar[2])  # Under-arm shadow

    # Right armrest top plane (x=40..44, y=13..18) + front face (y=19..20) + leg (x=40..43, y=21..29)
    c.rect(40, 13, 43, 14, cedar[0])
    c.rect(40, 14, 44, 20, cedar[0])
    c.hline(41, 42, 13, cedar[4])
    for y in range(14, 19):
        c.px(41, y, cedar[5])
        c.px(42, y, cedar[4])
        c.px(43, y, cedar[3])
    c.hline(41, 43, 18, cedar[5])  # Front-top bevel of right arm
    c.hline(41, 43, 19, cedar[3])  # Front end-grain thickness
    # Right front leg
    c.rect(40, 20, 43, 29, cedar[0])
    for y in range(21, 29):
        c.px(41, y, cedar[3])
        c.px(42, y, cedar[2])
    c.hline(41, 42, 21, cedar[1])  # Under-arm shadow

    return c.img


# ---------------------------------------------------------------------------
# Sprite 2: fa-snowberry-candle-log (32x32)
# ---------------------------------------------------------------------------
def _draw_berry_5(c: PixelCanvas, cx: int, cy: int, shade_shift: int = 0) -> None:
    red = PAL["red"]
    s0 = red[0]
    s1 = red[max(1, 1 - shade_shift)]
    s2 = red[max(1, 2 - shade_shift)]
    s3 = red[max(2, 3 - shade_shift)]
    s4 = red[max(2, 4 - shade_shift)]
    s5 = red[max(3, 5 - shade_shift)]

    c.hline(cx - 1, cx + 1, cy - 2, s0)
    c.hline(cx - 1, cx + 1, cy + 2, s0)
    c.vline(cx - 2, cy - 1, cy + 1, s0)
    c.vline(cx + 2, cy - 1, cy + 1, s0)

    c.px(cx - 1, cy - 1, s5)
    c.px(cx, cy - 1, s4)
    c.px(cx + 1, cy - 1, s2)

    c.px(cx - 1, cy, s4)
    c.px(cx, cy, s3)
    c.px(cx + 1, cy, s2)

    c.px(cx - 1, cy + 1, s2)
    c.px(cx, cy + 1, s1)
    c.px(cx + 1, cy + 1, s1)


def _draw_berry_4(c: PixelCanvas, x0: int, y0: int, dark: bool = False) -> None:
    red = PAL["red"]
    c.hline(x0 + 1, x0 + 2, y0, red[0])
    c.hline(x0 + 1, x0 + 2, y0 + 3, red[0])
    c.vline(x0, y0 + 1, y0 + 2, red[0])
    c.vline(x0 + 3, y0 + 1, y0 + 2, red[0])
    c.px(x0 + 1, y0 + 1, red[4] if dark else red[5])
    c.px(x0 + 2, y0 + 1, red[2] if dark else red[3])
    c.px(x0 + 1, y0 + 2, red[2] if dark else red[3])
    c.px(x0 + 2, y0 + 2, red[1])


def _draw_leaf_cluster(c: PixelCanvas, x: int, y: int, dx: int, dy: int) -> None:
    fol = PAL["foliage"]
    # Small 3-4px pointed winterberry leaf with foliage[0] outline
    pts = [
        (x, y, fol[3]),
        (x + dx, y, fol[4] if dx < 0 else fol[2]),
        (x, y + dy, fol[2]),
        (x + dx, y + dy, fol[5] if (dx < 0 and dy <= 0) else fol[3]),
        (x + 2 * dx, y + dy, fol[0]),
    ]
    for px_x, px_y, _ in pts:
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            if c.get(px_x + ox, px_y + oy) == CLEAR:
                c.px(px_x + ox, px_y + oy, fol[0])
    for px_x, px_y, col in pts:
        c.px(px_x, px_y, col)


def draw_snowberry_candle_log() -> Image.Image:
    random.seed(202)
    c = PixelCanvas(32, 32)
    white = PAL["white"]
    cream = PAL["cream"]
    wood = PAL["wood"]
    dwood = PAL["darkwood"]
    orange = PAL["orange"]
    yellow = PAL["yellow"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque ground contact shadow
    for y in range(26, 31):
        for x in range(4, 28):
            nx = (x - 15.5) / 12.0
            ny = (y - 28.0) / 2.6
            d = nx * nx + ny * ny
            if d <= 0.62:
                c.px(x, y, ink[0])
            elif d <= 1.0:
                c.px(x, y, pave[0])

    # 2. Low log/twig ring base under the red berry wreath (y=20..28)
    for y in range(19, 29):
        for x in range(4, 28):
            nx = (x - 15.5) / 11.5
            ny = (y - 23.8) / 4.6
            d = nx * nx + ny * ny
            if 0.35 <= d <= 1.0:
                if d >= 0.84:
                    c.px(x, y, wood[0])
                else:
                    c.px(x, y, wood[3] if x < 14 else (wood[2] if x < 21 else wood[1]))

    # Back-arc leaves & red berries behind the squat candle (y=17..22)
    _draw_leaf_cluster(c, 6, 19, -1, -1)
    _draw_leaf_cluster(c, 25, 19, 1, -1)
    _draw_berry_4(c, 6, 17, dark=False)
    _draw_berry_4(c, 22, 17, dark=True)
    _draw_berry_5(c, 5, 21, shade_shift=0)
    _draw_berry_5(c, 26, 21, shade_shift=1)

    # 3. Squat white pillar candle trunk (x=9..22, y=15..25)
    trunk_cols = [
        white[0],  # x=9  left outline
        white[4],  # x=10 left turn
        white[6],  # x=11 highlight
        white[6],  # x=12 highlight
        white[5],  # x=13 lit face
        white[5],  # x=14 lit face
        white[5],  # x=15 center-left
        white[4],  # x=16 center-right
        white[4],  # x=17 midtone
        white[3],  # x=18 right shade
        white[3],  # x=19 right shade
        white[2],  # x=20 core shadow
        white[1],  # x=21 deep edge shadow
        white[0],  # x=22 right outline
    ]
    for y in range(15, 25):
        for i, col in enumerate(trunk_cols):
            c.px(9 + i, y, col)

    # Thick wax lip folded outward (x=7..24, y=9..17) overhanging the 14px trunk
    # Scalloped bottom overhang profile along x=8..23
    lip_bottom = {
        8: 15,
        9: 16,
        10: 16,
        11: 17,
        12: 17,
        13: 16,
        14: 16,
        15: 16,
        16: 17,
        17: 17,
        18: 17,
        19: 16,
        20: 16,
        21: 16,
        22: 15,
        23: 15,
    }

    # Cast shadow on pillar trunk directly beneath the outward-folded wax lip
    for x in range(10, 22):
        by = lip_bottom[x]
        c.px(x, by + 1, white[2] if x < 16 else white[1])
        if x in (11, 12, 17, 18):
            c.px(x, by + 2, white[3] if x < 15 else white[2])

    # Vertical wax drip below a lobe on the squat trunk
    c.px(13, 18, white[6])
    c.px(13, 19, white[5])
    c.px(14, 19, white[2])

    # Sculpt top ellipse + outward-rolled collar of the thick wax lip
    c.hline(11, 20, 9, white[0])
    c.hline(9, 10, 10, white[0])
    c.hline(21, 22, 10, white[0])
    c.hline(11, 16, 10, white[5])
    c.hline(17, 20, 10, white[4])

    c.px(8, 11, white[0])
    c.px(23, 11, white[0])
    c.hline(9, 10, 11, white[6])
    c.hline(21, 22, 11, white[4])

    for y in (12, 13, 14):
        c.px(7, y, white[0])
        c.px(24, y, white[0])

    # Outer left & right bulbous rolled wax cheeks (x=8..10 and x=21..23)
    c.hline(8, 10, 12, white[6])
    c.hline(8, 10, 13, white[6])
    c.px(8, 14, white[5])
    c.hline(9, 10, 14, white[6])

    c.px(21, 12, cream[4])
    c.px(22, 12, white[4])
    c.px(23, 12, white[3])
    c.px(21, 13, white[4])
    c.px(22, 13, white[3])
    c.px(23, 13, white[2])
    c.px(21, 14, white[3])
    c.px(22, 14, white[3])
    c.px(23, 14, white[2])

    # Sunken warm melted wax basin inside the folded lip (x=11..20, y=11..13)
    c.hline(11, 20, 11, cream[4])
    c.hline(13, 18, 11, cream[5])
    c.hline(11, 20, 12, cream[5])
    c.hline(13, 18, 12, cream[6])
    c.hline(14, 17, 12, yellow[5])  # Bright amber reflection around wick base
    c.hline(11, 20, 13, cream[6])
    c.hline(19, 20, 13, cream[4])

    # Front top crest & outward-folded thick lip overhang (y=14..17)
    for x in range(11, 21):
        c.px(x, 14, white[6] if x < 18 else white[5])

    c.px(7, 15, white[0])
    c.px(24, 15, white[0])
    for x in range(8, 24):
        by = lip_bottom[x]
        for y in range(15, by + 1):
            if y == by:
                c.px(x, y, white[0])
            elif y == by - 1:
                # Rounded underside of the folded wax lip
                c.px(x, y, white[4] if x < 14 else (white[3] if x < 19 else white[2]))
            else:
                c.px(x, y, white[5] if x < 16 else white[4])

    # 4. Front & side arcs of the low red berry ring cradling the candle base
    _draw_leaf_cluster(c, 4, 24, -1, 1)
    _draw_leaf_cluster(c, 27, 24, 1, 1)
    _draw_leaf_cluster(c, 9, 27, -1, 1)
    _draw_leaf_cluster(c, 22, 27, 1, 1)
    _draw_leaf_cluster(c, 15, 28, 1, 1)

    # Dark twig accents peeking between berries
    c.hline(7, 24, 25, dwood[1])
    c.hline(10, 21, 26, dwood[2])

    # Plump glossy red berries forming a continuous low ring around the candle
    _draw_berry_5(c, 6, 24, shade_shift=0)
    _draw_berry_5(c, 25, 24, shade_shift=1)
    _draw_berry_4(c, 7, 22, dark=False)
    _draw_berry_4(c, 21, 22, dark=True)
    _draw_berry_5(c, 10, 25, shade_shift=0)
    _draw_berry_5(c, 21, 25, shade_shift=1)
    _draw_berry_4(c, 12, 23, dark=False)
    _draw_berry_4(c, 17, 23, dark=False)
    _draw_berry_5(c, 14, 26, shade_shift=0)
    _draw_berry_5(c, 18, 26, shade_shift=0)

    # 5. Charred wick & glowing amber flame (y=1..11)
    c.vline(15, 10, 11, dwood[0])
    c.px(16, 11, dwood[2])
    c.px(15, 9, orange[3])  # Ember tip on wick

    # Amber flame with warm dark-amber outline (orange[0..1]), golden mid, white-hot core
    flame_rows = {
        1: [(15, orange[1])],
        2: [(15, orange[1]), (16, orange[1])],
        3: [(14, orange[1]), (15, orange[4]), (16, orange[1])],
        4: [(14, orange[1]), (15, yellow[4]), (16, orange[4]), (17, orange[1])],
        5: [
            (13, orange[0]),
            (14, orange[3]),
            (15, yellow[5]),
            (16, yellow[4]),
            (17, orange[3]),
            (18, orange[0]),
        ],
        6: [
            (13, orange[0]),
            (14, orange[4]),
            (15, white[6]),
            (16, yellow[5]),
            (17, orange[4]),
            (18, orange[0]),
        ],
        7: [
            (13, orange[0]),
            (14, orange[4]),
            (15, white[6]),
            (16, white[6]),
            (17, yellow[4]),
            (18, orange[0]),
        ],
        8: [
            (13, orange[0]),
            (14, orange[3]),
            (15, yellow[5]),
            (16, orange[5]),
            (17, orange[3]),
            (18, orange[0]),
        ],
        9: [(14, orange[0]), (15, orange[3]), (16, dwood[1]), (17, orange[0])],
    }
    for fy, cols in flame_rows.items():
        for fx, fcol in cols:
            c.px(fx, fy, fcol)

    return c.img


# ---------------------------------------------------------------------------
# Sprite 3: fa-sled-runner-cradle (48x32)
# ---------------------------------------------------------------------------
def _draw_runner_curve(
    c: PixelCanvas,
    points: list[tuple[int, int]],
    wood_hi: tuple[int, int, int, int],
    wood_mid: tuple[int, int, int, int],
    steel_col: tuple[int, int, int, int],
) -> None:
    wood = PAL["wood"]
    steel = PAL["steel"]
    body_set = set(points)

    # Paint core pixels and lower steel gliding edge
    for x, y in points:
        c.px(x, y, wood_hi if x < 36 else wood_mid)
        if (x, y + 1) not in body_set:
            c.px(x, y + 1, steel_col)

    all_core = set(points) | {(x, y + 1) for x, y in points}
    for x, y in list(all_core):
        is_steel = (x, y) not in body_set
        out_col = steel[0] if is_steel else wood[0]
        for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            nx, ny = x + ox, y + oy
            if (nx, ny) not in all_core and c.get(nx, ny) == CLEAR:
                c.px(nx, ny, out_col)


def draw_sled_runner_cradle() -> Image.Image:
    random.seed(303)
    c = PixelCanvas(48, 32)
    blue = PAL["blue"]
    cedar = PAL["cedar"]
    wood = PAL["wood"]
    cream = PAL["cream"]
    red = PAL["red"]
    steel = PAL["steel"]
    ink = PAL["ink"]
    pave = PAL["pavement"]

    # 1. Soft opaque contact shadows under both sled runners
    c.hline(7, 38, 25, pave[0])  # Far runner soft shadow
    c.hline(5, 41, 30, pave[0])  # Near runner soft shadow
    c.hline(6, 40, 29, ink[0])   # Deep contact shadow directly beneath near runner

    # 2. Far (back) long upturned sled runner (offset up/back for 3/4 depth)
    far_runner_pts: list[tuple[int, int]] = []
    # Rear upturned kick (left)
    far_runner_pts.extend([(4, 19), (4, 20), (5, 21), (6, 22), (7, 22)])
    # Long flat bar behind cradle
    for x in range(8, 37):
        far_runner_pts.append((x, 23))
    # Front long upturned scroll (right, visible behind/above near curl)
    far_runner_pts.extend(
        [
            (37, 22),
            (38, 22),
            (39, 21),
            (40, 20),
            (41, 18),
            (41, 19),
            (42, 16),
            (42, 17),
            (42, 14),
            (42, 15),
            (41, 12),
            (41, 13),
            (40, 11),
            (39, 11),
            (38, 12),
            (39, 13),
        ]
    )
    _draw_runner_curve(c, far_runner_pts, wood[4], wood[3], steel[3])

    # Far runner support struts
    c.rect(13, 21, 15, 23, wood[0])
    c.vline(14, 21, 22, wood[2])
    c.rect(33, 20, 35, 23, wood[0])
    c.vline(34, 20, 22, wood[2])

    # 3. Deep blue cradle trough (3/4 front wall + angled right foot-board)
    # Pre-fill interior cradle base to prevent gaps between blanket, rim, and walls
    c.rect(16, 8, 37, 16, blue[1])

    # Angled right foot-board plane (x=35..40, slanting up-right in 3/4 view)
    for x in range(35, 41):
        shift = x - 35  # 0..5
        y_top = 15 - shift
        y_bot = 23 - int(shift * 0.8)
        for y in range(y_top, y_bot + 1):
            if x == 40 or y == y_bot or y == y_top:
                c.px(x, y, blue[0])
            else:
                c.px(x, y, blue[2] if y < (y_top + y_bot) // 2 else blue[1])

    # Deep blue front side wall (x=6..36, y=15..23, tapering slightly downward)
    for y in range(15, 24):
        x_left = 6 + (y - 15) // 3
        x_right = 36 - (1 if y >= 19 else 0)
        for x in range(x_left, x_right + 1):
            if y == 23 or x == x_left:
                c.px(x, y, blue[0])
            elif x == x_right:
                # Crisp 3D corner highlight bevel between front wall and shaded foot-board
                c.px(x, y, blue[4] if y < 21 else blue[3])
            elif x == x_left + 1:
                c.px(x, y, blue[4])
            elif y in (15, 16, 17, 22):
                c.px(x, y, blue[3] if x < 25 else blue[2])
            else:
                # Recessed decorative cradle panel (y=18..21, x=10..33)
                if 10 <= x <= 33:
                    if y == 18 or x == 10:
                        c.px(x, y, blue[1])
                    elif y == 21:
                        c.px(x, y, blue[4] if x < 26 else blue[3])
                    else:
                        c.px(x, y, blue[3] if x < 21 else blue[2])
                else:
                    c.px(x, y, blue[3] if x < 25 else blue[2])

    # 4. Red blanket filling open cradle bed and tucked under raised wooden hood
    for y in range(9, 15):
        x_end = 38 - (y - 9) // 2
        for x in range(16, x_end + 1):
            if x <= 18:
                # Deep under overhanging wooden hood shadow
                col = red[0] if x == 16 else red[1]
            elif x in (19, 20):
                col = red[1] if y >= 12 else red[2]
            elif x in (21, 22):
                # Soft turned blanket edge emerging from beneath the hood
                col = red[5] if y in (10, 11) else (red[4] if y < 13 else red[3])
            elif x == 23:
                col = red[2]  # Blanket fold crease
            else:
                # Domed quilted red blanket with soft diagonal drape folds
                diag = (x + y) % 6
                if y == 14 or x >= x_end - 1:
                    col = red[2] if x < 33 else red[1]
                elif diag == 0:
                    col = red[2]
                elif y <= 11 and x < 33:
                    col = red[5] if (y == 10 and diag in (2, 3)) else red[4]
                else:
                    col = red[4] if (x < 30 and diag in (1, 2)) else red[3]
            c.px(x, y, col)

    # 5. Fluffy cream fleece rim around the open cradle top (back, foot, and front)
    # Back fleece rim (x=20..39, y=7..9)
    for x in range(20, 40):
        puff = (x % 4) != 0
        y_top = 7 if puff else 8
        c.px(x, y_top - 1 if not puff else 7, cream[0])
        if puff:
            c.px(x, 7, cream[0])
            c.px(x, 8, cream[6] if x < 32 else cream[5])
            c.px(x, 9, cream[3])
        else:
            c.px(x, 8, cream[0])
            c.px(x, 9, cream[4])

    # Right foot-end angled cream fleece rim (connecting (39,8) down-left to (36,15))
    for step in range(0, 7):
        rx = 39 - step // 2
        ry = 9 + step
        c.px(rx + 1, ry, cream[0])
        c.px(rx, ry, cream[5] if step < 4 else cream[4])
        c.px(rx - 1, ry, cream[6] if step < 3 else cream[5])
        c.px(rx - 2, ry, cream[3])

    # Front plush scalloped cream fleece rim overlapping blue cradle wall (x=17..37, y=14..17)
    for x in range(17, 38):
        lobe = (x % 4) in (1, 2, 3)
        c.px(x, 14, cream[6] if (lobe and x < 33) else cream[5])
        c.px(x, 15, cream[5] if lobe else cream[4])
        if lobe:
            c.px(x, 16, cream[4] if x < 29 else cream[3])
            c.px(x, 17, cream[0])
            if 10 <= x <= 34:
                c.px(x, 18, blue[1])  # Soft shadow cast by fleece puffs onto blue cradle
        else:
            c.px(x, 16, cream[0])

    # 6. Raised wooden hood on the left (x=5..21, y=2..15) in 3/4 view
    # Dark interior ceiling cavity under the raised hood arch (x=16..20, y=4..10)
    for y in range(4, 11):
        for x in range(16, 21):
            if y <= 8:
                c.px(x, y, wood[0] if y < 7 else wood[1])

    # 3/4 Top plane of arched wooden hood canopy slats (x=6..21, y=2..7)
    hood_top_spans = {
        2: (10, 18),
        3: (8, 20),
        4: (7, 21),
        5: (6, 21),
        6: (6, 20),
        7: (5, 18),
    }
    for y, (hx1, hx2) in hood_top_spans.items():
        for x in range(hx1, hx2 + 1):
            if y == 2 or x == hx1 or x == hx2 or (y == 3 and x in (8, 9, 20)):
                c.px(x, y, cedar[0])
            elif y == 5 and 8 <= x <= 19:
                # Curved wooden slat seam across hood roof
                c.px(x, y, cedar[3])
            else:
                if x < 15 and y in (3, 4, 6):
                    c.px(x, y, cedar[6])
                elif x < 18:
                    c.px(x, y, cedar[5])
                else:
                    c.px(x, y, cedar[4])

    # Overhanging back-right wooden arch rim framing the dark hood interior
    c.px(21, 6, cedar[0])
    c.px(20, 7, cedar[4])
    c.px(21, 7, cedar[0])
    c.px(19, 6, cedar[4])
    c.px(18, 6, cedar[5])

    # Near (front-left) arched wooden side wall of the hood (x=5..17, y=7..15)
    for y in range(7, 16):
        hx_left = 5 if y <= 13 else 6
        hx_right = 17 if y >= 13 else (16 if y >= 9 else 17)
        for x in range(hx_left, hx_right + 1):
            if y == 15 or x == hx_left or x == hx_right:
                c.px(x, y, cedar[0])
            elif x == hx_right - 1:
                # Lit arched trim molding along hood opening
                c.px(x, y, cedar[5] if y < 13 else cedar[4])
            elif x in (9, 13):
                # Vertical curved wood slat seams on hood side
                c.px(x, y, cedar[2])
            else:
                if x < 12 and y < 12:
                    c.px(x, y, cedar[5])
                elif y < 13:
                    c.px(x, y, cedar[4])
                else:
                    c.px(x, y, cedar[3])

    # 7. Near (front) support struts & long upturned sled runner (y=15..29)
    # Left & right sturdy sled stanchions connecting blue cradle (y=23) to runner (y=27)
    for sx in (11, 32):
        c.rect(sx - 1, 24, sx + 1, 26, wood[0])
        c.vline(sx, 24, 26, wood[5] if sx < 20 else wood[4])
        c.px(sx - 2, 26, wood[0])
        c.px(sx + 2, 26, wood[0])

    # Thin iron scroll brace linking right foot-board to upturned front runner
    for bx, by in ((39, 18), (40, 19), (41, 19), (42, 20), (43, 20)):
        c.px(bx, by, steel[4])
        if c.get(bx, by - 1) == CLEAR:
            c.px(bx, by - 1, steel[0])
        if c.get(bx, by + 1) == CLEAR:
            c.px(bx, by + 1, steel[0])

    near_runner_pts: list[tuple[int, int]] = []
    # Rear upturned tail (left, x=2..6)
    near_runner_pts.extend([(2, 22), (2, 23), (3, 24), (3, 25), (4, 26), (5, 26), (5, 27)])
    # Long straight glide rail (x=6..38, y=27)
    for x in range(6, 39):
        near_runner_pts.append((x, 27))
    # Front long upturned sled scroll (right, x=39..46 sweeping up to y=15)
    near_runner_pts.extend(
        [
            (39, 26),
            (40, 26),
            (41, 25),
            (42, 24),
            (43, 23),
            (44, 21),
            (44, 22),
            (45, 19),
            (45, 20),
            (45, 17),
            (45, 18),
            (44, 15),
            (44, 16),
            (43, 15),
            (42, 15),
            (42, 16),
            (43, 17),
        ]
    )
    _draw_runner_curve(c, near_runner_pts, wood[6], wood[5], steel[5])

    return c.img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-snowshoe-back-settle", (48, 32), draw_snowshoe_back_settle()),
        ("fa-snowberry-candle-log", (32, 32), draw_snowberry_candle_log()),
        ("fa-sled-runner-cradle", (48, 32), draw_sled_runner_cradle()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()