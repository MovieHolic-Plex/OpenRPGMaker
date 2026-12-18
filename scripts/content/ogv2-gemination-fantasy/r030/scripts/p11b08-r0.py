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


def hex_to_rgba(h: str) -> tuple[int, int, int, int]:
    r, g, b = hex_to_rgb(h)
    return (r, g, b, 255)


ALLOWED_RGBS = {hex_to_rgb(c) for ramp in PALETTE.values() for c in ramp}


def px(img: Image.Image, x: int, y: int, color_hex: str) -> None:
    if 0 <= x < img.width and 0 <= y < img.height:
        img.putpixel((x, y), hex_to_rgba(color_hex))


def hspan(img: Image.Image, x0: int, x1: int, y: int, color_hex: str) -> None:
    for x in range(x0, x1 + 1):
        px(img, x, y, color_hex)


def build_oval_set(y_start: int, half_widths: list[int]) -> set[tuple[int, int]]:
    pts: set[tuple[int, int]] = set()
    for i, hw in enumerate(half_widths):
        y = y_start + i
        for x in range(16 - hw, 15 + hw + 1):
            pts.add((x, y))
    return pts


def is_perimeter(pt: tuple[int, int], region: set[tuple[int, int]]) -> bool:
    x, y = pt
    return (
        (x - 1, y) not in region
        or (x + 1, y) not in region
        or (x, y - 1) not in region
        or (x, y + 1) not in region
    )


