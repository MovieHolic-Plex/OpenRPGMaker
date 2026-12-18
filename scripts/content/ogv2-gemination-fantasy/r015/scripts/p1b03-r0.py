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


def put(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x0 > x1:
        x0, x1 = x1, x0
    for x in range(x0, x1 + 1):
        put(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    if y0 > y1:
        y0, y1 = y1, y0
    for y in range(y0, y1 + 1):
        put(img, x, y, color)


def in_ellipse(x: float, y: float, cx: float, cy: float, rx: float, ry: float) -> bool:
    return ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2 <= 1.0


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: color {(r, g, b)} at ({x}, {y}) not in palette")


def draw_glass_bell_cloche() -> Image.Image:
    """32x32: Clear bell dome with round glass knob covering one broad red sprout
    on a black slate disk whose front edge projects beyond the glass."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    kuro = PAL["kuro"]
    glass = PAL["glass"]
    tile = PAL["tile"]
    red = PAL["red"]
    maple = PAL["maple"]
    soil = PAL["soil"]
    ink = PAL["ink"]
    white = PAL["white"]

    # 1. Contact shadow beneath projecting black slate disk
    scx, scy, srx, sry = 15.5, 23.0, 14.2, 5.2
    for y in range(20, 32):
        for x in range(1, 31):
            if in_ellipse(x, y, scx + 0.4, scy + 3.0, srx - 0.3, sry):
                put(img, x, y, ink[0])

    # 2. Black slate disk: 2px vertical front wall + wide 3/4 top plane
    for dy in (2, 1):
        for y in range(18, 32):
            for x in range(1, 31):
                if in_ellipse(x, y, scx, scy + dy, srx, sry):
                    if dy == 2:
                        put(img, x, y, kuro[0])
                    else:
                        if x < 10:
                            put(img, x, y, kuro[2])
                        elif x < 21:
                            put(img, x, y, kuro[1])
                        else:
                            put(img, x, y, kuro[0])

    for y in range(17, 30):
        for x in range(1, 31):
            if in_ellipse(x, y, scx, scy, srx, sry):
                is_edge = not (
                    in_ellipse(x - 1, y, scx, scy, srx, sry)
                    and in_ellipse(x + 1, y, scx, scy, srx, sry)
                    and in_ellipse(x, y - 1, scx, scy, srx, sry)
                    and in_ellipse(x, y + 1, scx, scy, srx, sry)
                )
                if is_edge:
                    if y >= 25 and 4 <= x <= 17:
                        put(img, x, y, kuro[4])  # lit front-left projecting slate bevel
                    elif y >= 25 and 18 <= x <= 25:
                        put(img, x, y, kuro[3])
                    elif y <= 23 and x <= 14:
                        put(img, x, y, kuro[1])
                    else:
                        put(img, x, y, kuro[0])
                else:
                    # Top plane shading & natural cleaved slate striations
                    if x + (y - 18) * 1.4 < 19:
                        put(img, x, y, kuro[3])
                    elif x > 23 and y > 22:
                        put(img, x, y, kuro[1])
                    else:
                        put(img, x, y, kuro[2])

    # Cleaved slate shelf highlights on the front edge projecting beyond the glass (y=26..28)
    hline(img, 8, 15, 27, kuro[4])
    hline(img, 10, 14, 28, kuro[5])
    hline(img, 16, 21, 27, kuro[3])
    hline(img, 4, 7, 25, kuro[4])
    hline(img, 21, 25, 25, kuro[1])
    put(img, 7, 26, kuro[3])
    put(img, 20, 26, kuro[1])

    # 3. Bell dome interior background (sits back at y=7..25, x=6..25 so slate front projects 3-5px)
    dome_bounds: dict[int, tuple[int, int]] = {
        6: (12, 19),
        7: (10, 21),
        8: (8, 23),
        9: (7, 24),
        10: (7, 24),
    }
    for y in range(11, 22):
        dome_bounds[y] = (6, 25)
    dome_bounds[22] = (5, 26)
    dome_bounds[23] = (6, 25)
    dome_bounds[24] = (8, 23)
    dome_bounds[25] = (11, 20)

    for y, (xl, xr) in dome_bounds.items():
        for x in range(xl + 1, xr):
            if y <= 17:
                # Clear upper dome tint
                if x - xl <= 4 and y <= 14:
                    put(img, x, y, glass[3])
                elif x < 18:
                    put(img, x, y, glass[2])
                else:
                    put(img, x, y, glass[1])
            else:
                # Slate surface seen refracted through clear bell dome
                if x < 14:
                    put(img, x, y, tile[2])
                elif x < 20:
                    put(img, x, y, tile[1])
                else:
                    put(img, x, y, tile[0])

    # Faint refracted back rim of the glass bell base (3/4 ellipse arc)
    for x in range(9, 23):
        by = 19 if 11 <= x <= 20 else 20
        put(img, x, by, glass[3] if x < 16 else tile[2])

    # Contact shadow of glass rim onto the black slate disk
    for x in range(7, 25):
        sy = 26 if 11 <= x <= 20 else (25 if 9 <= x <= 22 else 24)
        put(img, x, sy, kuro[0])

    # 4. Small soil bed at center of dome on the slate disk
    for y in range(20, 24):
        for x in range(11, 21):
            if in_ellipse(x, y, 15.5, 21.7, 4.4, 1.6):
                if y == 20 or (y == 21 and x < 15):
                    put(img, x, y, soil[2])
                elif x < 17 and y < 23:
                    put(img, x, y, soil[1])
                else:
                    put(img, x, y, soil[0])
    put(img, 13, 21, soil[3])

    # 5. Broad red sprout inside the dome (lush 3/4 twin broad leaves + ruby central bud + stem)
    # Sturdy crimson stem
    for y in range(16, 22):
        put(img, 14, y, red[0])
        put(img, 15, y, red[3] if y < 20 else red[2])
        put(img, 16, y, red[2] if y < 19 else red[1])
        put(img, 17, y, maple[0])

    # Broad left sprout leaf (y=11..17, x=8..15)
    left_leaf = [
        (11, 10, [red[0], red[5], red[5], red[0]]),
        (12, 9, [red[0], red[5], red[5], red[4], red[3], red[0]]),
        (13, 8, [red[0], red[5], red[4], red[4], red[2], red[4], red[3], red[1]]),
        (14, 8, [red[0], red[4], red[4], red[3], red[2], red[2], red[3], red[1]]),
        (15, 8, [red[0], red[3], red[4], red[3], red[3], red[2], red[2], red[0]]),
        (16, 9, [red[0], red[2], red[3], red[2], red[1], red[0]]),
        (17, 10, [red[0], red[1], red[1], red[0]]),
    ]
    for y, x_start, cols in left_leaf:
        for i, c in enumerate(cols):
            put(img, x_start + i, y, c)

    # Broad right sprout leaf (y=12..18, x=16..23)
    right_leaf = [
        (12, 18, [red[0], red[4], red[4], red[0]]),
        (13, 17, [red[0], red[4], red[4], red[3], red[3], red[0]]),
        (14, 16, [red[1], red[3], red[3], red[2], red[4], red[3], red[2], red[0]]),
        (15, 16, [red[1], red[3], red[2], red[2], red[3], red[3], red[1], red[0]]),
        (16, 16, [red[0], red[2], red[2], red[3], red[2], red[1], red[1], red[0]]),
        (17, 17, [red[0], red[1], red[2], red[1], red[1], red[0]]),
        (18, 18, [red[0], maple[1], red[0]]),
    ]
    for y, x_start, cols in right_leaf:
        for i, c in enumerate(cols):
            put(img, x_start + i, y, c)

    # Central unfurling sprout heart / bud
    put(img, 15, 10, red[0])
    put(img, 16, 10, red[0])
    for dx, c in enumerate([red[0], red[5], red[4], red[0]]):
        put(img, 14 + dx, 11, c)
    for dx, c in enumerate([red[0], red[4], red[3], red[0]]):
        put(img, 14 + dx, 12, c)
    put(img, 15, 13, red[3])
    put(img, 16, 13, red[2])

    # 6. Glass bell dome outer silhouette, round knob, specular reflections, and rolled front rim
    # Dome side walls & arch outline
    for y, (xl, xr) in dome_bounds.items():
        if y <= 22:
            put(img, xl, y, glass[1] if y < 18 else glass[0])
            put(img, xr, y, glass[0])
            if 10 <= y <= 21:
                put(img, xl + 1, y, glass[5] if y < 18 else glass[4])
                put(img, xr - 1, y, glass[3] if 12 <= y <= 19 else glass[2])
    hline(img, 12, 19, 6, glass[1])
    put(img, 10, 7, glass[1])
    put(img, 11, 7, glass[4])
    put(img, 20, 7, glass[2])
    put(img, 21, 7, glass[0])
    put(img, 9, 8, glass[5])
    put(img, 22, 8, glass[2])

    # Round glass knob at top (y=1..6, x=13..18)
    hline(img, 14, 17, 1, glass[1])
    for dx, c in enumerate([glass[1], white[6], glass[6], glass[4], glass[3], glass[0]]):
        put(img, 13 + dx, 2, c)
    for dx, c in enumerate([glass[1], glass[6], glass[5], glass[4], glass[2], glass[0]]):
        put(img, 13 + dx, 3, c)
    for dx, c in enumerate([glass[1], glass[4], glass[3], glass[2], glass[5], glass[0]]):
        put(img, 13 + dx, 4, c)
    for dx, c in enumerate([glass[1], glass[2], glass[1], glass[0]]):
        put(img, 14 + dx, 5, c)
    for dx, c in enumerate([glass[1], glass[4], glass[3], glass[0]]):
        put(img, 14 + dx, 6, c)

    # Specular curved glass gleams (framing the sprout without obscuring it)
    for px, py, col in [
        (11, 7, glass[6]),
        (10, 8, white[6]),
        (11, 8, glass[6]),
        (9, 9, white[6]),
        (10, 9, glass[5]),
        (8, 10, white[6]),
        (7, 11, glass[6]),
        (7, 12, white[6]),
        (7, 13, white[6]),
        (7, 14, white[6]),
        (7, 15, glass[6]),
        (7, 16, glass[6]),
        (7, 17, glass[5]),
        (19, 8, glass[4]),
        (20, 9, glass[5]),
        (21, 10, glass[4]),
    ]:
        put(img, px, py, col)

    # Rolled front glass base rim (y=21..25, x=5..26) crossing in front of lower stem
    put(img, 5, 22, glass[1])
    put(img, 26, 22, glass[0])
    put(img, 6, 22, glass[6])
    put(img, 25, 22, glass[3])
    put(img, 6, 23, glass[0])
    put(img, 25, 23, glass[0])
    put(img, 7, 23, glass[6])
    put(img, 8, 23, white[6])
    put(img, 23, 23, glass[4])
    put(img, 24, 23, glass[3])

    hline(img, 7, 8, 24, glass[0])
    hline(img, 23, 24, 24, glass[0])
    hline(img, 9, 12, 24, glass[6])
    put(img, 10, 24, white[6])
    hline(img, 13, 17, 24, glass[5])
    hline(img, 18, 22, 24, glass[4])

    hline(img, 9, 10, 25, glass[0])
    hline(img, 21, 22, 25, glass[0])
    hline(img, 11, 15, 24, glass[6])
    hline(img, 11, 20, 25, glass[0])
    # Thicker rolled highlight above bottom rim outline
    hline(img, 11, 15, 24, glass[6])
    hline(img, 16, 20, 24, glass[5])

    return img


def draw_lacquer_pigment_cake() -> Image.Image:
    """16x16: A pressed indigo pigment cake forms a squat octagonal block
    with a chalk-blue top and one chipped corner exposing a deep navy core."""
    img = Image.new("RGBA", (16, 16), (0, 0, 0, 0))

    cmap = {
        ".": None,
        "s": PAL["ink"][0],        # contact shadow (#1a1226)
        "O": PAL["navy"][0],       # darkest indigo outline & deepest core crevice (#0e1030)
        "t": PAL["tile"][1],       # top-left chalk-blue outline (#2c3858)
        "W": PAL["coolwhite"][4],  # bright chalk highlight & broken fracture lip (#dde2e8)
        "C": PAL["blue"][5],       # chalk-blue top plane (#a0c0e0)
        "c": PAL["tile"][6],       # powdery chalk-blue mid-light (#b8c8d0)
        "b": PAL["blue"][4],       # chalk-blue shaded / pressed stamp rim (#6c98cc)
        "m": PAL["tile"][4],       # pressed stamp recess on chalk top (#7088a0)
        "L": PAL["navy"][4],       # lit front-left octagonal wall (#5a68a8)
        "l": PAL["blue"][3],       # pressed lacquer indigo glint (#4470b0)
        "I": PAL["navy"][3],       # mid front octagonal wall (#3a468c)
        "i": PAL["navy"][2],       # shaded indigo wall (#262e6c)
        "d": PAL["navy"][1],       # dark indigo facet & deep navy core (#181c4c)
        "g": PAL["blue"][1],       # deep navy core crystalline facet (#1c3068)
    }

    grid = [
        "................",
        ".....tttOOO.....",
        "...ttWWWWcCOO...",
        "..tWWcbbbbCCOO..",
        ".tWWcbmmmmbWdO..",
        ".tWCcbmbbCWOdO..",
        ".OCCCccccWOgdO..",
        ".OLlWWWWWCddgOO.",
        ".OLLIllllIOiiiO.",
        ".OLLIiiIIIdiidO.",
        ".OLLIiiiiIddddO.",
        ".OLLIiiiiiidddO.",
        "..OIIidddddddOs.",
        "..ssOOOOOOOOss..",
        "....ssssssss....",
        "................",
    ]

    for y, row in enumerate(grid):
        for x, ch in enumerate(row):
            col = cmap[ch]
            if col is not None:
                put(img, x, y, col)

    return img


def draw_spouted_separator() -> Image.Image:
    """32x48: An inverted pear-shaped glass vessel holds a gold layer over a blue layer
    in a forked iron stand with a thick red stopcock at the bottom."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    steel = PAL["steel"]
    glass = PAL["glass"]
    yellow = PAL["yellow"]
    orange = PAL["orange"]
    blue = PAL["blue"]
    red = PAL["red"]
    ink = PAL["ink"]
    white = PAL["white"]

    # 1. Contact shadow beneath forked horseshoe iron base
    hline(img, 10, 27, 41, ink[0])
    hline(img, 3, 12, 45, ink[0])
    hline(img, 7, 27, 46, ink[0])
    hline(img, 9, 26, 47, ink[0])

    # 2. Forked horseshoe iron base in 3/4 perspective (two base prongs framing the drip zone)
    # Back iron base prong (x=9..27, y=38..40)
    hline(img, 10, 26, 38, steel[0])
    hline(img, 9, 27, 39, steel[3])
    hline(img, 11, 22, 39, steel[4])
    put(img, 9, 39, steel[0])
    put(img, 27, 39, steel[0])
    hline(img, 9, 27, 40, steel[1])
    hline(img, 11, 26, 41, steel[0])

    # Left heavy iron heel where vertical rod mounts (x=2..11, y=39..45)
    for y in range(39, 45):
        for x in range(2, 12):
            if (x == 2 and y in (39, 44)) or (x == 3 and y == 39):
                continue
            if y == 39 or x == 2:
                put(img, x, y, steel[0])
            elif y == 44:
                put(img, x, y, steel[0])
            elif y == 43:
                put(img, x, y, steel[1])
            elif x < 8 and y <= 41:
                put(img, x, y, steel[4])
            else:
                put(img, x, y, steel[3])
    hline(img, 4, 8, 40, steel[5])

    # Front iron base prong projecting right (x=7..27, y=42..46)
    hline(img, 9, 25, 42, steel[0])
    hline(img, 8, 26, 43, steel[4])
    hline(img, 10, 20, 43, steel[5])
    put(img, 26, 43, steel[0])
    hline(img, 7, 27, 44, steel[3])
    put(img, 7, 44, steel[1])
    put(img, 27, 44, steel[0])
    hline(img, 8, 27, 45, steel[1])
    hline(img, 8, 14, 45, steel[2])
    put(img, 27, 45, steel[0])
    hline(img, 8, 26, 46, steel[0])

    # 3. Vertical iron stand column (x=3..6, y=12..41) & mounting flange
    # Bottom flange collar
    hline(img, 3, 6, 39, steel[4])
    hline(img, 2, 7, 40, steel[3])
    put(img, 2, 40, steel[0])
    put(img, 3, 40, steel[5])
    put(img, 7, 40, steel[0])
    hline(img, 3, 6, 41, steel[0])

    # Cylindrical steel post
    for y in range(13, 40):
        put(img, 3, y, steel[0])
        put(img, 4, y, steel[5])
        put(img, 5, y, steel[3])
        put(img, 6, y, steel[1])
    # 3/4 circular top cap of iron column
    hline(img, 4, 5, 11, steel[0])
    put(img, 3, 12, steel[0])
    put(img, 4, 12, steel[6])
    put(img, 5, 12, steel[5])
    put(img, 6, 12, steel[0])
    hline(img, 4, 5, 13, steel[2])

    # Bosshead clamp block on column (x=1..8, y=20..25)
    hline(img, 2, 7, 20, steel[0])
    hline(img, 2, 7, 21, steel[5])
    put(img, 2, 21, steel[0])
    put(img, 7, 21, steel[3])
    for y in range(22, 25):
        put(img, 2, y, steel[0])
        put(img, 3, y, steel[3])
        put(img, 4, y, steel[3] if y == 22 else steel[2])
        put(img, 5, y, steel[2])
        put(img, 6, y, steel[1])
        put(img, 7, y, steel[0])
    hline(img, 2, 7, 25, steel[0])
    # Clamp thumbscrew on left
    put(img, 1, 22, steel[4])
    put(img, 1, 23, steel[0])

    # 4. Back iron fork arm extending behind the glass vessel (y=20..23, x=7..28)
    hline(img, 8, 26, 20, steel[0])
    hline(img, 8, 28, 21, steel[3])
    put(img, 28, 21, steel[0])
    hline(img, 8, 29, 22, steel[2])
    put(img, 29, 22, steel[0])

    # 5. Inverted pear-shaped glass vessel (centered at cx=17.5, y=2..31)
    pear_rows: dict[int, tuple[int, int]] = {
        6: (15, 20),
        7: (14, 21),
        8: (12, 23),
        9: (10, 25),
        10: (9, 26),
        11: (9, 26),
        12: (8, 27),
        13: (8, 27),
        14: (8, 27),
        15: (8, 27),
        16: (8, 27),
        17: (9, 26),
        18: (9, 26),
        19: (10, 25),
        20: (10, 25),
        21: (11, 24),
        22: (11, 24),
        23: (12, 23),
        24: (12, 23),
        25: (13, 22),
        26: (13, 22),
        27: (14, 21),
        28: (14, 21),
        29: (15, 20),
        30: (15, 20),
        31: (15, 20),
    }

    # Fill interior of inverted pear: clear air headspace, gold layer, blue layer
    for y, (xl, xr) in pear_rows.items():
        for x in range(xl + 1, xr):
            # Curved 3/4 interface between gold upper layer and blue lower layer
            interface_y = 20 if (x <= 12 or x >= 23) else 21
            if y < 12:
                # Clear upper dome above gold meniscus
                if x - xl <= 3:
                    put(img, x, y, glass[4])
                elif x < 19:
                    put(img, x, y, glass[3])
                else:
                    put(img, x, y, glass[2])
            elif y < interface_y:
                # Gold liquid body
                frac = (x - (xl + 1)) / max(1, (xr - 1) - (xl + 1))
                if frac < 0.22:
                    put(img, x, y, yellow[5])
                elif frac < 0.48:
                    put(img, x, y, yellow[4])
                elif frac < 0.72:
                    put(img, x, y, yellow[3])
                elif frac < 0.88:
                    put(img, x, y, orange[3])
                else:
                    put(img, x, y, yellow[2])
            else:
                # Blue liquid body tapering down to the stopcock
                frac = (x - (xl + 1)) / max(1, (xr - 1) - (xl + 1))
                if frac < 0.22:
                    put(img, x, y, blue[5] if y < 25 else blue[4])
                elif frac < 0.52:
                    put(img, x, y, blue[4])
                elif frac < 0.76:
                    put(img, x, y, blue[3])
                else:
                    put(img, x, y, blue[2] if y < 27 else blue[1])

    # 3/4 elliptical top plane of the gold liquid layer (cx=17.5, cy=12.3, rx=8.2, ry=1.7)
    for y in range(11, 15):
        for x in range(9, 27):
            xl, xr = pear_rows[y]
            if xl < x < xr and in_ellipse(x, y, 17.5, 12.3, 8.2, 1.7):
                if y == 11:
                    put(img, x, y, orange[3] if x > 17 else yellow[3])
                elif y == 14 or (y == 13 and (x <= 11 or x >= 24)):
                    put(img, x, y, yellow[5] if x < 20 else yellow[4])
                else:
                    put(img, x, y, yellow[5] if x < 17 else yellow[4])

    # Crisp 3/4 phase separation meniscus between gold and blue layers
    for x in range(11, 25):
        iy = 20 if (x <= 12 or x >= 23) else 21
        put(img, x, iy - 1, yellow[2] if x > 18 else orange[4])
        put(img, x, iy, blue[5] if x < 19 else blue[4])

    # Glass wall outlines & inner refraction rim
    for y, (xl, xr) in pear_rows.items():
        put(img, xl, y, glass[1] if y < 20 else glass[0])
        put(img, xr, y, glass[0])
        if 9 <= y <= 28 and xr - xl >= 7:
            # 1px glass wall thickness highlight on left, refraction on right
            if y <= 12:
                put(img, xl + 1, y, glass[5])
            elif y < 21:
                put(img, xl + 1, y, yellow[5] if y == 13 else glass[5])
            else:
                put(img, xl + 1, y, glass[5] if y < 26 else glass[4])

    # Spouted 3/4 top mouth of separator (y=2..6, x=10..22 with left pour spout beak)
    hline(img, 14, 21, 2, glass[1])
    # Row 3: pour beak projects left to x=10..12
    put(img, 10, 3, glass[1])
    put(img, 11, 3, white[6])
    put(img, 12, 3, glass[6])
    put(img, 13, 3, glass[5])
    hline(img, 14, 20, 3, glass[1])  # dark 3/4 mouth interior
    put(img, 15, 3, glass[2])
    put(img, 21, 3, glass[4])
    put(img, 22, 3, glass[0])
    # Row 4: underside of pour beak + front elliptical glass lip
    put(img, 11, 4, glass[0])
    put(img, 12, 4, glass[5])
    put(img, 13, 4, white[6])
    hline(img, 14, 18, 4, glass[6])
    hline(img, 19, 21, 4, glass[4])
    put(img, 22, 4, glass[0])
    # Row 5: neck collar
    put(img, 13, 5, glass[1])
    put(img, 14, 5, glass[4])
    hline(img, 15, 19, 5, glass[3])
    put(img, 20, 5, glass[2])
    put(img, 21, 5, glass[0])

    # Specular glass highlight ribbons along upper-left belly & lower taper
    for px, py, col in [
        (13, 8, glass[6]),
        (11, 9, white[6]),
        (12, 9, glass[6]),
        (10, 10, white[6]),
        (10, 11, white[6]),
        (9, 12, white[6]),
        (9, 13, white[6]),
        (9, 14, white[6]),
        (9, 15, glass[6]),
        (9, 16, glass[6]),
        (10, 17, glass[6]),
        (10, 18, glass[5]),
        (13, 25, glass[6]),
        (14, 26, white[6]),
        (14, 27, glass[6]),
        (15, 28, glass[5]),
        (23, 9, glass[4]),
        (24, 10, glass[5]),
        (25, 11, glass[4]),
    ]:
        put(img, px, py, col)

    # 6. Foreground prongs of the forked iron stand wrapping the waist (open gap x=15..21)
    # Left iron fork prong (x=7..14, y=21..26)
    hline(img, 8, 12, 22, steel[0])
    hline(img, 7, 13, 23, steel[5])
    put(img, 14, 23, steel[0])
    hline(img, 7, 14, 24, steel[4])
    put(img, 13, 24, steel[5])
    put(img, 14, 24, steel[2])
    hline(img, 8, 14, 25, steel[2])
    put(img, 13, 25, steel[3])
    put(img, 14, 25, steel[0])
    hline(img, 9, 14, 26, steel[0])
    # Contact shadow of left prong on glass
    put(img, 13, 27, blue[0])
    put(img, 14, 27, blue[0])

    # Right iron fork prong (x=22..29, y=21..26) hooking around right waist
    put(img, 27, 21, steel[4])
    put(img, 28, 21, steel[0])
    put(img, 27, 22, steel[4])
    put(img, 28, 22, steel[3])
    put(img, 29, 22, steel[0])
    hline(img, 23, 25, 22, steel[0])
    put(img, 22, 23, steel[0])
    hline(img, 23, 28, 23, steel[4])
    put(img, 29, 23, steel[0])
    put(img, 22, 24, steel[4])
    hline(img, 23, 27, 24, steel[3])
    put(img, 28, 24, steel[1])
    put(img, 29, 24, steel[0])
    put(img, 22, 25, steel[2])
    hline(img, 23, 27, 25, steel[1])
    put(img, 28, 25, steel[0])
    hline(img, 22, 27, 26, steel[0])
    # Contact shadow of right prong on glass
    put(img, 21, 27, blue[0])

    # 7. Bottom glass drain spout (y=37..42) & thick red stopcock (y=31..37)
    # Beveled bottom glass spout emerging beneath the valve into open fork gap of base
    for y in range(37, 40):
        put(img, 15, y, glass[1])
        put(img, 16, y, glass[6])
        put(img, 17, y, glass[3])
        put(img, 18, y, glass[2])
        put(img, 19, y, glass[0])
    # Angled diagonal spout tip (y=40..42)
    put(img, 15, 40, glass[1])
    put(img, 16, 40, white[6])
    put(img, 17, 40, glass[4])
    put(img, 18, 40, glass[0])
    put(img, 15, 41, glass[0])
    put(img, 16, 41, glass[6])
    put(img, 17, 41, glass[0])
    put(img, 16, 42, glass[0])

    # Thick red stopcock at bottom of vessel (x=10..26, y=31..37)
    # Left stopcock plug end (x=10..13, y=33..36)
    hline(img, 11, 13, 32, red[0])
    put(img, 10, 33, red[0])
    hline(img, 11, 13, 33, red[4])
    put(img, 10, 34, red[0])
    hline(img, 11, 13, 34, red[3])
    put(img, 10, 35, red[0])
    hline(img, 11, 13, 35, red[1])
    hline(img, 11, 13, 36, red[0])

    # Central thick red valve barrel wrapping the stem (x=13..21, y=32..37)
    hline(img, 14, 21, 32, red[0])
    hline(img, 14, 20, 33, red[5])
    put(img, 20, 33, red[4])
    hline(img, 14, 20, 34, red[4])
    hline(img, 18, 20, 34, red[3])
    hline(img, 14, 20, 35, red[3])
    hline(img, 18, 20, 35, red[2])
    hline(img, 14, 20, 36, red[1])
    hline(img, 14, 21, 37, red[0])

    # Thick 3/4 red T-handle / turn-wing on right (x=21..26, y=31..37)
    hline(img, 22, 25, 30, red[0])
    put(img, 21, 31, red[0])
    hline(img, 22, 24, 31, red[5])
    put(img, 25, 31, red[4])
    put(img, 26, 31, red[0])

    for y, cols in [
        (32, [red[4], red[5], red[4], red[3], red[2], red[0]]),
        (33, [red[3], red[4], red[3], red[3], red[2], red[0]]),
        (34, [red[2], red[4], red[3], red[2], red[1], red[0]]),
        (35, [red[1], red[3], red[2], red[2], red[1], red[0]]),
        (36, [red[0], red[2], red[1], red[1], red[0], None]),
    ]:
        for dx, col in enumerate(cols):
            if col is not None:
                put(img, 21 + dx, y, col)
    hline(img, 22, 24, 37, red[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-glass-bell-cloche", (32, 32), draw_glass_bell_cloche()),
        ("fa-lacquer-pigment-cake", (16, 16), draw_lacquer_pigment_cake()),
        ("fa-spouted-separator", (32, 48), draw_spouted_separator()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()