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
VALID_RGB = {(r, g, b) for cols in PAL.values() for (r, g, b, _) in cols}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PAL[ramp][idx]


def px(img: Image.Image, x: int, y: int, col: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), col)


def hline(img: Image.Image, x1: int, x2: int, y: int, col: tuple[int, int, int, int]) -> None:
    for x in range(min(x1, x2), max(x1, x2) + 1):
        px(img, x, y, col)


def vline(img: Image.Image, x: int, y1: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(min(y1, y2), max(y1, y2) + 1):
        px(img, x, y, col)


def fill_rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, col: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        for x in range(x1, x2 + 1):
            px(img, x, y, col)


def validate_image(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for i, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at pixel index {i}")
        if a == 255 and (r, g, b) not in VALID_RGB:
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at pixel index {i}")


def draw_yule_log_candle() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the birch log and fir sprig
    hline(img, 5, 27, 30, c("pavement", 1))
    hline(img, 3, 28, 29, c("pavement", 1))
    hline(img, 5, 27, 29, c("pavement", 0))
    hline(img, 2, 29, 28, c("pavement", 1))
    hline(img, 4, 28, 28, c("pavement", 0))
    hline(img, 3, 28, 27, c("pavement", 0))

    # 2. Horizontal birch log in 3/4 top-down view (x=2..29, y=17..27)
    # Left rounded bark end (x=2..4)
    vline(img, 2, 20, 25, c("stone", 0))
    px(img, 3, 18, c("stone", 0))
    px(img, 3, 19, c("white", 5))
    px(img, 3, 20, c("white", 5))
    px(img, 3, 21, c("white", 4))
    px(img, 3, 22, c("white", 3))
    px(img, 3, 23, c("white", 2))
    px(img, 3, 24, c("white", 1))
    px(img, 3, 25, c("white", 0))
    px(img, 3, 26, c("stone", 0))

    # Main birch cylinder body (x=4..25)
    for x in range(4, 26):
        # Slight natural bow in the log profile
        dip = 1 if 9 <= x <= 21 else 0
        px(img, x, 17, c("white", 0))
        px(img, x, 18, c("white", 5))
        px(img, x, 19, c("white", 6))
        px(img, x, 20, c("white", 6))
        px(img, x, 21, c("white", 5))
        px(img, x, 22, c("white", 4))
        px(img, x, 23, c("white", 3))
        px(img, x, 24, c("white", 2))
        px(img, x, 25, c("white", 2) if dip else c("white", 1))
        px(img, x, 26, c("white", 1) if dip else c("stone", 0))
        if dip:
            px(img, x, 27, c("stone", 0))

    # Birch bark dark notches & papery horizontal lenticels
    for bx in (4, 10, 17, 23):
        px(img, bx, 17, c("stone", 0))
    lenticels = [
        (5, 22, 2, "stone", 1),
        (4, 24, 2, "stone", 0),
        (8, 21, 3, "stone", 1),
        (10, 23, 2, "stone", 0),
        (14, 21, 3, "stone", 1),
        (12, 24, 2, "stone", 0),
        (19, 22, 3, "stone", 0),
        (21, 24, 2, "stone", 1),
        (16, 20, 2, "stone", 2),
        (9, 20, 2, "stone", 2),
    ]
    for lx, ly, lw, ramp, idx in lenticels:
        hline(img, lx, lx + lw - 1, ly, c(ramp, idx))
        px(img, lx, ly - 1, c("white", 6))

    # 3. Creamy cut end on the right (3/4 oval cross-section at x=24..29, y=17..27)
    cut_rows = {
        17: (25, 27),
        18: (24, 28),
        19: (24, 29),
        20: (24, 29),
        21: (24, 29),
        22: (24, 29),
        23: (24, 29),
        24: (24, 29),
        25: (24, 29),
        26: (24, 28),
        27: (25, 27),
    }
    for y, (x1, x2) in cut_rows.items():
        for x in range(x1, x2 + 1):
            is_outer = (
                y in (17, 27)
                or x == x1
                or x == x2
                or (y == 18 and x in (24, 28))
                or (y == 26 and x in (24, 28))
            )
            if is_outer:
                if x == x2 or y == 27 or (y == 26 and x == 28):
                    px(img, x, y, c("stone", 0))
                elif x == x1:
                    px(img, x, y, c("cream", 1))
                else:
                    px(img, x, y, c("cream", 0))
            else:
                # Creamy cut wood interior shaded from top-left to bottom-right
                dist_tl = (x - 25) + (y - 19)
                if dist_tl <= 2:
                    px(img, x, y, c("cream", 6))
                elif dist_tl <= 4:
                    px(img, x, y, c("cream", 5))
                elif dist_tl <= 6:
                    px(img, x, y, c("cream", 4))
                else:
                    px(img, x, y, c("cream", 3))

    # Subtle heartwood pith & growth ring on the creamy cut face
    px(img, 26, 22, c("cream", 1))
    px(img, 26, 21, c("cream", 3))
    px(img, 25, 22, c("cream", 3))
    px(img, 27, 22, c("cream", 2))
    px(img, 26, 23, c("cream", 2))
    px(img, 27, 24, c("cream", 2))

    # 4. Three thick red candles of uneven height sitting in the birch log
    def draw_candle(x0: int, top_y: int, base_y: int, drip_col: int, drip_len: int) -> None:
        # Contact wax socket shadow on the birch top plane
        hline(img, x0, x0 + 5, base_y + 1, c("white", 2))
        hline(img, x0 + 1, x0 + 4, base_y + 1, c("red", 1))
        px(img, x0 + 1, base_y + 1, c("red", 3))
        px(img, x0 + 2, base_y + 1, c("red", 2))

        # 3/4 elliptical candle top (top_y .. top_y+2)
        hline(img, x0 + 1, x0 + 4, top_y, c("red", 0))
        px(img, x0, top_y + 1, c("red", 0))
        px(img, x0 + 5, top_y + 1, c("red", 0))
        # Melted glowing wax basin inside rim
        px(img, x0 + 1, top_y + 1, c("red", 5))
        px(img, x0 + 2, top_y + 1, c("red", 4))
        px(img, x0 + 3, top_y + 1, c("red", 4))
        px(img, x0 + 4, top_y + 1, c("red", 3))
        # Front lip of top ellipse
        px(img, x0, top_y + 2, c("red", 0))
        px(img, x0 + 1, top_y + 2, c("red", 5))
        px(img, x0 + 2, top_y + 2, c("red", 5))
        px(img, x0 + 3, top_y + 2, c("red", 4))
        px(img, x0 + 4, top_y + 2, c("red", 3))
        px(img, x0 + 5, top_y + 2, c("red", 0))

        # Thick cylinder front face (top_y+3 .. base_y)
        for y in range(top_y + 3, base_y + 1):
            px(img, x0, y, c("red", 0))
            px(img, x0 + 1, y, c("red", 4))
            px(img, x0 + 2, y, c("red", 3))
            px(img, x0 + 3, y, c("red", 2))
            px(img, x0 + 4, y, c("red", 1))
            px(img, x0 + 5, y, c("red", 0))
        # Base wax pooling sitting in log
        px(img, x0 + 1, base_y, c("red", 4))
        px(img, x0 + 2, base_y, c("red", 3))
        px(img, x0 + 3, base_y, c("red", 2))
        px(img, x0 + 4, base_y, c("red", 1))
        hline(img, x0 + 1, x0 + 4, base_y + 1, c("red", 0))
        px(img, x0 + 2, base_y + 1, c("red", 2))

        # Wax drip down front face
        dx = x0 + drip_col
        for dy in range(top_y + 2, min(base_y, top_y + 2 + drip_len)):
            px(img, dx, dy, c("red", 4))
        tip_y = min(base_y - 1, top_y + 2 + drip_len)
        px(img, dx, tip_y, c("red", 5))

        # Dark wick
        wx = x0 + 2
        px(img, wx, top_y + 1, c("darkwood", 0))
        px(img, wx, top_y, c("darkwood", 1))

        # Warm layered teardrop flame above wick (top_y-4 .. top_y-1)
        px(img, wx, top_y - 4, c("orange", 2))
        px(img, wx, top_y - 3, c("orange", 4))
        px(img, wx + 1, top_y - 3, c("orange", 2))
        px(img, wx - 1, top_y - 2, c("orange", 3))
        px(img, wx, top_y - 2, c("yellow", 5))
        px(img, wx + 1, top_y - 2, c("orange", 3))
        px(img, wx - 1, top_y - 1, c("orange", 3))
        px(img, wx, top_y - 1, c("white", 6))
        px(img, wx + 1, top_y - 1, c("yellow", 4))

    # Left (medium), Middle (tallest), Right (shortest)
    draw_candle(4, 9, 19, drip_col=2, drip_len=4)
    draw_candle(11, 5, 19, drip_col=3, drip_len=5)
    draw_candle(18, 12, 19, drip_col=1, drip_len=3)

    # 5. Sprig of dark fir at the foot of the birch log (x=5..22, y=23..30)
    # Woody stem protruding at right foot
    hline(img, 17, 21, 27, c("wood", 3))
    hline(img, 18, 22, 28, c("darkwood", 1))
    px(img, 22, 27, c("wood", 4))
    px(img, 23, 28, c("darkwood", 1))

    # Dark fir needle clusters fanning left across the log base
    fir_outline = [
        (5, 26), (6, 25), (7, 24), (8, 24), (9, 23), (10, 24), (11, 23), (12, 23),
        (13, 24), (14, 23), (15, 24), (16, 24), (17, 25), (18, 25), (19, 26),
        (5, 27), (6, 28), (7, 29), (8, 29), (9, 30), (10, 29), (11, 30), (12, 30),
        (13, 29), (14, 30), (15, 29), (16, 29), (17, 28), (18, 28),
    ]
    for fx, fy in fir_outline:
        px(img, fx, fy, c("foliage", 0))

    # Fill dark fir body with deep conifer shades
    hline(img, 6, 17, 26, c("foliage", 1))
    hline(img, 6, 17, 27, c("foliage", 1))
    hline(img, 7, 16, 28, c("foliage", 0))
    hline(img, 8, 15, 25, c("foliage", 2))
    hline(img, 9, 15, 29, c("foliage", 1))

    # Individual needle fronds & top-left dark fir highlights
    needles_mid = [(7, 25), (9, 24), (11, 24), (12, 25), (14, 24), (15, 25), (8, 27), (11, 27), (14, 27), (16, 26)]
    for nx, ny in needles_mid:
        px(img, nx, ny, c("green", 1))

    needles_lit = [(6, 26), (8, 25), (10, 25), (12, 24), (14, 25), (9, 26), (13, 26), (7, 27), (10, 28), (13, 28)]
    for nx, ny in needles_lit:
        px(img, nx, ny, c("foliage", 2))

    needles_hi = [(8, 25), (11, 24), (14, 24), (9, 26), (12, 26), (15, 25)]
    for nx, ny in needles_hi:
        px(img, nx, ny, c("foliage", 3))

    # Internal dark separation lines between needle sprays
    for sx, sy in [(10, 27), (13, 27), (16, 27), (9, 28), (12, 29)]:
        px(img, sx, sy, c("foliage", 0))

    return img


def draw_snowdrop_clump() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # 1. Ground contact shadow (y=14..15)
    hline(img, 2, 29, 14, c("pavement", 1))
    hline(img, 3, 13, 15, c("pavement", 0))
    hline(img, 18, 28, 15, c("pavement", 0))
    hline(img, 12, 19, 15, c("pavement", 1))
    hline(img, 13, 18, 14, c("pavement", 0))

    # 2. Split patch of snow in 3/4 top-down view (y=9..14, split at x=12..19)
    # Dark soil revealed in the central split
    fill_rect(img, 12, 10, 19, 13, c("soil", 0))
    hline(img, 13, 18, 11, c("soil", 1))
    hline(img, 13, 18, 12, c("soil", 2))
    hline(img, 14, 17, 13, c("soil", 1))
    px(img, 14, 12, c("soil", 3))
    px(img, 17, 11, c("soil", 2))

    # Left snow mound (x=2..13, y=9..14)
    hline(img, 5, 11, 9, c("coolwhite", 0))
    px(img, 3, 10, c("coolwhite", 0))
    px(img, 4, 10, c("coolwhite", 0))
    px(img, 12, 10, c("coolwhite", 0))
    px(img, 2, 11, c("coolwhite", 0))
    px(img, 2, 12, c("coolwhite", 0))
    px(img, 2, 13, c("coolwhite", 0))
    hline(img, 3, 12, 14, c("coolwhite", 0))
    # Left snow top plane (y=10..12)
    hline(img, 5, 11, 10, c("white", 6))
    hline(img, 3, 11, 11, c("white", 6))
    px(img, 12, 11, c("coolwhite", 4))
    hline(img, 3, 9, 12, c("coolwhite", 5))
    hline(img, 10, 12, 12, c("coolwhite", 4))
    px(img, 13, 12, c("coolwhite", 0))
    # Left snow front thickness (y=13)
    hline(img, 3, 8, 13, c("coolwhite", 2))
    hline(img, 9, 11, 13, c("coolwhite", 1))
    px(img, 12, 13, c("coolwhite", 0))

    # Right snow mound (x=18..29, y=9..14)
    hline(img, 20, 26, 9, c("coolwhite", 0))
    px(img, 19, 10, c("coolwhite", 0))
    px(img, 27, 10, c("coolwhite", 0))
    px(img, 28, 10, c("coolwhite", 0))
    px(img, 29, 11, c("coolwhite", 0))
    px(img, 29, 12, c("coolwhite", 0))
    px(img, 29, 13, c("coolwhite", 0))
    hline(img, 19, 28, 14, c("coolwhite", 0))
    # Right snow top plane (y=10..12)
    hline(img, 20, 26, 10, c("white", 6))
    hline(img, 19, 25, 11, c("coolwhite", 5))
    hline(img, 26, 28, 11, c("coolwhite", 4))
    px(img, 18, 12, c("coolwhite", 0))
    hline(img, 19, 23, 12, c("coolwhite", 5))
    hline(img, 24, 28, 12, c("coolwhite", 3))
    # Right snow front thickness (y=13)
    px(img, 19, 13, c("coolwhite", 0))
    hline(img, 20, 24, 13, c("coolwhite", 2))
    hline(img, 25, 28, 13, c("coolwhite", 1))

    # 3. Broad upright leaves framing the clump out of the snow split
    # Back-center upright broad blades (behind center bell, giving crisp contrast)
    for y in range(2, 12):
        # Center-left upright leaf (x=12..14)
        px(img, 12, y, c("foliage", 0))
        px(img, 13, y, c("foliage", 2) if y > 4 else c("foliage", 3))
        px(img, 14, y, c("foliage", 1))
        # Center-right upright leaf (x=17..19)
        px(img, 17, y, c("foliage", 2))
        px(img, 18, y, c("foliage", 1))
        px(img, 19, y, c("foliage", 0))
    px(img, 13, 1, c("foliage", 0))
    px(img, 14, 1, c("foliage", 0))
    px(img, 17, 1, c("foliage", 0))
    px(img, 18, 1, c("foliage", 0))

    # Broad upright framing leaf on the left (arching slightly up-left from split)
    left_leaf = [
        (8, 2, [0, 3]),
        (8, 3, [0, 4, 2, 0]),
        (8, 4, [0, 4, 2, 0]),
        (9, 5, [0, 4, 2, 0]),
        (9, 6, [0, 3, 2, 0]),
        (10, 7, [0, 3, 2, 0]),
        (10, 8, [0, 3, 1, 0]),
        (11, 9, [0, 2, 1, 0]),
        (11, 10, [0, 2, 1, 0]),
        (12, 11, [0, 2, 1]),
    ]
    for lx, ly, shades in left_leaf:
        for i, s in enumerate(shades):
            col = c("green", 3) if s == 4 else c("foliage", s)
            px(img, lx + i, ly, col)
    px(img, 8, 1, c("foliage", 0))

    # Broad upright framing leaf on the right (arching slightly up-right from split)
    right_leaf = [
        (22, 2, [3, 0]),
        (20, 3, [0, 3, 2, 0]),
        (20, 4, [0, 4, 2, 0]),
        (19, 5, [0, 4, 2, 0]),
        (19, 6, [0, 3, 2, 0]),
        (18, 7, [0, 3, 1, 0]),
        (18, 8, [0, 3, 1, 0]),
        (17, 9, [0, 2, 1, 0]),
        (17, 10, [0, 2, 1, 0]),
        (17, 11, [2, 1, 0]),
    ]
    for rx, ry, shades in right_leaf:
        for i, s in enumerate(shades):
            col = c("green", 3) if s == 4 else c("foliage", s)
            px(img, rx + i, ry, col)
    px(img, 23, 1, c("foliage", 0))

    # Short foreground broad shoot emerging at base of split
    for y in range(9, 13):
        px(img, 14, y, c("foliage", 0))
        px(img, 15, y, c("green", 3) if y < 11 else c("green", 2))
        px(img, 16, y, c("foliage", 2))
        px(img, 17, y, c("foliage", 0))

    # 4. Three hooked green stems arching out over the split snow
    # Left hooked stem: rises from (12, 11) up-left to (5, 2) and hooks down to (4, 3)
    left_stem_dark = [(11, 10), (10, 9), (9, 7), (8, 5), (7, 3), (6, 2), (5, 1), (4, 1), (3, 2)]
    left_stem_lit = [(12, 10), (11, 9), (10, 8), (9, 6), (8, 4), (7, 2), (6, 1), (5, 2), (4, 2), (4, 3)]
    for sx, sy in left_stem_dark:
        px(img, sx, sy, c("foliage", 0))
    for sx, sy in left_stem_lit:
        px(img, sx, sy, c("foliage", 4))

    # Center hooked stem: rises from (16, 10) up to (15, 0) and hooks forward-left to (14, 2)
    center_stem_dark = [(16, 8), (16, 5), (16, 2), (16, 1), (15, 0), (14, 0), (13, 1)]
    center_stem_lit = [(15, 9), (15, 7), (15, 4), (15, 2), (15, 1), (14, 1), (14, 2)]
    for sx, sy in center_stem_dark:
        px(img, sx, sy, c("foliage", 0))
    for sx, sy in center_stem_lit:
        px(img, sx, sy, c("green", 4))

    # Right hooked stem: rises from (19, 10) up-right to (26, 1) and hooks down to (27, 3)
    right_stem_dark = [(20, 10), (21, 9), (22, 7), (23, 5), (24, 3), (25, 1), (26, 1), (27, 1), (28, 2)]
    right_stem_lit = [(19, 10), (20, 9), (21, 8), (22, 6), (23, 4), (24, 2), (25, 2), (26, 2), (27, 2), (27, 3)]
    for sx, sy in right_stem_dark:
        px(img, sx, sy, c("foliage", 0))
    for sx, sy in right_stem_lit:
        px(img, sx, sy, c("foliage", 4))

    # 5. Three nodding white snowdrop bells leaning out over the snow
    def draw_bell(cx: int, cy: int, lean: int) -> None:
        # Green ovary cap at top of nodding bell
        px(img, cx - 1, cy, c("foliage", 0))
        px(img, cx, cy, c("green", 4))
        px(img, cx + 1, cy, c("foliage", 2))
        px(img, cx + 2 if lean >= 0 else cx - 2, cy, c("foliage", 0))

        # Upper bell dome (cy+1 .. cy+2)
        bx = cx + lean
        px(img, bx - 2, cy + 1, c("white", 0))
        px(img, bx - 1, cy + 1, c("white", 6))
        px(img, bx, cy + 1, c("white", 5))
        px(img, bx + 1, cy + 1, c("white", 3))
        px(img, bx + 2, cy + 1, c("white", 0))

        px(img, bx - 3, cy + 2, c("white", 0))
        px(img, bx - 2, cy + 2, c("white", 6))
        px(img, bx - 1, cy + 2, c("white", 6))
        px(img, bx, cy + 2, c("white", 5))
        px(img, bx + 1, cy + 2, c("white", 3))
        px(img, bx + 2, cy + 2, c("white", 0))

        # Flared 3-tepal skirt with green inner sinus mark (cy+3 .. cy+4)
        px(img, bx - 3, cy + 3, c("white", 0))
        px(img, bx - 2, cy + 3, c("white", 6))
        px(img, bx - 1, cy + 3, c("white", 5))
        px(img, bx, cy + 3, c("green", 3))
        px(img, bx + 1, cy + 3, c("white", 4))
        px(img, bx + 2, cy + 3, c("white", 2))
        px(img, bx + 3, cy + 3, c("white", 0))

        # Three distinct nodding petal tips & crisp outline separating from snow
        px(img, bx - 3, cy + 4, c("white", 0))
        px(img, bx - 2, cy + 4, c("white", 6))
        px(img, bx - 1, cy + 4, c("white", 0))
        px(img, bx, cy + 4, c("white", 5))
        px(img, bx + 1, cy + 4, c("white", 0))
        px(img, bx + 2, cy + 4, c("white", 3))
        px(img, bx + 3, cy + 4, c("white", 0))

        px(img, bx - 2, cy + 5, c("white", 0))
        px(img, bx, cy + 5, c("white", 0))
        px(img, bx + 2, cy + 5, c("white", 0))

    # Left bell leaning left over left snow lobe
    draw_bell(4, 3, lean=0)
    # Center bell leaning forward in front of dark upright leaves
    draw_bell(14, 2, lean=0)
    # Right bell leaning right over right snow lobe
    draw_bell(27, 3, lean=0)

    return img


def draw_mitten_snow_seat() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow on ground (y=26..30)
    hline(img, 8, 26, 30, c("pavement", 1))
    hline(img, 6, 28, 29, c("pavement", 1))
    hline(img, 8, 26, 29, c("pavement", 0))
    hline(img, 6, 28, 28, c("pavement", 0))
    hline(img, 4, 7, 27, c("pavement", 1))

    # 2. Tall mitten-shaped backrest (x=8..26, y=1..16)
    back_spans = {
        1: (13, 21),
        2: (11, 23),
        3: (10, 24),
        4: (9, 25),
        5: (8, 26),
        6: (8, 26),
        7: (8, 26),
        8: (8, 26),
        9: (8, 26),
        10: (8, 26),
        11: (8, 26),
        12: (8, 26),
        13: (8, 26),
        14: (8, 26),
        15: (8, 26),
        16: (8, 26),
    }
    for y, (x1, x2) in back_spans.items():
        for x in range(x1, x2 + 1):
            if y == 1 or x == x1 or x == x2 or (y == 2 and x in (11, 12, 22, 23)) or (y == 3 and x in (10, 24)) or (y == 4 and x in (9, 25)):
                px(img, x, y, c("coolwhite", 0))
            else:
                # 3/4 visible top thickness of the arched mitten backrest (3-4px thick)
                arch_top = 2 if 13 <= x <= 21 else (3 if 11 <= x <= 23 else (4 if 10 <= x <= 24 else 5))
                if y <= arch_top + 2:
                    if x <= 19:
                        px(img, x, y, c("white", 6))
                    elif x <= 23:
                        px(img, x, y, c("coolwhite", 5))
                    else:
                        px(img, x, y, c("coolwhite", 4))
                elif y == arch_top + 3:
                    # Front-top ridge of backrest
                    px(img, x, y, c("white", 6) if x <= 17 else c("coolwhite", 5))
                else:
                    # Front vertical face of backrest + thick shaded right side edge
                    if x >= 24:
                        px(img, x, y, c("coolwhite", 1) if x == 25 else c("coolwhite", 2))
                    elif y >= 14:
                        px(img, x, y, c("coolwhite", 2))
                    elif x <= 16 and y <= 11:
                        px(img, x, y, c("coolwhite", 4))
                    else:
                        px(img, x, y, c("coolwhite", 3))

    # Subtle packed-snow dimples on backrest front face
    for dx, dy in [(12, 9), (13, 9), (19, 8), (20, 9), (15, 12), (16, 12), (21, 12)]:
        px(img, dx, dy, c("coolwhite", 2))
    for hx, hy in [(12, 8), (19, 7), (15, 11)]:
        px(img, hx, hy, c("coolwhite", 5))

    # 3. Projecting mitten thumb on the left side (x=2..9, y=8..19)
    # Distinct open V-notch kept transparent at x=6..7, y=8..10 so thumb silhouette reads cleanly
    thumb_rows = {
        8: (3, 5),
        9: (2, 6),
        10: (2, 6),
        11: (2, 7),
        12: (2, 8),
        13: (2, 9),
        14: (3, 9),
        15: (3, 9),
        16: (4, 9),
        17: (5, 9),
        18: (6, 9),
        19: (7, 9),
    }
    for y, (x1, x2) in thumb_rows.items():
        for x in range(x1, x2 + 1):
            is_border = (
                y == 8
                or x == x1
                or (y == 9 and x in (2, 6))
                or (y == 10 and x == 6)
                or (y == 11 and x == 7)
                or (y == 12 and x == 8)
                or (y >= 16 and x == x1)
                or (y == 19 and x in (7, 8))
            )
            if is_border:
                px(img, x, y, c("coolwhite", 0))
            elif y <= 11:
                # 3/4 top plane of projecting thumb
                px(img, x, y, c("white", 6) if x <= 4 else c("coolwhite", 5))
            elif y <= 14:
                px(img, x, y, c("coolwhite", 4) if x <= 5 else c("coolwhite", 3))
            elif y <= 16:
                px(img, x, y, c("coolwhite", 3) if x <= 6 else c("coolwhite", 2))
            else:
                px(img, x, y, c("coolwhite", 1))

    # Crease where thumb joins main snow chair body
    px(img, 8, 13, c("coolwhite", 1))
    px(img, 8, 14, c("coolwhite", 2))

    # 4. Seat top plane (x=7..27, y=14..22) in 3/4 top-down view
    for y in range(14, 23):
        x1 = 8 if y == 14 else 7
        x2 = 26 if y in (14, 22) else 27
        for x in range(x1, x2 + 1):
            if x == x1 or x == x2:
                px(img, x, y, c("coolwhite", 0))
            elif y == 14:
                # Back junction between backrest and seat top
                if x >= 24:
                    px(img, x, y, c("coolwhite", 2))
                else:
                    px(img, x, y, c("coolwhite", 3))
            else:
                # Snowy horizontal seat rim around the hollow
                if x <= 17 and y <= 21:
                    px(img, x, y, c("white", 6))
                elif x <= 23:
                    px(img, x, y, c("coolwhite", 5))
                else:
                    px(img, x, y, c("coolwhite", 4))

    # 5. Blue hollow scooped into the seat (x=10..24, y=15..20)
    hollow_rows = {
        15: (12, 22),
        16: (10, 24),
        17: (10, 24),
        18: (10, 24),
        19: (10, 24),
        20: (12, 22),
    }
    for y, (x1, x2) in hollow_rows.items():
        for x in range(x1, x2 + 1):
            # Soft snowy-icy bevel rim around the carved scoop
            is_rim = (
                (y == 15)
                or (y == 20)
                or (x == x1)
                or (x == x2)
                or (y == 16 and x in (10, 24))
                or (y == 19 and x in (10, 24))
            )
            if is_rim:
                if y == 15 or x == x1:
                    px(img, x, y, c("tile", 3))
                elif y == 20:
                    px(img, x, y, c("blue", 5))
                else:
                    px(img, x, y, c("tile", 5))
            else:
                # Concave lighting: top-left inner wall shaded, bottom-right inner basin lit
                if y == 16 and x <= 19:
                    px(img, x, y, c("blue", 2))
                elif y == 16 or (y == 17 and x <= 16):
                    px(img, x, y, c("blue", 3))
                elif y == 17 or (y == 18 and x <= 14):
                    px(img, x, y, c("blue", 4))
                else:
                    px(img, x, y, c("blue", 5))

    # Crisp snow highlight along the front lip below the blue scoop (y=21)
    hline(img, 9, 20, 21, c("white", 6))
    hline(img, 21, 25, 21, c("coolwhite", 5))

    # 6. Front vertical face of packed-snow seat & sculpted mitten-cuff base (y=22..29, x=7..27)
    for y in range(22, 29):
        for x in range(7, 28):
            if x in (7, 27):
                px(img, x, y, c("coolwhite", 0))
            elif y == 22:
                px(img, x, y, c("coolwhite", 4) if x <= 18 else c("coolwhite", 3))
            elif y in (23, 24):
                if x <= 13:
                    px(img, x, y, c("coolwhite", 4) if y == 23 else c("coolwhite", 3))
                elif x <= 22:
                    px(img, x, y, c("coolwhite", 3) if y == 23 else c("coolwhite", 2))
                else:
                    px(img, x, y, c("coolwhite", 1))
            elif y == 25:
                # Carved horizontal cuff groove around base
                px(img, x, y, c("coolwhite", 2) if x <= 18 else c("coolwhite", 1))
            elif y == 26:
                # Puffy packed-snow cuff upper roll
                if x <= 16:
                    px(img, x, y, c("coolwhite", 4))
                elif x <= 23:
                    px(img, x, y, c("coolwhite", 3))
                else:
                    px(img, x, y, c("coolwhite", 2))
            elif y == 27:
                px(img, x, y, c("coolwhite", 2) if x <= 20 else c("coolwhite", 1))
            elif y == 28:
                px(img, x, y, c("coolwhite", 1))

    # Bottom snow outline (y=28 corners & y=29 base)
    px(img, 7, 28, c("coolwhite", 0))
    px(img, 27, 28, c("coolwhite", 0))
    hline(img, 8, 26, 29, c("coolwhite", 0))

    # Vertical rib indents on the carved snow cuff & packed snow texture
    for rx in (11, 15, 19, 23):
        px(img, rx, 26, c("coolwhite", 2) if rx < 20 else c("coolwhite", 1))
        px(img, rx, 27, c("coolwhite", 1))
    px(img, 10, 23, c("white", 6))
    px(img, 11, 23, c("coolwhite", 5))
    px(img, 17, 24, c("coolwhite", 1))
    px(img, 18, 24, c("coolwhite", 1))

    return img


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-yule-log-candle", (32, 32), draw_yule_log_candle()),
        ("fa-snowdrop-clump", (32, 16), draw_snowdrop_clump()),
        ("fa-mitten-shaped-snow-seat", (32, 32), draw_mitten_snow_seat()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_image(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()