def draw_tavern_tilt_top_table() -> Image.Image:
    random.seed(101)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    yellow = PALETTE["yellow"]
    asphalt = PALETTE["asphalt"]

    # 1. Ground contact shadow under tripod feet (opaque dark ramp shades)
    hspan(img, 5, 10, 27, asphalt[1])
    hspan(img, 4, 11, 28, asphalt[1])
    hspan(img, 5, 9, 28, asphalt[0])
    hspan(img, 21, 26, 27, asphalt[1])
    hspan(img, 20, 27, 28, asphalt[1])
    hspan(img, 22, 26, 28, asphalt[0])

    hspan(img, 11, 20, 26, asphalt[0])
    hspan(img, 10, 21, 27, asphalt[0])
    hspan(img, 12, 19, 28, asphalt[0])
    hspan(img, 12, 19, 29, asphalt[1])
    hspan(img, 13, 18, 29, asphalt[0])
    hspan(img, 13, 18, 30, asphalt[1])
    hspan(img, 14, 17, 30, asphalt[0])

    # 2. Tripod pedestal base in 3/4 view (turned column + 3 splayed feet with top planes)
    # Central column & turned collar
    px(img, 13, 21, wood[0])
    px(img, 14, 21, wood[3])
    hspan(img, 15, 16, 21, wood[2])
    px(img, 17, 21, wood[1])
    px(img, 18, 21, wood[0])

    px(img, 12, 22, wood[0])
    px(img, 13, 22, wood[6])
    hspan(img, 14, 15, 22, wood[5])
    px(img, 16, 22, wood[4])
    px(img, 17, 22, wood[3])
    px(img, 18, 22, wood[2])
    px(img, 19, 22, wood[0])

    px(img, 13, 23, wood[0])
    px(img, 14, 23, wood[5])
    hspan(img, 15, 16, 23, wood[4])
    px(img, 17, 23, wood[2])
    px(img, 18, 23, wood[0])

    # Left splayed foot
    hspan(img, 10, 12, 23, wood[0])
    hspan(img, 7, 9, 24, wood[0])
    hspan(img, 10, 11, 24, wood[6])
    px(img, 12, 24, wood[5])

    hspan(img, 5, 6, 25, wood[0])
    hspan(img, 7, 8, 25, wood[6])
    px(img, 9, 25, wood[5])
    hspan(img, 10, 11, 25, wood[3])
    px(img, 12, 25, wood[2])

    px(img, 5, 26, wood[0])
    hspan(img, 6, 7, 26, wood[4])
    hspan(img, 8, 9, 26, wood[3])
    px(img, 10, 26, wood[2])
    hspan(img, 11, 12, 26, wood[0])
    hspan(img, 5, 9, 27, wood[0])

    # Right splayed foot
    hspan(img, 19, 21, 23, wood[0])
    px(img, 19, 24, wood[4])
    hspan(img, 20, 21, 24, wood[5])
    hspan(img, 22, 24, 24, wood[0])

    px(img, 19, 25, wood[2])
    hspan(img, 20, 21, 25, wood[3])
    px(img, 22, 25, wood[4])
    hspan(img, 23, 24, 25, wood[5])
    hspan(img, 25, 26, 25, wood[0])

    hspan(img, 19, 20, 26, wood[0])
    hspan(img, 21, 23, 26, wood[2])
    hspan(img, 24, 25, 26, wood[1])
    px(img, 26, 26, wood[0])
    hspan(img, 22, 26, 27, wood[0])

    # Front-center third foot extending forward
    for y, top_shades in [
        (24, [wood[5], wood[5], wood[4], wood[3]]),
        (25, [wood[6], wood[5], wood[4], wood[3]]),
        (26, [wood[6], wood[5], wood[4], wood[2]]),
        (27, [wood[3], wood[3], wood[2], wood[1]]),
        (28, [wood[2], wood[2], wood[2], wood[1]]),
    ]:
        px(img, 13, y, wood[0])
        for i, c in enumerate(top_shades):
            px(img, 14 + i, y, c)
        px(img, 18, y, wood[0])
    hspan(img, 14, 17, 29, wood[0])

    # 3. Round oak tabletop tilted nearly upright, showing top edge thickness + plain face + wood grain ring
    oval_hw = [4, 6, 7, 8, 9, 9, 10, 10, 10, 10, 10, 10, 9, 9, 8, 7, 6, 4]
    back_oval = build_oval_set(1, oval_hw)   # y=1..18 (top/back thickness plane)
    front_oval = build_oval_set(3, oval_hw)  # y=3..20 (tilted front face)
    full_table = back_oval | front_oval

    # Concentric wood-grain ring on the tilted circular face (plain face, no cutouts/eyes)
    ring_hw = [2, 4, 5, 5, 6, 6, 6, 6, 5, 5, 4, 2]
    ring_region = build_oval_set(6, ring_hw)
    ring_pixels = {pt for pt in ring_region if is_perimeter(pt, ring_region)}

    for (x, y) in sorted(full_table):
        if is_perimeter((x, y), full_table):
            px(img, x, y, wood[0])
            continue

        if (x, y) not in front_oval:
            # Visible 3/4 top edge thickness crescent along upper arc
            if x <= 14:
                px(img, x, y, cedar[5])
            elif x <= 18:
                px(img, x, y, wood[6])
            elif x <= 21:
                px(img, x, y, wood[5])
            else:
                px(img, x, y, wood[4])
            continue

        # Upper bevel boundary separating the top rim thickness from the tilted circular face
        if (x, y - 1) in back_oval and (x, y - 1) not in front_oval:
            if x <= 16:
                px(img, x, y, wood[3])
            else:
                px(img, x, y, wood[2])
            continue

        # Smooth top-left to bottom-right oak shading across the plain tabletop face
        d = (x - 15.5) * 0.8 + (y - 11.5) * 1.0
        if d < -6.5:
            shade_idx = 6
        elif d < -0.5:
            shade_idx = 5
        elif d < 5.5:
            shade_idx = 4
        elif d < 9.8:
            shade_idx = 3
        else:
            shade_idx = 2

        # Subtle vertical oak plank texture (non-symmetric, soft 1-shade shift)
        if x == 11 and y in (6, 7, 15, 16):
            shade_idx = max(2, shade_idx - 1)
        elif x == 19 and y in (7, 8, 16, 17):
            shade_idx = max(2, shade_idx - 1)

        # Concentric ring of wood grain
        if (x, y) in ring_pixels:
            shade_idx = max(2, shade_idx - 1)
            px(img, x, y, wood[shade_idx])
        elif (x, y) in {(14, 7), (15, 7), (16, 7), (12, 8), (11, 10), (11, 11)}:
            # Soft inner highlight along upper-left grain ring
            px(img, x, y, cedar[5] if shade_idx >= 5 else wood[min(6, shade_idx + 1)])
        elif (x == 8 and 10 <= y <= 13) or (x == 22 and 11 <= y <= 14):
            # Subtle outer partial wood-grain arc
            px(img, x, y, wood[max(2, shade_idx - 1)])
        else:
            px(img, x, y, wood[shade_idx])

    # 4. One small hinged brass latch/catch mounted at the right side edge
    hspan(img, 24, 26, 11, yellow[0])
    px(img, 23, 12, yellow[0])
    px(img, 24, 12, yellow[5])
    px(img, 25, 12, yellow[4])
    px(img, 26, 12, yellow[3])
    px(img, 27, 12, yellow[0])

    px(img, 23, 13, yellow[0])
    px(img, 24, 13, yellow[3])
    px(img, 25, 13, yellow[2])
    px(img, 26, 13, yellow[1])
    px(img, 27, 13, yellow[0])
    hspan(img, 24, 26, 14, yellow[0])

    return img


