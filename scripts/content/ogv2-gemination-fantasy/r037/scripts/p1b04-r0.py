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


PAL = {name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()}
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}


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


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, sprite_id: str, size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != size:
        raise ValueError(f"{sprite_id}: size must be {size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: disallowed RGB {(r, g, b)} at ({x}, {y})")


def draw_swan_neck_desk() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    W = PAL["wood"]
    CR = PAL["cream"]
    SH = PAL["asphalt"]

    # Soft opaque ground contact shadow
    hline(img, 7, 25, 30, SH[1])
    hline(img, 9, 23, 30, SH[0])
    hline(img, 6, 26, 29, SH[1])
    hline(img, 8, 25, 29, SH[0])

    # Broad sled foot (3/4 top-down platform with upturned sled runner ends)
    hline(img, 6, 8, 24, W[0])
    hline(img, 23, 25, 24, W[0])

    px(img, 5, 25, W[0])
    hline(img, 6, 7, 25, W[6])
    px(img, 8, 25, W[5])
    hline(img, 9, 22, 25, W[0])
    hline(img, 23, 24, 25, W[4])
    px(img, 25, 25, W[3])
    px(img, 26, 25, W[0])

    px(img, 5, 26, W[0])
    hline(img, 6, 12, 26, W[5])
    hline(img, 7, 9, 26, W[6])
    hline(img, 13, 19, 26, W[4])
    hline(img, 20, 24, 26, W[3])
    px(img, 25, 26, W[2])
    px(img, 26, 26, W[0])

    px(img, 5, 27, W[0])
    hline(img, 6, 11, 27, W[4])
    hline(img, 12, 19, 27, W[3])
    hline(img, 20, 24, 27, W[2])
    px(img, 25, 27, W[1])
    px(img, 26, 27, W[0])

    px(img, 6, 28, W[0])
    hline(img, 7, 13, 28, W[2])
    hline(img, 14, 24, 28, W[1])
    px(img, 25, 28, W[0])

    hline(img, 7, 24, 29, W[0])

    # Curved swan-neck walnut pedestal leg sweeping up from the broad sled foot
    neck_rows = {
        14: (12, 20, [W[2], W[2], W[2], W[1], W[1], W[1], W[1]]),
        15: (14, 21, [W[3], W[3], W[2], W[2], W[1], W[1]]),
        16: (15, 22, [W[4], W[4], W[3], W[2], W[2], W[1]]),
        17: (14, 21, [W[5], W[4], W[4], W[3], W[2], W[1]]),
        18: (12, 19, [W[6], W[5], W[4], W[3], W[2], W[1]]),
        19: (10, 17, [W[6], W[5], W[4], W[3], W[2], W[1]]),
        20: (9, 16, [W[6], W[5], W[4], W[3], W[2], W[1]]),
        21: (9, 15, [W[6], W[5], W[4], W[3], W[2]]),
        22: (9, 16, [W[5], W[5], W[4], W[3], W[2], W[1]]),
        23: (10, 17, [W[5], W[4], W[4], W[3], W[2], W[1]]),
        24: (12, 19, [W[5], W[4], W[3], W[3], W[2], W[1]]),
        25: (13, 20, [W[5], W[5], W[4], W[3], W[2], W[1]]),
    }

    for y, (x1, x2, inner_shades) in neck_rows.items():
        px(img, x1, y, W[0])
        for idx, shade in enumerate(inner_shades):
            px(img, x1 + 1 + idx, y, shade)
        px(img, x2, y, W[0])

    # Close 4-connected diagonal steps along the curved swan-neck silhouette
    for y, (x1, x2, _) in neck_rows.items():
        for x in range(x1 + 1, x2):
            for ny in (y - 1, y + 1):
                if ny in neck_rows:
                    nx1, nx2, _ = neck_rows[ny]
                    if x < nx1 or x > nx2:
                        px(img, x, y, W[0])

    # Base collar anchoring the curved leg smoothly onto the sled foot deck
    px(img, 14, 26, W[1])
    px(img, 15, 26, W[5])
    px(img, 16, 26, W[4])
    px(img, 17, 26, W[4])
    px(img, 18, 26, W[3])
    px(img, 19, 26, W[2])
    px(img, 20, 26, W[1])
    hline(img, 21, 22, 26, W[2])

    # Slanted walnut writing top (flaring slightly forward in 3/4 perspective)
    hline(img, 5, 26, 2, W[0])

    px(img, 5, 3, W[0])
    hline(img, 6, 16, 3, W[6])
    hline(img, 17, 25, 3, W[5])
    px(img, 26, 3, W[0])

    for y in range(4, 7):
        px(img, 4, y, W[0])
        px(img, 5, y, W[5])
        px(img, 26, y, W[3])
        px(img, 27, y, W[0])

    hline(img, 6, 25, 4, W[2])
    hline(img, 6, 15, 5, W[5])
    hline(img, 16, 25, 5, W[4])
    hline(img, 6, 14, 6, W[4])
    hline(img, 15, 25, 6, W[3])
    px(img, 7, 6, W[5])

    for y in range(7, 11):
        px(img, 3, y, W[0])
        px(img, 4, y, W[5])
        px(img, 27, y, W[2])
        px(img, 28, y, W[0])

    hline(img, 5, 13, 7, W[4])
    hline(img, 14, 26, 7, W[3])
    px(img, 23, 7, W[2])

    hline(img, 5, 11, 8, W[4])
    hline(img, 12, 23, 8, W[3])
    hline(img, 24, 26, 8, W[2])
    px(img, 6, 8, W[5])

    hline(img, 5, 9, 9, W[4])
    hline(img, 10, 21, 9, W[3])
    hline(img, 22, 26, 9, W[2])

    hline(img, 5, 26, 10, W[2])

    # Cream sheet resting on slanted surface, tucked beneath the raised front lip
    hline(img, 10, 20, 5, CR[0])

    px(img, 10, 6, CR[0])
    hline(img, 11, 16, 6, CR[6])
    hline(img, 17, 19, 6, CR[5])
    px(img, 20, 6, CR[0])

    px(img, 9, 7, CR[0])
    px(img, 10, 7, CR[6])
    hline(img, 11, 19, 7, CR[5])
    px(img, 20, 7, CR[4])
    px(img, 21, 7, CR[0])
    hline(img, 12, 17, 7, CR[2])
    px(img, 14, 7, CR[5])

    px(img, 9, 8, CR[0])
    hline(img, 10, 15, 8, CR[6])
    hline(img, 16, 19, 8, CR[5])
    px(img, 20, 8, CR[4])
    px(img, 21, 8, CR[0])

    px(img, 9, 9, CR[0])
    hline(img, 10, 19, 9, CR[5])
    px(img, 20, 9, CR[4])
    px(img, 21, 9, CR[0])
    hline(img, 11, 18, 9, CR[2])
    px(img, 16, 9, CR[5])

    px(img, 9, 10, CR[0])
    hline(img, 10, 15, 10, CR[4])
    hline(img, 16, 20, 10, CR[3])
    px(img, 21, 10, CR[0])

    # Raised front lip overlapping bottom edge of paper, plus front apron
    px(img, 3, 11, W[0])
    hline(img, 4, 17, 11, W[6])
    hline(img, 18, 25, 11, W[5])
    hline(img, 26, 27, 11, W[4])
    px(img, 28, 11, W[0])

    px(img, 3, 12, W[0])
    hline(img, 4, 14, 12, W[3])
    hline(img, 15, 25, 12, W[2])
    hline(img, 26, 27, 12, W[1])
    px(img, 28, 12, W[0])

    hline(img, 4, 27, 13, W[0])

    return img


