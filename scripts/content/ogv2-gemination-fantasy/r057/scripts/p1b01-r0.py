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


PAL: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in shades] for name, shades in PALETTE_HEX.items()
}
VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for shades in PAL.values() for c in shades
}
CLEAR = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), color)


def hline(img: Image.Image, x1: int, x2: int, y: int, color: tuple[int, int, int, int]) -> None:
    for x in range(x1, x2 + 1):
        px(img, x, y, color)


def vline(img: Image.Image, x: int, y1: int, y2: int, color: tuple[int, int, int, int]) -> None:
    for y in range(y1, y2 + 1):
        px(img, x, y, color)


def rect(img: Image.Image, x1: int, y1: int, x2: int, y2: int, color: tuple[int, int, int, int]) -> None:
    draw = ImageDraw.Draw(img)
    draw.rectangle([x1, y1, x2, y2], fill=color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: image mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: size must be {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in VALID_RGB:
                raise ValueError(f"{sprite_id}: non-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_mushroom_packstool() -> Image.Image:
    """32x32: Wide russet leather cushion overhanging a narrow green canvas pack
    like a mushroom cap, with two stubby wooden feet beneath the buckled front pocket."""
    img = Image.new("RGBA", (32, 32), CLEAR)
    aka = PAL["aka"]
    mid = PAL["midori"]
    wood = PAL["wood"]
    yel = PAL["yellow"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the feet and pack base
    hline(img, 7, 24, 28, shd[1])
    hline(img, 7, 14, 29, shd[0])
    hline(img, 15, 16, 29, shd[1])
    hline(img, 17, 24, 29, shd[0])
    hline(img, 9, 12, 30, shd[0])
    hline(img, 19, 22, 30, shd[0])

    # 2. Two stubby wooden feet beneath the buckled front pocket
    # Left stubby foot (x=8..12, y=26..29)
    for y, row in (
        (26, [wood[0], wood[4], wood[3], wood[2], wood[0]]),
        (27, [wood[0], wood[5], wood[4], wood[3], wood[0]]),
        (28, [wood[0], wood[4], wood[3], wood[1], wood[0]]),
    ):
        for dx, col in enumerate(row):
            px(img, 8 + dx, y, col)
    hline(img, 9, 11, 29, wood[0])

    # Right stubby foot (x=19..23, y=26..29)
    for y, row in (
        (26, [wood[0], wood[4], wood[3], wood[1], wood[0]]),
        (27, [wood[0], wood[4], wood[3], wood[2], wood[0]]),
        (28, [wood[0], wood[3], wood[2], wood[1], wood[0]]),
    ):
        for dx, col in enumerate(row):
            px(img, 19 + dx, y, col)
    hline(img, 20, 22, 29, wood[0])

    # 3. Narrow green canvas pack ("stem", x=7..24, y=14..26)
    for y in range(14, 26):
        px(img, 7, y, mid[0])
        px(img, 24, y, mid[0])
        for x in range(8, 24):
            if y <= 16:
                col = mid[1] if x >= 10 else mid[2]
            elif x <= 9:
                col = mid[5] if x == 8 else mid[4]
                if y == 21:
                    col = mid[3]
            elif x >= 22:
                col = mid[2] if x == 22 else mid[1]
                if y == 21:
                    col = mid[1]
            else:
                col = mid[3]
            px(img, x, y, col)

    # Rounded pack bottom corners and bottom outline
    px(img, 7, 25, CLEAR)
    px(img, 8, 25, mid[0])
    px(img, 24, 25, CLEAR)
    px(img, 23, 25, mid[0])
    hline(img, 8, 23, 26, mid[0])

    # Side cinch stitch details on green pack
    px(img, 8, 18, mid[3])
    px(img, 9, 23, mid[3])
    px(img, 22, 18, mid[1])
    px(img, 22, 23, mid[1])

    # 4. Protruding buckled front pocket (x=10..21, y=17..25)
    hline(img, 11, 20, 17, mid[1])
    vline(img, 10, 18, 24, mid[1])
    vline(img, 21, 18, 24, mid[0])
    hline(img, 11, 20, 25, mid[0])

    # Pocket top flap (y=18..20)
    for y in (18, 19):
        for x in range(11, 21):
            if x <= 14:
                px(img, x, y, mid[5])
            elif x <= 18:
                px(img, x, y, mid[4])
            else:
                px(img, x, y, mid[3])
    px(img, 11, 20, mid[1])
    hline(img, 12, 20, 20, mid[0])

    # Lower pocket pouch body (y=21..24)
    hline(img, 11, 19, 21, mid[2])
    px(img, 20, 21, mid[1])
    for y in (22, 23):
        for x in range(11, 21):
            if x <= 14:
                px(img, x, y, mid[4])
            elif x <= 18:
                px(img, x, y, mid[3])
            else:
                px(img, x, y, mid[2])
    for x in range(11, 21):
        px(img, x, 24, mid[3] if x <= 13 else (mid[2] if x <= 18 else mid[1]))

    # Vertical leather strap & brass buckle on pocket center (x=14..17, y=18..24)
    px(img, 15, 18, wood[4])
    px(img, 16, 18, wood[3])
    px(img, 15, 19, wood[4])
    px(img, 16, 19, wood[2])
    px(img, 15, 23, wood[3])
    px(img, 16, 23, wood[1])
    px(img, 15, 24, wood[1])
    px(img, 16, 24, wood[0])

    # Brass buckle frame (x=14..17, y=20..22)
    px(img, 14, 20, yel[4])
    px(img, 15, 20, yel[5])
    px(img, 16, 20, yel[4])
    px(img, 17, 20, yel[1])
    px(img, 14, 21, yel[4])
    px(img, 15, 21, wood[2])
    px(img, 16, 21, yel[5])
    px(img, 17, 21, yel[1])
    px(img, 14, 22, yel[3])
    px(img, 15, 22, yel[3])
    px(img, 16, 22, yel[2])
    px(img, 17, 22, yel[0])

    # 5. Wide russet leather cushion overhanging like a mushroom cap (x=2..29, y=2..15)
    cap_spans = {
        2: (10, 21),
        3: (7, 24),
        4: (5, 26),
        5: (4, 27),
        6: (3, 28),
        7: (2, 29),
        8: (2, 29),
        9: (2, 29),
        10: (2, 29),
        11: (2, 29),
        12: (2, 29),
        13: (3, 28),
        14: (5, 26),
        15: (8, 23),
    }

    def welt_y(x: int) -> int:
        dx = abs(x - 15.5)
        if dx >= 11.5:
            return 8
        if dx >= 9.5:
            return 9
        if dx >= 6.5:
            return 10
        return 11

    # Fill interior of cushion with 3/4 top-plane dome lighting + front bolster roll
    for y, (xl, xr) in cap_spans.items():
        for x in range(xl, xr + 1):
            wy = welt_y(x)
            if y < wy:
                # Top leather plane with top-left light source around (10.5, 5.2)
                dist = math.hypot((x - 10.5) / 1.35, (y - 5.2) / 0.95)
                if dist < 2.2:
                    col = aka[7]
                elif dist < 5.0:
                    col = aka[6]
                elif dist < 8.8:
                    col = aka[5]
                elif dist < 12.6:
                    col = aka[4]
                else:
                    col = aka[3]
            elif y == wy:
                # Saddle-stitched leather piping seam separating top plane and front bolster
                if x % 3 == 0 and 5 <= x <= 25:
                    col = aka[6] if x < 18 else aka[4]
                else:
                    col = aka[2] if x < 21 else aka[1]
            else:
                # Plump overhanging front leather bolster
                dy_bolster = y - wy
                if dy_bolster == 1:
                    col = aka[5] if x <= 13 else (aka[4] if x <= 21 else aka[3])
                elif dy_bolster == 2:
                    col = aka[3] if x <= 15 else (aka[2] if x <= 23 else aka[1])
                else:
                    col = aka[1]
            px(img, x, y, col)

    # Leather button-tuft dimple and subtle radial creases on top plane
    px(img, 15, 7, aka[1])
    px(img, 16, 7, aka[2])
    px(img, 16, 8, aka[6])
    for cx, cy in ((13, 6), (14, 6), (18, 6), (17, 6), (13, 8), (18, 8)):
        px(img, cx, cy, aka[3])

    # Crisp material-dark outline around the entire russet cushion cap
    for y, (xl, xr) in cap_spans.items():
        for x in range(xl, xr + 1):
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny not in cap_spans or nx < cap_spans[ny][0] or nx > cap_spans[ny][1]:
                    is_edge = True
                    break
            if is_edge:
                px(img, x, y, aka[0])

    return img


def draw_upside_down_enamel_mug(
    img: Image.Image, x0: int, y0: int, handle_side: str, peg_dx: int
) -> None:
    """Draws a 9x9 blue enamel mug sitting upside down (top oval = mug base,
    bottom = dark steel/speckled mouth sliding over a willow branch fork)
    with a protruding loop handle."""
    blue = PAL["blue"]
    cw = PAL["coolwhite"]
    steel = PAL["steel"]
    cedar = PAL["cedar"]

    # 3/4 top-down oval base of the upside-down mug (dy = 0..3)
    hline(img, x0 + 2, x0 + 6, y0 + 0, blue[0])

    row1 = [CLEAR, blue[0], blue[5], blue[5], blue[4], blue[4], blue[3], blue[0], CLEAR]
    row2 = [blue[0], blue[5], blue[3], blue[3], blue[2], blue[2], blue[4], blue[3], blue[0]]
    row3 = [blue[0], blue[5], blue[5], blue[5], blue[4], blue[4], blue[3], blue[3], blue[0]]
    # Cylindrical glossy blue enamel front wall (dy = 4..6)
    row4 = [blue[0], blue[4], cw[4], blue[4], blue[4], blue[3], blue[3], blue[2], blue[0]]
    row5 = [blue[0], blue[4], blue[5], blue[3], blue[3], cw[3], blue[2], blue[1], blue[0]]
    row6 = [blue[0], blue[3], blue[5], blue[3], blue[3], blue[2], blue[2], blue[1], blue[0]]
    # Rolled enamel lip rim at the bottom mouth (dy = 7)
    row7 = [blue[0], cw[3], steel[5], blue[5], blue[4], blue[3], blue[1], steel[1], blue[0]]

    for dy, row in enumerate((row1, row2, row3, row4, row5, row6, row7), start=1):
        for dx, col in enumerate(row):
            if col != CLEAR:
                px(img, x0 + dx, y0 + dy, col)

    # Bottom mouth opening wrapping around the willow branch fork (dy = 8)
    hline(img, x0 + 1, x0 + 7, y0 + 8, blue[0])
    px(img, x0 + peg_dx, y0 + 8, cedar[5])
    px(img, x0 + peg_dx + 1, y0 + 8, cedar[3])

    # Protruding enamel loop handle with open transparent hole inside the loop
    if handle_side == "left":
        px(img, x0 - 2, y0 + 1, blue[0])
        px(img, x0 - 1, y0 + 1, blue[0])
        px(img, x0 - 3, y0 + 2, blue[0])
        px(img, x0 - 2, y0 + 2, blue[5])
        px(img, x0 - 1, y0 + 2, blue[4])
        px(img, x0 - 3, y0 + 3, blue[0])
        px(img, x0 - 2, y0 + 3, blue[4])
        px(img, x0 - 1, y0 + 3, CLEAR)
        px(img, x0 - 3, y0 + 4, blue[0])
        px(img, x0 - 2, y0 + 4, blue[3])
        px(img, x0 - 1, y0 + 4, CLEAR)
        px(img, x0 - 3, y0 + 5, blue[0])
        px(img, x0 - 2, y0 + 5, blue[2])
        px(img, x0 - 1, y0 + 5, blue[1])
        px(img, x0 - 2, y0 + 6, blue[0])
        px(img, x0 - 1, y0 + 6, blue[0])
    else:
        rx = x0 + 9
        px(img, rx, y0 + 1, blue[0])
        px(img, rx + 1, y0 + 1, blue[0])
        px(img, rx, y0 + 2, blue[4])
        px(img, rx + 1, y0 + 2, blue[4])
        px(img, rx + 2, y0 + 2, blue[0])
        px(img, rx, y0 + 3, CLEAR)
        px(img, rx + 1, y0 + 3, blue[4])
        px(img, rx + 2, y0 + 3, blue[0])
        px(img, rx, y0 + 4, CLEAR)
        px(img, rx + 1, y0 + 4, blue[3])
        px(img, rx + 2, y0 + 4, blue[0])
        px(img, rx, y0 + 5, blue[2])
        px(img, rx + 1, y0 + 5, blue[1])
        px(img, rx + 2, y0 + 5, blue[0])
        px(img, rx, y0 + 6, blue[0])
        px(img, rx + 1, y0 + 6, blue[0])


def draw_willow_cup_tree() -> Image.Image:
    """32x32: Three large blue enamel mugs sit upside down on the forks of a short
    willow stand, their loop handles sticking out above a broad oval foot."""
    img = Image.new("RGBA", (32, 32), CLEAR)
    cedar = PAL["cedar"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the broad oval foot
    px(img, 4, 29, shd[1])
    hline(img, 5, 26, 29, shd[0])
    px(img, 27, 29, shd[1])
    px(img, 7, 30, shd[1])
    hline(img, 8, 23, 30, shd[0])
    px(img, 24, 30, shd[1])

    # 2. Broad oval wooden willow foot in 3/4 top-down view (x=4..27, y=22..29)
    foot_spans = {
        22: (10, 21),
        23: (7, 24),
        24: (5, 26),
        25: (4, 27),
        26: (4, 27),
        27: (4, 27),
        28: (5, 26),
        29: (7, 24),
    }
    for y, (xl, xr) in foot_spans.items():
        for x in range(xl, xr + 1):
            if y <= 26:
                # Visible 3/4 oval top plane of the foot
                dist = math.hypot((x - 11.5) / 1.6, (y - 24.2) / 0.8)
                if dist < 3.6:
                    col = cedar[6]
                elif dist < 7.2:
                    col = cedar[5]
                elif dist < 10.5:
                    col = cedar[4]
                else:
                    col = cedar[3]
                # Front bevel catch-light along y=26
                if y == 26 and 6 <= x <= 14:
                    col = cedar[5]
            else:
                # Vertical front rim thickness of the broad oval foot
                col = cedar[3] if x <= 11 else (cedar[2] if x <= 19 else cedar[1])
            px(img, x, y, col)

    # Wood ring grain & cast shadow around trunk base on the oval foot top plane
    hline(img, 9, 12, 24, cedar[4])
    hline(img, 18, 21, 25, cedar[3])
    hline(img, 13, 18, 25, cedar[2])
    hline(img, 14, 17, 26, cedar[2])

    # Outline broad oval foot with cedar[0]
    for y, (xl, xr) in foot_spans.items():
        for x in range(xl, xr + 1):
            is_edge = False
            for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                if ny not in foot_spans or nx < foot_spans[ny][0] or nx > foot_spans[ny][1]:
                    is_edge = True
                    break
            if is_edge:
                px(img, x, y, cedar[0])

    # 3. Short forked willow stand rising from center of oval foot
    # Central trunk (x=13..17, y=10..25)
    for y in range(10, 26):
        if y < 25:
            px(img, 13, y, cedar[0])
            px(img, 17, y, cedar[0])
        px(img, 14, y, cedar[5])
        px(img, 15, y, cedar[4])
        px(img, 16, y, cedar[2])
    # Trunk root flare on foot
    px(img, 13, 25, cedar[4])
    px(img, 17, 25, cedar[1])
    # Small bark knot detail on willow trunk
    px(img, 15, 22, cedar[2])
    px(img, 15, 16, cedar[3])

    # Left willow fork angling out-left into Left Mug (x=6..13, y=18..22)
    hline(img, 10, 13, 22, cedar[0])
    px(img, 11, 21, cedar[4])
    px(img, 12, 21, cedar[3])
    px(img, 13, 21, cedar[3])
    px(img, 9, 21, cedar[0])
    px(img, 10, 21, cedar[0])
    px(img, 8, 20, cedar[0])
    px(img, 9, 20, cedar[5])
    px(img, 10, 20, cedar[4])
    px(img, 11, 20, cedar[3])
    px(img, 12, 20, cedar[0])
    px(img, 6, 19, cedar[0])
    px(img, 7, 19, cedar[5])
    px(img, 8, 19, cedar[3])
    px(img, 9, 19, cedar[2])
    px(img, 10, 19, cedar[0])

    # Right willow fork angling out-right into Right Mug (x=17..24, y=19..23)
    hline(img, 17, 20, 23, cedar[0])
    px(img, 17, 22, cedar[3])
    px(img, 18, 22, cedar[3])
    px(img, 19, 22, cedar[2])
    px(img, 20, 22, cedar[0])
    px(img, 21, 22, cedar[0])
    px(img, 18, 21, cedar[0])
    px(img, 19, 21, cedar[4])
    px(img, 20, 21, cedar[3])
    px(img, 21, 21, cedar[2])
    px(img, 22, 21, cedar[0])
    px(img, 21, 20, cedar[0])
    px(img, 22, 20, cedar[4])
    px(img, 23, 20, cedar[2])
    px(img, 24, 20, cedar[0])

    # 4. Three large blue enamel mugs sitting upside down on the three forks
    # Top-center mug (x=11..19, y=1..9), loop handle sticking out right
    draw_upside_down_enamel_mug(img, 11, 1, "right", peg_dx=3)
    # Left mug (x=4..12, y=10..18), loop handle sticking out left
    draw_upside_down_enamel_mug(img, 4, 10, "left", peg_dx=3)
    # Right mug (x=19..27, y=11..19), loop handle sticking out right
    draw_upside_down_enamel_mug(img, 19, 11, "right", peg_dx=3)

    return img


def draw_stacked_firewood_chair() -> Image.Image:
    """32x48: Two tall oak planks rise behind a square canvas seat, and three split
    billets fill the open space beneath it with their pale triangular ends facing forward."""
    img = Image.new("RGBA", (32, 48), CLEAR)
    wood = PAL["wood"]
    straw = PAL["straw"]
    dwood = PAL["darkwood"]
    cream = PAL["cream"]
    steel = PAL["steel"]
    shd = PAL["asphalt"]

    # 1. Soft opaque contact shadow under the oak legs and firewood stack
    hline(img, 2, 29, 45, shd[0])
    hline(img, 3, 6, 46, shd[0])
    px(img, 7, 46, shd[1])
    hline(img, 8, 23, 46, shd[0])
    px(img, 24, 46, shd[1])
    hline(img, 25, 28, 46, shd[0])

    # 2. Two tall oak planks rising behind the seat (y=2..18)
    # Left tall oak plank (x=4..14, y=2..18)
    hline(img, 5, 13, 2, wood[0])
    for y in (3, 4, 5):
        px(img, 4, y, wood[0])
        px(img, 14, y, wood[0])
    # Visible 3/4 top end-grain plane of left oak plank (y=3..5)
    hline(img, 5, 9, 3, wood[6])
    hline(img, 10, 13, 3, wood[5])
    hline(img, 5, 7, 4, wood[5])
    hline(img, 8, 11, 4, wood[6])
    hline(img, 12, 13, 4, wood[4])
    hline(img, 5, 10, 5, wood[6])
    hline(img, 11, 13, 5, wood[5])

    # Front vertical face of left oak plank (y=6..18)
    for y in range(6, 19):
        px(img, 4, y, wood[0])
        px(img, 5, y, wood[5])
        for x in range(6, 13):
            px(img, x, y, wood[4] if x <= 9 else wood[3])
        px(img, 13, y, wood[2])
        px(img, 14, y, wood[0])
    # Oak vertical wood-grain streaks & joinery dowels on left plank
    vline(img, 7, 8, 15, wood[5])
    vline(img, 9, 6, 11, wood[3])
    vline(img, 11, 9, 17, wood[2])
    px(img, 7, 13, wood[2])
    px(img, 11, 13, wood[1])

    # Right tall oak plank (x=17..27, y=2..18)
    hline(img, 18, 26, 2, wood[0])
    for y in (3, 4, 5):
        px(img, 17, y, wood[0])
        px(img, 27, y, wood[0])
    # Visible 3/4 top end-grain plane of right oak plank (y=3..5)
    hline(img, 18, 22, 3, wood[5])
    hline(img, 23, 26, 3, wood[4])
    hline(img, 18, 20, 4, wood[4])
    hline(img, 21, 24, 4, wood[5])
    hline(img, 25, 26, 4, wood[3])
    hline(img, 18, 22, 5, wood[5])
    hline(img, 23, 26, 5, wood[4])

    # Front vertical face of right oak plank (y=6..18)
    for y in range(6, 19):
        px(img, 17, y, wood[0])
        px(img, 18, y, wood[4])
        for x in range(19, 25):
            px(img, x, y, wood[3] if x <= 21 else wood[2])
        px(img, 25, y, wood[2])
        px(img, 26, y, wood[1])
        px(img, 27, y, wood[0])
    # Oak vertical wood-grain streaks & joinery dowels on right plank
    vline(img, 20, 7, 14, wood[4])
    vline(img, 22, 6, 12, wood[2])
    vline(img, 24, 9, 17, wood[1])
    px(img, 20, 13, wood[1])
    px(img, 24, 13, wood[1])

    # Recessed horizontal cross-batten joining the two planks across the central gap (x=15..16, y=11..14)
    hline(img, 15, 16, 11, wood[0])
    px(img, 15, 12, wood[3])
    px(img, 16, 12, wood[2])
    px(img, 15, 13, wood[2])
    px(img, 16, 13, wood[1])
    hline(img, 15, 16, 14, wood[0])

    # 3. Square canvas seat in 3/4 top-down view & oak side seat rails (x=2..29, y=18..32)
    # Left & right oak side rails supporting the canvas seat
    hline(img, 2, 5, 18, wood[0])
    hline(img, 26, 29, 18, wood[0])
    for y in range(19, 31):
        px(img, 2, y, wood[0])
        px(img, 3, y, wood[5])
        px(img, 4, y, wood[4])
        px(img, 5, y, wood[0])

        px(img, 26, y, wood[0])
        px(img, 27, y, wood[4])
        px(img, 28, y, wood[2])
        px(img, 29, y, wood[0])

    # Front end-caps of the oak side rails (y=31..32)
    for y in (31, 32):
        px(img, 2, y, wood[0])
        px(img, 3, y, wood[4] if y == 31 else wood[3])
        px(img, 4, y, wood[2])
        px(img, 5, y, wood[0])

        px(img, 26, y, wood[0])
        px(img, 27, y, wood[3] if y == 31 else wood[2])
        px(img, 28, y, wood[1])
        px(img, 29, y, wood[0])

    # Square taut canvas seat top plane (x=5..26, y=18..30)
    hline(img, 5, 26, 18, straw[0])
    # Cast shadow from the two planks onto rear of seat, with light shaft through central gap
    hline(img, 6, 14, 19, straw[1])
    hline(img, 15, 16, 19, straw[3])
    hline(img, 17, 25, 19, straw[1])

    for y in range(20, 30):
        for x in range(6, 26):
            # Gentle ergonomic sling dip in center + top-left lighting
            in_dip = 10 <= x <= 21 and 22 <= y <= 27
            if x <= 8 or (y <= 21 and x <= 16):
                col = straw[4]
            elif in_dip:
                col = straw[3] if (x + y < 39) else straw[2]
            elif x >= 22:
                col = straw[2]
            else:
                col = straw[3]
            # Subtle woven canvas texture
            if (x + y) % 4 == 0 and 8 <= x <= 23 and 21 <= y <= 28 and col == straw[3]:
                col = straw[4] if x < 15 else straw[2]
            px(img, x, y, col)

    # Stitched hem border & 4 corner steel grommets on the square canvas seat
    for x in range(7, 25, 2):
        px(img, x, 20, straw[2])
        px(img, x, 29, straw[4] if x < 18 else straw[3])
    for gx, gy in ((7, 20), (24, 20), (7, 28), (24, 28)):
        px(img, gx, gy, steel[4])

    # Taut rolled front lip & front flap of the canvas seat (y=30..32)
    hline(img, 6, 14, 30, straw[5])
    hline(img, 15, 21, 30, straw[4])
    hline(img, 22, 25, 30, straw[3])

    hline(img, 6, 13, 31, straw[3])
    hline(img, 14, 20, 31, straw[2])
    hline(img, 21, 25, 31, straw[1])
    hline(img, 5, 26, 32, straw[0])

    # 4. Sturdy oak front chair legs (x=2..5 and x=26..29, y=33..45)
    for y in range(33, 45):
        px(img, 2, y, wood[0])
        px(img, 3, y, wood[4] if y < 44 else wood[3])
        px(img, 4, y, wood[2] if y < 44 else wood[1])
        px(img, 5, y, wood[0])

        px(img, 26, y, wood[0])
        px(img, 27, y, wood[3] if y < 44 else wood[2])
        px(img, 28, y, wood[1])
        px(img, 29, y, wood[0])
    hline(img, 2, 5, 45, wood[0])
    hline(img, 26, 29, 45, wood[0])

    # 5. Open space beneath seat (x=6..25, y=33..45) filled with three split billets
    # Deep recessed shadow cavity under the seat
    rect(img, 6, 33, 25, 44, dwood[0])

    # 3D receding rough bark sides of left & right billets retreating into under-seat cavity
    for y, xl, xr in ((34, 8, 11), (35, 7, 11), (36, 7, 9), (37, 6, 8), (38, 6, 7)):
        for x in range(xl, xr + 1):
            px(img, x, y, dwood[2] if (x + y) % 2 == 0 else dwood[1])
    for y, xl, xr in ((34, 20, 23), (35, 20, 24), (36, 22, 24), (37, 23, 25), (38, 24, 25)):
        for x in range(xl, xr + 1):
            px(img, x, y, dwood[1] if (x + y) % 2 == 0 else dwood[2])

    # Billet 1 (bottom-left split wedge `/\`, pale triangular end facing forward, x=6..14, y=36..45)
    b1_rows = {
        36: (10, [dwood[0]]),
        37: (9, [cream[0], cream[5], cream[0]]),
        38: (8, [cream[0], cream[6], cream[5], cream[4], cream[0]]),
        39: (8, [cream[0], cream[6], cream[4], cream[5], cream[0]]),
        40: (7, [cream[0], cream[5], cream[5], cream[3], cream[4], cream[3], cream[0]]),
        41: (7, [cream[0], cream[5], cream[3], cream[5], cream[3], cream[4], cream[0]]),
        42: (6, [dwood[0], cream[5], cream[4], cream[5], cream[4], cream[4], cream[3], cream[2], dwood[0]]),
        43: (6, [dwood[0], cream[4], cream[3], cream[3], cream[4], cream[4], cream[2], cream[2], dwood[0]]),
        44: (6, [dwood[0], dwood[2], dwood[2], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[0]]),
        45: (7, [dwood[0]] * 7),
    }
    for y, (xs, cols) in b1_rows.items():
        for dx, col in enumerate(cols):
            px(img, xs + dx, y, col)

    # Billet 3 (bottom-right split wedge `/\`, pale triangular end facing forward, x=17..25, y=36..45)
    b3_rows = {
        36: (21, [dwood[0]]),
        37: (20, [cream[0], cream[5], cream[0]]),
        38: (19, [cream[0], cream[5], cream[4], cream[3], cream[0]]),
        39: (19, [cream[0], cream[5], cream[3], cream[4], cream[0]]),
        40: (18, [cream[0], cream[5], cream[4], cream[2], cream[4], cream[3], cream[0]]),
        41: (18, [cream[0], cream[4], cream[2], cream[4], cream[2], cream[3], cream[0]]),
        42: (17, [dwood[0], cream[4], cream[4], cream[4], cream[3], cream[3], cream[3], cream[2], dwood[0]]),
        43: (17, [dwood[0], cream[3], cream[2], cream[2], cream[3], cream[3], cream[1], cream[1], dwood[0]]),
        44: (17, [dwood[0], dwood[2], dwood[1], dwood[1], dwood[1], dwood[1], dwood[1], dwood[0], dwood[0]]),
        45: (18, [dwood[0]] * 7),
    }
    for y, (xs, cols) in b3_rows.items():
        for dx, col in enumerate(cols):
            px(img, xs + dx, y, col)

    # Billet 2 (center wedged split billet `\/`, bark top & pale triangular end pointing down, x=11..20, y=33..42)
    b2_rows = {
        33: (12, [dwood[1], dwood[2], dwood[1], dwood[2], dwood[1], dwood[1], dwood[1], dwood[1]]),
        34: (11, [dwood[0], dwood[3], dwood[3], dwood[4], dwood[3], dwood[2], dwood[2], dwood[2], dwood[1], dwood[0]]),
        35: (11, [dwood[0], cream[5], cream[6], cream[5], cream[5], cream[4], cream[4], cream[4], cream[3], dwood[0]]),
        36: (11, [cream[0], cream[5], cream[6], cream[3], cream[3], cream[3], cream[3], cream[4], cream[3], cream[0]]),
        37: (12, [cream[0], cream[6], cream[5], cream[5], cream[5], cream[4], cream[3], cream[0]]),
        38: (12, [dwood[0], cream[0], cream[5], cream[3], cream[3], cream[4], cream[0], dwood[0]]),
        39: (13, [cream[0], cream[5], cream[5], cream[4], cream[3], cream[0]]),
        40: (14, [cream[0], cream[5], cream[4], cream[0]]),
        41: (14, [dwood[0], cream[4], cream[3], dwood[0]]),
        42: (15, [cream[0], cream[0]]),
    }
    for y, (xs, cols) in b2_rows.items():
        for dx, col in enumerate(cols):
            px(img, xs + dx, y, col)

    return img


def main() -> None:
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_directory>")

    random.seed(42)
    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-camp-mushroom-packstool", (32, 32), draw_mushroom_packstool()),
        ("fa-camp-willow-cup-tree", (32, 32), draw_willow_cup_tree()),
        ("fa-camp-stacked-firewood-chair", (32, 48), draw_stacked_firewood_chair()),
    ]

    for sprite_id, expected_size, image in sprites:
        validate_sprite(image, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        image.save(out_path, format="PNG")


if __name__ == "__main__":
    main()