def draw_cork_on_floor(
    img: Image.Image, x: int, y: int, upright: bool
) -> None:
    cedar = PALETTE["cedar"]
    asphalt = PALETTE["asphalt"]

    if not upright:
        # 5x4 horizontal chunky cork cylinder + contact shadow
        px(img, x + 1, y + 4, asphalt[1])
        hspan(img, x + 2, x + 3, y + 4, asphalt[0])
        px(img, x + 4, y + 4, asphalt[1])

        hspan(img, x + 1, x + 3, y, cedar[0])
        hspan(img, x + 1, x + 3, y + 3, cedar[0])
        px(img, x, y + 1, cedar[0])
        px(img, x, y + 2, cedar[0])
        px(img, x + 4, y + 1, cedar[0])
        px(img, x + 4, y + 2, cedar[0])

        px(img, x + 1, y + 1, cedar[6])
        px(img, x + 2, y + 1, cedar[5])
        px(img, x + 3, y + 1, cedar[4])
        px(img, x + 1, y + 2, cedar[5])
        px(img, x + 2, y + 2, cedar[4])
        px(img, x + 3, y + 2, cedar[3])
    else:
        # 4x5 upright chunky cork plug + contact shadow
        px(img, x, y + 4, asphalt[1])
        hspan(img, x + 1, x + 2, y + 4, asphalt[0])
        px(img, x + 3, y + 4, asphalt[1])

        hspan(img, x + 1, x + 2, y, cedar[0])
        for dy in (1, 2, 3):
            px(img, x, y + dy, cedar[0])
            px(img, x + 3, y + dy, cedar[0])
        hspan(img, x + 1, x + 2, y + 4, cedar[0])

        px(img, x + 1, y + 1, cedar[6])
        px(img, x + 2, y + 1, cedar[5])
        px(img, x + 1, y + 2, cedar[5])
        px(img, x + 2, y + 2, cedar[3])
        px(img, x + 1, y + 3, cedar[4])
        px(img, x + 2, y + 3, cedar[2])