def draw_book_pocket_chair() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    L = PAL["aka"]       # Russet leather ramp
    DW = PAL["darkwood"] # Squat wooden block feet
    B = PAL["blue"]      # Blue hardcover books
    SH = PAL["asphalt"]  # Opaque contact shadow

    # Opaque ground contact shadow
    hline(img, 5, 7, 26, SH[1])
    hline(img, 7, 27, 30, SH[1])
    hline(img, 6, 28, 29, SH[1])
    hline(img, 7, 27, 29, SH[0])
    hline(img, 8, 25, 28, SH[0])

    # Squat darkwood feet (far-left under seat overhang, near-left, near-right)
    rect(img, 4, 23, 6, 25, DW[0])
    px(img, 5, 24, DW[3])

    rect(img, 7, 27, 10, 29, DW[0])
    px(img, 8, 28, DW[3])
    px(img, 9, 28, DW[2])

    rect(img, 23, 27, 26, 29, DW[0])
    px(img, 24, 28, DW[3])
    px(img, 25, 28, DW[1])

    # Far armrest (upper 3/4 plane + shaded inner wall above seat)
    hline(img, 7, 19, 6, L[0])
    px(img, 6, 7, L[0])
    hline(img, 7, 11, 7, L[6])
    hline(img, 12, 16, 7, L[5])
    hline(img, 17, 19, 7, L[4])

    px(img, 6, 8, L[0])
    hline(img, 7, 14, 8, L[5])
    hline(img, 15, 19, 8, L[4])

    px(img, 6, 9, L[0])
    hline(img, 7, 18, 9, L[3])
    px(img, 19, 9, L[2])

    px(img, 6, 10, L[0])
    hline(img, 7, 18, 10, L[2])
    px(img, 19, 10, L[1])

    # Low square back (right side in West-facing 3/4 view: square top plane + lit inner cushion + side post)
    hline(img, 20, 27, 3, L[0])
    vline(img, 28, 4, 26, L[0])
    vline(img, 19, 4, 5, L[0])
    vline(img, 19, 6, 10, L[1])

    for y in range(4, 13):
        # Inner left-facing padded cushion face of the low square back
        inner_shade = L[5] if y < 8 else (L[4] if y < 11 else L[3])
        px(img, 20, y, inner_shade)
        px(img, 21, y, L[5] if y < 10 else L[4])
        # Top horizontal plane of the low square back
        for x in range(22, 28):
            if y == 4 and x <= 25:
                px(img, x, y, L[6])
            elif x + y <= 31:
                px(img, x, y, L[5])
            else:
                px(img, x, y, L[4])

    # Front bevel of low square back transitioning down into back post face
    hline(img, 22, 25, 13, L[5])
    hline(img, 26, 27, 13, L[4])
    for y in range(14, 27):
        px(img, 22, y, L[4] if y < 19 else L[3])
        for x in range(23, 27):
            px(img, x, y, L[3] if y < 20 and x < 26 else L[2])
        px(img, 27, y, L[1])

    # Plush russet seat cushion (protruding 2px left of armrests to show open chair front)
    px(img, 5, 11, L[0])
    hline(img, 6, 18, 11, L[2])
    px(img, 19, 11, L[1])

    for y in range(12, 16):
        px(img, 4, y, L[0])
        for x in range(5, 19):
            if x <= 8 and y <= 13:
                px(img, x, y, L[6])
            elif x <= 13 and y <= 14:
                px(img, x, y, L[5])
            elif x <= 17:
                px(img, x, y, L[4])
            else:
                px(img, x, y, L[3])
        px(img, 19, y, L[1])

    # Subtle seat cushion tuft crease
    px(img, 12, 13, L[3])
    px(img, 13, 13, L[3])

    # Rolled front-left cushion nose & squat seat rail visible left of the near arm
    for y in range(16, 19):
        px(img, 4, y, L[0])
        px(img, 5, y, L[4] if y == 16 else L[3])
    px(img, 4, 19, L[0])
    px(img, 5, 19, L[1])
    for y in range(20, 23):
        px(img, 4, y, L[0])
        px(img, 5, y, L[2])
    hline(img, 4, 5, 23, L[0])

    # Near armrest (3/4 top plane + broad front face + vertical piping seam against back post)
    vline(img, 6, 15, 26, L[0])
    hline(img, 7, 21, 14, L[1])
    px(img, 6, 14, L[0])

    hline(img, 7, 12, 15, L[6])
    hline(img, 13, 21, 15, L[5])
    hline(img, 7, 16, 16, L[5])
    hline(img, 17, 21, 16, L[4])
    hline(img, 7, 15, 17, L[6])
    hline(img, 16, 21, 17, L[5])

    for y in range(18, 27):
        for x in range(7, 22):
            if y <= 20 and x <= 14:
                px(img, x, y, L[3])
            elif y <= 24 and x <= 18:
                px(img, x, y, L[2])
            else:
                px(img, x, y, L[1])
        # Piping seam between near arm and square backrest
        px(img, 22, y, L[1] if y >= 18 else L[3])

    hline(img, 7, 27, 27, L[0])

    # Stepped tops of three blue books sticking out above the near-arm pocket mouth (y=20)
    books = [
        (8, 12, 12),   # Book 1 (left, tallest)
        (12, 16, 14),  # Book 2 (middle, medium step)
        (16, 20, 16),  # Book 3 (right, lowest step)
    ]
    for bx1, bx2, by_top in books:
        hline(img, bx1, bx2, by_top, B[0])
        px(img, bx1, by_top + 1, B[0])
        hline(img, bx1 + 1, bx2 - 1, by_top + 1, B[5])
        px(img, bx2, by_top + 1, B[0])
        for y in range(by_top + 2, 20):
            px(img, bx1, y, B[0])
            px(img, bx1 + 1, y, B[4])
            px(img, bx1 + 2, y, B[3])
            px(img, bx1 + 3, y, B[2])
            px(img, bx2, y, B[0])

    # Deep russet leather pocket sewn onto the broad front face of the near arm
    vline(img, 7, 20, 26, L[0])
    vline(img, 21, 20, 26, L[0])
    hline(img, 8, 13, 20, L[6])
    hline(img, 14, 20, 20, L[5])

    for y in range(21, 26):
        for x in range(8, 21):
            if y <= 22 and x <= 14:
                px(img, x, y, L[4])
            elif y <= 24 and x <= 17:
                px(img, x, y, L[3])
            elif y == 25 and x >= 15:
                px(img, x, y, L[1])
            else:
                px(img, x, y, L[2])

    # Stitched bottom hem of the pocket above the chair bottom outline
    hline(img, 8, 20, 26, L[1])
    for sx in (9, 12, 15, 18):
        px(img, sx, 25, L[1])

    return img


