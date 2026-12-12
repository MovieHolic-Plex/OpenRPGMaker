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


def hex_to_rgb(h: str) -> tuple[int, int, int]:
    v = h.lstrip("#")
    return (int(v[0:2], 16), int(v[2:4], 16), int(v[4:6], 16))


PALETTE_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in shades]
    for name, shades in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for shades in PALETTE_HEX.values() for c in shades
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE_RGBA[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= y < img.height:
        lo = max(0, min(x0, x1))
        hi = min(img.width - 1, max(x0, x1))
        for x in range(lo, hi + 1):
            img.putpixel((x, y), color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width:
        lo = max(0, min(y0, y1))
        hi = min(img.height - 1, max(y0, y1))
        for y in range(lo, hi + 1):
            img.putpixel((x, y), color)


def rect(img: Image.Image, x0: int, y0: int, x1: int, y1: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def draw_bread_bearer() -> Image.Image:
    """32x48: Terracotta baker statue holding broad round loaf above one shoulder,
    flared apron joining both feet to a square stone plinth."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    rng = random.Random(101)

    # 1. Soft opaque contact shadow under the square stone plinth
    hline(img, 6, 26, 47, C("asphalt", 1))
    hline(img, 4, 28, 46, C("asphalt", 1))
    hline(img, 5, 27, 46, C("asphalt", 0))
    hline(img, 3, 29, 45, C("asphalt", 1))
    hline(img, 3, 4, 44, C("asphalt", 1))
    vline(img, 28, 37, 45, C("asphalt", 0))
    vline(img, 29, 38, 44, C("asphalt", 1))

    # 2. Square stone plinth in 3/4 top-down (top plane y=34..39, front face y=40..45)
    hline(img, 5, 26, 34, C("stone", 0))
    for y in range(35, 40):
        px(img, 4, y, C("stone", 0))
        px(img, 27, y, C("stone", 0))
        hline(img, 5, 15, y, C("stone", 5))
        hline(img, 16, 22, y, C("stone", 4))
        hline(img, 23, 26, y, C("stone", 3))

    # Plinth top bevel highlights and cast statue shadow
    hline(img, 5, 18, 35, C("stone", 6))
    hline(img, 19, 24, 35, C("stone", 5))
    vline(img, 5, 35, 39, C("stone", 6))
    hline(img, 5, 16, 39, C("stone", 6))
    hline(img, 17, 23, 39, C("stone", 5))
    hline(img, 24, 26, 39, C("stone", 3))
    rect(img, 24, 36, 26, 38, C("stone", 2))
    px(img, 25, 37, C("stone", 1))
    px(img, 6, 37, C("stone", 4))
    px(img, 7, 37, C("stone", 3))

    # Plinth front face with carved recessed panel & masonry joints
    vline(img, 4, 40, 45, C("stone", 0))
    vline(img, 27, 40, 45, C("stone", 0))
    hline(img, 5, 15, 40, C("stone", 2))
    hline(img, 16, 26, 40, C("stone", 1))

    rect(img, 5, 41, 6, 43, C("stone", 4))
    vline(img, 5, 41, 43, C("stone", 5))
    vline(img, 7, 41, 43, C("stone", 1))
    rect(img, 8, 41, 14, 43, C("stone", 3))
    vline(img, 15, 41, 43, C("stone", 1))
    rect(img, 16, 41, 22, 43, C("stone", 2))
    hline(img, 8, 14, 41, C("stone", 2))
    hline(img, 16, 22, 41, C("stone", 1))
    hline(img, 8, 14, 43, C("stone", 4))
    vline(img, 23, 41, 43, C("stone", 1))
    rect(img, 24, 41, 25, 43, C("stone", 2))
    vline(img, 26, 41, 43, C("stone", 1))

    hline(img, 5, 14, 44, C("stone", 4))
    hline(img, 15, 22, 44, C("stone", 3))
    hline(img, 23, 26, 44, C("stone", 1))
    hline(img, 4, 27, 45, C("stone", 0))

    # Subtle seeded stone grain
    for _ in range(3):
        gx = rng.randint(8, 21)
        gy = rng.randint(41, 42)
        px(img, gx, gy, C("stone", 2))

    # 3. Viewer-right terracotta arm resting hand on hip (counterbalancing loaf)
    hline(img, 21, 23, 16, C("brick", 0))
    hline(img, 21, 23, 17, C("brick", 3))
    px(img, 24, 17, C("brick", 0))
    px(img, 22, 18, C("brick", 4))
    hline(img, 23, 24, 18, C("brick", 3))
    px(img, 25, 18, C("brick", 0))
    px(img, 23, 19, C("brick", 0))
    px(img, 24, 19, C("brick", 4))
    px(img, 25, 19, C("brick", 3))
    px(img, 26, 19, C("brick", 0))
    px(img, 23, 20, C("brick", 0))
    px(img, 24, 20, C("brick", 3))
    px(img, 25, 20, C("brick", 4))
    px(img, 26, 20, C("brick", 2))
    px(img, 27, 20, C("brick", 0))
    px(img, 22, 21, C("brick", 0))
    hline(img, 23, 24, 21, C("brick", 4))
    px(img, 25, 21, C("brick", 2))
    px(img, 26, 21, C("brick", 1))
    px(img, 27, 21, C("brick", 0))
    hline(img, 22, 23, 22, C("brick", 3))
    hline(img, 24, 25, 22, C("brick", 1))
    px(img, 26, 22, C("brick", 0))
    hline(img, 22, 25, 23, C("brick", 0))

    # 4. Terracotta torso & slip-clay apron bib
    hline(img, 10, 21, 15, C("brick", 0))
    for y in range(16, 22):
        px(img, 9, y, C("brick", 0))
        px(img, 22, y, C("brick", 0))
        px(img, 10, y, C("brick", 5))
        hline(img, 11, 12, y, C("brick", 4))
        hline(img, 13, 19, y, C("brick", 3))
        px(img, 20, y, C("brick", 3))
        px(img, 21, y, C("brick", 2))

    # Apron shoulder straps and chest bib
    vline(img, 13, 16, 17, C("cedar", 5))
    vline(img, 19, 16, 17, C("cedar", 3))
    vline(img, 13, 18, 21, C("cedar", 5))
    rect(img, 14, 18, 16, 21, C("cedar", 4))
    rect(img, 17, 18, 18, 21, C("cedar", 3))
    vline(img, 19, 18, 21, C("cedar", 2))
    hline(img, 14, 18, 18, C("cedar", 5))

    # 5. Waist sash & flared apron skirt joining both feet to the plinth
    px(img, 10, 22, C("cedar", 0))
    hline(img, 11, 15, 22, C("cedar", 6))
    hline(img, 16, 19, 22, C("cedar", 5))
    hline(img, 20, 21, 22, C("cedar", 3))
    px(img, 22, 22, C("cedar", 0))

    px(img, 10, 23, C("cedar", 0))
    hline(img, 11, 15, 23, C("cedar", 4))
    hline(img, 16, 19, 23, C("cedar", 3))
    hline(img, 20, 21, 23, C("cedar", 2))
    px(img, 22, 23, C("cedar", 0))

    apron_spans = {
        24: (10, 22),
        25: (10, 22),
        26: (9, 23),
        27: (9, 23),
        28: (8, 23),
        29: (8, 24),
        30: (8, 24),
        31: (7, 24),
        32: (7, 24),
        33: (7, 25),
        34: (6, 25),
        35: (6, 25),
        36: (6, 25),
        37: (6, 25),
    }
    for y, (xl, xr) in apron_spans.items():
        px(img, xl, y, C("cedar", 0))
        px(img, xr, y, C("cedar", 0))
        for x in range(xl + 1, xr):
            if y == 24:
                shade = 3 if x < 16 else (2 if x < 20 else 1)
            elif x == xl + 1:
                shade = 6 if y < 33 else 5
            elif x <= 12:
                shade = 5
            elif x == 13:
                shade = 2 if y < 30 else 1
            elif x == 14:
                shade = 5
            elif x in (15, 16):
                shade = 4
            elif x == 17:
                shade = 3
            elif x == 18:
                shade = 1
            elif x in (19, 20):
                shade = 3
            elif x in (21, 22):
                shade = 2
            else:
                shade = 1
            px(img, x, y, C("cedar", shade))

    # Bottom outline of flared apron resting flush on plinth top
    hline(img, 6, 25, 38, C("cedar", 0))

    # Both terracotta feet sculpted into the base of the flared apron on the plinth
    hline(img, 9, 11, 35, C("brick", 0))
    px(img, 8, 36, C("brick", 0))
    hline(img, 9, 10, 36, C("brick", 5))
    px(img, 11, 36, C("brick", 4))
    px(img, 12, 36, C("brick", 0))
    px(img, 8, 37, C("brick", 0))
    px(img, 9, 37, C("brick", 6))
    px(img, 10, 37, C("brick", 4))
    px(img, 11, 37, C("brick", 3))
    px(img, 12, 37, C("brick", 0))
    hline(img, 8, 12, 38, C("brick", 0))

    hline(img, 20, 22, 35, C("brick", 0))
    px(img, 19, 36, C("brick", 0))
    px(img, 20, 36, C("brick", 4))
    px(img, 21, 36, C("brick", 3))
    px(img, 22, 36, C("brick", 2))
    px(img, 23, 36, C("brick", 0))
    px(img, 19, 37, C("brick", 0))
    px(img, 20, 37, C("brick", 5))
    px(img, 21, 37, C("brick", 3))
    px(img, 22, 37, C("brick", 2))
    px(img, 23, 37, C("brick", 0))
    hline(img, 19, 23, 38, C("brick", 0))

    # 6. Baker statue head & 3/4 top-down cap
    hline(img, 15, 21, 5, C("cedar", 0))
    px(img, 14, 6, C("cedar", 0))
    hline(img, 15, 18, 6, C("cedar", 6))
    hline(img, 19, 21, 6, C("cedar", 5))
    px(img, 22, 6, C("cedar", 0))

    px(img, 13, 7, C("cedar", 0))
    hline(img, 14, 17, 7, C("cedar", 6))
    px(img, 18, 7, C("cedar", 4))
    hline(img, 19, 21, 7, C("cedar", 5))
    px(img, 22, 7, C("cedar", 3))
    px(img, 23, 7, C("cedar", 0))

    px(img, 13, 8, C("cedar", 0))
    hline(img, 14, 16, 8, C("cedar", 5))
    px(img, 17, 8, C("cedar", 3))
    hline(img, 18, 20, 8, C("cedar", 4))
    hline(img, 21, 22, 8, C("cedar", 2))
    px(img, 23, 8, C("cedar", 0))

    px(img, 14, 9, C("cedar", 0))
    hline(img, 15, 18, 9, C("cedar", 3))
    hline(img, 19, 21, 9, C("cedar", 2))
    px(img, 22, 9, C("cedar", 0))

    px(img, 14, 10, C("cedar", 0))
    hline(img, 15, 18, 10, C("cedar", 5))
    hline(img, 19, 21, 10, C("cedar", 4))
    px(img, 22, 10, C("cedar", 0))

    # Carved terracotta face
    px(img, 14, 11, C("brick", 0))
    px(img, 15, 11, C("brick", 5))
    hline(img, 16, 19, 11, C("brick", 4))
    hline(img, 20, 21, 11, C("brick", 3))
    px(img, 22, 11, C("brick", 0))

    px(img, 14, 12, C("brick", 0))
    px(img, 15, 12, C("brick", 5))
    px(img, 16, 12, C("brick", 0))
    px(img, 17, 12, C("brick", 4))
    px(img, 18, 12, C("brick", 6))
    px(img, 19, 12, C("brick", 3))
    px(img, 20, 12, C("brick", 0))
    px(img, 21, 12, C("brick", 2))
    px(img, 22, 12, C("brick", 0))

    px(img, 14, 13, C("brick", 0))
    hline(img, 15, 16, 13, C("brick", 5))
    px(img, 17, 13, C("brick", 4))
    px(img, 18, 13, C("brick", 6))
    hline(img, 19, 20, 13, C("brick", 3))
    px(img, 21, 13, C("brick", 2))
    px(img, 22, 13, C("brick", 0))

    px(img, 15, 14, C("brick", 0))
    px(img, 16, 14, C("brick", 4))
    hline(img, 17, 20, 14, C("brick", 2))
    px(img, 21, 14, C("brick", 0))

    px(img, 15, 15, C("brick", 0))
    hline(img, 16, 17, 15, C("brick", 4))
    hline(img, 18, 19, 15, C("brick", 3))
    px(img, 20, 15, C("brick", 0))
    hline(img, 16, 19, 16, C("brick", 2))

    # 7. Raised viewer-left terracotta arm supporting the loaf
    px(img, 4, 12, C("brick", 0))
    hline(img, 5, 8, 12, C("brick", 5))
    hline(img, 9, 10, 12, C("brick", 3))
    px(img, 11, 12, C("brick", 0))

    px(img, 3, 13, C("brick", 0))
    hline(img, 4, 6, 13, C("brick", 6))
    hline(img, 7, 8, 13, C("brick", 4))
    px(img, 9, 13, C("brick", 2))
    px(img, 10, 13, C("brick", 0))

    px(img, 3, 14, C("brick", 0))
    hline(img, 4, 5, 14, C("brick", 6))
    hline(img, 6, 7, 14, C("brick", 4))
    px(img, 8, 14, C("brick", 0))

    px(img, 3, 15, C("brick", 0))
    hline(img, 4, 5, 15, C("brick", 5))
    hline(img, 6, 7, 15, C("brick", 4))
    px(img, 8, 15, C("brick", 2))
    px(img, 9, 15, C("brick", 0))

    px(img, 3, 16, C("brick", 0))
    hline(img, 4, 6, 16, C("brick", 5))
    hline(img, 7, 9, 16, C("brick", 4))
    px(img, 10, 16, C("brick", 2))

    px(img, 4, 17, C("brick", 0))
    hline(img, 5, 7, 17, C("brick", 4))
    hline(img, 8, 10, 17, C("brick", 3))

    px(img, 5, 18, C("brick", 0))
    hline(img, 6, 8, 18, C("brick", 3))
    hline(img, 9, 10, 18, C("brick", 2))
    hline(img, 6, 9, 19, C("brick", 0))

    # 8. Broad round loaf held above the viewer-left shoulder (3/4 top-down boule)
    loaf_spans = {
        2: (5, 11),
        3: (3, 13),
        4: (2, 14),
        5: (1, 15),
        6: (1, 15),
        7: (1, 15),
        8: (1, 15),
        9: (1, 15),
        10: (2, 14),
        11: (3, 13),
        12: (5, 11),
    }
    for y, (xl, xr) in loaf_spans.items():
        if y in (2, 12):
            hline(img, xl, xr, y, C("orange", 0))
            continue
        for x in range(xl, xr + 1):
            prev_span = loaf_spans[y - 1]
            next_span = loaf_spans[y + 1]
            is_edge = (
                x == xl
                or x == xr
                or x < prev_span[0]
                or x > prev_span[1]
                or x < next_span[0]
                or x > next_span[1]
            )
            if is_edge:
                px(img, x, y, C("orange", 0))
            else:
                dist = math.hypot((x - 5.5) / 1.2, (y - 4.8))
                if y >= 10:
                    shade = 2 if x <= 7 else 1
                elif y == 9:
                    shade = 3 if x <= 7 else 2
                elif dist < 2.6:
                    shade = 5
                elif dist < 5.0:
                    shade = 4
                elif dist < 7.2:
                    shade = 3
                else:
                    shade = 2
                px(img, x, y, C("orange", shade))

    # Flour-dusted highlight & baker's score slashes on top plane of loaf
    px(img, 5, 4, C("cream", 4))
    px(img, 6, 4, C("cream", 4))
    px(img, 4, 5, C("cream", 4))

    for sx, sy in [(5, 6), (6, 5), (7, 5), (8, 4)]:
        px(img, sx, sy, C("cream", 5))
        px(img, sx, sy + 1, C("orange", 2))

    for sx, sy in [(8, 8), (9, 7), (10, 7), (11, 6)]:
        px(img, sx, sy, C("cream", 5))
        px(img, sx, sy + 1, C("orange", 2))

    return img


def draw_bellows_organ() -> Image.Image:
    """48x32: Low plum-colored hymn organ with short ivory keyboard across its top
    and wide ochre bellows projecting in thick folds from its left side."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))
    rng = random.Random(202)

    # 1. Soft opaque contact shadow under bellows and organ cabinet
    hline(img, 4, 20, 29, C("asphalt", 1))
    hline(img, 3, 20, 28, C("asphalt", 0))
    hline(img, 21, 45, 30, C("asphalt", 1))
    hline(img, 19, 46, 29, C("asphalt", 1))
    hline(img, 20, 45, 29, C("asphalt", 0))
    hline(img, 20, 45, 28, C("asphalt", 0))
    vline(img, 46, 25, 29, C("asphalt", 1))

    # 2. Wide ochre bellows projecting from left side (x=1..20, y=7..27)
    # Brass pump ring on far-left end-board
    px(img, 1, 15, C("yellow", 0))
    px(img, 1, 16, C("yellow", 4))
    px(img, 1, 17, C("yellow", 3))
    px(img, 1, 18, C("yellow", 0))

    # Plum-wood left end-board of bellows (x=2..4, y=8..27)
    rect(img, 2, 8, 4, 27, C("pink", 0))
    vline(img, 3, 9, 14, C("pink", 3))
    vline(img, 4, 9, 14, C("pink", 2))
    px(img, 3, 15, C("pink", 3))
    px(img, 4, 15, C("pink", 2))
    vline(img, 3, 16, 25, C("pink", 2))
    vline(img, 4, 16, 25, C("pink", 1))
    px(img, 3, 17, C("yellow", 4))
    px(img, 3, 23, C("yellow", 4))

    # Low plum baseboard runner beneath bellows folds
    hline(img, 3, 20, 26, C("rooftile", 1))
    hline(img, 5, 14, 26, C("pink", 1))
    hline(img, 3, 20, 27, C("pink", 0))

    # Four thick ochre accordion folds (each 4px wide: x=5..8, 9..12, 13..16, 17..20)
    for fold_idx in range(4):
        bx = 5 + fold_idx * 4
        # c0, c1 = rising lit slope & crest; c2 = falling slope; c3 = deep valley crease
        c0, c1, c2, c3 = bx, bx + 1, bx + 2, bx + 3

        # Scalloped 3/4 top outline (y=7..9)
        px(img, c0, 8, C("yellow", 0))
        px(img, c1, 7, C("yellow", 0))
        px(img, c2, 7, C("yellow", 0))
        px(img, c3, 8, C("yellow", 0))
        px(img, c3, 9, C("yellow", 0))

        # Top pleated plane (y=8..14)
        vline(img, c0, 9, 14, C("yellow", 4))
        vline(img, c1, 8, 10, C("yellow", 5))
        vline(img, c1, 11, 14, C("yellow", 4))
        vline(img, c2, 8, 11, C("yellow", 3))
        vline(img, c2, 12, 14, C("yellow", 2))
        vline(img, c3, 10, 13, C("yellow", 1))
        px(img, c3, 14, C("yellow", 0))

        # Front ridge crest of thick folds (y=15)
        px(img, c0, 15, C("yellow", 5))
        px(img, c1, 15, C("yellow", 4))
        px(img, c2, 15, C("yellow", 2))
        px(img, c3, 15, C("yellow", 0))

        # Front pleated leather face (y=16..25) with mid-height gusset pinch at y=20
        for y in range(16, 25):
            if y == 20:
                px(img, c0, y, C("yellow", 2))
                px(img, c1, y, C("yellow", 1))
                px(img, c2, y, C("orange", 1))
            elif y < 20:
                px(img, c0, y, C("yellow", 3))
                px(img, c1, y, C("yellow", 3 if y < 18 else 2))
                px(img, c2, y, C("yellow", 2 if y == 16 else 1))
            else:
                px(img, c0, y, C("yellow", 3 if y < 23 else 2))
                px(img, c1, y, C("yellow", 2) if y < 23 else C("orange", 2))
                px(img, c2, y, C("orange", 1))
            px(img, c3, y, C("yellow", 0))

        # Scalloped bottom fold shadow meeting baseboard (y=25)
        px(img, c0, 25, C("yellow", 1))
        px(img, c1, 25, C("yellow", 1))
        px(img, c2, 25, C("yellow", 0))
        px(img, c3, 25, C("yellow", 0))

    # Subtle leather texture specks on bellows
    for _ in range(4):
        lx = 5 + rng.randint(0, 3) * 4 + 1
        ly = rng.choice([12, 18, 22])
        px(img, lx, ly, C("yellow", 3))

    # 3. Low plum-colored hymn organ cabinet (x=20..45, y=4..28)
    # Top plane (y=4..14: 11px tall = 44% of organ height)
    hline(img, 21, 44, 4, C("pink", 0))
    for y in range(5, 15):
        px(img, 20, y, C("pink", 0))
        px(img, 45, y, C("pink", 0))

    # Rear top rail bevel & short recessed brass hymn-pipe mouths
    hline(img, 21, 35, 5, C("pink", 3))
    hline(img, 36, 44, 5, C("pink", 2))
    vline(img, 21, 5, 14, C("pink", 3))

    for y in (6, 7):
        hline(img, 22, 23, y, C("pink", 2))
        hline(img, 24, 41, y, C("ink", 0))
        hline(img, 42, 44, y, C("pink", 1))

    for pipe_x in range(24, 42, 2):
        px(img, pipe_x, 6, C("yellow", 4))
        px(img, pipe_x, 7, C("yellow", 2))

    # Plum cheek-blocks & dark keybed recess (y=8..13)
    hline(img, 22, 23, 8, C("pink", 2))
    hline(img, 24, 41, 8, C("darkwood", 0))
    hline(img, 42, 44, 8, C("pink", 1))

    for y in range(9, 14):
        hline(img, 22, 23, y, C("pink", 2))
        hline(img, 42, 43, y, C("pink", 1))
        px(img, 44, y, C("rooftile", 1))

    # Short ivory keyboard across the top plane (x=24..41, y=9..13)
    rect(img, 24, 9, 41, 12, C("cream", 6))
    hline(img, 24, 41, 13, C("cream", 4))

    # Natural key divider grooves
    for kx in (26, 28, 31, 33, 35, 38, 40):
        px(img, kx, 12, C("cream", 3))
        px(img, kx, 13, C("cream", 1))

    # Ebony accidental sharp keys in 2 + 3 + 2 cluster (y=9..11)
    for sx in (26, 28, 31, 33, 35, 38, 40):
        px(img, sx, 9, C("darkwood", 4))
        px(img, sx, 10, C("darkwood", 0))
        px(img, sx, 11, C("darkwood", 0))

    # Front molding edge of organ top deck (y=14)
    hline(img, 21, 23, 14, C("pink", 3))
    hline(img, 24, 38, 14, C("pink", 2))
    hline(img, 39, 44, 14, C("pink", 1))

    # Front face of low plum organ (y=15..28)
    for y in range(15, 26):
        px(img, 20, y, C("pink", 0))
        px(img, 45, y, C("pink", 0))

    # Overhang shadow under keybed lip
    hline(img, 21, 23, 15, C("rooftile", 1))
    hline(img, 24, 41, 15, C("pink", 0))
    hline(img, 42, 44, 15, C("maple", 1))

    # Cabinet front frame rails and stiles (y=16..24)
    rect(img, 21, 16, 44, 24, C("pink", 1))
    vline(img, 21, 16, 24, C("pink", 2))
    hline(img, 21, 33, 16, C("pink", 2))
    hline(img, 40, 44, 16, C("rooftile", 1))
    rect(img, 42, 16, 43, 24, C("rooftile", 1))
    vline(img, 44, 16, 24, C("maple", 1))
    hline(img, 21, 32, 24, C("pink", 2))
    hline(img, 39, 44, 24, C("rooftile", 1))

    # Three recessed temple-arch reed grilles across front chest (y=17..23)
    arches = [(24, 28), (30, 35), (37, 41)]
    for ax0, ax1 in arches:
        rect(img, ax0, 17, ax1, 23, C("ink", 0))
        px(img, ax0, 17, C("rooftile", 1))
        px(img, ax1, 17, C("rooftile", 1))
        hline(img, ax0, ax1, 23, C("pink", 2) if ax0 < 35 else C("pink", 1))
        for gx in range(ax0 + 1, ax1, 2):
            vline(img, gx, 18, 22, C("yellow", 3 if gx < 35 else 2))
            px(img, gx, 18, C("yellow", 1))

    # Dividing plum colonnettes between arches
    for cx in (29, 36):
        px(img, cx, 17, C("pink", 2))
        vline(img, cx, 18, 22, C("pink", 1))
        px(img, cx, 23, C("rooftile", 1))

    # Stepped base molding (y=25)
    hline(img, 21, 31, 25, C("pink", 2))
    hline(img, 32, 39, 25, C("pink", 1))
    hline(img, 40, 44, 25, C("rooftile", 1))

    # Carved plum bracket feet (y=26..28) & central brass pedal
    rect(img, 20, 26, 24, 28, C("pink", 0))
    hline(img, 21, 23, 26, C("pink", 2))
    hline(img, 21, 22, 27, C("pink", 1))

    rect(img, 41, 26, 45, 28, C("pink", 0))
    hline(img, 42, 44, 26, C("rooftile", 1))
    hline(img, 43, 44, 27, C("maple", 1))

    hline(img, 25, 40, 26, C("pink", 0))
    rect(img, 31, 26, 34, 28, C("yellow", 0))
    px(img, 32, 26, C("yellow", 4))
    px(img, 33, 26, C("yellow", 3))
    px(img, 32, 27, C("yellow", 3))
    px(img, 33, 27, C("yellow", 2))

    return img


def draw_butterfly_basin() -> Image.Image:
    """32x32: Four broad blue stone petals enclose a shallow pool on one stout foot,
    with the two rear petals rising above the notched front lip."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    rng = random.Random(303)

    # 1. Soft opaque contact shadow under the stout foot
    hline(img, 10, 21, 30, C("asphalt", 1))
    hline(img, 8, 23, 29, C("asphalt", 1))
    hline(img, 10, 21, 29, C("asphalt", 0))
    hline(img, 7, 24, 28, C("asphalt", 1))
    hline(img, 8, 23, 28, C("asphalt", 0))

    # 2. One stout carved blue-stone foot (x=9..22, y=20..29)
    # Cylindrical stout shaft (x=10..21, y=20..25)
    for y in range(20, 26):
        px(img, 10, y, C("blue", 0))
        px(img, 21, y, C("blue", 0))
        if y <= 21:
            hline(img, 11, 14, y, C("tile", 1))
            hline(img, 15, 20, y, C("blue", 0))
        elif y == 25:
            hline(img, 11, 14, y, C("tile", 2))
            hline(img, 15, 18, y, C("tile", 1))
            hline(img, 19, 20, y, C("blue", 0))
        else:
            px(img, 11, y, C("tile", 3))
            px(img, 12, y, C("blue", 4))
            px(img, 13, y, C("blue", 5) if y == 23 else C("blue", 4))
            hline(img, 14, 15, y, C("blue", 3))
            hline(img, 16, 17, y, C("tile", 2))
            hline(img, 18, 19, y, C("blue", 1))
            px(img, 20, y, C("tile", 0))

    # Flared torus base ring of the single stout foot (y=26..29)
    px(img, 10, 26, C("blue", 0))
    hline(img, 11, 13, 26, C("blue", 4))
    hline(img, 14, 16, 26, C("blue", 3))
    hline(img, 17, 19, 26, C("tile", 2))
    px(img, 20, 26, C("blue", 1))
    px(img, 21, 26, C("blue", 0))

    px(img, 9, 27, C("blue", 0))
    hline(img, 10, 11, 27, C("blue", 4))
    hline(img, 12, 14, 27, C("blue", 5))
    hline(img, 15, 17, 27, C("blue", 3))
    hline(img, 18, 19, 27, C("blue", 2))
    hline(img, 20, 21, 27, C("blue", 1))
    px(img, 22, 27, C("blue", 0))

    px(img, 9, 28, C("blue", 0))
    hline(img, 10, 12, 28, C("blue", 3))
    hline(img, 13, 16, 28, C("tile", 2))
    hline(img, 17, 19, 28, C("blue", 1))
    hline(img, 20, 21, 28, C("tile", 0))
    px(img, 22, 28, C("blue", 0))

    hline(img, 10, 21, 29, C("blue", 0))

    # 3. Four broad blue stone petals forming butterfly silhouette (y=2..21)
    # Row-by-row outer lobes: (left_x0, left_x1), (right_x0, right_x1) or unified span
    petal_rows: dict[int, list[tuple[int, int]]] = {
        2: [(5, 10), (21, 26)],
        3: [(3, 12), (19, 28)],
        4: [(2, 14), (17, 29)],
        5: [(2, 14), (17, 29)],
        6: [(2, 29)],
        7: [(2, 29)],
        8: [(2, 29)],
        9: [(3, 28)],
        10: [(3, 28)],
        11: [(4, 27)],  # Butterfly side wing-waist pinch
        12: [(3, 28)],  # Broad front petals flare outward
        13: [(2, 29)],
        14: [(2, 29)],
        15: [(2, 29)],
        16: [(3, 28)],
        17: [(3, 28)],
        18: [(4, 27)],
        19: [(5, 26)],
        20: [(7, 24)],
        21: [(9, 14), (17, 22)],
    }

    def in_petal(px_x: int, py_y: int) -> bool:
        spans = petal_rows.get(py_y, [])
        return any(a <= px_x <= b for a, b in spans)

    # Paint solid stone body and crisp dark-blue-stone outline first
    for y, spans in petal_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                is_outline = (
                    not in_petal(x - 1, y)
                    or not in_petal(x + 1, y)
                    or not in_petal(x, y - 1)
                    or not in_petal(x, y + 1)
                )
                if is_outline:
                    px(img, x, y, C("blue", 0))
                else:
                    # Base stone directional shading (top-left lit)
                    if y <= 11:
                        # Rising rear petals: thick top rim + concave inner wall
                        if x <= 15:
                            px(img, x, y, C("blue", 3) if y >= 6 else C("blue", 4))
                        else:
                            px(img, x, y, C("tile", 2) if x < 22 else C("blue", 3))
                    else:
                        # Broad front petals outer/front sculpted belly
                        if x <= 15:
                            shade = 4 if y <= 16 else (3 if y <= 18 else 2)
                            px(img, x, y, C("blue", shade))
                        else:
                            shade = 3 if (x <= 21 and y <= 17) else (2 if y <= 18 else 1)
                            px(img, x, y, C("blue", shade))

    # Bridge the central rear cleft at y=5..7 between the two tall rising rear petals
    hline(img, 15, 16, 5, C("blue", 0))
    px(img, 15, 6, C("tile", 1))
    px(img, 16, 6, C("blue", 4))
    px(img, 15, 7, C("tile", 1))
    px(img, 16, 7, C("tile", 3))

    # Top-left bright stone rim bevels & radial flutes on the two rising rear petals
    hline(img, 5, 10, 3, C("blue", 5))
    hline(img, 4, 5, 4, C("blue", 5))
    hline(img, 11, 12, 4, C("blue", 4))
    vline(img, 3, 4, 7, C("blue", 5))
    vline(img, 3, 8, 9, C("blue", 4))
    # Radial carved ribs inside rear-left petal
    px(img, 6, 5, C("blue", 4))
    px(img, 7, 6, C("blue", 4))
    px(img, 8, 6, C("tile", 2))
    px(img, 10, 5, C("blue", 4))
    px(img, 11, 6, C("tile", 2))

    # Rear-right rising petal top rim bevel & concave inner scoop
    hline(img, 21, 25, 3, C("blue", 4))
    px(img, 26, 3, C("tile", 4))
    hline(img, 19, 20, 4, C("blue", 4))
    hline(img, 26, 27, 4, C("tile", 4))
    vline(img, 28, 5, 8, C("tile", 3))
    px(img, 20, 6, C("blue", 2))
    px(img, 23, 5, C("tile", 3))
    px(img, 24, 6, C("blue", 3))

    # Wet darker stone waterline along base of rising rear petals (y=7..8)
    hline(img, 6, 14, 7, C("tile", 2))
    hline(img, 17, 25, 7, C("blue", 2))

    # 4. Shallow butterfly-lobed water pool enclosed inside the four petals (y=8..17)
    pool_rows: dict[int, list[tuple[int, int]]] = {
        8: [(7, 13), (18, 24)],
        9: [(6, 14), (17, 25)],
        10: [(5, 26)],
        11: [(6, 25)],
        12: [(5, 26)],
        13: [(5, 26)],
        14: [(7, 24)],
        15: [(13, 18)],  # Water funneling toward the notched front lip
        16: [(14, 17)],
        17: [(15, 16)],
    }

    for y, spans in pool_rows.items():
        for x0, x1 in spans:
            for x in range(x0, x1 + 1):
                if y == 8:
                    c = C("glass", 1) if x < 16 else C("glass", 2)
                elif y == 9:
                    c = C("glass", 2) if (x in (6, 14, 17)) else C("glass", 3)
                elif y in (10, 11):
                    c = C("glass", 3) if x < 12 else C("glass", 4)
                elif y in (12, 13):
                    c = C("glass", 4) if x < 16 else C("glass", 5)
                elif y == 14:
                    c = C("glass", 5)
                else:
                    c = C("glass", 5) if y < 17 else C("glass", 6)
                px(img, x, y, c)

    # Bridge shallow submerged ridge at y=9, x=15..16
    hline(img, 15, 16, 9, C("glass", 2))

    # Crisp water surface ripples & meniscus glints
    hline(img, 8, 11, 10, C("glass", 5))
    px(img, 9, 10, C("glass", 6))
    px(img, 10, 10, C("coolwhite", 5))
    px(img, 8, 11, C("glass", 5))

    hline(img, 20, 22, 11, C("glass", 5))
    px(img, 21, 11, C("glass", 6))

    hline(img, 14, 16, 13, C("glass", 6))
    px(img, 15, 16, C("coolwhite", 5))

    # 5. Sculpted front petals & distinct V-notched front lip (y=11..21)
    # Side wing-waist pinch indents at y=11
    px(img, 5, 11, C("tile", 1))
    px(img, 26, 11, C("blue", 1))

    # Top stone rim of front-left petal sweeping into the notched front lip
    px(img, 4, 12, C("blue", 5))
    vline(img, 3, 13, 15, C("blue", 5))
    vline(img, 4, 13, 14, C("blue", 5))
    px(img, 5, 14, C("blue", 4))
    hline(img, 5, 11, 15, C("blue", 5))
    px(img, 12, 15, C("blue", 4))

    # Top stone rim of front-right petal sweeping out from the notched front lip
    px(img, 19, 15, C("blue", 4))
    hline(img, 20, 23, 15, C("blue", 4))
    hline(img, 24, 26, 15, C("tile", 4))
    px(img, 26, 14, C("tile", 4))
    vline(img, 27, 13, 14, C("tile", 4))
    px(img, 27, 12, C("tile", 3))
    vline(img, 28, 13, 15, C("blue", 3))

    # Stepped stone bevel of the NOTCHED FRONT LIP (x=13..18, dipping to y=18 at center!)
    px(img, 13, 16, C("blue", 4))
    px(img, 14, 17, C("blue", 4))
    px(img, 15, 18, C("blue", 5))
    px(img, 16, 18, C("blue", 4))
    px(img, 17, 17, C("blue", 4))
    px(img, 18, 16, C("blue", 4))

    # Carved central cleft directly below the notched front lip separating front petals
    px(img, 15, 19, C("blue", 1))
    px(img, 16, 19, C("blue", 1))
    px(img, 15, 20, C("blue", 0))
    px(img, 16, 20, C("blue", 1))
    px(img, 15, 21, C("blue", 0))
    px(img, 16, 21, C("blue", 0))

    # Sculpted petal ribs & lower volume shading on front-left and front-right petals
    px(img, 6, 16, C("blue", 5))
    px(img, 7, 17, C("blue", 4))
    hline(img, 8, 11, 19, C("tile", 2))
    hline(img, 9, 13, 20, C("blue", 1))

    hline(img, 20, 25, 19, C("blue", 1))
    hline(img, 18, 23, 20, C("tile", 0))
    px(img, 24, 17, C("tile", 2))
    px(img, 25, 18, C("blue", 1))

    # Seeded subtle blue-stone mineral speckles
    for _ in range(3):
        sx = rng.randint(6, 11)
        sy = rng.randint(17, 18)
        px(img, sx, sy, C("tile", 3))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")

    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise ValueError("Expected output directory path in sys.argv[1]")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-temple-bread-bearer", (32, 48), draw_bread_bearer()),
        ("fa-temple-bellows-organ", (48, 32), draw_bellows_organ()),
        ("fa-temple-butterfly-basin", (32, 32), draw_butterfly_basin()),
    ]

    for sprite_id, expected_size, sprite_img in sprites:
        validate_sprite(sprite_img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        sprite_img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()