def draw_cork_toss_target() -> Image.Image:
    random.seed(202)
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    wood = PALETTE["wood"]
    cedar = PALETTE["cedar"]
    darkwood = PALETTE["darkwood"]
    asphalt = PALETTE["asphalt"]

    # 1. Contact shadows under the left and right open frame legs (center left open so it never reads as a closed box)
    px(img, 3, 22, asphalt[1])
    hspan(img, 4, 8, 22, asphalt[0])
    px(img, 9, 22, asphalt[1])
    hspan(img, 8, 9, 21, asphalt[0])

    hspan(img, 22, 23, 21, asphalt[0])
    px(img, 22, 22, asphalt[1])
    hspan(img, 23, 27, 22, asphalt[0])
    px(img, 28, 22, asphalt[1])

    # 2. Small open wooden support frame & wedge feet beneath the slanted board (y=18..21)
    # Recessed horizontal crossbar right under front lip, leaving open gap underneath at y=20..22
    hspan(img, 8, 23, 18, wood[1])
    hspan(img, 10, 21, 19, wood[0])

    # Rear frame support posts peeking behind
    px(img, 8, 19, wood[2])
    px(img, 9, 19, wood[0])
    hspan(img, 8, 9, 20, wood[0])

    px(img, 22, 19, wood[0])
    px(img, 23, 19, wood[1])
    hspan(img, 22, 23, 20, wood[0])

    # Front-left frame leg / wedge foot
    draw.rectangle([4, 18, 7, 21], outline=hex_to_rgba(wood[0]))
    px(img, 5, 18, wood[3])
    px(img, 6, 18, wood[2])
    for y in (19, 20):
        px(img, 5, y, wood[5])
        px(img, 6, y, wood[3])

    # Front-right frame leg / wedge foot
    draw.rectangle([24, 18, 27, 21], outline=hex_to_rgba(wood[0]))
    px(img, 25, 18, wood[2])
    px(img, 26, 18, wood[1])
    for y in (19, 20):
        px(img, 25, y, wood[4])
        px(img, 26, y, wood[2])

    # 3. Slanted oak game board (y=3..17, gentle 3/4 perspective widening from raised back y=3 to low front lip y=15)
    hspan(img, 4, 27, 3, wood[0])

    # Raised top border rail (y=4)
    px(img, 4, 4, wood[0])
    hspan(img, 5, 16, 4, cedar[5])
    hspan(img, 17, 26, 4, wood[6])
    px(img, 27, 4, wood[0])

    # Slanted top face interior + side rails (y=5..14)
    for y in range(5, 15):
        if y <= 8:
            x_left, x_right = 4, 27
        else:
            x_left, x_right = 3, 28

        px(img, x_left, y, wood[0])
        px(img, x_right, y, wood[0])

        # Raised left and right wooden frame rails
        px(img, x_left + 1, y, cedar[5] if y <= 7 else (wood[6] if y <= 11 else wood[5]))
        px(img, x_right - 1, y, wood[4] if y <= 10 else wood[3])

        # Slanted oak playfield planks
        for x in range(x_left + 2, x_right - 1):
            d = (x - 15.5) * 0.55 + (y - 9.0) * 1.1
            if d < -5.0:
                c = wood[6]
            elif d < 3.0:
                c = wood[5]
            else:
                c = wood[4]

            # Subtle horizontal oak plank joint grain
            if y == 6 and x in (9, 10, 11, 17, 18):
                c = wood[4]
            elif y == 13 and x in (7, 8, 15, 16, 23, 24):
                c = wood[3]
            px(img, x, y, c)

    # Low front lip top edge (y=15) & front plank thickness (y=16..17)
    px(img, 3, 15, wood[0])
    hspan(img, 4, 14, 15, cedar[5])
    hspan(img, 15, 27, 15, wood[6])
    px(img, 28, 15, wood[0])

    px(img, 3, 16, wood[0])
    hspan(img, 4, 15, 16, wood[3])
    hspan(img, 16, 27, 16, wood[2])
    px(img, 28, 16, wood[0])

    hspan(img, 3, 28, 17, wood[0])

    # 4. Three round holes of graduated sizes in a single horizontal row along the slanted top face
    # Left hole: Small (3x3 rounded cutout at x=7..9, y=8..10)
    px(img, 8, 8, wood[1])
    px(img, 7, 9, wood[1])
    px(img, 8, 9, darkwood[0])
    px(img, 9, 9, darkwood[0])
    px(img, 8, 10, darkwood[0])
    px(img, 9, 10, cedar[5])
    px(img, 8, 11, wood[6])

    # Center hole: Medium (4x4 rounded cutout at x=12..15, y=8..11)
    hspan(img, 13, 14, 8, wood[1])
    px(img, 12, 9, wood[1])
    hspan(img, 13, 15, 9, darkwood[0])
    hspan(img, 12, 15, 10, darkwood[0])
    hspan(img, 13, 14, 11, darkwood[0])
    px(img, 15, 11, cedar[5])
    hspan(img, 13, 14, 12, cedar[5])
    px(img, 16, 10, wood[6])

    # Right hole: Large (6x5 rounded cutout at x=18..23, y=7..11)
    hspan(img, 19, 22, 7, wood[1])
    px(img, 18, 8, wood[1])
    hspan(img, 19, 22, 8, darkwood[0])
    px(img, 23, 8, wood[1])
    hspan(img, 18, 23, 9, darkwood[0])
    hspan(img, 18, 23, 10, darkwood[0])
    hspan(img, 19, 22, 11, darkwood[0])
    px(img, 23, 11, cedar[5])
    hspan(img, 20, 22, 12, cedar[5])
    px(img, 24, 9, wood[6])
    px(img, 24, 10, cedar[5])

    # 5. Chunky corks lying scattered asymmetrically on the floor in front (y=24..30)
    draw_cork_on_floor(img, 6, 25, upright=False)
    draw_cork_on_floor(img, 13, 26, upright=True)
    draw_cork_on_floor(img, 20, 24, upright=False)

    return img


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
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(
                    f"{sprite_id}: pixel ({x}, {y}) color #{r:02x}{g:02x}{b:02x} not in locked palette"
                )


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = {
        "fa-tavern-tilt-top-table": (draw_tavern_tilt_top_table(), (32, 32)),
        "fa-cork-toss-target": (draw_cork_toss_target(), (32, 32)),
    }

    for sprite_id, (img, size) in sprites.items():
        validate_sprite(img, size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()