def draw_tipped_book_bin() -> Image.Image:
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    Y = PAL["yellow"]   # Deep ochre bin
    W = PAL["wood"]     # Two triangular wooden feet
    R = PAL["red"]      # Broad cover 1
    G = PAL["green"]    # Broad cover 2
    B = PAL["blue"]     # Broad cover 3
    CR = PAL["cream"]   # Page thickness & cover accents
    SH = PAL["asphalt"] # Ground contact shadow

    # Opaque ground contact shadow under both triangular feet and below suspended bin
    hline(img, 2, 7, 29, SH[0])
    hline(img, 24, 29, 29, SH[0])
    hline(img, 8, 23, 29, SH[1])
    hline(img, 10, 21, 28, SH[1])
    hline(img, 12, 19, 28, SH[0])
    hline(img, 2, 6, 30, SH[1])
    hline(img, 25, 29, 30, SH[1])

    # High back wall & deep tilted cavity of the ochre book bin
    hline(img, 7, 24, 3, Y[0])

    px(img, 6, 4, Y[0])
    hline(img, 7, 18, 4, Y[4])
    hline(img, 19, 24, 4, Y[3])
    px(img, 25, 4, Y[0])

    px(img, 6, 5, Y[0])
    px(img, 7, 5, Y[4])
    hline(img, 8, 16, 5, Y[2])
    hline(img, 17, 23, 5, Y[1])
    px(img, 24, 5, Y[3])
    px(img, 25, 5, Y[0])

    # Forward-sloping side rims & deep ochre interior trough
    for y in range(6, 15):
        px(img, 5, y, Y[0])
        px(img, 6, y, Y[4])
        for x in range(7, 25):
            px(img, x, y, Y[1] if x < 22 else Y[2])
        px(img, 25, y, Y[3])
        px(img, 26, y, Y[0])

    # Three broad colored covers leaning inside the tilted bin
    # Cover 1 (Left - broad crimson red book)
    hline(img, 7, 13, 6, R[0])
    px(img, 7, 7, R[0])
    hline(img, 8, 12, 7, CR[5])
    px(img, 13, 7, R[0])
    for y in range(8, 19):
        px(img, 7, y, R[0])
        px(img, 8, y, R[4] if y < 14 else R[3])
        for x in range(9, 13):
            px(img, x, y, R[3] if y < 13 and x < 12 else R[2])
        px(img, 13, y, R[0])
    hline(img, 9, 11, 10, CR[5])
    hline(img, 10, 11, 12, R[5])

    # Cover 3 (Right - broad royal blue book)
    hline(img, 18, 24, 6, B[0])
    px(img, 18, 7, B[0])
    hline(img, 19, 23, 7, CR[4])
    px(img, 24, 7, B[0])
    for y in range(8, 19):
        px(img, 18, y, B[0])
        for x in range(19, 23):
            px(img, x, y, B[4] if y < 12 and x < 22 else (B[3] if y < 15 else B[2]))
        px(img, 23, y, B[1])
        px(img, 24, y, B[0])
    hline(img, 20, 22, 10, CR[5])
    px(img, 21, 12, B[5])

    # Cover 2 (Center - broad emerald green book, nestled 1px forward)
    hline(img, 12, 19, 7, G[0])
    px(img, 12, 8, G[0])
    hline(img, 13, 18, 8, CR[6])
    px(img, 19, 8, G[0])
    for y in range(9, 20):
        px(img, 12, y, G[0])
        px(img, 13, y, G[4] if y < 15 else G[3])
        for x in range(14, 18):
            px(img, x, y, G[3] if y < 14 and x < 17 else G[2])
        px(img, 18, y, G[1])
        px(img, 19, y, G[0])
    hline(img, 14, 17, 11, CR[5])
    hline(img, 15, 16, 13, G[5])
    hline(img, 15, 16, 14, G[4])

    # Low scooped front of the forward-tilted ochre bin (leaving y=26..27 clear below y=25)
    scoop_top = {}
    for x in range(6, 26):
        if x <= 7 or x >= 24:
            scoop_top[x] = 14
        elif x == 8 or x == 23:
            scoop_top[x] = 15
        elif x == 9 or x == 22:
            scoop_top[x] = 17
        elif x == 10 or x == 21:
            scoop_top[x] = 18
        else:
            scoop_top[x] = 19

    for x, y_top in scoop_top.items():
        px(img, x, y_top, Y[0])
        px(img, x, y_top + 1, Y[4] if x <= 17 else Y[3])
        for y in range(y_top + 2, 25):
            if y == 24:
                px(img, x, y, Y[1])
            elif y >= 22:
                px(img, x, y, Y[2] if x <= 16 else Y[1])
            else:
                px(img, x, y, Y[3] if x <= 15 else Y[2])

    hline(img, 7, 24, 25, Y[0])

    # Two triangular wooden feet flanking the tilted ochre bin (left x=1..7, right x=24..30)
    left_foot_spans = {
        12: (4, 5),
        13: (3, 6),
        14: (3, 6),
        15: (3, 6),
        16: (3, 6),
        17: (2, 6),
        18: (2, 6),
        19: (2, 6),
        20: (2, 7),
        21: (2, 7),
        22: (2, 7),
        23: (1, 7),
        24: (1, 7),
        25: (1, 7),
        26: (1, 7),
        27: (1, 7),
        28: (1, 7),
    }

    for y, (lx1, lx2) in left_foot_spans.items():
        if y in (12, 28):
            hline(img, lx1, lx2, y, W[0])
        else:
            px(img, lx1, y, W[0])
            px(img, lx2, y, W[0])
            for x in range(lx1 + 1, lx2):
                if x == lx1 + 1:
                    px(img, x, y, W[5] if y < 25 else W[4])
                elif x == lx2 - 1 and lx2 - lx1 >= 4:
                    px(img, x, y, W[2])
                else:
                    px(img, x, y, W[4] if y < 23 else W[3])

        # Mirror for right triangular foot (31 - x)
        rx1, rx2 = 31 - lx2, 31 - lx1
        if y in (12, 28):
            hline(img, rx1, rx2, y, W[0])
        else:
            px(img, rx1, y, W[0])
            px(img, rx2, y, W[0])
            for x in range(rx1 + 1, rx2):
                if x == rx1 + 1:
                    px(img, x, y, W[4] if y < 24 else W[3])
                elif x == rx2 - 1:
                    px(img, x, y, W[1])
                else:
                    px(img, x, y, W[3] if y < 22 else W[2])

    # Ensure 4-connected outline pixels along triangular slopes
    for spans in (
        left_foot_spans,
        {y: (31 - x2, 31 - x1) for y, (x1, x2) in left_foot_spans.items()},
    ):
        for y, (x1, x2) in spans.items():
            if y in (12, 28):
                continue
            for x in range(x1 + 1, x2):
                for ny in (y - 1, y + 1):
                    if ny in spans:
                        nx1, nx2 = spans[ny]
                        if x < nx1 or x > nx2:
                            px(img, x, y, W[0])

    # Pivot pegs where the tilted bin mounts between the two triangular feet
    px(img, 4, 15, W[6])
    px(img, 5, 15, W[2])
    px(img, 26, 15, W[5])
    px(img, 27, 15, W[1])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-library-swan-neck-desk", (32, 32), draw_swan_neck_desk()),
        ("fa-library-book-pocket-chair", (32, 32), draw_book_pocket_chair()),
        ("fa-library-tipped-book-bin", (32, 32), draw_tipped_book_bin()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        img.save(os.path.join(out_dir, f"{sprite_id}.png"), format="PNG")


if __name__ == "__main__":
    main()