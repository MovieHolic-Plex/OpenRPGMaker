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


class Canvas:
    def __init__(self, w: int, h: int):
        self.w = w
        self.h = h
        self.img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        self.px_access = self.img.load()
        self.draw = ImageDraw.Draw(self.img)

    def px(self, x: int, y: int, col: tuple[int, int, int, int]) -> None:
        if 0 <= x < self.w and 0 <= y < self.h:
            self.px_access[x, y] = col

    def hline(self, x0: int, x1: int, y: int, col: tuple[int, int, int, int]) -> None:
        if x0 > x1:
            x0, x1 = x1, x0
        for x in range(x0, x1 + 1):
            self.px(x, y, col)

    def vline(self, x: int, y0: int, y1: int, col: tuple[int, int, int, int]) -> None:
        if y0 > y1:
            y0, y1 = y1, y0
        for y in range(y0, y1 + 1):
            self.px(x, y, col)

    def rect(self, x0: int, y0: int, x1: int, y1: int, col: tuple[int, int, int, int]) -> None:
        self.draw.rectangle([x0, y0, x1, y1], fill=col)

    def poly(self, pts: list[tuple[int, int]], col: tuple[int, int, int, int]) -> None:
        self.draw.polygon(pts, fill=col)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGBS:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_tortoise_book_statue() -> Image.Image:
    """32x32: Carved basalt tortoise on matching plinth, 3 pale stone books on shell, blunt head overhanging front edge."""
    c = Canvas(32, 32)
    B = PAL["kuro"]      # basalt ramp (8 shades)
    S = PAL["stone"]     # pale warm stone ramp (7 shades)
    C = PAL["concrete"]  # pale stone highlight ramp
    SH = PAL["asphalt"]  # contact shadow

    # 1. Soft opaque contact shadow under plinth
    c.hline(5, 26, 30, SH[1])
    c.hline(7, 24, 30, SH[0])
    c.px(3, 29, SH[1])
    c.px(28, 29, SH[1])
    c.px(4, 30, SH[1])
    c.px(27, 30, SH[1])

    # 2. Matching carved basalt plinth (3/4 top plane y=19..22, front face y=23..29)
    # Top plane of plinth
    c.hline(5, 26, 19, B[0])
    c.hline(6, 16, 19, B[4])
    c.hline(17, 25, 19, B[3])

    c.hline(4, 27, 20, B[0])
    c.hline(5, 10, 20, B[5])
    c.hline(11, 19, 20, B[4])
    c.hline(20, 26, 20, B[3])

    c.hline(4, 27, 21, B[0])
    c.hline(5, 14, 21, B[4])
    c.hline(15, 26, 21, B[3])

    # Front lip bevel of plinth top
    c.hline(3, 28, 22, B[0])
    c.hline(4, 12, 22, B[5])
    c.hline(13, 21, 22, B[4])
    c.hline(22, 27, 22, B[3])

    # Overhanging cornice under-shadow
    c.hline(3, 28, 23, B[0])
    c.hline(4, 11, 23, B[2])
    c.hline(12, 27, 23, B[1])

    # Recessed carved front wall of plinth (y=24..27)
    c.rect(4, 24, 27, 27, B[0])
    # Left & right pilasters
    c.rect(5, 24, 6, 27, B[4])
    c.vline(6, 24, 27, B[3])
    c.rect(25, 24, 26, 27, B[2])
    c.vline(26, 24, 27, B[1])
    # Sunken panel
    c.hline(7, 24, 24, B[1])
    c.rect(7, 25, 14, 26, B[3])
    c.rect(15, 25, 24, 26, B[2])
    c.hline(7, 13, 27, B[4])
    c.hline(14, 24, 27, B[3])
    # Carved geometric relief notches on panel
    for gx in (8, 10, 21, 23):
        c.px(gx, 25, B[1])
    c.px(9, 26, B[4])
    c.px(22, 26, B[1])

    # Stepped plinth foot (y=28..29)
    c.hline(3, 28, 28, B[0])
    c.hline(4, 12, 28, B[4])
    c.hline(13, 20, 28, B[3])
    c.hline(21, 27, 28, B[2])
    c.hline(4, 27, 29, B[0])

    # 3. Tortoise hind legs tucked on outer sides of plinth top
    # Left hind leg
    c.rect(4, 16, 6, 20, B[0])
    c.px(4, 16, (0, 0, 0, 0))
    c.px(4, 20, (0, 0, 0, 0))
    c.px(5, 17, B[4])
    c.px(5, 18, B[3])
    c.px(5, 19, B[5])  # carved hind claw
    # Right hind leg
    c.rect(25, 16, 27, 20, B[0])
    c.px(27, 16, (0, 0, 0, 0))
    c.px(27, 20, (0, 0, 0, 0))
    c.px(26, 17, B[2])
    c.px(26, 18, B[2])
    c.px(26, 19, B[3])  # carved hind claw

    # 4. Carved basalt tortoise domed carapace (visible flanking & beneath book stack)
    for y, (x0, x1) in [
        (11, (6, 25)),
        (12, (5, 26)),
        (13, (5, 26)),
        (14, (5, 26)),
        (15, (5, 26)),
        (16, (5, 26)),
        (17, (5, 26)),
        (18, (6, 25)),
        (19, (7, 24)),
    ]:
        c.hline(x0, x1, y, B[0])
        for x in range(x0 + 1, x1):
            if x <= 9:
                col = B[5] if y <= 15 else B[4]
            elif x <= 15:
                col = B[4] if y <= 16 else B[3]
            elif x <= 21:
                col = B[3] if y <= 16 else B[2]
            else:
                col = B[2] if y <= 15 else B[1]
            c.px(x, y, col)

    # Carved scute seams & marginal rim plates on shell flanks
    c.px(6, 14, B[2])
    c.px(7, 15, B[2])
    c.px(8, 16, B[2])
    c.px(25, 14, B[1])
    c.px(24, 15, B[1])
    c.px(23, 16, B[0])
    # Marginal shell flare beads
    for mx in (7, 9):
        c.px(mx, 18, B[5])
    for mx in (22, 24):
        c.px(mx, 18, B[3])
    # Front shell arch opening over neck
    c.hline(12, 16, 17, B[4])
    c.hline(17, 19, 17, B[3])
    c.hline(11, 20, 18, B[0])

    # 5. Stout carved front legs planted on plinth
    # Front-left leg (x=6..10, y=18..23)
    c.rect(6, 18, 10, 23, B[0])
    c.px(6, 18, B[4])
    c.px(7, 19, B[5])
    c.px(8, 19, B[5])
    c.px(9, 19, B[4])
    c.px(7, 20, B[5])
    c.px(8, 20, B[4])
    c.px(9, 20, B[3])
    c.px(7, 21, B[4])
    c.px(8, 21, B[4])
    c.px(9, 21, B[3])
    c.px(7, 22, B[6])  # claw
    c.px(8, 22, B[2])
    c.px(9, 22, B[5])  # claw

    # Front-right leg (x=21..25, y=18..23)
    c.rect(21, 18, 25, 23, B[0])
    c.px(25, 18, B[1])
    c.px(22, 19, B[4])
    c.px(23, 19, B[3])
    c.px(24, 19, B[2])
    c.px(22, 20, B[3])
    c.px(23, 20, B[3])
    c.px(24, 20, B[2])
    c.px(22, 21, B[3])
    c.px(23, 21, B[2])
    c.px(24, 21, B[1])
    c.px(22, 22, B[4])  # claw
    c.px(23, 22, B[1])
    c.px(24, 22, B[4])  # claw

    # 6. Blunt carved basalt head extending beyond the front edge of the plinth (y=18..26)
    # Cast shadow of overhanging head onto front plinth panel
    c.hline(14, 18, 27, B[0])
    c.px(13, 27, B[1])
    c.px(19, 27, B[1])

    # Neck emerging from shell arch
    c.hline(13, 18, 18, B[1])
    c.hline(12, 19, 19, B[0])
    c.hline(13, 15, 19, B[4])
    c.hline(16, 18, 19, B[3])

    # Broad blunt skull & top plane of snout (y=20..22)
    c.rect(11, 20, 20, 23, B[0])
    c.hline(12, 15, 20, B[5])
    c.hline(16, 18, 20, B[4])
    c.px(19, 20, B[3])

    c.px(12, 21, B[5])
    c.hline(13, 15, 21, B[6])  # bright top-left cranium/snout plane highlight
    c.hline(16, 18, 21, B[4])
    c.px(19, 21, B[3])

    # Deep-set side eyes under heavy basalt brows
    c.px(12, 22, B[0])
    c.hline(13, 15, 22, B[5])
    c.hline(16, 18, 22, B[4])
    c.px(19, 22, B[0])

    # Blunt overhanging front snout & jaw (y=23..26, extending past plinth top lip y=22)
    c.px(12, 23, B[4])
    c.px(13, 23, B[5])
    c.px(14, 23, B[1])  # left nostril
    c.px(15, 23, B[4])
    c.px(16, 23, B[3])
    c.px(17, 23, B[1])  # right nostril
    c.px(18, 23, B[3])
    c.px(19, 23, B[2])

    c.rect(12, 24, 19, 25, B[0])
    c.px(13, 24, B[4])
    c.hline(14, 17, 24, B[1])  # carved horizontal beak seam
    c.px(18, 24, B[2])

    c.hline(13, 15, 25, B[3])
    c.hline(16, 18, 25, B[2])
    c.hline(13, 18, 26, B[0])  # bottom outline of overhanging chin

    # 7. Three pale stone books stacked across the tortoise's shell (y=2..16)
    # Shadow of bottom book on top of basalt shell
    c.hline(8, 23, 17, B[1])
    c.hline(12, 16, 17, B[3])  # preserve arch catchlight center

    # --- Book 1 (Bottom book: widest, x=7..24, y=11..16, page-block facing front) ---
    c.rect(7, 11, 24, 16, S[0])
    c.px(7, 11, (0, 0, 0, 0))
    c.px(24, 11, (0, 0, 0, 0))
    # Exposed right top cover ledge of Book 1
    c.hline(21, 23, 12, S[5])
    # Upper stone cover board
    c.hline(8, 15, 13, S[5])
    c.hline(16, 21, 13, S[4])
    c.hline(22, 23, 13, S[3])
    # Pale carved page block with right spine curve
    c.hline(8, 14, 14, C[6])
    c.hline(15, 21, 14, S[6])
    c.hline(22, 23, 14, S[3])
    # Lower stone cover board
    c.hline(8, 15, 15, S[4])
    c.hline(16, 23, 15, S[3])

    # --- Book 2 (Middle book: shifted slightly left x=6..22, y=7..12, banded spine facing front) ---
    c.rect(6, 7, 22, 12, S[0])
    c.px(6, 7, (0, 0, 0, 0))
    c.px(22, 7, (0, 0, 0, 0))
    # Exposed left top cover corner of Book 2
    c.hline(7, 8, 8, C[6])
    # Rounded stone spine & raised ribs
    c.hline(7, 15, 9, S[5])
    c.hline(16, 21, 9, S[4])
    c.hline(7, 15, 10, S[4])
    c.hline(16, 21, 10, S[3])
    c.hline(7, 15, 11, S[3])
    c.hline(16, 21, 11, S[2])
    for rx in (9, 13, 17, 20):
        c.px(rx, 9, C[6])
        c.px(rx, 10, S[6])
        c.px(rx, 11, S[4])
        if rx + 1 <= 21:
            c.px(rx + 1, 10, S[2])
            c.px(rx + 1, 11, S[1])

    # --- Book 3 (Top book: shifted right x=8..24, y=2..8, full 3/4 top cover clearly visible) ---
    c.rect(8, 2, 24, 8, S[0])
    c.px(8, 2, (0, 0, 0, 0))
    c.px(24, 2, (0, 0, 0, 0))
    c.px(8, 8, (0, 0, 0, 0))
    c.px(24, 8, (0, 0, 0, 0))
    # Broad 3/4 top plane of top pale stone book (y=3..5)
    c.hline(9, 17, 3, C[6])
    c.hline(18, 23, 3, S[6])
    c.hline(9, 16, 4, C[6])
    c.hline(17, 21, 4, S[6])
    c.hline(22, 23, 4, S[5])
    c.hline(9, 15, 5, S[6])
    c.hline(16, 23, 5, S[5])
    # Carved inset emblem on top book cover
    c.hline(14, 18, 4, S[4])
    c.px(16, 4, C[6])
    c.px(11, 4, S[5])
    c.px(21, 4, S[4])
    # Front thickness of top book (left spine wrap + pale stone pages)
    c.hline(9, 10, 6, S[5])
    c.hline(11, 17, 6, S[4])
    c.hline(18, 23, 6, S[3])
    c.hline(9, 10, 7, S[4])
    c.hline(11, 17, 7, C[6])
    c.hline(18, 22, 7, S[6])
    c.px(23, 7, S[4])

    return c.img


