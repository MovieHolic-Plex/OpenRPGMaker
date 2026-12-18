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
ALLOWED_RGB = {
    (c[0], c[1], c[2])
    for cols in PAL.values()
    for c in cols
}


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), color)


def hspan(img: Image.Image, x0: int, x1: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: invalid alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGB:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_date_syrup_dispenser() -> Image.Image:
    """32x32: A date-shaped copper syrup barrel lies sideways in two turquoise forks,
    with a thick pouring spout turned down over a shallow drip dish."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    copper = PAL["orange"]
    teal = PAL["teal"]
    cream = PAL["cream"]
    syrup = PAL["darkwood"]
    brick = PAL["brick"]
    cha = PAL["cha"]
    shadow = PAL["asphalt"]

    # 1. Soft opaque contact shadow on ground under fork feet, stretcher, and drip dish
    hspan(img, 4, 11, 27, shadow[1])
    hspan(img, 5, 10, 28, shadow[0])
    px(img, 4, 28, shadow[1])
    px(img, 11, 28, shadow[1])

    hspan(img, 20, 27, 27, shadow[1])
    hspan(img, 21, 26, 28, shadow[0])
    px(img, 20, 28, shadow[1])
    px(img, 27, 28, shadow[1])

    hspan(img, 10, 21, 25, shadow[1])
    hspan(img, 10, 21, 26, shadow[0])

    hspan(img, 10, 21, 29, shadow[0])
    px(img, 9, 29, shadow[1])
    px(img, 22, 29, shadow[1])
    hspan(img, 12, 19, 30, shadow[0])
    px(img, 11, 30, shadow[1])
    px(img, 20, 30, shadow[1])

    # 2. Rear turquoise crossbar & rear fork prongs (behind copper barrel)
    draw.rectangle([9, 22, 22, 24], fill=teal[0])
    for x in range(10, 22):
        shade = teal[3] if x < 13 else (teal[1] if x <= 18 else teal[2])
        px(img, x, 23, shade)

    # Left rear prong tip rising behind top-left of barrel
    hspan(img, 7, 8, 3, teal[0])
    for y in range(4, 8):
        px(img, 6, y, teal[0])
        px(img, 7, y, teal[3] if y == 4 else teal[2])
        px(img, 8, y, teal[2] if y == 4 else teal[1])
        px(img, 9, y, teal[0])

    # Right rear prong tip rising behind top-right of barrel
    hspan(img, 23, 24, 3, teal[0])
    for y in range(4, 8):
        px(img, 22, y, teal[0])
        px(img, 23, y, teal[2])
        px(img, 24, y, teal[1])
        px(img, 25, y, teal[0])

    # 3. Date-shaped copper syrup barrel lying sideways
    barrel_spans = {
        5: (11, 20),
        6: (7, 24),
        7: (5, 26),
        8: (4, 27),
        9: (3, 28),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (3, 28),
        14: (4, 27),
        15: (5, 26),
        16: (7, 24),
        17: (9, 22),
        18: (11, 20),
    }

    barrel_pixels = set()
    for y, (x0, x1) in barrel_spans.items():
        for x in range(x0, x1 + 1):
            barrel_pixels.add((x, y))

    for (x, y) in sorted(barrel_pixels):
        is_edge = any(
            (x + dx, y + dy) not in barrel_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_edge:
            px(img, x, y, copper[0])
            continue

        nx = (x - 15.5) / 13.5
        # Base 3/4 cylindrical + ovoid lighting (top-left lit, bottom-right shaded)
        if y <= 7:
            idx = 5 if x <= 14 else (4 if x <= 20 else 3)
        elif y <= 9:
            idx = 5 if (x <= 11 and y == 8) else (4 if x <= 19 else 3)
        elif y <= 11:
            idx = 4 if x <= 9 else (3 if x <= 22 else 2)
        elif y <= 13:
            idx = 3 if x <= 14 else (2 if x <= 23 else 1)
        elif y <= 15:
            idx = 2 if x <= 16 else 1
        else:
            # Subtle warm reflected light along lower belly above dark outline
            idx = 2 if (y == 16 and 10 <= x <= 18) else 1

        # Longitudinal date-fruit ribs / hammered copper flutes tapering to both ends
        upper_rib = round(7.8 + 2.8 * (nx * nx))
        mid_rib = 11
        lower_rib = round(14.6 - 2.8 * (nx * nx))

        if y == upper_rib and 5 <= x <= 26:
            idx = max(1, idx - 1)
        elif y == upper_rib + 1 and 6 <= x <= 22:
            idx = min(5, idx + 1)
        elif y == mid_rib and 4 <= x <= 27:
            idx = min(5, idx + 1) if x <= 16 else max(1, idx - 1)
        elif y == lower_rib and 5 <= x <= 26:
            idx = max(1, idx - 1)

        px(img, x, y, copper[idx])

    # Sculpted bronze date-calyx / stem cap at left tip of the date barrel
    px(img, 1, 10, cha[0])
    px(img, 1, 11, cha[0])
    px(img, 1, 12, cha[0])
    px(img, 2, 10, cha[6])
    px(img, 2, 11, cha[4])
    px(img, 2, 12, cha[2])
    px(img, 3, 11, copper[0])

    # Small oval copper filler bung on the top plane (reinforces 3/4 top surface)
    hspan(img, 15, 16, 4, copper[0])
    px(img, 14, 5, copper[0])
    px(img, 15, 5, copper[5])
    px(img, 16, 5, copper[4])
    px(img, 17, 5, copper[0])
    px(img, 14, 6, copper[1])
    px(img, 15, 6, copper[3])
    px(img, 16, 6, copper[2])
    px(img, 17, 6, copper[0])

    # 4. Front prongs, posts, and splayed feet of the two turquoise forks
    # Left fork (x=4..10)
    hspan(img, 7, 8, 10, teal[0])
    for y in range(11, 25):
        px(img, 6, y, teal[0])
        px(img, 7, y, teal[5] if y <= 12 else (teal[4] if y <= 17 else teal[3]))
        px(img, 8, y, teal[3] if y <= 13 else teal[2])
        px(img, 9, y, teal[0])
    # Inner fork saddle curve cradling under barrel
    px(img, 9, 16, teal[2])
    px(img, 10, 16, teal[0])
    px(img, 9, 17, teal[1])
    px(img, 10, 17, teal[0])
    # Left fork splayed foot
    px(img, 5, 25, teal[0])
    px(img, 6, 25, teal[4])
    px(img, 7, 25, teal[3])
    px(img, 8, 25, teal[2])
    px(img, 9, 25, teal[0])
    px(img, 4, 26, teal[0])
    px(img, 5, 26, teal[4])
    px(img, 6, 26, teal[3])
    px(img, 7, 26, teal[2])
    px(img, 8, 26, teal[1])
    px(img, 9, 26, teal[1])
    px(img, 10, 26, teal[0])
    hspan(img, 4, 10, 27, teal[0])

    # Right fork (x=21..27)
    hspan(img, 23, 24, 10, teal[0])
    for y in range(11, 25):
        px(img, 22, y, teal[0])
        px(img, 23, y, teal[4] if y <= 12 else teal[3])
        px(img, 24, y, teal[2] if y <= 13 else teal[1])
        px(img, 25, y, teal[0])
    # Inner fork saddle curve
    px(img, 21, 16, teal[0])
    px(img, 22, 16, teal[2])
    px(img, 21, 17, teal[0])
    px(img, 22, 17, teal[1])
    # Right fork splayed foot
    px(img, 22, 25, teal[0])
    px(img, 23, 25, teal[3])
    px(img, 24, 25, teal[2])
    px(img, 25, 25, teal[1])
    px(img, 26, 25, teal[0])
    px(img, 21, 26, teal[0])
    px(img, 22, 26, teal[3])
    px(img, 23, 26, teal[2])
    px(img, 24, 26, teal[2])
    px(img, 25, 26, teal[1])
    px(img, 26, 26, teal[1])
    px(img, 27, 26, teal[0])
    hspan(img, 21, 27, 27, teal[0])

    # 5. Shallow glazed ceramic drip dish on floor beneath spout (x=10..21, y=24..29)
    hspan(img, 12, 19, 24, cream[0])
    hspan(img, 13, 18, 24, cream[3])
    px(img, 12, 24, cream[0])
    px(img, 19, 24, cream[0])

    # Row 25: upper rim + glossy dark date syrup puddle
    px(img, 10, 25, cream[0])
    px(img, 11, 25, cream[5])
    px(img, 12, 25, cream[3])
    px(img, 13, 25, cream[6])  # liquid specular glint
    px(img, 14, 25, syrup[3])
    px(img, 15, 25, syrup[2])
    px(img, 16, 25, syrup[1])
    px(img, 17, 25, syrup[2])
    px(img, 18, 25, syrup[1])
    px(img, 19, 25, cream[2])
    px(img, 20, 25, cream[3])
    px(img, 21, 25, cream[0])

    # Row 26: widest syrup pool inside shallow dish
    px(img, 10, 26, cream[0])
    px(img, 11, 26, cream[6])
    px(img, 12, 26, syrup[3])
    px(img, 13, 26, syrup[4])
    px(img, 14, 26, syrup[2])
    px(img, 15, 26, brick[3])  # warm date-syrup amber reflection under drip
    px(img, 16, 26, syrup[2])
    px(img, 17, 26, syrup[1])
    px(img, 18, 26, syrup[1])
    px(img, 19, 26, syrup[0])
    px(img, 20, 26, cream[3])
    px(img, 21, 26, cream[0])

    # Row 27: front top-plane lip of shallow dish
    px(img, 10, 27, cream[0])
    px(img, 11, 27, cream[4])
    px(img, 12, 27, cream[5])
    hspan(img, 13, 16, 27, cream[6])
    hspan(img, 17, 18, 27, cream[4])
    px(img, 19, 27, cream[3])
    px(img, 20, 27, cream[2])
    px(img, 21, 27, cream[0])

    # Row 28-29: shallow curved front exterior base of dish
    px(img, 11, 28, cream[0])
    px(img, 12, 28, cream[3])
    hspan(img, 13, 15, 28, cream[4])
    hspan(img, 16, 18, 28, cream[2])
    px(img, 19, 28, cream[1])
    px(img, 20, 28, cream[0])
    hspan(img, 12, 19, 29, cream[0])

    # 6. Thick copper pouring spout turned down from front center of barrel
    # Small turquoise T-valve tap atop the spout collar
    px(img, 14, 11, teal[0])
    px(img, 15, 11, teal[5])
    px(img, 16, 11, teal[3])
    px(img, 17, 11, teal[0])
    px(img, 15, 12, teal[3])
    px(img, 16, 12, teal[0])

    # Thick mounting boss & curved elbow (y=13..16)
    hspan(img, 14, 17, 13, copper[0])
    for y in (14, 15, 16):
        px(img, 13, y, copper[0])
        px(img, 14, y, copper[5] if y <= 15 else copper[4])
        px(img, 15, y, copper[4] if y == 14 else copper[3])
        px(img, 16, y, copper[3] if y == 14 else copper[2])
        px(img, 17, y, copper[2] if y == 14 else copper[1])
        px(img, 18, y, copper[0])

    # Thick vertical downward neck (y=17..20)
    for y in range(17, 21):
        px(img, 13, y, copper[0])
        px(img, 14, y, copper[5] if y <= 18 else copper[4])
        px(img, 15, y, copper[3])
        px(img, 16, y, copper[2])
        px(img, 17, y, copper[1])
        px(img, 18, y, copper[0])

    # Flared downward nozzle lip (y=21..22)
    px(img, 13, 21, copper[0])
    px(img, 14, 21, copper[5])
    px(img, 15, 21, copper[4])
    px(img, 16, 21, copper[2])
    px(img, 17, 21, copper[1])
    px(img, 18, 21, copper[0])
    hspan(img, 14, 17, 22, copper[0])

    # Thick date-syrup droplet dripping into dish (y=23..24)
    px(img, 15, 23, syrup[3])
    px(img, 16, 23, syrup[0])
    px(img, 15, 24, brick[4])
    px(img, 16, 24, syrup[1])

    return img


def draw_desert_citrus_squeezer_seat() -> Image.Image:
    """32x16: A half-lemon footrest sits cut-side up on three squat cedar feet,
    with plump yellow cushion segments and a thick white band above the curved rind."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))

    lemon = PAL["yellow"]
    orange = PAL["orange"]
    white = PAL["white"]
    cedar = PAL["cedar"]
    shadow = PAL["asphalt"]

    # 1. Ground contact shadow under three feet and bowl belly
    hspan(img, 9, 22, 13, shadow[0])
    hspan(img, 4, 27, 14, shadow[1])
    hspan(img, 6, 25, 14, shadow[0])
    hspan(img, 13, 18, 15, shadow[0])
    px(img, 12, 15, shadow[1])
    px(img, 19, 15, shadow[1])

    # 2. Left and right squat cedar feet (x=4..8 and x=23..27, y=10..14)
    for y in range(10, 14):
        px(img, 4, y, cedar[0])
        px(img, 5, y, cedar[5] if y == 12 else cedar[4])
        px(img, 6, y, cedar[3])
        px(img, 7, y, cedar[2])
        px(img, 8, y, cedar[0])

        px(img, 23, y, cedar[0])
        px(img, 24, y, cedar[4] if y == 12 else cedar[3])
        px(img, 25, y, cedar[2])
        px(img, 26, y, cedar[1])
        px(img, 27, y, cedar[0])
    hspan(img, 5, 7, 14, cedar[0])
    hspan(img, 24, 26, 14, cedar[0])

    # 3. Curved yellow half-lemon rind bowl (front/lower volume, y=3..12)
    bowl_spans = {
        3: (3, 28),
        4: (3, 28),
        5: (3, 28),
        6: (3, 28),
        7: (3, 28),
        8: (3, 28),
        9: (4, 27),
        10: (5, 26),
        11: (7, 24),
        12: (10, 21),
    }
    bowl_pixels = {
        (x, y)
        for y, (x0, x1) in bowl_spans.items()
        for x in range(x0, x1 + 1)
    }

    for (x, y) in sorted(bowl_pixels):
        is_edge = any(
            (x + dx, y + dy) not in bowl_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, 1))
        )
        if is_edge and y >= 4:
            px(img, x, y, lemon[0])
            continue

        # Light from top-left across curved citrus rind + dimpled peel pores
        if x <= 10:
            idx = 4
            if (x + y) % 4 == 0 and y <= 10:
                idx = 5
            elif (x * 3 + y) % 5 == 0:
                idx = 3
        elif x <= 19:
            idx = 3 if y <= 9 else 2
            if (x + y) % 4 == 1 and y == 9:
                idx = 4
            elif (x * 2 + y) % 5 == 0 and y >= 10:
                idx = 1
        else:
            idx = 2 if (x <= 24 and y <= 9) else 1
            if (x + y) % 4 == 0 and x <= 24 and y <= 9:
                idx = 3

        px(img, x, y, lemon[idx])

    # 4. Center-front squat cedar foot (closest in 3/4 view: x=13..18, y=12..15)
    hspan(img, 13, 18, 12, cedar[0])
    for y in (13, 14):
        px(img, 13, y, cedar[0])
        px(img, 14, y, cedar[5] if y == 13 else cedar[4])
        px(img, 15, y, cedar[4] if y == 13 else cedar[3])
        px(img, 16, y, cedar[3] if y == 13 else cedar[2])
        px(img, 17, y, cedar[1])
        px(img, 18, y, cedar[0])
    hspan(img, 14, 17, 15, cedar[0])

    # 5. Cut-side up top plane (y=0..8): outer yellow peel rim + thick white pith band
    top_spans = {
        0: (9, 22),
        1: (6, 25),
        2: (4, 27),
        3: (3, 28),
        4: (3, 28),
        5: (3, 28),
        6: (4, 27),
        7: (5, 26),
        8: (8, 23),
    }

    # Outer peel rim along top/sides of cut face
    hspan(img, 9, 22, 0, lemon[0])
    for x in range(6, 10):
        px(img, x, 1, lemon[0] if x <= 7 else lemon[4])
    for x in range(22, 26):
        px(img, x, 1, lemon[0] if x >= 24 else lemon[3])

    px(img, 4, 2, lemon[0])
    px(img, 5, 2, lemon[5])
    px(img, 26, 2, lemon[3])
    px(img, 27, 2, lemon[0])

    for y in (3, 4, 5):
        px(img, 3, y, lemon[0])
        px(img, 4, y, lemon[5] if y <= 4 else lemon[4])
        px(img, 27, y, lemon[3] if y == 3 else lemon[2])
        px(img, 28, y, lemon[0])

    px(img, 4, 6, lemon[4])
    px(img, 27, 6, lemon[1])

    # Thick white pith band completely ringing the cut face & 2px thick above front curved rind
    pith_spans = {
        1: (10, 21),
        2: (6, 25),
        3: (5, 26),
        4: (5, 26),
        5: (5, 26),
        6: (5, 26),
        7: (5, 26),
        8: (8, 23),
    }
    for y, (x0, x1) in pith_spans.items():
        for x in range(x0, x1 + 1):
            if x <= 14:
                c = white[6] if y <= 7 else white[5]
            elif x <= 20:
                c = white[5] if y <= 7 else white[4]
            else:
                c = white[4] if y <= 7 else white[3]
            px(img, x, y, c)

    # 6. Plump yellow radial cushion segments inside the white pith ring (x=7..24, y=2..6)
    seg_spans = {
        2: (9, 22),
        3: (7, 24),
        4: (7, 24),
        5: (7, 24),
        6: (9, 22),
    }

    # Radial white membrane spokes dividing the cut face into 6 plump cushion wedges
    spokes = {
        # Horizontal left & right spokes + central white pith core
        (7, 4), (8, 4), (9, 4), (10, 4), (11, 4), (12, 4), (13, 4), (14, 4),
        (15, 4), (16, 4),
        (17, 4), (18, 4), (19, 4), (20, 4), (21, 4), (22, 4), (23, 4), (24, 4),
        # Upper-left & upper-right diagonal spokes
        (14, 3), (12, 2), (13, 2),
        (17, 3), (18, 2), (19, 2),
        # Lower-left & lower-right diagonal spokes
        (14, 5), (12, 6), (13, 6),
        (17, 5), (18, 6), (19, 6),
    }

    for y, (x0, x1) in seg_spans.items():
        for x in range(x0, x1 + 1):
            if (x, y) in spokes:
                if (x, y) in ((15, 4), (16, 4)):
                    px(img, x, y, white[6])
                else:
                    px(img, x, y, white[5] if x <= 16 else white[4])
            else:
                px(img, x, y, lemon[4])

    # Hand-sculpt each of the 6 plump citrus cushion wedges (highlight top-left, tuck bottom-right)
    # Wedge 1: Top-Left (x=7..13, y=2..3)
    for (x, y) in ((9, 2), (10, 2), (7, 3), (8, 3), (9, 3)):
        px(img, x, y, lemon[5])
    px(img, 11, 2, lemon[3])
    px(img, 12, 3, lemon[3])
    px(img, 13, 3, orange[3])

    # Wedge 2: Top-Center (x=14..17, y=2..3)
    px(img, 14, 2, lemon[5])
    px(img, 15, 2, lemon[5])
    px(img, 16, 2, lemon[4])
    px(img, 17, 2, lemon[3])
    px(img, 15, 3, lemon[4])
    px(img, 16, 3, orange[3])

    # Wedge 3: Top-Right (x=18..24, y=2..3)
    px(img, 20, 2, lemon[5])
    px(img, 18, 3, lemon[5])
    px(img, 19, 3, lemon[4])
    px(img, 21, 2, lemon[3])
    px(img, 22, 2, lemon[2])
    px(img, 22, 3, lemon[3])
    px(img, 23, 3, lemon[2])
    px(img, 24, 3, lemon[2])

    # Wedge 4: Bottom-Left (x=7..13, y=5..6)
    for (x, y) in ((7, 5), (8, 5), (9, 5), (9, 6)):
        px(img, x, y, lemon[5])
    px(img, 12, 5, lemon[3])
    px(img, 13, 5, orange[3])
    px(img, 11, 6, lemon[3])

    # Wedge 5: Bottom-Center (x=14..17, y=5..6)
    px(img, 15, 5, lemon[5])
    px(img, 14, 6, lemon[5])
    px(img, 16, 5, lemon[4])
    px(img, 15, 6, lemon[4])
    px(img, 16, 6, lemon[3])
    px(img, 17, 6, orange[3])

    # Wedge 6: Bottom-Right (x=18..24, y=5..6)
    px(img, 18, 5, lemon[5])
    px(img, 19, 5, lemon[4])
    px(img, 20, 5, lemon[4])
    px(img, 20, 6, lemon[3])
    px(img, 21, 5, lemon[3])
    px(img, 22, 5, lemon[2])
    px(img, 23, 5, lemon[2])
    px(img, 24, 5, lemon[1])
    px(img, 21, 6, lemon[3])
    px(img, 22, 6, lemon[2])

    return img


