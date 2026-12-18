import math
import os
import pathlib
import random
import sys
from PIL import Image, ImageDraw

PALETTE = {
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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


RAMP_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in shades]
    for name, shades in PALETTE.items()
}

VALID_RGBS: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for shades in PALETTE.values() for c in shades
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMP_RGBA[ramp][idx]


def put(px, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    px[x, y] = rgba


def hspan(px, y: int, x0: int, x1: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px[x, y] = rgba


def vspan(px, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px[x, y] = rgba


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    px = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) RGB {(r, g, b)} not in palette"
                )


def draw_hex_bolt_seat() -> Image.Image:
    """32x32: Broad hexagonal iron bolt head flat stool seat, three thick turns
    of thread on the short shaft sunk into its oak foot."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadow under the oak foot
    put(px, 4, 28, col("pavement", 0))
    hspan(px, 28, 27, 28, col("pavement", 0))
    hspan(px, 29, 5, 7, col("pavement", 0))
    hspan(px, 29, 24, 27, col("ink", 0))
    put(px, 28, 29, col("pavement", 0))
    hspan(px, 30, 7, 9, col("pavement", 0))
    hspan(px, 30, 10, 24, col("ink", 0))
    hspan(px, 30, 25, 26, col("pavement", 0))

    # 2. Sturdy chamfered oak foot (y = 19..29, x = 4..27)
    oak_front_bot = {
        4: (22, 27),
        5: (23, 28),
        6: (24, 28),
        7: (24, 29),
        24: (24, 29),
        25: (24, 28),
        26: (23, 28),
        27: (22, 27),
    }
    for x in range(8, 24):
        oak_front_bot[x] = (25, 29)

    for x, (yf, yb) in oak_front_bot.items():
        if x in (4, 27):
            vspan(px, x, yf, yb, col("wood", 0))
            continue
        for y in range(yf + 1, yb):
            if x <= 7:
                c_idx = 5 if y == yf + 1 else (4 if y < yb - 1 else 3)
            elif x == 8:
                c_idx = 5 if y < yb - 1 else 4
            elif x <= 14:
                c_idx = 4 if y < yb - 1 else 3
            elif x <= 19:
                c_idx = 3 if y < yb - 1 else 2
            elif x <= 22:
                c_idx = 2
            elif x == 23:
                c_idx = 2 if y == yf + 1 else 1
            else:
                c_idx = 2 if (x == 24 and y == yf + 1) else 1
            put(px, x, y, col("wood", c_idx))
        put(px, x, yb, col("wood", 0))

    # Oak grain accents on the front vertical face
    put(px, 9, 26, col("wood", 5))
    put(px, 10, 26, col("wood", 5))
    put(px, 11, 27, col("wood", 2))
    put(px, 12, 27, col("wood", 2))
    put(px, 15, 28, col("wood", 2))
    put(px, 16, 27, col("wood", 4))
    put(px, 19, 26, col("wood", 1))
    put(px, 20, 27, col("wood", 1))

    # Oak foot 3/4 top plane surrounding the sunken shaft
    oak_top_spans = {
        19: (8, 23),
        20: (6, 25),
        21: (5, 26),
        22: (4, 27),
        23: (5, 26),
        24: (6, 25),
        25: (8, 23),
    }
    for y, (x0, x1) in oak_top_spans.items():
        for x in range(x0, x1 + 1):
            if x < 11:
                c_idx = 5
            elif x < 18:
                c_idx = 4
            elif x < 23:
                c_idx = 3
            else:
                c_idx = 2
            put(px, x, y, col("wood", c_idx))

    # Top plane back/outer outlines of oak foot
    hspan(px, 19, 8, 23, col("wood", 0))
    hspan(px, 20, 6, 7, col("wood", 0))
    hspan(px, 20, 24, 25, col("wood", 0))
    put(px, 5, 21, col("wood", 0))
    put(px, 26, 21, col("wood", 0))
    put(px, 4, 22, col("wood", 0))
    put(px, 27, 22, col("wood", 0))

    # Lit bevels & grain on oak top plane
    put(px, 6, 21, col("wood", 6))
    put(px, 7, 21, col("wood", 6))
    put(px, 5, 23, col("wood", 6))
    put(px, 6, 24, col("wood", 6))
    put(px, 7, 24, col("wood", 6))
    hspan(px, 25, 8, 13, col("wood", 6))
    hspan(px, 25, 14, 18, col("wood", 5))
    hspan(px, 25, 19, 22, col("wood", 4))
    put(px, 23, 25, col("wood", 3))
    put(px, 24, 24, col("wood", 3))
    put(px, 25, 24, col("wood", 3))
    put(px, 26, 23, col("wood", 3))

    # Sunken tapped socket rim in the oak top plane
    put(px, 9, 23, col("wood", 2))
    put(px, 22, 23, col("wood", 1))
    put(px, 10, 24, col("wood", 1))
    hspan(px, 24, 11, 20, col("wood", 0))
    put(px, 21, 24, col("wood", 0))

    # 3. Short threaded iron shaft with THREE thick turns of thread (y = 15..24)
    for y in range(15, 24):
        put(px, 10, y, col("steel", 0))
        hspan(px, y, 11, 20, col("steel", 1))
        put(px, 21, y, col("steel", 0))
    hspan(px, 24, 11, 20, col("steel", 0))

    for turn in range(3):
        yb = 15 + turn * 3
        # Left half of helical thread ridge (x = 9..15, y = yb..yb+1)
        put(px, 9, yb, col("steel", 0))
        put(px, 9, yb + 1, col("steel", 0))

        put(px, 10, yb, col("steel", 4))
        put(px, 11, yb, col("steel", 6))
        put(px, 12, yb, col("steel", 6))
        put(px, 13, yb, col("steel", 5))
        put(px, 14, yb, col("steel", 5))
        put(px, 15, yb, col("steel", 4))

        put(px, 10, yb + 1, col("steel", 3))
        put(px, 11, yb + 1, col("steel", 4))
        put(px, 12, yb + 1, col("steel", 4))
        put(px, 13, yb + 1, col("steel", 3))
        put(px, 14, yb + 1, col("steel", 3))
        put(px, 15, yb + 1, col("steel", 3))

        # Deep helical groove on left half (y = yb+2)
        put(px, 10, yb + 2, col("steel", 0))
        put(px, 11, yb + 2, col("steel", 1))
        put(px, 12, yb + 2, col("steel", 1))
        put(px, 13, yb + 2, col("steel", 1))
        put(px, 14, yb + 2, col("steel", 0))
        put(px, 15, yb + 2, col("steel", 0))

        # Right half of helical thread ridge (x = 16..22, shifted +1px down)
        put(px, 22, yb + 1, col("steel", 0))
        put(px, 22, yb + 2, col("steel", 0))

        put(px, 16, yb + 1, col("steel", 4))
        put(px, 17, yb + 1, col("steel", 4))
        put(px, 18, yb + 1, col("steel", 3))
        put(px, 19, yb + 1, col("steel", 3))
        put(px, 20, yb + 1, col("steel", 2))
        put(px, 21, yb + 1, col("steel", 2))

        put(px, 16, yb + 2, col("steel", 2))
        put(px, 17, yb + 2, col("steel", 2))
        put(px, 18, yb + 2, col("steel", 1))
        put(px, 19, yb + 2, col("steel", 1))
        put(px, 20, yb + 2, col("steel", 1))
        put(px, 21, yb + 2, col("steel", 1))

        # Deep helical groove on right half (y = yb+3)
        if turn < 2:
            put(px, 16, yb + 3, col("steel", 1))
            put(px, 17, yb + 3, col("steel", 1))
            hspan(px, yb + 3, 18, 21, col("steel", 0))
        else:
            hspan(px, 24, 16, 20, col("steel", 0))

    # 4. Broad hexagonal iron bolt head forming a flat stool seat (y = 1..14)
    hex_front_bot = {
        3: (5, 11),
        4: (6, 12),
        5: (7, 12),
        6: (7, 13),
        7: (8, 13),
        8: (8, 14),
        23: (8, 14),
        24: (8, 13),
        25: (7, 13),
        26: (7, 12),
        27: (6, 12),
        28: (5, 11),
    }
    for x in range(9, 23):
        hex_front_bot[x] = (9, 14)

    for x, (yf, yb) in hex_front_bot.items():
        if x in (3, 28):
            vspan(px, x, yf, yb, col("steel", 0))
            continue
        for y in range(yf + 1, yb):
            if x <= 8:
                # Front-left vertical facet (faces top-left light)
                c_idx = 5 if y == yf + 1 else (4 if y < yb - 1 else 3)
            elif x == 9:
                # Left facet vertical ridge
                c_idx = 5 if y < yb - 1 else 4
            elif x <= 15:
                # Center front facet (left side)
                c_idx = 4 if (y == yf + 1 and x <= 13) else (3 if y < yb - 1 else 2)
            elif x <= 21:
                # Center front facet (right side)
                c_idx = 3 if (y == yf + 1 and x <= 17) else (2 if y < yb - 1 else 1)
            elif x == 22:
                # Right facet vertical ridge
                c_idx = 3 if y == yf + 1 else 2
            else:
                # Front-right vertical facet (shaded)
                c_idx = 2 if (y == yf + 1 and x <= 25) else 1
            put(px, x, y, col("steel", c_idx))
        put(px, x, yb, col("steel", 0))

    # Forged iron surface detail on front facets
    put(px, 12, 11, col("steel", 4))
    put(px, 13, 12, col("steel", 2))
    put(px, 18, 11, col("steel", 3))
    put(px, 19, 12, col("steel", 1))

    # Flat hexagonal top plane of the stool seat (y = 1..9)
    hex_top_spans = {
        1: (9, 22),
        2: (7, 24),
        3: (5, 26),
        4: (4, 27),
        5: (3, 28),
        6: (4, 27),
        7: (5, 26),
        8: (7, 24),
        9: (9, 22),
    }
    for y, (x0, x1) in hex_top_spans.items():
        for x in range(x0, x1 + 1):
            # Smooth top-left to bottom-right lighting across flat iron seat
            score = (x - 15) + (y - 5) * 2
            if score <= -7:
                c_idx = 5
            elif score <= 4:
                c_idx = 4
            else:
                c_idx = 3
            put(px, x, y, col("steel", c_idx))

    # Subtle machined flat washer-ring chamfer on top of bolt seat
    hspan(px, 3, 11, 18, col("steel", 5))
    hspan(px, 4, 8, 13, col("steel", 5))
    hspan(px, 5, 7, 10, col("steel", 5))
    hspan(px, 7, 15, 21, col("steel", 3))
    put(px, 13, 5, col("steel", 5))
    put(px, 14, 5, col("steel", 5))
    put(px, 17, 6, col("steel", 3))

    # Hex head top back/side outlines
    hspan(px, 1, 9, 22, col("steel", 0))
    hspan(px, 2, 7, 8, col("steel", 0))
    hspan(px, 2, 23, 24, col("steel", 0))
    hspan(px, 3, 5, 6, col("steel", 0))
    hspan(px, 3, 25, 26, col("steel", 0))
    put(px, 4, 4, col("steel", 0))
    put(px, 27, 4, col("steel", 0))
    put(px, 3, 5, col("steel", 0))
    put(px, 28, 5, col("steel", 0))

    # Crisp specular bevel along front-left & front edges of hex seat top
    put(px, 4, 6, col("steel", 6))
    put(px, 5, 7, col("steel", 6))
    put(px, 6, 7, col("steel", 6))
    put(px, 7, 8, col("steel", 6))
    put(px, 8, 8, col("steel", 5))
    hspan(px, 9, 9, 13, col("steel", 6))
    hspan(px, 9, 14, 18, col("steel", 5))
    hspan(px, 9, 19, 22, col("steel", 4))
    put(px, 23, 8, col("steel", 3))
    put(px, 24, 8, col("steel", 3))
    put(px, 25, 7, col("steel", 3))
    put(px, 26, 7, col("steel", 3))
    put(px, 27, 6, col("steel", 2))

    return img


def draw_anvil_bread_loaf() -> Image.Image:
    """32x16: Dark rye loaf shaped like a squat anvil resting on a pale board,
    with its blunt horn extending left and three deep slashes across its broad top."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    # 1. Ground contact shadow under pale board
    hspan(px, 15, 3, 5, col("pavement", 0))
    hspan(px, 15, 6, 25, col("ink", 0))
    hspan(px, 15, 26, 27, col("pavement", 0))
    hspan(px, 14, 28, 29, col("pavement", 0))

    # 2. Pale breadboard with short right handle lug (y = 8..14, x = 1..30)
    hspan(px, 8, 3, 26, col("cream", 0))

    put(px, 2, 9, col("cream", 0))
    hspan(px, 9, 3, 8, col("cream", 5))
    hspan(px, 9, 9, 25, col("cream", 4))
    put(px, 26, 9, col("cream", 3))
    put(px, 27, 9, col("cream", 0))

    put(px, 1, 10, col("cream", 0))
    hspan(px, 10, 2, 4, col("cream", 5))
    hspan(px, 10, 5, 25, col("cream", 4))
    hspan(px, 10, 26, 27, col("cream", 4))
    hspan(px, 10, 28, 29, col("cream", 0))

    put(px, 1, 11, col("cream", 0))
    hspan(px, 11, 2, 4, col("cream", 5))
    hspan(px, 11, 5, 26, col("cream", 4))
    hspan(px, 11, 27, 29, col("cream", 4))
    put(px, 29, 11, col("cream", 3))
    put(px, 30, 11, col("cream", 0))

    # Visible front rim of pale board top plane (y = 12)
    put(px, 1, 12, col("cream", 0))
    hspan(px, 12, 2, 6, col("cream", 6))
    hspan(px, 12, 7, 17, col("cream", 5))
    hspan(px, 12, 18, 27, col("cream", 4))
    put(px, 28, 12, col("cream", 2))
    put(px, 29, 12, col("cream", 1))
    put(px, 30, 12, col("cream", 0))

    # Front vertical thickness of pale board (y = 13) & bottom outline (y = 14)
    put(px, 1, 13, col("cream", 0))
    hspan(px, 13, 2, 14, col("cream", 2))
    hspan(px, 13, 15, 27, col("cream", 1))
    put(px, 5, 13, col("cream", 3))
    put(px, 11, 13, col("cream", 3))
    put(px, 20, 13, col("cream", 2))
    hspan(px, 13, 28, 29, col("cream", 0))
    hspan(px, 14, 2, 27, col("cream", 0))

    # Cast shadow on the pale board under the overhanging left horn & right heel
    hspan(px, 9, 4, 7, col("cream", 3))
    put(px, 4, 10, col("cream", 3))
    hspan(px, 10, 5, 7, col("cream", 2))
    hspan(px, 11, 5, 7, col("cream", 2))
    put(px, 25, 9, col("cream", 2))
    put(px, 26, 10, col("cream", 2))
    put(px, 25, 11, col("cream", 2))
    put(px, 26, 11, col("cream", 3))

    # 3. Squat anvil-shaped dark rye loaf (y = 1..11, x = 2..26)
    # y = 1: Back outline of broad anvil top face
    hspan(px, 1, 11, 25, col("darkwood", 0))

    # y = 2: Upper broad top plane + horn slope start
    hspan(px, 2, 9, 10, col("darkwood", 0))
    hspan(px, 2, 11, 16, col("darkwood", 5))
    hspan(px, 2, 17, 23, col("darkwood", 4))
    hspan(px, 2, 24, 25, col("darkwood", 3))
    put(px, 26, 2, col("darkwood", 0))

    # y = 3: Blunt horn back outline + broad top plane
    hspan(px, 3, 5, 8, col("darkwood", 0))
    hspan(px, 3, 9, 16, col("darkwood", 5))
    hspan(px, 3, 17, 23, col("darkwood", 4))
    hspan(px, 3, 24, 25, col("darkwood", 3))
    put(px, 26, 3, col("darkwood", 0))

    # y = 4: Blunt horn top + broad top plane
    hspan(px, 4, 3, 4, col("darkwood", 0))
    hspan(px, 4, 5, 15, col("darkwood", 5))
    put(px, 6, 4, col("cha", 4))
    put(px, 7, 4, col("cha", 4))
    hspan(px, 4, 16, 23, col("darkwood", 4))
    hspan(px, 4, 24, 25, col("darkwood", 3))
    put(px, 26, 4, col("darkwood", 0))

    # y = 5: Blunt horn rounded tip + front crust ridge of broad anvil face
    put(px, 2, 5, col("darkwood", 0))
    put(px, 3, 5, col("darkwood", 5))
    put(px, 4, 5, col("darkwood", 5))
    hspan(px, 5, 5, 9, col("darkwood", 4))
    hspan(px, 5, 10, 17, col("darkwood", 5))
    hspan(px, 5, 18, 23, col("darkwood", 4))
    hspan(px, 5, 24, 25, col("darkwood", 3))
    put(px, 26, 5, col("darkwood", 0))

    # Three deep diagonal slashes across the broad top (y = 2..4, x = 12..23)
    slashes = [
        ([(12, 4), (13, 3), (14, 2)], [(13, 4), (14, 3), (15, 2)], (5, 6, 5)),
        ([(16, 4), (17, 3), (18, 2)], [(17, 4), (18, 3), (19, 2)], (5, 6, 5)),
        ([(20, 4), (21, 3), (22, 2)], [(21, 4), (22, 3), (23, 2)], (4, 5, 4)),
    ]
    for cuts, crumbs, c_shades in slashes:
        put(px, cuts[0][0], cuts[0][1], col("darkwood", 1))
        put(px, cuts[1][0], cuts[1][1], col("darkwood", 0))
        put(px, cuts[2][0], cuts[2][1], col("darkwood", 1))
        for (cx, cy), s_idx in zip(crumbs, c_shades):
            put(px, cx, cy, col("cha", s_idx))

    # y = 6: Blunt horn front nose + anvil table front wall
    put(px, 2, 6, col("darkwood", 0))
    hspan(px, 6, 3, 5, col("darkwood", 3))
    hspan(px, 6, 6, 8, col("darkwood", 2))
    hspan(px, 6, 9, 17, col("darkwood", 3))
    hspan(px, 6, 18, 25, col("darkwood", 2))
    put(px, 11, 6, col("darkwood", 4))
    put(px, 15, 6, col("darkwood", 4))
    put(px, 26, 6, col("darkwood", 0))

    # y = 7: Overhanging blunt horn underside outline + anvil head lower lip + right heel overhang
    hspan(px, 7, 3, 7, col("darkwood", 0))
    put(px, 8, 7, col("darkwood", 1))
    hspan(px, 7, 9, 16, col("darkwood", 2))
    hspan(px, 7, 17, 24, col("darkwood", 1))
    hspan(px, 7, 25, 26, col("darkwood", 0))

    # y = 8: Squat pinched anvil waist
    put(px, 8, 8, col("darkwood", 0))
    hspan(px, 8, 9, 13, col("darkwood", 2))
    hspan(px, 8, 14, 23, col("darkwood", 1))
    put(px, 24, 8, col("darkwood", 0))

    # y = 9: Flaring upper anvil base
    put(px, 8, 9, col("darkwood", 0))
    hspan(px, 9, 9, 11, col("darkwood", 4))
    hspan(px, 9, 12, 16, col("darkwood", 3))
    hspan(px, 9, 17, 21, col("darkwood", 2))
    hspan(px, 9, 22, 23, col("darkwood", 1))
    put(px, 24, 9, col("darkwood", 0))

    # y = 10: Broad squat anvil foot resting on the board
    put(px, 7, 10, col("darkwood", 0))
    hspan(px, 10, 8, 10, col("darkwood", 4))
    hspan(px, 10, 11, 16, col("darkwood", 3))
    hspan(px, 10, 17, 21, col("darkwood", 2))
    hspan(px, 10, 22, 24, col("darkwood", 1))
    put(px, 25, 10, col("darkwood", 0))

    # y = 11: Loaf bottom outline seated on the pale board
    hspan(px, 11, 8, 24, col("darkwood", 0))

    return img


def draw_brass_bunk_warmer() -> Image.Image:
    """32x16: Flattened oval copper bed warmer resting on two square skids,
    with a large screw cap on top and three deep ribs circling its rounded front."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    px = img.load()

    # 1. Soft opaque contact shadows under the two square skids
    put(px, 5, 15, col("pavement", 0))
    hspan(px, 15, 6, 10, col("ink", 0))
    put(px, 11, 15, col("pavement", 0))

    put(px, 20, 15, col("pavement", 0))
    hspan(px, 15, 21, 25, col("ink", 0))
    put(px, 26, 15, col("pavement", 0))

    # 2. Flattened oval copper body (y = 1..11, x = 2..29)
    # y = 1: Back outline of oval copper top deck
    hspan(px, 1, 8, 23, col("orange", 0))

    # y = 2: Oval top plane upper curve
    hspan(px, 2, 5, 7, col("orange", 0))
    hspan(px, 2, 8, 11, col("orange", 5))
    hspan(px, 2, 12, 19, col("orange", 4))
    hspan(px, 2, 20, 23, col("orange", 3))
    hspan(px, 2, 24, 26, col("orange", 0))

    # y = 3: Broad gleaming oval copper top plane
    hspan(px, 3, 3, 4, col("orange", 0))
    hspan(px, 3, 5, 9, col("orange", 5))
    hspan(px, 3, 10, 19, col("orange", 4))
    hspan(px, 3, 20, 24, col("orange", 3))
    hspan(px, 3, 25, 26, col("orange", 2))
    hspan(px, 3, 27, 28, col("orange", 0))

    # y = 4: Rolled top-to-front neck seam + Rib 1 curving up around both ends
    put(px, 2, 4, col("orange", 0))
    put(px, 3, 4, col("orange", 4))
    put(px, 4, 4, col("orange", 5))
    put(px, 5, 4, col("orange", 5))
    hspan(px, 4, 6, 11, col("orange", 2))
    hspan(px, 4, 12, 19, col("orange", 2))
    hspan(px, 4, 20, 25, col("orange", 1))
    put(px, 26, 4, col("orange", 2))
    put(px, 27, 4, col("orange", 2))
    put(px, 28, 4, col("orange", 1))
    put(px, 29, 4, col("orange", 0))

    # y = 5: Rib 1 crest across center + Deep Groove 1 indented at left/right ends
    put(px, 3, 5, col("orange", 0))
    hspan(px, 5, 4, 6, col("orange", 1))
    hspan(px, 5, 7, 13, col("orange", 5))
    hspan(px, 5, 14, 19, col("orange", 4))
    hspan(px, 5, 20, 24, col("orange", 3))
    hspan(px, 5, 25, 27, col("orange", 0))
    put(px, 28, 5, col("orange", 0))

    # y = 6: Deep Groove 1 across center + Rib 2 curving up and protruding at ends
    put(px, 2, 6, col("orange", 0))
    put(px, 3, 6, col("orange", 4))
    put(px, 4, 6, col("orange", 4))
    put(px, 5, 6, col("orange", 5))
    put(px, 6, 6, col("orange", 5))
    hspan(px, 6, 7, 16, col("orange", 1))
    hspan(px, 6, 17, 24, col("orange", 0))
    put(px, 25, 6, col("orange", 2))
    put(px, 26, 6, col("orange", 2))
    put(px, 27, 6, col("orange", 1))
    put(px, 28, 6, col("orange", 1))
    put(px, 29, 6, col("orange", 0))

    # y = 7: Rib 2 crest across center + Deep Groove 2 indented at left/right ends
    put(px, 3, 7, col("orange", 0))
    hspan(px, 7, 4, 6, col("orange", 1))
    hspan(px, 7, 7, 13, col("orange", 5))
    hspan(px, 7, 14, 19, col("orange", 4))
    hspan(px, 7, 20, 24, col("orange", 3))
    hspan(px, 7, 25, 27, col("orange", 0))
    put(px, 28, 7, col("orange", 0))

    # y = 8: Deep Groove 2 across center + Rib 3 curving up and protruding at ends
    put(px, 2, 8, col("orange", 0))
    put(px, 3, 8, col("orange", 3))
    put(px, 4, 8, col("orange", 3))
    put(px, 5, 8, col("orange", 4))
    put(px, 6, 8, col("orange", 4))
    hspan(px, 8, 7, 15, col("orange", 1))
    hspan(px, 8, 16, 24, col("orange", 0))
    put(px, 25, 8, col("orange", 2))
    put(px, 26, 8, col("orange", 1))
    put(px, 27, 8, col("orange", 1))
    put(px, 28, 8, col("orange", 1))
    put(px, 29, 8, col("orange", 0))

    # y = 9: Rib 3 crest across center + rounded lower ends closing
    hspan(px, 9, 3, 4, col("orange", 0))
    hspan(px, 9, 5, 6, col("orange", 2))
    hspan(px, 9, 7, 12, col("orange", 4))
    hspan(px, 9, 13, 19, col("orange", 3))
    hspan(px, 9, 20, 24, col("orange", 2))
    hspan(px, 9, 25, 26, col("orange", 1))
    hspan(px, 9, 27, 28, col("orange", 0))

    # y = 10..11: Rounded copper lower belly hovering between the two skids
    put(px, 5, 10, col("orange", 0))
    hspan(px, 10, 11, 15, col("orange", 2))
    hspan(px, 10, 16, 20, col("orange", 1))
    put(px, 26, 10, col("orange", 0))
    hspan(px, 11, 11, 20, col("orange", 0))

    # 3. Large brass screw cap centered on top (y = 0..4, x = 11..20)
    hspan(px, 0, 13, 18, col("yellow", 0))

    hspan(px, 1, 11, 12, col("yellow", 0))
    hspan(px, 1, 13, 14, col("yellow", 5))
    hspan(px, 1, 15, 17, col("yellow", 4))
    put(px, 18, 1, col("yellow", 3))
    hspan(px, 1, 19, 20, col("yellow", 0))

    put(px, 11, 2, col("yellow", 0))
    hspan(px, 2, 12, 13, col("yellow", 5))
    # Central screw-turn slot across top of brass cap
    hspan(px, 2, 14, 15, col("yellow", 2))
    hspan(px, 2, 16, 17, col("yellow", 1))
    put(px, 18, 2, col("yellow", 4))
    put(px, 19, 2, col("yellow", 3))
    put(px, 20, 2, col("yellow", 0))

    # Knurled cylindrical grip wall of screw cap (y = 3)
    put(px, 11, 3, col("yellow", 0))
    knurl_shades = [5, 2, 4, 2, 4, 1, 3, 1]
    for offset, s_idx in enumerate(knurl_shades):
        put(px, 12 + offset, 3, col("yellow", s_idx))
    put(px, 20, 3, col("yellow", 0))

    # Seated threaded collar outline on copper deck (y = 4)
    hspan(px, 4, 12, 19, col("yellow", 0))

    # 4. Two square iron skids underneath (left x = 6..10, right x = 21..25, y = 10..14)
    # Left square skid (5x5 outer, 3x3 inner square front face)
    hspan(px, 10, 6, 10, col("steel", 0))
    hspan(px, 14, 6, 10, col("steel", 0))
    vspan(px, 6, 11, 13, col("steel", 0))
    vspan(px, 10, 11, 13, col("steel", 0))
    put(px, 7, 11, col("steel", 5))
    put(px, 8, 11, col("steel", 5))
    put(px, 9, 11, col("steel", 4))
    put(px, 7, 12, col("steel", 4))
    put(px, 8, 12, col("steel", 3))
    put(px, 9, 12, col("steel", 2))
    put(px, 7, 13, col("steel", 3))
    put(px, 8, 13, col("steel", 2))
    put(px, 9, 13, col("steel", 1))

    # Right square skid (5x5 outer, 3x3 inner square front face)
    hspan(px, 10, 21, 25, col("steel", 0))
    hspan(px, 14, 21, 25, col("steel", 0))
    vspan(px, 21, 11, 13, col("steel", 0))
    vspan(px, 25, 11, 13, col("steel", 0))
    put(px, 22, 11, col("steel", 4))
    put(px, 23, 11, col("steel", 4))
    put(px, 24, 11, col("steel", 3))
    put(px, 22, 12, col("steel", 3))
    put(px, 23, 12, col("steel", 2))
    put(px, 24, 12, col("steel", 1))
    put(px, 22, 13, col("steel", 2))
    put(px, 23, 13, col("steel", 1))
    put(px, 24, 13, col("steel", 1))

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dwarf-hex-bolt-seat", (32, 32), draw_hex_bolt_seat()),
        ("fa-dwarf-anvil-bread-loaf", (32, 16), draw_anvil_bread_loaf()),
        ("fa-dwarf-brass-bunk-warmer", (32, 16), draw_brass_bunk_warmer()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()