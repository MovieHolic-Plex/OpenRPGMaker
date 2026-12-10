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


RAMPS_RGBA: dict[str, list[tuple[int, int, int, int]]] = {
    name: [(*hex_to_rgb(hx), 255) for hx in shades]
    for name, shades in PALETTE.items()
}

ALLOWED_RGB: set[tuple[int, int, int]] = {
    hex_to_rgb(hx) for shades in PALETTE.values() for hx in shades
}


def c(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS_RGBA[ramp][idx]


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    lo, hi = (x1, x2) if x1 <= x2 else (x2, x1)
    for x in range(lo, hi + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    lo, hi = (y1, y2) if y1 <= y2 else (y2, y1)
    for y in range(lo, hi + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for i, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x, y = i % img.width, i // img.width
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in ALLOWED_RGB:
            x, y = i % img.width, i // img.width
            raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_fork_seat() -> Image.Image:
    """fa-camp-fork-seat (32x32): Forked oak trunk backrests, honey plank seat, dark V of bark."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow under the oak stump
    hline(img, 7, 24, 28, c("ink", 0))
    hline(img, 5, 26, 29, c("ink", 0))
    px(img, 5, 29, c("pavement", 0))
    px(img, 26, 29, c("pavement", 0))
    hline(img, 8, 23, 30, c("pavement", 0))

    # 2. Upper forked oak limbs forming two blunt backrests (y = 5..13)
    left_spans = {
        5: (4, 12),
        6: (4, 12),
        7: (4, 13),
        8: (4, 13),
        9: (5, 13),
        10: (5, 14),
        11: (5, 15),
        12: (6, 15),
        13: (6, 15),
    }
    for y, (xl, xr) in left_spans.items():
        for x in range(xl, xr + 1):
            if x == xl:
                col = c("wood", 0)
            elif x == xr:
                col = c("darkwood", 0)
            elif x <= xl + 2:
                col = c("wood", 5) if y <= 10 else c("wood", 4)
            elif x <= xl + 4:
                col = c("wood", 4)
            elif x == xl + 5 and 7 <= y <= 11:
                col = c("wood", 1)  # bark fissure
            elif x >= xr - 2:
                col = c("wood", 1) if x == xr - 1 else c("wood", 2)
            else:
                col = c("wood", 3)
            px(img, x, y, col)

    right_spans = {
        5: (19, 27),
        6: (19, 27),
        7: (18, 27),
        8: (18, 27),
        9: (18, 26),
        10: (17, 26),
        11: (16, 26),
        12: (16, 25),
        13: (16, 25),
    }
    for y, (xl, xr) in right_spans.items():
        for x in range(xl, xr + 1):
            if x == xl:
                col = c("darkwood", 0) if y >= 11 else c("wood", 0)
            elif x == xr:
                col = c("darkwood", 0)
            elif x <= xl + 2:
                col = c("wood", 4) if x == xl + 1 else c("wood", 3)
            elif x == xl + 4 and 7 <= y <= 11:
                col = c("wood", 1)  # bark fissure
            elif x >= xr - 2:
                col = c("wood", 1)
            else:
                col = c("wood", 2) if x > (xl + xr) // 2 else c("wood", 3)
            px(img, x, y, col)

    # Fork crotch V-join right behind the seat
    vline(img, 15, 11, 13, c("darkwood", 0))
    vline(img, 16, 11, 13, c("darkwood", 0))
    px(img, 14, 12, c("wood", 1))
    px(img, 17, 12, c("wood", 1))

    # Blunt sawn 3/4 oval tops of both backrests (y = 2..6)
    # Left sawn top (center x=8, y=4)
    hline(img, 6, 10, 2, c("wood", 0))
    hline(img, 5, 11, 3, c("cedar", 6))
    px(img, 5, 3, c("wood", 0))
    px(img, 11, 3, c("wood", 0))
    hline(img, 4, 12, 4, c("cedar", 5))
    px(img, 4, 4, c("wood", 0))
    px(img, 12, 4, c("wood", 0))
    px(img, 7, 4, c("cedar", 3))
    px(img, 8, 4, c("wood", 3))  # heartwood pith
    px(img, 9, 4, c("cedar", 4))
    hline(img, 5, 11, 5, c("cedar", 5))
    px(img, 5, 5, c("wood", 1))
    px(img, 11, 5, c("wood", 1))
    px(img, 8, 5, c("cedar", 4))
    hline(img, 6, 10, 6, c("wood", 1))
    px(img, 6, 6, c("wood", 3))
    px(img, 7, 6, c("wood", 3))

    # Right sawn top (center x=23, y=4)
    hline(img, 21, 25, 2, c("wood", 0))
    hline(img, 20, 26, 3, c("cedar", 5))
    px(img, 21, 3, c("cedar", 6))
    px(img, 22, 3, c("cedar", 6))
    px(img, 20, 3, c("wood", 0))
    px(img, 26, 3, c("darkwood", 0))
    hline(img, 19, 27, 4, c("cedar", 4))
    px(img, 19, 4, c("wood", 0))
    px(img, 27, 4, c("darkwood", 0))
    px(img, 20, 4, c("cedar", 5))
    px(img, 22, 4, c("cedar", 3))
    px(img, 23, 4, c("wood", 3))  # heartwood pith
    px(img, 24, 4, c("cedar", 3))
    hline(img, 20, 26, 5, c("cedar", 4))
    px(img, 20, 5, c("wood", 1))
    px(img, 26, 5, c("darkwood", 1))
    hline(img, 21, 25, 6, c("wood", 1))
    px(img, 24, 6, c("darkwood", 1))
    px(img, 25, 6, c("darkwood", 1))

    # 3. Lower trunk base below seat (y = 20..28) with root flare & dark V of bark
    base_spans = {
        20: (7, 24),
        21: (7, 24),
        22: (7, 24),
        23: (6, 25),
        24: (6, 25),
        25: (5, 26),
        26: (5, 26),
        27: (5, 26),
    }
    for y, (xl, xr) in base_spans.items():
        for x in range(xl, xr + 1):
            if x == xl:
                col = c("wood", 0)
            elif x == xr:
                col = c("darkwood", 0)
            elif x <= 11:
                col = c("wood", 5) if x in (8, 9) and y >= 22 else c("wood", 4)
            elif x <= 15:
                col = c("wood", 3)
            elif x <= 20:
                col = c("wood", 2)
            else:
                col = c("wood", 1) if x >= xr - 2 else c("wood", 2)
            px(img, x, y, col)

    # Vertical bark texture & root toes
    vline(img, 7, 24, 27, c("wood", 2))
    vline(img, 10, 24, 27, c("wood", 3))
    vline(img, 22, 23, 27, c("wood", 1))
    hline(img, 6, 9, 28, c("wood", 0))
    hline(img, 13, 18, 28, c("darkwood", 0))
    hline(img, 22, 25, 28, c("darkwood", 0))
    px(img, 10, 27, c("wood", 0))
    px(img, 11, 27, c("wood", 0))
    px(img, 20, 27, c("darkwood", 0))
    px(img, 21, 27, c("darkwood", 0))

    # Under-seat cast shadow at top of trunk base
    hline(img, 8, 23, 21, c("wood", 1))
    hline(img, 19, 23, 21, c("darkwood", 1))

    # Bold dark V of bark down the front of the oak trunk (y = 21..28)
    v_rows = [
        (21, 11, 20),
        (22, 11, 20),
        (23, 12, 19),
        (24, 13, 18),
        (25, 13, 18),
        (26, 14, 17),
        (27, 15, 16),
        (28, 15, 16),
    ]
    for y, vx_l, vx_r in v_rows:
        # Recessed bark inside the V wedge
        if vx_r - vx_l > 3:
            for ix in range(vx_l + 2, vx_r - 1):
                px(img, ix, y, c("wood", 1) if ix >= 16 else c("wood", 2))
        # Left dark arm of V (2px thick) + outer lit bark collar
        px(img, vx_l, y, c("darkwood", 0))
        if vx_l + 1 <= vx_r:
            px(img, vx_l + 1, y, c("wood", 0) if y < 26 else c("darkwood", 0))
        if y >= 22:
            px(img, vx_l - 1, y, c("wood", 5) if y <= 25 else c("wood", 4))
        # Right dark arm of V (2px thick) + outer bark collar
        px(img, vx_r, y, c("darkwood", 0))
        if vx_r - 1 >= vx_l:
            px(img, vx_r - 1, y, c("wood", 0) if y < 26 else c("darkwood", 0))
        if y >= 22 and vx_r + 1 < 25:
            px(img, vx_r + 1, y, c("wood", 3))

    # 4. Single honey-colored plank seat (x = 2..29, y = 13..20)
    # Back outline of plank
    hline(img, 3, 28, 13, c("floorwood", 0))
    hline(img, 7, 14, 13, c("darkwood", 0))
    hline(img, 17, 24, 13, c("darkwood", 0))

    # Top plane of honey plank (y = 14..17)
    for y in range(14, 18):
        xl, xr = (3, 28) if y == 14 else (2, 29)
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = c("floorwood", 0)
            elif y == 17:
                # Front sunlit bevel edge
                if 5 <= x <= 10:
                    col = c("yellow", 4)
                elif x <= 21:
                    col = c("floorwood", 5)
                else:
                    col = c("floorwood", 4)
            else:
                if x <= 19:
                    col = c("floorwood", 5) if (x + y) % 5 != 0 else c("floorwood", 4)
                else:
                    col = c("floorwood", 4)
            px(img, x, y, col)

    # Plank wood grain & joinery pegs on top plane
    hline(img, 5, 11, 15, c("floorwood", 3))
    hline(img, 14, 21, 16, c("floorwood", 3))
    hline(img, 22, 27, 15, c("floorwood", 3))
    px(img, 8, 15, c("floorwood", 1))
    px(img, 23, 15, c("floorwood", 1))

    # Front slab face of honey plank (y = 18..20)
    for x in range(2, 30):
        if x in (2, 29):
            px(img, x, 18, c("floorwood", 0))
            px(img, x, 19, c("floorwood", 0))
        else:
            px(img, x, 18, c("floorwood", 3) if x <= 19 else c("floorwood", 2))
            px(img, x, 19, c("floorwood", 2) if x <= 14 else c("floorwood", 1))
    hline(img, 9, 13, 18, c("floorwood", 2))
    hline(img, 18, 24, 19, c("floorwood", 1))
    hline(img, 3, 28, 20, c("floorwood", 0))

    return img


def draw_butterfly_table() -> Image.Image:
    """fa-camp-butterfly-table (48x32): Extended leaf over swung-out leg, opposite front-folded leaf."""
    img = Image.new("RGBA", (48, 32), (0, 0, 0, 0))

    # 1. Ground contact shadows under the main legs and swung-out butterfly leg
    hline(img, 3, 9, 29, c("ink", 0))
    hline(img, 4, 8, 30, c("pavement", 0))
    hline(img, 23, 29, 29, c("ink", 0))
    hline(img, 24, 28, 30, c("pavement", 0))
    hline(img, 38, 44, 28, c("ink", 0))
    hline(img, 37, 43, 29, c("pavement", 0))
    hline(img, 8, 11, 27, c("pavement", 0))
    hline(img, 20, 23, 27, c("pavement", 0))

    # 2. Rear legs peeking behind for 3/4 depth
    for y in range(23, 27):
        px(img, 8, y, c("cedar", 1))
        px(img, 9, y, c("cedar", 2))
        px(img, 10, y, c("cedar", 0))
        px(img, 21, y, c("cedar", 0))
        px(img, 22, y, c("cedar", 2))
        px(img, 23, y, c("cedar", 1))
    hline(img, 8, 10, 27, c("cedar", 0))
    hline(img, 21, 23, 27, c("cedar", 0))

    # 3. Swung-out butterfly gateleg under the extended right leaf (x = 27..42, y = 14..28)
    # Upper horizontal swing rail directly beneath extended leaf
    hline(img, 28, 42, 14, c("cedar", 1))
    hline(img, 28, 41, 15, c("cedar", 3))
    px(img, 42, 15, c("cedar", 0))
    hline(img, 28, 38, 16, c("cedar", 0))

    # Outer vertical post of swung-out leg (x = 39..42, y = 15..28)
    for y in range(15, 28):
        px(img, 39, y, c("cedar", 0))
        px(img, 40, y, c("cedar", 2) if y == 15 else c("cedar", 4))
        px(img, 41, y, c("cedar", 2) if y >= 25 else c("cedar", 3))
        px(img, 42, y, c("cedar", 0))
    hline(img, 39, 42, 28, c("cedar", 0))

    # Diagonal butterfly brace from center post (28, 25) up to outer post (39, 18)
    for dx in range(12):
        x = 28 + dx
        yc = int(round(25 - dx * (7.0 / 11.0)))
        px(img, x, yc - 1, c("cedar", 0))
        px(img, x, yc, c("cedar", 4))
        px(img, x, yc + 1, c("cedar", 2))
        px(img, x, yc + 2, c("cedar", 0))

    # 4. Main front pine legs (left x = 4..7, center-right x = 24..27)
    for y in range(13, 29):
        px(img, 4, y, c("cedar", 0))
        px(img, 5, y, c("cedar", 4))
        px(img, 6, y, c("cedar", 3))
        px(img, 7, y, c("cedar", 0))

        px(img, 24, y, c("cedar", 0))
        px(img, 25, y, c("cedar", 4))
        px(img, 26, y, c("cedar", 2))
        px(img, 27, y, c("cedar", 0))
    hline(img, 4, 7, 29, c("cedar", 0))
    hline(img, 24, 27, 29, c("cedar", 0))

    # Steel pivot pins where butterfly leg swings out from center post
    px(img, 27, 15, c("steel", 4))
    px(img, 27, 25, c("steel", 4))

    # 5. Pine tabletop + extended right leaf (y = 4..13, x = 4..45)
    top_spans = {
        4: (5, 43),
        5: (4, 44),
        6: (4, 45),
        7: (4, 45),
        8: (4, 45),
        9: (4, 45),
        10: (4, 45),
        11: (4, 44),
        12: (4, 43),
    }
    for y, (xl, xr) in top_spans.items():
        if y == 4:
            hline(img, xl, xr, y, c("cedar", 0))
            continue
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = c("cedar", 0)
            elif y == 5:
                col = c("cedar", 6) if x <= 40 else c("cedar", 5)
            elif x == 5:
                col = c("cedar", 6)
            elif y in (7, 10):
                # Pine plank seams
                col = c("cedar", 4) if x in (11, 22, 34) else c("cedar", 3)
            elif y == 12 and x >= 27:
                col = c("cedar", 5) if x <= 40 else c("cedar", 4)
            else:
                col = c("cedar", 5) if x <= 33 else c("cedar", 4)
            px(img, x, y, col)

    # Subtle pine knots & grain highlights on top surface
    hline(img, 9, 14, 6, c("cedar", 6))
    hline(img, 16, 21, 9, c("cedar", 6))
    hline(img, 30, 36, 8, c("cedar", 6))
    hline(img, 38, 42, 11, c("cedar", 3))

    # Leaf hinge seam separating main top (x <= 26) and extended right leaf (x >= 27)
    vline(img, 26, 5, 12, c("cedar", 1))
    vline(img, 27, 5, 12, c("cedar", 6))
    px(img, 26, 7, c("cedar", 0))
    px(img, 26, 10, c("cedar", 0))

    # Front thickness & bottom outline of the extended right leaf (y = 13..14)
    hline(img, 27, 42, 13, c("cedar", 2))
    hline(img, 28, 35, 13, c("cedar", 3))
    px(img, 43, 12, c("cedar", 0))
    px(img, 44, 11, c("cedar", 0))
    px(img, 43, 13, c("cedar", 0))
    hline(img, 27, 42, 14, c("cedar", 0))

    # 6. Opposite leaf folded flat against the front (x = 6..25, y = 12..25)
    # 1px shadow cast by folded leaf onto front legs
    vline(img, 5, 14, 22, c("cedar", 2))
    vline(img, 26, 14, 22, c("cedar", 1))

    # Rounded-corner silhouette of the hanging front leaf
    front_leaf_spans = {
        12: (7, 24),
        13: (7, 24),
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (7, 24),
        23: (8, 23),
        24: (9, 22),
        25: (11, 20),
    }
    for y, (xl, xr) in front_leaf_spans.items():
        if y in (12, 25):
            hline(img, xl, xr, y, c("cedar", 0))
            continue
        for x in range(xl, xr + 1):
            if x in (xl, xr) or (y == 24 and x in (xl + 1, xr - 1)):
                col = c("cedar", 0)
            elif y == 13:
                col = c("cedar", 5) if x <= 19 else c("cedar", 4)
            elif y in (17, 21):
                # Matching horizontal pine plank seams
                col = c("cedar", 2)
            elif x == xl + 1 and y <= 21:
                col = c("cedar", 5)
            elif y >= 22 or x >= 21:
                col = c("cedar", 2) if (x >= 19 and y >= 21) else c("cedar", 3)
            else:
                col = c("cedar", 4) if x <= 16 and y <= 19 else c("cedar", 3)
            px(img, x, y, col)

    # Subtle pine grain across the folded front leaf
    hline(img, 8, 12, 15, c("cedar", 5))
    hline(img, 18, 23, 19, c("cedar", 2))
    hline(img, 10, 15, 22, c("cedar", 4))

    # 7. Broad leather hinge strapping the folded front leaf (x = 12..19, y = 9..18)
    # Upper flap anchored on horizontal tabletop (y = 9..11)
    hline(img, 13, 18, 9, c("wood", 0))
    for y in (10, 11):
        px(img, 12, y, c("wood", 0))
        px(img, 19, y, c("wood", 0))
        hline(img, 13, 18, y, c("floorwood", 3))
    hline(img, 13, 15, 10, c("floorwood", 4))
    # Upper rivets
    px(img, 14, 11, c("yellow", 4))
    px(img, 17, 11, c("yellow", 4))

    # Hinge bend over front edge (y = 12..13)
    px(img, 12, 12, c("wood", 0))
    px(img, 19, 12, c("wood", 0))
    hline(img, 13, 18, 12, c("floorwood", 4))
    px(img, 12, 13, c("wood", 0))
    px(img, 19, 13, c("wood", 0))
    hline(img, 13, 18, 13, c("wood", 1))

    # Lower flap strapped onto the hanging front leaf (y = 14..18)
    for y in range(14, 18):
        px(img, 12, y, c("wood", 0))
        px(img, 19, y, c("wood", 0))
        hline(img, 13, 18, y, c("floorwood", 2))
        px(img, 13, y, c("floorwood", 3))
        px(img, 18, y, c("floorwood", 1))
    # Lower rivets
    px(img, 14, 16, c("yellow", 4))
    px(img, 17, 16, c("yellow", 4))
    # Beveled bottom strap outline & 1px shadow
    hline(img, 13, 18, 18, c("wood", 0))
    hline(img, 13, 18, 19, c("cedar", 2))

    return img


def draw_stone_lid_oven() -> Image.Image:
    """fa-camp-stone-lid-oven (32x32): 3 orange coals in raised rim of squat black iron pot lid."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft opaque contact shadow beneath pot and stubby feet
    hline(img, 7, 24, 27, c("pavement", 0))
    hline(img, 6, 25, 28, c("stone", 0))
    hline(img, 6, 25, 29, c("pavement", 0))
    hline(img, 10, 21, 30, c("pavement", 0))

    # 2. Squat black cast-iron pot body (x = 6..25, y = 14..26)
    body_spans = {
        14: (6, 25),
        15: (6, 25),
        16: (6, 25),
        17: (6, 25),
        18: (6, 25),
        19: (6, 25),
        20: (6, 25),
        21: (6, 25),
        22: (6, 25),
        23: (7, 24),
        24: (8, 23),
        25: (10, 21),
        26: (13, 18),
    }
    for y, (xl, xr) in body_spans.items():
        if y == 26:
            hline(img, xl, xr, y, c("kuro", 0))
            continue
        for x in range(xl, xr + 1):
            if x in (xl, xr) or (y == 25 and x in (xl + 1, xr - 1)):
                col = c("kuro", 0)
            elif y == 15:
                col = c("kuro", 0) if x >= 15 else c("kuro", 1)
            elif y >= 24:
                col = c("kuro", 2) if x <= 14 else c("kuro", 1)
            elif x == 7:
                col = c("kuro", 2)
            elif x in (8, 9, 10):
                if x == 9 and 17 <= y <= 21:
                    col = c("kuro", 5)
                elif x == 10 and 18 <= y <= 20:
                    col = c("kuro", 5)
                else:
                    col = c("kuro", 4)
            elif x in (11, 12, 13):
                col = c("kuro", 3)
            elif x <= 17:
                col = c("kuro", 2)
            elif x == 23 and 17 <= y <= 21:
                col = c("kuro", 2)
            else:
                col = c("kuro", 1)
            px(img, x, y, col)

    # Subtle cast-iron surface pit texture
    px(img, 10, 17, c("kuro", 3))
    px(img, 12, 21, c("kuro", 2))
    px(img, 16, 19, c("kuro", 1))

    # 3. Three stubby cast-iron feet (left x=7..10, center-front x=14..17, right x=21..24)
    # Left foot (y = 24..28)
    for y in range(25, 28):
        px(img, 7, y, c("kuro", 0))
        px(img, 8, y, c("kuro", 4))
        px(img, 9, y, c("kuro", 2))
        px(img, 10, y, c("kuro", 0))
    px(img, 7, 24, c("kuro", 0))
    px(img, 8, 24, c("kuro", 3))
    px(img, 9, 24, c("kuro", 2))
    hline(img, 7, 10, 28, c("kuro", 0))

    # Center-front foot (y = 25..29)
    for y in range(26, 29):
        px(img, 14, y, c("kuro", 0))
        px(img, 15, y, c("kuro", 4) if y < 28 else c("kuro", 3))
        px(img, 16, y, c("kuro", 2))
        px(img, 17, y, c("kuro", 0))
    px(img, 14, 25, c("kuro", 0))
    px(img, 15, 25, c("kuro", 3))
    px(img, 16, 25, c("kuro", 2))
    px(img, 17, 25, c("kuro", 0))
    hline(img, 14, 17, 29, c("kuro", 0))

    # Right foot (y = 24..28)
    for y in range(25, 28):
        px(img, 21, y, c("kuro", 0))
        px(img, 22, y, c("kuro", 3))
        px(img, 23, y, c("kuro", 1))
        px(img, 24, y, c("kuro", 0))
    px(img, 22, 24, c("kuro", 2))
    px(img, 23, 24, c("kuro", 1))
    px(img, 24, 24, c("kuro", 0))
    hline(img, 21, 24, 28, c("kuro", 0))

    # 4. Two square side grips projecting from left (x = 2..6) and right (x = 25..29)
    # Left square grip (y = 16..20)
    hline(img, 2, 6, 16, c("kuro", 0))
    px(img, 2, 17, c("kuro", 0))
    px(img, 3, 17, c("kuro", 5))
    px(img, 4, 17, c("kuro", 4))
    px(img, 5, 17, c("kuro", 4))
    px(img, 6, 17, c("kuro", 3))
    px(img, 2, 18, c("kuro", 0))
    px(img, 3, 18, c("kuro", 5))
    px(img, 4, 18, c("kuro", 1))  # square lug dimple
    px(img, 5, 18, c("kuro", 4))
    px(img, 6, 18, c("kuro", 3))
    px(img, 2, 19, c("kuro", 0))
    hline(img, 3, 5, 19, c("kuro", 2))
    px(img, 6, 19, c("kuro", 1))
    hline(img, 2, 6, 20, c("kuro", 0))

    # Right square grip (y = 16..20)
    hline(img, 25, 29, 16, c("kuro", 0))
    px(img, 25, 17, c("kuro", 2))
    px(img, 26, 17, c("kuro", 4))
    px(img, 27, 17, c("kuro", 3))
    px(img, 28, 17, c("kuro", 4))
    px(img, 29, 17, c("kuro", 0))
    px(img, 25, 18, c("kuro", 2))
    px(img, 26, 18, c("kuro", 3))
    px(img, 27, 18, c("kuro", 1))  # square lug dimple
    px(img, 28, 18, c("kuro", 3))
    px(img, 29, 18, c("kuro", 0))
    hline(img, 25, 28, 19, c("kuro", 1))
    px(img, 29, 19, c("kuro", 0))
    hline(img, 25, 29, 20, c("kuro", 0))

    # 5. Squat cast-iron pot lid with 3D raised outer rim (x = 5..26, y = 4..14)
    lid_spans = {
        4: (10, 21),
        5: (7, 24),
        6: (6, 25),
        7: (5, 26),
        8: (5, 26),
        9: (5, 26),
        10: (5, 26),
        11: (6, 25),
        12: (6, 25),
        13: (7, 24),
        14: (8, 23),
    }
    for y, (xl, xr) in lid_spans.items():
        if y in (4, 14):
            hline(img, xl, xr, y, c("kuro", 0))
            continue
        for x in range(xl, xr + 1):
            if x in (xl, xr):
                col = c("kuro", 0)
            elif y == 5:
                if x in (8, 9, 22, 23):
                    col = c("kuro", 0) if x in (8, 23) else c("kuro", 4)
                else:
                    col = c("kuro", 5) if x <= 17 else c("kuro", 4)
            elif y == 6:
                if x <= 9:
                    col = c("kuro", 5)
                elif x >= 22:
                    col = c("kuro", 3)
                else:
                    # Inner back drop wall of raised rim
                    col = c("kuro", 0)
            elif 7 <= y <= 10:
                if x == 6:
                    col = c("kuro", 5)  # Left raised rim crest
                elif x == 7:
                    col = c("kuro", 0) if y <= 8 else c("kuro", 1)  # Inner left wall
                elif x == 24:
                    col = c("kuro", 3)  # Inner right lit wall of raised rim
                elif x == 25:
                    col = c("kuro", 2)  # Outer right rim skirt
                else:
                    col = c("kuro", 2) if (x + y) % 4 == 0 else c("kuro", 1)  # Lid floor
            elif y == 11:
                if x in (7, 8):
                    col = c("kuro", 4)
                elif x in (23, 24):
                    col = c("kuro", 3)
                else:
                    col = c("kuro", 1)
            elif y == 12:
                # Front raised rim crest spanning across front of lid
                col = c("kuro", 5) if x <= 14 else (c("kuro", 4) if x <= 19 else c("kuro", 3))
            else:  # y == 13, front thickness skirt of lid
                col = c("kuro", 3) if x <= 13 else (c("kuro", 2) if x <= 18 else c("kuro", 1))
            px(img, x, y, col)

    # Warm ember glow reflected on recessed iron floor & inner rim around the coals
    for gx, gy in [
        (8, 9), (12, 7), (12, 8), (18, 7), (18, 8), (23, 8),
        (12, 10), (18, 10), (10, 9), (20, 9),
    ]:
        px(img, gx, gy, c("orange", 0))

    # 6. Three distinct glowing orange coals inside the raised lid rim
    # Coal 1 (Back-left: x = 8..11, y = 6..8)
    px(img, 9, 6, c("orange", 3))
    px(img, 10, 6, c("orange", 2))
    px(img, 8, 7, c("orange", 3))
    px(img, 9, 7, c("orange", 5))
    px(img, 10, 7, c("orange", 4))
    px(img, 11, 7, c("orange", 2))
    px(img, 8, 8, c("orange", 1))
    px(img, 9, 8, c("orange", 4))
    px(img, 10, 8, c("orange", 3))
    px(img, 11, 8, c("orange", 1))

    # Coal 2 (Back-right: x = 19..22, y = 6..8)
    px(img, 20, 6, c("orange", 3))
    px(img, 21, 6, c("orange", 2))
    px(img, 19, 7, c("orange", 4))
    px(img, 20, 7, c("orange", 5))
    px(img, 21, 7, c("orange", 4))
    px(img, 22, 7, c("orange", 2))
    px(img, 19, 8, c("orange", 2))
    px(img, 20, 8, c("orange", 3))
    px(img, 21, 8, c("orange", 2))
    px(img, 22, 8, c("orange", 1))

    # Coal 3 (Front-center: x = 13..17, y = 8..11)
    px(img, 14, 8, c("orange", 3))
    px(img, 15, 8, c("orange", 4))
    px(img, 16, 8, c("orange", 2))
    px(img, 13, 9, c("orange", 3))
    px(img, 14, 9, c("orange", 5))
    px(img, 15, 9, c("yellow", 4))
    px(img, 16, 9, c("orange", 4))
    px(img, 17, 9, c("orange", 2))
    px(img, 13, 10, c("orange", 1))
    px(img, 14, 10, c("orange", 4))
    px(img, 15, 10, c("orange", 3))
    px(img, 16, 10, c("orange", 2))
    px(img, 17, 10, c("orange", 1))
    px(img, 14, 11, c("orange", 1))
    px(img, 15, 11, c("orange", 2))
    px(img, 16, 11, c("orange", 0))

    return img


def main() -> None:
    random.seed(1634)
    if len(sys.argv) < 2:
        raise RuntimeError("Usage: python generate_sprites.py <output_directory>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-camp-fork-seat", (32, 32), draw_fork_seat()),
        ("fa-camp-butterfly-table", (48, 32), draw_butterfly_table()),
        ("fa-camp-stone-lid-oven", (32, 32), draw_stone_lid_oven()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        save_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(save_path, format="PNG")


if __name__ == "__main__":
    main()