def draw_oasis_grain_winnowing_fan() -> Image.Image:
    """32x16: A broad palm-fiber winnowing basket lies tilted on the sand,
    with high curled sides narrowing to a flat pouring lip under a mound of millet."""
    img = Image.new("RGBA", (32, 16), (0, 0, 0, 0))
    rng = random.Random(2026)

    straw = PAL["straw"]
    cedar = PAL["cedar"]
    millet = PAL["yellow"]
    orange = PAL["orange"]
    cream = PAL["cream"]
    soil = PAL["soil"]
    earth = PAL["earth"]

    # 1. Desert sand cushion & deep contact shadow under the tilted basket (y=11..15)
    # Raised left back casts a deeper shadow wedge onto the sand
    hspan(img, 3, 12, 12, earth[3])
    hspan(img, 4, 15, 13, soil[0])
    px(img, 3, 13, earth[4])
    hspan(img, 16, 28, 13, soil[1])
    px(img, 29, 13, earth[4])
    px(img, 30, 13, earth[3])

    hspan(img, 4, 29, 14, soil[1])
    hspan(img, 6, 25, 14, soil[0])
    px(img, 3, 14, earth[3])
    px(img, 28, 14, earth[3])
    px(img, 29, 14, earth[4])
    px(img, 30, 14, earth[2])

    hspan(img, 7, 27, 15, earth[2])
    hspan(img, 10, 23, 15, earth[1])

    # Small sand bank & stray spilled millet grains in front of the tilted pouring lip
    px(img, 28, 11, earth[4])
    px(img, 29, 11, millet[5])
    px(img, 28, 12, earth[5])
    px(img, 29, 12, earth[3])
    px(img, 30, 12, millet[4])

    # 2. Broad palm-fiber basket body & flat pouring lip (tilted up at left, narrowing right)
    # Far top edge and near bottom edge converge from 14px broad on left to 6px flat lip on right
    top_edge = {
        2: 5, 3: 3, 4: 2, 5: 1, 6: 1, 7: 0, 8: 0, 9: 0, 10: 0, 11: 0,
        12: 0, 13: 1, 14: 1, 15: 1, 16: 2, 17: 2, 18: 3, 19: 3, 20: 4,
        21: 5, 22: 6, 23: 6, 24: 7, 25: 7, 26: 7, 27: 8, 28: 8, 29: 9,
    }
    bot_edge = {
        2: 9, 3: 11, 4: 12, 5: 13, 6: 13, 7: 14, 8: 14, 9: 14, 10: 14, 11: 14,
        12: 14, 13: 14, 14: 14, 15: 14, 16: 13, 17: 13, 18: 13, 19: 13, 20: 13,
        21: 13, 22: 13, 23: 13, 24: 13, 25: 13, 26: 12, 27: 12, 28: 12, 29: 11,
    }

    basket_pixels = {
        (x, y)
        for x in range(2, 30)
        for y in range(top_edge[x], bot_edge[x] + 1)
    }

    # Fill interior palm-fiber herringbone weave & flat pouring lip (x=21..29)
    for (x, y) in sorted(basket_pixels):
        is_outline = any(
            (x + dx, y + dy) not in basket_pixels
            for dx, dy in ((-1, 0), (1, 0), (0, -1), (0, 1))
        )
        if is_outline:
            px(img, x, y, straw[0])
            continue

        # Herringbone palm-frond twill weave texture
        weave = (x + 2 * y) % 4
        if x >= 22:
            # Flat open pouring lip resting low on the sand
            idx = 4 if weave in (0, 1) else 3
            if y == bot_edge[x] - 1:
                idx = 2
        elif x <= 6:
            # Deep curved back hood tilted up
            idx = 2 if weave < 2 else 3
        else:
            idx = 3 if weave in (0, 1) else (4 if weave == 2 else 2)
        px(img, x, y, straw[idx])

    # 3. Far high curled side wall & rolled inward-curling rim (x=4..22)
    for x in range(4, 23):
        ty = top_edge[x]
        px(img, x, ty, straw[0])
        # Coiled palm-fiber top rim with periodic cedar cord lashings
        if x % 3 == 1 and x <= 20:
            px(img, x, ty + 1, cedar[3])
        else:
            px(img, x, ty + 1, straw[5] if x <= 15 else straw[4])

        # Overhang shadow directly beneath the inward-curled far rim (x=5..20)
        if x <= 20 and ty + 2 < bot_edge[x]:
            px(img, x, ty + 2, straw[1])
        if x <= 17 and ty + 3 < bot_edge[x]:
            px(img, x, ty + 3, straw[2] if (x + ty) % 2 == 0 else straw[3])

    # Left rounded high tilted back rim highlight (x=2..4)
    px(img, 3, 4, straw[4])
    px(img, 3, 5, straw[5])
    px(img, 3, 6, cedar[3])
    px(img, 3, 7, straw[4])
    px(img, 3, 8, straw[3])
    px(img, 4, 3, straw[5])
    px(img, 4, 4, straw[4])

    # 4. Plump golden mound of millet nestled in the cradle and over the flat pouring lip
    # Notice the flat pouring lip (x=24..29, y=7..12) extends clearly out from UNDER this mound
    millet_spans = {
        4: (14, 19),
        5: (12, 21),
        6: (10, 23),
        7: (9, 24),
        8: (9, 25),
        9: (10, 25),
        10: (11, 24),
        11: (13, 22),
    }
    millet_pixels = {
        (x, y)
        for y, (x0, x1) in millet_spans.items()
        for x in range(x0, x1 + 1)
    }

    for (x, y) in sorted(millet_pixels):
        # Granular golden millet shading (lit from top-left, amber shadow at bottom-right base)
        light_score = (19 - x) * 0.45 + (8.5 - y) * 1.15
        speck = rng.randint(-1, 1)
        if y == 4 or (y == 5 and x <= 18):
            c = cream[6] if (x % 3 == 0) else millet[5]
        elif light_score + speck * 0.6 > 3.0:
            c = millet[5] if (x + y) % 2 == 0 else millet[4]
        elif light_score + speck * 0.5 > 0.6:
            c = millet[4] if (x * 3 + y) % 3 != 0 else orange[4]
        elif light_score > -1.8:
            c = millet[3] if (x + y) % 2 == 0 else millet[2]
        else:
            c = millet[2] if (x + y) % 2 == 0 else millet[1]
        px(img, x, y, c)

    # Crisp contact shadow cast by the millet mound onto the flat pouring lip right beneath it
    for (sx, sy) in ((25, 8), (26, 9), (25, 10), (24, 11), (23, 11)):
        if (sx, sy) in basket_pixels:
            px(img, sx, sy, straw[1])

    # Individual golden millet grains trickling across the flat pouring lip
    px(img, 26, 8, millet[5])
    px(img, 27, 9, millet[4])
    px(img, 26, 10, millet[3])
    px(img, 28, 10, millet[4])

    # 5. Near high curled side wall in foreground (3/4 front face + inward-curling top rim)
    # High on the broad left (4-5px tall), narrowing and tapering smoothly down into the flat lip at x=23
    near_rim_y = {
        3: 8, 4: 8, 5: 9, 6: 9, 7: 9, 8: 9, 9: 9, 10: 9, 11: 9, 12: 9,
        13: 10, 14: 10, 15: 10, 16: 10, 17: 10, 18: 11, 19: 11, 20: 11,
        21: 12, 22: 12,
    }
    for x, ry in near_rim_y.items():
        by = bot_edge[x]
        # Inner dark edge separating curled foreground rim from millet/interior behind it
        if x >= 6:
            px(img, x, ry - 1, straw[1] if x <= 18 else straw[2])

        # Bright rolled top rim of near curled side with coiled cedar lashings
        if x % 3 == 0 and x <= 18:
            px(img, x, ry, cedar[3])
        else:
            px(img, x, ry, straw[5] if x <= 14 else straw[4])

        # Exterior 3/4 front face of the near curled wall (shaded palm-fiber coils)
        for y in range(ry + 1, by):
            if y == ry + 1:
                c = straw[3] if (x + y) % 2 == 0 else straw[2]
            else:
                c = straw[1] if (x + y) % 3 != 0 else cedar[1]
            px(img, x, y, c)

        # Darkest straw ramp outline along bottom of basket wall
        px(img, x, by, straw[0])

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-date-syrup-dispenser", (32, 32), draw_date_syrup_dispenser()),
        ("fa-desert-citrus-squeezer-seat", (32, 16), draw_desert_citrus_squeezer_seat()),
        ("fa-oasis-grain-winnowing-fan", (32, 16), draw_oasis_grain_winnowing_fan()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()