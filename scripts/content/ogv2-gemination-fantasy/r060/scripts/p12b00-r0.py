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


PALETTE = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE_HEX.items()}
VALID_RGBS = {(r, g, b) for cols in PALETTE.values() for (r, g, b, _) in cols}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE[ramp][idx]


def put(px, w: int, h: int, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    if 0 <= x < w and 0 <= y < h:
        px[x, y] = rgba


def hline(px, w: int, h: int, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put(px, w, h, x, y, rgba)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"Expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"Expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"Non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(f"Color {(r, g, b)} at ({x}, {y}) is not in locked palette")


def draw_split_dye_log() -> Image.Image:
    """32x16 upright short cut dye-wood log showing deep red heartwood with concentric tree rings,
    grey-brown furrowed bark on the upright cylinder sides, a split V-notch, and wood chips at base."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()
    draw = ImageDraw.Draw(img)

    # Contact shadows (opaque dark ramp shades)
    draw.rectangle([7, 14, 23, 15], fill=col("asphalt", 0))
    hline(px, w, h, 6, 7, 14, col("asphalt", 1))
    hline(px, w, h, 23, 24, 14, col("asphalt", 1))
    put(px, w, h, 7, 15, col("asphalt", 1))
    put(px, w, h, 23, 15, col("asphalt", 1))

    # Contact shadow under left & right wood chips
    hline(px, w, h, 1, 5, 14, col("asphalt", 0))
    hline(px, w, h, 25, 30, 14, col("asphalt", 0))
    hline(px, w, h, 26, 29, 15, col("asphalt", 1))

    # Upright short log cylinder body (x=6..24), grey-brown vertical bark plates
    y_top_col = {
        6: 3, 7: 2, 8: 1, 9: 1, 10: 1, 11: 1, 12: 1, 13: 1, 14: 1,
        15: 1, 16: 1, 17: 1, 18: 1, 19: 1, 20: 1, 21: 1, 22: 1, 23: 2, 24: 3,
    }
    y_bot_col = {
        6: 11, 7: 12, 8: 13, 9: 13, 10: 14, 11: 14, 12: 14, 13: 14, 14: 14,
        15: 14, 16: 14, 17: 14, 18: 14, 19: 14, 20: 13, 21: 13, 22: 13, 23: 12, 24: 11,
    }

    # Base vertical bark shading per column (lit from top-left, shaded right/bottom)
    bark_cols = {
        6: (col("wood", 0), col("wood", 0)),
        7: (col("stone", 4), col("stone", 3)),
        8: (col("stone", 4), col("stone", 3)),
        9: (col("soil", 3), col("stone", 2)),
        10: (col("stone", 1), col("wood", 1)),   # vertical bark furrow
        11: (col("stone", 4), col("stone", 3)),  # lit bark ridge
        12: (col("stone", 3), col("stone", 2)),
        13: (col("soil", 3), col("soil", 2)),
        14: (col("stone", 1), col("wood", 1)),   # vertical bark furrow
        15: (col("stone", 3), col("stone", 2)),  # mid bark plate
        16: (col("stone", 2), col("soil", 2)),
        17: (col("stone", 2), col("stone", 1)),
        18: (col("stone", 1), col("wood", 1)),
        19: (col("stone", 2), col("stone", 1)),
        20: (col("soil", 2), col("stone", 1)),
        21: (col("wood", 1), col("wood", 0)),    # deep shaded furrow
        22: (col("stone", 1), col("wood", 1)),
        23: (col("wood", 1), col("wood", 0)),
        24: (col("wood", 0), col("wood", 0)),
    }

    for x in range(6, 25):
        yt, yb = y_top_col[x], y_bot_col[x]
        upper_c, lower_c = bark_cols[x]
        mid_y = (yt + yb) // 2 + 1
        for y in range(yt, yb):
            put(px, w, h, x, y, upper_c if y <= mid_y else lower_c)
        put(px, w, h, x, yb, col("wood", 0))

    # Add horizontal bark plate checks/knots for unmistakable rugged tree bark texture
    put(px, w, h, 8, 9, col("soil", 3))
    put(px, w, h, 10, 8, col("wood", 0))
    put(px, w, h, 10, 11, col("wood", 0))
    put(px, w, h, 12, 10, col("stone", 1))
    put(px, w, h, 14, 9, col("wood", 0))
    put(px, w, h, 14, 12, col("wood", 0))
    put(px, w, h, 15, 11, col("soil", 2))
    put(px, w, h, 19, 10, col("wood", 1))
    put(px, w, h, 22, 8, col("stone", 2))

    # Top cut face (y=0..6, x=6..24): grey-brown bark rim, thin sapwood ring,
    # and deep red heartwood with two concentric elliptical tree rings + dark pith
    # Row y=0: back bark outline
    hline(px, w, h, 10, 15, 0, col("stone", 1))
    hline(px, w, h, 16, 20, 0, col("wood", 0))

    # Row y=1
    put(px, w, h, 8, 1, col("stone", 1))
    put(px, w, h, 9, 1, col("cedar", 5))
    put(px, w, h, 10, 1, col("maple", 4))
    put(px, w, h, 11, 1, col("maple", 4))
    hline(px, w, h, 12, 18, 1, col("maple", 1))  # outer dark growth ring
    put(px, w, h, 19, 1, col("maple", 3))
    put(px, w, h, 20, 1, col("maple", 2))
    put(px, w, h, 21, 1, col("cedar", 3))
    put(px, w, h, 22, 1, col("wood", 0))

    # Row y=2
    put(px, w, h, 7, 2, col("stone", 1))
    put(px, w, h, 8, 2, col("cedar", 5))
    put(px, w, h, 9, 2, col("maple", 4))
    put(px, w, h, 10, 2, col("maple", 4))
    put(px, w, h, 11, 2, col("maple", 1))        # outer dark growth ring
    put(px, w, h, 12, 2, col("red", 4))          # lit garnet wood highlight
    put(px, w, h, 13, 2, col("maple", 4))
    hline(px, w, h, 14, 16, 2, col("maple", 1))  # inner dark growth ring
    put(px, w, h, 17, 2, col("maple", 3))
    put(px, w, h, 18, 2, col("maple", 3))
    put(px, w, h, 19, 2, col("maple", 1))        # outer dark growth ring
    put(px, w, h, 20, 2, col("maple", 3))
    put(px, w, h, 21, 2, col("maple", 2))
    put(px, w, h, 22, 2, col("cedar", 3))
    put(px, w, h, 23, 2, col("wood", 0))

    # Row y=3 (widest row with central dark pith at x=15)
    put(px, w, h, 6, 3, col("wood", 0))
    put(px, w, h, 7, 3, col("cedar", 5))
    put(px, w, h, 8, 3, col("maple", 4))
    put(px, w, h, 9, 3, col("maple", 4))
    put(px, w, h, 10, 3, col("maple", 1))        # outer dark growth ring
    put(px, w, h, 11, 3, col("red", 4))
    put(px, w, h, 12, 3, col("maple", 4))
    put(px, w, h, 13, 3, col("maple", 1))        # inner dark growth ring
    put(px, w, h, 14, 3, col("maple", 4))
    put(px, w, h, 15, 3, col("maple", 0))        # center heartwood pith
    put(px, w, h, 16, 3, col("maple", 3))
    put(px, w, h, 17, 3, col("maple", 1))        # inner dark growth ring
    put(px, w, h, 18, 3, col("maple", 3))
    put(px, w, h, 19, 3, col("maple", 3))
    put(px, w, h, 20, 3, col("maple", 1))        # outer dark growth ring
    put(px, w, h, 21, 3, col("maple", 2))
    put(px, w, h, 22, 3, col("maple", 2))
    put(px, w, h, 23, 3, col("cedar", 3))
    put(px, w, h, 24, 3, col("wood", 0))

    # Row y=4
    put(px, w, h, 7, 4, col("stone", 3))
    put(px, w, h, 8, 4, col("cedar", 4))
    put(px, w, h, 9, 4, col("maple", 3))
    put(px, w, h, 10, 4, col("maple", 3))
    put(px, w, h, 11, 4, col("maple", 1))        # outer dark growth ring
    put(px, w, h, 12, 4, col("maple", 4))
    put(px, w, h, 13, 4, col("maple", 3))
    hline(px, w, h, 14, 16, 4, col("maple", 1))  # inner dark growth ring
    put(px, w, h, 17, 4, col("maple", 0))        # radial split line start
    put(px, w, h, 18, 4, col("maple", 3))
    put(px, w, h, 19, 4, col("maple", 1))        # outer dark growth ring
    put(px, w, h, 20, 4, col("maple", 2))
    put(px, w, h, 21, 4, col("maple", 2))
    put(px, w, h, 22, 4, col("cedar", 2))
    put(px, w, h, 23, 4, col("stone", 1))

    # Row y=5
    put(px, w, h, 8, 5, col("stone", 4))
    put(px, w, h, 9, 5, col("cedar", 4))
    put(px, w, h, 10, 5, col("maple", 3))
    put(px, w, h, 11, 5, col("maple", 3))
    hline(px, w, h, 12, 16, 5, col("maple", 1))  # outer dark growth ring
    put(px, w, h, 17, 5, col("maple", 0))        # split V-notch cut
    put(px, w, h, 18, 5, col("maple", 3))
    put(px, w, h, 19, 5, col("maple", 2))
    put(px, w, h, 20, 5, col("maple", 2))
    put(px, w, h, 21, 5, col("cedar", 2))
    put(px, w, h, 22, 5, col("stone", 1))

    # Row y=6: front bark lip & V-split notch opening at x=17..18
    hline(px, w, h, 9, 12, 6, col("stone", 4))
    hline(px, w, h, 13, 16, 6, col("stone", 2))
    put(px, w, h, 17, 6, col("maple", 0))
    put(px, w, h, 18, 6, col("maple", 3))
    hline(px, w, h, 19, 21, 6, col("stone", 1))

    # Vertical split notch tapering down the front-right face (revealing red dye wood)
    put(px, w, h, 17, 7, col("maple", 0))
    put(px, w, h, 18, 7, col("maple", 3))
    put(px, w, h, 17, 8, col("maple", 1))
    put(px, w, h, 18, 8, col("cedar", 4))
    put(px, w, h, 17, 9, col("maple", 0))
    put(px, w, h, 17, 10, col("wood", 0))

    # Scattered wood chips around the base
    # Left split red/sapwood chip (x=1..5, y=11..13)
    put(px, w, h, 2, 11, col("cedar", 5))
    put(px, w, h, 3, 11, col("cedar", 4))
    put(px, w, h, 4, 11, col("maple", 4))
    put(px, w, h, 1, 12, col("wood", 0))
    put(px, w, h, 2, 12, col("maple", 4))
    put(px, w, h, 3, 12, col("maple", 3))
    put(px, w, h, 4, 12, col("maple", 2))
    put(px, w, h, 5, 12, col("maple", 0))
    hline(px, w, h, 2, 4, 13, col("maple", 0))

    # Small front-left wood chip at base (x=5..8, y=13..14)
    put(px, w, h, 6, 13, col("cedar", 5))
    put(px, w, h, 7, 13, col("cedar", 4))
    put(px, w, h, 5, 14, col("wood", 0))
    put(px, w, h, 6, 14, col("cedar", 3))
    put(px, w, h, 7, 14, col("wood", 0))

    # Right split dye-wood wedge chip (x=25..30, y=10..13)
    put(px, w, h, 26, 10, col("maple", 4))
    put(px, w, h, 27, 10, col("maple", 4))
    put(px, w, h, 28, 10, col("cedar", 5))
    put(px, w, h, 29, 10, col("cedar", 4))
    put(px, w, h, 25, 11, col("maple", 0))
    put(px, w, h, 26, 11, col("maple", 3))
    put(px, w, h, 27, 11, col("maple", 3))
    put(px, w, h, 28, 11, col("maple", 2))
    put(px, w, h, 29, 11, col("stone", 2))
    put(px, w, h, 30, 11, col("wood", 0))
    put(px, w, h, 25, 12, col("wood", 0))
    put(px, w, h, 26, 12, col("maple", 2))
    put(px, w, h, 27, 12, col("stone", 2))
    put(px, w, h, 28, 12, col("stone", 1))
    put(px, w, h, 29, 12, col("wood", 0))
    hline(px, w, h, 26, 28, 13, col("wood", 0))

    # Small red wood splinter in front-right of base (x=22..24, y=13..14)
    put(px, w, h, 22, 13, col("maple", 4))
    put(px, w, h, 23, 13, col("cedar", 5))
    put(px, w, h, 22, 14, col("maple", 0))
    put(px, w, h, 23, 14, col("wood", 0))

    return img


def draw_purple_cabbage_dye_fan() -> Image.Image:
    """32x16 whole round purple cabbage head sitting upright with curling outer leaves
    and white branching veins, plus a small ceramic purple-dye bowl beside it."""
    w, h = 32, 16
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    px = img.load()

    # Ground contact shadows (opaque dark ramp shades)
    hline(px, w, h, 3, 18, 14, col("ink", 0))
    hline(px, w, h, 5, 16, 15, col("ink", 0))
    put(px, w, h, 4, 15, col("asphalt", 1))
    put(px, w, h, 17, 15, col("asphalt", 1))

    hline(px, w, h, 22, 29, 14, col("ink", 0))
    hline(px, w, h, 23, 28, 15, col("asphalt", 0))

    # 1. Back-left and back-right outer leaf tips peeking behind the round head
    for y, (x0, x1) in [(2, (3, 5)), (3, (2, 6)), (4, (2, 6)), (5, (2, 6))]:
        for x in range(x0, x1 + 1):
            c = col("ink", 0) if (x == x0 or y == 2) else col("rooftile", 1)
            put(px, w, h, x, y, c)
    put(px, w, h, 3, 3, col("pink", 2))
    put(px, w, h, 4, 3, col("white", 1))
    put(px, w, h, 3, 4, col("pink", 1))

    for y, (x0, x1) in [(2, (16, 18)), (3, (15, 19)), (4, (15, 19)), (5, (15, 19))]:
        for x in range(x0, x1 + 1):
            c = col("ink", 0) if (x == x1 or y == 2) else col("ink", 2)
            put(px, w, h, x, y, c)
    put(px, w, h, 17, 3, col("concrete", 2))
    put(px, w, h, 18, 3, col("pink", 1))
    put(px, w, h, 18, 4, col("rooftile", 1))

    # 2. Central round upright purple cabbage head (x=5..16, y=0..10)
    globe_spans = {
        0: (8, 13),
        1: (6, 15),
        2: (5, 16),
        3: (5, 16),
        4: (5, 16),
        5: (5, 16),
        6: (5, 16),
        7: (5, 16),
        8: (5, 16),
        9: (6, 15),
        10: (7, 14),
    }
    for y, (x0, x1) in globe_spans.items():
        for x in range(x0, x1 + 1):
            if y == 0 or y == 10 or x == x0 or x == x1:
                # Dark outline (slightly lighter violet on top-left edge)
                if x <= 10 and y <= 4:
                    put(px, w, h, x, y, col("ink", 1))
                else:
                    put(px, w, h, x, y, col("ink", 0))
            else:
                # 3D spherical cool-purple volume shading (top-left light)
                dx = (x - 8.5) / 5.5
                dy = (y - 3.5) / 5.0
                d = math.hypot(dx, dy)
                if d < 0.48:
                    put(px, w, h, x, y, col("pink", 2))
                elif d < 0.85:
                    put(px, w, h, x, y, col("pink", 1) if (x + y) % 2 == 0 else col("concrete", 1))
                elif d < 1.25:
                    put(px, w, h, x, y, col("rooftile", 1))
                else:
                    put(px, w, h, x, y, col("ink", 2))

    # Waxy cool-lavender highlight & wrapped overlapping crown leaf seams on the round head
    put(px, w, h, 8, 2, col("white", 2))
    put(px, w, h, 9, 2, col("white", 1))
    put(px, w, h, 7, 3, col("white", 1))

    # Crown leaf overlap seam 1 (top-right fold)
    for x, y in [(10, 2), (11, 2), (12, 3), (13, 4), (14, 5)]:
        put(px, w, h, x, y, col("ink", 1))
    for x, y in [(10, 1), (11, 1), (12, 2), (13, 3)]:
        put(px, w, h, x, y, col("concrete", 2))

    # Crown leaf overlap seam 2 (arching across top-center)
    for x, y in [(7, 5), (8, 4), (9, 3), (10, 3), (11, 4), (12, 5)]:
        put(px, w, h, x, y, col("ink", 1))
    for x, y in [(8, 5), (9, 4), (10, 4), (11, 5)]:
        put(px, w, h, x, y, col("pink", 2))
    put(px, w, h, 9, 4, col("white", 3))
    put(px, w, h, 9, 5, col("white", 2))

    # Crown leaf overlap seam 3 (mid-front tight wrap)
    for x, y in [(7, 7), (8, 7), (9, 6), (10, 6), (11, 7), (12, 7), (13, 7)]:
        put(px, w, h, x, y, col("ink", 0))
    for x, y in [(8, 6), (9, 5), (10, 5), (11, 6), (12, 6)]:
        put(px, w, h, x, y, col("pink", 1))

    # 3. Left outer leaf curling open with white branching vein (x=1..7, y=5..13)
    left_leaf = {
        5: (2, 4),
        6: (1, 5),
        7: (1, 6),
        8: (1, 6),
        9: (1, 7),
        10: (2, 7),
        11: (2, 7),
        12: (3, 7),
        13: (4, 7),
    }
    for y, (x0, x1) in left_leaf.items():
        for x in range(x0, x1 + 1):
            if x == x0 or y == 13 or (y == 5 and x == 2):
                put(px, w, h, x, y, col("ink", 0))
            elif x == x1 and y <= 10:
                put(px, w, h, x, y, col("ink", 1))  # crease against inner head
            elif x <= x0 + 1 and y <= 9:
                put(px, w, h, x, y, col("pink", 2))  # thick curled outer rim
            else:
                put(px, w, h, x, y, col("pink", 1) if y <= 9 else col("rooftile", 1))
    # Ruffled highlight & white vein on left outer leaf
    put(px, w, h, 3, 5, col("white", 2))
    put(px, w, h, 2, 6, col("white", 1))
    for x, y, c in [
        (6, 12, col("white", 5)),
        (5, 11, col("white", 5)),
        (4, 10, col("white", 3)),
        (4, 9, col("white", 3)),
        (3, 8, col("white", 2)),
        (5, 9, col("white", 2)),
    ]:
        put(px, w, h, x, y, c)

    # 4. Right outer leaf curling open with white branching vein (x=14..20, y=5..13)
    right_leaf = {
        5: (17, 19),
        6: (16, 20),
        7: (15, 20),
        8: (15, 20),
        9: (14, 20),
        10: (14, 19),
        11: (14, 19),
        12: (14, 18),
        13: (14, 17),
    }
    for y, (x0, x1) in right_leaf.items():
        for x in range(x0, x1 + 1):
            if x == x1 or y == 13 or (y == 5 and x == 19):
                put(px, w, h, x, y, col("ink", 0))
            elif x == x0 and y <= 10:
                put(px, w, h, x, y, col("ink", 0))  # shadow crease against inner head
            elif x >= x1 - 1 and y <= 9:
                put(px, w, h, x, y, col("concrete", 2))  # curled outer rim
            else:
                put(px, w, h, x, y, col("rooftile", 1) if y <= 9 else col("ink", 2))
    put(px, w, h, 18, 5, col("pink", 2))
    put(px, w, h, 19, 6, col("pink", 2))
    for x, y, c in [
        (15, 12, col("white", 4)),
        (16, 11, col("white", 4)),
        (17, 10, col("white", 3)),
        (17, 9, col("white", 2)),
        (18, 8, col("white", 1)),
        (16, 9, col("white", 1)),
    ]:
        put(px, w, h, x, y, c)

    # 5. Front-center cupped outer leaf with thick curled rim & prominent white branching veins
    front_leaf = {
        8: (8, 13),
        9: (6, 15),
        10: (6, 15),
        11: (6, 15),
        12: (6, 15),
        13: (7, 14),
        14: (8, 13),
    }
    for y, (x0, x1) in front_leaf.items():
        for x in range(x0, x1 + 1):
            if y == 14 or (y == 13 and (x == 7 or x == 14)) or ((x == 6 or x == 15) and y >= 10):
                put(px, w, h, x, y, col("ink", 0))
            elif y == 8 or (y == 9 and (x <= 7 or x >= 14)):
                put(px, w, h, x, y, col("ink", 0))  # deep pocket behind curled front leaf
            else:
                put(px, w, h, x, y, col("pink", 1) if x <= 10 else col("rooftile", 1))

    # Ruffled front leaf lip curling forward
    for x, y, c in [
        (7, 10, col("pink", 2)),
        (8, 9, col("white", 2)),
        (9, 9, col("pink", 2)),
        (10, 9, col("pink", 2)),
        (11, 9, col("pink", 2)),
        (12, 9, col("pink", 2)),
        (13, 9, col("concrete", 2)),
        (14, 10, col("pink", 1)),
    ]:
        put(px, w, h, x, y, c)

    # Prominent white central midrib and branching veins on front leaf
    for x, y, c in [
        (10, 13, col("white", 6)),
        (11, 13, col("white", 5)),
        (10, 12, col("white", 6)),
        (11, 12, col("white", 4)),
        (10, 11, col("white", 5)),
        (11, 10, col("white", 3)),
        (9, 11, col("white", 4)),
        (8, 10, col("white", 3)),
        (12, 11, col("white", 3)),
        (13, 10, col("white", 2)),
    ]:
        put(px, w, h, x, y, c)

    # 6. Small stoneware dye bowl beside the cabbage (x=21..30, y=6..14)
    # Row y=6: back rim outline
    hline(px, w, h, 23, 28, 6, col("cream", 0))

    # Row y=7: upper rim & purple cabbage dye liquid with specular glint
    put(px, w, h, 21, 7, col("cream", 0))
    put(px, w, h, 22, 7, col("cream", 5))
    put(px, w, h, 23, 7, col("white", 5))        # liquid surface glint
    put(px, w, h, 24, 7, col("pink", 2))
    put(px, w, h, 25, 7, col("rooftile", 1))
    put(px, w, h, 26, 7, col("navy", 3))
    put(px, w, h, 27, 7, col("ink", 2))
    put(px, w, h, 28, 7, col("ink", 1))
    put(px, w, h, 29, 7, col("cream", 3))
    put(px, w, h, 30, 7, col("cream", 0))

    # Row y=8: lower pool of rich purple-violet dye
    put(px, w, h, 21, 8, col("cream", 0))
    put(px, w, h, 22, 8, col("cream", 5))
    put(px, w, h, 23, 8, col("pink", 1))
    put(px, w, h, 24, 8, col("pink", 1))
    put(px, w, h, 25, 8, col("rooftile", 1))
    put(px, w, h, 26, 8, col("navy", 2))
    put(px, w, h, 27, 8, col("ink", 1))
    put(px, w, h, 28, 8, col("ink", 1))
    put(px, w, h, 29, 8, col("cream", 2))
    put(px, w, h, 30, 8, col("cream", 0))

    # Row y=9: front ceramic rim with a tiny purple dye drip at x=26
    put(px, w, h, 21, 9, col("cream", 0))
    put(px, w, h, 22, 9, col("cream", 4))
    hline(px, w, h, 23, 25, 9, col("cream", 5))
    put(px, w, h, 26, 9, col("pink", 1))         # purple dye drip over lip
    hline(px, w, h, 27, 28, 9, col("cream", 3))
    put(px, w, h, 29, 9, col("cream", 2))
    put(px, w, h, 30, 9, col("cream", 0))

    # Row y=10: bowl upper front wall
    put(px, w, h, 21, 10, col("cream", 0))
    put(px, w, h, 22, 10, col("cream", 4))
    hline(px, w, h, 23, 24, 10, col("cream", 5))
    put(px, w, h, 25, 10, col("cream", 4))
    put(px, w, h, 26, 10, col("rooftile", 1))    # dye drip tip
    hline(px, w, h, 27, 28, 10, col("cream", 2))
    put(px, w, h, 29, 10, col("cream", 1))
    put(px, w, h, 30, 10, col("cream", 0))

    # Row y=11: bowl mid body
    put(px, w, h, 21, 11, col("cream", 0))
    put(px, w, h, 22, 11, col("cream", 3))
    hline(px, w, h, 23, 24, 11, col("cream", 4))
    hline(px, w, h, 25, 26, 11, col("cream", 3))
    hline(px, w, h, 27, 28, 11, col("cream", 2))
    put(px, w, h, 29, 11, col("cream", 1))
    put(px, w, h, 30, 11, col("cream", 0))

    # Row y=12: bowl lower curve
    put(px, w, h, 22, 12, col("cream", 0))
    hline(px, w, h, 23, 24, 12, col("cream", 3))
    hline(px, w, h, 25, 26, 12, col("cream", 2))
    hline(px, w, h, 27, 28, 12, col("cream", 1))
    put(px, w, h, 29, 12, col("cream", 0))

    # Row y=13: bowl foot
    put(px, w, h, 23, 13, col("cream", 0))
    hline(px, w, h, 24, 25, 13, col("cream", 2))
    hline(px, w, h, 26, 27, 13, col("cream", 1))
    put(px, w, h, 28, 13, col("cream", 0))

    # Row y=14: bowl base outline
    hline(px, w, h, 24, 27, 14, col("cream", 0))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise ValueError("Usage: python script.py <output_dir>")
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-split-dye-log", (32, 16), draw_split_dye_log()),
        ("fa-purple-cabbage-dye-fan", (32, 16), draw_purple_cabbage_dye_fan()),
    ]

    for sprite_id, size, img in sprites:
        validate_sprite(img, size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()