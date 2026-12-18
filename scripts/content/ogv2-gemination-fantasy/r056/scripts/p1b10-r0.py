import math
import os
from pathlib import Path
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
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


PALETTE_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    ramp: [(*hex_to_rgb(c), 255) for c in colors]
    for ramp, colors in PALETTE_HEX.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(c) for colors in PALETTE_HEX.values() for c in colors
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return PALETTE_RGBA[ramp][idx]


def px(img: Image.Image, x: int, y: int, c: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), c)


def hspan(img: Image.Image, y: int, x0: int, x1: int, c: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, c)


def vspan(img: Image.Image, x: int, y0: int, y1: int, c: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, c)


def rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    c: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=c)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: illegal RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_hunting_lodge_boot_trunk() -> Image.Image:
    rng = random.Random(101)
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # Ground contact shadow (opaque dark ink shades)
    hspan(img, 29, 3, 45, col("ink", 0))
    px(img, 2, 29, col("ink", 1))
    px(img, 46, 29, col("ink", 1))
    hspan(img, 30, 5, 44, col("ink", 1))
    vspan(img, 46, 21, 28, col("ink", 1))

    # --- Raised pine lid (x=3..44, y=2..11) ---
    rect(img, 3, 2, 44, 11, col("cedar", 0))
    # Top thickness of open lid (top-left lit)
    hspan(img, 3, 4, 28, col("cedar", 6))
    hspan(img, 3, 29, 43, col("cedar", 5))
    # Inner lid frame stiles & rails
    vspan(img, 4, 4, 10, col("cedar", 5))
    vspan(img, 5, 4, 10, col("cedar", 4))
    vspan(img, 42, 4, 10, col("cedar", 3))
    vspan(img, 43, 4, 10, col("cedar", 2))
    hspan(img, 4, 6, 30, col("cedar", 4))
    hspan(img, 4, 31, 41, col("cedar", 3))
    hspan(img, 10, 4, 43, col("cedar", 2))

    # Recessed lid underside panel (x=6..41, y=5..9)
    rect(img, 6, 5, 30, 9, col("cedar", 3))
    rect(img, 31, 5, 41, 9, col("cedar", 2))
    hspan(img, 5, 6, 41, col("cedar", 1))  # top inner shadow of recess
    vspan(img, 6, 5, 9, col("cedar", 2))   # left inner shadow of recess
    hspan(img, 9, 7, 37, col("cedar", 4))  # bottom catch-light of recess
    # Subtle pine plank grain in lid recess
    for gx in range(9, 20):
        if rng.random() < 0.7:
            px(img, gx, 7, col("cedar", 4))
    for gx in range(27, 36):
        if rng.random() < 0.65:
            px(img, gx, 7, col("cedar", 3))

    # Forged iron lid corner brackets & top center lock hasp
    rect(img, 3, 2, 5, 4, col("steel", 0))
    px(img, 4, 2, col("steel", 4))
    px(img, 4, 3, col("steel", 5))
    px(img, 3, 3, col("steel", 2))

    rect(img, 42, 2, 44, 4, col("steel", 0))
    px(img, 43, 2, col("steel", 3))
    px(img, 43, 3, col("steel", 4))
    px(img, 44, 3, col("steel", 1))

    rect(img, 22, 2, 25, 6, col("steel", 0))
    hspan(img, 2, 23, 24, col("steel", 4))
    hspan(img, 3, 23, 24, col("steel", 3))
    px(img, 23, 4, col("steel", 4))
    px(img, 24, 4, col("steel", 2))
    px(img, 23, 5, col("steel", 1))
    px(img, 24, 5, col("steel", 2))

    # --- Shallow pine trunk base (x=2..45, y=11..28) ---
    rect(img, 2, 11, 45, 28, col("wood", 0))

    # Back rim & hinges connecting lid to trunk base
    hspan(img, 11, 3, 44, col("cedar", 1))
    for hx in (13, 32):
        rect(img, hx, 10, hx + 2, 12, col("steel", 0))
        px(img, hx + 1, 10, col("steel", 3))
        px(img, hx + 1, 11, col("steel", 4))
        px(img, hx + 1, 12, col("steel", 2))

    # Side & front top-plane pine walls (y=12..20)
    vspan(img, 3, 12, 17, col("cedar", 6))
    vspan(img, 3, 18, 20, col("cedar", 5))
    vspan(img, 4, 12, 19, col("cedar", 4))
    vspan(img, 43, 12, 19, col("cedar", 3))
    vspan(img, 44, 12, 20, col("cedar", 2))

    # Open shallow trunk interior walls & shadowed bed (x=5..42, y=12..19)
    rect(img, 5, 12, 42, 19, col("wood", 1))
    hspan(img, 12, 5, 42, col("cedar", 2))
    hspan(img, 13, 5, 42, col("wood", 2))
    vspan(img, 5, 12, 19, col("wood", 0))
    vspan(img, 42, 13, 19, col("cedar", 2))
    hspan(img, 16, 6, 41, col("wood", 0))  # interior floorboard seam

    # Front rim top plane of trunk base (y=20..21)
    hspan(img, 20, 3, 29, col("cedar", 6))
    hspan(img, 20, 30, 44, col("cedar", 5))
    hspan(img, 21, 3, 31, col("cedar", 4))
    hspan(img, 21, 32, 44, col("cedar", 3))

    # Front vertical face of shallow pine trunk (y=22..27)
    hspan(img, 22, 3, 44, col("cedar", 2))  # lip overhang shadow
    rect(img, 3, 23, 29, 24, col("cedar", 4))
    rect(img, 30, 23, 44, 24, col("cedar", 3))
    hspan(img, 23, 8, 18, col("cedar", 5))  # upper plank highlight streak
    px(img, 34, 23, col("cedar", 2))        # pine knot
    px(img, 35, 24, col("cedar", 2))
    hspan(img, 25, 3, 44, col("cedar", 1))  # horizontal plank seam
    rect(img, 3, 26, 27, 27, col("cedar", 3))
    rect(img, 28, 26, 44, 27, col("cedar", 2))
    hspan(img, 26, 10, 19, col("cedar", 4))  # lower plank grain highlight

    # Front iron corner straps & central keyhole escutcheon
    rect(img, 2, 20, 5, 28, col("steel", 0))
    vspan(img, 3, 21, 27, col("steel", 3))
    vspan(img, 4, 21, 27, col("steel", 2))
    px(img, 3, 20, col("steel", 4))
    px(img, 4, 23, col("steel", 5))
    px(img, 4, 26, col("steel", 5))

    rect(img, 42, 20, 45, 28, col("steel", 0))
    vspan(img, 43, 21, 27, col("steel", 2))
    vspan(img, 44, 21, 27, col("steel", 1))
    px(img, 43, 20, col("steel", 3))
    px(img, 43, 23, col("steel", 4))
    px(img, 43, 26, col("steel", 4))

    rect(img, 21, 21, 26, 26, col("steel", 0))
    rect(img, 22, 22, 23, 25, col("steel", 3))
    rect(img, 24, 22, 25, 25, col("steel", 2))
    px(img, 22, 22, col("steel", 5))
    vspan(img, 23, 23, 24, col("steel", 0))
    vspan(img, 24, 23, 24, col("steel", 0))

    # --- Two tall riding boots laid heel-to-toe inside trunk ---
    # Boot 1 (upper/back track): cuff turned up on LEFT against raised lid (x=6..12, y=5..12),
    # long shaft running right (x=11..28, y=10..14), heel & pointed foot on middle-right (x=28..34, y=10..17).
    dw0 = col("darkwood", 0)
    dw1 = col("darkwood", 1)
    dw2 = col("darkwood", 2)
    ch1 = col("cha", 1)
    ch2 = col("cha", 2)
    ch3 = col("cha", 3)
    ch4 = col("cha", 4)
    ch5 = col("cha", 5)
    ch6 = col("cha", 6)
    ch7 = col("cha", 7)
    brass = col("yellow", 4)
    spur = col("steel", 4)

    # Boot 1 upturned left cuff leaning against raised lid
    hspan(img, 5, 8, 10, dw0)
    px(img, 7, 6, dw0)
    hspan(img, 6, 8, 10, dw1)
    px(img, 11, 6, dw0)

    px(img, 6, 7, dw0)
    px(img, 7, 7, ch6)
    hspan(img, 7, 8, 9, dw0)
    hspan(img, 7, 10, 11, ch6)
    px(img, 12, 7, dw0)

    px(img, 6, 8, dw0)
    hspan(img, 8, 7, 8, ch7)
    hspan(img, 8, 9, 11, ch5)
    px(img, 12, 8, dw0)

    px(img, 6, 9, dw0)
    hspan(img, 9, 7, 9, ch6)
    px(img, 10, 9, brass)
    px(img, 11, 9, ch4)
    px(img, 12, 9, dw0)

    # Boot 1 tall shaft & right riding foot
    px(img, 7, 10, dw0)
    hspan(img, 10, 8, 11, ch3)
    hspan(img, 10, 12, 27, dw0)
    hspan(img, 10, 28, 31, dw0)

    px(img, 8, 11, dw0)
    hspan(img, 11, 9, 11, ch4)
    hspan(img, 11, 12, 23, ch6)
    hspan(img, 11, 24, 27, ch5)
    px(img, 28, 11, brass)
    hspan(img, 11, 29, 31, dw2)
    px(img, 32, 11, dw0)

    px(img, 9, 12, dw0)
    hspan(img, 12, 10, 26, ch4)
    hspan(img, 12, 27, 28, ch3)
    hspan(img, 12, 29, 31, ch4)
    px(img, 32, 12, dw0)
    px(img, 33, 12, spur)

    px(img, 10, 13, dw0)
    hspan(img, 13, 11, 26, ch2)
    hspan(img, 13, 27, 29, ch3)
    hspan(img, 13, 30, 32, ch5)
    px(img, 33, 13, dw0)

    hspan(img, 14, 11, 28, dw0)
    hspan(img, 14, 29, 31, ch4)
    hspan(img, 14, 32, 33, ch6)
    px(img, 34, 14, dw0)

    px(img, 28, 15, dw0)
    hspan(img, 15, 29, 33, ch3)
    px(img, 34, 15, dw0)

    px(img, 29, 16, dw0)
    hspan(img, 16, 30, 33, ch2)
    px(img, 34, 16, dw0)

    hspan(img, 17, 30, 33, dw0)

    # Boot 2 (lower/front track, heel-to-toe opposite Boot 1):
    # pointed foot on LEFT (x=12..18, y=13..18), long shaft running right (x=18..35, y=15..19),
    # cuff turned up on RIGHT against raised lid (x=35..41, y=5..16).
    hspan(img, 13, 13, 15, dw0)
    px(img, 12, 14, dw0)
    hspan(img, 14, 13, 15, ch6)
    px(img, 16, 14, dw0)

    # Boot 2 upturned right cuff leaning against raised lid
    hspan(img, 5, 37, 39, dw0)
    px(img, 36, 6, dw0)
    hspan(img, 6, 37, 39, dw1)
    px(img, 40, 6, dw0)

    px(img, 35, 7, dw0)
    px(img, 36, 7, ch6)
    hspan(img, 7, 37, 38, dw0)
    hspan(img, 7, 39, 40, ch5)
    px(img, 41, 7, dw0)

    px(img, 35, 8, dw0)
    hspan(img, 8, 36, 37, ch6)
    hspan(img, 8, 38, 40, ch5)
    px(img, 41, 8, dw0)

    px(img, 35, 9, dw0)
    hspan(img, 9, 36, 38, ch5)
    px(img, 39, 9, brass)
    px(img, 40, 9, ch4)
    px(img, 41, 9, dw0)

    px(img, 35, 10, dw0)
    hspan(img, 10, 36, 40, ch3)
    px(img, 41, 10, dw0)

    for yy in range(11, 15):
        px(img, 35, yy, dw0)
        hspan(img, yy, 36, 37, ch5)
        hspan(img, yy, 38, 39, ch4)
        px(img, 40, yy, ch2)
        px(img, 41, yy, dw0)

    # Boot 2 shaft & left heel/instep
    px(img, 12, 15, dw0)
    hspan(img, 15, 13, 16, ch5)
    px(img, 17, 15, dw0)
    hspan(img, 15, 18, 28, ch6)
    hspan(img, 15, 29, 37, ch5)
    hspan(img, 15, 38, 39, ch3)
    px(img, 40, 15, ch2)
    px(img, 41, 15, dw0)

    px(img, 12, 16, dw0)
    hspan(img, 16, 13, 17, ch4)
    hspan(img, 16, 18, 38, ch4)
    px(img, 39, 16, ch2)
    px(img, 40, 16, dw0)

    px(img, 13, 17, dw0)
    hspan(img, 17, 14, 17, ch3)
    px(img, 18, 17, brass)
    hspan(img, 17, 19, 37, ch2)
    hspan(img, 17, 38, 39, dw0)

    px(img, 14, 18, dw0)
    px(img, 15, 18, spur)
    hspan(img, 18, 16, 18, dw2)
    hspan(img, 18, 19, 36, ch1)
    px(img, 37, 18, dw0)

    hspan(img, 19, 15, 36, dw0)

    return img


