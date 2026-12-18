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
ALLOWED_RGBS = {(c[0], c[1], c[2]) for ramp in PAL.values() for c in ramp}
TRANSPARENT = (0, 0, 0, 0)


def px(img: Image.Image, x: int, y: int, color: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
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
    for y in range(y1, y2 + 1):
        hline(img, x1, x2, y, color)


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: mode must be RGBA, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")
    w, h = img.size
    for y in range(h):
        for x in range(w):
            r, g, b, a = img.getpixel((x, y))
            if a not in (0, 255):
                raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
            if a == 255 and (r, g, b) not in ALLOWED_RGBS:
                raise ValueError(f"{sprite_id}: off-palette RGB {(r, g, b)} at ({x}, {y})")


def draw_dripstone_spoked_wheel() -> Image.Image:
    """32x32: A three-spoked wooden wheel leans against a wedge of cave rock,
    with a scalloped white crust coating the upper rim and one open triangle below the hub."""
    img = Image.new("RGBA", (32, 32), TRANSPARENT)
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    stone = PAL["stone"]
    pave = PAL["pavement"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    white = PAL["white"]
    cream = PAL["cream"]

    # 1. Ground contact shadows (opaque dark ramp shades)
    hline(img, 19, 29, 25, asphalt[0])
    hline(img, 20, 28, 26, asphalt[0])
    hline(img, 21, 27, 25, ink[0])
    hline(img, 6, 20, 29, asphalt[0])
    hline(img, 8, 18, 29, ink[0])
    hline(img, 8, 18, 30, asphalt[0])

    # 2. Wedge of cave rock (3/4 top-down: distinct top plateau + faceted front/side slopes)
    # Footprint steps back-left (y=17) to front-right (y=25) so the lower wheel sits in front
    rock_cols = {
        9: (12, 13, 17),
        10: (11, 12, 17),
        11: (10, 12, 17),
        12: (9, 11, 17),
        13: (8, 10, 17),
        14: (7, 10, 17),
        15: (6, 10, 17),
        16: (5, 9, 17),
        17: (4, 9, 18),
        18: (3, 9, 20),
        19: (3, 9, 22),
        20: (3, 9, 24),
        21: (2, 9, 25),
        22: (2, 10, 25),
        23: (2, 10, 25),
        24: (2, 10, 25),
        25: (2, 10, 25),
        26: (3, 9, 25),
        27: (4, 9, 25),
        28: (5, 9, 24),
        29: (7, 10, 23),
        30: (9, 11, 21),
    }

    for x, (yt, yr, yb) in rock_cols.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 9 or x == 30:
                px(img, x, y, stone[0])
            elif y <= yr:
                # Top rocky plateau plane (lit from top-left)
                if x <= 21 and y <= yt + 3:
                    px(img, x, y, stone[5])
                elif x <= 25:
                    px(img, x, y, stone[4])
                else:
                    px(img, x, y, pave[4])
            else:
                # Front cliff facets
                if x <= 19:
                    # Shaded slope directly behind the wheel
                    px(img, x, y, pave[1] if y > yr + 2 else stone[1])
                elif x <= 24:
                    # Mid angular rock ridge
                    px(img, x, y, stone[3] if y < 18 else pave[2])
                else:
                    # Darker right-facing rock facet
                    px(img, x, y, pave[1] if x >= 27 or y >= 21 else pave[2])

    # Crisp rock facet ridge highlights, crevices, and dripstone splash on rock top
    for rx, ry in [(17, 9), (18, 9), (19, 9), (20, 9), (21, 9), (22, 10), (23, 10), (24, 10)]:
        px(img, rx, ry, stone[5])
    vline(img, 20, 10, 19, stone[4])
    vline(img, 21, 16, 23, stone[3])
    vline(img, 25, 10, 23, stone[0])
    vline(img, 26, 11, 22, pave[1])
    px(img, 23, 15, stone[0])
    px(img, 23, 16, stone[0])
    # Small mineral stain on rock shelf where water drips onto the wheel
    hline(img, 19, 22, 4, cream[4])
    hline(img, 20, 23, 5, white[4])
    px(img, 21, 4, white[5])
    # Outline rock step edges cleanly
    for x in range(17, 22):
        px(img, x, rock_cols[x][2], stone[0])
    px(img, 28, 4, stone[0])
    px(img, 29, 6, stone[0])
    px(img, 30, 8, stone[0])

    # 3. Leaning three-spoked wooden wheel
    # Wheel plane centered at (13.0, 16.0), outer radii (10.2, 9.4), inner radii (6.9, 6.3)
    # Extruded +2px downward for 3/4 rim thickness
    cx, cy = 13.0, 16.0
    rx_out, ry_out = 10.2, 9.4
    rx_in, ry_in = 6.9, 6.3

    def in_rim(px_x: float, px_y: float) -> tuple[bool, float, float]:
        dx = px_x - cx
        dy = px_y - cy
        d_out = (dx / rx_out) ** 2 + (dy / ry_out) ** 2
        d_in = (dx / rx_in) ** 2 + (dy / ry_in) ** 2
        return (d_out <= 1.0 and d_in >= 1.0), d_out, d_in

    # 3a. Draw 2px lower/front extruded depth of the wooden rim
    for dy_off in (2, 1):
        for y in range(6, 30):
            for x in range(2, 25):
                hit, d_out, d_in = in_rim(x, y - dy_off)
                if hit:
                    if dy_off == 2:
                        px(img, x, y, wood[0])
                    else:
                        # Iron outer band vs inner wood edge thickness
                        if d_out >= 0.80:
                            px(img, x, y, steel[1] if x < 14 else steel[0])
                        else:
                            px(img, x, y, wood[2] if x < 13 else wood[1])

    # 3b. Draw main inclined upper/front face of the wooden rim
    for y in range(6, 28):
        for x in range(2, 25):
            hit, d_out, d_in = in_rim(x, y)
            if not hit:
                continue
            # Check 4-neighbors on main rim face for material outlines
            n_out = all(
                ((x + ox - cx) / rx_out) ** 2 + ((y + oy - cy) / ry_out) ** 2 <= 1.0
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            n_in = all(
                ((x + ox - cx) / rx_in) ** 2 + ((y + oy - cy) / ry_in) ** 2 >= 1.0
                for ox, oy in ((-1, 0), (1, 0), (0, -1), (0, 1))
            )
            if not n_out:
                px(img, x, y, steel[0] if y >= 15 else wood[0])
            elif not n_in:
                px(img, x, y, wood[0])
            elif d_out >= 0.78:
                # Outer iron tire rim bevel
                px(img, x, y, steel[4] if (x + y < 27) else (steel[2] if x < 18 else steel[1]))
            else:
                # Wooden felloe planks shaded from top-left to bottom-right
                light_score = (13 - x) + (16 - y)
                if light_score >= 6:
                    col = cedar[5]
                elif light_score >= 1:
                    col = cedar[4]
                elif light_score >= -5:
                    col = wood[4]
                else:
                    col = wood[3]
                px(img, x, y, col)

    # Felloe wood-joint seams & small iron rivets on lower visible rim
    px(img, 5, 19, wood[2])
    px(img, 6, 19, wood[2])
    px(img, 20, 19, wood[1])
    px(img, 21, 19, wood[1])
    px(img, 13, 23, wood[2])
    px(img, 13, 24, wood[2])
    px(img, 4, 18, steel[5])
    px(img, 9, 24, steel[4])
    px(img, 17, 24, steel[3])
    px(img, 22, 18, steel[3])

    # 3c. Draw the 3 wooden spokes (12:00 up, ~7:30 down-left, ~4:30 down-right)
    # Spoke 1: Straight up (x=11..15, y=10..13)
    for y in range(10, 14):
        px(img, 11, y, wood[0])
        px(img, 12, y, cedar[4])
        px(img, 13, y, wood[4])
        px(img, 14, y, wood[2])
        px(img, 15, y, wood[0])
    # Cast shadow on rock next to upper spoke
    vline(img, 10, 11, 15, pave[0])
    vline(img, 16, 11, 15, pave[0])

    # Spoke 2: Down-left (explicit pixel art 45-deg beam with 3D underside)
    spoke_left = [
        (17, [(9, wood[0]), (10, cedar[4])]),
        (18, [(8, wood[0]), (9, cedar[5]), (10, wood[4]), (11, wood[0])]),
        (19, [(7, wood[0]), (8, cedar[4]), (9, wood[4]), (10, wood[2]), (11, wood[0])]),
        (20, [(6, wood[0]), (7, cedar[4]), (8, wood[4]), (9, wood[2]), (10, wood[0])]),
        (21, [(6, cedar[4]), (7, wood[4]), (8, wood[2]), (9, wood[0])]),
        (22, [(7, wood[3]), (8, wood[1]), (9, wood[0])]),
    ]
    for y, row in spoke_left:
        for x, c in row:
            px(img, x, y, c)

    # Spoke 3: Down-right (mirrored around x=13, shaded slightly darker on right)
    spoke_right = [
        (17, [(16, cedar[3]), (17, wood[0])]),
        (18, [(15, wood[0]), (16, cedar[4]), (17, wood[3]), (18, wood[0])]),
        (19, [(15, wood[0]), (16, cedar[4]), (17, wood[3]), (18, wood[1]), (19, wood[0])]),
        (20, [(16, wood[0]), (17, cedar[3]), (18, wood[3]), (19, wood[1]), (20, wood[0])]),
        (21, [(17, wood[0]), (18, wood[4]), (19, wood[2]), (20, wood[1])]),
        (22, [(17, wood[0]), (18, wood[2]), (19, wood[3])]),
    ]
    for y, row in spoke_right:
        for x, c in row:
            px(img, x, y, c)

    # Ensure the single open triangle below the hub (y=19..22 between the lower spokes) is pure alpha=0
    open_triangle = [
        (19, 12, 14),
        (20, 11, 15),
        (21, 10, 16),
        (22, 10, 16),
    ]
    for y, x1, x2 in open_triangle:
        hline(img, x1, x2, y, TRANSPARENT)
    # Clean inner rim outline at base of the open triangle
    hline(img, 10, 16, 23, wood[0])

    # 3d. Central iron-banded wooden hub (x=10..16, y=13..18)
    hline(img, 12, 14, 13, steel[0])
    hline(img, 11, 15, 14, steel[0])
    hline(img, 12, 14, 14, steel[4])
    for y in (15, 16):
        px(img, 10, y, steel[0])
        px(img, 11, y, cedar[5] if y == 15 else cedar[4])
        px(img, 12, y, wood[4])
        px(img, 13, y, dwood[0])  # dark axle mortise center
        px(img, 14, y, wood[3])
        px(img, 15, y, steel[2])
        px(img, 16, y, steel[0])
    px(img, 11, 17, steel[0])
    px(img, 12, 17, wood[3])
    px(img, 13, 17, wood[2])
    px(img, 14, 17, wood[1])
    px(img, 15, 17, steel[0])
    hline(img, 12, 14, 18, wood[0])

    # 4. Scalloped white calcite/dripstone crust coating the upper rim
    # Upper mineral cap (3/4 top surface + thick rounded lobes overhanging upper rim)
    crust_rows = [
        (5, 10, 16, [white[0], white[5], white[6], white[6], white[5], cream[5], white[0]]),
        (6, 7, 19, [white[0], white[5], white[6], white[6], white[6], white[5], white[5], cream[5], white[5], white[4], white[4], white[3], white[0]]),
        (7, 5, 21, [white[0], white[5], white[6], white[6], white[5], white[5], white[4], white[5], white[5], white[4], white[4], white[4], white[3], white[3], white[2], white[2], white[0]]),
        (8, 4, 22, [white[0], white[5], white[6], white[5], white[4], white[3], white[4], white[5], white[4], white[3], white[4], white[5], white[4], white[3], white[4], white[3], white[2], white[1], white[0]]),
        (9, 3, 23, [white[0], white[4], white[5], white[4], white[2], white[1], white[3], white[4], white[3], white[1], white[3], white[4], white[3], white[1], white[3], white[4], white[2], white[1], white[2], white[1], white[0]]),
    ]
    for y, x_start, x_end, cols in crust_rows:
        for i, x in enumerate(range(x_start, x_end + 1)):
            px(img, x, y, cols[i])

    # Six distinct overhanging rounded scallops along the upper rim arc + top of 12-o'clock spoke
    # Lobe 1 (far left rim: x=3..5, y=10..13)
    px(img, 2, 11, white[0])
    px(img, 2, 12, white[0])
    for y, cols in [
        (10, [white[0], white[5], white[4], white[2]]),
        (11, [white[5], white[4], white[3], white[0]]),
        (12, [white[4], white[3], white[1]]),
        (13, [white[0], white[0]]),
    ]:
        for i, c in enumerate(cols):
            px(img, 3 + i, y, c)

    # Lobe 2 (upper-left rim: x=6..8, y=10..12)
    hline(img, 6, 8, 10, white[4])
    px(img, 6, 10, white[5])
    px(img, 6, 11, white[3])
    px(img, 7, 11, white[2])
    px(img, 8, 11, white[0])
    px(img, 6, 12, white[0])
    px(img, 7, 12, white[0])

    # Lobe 3 (left-crown: x=9..11, y=10..11)
    px(img, 9, 10, white[4])
    px(img, 10, 10, white[3])
    px(img, 11, 10, white[1])
    hline(img, 9, 11, 11, white[0])

    # Lobe 4 (center crown draping onto 12-o'clock spoke: x=12..14, y=10..12)
    px(img, 12, 10, white[5])
    px(img, 13, 10, white[4])
    px(img, 14, 10, white[2])
    px(img, 12, 11, white[3])
    px(img, 13, 11, white[2])
    px(img, 14, 11, white[0])
    px(img, 12, 12, white[0])
    px(img, 13, 12, white[0])

    # Lobe 5 (upper-right rim: x=16..18, y=10..12)
    px(img, 15, 10, white[0])
    px(img, 16, 10, white[4])
    px(img, 17, 10, white[3])
    px(img, 18, 10, white[2])
    px(img, 16, 11, white[2])
    px(img, 17, 11, white[1])
    px(img, 18, 11, white[0])
    px(img, 16, 12, white[0])
    px(img, 17, 12, white[0])

    # Lobe 6 (far right rim: x=19..23, y=10..14)
    for y, x0, cols in [
        (10, 19, [white[1], white[3], white[3], white[2], white[1], white[0]]),
        (11, 19, [white[0], white[2], white[3], white[2], white[1], white[0]]),
        (12, 20, [white[0], white[2], white[2], white[1], white[0]]),
        (13, 21, [white[0], white[1], white[1], white[0]]),
        (14, 22, [white[0], white[0]]),
    ]:
        for i, c in enumerate(cols):
            px(img, x0 + i, y, c)

    return img


def draw_guardroom_footlocker_seat() -> Image.Image:
    """48x32: A broad iron-bound locker has its split lid folded into a short upright backrest,
    leaving a flat seat in front and two oversized latches below."""
    img = Image.new("RGBA", (48, 32), TRANSPARENT)
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    steel = PAL["steel"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    cream = PAL["cream"]

    # 1. Soft ground contact shadow under locker feet and recessed base
    hline(img, 3, 44, 29, asphalt[0])
    hline(img, 4, 43, 29, ink[0])
    hline(img, 3, 10, 30, asphalt[0])
    hline(img, 37, 44, 30, asphalt[0])
    hline(img, 9, 38, 28, ink[0])

    # 2. Short upright backrest (split lid folded upright at rear: x=4..43, y=2..11)
    # 2a. Top thickness plane of the folded lid (y=2..4)
    hline(img, 8, 21, 2, wood[0])
    hline(img, 26, 39, 2, wood[0])
    for sx1, sx2 in ((4, 7), (22, 25), (40, 43)):
        hline(img, sx1, sx2, 2, steel[0])
        hline(img, sx1, sx2, 3, steel[5] if sx1 < 30 else steel[4])
        hline(img, sx1, sx2, 4, steel[4] if sx1 < 30 else steel[3])

    # Wooden double-layer folded top edge (y=3..4) showing split-fold seam
    hline(img, 8, 21, 3, cedar[4])
    hline(img, 26, 39, 3, cedar[3])
    hline(img, 8, 21, 4, cedar[5])
    hline(img, 26, 39, 4, cedar[4])
    # Subtle center fold line along y=3..4 edge
    for x in range(9, 21, 2):
        px(img, x, 3, wood[3])
    for x in range(27, 39, 2):
        px(img, x, 3, wood[3])
    vline(img, 4, 2, 11, steel[0])
    vline(img, 43, 2, 11, steel[0])

    # 2b. Upright backrest front face (y=5..10)
    # Front-top crease bevel at y=5
    hline(img, 8, 21, 5, wood[1])
    hline(img, 26, 39, 5, wood[1])
    for sx1, sx2 in ((5, 7), (22, 25), (40, 42)):
        hline(img, sx1, sx2, 5, steel[2])

    # Recessed wooden panels on backrest front (x=8..21 and x=26..39, y=6..10)
    for px1, px2, is_left in ((8, 21, True), (26, 39, False)):
        rect(img, px1, 6, px2, 10, cedar[3] if is_left else wood[5])
        hline(img, px1, px2, 6, wood[2])  # top inner shadow
        vline(img, px1, 6, 10, wood[2])   # left inner shadow
        hline(img, px1 + 1, px2, 8, wood[3])  # plank joint
        hline(img, px1 + 1, px2, 9, cedar[4] if is_left else cedar[3])
        hline(img, px1 + 1, px2, 10, wood[3])

    # Vertical iron reinforcing straps on backrest (left x=4..7, center x=22..25, right x=40..43)
    for sx1, hi, mid, sh in (
        (4, steel[4], steel[3], steel[1]),
        (22, steel[4], steel[2], steel[1]),
        (40, steel[3], steel[2], steel[1]),
    ):
        vline(img, sx1, 3, 10, steel[0])
        vline(img, sx1 + 1, 6, 10, hi)
        vline(img, sx1 + 2, 6, 10, mid)
        vline(img, sx1 + 3, 3, 10, steel[0] if sx1 == 40 else sh)
        if sx1 != 40:
            vline(img, sx1 + 3, 5, 10, steel[0])
        px(img, sx1 + 1, 7, steel[6])
        px(img, sx1 + 1, 9, steel[5])

    # 2c. Fold hinge seam at base of upright backrest (y=11)
    hline(img, 3, 44, 11, wood[0])
    for hx1, hx2 in ((4, 7), (11, 14), (17, 19), (22, 25), (28, 30), (33, 36), (40, 43)):
        hline(img, hx1, hx2, 11, steel[1])
        px(img, hx1 + 1, 11, steel[4])
        if hx2 - hx1 >= 2:
            px(img, hx1 + 2, 11, steel[3])

    # 3. Flat seat in front (3/4 top plane: x=3..44, y=12..18)
    # Iron side trim rails along left (x=3..6) and right (x=41..44) of the seat
    for y in range(12, 18):
        px(img, 3, y, steel[0])
        px(img, 4, y, steel[5])
        px(img, 5, y, steel[4])
        px(img, 6, y, steel[2])
        px(img, 41, y, steel[2])
        px(img, 42, y, steel[4])
        px(img, 43, y, steel[3])
        px(img, 44, y, steel[0])
    px(img, 5, 13, steel[6])
    px(img, 5, 16, steel[6])
    px(img, 42, 13, steel[5])
    px(img, 42, 16, steel[5])

    # Flat wooden seat planks (x=7..40, y=12..17) shaded top-left to right
    hline(img, 7, 40, 12, wood[4])  # subtle ambient shadow under backrest
    for y in (13, 14, 16):
        for x in range(7, 41):
            if x < 24:
                c = cedar[5] if y == 16 else cedar[4]
            elif x < 34:
                c = cedar[4]
            else:
                c = cedar[3]
            px(img, x, y, c)
    # Plank seam across seat at y=15
    hline(img, 7, 40, 15, cedar[2])
    px(img, 23, 15, wood[3])
    px(img, 24, 15, wood[3])
    # Bright top-lit front bevel of the flat seat at y=17
    hline(img, 7, 29, 17, cedar[6])
    hline(img, 30, 40, 17, cedar[5])

    # Seat front overhang bullnose lip at y=18
    hline(img, 3, 7, 18, steel[1])
    px(img, 3, 18, steel[0])
    hline(img, 8, 39, 18, wood[2])
    hline(img, 40, 44, 18, steel[1])
    px(img, 44, 18, steel[0])

    # 4. Lower iron-bound chest body (x=3..44, y=19..28)
    # Recessed wooden chest front panels (x=8..21 and x=26..39, y=19..25)
    for px1, px2, is_left in ((8, 21, True), (26, 39, False)):
        hline(img, px1, px2, 19, wood[1])  # overhang shadow
        for y in range(20, 26):
            for x in range(px1, px2 + 1):
                if y == 23:
                    px(img, x, y, wood[1])
                else:
                    px(img, x, y, wood[4] if (is_left and x < 16) else (wood[3] if x < 34 else wood[2]))

    # Heavy iron corner posts (x=3..7, x=40..44), center iron band (x=22..25), and base frame (y=26..28)
    for y in range(19, 28):
        # Left iron corner binding
        px(img, 3, y, steel[0])
        px(img, 4, y, steel[4] if y > 19 else steel[2])
        px(img, 5, y, steel[3] if y > 19 else steel[1])
        px(img, 6, y, steel[2] if y > 19 else steel[1])
        px(img, 7, y, steel[0])
        # Center iron strap
        px(img, 22, y, steel[0])
        px(img, 23, y, steel[3] if y > 19 else steel[1])
        px(img, 24, y, steel[2] if y > 19 else steel[1])
        px(img, 25, y, steel[0])
        # Right iron corner binding
        px(img, 40, y, steel[0])
        px(img, 41, y, steel[3] if y > 19 else steel[1])
        px(img, 42, y, steel[2] if y > 19 else steel[1])
        px(img, 43, y, steel[1])
        px(img, 44, y, steel[0])

    # Bottom horizontal iron rail (y=26..27) and sturdy corner feet (y=28)
    hline(img, 4, 43, 26, steel[2])
    hline(img, 5, 21, 26, steel[3])
    hline(img, 3, 44, 27, steel[0])
    hline(img, 4, 7, 27, steel[2])
    hline(img, 40, 43, 27, steel[1])
    hline(img, 3, 8, 28, steel[0])
    hline(img, 39, 44, 28, steel[0])

    # Iron binding rivets on front face
    for rx, ry in ((5, 21), (5, 25), (23, 21), (23, 25), (42, 21), (42, 25)):
        px(img, rx, ry, steel[5])

    # 5. Two oversized latches mounted below the seat lip (x=11..18 and x=29..36, y=17..26)
    for lx in (11, 29):
        # Upper hinge block wrapping over the front edge of the seat (y=17..18)
        hline(img, lx + 1, lx + 6, 17, steel[0])
        px(img, lx + 1, 18, steel[0])
        px(img, lx + 2, 18, steel[6])
        px(img, lx + 3, 18, steel[5])
        px(img, lx + 4, 18, steel[5])
        px(img, lx + 5, 18, steel[4])
        px(img, lx + 6, 18, steel[0])

        # Broad dark-iron escutcheon lock-plate (x=lx..lx+7, y=19..25)
        rect(img, lx, 19, lx + 7, 25, steel[0])
        rect(img, lx + 1, 20, lx + 6, 24, steel[1])
        px(img, lx + 1, 20, steel[4])
        px(img, lx + 6, 20, steel[3])

        # Heavy raised central hasp bar & oversized horizontal locking toggle (y=19..26)
        for y in range(19, 26):
            px(img, lx + 2, y, steel[5])
            px(img, lx + 3, y, steel[4])
            px(img, lx + 4, y, steel[4] if y < 22 else steel[3])
            px(img, lx + 5, y, steel[2])

        # Chunky horizontal staple / toggle latch pin across y=22..23
        hline(img, lx + 1, lx + 6, 22, steel[0])
        px(img, lx + 1, 23, cream[5])
        px(img, lx + 2, 23, cream[6])
        px(img, lx + 3, 23, steel[0])  # staple slot
        px(img, lx + 4, 23, steel[0])
        px(img, lx + 5, 23, cream[4])
        px(img, lx + 6, 23, cream[3])

        # Bottom flared latch catch protruding to y=26
        px(img, lx + 2, 25, steel[5])
        px(img, lx + 3, 25, steel[6])
        px(img, lx + 4, 25, steel[4])
        px(img, lx + 5, 25, steel[2])
        hline(img, lx + 2, lx + 5, 26, steel[0])

    return img


def draw_miners_padded_crawl_board() -> Image.Image:
    """32x16: A low oval oak board rests on two skids, with twin rust-colored elbow pads
    at its broad end and a large handhold cut through the tapered nose."""
    img = Image.new("RGBA", (32, 16), TRANSPARENT)
    ink = PAL["ink"]
    asphalt = PAL["asphalt"]
    wood = PAL["wood"]
    cedar = PAL["cedar"]
    dwood = PAL["darkwood"]
    steel = PAL["steel"]
    brick = PAL["brick"]

    # 1. Soft ground contact shadows under the two skids (leaving open daylight gap between skids)
    hline(img, 5, 12, 14, asphalt[0])
    hline(img, 7, 10, 14, ink[0])
    hline(img, 15, 21, 14, asphalt[0])
    hline(img, 17, 19, 14, ink[0])

    # 2. Far-side tips of the two skids peeking behind the top edge of the board
    # Skid 1 far tip (x=6..10, y=0)
    px(img, 6, 0, dwood[0])
    hline(img, 7, 9, 0, dwood[3])
    px(img, 10, 0, dwood[0])
    # Skid 2 far tip (x=16..19, y=1)
    px(img, 16, 1, dwood[0])
    hline(img, 17, 18, 1, dwood[3])
    px(img, 19, 1, dwood[0])

    # 3. Low oval oak board (broad left end x=2..15 tapering to rounded right nose x=20..29)
    # Profile per x: (y_top_outline, y_front_rim, y_bottom_outline)
    board_profile = {
        2: (4, 6, 8),
        3: (2, 8, 10),
        4: (1, 9, 11),
        5: (1, 9, 11),
        6: (1, 9, 11),
        7: (1, 9, 11),
        8: (1, 9, 11),
        9: (1, 9, 11),
        10: (1, 9, 11),
        11: (1, 9, 11),
        12: (1, 9, 11),
        13: (1, 9, 11),
        14: (2, 8, 10),
        15: (2, 8, 10),
        16: (2, 8, 10),
        17: (2, 8, 10),
        18: (2, 8, 10),
        19: (3, 8, 10),
        20: (3, 7, 9),
        21: (3, 7, 9),
        22: (3, 7, 9),
        23: (3, 7, 9),
        24: (3, 7, 9),
        25: (3, 7, 9),
        26: (3, 7, 9),
        27: (4, 7, 9),
        28: (4, 6, 8),
        29: (5, 6, 7),
    }

    for x, (yt, y_rim, yb) in board_profile.items():
        for y in range(yt, yb + 1):
            if y == yt or y == yb or x == 2 or x == 29:
                px(img, x, y, wood[0])
            elif y <= y_rim:
                # Visible 3/4 top oak deck shaded top-left to right
                if y == y_rim and x < 24:
                    px(img, x, y, cedar[5] if x < 16 else cedar[4])
                elif x < 15:
                    px(img, x, y, cedar[5] if y <= 4 else cedar[4])
                elif x < 23:
                    px(img, x, y, cedar[4] if y <= 5 else cedar[3])
                else:
                    px(img, x, y, cedar[3])
            else:
                # Front vertical oak slab edge thickness
                px(img, x, y, wood[4] if x < 13 else (wood[3] if x < 22 else wood[2]))

    # Smooth oak outline transitions along tapered steps
    px(img, 3, 3, cedar[5])
    px(img, 14, 1, TRANSPARENT)
    px(img, 13, 2, cedar[5])
    px(img, 13, 10, wood[3])
    px(img, 27, 4, wood[0])
    px(img, 28, 4, wood[0])
    px(img, 28, 8, wood[0])

    # Subtle oak plank grain & iron skid-mounting bolt heads on mid deck
    hline(img, 13, 19, 5, cedar[3])
    hline(img, 14, 18, 7, wood[5])
    px(img, 17, 4, steel[5])
    px(img, 18, 4, steel[2])
    px(img, 17, 7, steel[4])
    px(img, 18, 7, steel[1])

    # 4. Twin rust-colored elbow pads at the broad end (x=5..12, upper y=2..4 & lower y=6..8)
    # Upper pad (y=2..4)
    hline(img, 6, 11, 2, brick[0])
    px(img, 5, 3, brick[0])
    px(img, 6, 3, brick[6])
    px(img, 7, 3, brick[5])
    px(img, 8, 3, brick[5])
    px(img, 9, 3, brick[4])
    px(img, 10, 3, brick[4])
    px(img, 11, 3, brick[3])
    px(img, 12, 3, brick[0])
    px(img, 5, 4, brick[0])
    hline(img, 6, 9, 4, brick[2])
    hline(img, 10, 11, 4, brick[1])
    px(img, 12, 4, brick[0])

    # Clear oak centerline strip at y=5 separating the twin pads
    hline(img, 4, 12, 5, cedar[4])
    px(img, 4, 5, cedar[5])

    # Lower pad (y=6..8)
    hline(img, 6, 11, 6, brick[0])
    px(img, 5, 7, brick[0])
    px(img, 6, 7, brick[6])
    px(img, 7, 7, brick[5])
    px(img, 8, 7, brick[5])
    px(img, 9, 7, brick[4])
    px(img, 10, 7, brick[4])
    px(img, 11, 7, brick[3])
    px(img, 12, 7, brick[0])
    px(img, 5, 8, brick[0])
    hline(img, 6, 9, 8, brick[2])
    hline(img, 10, 11, 8, brick[1])
    px(img, 12, 8, brick[0])

    # 5. Large handhold cut through the tapered nose (x=21..25, y=4..7)
    # Upper oak nose strap sits at y=4 (x=21..25 in cedar[4..5])
    hline(img, 21, 25, 4, cedar[4])
    px(img, 21, 4, cedar[5])
    # Inner vertical cut-wall of the oak board at top of the cutout (y=5) + open through-hole (y=6)
    px(img, 20, 5, wood[0])
    px(img, 21, 5, wood[2])
    px(img, 22, 5, wood[2])
    px(img, 23, 5, wood[1])
    px(img, 24, 5, wood[1])
    px(img, 25, 5, wood[0])

    px(img, 20, 6, wood[0])
    hline(img, 21, 24, 6, TRANSPARENT)  # genuine cut-through opening (alpha=0)
    px(img, 25, 6, wood[0])

    # Front oak grip bar closing the nose around the handhold (y=7..8)
    hline(img, 21, 25, 7, cedar[4])
    hline(img, 21, 24, 7, wood[0])  # crisp lower rim of cutout
    hline(img, 21, 26, 8, cedar[3])
    hline(img, 20, 26, 9, wood[0])
    # Solid rounded nose handle arch at x=26..28
    px(img, 26, 5, cedar[4])
    px(img, 27, 5, cedar[3])
    px(img, 26, 6, cedar[4])
    px(img, 27, 6, cedar[3])
    px(img, 28, 6, wood[3])
    px(img, 27, 7, wood[2])
    px(img, 27, 8, wood[0])

    # 6. Near ends of the two heavy iron-shod skids resting underneath the board
    # Skid 1 (under broad end: x=6..11, y=11..13)
    px(img, 6, 11, dwood[0])
    hline(img, 7, 10, 11, dwood[4])
    px(img, 11, 11, dwood[0])

    px(img, 6, 12, steel[0])
    px(img, 7, 12, steel[4])
    px(img, 8, 12, steel[3])
    px(img, 9, 12, steel[3])
    px(img, 10, 12, steel[2])
    px(img, 11, 12, steel[0])
    hline(img, 6, 11, 13, steel[0])

    # Skid 2 (under mid-forward section: x=16..20, y=10..13)
    px(img, 16, 10, dwood[0])
    hline(img, 17, 19, 10, dwood[4])
    px(img, 20, 10, dwood[0])

    px(img, 16, 11, dwood[0])
    px(img, 17, 11, dwood[3])
    px(img, 18, 11, dwood[3])
    px(img, 19, 11, dwood[2])
    px(img, 20, 11, dwood[0])

    px(img, 16, 12, steel[0])
    px(img, 17, 12, steel[4])
    px(img, 18, 12, steel[3])
    px(img, 19, 12, steel[2])
    px(img, 20, 12, steel[0])
    hline(img, 16, 20, 13, steel[0])

    return img


def main() -> None:
    random.seed(42)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python script.py <output_dir>")
    out_dir = sys.argv[1]
    os.makedirs(out_dir, exist_ok=True)

    sprites = [
        ("fa-dripstone-spoked-wheel", (32, 32), draw_dripstone_spoked_wheel()),
        ("fa-guardroom-footlocker-seat", (48, 32), draw_guardroom_footlocker_seat()),
        ("fa-miners-padded-crawl-board", (32, 16), draw_miners_padded_crawl_board()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(out_dir, f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()