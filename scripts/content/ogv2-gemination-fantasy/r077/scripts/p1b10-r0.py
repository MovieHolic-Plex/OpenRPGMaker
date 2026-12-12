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


def hex_to_rgba(hex_str: str) -> tuple:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS = {name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()}
ALLOWED_RGB = {(c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols}


def set_px(img: Image.Image, x: int, y: int, color: tuple) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def fill_span(img: Image.Image, y: int, x0: int, x1: int, color: tuple) -> None:
    for x in range(x0, x1 + 1):
        set_px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple, sprite_id: str) -> None:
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
                    f"{sprite_id}: off-palette RGB ({r}, {g}, {b}) at ({x}, {y})"
                )


def draw_ribboned_ring_loaf() -> Image.Image:
    """32x16: Braided open ring loaf on a dark square board with a wide red two-loop ribbon."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    ink = RAMPS["ink"]
    dw = RAMPS["darkwood"]
    bread = RAMPS["floorwood"]
    org = RAMPS["orange"]
    red = RAMPS["red"]

    # 1. Opaque ground contact shadow under the board and projecting lower ribbon loop
    fill_span(img, 15, 4, 22, ink[0])
    set_px(img, 3, 15, ink[1])
    set_px(img, 23, 15, ink[1])
    for y in range(5, 14):
        set_px(img, 24, y, ink[0])
    set_px(img, 24, 4, ink[1])
    set_px(img, 24, 14, ink[1])
    fill_span(img, 14, 26, 28, ink[1])

    # 2. Dark square board in 3/4 view (x=2..23, y=2..14)
    # Top plane (y=2..12) + front thickness face (y=13..14)
    draw.rectangle([3, 3, 22, 12], fill=dw[3])
    fill_span(img, 2, 3, 22, dw[0])
    for y in range(3, 14):
        set_px(img, 2, y, dw[0])
        set_px(img, 23, y, dw[0])

    # Board top-left lit bevel and subtle plank grain
    fill_span(img, 3, 3, 11, dw[5])
    fill_span(img, 3, 12, 21, dw[4])
    set_px(img, 22, 3, dw[3])
    for y in range(4, 8):
        set_px(img, 3, y, dw[5])
    for y in range(8, 12):
        set_px(img, 3, y, dw[4])
    for y in (6, 9):
        fill_span(img, y, 4, 22, dw[2])
    for y in range(4, 12):
        set_px(img, 21, y, dw[2])
        set_px(img, 22, y, dw[2])

    # Board front lip (y=12) and vertical front face (y=13..14)
    fill_span(img, 12, 3, 10, dw[4])
    fill_span(img, 12, 11, 17, dw[3])
    fill_span(img, 12, 18, 22, dw[2])
    fill_span(img, 13, 3, 10, dw[2])
    fill_span(img, 13, 11, 22, dw[1])
    fill_span(img, 14, 3, 22, dw[0])

    # Loaf cast shadow on the dark board
    fill_span(img, 12, 7, 19, dw[1])
    fill_span(img, 13, 8, 19, dw[1])

    # 3. Thick braided ring loaf (x=4..21, y=1..12) with open center hole (x=10..15, y=6..7)
    cx, cy = 12.5, 6.6
    mask = set()
    for y in range(1, 13):
        for x in range(4, 22):
            # Keep open ring center hole where dark board remains clearly visible
            if 10 <= x <= 15 and 6 <= y <= 7:
                continue
            dx = (x - cx) / 8.9
            dy = (y - cy) / 5.75
            ang = math.atan2(y - cy, x - cx)
            scallop = 0.045 * math.cos(10.0 * ang)
            if dx * dx + dy * dy <= (1.0 + scallop) ** 2:
                mask.add((x, y))

    # Carve clean board hole shading inside the open ring (x=10..15, y=6..7)
    fill_span(img, 6, 10, 15, dw[1])
    fill_span(img, 7, 10, 13, dw[2])
    fill_span(img, 7, 14, 15, dw[1])

    for (x, y) in sorted(mask):
        is_edge = any(
            (nx, ny) not in mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        if is_edge:
            set_px(img, x, y, bread[0])
            continue

        # Base 3/4 torus volume shading with top-left light
        ang = math.atan2(y - cy, x - cx)
        # Diagonal braid twist strands around the ring
        twist = math.sin(9.0 * ang + 0.55 * ((x - cx) * math.sin(ang) - (y - cy) * math.cos(ang)))

        # Determine front-face vs top-plane height on each ring segment
        is_front_belly = (y >= 10) or (y == 4 and 10 <= x <= 15)
        light_bias = -0.55 * ((x - cx) / 8.5) - 0.65 * ((y - cy) / 5.5)

        if is_front_belly:
            if twist < -0.35:
                col = bread[1]
            elif light_bias > 0.05:
                col = bread[3]
            else:
                col = bread[2]
        else:
            if twist < -0.42:
                col = bread[2] if light_bias > -0.1 else bread[1]
            elif twist > 0.45:
                if light_bias > 0.18:
                    col = org[5]
                elif light_bias > -0.15:
                    col = bread[5]
                else:
                    col = bread[4]
            else:
                if light_bias > 0.15:
                    col = bread[5]
                elif light_bias > -0.2:
                    col = bread[4]
                else:
                    col = bread[3]
        set_px(img, x, y, col)

    # Crisp hand-tuned braid plaits and glossy egg-wash highlights on top/left/front
    braid_creases = [
        (8, 2), (9, 3), (12, 2), (12, 3), (15, 2), (16, 3),
        (6, 5), (7, 5), (6, 8), (7, 7),
        (8, 10), (9, 9), (12, 9), (12, 10), (15, 9), (16, 10),
    ]
    for bx, by in braid_creases:
        if (bx, by) in mask:
            set_px(img, bx, by, bread[2] if by < 9 else bread[1])

    braid_highlights = [
        (7, 3), (10, 2), (11, 2), (14, 2), (5, 4), (6, 4), (5, 6), (6, 6), (10, 9), (14, 9)
    ]
    for hx, hy in braid_highlights:
        if (hx, hy) in mask:
            set_px(img, hx, hy, org[5] if (hx + hy) < 16 else bread[5])

    # 4. Wide red ribbon wrapped around right side of loaf + knot + two projecting loops
    # Band cinching the right arch of the loaf (x=16..21, y=5..9)
    fill_span(img, 5, 17, 21, red[0])
    set_px(img, 16, 6, red[0])
    fill_span(img, 6, 17, 18, red[5])
    fill_span(img, 6, 19, 20, red[4])
    set_px(img, 21, 6, red[3])

    set_px(img, 16, 7, red[0])
    fill_span(img, 7, 17, 19, red[4])
    fill_span(img, 7, 20, 21, red[3])

    set_px(img, 16, 8, red[0])
    fill_span(img, 8, 17, 19, red[3])
    fill_span(img, 8, 20, 21, red[2])
    fill_span(img, 9, 17, 21, red[0])

    # Center ribbon knot (x=21..23, y=5..9)
    fill_span(img, 5, 21, 22, red[0])
    set_px(img, 21, 6, red[4])
    set_px(img, 22, 6, red[5])
    set_px(img, 23, 6, red[0])
    set_px(img, 21, 7, red[3])
    set_px(img, 22, 7, red[4])
    set_px(img, 23, 7, red[3])
    set_px(img, 21, 8, red[2])
    set_px(img, 22, 8, red[3])
    set_px(img, 23, 8, red[2])
    fill_span(img, 9, 21, 22, red[0])

    # Upper projecting wide ribbon loop (x=23..30, y=1..6)
    fill_span(img, 1, 26, 29, red[0])
    fill_span(img, 2, 24, 25, red[0])
    fill_span(img, 2, 26, 28, red[5])
    set_px(img, 29, 2, red[4])
    set_px(img, 30, 2, red[0])

    set_px(img, 23, 3, red[0])
    fill_span(img, 3, 24, 25, red[5])
    fill_span(img, 3, 26, 28, red[4])
    set_px(img, 29, 3, red[3])
    set_px(img, 30, 3, red[0])

    set_px(img, 24, 4, red[4])
    set_px(img, 25, 4, red[1])
    fill_span(img, 4, 26, 27, red[0])
    set_px(img, 28, 4, red[1])
    set_px(img, 29, 4, red[3])
    set_px(img, 30, 4, red[0])

    set_px(img, 24, 5, red[3])
    fill_span(img, 5, 25, 27, red[3])
    set_px(img, 28, 5, red[2])
    set_px(img, 29, 5, red[0])
    fill_span(img, 6, 24, 28, red[0])

    # Knot divider at x=24, y=7 while x=25..30 stays transparent between the two loops
    set_px(img, 24, 7, red[0])

    # Lower projecting wide ribbon loop (x=23..30, y=8..13)
    fill_span(img, 8, 24, 28, red[0])
    set_px(img, 24, 9, red[4])
    fill_span(img, 9, 25, 27, red[4])
    set_px(img, 28, 9, red[3])
    set_px(img, 29, 9, red[0])

    set_px(img, 24, 10, red[3])
    set_px(img, 25, 10, red[1])
    fill_span(img, 10, 26, 27, red[0])
    set_px(img, 28, 10, red[1])
    set_px(img, 29, 10, red[3])
    set_px(img, 30, 10, red[0])

    set_px(img, 23, 11, red[0])
    fill_span(img, 11, 24, 27, red[3])
    fill_span(img, 11, 28, 29, red[2])
    set_px(img, 30, 11, red[0])

    fill_span(img, 12, 24, 25, red[0])
    fill_span(img, 12, 26, 28, red[2])
    set_px(img, 29, 12, red[1])
    set_px(img, 30, 12, red[0])
    fill_span(img, 13, 26, 29, red[0])

    return img


def draw_trough_handle(img: Image.Image, x0: int, x1: int, y0: int, side: str) -> None:
    """Draw a 4px-tall carved pale wooden trough handle with top plane and front depth."""
    ced = RAMPS["cedar"]
    crm = RAMPS["cream"]

    fill_span(img, y0, x0, x1, ced[0])
    fill_span(img, y0 + 3, x0, x1, ced[0])

    for x in range(x0, x1 + 1):
        is_tip = (x == x0 and side == "left") or (x == x1 and side == "right")
        if is_tip:
            set_px(img, x, y0 + 1, ced[0])
            set_px(img, x, y0 + 2, ced[0])
        else:
            top_col = crm[5] if (side == "left" and x <= x0 + 2) else ced[6]
            if side == "right" and x >= x1 - 2:
                top_col = ced[5]
            front_col = ced[4] if side == "left" else ced[3]
            set_px(img, x, y0 + 1, top_col)
            set_px(img, x, y0 + 2, front_col)


def draw_single_trough_bowl(img: Image.Image, x0: int, y0: int) -> None:
    """Draw a 13x12 pale wooden dough trough with hollow oval top and 3/4 curved front."""
    ced = RAMPS["cedar"]
    crm = RAMPS["cream"]

    # dy = 0: back rim outline
    fill_span(img, y0 + 0, x0 + 3, x0 + 9, ced[0])

    # dy = 1: pale back oval rim top
    fill_span(img, y0 + 1, x0 + 1, x0 + 2, ced[0])
    fill_span(img, y0 + 1, x0 + 3, x0 + 5, crm[5])
    fill_span(img, y0 + 1, x0 + 6, x0 + 8, ced[6])
    set_px(img, x0 + 9, y0 + 1, ced[5])
    fill_span(img, y0 + 1, x0 + 10, x0 + 11, ced[0])

    # dy = 2: upper hollow interior wall (shadowed under overhanging back rim)
    set_px(img, x0 + 0, y0 + 2, ced[0])
    fill_span(img, y0 + 2, x0 + 1, x0 + 2, ced[6])
    fill_span(img, y0 + 2, x0 + 3, x0 + 6, ced[1])
    fill_span(img, y0 + 2, x0 + 7, x0 + 9, ced[2])
    fill_span(img, y0 + 2, x0 + 10, x0 + 11, ced[5])
    set_px(img, x0 + 12, y0 + 2, ced[0])

    # dy = 3: wide middle hollow oval concavity (lit toward inner bottom-right)
    set_px(img, x0 + 0, y0 + 3, ced[0])
    set_px(img, x0 + 1, y0 + 3, ced[6])
    fill_span(img, y0 + 3, x0 + 2, x0 + 3, ced[1])
    fill_span(img, y0 + 3, x0 + 4, x0 + 6, ced[2])
    fill_span(img, y0 + 3, x0 + 7, x0 + 9, ced[3])
    set_px(img, x0 + 10, y0 + 3, ced[4])
    set_px(img, x0 + 11, y0 + 3, ced[5])
    set_px(img, x0 + 12, y0 + 3, ced[0])

    # dy = 4: lower hollow oval concavity
    set_px(img, x0 + 0, y0 + 4, ced[0])
    fill_span(img, y0 + 4, x0 + 1, x0 + 2, ced[6])
    fill_span(img, y0 + 4, x0 + 3, x0 + 4, ced[2])
    fill_span(img, y0 + 4, x0 + 5, x0 + 7, ced[3])
    fill_span(img, y0 + 4, x0 + 8, x0 + 9, ced[4])
    fill_span(img, y0 + 4, x0 + 10, x0 + 11, ced[4])
    set_px(img, x0 + 12, y0 + 4, ced[0])

    # dy = 5: bright pale front oval rim lip (completing the ~45% top plane)
    set_px(img, x0 + 0, y0 + 5, ced[0])
    fill_span(img, y0 + 5, x0 + 1, x0 + 2, ced[5])
    fill_span(img, y0 + 5, x0 + 3, x0 + 5, crm[5])
    fill_span(img, y0 + 5, x0 + 6, x0 + 8, ced[6])
    fill_span(img, y0 + 5, x0 + 9, x0 + 10, ced[5])
    set_px(img, x0 + 11, y0 + 5, ced[4])
    set_px(img, x0 + 12, y0 + 5, ced[0])

    # dy = 6..10: curved 3/4 wooden front exterior with grain and volume
    set_px(img, x0 + 0, y0 + 6, ced[0])
    fill_span(img, y0 + 6, x0 + 1, x0 + 5, ced[5])
    fill_span(img, y0 + 6, x0 + 6, x0 + 9, ced[4])
    fill_span(img, y0 + 6, x0 + 10, x0 + 11, ced[3])
    set_px(img, x0 + 12, y0 + 6, ced[0])

    set_px(img, x0 + 0, y0 + 7, ced[0])
    fill_span(img, y0 + 7, x0 + 1, x0 + 4, ced[5])
    fill_span(img, y0 + 7, x0 + 5, x0 + 7, ced[4])
    fill_span(img, y0 + 7, x0 + 8, x0 + 10, ced[3])
    set_px(img, x0 + 11, y0 + 7, ced[2])
    set_px(img, x0 + 12, y0 + 7, ced[0])

    set_px(img, x0 + 1, y0 + 8, ced[0])
    fill_span(img, y0 + 8, x0 + 2, x0 + 4, ced[4])
    fill_span(img, y0 + 8, x0 + 5, x0 + 6, ced[3])  # subtle grain streak
    fill_span(img, y0 + 8, x0 + 7, x0 + 8, ced[4])
    fill_span(img, y0 + 8, x0 + 9, x0 + 10, ced[2])
    set_px(img, x0 + 11, y0 + 8, ced[0])

    set_px(img, x0 + 1, y0 + 9, ced[0])
    fill_span(img, y0 + 9, x0 + 2, x0 + 4, ced[4])
    fill_span(img, y0 + 9, x0 + 5, x0 + 8, ced[3])
    fill_span(img, y0 + 9, x0 + 9, x0 + 10, ced[2])
    set_px(img, x0 + 11, y0 + 9, ced[0])

    set_px(img, x0 + 2, y0 + 10, ced[0])
    fill_span(img, y0 + 10, x0 + 3, x0 + 5, ced[3])
    fill_span(img, y0 + 10, x0 + 6, x0 + 8, ced[2])
    set_px(img, x0 + 9, y0 + 10, ced[1])
    set_px(img, x0 + 10, y0 + 10, ced[0])

    # dy = 11: bottom carved wood outline
    fill_span(img, y0 + 11, x0 + 3, x0 + 9, ced[0])


def draw_nested_mixing_troughs() -> Image.Image:
    """48x16: Three pale wooden dough troughs nested end to end with alternating long handles."""
    img = Image.new("RGBA", (48, 16), (0, 0, 0, 0))
    ink = RAMPS["ink"]
    ced = RAMPS["cedar"]

    # 1. Ground contact shadows under the three nested trough bases
    fill_span(img, 13, 8, 16, ink[0])
    set_px(img, 7, 13, ink[1])
    set_px(img, 17, 13, ink[1])

    fill_span(img, 14, 20, 28, ink[0])
    set_px(img, 19, 14, ink[1])
    set_px(img, 29, 14, ink[1])

    fill_span(img, 13, 32, 40, ink[0])
    set_px(img, 31, 13, ink[1])
    set_px(img, 41, 13, ink[1])

    # 2. Upper/rear alternating long handles (back track: y=2..5 / y=3..6)
    # Trough 1 long left handle sticking out left side (upper track)
    draw_trough_handle(img, 1, 7, 3, "left")
    # Trough 1 rear-right handle & Trough 3 rear-left handle tucking behind Trough 2
    draw_trough_handle(img, 18, 23, 2, "right")
    draw_trough_handle(img, 25, 30, 2, "left")

    # 3. Left and Right pale wooden dough troughs (y=1..12)
    draw_single_trough_bowl(img, 6, 1)
    draw_single_trough_bowl(img, 30, 1)

    # Trough 3 long right handle sticking out right side (alternating lower track y=7..10)
    draw_trough_handle(img, 41, 46, 7, "right")
    # Smooth join where Trough 3's right handle meets its right wooden wall
    set_px(img, 41, 8, ced[4])
    set_px(img, 41, 9, ced[3])
    # Smooth join where Trough 1's left handle meets its left wooden wall
    set_px(img, 6, 4, ced[6])
    set_px(img, 6, 5, ced[5])

    # 4. Center dough trough nested snugly end-to-end between Left & Right (y=2..13)
    draw_single_trough_bowl(img, 18, 2)

    # Subtle ambient contact shading on adjacent walls where Center nests against Left & Right
    for y in range(6, 11):
        set_px(img, 17, y, ced[2])
    set_px(img, 31, 12, ced[1])

    # 5. Center trough's alternating front-track long handles sticking out at either side (y=8..11)
    draw_trough_handle(img, 13, 18, 8, "left")
    set_px(img, 18, 9, ced[5])
    set_px(img, 18, 10, ced[4])
    # Cast shadow under center trough's left projecting handle onto Trough 1
    fill_span(img, 12, 14, 15, ced[0])

    draw_trough_handle(img, 30, 35, 8, "right")
    set_px(img, 30, 9, ced[4])
    set_px(img, 30, 10, ced[3])
    # Cast shadow under center trough's right projecting handle onto Trough 3
    fill_span(img, 12, 33, 35, ced[0])

    return img


def draw_fanned_broom_head(
    img: Image.Image,
    cx_bot: float,
    cy_bot: float,
    cx_top: float,
    cy_top: float,
    hw_bot: float,
    hw_top: float,
) -> None:
    """Rasterize one broad golden broom head standing bristles-up with 3/4 squared top and twine binding."""
    yel = RAMPS["yellow"]
    org = RAMPS["orange"]
    red = RAMPS["red"]
    crm = RAMPS["cream"]

    vx = cx_top - cx_bot
    vy = cy_top - cy_bot
    length = math.hypot(vx, vy)
    ux, uy = vx / length, vy / length
    # Perpendicular vector pointing generally rightward across the broom width
    px_v, py_v = -uy, ux
    if px_v < 0:
        px_v, py_v = -px_v, -py_v

    mask = {}
    for y in range(1, 23):
        for x in range(1, 31):
            dx = x - cx_bot
            dy = y - cy_bot
            t = (dx * ux + dy * uy) / length
            s = dx * px_v + dy * py_v
            if 0.0 <= t <= 1.0:
                hw = hw_bot + (hw_top - hw_bot) * (t ** 0.85)
                if abs(s) <= hw:
                    mask[(x, y)] = (t, s, hw)

    for (x, y), (t, s, hw) in mask.items():
        is_edge = any(
            (nx, ny) not in mask for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1))
        )
        is_binding = (0.14 <= t <= 0.21) or (0.25 <= t <= 0.32)

        if is_edge:
            set_px(img, x, y, red[0] if is_binding else yel[0])
            continue

        u = s / max(hw, 0.001)  # -1.0 (left edge) .. +1.0 (right edge)

        # 3/4 top cut-bristle plane at the squared end
        if t >= 0.84:
            if (x + y) % 2 == 0:
                col = yel[5] if u < 0.35 else yel[4]
            else:
                col = yel[4] if u < 0.35 else yel[3]
            set_px(img, x, y, col)
            continue

        # Bright crisp front ridge of the squared bristle top
        if 0.78 <= t < 0.84:
            col = yel[5] if u < 0.15 else (yel[4] if u < 0.6 else yel[3])
            set_px(img, x, y, col)
            continue

        # Stitched red twine binding bands near the lower shoulder
        if is_binding:
            stitch_dot = int(round((u + 1.0) * 3.0)) % 2 == 0 and (0.16 <= t <= 0.19 or 0.27 <= t <= 0.30)
            if stitch_dot and abs(u) < 0.7:
                col = crm[5] if u < 0.2 else crm[3]
            elif u < -0.25:
                col = red[4]
            elif u < 0.35:
                col = red[3]
            else:
                col = red[2]
            set_px(img, x, y, col)
            continue

        # Broad fanned golden bristle strands with top-left lighting
        strand_idx = int(math.floor((u + 1.0) * 5.0))
        groove = (strand_idx % 2 == 1) and (t < 0.74)

        if t < 0.14:
            # Lower neck tucked down into basket shadow
            col = yel[3] if u < -0.2 else (yel[2] if u < 0.35 else yel[1])
        else:
            if u < -0.35:
                col = yel[3] if groove else yel[5]
            elif u < 0.10:
                col = org[3] if groove else yel[4]
            elif u < 0.55:
                col = yel[2] if groove else yel[3]
            else:
                col = yel[1] if groove else yel[2]
        set_px(img, x, y, col)


def draw_market_broomhead_basket() -> Image.Image:
    """32x32: Three broad golden broom heads fanning bristles-up in a tightly woven low blue basket."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    ink = RAMPS["ink"]
    blu = RAMPS["blue"]
    yel = RAMPS["yellow"]

    # 1. Opaque ground contact shadow under the rounded basket base
    fill_span(img, 29, 7, 24, ink[0])
    set_px(img, 6, 29, ink[1])
    set_px(img, 25, 29, ink[1])
    fill_span(img, 30, 9, 22, ink[0])
    set_px(img, 8, 30, ink[1])
    set_px(img, 23, 30, ink[1])

    # 2. Back oval rim & dark hollow interior of the low blue basket (y=16..22, x=4..27)
    fill_span(img, 16, 7, 24, blu[0])
    fill_span(img, 17, 5, 6, blu[0])
    fill_span(img, 17, 7, 15, blu[4])
    fill_span(img, 17, 16, 24, blu[3])
    fill_span(img, 17, 25, 26, blu[0])

    for y in range(18, 22):
        set_px(img, 4, y, blu[0])
        set_px(img, 27, y, blu[0])
        fill_span(img, y, 5, 26, blu[0] if y >= 20 else blu[1])

    # 3. Three broad golden broom heads standing bristles-up, squared ends spreading like a fan
    # Left & Right outer fanned broom heads
    draw_fanned_broom_head(img, 10.6, 20.2, 6.2, 5.2, 2.7, 4.9)
    draw_fanned_broom_head(img, 20.4, 20.2, 24.8, 5.2, 2.7, 4.9)

    # Center upright broad broom head overlapping slightly in front
    draw_fanned_broom_head(img, 15.5, 20.5, 15.5, 2.0, 3.3, 5.6)

    # Crisp cast shadow from Center broom onto Right broom's inner edge
    for y in range(6, 17):
        if img.getpixel((21, y))[3] == 255 and img.getpixel((21, y)) != yel[0]:
            set_px(img, 21, y, yel[1])

    # 4. Front 3/4 rolled braided rim of the low blue basket (wrapping over broom bases)
    # Left and right curved rim cheeks (y=18..20)
    set_px(img, 4, 18, blu[0])
    set_px(img, 5, 18, blu[5])
    set_px(img, 6, 18, blu[4])
    set_px(img, 25, 18, blu[2])
    set_px(img, 26, 18, blu[3])
    set_px(img, 27, 18, blu[0])

    set_px(img, 4, 19, blu[0])
    set_px(img, 5, 19, blu[5])
    set_px(img, 6, 19, blu[5])
    set_px(img, 7, 19, blu[4])
    set_px(img, 24, 19, blu[2])
    set_px(img, 25, 19, blu[3])
    set_px(img, 26, 19, blu[2])
    set_px(img, 27, 19, blu[0])

    # Inner dark outline along top of front rolled rim (y=19..20)
    fill_span(img, 19, 8, 23, blu[0])

    # Thick rolled front rim (y=20..21) with diagonal rope-braid notches and top-left highlight
    set_px(img, 4, 20, blu[0])
    for x in range(5, 27):
        twist_notch = (x % 3 == 0)
        if x < 13:
            col = blu[4] if twist_notch else blu[5]
        elif x < 20:
            col = blu[3] if twist_notch else blu[4]
        else:
            col = blu[2] if twist_notch else blu[3]
        set_px(img, x, 20, col)
    set_px(img, 27, 20, blu[0])

    set_px(img, 4, 21, blu[0])
    for x in range(5, 27):
        twist_notch = ((x + 1) % 3 == 0)
        if x < 12:
            col = blu[3] if twist_notch else blu[4]
        elif x < 19:
            col = blu[2] if twist_notch else blu[3]
        else:
            col = blu[1] if twist_notch else blu[2]
        set_px(img, x, 21, col)
    set_px(img, 27, 21, blu[0])

    # Under-rim shadow crease (y=22) separating rim from tightly woven front
    set_px(img, 5, 22, blu[0])
    fill_span(img, 22, 6, 19, blu[1])
    fill_span(img, 22, 20, 25, blu[0])
    set_px(img, 26, 22, blu[0])

    # 5. Tightly woven front of the low blue basket (y=23..29)
    row_spans = [
        (23, 5, 26),
        (24, 5, 26),
        (25, 5, 26),
        (26, 6, 25),
        (27, 6, 25),
    ]
    for row_idx, (y, xl, xr) in enumerate(row_spans):
        set_px(img, xl, y, blu[0])
        set_px(img, xr, y, blu[0])
        phase = (row_idx % 2) * 2
        for x in range(xl + 1, xr):
            cell = (x + phase) % 4
            # cell 0: bright left of wicker strand, cell 1: mid of strand, cell 2: shaded end, cell 3: vertical stake gap
            if x < 12:
                shades = (blu[5], blu[4], blu[3], blu[2])
            elif x < 19:
                shades = (blu[4], blu[3], blu[2], blu[1])
            else:
                shades = (blu[3], blu[2], blu[1], blu[1])
            col = shades[cell]
            if y == 27 and col == blu[5]:
                col = blu[4]
            set_px(img, x, y, col)

    # Bottom braided foot ring (y=28) & crisp dark blue outline (y=29)
    set_px(img, 7, 28, blu[0])
    for x in range(8, 24):
        if x < 13:
            col = blu[3] if (x % 2 == 0) else blu[2]
        elif x < 19:
            col = blu[2] if (x % 2 == 0) else blu[1]
        else:
            col = blu[1]
        set_px(img, x, 28, col)
    set_px(img, 24, 28, blu[0])
    fill_span(img, 29, 8, 23, blu[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-ribboned-ring-loaf", (32, 16), draw_ribboned_ring_loaf()),
        ("fa-nested-mixing-troughs", (48, 16), draw_nested_mixing_troughs()),
        ("fa-market-broomhead-basket", (32, 32), draw_market_broomhead_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()