def draw_scroll_back_rocker() -> Image.Image:
    """32x48: Tall oak rocker with broad parchment back rolled outward at top, blue seat, two long curved runners."""
    c = Canvas(32, 48)
    W = PAL["floorwood"]  # warm oak ramp (6 shades: 0..5)
    P = PAL["cream"]      # parchment ramp (7 shades: 0..6)
    U = PAL["blue"]       # blue upholstery ramp (6 shades: 0..5)
    SH = PAL["asphalt"]   # floor contact shadow

    # 1. Soft opaque contact shadows under the curved bellies of the two runners
    # (Gaps left under rear upturned tails y=29..34 and front upturned toes y=40..43!)
    for y in range(36, 46):
        c.hline(5, 8, y, SH[1])
        c.hline(23, 26, y, SH[1])
    for y in range(39, 46):
        c.hline(6, 8, y, SH[0])
        c.hline(23, 25, y, SH[0])
    c.hline(6, 9, 46, SH[1])
    c.hline(22, 25, 46, SH[1])
    c.hline(7, 8, 46, SH[0])
    c.hline(23, 24, 46, SH[0])

    # 2. Rear halves of the two long curved oak runners (curling up behind back legs, y=28..37)
    # Left runner rear arc (x=3..7, y=28..37)
    rear_left = [
        (28, 3, 4, W[4]),
        (29, 3, 5, W[5]),
        (30, 3, 5, W[4]),
        (31, 4, 6, W[4]),
        (32, 4, 6, W[4]),
        (33, 4, 6, W[3]),
        (34, 4, 7, W[3]),
        (35, 5, 7, W[3]),
        (36, 5, 7, W[3]),
        (37, 5, 8, W[3]),
    ]
    for y, x0, x1, fill in rear_left:
        c.hline(x0, x1, y, W[0])
        if x1 - x0 >= 2:
            c.hline(x0 + 1, x1 - 1, y, fill)
    c.px(4, 29, W[5])
    c.px(4, 30, W[4])
    c.px(5, 31, W[4])
    c.px(5, 32, W[3])

    # Right runner rear arc (x=24..28, y=28..37)
    for y, x0, x1, _ in rear_left:
        rx0 = 31 - x1
        rx1 = 31 - x0
        c.hline(rx0, rx1, y, W[0])
        if rx1 - rx0 >= 2:
            c.hline(rx0 + 1, rx1 - 1, y, W[2] if y >= 33 else W[3])
    c.px(27, 29, W[4])
    c.px(27, 30, W[3])
    c.px(26, 31, W[3])
    c.px(26, 32, W[2])

    # 3. Rear oak legs (mortised into runners, y=31..37)
    c.rect(6, 31, 8, 37, W[0])
    c.vline(7, 32, 36, W[2])
    c.rect(23, 31, 25, 37, W[0])
    c.vline(24, 32, 36, W[1])

    # 4. Tall oak backrest side posts (stiles) & lower cross-rail (y=7..24)
    # Left oak post (x=5..7)
    c.rect(5, 7, 7, 24, W[0])
    c.vline(6, 8, 23, W[4])
    c.vline(6, 8, 13, W[5])
    # Right oak post (x=24..26)
    c.rect(24, 7, 26, 24, W[0])
    c.vline(25, 8, 23, W[2])
    c.vline(25, 8, 13, W[3])
    # Oak lower back rail right above seat
    c.rect(7, 22, 24, 24, W[0])
    c.hline(8, 16, 23, W[3])
    c.hline(17, 23, 23, W[2])

    # 5. Broad parchment-colored back rolled outward at the top (y=2..22)
    # Main broad parchment backrest panel (x=7..24, y=8..22)
    c.rect(7, 8, 24, 22, P[0])
    for y in range(8, 22):
        for x in range(8, 24):
            if y == 8:
                # Subtle concave shadow directly beneath the outward top roll
                col = P[3] if x < 17 else P[2]
            elif y <= 14:
                col = P[5] if x <= 15 else (P[4] if x <= 20 else P[3])
            elif y <= 19:
                col = P[4] if x <= 14 else (P[3] if x <= 19 else P[2])
            else:
                col = P[3] if x <= 14 else P[2]
            c.px(x, y, col)

    # Subtle embossed library-scroll border on parchment back
    c.hline(10, 19, 10, P[6])
    c.vline(10, 10, 19, P[6])
    c.hline(10, 21, 20, P[2])
    c.vline(21, 10, 20, P[2])

    # Outward-rolled top scroll crest (x=4..27, y=2..8)
    # Broad cylindrical top plane of the scroll roll (3/4 view)
    c.hline(6, 25, 2, P[0])
    c.rect(5, 3, 26, 7, P[0])
    c.hline(6, 18, 3, P[5])
    c.hline(19, 25, 3, P[4])
    c.hline(6, 17, 4, P[6])  # bright top-left highlight of outward cylinder roll
    c.hline(18, 25, 4, P[5])
    c.hline(6, 16, 5, P[6])
    c.hline(17, 23, 5, P[5])
    c.hline(24, 25, 5, P[4])
    c.hline(7, 16, 6, P[5])
    c.hline(17, 24, 6, P[4])
    c.hline(8, 16, 7, P[4])
    c.hline(17, 23, 7, P[3])

    # Outward-curled spiral volute ends on left (x=4..7, y=3..8) & right (x=24..27, y=3..8)
    # Left spiral end showing outward/backward curl
    c.rect(4, 4, 7, 8, P[0])
    c.px(4, 3, (0, 0, 0, 0))
    c.px(5, 4, P[5])
    c.px(6, 4, P[6])
    c.px(5, 5, P[6])
    c.px(6, 5, P[2])  # spiral inner curl shadow
    c.px(5, 6, P[4])
    c.px(6, 6, P[1])  # spiral core
    c.px(5, 7, P[3])
    c.px(6, 7, P[4])  # curled lip returning outward

    # Right spiral end showing outward/backward curl
    c.rect(24, 4, 27, 8, P[0])
    c.px(27, 3, (0, 0, 0, 0))
    c.px(25, 4, P[5])
    c.px(26, 4, P[4])
    c.px(25, 5, P[2])  # spiral inner curl shadow
    c.px(26, 5, P[4])
    c.px(25, 6, P[1])  # spiral core
    c.px(26, 6, P[3])
    c.px(25, 7, P[3])
    c.px(26, 7, P[2])

    # 6. Cushioned blue seat (3/4 top plane y=23..30, piped front bolster y=31..33)
    c.rect(7, 23, 24, 34, U[0])
    for y in range(24, 31):
        for x in range(8, 24):
            if y == 24:
                col = U[2] if x <= 16 else U[1]
            elif y <= 28:
                col = U[4] if x <= 16 else (U[3] if x <= 21 else U[2])
            else:
                col = U[5] if x <= 14 else (U[4] if x <= 19 else U[3])
            c.px(x, y, col)
    # Two tufted upholstery dimples on blue seat top plane
    c.px(12, 27, U[2])
    c.px(13, 28, U[5])
    c.px(19, 27, U[1])
    c.px(20, 28, U[4])

    # Piped front edge & front face of blue seat cushion (y=31..33)
    c.hline(8, 15, 31, U[5])
    c.hline(16, 21, 31, U[4])
    c.hline(22, 23, 31, U[3])
    c.hline(8, 15, 32, U[3])
    c.hline(16, 23, 32, U[2])
    c.hline(8, 15, 33, U[2])
    c.hline(16, 23, 33, U[1])

    # 7. Oak seat apron, front legs & turned front stretcher
    # Seat apron rail (y=34..36)
    c.rect(7, 34, 24, 36, W[0])
    c.hline(8, 15, 35, W[4])
    c.hline(16, 23, 35, W[3])

    # Turned front oak stretcher bar between front legs (y=38..40)
    c.rect(9, 38, 22, 40, W[0])
    c.hline(10, 16, 39, W[4])
    c.hline(17, 21, 39, W[3])
    c.px(12, 39, W[5])
    c.px(19, 39, W[4])

    # Front oak legs (y=35..42)
    c.rect(7, 35, 9, 42, W[0])
    c.vline(8, 35, 41, W[4])
    c.px(8, 36, W[5])

    c.rect(22, 35, 24, 42, W[0])
    c.vline(23, 35, 41, W[3])
    c.vline(23, 39, 41, W[2])

    # 8. Oak armrests (3/4 top planes y=19..29 + spindles y=25..34)
    # Arm support spindles
    c.vline(5, 25, 31, W[0])
    c.vline(6, 25, 32, W[3])
    c.rect(6, 29, 8, 34, W[0])
    c.vline(7, 29, 33, W[4])

    c.vline(26, 25, 31, W[0])
    c.vline(25, 25, 32, W[2])
    c.rect(23, 29, 25, 34, W[0])
    c.vline(24, 29, 33, W[3])

    # Left armrest 3/4 top plane & scrolled front knuckle (x=4..8, y=19..29)
    c.rect(4, 19, 7, 28, W[0])
    c.vline(5, 20, 27, W[5])
    c.vline(6, 20, 27, W[4])
    c.rect(4, 27, 8, 30, W[0])
    c.hline(5, 7, 28, W[5])
    c.hline(5, 7, 29, W[3])

    # Right armrest 3/4 top plane & scrolled front knuckle (x=24..27, y=19..29)
    c.rect(24, 19, 27, 28, W[0])
    c.vline(25, 20, 27, W[4])
    c.vline(26, 20, 27, W[3])
    c.rect(23, 27, 27, 30, W[0])
    c.hline(24, 26, 28, W[4])
    c.hline(24, 26, 29, W[2])

    # 9. Front curved bellies & upturned front rocker horns of the two long runners (y=37..45)
    # Left runner forward sweep & upturned toe (x=5..10, y=37..45)
    front_left = [
        (38, 5, 8, W[4], W[3]),
        (39, 5, 8, W[4], W[3]),
        (40, 5, 8, W[4], W[3]),
        (41, 6, 9, W[4], W[3]),
        (42, 6, 10, W[5], W[3]),
        (43, 6, 10, W[4], W[3]),
        (44, 6, 9, W[3], W[2]),
        (45, 6, 8, W[0], W[0]),
    ]
    for y, x0, x1, top_c, side_c in front_left:
        c.hline(x0, x1, y, W[0])
        if y < 45 and x1 - x0 >= 2:
            c.px(x0 + 1, y, top_c)
            for xx in range(x0 + 2, x1):
                c.px(xx, y, side_c)
    # Curled upturned front tip highlight on left runner (rises to y=40..42 at x=8..10)
    c.rect(8, 40, 10, 42, W[0])
    c.px(9, 41, W[5])
    c.px(8, 41, W[5])
    c.px(8, 42, W[4])
    c.px(9, 42, W[4])
    c.px(7, 43, W[4])
    c.px(8, 43, W[3])

    # Right runner forward sweep & upturned toe (x=21..26, y=37..45)
    for y, x0, x1, top_c, side_c in front_left:
        rx0 = 31 - x1
        rx1 = 31 - x0
        c.hline(rx0, rx1, y, W[0])
        if y < 45 and rx1 - rx0 >= 2:
            c.px(rx0 + 1, y, W[4] if top_c == W[5] else W[3])
            for xx in range(rx0 + 2, rx1):
                c.px(xx, y, W[2])
    c.rect(21, 40, 23, 42, W[0])
    c.px(22, 41, W[4])
    c.px(23, 41, W[4])
    c.px(22, 42, W[3])
    c.px(23, 42, W[3])
    c.px(23, 43, W[3])
    c.px(24, 43, W[2])

    return c.img