def draw_canoe_rib_bread_basket() -> Image.Image:
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Soft contact shadow under canoe keel
    hspan(img, 14, 6, 25, col("ink", 0))
    px(img, 5, 14, col("ink", 1))
    px(img, 26, 14, col("ink", 1))
    hspan(img, 15, 9, 22, col("ink", 1))

    cr0 = col("cream", 0)
    cr1 = col("cream", 1)
    cr2 = col("cream", 2)
    cr3 = col("cream", 3)
    cr4 = col("cream", 4)
    cr5 = col("cream", 5)
    cr6 = col("cream", 6)

    cd0 = col("cedar", 0)
    cd1 = col("cedar", 1)
    cd2 = col("cedar", 2)
    cd3 = col("cedar", 3)
    cd4 = col("cedar", 4)
    cd5 = col("cedar", 5)

    # --- Back gunwale, pointed upswept canoe bows & visible open interior ends ---
    px(img, 2, 4, cd0)
    hspan(img, 4, 6, 9, cd0)
    hspan(img, 4, 22, 25, cd0)
    px(img, 29, 4, cd0)

    px(img, 1, 5, cd0)
    px(img, 2, 5, cd5)
    hspan(img, 5, 3, 5, cd0)
    hspan(img, 5, 6, 9, cd4)
    hspan(img, 5, 22, 25, cd3)
    hspan(img, 5, 26, 28, cd0)
    px(img, 29, 5, cd4)
    px(img, 30, 5, cd0)

    px(img, 1, 6, cr0)
    px(img, 2, 6, cd5)
    hspan(img, 6, 3, 5, cd4)
    px(img, 6, 6, cd2)
    hspan(img, 6, 7, 9, cr2)
    hspan(img, 6, 22, 24, cr2)
    px(img, 25, 6, cd3)
    hspan(img, 6, 26, 28, cd3)
    px(img, 29, 6, cd3)
    px(img, 30, 6, cr0)

    px(img, 2, 7, cr0)
    hspan(img, 7, 3, 4, cd5)
    px(img, 5, 7, cr2)
    px(img, 6, 7, cd2)
    hspan(img, 7, 7, 9, cr1)
    hspan(img, 7, 22, 24, cr1)
    px(img, 25, 7, cd2)
    px(img, 26, 7, cr3)
    hspan(img, 7, 27, 28, cd4)
    px(img, 29, 7, cr0)

    # --- One round dark loaf centered in the basket (x=9..22, y=1..8) ---
    dw0 = col("darkwood", 0)
    dw1 = col("darkwood", 1)
    dw2 = col("darkwood", 2)
    dw3 = col("darkwood", 3)
    dw4 = col("darkwood", 4)
    dw5 = col("darkwood", 5)
    sc1 = col("cha", 5)
    sc2 = col("cha", 6)

    hspan(img, 1, 13, 18, dw0)

    hspan(img, 2, 11, 12, dw0)
    hspan(img, 2, 13, 15, dw5)
    hspan(img, 2, 16, 18, dw3)
    hspan(img, 2, 19, 20, dw0)

    px(img, 10, 3, dw0)
    hspan(img, 3, 11, 13, dw5)
    hspan(img, 3, 14, 15, sc2)  # warm baked score slash 1
    hspan(img, 3, 16, 18, dw4)
    hspan(img, 3, 19, 20, dw2)
    px(img, 21, 3, dw0)

    px(img, 9, 4, dw0)
    hspan(img, 4, 10, 12, dw4)
    px(img, 13, 4, sc1)         # score slash 1 tail
    px(img, 14, 4, cr4)         # flour dust
    hspan(img, 4, 15, 16, dw3)
    hspan(img, 4, 17, 18, sc1)  # score slash 2
    hspan(img, 4, 19, 20, dw2)
    px(img, 21, 4, dw1)
    px(img, 22, 4, dw0)

    px(img, 9, 5, dw0)
    hspan(img, 5, 10, 13, dw4)
    hspan(img, 5, 14, 15, dw3)
    px(img, 16, 5, sc1)         # score slash 2 tail
    px(img, 17, 5, cr3)         # flour dust
    hspan(img, 5, 18, 19, dw2)
    hspan(img, 5, 20, 21, dw1)
    px(img, 22, 5, dw0)

    px(img, 9, 6, dw0)
    hspan(img, 6, 10, 12, dw3)
    hspan(img, 6, 13, 17, dw2)
    hspan(img, 6, 18, 21, dw1)
    px(img, 22, 6, dw0)

    px(img, 9, 7, dw0)
    hspan(img, 7, 10, 14, dw2)
    hspan(img, 7, 15, 21, dw1)
    px(img, 22, 7, dw0)

    hspan(img, 8, 10, 21, dw1)

    # --- Front gunwale, shallow birch-bark hull & 6 curved front ribs (y=8..13) ---
    # Row 8: front gunwale sweeping between left and right canoe bows
    px(img, 2, 8, cr0)
    hspan(img, 8, 3, 4, cr6)
    hspan(img, 8, 5, 16, cd5)
    hspan(img, 8, 17, 26, cd4)
    for lx in (6, 10, 14, 18, 22, 25):
        px(img, lx, 8, cd1)  # spruce-root gunwale lashings aligned with ribs
    hspan(img, 8, 27, 28, cr3)
    px(img, 29, 8, cr0)

    # Row 9: upper birch hull + curved front ribs
    px(img, 3, 9, cr0)
    hspan(img, 9, 4, 13, cr5)
    hspan(img, 9, 14, 21, cr4)
    hspan(img, 9, 22, 27, cr3)
    px(img, 28, 9, cr0)
    px(img, 6, 9, cd4)
    px(img, 9, 9, cd5)
    px(img, 10, 9, cd2)
    px(img, 14, 9, cd4)
    px(img, 15, 9, cd2)
    px(img, 18, 9, cd4)
    px(img, 22, 9, cd3)
    px(img, 25, 9, cd3)

    # Row 10: mid birch hull + lenticel marks + curved front ribs
    px(img, 3, 10, cr0)
    hspan(img, 10, 4, 12, cr5)
    hspan(img, 10, 13, 19, cr4)
    hspan(img, 10, 20, 25, cr3)
    hspan(img, 10, 26, 27, cr2)
    px(img, 28, 10, cr0)
    px(img, 8, 10, cr2)   # birch bark lenticel
    px(img, 20, 10, cr1)  # birch bark lenticel
    px(img, 6, 10, cd4)
    px(img, 9, 10, cd4)
    px(img, 14, 10, cd4)
    px(img, 18, 10, cd3)
    px(img, 22, 10, cd3)
    px(img, 25, 10, cd2)

    # Row 11: lower curved hull + ribs curving inward toward keel
    px(img, 4, 11, cr0)
    hspan(img, 11, 5, 13, cr4)
    hspan(img, 11, 14, 20, cr3)
    hspan(img, 11, 21, 26, cr2)
    px(img, 27, 11, cr0)
    px(img, 12, 11, cr2)  # birch bark lenticel
    px(img, 7, 11, cd3)   # Rib 1 curves right
    px(img, 10, 11, cd4)  # Rib 2 curves right
    px(img, 14, 11, cd3)  # Rib 3 curves down
    px(img, 17, 11, cd3)  # Rib 4 curves left
    px(img, 21, 11, cd2)  # Rib 5 curves left
    px(img, 24, 11, cd2)  # Rib 6 curves left

    # Row 12: bottom curve above keel
    hspan(img, 12, 5, 6, cr0)
    hspan(img, 12, 7, 14, cr3)
    hspan(img, 12, 15, 20, cr2)
    hspan(img, 12, 21, 24, cr1)
    hspan(img, 12, 25, 26, cr0)
    px(img, 7, 12, cd2)
    px(img, 10, 12, cd3)
    px(img, 15, 12, cd2)
    px(img, 17, 12, cd2)
    px(img, 21, 12, cd1)

    # Row 13: bottom canoe keel outline
    hspan(img, 13, 7, 24, cr0)
    for kx in (10, 15, 17, 21):
        px(img, kx, 13, cd0)

    return img


