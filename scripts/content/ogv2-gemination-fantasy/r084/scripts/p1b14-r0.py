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


def hex_to_rgba(hex_str: str) -> tuple[int, int, int, int]:
    h = hex_str.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16), 255)


RAMPS: dict[str, list[tuple[int, int, int, int]]] = {
    name: [hex_to_rgba(c) for c in cols] for name, cols in PALETTE.items()
}

VALID_RGB: set[tuple[int, int, int]] = {
    (c[0], c[1], c[2]) for cols in RAMPS.values() for c in cols
}


def col(ramp: str, idx: int) -> tuple[int, int, int, int]:
    return RAMPS[ramp][idx]


def put_px(img: Image.Image, x: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    w, h = img.size
    if 0 <= x < w and 0 <= y < h:
        img.putpixel((x, y), rgba)


def hspan(img: Image.Image, x0: int, x1: int, y: int, rgba: tuple[int, int, int, int]) -> None:
    for x in range(x0, x1 + 1):
        put_px(img, x, y, rgba)


def vspan(img: Image.Image, x: int, y0: int, y1: int, rgba: tuple[int, int, int, int]) -> None:
    for y in range(y0, y1 + 1):
        put_px(img, x, y, rgba)


def fill_rect(
    img: Image.Image, x0: int, y0: int, x1: int, y1: int, rgba: tuple[int, int, int, int]
) -> None:
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put_px(img, x, y, rgba)


def fill_oval_shadow(
    img: Image.Image,
    cx: float,
    cy: float,
    rx: float,
    ry: float,
    outer_rgba: tuple[int, int, int, int],
    inner_rgba: tuple[int, int, int, int],
) -> None:
    w, h = img.size
    for y in range(h):
        for x in range(w):
            nx = (x - cx) / rx
            ny = (y - cy) / ry
            d2 = nx * nx + ny * ny
            if d2 <= 0.55:
                put_px(img, x, y, inner_rgba)
            elif d2 <= 1.0:
                put_px(img, x, y, outer_rgba)


def draw_winter_skate_cello() -> Image.Image:
    """32x48: Honey-brown double bass in a blue wooden cradle with a curved silver skate blade."""
    img = Image.new("RGBA", (32, 48), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)

    # 1. Ground contact shadow under cradle and skate blade
    fill_oval_shadow(img, 15.5, 43.8, 13.0, 2.7, col("asphalt", 1), col("asphalt", 0))
    hspan(img, 9, 22, 46, col("asphalt", 1))
    hspan(img, 11, 20, 45, col("asphalt", 0))

    # 2. Blue wooden cradle - back cross-beam & inner lower support rail (3/4 top-down planes)
    # Back top crossbar (y=25..29) behind double bass
    hspan(img, 6, 25, 25, col("blue", 0))
    hspan(img, 5, 26, 26, col("blue", 4))
    put_px(img, 5, 26, col("blue", 0))
    put_px(img, 26, 26, col("blue", 0))
    hspan(img, 6, 15, 26, col("blue", 5))
    fill_rect(img, 6, 27, 25, 28, col("blue", 4))
    hspan(img, 18, 25, 28, col("blue", 3))
    hspan(img, 6, 25, 29, col("blue", 2))
    hspan(img, 6, 25, 30, col("blue", 1))

    # Recessed rear brace connecting left & right cradle runners behind the skate blade
    hspan(img, 8, 23, 35, col("blue", 0))
    hspan(img, 8, 23, 36, col("blue", 3))
    hspan(img, 8, 23, 37, col("blue", 2))
    hspan(img, 8, 23, 38, col("blue", 1))
    hspan(img, 8, 23, 39, col("blue", 0))

    # 3. Double bass body - 3/4 top-down rib depth & broad arched honey-brown belly
    # Row table for front soundboard (x_left, x_right) and 3D right side rib wall (x_rib_right)
    # Upper bout (y=11..18), C-bout waist (y=19..22), broad lower belly (y=23..38)
    body_rows: dict[int, tuple[int, int, int]] = {
        11: (13, 18, 19),
        12: (11, 19, 20),
        13: (10, 20, 21),
        14: (9, 20, 22),
        15: (9, 20, 22),
        16: (9, 20, 22),
        17: (9, 20, 22),
        18: (10, 19, 21),
        19: (11, 18, 20),
        20: (11, 18, 20),
        21: (11, 18, 20),
        22: (10, 19, 21),
        23: (9, 20, 22),
        24: (8, 21, 23),
        25: (7, 22, 24),
        26: (7, 22, 24),
        27: (7, 22, 24),
        28: (7, 22, 24),
        29: (7, 22, 24),
        30: (7, 22, 24),
        31: (7, 22, 24),
        32: (7, 22, 24),
        33: (7, 22, 24),
        34: (8, 21, 23),
        35: (8, 21, 23),
        36: (9, 20, 22),
        37: (11, 19, 20),
        38: (13, 17, 18),
    }

    # 3/4 Top rib planes visible above sloping upper shoulders (y=9..12) and lower bout hips (y=21..24)
    shoulder_top = {
        9: (13, 18),
        10: (11, 20),
        11: (10, 21),
        12: (9, 21),
    }
    for y, (xl, xr) in shoulder_top.items():
        for x in range(xl, xr + 1):
            if y == 9 or x == xl or x == xr:
                put_px(img, x, y, col("floorwood", 0))
            elif x <= 14:
                put_px(img, x, y, col("floorwood", 5))
            elif x <= 18:
                put_px(img, x, y, col("floorwood", 4))
            else:
                put_px(img, x, y, col("floorwood", 3))

    hip_top = {
        21: (9, 22),
        22: (8, 23),
        23: (7, 23),
    }
    for y, (xl, xr) in hip_top.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 21:
                put_px(img, x, y, col("floorwood", 0))
            elif x < 12:
                put_px(img, x, y, col("floorwood", 5))
            else:
                put_px(img, x, y, col("floorwood", 3))

    # Paint right-side 3D rib thickness and honey-brown arched soundboard
    for y, (xl, xr, xrib) in body_rows.items():
        # Right 3D rib wall
        for x in range(xr + 1, xrib + 1):
            if x == xrib or y in (11, 38):
                put_px(img, x, y, col("floorwood", 0))
            elif x == xr + 1:
                put_px(img, x, y, col("floorwood", 2))
            else:
                put_px(img, x, y, col("floorwood", 1))

        # Front soundboard face with top-left honey-maple lighting & arched belly volume
        for x in range(xl, xr + 1):
            is_border = (
                x == xl
                or x == xr
                or y == 11
                or y == 38
                or (y - 1 in body_rows and (x < body_rows[y - 1][0] or x > body_rows[y - 1][1]))
                or (y + 1 in body_rows and (x < body_rows[y + 1][0] or x > body_rows[y + 1][1]))
            )
            if is_border:
                if x == xr and xrib > xr:
                    # Ridge between front face and darker right rib
                    put_px(img, x, y, col("floorwood", 2))
                elif y <= 13 and xl < x < xr:
                    # Bright front rim meeting the 3/4 top shoulder plane
                    put_px(img, x, y, col("cedar", 6))
                elif y in (23, 24) and (x <= 10 or x >= 19) and xl < x < xr:
                    put_px(img, x, y, col("floorwood", 5))
                else:
                    put_px(img, x, y, col("floorwood", 0))
            else:
                # Smooth arched honey shading from top-left highlight to lower-right amber
                light_score = (16 - x) * 1.1 + (26 - y) * 0.45
                # Extra arched belly highlight on upper-left & left-center lower bout
                if (10 <= x <= 13 and 13 <= y <= 17) or (8 <= x <= 12 and 25 <= y <= 30):
                    put_px(img, x, y, col("cedar", 6) if (x + y) % 3 == 0 else col("floorwood", 5))
                elif light_score > 4.5:
                    put_px(img, x, y, col("floorwood", 5))
                elif light_score > -0.5:
                    put_px(img, x, y, col("floorwood", 4))
                elif light_score > -5.5:
                    put_px(img, x, y, col("floorwood", 3))
                else:
                    put_px(img, x, y, col("floorwood", 2))

    # Subtle warm wood grain lines on the broad honey belly
    for gy in (15, 26, 28, 30, 32, 34):
        put_px(img, 12, gy, col("floorwood", 4))
        put_px(img, 18, gy, col("floorwood", 2))

    # Classic F-holes flanking the bridge on the belly
    # Left F-hole
    put_px(img, 11, 24, col("darkwood", 0))
    vspan(img, 10, 25, 28, col("darkwood", 0))
    put_px(img, 11, 26, col("floorwood", 1))
    put_px(img, 9, 29, col("darkwood", 0))
    put_px(img, 10, 29, col("darkwood", 0))
    # Right F-hole
    put_px(img, 19, 24, col("darkwood", 0))
    vspan(img, 19, 25, 28, col("darkwood", 0))
    put_px(img, 18, 26, col("floorwood", 1))
    put_px(img, 18, 29, col("darkwood", 0))
    put_px(img, 19, 29, col("darkwood", 0))

    # 4. Scroll, pegbox, tuning pegs, neck, fingerboard, bridge, tailpiece & strings
    # Carved wooden scroll at top (y=1..3) with 3/4 top highlight
    hspan(img, 14, 17, 1, col("floorwood", 0))
    put_px(img, 13, 2, col("floorwood", 0))
    put_px(img, 14, 2, col("cedar", 6))
    put_px(img, 15, 2, col("floorwood", 5))
    put_px(img, 16, 2, col("floorwood", 4))
    put_px(img, 17, 2, col("floorwood", 2))
    put_px(img, 18, 2, col("floorwood", 0))

    # Pegbox (y=3..6)
    for y in range(3, 7):
        put_px(img, 13, y, col("floorwood", 0))
        put_px(img, 14, y, col("floorwood", 4))
        put_px(img, 15, y, col("darkwood", 0))
        put_px(img, 16, y, col("darkwood", 1))
        put_px(img, 17, y, col("floorwood", 2))
        put_px(img, 18, y, col("floorwood", 0))

    # Four tuning pegs sticking out left & right
    for py in (3, 5):
        put_px(img, 11, py, col("floorwood", 5))
        put_px(img, 12, py, col("steel", 5))
        put_px(img, 11, py + 1, col("floorwood", 0))
        put_px(img, 19, py, col("steel", 3))
        put_px(img, 20, py, col("floorwood", 3))
        put_px(img, 20, py + 1, col("floorwood", 0))

    # Neck & ebony fingerboard (y=7..22)
    for y in range(7, 23):
        if y <= 11:
            put_px(img, 13, y, col("floorwood", 3))
            put_px(img, 18, y, col("floorwood", 0))
        put_px(img, 14, y, col("darkwood", 3))
        put_px(img, 15, y, col("darkwood", 2))
        put_px(img, 16, y, col("darkwood", 1))
        put_px(img, 17, y, col("darkwood", 0))
    hspan(img, 14, 17, 7, col("cream", 5))  # Bone nut

    # Projecting 3D maple bridge (y=26..28) + cast shadow on belly
    hspan(img, 13, 17, 26, col("cream", 6))
    hspan(img, 12, 17, 27, col("cedar", 5))
    put_px(img, 12, 28, col("cedar", 4))
    put_px(img, 13, 28, col("cedar", 3))
    put_px(img, 16, 28, col("cedar", 3))
    put_px(img, 17, 28, col("cedar", 2))
    hspan(img, 13, 18, 29, col("floorwood", 1))

    # Ebony tailpiece (y=31..37)
    for y in range(31, 37):
        if y <= 33:
            put_px(img, 13, y, col("darkwood", 0))
            put_px(img, 14, y, col("darkwood", 3))
            put_px(img, 15, y, col("darkwood", 2))
            put_px(img, 16, y, col("darkwood", 1))
            put_px(img, 17, y, col("darkwood", 0))
        else:
            put_px(img, 14, y, col("darkwood", 0))
            put_px(img, 15, y, col("darkwood", 2))
            put_px(img, 16, y, col("darkwood", 0))
    hspan(img, 14, 16, 37, col("darkwood", 0))

    # Gleaming silver strings from nut over fingerboard & bridge to tailpiece
    for y in range(8, 31):
        if y == 26:
            continue
        c_left = col("steel", 6) if y % 2 == 0 else col("steel", 5)
        c_right = col("steel", 5) if y % 2 == 0 else col("steel", 4)
        put_px(img, 14, y, c_left)
        put_px(img, 16, y, c_right)

    # 5. Blue wooden cradle - sturdy left & right 3/4 side arms and front posts
    # Left cradle arm: 3/4 top plane (x=3..8, y=27..36) + front vertical face (y=37..43)
    fill_rect(img, 4, 27, 7, 36, col("blue", 4))
    vspan(img, 3, 27, 43, col("blue", 0))
    hspan(img, 4, 7, 27, col("blue", 0))
    vspan(img, 4, 28, 35, col("blue", 5))
    hspan(img, 4, 7, 36, col("blue", 5))
    # Inner contour gripping left curve of double bass lower belly
    vspan(img, 8, 28, 34, col("blue", 0))
    vspan(img, 8, 35, 43, col("blue", 0))
    # Left front vertical face (y=37..43)
    fill_rect(img, 4, 37, 7, 42, col("blue", 3))
    vspan(img, 4, 37, 41, col("blue", 4))
    hspan(img, 4, 7, 42, col("blue", 2))
    hspan(img, 4, 7, 43, col("blue", 0))
    put_px(img, 6, 39, col("blue", 5))  # Wooden dowel pin detail
    put_px(img, 6, 40, col("blue", 1))

    # Right cradle arm: 3/4 top plane (x=23..28, y=27..36) + front vertical face (y=37..43)
    fill_rect(img, 24, 27, 27, 36, col("blue", 4))
    vspan(img, 28, 27, 43, col("blue", 0))
    hspan(img, 24, 27, 27, col("blue", 0))
    vspan(img, 27, 28, 35, col("blue", 3))
    hspan(img, 24, 27, 36, col("blue", 5))
    vspan(img, 23, 28, 43, col("blue", 0))
    # Right front vertical face (shaded darker from top-left light)
    fill_rect(img, 24, 37, 27, 42, col("blue", 2))
    vspan(img, 24, 37, 41, col("blue", 3))
    hspan(img, 24, 27, 42, col("blue", 1))
    hspan(img, 24, 27, 43, col("blue", 0))
    put_px(img, 25, 39, col("blue", 4))
    put_px(img, 25, 40, col("blue", 1))

    # 6. Single curved silver skate blade running beneath the instrument's broad belly
    # Mounting sole plate & two silver stanchions under the belly (y=38..42)
    hspan(img, 12, 19, 38, col("steel", 0))
    hspan(img, 12, 19, 39, col("steel", 5))
    put_px(img, 11, 39, col("steel", 0))
    put_px(img, 20, 39, col("steel", 0))

    # Front-left & rear-right stanchion posts
    for sy in range(40, 43):
        put_px(img, 12, sy, col("steel", 0))
        put_px(img, 13, sy, col("steel", 5))
        put_px(img, 14, sy, col("steel", 0))

        put_px(img, 17, sy, col("steel", 0))
        put_px(img, 18, sy, col("steel", 4))
        put_px(img, 19, sy, col("steel", 0))

    # Curved silver skate runner: curls up at front-left toe (x=9..11, y=39..43),
    # sweeps smoothly beneath the broad belly (x=11..20, y=43..45), kicks up at heel (x=21..22, y=42..44)
    # Dark steel outline envelope first
    blade_outline = [
        (8, 39), (9, 38), (10, 39), (8, 40), (8, 41), (9, 42), (10, 43),
        (10, 41), (11, 42),
        (11, 45), (12, 45), (13, 46), (14, 46), (15, 46), (16, 46), (17, 46), (18, 46), (19, 45), (20, 45),
        (15, 42), (16, 42), (20, 42), (21, 41), (22, 41), (23, 42), (22, 43), (21, 44),
    ]
    for bx, by in blade_outline:
        put_px(img, bx, by, col("steel", 0))

    # Bright silver & specular cool-white blade body
    # Upturned curved front toe scroll
    put_px(img, 9, 39, col("coolwhite", 5))
    put_px(img, 9, 40, col("coolwhite", 5))
    put_px(img, 9, 41, col("steel", 6))
    put_px(img, 10, 40, col("steel", 5))
    put_px(img, 10, 42, col("coolwhite", 5))
    put_px(img, 11, 43, col("steel", 6))
    put_px(img, 11, 44, col("coolwhite", 5))

    # Main sweeping curved runner belly
    for bx in range(12, 20):
        put_px(img, bx, 43, col("steel", 5) if bx < 17 else col("steel", 4))
        put_px(img, bx, 44, col("steel", 6) if bx < 18 else col("steel", 5))
    for bx in range(13, 19):
        put_px(img, bx, 45, col("coolwhite", 5) if bx <= 16 else col("steel", 6))

    # Curved upturned heel tip
    put_px(img, 20, 43, col("steel", 4))
    put_px(img, 20, 44, col("steel", 6))
    put_px(img, 21, 42, col("steel", 5))
    put_px(img, 21, 43, col("steel", 6))
    put_px(img, 22, 42, col("steel", 5))

    return img


def draw_ice_cube_armchair() -> Image.Image:
    """32x32: Armchair cut from one blue ice cube, recessed seat between thick square arms, red wool pad."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Opaque contact shadow beneath the monolithic ice block
    fill_oval_shadow(img, 15.5, 28.5, 13.2, 2.2, col("glass", 0), col("asphalt", 0))
    hspan(img, 4, 27, 29, col("glass", 0))
    hspan(img, 6, 25, 30, col("asphalt", 0))

    # 2. Outer silhouette of the single carved blue ice cube (x=3..28, y=2..28) with chamfered cube corners
    for y in range(2, 29):
        for x in range(3, 29):
            if (x in (3, 28) and y in (2, 28)):
                continue
            put_px(img, x, y, col("glass", 0))

    # Upper-left outer outline slightly lighter dark-ice (#162a4a) for icy glow
    hspan(img, 4, 20, 2, col("glass", 1))
    vspan(img, 3, 3, 22, col("glass", 1))

    # 3. Backrest 3/4 top plane (x=4..27, y=3..7) - spans full cube width
    for y in range(3, 8):
        for x in range(4, 28):
            if x <= 14:
                put_px(img, x, y, col("glass", 5))
            elif x <= 22:
                put_px(img, x, y, col("glass", 5) if y <= 5 else col("glass", 4))
            else:
                put_px(img, x, y, col("glass", 4))

    # Frosty specular highlights & diagonal ice sheen on backrest top plane
    hspan(img, 4, 19, 3, col("coolwhite", 5))
    hspan(img, 20, 26, 3, col("glass", 6))
    vspan(img, 4, 3, 7, col("coolwhite", 5))
    hspan(img, 4, 22, 7, col("coolwhite", 5))
    hspan(img, 23, 27, 7, col("glass", 6))
    for i in range(4):
        put_px(img, 9 + i, 6 - (i // 2), col("glass", 6))
        put_px(img, 14 + i, 6 - (i // 2), col("glass", 6))

    # 4. Step down from backrest onto thick square arms (y=8..9 on left x=4..9 & right x=22..27)
    #    and taller inner vertical backrest face (x=10..21, y=8..13)
    for x in list(range(4, 10)) + list(range(22, 28)):
        put_px(img, x, 8, col("glass", 4) if x < 16 else col("glass", 3))
        put_px(img, x, 9, col("glass", 3) if x < 16 else col("glass", 2))
    vspan(img, 4, 8, 9, col("glass", 5))

    # Inner backrest front vertical face (x=10..21, y=8..13) above recessed seat
    for y in range(8, 14):
        for x in range(10, 22):
            if x == 10:
                put_px(img, x, y, col("glass", 2))  # Left inner vertical crease
            elif x == 21:
                put_px(img, x, y, col("glass", 5))  # Right inner corner catching top-left light
            elif y == 13:
                put_px(img, x, y, col("glass", 2))  # Seat back crease
            else:
                base = col("glass", 4) if (x + y) % 5 != 0 else col("blue", 4)
                put_px(img, x, y, base)
    # Diagonal icy refraction glint across backrest inner face
    put_px(img, 13, 9, col("glass", 6))
    put_px(img, 14, 10, col("glass", 6))
    put_px(img, 15, 11, col("glass", 5))
    put_px(img, 17, 9, col("glass", 5))
    put_px(img, 18, 10, col("glass", 5))

    # 5. Two thick square arms - 3/4 top planes (y=10..17, left x=4..9, right x=22..27)
    for y in range(10, 18):
        for x in range(4, 10):
            put_px(img, x, y, col("glass", 5) if x <= 7 else col("glass", 6))
        for x in range(22, 28):
            put_px(img, x, y, col("glass", 5) if x <= 25 else col("glass", 4))

    # Crisp icy bevel highlights around both thick square arms
    hspan(img, 4, 9, 10, col("glass", 6))
    vspan(img, 4, 10, 17, col("coolwhite", 5))
    vspan(img, 9, 10, 17, col("coolwhite", 5))
    hspan(img, 4, 9, 17, col("coolwhite", 5))

    hspan(img, 22, 27, 10, col("glass", 6))
    vspan(img, 22, 10, 17, col("coolwhite", 5))
    hspan(img, 22, 26, 17, col("glass", 6))
    put_px(img, 27, 17, col("glass", 5))

    # Inner vertical arm side walls dropping down into the recessed seat (y=10..17)
    vspan(img, 10, 10, 17, col("glass", 2))  # Left arm inner wall (in shadow)
    vspan(img, 21, 10, 17, col("glass", 5))  # Right arm inner wall (lit by top-left light)
    vspan(img, 21, 15, 17, col("glass", 4))

    # Exposed recessed ice seat floor flanking the wool pad (y=14..18)
    for y in range(14, 18):
        put_px(img, 10, y, col("glass", 2))
        put_px(img, 20, y, col("glass", 4))
    put_px(img, 10, 18, col("glass", 6))
    put_px(img, 21, 18, col("glass", 6))

    # 6. Monolithic solid blue ice cube front vertical face (x=4..27, y=18..27)
    for y in range(18, 28):
        for x in range(4, 28):
            # Top-left to bottom-right translucent icy gradient
            score = (16 - x) * 0.8 + (23 - y) * 1.1
            if score > 8.5:
                c = col("glass", 5)
            elif score > 3.5:
                c = col("glass", 4)
            elif score > -2.5:
                c = col("glass", 3)
            elif score > -7.5:
                c = col("blue", 2) if (x + y) % 3 == 0 else col("glass", 2)
            else:
                c = col("glass", 1)
            put_px(img, x, y, c)

    # Frosty outer cube bevels & internal translucent ice refraction lines on front face
    vspan(img, 4, 18, 26, col("glass", 5))
    put_px(img, 4, 27, col("glass", 4))
    hspan(img, 5, 15, 27, col("glass", 2))
    hspan(img, 16, 27, 27, col("glass", 1))
    vspan(img, 27, 18, 27, col("glass", 1))

    # Diagonal crystal reflection streaks on left & right solid ice columns + inner frost glow
    for d in range(4):
        put_px(img, 5 + d, 19 + d, col("glass", 6) if d < 2 else col("glass", 5))
        put_px(img, 6 + d, 19 + d, col("glass", 5))
        put_px(img, 23 + min(d, 3), 19 + d, col("glass", 5) if d < 2 else col("glass", 4))
    hspan(img, 6, 9, 25, col("blue", 4))
    hspan(img, 13, 18, 26, col("glass", 4))
    put_px(img, 14, 26, col("glass", 5))

    # 7. Red wool pad lying in the recessed seat (y=14..17) and folded over the front lip (y=18..23)
    # Cast shadow of the hanging wool flap onto the front ice face
    hspan(img, 12, 21, 24, col("glass", 1))
    vspan(img, 21, 19, 24, col("glass", 1))

    # Top seat portion of red wool pad (x=11..20, y=14..17)
    hspan(img, 11, 20, 14, col("red", 0))
    for y in range(15, 18):
        put_px(img, 11, y, col("red", 0))
        put_px(img, 20, y, col("red", 0))
        for x in range(12, 20):
            if x == 12:
                # Subtle cast shadow from left ice arm onto wool
                put_px(img, x, y, col("red", 2))
            else:
                # Cozy knitted wool weave pattern
                put_px(img, x, y, col("red", 4) if (x + y) % 2 == 0 else col("red", 3))

    # Plush rounded fold rolling over the front lip (y=18)
    put_px(img, 11, 18, col("red", 0))
    put_px(img, 20, 18, col("red", 0))
    for x in range(12, 20):
        put_px(img, x, 18, col("red", 5) if x <= 16 else col("red", 4))

    # Front hanging flap of folded wool pad (x=11..20, y=19..23)
    for y in range(19, 23):
        put_px(img, 11, y, col("red", 0))
        put_px(img, 20, y, col("red", 0))
        for x in range(12, 20):
            if y == 22:
                # Stitched ribbed wool hem
                put_px(img, x, y, col("red", 1) if x % 2 == 0 else col("red", 3))
            elif x <= 15:
                put_px(img, x, y, col("red", 3) if (x + y) % 2 == 0 else col("red", 4))
            else:
                put_px(img, x, y, col("red", 2) if (x + y) % 2 == 0 else col("red", 3))
    hspan(img, 11, 20, 23, col("red", 0))

    return img


def stamp_citrus_slice(img: Image.Image, cx: int, cy: int, lit_boost: int) -> None:
    """Draws one 7x7 circular orange citrus wheel with peel rim, pith spokes, and juicy segments."""
    for dy in range(-3, 4):
        for dx in range(-3, 4):
            r2 = dx * dx + dy * dy
            if r2 > 10:
                continue
            px, py = cx + dx, cy + dy

            if r2 >= 8:
                # Scalloped rind border separating shingled slices
                if dx + dy < 0 and lit_boost >= 0:
                    put_px(img, px, py, col("orange", 1))
                else:
                    put_px(img, px, py, col("orange", 0))
            elif r2 >= 4:
                # Bright orange peel ring
                local_lit = -(dx + dy) + lit_boost
                if local_lit >= 2:
                    put_px(img, px, py, col("orange", 5))
                elif local_lit >= 0:
                    put_px(img, px, py, col("orange", 4))
                elif local_lit >= -2:
                    put_px(img, px, py, col("orange", 3))
                else:
                    put_px(img, px, py, col("orange", 2))
            else:
                # Inner citrus wheel: pale pith hub, radial spokes, and 4 juicy orange wedges
                if dx == 0 and dy == 0:
                    put_px(img, px, py, col("cream", 5) if lit_boost >= 0 else col("yellow", 5))
                elif dx == 0 or dy == 0:
                    # 4 cardinal pith membrane spokes
                    spoke_c = col("yellow", 4) if (dx + dy <= 0 and lit_boost >= 0) else col("orange", 4)
                    put_px(img, px, py, spoke_c)
                else:
                    # 4 diagonal citrus flesh wedges
                    if dx < 0 and dy < 0:
                        put_px(img, px, py, col("orange", 3))
                    elif dx > 0 and dy > 0:
                        put_px(img, px, py, col("orange", 1) if lit_boost < 0 else col("orange", 2))
                    else:
                        put_px(img, px, py, col("orange", 2) if lit_boost < 0 else col("orange", 3))


def draw_solstice_citrus_garland_basket() -> Image.Image:
    """32x32: Thick ring of orange citrus slices tied with a red bow leaning in a low wicker basket."""
    img = Image.new("RGBA", (32, 32), (0, 0, 0, 0))

    # 1. Soft ground contact shadow under the low wicker basket
    fill_oval_shadow(img, 15.5, 29.0, 11.5, 1.8, col("asphalt", 1), col("wood", 0))
    hspan(img, 7, 24, 30, col("wood", 0))

    # 2. Low wicker basket - back braided rim & shaded hollow interior (3/4 oval opening y=17..22)
    # Back rim sits at y=17..18 so the garland's open center (y=9..14) is cleanly visible above it
    hspan(img, 6, 25, 16, col("cedar", 0))
    for x in range(4, 28):
        if x in (4, 27):
            put_px(img, x, 17, col("cedar", 0))
            put_px(img, x, 18, col("cedar", 0))
        else:
            braid = col("straw", 4) if x % 3 == 0 else (col("cedar", 4) if x % 3 == 1 else col("cedar", 2))
            put_px(img, x, 17, braid)
            put_px(img, x, 18, col("cedar", 1))

    # Shaded interior well of the wicker basket (y=18..22)
    for y in range(18, 23):
        for x in range(4, 28):
            if x in (3, 28):
                continue
            put_px(img, x, y, col("wood", 1) if (x + y) % 2 == 0 else col("cedar", 1))
    vspan(img, 3, 18, 21, col("cedar", 0))
    vspan(img, 28, 18, 21, col("cedar", 0))

    # 3. Thick ring of orange citrus slices leaning upright inside the basket
    # 10 overlapping 7x7 citrus wheels arranged symmetrically around (15.5, 12.0),
    # leaving a completely open transparent center at x=13..18, y=9..14 above the basket rim!
    slices = [
        # (cx, cy, lit_boost) ordered from bottom-inside-basket upward to top crown
        (17, 18, -1),
        (14, 18, 0),
        (21, 16, -1),
        (10, 16, 0),
        (22, 12, -1),
        (9, 12, 1),
        (21, 8, 0),
        (10, 8, 1),
        (18, 6, 0),
        (13, 6, 1),
    ]

    # 3D leaning garland back-rind depth (+1, +1 offset) before stamping front slice faces
    for cx, cy, _ in slices:
        for dy in range(-3, 4):
            for dx in range(-3, 4):
                if dx * dx + dy * dy <= 10:
                    bx, by = cx + dx + 1, cy + dy + 1
                    if by <= 22:
                        put_px(img, bx, by, col("orange", 0) if dx + dy >= 2 else col("orange", 1))

    # Stamp overlapping citrus wheels
    for cx, cy, lit_boost in slices:
        stamp_citrus_slice(img, cx, cy, lit_boost)

    # Ensure outer silhouette of the citrus ring above the basket has a clean dark-orange material outline
    snap = img.copy()
    for y in range(2, 17):
        for x in range(4, 28):
            r, g, b, a = snap.getpixel((x, y))
            if a == 255:
                for nx, ny in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)):
                    if 0 <= nx < 32 and 0 <= ny < 32 and snap.getpixel((nx, ny))[3] == 0:
                        put_px(img, x, y, col("orange", 0))
                        break

    # Guarantee crisp open transparent center (y=9..14, x=13..18) completely visible above basket rim (y=16)
    open_hole = [
        (14, 10), (15, 10), (16, 10), (17, 10),
        (13, 11), (14, 11), (15, 11), (16, 11), (17, 11), (18, 11),
        (13, 12), (14, 12), (15, 12), (16, 12), (17, 12), (18, 12),
        (13, 13), (14, 13), (15, 13), (16, 13), (17, 13), (18, 13),
        (14, 14), (15, 14), (16, 14), (17, 14),
    ]
    open_set = set(open_hole)
    for hx, hy in open_hole:
        put_px(img, hx, hy, (0, 0, 0, 0))

    # Outline the inner ring wall around the open hole in dark orange rind (orange[0])
    for hx, hy in open_hole:
        for nx, ny in ((hx - 1, hy), (hx + 1, hy), (hx, hy - 1), (hx, hy + 1)):
            if (nx, ny) not in open_set and img.getpixel((nx, ny))[3] == 255:
                put_px(img, nx, ny, col("orange", 0))

    # 4. Festive red bow tied at the top crown of the citrus ring (y=1..9)
    #    Loops flare out left & right; short tails drape along outer slices leaving open center clear
    # Left bow loop (x=9..13, y=1..6)
    hspan(img, 10, 12, 1, col("red", 0))
    vspan(img, 9, 2, 5, col("red", 0))
    hspan(img, 10, 13, 6, col("red", 0))
    put_px(img, 13, 2, col("red", 0))
    fill_rect(img, 10, 2, 13, 5, col("red", 3))
    hspan(img, 10, 12, 2, col("red", 5))
    put_px(img, 10, 3, col("red", 4))
    put_px(img, 11, 3, col("red", 1))  # Inner loop hollow
    put_px(img, 12, 4, col("red", 1))
    hspan(img, 10, 12, 5, col("red", 2))

    # Right bow loop (x=18..22, y=1..6)
    hspan(img, 19, 21, 1, col("red", 0))
    vspan(img, 22, 2, 5, col("red", 0))
    hspan(img, 18, 21, 6, col("red", 0))
    put_px(img, 18, 2, col("red", 0))
    fill_rect(img, 18, 2, 21, 5, col("red", 3))
    hspan(img, 19, 21, 2, col("red", 4))
    put_px(img, 20, 3, col("red", 1))  # Inner loop hollow
    put_px(img, 19, 4, col("red", 1))
    hspan(img, 19, 21, 5, col("red", 2))
    vspan(img, 21, 3, 5, col("red", 2))

    # Center ribbon knot tied tightly around top of citrus garland (x=14..17, y=2..6)
    hspan(img, 14, 17, 2, col("red", 0))
    hspan(img, 14, 17, 6, col("red", 0))
    vspan(img, 14, 3, 5, col("red", 0))
    vspan(img, 17, 3, 5, col("red", 0))
    put_px(img, 15, 3, col("red", 5))
    put_px(img, 16, 3, col("red", 4))
    put_px(img, 15, 4, col("red", 4))
    put_px(img, 16, 4, col("red", 3))
    put_px(img, 15, 5, col("red", 2))
    put_px(img, 16, 5, col("red", 2))

    # Splayed notched red ribbon tails draping onto left & right upper slices (outside open center)
    left_tail = [
        (12, 6, 4), (13, 6, 3), (11, 7, 4), (12, 7, 3), (11, 8, 3), (10, 8, 4),
        (13, 7, 0), (12, 8, 0), (10, 7, 0), (9, 8, 0), (10, 9, 0), (11, 9, 0),
    ]
    right_tail = [
        (18, 6, 3), (19, 6, 2), (19, 7, 3), (20, 7, 2), (20, 8, 3), (21, 8, 2),
        (18, 7, 0), (19, 8, 0), (21, 7, 0), (22, 8, 0), (20, 9, 0), (21, 9, 0),
    ]
    for rx, ry, ri in left_tail + right_tail:
        put_px(img, rx, ry, col("red", ri))

    # 5. Low wicker basket - front braided rim & woven front wall overlapping bottom of citrus ring
    # Curved front braided rim (y=19..21 at outer corners x=3..6 / 25..28, dipping to y=21..22 across center)
    for x in range(3, 29):
        if x in (3, 28):
            ry = 19
        elif x in (4, 5, 26, 27):
            ry = 20
        else:
            ry = 21

        put_px(img, x, ry - 1, col("cedar", 0))
        if x in (3, 28):
            put_px(img, x, ry, col("cedar", 0))
            put_px(img, x, ry + 1, col("cedar", 0))
        else:
            # Braided wicker rope twist along rim with top-left light falloff
            mod = x % 3
            if x <= 14:
                c_top = col("straw", 5) if mod == 0 else (col("cedar", 6) if mod == 1 else col("cedar", 4))
                c_bot = col("cedar", 4) if mod != 2 else col("cedar", 2)
            elif x <= 21:
                c_top = col("straw", 4) if mod == 0 else (col("cedar", 5) if mod == 1 else col("cedar", 3))
                c_bot = col("cedar", 3) if mod != 2 else col("cedar", 2)
            else:
                c_top = col("cedar", 4) if mod == 0 else (col("cedar", 3) if mod == 1 else col("cedar", 2))
                c_bot = col("cedar", 2) if mod != 2 else col("cedar", 1)
            put_px(img, x, ry, c_top)
            put_px(img, x, ry + 1, c_bot)

    # Low woven wicker front body (y=22..28, tapering slightly inward toward base)
    basket_rows = {
        22: (4, 27),
        23: (4, 27),
        24: (4, 27),
        25: (5, 26),
        26: (5, 26),
        27: (6, 25),
        28: (7, 24),
    }
    for y, (xl, xr) in basket_rows.items():
        for x in range(xl, xr + 1):
            if x == xl or x == xr or y == 28:
                put_px(img, x, y, col("cedar", 0))
                continue
            # Interlocking horizontal/vertical wicker reed weave shaded across curved front
            weave_phase = (x + (2 if (y % 2 == 1) else 0)) % 4
            is_raised = weave_phase in (0, 1)
            if x <= 12:
                c = (col("straw", 4) if weave_phase == 0 else col("cedar", 5)) if is_raised else col("cedar", 3)
            elif x <= 19:
                c = (col("cedar", 5) if weave_phase == 0 else col("cedar", 4)) if is_raised else col("cedar", 2)
            else:
                c = (col("cedar", 3) if weave_phase == 0 else col("cedar", 2)) if is_raised else col("cedar", 1)

            if y == 27:
                # Subtle lower curve darkening above base rim
                c = col("cedar", 2) if x <= 16 else col("cedar", 1)
            put_px(img, x, y, c)

    return img


def validate_sprite(img: Image.Image, expected_size: tuple[int, int], sprite_id: str) -> None:
    if img.mode != "RGBA":
        raise ValueError(f"{sprite_id}: expected RGBA mode, got {img.mode}")
    if img.size != expected_size:
        raise ValueError(f"{sprite_id}: expected size {expected_size}, got {img.size}")

    for idx, (r, g, b, a) in enumerate(img.getdata()):
        if a not in (0, 255):
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: non-binary alpha {a} at ({x}, {y})")
        if a == 255 and (r, g, b) not in VALID_RGB:
            x = idx % expected_size[0]
            y = idx // expected_size[0]
            raise ValueError(f"{sprite_id}: off-palette RGB #{r:02x}{g:02x}{b:02x} at ({x}, {y})")


def main() -> None:
    random.seed(2026)
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python generate_sprites.py <output_dir>")

    out_dir = pathlib.Path(sys.argv[1])
    os.makedirs(out_dir, exist_ok=True)

    sprites: list[tuple[str, tuple[int, int], Image.Image]] = [
        ("fa-winter-skate-cello", (32, 48), draw_winter_skate_cello()),
        ("fa-ice-cube-armchair", (32, 32), draw_ice_cube_armchair()),
        ("fa-solstice-citrus-garland-basket", (32, 32), draw_solstice_citrus_garland_basket()),
    ]

    for sprite_id, expected_size, img in sprites:
        validate_sprite(img, expected_size, sprite_id)
        out_path = os.path.join(str(out_dir), f"{sprite_id}.png")
        img.save(out_path, format="PNG")


if __name__ == "__main__":
    main()