def draw_scroll_lamp() -> Image.Image:
    """32x48: Glowing parchment sheet curling around short bronze stem, two rolled edges framing cream front, broad round floor base."""
    c = Canvas(32, 48)
    P = PAL["cream"]     # parchment ramp (7 shades: 0..6)
    B = PAL["cha"]       # antique bronze ramp (8 shades: 0..7)
    Y = PAL["yellow"]    # warm lamp glow accents (0..5)
    W = PAL["white"]     # brightest hot core glow (6)
    SH = PAL["asphalt"]  # opaque contact shadow

    # 1. Soft opaque elliptical contact shadow under broad round floor base
    for y in range(38, 47):
        for x in range(4, 28):
            dx = (x - 15.5) / 11.2
            dy = (y - 41.8) / 4.3
            d = dx * dx + dy * dy
            if d <= 1.0:
                c.px(x, y, SH[0] if d < 0.72 else SH[1])

    # 2. Broad round bronze floor base (3/4 ellipse top disc y=34..41 + cylindrical front skirt y=39..44)
    cx, cy_top, rx, ry = 15.5, 37.8, 10.5, 3.8
    skirt_h = 3

    # Cylindrical vertical front skirt of round base
    for y in range(37, 45):
        for x in range(5, 27):
            dx = (x - cx) / rx
            if abs(dx) <= 1.0:
                y_front_top = cy_top + ry * math.sqrt(max(0.0, 1.0 - dx * dx))
                y_front_bot = y_front_top + skirt_h
                if y_front_top - 0.5 <= y <= y_front_bot + 0.4:
                    is_edge = (abs(dx) > 0.90) or (y >= y_front_bot - 0.55)
                    if is_edge:
                        c.px(x, y, B[0])
                    else:
                        if x <= 8:
                            col = B[4]
                        elif x <= 11:
                            col = B[6]  # specular metallic band on left-front curve
                        elif x <= 14:
                            col = B[5]
                        elif x <= 18:
                            col = B[4]
                        elif x <= 21:
                            col = B[3]
                        elif x <= 23:
                            col = B[2]
                        else:
                            col = B[1]
                        c.px(x, y, col)

    # 3/4 Elliptical top plane of broad round bronze base
    for y in range(34, 43):
        for x in range(5, 27):
            dx = (x - cx) / rx
            dy = (y - cy_top) / ry
            d = dx * dx + dy * dy
            if d <= 1.03:
                if d >= 0.84:
                    # Back half outline vs front bevel highlight separating top disc from skirt
                    if dy < 0.15 or abs(dx) > 0.91:
                        c.px(x, y, B[0])
                    else:
                        c.px(x, y, B[6] if x <= 14 else (B[5] if x <= 19 else B[3]))
                elif 0.34 <= d <= 0.48:
                    # Stepped concentric decorative bronze molding groove
                    c.px(x, y, B[2] if (dx + dy < 0) else B[6])
                elif d < 0.34:
                    # Warm downward lamp glow pooled around stem base
                    c.px(x, y, B[7] if x <= 15 else B[6])
                else:
                    # Smooth top-left to bottom-right metallic bronze sheen
                    val = -dx * 0.6 - dy * 0.5
                    if val > 0.25:
                        col = B[6]
                    elif val > -0.05:
                        col = B[5]
                    elif val > -0.35:
                        col = B[4]
                    else:
                        col = B[3]
                    c.px(x, y, col)

    # 3. Short turned bronze lamp stem (x=11..20, y=29..37)
    # Stem pedestal collar on floor base
    c.hline(12, 19, 37, B[1])
    c.hline(11, 20, 36, B[0])
    c.hline(12, 14, 36, B[6])
    c.hline(15, 17, 36, B[5])
    c.hline(18, 19, 36, B[3])

    c.hline(12, 19, 35, B[0])
    c.hline(13, 15, 35, B[6])
    c.hline(16, 17, 35, B[4])
    c.px(18, 35, B[2])

    # Narrow turned bronze waist (y=34)
    c.hline(13, 18, 34, B[0])
    c.px(14, 34, B[5])
    c.px(15, 34, B[6])
    c.px(16, 34, B[4])
    c.px(17, 34, B[2])

    # Wide decorative bronze knop ring (y=32..33)
    for ky in (32, 33):
        c.hline(12, 19, ky, B[0])
        c.px(13, ky, B[6])
        c.px(14, ky, B[7] if ky == 32 else B[6])
        c.px(15, ky, B[5])
        c.px(16, ky, B[4])
        c.px(17, ky, B[3])
        c.px(18, ky, B[1])

    # Upper bronze stem neck & shade cup (y=29..31, brightly lit from parchment glow above)
    for ny in (30, 31):
        c.hline(13, 18, ny, B[0])
        c.px(14, ny, B[6])
        c.px(15, ny, B[7])
        c.px(16, ny, B[5])
        c.px(17, ny, B[3])
    c.hline(11, 20, 29, B[0])
    c.hline(12, 15, 29, B[6])
    c.hline(16, 18, 29, B[4])
    c.px(19, 29, B[2])

    # 4. Glowing parchment sheet curling around the stem (y=2..29, x=5..26)
    # --- A. 3/4 Top opening of the curled parchment shade (y=2..9) ---
    # Back inner concave parchment wall curling behind the lamp stem
    for y, (x0, x1) in [
        (2, (10, 21)),
        (3, (8, 23)),
        (4, (7, 24)),
        (5, (6, 25)),
        (6, (6, 25)),
        (7, (7, 24)),
        (8, (9, 22)),
    ]:
        c.hline(x0, x1, y, P[0])
        if y > 2:
            for x in range(x0 + 1, x1):
                dist_bulb = math.hypot(x - 15.5, (y - 5.8) * 1.4)
                if dist_bulb < 2.3:
                    col = W[6]
                elif dist_bulb < 4.0:
                    col = Y[5]
                elif dist_bulb < 5.8:
                    col = P[6]
                elif dist_bulb < 7.5:
                    col = P[5]
                else:
                    col = P[4]
                c.px(x, y, col)

    # Top of the bronze lamp stem finial & glowing lamp core visible inside the curled parchment!
    c.rect(14, 6, 17, 8, B[0])
    c.px(15, 7, B[7])
    c.px(16, 7, B[5])
    # Bright glowing lamp bulb/flame sitting atop the stem inside the curl
    c.hline(14, 17, 5, Y[5])
    c.hline(15, 16, 4, W[6])
    c.hline(15, 16, 5, W[6])
    c.px(15, 6, Y[5])
    c.px(16, 6, Y[4])

    # --- B. Broad glowing cream front panel (x=10..21, y=8..29) ---
    for y in range(8, 30):
        # Gentle 3/4 cylindrical bow on top rim (y=8..9) and bottom rim (y=28..29)
        for x in range(10, 22):
            mid = 11 <= x <= 20
            top_y = 9 if (12 <= x <= 19) else 8
            bot_y = 29 if (12 <= x <= 19) else 28
            if y < top_y or y > bot_y:
                continue
            if y == top_y:
                # Crisp front top rim of cream sheet catching inner & top-left light
                c.px(x, y, P[0] if not mid else P[2])
            elif y == top_y + 1:
                c.px(x, y, P[6] if x <= 18 else P[5])
            elif y == bot_y:
                c.px(x, y, P[0])
            else:
                # Warm radial lamp glow shining through the translucent cream front
                dx = (x - 15.2) / 5.5
                dy = (y - 17.5) / 8.5
                r = math.hypot(dx, dy)
                if r < 0.30:
                    col = W[6]
                elif r < 0.50:
                    col = Y[5]
                elif r < 0.78:
                    col = P[6]
                elif r < 1.02:
                    col = P[5]
                elif r < 1.22:
                    col = P[4]
                else:
                    col = P[3]
                c.px(x, y, col)

    # Subtle bronze retaining clasps on top/bottom side seams & warm parchment grain hints
    c.px(10, 12, B[5])
    c.px(10, 24, B[4])
    c.px(21, 12, B[4])
    c.px(21, 24, B[3])

    # --- C. Two vertical rolled scroll edges framing the cream front (x=5..9 and x=22..26) ---
    # Left rolled scroll edge (x=5..9, y=4..28)
    # Vertical cylinder body (y=8..27)
    for y in range(8, 28):
        c.px(5, y, P[0])  # outer left outline
        c.px(6, y, P[4] if y <= 19 else P[3])
        c.px(7, y, P[6] if y <= 21 else P[5])  # bright cylindrical roll highlight
        c.px(8, y, P[5] if y <= 17 else P[4])
        c.px(9, y, P[1] if y < 27 else P[0])   # crisp vertical scroll crease framing cream front
    # Bottom rolled tip of left scroll edge
    c.hline(6, 8, 27, P[3])
    c.px(7, 27, P[4])
    c.hline(6, 8, 28, P[0])

    # 3/4 Top spiral cross-section of left rolled scroll edge (x=5..9, y=4..8)
    c.hline(6, 8, 4, P[0])
    c.rect(5, 5, 9, 7, P[0])
    c.hline(6, 8, 5, P[6])
    c.px(6, 6, P[6])
    c.px(7, 6, P[1])  # dark spiral center coil!
    c.px(8, 6, P[5])
    c.px(6, 7, P[5])
    c.px(7, 7, P[4])
    c.px(8, 7, P[2])
    c.hline(6, 8, 8, P[0])
    c.px(7, 8, P[5])  # smooth join into vertical highlight

    # Right rolled scroll edge (x=22..26, y=4..28)
    # Vertical cylinder body (y=8..27)
    for y in range(8, 28):
        c.px(22, y, P[1] if y < 27 else P[0])  # crisp vertical scroll crease framing cream front
        c.px(23, y, P[5] if y <= 20 else P[4]) # inner roll lit by adjacent glowing front
        c.px(24, y, P[4] if y <= 19 else P[3])
        c.px(25, y, P[2] if y <= 22 else P[1]) # shaded right side of roll
        c.px(26, y, P[0])                      # outer right outline
    # Bottom rolled tip of right scroll edge
    c.hline(23, 25, 27, P[2])
    c.px(24, 27, P[3])
    c.hline(23, 25, 28, P[0])

    # 3/4 Top spiral cross-section of right rolled scroll edge (x=22..26, y=4..8)
    c.hline(23, 25, 4, P[0])
    c.rect(22, 5, 26, 7, P[0])
    c.hline(23, 25, 5, P[5])
    c.px(23, 5, P[6])
    c.px(23, 6, P[5])
    c.px(24, 6, P[1])  # dark spiral center coil!
    c.px(25, 6, P[4])
    c.px(23, 7, P[2])
    c.px(24, 7, P[4])
    c.px(25, 7, P[3])
    c.hline(23, 25, 8, P[0])
    c.px(23, 8, P[5])

    return c.img


def main() -> None:
    random.seed(1337)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-tortoise-book-statue", (32, 32), draw_tortoise_book_statue()),
        ("fa-library-scroll-back-rocker", (32, 48), draw_scroll_back_rocker()),
        ("fa-library-scroll-lamp", (32, 48), draw_scroll_lamp()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()