def draw_falconers_gauntlet_stand() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # Ground contact shadow
    hspan(img, 29, 5, 26, col("ink", 0))
    px(img, 4, 29, col("ink", 1))
    px(img, 27, 29, col("ink", 1))
    hspan(img, 30, 7, 25, col("ink", 1))

    w0 = col("wood", 0)
    w1 = col("wood", 1)
    w2 = col("wood", 2)
    w3 = col("wood", 3)
    w4 = col("wood", 4)
    w5 = col("wood", 5)
    w6 = col("wood", 6)

    # --- Broad oak foot in 3/4 top-down view (x=4..27, y=21..28) ---
    # Top plane (y=21..25)
    hspan(img, 21, 7, 24, w0)

    px(img, 6, 22, w0)
    hspan(img, 22, 7, 11, w5)
    hspan(img, 22, 12, 19, w2)  # cast shadow under gauntlet cuff
    hspan(img, 22, 20, 24, w4)
    px(img, 25, 22, w0)

    px(img, 5, 23, w0)
    hspan(img, 23, 6, 10, w6)
    hspan(img, 23, 11, 16, w2)
    hspan(img, 23, 17, 22, w1)  # peg mortise shadow
    hspan(img, 23, 23, 25, w4)
    px(img, 26, 23, w0)

    px(img, 4, 24, w0)
    hspan(img, 24, 5, 11, w5)
    px(img, 8, 24, w4)          # oak grain
    hspan(img, 24, 12, 17, w3)
    hspan(img, 24, 18, 22, w2)
    hspan(img, 24, 23, 26, w4)
    px(img, 27, 24, w0)

    # Top-front bevel highlight separating top plane from front face
    px(img, 4, 25, w0)
    hspan(img, 25, 5, 14, w6)
    hspan(img, 25, 15, 22, w5)
    hspan(img, 25, 23, 26, w4)
    px(img, 27, 25, w0)

    # Thick front vertical oak plinth face (y=26..28)
    px(img, 4, 26, w0)
    hspan(img, 26, 5, 14, w4)
    hspan(img, 26, 15, 21, w3)
    hspan(img, 26, 22, 26, w2)
    px(img, 27, 26, w0)

    px(img, 4, 27, w0)
    hspan(img, 27, 5, 13, w3)
    hspan(img, 27, 14, 21, w2)
    hspan(img, 27, 22, 26, w1)
    px(img, 27, 27, w0)

    px(img, 4, 28, col("ink", 0))
    hspan(img, 28, 5, 26, w0)
    px(img, 27, 28, col("ink", 0))

    y0 = col("yellow", 0)
    y1 = col("yellow", 1)
    y2 = col("yellow", 2)
    y3 = col("yellow", 3)
    y4 = col("yellow", 4)
    y5 = col("yellow", 5)
    fw1 = col("floorwood", 1)
    fw2 = col("floorwood", 2)
    fw3 = col("floorwood", 3)
    dw0 = col("darkwood", 0)
    dw1 = col("darkwood", 1)

    # --- Lower cuff lip & dark interior hollow of forward-facing open cuff ---
    rect(img, 8, 16, 18, 19, dw0)
    hspan(img, 19, 9, 14, dw1)
    px(img, 8, 20, y0)
    hspan(img, 20, 9, 13, y2)
    hspan(img, 20, 14, 18, y1)
    px(img, 19, 20, y0)
    hspan(img, 21, 9, 18, y0)

    # --- Slanted oak peg mortised into broad foot & entering open cuff ---
    # Slants 45 degrees up-left from (18..22, 24) into cuff hollow (13..15, 17)
    peg_rows = [
        (24, 18, [w0, w5, w4, w2, w0]),
        (23, 17, [w0, w6, w4, w2, w0]),
        (22, 16, [w0, w6, w5, w3, w0]),
        (21, 15, [w0, w6, w5, w3, w0]),
        (20, 14, [w0, w6, w5, w3, w0]),
        (19, 14, [w5, w4, w2, w1]),
        (18, 13, [w5, w3, w2, w1]),
        (17, 13, [w3, w2, w1]),
    ]
    for py, px_start, shades in peg_rows:
        for i, sh in enumerate(shades):
            px(img, px_start + i, py, sh)

    # --- Heavy ocher falconry glove resting over the peg ---
    # Curled fingers & thick padded knuckles (y=2..8, x=8..19)
    hspan(img, 2, 10, 17, y0)

    px(img, 9, 3, y0)
    hspan(img, 3, 10, 11, y4)
    px(img, 12, 3, y5)
    px(img, 13, 3, fw2)
    hspan(img, 3, 14, 15, y4)
    px(img, 16, 3, fw2)
    px(img, 17, 3, y3)
    px(img, 18, 3, y0)

    for fy in (4, 5):
        px(img, 8, fy, y0)
        hspan(img, fy, 9, 10, y4)
        px(img, 11, fy, fw2)
        hspan(img, fy, 12, 13, y4 if fy == 4 else y3)
        px(img, 14, fy, fw2)
        hspan(img, fy, 15, 16, y3)
        px(img, 17, fy, fw2)
        px(img, 18, fy, y2)
        px(img, 19, fy, y0)

    px(img, 8, 6, y0)
    hspan(img, 6, 9, 13, y4)
    hspan(img, 6, 14, 17, y3)
    px(img, 18, 6, y2)
    px(img, 19, 6, y0)

    # Back of hand + heavy thumb jutting sideways to the right (x=20..27, y=7..12)
    px(img, 8, 7, y0)
    hspan(img, 7, 9, 14, y4)
    hspan(img, 7, 15, 17, y3)
    hspan(img, 7, 18, 19, y2)
    hspan(img, 7, 20, 25, y0)

    px(img, 8, 8, y0)
    hspan(img, 8, 9, 13, y3)
    hspan(img, 8, 14, 17, y2)
    px(img, 18, 8, y1)
    px(img, 19, 8, fw2)
    hspan(img, 8, 20, 23, y4)
    hspan(img, 8, 24, 25, y3)
    px(img, 26, 8, y0)

    px(img, 8, 9, y0)
    hspan(img, 9, 9, 17, fw3)  # reinforced falcon-perch welt stitch
    px(img, 18, 9, y2)
    px(img, 19, 9, fw2)
    hspan(img, 9, 20, 24, y3)
    hspan(img, 9, 25, 26, y2)
    px(img, 27, 9, y0)

    px(img, 7, 10, y0)
    hspan(img, 10, 8, 10, y4)
    hspan(img, 10, 11, 15, y3)
    hspan(img, 10, 16, 18, y2)
    px(img, 19, 10, fw2)
    hspan(img, 10, 20, 25, y2)
    px(img, 26, 10, y1)
    px(img, 27, 10, y0)

    px(img, 7, 11, y0)
    hspan(img, 11, 8, 9, y4)
    px(img, 10, 11, fw3)
    hspan(img, 11, 11, 15, y3)
    px(img, 16, 11, fw2)
    hspan(img, 11, 17, 18, y2)
    px(img, 19, 11, y0)
    hspan(img, 11, 20, 25, y1)
    px(img, 26, 11, y0)

    px(img, 6, 12, y0)
    hspan(img, 12, 7, 9, y4)
    px(img, 10, 12, fw3)
    hspan(img, 12, 11, 15, y3)
    px(img, 16, 12, fw2)
    hspan(img, 12, 17, 18, y2)
    hspan(img, 12, 19, 25, y0)

    # Long flared gauntlet cuff widening forward (y=13..20, x=6..20)
    px(img, 6, 13, y0)
    hspan(img, 13, 7, 9, y4)
    px(img, 10, 13, fw3)
    hspan(img, 13, 11, 15, y2)
    px(img, 16, 13, fw2)
    hspan(img, 13, 17, 19, y1)
    px(img, 20, 13, y0)

    # Rolled upper leather arch of the forward-facing open cuff
    px(img, 6, 14, y0)
    hspan(img, 14, 7, 8, y4)
    hspan(img, 14, 9, 12, y5)
    hspan(img, 14, 13, 15, y4)
    hspan(img, 14, 16, 18, y3)
    px(img, 19, 14, y2)
    px(img, 20, 14, y0)

    # Left falconer's brass D-ring, leather tassel & cuff mouth sidewalls
    px(img, 5, 15, y4)
    px(img, 6, 15, y0)
    hspan(img, 15, 7, 8, y4)
    hspan(img, 15, 9, 17, y0)
    hspan(img, 15, 18, 19, y2)
    px(img, 20, 15, y0)

    px(img, 5, 16, y5)
    px(img, 6, 16, y0)
    px(img, 7, 16, y4)
    px(img, 8, 16, y0)
    px(img, 18, 16, y0)
    px(img, 19, 16, y2)
    px(img, 20, 16, y0)

    hspan(img, 17, 4, 5, fw2)
    px(img, 6, 17, y0)
    px(img, 7, 17, y3)
    px(img, 8, 17, y0)
    px(img, 18, 17, y0)
    px(img, 19, 17, y1)
    px(img, 20, 17, y0)

    px(img, 4, 18, fw2)
    px(img, 5, 18, fw1)
    px(img, 6, 18, y0)
    px(img, 7, 18, y3)
    px(img, 8, 18, y0)
    px(img, 18, 18, y0)
    px(img, 19, 18, y1)
    px(img, 20, 18, y0)

    px(img, 4, 19, y0)
    px(img, 5, 19, fw1)
    px(img, 6, 19, y0)
    px(img, 7, 19, y2)
    px(img, 8, 19, y0)
    px(img, 19, 19, y1)
    px(img, 20, 19, y0)

    px(img, 5, 20, y0)
    px(img, 7, 20, y0)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_directory>")

    out_dir = Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-hunting-lodge-boot-trunk", (48, 32), draw_hunting_lodge_boot_trunk()),
        ("fa-canoe-rib-bread-basket", (32, 16), draw_canoe_rib_bread_basket()),
        ("fa-falconers-gauntlet-stand", (32, 32), draw_falconers_gauntlet_stand()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()