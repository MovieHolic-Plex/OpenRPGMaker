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


RAMP_RGB: dict[str, list[tuple[int, int, int]]] = {
    name: [hex_to_rgb(c) for c in cols] for name, cols in PALETTE.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    rgb for cols in RAMP_RGB.values() for rgb in cols
}


def C(ramp: str, idx: int) -> tuple[int, int, int, int]:
    r, g, b = RAMP_RGB[ramp][idx]
    return (r, g, b, 255)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    if x1 > x2:
        x1, x2 = x2, x1
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    if y1 > y2:
        y1, y2 = y2, y1
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def fill_rect(
    img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(
                    f"{sprite_id}: off-palette color #{r:02x}{g:02x}{b:02x} at ({x}, {y})"
                )


def draw_cubby_mitten_pair(
    img: Image.Image, cx: int, cy: int, shift_right_mitten: int = 0
) -> None:
    # Recessed 9x11 open pine cubby interior: x in [cx..cx+8], y in [cy..cy+10]
    fill_rect(img, cx, cy, cx + 8, cy + 10, C("wood", 1))
    fill_rect(img, cx, cy, cx + 8, cy + 1, C("wood", 0))
    vline(img, cx, cy + 2, cy + 8, C("wood", 0))
    vline(img, cx + 8, cy + 2, cy + 9, C("cedar", 1))
    hline(img, cx + 1, cx + 8, cy + 10, C("cedar", 2))

    # Left red wool mitten of the pair (dx = 0..4, dy = 2..9)
    hline(img, cx + 1, cx + 3, cy + 2, C("red", 0))
    # Rounded wool hand
    px(img, cx + 1, cy + 3, C("red", 4))
    px(img, cx + 2, cy + 3, C("red", 5))
    px(img, cx + 3, cy + 3, C("red", 3))
    px(img, cx + 4, cy + 3, C("red", 0))

    px(img, cx + 1, cy + 4, C("red", 4))
    px(img, cx + 2, cy + 4, C("red", 4))
    px(img, cx + 3, cy + 4, C("red", 3))
    px(img, cx + 4, cy + 4, C("red", 0))

    # Outer thumb bump & lower hand
    px(img, cx + 0, cy + 5, C("red", 4))
    px(img, cx + 1, cy + 5, C("red", 3))
    px(img, cx + 2, cy + 5, C("red", 3))
    px(img, cx + 3, cy + 5, C("red", 2))
    px(img, cx + 4, cy + 5, C("red", 0))

    px(img, cx + 0, cy + 6, C("red", 2))
    px(img, cx + 1, cy + 6, C("red", 3))
    px(img, cx + 2, cy + 6, C("red", 2))
    px(img, cx + 3, cy + 6, C("red", 1))
    px(img, cx + 4, cy + 6, C("red", 0))

    px(img, cx + 1, cy + 7, C("red", 2))
    px(img, cx + 2, cy + 7, C("red", 1))
    px(img, cx + 3, cy + 7, C("red", 1))
    px(img, cx + 4, cy + 7, C("red", 0))

    # Cream ribbed wool cuff on left mitten
    px(img, cx + 1, cy + 8, C("cream", 5))
    px(img, cx + 2, cy + 8, C("cream", 3))
    px(img, cx + 3, cy + 8, C("cream", 4))
    px(img, cx + 4, cy + 8, C("cream", 0))

    px(img, cx + 1, cy + 9, C("cream", 3))
    px(img, cx + 2, cy + 9, C("cream", 2))
    px(img, cx + 3, cy + 9, C("cream", 3))
    px(img, cx + 4, cy + 9, C("cream", 0))

    # Right red wool mitten of the pair (dx = 5..8, dy = 2..9)
    ry = cy + shift_right_mitten
    hline(img, cx + 5, cx + 7, ry + 2, C("red", 0))

    px(img, cx + 5, ry + 3, C("red", 4))
    px(img, cx + 6, ry + 3, C("red", 3))
    px(img, cx + 7, ry + 3, C("red", 2))

    px(img, cx + 5, ry + 4, C("red", 4))
    px(img, cx + 6, ry + 4, C("red", 3))
    px(img, cx + 7, ry + 4, C("red", 2))

    px(img, cx + 5, ry + 5, C("red", 3))
    px(img, cx + 6, ry + 5, C("red", 3))
    px(img, cx + 7, ry + 5, C("red", 2))
    px(img, cx + 8, ry + 5, C("red", 3))

    px(img, cx + 5, ry + 6, C("red", 2))
    px(img, cx + 6, ry + 6, C("red", 2))
    px(img, cx + 7, ry + 6, C("red", 1))
    px(img, cx + 8, ry + 6, C("red", 1))

    if shift_right_mitten == 0:
        px(img, cx + 5, cy + 7, C("red", 2))
        px(img, cx + 6, cy + 7, C("red", 1))
        px(img, cx + 7, cy + 7, C("red", 1))

    # Cream ribbed wool cuff on right mitten
    px(img, cx + 5, cy + 8, C("cream", 4))
    px(img, cx + 6, cy + 8, C("cream", 2))
    px(img, cx + 7, cy + 8, C("cream", 3))

    px(img, cx + 5, cy + 9, C("cream", 3))
    px(img, cx + 6, cy + 9, C("cream", 1))
    px(img, cx + 7, cy + 9, C("cream", 2))


def build_lodge_mitten_cubby() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Soft opaque contact shadow under the pine shelf
    hline(img, 5, 26, 46, C("asphalt", 0))
    px(img, 4, 46, C("asphalt", 1))
    px(img, 27, 46, C("asphalt", 1))
    px(img, 3, 45, C("asphalt", 1))
    px(img, 28, 45, C("asphalt", 1))

    # 3/4 Top Plane of the pine shelf (y = 6..18, overhanging top board x = 3..28)
    hline(img, 4, 27, 6, C("cedar", 0))
    vline(img, 3, 7, 18, C("cedar", 0))
    vline(img, 28, 7, 18, C("cedar", 0))

    fill_rect(img, 4, 7, 20, 15, C("cedar", 5))
    fill_rect(img, 21, 7, 27, 15, C("cedar", 4))
    fill_rect(img, 24, 7, 27, 9, C("cedar", 3))

    # Top-left highlight bevel on pine top surface
    hline(img, 4, 19, 7, C("cedar", 6))
    vline(img, 4, 7, 15, C("cedar", 6))

    # Horizontal pine plank seams & wood grain on top plane
    hline(img, 5, 27, 10, C("cedar", 3))
    hline(img, 5, 20, 11, C("cedar", 6))
    hline(img, 5, 27, 13, C("cedar", 3))
    hline(img, 5, 18, 14, C("cedar", 6))
    for gx, gy in [(6, 12), (7, 12), (16, 15), (17, 15), (22, 12), (25, 14)]:
        px(img, gx, gy, C("cedar", 4))

    # Front thickness & overhang bevel of top pine shelf
    hline(img, 4, 17, 16, C("cedar", 6))
    hline(img, 18, 27, 16, C("cedar", 5))
    hline(img, 4, 16, 17, C("cedar", 4))
    hline(img, 17, 27, 17, C("cedar", 3))
    hline(img, 4, 27, 18, C("cedar", 0))

    # Paired red wool mittens resting at back of top shelf with two rounded thumbs
    # poking sideways above the top shelf (above y = 6)
    # Left top mitten (x = 8..14, y = 1..9) + left sideways thumb (x = 4..7, y = 2..5)
    hline(img, 10, 12, 1, C("red", 0))
    px(img, 9, 2, C("red", 0))
    px(img, 10, 2, C("red", 5))
    px(img, 11, 2, C("red", 4))
    px(img, 12, 2, C("red", 3))
    px(img, 13, 2, C("red", 0))

    for ty in range(3, 8):
        px(img, 8, ty, C("red", 0))
        px(img, 9, ty, C("red", 4 if ty < 6 else 3))
        px(img, 10, ty, C("red", 5 if ty == 3 else 4 if ty < 6 else 3))
        px(img, 11, ty, C("red", 4 if ty < 5 else 3))
        px(img, 12, ty, C("red", 3 if ty < 6 else 2))
        px(img, 13, ty, C("red", 2 if ty < 6 else 1))
        px(img, 14, ty, C("red", 0))

    # Left rounded thumb poking sideways above the top shelf
    hline(img, 5, 7, 2, C("red", 0))
    px(img, 4, 3, C("red", 0))
    px(img, 5, 3, C("red", 5))
    px(img, 6, 3, C("red", 4))
    px(img, 7, 3, C("red", 4))
    px(img, 8, 3, C("red", 3))

    px(img, 4, 4, C("red", 0))
    px(img, 5, 4, C("red", 4))
    px(img, 6, 4, C("red", 3))
    px(img, 7, 4, C("red", 2))
    px(img, 8, 4, C("red", 1))
    hline(img, 5, 7, 5, C("red", 0))

    # Left top mitten ribbed cuff & contact shadow on top shelf
    for dx, shade in enumerate([0, 5, 3, 5, 3, 2, 0]):
        px(img, 8 + dx, 8, C("cream", shade))
    for dx, shade in enumerate([0, 4, 2, 4, 2, 1, 0]):
        px(img, 8 + dx, 9, C("cream", shade))
    hline(img, 9, 13, 10, C("cedar", 2))

    # Right top mitten (x = 17..23, y = 1..9) + right sideways thumb (x = 24..27, y = 2..5)
    hline(img, 19, 21, 1, C("red", 0))
    px(img, 18, 2, C("red", 0))
    px(img, 19, 2, C("red", 4))
    px(img, 20, 2, C("red", 4))
    px(img, 21, 2, C("red", 3))
    px(img, 22, 2, C("red", 0))

    for ty in range(3, 8):
        px(img, 17, ty, C("red", 0))
        px(img, 18, ty, C("red", 4 if ty < 6 else 3))
        px(img, 19, ty, C("red", 5 if ty == 3 else 4 if ty < 5 else 3))
        px(img, 20, ty, C("red", 3))
        px(img, 21, ty, C("red", 3 if ty < 5 else 2))
        px(img, 22, ty, C("red", 2 if ty < 6 else 1))
        px(img, 23, ty, C("red", 0))

    # Right rounded thumb poking sideways above the top shelf
    hline(img, 24, 26, 2, C("red", 0))
    px(img, 23, 3, C("red", 3))
    px(img, 24, 3, C("red", 4))
    px(img, 25, 3, C("red", 3))
    px(img, 26, 3, C("red", 2))
    px(img, 27, 3, C("red", 0))

    px(img, 23, 4, C("red", 1))
    px(img, 24, 4, C("red", 3))
    px(img, 25, 4, C("red", 2))
    px(img, 26, 4, C("red", 1))
    px(img, 27, 4, C("red", 0))
    hline(img, 24, 26, 5, C("red", 0))

    # Right top mitten ribbed cuff & contact shadow on top shelf
    for dx, shade in enumerate([0, 4, 3, 4, 2, 1, 0]):
        px(img, 17 + dx, 8, C("cream", shade))
    for dx, shade in enumerate([0, 3, 2, 3, 1, 1, 0]):
        px(img, 17 + dx, 9, C("cream", shade))
    hline(img, 18, 22, 10, C("cedar", 2))

    # Front Face of the Narrow Pine Cubby Cabinet (x = 4..27, y = 19..45)
    vline(img, 4, 19, 45, C("cedar", 0))
    vline(img, 27, 19, 45, C("cedar", 0))
    hline(img, 4, 27, 45, C("cedar", 0))

    # Outer pine stiles & center divider
    vline(img, 5, 19, 44, C("cedar", 4))
    vline(img, 5, 22, 26, C("cedar", 5))
    vline(img, 5, 34, 38, C("cedar", 5))
    px(img, 5, 19, C("cedar", 2))

    vline(img, 15, 19, 42, C("cedar", 4))
    vline(img, 16, 19, 42, C("cedar", 2))
    px(img, 15, 19, C("cedar", 1))
    px(img, 16, 19, C("cedar", 1))

    vline(img, 26, 19, 44, C("cedar", 2))
    vline(img, 26, 23, 26, C("cedar", 3))
    vline(img, 26, 35, 38, C("cedar", 3))
    px(img, 26, 19, C("cedar", 1))

    # Four open cubbies (2x2) filled with paired red wool mittens
    draw_cubby_mitten_pair(img, 6, 19, shift_right_mitten=0)
    draw_cubby_mitten_pair(img, 17, 19, shift_right_mitten=1)
    draw_cubby_mitten_pair(img, 6, 32, shift_right_mitten=1)
    draw_cubby_mitten_pair(img, 17, 32, shift_right_mitten=0)

    # Middle horizontal pine shelf divider (y = 30..31)
    hline(img, 5, 16, 30, C("cedar", 5))
    hline(img, 17, 26, 30, C("cedar", 4))
    hline(img, 5, 16, 31, C("cedar", 3))
    hline(img, 17, 26, 31, C("cedar", 2))

    # Bottom pine shelf & rustic notched lodge base (y = 43..44)
    hline(img, 5, 16, 43, C("cedar", 5))
    hline(img, 17, 26, 43, C("cedar", 4))
    hline(img, 5, 14, 44, C("cedar", 3))
    hline(img, 15, 26, 44, C("cedar", 2))
    hline(img, 10, 21, 44, C("cedar", 1))
    px(img, 9, 44, C("cedar", 2))
    px(img, 22, 44, C("cedar", 1))

    return img


def build_waxed_cloak_roll() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    # Soft opaque contact shadow underneath roll and hood
    hline(img, 3, 28, 14, C("ink", 0))
    hline(img, 4, 11, 15, C("asphalt", 1))
    hline(img, 12, 26, 15, C("asphalt", 0))
    px(img, 2, 13, C("asphalt", 1))
    px(img, 29, 13, C("asphalt", 1))

    # Main Rolled Dark Olive Waxed Cloak Cylinder (x = 9..29, y = 2..13)
    hline(img, 10, 27, 2, C("moss", 0))
    hline(img, 10, 27, 13, C("moss", 0))
    px(img, 28, 3, C("moss", 0))
    vline(img, 29, 4, 11, C("moss", 0))
    px(img, 28, 12, C("moss", 0))

    # 3/4 Top plane of cylinder (y = 3..6) with waxy sheen highlights
    hline(img, 10, 25, 3, C("moss", 3))
    px(img, 26, 3, C("moss", 2))
    px(img, 27, 3, C("moss", 1))

    hline(img, 10, 25, 4, C("moss", 4))
    for wx in [11, 12, 17, 18, 19, 24]:
        px(img, wx, 4, C("moss", 5))

    hline(img, 10, 25, 5, C("moss", 3))
    hline(img, 10, 25, 6, C("moss", 2))

    # Shiny front fold running horizontally across the front face (y = 7..9)
    hline(img, 10, 25, 7, C("moss", 4))
    for wx in [11, 12, 17, 18, 24, 25]:
        px(img, wx, 7, C("moss", 5))
    hline(img, 10, 20, 8, C("moss", 3))
    hline(img, 21, 25, 8, C("moss", 2))
    # Dark overlapping seam crease under the shiny front fold
    hline(img, 10, 26, 9, C("moss", 0))
    px(img, 12, 9, C("moss", 1))
    px(img, 19, 9, C("moss", 1))

    # Lower shaded underside of the rolled cylinder (y = 10..12)
    hline(img, 10, 19, 10, C("moss", 2))
    hline(img, 20, 26, 10, C("moss", 1))
    hline(img, 10, 26, 11, C("moss", 1))
    hline(img, 10, 23, 12, C("moss", 1))
    hline(img, 24, 27, 12, C("moss", 0))

    # Rolled spiral cloth end on the right (x = 26..28, y = 4..11)
    fill_rect(img, 26, 4, 28, 11, C("moss", 1))
    px(img, 26, 4, C("moss", 3))
    px(img, 26, 5, C("moss", 2))
    px(img, 27, 5, C("moss", 2))
    px(img, 28, 6, C("moss", 2))
    vline(img, 27, 6, 9, C("moss", 0))
    px(img, 26, 10, C("moss", 0))
    px(img, 28, 8, C("moss", 2))
    px(img, 26, 7, C("moss", 2))
    px(img, 26, 8, C("moss", 2))

    # Subtle fabric pinch creases beside the straps
    for cx in [16, 24]:
        px(img, cx, 3, C("moss", 2))
        px(img, cx, 5, C("moss", 2))
        px(img, cx, 6, C("moss", 1))

    # Broad Hood Folded Over Left End (x = 1..11, y = 1..13)
    hline(img, 4, 9, 1, C("moss", 0))
    px(img, 3, 2, C("moss", 0))
    px(img, 10, 2, C("moss", 0))
    px(img, 2, 3, C("moss", 0))
    vline(img, 1, 4, 10, C("moss", 0))
    px(img, 2, 11, C("moss", 0))
    px(img, 3, 12, C("moss", 0))
    hline(img, 4, 10, 13, C("moss", 0))

    # Fill hood top plane & rounded front drape
    fill_rect(img, 4, 2, 9, 6, C("moss", 3))
    vline(img, 3, 3, 9, C("moss", 3))
    vline(img, 2, 4, 9, C("moss", 3))
    fill_rect(img, 2, 9, 9, 10, C("moss", 2))
    fill_rect(img, 3, 11, 9, 12, C("moss", 1))
    px(img, 2, 10, C("moss", 1))
    px(img, 3, 11, C("moss", 1))

    # Top-left waxy crown highlight on the broad folded hood
    hline(img, 4, 8, 2, C("moss", 4))
    hline(img, 3, 8, 3, C("moss", 4))
    hline(img, 2, 6, 4, C("moss", 4))
    px(img, 5, 2, C("moss", 5))
    px(img, 6, 2, C("moss", 5))
    px(img, 4, 3, C("moss", 5))

    # Diagonal cloth fold pleat across the broad hood
    for fx, fy in [(3, 8), (4, 8), (5, 7), (6, 7), (7, 6), (8, 5)]:
        px(img, fx, fy, C("moss", 1))
    for fx, fy in [(3, 7), (4, 7), (5, 6), (6, 6), (7, 5)]:
        px(img, fx, fy, C("moss", 4))
    px(img, 5, 6, C("moss", 5))

    # Thick hood cowl brim wrapping diagonally over the cylinder + cast shadow
    vline(img, 9, 2, 5, C("moss", 4))
    px(img, 9, 3, C("moss", 5))
    px(img, 9, 4, C("moss", 5))
    vline(img, 10, 3, 6, C("moss", 4))
    vline(img, 10, 7, 9, C("moss", 3))
    vline(img, 10, 10, 11, C("moss", 2))
    px(img, 10, 12, C("moss", 1))
    # Hood overlap shadow cast onto the rolled cylinder
    for sy in range(3, 13):
        px(img, 11, sy, C("moss", 0 if sy in (3, 6, 9, 11, 12) else 1))

    # Two Tawny Straps Crossing the Shiny Front Fold (x = 13..15 and x = 21..23)
    for sx in (13, 21):
        hline(img, sx, sx + 2, 2, C("floorwood", 0))
        # Top plane leather wrap
        px(img, sx, 3, C("floorwood", 4))
        px(img, sx + 1, 3, C("floorwood", 5))
        px(img, sx + 2, 3, C("floorwood", 1))

        px(img, sx, 4, C("floorwood", 5))
        px(img, sx + 1, 4, C("floorwood", 4))
        px(img, sx + 2, 4, C("floorwood", 2))

        px(img, sx, 5, C("floorwood", 4))
        px(img, sx + 1, 5, C("floorwood", 3))
        px(img, sx + 2, 5, C("floorwood", 1))

        px(img, sx, 6, C("floorwood", 3))
        px(img, sx + 1, 6, C("floorwood", 3))
        px(img, sx + 2, 6, C("floorwood", 1))

        # Brass/tawny buckle crossing directly over the shiny front fold (y = 7..9)
        px(img, sx, 7, C("yellow", 5))
        px(img, sx + 1, 7, C("yellow", 4))
        px(img, sx + 2, 7, C("yellow", 2))

        px(img, sx, 8, C("yellow", 4))
        px(img, sx + 1, 8, C("floorwood", 0))
        px(img, sx + 2, 8, C("yellow", 1))

        px(img, sx, 9, C("yellow", 3))
        px(img, sx + 1, 9, C("yellow", 3))
        px(img, sx + 2, 9, C("yellow", 1))

        # Lower strap end wrapping under cylinder
        px(img, sx, 10, C("floorwood", 3))
        px(img, sx + 1, 10, C("floorwood", 2))
        px(img, sx + 2, 10, C("floorwood", 0))

        px(img, sx, 11, C("floorwood", 2))
        px(img, sx + 1, 11, C("floorwood", 2))
        px(img, sx + 2, 11, C("floorwood", 0))

        px(img, sx, 12, C("floorwood", 1))
        px(img, sx + 1, 12, C("floorwood", 1))
        px(img, sx + 2, 12, C("floorwood", 0))

        hline(img, sx, sx + 2, 13, C("floorwood", 0))

    return img


def build_snowshoe_lamp_base() -> Image.Image:
    random.seed(303)
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))

    # Layer 1: Opaque contact shadow under the split-log foot
    hline(img, 5, 26, 45, C("ink", 0))
    hline(img, 7, 24, 46, C("asphalt", 0))
    px(img, 4, 44, C("asphalt", 1))
    px(img, 27, 44, C("asphalt", 1))
    px(img, 5, 46, C("asphalt", 1))
    px(img, 6, 46, C("asphalt", 1))
    px(img, 25, 46, C("asphalt", 1))
    px(img, 26, 46, C("asphalt", 1))

    # Layer 2: Split-Log Foot in 3/4 Top-Down View (x = 3..28, y = 31..44)
    # Flat pale split-wood top plane (y = 31..38) + rough curved bark front face (y = 39..44)
    # + semi-circular D-shaped end-grain on right (x = 24..28)
    hline(img, 6, 26, 31, C("darkwood", 0))
    px(img, 5, 32, C("darkwood", 0))
    px(img, 4, 33, C("darkwood", 0))
    vline(img, 3, 34, 41, C("darkwood", 0))
    px(img, 4, 42, C("darkwood", 0))
    px(img, 5, 43, C("darkwood", 0))
    hline(img, 6, 25, 44, C("darkwood", 0))

    # Right semi-circular split-log outline
    px(img, 27, 32, C("darkwood", 0))
    vline(img, 28, 33, 40, C("darkwood", 0))
    px(img, 27, 41, C("darkwood", 0))
    px(img, 27, 42, C("darkwood", 0))
    px(img, 26, 43, C("darkwood", 0))

    # Pale split heartwood top plane (y = 32..38)
    hline(img, 6, 25, 32, C("cedar", 5))
    hline(img, 5, 24, 33, C("cedar", 5))
    fill_rect(img, 4, 34, 24, 37, C("cedar", 5))
    # Top-left highlight & wood split fibers
    hline(img, 6, 15, 32, C("cedar", 6))
    hline(img, 5, 13, 33, C("cedar", 6))
    vline(img, 4, 34, 37, C("cedar", 6))
    fill_rect(img, 20, 32, 25, 37, C("cedar", 4))
    for gx, gy in [(7, 34), (8, 34), (9, 34), (6, 36), (7, 36), (21, 35), (22, 35)]:
        px(img, gx, gy, C("cedar", 4 if gx < 18 else 3))

    # Front split bevel lip (y = 38)
    hline(img, 4, 15, 38, C("cedar", 6))
    hline(img, 16, 24, 38, C("cedar", 5))

    # Rough furrowed dark bark front face (y = 39..43, x = 4..24)
    fill_rect(img, 4, 39, 24, 41, C("darkwood", 2))
    fill_rect(img, 5, 42, 24, 42, C("darkwood", 1))
    hline(img, 6, 24, 43, C("darkwood", 1))

    # Bark plates and deep bark crevices
    for bx in [5, 6, 7, 10, 11, 12, 15, 16, 19, 20]:
        px(img, bx, 39, C("darkwood", 4 if bx < 16 else 3))
        px(img, bx + 1, 40, C("darkwood", 3 if bx < 16 else 2))
    for cx, cy in [(8, 40), (9, 41), (13, 39), (14, 40), (14, 41), (18, 40), (22, 41)]:
        px(img, cx, cy, C("darkwood", 0))
    for bx in [6, 7, 11, 12, 16, 17]:
        px(img, bx, 41, C("darkwood", 3))

    # Right semi-circular split-log end-grain with concentric tree rings (x = 25..27, y = 33..42)
    fill_rect(img, 25, 33, 27, 40, C("cedar", 3))
    hline(img, 25, 26, 41, C("cedar", 2))
    hline(img, 25, 26, 42, C("cedar", 2))
    px(img, 26, 33, C("cedar", 4))
    px(img, 25, 34, C("cedar", 4))
    px(img, 27, 34, C("cedar", 2))
    px(img, 26, 35, C("cedar", 1))  # Pith center under split plane
    px(img, 25, 36, C("cedar", 4))
    px(img, 25, 37, C("cedar", 4))
    px(img, 26, 38, C("cedar", 4))
    px(img, 27, 36, C("cedar", 4))
    px(img, 27, 37, C("cedar", 4))
    vline(img, 24, 34, 42, C("darkwood", 1))

    # Mortise slot in split-log top where snowshoe stands
    hline(img, 11, 20, 34, C("cedar", 3))
    fill_rect(img, 12, 35, 19, 36, C("darkwood", 0))
    px(img, 11, 35, C("darkwood", 1))
    px(img, 20, 35, C("darkwood", 1))

    # Warm amber lantern bounce light on split-log top surface
    hline(img, 12, 19, 36, C("cedar", 6))
    hline(img, 13, 18, 37, C("orange", 5))
    px(img, 11, 37, C("cedar", 6))
    px(img, 20, 37, C("cedar", 6))

    # Layer 3: Upright Broad Snowshoe (Pointed Toe + Rawhide Lattice Above + Lower Opening)
    half_widths = {
        1: 1,
        2: 2,
        3: 3,
        4: 4,
        5: 5,
        6: 6,
        7: 7,
        8: 8,
        9: 9,
        10: 10,
        11: 10,
        12: 11,
        13: 11,
        14: 11,
        15: 11,
        16: 11,
        17: 11,
        18: 11,
        19: 11,
        20: 11,
        21: 10,
        22: 10,
        23: 10,
        24: 9,
        25: 9,
        26: 9,
        27: 8,
        28: 8,
        29: 7,
        30: 7,
        31: 6,
        32: 6,
        33: 5,
        34: 5,
        35: 3,
        36: 3,
    }

    # Rawhide lattice inside toe arch (y = 5..7) and broad upper field (y = 10..18)
    # Drawn before frame borders so frame overlaps lattice ends cleanly
    for y in range(10, 19):
        hw = half_widths[y]
        x_l = 16 - hw + 3
        x_r = 15 + hw - 3
        for x in range(x_l, x_r + 1):
            d1 = ((x + y) % 4) == 0
            d2 = ((x - y) % 4) == 0
            if d1 and d2:
                shade = 5 if (x + y) < 30 else 4
                px(img, x, y, C("straw", shade))
            elif d1:
                shade = 4 if x < 17 else 3
                px(img, x, y, C("straw", shade))
            elif d2:
                shade = 3 if x < 17 else 2
                px(img, x, y, C("straw", shade))
            else:
                prev_d1 = ((x + (y - 1)) % 4) == 0
                prev_d2 = ((x - (y - 1)) % 4) == 0
                if prev_d1 or prev_d2:
                    px(img, x, y, C("straw", 0))

    # Crisp crisscross rawhide lacing in the pointed toe opening (y = 5..7)
    toe_strands = [
        (14, 5, 4), (17, 5, 3),
        (13, 6, 4), (15, 6, 5), (16, 6, 4), (18, 6, 3),
        (12, 7, 4), (14, 7, 3), (17, 7, 3), (19, 7, 2),
    ]
    for tx, ty, ts in toe_strands:
        px(img, tx, ty, C("straw", ts))
    for tx, ty in [(14, 6), (17, 6), (13, 7), (15, 7), (16, 7), (18, 7)]:
        if img.getpixel((tx, ty))[3] == 0:
            px(img, tx, ty, C("straw", 0))

    # Bent ash-wood outer snowshoe frame (3px wide bows + upturned 3/4 pointed toe)
    px(img, 15, 1, C("cha", 0))
    px(img, 16, 1, C("cha", 0))

    px(img, 14, 2, C("cha", 0))
    px(img, 15, 2, C("cha", 7))
    px(img, 16, 2, C("cha", 6))
    px(img, 17, 2, C("cha", 0))

    px(img, 13, 3, C("cha", 0))
    px(img, 14, 3, C("cha", 7))
    px(img, 15, 3, C("cha", 6))
    px(img, 16, 3, C("cha", 5))
    px(img, 17, 3, C("cha", 4))
    px(img, 18, 3, C("cha", 0))

    px(img, 12, 4, C("cha", 0))
    px(img, 13, 4, C("cha", 7))
    px(img, 14, 4, C("cha", 5))
    px(img, 15, 4, C("cha", 1))
    px(img, 16, 4, C("cha", 1))
    px(img, 17, 4, C("cha", 5))
    px(img, 18, 4, C("cha", 3))
    px(img, 19, 4, C("cha", 0))

    for y in range(5, 37):
        hw = half_widths[y]
        xl = 16 - hw
        xr = 15 + hw
        if y >= 35:
            # Wooden heel tails anchored into split-log mortise slot
            px(img, xl, y, C("cha", 0))
            px(img, xl + 1, y, C("cha", 5))
            px(img, xl + 2, y, C("cha", 2))
            px(img, xr - 2, y, C("cha", 3))
            px(img, xr - 1, y, C("cha", 2))
            px(img, xr, y, C("cha", 0))
        else:
            left_top = 6 if y < 17 else 5 if y < 28 else 4
            left_inner = 6 if 25 <= y <= 31 else 2 if y < 21 else 1
            right_inner = 6 if 25 <= y <= 31 else 4 if y < 21 else 3
            right_face = 3 if y < 18 else 2

            px(img, xl, y, C("cha", 0))
            px(img, xl + 1, y, C("cha", left_top))
            px(img, xl + 2, y, C("cha", left_inner))

            px(img, xr - 2, y, C("cha", right_inner))
            px(img, xr - 1, y, C("cha", right_face))
            px(img, xr, y, C("cha", 0))

            # Rawhide frame-wrap bindings along the upper lattice perimeter
            if 11 <= y <= 17 and (y % 2 == 1):
                px(img, xl + 2, y, C("straw", 4))
                px(img, xr - 2, y, C("straw", 3))

    # Upper toe crossbar (y = 8..9) with 3/4 top bevel & rawhide end wraps
    hline(img, 10, 21, 8, C("cha", 6))
    hline(img, 10, 21, 9, C("cha", 1))
    for wx in [9, 10]:
        px(img, wx, 8, C("straw", 5))
        px(img, wx, 9, C("straw", 3))
    for wx in [21, 22]:
        px(img, wx, 8, C("straw", 4))
        px(img, wx, 9, C("straw", 2))

    # Main middle crossbar (y = 19..20) separating upper rawhide lattice from lower opening
    hline(img, 8, 23, 19, C("cha", 6))
    hline(img, 8, 23, 20, C("cha", 1))
    for wx in [6, 7]:
        px(img, wx, 19, C("straw", 5))
        px(img, wx, 20, C("straw", 3))
    for wx in [24, 25]:
        px(img, wx, 19, C("straw", 4))
        px(img, wx, 20, C("straw", 2))

    # Lower support crossbar in heel opening (y = 33..34)
    hline(img, 12, 19, 33, C("cha", 4))
    hline(img, 12, 19, 34, C("cha", 1))

    # Layer 4: Amber Lantern Supported in the Snowshoe's Lower Opening (x = 9..22, y = 19..34)
    # Iron bail hook/handle mounted to the middle crossbar
    px(img, 14, 19, C("steel", 0))
    px(img, 15, 19, C("steel", 4))
    px(img, 16, 19, C("steel", 2))
    px(img, 17, 19, C("steel", 0))
    px(img, 13, 20, C("steel", 2))
    px(img, 18, 20, C("steel", 1))
    px(img, 12, 21, C("steel", 2))
    px(img, 19, 21, C("steel", 0))

    # 3/4 Top Plane of Lantern Cap / Hood (y = 21..25)
    px(img, 14, 21, C("steel", 0))
    px(img, 15, 21, C("steel", 5))
    px(img, 16, 21, C("steel", 3))
    px(img, 17, 21, C("steel", 0))

    for dx, sh in enumerate([0, 4, 5, 4, 3, 2, 1, 0]):
        px(img, 12 + dx, 22, C("steel", sh))
    for dx, sh in enumerate([0, 5, 5, 4, 3, 3, 2, 1, 1, 0]):
        px(img, 11 + dx, 23, C("steel", sh))
    for dx, sh in enumerate([0, 4, 3, 3, 3, 2, 2, 1, 1, 1, 1, 0]):
        px(img, 10 + dx, 24, C("steel", sh))
    hline(img, 11, 20, 25, C("steel", 0))
    hline(img, 12, 15, 25, C("steel", 2))
    hline(img, 16, 18, 25, C("steel", 1))

    # Glowing Amber Glass Globe (y = 26..31, x = 11..20)
    vline(img, 11, 26, 31, C("orange", 0))
    vline(img, 20, 26, 31, C("orange", 0))

    globe_rows = [
        [3, 4, 4, 4, 4, 3, 2, 1],  # y = 26
        [4, 5, 5, 5, 5, 4, 3, 2],  # y = 27
        [4, 5, 5, 5, 5, 4, 3, 2],  # y = 28
        [4, 5, 5, 5, 5, 4, 3, 2],  # y = 29
        [4, 5, 5, 5, 4, 3, 2, 1],  # y = 30
        [3, 3, 4, 4, 3, 3, 2, 1],  # y = 31
    ]
    for ry, shades in enumerate(globe_rows):
        y = 26 + ry
        for rx, sh in enumerate(shades):
            px(img, 12 + rx, y, C("orange", sh))

    # Hot glowing wick flame core & glass highlight inside the amber globe
    px(img, 13, 27, C("cream", 6))
    px(img, 14, 27, C("yellow", 5))
    px(img, 15, 27, C("yellow", 5))
    px(img, 14, 28, C("yellow", 5))
    px(img, 15, 28, C("cream", 6))
    px(img, 16, 28, C("yellow", 4))
    px(img, 14, 29, C("yellow", 5))
    px(img, 15, 29, C("cream", 6))
    px(img, 16, 29, C("yellow", 4))
    px(img, 15, 30, C("yellow", 4))

    # Side frame support brackets clamping lantern securely in the snowshoe's lower opening
    px(img, 9, 32, C("steel", 2))
    px(img, 10, 32, C("steel", 3))
    px(img, 9, 33, C("steel", 0))
    px(img, 21, 32, C("steel", 1))
    px(img, 22, 32, C("steel", 1))
    px(img, 22, 33, C("steel", 0))

    # Lantern Metal Font / Base (y = 32..34, x = 10..21)
    px(img, 11, 32, C("steel", 0))
    px(img, 12, 32, C("steel", 4))
    px(img, 13, 32, C("orange", 4))
    hline(img, 14, 16, 32, C("orange", 3))
    px(img, 17, 32, C("steel", 2))
    px(img, 18, 32, C("steel", 2))
    px(img, 19, 32, C("steel", 1))
    px(img, 20, 32, C("steel", 0))

    for dx, sh in enumerate([0, 4, 3, 3, 3, 2, 2, 2, 1, 1, 1, 0]):
        px(img, 10 + dx, 33, C("steel", sh))
    hline(img, 11, 20, 34, C("steel", 0))

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-lodge-mitten-cubby", (32, 48), build_lodge_mitten_cubby()),
        ("fa-waxed-cloak-roll", (32, 16), build_waxed_cloak_roll()),
        ("fa-snowshoe-lamp-base", (32, 48), build_snowshoe_lamp_base()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()