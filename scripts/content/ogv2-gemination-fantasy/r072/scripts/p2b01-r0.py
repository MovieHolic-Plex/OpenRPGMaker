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


P: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in ramp] for name, ramp in PALETTE_HEX.items()
}
ALLOWED_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for ramp in P.values() for c in ramp
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y0: int, y1: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        px(img, x, y, color)


def fill_rect(
    img: Image.Image,
    x0: int,
    y0: int,
    x1: int,
    y1: int,
    color: tuple[int, int, int, int],
) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x0, y0, x1, y1], fill=color)


def clamp_idx(idx: int, ramp_len: int) -> int:
    return max(0, min(ramp_len - 1, idx))


def draw_ribbon_bin() -> Image.Image:
    """fa-library-bookbinder-ribbon-bin (32x32):
    Low square wicker bin holding folded lengths of broad bookmark ribbon,
    with three wide red and gold tails spilling over the front at different lengths.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    cedar = P["cedar"]
    wood = P["wood"]
    straw = P["straw"]
    red = P["red"]
    maple = P["maple"]
    yellow = P["yellow"]
    kuro = P["kuro"]

    # 1. Soft opaque contact shadow under the wicker bin and floor-trailing ribbon
    hline(img, 5, 28, 28, kuro[0])
    hline(img, 6, 27, 29, kuro[1])
    vline(img, 28, 25, 27, kuro[0])
    px(img, 29, 26, kuro[0])
    px(img, 29, 27, kuro[0])
    hline(img, 14, 19, 30, kuro[0])

    # 2. Top plane of the low square wicker bin (y=3..14, x=3..28)
    # Back braided rim
    hline(img, 5, 26, 3, cedar[0])
    px(img, 4, 4, cedar[0])
    px(img, 27, 4, cedar[0])
    for x in range(5, 27):
        twist = (x + 1) % 3
        if x < 16:
            c = cedar[6] if twist == 0 else (cedar[5] if twist == 1 else cedar[4])
        else:
            c = cedar[5] if twist == 0 else (cedar[4] if twist == 1 else cedar[3])
        px(img, x, 4, c)
    hline(img, 5, 26, 5, cedar[2])

    # Left and right side braided rims in 3/4 perspective
    for y in range(5, 13):
        px(img, 3, y, cedar[0])
        px(img, 28, y, wood[0])
        t = y % 3
        px(img, 4, y, cedar[6] if t == 0 else (cedar[5] if t == 1 else cedar[4]))
        px(img, 5, y, cedar[4] if t == 2 else cedar[3])
        px(img, 26, y, cedar[3] if t == 0 else cedar[2])
        px(img, 27, y, cedar[2] if t == 1 else cedar[1])

    # Interior cavity shadow base
    fill_rect(img, 6, 6, 25, 11, wood[1])

    # Folded lengths of broad bookmark ribbon inside the bin
    # Left stack: folded crimson & gold-edged broad ribbon bolts (x=6..11, y=6..11)
    hline(img, 6, 11, 6, red[1])
    hline(img, 6, 11, 7, red[4])
    px(img, 8, 7, yellow[4])
    px(img, 11, 7, yellow[3])
    hline(img, 6, 11, 8, red[1])  # fold crease
    hline(img, 6, 11, 9, red[4])
    px(img, 7, 9, red[5])
    px(img, 8, 9, yellow[5])
    hline(img, 6, 11, 10, red[2])
    px(img, 8, 10, yellow[3])
    hline(img, 6, 11, 11, red[3])
    px(img, 8, 11, yellow[4])

    # Center-back stack: folded broad gold & deep burgundy bookmark ribbons (x=12..18, y=6..9)
    px(img, 12, 6, maple[0])
    hline(img, 13, 18, 6, yellow[2])
    hline(img, 13, 18, 7, yellow[5])
    px(img, 17, 7, yellow[4])
    px(img, 18, 7, yellow[3])
    hline(img, 12, 18, 8, maple[1])
    hline(img, 13, 18, 9, maple[4])
    px(img, 14, 9, yellow[4])
    px(img, 17, 9, yellow[3])

    # Center-front folded length feeding the longest spilling ribbon (x=12..18, y=10..11)
    hline(img, 13, 18, 10, red[2])
    px(img, 14, 10, yellow[3])
    px(img, 17, 10, yellow[2])
    px(img, 13, 11, red[0])
    px(img, 14, 11, yellow[4])
    px(img, 15, 11, red[4])
    px(img, 16, 11, red[3])
    px(img, 17, 11, yellow[3])
    px(img, 18, 11, red[0])

    # Right stack: folded broad gold & red-striped ribbons (x=19..25, y=6..11)
    vline(img, 19, 6, 11, wood[0])
    hline(img, 20, 25, 6, yellow[1])
    hline(img, 20, 25, 7, yellow[4])
    px(img, 22, 7, red[3])
    px(img, 23, 7, red[2])
    hline(img, 20, 25, 8, yellow[1])  # fold crease
    hline(img, 20, 25, 9, yellow[4])
    px(img, 21, 9, yellow[5])
    px(img, 23, 9, red[3])
    hline(img, 20, 25, 10, yellow[2])
    px(img, 23, 10, red[2])
    hline(img, 20, 25, 11, yellow[3])
    px(img, 23, 11, red[3])

    # Front rolled braided wicker rim (y=12..14, x=3..28)
    hline(img, 5, 26, 12, cedar[1])
    px(img, 4, 12, cedar[5])
    px(img, 27, 12, cedar[2])
    px(img, 3, 13, cedar[0])
    px(img, 28, 13, wood[0])
    for x in range(4, 28):
        twist = x % 3
        if x < 14:
            c = straw[5] if twist == 1 else (cedar[6] if twist == 2 else cedar[4])
        elif x < 22:
            c = cedar[6] if twist == 1 else (cedar[5] if twist == 2 else cedar[3])
        else:
            c = cedar[4] if twist == 1 else (cedar[3] if twist == 2 else cedar[2])
        px(img, x, 13, c)
    px(img, 4, 14, cedar[0])
    px(img, 27, 14, wood[0])
    for x in range(5, 27):
        px(img, x, 14, cedar[2] if x < 17 else cedar[1])

    # 3. Front woven wicker face (y=15..27, x=4..27)
    for y in range(15, 26):
        px(img, 4, y, cedar[0])
        px(img, 27, y, wood[0])
        # Corner vertical stakes
        px(img, 5, y, cedar[5] if (y % 2 == 1) else cedar[4])
        px(img, 26, y, cedar[2] if (y % 2 == 1) else cedar[1])

        band = (y - 15) // 2
        dy = (y - 15) % 2
        for x in range(6, 26):
            light_shift = 1 if x < 13 else (0 if x < 20 else -1)
            cell = ((x - 6) + (band % 2) * 3) % 6
            if cell < 4:
                # Horizontal wicker strip arching over
                base = 4 if dy == 0 else 3
                if cell in (0, 3):
                    base -= 1
                idx = clamp_idx(base + light_shift, len(cedar))
                c = straw[4] if (idx >= 5 and dy == 0 and cell in (1, 2) and x < 11) else cedar[idx]
            else:
                # Vertical stake crossing between horizontal reeds
                if dy == 1:
                    idx = clamp_idx(1 + max(0, light_shift), len(cedar))
                    c = cedar[idx]
                else:
                    base = 4 if cell == 4 else 2
                    idx = clamp_idx(base + light_shift, len(cedar))
                    c = cedar[idx]
            px(img, x, y, c)

    # Braided bottom base rim of wicker bin (y=26..27)
    px(img, 4, 26, cedar[0])
    px(img, 27, 26, wood[0])
    for x in range(5, 27):
        twist = x % 3
        if x < 15:
            c = cedar[4] if twist != 0 else cedar[3]
        elif x < 22:
            c = cedar[3] if twist != 0 else cedar[2]
        else:
            c = cedar[2] if twist != 0 else cedar[1]
        px(img, x, 26, c)
    hline(img, 5, 26, 27, wood[0])

    # 4. Three wide red and gold ribbon tails spilling over the front at different lengths

    # --- Tail 1 (Left, x=6..10, medium length down to y=23) ---
    # Cast shadow on wicker
    vline(img, 11, 15, 23, wood[0])
    hline(img, 7, 10, 24, wood[0])
    for y in range(11, 22):
        px(img, 6, y, red[0])
        px(img, 10, y, red[0])
        if y == 11:
            px(img, 7, y, red[3])
            px(img, 8, y, yellow[3])
            px(img, 9, y, red[2])
        elif y in (12, 13):
            # Bright top-left highlight curving over braided rim
            px(img, 7, y, red[5])
            px(img, 8, y, yellow[5])
            px(img, 9, y, red[4])
        elif y == 20:
            # Woven gold brocade cross-band near tip
            px(img, 7, y, yellow[5])
            px(img, 8, y, yellow[4])
            px(img, 9, y, yellow[3])
        else:
            px(img, 7, y, red[4] if y < 19 else red[3])
            px(img, 8, y, yellow[4] if y < 19 else yellow[3])
            px(img, 9, y, red[3] if y < 18 else red[2])
    # Swallowtail V-notched tip at y=22..23
    px(img, 6, 22, red[0])
    px(img, 7, 22, red[3])
    px(img, 8, 22, red[0])
    px(img, 9, 22, red[2])
    px(img, 10, 22, red[0])
    px(img, 6, 23, red[0])
    px(img, 7, 23, red[0])
    px(img, 9, 23, red[0])
    px(img, 10, 23, red[0])

    # --- Tail 2 (Center, x=13..18 -> 14..19, longest length trailing onto floor to y=30) ---
    vline(img, 19, 15, 26, wood[0])
    for y in range(11, 28):
        px(img, 13, y, yellow[0] if y >= 12 else red[0])
        px(img, 18, y, red[0])
        if y == 11:
            px(img, 14, y, yellow[3])
            px(img, 15, y, red[3])
            px(img, 16, y, red[2])
            px(img, 17, y, yellow[2])
        elif y in (12, 13):
            px(img, 14, y, yellow[5])
            px(img, 15, y, red[5])
            px(img, 16, y, red[4])
            px(img, 17, y, yellow[4])
        elif y in (18, 19):
            # Subtle silk sheen ripple mid-drop
            px(img, 14, y, yellow[5])
            px(img, 15, y, red[5])
            px(img, 16, y, red[4])
            px(img, 17, y, yellow[4])
        elif y in (25, 26):
            # Slight fold shadow before draping forward onto floor
            px(img, 14, y, yellow[2])
            px(img, 15, y, red[2])
            px(img, 16, y, red[1])
            px(img, 17, y, yellow[1])
        else:
            px(img, 14, y, yellow[4])
            px(img, 15, y, red[4])
            px(img, 16, y, red[3])
            px(img, 17, y, yellow[3])
    # Horizontal forward drape on the floor (y=28..30, x=14..19)
    px(img, 14, 28, yellow[0])
    px(img, 15, 28, yellow[5])
    px(img, 16, 28, red[5])
    px(img, 17, 28, red[4])
    px(img, 18, 28, yellow[4])
    px(img, 19, 28, yellow[0])

    px(img, 14, 29, yellow[0])
    px(img, 15, 29, yellow[4])
    px(img, 16, 29, red[0])
    px(img, 17, 29, red[3])
    px(img, 18, 29, yellow[3])
    px(img, 19, 29, yellow[0])

    px(img, 14, 30, yellow[0])
    px(img, 15, 30, yellow[0])
    px(img, 18, 30, yellow[0])
    px(img, 19, 30, yellow[0])

    # --- Tail 3 (Right, x=21..25, shortest length down to y=19; gold body with red stripe) ---
    vline(img, 26, 15, 19, wood[0])
    hline(img, 22, 25, 20, wood[0])
    for y in range(11, 18):
        px(img, 21, y, yellow[0])
        px(img, 25, y, yellow[0])
        if y == 11:
            px(img, 22, y, yellow[3])
            px(img, 23, y, red[3])
            px(img, 24, y, yellow[2])
        elif y in (12, 13):
            px(img, 22, y, yellow[5])
            px(img, 23, y, red[5] if y == 12 else red[4])
            px(img, 24, y, yellow[4])
        elif y == 17:
            px(img, 22, y, red[3])
            px(img, 23, y, yellow[4])
            px(img, 24, y, red[2])
        else:
            px(img, 22, y, yellow[4])
            px(img, 23, y, red[3])
            px(img, 24, y, yellow[3] if y < 16 else yellow[2])
    # Swallowtail V-notched tip at y=18..19
    px(img, 21, 18, yellow[0])
    px(img, 22, 18, yellow[3])
    px(img, 23, 18, yellow[0])
    px(img, 24, 18, yellow[2])
    px(img, 25, 18, yellow[0])
    px(img, 21, 19, yellow[0])
    px(img, 22, 19, yellow[0])
    px(img, 24, 19, yellow[0])
    px(img, 25, 19, yellow[0])

    return img


def draw_scroll_weight_bolster() -> Image.Image:
    """fa-library-scroll-weight-bolster (32x16):
    Long blue velvet bolster pinning a cream scroll flat to the floor,
    with the parchment curling up at one end and a heavy gold tassel at the other.
    """
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    cream = P["cream"]
    blue = P["blue"]
    navy = P["navy"]
    yellow = P["yellow"]
    orange = P["orange"]
    kuro = P["kuro"]

    # 1. Soft opaque contact shadow on floor
    hline(img, 2, 29, 14, kuro[0])
    hline(img, 25, 30, 13, kuro[0])
    px(img, 24, 13, kuro[1])

    # 2. Flat unrolled cream parchment scroll on the floor (x=6..24, y=2..13)
    hline(img, 6, 23, 2, cream[0])
    hline(img, 6, 23, 13, cream[0])
    vline(img, 24, 3, 12, cream[0])

    for y in range(3, 13):
        for x in range(6, 24):
            if y == 3:
                c = cream[5] if x < 18 else cream[4]
            elif y == 11 and 8 <= x <= 23:
                # Crisp shadow cast by the bolster pinning the parchment down
                c = cream[1] if x >= 11 else cream[2]
            elif y == 12:
                c = cream[5] if x < 17 else cream[4]
            else:
                c = cream[5] if x < 16 else cream[4]
            px(img, x, y, c)

    # Subtle manuscript writing lines on the visible flat parchment
    for tx in (8, 9, 11, 13, 14, 16, 19, 20, 22):
        px(img, tx, 3, cream[2])
    for tx in (9, 10, 12, 15, 16, 18, 21, 22):
        px(img, tx, 12, cream[3])
    px(img, 22, 6, cream[3])
    px(img, 22, 8, cream[3])

    # Shadow tucked immediately right of the upward parchment curl (x=6..7)
    vline(img, 6, 3, 11, cream[1])
    vline(img, 7, 3, 10, cream[2])

    # 3. Upward-curling cream parchment roll at the left end (x=1..6, y=1..13)
    hline(img, 2, 5, 1, cream[0])
    vline(img, 1, 2, 12, cream[0])
    vline(img, 6, 2, 12, cream[0])
    hline(img, 2, 5, 13, cream[0])

    # Cylindrical top-to-front barrel of the raised parchment curl (y=2..9)
    for y in range(2, 10):
        px(img, 2, y, cream[6] if y < 6 else cream[5])
        px(img, 3, y, cream[6] if y < 8 else cream[5])
        px(img, 4, y, cream[5] if y < 6 else cream[4])
        px(img, 5, y, cream[3] if y < 7 else cream[2])

    # 3/4 spiral coil end-cap at the front of the parchment roll (y=9..12, x=2..5)
    hline(img, 2, 5, 9, cream[1])
    px(img, 2, 10, cream[5])
    px(img, 3, 10, cream[0])
    px(img, 4, 10, cream[0])
    px(img, 5, 10, cream[4])

    px(img, 2, 11, cream[5])
    px(img, 3, 11, cream[4])
    px(img, 4, 11, cream[1])
    px(img, 5, 11, cream[3])

    hline(img, 2, 4, 12, cream[4])
    px(img, 5, 12, cream[3])

    # 4. Long royal-blue velvet bolster pinning the scroll flat (x=8..25, y=4..10)
    hline(img, 9, 24, 4, blue[0])
    hline(img, 9, 24, 10, navy[0])
    vline(img, 8, 5, 9, blue[0])

    for x in range(9, 25):
        # Plush 3/4 velvet cylinder shading (top plane y=5..6, front face y=7..9)
        right_falloff = 1 if x >= 21 else 0
        # Top velvet sheen
        if 11 <= x <= 18:
            c5 = blue[5]
        elif 9 <= x <= 21:
            c5 = blue[4]
        else:
            c5 = blue[3]
        c6 = blue[4] if x < 19 else blue[3]
        c7 = blue[2] if not right_falloff else navy[3]
        c8 = blue[1] if x < 19 else navy[2]
        c9 = navy[1]

        px(img, x, 5, c5)
        px(img, x, 6, c6)
        px(img, x, 7, c7)
        px(img, x, 8, c8)
        px(img, x, 9, c9)

    # Gathered velvet pleats at left end (x=9) and right end (x=24)
    px(img, 9, 5, blue[4])
    px(img, 9, 6, blue[2])
    px(img, 9, 7, blue[3])
    px(img, 9, 8, navy[1])
    px(img, 8, 7, yellow[3])  # tiny gold end button on left cap

    px(img, 24, 5, blue[3])
    px(img, 24, 6, blue[2])
    px(img, 24, 7, blue[1])
    px(img, 24, 8, navy[1])
    px(img, 24, 9, navy[0])

    # Decorative gold bullion piping bands near both ends of the velvet bolster (x=10, x=22)
    for gx in (10, 22):
        px(img, gx, 4, yellow[0])
        px(img, gx, 5, yellow[5] if gx == 10 else yellow[4])
        px(img, gx, 6, yellow[4])
        px(img, gx, 7, yellow[3])
        px(img, gx, 8, yellow[2])
        px(img, gx, 9, yellow[1])
        px(img, gx, 10, yellow[0])

    # 5. Heavy gold tassel at the right end (x=25..30, y=6..13)
    # Gold eyelet & thick cord emerging from right bolster cap
    px(img, 25, 5, yellow[0])
    px(img, 25, 6, yellow[4])
    px(img, 25, 7, yellow[5])
    px(img, 25, 8, yellow[2])
    px(img, 25, 9, yellow[0])

    # Heavy round gold bullion knot (x=26..28, y=6..9)
    px(img, 26, 6, yellow[0])
    px(img, 27, 6, yellow[0])
    px(img, 26, 7, yellow[5])
    px(img, 27, 7, yellow[4])
    px(img, 28, 7, yellow[0])
    px(img, 26, 8, yellow[3])
    px(img, 27, 8, yellow[4])
    px(img, 28, 8, yellow[2])
    px(img, 29, 8, yellow[0])
    # Cinched collar of tassel
    px(img, 25, 9, yellow[0])
    px(img, 26, 9, yellow[1])
    px(img, 27, 9, orange[2])
    px(img, 28, 9, yellow[1])
    px(img, 29, 9, yellow[0])

    # Thick splayed gold fringe skirt resting on the floor (x=25..30, y=10..13)
    px(img, 25, 10, yellow[0])
    px(img, 26, 10, yellow[5])
    px(img, 27, 10, yellow[3])
    px(img, 28, 10, yellow[4])
    px(img, 29, 10, yellow[2])
    px(img, 30, 10, yellow[0])

    px(img, 25, 11, yellow[0])
    px(img, 26, 11, yellow[4])
    px(img, 27, 11, orange[2])
    px(img, 28, 11, yellow[5])
    px(img, 29, 11, yellow[3])
    px(img, 30, 11, yellow[0])

    px(img, 25, 12, yellow[0])
    px(img, 26, 12, yellow[4])
    px(img, 27, 12, yellow[2])
    px(img, 28, 12, yellow[4])
    px(img, 29, 12, orange[2])
    px(img, 30, 12, yellow[1])
    px(img, 31, 12, yellow[0])

    # Splayed fringe tips at y=13
    px(img, 26, 13, yellow[0])
    px(img, 27, 13, yellow[3])
    px(img, 28, 13, yellow[0])
    px(img, 29, 13, yellow[2])
    px(img, 30, 13, yellow[0])
    # Trim x=31 back to transparent margin so sprite keeps clean 1px border
    px(img, 31, 12, (0, 0, 0, 0))
    px(img, 30, 12, yellow[0])

    return img


def draw_pear_bookends() -> Image.Image:
    """fa-library-pear-bookends (32x32):
    Two carved pear halves stand cut-side inward on a low base,
    their curved green backs and short stems enclosing a single thick red book.
    """
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = P["wood"]
    darkwood = P["darkwood"]
    floorwood = P["floorwood"]
    foliage = P["foliage"]
    moss = P["moss"]
    straw = P["straw"]
    red = P["red"]
    maple = P["maple"]
    cream = P["cream"]
    yellow = P["yellow"]
    kuro = P["kuro"]

    # 1. Soft opaque contact shadow under the low wooden base
    hline(img, 3, 29, 28, kuro[0])
    hline(img, 4, 28, 29, darkwood[0])
    px(img, 30, 26, kuro[0])
    px(img, 30, 27, kuro[0])

    # 2. Low carved wooden base (x=2..29, top plane y=20..24, front face y=25..27)
    hline(img, 3, 28, 20, wood[0])
    for y in range(21, 25):
        px(img, 2, y, wood[0])
        px(img, 29, y, darkwood[0])
        for x in range(3, 29):
            if y == 24:
                # Crisp front bevel highlight of top plane
                c = wood[6] if x < 12 else (wood[5] if x < 22 else wood[4])
            else:
                c = wood[5] if x < 11 else (wood[4] if x < 22 else wood[3])
            px(img, x, y, c)

    # Front face of low base (y=25..27)
    for x in range(2, 30):
        if x == 2:
            vline(img, x, 25, 27, wood[0])
        elif x == 29:
            vline(img, x, 25, 27, darkwood[0])
        else:
            px(img, x, 25, wood[4] if x < 12 else (wood[3] if x < 22 else wood[2]))
            grain = (x in (6, 7, 15, 16, 24))
            c26 = wood[3] if x < 12 else (wood[2] if x < 22 else wood[1])
            if grain and x >= 12:
                c26 = wood[1]
            px(img, x, 26, c26)
            px(img, x, 27, darkwood[0] if x >= 18 else wood[0])

    # Contact shadows cast onto the base top plane by pears & book
    hline(img, 5, 27, 23, wood[2])
    hline(img, 24, 28, 22, wood[2])
    hline(img, 26, 28, 23, wood[1])

    # 3. Single thick red book standing upright in center (x=11..20, y=3..24)
    # 3/4 Top plane of thick book (y=3..9): thick covers + cream page block + headband
    hline(img, 11, 20, 3, maple[0])
    for y in range(4, 9):
        # Left thick red leather board
        px(img, 11, y, maple[0])
        px(img, 12, y, red[5] if y < 7 else red[4])
        # Right thick red leather board
        px(img, 19, y, red[3] if y < 7 else red[2])
        px(img, 20, y, maple[0])
        # Cream page block with fine page striations
        for x in range(13, 19):
            if y == 4:
                c = cream[4]
            elif x in (14, 16):
                c = cream[4] if y < 7 else cream[3]
            else:
                c = cream[6] if x < 16 else cream[5]
            px(img, x, y, c)

    # Bookbinder headband & curved front leather spine lip (y=8..9)
    for x in range(13, 19):
        px(img, x, 8, yellow[4] if (x % 2 == 1) else red[3])
    px(img, 11, 9, maple[0])
    px(img, 12, 9, red[5])
    px(img, 13, 9, red[5])
    px(img, 14, 9, red[5])
    px(img, 15, 9, red[4])
    px(img, 16, 9, red[4])
    px(img, 17, 9, red[3])
    px(img, 18, 9, red[3])
    px(img, 19, 9, red[2])
    px(img, 20, 9, maple[0])

    # Front rounded thick red leather spine (y=10..24, x=11..20)
    spine_cols = [
        maple[0],  # x=11
        red[3],    # x=12
        red[4],    # x=13
        red[4],    # x=14
        red[3],    # x=15
        red[3],    # x=16
        red[2],    # x=17
        maple[3],  # x=18
        red[1],    # x=19
        maple[0],  # x=20
    ]
    for y in range(10, 24):
        for i, x in enumerate(range(11, 21)):
            px(img, x, y, spine_cols[i])
        # Specular leather sheen along left-front ridge of spine
        if y in (10, 11, 14, 15, 18, 19):
            px(img, 13, y, red[5])

    # Raised gold-tooled spine ribs at y=12, y=17, y=21
    for ry in (12, 17, 21):
        px(img, 12, ry, yellow[4])
        px(img, 13, ry, yellow[5])
        px(img, 14, ry, yellow[5])
        px(img, 15, ry, yellow[4])
        px(img, 16, ry, yellow[4])
        px(img, 17, ry, yellow[3])
        px(img, 18, ry, yellow[2])
        px(img, 19, ry, yellow[1])
        # Shadow directly beneath raised spine rib
        for x in range(12, 20):
            px(img, x, ry + 1, red[2] if x < 16 else maple[1])

    # Recessed dark-crimson & gold title panel on upper spine (y=14..15, x=14..17)
    fill_rect(img, 14, 14, 17, 15, maple[2])
    px(img, 14, 14, yellow[4])
    px(img, 15, 14, yellow[5])
    px(img, 16, 15, yellow[3])
    px(img, 17, 15, yellow[2])

    # Bottom edge of thick red book resting on wooden base
    hline(img, 11, 20, 24, maple[0])

    # 4. Two carved green pear halves standing cut-side inward (y=7..23) + short stems (y=4..7)
    # Pear profile: narrow upper neck (y=7..11) swelling into wide plump lower belly (y=14..20)
    left_outer_x = {
        7: 8,
        8: 7,
        9: 7,
        10: 7,
        11: 6,
        12: 5,
        13: 4,
        14: 3,
        15: 3,
        16: 3,
        17: 3,
        18: 3,
        19: 3,
        20: 4,
        21: 4,
        22: 5,
        23: 6,
    }

    # --- Short carved wooden stems at top of each pear half ---
    # Left stem curving up-left from (8..9, 7) to (6..7, 4)
    px(img, 6, 4, wood[0])
    px(img, 7, 4, wood[0])
    px(img, 5, 5, wood[0])
    px(img, 6, 5, floorwood[5])
    px(img, 7, 5, floorwood[3])
    px(img, 8, 5, wood[0])
    px(img, 6, 6, wood[0])
    px(img, 7, 6, floorwood[4])
    px(img, 8, 6, wood[3])
    px(img, 9, 6, wood[0])

    # Right stem curving up-right from (22..23, 7) to (24..25, 4)
    px(img, 24, 4, wood[0])
    px(img, 25, 4, wood[0])
    px(img, 23, 5, wood[0])
    px(img, 24, 5, floorwood[4])
    px(img, 25, 5, wood[3])
    px(img, 26, 5, wood[0])
    px(img, 22, 6, wood[0])
    px(img, 23, 6, floorwood[3])
    px(img, 24, 6, wood[2])
    px(img, 25, 6, wood[0])

    # --- Left Carved Pear Half (outer curved green back x=xL..9, flat cut inner rim x=10) ---
    for y in range(7, 24):
        xl = left_outer_x[y]
        if y == 7:
            hline(img, xl, 10, y, foliage[0])
            continue
        if y == 23:
            hline(img, xl, 10, y, foliage[0])
            continue

        for x in range(xl, 11):
            # Dark green outline on outer contour (plus slope pixels where width changes)
            prev_xl = left_outer_x[y - 1]
            next_xl = left_outer_x[y + 1]
            is_outer_outline = (
                x == xl
                or (x < prev_xl and y > 7)
                or (x < next_xl and y < 23)
            )
            if is_outer_outline and x < 10:
                px(img, x, y, foliage[0])
            elif x == 10:
                # Crisp pale carved pear-flesh inner cut edge pressed flat against book
                c_cut = straw[4] if y < 14 else (straw[3] if y < 20 else straw[2])
                px(img, x, y, c_cut)
            else:
                # 3D pear volume lit from top-left (bright neck top + upper-left belly dome)
                dx = (x - 5.2) / 3.5
                dy = (y - 14.2) / 5.5
                dist = math.sqrt(dx * dx + dy * dy)
                neck_top = (y <= 10 and x <= 9)
                if neck_top:
                    c = foliage[6] if x == 8 else foliage[5]
                elif dist < 0.48:
                    c = moss[5] if (x == 5 and y == 14) else foliage[6]
                elif dist < 0.85:
                    c = foliage[5]
                elif dist < 1.22:
                    c = foliage[4]
                elif y < 20:
                    c = foliage[3]
                else:
                    c = foliage[2]
                px(img, x, y, c)

    # Subtle pear skin speckles on left pear half
    px(img, 7, 15, moss[4])
    px(img, 6, 18, foliage[3])
    px(img, 8, 17, foliage[3])

    # --- Right Carved Pear Half (flat cut inner rim x=21, outer curved green back x=22..xR) ---
    for y in range(7, 24):
        xr = 31 - left_outer_x[y]
        if y == 7:
            hline(img, 21, xr, y, foliage[0])
            continue
        if y == 23:
            hline(img, 21, xr, y, foliage[0])
            continue

        prev_xr = 31 - left_outer_x[y - 1]
        next_xr = 31 - left_outer_x[y + 1]
        for x in range(21, xr + 1):
            is_outer_outline = (
                x == xr
                or (x > prev_xr and y > 7)
                or (x > next_xr and y < 23)
            )
            if is_outer_outline and x > 21:
                px(img, x, y, foliage[0])
            elif x == 21:
                # Inward flat cut edge catches top-left light bevel at top
                c_cut = straw[5] if y < 12 else (straw[4] if y < 18 else straw[3])
                px(img, x, y, c_cut)
            else:
                # Top-left light hits upper-inner dome (x=22..24, y=8..16); right/bottom curves into shade
                dx = (x - 23.2) / 3.5
                dy = (y - 13.8) / 5.2
                dist = math.sqrt(dx * dx + dy * dy)
                if y <= 10 and x == 22:
                    c = foliage[5]
                elif y <= 10:
                    c = foliage[4] if x == 23 else foliage[3]
                elif dist < 0.42:
                    c = foliage[6]
                elif dist < 0.78:
                    c = foliage[5]
                elif dist < 1.12:
                    c = foliage[4]
                elif dist < 1.48:
                    c = foliage[3]
                elif y < 21 and x < xr - 1:
                    c = foliage[2]
                else:
                    c = foliage[1]
                px(img, x, y, c)

    # Subtle pear skin speckles on right pear half
    px(img, 24, 16, foliage[3])
    px(img, 25, 18, foliage[2])

    return img


def validate_sprite(img: Image.Image, sprite_id: str, expected_size: tuple[int, int]) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    w, h = img.size
    pixels = img.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = pixels[x, y]
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in palette"
                )


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-library-bookbinder-ribbon-bin", (32, 32), draw_ribbon_bin()),
        ("fa-library-scroll-weight-bolster", (32, 16), draw_scroll_weight_bolster()),
        ("fa-library-pear-bookends", (32, 32), draw_pear_bookends()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, sprite_id, expected_size)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()