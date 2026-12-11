import math
import os
from pathlib import Path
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


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(c), 255) for c in shades] for name, shades in PALETTE.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for shades in PALETTE.values() for c in shades
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def set_px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, y: int, x0: int, x1: int, color: tuple[int, int, int, int]) -> None:
    if x0 <= x1:
        for x in range(x0, x1 + 1):
            set_px(img, x, y, color)


def draw_padlock_staple() -> Image.Image:
    """32x16: Handspan-thick iron staple lying on its side, squared U bend enclosing
    a broad gap, with two blunt silver tips pointing forward."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # Contact shadows (opaque dark ramp shades under back bar, right edges, and front tips)
    hspan(img, 8, 10, 20, c("ink", 0))
    set_px(img, 21, 8, c("pavement", 0))
    for y in range(4, 13):
        set_px(img, 30, y, c("ink", 0))
    for y in range(9, 13):
        set_px(img, 10, y, c("ink", 0))
    hspan(img, 15, 4, 8, c("ink", 0))
    set_px(img, 9, 15, c("pavement", 0))
    hspan(img, 15, 24, 28, c("ink", 0))
    set_px(img, 29, 15, c("pavement", 0))

    # Squared U iron body base blocks
    draw.rectangle([3, 1, 28, 7], fill=c("kuro", 0))
    draw.rectangle([2, 2, 9, 9], fill=c("kuro", 0))
    draw.rectangle([22, 2, 29, 9], fill=c("kuro", 0))

    # Top plane of back crossbar (y = 2..4)
    hspan(img, 2, 3, 18, c("kuro", 5))
    hspan(img, 2, 5, 9, c("kuro", 6))
    hspan(img, 2, 19, 27, c("kuro", 4))
    set_px(img, 28, 2, c("kuro", 3))

    hspan(img, 3, 3, 3, c("kuro", 5))
    hspan(img, 3, 4, 19, c("kuro", 4))
    hspan(img, 3, 20, 27, c("kuro", 3))
    set_px(img, 28, 3, c("kuro", 2))

    hspan(img, 4, 3, 3, c("kuro", 5))
    hspan(img, 4, 4, 8, c("kuro", 4))
    hspan(img, 4, 9, 15, c("kuro", 4))
    hspan(img, 4, 16, 27, c("kuro", 3))
    set_px(img, 28, 4, c("kuro", 2))

    # Front vertical thickness face of back crossbar facing into the squared U gap (y = 5..7)
    hspan(img, 5, 10, 16, c("kuro", 2))
    hspan(img, 5, 17, 21, c("kuro", 1))
    set_px(img, 10, 5, c("kuro", 1))
    hspan(img, 6, 10, 21, c("kuro", 1))
    set_px(img, 13, 6, c("kuro", 2))
    set_px(img, 14, 6, c("kuro", 2))
    hspan(img, 7, 10, 21, c("kuro", 0))

    # Left iron arm top plane extending forward (x = 2..9, y = 5..8)
    for y in range(5, 9):
        set_px(img, 2, y, c("kuro", 0))
        set_px(img, 3, y, c("kuro", 5))
        hspan(img, y, 4, 6, c("kuro", 4))
        set_px(img, 7, y, c("kuro", 3))
        set_px(img, 8, y, c("kuro", 2))
        set_px(img, 9, y, c("kuro", 0))

    # Right iron arm top plane extending forward (x = 22..29, y = 5..8)
    for y in range(5, 9):
        set_px(img, 22, y, c("kuro", 0))
        set_px(img, 23, y, c("kuro", 4))
        hspan(img, y, 24, 26, c("kuro", 3))
        set_px(img, 27, y, c("kuro", 2))
        set_px(img, 28, y, c("kuro", 1) if y >= 7 else c("kuro", 2))
        set_px(img, 29, y, c("kuro", 0))

    # Forged hammer marks & iron collar detail before silver tips
    set_px(img, 11, 3, c("kuro", 3))
    set_px(img, 12, 3, c("kuro", 5))
    set_px(img, 17, 3, c("kuro", 3))
    set_px(img, 23, 3, c("kuro", 2))
    set_px(img, 5, 6, c("kuro", 5))
    set_px(img, 5, 7, c("kuro", 2))
    set_px(img, 25, 6, c("kuro", 2))
    set_px(img, 26, 7, c("kuro", 2))
    hspan(img, 8, 3, 8, c("kuro", 2))
    set_px(img, 3, 8, c("kuro", 3))
    hspan(img, 8, 23, 28, c("kuro", 1))
    set_px(img, 23, 8, c("kuro", 2))

    # Left blunt silver tip pointing forward (x = 2..9, y = 9..14)
    # Top plane of left silver tip (y = 9..11)
    set_px(img, 2, 9, c("steel", 0))
    hspan(img, 9, 3, 4, c("coolwhite", 4))
    hspan(img, 9, 5, 6, c("steel", 6))
    set_px(img, 7, 9, c("steel", 5))
    set_px(img, 8, 9, c("steel", 4))
    set_px(img, 9, 9, c("steel", 0))

    set_px(img, 2, 10, c("steel", 0))
    hspan(img, 10, 3, 4, c("white", 5))
    hspan(img, 10, 5, 6, c("coolwhite", 4))
    set_px(img, 7, 10, c("steel", 6))
    set_px(img, 8, 10, c("steel", 4))
    set_px(img, 9, 10, c("steel", 0))

    set_px(img, 2, 11, c("steel", 0))
    hspan(img, 11, 3, 4, c("white", 5))
    hspan(img, 11, 5, 6, c("steel", 6))
    hspan(img, 11, 7, 8, c("steel", 5))
    set_px(img, 9, 11, c("steel", 0))

    # Front vertical blunt face of left silver tip (y = 12..14)
    set_px(img, 2, 12, c("steel", 0))
    hspan(img, 12, 3, 4, c("steel", 5))
    hspan(img, 12, 5, 6, c("steel", 4))
    hspan(img, 12, 7, 8, c("steel", 3))
    set_px(img, 9, 12, c("steel", 0))

    set_px(img, 3, 13, c("steel", 0))
    hspan(img, 13, 4, 5, c("steel", 4))
    hspan(img, 13, 6, 7, c("steel", 3))
    set_px(img, 8, 13, c("steel", 0))
    set_px(img, 9, 13, c("ink", 0))
    set_px(img, 10, 13, c("pavement", 0))

    set_px(img, 3, 14, c("ink", 0))
    hspan(img, 14, 4, 7, c("steel", 0))
    hspan(img, 14, 8, 9, c("ink", 0))

    # Right blunt silver tip pointing forward (x = 22..29, y = 9..14)
    # Top plane of right silver tip (y = 9..11)
    set_px(img, 22, 9, c("steel", 0))
    hspan(img, 9, 23, 24, c("steel", 6))
    hspan(img, 9, 25, 26, c("steel", 5))
    hspan(img, 9, 27, 28, c("steel", 4))
    set_px(img, 29, 9, c("steel", 0))

    set_px(img, 22, 10, c("steel", 0))
    hspan(img, 10, 23, 24, c("coolwhite", 4))
    hspan(img, 10, 25, 26, c("steel", 6))
    set_px(img, 27, 10, c("steel", 5))
    set_px(img, 28, 10, c("steel", 3))
    set_px(img, 29, 10, c("steel", 0))

    set_px(img, 22, 11, c("steel", 0))
    hspan(img, 11, 23, 24, c("coolwhite", 4))
    hspan(img, 11, 25, 26, c("steel", 5))
    hspan(img, 11, 27, 28, c("steel", 4))
    set_px(img, 29, 11, c("steel", 0))

    # Front vertical blunt face of right silver tip (y = 12..14)
    set_px(img, 22, 12, c("steel", 0))
    hspan(img, 12, 23, 24, c("steel", 4))
    hspan(img, 12, 25, 26, c("steel", 3))
    hspan(img, 12, 27, 28, c("steel", 2))
    set_px(img, 29, 12, c("steel", 0))

    set_px(img, 23, 13, c("steel", 0))
    hspan(img, 13, 24, 25, c("steel", 3))
    hspan(img, 13, 26, 27, c("steel", 2))
    set_px(img, 28, 13, c("steel", 0))
    set_px(img, 29, 13, c("ink", 0))
    set_px(img, 30, 13, c("pavement", 0))

    set_px(img, 23, 14, c("ink", 0))
    hspan(img, 14, 24, 27, c("steel", 0))
    hspan(img, 14, 28, 29, c("ink", 0))

    return img


def draw_copper_wash_dolly() -> Image.Image:
    """32x32: Copper laundry pounder standing on three broad lobes, with a dark
    wooden shaft and a thick horizontal grip across the top."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow & dark arch hollows under the three copper lobes
    hspan(img, 25, 10, 10, c("ink", 0))
    hspan(img, 25, 21, 21, c("ink", 0))
    hspan(img, 26, 10, 10, c("ink", 0))
    hspan(img, 26, 21, 21, c("ink", 0))
    set_px(img, 28, 26, c("ink", 0))
    hspan(img, 27, 4, 10, c("ink", 0))
    hspan(img, 27, 21, 27, c("ink", 0))
    set_px(img, 28, 27, c("pavement", 0))
    hspan(img, 28, 5, 11, c("ink", 0))
    hspan(img, 28, 20, 26, c("ink", 0))
    set_px(img, 27, 28, c("pavement", 0))
    hspan(img, 29, 12, 20, c("ink", 0))
    hspan(img, 30, 13, 19, c("ink", 0))
    set_px(img, 20, 30, c("pavement", 0))

    # Thick horizontal dark wooden grip across the top (x = 5..26, y = 1..7)
    hspan(img, 1, 7, 24, c("darkwood", 0))

    # Grip top plane (y = 2..4)
    set_px(img, 6, 2, c("darkwood", 0))
    hspan(img, 2, 7, 15, c("darkwood", 5))
    hspan(img, 2, 8, 11, c("wood", 5))
    hspan(img, 2, 16, 24, c("darkwood", 4))
    set_px(img, 25, 2, c("darkwood", 0))

    set_px(img, 5, 3, c("darkwood", 0))
    hspan(img, 3, 6, 13, c("darkwood", 4))
    # Central shaft tenon end-grain visible in top plane
    set_px(img, 14, 3, c("darkwood", 2))
    set_px(img, 15, 3, c("darkwood", 5))
    set_px(img, 16, 3, c("darkwood", 4))
    set_px(img, 17, 3, c("darkwood", 1))
    hspan(img, 3, 18, 24, c("darkwood", 4))
    set_px(img, 25, 3, c("darkwood", 3))
    set_px(img, 26, 3, c("darkwood", 0))

    set_px(img, 5, 4, c("darkwood", 0))
    hspan(img, 4, 6, 13, c("darkwood", 5))
    hspan(img, 4, 14, 20, c("darkwood", 4))
    hspan(img, 4, 21, 25, c("darkwood", 3))
    set_px(img, 26, 4, c("darkwood", 0))

    # Grip front face (y = 5..7)
    set_px(img, 5, 5, c("darkwood", 0))
    hspan(img, 5, 6, 13, c("darkwood", 3))
    hspan(img, 5, 14, 23, c("darkwood", 2))
    hspan(img, 5, 24, 25, c("darkwood", 1))
    set_px(img, 26, 5, c("darkwood", 0))

    set_px(img, 5, 6, c("darkwood", 0))
    hspan(img, 6, 6, 11, c("darkwood", 2))
    set_px(img, 9, 6, c("darkwood", 3))
    hspan(img, 6, 12, 25, c("darkwood", 1))
    set_px(img, 20, 6, c("darkwood", 2))
    set_px(img, 26, 6, c("darkwood", 0))

    hspan(img, 7, 6, 12, c("darkwood", 0))
    set_px(img, 13, 7, c("darkwood", 0))
    hspan(img, 7, 14, 15, c("darkwood", 2))
    hspan(img, 7, 16, 17, c("darkwood", 1))
    set_px(img, 18, 7, c("darkwood", 0))
    hspan(img, 7, 19, 25, c("darkwood", 0))

    # Dark wooden vertical shaft (x = 13..18, y = 8..16)
    set_px(img, 13, 8, c("darkwood", 0))
    hspan(img, 8, 14, 15, c("darkwood", 2))
    hspan(img, 8, 16, 17, c("darkwood", 1))
    set_px(img, 18, 8, c("darkwood", 0))

    for y in range(9, 16):
        set_px(img, 13, y, c("darkwood", 0))
        set_px(img, 14, y, c("darkwood", 5) if y != 11 else c("darkwood", 4))
        set_px(img, 15, y, c("darkwood", 4) if y != 13 else c("darkwood", 3))
        set_px(img, 16, y, c("darkwood", 3) if y != 12 else c("darkwood", 2))
        set_px(img, 17, y, c("darkwood", 1))
        set_px(img, 18, y, c("darkwood", 0))
    set_px(img, 15, 10, c("darkwood", 5))

    # Copper socket collar & 3/4 elliptical rim around shaft base (y = 14..17)
    hspan(img, 14, 11, 12, c("aka", 0))
    hspan(img, 14, 19, 20, c("aka", 0))

    set_px(img, 10, 15, c("aka", 0))
    set_px(img, 11, 15, c("aka", 6))
    set_px(img, 12, 15, c("aka", 5))
    set_px(img, 19, 15, c("aka", 3))
    set_px(img, 20, 15, c("aka", 2))
    set_px(img, 21, 15, c("aka", 0))

    set_px(img, 10, 16, c("aka", 0))
    set_px(img, 11, 16, c("aka", 6))
    hspan(img, 16, 12, 13, c("aka", 7))
    hspan(img, 16, 14, 17, c("darkwood", 0))
    hspan(img, 16, 18, 19, c("aka", 4))
    set_px(img, 20, 16, c("aka", 2))
    set_px(img, 21, 16, c("aka", 0))

    set_px(img, 9, 17, c("aka", 0))
    hspan(img, 17, 10, 11, c("aka", 6))
    set_px(img, 12, 17, c("aka", 7))
    hspan(img, 17, 13, 15, c("aka", 5))
    hspan(img, 17, 16, 18, c("aka", 4))
    set_px(img, 19, 17, c("aka", 5))
    hspan(img, 17, 20, 21, c("aka", 2))
    set_px(img, 22, 17, c("aka", 0))

    # Upper copper bell dome top plane (y = 18..20)
    hspan(img, 18, 7, 8, c("aka", 0))
    hspan(img, 18, 9, 11, c("aka", 6))
    set_px(img, 12, 18, c("aka", 7))
    hspan(img, 18, 13, 15, c("orange", 4))
    set_px(img, 16, 18, c("aka", 5))
    hspan(img, 18, 17, 19, c("aka", 4))
    set_px(img, 20, 18, c("aka", 3))
    hspan(img, 18, 21, 22, c("aka", 2))
    hspan(img, 18, 23, 24, c("aka", 0))

    hspan(img, 19, 5, 6, c("aka", 0))
    hspan(img, 19, 7, 9, c("aka", 6))
    set_px(img, 10, 19, c("aka", 5))
    set_px(img, 11, 19, c("aka", 3))
    hspan(img, 19, 12, 14, c("aka", 6))
    hspan(img, 19, 15, 16, c("orange", 4))
    hspan(img, 19, 17, 19, c("aka", 4))
    set_px(img, 20, 19, c("aka", 2))
    hspan(img, 19, 21, 22, c("aka", 4))
    hspan(img, 19, 23, 24, c("aka", 3))
    hspan(img, 19, 25, 26, c("aka", 0))

    # Three broad copper lobes flaring out and standing on the ground (y = 20..29)
    # Row 20: broad top shoulders of Left, Front-Center, and Right lobes
    set_px(img, 4, 20, c("aka", 0))
    hspan(img, 20, 5, 6, c("aka", 7))
    set_px(img, 7, 20, c("aka", 6))
    hspan(img, 20, 8, 9, c("aka", 5))
    set_px(img, 10, 20, c("aka", 3))
    set_px(img, 11, 20, c("aka", 2))
    hspan(img, 20, 12, 14, c("aka", 6))
    set_px(img, 15, 20, c("orange", 4))
    hspan(img, 20, 16, 18, c("aka", 5))
    set_px(img, 19, 20, c("aka", 3))
    set_px(img, 20, 20, c("aka", 2))
    hspan(img, 20, 21, 23, c("aka", 5))
    hspan(img, 20, 24, 25, c("aka", 3))
    set_px(img, 26, 20, c("aka", 2))
    set_px(img, 27, 20, c("aka", 0))

    # Row 21
    set_px(img, 3, 21, c("aka", 0))
    hspan(img, 21, 4, 5, c("aka", 7))
    set_px(img, 6, 21, c("aka", 6))
    hspan(img, 21, 7, 8, c("orange", 3))
    set_px(img, 9, 21, c("aka", 4))
    set_px(img, 10, 21, c("aka", 2))
    set_px(img, 11, 21, c("aka", 1))
    hspan(img, 21, 12, 14, c("aka", 7))
    set_px(img, 15, 21, c("aka", 6))
    hspan(img, 21, 16, 17, c("orange", 3))
    set_px(img, 18, 21, c("aka", 4))
    set_px(img, 19, 21, c("aka", 3))
    set_px(img, 20, 21, c("aka", 1))
    hspan(img, 21, 21, 22, c("aka", 5))
    set_px(img, 23, 21, c("aka", 4))
    hspan(img, 21, 24, 26, c("aka", 3))
    set_px(img, 27, 21, c("aka", 1))
    set_px(img, 28, 21, c("aka", 0))

    # Row 22
    set_px(img, 3, 22, c("aka", 0))
    hspan(img, 22, 4, 6, c("aka", 5))
    hspan(img, 22, 7, 9, c("aka", 4))
    set_px(img, 10, 22, c("aka", 2))
    set_px(img, 11, 22, c("aka", 1))
    hspan(img, 22, 12, 14, c("aka", 6))
    set_px(img, 15, 22, c("orange", 4))
    hspan(img, 22, 16, 18, c("aka", 4))
    set_px(img, 19, 22, c("aka", 3))
    set_px(img, 20, 22, c("aka", 1))
    hspan(img, 22, 21, 23, c("aka", 4))
    hspan(img, 22, 24, 26, c("aka", 2))
    set_px(img, 27, 22, c("aka", 1))
    set_px(img, 28, 22, c("aka", 0))

    # Row 23: deep vertical creases separating the 3 broad lobes
    set_px(img, 3, 23, c("aka", 0))
    hspan(img, 23, 4, 6, c("aka", 5))
    set_px(img, 7, 23, c("orange", 2))
    set_px(img, 8, 23, c("aka", 4))
    hspan(img, 23, 9, 10, c("aka", 2))
    set_px(img, 11, 23, c("aka", 0))
    hspan(img, 23, 12, 14, c("aka", 5))
    set_px(img, 15, 23, c("orange", 3))
    hspan(img, 23, 16, 17, c("aka", 4))
    set_px(img, 18, 23, c("aka", 3))
    set_px(img, 19, 23, c("aka", 2))
    set_px(img, 20, 23, c("aka", 0))
    hspan(img, 23, 21, 23, c("aka", 3))
    hspan(img, 23, 24, 26, c("aka", 2))
    set_px(img, 27, 23, c("aka", 1))
    set_px(img, 28, 23, c("aka", 0))

    # Row 24
    set_px(img, 3, 24, c("aka", 0))
    hspan(img, 24, 4, 5, c("aka", 4))
    hspan(img, 24, 6, 8, c("aka", 3))
    set_px(img, 9, 24, c("aka", 2))
    hspan(img, 24, 10, 11, c("aka", 0))
    hspan(img, 24, 12, 14, c("aka", 5))
    set_px(img, 15, 24, c("orange", 2))
    hspan(img, 24, 16, 17, c("aka", 3))
    hspan(img, 24, 18, 19, c("aka", 2))
    hspan(img, 24, 20, 21, c("aka", 0))
    hspan(img, 24, 22, 23, c("aka", 3))
    set_px(img, 24, 24, c("aka", 2))
    hspan(img, 24, 25, 27, c("aka", 1))
    set_px(img, 28, 24, c("aka", 0))

    # Row 25: arched cutouts open between Left, Center, and Right lobes
    set_px(img, 3, 25, c("aka", 0))
    hspan(img, 25, 4, 5, c("aka", 4))
    hspan(img, 25, 6, 7, c("aka", 3))
    set_px(img, 8, 25, c("aka", 1))
    set_px(img, 9, 25, c("aka", 0))
    set_px(img, 11, 25, c("aka", 0))
    hspan(img, 25, 12, 14, c("aka", 4))
    hspan(img, 25, 15, 17, c("aka", 3))
    hspan(img, 25, 18, 19, c("aka", 2))
    set_px(img, 20, 25, c("aka", 0))
    set_px(img, 22, 25, c("aka", 0))
    hspan(img, 25, 23, 25, c("aka", 2))
    hspan(img, 25, 26, 27, c("aka", 1))
    set_px(img, 28, 25, c("aka", 0))

    # Row 26
    set_px(img, 4, 26, c("aka", 0))
    hspan(img, 26, 5, 6, c("aka", 3))
    hspan(img, 26, 7, 8, c("aka", 2))
    set_px(img, 9, 26, c("aka", 0))
    set_px(img, 11, 26, c("aka", 0))
    hspan(img, 26, 12, 14, c("aka", 4))
    hspan(img, 26, 15, 17, c("aka", 3))
    hspan(img, 26, 18, 19, c("aka", 2))
    set_px(img, 20, 26, c("aka", 0))
    set_px(img, 22, 26, c("aka", 0))
    hspan(img, 26, 23, 24, c("aka", 2))
    hspan(img, 26, 25, 26, c("aka", 1))
    set_px(img, 27, 26, c("aka", 0))

    # Row 27: Left and Right broad lobes rest on ground; Center lobe projects forward
    hspan(img, 27, 5, 8, c("aka", 0))
    set_px(img, 11, 27, c("aka", 0))
    hspan(img, 27, 12, 14, c("aka", 3))
    hspan(img, 27, 15, 17, c("aka", 2))
    hspan(img, 27, 18, 19, c("aka", 1))
    set_px(img, 20, 27, c("aka", 0))
    hspan(img, 27, 23, 26, c("aka", 0))

    # Row 28..29: Front-Center broad lobe bottom
    set_px(img, 12, 28, c("aka", 0))
    hspan(img, 28, 13, 15, c("aka", 2))
    hspan(img, 28, 16, 18, c("aka", 1))
    set_px(img, 19, 28, c("aka", 0))
    hspan(img, 29, 13, 18, c("aka", 0))

    return img


def draw_iron_fountain_bowl() -> Image.Image:
    """32x32: Unfinished iron fountain bowl resting on its flat foot, with six broad
    petals around an empty copper-colored interior and one low petal facing forward."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow beneath the flat foot
    set_px(img, 24, 27, c("ink", 0))
    set_px(img, 24, 28, c("ink", 0))
    hspan(img, 29, 8, 9, c("ink", 0))
    hspan(img, 29, 22, 23, c("ink", 0))
    set_px(img, 24, 29, c("pavement", 0))
    hspan(img, 30, 10, 22, c("ink", 0))
    set_px(img, 23, 30, c("pavement", 0))

    def copper_basin_color(x: int, y: int) -> tuple[int, int, int, int]:
        # Concave copper bowl shading: top-left inner wall shadowed by overhanging rim,
        # bottom-right inner wall and basin floor illuminated by top-left light.
        dx = (x - 15.5) / 10.5
        dy = (y - 11.0) / 6.5
        lit = dx * 0.55 + dy * 0.65
        if lit < -0.38:
            return c("aka", 1)
        if lit < -0.15:
            return c("aka", 2)
        if lit < 0.08:
            return c("aka", 3) if (x + y) % 3 != 0 else c("orange", 1)
        if lit < 0.30:
            return c("aka", 4) if (x + y) % 4 != 0 else c("orange", 2)
        if lit < 0.52:
            return c("aka", 5) if (x * 3 + y) % 4 != 0 else c("orange", 3)
        if lit < 0.72:
            return c("aka", 6) if (x + y) % 3 != 0 else c("orange", 4)
        return c("aka", 7)

    # Row 2..4: Petal 1 (Back-Center) apex + V-notches at x=10,21 + Petals 2 & 3 apexes
    hspan(img, 2, 13, 18, c("kuro", 0))

    set_px(img, 11, 3, c("kuro", 0))
    hspan(img, 3, 12, 16, c("kuro", 5))
    hspan(img, 3, 17, 19, c("kuro", 4))
    set_px(img, 20, 3, c("kuro", 0))

    # Row 4: x=10 and x=21 remain transparent for crisp V-notches around Petal 1
    hspan(img, 4, 6, 9, c("kuro", 0))
    set_px(img, 11, 4, c("kuro", 0))
    hspan(img, 4, 12, 15, c("kuro", 4))
    hspan(img, 4, 16, 19, c("kuro", 3))
    set_px(img, 20, 4, c("kuro", 0))
    hspan(img, 4, 22, 25, c("kuro", 0))

    # Row 5: Petals 2 (Upper-Left) & 3 (Upper-Right) rims + copper interior start
    hspan(img, 5, 4, 5, c("kuro", 0))
    hspan(img, 5, 6, 8, c("kuro", 5))
    set_px(img, 9, 5, c("kuro", 4))
    hspan(img, 5, 10, 11, c("kuro", 1))
    for x in range(12, 20):
        set_px(img, x, 5, c("aka", 1))
    hspan(img, 5, 20, 21, c("kuro", 1))
    hspan(img, 5, 22, 24, c("kuro", 4))
    set_px(img, 25, 5, c("kuro", 3))
    hspan(img, 5, 26, 27, c("kuro", 0))

    # Row 6..9: Upper-Left (Petal 2) and Upper-Right (Petal 3) broad arches
    upper_rows = [
        (6, 3, 28, 6, 25),
        (7, 2, 29, 5, 26),
        (8, 2, 29, 4, 27),
        (9, 3, 28, 5, 26),
    ]
    for y, x_out_l, x_out_r, x_in_l, x_in_r in upper_rows:
        set_px(img, x_out_l, y, c("kuro", 0))
        hspan(img, y, x_out_l + 1, x_in_l, c("kuro", 5) if y <= 8 else c("kuro", 4))
        if y == 7:
            set_px(img, x_out_l + 1, y, c("kuro", 6))
        for x in range(x_in_l + 1, x_in_r):
            set_px(img, x, y, copper_basin_color(x, y))
        hspan(img, y, x_in_r, x_out_r - 1, c("kuro", 3) if y <= 8 else c("kuro", 2))
        set_px(img, x_out_r, y, c("kuro", 0))

    # Subtle radial copper petal-flute lines from top notches
    set_px(img, 11, 6, c("aka", 1))
    set_px(img, 12, 7, c("aka", 1))
    set_px(img, 20, 6, c("aka", 2))
    set_px(img, 19, 7, c("aka", 2))

    # Row 10: Side V-notches at x=2..3 and x=28..29 separating Upper & Lower side petals
    set_px(img, 4, 10, c("kuro", 0))
    set_px(img, 5, 10, c("kuro", 2))
    set_px(img, 6, 10, c("kuro", 3))
    for x in range(7, 25):
        set_px(img, x, 10, copper_basin_color(x, 10))
    set_px(img, 7, 10, c("aka", 1))
    set_px(img, 8, 10, c("aka", 2))
    set_px(img, 23, 10, c("aka", 4))
    set_px(img, 24, 10, c("aka", 3))
    set_px(img, 25, 10, c("kuro", 2))
    set_px(img, 26, 10, c("kuro", 1))
    set_px(img, 27, 10, c("kuro", 0))

    # Row 11..14: Lower-Left (Petal 4) and Lower-Right (Petal 5) broad petals
    lower_rows = [
        (11, 3, 28, 5, 26),
        (12, 2, 29, 4, 27),
        (13, 2, 29, 5, 26),
        (14, 2, 29, 6, 25),
    ]
    for y, x_out_l, x_out_r, x_in_l, x_in_r in lower_rows:
        set_px(img, x_out_l, y, c("kuro", 0))
        hspan(img, y, x_out_l + 1, x_in_l, c("kuro", 5) if y <= 12 else c("kuro", 4))
        if y == 12:
            set_px(img, 3, y, c("kuro", 6))
        for x in range(x_in_l + 1, x_in_r):
            set_px(img, x, y, copper_basin_color(x, y))
        hspan(img, y, x_in_r, x_out_r - 1, c("kuro", 3) if y <= 12 else c("kuro", 2))
        set_px(img, x_out_r, y, c("kuro", 0))

    # Dry central drain socket inside the empty copper basin
    hspan(img, 11, 15, 16, c("aka", 2))
    hspan(img, 12, 15, 16, c("aka", 0))
    set_px(img, 14, 12, c("aka", 2))
    set_px(img, 17, 12, c("aka", 5))
    hspan(img, 13, 15, 16, c("aka", 6))

    # Row 15: Petals 4 & 5 close their raised front rims while center (x=12..19)
    # drops down into Petal 6 (the low petal facing forward), exposing copper interior!
    set_px(img, 3, 15, c("kuro", 0))
    hspan(img, 15, 4, 7, c("kuro", 5))
    hspan(img, 15, 8, 10, c("kuro", 4))
    set_px(img, 11, 15, c("kuro", 1))  # Left step-down wall into low petal
    for x in range(12, 20):
        set_px(img, x, 15, copper_basin_color(x, 15))
    set_px(img, 12, 15, c("aka", 2))  # Shadow cast by left step-down wall
    set_px(img, 20, 15, c("kuro", 4))  # Lit inner edge of right step-down wall
    hspan(img, 15, 21, 24, c("kuro", 3))
    hspan(img, 15, 25, 27, c("kuro", 2))
    set_px(img, 28, 15, c("kuro", 0))

    # Row 16: Front lip of Petals 4 & 5 + low petal copper spillway throat
    set_px(img, 4, 16, c("kuro", 0))
    hspan(img, 16, 5, 8, c("kuro", 3))
    hspan(img, 16, 9, 10, c("kuro", 2))
    set_px(img, 11, 16, c("kuro", 1))
    for x in range(12, 20):
        set_px(img, x, 16, copper_basin_color(x, 16))
    set_px(img, 12, 16, c("aka", 2))
    set_px(img, 20, 16, c("kuro", 3))
    hspan(img, 16, 21, 24, c("kuro", 2))
    hspan(img, 16, 25, 26, c("kuro", 1))
    set_px(img, 27, 16, c("kuro", 0))

    # Row 17: Step-down notches at x=10,21 + copper reaching front of low petal
    set_px(img, 4, 17, c("kuro", 0))
    hspan(img, 17, 5, 7, c("kuro", 3))
    hspan(img, 17, 8, 9, c("kuro", 2))
    set_px(img, 10, 17, c("kuro", 0))
    set_px(img, 11, 17, c("kuro", 4))
    set_px(img, 12, 17, c("kuro", 4))
    for x in range(13, 19):
        set_px(img, x, 17, copper_basin_color(x, 17))
    set_px(img, 19, 17, c("kuro", 3))
    set_px(img, 20, 17, c("kuro", 3))
    set_px(img, 21, 17, c("kuro", 0))
    hspan(img, 17, 22, 24, c("kuro", 2))
    hspan(img, 17, 25, 26, c("kuro", 1))
    set_px(img, 27, 17, c("kuro", 0))

    # Row 18..19: Broad curved iron lip top plane of the low petal facing forward (x=11..20)
    # flanked by the curved cast-iron underside of the bowl
    set_px(img, 5, 18, c("kuro", 0))
    hspan(img, 18, 6, 8, c("kuro", 3))
    set_px(img, 9, 18, c("kuro", 2))
    set_px(img, 10, 18, c("kuro", 1))
    hspan(img, 18, 11, 15, c("kuro", 5))
    hspan(img, 18, 16, 19, c("kuro", 4))
    set_px(img, 20, 18, c("kuro", 3))
    set_px(img, 21, 18, c("kuro", 0))
    hspan(img, 18, 22, 23, c("kuro", 2))
    hspan(img, 18, 24, 25, c("kuro", 1))
    set_px(img, 26, 18, c("kuro", 0))

    set_px(img, 6, 19, c("kuro", 0))
    hspan(img, 19, 7, 8, c("kuro", 3))
    set_px(img, 9, 19, c("kuro", 2))
    set_px(img, 10, 19, c("kuro", 0))
    set_px(img, 11, 19, c("kuro", 4))
    hspan(img, 19, 12, 15, c("kuro", 5))
    hspan(img, 19, 16, 18, c("kuro", 4))
    hspan(img, 19, 19, 20, c("kuro", 3))
    set_px(img, 21, 19, c("kuro", 0))
    hspan(img, 19, 22, 24, c("kuro", 1))
    set_px(img, 25, 19, c("kuro", 0))

    # Row 20..22: Thick vertical front face of the low forward petal overhanging bowl belly
    set_px(img, 7, 20, c("kuro", 0))
    hspan(img, 20, 8, 9, c("kuro", 2))
    set_px(img, 10, 20, c("kuro", 0))
    hspan(img, 20, 11, 14, c("kuro", 3))
    hspan(img, 20, 15, 18, c("kuro", 2))
    hspan(img, 20, 19, 20, c("kuro", 1))
    set_px(img, 21, 20, c("kuro", 0))
    hspan(img, 20, 22, 23, c("kuro", 1))
    set_px(img, 24, 20, c("kuro", 0))

    set_px(img, 8, 21, c("kuro", 0))
    hspan(img, 21, 9, 10, c("kuro", 2))
    set_px(img, 11, 21, c("kuro", 0))
    hspan(img, 21, 12, 15, c("kuro", 2))
    hspan(img, 21, 16, 19, c("kuro", 1))
    set_px(img, 20, 21, c("kuro", 0))
    hspan(img, 21, 21, 22, c("kuro", 1))
    set_px(img, 23, 21, c("kuro", 0))

    set_px(img, 9, 22, c("kuro", 0))
    hspan(img, 22, 10, 11, c("kuro", 2))
    hspan(img, 22, 12, 19, c("kuro", 0))  # Bottom edge of overhanging low petal
    hspan(img, 22, 20, 21, c("kuro", 1))
    set_px(img, 22, 22, c("kuro", 0))

    # Row 23..24: Lower unfinished iron bowl waist
    set_px(img, 10, 23, c("kuro", 0))
    hspan(img, 23, 11, 12, c("kuro", 2))
    hspan(img, 23, 13, 20, c("kuro", 1))
    set_px(img, 21, 23, c("kuro", 0))

    set_px(img, 10, 24, c("kuro", 0))
    hspan(img, 24, 11, 13, c("kuro", 3))
    hspan(img, 24, 14, 16, c("kuro", 2))
    hspan(img, 24, 17, 20, c("kuro", 1))
    set_px(img, 21, 24, c("kuro", 0))

    # Unfinished cast-iron rough pitting accents
    set_px(img, 7, 18, c("kuro", 2))
    set_px(img, 14, 18, c("kuro", 4))
    set_px(img, 23, 17, c("kuro", 1))

    # Row 25..29: Flat circular iron foot (x = 8..23)
    set_px(img, 8, 25, c("kuro", 0))
    hspan(img, 25, 9, 10, c("kuro", 5))
    set_px(img, 11, 25, c("kuro", 4))
    hspan(img, 25, 12, 19, c("kuro", 1))
    hspan(img, 25, 20, 21, c("kuro", 3))
    set_px(img, 22, 25, c("kuro", 2))
    set_px(img, 23, 25, c("kuro", 0))

    set_px(img, 8, 26, c("kuro", 0))
    hspan(img, 26, 9, 14, c("kuro", 4))
    hspan(img, 26, 10, 12, c("kuro", 5))
    hspan(img, 26, 15, 19, c("kuro", 3))
    hspan(img, 26, 20, 22, c("kuro", 2))
    set_px(img, 23, 26, c("kuro", 0))

    set_px(img, 8, 27, c("kuro", 0))
    hspan(img, 27, 9, 13, c("kuro", 3))
    hspan(img, 27, 14, 18, c("kuro", 2))
    hspan(img, 27, 19, 22, c("kuro", 1))
    set_px(img, 23, 27, c("kuro", 0))

    hspan(img, 28, 8, 9, c("kuro", 0))
    hspan(img, 28, 10, 14, c("kuro", 2))
    hspan(img, 28, 15, 21, c("kuro", 1))
    hspan(img, 28, 22, 23, c("kuro", 0))

    hspan(img, 29, 10, 21, c("kuro", 0))

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    pixels = img.load()
    opaque = 0
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255:
                opaque += 1
                if (r, g, b) not in VALID_RGB:
                    raise ValueError(
                        f"{sprite_id}: non-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                    )
    if opaque == 0:
        raise ValueError(f"{sprite_id}: sprite has no opaque pixels")


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    random.seed(1337)
    _ = math.pi  # keep math imported cleanly for deterministic geometry helpers

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-giants-padlock-staple", (32, 16), draw_padlock_staple()),
        ("fa-copper-wash-dolly", (32, 32), draw_copper_wash_dolly()),
        ("fa-iron-fountain-bowl", (32, 32), draw_iron_fountain_bowl()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()